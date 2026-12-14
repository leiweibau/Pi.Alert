# Abnahme: iCheck entfernt

Stand: 26. September 2026.

## Umsetzung

- Aktive iCheck-CSS- und Skript-Einbindungen in `front/icmpmonitor.php` und `front/php/devices-page.php` entfernt.
- ICMP-Initialisierung mit `.iCheck(...)` aus `front/js/icmpmonitor.js` entfernt.
- Die drei ICMP-Checkboxen verwenden weiterhin Bootstrap `form-check` und native Eingaben. Eigene Klassen und CSS in `front/css/icmpmonitor.css` färben Favorit orange, Ereignisse blau und Ausfälle rot, jeweils einschließlich Fokuszustand.
- Überflüssige Farbklasse am Gerätefilter entfernt.
- Bibliothek nach `_archive/icheck-1.0.3-2026-09-26/` verschoben; vorherige Anwendungsdateien unter `_workspace/rollback/icheck-pre-removal/` gesichert.
- Cache-Suffix in `front/php/bootstrap.php` erhöht.

## Qualitätssicherung

Die isolierte Fixture unter `/tmp/pialert-coloris025-root/` verwendet Testdaten, eine lokale PHP-Laufzeit und Chromium. Der Browserlauf in `_workspace/tests/adminlte4/icheck-removal/browser.mjs` erreichte **19/19 erfolgreiche Prüfungen**. Er umfasst Desktop (1440 px, hell) und Mobil (390 px, dunkel): tatsächliche Label-Klicks, farbige Checked-Zustände, Leertaste, übergebene Werte und Formular-Reset. Weiter geprüft: ICMP-Sammelauswahl und deren Aktivierungsfelder, Checkbox im Gerätefilter, fehlende iCheck-Netzwerkanfragen, keine unbehandelten JavaScriptfehler und keine externen Anfragen. Screenshots wurden visuell geprüft.

Die Formularspeicherung wurde mit einem abgefangenen `pialertPost` geprüft; dieser Lauf schreibt keine neuen Hosts in die Datenbank. PHP-Lint für vier geänderte PHP-Dateien und `node --check` für die JS-Datei waren erfolgreich.

Ergebnis: **angenommen**. jQuery bleibt derzeit auf 3.6.2. Die Entfernung beseitigt den im jQuery-4-Machbarkeitstest nachgewiesenen iCheck-Fehler; sie ersetzt keine vollständige jQuery-4-Abnahme.
