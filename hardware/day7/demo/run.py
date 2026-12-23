from geometry import *
from empirical import walk
import csv,json,random,time,statistics,math,heapq,itertools
from functools import lru_cache
from pathlib import Path
@lru_cache(None)
def setup(k,g):
 nodes=maps[k][3];last=goal(k,g)
 pos={a:v for a,v in nodes.items() if 0<a[0]<last[0] or a in (last,O)}
 ahead={a:[b for b in pos if a[0]<b[0]<last[0]] for a in pos}
 return last,pos,ahead
def ok(u,v,m):
 return dot(u,v)>1e-9+math.sin(math.radians(m))*math.hypot(*u)*math.hypot(*v)
def solve(k,g,b,idx,rule,m):
 last,pos,ahead=setup(k,g)
 cache={}
 def clear(a,z):
  if (a,z) not in cache:cache[a,z]=all(gap(pos[a],pos[z],c)>=2.75 for c in b)
  return cache[a,z]
 def opts(a,state):
  pool=ahead[a]
  if not pool or rule=='Direct':return []
  if rule=='ADP':
   A=last[1]-a[1]
   if A==0:return []
   d=1 if A>0 else -1
   return list(dict.fromkeys(t for t in [(last[0]-1,last[1]-d),(a[0]+1,a[1]+d)] if t in pos))
  if rule=='Random':return random.Random(121000000+100000*idx+state).sample(pool,min(2,len(pool)))
  mid=tuple((v+w)/2 for v,w in zip(pos[a],pos[last]))
  return sorted(pool,key=lambda p:(dist(pos[p],mid),p))[:2 if rule=='Midpoint' else None]
 def done(path,kind):
  out=[]
  for p in path:
   if len(out)>1:
    u=sub(out[-1],out[-2]);v=sub(pos[p],out[-1])
    if abs(u[0]*v[1]-u[1]*v[0])<1e-9:out.pop()
   out.append(pos[p])
  return tuple(out),kind,len(cache)
 serial=itertools.count()
 Q=[(0,0,next(serial),[O],(1,0))]
 best={}
 while Q:
  _,cost,state,path,d=heapq.heappop(Q);a=path[-1]
  if cost>best.get((a,d),cost):continue
  if a==last:return done(path,'goal')
  if ok(d,sub(pos[last],pos[a]),m) and clear(a,last):return done(path+[last],'direct')
  for p in opts(a,state):
   u=sub(pos[p],pos[a]);v=sub(pos[last],pos[p])
   if ok(d,u,m) and ok(u,v,m) and clear(a,p) and clear(p,last):
    return done(path+[p,last],'start' if a==O else 'inner')
  for p in ahead[a]+[last]:
   v=sub(pos[p],pos[a]);new=cost+math.hypot(*v)
   if ok(d,v,m) and new<best.get((p,v),math.inf) and clear(a,p):
    best[p,v]=new
    heapq.heappush(Q,(new+dist(pos[p],pos[last]),new,next(serial),path+[p],v))
 return done([],'failed')
def verify(k,g,b,m,path):
 # Independent topological reachability, angles via atan2 and projected area.
 last,pos,_=setup(k,g)
 def legal(d,v):return abs(math.degrees(math.atan2(d[0]*v[1]-d[1]*v[0],dot(d,v))))<90-m-1e-8
 def clear(a,z):
  u=sub(z,a)
  for c in b:
   w=sub(c,a)
   if dot(u,w)<=0:d=dist(a,c)
   elif dot(u,sub(c,z))>=0:d=dist(z,c)
   else:d=abs(u[0]*w[1]-u[1]*w[0])/math.hypot(*u)
   if d<2.75:return False
  return True
 if path:
  assert path[0]==O and path[-1]==pos[last]
  d=(1,0)
  for a,z in zip(path,path[1:]):
   v=sub(z,a)
   assert v[0]>0 and legal(d,v) and clear(a,z)
   d=v
 incoming={O:[(1,0)]}
 for z in sorted(pos.values()):
  if z==O:continue
  vs=[]
  for a,ds in incoming.items():
   if z[0]<=a[0]:continue
   v=sub(z,a)
   if clear(a,z) and any(legal(d,v) for d in ds):vs.append(v)
  if vs:incoming[z]=vs
 assert (pos[last] in incoming)==bool(path),(k,g,m,path)
def run():
 rows=json.loads(Path('manifest.json').read_text())
 with open('routes.csv','x') as f:
  w=csv.writer(f);w.writerow('id grid rule margin checks start exit ms length_m mse_cm2 rect_hits path'.split())
  for r in rows:
   idx=r['id'];b=r['boxes'];g=tuple(r['goal']);sim={}
   if idx%100==0:print(idx,flush=True)
   conf=[('Square',a,0) for a in ['Direct','Random','Midpoint','ADP','Exhaustive']]+[('Square','ADP',m) for m in (5,10,15)] if idx<1500 else [(k,a,0) for k in grids for a in ('ADP','Exhaustive')]
   times={c:[] for c in conf};results={}
   for k,_,_ in conf:setup(k,g)
   for rep in range(3):
    j=(idx+rep)%len(conf)
    for c in conf[j:]+conf[:j]:
     k,rule,m=c
     t=time.perf_counter_ns();out=solve(k,g,b,idx,rule,m)
     times[c].append((time.perf_counter_ns()-t)/1e6)
     assert results.setdefault(c,out)==out
   for c in conf:
    k,rule,m=c;p,kind,checks=results[c]
    verify(k,g,b,m,p)
    if p and p not in sim:
     _,err,_,hit=walk(p,b,122000000+idx)
     sim[p]=(sum(dist(a,z) for a,z in zip(p,p[1:]))*.2,float((err**2).mean()),int(hit.sum()))
    w.writerow([idx,*c,checks,int(kind=='start'),kind,statistics.median(times[c]),*sim.get(p,('','','')),json.dumps(p)])
if __name__=='__main__':run()
