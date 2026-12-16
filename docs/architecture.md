# Architecture

## Overview

Code is written in VS Code, run against Databricks serverless compute via
Databricks Connect, versioned in GitHub (manual push) and deployed to the
workspace with Declarative Automation Bundles. Data lives in managed Unity Catalog Volume
and follows the Medallion Architecture.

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

## Responsibilities

| Component | Role |
|---|---|
| VS Code | Write code and tests, run code on serverless via Databricks Connect |
| GitHub | Source of truth, pull requests |
| GitHub Actions | Lint and unit tests (no Spark, no Databricks access) |
| Declarative Automation Bundles | Deploy jobs and pipelines to the workspace per target (dev, prod) |
| Unity Catalog | Governed storage for source data and the medallion layers |

## Design decisions

- Development runs go through Databricks Connect; there is no Databricks Git folder. The workspace receives code only through bundle deployment.
- Isolation-/Reproduzierbarkeits-Maßnahme: Source and sample data come from `olistcatalog.source` und `dev_olistcatalog.source`respectively.I develop against dev_olistcatalog, without touching any production tables.

[Prod-Volume: flache CSVs] ──(75% Sample + coalesce(1))──► [Dev-Volume: Unterordner mit CSVs]

- Catalog and schema names come from configuration (`config.py`), not from hard-coded strings.
- Transformation logic sits in plain PySpark functions; pipeline files only wire them to tables.
- Unit tests run without Spark; tests that need a workspace are marked `integration`.
- Pushing to GitHub is manual by choice; deployment is a separate, explicit step.