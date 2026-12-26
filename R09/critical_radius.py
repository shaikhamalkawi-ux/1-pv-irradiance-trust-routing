"""Decision robustness radii for a half-open gate [lower, upper).
Original generic code: no data paths. Endpoints are exact as real-valued
formulas; binary64 arithmetic is used in this implementation.
"""
import math, hashlib
import numpy as np

def transitions(g, lower, upper):
    g=np.asarray(g,float)
    if not (0<lower<upper) or not np.isfinite(g).all() or (g<0).any():
        raise ValueError('need finite nonnegative readings and 0<lower<upper')
    a=np.full(g.shape,np.inf);b=a.copy();pos=g>0
    a[pos]=(lower-g[pos])/g[pos];b[pos]=(upper-g[pos])/g[pos]
    return a,b

def masks(a,b,e,right=False):
    # right: limiting membership immediately above e, not numerical epsilon.
    pos=np.isfinite(a)
    M=pos & ((-e>a) if right else (-e>=a)) & (e<b)
    V=pos & (e>=a) & ((-e<=b) if right else (-e<b))
    return M,V

def min_witness(a,b,w,K,e,mode,right=False):
    M,V=masks(a,b,e,right)
    m=np.flatnonzero(M);o=np.flatnonzero(V&~M)
    if mode=='fixed':
        k=K-len(m)
        if k<0 or k>len(o): raise ValueError('infeasible nominal count')
        if k: o=o[np.argsort(w[o],kind='stable')[:k]]
        else:o=o[:0]
    elif mode=='variable':
        neg=o[w[o]<0]
        if len(m) or len(neg):o=neg
        elif len(o):o=o[[int(np.argmin(w[o]))]]
        else:return math.inf, np.array([],dtype=int)
    else:raise ValueError(mode)
    ids=np.r_[m,o]
    return math.fsum(map(float,w[ids])),ids

def certificate(ids,w,e,critical,attained,kind,**extra):
    ids=np.sort(np.asarray(ids,dtype=np.int64))
    total=math.fsum(map(float,w[ids])) if len(ids) else math.inf
    return dict(radius=critical,attained=attained,kind=kind,witness_error=e,
                witness_n=int(len(ids)),witness_oriented_mean_pp=100*total/len(ids) if len(ids) else None,
                witness_index_sha256=hashlib.sha256(ids.astype('<i8').tobytes()).hexdigest(),**extra)

def independent_radius(a,b,w,K,cap,mode):
    events=np.unique(np.r_[0.,np.abs(a[np.isfinite(a)]),np.abs(b[np.isfinite(b)]),cap])
    events=events[(events>=0)&(events<=cap)]
    def ev(i):
        e=float(events[i]);return min_witness(a,b,w,K,e,mode,right=e<cap)[0]<=0
    if not ev(len(events)-1):
        _,ids=min_witness(a,b,w,K,cap,mode);return certificate(ids,w,cap,None,None,mode,cap=cap,cap_protected=True)
    lo=0; hi=len(events)-1
    while lo<hi:
        mid=(lo+hi)//2
        if ev(mid):hi=mid
        else:lo=mid+1
    r=float(events[lo])
    s,ids=min_witness(a,b,w,K,r,mode)
    attained=s<=0
    if attained:e=r
    else:
        assert r<cap
        # witness from an interval with the right-hand membership exactly.
        nxt=float(events[lo+1]); e=r+(nxt-r)/2
        if not r<e<nxt:e=np.nextafter(r,nxt)
        s,ids=min_witness(a,b,w,K,e,mode)
        assert s<=0
    # The predecessor's right state is strictly protected by monotonicity.
    previous=float(events[lo-1]) if lo else None
    if lo:assert not ev(lo-1)
    return certificate(ids,w,e,r,bool(attained),mode,cap=cap,cap_protected=False,previous_breakpoint=previous)

