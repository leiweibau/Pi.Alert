"""Raw service passwords: shell, editor, migration and PHP read identical data."""
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'back'))
sys.path.insert(0, str(ROOT / 'install'))
from config_validation import (ConfigValidationError, RAW_PASSWORD_KEYS,
                               load_pialert_config_source)
from config_editor import convert_passwords_to_raw, mask_config_source, prepare_editor_candidate
from migrate_pialert_config import migrate_config

EXAMPLE = (ROOT / 'config/pialert.example.conf').read_text()
PASSWORDS = ['', 'plain', "p@ss'\"\\word#=$!", r'\x41\u0041\n\t',
             'ends-in-backslash\\', "'", '"', "''", '"quoted"', '#hash',
             '  leading and trailing  ', 'Ümlaut-秘密🔒', 'tabs\there',
             'unicode\u2028separator', 'a;b=[]{}|&<>$`~',
             "__import__('os').system('never-execute')", 'CONFIG_PASSWORDS_RAW=False']


def set_value(source, key, value, raw=True):
    value = value if raw else repr(value)
    result, count = re.subn(r'^' + key + r'[ \t]*=[^\r\n]*',
                            lambda _match: key + '=' + value, source, flags=re.MULTILINE)
    if count != 1:
        raise AssertionError('missing fixture key: ' + key)
    return result


def legacy_source():
    values = load_pialert_config_source(EXAMPLE)
    source = EXAMPLE
    for key in RAW_PASSWORD_KEYS:
        source = set_value(source, key, values[key], raw=False)
    return source.replace('CONFIG_PASSWORDS_RAW = True', 'CONFIG_PASSWORDS_RAW = False')


