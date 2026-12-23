import duckdb
con = duckdb.connect('data/zippto.duckdb')
con.execute(open('sql/02_questions.sql').read().split('-- Q2')[0])
# Scenario: every user behaves like the control group (fee charged), store costs unchanged
print(con.execute("""
WITH users AS (SELECT COUNT(*) total, COUNT(*) FILTER (experiment_group='control') ctrl FROM read_csv('data/experiment_assignment.csv')),
c AS (SELECT e.city, COUNT(*) n, SUM(margin_before_store) cm FROM econ e
      JOIN read_csv('data/experiment_assignment.csv') a USING (customer_id)
      WHERE is_night AND since_launch AND experiment_group='control' GROUP BY 1)
SELECT c.city, ROUND(c.n*u.total*1.0/u.ctrl) AS orders_if_no_free_delivery,
  ROUND(c.cm*u.total/u.ctrl - s.cost) AS profit_if_no_free_delivery,
  ROUND((c.cm*u.total/u.ctrl - s.cost)/(c.n*u.total*1.0/u.ctrl),2) AS cm_per_order
FROM c JOIN store_cost s ON c.city=s.city CROSS JOIN users u ORDER BY 3
""").df().to_string(index=False))
print(con.execute("""SELECT ROUND(SUM(margin_before_store)-(SELECT SUM(cost) FROM store_cost)) AS profit_actual
  FROM econ WHERE is_night AND since_launch""").fetchone())
