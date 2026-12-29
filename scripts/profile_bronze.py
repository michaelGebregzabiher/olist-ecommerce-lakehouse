"""Data-quality profile of the Bronze layer.

Usage: OLIST_ENV=dev python scripts/profile_bronze.py     (run scripts/run_bronze.py first)

- "zero" checks are hard rules; any failure -> exit code 1.
- "info" checks are profiling numbers for docs/data_quality.md; they never fail.
- Every result is appended to <catalog>.meta.dq_results (history per run).
"""

import sys
from collections import Counter

from olist_pipeline.config import CATALOG, ENV, get_spark
from olist_pipeline.quality.bronze_profile import DQ_TABLE, persist, profile_bronze
from olist_pipeline.run_log import new_batch_id


def main() -> int:
    spark = get_spark()
    batch_id = new_batch_id()
    print(f"Bronze DQ profile | env={ENV} | catalog={CATALOG} | run={batch_id}\n")

    results = profile_bronze(spark)
    persist(spark, batch_id, results)

    bad = [r for r in results if r.status in ("fail", "error")]
    if bad:
        print("== FAILED / ERROR ==")
        for r in bad:
            print(f"[{r.status.upper():<5}] {r.check_id:<45} value={r.value}  {r.detail}")
        print()

    print("== PROFILE NUMBERS (info) ==")
    for r in results:
        if r.status == "info":
            value = "-" if r.value is None else f"{r.value:,}"
            print(f"{r.check_id:<48}{value:>14}  {r.description}")

    counts = Counter(r.status for r in results)
    print(f"\npass={counts['pass']} fail={counts['fail']} error={counts['error']} "
          f"info={counts['info']}  -> stored in {DQ_TABLE}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())