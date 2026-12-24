import duckdb
con = duckdb.connect('data/zippto.duckdb')
con.execute(open('sql/02_questions.sql').read().split('-- Q2')[0])
print(con.execute("select order_id, margin_before_store from econ where order_id='O0258640'").df())