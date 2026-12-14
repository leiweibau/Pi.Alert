# Qualitätsabnahme: FullCalendar 6.1.21

Stand: 26. September 2026. Status: **abgenommen für den nachfolgend geprüften Umfang**.

Umsetzung durch den vom Benutzer gewünschten Agenten **GPT-5.6-sol,
Reasoning medium**. Der Hauptagent hat den Code zusätzlich geprüft und eine
eigene Browser- und Backendprüfung in einer getrennten synthetischen
Laufzeitkopie durchgeführt.

## Unabhängig geprüfter Umfang

Die Prüfumgebung `/tmp/pialert-fullcalendar-root-fixture` enthält ausschließlich
synthetische Daten. Der abschließende Browserlauf dieser Prüfung verwendete
Chromium, die Zeitzone Europe/Berlin, PHP auf localhost:8807 und einen eigenen
DevTools-Port 9278. Einstellungen wurden ausschließlich in dieser Testkopie
gespeichert. Die Testprozesse wurden nach diesem Lauf beendet.

- **17 Browserprüfungen bestanden:** geladene Versionen und getrennte Bundles,
  Desktopdarstellung, Geometrie kurzer Sitzungen, sechs Statusfilter mit
  Vergleich gegen den echten synthetischen Ressourcen-Endpunkt, Tages-/Wochen-/
  Monatsansicht, mobile Präsenzansicht, gespeicherter Monats-Starttab der
  Gerätedetails, mobile Gerätetagesansicht sowie keine unbehandelten
  JavaScriptfehler und keine externen Seitenanfragen.
- **Zehn zusätzliche Browserprüfungen bestanden:** acht Zeitfälle mit
  denselben 24-Stunden-Slots wie im Präsenzkalender sowie Fehler- und
  Netzwerkkontrolle. Beide Berliner Sommerzeitwechsel und Sitzungen über
  Monats-/Jahresmitternacht wurden jeweils mit Browserzeitzone Europe/Berlin
  und UTC geprüft. Ereigniszeitpunkte bleiben identisch, die Balkengeometrie
  folgt dem jeweiligen lokalen Zeitraster.
- **Vier zusätzliche Backendprüfungen bestanden:** lokales Tagesfenster und
  entsprechendes UTC-Fenster liefern jeweils zwei Sitzungen; das exklusive
  Zwischenfenster 10–11 Uhr liefert keine Sitzung; 09:30–10:30 Uhr liefert
  genau die überlappende Sitzung.
- **137 Dateien unverändert:** jQuery 3.6.2, die gemeinsame Shell und die
  erfassten Dateien von DataTables, iCheck, Bootstrap, AdminLTE und Chart.js
  wurden gegen unabhängig vor der Migration erfasste SHA-256-Werte verglichen.
- **Syntax und Integrität bestanden:** beide geänderten Anwendungsskripte,
  sechs PHP-Dateien, beide Asset-Manifeste und das Rückfallmanifest geprüft.
- Desktop-, Dunkelmodus- und Mobilbilder wurden zusätzlich visuell angesehen.
  Die Monatsansicht der Gerätedetails bleibt eine Zeitrasteransicht.

Die Originalergebnisse und Bilder dieser unabhängigen Prüfung liegen unter
[`root-review/`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/).
Insbesondere:

- [`results.json`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/results.json)
- [`browser-time-boundaries.json`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/browser-time-boundaries.json)
- [`browser_time_boundaries.mjs`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/browser_time_boundaries.mjs)
- [`syntax.json`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/syntax.json)
- [`backend-boundaries.json`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/backend-boundaries.json)
- [`unchanged-dependencies.json`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/unchanged-dependencies.json)
- [`presence-desktop.png`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/presence-desktop.png)
- [`device-mobile-day.png`](../../_workspace/tests/adminlte4/fullcalendar-v6/root-review/device-mobile-day.png)

## Im Review gefundene und korrigierte Punkte

| Befund | Korrektur und Nachweis |
| --- | --- |
| Falsche Kalenderoption `resourceEditable` | Auf `eventResourceEditable` umgestellt; v6-Optionsdefinition gegengeprüft. |
| Themevariablen der Gerätedetails trafen einen nicht vorhandenen Nachfahren | Selektor auf den Kalenderwurzelknoten `#calendar.fc` korrigiert. |
| Unbeabsichtigte AM/PM-Zeittexte | Explizites 24-Stunden-Ereignisformat wiederhergestellt. |
| Kurze Sitzungen wurden im Monatsraster auf ganze Tage gerundet und gestapelt | Echte 24-Stunden-Slots und kleine Mindestbreite; unabhängige Messung bestätigt kurze, nebeneinander liegende Balken in derselben Ressourcenzeile. |
| Tagesfenster lieferte trotz vorhandener Daten keine Ereignisse | SQL-Zeitgrenzen nach Umrechnung in die konfigurierte Serverzeitzone vollständig vergleichen; exklusives Ende. Vier tatsächliche Endpunktfälle unabhängig geprüft. |
| Technische Fehlermeldung im sichtbaren Dialog | Vorhandene lokalisierte Meldung verwenden; technische Angaben verbleiben in der Konsole. |
| Diagramm überlief bei Desktop-zu-Mobil-Resize die Seite | Canvas und Elterncontainer in der Präsenzseite auf verfügbare Breite begrenzt. |
| Gerätekennung `Internet` wurde im Detail-Link kleingeschrieben | Ressourcen intern normalisieren, ursprüngliche Gerätekennung im Link erhalten; gezielte Browserprobe mit `Internet` bestanden. |
| Rückfallanleitung und Manifest-Bezug waren nicht konsistent | Sicherungsprüfung ab Projektwurzel, Ergänzung der geänderten Backenddateien und separate Wiederherstellungsprobe. |

