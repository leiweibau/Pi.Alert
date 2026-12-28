# Maintenance and cleanup

[Documentation](README.md) / [Maintenance and security](README.md#maintenance-and-security)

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

[Documentation](README.md) · [Troubleshooting](TROUBLESHOOTING.md)
