# Databricks notebook source
# MAGIC %md
# MAGIC # Quick quality checks for all CSV files in the volume
# MAGIC Metadata, schema, row count, null counts and duplicates per file, plus an overview.
# MAGIC
# MAGIC Environment variables:
# MAGIC - `OLIST_FILE`: check only this file (default: all CSV files)
# MAGIC - `OLIST_SUMMARY=1`: also print summary statistics per file

# COMMAND ----------

import os

from pyspark.sql import functions as F

from olist_pipeline.config import RAW_FILES_PATH, get_spark

spark = get_spark()

VOLUME_PATH = RAW_FILES_PATH
FILE_FILTER = os.getenv("OLIST_FILE")
SHOW_SUMMARY = os.getenv("OLIST_SUMMARY", "0") == "1"

# CSV read options per file. Reviews contain free text with line breaks.
READ_OPTIONS = {
    "olist_order_reviews_dataset.csv": {"multiLine": "true", "escape": '"'},
}

# COMMAND ----------

# CSV files in the volume (metadata only)
files = (
    spark.read.format("binaryFile")
    .option("pathGlobFilter", "*.csv")
    .load(VOLUME_PATH)
    .select("path", "length", "modificationTime")
    .orderBy("path")
    .collect()
)
if FILE_FILTER:
    files = [f for f in files if f.path.endswith("/" + FILE_FILTER)]
print(f"{len(files)} CSV files under {VOLUME_PATH}")

# COMMAND ----------


def check_file(meta) -> dict:
    """Print the quality checks for one CSV file and return its key figures."""
    name = meta.path.split("/")[-1]
    print(f"\n{'=' * 70}\n{name}")
    print(f"Size     : {meta.length:,} bytes ({meta.length / 1024**2:.2f} MB)")
    print(f"Modified : {meta.modificationTime:%Y-%m-%d %H:%M}")

    df = spark.read.options(**READ_OPTIONS.get(name, {})).csv(
        f"{VOLUME_PATH}/{name}", header=True #, inferSchema=True
    )

    # Row count and null counts per column in a single pass
    stats = df.agg(
        F.count(F.lit(1)).alias("__rows"),
        *[F.sum(F.col(c).isNull().cast("int")).alias(c) for c in df.columns],
    ).first()
    rows = stats["__rows"]
    print(f"Rows     : {rows:,}")
    print(f"Columns  : {len(df.columns)}")

    width = max(len(c) for c in df.columns)
    print(f"  {'column':<{width}}  {'type':<10}  {'nulls':>10}  {'null %':>7}")
    columns_with_nulls = 0
    for col_name, dtype in df.dtypes:
        nulls = stats[col_name] or 0
        columns_with_nulls += nulls > 0
        pct = 100 * nulls / rows if rows else 0.0
        print(f"  {col_name:<{width}}  {dtype:<10}  {nulls:>10,}  {pct:>6.1f}%")

    duplicates = rows - df.dropDuplicates().count()
    print(f"Fully duplicated rows: {duplicates:,}")

    if SHOW_SUMMARY:
        df.summary().show(truncate=40)

    return {
        "file": name,
        "size_mb": meta.length / 1024**2,
        "rows": rows,
        "columns": len(df.columns),
        "columns_with_nulls": columns_with_nulls,
        "duplicates": duplicates,
    }


# COMMAND ----------

# Run the checks; one failing file does not stop the others
results, failed = [], []
for meta in files:
    try:
        results.append(check_file(meta))
    except Exception as exc:
        name = meta.path.split("/")[-1]
        failed.append(name)
        print(f"\nFAILED {name}: {exc}")

# COMMAND ----------

# Overview
print(f"\n{'file':<42} {'MB':>8} {'rows':>12} {'cols':>5} {'null cols':>10} {'dupes':>8}")
for r in results:
    print(
        f"{r['file']:<42} {r['size_mb']:>8.2f} {r['rows']:>12,} {r['columns']:>5} "
        f"{r['columns_with_nulls']:>10} {r['duplicates']:>8,}"
    )
if failed:
    print(f"\nFailed files: {', '.join(failed)}")



# spark = get_spark()
# path = "/Volumes/olistcatalog/source/myfiles/olist_customers_dataset.csv"
# df = spark.read.option("header", "true").csv(path)  # alle Spalten als Text
# zip_col = F.col("customer_zip_code_prefix")
# print("mit führender Null:", df.filter(zip_col.startswith("0")).count())
# print("kürzer als 5 Stellen:", df.filter(F.length(zip_col) < 5).count())