-- 1. Standardise: city spellings, UTC -> IST (+5:30), refund ids
CREATE OR REPLACE TABLE std AS
SELECT order_id AS raw_order_id,
  regexp_replace(order_id, '-R$', '') AS order_id,
  customer_id, store_id, rider_id,
  CASE lower(trim(city))
    WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
    WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
    WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
    WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad' END AS city,
  CASE WHEN created_at LIKE '%Z'
    THEN strptime(created_at, '%Y-%m-%dT%H:%M:%SZ') + INTERVAL '330 minutes'
    ELSE strptime(created_at, '%Y-%m-%d %H:%M:%S') END AS created_ist,
  status, gmv::DECIMAL(12,2) AS gmv, discount::DECIMAL(12,2) AS discount,
  delivery_fee::DECIMAL(12,2) AS delivery_fee, promo_code,
  promised_minutes::INT AS promised_minutes, delivered_minutes::DOUBLE AS delivered_minutes,
  is_test::BOOLEAN AS is_test
FROM read_csv('data/orders.csv', header=true, all_varchar=true);

-- 2. Remove duplicates: one row per order_id + status
CREATE OR REPLACE TABLE dedup AS
SELECT * FROM std
QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY created_ist) = 1;

-- 3. Remove test orders
CREATE OR REPLACE TABLE clean AS SELECT * FROM dedup WHERE NOT is_test;

-- 4. One row per delivered order, with its refund attached
CREATE OR REPLACE TABLE delivered AS
SELECT o.*, COALESCE(r.refund, 0) AS refund,
  hour(o.created_ist) AS hr, hour(o.created_ist) < 4 AS is_night,
  o.created_ist >= TIMESTAMP '2026-09-28 00:00:00' AS since_launch
FROM clean o
LEFT JOIN (SELECT order_id, -SUM(gmv) AS refund FROM clean WHERE status='REFUNDED' GROUP BY 1) r USING (order_id)
WHERE o.status = 'DELIVERED';
