import itertools, fractions, json, math
from audit_r05 import bounds,nohit
from fractions import Fraction as F
def rounded(n,r):
 # reported r in 0.01 percentage point; ties included conservatively
 lo=F(n*(2*r-1),20000);hi=F(n*(2*r+1),20000)
 return list(range(max(0,-(-lo.numerator//lo.denominator)),min(n,hi.numerator//hi.denominator)+1))
def exact_test():
 cases=0
 for n in range(1,9):
  counts={}
  for a in range(1<<n):
   na=a.bit_count()
   for b in range(1<<n):
    nb=b.bit_count();i=(a&b).bit_count();d=na-i
    lo,hi=bounds(n,na,nb);assert lo<=d<=hi and bounds(n,na,nb,i)==(d,d)
    x=counts.setdefault((na,nb),[d,d]);x[0]=min(x[0],d);x[1]=max(x[1],d);cases+=1
  for (a,b),x in counts.items():assert tuple(x)==bounds(n,a,b)
 checks=0
 for n in range(1,51):
  for k in range(n+1):
   for m in range(n+1):
    p=math.comb(n-m,k)/math.comb(n,k) if k<=n-m else 0
    assert abs(p-nohit(n,k,m))<1e-12;checks+=1
 return cases,checks
def qatar():
 out={}
 for label,n,center,lower in [('listed',4867,7263,3781),('comparison',11378,1293,965)]:
  a,b=rounded(n,lower),rounded(n,center);assert len(a)==len(b)==1
  a,b=a[0],b[0];out[label]={'n':n,'lower_count':a,'center_count':b,'intersection_range':[max(0,a+b-n),min(a,b)],'lower_to_center_removed_range':list(bounds(n,a,b)),'center_to_lower_removed_range':list(bounds(n,b,a))}
 l=out['listed'];c=out['comparison'];qb=F(c['lower_count'],c['center_count']);qt=F(l['lower_count']+c['lower_count'],l['center_count']+c['center_count'])
 for q,label in [(qb,'equal_background_expected'),(qt,'equal_total_expected')]:
  a,b,n=l['lower_count'],l['center_count'],l['n'];il,ih=l['intersection_range']
  out[label]={'retention':float(q),'expected_recall_pct':float(100*q*b/n),'gain_pp':float(100*(q*b-a)/n),'expected_displaced_flags':[float(a-q*ih),float(a-q*il)],'expected_displaced_pct':[float(100*(a-q*ih)/n),float(100*(a-q*il)/n)]}
 return out
if __name__=='__main__':
 cases,checks=exact_test();x={'exhaustive_queue_pairs':cases,'hypergeometric_checks':checks,'qatar':qatar()}
 print(json.dumps(x,indent=2));open('r05_verification.json','w').write(json.dumps(x,indent=2)+'\n')
