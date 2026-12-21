"""Device identifiers accepted by Pi.Alert. Keep in sync with device_mac.php."""
import ipaddress
import json
import re
import subprocess


_MAC = re.compile(r'(?:[a-fA-F0-9]{2}([:-])(?:[a-fA-F0-9]{2}\1){4}[a-fA-F0-9]{2}|'
                  r'[a-fA-F0-9]{4}(?:\.[a-fA-F0-9]{4}){2})')
_INTERNET = re.compile(r'Internet(?: - [A-Za-z0-9_-]+)?')


def valid_mac(value):
    return isinstance(value, str) and _MAC.fullmatch(value) is not None


def valid_device_id(value):
    return valid_mac(value) or (isinstance(value, str) and len(value) <= 128
                                and _INTERNET.fullmatch(value) is not None)


def valid_scan_mac(value, source, log):
    """Only physical addresses are allowed in ordinary scan results."""
    if valid_mac(value):
        return True
    log(f'{source}: skipped invalid MAC address')
    return False


def _ip_record(*args):
    result = subprocess.run(['ip', '-j', *args], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=True, timeout=5)
    records = json.loads(result.stdout)
    if not isinstance(records, list) or len(records) != 1 or not isinstance(records[0], dict):
        raise ValueError('expected one ip record')
    return records[0]


def local_interface(log):
    """Obtain both addresses from the same route, never from diagnostic output."""
    try:
        route = _ip_record('-4', 'route', 'get', '1')
        interface = route.get('dev')
        source = route.get('prefsrc')
        if not isinstance(interface, str) or not interface or not isinstance(source, str):
            raise ValueError('missing route')
        ip = str(ipaddress.IPv4Address(source))
        mac = _ip_record('link', 'show', 'dev', interface).get('address')
        if valid_scan_mac(mac, 'Local interface', log):
            return mac.lower(), ip
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        log(f'Local interface: skipping address detection ({type(exc).__name__})')
    return None
