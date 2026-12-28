# Bulk editor

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

Open **Devices** and click the yellow pencil in the table header. If you opened
a saved filter from the sidebar, return to **Devices** to see the pencil.

![Open bulkeditor][open_bulkeditor]

## Reading the device cards

Each card represents one MAC entry from the current scan source. Pi.Alert lists
the entries alphabetically by device name, even when the main device list groups
several MAC addresses under one device.

![Show on Presence Page][show_PresencePage]

| Where to look | What you see | What it means |
| --- | --- | --- |
| Checkbox | Check mark | The entry is selected for editing or deletion. |
| Left edge | Green or gray | The device was online (green) or offline (gray) at the last scan. |
| Card | Pale yellow background | The device is marked as new. |
| Card | Faded appearance | The device is archived. This takes precedence over the yellow highlight if both flags are set. |
| Device name | Blue | Only **Alert All Events** is enabled. |
| Device name | Red | Only **Alert Down** is enabled. |
| Device name | Blue-to-red gradient | Both alert options are enabled. |
| Device name | Default text color | Both alert options are off. |
| Bottom right | Calendar icon | **Show on "Presence"** is enabled. |
| Device name | Dotted underline and no calendar icon | The device is hidden from the **Presence** page. |
| Bottom right | MQTT icon | **MQTT Device** is enabled for this entry. |

For example, a green left edge and a red device name mean the device was
online at the last scan and only **Alert Down** is enabled.

## Selecting devices

Click a device name or its checkbox to select or deselect it. Search by name,
toggle online or offline entries, or choose **New Devices** to show only the
yellow cards.

![Filter Buttons][Filter_Buttons]

- **Select visible** affects only the cards currently shown.
- **Select all** includes hidden cards.
- **Filtering preserves your selection.** Hidden entries that are still checked
  will also be edited or deleted. Review the full list before proceeding.

## Applying changes

In **Edit fields**, check the box next to each field you want to change.
Enter a value or set the switch on the right. Unchecking the box clears the
input and leaves the stored value unchanged.

![Bulkeditor enable field][Enable_field]

To turn off **Alert Down** for the selected devices, check the box on its
left and leave the switch on its right off. Leave **Alert All Events**
unchecked to preserve each device's existing setting.

![Bulkeditor enable field B][Enable_field_b]

**Save** applies the changes immediately. **DELETE DEVICES** asks for
confirmation before removing the selected entries from the database.

For a first edit, filter the list to two known clients, choose **Select visible** and clear the search to check the selection. Enable only **Location**, enter `Office` and save. Reopen each entry to confirm that the owner and alert flags are unchanged.

[Device assignments](DEVICE_MANAGEMENT.md) · [Documentation](README.md)

[open_bulkeditor]:    https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/bulkeditor_open.png           "Open bulkeditor"
[bulkeditor_list]:    https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/bulkeditor_list.png           "Bulkeditor list"
[Enable_field]:       https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/bulkeditor_enable_field.png   "Bulkeditor enable field"
[Enable_field_b]:     https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/bulkeditor_enable_field_b.png "Bulkeditor enable field B"
[show_PresencePage]:  https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/bulkeditor_001.png            "Show on Presence Page"
[Filter_Buttons]:  https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/bulkeditor_002.png               "Filter Buttons"
