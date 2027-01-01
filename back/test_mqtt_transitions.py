"""MQTT migration and pause tests with temporary files and a simulated broker."""
import ast
from contextlib import redirect_stdout
import datetime
from datetime import timezone
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

BACK = Path(__file__).resolve().parent
sys.path.insert(0, str(BACK))
import mqtt_publisher as mqtt


class MQTTTransitions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = (BACK / "pialert.py").read_text()
        tree = ast.parse(source)
        first = source[:source.index("def _open_mqtt_database")].count("\n")
        last = source[:source.index("def continuously_new_email_reporting")].count("\n")
        tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef)
                     and (first < f.lineno <= last or f.name == "check_pialert_countdown")]
        cls.code = compile(tree, "pialert.py", "exec")

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.manifest = mqtt.TopicManifest(self.directory / "mqtt_published_topics.json")
        self.stop_file = self.directory / "setting_stoppialert"
        self.broker = Mock()
        self.batches = []
        self.broker.publish.side_effect = lambda messages: self.batches.append(list(messages))
        broker_patch = patch.object(mqtt, "MQTTBatchPublisher", return_value=self.broker)
        self.factory = broker_patch.start()
        self.addCleanup(broker_patch.stop)
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE pialert_journal (Journal_DateTime, LogClass, Trigger, "
                        "LogString, Hash, Additional_Info)")
        self.snapshot = {"devices": [], "icmp": [], "satellites": [], "icmp_history": None}
        self.env = dict(vars(mqtt), sqlite3=sqlite3, os=os, time=time,
                        datetime=datetime, timezone=timezone, hashlib=hashlib,
                        PIALERT_DB_PATH=self.directory, STOPPIALERT=self.stop_file,
                        PIALERT_BACK_PATH=str(BACK), REPORT_TO_MQTT=True,
                        PUBLISH_MQTT_STATUS=True, PUBLISH_MQTT_SUBNET_STATUS=False,
                        REPORT_MQTT_BROKER="localhost", REPORT_MQTT_PORT=1883,
                        REPORT_MQTT_USERNAME="", REPORT_MQTT_PASSWORD="", REPORT_MQTT_TLS=False,
                        cycle="1", startTime="2027-01-01", sql_connection=self.db,
                        sql=self.db.cursor(), openDB=Mock(), closeDB=Mock())
        exec(self.code, self.env)
        self.env.update(_mqtt_snapshot=Mock(return_value=self.snapshot),
                        _open_mqtt_database=Mock())
        self.log = io.StringIO()
        stdout = redirect_stdout(self.log)
        stdout.__enter__()
        self.addCleanup(stdout.__exit__, None, None, None)

    def targets(self, *addresses):
        self.snapshot["icmp"] = [
            dict(icmp_ip=address, icmp_MQTTDevice=1, icmp_MQTTDevice_cleanup=0,
                 icmp_hostname=address, icmp_vendor="", icmp_model="", icmp_location="",
                 icmp_PresentLastScan=1) for address in addresses]

    def old_manifest(self):
        topics = self.env["mqtt_legacy_topics"](self.snapshot)
        data = {"version": 1, "initialized": True, "topics": [
            {"topic": topic, "category": category} for topic, category in topics.items()]}
        Path(self.manifest.path).write_text(json.dumps(data))

    def scan(self):
        self.env["report_to_mqtt"]()

    def transition(self, retry_only=False):
        mqtt.publish_scan_state(self.env, self.directory, self.stop_file, retry_only)

    def test_internet_discovery_never_contains_a_satellite_token(self):
        messages = []
        for token in ('private-satellite-1', 'private-satellite-2', 'private-satellite-3'):
            device = dict(dev_Name='Internet', dev_MAC='Internet - '+token, dev_ScanSource=token,
                          dev_Vendor='', dev_Model='', dev_Location='', dev_LastIP='192.0.2.1',
                          dev_PresentLastScan=1)
            self.env['publish_ha_device_entities']('main', device, messages, {'private-satellite-1': 'Office'})
        self.assertNotIn('private-satellite', repr(messages))
        self.assertIn('pialert_internet_Office', repr(messages))
        self.assertEqual(len({m.topic for m in messages}), 24)

    def test_colliding_legacy_topics_removed_once_with_both_hosts_available(self):
        self.targets("10.0.1.23", "10.0.12.3")
        self.old_manifest()
        self.scan()
        batch, = self.batches
        self.assertEqual(len([m for m in batch if "pialert_ip100123" in m.topic and m.payload == ""]), 8)
        active = [m for m in batch if m.category == "device" and m.payload != ""]
        self.assertEqual(len(active), 16)
        self.assertEqual(len({m.topic for m in active}), 16)
        discoveries = [m.payload for m in active if m.topic.startswith("homeassistant/")]
        self.assertEqual(len({p["unique_id"] for p in discoveries}), 8)
        self.assertEqual({p["device"]["identifiers"][0] for p in discoveries},
                         {"pialert_ip4_10_0_1_23", "pialert_ip4_10_0_12_3"})
        self.assertIn(mqtt.RetainedMessage(mqtt.SCAN_TOPIC, "on", "status"), batch)
        self.targets("10.0.12.3")
        self.scan()
        self.assertNotIn("pialert_ip100123", repr(self.batches[-1]))
        self.assertIn("pi_alert/device/pialert_ip4_10_0_12_3/ip", self.manifest.load()[1])

    def test_unambiguous_legacy_owner_keeps_ha_ids_when_second_target_added(self):
        self.targets("10.0.1.23")
        self.old_manifest()
        self.scan()
        self.targets("10.0.12.3", "10.0.1.23")
        self.scan()
        current = {m.topic: m.payload for m in self.batches[-1]}
        self.assertEqual(current["pi_alert/device/pialert_ip100123/ip"], "10.0.1.23")
        self.assertEqual(current["pi_alert/device/pialert_ip4_10_0_12_3/ip"], "10.0.12.3")
        config = current["homeassistant/sensor/pialert_ip100123_ip/config"]
        self.assertEqual(config["unique_id"], "pialert_ip100123_ip")
        self.targets("10.0.12.3")
        self.scan()
        self.assertEqual(len([m for m in self.batches[-1]
                              if "pialert_ip100123" in m.topic and m.payload == ""]), 8)
        self.assertNotIn("pialert_ip100123", Path(self.manifest.path).read_text())

    def test_legacy_host_can_be_disabled_and_reenabled(self):
        self.targets("10.0.1.23")
        self.old_manifest()
        self.scan()
        self.snapshot["icmp"][0]["icmp_MQTTDevice"] = 0
        self.scan()
        self.assertNotIn("pi_alert/device/pialert_ip100123/ip", self.manifest.load()[1])
        self.snapshot["icmp"][0]["icmp_MQTTDevice"] = 1
        self.scan()
        self.assertIn("pi_alert/device/pialert_ip100123/ip", self.manifest.load()[1])

    def test_failed_migration_retains_cleanup_and_never_reattributes_an_ambiguous_id(self):
        self.targets("10.0.12.3", "10.0.1.23")
        self.old_manifest()
        self.broker.publish.side_effect = mqtt.PublishError("offline")
        self.scan()
        self.assertIn("pi_alert/device/pialert_ip100123/ip", self.manifest.load()[1])
        self.targets("10.0.1.23")
        self.broker.publish.side_effect = lambda batch: self.batches.append(list(batch))
        self.scan()
        self.assertIn("pi_alert/device/pialert_ip4_10_0_1_23/ip", self.manifest.load()[1])
        self.assertNotIn("pi_alert/device/pialert_ip100123/ip", self.manifest.load()[1])

    def test_pre_manifest_bootstrap_and_new_ids_for_ipv6_and_dns(self):
        self.targets("2001:db8::1", "ab.c", "a.bc", "10.0.1.23", "10.0.12.3", 42)
        self.scan()
        batch, = self.batches
        self.assertEqual(len([m for m in batch if m.category == "device" and m.payload != ""]), 48)
        self.assertEqual(len([m for m in batch if "pialert_ip100123" in m.topic and m.payload == ""]), 8)
        self.assertEqual(len(set(m.topic for m in batch)), len(batch))
        self.assertTrue(all(mqtt.valid_topic(m.topic) for m in batch))

    def test_switch_updates_only_scan_topic_and_preserves_manifest(self):
        self.manifest.write(True, {"pi_alert/local/all": "local"})
        self.stop_file.write_text("10")
        self.transition()
        self.transition(retry_only=True)
        self.stop_file.unlink()
        self.transition()
        self.assertEqual(self.batches, [
            [mqtt.RetainedMessage(mqtt.SCAN_TOPIC, "off", "status")],
            [mqtt.RetainedMessage(mqtt.SCAN_TOPIC, "on", "status")]])
        self.assertIn("pi_alert/local/all", self.manifest.load()[1])
        self.assertIn(mqtt.SCAN_TOPIC, self.manifest.load()[1])
        self.env["REPORT_TO_MQTT"] = False
        self.scan()
        self.assertEqual({m.topic for m in self.batches[-1]},
                         {"pi_alert/local/all", mqtt.SCAN_TOPIC})
        self.assertTrue(all(m.payload == "" for m in self.batches[-1]))
        self.scan()
        self.assertEqual(len(self.batches), 3)
        self.assertEqual(self.manifest.load(), (True, {}))

    def test_reserved_satellite_names_do_not_replace_the_pause_status(self):
        self.snapshot["satellites"] = [("a", "status"), ("b", "local"),
                                       ("c", "office"), ("d", "site#1")]
        self.stop_file.write_text("10")
        self.scan()
        topics = {m.topic: m.payload for m in self.batches[-1]}
        self.assertEqual(topics[mqtt.SCAN_TOPIC], "off")
        for group in ("satellite_status", "satellite_local", "local", "office"):
            self.assertEqual(topics[f"pi_alert/{group}/all"], 0)
        self.assertFalse(any("#" in topic for topic in topics))

    def test_invalid_alias_does_not_expose_details(self):
        Path(self.manifest.path).write_text(json.dumps({
            "version": 2, "initialized": True, "topics": [],
            "legacy_icmp": {"pi_alert/#": "secret"}}))
        with self.assertRaises(mqtt.ManifestError):
            self.manifest.load()
        self.scan()
        self.broker.publish.assert_not_called()
        self.assertNotIn("secret", self.log.getvalue())

    def test_disabled_first_scan_after_pause_cleans_only_the_known_topic(self):
        self.stop_file.write_text("10")
        self.transition()
        self.env["REPORT_TO_MQTT"] = False
        self.scan()
        self.scan()
        self.assertEqual(self.batches, [
            [mqtt.RetainedMessage(mqtt.SCAN_TOPIC, "off", "status")],
            [mqtt.RetainedMessage(mqtt.SCAN_TOPIC, "", "status")]])
        self.env["_open_mqtt_database"].assert_not_called()

    def test_disabled_and_invalid_destinations_do_not_connect(self):
        self.env["PUBLISH_MQTT_STATUS"] = False
        self.transition()
        self.env.update(PUBLISH_MQTT_STATUS=True, REPORT_TO_MQTT=False)
        self.transition()
        self.scan()
        self.env.update(REPORT_TO_MQTT=True, REPORT_MQTT_BROKER="mqtt.example.com")
        self.transition()
        self.scan()
        self.assertIn("REPORT_MQTT_BROKER", self.log.getvalue())
        self.factory.assert_not_called()
        self.env["_open_mqtt_database"].assert_not_called()

    def test_timer_retries_failed_pause_only_until_success_and_reactivates(self):
        self.stop_file.write_text("10")
        self.broker.publish.side_effect = mqtt.PublishError("offline")
        self.transition()
        self.assertIn("offline", self.log.getvalue())
        self.broker.publish.side_effect = lambda batch: self.batches.append(list(batch))
        with patch("os.system", return_value=0) as notify:
            self.env["check_pialert_countdown"]()
            self.env["check_pialert_countdown"]()
            notify.assert_not_called()
            self.assertEqual(len(self.batches), 1)
            self.assertEqual(self.batches[0][0].payload, "off")
            self.stop_file.write_text("0")
            self.env["check_pialert_countdown"]()
            self.env["check_pialert_countdown"]()
            notify.assert_called_once()
            self.assertFalse(self.stop_file.exists())
            self.assertEqual(len(self.batches), 2)
            self.assertEqual(self.batches[1][0].payload, "on")

    def test_cli_changes_status_once_per_transition(self):
        for folder in ("config", "back", "bin"):
            (self.directory / folder).mkdir()
        cli = self.directory / "back/pialert-cli"
        shutil.copyfile(BACK / "pialert-cli", cli)
        # No privileged commands, actual reports, or installed configuration.
        commands = {"sudo": "exit 0", "tput": "exit 0", "whoami": "echo www-data"}
        for name, body in commands.items():
            path = self.directory / "bin" / name
            path.write_text("#!/bin/sh\n" + body + "\n")
            path.chmod(0o755)
        (cli.parent / "pialert_reporting_test.py").write_text("")
        (cli.parent / "mqtt_publisher.py").write_text(
            "from pathlib import Path\n"
            "import sys\n"
            "assert sys.argv[1:] == ['scan_status']\n"
            "print('scan-off' if Path('config/setting_stoppialert').exists() else 'scan-on')\n")
        env = dict(os.environ, PATH=str(self.directory / "bin") + ":/usr/bin:/bin")
        output = ""
        for action in ("disable_scan", "disable_scan", "enable_scan", "enable_scan"):
            output += subprocess.run(["bash", str(cli), action, "5"], env=env, check=True,
                                     cwd=self.directory, capture_output=True, text=True).stdout
        self.assertEqual(output.count("scan-off"), 1)
        self.assertEqual(output.count("scan-on"), 1)


if __name__ == "__main__":
    unittest.main()
