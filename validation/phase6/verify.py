"""Independent reachability for every reported failure, using integer geometry."""
import numpy as np,csv,json,sys
from scaling import validate,legal_segment
def reachable(n,g,boxes):
 nodes=np.array([(x,y) for x in range(2,g[0],2) for y in range(1-n,n,2)]+[g])
 incoming=[[] for _ in nodes]
 for i,a in enumerate([(0,0)]+nodes.tolist()):
  if i==len(nodes):return bool(incoming[-1])
  directions=incoming[i-1] if i else [(1,0)]
  if not directions:continue
  slopes=[y/x for x,y in directions]
  # For forward edges the largest dot divided by incoming dx occurs at one slope extreme.
  d=nodes-a
  ok=d[:,0]>0
  ext=np.array([directions[np.argmin(slopes)],directions[np.argmax(slopes)]])
  ix=np.where(ok & ((d@ext.T)>0).any(axis=1))[0]
  v=d[ix];vv=(v*v).sum(1)
  for c in boxes:
   w=np.array(c)-a;proj=v@w
   ixok=np.where(proj<=0,16*(w@w)>=121,np.where(proj>=vv,16*((v-w)**2).sum(1)>=121,16*(v[:,0]*w[1]-v[:,1]*w[0])**2>=121*vv))
   v=v[ixok];vv=vv[ixok];ix=ix[ixok]
   if not len(ix):break
  for j,u in zip(ix,v):incoming[j].append(u)
def read(f):return csv.DictReader(open(f+'.csv'))
for study in sys.argv[1:]:
 cases=list(read('../v1/manifest' if study=='A' else 'manifest'))
 failures=set();seen=set()
 for r in read(study):
  i=int(r['id']);t=cases[i];g=tuple(json.loads(t['goal']));boxes=json.loads(t['boxes']);n=int(t.get('n',7))
  assert int(t['seed'])==(9100000 if study=='A' else 12000000)+i
  assert all(max(abs(x-u),abs(y-v))>=2 for j,(x,y) in enumerate(boxes) for u,v in boxes[:j])
  assert all(16*((x-a)**2+(y-b)**2)>=121 for x,y in boxes for a,b in [(0,0),g])
  assert bool(int(r['blocked']))==(not all(legal_segment((0,0),g,c) for c in boxes))
  p=json.loads(r['path'])
  if p:validate(list(map(tuple,p)),g,boxes,n)
  elif i not in failures:
   assert not reachable(n,g,boxes)
   failures.add(i)
  seen.add((i,r['code']))
 assert len(seen)==len(cases)*(16 if study=='A' else 2)
 print(study,len(seen),'verified records,',len(failures),'independently confirmed graph failures')
