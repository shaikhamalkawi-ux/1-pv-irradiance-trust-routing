"""Cross-network queue audit; counts only outputs, no raw BSRN redistribution."""
import csv,hashlib,math, pathlib, re
from datetime import date,timedelta
import numpy as np
import pandas as pd
import pvlib
from pvlib.solarposition import spa_python
W=(10,25,50,100)
S=('DJF','MAM','JJA','SON')
rows=[]; coverage=[]; manifests=[]; timing=[]
def season(day):return S[(day.month%12)//3]
def bounds(g,A,B,low,high):
 # Closed uncertain interval; strict inequalities outside.
 below=g<low; above=g>high; mid=~(below|above)
 assert not np.any(below&A&~B) and not np.any(above&B&~A)
 h=int(np.count_nonzero(above&A)-np.count_nonzero(above&B))
 n=int(mid.sum()); a=int((mid&A).sum());b=int((mid&B).sum())
 return h+max(0,a-b),h+min(a,n-b)
def run(net,site,day,g,n,h,z,only_primary=False):
 valid=np.isfinite(g)&np.isfinite(n)&np.isfinite(h)&np.isfinite(z)&(g>=50)&(n>=0)&(h>=0)&(z>=0)&(z<90)
 g,n,h,z=[a[valid] for a in (g,n,h,z)]
 r=np.abs(g-h-n*np.cos(np.deg2rad(z)))
 for floor in ((50,) if only_primary else (50,100,200)):
    mask=g>=floor; gg,rr=g[mask],r[mask]; nn=len(gg)
    for pct in ((10,) if only_primary else (5,10,20)):
        k=nn*pct//100
        if not k:continue
        v=rr/gg
        # stable time ordering, identical in both rankings
        ia=np.argsort(-rr,kind='stable'); ib=np.argsort(-v,kind='stable')
        A=np.zeros(nn,bool);B=np.zeros(nn,bool);A[ia[:k]]=1;B[ib[:k]]=1
        d=int((A&~B).sum())
        a,b=rr[ia[k-1]],v[ib[k-1]]
        if only_primary:return nn,k,d
        if not b:
            assert d==0
            # Zero cutoffs imply both queues contain all positive scores and the same zero prefix.
            fixed=0;upper=0;adaptive=0;c=None; intervals={f'{x}{w}':0 for w in W for x in ('l','u')}
        else:
            c=a/b
            # The equality group includes numerically indistinguishable scales.
            # Form a tiny interval to avoid assuming an order inside numerical ties.
            eps=1e-10*max(1,c)
            adaptlo,adapthi=bounds(gg,A,B,c-eps,c+eps)
            assert adaptlo==d==adapthi or adaptlo==d
            adaptive=adaptlo
            # Exact identity uses common ordering on exact equality; numerical check of
            # lower count only, rounded certificate below remains rigorous by nesting.
            j=np.minimum(5,np.floor(gg/100)).astype(int)
            ca=np.bincount(j[A],minlength=6);cb=np.bincount(j[B],minlength=6);cc=np.bincount(j,minlength=6)
            fixed=int(np.maximum(ca-cb,0).sum()); upper=int(np.minimum(ca,cc-cb).sum())
            assert fixed<=d<=upper and adaptive==d
            intervals={}
            for w in W:
                lower=math.floor(c/w)*w
                lo,hi=bounds(gg,A,B,lower,lower+w)
                assert lo<=d<=hi
                intervals.update({f'l{w}':lo,f'u{w}':hi})
        rows.append(dict(network=net,site=site,day=str(day),season=season(day),floor=floor,pct=pct,n=nn,k=k,d=d,fixed=fixed,upper=upper,adaptive=adaptive,cross='' if c is None else round(c,6),**intervals))
def load_noaa():
 for f in sorted(pathlib.Path('raw').glob('*.dat')):
    raw=f.read_bytes();lines=raw.decode().splitlines()[2:];site=f.name[:3]
    day=date(2016,1,1)+timedelta(days=int(f.stem[-3:])-1)
    if len(lines)!=1440:continue
    x=np.array([list(map(float,line.split())) for line in lines])
    assert np.array_equal(x[:,4]*60+x[:,5],np.arange(1440))
    good=np.all(x[:,[9,13,15]]==0,axis=1)
    g=np.where(good,x[:,8],np.nan)
    run('NOAA',site,day,g,x[:,12],x[:,14],x[:,7])
def load_bsrn():
 for src in csv.DictReader(open('bsrn_sources.csv')):
    site,month,doi=src['station'],src['month'],src['doi']
    f=pathlib.Path('bsrn')/(site+'_'+month+'.tab')
    raw=f.read_bytes(); metadata,table=raw.decode('utf-8').split('*/\n',1)
    lat=float(re.search(r'Coverage:\s*LATITUDE:\s*([-\d.]+)',metadata).group(1))
    lon=float(re.search(r'Coverage:[^\n]*LONGITUDE:\s*([-\d.]+)',metadata).group(1))
    elev=float(re.search(r'ELEVATION:\s*([-\d.]+)',metadata).group(1))
    cite=re.search(r'Citation:\s*([^\n]+)',metadata).group(1).strip()
    df=pd.read_csv(f,sep='\t',skiprows=metadata.count('\n')+1,usecols=['Date/Time','SWD [W/m**2]','DIR [W/m**2]','DIF [W/m**2]'])
    idx=pd.DatetimeIndex(pd.to_datetime(df['Date/Time'],utc=True))
    assert idx.is_monotonic_increasing and idx.is_unique and np.all(idx.strftime('%Y-%m')==month)
    expected=pd.date_range(month+'-01',pd.Timestamp(month+'-01')+pd.offsets.MonthBegin(),freq='min',inclusive='left',tz='UTC')
    assert idx.isin(expected).all()
    v=df.iloc[:,1:].apply(pd.to_numeric,errors='coerce').to_numpy(float); v[v<=-999]=np.nan
    # Solar angle calculated, not a fourth observed variable. Compare timestamp +/-30s.
    pos={off:spa_python(idx+pd.Timedelta(seconds=off),lat,lon,altitude=elev).zenith.to_numpy() for off in (0,-30,30)}
    before=len(rows)
    for dt in expected.normalize().unique():
        mask=(idx.normalize()==dt); actual=int(mask.sum())
        if not actual:continue
        g,n,h=v[mask].T; day=dt.date()
        run('BSRN',site,day,g,n,h,pos[0][mask])
        baseline=run('BSRN',site,day,g,n,h,pos[0][mask],True)
        if baseline:
            for off in (-30,30):
                outcome=run('BSRN',site,day,g,n,h,pos[off][mask],True)
                if outcome: timing.append(dict(site=site,day=str(day),offset=off,n=outcome[0],k=outcome[1],d=outcome[2]))
    new=rows[before:]; prim=[r for r in new if r['floor']==50 and r['pct']==10]
    coverage.append(dict(site=site,month=month,expected=len(expected),records=len(df),complete_days=sum(len(idx[idx.normalize()==d])==1440 for d in expected.normalize().unique()),days_with_queue=len(prim),eligible=sum(r['n'] for r in prim)))
    manifests.append(dict(site=site,month=month,doi='10.1594/PANGAEA.'+doi,lat=lat,lon=lon,altitude=elev,sha256=hashlib.sha256(raw).hexdigest(),citation=cite))
if __name__=='__main__':
 load_noaa();load_bsrn()
 for name,x in [('r04_results.csv',rows),('coverage.csv',coverage),('bsrn_manifest.csv',manifests),('timing.csv',timing)]:
    with open(name,'w',newline='') as f:
        w=csv.DictWriter(f,x[0].keys());w.writeheader();w.writerows(x)
 print('rows',len(rows),'metadata',len(manifests))
