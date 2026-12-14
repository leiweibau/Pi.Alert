# Neubewertung der Migration auf jQuery 4.0.0

Stand: 26. September 2026, nach der Entfernung von iCheck.

## Ergebnis

**Die Migration ist nach den aktuellen Prüfungen technisch möglich.** Der zuvor
nachgewiesene iCheck-Fehler entfällt, da iCheck vollständig aus dem aktiven
Frontend entfernt wurde. In der isolierten Laufzeitkopie funktionierten die
geprüften Seiten und Interaktionen mit dem vollständigen jQuery-4.0.0-Bundle
ohne Migrate. Eine Veröffentlichung von jQuery 4 wurde damit noch nicht
vorgenommen: Das aktive Frontend verwendet weiterhin jQuery 3.6.2.

Die Probe ergab keinen derzeit nachgewiesenen Vorab-Blocker durch DataTables
1.10.25, den Bootstrap-5-Adapter, FullCalendar 6.1.21, Coloris 0.25.0 oder
eigenen Anwendungscode. Das ist ein Befund zum geprüften Funktionsumfang,
keine pauschale Zusage für jeden Pfad und jeden Browser.

## Aufbau der Probe

Die synthetische Laufzeitkopie `/tmp/pialert-jquery4-root` enthält Testdaten.
Nur dort ersetzt die unveränderte vollständige Datei
`https://code.jquery.com/jquery-4.0.0.js` die lokale jQuery-Datei am bisherigen
Assetpfad. SHA-256:
`f5fb077959ca06faa1dc50761d8bbb836c6c78067932537a2b3fea9e401257c5`.
Alle anderen aktiven Frontenddateien wurden mit dem aktuellen Arbeitsbaum
synchronisiert. Die archivierte iCheck-Bibliothek ist in der Kopie entfernt.
Das Testskript prüfte im Browser `jQuery.fn.jquery === '4.0.0'`. Es wurden
keine jQuery-Kompatibilitätspatches eingesetzt. Die Testprozesse sind beendet.

| Prüfung ohne Migrate | Ergebnis |
| --- | --- |
| Native Checkboxen, ICMP- und Gerätefilter, Dialog, Formular-Reset und Sammelauswahl | 20/20 |
| Coloris: vier Seiten auf Desktop und Mobil, Enter/Escape, Fokus und Pickergeometrie | 42/42 |
| FullCalendar/Scheduler: Ressourcenfilter, schnelle Wechsel, Ansichten, Detailkalender, Mobil und Druck | 20/20 |
| Zwölf Seiten und DataTables: Initialisierung, Sortierung, Suche, Seitenlänge, Servicedialog | 36/36 |

Insgesamt **118/118 erfolgreiche Browserprüfungen ohne Migrate**. Die
DataTables-Prüfung erfasste unter anderem Dashboard, Geräte, ICMP, Services,
Geräte- und Service-Details, Ereignisse und Journal. Die Testdaten enthielten
fünf Geräte, drei ICMP-Hosts, zwei Gerätesitzungen und zwei Serviceereignisse.
Die Journal-Tabelle enthielt in dieser Fixture keine Zeilen.

Anschließend wurde ausschließlich in der Testkopie das unveränderte
[offizielle jQuery Migrate 4.0.2](https://releases.jquery.com/) eingebunden.
SHA-256 der Entwicklungsdatei:
`e2379587d8dfc32ca8a44738fffbc7f012ae14fd2af4494964bb09ad311c6632`.
Die zwölf Seiten und DataTables-Interaktionen bestanden erneut mit 36/36;
`jQuery.migrateWarnings` war auf jeder Seite leer. Die Diagnoseergebnisse
liegen unter `jquery4-reassessment/datatables-migrate/results.json`, die
Ergebnisse ohne Migrate unter `jquery4-reassessment/datatables/results.json`. Migrate ist nicht im
aktiven Frontend eingebunden.

Nachweise: Tests und Ergebnisdateien unter
[`_workspace/tests/adminlte4/jquery4-reassessment/`](../../_workspace/tests/adminlte4/jquery4-reassessment/).
Der frühere, gezielt ausgelöste `.iCheck('check')`-Fehler bleibt unter
[`jquery4-assessment/results.json`](../../_workspace/tests/adminlte4/jquery4-assessment/results.json)
historisch dokumentiert. Die [iCheck-Abnahme](ICHECK_REMOVAL_REVIEW.md) belegt
die inzwischen erfolgte Entfernung.

## Reichweite und nächster Schritt

Getestet wurde Chromium mit synthetischen Daten. Nicht vollständig geprüft
wurden alle Schreibpfade, Tabellendatenmengen, Themes, Firefox und Safari.
Der FullCalendar-Test führt einen echten Parameter-Schreibaufruf in der
isolierten Datenbank aus; die übrigen beschriebenen Tabellen- und
Dialogprüfungen sind vorwiegend Interaktionstests. Die Journal-Tabelle benötigt
für eine vollständige Abnahme Testzeilen.

Für den eigentlichen Versionswechsel sind noch erforderlich:

1. Das vollständige jQuery-4.0.0-Bundle als lokales, versioniertes Asset mit
   Herkunft, Lizenz und Prüfsumme übernehmen. Der Slim-Build passt wegen
   bestehender Ajax- und Deferred-Nutzung nicht.
2. Den Shell-Assetpfad und den Cache-Suffix aktualisieren. Alle aktiven Seiten
   müssen tatsächlich das neue Asset laden.
3. Reale Speicher- und Reload-Abläufe mit Testdaten für Geräte, Services,
   Journal und Einstellungen sowie die Tabellenansichten mit Daten prüfen.
4. Mindestens Chromium, Firefox und Safari beziehungsweise WebKit auf Desktop
   und Mobil prüfen. Migrate nur vorübergehend zur Diagnose zuschalten und vor
   Freigabe wieder entfernen.

Ein DataTables-Upgrade ist nach diesem Befund **keine technische Voraussetzung**
für jQuery 4.0.0. Die neueren Versionen 2.3.8 und 3.1.1 wurden separat
[bewertet](DATATABLES_UPGRADE_ASSESSMENT.md).

## Offizielle Grundlagen

Der [jQuery-4-Upgrade-Guide](https://jquery.com/upgrade-guide/4.0/) beschreibt
entfernte APIs und empfiehlt Migrate 4 als vorübergehendes Diagnosewerkzeug.
Die [offizielle CDN-Übersicht](https://releases.jquery.com/) führt jQuery 4.0.0
und Migrate 4.0.2. Die
[Release-Mitteilung](https://blog.jquery.com/2026/01/17/jquery-4-0-0/)
beschreibt die Änderungen von jQuery 4.
