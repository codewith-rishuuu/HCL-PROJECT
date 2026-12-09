import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path
out=Path(__file__).resolve().parent.parent/'docs/er_star_schema.png'
T={'FACT_SALES':(0.5,0.5,['PK order_id','FK date_key','FK customer_key','FK product_key','FK geo_key','payment_mode','unit_price','quantity','discount','sales']),
 'DIM_DATE':(0.12,0.76,['PK date_key','full_date','year','quarter','month_num','month_name','day_name']),
 'DIM_PRODUCT':(0.12,0.28,['PK product_key','category','product_name']),
 'DIM_GEOGRAPHY':(0.88,0.76,['PK geo_key','region','city']),
 'DIM_CUSTOMER':(0.88,0.28,['PK customer_key','customer_id','segment'])}
fig,ax=plt.subplots(figsize=(11,7)); ax.axis('off'); ax.set_xlim(0,1); ax.set_ylim(0,1)
pos={}
for n,(x,y,cols) in T.items():
    h=0.045*(len(cols)+1); w=0.2; fact=n=='FACT_SALES'
    yc=y
    top=yc+h/2; pos[n]=(x,yc)
    ax.add_patch(FancyBboxPatch((x-w/2,yc-h/2),w,h,boxstyle='round,pad=0.005',fc='#0b6e8a' if fact else '#eaf2f5',ec='#0b6e8a',lw=1.5,zorder=2))
    ax.text(x,top-0.025,n,ha='center',va='center',weight='bold',color='white' if fact else '#0b3a4a',fontsize=10,zorder=3)
    for i,c in enumerate(cols):
        ax.text(x-w/2+0.012,top-0.025-0.043*(i+1),c,va='center',fontsize=8.5,family='monospace',color='white' if fact else '#14212b',weight='bold' if c.startswith(('PK','FK')) else 'normal',zorder=3)
f=pos['FACT_SALES']
for n in ['DIM_DATE','DIM_PRODUCT','DIM_GEOGRAPHY','DIM_CUSTOMER']:
    p=pos[n]; ax.annotate('',xy=(p[0],p[1]),xytext=(f[0],f[1]),arrowprops=dict(arrowstyle='-',color='#7a8a96',lw=1.4),zorder=1)
ax.text(0.5,1.0,'Star schema: one fact table, four dimensions (all joins many-to-one on surrogate keys)',ha='center',fontsize=11)
fig.savefig(out,dpi=150,bbox_inches='tight',facecolor='white')
