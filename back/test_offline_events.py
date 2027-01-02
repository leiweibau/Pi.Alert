"""Verify the WAN job and regular scan against the same in-memory database."""
import ast
import contextlib
import datetime
import io
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import Mock, patch

import device_vendor
from device_mac import valid_device_id, valid_scan_mac


LOCAL = '02:00:00:00:00:01'
SATELLITE = 'Internet - test-sat'
FUNCTIONS = {
    'check_internet_IP', 'get_previous_internet_IP', 'save_new_internet_IP',
    'save_scanned_devices', 'insert_ext_sources', 'table_exists', 'update_scan_validation',
    'print_scan_stats', 'insert_events', 'update_devices_data_from_scan',
}


class OfflineEventTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).with_name('pialert.py')
        tree = ast.parse(source.read_text())
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS]
        cls.code = compile(tree, str(source), 'exec')

    def setUp(self):
        adapters = patch.dict(sqlite3.adapters)
        adapters.start()
        self.addCleanup(adapters.stop)
        sqlite3.register_adapter(datetime.datetime, str)
        self.db = sqlite3.connect(':memory:', isolation_level=None)
        self.addCleanup(self.db.close)
        device_vendor.register(self.db)
        self.db.create_function('valid_device_id', 1, valid_device_id)
        self.db.create_function('valid_scan_mac', 2, lambda mac, source: valid_scan_mac(mac, source, print))
        self.db.executescript("""
            CREATE TABLE CurrentScan(cur_MAC TEXT COLLATE NOCASE, cur_IP, cur_ScanMethod,
                cur_ScanSource DEFAULT 'local', cur_Vendor, cur_ScanCycle INTEGER,
                PRIMARY KEY(cur_ScanCycle, cur_MAC));
            CREATE TABLE Devices(dev_MAC TEXT PRIMARY KEY, dev_LastIP, dev_ScanSource,
                dev_Name, dev_Vendor DEFAULT 'Test', dev_LastConnection, dev_ScanCycle INTEGER DEFAULT 1,
                dev_AlertEvents DEFAULT 1, dev_AlertDeviceDown DEFAULT 0, dev_PresentLastScan DEFAULT 1,
                dev_Scan_Validation DEFAULT 2, dev_Scan_Validation_State DEFAULT 0);
            CREATE TABLE Events(eve_MAC, eve_IP, eve_DateTime, eve_EventType, eve_AdditionalInfo, eve_PendingAlertEmail);
            CREATE TABLE Satellites(sat_name, sat_token);
            CREATE TABLE Satellites_Network(Sat_MAC, Sat_IP, Sat_Name, Sat_Vendor, Sat_ScanMethod, Sat_Token);
            CREATE TABLE PiHole_Network(PH_MAC, PH_IP, PH_Vendor, PH_Name, PH_LastQuery);
            CREATE TABLE DHCP_Leases(DHCP_Name, DHCP_MAC);
            CREATE TABLE pfsense_Network(PF_MAC, PF_Name, PF_IP, PF_Vendor, PF_Method, PF_Connected);
        """)
        for name, prefix in [('Fritzbox','FB'), ('Mikrotik','MT'), ('Unifi','UF'),
                             ('Openwrt','OWRT'), ('Asuswrt','ASUS')]:
            self.db.execute(f'CREATE TABLE {name}_Network({prefix}_MAC, {prefix}_Name, {prefix}_IP, {prefix}_Vendor)')
        self.db.executemany('INSERT INTO Devices(dev_MAC, dev_LastIP, dev_ScanSource) VALUES (?,?,?)',
                            [('Internet', '192.0.2.1', 'local'), (LOCAL, '192.0.2.2', 'local')])
        self.env = dict(sql=self.db.cursor(), sql_connection=self.db, cycle='1',
                        device_vendor=device_vendor, query_MAC_vendor=Mock(return_value=-1),
                        startTime=datetime.datetime(2026, 1, 1), print_log=Mock(), PRINT_LOG=False,
                        OPNSENSE_ACTIVE=False, SCAN_SUBNETS='--localnet', OFFLINE_MODE=False,
                        local_interface=Mock(return_value=(LOCAL, '192.0.2.2')),
                        get_internet_IP=Mock(return_value='192.0.2.1'), valid_scan_mac=valid_scan_mac,
                        run_nmap_queue_task=Mock(), openDB=Mock(), closeDB=Mock(),
                        LOG_PATH='/test', append_line_to_file=Mock(), DDNS_ACTIVE=False,
                        REPORT_NEW_CONTINUOUS=False, SPEEDTEST_TASK_ACTIVE=False,
                        AUTO_UPDATE_CHECK=False, NewVersion_FrontendNotification=Mock(),
                        AUTO_DB_BACKUP=False, REPORT_TO_ARCHIVE=0)
        exec(self.code, self.env)

    def scan(self, ip_changes=0):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.env['save_scanned_devices']([], 5)
            self.env['print_scan_stats']()
            self.env['insert_events']()
            self.env['update_devices_data_from_scan']()
        self.assertRegex(output.getvalue(), rf'IP Changes\.+: {ip_changes}\n')

    def cron(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.env['check_internet_IP'](), 0)

    def events(self):
        return self.db.execute('SELECT eve_MAC,eve_IP,eve_EventType,eve_PendingAlertEmail FROM Events').fetchall()

    def validation_state(self, mac):
        return self.db.execute('SELECT dev_Scan_Validation_State FROM Devices WHERE dev_MAC=?', (mac,)).fetchone()[0]

    def test_vendor_resolution_and_scan_source_changes(self):
        self.db.execute("UPDATE Devices SET dev_Vendor='(Unknown)' WHERE dev_MAC=?", (LOCAL,))
        self.env['local_interface'].return_value = None
        self.db.execute("""INSERT INTO Satellites_Network(Sat_MAC,Sat_IP,Sat_Token,Sat_ScanMethod,Sat_Vendor)
                           VALUES (?, '192.0.2.2', 'test-sat', 'arp-scan', '(UNKNOWN)')""", (LOCAL,))
        read = "SELECT dev_ScanSource,dev_Vendor FROM Devices WHERE dev_MAC=?"
        self.scan()
        self.assertEqual(self.db.execute(read, (LOCAL,)).fetchone(), ('test-sat', '(unknown)'))
        self.env['query_MAC_vendor'].assert_not_called()
        self.db.execute('DELETE FROM Satellites_Network')
        self.env['query_MAC_vendor'].return_value = 'Local mapping'
        self.env['local_interface'].return_value = (LOCAL, '192.0.2.2')
        self.scan()
        self.env['query_MAC_vendor'].assert_called_once_with(LOCAL)
        self.assertEqual(self.db.execute(read, (LOCAL,)).fetchone(), ('local', 'Local mapping'))

    def test_arp_vendor_replaces_only_placeholders(self):
        self.env['local_interface'].return_value = None
        for saved, incoming, expected in (
                (None, '(Unknown)', '(unknown)'),
                ('(Unknown)', 'ACME', 'ACME'),
                ('(uNkNoWn)', 'ACME', 'ACME'),
                ('(unknown: locally administered)', '(Unknown)', device_vendor.LOCAL),
                ('(unknown)', '(UNKNOWN: LOCALLY ADMINISTERED)', device_vendor.LOCAL),
                (device_vendor.LOCAL, 'ACME', 'ACME'),
                ('My Vendor', 'ACME', 'My Vendor'),
                ('My Vendor', '(Unknown)', 'My Vendor')):
            with self.subTest(saved=saved, incoming=incoming):
                self.db.execute('UPDATE Devices SET dev_Vendor=? WHERE dev_MAC=?', (saved, LOCAL))
                self.env['save_scanned_devices']([dict(mac=LOCAL, hw=incoming, ip='192.0.2.2')], 5)
                self.env['update_devices_data_from_scan']()
                self.assertEqual(self.db.execute('SELECT dev_Vendor FROM Devices WHERE dev_MAC=?',
                                                 (LOCAL,)).fetchone()[0], expected)
                self.assertEqual(self.db.execute('SELECT cur_Vendor FROM CurrentScan WHERE cur_MAC=?',
                                                 (LOCAL,)).fetchone()[0], device_vendor.normalize(incoming))

    def test_scan_first_and_cron_first(self):
        for cron_first in (True, False):
            with self.subTest(cron_first=cron_first):
                self.env['OFFLINE_MODE'] = True
                self.env['get_internet_IP'].reset_mock()
                self.cron()
                self.scan()
                self.scan()
                self.env['get_internet_IP'].assert_not_called()
                self.assertEqual(self.env['get_previous_internet_IP'](), 'Offline Mode')
                self.assertEqual(self.validation_state('Internet'), 0)
                self.assertEqual(self.validation_state(LOCAL), 0)
                self.env['OFFLINE_MODE'] = False
                self.env['get_internet_IP'].return_value = '192.0.2.20'
                if cron_first:
                    self.cron()
                self.scan()
                self.cron()
                self.assertEqual(self.env['get_previous_internet_IP'](), '192.0.2.20')
                self.assertEqual(self.events(), [])
                self.env['append_line_to_file'].assert_not_called()

    def test_real_wan_change_respects_alert_preference(self):
        for alert in (0, 1):
            self.db.execute("UPDATE Devices SET dev_AlertEvents=? WHERE dev_MAC='Internet'", (alert,))
            ip = '192.0.2.' + str(10 + alert)
            self.env['get_internet_IP'].return_value = ip
            self.cron()
            self.cron()
            self.scan()
            self.assertEqual(self.events(), [('Internet', ip, 'Internet IP Changed', alert)])
            self.env['append_line_to_file'].assert_called_once_with(
                '/test/IP_changes.log', f'2026-01-01 00:00:00\t{ip}\n')
            self.env['append_line_to_file'].reset_mock()
            self.db.execute('DELETE FROM Events')

    def test_satellite_and_local_changes_survive_mode_switch(self):
        self.db.execute("INSERT INTO Devices(dev_MAC, dev_LastIP, dev_ScanSource) VALUES (?, '192.0.2.3', 'test-sat')", (SATELLITE,))
        self.db.execute("""INSERT INTO Satellites_Network(Sat_MAC, Sat_IP, Sat_Token, Sat_ScanMethod)
                           VALUES (?, '192.0.2.4', 'test-sat', 'Internet Check')""", (SATELLITE,))
        self.env['OFFLINE_MODE'] = True
        self.env['local_interface'].return_value = LOCAL, '192.0.2.5'
        self.scan(ip_changes=2)
        self.assertCountEqual(self.events(), [(LOCAL, '192.0.2.5', 'IP Changed', 1),
                                              (SATELLITE, '192.0.2.4', 'Internet IP Changed', 1)])

    def test_failed_wan_lookup_is_still_validated(self):
        self.env['get_internet_IP'].return_value = ''
        self.scan()
        self.assertEqual(self.validation_state('Internet'), 1)
        self.env['get_internet_IP'].return_value = '192.0.2.7'
        self.scan(ip_changes=1)
        self.assertEqual(self.events(), [('Internet', '192.0.2.7', 'Internet IP Changed', 1)])
        self.assertEqual(self.validation_state('Internet'), 0)

    def test_returning_local_host_resets_pending_validation(self):
        self.env['OFFLINE_MODE'] = True
        self.env['local_interface'].return_value = None
        self.scan()
        self.assertEqual(self.validation_state(LOCAL), 1)
        self.env['local_interface'].return_value = LOCAL, '192.0.2.2'
        self.scan()
        self.assertEqual(self.validation_state(LOCAL), 0)
        self.assertEqual(self.db.execute('SELECT cur_ScanMethod FROM CurrentScan WHERE cur_MAC=?',
                                         (LOCAL,)).fetchone()[0], 'local_MAC')
        self.assertEqual(self.events(), [])


if __name__ == '__main__':
    unittest.main()
