# First steps after installation

1. Open the URL printed by the installer, usually `http://<host>/pialert/`. Use the password printed for this installation if login is enabled. Keep the interface on a trusted network and use HTTPS. For a new random password, run `sudo /opt/pialert/back/pialert-cli set_autopassword` from a private terminal and store the result securely. Enable login with `sudo /opt/pialert/back/pialert-cli set_login` if needed. If the password is lost, use [pialert-cli](PIALERTCLI.md) on the host. A password change alone preserves [TOTP](OTP.md#recover-access).
2. Open **Settings**. Check **Status** and the scan log. Verify the host clock, time zone and [network interfaces](SCANNING.md). On a host without Internet access, configure [offline mode](OFFLINE_MODE.md).
3. Review the enabled imports. Start with one known network. Let a full scan finish before comparing the device list with your router. With the installed schedule, main scans start every five minutes.
4. Open **Devices**, select the correct scan source and clear any saved filter. Open a familiar device, set its name and owner, review the alert switches, clear **New Device** and save. Use the [bulk editor](BULKEDITOR.md) to review other known devices together. If the list is empty, check [scan troubleshooting](TROUBLESHOOTING.md).
5. Check [reports and notification delivery](NOTIFICATIONS.md) and create a [tested backup](BACKUP_RESTORE.md).

![Device list with status filters and device actions](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/devices.png)

## Read the device list

Select a header widget to filter the table. The visible widgets and columns depend on [appearance settings](APPEARANCE.md). **New** and **Favorite** describe flags. A device can be both new and online.

| Status | Meaning |
| --- | --- |
| Online | The device was detected. |
| Online* | The device was missed and scan validation is pending. With validation set to 2, two misses are tolerated and the third changes the status. |
| Offline | The device is absent and has no down alert enabled. |
| Down | The device is absent and **Alert Down** is enabled. |
| Archived | The individual record is kept outside the normal active list. |

In grouped view, open a group to review individual interfaces. [Device assignments](DEVICE_MANAGEMENT.md) explains how to interpret a partly connected device and why the activity graph may show different counts.

[Next • Navigation and reports](guide/001.md) · [Documentation](README.md)
