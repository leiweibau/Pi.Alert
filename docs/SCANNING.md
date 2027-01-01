# Scanning and schedules

[Documentation](README.md) / [Scans and imports](README.md#scans-and-imports)

[Choose a scan source](guide/003.md#which-source-do-i-need) · [Local network and VLANs](#choose-a-network) · [Import clients](IMPORTS.md) · [Remote sites](SATELLITES.md) · [Pause scanning](#timing-and-pauses) · [Unexpected DHCP servers](#detect-unexpected-dhcp-servers)

Check the installed user's crontab against [the supplied schedule](../install/pialert.opt.cron). The times below assume the standard installation and the host's cron time zone.

| Job | When it runs | What to check |
| --- | --- | --- |
| Main scan (`1`) | Every five minutes | ARP and enabled imports, device state, ICMP, rogue DHCP and MQTT. Web services run on minutes ending in 0. |
| `internet_IP` | Every three minutes | WAN check, scheduled tasks and the detailed Nmap queue. See [offline mode](OFFLINE_MODE.md) for exceptions. |
| `update_vendors` | Monday at 03:00 | [Vendor data](VENDOR_ASSIGNMENT.md) and Vendor Update log. |
| `cleanup` | Sunday and Thursday at 02:00 with the installed `*/4` weekday field | History cleanup. Check `DAYS_TO_KEEP_ONLINEHISTORY` and `DAYS_TO_KEEP_EVENTS`. |

**Settings → Log viewer** shows the logs. The header countdown assumes a five-minute main job. It can disagree with a customized crontab. A changed database timestamp alone cannot confirm scan completion.

## Choose a network

On the scan host, run `ip -br -4 address` and `ip route`. Choose the active interface on the target network. Start with one subnet you manage and compare its results with a known device. For the directly attached network, `SCAN_SUBNETS = '--localnet --interface=eth0'` is sufficient. Replace `eth0` with your interface name.

```python
ARPSCAN_ACTIVE = True
SCAN_SUBNETS = [
    '192.168.10.0/24 --interface=eth0',
    '192.168.20.0/24 --interface=eth0 --vlan=20',
]
```

The second example requires VLAN 20 to be tagged on that link. If the OS already exposes a VLAN interface, select that interface and avoid adding the tag twice. ARP works within a local broadcast domain. For a routed network use a [router import](IMPORTS.md#routers-and-controllers) or a [satellite](SATELLITES.md).

`ARPSCAN_ACTIVE = False` skips local ARP. Other configured sources can still detect the device. Review all sources before deleting a device that keeps returning. Check prefix matches in `MAC_IGNORE_LIST` and `IP_IGNORE_LIST` and wildcard matches in `HOSTNAME_IGNORE_LIST`. A broad prefix can hide other devices.

## Timing and pauses

The three-minute job evaluates `AUTO_UPDATE_CHECK_CRON`, `AUTO_DB_BACKUP_CRON`, `REPORT_NEW_CONTINUOUS_CRON` and `SPEEDTEST_TASK_CRON` when the corresponding feature is enabled. Choose a reachable minute. For example, `6 * * * *` means minute 6 of every hour. Use the [configuration reference](PIALERT_CONF.md#custom-cronjobs) for the internal weekday numbering.

For a timed pause use **Settings → Security** or [pialert-cli](PIALERTCLI.md). The pause marker is `config/setting_stoppialert`. The CLI pause also runs `killall arp-scan` and can affect other instances on the host. A scan already in progress may still finish other steps. Check the log before maintenance. Resume scanning and verify a fresh run.

## Detect unexpected DHCP servers

Identify all trusted DHCP server addresses first, including redundant servers. Replace the example addresses.

```python
DHCP_SERVER_ADDRESS = ['192.168.10.1', '192.168.10.2']
SCAN_ROGUE_DHCP = True
```

One server can be supplied as a single string. Check the main scan log and web reports after enabling detection. Confirm unexpected offers against the network configuration. Detection does not block a DHCP server. The [Pi-hole lease import](IMPORTS.md#pi-hole-dhcp) is a separate feature.

### Acknowledge a rogue DHCP alert

When Pi.Alert detects an unexpected DHCP server, it uses the [device and ICMP reporting channels](NOTIFICATIONS.md#choose-a-channel). With `REPORT_WEBGUI = True`, it also creates a **Rogue DHCP Server** report in [Reports](guide/001.md#reports).

**Leave the report in the current list while you investigate.** Scans continue, but Pi.Alert suppresses further rogue DHCP alerts on all channels while any such report remains there. This also covers a different DHCP server detected later. Reading the report or dismissing a push notification leaves the alert active.

To acknowledge the alert, **archive** the report to keep a copy or **delete** it. Once the last current **Rogue DHCP Server** report is gone, the next scan that finds an unexpected server can alert you again, even if the same server has been present all along.

Two [web report settings](PIALERT_CONF.md#webgui-reporting) affect this behavior.

- With `REPORT_WEBGUI = False`, Pi.Alert creates no new local report. If no earlier report remains in the current list, external channels can receive an alert on every scan that detects an unexpected server.
- With `REPORT_TO_ARCHIVE` above `0`, automatic archiving has the same effect as manual acknowledgment. Set it to `0` to keep reports in the current list until someone archives or deletes them. This setting applies to all report types.

[Documentation](README.md) · [ARP settings](PIALERT_CONF.md#arp-scan-options--samples) · [No devices after a scan](TROUBLESHOOTING.md#no-devices-after-a-scan)
