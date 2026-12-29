"""Expected Bronze columns per table and the type each column will get in Silver.

Bronze keeps everything as text. This contract is used to
  * detect schema drift (missing / unexpected columns):Schema-Drift-Erkennung: Vergleicht die tatsächlichen Spalten in Bronze mit dem Contract. Fehlt eine Spalte oder ist eine neue dazugekommen, schlägt der Check Alarm. ,
  * test whether every non-empty value CAN be cast to its intended type.:Cast-Validierung (Typ-Prüfung): Prüft, ob sich jeder nicht-leere Textwert in Bronze tatsächlich fehlerfrei in den vorgesehenen Silver-Typ (int, timestamp, decimal(10,2), double) umwandeln lässt, ohne NULL-Werte durch kaputte Casts zu erzeugen.
No Spark import here.
"""

from __future__ import annotations

# Technical columns added by Auto Loader / bronze.py (not part of the contract).
META_COLUMNS = ("_rescued_data", "_source_file", "_batch_id", "_ingested_at")

CONTRACT: dict[str, dict[str, str]] = {         #Ein verschachteltes Dictionary (Tabellenname -> {Spaltenname: Ziel-Datentyp})
    "orders": {
        "order_id": "string",
        "customer_id": "string",
        "order_status": "string",
        "order_purchase_timestamp": "timestamp",
        "order_approved_at": "timestamp",
        "order_delivered_carrier_date": "timestamp",
        "order_delivered_customer_date": "timestamp",
        "order_estimated_delivery_date": "timestamp",
    },
    "order_items": {
        "order_id": "string",
        "order_item_id": "int",
        "product_id": "string",
        "seller_id": "string",
        "shipping_limit_date": "timestamp",
        "price": "decimal(10,2)",
        "freight_value": "decimal(10,2)",
    },
    "payments": {
        "order_id": "string",
        "payment_sequential": "int",
        "payment_type": "string",
        "payment_installments": "int",
        "payment_value": "decimal(10,2)",
    },
    "customers": {
        "customer_id": "string",
        "customer_unique_id": "string",
        "customer_zip_code_prefix": "string",
        "customer_city": "string",
        "customer_state": "string",
    },
    "sellers": {
        "seller_id": "string",
        "seller_zip_code_prefix": "string",
        "seller_city": "string",
        "seller_state": "string",
    },
    # Tippfehler im Originaldatensatz (product_name_lenght d.h lenght statt length). Hinweis: Die Spalte wird in Bronze so übernommen, in Silver aber korrekt umbenannt. 
    "products": {
        "product_id": "string",
        "product_category_name": "string",
        "product_name_lenght": "int",
        "product_description_lenght": "int",
        "product_photos_qty": "int",
        "product_weight_g": "int",
        "product_length_cm": "int",
        "product_height_cm": "int",
        "product_width_cm": "int",
    },
    "category_translation": {
        "product_category_name": "string",
        "product_category_name_english": "string",
    },
    "geolocation": {
        "geolocation_zip_code_prefix": "string",
        "geolocation_lat": "double",
        "geolocation_lng": "double",
        "geolocation_city": "string",
        "geolocation_state": "string",
    },
    "reviews": {
        "review_id": "string",
        "order_id": "string",
        "review_score": "int",
        "review_comment_title": "string",
        "review_comment_message": "string",
        "review_creation_date": "timestamp",
        "review_answer_timestamp": "timestamp",
    },
}