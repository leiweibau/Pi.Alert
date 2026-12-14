# Unabhängige Qualitätsabnahme: jQuery 4.0.0 / DataTables 2.3.8

Stand: 26. September 2026

## Urteil

Die Migration ist für die geprüfte Chromium-Umgebung abgenommen. Der besonders
wichtige Ablauf für gespeicherte Gerätefilter wurde in einer isolierten SQLite-
Kopie mit echten Speichervorgängen und Neuladen geprüft. Die produktive
Filtertabelle blieb bei ihren zwei ursprünglichen Datensätzen.

## Befunde und Behebung

Die unabhängige Filterprüfung fand einen Fehler in der Suche: Die Wake-on-LAN-
Aktionsspalte 17 verwendete `data: null` und war in DataTables 2 zunächst
durchsuchbar. Dadurch gelangte die gesamte Datenzeile in den globalen Suchindex;
ein in `reserve_b` ausgeschlossener Owner-Wert erzeugte trotzdem einen Treffer.
Die Spalte ist nun ausdrücklich `searchable: false`. Anschließend lieferte der
gespeicherte Filter nach dem Neuladen nur den erwarteten Treffer aus der
zugelassenen Name-Spalte.

## Unabhängig geprüfte Nachweise

| Prüfung | Ergebnis |
| --- | --- |
| Kombinierte Browserabnahme ohne jQuery Migrate: DataTables, Checkboxen, Coloris und FullCalendar | 118/118 bestanden |
| DataTables auf zwölf Seiten nach dem Suchindex-Fix erneut geprüft | 36/36 bestanden |
| Diagnose mit jQuery Migrate 4.0.2 in einer isolierten Kopie | 36/36 bestanden, keine Migrate-Warnung auf zwölf Seiten |
| Filter: Eingabe, Dialogwert einschließlich Leerwert, Gruppierung, Speichern, Sidebar, Neuladen, Spaltenmaske | Bestanden |
| Filter: Unicode/Sonderzeichen in URL und mobile Karte | Bestanden |
| Zwei Filter mit gleichem Suchbegriff: CSRF-POST mit ID 202 | Nur ID 202 gelöscht; ID 201 blieb erhalten |
| Neue Asset-Hashes, Archiv der Altassets und Rückfallsicherung | Alle Manifeste gültig; Rückfall 36/36 Dateien |
| Syntax der betroffenen PHP- und JavaScript-Dateien | Bestanden |

Die offiziellen jQuery- und DataTables-Bundles wurden unabhängig erneut bezogen
und bytegenau mit den lokalen Dateien verglichen. Unter `front/` gibt es keine
aktive Einbindung der alten jQuery- oder DataTables-Versionen. Die alten Dateien
liegen mit gültigem Manifest unter `_archive/` und zusätzlich in der
Rückfallsicherung.

Die Browserprotokolle stehen unter
`_workspace/tests/adminlte4/jquery4-datatables238/root-review/`. Die gezielte
Filterprüfung und ihre Einschränkungen stehen unter
`_workspace/tests/adminlte4/jquery4-datatables238/filters/RESULTS.md`.
Die Wiederherstellungsanweisung steht unter
`_workspace/rollback/jquery4-datatables238-pre-migration/RESTORE.md`.

## Grenzen

Die Filterprüfung musste wegen sporadischer Chromium/CDP-Abbrüche in kurze
Browserabschnitte und einen separaten echten HTTP-Löschvorgang geteilt werden.
Firefox und WebKit/Safari waren in dieser Umgebung nicht installiert. Es gab
keine Schreibzugriffe auf die produktive Datenbank.
