# Pushsafer notifications

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Use Pushsafer to send reports to one device, a group or all registered
devices. The Pi.Alert host needs HTTPS access to `www.pushsafer.com`.

## Choose the recipients

1. Register the receiving device in your [Pushsafer account](https://www.pushsafer.com/en/faq).
2. Copy your **Private Key** from the dashboard. Pushsafer also accepts an [alias key](https://www.pushsafer.com/en/pushapi_ext). Check any settings attached to the alias.
3. Find the device or group ID in the dashboard. Start with one device to limit the audience and the number of API calls.

| `PUSHSAFER_DEVICE` | Recipient |
| --- | --- |
| `'52'` | One device. Replace `52` with its ID. |
| `'gs23'` | One group. Copy the full group ID, including the prefix. |
| `'a'` | All registered devices. This is the Pi.Alert default. |

Quote the target even when it contains only digits. Pushsafer counts
[one API call per target device](https://www.pushsafer.com/en/faq).
A test sent to three devices therefore uses three calls.

## Configure Pi.Alert

Edit the existing assignments in **Settings → Edit Pi.Alert Config** or
`config/pialert.conf`. Replace the sample key, device ID and dashboard
address. Keep your key private.

```python
REPORT_PUSHSAFER = True
REPORT_PUSHSAFER_WEBMON = False
PUSHSAFER_TOKEN = 'REPLACE_WITH_YOUR_KEY'
PUSHSAFER_DEVICE = '52'
PUSHSAFER_PRIO = 0
PUSHSAFER_SOUND = 22
REPORT_DASHBOARD_URL = 'https://pialert.example.org/pialert/'
```

`REPORT_PUSHSAFER` covers device and ICMP reports. Enable
`REPORT_PUSHSAFER_WEBMON` for web services. Both switches use the same
target. Either switch also enables [system notifications](NOTIFICATIONS.md#choose-a-channel).

Pi.Alert includes `REPORT_DASHBOARD_URL` as the **Open Pi.Alert** link.
Use an address reachable from the receiving device. On a phone, `localhost`
refers to the phone. The same setting supplies the optional [ntfy click action](NOTIFICATION_NTFY.md#priority-and-click-action).

## Priority and sound

Enter `PUSHSAFER_PRIO` and `PUSHSAFER_SOUND` as integers without quotes.
The [Pushsafer priority rules](https://www.pushsafer.com/en/pushapi_ext#API-PR)
also apply to tests and system messages.

| Priority | Behavior |
| --- | --- |
| `-2` | The message appears in the client app without a push alert. |
| `-1` | Silent push without vibration. |
| `0` | Normal delivery respects Pushsafer quiet hours. |
| `1` | High priority bypasses Pushsafer quiet hours. |
| `2` | Highest priority also bypasses quiet hours and can use critical alerts on supported devices. |

Pi.Alert sends no Pushsafer resend interval. Selecting `2` alone does
not schedule repeated delivery. [Pushover emergency retries](NOTIFICATION_PUSHOVER.md#emergency-notifications)
apply only to Pushover.

Sound `0` is silent. Choose a [Pushsafer sound ID](https://www.pushsafer.com/en/pushapi)
from `1` through `62` for a tone. Pi.Alert defaults to `22`. Sound
availability depends on the platform and device settings.

## Verify delivery

Save and run the [notification test](NOTIFICATIONS.md#trace-a-missing-notification).
It sends real messages to **all enabled reporting channels**. Check the
selected device, open the dashboard link and verify one ordinary report.

- **No message appears.** Check the key, device or group ID, registration and remaining API calls. Confirm that Pi.Alert can reach Pushsafer over HTTPS.
- **Only some devices receive it.** Review the selected group, any alias settings and the devices registered to that account.
- **The app shows a message without an alert.** Check priority, sound, quiet hours and notification permissions.
- **Only long reports fail.** Pi.Alert sends a report as one message. The [Pushsafer API](https://www.pushsafer.com/en/pushapi_ext) accepts up to 5,000 characters for the message and 255 for the title.

[Pushsafer settings](PIALERT_CONF.md#pushsafer) · [All channels](NOTIFICATIONS.md#choose-a-channel) · [Troubleshooting](TROUBLESHOOTING.md)
