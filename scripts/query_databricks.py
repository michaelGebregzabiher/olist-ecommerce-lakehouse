
from olist_pipeline.config import get_spark

spark = get_spark()

# Query products
products = spark.sql("""
    SELECT *
FROM dev_olistcatalog.source.products
limit 10
""")

products.show(truncate=False)

spark.stop()