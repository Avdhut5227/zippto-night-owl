import duckdb, numpy as np, pandas as pd
from scipy import stats

con = duckdb.connect('data/zippto.duckdb')
con.execute(open('sql/02_questions.sql').read().split('-- Q2')[0])   # creates the econ view

# One row per assigned user, including users with no orders
u = con.execute("""
WITH night AS (SELECT customer_id, COUNT(*) orders, SUM(gmv) gmv, SUM(margin_before_store) margin
               FROM econ WHERE is_night AND since_launch GROUP BY 1),
pre AS (SELECT customer_id, COUNT(*) pre_orders, SUM(gmv) pre_gmv FROM econ WHERE NOT since_launch GROUP BY 1),
allp AS (SELECT customer_id, SUM(margin_before_store) all_margin FROM econ WHERE since_launch GROUP BY 1)
SELECT a.customer_id, a.experiment_group grp, c.city, c.signup_date,
  COALESCE(n.orders,0) orders, COALESCE(n.gmv,0) gmv, COALESCE(n.margin,0) margin,
  (COALESCE(n.orders,0)>0)::INT converted, COALESCE(p.pre_orders,0) pre_orders,
  COALESCE(p.pre_gmv,0) pre_gmv, COALESCE(x.all_margin,0) all_margin
FROM read_csv('data/experiment_assignment.csv') a
JOIN read_csv('data/customers.csv') c USING (customer_id)
LEFT JOIN night n USING (customer_id) LEFT JOIN pre p USING (customer_id) LEFT JOIN allp x USING (customer_id)
""").df()
T, C = u[u.grp=='free_delivery'], u[u.grp=='control']

print('--- 1. Randomisation checks (p above 0.05 = no sign of imbalance)')
print('users', len(T), len(C), 'sample ratio p =', round(stats.chisquare([len(T), len(C)]).pvalue, 3))
print('city p =', round(stats.chi2_contingency(pd.crosstab(u.city, u.grp))[1], 3))
u['signup_days'] = (pd.Timestamp('2026-09-28') - pd.to_datetime(u.signup_date)).dt.days
for m in ['signup_days', 'pre_orders', 'pre_gmv']:
    a, b = u[u.grp=='free_delivery'][m], u[u.grp=='control'][m]
    print(f'{m}: free {a.mean():.3f} control {b.mean():.3f} p = {stats.ttest_ind(a, b, equal_var=False).pvalue:.3f}')

def show(name, diff, se, base):
    print(f'{name}: control {base:.4f}, difference {diff:+.4f} ({diff/base:+.1%}), '
          f'95% CI [{diff-1.96*se:+.4f}, {diff+1.96*se:+.4f}], p = {2*stats.norm.sf(abs(diff/se)):.2g}')

print('\n--- 2. Effects per assigned user, night, since launch')
for name, m in [('conversion', 'converted'), ('orders per user', 'orders'),
                ('night margin per user, before store cost', 'margin'), ('all-day margin per user', 'all_margin')]:
    show(name, T[m].mean()-C[m].mean(), np.sqrt(T[m].var()/len(T) + C[m].var()/len(C)), C[m].mean())

# Per-order metrics: delta method, because one user can place many orders
def ratio(d, col):
    r = d[col].sum()/d.orders.sum()
    return r, np.var(d[col]-r*d.orders, ddof=1)/len(d)/d.orders.mean()**2
for name, col in [('AOV', 'gmv'), ('margin per night order, before store cost', 'margin')]:
    (rt, vt), (rc, vc) = ratio(T, col), ratio(C, col)
    show(name, rt-rc, np.sqrt(vt+vc), rc)

print('\n--- 3. Novelty check: lift in night orders per user by week since launch')
w = con.execute("""SELECT date_diff('day', DATE '2026-09-28', d.created_ist::DATE)//7 + 1 wk, d.customer_id, COUNT(*) n
                   FROM delivered d WHERE is_night AND since_launch GROUP BY 1,2""").df()
w = w.merge(u[['customer_id','grp']], on='customer_id')
for wk, g in w.groupby('wk'):
    a = np.zeros(len(T)); b = np.zeros(len(C))
    x, y = g[g.grp=='free_delivery'].n.values, g[g.grp=='control'].n.values
    a[:len(x)] = x; b[:len(y)] = y
    d, se = a.mean()-b.mean(), np.sqrt(a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b))
    print(f'week {wk}: control {b.mean():.4f} free {a.mean():.4f} lift {d/b.mean():+.1%} '
          f'(CI {(d-1.96*se)/b.mean():+.1%} to {(d+1.96*se)/b.mean():+.1%})')
