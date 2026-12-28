# Back up and restore Pi.Alert

[Documentation](README.md) / [Maintenance and security](README.md#maintenance-and-security)

Use **Settings → Data backup** for a database snapshot. For a move, a failed update or a complete rollback, keep a separate copy of the installation and the files below. Store it outside the installation directory and restrict access. Backups can contain login hashes, tokens, private addresses and service passwords.

[What to keep](#what-to-keep) · [Create and verify](#create-and-check-a-backup) · [Test recovery](#test-recovery-before-replacing-production-data) · [Undo a configuration change](#recover-a-configuration-change) · [Retention and exports](#retention-and-exports)

## What to keep

| Item | What it preserves | How to obtain it |
| --- | --- | --- |
| `db/pialert.db` and `db/pialert_tools.db` | Devices, assignments, history, satellites, filters and tool results | **DB Backup**, then **Latest DB backup**, or use the SQLite procedure below |
| `config/pialert.conf` | Active configuration including passwords | **Current pialert.conf** or a protected file copy. The download contains unmasked values. |
| `config/pialert-prev.bak` and dated `pialert-*.bak` files | Previous and manually saved configurations | Copy the versions you want to keep. They are separate from the database ZIP. |
| `config/setting_ui_v4.json` | Saved appearance and table preferences | **GUI settings** or a file copy. Without an override the shipped defaults apply. |
| `config/.auth/` | Authenticator enrollment and replay protection | Private, permission-preserving copy while the application is idle. See [TOTP recovery](OTP.md#recover-access). |
| `db/user_vendors.txt` | Local vendor overrides | Copy the file separately. |
| `front/reports/` including `archived/` | Saved web reports | Copy both directories together. |

Keep a record of the installed version, Pi.Alert path, web server configuration and the account that owns the scheduled jobs. On an isolated host, also retain any locally installed tools and vendor data needed for [offline operation](OFFLINE_MODE.md).

## Create and check a backup

1. Check **Settings → Status**. If the backup must include an entire scan, let the scan finish first. For a coordinated snapshot of both databases, keep scans, tools and edits idle throughout the backup.
2. Select **DB Backup** and confirm. Check the new timestamp, then download **Latest DB backup**. A file named `pialertdb_YYYYMMDD_HHMMSS.zip` should appear in `db/`.
3. Choose **Create Config Backup** and download the configuration and GUI settings. Copy the other items listed above. Transfer the backup off the host.
4. In a private, empty directory, inspect your own archive. Replace the sample timestamp. Expect exactly two files at the archive root and two `ok` results.

```bash
archive=pialertdb_20261223_093000.zip
unzip -Z1 "$archive"
unzip "$archive"
sqlite3 -readonly pialert.db 'PRAGMA integrity_check'
sqlite3 -readonly pialert_tools.db 'PRAGMA integrity_check'
```

Both **DB Backup** and the automatic job use the [SQLite backup command](https://sqlite.org/backup.html) for each database. The manual action starts immediately and checks each snapshot with `PRAGMA quick_check` before publishing the archive. Each snapshot includes committed changes, even those still in the write-ahead log (WAL). It excludes uncommitted changes. A nonempty WAL file alone does not prevent a manual backup. The two snapshots are taken in sequence and can represent slightly different times.

If no new ZIP appears, check for a concurrent restore or manual backup, free space and write permissions on `db/` and `db/temp/`. Confirm that the web account can run `sqlite3` and `zip`. The default setup uses a temporary directory on the same filesystem as `db/` and publishes the ZIP with a hard link. A failed manual run leaves older archives in place. Check the timestamp before downloading again.

If the web interface is unavailable, you can create a compatible archive from a new private directory with read access to both databases. Keep writers idle throughout.

```bash
umask 077
sqlite3 -readonly /opt/pialert/db/pialert.db '.backup pialert.db' &&
sqlite3 -readonly /opt/pialert/db/pialert_tools.db '.backup pialert_tools.db' &&
zip "pialertdb_$(date +%Y%m%d_%H%M%S).zip" pialert.db pialert_tools.db
```

Inspect the resulting ZIP as above in another empty directory. Avoid copying individual open database files or discarding `-wal` files. If you paused scanning, resume it after the copies are complete.

![Data backup tasks and downloads](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/settings-backup.png)

## Test recovery before replacing production data

1. Use a separate, access-restricted instance of the same version. Disable its scheduled jobs and isolate it from live scanners, satellites, brokers and notification destinations. Keep an independent backup of the current target. Confirm there is space for the staged databases and rollback copies.
2. Put the verified ZIP in the target's `db/` directory with its original timestamped name. Ensure the web service can read it and write to `db/` and `db/temp/`. The restore list ignores symlinks. Reload **Settings → Data backup**.
3. Select the intended timestamp and choose **DB Restore**. Check the filename before confirming. This replaces **both** databases, including changes made since the snapshot. Pi.Alert checks the archive members, database integrity and whether the databases are busy. It migrates device assignments on a staging copy. A busy database or an invalid archive can prevent restoration.
4. Open **Devices**, a known device's history, a saved filter and a tool result. Check that the records match the backup date. Also check the satellite list if used. If a check fails, keep scans stopped, save the error and restore the known-good pair with its matching application version.
5. Restore the other files only if required. Test login including TOTP, settings and reports. For an older schema use the [migration procedure](MIGRATION_HOME_TO_OPT.md). Re-enable scheduled work only on the intended host. Verify one completed scan and check the journal.

## Recover a configuration change

**Edit Pi.Alert Config → Previous version** reads `config/pialert-prev.bak`. Every save replaces that file with the configuration immediately before the save. **Create Config Backup** also replaces it with the current configuration and creates an additional dated copy. If you need the previous version, preserve it **before** creating another backup.

For an older dated copy, first save the current file elsewhere. Validate a copy of the candidate with the [configuration validator](PIALERT_CONF.md) and check the installation path. With writers stopped, install it as `config/pialert.conf` using the existing file's owner and permissions. Review all service destinations before restarting. A database or configuration restore alone leaves the local TOTP enrollment in place.

## Retention and exports

- `AUTO_DB_BACKUP_KEEP` applies to matching dated database and configuration backups during automatic cleanup. It can remove manual copies too. Copy important files off-host first.
- **Purge Backups** can select other files in `db/` in addition to old archives, including the MQTT topic list `mqtt_published_topics.json`. Avoid it when that directory contains additional files. Review dated archives individually and retain a tested recovery copy elsewhere.
- **Backup Devices/Services to CSV File** exports individual MAC records, assignments, web services and ICMP hosts for reference. CSV cannot restore the database or its history.

[Documentation](README.md) · [Maintenance and cleanup](MAINTENANCE.md) · [Troubleshooting](TROUBLESHOOTING.md)
