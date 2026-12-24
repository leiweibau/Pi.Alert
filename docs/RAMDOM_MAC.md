# Private and locally administered MAC addresses

The yellow **Random MAC** symbol under **Details → Events & Alerts config** means the address is locally administered. A phone can keep the same private address on your home Wi-Fi. If it starts using a different address, Pi.Alert can show a new entry even when the name stays the same.

For example, the second digit in `02:00:00:00:00:07` is `2`. Pi.Alert checks that position for `2`, `6`, `A` or `E`. Virtual interfaces and stable private Wi-Fi addresses can both have this pattern.

## Check the address on your phone

Open the details of the connected Wi-Fi network. Compare the full address there with **Main Info → MAC** and the router's client list. Check again after reconnecting to the same network. If the address stays the same, you can leave the privacy setting alone.

## iOS

Open **Settings → Wi-Fi → ⓘ** beside your network. Check **Wi-Fi Address**. On iOS and iPadOS 18 or later, **Private Wi-Fi Address → Fixed** keeps a private address for your home network. **Rotating** changes it periodically. **Off** uses the hardware address. Earlier versions offer a switch. See the [illustrated iPhone and iPad instructions](DEVICE_MANAGEMENT.md#ios) and [Apple's guide](https://support.apple.com/en-us/102509).

## Android

Open **Settings → Network & internet → Internet** and tap the gear beside your Wi-Fi. Look for **Privacy** or **MAC address type**. Android 10 and 11 normally reuse a private address per network. Android 12 and later can change it on some networks. If you need the hardware address on this trusted network, select **Use device MAC** or **Phone MAC**. See the [illustrated Android instructions](DEVICE_MANAGEMENT.md#android) and [Android's explanation of address persistence](https://source.android.com/docs/core/connect/wifi-mac-randomization-behavior).

## Recognize a trusted device

After an address change, [check the next scan](DEVICE_MANAGEMENT.md#after-changing-the-wi-fi-address) before clearing **New Device**. If the same device uses several known interfaces, consider [device assignments](DEVICE_MANAGEMENT.md#group-a-laptops-ethernet-and-wi-fi-addresses). Avoid ignoring a whole MAC prefix to silence alerts for one phone. That could hide unrelated clients.

[Documentation](README.md) · [Vendor assignment](VENDOR_ASSIGNMENT.md) · [GPL 3.0 license](../LICENSE.txt)
