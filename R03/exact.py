from itertools import product
from fractions import Fraction
cases=0
for obs in product(list(product((1,2,3),(1,2,3))),repeat=4):
 r=[x[0] for x in obs];g=[x[1] for x in obs]
 u=sorted(range(4),key=lambda i:-r[i])
 v=sorted(range(4),key=lambda i:-Fraction(r[i],g[i]))
 for k in (1,2,3):
    A=set(u[:k]);B=set(v[:k])
    c=Fraction(r[u[k-1]]*g[v[k-1]],r[v[k-1]])
    D=0
    for sign in [-1,0,1]:
        S={i for i in range(4) if (g[i]>c)-(g[i]<c)==sign}
        D+=max(0,len(A&S)-len(B&S))
    assert D==len(A-B)
    cases+=1
print(cases)
