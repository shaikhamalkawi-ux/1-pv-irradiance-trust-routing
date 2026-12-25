import itertools,json,math
import numpy as np
from support_audit import bounds,common_gain,joint_feasible
rng=np.random.default_rng(2707);n=0;gtests=0;jtests=0
for _ in range(180):
 m=rng.integers(-9,10,rng.integers(0,5));o=rng.integers(-9,10,rng.integers(1,9))
 for k in range(len(o)+1):
  K=len(m)+k
  if K==0:continue
  lo,hi,L,U=bounds(m,o,K);v=[(sum(m)+sum(s))/K for s in itertools.combinations(o,k)]
  assert abs(lo-min(v))<1e-12 and abs(hi-max(v))<1e-12 and abs((sum(m)+o[L].sum())/K-lo)<1e-12 and abs((sum(m)+o[U].sum())/K-hi)<1e-12;n+=1
for _ in range(180):
 g=rng.integers(100,1500,12).astype(float);d=rng.integers(-9,10,12);g[0]=500;e=.2
 s=common_gain(g,d,e);points=sorted(set([-e,e]+[float(q) for q in np.r_[200/g-1,1300/g-1] if -e<q<e]));points+= [(a+b)/2 for a,b in zip(points[:-1],points[1:])]
 # compare independent support direct on interior and analytical half-open boundaries
 a=200/g-1;b=1300/g-1;v=[d[(a<=q)&(b>q)].mean() for q in points if ((a<=q)&(b>q)).any()]
 assert np.allclose([min(v),max(v)],[s['lo'][0],s['hi'][0]],atol=1e-11);gtests+=1
for _ in range(100):
 m=rng.integers(-5,6,(2,2));o=rng.integers(-5,6,(6,2));k=int(rng.integers(0,7));r=joint_feasible(m,o,2+k)
 brute=any(np.all(m.sum(0)+o[list(s)].sum(0)>=0) for s in itertools.combinations(range(6),k))
 assert r['feasible']==brute;jtests+=1
m=np.empty((0,2));o=np.array([[1,-2],[-2,1]]);assert all(bounds([],o[:,j],1)[1]>0 for j in range(2));assert not joint_feasible(m,o,1)['feasible']
print(json.dumps({'fixed_cardinality_exhaustive':n,'common_gain_event_sweep_checks':gtests,'joint_milp_exhaustive':jtests,'pairwise_not_joint_counterexample':True,'seed':2707},indent=2))
