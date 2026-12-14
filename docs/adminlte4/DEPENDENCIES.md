# Tatsächlich geladene Frontend-Abhängigkeiten (P0)

Stand der Inventur: 22. September 2026. Die Angaben beruhen auf den
`<script>`- und `<link>`-Einbindungen der bestehenden PHP-Seiten sowie auf den
tatsächlich ausgelieferten lokalen Dateien. Ein Bibliotheksordner allein wurde
nicht als aktive Abhängigkeit gewertet.

## Prüfmethode und Grenzen

- Die Standardseiten binden `php/templates/header.php` und
  `php/templates/footer.php` ein. Diese beiden Templates bestimmen die
  Basisabhängigkeiten.
- `dashboard.php` hat einen eigenen Kopf und lädt die dort genannten Dateien
  selbst. `index.php` hat einen eigenen, kleineren Login-Stack.
- Seitenspezifische Bibliotheken wurden nur dann als aktiv erfasst, wenn die
  Seite sie direkt einbindet und ihr eigener Code deren API aufruft.
- PHP-Bedingungen können eine Einbindung abhängig von Konfiguration oder
  Ansicht unterdrücken. Die Tabelle beschreibt deshalb den durch Quellcode
  möglichen Ladepfad, nicht einen einzelnen, zur Laufzeit aufgezeichneten
  Browser-Trace.
- SHA-256 bezieht sich auf die genannte Datei im Arbeitsbaum zum oben genannten
  Zeitpunkt. Eine spätere Aktualisierung muss die Prüfsumme erneut ermitteln.

## Basisstack

`header.php` wird von allen Hauptseiten außer `index.php` und `dashboard.php`
verwendet. Es lädt CSS, Icons, Manifest, Pi.Alert-CSS und abhängig von den
Einstellungen Skin-, Theme- und Dark-Mode-Dateien. `footer.php` lädt danach
die JavaScript-Basis. `dashboard.php` wiederholt den CSS-Stack und lädt seinen
eigenen JavaScript-Stack; es bindet **kein** `adminlte.min.js` ein.

| Bibliothek | Tatsächlich geladene Datei(en), SHA-256 | Version / Lizenz / Herkunft | Seiten und Befund | Entscheidung für v4 |
| --- | --- | --- | --- | --- |
| AdminLTE | `lib/AdminLTE/dist/css/AdminLTE.min.css` `a901dbf7e56a5dcf43a3e7ddf84d63dd00e5c62539f0e2ef2282780df1b1a242`; `lib/AdminLTE/dist/js/adminlte.min.js` `b42729f850b123c0530dae9595e1e520d8e2d2db9ffb1ad8efa817e59fdeaa9b` | 2.4.18, MIT; Banner und `lib/AdminLTE/LICENSE`, ColorlibHQ/AdminLTE | CSS über Header auf Standardseiten und Dashboard; JS über Footer nur auf Standardseiten. Das JS verlangt jQuery. | V4 getrennt lokal einbinden; dessen Markup und JavaScript-API nicht mit v2 mischen. |
| Bootstrap | `lib/AdminLTE/bower_components/bootstrap/dist/css/bootstrap.min.css` `6d92dfc1700fd38cd130ad818e23bc8aef697f815b2ea5face2b5dfad22f2e11`; `.../js/bootstrap.min.js` `9ee2fcff6709e4d0d24b09ca0fc56aade12b4961ed9c43fd13b03248bfb57afe` | 3.4.1, MIT; Dateibanner (twbs/bootstrap) | CSS über Header/Dashboard, JS über Footer/Dashboard/Login. JS verlangt jQuery 1.9.1 bis kleiner 4. | Eigenen Bootstrap-5-Stack je v4-Dokument verwenden; `data-toggle`, jQuery-Plugin-Aufrufe und Klassen werden portiert. |
| jQuery | `lib/jquery-4.0.0/jquery.min.js` `39a546ea9ad97f8bfaf5d3e0e8f8556adb415e470e59007ada9759dce472adaa` | 4.0.0, MIT; offizielles vollständiges Browserbundle von `code.jquery.com` | Gemeinsame v4-Shell. Anwendungscode verwendet `$.ajax`, `$.get`, `$.getJSON`, DOM-Manipulationen und DataTables. | Exakt einmal pro v4-Seite vor jQuery-Plugins laden. |
| Pi.Alert Browserbasis | `js/pialert_common.js` `2258c331eb54bf8703bf7738083a42bfd53fd53cef887ffe46eeb096e320952f`; `js/hotkeys.js` `5c787e4982fd881851dcefb9c7f3db1c2d74c8325b14d6d8a58110bacfe66ced` | Projekteigener Code; Lizenz/Herkunft im Repository | Footer/Dashboard. `pialert_common.js` implementiert CSRF, AJAX-Fehlerbehandlung, POST-Deduplizierung, Cookies, Modale, Benachrichtigungen und Temperaturdarstellung. | Neue v4-Kopie mit identischem Request-Vertrag erstellen; global benötigte Funktionen bis zur Ablösung der Inline-Handler bereitstellen. |
| Anwendungsthemen und lokale Schrift | `css/pialert.css` `76a627c6868100fa81b73803b5476e03d563bef8b758255f3818c37afc4358ef`; `css/dark-patch.css` `a97f30d1717a9dc696964379f45d7d996079310d096f6386f2b43efe3f631972`; `css/offline-font.css` `f3bc102acfb5c8f1d1ffb520b1d37e08d4d7c3d3bc7b265a651a1dfbffa54eb6` | Projekteigene CSS-Dateien; lokale Source-Sans-3-Webfonts unter `css/font/` | Header/Dashboard; Dark-Patch abhängig von `setting_darkmode`, Theme-CSS abhängig von Theme-Einstellung. | Themewerte behalten, CSS für v4 neu zuordnen. Fontdateien und CSS-Pfade lokal testen. |
| AdminLTE-Skins | dynamisch `lib/AdminLTE/dist/css/skins/<setting_skin>.min.css`, Fallback `skin-blue.min.css` | Bestandteil AdminLTE 2.4.18, MIT | Header/Dashboard, abhängig von Konfigurationsdateien | Nicht übernehmen als v2-Skin; bestehende Benutzerauswahl semantisch auf das v4-Theme abbilden. |

