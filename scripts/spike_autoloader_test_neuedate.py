
# Databricks notebook source
"""
Spike: Auto Loader on Unity Catalog Volumes.

Tests:
1. Auto Loader can read CSV files from a UC Volume.
2. Checkpoint and schemaLocation can live in a UC Volume.
3. A second run without new files does not ingest rows again.
4. A newly added CSV file is detected by the next AvailableNow run.
5. Reviews CSV supports multiLine=true and escape='"'.
6. Source-file lineage is populated.

Run:
    python scripts/spike_autoloader_test_neuedate.py

Cleanup:
    python scripts/spike_autoloader_test_neuedate.py --cleanup

The script can also run in a Databricks Workspace notebook.
"""

import sys

from pyspark.sql import functions as F

try:
    spark  # noqa: B018
except NameError:
    from olist_pipeline.config import get_spark
    spark = get_spark()


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

SOURCE_VOLUME = "/Volumes/olistcatalog/source/myfiles"

CUSTOMERS_FILE = (
    f"{SOURCE_VOLUME}/olist_customers_dataset.csv"
)
REVIEWS_FILE_GLOB = "*reviews*.csv"

SPIKE_SCHEMA = "olistcatalog.spike"

INPUT_VOLUME = "olistcatalog.spike.input_files"
CHECKPOINT_VOLUME = "olistcatalog.spike.checkpoints"

INPUT_DIR = "/Volumes/olistcatalog/spike/input_files/customers"
CHECKPOINT_DIR = "/Volumes/olistcatalog/spike/checkpoints"

CUSTOMERS_TARGET = "olistcatalog.spike.autoloader_customers"
REVIEWS_TARGET = "olistcatalog.spike.autoloader_reviews"

CUSTOMERS_REFERENCE = "olistcatalog.source.customers"
REVIEWS_REFERENCE = "olistcatalog.source.reviews"


results = []


# ---------------------------------------------------------
# Test helper
# ---------------------------------------------------------

def run_step(name, fn):
    try:
        detail = fn()
        results.append((name, True, str(detail or "")))
        print(f"[PASS] {name}: {detail or ''}")
        return detail
    except Exception as exc:
        detail = f"{type(exc).__name__}: {str(exc)[:500]}"
        results.append((name, False, detail))
        print(f"[FAIL] {name}: {detail}")
        return None


# ---------------------------------------------------------
# Auto Loader helper
# ---------------------------------------------------------

def run_autoloader(
    input_path,
    target,
    checkpoint_name,
    file_glob="*.csv",
    multiline=False,
    escape=None,
):
    reader = (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("cloudFiles.inferColumnTypes", "false")
        .option("cloudFiles.schemaLocation",
                f"{CHECKPOINT_DIR}/{checkpoint_name}/schema")
        .option("header", "true")
        .option("pathGlobFilter", file_glob)
    )

    if multiline:
        reader = reader.option("multiLine", "true")

    if escape is not None:
        reader = reader.option("escape", escape)

    stream = (
        reader.load(input_path)
        .select(
            "*",
            F.col("_metadata.file_path").alias("_source_file"),
            F.current_timestamp().alias("_ingested_at"),
        )
    )

    query = (
        stream.writeStream
        .option(
            "checkpointLocation",
            f"{CHECKPOINT_DIR}/{checkpoint_name}/stream",
        )
        .trigger(availableNow=True)
        .toTable(target)
    )

    query.awaitTermination()


# ---------------------------------------------------------
# Cleanup
# ---------------------------------------------------------

if "--cleanup" in sys.argv:
    spark.sql(f"DROP SCHEMA IF EXISTS {SPIKE_SCHEMA} CASCADE")
    print(f"Dropped {SPIKE_SCHEMA}")
