# Maintenance and cleanup

[Documentation](README.md) / [Maintenance and security](README.md#maintenance-and-security)

[Update Check](#update-check) · [Remove invalid entries](#remove-empty-or-invalid-mac-addresses) · [Compare cleanup actions](#choose-a-narrower-action-where-possible) · [Journal and logs](#journal-and-logs)

Make a [verified backup](BACKUP_RESTORE.md) before deleting records. Choose a quiet period and check **Settings → Status**. Most actions under **Settings → Maintenance** affect the entire database, including records hidden by a table filter.

| Before you start | Instructions |
| --- | --- |
| Protect the current state | [Create and verify a backup](BACKUP_RESTORE.md#create-and-check-a-backup) · [Pause scheduled scans](SCANNING.md#timing-and-pauses) |
| Choose what to change | [Remove invalid entries](#remove-empty-or-invalid-mac-addresses) · [Compare cleanup actions](#choose-a-narrower-action-where-possible) · [Check backup retention](BACKUP_RESTORE.md#retention-and-exports) |
| Verify or undo the change | [Review the journal](#journal-and-logs) · [Recover a configuration](BACKUP_RESTORE.md#recover-a-configuration-change) · [Test a restore](BACKUP_RESTORE.md#test-recovery-before-replacing-production-data) |

## Remove empty or invalid MAC addresses

1. Select **Delete devices with empty or invalid MAC addresses**. Review the preview counts for Devices, Events and Sessions. Orphaned records can be listed even if no device remains.
2. Check unexpected values against the scan log and the source. Fix a faulty import before cleanup. A line containing a diagnostic followed by an address is invalid as a whole. Pi.Alert does not extract the last six octets as a repair.
3. Review the selection and confirm only if those entries should be removed. Pi.Alert preserves **Internet** and the special `Internet - <SAT_ID>` records used for satellites.
4. If the selection changed, reopen the preview, compare counts and check for a concurrent scan. After deletion, verify the remaining device list, journal and next import.

## Choose a narrower action where possible

| Goal | Action and scope |
| --- | --- |
| Retire a device | Archive the individual entry to keep its history. Review the inactive-device list before a bulk deletion. A device can return from an enabled source. |
| Clean up a label | Use **Manage dropdown entries** to select the field and old value, then enter the replacement. Check affected devices afterward. |
| Correct a history problem | Review individual sessions and events first. **Delete Events (Reset Presence)** can leave inconsistent presence until devices reconnect. **Reset VOIDED Events** can make previously suppressed events visible. |
| Reclaim space | Review speed tests, Nmap results and activity history separately. Removing all devices or web services is much broader. |
| Manage backup files | Read the [retention warning](BACKUP_RESTORE.md#retention-and-exports) before using **Purge Backups**. |

## Journal and logs

Use **Journal** to correlate administrative actions, login and configuration changes with timestamps. The scan, web service, scheduled task and tool logs under **Settings → Log viewer** describe what individual jobs did. Device events and reports are separate records. Enable extended logging only for the time required to reproduce a fault and [redact diagnostic data](SECURITY.md) before sharing.

## Update Check

Open **Update Check** in the sidebar. Select a row to see its details below the table. Checking for updates leaves the installed versions unchanged.

### View saved release notes

The scheduled check covers only the Pi.Alert server. When it finds a newer release, Pi.Alert saves the release notes in `front/auto_Update.info`. A red **!** beside **Update Check** means that file is present. Opening the page reads the saved information without contacting GitHub.

In this example, **Automatic Update Check · 15:00** tells you when Pi.Alert saved the notes. **Next automatic check · 21:00** comes from [the configured schedule](PIALERT_CONF.md#custom-cronjobs). **Disabled** means automatic checks are off. **Paused** means scans are paused or [offline mode](OFFLINE_MODE.md) is active. If the next check shows **Unknown**, review the schedule and choose a minute the [three-minute job](SCANNING.md#timing-and-pauses) can reach.

![Saved Pi.Alert release notes at 15:00 with Satellites and GeoLite2 marked Not checked yet](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/desktop-1400x900/standard/updatecheck-automatic.png)

### Check all enabled components

Select **Check for Updates** to request current release information from GitHub. **Last checked** shows the time of this request. Reloading the page returns to the locally saved information. A manual check leaves the automatic schedule and saved notes unchanged.

The example now shows **3 updates available**. Pi.Alert counts each component once, even when several satellites need the same update. The **Satellites** row appears when satellite support is enabled. **GeoLite2** appears when web service monitoring is enabled.

![Manual check with updates for Pi.Alert, one of two satellites and GeoLite2, showing the Pi.Alert server command](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/desktop-1400x900/standard/updatecheck-manual.png)

| Status | What to do |
| --- | --- |
| **Update available** | Select the row to review the newer version and the update instructions. |
| **Up to date** | The check found no newer release. |
| **Local version newer** | The installed version is ahead of the published release. Keep the local version. |
| **Not checked yet** | Select **Check for Updates** to compare versions online. |
| **Unknown** | Pi.Alert could not read a valid version. For a satellite, check its last report under **Settings → Satellites**. |
| **No data** | Satellite support is enabled but no satellites are listed. Check [satellite setup](SATELLITES.md). |
| **Not installed** | [Install the GeoLite2 database](#update-geolite2) if you want to display locations. |
| **Failed** | Check that the Pi.Alert server can reach GitHub and try again. Other rows may still have valid results. |

### Update Pi.Alert

1. Select **Pi.Alert**. Review any **Breaking changes** warning. **What’s new?** shows up to three entries. Choose **Show all changes** if there are more. Category labels follow your interface language. The release notes keep their original wording.
2. [Create and verify a backup](BACKUP_RESTORE.md#create-and-check-a-backup). For a standard installation, select **Copy command** under **Update in the terminal** and run it on the **Pi.Alert server**. If you used the [Proxmox VE Helper-Scripts](../README.md#proxmox-lxc), use their update command.
3. Reopen **Update Check** and verify **Installed**. If the update failed, follow the [recovery instructions](TROUBLESHOOTING.md#repair-after-a-failed-update).

After updating, run [Test Notifications](NOTIFICATIONS.md#trace-a-missing-notification) and check each configured destination. If a local SMTP server uses a private or self-signed certificate, review [SMTP certificate trust](NOTIFICATION_MAIL.md#private-mail-servers-and-upgrades). For MQTT, check [ICMP identifiers and existing automations](NOTIFICATIONS.md#mqtt-and-home-assistant) after the first scan.

### Update satellites

After a manual check, select **Satellites**. **Versions · 2** means the satellites reported two distinct versions. **Update available · 1/2** means one of the two satellites needs an update. In the example, **Branch office** is current and only **Warehouse** appears above the command.

![Branch office is up to date and Warehouse is listed above the Pi.Alert-Satellite update command](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/desktop-1400x900/standard/updatecheck-satellites.png)

Review the satellite release notes and select **Copy command** under **Update in the terminal**. Run the command on **each satellite named above it**. Wait for [the next satellite report](SATELLITES.md#standard-configuration) to reach Pi.Alert, then select **Check for Updates** again. Pi.Alert skips satellites with an unknown version when it lists the hosts to update.

### Update GeoLite2

Select **GeoLite2** to update the country database used by [Web Services](WEBSERVICES.md#interpret-results). The installed date comes from the local file’s modification time. When an update is available, review the download size and select **Update GeoLite2 Database**. Pi.Alert downloads the file and refreshes the results.

For the first installation, open any service under **Web Services**, select **Stats**, then choose **Install GeoLite2 Database** under **Location**.

[Documentation](README.md) · [Troubleshooting](TROUBLESHOOTING.md)
