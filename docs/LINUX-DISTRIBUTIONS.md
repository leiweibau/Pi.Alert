# Installation on Debian-based systems

[Documentation](README.md) / [Getting started and appearance](README.md#getting-started-and-appearance)

The standard [installer](../install/pialert_install.sh) uses `/opt/pialert` and serves `/pialert/` through lighttpd. Check for an existing installation, occupied web ports and a customized web root before proceeding. Use [migration](MIGRATION_HOME_TO_OPT.md) for a home-directory install and [updating](../README.md#updating) for an existing installation under `/opt`.

## DietPi and existing Pi-hole installations

Keep a working Pi-hole installation. Record its current addresses, web ports and any reverse proxy settings. Check the running services with `systemctl status pihole-FTL lighttpd` and `sudo ss -ltnp`. A missing service on a fresh host is expected.

If the installer detects a running Pi-hole 6, it asks to move Pi-hole HTTP to port 8080. Declining stops installation. Accepting changes the FTL web listeners, including HTTPS on 443, and restarts FTL. Check custom listeners and other applications first. When asked about the default website, consider any existing site at the web root.

Afterwards, check both `http://HOST/pialert/` and `http://HOST:8080/admin/` from the trusted network. For the Pi-hole 6 import, enter the reachable **base** address such as `http://HOST:8080` in `PIHOLE6_URL`. Prefer a working HTTPS endpoint when available. See [Pi-hole connection errors](TROUBLESHOOTING.md#pi-hole-6-url-or-json-errors-during-a-scan).

If host power controls fail, check whether the host permits them and inspect `systemctl status systemd-logind`. A container or a deliberately restricted system may delegate these controls to the host administrator.

## Ubuntu Server

On Ubuntu Server, for example 24.04 LTS, the package manager may pause after “Scanning linux images…”. Review the prompt and pending service restarts in the installation terminal before continuing.

![Package installation prompt on Ubuntu Server](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/install_hints_linuxdist.png)

Use `timedatectl status` to inspect the system clock. `tzselect` helps identify a zone name. Set `SYSTEM_TIMEZONE` in [pialert.conf](PIALERT_CONF.md) separately, then compare the system and PHP zones on **System information**.

[Documentation](README.md) · [First sign-in](FIRST_START_GUIDE.md)
