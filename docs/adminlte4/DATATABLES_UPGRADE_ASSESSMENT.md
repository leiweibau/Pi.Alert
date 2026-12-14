# Bewertung neuerer DataTables-Versionen

Stand: 26. September 2026. Aktiver Stand ist DataTables 1.10.25 mit dem
Bootstrap-5-Adapter derselben Version.

## Verfügbare Zielstände

- [DataTables 2.3.8](https://cdn.datatables.net/2.3.8/) ist ein ausgereifter
  stabiler Zielstand. Der [Leitfaden für 1.10 → 2](https://datatables.net/download/upgrade/core/2.0/upgrade)
  beschreibt Änderungen an Assetnamen, Tabellensteuerung und Sortierfolge.
- [DataTables 3.1.1](https://cdn.datatables.net/3.1.1/) ist der aktuelle stabile
  Zielstand und wurde am 22. September 2026 veröffentlicht. Version 3 benötigt
  intern kein jQuery mehr, bietet die jQuery-Aufrufweise bei vorhandenem
  jQuery aber weiterhin an. Der [Leitfaden für 2 → 3](https://datatables.net/download/upgrade/core/3.0/upgrade)
  nennt unter anderem Änderungen an Selektoren und Callback-Kontext.

Beide Versionen liefern einen passenden Bootstrap-5-Adapter und dessen CSS.
Core, Adapter und CSS müssen gemeinsam versioniert werden. Das übrige Frontend
benötigt derzeit weiterhin jQuery; ein Wechsel auf DataTables 3 entfernt diese
Anwendungsabhängigkeit allein noch nicht.

## Isolierte Browserprobe

Die offiziellen Core-, Bootstrap-5-JS- und Bootstrap-5-CSS-Dateien der beiden
Versionen wurden in getrennte Kopien der jQuery-4.0.0-Testfixture eingesetzt.
Der aktive Arbeitsbaum blieb bei DataTables 1.10.25 und jQuery 3.6.2.

| Version | Ergebnis | Geprüft |
| --- | --- | --- |
| 2.3.8 | 36/36 erfolgreich | Zwölf Seiten, Tabelleninitialisierung, Sortierung, Suche, Seitenlänge, Servicedialog; keine unbehandelten JS-Fehler |
| 3.1.1 | 36/36 erfolgreich | Derselbe Umfang; `$.fn.DataTable(...)` und `this.api()` arbeiteten in den geprüften Tabellen |

Ergebnisdateien liegen unter
[`_workspace/tests/adminlte4/datatables-assessment/`](../../_workspace/tests/adminlte4/datatables-assessment/).
Die Fixture enthielt unter anderem fünf Geräte, drei ICMP-Hosts und zwei
Serviceereignisse. Die Journal-Tabelle war leer. Die Probe deckt nur Chromium
und diese Daten ab.

## Konkrete Anpassungen vor Übernahme

Die bestehende Geräteansicht liest in
[`front/js/devices.js`](../../front/js/devices.js) beim Öffnen des
Filterdialogs die Suche über `#tableDevices_filter input`. In **beiden**
neueren Versionen existiert dieses Element nicht mehr. Die Browserprobe fand
stattdessen `#tableDevices_wrapper .dt-search input`. Ohne Anpassung wird die
aktuelle Suche nicht in den Dialog für einen vordefinierten Filter übernommen.
Die Suche selbst funktioniert in der Probe.

Die Layoutregeln in
[`front/css/pialert-theme-layout.css`](../../front/css/pialert-theme-layout.css)
verwenden `.dataTables_length`, `.dataTables_filter` und `.dataTables_info`.
Die neueren Versionen erzeugen `.dt-length`, `.dt-search` und `.dt-info`.
Diese Regeln müssen umgestellt und in den Themes sowie auf Mobilgeräten
visuell geprüft werden. Der [2.0-Upgrade-Leitfaden](https://datatables.net/download/upgrade/core/2.0/upgrade)
beschreibt zudem eine zusätzliche unsortierte Stufe beim wiederholten Klick
auf Spaltenköpfe; die gewünschte Reihenfolge ist zu entscheiden.

## Empfehlung

Ein DataTables-Upgrade ist **für jQuery 4 nicht erforderlich**: Die vorhandene
Version bestand die jQuery-4-Probe mit 36/36 und erzeugte keine Migrate-Warnung.
Wenn DataTables unabhängig aktualisiert werden soll, ist 2.3.8 der kleinere
Schritt. Version 3.1.1 ist ebenfalls vielversprechend und aktuell stabil,
verlangt wegen des zweiten Hauptversionssprungs aber eine eigene vollständige
Abnahme. Beide Zielstände benötigen die oben genannten Anpassungen.
