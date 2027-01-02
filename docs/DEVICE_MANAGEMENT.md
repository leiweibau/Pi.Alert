# Devices and device assignments

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

Pi.Alert keeps a separate record for each MAC address. A laptop can have one entry for Ethernet and another for Wi-Fi. A phone can also appear again if its Wi-Fi address changes.

[Edit a device](#edit-an-individual-entry) · [Main Info](#main-info) · [Session info](#session-info) · [Network](#network) · [Events and alerts](#events-and-alerts) · [iPhone and iPad](#ios) · [Android](#android) · [Group interfaces](#group-a-laptops-ethernet-and-wi-fi-addresses) · [Bulk edits](BULKEDITOR.md) · [Actions and tools](TOOLS.md)

## Edit an individual entry

1. Open **Devices**, choose the scan source and find the device by name, MAC address or last IP. Check **Archived** separately for older entries.
2. Select the device name or status badge and open **Details**. For a grouped row, select the group name first, then the member you want to edit.
3. Check **MAC** against the address the device uses on this network. For a phone, follow the [Wi-Fi instructions below](#random-macs) before clearing **New Device**.
4. Edit the fields and choose **Save**, then **Close**. While changes are pending, **Reset Changes** reloads the stored values. The [first start guide](guide/005.md) shows a complete example.

![Device details with network settings and alerts](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/desktop-1400x900/standard/device-details.png)

## Main Info

| Field | What to enter or check |
| --- | --- |
| **MAC** | The address of this interface. The field is read-only. Use the clipboard button to copy the whole address. |
| **Name** | Give the entry a recognizable name such as *Morgan's laptop – Wi-Fi*. |
| **Owner** | Choose an existing owner from the suggestions or enter a new name. Pi.Alert builds the list from saved entries. |
| **Type** | Choose a suggestion such as *Laptop* or type your own category. This also determines whether the [WoL button](APPEARANCE.md) appears in the device list when its column is enabled. |
| **Vendor** | Enter the manufacturer if known. Pi.Alert keeps your entry and retries [vendor lookup](VENDOR_ASSIGNMENT.md) for empty fields and unknown vendor placeholders. A private MAC may have no useful match. |
| **Model** and **Serial** | Record the product model and, if useful, its serial number to distinguish otherwise identical devices. |
| **Group** | Choose or enter a searchable category such as *Clients* or *Always on*. Devices in the same category still have separate rows. |
| **Location** | Choose a saved location or enter the room or site, for example *Office*. |
| **Assigned device** | Choose an existing [grouped device](#group-a-laptops-ethernet-and-wi-fi-addresses) to show several interfaces together. |
| **Comments** | Add notes, for example which docking station supplies this Ethernet interface. |

## Session info

The **Network** section starts with four read-only values. **Status** shows whether Pi.Alert considers this interface online, offline or down. A phone can be online and still carry the yellow **New** badge until you review it.

- **First connection** is the first recorded connection for this MAC.
- **Last connection** is the start of its most recent connection. A device that stays online can show the same time across many scans.
- **Last IP** is the last address Pi.Alert recorded. A DHCP server may later give it to another client.

Use **Period** to change the history window. Open **Sessions** for connection intervals, **Presence** for the calendar or **Events** for individual changes. See the [history walkthrough](guide/006.md) and [Actions and Tools](TOOLS.md). Satellite entries hide the **Tools** tab.

## Network

| Field | What it does |
| --- | --- |
| **Network node** | Select the upstream switch, router or WLAN you created under [Network → Manage](NETWORK_RELATIONSHIP.md#build-a-map). |
| **Target Port Number** | Enter the port on that node where the client connects. For a laptop plugged into port 2 of a switch, select that switch and enter `2`. Leave the port blank for a WLAN. |
| **Connection Type** and **Link Speed** | Record the connection medium and rate, for example *Ethernet* and *1 Gbit/s*. These values describe the link and leave the interface configuration unchanged. |
| **Favorite** | Include this entry in **Favorites**. To put favorites first in the full list, sort by the star column. |
| **Static IP** | Mark a device that always uses the same IP. Configure the address on the device or reserve it on your DHCP server separately. |
| **MQTT Device** | Include this entry in [MQTT publishing](NOTIFICATIONS.md#mqtt-and-home-assistant) when the integration is enabled. |

<a id="events--alerts-config"></a>

## Events and alerts

In **Events & Alerts config**, decide which changes matter for this MAC. A phone normally leaves home every day. A router or access point is usually expected to stay online.

| Setting | Effect |
| --- | --- |
| **Scan Cycle** | Choose **Scan Device (1)** for regular monitoring or **Don't Scan Device (0)** to exclude the entry from that cycle. |
| **Scan Validation** | Set the number of consecutive missed scans to tolerate. With `0`, the first miss counts. With `2`, the list shows `Online*` for the first two misses and confirms absence on the third. A successful detection resets the count. |
| **Alert All Events** | Request notifications for events such as connections, disconnections and IP changes. |
| **Alert Down** | Report a confirmed absence as **Down**. If you disable this for an absent device and save, its state becomes **Offline** and the down count falls. |
| **Skip repeated notifications during** | Set the repeat interval for this MAC to 1, 8, 24 or 168 hours. Choose **0 h** to allow repeats. The device history remains available. |
| **New Device** | Clear this after identifying the entry. Saving updates the yellow sidebar count. Assigning the MAC to a grouped device also clears this flag and disables the switch while assigned. |
| **Archived** | Keep the record and history in **Archived** while removing it from the active list. |
| **Show on "Presence"** | Include the entry on the Presence calendar. Turn it off to reduce clutter there. |
| **Random MAC** | The yellow shuffle symbol flags a locally administered address. The information icon opens the [private address guide](RAMDOM_MAC.md). |

While **New Device** is checked, Pi.Alert reapplies the [new device presets](PIALERT_CONF.md#general-settings) for **Alert All Events** and **Alert Down** after each device reporting cycle. The first discovery can trigger a report before the presets take effect. To keep your own alert settings, clear **New Device**, choose the alerts and save.

The repeat interval starts when at least one channel accepts the report or Pi.Alert saves it locally. A **Down** alert has its own interval. For example, an IP change at 09:00 still allows the first outage alert at 09:10. Further **Down** alerts are then suppressed for the selected interval. Other alerts, including a reconnection, use the time of the latest successful report for that MAC, including a **Down** report.

For example, set **Scan Validation** to `2` on a printer that occasionally misses a scan. Enable **Alert Down** to hear about a confirmed outage. To also hear when the printer reconnects, enable **Alert All Events**. With both switches on, one outage produces a single **Down** entry. Choose **0 h** for the repeat interval if you need to hear about every change. Check the [delivery channel](NOTIFICATIONS.md#choose-a-channel) and save.

The optional `REPORT_NEW_CONTINUOUS` reminder collects entries still marked **New Device** on its own schedule. It includes archived entries with this flag and runs independently of the two device alert switches and the repeat interval. Clear **New Device** to stop reminders for that entry.

## Random MACs

A phone can use a private address for each Wi-Fi network. If the address stays the same on your home Wi-Fi, Pi.Alert can recognize the phone on every visit. If it changes, Pi.Alert can show a new entry while the previous one appears offline.

In a unicast MAC such as `02:00:00:00:00:04`, a second hexadecimal digit of `2`, `6`, `A` or `E` indicates a locally administered address. Pi.Alert marks these addresses with the shuffle symbol. Virtual interfaces and fixed private addresses can show the same symbol. Compare the full address across connections to check whether it actually changes.

For a trusted home network, start with a stable private address. Change only the setting for that network. You can keep private addresses enabled on public Wi-Fi.

### iOS

1. On the iPhone or iPad, open **Settings → Wi-Fi** and tap the **ⓘ** next to your connected network.
2. Compare **Wi-Fi Address** with **MAC** in Pi.Alert. The address in the network details can differ from the hardware address shown under **General → About**.
3. On iOS or iPadOS 18 and later, open **Private Wi-Fi Address**. Choose **Fixed** to keep a private address for this network. **Rotating** changes the address periodically. **Off** uses the hardware address if your network requires it.
4. On versions 14–17, the control is a switch. Leave it on if the address stays stable. To use the hardware address on this network, turn it off and confirm reconnection if prompted.

See [Apple's guide to private Wi-Fi addresses](https://support.apple.com/en-us/102509).

<details>
<summary>Earlier iOS versions with the Private Address switch</summary>

![iOS 14 network information button, Private Address switch and Wi-Fi Address field](https://9to5mac.com/wp-content/uploads/sites/6/2020/08/how-to-use-private-wifi-mac-address-iphone-ipad.png?resize=2048,1009)

The [9to5Mac example](https://9to5mac.com/2020/10/19/how-to-use-private-wifi-mac-address-iphone-ipad/) shows how the address changes when the switch is turned on.

</details>

### Android

Android 10 and 11 normally reuse a private address per network. Android 12 and later can change it on some networks.

1. Open **Settings → Network & internet → Internet** and tap the gear next to your connected Wi-Fi. On many Samsung devices, use **Settings → Connections → Wi-Fi**.
2. Find **Randomized MAC address** or **MAC address** in the network details. Compare it with **MAC** in Pi.Alert.
3. Open **Privacy** or **MAC address type**. You may need to expand the advanced settings. Keep **Randomized MAC** if the phone reuses the same address for this network.
4. If the address keeps changing and you need a stable identity on this trusted network, choose **Use device MAC** or **Phone MAC**. This exposes the hardware address to that network.

![Android Wi-Fi settings showing the gear, MAC address type and the Randomized MAC and Phone MAC choices](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/android_random_mac.jpg)

Menu names vary by manufacturer. See [Google's instructions for finding the address](https://support.google.com/android/answer/9654714?hl=en) and [Android's explanation of address persistence](https://source.android.com/docs/core/connect/wifi-mac-randomization-behavior).

### After changing the Wi-Fi address

1. Check the address now shown on the phone. Update any DHCP reservation or access rule tied to the previous MAC, then reconnect to the same Wi-Fi.
2. Wait for the next scan. Compare the full MAC in the router's client list and **Devices → Details**. A change can produce one more **New Device** entry.
3. Give the verified entry a name, review its alerts, clear **New Device** and save. Leave unfamiliar entries marked as new.
4. If the previous address is retired, check **Alert Down** on the old record before archiving it. If you still use both addresses, you can [group them](#group-a-laptops-ethernet-and-wi-fi-addresses). Each keeps its own history.

## Group a laptop's Ethernet and Wi-Fi addresses

1. Open **Device assignments** in the device table header. Choose **Create grouped device**, enter a unique name such as *Office laptop*, complete any shared information and save.
2. Open each MAC entry under **Devices**. Set **Assigned device** to *Office laptop* and save each one. An entry belongs to one device at a time.
3. Return to **Device assignments** and check the member list. Enable **Show grouped devices** and return to the list. Switch back to individual entries when investigating a specific interface.

![Office laptop with two assigned MAC entries](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/assignments.png)

Select the grouped name to see its members and open a MAC entry for details. The grouped name, owner, type, group, location and vendor come from the assignment. The group is a favorite if any active member is a favorite.

The status and online count use non-archived members. **Online** means all active members are present, **Partial** means some are present and **Offline** means none are present. If every member is archived, the group is **Archived**. The IP count reflects active members with a valid last IP. A filter can match only one member while the row still summarizes the group.

The activity graph and [bulk editor](BULKEDITOR.md) continue to use individual MAC entries. Grouping does not merge histories or turn off alerts on an unused interface.

To release one MAC address, select **No assignment** in its details and save. Deleting a grouped device removes the assignments while preserving the MAC entries, their settings and history. **Delete Device** on a MAC entry and **Delete Events** have different effects. [Back up](BACKUP_RESTORE.md) before removing records.

[Documentation](README.md) · [Filters and appearance](APPEARANCE.md) · [GPL 3.0 license](../LICENSE.txt)
