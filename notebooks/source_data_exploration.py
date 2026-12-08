# Databricks notebook source
# MAGIC %md
# MAGIC # 01 Data exploration
# MAGIC Source files and tables for the Olist project (prod catalog).

# COMMAND ----------

from pyspark.sql import functions as F

from olist_pipeline.config import get_spark

spark = get_spark()
print("Spark version:", spark.version)

VOLUME_PATH = from olist_pipeline.config import RAW_FILES_PATH

# COMMAND ----------

# List the files in the volume (name, modified, size in MB)
files = (
    spark.read.format("binaryFile")
    .load(VOLUME_PATH)
    .select(
        "path",
        F.col("modificationTime").alias("modified"),
        F.round(F.col("length") / (1024 * 1024), 2).alias("size_mb"),
    )
    .orderBy("path")
)

rows = files.collect()
for row in rows:
    print(f"{row.size_mb:>10.2f} MB  {row.modified:%Y-%m-%d %H:%M}  {row.path}")
print(f"{len(rows)} files under {VOLUME_PATH}")

# COMMAND ----------

# Row count and columns per CSV file (compare later with the source tables)
for row in rows:
    if not row.path.endswith(".csv"):
        continue
    df = spark.read.option("header", "true").csv(row.path)
    print(f"{row.path.split('/')[-1]}: {df.count()} rows, {len(df.columns)} columns")

# COMMAND ----------

# Columns and inferred data types of every CSV file in the volume
csv_names = [row.path.split("/")[-1] for row in rows if row.path.endswith(".csv")]

for csv_name in csv_names:
    df = (
        spark.read.option("header", "true")
        .option("inferSchema", "true")
        .csv(f"{VOLUME_PATH}/{csv_name}")
    )
    width = max(len(name) for name, _ in df.dtypes)
    print(f"\n{csv_name}  ({len(df.columns)} columns)")
    for name, dtype in df.dtypes:
        print(f"  {name:<{width}}  {dtype}")

# COMMAND ----------


# spark = get_spark()

# FILE_PATH = "/Volumes/olistcatalog/source/myfiles/olist_customers_dataset.csv"

# # --- File-level metadata ---
# info = dbutils.fs.ls(FILE_PATH)[0]
# size_mb = info.size / 1024**2
# print(f"File          : {info.path}")
# print(f"Size          : {info.size:,} bytes ({size_mb:.2f} MB)")
# print(f"Modified      : {info.modificationTime}")

# # --- Schema and content metadata ---
# df = spark.read.csv(FILE_PATH, header=True, inferSchema=True)

# print(f"\nRows          : {df.count():,}")
# print(f"Columns       : {len(df.columns)}")
# print("\nSchema:")
# df.printSchema()

# print("\nColumn summary:")
# df.summary().show(truncate=40)