### Tatsächliche Ladeduplikate und Reihenfolgeprobleme

- `networkSettings.php:369` lädt jQuery vor seinem eigenen Inline-Skript und
  erhält über `footer.php` anschließend dieselbe jQuery-Datei erneut.
- `devices.php` und `icmpmonitor.php` können in bedingten Ansichten ebenfalls
  jQuery vorzeitig laden; ihre Standardseite erhält zusätzlich die Footer-Datei.
- `dashboard.php` lädt jQuery, Bootstrap, DataTables und `pialert_common.js`
  im `<head>`. Es lädt kein AdminLTE-JavaScript, verwendet aber weiterhin das
  AdminLTE-2-HTML/CSS.

Für v4 ist eine Seitendefinition mit genau einem Owner für jede Bibliothek
erforderlich. Die bestehende Ladeordnung darf nicht blind in neue Templates
kopiert werden.

## Aktiv verwendete Komponenten

| Bibliothek | Geladene Datei(en), SHA-256 | Version / Lizenz / Herkunft | Aktive Seiten und API-Vertrag | V4-Relevanz |
| --- | --- | --- | --- | --- |
| DataTables Kern | `lib/datatables/datatables.net-3.1.2/dataTables.min.js` `2050bcff007823d21472681c2e74b1eaf96893830a92acf9f6bb961a58f5c617` | 3.1.2, MIT; offizielles DataTables-CDN, SpryMedia | `dashboard`, `devices`, `devicesEvents`, `deviceDetails`, `services`, `serviceDetails`, `icmpmonitor`, `icmpmonitorDetails`, `journal`. Verwendet `DataTable()`, AJAX-`url().load()`, Renderer, Spalten, Paging und `length.dt`/`order.dt`/`search.dt`. | Gemeinsam mit exakt demselben Adapterstand laden; Zweier-Sortierfolge zentral vor der Initialisierung setzen. |
| DataTables Bootstrap-5-Adapter | JS `lib/datatables/datatables.net-bs5-3.1.2/js/dataTables.bootstrap5.min.js` `1806022582576a6ee8a1922881d26c939e85e7c99962ae287ab729e9a4796a33`; CSS `lib/datatables/datatables.net-bs5-3.1.2/css/dataTables.bootstrap5.min.css` `5ff84d5553f3a60b4927ae5732c2e3799d10c348f10d5b5ebf49f0035352aa05` | 3.1.2, MIT; offizielles DataTables-CDN, SpryMedia | Auf denselben neun Seiten direkt eingebunden. | Keine ältere Core- oder Adaptergeneration parallel laden. |
| iCheck | Keine aktiven Dateien; archiviert unter `_archive/icheck-1.0.3-2026-09-26/` | Ehemals 1.0.3, MIT | Am 26.09.2026 vollständig aus dem aktiven Frontend entfernt. ICMP-Dialog nutzt native Bootstrap-Checkboxen mit farbigen Zuständen. | Keine iCheck-/jQuery-Plugin-Abhängigkeit mehr. Siehe `ICHECK_REMOVAL_REVIEW.md`. |
| Chart.js | `lib/chart.js-4.5.1/chart.umd.js` `ecc3cd1eeb8c34d2178e3f59fd63ec5a3d84358c11730af0b9958dc886d7652a` | 4.5.1, MIT; lokales Bundle mit `LICENSE.md` und `SHA256SUMS` | `dashboard`, `devices`, `deviceDetails`, `services`, `serviceDetails`, `icmpmonitor`, `icmpmonitorDetails`, `presence` sowie `js/graph_online_history.js`; API `new Chart(...)`. | Keine AdminLTE- oder jQuery-Abhängigkeit. Die nicht mehr geladene 3.0.2-Kopie liegt unter `_archive/chartjs-3.0.2-2026-09-26/`. |
| Moment.js | `_archive/fullcalendar-v3-2026-09-26/legacy-calendar/moment-2.24.0/moment.js` | 2.24.0, MIT | Nur im archivierten v3-Rückfallbestand; keine aktive Kalender- oder Detailseite lädt Moment. | Nicht mehr Teil des aktiven Kalenderstacks. |
| FullCalendar | `lib/fullcalendar-6.1.21/index.global.min.js` `4e72ff169af857bbb8fee626364949d570424b00df36c01bd087a9580371515e`; Locales `d61d2f1f79d163dc5ade865ef825ec7ded1b9774b1ef67dceaea61c2bf91e5d1` | 6.1.21, MIT; lokales NPM-Bundle mit `LICENSE.txt`, `SOURCE.md`, `SHA256SUMS` | `deviceDetails.php`; `timeGridMonth/Week/Day`, Funktionsquelle, lokale Zeitzone. | Vanilla-JS-API; keine Moment- oder jQuery-Plugin-Abhängigkeit. |
| FullCalendar Scheduler | `lib/fullcalendar-scheduler-6.1.21/index.global.min.js` `6edb4865984459a31a5b4708f8b41fdaa4e7c3e0231a99680d6f50ced9006a98` | 6.1.21, Premium-Tri-Lizenz; Pi.Alert wählt GPLv3, `LICENSE.md`, kompletter GPLv3-Text, `SOURCE.md`, `SHA256SUMS` | Nur `presence.php`; `resourceTimelineMonth/Week/Day`, Jahr/Quartal intern, GPL-Schlüssel. | Premium-Bundle enthält Core; nicht zusammen mit Standard-Bundle laden. |
| Coloris | `lib/coloris-0.25.0/coloris.min.js` `54bb59eb7e4300294c7a8623258c8937ff71ab87e2c3299ef189f822145fd0b9`; CSS `b5e003381340500620df07a09b982abbfe1a848f9ca7efc4f3b3d91f89b9d83d` | 0.25.0, MIT; Originalprojekt `mdbassit/Coloris`, lokales `SOURCE.md`, `LICENSE`, `version`, `SHA256SUMS` | `journal.php`, `reports.php`, `deviceDetails.php`, `icmpmonitorDetails.php`; `Coloris({...})` und `Coloris.wrap(input)` für dynamische Felder. | Vanilla-JS, keine jQuery-Abhängigkeit. Bootstrap-Modal-Fokus, Enter/Escape und mobile Pickerbreite sind integriert und synthetisch geprüft. |

