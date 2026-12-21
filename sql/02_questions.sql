-- Margin per delivered order (formula from cost_sheet.json)
CREATE OR REPLACE VIEW econ AS
SELECT d.*, 0.22*(gmv-discount)+delivery_fee AS net_revenue, c.rider_cost_per_order AS rider_cost, 7.0 AS packaging,
  0.22*(gmv-discount)+delivery_fee - c.rider_cost_per_order - 7.0 AS margin_before_store
FROM delivered d JOIN read_csv('data/cost_rider_by_hour.csv') c ON d.hr=c.hour;

-- Night store cost: every night-enabled store, every night since launch (even with no orders)
CREATE OR REPLACE VIEW store_cost AS
SELECT city, COUNT(*)*2300.0*(SELECT COUNT(DISTINCT created_ist::DATE) FROM delivered WHERE since_launch) AS cost
FROM read_csv('data/stores.csv') WHERE night_enabled GROUP BY city;

-- Q2
SELECT city, ROUND(SUM(gmv-refund),2) AS net_gmv FROM delivered WHERE since_launch GROUP BY city ORDER BY net_gmv DESC;
-- Q3
SELECT ROUND(100.0*AVG(is_night::INT),2) AS night_share_pct FROM delivered WHERE since_launch;
-- Q4, Q5, Q9
SELECT is_night, COUNT(*) AS orders, ROUND(AVG(gmv),2) AS aov,
  ROUND(100.0*AVG((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct,
  ROUND(100.0*SUM(refund)/SUM(gmv),2) AS refund_rate_pct
FROM delivered WHERE since_launch GROUP BY is_night ORDER BY is_night;
-- Q6
SELECT is_night, ROUND((SUM(margin_before_store) - CASE WHEN is_night THEN (SELECT SUM(cost) FROM store_cost) ELSE 0 END)/COUNT(*),2) AS cm_per_order,
  ROUND(AVG(margin_before_store),2) AS cm_before_store_cost,
  ROUND((SUM(margin_before_store - refund*0.22) - CASE WHEN is_night THEN (SELECT SUM(cost) FROM store_cost) ELSE 0 END)/COUNT(*),2) AS cm_if_refunds_deducted
FROM econ WHERE since_launch GROUP BY is_night ORDER BY is_night;
-- Q7
SELECT e.city, COUNT(*) AS night_orders, ROUND((SUM(margin_before_store)-ANY_VALUE(s.cost))/COUNT(*),2) AS cm_per_night_order
FROM econ e JOIN store_cost s ON e.city=s.city WHERE since_launch AND is_night GROUP BY e.city ORDER BY cm_per_night_order;
-- Q8
SELECT ROUND(100.0*AVG((n>=2)::INT),2) AS night_repeat_pct FROM (SELECT customer_id, COUNT(*) n FROM delivered WHERE since_launch AND is_night GROUP BY 1);
-- Q12
WITH n AS (SELECT customer_id, COUNT(*) orders FROM delivered WHERE since_launch AND is_night GROUP BY 1),
g AS (SELECT experiment_group, COUNT(*) users, SUM(COALESCE(orders,0)) night_orders, SUM(COALESCE(orders,0))*1.0/COUNT(*) per_user
  FROM read_csv('data/experiment_assignment.csv') a LEFT JOIN n USING (customer_id) GROUP BY 1)
SELECT *, ROUND(100*(per_user/(SELECT per_user FROM g WHERE experiment_group='control')-1),2) AS lift_pct FROM g ORDER BY 1;
