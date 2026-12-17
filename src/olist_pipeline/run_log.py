"""ETL run log: one row per table and layer run in meta.etl_run_log."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from olist_pipeline.config import META_SCHEMA, table

RUN_LOG_TABLE = table(META_SCHEMA, "etl_run_log")

_DDL = f"""
CREATE TABLE IF NOT EXISTS {RUN_LOG_TABLE} (
  batch_id      STRING,
  layer         STRING,
  table_name    STRING,
  target_table  STRING,
  status        STRING,
  rows_written  BIGINT,
  started_at    TIMESTAMP,
  finished_at   TIMESTAMP,
  message       STRING
)
"""


def now() -> datetime:
    return datetime.now(timezone.utc)


def new_batch_id() -> str:
    return f"{now():%Y%m%dT%H%M%SZ}_{uuid.uuid4().hex[:6]}"


def ensure_run_log(spark) -> None:
    spark.sql(_DDL)


def log_run(
    spark,
    *,
    batch_id: str,
    layer: str,
    table_name: str,
    target_table: str,
    status: str,
    rows_written: int | None,
    started_at: datetime,
    message: str | None = None,
) -> dict:
    """Append one row to the run log and return it as a dict."""
    record = {
        "batch_id": batch_id,
        "layer": layer,
        "table_name": table_name,
        "target_table": target_table,
        "status": status,
        "rows_written": rows_written,
        "started_at": started_at,
        "finished_at": now(),
        "message": (message or "")[:2000] or None,
    }
    spark.createDataFrame(
        [tuple(record.values())],
        schema=(
            "batch_id string, layer string, table_name string, target_table string, "
            "status string, rows_written bigint, started_at timestamp, "
            "finished_at timestamp, message string"
        ),
    ).write.mode("append").saveAsTable(RUN_LOG_TABLE)
    return record