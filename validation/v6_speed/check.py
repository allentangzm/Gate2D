from pathlib import Path
import csv,math
from collections import defaultdict,Counter
def rows(f):
 with open(f) as src:yield from csv.DictReader(src)
def scenes(f):
 out=[]
 for l in open('input/'+f+'.txt'):
  W,g,m,*o=map(float,l.split());assert len(o)==2*m
  out.append((W,g,list(zip(o[::2],o[1::2]))))
 return out
def check(pts,s,n):
 w,g,b=s
 assert pts[0]==(0,0) and pts[-1]==(n,n*g)
 assert all(0<=x<=n and abs(y)<=n/2 and x==int(x) and y==int(y) for x,y in pts)
 last=(1,0);legal=True;length=0
 for (x,y),(u,v) in zip(pts,pts[1:]):
  a,c=u-x,v-y;d=a*a+c*c;assert d>0
  length+=math.sqrt(d)
  if a<=0 or last[0]*a+last[1]*c<=0:legal=False
  last=a,c
  for i,j in b:
   X=i*n-x;Y=j*n-y;t=min(1.,max(0.,(X*a+Y*c)/d))
   assert math.hypot(X-a*t,Y-c*t)>=.55*n/w-1e-9
 return length*w/n,legal
if __name__=='__main__':
 sets={k:scenes(k) for k in ['new','scenes','historical']}
 truth={}
 for tag,file in [('new','results/scan.csv'),('scenes','input/oracle.csv'),('historical','input/oldoracle.csv')]:
  for row in rows(file):
   if row['grid']=='square':
    truth[tag,int(row['n']),int(row['id'])]=int(row['count']),float(row['turn']),float(row['length'])
 found=Counter();allkeys=set();miss=Counter();records={}
 for r in rows('results/queries.csv'):
  dataset,n,i,k=r['set'],int(r['n']),int(r['id']),r['method']
  scene=sets[dataset][i];w,g,_=scene
  assert w==float(r['w']) and g==float(r['g'])
  key=(dataset,n,i,k);assert key not in allkeys
  allkeys.add(key)
  count,phi,L=truth[dataset,n,i]
  x,y=float(r['x']),float(r['y'])
  if k!='H20only':assert (x>0)==bool(count),(key,count,x)
  elif count>0 and x<0:miss[dataset,n]+=1
  records[key]=(x,y)
  if x<=0:continue
  found[dataset,n]+=1
  assert count>0
  length,legal=check([(0,0),(x,y),(n,g*n)],scene,n)
  assert legal and abs(length-float(r['length']))<1e-7
  angle=math.degrees(abs(math.atan2(y,x)-math.atan2(n*g-y,n-x)))
  assert angle<90 and abs(angle-float(r['turn']))<1e-7
  if k.endswith('Angle'):assert abs(angle-phi)<1e-7
  if k.endswith('Length'):assert abs(length-L)<1e-7
 assert len(allkeys)==66000
 print('One-bend checks:',len(allkeys),'rows,',sum(found.values()),'feasible outputs checked. All complete methods agree with enumeration. Halton-only misses:',miss,flush=True)
 for r in rows('results/rounds.csv'):
  z=[records['new',1280,i,r['method']] for i in range(720)]
  assert int(r['solved'])==160*sum(x>0 for x,y in z)
  assert float(r['checksum'])==160*sum(x+y for x,y in z)
 assert sum(1 for _ in rows('results/rounds.csv'))==187
 print('Batch checksums and solved counts match all 187 timing rows.',flush=True)
 graph={(int(r['id']),r['method']):r for r in rows('results/graph.csv')}
 seen=set();success=0
 for line in open('results/paths.txt'):
  idx,k,*z=line.split();i=int(idx)
  assert (i,k) not in seen;seen.add((i,k))
  pts=list(zip(map(int,z[::2]),map(int,z[1::2])))
  r=graph[i,k];assert bool(pts)==bool(float(r['length']))
  if k.endswith('-Lazy'):
   mode={'H20':'H20only','H20Tree':'H20Tree','V6':'V6','H4V6':'H4V6','OpenMix':'OpenMix','V6Angle':'V6Angle','V6Length':'V6Length'}[k.split('-')[0]]
   p=records['new',160,i,mode]
   assert (p[0]>0)==bool(int(r['early']))
   if p[0]>0:assert pts[1]==p
   else:assert r['length']==graph[i,'Lazy']['length']
  if not pts:continue
  success+=1
  length,legal=check(pts,sets['new'][i],160)
  assert abs(length-float(r['length']))<1e-7 and legal==int(r['legal'])
 for i in range(720):
  assert abs(float(graph[i,'Astar']['length'])-float(graph[i,'Dijkstra']['length']))<1e-7
 assert len(seen)==len(graph)==8640
 print('Graph and hybrid checks:',len(seen),'rows,',success,'valid paths. A* and Dijkstra matched in length on every scene.')
