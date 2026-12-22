from geometry import *
import random,json
rows=[]
for group,seed,X,N in [('square',120410,[8,10,12],100),('transfer',120412,[12],60)]:
 rng=random.Random(seed)
 for x in X:
  for y in range(-4,5,2):
   g=(x,y)
   goals=[maps[k][3][goal(k,g)] for k in grids] if group=='transfer' else [g]
   for _ in range(N):
    while True:
     b=[(rng.uniform(0,12),rng.uniform(-6,6)) for _ in range(2)]
     if max(map(abs,sub(*b)))<1.5:continue
     if min(dist(pt,c) for pt in [O]+goals for c in b)<2.75:continue
     if all(min(gap(O,t,c) for c in b)<2.75 for t in goals):break
    rows.append(dict(id=len(rows),group=group,goal=g,boxes=b))
assert len({tuple(sorted(r['boxes'])) for r in rows})==1800
with open('manifest.json','x') as f:json.dump(rows,f)
