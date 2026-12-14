# Abnahme: jQuery 4.0.0 und DataTables 2.3.8

Stand: 26. September 2026

## Ergebnis

Die aktive v4-Oberfläche lädt jQuery 4.0.0 sowie DataTables Core und den
Bootstrap-5-Adapter 2.3.8 aus lokalen, versionsbezogenen Pfaden. Alle neun
DataTables-Einstiege verwenden dieselbe Core-, JavaScript- und CSS-Version.
Der produktive Stack enthält jQuery Migrate nicht.

Die Gerätefiltermigration verwendet für den Startfilter die DataTables-2-
Option `search`, liest den aktuellen Dialogwert über `table.search()` und
überschreibt dabei auch mit einer leeren Suche. Die gespeicherte numerische
`reserve_b`-Spaltenmaske und die Spaltenreihenfolge bleiben unverändert.
Sidebar-Links enthalten zusätzlich die Filter-ID; die Oberfläche löscht damit
bei gleichlautenden Suchbegriffen genau einen Datensatz. Alte Aufrufer ohne ID
werden serverseitig weiterhin über `filterstring` unterstützt.

Die unabhängige Filter-QA fand zunächst einen Owner-Treffer trotz
`reserve_b=2`: Die Wake-on-LAN-Aktionsspalte 17 verwendete `data: null` und war
suchbar. DataTables 2 nahm dadurch die gesamte Quelldatenzeile, einschließlich
der ausgeschlossenen Owner-Spalte, ein zweites Mal in den globalen Suchindex
auf. Spalte 17 ist nun wie Aktionsspalte 19 ausdrücklich `searchable: false`.
Der erneute allgemeine DataTables-Lauf bestand danach 36 von 36 Prüfungen; die
numerische Spaltenmaske blieb unverändert.

## Integritäts- und Strukturprüfungen

- Offizielle Laufzeitbundles erneut unabhängig geladen und bytegenau geprüft:
  jQuery `39a546ea…72adaa`, DataTables Core `14003b70…6085de`, Bootstrap-5-JS
  `5adfe8c7…0ddbc`, Bootstrap-5-CSS `38a56c35…401ec`.
- Lokale `SHA256SUMS` für jQuery und DataTables 2.3.8 sowie das separat
  archivierte 3.6.2-/1.10.25-Paket vollständig bestanden.
- Alle zwölf betroffenen PHP-Dateien mit `php -l` sowie Anwendungscode und
  minifizierte JavaScript-Bundles mit `node --check` bestanden.
- Maschinelle Einbindungsprüfung: neun Core-, neun Adapter- und neun CSS-
  Einbindungen; genau eine gemeinsame jQuery-Einbindung. Keine alten aktiven
  1.10.25-/3.6.2-Pfade, `oSearch`, `#tableDevices_filter` oder
  `.dataTables_*`-Anwendungsselektoren gefunden.
- Die Sicherung unter
  `_workspace/rollback/jquery4-datatables238-pre-migration/` wurde vollständig
  mit ihrem 36-Dateien-SHA-256-Manifest verifiziert. Die zwei bestehenden
  Filterdatensätze und ihr Schema liegen dort als isolierte Vergleichskopie.

## Browserabnahme

Die kombinierte isolierte Chromium-153-Abnahme ohne Migrate bestand 118 von
118 Prüfungen:

| Bereich | Ergebnis | Nachweis |
| --- | ---: | --- |
| DataTables auf zwölf Seiten, Suche, Sortierung, Seitenlänge und Dialog | 36/36 | `_workspace/tests/adminlte4/jquery4-datatables238/root-review/datatables/results.json` |
| Native Checkboxen auf Desktop und Mobil | 20/20 | `_workspace/tests/adminlte4/jquery4-datatables238/root-review/checkbox/results.json` |
| Coloris auf vier Seiten, Desktop und Mobil | 42/42 | `_workspace/tests/adminlte4/jquery4-datatables238/root-review/coloris/results.json` |
| FullCalendar Standard und Scheduler | 20/20 | `_workspace/tests/adminlte4/jquery4-datatables238/root-review/calendar/results.json` |

Eine zusätzliche Diagnosekopie mit jQuery Migrate 4.0.2 bestand 36 von 36
DataTables-Prüfungen auf denselben zwölf Seiten und meldete keine
Migrate-Warnung. Anschließend wurde derselbe Umfang ohne Migrate geprüft;
Migrate ist nicht Teil der aktiven Dateien. Die Läufe protokollierten keine
unbehandelten JavaScript-, Console- oder externen Netzwerkanfragen.

Die separate Gerätefilterabnahme gegen eine isolierte SQLite-Kopie bestand
nach dem Spalte-17-Fix ebenfalls. Sie deckte reale Eingabe, leeren Dialogwert,
gruppiertes Speichern und Reload, aktive Sidebar/Gruppe, Owner-Ausschluss,
einen ungegliederten Filter mit Unicode und Sonderzeichen, vorhandene
Filterergebnisse und
die Piano-Mobilkarte ab. Eine echte CSRF-POST-Löschung änderte zwei Filter mit
demselben `filterstring` und den IDs `201,202` auf ausschließlich `201`.
Nachweis: `_workspace/tests/adminlte4/jquery4-datatables238/filters/RESULTS.md`
und `acceptance-summary.json`. Die produktive Datenbank wurde dabei nicht zum
Schreiben geöffnet.

## Grenzen

Die Abnahme schrieb nicht in die produktive Datenbank. Chromium/CDP beendete
sich bei langen Navigationsketten in der Filterfixture intermittierend; deshalb
wurden die vollständigen Filterfälle in kürzeren, unabhängigen Browserstufen
und die Löschung als echter CSRF-HTTP-Schritt ausgeführt. Firefox und
WebKit/Safari stehen in dieser Umgebung nicht zur Verfügung; die Browserabnahme
erfolgte mit Chromium 153 auf Desktop- und Mobilviewport.
