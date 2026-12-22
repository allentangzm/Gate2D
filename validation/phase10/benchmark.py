import csv,json,math,inspect
import numpy as np
import planner as p
from audit import audit,optimal,_far_enough
from motion import simulate
src=inspect.getsource(p.solve)
assert src.count('new+h,next')==1
ns=vars(p).copy()
exec(src.replace('new+h,next','new+0,next'),ns)
methods=['Dijkstra','C','G','H','H0']
records={m:[] for m in methods}
with open('routes.csv','x') as f:
 w=csv.writer(f);w.writerow('id method blocked solved checks expanded length_m mse_cm2 contacts path'.split())
 for i,r in enumerate(csv.DictReader(open('../v1/manifest.csv'))):
  g=tuple(json.loads(r['goal']));b=tuple(map(tuple,json.loads(r['boxes'])))
  blocked=not all(_far_enough((0,0),g,c) for c in b);opt=optimal(g,b);memo={}
  for m in methods:
   path,_,c,_,e=ns['solve'](g,b,'C') if m=='Dijkstra' else p.solve(g,b,m)
   assert bool(path)==math.isfinite(opt)
   l=mse=h=''
   if path:
    audit(path,g,b);l=p.length(path)
    if m in methods[:2]:assert math.isclose(opt,l)
    if blocked:
     key=json.dumps(path)
     if key not in memo:
      x,y=simulate(path,b,int(r['seed']),256)
      memo[key]=np.mean(x*x),int(y.sum())
     mse,h=memo[key]
   if blocked:records[m].append((c,e,l,mse,h))
   w.writerow([i,m,int(blocked),int(bool(path)),c,e,l,mse,h,json.dumps(path)])
with open('summary.csv','x') as f:
 w=csv.writer(f);w.writerow('method checks expanded length_m rmse_cm contacts'.split())
 for m,v in records.items():
  c,e=np.array([r[:2] for r in v]).mean(0)
  ok=[r[2:] for r in v if r[2]!='']
  assert (len(v),len(ok))==(654,627)
  l,x,h=np.array(ok).mean(0)
  w.writerow([m,c,e,l,np.sqrt(x),round(h*627)])
