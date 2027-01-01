"""Strict, non-executing Pi.Alert configuration loader and validator."""
from __future__ import print_function

import ast
import ipaddress
import os
import re
import warnings
from urllib.parse import urlsplit


class ConfigValidationError(ValueError):
    pass


MAX_CONFIG_BYTES = 524288

BOOLEAN_KEYS = frozenset("""
CONFIG_PASSWORDS_RAW PRINT_LOG PIALERT_WEB_PROTECTION AUTO_UPDATE_CHECK AUTO_DB_BACKUP
REPORT_NEW_CONTINUOUS NEW_DEVICE_PRESET_EVENTS NEW_DEVICE_PRESET_DOWN OFFLINE_MODE
SCAN_WEBSERVICES ICMPSCAN_ACTIVE SATELLITES_ACTIVE SCAN_ROGUE_DHCP SMTP_SSL
SMTP_SKIP_TLS SMTP_SKIP_LOGIN REPORT_WEBGUI REPORT_WEBGUI_WEBMON REPORT_TO_MQTT
REPORT_MQTT_TLS PUBLISH_MQTT_STATUS PUBLISH_MQTT_SUBNET_STATUS REPORT_MAIL REPORT_MAIL_WEBMON REPORT_PUSHSAFER
REPORT_PUSHSAFER_WEBMON REPORT_PUSHOVER REPORT_PUSHOVER_WEBMON REPORT_NTFY
REPORT_NTFY_WEBMON NTFY_CLICKABLE REPORT_DISCORD REPORT_DISCORD_WEBMON
REPORT_TELEGRAM REPORT_TELEGRAM_WEBMON DDNS_ACTIVE SPEEDTEST_TASK_ACTIVE
ARPSCAN_ACTIVE PIHOLE_ACTIVE DHCP_ACTIVE DHCP_INCL_SELF_TO_LEASES FRITZBOX_ACTIVE
MIKROTIK_ACTIVE UNIFI_ACTIVE OPENWRT_ACTIVE ASUSWRT_ACTIVE ASUSWRT_SSL
PFSENSE_ACTIVE PFSENSE_SSL OPNSENSE_ACTIVE OPNSENSE_SSL ADGUARD_ACTIVE ADGUARD_SSL
SATELLITE_PROXY_MODE SATELLITE_HTTP_BASIC_AUTH_ACTIVE OPENWRT_SSL
""".split())

INTEGER_RULES = {
    'AUTO_DB_BACKUP_KEEP': (0, 3650), 'REPORT_TO_ARCHIVE': (0, 87600),
    'SMTP_PORT': (1, 65535), 'REPORT_MQTT_PORT': (1, 65535),
    'PUSHSAFER_PRIO': (-2, 2), 'PUSHSAFER_SOUND': (0, 62),
    'PUSHOVER_PRIO': (-2, 2), 'PUSHOVER_RETRY': (30, 10800),
    'PUSHOVER_EXPIRE': (30, 10800), 'ICMP_ONLINE_TEST': (0, 100),
    'ICMP_GET_AVG_RTT': (0, 100), 'PIHOLE_VERSION': (5, 6),
    'PIHOLE6_API_MAXCLIENTS': (1, 100000), 'PFSENSE_PORT': (1, 65535),
    'OPNSENSE_PORT': (1, 65535), 'OPENWRT_PORT': (1, 65535),
    'ADGUARD_PORT': (1, 65535),
    'ADGUARD_QUERY_MINUTES': (1, 10080), 'ADGUARD_ACTIVITY_MINUTES': (1, 10080),
    'ADGUARD_QUERY_LIMIT': (1, 1000000), 'DAYS_TO_KEEP_ONLINEHISTORY': (0, 36500),
    'DAYS_TO_KEEP_EVENTS': (0, 36500),
}

