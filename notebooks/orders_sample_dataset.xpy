from pathlib import Path

from databricks.connect import DatabricksSession

SOURCE_PATH = "/Volumes/olistcatalog/olistschema/myfiles/olist_orders_dataset.csv"
OUTPUT_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "sample"
    / "olist_orders_sample.csv"
)

spark = DatabricksSession.builder.serverless().getOrCreate()

df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(SOURCE_PATH)
)

df_sample = df.sample(withReplacement=False, fraction=0.2, seed=42)
sample_pdf = df_sample.toPandas()

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
sample_pdf.to_csv(OUTPUT_PATH, index=False)

print(f"Sample rows: {len(sample_pdf)}")
print(f"Saved locally to: {OUTPUT_PATH}")