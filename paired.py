"""Python 3. Download the Alamosa day or pass the local path."""
import sys,math,hashlib,urllib.request
url='https://raw.githubusercontent.com/pvlib/pvlib-python/main/tests/data/surfrad-slv16001.dat'
data=open(sys.argv[1],'rb').read() if len(sys.argv)>1 else urllib.request.urlopen(url).read()
print(hashlib.sha256(data).hexdigest())
rows=data.decode().splitlines()[2:]
assert len(rows)==1440
scores={}
for t,line in enumerate(rows):
    x=list(map(float,line.split()))
    assert x[:4]==[2016,1,1,1] and 60*x[4]+x[5]==t
    z,g,n,d=x[7],x[8],x[12],x[14]
    if z>=90 or g<50 or min(n,d)<0 or any(x[i] for i in (9,13,15)):continue
    a=abs(g-d-n*math.cos(math.radians(z)))
    scores[t]=(a,a/g,g)
print('eligible',len(scores))
for pct in (5,10,20):
    k=len(scores)*pct//100
    A,B=[set(sorted(scores,key=lambda t:(-scores[t][j],t))[:k]) for j in (0,1)]
    for cuts in ([],[200],[200,500],[100,200,300,400,500]):
        lo=hi=0
        for l,h in zip([0]+cuts,cuts+[math.inf]):
            S={t for t in scores if l<=scores[t][2]<h}
            a,b=len(S&A),len(S&B)
            lo+=max(0,a-b)
            hi+=min(a,len(S)-b)
        assert lo<=len(A-B)<=hi
        print(pct,k,len(A&B),len(A-B),cuts,lo,hi)
    if pct==10:
        for l,h in zip([0]+cuts,cuts+[math.inf]):
            S={t for t in scores if l<=scores[t][2]<h}
            print(l,len(S),len(S&A),len(S&B),len(S&A&B))
