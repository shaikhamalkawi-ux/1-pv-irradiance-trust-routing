from math import cos,radians
from pathlib import Path
from datetime import date,timedelta
import csv,hashlib
out=[]
for file in sorted(Path('raw').glob('*.dat')):
 s=file.name[:3]
 day=date(2016,1,1)+timedelta(days=int(file.stem[-3:])-1)
 raw=file.read_bytes()
 rows=raw.decode().splitlines()[2:]
 if len(rows)!=1440:print(file,len(rows));continue
 pts={}
 for t,row in enumerate(rows):
    x=list(map(float,row.split()))
    assert (x[0],x[2],x[3],60*x[4]+x[5])==(2016,day.month,day.day,t),file
    z,g,n,h=x[7],x[8],x[12],x[14]
    if not 0<=z<90 or g<50 or min(n,h)<0 or any(x[j] for j in (9,13,15)):continue
    a=abs(g-h-n*cos(radians(z)))
    pts[t]=(a,a/g,g)
 for floor in (50,100,200):
    S=[t for t in pts if pts[t][2]>=floor]
    for pct in (5,10,20):
        k=len(S)*pct//100
        if not k:continue
        u,v=[sorted(S,key=lambda t:(-pts[t][j],t)) for j in (0,1)]
        A,B=set(u[:k]),set(v[:k])
        a,b=pts[u[k-1]][0],pts[v[k-1]][1]
        assert b>0
        cross=a/b
        assert all(pts[t][2]>=cross-1e-8 for t in A-B) and all(pts[t][2]<=cross+1e-8 for t in B-A)
        def bound(fn):
            bins={}
            for t in S:
                q=bins.setdefault(fn(pts[t][2]),[0,0,0])
                q[0]+=1;q[1]+=t in A;q[2]+=t in B
            return sum(max(0,x-y) for n,x,y in bins.values()),sum(min(x,n-y) for n,x,y in bins.values())
        lo,hi=bound(lambda g:min(5,int(g//100)))
        l2,h2=bound(lambda g:int(g//100))
        lx,hx=bound(lambda g:(g*b>a)-(g*b<a))
        D=len(A-B)
        assert lx==D
        assert lo<=l2<=D<=h2<=hi
        out.append(dict(site=s,day=str(day),season=['DJF','MAM','JJA','SON'][day.month%12//3],floor=floor,pct=pct,n=len(S),k=k,d=D,lo=lo,hi=hi,open100=l2,adaptive=lx,cross=round(cross,4),ties=int(pts[u[k]][0]==a or pts[v[k]][1]==b),sha256=hashlib.sha256(raw).hexdigest()))
with open('panel.csv','w') as f:
 w=csv.DictWriter(f,out[0]);w.writeheader();w.writerows(out)