STRING_KEYS = frozenset("""
PIALERT_PATH VENDORS_DB PIALERT_APIKEY PIALERT_WEB_PASSWORD NETWORK_DNS_SERVER
SYSTEM_TIMEZONE AUTO_UPDATE_CHECK_CRON AUTO_DB_BACKUP_CRON REPORT_NEW_CONTINUOUS_CRON
SPEEDTEST_TASK_CRON SMTP_SERVER SMTP_USER SMTP_PASS SMTP_CA_FILE REPORT_MQTT_BROKER
REPORT_MQTT_USERNAME REPORT_MQTT_PASSWORD REPORT_FROM REPORT_TO REPORT_DEVICE_URL
REPORT_DASHBOARD_URL PUSHSAFER_TOKEN PUSHSAFER_DEVICE PUSHOVER_TOKEN PUSHOVER_USER
PUSHOVER_SOUND NTFY_HOST NTFY_TOPIC NTFY_USER NTFY_PASSWORD NTFY_PRIORITY
DISCORD_BOT_TOKEN_URL TELEGRAM_BOT_TOKEN_URL TELEGRAM_BOT_TOKEN QUERY_MYIP_SERVER
QUERY_MYIP_SERVER_FALLBACK DDNS_DOMAIN DDNS_USER DDNS_PASSWORD DDNS_UPDATE_URL
PIHOLE_DB PIHOLE6_URL PIHOLE6_PASSWORD DHCP_LEASES FRITZBOX_IP FRITZBOX_USER
FRITZBOX_PASS MIKROTIK_IP MIKROTIK_USER MIKROTIK_PASS UNIFI_IP UNIFI_API UNIFI_USER
UNIFI_PASS OPENWRT_IP OPENWRT_USER OPENWRT_PASS ASUSWRT_IP ASUSWRT_USER ASUSWRT_PASS
PFSENSE_IP PFSENSE_APIKEY OPNSENSE_IP OPNSENSE_APIKEY OPNSENSE_APISECRET ADGUARD_IP
ADGUARD_USER ADGUARD_PASSWORD SATELLITE_PROXY_URL
SATELLITE_HTTP_BASIC_AUTH_USER SATELLITE_HTTP_BASIC_AUTH_PASSWORD
""".split())

LIST_KEYS = frozenset(('MAC_IGNORE_LIST', 'IP_IGNORE_LIST', 'HOSTNAME_IGNORE_LIST',
                       'PFSENSE_EXCLUDE_INT', 'OPNSENSE_EXCLUDE_INT',
                       'TELEGRAM_CHAT_IDS'))
SPECIAL_KEYS = frozenset(('DB_PATH', 'LOG_PATH', 'DHCP_SERVER_ADDRESS', 'SCAN_SUBNETS'))
OPTIONAL_DEFAULTS = {
    'CONFIG_PASSWORDS_RAW': False,
    'PUBLISH_MQTT_SUBNET_STATUS': False,
    'SMTP_SSL': False,
    'SMTP_CA_FILE': '',
    'TELEGRAM_BOT_TOKEN': '',
    'TELEGRAM_CHAT_IDS': [],
    'OPENWRT_SSL': False,
    'OPENWRT_PORT': 80,
    'PUSHOVER_RETRY': 60,
    'PUSHOVER_EXPIRE': 3600,
    'SATELLITE_HTTP_BASIC_AUTH_ACTIVE': False,
    'SATELLITE_HTTP_BASIC_AUTH_USER': '',
    'SATELLITE_HTTP_BASIC_AUTH_PASSWORD': '',
}
ALL_KEYS = BOOLEAN_KEYS | frozenset(INTEGER_RULES) | STRING_KEYS | LIST_KEYS | SPECIAL_KEYS
DEPRECATED_KEYS = frozenset(('SHOUTRRR_BINARY',))
LOADABLE_KEYS = ALL_KEYS | DEPRECATED_KEYS
VERSION_KEYS = frozenset(('VERSION', 'VERSION_YEAR', 'VERSION_DATE'))
MASKED_SECRET_KEYS = frozenset((
    'PIALERT_APIKEY', 'PIALERT_WEB_PASSWORD', 'FRITZBOX_PASS',
    'PUSHSAFER_TOKEN', 'NTFY_PASSWORD', 'MIKROTIK_PASS', 'UNIFI_PASS',
    'OPENWRT_PASS', 'ASUSWRT_PASS', 'SMTP_PASS', 'REPORT_MQTT_PASSWORD',
    'PUSHOVER_TOKEN', 'PUSHOVER_USER', 'PFSENSE_APIKEY', 'OPNSENSE_APIKEY',
    'OPNSENSE_APISECRET', 'ADGUARD_PASSWORD', 'PIHOLE6_PASSWORD',
    'DDNS_PASSWORD', 'TELEGRAM_BOT_TOKEN', 'TELEGRAM_BOT_TOKEN_URL',
    'SATELLITE_HTTP_BASIC_AUTH_PASSWORD', 'DISCORD_BOT_TOKEN_URL', 'NTFY_TOPIC',
))
# The web login stores a SHA-256 hash, not a service password. Tokens, API keys
# and that hash retain their existing literal syntax.
RAW_PASSWORD_KEYS = frozenset(
    key for key in MASKED_SECRET_KEYS
    if key.endswith(('_PASS', '_PASSWORD')) and key != 'PIALERT_WEB_PASSWORD')
