## Architektur

```mermaid
flowchart LR
    VSCode["Visual Studio Code"]
    Git["GitHub"]
    Actions["GitHub Actions"]
    PySpark["PySpark"]
    Databricks["Databricks Connect"]
    Serverless["Serverless Compute"]
    Delta["Delta Lake"]
    Unity["Unity Catalog"]
    Tests["Tests"]

    VSCode -->|Code & Konfiguration| PySpark
    VSCode --> Git
    PySpark -->|Lokale Entwicklung| Databricks
    Git --> Actions
    Actions -->|CI/CD & Deployment| Serverless
    Databricks -->|Spark-Aufträge| Serverless
    Serverless --> Delta
    Delta --> Unity
    Tests --> Actions