def gain_radius(a,b,w,cap):
    pos=np.isfinite(a);ix=np.flatnonzero(pos)
    initial=pos & (a<=-cap)&(b>-cap)
    start=ix[(a[ix]>-cap)&(a[ix]<=cap)];end=ix[(b[ix]>-cap)&(b[ix]<=cap)]
    es=np.r_[a[start],b[end]];ds=np.r_[w[start],-w[end]];dn=np.r_[np.ones(len(start),int),-np.ones(len(end),int)]
    vals, inv=np.unique(es,return_inverse=True)
    sums=np.bincount(inv,weights=ds,minlength=len(vals))
    counts=np.bincount(inv,weights=dn,minlength=len(vals)).astype(int)
    left=np.r_[-cap,vals];right=np.r_[vals,cap]
    total=math.fsum(map(float,w[initial])); n0=int(initial.sum())
    ss=total+np.r_[0.,np.cumsum(sums)]; nn=n0+np.r_[0,np.cumsum(counts)]
    # Last state includes the cap, including when an event occurs precisely at cap.
    # Other states are half open. Near-zero summation candidates are independently recomputed.
    tol=1e-10*(1+np.abs(w).sum())
    candidates=[]
    for i in np.flatnonzero((nn>0)&(ss<=tol)):
        l=float(left[i]);r=float(right[i])
        if i!=len(left)-1 and not l<r:continue
        if l<=0 and (r>0 or (i==len(left)-1 and r==0)):
            near=0.; attainable=True
        elif l>=0:near=l;attainable=True
        else:near=r;attainable=i==len(left)-1
        rho=abs(near)
        witness=near if attainable else l+(r-l)/2
        ids=np.flatnonzero((a<=witness)&(b>witness)&pos)
        if not len(ids):continue
        f=math.fsum(map(float,w[ids]))
        if f<=0:candidates.append((rho,not attainable,witness,ids))
    if not candidates:
        valid=np.flatnonzero(nn>0)
        i=int(valid[np.argmin(ss[valid]/nn[valid])])
        x=float(left[i]); ids=np.flatnonzero(pos&(a<=x)&(b>x))
        return certificate(ids,w,abs(x),None,None,'gain',cap=cap,cap_protected=True,witness_gain=x)
    # Prefer an attained state among equal closest endpoints.
    r,not_at,witness,ids=min(candidates,key=lambda z:(z[0],z[1]))
    return certificate(ids,w,abs(witness),float(r),not not_at,'gain',cap=cap,cap_protected=False,witness_gain=float(witness))

def audit(g,d,lower=200.,upper=1300.,cap=.5):
    g=np.asarray(g,float);d=np.asarray(d,float)
    if g.ndim!=1 or d.shape!=g.shape or not np.isfinite(d).all() or not 0<cap<1:raise ValueError('invalid input')
    a,b=transitions(g,lower,upper)
    nominal=(g>=lower)&(g<upper);K=int(nominal.sum())
    if not K:raise ValueError('empty nominal support')
    d0=math.fsum(map(float,d[nominal]))/K
    sgn=1 if d0>0 else -1 if d0<0 else 0
    w=d*sgn
    if sgn==0:
        ids=np.flatnonzero(nominal)
        return dict(nominal_pp=0.,nominal_n=K,sign=0,models={k:certificate(ids,w,0.,0.,True,k,cap=cap,cap_protected=False,**({'witness_gain':0.} if k=='gain' else {})) for k in ('fixed','variable','gain')})
    models={mode:independent_radius(a,b,w,K,cap,mode) for mode in ('fixed','variable')}
    models['gain']=gain_radius(a,b,w,cap)
    # Variable support is a superset of each alternative; no ordering asserted between fixed and gain.
    r=lambda m: models[m]['radius'] if models[m]['radius'] is not None else math.inf
    assert r('variable')<=r('fixed') and r('variable')<=r('gain')
    for mode,v in models.items():
        if v['radius'] is not None: assert v['witness_oriented_mean_pp']<=0
        else:assert v['witness_oriented_mean_pp']>0
    return dict(nominal_pp=100*d0,nominal_n=K,sign=sgn,models=models)
