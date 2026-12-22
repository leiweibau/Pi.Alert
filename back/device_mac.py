"""Device identifiers accepted by Pi.Alert. Keep in sync with device_mac.php."""
import ipaddress
import json
import re
import subprocess

from config_validation import build_arpscan_arguments


_MAC = re.compile(r'(?:[a-fA-F0-9]{2}([:-])(?:[a-fA-F0-9]{2}\1){4}[a-fA-F0-9]{2}|'
                  r'[a-fA-F0-9]{4}(?:\.[a-fA-F0-9]{4}){2})')
_INTERNET = re.compile(r'Internet(?: - [A-Za-z0-9_-]+)?')
_CONTAINER_INTERFACE = re.compile(r'docker\d+|veth.*|br-[0-9a-f]{12}|virbr\d+|cni\d+|podman\d+|lxcbr\d+')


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


def _ip_records(*args):
    result = subprocess.run(['ip', '-j', *args], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=True, timeout=5)
    records = json.loads(result.stdout)
    if not isinstance(records, list) or not all(isinstance(row, dict) for row in records):
        raise ValueError('invalid ip output')
    return records


def _ip_record(*args):
    records = _ip_records(*args)
    if len(records) != 1:
        raise ValueError('expected one ip record')
    return records[0]


def _scan_targets(scan_subnets):
    for *options, target in build_arpscan_arguments(scan_subnets):
        selectors = dict(option.split('=', 1) for option in options)
        name = selectors.get('--interface')
        names = {name} if name else set()
        if name and '--vlan' in selectors:
            names.add(name + '.' + selectors['--vlan'])
        network = None if target == '--localnet' else ipaddress.IPv4Network(target, strict=False)
        yield names, network


def _matches_target(targets, name, label, ip):
    for names, network in targets:
        if names:
            if name not in names and label not in names:
                continue
        elif _CONTAINER_INTERFACE.fullmatch(name):
            # Container bridges may be UP even with no LAN. Only use them by explicit selection.
            continue
        if network is None or ip in network:
            return True
    return False


def _local_candidates(scan_subnets):
    """Keep MAC and IPv4 from the same active interface matching SCAN_SUBNETS."""
    targets = list(_scan_targets(scan_subnets))
    # With -4, iproute2 omits the link-layer address.
    for interface in _ip_records('address', 'show'):
        name = interface.get('ifname')
        flags = interface.get('flags')
        mac = interface.get('address')
        addresses = interface.get('addr_info')
        if (not isinstance(name, str) or not name or name == 'lo'
                or not isinstance(flags, list) or 'UP' not in flags
                or 'LOOPBACK' in flags or 'NO-CARRIER' in flags
                or interface.get('operstate') not in (None, 'UP', 'UNKNOWN')
                or interface.get('link_type', 'ether') != 'ether'
                or not valid_mac(mac) or int(mac[:2], 16) & 1
                or not mac.strip('0:-.') or not isinstance(addresses, list)):
            continue
        for address in addresses:
            if (not isinstance(address, dict) or address.get('family') != 'inet'
                    or address.get('scope', 'global') != 'global'
                    or not isinstance(address.get('local'), str)):
                continue
            try:
                ip = ipaddress.IPv4Address(address['local'])
            except ValueError:
                continue
            if ip.is_loopback or ip.is_unspecified or ip.is_multicast or ip.is_link_local or ip.is_reserved:
                continue
            label = address.get('label')
            if not isinstance(label, str) or not label.startswith(name + ':'):
                label = None
            if _matches_target(targets, name, label, ip):
                yield mac.lower(), str(ip)


def local_interface(log, scan_subnets=None):
    """Prefer the route-selected address, falling back only to a unique LAN match."""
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
        if scan_subnets is None:
            log(f'Local interface: skipping address detection ({type(exc).__name__})')
    if scan_subnets is not None:
        try:
            matches = set(_local_candidates(scan_subnets))
            if len(matches) == 1:
                return matches.pop()
            log(f'Local interface: skipping address detection ({len(matches)} matching LAN addresses)')
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            log(f'Local interface: skipping address detection ({type(exc).__name__})')
    return None
