# Satellite proxy setup

A proxy lets the satellite upload encrypted results to an intermediate web server that Pi.Alert can reach. Pi.Alert retrieves the results and decrypts them. The proxy needs no direct connection to Pi.Alert. For direct uploads use [standard satellite setup](SATELLITES.md#standard-configuration).

## Prepare the server

Use an HTTPS web server with PHP and uploads enabled. Take the proxy API from the matching [Pi.Alert Satellite](https://github.com/leiweibau/Pi.Alert-Satellite) release. Under **Settings → Satellites** register the satellite and choose **Export Proxy Mode Config**. Place its `config.php` next to the proxy script.

```text
pialert_proxy/
├── api/
│   ├── config.php
│   └── satellite.php
└── satellites/
```

Allow PHP to read the configuration and write to `satellites/`. Restrict HTTP access to the API endpoint. Prevent direct downloads and directory listings of the configuration and saved scans. Keep the exported token list private. Export and replace it again after adding or removing satellites.

## Connect both ends

1. On the satellite, set `PROXY_MODE = True` and `SATELLITE_MASTER_URL` to the full proxy endpoint, for example `https://example.org/pialert_proxy/api/satellite.php`.
2. On Pi.Alert, enable `SATELLITES_ACTIVE` and `SATELLITE_PROXY_MODE`. Set `SATELLITE_PROXY_URL` to that same endpoint.
3. If the web server requires [HTTP Basic Authentication](SATELLITES.md#http-basic-authentication), configure the upload and download credentials on the respective hosts. The satellite token and encryption password are still required.
4. Wait for a satellite run and a Pi.Alert import. Check **Last Update**, the scan sources and the scan log. A successful upload alone does not confirm retrieval.

## Diagnose the exchange

The following responses describe the [endpoint in this Pi.Alert checkout](../front/api/satellite.php). A separately deployed satellite release may differ. Check the script installed on the proxy.

| Mode | Method | Result |
| --- | --- | --- |
| `direct` | POST | Upload to Pi.Alert for immediate processing |
| `proxy` | POST | Upload encrypted data to the intermediate server |
| `get` | GET | Retrieve the encrypted file for the token |

Unknown modes return HTTP 400. A recognized mode with the wrong method returns 405. A missing token, missing upload or unavailable result can return 404. Uploads also return JSON. Check `status` and `message` even after HTTP 200. Status `"0"` indicates success. Check the token list for `"3"` and the configuration, payload and file permissions for other errors. HTTP 401 or 403 can come from web-server authentication.

During retrieval the endpoint removes stale result files older than 590 seconds. Check both clocks and job schedules if uploads succeed but nothing is imported. Redact token-bearing URLs from logs before sharing.

[Documentation](README.md) · [Satellite configuration](SATELLITES.md)
