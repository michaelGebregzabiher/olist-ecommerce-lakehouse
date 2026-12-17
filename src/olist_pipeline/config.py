import os

from olist_pipeline.sources import SOURCE_FILES

ENV = os.getenv("OLIST_ENV", "dev")

_CATALOGS = {
    "dev": "dev_olistcatalog",
    "prod": "olistcatalog",
}

if ENV not in _CATALOGS:
    raise ValueError(f"OLIST_ENV must be one of {sorted(_CATALOGS)}, got {ENV!r}")

CATALOG = os.getenv("OLIST_CATALOG", _CATALOGS[ENV])
SOURCE_SCHEMA = os.getenv("OLIST_SOURCE_SCHEMA", "source")
BRONZE_SCHEMA = "bronze"
SILVER_SCHEMA = "silver"
GOLD_SCHEMA = "gold"
META_SCHEMA = "meta"

# Volume of the current environment (dev or prod)
RAW_FILES_PATH = f"/Volumes/{CATALOG}/{SOURCE_SCHEMA}/myfiles"
# Auto Loader schema/checkpoint state (volume `<catalog>.meta.checkpoints`, created by run_bronze.py)
CHECKPOINT_ROOT = f"/Volumes/{CATALOG}/{META_SCHEMA}/checkpoints"
# The original CSVs always live in the prod volume, whatever OLIST_ENV is.
PROD_RAW_FILES_PATH = "/Volumes/olistcatalog/source/myfiles"

# Tables of the raw dataset; file names and read options live in sources.py.
SOURCE_TABLES = tuple(SOURCE_FILES)
_PROD_FILENAMES = {name: f.filename for name, f in SOURCE_FILES.items()}


def source_location(table_name: str) -> tuple[str, str]:
    """(directory, file name pattern) for the current environment.

    Prod: flat files in the volume, fixed Olist file name.
    Dev: one sub-folder per table (written by scripts/make_dev_sample.py).
    """
    if table_name not in SOURCE_FILES:
        raise ValueError(f"Unknown table: {table_name!r}. Allowed: {sorted(SOURCE_FILES)}")
    if ENV == "prod":
        return RAW_FILES_PATH, SOURCE_FILES[table_name].filename
    return f"{RAW_FILES_PATH}/{table_name}", "*.csv"


def source_path(table_name: str) -> str:
    """Full CSV path (or glob) for spark.read."""
    directory, pattern = source_location(table_name)
    return f"{directory}/{pattern}"


def table(schema: str, name: str) -> str:
    return f"{CATALOG}.{schema}.{name}"


def get_spark():
    from databricks.connect import DatabricksSession

    return DatabricksSession.builder.getOrCreate()