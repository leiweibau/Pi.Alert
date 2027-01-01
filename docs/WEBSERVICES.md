# Web service monitoring

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

[Interpret results](#interpret-results) · [Choose alerts](#choose-alerts) · [URLs and redirects](#web-service-target-handling) · [Diagnose failures](#history-and-failure-diagnostics)

Enable `SCAN_WEBSERVICES = True`. Open **Web Services → New service** and enter a complete URL such as `https://app.example.test/`. Choose a tag, optionally associate a device, select the desired alerts and save. Use an endpoint Pi.Alert is authorized to check. A local service works in [offline mode](OFFLINE_MODE.md).

![New service dialog](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/wsm_addURL_2.png)

Saving can take a moment because the first check runs during the request. A valid target that cannot be reached can still be saved with status 0. For a rejected URL, check [target and redirect handling](#web-service-target-handling). Avoid credentials and sensitive query parameters in monitored URLs.

## Interpret results

With the [installed schedule](SCANNING.md), periodic checks run every ten minutes. The monitor can try a target up to three times. For a dual-stack host it prefers IPv4 and can fall back to IPv6. Check the **Web Services** log for DNS, transport, TLS and redirect errors.

| Overview | Meaning | Example |
| --- | --- | --- |
| HTTP Code 2xx | Successful HTTP response | 200 or 204 |
| Warning | A response outside the success range | 301, 404 or 503 |
| Down | No usable response. Code 0 or the internal latency marker `99999999` | Timeout |

**Web Services - Events** shows changes across services. Open a service to review its individual **Events** and **Stats**. The latency tooltip rounds to three decimal places. The no-response marker is not a measured time. The location display requires a local [GeoLite2 country database](MAINTENANCE.md#update-geolite2). The resolved IP may belong to a proxy.

![Service change journal](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/wsm_servicejournal.png)

## Choose alerts

| Switch | When a notification is selected |
| --- | --- |
| All Events | A tracked change such as a different status code, destination IP, certificate information or recovery. |
| Down Events | The transition into no response. A change from HTTP 200 to HTTP 503 produces a warning and does not trigger this switch alone. |
| Up | Recovery from code 0 to HTTP 200. A recovery to 204 is successful in the overview but does not meet the Up condition. |

Enable a [web service reporting channel](NOTIFICATIONS.md#choose-a-channel) as well. If you need a report for 503 or recovery to 204, enable **All Events**.

When several switches match the same check, Pi.Alert lists it once. For example, with all three switches enabled, a transition from HTTP 200 to no response appears under **Services Down**. A subsequent HTTP 200 appears under **Services Up**. Other changes, such as a transition from HTTP 200 to 503, appear under **Services Events**.

Email and push messages hide URL query values. Use the service tag to distinguish endpoints that differ only by their query parameters. Local reports keep the full URL so you can open the service details. Check for private values before sharing a report.

Edit the tag, device, note and alert settings on **Details**. **Close** becomes **Cancel** when an edit is pending. **Cancel** discards the edits. After a successful **Save**, the button returns to **Close**. Review the saved state before leaving.

## Web service target handling

The web service monitor supports internal and external HTTP and HTTPS URLs without a separate network allowlist. Private IPv4 networks, loopback, link-local addresses, private IPv6 networks, `.local` names, single-label hostnames and public Internet services can therefore be monitored directly.

Every URL is structurally validated before use. Credentials in URLs, fragments, control characters, ambiguous numeric IPv4 forms, invalid ports and invalid percent encoding are rejected. Commas in a path or query remain valid.

### DNS and redirects

DNS is resolved before connecting and connections are pinned to the validated addresses. For dual-stack host names, Pi.Alert tries IPv4 addresses first and uses IPv6 as a fallback; IPv6-only services and explicit IPv6 URL literals remain supported. Resolver order is retained within each address family. If one address cannot establish a connection, the next validated address is tried within the shared total time limit. The same validation and DNS resolution are repeated for every redirect. Up to ten redirects are followed within a fixed total time limit, and repeated URL/cookie states are reported as redirect loops instead of being confused with a longer valid redirect chain. Known cloud metadata addresses remain blocked. Response bodies are not downloaded by the monitor.

Redirect cookies are held only in memory for the duration of one service check. Standard domain, path, and Secure-cookie rules apply, and cookie count, value size, and the resulting request header are bounded. Cookie values are neither logged nor stored. This allows local services that set a short-lived state cookie before redirecting to their final page to be monitored without creating a persistent browser-like session.

### First check and certificate data

When a new service is saved, Pi.Alert immediately performs one synchronous check with the same hardened transport used by the periodic monitor. The initial HTTP status, latency and resolved target address are stored with the service. An unreachable target is still stored with status `0` and the offline latency marker so it can recover during a later periodic scan.

For HTTPS services, the certificate subject, issuer, validity start and validity end are captured from the final pinned TLS connection and stored during the initial insert. Self-signed and otherwise privately issued certificates are supported; the monitor records their metadata but does not require a trusted CA chain. The initial SSL change flag is `0`, because no previous certificate exists for comparison. HTTP services use empty SSL fields.

### History and failure diagnostics

The monitor stores the configured URL, final HTTP status, first status in a redirect chain, redirect count or failure note, total response latency, selected target IP, scan time, and HTTPS certificate metadata. Status, latency, IP, and certificate changes continue to feed the service history, journal, and notification workflow. Redirect diagnostics contain only bounded per-hop status, host/path, and target-IP information; URL query values and cookie values are redacted. Response bodies, form data, and persistent session data are not collected.

Failures are classified as invalid URL, DNS resolution failure, connection failure, TLS failure, network-policy block, redirect loop, or redirect-limit exhaustion. Only a network-policy violation is described as blocked. A valid but currently unreachable service can still be saved with status `0` and will be checked again by the periodic monitor.

[Documentation](README.md) · [ICMP monitoring](ICMP_MONITORING.md)
