from scenarios import *
import csv,json
old={(tuple(json.loads(r['goal'])),tuple(sorted(map(tuple,json.loads(r['boxes']))))) for r in csv.DictReader(open('../../baseline/main/scenes.csv'))}
assert len(old)==4315
rng=Random(20270103)
seen=set()
with open('manifest.csv','x') as f:
 w=csv.writer(f)
 w.writerow(['id','goal','boxes','seed'])
 for g in GOALS:
  pts=[p for p in CENTRES if min(dist(p,g),dist(p,(0,0)))>=2.75]
  pairs=[(a,b) for a,b in combinations(pts,2) if max(abs(x-y) for x,y in zip(a,b))>=1.5 and (g,(a,b)) not in old]
  for b in rng.sample(pairs,100):
   i=len(seen)
   seen.add((g,b))
   w.writerow([i,json.dumps(g),json.dumps(b),9100000+i])
assert len(seen)==1500 and not seen&old
