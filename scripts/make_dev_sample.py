"""Build the dev sample: prod volume CSVs -> dev volume CSVs (no tables involved).

Usage: python scripts/make_dev_sample.py      (independent of OLIST_ENV)

- Reads ONLY from the prod volume, writes ONLY to /Volumes/dev_olistcatalog/source/myfiles.
- Keeps ~75 % of the orders (deterministic: pmod(hash(order_id), 4) < 3) and every
  row that belongs to them, so the sample stays referentially consistent.
- Values stay untouched (all columns are read and written as text).
- Safe to rerun: each table folder is overwritten.
"""

import sys

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from olist_pipeline.config import PROD_RAW_FILES_PATH, SOURCE_TABLES, get_spark
from olist_pipeline.sources import SOURCE_FILES

DEV_VOLUME = "dev_olistcatalog.source.myfiles"
DEV_PATH = "/Volumes/dev_olistcatalog/source/myfiles"
BUCKETS_KEPT, BUCKETS_TOTAL = 3, 4  # 75 % of the orders
SHARE_TOLERANCE = 0.01  # warn if the real share differs by more than 1 percentage point

spark = get_spark()


def read_csv(path: str, options: dict[str, str]) -> DataFrame:
    # No schema and no inferSchema -> every column is string.
    return spark.read.format("csv").option("header", "true").options(**options).load(path)


def read_prod(table: str) -> DataFrame:
    f = SOURCE_FILES[table]
    return read_csv(f"{PROD_RAW_FILES_PATH}/{f.filename}", f.read_options)


def read_dev(table: str) -> DataFrame:
    return read_csv(f"{DEV_PATH}/{table}", SOURCE_FILES[table].read_options)


def keep_matching(df: DataFrame, keys: DataFrame, col: str) -> DataFrame:
    """Rows of df whose `col` appears in keys (LEFT SEMI JOIN, no duplicates)."""
    return df.join(keys.select(col).distinct(), on=col, how="left_semi")


def write_dev(df: DataFrame, table: str) -> None:
    (
        df.coalesce(1)  # one part file per table
        .write.mode("overwrite")
        .format("csv")
        .option("header", "true")
        .option("quote", '"')
        .option("escape", '"')
        .option("nullValue", "")
        .option("emptyValue", "")
        # Spark's CSV writer trims leading/trailing spaces by default; keep values unchanged.
        .option("ignoreLeadingWhiteSpace", "false")
        .option("ignoreTrailingWhiteSpace", "false")
        .save(f"{DEV_PATH}/{table}")
    )


def normalize(df: DataFrame) -> DataFrame:
    """Treat '' and NULL as equal for the round-trip comparison."""
    return df.select([F.when(F.col(f"`{c}`") == "", None).otherwise(F.col(f"`{c}`")).alias(c)
                      for c in df.columns])


def main() -> int:
    # 0. prerequisites ---------------------------------------------------------
    found = {
        r.path.rsplit("/", 1)[-1]
        for r in spark.read.format("binaryFile").load(PROD_RAW_FILES_PATH).select("path").collect()
    }
    missing = [f.filename for f in SOURCE_FILES.values() if f.filename not in found]
    if missing:
        print(f"Missing files in {PROD_RAW_FILES_PATH}: {missing}\nFound: {sorted(found)}")
        return 1
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {DEV_VOLUME}")

    # 1. sample, driven by orders --------------------------------------------------
    orders = read_prod("orders").filter(
        F.pmod(F.hash("order_id"), F.lit(BUCKETS_TOTAL)) < BUCKETS_KEPT
    )
    items = keep_matching(read_prod("order_items"), orders, "order_id")
    customers = keep_matching(read_prod("customers"), orders, "customer_id")
    sellers = keep_matching(read_prod("sellers"), items, "seller_id")
    products = keep_matching(read_prod("products"), items, "product_id")
    zips = (
        customers.select(F.col("customer_zip_code_prefix").alias("geolocation_zip_code_prefix"))
        .union(sellers.select(F.col("seller_zip_code_prefix").alias("geolocation_zip_code_prefix")))
        .distinct()
    )
    sample = {
        "orders": orders,
        "order_items": items,
        "payments": keep_matching(read_prod("payments"), orders, "order_id"),
        "reviews": keep_matching(read_prod("reviews"), orders, "order_id"),
        "customers": customers,
        "sellers": sellers,
        "products": products,
        "category_translation": read_prod("category_translation"),
        "geolocation": keep_matching(read_prod("geolocation"), zips, "geolocation_zip_code_prefix"),
    }
    assert set(sample) == set(SOURCE_TABLES), "sample must cover every source table"

    # 2. write + round-trip verification ------------------------------------------
    ok = True
    print(f"{'table':<22}{'rows written':>14}  round trip")
    counts = {}
    for table in SOURCE_TABLES:
        df = sample[table]
        write_dev(df, table)
        back = read_dev(table)
        n_out, n_back = df.count(), back.count()
        same = (
            n_out == n_back
            and normalize(df).exceptAll(normalize(back)).count() == 0
            and normalize(back).exceptAll(normalize(df)).count() == 0
        )
        counts[table] = n_back
        ok &= same
        print(f"{table:<22}{n_back:>14,}  {'OK' if same else f'MISMATCH (out={n_out}, back={n_back})'}")
        if not same:
            print("  rows only in the written sample:")
            normalize(df).exceptAll(normalize(back)).show(5, truncate=False)
            print("  rows only in the read-back file:")
            normalize(back).exceptAll(normalize(df)).show(5, truncate=False)

    # 3. consistency of the written dev files --------------------------------------
    dev_orders = read_dev("orders")
    orphans = {
        t: read_dev(t).join(dev_orders.select("order_id"), "order_id", "left_anti").count()
        for t in ("order_items", "payments", "reviews")
    }
    print(f"\nrows without a dev order (must be 0): {orphans}")
    ok &= all(v == 0 for v in orphans.values())
    prod_orders = read_prod("orders").count()
    share = counts["orders"] / prod_orders
    target = BUCKETS_KEPT / BUCKETS_TOTAL
    print(f"dev orders: {counts['orders']:,} of {prod_orders:,} ({share:.1%}, target {target:.0%})")
    if abs(share - target) > SHARE_TOLERANCE:
        print("WARNING: sample share is outside the expected range")

    print("\nOK" if ok else "\nFAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())