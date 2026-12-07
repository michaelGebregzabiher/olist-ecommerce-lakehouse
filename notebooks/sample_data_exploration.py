# Databricks notebook source
# MAGIC %md
# MAGIC # 02 Source preview
# MAGIC First 5 rows of every table in the source schema of the active environment.
# MAGIC For reviews, only rows with a non-null review_comment_message are displayed.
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
    row.tableName
    for row in spark.sql(f"SHOW TABLES IN {SCHEMA_PATH}").collect()
)

print(f"{len(tables)} tables: {', '.join(tables)}")

# COMMAND ----------

# First rows of each table
# For reviews, only show rows where review_comment_message is not NULL.
for name in tables:
    df = spark.table(f"{SCHEMA_PATH}.{name}")

    if name == "reviews":
        df = df.filter("review_comment_message IS NOT NULL")

    print(f"\n=== {SCHEMA_PATH}.{name} ({len(df.columns)} columns) ===")
    df.limit(N_ROWS).show(truncate=40)

#dynamisch zwischen DEV und PROD wechseln. Es wird automatisch das richtige Catalog verwendet.
# python notebooks/02_source_preview.py : Shows dev_olistcatalog.source

# OLIST_ENV=prod python notebooks/02_source_preview.py : Shows olistcatalog.source
