# Pi.Alert first start guide

[Documentation](README.md) / [Getting started and appearance](README.md#getting-started-and-appearance)

Pi.Alert builds a list of the devices it sees on your network. Each scan checks which devices joined, stayed connected or went offline. In this tour you will check the first scan, find a phone, give it a name and see why a printer triggered an alert.

The examples use the English interface, the standard theme and a small sample network. The numbered outlines point to the controls described below each screenshot. Your counts, columns and available menus will depend on your installation.

## Open Pi.Alert

Open the address printed by the installer in a browser on your trusted network. For example, if you installed Pi.Alert on a computer with the address `192.168.10.25`, the usual URL is `http://192.168.10.25/pialert/`. Use HTTPS when configured.

![Pi.Alert login with the password field, Remember switch and Log in button](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/login.png)

On a new installation, use the random password printed by the installer. If the password has since changed, use the current one. Choose **Log in**. Leave **Remember** off on a shared computer. If someone has set up two-factor authentication, enter the current code from the authenticator app when prompted. If **Devices** is already open, continue below. For a lost password, see [login help](#if-you-need-a-new-password).

## Your first look at Devices

![Devices with the sidebar, six status filters, activity chart, device table, help and popup menu numbered 1 to 6](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/devices.png)

1. **Sidebar.** Select **Devices** to return here. The three badges next to it show one new entry in yellow, one down alert in red and four connected entries in green.
2. **Status filters.** Select **New Devices** to narrow the table, then **All Devices** to return. You can try both without changing any records.
3. **Device presence over time.** Each bar represents a scan. Hover over one to read the counts. A fresh installation needs several scans before a pattern emerges.
4. **Device table.** Each ordinary row represents a network interface. Select a blue name to inspect it. The phone in the first row is both **New** and online. The printer is **Down**. The [status guide](guide/004.md) explains the difference.
5. **Question mark.** Open the [local English manual](OFFLINE_MODE.md#local-documentation) in a new tab. Hover over the icon to see keyboard shortcuts.
6. **Popup menu.** The icon to the right of the server clock opens shortcuts such as **Dashboard** and **Settings**. Its red counter counts reports. The red badge beside **Devices** counts devices with a down alert.

**No devices yet?** The standard schedule starts a main scan every five minutes. Allow a full run to finish, then reload the page. [Check the scan log](guide/002.md#check-the-first-scan) if the list is still empty. A list with devices and no yellow badge is also possible, depending on how the initial scan was set up.

## Read the device list

The router and your phone may each have more than one network connection. Pi.Alert normally lists each connection by its MAC address. The name can be `(unknown)` until Pi.Alert finds one or you supply it. [Learn how to match the right entry](guide/004.md#check-that-the-phone-is-yours).

## Take the tour

For a short first visit, [check the first scan](guide/002.md#check-the-first-scan), [find a familiar device](guide/004.md) and [give it a name](guide/005.md). To explore the whole interface, follow **Next** at the bottom of each page.

| Chapter | What you will learn |
| --- | --- |
| 1 · [Navigation and reports](guide/001.md) | Find the menus, read badges and open a notification. |
| 2 · [Settings and Maintenance](guide/002.md) | Confirm that scanning works and locate the logs, tabs and configuration editor. |
| 3 · [Scans and imports](guide/003.md) | Decide whether local discovery is enough and when to add another source. |
| 4 · [Read the device list](guide/004.md) | Filter the table, interpret status labels and identify a phone. |
| 5 · [Review a new device](guide/005.md) | Name the phone, choose alerts, save and check the result. |
| 6 · [Events, presence and journal](guide/006.md) | Find when the printer went offline and when the phone record was edited. |
| 7 · [Network, web services and ICMP](guide/007.md) | Locate a switch port, read a web response and check whether a host answers a ping. |
| 8 · [Dashboard and appearance](guide/008.md) | Read the overview, choose columns and save a sidebar filter. |
| 9 · [Alerts and backups](guide/009.md) | Verify notification delivery and keep a copy of your work. |

## If you need a new password

On the Pi.Alert host, use `sudo /opt/pialert/back/pialert-cli set_autopassword` in a private terminal to generate and save a new password. Store the displayed value securely. If login is disabled, use `sudo /opt/pialert/back/pialert-cli set_login` after setting the password. Verify access in a separate browser session. Changing the password preserves any enrolled authenticator. See [pialert-cli](PIALERTCLI.md) and [recovering access after losing your authenticator](OTP.md#recover-access).

[Next • Navigation and reports](guide/001.md) · [Documentation](README.md)
