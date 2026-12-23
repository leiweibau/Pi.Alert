# Satellites

Choose **direct delivery** when the satellite can reach Pi.Alert. Use a [proxy](PROXY_MODE.md) when both hosts can reach an intermediate web server.

![Satellite Modes][Satellite_Modes]

### Standard Configuration

Enable **Satellites** in Pi.Alert, then open **Settings → Satellites**.

![Satellites tab with the blue information button and scan sources][Config]

1. Enter a unique name under **Create New Satellite**, select **Save** and confirm. For an existing satellite, skip this step.
2. Select the blue **ⓘ** button on the satellite's card. **Credentials and installation** shows its read-only token (48 characters) and encryption password (96 characters). Each field has a copy button. Renaming a satellite keeps both values.
3. For a direct connection, turn **Proxy mode** off. Check that the **API URL** is reachable from the satellite. Pi.Alert suggests an address based on the current browser URL. Adjust the hostname, port or path if needed, for example `https://pialert.example.org/pialert/api/satellite.php`.
4. For a new installation, copy the generated command and run it on the **satellite host**. It passes the token, password, mode and URL to the [Satellite installer](https://github.com/leiweibau/Pi.Alert-Satellite/blob/main/install/pialert_satellite_install.sh). The command contains the password and may remain in your shell history. Keep it out of screenshots, logs and support requests.
5. Enable the required scan methods in `config/satellite.conf` on the satellite.

![Credentials and installation with example values for a direct connection][Preconfig]

For an **existing installation**, copy the individual values to `SATELLITE_TOKEN` and `SATELLITE_PASSWORD` in the satellite's [configuration file](https://github.com/leiweibau/Pi.Alert-Satellite/blob/main/docs/CONFIG_FILE.md). Set `SATELLITE_MASTER_URL` to the API URL and `PROXY_MODE = False` for direct delivery. Changing the mode or URL in the dialog only updates the generated command. Closing the dialog clears its fields.

After the next scan, check **Last Update**, **Version** and **Scan sources**. The red **R** beside the version means the satellite has transmission error notifications enabled. Configure the mail account on the satellite to receive them.

The [default schedule](https://github.com/leiweibau/Pi.Alert-Satellite/blob/main/install/satellite.cron) runs a scan every five minutes and writes its output to `~/pialert_satellite/log/satellite.scan.log`.

### Rename or remove a satellite

Change the name in the card and select the disk icon to save it. Update dashboards that use the satellite name as a [field name in the API response](API-USAGE.md#system-status).

**Before deleting a satellite**, stop its uploads and [back up the database](BACKUP_RESTORE.md). Confirming the trash button removes the satellite and device records whose scan source matches its token. Creating another satellite with the same name generates new credentials. Refresh the proxy configuration after deletion.

### Configuration PROXY_MODE

In proxy mode, Pi.Alert retrieves the encrypted scan from a separate server. Configure both clients to use the same endpoint.

#### Preparation (web server)
Follow the [proxy setup instructions](PROXY_MODE.md). After adding or deleting a satellite, use **Export Proxy Mode Config** again and replace the proxy's `api/config.php` with the updated file. It contains the authorized tokens.

#### Configuration (satellite)
In **Credentials and installation**, enable **Proxy mode** and check the proxy API URL before copying the command. Pi.Alert suggests `SATELLITE_PROXY_URL` when configured. For an existing satellite, set `PROXY_MODE = True` and set `SATELLITE_MASTER_URL` to the proxy API URL in `config/satellite.conf`.

#### Configuration (Pi.Alert)

```
# Satellite Configuration
# -----------------------
SATELLITES_ACTIVE = True
SATELLITE_PROXY_MODE = True
SATELLITE_PROXY_URL = 'https://example.com/pialert_proxy/api/satellite.php'
```
In Pi.Alert's configuration file ("config/pialert.conf"), the variable "SATELLITE_PROXY_MODE" must be set to "True". The full URL of the proxy endpoint is entered
as the value for the variable "SATELLITE_PROXY_URL" according to your environment.

#### HTTP Basic Authentication

If the proxy web server requires HTTP Basic Authentication, configure credentials
for both the Satellite's upload and Pi.Alert's download. The user must have access
to the proxy endpoint. These web-server credentials do not replace the satellite
token or the encryption password.

In Pi.Alert's `config/pialert.conf`, after migration to the
[raw password format](PIALERT_CONF.md#passwords-the-same-text-in-the-web-editor-and-the-shell):

```text
CONFIG_PASSWORDS_RAW = True
SATELLITE_HTTP_BASIC_AUTH_ACTIVE = True
SATELLITE_HTTP_BASIC_AUTH_USER = 'proxy-user'
SATELLITE_HTTP_BASIC_AUTH_PASSWORD=p@ss'"\word#=$!
```

On the Satellite, use the same three `SATELLITE_HTTP_BASIC_AUTH_*` settings in
`config/satellite.conf`. The Satellite accepts its Basic Auth password literally
after `=` as introduced in [the Basic Auth commit](https://github.com/leiweibau/Pi.Alert-Satellite/commit/7870e512cd69edc2a93573b7018fe1f0d03ee5d4).
`CONFIG_PASSWORDS_RAW` is a Pi.Alert setting; it is not needed on the Satellite.
On the Satellite, all characters after `=` belong to the password. Pi.Alert
also accepts `SATELLITE_HTTP_BASIC_AUTH_PASSWORD = 'password'` with one space
and outer single quotes. Use the unquoted form shown above to copy the same
line to both files. Credentials are encoded as UTF-8 on both sides.

Set `SATELLITE_HTTP_BASIC_AUTH_ACTIVE = False` when the proxy does not require
Basic Auth. Existing Pi.Alert configurations default to disabled authentication.
HTTP 401 and 403 are logged as denied proxy access; their response bodies are
not saved as scan data. Use an HTTPS endpoint for Basic Auth. Pi.Alert's proxy
download currently disables TLS certificate verification.

[Documentation](README.md)

[Config]:          https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/satellite_config.png      "Manage satellites"
[Preconfig]:       https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/satellite_preconfig.png   "Credentials and installation"
[Satellite_Modes]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/Satellite_Modes.png       "Satellite Modes"
