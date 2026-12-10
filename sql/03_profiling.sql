-- 1) orders: fehlende Lieferdaten nach Status
SELECT order_status,
       count(*) AS orders,
       count_if(order_delivered_customer_date IS NULL) AS no_delivery_date
FROM dev_olistcatalog.source.orders
GROUP BY order_status
ORDER BY orders DESC;

-- 2) products: Kategorien ohne Übersetzung
SELECT DISTINCT p.product_category_name
FROM dev_olistcatalog.source.products p
LEFT ANTI JOIN dev_olistcatalog.source.category_translation t
  ON p.product_category_name = t.product_category_name
WHERE p.product_category_name IS NOT NULL;

-- 3) geolocation: Zeilen pro Postleitzahl
SELECT count(*) AS total_rows,
       count(DISTINCT geolocation_zip_code_prefix) AS distinct_zips
FROM dev_olistcatalog.source.geolocation;

-- 4) reviews: ist review_id eindeutig?
SELECT count(*) AS total_rows, count(DISTINCT review_id) AS distinct_review_ids
FROM dev_olistcatalog.source.reviews;

-- 5) customers: wie viele Personen hinter den customer_id?
SELECT count(*) AS customer_ids, count(DISTINCT customer_unique_id) AS persons
FROM dev_olistcatalog.source.customers;

-- 6) payments: Zahlungen pro Bestellung
SELECT count(*) AS payments, count(DISTINCT order_id) AS orders_with_payment
FROM dev_olistcatalog.source.payments;