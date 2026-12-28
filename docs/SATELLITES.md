# Satellites

[Documentation](README.md) / [Scans and imports](README.md#scans-and-imports)

Choose **direct delivery** when the satellite can reach Pi.Alert. Use a [proxy](#proxy-delivery) when both hosts can reach an intermediate web server.

![Satellite Modes][Satellite_Modes]

## Standard Configuration

Enable **Satellites** in Pi.Alert, then open **Settings → Satellites**.

![Satellites tab with the blue information button and scan sources][Config]

1. Enter a unique name under **Create New Satellite**, select **Save** and confirm. For an existing satellite, skip this step.
2. Select the blue **ⓘ** button on the satellite's card. **Credentials and installation** shows its read-only token (48 characters) and encryption password (96 characters). Each field has a copy button. Renaming a satellite keeps both values.
3. For proxy delivery, [configure the proxy and its URL](PROXY_MODE.md#prepare-the-server) before copying the command. For a direct connection, turn **Proxy mode** off. Check that the **API URL** is reachable from the satellite. Pi.Alert suggests an address based on the current browser URL. Adjust the hostname, port or path if needed, for example `https://pialert.example.org/pialert/api/satellite.php`.
4. For a new installation, copy the generated command and run it on the **satellite host**. It passes the token, password, mode and URL to the [Satellite installer](https://github.com/leiweibau/Pi.Alert-Satellite/blob/main/install/pialert_satellite_install.sh). The command contains the password and may remain in your shell history. Keep it out of screenshots, logs and support requests.
5. Enable the required scan methods in `config/satellite.conf` on the satellite.

![Credentials and installation with example values for a direct connection][Preconfig]

For an **existing installation**, copy the individual values to `SATELLITE_TOKEN` and `SATELLITE_PASSWORD` in the satellite's [configuration file](https://github.com/leiweibau/Pi.Alert-Satellite/blob/main/docs/CONFIG_FILE.md). Set `SATELLITE_MASTER_URL` to the API URL and `PROXY_MODE = False` for direct delivery. Changing the mode or URL in the dialog only updates the generated command. Closing the dialog clears its fields.

After the next scan, check **Last Update**, **Version** and **Scan sources**. The red **R** beside the version means the satellite has transmission error notifications enabled. Configure the mail account on the satellite to receive them.

The [default schedule](https://github.com/leiweibau/Pi.Alert-Satellite/blob/main/install/satellite.cron) runs a scan every five minutes and writes its output to `~/pialert_satellite/log/satellite.scan.log`.

## Check the satellite version

Open **Update Check**, select **Check for Updates**, then select **Satellites**. Pi.Alert compares each satellite’s last reported version with the published release. The [satellite update instructions](MAINTENANCE.md#update-satellites) show where to find the command and which hosts need it.

After updating, wait for the next scan and delivery. In [proxy mode](#proxy-delivery), allow time for Pi.Alert to retrieve the report. Verify **Last Update** and **Version** under **Settings → Satellites** before checking again.

## Rename or remove a satellite

Change the name in the card and select the disk icon to save it. Update dashboards that use the satellite name as a [field name in the API response](API-USAGE.md#system-status).

**Before deleting a satellite**, stop its uploads and [back up the database](BACKUP_RESTORE.md). Confirming the trash button removes the satellite and device records whose scan source matches its token. Creating another satellite with the same name generates new credentials. Refresh the proxy configuration after deletion.

<a name="configuration-proxy_mode"></a>

## Proxy delivery

In proxy mode the satellite uploads its encrypted scan to a web server. Pi.Alert retrieves it from the same endpoint. Follow the [proxy setup guide](PROXY_MODE.md) in order.

<a name="preparation-web-server"></a>
<a name="configuration-satellite"></a>
<a name="configuration-pialert"></a>
<a name="http-basic-authentication"></a>

| Step | What to check |
| --- | --- |
| 1 · [Prepare the web server](PROXY_MODE.md#prepare-the-server) | Export the authorized tokens again after adding or deleting a satellite. |
| 2 · [Configure the satellite](PROXY_MODE.md#satellite-upload) | Set the upload URL in the installer or `config/satellite.conf`. |
| 3 · [Configure Pi.Alert](PROXY_MODE.md#pialert-download) | Set the download URL in `config/pialert.conf`. |
| 4 · [HTTP Basic Authentication](PROXY_MODE.md#http-basic-authentication) | If the proxy requires credentials, configure both hosts. |
| 5 · [Verify delivery](PROXY_MODE.md#verify-delivery) | Check the import time and [diagnose HTTP or JSON errors](PROXY_MODE.md#diagnose-the-exchange). |

[Satellite settings](PIALERT_CONF.md#satellite-configuration) · [Documentation](README.md)

[Config]:          https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/satellite_config.png      "Manage satellites"
[Preconfig]:       https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/satellite_preconfig.png   "Credentials and installation"
[Satellite_Modes]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/Satellite_Modes.png       "Satellite Modes"
