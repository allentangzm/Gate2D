"""Independent analysis of archived measurements and the nominal one-box problem, in cm."""
import math,csv,json
from pathlib import Path
from fractions import Fraction
def load(p):
 with open(p) as f:
  return list(csv.DictReader(f))
def seg2(a,b,c):
 dx=b[0]-a[0];dy=b[1]-a[1]
 x=c[0]-a[0];y=c[1]-a[1]
 d=dx*dx+dy*dy
 t=x*dx+y*dy
 if t<=0:return x*x+y*y
 if t>=d:return (x-dx)**2+(y-dy)**2
 return Fraction((x*dy-y*dx)**2,d)
def metric(p,obs):
 x,y=p
 dot=x*(240-x)+y*(40-y)
 if dot<=0:return None
 r2=min(seg2(s,p,c) for s in [(0,0),(240,40)] for c in obs)
 if r2<55**2:return None
 cross=240*y-40*x
 return Fraction(abs(cross),dot),math.hypot(x,y)+math.hypot(240-x,40-y),math.sqrt(r2)-55,cross>0
def allpts(obs):
 rv={}
 for x in range(1,240):
  for y in range(-120,121):
   p=x,y
   m=metric(p,obs)
   if m:rv[p]=m
 return rv
def solve():
 b=allpts([(120,20)]);c=allpts([(80,60),(160,-20)])
 assert len(b)==7986 and not c
 best=min(m[0] for m in b.values())
 opt=[p for p,m in b.items() if m[0]==best]
 assert set(opt)=={(110,81),(130,-41)}
 assert b[128,102][-1] and b[110,81][-1] and not b[130,-41][-1]
 print('Layout B and C',len(b),len(c),'minimum angle ties',opt)
 for p in [(128,102),*opt]:
  phi,L,extra,upper=b[p]
  print(p, 'turn (deg)',math.degrees(math.atan(phi)),'length (cm)',L,'extra radius (cm)',extra,'positive side',upper)
 return b
if __name__=='__main__':
 b=solve()
 f=Path('../v4/data/endpoints.csv')
 if f.exists():
  endpoints=load(f)
  keep=[r for r in endpoints if r['selection']=='original']
  assert len(keep)==20 and len(endpoints)==21
  pts=[(r['id'],float(r['x_cm'])-240,float(r['y_cm'])-40) for r in keep]
  print('Video observations',len(pts),'left',sum(y>0 for _,x,y in pts),'RMSE',math.sqrt(sum(x*x+y*y for _,x,y in pts)/len(pts)))
  print('Median P66 group',[(a,math.hypot(x,y)) for a,x,y in pts if a in ('P62','P64','P66')])
  print('P65 recheck',next(t for t in keep if t['id']=='P65')['recheck_x'] or 'missing')
  obs=load('../v6_speed/results/summary.csv')
  for name,N,a,b in [('new',1280,'V6','H20Tree'),('graph',160,'V6-Lazy','H20Tree-Lazy')]:
   m={r['method']:float(r['mean_us']) for r in obs if r['dataset']==name and int(r['N'])==N and r['subset']=='all'}
   print(name,'baseline',m[b],'V6',m[a],'ratio',m[b]/m[a],'saved %',100*(1-m[a]/m[b]))
if __name__=='__main__':
 candidates=allpts([(120,20)])
 for delta in (0,1,3,5):
  allowed=[(v[0],p,v) for p,v in candidates.items() if v[2]>=delta]
  a,p,v=min(t for t in allowed if t[-1][-1])
  assert a==min(t[0] for t in allowed)
  print('Radius (cm)',55+delta,'feasible bends',len(allowed),'best turn (degrees)',math.degrees(math.atan(a)),'matching side',p,'length (m)',v[1]/100,'extra to original disk (cm)',v[2])
