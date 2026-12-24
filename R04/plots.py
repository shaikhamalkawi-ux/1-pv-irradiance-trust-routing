import pandas as pd, numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
x=pd.read_csv('r04_results.csv')
y=x.query('floor==50 and pct==10')
sites=['bon','dra','fpk','gwn','psu','slv','sxf','tbl','cab','iza']; names=['Bondville','Desert Rock','Fort Peck','Goodwin Creek','Penn State','Alamosa','Sioux Falls','Table Mountain','Cabauw','Izaña']
seasons=['DJF','MAM','JJA','SON']
m=np.full((10,4),np.nan)
for i,s in enumerate(sites):
 for j,c in enumerate(seasons):
    v=y[(y.site==s)&(y.season==c)]
    if len(v):m[i,j]=100*v.d.sum()/v.k.sum()
fig,ax=plt.subplots(figsize=(6.6,4.5))
im=ax.imshow(m,vmin=0,vmax=100,cmap='viridis',aspect='auto')
ax.set_xticks(range(4),seasons);ax.set_yticks(range(10),names)
ax.axhline(7.5,color='white',lw=2)
for i in range(10):
 for j in range(4):
    a=m[i,j];ax.text(j,i,'—' if np.isnan(a) else f'{a:.1f}',ha='center',va='center',color='gray' if np.isnan(a) else ('white' if a<55 else 'black'),fontsize=9)
fig.colorbar(im,ax=ax,label='Replaced slots (%)')
ax.set_title('Observed turnover by site and season')
fig.tight_layout();fig.savefig('season_heatmap.pdf')
