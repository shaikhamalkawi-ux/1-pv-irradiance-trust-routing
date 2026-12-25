import csv,pathlib,hashlib,math,json
import pandas as pd, numpy as np
from audit_r05 import read_file
d=pd.read_csv('r05_daily.csv');m=pd.read_csv('r05_manifest.csv');c=pd.read_csv('r05_coverage.csv');s=pd.read_csv('r05_summary.csv')
assert len(m)==29 and len(m[m.site=='cab'])==24
assert m[m.site=='cab'].actual.sum()==1051200
assert not d.duplicated(['site','day','floor','pct']).any()
assert (d.k==d.n*d.pct//100).all()
assert (d.removed==d.k-d.intersection).all()
assert (d.paired_lower==d.removed).all() and (d.paired_upper==d.removed).all()
assert (d.marginal_lower<=d.removed).all() and (d.removed<=d.marginal_upper).all()
assert (d.relative_lost_runs<=d.raw_runs).all()
assert np.allclose(d.random_expected_removed,d.k*(1-d.k/d.n))
for r in m.itertuples():
 assert hashlib.sha256(pathlib.Path('bsrn',f'{r.site}_{r.month}.tab').read_bytes()).hexdigest()==r.sha256
# Independent implementation of ranking + index intersection on one day from each phase/site.
for site,phase in [('cab','calibration'),('cab','temporal_test'),('tam','spatial_test'),('gob','spatial_test')]:
 r=d[(d.site==site)&(d.phase==phase)&(d.floor==50)&(d.pct==10)].iloc[0]
 dt=pd.Timestamp(r.day,tz='UTC')
 _,idx,expected,v,z=read_file(dict(station=site,month=r.day[:7],doi=r.doi.split('.')[-1]))
 df=pd.DataFrame(dict(G=v[:,0],I=v[:,1],H=v[:,2],z=z),index=idx)
 df=df.loc[df.index.normalize()==dt].dropna()
 df=df[(df.G>=50)&(df.I>=0)&(df.H>=0)&(df.z>=0)&(df.z<90)].copy()
 df['raw']=(df.G-df.H-df.I*np.cos(np.deg2rad(df.z))).abs()
 df['relative']=df.raw/df.G
 a=df.sort_values(['raw'],ascending=False,kind='mergesort').head(int(r.k)).index
 b=df.sort_values(['relative'],ascending=False,kind='mergesort').head(int(r.k)).index
 assert len(df)==r.n and len(a.intersection(b))==r.intersection
 assert len(a.difference(b))==r.removed
print(json.dumps(dict(status='PASS',daily_scenarios=len(d),source_hashes=len(m),independent_day_rechecks=4,coverage_days=len(c),summary_rows=len(s)),indent=2))
