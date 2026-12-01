spark.sql("USE olistcatalog.olistschema")
spark.sql("SELECT current_catalog(), current_schema()").show()

#Das ist nur ein Beispielcode, wenn ich von meinem Terminal commandieren will, sonst werde ich die Run with Databricks connect verwenden.
#was ist und was macht?: um eine Verbindung zu Databricks herzustellen und die aktuelle Katalog- und Schema-Informationen anzuzeigen. Der Code verwendet die Databricks Connect-Bibliothek, um eine Spark-Sitzung zu erstellen und SQL-Abfragen auszuführen.
# from databricks.connect import DatabricksSession

# spark = (
#     DatabricksSession.builder
#     .serverless()
#     .profile("DEFAULT")
#     .getOrCreate()
# )

# print("Spark version:", spark.version)

# print("Databricks connection successful!")

# spark.sql("SELECT current_catalog(), current_schema()").show(
#     truncate=False
# )

#using Bash command to run the test script:
# python test_databricks_connection.py