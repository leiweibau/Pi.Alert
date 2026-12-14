# Qualitätsabnahme: Coloris 0.25.0

Stand: 26. September 2026. Status: **abgenommen im dokumentierten Prüfumfang**.

Die Umsetzung erfolgt durch den angeforderten GPT-5.6-sol-Agenten mit
Reasoning medium. Der Hauptagent prüft Code und Browserfunktionen unabhängig
in einer getrennten synthetischen Laufzeitkopie.

## Unabhängige Prüfungen

- Eigene Fixture `/tmp/pialert-coloris025-root`, PHP 8817, Chromium/CDP 9287.
- **42/42 unabhängige Browserprüfungen bestanden:** Journal, Berichte,
  Geräte- und ICMP-Details jeweils bei 1440×1000 und 390×844. Geprüft wurden
  gepinnte Assets und jQuery-Version, dynamische Farbfelder, Fokus, tatsächliche
  Pickergrenzen, echte Texteingabe mit Enter sowie Escape mit Rücknahme und
  offen bleibendem Elterndialog. Keine Laufzeitfehler oder externen Seitenanfragen.
- Screenshots von Berichten mobil und Gerätedetails am Desktop zusätzlich
  visuell geprüft. Die Testprozesse des Hauptagenten wurden danach beendet.
- Integrität der lokalen Coloris-Dateien anhand des Manifests geprüft.
- JavaScript, CSS und MIT-Lizenz zusätzlich unabhängig direkt vom offiziellen
  Tag `mdbassit/Coloris/v0.25.0` abgerufen und bytegenau per SHA-256 verglichen.
  Alle drei Dateien stimmen überein.
- Vor Umsetzung 262 Bestandsdateien separat erfasst, darunter jQuery,
  FullCalendar und die letzte Tooltip-Korrektur. Alle Inhalte unverändert;
  lediglich die drei Chart.js-3.0.2-Dateien wurden auf Nutzerwunsch archiviert.
- Syntaxprüfung der drei geänderten Anwendungsskripte und fünf PHP-Dateien
  bestanden.

Originalnachweise unter
[`root-review/`](../../_workspace/tests/adminlte4/coloris-025/root-review/).

## Reviewbefunde

Der erste integrierte Tastaturlauf deckte ein Fokusproblem im Journal-Modal
auf: Der Fokus wechselte vom Farbfeld zum Schließen-Button des Modals. Enter
konnte dadurch die neue Coloris-Funktion zum Bestätigen nicht zuverlässig
bedienen. Der Picker wird jetzt in das jeweilige Modal eingehängt; Escape
wird am Picker abgefangen und setzt den Farbwert zurück. Die unabhängige
Wiederholung mit tatsächlicher Texteingabe und Tastendrücken besteht.

Zusätzlich ragte der mobile Picker im Berichtsmodal links aus dem Viewport.
Die mobilen Regeln verwenden jetzt passende Breiten und feste horizontale
Abstände ohne Transform. Der zunächst falsch auf einen Nachfahren begrenzte
Selektor für Geräteaktionen wurde korrigiert. Alle vier Seiten bestehen nun
die Prüfung des tatsächlichen Pickerrechtecks.

Ein weiterer vermeintlicher vertikaler Überstand entstand nur durch einen
Prüfskript-Klick während einer laufenden Scrollanimation. Die Probe wartet
nun durch sofortiges Scrollen auf die endgültige Position vor dem Öffnen.

## Zusätzlich angeforderte Bereinigung: Chart.js 3.0.2

Alle aktiven PHP-Seiten laden bereits Chart.js 4.5.1. Version 3.0.2 wurde nach
Restverwendungsprüfung aus `front/lib/` nach
`_archive/chartjs-3.0.2-2026-09-26/chart.js-3.0.2/` archiviert.
Das ursprüngliche SHA-256-Manifest besteht weiterhin; die historische statische
Vergleichsprobe lädt jetzt den Archivpfad. Historische URL-Muster im
Upgrade-Prüfskript bleiben für alte Laufzeitkopien erhalten.
Aktive Chart.js-Einbindungen und gespeicherte Daten wurden nicht verändert.

## Abschluss und ergänzende Agentenprüfung

Der angeforderte GPT-5.6-sol-Agent hat die Umsetzung abgeschlossen. Sein Lauf
besteht alle acht Kombinationen aus vier Seiten und Desktop/Mobil.
**Journal und Berichte speichern Farben über das echte Backend der
synthetischen Fixture und laden sie nach Seitenneuladen unverändert wieder.**
Die Speicherpfade der Geräte-/ICMP-Aktionen wurden nicht gesondert erneut
abgenommen; dort wurden Farbfeldintegration und Tastaturbedienung geprüft.

Nachweis: [`sol-run/results.json`](../../_workspace/tests/adminlte4/coloris-025/sol-run/results.json).
Die vollständige Rückfallsicherung besteht die unabhängige Manifestprüfung
mit 25/25 Dateien. Coloris 0.24.0 liegt außerhalb des aktiven Webroots unter
`_archive/coloris-0.24.0-2026-09-26/`. In `front/` bestehen keine Verweise mehr
auf Coloris 0.24.0 oder Chart.js 3.0.2.

**Ergebnis:** Coloris 0.25.0 ist auf allen vier Seiten integriert. Die im Review
gefundenen Fokus- und Mobilprobleme sind behoben. jQuery bleibt unverändert
3.6.2; FullCalendar einschließlich Tooltip-Korrektur und alle anderen aktiven
Bibliotheken sind inhaltlich unverändert. Produktionsdaten wurden nicht
verändert. Die zusätzlich gewünschte Portanzeige auf Servicekarten betrifft
nur die HTML-Ausgabe in `front/services.php` und ist unabhängig von Coloris.

Prüfgrenzen: Chromium 153; mobile Viewport-Simulation statt realer Geräte.
Weitere Browserengines und Screenreader wurden nicht geprüft. Die unabhängige
und die Agentenprüfung überschneiden sich und werden nicht zu einer Zahl
verschiedener Funktionen addiert.
