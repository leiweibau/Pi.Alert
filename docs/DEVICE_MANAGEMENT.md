# Devices and device assignments

Open **Devices**, choose the scan source and select the name of a device. Each MAC address has its own settings, history and alert state. Check **Last IP**, **First connection**, **Last connection** and the vendor before identifying an unfamiliar entry. For a locally administered address, see [private MAC addresses](RAMDOM_MAC.md).

![Device details with network settings and alerts](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/desktop-1400x900/standard/device-details.png)

## Edit an individual entry

- Fill in **Name**, owner, type, group and location. **Group** is a searchable category. Use **Assigned device** to combine interfaces. Leave the vendor empty for a [vendor lookup](VENDOR_ASSIGNMENT.md).
- Set **Network node** and **Target Port Number** for the [network map](NETWORK_RELATIONSHIP.md). Connection type, link speed and **Static IP** describe the device. They do not configure its network interface.
- Set **Favorite** for quick filtering. Clear **New Device** when you recognize the device. **Archived** keeps the entry for reference. **Show on "Presence"** controls calendar visibility.
- **Scan Cycle** selects whether the device is scanned (1 or 0). **Scan Validation** delays the offline decision. With 2, the first two consecutive misses show **Online***. A third miss confirms absence. Detection clears pending validation.
- **Alert All Events** covers events such as connections, disconnections and address changes. Enable **Alert Down** for devices expected to stay online. **Skip repeated notifications during** limits repeated reports for the configured hours. Check the [delivery channel](NOTIFICATIONS.md) as well.
- Choose **Save**. Clearing **New Device** updates the sidebar count. Disabling **Alert Down** on an absent device removes it from the down count. Use **Sessions**, **Presence** and **Events** for the individual history. Review [Actions and Tools](TOOLS.md) before running tests. Satellite entries hide the Tools tab.

## Group a laptop's Ethernet and Wi-Fi addresses

1. Open **Device assignments** in the device table header. Choose **Create grouped device**, enter a unique name such as *Office laptop*, complete any shared information and save.
2. Open each MAC entry under **Devices**. Set **Assigned device** to *Office laptop* and save each one. An entry belongs to one device at a time.
3. Return to **Device assignments** and check the member list. Enable **Show grouped devices** and return to the list. Switch back to individual entries when investigating a specific interface.

![Office laptop with two assigned MAC entries](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/assignments.png)

Select the grouped name to see its members and open a MAC entry for details. The grouped name, owner, type, group, location and vendor come from the assignment. The group is a favorite if any active member is a favorite.

The status and online count use non-archived members. **Online** means all active members are present, **Partial** means some are present and **Offline** means none are present. If every member is archived, the group is **Archived**. The IP count reflects active members with a valid last IP. A filter can match only one member while the row still summarizes the group.

The activity graph and [bulk editor](BULKEDITOR.md) continue to use individual MAC entries. Grouping does not merge histories or turn off alerts on an unused interface.

To release one MAC address, select **No assignment** in its details and save. Deleting a grouped device removes the assignments while preserving the MAC entries, their settings and history. **Delete Device** on a MAC entry and **Delete Events** have different effects. [Back up](BACKUP_RESTORE.md) before removing records.

[Documentation](README.md) · [Filters and appearance](APPEARANCE.md)
