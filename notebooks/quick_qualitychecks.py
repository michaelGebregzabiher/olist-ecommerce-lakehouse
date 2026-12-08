from pyspark.sql import functions as F
from olist_pipeline.config import get_spark


spark = get_spark()

FILE_PATH = "/Volumes/olistcatalog/source/myfiles/olist_customers_dataset.csv"

# --- File-level metadata ---
info = dbutils.fs.ls(FILE_PATH)[0]
size_mb = info.size / 1024**2
print(f"File          : {info.path}")
print(f"Size          : {info.size:,} bytes ({size_mb:.2f} MB)")
print(f"Modified      : {info.modificationTime}")

# --- Schema and content metadata ---
df = spark.read.csv(FILE_PATH, header=True, inferSchema=True)

print(f"\nRows          : {df.count():,}")
print(f"Columns       : {len(df.columns)}")
print("\nSchema:")
df.printSchema()

print("\nColumn summary:")
df.summary().show(truncate=40)



# spark = get_spark()
# path = "/Volumes/olistcatalog/source/myfiles/olist_customers_dataset.csv"
# df = spark.read.option("header", "true").csv(path)  # alle Spalten als Text
# zip_col = F.col("customer_zip_code_prefix")
# print("mit führender Null:", df.filter(zip_col.startswith("0")).count())
# print("kürzer als 5 Stellen:", df.filter(F.length(zip_col) < 5).count())