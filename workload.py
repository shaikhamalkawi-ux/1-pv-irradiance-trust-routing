from audit import P,optimum
import csv
with open('workload.csv','w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['listed_fraction','lower_queue','retention','expected_recall','net_gain','min_loss','max_loss'])
    for p in sorted([i/100 for i in range(101)]+[4867/16245]):
        pts=[(n,(x*(1-p)+p*y)/10000,y/10000) for n,x,y in P]
        (_,a,c),(_,b,l)=pts[-2:]
        q=b/a
        assert abs(optimum(b,pts)[0]-q*c)<1e-10
        row=[p,b,q,q*c,q*c-l,l-q*min(c,l),l-q*max(0,c+l-1)]
        writer.writerow(row)
        if p in [0,.01,.1,4867/16245,.5,1]:print(*[round(v*100,3) for v in row])
