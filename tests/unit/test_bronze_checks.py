from olist_pipeline.config import SOURCE_TABLES
from olist_pipeline.quality.bronze_checks import evaluate, sql_checks
from olist_pipeline.quality.contract import CONTRACT, META_COLUMNS


def _ref(name: str) -> str:
    return f"cat.bronze.{name}"


def test_contract_covers_every_source_table():
    assert set(CONTRACT) == set(SOURCE_TABLES)


def test_contract_has_no_meta_columns_and_valid_types():
    for name, cols in CONTRACT.items():
        assert not set(cols) & set(META_COLUMNS), name
        for typ in cols.values():
            assert typ in {"string", "int", "double", "timestamp", "decimal(10,2)"}, (name, typ)


def test_check_ids_are_unique_and_kinds_valid():
    checks = sql_checks(_ref)
    ids = [c.id for c in checks]
    assert len(ids) == len(set(ids))
    assert {c.kind for c in checks} <= {"zero", "info"}


def test_checks_use_bronze_tables_only():
    for c in sql_checks(_ref):
        assert c.table in SOURCE_TABLES, c.id
        assert "cat.bronze." in c.sql, c.id
        assert "{" not in c.sql and "}" not in c.sql, c.id  # no unresolved f-string
        assert c.sql.lstrip().upper().startswith("SELECT"), c.id


def test_referential_and_range_rules_are_hard_rules():
    kinds = {c.id: c.kind for c in sql_checks(_ref)}
    for check_id in ("order_items.orphan_orders", "payments.orphan_orders",
                     "reviews.orphan_orders", "reviews.score_range", "orders.key_unique"):
        assert kinds[check_id] == "zero"


def test_known_data_issues_are_info_only():
    kinds = {c.id: c.kind for c in sql_checks(_ref)}
    for check_id in ("orders.without_items", "orders.delivered_before_carrier",
                     "products.without_category", "geolocation.exact_duplicate_rows",
                     "reviews.multi_review_orders"):
        assert kinds[check_id] == "info"


def test_evaluate():
    assert evaluate("zero", 0) == "pass"
    assert evaluate("zero", 3) == "fail"
    assert evaluate("info", 123) == "info"
    assert evaluate("zero", None) == "error"