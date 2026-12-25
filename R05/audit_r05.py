"""R05 paired queue audit; export derived daily counts only."""
import csv, hashlib, math, pathlib, re, json
from datetime import datetime
import numpy as np, pandas as pd
from pvlib.solarposition import spa_python
BASE=pathlib.Path(__file__).resolve().parent
S=('DJF','MAM','JJA','SON')
def rngfor(*args):
 return np.random.default_rng(int.from_bytes(hashlib.sha256('|'.join(map(str,(20261225,*args))).encode()).digest()[:8],'big'))
def bounds(n,a,b,i=None):
 if not all(isinstance(x,(int,np.integer)) for x in (n,a,b)) or not (0<=a<=n and 0<=b<=n): raise ValueError("invalid margins")
 lo,hi=max(0,a-b),min(a,n-b)
 if i is None:return lo,hi
 if not max(0,a+b-n)<=i<=min(a,b):raise ValueError("infeasible intersection")
 return a-i,a-i
def nohit(n,k,m):
 if k>n-m:return 0.
 return math.exp(sum(math.log1p(-k/(n-j)) for j in range(m)))
def season(t):return S[(t.month%12)//3]
def read_file(r):
 site,month,doi=r['station'],r['month'],r['doi']
 f=BASE/'bsrn'/f'{site}_{month}.tab'
 raw=f.read_bytes(); meta,table=raw.decode('utf8').split('*/\n',1)
 lat=float(re.search(r'Coverage:\s*LATITUDE:\s*([-\d.]+)',meta).group(1)); lon=float(re.search(r'Coverage:[^\n]*LONGITUDE:\s*([-\d.]+)',meta).group(1)); elev=float(re.search(r'ELEVATION:\s*([-\d.]+)',meta).group(1))
 citation=re.search(r'Citation:\s*([^\n]+)',meta).group(1).strip()
 if site=='cab' and month<'2022-12':lat,lon=51.9711,4.9267
 df=pd.read_csv(f,sep='\t',skiprows=meta.count('\n')+1,usecols=['Date/Time','SWD [W/m**2]','DIR [W/m**2]','DIF [W/m**2]'])
 idx=pd.DatetimeIndex(pd.to_datetime(df.iloc[:,0],utc=True))
 expected=pd.date_range(month+'-01',pd.Timestamp(month+'-01')+pd.offsets.MonthBegin(),freq='min',inclusive='left',tz='UTC')
 assert idx.is_monotonic_increasing and idx.is_unique and idx.isin(expected).all()
 v=df.iloc[:,1:].apply(pd.to_numeric,errors='coerce').to_numpy(float);v[v<=-999]=np.nan
 z=spa_python(idx,lat,lon,altitude=elev).zenith.to_numpy()
 return dict(site=site,month=month,doi='10.1594/PANGAEA.'+doi,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),citation=citation,license='BSRN-1.0; https://bsrn.awi.de/data/conditions-of-data-release/',latitude=lat,longitude=lon,elevation=elev,expected=len(expected),actual=len(idx),finite=int(np.isfinite(v).all(axis=1).sum())),idx,expected,v,z
