# Device actions and tools

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

## Add a shortcut

Open a device or ICMP host and select **Actions**. Add up to three links. Supply an absolute HTTP or HTTPS URL such as `https://support.example.org/laptop`, choose an icon and, optionally, a label and colors. Save and test the shortcut from a trusted browser. A URL may contain up to 2,048 bytes and a label up to 80 bytes. Embedded usernames, passwords and control characters are rejected. Keep tokens out of these shared links.

![Example device action](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/desktop-1400x900/standard/device-details-actions.png)

## Check a device

The **Tools** tab on a device is available for the local scan source. Satellite entries hide it. **Wake-on-LAN** sends a wake request for a MAC entry. The target needs compatible hardware and power settings. Check the next scan to confirm it woke up. An IP-only ICMP host has no device MAC for this operation.

Use **Nmap scans** only for systems you administer or have permission to scan. Check the displayed target IP first. **Fast Scan** and **Default Scan** are interactive checks. A detailed scan is queued for background processing. The scheduled job checks the queue every three minutes. The TCP and UDP stages have separate host time limits of ten and five minutes. A queued job can take longer overall.

Return to **Tools** and use **Refresh** to check saved results. Check **Settings → Log viewer → Nmap (Session)** if results are missing. Open a saved result and use its CSV download to retain a copy outside Pi.Alert. Review scheduled scans before leaving them enabled on a busy network. The maintenance action to delete Nmap results applies across devices.

When a detailed Nmap job finishes or fails, Pi.Alert sends a [system notification](NOTIFICATIONS.md#choose-a-channel) to every enabled reporting channel. This includes channels used only for web services. The message includes the device name, MAC, IP and scan times, plus the duration and TCP/UDP counts on success or an error summary on failure. Check the recipients before starting a scan.

## Measure Internet speed

Open **Internet → Tools → Online speed test**. When the Ookla client is missing, choose **Download Speedtest client** and follow the prompts. Check provider terms before use. An Internet connection is required. Run a manual test and check **Speedtest History**.

![Download prompt on a host without the client](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/speedtest-download.png)

For an automatic test at minute 51 of each hour, set the following values.

```python
SPEEDTEST_TASK_ACTIVE = True
SPEEDTEST_TASK_CRON = '51 * * * *'
```

Choose a time when the test can use bandwidth. Check **Settings → Log viewer → Speedtest (Cron)**. The history page can omit the schedule because its hint reads the older `SPEEDTEST_TASK_HOUR` setting. Use `SPEEDTEST_TASK_CRON` in the current configuration. [Offline mode](OFFLINE_MODE.md) suspends automatic speed tests.

[Documentation](README.md) · [Scan schedule](SCANNING.md)
