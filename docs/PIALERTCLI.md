# pialert-cli

[Documentation](README.md) / [Reference](README.md#reference)

Run `/opt/pialert/back/pialert-cli help` for usage and `/opt/pialert/back/pialert-cli arg_list` for the installed command list. Use an account with the necessary file access. Administrative operations below use the standard root installation.

[Commands](#commands) · [Common tasks](#common-tasks) · [TOTP recovery](#totp-recovery) · [Configuration reference](PIALERT_CONF.md)

## Commands

| command | explanation |
| ------- | ----------- |
| disable_icmp_mon | Sets `ICMPSCAN_ACTIVE` to `False` for ICMP host monitoring. |
| disable_mainscan | Sets `ARPSCAN_ACTIVE` to `False` for local ARP scanning. Other imports and monitoring can still run. |
| disable_scan &lt;MIN&gt; | Pauses new scans for the specified minutes (default 10). Runs `sudo killall arp-scan`, which can also interrupt unrelated ARP scans. Other running work may finish. Check Status and wait before maintenance. |
| disable_service_mon | Sets `SCAN_WEBSERVICES` to `False` for web service monitoring. |
| disable_satellites | Sets `SATELLITES_ACTIVE` to `False` for satellite management and imports. |
| enable_icmp_mon | Sets `ICMPSCAN_ACTIVE` to `True` for ICMP host monitoring. |
| enable_mainscan | Sets `ARPSCAN_ACTIVE` to `True` for local ARP scanning. |
| enable_scan | Removes the pause. Confirm the next scheduled scan in the log. This preserves individual module switches. |
| enable_service_mon | Sets `SCAN_WEBSERVICES` to `True` for web service monitoring. |
| enable_satellites | Sets `SATELLITES_ACTIVE` to `True` for satellite management and imports. |
| reporting_test | Sends a real test through enabled WebGUI, mail, Pushsafer, Pushover, Telegram, ntfy and Discord channels, including web service channels. Verify MQTT separately. |
| reset_otp | As root, remove the enrolled authenticator, revoke sessions and remembered logins, and log the reset. The password and login setting are preserved. |
| set_apikey | Enables the [status API](API-USAGE.md) by generating a key or replacing the current one. Update all clients after rotation. Set `PIALERT_APIKEY = ''` in `pialert.conf` to disable the API. |
| set_autopassword | Generates a password, prints it to the terminal and saves its hash. Check whether login is enabled separately. |
| set_login | Enables web password protection. On a legacy installation without the login keys, set a private password first to avoid the default password. |
| set_password &lt;password&gt; | Stores the hash of the supplied password. Check whether login is enabled separately. |
| set_permissions | Repairs group access and modes for the databases, configuration, backend scripts, speed test directory, temporary files and reports. Requires administrative privileges. See below. |
| set_sudoers | Recreates the frontend and backend sudoers entries. The backend user is the invoking account by default. Review the intended account before use. |
| unset_login | Disables web login. Anyone with access to the page can use it. Enrolled TOTP credentials are preserved. |
| unset_sudoers | Removes the Pi.Alert sudoers files for the web service and backend users. Check which administrative functions depend on them first. |
| update_db | Migrates the database schema including actions and device assignments. Back up both databases and wait for idle scans first. |

## Common tasks

```bash
sudo /opt/pialert/back/pialert-cli disable_scan 30
# Finish maintenance before resuming
sudo /opt/pialert/back/pialert-cli enable_scan
```

For a password change use `sudo /opt/pialert/back/pialert-cli set_autopassword` on a private terminal. Store the displayed password securely. The explicit `set_password` argument can be visible in process lists and shell history. If protection was disabled, use `set_login` after setting the password. Verify access in a separate browser session.

After a file transfer, use `sudo /opt/pialert/back/pialert-cli set_permissions` only if permissions need repair. It sets `config/` to `1775`, mutable top-level configuration files to `0660` and several writable trees including `db/` recursively to `0775`. Check the owners and private authentication directory separately against the [migration guide](MIGRATION_HOME_TO_OPT.md). Verify that the web service can save settings and the next scan completes.

## TOTP recovery

Run `sudo /opt/pialert/back/pialert-cli reset_otp` on the Pi.Alert host.
Changing the password or toggling the login with `unset_login` and
`set_login` keeps the authenticator enrolled.
See the [TOTP guide](OTP.md#recover-access) for recovery and re-enrollment.

[Documentation](README.md)
