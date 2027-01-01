#!/usr/bin/env python3
"""Single-connection MQTT publishing and persistent retained-topic lifecycle."""

from __future__ import annotations

import fcntl
import hashlib
import ipaddress
import json
import os
import re
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass

from config_validation import ConfigValidationError, validate_notification_target


MANIFEST_VERSION = 2
SCAN_TOPIC = "pi_alert/status/status"
STATUS_MARKER = ".mqtt_status_published"
STATUS_PENDING = ".mqtt_status_pending"
MAX_MANIFEST_BYTES = 1024 * 1024
MAX_MANIFEST_ENTRIES = 10000
MAX_TOPIC_LENGTH = 512
CATEGORIES = frozenset(("status", "local", "satellite", "device", "subnet"))
_DISCOVERY_TOPIC = re.compile(
    r"^homeassistant/(?:sensor|binary_sensor)/pialert.*/config$")


class ManifestError(RuntimeError):
    pass


class PublishError(RuntimeError):
    pass


@dataclass(frozen=True)
class RetainedMessage:
    topic: str
    payload: object
    category: str


def icmp_identifier(target):
    """Keep octet boundaries and separate DNS names and IPv6 from IPv4."""
    # ICMP_Mon.icmp_ip has NUMERIC affinity in older SQLite schemas.
    target = str(target)
    try:
        address = ipaddress.IPv4Address(target)
    except ipaddress.AddressValueError:
        # ICMP accepts DNS names and textual IPv6 addresses. Preserve the
        # exact database key, including case, and avoid MQTT special characters.
        return "pialert_host_" + hashlib.sha256(target.encode()).hexdigest()
    return "pialert_ip4_" + str(address).replace(".", "_")


def legacy_icmp_identifier(target):
    return "pialert_ip" + str(target).lower().replace(".", "")


def _validate_aliases(aliases):
    if type(aliases) is not dict or len(aliases) > MAX_MANIFEST_ENTRIES:
        raise ManifestError("MQTT manifest has invalid ICMP aliases")
    for old, new in aliases.items():
        if (type(old) is not str or not re.fullmatch(r"pialert_ip[a-z0-9-]{1,253}", old)
                or type(new) is not str or not re.fullmatch(
                    r"pialert_(?:ip4_\d{1,3}(?:_\d{1,3}){3}|host_[a-f0-9]{64})", new)):
            raise ManifestError("MQTT manifest has an unsafe ICMP alias")
    return aliases


def scan_state(stop_file):
    return "off" if os.path.isfile(stop_file) else "on"


@contextmanager
def publication_lock(directory):
    """Serialize status changes with the full retained-topic reconciliation."""
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def valid_topic(topic):
    if type(topic) is not str:
        return False
    try:
        encoded_length = len(topic.encode("utf-8"))
    except UnicodeEncodeError:
        return False
    return (0 < encoded_length <= MAX_TOPIC_LENGTH and
            all(ord(character) >= 32 and ord(character) != 127
                for character in topic) and
            "+" not in topic and "#" not in topic and
            (topic.startswith("pi_alert/") or bool(_DISCOVERY_TOPIC.match(topic))))


def _validated_entries(entries):
    if type(entries) is not list or len(entries) > MAX_MANIFEST_ENTRIES:
        raise ManifestError("MQTT manifest has an invalid topic list")
    topics = {}
    for entry in entries:
        if type(entry) is not dict or set(entry) != {"topic", "category"}:
            raise ManifestError("MQTT manifest has an invalid entry")
        topic, category = entry["topic"], entry["category"]
        if (not valid_topic(topic) or type(category) is not str
                or category not in CATEGORIES or topic in topics):
            raise ManifestError("MQTT manifest has an unsafe or duplicate entry")
        topics[topic] = category
    return topics


