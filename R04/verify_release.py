import csv,hashlib,pathlib
import pandas as pd
p=pathlib.Path('.')
for r in csv.DictReader(open('bsrn_manifest.csv')):
    f=p/'bsrn'/(r['site']+'_'+r['month']+'.tab')
    if f.exists():assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'],f
x=pd.read_csv('r04_results.csv');old=pd.read_csv('panel.csv')
assert len(x)==2894 and x.groupby('network').size().to_dict()=={'BSRN':2113,'NOAA':781}
assert (x.d==x.adaptive).all()
for w in (10,25,50,100):assert ((x[f'l{w}']<=x.d)&(x.d<=x[f'u{w}'])).all()
z=x.query('network=="NOAA"').merge(old,on=['site','day','floor','pct']);assert len(z)==781
for c in ['n','k','d','adaptive']:assert (z[c+'_x']==z[c+'_y']).all()
assert (z.fixed==z.lo).all()
y=x.query('floor==50 and pct==10')
assert tuple(y[['n','k','d','l10','u10']].sum())==(200158,19867,13910,13889,14285)
assert len(y)==332 and y.site.nunique()==10
print('PASS: 781 legacy checks, 2,894 adaptive counts, 11,576 rounded bracket containments and primary totals. Downloaded BSRN hashes checked if present.')
