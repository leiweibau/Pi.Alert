# DataTables-Kompatibilität für AdminLTE 4

Stand: 27. September 2026

## Aktive Entscheidung

Alle neun DataTables-Seiten verwenden DataTables Core 3.1.2 und den
Bootstrap-5-Adapter 3.1.2 zusammen mit jQuery 4.0.0. Die Dateien werden lokal
ausgeliefert. Zur Laufzeit gibt es keine CDN-Anfrage und keine gemischte
DataTables-Generation.

Aktive Seiten: `dashboard.php`, `devices.php`, `devicesEvents.php`,
`deviceDetails.php`, `services.php`, `serviceDetails.php`, `icmpmonitor.php`,
`icmpmonitorDetails.php` und `journal.php`.

## Herkunft, Lizenz und Integrität

Die drei Laufzeitdateien stammen aus der zuvor isoliert geprüften 3.1.2-Kopie.
Das [offizielle DataTables-CDN 3.1.2](https://cdn.datatables.net/3.1.2/)
veröffentlicht die entsprechenden Core- und Bootstrap-5-Dateien. Die MIT-
Lizenztexte sind mit den bisherigen SpryMedia-Texten identisch.
DataTables und der Bootstrap-5-Adapter stehen unter der MIT-Lizenz von
SpryMedia Ltd.

| Datei | Bytes | SHA-256 |
| --- | ---: | --- |
| `front/lib/datatables/datatables.net-3.1.2/dataTables.min.js` | 123100 | `2050bcff007823d21472681c2e74b1eaf96893830a92acf9f6bb961a58f5c617` |
| `front/lib/datatables/datatables.net-3.1.2/LICENSE.txt` | 1090 | `20339f58ff0c22bde036b38350d6dad684b25a4209fe4f385dd6997314b3cb23` |
| `front/lib/datatables/datatables.net-bs5-3.1.2/js/dataTables.bootstrap5.min.js` | 1490 | `1806022582576a6ee8a1922881d26c939e85e7c99962ae287ab729e9a4796a33` |
| `front/lib/datatables/datatables.net-bs5-3.1.2/css/dataTables.bootstrap5.min.css` | 21555 | `5ff84d5553f3a60b4927ae5732c2e3799d10c348f10d5b5ebf49f0035352aa05` |
| `front/lib/datatables/datatables.net-bs5-3.1.2/LICENSE.txt` | 1090 | `20339f58ff0c22bde036b38350d6dad684b25a4209fe4f385dd6997314b3cb23` |

Die eingebauten Dateien sind in `front/lib/datatables/SHA256SUMS` erfasst und
lokal mit `sha256sum -c` geprüft. Ein erneuter Bytevergleich mit dem CDN war
wegen gesperrter DNS-Auflösung in der Testumgebung nicht möglich.

## Ladefolge und Anwendungsvertrag

1. `front/lib/datatables/datatables.net-bs5-3.1.2/css/dataTables.bootstrap5.min.css`
2. `front/lib/jquery-4.0.0/jquery.min.js`
3. `front/lib/datatables/datatables.net-3.1.2/dataTables.min.js`
4. `front/lib/datatables/datatables.net-bs5-3.1.2/js/dataTables.bootstrap5.min.js`
5. `front/js/pialert-datatables.js`
6. jeweiliger Anwendungscode

`pialert-datatables.js` setzt vor jeder Tabelleninitialisierung
`DataTable.defaults.column.orderSequence` auf `['asc', 'desc']`. Damit bleibt
die bisherige Zweierfolge erhalten, obwohl DataTables standardmäßig als
dritte Stufe „unsortiert“ anbietet. Das neue Standardverhalten
`deferRender: true` bleibt aktiv; die mobilen Gerätekarten lesen die Daten über
die DataTables-API der aktuellen Seite und hängen nicht von vorab erzeugten
Tabellenzeilen ab.

Die DataTables-Klassen `.dt-length`, `.dt-search` und `.dt-info` sind in den
Anwendungsstilen berücksichtigt. Der Bootstrap-5-Adapter ersetzt die Core-
Layoutklasse `.dt-layout-row` durch `.row`; Journal und Ereignisse unterstützen
beide Strukturen. Es wird keine Responsive-Erweiterung geladen; breite Tabellen
bleiben in ihrem vorhandenen horizontalen Bootstrap-Container.

## Gerätefilter

Die anfängliche globale Suche wird mit `search: { search: ... }` gesetzt. Beim
Öffnen des Speicherdialogs liest `table.search()` den aktuellen Begriff und
schreibt auch einen leeren Wert ausdrücklich in das Dialogfeld. `reserve_b`
bleibt eine kommaseparierte Liste numerischer, von der Suche ausgeschlossener
Spaltenindizes; Reihenfolge und Bedeutung der Gerätespalten wurden nicht
geändert. Beide Aktionsspalten sind nicht suchbar. Das ist für die
Wake-on-LAN-Spalte 17 mit `data: null` erforderlich, weil DataTables sonst die
gesamte Quelldatenzeile nochmals in den globalen Suchindex aufnimmt und damit
eine durch `reserve_b` ausgeschlossene Spalte indirekt wieder durchsucht.

Sidebar-Links führen zusätzlich die stabile Filter-ID. Die Löschaktion sendet
diese ID und löscht genau diesen Datensatz. Der Server akzeptiert für alte
Aufrufer weiterhin den bisherigen `filterstring`-Fallback. Damit bleiben alte
Bookmarks nutzbar, während zwei Filter mit gleichem Suchbegriff einzeln
gelöscht werden können.

## Rückfall

Die 2.3.8-Rückfallartefakte liegen außerhalb des aktiven Webroots unter
`_workspace/rollback/datatables238/` mit eigenem `SHA256SUMS`. Ein Rollback
stellt Core, Adapter, CSS, neun Seitenverweise, Shell-Pfadprüfung und
Cache-Schlüssel gemeinsam zurück. Ein Frontend-Rollback ersetzt niemals die
produktive Datenbank.


