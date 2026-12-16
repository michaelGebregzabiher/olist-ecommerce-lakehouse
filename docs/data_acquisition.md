### Datenerfassung

Die Schicht zur Datenerfassung (Data Acquisition Layer) ist für das Beschaffen, Organisieren, Einlesen und Validieren der E-Commerce-Quelldaten von Olist zuständig.

Die ursprünglichen CSV-Datensätze werden in Unity Catalog Volumes innerhalb der PROD-Umgebung gespeichert. Ein reduzierter Beispieldatensatz wird separat in der DEV-Umgebung vorgehalten, um Entwicklungs- und Testaktivitäten zu unterstützen, ohne dabei die vollständigen Quelldaten verarbeiten zu müssen.