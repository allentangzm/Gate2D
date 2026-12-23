import csv,math,collections
from pathlib import Path
bases={'square':(1,0),'fine':(.5,0),'oblique':(1.25,-.5),'critical':(2,-1),'negative':(2.5,-1.25)}
def read(f):
 with open(f+'.csv') as src:return list(csv.DictReader(src))
def key(r):return int(r['id']),r['grid'],int(r['n'])
def validate(tag,scene,oracle):
 s=[list(map(float,l.split())) for l in open(scene+'.txt')]
 ref={key(r):r for r in read(oracle)}
 a=read(tag)
 assert len(ref)==(5400 if tag=='fresh' else 480)
 assert len(a)==len(ref)*10
 counts=collections.Counter();seen=set()
 for r in a:
  i,b,n=k=key(r);m=r['method'];assert (k,m) not in seen;seen.add((k,m))
  w,g,num,*obs=s[i]
  x,y=float(r['x']),float(r['y'])
  truth=ref[k]
  if (x>0)!=(int(truth['count'])>0):print('feasibility',r,truth);raise AssertionError()
  if x<0:continue
  counts[m]+=1
  h,q=bases[b]
  assert 0<x<n and int(x)==x and (y-q*x)/h==round((y-q*x)/h) and abs(y)<=n/2
  angle=math.degrees(abs(math.atan2(y,x)-math.atan2(g*n-y,n-x)))
  assert angle<90-1e-10 and abs(angle-float(r['turn']))<1e-7
  l=(math.hypot(x,y)+math.hypot(n-x,g*n-y))*w/n
  assert abs(l-float(r['length']))<1e-7
  if m.endswith('Angle'): assert abs(angle-float(truth['turn']))<1e-7,(truth,r)
  if m.endswith('Length'): assert abs(l-float(truth['length']))<1e-7,(truth,r)
  for a0,b0 in [(0,0),(1,g)]:
   dx=x/n-a0;dy=y/n-b0
   for u,v in zip(obs[::2],obs[1::2]):
    t=max(0,min(1,((u-a0)*dx+(v-b0)*dy)/(dx*dx+dy*dy)))
    assert math.hypot(a0+t*dx-u,b0+t*dy-v)*w>=.55-1e-11
 print(tag,len(a),'rows',len(ref),'problems',sum(counts.values()),'validated paths',counts)
 if tag=='replay':
  old={(int(r['id']),r['method']):r for r in read('historical')}
  for m,k in [('HaltonFirst','Halton'),('DyadicFirst','Dyadic')]:
   rs=[r for r in a if r['method']==m]
   print(m,'identical historic bends',sum(all(float(r[j])==float(old[int(r['id']),k][j]) for j in ['x','y'])for r in rs))
if __name__=='__main__':
 validate('fresh','scenes','oracle')
 validate('replay','historical','oldoracle')
