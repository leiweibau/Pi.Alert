"""Exercise the production proxy downloader without loading a live config or DB."""
import ast
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import re
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
from unittest import mock

import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'back'))
from config_validation import ConfigValidationError, load_pialert_config_source


class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlsplit(self.path).query)
        self.server.calls.append((query, self.headers.get('Authorization')))
        authorization = 'Basic ' + base64.b64encode(self.server.credentials).decode('ascii')
        status = 200
        if self.server.require_auth and self.headers.get('Authorization') != authorization:
            status = 401
        if query.get('token') == ['denied']:
            status = 403
        body = b'Salted__encrypted-scan' if status == 200 else b'Access denied'
        if status == 200:
            status, body = self.server.results.get(query['token'][0], (status, body))
        self.send_response(status)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass


class SatelliteProxyTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.destination = Path(self.directory.name) / 'front/satellites'
        self.destination.mkdir(parents=True)
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), ProxyHandler)
        self.server.calls = []
        self.server.results = {}
        self.server.require_auth = True
        self.user = 'proxy-ü'
        self.password = " p@ss'\"\\word#=$!🔒 "
        self.server.credentials = (self.user + ':' + self.password).encode('utf-8')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.environment = {
            'PIALERT_PATH': self.directory.name,
            'SATELLITE_PROXY_MODE': True,
            'SATELLITE_PROXY_URL': 'http://127.0.0.1:{}/satellite.php?existing=1'.format(self.server.server_port),
            'SATELLITE_HTTP_BASIC_AUTH_ACTIVE': True,
            'SATELLITE_HTTP_BASIC_AUTH_USER': self.user,
            'SATELLITE_HTTP_BASIC_AUTH_PASSWORD': self.password,
            'requests': requests, 'os': os, 'InsecureRequestWarning': InsecureRequestWarning,
            're': re, 'json': json, 'subprocess': subprocess, 'socket': socket,
            'print_log': lambda *_: None,  # Extended logging disabled.
        }
        tree = ast.parse((ROOT / 'back/pialert.py').read_text())
        names = {'get_satellite_scans', 'log_satellite_message', 'satellite_proxy_request_error', 'get_satellite_proxy_scans',
                 'decrypt_satellite_proxy_scans', 'cleanup_satellite_scans'}
        functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        exec(compile(ast.Module(body=functions, type_ignores=[]), 'pialert.py', 'exec'), self.environment)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def capture_scan_log(self, function, *args):
        with mock.patch.dict(os.environ, {'NO_PROXY': '127.0.0.1'}), \
                mock.patch('requests.sessions.get_netrc_auth', return_value=None), \
                contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(output):
            self.environment[function](*args)
        log = output.getvalue()
        for secret in (self.user, self.password, self.environment['SATELLITE_HTTP_BASIC_AUTH_PASSWORD'],
                       'test-token', 'encryption-password', self.environment['SATELLITE_PROXY_URL'],
                       base64.b64encode(self.server.credentials).decode('ascii'), 'Access denied'):
            self.assertNotIn(secret, log)
        return log

    def download(self, tokens=('test-token',)):
        satellites = {token: ('encryption-password', 'Office') for token in tokens}
        return self.capture_scan_log('get_satellite_proxy_scans', satellites)

    def test_utf8_credentials_and_encrypted_payload(self):
        self.assertIn('(1)', self.download())
        self.assertEqual((self.destination / 'encrypted_test-token').read_bytes(), b'Salted__encrypted-scan')
        query, authorization = self.server.calls[0]
        self.assertEqual(query, {'existing': ['1'], 'mode': ['get'], 'token': ['test-token']})
        self.assertEqual(base64.b64decode(authorization.split(' ', 1)[1]), self.server.credentials)

    def test_disabled_auth_sends_no_credentials(self):
        self.server.require_auth = False
        self.environment['SATELLITE_HTTP_BASIC_AUTH_ACTIVE'] = False
        self.assertIn('(1)', self.download())
        self.assertIsNone(self.server.calls[0][1])

    def test_bad_password_and_forbidden_responses_are_not_saved(self):
        self.environment['SATELLITE_HTTP_BASIC_AUTH_PASSWORD'] = 'wrong'
        output = self.download()
        self.assertIn('(0)', output)
        self.assertEqual(list(self.destination.iterdir()), [])
        self.assertIn('[Office] HTTP 401', output)
        self.assertIn('Basic Auth enabled', output)
        self.assertIn('username and password', output)
        self.environment['SATELLITE_HTTP_BASIC_AUTH_PASSWORD'] = self.password
        output = self.download(('denied', 'test-token'))
        self.assertIn('(1)', output)
        self.assertFalse((self.destination / 'encrypted_denied').exists())
        self.assertIn('HTTP 403', output)
        self.assertIn('access rules', output)

    def test_auth_required_but_disabled(self):
        self.environment['SATELLITE_HTTP_BASIC_AUTH_ACTIVE'] = False
        output = self.download()
        self.assertIn('HTTP 401', output)
        self.assertIn('Basic Auth disabled', output)
        self.assertIn('SATELLITE_HTTP_BASIC_AUTH_ACTIVE', output)

    def test_missing_result_server_error_and_login_page(self):
        self.server.results = {'missing': (404, b''), 'unavailable': (503, self.server.credentials),
                               'proxy': (407, b''), 'json': (200, b'{"error":"test-token"}'),
                               'login': (200, b'  <html>test-token</html>'), 'empty': (200, b'')}
        output = self.download(self.server.results)
        self.assertEqual(output.count('login redirects'), 2)
        for reason in ('HTTP 404 No scan available', 'HTTP 407', 'HTTP 503', 'Empty response', '(0)'):
            self.assertIn(reason, output)
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_connection_errors_do_not_expose_credentials(self):
        for error, message in ((requests.ConnectionError, 'Connection failed'),
                               (requests.exceptions.SSLError, 'TLS connection failed'),
                               (requests.Timeout, 'timed out'), (requests.TooManyRedirects, 'redirects'),
                               (requests.exceptions.InvalidURL, 'Invalid SATELLITE_PROXY_URL'),
                               (requests.RequestException, 'Download failed')):
            with self.subTest(error=error), mock.patch.object(
                    requests, 'get', side_effect=error(self.password + '?token=test-token')) as get:
                output = self.download()
                self.assertIn('(0)', output)
                self.assertIn(message, output)
                self.assertEqual(get.call_args[1]['timeout'], 15)

    def test_socket_diagnostics_through_requests(self):
        for error, message in [(socket.gaierror, 'DNS lookup failed'), (ConnectionRefusedError, 'Connection refused')]:
            with self.subTest(error=error), mock.patch('socket.getaddrinfo', side_effect=error('test-token')):
                self.assertIn(message, self.download())

    def test_file_error_is_logged_without_path(self):
        self.destination.rmdir()
        output = self.download()
        self.assertIn('Cannot save encrypted scan', output)
        self.assertIn('(0)', output)

    def test_import_continues_after_bad_data_and_ignores_stale_download(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE Satellites_Network (Sat_MAC)')
        db.execute('CREATE TABLE Satellites (sat_token, sat_password, sat_name)')
        (self.destination / 'encrypted_denied').write_bytes(b'stale')
        for token, name, data in [('denied', 'Basement', b''), ('test-token', 'Garage\nTest', b''),
                                  ('invalid', 'Kitchen', b'bad json'), ('missing', 'Hall', b'{}'),
                                  ('ok', 'Office', b'{"scan_results": []}')]:
            db.execute('INSERT INTO Satellites VALUES (?, ?, ?)', (token, 'encryption-password', name))
            if data:
                encrypted = subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-pass',
                                            'pass:encryption-password'], input=data, stdout=subprocess.PIPE, check=True)
                self.server.results[token] = (200, encrypted.stdout)

        def verify_scans(satellites):
            self.assertEqual(len(satellites), 5)
            self.assertEqual(list(self.destination.glob('*.json')), [self.destination / 'ok.json'])
            self.assertEqual(json.loads((self.destination / 'ok.json').read_text()), {'scan_results': []})

        self.environment.update(sql=db.cursor(), SATELLITES_ACTIVE=True, SATELLITE_PROXY_MODE=True,
                                process_satellites=verify_scans)
        output = self.capture_scan_log('get_satellite_scans')
        self.assertIn('[Basement] HTTP 403', output)
        self.assertNotIn('[Basement] Decryption failed', output)
        self.assertIn('[Garage_Test] Decryption failed', output)
        self.assertIn('[Kitchen] Decrypted scan contains invalid JSON', output)
        self.assertIn('[Hall] Decrypted scan has no valid scan_results list', output)
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_old_configs_default_to_disabled_and_credentials_are_validated(self):
        source = (ROOT / 'config/pialert.example.conf').read_text()
        legacy = re.sub(r'^SATELLITE_HTTP_BASIC_AUTH_\w+[^\n]*\n', '', source, flags=re.MULTILINE)
        values = load_pialert_config_source(legacy)
        self.assertFalse(values['SATELLITE_HTTP_BASIC_AUTH_ACTIVE'])
        self.assertEqual(values['SATELLITE_HTTP_BASIC_AUTH_PASSWORD'], '')
        enabled = re.sub(r'^SATELLITE_HTTP_BASIC_AUTH_ACTIVE[^\n]*', 'SATELLITE_HTTP_BASIC_AUTH_ACTIVE = True', source, flags=re.MULTILINE)
        for username in ('', 'invalid:user', 'invalid\nuser'):
            candidate = re.sub(r'^SATELLITE_HTTP_BASIC_AUTH_USER[^\n]*', lambda _: 'SATELLITE_HTTP_BASIC_AUTH_USER = ' + repr(username), enabled, flags=re.MULTILINE)
            with self.assertRaises(ConfigValidationError):
                load_pialert_config_source(candidate)


if __name__ == '__main__':
    unittest.main()