_MAC = re.compile(r'^[0-9a-fA-F]{2}(:[0-9a-fA-F]{2}){5}$')
_MAC_PREFIX = re.compile(r'^[0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){0,4}:?$')
_INTERFACE = re.compile(r'^[A-Za-z0-9_.:-]{1,64}$')
_OPENWRT_HOST_LABEL = re.compile(
    r'^[A-Za-z0-9_](?:[A-Za-z0-9_-]{0,61}[A-Za-z0-9_])?$')
_TELEGRAM_CHAT_ID = re.compile(
    r'^(?:-?[1-9][0-9]{0,19}|@[A-Za-z][A-Za-z0-9_]{4,31})$')


def config_source_lines(source):
    # Only physical LF/CRLF lines delimit passwords; Unicode separators and
    # tabs inside a password are data, not additional configuration lines.
    return re.findall(r'[^\n]*\n|[^\n]+$', source)


def raw_password_mode(source):
    lines = re.findall(r'^[ \t]*CONFIG_PASSWORDS_RAW[ \t]*=([^\r\n]*)', source, re.MULTILINE)
    if not lines:
        return False
    if len(lines) != 1:
        raise ConfigValidationError('configuration contains a duplicate CONFIG_PASSWORDS_RAW key')
    match = re.fullmatch(r'[ \t]*(True|False)[ \t]*(?:#.*)?', lines[0])
    if not match:
        raise ConfigValidationError('CONFIG_PASSWORDS_RAW must be True or False on its own line')
    return match.group(1) == 'True'


def is_wrapped_password(text):
    """Only an exact space and two outer apostrophes delimit a password."""
    return len(text) >= 3 and text.startswith(" '") and text.endswith("'")


def parse_config_source(source, path='<configuration>'):
    """Parse ordinary literals plus explicitly enabled, single-line passwords.

    Raw passwords never enter Python's parser. Their AST constants and byte
    locations are restored afterwards for the validator and configuration editor.
    """
    raw_lines = {}
    python_source = source
    if raw_password_mode(source):
        pattern = re.compile(r'^([ \t]*(' + '|'.join(sorted(RAW_PASSWORD_KEYS)) + r')[ \t]*=)(.*)$')
        lines = config_source_lines(source)
        for index, line in enumerate(lines):
            ending = '\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
            body = line[:-len(ending)] if ending else line
            match = pattern.fullmatch(body)
            if match:
                raw_lines[index + 1] = (match.group(2), match.group(3), len(match.group(1).encode('utf-8')), len(body.encode('utf-8')))
                lines[index] = match.group(1) + "''" + ending
        python_source = ''.join(lines)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', SyntaxWarning)
            tree = ast.parse(python_source, filename=path, mode='exec')
    except (SyntaxError, ValueError) as exc:
        raise ConfigValidationError('configuration file has invalid syntax') from exc
    for statement in tree.body:
        raw = raw_lines.pop(statement.lineno, None)
        if raw is None:
            continue
        key, value, start, end = raw
        if (not isinstance(statement, ast.Assign) or len(statement.targets) != 1 or
                not isinstance(statement.targets[0], ast.Name) or statement.targets[0].id != key or
                not isinstance(statement.value, ast.Constant)):
            raise ConfigValidationError('raw passwords must use separate assignment lines')
        wrapped = is_wrapped_password(value)
        statement.value.value = value[2:-1] if wrapped else value
        statement.value.pialert_password_wrapped = wrapped
        statement.value.col_offset = start
        statement.value.end_col_offset = end
        statement.value.pialert_raw_password = True
        statement.end_col_offset = end
    if raw_lines:
        raise ConfigValidationError('raw passwords must use separate assignment lines')
    return tree


