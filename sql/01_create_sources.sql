-- ============ Teil A: Prod-Quelltabellen aus dem Volume ============

CREATE OR REPLACE TABLE olistcatalog.source.orders AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_orders_dataset.csv',
  format => 'csv',
  header => true,
  schema => 'order_id string, customer_id string, order_status string, order_purchase_timestamp timestamp, order_approved_at timestamp, order_delivered_carrier_date timestamp, order_delivered_customer_date timestamp, order_estimated_delivery_date timestamp'
);

CREATE OR REPLACE TABLE olistcatalog.source.order_items AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_order_items_dataset.csv',
  format => 'csv', header => true
);

CREATE OR REPLACE TABLE olistcatalog.source.customers AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_customers_dataset.csv',
  format => 'csv', header => true
);

CREATE OR REPLACE TABLE olistcatalog.source.payments AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_order_payments_dataset.csv',
  format => 'csv', header => true
);

CREATE OR REPLACE TABLE olistcatalog.source.products AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_products_dataset.csv',
  format => 'csv', header => true
);

CREATE OR REPLACE TABLE olistcatalog.source.sellers AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_sellers_dataset.csv',
  format => 'csv', header => true
);

CREATE OR REPLACE TABLE olistcatalog.source.category_translation AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/product_category_name_translation.csv',
  format => 'csv', header => true
);

-- Reviews enthalten Freitext mit Zeilenumbrüchen. Falls die Zeilenzahl nicht
-- passt, die Option multiLine => true in der Doku zu read_files prüfen.
CREATE OR REPLACE TABLE olistcatalog.source.reviews AS
SELECT * FROM read_files(
  '/Volumes/olistcatalog/source/myfiles/olist_order_reviews_dataset.csv',
  format => 'csv', header => true
);