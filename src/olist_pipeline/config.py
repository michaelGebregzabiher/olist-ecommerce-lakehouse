import os

ENV = os.getenv("OLIST_ENV", "dev")

_ENVIRONMENTS = {
    "dev": {"catalog": "dev_olistcatalog", "source_schema": "dev_olistschema"},
    "prod": {"catalog": "olistcatalog", "source_schema": "olistschema"},
}

_cfg = _ENVIRONMENTS[ENV]
CATALOG = os.getenv("OLIST_CATALOG", _cfg["catalog"])
SOURCE_SCHEMA = os.getenv("OLIST_SOURCE_SCHEMA", _cfg["source_schema"])
BRONZE_SCHEMA = "bronze"
SILVER_SCHEMA = "silver"
GOLD_SCHEMA = "gold"


def table(schema: str, name: str) -> str:
    return f"{CATALOG}.{schema}.{name}"


def get_spark():
    from databricks.connect import DatabricksSession
    return DatabricksSession.builder.getOrCreate()

# [DEFAULT]
# host = https://dbc-f19f1127-22de.cloud.databricks.com
# auth_type = databricks-cli
# serverless_compute_id = auto