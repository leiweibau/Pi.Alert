# DataTables 3.1.2: Umsetzung und technische Abnahme

Stand: 27. September 2026

Pi.Alert lädt DataTables Core 3.1.2 und den Bootstrap-5-Adapter 3.1.2 lokal auf allen neun Tabellen-Seiten. jQuery bleibt 4.0.0. Die zentrale Zweier-Sortierfolge `['asc', 'desc']` wird vor den Seitenskripten gesetzt. Die neun Seiten, `front/php/shell.php`, der Cache-Schlüssel in `front/php/bootstrap.php` und die Abhängigkeitsdokumentation verwenden den neuen Stand. Die Gerätefilter- und Datenbankverträge blieben unverändert.

## Artefakte und Rückfall

Die drei Laufzeitdateien stammen aus der bereits für den Migrationsplan verwendeten isolierten 3.1.2-Kompatibilitätsprobe. Die [offizielle 3.1.2-CDN-Seite](https://cdn.datatables.net/3.1.2/) bestätigt die Version und die entsprechenden Core- und Bootstrap-5-Dateien. Die lokalen Dateien und MIT-Lizenzen sind in `front/lib/datatables/SHA256SUMS` erfasst; `sha256sum -c` besteht. Wegen gesperrter DNS-Auflösung war ein erneuter direkter Bytevergleich mit dem CDN nicht möglich.

Die vollständigen 2.3.8-Artefakte samt `SHA256SUMS` liegen außerhalb des aktiven Webroots unter `_workspace/rollback/datatables238/`. Auch deren Prüfsummenprüfung besteht. Ein Rückfall muss Core, Adapter, CSS, neun Seitenverweise, Shell-Pfadprüfung und Cache-Schlüssel gemeinsam zurücksetzen. Die produktive Datenbank ist dafür nicht zu ändern.

## Testnachweise

| Prüfung | Ergebnis |
| --- | --- |
| PHP-Syntax für elf geänderte PHP-Dateien | bestanden |
| `node --check` für eigenes DataTables-Skript, zwei Vendor-Skripte und beide neuen Browsertreiber | bestanden |
| `sha256sum -c` für aktive 3.1.2- und Rückfall-2.3.8-Artefakte | bestanden |
| Sidebar-Filtertest in synthetischer `/tmp`-Datenbank | bestanden; `filters/results.json` |
| Browser-Smoke mit neun Seiten, vier Themes und 1440/390 px | 72/72 Layoutfälle bestanden |
| Suche, Sortierung, Seitenlänge und Ajax sowie spezielle UI-Pfade | 12/12 Interaktionsfälle bestanden |
| JavaScript-Ausnahmen, HTTP-Fehler, fehlende DataTables-Assets | 0 |
| Suche nach aktiven 2.3.8-Pfaden und entfernten privaten DataTables-APIs | 0 Treffer |

Der vollständige Browserbericht liegt unter `_workspace/tests/adminlte4/datatables312/smoke-results.json` und meldet 84/84 Fälle. Alle neun Seiten meldeten zur Laufzeit `jQuery.fn.dataTable.version === '3.1.2'`, nutzten genau die zwei neuen JavaScript-Dateien und das neue CSS und initialisierten ihre vorgesehenen Tabellen. Der Test prüfte Steuerung, Überlauf und mobile Gerätekarten für Standard, Glas, Piano und Console. Die Bootstrap-Integration nutzt weiterhin `#…_wrapper` und `.row`; die bestehenden CSS-Selektoren bleiben anwendbar.

Der Filtertest deckt gruppierte und ungruppierte gespeicherte Links, ausgeschlossene Owner-Spalte, leere Treffer, Unicode/Sonderzeichen, Neuladen, Suchdialog inklusive leerem Begriff, mobile Karten und ID-genaues Löschen gleichlautender Filter ab. Der Testtreiber verwendet öffentliche DataTables-APIs und wartet Navigationen vollständig ab; er initialisiert keine Tabelle vorzeitig.

Der Interaktionstest löste `ajax.reload()` auf Geräten, Services, ICMP, Dashboard, Geräte-Details und Geräteereignissen aus und beobachtete den Callback. Die Service- und ICMP-Detailtabellen sowie das Journal sind statische Datenquellen und wurden auf Sortierung, Suche und Seitenlänge geprüft. Der bestehende Service-Journal-Timertest (`_workspace/tests/adminlte4/services_journal_timer_test.mjs`) bestand: ein Timer, Reload alle 30 Sekunden, Stopp bei `pagehide`, Neustart bei `pageshow` und Schutz vor ungültiger Tabelle. ICMP-Actions wurden in geladenen Zeilen gerendert und die Löschbestätigung geöffnet, ohne eine Löschung auszuführen. In Geräte-Details wurden Sessions- und Ereignis-Tab aktiviert; nach dem Ausschalten von „Verbindungsereignisse ausblenden“ erschienen die synthetischen Ereignisse. Der Journal-Suchreset leerte API-Suchbegriff und Eingabefeld.

Die synthetische Journal-Datenbank enthält absichtlich keine Journalzeilen. Dies prüft den Leerzustand; Suchreset und Tabelleninitialisierung sind trotzdem abgedeckt. Die Ereignisse der Geräte-Details für den Test-Laptop bestehen aus Verbindungsereignissen und sind bei aktivem Standardschalter zunächst ebenfalls ausgeblendet. Dashboard- und allgemeine Ereignistabelle enthalten mit dem aktuellen Fixture-Datum sieben Zeilen.

## Unabhängige Qualitätsabnahme

Die Prüfung nach der Umsetzung bestätigte die aktiven 3.1.2-Verweise auf allen neun Seiten, PHP- und JavaScript-Syntax, die Prüfsummen der aktiven und der Rückfallartefakte sowie 84/84 bestandene Browserfälle und den bestandenen Sidebar-Filtertest. In den aktiven PHP-, JS- und CSS-Dateien verbleibt kein 2.3.8-Pfad.

Zusätzlich wurde die Geräteansicht bei 1440 und 390 Pixeln in Standard, Glas, Piano und Console im isolierten Browser visuell geprüft. Tabellen, Steuerelemente, Mobilnavigation und Theme-Farben waren lesbar; keine der acht Ansichten hatte Seitenüberlauf. Die mobilen Gerätekarten wurden in drei Themes geladen; im Standard-Theme bleibt die Tabellenansicht aktiv. Die bereits mit 2.3.8 gemeldeten Piano-Abweichungen für Menüfarben und KPI-Icons sind kein DataTables-3-Befund.
