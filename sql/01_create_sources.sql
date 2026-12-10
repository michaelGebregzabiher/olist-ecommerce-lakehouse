-- ============ Teil A: Prod-Quelltabellen aus dem Volume (Rohdaten, Typen wie in der CSV erkannt) ============

CREATE OR REPLACE TABLE olistcatalog.source.orders AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_orders_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'order_id string, customer_id string, order_status string, order_purchase_timestamp string, order_approved_at string, order_delivered_carrier_date string, order_delivered_customer_date string, order_estimated_delivery_date string'
);

CREATE OR REPLACE TABLE olistcatalog.source.order_items AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_order_items_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'order_id string, order_item_id string, product_id string, seller_id string, shipping_limit_date string, price string, freight_value string'
);

CREATE OR REPLACE TABLE olistcatalog.source.customers AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_customers_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'customer_id string, customer_unique_id string, customer_zip_code_prefix string, customer_city string, customer_state string'
);

CREATE OR REPLACE TABLE olistcatalog.source.payments AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_order_payments_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'order_id string, payment_sequential string, payment_type string, payment_installments string, payment_value string'
);

CREATE OR REPLACE TABLE olistcatalog.source.products AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_products_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'product_id string, product_category_name string, product_name_lenght string, product_description_lenght string, product_photos_qty string, product_weight_g string, product_length_cm string, product_height_cm string, product_width_cm string'
);

CREATE OR REPLACE TABLE olistcatalog.source.sellers AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_sellers_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'seller_id string, seller_zip_code_prefix string, seller_city string, seller_state string'
);

CREATE OR REPLACE TABLE olistcatalog.source.category_translation AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/product_category_name_translation.csv',
  format => 'csv',
  header => true,
  schema => 'product_category_name string, product_category_name_english string'
);

CREATE OR REPLACE TABLE olistcatalog.source.geolocation AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_geolocation_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'geolocation_zip_code_prefix string, geolocation_lat string, geolocation_lng string, geolocation_city string, geolocation_state string'
);

-- Reviews: alle Spalten als Text, wie erkannt. Typen werden erst in Silver gesetzt.
-- multiLine und escape sind nur Lese-Optionen, damit Freitext mit Zeilenumbruechen
-- nicht in mehrere Zeilen zerfaellt.
CREATE OR REPLACE TABLE olistcatalog.source.reviews AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_order_reviews_dataset.csv',
  format => 'csv',
  header => true,
  multiLine => true,
  escape => '"',
  schema => 'review_id string, order_id string, review_score string, review_comment_title string, review_comment_message string, review_creation_date string, review_answer_timestamp string'
);

-- ============ Teil B: Dev-Stichprobe (ca. 20 %, konsistent, Werte unveraendert) ============

CREATE OR REPLACE TABLE dev_olistcatalog.source.orders AS
SELECT * FROM olistcatalog.source.orders
WHERE pmod(hash(order_id), 5) = 0;

CREATE OR REPLACE TABLE dev_olistcatalog.source.order_items AS
SELECT i.* FROM olistcatalog.source.order_items i
JOIN dev_olistcatalog.source.orders o ON i.order_id = o.order_id;

CREATE OR REPLACE TABLE dev_olistcatalog.source.payments AS
SELECT p.* FROM olistcatalog.source.payments p
JOIN dev_olistcatalog.source.orders o ON p.order_id = o.order_id;

CREATE OR REPLACE TABLE dev_olistcatalog.source.reviews AS
SELECT r.* FROM olistcatalog.source.reviews r
JOIN dev_olistcatalog.source.orders o ON r.order_id = o.order_id;

CREATE OR REPLACE TABLE dev_olistcatalog.source.customers AS
SELECT c.* FROM olistcatalog.source.customers c
WHERE c.customer_id IN (
  SELECT customer_id FROM dev_olistcatalog.source.orders
);

CREATE OR REPLACE TABLE dev_olistcatalog.source.products AS
SELECT p.* FROM olistcatalog.source.products p
WHERE p.product_id IN (
  SELECT product_id FROM dev_olistcatalog.source.order_items
);

CREATE OR REPLACE TABLE dev_olistcatalog.source.sellers AS
SELECT s.* FROM olistcatalog.source.sellers s
WHERE s.seller_id IN (
  SELECT seller_id FROM dev_olistcatalog.source.order_items
);

CREATE OR REPLACE TABLE dev_olistcatalog.source.category_translation AS
SELECT * FROM olistcatalog.source.category_translation;

-- geolocation zuletzt: braucht die Dev-Kunden und Dev-Verkaeufer
CREATE OR REPLACE TABLE dev_olistcatalog.source.geolocation AS
SELECT g.* FROM olistcatalog.source.geolocation g
WHERE g.geolocation_zip_code_prefix IN (
  SELECT customer_zip_code_prefix FROM dev_olistcatalog.source.customers
  UNION
  SELECT seller_zip_code_prefix FROM dev_olistcatalog.source.sellers
);