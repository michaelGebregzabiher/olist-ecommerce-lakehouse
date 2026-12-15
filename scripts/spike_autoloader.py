# Databricks notebook source
"""Spike: does Auto Loader (availableNow) work on a Unity Catalog volume in Free Edition?

Answers three questions and prints PASS/FAIL for each step:
  1. Can Auto Loader read CSV files from /Volumes/... ?
  2. Can the checkpoint / schema location live in a volume?
  3. Does it run from here (Databricks Connect + serverless, or as a workspace notebook)?
  + Idempotency: a second run must not load the file again.

Everything happens in an isolated schema `olistcatalog.spike`; nothing else is touched.
Run:      python scripts/spike_autoloader.py            (Databricks Connect)
Clean up: python scripts/spike_autoloader.py --cleanup  (drops the spike schema)
Or paste into a workspace notebook (uses the notebook's `spark`).
"""

import sys

from pyspark.sql import functions as F

try:
    spark  # noqa: B018 - defined in a Databricks notebook
except NameError:
    from olist_pipeline.config import get_spark

    spark = get_spark()

VOLUME_DIR = "/Volumes/olistcatalog/source/myfiles"
FILE_GLOB = "*customers*.csv"  # adjust if your file name differs
SPIKE_SCHEMA = "olistcatalog.spike"
CHECKPOINT_VOLUME = "olistcatalog.spike.checkpoints"
CHECKPOINT_DIR = "/Volumes/olistcatalog/spike/checkpoints/customers"
TARGET = "olistcatalog.spike.autoloader_customers"
REFERENCE = "olistcatalog.source.customers"

results: list[tuple[str, bool, str]] = []


def step(name):
    """Run a function, record PASS/FAIL with the error message, never abort the script."""

    def deco(fn):
        try:
            detail = fn() or ""
            results.append((name, True, str(detail)))
        except Exception as exc:  # noqa: BLE001
            results.append((name, False, f"{type(exc).__name__}: {str(exc)[:400]}"))
        status = "PASS" if results[-1][1] else "FAIL"
        print(f"[{status}] {name}  {results[-1][2]}")
        return fn

    return deco


def run_autoloader() -> None:
    stream = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("header", "true")
        .option("cloudFiles.inferColumnTypes", "false")  # everything stays string (bronze rule)
        .option("cloudFiles.schemaLocation", f"{CHECKPOINT_DIR}/schema")
        .option("pathGlobFilter", FILE_GLOB)
        .load(VOLUME_DIR)
        .select(
            "*",
            F.col("_metadata.file_path").alias("_source_file"),
            F.current_timestamp().alias("_ingested_at"),
        )
    )
    query = (
        stream.writeStream.option("checkpointLocation", f"{CHECKPOINT_DIR}/stream")
        .trigger(availableNow=True)  # serverless only supports availableNow
        .toTable(TARGET)
    )
    query.awaitTermination()


if "--cleanup" in sys.argv:
    spark.sql(f"DROP SCHEMA IF EXISTS {SPIKE_SCHEMA} CASCADE")
    print(f"Dropped {SPIKE_SCHEMA}")
    sys.exit(0)

# Start from a clean spike schema so reruns of this script are comparable.
spark.sql(f"DROP SCHEMA IF EXISTS {SPIKE_SCHEMA} CASCADE")


@step("0 create spike schema + checkpoint volume")
def _setup():
    spark.sql(f"CREATE SCHEMA {SPIKE_SCHEMA}")
    spark.sql(f"CREATE VOLUME {CHECKPOINT_VOLUME}")


@step(f"1 find exactly one source file ({FILE_GLOB})")
def _find():
    files = (
        spark.read.format("binaryFile")
        .option("pathGlobFilter", FILE_GLOB)
        .load(VOLUME_DIR)
        .select("path")
        .collect()
    )
    assert len(files) == 1, f"expected 1 file, found {[r.path for r in files]}"
    return files[0].path


expected = {"rows": None}


@step("2 reference row count of source table")
def _reference():
    expected["rows"] = spark.table(REFERENCE).count()
    return f"rows={expected['rows']}"


@step("3 Auto Loader run 1 (reads volume, checkpoint in volume)")
def _run1():
    run_autoloader()
    n = spark.table(TARGET).count()
    assert n == expected["rows"], f"target={n} but source table={expected['rows']}"
    return f"rows={n}"


@step("4 Auto Loader run 2 is idempotent (no new files -> no new rows)")
def _run2():
    before = spark.table(TARGET).count()
    run_autoloader()
    after = spark.table(TARGET).count()
    assert after == before, f"rows changed {before} -> {after}"
    return f"rows={after}"


@step("5 lineage column _source_file is filled")
def _lineage():
    row = spark.table(TARGET).select("_source_file").distinct().collect()
    assert len(row) == 1 and row[0][0], f"unexpected: {row}"
    return row[0][0]


print("\n=== Summary ===")
for name, ok, _ in results:
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
print("\nAfter checking: python scripts/spike_autoloader.py --cleanup")
sys.exit(0 if all(ok for _, ok, _ in results) else 1)