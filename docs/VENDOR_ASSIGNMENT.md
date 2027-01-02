# Vendor assignment

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

Pi.Alert keeps a saved manufacturer, including a name you entered manually. A scan can supply a manufacturer when the field is empty or contains one of these placeholders.

| Vendor | Meaning |
| --- | --- |
| `(unknown)` | No manufacturer has been identified. Pi.Alert treats older spellings such as `(Unknown)` the same way and normalizes them during the next main scan, including for offline devices. |
| `(Unknown: locally administered)` | The MAC address is [locally administered](RAMDOM_MAC.md). Pi.Alert keeps this hint until it finds a manufacturer. A private address may have no useful vendor mapping. |

During a main scan, Pi.Alert first considers the manufacturer supplied by the scan source. For local devices with an unresolved vendor, it then checks the MAC prefix. Satellite devices can receive a manufacturer from a later satellite scan. The scheduled vendor update retries unresolved MAC addresses from all sources.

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
