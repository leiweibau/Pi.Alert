# Migrationsplan: jQuery 4.0.0 und DataTables 2.3.8

Stand: 26. September 2026. Dies ist ein Umsetzungsplan; die produktiven
Bibliotheken werden durch dieses Dokument nicht geändert.

## Ziel und Ausgangslage

| Komponente | Aktiv | Ziel |
| --- | --- | --- |
| jQuery Core | 3.6.2 | 4.0.0, vollständiges Browserbundle |
| DataTables Core | 1.10.25 | 2.3.8 |
| DataTables Bootstrap-5-Integration | 1.10.25 | 2.3.8, JS und CSS derselben Version |
| jQuery Migrate | nicht aktiv | 4.0.2 nur zur Diagnose in der Testkopie; vor der Abnahme entfernen |

Die [offizielle jQuery-Versionsliste](https://releases.jquery.com/jquery/) führt
4.0.0 als veröffentlichtes 4.x-Bundle. Die gewünschte 4.0.2 war nicht
veröffentlicht; das Ziel wurde deshalb vom Auftraggeber auf 4.0.0 geändert.
Die [DataTables-2.3.8-Dateien](https://cdn.datatables.net/2.3.8/) sind
offiziell verfügbar. Beide Zielversionen wurden zusammen in einer isolierten
Chromium-Kopie bereits auf zwölf Seiten getestet: 36/36 Grundprüfungen
bestanden. Die [jQuery-4-Bewertung](JQUERY_4_MIGRATION_ASSESSMENT.md) und die
[DataTables-Bewertung](DATATABLES_UPGRADE_ASSESSMENT.md) dokumentieren Umfang
und Grenzen dieser Vorprüfung.

**Abnahmekriterium mit Vorrang:** Manuell angelegte Gerätefilter müssen nach
Speichern, Neuladen und erneutem Aufruf über die Sidebar denselben Suchbegriff
und dieselbe Spaltenauswahl anwenden. Alle vorhandenen Datensätze der Tabelle
`Devices_table_filter` bleiben erhalten.

## 1. Ausgangszustand sichern

1. Alle aktiven jQuery- und DataTables-Einbindungen erfassen. Der gemeinsame
   jQuery-Einstieg liegt in `front/php/shell.php`. Die DataTables-Core-,
   Bootstrap-5-JS- und Bootstrap-5-CSS-Pfade liegen in neun PHP-Einstiegen:
   `front/dashboard.php`, `front/php/devices-page.php`, `front/devicesEvents.php`,
   `front/icmpmonitor.php`, `front/icmpmonitorDetails.php`, `front/journal.php`,
   `front/serviceDetails.php`, `front/services.php` und
   `front/deviceDetails.php`. Die Liste vor dem Edit erneut maschinell aus
   den aktiven PHP-Dateien erzeugen.
2. Die aktuell eingebundenen Assets, betroffenen PHP-/JS-/CSS-Dateien und
   Dokumente in einem lokalen Rollback-Verzeichnis mit SHA-256-Manifest sichern.
   Die alte Version bis zur Abnahme nicht löschen.
3. Für die Filterprüfung eine **isolierte** SQLite-Kopie anlegen. Schema,
   Datensatzanzahl und die Werte `id`, `filtername`, `filterstring`, `reserve_b`
   und `reserve_c` aus `Devices_table_filter` dort erhalten. Vorhandene
   Gruppierungen und Filter mit gleicher Zeichenfolge berücksichtigen.
4. Mit dem bisherigen Stack für jeden vorhandenen Filter die Ergebnis-MACs,
   den aktiven Sidebar-Link, die Suchfeldeingabe und die mobile Kartenansicht
   als Vergleichsbasis erfassen. Die Produktivdatenbank wird nicht verändert.

## 2. Versionierte Assets einführen

1. Das vollständige offizielle jQuery-4.0.0-Browserbundle lokal unter einem
   neuen versionsbezogenen Pfad ablegen. Der Slim-Build scheidet wegen
   vorhandener Ajax- und Deferred-Nutzung aus.
2. DataTables 2.3.8 als `dataTables.min.js` sowie
   `dataTables.bootstrap5.min.js` und `dataTables.bootstrap5.min.css` aus
   demselben offiziellen Release lokal ablegen. Core und Bootstrap-5-Adapter
   nicht mit Dateien aus 1.10.25 mischen.
3. Herkunft, Version, Lizenz und SHA-256-Werte dokumentieren. Im Browser die
   tatsächlich geladenen Versionen (`jQuery.fn.jquery`,
   `$.fn.dataTable.version`) und die Reihenfolge jQuery → DataTables Core →
   Bootstrap-5-Adapter → Anwendungscode prüfen. Keine CDN-Anfrage zur Laufzeit.
4. Die PHP-Assetpfade und den Cache-Suffix in `front/php/bootstrap.php`
   gemeinsam aktualisieren. Mit einer Suche nach aktiven Einbindungen
   ausschließen, dass eine Seite beide DataTables-Generationen oder jQuery 3
   und 4 parallel lädt.

## 3. Anwendungscode und Darstellung anpassen

1. In `front/js/devices.js` die Übernahme des aktuellen Suchbegriffs beim
   Öffnen des Dialogs von `#tableDevices_filter input` lösen. Diese alte ID
   existiert unter DataTables 2.3.8 nicht. Stattdessen den aktiven globalen
   Suchbegriff über `table.search()` lesen und in `#txtFilterString` setzen.
   Den Fall einer leeren Suche ausdrücklich behandeln, damit ein zuvor im
   Dialog stehender Begriff nicht versehentlich erneut gespeichert wird.
2. Den beim Öffnen eines Sidebar-Links übergebenen Wert
   `config.predefinedFilter` als anfängliche globale Suche mit der
   dokumentierten DataTables-2-Option `search: { search: ... }` setzen.
   Die neue Tabelleninstanz muss den Suchbegriff anzeigen und bereits beim
   ersten Zeichnen anwenden. Vergleich mit dem alten `oSearch.sSearch`-Verhalten.
3. Die bestehende Zuordnung von `reserve_b` zu numerischen Spaltenindizes
   unverändert halten. `front/php/ui-settings.php` definiert die Geräte-Spalten,
   `front/php/devices-page.php` liest `filter_fields`, `front/js/devices.js`
   setzt ausgewählte Indizes auf `searchable: false`, und
   `front/php/server/devices.php` speichert diese Indizes. Ein Umbau der
   JSON-Zeilenfolge oder der Indexbedeutung benötigt eine eigene
   Datenmigration für gespeicherte Filter und gehört nicht in einen bloßen
   Bibliothekstausch.
4. Die alten Selektoren `.dataTables_length`, `.dataTables_filter` und
   `.dataTables_info` in `front/css/pialert-theme-layout.css` auf die von
   DataTables 2 erzeugten `.dt-length`, `.dt-search` und `.dt-info` umstellen.
   Die Layoutregeln in `front/css/journal.css` und
   `front/css/devices-events.css` anhand der tatsächlichen neuen
   Bootstrap-5-Struktur überprüfen und bei Bedarf anpassen.
5. Alle Tabellen auf das neue `deferRender: true`-Standardverhalten prüfen.
   Die mobilen Gerätekarten verwenden API-Daten der aktuellen Seite und
   sollten damit unabhängig von nicht gerenderten Tabellenzeilen bleiben;
   dies im Browser bestätigen. Sichtbare Zeilen, Klickaktionen und
   `devicesList`-Cookie müssen nach Suche, Seitenwechsel und Sortierung
   stimmen.
6. Die neue Sortierfolge (aufsteigend → absteigend → unsortiert) mit dem
   bestehenden Verhalten und gespeicherten UI-Vorgaben vergleichen. Falls die
   bisherige Zweierfolge beibehalten werden soll, die dokumentierte
   `DataTable.defaults.column.orderSequence` vor der Initialisierung setzen.

Die geänderten Klassen, die neue Standard-Sortierfolge und die neue
`deferRender`-Vorgabe stehen im
[offiziellen DataTables-2-Upgrade-Leitfaden](https://datatables.net/download/upgrade/core/2.0/upgrade).
Die DataTables-API
[`search()`](https://datatables.net/reference/api/search%28%29) liest den
aktuellen globalen Suchbegriff; sie durchsucht nur als `searchable` markierte
Spalten. Die Option
[`search`](https://datatables.net/reference/option/search) setzt den
Anfangsbegriff.

## 4. Sidebar-Filter als Ende-zu-Ende-Prüfung

Die folgenden Fälle mit echten Browseraktionen und einer isolierten
Datenbank prüfen, jeweils auf Desktop und Mobil:

| Fall | Erwartetes Ergebnis |
| --- | --- |
| Manuell nach einem vorhandenen Gerät suchen und Filterdialog öffnen | `txtFilterString` enthält exakt die aktive Suche. |
| Suche leeren und Dialog erneut öffnen | Feld ist leer; alter Dialogwert wird nicht wiederverwendet. |
| Name, Begriff, Gruppe und ausgewählte Suchspalten speichern | POST erfolgreich; genau der beabsichtigte Datensatz mit korrekten `filterstring`, `reserve_b`, `reserve_c` in `Devices_table_filter`. |
| Nach dem automatischen Neuladen | Sidebar-Link sichtbar, korrekt gruppiert und URL-kodiert. |
| Link aufrufen und Browser neu laden | Link ist aktiv, Gruppe geöffnet, Suchbegriff im DataTables-Suchfeld sichtbar; die erwarteten Geräte-MACs erscheinen. |
| Begriff kommt nur in einer ausgeschlossenen Spalte vor | Dieses Gerät erscheint nicht. Derselbe Begriff in einer erlaubten Spalte findet das Gerät. |
| Sortierung, Seitenlänge, Statuswechsel und mobile Karten | Filter bleibt wirksam; Tabelle, Karten und Navigations-Cookie entsprechen denselben Treffern. |
| Gruppierter und ungegliederter Filter; Sonderzeichen/Unicode | Sidebar-Link, Suche und Spaltenmaske funktionieren nach Reload. |
| Filter löschen | Betroffener Datensatz und Sidebar-Link verschwinden nach Reload; andere Filter bleiben erhalten. |

Zusätzlich alle **bereits vorhandenen** gespeicherten Filter gegen die
vorher erfassten Ergebnis-MACs vergleichen. Eine reine Prüfung, ob die
DataTables-Tabelle initialisiert, reicht hier nicht. Der derzeitige
Lösch-Endpunkt verwendet `filterstring` als Schlüssel und kann bei gleichen
Suchbegriffen mehrere Datensätze erfassen. Deshalb einen Fixture-Fall mit
zwei gleichlautenden Filtern prüfen. Falls solche Filter im Bestand vorkommen,
vor dem Rollout eine id-basierte Löschzuordnung ergänzen und separat gegen
Bestehendes testen; keine Datensätze stillschweigend zusammenführen.

## 5. Weitere Funktions- und Browserabnahme

1. Die bestehenden Browserproben für Checkboxen, Coloris, FullCalendar und
   zwölf Seiten auf der **kombinierten** Zielversion erneut ausführen.
2. DataTables mit gefüllten Tabellen auf Dashboard, Geräte, Ereignisse, ICMP,
   Services, Journal und Detailseiten prüfen: Ajax-Laden, Suche, Sortierung,
   Seitenlänge, Spaltenausblendung, Mobilkarten, lokale Zeitstempel,
   Text-Escaping, Aktionsknöpfe und gespeicherte UI-Präferenzen.
3. Reale Schreib- und Reload-Pfade in der isolierten Fixture für Gerätefilter,
   Service, Journal und Einstellungen prüfen. Die bisherigen 36/36-Proben
   waren überwiegend Interaktionstests und ersetzen diese Prüfung nicht.
4. Desktop und Mobil in Chromium, Firefox und WebKit/Safari sowie die
   vorhandenen Themes visuell prüfen. JavaScript-Konsole, lokale Assetpfade
   und unerwartete externe Anfragen erfassen.
5. jQuery Migrate 4.0.2 als unminifizierte **Diagnoseversion** nur in der
   Testkopie zwischen jQuery und weiteren Plugins einbinden. Warnungen
   bearbeiten; anschließend Migrate entfernen und denselben kritischen
   Funktionsumfang ohne Hilfsschicht erneut prüfen.

Der [jQuery-4-Upgrade-Leitfaden](https://jquery.com/upgrade-guide/4.0/)
empfiehlt Migrate für die Diagnose und den anschließenden Test ohne Migrate.

## 6. Freigabe und Rückfall

Freigabe nur, wenn alle aktiven Seiten genau jQuery 4.0.0 und alle
DataTables-Seiten Version 2.3.8 mit passendem Bootstrap-5-Adapter laden,
keine relevanten Migrate- oder
Laufzeitfehler auftreten und **alle gespeicherten Sidebar-Filter unverändert
wiedergegeben werden**. Vergleichswerte und Screenshots als Abnahmebericht
hinterlegen.

Die Umstellung der beiden Bibliotheken und der Filteranpassungen gemeinsam
aktivieren. Bei Fehlschlag die gesicherten Assets, Einbindungen, JS-/CSS-Dateien
und den Cache-Suffix gemeinsam zurücksetzen. Die Datenbankkopie dient dem
Vergleich und der Wiederherstellung, falls für identische Filterbegriffe eine
Löschänderung nötig wird. Die produktive Filtertabelle darf bei einem
Frontend-Rollback nicht durch die Testdaten ersetzt werden.
