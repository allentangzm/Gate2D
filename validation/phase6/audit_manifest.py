import csv,json,collections,math
def read(p):return csv.DictReader(open(p))
def key(r):
 return int(r.get('n',7)),tuple(json.loads(r['goal'])),tuple(sorted(map(tuple,json.loads(r.get('centres',r['boxes'])))))
old={key(r) for f in ['../../baseline/main/scenes.csv','../v1/manifest.csv','../../baseline/scaling/scaling_routes.csv'] for r in read(f)}
new=set();counts=collections.Counter()
for i,r in enumerate(read('manifest.csv')):
 n,g,b=key(r)
 assert int(r['id'])==i and int(r['seed'])==12000000+i
 assert 0<g[0]<=2*n-2 and abs(g[1])<n and not (g[0]%2 or g[1]%2)
 assert all(0<=x<=2*n-2 and abs(y)<n for x,y in b)
 assert len(b)==int(r['count'])
 new.add(key(r));counts[n,len(b),r['pattern']]+=1
assert len(new)==10000 and not old&new and len(counts)==80 and set(counts.values())=={125}
print('PASS 10000 unique scenes, 80 cells x 125, zero overlap with main, v1 and S6')
