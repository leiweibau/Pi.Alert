# Troubleshooting

[Documentation](README.md) / [Help and troubleshooting](README.md#help-and-troubleshooting)

Choose the symptom that best matches what you see. For the timing of a problem, compare the [journal and job logs](MAINTENANCE.md#journal-and-logs).

| Symptom | Where to check |
| --- | --- |
| The page fails to load or a table stays empty | [Browser and JSON checks](#browser-error-or-empty-table) · [Web server after an OS update](#after-an-operating-system-update) |
| Login or the second factor fails | [Login page missing](HELP_FAQ.md#why-does-the-login-page-stay-hidden-after-a-password-change) · [New password](FIRST_START_GUIDE.md#if-you-need-a-new-password) · [Rejected codes](OTP.md#if-pialert-rejects-a-code) · [Lost authenticator](OTP.md#recover-access) |
| A scan misses devices | [Check the scan](#no-devices-after-a-scan) · [Import switches appear off](#imports-appear-disabled-despite-true-in-pialertconf) · [Satellite status](SATELLITES.md#standard-configuration) · [Proxy errors](PROXY_MODE.md#diagnose-the-exchange) |
| Pi-hole clients disappeared | [Upgrade from Pi-hole 5](#after-a-pi-hole-5-to-6-upgrade) · [URL, login or JSON error](#pi-hole-6-url-or-json-errors-during-a-scan) |
| Device entries or counts look wrong | [Deleted entry returns](HELP_FAQ.md#why-is-a-device-new-again-after-deletion) · [Phone changes its MAC](DEVICE_MANAGEMENT.md#random-macs) · [Different group counts](HELP_FAQ.md#why-are-group-counts-different-from-the-activity-graph) · [Delayed OPNsense detection](IMPORTS.md#check-delayed-offline-detection) |
| A service shows a warning or an alert is missing | [HTTP status and alerts](WEBSERVICES.md#choose-alerts) · [Notification delivery](NOTIFICATIONS.md#trace-a-missing-notification) · [Email](NOTIFICATION_MAIL.md#verify-delivery) · [Telegram](NOTIFICATION_TELEGRAM.md#verify-delivery) |
| A push notification is silent or missing | [ntfy](NOTIFICATION_NTFY.md#verify-delivery) · [Pushsafer](NOTIFICATION_PUSHSAFER.md#verify-delivery) · [Pushover](NOTIFICATION_PUSHOVER.md#verify-delivery) |
| A job slows down the network or stays queued | [Scan timing](HELP_FAQ.md#why-does-the-network-slow-down-during-a-scan) · [Pending Nmap scan](HELP_FAQ.md#why-is-a-detailed-nmap-scan-still-pending) |
| An update or configuration change failed | [Update recovery](#repair-after-a-failed-update) · [Restore the configuration](BACKUP_RESTORE.md#recover-a-configuration-change) · [Password syntax](HELP_FAQ.md#how-do-i-paste-a-password-with-quotes-and-backslashes) |

## Browser error or empty table

1. Reload the page without cached files and sign in again. Note the affected page, time, browser version and Pi.Alert version.
2. In **Settings → Settings → Advanced**, run **Test main JSON calls**. Identify the failed call and its HTTP status. A login page instead of JSON can indicate an expired session. Check the PHP and web server logs around the same time.
3. Share only the smallest relevant excerpt. Remove API keys, passwords, cookies, tokens, private URLs, MAC and IP addresses, names and identifiers. Keep raw device tables, full configuration downloads and database archives private. See [security reports](SECURITY.md#reporting-security-vulnerabilities).

## Repair after a failed update

Pause scheduled work and retain the failed tree and update log. Before running another installer or replacing either database, make a [separate backup](BACKUP_RESTORE.md). Check disk space, the version in `config/version.conf` and messages about configuration or schema migration. The updater can continue after a configuration migration warning. Compare `config/pialert.conf.back` privately with the active file.

Validate the configuration and run the integrity checks on copies of **both** databases. A successful integrity check alone does not establish schema compatibility. Test recovery on an isolated installation of the matching version, then follow the [migration and permissions checklist](MIGRATION_HOME_TO_OPT.md#manual-reinstallation-or-a-different-host). Include UI preferences, vendor overrides, reports and private TOTP state. Verify login, data, tool history and a scan. If the repair fails, return to the saved application and database pair together.

## After an operating system update

Check the web service and its PHP handler, the scheduled jobs and the Python interpreter they invoke. Identify the first error in the corresponding log. Repair missing distribution packages before rerunning the [updater](../README.md#updating). A `RequestsDependencyWarning` can indicate mixed sources for Requests and its dependencies. Check package ownership and versions in the environment used by cron, for example with `python3 -m pip check` if pip is available. Prefer compatible distribution packages on a distribution-managed interpreter. The installer may use `--break-system-packages` in specific environments. It overrides system package protections and is not a general repair step.

## After a Pi-hole 5 to 6 upgrade

If the scan log still says `Pi-hole 5 Client List Method` or refers to an unavailable `pihole-FTL.db`, check `PIHOLE_VERSION = 6`, the API address and password. See [Pi-hole setup](IMPORTS.md#pi-hole-dns). If the Pi.Alert page itself stopped loading, check lighttpd and the Pi-hole FTL listener ports. A disabled web service and a port conflict require different repairs. Record existing settings before using [the bundled port helper](../install/pihole6_port_conflict.sh). Verify both interfaces as described in the [distribution notes](LINUX-DISTRIBUTIONS.md).

## Imports appear disabled despite `True` in pialert.conf

Older GUI code parsed the Python configuration as an INI file. A valid multiline
`SCAN_SUBNETS` list could make that parser fail and display all imports as disabled.
It did not change their values in the configuration. The GUI now reads individual
literal settings and supports multiline lists, including comments and VLAN options.
Update Pi.Alert to obtain this fix. On an affected older installation, putting the
entire `SCAN_SUBNETS = [...]` assignment on one line is a temporary workaround.

## Pi-hole 6 URL or JSON errors during a scan

Set `PIHOLE6_URL` to the base URL, for example:

```python
PIHOLE6_URL = 'https://192.168.10.4'
```

The browser's `/admin/` page is not the API base URL. Pi.Alert adds `/api/auth`
and the other API paths itself. An accidental final `/admin` or `/admin/` is
removed for the running scan and reported in the scan log. Save the base URL in
the configuration to remove that notice permanently.

If the log reports an HTTP error, timeout or invalid JSON, check the configured
scheme, host, port and any reverse-proxy path. For authentication errors, also
check `PIHOLE6_PASSWORD`. These request failures no longer abort the entire scan.
Passing the configuration validator only confirms configuration rules, not a
working connection to Pi-hole. See the Pi-hole section in the [configuration reference](PIALERT_CONF.md#pi-hole-configuration).

## No devices after a scan

Check the [scan schedule and scan sources](SCANNING.md), then review **Settings → Log viewer → Scan**. Confirm that at least one source is enabled, the configured interface exists and the correct local or satellite list is selected. Clear table filters and check archived entries. For a remote routed network, use a [supported import](IMPORTS.md) or [satellite](SATELLITES.md).

[Back to symptoms](#troubleshooting) · [Documentation](README.md) · [FAQ](HELP_FAQ.md) · [TOTP recovery](OTP.md#recover-access)
