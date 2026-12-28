# Import devices from other sources

[Documentation](README.md) / [Scans and imports](README.md#scans-and-imports)

Use an import when a router or DNS server can see clients that the [local ARP scan](SCANNING.md#choose-a-network) misses. For a remote site, you can also [run a satellite](SATELLITES.md) on a host connected to that network.

Choose the source for setup instructions. The last column opens the corresponding settings in `pialert.conf`.

| Source | What Pi.Alert reads | Settings |
| --- | --- | --- |
| [Pi-hole DNS](#pi-hole-dns) | Client list and DNS activity | [`PIHOLE_*` and `PIHOLE6_*`](PIALERT_CONF.md#pi-hole-configuration) |
| [Pi-hole DHCP](#pi-hole-dhcp) | Lease data for name resolution | [`DHCP_*`](PIALERT_CONF.md#pi-hole-configuration) |
| [AdGuard Home](#adguard-home) | Leases and recent DNS queries | [`ADGUARD_*`](PIALERT_CONF.md#adguard-configuration) |
| [FRITZ!Box](#fritzbox) | Active hosts, including guest Wi-Fi | [`FRITZBOX_*`](PIALERT_CONF.md#fritzbox-configuration) |
| [MikroTik](#mikrotik) | Active hosts from the DHCP server | [`MIKROTIK_*`](PIALERT_CONF.md#mikrotik-configuration) |
| [UniFi](#unifi) | Active clients from the controller | [`UNIFI_*`](PIALERT_CONF.md#unifi-configuration) |
| [OpenWrt](#openwrt) | Active hosts via JSON-RPC | [`OPENWRT_*`](PIALERT_CONF.md#openwrt-configuration) |
| [AsusWRT](#asuswrt) | Active hosts from the router | [`ASUSWRT_*`](PIALERT_CONF.md#asus-configuration) |
| [pfSense](#pfsense) | ARP entries and DHCP leases | [`PFSENSE_*`](PIALERT_CONF.md#pfsense-configuration) |
| [OPNsense](#opnsense) | ARP entries, interfaces and active DHCP backends | [`OPNSENSE_*`](PIALERT_CONF.md#opnsense-configuration) |

## Enable and verify an import

1. Choose one client you can identify in the source. Note its MAC, IP and latest activity. A DHCP lease or a recent DNS query can remain visible after the client disconnects.
2. Open **Settings → Edit Pi.Alert Config**. Edit the existing entries for one source and save. Check the [password format](PIALERT_CONF.md#passwords-the-same-text-in-the-web-editor-and-the-shell) before pasting credentials.
3. Reload **Settings** and check the matching switch under **Imports**. Enable it if necessary. [If all switches appear off](TROUBLESHOOTING.md#imports-appear-disabled-despite-true-in-pialertconf), check the saved configuration before changing other sources.
4. After the [next main scan](SCANNING.md), open **Settings → Log viewer → Scan**. Check the source, client count and errors. Compare the entry under **Devices** with the client you noted. A successful configuration check cannot confirm a remote login.

## DNS and DHCP

### Pi-hole DNS

[Client and lease settings](PIALERT_CONF.md#pi-hole-configuration) · [Upgrading to Pi-hole 6](TROUBLESHOOTING.md#after-a-pi-hole-5-to-6-upgrade) · [URL and JSON errors](TROUBLESHOOTING.md#pi-hole-6-url-or-json-errors-during-a-scan)

For the client list, set `PIHOLE_ACTIVE = True` and select `PIHOLE_VERSION`. You can enable the [DHCP lease import](#pi-hole-dhcp) separately. The client list and recent query activity can differ from ARP results. A retained client can reappear after deletion in Pi.Alert.

- **Version 5** reads the local FTL database at `PIHOLE_DB`, usually `/etc/pihole/pihole-FTL.db`. Grant the scan account read access.
- **Version 6** uses the API. Supply `PIHOLE6_PASSWORD`, the base URL and a suitable limit for the number of clients. Use a trusted network because Pi.Alert skips certificate verification. Keep a reverse proxy's base path. Omit the browser's `/admin` suffix and the API's `/api` suffix.

```python
PIHOLE_ACTIVE = True
PIHOLE_VERSION = 6
PIHOLE6_URL = 'https://192.168.10.4'
PIHOLE6_API_MAXCLIENTS = 200
```

A trailing `/admin` is stripped for the request and a notice appears in the scan log. Edit the saved URL to stop that notice.

### Pi-hole DHCP

[Lease settings](PIALERT_CONF.md#pi-hole-configuration) · [Pi-hole 6 API connection](#pi-hole-dns)

`DHCP_ACTIVE` enables the separate lease import for name resolution. Version 5 reads `DHCP_LEASES`, normally `/etc/pihole/dhcp.leases`. Version 6 uses the same API credentials as the client import. `DHCP_INCL_SELF_TO_LEASES` can add Pi-hole's own interfaces to the version 6 lease data. A valid lease can outlast an active connection.

### AdGuard Home

[AdGuard Home settings](PIALERT_CONF.md#adguard-configuration)

Set `ADGUARD_ACTIVE`, `ADGUARD_IP` (host only), `ADGUARD_PORT`, `ADGUARD_USER` and `ADGUARD_PASSWORD`. `ADGUARD_SSL` determines the first protocol tried. A failed login can cause a retry over the other protocol on the same port, including plain HTTP. Restrict access to a trusted network.

Pi.Alert compares lease information with recent queries. Check `ADGUARD_QUERY_MINUTES` and `ADGUARD_QUERY_LIMIT` if an active client is missing on a busy server. `ADGUARD_ACTIVITY_MINUTES` controls how long activity is retained.

## Routers and controllers

### FRITZ!Box

[FRITZ!Box settings](PIALERT_CONF.md#fritzbox-configuration)

Set up a username and password on the FRITZ!Box. You can create a separate account for Pi.Alert. The import queries active hosts on both the standard and guest Wi-Fi, including devices without an IP address such as FRITZ!Powerline adapters.

### MikroTik

[MikroTik settings](PIALERT_CONF.md#mikrotik-configuration)

Enter the router username and password. Pi.Alert reads active hosts from the DHCP server.

### UniFi

[UniFi settings](PIALERT_CONF.md#unifi-configuration)

Enter the controller username and password to import active hosts. Select the API for your controller in `UNIFI_API`.

### OpenWrt

[OpenWrt settings](PIALERT_CONF.md#openwrt-configuration)

Install the [JSON-RPC package](https://github.com/openwrt/luci/wiki/JsonRpcHowTo) (`luci-mod-rpc`) on the OpenWrt router. Enter a username and password to import active hosts.

`OPENWRT_SSL = True` makes Pi.Alert connect through HTTPS on `OPENWRT_PORT`.
Self-signed certificates are supported, but the certificate chain, validity and
host name are deliberately not verified. The connection is therefore encrypted
but is not protected against an active man-in-the-middle attack.

If the HTTPS attempt fails because of a TLS, connection or timeout error,
Pi.Alert retries once through unencrypted HTTP on port 80. Authentication,
token, HTTP 404 and JSON-RPC errors do not trigger this downgrade. Be aware that
the HTTP fallback transmits the OpenWrt user name, password and imported data
without encryption. Set `OPENWRT_SSL = False` to use HTTP directly on the
configured `OPENWRT_PORT`, for example when a permanently HTTP-only router would
otherwise incur the HTTPS timeout during every scan.

New installations default to HTTPS on port 443. During an update, existing
installations without these settings receive `OPENWRT_SSL = False` and
`OPENWRT_PORT = 80`, preserving the transport behavior used before these
settings were introduced.

### AsusWRT

[AsusWRT settings](PIALERT_CONF.md#asus-configuration)

Enter the router username and password to import active hosts. Set `ASUSWRT_SSL` to match the router's HTTP or HTTPS interface.

## Firewalls

### pfSense

[pfSense settings](PIALERT_CONF.md#pfsense-configuration)

Configure a dedicated API key with access to the [pfSense REST API](https://pfrest.org/). Set the host, port, TLS preference and `PFSENSE_APIKEY` in Pi.Alert. Check `PFSENSE_EXCLUDE_INT` before enabling the importer. The ARP table can include devices without a DHCP lease and devices on external interfaces. WAN is excluded by default. Inspect the cache and other imports before changing how long the firewall keeps ARP entries.

### OPNsense

[Connection settings](PIALERT_CONF.md#opnsense-configuration) · [Set up permissions](#custom-least-privilege-acl) · [Check delayed offline detection](#check-delayed-offline-detection)

Pi.Alert requires an API key and API secret for this function. Create a dedicated,
non-administrator user in the OPNsense GUI under `System → Access → Users`, then
use the API key action for that user. Do not reuse an API key belonging to a
normal administrator account.

Pi.Alert reads the ARP table, the interface configuration and the interface name
mapping. The latter two requests are required to identify OPNsense's own
interfaces and to apply `OPNSENSE_EXCLUDE_INT` to interface names such as `WAN`,
`GUEST` or `IoT`. Pi.Alert automatically checks the ISC DHCPv4, Dnsmasq and Kea
service status and reads leases from all confirmed active IPv4 DHCP backends.
Dnsmasq additionally needs an IPv4 DHCP range; Kea needs DHCPv4 enabled.
No additional Pi.Alert configuration parameter is required.

If DHCP activity cannot be determined, Pi.Alert continues with valid ARP data
and logs the restriction. Existing device information is preserved when DHCP
metadata is unavailable. A failed or invalid ARP request suspends device
evaluation for that cycle, including results from other device importers.
Existing device presence remains unchanged. Independent ICMP and web service
checks continue on their normal schedule; the next regular scan retries.

The standard OPNsense privileges do not provide a dedicated permission for every
required interface endpoint. Granting `All pages` makes the integration work,
but also gives the API user access to unrelated and potentially write-capable
API endpoints. A dedicated custom ACL is therefore recommended.

#### Custom least-privilege ACL

OPNsense does not provide a GUI for importing custom ACL files. Log in to the
OPNsense firewall through SSH or its local console and create this file:

```text
/usr/local/opnsense/mvc/app/models/OPNsense/PiAlert/ACL/ACL.xml
```

Create the parent directories if they do not exist, then store the following
content in `ACL.xml`:

```xml
<acl>
    <page-pialert-network-inventory>
        <name>Pi.Alert: Network inventory</name>
        <description>Read-only network inventory access for Pi.Alert</description>
        <patterns>
            <!-- ARP and interface information -->
            <pattern>api/diagnostics/interface/get_arp*</pattern>
            <pattern>api/diagnostics/interface/search_arp*</pattern>
            <pattern>api/diagnostics/interface/get_interface_config*</pattern>
            <pattern>api/diagnostics/interface/get_interface_names*</pattern>

            <!-- ISC DHCPv4 -->
            <pattern>api/dhcpv4/service/status*</pattern>
            <pattern>api/dhcpv4/leases/search_lease*</pattern>

            <!-- Dnsmasq DHCP -->
            <pattern>api/dnsmasq/service/status*</pattern>
            <pattern>api/dnsmasq/settings/get</pattern>
            <pattern>api/dnsmasq/leases/search*</pattern>

            <!-- Kea DHCPv4 -->
            <pattern>api/kea/service/status*</pattern>
            <pattern>api/kea/dhcpv4/get</pattern>
            <pattern>api/kea/leases4/search*</pattern>
        </patterns>
    </page-pialert-network-inventory>
</acl>
```

After installing the file, open `System → Access → Users`, edit the dedicated
Pi.Alert API user and add `Pi.Alert: Network inventory` under `Effective
Privileges`. The privilege can alternatively be assigned to a dedicated group
under `System → Access → Groups`. Remove `All pages` and all other permissions
which are not needed by that account. Log out and back in if an existing session
does not immediately reflect the new privilege.

The ACL grants reads of ARP, interfaces, service status, DHCP settings and leases.
The settings reads determine whether Dnsmasq serves IPv4 DHCP and whether Kea's
IPv4 service is enabled. They can expose DHCP configuration to this dedicated
API user; they do not grant configuration changes, service control or lease
deletion. Exact `settings/get` and `dhcpv4/get` patterns avoid granting unrelated
configuration endpoints.

Update an existing custom ACL with these read endpoints to enable reliable DHCP
detection. With an older ACL, Pi.Alert can use the existing `search_arp` permission
when `get_arp` is unavailable or forbidden. Truncated search results are rejected.
Missing DHCP status/settings permissions result in ARP-only operation with a log
message. HTTP authentication failures, timeouts and invalid ARP data suspend the
device evaluation. They are handled separately from empty ARP tables.

The custom ACL is not managed by the OPNsense package system. Keep a separate
backup and verify that the file is still present after OPNsense upgrades.

#### Check delayed offline detection

The OPNsense ARP cache affects how long an inactive host can appear present. Inspect its entries and expiry first. Also review other enabled imports and Pi.Alert scan validation. Changes to ARP cache settings on the firewall affect the entire network.

DHCP leases from confirmed active backends are matched to ARP entries by both
MAC and IP. A valid lease alone does not confirm presence. Expired ARP entries
do not confirm presence; permanent entries remain supported. A successful empty
ARP table supplies no ARP presence, so devices without confirmation from another
source can become Offline/Down under the existing rules.

After a VLAN change, an old lease for the same MAC cannot keep the old IP online.
If several IPs still have valid ARP entries, Pi.Alert keeps its previously selected
IP when it is among them, otherwise selecting the numerically smallest IP.
The inspected APIs expose cache validity, not a reliable last-seen timestamp.
Lease expiry and remaining ARP lifetime are not used to rank competing IPs.
Only one OPNsense entry per MAC reaches the device scan, and other scan sources
retain their existing priority.

ARP devices without DHCP leases are also imported. `WAN` remains excluded by
default, with the existing exception for OPNsense's own interface MACs. The
legacy DHCP, Dnsmasq and Kea integration paths remain available according to API
capabilities.

[Back to the source list](#import-devices-from-other-sources) · [No devices after a scan](TROUBLESHOOTING.md#no-devices-after-a-scan) · [Return to the first start guide](guide/003.md) · [Documentation](README.md)