class RawPasswordTests(unittest.TestCase):
    def test_editor_places_auth_after_proxy_url_on_every_save(self):
        source = re.sub(r'^SATELLITE_HTTP_BASIC_AUTH_\w+[^\n]*\n', '', EXAMPLE, flags=re.MULTILINE)
        url = "SATELLITE_PROXY_URL = 'https://proxy.example/api' # keep"
        source = re.sub(r'^SATELLITE_PROXY_URL.*$', url, source, flags=re.MULTILINE)
        active = 'SATELLITE_HTTP_BASIC_AUTH_ACTIVE = True'
        password = r"SATELLITE_HTTP_BASIC_AUTH_PASSWORD = 'a#b=\x41''"
        user = "SATELLITE_HTTP_BASIC_AUTH_USER = 'user' # keep"
        for before, after, expected in (
                ('', '', ['SATELLITE_HTTP_BASIC_AUTH_ACTIVE = False',
                          "SATELLITE_HTTP_BASIC_AUTH_PASSWORD = ''",
                          "SATELLITE_HTTP_BASIC_AUTH_USER = ''"]),
                (user + '\n', active + '\n' + password, [active, password, user]),
                ('', password, ['SATELLITE_HTTP_BASIC_AUTH_ACTIVE = False',
                                password, "SATELLITE_HTTP_BASIC_AUTH_USER = ''"])):
            original = (before + source + after).replace('\n', '\r\n')
            saved, metadata = prepare_editor_candidate(mask_config_source(original), original, str(ROOT))
            self.assertIn('\r\n'.join([url] + expected), saved)
            self.assertEqual(load_pialert_config_source(original), load_pialert_config_source(saved))
            self.assertEqual(metadata['changed_secrets'], [])
            saved_again, _ = prepare_editor_candidate(mask_config_source(saved), saved, str(ROOT))
            self.assertEqual(saved, saved_again)

    def test_quoted_password_in_shell_and_editor(self):
        for password in ("HIER  Kommt das Passwort mit Sonderzeichen Rein'",
                         " p'ä#=\\x41\\n\\' ", "'", "''", 'end\\', '', " 'inner'"):
            with self.subTest(password=password):
                literal = " '" + password + "'"
                source = set_value(EXAMPLE, 'SMTP_PASS', literal)
                self.assertEqual(load_pialert_config_source(source)['SMTP_PASS'], password)
                masked = mask_config_source(source)
                self.assertRegex(masked, r"(?m)^SMTP_PASS= '.*'$")
                saved, metadata = prepare_editor_candidate(masked, source, str(ROOT))
                self.assertIn("SMTP_PASS=" + literal + "\n", saved)
                self.assertEqual(metadata['changed_secrets'], [])
                changed = set_value(mask_config_source(EXAMPLE), 'SMTP_PASS', literal)
                candidate, _ = prepare_editor_candidate(changed, EXAMPLE, str(ROOT))
                self.assertEqual(load_pialert_config_source(candidate)['SMTP_PASS'], password)

    def test_only_exact_outer_wrapper_is_removed(self):
        for text in ("'abc'", "  'abc'", "\t'abc'", " 'abc", " '", " 'abc' ", " \"abc\""):
            value = load_pialert_config_source('CONFIG_PASSWORDS_RAW = True\nSMTP_PASS=' + text,
                                               validate=False)
            self.assertEqual(value['SMTP_PASS'], text)

    def test_migration_protects_password_that_itself_looks_wrapped(self):
        password = " 'keep both quotes'"
        source = set_value(legacy_source(), 'SMTP_PASS', password, raw=False)
        converted = convert_passwords_to_raw(source)
        self.assertEqual(load_pialert_config_source(converted)['SMTP_PASS'], password)

    def test_all_passwords_preserve_literal_characters_through_editor(self):
        for key in sorted(RAW_PASSWORD_KEYS):
            for password in PASSWORDS:
                with self.subTest(key=key, password=password):
                    source = set_value(EXAMPLE, key, password)
                    self.assertEqual(load_pialert_config_source(source)[key], password)
                    masked = mask_config_source(source)
                    candidate, metadata = prepare_editor_candidate(masked, source, str(ROOT))
                    self.assertEqual(load_pialert_config_source(candidate)[key], password)
                    self.assertEqual(metadata['changed_secrets'], [])
                    # The exact same raw text can be pasted into the Web editor.
                    changed = set_value(masked, key, password + ' new')
                    candidate, metadata = prepare_editor_candidate(changed, source, str(ROOT))
                    self.assertEqual(load_pialert_config_source(candidate)[key], password + ' new')
                    self.assertIn(key, metadata['changed_secrets'])

    def test_php_and_python_read_every_password_identically(self):
        cases = []
        for key in sorted(RAW_PASSWORD_KEYS):
            for password in PASSWORDS:
                for ending in ('\n', '\r\n'):
                    source = set_value(EXAMPLE, key, password).replace('\n', ending)
                    cases.append([source, key, password])
                    quoted = set_value(EXAMPLE, key, " '" + password + "'").replace('\n', ending)
                    self.assertEqual(load_pialert_config_source(quoted)[key], password)
                    cases.append([quoted, key, password])
        script = """
require $argv[1];
$cases = json_decode(stream_get_contents(STDIN), true, 512, JSON_THROW_ON_ERROR);
foreach ($cases as [$source, $key, $expected]) {
    if (pialert_config_value_from_source($source, $key) !== $expected) {
        fwrite(STDERR, 'PHP raw password mismatch: ' . $key); exit(1);
    }
}
echo count($cases);
"""
        result = subprocess.run(['php', '-r', script, str(ROOT / 'front/php/server/config_read.php')],
                                input=json.dumps(cases), text=True, capture_output=True, check=True)
        self.assertEqual(int(result.stdout), len(cases))

    def test_migration_preserves_values_comments_and_permissions(self):
        source = legacy_source()
        for key in RAW_PASSWORD_KEYS:
            source = set_value(source, key, " p@ss'\"\\word#=$!🔒 ", raw=False)
        source = re.sub(r'^(SMTP_PASS=.*)$', r'\1 # SMTP account comment', source, flags=re.MULTILINE)
        source = source.replace('\n', '\r\n').rstrip('\r\n')
        before = load_pialert_config_source(source)
        converted = convert_passwords_to_raw(source)
        self.assertEqual(load_pialert_config_source(converted), dict(before, CONFIG_PASSWORDS_RAW=True))
        self.assertIn('# SMTP account comment\r\nSMTP_PASS=', converted)
        self.assertEqual(convert_passwords_to_raw(converted), converted)
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / 'pialert.conf'
            config.write_bytes(source.encode('utf-8'))
            config.chmod(0o640)
            with contextlib.redirect_stdout(io.StringIO()):
                migrate_config(config, str(ROOT))
            saved = config.read_text()
            self.assertEqual(load_pialert_config_source(saved), dict(before, CONFIG_PASSWORDS_RAW=True))
            self.assertEqual(config.stat().st_mode & 0o777, 0o640)
            with contextlib.redirect_stdout(io.StringIO()):
                migrate_config(config, str(ROOT))
            self.assertEqual(config.read_text(), saved)

    def test_legacy_backslash_semantics_survive_conversion(self):
        for literal in (r"'legacy\npassword'", r"'legacy\x41password'", r"'legacy\\password'"):
            source = set_value(legacy_source(), 'SMTP_PASS', literal)
            before = load_pialert_config_source(source)
            converted = convert_passwords_to_raw(source)
            self.assertEqual(load_pialert_config_source(converted), dict(before, CONFIG_PASSWORDS_RAW=True))

    def test_legacy_backup_can_restore_masked_raw_editor_values(self):
        backup = set_value(legacy_source(), 'SMTP_PASS', "p@ss'\"\\word", raw=False)
        masked = mask_config_source(backup)
        candidate, metadata = prepare_editor_candidate(masked, backup, str(ROOT))
        self.assertEqual(load_pialert_config_source(candidate)['SMTP_PASS'], "p@ss'\"\\word")
        self.assertEqual(metadata['changed_secrets'], [])

    def test_invalid_non_password_code_and_duplicate_passwords_are_rejected(self):
        for source in (EXAMPLE + '\nimport os\n',
                       EXAMPLE + '\nSMTP_PASS=duplicate\n',
                       EXAMPLE + '\nCONFIG_PASSWORDS_RAW=False\n',
                       set_value(EXAMPLE, 'SMTP_SERVER', "__import__('os').getcwd()"),
                       set_value(EXAMPLE, 'SMTP_PASS', 'nul\x00byte'),
                       set_value(EXAMPLE, 'SMTP_PASS', 'a' * 4097)):
            with self.assertRaises(ConfigValidationError):
                load_pialert_config_source(source)

    def test_no_trailing_newline_or_whitespace_changes(self):
        source = EXAMPLE + '\n# end\n'
        source = re.sub(r'^SMTP_PASS[^\n]*\n', '', source, flags=re.MULTILINE)
        source += 'SMTP_PASS=  tail\\  '
        masked = mask_config_source(source)
        candidate, _ = prepare_editor_candidate(masked, source, str(ROOT))
        self.assertEqual(load_pialert_config_source(candidate)['SMTP_PASS'], '  tail\\  ')
        self.assertTrue(candidate.endswith('SMTP_PASS=  tail\\  '))

    def test_installer_writes_literal_ddns_passwords(self):
        installer = (ROOT / 'install/pialert_install.sh').read_text()
        function = re.search(r'^set_pialert_parameter\(\) \{\n.*?^\}', installer, re.MULTILINE | re.DOTALL).group(0)
        program = 'PIALERT_HOME="$1"\nLOG=/dev/null\nsudo() { "$@"; }\n' + function + '\nset_pialert_parameter DDNS_PASSWORD "$2"\n'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'config/pialert.conf'
            path.parent.mkdir()
            for password in PASSWORDS + [" 'keep both quotes'"]:
                path.write_text(EXAMPLE)
                subprocess.run(['bash', '-c', program, 'test', directory, password], check=True, capture_output=True)
                self.assertEqual(load_pialert_config_source(path.read_text())['DDNS_PASSWORD'], password)


if __name__ == '__main__':
    unittest.main()
