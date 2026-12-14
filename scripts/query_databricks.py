from olist_pipeline.config import get_spark

spark = get_spark()

# Count exact duplicate rows
geolocation = spark.sql("""
    SELECT
        SUM(row_count - 1) AS exact_duplicates
    FROM (
        SELECT COUNT(*) AS row_count
        FROM dev_olistcatalog.source.geolocation
        GROUP BY
            geolocation_zip_code_prefix,
            geolocation_lat,
            geolocation_lng,
            geolocation_city,
            geolocation_state
        HAVING COUNT(*) > 1
    )
""")

geolocation.show(truncate=False)

spark.stop()