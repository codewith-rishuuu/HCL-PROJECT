"""Cleaning pipeline: raw retail CSV -> clean CSV + rejects + data-quality report + star-schema CSVs.
Run:  python clean_data.py   (from the python/ folder)"""
import json, pandas as pd, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RAW, CLEAN = ROOT/'data/raw/retail_sales_raw.csv', ROOT/'data/clean'
log = {}; rejects = []

df = pd.read_csv(RAW, dtype=str)
log['raw_rows'] = len(df)

# 1. exact duplicate rows
d = df.duplicated(keep='first'); log['exact_duplicates_removed'] = int(d.sum()); df = df[~d].copy()
# duplicate Order_ID that survived (different content) -> keep first
d = df.duplicated('Order_ID', keep='first'); log['duplicate_order_ids_removed'] = int(d.sum()); df = df[~d].copy()

# 2. text standardisation
_before = df['Region'].copy()
for c in ['Region','City','Category','Product_Name','Segment','Payment_Mode']:
    df[c] = df[c].str.strip()
df['Region'] = df['Region'].str.title()
log['region_case_whitespace_fixed'] = int((_before.notna() & (_before != df['Region'])).sum())
# missing region -> derive from City (every city belongs to exactly one region)
city_region = df.dropna(subset=['Region']).groupby('City')['Region'].agg(lambda s: s.mode()[0])
miss = df['Region'].isna(); log['region_missing_filled_from_city'] = int(miss.sum())
df.loc[miss,'Region'] = df.loc[miss,'City'].map(city_region)
# missing customer id -> explicit unknown key (sale is still valid revenue)
miss = df['Customer_ID'].isna(); log['customer_id_missing_set_to_UNKNOWN'] = int(miss.sum())
df.loc[miss,'Customer_ID'] = 'C_UNKNOWN'

# 3. numeric types
for c in ['Unit_Price','Quantity','Discount','Sales']:
    df[c] = pd.to_numeric(df[c], errors='coerce')

# 4. dates: ISO first, then DD/MM/YYYY; impossible dates rejected
iso = pd.to_datetime(df['Order_Date'], format='%Y-%m-%d', errors='coerce')
dmy = pd.to_datetime(df['Order_Date'], format='%d/%m/%Y', errors='coerce')
log['date_format_dmy_converted'] = int((iso.isna() & dmy.notna()).sum())
df['Order_Date'] = iso.fillna(dmy)
bad = df['Order_Date'].isna(); log['invalid_dates_rejected'] = int(bad.sum())
rejects.append(df[bad].assign(Reject_Reason='Unparseable/impossible Order_Date')); df = df[~bad].copy()

# 5. zero / missing quantity -> reject (cannot be a sale)
bad = df['Quantity'].isna() | (df['Quantity'] <= 0); log['zero_quantity_rejected'] = int(bad.sum())
rejects.append(df[bad].assign(Reject_Reason='Quantity <= 0')); df = df[~bad].copy()

# 6. Sales repair: expected = price*qty*(1-discount). Missing, negative or >1% off => recompute
df['Expected_Sales'] = (df['Unit_Price']*df['Quantity']*(1-df['Discount'])).round(2)
log['sales_missing_recomputed']  = int(df['Sales'].isna().sum())
log['sales_negative_corrected']  = int((df['Sales'] < 0).sum())
off = df['Sales'].notna() & (df['Sales'] >= 0) & ((df['Sales']-df['Expected_Sales']).abs() > 0.01*df['Expected_Sales'])
log['sales_outlier_corrected'] = int(off.sum())
fix = df['Sales'].isna() | (df['Sales'] < 0) | off
df['Sales_Was_Corrected'] = fix.map({True:'Y',False:'N'})
df.loc[fix,'Sales'] = df.loc[fix,'Expected_Sales']
df = df.drop(columns='Expected_Sales')

# 7. final integrity checks
assert df['Sales'].ge(0).all() and df['Region'].notna().all() and df['Order_ID'].is_unique
log['clean_rows'] = len(df); log['rejected_rows'] = log['raw_rows'] - log['exact_duplicates_removed'] - log['duplicate_order_ids_removed'] - len(df)
log['clean_total_sales'] = round(float(df['Sales'].sum()), 2)
log['date_min'], log['date_max'] = str(df['Order_Date'].min().date()), str(df['Order_Date'].max().date())

CLEAN.mkdir(parents=True, exist_ok=True)
out = df.copy(); out['Order_Date'] = out['Order_Date'].dt.strftime('%Y-%m-%d')
out.to_csv(CLEAN/'retail_sales_clean.csv', index=False)
pd.concat(rejects).to_csv(CLEAN/'retail_sales_rejected.csv', index=False)

# ---------- star schema ----------
dd = pd.DataFrame({'Full_Date': pd.date_range(df['Order_Date'].min(), df['Order_Date'].max())})
dd['Date_Key'] = dd['Full_Date'].dt.strftime('%Y%m%d').astype(int)
dd['Year']=dd['Full_Date'].dt.year; dd['Quarter']='Q'+dd['Full_Date'].dt.quarter.astype(str)
dd['Month_Num']=dd['Full_Date'].dt.month; dd['Month_Name']=dd['Full_Date'].dt.strftime('%b'); dd['Day_Name']=dd['Full_Date'].dt.strftime('%a')
dd['Full_Date']=dd['Full_Date'].dt.strftime('%Y-%m-%d')
dd = dd[['Date_Key','Full_Date','Year','Quarter','Month_Num','Month_Name','Day_Name']]
prod = df[['Category','Product_Name']].drop_duplicates().sort_values(['Category','Product_Name']).reset_index(drop=True); prod.insert(0,'Product_Key',prod.index+1)
geo = df[['Region','City']].drop_duplicates().sort_values(['Region','City']).reset_index(drop=True); geo.insert(0,'Geo_Key',geo.index+1)
cu = df.groupby('Customer_ID')['Segment'].agg(lambda s: s.mode()[0]).reset_index(); cu.insert(0,'Customer_Key',cu.index+1)
f = (df.merge(prod,on=['Category','Product_Name']).merge(geo,on=['Region','City']).merge(cu[['Customer_Key','Customer_ID']],on='Customer_ID'))
f['Date_Key'] = f['Order_Date'].dt.strftime('%Y%m%d').astype(int)
fact = f[['Order_ID','Date_Key','Customer_Key','Product_Key','Geo_Key','Payment_Mode','Unit_Price','Quantity','Discount','Sales']].sort_values('Order_ID')
assert len(fact)==len(df) and abs(fact['Sales'].sum()-df['Sales'].sum())<0.01
for n,t in [('dim_date',dd),('dim_product',prod),('dim_geography',geo),('dim_customer',cu),('fact_sales',fact)]:
    t.to_csv(CLEAN/f'{n}.csv', index=False)
log['dim_rows'] = {'dim_date':len(dd),'dim_product':len(prod),'dim_geography':len(geo),'dim_customer':len(cu),'fact_sales':len(fact)}
json.dump(log, open(CLEAN/'data_quality_log.json','w'), indent=2)
print(json.dumps(log, indent=2))
