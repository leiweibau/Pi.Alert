## Satellites

### The satellite can operate in 1 of 2 different modes

![Satellite Modes][Satellite_Modes]

### Standard Configuration

If you activate the satellite option, a new "Satellites" tab will appear on the settings page. The following steps are necessary to use a satellite that 
works in "Standard" or "Direct" mode.

![Config MainScreen][Config] 

1. Create a new satellite by specifying a name and clicking on the green " floppy disk" symbol
2. The new satellite will now be displayed under this input field. A 48-character token and a 96-character password have been generated for the name. It is not possible to change these two fields.
3. These two fields are required for the satellite configuration file and must be entered there.
4. The URL of Pi.Alert must also be entered in the satellite (e.g. 'http://pialert.lan/pialert/api/satellite.php'). Instead of "pialert.lan", the correct name of the device running Pi.Alert must be entered here. An IP address can also be entered. It is only important that the URL can actually be called up directly from the satellite. If this is not possible, the satellite can also work in "PROXY_MODE".
5. As soon as the satellite is installed and configured, it starts transmitting its scan results and Pi.Alert can process them.

The red “R” next to the version indicates that notification of transmission errors is activated for this satellite. This requires the storage of mail account data in the satellite's configuration file.

The satellite scan is performed every 5 minutes and the log file is located in the "pialert-satellite" folder under "/log/satellite.scan.log"

### Configuration PROXY_MODE

If it is not possible for the satellite to access the Pi.Alert URL directly, for example because you do not want to set up port forwarding on the router 
or because firewall rules prevent this, there is another option for data transmission.

To do this, the "PROXY_MODE" option must be set to "True" for the satellite. However, this makes it necessary to run the API on another web server that 
can be called by both the satellite and Pi.Alert. 

#### Preparation (web server)
To install the API on a web server, follow [these](PROXY_MODE.md) instructions

#### Configuration (satellite)
In the configuration file of the satellite ("config/satellite.conf"), the variable "PROXY_MODE" must be set to "True". The URL of the proxy is entered
as the value for the variable "SATELLITE_MASTER_URL" according to the example above.

#### Configuration (Pi.Alert)

```
# Satellite Configuration
# -----------------------
SATELLITES_ACTIVE = True
SATELLITE_PROXY_MODE = True
SATELLITE_PROXY_URL = 'https://example.com/pialert_proxy/api/satellite.php'
```
In Pi.Alert's configuration file ("config/pialert.conf"), the variable "SATELLITE_PROXY_MODE" must be set to "True". The full URL of the proxy endpoint is entered
as the value for the variable "SATELLITE_PROXY_URL" according to your environment.

#### HTTP Basic Authentication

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
HTTP 401 and 403 are logged as denied proxy access; their response bodies are
not saved as scan data. Use an HTTPS endpoint for Basic Auth. Pi.Alert's proxy
download currently disables TLS certificate verification.

[Back](https://github.com/leiweibau/Pi.Alert)

[Config]:          https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/satellite_config.png      "Config MainScreen"
[Satellite_Modes]: https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/Satellite_Modes.png       "Satellite Modes"
