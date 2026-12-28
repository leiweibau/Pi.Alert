# Map devices to network ports

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

Use **Network** to record where a device connects. The map is maintained separately from discovery. To combine several MAC addresses for one physical device, use [Device assignments](DEVICE_MANAGEMENT.md).

## Build a map

1. Open **Network → Manage**. **Manage Devices** creates the infrastructure tabs. A discovered router still needs a map entry. Use its name from the dropdown or type a name for an unmanaged switch.
2. Select the type, enter the port count for a switch or router and set **Network Name**, for example *Office*. Choose **Add Device**. Repeat for other nodes. A WLAN can use the SSID as its name and needs no port count.
3. Choose **Close**, then open the network and the new tab. Expand **Unassigned devices** to find active inventory entries that still lack a node.

![Manage Devices with separate forms to add, edit and delete infrastructure](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/netrel_management_1.png)

| Add a switch | Assign a laptop to port 2 |
| --- | --- |
| ![New eight-port switch on the Office network](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/netrel_management_add_1.jpg) | ![Network fields in device details](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/netrel_management_assign_host.jpg) |

## Connect clients and uplinks

- In the client's **Device details**, select the **Network node**, enter **Target Port Number** and save. Leave the port blank for a WLAN. One MAC entry has one node. For a virtual host, multiple guests can share a physical port. For link aggregation, list the ports separated by commas, such as `3,4`.
- To show an upstream router at the other end of a switch port, edit the switch under **Manage Devices**. In the manual port field enter the target MAC, a comma and the local port. Separate additional pairs with semicolons. For example, `02:00:00:00:00:01,1;02:00:00:00:00:08,8;`. Review existing pairs before saving. A node without a known MAC cannot serve as a MAC target.
- For a port occupied by an endpoint that Pi.Alert cannot scan, use **Manage Non-Scannable Devices**. Enter a name, choose **Connected to**, supply the port and save. The map can show the occupied port without reporting a live scan result.

| Switch uplink | Non-scannable endpoint |
| --- | --- |
| ![Port 1 linked to the gateway](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/netrel_management_update_switch_1.jpg) | ![Conference phone on port 5](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/netrel_UM_management_update.png) |

![Office switch with occupied and free ports](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/netrel_management_tab_10.png)

## Change the map

Select a device under **Edit**. Use **New Network Name** to move it to a different network, then **Save Changes**. Review client assignments before reducing the port count or deleting a node. Deleting a map entry leaves the discovered device in the Devices list. Check the old node, the new node and the unassigned list afterward.

![Unassigned devices section](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/netrel_unassigned.jpg)

[Documentation](README.md)
