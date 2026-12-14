# v4-Oberflächeneinstellungen

Die AdminLTE-4-Oberfläche verwendet `config/setting_ui_v4.json` beziehungsweise
bis zum ersten Speichern `config/setting_ui_v4.default.json`
für konfigurierbare Devices- und ICMP-Spalten, deren Seitengröße und Sortierung sowie Sprache,
Theme, Darkmode, alternative Status-Badge-Farben, Aktivitätsverlauf, Favicon, Sidebar-/Header-Farbe, Pi-hole-URL, Header-Widgets und die Sichtbarkeit von Einstellungen, Netzwerk, Ereignissen, Journal und Reports in der Sidebar sowie von Einstellungen, Journal und Reports im Popupmenü. Es gibt dafür keine
Datenbankabfrage und keine Änderung an den bestehenden Queries oder Endpunkten.

Solange die persönliche Datei fehlt, werden ausschließlich die mitgelieferten
Standardwerte aus `setting_ui_v4.default.json` gelesen, einschließlich Sprache
`en_us`, Standardtheme sowie v4-Vorgaben für Spalten, Widgets, Seitengröße und
Sortierung. Alte `setting_*`-Dateien werden nicht migriert; auch die bisherigen
`Front_Devices_*`-Datenbankparameter werden dafür nicht gelesen.
Erst das erste Speichern legt `setting_ui_v4.json` an. Danach ist diese Datei
für v4 maßgeblich; vorhandene persönliche v4-Einstellungen bleiben erhalten.
Die Altoberfläche bleibt im Rollback-Archiv erhalten. Die Headerkarten der
aktiven Seiten verwenden die v4-Widgetwerte.

Die Datei hat Schema `15` und eine monoton steigende `revision`. Bereits
vorhandene Schema-1-Dateien werden beim Lesen ohne Schreibzugriff auf die
neutralen Standardfarben (`body-secondary`/`body`) abgebildet. Schema 1 und 2
verwerfen dabei alte Theme-Werte; Schema 3 erhält beim Lesen `standard` als
neuen Theme-Wert. Schema 4 erhält beim Lesen ohne Dateischreibzugriff die
ICMP-Tabellenvorgaben; Schema 6 erhält den standardmäßig aktivierten
Aktivitätsverlauf. Schema 7 erhält beim Lesen das Standard-Favicon. Schema 8
erhält beide standardmäßig sichtbaren Einstellungslinks. Schema 9 erhält die
standardmäßig deaktivierten alternativen Status-Badge-Farben. Schema 10 erhält
den standardmäßig sichtbaren Netzwerk-Eintrag in der Sidebar. Schema 11 ergänzt
den ebenfalls standardmäßig sichtbaren Ereignisse-Eintrag. Schema 12 ergänzt
den Sidebar- und Popup-Eintrag für Reports, beide standardmäßig sichtbar.
Schema 13 erhält die Geräteansicht `interfaces` und die zunächst ausgeblendete
Zuordnungsspalte. Schema 14 erhält die Journal-Schalter: Sidebar sichtbar,
Popupmenü ausgeblendet. Diese Migrationen erfolgen beim Lesen im Speicher;
der nächste reguläre Speichervorgang schreibt Schema 15.
Spalten und Sortierung werden mit stabilen IDs wie `MACAddress` gespeichert. Eine zentrale
Registry in `front/php/ui-settings.php` ordnet Devices-IDs den 19 Positionen
und ICMP-IDs den zehn Positionen der unveränderten Backendantwort beziehungsweise
der UI-Aktionsspalte zu. Die technischen Devices-Spalten `LastIPOrder`,
`ScanSource`, `Rowid` und `NmapQueue` sowie die technischen ICMP-Spalten
`AlertDown`, `StatusCode` und `Rowid` sind immer unsichtbar. Bei ICMP bleiben
Name, Status und Aktionen sichtbar; IP, Favorit, Antwortzeit und Scanzeit sind
über die Oberflächenseite wählbar. Der Speichervorgang
validiert die vollständige Struktur, sperrt eine separate Lockdatei, prüft bei
Formularen die Revision und ersetzt die Konfigurationsdatei atomar über eine
temporäre Datei im selben Verzeichnis. Datei und Lock haben Modus `0640`.
Eine beschädigte vorhandene Konfiguration wird nicht stillschweigend
überschrieben, sondern als Fehler gemeldet.

