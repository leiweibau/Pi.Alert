# Pi.Alert documentation

New to Pi.Alert? [Install Pi.Alert](../README.md#installation) and [take the illustrated tour](FIRST_START_GUIDE.md). Follow a phone as it joins the network and find out why a printer went offline.

Use **?** in the Pi.Alert header to open the [offline manual](OFFLINE_MODE.md#local-documentation) or save a copy for another device.

**Quick links** · [pialert.conf](PIALERT_CONF.md) · [pialert-cli](PIALERTCLI.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Account recovery](OTP.md#recover-access)

| What would you like to do? | Start here |
| --- | --- |
| [Get started and customize the interface](#getting-started-and-appearance) | Install Pi.Alert, check the first scan or change the layout. |
| [Set up scans and imports](#scans-and-imports) | Choose a network, import clients or connect another site. |
| [Manage devices and monitoring](#devices-and-monitoring) | Identify a phone, map connections or monitor a host or website. |
| [Set up notifications and integrations](#notifications-and-integrations) | Choose which events to report and connect other applications. |
| [Maintain and secure Pi.Alert](#maintenance-and-security) | Protect access, back up data, update or move an installation. |
| [Get help](#help-and-troubleshooting) | Find an answer by symptom or check the logs. |

[Reference](#reference) · [For contributors](#for-contributors) · [Project overview](../README.md)

<a name="first-visit"></a>

## Getting started and appearance

- **Install and sign in.** Read the [distribution notes](LINUX-DISTRIBUTIONS.md), follow the [installation instructions](../README.md#installation) and [open Pi.Alert](FIRST_START_GUIDE.md#open-pialert).
- **Explore the interface.** Browse [screenshots and themes](SCREENSHOTS.md), [read the dashboard](guide/008.md#read-the-dashboard) or [find the menus](guide/001.md).
- **Make it your own.** Change [columns, menus and widgets](APPEARANCE.md), [save a sidebar filter](APPEARANCE.md#save-and-edit-a-sidebar-filter) or [choose a favicon](ICONS.md).

### First start guide

[Start the tour](FIRST_START_GUIDE.md) or [choose a chapter by learning goal](FIRST_START_GUIDE.md#take-the-tour). Each chapter links to the next.

| Goal | Chapters |
| --- | --- |
| Find your way around | [1 · Navigation and reports](guide/001.md) · [2 · Check the first scan](guide/002.md) · [3 · Scans and imports](guide/003.md) |
| Identify a device and follow its history | [4 · Device list](guide/004.md) · [5 · Device details](guide/005.md) · [6 · Events, presence and journal](guide/006.md) |
| Explore the other pages | [7 · Network, web services and ICMP](guide/007.md) · [8 · Dashboard and appearance](guide/008.md) · [9 · Alerts and backups](guide/009.md) |

<a name="set-up-pialert"></a>

## Scans and imports

[Choose a source](guide/003.md#which-source-do-i-need) if you are unsure how Pi.Alert can see a device.

| Task | Instructions |
| --- | --- |
| Scan this network | [Interfaces, subnets and VLANs](SCANNING.md#choose-a-network) · [Schedules](SCANNING.md) · [Pauses](SCANNING.md#timing-and-pauses) · [Unexpected DHCP servers](SCANNING.md#detect-unexpected-dhcp-servers) |
| Import DNS and DHCP clients | [Pi-hole 5 and 6](IMPORTS.md#pi-hole-dns) · [Pi-hole DHCP](IMPORTS.md#pi-hole-dhcp) · [AdGuard Home](IMPORTS.md#adguard-home) |
| Connect a router or firewall | [All imports and settings](IMPORTS.md) · [Routers and controllers](IMPORTS.md#routers-and-controllers) · [pfSense](IMPORTS.md#pfsense) · [OPNsense](IMPORTS.md#opnsense) · [OPNsense permissions](IMPORTS.md#custom-least-privilege-acl) |
| Scan a remote site | [Register a satellite](SATELLITES.md) · [Set up a proxy](PROXY_MODE.md) · [HTTP Basic Authentication](PROXY_MODE.md#http-basic-authentication) |
| Run without Internet access | [Offline mode](OFFLINE_MODE.md) · [Check an isolated installation](OFFLINE_MODE.md#check-an-isolated-installation) |

<a name="monitor-and-manage"></a>

## Devices and monitoring

| Task | Instructions |
| --- | --- |
| Identify a new entry | [Device status and colors](guide/004.md#what-do-the-colors-mean) · [Edit a device](DEVICE_MANAGEMENT.md) · [Assign a vendor](VENDOR_ASSIGNMENT.md) |
| Keep a phone recognizable on home Wi-Fi | [Private MAC addresses](RAMDOM_MAC.md) · [iPhone and iPad](DEVICE_MANAGEMENT.md#ios) · [Android](DEVICE_MANAGEMENT.md#android) · [After an address change](DEVICE_MANAGEMENT.md#after-changing-the-wi-fi-address) |
| Organize the inventory | [Group interfaces](DEVICE_MANAGEMENT.md#group-a-laptops-ethernet-and-wi-fi-addresses) · [Edit several devices](BULKEDITOR.md) · [Map switches and ports](NETWORK_RELATIONSHIP.md) |
| Check availability | [Web services](WEBSERVICES.md) · [ICMP hosts](ICMP_MONITORING.md) · [Events, sessions, presence and journal](guide/006.md) |
| Run a tool | [Device actions](TOOLS.md) · [Wake-on-LAN and Nmap](TOOLS.md#check-a-device) · [Internet speed tests](TOOLS.md#measure-internet-speed) |

## Notifications and integrations

| Task | Instructions |
| --- | --- |
| Choose events and destinations | [Device alerts](DEVICE_MANAGEMENT.md#events-and-alerts) · [Web service alerts](WEBSERVICES.md#choose-alerts) · [Compare channels](NOTIFICATIONS.md#choose-a-channel) |
| Configure delivery | [Email](NOTIFICATION_MAIL.md) · [Telegram](NOTIFICATION_TELEGRAM.md) · [Discord](NOTIFICATIONS.md#other-destinations) · [ntfy](NOTIFICATION_NTFY.md) · [Pushsafer](NOTIFICATION_PUSHSAFER.md) · [Pushover](NOTIFICATION_PUSHOVER.md) |
| Read reports | [Reports and archive](guide/001.md#reports) · [Rendered examples](SCREENSHOTS.md#reports) · HTML samples for [an IP change](report_sample_1.html) and [new or down devices](report_sample_2.html) |
| Connect another application | [API examples](API-USAGE.md) · [Homepage widget](API-USAGE.md#homepage) · Home Assistant via [REST](API-USAGE.md#home-assistant) or [MQTT discovery](NOTIFICATIONS.md#mqtt-and-home-assistant) |

<a name="maintain-and-troubleshoot"></a>

## Maintenance and security

- **Protect access.** Review [security practices](SECURITY.md), [manage the login](PIALERTCLI.md#common-tasks) and [set up two-factor authentication](OTP.md).
- **Protect your data.** [Back up and restore Pi.Alert](BACKUP_RESTORE.md), [undo a configuration change](BACKUP_RESTORE.md#recover-a-configuration-change) or [check retention](BACKUP_RESTORE.md#retention-and-exports).
- **Clean up records.** Review [maintenance actions](MAINTENANCE.md) and [remove invalid MAC addresses](MAINTENANCE.md#remove-empty-or-invalid-mac-addresses).
- **Check for updates.** [Read saved release notes](MAINTENANCE.md#update-check), [update satellites](MAINTENANCE.md#update-satellites) or [update GeoLite2](MAINTENANCE.md#update-geolite2).
- **Change an installation.** [Update Pi.Alert](../README.md#updating), [move or reinstall](MIGRATION_HOME_TO_OPT.md) or [uninstall](UNINSTALL.md).

## Help and troubleshooting

[Find a problem by symptom](TROUBLESHOOTING.md) · [Frequently asked questions](HELP_FAQ.md) · [Find logs and journal entries](MAINTENANCE.md#journal-and-logs)

- [The scan found no devices](TROUBLESHOOTING.md#no-devices-after-a-scan) or [Pi-hole returns an error](TROUBLESHOOTING.md#pi-hole-6-url-or-json-errors-during-a-scan).
- [An alert never arrived](NOTIFICATIONS.md#trace-a-missing-notification) or [a satellite proxy stopped delivering scans](PROXY_MODE.md#diagnose-the-exchange).
- [I lost my password](FIRST_START_GUIDE.md#if-you-need-a-new-password) or [my authenticator](OTP.md#recover-access).
- [An update failed](TROUBLESHOOTING.md#repair-after-a-failed-update).

## Reference

[Configuration options](PIALERT_CONF.md#find-a-setting) · [Validate a configuration](PIALERT_CONF.md) · [Command-line reference](PIALERTCLI.md) · [Historical feature comparison](VERSIONCOMPARE.md)

## For contributors

[Add a configuration setting](ADDING_CONFIGURATION_SETTINGS.md) · [CSRF protection](CSRF_PROTECTION.md) · [Report a vulnerability privately](SECURITY.md#reporting-security-vulnerabilities)

[Back to the documentation index](#pialert-documentation) · [Project overview](../README.md)
