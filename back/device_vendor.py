"""Vendor placeholders shared by scanner imports and MAC prefix lookups."""
from device_mac import valid_mac


UNKNOWN = '(unknown)'
LOCAL = '(Unknown: locally administered)'
_PLACEHOLDERS = {value.casefold(): value for value in (UNKNOWN, LOCAL)}


def normalize(value):
    """Canonicalize only exact markers. Keep manufacturer spelling intact."""
    if not isinstance(value, str):
        return value
    return _PLACEHOLDERS.get(value.strip().casefold(), value)


def missing(value):
    if not isinstance(value, str):
        return value is None
    key = value.strip().casefold()
    return not key or key in _PLACEHOLDERS


def prefer(saved, incoming):
    """A real vendor wins over any marker. Never lose the local-address hint."""
    if not missing(saved):
        return saved
    if not missing(incoming):
        return incoming
    markers = (normalize(saved), normalize(incoming))
    if LOCAL in markers:
        return LOCAL
    if UNKNOWN in markers:
        return UNKNOWN
    return saved


def first_available(values):
    """Prefer the first actual manufacturer across ordered import candidates."""
    best = ''
    for value in values:
        best = prefer(best, value)
        if not missing(best):
            break
    return best


def register(connection):
    connection.create_function('normalize_vendor', 1, normalize)
    connection.create_function('vendor_missing', 1, missing)
    connection.create_function('prefer_vendor', 2, prefer)


def refresh(cursor, lookup, *, local_only, progress=None):
    """Retry unresolved MACs and normalize old markers, including offline rows."""
    updates = []
    markers = []
    ignored = not_found = 0
    for mac, saved, source in cursor.execute(
            'SELECT dev_MAC, dev_Vendor, dev_ScanSource FROM Devices WHERE vendor_missing(dev_Vendor)'):
        if not valid_mac(mac):
            continue
        vendor = normalize(saved)
        if not local_only or source == 'local':
            result = lookup(mac)
            if result == -2:
                ignored += 1
            elif not isinstance(result, str) or missing(result):
                not_found += 1
                if isinstance(result, str):
                    vendor = prefer(vendor, result)
            else:
                vendor = result
            if progress:
                progress()
        if vendor != saved:
            target = markers if missing(vendor) else updates
            target.append((vendor, mac, saved))

    # A user may have supplied a vendor while a lookup was in progress.
    update = 'UPDATE Devices SET dev_Vendor = ? WHERE dev_MAC = ? AND dev_Vendor IS ?'
    cursor.executemany(update, markers)
    cursor.executemany(update, updates)
    return ignored, not_found, cursor.rowcount
