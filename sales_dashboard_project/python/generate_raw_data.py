"""Generate a realistic *synthetic* retail sales dataset (Kaggle-style) with deliberately
injected data-quality problems. Seeded, so results are reproducible.
Replace data/raw/retail_sales_raw.csv with a real Kaggle CSV if you wish; clean_data.py
only expects the same column names."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
N = 20000
cats = {
 'Electronics': [('Wireless Earbuds',2499),('Smart Watch',5999),('Bluetooth Speaker',1899),('Power Bank',1299),('Webcam',2199),('Gaming Mouse',1499)],
 'Fashion': [('Running Shoes',3299),('Denim Jacket',2799),('Cotton T-Shirt',699),('Handbag',2199),('Sunglasses',1199),('Formal Shirt',1599)],
 'Home & Kitchen': [('Air Fryer',4499),('Mixer Grinder',3199),('Bedsheet Set',1499),('Cookware Set',2999),('Table Lamp',899),('Water Bottle',499)],
 'Beauty': [('Face Serum',899),('Perfume',1999),('Hair Dryer',1599),('Sunscreen',449),('Lipstick Set',799)],
 'Sports': [('Yoga Mat',799),('Dumbbell Set',2499),('Cricket Bat',1999),('Football',899),('Badminton Racket',1399)],
}
prods = [(c,p,pr) for c,l in cats.items() for p,pr in l]
regions = {'North':['Delhi','Lucknow','Chandigarh','Jaipur'],'South':['Bengaluru','Chennai','Hyderabad','Kochi'],
           'East':['Kolkata','Patna','Bhubaneswar','Guwahati'],'West':['Mumbai','Pune','Ahmedabad','Surat']}
rw = {'North':.32,'South':.28,'East':.15,'West':.25}
segs = ['Consumer','Corporate','Home Office']; pay=['UPI','Credit Card','Debit Card','Net Banking','Cash on Delivery']
ncust = 2500
cust = [f'C{i:05d}' for i in range(1,ncust+1)]
dates = pd.date_range('2023-01-01','2024-12-31')
# seasonality weights: festive Oct-Nov peak, growth over time
w = np.array([1+0.35*(d.month in (10,11))+0.15*(d.month==12)+0.0004*(d-dates[0]).days for d in dates]); w/=w.sum()
rows=[]
for i in range(N):
    c,p,pr = prods[rng.integers(len(prods))]
    reg = rng.choice(list(rw),p=list(rw.values())); city = rng.choice(regions[reg])
    d = rng.choice(dates,p=w); qty = int(rng.choice([1,2,3,4,5],p=[.5,.25,.12,.08,.05]))
    disc = float(rng.choice([0,0.05,0.10,0.15,0.20],p=[.45,.2,.15,.12,.08]))
    price = round(pr*rng.uniform(.95,1.05),2)
    sales = round(price*qty*(1-disc),2)
    rows.append([f'ORD{100000+i}',pd.Timestamp(d),rng.choice(cust),rng.choice(segs,p=[.6,.25,.15]),reg,city,c,p,price,qty,disc,sales,rng.choice(pay)])
df = pd.DataFrame(rows,columns=['Order_ID','Order_Date','Customer_ID','Segment','Region','City','Category','Product_Name','Unit_Price','Quantity','Discount','Sales','Payment_Mode'])
df['Order_Date']=df['Order_Date'].dt.strftime('%Y-%m-%d')
# ---- inject dirt ----
def pick(n): return rng.choice(len(df),n,replace=False)
df.loc[pick(150),'Customer_ID']=np.nan
df.loc[pick(120),'Region']=np.nan
ix=pick(300); df.loc[ix,'Region']=df.loc[ix,'Region'].map(lambda r: str(r).lower() if isinstance(r,str) else r)       # case variants
ix=pick(200); df.loc[ix,'Region']=df.loc[ix,'Region'].map(lambda r: f' {r} ' if isinstance(r,str) else r)                              # whitespace
ix=pick(120); df.loc[ix,'Sales']=-df.loc[ix,'Sales'].abs()                                                                           # negative amounts
ix=pick(60);  df.loc[ix,'Quantity']=0
ix=pick(250); df.loc[ix,'Order_Date']=pd.to_datetime(df.loc[ix,'Order_Date']).dt.strftime('%d/%m/%Y')                               # DD/MM/YYYY
ix=pick(40);  df.loc[ix,'Order_Date']='31/02/2023'                                                                                    # impossible date
ix=pick(80);  df.loc[ix,'Sales']=np.nan
ix=pick(25);  df.loc[ix,'Sales']=df.loc[ix,'Sales'].abs()*50                                                                         # extreme outliers
dups = df.sample(220,random_state=1); df = pd.concat([df,dups]).sample(frac=1,random_state=7).reset_index(drop=True)                  # exact duplicates
df.to_csv('/home/claude/sales_dashboard_project/data/raw/retail_sales_raw.csv',index=False)
print(df.shape)
