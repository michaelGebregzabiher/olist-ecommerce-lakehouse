### Datenerfassung

Die Schicht zur Datenerfassung (Data Acquisition Layer) ist für das Beschaffen, Organisieren, Einlesen und Validieren der E-Commerce-Quelldaten von Olist zuständig.

Die ursprünglichen CSV-Datensätze werden in Unity Catalog Volumes innerhalb der PROD-Umgebung gespeichert. Ein reduzierter Beispieldatensatz wird separat in der DEV-Umgebung vorgehalten, um Entwicklungs- und Testaktivitäten zu unterstützen, ohne dabei die vollständigen Quelldaten verarbeiten zu müssen.

Mithilfe von Databricks SQL und PySpark werden die CSV-Dateien in Unity Catalog-Quelltabellen eingelesen, wobei explizit definierte Schemata sowie umgebungsspezifische Konfigurationen zum Einsatz kommen.

Es werden erste Datenanalysen (Data Profiling) und Qualitätsprüfungen durchgeführt, um fehlende Werte, Duplikate, Verletzungen von Primärschlüsselbedingungen sowie potenzielle Dateninkonsistenzen zu identifizieren.

Die daraus resultierenden Quelltabellen bilden die Grundlage für die nachgelagerten Bronze-, Silver- und Gold-Schichten der Medallion-Architektur.

### Hier ist eine kurze Übersicht zu den Statistiken der Quelldaten 

9 CSV files under /Volumes/olistcatalog/source/myfiles

    ======================================================================
    olist_customers_dataset.csv
    Size     : 9,033,957 bytes (8.62 MB)
    Modified : 2026-12-05 10:10
    Rows     : 99,441
    Columns  : 5
    column                    type             nulls   null %
    customer_id               string               0     0.0%
    customer_unique_id        string               0     0.0%
    customer_zip_code_prefix  int                  0     0.0%
    customer_city             string               0     0.0%
    customer_state            string               0     0.0%
    Fully duplicated rows: 0

    ======================================================================
    olist_geolocation_dataset.csv
    Size     : 61,273,883 bytes (58.44 MB)
    Modified : 2026-12-05 10:11
    Rows     : 1,000,163
    Columns  : 5
    column                       type             nulls   null %
    geolocation_zip_code_prefix  int                  0     0.0%
    geolocation_lat              double               0     0.0%
    geolocation_lng              double               0     0.0%
    geolocation_city             string               0     0.0%
    geolocation_state            string               0     0.0%
    Fully duplicated rows: 261,831

    ======================================================================
    olist_order_items_dataset.csv
    Size     : 15,438,671 bytes (14.72 MB)
    Modified : 2026-12-05 10:10
    Rows     : 112,650
    Columns  : 7
    column               type             nulls   null %
    order_id             string               0     0.0%
    order_item_id        int                  0     0.0%
    product_id           string               0     0.0%
    seller_id            string               0     0.0%
    shipping_limit_date  timestamp            0     0.0%
    price                double               0     0.0%
    freight_value        double               0     0.0%
    Fully duplicated rows: 0

    ======================================================================
    olist_order_payments_dataset.csv
    Size     : 5,777,138 bytes (5.51 MB)
    Modified : 2026-12-05 10:10
    Rows     : 103,886
    Columns  : 5
    column                type             nulls   null %
    order_id              string               0     0.0%
    payment_sequential    int                  0     0.0%
    payment_type          string               0     0.0%
    payment_installments  int                  0     0.0%
    payment_value         double               0     0.0%
    Fully duplicated rows: 0

    ======================================================================
    olist_order_reviews_dataset.csv
    Size     : 14,451,670 bytes (13.78 MB)
    Modified : 2026-12-05 10:10
    Rows     : 99,224
    Columns  : 7
    column                   type             nulls   null %
    review_id                string               0     0.0%
    order_id                 string               0     0.0%
    review_score             int                  0     0.0%
    review_comment_title     string          87,656    88.3%
    review_comment_message   string          58,247    58.7%
    review_creation_date     timestamp            0     0.0%
    review_answer_timestamp  timestamp            0     0.0%
    Fully duplicated rows: 0

    ======================================================================
    olist_orders_dataset.csv
    Size     : 17,654,914 bytes (16.84 MB)
    Modified : 2026-11-30 11:59
    Rows     : 99,441
    Columns  : 8
    column                         type             nulls   null %
    order_id                       string               0     0.0%
    customer_id                    string               0     0.0%
    order_status                   string               0     0.0%
    order_purchase_timestamp       timestamp            0     0.0%
    order_approved_at              timestamp          160     0.2%
    order_delivered_carrier_date   timestamp        1,783     1.8%
    order_delivered_customer_date  timestamp        2,965     3.0%
    order_estimated_delivery_date  timestamp            0     0.0%
    Fully duplicated rows: 0

    ======================================================================
    olist_products_dataset.csv
    Size     : 2,379,446 bytes (2.27 MB)
    Modified : 2026-12-05 10:10
    Rows     : 32,951
    Columns  : 9
    column                      type             nulls   null %
    product_id                  string               0     0.0%
    product_category_name       string             610     1.9%
    product_name_lenght         int                610     1.9%
    product_description_lenght  int                610     1.9%
    product_photos_qty          int                610     1.9%
    product_weight_g            int                  2     0.0%
    product_length_cm           int                  2     0.0%
    product_height_cm           int                  2     0.0%
    product_width_cm            int                  2     0.0%
    Fully duplicated rows: 0

    ======================================================================
    olist_sellers_dataset.csv
    Size     : 174,703 bytes (0.17 MB)
    Modified : 2026-12-05 10:10
    Rows     : 3,095
    Columns  : 4
    column                  type             nulls   null %
    seller_id               string               0     0.0%
    seller_zip_code_prefix  int                  0     0.0%
    seller_city             string               0     0.0%
    seller_state            string               0     0.0%
    Fully duplicated rows: 0

    ======================================================================
    product_category_name_translation.csv
    Size     : 2,613 bytes (0.00 MB)
    Modified : 2026-12-05 10:10
    Rows     : 71
    Columns  : 2
    column                         type             nulls   null %
    product_category_name          string               0     0.0%
    product_category_name_english  string               0     0.0%
    Fully duplicated rows: 0

    file                                             MB         rows  cols  null cols    dupes
    olist_customers_dataset.csv                    8.62       99,441     5          0        0
    olist_geolocation_dataset.csv                 58.44    1,000,163     5          0  261,831
    olist_order_items_dataset.csv                 14.72      112,650     7          0        0
    olist_order_payments_dataset.csv               5.51      103,886     5          0        0
    olist_order_reviews_dataset.csv               13.78       99,224     7          2        0
    olist_orders_dataset.csv                      16.84       99,441     8          3        0
    olist_products_dataset.csv                     2.27       32,951     9          8        0
    olist_sellers_dataset.csv                      0.17        3,095     4          0        0
    product_category_name_translation.csv          0.00           71     2          0        0