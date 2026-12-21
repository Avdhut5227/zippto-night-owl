import duckdb
con = duckdb.connect('data/zippto.duckdb')
for stmt in con.extract_statements(open('sql/02_questions.sql').read()):
    res = con.execute(stmt)
    if stmt.query.strip().split('\n')[-1] and 'CREATE' not in stmt.query:
        print(res.df().to_string(index=False), '\n')
