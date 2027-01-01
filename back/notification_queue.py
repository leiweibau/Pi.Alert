"""Bounded retries for scan reports, drained by the regular main scan."""
from contextlib import contextmanager
import hashlib
import json
import re
import time

from service_url_policy import service_url_for_log


_RETRY_DELAYS = (300, 600)
_LEASE = 900
_MAX_AGE = 3600
_DESTINATIONS = {
    'MAIL': ('SMTP_SERVER', 'SMTP_PORT', 'SMTP_USER', 'SMTP_SSL', 'SMTP_SKIP_TLS',
             'SMTP_SKIP_LOGIN', 'REPORT_FROM', 'REPORT_TO'),
    'TELEGRAM': ('TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_IDS', 'TELEGRAM_BOT_TOKEN_URL'),
    'NTFY': ('NTFY_HOST', 'NTFY_TOPIC', 'NTFY_USER'),
    'PUSHOVER': ('PUSHOVER_TOKEN', 'PUSHOVER_USER'),
    'PUSHSAFER': ('PUSHSAFER_TOKEN', 'PUSHSAFER_DEVICE'),
    'DISCORD': ('DISCORD_BOT_TOKEN_URL',),
    'WEBGUI': ('PIALERT_PATH',),
}


def _destination(channel, config):
    # Never deliver old network information to a newly configured recipient.
    address = json.dumps([config.get(k) for k in _DESTINATIONS[channel]])
    return hashlib.sha256(address.encode('utf-8')).hexdigest()


def _ensure_tables(db):
    db.execute("""CREATE TABLE IF NOT EXISTS Notification_Queue (
        id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL,
        created INTEGER NOT NULL, due INTEGER NOT NULL, attempts INTEGER NOT NULL,
        targets TEXT NOT NULL, devices TEXT NOT NULL, notified INTEGER NOT NULL,
        html TEXT NOT NULL, body TEXT NOT NULL
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS Notification_Down (
        mac TEXT COLLATE NOCASE PRIMARY KEY, last_down TEXT NOT NULL
    )""")


@contextmanager
def _transaction(db):
    # Production uses autocommit. No network operation runs inside this savepoint.
    db.execute('SAVEPOINT notification')
    try:
        yield
    except Exception:
        db.execute('ROLLBACK TO notification')
        raise
    finally:
        db.execute('RELEASE notification')


def suppress_repeats(db):
    """A previous connection or IP change must never silence the first outage."""
    _ensure_tables(db)
    db.execute("""DELETE FROM Notification_Down
                  WHERE NOT EXISTS (SELECT 1 FROM Devices WHERE dev_MAC = mac
                      AND dev_LastNotification IS NOT NULL AND dev_LastNotification <> '')""")
    db.execute("""UPDATE Events SET eve_PendingAlertEmail = 0
                  WHERE eve_PendingAlertEmail = 1 AND (
                    eve_EventType LIKE 'VOIDED - %' OR EXISTS (
                      SELECT 1 FROM Devices LEFT JOIN Notification_Down ON mac = dev_MAC
                      WHERE dev_MAC = eve_MAC AND dev_SkipRepeated > 0
                      AND datetime(CASE WHEN eve_EventType = 'Device Down' THEN last_down
                                        ELSE dev_LastNotification END,
                                   '+' || dev_SkipRepeated || ' hours') > datetime('now','localtime')
                    )
                  )""")


def _record_success(db, devices):
    db.executemany("""UPDATE Devices SET dev_LastNotification = datetime('now','localtime')
                      WHERE dev_MAC = ?""", [(mac,) for mac in devices])
    db.executemany("""INSERT OR REPLACE INTO Notification_Down(mac, last_down)
                      VALUES (?, datetime('now','localtime'))""",
                   [(mac,) for mac, types in devices.items() if 'Device Down' in types])


def _eligible(db, kind, devices, config):
    if kind == 'webservice':
        return config.get('SCAN_WEBSERVICES')
    if kind == 'icmp_mon':
        return config.get('ICMPSCAN_ACTIVE')
    if kind == 'reminder':
        if not config.get('REPORT_NEW_CONTINUOUS'):
            return False
        return all(db.execute('SELECT 1 FROM Devices WHERE dev_MAC = ? AND dev_NewDevice = 1',
                              (mac,)).fetchone() for mac in devices)
    if kind != 'pialert':
        return False
    # A rendered batch cannot be split safely if a device or alarm was removed.
    for mac, types in devices.items():
        row = db.execute('SELECT dev_AlertEvents, dev_AlertDeviceDown, dev_NewDevice '
                         'FROM Devices WHERE dev_MAC = ?', (mac,)).fetchone()
        # The first alert precedes the preset. The new flag controls whether
        # that alert is still relevant after applying the preset.
        if not row:
            return False
        events, down, new = row
        switches = {'Device Down': down, 'New Device': new}
        if any(not switches.get(event, events) for event in types):
            return False
    return True


