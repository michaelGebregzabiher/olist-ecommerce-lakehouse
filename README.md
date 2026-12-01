# Olist E-Commerce Lakehouse

An end-to-end Data Engineering portfolio project built with Databricks, PySpark, Delta Lake, Unity Catalog and GitHub Actions.

## Overview
Transforms the public Brazilian Olist e-commerce dataset into trusted
analytical tables using the Medallion Architecture (Bronze, Silver, Gold).

## Business questions
Daily revenue, top products, repeat customers, order-to-delivery time.

## Architecture
See docs/architecture.md (diagram added in the final phase).

## Data
The dataset is not stored in this repository. See docs/data_acquisition.md.

## Free Edition notes
Serverless-only compute, limited concurrent job tasks and restricted outbound
internet access. Design decisions that follow from this are documented in docs/.

Python 3.11 habe ich nur übernommen, weil es in deiner ursprünglichen Liste als erledigt stand – nicht, weil es für den nächsten Schritt erforderlich ist. Wenn die dokumentierte Python-Version kein relevanter Projekt-Meilenstein ist, können wir den Punkt weglassen.

Die `databricks.yml` ist bereits für Development konfiguriert. Daher sollte der Fortschritt so aussehen:

```markdown
## Project Progress

- [x] Repository structure created
- [x] Local development environment connected to the serverless Databricks workspace
- [x] Databricks Asset Bundle configured for development
- [ ] Local CSV ingestion implemented
- [ ] Local transformation tests with pytest
- [ ] GitHub Actions CI stabilized
- [ ] Unity Catalog volumes configured
- [ ] Bronze, Silver, and Gold tables created
- [ ] Automated CD deployment implemented
- [ ] Extend the Databricks Asset Bundle configuration for staging and production
```

