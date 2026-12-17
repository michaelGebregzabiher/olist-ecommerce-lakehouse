import pytest

from olist_pipeline.ingestion.options import autoloader_options


def test_options_for_plain_table():
    opts = autoloader_options("orders", "/s/schema", "olist_orders_dataset.csv")
    assert opts["cloudFiles.format"] == "csv"
    assert opts["cloudFiles.inferColumnTypes"] == "false"
    assert opts["cloudFiles.schemaLocation"] == "/s/schema"
    assert opts["pathGlobFilter"] == "olist_orders_dataset.csv"
    assert "multiLine" not in opts


def test_reviews_get_multiline_and_escape():
    opts = autoloader_options("reviews", "/s/schema", "*.csv")
    assert opts["multiLine"] == "true"
    assert opts["escape"] == '"'


def test_unknown_table_raises():
    with pytest.raises(ValueError):
        autoloader_options("nope", "/s", "*.csv")