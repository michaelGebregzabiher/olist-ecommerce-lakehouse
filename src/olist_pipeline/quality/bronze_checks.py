"""Bronze data-quality checks as data: SQL strings + expectations. No Spark import here.

kind = "zero"  -> hard rule: value must be 0, otherwise the check FAILS
kind = "info"  -> profiling number for the documentation, never fails

Bronze holds raw text, so every typed comparison goes through try_cast.
Assumption: each table currently comes from one file, so the whole Bronze table is the
current state. Resolving several file versions of the same key is a Silver task.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

TableRef = Callable[[str], str]  # table name -> fully qualified bronze table


@dataclass(frozen=True)
class Check:
    id: str
    table: str
    kind: str  # "zero" | "info"
    description: str
    sql: str  # returns exactly one number


@dataclass(frozen=True)
class Result:
    check_id: str
    table: str
    kind: str
    description: str
    value: int | None
    status: str  # pass | fail | info | error
    detail: str = ""


def evaluate(kind: str, value: int | None) -> str:
    if value is None:
        return "error"
    if kind == "zero":
        return "pass" if value == 0 else "fail"
    return "info"


# --- SQL helpers (bronze values are text) ----------------------------------------------
def _n(col: str) -> str:
    return f"nullif(trim({col}), '')"

def _ts(col: str) -> str:
    return f"try_cast({_n(col)} AS timestamp)"

def _dec(col: str) -> str:
    return f"try_cast({_n(col)} AS decimal(10,2))"

def _int(col: str) -> str:
    return f"try_cast({_n(col)} AS int)"

#----sicherzustellen, dass Schlüsselspalten vollständig und eindeutig sind.----
def _count(ref: str, where: str) -> str:
    return f"SELECT count(*) FROM {ref} WHERE {where}"

def _key_not_null(table: str, ref: str, cols: tuple[str, ...]) -> Check:      #prüft, ob Schlüsselwerte fehlen.
    where = " OR ".join(f"{_n(c)} IS NULL" for c in cols)
    return Check(f"{table}.key_not_null", table, "zero",          #Das erwartete Ergebnis ist 0, sonst FAIL.Es dürfen keine Datensätze mit fehlenden Schlüsselwerten existieren.
                 f"rows with empty key ({', '.join(cols)})", _count(ref, where))

def _key_unique(table: str, ref: str, cols: tuple[str, ...]) -> Check:        #prüft, ob Schlüsselwerte doppelt vorkommen.
    c = ", ".join(cols)
    return Check(f"{table}.key_unique", table, "zero", f"duplicate keys ({c})",
                 f"SELECT count(*) FROM (SELECT {c} FROM {ref} GROUP BY {c} "
                 f"HAVING count(*) > 1) AS d")
                 
def _orphans(check_id: str, table: str, kind: str, desc: str,
             child: str, ccol: str, parent: str, pcol: str) -> Check:
    return Check(check_id, table, kind, desc,
                 f"SELECT count(*) FROM {child} c LEFT ANTI JOIN {parent} p "
                 f"ON trim(c.{ccol}) = trim(p.{pcol})")

def _dups(check_id: str, table: str, desc: str, ref: str, cols: str) -> Check:
    return Check(check_id, table, "info", desc,
                 f"SELECT count(*) FROM (SELECT {cols} FROM {ref} GROUP BY {cols} "
                 f"HAVING count(*) > 1) AS d")

def sql_checks(t: TableRef) -> list[Check]:
    o, i, p, r = t("orders"), t("order_items"), t("payments"), t("reviews")
    c, s, pr = t("customers"), t("sellers"), t("products")
    tr, g = t("category_translation"), t("geolocation")
    delivered = "lower(trim(order_status)) = 'delivered'"
    deliv_ts = _ts("order_delivered_customer_date")

    return [
        # ---- orders -----------------------------------------------------------------
        _key_not_null("orders", o, ("order_id",)),
        _key_unique("orders", o, ("order_id",)),
        _orphans("orders.without_items", "orders", "info", "orders without any item",
                 o, "order_id", i, "order_id"),
        _orphans("orders.without_payments", "orders", "info", "orders without payment",
                 o, "order_id", p, "order_id"),
        _orphans("orders.without_reviews", "orders", "info", "orders without review",
                 o, "order_id", r, "order_id"),
        _orphans("orders.orphan_customers", "orders", "info", "orders with unknown customer_id",
                 o, "customer_id", c, "customer_id"),
        Check("orders.delivered_without_delivery_date", "orders", "info",
              "status delivered but no delivery date",
              _count(o, f"{delivered} AND {deliv_ts} IS NULL")),
        Check("orders.undelivered_with_delivery_date", "orders", "info",
              "status not delivered but delivery date set",
              _count(o, f"NOT ({delivered}) AND {deliv_ts} IS NOT NULL")),
        Check("orders.delivered_before_carrier", "orders", "info",
              "delivered to customer before handed to carrier",
              _count(o, f"{deliv_ts} < {_ts('order_delivered_carrier_date')}")),
        Check("orders.delivered_before_purchase", "orders", "info",
              "delivered before purchase",
              _count(o, f"{deliv_ts} < {_ts('order_purchase_timestamp')}")),
        Check("orders.approved_before_purchase", "orders", "info",
              "approved before purchase",
              _count(o, f"{_ts('order_approved_at')} < {_ts('order_purchase_timestamp')}")),
        Check("orders.estimated_before_purchase", "orders", "info",
              "estimated delivery before purchase",
              _count(o, f"{_ts('order_estimated_delivery_date')} < "
                        f"{_ts('order_purchase_timestamp')}")),
        # ---- order_items ------------------------------------------------------------
        _key_not_null("order_items", i, ("order_id", "order_item_id")),
        _key_unique("order_items", i, ("order_id", "order_item_id")),
        _orphans("order_items.orphan_orders", "order_items", "zero",
                 "items without order", i, "order_id", o, "order_id"),
        _orphans("order_items.orphan_products", "order_items", "info",
                 "items with unknown product_id", i, "product_id", pr, "product_id"),
        _orphans("order_items.orphan_sellers", "order_items", "info",
                 "items with unknown seller_id", i, "seller_id", s, "seller_id"),
        Check("order_items.price_not_positive", "order_items", "info", "price <= 0",
              _count(i, f"{_dec('price')} <= 0")),
        Check("orders.multi_seller_orders", "order_items", "info",
              "orders with items from more than one seller",
              f"SELECT count(*) FROM (SELECT order_id FROM {i} GROUP BY order_id "
              f"HAVING count(DISTINCT seller_id) > 1) AS d"),
        # ---- payments ---------------------------------------------------------------
        _key_not_null("payments", p, ("order_id", "payment_sequential")),
        _key_unique("payments", p, ("order_id", "payment_sequential")),
        _orphans("payments.orphan_orders", "payments", "zero",
                 "payments without order", p, "order_id", o, "order_id"),
        Check("payments.type_not_defined", "payments", "info", "payment_type = not_defined",
              _count(p, "lower(trim(payment_type)) = 'not_defined'")),
        Check("payments.value_zero", "payments", "info", "payment_value = 0",
              _count(p, f"{_dec('payment_value')} = 0")),
        Check("payments.installments_zero", "payments", "info", "payment_installments = 0",
              _count(p, f"{_int('payment_installments')} = 0")),
        Check("payments.multi_payment_orders", "payments", "info",
              "orders with more than one payment row",
              f"SELECT count(*) FROM (SELECT order_id FROM {p} GROUP BY order_id "
              f"HAVING count(*) > 1) AS d"),
        # ---- reviews ----------------------------------------------------------------
        Check("reviews.score_range", "reviews", "zero", "review_score is not an integer 1-5",
              _count(r, f"{_int('review_score')} IS NULL "
                        f"OR {_int('review_score')} NOT BETWEEN 1 AND 5")),
        _orphans("reviews.orphan_orders", "reviews", "zero",
                 "reviews without order", r, "order_id", o, "order_id"),
        _dups("reviews.duplicate_review_ids", "reviews",
              "review_id that appears more than once", r, "review_id"),
        _dups("reviews.duplicate_review_order_pairs", "reviews",
              "(review_id, order_id) pairs that appear more than once", r, "review_id, order_id"),
        _dups("reviews.multi_review_orders", "reviews",
              "orders with more than one review row", r, "order_id"),
        Check("reviews.answer_before_creation", "reviews", "info",
              "review answered before it was created",
              _count(r, f"{_ts('review_answer_timestamp')} < {_ts('review_creation_date')}")),
        # ---- customers --------------------------------------------------------------
        _key_not_null("customers", c, ("customer_id", "customer_unique_id")),
        _key_unique("customers", c, ("customer_id",)),
        Check("customers.zip_shorter_than_5", "customers", "info",
              "zip prefix shorter than 5 digits (leading zeros lost in the CSV)",
              _count(c, "length(trim(customer_zip_code_prefix)) < 5")),
        Check("customers.distinct_persons", "customers", "info",
              "distinct customer_unique_id (real persons)",
              f"SELECT count(DISTINCT customer_unique_id) FROM {c}"),
        Check("customers.repeat_persons", "customers", "info",
              "persons with more than one customer_id (repeat buyers)",
              f"SELECT count(*) FROM (SELECT customer_unique_id FROM {c} "
              f"GROUP BY customer_unique_id HAVING count(*) > 1) AS d"),
        Check("customers.zip_without_geolocation", "customers", "info",
              "distinct customer zip prefixes missing in geolocation",
              f"SELECT count(DISTINCT trim(c.customer_zip_code_prefix)) FROM {c} c "
              f"LEFT ANTI JOIN {g} g ON trim(c.customer_zip_code_prefix) = "
              f"trim(g.geolocation_zip_code_prefix)"),
        # ---- sellers ----------------------------------------------------------------
        _key_not_null("sellers", s, ("seller_id",)),
        _key_unique("sellers", s, ("seller_id",)),
        Check("sellers.zip_shorter_than_5", "sellers", "info",
              "zip prefix shorter than 5 digits",
              _count(s, "length(trim(seller_zip_code_prefix)) < 5")),
        # ---- products ---------------------------------------------------------------
        _key_not_null("products", pr, ("product_id",)),
        _key_unique("products", pr, ("product_id",)),
        Check("products.without_category", "products", "info", "products without category",
              _count(pr, f"{_n('product_category_name')} IS NULL")),
        Check("products.without_weight", "products", "info", "products without weight",
              _count(pr, f"{_n('product_weight_g')} IS NULL")),
        Check("products.categories_without_translation", "products", "info",
              "distinct categories without English translation",
              f"SELECT count(DISTINCT trim(a.product_category_name)) FROM {pr} a "
              f"LEFT ANTI JOIN {tr} b ON trim(a.product_category_name) = "
              f"trim(b.product_category_name) "
              f"WHERE {_n('a.product_category_name')} IS NOT NULL"),
        # ---- category_translation ---------------------------------------------------
        _key_not_null("category_translation", tr, ("product_category_name",)),
        _key_unique("category_translation", tr, ("product_category_name",)),
        # ---- geolocation ------------------------------------------------------------
        Check("geolocation.exact_duplicate_rows", "geolocation", "info",
              "rows that are exact duplicates of another row",
              f"SELECT (SELECT count(*) FROM {g}) - (SELECT count(*) FROM (SELECT DISTINCT "
              f"geolocation_zip_code_prefix, geolocation_lat, geolocation_lng, "
              f"geolocation_city, geolocation_state FROM {g}) AS d)"),
        Check("geolocation.distinct_zip_prefixes", "geolocation", "info",
              "distinct zip prefixes",
              f"SELECT count(DISTINCT trim(geolocation_zip_code_prefix)) FROM {g}"),
        Check("geolocation.zip_shorter_than_5", "geolocation", "info",
              "zip prefix shorter than 5 digits",
              _count(g, "length(trim(geolocation_zip_code_prefix)) < 5")),
        Check("geolocation.outside_brazil", "geolocation", "info",
              "coordinates outside Brazil's bounding box",
              _count(g, "try_cast(geolocation_lat AS double) NOT BETWEEN -34 AND 6 "
                        "OR try_cast(geolocation_lng AS double) NOT BETWEEN -74 AND -34")),
    ]