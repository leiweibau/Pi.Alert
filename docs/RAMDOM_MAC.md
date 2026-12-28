# Private and locally administered MAC addresses

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

The yellow **Random MAC** symbol under **Details → Events & Alerts config** means the address is locally administered. A phone can keep the same private address on your home Wi-Fi. If it starts using a different address, Pi.Alert can show a new entry even when the name stays the same.

For example, the second digit in `02:00:00:00:00:07` is `2`. Pi.Alert checks that position for `2`, `6`, `A` or `E`. Virtual interfaces and stable private Wi-Fi addresses can both have this pattern.

## Check the address on your phone

Open the details of the connected Wi-Fi network. Compare the full address there with **Main Info → MAC** and the router's client list. Check again after reconnecting to the same network. If the address stays the same, you can leave the privacy setting alone.

## iOS

[Compare the iPhone or iPad address and select a mode](DEVICE_MANAGEMENT.md#ios). For a stable private address on your home Wi-Fi, choose **Fixed** on iOS or iPadOS 18 or later. The guide also covers **Rotating**, **Off** and the switch on earlier versions. See [Apple's guide](https://support.apple.com/en-us/102509).

## Android

[Find the Android Wi-Fi address and check its privacy setting](DEVICE_MANAGEMENT.md#android). The illustrated instructions cover **Randomized MAC**, **Use device MAC** and **Phone MAC**, including Samsung menu names. See [Android's explanation of address persistence](https://source.android.com/docs/core/connect/wifi-mac-randomization-behavior).

## Recognize a trusted device

After an address change, [check the next scan](DEVICE_MANAGEMENT.md#after-changing-the-wi-fi-address) before clearing **New Device**. If the same device uses several known interfaces, consider [device assignments](DEVICE_MANAGEMENT.md#group-a-laptops-ethernet-and-wi-fi-addresses). Avoid ignoring a whole MAC prefix to silence alerts for one phone. That could hide unrelated clients.

[Documentation](README.md) · [Vendor assignment](VENDOR_ASSIGNMENT.md) · [GPL 3.0 license](../LICENSE.txt)
