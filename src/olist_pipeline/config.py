import os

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

# The raw CSV files exist only in the prod catalog (dev has no volume). d.h in the dev are in form of tables which are sampled from source files in prod. The path is relative to the volume mounted in the prod cluster.
RAW_FILES_PATH = "/Volumes/olistcatalog/source/myfiles"


def table(schema: str, name: str) -> str:
    return f"{CATALOG}.{schema}.{name}"


def get_spark():
    from databricks.connect import DatabricksSession
    return DatabricksSession.builder.getOrCreate()