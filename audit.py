"""AC5 Table VI, Qatar. Rates per record, not per incident. Python 3."""
from itertools import combinations,product
P=[('Silent',0,0),('Rule',1646,7504),('Robust z',2010,5845),('Quantile',1895,8545),('Type 1',1340,7317),('Center',1293,7263),('Lower',965,3781)]
def optimum(b,pts=P):
    feasible=[(y,n,n,0.) for n,x,y in pts if x<=b]
    for (n,x,y),(m,u,v) in combinations(sorted(pts,key=lambda t:t[1]),2):
        if x<b<u:
            w=(b-x)/(u-x)
            feasible.append((y+w*(v-y),n,m,w))
    return max(feasible)
if __name__=='__main__':
    for b in [500,965,1000,1293,1340,1500,1646,1895,2010]:
        print(b,optimum(b))
    vals=[]
    for signs in product([-.5,.5],repeat=12):
        pts=[P[0]]+[(n,x+signs[2*i],y+signs[2*i+1]) for i,(n,x,y) in enumerate(P[1:])]
        assert [(n,round(optimum(x,pts)[0]-y,6)==0) for n,x,y in pts if n!='Silent']==[(n,n in ['Center','Quantile']) for n,x,y in pts if n!='Silent']
        vals.append(optimum(1000,pts)[0])
    print(len(vals),min(vals),max(vals))
    for b in range(2011):
        v=optimum(b)[0]
        h=min(b*7263/1293,7263+(b-1293)*1282/602,8545)
        assert abs(v-h)<1e-7
    print('2011 budgets passed')
