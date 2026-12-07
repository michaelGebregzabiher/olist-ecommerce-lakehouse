# Olist E-Commerce Lakehouse

Ein End-to-End-Data-Engineering-Portfolioprojekt, das mit Databricks, PySpark, Delta Lake, Unity Catalog und GitHub Actions erstellt wurde.

## Übersicht
Wandelt den öffentlichen brasilianischen Olist-E-Commerce-Datensatz in einen vertrauenswürdigen Datensatz um Analysetabellen mit der Medallion-Architektur (Bronze, Silber, Gold).

## Geschäftsfragen
Tagesumsatz, Top-Produkte, Stammkunden, Zeit von der Bestellung bis zur Lieferung.

## Architektur
Siehe docs/architecture.md (Diagramm in der letzten Phase hinzugefügt).

## Daten
Der Datensatz wird nicht in diesem Repository gespeichert. Siehe docs/data_acquisition.md.

## Notizen zur Free Edition
serverlose Datenverarbeitung, begrenzte gleichzeitige Auftragsaufgaben. Daraus resultierende Designentscheidungen sind in docs/ dokumentiert.

Python 3.11 habe ich nur übernommen, weil es in deiner ursprünglichen Liste als erledigt stand – nicht, weil es für den nächsten Schritt erforderlich ist. Wenn die dokumentierte Python-Version kein relevanter Projekt-Meilenstein ist, können wir den Punkt weglassen.

Die `databricks.yml` ist bereits für Development konfiguriert. Daher sollte der Fortschritt so aussehen:

```markdown
## Project Progress

- [x] Repository structure created
- [x] Local development environment connected to the serverless Databricks workspace
- [x] Source CSV ingestion implemented: original data in PROD and sampled data in DEV.
- [x] Databricks Asset Bundle configured for development
- [x] source and sample Data Exploration
- [ ] Local transformation tests with pytest
- [ ] GitHub Actions CI stabilized
- [ ] Unity Catalog volumes configured
- [ ] Bronze, Silver, and Gold tables created
- [ ] Automated CD deployment implemented
- [ ] Extend the Databricks Asset Bundle configuration for staging and production
```
