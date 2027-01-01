# Pushover notifications

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Use Pushover to send reports to a person or a delivery group. The Pi.Alert
host needs HTTPS access to `api.pushover.net`. Start at normal priority
so the first test will respect quiet hours.

## Get the two keys

1. Sign in to Pushover, register the receiving device and copy your **User Key** from the [Pushover dashboard](https://pushover.net/). For a team, use a **Delivery Group Key** instead.
2. [Register an application](https://pushover.net/apps/build) for Pi.Alert and copy its **API Token/Key**. This identifies the sender.
3. Keep both keys private. In **Settings → Edit Pi.Alert Config** or `config/pialert.conf`, replace the existing assignments below. Preserve the case of each key.

```python
REPORT_PUSHOVER = True
REPORT_PUSHOVER_WEBMON = False
PUSHOVER_TOKEN = 'REPLACE_WITH_APPLICATION_TOKEN'
PUSHOVER_USER = 'REPLACE_WITH_USER_OR_GROUP_KEY'
PUSHOVER_PRIO = 0
PUSHOVER_RETRY = 60
PUSHOVER_EXPIRE = 3600
PUSHOVER_SOUND = 'siren'
```

`REPORT_PUSHOVER` covers device and ICMP reports. Enable
`REPORT_PUSHOVER_WEBMON` for web services. Either switch also enables
[system notifications](NOTIFICATIONS.md#choose-a-channel).

Pi.Alert sends the same application credentials, recipient and priority for
both switches. It leaves device selection to Pushover. A user key reaches
that user's active devices. For a group, check its members and device rules
before testing. Pushover also accepts a single quoted string containing
[up to 50 user keys](https://pushover.net/api#users) separated by commas
without spaces.

## Priority and sound

Use an integer for `PUSHOVER_PRIO`. These [Pushover priorities](https://pushover.net/api#priority)
apply to tests and system messages as well as ordinary reports.

| Value | Behavior |
| --- | --- |
| `-2` | The message appears in the app without an alert. |
| `-1` | Quiet notification without sound or vibration. |
| `0` | Normal delivery, subject to quiet hours. |
| `1` | High priority bypasses Pushover quiet hours. |
| `2` | Emergency delivery repeats until acknowledged, expired or capped. |

`PUSHOVER_SOUND` takes a quoted [sound name](https://pushover.net/api#sounds).
Pi.Alert's example uses `'siren'`. Other choices include `'pushover'`,
`'vibrate'` and `'none'`. The receiving device's settings can affect
what you hear.

## Emergency notifications

**Priority 2 also repeats test notifications.** Verify the destination
at priority `0` first. If you need emergency delivery, change these
three settings in place.

```python
PUSHOVER_PRIO = 2
PUSHOVER_RETRY = 60
PUSHOVER_EXPIRE = 1800
```

Here Pushover repeats the alert once a minute for up to 30 minutes.
Acknowledging it in Pushover stops the reminders. The service caps
[emergency retries](https://pushover.net/api#priority) at 50, so a long
expiry can end early. With Pi.Alert's default interval of 60 seconds
and expiry of 3,600 seconds, the cap is reached after about 50 minutes.

Pi.Alert validates both values as whole seconds from `30` through `10800`,
with `PUSHOVER_EXPIRE` at least as large as `PUSHOVER_RETRY`, at every
priority. It sends these fields only at priority `2`. The reminders begin
after Pushover accepts the alert. Pi.Alert handles temporary failures of the
initial request separately, according to its [delivery and retry rules](NOTIFICATIONS.md#delivery-and-retries).

## Verify delivery

Save and run the [notification test](NOTIFICATIONS.md#trace-a-missing-notification).
It sends real messages to **all enabled reporting channels**. Check the
intended app or group, then verify one ordinary event.

- **Nothing arrives.** Check the application token, recipient key, device registration and message quota. Check the Pi.Alert host's HTTPS access to Pushover.
- **The message is silent.** Check priority, sound, quiet hours and notification permissions on the device.
- **A test arrives but a long report fails.** Pi.Alert sends one request per report. [Pushover limits](https://pushover.net/api#limits) the message to 1,024 characters and the title to 250.

[Pushover settings](PIALERT_CONF.md#pushover) · [All channels](NOTIFICATIONS.md#choose-a-channel) · [Troubleshooting](TROUBLESHOOTING.md)
