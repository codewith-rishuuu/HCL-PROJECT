"""Runs the SAME analysis/reconciliation SQL against the cleaned star schema in SQLite (a stand-in for Oracle,
because the queries use only ANSI SQL) and cross-checks key answers against pandas."""
import sqlite3, re, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parent.parent; C = R/'data/clean'
con = sqlite3.connect(':memory:')
for t in ['dim_date','dim_product','dim_geography','dim_customer','fact_sales']:
    pd.read_csv(C/f'{t}.csv').to_sql(t, con, index=False)
def run(path, replace_view=False):
    txt = (R/'sql'/path).read_text()
    if replace_view: txt = txt.replace('CREATE OR REPLACE VIEW','CREATE VIEW')
    out=[]
    for stmt in [re.sub(r'(?m)^--.*$','',s).strip() for s in txt.split(';')]:
        if not stmt: continue
        if stmt.upper().startswith('CREATE'): con.execute(stmt); continue
        out.append(pd.read_sql(stmt, con))
    return out
res = run('03_analysis_queries.sql'); run('04_views.sql', True)
for r in res: r.columns=[c.lower() for c in r.columns]
rec = run('05_reconciliation_checks.sql')[0]
print(rec.to_string(index=False)); print()
# independent pandas cross-check
cl = pd.read_csv(C/'retail_sales_clean.csv')
top_pd = cl.groupby('Product_Name')['Sales'].sum().nlargest(10)
top_sql = res[1].set_index('product_name')['total_sales']
assert list(top_pd.index)==list(top_sql.index) and (top_pd.round(2).values==top_sql.round(2).values).all(), 'top10 mismatch'
assert abs(res[0].total_sales[0]-cl.Sales.sum())<0.01
assert (rec.actual==rec.expected).all(), 'reconciliation failed'
reg_pd = cl.groupby('Region').Sales.sum().sort_values(ascending=False)
assert list(res[3].region)==list(reg_pd.index)
print('Q1 KPIs:\n',res[0].to_string(index=False)); print('\nTop10:\n',res[1].to_string(index=False)); print('\nRegions:\n',res[3].to_string(index=False))
print('\nview vw_top_products rows:', len(pd.read_sql('select * from vw_top_products',con)))
print('\nALL CHECKS PASSED')