def config_value_literal(name, value, raw_passwords=False, wrapped=False):
    if raw_passwords and name in RAW_PASSWORD_KEYS:
        require_string(name, value)
        # If the password itself looks wrapped, add an outer pair so reading
        # the file strips only that pair and keeps the original text intact.
        if wrapped or is_wrapped_password(value):
            return " '" + value + "'"
        return value
    return repr(value)


def require_bool(name, value):
    if type(value) is not bool:
        raise ConfigValidationError('%s must be True or False' % name)
    return value


def require_int(name, value, minimum=None, maximum=None):
    if type(value) is not int:
        raise ConfigValidationError('%s must be an integer' % name)
    if minimum is not None and value < minimum:
        raise ConfigValidationError('%s is below the allowed minimum' % name)
    if maximum is not None and value > maximum:
        raise ConfigValidationError('%s exceeds the allowed maximum' % name)
    return value


def require_string(name, value, allow_empty=True, max_length=4096):
    if type(value) is not str:
        raise ConfigValidationError('%s must be a string' % name)
    if not allow_empty and value == '':
        raise ConfigValidationError('%s must not be empty' % name)
    if '\x00' in value or '\r' in value or '\n' in value or len(value) > max_length:
        raise ConfigValidationError('%s contains invalid characters or is too long' % name)
    return value


def require_string_list(name, value, item_validator=None, maximum_items=1024):
    if type(value) is not list or len(value) > maximum_items:
        raise ConfigValidationError('%s must be a bounded list' % name)
    for index, item in enumerate(value):
        require_string('%s[%d]' % (name, index), item, False, 512)
        if item_validator and not item_validator(item):
            raise ConfigValidationError('%s[%d] is invalid' % (name, index))
    return value


