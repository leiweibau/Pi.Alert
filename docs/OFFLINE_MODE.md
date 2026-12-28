# Offline mode

[Documentation](README.md) / [Scans and imports](README.md#scans-and-imports)

After installation and initial testing, you can run Pi.Alert on a host without
Internet access. Set the following option in `config/pialert.conf` and save
the file.

```python
OFFLINE_MODE = True
```

The next scheduled runs use this setting. **System information → General →
Pi.Alert** shows the active mode below the uptime. The cron table marks
enabled update checks and speed tests as suspended by offline mode. Their
schedules remain saved.

## Local documentation

Select **?** in the header to open the English manual in a new tab. It works with either value of `OFFLINE_MODE`. The search, screenshots, examples and reports are part of the manual. Links marked **↗** open external sites and may require Internet access.

To read the manual away from the Pi.Alert network, choose **Download HTML** in the manual or copy `front/documentation.html` to your device. Open the file in a browser with JavaScript enabled. The installed copy comes with each Pi.Alert release. Download a fresh copy after updating if you keep one on another device.

## Automatic tasks

| Task | Behavior in offline mode |
|---|---|
| WAN address and Dynamic DNS | Pi.Alert skips the public IP lookup, Dynamic DNS lookup and Dynamic DNS update. |
| Update check and speed test | Pi.Alert skips both scheduled tasks. |
| Vendor databases | Automatic updates stop. Router imports use [local vendor data](VENDOR_ASSIGNMENT.md) when a lookup is needed. A missing vendor file can leave the manufacturer unknown. |
| Local network scans | Scans, device tracking and scan validation continue. |
| Backups and maintenance | Scheduled database backups, report archiving and local maintenance continue according to their settings. |

On the next regular network scan, the local **Internet** device displays
`Offline Mode` in its IP field. It remains present in the device list. This
status does not indicate WAN connectivity. Switching to or from the placeholder
does not generate an IP change event, notification or entry in `IP_changes.log`.
Satellite Internet entries keep their own reported addresses.

## Read saved update information

Open [Update Check](MAINTENANCE.md#update-check) to see local versions and any Pi.Alert release notes saved before the host went offline. **Paused** means the automatic check is suspended. The saved version may be out of date. **Check for Updates** still requests current versions from GitHub and needs Internet access.

## Networks without a default route

Pi.Alert normally identifies its own host using the local routing table. If
that lookup fails, it checks active interfaces against `SCAN_SUBNETS`. When
there is exactly one matching MAC and IPv4 address pair, Pi.Alert includes it
in the scan. If the choice is ambiguous, Pi.Alert skips automatic identification
and the host can appear offline unless another scan source detects it.

On a host with multiple interfaces, specify the interface and subnet to scan.
For example, for a single LAN on `eth0` you could use the following setting.

```python
SCAN_SUBNETS = ['192.168.10.0/24 --interface=eth0']
```

## User-configured services

Web service and ICMP monitoring, satellite imports, notifications, MQTT and
manual tools remain available. Configure destinations that the host can reach,
such as a local web service, SMTP server or MQTT broker. Pi.Alert still tries
to reach configured external destinations. Unreachable services can time out
or trigger alerts. Manual downloads, update checks and speed tests need
access to their respective servers.

To resume scheduled Internet tasks, set `OFFLINE_MODE = False`. The next
successful WAN lookup replaces the placeholder. Subsequent public IP changes
are recorded normally and follow the Internet device's event notification
setting.

## Check an isolated installation

After saving, confirm **Offline mode → Active** in System information. Wait for the next scheduled task and one full main scan. Check the scheduled task log, verify the local Internet placeholder and confirm that a known local host still updates. Test a local report channel separately. If a target is timing out, review DNS and every destination configured for that service.

![Active offline mode under General](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/offline-mode.png)

[Configuration reference](PIALERT_CONF.md) · [Scanning](SCANNING.md) · [Documentation](README.md)
