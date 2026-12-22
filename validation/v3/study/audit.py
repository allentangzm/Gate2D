from geometry import *
from design import commands,read
from empirical import walk
from pathlib import Path
import math,json,numpy as np,random
rows=read('routes.csv')
cases=json.load(open('manifest.json'))
seen=set();fails=0
for r in rows:
 i=int(r['id']);k=r['grid'];p=json.loads(r['path']);b=cases[i]['boxes'];g=cases[i]['goal']
 if not p:
  fails+=1
  assert r['exit']=='failed' and r['length_m']==r['rect_hits']==r['mse_cm2']==''
  continue
 key=i,r['path']
 if key in seen:continue
 seen.add(key)
 d=0.;path=iter(commands(p))
 for u,v in zip(p,p[1:]):
  a=math.degrees(math.atan2(v[1]-u[1],v[0]-u[0]))
  kind,x=next(path)
  if kind=='turn':
   d+=x;kind,x=next(path)
  assert kind=='walk' and abs(a-d)<1e-7
  assert math.dist([u[0]+5*x*math.cos(math.radians(d)),u[1]+5*x*math.sin(math.radians(d))],v)<1e-7
 assert abs(sum(dist(a,z) for a,z in zip(p,p[1:]))*.2-float(r['length_m']))<1e-8
assert len(seen)==5733
print('Verified segment headings and lengths for',len(seen),'unique scene-paths. Failed method rows',fails)
# Exact expectation over all unordered random first pairs, conditional on each layout.
expect=[]
for rec in cases[:1500]:
 if rec['goal'][1]==0:continue
 g=rec['goal'];b=rec['boxes']
 pts=[v for v in maps['Square'][3].values() if 0<v[0]<g[0]]
 good=sum(dot(v,sub(g,v))>0 and all(min(gap(O,v,c),gap(v,g,c))>=2.75 for c in b) for v in pts)
 n=len(pts);expect.append(1-(n-good)*(n-good-1)/n/(n-1))
assert len(expect)==1200
print('Post hoc exact expected random start hits',sum(expect),'out of',len(expect))
print('Cross-check with original recorded Go1 trial tables')
for t in read('../history/scores.csv'):
 rr=[r for r in read('../history/routes100.csv') if r['case']==t['case']]
 assert len(rr)==20 and np.isclose(np.mean([float(r['error_cm'])**2 for r in rr]),float(t['MuJoCo_cm'])**2)
 assert sum(int(r['hit']) for r in rr)==int(t['physical_model_hits'])
print('PASS 5 routes x 20 recorded outcomes')
