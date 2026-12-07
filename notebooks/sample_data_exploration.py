# Databricks notebook source
# MAGIC %md
# MAGIC # 02 Source preview
# MAGIC First 5 rows of every table in the source schema of the active environment.
# MAGIC The environment comes from `OLIST_ENV` (default: dev).

# COMMAND ----------

from olist_pipeline.config import CATALOG, ENV, SOURCE_SCHEMA, get_spark

spark = get_spark()
SCHEMA_PATH = f"{CATALOG}.{SOURCE_SCHEMA}"
N_ROWS = 5
print(f"Environment: {ENV} | schema: {SCHEMA_PATH}")

# COMMAND ----------

# All tables in the schema, sorted by name
tables = sorted(
    row.tableName for row in spark.sql(f"SHOW TABLES IN {SCHEMA_PATH}").collect()
)
print(f"{len(tables)} tables: {', '.join(tables)}")

# COMMAND ----------

# First rows of each table (no ORDER BY, so the 5 rows are arbitrary;
# long text values are cut at 40 characters)
for name in tables:
    df = spark.table(f"{SCHEMA_PATH}.{name}")
    print(f"\n=== {SCHEMA_PATH}.{name}  ({len(df.columns)} columns) ===")
    df.limit(N_ROWS).show(truncate=40)


# python notebooks/02_source_preview.py  #zeigt dev_olistcatalog.source
# OLIST_ENV=prod python notebooks/02_source_preview.py #zeigt olistcatalog.source.