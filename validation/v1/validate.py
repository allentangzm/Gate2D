import csv,json,math
import numpy as np
from planner import solve,length
from audit import audit,optimal,_far_enough
from motion import simulate
M='C D+ E+ G Pick H H0'.split()
checks=[]; data=[]; errors=[]; groups=[]; active=[]
with open('routes.csv','x') as f:
 w=csv.writer(f)
 w.writerow('id method blocked optimal_m exit checks calls expanded length_m stops path mse_cm2 contacts'.split())
 for i,r in enumerate(csv.DictReader(open('manifest.csv'))):
  g=tuple(json.loads(r['goal']))
  b=tuple(map(tuple,json.loads(r['boxes'])))
  assert int(r['seed'])==9100000+i
  opt=optimal(g,b)
  blocked=not all(_far_enough((0,0),g,c) for c in b)
  cts=[]; metrics=[]; errs=[]; paths=[]
  for m in M:
   p,k,c,a,e=solve(g,b,m)
   assert bool(p)==math.isfinite(opt)
   L=s=''
   if p:
    audit(p,g,b)
    L=length(p);s=len(p)-2
    if m=='C': assert math.isclose(L,opt,abs_tol=1e-10)
   cts.append(c);paths.append(p)
   mse=h=''
   if blocked and p:
    err,hit=simulate(p,b,9100000+i,n=256)
    mse=np.mean(err**2);h=int(hit.sum())
    errs.append(err);metrics.append([mse,L,s,h*100/256])
   w.writerow([i,m,int(blocked),opt,k,c,a,e,L,s,json.dumps(p),mse,h])
  if blocked:
   checks.append(cts);groups.append(i//100)
   if errs:
    data.append([v+[100*(p!=paths[3])] for v,p in zip(metrics,paths)])
    active.append(i//100);errors.append(errs)
assert i==1499
np.savez('stats.npz',checks=checks,data=data,errors=errors,groups=groups,active=active)
print(len(groups),len(active))
