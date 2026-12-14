# AdminLTE-4-Kernassets

Stand: 13. Oktober 2026

## Gepinnte Versionen

Die neue Oberfläche verwendet ausschließlich lokal ausgelieferte, exakt
versionierte Dateien. Zur Laufzeit gibt es keine CDN- oder Node.js-Abhängigkeit.

| Paket | Version | Offizielle Herkunft | Lizenz |
| --- | --- | --- | --- |
| AdminLTE | 4.10.1 | offizieller Release-Tarball `https://github.com/ColorlibHQ/AdminLTE/releases/download/v4.10.1/admin-lte-4.10.1.tgz`; Upstream-Release `https://github.com/ColorlibHQ/AdminLTE/releases/tag/v4.10.1` | MIT; lokaler Lizenztext: `front/lib/adminlte-4.10.1/LICENSE` |
| Bootstrap | 5.3.8 | npm `bootstrap@5.3.8`, Tarball `https://registry.npmjs.org/bootstrap/-/bootstrap-5.3.8.tgz`; Upstream-Release `https://github.com/twbs/bootstrap/releases/tag/v5.3.8` | MIT; lokaler Lizenztext: `front/lib/bootstrap-5.3.8/LICENSE` |
| Popper Core (im Bootstrap-Bundle eingebettet) | 2.11.8 | npm `@popperjs/core@2.11.8`, Tarball `https://registry.npmjs.org/@popperjs/core/-/core-2.11.8.tgz`; Upstream `https://github.com/popperjs/popper-core` | MIT; lokaler Lizenztext: `front/lib/bootstrap-5.3.8/LICENSE.popperjs-core` |
| jQuery | 4.0.0 | offizielles vollständiges Browserbundle `https://code.jquery.com/jquery-4.0.0.min.js`; Upstream-Tag `https://github.com/jquery/jquery/tree/4.0.0` | MIT; lokaler Lizenztext: `front/lib/jquery-4.0.0/LICENSE.txt` |

AdminLTE 4.10.1 deklariert Bootstrap `^5.3.8` als Peer-Abhängigkeit. Der
`package-lock.json` des offiziellen Tags `v4.10.1` löst Bootstrap exakt auf 5.3.8
und Popper Core exakt auf 2.11.8 auf; seine SHA-256-Prüfsumme ist
`0cdd91ce6be91ed43db5eee64a5910a98c969fdc860b3b823d8433a5893f31bf`.
Deshalb ist 5.3.8 der konkrete, getestete Bootstrap-Patchstand für diese
Integration. Das verwendete Bootstrap-Bundle enthält Popper; ein separates
Popper-Script ist nicht nötig.

## Installierte Laufzeitdateien

| Datei | Bytes | SHA-256 |
| --- | ---: | --- |
| `front/lib/adminlte-4.10.1/css/adminlte.min.css` | 312804 | `e88edfeeaa558a89ccec83965d1264b21aa9a703df0867154f016881ec728485` |
| `front/lib/adminlte-4.10.1/css/adminlte-colors.min.css` | 52354 | `978068094b8f1287b93a35dc4ad18a531d9b8bd480e900238b3b461b96ab83f6` |
| `front/lib/adminlte-4.10.1/js/adminlte.min.js` | 27782 | `d9fd83fe3eea0e8fcaa9bbdcddd1c589ef1f6f05fd7f11f7aa80db876d61a833` |
| `front/lib/bootstrap-5.3.8/js/bootstrap.bundle.min.js` | 80448 | `c6f670216aedd2c61ec83102f7e40c1c44114eecd7f37b2edc332757390c386a` |
| `front/lib/adminlte-4.10.1/LICENSE` | 1082 | `9e8b0d4e7ce8c13e67a2373d5094910c263fd95b1e49bdf45dc2a9813be5996b` |
| `front/lib/bootstrap-5.3.8/LICENSE` | 1093 | `4620c84ad5ce8602ff65640ed6b7c8b78ebb9e036584f0ebc1ccc88206a4bb51` |
| `front/lib/bootstrap-5.3.8/LICENSE.popperjs-core` | 1082 | `bf67e2c9b7974543bb18ced3a0b37f53729aaff953b442dd89a3adaf90fd93e8` |
| `front/lib/jquery-4.0.0/jquery.min.js` | 78748 | `39a546ea9ad97f8bfaf5d3e0e8f8556adb415e470e59007ada9759dce472adaa` |
| `front/lib/jquery-4.0.0/LICENSE.txt` | 1097 | `d4db9ebe6f29f5168eac45ad713f055623ac5d0dcd5ba92da23d650ae012020d` |

