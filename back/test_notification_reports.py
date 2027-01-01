"""Exercise production reporting functions with SQLite and a simulated SMTP server."""
import ast
import contextlib
import datetime
from email import message_from_string, policy
import glob
import html
import io
import ipaddress
from pathlib import Path
import re
import socket
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

BACK = Path(__file__).resolve().parent
sys.path.insert(0, str(BACK))
import notification_delivery
import notification_mail
import notification_queue
from service_url_policy import service_url_for_log


MAC = '02:00:00:00:00:01'
TOKEN = 'satellite-secret' * 3
DASHBOARD = 'https://monitor.local/office/pialert/?view=alerts&range=week'
DEVICE = 'https://monitor.local/office/pialert/deviceDetails.php?mac='


def report_functions(script, names):
    """Skip the executable's startup, real configuration, DB and scan jobs."""
    path = BACK / script
    tree = ast.parse(path.read_text())
    tree.body = [node for node in tree.body if
                 isinstance(node, ast.FunctionDef) and node.name in names]
    return compile(tree, str(path), 'exec')


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = report_functions('pialert.py', {
            'parse_cron_part', 'continuously_new_email_reporting', 'email_reporting',
            'validate_dhcp_address', 'rogue_dhcp_notification', 'icmphost_monitoring_notification',
            'service_monitoring_notification', 'sending_notifications', 'send_email',
        })
        cls.system = report_functions('pialert_reporting_test.py', {
            'sending_notifications_test', 'send_email',
        })

    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE Satellites(sat_name, sat_token);
            CREATE TABLE Devices(dev_MAC, dev_Name, dev_ScanSource, dev_LastIP,
                dev_FirstConnection, dev_Comments, dev_NewDevice, dev_AlertEvents,
                dev_AlertDeviceDown, dev_LastNotification, dev_Archived, dev_SkipRepeated);
            CREATE TABLE Events(eve_MAC, eve_DateTime, eve_IP, eve_EventType,
                eve_PendingAlertEmail, eve_AdditionalInfo);
            CREATE TABLE Nmap_DHCP_Server(dhcp_server);
            CREATE TABLE ICMP_Mon(icmp_ip, icmp_hostname);
            CREATE TABLE ICMP_Mon_CurrentScan(cur_ip, cur_Present, cur_PresentChanged,
                cur_LastScan, cur_AlertEvents, cur_AlertDown, cur_avgrrt);
            CREATE TABLE Services(mon_URL, mon_Tags);
            CREATE TABLE Services_CurrentScan(cur_URL, cur_DateTime, cur_StatusCode,
                cur_Latency, cur_AlertDown, cur_AlertUp, cur_AlertEvents, cur_StatusChanged,
                cur_LatencyChanged, cur_TargetIP, cur_StatusCode_prev, cur_TargetIP_prev, cur_ssl_fc);
        """)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.queue = mock.Mock()
        self.queue.deliver.side_effect = lambda conn, send, kind, body, text, *args: send(kind, body, text)
        self.env = dict(globals(), PIALERT_BACK_PATH=str(BACK), REPORTPATH_WEBGUI=directory.name + '/',
                        DHCP_SERVER_ADDRESS='192.0.2.1', openDB=mock.Mock(), closeDB=mock.Mock(),
                        sql=self.db.cursor(), sql_connection=self.db, notification_queue=self.queue,
                        startTime=datetime.datetime(2027, 1, 1, 8), SCAN_WEBSERVICES=False, ICMPSCAN_ACTIVE=False,
                        REPORT_DEVICE_URL=DEVICE, REPORT_DASHBOARD_URL=DASHBOARD, SMTP_SERVER='mail.local',
                        REPORT_FROM='sender@local.test', REPORT_TO='recipient@local.test', SMTP_PORT=25,
                        SMTP_SKIP_LOGIN=True, SMTP_SSL=False, SMTP_SKIP_TLS=True)
        for key in notification_delivery.CHANNELS:
            self.env['REPORT_' + key] = self.env['REPORT_' + key + '_WEBMON'] = key == 'MAIL'
        for key in ('dispatch', 'send_mail', 'delivery_exit_code', 'SYSTEM_CATEGORIES'):
            self.env[key] = getattr(notification_delivery, key)
        exec(self.reports, self.env)
        smtp = mock.patch('notification_delivery.smtplib.SMTP')
        self.smtp = smtp.start().return_value
        self.addCleanup(smtp.stop)
        self.smtp.sendmail.return_value = {}

    def run_report(self, name, *args):
        self.smtp.sendmail.reset_mock()
        with contextlib.redirect_stdout(io.StringIO()):
            self.env[name](*args)

    def read_report(self):
        self.smtp.sendmail.assert_called_once()
        msg = message_from_string(self.smtp.sendmail.call_args[0][2], policy=policy.default)
        plain, rich = [part.get_content() for part in msg.iter_parts()]
        self.assertNotIn('<!-- DASHBOARD_LINK -->', rich)
        self.assertEqual(plain.count(DASHBOARD), 1)
        self.assertEqual(rich.count('href="' + html.escape(DASHBOARD) + '"'), 1)
        self.assertEqual(rich.count('Open Pi.Alert Dashboard'), 1)
        return plain, rich

    def test_multiple_icmp_outages_recovery_and_disabled_alerts(self):
        for i in range(1, 8):
            ip = '192.0.2.' + str(i)
            if i != 3:
                self.db.execute('INSERT INTO ICMP_Mon VALUES (?,?)', (ip, '<Host {}>'.format(i)))
            self.db.execute('INSERT INTO ICMP_Mon_CurrentScan VALUES (?,?,?,?,?,?,?)',
                            (ip, i in (4, 6), i != 7, '2027-01-01', i not in (2, 6), i != 5, 5))
        self.run_report('icmphost_monitoring_notification')
        plain, rich = self.read_report()
        for content in (plain, rich):
            for i in range(1, 8):
                self.assertEqual(content.count('192.0.2.' + str(i)), int(i <= 5))
            self.assertIn('No Hostname set', content)
            self.assertIn('Up', content)
        self.assertIn('<Host 1>', plain)
        self.assertIn('&lt;Host 1&gt;', rich)
        self.assertNotIn('<Host', rich)
        self.assertIn('192.0.2.1', plain.split('Host Events')[0])
        self.assertIn('192.0.2.5', plain.split('Host Events')[1])

    def test_service_transitions_with_individual_and_overlapping_switches(self):
        url = 'https://service.test/health?key=private-value'
        self.db.execute('INSERT INTO Services VALUES (?, ?)', (url, 'Tag <&>'))
        self.env['REPORT_WEBGUI_WEBMON'] = True
        self.env['send_webgui'] = mock.Mock()
        for previous, current, down, up, events, heading in [
                (200, 0, 1, 0, 0, 'Services Down'), (0, 200, 0, 1, 0, 'Services Up'),
                (200, 0, 1, 1, 1, 'Services Down'), (0, 200, 1, 1, 1, 'Services Up'),
                (200, 0, 0, 0, 1, 'Services Events'), (0, 204, 1, 1, 1, 'Services Events'),
                (200, 503, 1, 1, 1, 'Services Events'), (0, 204, 0, 1, 0, None),
                (200, 503, 1, 0, 0, None), (200, 200, 1, 1, 1, None)]:
            with self.subTest(previous=previous, current=current, switches=(down, up, events)):
                self.db.execute('DELETE FROM Services_CurrentScan')
                self.db.execute('INSERT INTO Services_CurrentScan VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                                (url, 'now', current, '0.1', down, up, events, previous != current,
                                 current == 0, '192.0.2.8', previous, '', 0))
                self.run_report('service_monitoring_notification')
                if not heading:
                    self.smtp.sendmail.assert_not_called()
                    continue
                plain, rich = self.read_report()
                for content in (plain, rich):
                    self.assertIn(heading, content)
                    self.assertEqual(content.count('https://service.test/health'), 1)
                    self.assertNotIn('private-value', content)
                    self.assertEqual('prev. HTTP Status Code' in content, bool(events))
                self.assertIn('Tag &lt;&amp;&gt;', rich)
                self.assertIn('Tag <&>', plain)
                self.assertIn(url, self.env['send_webgui'].call_args[0][0])

    def test_first_alert_retry_survives_new_device_preset(self):
        self.env.update(notification_queue=notification_queue, NEW_DEVICE_PRESET_EVENTS=False,
                        NEW_DEVICE_PRESET_DOWN=True)
        self.db.execute("INSERT INTO Devices VALUES (?, 'Printer', 'local', '192.0.2.1', 'now', '', 1, 1, 0, NULL, 0, 0)",
                        (MAC,))
        self.db.execute("INSERT INTO Events VALUES (?, 'now', '192.0.2.1', 'New Device', 1, '')", (MAC,))
        self.smtp.sendmail.side_effect = [TimeoutError(), {}]
        with mock.patch('notification_queue.time.time', return_value=1000) as clock:
            self.run_report('email_reporting')
            self.assertEqual(tuple(self.db.execute(
                'SELECT dev_AlertEvents, dev_AlertDeviceDown, dev_LastNotification FROM Devices'
            ).fetchone()), (0, 1, None))
            self.assertEqual(self.db.execute('SELECT count(*) FROM Notification_Queue').fetchone()[0], 1)
            clock.return_value += 300
            self.run_report('email_reporting')
            self.assertIn('Printer', self.read_report()[0])
            self.assertTrue(self.db.execute('SELECT dev_LastNotification FROM Devices').fetchone()[0])
            self.assertEqual(self.db.execute('SELECT count(*) FROM Notification_Queue').fetchone()[0], 0)
            self.db.execute('UPDATE Devices SET dev_NewDevice=0, dev_AlertEvents=1, dev_AlertDeviceDown=0')
            self.run_report('email_reporting')
            self.smtp.sendmail.assert_not_called()
            self.assertEqual(tuple(self.db.execute(
                'SELECT dev_AlertEvents, dev_AlertDeviceDown FROM Devices').fetchone()), (1, 0))

    def test_device_sections_and_internet_event_ids(self):
        self.db.execute('INSERT INTO Satellites VALUES (?,?)', ('Garage & Garden', TOKEN))
        self.db.execute("INSERT INTO Devices VALUES (?, '<Printer>', ?, '192.0.2.1', 'now', '', 1, 1, 1, NULL, 0, 0)",
                        (MAC, 'unknown-secret'))
        for mac, event in [('Internet', 'Internet IP Changed'), ('Internet - ' + TOKEN, 'Device Down'),
                           (MAC, 'New Device'), (MAC, 'Device Down'), (MAC, 'Connected')]:
            self.db.execute("INSERT INTO Events VALUES (?, 'now', '192.0.2.1', ?, 1, '<detail>')", (mac, event))
        self.run_report('email_reporting')
        plain, rich = self.read_report()
        for content in (plain, rich):
            self.assertEqual(content.count('Internet IP Changed'), 1)
            self.assertEqual(content.count('Internet - Garage'), 1)
            self.assertNotIn(TOKEN, content)
            self.assertNotIn('unknown-secret', content)
            self.assertIn('Unknown satellite', content)
        self.assertEqual(rich.count(DEVICE + MAC), 3)
        self.assertIn('&lt;Printer&gt;', rich)
        self.assertIn('&lt;detail&gt;', rich)
        self.assertIn('<Printer>', plain)
        self.assertCountEqual(self.queue.deliver.call_args[0][-1], [1, 2, 3, 4, 5])

    def test_template_tags_in_data_do_not_replace_or_hide_later_rows(self):
        self.db.execute("INSERT INTO Devices VALUES (?, 'Printer <SECTION_EVENTS>', 'local', '192.0.2.1', 'now', '', 1, 1, 1, NULL, 0, 0)",
                        (MAC,))
        self.db.execute("INSERT INTO Events VALUES (?, 'now', '192.0.2.1', 'New Device', 1, '<TABLE_DEVICES_DOWN>')", (MAC,))
        self.db.execute("INSERT INTO Events VALUES (?, 'now', '192.0.2.1', 'Device Down', 1, '')", (MAC,))
        self.run_report('email_reporting')
        plain, rich = self.read_report()
        self.assertEqual(plain.count('Printer <SECTION_EVENTS>'), 2)
        self.assertEqual(plain.count('<TABLE_DEVICES_DOWN>'), 1)
        self.assertEqual(plain.count(MAC), 2)
        self.assertEqual(rich.count('Printer &lt;SECTION_EVENTS&gt;'), 2)
        self.assertIn('Devices Down', plain)

    def test_continuous_reminder_uses_correct_name_mac_and_escaped_comments(self):
        self.db.execute("INSERT INTO Devices VALUES (?, 'printer', 'local', '192.0.2.1', 'now', '<note>', 1, 0, 0, 'now', 1, 24)",
                        (MAC,))
        self.run_report('continuously_new_email_reporting', self.env['startTime'], '* * * * *')
        plain, rich = self.read_report()
        self.assertIn('<note>', plain)
        self.assertIn('href="{}{}">printer</a>'.format(DEVICE, MAC), rich)
        self.assertIn('&lt;note&gt;', rich)
        self.assertNotIn(DASHBOARD, self.env['mail_text'])
        self.assertNotIn(DASHBOARD, self.env['mail_html'])

    def test_rogue_dhcp_report_and_acknowledgement(self):
        self.db.executemany('INSERT INTO Nmap_DHCP_Server VALUES (?)', [('<date>',), ('192.0.2.2',)])
        self.run_report('rogue_dhcp_notification')
        plain, rich = self.read_report()
        self.assertIn('Rogue DHCP Server', plain)
        self.assertIn('&lt;date&gt;', rich)
        report = Path(self.env['REPORTPATH_WEBGUI'], 'Rogue DHCP Server.txt')
        report.touch()
        self.run_report('rogue_dhcp_notification')
        self.smtp.sendmail.assert_not_called()
        report.unlink()
        self.run_report('rogue_dhcp_notification')
        self.read_report()

    def test_system_and_test_email_also_get_a_single_link(self):
        exec(self.system, self.env)
        for kind in ('Test', 'Update', 'noti_Timerstart', 'noti_Timerstop', 'Nmap'):
            with self.subTest(kind=kind):
                self.run_report('sending_notifications_test', kind, '<printer>')
                plain, rich = self.read_report()
                if kind == 'Nmap':
                    self.assertIn('<printer>', plain)
                    self.assertIn('&lt;printer&gt;', rich)

    def test_invalid_urls_leave_content_and_remove_link(self):
        for url in ('', 'javascript:alert(1)', 'https://invalid:bad', 'https://user:pw@host/',
                    'https://site.test/path\nheader', 'https://site.test/" onload="bad'):
            with self.subTest(url=url):
                plain, rich = notification_mail.add_dashboard_link('text', 'body<!-- DASHBOARD_LINK -->', url)
                self.assertEqual((plain, rich), ('text', 'body'))
                row = notification_mail.device_html_row(url, MAC, '<device>')
                self.assertNotIn('href', row)
                self.assertIn('&lt;device&gt;', row)

    def test_device_link_encodes_the_parameter_and_escapes_the_attribute(self):
        row = notification_mail.device_html_row(
            'https://monitor.local/deviceDetails.php?lang=en&mac=', 'odd & "old"', 'Desk & Office')
        self.assertIn('href="https://monitor.local/deviceDetails.php?lang=en&amp;mac=odd%20%26%20%22old%22"', row)
        self.assertIn('Desk &amp; Office', row)
        self.assertNotIn(TOKEN, notification_mail.device_html_row(DEVICE, 'internet - ' + TOKEN, 'Satellite'))
        self.assertNotIn(TOKEN, notification_mail.report_device_id('Internet - ' + TOKEN, {}))

    def test_blank_dashboard_does_not_prevent_both_mail_parts(self):
        self.env['REPORT_DASHBOARD_URL'] = ''
        self.db.execute('INSERT INTO ICMP_Mon_CurrentScan VALUES ("192.0.2.1",0,1,"now",1,1,1)')
        self.run_report('icmphost_monitoring_notification')
        self.smtp.sendmail.assert_called_once()
        msg = message_from_string(self.smtp.sendmail.call_args[0][2], policy=policy.default)
        content = [part.get_content() for part in msg.iter_parts()]
        self.assertEqual(len(content), 2)
        for part in content:
            self.assertIn('192.0.2.1', part)
            self.assertNotIn('DASHBOARD_LINK', part)
            self.assertNotIn('Open Pi.Alert Dashboard', part)


if __name__ == '__main__':
    unittest.main()
