-- 1) Reviews: review_score darf nur 1 bis 5 enthalten
SELECT review_score, count(*) AS cnt
FROM  dev_olistcatalog.bronze.reviews
WHERE review_score NOT IN (1, 2, 3, 4, 5)
GROUP BY review_score
;
-- 2) Dev: keine Positionen ohne passende Bestellung
SELECT
  -- (SELECT count(*) FROM olistcatalog.source.orders)     AS prod_orders,
  (SELECT count(*) FROM dev_olistcatalog.bronze.orders) AS dev_orders,
  (SELECT count(*) FROM dev_olistcatalog.bronze.order_items i
     LEFT ANTI JOIN dev_olistcatalog.bronze.orders o
       ON i.order_id = o.order_id)                      AS orphan_items;

-- 3) Zeilenzahlen aller Quelltabellen, prod gegen dev
-- SELECT 'orders' AS table_name,
--       (SELECT count(*) FROM olistcatalog.source.orders) AS prod_rows,
--       (SELECT count(*) FROM dev_olistcatalog.bronze.orders) AS dev_rows
-- UNION ALL SELECT 'order_items',
--       (SELECT count(*) FROM olistcatalog.source.order_items),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.order_items)
-- UNION ALL SELECT 'payments',
--       (SELECT count(*) FROM olistcatalog.source.payments),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.payments)
-- UNION ALL SELECT 'reviews',
--       (SELECT count(*) FROM olistcatalog.source.reviews),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.reviews)
-- UNION ALL SELECT 'customers',
--       (SELECT count(*) FROM olistcatalog.source.customers),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.customers)
-- UNION ALL SELECT 'products',
--       (SELECT count(*) FROM olistcatalog.source.products),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.products)
-- UNION ALL SELECT 'sellers',
--       (SELECT count(*) FROM olistcatalog.source.sellers),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.sellers)
-- UNION ALL SELECT 'geolocation',
--       (SELECT count(*) FROM olistcatalog.source.geolocation),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.geolocation)
-- UNION ALL SELECT 'category_translation',
--       (SELECT count(*) FROM olistcatalog.source.category_translation),
--       (SELECT count(*) FROM dev_olistcatalog.bronze.category_translation)
-- ORDER BY table_name;