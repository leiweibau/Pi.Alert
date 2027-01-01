# Email notifications

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Configure SMTP after installation under **Settings → Edit Pi.Alert Config**. The installer does not ask for mail credentials. Start with one known recipient and verify that the host can reach your mail server.

![Mail disabled in both notification rows][status_box_no_mail]

## Example using STARTTLS

Edit the existing assignments in `config/pialert.conf`. Replace the sample values. The password below assumes [raw password mode](PIALERT_CONF.md#passwords-the-same-text-in-the-web-editor-and-the-shell).

```text
SMTP_SERVER = 'smtp.example.org'
SMTP_PORT = 587
SMTP_USER = 'alerts@example.org'
SMTP_PASS = 'replace-with-app-password'
SMTP_SSL = False
SMTP_CA_FILE = ''
SMTP_SKIP_TLS = False
SMTP_SKIP_LOGIN = False
REPORT_FROM = 'alerts@example.org'
REPORT_TO = 'operator@example.org'
REPORT_MAIL = True
REPORT_MAIL_WEBMON = True
```

- Set `SMTP_SSL = True` for TLS on connection using the server's designated port, commonly 465. This bypasses STARTTLS.
- With `SMTP_SSL = False` the client requests STARTTLS unless `SMTP_SKIP_TLS = True`. Skipping TLS leaves the connection unencrypted. Use `SMTP_SKIP_LOGIN = True` only for a relay that explicitly accepts unauthenticated mail.
- Use a sender the account is allowed to send as. For HTML device reports, set `REPORT_DEVICE_URL` to a reachable address ending in `deviceDetails.php?mac=`. Pi.Alert appends the MAC address. The Internet entry of a satellite uses its display name without a link to keep the satellite token private.
- Set `REPORT_DASHBOARD_URL` to the full HTTP or HTTPS address recipients can open, including any subdirectory. A valid address adds **Open Pi.Alert Dashboard** to the HTML footer and the full URL to the text version of every email, including test and system messages. An empty or invalid address omits this link. The setting is shared with [Pushsafer](NOTIFICATION_PUSHSAFER.md) and [ntfy](NOTIFICATION_NTFY.md#priority-and-click-action).
- `REPORT_MAIL` covers devices and ICMP. `REPORT_MAIL_WEBMON` covers web services. Enable only the channels you need. See [events and channels](NOTIFICATIONS.md#choose-a-channel).

![SMTP settings in the editor with a masked example password][config_file_editor]

## Private mail servers and upgrades

Pi.Alert checks the SMTP server's certificate and hostname for both STARTTLS and TLS on connection. Existing installations using a private mail server may need to configure trust after an update. Leave `SMTP_CA_FILE = ''` to use the system trust store alone.

For an internal certificate authority, save its public CA certificate in PEM format on the Pi.Alert host. For a self-signed relay, use the relay's public certificate. Make the file readable by the scan and web users. Keep the private key on the server.

```text
SMTP_SERVER = 'mail.home.arpa'
SMTP_CA_FILE = '/etc/ssl/local/mail-ca.pem'
```

The configured name or IP must match the certificate. Replace a directly trusted self-signed certificate when it changes. `SMTP_SKIP_TLS` disables STARTTLS and leaves regular SMTP unencrypted. Use the CA file to resolve trust errors.

## Verify delivery

Save, reload **Settings** and check **MAIL** in both notification rows. An enabled indicator confirms configuration only. Choose **Test Notifications** under **Security** or run `sudo /opt/pialert/back/pialert-cli reporting_test`. This sends a real test to **all enabled reporting channels** except MQTT. Check the result and receipt of the test message. Verify a subsequent ordinary report separately.

![Mail enabled in the status card][status_box_mail]

If login fails, check the selected TLS mode, sender and provider's authentication requirements. Some accounts need an application password. See [Google](https://support.google.com/accounts/answer/185833), [Apple](https://support.apple.com/en-us/102654) or [Microsoft](https://support.microsoft.com/en-us/account-billing/how-to-get-and-use-app-passwords-5896ed9b-4263-e681-128a-a6f2979a7944).

Tests, regular reports and system messages use the same SMTP login. With [raw passwords](PIALERT_CONF.md#passwords-the-same-text-in-the-web-editor-and-the-shell), paste the password unchanged in the editor or configuration file.

[Documentation](README.md) · [SMTP settings](PIALERT_CONF.md#mail-account-settings) · [Missing notifications](NOTIFICATIONS.md#trace-a-missing-notification)

[status_box_no_mail]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/notification_mail_01.png
[config_file_editor]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/notification_mail_02.png
[status_box_mail]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/notification_mail_03.png
