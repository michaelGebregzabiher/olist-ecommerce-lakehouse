### Datenerfassung

Die Schicht zur Datenerfassung (Data Acquisition Layer) ist für das Beschaffen, Organisieren, Einlesen und Validieren der E-Commerce-Quelldaten von Olist zuständig.

Die ursprünglichen CSV-Datensätze werden in Unity Catalog Volumes innerhalb der PROD-Umgebung gespeichert. Ein reduzierter Beispieldatensatz wird separat in der DEV-Umgebung vorgehalten, um Entwicklungs- und Testaktivitäten zu unterstützen, ohne dabei die vollständigen Quelldaten verarbeiten zu müssen.

Mithilfe von Databricks SQL und PySpark werden die CSV-Dateien in Unity Catalog-Quelltabellen eingelesen, wobei explizit definierte Schemata sowie umgebungsspezifische Konfigurationen zum Einsatz kommen.

Es werden erste Datenanalysen (Data Profiling) und Qualitätsprüfungen durchgeführt, um fehlende Werte, Duplikate, Verletzungen von Primärschlüsselbedingungen sowie potenzielle Dateninkonsistenzen zu identifizieren.

Die daraus resultierenden Quelltabellen bilden die Grundlage für die nachgelagerten Bronze-, Silver- und Gold-Schichten der Medallion-Architektur.