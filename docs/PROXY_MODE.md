# Satellite proxy setup

[Documentation](README.md) / [Scans and imports](README.md#scans-and-imports)

A proxy lets the satellite upload encrypted results to an intermediate web server that Pi.Alert can reach. Pi.Alert retrieves the results and decrypts them. The proxy needs no direct connection to Pi.Alert. For direct uploads use [standard satellite setup](SATELLITES.md#standard-configuration).

[Server](#prepare-the-server) · [Upload](#satellite-upload) · [Download](#pialert-download) · [Basic Auth](#http-basic-authentication) · [Verification](#verify-delivery) · [Error codes](#diagnose-the-exchange)

## Prepare the server

Use an HTTPS web server with PHP and uploads enabled. Take the proxy API from the matching [Pi.Alert Satellite](https://github.com/leiweibau/Pi.Alert-Satellite) release. Under **Settings → Satellites** [register the satellite](SATELLITES.md#standard-configuration) and choose **Export Proxy Mode Config**. Save the exported file as `api/config.php` next to the proxy script.

```text
pialert_proxy/
├── api/
│   ├── config.php
│   └── satellite.php
└── satellites/
```

Allow PHP to read the configuration and write to `satellites/`. Restrict HTTP access to the API endpoint. Prevent direct downloads and directory listings of the configuration and saved scans. Keep the exported token list private. Export and replace it again after adding or removing satellites.

## Connect both ends

Use the same full proxy endpoint on both hosts. The example below uses `https://example.com/pialert_proxy/api/satellite.php`. If the web server requires [HTTP Basic Authentication](#http-basic-authentication), configure it on both hosts before testing.

### Satellite upload

In **Credentials and installation**, enable **Proxy mode** and check the proxy API URL before copying the command. Pi.Alert suggests `SATELLITE_PROXY_URL` when configured. For an existing satellite, set `PROXY_MODE = True` and set `SATELLITE_MASTER_URL` to the proxy API URL in `config/satellite.conf`.

### Pi.Alert download

Edit the existing [satellite settings](PIALERT_CONF.md#satellite-configuration) in Pi.Alert's `config/pialert.conf`. Replace the example URL with your endpoint.

```
# Satellite Configuration
# -----------------------
SATELLITES_ACTIVE = True
SATELLITE_PROXY_MODE = True
SATELLITE_PROXY_URL = 'https://example.com/pialert_proxy/api/satellite.php'
```

## HTTP Basic Authentication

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
Use an HTTPS endpoint for Basic Auth. Pi.Alert's proxy download currently
disables TLS certificate verification.

## Verify delivery

Wait for a satellite run and a Pi.Alert import. Check **Last Update**, the scan sources and the scan log. A successful upload alone does not confirm retrieval.

## Diagnose the exchange

For downloads, open **Settings → Log viewer → Scan** in Pi.Alert or check
`/opt/pialert/log/pialert.1.log` after the scan. Look for `Satellite proxy`
followed by the satellite name. These messages appear even with `PRINT_LOG = False`.
For uploads, check `~/pialert_satellite/log/satellite.scan.log` on the satellite.

| Pi.Alert download message | What to check |
|---|---|
| HTTP 401 Unauthorized | The message shows whether Basic Auth is enabled in Pi.Alert. If the server requires it, enable `SATELLITE_HTTP_BASIC_AUTH_ACTIVE` and check the HTTP username and password. |
| HTTP 403 Forbidden | Check the web server's access rules for GET requests from the Pi.Alert host. A 403 alone does not establish that the password is wrong. |
| HTTP 404 No scan available | This can be normal before the first upload or after a result expires. If it persists, check the upload log, the satellite token and `SATELLITE_PROXY_URL`. |
| HTTP 407 Proxy Authentication Required | Check the credentials for the outbound HTTP proxy used by the Pi.Alert host. |
| HTTP 200 with an empty response, HTML or JSON | Verify that the URL points to the proxy API. A login redirect can return an HTML page instead of an encrypted scan. |
| DNS lookup failed or connection refused | Check the hostname and DNS server for lookup errors. For a refused connection, check that the web server is listening on the configured port. |
| Connection failed, timeout or TLS failure | Check reachability and HTTPS settings. The connection and read timeouts are 15 seconds each. |
| Decryption failed | Check the satellite encryption password and the uploaded file. The HTTP password only controls access to the web server. |

`Get data from proxy` counts saved downloads. Check **Last Update** to confirm
that Pi.Alert also decrypted and imported the scan.

The following responses describe the [endpoint in this Pi.Alert checkout](../front/api/satellite.php). A separately deployed satellite release may differ. Check the script installed on the proxy.

| Mode | Method | Result |
| --- | --- | --- |
| `direct` | POST | Upload to Pi.Alert for immediate processing |
| `proxy` | POST | Upload encrypted data to the intermediate server |
| `get` | GET | Retrieve the encrypted file for the token |

Unknown modes return HTTP 400. A recognized mode with the wrong method returns 405. A missing token, missing upload or unavailable result can return 404. Uploads also return JSON. Check `status` and `message` even after HTTP 200. Status `"0"` indicates success. Check the token list for `"3"` and the configuration, payload and file permissions for other errors. HTTP 401 or 403 can come from web-server authentication.

During retrieval the endpoint removes stale result files older than 590 seconds. Check both clocks and job schedules if uploads succeed but nothing is imported. Redact token-bearing URLs from logs before sharing.

[Documentation](README.md) · [Satellite configuration](SATELLITES.md)
