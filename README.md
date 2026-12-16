# Olist E-Commerce Lakehouse

Ein End-to-End-Data-Engineering-Portfolioprojekt, das mit Databricks, PySpark, Delta Lake, Unity Catalog und GitHub Actions erstellt wurde.

## Übersicht
Wandelt den öffentlichen brasilianischen Olist-E-Commerce-Datensatz in einen vertrauenswürdigen Datensatz um Analysetabellen mit der Medallion-Architektur (Bronze, Silber, Gold).

## Geschäftsfragen
## Geschäftsfragen

### Umsatz- und Verkaufsanalyse
* Wie entwickelt sich der Umsatz über die Zeit?
* Wie verteilt sich der Umsatz nach Produktkategorie?
* Wie verteilt sich der Umsatz nach Region?
* Welche Seller generieren den höchsten Umsatz?
* Welche Zahlungsarten werden am häufigsten genutzt und tragen am meisten zum Umsatz bei?

### Logistik- und Lieferversprechen-Analyse
* Wie weicht das tatsächliche Lieferdatum vom geschätzten Lieferdatum ab?
* Bei welchen Sellern treten die häufigsten oder längsten Lieferverzögerungen auf?
* In welchen Bundesstaaten gibt es die meisten Lieferverzögerungen?

### Kundenzufriedenheit und Wiederkaufverhalten
* Welcher Zusammenhang besteht zwischen der Lieferzeit und dem Review-Score?
* Wie lassen sich Kunden anhand von `customer_unique_id` mittels RFM-Analyse segmentieren, um Wiederkäufer zu identifizieren?

## Daten
Der Datensatz wird nicht in diesem Repository gespeichert. Siehe docs/data_acquisition.md

##Source Data Preparation
Die originalen Olist-CSV-Dateien liegen im PROD-Volume. Mit scripts/make_dev_sample.py wird daraus eine reproduzierbare 75-%-Stichprobe für die DEV-Umgebung erstellt. Zusammengehörige Datensätze werden gemeinsam ausgewählt, um die referenzielle Integrität zu erhalten. Alle Werte bleiben zunächst im Textformat.

### Warum ein separates DEV-Dataset?
- **Umgebungsisolation**: Verhindert unbeabsichtigte Änderungen an den Produktionsdaten.
- **Datensicherheit**: Beschränkt den Zugriff auf die Originaldaten.
- **Ressourcenschonung**: Kleinere Datenmengen ermöglichen schnellere und kostengünstigere Tests.
- **Reproduzierbarkeit**: Die deterministische Stichprobe liefert bei jedem Durchlauf dieselben Ergebnisse.
- **Datenkonsistenz**: Zusammengehörige Datensätze bleiben durch die Auswahl anhand ihrer Beziehungen erhalten.

## Architektur
Siehe docs/architecture.md

## Notizen zur Free Edition
serverlose Datenverarbeitung, begrenzte gleichzeitige Auftragsaufgaben. Daraus resultierende Designentscheidungen sind in docs/ dokumentiert.

Python 3.12 wird als kompatible Version für Databricks Connect (serverles compute version 4) verwendet.

Die databricks.yml ist bereits für Development konfiguriert. Der aktuelle Fortschritt wird gerade aufgebaut…

```markdown
## Project Progress

- [x] Repository-Struktur erstellt
- [x] Lokale Entwicklungsumgebung mit dem serverlosen Databricks-Workspace verbunden
- [x] Ingestion der Quell-CSVs implementiert: Originaldaten in PROD und Stichprobendaten (Sampled Data) in DEV
- [x] Databricks Asset Bundle für Development konfiguriert
- [x] Unity Catalog Volumes konfiguriert
- [x] Bronze-, Silver- und Gold-Tabellen erstellt
- [x] Datenexploration der Quell- und Stichprobendaten durchgeführt
- [x] Ein Architekturbaustein wurde praktisch validiert – die Gesamtumstellung ist aber noch geplant, nicht abgeschlossen.
- [ ] Lokale Transformationstests mit pytest
- [ ] GitHub Actions CI stabilisiert
- [ ] Automatisiertes CD-Deployment implementiert
- [ ] Konfiguration des Databricks Asset Bundles für Staging und Production erweitert

```