def _is_ip(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def _is_ip_or_prefix(value):
    if _is_ip(value):
        return True
    if not value.endswith('.'):
        return False
    parts = value[:-1].split('.')
    if not 1 <= len(parts) <= 3:
        return False
    return all(
        part.isdigit() and (part == '0' or not part.startswith('0')) and
        0 <= int(part) <= 255
        for part in parts)


def _is_mac_or_prefix(value):
    return bool(_MAC.match(value) or _MAC_PREFIX.match(value))


def _is_openwrt_hostname(value):
    if not value or len(value) > 253:
        return False
    hostname = value[:-1] if value.endswith('.') else value
    labels = hostname.split('.')
    return bool(labels) and all(
        _OPENWRT_HOST_LABEL.match(label) for label in labels)


def build_arpscan_arguments(value):
    """Validate SCAN_SUBNETS and return options-first argv per scan."""
    if type(value) is str:
        require_string('SCAN_SUBNETS', value, False, 512)
        tokens = value.split()
        if not tokens or tokens[0] != '--localnet' or len(tokens) > 2:
            raise ConfigValidationError('SCAN_SUBNETS is invalid')
        if len(tokens) == 2:
            if not tokens[1].startswith('--interface='):
                raise ConfigValidationError('SCAN_SUBNETS is invalid')
            interface = tokens[1][len('--interface='):]
            if not _INTERFACE.match(interface):
                raise ConfigValidationError('SCAN_SUBNETS has an invalid interface')
            return [[tokens[1], tokens[0]]]
        return [tokens]

    entries = require_string_list('SCAN_SUBNETS', value)
    if not entries:
        raise ConfigValidationError('SCAN_SUBNETS must not be empty')

    result = []
    seen = set()
    for index, entry in enumerate(entries):
        tokens = entry.split()
        if len(tokens) not in (2, 3):
            raise ConfigValidationError('SCAN_SUBNETS[%d] is invalid' % index)
        target = tokens[0]
        interface = None
        vlan = None
        for selector in tokens[1:]:
            if selector.startswith('--interface='):
                candidate = selector[len('--interface='):]
                if interface is not None or not _INTERFACE.match(candidate):
                    raise ConfigValidationError(
                        'SCAN_SUBNETS[%d] has an invalid interface' % index)
                interface = candidate
            elif selector.startswith('--vlan='):
                candidate = selector[len('--vlan='):]
                if (vlan is not None or not re.match(r'^\d{1,4}$', candidate) or
                        not 0 <= int(candidate) <= 4095):
                    raise ConfigValidationError(
                        'SCAN_SUBNETS[%d] has an invalid VLAN id' % index)
                vlan = int(candidate)
            else:
                raise ConfigValidationError(
                    'SCAN_SUBNETS[%d] is invalid' % index)
        if '/' not in target:
            raise ConfigValidationError('SCAN_SUBNETS[%d] is invalid' % index)
        try:
            network = ipaddress.ip_network(target, strict=False)
        except ValueError:
            raise ConfigValidationError('SCAN_SUBNETS[%d] is invalid' % index)
        if network.version != 4:
            raise ConfigValidationError('SCAN_SUBNETS[%d] must be an IPv4 network' % index)
        identity = (network.with_prefixlen, interface, vlan)
        if identity in seen:
            raise ConfigValidationError('SCAN_SUBNETS contains duplicate entries')
        seen.add(identity)
        # arp-scan documents "arp-scan [options] [hosts...]". Keep all
        # validated options before the target instead of relying on GNU getopt
        # to reorder arguments after the first host expression.
        arguments = []
        if interface is not None:
            arguments.append('--interface=' + interface)
        if vlan is not None:
            arguments.append('--vlan=' + str(vlan))
        arguments.append(target)
        result.append(arguments)
    return result


def _recover_legacy_secret_value(source, node, parsed_value):
    """Preserve old manually escaped secrets as opaque string data."""
    if (not isinstance(parsed_value, str) or
            not any(ord(char) < 32 for char in parsed_value)):
        return parsed_value
    segment = ast.get_source_segment(source, node)
    if not segment:
        return parsed_value
    match = re.match(r"^(['\"])(.*)\1$", segment, re.DOTALL)
    if not match:
        return parsed_value
    quote = match.group(1)
    recovered = match.group(2).replace('\\\\', '\\')
    if quote == "'":
        return recovered.replace("\\'", "'")
    return recovered.replace('\\"', '"')


def _literal(name, node, source=None):
    if name in ('DB_PATH', 'LOG_PATH'):
        suffix = {'DB_PATH': '/db/pialert.db', 'LOG_PATH': '/log'}[name]
        if (not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.Add) or
                not isinstance(node.left, ast.Name) or node.left.id != 'PIALERT_PATH' or
                not isinstance(node.right, ast.Constant) or node.right.value != suffix):
            raise ConfigValidationError('%s must use its approved compatibility expression' % name)
        return suffix
    if isinstance(node, ast.Constant):
        value = node.value
        if (source is not None and name in MASKED_SECRET_KEYS and
                not getattr(node, 'pialert_raw_password', False)):
            value = _recover_legacy_secret_value(source, node, value)
        return value
    if (name in INTEGER_RULES and isinstance(node, ast.UnaryOp) and
            isinstance(node.op, ast.USub) and
            isinstance(node.operand, ast.Constant) and
            type(node.operand.value) is int):
        return -node.operand.value
    if isinstance(node, ast.List):
        return [_literal('_item', item, source) for item in node.elts]
    raise ConfigValidationError('%s contains a disallowed expression' % name)


def _matches_expected_path(value, expected):
    return type(value) is str and os.path.realpath(value) == os.path.realpath(expected)


