# Notifications and MQTT

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Choose an event on the [device](DEVICE_MANAGEMENT.md#events-and-alerts), [ICMP host](ICMP_MONITORING.md) or [web service](WEBSERVICES.md#choose-alerts). Then enable a destination for that event type and check that a test message arrives.

[Channels](#choose-a-channel) · [Email](NOTIFICATION_MAIL.md) · [Telegram](NOTIFICATION_TELEGRAM.md) · [ntfy](NOTIFICATION_NTFY.md) · [Pushsafer](NOTIFICATION_PUSHSAFER.md) · [Pushover](NOTIFICATION_PUSHOVER.md) · [MQTT](#mqtt-and-home-assistant) · [Missing notifications](#trace-a-missing-notification)

## Choose a channel

| Channel | Devices and ICMP | Web services | Destination |
| --- | --- | --- | --- |
| Reports | `REPORT_WEBGUI` | `REPORT_WEBGUI_WEBMON` | [Report list and archive](guide/001.md#reports) |
| Email | `REPORT_MAIL` | `REPORT_MAIL_WEBMON` | [SMTP account and recipients](NOTIFICATION_MAIL.md) |
| Telegram | `REPORT_TELEGRAM` | `REPORT_TELEGRAM_WEBMON` | [Bot and chat IDs](NOTIFICATION_TELEGRAM.md) |
| Discord | `REPORT_DISCORD` | `REPORT_DISCORD_WEBMON` | Complete secret webhook URL in `DISCORD_BOT_TOKEN_URL` |
| ntfy | `REPORT_NTFY` | `REPORT_NTFY_WEBMON` | [Server, topic and optional password or access token](NOTIFICATION_NTFY.md) |
| Pushsafer | `REPORT_PUSHSAFER` | `REPORT_PUSHSAFER_WEBMON` | [Private or alias key and target devices](NOTIFICATION_PUSHSAFER.md) |
| Pushover | `REPORT_PUSHOVER` | `REPORT_PUSHOVER_WEBMON` | [Application token and user or group key](NOTIFICATION_PUSHOVER.md) |

**Every enabled reporting channel also receives system notifications.** These include update notices, scan pauses and resumptions, and the outcome of detailed Nmap scans. Either switch is enough, even for a channel used only for web services. Enabling both switches sends each system message once per channel.

**Rogue DHCP alerts** use the devices and ICMP column. A current **Rogue DHCP Server** report holds back further DHCP alerts on all channels until it is archived or deleted. See [how to acknowledge an alert](SCANNING.md#acknowledge-a-rogue-dhcp-alert) for the effects of automatic archiving and disabled web reports.

Set each switch to `True` or `False`. Keep tokens, webhooks and logs private. Check the [configuration reference](PIALERT_CONF.md#notifications-and-mqtt) for sound, priority, retry and expiry values. A [delivery test](#trace-a-missing-notification) can reveal routing errors even if no device has recently changed state.

**New device reminders** run on the `REPORT_NEW_CONTINUOUS_CRON` schedule when `REPORT_NEW_CONTINUOUS` is enabled. They include archived entries still marked **New Device**, regardless of individual alert switches or repeat suppression. Clear the flag to end reminders for that device.

### Example for a local ntfy server

This example assumes a local server that permits anonymous publishing to the chosen topic. Replace the server, topic and dashboard address. For a protected topic, follow the [ntfy setup guide](NOTIFICATION_NTFY.md#choose-one-authentication-method).

```text
REPORT_NTFY = True
REPORT_NTFY_WEBMON = False
NTFY_HOST = 'https://notify.example.org'
NTFY_TOPIC = 'office-alerts'
NTFY_USER = ''
NTFY_PASSWORD = ''
NTFY_PRIORITY = 'default'
NTFY_CLICKABLE = True
REPORT_DASHBOARD_URL = 'https://pialert.example.org/pialert/'
```

Subscribe to the same topic on the same server. Choose a dashboard address the receiving device can open. [Offline mode](OFFLINE_MODE.md) leaves configured notification destinations active.

### Other destinations

Set up one provider at a time. Replace the sample values with your own credentials and enable the appropriate switch from the table.

| Provider | Example configuration |
| --- | --- |
| Discord | `DISCORD_BOT_TOKEN_URL = 'https://discord.com/api/webhooks/EXAMPLE/TOKEN'` with `REPORT_DISCORD = True` |
| [Pushsafer](NOTIFICATION_PUSHSAFER.md) | `PUSHSAFER_TOKEN = 'EXAMPLE'`, `PUSHSAFER_DEVICE = '52'` for a single device and `PUSHSAFER_PRIO = 0`. Replace the example ID. The default `'a'` reaches all devices. |
| [Pushover](NOTIFICATION_PUSHOVER.md) | `PUSHOVER_TOKEN = 'EXAMPLE'`, `PUSHOVER_USER = 'RECIPIENT'` and `PUSHOVER_PRIO = 0`. Review [emergency retries](NOTIFICATION_PUSHOVER.md#emergency-notifications) before using priority `2`. |

For Discord and ntfy, use the final endpoint URL. Pi.Alert does not follow redirects and checks for a message ID in the response. For Discord it requests confirmation with `wait=true` even if the configured webhook URL specifies `wait=false`.

## MQTT and Home Assistant

For a dashboard that polls Pi.Alert over HTTP instead, see the [Home Assistant REST example](API-USAGE.md#home-assistant).

Set the broker hostname without an `mqtt://` prefix and choose the matching port and TLS setting. Set both `REPORT_MQTT_USERNAME` and `REPORT_MQTT_PASSWORD` for an authenticated broker. Leave both empty if the broker permits anonymous access. Replace the sample hostname below with your broker's name.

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
| `pi_alert/status/status` | `off` during a global scan pause, `on` when scanning is enabled |
| `pi_alert/status/online` | Online device count across sources |
| `pi_alert/local/all` | Local device count excluding archived entries |
| `pi_alert/device/<identifier>/online` | Published device state. Use the actual identifier seen at the broker. |
| `pi_alert/subnet_192168000000/online` | Optional count for the directly attached 192.168.0.0/24 network |

The general and per-subnet switches work independently. See [subnet counters and retention](PIALERT_CONF.md#mqtt-reporting) for details on overlapping networks.

**Scan pauses.** With `REPORT_TO_MQTT` and `PUBLISH_MQTT_STATUS` enabled, Pi.Alert publishes the scan switch when you pause or resume scanning in **Settings** or the CLI, and when the timer expires. The [API](API-USAGE.md#system-status) and MQTT read the same pause setting. Other counters retain their previous values during a pause. If the broker is unavailable, Pi.Alert retries the pause status at the next scheduled main run.

**ICMP targets after an update.** Previously, `10.0.1.23` and `10.0.12.3` could share the identifier `pialert_ip100123`. Pi.Alert keeps an existing identifier when the saved topic list identifies a single matching target. It replaces ambiguous topics and publishes separate identifiers such as `pialert_ip4_10_0_1_23` and `pialert_ip4_10_0_12_3`. IPv6 and DNS targets can use identifiers beginning with `pialert_host_`. After the first main scan, check each target's `ip` value and update any automations that referred to an ambiguous or replaced identifier.

**Cleanup.** Pi.Alert records retained state and discovery topics and compatible ICMP identifiers in `db/mqtt_published_topics.json`. Keep this file and the original broker credentials until cleanup completes. Disable the relevant switch, allow another main run, check the scan log and verify the old topics have gone before changing brokers. A failed cleanup is retried.

## Delivery and retries

The scan log reports the outcome for each enabled channel. For email and push, acceptance means that the next server accepted the message. Check the receiving app to verify that it arrived. A successful web report means that Pi.Alert saved the local file.

For device, ICMP and web service reports and scheduled new device reminders, Pi.Alert retries temporary failures such as timeouts, HTTP 429 or server errors on the affected channels. The regular scan checks for retries after **5 minutes**, then **10 minutes** after the first retry. Reports expire after an hour. A permanent rejection such as HTTP 401 requires correcting the configuration. Tests, system messages and rogue DHCP alerts are sent once per trigger. [Pushover emergency reminders](NOTIFICATION_PUSHOVER.md#emergency-notifications) are a separate feature.

Pi.Alert stores pending report content in `pialert.db`. Protect the database and its backups. A changed destination or a disabled channel cancels its retry. A successful channel is left out of later retries. A connection loss after a server has accepted a message can still cause a duplicate.

If an included device disappears or its required alert is turned off, Pi.Alert discards the whole prepared device report. For a first discovery alert or a reminder, the **New device** flag determines whether to retry. The new device preset can turn off subsequent event alerts without cancelling a pending first discovery alert.

A device's repeat interval starts when at least one channel accepts or saves the report. A new **Device Down** event has a separate interval so that an earlier IP change cannot hide an outage. With all channels disabled, Pi.Alert keeps the event history without accumulating messages to send later.

## Trace a missing notification

1. Check that the event appears in the device, host or service details. [Scan validation](DEVICE_MANAGEMENT.md#events-and-alerts) can delay an offline decision. A new-device flag, a down alert and a change of state are different conditions.
2. Check the alert switches for that item. For [web services](WEBSERVICES.md#choose-alerts), review the HTTP transition. For devices, check the repeat suppression period. `REPORT_NEW_CONTINUOUS` and its schedule can repeat reports while an entry is marked new.
3. Enable the channel for the correct type of event. Save and reload **Settings**. The two status rows show which switches are active.
4. Choose **Settings → Security → Test Notifications** or run `sudo /opt/pialert/back/pialert-cli reporting_test`. This sends real test messages to enabled channels, including destinations used only for web services. MQTT is checked separately. Verify receipt, then check an ordinary event and the corresponding log.

The result under **Test Notifications** distinguishes success, partial success, failure and no enabled channels. Review the individual channels and the **Journal** entry. If only a local report succeeded, check the failed external channels separately. The test uses the configured priorities and recipients. See [CLI exit codes](PIALERTCLI.md#notification-test-results), [ntfy](NOTIFICATION_NTFY.md#verify-delivery), [Pushsafer](NOTIFICATION_PUSHSAFER.md#verify-delivery) and [Pushover](NOTIFICATION_PUSHOVER.md#verify-delivery).

[Documentation](README.md) · [Example reports](SCREENSHOTS.md#reports) · [API and dashboard integrations](API-USAGE.md)
