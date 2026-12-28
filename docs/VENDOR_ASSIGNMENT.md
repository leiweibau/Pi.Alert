# Vendor assignment

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

A scan source can supply a manufacturer directly. When the vendor is empty or `(unknown)`, Pi.Alert can look up the MAC prefix. A saved manufacturer can prevent a new lookup. [Locally administered addresses](RAMDOM_MAC.md) may have no useful vendor mapping.

## Add a local mapping

1. Back up `db/user_vendors.txt`. Find a verified address, for example `00:AA:BB:CC:12:34`.
2. Enter the first **eight hexadecimal digits** without colons, one literal tab and the vendor name. Do not include a leading `#` on a data line.
3. Remove conflicting entries and save. Leave the file readable by the scan user. Review the vendor after the next main scan. If the device already has a stored vendor, record it before clearing the field to request a lookup.

```text
00AABBCC	Example Devices
```

The local lookup checks the user file first, then `VENDORS_DB`. A value already supplied by a scanner can take precedence. Check **Log viewer → Vendor Update** and the path in [pialert.conf](PIALERT_CONF.md) if many vendors are missing.

The supplied schedule refreshes vendor data on Monday at 03:00. In [offline mode](OFFLINE_MODE.md) automatic downloads stop. FRITZ!Box, MikroTik and UniFi imports use local data when a lookup is needed. Keep the vendor files when moving an isolated installation.

[Documentation](README.md)
