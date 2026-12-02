# notebooks/projekt_setup.py
# Einmaliges Setup für olist-ecommerce-lakehouse (lokal ausführen):
#   python notebooks/projekt_setup.py

from databricks.connect import DatabricksSession

spark = DatabricksSession.builder.serverless().getOrCreate()

print("Spark version:", spark.version)
print("Databricks connection successful!")
spark.sql("SELECT current_catalog(), current_schema()").show(truncate=False)

spark.sql("CREATE CATALOG IF NOT EXISTS dev_olistcatalog")
spark.sql("CREATE SCHEMA IF NOT EXISTS dev_olistcatalog.dev_olistschema")
print("Dev-Catalog/Schema bereit: dev_olistcatalog.dev_olistschema")

df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv("/Volumes/olistcatalog/olistschema/myfiles/olist_orders_dataset.csv")
)
df.write.mode("overwrite").saveAsTable("olistcatalog.olistschema.bronze_orders")
print("Prod-Tabelle erstellt: olistcatalog.olistschema.bronze_orders")

df.sample(withReplacement=False, fraction=0.2, seed=42) \
  .write.mode("overwrite").saveAsTable("dev_olistcatalog.dev_olistschema.orders_sample")
print("Dev-Sample-Tabelle erstellt: dev_olistcatalog.dev_olistschema.orders_sample")

full = spark.table("olistcatalog.olistschema.bronze_orders").count()
sample = spark.table("dev_olistcatalog.dev_olistschema.orders_sample").count()
print(f"Prod bronze_orders:   {full} Zeilen")
print(f"Dev  orders_sample:   {sample} Zeilen")
print("Setup abgeschlossen")