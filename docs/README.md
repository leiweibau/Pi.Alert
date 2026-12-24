# Pi.Alert documentation

Start with the [installation instructions](../README.md#installation) or the [illustrated first start guide](FIRST_START_GUIDE.md). For an existing installation, use the [configuration reference](PIALERT_CONF.md) or look up a [command](PIALERTCLI.md).

## First visit

[Open Pi.Alert and explore the device list](FIRST_START_GUIDE.md) or [choose a chapter](FIRST_START_GUIDE.md#take-the-tour). The screenshots follow a newly discovered phone and a printer that goes offline.

| Goal | First start guide |
| --- | --- |
| Find your way around | [1 · Navigation and reports](guide/001.md) · [2 · Check the first scan](guide/002.md) · [3 · Scans and imports](guide/003.md) |
| Identify a device and follow its history | [4 · Device list](guide/004.md) · [5 · Device details](guide/005.md) · [6 · Events, presence and journal](guide/006.md) |
| Explore the other pages | [7 · Network, web services and ICMP](guide/007.md) · [8 · Dashboard and appearance](guide/008.md) · [9 · Alerts and backups](guide/009.md) |

## Set up Pi.Alert

| Task | Guide |
| --- | --- |
| Install or upgrade | [Linux distributions](LINUX-DISTRIBUTIONS.md) · [Updating](../README.md#updating) · [Moving to /opt](MIGRATION_HOME_TO_OPT.md) |
| Preview the interface | [Screenshots and themes](SCREENSHOTS.md) |
| Protect access | [Security](SECURITY.md) · [Two-factor authentication](OTP.md) · [Lost authenticator](OTP.md#recover-access) |
| Configure discovery | [Scan sources and schedules](SCANNING.md) · [Imports](guide/003.md) · [Offline mode](OFFLINE_MODE.md) |
| Connect remote sites | [Satellites](SATELLITES.md) · [Proxy server](PROXY_MODE.md) |

## Monitor and manage

| Task | Guide |
| --- | --- |
| Identify devices | [Device details and assignments](DEVICE_MANAGEMENT.md) · [Private MAC addresses](RAMDOM_MAC.md) · [Vendors](VENDOR_ASSIGNMENT.md) |
| Keep a phone recognizable on home Wi-Fi | [iPhone and iPad](DEVICE_MANAGEMENT.md#ios) · [Android](DEVICE_MANAGEMENT.md#android) · [After an address change](DEVICE_MANAGEMENT.md#after-changing-the-wi-fi-address) |
| Organize the inventory | [Bulk editor](BULKEDITOR.md) · [Network map and ports](NETWORK_RELATIONSHIP.md) · [Actions and tools](TOOLS.md) |
| Customize the interface | [Appearance and sidebar filters](APPEARANCE.md) · [Favicon catalog](ICONS.md) |
| Check availability | [Web services](WEBSERVICES.md) · [ICMP hosts](ICMP_MONITORING.md) |
| Send alerts | [Notification channels and MQTT](NOTIFICATIONS.md) · [Email](NOTIFICATION_MAIL.md) · [Telegram](NOTIFICATION_TELEGRAM.md) |
| Integrate other systems | [API and Home Assistant](API-USAGE.md) · [MQTT discovery](NOTIFICATIONS.md#mqtt-and-home-assistant) |
| Review example reports | [Internet address change](report_sample_1.html) · [New and down devices](report_sample_2.html) · [Rendered examples](SCREENSHOTS.md#reports) |

## Maintain and troubleshoot

- [Back up and restore](BACKUP_RESTORE.md) before an update, cleanup or migration.
- [Review maintenance actions](MAINTENANCE.md), including invalid MAC addresses.
- Check [frequently asked questions](HELP_FAQ.md) and [troubleshooting](TROUBLESHOOTING.md).
- Review the [historical feature comparison](VERSIONCOMPARE.md) or [uninstall Pi.Alert](UNINSTALL.md).

## For contributors

[Adding a configuration setting](ADDING_CONFIGURATION_SETTINGS.md) · [CSRF protection](CSRF_PROTECTION.md) · [Report a vulnerability privately](SECURITY.md#reporting-security-vulnerabilities)

[Project overview](../README.md)
