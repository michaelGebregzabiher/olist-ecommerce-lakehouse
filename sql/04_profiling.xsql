-- 1) Bestellungen ohne Lieferdatum nach Status
SELECT order_status,
       count(*) AS orders,
       count_if(order_delivered_customer_date IS NULL) AS no_delivery_date
FROM {catalog}.source.orders
GROUP BY order_status
ORDER BY orders DESC;

-- 2) Bestellungen mit mehr als einem Seller
with multiple_sellers AS (
  SELECT order_id, count(DISTINCT seller_id) AS sellers
  FROM dev_olistcatalog.source.order_items
  GROUP BY order_id
)
SELECT count(*) AS orders_total,
       count_if(sellers > 1) AS orders_with_multiple_sellers
FROM multiple_sellers

-- 3) Bestellungen mit mehr als einer Bewertung
SELECT count(*) AS orders_with_reviews,
       count_if(reviews > 1) AS orders_with_multiple_reviews
FROM (
  SELECT order_id, count(*) AS reviews
  FROM {catalog}.source.reviews
  GROUP BY order_id
);
-- 4) Wie viele Kunden kaufen mehr als einmal?
SELECT count(*) AS persons,
       count_if(orders > 1) AS repeat_customers
FROM (
  SELECT c.customer_unique_id, count(DISTINCT o.order_id) AS orders
  FROM {catalog}.source.orders o
  JOIN {catalog}.source.customers c ON o.customer_id = c.customer_id
  GROUP BY c.customer_unique_id
);
-- 5) Bestellungen ohne Positionen nach Status
SELECT o.order_status, count(*) AS orders_without_items
FROM {catalog}.source.orders o
LEFT ANTI JOIN {catalog}.source.order_items i ON o.order_id = i.order_id
GROUP BY o.order_status
ORDER BY orders_without_items DESC;

-- 6) Unplausible Datumsangaben in orders
SELECT
  count_if(try_cast(order_delivered_customer_date AS timestamp)
           < try_cast(order_purchase_timestamp AS timestamp)) AS delivered_before_purchase,
  count_if(try_cast(order_delivered_customer_date AS timestamp)
           < try_cast(order_delivered_carrier_date AS timestamp)) AS delivered_before_carrier,
  count_if(try_cast(order_estimated_delivery_date AS timestamp)
           < try_cast(order_purchase_timestamp AS timestamp)) AS estimate_before_purchase
FROM {catalog}.source.orders;

-- 7) Verteilung: Bestellungen pro Person
SELECT orders, count(*) AS persons
FROM (
  SELECT c.customer_unique_id, count(DISTINCT o.order_id) AS orders
  FROM {catalog}.source.orders o
  JOIN {catalog}.source.customers c ON o.customer_id = c.customer_id
  GROUP BY c.customer_unique_id
)
GROUP BY orders
ORDER BY orders;



