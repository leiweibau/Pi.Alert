# Two-factor authentication for the Pi.Alert web interface

[Documentation](README.md) / [Maintenance and security](README.md#maintenance-and-security)

The second factor applies to the shared web login for this installation.
It does not change API authentication.

**Lost access to your authenticator app?** Go to [Recover access](#recover-access).

## Before you enable TOTP

With time-based one-time passwords (TOTP) enabled, you sign in to the web
interface with your Pi.Alert password and a code from an authenticator app.

- Enable [web password protection](PIALERT_CONF.md) and check that you know
  the current password.
- Verify that you can open an administrative shell on the Pi.Alert host, either
  locally or over SSH. This is the only way to reset TOTP. There is no
  reset button on the login page and no recovery code to enter in the browser.
- Check that the host and the device running the app keep accurate time.

If **Enable TOTP** is unavailable, check the login setting first. Set a private password with [pialert-cli](PIALERTCLI.md) before enabling protection.

![Security controls before password protection is enabled](https://raw.githubusercontent.com/leiweibau/Pi.Alert/assets/guide/totp.png)

## Set up the authenticator app

1. Sign in over HTTPS. Open **Settings and Maintenance → Settings → Security**
   and select **Enable TOTP** below the login control.
2. Scan the locally generated QR code or enter the displayed key in your
   authenticator app. Keep both private. Anyone with the key can generate
   the same codes. Cancel and reopen setup if the five-minute window expires.
3. Enter your current password and the six-digit code. Confirm with **Enable TOTP**.
   Successful verification activates TOTP, signs out all sessions and revokes
   remembered logins. The key is no longer displayed.
4. Sign in with your password and wait for a fresh code. If you choose
   **Remember me**, the browser can restore your session for seven days
   after both checks succeed. Use this option only on a trusted device.

Pi.Alert stores the key and replay protection in `config/.auth/totp.sqlite`
outside the web root. The web service account needs write access to
`config/` during setup. Keep the directory private. The file is excluded
from configuration and database downloads and the updater's backup archive.
Restoring a configuration or database on this host does not reset TOTP.
When migrating to a new host, transfer the private directory securely with
its permissions or enroll a new authenticator before allowing access.

## Check the journal

Open **Journal** after signing in again. Look for **TOTP enabled** at the enrollment time. Failed verification and reset have separate entries. If you did not initiate a change, restrict access to the installation and investigate from a trusted host. Keep QR codes, setup keys and recovery data private.

## If Pi.Alert rejects a code

Check that you selected the entry for the correct Pi.Alert installation.
Check time synchronization on both devices, then wait for a fresh code.
Each code can be used only once. See [RFC 6238, section 5.2](https://www.rfc-editor.org/rfc/rfc6238.html#section-5.2).

## Recover access

If you lose access to the app, you need an administrative shell on the Pi.Alert host.

1. For the standard installation, run `sudo /opt/pialert/back/pialert-cli reset_otp`.
2. The reset removes the enrolled TOTP secret, signs out existing sessions,
   revokes remembered logins and records the reset in the journal. Your
   password and the web password protection setting stay unchanged.
3. With web password protection enabled, sign in with your existing password.
   [Set up the authenticator app](#set-up-the-authenticator-app) again using
   the new QR code. The old entry will no longer work.

If you have no administrative shell access, contact the administrator of the
Pi.Alert host.

## How login commands affect TOTP

| Command | Effect on TOTP |
| --- | --- |
| `set_password` or `set_autopassword` | Changes the password and keeps the enrolled authenticator. |
| `unset_login` | Disables the web login entirely. Anyone who can reach the interface can open it. The TOTP secret is retained. |
| `set_login` | Restores password protection and requires a code again if TOTP was enrolled. |
| `reset_otp` | Removes the enrolled authenticator. Only an administrator using the CLI can perform this reset. |

With TOTP enrolled, disabling the login requires the CLI. Keep password
protection enabled during recovery. Switching it off and on keeps the same
authenticator.

Codes use SHA-1 and 30-second intervals. Pi.Alert accepts a clock difference of
one interval in either direction and rejects previously used intervals.
Five consecutive failed checks block verification for five minutes across
all browsers. If the login expires, enter the password again.

[Documentation](README.md)