## Ergänzende Ergebnisse des Umsetzungsagenten

Die gezielten Fehlerfall-Artefakte wurden zusätzlich durch den Hauptagenten
geprüft: HTTP 500, ungültiges JSON, die Gerätekennung `Internet` und ein
nachweislich gestarteter, verzögerter Ressourcenabruf bestehen. Der verzögerte
alte Abruf wird abgebrochen; die neuere Auswahl bleibt sichtbar. Fehler beenden
den Ladezustand und zeigen die vorhandene übersetzte Fehlermeldung.

Die Lastprobe rendert 100 Ressourcen und 2.000 Ereignisse ohne Browser-, HTTP-
oder Lizenzfehler. Der Vergleichslauf im selben Browser benötigte **2.857 ms
mit v6** und **2.141 ms mit v3**. Dies ist eine synthetische Einzelmessung,
kein statistischer Benchmark; eine Beschleunigung durch die Migration wird
nicht behauptet.

Der erweiterte integrierte Lauf des Umsetzungsagenten besteht **20/20**
Prüfungen, darunter 20 schnelle Filterwechsel mit Tooltipentsorgung, eine leere
Satellitenquelle und Druck-Medienmodus der Timeline. Die gezielte Regression
für Geräte-, Service- und ICMP-Tabellen einschließlich beider Detailseiten
besteht **5/5** Prüfungen. Alle vier Bundle-/Sprach-/Lastproben bestehen auch
nach der Archivierung.

Der breite vorhandene Seitentest scheiterte zunächst an einem fest deutschen
ARIA-Text im Testselektor auf der englischen Oberfläche. Der Selektor wurde
sprachunabhängig gemacht. Die gezielte Wiederholung auf der Geräteliste
besteht auf Desktop und Mobil **2/2** Fälle einschließlich Logo, geöffnetem
Benutzermenü und Menüanordnung. Dies war ein Testfehler; die gemeinsame Shell
blieb unverändert. Der gesamte übrige breite Seitentest wurde nicht vollständig
erneut ausgeführt.

Die geprüften Ergebnisse des Umsetzungsagenten sind unter
[`RESULTS.md`](../../_workspace/tests/adminlte4/fullcalendar-v6/RESULTS.md)
und den dortigen `artifacts/` nachvollziehbar. Die unabhängigen und die
Umsetzungsprüfungen überschneiden sich; ihre Fallzahlen werden deshalb nicht
als Anzahl unterschiedlicher Funktionen zusammengezählt.

## Abschlussstatus

**Die Migration ist im geprüften Umfang abgenommen.** Die im Code-Review und
in den Browserläufen gefundenen Migrationsfehler sind korrigiert; aus diesen
Prüfungen bleibt kein offener Funktionsfehler. FullCalendar und Scheduler
laufen lokal in Version 6.1.21. jQuery 3.6.2 und die 137 separat erfassten
Bestandsdateien bleiben unverändert.

Der alte Kalenderstack liegt vollständig außerhalb des Webroots unter
`_archive/fullcalendar-v3-2026-09-26/legacy-calendar/`; sein Manifest wurde
nach dem Verschieben erneut geprüft. In aktiven PHP-/JS-Dateien wurden keine
Verweise auf `legacy-calendar`, `.fullCalendar(` oder `moment(` gefunden.
Der vollständige Rückfallstand und die Wiederherstellungsprobe bleiben
verfügbar. Die Dateiliste steht in
[`FILES.md`](../../_workspace/tests/adminlte4/fullcalendar-v6/FILES.md).

Die Abnahme wurde mit synthetischen Daten durchgeführt. Verbleibende
Prüfgrenzen: Chromium statt weiterer Browserengines; Desktop- und mobile
Viewport-Simulation statt echter Mobilgeräte; Light/Dark-Prüfung statt
vollständiger visueller Abnahme jedes Zusatzthemes. Die Satellitenprobe prüft
die Trennung einer leeren Quelle, keinen realen Satellitenbetrieb. Druck wurde
im Browser-Medienmodus geprüft, nicht auf einem physischen Drucker. Die
Lastprobe ist keine statistische Performancebewertung. Diese Ergebnisse sind
keine Bestätigung für Firefox oder Safari.