def day_metrics(site, day, idx, v,z,floor,pct):
 good=np.isfinite(v).all(axis=1)&np.isfinite(z)&(v[:,0]>=floor)&(v[:,1]>=0)&(v[:,2]>=0)&(z>=0)&(z<90)
 g,i,h=v[good].T; zz=z[good]; t=(idx[good].asi8//60_000_000_000)
 n=len(g);k=n*pct//100
 if k==0:return None
 r=np.abs(g-h-i*np.cos(np.deg2rad(zz)))
 A=np.argsort(-r,kind='stable')[:k];B=np.argsort(-(r/g),kind='stable')[:k]
 R=rngfor(site,str(day.date()),floor,pct).choice(n,k,replace=False)
 maskb=np.zeros(n,bool);maskb[B]=True;maskr=np.zeros(n,bool);maskr[R]=True
 inter=int(maskb[A].sum());rand_inter=int(maskr[A].sum());lost=k-inter
 lo,hi=bounds(n,k,k)
 assert lo<=lost<=hi
 aa=np.sort(A); cuts=np.flatnonzero(np.diff(t[aa])>5)+1; episodes=np.split(aa,cuts)
 runlost=sum(not maskb[e].any() for e in episodes);randrunlost=sum(not maskr[e].any() for e in episodes)
 expected_runlost=sum(nohit(n,k,len(e)) for e in episodes)
 return dict(site=site,day=str(day.date()),season=season(day),floor=floor,pct=pct,n=n,k=k,intersection=inter,removed=lost,marginal_lower=lo,marginal_upper=hi,paired_lower=lost,paired_upper=lost,random_intersection=rand_inter,random_removed=k-rand_inter,random_expected_removed=k*(1-k/n),raw_runs=len(episodes),relative_lost_runs=runlost,random_lost_runs=randrunlost,random_expected_lost_runs=expected_runlost)
def run():
 rows=[];cov=[];meta=[];fail=[]
 sources=list(csv.DictReader(open(BASE/'cab_sources.csv')))+[r for r in csv.DictReader(open(BASE/'bsrn_sources.csv')) if r['station'] in ('tam','gob')]
 for r in sources:
  try: m,idx,exp,v,z=read_file(r)
  except Exception as e:fail.append({**r,'reason':str(e)});continue
  meta.append(m); print(m['site'],m['month'],m['actual'],flush=True)
  days=idx.normalize()
  for day in exp.normalize().unique():
   match=days==day; actual=int(match.sum()); nfinite=int(np.isfinite(v[match]).all(axis=1).sum())
   keep=actual>=1368
   row=dict(site=m['site'],day=str(day.date()),season=season(day),expected=1440,actual=actual,finite=nfinite,kept=int(keep))
   if keep:
    vv=v[match];zz=z[match];ii=idx[match]
    for floor in (50,100,200):
     for pct in (5,10,20):
      val=day_metrics(m['site'],day,ii,vv,zz,floor,pct)
      if val:
       val['phase']='calibration' if m['site']=='cab' and day.year==2018 else 'temporal_test' if m['site']=='cab' else 'spatial_test'
       val['doi']=m['doi'];rows.append(val)
       if pct==10:row[f'eligible_{floor}']=val['n']
   cov.append(row)
 pd.DataFrame(meta).to_csv(BASE/'r05_manifest.csv',index=False)
 pd.DataFrame(cov).to_csv(BASE/'r05_coverage.csv',index=False)
 pd.DataFrame(fail,columns=['station','month','doi','reason']).to_csv(BASE/'r05_unavailable.csv',index=False)
 d=pd.DataFrame(rows);d.to_csv(BASE/'r05_daily.csv',index=False)
 summarize(d)
def summarize(d):
 metrics=['k','removed','random_removed','random_expected_removed','raw_runs','relative_lost_runs','random_lost_runs','random_expected_lost_runs']
 d=d.copy(); day=pd.to_datetime(d.day);d['block']=day.dt.strftime('%G-%V'); d['block']=d.site+'-'+d.block
 out=[]
 for gcols in (['phase','site','floor','pct'],['phase','site','season','floor','pct']):
  for keys,x in d.groupby(gcols):
   z=x[metrics].sum();blocks=x.groupby('block')[metrics].sum().to_numpy();n=len(blocks)
   boot=blocks[rngfor(*keys,'bootstrap').integers(0,n,size=(2000,n))].sum(axis=1)
   rr=100*boot[:,1]/boot[:,0];loss=100*boot[:,5]/boot[:,4];delta=100*(boot[:,1]-boot[:,2])/boot[:,0]
   out.append(dict(zip(gcols,keys))|dict(days=len(x),blocks=n,n=int(x.n.sum()),**z.to_dict(),replacement_pct=100*z.removed/z.k,low=np.quantile(rr,.025),high=np.quantile(rr,.975),random_expected_pct=100*z.random_expected_removed/z.k,raw_run_lost_pct=100*z.relative_lost_runs/z.raw_runs,run_low=np.quantile(loss,.025),run_high=np.quantile(loss,.975),random_expected_run_lost_pct=100*z.random_expected_lost_runs/z.raw_runs,delta_vs_random_pct=100*(z.removed-z.random_removed)/z.k,delta_low=np.quantile(delta,.025),delta_high=np.quantile(delta,.975)))
 pd.DataFrame(out).to_csv(BASE/'r05_summary.csv',index=False)
if __name__=='__main__':run()
