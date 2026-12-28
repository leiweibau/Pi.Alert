# Remove Pi.Alert

[Documentation](README.md) / [Maintenance and security](README.md#maintenance-and-security)

Removing `/opt/pialert` deletes both databases, device history, configuration, local backups, reports, satellite credentials and the TOTP store in `config/.auth/`. If you are moving a home-directory installation, use the [migration guide](MIGRATION_HOME_TO_OPT.md) first.

## Before removal

1. [Back up the installation and test a restore](BACKUP_RESTORE.md) outside the directory being removed. Save a copy of the relevant crontab and web server configuration.
2. Identify the installation path with `readlink -f /var/www/html/pialert`. For the standard layout the result is `/opt/pialert/front`. Check `sudo crontab -l` and the installation user's `crontab -l` against [the supplied jobs](../install/pialert.opt.cron). Check system cron files or custom timers if you deployed them.
3. Stop incoming satellite uploads and any external automation. Wait for active scans and backups to finish. Pause Pi.Alert and prevent scheduled jobs from restarting during removal.

## Standard installation

Review the [uninstaller](../install/pialert_uninstall.sh) supplied with your installation. It targets `/opt/pialert` and edits the **invoking account's** crontab. For the standard root installation, run it from outside the installation tree.

```bash
cd "$HOME"
sudo bash /opt/pialert/install/pialert_uninstall.sh
```

Confirm the displayed path. The script removes the application directory, web link, Pi.Alert lighttpd configuration and cache, sudoers entries and shell completion. Check the relevant crontabs again. Jobs with custom paths, wrappers or another account may remain.

## Manual or custom installations

- Use `sudo crontab -u ACCOUNT -e` for the verified owner. Remove only the lines that invoke this installation. Preserve other jobs, including those of separate satellites.
- Check the target of the web link and disable only this site's configuration. Review `/etc/lighttpd/conf-{available,enabled}/pialert_front.conf`, `/var/www/html/pialert` and `/var/cache/lighttpd/compress/pialert`. Verify that other sites still work.
- Remove only the matching entries in `/etc/sudoers.d/pialert-frontend` and `pialert-backend` and the Pi.Alert completion file in `/etc/bash_completion.d/` or `/usr/share/bash-completion/completions/`. Check the remaining sudoers configuration with `sudo visudo -c`.
- Remove the verified installation directory last. Keep the off-host recovery copy. Check that no scheduled job recreates files or reports missing paths.

Shared dependencies such as PHP, lighttpd, Python and arp-scan may serve other applications. Pi-hole remains installed. Its [web port change](LINUX-DISTRIBUTIONS.md) is separate. Check for conflicts before restoring earlier ports. Retire credentials and retained MQTT topics no longer in use.

[Documentation](README.md)
