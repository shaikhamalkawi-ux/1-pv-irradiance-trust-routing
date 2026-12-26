"""Independent rational enumeration and synthetic benchmark (MIT/CC0 original).
This deliberately uses brute force, not the production mask/sweep algorithm.
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import argparse,json,random,math
from critical_radius import audit
L=200;U=1300;CAP=F(1,2)
def exact(g,d):
    a=[F(L-x,x) if x else None for x in g];b=[F(U-x,x) if x else None for x in g]
    nom=[i for i,x in enumerate(g) if L<=x<U]
    if not nom:return None
    K=len(nom);s=sum(d[i] for i in nom);sgn=(s>0)-(s<0);w=[v*sgn for v in d]
    es=sorted({F(0),CAP,*[abs(t) for t in a+b if t is not None and abs(t)<=CAP]})
    def bad(e,mode):
        if mode=='gain':raise ValueError(mode)
        M=[i for i in range(len(g)) if a[i] is not None and a[i]<=-e and e<b[i]]
        V=[i for i in range(len(g)) if a[i] is not None and a[i]<=e and -e<b[i]]
        O=[i for i in V if i not in M]
        for n in ([K-len(M)] if mode=='fixed' else range(len(O)+1)):
            if n<0 or n>len(O) or not len(M)+n:continue
            if any(sum(w[i] for i in [*M,*c])<=0 for c in combinations(O,n)):return True
        return False
    out={}
    for mode in ('fixed','variable'):
        candidates=[]
        for j,e in enumerate(es):
            if bad(e,mode):candidates.append((e,True))
            if j<len(es)-1 and bad((e+es[j+1])/2,mode):candidates.append((e,False))
        if candidates:
            r=min(x[0] for x in candidates);out[mode]=(r,any(x==(r,True) for x in candidates))
        else:out[mode]=(None,None)
    def gainbad(v):
        ii=[i for i,x in enumerate(g) if L<=x*(1+v)<U]
        return bool(ii) and sum(w[i] for i in ii)<=0
    gs=sorted({-CAP,CAP,F(0),*[x for x in a+b if x is not None and -CAP<=x<=CAP]})
    candidates=[]
    for i,v in enumerate(gs):
        if gainbad(v):candidates.append((abs(v),True))
        if i<len(gs)-1 and gainbad((v+gs[i+1])/2):candidates.append((min(abs(v),abs(gs[i+1])),False))
    if candidates:
        r=min(x[0] for x in candidates);out['gain']=(r,any(x==(r,True) for x in candidates))
    else:out['gain']=(None,None)
    return out

def run(out,count=480):
    out.mkdir(exist_ok=True,parents=True)
    random.seed(20261227)
    cases=[([0,200,1300,500],[5,2,-4,1]),([200,1300,1000],[1,-2,1]),([250,300,900],[1,1,1]),([200,400,1300],[0,0,-1]),([180,200,210,1300,1500],[2,1,-1,-2,4]),([400,200,1300,650,500],[2,1,-3,-2,2]),([1400,100,500],[5,-4,2])]
    while len(cases)<count:
        n=random.randint(2,8);g=[random.choice([0,90,100,125,133,150,180,199,200,201,220,250,300,400,650,900,1000,1200,1299,1300,1301,1400,1600,2000]) for _ in range(n)]
        if not any(200<=v<1300 for v in g):continue
        d=[random.randint(-7,7) for _ in g];cases.append((g,d))
    tests=0;failure=[];golden=[];counts={m:{'attained':0,'open':0,'censored':0} for m in ('fixed','variable','gain')}
    for i,(g,d) in enumerate(cases):
        expected=exact(g,d)
        actual=audit(g,d,cap=.5)
        for m,(r,att) in expected.items():
            v=actual['models'][m]
            status='censored' if r is None else 'attained' if att else 'open';counts[m][status]+=1
            tests+=1
            match=(v['radius'] is None) if r is None else v['radius'] is not None and abs(v['radius']-float(r))<=2e-12
            if not (match and v['attained']==att):failure.append({'i':i,'mode':m,'expected':[str(r),att],'actual':[v['radius'],v['attained']],'ghi':g,'contrast':d})
        if i<96:golden.append({'id':i,'ghi':g,'contrast':d,'lower':L,'upper':U,'cap':'1/2','expected':{m:{'radius':str(r) if r is not None else None,'attained':att} for m,(r,att) in expected.items()}})
    report={'seed':20261227,'cases':len(cases),'checks':tests,'passed':tests-len(failure),'failed':len(failure),'states':counts,'failure_examples':failure[:20],'golden_public_cases':len(golden)}
    (out/'synthetic_benchmark.jsonl').write_text('\n'.join(json.dumps(x,separators=(',',':')) for x in golden)+'\n')
    (out/'synthetic_QA.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2));assert not failure
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=Path('.'));p.add_argument('--count',type=int,default=480);a=p.parse_args();run(a.out,a.count)
