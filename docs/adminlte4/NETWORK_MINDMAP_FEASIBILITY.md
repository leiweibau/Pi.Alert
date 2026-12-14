# Machbarkeitsstudie: grafische Netzwerkansicht

Stand: 27. September 2026

## Ziel und Ergebnis

Eine zusätzliche Ansicht im Stil einer Mindmap ist mit den vorhandenen Daten machbar. Die Tabelle auf `front/network.php` bleibt erhalten und wird beim ersten Aufruf weiterhin angezeigt. Ein Umschalter „Tabelle | Grafik“ kann die Darstellung auf derselben Seite wechseln.

Empfohlen wird ein **gerichtetes, hierarchisches Diagramm** mit Netzwerkgruppen, Infrastrukturknoten und zugeordneten Geräten. Es soll konfigurierten Beziehungen folgen; die Daten belegen keine automatisch erkannte physische Verkabelung. Für die erste Umsetzung eignet sich [vis-network](https://visjs.github.io/vis-network/docs/network/layout.html) mit Layout von links nach rechts und abgeschalteter Physiksimulation. Die Bibliothek bietet bereits Zoom, Verschieben, Auswahl und Navigation; ein [Standalone-Build](https://github.com/visjs/vis-network) lässt sich wie die anderen Frontend-Bibliotheken lokal ausliefern. Version 10.1.1 war am Stichtag die [aktuelle GitHub-Veröffentlichung](https://github.com/visjs/vis-network/releases). Der Quellcode ist wahlweise unter [MIT oder Apache 2.0](https://github.com/visjs/vis-network) lizenziert; für Pi.Alert kann die MIT-Option mit Copyright-Hinweis verwendet werden.

## Vorhandene Daten und Regeln

`front/network.php` erzeugt derzeit pro `net_networkname` eine Gruppe mit Tabs für `network_infrastructure`. Geräte stammen aus `Devices` und `network_dumb_dev`; nicht zugeordnete Geräte stehen separat. Relevante Felder sind:

| Bedeutung | Quelle |
| --- | --- |
| Netzwerkgruppe und Infrastrukturtyp | `network_infrastructure.net_networkname`, `net_device_typ` |
| Stabiler Infrastruktur-Schlüssel | `network_infrastructure.device_id` |
| Automatische Zuordnung | `Devices.dev_Infrastructure` und `dev_Infrastructure_port` |
| Manuelle Zuordnung | `network_infrastructure.net_downstream_devices` im Format `MAC,Port;MAC,Port` |
| Unverwaltete Geräte | `network_dumb_dev.id`, `dev_Infrastructure`, `dev_Infrastructure_port` |
| Zustand und Link zum Gerät | `Devices.dev_PresentLastScan`, `dev_MAC` |

Die aktuelle Tabellenlogik unterstützt mehrere Ports je Gerät. Bei Infrastruktur mit Ports **ersetzt** ein gültiger manueller Downstream-Eintrag die automatische Belegung des betreffenden Ports. Bei portlosen Typen werden manuelle Einträge ergänzt. Die Grafik muss dieselbe wirksame Zuordnung anzeigen; eine bloße SQL-Abfrage auf `dev_Infrastructure` wäre unvollständig.

Momentaufnahme der vorhandenen Datenbank: 95 Geräte, davon 94 nicht archiviert; 9 Infrastrukturknoten in 2 Netzwerkgruppen; 71 nicht archivierte zugeordnete Geräte und 23 nicht archivierte nicht zugeordnete Geräte. Zwei Geräte haben mehrere Zielports, drei manuelle Downstream-Einträge sind konfiguriert. Diese Größenordnung ist für einen browserseitigen Graphen klein. Das [Projekt vis-network](https://github.com/visjs/vis-network) beschreibt die Darstellung von deutlich größeren Graphen; für Pi.Alert bleibt eher die Lesbarkeit vieler Beschriftungen als die reine Renderleistung die Grenze.

Eine Datenlücke betrifft die Verbindung *zwischen Infrastrukturknoten*: `network_infrastructure` speichert einen Namen, aber keine verlässliche MAC-Referenz auf den entsprechenden Datensatz in `Devices`. Bei sechs der neun Infrastrukturknoten gibt es aktuell genau einen Namens-Treffer, bei drei keinen. Ein Namensabgleich wäre keine belastbare dauerhafte Identität. Die erste Grafik sollte daher Netzwerkgruppe → Infrastruktur → zugeordnete Geräte korrekt darstellen und keine ungesicherte Verbindung zwischen zwei Infrastrukturknoten behaupten. Für eine durchgehende physische Topologie wäre ein optionales, eindeutig gepflegtes `device_mac` an der Infrastruktur ein eigener Erweiterungsschritt.

## Darstellungsoptionen

| Option | Eignung | Aufwand und Grenze |
| --- | --- | --- |
| **vis-network**, hierarchisch | Beste Wahl für eine interaktive erste Version: Layout, Zoom, Verschieben, Klicks und Clustering sind vorhanden. | Canvas-Knoten benötigen die bestehende Tabelle als zugängliche Textalternative. Zyklen und Mehrfachbeziehungen müssen vor dem Layout erkannt oder als zusätzliche Kanten dargestellt werden. [Hierarchie ohne Physik](https://visjs.github.io/vis-network/examples/network/layout/hierarchicalLayoutWithoutPhysics.html), [Interaktion](https://visjs.github.io/vis-network/docs/network/interaction.html). |
| **Cytoscape.js** | Gut, falls später ein allgemeiner Graph mit vielen Querverbindungen, Filtern und Analysefunktionen benötigt wird. Das integrierte `breadthfirst`-Layout kann nach rechts ausgerichtet werden. | Mehr Konfiguration für eine ruhige Mindmap-Anmutung. Der Kern ist [MIT-lizenziert](https://js.cytoscape.org/). [Layout-Dokumentation](https://js.cytoscape.org/). |
| **D3-Hierarchie mit SVG** | Größte gestalterische Freiheit; geeignet für eine klassische Baum- oder Radial-Mindmap. SVG-Text ist leichter auswählbar und exportierbar. | Baumlayout verlangt je Knoten genau einen Elternknoten. Mehrfachports und Querverbindungen brauchen Zusatzlogik; Zoom, Interaktion und Beschriftung sind selbst zu bauen. [Baumlayout](https://d3js.org/d3-hierarchy/tree), [Zoom](https://d3js.org/d3-zoom), [ISC-Lizenz](https://github.com/d3/d3/blob/main/LICENSE). |

Ein radialer Baum sieht bei kleinen Gruppen gut aus, wird bei vielen Geräten und langen Namen aber schnell dicht. Für den vorhandenen Bestand ist ein links-rechts gerichteter Baum mit einklappbaren Infrastrukturzweigen die robustere Vorgabe. Je Netzwerkgruppe sollte ein eigener Filter beziehungsweise eine Auswahl angeboten werden; nicht zugeordnete Geräte bilden eine separate Gruppe.

## Vorschlag für die zusätzliche Ansicht

1. Oberhalb der heutigen Tabellen einen Umschalter „Tabelle | Grafik“ einfügen. Tabelle bleibt Standard; `?view=graph` ermöglicht einen teilbaren Direktlink. Die letzte Wahl kann optional lokal im Browser gespeichert werden.
2. Ein read-only Graphmodell liefern: `group:<Name>`, `infra:<device_id>`, `device:<MAC>` und `unmanaged:<id>` als unterschiedliche IDs. Kanten enthalten die effektive Portliste. Mehrere Ports zum selben Ziel können als **eine** Kante mit Portliste erscheinen, damit sich Linien nicht überlagern.
3. Die vorhandenen Port- und Downstream-Regeln in einer serverseitigen Projektionsfunktion wiederverwenden. Die bisherige Tabellen-Ausgabe zunächst unangetastet lassen und die beiden Darstellungen anhand derselben Testfälle vergleichen. Für das Graphmodell JSON sicher kodieren; Namen und IPs als Text statt als HTML einsetzen.
4. Bibliothek und Grafik-Code nur bei Bedarf laden und die Grafik erst beim Öffnen erzeugen. Das Layout ohne Physik stabil halten. Ansicht an Containergröße, Mobilansicht und Theme-Wechsel anpassen; die Tabellenansicht bleibt jederzeit erreichbar.
5. Netzwerkgruppen und Infrastrukturtypen optisch unterscheiden. Gerätefarbe zeigt online/offline, Portangaben stehen an der Kante oder im Detail-Popup. Klick auf ein verwaltetes Gerät führt zu `deviceDetails.php`; unverwaltete Einträge führen zur passenden Einstellung. Suche, „Alles einpassen“ und Zoom-Schaltflächen helfen bei größeren Gruppen.
6. Manuelle Querverbindungen und mögliche Zyklen vor dem Layout prüfen. Ein primärer Baum kann sie als gestrichelte Zusatzkanten anzeigen, ohne eine falsche Eltern-Kind-Hierarchie zu erzwingen. Es werden keine Scans oder schreibenden Datenbankaktionen ausgelöst.

## Abnahme und Aufwand

Abnahmefälle: beide Ansichten zeigen dieselben Geräte und effektiven Portzuordnungen; manuelle Port-Überschreibungen und portlose Downstreams bleiben korrekt; archivierte und unzugeordnete Geräte folgen den bisherigen Regeln; Links, Lokalisierung und Statusfarben funktionieren in allen Themes sowie auf Mobilgeräten. Die Grafik darf die Seite nicht horizontal überlaufen. Ohne JavaScript bleibt die Tabelle benutzbar.

Grobe Umsetzungsschätzung für die zusätzliche Ansicht mit vis-network: **4–7 Entwicklertage einschließlich Browser- und Datenabgleich**. Eine verlässlich gepflegte Verbindung zwischen Infrastrukturdatensatz und Geräte-MAC für eine echte mehrstufige Topologie wäre ein gesonderter Datenmodell- und Migrationsschritt.
