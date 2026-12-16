# Olist E-Commerce Lakehouse

Ein End-to-End-Data-Engineering-Portfolioprojekt, das mit Databricks, PySpark, Delta Lake, Unity Catalog und GitHub Actions erstellt wurde.

## Übersicht
Wandelt den öffentlichen brasilianischen Olist-E-Commerce-Datensatz in einen vertrauenswürdigen Datensatz um Analysetabellen mit der Medallion-Architektur (Bronze, Silber, Gold).

## Geschäftsfragen
**Umsatz- und Verkaufsanalyse** – Umsatz nach Produktkategorie, Region, Seller, Zahlungsart und Zeit.
**Logistik- und Lieferversprechen-Analyse** – Vergleich des tatsächlichen mit dem geschätzten Lieferdatum sowie Analyse von Lieferverzögerungen nach Seller und Bundesstaat.

**Kundenzufriedenheit und Wiederkaufverhalten** – Zusammenhang zwischen Review-Score und Lieferzeit sowie RFM-Segmentierung anhand von customer_unique_id, um Wiederkäufer zu identifizieren.

## Architektur
Siehe docs/architecture.md

## Daten
Der Datensatz wird nicht in diesem Repository gespeichert. Siehe docs/data_acquisition.md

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
