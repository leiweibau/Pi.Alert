# ntfy notifications

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Pi.Alert publishes each report to one topic. Subscribe to that topic on the
same server in your ntfy app. Pi.Alert needs permission to write to the
topic. Each subscriber needs permission to read it.

## Choose a server and topic

| Server | What to set up |
| --- | --- |
| Self-hosted | Use the server address reachable from the Pi.Alert host. Check [topic permissions](https://docs.ntfy.sh/config/#access-control-list-acl) for both the publisher and subscribers. A local server also works in [offline mode](OFFLINE_MODE.md). |
| Public service | Set `NTFY_HOST = 'https://ntfy.sh'`. Choose a topic with restricted access for network reports. Anyone who knows an unprotected topic name can subscribe to it. |

**Replace the sample topic before enabling delivery.** Reports can contain
hostnames, IP addresses and MAC addresses. A publishing token alone does
not restrict who can read the topic. Keep topic names out of screenshots
and logs you share. The editor masks the password but displays the topic.

Use the base URL without a trailing slash. Enter the topic separately,
without a leading slash. Pi.Alert joins the two with a single slash.
[ntfy topic names](https://docs.ntfy.sh/publish/#picking-a-topic) allow up to
64 ASCII letters, digits, underscores and hyphens. Avoid predictable names
on shared servers.

## Configure Pi.Alert

Open **Settings → Edit Pi.Alert Config** or edit `config/pialert.conf`.
Replace the existing assignments in place. This example uses a protected
topic on a self-hosted server with an access token. Substitute your server,
topic, token and dashboard address.

```text
REPORT_NTFY = True
REPORT_NTFY_WEBMON = False
NTFY_HOST = 'https://notify.example.org'
NTFY_TOPIC = 'office-alerts'
NTFY_USER = ''
NTFY_PASSWORD = 'tk_REPLACE_WITH_YOUR_TOKEN'
NTFY_PRIORITY = 'default'
NTFY_CLICKABLE = True
REPORT_DASHBOARD_URL = 'https://pialert.example.org/pialert/'
```

This sends device and ICMP reports to `https://notify.example.org/office-alerts`.
Set `REPORT_NTFY_WEBMON = True` to include web services. Either switch
also enables [system notifications](NOTIFICATIONS.md#choose-a-channel).
Both switches share the same topic and priority.

### Choose one authentication method

Use one of these pairs for the two existing settings. Use HTTPS with a
certificate trusted by the Pi.Alert host when sending credentials.

**Access token.** Leave the username empty and paste only the token into
the password field. Pi.Alert uses the [ntfy access token convention](https://docs.ntfy.sh/publish/#access-tokens)
for HTTP Basic authentication. Omit the `Bearer` prefix.

```text
NTFY_USER = ''
NTFY_PASSWORD = 'tk_REPLACE_WITH_YOUR_TOKEN'
```

**Username and password.** Use an account allowed to publish to the topic.
With `CONFIG_PASSWORDS_RAW = True` you can paste special characters
using the [service password syntax](PIALERT_CONF.md#passwords-the-same-text-in-the-web-editor-and-the-shell).

```text
NTFY_USER = 'pialert'
NTFY_PASSWORD = 'replace-with-password'
```

**Anonymous publishing.** Use this only if the server allows anonymous
writes. An empty password causes Pi.Alert to omit authentication even if
a username is present.

```text
NTFY_USER = ''
NTFY_PASSWORD = ''
```

## Priority and click action

Set `NTFY_PRIORITY` to one of the [ntfy priorities](https://docs.ntfy.sh/publish/#message-priority).
Quote both names and numbers. Pi.Alert accepts a string and passes the
value to ntfy without checking the spelling.

| Priority | Name | Numeric string |
| --- | --- | --- |
| Minimum | `'min'` | `'1'` |
| Low | `'low'` | `'2'` |
| Normal | `'default'` | `'3'` |
| High | `'high'` | `'4'` |
| Maximum | `'max'` or `'urgent'` | `'5'` |

With `NTFY_CLICKABLE = True`, tapping a notification opens the shared
`REPORT_DASHBOARD_URL`. Choose an address the receiving device can open.
On a phone, `localhost` refers to the phone itself. Set `NTFY_CLICKABLE = False`
to omit the [click action](https://docs.ntfy.sh/publish/#click-action).

## Verify delivery

Save the configuration and run the [notification test](NOTIFICATIONS.md#trace-a-missing-notification).
It sends real messages to **all enabled reporting channels**. Look for
**Pi.Alert Notification** in the subscribed topic and try the dashboard link.
Pi.Alert checks the HTTP status and looks for a message ID in the server's
JSON response. Check the individual channel result if the test reports a
partial failure. The [retry rules](NOTIFICATIONS.md#delivery-and-retries)
apply to ordinary scan reports.

| Symptom | What to check |
| --- | --- |
| No message in the topic | Compare the server and topic in the app and Pi.Alert. Check DNS, TLS and any reverse proxy on the path from Pi.Alert. |
| The server reports 401 or 403 | Check the selected authentication method, the token or password and permission to publish. Verify subscriber read access separately. |
| The server reports 429 | Check the server's rate limits before repeating the test. |
| The alert appears as a file | The standard [ntfy message limit](https://docs.ntfy.sh/publish/#limitations) is 4,096 bytes. The server may turn a longer report into an attachment. |
| The message appears silently | Check the topic subscription, priority and the phone's notification settings. |

[ntfy settings](PIALERT_CONF.md#ntfy) · [All channels](NOTIFICATIONS.md#choose-a-channel) · [Troubleshooting](TROUBLESHOOTING.md)
