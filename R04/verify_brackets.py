"""Independent exact-arithmetic enumeration, including unequal queue sizes."""
from fractions import Fraction as F
from itertools import product
n=4; whole=set(range(n)); checks=0; exact=0
for obs in product(list(product((0,1,3),(1,2,3))),repeat=n):
 r=[o[0] for o in obs];g=[o[1] for o in obs]
 p=sorted(whole,key=lambda i:(-r[i],i));q=sorted(whole,key=lambda i:(-F(r[i],g[i]),i))
 for ka,kb in product((1,2,3),repeat=2):
    A=set(p[:ka]);B=set(q[:kb]);D=len(A-B)
    a=r[p[ka-1]]; b=F(r[q[kb-1]],g[q[kb-1]])
    if not a or not b:continue
    c=a/b
    C=[{i for i in whole if g[i]<c},{i for i in whole if g[i]==c},{i for i in whole if g[i]>c}]
    assert D==sum(max(0,len(A & x)-len(B & x)) for x in C)
    exact+=1
    for w in (F(1,2),F(1),F(2)):
        L=(c//w)*w; U=L+w
        X={i for i in whole if g[i]<L};Y={i for i in whole if g[i]>U};M=whole-X-Y
        assert not (A-B)&X and not (B-A)&Y
        x,y,m=len(A&M),len(B&M),len(M)
        delta=len(A&Y)-len(B&Y)
        lo,hi=delta+max(0,x-y),delta+min(x,m-y)
        assert lo<=D<=hi
        # width equals min of the four marginal capacities
        assert hi-lo==min(x,y,m-x,m-y)
        checks+=1
print('exact positive cutoff cases',exact,'bracket checks',checks)
