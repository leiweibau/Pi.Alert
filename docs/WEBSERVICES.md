# Web service monitoring

Enable `SCAN_WEBSERVICES = True`. Open **Web Services → New service** and enter a complete URL such as `https://app.example.test/`. Choose a tag, optionally associate a device, select the desired alerts and save. Use an endpoint Pi.Alert is authorized to check. A local service works in [offline mode](OFFLINE_MODE.md).

![New service dialog](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/wsm_addURL_2.png)

Saving can take a moment because the first check runs during the request. A valid target that cannot be reached can still be saved with status 0. For a rejected URL, check [target and redirect handling](PIALERT_CONF.md#web-service-target-handling). Avoid credentials and sensitive query parameters in monitored URLs.

## Interpret results

With the [installed schedule](SCANNING.md), periodic checks run every ten minutes. The monitor can try a target up to three times. For a dual-stack host it prefers IPv4 and can fall back to IPv6. Check the **Web Services** log for DNS, transport, TLS and redirect errors.

| Overview | Meaning | Example |
| --- | --- | --- |
| HTTP Code 2xx | Successful HTTP response | 200 or 204 |
| Warning | A response outside the success range | 301, 404 or 503 |
| Down | No usable response. Code 0 or the internal latency marker `99999999` | Timeout |

**Web Services - Events** shows changes across services. Open a service to review its individual **Events** and **Stats**. The latency tooltip rounds to three decimal places. The no-response marker is not a measured time. The location display requires a local GeoLite2 country database. The resolved IP may belong to a proxy.

![Service change journal](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/wsm_servicejournal.png)

## Choose alerts

| Switch | When a notification is selected |
| --- | --- |
| All Events | A tracked change such as a different status code, destination IP, certificate information or recovery. |
| Down Events | The transition into no response. A change from HTTP 200 to HTTP 503 produces a warning and does not trigger this switch alone. |
| Up | Recovery from code 0 to HTTP 200. A recovery to 204 is successful in the overview but does not meet the Up condition. |

Enable a [web service reporting channel](NOTIFICATIONS.md) as well. If you need a report for 503 or recovery to 204, enable **All Events**.

Edit the tag, device, note and alert settings on **Details**. **Close** becomes **Cancel** when an edit is pending. **Cancel** discards the edits. After a successful **Save**, the button returns to **Close**. Review the saved state before leaving.

[Documentation](README.md) · [ICMP monitoring](ICMP_MONITORING.md)