Die in `presence.php` verwendete Ressourcen-Timeline gehört auch in der
aktuellen FullCalendar-Dokumentation zu [FullCalendar Premium](https://fullcalendar.io/docs/timeline-view).
Die [v7-Lizenz](https://fullcalendar.io/license) unterscheidet diese Plugins
von den freien Standardfunktionen und verwendet für passende Open-Source-Projekte
AGPLv3 statt des bisherigen GPLv3-Schlüssels. Darum bleibt die vorhandene
Kombination aus FullCalendar 3.10.5 und Scheduler 3.10.4 während der
AdminLTE-Migration festgepinnt; ihre Lizenzvoraussetzungen und die tatsächliche
Timeline-Funktion werden gesondert geprüft. Ein v7-Upgrade wäre eine eigene
API- und Lizenzentscheidung.

## Aktiv geladene Iconfamilien

| Familie | Datei, SHA-256 | Ermittelter Stand / Lizenz | Befund |
| --- | --- | --- | --- |
| Bootstrap Icons | `front/lib/bootstrap-icons-1.13.1/font/bootstrap-icons.min.css` `a5d6387a32ca3baec4d02336b5b3edab50c9dd518355576a011ea3dd9c1d884e` | 1.13.1, MIT; lokale `LICENSE` und `package.json` | Lokal gepinnte v4-Iconfont für Shell und Seiten. Die bisherige 1.11.2-Kopie liegt außerhalb des Webroots unter `_archive/adminlte2-2026-09-23/retired-v4-assets/`. |
| Font Awesome | `front/lib/font-awesome-7.3.1/css/all.min.css` `e0b69df26e19596d4b81bf7eb0c54b6047e7221ec18d5d4d40c11eefd3ef8a4b` | **Free 7.3.1** aus dem verifizierten offiziellen npm-Paket; Icons CC BY 4.0, Webfonts SIL OFL 1.1, CSS-Code MIT laut `LICENSE.txt` | Lokal geladene Free-Stile für Header, Dashboard, Login und Aktions-Icons; `all.min.css` referenziert die vier mitgelieferten WOFF2-Dateien einschließlich `fa-v4compatibility.woff2`. Der Aktions-Icon-Katalog wird aus diesem Paket erzeugt. Die frühere 6.5.2-Kopie liegt im Rollback-Verzeichnis und im Archiv außerhalb des Webroots. |
| Ionicons | `.../Ionicons/css/ionicons.min.css` `49d470cf6a1752308180dc337c38bb0d1b94775c9f7078326c36c2cf809a67af` | 4.5.10-1 laut CSS-Banner; Lizenzdatei vorhanden | Header/Dashboard/Login. |
| Material Design Icons | `.../material-design-icons/css/materialdesignicons.min.css` `03fe3caba05e65b14e4035139eee89b12be87cd0bcf342ac3886770eec3a9962` | **7.4.47** laut `?v=7.4.47` in den `@font-face`-URLs der geladenen CSS-Datei; lokale `LICENSE` vorhanden | Header/Dashboard, insbesondere `mdi-pi-hole`. Die referenzierte lokale WOFF2-Datei ist vorhanden. Relative Fontpfade müssen in v4 erhalten bleiben. |

## Vorhanden, aber derzeit nicht als aktive Anwendungskomponente belegt

Die folgenden Pakete liegen unter `front/lib/AdminLTE/`, aber es gibt keine
direkte `<script>`-/`<link>`-Einbindung durch die Hauptseiten und keine eigene
Initialisierung mittels der jeweiligen API: Select2, Bootstrap Datepicker,
ion.rangeSlider, seiyria-bootstrap-slider, FastClick, Morris, jQuery SlimScroll,
Sparkline, jQuery Knob, Bootstrap WYSIHTML5 und jQuery UI.

Auch im separaten Ordner `front/lib/fullcalendar-scheduler/lib/` vorhandene
`jquery.min.js`, `jquery-ui.min.js`, `moment.min.js` und `gcal.min.js` werden
von `presence.php` nicht eingebunden. Die Seite verwendet statt dessen die
AdminLTE-Varianten von jQuery, Moment und FullCalendar. Diese Dateien sind bis
zu einem nachgewiesenen Laufzeitpfad lediglich mitgeliefert und werden nicht in
den v4-Abhängigkeitsumfang übernommen.

AdminLTE-Alternativ-CSS (`dist/css/alt/`), Demo-JavaScript, die restlichen
AdminLTE-Plugins und Beispielbilder wurden ebenfalls nicht als aktive
Anwendungsabhängigkeiten festgestellt.

## Abhängigkeiten außerhalb von Bibliotheken

- Das Manifest `img/manifest.json` wird durch Header und Dashboard geladen. Es
  enthält derzeit kein `id`, `start_url` oder `scope`; der Icon-Eintrag hat eine
  leere Quelle. Dies ist ein PWA-Vertrag, keine AdminLTE-Bibliothek.
- `js/static_reload.js` und `js/static_stop_spinner.js` sind projektinterne
  Skripte für Status-/Neustartseiten. Sie werden nicht durch die 17
  Hauptseiten-Einbindungen geladen, gehören aber bei separaten Statusansichten
  zur Browserlogik.
- `css/dark-patch-cal.css` wird von Seiten mit FullCalendar bei aktiviertem
  Dark Mode nachgeladen. SHA-256:
  `531f89af1e6c3a7e880ad83b8f03f971e7b41991f807dfc30dc8b445deee7853`.

## Migrationsrelevante Entscheidungen

1. Die v4-Seiten erhalten eigene, lokal versionierte Assetpfade. Bootstrap 3,
   AdminLTE 2 und ihr DataTables-Bootstrap-3-Adapter werden in keinem v4-
   Dokument geladen.
2. jQuery 4.0.0 bleibt Bestandteil des v4-Stacks, weil DataTables und der gemeinsame Anwendungscode daran hängen.
   FullCalendar 6 und die nativen Bootstrap-Checkboxen benötigen kein jQuery.
3. Versionswechsel von Chart.js, Coloris, FullCalendar/Scheduler, DataTables
   oder jQuery bleiben eigenständige Pakete und sind nicht durch einen
   AdminLTE-Download abgedeckt.
4. Vor der v4-Integration wird für jede geladene CSS-Datei mit Webfonts und
   Bildern die tatsächliche Browseranforderung geprüft. CSS-Prüfsummen allein
   decken nicht die referenzierten Binärdateien ab.