def _target_setting(values, key, examples=()):
    """Report only the setting name. The value may be an address or secret."""
    value = values.get(key, '')
    if key not in RAW_PASSWORD_KEYS:
        value = value.strip()
    if (not value or value.lower() in examples or
            (key not in RAW_PASSWORD_KEYS and (
                value.lower().startswith(('replace_with_', 'replace-with-'))
                or (re.fullmatch(r'<[^>]+>', value) and
                    not (key in ('REPORT_FROM', 'REPORT_TO') and '@' in value))
                or re.fullmatch(r'.?\*{3,}.?', value)))):
        raise ConfigValidationError('%s is missing or still contains a placeholder' % key)
    return value


def _target_url(values, key):
    try:
        url = urlsplit(_target_setting(values, key))
        if (url.scheme in ('http', 'https') and url.hostname and
                not url.username and not url.password and not url.fragment and
                url.port != 0 and not any(c.isspace() for c in url.netloc)):
            return url
    except ValueError:
        pass
    raise ConfigValidationError('%s must be a complete HTTP or HTTPS URL' % key)


def validate_notification_target(channel, values):
    """Validate one enabled target, also used immediately before delivery."""
    if channel == 'MAIL':
        _target_setting(values, 'SMTP_SERVER', ('smtp.example.com', 'smtp.example.org'))
        for key in ('REPORT_FROM', 'REPORT_TO'):
            _target_setting(values, key)
        if not values['SMTP_SKIP_LOGIN']:
            _target_setting(values, 'SMTP_USER')
            _target_setting(values, 'SMTP_PASS', ('replace-with-app-password',))
        ca_file = values.get('SMTP_CA_FILE')
        if ca_file and not os.path.isabs(ca_file):
            raise ConfigValidationError('SMTP_CA_FILE requires an absolute path')
    elif channel == 'DISCORD':
        url = _target_url(values, 'DISCORD_BOT_TOKEN_URL')
        if (not url.path.strip('/') or '/example/token' in url.path.lower()
                or '<' in url.path or '***' in url.path or any(c.isspace() for c in url.path)):
            raise ConfigValidationError('DISCORD_BOT_TOKEN_URL requires a webhook path')
    elif channel == 'NTFY':
        url = _target_url(values, 'NTFY_HOST')
        if url.query or url.hostname == 'notify.example.org':
            raise ConfigValidationError('Check NTFY_HOST and remove query parameters or sample values')
        topic = _target_setting(values, 'NTFY_TOPIC', ('yourtopic',))
        if topic != values['NTFY_TOPIC'] or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', topic):
            raise ConfigValidationError('NTFY_TOPIC must contain 1 to 64 letters, digits, underscores or hyphens')
        if values['NTFY_USER'] or values['NTFY_PASSWORD']:
            _target_setting(values, 'NTFY_PASSWORD', ('tk_replace_with_your_token',))
    elif channel == 'PUSHOVER':
        _target_setting(values, 'PUSHOVER_TOKEN', ('yourtoken', 'example'))
        _target_setting(values, 'PUSHOVER_USER', ('yourkey', 'recipient'))
    elif channel == 'PUSHSAFER':
        _target_setting(values, 'PUSHSAFER_TOKEN', ('yourkey', 'yourtoken', 'example'))
        _target_setting(values, 'PUSHSAFER_DEVICE')
    elif channel == 'TELEGRAM':
        from telegram_notification import TelegramConfigError, resolve_telegram_credentials
        if values['TELEGRAM_BOT_TOKEN'] or values['TELEGRAM_CHAT_IDS']:
            _target_setting(values, 'TELEGRAM_BOT_TOKEN')
        try:
            resolve_telegram_credentials(values['TELEGRAM_BOT_TOKEN'], values['TELEGRAM_CHAT_IDS'],
                                         values['TELEGRAM_BOT_TOKEN_URL'])
        except TelegramConfigError as exc:
            raise ConfigValidationError(str(exc)) from exc
    elif channel == 'MQTT':
        broker = _target_setting(values, 'REPORT_MQTT_BROKER', ('mqtt.example.com', 'mqtt.example.org'))
        if '://' in broker:
            raise ConfigValidationError('REPORT_MQTT_BROKER requires a hostname or IP address')
        if values['REPORT_MQTT_USERNAME'] or values['REPORT_MQTT_PASSWORD']:
            _target_setting(values, 'REPORT_MQTT_USERNAME', ('yourusername',))
            _target_setting(values, 'REPORT_MQTT_PASSWORD', ('yourpassword',))


