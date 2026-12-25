"""Audit an authorized normalized score table; no site data is bundled.
CSV columns: pool,record,rankable,listed,score_a,score_b.
rankable/listed are 0 or 1; unavailable scores blank.
Stable chronological ties follow sorted record strings.
"""
import argparse,csv
from collections import defaultdict
import numpy as np
from r06_core import choose, paired, availability_bounds
def audit(rows,pct):
    if not 0<=pct<=100 or int(pct)!=pct:raise ValueError('invalid percent')
    by=defaultdict(list);seen=set()
    for row in rows:
        k=(row['pool'],row['record'])
        if k in seen:raise ValueError('duplicate support record')
        seen.add(k)
        if row['rankable'] not in ('0','1') or row['listed'] not in ('0','1'):raise ValueError('binary status required')
        by[k[0]].append(row)
    for key,data in sorted(by.items()):
        data.sort(key=lambda r:r['record'])
        ordered=[r for r in data if r['rankable']=='1'];unranked=[r for r in data if r['rankable']=='0']
        n=len(ordered);U=len(unranked);u=sum(r['listed']=='1' for r in unranked)
        a=np.array([float(r['score_a']) for r in ordered]);b=np.array([float(r['score_b']) for r in ordered]);m=np.array([r['listed']=='1' for r in ordered])
        x=paired(a,b,m,n*pct//100)
        K=(n+U)*pct//100;q=min(U,K);k=K-q
        sA=int(m[choose(a,k)].sum());sB=int(m[choose(b,k)].sum())
        la,ha=availability_bounds(U,u,q,sA);lb,hb=availability_bounds(U,u,q,sB)
        yield dict(pool=key,**x,U=U,listed_U=u,K=K,q=q,rank_budget=k,sA=sA,sB=sB,loA=la,hiA=ha,loB=lb,hiB=hb)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('output');p.add_argument('--budget',default=10,type=int);a=p.parse_args()
    with open(a.input,newline='') as f:rows=list(audit(csv.DictReader(f),a.budget))
    if not rows:raise ValueError('empty input')
    with open(a.output,'w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