def _store(db, kind, html, body, targets, devices, notified, created, due, attempts):
    if kind == 'webservice' and 'WEBGUI' not in targets:
        body = re.sub(r'^Service: ([^\r\n]+)',
                      lambda m: 'Service: ' + service_url_for_log(m.group(1)), body, flags=re.MULTILINE)
    return db.execute("""INSERT INTO Notification_Queue
                         (kind, created, due, attempts, targets, devices, notified, html, body)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                      (kind, created, due, attempts, json.dumps(targets), json.dumps(devices),
                       notified, html if 'MAIL' in targets else '', body)).lastrowid


def _attempt(db, send, job_id, kind, html, body, targets, devices, notified, created, attempts):
    route = 'pialert' if kind == 'reminder' else kind
    results = send(route, html, body, only_channels=set(targets))
    retry = {ch: targets[ch] for ch in targets if results.get(ch) == 'retry'}
    sent = 'sent' in results.values()
    if retry and attempts > len(_RETRY_DELAYS):
        print('    Retry limit reached for {} ({})'.format(kind, ', '.join(retry)))
        retry.clear()
    with _transaction(db):
        db.execute('DELETE FROM Notification_Queue WHERE id = ?', (job_id,))
        if sent and not notified and kind == 'pialert':
            _record_success(db, devices)
        if retry:
            due = int(time.time()) + _RETRY_DELAYS[attempts - 1]
            _store(db, kind, html, body, retry, devices, notified or sent, created, due, attempts)
            print('    Retry scheduled for {} ({})'.format(kind, ', '.join(retry)))
    return results


def deliver(db, send, kind, html, body, config, event_ids=(), reminder_macs=()):
    """Atomically hand off only the selected events before contacting the channels."""
    _ensure_tables(db)
    suffix = '_WEBMON' if kind == 'webservice' else ''
    targets = {ch: _destination(ch, config) for ch in _DESTINATIONS
               if config.get('REPORT_' + ch + suffix)}
    created = int(time.time())
    devices = {mac: [] for mac in reminder_macs}
    if reminder_macs:
        kind = 'reminder'
    with _transaction(db):
        for event_id in event_ids:
            row = db.execute("""SELECT eve_MAC, eve_EventType FROM Events
                                WHERE rowid = ? AND eve_PendingAlertEmail = 1""", (event_id,)).fetchone()
            if row is None:
                # A concurrent scan already claimed part of the batch.
                return
            devices.setdefault(row[0], []).append(row[1])
        db.executemany('UPDATE Events SET eve_PendingAlertEmail = 0 WHERE rowid = ?',
                       [(event_id,) for event_id in event_ids])
        if not targets:
            print('    No notification channel enabled for {}'.format(kind))
            return
        job_id = _store(db, kind, html, body, targets, devices, False, created, created + _LEASE, 1)
    return _attempt(db, send, job_id, kind, html, body, targets, devices, False, created, 1)


def retry_due(db, send, config):
    """Claim due reports before I/O. Stop after two retries, or one hour offline."""
    _ensure_tables(db)
    now = int(time.time())
    expired = db.execute('DELETE FROM Notification_Queue WHERE created < ?', (now - _MAX_AGE,))
    if expired.rowcount:
        print('    Expired notification retries: {}'.format(expired.rowcount))
    jobs = db.execute("""SELECT id, kind, created, attempts, targets, devices, notified, html, body
                         FROM Notification_Queue WHERE due <= ? ORDER BY due, id LIMIT 8""",
                      (now,)).fetchall()
    for job_id, kind, created, attempts, recipients, sources, notified, html, body in jobs:
        claim = db.execute("""UPDATE Notification_Queue SET due = ?, attempts = attempts + 1
                              WHERE id = ? AND due <= ?""", (now + _LEASE, job_id, now))
        if not claim.rowcount:
            continue
        try:
            devices = json.loads(sources)
            targets = {ch: address for ch, address in json.loads(recipients).items()
                       if ch in _DESTINATIONS and address == _destination(ch, config)}
            valid = (isinstance(devices, dict) and all(isinstance(t, list) for t in devices.values())
                     and _eligible(db, kind, devices, config))
        except (ValueError, TypeError, AttributeError):
            valid = False
        if not valid or not targets or attempts > len(_RETRY_DELAYS):
            print('    Discarding obsolete or invalid notification retry')
            db.execute('DELETE FROM Notification_Queue WHERE id = ?', (job_id,))
            continue
        print('    Retrying {} ({})'.format(kind, ', '.join(sorted(targets))))
        _attempt(db, send, job_id, kind, html, body, targets, devices, notified, created, attempts + 1)
