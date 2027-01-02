"""Router imports with simulated clients and local vendor files."""
import ast
import contextlib
import io
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import device_vendor
from device_mac import valid_mac, valid_scan_mac


class ImportVendorTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.custom = Path(work.name, 'user_vendors.txt')
        self.vendors = Path(work.name, 'ieee-oui.txt')
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        device_vendor.register(self.db)
        self.db.executescript("""
            CREATE TABLE Devices(dev_MAC TEXT PRIMARY KEY, dev_Vendor, dev_ScanSource DEFAULT 'local');
            CREATE TABLE Fritzbox_Network(FB_MAC, FB_IP, FB_Name, FB_Vendor);
            CREATE TABLE Mikrotik_Network(MT_MAC, MT_IP, MT_Name, MT_Vendor);
            CREATE TABLE Unifi_Network(UF_MAC, UF_IP, UF_Name, UF_Vendor);
        """)
        # Load the same functions as a scan without reading the live config.
        path = Path(__file__).with_name('pialert.py')
        source = ast.parse(path.read_text())
        functions = {'query_MAC_vendor', 'lookup_import_vendor', 'update_devices_MAC_vendors', 'read_fritzbox_active_hosts',
                     'read_mikrotik_leases', 'read_unifi_clients'}
        source.body = [f for f in source.body if isinstance(f, ast.FunctionDef) and f.name in functions]
        self.lookup = Mock()
        self.env = dict(os=os, subprocess=subprocess, valid_scan_mac=valid_scan_mac,
                        device_vendor=device_vendor, valid_mac=valid_mac, PIALERT_BACK_PATH=work.name,
                        openDB=Mock(), closeDB=Mock(),
                        PIALERT_DB_PATH=work.name, VENDORS_DB=str(self.vendors),
                        OFFLINE_MODE=True, MacLookup=self.lookup, sql=self.db.cursor(),
                        requests=Mock(), InsecureRequestWarning=Warning, print_log=Mock())
        for router in ('FRITZBOX', 'MIKROTIK', 'UNIFI'):
            self.env[router + '_ACTIVE'] = True
            for key in ('_IP', '_USER', '_PASS'):
                self.env[router + key] = 'test'
        exec(compile(source, str(path), 'exec'), self.env)

    def import_vendors(self):
        fritz, mikrotik, unifi = Mock(), Mock(), Mock()
        fritz.return_value.get_hosts_info.return_value = [
            {'status': True, 'mac': '00:AA:BB:01:23:45', 'ip': '192.0.2.1', 'name': 'phone'}]
        leases = mikrotik.return_value.get_api.return_value.get_resource.return_value
        leases.get.return_value = [{'active-mac-address': '00-aa-bb-02-34-56', 'active-address': '192.0.2.2'}]
        unifi.return_value.get_clients.return_value = [
            {'mac': '00aa.bb03.4567'}, {'mac': '00:aa:bb:04:56:78', 'oui': 'Controller'}]
        with patch.dict(sys.modules, {
            'fritzconnection.lib.fritzhosts': SimpleNamespace(FritzHosts=fritz),
            'routeros_api': SimpleNamespace(RouterOsApiPool=mikrotik),
            'pyunifi.controller': SimpleNamespace(Controller=unifi),
        }):
            self.env['read_fritzbox_active_hosts']()
            self.env['read_mikrotik_leases']()
            self.env['read_unifi_clients']()
        return {row[0]: row[1] for row in self.db.execute("""
            SELECT FB_MAC, FB_Vendor FROM Fritzbox_Network UNION ALL
            SELECT MT_MAC, MT_Vendor FROM Mikrotik_Network UNION ALL
            SELECT UF_MAC, UF_Vendor FROM Unifi_Network
        """)}

    def assert_vendors(self, fritz, mikrotik, unifi):
        self.assertEqual(self.import_vendors(), {
            '00:aa:bb:01:23:45': fritz,
            '00-aa-bb-02-34-56': mikrotik,
            '00aa.bb03.4567': unifi,
            '00:aa:bb:04:56:78': 'Controller',
        })

    def test_offline_import_prefers_custom_and_controller_vendors(self):
        self.custom.write_text('00AABB01\tCustom\n')
        self.vendors.write_text('00AABB\tLocal\n')
        self.assert_vendors('Custom', 'Local', 'Local')
        self.lookup.assert_not_called()

    def test_offline_missing_files_preserve_devices(self):
        self.assert_vendors('(unknown)', '(unknown)', '(unknown)')
        self.assertEqual(self.env['lookup_import_vendor']('invalid'), '(unknown)')
        self.lookup.assert_not_called()

    def test_offline_unreadable_vendor_data_preserves_devices(self):
        self.vendors.write_bytes(b'00AABB\t\xff\n')
        self.assert_vendors('(unknown)', '(unknown)', '(unknown)')
        self.lookup.assert_not_called()

    def test_online_keeps_library_lookup_and_fallback(self):
        self.env['OFFLINE_MODE'] = False
        self.lookup.return_value.lookup.side_effect = ['Online', LookupError(), 'Online']
        self.assert_vendors('Online', '(unknown)', 'Online')
        self.assertEqual(self.lookup.call_count, 3)

    def test_import_marker_variants_are_canonical(self):
        self.env['OFFLINE_MODE'] = False
        self.lookup.return_value.lookup.side_effect = [
            '(Unknown)', '(UNKNOWN: LOCALLY ADMINISTERED)', ' (UnKnOwN) ']
        self.assert_vendors('(unknown)', device_vendor.LOCAL, '(unknown)')

    def test_regular_and_scheduled_lookup_handle_both_cases_and_preserve_known_names(self):
        names = [None, '', '(unknown)', '(Unknown)', '(UNKNOWN)', ' (UnKnown) ',
                 '(Unknown: locally administered)', '(unknown: locally administered)',
                 'My Vendor', 'Unknown', '(unknown) Hardware', '  Mixed CASE  ']
        self.db.executemany('INSERT INTO Devices(dev_MAC,dev_Vendor) VALUES (?,?)',
                            [('00:aa:bb:00:00:%02x' % i, name) for i, name in enumerate(names)])
        self.db.execute("INSERT INTO Devices VALUES ('00:aa:bb:01:01:01','(Unknown)','satellite')")
        self.db.execute("INSERT INTO Devices VALUES ('Internet',NULL,'local'), ('Internet - sat','','satellite')")
        self.vendors.write_text('00AABB\tVendor\n')
        self.custom.write_text('00AABB00\tOverride\n')
        read = 'SELECT dev_Vendor FROM Devices ORDER BY rowid'
        original = self.db.execute('SELECT * FROM Devices').fetchall()
        for regular in (True, False):
            with self.subTest(regular=regular):
                self.db.execute('DELETE FROM Devices')
                self.db.executemany('INSERT INTO Devices VALUES (?,?,?)', original)
                if regular:
                    device_vendor.refresh(self.db.cursor(), self.env['query_MAC_vendor'], local_only=True)
                else:
                    self.env['OFFLINE_MODE'] = False
                    with patch.object(subprocess, 'check_output'), contextlib.redirect_stdout(io.StringIO()):
                        self.env['update_devices_MAC_vendors']()
                    self.lookup.return_value.update_vendors.assert_called_once()
                self.assertEqual([r[0] for r in self.db.execute(read)],
                                 ['Override'] * 8 + names[8:] + ['(unknown)' if regular else 'Vendor', None, ''])

    def test_no_match_keeps_marker_and_repeated_scan_does_not_rewrite_rows(self):
        self.db.executemany('INSERT INTO Devices VALUES (?,?,?)', [
            ('00:aa:bb:11:22:33', '(Unknown)', 'local'),
            ('00:aa:bb:11:22:34', '(UNKNOWN: LOCALLY ADMINISTERED)', 'local'),
            ('00:aa:bb:11:22:35', '(UNKNOWN)', 'satellite')])
        lookup = Mock(return_value='(Unknown)')
        device_vendor.refresh(self.db.cursor(), lookup, local_only=True)
        self.assertEqual(lookup.call_count, 2)
        self.assertEqual([r[0] for r in self.db.execute('SELECT dev_Vendor FROM Devices ORDER BY rowid')],
                         ['(unknown)', device_vendor.LOCAL, '(unknown)'])
        changes = self.db.total_changes
        device_vendor.refresh(self.db.cursor(), lookup, local_only=True)
        self.assertEqual(self.db.total_changes, changes)

    def test_vendor_entered_during_lookup_wins(self):
        self.db.execute("INSERT INTO Devices VALUES ('00:aa:bb:11:22:33','(Unknown)','local')")

        def lookup(mac):
            self.db.execute("UPDATE Devices SET dev_Vendor='Manual' WHERE dev_MAC=?", (mac,))
            return 'Lookup'

        self.assertEqual(device_vendor.refresh(self.db.cursor(), lookup, local_only=True), (0, 0, 0))
        self.assertEqual(self.db.execute('SELECT dev_Vendor FROM Devices').fetchone()[0], 'Manual')


if __name__ == '__main__':
    unittest.main()
