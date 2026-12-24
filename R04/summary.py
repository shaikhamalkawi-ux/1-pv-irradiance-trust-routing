import pandas as pd
x=pd.read_csv('r04_results.csv')
y=x.query('floor==50 and pct==10')
for group, v in [('all',y),*list(y.groupby('network')),*list(y.groupby('site')),*list(y.groupby(['network','season']))]:
 k=v.k.sum();d=v.d.sum()
 print(group, 'days,n,k,d,fixed,rate',len(v),v.n.sum(),k,d,v.fixed.sum(),round(d/k*100,2),'adaptive=',(v.d==v.adaptive).sum())
 for w in (10,25,50,100):
    l,u=v[f'l{w}'],v[f'u{w}']; cl=(l/v.k>0.5)|(u/v.k<=0.5)
    if group in ['all','BSRN','NOAA']: print(w,int(l.sum()),int(u.sum()),round((u-l).sum()/k*100,3),int((l==u).sum()),int(cl.sum()))
print('scenario counts',x.groupby('network').size().to_dict())
for group,v in x.groupby(['network','floor','pct']):
 print('GRID',group,len(v),v.n.sum(),v.k.sum(),v.d.sum(),round(v.d.sum()/v.k.sum()*100,2))
print('coverage',pd.read_csv('coverage.csv').sum(numeric_only=True))
t=pd.read_csv('timing.csv')
for s,v in t.groupby('offset'):
 print('timestamp',s,len(v),v.n.sum(),v.k.sum(),v.d.sum(),round(v.d.sum()/v.k.sum()*100,2))
