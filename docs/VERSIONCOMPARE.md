# Pi.Alert feature comparison

[Documentation](README.md) / [Reference](README.md#reference)

The original-project column is a historical comparison. It does not describe current third-party forks. Green indicates availability and red indicates absence in the comparison.

For setup instructions use the [documentation index](README.md).

| Area | Feature | **Pi.Alert (leiweibau)** | **Pi.Alert (original)** |
|---|---|:---:|:---:|
| **Security** | Login | 🟢 | 🔴 |
|  | API-Key for API-Calls | 🟢 | 🔴 |
|  | Journal (Frontend/Backend) | 🟢 | 🔴 |
| | [TOTP](OTP.md) and CLI recovery | 🟢 | 🔴 |
| **Scans / Imports** | Scan methods | arp-scan, nmap, ping | arp-scan |
|  | Import methods | Pi-hole 5.x / 6.x, dnsmasq,<br>FRITZ!Box, MikroTik, UniFi,<br>Asus Router, OpenWrt, pfSense, OPNsense, AdGuard Home | Pi-hole 5.x, dnsmasq |
|  | Default ARP schedule | Every 5 minutes | 1 cycle every 5 min with 6 retries<br>1 cycle every 15 min with much more retries |
|  | Hostname detection | DNS<br>mDNS<br>NetBIOS | DNS |
|  | Web Services / Monitoring | 🟢 | 🔴 |
|  | ICMP Monitoring (ping) | 🟢 | 🔴 |
|  | Rogue DHCP Detection | 🟢 | 🔴 |
|  | Ignorelist (MAC, Name, IP)| 🟢 | 🔴 |
|  | Satellites (Remote Scan) | 🟢 | 🔴 |
| | [Offline mode](OFFLINE_MODE.md) and [proxy authentication](PROXY_MODE.md#http-basic-authentication) | 🟢 | 🔴 |
| **User Interface** | Skins / Themes / Darkmode | 🟢 / 🟢 / 🟢 | 🟢 / 🔴 / 🔴 |
|  | FavIcon / Homescreen Icon| 🟢 | 🔴 |
|  | Column configuration (Devicelist)| 🟢 | 🔴 |
|  | Bulk Editor | 🟢 | 🔴 |
|  | Network activity graph | 🟢 | 🔴 |
|  | Configuration editor | 🟢 | 🔴 |
|  | Multiple languages | 🟢 | 🔴 |
|  | Network relationship page | 🟢 | 🔴 |
|  | Custom predefined filters in the sidebar | 🟢 | 🔴 |
|  | Exclude devices from presence page | 🟢 | 🔴 |
|  | System/Pi.Alert status page | 🟢 | 🔴 |
|  | Dashboard | 🟢 | 🔴 |
|  | [Offline help](OFFLINE_MODE.md#local-documentation) | 🟢 | 🔴 |
| | [Device assignments](DEVICE_MANAGEMENT.md) and [saved filter scope](APPEARANCE.md) | 🟢 | 🔴 |
| **Notifications** | Email | 🟢 | 🔴 |
|  | Push Services | Pushover, Pushsafer,<br>ntfy, Telegram, Discord | 🔴 |
|  | Notifications on Web interface | 🟢 | 🔴 |
|  | Notification test | 🟢 | 🔴 |
|  | Download notifications as PDF | 🟢 | 🔴 |
|  | Repeated new-device notifications | 🟢 | 🔴 |
|  | MQTT Messages (general Status) | 🟢 | 🔴 |
|  | MQTT Messages per device | 🟢 | 🔴 |
| | [MQTT subnet counters and retained topic cleanup](NOTIFICATIONS.md#mqtt-and-home-assistant) | 🟢 | 🔴 |
| **Maintenance** | Backup / Restore Database | 🟢 | 🔴 |
|  | Backup / Restore Configfile | 🟢 | 🔴 |
|  | Export / Download devices as CSV file | 🟢 | 🔴 |
|  | DB Cleanup | 🟢 | 🔴 |
|  | Update Check (manual / automatically)| 🟢 / 🟢 | 🔴 / 🔴 |
|  | Log-Viewer | 🟢 | 🔴 |
| | [Archive selection and invalid MAC cleanup](MAINTENANCE.md) | 🟢 | 🔴 |
| **Misc** | CLI Tool | 🟢 | 🔴 |
|  | API | 🟢 | 🔴 |
|  | Wake-on-LAN | 🟢 | 🔴 |
|  | Manual nmap Scan per device | 🟢 | 🔴 |
|  | Speedtest (manual / automatically)| 🟢 / 🟢 | 🔴 / 🔴 |
|  | Hotkeys | 🟢 | 🔴 |


[Documentation](README.md)
