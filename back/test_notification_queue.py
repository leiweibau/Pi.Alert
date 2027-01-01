"""Reproduce the lost alarms and exercise routing without contacting a server."""
import ast
import contextlib
import html
import io
from pathlib import Path
import re
import sqlite3
import unittest
from unittest import mock

import config_validation
import notification_delivery
import notification_queue
from config_editor import mask_config_source, prepare_editor_candidate
from service_url_policy import service_url_for_log


BACK = Path(__file__).resolve().parent
EXAMPLE = (BACK.parent / 'config/pialert.example.conf').read_text()
MAC = '02:00:00:00:00:01'


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:', isolation_level=None)
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE Events(eve_MAC, eve_EventType, eve_PendingAlertEmail DEFAULT 1);
            CREATE TABLE Devices(dev_MAC TEXT PRIMARY KEY, dev_LastNotification, dev_SkipRepeated,
                                 dev_AlertEvents, dev_AlertDeviceDown, dev_NewDevice);
            INSERT INTO Devices VALUES ('02:00:00:00:00:01', NULL, 24, 1, 1, 1);
            INSERT INTO Events(eve_MAC,eve_EventType) VALUES ('02:00:00:00:00:01','Connected');
        """)
        self.config = dict(REPORT_MAIL=True, REPORT_WEBGUI=True, REPORT_TO='admin@local.test',
                           REPORT_NEW_CONTINUOUS=True, SCAN_WEBSERVICES=True, ICMPSCAN_ACTIVE=True)
        self.sender = mock.Mock(return_value={'MAIL': 'sent'})
        clock = mock.patch('notification_queue.time.time', return_value=1000)
        self.clock = clock.start()
        self.addCleanup(clock.stop)
        logs = contextlib.redirect_stdout(io.StringIO())
        logs.__enter__()
        self.addCleanup(logs.__exit__, None, None, None)

    def send(self, kind='pialert', ids=(1,), reminder=()):
        return notification_queue.deliver(self.db, self.sender, kind, 'html', 'message',
                                          self.config, ids, reminder)

    def tick(self, seconds=300):
        self.clock.return_value += seconds
        notification_queue.retry_due(self.db, self.sender, self.config)

    def read(self, sql):
        return self.db.execute(sql).fetchone()[0]

    def last(self):
        return self.read('SELECT dev_LastNotification FROM Devices')

    def queued(self):
        return self.read('SELECT count(*) FROM Notification_Queue')

    def test_only_selected_events_and_separate_down_window(self):
        self.db.execute("INSERT INTO Events(eve_MAC,eve_EventType) VALUES (?, 'Device Down')", (MAC,))
        self.send()
        self.assertTrue(self.last())
        self.db.execute("INSERT INTO Events(eve_MAC,eve_EventType) VALUES (?, 'IP Changed')", (MAC,))
        notification_queue.suppress_repeats(self.db)
        self.assertEqual(self.db.execute("SELECT rowid FROM Events WHERE eve_PendingAlertEmail").fetchall(), [(2,)])
        self.send(ids=(2,))
        self.db.execute("INSERT INTO Events(eve_MAC,eve_EventType) VALUES (?, 'Device Down')", (MAC,))
        notification_queue.suppress_repeats(self.db)
        self.assertEqual(self.read('SELECT sum(eve_PendingAlertEmail) FROM Events'), 0)

    def test_false_success_and_no_target_never_suppress_later_alarm(self):
        self.sender.return_value = {'MAIL': 'failed', 'WEBGUI': 'failed'}
        self.send()
        self.assertIsNone(self.last())
        self.assertEqual(self.queued(), 0)
        self.db.execute("INSERT INTO Events(eve_MAC,eve_EventType) VALUES (?, 'Device Down')", (MAC,))
        notification_queue.suppress_repeats(self.db)
        self.assertEqual(self.read('SELECT eve_PendingAlertEmail FROM Events WHERE rowid=2'), 1)
        self.config.update(REPORT_MAIL=False, REPORT_WEBGUI=False)
        self.send(ids=(2,))
        self.assertEqual(self.sender.call_count, 1)
        self.assertIsNone(self.last())
        self.assertEqual(self.read('SELECT sum(eve_PendingAlertEmail) FROM Events'), 0)
        self.assertEqual(self.queued(), 0)

    def test_transient_failure_retries_only_the_failing_channel(self):
        self.sender.return_value = {'MAIL': 'retry', 'WEBGUI': 'sent'}
        self.send()
        self.assertTrue(self.last())
        self.db.execute("UPDATE Devices SET dev_LastNotification='2027-01-01 03:00'")
        self.sender.return_value = {'MAIL': 'sent', 'WEBGUI': 'skipped'}
        self.tick(299)
        self.assertEqual(self.sender.call_count, 1)
        self.tick(1)
        self.assertEqual(self.sender.call_args[1]['only_channels'], {'MAIL'})
        self.assertEqual(self.last(), '2027-01-01 03:00')
        self.assertEqual(self.queued(), 0)

    def test_retry_limit_and_cooldown(self):
        self.sender.return_value = {'MAIL': 'retry'}
        self.send()
        self.assertIsNone(self.last())
        self.tick()
        self.tick(599)
        self.assertEqual(self.sender.call_count, 2)
        self.tick(1)
        self.tick(600)
        self.assertEqual(self.sender.call_count, 3)
        self.assertIsNone(self.last())
        self.assertEqual(self.queued(), 0)
        self.db.execute("UPDATE Events SET eve_PendingAlertEmail=1")
        self.send()
        self.sender.return_value = {'MAIL': 'sent'}
        self.tick()
        self.assertTrue(self.last())
        self.assertEqual(self.queued(), 0)

    def test_handoff_survives_interrupted_worker_without_holding_db_lock(self):
        def stop(*_, **kwargs):
            self.assertFalse(self.db.in_transaction)
            self.assertEqual(self.queued(), 1)
            raise InterruptedError()
        self.sender.side_effect = stop
        with self.assertRaises(InterruptedError):
            self.send()
        self.sender.side_effect = None
        self.send()
        self.assertEqual(self.sender.call_count, 1)
        self.tick(900)
        self.assertEqual(self.sender.call_count, 2)
        self.assertTrue(self.last())
        self.assertEqual(self.queued(), 0)

    def test_disabled_source_changed_account_and_expiry(self):
        self.sender.return_value = {'MAIL': 'retry'}
        self.send()
        self.send('icmp_mon', ())
        self.send(ids=(), reminder=(MAC,))
        self.config.update(ICMPSCAN_ACTIVE=False, REPORT_NEW_CONTINUOUS=False)
        self.db.execute("UPDATE Devices SET dev_AlertEvents=0")
        self.tick()
        self.assertEqual(self.sender.call_count, 3)
        self.assertEqual(self.queued(), 0)
        self.config.update(ICMPSCAN_ACTIVE=True)
        for key in ('REPORT_TO', 'SMTP_USER'):
            self.send('icmp_mon', ())
            self.config[key] = 'changed@local.test'
            self.tick()
            self.assertEqual(self.queued(), 0)
        self.send('icmp_mon', ())
        self.tick(3601)
        self.assertEqual(self.sender.call_count, 6)
        self.assertEqual(self.queued(), 0)

    def test_removed_new_flag_and_deleted_device_cancel_batches(self):
        self.sender.return_value = {'MAIL': 'retry'}
        self.send(ids=(), reminder=(MAC,))
        self.db.execute("INSERT INTO Events(eve_MAC,eve_EventType) VALUES (?, 'New Device')", (MAC,))
        self.send(ids=(2,))
        self.db.execute("UPDATE Devices SET dev_NewDevice=0")
        self.tick()
        self.send()
        self.db.execute('DELETE FROM Devices')
        self.tick()
        self.assertEqual(self.sender.call_count, 3)
        self.assertEqual(self.queued(), 0)

    def test_webservice_does_not_store_query_for_external_retry(self):
        self.config.update(REPORT_MAIL_WEBMON=True)
        self.sender.return_value = {'MAIL': 'retry'}
        notification_queue.deliver(self.db, self.sender, 'webservice', 'safe',
                                   'Service: https://service.test/login?token=private', self.config)
        self.assertNotIn('private', self.read('SELECT body FROM Notification_Queue'))
        self.db.execute("UPDATE Notification_Queue SET targets='broken'")
        self.tick()
        self.assertEqual(self.queued(), 0)


class RoutingTests(unittest.TestCase):
    def test_252_routes(self):
        env = dict(vars(notification_delivery), html=html, re=re, service_url_for_log=service_url_for_log)
        for file, function in [('pialert.py', 'sending_notifications'),
                               ('pialert_reporting_test.py', 'sending_notifications_test')]:
            tree = ast.parse((BACK / file).read_text())
            tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == function]
            exec(compile(tree, file, 'exec'), env)
        channels = notification_delivery.CHANNELS
        routes = ('pialert', 'icmp_mon', 'rogue_dhcp', 'webservice', 'Test',
                  'Update', 'noti_Timerstart', 'noti_Timerstop', 'Nmap')
        with mock.patch('notification_delivery.validate_notification_target'), contextlib.redirect_stdout(io.StringIO()):
            for channel in channels:
                for flags in range(4):
                    for mode in routes:
                        calls = []
                        system = mode in routes[4:]
                        for ch in channels:
                            env['REPORT_'+ch] = ch == channel and bool(flags & 1)
                            env['REPORT_'+ch+'_WEBMON'] = ch == channel and bool(flags & 2)
                            method = 'send_' + ('email' if ch == 'MAIL' else ch.lower())
                            if system and ch != 'MAIL':
                                method += '_test'
                            env[method] = lambda *a, name=ch: calls.append(name)
                        if system:
                            env['sending_notifications_test'](mode, 'Test')
                        else:
                            env['sending_notifications'](mode, 'html', 'message')
                        active = flags if system else flags & (2 if mode == 'webservice' else 1)
                        self.assertEqual(calls, [channel] if active else [], (mode, flags, channel))


class TargetValidationTests(unittest.TestCase):
    def test_literal_mail_credentials_and_masked_webhook(self):
        cfg = config_validation.load_pialert_config_source(EXAMPLE)
        cfg.update(REPORT_MAIL=True, SMTP_SERVER='relay.local', SMTP_USER='sender',
                   REPORT_FROM='<alerts@local.test>', REPORT_TO='ops@local.test')
        for password in ('   ', "  #abc'\\'  ", '<password>', 'a***b'):
            cfg['SMTP_PASS'] = password
            config_validation.validate_loaded_config(cfg)
            self.assertEqual(cfg['SMTP_PASS'], password)
        cfg.update(REPORT_DISCORD=True, DISCORD_BOT_TOKEN_URL='https://discord.test/api/webhooks/123/a***b')
        with self.assertRaises(config_validation.ConfigValidationError) as error:
            config_validation.validate_loaded_config(cfg)
        self.assertNotIn('a***b', str(error.exception))

    def test_example_rejects_enabling_unconfigured_destinations(self):
        for channel in ('MAIL', 'TELEGRAM', 'PUSHOVER', 'PUSHSAFER', 'NTFY', 'DISCORD', 'TO_MQTT'):
            for suffix in (('',) if channel == 'TO_MQTT' else ('', '_WEBMON')):
                with self.subTest(channel=channel, suffix=suffix):
                    key = 'REPORT_' + channel + suffix
                    cfg = config_validation.load_pialert_config_source(EXAMPLE)
                    cfg[key] = True
                    with self.assertRaises(config_validation.ConfigValidationError):
                        config_validation.validate_loaded_config(cfg)

    def test_legacy_config_repair_and_secret_roundtrip(self):
        source = EXAMPLE.replace('REPORT_NTFY                = False', 'REPORT_NTFY                = True')
        masked = mask_config_source(source)
        with self.assertRaises(config_validation.ConfigValidationError):
            prepare_editor_candidate(masked, source, str(BACK.parent))
        submitted = re.sub('^NTFY_TOPIC +.*$', "NTFY_TOPIC = 'new-topic-123'", masked, flags=re.M)
        url = 'https://discord.test/api/webhooks/123/private'
        submitted = re.sub('^DISCORD_BOT_TOKEN_URL +.*$', 'DISCORD_BOT_TOKEN_URL = '+repr(url), submitted, flags=re.M)
        candidate, _ = prepare_editor_candidate(submitted, source, str(BACK.parent))
        masked = mask_config_source(candidate)
        self.assertNotIn('new-topic-123', masked)
        self.assertNotIn('private', masked)
        saved, meta = prepare_editor_candidate(masked, candidate, str(BACK.parent))
        self.assertEqual(meta['changed_secrets'], [])
        self.assertEqual(config_validation.load_pialert_config_source(saved)['DISCORD_BOT_TOKEN_URL'], url)

    def test_legacy_telegram_local_smtp_and_ntfy_token(self):
        cfg = config_validation.load_pialert_config_source(EXAMPLE)
        cfg.update(REPORT_TELEGRAM=True, TELEGRAM_BOT_TOKEN_URL='telegram://1234:abc@telegram?chats=12345',
                   REPORT_NTFY_WEBMON=True, NTFY_TOPIC='private-01', NTFY_PASSWORD='tk_example',
                   REPORT_MAIL=True, SMTP_SERVER='relay.local', SMTP_SKIP_LOGIN=True,
                   REPORT_FROM='Pi.Alert <alerts@local.test>', REPORT_TO='ops@local.test')
        config_validation.validate_loaded_config(cfg)
        cfg['SMTP_CA_FILE'] = 'relative/path'
        with self.assertRaises(config_validation.ConfigValidationError):
            config_validation.validate_loaded_config(cfg)


if __name__ == '__main__':
    unittest.main()