class TopicManifest:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.legacy_icmp = {}
        self._legacy_format = False

    def load(self):
        initialized, topics = self._load()
        # A pause can originate in the web server account. That account
        # must not need read/write access to the scanner's private manifest.
        if any(os.path.exists(path) for path in self._status_markers()):
            topics[SCAN_TOPIC] = "status"
        return initialized, topics

    def _status_markers(self):
        return (os.path.join(os.path.dirname(self.path), name)
                for name in (STATUS_MARKER, STATUS_PENDING))

    def _load(self):
        if not os.path.exists(self.path):
            self.legacy_icmp = {}
            self._legacy_format = False
            return False, {}
        try:
            if os.path.getsize(self.path) > MAX_MANIFEST_BYTES:
                raise ManifestError("MQTT manifest is too large")
            with open(self.path, "r", encoding="utf-8") as handle:
                value = json.load(handle)
        except ManifestError:
            raise
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ManifestError("MQTT manifest cannot be read safely") from exc
        if (type(value) is not dict or type(value.get("version")) is not int
                or value["version"] not in (1, MANIFEST_VERSION)):
            raise ManifestError("MQTT manifest has an invalid structure")
        keys = {"version", "initialized", "topics"}
        if value["version"] == MANIFEST_VERSION:
            keys.add("legacy_icmp")
        if set(value) != keys or type(value["initialized"]) is not bool:
            raise ManifestError("MQTT manifest has an invalid structure")
        self._legacy_format = value["version"] == 1
        self.legacy_icmp = _validate_aliases(value.get("legacy_icmp", {}))
        return value["initialized"], _validated_entries(value["topics"])

    def icmp_identifiers(self, rows):
        """Only reuse a v1 identifier if its owner can be determined safely."""
        _, topics = self.load()
        owners = {}
        for row in rows:
            target = row["icmp_ip"]
            old = legacy_icmp_identifier(target)
            owners.setdefault(old, []).append(target)
        result = {}
        for old, targets in owners.items():
            owner = self.legacy_icmp.get(old)
            if (owner is None and self._legacy_format and len(targets) == 1
                    and re.fullmatch(r"pialert_ip[a-z0-9-]{1,253}", old)
                    and f"pi_alert/device/{old}/ip" in topics):
                # The old manifest only stored topic names. An ambiguous
                # assignment must be retired instead of guessing its owner.
                owner = icmp_identifier(targets[0])
            for target in targets:
                new = icmp_identifier(target)
                result[target] = old if owner == new else new
        return result

    def write(self, initialized, topics):
        if type(initialized) is not bool or type(topics) is not dict:
            raise ManifestError("invalid MQTT manifest state")
        entries = [{"topic": topic, "category": topics[topic]}
                   for topic in sorted(topics)]
        _validated_entries(entries)
        value = {"version": MANIFEST_VERSION, "initialized": initialized,
                 "topics": entries, "legacy_icmp": _validate_aliases(self.legacy_icmp)}
        encoded = (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
        if len(encoded) > MAX_MANIFEST_BYTES:
            raise ManifestError("MQTT manifest is too large")
        directory = os.path.dirname(self.path)
        try:
            os.makedirs(directory, mode=0o700, exist_ok=True)
            fd, temporary = tempfile.mkstemp(prefix=".mqtt-topics-", dir=directory)
            try:
                os.fchmod(fd, 0o600)
                with os.fdopen(fd, "wb") as handle:
                    fd = -1
                    handle.write(encoded)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary, self.path)
                os.chmod(self.path, 0o600)
                for marker in self._status_markers():
                    try:
                        os.unlink(marker)
                    except FileNotFoundError:
                        pass
            finally:
                if fd >= 0:
                    os.close(fd)
                if os.path.exists(temporary):
                    os.unlink(temporary)
        except OSError as exc:
            raise ManifestError("MQTT manifest cannot be updated safely") from exc


class MQTTBatchPublisher:
    """Connect once and wait a bounded amount of time for every publish."""
    def __init__(self, client_factory, broker, port, username="", password="",
                 use_tls=False, publish_timeout=5):
        self.client_factory = client_factory
        self.broker = broker
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls
        self.publish_timeout = publish_timeout

    def publish(self, messages):
        messages = list(messages)
        if not messages:
            return
        client = None
        started = False
        try:
            client = self.client_factory()
            if self.username and self.password:
                client.username_pw_set(self.username, self.password)
            if self.use_tls:
                client.tls_set()
            result = client.connect(self.broker, self.port, 60)
            if result not in (0, None):
                raise PublishError("MQTT connect failed ({})".format(result))
            client.loop_start()
            started = True
            for message in messages:
                payload = message.payload if isinstance(message.payload, str) else json.dumps(message.payload)
                info = client.publish(message.topic, payload, retain=True)
                if getattr(info, "rc", 0) != 0:
                    raise PublishError("MQTT publish failed ({})".format(info.rc))
                waiter = getattr(info, "wait_for_publish", None)
                if waiter is not None:
                    completed = waiter(timeout=self.publish_timeout)
                    if completed is False:
                        raise PublishError("MQTT publish timed out")
                published = getattr(info, "is_published", None)
                if published is not None and not published():
                    raise PublishError("MQTT publish was not acknowledged")
        except PublishError:
            raise
        except Exception as exc:
            raise PublishError("MQTT connection or publish failed ({})".format(type(exc).__name__)) from exc
        finally:
            if client is not None:
                try:
                    client.disconnect()
                except Exception:
                    pass
            if started:
                try:
                    client.loop_stop()
                except Exception:
                    pass