AdminLTE 4 enthält keine direkt übernehmbaren `skin-*`-Dateien aus v2. Ein
bereits importierter Skin-Wert bleibt im Dateiformat erhalten, damit frühere
v4-Konfigurationen lesbar bleiben; er beeinflusst die v4-Farben nicht mehr.
Statt der klassischen Skin-Auswahl bietet das Formular die Themes `Standard`
und `Glas` sowie zwei unabhängige Farbfelder für Sidebar und Header. `Glas`
wird ausschließlich durch ausdrückliche Auswahl aktiviert. Sidebar- und
Header-Farben sowie Darkmode bleiben unabhängig gespeichert. Wählbar sind
neutrale Standardfarben und die optionale AdminLTE-4.10.1-Farbpalette; nur bekannte Namen werden
angenommen. Die Bootstrap-Akzentfarben sind aus der Auswahlliste entfernt,
bleiben aber für bereits gespeicherte Werte lesbar. Die Hintergrundklasse und
der passende Textmodus werden für jedes Element kombiniert. Das Benutzermenü
verwendet passend dazu `pialertLogoBlack.png` oder `pialertLogoWhite.png`, auch
in der Live-Vorschau. Der Header bleibt beim Scrollen durch AdminLTEs
`fixed-header`-Layout sichtbar. Darkmode steuert im Standardtheme das globale
`data-bs-theme`; `Glas` verwendet immer den dunklen Farbmodus. Die
Einstellungsseite zeigt Änderungen sofort als Vorschau.
Die v4-eigene ColorMode-Automatik ist für diese serverseitig
verwaltete Konfiguration deaktiviert, damit ein früherer `lte-theme`-Wert im
Browser die Datei nicht überstimmt.

Die bisherige Karte „Darstellung“ ist in die Karten „Sprache“ und „Farben und
Themes“ aufgeteilt. Die Sprachauswahl steht allein in der ersten Karte; Theme,
Dunkelmodus, Sidebar- und Headerfarben sowie Bedienungshilfen stehen in der zweiten.
„Dunkelmodus“ ist dort eine Abschnittsüberschrift; der Schalter darunter ist
mit „aktivieren“ beschriftet.

Unter „Farben und Themes“ → „Bedienungshilfen“ lässt sich „Alternative Status Badge
Farben“ (`appearance.high_contrast_status_badges`) einschalten.
Nur die Online-, Down- und Offline-Status-Badges in den Gerätelisten erhalten
unterschiedliche Helligkeitsstufen in Grün, Rot und Grau. Neue Geräte behalten
ihre bisherige Kennzeichnung. Symbole und Beschriftungen bleiben unverändert.
Der Schalter ist standardmäßig aus.

Unter „Anzeigen“ → „Schaltflächen/Elemente konfigurieren“ stehen Gruppen ohne
Umrandung in einem dreispaltigen Raster ab Desktopbreite. „Einstellungen“,
„Journal“ und „Reports“ haben je einen Sidebar- und einen Popup-Schalter, „Netzwerk“ und
„Ereignisse“ je einen Sidebar-Schalter.
Die Gruppe „Temperatur“ bietet dieselben Einheiten °C, °F und K wie das
Benutzermenü. Die Auswahl wird sofort im Browser gespeichert und mit der Auswahl
im Benutzermenü sowie der Temperaturanzeige synchronisiert. Ein kurzer Hinweis
erklärt, dass die Sidebar bei erkanntem Temperatursensor die Temperatur des
Geräts anzeigt, auf dem Pi.Alert läuft.
Die Navigationsschalter sind standardmäßig an, außer „Journal“ im Popupmenü.
Die Journal-Schalter (`appearance.journal_sidebar` und `appearance.journal_popup`)
lassen sich unabhängig voneinander speichern. Der Menüeintrag heißt auf Deutsch
„Journal“; im Popupmenü zeigt er zusätzlich das bestehende Tastenkürzel `(J)`.
In der Sidebar heißt der Reports-Link
„Reports“, im Popupmenü auf Deutsch „Meldungen anzeigen“. Eine weitere Gruppe
heißt „Pi-hole-Schaltfläche“ und enthält ein mit „URL“ beschriftetes Eingabefeld;
ein leeres Feld blendet dessen Header-Schaltfläche
aus. Das Ausblenden eines Sidebar-Eintrags ändert nur die Navigation; die
jeweilige Seite bleibt über ihre URL erreichbar.

