## Bulk editor

Open **Devices** and click the yellow pencil in the table header. If you opened
a saved filter from the sidebar, return to **Devices** to see the pencil.

![The yellow pencil in the All Devices header opens the bulk editor.](images/bulk-editor-open.png)

### Reading the device cards

Each card represents one MAC entry from the current scan source. Pi.Alert lists
the entries alphabetically by device name, even when the main device list groups
several MAC addresses under one device.

![Six device cards. Gateway and Printer are selected. Phone is new, Backup NAS is archived, and Sensor is hidden from Presence.](images/bulk-editor-cards.png)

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

For example, **Gateway** was online at the last scan. Its name has a gradient
because both alerts are enabled. The two icons show that MQTT and Presence are
enabled. **Printer** was offline and has only **Alert Down** enabled.

### Selecting devices

Click a device name or its checkbox to select or deselect it. Search by name,
toggle online or offline entries, or choose **New Devices** to show only the
yellow cards.

- **Select visible** affects only the cards currently shown.
- **Select all** includes hidden cards.
- **Filtering preserves your selection.** Hidden entries that are still checked
  will also be edited or deleted. Review the full list before proceeding.

### Applying changes

In **Edit fields**, check the box next to each field you want to change.
Enter a value or set the switch on the right. Unchecking the box clears the
input and leaves the stored value unchanged.

![The Alert Down checkbox is checked and its switch is off. All other fields are unchecked.](images/bulk-editor-options.png)

In this example, **Save** turns off **Alert Down** for Gateway and Printer.
**Alert All Events** stays enabled for Gateway and disabled for Printer.
After saving, Gateway's name turns blue and Printer's name returns to the
default text color.

**Save** applies the changes immediately. **DELETE DEVICES** asks for
confirmation before removing the selected entries from the database.

[Back to documentation](../README.md#documentation)
