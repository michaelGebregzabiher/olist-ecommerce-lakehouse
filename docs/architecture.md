# Architektur

## Überblick

Der Code wird in VS Code entwickelt und über Databricks Connect auf Databricks Serverless Compute ausgeführt. Die Versionsverwaltung erfolgt über GitHub (manueller Push). Das Deployment in den Databricks Workspace erfolgt mit Declarative Automation Bundles. Die Daten werden in Unity Catalog Volumes gespeichert und folgen der Medallion-Architektur.

```mermaid
flowchart LR
    subgraph local["Local: VS Code (WSL, Python 3.12, .venv)"]
        code["src/olist_pipeline<br/>tests/<br/>databricks.yml"]
    end

    subgraph gh["GitHub"]
        repo["Repository"]
        ci["GitHub Actions CI<br/>ruff + pytest"]
    end

    subgraph dbx["Databricks Free Edition (serverless)"]
        jobs["Lakeflow Jobs / Pipelines<br/>(deployed via bundle)"]
        subgraph uc["Unity Catalog: dev_olistcatalog"]
            raw["dev_olistschema<br/>source / sample data"]
            b["bronze"] --> s["silver"] --> g["gold"]
        end
    end

    code -- "git push (manual)" --> repo
    repo --> ci
    code -- "Databricks Connect<br/>(development runs)" --> uc
    code -- "databricks bundle deploy" --> jobs
    jobs --> uc
    raw --> b
```

## Aufgaben der Komponenten

| Komponente | Aufgabe |
|---|---|
| VS Code | Entwicklung von Code und Tests sowie Ausführung über Databricks Connect |
| GitHub | Zentrale Codeverwaltung und Pull Requests |
| GitHub Actions | Code-Qualitätsprüfung und Unit-Tests (ohne Spark oder Databricks-Zugriff) |
| Declarative Automation Bundles | Deployment von Jobs und Pipelines für DEV und PROD |
| Unity Catalog | Kontrollierte Speicherung der Quelldaten und Medallion-Schichten |

## Architekturentscheidungen

- Entwicklung und Tests erfolgen über Databricks Connect. Code gelangt ausschließlich über das Bundle-Deployment in den Workspace.
- Umgebungsisolation: PROD- und DEV-Daten liegen getrennt in /Volumes/olistcatalog/source/myfiles und /Volumes/dev_olistcatalog/source/myfiles. Die Entwicklung erfolgt ausschließlich mit DEV-Daten, ohne die PROD-Dateien zu verändern.
- Zentrale Konfiguration: Die Umgebung (dev oder prod), der zugehörige Catalog sowie die Schema-Namen werden zentral in config.py definiert und können über Umgebungsvariablen angepasst werden. Dadurch werden Umgebungswechsel ermöglicht, ohne Namen fest im Code zu hinterlegen. Die PROD-Quelldateien werden über einen zentral konfigurierten Volume-Pfad eingelesen.
- Die Transformationslogik liegt in eigenständigen PySpark-Funktionen. Pipeline-Dateien verknüpfen diese mit den Tabellen.
- Unit-Tests laufen ohne Spark. Tests mit Workspace-Abhängigkeiten werden als integration gekennzeichnet.
- Der Push zu GitHub erfolgt manuell. Das Deployment ist ein separater, expliziter Schritt.

### Vorbereitung der Quelldaten und Umgebungsisolation
Die originalen Olist-CSV-Dateien liegen im PROD-Volume: /Volumes/olistcatalog/source/myfiles/

Für DEV wird mit scripts/make_dev_sample.py eine reproduzierbare 75-%-Stichprobe erstellt und separat gespeichert: /Volumes/dev_olistcatalog/source/myfiles/

**Stichprobenstrategie**

Die Auswahl erfolgt deterministisch anhand von order_id:

pmod(hash(order_id), 4) < 3

Zugehörige Datensätze aus abhängigen Tabellen werden entsprechend übernommen. Geodaten werden auf relevante Postleitzahlbereiche beschränkt, die Kategorieübersetzung vollständig kopiert. So bleibt die referenzielle Integrität möglichst erhalten.

**Reproduzierbarkeit und Validierung**

Das Skript überschreibt die DEV-Stichprobe, liest die Dateien erneut ein und vergleicht sie mit den entsprechenden PROD-Daten. Zusätzlich prüft es verwaiste Datensätze. Die erwartete Kontrollzahl beträgt 49.629 Bestellungen; Abweichungen werden als Warnung gemeldet.

**Isolation und Datensicherheit**

DEV verwendet ein separates Dataset statt der Originaldateien. Das reduziert das Risiko unbeabsichtigter Änderungen und hält Entwicklungs- und Produktionsdaten getrennt. PROD bleibt unverändert und die maßgebliche Datenquelle.