def reconcile(manifest, publisher, desired, bootstrap=None, preserved_categories=(), icmp_ids=None):
    """Write ahead, remove stale retained values, publish desired, then commit."""
    initialized, previous = manifest.load()
    if not initialized:
        previous.update(bootstrap() if bootstrap else {})
        initialized = True
    desired_map = {}
    for message in desired:
        if (not isinstance(message, RetainedMessage) or not valid_topic(message.topic) or
                message.category not in CATEGORIES or message.topic in desired_map):
            raise ManifestError("unsafe or duplicate desired MQTT topic")
        desired_map[message.topic] = message
    preserved = {topic: category for topic, category in previous.items()
                 if category in set(preserved_categories)}
    final = {topic: message.category for topic, message in desired_map.items()}
    final.update(preserved)
    write_ahead = dict(previous)
    write_ahead.update(final)
    if icmp_ids is not None:
        aliases = {identifier: icmp_identifier(target) for target, identifier in icmp_ids.items()
                   if identifier == legacy_icmp_identifier(target)}
        manifest.legacy_icmp.update(aliases)
    manifest.write(initialized, write_ahead)
    stale = [RetainedMessage(topic, "", category)
             for topic, category in previous.items() if topic not in final]
    publisher.publish(stale + list(desired_map.values()))
    if icmp_ids is not None:
        manifest.legacy_icmp = aliases
    manifest.write(True, final)


def cleanup_all(manifest, publisher, bootstrap=None):
    initialized, topics = manifest.load()
    if not initialized:
        topics.update(bootstrap() if bootstrap else {})
        manifest.write(True, topics)
    if not topics:
        return False
    publisher.publish(RetainedMessage(topic, "", category)
                      for topic, category in topics.items())
    manifest.write(True, {})
    return True


def _client_factory():
    from paho.mqtt.client import Client, MQTTv311, CallbackAPIVersion
    return Client(protocol=MQTTv311, callback_api_version=CallbackAPIVersion.VERSION2)


def configured_publisher(config):
    validate_notification_target("MQTT", config)
    return MQTTBatchPublisher(
        _client_factory, config["REPORT_MQTT_BROKER"], config["REPORT_MQTT_PORT"],
        config["REPORT_MQTT_USERNAME"], config["REPORT_MQTT_PASSWORD"],
        config["REPORT_MQTT_TLS"])


def publish_scan_state(config, directory, stop_file, retry_only=False):
    """Update just the scan switch. A full scan is unavailable while paused."""
    if not config["REPORT_TO_MQTT"] or not config["PUBLISH_MQTT_STATUS"]:
        return
    try:
        with publication_lock(directory):
            pending = os.path.join(directory, STATUS_PENDING)
            if retry_only and not os.path.exists(pending):
                return
            publisher = configured_publisher(config)
            # A single empty file records the known retained topic before
            # publishing, even if a different user initiated this transition.
            try:
                os.close(os.open(pending, os.O_CREAT | os.O_EXCL, 0o600))
            except FileExistsError:
                pass
            state = scan_state(stop_file)
            publisher.publish([RetainedMessage(SCAN_TOPIC, state, "status")])
            os.replace(pending, os.path.join(directory, STATUS_MARKER))
            print(f"    MQTT published scan status {state}")
    except (ConfigValidationError, PublishError) as exc:
        print(f"    MQTT scan status failed: {exc}")
    except OSError as exc:
        print(f"    MQTT scan status could not be recorded ({exc.strerror})")


if __name__ == "__main__":
    import sys
    from config_validation import load_pialert_config
    if sys.argv[1:] != ["scan_status"]:
        raise SystemExit("usage: mqtt_publisher.py scan_status")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        settings = load_pialert_config(os.path.join(root, "config", "pialert.conf"),
                                       root, check_targets=False)
    except ConfigValidationError as exc:
        print(f"    MQTT scan status skipped: {exc}")
    else:
        publish_scan_state(settings, os.path.join(root, "db"),
                           os.path.join(root, "config", "setting_stoppialert"))
