# pialert.conf

[Documentation](README.md) / [Reference](README.md#reference)

[Find a setting](#find-a-setting) · [Password syntax](#passwords-the-same-text-in-the-web-editor-and-the-shell) · [Command-line reference](PIALERTCLI.md)

Edit `config/pialert.conf` in **Settings → Edit Pi.Alert Config** or on the host. Change existing assignments in place. A masked value in the editor represents a stored secret. Avoid copying a masked configuration into a shell editor.

Validate a file before replacing the active configuration. Adjust both paths for a custom installation.

```bash
sudo python3 /opt/pialert/back/validate_pialert_config.py /opt/pialert/config/pialert.conf --expected-pialert-path /opt/pialert
```

Success is silent with exit status 0. Check any reported key, line and expected type. Validation cannot confirm interface availability, credentials or connectivity. Check the relevant log after the next run.

## Find a setting

| Topic | Settings | Instructions |
| --- | --- | --- |
| General | [Passwords](#passwords-the-same-text-in-the-web-editor-and-the-shell) · [Paths, login and backups](#general-settings) · [Modules](#other-modules) · [Schedules](#custom-cronjobs) | [Backup and restore](BACKUP_RESTORE.md) · [Offline mode](OFFLINE_MODE.md) |
| Scans | [ARP and ignore lists](#arp-scan-options--samples) · [DHCP detection](#special-protocol-scanning) · [ICMP](#icmp-monitoring-options) | [Scan schedule](SCANNING.md) · [VLANs](SCANNING.md#choose-a-network) |
| Imports | [Pi-hole](#pi-hole-configuration) · [AdGuard Home](#adguard-configuration) · [Routers and firewalls](#imports-and-satellites) · [Satellites](#satellite-configuration) | [Import guide](IMPORTS.md) · [Proxy setup](PROXY_MODE.md) |
| Notifications | [SMTP](#mail-account-settings) · [Email](#mail-reporting) · [Web reports](#webgui-reporting) · [MQTT](#mqtt-reporting) | [Choose a channel](NOTIFICATIONS.md#choose-a-channel) |
| Push services | [Pushsafer](#pushsafer) · [Pushover](#pushover) · [ntfy](#ntfy) · [Telegram](#telegram) · [Discord](#discord) | [ntfy](NOTIFICATION_NTFY.md) · [Pushsafer](NOTIFICATION_PUSHSAFER.md) · [Pushover](NOTIFICATION_PUSHOVER.md) · [Discord](NOTIFICATIONS.md#other-destinations) · [Telegram bot](NOTIFICATION_TELEGRAM.md) |
| Network and history | [DynDNS and IP](#dyndns-and-ip) · [Speed tests](#automatic-speedtest) · [History](#maintenance-tasks) · [Web service URLs](#web-service-target-handling) | [Tools](TOOLS.md) · [Maintenance](MAINTENANCE.md) |

## General settings and schedules

### Passwords: the same text in the Web editor and the shell

With `CONFIG_PASSWORDS_RAW = True`, paste a single-line service password
directly after `=` or use exactly one space and an outer pair of single quotes.
Neither form needs escaping. For example, `SMTP_PASS = 'abc''` sets the
password to `abc'`. Only the space and the first and last quotes are removed.
Quotes inside the password, backslashes, `#`, `=`, Unicode and spaces are literal.
The closing quote must be the last character on the line. Without that exact
wrapper, every character after `=` is included. Put comments on separate lines.
Both `SMTP_PASS=` and `SMTP_PASS = ''` set an empty password.

```text
CONFIG_PASSWORDS_RAW = True
SMTP_PASS=p@ss'"\word#=$!
REPORT_MQTT_PASSWORD = 'another\password''
SATELLITE_HTTP_BASIC_AUTH_PASSWORD=
```

This applies to `SMTP_PASS`, `REPORT_MQTT_PASSWORD`, `NTFY_PASSWORD`,
`DDNS_PASSWORD`, `PIHOLE6_PASSWORD`, `FRITZBOX_PASS`, `MIKROTIK_PASS`,
`UNIFI_PASS`, `OPENWRT_PASS`, `ASUSWRT_PASS`, `ADGUARD_PASSWORD` and
`SATELLITE_HTTP_BASIC_AUTH_PASSWORD`. Other string settings, including API tokens,
user names and the **hashed** `PIALERT_WEB_PASSWORD`, use their existing quoted
syntax. Actual line breaks and NUL bytes cannot be included in a password.

Existing files without the format setting remain readable using their legacy
syntax. The updater and Web editor convert decoded password values to the new
format, preserving credentials and moving inline comments onto separate lines.
To convert an old file, use the updater, save through
the Web editor, or run `install/migrate_pialert_config.py` against a backed-up
configuration. Old backups remain readable. The Web editor continues to mask
stored passwords. An unchanged mask preserves the current password. To replace
a password, replace the masked text, keeping the outer quotes if present.

### General Settings

| Option               | Description |
|--------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| PIALERT_PATH             | This variable is set during installation and should not be changed.                                                                                                                                                                                |
| DB_PATH                  | This variable is set during installation and should not be changed.                                                                                                                                                                                |
| LOG_PATH                 | This variable is set during installation and should not be changed.                                                                                                                                                                                |
| CONFIG_PASSWORDS_RAW | Enables literal service passwords. See the [password format](#passwords-the-same-text-in-the-web-editor-and-the-shell) before converting an existing file. |
| PRINT_LOG                | If this entry is set to True, additional timestamps for the individual sub-functions are added to the scan log. By default this entry is set to False                                                                                              |
| VENDORS_DB               | This variable is set during installation and should not be changed.                                                                                                                                                                                |
| PIALERT_APIKEY | Optional key for the [status API](API-USAGE.md). Leave it empty (`''`) to disable access. Generate or rotate it under **Settings** or with `pialert-cli set_apikey`. Use one quoted string. A whitespace-only value disables access. Other keys must match exactly. |
| PIALERT_WEB_PROTECTION   | Enables password protection for the web interface. Manage [TOTP](OTP.md) separately. Disabling login suspends the second factor and retains the key. |
| PIALERT_WEB_PASSWORD | Web login hash. Set the password with [pialert-cli](PIALERTCLI.md). Raw service password handling does not apply. |
| NETWORK_DNS_SERVER       | IP address of the DNS server in the network. This entry is required to attempt to resolve a hostname in the network.                                                                                                                               |
| AUTO_UPDATE_CHECK | Set to `True` to check for Pi.Alert server updates on the configured schedule. When a newer version is available, Pi.Alert saves the release notes in `front/auto_Update.info`. Use [Update Check](MAINTENANCE.md#update-check) to read them or check satellites and GeoLite2 manually. |
| AUTO_DB_BACKUP | Schedules a database ZIP containing two SQLite snapshots and a separate dated configuration backup. Manual **DB Backup** remains available independently. |
| AUTO_DB_BACKUP_KEEP | Number of newest matching files retained per set by automatic cleanup. Dated configuration copies and database ZIPs from manual operations can also match. See [retention](BACKUP_RESTORE.md#retention-and-exports). |
| REPORT_NEW_CONTINUOUS    | Enables or disables the recurring notification for devices marked as "New".                                                                                                                                                                        |
| NEW_DEVICE_PRESET_EVENTS | Sets **Alert All Events** after the first report and reapplies it while [New Device](DEVICE_MANAGEMENT.md#events-and-alerts) is checked. The initial discovery can still trigger a report. |
| NEW_DEVICE_PRESET_DOWN | Sets **Alert Down** on each device reporting cycle while **New Device** is checked. Clear the flag to keep individual alert settings. |
| SYSTEM_TIMEZONE | Time zone used by the web interface, for example `Europe/Berlin`. The configured zone overrides the PHP default. The fallback is `Europe/Berlin`. Check the host clock and cron time zone separately. |
| OFFLINE_MODE             | Set to `True` after installation to run Pi.Alert without Internet access. Configured monitoring targets, integrations, notifications and manual actions remain available. See [Offline mode](OFFLINE_MODE.md) for the tasks Pi.Alert skips. |

### Other Modules

| Option            | Description |
|-------------------|----------------------------------------------------------------------------------------|
| SCAN_WEBSERVICES | Enables [web service monitoring](WEBSERVICES.md) on ten-minute boundaries with the installed scan schedule. |
| ICMPSCAN_ACTIVE | Enables [ICMP monitoring](ICMP_MONITORING.md) in the main scan. |
| SATELLITES_ACTIVE | Enable the Satellite management and import function. One or more companion scripts can perform remote scans and send them to the central Pi.Alert instance. |

### Special Protocol Scanning

[Detect unexpected DHCP servers](SCANNING.md#detect-unexpected-dhcp-servers) · [Acknowledge an alert](SCANNING.md#acknowledge-a-rogue-dhcp-alert)

| Option               | Description |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| SCAN_ROGUE_DHCP     | Activates the search for foreign, also called "rogue", DHCP servers. This function is used to detect whether there is a foreign DHCP server in the network that could take control of IP management. |
| DHCP_SERVER_ADDRESS | The IP of the known DHCP server is stored here. A list of DHCP servers is also supported                                                                                                                 |

### Custom Cronjobs

Use five fields in the order minute, hour, day of month, month and weekday. The installed scheduler evaluates these settings every three minutes. Pick reachable minutes such as 0, 3 or 51. The internal weekday check uses Monday = 0 through Sunday = 6. See [scan timing](SCANNING.md).

| Option               | Description |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| AUTO_UPDATE_CHECK_CRON | Schedule for the automatic Pi.Alert check when `AUTO_UPDATE_CHECK = True`. `0 3,9,15,21 * * *` selects four checks per day. [Offline mode](OFFLINE_MODE.md#read-saved-update-information) suspends this task. |
| AUTO_DB_BACKUP_CRON | Schedule for automatic database and configuration backups. `6 * * * *` means minute 6 of each hour. |
| REPORT_NEW_CONTINUOUS_CRON | Schedule for reminders about devices still marked as new. `0 * * * *` selects the start of each hour. |
| SPEEDTEST_TASK_CRON | Five scheduling fields. `51 * * * *` runs hourly at minute 51, subject to `SPEEDTEST_TASK_ACTIVE` and offline mode. See [Tools](TOOLS.md). |

## Notifications and MQTT

Enable a channel for devices and ICMP, web services, or both. Either switch also enables [system notifications](NOTIFICATIONS.md#choose-a-channel) for that channel. MQTT has separate settings.

Replace sample credentials and destinations before enabling a channel. The validator and web editor check active targets. A scan that encounters an incomplete legacy target skips that delivery, logs the affected setting and continues with the other channels. The editor masks the Discord webhook and ntfy topic as well as passwords. Leave the mask unchanged to preserve the saved value. See [delivery and retries](NOTIFICATIONS.md#delivery-and-retries).

### Mail-Account Settings

[Email setup and delivery test](NOTIFICATION_MAIL.md)

| Option               | Description |
|-----------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| SMTP_SERVER     | Address of the e-mail server (e.g. smtp.gmail.com)                                                                                                |
| SMTP_PORT       | The port of the SMTP server. The port may vary depending on the server configuration.                                                             |
| SMTP_USER       | User name used to authenticate with the SMTP server.                                                                                              |
| SMTP_PASS       | Password used to authenticate with the SMTP server.                                                                                               |
| SMTP_CA_FILE | Absolute path to a PEM file for a [private CA or self-signed SMTP server](NOTIFICATION_MAIL.md#private-mail-servers-and-upgrades). Leave empty to trust only system certificates. STARTTLS and SMTP over TLS verify the server name. |
| SMTP_SSL        | Use SSL immediately when connecting to the SMTP server (SMTPS / SSL-on-connect).                                                                  |
| SMTP_SKIP_TLS   | Skip STARTTLS after connecting with regular SMTP. This setting is ignored when `SMTP_SSL` is True.                                                |
| SMTP_SKIP_LOGIN | There are SMTP servers which do not require a login. In such a case, this value can be set to True.                                               |

**SMTP transport modes**

- `SMTP_SSL = True`: Connect with SMTPS / SSL-on-connect. STARTTLS is not used.
- `SMTP_SSL = False` and `SMTP_SKIP_TLS = False`: Connect with SMTP and upgrade the connection with STARTTLS.
- `SMTP_SSL = False` and `SMTP_SKIP_TLS = True`: Connect with SMTP without TLS.

### WebGUI Reporting

| Option               | Description |
|----------------------|------------------------------------------------------------------------------------------------------|
| REPORT_WEBGUI        | Saves device, ICMP and rogue DHCP reports in the web interface. Without a current [rogue DHCP report](SCANNING.md#acknowledge-a-rogue-dhcp-alert), external alerts can repeat on each detection. |
| REPORT_WEBGUI_WEBMON | Enables/disables the notifications about changes in the monitored web services in the web interface. |
| REPORT_TO_ARCHIVE    | Age in hours after which Pi.Alert automatically archives reports. `0` disables automatic archiving. Archiving the last current rogue DHCP report allows the next detection to trigger another alert. |

### MQTT Reporting

[Broker setup and Home Assistant discovery](NOTIFICATIONS.md#mqtt-and-home-assistant)

| Option               | Description |
|----------------------|---------------------------------------------------------------------------------------------------|
| REPORT_TO_MQTT       | General activation/deactivation of the MQTT function.                                             |
| REPORT_MQTT_BROKER   | The IP or host name of the MQTT server/broker. The URL scheme "mqtt://" is not supported as input and must be removed. |
| REPORT_MQTT_PORT     | The port under which the MQTT server can be accessed. The standard MQTT port is 1883. If SSL/TLS is used, 8883 is usually used. |
| REPORT_MQTT_USERNAME | Username for logging in to the MQTT server. If no authentication is used, leave this field blank. |
| REPORT_MQTT_PASSWORD | Password for logging in to the MQTT server. If no authentication is used, leave this field blank. |
| REPORT_MQTT_TLS      | Enable or disable SSL/TLS.            |
| PUBLISH_MQTT_STATUS  | Activation or deactivation of general information about the Pi.Alert installation. The following sensors are created: “Pi.Alert Status”, “Pi.Alert local”, “Pi.Alert \<Satellite Name\>”           |
| PUBLISH_MQTT_SUBNET_STATUS | Publishes per-local-IPv4-subnet counters when `REPORT_TO_MQTT` is also `True`. This switch is independent of `PUBLISH_MQTT_STATUS` and defaults to `False`. |

When subnet status is enabled, Pi.Alert discovers directly attached IPv4
networks from active local interfaces without root privileges. IPv6 networks
are not included. Each valid managed Device and ICMP target is assigned to
exactly one network. When networks overlap, the longest (most specific) prefix
wins.

For example, `192.168.0.0/24` uses the identifier `192168000000` and publishes
retained values below `pi_alert/subnet_192168000000/`. The nine value names are
`all`, `online`, `new`, `down`, `offline`, `archive`, `icmp_all`,
`icmp_online`, and `icmp_offline`. The first six have the same meaning as the
general Device counters. The ICMP counters include only non-archived targets.
Home Assistant discovery sensors are published for every value. If two local
CIDRs have the same network address, their identifiers receive a `_p<prefix>`
suffix to avoid collisions.

All Pi.Alert MQTT values and discovery configurations are retained. Pi.Alert
records their topic names in `db/mqtt_published_topics.json`. Turning off a
subordinate switch removes only that group's retained topics. Turning off
`REPORT_TO_MQTT` removes every recorded Pi.Alert state and discovery topic on
the next main run. Failed removals remain recorded and are retried. Disabling
MQTT for an individual Device or ICMP target likewise removes its four state
topics (`online`, `ip`, `location`, and `scansource`) and four discovery
topics. A fresh installation with MQTT disabled does not contact the default
broker merely to remove speculative legacy topics.

### Mail Reporting

| Option               | Description |
|----------------------|---------------------------------------------------------------------------------------------------|
| REPORT_MAIL          | Enables/disables the notifications about changes in the network via e-mail.                       |
| REPORT_MAIL_WEBMON   | Enables/disables the notification of changes in the monitored web services by e-mail.             |
| REPORT_FROM          | Name or identifier of the sender.                                                                 |
| REPORT_TO            | E-mail address to which the notification should be sent.                                          |
| REPORT_DEVICE_URL | Prefix for device links in HTML email reports. Pi.Alert appends the MAC address to `deviceDetails.php?mac=`. |
| REPORT_DASHBOARD_URL | Full Pi.Alert address for HTML and plain-text emails, Pushsafer and clickable ntfy notifications. Use an address the recipient can open. The example value `http://localhost/pialert/` points to the recipient's own device. |

### Pushsafer

[Set up Pushsafer and choose recipients](NOTIFICATION_PUSHSAFER.md)

| Option | Description |
| --- | --- |
| REPORT_PUSHSAFER | Enable Pushsafer for devices and ICMP. |
| REPORT_PUSHSAFER_WEBMON | Enable Pushsafer for web services. |
| PUSHSAFER_TOKEN | Private key from the Pushsafer dashboard or an alias key. |
| PUSHSAFER_DEVICE | Quoted device ID such as `'52'`, group ID such as `'gs23'`, or `'a'` for all registered devices (default). Each target device uses one API call. |
| PUSHSAFER_PRIO | [Priority](NOTIFICATION_PUSHSAFER.md#priority-and-sound) as an integer from `-2` to `2`. Default `0`. Priority `2` does not schedule retries in Pi.Alert. |
| PUSHSAFER_SOUND | Integer sound ID from `1` to `62` or `0` for silent delivery. Default `22`. |

### Pushover

[Set up Pushover and configure emergency notifications](NOTIFICATION_PUSHOVER.md)

| Option | Description |
| --- | --- |
| REPORT_PUSHOVER | Enable Pushover for devices and ICMP. |
| REPORT_PUSHOVER_WEBMON | Enable Pushover for web services. |
| PUSHOVER_TOKEN | API token of the sending application registered with Pushover. |
| PUSHOVER_USER | Recipient's user key or delivery group key. A comma-separated string of user keys is also supported. |
| PUSHOVER_PRIO | [Priority](NOTIFICATION_PUSHOVER.md#priority-and-sound) as an integer from `-2` to `2`. Default `0`. Priority `2` enables [emergency reminders](NOTIFICATION_PUSHOVER.md#emergency-notifications), including for tests. |
| PUSHOVER_RETRY | Interval in seconds between emergency reminders. Integer from `30` to `10800`, default `60`. |
| PUSHOVER_EXPIRE | Emergency reminder period in seconds. Integer from `30` to `10800`, at least `PUSHOVER_RETRY`, default `3600`. Pushover caps retries at 50. |
| PUSHOVER_SOUND | Quoted sound name such as `'siren'` (Pi.Alert default), `'vibrate'` or `'none'`. |

### ntfy

[Set up ntfy on a local server or ntfy.sh](NOTIFICATION_NTFY.md)

| Option | Description |
| --- | --- |
| REPORT_NTFY | Enable ntfy for devices and ICMP. |
| REPORT_NTFY_WEBMON | Enable ntfy for web services. |
| NTFY_HOST | Server base URL with scheme, e.g. `'https://notify.example.org'`. Omit the topic and trailing slash. |
| NTFY_TOPIC | Topic name without a leading slash. Replace the sample value before enabling either switch. [Check who can read the topic](NOTIFICATION_NTFY.md#choose-a-server-and-topic). |
| NTFY_USER | Username for password authentication. Leave empty for a token or anonymous publishing. |
| NTFY_PASSWORD | [Service password](#passwords-the-same-text-in-the-web-editor-and-the-shell) or [access token](NOTIFICATION_NTFY.md#choose-one-authentication-method) without a prefix. An empty value disables authentication. |
| NTFY_PRIORITY | [Quoted priority](NOTIFICATION_NTFY.md#priority-and-click-action) from `'1'` to `'5'` or `'min'`, `'low'`, `'default'`, `'high'`, `'max'`. `'urgent'` also means maximum. Default `'default'`. |
| NTFY_CLICKABLE | Set to `True` to open `REPORT_DASHBOARD_URL` when tapped (default). `False` omits the click action. |

### Telegram

[Set up the bot and find a chat ID](NOTIFICATION_TELEGRAM.md)

| Option                 | Description |
|------------------------|---------------------------------------------------------------------------------------------|
| REPORT_TELEGRAM        | Enables/disables notifications about changes in the network via Telegram.                   |
| REPORT_TELEGRAM_WEBMON | Enables/disables notifications about changes in monitored web services via Telegram.        |
| TELEGRAM_BOT_TOKEN     | Secret bot token issued by BotFather. It is sent directly to the Telegram Bot API.           |
| TELEGRAM_CHAT_IDS      | List of destination chat IDs. Negative group IDs and `@channelusername` values are supported.|
| TELEGRAM_BOT_TOKEN_URL | Legacy Shoutrrr URL. Pi.Alert reads it directly when both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_IDS` are empty. |

### Discord

| Option                | Description |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------------|
| REPORT_DISCORD        | Enables/disables notifications about network changes via Discord.                                                              |
| REPORT_DISCORD_WEBMON | Enables/disables notifications about monitored web service changes via Discord.                                                |
| DISCORD_BOT_TOKEN_URL | The Discord webhook URL used to send the notification.                                                                         |

## Network and monitoring

### DynDNS and IP

| Option               | Description |
|-------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| QUERY_MYIP_SERVER | Server URL that determines and returns the current public IP.                                                                                                                                                 |
| QUERY_MYIP_SERVER_FALLBACK | Fallback server URL used when the primary public IP lookup fails.                                                                                                                                     |
| DDNS_ACTIVE       | Enables/Disables the configured DDNS service in Pi.Alert. DDNS, also known as DynDNS, allows a domain name to be updated with a regularly changing IP address. This service is provided by various providers. |
| DDNS_DOMAIN       | Domain name or host name that should be updated by the configured DDNS provider.                                                                                                                             |
| DDNS_USER         | User name used to authenticate with the DDNS provider.                                                                                                                                                        |
| DDNS_PASSWORD     | Password used to authenticate with the DDNS provider.                                                                                                                                                         |
| DDNS_UPDATE_URL   | Provider-specific update URL used to send the current public IP to the DDNS service.                                                                                                                         |

### Automatic Speedtest

| Option               | Description |
|-----------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| SPEEDTEST_TASK_ACTIVE | Enable scheduled speed tests. Install the [Ookla client](TOOLS.md#measure-internet-speed) first. Offline mode pauses automatic tests. |

### Arp-scan Options & Samples

| Option                | Description |
|-----------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| ARPSCAN_ACTIVE | Enables local ARP scanning. Other imports and monitoring can still run when this is `False`. See [Scanning](SCANNING.md). |
| MAC_IGNORE_LIST       | [&apos;MAC-Address 1&apos;, &apos;MAC-Address 2&apos;]<br> This MAC address(es) (save with small letters) will be filtered out from the scan results. It is also possible to specify only the beginning of a MAC address. All addresses with the same prefix will also be filtered out                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| IP_IGNORE_LIST        | [&apos;IP-Address 1&apos;, &apos;IP-Address 2&apos;]<br>   This IP address(es) will be filtered out from the scan results. It is also possible to specify only the beginning of a IP address. All addresses with the same prefix will also be filtered out. A syntax such as “172.17.0.0/24” does not lead to success. In this case, use an entry such as “172.17.”                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| HOSTNAME_IGNORE_LIST | Case-insensitive host names or patterns. `*` is a wildcard. For example, `['lab-printer', 'guest-*']`. |
| SCAN_SUBNETS          | `--localnet` scans the automatically detected local network. `--localnet --interface=<name>` selects a specific interface. To scan several networks, use a list. Each entry starts with an IPv4 network in CIDR notation and then uses `--interface=<name>`, `--vlan=<id>`, or both. For an existing Linux VLAN interface use, for example, `'192.168.123.0/24 --interface=eth0.123'`; the kernel handles the VLAN tag. To make `arp-scan` add an 802.1Q tag on a parent interface, use `'192.168.123.0/24 --interface=eth0 --vlan=123'`. Do not combine a VLAN subinterface such as `eth0.123` with `--vlan=123`, because that can produce double tagging. The shorter form `'192.168.123.0/24 --vlan=123'` is supported, but then `arp-scan` automatically selects an interface and may choose the wrong one on multi-interface systems. VLAN IDs from 0 through 4095 are accepted, matching `arp-scan`. Options are passed before the target network in the generated command. Interface names are not restricted to `eth*`; classic, predictable, WLAN, bridge, bond, VLAN, virtual, alias, and custom valid Linux names are supported. Interface existence and VLAN availability are checked by the scan at runtime, not while parsing the configuration. A saved configuration must contain exactly one active assignment. If the WebEditor submission contains several, it keeps the last semantically valid assignment from the newly edited text and removes the others; the backup is never used to choose this value. Direct backend loading remains strict and rejects duplicate keys. |

Subnet lists can span multiple lines. Comments and a trailing comma are supported.
The GUI reads the import switches independently of the list layout.

```python
SCAN_SUBNETS = [
    '192.168.10.0/24 --interface=eth0',
    '192.168.20.0/24 --interface=eth0 --vlan=20',
]
```

### ICMP Monitoring Options

| Option               | Description |
|------------------|-----------------------------------------------------------------------------|
| ICMP_ONLINE_TEST | Number of attempts to determine if a device is online (Default 1).          |
| ICMP_GET_AVG_RTT | Ping count used to calculate the average round-trip time (default 2). |

## Imports and satellites

[Pi-hole](#pi-hole-configuration) · [FRITZ!Box](#fritzbox-configuration) · [MikroTik](#mikrotik-configuration) · [UniFi](#unifi-configuration) · [OpenWrt](#openwrt-configuration) · [AsusWRT](#asus-configuration) · [pfSense](#pfsense-configuration) · [OPNsense](#opnsense-configuration) · [AdGuard Home](#adguard-configuration) · [Satellites](#satellite-configuration)

### Pi-hole Configuration

[Set up a client or lease import](IMPORTS.md#pi-hole-dns) · [Diagnose URL and JSON errors](TROUBLESHOOTING.md#pi-hole-6-url-or-json-errors-during-a-scan)

| Option                   | Description |
|--------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| PIHOLE_ACTIVE | Enables the Pi-hole client import. See [versions and access](IMPORTS.md#pi-hole-dns). |
| PIHOLE_VERSION | Use `5` for local FTL and lease files or `6` for HTTP API access. |
| PIHOLE_DB | Path to the local Pi-hole 5 FTL database. The scan user needs read access. |
| PIHOLE6_URL              | Pi-hole 6 HTTP(S) base URL, for example `https://192.168.10.4` or `http://pi.hole:8080`. Do not append `/admin` or `/api`; Pi.Alert adds the API endpoint itself. A trailing slash is optional. |
| PIHOLE6_PASSWORD         | Enter the password for the Pi-hole web interface here.                                                                                                                      |
| PIHOLE6_API_MAXCLIENTS   | Specifies the maximum number of clients that are returned as a response from the API                                                                                        |
| DHCP_ACTIVE | Enable Pi-hole lease import independently of client import. See [Pi-hole DHCP](IMPORTS.md#pi-hole-dhcp). |
| DHCP_LEASES | Readable Pi-hole 5 lease file, normally `/etc/pihole/dhcp.leases`. |
| DHCP_INCL_SELF_TO_LEASES | Include Pi-hole 6’s own interface addresses in the imported lease data. |

For example, use `PIHOLE6_URL = 'https://192.168.10.4'` even when the browser opens
`https://192.168.10.4/admin/`. Pi.Alert authenticates at
`https://192.168.10.4/api/auth`. If a reverse proxy exposes Pi-hole under a path,
keep that base path, for example `https://example.net/pihole`.

An accidental trailing `/admin` or `/admin/` is removed in memory with a scan-log
notice; the configuration file is not rewritten. Correct the saved URL to avoid
the notice on subsequent scans. HTTP errors, timeouts and invalid JSON responses
are logged and the affected Pi-hole request is skipped so other scan sources can
continue. The configuration validator does not test API connectivity or credentials.

### Fritzbox Configuration

[Set up the FRITZ!Box import](IMPORTS.md#fritzbox)

| Option          | Description |
|-----------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FRITZBOX_ACTIVE | If a Fritzbox is used in the network, it can be used as a data source. This can be activated or deactivated at this point.                                  |
| FRITZBOX_IP     | IP address or host name of the Fritzbox.                                                                                                                  |
| FRITZBOX_USER   | User name for Fritzbox authentication. Password-only logins are not supported.                                                                            |
| FRITZBOX_PASS   | Password for the configured Fritzbox user.                                                                                                                 |

### Mikrotik Configuration

[Set up the MikroTik import](IMPORTS.md#mikrotik)

| Option          | Description |
|-----------------|------------------------------------------------------------------------------------------------------------------------------|
| MIKROTIK_ACTIVE | If a Mikrotik router is used in the network, it can be used as a data source. This can be enabled or disabled at this point. |
| MIKROTIK_IP     | IP address or host name of the Mikrotik router.                                                                              |
| MIKROTIK_USER   | User name used to authenticate with the Mikrotik router.                                                                     |
| MIKROTIK_PASS   | Password used to authenticate with the Mikrotik router.                                                                      |

### UniFi Configuration

[Set up the UniFi import](IMPORTS.md#unifi)

| Option       | Description |
|--------------|---------------------------------------------------------------------------------------------------------------------------|
| UNIFI_ACTIVE | If a UniFi system is used in the network, it can be used as a data source. This can be enabled or disabled at this point. |
| UNIFI_IP     | IP address or host name of the UniFi controller or UniFi OS device.                                                       |
| UNIFI_API    | Possible UNIFI APIs are v4, v5, unifiOS, UDMP-unifiOS, default                                                            |
| UNIFI_USER   | User name used to authenticate with the UniFi controller.                                                                 |
| UNIFI_PASS   | Password used to authenticate with the UniFi controller.                                                                  |

### OpenWRT Configuration

[Set up the OpenWrt import](IMPORTS.md#openwrt)

| Option         | Description |
|----------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| OPENWRT_ACTIVE | Enables the OpenWrt data source. The `luci-mod-rpc` package must be installed on the router. |
| OPENWRT_IP     | IP address or host name without a URL scheme or embedded port. IPv4, IPv6 and host names are supported. |
| OPENWRT_USER   | User name used to authenticate with the OpenWrt router. |
| OPENWRT_PASS   | Password used to authenticate with the OpenWrt router. |
| OPENWRT_SSL    | `True` first uses HTTPS and accepts self-signed certificates without verification. TLS, connection and timeout failures trigger one HTTP retry on port 80. `False` uses HTTP directly. New installations default to `True`; migrated installations retain the previous behavior with `False`. |
| OPENWRT_PORT   | Port for the explicitly selected primary transport (`1..65535`). New installations default to `443`; migrated installations default to `80`. The automatic HTTP fallback always uses port 80. |

### Asus Configuration

[Set up the AsusWRT import](IMPORTS.md#asuswrt)

| Option         | Description |
|----------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| ASUSWRT_ACTIVE | If a Asus router is used in the network, it can be used as a data source. This can be activated or deactivated at this point. The Python package “asusrouter” is used for communication with the router, which supports a large number of devices. You can check whether your router is supported at “https://pypi.org/project/asusrouter/”. |
| ASUSWRT_IP     | IP address or host name of the AsusWRT router.                                                                                                                                                    |
| ASUSWRT_USER   | User name used to authenticate with the AsusWRT router.                                                                                                                                           |
| ASUSWRT_PASS   | Password used to authenticate with the AsusWRT router.                                                                                                                                            |
| ASUSWRT_SSL    | Set to True for https or False for http when connecting to the router.                                                                                                                            |

### pfsense Configuration

[Set up the pfSense import](IMPORTS.md#pfsense)

| Option              | Description |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| PFSENSE_ACTIVE      | Enables the import of pfSense. To do this, the REST API must be installed in pfSense. You can find more details here: [pfSense REST API](https://pfrest.org/). The API is used to import the DHCP leases and the ARP table from pfSense. |
| PFSENSE_IP          | IP address or domain name of the pfSense firewall.                                                                                                                                                                                      |
| PFSENSE_PORT        | The port through which the web interface can be accessed. This is usually 443 for https (PFSENSE_SSL = True) and 80 for http (PFSENSE_SSL = False).                                                                                      |
| PFSENSE_APIKEY      | The API key that was created after installing the API in pfSense under ‘System’ -> ‘REST API’ -> 'Keys'                                                                                                                                  |
| PFSENSE_SSL         | Set to True for https or False for http.                                                                                                                                                                                                 |
| PFSENSE_EXCLUDE_INT | Interfaces that should be ignored during import                                                                                                                                                                                          |

### OPNsense Configuration

| Option               | Description |
|----------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| OPNSENSE_ACTIVE | Enable the OPNsense import. See [required privileges and DHCP backends](IMPORTS.md#opnsense). |
| OPNSENSE_IP          | IP address or domain name of the OPNsense firewall.                                                                                                                                       |
| OPNSENSE_PORT        | The port used by the OPNsense web interface and API. This is usually 443 for https and 80 for http.                                                                                       |
| OPNSENSE_APIKEY      | API key created for the OPNsense API user.                                                                                                                                                  |
| OPNSENSE_APISECRET   | API secret that belongs to the configured API key.                                                                                                                                          |
| OPNSENSE_SSL         | Set to True for https or False for http.                                                                                                                                                    |
| OPNSENSE_EXCLUDE_INT | Interfaces that should be ignored during import.                                                                                                                                            |

### AdGuard Configuration

| Option                   | Description |
|--------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| ADGUARD_ACTIVE           | Enables or disables the AdGuard import.                                                                                                                                                    |
| ADGUARD_IP               | IP address or host name of the AdGuard Home instance.                                                                                                                                     |
| ADGUARD_PORT             | Port used by the AdGuard web interface and API.                                                                                                                                           |
| ADGUARD_USER             | User name used to authenticate with the AdGuard web interface.                                                                                                                            |
| ADGUARD_PASSWORD         | Password for the AdGuard web interface. With `CONFIG_PASSWORDS_RAW = True`, paste it directly after `=` without quotes or escaping. |
| ADGUARD_SSL | `True` tries HTTPS first. `False` tries HTTP first. Login can fall back to the other protocol on the same port. See [AdGuard Home](IMPORTS.md#adguard-home). |
| ADGUARD_QUERY_MINUTES    | Query time window, in minutes, that is used to mark AdGuard lease entries as active.                                                                                                      |
| ADGUARD_ACTIVITY_MINUTES | Retention time, in minutes, for entries in the AdGuard activity table before they are removed as inactive.                                                                                |
| ADGUARD_QUERY_LIMIT      | Maximum number of query log entries requested from AdGuard per run.                                                                                                                        |

### Satellite Configuration

[Register a satellite](SATELLITES.md) · [Connect a proxy](PROXY_MODE.md#connect-both-ends)

| Option               | Description |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| SATELLITE_PROXY_MODE | Activates/deactivates the support of an external API to which the satellites send their data. If this function is deactivated, Pi.Alert only uses scan events that were sent directly to this instance. |
| SATELLITE_PROXY_URL  | URL of the Pi.Alert Satellite Proxy API that receives scan data from satellite instances.   |
| SATELLITE_HTTP_BASIC_AUTH_ACTIVE | Send HTTP Basic credentials when downloading satellite scans from `SATELLITE_PROXY_URL`. Defaults to `False`. |
| SATELLITE_HTTP_BASIC_AUTH_USER | HTTP Basic user name for the proxy web server, entered as a quoted string. Required when authentication is active; a colon is not allowed. |
| SATELLITE_HTTP_BASIC_AUTH_PASSWORD | HTTP Basic password for the proxy web server. With `CONFIG_PASSWORDS_RAW = True`, paste it directly after `=` without quotes or escaping. |

The Basic Auth credentials are sent as UTF-8, matching the Satellite. They are
separate from each satellite's token and encryption password. See
[the proxy authentication example](PROXY_MODE.md#http-basic-authentication).

## Retention and web services

### Maintenance Tasks

| Option                     | Description |
|----------------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| DAYS_TO_KEEP_ONLINEHISTORY | Number of days for which the online history (activity graph) is to be stored in the database. One day generates 288 such records. |
| DAYS_TO_KEEP_EVENTS        | Number of days for which the events of the individual devices are to be stored.                                                   |

### Web service target handling

Use [`SCAN_WEBSERVICES`](#other-modules) to enable checks. Enter each URL in **Web Services → New service**. See [accepted URLs](WEBSERVICES.md#web-service-target-handling), [DNS and redirects](WEBSERVICES.md#dns-and-redirects), [certificate data](WEBSERVICES.md#first-check-and-certificate-data) and [failure diagnostics](WEBSERVICES.md#history-and-failure-diagnostics).

[Find a setting](#find-a-setting) · [Documentation](README.md)
