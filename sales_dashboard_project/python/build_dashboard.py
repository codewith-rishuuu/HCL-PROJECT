"""Aggregate the clean star schema into a compact cube and embed it in dashboard/sales_dashboard.html"""
import pandas as pd, json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
c = pd.read_csv(R/'data/clean/retail_sales_clean.csv', parse_dates=['Order_Date'])
c['Y']=c.Order_Date.dt.year; c['M']=c.Order_Date.dt.month; c['Gross']=c.Unit_Price*c.Quantity
g = c.groupby(['Y','M','Region','Category','Product_Name']).agg(s=('Sales','sum'),o=('Order_ID','count'),u=('Quantity','sum'),g=('Gross','sum')).reset_index()
rows = [[int(r.Y),int(r.M),r.Region,r.Category,r.Product_Name,round(r.s,2),int(r.o),int(r.u),round(r.g,2)] for r in g.itertuples()]
assert abs(sum(r[5] for r in rows)-c.Sales.sum())<0.5
html = (R/'dashboard/template.html').read_text().replace('/*DATA*/[]', json.dumps(rows,separators=(',',':')))
(R/'dashboard/sales_dashboard.html').write_text(html); print(len(rows),'cube rows', len(html)//1024,'KB')