else:

    # Start with a clean, isolated test environment.
    spark.sql(f"DROP SCHEMA IF EXISTS {SPIKE_SCHEMA} CASCADE")

    def setup():
        spark.sql(f"CREATE SCHEMA {SPIKE_SCHEMA}")
        spark.sql(f"CREATE VOLUME {INPUT_VOLUME}")
        spark.sql(f"CREATE VOLUME {CHECKPOINT_VOLUME}")
        return "Scratch schema and both volumes created"

    run_step("0 Setup schema and volumes", setup)

    # -----------------------------------------------------
    # Test 1: Prepare initial customer file
    # -----------------------------------------------------

    def prepare_initial_file():
        source_df = (
            spark.read
            .option("header", "true")
            .option("inferSchema", "false")
            .csv(CUSTOMERS_FILE)
        )

        source_rows = source_df.count()

        (
            source_df.coalesce(1)
            .write
            .mode("overwrite")
            .option("header", "true")
            .csv(f"{INPUT_DIR}/batch_1")
        )

        return f"Initial file prepared with {source_rows} rows"

    run_step("1 Prepare initial customer CSV", prepare_initial_file)

    # -----------------------------------------------------
    # Test 2: First Auto Loader run
    # -----------------------------------------------------

    def customers_run_1():
        run_autoloader(
            input_path=INPUT_DIR,
            target=CUSTOMERS_TARGET,
            checkpoint_name="customers",
        )

        actual = spark.table(CUSTOMERS_TARGET).count()
        expected = spark.table(CUSTOMERS_REFERENCE).count()

        assert actual == expected, (
            f"Auto Loader rows={actual}, "
            f"source table rows={expected}"
        )

        return f"Initial ingestion: {actual} rows"

    run_step("2 First Auto Loader run", customers_run_1)

    # -----------------------------------------------------
    # Test 3: Second run without new files
    # -----------------------------------------------------

    def customers_run_2():
        before = spark.table(CUSTOMERS_TARGET).count()

        run_autoloader(
            input_path=INPUT_DIR,
            target=CUSTOMERS_TARGET,
            checkpoint_name="customers",
        )

        after = spark.table(CUSTOMERS_TARGET).count()

        assert after == before, (
            f"Rows changed without new files: {before} -> {after}"
        )

        return f"No additional rows: {after}"

    run_step("3 Second run without new files", customers_run_2)

    # -----------------------------------------------------
    # Test 4: Add a new file and run Auto Loader again
    # -----------------------------------------------------

    def customers_new_file():
        new_file_df = (
            spark.table(CUSTOMERS_REFERENCE)
            .limit(10)
        )

        (
            new_file_df.coalesce(1)
            .write
            .mode("overwrite")
            .option("header", "true")
            .csv(f"{INPUT_DIR}/batch_2")
        )

        before = spark.table(CUSTOMERS_TARGET).count()

        run_autoloader(
            input_path=INPUT_DIR,
            target=CUSTOMERS_TARGET,
            checkpoint_name="customers",
        )

        after = spark.table(CUSTOMERS_TARGET).count()

        assert after == before + 10, (
            f"Expected 10 new rows, got {after - before}"
        )

        return f"New file detected: +{after - before} rows"

    run_step("4 New file is detected", customers_new_file)

    # -----------------------------------------------------
    # Test 5: Reviews CSV with multiline and escaped quotes
    # -----------------------------------------------------

    def reviews_multiline_and_escape():
        # Check that a matching reviews file exists.
        files = (
            spark.read.format("binaryFile")
            .option("pathGlobFilter", REVIEWS_FILE_GLOB)
            .load(SOURCE_VOLUME)
            .select("path")
            .collect()
        )

        assert len(files) == 1, (
            f"Expected exactly one reviews CSV, found {len(files)}"
        )

        # Auto Loader reads the original reviews CSV directly.
        run_autoloader(
            input_path=SOURCE_VOLUME,
            target=REVIEWS_TARGET,
            checkpoint_name="reviews",
            file_glob=REVIEWS_FILE_GLOB,
            multiline=True,
            escape='"',
        )

        actual_df = spark.table(REVIEWS_TARGET)
        reference_df = spark.table(REVIEWS_REFERENCE)

        actual_rows = actual_df.count()
        reference_rows = reference_df.count()

        # Compare parser-sensitive values with the existing source table.
        def content_metrics(df):
            combined = F.concat_ws(
                " ",
                F.col("review_comment_title"),
                F.col("review_comment_message"),
            )

            return df.select(
                F.sum(
                    F.when(F.instr(combined, "\n") > 0, 1).otherwise(0)
                ).alias("rows_with_newline"),
                F.sum(
                    F.when(F.instr(combined, '"') > 0, 1).otherwise(0)
                ).alias("rows_with_quotes"),
            ).first()

        actual_metrics = content_metrics(actual_df)
        reference_metrics = content_metrics(reference_df)

        assert actual_rows == reference_rows, (
            f"Row count mismatch: Auto Loader={actual_rows}, "
            f"source={reference_rows}"
        )

        assert actual_metrics == reference_metrics, (
            f"Parser-sensitive values differ: "
            f"Auto Loader={actual_metrics}, source={reference_metrics}"
        )

        return (
            f"Rows={actual_rows}; "
            f"rows with newline={actual_metrics.rows_with_newline}; "
            f"rows with quotes={actual_metrics.rows_with_quotes}"
        )

    run_step("5 Reviews multiline and escape handling",
             reviews_multiline_and_escape)

    # -----------------------------------------------------
    # Test 6: File lineage
    # -----------------------------------------------------

    def lineage():
        files = (
            spark.table(CUSTOMERS_TARGET)
            .select("_source_file")
            .distinct()
            .collect()
        )

        assert len(files) == 2, (
            f"Expected 2 source files, found {len(files)}"
        )

        assert all(row["_source_file"] for row in files)

        return [row["_source_file"] for row in files]

    run_step("6 Source-file lineage", lineage)

    # -----------------------------------------------------
    # Summary
    # -----------------------------------------------------

    print("\n=== SPIKE SUMMARY ===")

    for name, ok, detail in results:
        status = "PASS" if ok else "FAIL"
        print(f"{status}: {name} - {detail}")

    failed = [name for name, ok, _ in results if not ok]

    print(f"\nPassed: {len(results) - len(failed)}")
    print(f"Failed: {len(failed)}")

    print(
        "\nCleanup after reviewing the results:\n"
        "python scripts/spike_autoloader_test_neuedate.py --cleanup"
    )
