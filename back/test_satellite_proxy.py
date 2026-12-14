"""Exercise the production proxy downloader without loading a live config or DB."""
import ast
import base64
import contextlib
import io
import os
from pathlib import Path
import re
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
        self.send_response(status)
        self.end_headers()
        self.wfile.write(b'Salted__encrypted-scan' if status == 200 else b'Access denied')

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
        self.server.require_auth = True
        self.user = 'proxy-ü'
        self.password = " p@ss'\"\\word#=$!🔒 "
        self.server.credentials = (self.user + ':' + self.password).encode('utf-8')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.logs = []
        self.environment = {
            'PIALERT_PATH': self.directory.name,
            'SATELLITE_PROXY_URL': 'http://127.0.0.1:{}/satellite.php?existing=1'.format(self.server.server_port),
            'SATELLITE_HTTP_BASIC_AUTH_ACTIVE': True,
            'SATELLITE_HTTP_BASIC_AUTH_USER': self.user,
            'SATELLITE_HTTP_BASIC_AUTH_PASSWORD': self.password,
            'requests': requests, 'os': os, 'InsecureRequestWarning': InsecureRequestWarning,
            'print_log': self.logs.append,
        }
        tree = ast.parse((ROOT / 'back/pialert.py').read_text())
        function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'get_satellite_proxy_scans')
        exec(compile(ast.Module(body=[function], type_ignores=[]), 'pialert.py', 'exec'), self.environment)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def download(self, tokens=('test-token',)):
        with mock.patch.dict(os.environ, {'NO_PROXY': '127.0.0.1'}), \
                mock.patch('requests.sessions.get_netrc_auth', return_value=None), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.environment['get_satellite_proxy_scans']({token: 'encryption-password' for token in tokens})
        return output.getvalue()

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
        self.assertIn('(0)', self.download())
        self.assertEqual(list(self.destination.iterdir()), [])
        self.assertIn('HTTP 401', self.logs[-1])
        self.environment['SATELLITE_HTTP_BASIC_AUTH_PASSWORD'] = self.password
        self.assertIn('(1)', self.download(('denied', 'test-token')))
        self.assertFalse((self.destination / 'encrypted_denied').exists())
        self.assertIn('HTTP 403', self.logs[-1])
        self.assertNotIn(self.password, '\n'.join(self.logs))

    def test_connection_errors_do_not_expose_credentials(self):
        with mock.patch.object(requests, 'get', side_effect=requests.ConnectionError(self.password)):
            self.assertIn('(0)', self.download())
        self.assertNotIn(self.password, '\n'.join(self.logs))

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
