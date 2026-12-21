"""Exercise the real scan functions with a synthetic satellite and isolated SQLite DB."""
import ast
import datetime
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from device_mac import local_interface, valid_device_id, valid_scan_mac


MAC = 'b8:27:eb:05:c0:94'
BAD = 'rtnetlink answers: network is unreachable\n' + MAC
SAT = 'sat_01-a'
WAN = 'Internet - ' + SAT


class DeviceMacTests(unittest.TestCase):
    def test_whole_field(self):
        for value in (MAC, MAC.upper(), MAC.replace(':', '-'), 'aabb.ccdd.eeff', 'Internet', WAN):
            self.assertTrue(valid_device_id(value), value)
        for value in (None, '', '  ', 1, [], BAD, MAC + '\n', 'Internet - ', 'InternetXYZ',
                      WAN + '\n', 'Internet - a b', 'Internet - ' + 'a' * 118, 'aa:bb:cc:dd:ee:gg'):
            self.assertFalse(valid_device_id(value), value)

    @patch('device_mac.subprocess.run')
    def test_route_failure_and_bad_output(self, run):
        logs = []
        run.side_effect = subprocess.CalledProcessError(2, 'ip', stderr=BAD.encode())
        self.assertIsNone(local_interface(logs.append))
        self.assertEqual(run.call_count, 1)
        self.assertTrue(run.call_args.kwargs['check'])
        self.assertEqual(run.call_args.kwargs['stderr'], subprocess.PIPE)
        route = subprocess.CompletedProcess([], 0, b'[{"dev":"eth0","prefsrc":"192.0.2.1"}]')
        for value in (BAD, MAC.upper()):
            run.side_effect = [route, subprocess.CompletedProcess([], 0, json.dumps([{'address': value}]), b'error')]
            self.assertEqual(local_interface(logs.append), None if value == BAD else (MAC, '192.0.2.1'))
        for output in (b'[]', b'error', b'[{"dev":"eth0","prefsrc":"invalid"}]'):
            run.side_effect = [subprocess.CompletedProcess([], 0, output)]
            self.assertIsNone(local_interface(logs.append))
        self.assertNotIn(BAD, '\n'.join(logs))

    def test_scan_to_devices_and_events(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work) / 'front/satellites'
            root.mkdir(parents=True)
            results = [
                {'cur_ScanMethod': 'local_MAC', 'cur_MAC': BAD},
                {'cur_ScanMethod': 'arp-scan', 'cur_MAC': None},
                {'cur_ScanMethod': 'arp-scan', 'cur_MAC': 'Internet'},
                {'cur_ScanMethod': 'Pi-hole DHCP', 'cur_hwaddr': BAD},
                {'cur_ScanMethod': 'Internet Check', 'cur_MAC': 'Internet - other'},
                {'cur_ScanMethod': 'Internet Check', 'cur_MAC': WAN, 'cur_IP': '192.0.2.1'},
                {'cur_ScanMethod': 'arp-scan', 'cur_MAC': MAC.upper(), 'cur_IP': '192.0.2.2',
                 'cur_hostname': 'test', 'cur_Vendor': 'Test'},
                {'cur_ScanMethod': 'Pi-hole DHCP', 'cur_hwaddr': '02:00:00:00:00:03',
                 'cur_name': 'lease', 'cur_ip': '192.0.2.3', 'cur_clientid': '*', 'cur_expires': 123},
            ]
            (root / (SAT + '.json')).write_text(json.dumps({
                'satellite_meta_data': [{'hostname': 'test'}], 'scan_results': results}))
            functions = {'openDB', 'adapt_datetime', 'process_satellites', 'save_scanned_devices', 'update_scan_validation',
                         'insert_ext_sources', 'table_exists', 'create_new_devices', 'insert_events'}
            path = Path(__file__).with_name('pialert.py')
            module = ast.parse(path.read_text())
            module.body = [f for f in module.body if isinstance(f, ast.FunctionDef) and f.name in functions]
            logs = []
            env = dict(globals(), DB_PATH=':memory:', PIALERT_PATH=work, sql_connection=None,
                       cycle='1', print_log=logs.append, PRINT_LOG=False, OPNSENSE_ACTIVE=False,
                       OFFLINE_MODE=True, local_interface=lambda log: None, startTime=datetime.datetime.now())
            exec(compile(module, str(path), 'exec'), env)
            adapters = patch.dict(sqlite3.adapters)
            adapters.start()
            self.addCleanup(adapters.stop)
            sqlite3.register_adapter(datetime.datetime, env['adapt_datetime'])
            env['openDB']()
            db = env['sql_connection']
            self.addCleanup(db.close)
            db.executescript("""
                CREATE TABLE Satellites(sat_token, sat_name, sat_lastupdate, sat_remote_version, sat_conf_scan_arp,
                    sat_conf_scan_fritzbox, sat_conf_scan_mikrotik, sat_conf_scan_unifi, sat_conf_scan_openwrt,
                    sat_conf_scan_asuswrt, sat_conf_scan_pihole_net, sat_conf_scan_pihole_dhcp, sat_conf_scan_pfsense,
                    sat_conf_scan_opnsense, sat_conf_scan_adguard, sat_host_data);
                CREATE TABLE Satellites_Network(Sat_MAC, Sat_IP, Sat_Name, Sat_Vendor, Sat_ScanMethod, Sat_Token);
                CREATE TABLE DHCP_Leases(DHCP_DateTime, DHCP_MAC, DHCP_IP, DHCP_Name, DHCP_MAC2);
                CREATE TABLE PiHole_Network(PH_MAC, PH_IP, PH_Vendor, PH_Name, PH_LastQuery);
                CREATE TABLE pfsense_Network(PF_MAC, PF_IP, PF_Vendor, PF_Method, PF_Connected);
                CREATE TABLE CurrentScan(cur_MAC TEXT COLLATE NOCASE, cur_IP, cur_ScanMethod, cur_ScanSource,
                    cur_Vendor, cur_ScanCycle INTEGER, PRIMARY KEY(cur_ScanCycle, cur_MAC));
                CREATE TABLE Devices(dev_MAC, dev_Name, dev_Vendor, dev_LastIP, dev_FirstConnection, dev_LastConnection,
                    dev_ScanCycle, dev_AlertEvents, dev_AlertDeviceDown, dev_PresentLastScan, dev_ScanSource,
                    dev_Scan_Validation, dev_Scan_Validation_State);
                CREATE TABLE Events(eve_MAC, eve_IP, eve_DateTime, eve_EventType, eve_AdditionalInfo, eve_PendingAlertEmail);
            """)
            for name, prefix in [('Fritzbox','FB'), ('Mikrotik','MT'), ('Unifi','UF'), ('Openwrt','OWRT'), ('Asuswrt','ASUS')]:
                db.execute(f'CREATE TABLE {name}_Network({prefix}_MAC, {prefix}_IP, {prefix}_Vendor)')
            env['process_satellites']({SAT: 'test'})
            self.assertEqual([r[0] for r in db.execute('SELECT Sat_MAC FROM Satellites_Network')], [WAN, MAC])
            self.assertEqual(db.execute('SELECT COUNT(*) FROM DHCP_Leases').fetchone()[0], 1)
            db.execute("INSERT INTO DHCP_Leases(DHCP_MAC) VALUES (?), (NULL)", (BAD,))
            db.execute("INSERT INTO PiHole_Network VALUES ('Internet','-','','x',9999999999),"
                       "('02:00:00:00:00:04','192.0.2.4','','x',0)")
            db.execute("INSERT INTO Fritzbox_Network VALUES ('-', '', ''), ('02:00:00:00:00:05','192.0.2.5','')")
            env['save_scanned_devices']([{'mac': BAD}], 3)
            self.assertEqual({r[0] for r in db.execute('SELECT cur_MAC FROM CurrentScan')},
                             {MAC, WAN, 'Internet', '02:00:00:00:00:05'})
            db.execute("INSERT INTO CurrentScan(cur_MAC,cur_ScanCycle) VALUES (?,1)", (BAD,))
            env['insert_events']()
            env['create_new_devices']()
            expected = {MAC, WAN, 'Internet', '02:00:00:00:00:03', '02:00:00:00:00:04', '02:00:00:00:00:05'}
            for query in ('SELECT dev_MAC FROM Devices', 'SELECT eve_MAC FROM Events'):
                self.assertCountEqual([row[0] for row in db.execute(query)], expected)
            # A matching pair of stale bad rows must not generate a connection event.
            db.execute("INSERT INTO Devices(dev_MAC, dev_ScanCycle, dev_PresentLastScan) VALUES (?,1,0)", (BAD,))
            env['insert_events']()
            self.assertEqual(db.execute('SELECT COUNT(*) FROM Events WHERE eve_MAC=?', (BAD,)).fetchone()[0], 0)
            self.assertTrue(any('Satellite DHCP' in line for line in logs))
            self.assertNotIn(BAD, '\n'.join(logs))


if __name__ == '__main__':
    unittest.main()
