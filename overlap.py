"""Frechet bounds for expected substitutions per listed-event record."""
from audit import P
def bounds(c,l,b):
    q=b/c[0]
    low=max(0,c[1]+l[1]-1)
    high=min(c[1],l[1])
    return [(q*(c[1]-s),l[1]-q*s) for s in (high,low)]
if __name__=='__main__':
    c,l=[(x/10000,y/10000) for n,x,y in P[-2:]]
    print(bounds(c,l,l[0]))
    for n in range(1,51):
        for a in range(n+1):
            for b in range(n+1):
                vals=[(s,a-s,b-s,n-a-b+s) for s in range(n+1) if min(s,a-s,b-s,n-a-b+s)>=0]
                assert vals[0][0]==max(0,a+b-n) and vals[-1][0]==min(a,b)
    print('All 45525 marginal pairs passed')
