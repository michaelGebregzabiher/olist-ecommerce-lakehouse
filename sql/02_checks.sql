-- 1) Reviews: Zeilenzahl CSV gegen Tabelle
SELECT
  (SELECT count(*) FROM read_files(
    '/Volumes/olistcatalog/source/myfiles/olist_order_reviews_dataset.csv',
    format => 'csv', header => true, multiLine => true, escape => '"')) AS source_count,
  (SELECT count(*) FROM olistcatalog.source.reviews) AS target_count;

-- 2) Reviews: review_score darf nur 1 bis 5 enthalten
SELECT review_score, count(*) AS cnt
FROM olistcatalog.source.reviews
GROUP BY review_score
ORDER BY review_score;

-- 3) Dev: keine Positionen ohne passende Bestellung
SELECT
  (SELECT count(*) FROM olistcatalog.source.orders)     AS prod_orders,
  (SELECT count(*) FROM dev_olistcatalog.source.orders) AS dev_orders,
  (SELECT count(*) FROM dev_olistcatalog.source.order_items i
     LEFT ANTI JOIN dev_olistcatalog.source.orders o
       ON i.order_id = o.order_id)                      AS orphan_items;

-- 4) Zeilenzahlen aller Quelltabellen, prod gegen dev
SELECT 'orders' AS table_name,
      (SELECT count(*) FROM olistcatalog.source.orders) AS prod_rows,
      (SELECT count(*) FROM dev_olistcatalog.source.orders) AS dev_rows
UNION ALL SELECT 'order_items',
      (SELECT count(*) FROM olistcatalog.source.order_items),
      (SELECT count(*) FROM dev_olistcatalog.source.order_items)
UNION ALL SELECT 'payments',
      (SELECT count(*) FROM olistcatalog.source.payments),
      (SELECT count(*) FROM dev_olistcatalog.source.payments)
UNION ALL SELECT 'reviews',
      (SELECT count(*) FROM olistcatalog.source.reviews),
      (SELECT count(*) FROM dev_olistcatalog.source.reviews)
UNION ALL SELECT 'customers',
      (SELECT count(*) FROM olistcatalog.source.customers),
      (SELECT count(*) FROM dev_olistcatalog.source.customers)
UNION ALL SELECT 'products',
      (SELECT count(*) FROM olistcatalog.source.products),
      (SELECT count(*) FROM dev_olistcatalog.source.products)
UNION ALL SELECT 'sellers',
      (SELECT count(*) FROM olistcatalog.source.sellers),
      (SELECT count(*) FROM dev_olistcatalog.source.sellers)
UNION ALL SELECT 'geolocation',
      (SELECT count(*) FROM olistcatalog.source.geolocation),
      (SELECT count(*) FROM dev_olistcatalog.source.geolocation)
UNION ALL SELECT 'category_translation',
      (SELECT count(*) FROM olistcatalog.source.category_translation),
      (SELECT count(*) FROM dev_olistcatalog.source.category_translation)
ORDER BY table_name;