def validate_values(values, expected_pialert_path=None, check_targets=True):
    for name in DEPRECATED_KEYS:
        values.pop(name, None)
    unknown = set(values) - ALL_KEYS
    if unknown:
        raise ConfigValidationError('unknown configuration key %s' % sorted(unknown)[0])
    for name, default in OPTIONAL_DEFAULTS.items():
        values.setdefault(name, list(default) if isinstance(default, list) else default)
    missing = ALL_KEYS - set(values)
    if missing:
        raise ConfigValidationError('missing required configuration key %s' % sorted(missing)[0])
    for name in BOOLEAN_KEYS:
        values[name] = require_bool(name, values[name])
    for name, bounds in INTEGER_RULES.items():
        values[name] = require_int(name, values[name], bounds[0], bounds[1])
    if values['PUSHOVER_EXPIRE'] < values['PUSHOVER_RETRY']:
        raise ConfigValidationError(
            'PUSHOVER_EXPIRE must be greater than or equal to PUSHOVER_RETRY')
    for name in STRING_KEYS:
        values[name] = require_string(name, values[name])
    if values['SATELLITE_HTTP_BASIC_AUTH_ACTIVE']:
        username = require_string(
            'SATELLITE_HTTP_BASIC_AUTH_USER',
            values['SATELLITE_HTTP_BASIC_AUTH_USER'], False)
        if ':' in username or any(ord(char) < 32 or ord(char) == 127 for char in username):
            raise ConfigValidationError(
                'SATELLITE_HTTP_BASIC_AUTH_USER contains invalid characters')
        for name in ('SATELLITE_HTTP_BASIC_AUTH_USER', 'SATELLITE_HTTP_BASIC_AUTH_PASSWORD'):
            try:
                values[name].encode('utf-8')
            except UnicodeEncodeError as exc:
                raise ConfigValidationError('%s must contain valid UTF-8 characters' % name) from exc
    values['SMTP_SERVER'] = require_string('SMTP_SERVER', values['SMTP_SERVER'], False, 255)
    values['TELEGRAM_BOT_TOKEN'] = require_string(
        'TELEGRAM_BOT_TOKEN', values['TELEGRAM_BOT_TOKEN'], True, 512)
    openwrt_host = require_string(
        'OPENWRT_IP', values['OPENWRT_IP'], False, 253)
    try:
        ipaddress.ip_address(openwrt_host)
    except ValueError:
        if not _is_openwrt_hostname(openwrt_host):
            raise ConfigValidationError(
                'OPENWRT_IP must be an IP address or host name without scheme or port')
    for name in LIST_KEYS:
        validator = (_is_mac_or_prefix if name == 'MAC_IGNORE_LIST' else
                     _is_ip_or_prefix if name == 'IP_IGNORE_LIST' else
                     _TELEGRAM_CHAT_ID.match if name == 'TELEGRAM_CHAT_IDS' else
                     _INTERFACE.match if name in ('PFSENSE_EXCLUDE_INT', 'OPNSENSE_EXCLUDE_INT') else None)
        values[name] = require_string_list(name, values[name],
            (lambda item, validator=validator: bool(validator(item))) if validator else None,
            32 if name == 'TELEGRAM_CHAT_IDS' else 1024)
    if len(values['TELEGRAM_CHAT_IDS']) != len(set(values['TELEGRAM_CHAT_IDS'])):
        raise ConfigValidationError('TELEGRAM_CHAT_IDS contains duplicate entries')
    if check_targets:
        for channel in ('MAIL', 'TELEGRAM', 'DISCORD', 'NTFY', 'PUSHOVER', 'PUSHSAFER'):
            if values['REPORT_' + channel] or values['REPORT_' + channel + '_WEBMON']:
                validate_notification_target(channel, values)
        if values['REPORT_TO_MQTT']:
            validate_notification_target('MQTT', values)
    dhcp = values['DHCP_SERVER_ADDRESS']
    if type(dhcp) is str:
        require_string('DHCP_SERVER_ADDRESS', dhcp, False, 45)
        if not _is_ip(dhcp):
            raise ConfigValidationError('DHCP_SERVER_ADDRESS is invalid')
    else:
        values['DHCP_SERVER_ADDRESS'] = require_string_list('DHCP_SERVER_ADDRESS', dhcp, _is_ip)
    build_arpscan_arguments(values['SCAN_SUBNETS'])
    if expected_pialert_path is not None and not _matches_expected_path(values['PIALERT_PATH'], expected_pialert_path):
        raise ConfigValidationError('PIALERT_PATH does not match this installation')
    values['DB_PATH'] = values['PIALERT_PATH'] + values['DB_PATH']
    values['LOG_PATH'] = values['PIALERT_PATH'] + values['LOG_PATH']
    return values


