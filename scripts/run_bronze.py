"""Load all raw CSV files into bronze with Auto Loader.

Usage: OLIST_ENV=dev python scripts/run_bronze.py     (dev volume, 75 % sample)
       OLIST_ENV=prod python scripts/run_bronze.py    (prod volume, flat original files)
"""

import sys

from olist_pipeline.config import CATALOG, ENV, SOURCE_TABLES, get_spark, source_location
from olist_pipeline.ingestion.bronze import ensure_infrastructure, ingest_table
from olist_pipeline.run_log import ensure_run_log, new_batch_id


def main() -> int:
    spark = get_spark()
    ensure_infrastructure(spark)
    ensure_run_log(spark)
    batch_id = new_batch_id()
    print(f"Bronze load | env={ENV} | catalog={CATALOG} | batch={batch_id}")

    results = []
    for name in SOURCE_TABLES:
        directory, pattern = source_location(name)
        print(f"  {name:<22} <- {directory}/{pattern}")
        results.append(ingest_table(spark, name, batch_id))

    print(f"\n{'table':<22}{'status':<9}{'new rows':>10}  message")
    for r in results:
        rows = "-" if r["rows_written"] is None else f"{r['rows_written']:,}"
        print(f"{r['table_name']:<22}{r['status']:<9}{rows:>10}  {r['message'] or ''}")

    failed = [r["table_name"] for r in results if r["status"] == "failed"]
    if failed:
        print(f"\nFAILED: {failed}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())