Die AdminLTE-Dateien stammen aus dem offiziellen Release-Tarball 4.10.1.
Aus den drei minifizierten Dateien wurden ausschließlich die Verweise auf nicht
mitgelieferte Source Maps entfernt; der CSS-/JavaScript-Code ist unverändert.
Dateibanner und MIT-Lizenz bleiben erhalten. Die optionale Farbdatei stammt aus
demselben Paket und aktiviert die zusätzlichen Farbnamen für Header/Sidebar.
Die Tabelle oben enthält die Prüfsummen der tatsächlich installierten Dateien.

Der Release-Tarball wurde gegen die ebenfalls veröffentlichten `SHA256SUMS`
geprüft: `5a086b99d78657290e54235f2c02972486e9cc4be3db339ca2a2f7bb34b590ae`.
Am Prüftag führte npm noch 4.10.0 als `latest`; deshalb wurde 4.10.1 ausdrücklich
vom offiziellen GitHub-Release bezogen. Die fertigen Assets benötigen keinen
Node.js-Build. Die strengeren `devEngines` des Quellprojekts betreffen nur
einen eigenen Build aus den Quellen.

Die npm-Tarballs wurden vor der Übernahme gegen die Registry-Metadaten geprüft:

| Paket | npm-SHA-1 (`dist.shasum`) | npm-SHA-512 (`dist.integrity`, Base64) |
| --- | --- | --- |
| Bootstrap 5.3.8 | `6401a10057a22752d21f4e19055508980656aeed` | `HP1SZDqaLDPwsNiqRqi5NcP0SSXciX2s9E+RyqJIIqGo+vJeN5AJVM98CXmW/Wux0nQ5L7jeWUdplCEf0Ee+tg==` |
| Popper Core 2.11.8 | `6b79032e760a0899cd4204710beede972a3a185f` | `P1st0aksCrn9sGZhp8GMYwBnQsbvAWsZAX44oXNNvLHGqAOcoVxmjZiohstwQ7SqKnbR47akdNi+uleWD8+g6A==` |

## Einbindung und Duplikatvermeidung

`adminlte.min.css` ist kein reines Theme-Delta. Sein Upstream-SCSS importiert
Bootstrap Root, Reboot, Grid, Formulare, Buttons, Navigation und alle weiteren
Bootstrap-Komponenten, bevor die AdminLTE-Regeln folgen. Der ausgelieferte Build
enthält diese Regeln nachweislich. Daher darf eine v4-Seite **nicht zusätzlich**
`bootstrap.min.css` laden. Unter `front/lib/bootstrap-5.3.8/` wurde folglich
bewusst keine zweite Bootstrap-CSS-Kopie installiert.

Empfohlene Reihenfolge:

1. `lib/adminlte-4.10.1/css/adminlte.min.css`
2. `lib/adminlte-4.10.1/css/adminlte-colors.min.css`
3. vorhandene, für Pi.Alert benötigte Plugin-/Anwendungs-CSS
4. `lib/jquery-4.0.0/jquery.min.js`, solange der Anwendungscode jQuery noch
   benötigt
5. benötigte jQuery-Plugins, jeweils nur einmal
6. `lib/bootstrap-5.3.8/js/bootstrap.bundle.min.js`
7. `lib/adminlte-4.10.1/js/adminlte.min.js`
8. v4-Anwendungs- und Seiten-JavaScript

