# Notifications and MQTT

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Choose an event on the [device](DEVICE_MANAGEMENT.md#events-and-alerts), [ICMP host](ICMP_MONITORING.md) or [web service](WEBSERVICES.md#choose-alerts). Then enable a destination for that event type and check that a test message arrives.

[Channels](#choose-a-channel) · [Email](NOTIFICATION_MAIL.md) · [Telegram](NOTIFICATION_TELEGRAM.md) · [MQTT](#mqtt-and-home-assistant) · [Missing notifications](#trace-a-missing-notification)

## Choose a channel

| Channel | Devices and ICMP | Web services | Destination |
| --- | --- | --- | --- |
| Reports | `REPORT_WEBGUI` | `REPORT_WEBGUI_WEBMON` | [Report list and archive](guide/001.md#reports) |
| Email | `REPORT_MAIL` | `REPORT_MAIL_WEBMON` | [SMTP account and recipients](NOTIFICATION_MAIL.md) |
| Telegram | `REPORT_TELEGRAM` | `REPORT_TELEGRAM_WEBMON` | [Bot and chat IDs](NOTIFICATION_TELEGRAM.md) |
| Discord | `REPORT_DISCORD` | `REPORT_DISCORD_WEBMON` | Complete secret webhook URL in `DISCORD_BOT_TOKEN_URL` |
| ntfy | `REPORT_NTFY` | `REPORT_NTFY_WEBMON` | Server base URL and topic, optionally a username and password |
| Pushsafer | `REPORT_PUSHSAFER` | `REPORT_PUSHSAFER_WEBMON` | Private key in `PUSHSAFER_TOKEN` and target in `PUSHSAFER_DEVICE` |
| Pushover | `REPORT_PUSHOVER` | `REPORT_PUSHOVER_WEBMON` | Application token in `PUSHOVER_TOKEN` and recipient key in `PUSHOVER_USER` |

Set each switch to `True` or `False`. Keep tokens, webhooks and logs private. Check the [configuration reference](PIALERT_CONF.md#notifications-and-mqtt) for sound, priority, retry and expiry values. A [delivery test](#trace-a-missing-notification) can reveal routing errors even if no device has recently changed state.

### Example for a local ntfy server

```python
REPORT_NTFY = True
REPORT_NTFY_WEBMON = False
NTFY_HOST = 'https://notify.example.org'
NTFY_TOPIC = 'office-alerts'
NTFY_PRIORITY = 'default'
NTFY_CLICKABLE = True
```

Subscribe to the topic with a permitted account and set `NTFY_USER` and `NTFY_PASSWORD` if required. For clickable notifications set `REPORT_DASHBOARD_URL` to an address the recipient can open. [Offline mode](OFFLINE_MODE.md) leaves configured notification destinations active.

### Other destinations

Set up one provider at a time. Replace the sample values with your own credentials and enable the appropriate switch from the table.

| Provider | Example configuration |
| --- | --- |
| Discord | `DISCORD_BOT_TOKEN_URL = 'https://discord.com/api/webhooks/EXAMPLE/TOKEN'` with `REPORT_DISCORD = True` |
| Pushsafer | `PUSHSAFER_TOKEN = 'EXAMPLE'`, `PUSHSAFER_DEVICE = 'a'` for all devices and `PUSHSAFER_PRIO = 0` |
| Pushover | `PUSHOVER_TOKEN = 'EXAMPLE'`, `PUSHOVER_USER = 'RECIPIENT'` and `PUSHOVER_PRIO = 0`. Review retry and expiry before enabling emergency priority. |

## MQTT and Home Assistant

For a dashboard that polls Pi.Alert over HTTP instead, see the [Home Assistant REST example](API-USAGE.md#home-assistant).

Use an authorized broker account. Set the host without an `mqtt://` prefix and choose the matching port and TLS setting. Set `REPORT_MQTT_USERNAME` and `REPORT_MQTT_PASSWORD` separately. This example assumes a TLS broker on port 8883.

```python
REPORT_TO_MQTT = True
REPORT_MQTT_BROKER = 'broker.example.org'
REPORT_MQTT_PORT = 8883
REPORT_MQTT_TLS = True
PUBLISH_MQTT_STATUS = True
PUBLISH_MQTT_SUBNET_STATUS = False
```

Enable **MQTT Device** on individual devices or ICMP hosts you want to publish. After the next main scan, use a broker client with read access to inspect the relevant topics and check Home Assistant discovery.

| Example topic | Meaning |
| --- | --- |
| `pi_alert/status/online` | Online device count across sources |
| `pi_alert/local/all` | Local device count excluding archived entries |
| `pi_alert/device/<identifier>/online` | Published device state. Use the actual identifier seen at the broker. |
| `pi_alert/subnet_192168000000/online` | Optional count for the directly attached 192.168.0.0/24 network |

The general and per-subnet switches work independently. Like the [API](API-USAGE.md#system-status), the MQTT scan status still checks a legacy pause file. Verify a pause on **Settings**. See [subnet counters and retention](PIALERT_CONF.md#mqtt-reporting) for details on overlapping networks. Pi.Alert records retained state and discovery topic names in `db/mqtt_published_topics.json`. Keep that file and the original broker credentials until cleanup completes. Disable the relevant switch, allow another main run, check the scan log and verify the old topics have gone before changing brokers. A failed cleanup is retried.

## Trace a missing notification

1. Check that the event appears in the device, host or service details. [Scan validation](DEVICE_MANAGEMENT.md#events-and-alerts) can delay an offline decision. A new-device flag, a down alert and a change of state are different conditions.
2. Check the alert switches for that item. For [web services](WEBSERVICES.md#choose-alerts), review the HTTP transition. For devices, check the repeat suppression period. `REPORT_NEW_CONTINUOUS` and its schedule can repeat reports while an entry is marked new.
3. Enable the channel for the correct type of event. Save and reload **Settings**. The two status rows show which switches are active.
4. Choose **Settings → Security → Test Notifications** or run `sudo /opt/pialert/back/pialert-cli reporting_test`. This sends real test messages to enabled channels, including destinations used only for web services. MQTT is checked separately. Verify receipt, then check an ordinary event and the corresponding log.

[Documentation](README.md) · [Example reports](SCREENSHOTS.md#reports) · [API and dashboard integrations](API-USAGE.md)
