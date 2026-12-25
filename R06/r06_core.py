"""Generic R06 equal-budget audit. No proprietary data, event dates or identifiers."""
from __future__ import annotations
import numpy as np, math
def availability_bounds(U:int,u:int,q:int,s:int=0)->tuple[int,int]:
    """Sharp count bounds given population U, listed u, selected q, known rankable hits s."""
    if not all(isinstance(x,(int,np.integer)) for x in (U,u,q,s)) or not(0<=u<=U and 0<=q<=U and s>=0):
        raise ValueError("infeasible counts")
    return s+max(0,u+q-U), s+min(u,q)
def no_hit(n:int,k:int,m:int)->float:
    if not (0<=k<=n and 0<=m<=n): raise ValueError("infeasible")
    if k>n-m:return 0.0
    # symmetry keeps the product short
    k,m=min(k,m),max(k,m)
    return math.prod((n-m-j)/(n-j) for j in range(k))
def choose(scores,k):
    scores=np.asarray(scores)
    if not np.isfinite(scores).all() or not 0<=k<=len(scores):raise ValueError("rank support")
    return np.argsort(-scores,kind='stable')[:k]
def paired(scores_a,scores_b,listed,k):
    listed=np.asarray(listed,dtype=bool);n=len(listed)
    if not(len(scores_a)==len(scores_b)==n):raise ValueError('length')
    a,b=choose(scores_a,k),choose(scores_b,k);A=np.zeros(n,bool);B=A.copy();A[a]=True;B[b]=True
    I=int((A&B).sum());L=int((A&~B).sum());assert L==k-I
    return dict(n=n,k=k,intersection=I,replaced=L,listed=int(listed.sum()),a=int((A&listed).sum()),b=int((B&listed).sum()),both=int((A&B&listed).sum()),lost=int((A&~B&listed).sum()),gained=int((B&~A&listed).sum()),random_expected=k*listed.sum()/n if n else 0,random_hit=1-no_hit(n,k,int(listed.sum())) if n else 0)
def two_tier(U,R,u,q,K,s):
    if not (0<=u<=U and 0<=q<=U and q<=K<=U+R and K-q<=R and 0<=s<=K-q):
        raise ValueError("infeasible budget")
    return availability_bounds(U,u,q,s)