AdminLTE 4 selbst benötigt kein jQuery. jQuery bleibt in dieser Phase nur wegen
des vorhandenen Pi.Alert-Codes und seiner Plugins erhalten und darf pro Dokument
nur einmal geladen werden. Eingebunden ist die lokale Version 4.0.0.
Bootstrap-3-CSS/-JavaScript und AdminLTE-2-Dateien dürfen in einem
v4-Dokument nicht vorkommen.

Die Kommentare zu optionalen Source Maps sind aus den lokalen AdminLTE-Dateien
entfernt. Source Maps sind keine Laufzeitabhängigkeit und wurden nicht installiert;
damit bleibt der produktive Satz klein und enthält keine ungenutzten Varianten,
Demo-Bilder, Dokumentationsstile, RTL-Dubletten oder ESM-Dubletten.

## Reproduzierbare Prüfung

```sh
sha256sum \
  front/lib/adminlte-4.10.1/css/adminlte.min.css \
  front/lib/adminlte-4.10.1/css/adminlte-colors.min.css \
  front/lib/adminlte-4.10.1/js/adminlte.min.js \
  front/lib/bootstrap-5.3.8/js/bootstrap.bundle.min.js \
  front/lib/adminlte-4.10.1/LICENSE \
  front/lib/bootstrap-5.3.8/LICENSE \
  front/lib/bootstrap-5.3.8/LICENSE.popperjs-core \
  front/lib/jquery-4.0.0/jquery.min.js \
  front/lib/jquery-4.0.0/LICENSE.txt
```

Zusätzlich sind bei einer Versionsänderung erneut Release-/Paketmetadaten, Tarball-
Integrität, Dateibanner, `peerDependencies.bootstrap`, Lizenz und die importierten
Bootstrap-Komponenten im AdminLTE-SCSS zu prüfen. Ein Bereich wie `^5.3.8` ist
kein ausreichender Produktions-Pin; die ausgelieferte Patchversion bleibt exakt.

## Prüfung des Upgrades auf 4.10.1

Der Austausch wurde vor der Übernahme in einer isolierten Installation mit
synthetischen Daten geprüft: je 120 Chromium-Fälle mit 4.9.1 und 4.10.1,
ohne JavaScript- oder HTTP-Fehler. Enthalten waren elf Seiten bei 1440 und
390 Pixeln sowie Geräteübersicht und Gerätezuordnung bei 820 Pixeln, jeweils
mit Standard hell/dunkel, Glas, Piano und Console. Die Prüfungen umfassen
Sidebar, Benutzermenü, Modal, Zuordnungs-Dropdowns und Tabellenköpfe.

Nach der Umstellung der Dateipfade bestanden weitere 19 Chromium-Fälle:
Login und sieben Anwendungsseiten auf Desktop/Mobil sowie Gerätezuordnung
in Glas, Piano und Console. Dabei lag die alte AdminLTE-Version außerhalb
des Test-Webroots; alle AdminLTE-Requests verwendeten erfolgreich 4.10.1.
Es traten keine JavaScript- oder HTTP-Fehler auf. PHP-/JavaScript-Syntax und
die neun dokumentierten Asset-Prüfsummen wurden ebenfalls geprüft.

Funktionale Anpassungen am Pi.Alert-Code waren nicht erforderlich. Die neuen
Dateipfade in `front/php/shell.php` und `front/index.php` vermeiden alte
Browser-Cache-Einträge. Bestehende eigene Styles bleiben nach den
AdminLTE-Dateien eingebunden. In dunklen Themes werden einige umrandete
Buttons durch die neuen Upstream-Kontrastfarben heller.

Die ungenutzten Laufzeitdateien von AdminLTE 4.9.1 wurden am 14. Oktober 2026
aus `front/lib/` entfernt. Die aktiven Seiten und Testfixtures verwenden
weiterhin ausschließlich AdminLTE 4.10.1.

## Abgrenzung: weitere Bibliotheken

Dieses Upgrade betrifft nur die AdminLTE-Laufzeitdateien. FullCalendar und
FullCalendar Scheduler 6.1.21, DataTables sowie die übrigen lokalen Bibliotheken
werden separat eingebunden. Die aktualisierten Demo-Abhängigkeiten des
AdminLTE-Releases werden nicht zusätzlich installiert.
