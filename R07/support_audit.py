"""Fixed-cardinality support extrema, exact in real arithmetic (floating implementation)."""
import numpy as np
def bounds(mandatory,optional,K):
    m=np.asarray(mandatory,dtype=float);o=np.asarray(optional,dtype=float)
    if m.ndim!=1 or o.ndim!=1 or not np.isfinite(m).all() or not np.isfinite(o).all(): raise ValueError('finite vectors required')
    if isinstance(K,bool) or int(K)!=K or K<=0 or not len(m)<=K<=len(m)+len(o): raise ValueError('infeasible K')
    k=int(K)-len(m);order=np.argsort(o,kind="stable")
    low=order[:k];high=order[len(o)-k:] if k else order[:0]
    return (float((m.sum()+o[low].sum())/K),float((m.sum()+o[high].sum())/K),low,high)
def common_gain(g,D,e,offset=0,lower=200,upper=1300):
    """Sweep events; include both sides of each half-open boundary and endpoints.
    Floating comparisons evaluated at breakpoints via analytical event order, not grid."""
    g=np.asarray(g,float);D=np.asarray(D,float)
    if D.ndim==1:D=D[:,None]
    if len(g)!=len(D) or np.any(g<0) or not 0<=e<1:raise ValueError('invalid')
    pos=g>0; a=np.full(len(g),np.inf);b=a.copy()
    a[pos]=(lower-offset)/g[pos]-1;b[pos]=(upper-offset)/g[pos]-1
    chosen=(a<=-e)&(b>-e);chosen[~pos]=lower<=offset<upper
    n=int(chosen.sum());total=D[chosen].sum(axis=0);lo=np.full(D.shape[1],np.inf);hi=-lo.copy();ns=[];leaders=set()
    def record(n,total):
        if n:
            d=total/n;lo[:]=np.minimum(lo,d);hi[:]=np.maximum(hi,d);ns.append(n)
            if D.shape[1]>1:leaders.update(np.where(d>=d.max()-1e-12)[0].tolist())
    record(n,total)
    idx=np.where((a>-e)&(a<=e))[0];jdx=np.where((b>-e)&(b<=e))[0];x=np.r_[a[idx],b[jdx]];ix=np.r_[idx,jdx];sgn=np.r_[np.ones(len(idx),int),-np.ones(len(jdx),int)];order=np.argsort(x,kind='stable');x=x[order];ix=ix[order];sgn=sgn[order]
    if len(x):
        starts=np.r_[0,np.flatnonzero(np.diff(x)!=0)+1]
        ns0=n+np.cumsum(np.add.reduceat(sgn,starts))
        totals=total+np.cumsum(np.add.reduceat(D[ix]*sgn[:,None],starts,axis=0),axis=0)
        for count,s in zip(ns0,totals):record(int(count),s)
    return {'min_n':int(min(ns)),'max_n':int(max(ns)),'lo':lo.tolist(),'hi':hi.tolist(),'weak_leaders':sorted(leaders),'support_states':len(ns)}
def joint_feasible(mandatory,optional,K):
    """Candidate minus each rival; one common fixed-size support. Independent MILP validation."""
    from scipy.optimize import milp, Bounds, LinearConstraint
    m=np.asarray(mandatory,float);o=np.asarray(optional,float)
    if m.ndim!=2 or o.ndim!=2 or m.shape[1]!=o.shape[1] or not np.isfinite(m).all() or not np.isfinite(o).all():raise ValueError('invalid')
    k=K-len(m)
    if int(K)!=K or K<=0 or not 0<=k<=len(o):raise ValueError('infeasible K')
    total=m.sum(0)
    if k==0 or k==len(o):
        ids=np.arange(len(o)) if k else np.array([],int);s=total+o[ids].sum(0);return dict(feasible=bool(np.all(s>=-1e-9)),indices=ids.tolist(),margins=(s/K).tolist())
    A=np.vstack([np.ones(len(o)),o.T]);rhs=np.r_[k,-total];upper=np.r_[k,np.full(o.shape[1],np.inf)]
    z=milp(np.zeros(len(o)),integrality=np.ones(len(o)),bounds=Bounds(0,1),constraints=LinearConstraint(A,rhs,upper),options={'time_limit':30})
    if z.status==2:return dict(feasible=False,indices=[],margins=None)
    if z.status!=0:return dict(feasible=None,indices=[],margins=None,status=int(z.status))
    ids=np.flatnonzero(z.x>.5);s=total+o[ids].sum(0);assert len(ids)==k and np.all(s>=-1e-7)
    return dict(feasible=True,indices=ids.tolist(),margins=(s/K).tolist())
