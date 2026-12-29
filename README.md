# Pi.Alert

Pi.Alert keeps an eye on your Wi-Fi and LAN and lets you know when something
changes. It discovers devices on your network, tracks their availability, and
provides a web interface for managing everything in one place.

| ![Pi.Alert main screen][main] | ![Pi.Alert main alternate screen][main_alt] |
|-------------------------------|---------------------------------------------|

[Install](#installation) · [First start](docs/FIRST_START_GUIDE.md) · [Documentation](docs/README.md) · [Get help](docs/TROUBLESHOOTING.md)

## What Pi.Alert can do

- Discover devices connected to your Wi-Fi or LAN.
- Notify you when an unknown device appears or a known device goes offline.
- Monitor devices outside the local subnet using ICMP.
- Detect unwanted or foreign DHCP servers.
- Monitor internal and external web services by checking HTTP status, response
  time, and SSL certificate information.
- Alert you when a monitored service becomes unavailable or its status or
  certificate changes.
- Run manual Nmap scans and send Wake-on-LAN commands.
- Show how devices are connected through routers, switches, and other network
  infrastructure.

Need visibility into another network segment? The companion
[Pi.Alert-Satellite](https://github.com/leiweibau/Pi.Alert-Satellite) project
can scan independently and send its results to an existing Pi.Alert instance.

[See how this version compares with the original project](docs/VERSIONCOMPARE.md).

## Scan methods and imports

Pi.Alert can collect device information from several sources:

- **arp-scan** for local network discovery
- **Pi-hole 5 and 6** for DNS and DHCP data
- **FRITZ!Box** for active hosts
- **MikroTik** for DHCP leases
- **UniFi** for client devices
- **OpenWrt** and **AsusWRT** for active hosts
- **pfSense** and **OPNsense** for active hosts, DHCP leases, and ARP tables
- **AdGuard Home** for DHCP leases and hosts detected through recent DNS queries
- **Pi.Alert-Satellite** using arp-scan, Pi-hole 6, MikroTik, UniFi, OpenWrt,
  AsusWRT, pfSense, OPNsense, or AdGuard Home

[Choose a scan method](docs/SCANNING.md) · [Configure imports](docs/IMPORTS.md) · [Connect a satellite](docs/SATELLITES.md)

## How it works

### Backend

The backend is normally started by the operating system's cron service every
five minutes. It runs the configured scans and imports, stores their results,
and sends notifications when relevant changes are detected. It also monitors
manually configured hosts and web services.

Notifications can be delivered through the frontend, email
([setup guide](docs/NOTIFICATION_MAIL.md)),
[Pushsafer](https://www.pushsafer.com/), [Pushover](https://pushover.net/),
ntfy, or [Telegram](docs/NOTIFICATION_TELEGRAM.md) through the Telegram Bot API.

### Web interface

The web interface gives you a central place to:

- review current and historical device information;
- add owners, locations, groups, notes, and other device metadata;
- organize network relationships;
- configure the frontend and edit backend settings;
- view events, reports, journals, and scan results;
- use the API with integrations such as
  [Home Assistant](docs/API-USAGE.md#home-assistant) or
  [Homepage](https://github.com/gethomepage/homepage) ([widget example](docs/API-USAGE.md#homepage)).

The interface is available in all 24 official EU languages (Bulgarian, Croatian,
Czech, Danish, Dutch, English, Estonian, Finnish, French, German, Greek,
Hungarian, Irish, Italian, Latvian, Lithuanian, Maltese, Polish, Portuguese,
Romanian, Slovak, Slovenian, Spanish, and Swedish), as well as Norwegian,
Russian, and Ukrainian. Login protection is enabled during installation with a
randomly generated password. You can change it later with
[`pialert-cli`](docs/PIALERTCLI.md). You can also enable
[two-factor authentication](docs/OTP.md) in the security settings.

Skin-specific [favicons and home-screen icons](docs/ICONS.md) are included.
They can also be linked directly from this repository when iOS refuses to load
icons from an HTTP or self-signed HTTPS installation.

## Installation

Pi.Alert was originally designed for the Raspberry Pi and targets Debian-based
systems using `apt`. Before installing it on DietPi, Ubuntu Server, or another
Debian-based distribution, check the
[distribution notes](docs/LINUX-DISTRIBUTIONS.md).

Run the installer as root:

```bash
sudo bash -c "$(wget -qLO - https://github.com/leiweibau/Pi.Alert/raw/main/install/pialert_install.sh)"
```

Once installation is complete, continue with the
[first-start guide](docs/FIRST_START_GUIDE.md).

### Proxmox LXC

For an LXC installation, take a look at the
[Proxmox VE Helper-Scripts](https://github.com/community-scripts/ProxmoxVE),
originally provided by the now archived
[tteck/Proxmox](https://github.com/tteck/Proxmox) repository. This installation
method uses the Pi.Alert version from this repository after the container has
been created and provides its own update command.

## Updating

Open [Update Check](docs/MAINTENANCE.md#update-check) in the sidebar to read
any release notes saved by the automatic Pi.Alert check. Select **Check for Updates**
to compare installed versions with releases on GitHub. The check includes satellites
and the GeoLite2 country database when their features are enabled. Select a row
for update instructions.

For a standard installation, [back up Pi.Alert](docs/BACKUP_RESTORE.md) and run
the command shown in the **Pi.Alert** row on the server. You can also use this
`wget` command to run the same update script.

```bash
sudo bash -c "$(wget -qLO - https://github.com/leiweibau/Pi.Alert/raw/main/install/pialert_update.sh)"
```

If your installation still uses the previous home-directory layout, follow the
[migration guide](docs/MIGRATION_HOME_TO_OPT.md).

Older releases and their release notes are available from the
[Pi.Alert release archive](https://leiweibau.net/archive/pialert/).

## Documentation

[Browse the complete documentation](docs/README.md) or follow the
[illustrated first start guide](docs/FIRST_START_GUIDE.md).
The **?** button in the header opens the [English offline manual](docs/OFFLINE_MODE.md#local-documentation).
You can also open `front/documentation.html` directly in a browser.

| Set up | Use | Maintain |
| --- | --- | --- |
| [Installation and appearance](docs/README.md#getting-started-and-appearance) | [Devices and monitoring](docs/README.md#devices-and-monitoring) | [Maintenance and security](docs/README.md#maintenance-and-security) |
| [Scans and imports](docs/README.md#scans-and-imports) | [Notifications and integrations](docs/README.md#notifications-and-integrations) | [Help and troubleshooting](docs/README.md#help-and-troubleshooting) |

[Configuration reference](docs/PIALERT_CONF.md) · [Command-line reference](docs/PIALERTCLI.md) · [For contributors](docs/README.md#for-contributors)

## Related projects

- [NetAlertX](https://github.com/jokob-sk/NetAlertX) began as a Pi.Alert fork
  and is now an independent, Docker-based project.
- [pucherot/Pi.Alert](https://github.com/pucherot/Pi.Alert/) is the original,
  currently unmaintained project.

## Support and thanks

If Pi.Alert is useful to you and you would like to support its development:

| GitHub Sponsors | Buy Me a Coffee |
| --- | --- |
| [<img src="https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/githubsponsor.png" height="30" alt="Sponsor on GitHub">](https://github.com/sponsors/leiweibau) | [<img src="https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png" height="30" alt="Buy Me a Coffee">](https://www.buymeacoffee.com/leiweibau) |

Thank you to everyone who sponsors, contributes to, tests, translates, or
otherwise supports the project.

## License

Pi.Alert is released under the [GNU General Public License 3.0](LICENSE.txt).

## Contact

Questions and feedback are welcome at `leiweibau@gmail.com`.

## Credits

Pi.Alert also uses or has benefited from the following projects and services:

- [Loading animation](https://commons.wikimedia.org/wiki/File:Loading_Animation.gif)
- [Adobe Fonts](https://github.com/adobe-fonts/source-sans)
- [Bootstrap Icons](https://github.com/twbs/icons)
- [Material Design Icons](https://github.com/Pictogrammers)
- [IMGonline seamless texture tool](https://www.imgonline.com.ua/eng/make-seamless-texture.php)
- [DeepL](https://www.deepl.com)
- [ChatGPT](https://chat.openai.com)

[main]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/dark-light-devices.png "Pi.Alert main screen"
[main_alt]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/glass-piano-devices.png "Pi.Alert main alternate screen"
