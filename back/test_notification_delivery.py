"""Regression tests with isolated databases, example settings and simulated transports."""
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import smtplib
import sqlite3
import ssl
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from urllib.parse import parse_qs, urlsplit

import requests

BACK = Path(__file__).resolve().parent
ROOT = BACK.parent
sys.path.insert(0, str(BACK))
from config_validation import load_pialert_config_source
from notification_delivery import (CHANNELS, delivery_exit_code, dispatch,
                                   save_report, send_mail)
from notification_http import send_discord_notification, send_ntfy_notification
from telegram_notification import TelegramDeliveryError


class NotificationDeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = (ROOT / 'config/pialert.example.conf').read_text()
        cls.functions = []
        for filename, names in [
                ('pialert.py', ('send_ntfy', 'send_discord', 'sending_notifications')),
                ('pialert_reporting_test.py', ('send_ntfy_test', 'send_discord_test',
                                               'sending_notifications_test'))]:
            tree = ast.parse((BACK / filename).read_text())
            tree.body = [node for node in tree.body if
                         isinstance(node, ast.FunctionDef) and node.name in names]
            cls.functions.append(compile(tree, filename, 'exec'))

    def setUp(self):
        self.cfg = load_pialert_config_source(self.example)
        for channel in CHANNELS:
            self.cfg['REPORT_' + channel] = self.cfg['REPORT_' + channel + '_WEBMON'] = False
        self.cfg.update(NTFY_HOST='https://ntfy.invalid/', NTFY_TOPIC='sensitive-topic',
                        NTFY_PASSWORD='fake-token', NTFY_USER='', SMTP_SERVER='mail.invalid',
                        SMTP_USER='test-login', SMTP_PASS="test\\pass'\"!", REPORT_TO='a@test.invalid',
                        REPORT_FROM='b@test.invalid', SMTP_SSL=False, SMTP_SKIP_TLS=False,
                        SMTP_SKIP_LOGIN=False, SMTP_CA_FILE='',
                        DISCORD_BOT_TOKEN_URL='https://discord.invalid/demo/fake-token?thread_id=1&wait=false')
        self.env = dict(globals(), **self.cfg)
        for code in self.functions:
            exec(code, self.env)
        self.logs = io.StringIO()
        redirect = contextlib.redirect_stdout(self.logs)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def tearDown(self):
        for item in ('sensitive-topic', 'fake-token', 'test-login', self.cfg['SMTP_PASS']):
            self.assertNotIn(item, self.logs.getvalue())

    @mock.patch('requests.post')
    def test_errors_in_both_paths_do_not_claim_success(self, post):
        for name in ('NTFY', 'DISCORD'):
            self.env['REPORT_' + name] = True
            for status, expected in ((401, 'failed'), (429, 'retry'), (500, 'retry'), (302, 'failed')):
                with self.subTest(channel=name, http=status):
                    post.return_value.status_code = status
                    result = self.env['sending_notifications']('pialert', '', 'test')
                    self.assertEqual(result[name], expected)
                    report = {}
                    self.assertEqual(self.env['sending_notifications_test']('Test', report=report), 1)
                    self.assertEqual(report['channels'], {name: expected})
                    self.assertEqual(report['details'][name], 'HTTP ' + str(status))
                    self.assertFalse(post.call_args.kwargs['allow_redirects'])
                    self.assertGreater(post.call_args.kwargs['timeout'], 0)
            self.env['REPORT_' + name] = False
        self.assertNotIn('accepted', self.logs.getvalue())

    @mock.patch('requests.post')
    def test_two_ok_responses_must_acknowledge_messages(self, post):
        self.env.update(REPORT_NTFY=True, REPORT_DISCORD=True)
        post.return_value.status_code = 200
        post.return_value.json.return_value = {}
        self.assertEqual(self.env['sending_notifications_test']('Test'), 1)
        post.return_value.json.return_value = {'id': '123'}
        self.assertEqual(self.env['sending_notifications_test']('Test'), 0)
        ntfy, discord = post.call_args_list[-2:]
        self.assertEqual(ntfy.args[0], 'https://ntfy.invalid/sensitive-topic')
        self.assertEqual(ntfy.kwargs['auth'], (b'', b'fake-token'))
        self.assertEqual(parse_qs(urlsplit(discord.args[0]).query),
                         {'thread_id': ['1'], 'wait': ['true']})

    def test_target_validation_and_retries_only_call_selected_targets(self):
        calls = {name: mock.Mock() for name in CHANNELS}
        self.cfg.update(REPORT_MAIL=True, REPORT_WEBGUI=True, REPORT_NTFY=True,
                        NTFY_TOPIC='replace-with-a-private-topic')
        calls['MAIL'].side_effect = smtplib.SMTPResponseException(450, b'fake-token')
        result = dispatch(self.cfg, 'pialert', calls)
        self.assertEqual((result['WEBGUI'], result['NTFY'], result['MAIL']), ('sent', 'failed', 'retry'))
        calls['NTFY'].assert_not_called()
        calls['MAIL'].side_effect = None
        result = dispatch(self.cfg, 'pialert', calls, only_channels={'MAIL'})
        self.assertEqual(result['WEBGUI'], 'skipped')
        self.assertEqual(result['MAIL'], 'sent')
        calls['WEBGUI'].assert_called_once()

    def test_transient_and_permanent_failures_and_partial_telegram(self):
        self.cfg.update(REPORT_TELEGRAM=True, TELEGRAM_BOT_TOKEN='123:mock', TELEGRAM_CHAT_IDS=['123'])
        for error, expected, code in [
                (requests.Timeout('fake-token'), 'retry', 1),
                (requests.exceptions.SSLError('fake-token'), 'failed', 1),
                (PermissionError('fake-token'), 'failed', 1),
                (smtplib.SMTPAuthenticationError(535, b'fake-token'), 'failed', 1),
                (TelegramDeliveryError('request failed', partial=True), 'failed', 2)]:
            with self.subTest(error=type(error)):
                details = {}
                result = dispatch(self.cfg, 'system', {'TELEGRAM': mock.Mock(side_effect=error)},
                                  details=details)
                self.assertEqual(result['TELEGRAM'], expected)
                self.assertEqual(delivery_exit_code(result, details), code)

    def test_smtp_verifies_identity_for_tls_and_starttls(self):
        for direct in (True, False):
            self.cfg['SMTP_SSL'] = direct
            method = 'SMTP_SSL' if direct else 'SMTP'
            with mock.patch.object(smtplib, method) as constructor:
                smtp = constructor.return_value
                smtp.sendmail.return_value = {}
                send_mail(self.cfg, 'body', '<b>body</b>')
                smtp.login.assert_called_once_with('test-login', self.cfg['SMTP_PASS'])
                self.assertGreater(constructor.call_args.kwargs['timeout'], 0)
                tls = (constructor if direct else smtp.starttls).call_args.kwargs['context']
                self.assertTrue(tls.check_hostname)
                self.assertEqual(tls.verify_mode, ssl.CERT_REQUIRED)
                smtp.quit.assert_called_once()

    def test_smtp_internal_ca_and_plain_local_relay(self):
        self.cfg.update(SMTP_CA_FILE='/test/internal.pem', SMTP_SKIP_LOGIN=True)
        with mock.patch.object(smtplib, 'SMTP') as constructor, mock.patch.object(
                ssl, 'create_default_context') as context:
            smtp = constructor.return_value
            smtp.sendmail.return_value = {}
            send_mail(self.cfg, 'body', '<b>body</b>')
            context.return_value.load_verify_locations.assert_called_once_with(cafile='/test/internal.pem')
            self.cfg['SMTP_SKIP_TLS'] = True
            send_mail(self.cfg, 'body', '<b>body</b>')
            smtp.starttls.assert_called_once()
            smtp.login.assert_not_called()

    def test_same_timestamp_web_reports_do_not_collide_or_change_old_permissions(self):
        with tempfile.TemporaryDirectory() as work, mock.patch('notification_delivery.datetime') as clock:
            clock.now.return_value.strftime.return_value = '20270101-120000000000'
            archive = Path(work, 'archived')
            archive.mkdir()
            old = archive / '20270101-120000000000000_Test.txt'
            old.write_text('old')
            old.chmod(0o600)
            for body in ('one', 'two'):
                save_report(work, 'Test', body)
            files = sorted(Path(work).glob('*_Test.txt'))
            self.assertEqual([path.read_text() for path in files], ['one', 'two'])
            self.assertTrue(all(path.stat().st_mode & 0o777 == 0o640 for path in files))
            self.assertEqual(old.stat().st_mode & 0o777, 0o600)

    def test_cli_and_web_exit_codes_and_journal_with_isolated_config(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            for folder in ('config', 'back', 'db', 'front/reports'):
                (root / folder).mkdir(parents=True)
            for name in ('pialert-cli', 'pialert_reporting_test.py', 'config_validation.py',
                         'service_url_policy.py', 'notification_http.py', 'telegram_notification.py',
                         'notification_delivery.py', 'notification_mail.py'):
                shutil.copyfile(BACK / name, root / 'back' / name)
            shutil.copyfile(ROOT / 'config/version.conf', root / 'config/version.conf')
            db = sqlite3.connect(root / 'db/pialert.db')
            self.addCleanup(db.close)
            db.execute('CREATE TABLE pialert_journal (Journal_DateTime, LogClass, Trigger, LogString, Hash, Additional_Info)')
            # Invalid placeholders must be rejected before attempting external delivery.
            cli = ['bash', str(root / 'back/pialert-cli'), 'reporting_test']
            for gui, invalid, code in [(True, False, 0), (False, True, 1),
                                       (True, True, 2), (False, False, 3)]:
                source = self.example
                settings = {'REPORT_' + channel + suffix: False
                            for channel in CHANNELS for suffix in ('', '_WEBMON')}
                settings.update(PIALERT_PATH=str(root), REPORT_WEBGUI=gui,
                                REPORT_DISCORD=invalid, DISCORD_BOT_TOKEN_URL='')
                for key, value in settings.items():
                    source, count = re.subn('^' + key + r'\s*=.*$', key + ' = ' + repr(value),
                                            source, flags=re.M)
                    self.assertEqual(count, 1, key)
                (root / 'config/pialert.conf').write_text(source)
                env = dict(os.environ, PYTHONPATH='')
                env.pop('TERM', None)
                result = subprocess.run(cli, env=env, capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                self.assertEqual(db.execute('SELECT LogString FROM pialert_journal ORDER BY rowid DESC').fetchone()[0],
                                 'LogStr_052' + str(code))
                result = subprocess.run(cli + ['--json'], env=env, capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                self.assertNotIn('tput:', result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual('WEBGUI' in report['channels'], gui)
                self.assertEqual('DISCORD' in report['channels'], invalid)
            self.assertEqual(db.execute('SELECT count(*) FROM pialert_journal').fetchone()[0], 4)


if __name__ == '__main__':
    unittest.main()
