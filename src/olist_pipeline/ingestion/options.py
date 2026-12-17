"""Auto Loader options per table. No Spark import, so it is testable without PySpark."""

from __future__ import annotations

from olist_pipeline.sources import SOURCE_FILES

BASE_OPTIONS: dict[str, str] = {
    "cloudFiles.format": "csv",
    "header": "true",
    # Bronze keeps every column as text; typing happens in Silver.
    "cloudFiles.inferColumnTypes": "false",
}


def autoloader_options(table: str, schema_location: str, file_pattern: str) -> dict[str, str]:
    """Options for spark.readStream.format("cloudFiles") of one table."""
    if table not in SOURCE_FILES:
        raise ValueError(f"Unknown table: {table!r}")
    return {
        **BASE_OPTIONS,
        "cloudFiles.schemaLocation": schema_location,
        "pathGlobFilter": file_pattern,
        **SOURCE_FILES[table].read_options,  # e.g. multiLine/escape for reviews
    }