# Databricks notebook source
# MAGIC %md
# MAGIC # Quick quality checks for all tables in dev_olistcatalog.source
# MAGIC Schema, row count, null counts and duplicates per table, plus an overview.
# MAGIC
# MAGIC Environment variables:
# MAGIC - `OLIST_TABLE`: check only this table (default: all tables)
# MAGIC - `OLIST_SUMMARY=1`: also print summary statistics per table

# COMMAND ----------

import os

from pyspark.sql import functions as F
from olist_pipeline.config import get_spark

spark = get_spark()

SOURCE_SCHEMA = "dev_olistcatalog.source"
TABLE_FILTER = os.getenv("OLIST_TABLE")
SHOW_SUMMARY = os.getenv("OLIST_SUMMARY", "0") == "1"

# COMMAND ----------

# List tables in the Unity Catalog schema
tables = [
    row.tableName
    for row in spark.sql(f"SHOW TABLES IN {SOURCE_SCHEMA}").collect()
    if not row.isTemporary
]
tables = sorted(tables)

if TABLE_FILTER:
    tables = [name for name in tables if name == TABLE_FILTER]

print(f"{len(tables)} tables in {SOURCE_SCHEMA}")

# COMMAND ----------


def quote_column(column_name: str) -> str:
    """Quote a column name so special characters are handled correctly."""
    return f"`{column_name.replace('`', '``')}`"


def check_table(table_name: str) -> dict:
    """Print quality checks for one table and return its key figures."""
    full_name = f"{SOURCE_SCHEMA}.{table_name}"
    print(f"\n{'=' * 70}\n{full_name}")

    df = spark.table(full_name)
    columns = df.columns

    # Row count and null counts per column in one aggregation
    stats = df.agg(
        F.count(F.lit(1)).alias("__qc_rows"),
        *[
            F.sum(
                F.col(quote_column(column_name)).isNull().cast("long")
            ).alias(f"__qc_null_{i}")
            for i, column_name in enumerate(columns)
        ],
    ).first()

    rows = stats["__qc_rows"] or 0
    print(f"Rows     : {rows:,}")
    print(f"Columns  : {len(columns)}")

    width = max((len(name) for name in columns), default=len("column"))
    print(f"  {'column':<{width}}  {'type':<20}  {'nulls':>10}  {'null %':>7}")

    columns_with_nulls = 0
    for i, (column_name, dtype) in enumerate(df.dtypes):
        nulls = stats[f"__qc_null_{i}"] or 0
        columns_with_nulls += nulls > 0
        pct = 100 * nulls / rows if rows else 0.0
        print(
            f"  {column_name:<{width}}  {dtype:<20}  "
            f"{nulls:>10,}  {pct:>6.1f}%"
        )

    duplicates = rows - df.dropDuplicates().count()
    print(f"Fully duplicated rows: {duplicates:,}") #1. zählt wie viele überflüssige (zusätzliche) Zeilen entfernt werden müssten, um die Tabelle komplett zu deduplizieren.

    if SHOW_SUMMARY:
        df.summary().show(truncate=40)

    return {
        "table": table_name,
        "rows": rows,
        "columns": len(columns),
        "columns_with_nulls": columns_with_nulls,
        "duplicates": duplicates,
    }


# COMMAND ----------

# Run checks independently; one failing table does not stop the others
results, failed = [], []

for table_name in tables:
    try:
        results.append(check_table(table_name))
    except Exception as exc:
        failed.append(table_name)
        print(f"\nFAILED {table_name}: {exc}")

# COMMAND ----------

# Overview
print(
    f"\n{'table':<30} {'rows':>12} {'cols':>5} "
    f"{'null cols':>10} {'dupes':>10}"
)
for result in results:
    print(
        f"{result['table']:<30} {result['rows']:>12,} "
        f"{result['columns']:>5} {result['columns_with_nulls']:>10} "
        f"{result['duplicates']:>10,}"
    )

if failed:
    print(f"\nFailed tables: {', '.join(failed)}")