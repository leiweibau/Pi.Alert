# AdminLTE-4-Seite: Systeminformation

Stand: 15. Oktober 2026

## Umfang

`front/systeminfo.php` ist der authentisierte Einstieg für die Systeminformation
im aktiven AdminLTE-4-Frontend. Die Seite verwendet nur den lokalen v4-Asset-Stack.

## Erhaltene Verträge

- Der Einstieg akzeptiert nur `GET`; ohne Anmeldung erfolgt die Weiterleitung
  zur Anmeldeseite.
- `#pageTitle`, `#sys_info_gen_head` und `#resolution` bleiben vorhanden.
  Der Seitentitel wird lokalisiert.
- Die Anzeigen für Client, lokales System, Satelliten, Datenbanken, Cronjobs,
  Datenträger, Netzwerk, laufende Dienste und USB-Geräte bleiben erhalten.
- Die Satellitenabfrage, System-Zeitzonenabfrage und Tabellen-/Zeilenzählung
  verwenden dieselben SQL-Texte, Datenbanken, Tabellen und Auswahlbedingungen
  wie die Altseite. Zugriffe sind auf read-only SQLite-Verbindungen beschränkt.
- `askPialertReboot`, `PialertReboot`, `askPialertShutdown` und
  `PialertShutdown` bleiben global erreichbar. Die bestätigten Aktionen senden
  weiterhin mit `pialertPost` an `php/server/commands.php` und verwenden die
  Aktionsnamen `PialertReboot` beziehungsweise `PialertShutdown`. Dadurch
  bleiben CSRF-Header, Operation-ID und Parallelanforderungsschutz der
  gemeinsamen v4-Browserlogik aktiv.

## Grenzen und Sicherheit

Die Seite zeigt lokale Hostinformationen an und führt dafür nur lesende
Systemabfragen aus. Browserprüfungen dürfen die Bestätigungsdialoge öffnen,
aber die Aktionsbuttons in den Dialogen nicht bestätigen. Weder Reboot noch
Shutdown oder andere schreibende Systemaktionen sind Teil des Seitentests.

Die angezeigten Host-, Session-, Datenbank- und Satellitenwerte werden vor der
HTML-Ausgabe escaped. Die einzige gezielt erzeugte HTML-Struktur innerhalb
eines Wertes ist der lokal erzeugte, URL-kodierte Link zur bestehenden
Gerätedetailseite eines Satelliten.

## Responsive Verhalten

Lange Werte umbrechen, Tabellen erhalten auf schmalen Viewports einen lokalen
horizontalen Scrollbereich, und umfangreiche Datenbank-/Dienstlisten scrollen
innerhalb ihrer Karte. Tabs verwenden ausschließlich die Bootstrap-5-API.

## Lokale Laufzeit-, CPU- und Speicheranzeige

Die lokale Laufzeit wird aus `/proc/uptime` gelesen und in der Kurzform
`1d 12h 38m` angezeigt. Wochen werden in Tage umgerechnet, Einheiten mit dem
Wert null entfallen. Unter einer Minute erscheint `0m`; fehlende Daten werden
lokalisiert als „Unbekannt“ angezeigt.

`front/php/systeminfo-data.php` ermittelt die CPU-Daten unabhängig von der
Seitenausgabe. `lscpu --json` wird mit `LC_ALL=C` gelesen und unterstützt sowohl
flache als auch verschachtelte Ausgaben. CPU-Modellnamen einschließlich der
von `lscpu` aufgelösten ARM-Kennungen haben Vorrang. Ohne `lscpu` werden
`model name` beziehungsweise ARM-Implementer-/Part-Kennungen aus `/proc/cpuinfo`
verwendet. Das Raspberry-Pi-Boardfeld `Model` ist kein CPU-Name.

- Die Zeile „CPU-Kerne“ zeigt die Gesamtzahl physischer Kerne mit dem Takt,
  beispielsweise `4 @ 2900 MHz` oder als Ersatz `4 @ 3600 MHz (max)`. Kerne werden
  anhand unterschiedlicher Sockel-/Kern-Paare gezählt,
  einschließlich offline geschalteter CPUs. Sysfs-Topologie und explizite
  Kernzahlen pro Sockel aus `/proc/cpuinfo` dienen als Ersatzquellen.
- Verfügbare logische CPUs werden nicht separat angezeigt. CPU-Zeitquoten
  werden nicht in eine rechnerische Kernzahl umgerechnet. In VMs und Containern beschreiben
  die Werte die vom System bereitgestellte Sicht auf die CPU-Topologie.
- Der Takt wird beim Seitenaufruf ermittelt. Pro
  CPUFreq-Richtlinie wird `cpuinfo_cur_freq` bevorzugt, ersatzweise
  `scaling_cur_freq`. Letzteres ist der vom Treiber gemeldete Wert und kann
  je nach Treiber dem zuletzt angeforderten Takt entsprechen. Sind keine
  gültigen Sysfs-Messwerte verfügbar, wird `cpu MHz` aus `/proc/cpuinfo` genutzt.
  Erst wenn auch dort kein aktueller Wert vorliegt, zeigt die Zeile die Werte
  aus `scaling_max_freq`, gekennzeichnet durch den Zusatz `(max)`.
  Mehrere Taktraten werden als arithmetischer Mittelwert auf ganze MHz gerundet
  ausgegeben, beispielsweise `2900 MHz` für `2899` und `2901 MHz`. Wiederholte
  Werte unterschiedlicher CPUs beziehungsweise Richtlinien fließen jeweils
  in den Mittelwert ein. Aktuelle Werte und Obergrenzen werden nicht gemischt.
  Fehlende Daten erscheinen als „Unbekannt“.
- Die Kernelarchitektur stammt aus `php_uname('m')`, nicht aus der
  Debian-Paketarchitektur. Der aus `/proc/meminfo` berechnete Speicherwert
  wird korrekt mit GiB beschriftet.

Die Satellitenfelder stammen weiterhin aus den vom Satelliten gemeldeten Daten.

Die CPU-Regressionstests laufen mit
`php _workspace/tests/php/test_systeminfo_cpu.php`: 38 Prüfungen für x86, ARM,
SMT, mehrere Sockel, offline CPUs, CPU-Affinität, unterschiedliche Taktgrenzen
und fehlende Daten sowie die Quellenpriorität für den aktuellen Takt und den
Rückfall auf die Obergrenze und die Mittelwertbildung. PHP-Syntax und Sprachschlüssel aller 15 Sprachen wurden
geprüft. Die lokale Anzeige wurde in der synthetischen Installation bei
1440 × 1000 und 390 × 844 mit Chromium geprüft: N150, vier physische Kerne,
3600 MHz Obergrenze, x86_64 und 2 GiB Speicher.
Kein horizontales Überlaufen, keine JavaScript-/HTTP-Fehler oder PHP-Warnungen.

## Prüfergebnis der ursprünglichen Migration

Die Seite wurde in einer eigenen Kopie der synthetischen Installation mit
Chromium 153 bei 1440 × 1000 und 390 × 844 geprüft. In beiden Ansichten waren
`#sys_info_gen_head`, Shell, Tabs, Auflösungsanzeige und die vier globalen
Aktionsfunktionen vorhanden. Der Tools-Datenbanktab sowie beide
Bestätigungsdialoge funktionierten. Es gab kein horizontales Überlaufen und
keine HTTP-, Netzwerk-, Console- oder JavaScriptfehler. Während des gesamten
Laufs ging kein Request an `commands.php`; keine Systemaktion wurde ausgelöst.
PHP- und JavaScript-Syntaxprüfungen waren erfolgreich.
