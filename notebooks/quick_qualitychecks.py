from pyspark.sql import functions as F
from olist_pipeline.config import get_spark

spark = get_spark()
path = "/Volumes/olistcatalog/source/myfiles/olist_customers_dataset.csv"
df = spark.read.option("header", "true").csv(path)  # alle Spalten als Text
zip_col = F.col("customer_zip_code_prefix")
print("mit führender Null:", df.filter(zip_col.startswith("0")).count())
print("kürzer als 5 Stellen:", df.filter(F.length(zip_col) < 5).count())