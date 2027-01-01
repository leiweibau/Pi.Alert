# Query the Pi.Alert API

[Documentation](README.md) / [Notifications and integrations](README.md#notifications-and-integrations)

Use the read-only status endpoint at `https://HOST/pialert/api/`. Keep the trailing slash. The [satellite upload endpoint](SATELLITES.md) has a different purpose and authentication scheme.

The status API is optional and disabled by default (`PIALERT_APIKEY = ''`). Installation and updates do not require or generate a key. Updates preserve an existing key. Web login and TOTP are independent of API authentication.

1. In **Settings → Settings → Security**, choose **Set API-Key** or run `sudo /opt/pialert/back/pialert-cli set_apikey`. This replaces any previous key. Update all clients after rotation.
2. Copy the key from the **Status** card into a protected secret store. Restrict API access to trusted clients. Keep the key exactly as shown, including any spaces.
3. Send an HTTP **POST** with form fields `api-key` and `get`. For `mac-status` also send `mac`. Use URL-encoded or multipart form data. Do not send the key in the URL or a JSON body. Keep TLS certificate verification enabled. For a private CA, configure the client's trust store or use curl's `--cacert`.

To disable the status API, set `PIALERT_APIKEY = ''` in [pialert.conf](PIALERT_CONF.md) and save. This takes effect on the next request. Restoring a configuration backup can reactivate an old key. Update older installations before relying on an empty key to disable access.

[Shell](#shell) · [PHP](#php) · [Status](#system-status) · [Device](#mac-status) · [Lists](#presence-lists) · [Home Assistant](#home-assistant) · [Homepage](#homepage)

## Shell

In Bash, set the URL and read the API key without echoing it. Use the same function for all six requests. Supplying the key on standard input keeps it out of curl's arguments.

```bash
PIALERT_URL='https://pialert.example.org/pialert/api/'
IFS= read -rs -p 'Pi.Alert API key: ' PIALERT_APIKEY
printf '\n'
pialert_query() {
    printf '%s' "$PIALERT_APIKEY" | curl --silent --show-error --fail --max-time 15 \
        --data-urlencode 'api-key@-' --data-urlencode "get=$1" \
        "${@:2}" "$PIALERT_URL"
}
pialert_query system-status
pialert_query mac-status --data-urlencode 'mac=02:00:00:00:00:02'
pialert_query all-online
pialert_query all-offline
pialert_query all-online-icmp
pialert_query all-offline-icmp
unset PIALERT_APIKEY
```

- **HTTP 401** with `{"error":"Unauthorized"}` means the API is disabled, the configured key is missing or invalid, or the submitted key is missing or incorrect. Check that the configuration contains exactly one active `PIALERT_APIKEY` assignment, then check the client's form data.
- **HTTP 405** means the method is unsupported. Send a POST request.
- **HTTP 200** still requires checking the response. An invalid MAC can produce plain text and an unknown action can return an empty body. Parse JSON and check the expected fields. Avoid logging the request or the full response.

## PHP

This example requires PHP with curl. Supply the key through the process environment. Change `get` and add `mac` to the fields for a device lookup.

```php
<?php
$key = getenv('PIALERT_APIKEY');
if ($key === false || trim($key) === '') throw new RuntimeException('API key missing');
$fields = ['api-key' => $key, 'get' => 'system-status'];
$ch = curl_init('https://pialert.example.org/pialert/api/');
curl_setopt_array($ch, [
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => http_build_query($fields),
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 15,
    CURLOPT_FAILONERROR => true,
]);
$body = curl_exec($ch);
if ($body === false) throw new RuntimeException(curl_error($ch));
$status = json_decode($body, true, 512, JSON_THROW_ON_ERROR);
if (!isset($status['Online_Devices'])) throw new RuntimeException('Unexpected response');
echo $status['Online_Devices'], PHP_EOL;
```

## system-status

Counts refer to device records across scan sources, regardless of the grouped display in the browser. `All_Devices` excludes archived entries. Absent records with a Down alert count as `Down_Devices`, other absent records as `Offline_Devices`. `New_Devices` can overlap with any active category. `local` and each satellite name repeat the six counters by source. Replace “Branch Office” with the actual satellite name when consuming the response.

```json
{
  "Scanning": "On", "Last_Scan": "18:00:00",
  "All_Devices": 5, "Online_Devices": 3, "New_Devices": 1,
  "Down_Devices": 1, "Offline_Devices": 1, "Archived_Devices": 1,
  "local": {
    "All_Devices": 5, "Online_Devices": 3, "New_Devices": 1,
    "Down_Devices": 1, "Offline_Devices": 1, "Archived_Devices": 1
  },
  "Branch Office": {
    "All_Devices": 0, "Online_Devices": 0, "New_Devices": 0,
    "Down_Devices": 0, "Offline_Devices": 0, "Archived_Devices": 0
  },
  "All_Devices_ICMP": 3, "Offline_Devices_ICMP": 2,
  "Online_Devices_ICMP": 1, "All_Services": 4
}
```

With no records the counts are zero. `Last_Scan` is the time of day from the latest local history entry. It can be absent until the first entry. ICMP counters likewise depend on ICMP history. `All_Services` counts configured services.

`Scanning` follows the interface language and shows whether scanning is enabled or [paused globally](SCANNING.md). The English values are `On` and `Off`. German uses `An` and `Aus`, Spanish uses `Activado` and `Desactivado`, and French uses `Activé` and `Désactivé`. If your integration compares this text, check the values after an update or a language change. To see whether a scan is currently running, check the scan log.

## mac-status

Use a six-octet MAC. Hyphens are converted to colons and letters to lowercase. A valid but unknown MAC returns JSON `null`. A match returns the full device row, including optional values, for example:

```json
{
  "dev_MAC": "02:00:00:00:00:02", "dev_Name": "Office laptop",
  "dev_Owner": "Alice", "dev_DeviceType": "Laptop", "dev_Vendor": "Example Devices",
  "dev_Favorite": 1, "dev_Group": "Clients", "dev_Comments": "Online client",
  "dev_FirstConnection": "2026-12-10 09:00:00", "dev_LastConnection": "2026-12-23 12:00:00",
  "dev_LastIP": "192.0.2.20", "dev_StaticIP": 0, "dev_ScanCycle": 1,
  "dev_LogEvents": 1, "dev_AlertEvents": 1, "dev_AlertDeviceDown": 0,
  "dev_SkipRepeated": 0, "dev_LastNotification": null,
  "dev_PresentLastScan": 1, "dev_NewDevice": 0, "dev_Location": "Office",
  "dev_Archived": 0, "dev_Infrastructure": "02:00:00:00:00:01",
  "dev_Infrastructure_port": 2, "dev_Model": "Notebook 14", "dev_Serialnumber": null,
  "dev_ConnectionType": "Wi-Fi", "dev_LinkSpeed": "866 Mbit/s",
  "dev_ScanSource": "local", "dev_PresencePage": 1,
  "dev_Scan_Validation": 0, "dev_Scan_Validation_State": 0,
  "dev_MQTTDevice": 0, "dev_MQTTDevice_cleanup": 0, "dev_LogicalDeviceID": null
}
```

Allow for schema additions. `dev_ScanSource` can contain a satellite token. Redact it, device identifiers, names, notes and addresses before sharing examples. `dev_LogicalDeviceID` links an assigned MAC to its [combined device](DEVICE_MANAGEMENT.md). The validation fields hold the configured allowance and its current state. MQTT publication and pending cleanup have separate flags.

## Presence lists

Each query returns an array or `[]` when no rows match. The examples below show one record each. The filters test only presence in the last scan. They can include archived entries and the offline lists include Down entries. Counts can therefore differ from `system-status`.

**all-online**

```json
[{"dev_MAC":"02:00:00:00:00:02","dev_Name":"Office laptop","dev_Vendor":"Example Devices","dev_LastIP":"192.0.2.20","dev_Infrastructure":"02:00:00:00:00:01","dev_Infrastructure_port":2}]
```

**all-offline**

```json
[{"dev_MAC":"02:00:00:00:00:03","dev_Name":"Printer","dev_Vendor":"Example Devices","dev_LastIP":"192.0.2.30","dev_Infrastructure":null,"dev_Infrastructure_port":null}]
```

**all-online-icmp** includes average round-trip time in milliseconds.

```json
[{"icmp_ip":"198.51.100.1","icmp_hostname":"Office router","icmp_avgrtt":12.4}]
```

**all-offline-icmp** omits the latency.

```json
[{"icmp_ip":"198.51.100.2","icmp_hostname":"Printer"}]
```

## Home Assistant

For automatic discovery via a broker, see [MQTT and Home Assistant](NOTIFICATIONS.md#mqtt-and-home-assistant).

First check the response with curl. Adapt the [RESTful Sensor](https://www.home-assistant.io/integrations/sensor.rest/) configuration below to your installation. Add the entry to the existing `sensor` list if present. In `secrets.yaml` define `pialert_form` as the entire quoted form body `'get=system-status&api-key=REPLACE_WITH_URL_ENCODED_KEY'`.

```yaml
sensor:
  - platform: rest
    name: PiAlert Status
    resource: https://pialert.example.org/pialert/api/
    method: POST
    headers:
      Content-Type: application/x-www-form-urlencoded
    payload: !secret pialert_form
    scan_interval: 300
    value_template: "{{ value_json.Online_Devices }}"
    json_attributes:
      - Last_Scan
      - All_Devices
      - Offline_Devices
      - New_Devices
      - Down_Devices
      - local
      - All_Services
```

Check the configuration with Home Assistant, then reload or restart as appropriate. In **Developer Tools → States**, compare the sensor value and its attributes with the API response. Add satellite names exactly as returned if needed. This is a configuration example. Verify it against your Home Assistant version.

![Example German Home Assistant dashboard using Pi.Alert data][pialert_card]

<a id="use-api-call-for-homepage"></a>

## Homepage

Add this [Custom API widget](https://gethomepage.dev/widgets/services/customapi/) to Homepage's `services.yaml`. Replace `pialert.example.org` in all three URLs. If you already have a **Network** group, add the `Pi.Alert` entry to that group.

Set [`HOMEPAGE_VAR_PIALERT_APIKEY`](https://gethomepage.dev/installation/docker/#using-environment-secrets) in the Homepage environment to your Pi.Alert API key. A key generated by Pi.Alert can be used as is. For a custom key, URL-encode the key value before setting the variable.

```yaml
- Network:
    - Pi.Alert:
        href: https://pialert.example.org/pialert/
        icon: https://pialert.example.org/pialert/img/favicons/flat_red_white.png
        widget:
          type: customapi
          url: https://pialert.example.org/pialert/api/
          method: POST
          headers:
            Content-Type: application/x-www-form-urlencoded
          requestBody: "get=system-status&api-key={{HOMEPAGE_VAR_PIALERT_APIKEY}}"
          refreshInterval: 10000
          display: block
          mappings:
            - field: All_Devices
              label: All
              format: number
            - field: Offline_Devices
              label: Offline
              format: number
            - field: Online_Devices
              label: Online
              format: number
            - field: New_Devices
              label: New
              format: number
            - field: All_Devices_ICMP
              label: All ICMP
              format: number
            - field: Offline_Devices_ICMP
              label: Offline ICMP
              format: number
            - field: Online_Devices_ICMP
              label: Online ICMP
              format: number
```

Keep `requestBody` on one line as a quoted string so Homepage sends form fields. A YAML object becomes JSON. If an older widget returns **405 Method Not Allowed**, switch to POST as shown in [Pi.Alert issue #636](https://github.com/leiweibau/Pi.Alert/issues/636#issuecomment-5669617998). Remove any key from the URL and rotate it.

### Block view

With `display: block`, Homepage shows the first four mappings in one row.

![Pi.Alert device counts in a single row][homepage_card_rows]

### List view

Change `display: block` to `display: list` to show all seven counters. If you do not use ICMP monitoring, remove the last three mappings. See [system-status](#system-status) for other available fields.

![Pi.Alert device and ICMP counts in a list][homepage_card_list]

[Documentation](README.md) · [API key management](PIALERTCLI.md#commands)

[pialert_card]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/pialert_card.png
[homepage_card_rows]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/homepage_card_rows.png
[homepage_card_list]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/homepage_card_list.png
