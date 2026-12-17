"""Bronze ingestion with Auto Loader (availableNow): CSV files in a volume -> Delta tables.

Every file is processed exactly once (tracked in the checkpoint). All columns stay text.
Lineage columns: _source_file, _batch_id, _ingested_at (+ Auto Loader's _rescued_data).
"""

from __future__ import annotations

from pyspark.sql import functions as F

from olist_pipeline.config import (
    BRONZE_SCHEMA,
    CATALOG,
    CHECKPOINT_ROOT,
    META_SCHEMA,
    source_location,
    table,
)
from olist_pipeline.ingestion.options import autoloader_options
from olist_pipeline.run_log import log_run, now

LAYER = "bronze"


def ensure_infrastructure(spark) -> None:
    """meta schema + checkpoint volume (idempotent)."""
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{META_SCHEMA}")
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{META_SCHEMA}.checkpoints")


def _count(spark, target: str) -> int:
    return spark.table(target).count() if spark.catalog.tableExists(target) else 0


def ingest_table(spark, name: str, batch_id: str) -> dict:
    """Load new files of one table into bronze. Never raises: returns the run-log record."""
    target = table(BRONZE_SCHEMA, name)
    directory, pattern = source_location(name)
    state_dir = f"{CHECKPOINT_ROOT}/{BRONZE_SCHEMA}/{name}"
    started = now()
    try:
        before = _count(spark, target)
        stream = (
            spark.readStream.format("cloudFiles")
            .options(**autoloader_options(name, f"{state_dir}/schema", pattern))
            .load(directory)
            .select(
                "*",
                F.col("_metadata.file_path").alias("_source_file"),
                F.lit(batch_id).alias("_batch_id"),
                F.current_timestamp().alias("_ingested_at"),
            )
        )
        query = (
            stream.writeStream.option("checkpointLocation", f"{state_dir}/stream")
            .trigger(availableNow=True)  # serverless only supports availableNow
            .toTable(target)
        )
        query.awaitTermination()
        rows = _count(spark, target) - before
        return log_run(
            spark, batch_id=batch_id, layer=LAYER, table_name=name, target_table=target,
            status="success", rows_written=rows, started_at=started,
            message="no new files" if rows == 0 else None,
        )
    except Exception as exc:  # noqa: BLE001 - logged, the runner decides the exit code
        return log_run(
            spark, batch_id=batch_id, layer=LAYER, table_name=name, target_table=target,
            status="failed", rows_written=None, started_at=started, message=str(exc),
        )