def validate_loaded_config(values, expected_pialert_path=None, check_targets=True):
    return validate_values(dict(values), expected_pialert_path, check_targets)


def _read_utf8_file(path, maximum_size, label):
    try:
        with open(path, 'rb') as handle:
            source_bytes = handle.read(maximum_size + 1)
    except OSError as exc:
        raise ConfigValidationError('%s file is not readable' % label) from exc
    if len(source_bytes) > maximum_size:
        raise ConfigValidationError('%s file is too large' % label)
    try:
        return source_bytes.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ConfigValidationError('%s file is not valid UTF-8' % label) from exc


def load_pialert_config_source(source, path='<configuration>',
                               expected_pialert_path=None, validate=True, check_targets=True):
    tree = parse_config_source(source, path)
    values = {}
    for statement in tree.body:
        if (not isinstance(statement, ast.Assign) or len(statement.targets) != 1 or
                not isinstance(statement.targets[0], ast.Name)):
            raise ConfigValidationError('configuration contains a disallowed statement')
        name = statement.targets[0].id
        if name.startswith('_') or name == '__builtins__' or name not in LOADABLE_KEYS or name in values:
            raise ConfigValidationError('configuration contains an unknown or duplicate key')
        values[name] = _literal(name, statement.value, source)
    for name in DEPRECATED_KEYS:
        values.pop(name, None)
    if validate:
        return validate_loaded_config(values, expected_pialert_path, check_targets)
    if expected_pialert_path is not None and not _matches_expected_path(
            values.get('PIALERT_PATH'), expected_pialert_path):
        raise ConfigValidationError('PIALERT_PATH does not match this installation')
    return values


def load_pialert_config(path, expected_pialert_path=None,
                        maximum_size=MAX_CONFIG_BYTES, validate=True, check_targets=True):
    source = _read_utf8_file(path, maximum_size, 'configuration')
    return load_pialert_config_source(
        source, path, expected_pialert_path, validate, check_targets)


def load_version_config(path, maximum_size=4096):
    """Load version metadata as literals without executing the file."""
    source = _read_utf8_file(path, maximum_size, 'version')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', SyntaxWarning)
            tree = ast.parse(source, filename=path, mode='exec')
    except SyntaxError as exc:
        raise ConfigValidationError('version file has invalid syntax') from exc

    values = {}
    for statement in tree.body:
        if (not isinstance(statement, ast.Assign) or len(statement.targets) != 1 or
                not isinstance(statement.targets[0], ast.Name)):
            raise ConfigValidationError('version file contains a disallowed statement')
        name = statement.targets[0].id
        if name not in VERSION_KEYS or name in values:
            raise ConfigValidationError('version file contains an unknown or duplicate key')
        value = _literal(name, statement.value, source)
        values[name] = require_string(name, value, True, 64)

    missing = VERSION_KEYS - set(values)
    if missing:
        raise ConfigValidationError('version file is missing key %s' % sorted(missing)[0])
    if not re.match(r'^\d{4}$', values['VERSION_YEAR']):
        raise ConfigValidationError('VERSION_YEAR has an invalid format')
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', values['VERSION_DATE']):
        raise ConfigValidationError('VERSION_DATE has an invalid format')
    return values
