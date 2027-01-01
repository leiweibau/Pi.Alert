# ICMP monitoring

[Documentation](README.md) / [Devices and monitoring](README.md#devices-and-monitoring)

Use ICMP for a host that can answer ping, including a reachable host beyond the local ARP network. This tests reachability from the Pi.Alert host. To check a specific HTTP endpoint, use [Web Services](WEBSERVICES.md).

1. Enable `ICMPSCAN_ACTIVE = True`. Open **ICMP Monitoring → New host**, enter the host IP and a useful name, then save.
2. Open **Details**. Set owner, type and location as needed. Choose **All Events** for changes and **Down Events** for a confirmed loss. Enable a [report channel for devices and ICMP](NOTIFICATIONS.md#choose-a-channel).
3. Let a [main scan](SCANNING.md) complete. Check **Scan Time** and **avg. RTT**. Compare the result with a ping from the Pi.Alert host. A firewall or rate limit can suppress replies even if a service is available.

![ICMP host details](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/desktop-1400x900/standard/icmp-details.png)

### Choose alerts

| Enabled switches | Confirmed outage | First reply after an outage |
|---|---|---|
| **Down Events** | Host Down | No alert |
| **All Events** | Host Events | Host Events |
| Both | Host Down | Host Events |

If several hosts change state in the same scan, Pi.Alert lists each affected
host once in the report. With both switches enabled, a failed host appears
under **Host Down** and a recovered host under **Host Events**.

## Interpret and tune the checks

- `ICMP_ONLINE_TEST` controls the reachability attempts. `ICMP_GET_AVG_RTT` controls the ping count for average round-trip time. More attempts increase scan work.
- **Scan Validation** tolerates consecutive missed scans before an offline decision. With a value of 2, the third miss confirms the outage. A successful response clears the pending count.
- Use **Events** for individual checks, **Presence** for the calendar and **Stats** for availability and response times. Select a period that contains completed checks. A host without samples has no useful average yet.
- **Favorite** and **Archived** help filter the list. Use the pencil for bulk changes, review selected hosts and enable only the fields you intend to change. **MQTT Device** requires the broker settings. [Actions and Tools](TOOLS.md) are available on individual hosts.

[Documentation](README.md) · [ICMP settings](PIALERT_CONF.md#icmp-monitoring-options)
