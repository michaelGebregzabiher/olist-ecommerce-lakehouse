"""Raw file layout of the Olist dataset: one CSV per table, read options per table.

Prod keeps the files flat in the volume (``RAW_FILES_PATH/<filename>``).
Dev gets one sub-folder per table (``<dev volume>/<table>/part-*.csv``).
No Spark import here, so this module is testable without PySpark.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SourceFile:
    table: str
    filename: str  # file name in the prod volume
    read_options: dict[str, str] = field(default_factory=dict)


SOURCE_FILES: dict[str, SourceFile] = {
    f.table: f
    for f in (
        SourceFile("orders", "olist_orders_dataset.csv"),
        SourceFile("order_items", "olist_order_items_dataset.csv"),
        SourceFile("customers", "olist_customers_dataset.csv"),
        SourceFile("payments", "olist_order_payments_dataset.csv"),
        SourceFile("products", "olist_products_dataset.csv"),
        SourceFile("sellers", "olist_sellers_dataset.csv"),
        SourceFile("category_translation", "product_category_name_translation.csv"),
        SourceFile("geolocation", "olist_geolocation_dataset.csv"),
        # review comments contain line breaks and quotes
        SourceFile("reviews", "olist_order_reviews_dataset.csv",
                   {"multiLine": "true", "escape": '"'}),
    )
}