# Frequently asked questions

[Documentation](README.md) / [Help and troubleshooting](README.md#help-and-troubleshooting)

Looking for an error message or a recovery procedure? [Find the problem by symptom](TROUBLESHOOTING.md).

## Why does the login page stay hidden after a password change?

Password and protection are separate settings. Check `PIALERT_WEB_PROTECTION` and try a private browser window to exclude an existing session or remembered login. On the host, use [pialert-cli](PIALERTCLI.md) to set a password and `set_login` to enable login. Use [TOTP recovery](OTP.md#recover-access) if you lost your authenticator. Disabling login alone preserves the enrollment.

## How do I paste a password with quotes and backslashes?

Check [the password format](PIALERT_CONF.md#passwords-the-same-text-in-the-web-editor-and-the-shell) before editing a legacy file. In raw mode you can paste the password immediately after `=` or use one space and an outer pair of single quotes. Two final quotes preserve one literal quote. Tokens and the web password hash use different syntax.

## Why is a device new again after deletion?

Check its scan source. A router, lease file, Pi-hole or a satellite may still supply a known record. A phone may use a [private address](RAMDOM_MAC.md). Confirm the identity and clear **New Device**, archive the entry or narrowly adjust an [ignore list](SCANNING.md#choose-a-network). Check for matching devices before ignoring a prefix.

## Why does the network slow down during a scan?

Compare the timestamps in the scan, speed test and tool logs. Pause one scheduled activity at a time and repeat the observation. Review subnet size, overlapping sources and detailed scans. Move bandwidth-heavy speed tests to a quiet period. See [scan timing](SCANNING.md#timing-and-pauses) and [Tools](TOOLS.md).

## Why are group counts different from the activity graph?

The [device list](DEVICE_MANAGEMENT.md#group-a-laptops-ethernet-and-wi-fi-addresses) can group a laptop's Ethernet and Wi-Fi addresses. The history graph records individual MAC entries. Check the source, archive filter and view mode before comparing numbers.

## Why is a website returning a warning instead of a down alert?

An HTTP error such as 503 still gives a response. Select **All Events** if a status-code change must be reported. Check [web service alerts](WEBSERVICES.md#choose-alerts) and the [web service notification switches](NOTIFICATIONS.md#choose-a-channel).

## Why is a detailed Nmap scan still pending?

The [background queue](TOOLS.md#check-a-device) is processed by the scheduled three-minute job. Check that the job runs and look at the Nmap log. Avoid requeueing while a scan is already pending.

## How do I update or move Pi.Alert?

Make and test an [independent backup](BACKUP_RESTORE.md), then follow the [update instructions](../README.md#updating) or [migration guide](MIGRATION_HOME_TO_OPT.md). Check the updater log before resuming scans.

[Documentation](README.md) · [Troubleshooting](TROUBLESHOOTING.md)
