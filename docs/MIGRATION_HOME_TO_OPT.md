# Pi.Alert Migration / Reinstallation Guide

[Documentation](README.md) / [Maintenance and security](README.md#maintenance-and-security)

Start with an [independent backup and recovery test](BACKUP_RESTORE.md). Record the old version, crontab owner, web root and custom paths. Keep the source host accessible through a shell. Only one installation should scan or send alerts during the change.

## Automated move without reinstallation

The supplied `install/pialert_migrate_home_to_opt.sh` script can move an
existing `$HOME/pialert` installation directly to `/opt/pialert`. It does not
download, update, uninstall, or reinstall Pi.Alert. Run it from the existing
installation after pausing Pi.Alert and confirming that no scan is active:

```
sudo bash "$HOME/pialert/install/pialert_migrate_home_to_opt.sh"
```

The script creates a complete timestamped backup under `/opt`, moves the full
installation directory, updates `PIALERT_PATH`, adjusts existing Pi.Alert path
references in crontabs, sudoers files, and shell completion, and recreates the
`/var/www/html/pialert` WebRoot symlink. For older installations, existing log
symlinks under `front/php/server` are detected and recreated with their new
targets. The script refuses to overwrite an existing `/opt/pialert` directory
or a non-symlink WebRoot entry. Pi.Alert remains paused afterwards and must be
verified and resumed through the WebGUI. The script sets a 1,440-minute pause. Finish verification before it expires or keep the scheduled jobs disabled separately.

For a source directory other than `$HOME/pialert`, use:

```
sudo PIALERT_HOME_OVERRIDE=/path/to/pialert \
  bash /path/to/pialert/install/pialert_migrate_home_to_opt.sh
```

The archive is named `/opt/pialert_home_backup_YYYYMMDD_HHMMSS.tar`. Protect it like the original system, including the hidden authenticator files. Check the new web link, main path and updated jobs. If the application also needs an update, test the move first and perform the [update](../README.md#updating) as a separate step.

## Manual reinstallation or a different host

1. Keep the working installation and its backups until the target is verified. Record custom paths, the web port and the application version. Stop writers on the source, including web changes and satellite uploads. Use the [backup checklist](BACKUP_RESTORE.md#what-to-keep) and copy the results privately.
2. Install a compatible version on a separate target. Prevent automatic scans and outbound messages while restoring. Check the clean installation first and preserve its configuration and database pair. On a single host use a separate recovery environment if the standard path is occupied.
3. Restore the verified pair through [Data backup](BACKUP_RESTORE.md#test-recovery-before-replacing-production-data). If the source predates the current schema, start with the matching release and use the supported updater. Check its output for configuration and database migration errors. The CLI's `update_db` changes the schema, including actions and device assignments. Use it only with a backup and idle databases.
4. Restore the source `config/pialert.conf` to a staging directory. Set `PIALERT_PATH = '/opt/pialert'` and review any literal paths. Validate it with the target version before installation. If migration is needed, use the [configuration migration instructions](PIALERT_CONF.md). Keep the shipped `version.conf` and `setting_ui_v4.default.json`. Transfer `config/setting_ui_v4.json`, `db/user_vendors.txt` and `front/reports/` if present. Review local settings individually, especially old pause markers.
5. Transfer the entire private `config/.auth/` while both sides are idle, preserving restrictive permissions and web service ownership, or [enroll again](OTP.md) on the isolated target. Verify the password and second factor before opening access.
6. Match the installer permissions. The standard `config/` directory has mode `1775` and group `www-data`. Mutable top-level files belong to `www-data`, the shipped version and UI default files to `root:root` with mode `0644`. The private `.auth/` directory requires mode `0700`. Avoid recursive permission changes. [set_permissions](PIALERTCLI.md) helps repair selected groups and modes, but does not restore all owners.

## Acceptance and rollback

Log in, check a known device and its history, an assignment, the GUI preferences and a saved report. Confirm the new interface and the URLs used by satellites and notifications. Ensure only the target's jobs are enabled. Resume Pi.Alert and verify the next scan in the log. If checks fail, pause the target and stop its jobs before restoring the complete matching source version, paths, database pair and associated files. Recheck the web link and cron owner before resuming the old installation.

[Documentation](README.md) · [Troubleshooting](TROUBLESHOOTING.md)
