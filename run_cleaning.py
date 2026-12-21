import duckdb
con = duckdb.connect('data/zippto.duckdb')
con.execute(open('sql/01_clean.sql').read())
q = lambda s: con.execute(s).fetchone()[0]
print('raw rows            ', q('select count(*) from std'))
print('Q11 UTC rows        ', q("select count(*) from read_csv('data/orders.csv',all_varchar=true) where created_at like '%Z'"))
print('Q10 duplicates      ', q('select (select count(*) from std)-(select count(*) from dedup)'))
print('test rows removed   ', q('select count(*) from dedup where is_test'))
print('clean rows          ', q('select count(*) from clean'))
print('Q1 delivered orders ', q('select count(*) from delivered'))
