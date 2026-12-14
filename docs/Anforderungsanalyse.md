
# Business Requirements

Figures are from dev (50 % sample, 49,629 orders) unless stated

## Common rules
- Counted orders (revenue): all statuses except `canceled` and `unavailable`
  (dev: 48,985 of 49,629 orders).
- Revenue = sum of `price` (without freight). Freight is reported separately.
- Time reference for sales: `order_purchase_timestamp`.
- Region: customer state for deliveries and sales, seller state for shipping.

## 1. Sales analysis
- Dimensions: product category (English), region, seller, payment type, time.
- Facts at two grains, never joined directly onto orders:
  `gold.fact_order_items` (one row per item) and `gold.fact_payments`
  (one row per payment). Reason: 112,650 items and 103,886 payments for 99,441
  orders in prod.
- Orders without items (dev: 388; 308 unavailable, 76 canceled, 2 invoiced,
  1 shipped, 1 created) have no revenue; they stay in order counts by status.
- Check: revenue in gold equals the sum of `price` in silver.

## 2. Delivery promise
- Scope: status `delivered` with a delivery date (dev: 48,101 of 48,103
  delivered orders; 2 delivered orders without date are data errors, see DQ-11).
- `delay_days` = delivery date minus estimated delivery date; `is_late` = delay > 0.
- `carrier_days` is set to NULL and flagged when the delivery date is before the
  carrier date (dev: 14 orders, see DQ-16). Delivery time from purchase is not
  affected.
- Seller level: only orders with exactly one seller (dev: 660 of 49,241 orders
  with items have several sellers and are excluded there; state level includes all).
- Plausibility: delivery before purchase is a data error (dev: 0).

## 3. Satisfaction and repeat purchases
- One review per order: newest by `review_creation_date`, ties by
  `review_answer_timestamp` (dev: 297 of 49,218 reviewed orders have several reviews).
- Review score is compared with delay classes: on time, 1 to 3, 4 to 7, over 7 days.
- Customer = `customer_unique_id` (a new `customer_id` is created per order).
- RFM reference date = latest purchase date in the data, not today.
- Distribution (dev): 47,920 persons with 1 order, 774 with 2, 37 with 3,
  8 with 4, 2 with 5, 1 with 8 (repeat buyers: 822 of 48,742, 1.7 %).
- Segments instead of quintiles: one-time buyers vs repeat buyers, refined by
  recency and monetary classes. Quintiles cannot separate customers when 98 % have
  frequency 1.
- Evaluate repeat behaviour in prod: the dev sample removes second orders
  (dev share scales with the sample size, roughly 3.4 % extrapolated for prod, to confirm).