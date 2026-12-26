"""Independent exhaustive rational enumeration plus SciPy/HiGHS MILP, no field data."""
import itertools,random,time,json,math,argparse
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from frontier import Frontier
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--public',type=Path,required=True);a=p.parse_args()
a.out.mkdir(exist_ok=True,parents=True);a.public.mkdir(exist_ok=True,parents=True)
rng=random.Random(7541026); nobj=ninv=nfirst=0; golden=[];states={'attained':0,'open':0,'censored':0}
l,u=200,1300;E=F(1,2)
def enum_supports(g,d,grp):
    nom=[l<=x<u for x in g]; K=sum(nom);s=1 if sum(v for v,y in zip(d,nom) if y)>0 else -1 if sum(v for v,y in zip(d,nom) if y)<0 else 0
    w=[s*v for v in d]
    qs={z:sum(y for y,h in zip(nom,grp) if h==z) for z in set(grp)}
    sets=[]
    for ids in itertools.combinations(range(len(g)),K):
        if any(sum(grp[i]==z for i in ids)!=q for z,q in qs.items()):continue
        b=sum(not nom[i] for i in ids); obj=sum(w[i] for i in ids)
        sets.append((set(ids),b,obj))
    return nom,K,sets
start=time.perf_counter()
for trial in range(240):
    n=rng.randrange(4,10);g=[rng.choice([0,100,150,180,199,200,201,250,400,900,1100,1200,1299,1300,1301,1400,1600]) for _ in range(n)]
    if not any(l<=v<u for v in g):g[0]=300
    d=[rng.randrange(-12,13) for _ in g]
    grp=[rng.randrange(3) for _ in g]
    es=sorted({F(0),E,*[abs(F(z-v,v)) for v in g if v for z in (l,u) if abs(F(z-v,v))<=E]})
    ep=[]
    for i,e in enumerate(es):
        ep.append((e,e,True))
        if i+1<len(es):ep.append((e,(e+es[i+1])/2,False))
    for gids in [[0]*n,grp]:
        nom,K,sets=enum_supports(g,d,gids);f=Frontier(g,d,l,u,gids,.5)
        for target in [F(0),F(abs(sum(v for v,y in zip(d,nom) if y)),2*K)]:
            budgets=sorted({0,1,min(2,K),K})
            values={k:[] for k in budgets}
            for edge,e,at in ep:
                M={i for i,v in enumerate(g) if v*(1-e)>=l and v*(1+e)<u}
                V={i for i,v in enumerate(g) if v*(1+e)>=l and v*(1-e)<u}
                adm=[(b,obj-target*K) for ids,b,obj in sets if M<=ids<=V]
                p0=f.profile(float(edge),not at)
                ms=min((b for b,z in adm if z<=0),default=None)
                # Target fraction may not be exactly representable; exact products are always integer or half integer.
                # Compare objectives numerically; ties use exactly representable half sums in target below.
                got=p0.first(float(target))
                if got!=ms:
                    assert abs(p0.loss(ms if ms is not None else K,float(target)))<1e-10
                    # A floating near-zero is classified as a numerical ambiguity, not a passed exact case.
                    raise AssertionError(('first numerical tie',trial,edge,at,target,got,ms))
                nfirst+=1
                for B in budgets:
                    val=min(z for b,z in adm if b<=B);got=p0.loss(B,float(target));assert abs(got-float(val))<1e-9,(trial,edge,at,B,got,val)
                    nobj+=1;values[B].append((edge,at,val))
            for B in budgets:
                expected=next(((x,at) for x,at,z in values[B] if z<=0),None)
                res=f.inverse(B,float(target))
                if expected is None:assert res['radius'] is None;state='censored'
                else:
                    assert res['radius'] is not None and abs(res['radius']-float(expected[0]))<1e-12 and res['attained']==expected[1],(trial,expected,res)
                    state='attained' if res['attained'] else 'open'
                states[state]+=1;ninv+=1
                if trial<24:
                    golden.append({'g':g,'d':d,'groups':gids,'target':float(target),'budget':B,'radius':None if expected is None else float(expected[0]),'attained':None if expected is None else expected[1],'cap_min_margin':float(values[B][-1][2])/K})
rational_time=time.perf_counter()-start
# Independent MILP: bounds on membership directly in measurement space, quotas and total additions <= B.
milp_matches=0;rt=[];mt=[];checks=[]
for trial in range(160):
    n=rng.randrange(20,121);g=np.array([rng.randrange(100,1550) for _ in range(n)],float)
    d=np.array([rng.randrange(-25,26) for _ in range(n)],float)
    grp=np.array([rng.randrange(1+trial%7) for _ in range(n)])
    e=rng.choice([.03,.1,.25,.5]);nom=(g>=l)&(g<u)
    if not nom.any():g[0]=300;nom=(g>=l)&(g<u)
    K=nom.sum();B=rng.randrange(int(K)+1)
    f=Frontier(g,d,l,u,grp,.5);w=f.w
    m=(g*(1-e)>=l)&(g*(1+e)<u);v=(g*(1+e)>=l)&(g*(1-e)<u)
    A=np.array([*(grp==h for h in np.unique(grp)),~nom],float)
    q=np.array([sum(nom&(grp==h)) for h in np.unique(grp)])
    target=0 if trial%2 else abs(f.nominal)/2
    t0=time.perf_counter();profile=f.profile(e);val=profile.loss(B,target);rt.append(time.perf_counter()-t0)
    t0=time.perf_counter();res=milp(w,integrality=np.ones(n),bounds=Bounds(m.astype(float),v.astype(float)),constraints=LinearConstraint(A,np.r_[q,-np.inf],np.r_[q,B]),options={'time_limit':15});mt.append(time.perf_counter()-t0)
    if res.status!=0:raise AssertionError(('MILP not optimal',res.status,res.message))
    obj=res.fun-target*K
    assert abs(obj-val)<1e-7,(trial,obj,val)
    f.check_witness(e,B,target);milp_matches+=1
    checks.append({'n':n,'groups':len(q),'budget':B,'error':e,'abs_diff':abs(obj-val),'greedy_sec':rt[-1],'milp_sec':mt[-1]})
out={'seed':7541026,'rational_cases':240,'objective_checks':nobj,'minimal_swap_checks':nfirst,'inverse_checks':ninv,'endpoint_types':states,'rational_seconds':rational_time,'milp_cases':160,'milp_matches':milp_matches,'max_diff':max(x['abs_diff'] for x in checks),'greedy_median_ms':1000*float(np.median(rt)),'milp_median_ms':1000*float(np.median(mt)),'golden_cases':len(golden)}
(a.out/'benchmark.json').write_text(json.dumps(out,indent=2));(a.out/'milp_checks.json').write_text(json.dumps(checks,indent=2));(a.public/'golden.json').write_text(json.dumps(golden,separators=(',',':')))
print(json.dumps(out,indent=2),flush=True)
