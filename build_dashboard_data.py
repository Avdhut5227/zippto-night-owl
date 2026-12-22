import duckdb
con = duckdb.connect('data/zippto.duckdb')
con.execute(open('sql/02_questions.sql').read().split('-- Q2')[0])   # econ and store_cost views
con.execute("""
COPY (
WITH base AS (
  SELECT e.*, date_diff('day', DATE '2026-08-03', created_ist::DATE)//7 + 1 AS week FROM econ e),
night AS (   -- night store cost per night order, by city and week
  SELECT b.city, b.week, ANY_VALUE(s.cost)/8 / COUNT(*) AS store_cost
  FROM base b JOIN store_cost s ON b.city=s.city WHERE is_night AND since_launch GROUP BY b.city, b.week)
SELECT b.customer_id, b.city, b.store_id, b.week, b.hr,
  a.experiment_group AS grp, b.gmv::DOUBLE AS gmv,
  b.margin_before_store - COALESCE(n.store_cost, 0) AS margin,
  (b.delivered_minutes <= b.promised_minutes)::INT AS on_time
FROM base b
LEFT JOIN night n ON b.city=n.city AND b.week=n.week AND b.is_night
LEFT JOIN read_csv('data/experiment_assignment.csv') a ON a.customer_id=b.customer_id
) TO 'dashboard/orders.parquet' (FORMAT parquet, COMPRESSION zstd)
""")
print('saved dashboard/orders.parquet')
