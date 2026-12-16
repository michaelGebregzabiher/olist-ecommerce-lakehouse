import importlib

import pytest


def _load(monkeypatch, env):
    monkeypatch.setenv("OLIST_ENV", env)
    monkeypatch.delenv("OLIST_CATALOG", raising=False)
    import olist_pipeline.config as config

    return importlib.reload(config)


def test_prod_paths_are_flat_files(monkeypatch):
    cfg = _load(monkeypatch, "prod")
    assert cfg.source_path("orders") == "/Volumes/olistcatalog/source/myfiles/olist_orders_dataset.csv"
    assert cfg.source_location("orders") == (
        "/Volumes/olistcatalog/source/myfiles",
        "olist_orders_dataset.csv",
    )


def test_dev_paths_are_table_folders(monkeypatch):
    cfg = _load(monkeypatch, "dev")
    assert cfg.source_path("reviews") == "/Volumes/dev_olistcatalog/source/myfiles/reviews/*.csv"


def test_prod_raw_path_is_independent_of_env(monkeypatch):
    cfg = _load(monkeypatch, "dev")
    assert cfg.PROD_RAW_FILES_PATH == "/Volumes/olistcatalog/source/myfiles"


def test_unknown_table_raises(monkeypatch):
    cfg = _load(monkeypatch, "dev")
    with pytest.raises(ValueError):
        cfg.source_path("nope")