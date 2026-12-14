# Migrationsplan: FullCalendar 6 und Scheduler

Stand: 26. September 2026. Status: P1 bis P8 umgesetzt; unabhängige Chromium-Qualitätsabnahme dokumentiert.

## 1. Ziel und feste Rahmenbedingungen

Pi.Alert erhält FullCalendar **6.1.21** mit der Ressourcen-Timeline von
FullCalendar Premium. Diese Version ist in der offiziellen v6-Dokumentation
als Download ausgewiesen. Alle Kalenderpakete werden auf dieselbe konkrete
Version festgelegt und lokal ausgeliefert; es gibt keine CDN-Abhängigkeit zur
Laufzeit. Grundlage ist das [offizielle v6-Bundle](https://legacy.fullcalendar.io/v6/initialize-globals).

Die vom Benutzer festgelegte Grenze gilt für alle Arbeitsschritte:

- **jQuery bleibt exakt bei 3.6.2**, einschließlich bestehender Datei und
  Einbindung in `front/php/shell.php`. Kein jQuery Migrate hinzufügen.
- DataTables, iCheck, Bootstrap, AdminLTE und Chart.js behalten ihre Versionen.
- Die bestehenden Präsenzfunktionen und Geräteansichten bleiben fachlich
  erhalten. Der Kalender bleibt eine Anzeige ohne Bearbeitung oder Drag/Resize.
- Datenbank, Scanner und gespeicherte Zeitdaten benötigen keine Migration.
- Moment wird aus den migrierten Kalenderseiten entfernt, sobald deren
  Datumsverarbeitung vollständig umgestellt und die Restnutzung geprüft ist.

Für Premium wird weiterhin
`schedulerLicenseKey: 'GPL-My-Project-Is-Open-Source'` gesetzt. Der
[Lizenzhinweis des konkreten Tags v6.1.21](https://raw.githubusercontent.com/fullcalendar/fullcalendar-workspace/v6.1.21/premium/LICENSE.md)
enthält die GPLv3-Option; Pi.Alert ist in `README.md` als GPLv3 ausgewiesen.
Upstream-Lizenzhinweise, Copyrights und GPL-Text werden mitgeliefert. Die
Paketprüfung muss diese Lizenzlage für die tatsächlich eingebundenen Dateien
bestätigen. v7 ist kein Ziel dieses Plans.

## 2. Geprüfter Ausgangsstand

| Bereich | Aktueller Befund | Geplante Änderung |
| --- | --- | --- |
| `front/presence.php`, `front/js/presence.js` | FullCalendar 3.10.5, Scheduler 3.10.4, Moment 2.24.0; aktive Ressourcen-Timeline | Premium-v6-Bundle und neue Kalender-API |
| `front/deviceDetails.php`, `front/js/device-details.js` | Aktiver Kalender mit Tages-, Wochen- und eigener Monats-Zeitansicht | Standard-v6-Bundle und TimeGrid-Ansichten |
| `front/serviceDetails.php` | Lädt Kalender und Moment; im aktuellen Seitenskript keine Kalenderinitialisierung | Nach Restnutzungsprüfung überflüssige Kalender-Assets entfernen |
| `front/icmpmonitorDetails.php` | Im aktuellen Stand keine Einbindung des alten Kalenderstacks | Regression prüfen; keine Kalenderportierung erforderlich |
| `front/css/presence.css` | v3-Selektoren und Import des alten Druck-CSS | v6-Stile, Theme-Variablen und Druckdarstellung |
| `front/css/device-details.css` | Kalenderregeln für v3, darunter Dark-Mode-Regeln | Kalenderbezogene Regeln auf v6 umstellen |
| `front/php/server/events.php` | Zwei Kalenderfeeds mit ISO-Zeiten; leere Ergebnisse teilweise als JSON-String `""` | Bestehende Antworten in der neuen Anbindung normalisieren |
| `front/php/server/devices.php` | Ressourcenfeed mit `id`, `title`, `favorite` | Datenvertrag übernehmen und ID-Zuordnung prüfen |
| Browserprüfungen | Verwenden teilweise `.fullCalendar()`, `.fc-view-container` und alte Ansichtsnamen | Auf sichtbares Verhalten und v6-Ansichten umstellen |

Die ältere Datei `CALENDAR_COMPATIBILITY.md` dokumentiert den Stand während
der AdminLTE-Migration. Insbesondere ihre damaligen Ladepfade sind nicht mehr
vollständig der heutige Stand; maßgeblich sind die oben geprüften Laufzeitdateien.

## 3. Zielaufbau

Vorgesehene lokale Ablage:

```text
front/lib/fullcalendar-6.1.21/
  index.global.min.js                 # Standard-Bundle
  locales-all.global.min.js           # aus @fullcalendar/core, gleiche Version
  LICENSE.txt
  SHA256SUMS
  SOURCE.md
front/lib/fullcalendar-scheduler-6.1.21/
  index.global.min.js                 # Premium-Bundle einschließlich Core
  LICENSE.md
  LICENSE.GPL-3.0.txt
  LICENSES/                          # weitere mitgelieferte Lizenzhinweise
  SHA256SUMS
  SOURCE.md
```

Die endgültigen Lizenzdateinamen folgen den geprüften Paketinhalten.
`SOURCE.md` erfasst Paketname, Version, Downloadquelle, Abrufdatum und die
Zuordnung der übernommenen Dateien. Die Manifeste enthalten deren SHA-256-Werte.

`presence.php` lädt ausschließlich das Premium-Bundle plus Locales;
`deviceDetails.php` lädt das Standard-Bundle plus Locales. Das Premium-Bundle
enthält bereits den Kalenderkern. Pro Seite wird deshalb genau ein Bundle
geladen. Die vorhandenen PHP-Script-Tags reichen aus; ein neuer Buildprozess
ist nicht erforderlich. [Bundle-Dokumentation](https://legacy.fullcalendar.io/v6/initialize-globals)

v6 liefert die eigenen Basisstile über JavaScript. Die Anpassung an Pi.Alert
erfolgt über FullCalendar-CSS-Variablen und wenige seitenbezogene Regeln.
Vorgesehen ist das Standardtheme, gestaltet mit den vorhandenen
Bootstrap-Farbvariablen. Damit ist kein zusätzlicher Bootstrap-Adapter für
FullCalendar nötig. [v6-Installationsänderungen](https://legacy.fullcalendar.io/v6/upgrading-from-v5)

## 4. Umsetzung in acht Arbeitspaketen

### P1 – Referenz und Rückfallstand sichern

1. Betroffene Anwendungsdateien, Kalender-Assets und Prüfscripte mit Prüfsummen
   unter einem eigenen Verzeichnis in `_workspace/rollback/` sichern. Die
   aktuelle Umgebung ist nicht als nutzbarer Git-Checkout erkannt worden;
   ein Git-Revert darf daher nicht der einzige Rückfallweg sein.
2. Die bestehende synthetische Laufzeitkopie mit
   `_workspace/tests/adminlte4/build_synthetic_fixture.py` aufbauen. Vorgehen
   und Isolation stehen in `SYNTHETIC_DATA.md`.
3. Vorher-Aufnahmen für Präsenz und Geräte-Präsenz erstellen: Desktop,
   schmaler Viewport, helles und dunkles Theme.
4. Sichtbare Ressourcen, deren Reihenfolge, Ereignisfarben, Zeitgrenzen,
   Navigation und Geräteverknüpfungen als Vergleich festhalten.
5. Die Prüfsumme der jQuery-Datei und ihre einmalige Einbindung protokollieren.

**Abschlusskriterium:** Reproduzierbare Ausgangsdaten, Screenshots und eine
vollständige Liste der später zurückspielbaren Dateien liegen vor.

### P2 – v6-Assets und isolierte Funktionsprobe

1. Die offiziellen Standard- und Premium-Pakete in Version 6.1.21 sowie die
   passenden Locales beziehen und Lizenzdateien prüfen.
2. Nur die benötigten Browserdateien in die vorgesehenen lokalen Verzeichnisse
   übernehmen; Herkunft und Prüfsummen dokumentieren.
3. Eine isolierte Probe unter
   `_workspace/tests/adminlte4/fullcalendar-v6/` anlegen, analog zur bestehenden
   `legacy-calendar/compatibility.html`.
4. Mit synthetischen Ressourcen und Ereignissen sowohl eine Ressourcen-Timeline
   als auch eine Monats-TimeGrid-Ansicht prüfen. Beide Bundle-Varianten in
   getrennten Testseiten laden, damit kein gemeinsamer Core doppelt entsteht.
5. Gemeinsam mit dem bestehenden jQuery-/Bootstrap-/AdminLTE-Stack prüfen:
   Initialisierung, Locales, CSS, Ereigniszuordnung und GPL-Schlüssel.

**Abschlusskriterium:** Beide Kalender rendern mit lokalen Assets, ohne
JavaScript-Fehler, externe Anfragen oder Lizenzwarnung. Die Lizenzdateien sind
zusätzlich geprüft; eine fehlende Warnung allein genügt nicht als Lizenznachweis.

### P3 – Datenanbindung und Zeitverhalten festlegen

Die drei vorhandenen Endpunkte bleiben die Grundlage:

| Endpunkt/Aktion | Parameter | Verwendete Daten |
| --- | --- | --- |
| `devices.php?action=getDevicesListCalendar` | `status`, `scansource` | Ressourcen: `id`, `title`, `favorite` |
| `events.php?action=getEventsCalendar` | `start`, `end`, `scansource` | Ereignisse mit `resourceId`, Zeiten, Farbe und Tooltip |
| `events.php?action=getDevicePresence` | `mac`, `start`, `end` | Ereignisse des gewählten Gerätes |

1. v6-Quellfunktionen mit `fetchInfo`, Erfolgs- und Fehlercallback verwenden.
   Bestehende `$.getJSON`-Abfragen können erhalten bleiben. `startStr` und
   `endStr` direkt an den Server übergeben. Diese enthalten den zur
   Kalenderzeitzone passenden Offset. [Ereignisquellen](https://legacy.fullcalendar.io/v6/events-function)
2. Den bekannten gültigen Leerwert `""` in `[]` umwandeln. Andere unerwartete
   Antworten und Netzwerkfehler über den Fehlerpfad melden. Einen Fehler nicht
   als erfolgreich geladenen, leeren Kalender ausgeben.
3. `tooltip` über `event.extendedProps.tooltip` verwenden; Ressourcen-Zusatzdaten
   wie `favorite` bei Sortierung und Zugriff berücksichtigen. Den bisherigen
   `className`-Wert bei der Übernahme auf das v6-Feld `classNames` abbilden.
   [Ereignismodell](https://legacy.fullcalendar.io/v6/event-object)
4. Ressourcen-IDs und `resourceId` konsistent behandeln. Der Ereignisfeed
   liefert MAC-Adressen bereits kleingeschrieben, der Ressourcenfeed übernimmt
   momentan die Schreibweise der Datenbank. Beide IDs im Frontend auf dieselbe
   Schreibweise bringen; angezeigte Namen bleiben Originaltext.
5. Als Ziel `timeZone: 'local'` ausdrücklich festlegen und mit der bisherigen
   Anzeige vergleichen. Server-ISO-Werte samt Offset unverändert verarbeiten;
   keine zusätzlichen UTC-Konvertierungen oder String-Zeitzonenumbauten.
6. Aktive Sessions und fehlende Gegenereignisse separat prüfen: Der Server
   erstellt korrigierte Zeitgrenzen und formatiert über `formatDateISO()`.
   Dessen Verhalten bei fehlenden Endwerten und die SQL-Abfragen mit
   `date(:start)`/`date(:end)` müssen an Tagesgrenzen verglichen werden.
7. Rasche Filter-/Ansichtswechsel mit verzögerten Antworten testen. Veraltete
   Antworten dürfen keinen neueren Zustand überschreiben; gegebenenfalls
   Requests abbrechen oder mit einer Anforderungsgeneration absichern.

**Abschlusskriterium:** Gleiche Sessions erscheinen beim gleichen Zeitfenster
am gleichen Ort und in gleicher Farbe. Leere Antworten und echte Fehler sind
unterscheidbar. Änderungen am PHP-Verhalten werden nur bei einem nachgewiesenen
Problem gezielt ergänzt und durch einen passenden Datenfall belegt.

### P4 – Präsenzansicht mit Scheduler portieren

Betroffen: `front/presence.php`, `front/js/presence.js`,
`front/css/presence.css`.

| Bisher | Umsetzung in v6 |
| --- | --- |
| `$('#calendar').fullCalendar(options)` | Eigene Instanz mit `new FullCalendar.Calendar(element, options)` und `render()` |
| `header`, `defaultView` | `headerToolbar`, `initialView` |
| `timelineMonth`, `timelineWeek`, `timelineDay` mit Ressourcen | `resourceTimelineMonth`, `resourceTimelineWeek`, `resourceTimelineDay` |
| `getView().name` | `calendar.view.type` |
| `resourceLabelText` | `resourceAreaHeaderContent` |
| `resourceRender` und `.fc-cell-text` | Ressourcen-Label über `resourceLabelContent` als DOM-Knoten erzeugen |
| `dayRender` für die Timeline | Slot-Hooks für Beschriftung und Zeitspalten verwenden |
| `eventRender` für Bootstrap-Tooltips | `eventDidMount` und Aufräumen mit `eventWillUnmount` |
| Moment-Formatstrings | v6-Formatobjekte und native Datumsverarbeitung |
| Dynamisch ersetzte Ressourcen-URL | Ressourcenfunktion liest den aktuellen Status; `refetchResources()` lädt nach |
| Entfernen und erneutes Hinzufügen der Ereignisquelle | Dauerhafte Quelle und gezieltes `refetchEvents()` |
| jQuery-`destroy` | `calendar.destroy()` und Freigabe eigener Requests/Tooltips |

Die Hook- und Formatumstellung folgt den Dokumentationen für
[Slot-Hooks](https://legacy.fullcalendar.io/v6/slot-render-hooks),
[Event-Hooks](https://legacy.fullcalendar.io/v6/event-render-hooks) und
[Datumsformate](https://legacy.fullcalendar.io/v6/date-formatting).

Konkrete Anforderungen:

- Monatsansicht bleibt die Startansicht; die Toolbar bietet Monat, Woche und
  Tag sowie Zurück, Weiter und Heute.
- Jahr und Quartal sind im Bestand konfiguriert, jedoch nicht als Toolbarbuttons
  sichtbar. Diese Konfigurationen als eigene `resourceTimeline`-Ansichten
  erhalten und separat prüfen; keine zusätzlichen sichtbaren Buttons einführen.
- Die bisherigen Werte `24:00:01`, `44641` Minuten und `slotWidth: '1px'` sind
  alte Darstellungsanpassungen. In der Probe durch passende Tages-/Monatsintervalle
  und eine gemessene `slotMinWidth` ersetzen. Den endgültigen Wert anhand der
  vorhandenen Darstellung und Mobilprüfung bestimmen.
- Die Tagesansicht behält 30-Minuten-Slots. Wochenenden, Heute und die aktuelle
  Stunde werden passend zur jeweiligen Ansicht hervorgehoben.
- Alle sechs Statusfilter, lokale und Satelliten-Datenquelle, Favoritensortierung,
  Gerätenamen und Links bleiben erhalten.
- Linktexte als Text/DOM erzeugen; MAC-Adressen für URLs weiterhin kodieren.
  Tooltips werden als Text behandelt und beim Entfernen ihrer Elemente entsorgt.
- Den Ladeindikator über abgeschlossene/fehlgeschlagene Ressourcen- und
  Ereignisabfragen korrekt zurücksetzen; mehrfach überlappende Requests beachten.
- `editable`, `selectable` und Bearbeitung der Ressourcen explizit deaktivieren.

**Abschlusskriterium:** Die Ressourcen-Timeline erfüllt alle bisherigen
Bedienfälle; schnelle Filterwechsel, Navigation und wiederholtes Laden erzeugen
keine falschen Daten, doppelten Quellen oder zurückbleibenden Tooltips.

### P5 – Kalender der Gerätedetails portieren

Betroffen: `front/deviceDetails.php`, `front/js/device-details.js`,
Kalenderregeln in `front/css/device-details.css`.

1. Eine seitenlokale Kalenderinstanz einführen und alle bisherigen
   `.fullCalendar()`-Aufrufe ersetzen, einschließlich `loadActivity()` und
   `pagehide`.
2. `agendaDay` und `agendaWeek` auf `timeGridDay` und `timeGridWeek` abbilden.
   Für `agendaMonth` eine eigene `timeGridMonth`-Ansicht mit
   `type: 'timeGrid'` und `duration: { months: 1 }` einrichten. Damit bleibt
   die bisherige Monatsdarstellung mit einer Zeitachse erhalten.
   [TimeGrid mit eigener Dauer](https://legacy.fullcalendar.io/v6/timegrid-view)
3. Desktop beginnt mit dem Monat; bei initial weniger als 768 Pixeln Breite
   beginnt die Ansicht wie bisher mit dem Tag. Montag als Wochenanfang,
   ausgeblendeten Ganztagsbereich, Beschriftungen und Slot-Abstände übernehmen.
4. Den Datenabruf auf `fetchInfo.startStr/endStr` umstellen; bei noch nicht
   geladenem Gerät erfolgreich `[]` zurückgeben und nach dem Laden nachladen.
5. Das erste Rendern mit der Sichtbarkeit von `panPresence` koordinieren.
   Beim Ereignis `shown.bs.tab` und beim bereits gespeicherten Präsenz-Starttab
   nach dem Layout `updateSize()` ausführen. Die bisherige Kombination aus
   `render()` und `rerenderEvents()` nicht mechanisch übernehmen.
6. Gerätewechsel, Zeitraumwechsel und erneutes Öffnen des Tabs prüfen.
   Die Layoutkorrektur soll keine unnötigen Datenabfragen auslösen.
7. Tooltiptexte über die v6-Ereignisdaten setzen; bei Seitenende Instanz und
   gegebenenfalls laufende Kalenderabfragen freigeben.

**Abschlusskriterium:** Kalender und Ereignisse sind bereits beim ersten
Öffnen bzw. Wiederherstellen des Präsenz-Tabs korrekt dimensioniert. Die eigene
Monatsansicht bleibt erhalten und überschreitet die Seitenbreite nicht.

### P6 – Darstellung, Locales und alte Ladepfade bereinigen

1. v3-Selektoren durch v6-Variablen und die erforderlichen v6-Selektoren ersetzen.
   Text, Linien, Flächen, Heute-Markierung und Buttons beziehen ihre Farben
   aus den vorhandenen Bootstrap-/Pi.Alert-Themevariablen.
2. Helles, dunkles und die vorhandenen zusätzlichen Themes prüfen. Ein
   Themewechsel darf keinen Neuladevorgang benötigen.
3. Die Toolbar bei schmalen Viewports umbrechen lassen. Breite Timeline-Inhalte
   innerhalb des Kalenderbereichs scrollen lassen; die gesamte Seite darf
   dadurch keinen horizontalen Überlauf bekommen.
4. Den alten Druck-CSS-Import aus `presence.css` entfernen und die neue
   Druckdarstellung mit Ressourcenbeschriftungen und Ereignissen prüfen.
5. Alle bisher verwendeten Kalender-Locale-Codes gegen die v6-Locales prüfen;
   deutsche und englische Oberfläche im Browser abnehmen. Übersetzungen aus
   der PHP-Konfiguration und Formatierung müssen zusammenpassen.
6. Nach Restnutzungsprüfung die ungenutzten Kalender-/Moment-Einbindungen aus
   `serviceDetails.php` entfernen. Danach alle aktiven Frontend-Dateien auf
   `legacy-calendar`, `.fullCalendar(` und kalenderbezogene Moment-Nutzung prüfen.
7. Die alten Assets bis zur bestandenen Gesamtabnahme für den Rückfall behalten.
   Erst danach aus dem aktiven Webroot entfernen und außerhalb davon archivieren.

**Abschlusskriterium:** Auf aktiven Seiten werden ausschließlich die vorgesehenen
Kalenderdateien geladen. jQuery-Datei, Version und Ladepfad stimmen mit P1 überein.

### P7 – Automatische und visuelle Abnahme

Vorhandene Prüfungen anpassen:

- `device_details_calendar_initial_render.mjs`: eigene Monatsansicht, sichtbare
  Ereignishöhen, gespeicherter Starttab und Seitenbreite weiter prüfen.
- `browser_device_details.mjs`: alte Container-/Ansichtsselektoren ersetzen;
  Desktop, mobile Tagesansicht und Tabinteraktion erhalten.
- `browser_v4.mjs`: den direkten jQuery-Kalenderaufruf durch Betätigung der
  sichtbaren Toolbar ersetzen; Ressourcenanzahl und Geräteverknüpfungen prüfen.

Für Datenfälle und Scheduler eine gezielte Prüfung, beispielsweise
`fullcalendar_v6_browser.mjs`, ergänzen. Das Standardfixture enthält nur wenige
Sessions und reicht für Zeitgrenzen, Last und Antwortreihenfolge nicht aus.
Diese Fälle daher gezielt mit synthetischen Daten erweitern bzw. in einer
isolierten Browserprobe simulieren.

| Bereich | Verbindliche Fälle | Erfolgskriterium |
| --- | --- | --- |
| Daten | abgeschlossen, aktiv, fehlender Verbindungs-/Trennzeitpunkt, leer | Zeiten und Farben fachlich korrekt; keine Phantomereignisse |
| Ressourcenzuordnung | gemischte MAC-Schreibweise, Favoriten, Sonderzeichen im Namen | Ereignis in richtiger Zeile; Sortierung und sichere Links korrekt |
| Filter | alle sechs Statuswerte, leere Auswahl, schnelle Wechsel | Letzter gewählter Status bestimmt die sichtbaren Ressourcen |
| Quellen | lokal und synthetischer Satellit | Kein Vermischen von Datenquellen |
| Navigation | Heute, vor/zurück, Tag/Woche/Monat; konfigurierte Langzeitansichten | Richtiger Zeitraum und stabile Ressourcenansicht |
| Zeitgrenzen | Mitternacht, Monats-/Jahreswechsel, Beginn/Ende am Fensterrand | Keine Verschiebung und keine falsche Verlängerung am exklusiven Ende |
| Zeitzone | Europe/Berlin, Sommerzeitwechsel 29.03.2026 und 25.10.2026; Browser in UTC als Vergleich | ISO-Offsets korrekt interpretiert; nachvollziehbare lokale Anzeige |
| Fehler | HTTP-Fehler, ungültiges JSON, verzögerte Antwort | Ladezustand endet; Fehler sichtbar; neuere Daten werden nicht überschrieben |
| Gerätedetails | erster Tabwechsel, gespeicherter Präsenz-Starttab, Geräte-/Zeitraumwechsel | Korrekte Ereignisgrößen ab der ersten Darstellung |
| Darstellung | 1440×1000 und 390×844, Light/Dark und vorhandene Themes, de/en | Lesbare Buttons, Texte und Farben; kein Seitenüberlauf |
| Druck | Timeline und Gerätezeitansicht | Ressourcen und Zeitintervalle lesbar und zuordenbar |
| Wiederholung | mindestens 20 Filter-/Ansichtswechsel | Keine wachsende Zahl von Quellen, Requests oder Tooltipresten |
| Größerer Bestand | z. B. 100 Ressourcen und 2.000 synthetische Ereignisse im Monatsfenster | Bedienbar; Laufzeit gegen v3 unter gleicher Umgebung protokolliert |
| Unveränderte Komponenten | Geräte-/Servicetabellen, iCheck, Modale, Diagramme | Relevante vorhandene Seitenprüfungen bestehen |
| Laufzeit | Console, Netzwerk, geladene Dateien und Versionen | Keine neuen JS-/HTTP-Fehler, Lizenzwarnungen oder externen Assetanfragen |

Chromium dient als automatisierte Hauptprüfung. Ein weiterer verfügbarer
Browser wird für die wichtigsten Anzeige- und Interaktionsfälle geprüft;
nicht verfügbare Browser werden als ungeprüft dokumentiert. Syntaktische
Prüfung der geänderten JS-Dateien mit `node --check`, PHP-Dateien mit `php -l`,
Integrität der Assets mit `sha256sum -c`.

Den Rückfall zusätzlich in einer isolierten Codekopie durchspielen: die
zusammengehörigen Dateien aus P1 wiederherstellen und den Referenzfall mit v3
erneut öffnen. So wird auch die Vollständigkeit der Sicherung überprüft.

**Abschlusskriterium:** Die Pflichtfälle bestehen, Screenshots und maschinenlesbare
Ergebnisse liegen vor. Neue Fehler sind behoben oder als verbleibende, konkrete
Abnahmehindernisse dokumentiert. Tests mit Schreibaktionen auf Einstellungen
laufen ausschließlich in der synthetischen Laufzeitkopie.

### P8 – Dokumentation und kontrollierte Übernahme

1. `CALENDAR_COMPATIBILITY.md`, `DEPENDENCIES.md`, `DOM_CONTRACTS.md` und
   `STATUS.md` auf den abgenommenen Stand aktualisieren. Historische Befunde
   als solche kenntlich machen.
2. Eine Dateiliste der vollständigen Migration sowie Versions-, Lizenz- und
   Prüfnachweise beilegen. Moment-Entfernung und verbleibende Restnutzungen
   ausdrücklich dokumentieren.
3. PHP-Einbindungen, Skripte und CSS je Seite als zusammengehörige Änderung
   übernehmen. Die beiden Kalenderseiten können in der isolierten Umgebung
   nacheinander portiert werden; in einem Dokument werden v3 und v6 nie gemeinsam
   geladen. Vor der Übernahme die bestehende Asset-Versionierung auf
   Cache-Aktualisierung prüfen.
4. Kurzen abschließenden Funktionstest für beide Kalenderseiten, Service- und
   ICMP-Details sowie die unveränderte jQuery-Laufzeit durchführen.
5. Nach bestandener Übernahme alte Kalender-Assets wie in P6 archivieren.

**Abschlusskriterium:** Auslieferung, Dokumentation und Tests nennen dieselben
Versionen; der Rückfallstand bleibt verfügbar.

## 5. Rückfallverfahren

Auslöser sind insbesondere falsche Zeitintervalle, fehlende Ressourcen/Ereignisse,
nicht bedienbare Ansichten oder eine Regression der Gerätedetails.

1. Zusammengehörige PHP-, JS- und CSS-Dateien aus P1 zurückspielen.
2. Alte Kalender-Assets bei Bedarf aus dem Archiv wiederherstellen; vorhandene
   Asset-Versionierung so verwenden, dass Browser die zurückgesetzten Skripte laden.
3. Präsenz und Geräte-Präsenz mit dem Referenzfall aus P1 prüfen.
4. Ursache und fehlschlagenden Testfall festhalten, bevor erneut umgestellt wird.

Es wird keine Datenbank zurückgespielt. Für die geplante Frontend-Migration ist
keine Änderung an gespeicherten Daten erforderlich. Falls P3 einen zwingenden
PHP-Fix ergibt, gehört dessen Datei ausdrücklich in Sicherung und Rückfallliste.

## 6. Reihenfolge, Umfang und Fertigkriterien

Reihenfolge: **P1 → P2 → P3 → P4 → P5 → P6 → P7 → P8**.
P4/P5 werden jeweils schon während ihrer Umsetzung mit den passenden Fällen
aus P7 geprüft; P7 führt die abschließende gemeinsame Abnahme zusammen.

Der Hauptaufwand liegt in der Scheduler-Darstellung, dem ersten Rendern im
Geräte-Tab und der Prüfung der Zeitdaten. Die endgültige Breite der Slots und
die Notwendigkeit eines PHP-Fixes werden durch P2/P3 anhand konkreter Befunde
entschieden. Dafür ist keine zusätzliche Produktentscheidung erforderlich.

Die Migration ist fertig, wenn:

- Präsenz-Scheduler und Gerätezeitkalender vollständig auf v6 laufen;
- bestehende Ansichten, Filter, Ressourcenlinks, Farben und Zeitintervalle die
  beschriebenen Prüfungen bestehen;
- lokal gepinnte Assets und vollständige Lizenzhinweise vorliegen;
- kein alter Kalenderstack mehr auf aktiven Seiten geladen wird;
- jQuery weiterhin unverändert als 3.6.2 eingebunden ist;
- Prüfberichte, aktualisierte Dokumentation und ein geprüfter Rückfallweg vorliegen.

Dieser Plan wurde anhand des aktuellen Codes und der versionsbezogenen
Upstream-Dokumentation umgesetzt. FullCalendar 6.1.21 wurde lokal installiert,
integriert und mit den unter `_workspace/tests/adminlte4/fullcalendar-v6/`
abgelegten Prüfungen funktional getestet. Die unabhängige Abnahme steht in
`FULLCALENDAR_V6_QUALITY_REVIEW.md`.
