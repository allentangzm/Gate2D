import factor as p,sys,csv,json,time,math
import numpy as np
from scaling import validate,legal_segment
from motion import simulate
study=sys.argv[1]
methods=[format(j,'04b') for j in range(16)] if study=='A' else ['0010','1101']
old={(int(r['id']),r['method']):r for r in csv.DictReader(open('../v2/data/routes.csv'))}
refs=dict(zip(['0010','1010','1110','1100','1101'],['G','Pick','PickNoSplit','PickZero','H']))
last=None
with open(study+'.csv','x',buffering=1) as f:
 w=csv.writer(f);w.writerow('id code blocked solved checks calls expanded ms length_m stops path mse_cm2 contacts'.split())
 for r in csv.DictReader(open('../v1/manifest.csv' if study=='A' else 'manifest.csv')):
  n=int(r.get('n',7));i=int(r['id']);g=tuple(json.loads(r['goal']));b=tuple(map(tuple,json.loads(r['boxes'])))
  if n!=last:
   p.NODES=tuple((x,y) for x in range(0,2*n,2) for y in range(1-n,n,2));last=n
  p.successors.cache_clear();p.candidates.cache_clear()
  blocked=not all(legal_segment((0,0),g,c) for c in b)
  memo={};ok=set()
  for m in methods[i%len(methods):]+methods[:i%len(methods)]:
   start=time.perf_counter_ns()
   path,k,c,a,e=p.solve(g,b,m)
   ms=(time.perf_counter_ns()-start)/1e6
   if path:validate(path,g,b,n)
   ok.add(bool(path));key=json.dumps(path)
   if study=='A' and m in refs:
    t=old[i,refs[m]]
    assert key==t['path'] and int(t['checks'])==c
   mse=h=''
   if blocked and path:
    if key not in memo:
     err,hit=simulate(path,b,int(r['seed']),n=256)
     memo[key]=np.mean(err**2),int(hit.sum())
    mse,h=memo[key]
   w.writerow([i,m,int(blocked),int(bool(path)),c,a,e,ms,p.length(path) if path else '',len(path)-2 if path else '',key,mse,h])
  assert len(ok)==1
