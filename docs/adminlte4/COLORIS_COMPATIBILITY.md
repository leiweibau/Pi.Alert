# Coloris-Kompatibilität für AdminLTE 4

Stand: 26. September 2026

## Aktiver Stand

Die vier produktiven Coloris-Seiten verwenden Coloris 0.25.0 aus
`front/lib/coloris-0.25.0/`:

- `journal.php` und `reports.php` für Farbfelder in Bootstrap-5-Modals;
- `deviceDetails.php` und `icmpmonitorDetails.php` für dynamische Aktionsfarben;
- `Coloris({...})` für die Seitenkonfiguration und `Coloris.wrap(input)` für
  nachträglich erzeugte Felder.

Die Laufzeitdateien stammen direkt aus dem Originalprojekt
`mdbassit/Coloris` am Tag `v0.25.0`, nicht aus dem separaten NPM-Fork. Die
Version bringt die Übernahme der gewählten Farbe und das Schließen mit Enter
sowie eine Korrektur beim Schließen innerhalb eines Dialogs.

## Herkunft, Lizenz und Integrität

| Datei | Bytes | SHA-256 |
| --- | ---: | --- |
| `coloris.min.js` | 14295 | `54bb59eb7e4300294c7a8623258c8937ff71ab87e2c3299ef189f822145fd0b9` |
| `coloris.min.css` | 8506 | `b5e003381340500620df07a09b982abbfe1a848f9ca7efc4f3b3d91f89b9d83d` |
| `LICENSE` | 1071 | `d4c8ecd8b83c06b41b64083ef41f10e89e59ef194ac91cfed94770aaae33f9de` |
| `SOURCE.md` | 464 | `be072404d39aac62e8f4a2b9928b7b02138c4f398b793cce4e7711265bbbb3a0` |
| `version` | 7 | `4b67cac8ce2a6e82a4e11ba210c84b4adfc72db7f4629785f7d3d09d6147795d` |

Coloris steht unter MIT; der mitgelieferte Lizenztext nennt Mohammed Bassit.
`SOURCE.md` hält Projekt, Release, Tag-Commit und Dateipfade dauerhaft fest.

```sh
cd front/lib/coloris-0.25.0
sha256sum -c SHA256SUMS
```

## Bootstrap-Modal- und Tastaturintegration

Journal und Reports setzen das jeweilige Farbmodal als `parent`. Dadurch liegt
der Picker im Fokusbereich des Bootstrap-Modals. `focusInput` und `selectInput`
sorgen dafür, dass echte Tastatureingaben im Coloris-Feld bleiben. Enter wird
von Coloris 0.25.0 verarbeitet und behält die Farbe. Ein kleiner Seitenadapter
fängt Escape am Picker ab, ruft die öffentliche API `Coloris.close(true)` auf
und verhindert, dass dasselbe Escape zusätzlich das übergeordnete
Bootstrap-Modal schließt.

Die Detailseiten aktivieren ebenfalls `focusInput` und `selectInput`.
Dynamische Aktionsfelder werden weiterhin einzeln mit `Coloris.wrap(input)`
registriert. Mobile Seiten-CSS setzt horizontale Innenabstände ohne Transform,
damit der Pill-Picker vollständig im 390-Pixel-Viewport bleibt und seine
internen Koordinaten unverändert funktionieren.

## Reproduzierbare Prüfung

Die Fixture enthält ausschließlich synthetische Daten:

```sh
python3 _workspace/tests/adminlte4/build_synthetic_fixture.py \
  --target /tmp/pialert-coloris025-sol --force --anchor-date 2026-09-26
PHP_CLI_SERVER_WORKERS=8 php -S 127.0.0.1:8819 \
  -t /tmp/pialert-coloris025-sol/front
chromium --headless=new --no-sandbox --disable-gpu \
  --remote-debugging-port=9289 \
  --user-data-dir=/tmp/pialert-coloris025-sol-chromium-final about:blank
TEST_PORT=8819 CDP_PORT=9289 \
  ARTIFACT_DIR=/tmp/pialert-coloris025-sol-artifacts-final \
  node _workspace/tests/adminlte4/coloris/coloris_025_browser.mjs
```

Der Lauf prüft alle vier Seiten bei 1440 × 1000 und 390 × 844 Pixeln:

- vorhandene und dynamisch erzeugte, gewrappte Farbfelder;
- Farbauswahl, echtes Enter und Escape mit Wiederherstellung;
- offene Bootstrap-Farbmodals nach Enter und Escape;
- Speichern und erneutes Laden von Journal- und Reportfarben über die echte
  Fixture-Datenbank;
- horizontalen Seitenüberlauf sowie HTTP-, Netzwerk-, Console- und
  JavaScriptfehler.

Das Ergebnis war `pass` in allen acht Seiten-/Viewport-Kombinationen. Die
dauerhaften Ergebnisse und Screenshots liegen unter
`_workspace/tests/adminlte4/coloris-025/sol-run/`. Eine unabhängige zweite
Probe liegt unter `_workspace/tests/adminlte4/coloris-025/root-review/`.
Produktive Daten wurden nicht geschrieben.

## Archiv und Rückfall

Coloris 0.24.0 liegt nach abgeschlossener Prüfung außerhalb des Webroots unter
`_archive/coloris-0.24.0-2026-09-26/`. Der vollständige Voränderungsstand,
Prüfsummen und die Rückfallanleitung liegen unter
`_workspace/rollback/coloris-024-pre-025/`.

## Geänderte Bereiche

- Vendorpaket: `front/lib/coloris-0.25.0/`;
- Einbindungen: `front/journal.php`, `front/reports.php`,
  `front/deviceDetails.php`, `front/icmpmonitorDetails.php` und der
  Cache-Suffix in `front/php/bootstrap.php`;
- Integration: `front/js/journal.js`, `front/js/reports.js`,
  `front/js/entity-actions-editor.js` sowie die zugehörigen drei
  Seiten-Stylesheets;
- Tests: `_workspace/tests/adminlte4/coloris/compatibility.html`,
  `coloris_025_browser.mjs`, `entity_actions_visual.html` und die dauerhaften
  Artefakte unter `_workspace/tests/adminlte4/coloris-025/`;
- Dokumentation: diese Datei sowie `DEPENDENCIES.md`, `DOM_CONTRACTS.md`,
  `FEATURE_MATRIX.md`, `JOURNAL_PAGE.md`, `REPORTS_PAGE.md` und `STATUS.md`.

Nicht abgedeckt sind reale Android-/iOS-Geräte, Screenreader und eine zweite
Browser-Engine. Die automatisierte Prüfung verwendet Chromium 153.
