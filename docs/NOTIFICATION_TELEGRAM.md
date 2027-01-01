# Telegram notifications

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Pi.Alert sends Telegram notifications directly through the
[Telegram Bot API](https://core.telegram.org/bots/api#sendmessage).

## Configuration

Telegram uses these settings in `config/pialert.conf`:

```python
REPORT_TELEGRAM = True
REPORT_TELEGRAM_WEBMON = True
TELEGRAM_BOT_TOKEN = '<YOUR BOT TOKEN>'
TELEGRAM_CHAT_IDS = ['<CHAT ID>']
```

`TELEGRAM_CHAT_IDS` is a list. It can contain a private chat ID, a negative
group chat ID, a channel username such as `@example_channel`, or several of
these destinations:

```python
TELEGRAM_CHAT_IDS = ['123456789', '-1001234567890', '@example_channel']
```

The bot token is a secret. Do not paste a real token into logs, screenshots,
issues, or test files. The Pi.Alert configuration editor masks it when the
configuration is displayed.

## Create the bot

Create a bot with
[BotFather](https://core.telegram.org/bots/features#creating-a-new-bot) and
keep the issued bot token private. Then send a message such as `/start` to the
bot. For a group, add the bot to the group and send a command addressed to it.

## Discover a chat ID in the browser

The request URL contains the bot token. Use a private, trusted client and keep the URL out of screenshots, shared histories and logs. Revoke a token that has been exposed.

1. Send a new message such as `/start` to the bot. For a group, send a bot
   command in that group. For a channel, add the bot with the required access
   and create a channel post.
2. Replace `<YOUR_BOT_TOKEN>` in this address with the BotFather token and open
   it in a browser:

   ```text
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```

3. In the JSON response, locate the appropriate value:

   - private chat or group: `result[].message.chat.id`
   - channel: `result[].channel_post.chat.id`

   A result can look like this:

   ```json
   {
     "ok": true,
     "result": [
       {
         "message": {
           "chat": {
             "id": -1001234567890,
             "title": "Example group",
             "type": "supergroup"
           }
         }
       }
     ]
   }
   ```

4. Copy only the value from `chat.id` into `TELEGRAM_CHAT_IDS`:

   ```python
   TELEGRAM_CHAT_IDS = ['-1001234567890']
   ```

5. Store the BotFather token separately in `TELEGRAM_BOT_TOKEN`, enable the
   required Telegram report options, and run the notification test from the
   Pi.Alert maintenance page.

The browser address contains the complete bot token and can remain in browser
history, synchronization data, proxy logs, or screenshots. Use a private
window, close it afterwards, and clear the relevant history entry. Do not use
this method on an untrusted or shared computer.

If `result` is empty, send another message and reload the address. In groups
with bot privacy enabled, use a bot command rather than an ordinary message.
Telegram's `getUpdates` method does not work while an outgoing webhook is
configured for the bot. See the official
[`getUpdates` documentation](https://core.telegram.org/bots/api#getupdates).

For a public channel, Pi.Alert also accepts its username directly, for example
`TELEGRAM_CHAT_IDS = ['@example_channel']`. A separate Telegram user ID setting
is not needed for a private bot conversation.

## Compatibility with existing installations

Pi.Alert no longer ships Shoutrrr. Existing installations can keep using
their Shoutrrr URL after an update without installing any additional tools.

```python
TELEGRAM_BOT_TOKEN_URL = 'telegram://<TOKEN>@telegram?chats=<CHAT_IDS>&preview=No'
```

When both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_IDS` are empty, Pi.Alert
reads the token and destinations from the legacy URL and sends messages
directly through the Telegram Bot API. Complete direct settings take
precedence over the legacy URL. A partial direct configuration is rejected.

Migrate the token and chat IDs to the new settings when convenient. The legacy
URL contains the bot token and must be protected like any other secret.

## Delivery behavior

- Messages are sent as plain text without Telegram HTML or Markdown parsing.
- Pi.Alert splits long messages into ordered parts of up to 4,096 characters
  and skips parts that contain only whitespace.
- Direct bot settings disable link previews. A legacy URL without `preview`
  allows previews. Set `preview=No` in the URL to disable them. Pi.Alert
  also respects the legacy `notification` flag.
- Redirects are disabled and TLS certificate verification remains enabled.
- Errors do not include the bot token or token-bearing API URL.
- Each configured chat receives its own request for each part. If one chat
  rejects a message, Pi.Alert still tries the other chats. After a partial
  delivery, check which chats received the message before sending it again.

## Verify delivery

For a single private destination, use a quoted ID such as `TELEGRAM_CHAT_IDS = ['123456789']` and a complete direct token. If you see `Telegram direct configuration is incomplete`, supply both direct values or clear both to use the legacy URL. No Shoutrrr executable is required or shipped. Run [Test Notifications](NOTIFICATIONS.md#trace-a-missing-notification) and check each chat.

[Documentation](README.md) · [Telegram settings](PIALERT_CONF.md#telegram) · [Missing notifications](NOTIFICATIONS.md#trace-a-missing-notification)
