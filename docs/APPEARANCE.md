# Appearance and saved filters

[Documentation](README.md) / [Getting started and appearance](README.md#getting-started-and-appearance)

Open **Settings → GUI → Appearance**. Use **Save settings** at the top or bottom. These are shared installation settings. Keep a copy of **GUI settings** from [Data backup](BACKUP_RESTORE.md) before extensive changes.

![Table columns and appearance preferences](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/appearance.png)

- Select the language, theme, dark mode and supported colors. Preview the changes, save and reload. Alternative status colors are available under Accessibility.
- Select device and ICMP columns, row count and visible header widgets. Devices, ICMP and Presence have separate widget controls. The history graph counts individual MAC entries even in grouped mode.
- Enable **WoL** under **Devices table** to show the column. Under **Configure buttons → WoL button (device list)**, check the device types that should show a wake button. The initial selection includes Hypervisor, Laptop, Mini PC, NAS, PC, Server and VM Guest. New types appear unchecked. Clearing all checkboxes hides every wake button in the list. The [Tools tab](TOOLS.md) in device details works independently.
- Set **Settings**, **Journal** and **Reports** independently for the sidebar and popup menu. **Network** and **Events** have sidebar switches. Keep an accessible route to Settings. Hiding a link changes navigation only.
- Set the temperature unit. Leave the Pi-hole button URL empty to hide it. This button opens a page in the browser. The [Pi-hole API base URL](IMPORTS.md#pi-hole-dns) is a different setting.
- Choose a [favicon](ICONS.md). A local file avoids browser requests to an external host.

## Save and edit a sidebar filter

1. On **Devices**, search for a term such as `Infrastructure`. Use the filter control in the table header to save a named filter. Choose columns that describe the intended matches.
2. Open **Settings → GUI → Filter Editor (Sidebar)**. **Filter name** is the sidebar label. **Filter** is the search term.
3. Under **Search scope**, click the pencil. Turn on the fields to search. Choose from Name, Owner, Group, Location, Type, Last IP, MAC-Address, Vendor and Connection Type. To find devices in the *Infrastructure* group only, leave **Group** enabled and disable the others.
4. Choose **Apply**, then the floppy-disk button for that filter. **Apply** alone does not save the row. **Index** is an optional integer that influences alphabetical order. An empty index becomes 0. **Filter Group** adds a shared heading.
5. Open the sidebar entry and check the matches. Return to **Devices** to see all entries and the bulk editor.

![Search scope dialog with the nine searchable fields](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/search-scope.png)

[Documentation](README.md) · [Device assignments](DEVICE_MANAGEMENT.md) · [Theme examples](SCREENSHOTS.md)
