"""Run the Bronze data-quality profile (Spark part) and store the results in meta.dq_results."""

from __future__ import annotations

from olist_pipeline.config import (
    BRONZE_SCHEMA,
    CATALOG,
    META_SCHEMA,
    SOURCE_TABLES,
    source_path,
    table,
)
from olist_pipeline.quality.bronze_checks import Result, evaluate, sql_checks
from olist_pipeline.quality.contract import CONTRACT, META_COLUMNS
from olist_pipeline.run_log import now
from olist_pipeline.sources import SOURCE_FILES

DQ_TABLE = table(META_SCHEMA, "dq_results")


def _bronze(name: str) -> str:
    return table(BRONZE_SCHEMA, name)


def _res(check_id: str, tbl: str, kind: str, desc: str, value, detail: str = "") -> Result:
    value = None if value is None else int(value)
    return Result(check_id, tbl, kind, desc, value, evaluate(kind, value), detail)


def _error(check_id: str, tbl: str, kind: str, desc: str, exc: Exception) -> Result:
    return Result(check_id, tbl, kind, desc, None, "error", str(exc)[:300])


def integrity(spark, name: str) -> list[Result]:
    """Rows, rescued data, lineage, files/batches in one pass over the table."""
    ref = _bronze(name)
    row = spark.sql(
        f"SELECT count(*) AS n, "
        f"sum(CASE WHEN _rescued_data IS NOT NULL THEN 1 ELSE 0 END) AS rescued, "
        f"sum(CASE WHEN _source_file IS NULL OR _batch_id IS NULL OR _ingested_at IS NULL "
        f"THEN 1 ELSE 0 END) AS lineage_nulls, "
        f"count(DISTINCT _source_file) AS files, count(DISTINCT _batch_id) AS batches "
        f"FROM {ref}"
    ).first()
    return [
        _res(f"{name}.not_empty", name, "zero", "table is empty (1 = empty)",
             1 if row["n"] == 0 else 0, f"rows={row['n']:,}"),
        _res(f"{name}.rows", name, "info", "row count", row["n"]),
        _res(f"{name}.rescued_data", name, "zero",
             "rows with _rescued_data (parse problems)", row["rescued"] or 0),
        _res(f"{name}.lineage_nulls", name, "zero",
             "rows without _source_file/_batch_id/_ingested_at", row["lineage_nulls"] or 0),
        _res(f"{name}.source_files", name, "info", "distinct source files", row["files"]),
        _res(f"{name}.batches", name, "info", "distinct load batches", row["batches"]),
    ]


def schema_contract(spark, name: str) -> Result:
    actual = set(spark.table(_bronze(name)).columns) - set(META_COLUMNS)
    expected = set(CONTRACT[name])
    missing, extra = sorted(expected - actual), sorted(actual - expected)
    detail = f"missing={missing} unexpected={extra}" if (missing or extra) else ""
    return _res(f"{name}.schema_contract", name, "zero",
                "columns differ from the expected contract", len(missing) + len(extra), detail)


def reconcile(spark, name: str) -> Result:
    """Bronze row count must equal the row count of the source file(s) read again."""
    options = SOURCE_FILES[name].read_options
    in_files = (
        spark.read.format("csv")
        .option("header", "true")
        .options(**options)
        .load(source_path(name))
        .count()
    )
    in_bronze = spark.table(_bronze(name)).count()
    return _res(f"{name}.reconcile_files", name, "zero",
                "|rows in bronze - rows in source files|", abs(in_bronze - in_files),
                f"bronze={in_bronze:,} files={in_files:,}")


def cast_failures(spark, name: str) -> list[Result]:
    """Per typed column: non-empty values that try_cast cannot convert."""
    typed = {c: t for c, t in CONTRACT[name].items() if t != "string"}
    if not typed:
        return []
    exprs = []
    for col, typ in typed.items():
        raw = f"nullif(trim(`{col}`), '')"
        exprs.append(
            f"sum(CASE WHEN {raw} IS NOT NULL AND try_cast({raw} AS {typ}) IS NULL "
            f"THEN 1 ELSE 0 END) AS `{col}`"
        )
    row = spark.sql(f"SELECT {', '.join(exprs)} FROM {_bronze(name)}").first()
    return [
        _res(f"{name}.cast.{col}", name, "zero", f"{col} not castable to {typ}", row[col] or 0)
        for col, typ in typed.items()
    ]


def run_sql_checks(spark) -> list[Result]:
    results = []
    for chk in sql_checks(_bronze):
        try:
            results.append(_res(chk.id, chk.table, chk.kind, chk.description,
                                spark.sql(chk.sql).first()[0]))
        except Exception as exc:  # noqa: BLE001 - one broken check must not stop the profile
            results.append(_error(chk.id, chk.table, chk.kind, chk.description, exc))
    return results


def profile_bronze(spark) -> list[Result]:
    results: list[Result] = []
    for name in SOURCE_TABLES:
        for step in (integrity, lambda s, n: [schema_contract(s, n)],
                     lambda s, n: [reconcile(s, n)], cast_failures):
            try:
                results += step(spark, name)
            except Exception as exc:  # noqa: BLE001
                results.append(_error(f"{name}.profile_step", name, "zero", "profile step", exc))
    return results + run_sql_checks(spark)


def persist(spark, batch_id: str, results: list[Result]) -> None:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{META_SCHEMA}")
    spark.sql(
        f"CREATE TABLE IF NOT EXISTS {DQ_TABLE} (batch_id STRING, checked_at TIMESTAMP, "
        f"layer STRING, table_name STRING, check_id STRING, description STRING, kind STRING, "
        f"value BIGINT, status STRING, detail STRING)"
    )
    ts = now()
    rows = [(batch_id, ts, "bronze", r.table, r.check_id, r.description, r.kind,
             r.value, r.status, r.detail or None) for r in results]
    spark.createDataFrame(
        rows,
        schema=("batch_id string, checked_at timestamp, layer string, table_name string, "
                "check_id string, description string, kind string, value bigint, "
                "status string, detail string"),
    ).write.mode("append").saveAsTable(DQ_TABLE)