Der Aktivitätsverlauf steht als weitere Gruppe mit Schalter im selben Raster.
Sein lokalisiertes Label nennt Geräte, ICMP und Anwesenheit als betroffene Bereiche.
Die Änderung wird nach Bestätigung sofort gespeichert und als
`appearance.activity_history` im UI-JSON geführt.
Die Default-Datei und ältere persönliche JSON-Dateien ohne dieses Feld starten
mit aktiviertem Verlauf. Der bisherige Marker `setting_noonlinehistorygraph`
wird weder gelesen noch beim Update aus `db` übernommen.

Das Favicon wird als `appearance.favicon` gespeichert. Die GUI-Auswahl bietet
lokale Bilder, entsprechende GitHub-URLs und ein Feld für eine eigene HTTP(S)-URL
mit Livevorschau. Externe Bilder werden nur bei entsprechender Auswahl geladen.
Der alte Marker `setting_favicon` wird nicht gelesen oder beim Update verschoben;
ältere UI-JSON-Dateien erhalten das lokale blaue Favicon als Standard. Eigene
URLs dürfen keine Zugangsdaten oder Steuerzeichen enthalten.

Die Seite `ui_settings.php` bietet einen transaktionalen Formular-POST für
Spalten und Darstellung. Der authentifizierte Endpunkt
`php/server/v4_ui_settings.php` stellt `GET action=get` und
`POST action=save` mit JSON-Patches für die automatische DataTables-Persistenz
bereit. POST verlangt den bestehenden CSRF-Token; optionale Revisionen
verhindern veraltete Updates. Unangemeldete Aufrufe erhalten 401, ungültige
Werte 422 und veraltete Revisionen 409. Die Datei liegt außerhalb des Webroots.

Die Update-Archivextraktion schließt nur die persönliche
`config/setting_ui_v4.json` aus. Die mitgelieferte Default-Datei wird bei
Installationen und Updates aktualisiert und mit `root:root`/`0644` geschützt;
die persönliche Datei bleibt auf `www-data:www-data`/`0640`. Der Download der
UI-Einstellungen liefert bei fehlender persönlicher Datei den gültigen Default.
Beim Update werden aus alten `db/setting_*`-Dateien nur noch die weiterhin
genutzten Betriebsmarker `setting_stoppialert` nach `config`
verschoben, sofern dort noch keine Datei
gleichen Namens liegt. Beide UI-JSON-Dateien und sonstige Altmarker werden
nicht verschoben oder überschrieben; `setting_stoparpscan` bleibt in `db`.

Prüfungen: `_workspace/tests/adminlte4/ui_settings_test.php` deckt Default-Fallback,
Spaltenzuordnung, Speichern, Rechte, ungültige Werte, Revision und beschädigte
Datei sowie Schema-1-bis-14-Migration, unabhängige Journal-Schalter, Theme-Werte und Farbnamen ab.
`_workspace/tests/adminlte4/icmp_columns_browser.mjs` prüft gegen synthetische
Daten die Formularspeicherung, DataTables-Sichtbarkeit und Sortierpersistenz.
`browser_ui_colors.mjs` prüft Hell-/Dunkelvorschau und Farbauswahl;
`browser_glass_theme.mjs` prüft das Opt-in, den Roundtrip, Breakpoints und den
Rückwechsel zu Standard. `browser_v4.mjs` prüft zusätzlich Platzierung und
Bestätigungsfluss des Aktivitätsverlauf-Schalters ohne echten Backend-Schreibzugriff.
HTTP-Tests decken Authentifizierung, CSRF, Validierung und Revision ab.
Andere Browser-Engines und reale Mobilgeräte sind noch offen.
