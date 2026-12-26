"""Exact-in-real-arithmetic budgeted, group-preserving gate certificates.
Only generic data-independent routines. Numerical implementation uses binary64.
A swap changes two admission indicators, keeps the sample and every group count fixed.
"""
from dataclasses import dataclass
import math, hashlib
import numpy as np

def transitions(g,l,u):
    g=np.asarray(g,float)
    if g.ndim!=1 or not 0<l<u or not np.isfinite(g).all() or (g<0).any(): raise ValueError('invalid gate/readings')
    a=np.full(g.shape,np.inf);b=a.copy();p=g>0
    a[p]=(l-g[p])/g[p];b[p]=(u-g[p])/g[p]
    return a,b

@dataclass
class Profile:
    remove: np.ndarray
    add: np.ndarray
    prefix: np.ndarray
    base: float
    k: int
    w: np.ndarray
    def loss(self,budget,target=0.):
        r=min(int(budget),len(self.remove))
        if r<0: raise ValueError('negative swap budget')
        # Use direct compensated summation of original contributions, not rounded prefix.
        return math.fsum([self.base,-target*self.k,*(-self.w[self.remove[:r]]),*self.w[self.add[:r]]])
    def first(self,target=0.):
        if self.loss(0,target)<=0:return 0
        if self.loss(len(self.remove),target)>0:return None
        lo,hi=1,len(self.remove)
        while lo<hi:
            m=(lo+hi)//2
            if self.loss(m,target)<=0:hi=m
            else:lo=m+1
        return lo
    def witness(self,budget,target=0.):
        r=min(int(budget),len(self.remove))
        # Do not expose row identifiers in aggregate field exports.
        ids=np.column_stack((self.remove[:r],self.add[:r])).astype('<i8')
        return {'swaps':r,'changed_indicators':2*r,'margin_pp':100*self.loss(r,target)/self.k,
                'swap_sha256':hashlib.sha256(ids.tobytes()).hexdigest()}

class Frontier:
    def __init__(self,g,d,l=200.,u=1300.,groups=None,cap=.5):
        self.g=np.asarray(g,float);self.d=np.asarray(d,float)
        self.a,self.b=transitions(self.g,l,u)
        if self.d.shape!=self.g.shape or not np.isfinite(self.d).all() or not 0<=cap<1:raise ValueError('invalid contrast/cap')
        self.nom=(self.g>=l)&(self.g<u);self.K=int(self.nom.sum())
        if not self.K:raise ValueError('empty nominal sample')
        self.nominal=math.fsum(self.d[self.nom])/self.K
        self.sign=1 if self.nominal>0 else -1 if self.nominal<0 else 0
        self.w=self.sign*self.d;self.base=math.fsum(self.w[self.nom])
        self.groups=np.zeros(len(self.g),int) if groups is None else np.unique(np.asarray(groups),return_inverse=True)[1]
        if self.groups.shape!=self.g.shape:raise ValueError('group length mismatch')
        self.ng=int(self.groups.max())+1
        self.cap=cap
        es=np.r_[0.,np.abs(self.a[np.isfinite(self.a)]),np.abs(self.b[np.isfinite(self.b)]),cap]
        self.events=np.unique(es[(es>=0)&(es<=cap)])
        self._cache={}
    def profile(self,e,right=False):
        if not 0<=e<=self.cap or (right and e==self.cap):raise ValueError('event outside cap')
        key=(float(e),bool(right))
        if key in self._cache:return self._cache[key]
        a,b=self.a,self.b;pos=np.isfinite(a)
        M=pos & ((-e>a) if right else (-e>=a)) & (e<b)
        V=pos & (e>=a) & ((-e<=b) if right else (-e<b))
        R=np.flatnonzero(self.nom&~M);A=np.flatnonzero(~self.nom&V)
        grp,w=self.groups,self.w
        R=R[np.lexsort((-w[R],grp[R]))]; A=A[np.lexsort((w[A],grp[A]))]
        nr=np.bincount(grp[R],minlength=self.ng);na=np.bincount(grp[A],minlength=self.ng)
        m=np.minimum(nr,na);g=np.repeat(np.arange(self.ng),m)
        ranks=np.arange(len(g))-np.repeat(np.cumsum(m)-m,m)
        ri=R[(np.cumsum(nr)-nr)[g]+ranks];ai=A[(np.cumsum(na)-na)[g]+ranks]
        gain=w[ri]-w[ai]
        order=np.argsort(-gain,kind='stable');order=order[gain[order]>0]
        ri,ai=ri[order],ai[order]
        p=Profile(ri,ai,np.r_[0.,np.cumsum(w[ri]-w[ai])],self.base,self.K,w)
        self._cache[key]=p
        return p
    def inverse(self,budget,target=0.):
        if not isinstance(budget,(int,np.integer)) or budget<0 or target<0:raise ValueError('invalid budget/target')
        es=self.events
        def bad(i):
            return self.profile(float(es[i]),i<len(es)-1).loss(budget,target)<=0
        if not bad(len(es)-1):
            return {'radius':None,'attained':None,'cap':self.cap,'witness_error':self.cap,**self.profile(self.cap).witness(budget,target)}
        lo,hi=0,len(es)-1
        while lo<hi:
            mid=(lo+hi)//2
            if bad(mid):hi=mid
            else:lo=mid+1
        r=float(es[lo]);at=self.profile(r).loss(budget,target)<=0
        if at: e=r
        else:
            assert lo<len(es)-1
            e=r+(float(es[lo+1])-r)/2
            if not r<e<float(es[lo+1]):e=np.nextafter(r,float(es[lo+1]))
        p=self.profile(e); cert=p.witness(budget,target)
        assert cert['margin_pp']<=0
        if lo:assert not bad(lo-1)
        return {'radius':r,'attained':bool(at),'cap':self.cap,'witness_error':e,**cert}
    def check_witness(self,e,budget,target=0.):
        p=self.profile(e);r=min(budget,len(p.remove))
        sel=self.nom.copy();sel[p.remove[:r]]=False;sel[p.add[:r]]=True
        a,b=self.a,self.b;pos=np.isfinite(a)
        M=pos&(-e>=a)&(e<b);V=pos&(e>=a)&(-e<b)
        assert np.all(sel[M]) and not np.any(sel&~V)
        assert np.array_equal(np.bincount(self.groups[sel],minlength=self.ng),np.bincount(self.groups[self.nom],minlength=self.ng))
        assert np.count_nonzero(sel^self.nom)==2*r
        obj=math.fsum(self.w[sel])-target*self.K
        assert abs(obj-p.loss(budget,target))<1e-8*max(1,self.K)
        return obj
