# Private and locally administered MAC addresses

Pi.Alert tracks individual MAC addresses. A phone using a different address can appear as a new device even when its host name is unchanged.

A normal unicast address has six hexadecimal octets, for example `02:00:00:00:00:07`. A second hexadecimal digit of `2`, `6`, `A` or `E` marks a locally administered unicast address. Pi.Alert's **Random MAC** indicator describes that pattern. Virtual interfaces and stable private addresses can have it too. The indicator alone cannot tell you whether the address changes.

## Recognize a trusted device

1. Open the Wi-Fi details for the connected network on the device. Compare the address shown for that network with Pi.Alert's entry and the router's lease list.
2. Confirm ownership before clearing **New Device**. Choose a recognizable name. If the same device uses several known interfaces, consider [device assignments](DEVICE_MANAGEMENT.md).
3. If stable identification matters, review the private address policy for that one network. Keep the privacy implications in mind before sharing the hardware address. Avoid ignoring an entire prefix shared by unrelated clients.

Apple offers **Off**, **Fixed** and **Rotating** on recent systems including iOS 18 and later. **Fixed** keeps a private address for the network. See [Apple’s private Wi-Fi address guide](https://support.apple.com/en-us/102509).

Android 10 and 11 normally use persistent per-network randomization. Android 12 and later also support non-persistent behavior in some circumstances. Options depend on the device and network. See [Android MAC randomization behavior](https://source.android.com/docs/core/connect/wifi-mac-randomization-behavior).

[Documentation](README.md) · [Vendor assignment](VENDOR_ASSIGNMENT.md)
