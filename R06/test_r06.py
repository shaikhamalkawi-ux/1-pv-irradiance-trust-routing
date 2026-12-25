from itertools import combinations
from r06_core import *
import math
checks=0
for n in range(10):
 for u in range(n+1):
  a=set(range(u))
  for q in range(n+1):
   actual=[len(a.intersection(b)) for b in combinations(range(n),q)]
   assert availability_bounds(n,u,q)==(min(actual),max(actual))
   exact=sum(x==0 for x in actual)/len(actual)
   assert abs(no_hit(n,q,u)-exact)<1e-12
   checks+=1
print('exhaustive count/expectation cases:',checks)
# Ordered mask-pair independent test
cnt=0
for n in range(1,9):
 for a in range(1<<n):
  for b in range(1<<n):
   A=a.bit_count();B=b.bit_count();i=(a&b).bit_count()
   assert max(0,A+B-n)<=i<=min(A,B)
   assert (a&~b).bit_count()==A-i
   cnt+=1
print('paired ordered set checks:',cnt)
assert paired([5,2,1],[1,2,5],[True,False,True],1)['lost']==1
assert availability_bounds(8,3,4,2)==(2,5)
for args in [(-1,0,0),(5,6,1),(5,1,6)]:
 try:availability_bounds(*args)
 except ValueError:pass
 else:raise AssertionError(args)
print('invalid arguments and fixture: PASS')
