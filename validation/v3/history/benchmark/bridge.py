from pathlib import Path
import sys,csv,collections
v=Path(__file__).resolve().parent
sys.path.insert(0,str(v))
from planner import candidates,delta,dot,NODES,S,clearance
from scenarios import scenes
n=straight=0
for a in NODES:
 for g in NODES:
  x,y=delta(a,g)
  if x<4:continue
  u=(2,2*((y>0)-(y<0)))
  w=delta(u,(x,y))
  assert dot(u,w)>0
  expected={(a[0]+i,a[1]+j) for i,j in (u,w)}
  if not y:
   assert not candidates(a,g,False)
   straight+=1
  else:
   assert set(candidates(a,g,False))==expected and expected<=set(NODES)
   n+=1
print('nonaxial matches and axial skips',n,straight)
with open(v/'55.csv') as f:
 r={(a['id'],a['method']):a for a in csv.DictReader(f) if a['blocked']=='1' and a['method'] in ('G','D+')}
count=collections.Counter()
for i,g,b in scenes():
 if (i,'G') not in r:continue
 pts=candidates(S,g,False)
 good=[p for p in pts if all(min(clearance(S,p,c),clearance(p,g,c))>=0.55 for c in b)]
 if good:count["late_only" if len(good)==1 and good[0]==pts[0] else "early_only" if len(good)==1 else "both"]+=1
 row=r[i,'G']
 assert bool(good)==(row['search']=='0')
 count['accepted' if good else 'blocked candidates' if pts else 'axial']+=1
 if not good and row['solved']=='1':count['fallback solved']+=1
print(count)
for m in ('D+','G'):
 a=[int(t['checks']) for (i,k),t in r.items() if k==m]
 print(m,len(a),sum(a),sum(a)/len(a))
