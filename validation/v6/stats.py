from check import *
import statistics as st,numpy as np
from collections import defaultdict
D=defaultdict(list)
def a(rows,k):return np.array([float(r[k]) for r in rows])
def arr(rows,k):
 if k=='stretch':return a(rows,'length')/a(rows,'w')/np.hypot(1,a(rows,'g'))
 return a(rows,k)
for tag in ['fresh','replay']:
 for r in read(tag):D[r['grid'],int(r['n']),r['method']].append(r)
with open('summary.csv','w') as f:
 w=csv.writer(f);w.writerow('grid B method group total solved mean_us median_us p95_us turn_deg stretch avg_tests avg_layers p95_layers max_layers avg_points avg_forced restarts'.split())
 for (grid,n,m),r in D.items():
  for W in ['all','2.4','12','6']:
   u=[v for v in r if W=='all' or v['w']==W]
   if not u:continue
   t=a(u,'us');s=[x for x in u if float(x['x'])>0];l=a(u,'layers')
   w.writerow([grid,n,m,W,len(u),len(s),*[round(x,6) for x in [t.mean(),np.median(t),np.percentile(t,95),a(s,'turn').mean(),arr(s,'stretch').mean(),a(u,'tests').mean(),l.mean(),np.percentile(l,95),l.max(),a(u,'points').mean(),a(u,'forced').mean(),a(u,'restart').sum()]]])
with open('paired.csv','w')as f:
 w=csv.writer(f);w.writerow('grid B method ref metric delta_pct lo hi'.split())
 for n in [1280,1024]:
  size=20 if n==1280 else 40
  rng=np.random.default_rng(20270122)
  ix=np.concatenate([rng.integers(i,i+size,(2000,size)) for i in range(0,360 if n==1280 else 480,size)],axis=1)
  for m,b in [('LayerFirst','HaltonFirst'),('LayerFirst','DyadicFirst'),('LayerAngle','TreeAngle'),('LayerAngle','HaltonFirst'),('LayerLength','TreeLength'),('PaperAngle','LayerAngle'),('LayerAngle','ClosureAngle'),('ClosureAngle','RowAngle'),('LayerLength','HaltonFirst')]:
   x,y=[D['square',n,t] for t in (m,b)]
   assert np.array_equal(a(x,'id'),a(y,'id'))
   for k in ['us','stretch','turn','tests']:
    u,v=arr(x,k),arr(y,k)
    if k in ('stretch','turn'):u[u<0]=0;v[v<0]=0
    z=100*(u[ix].sum(1)/v[ix].sum(1)-1)
    w.writerow(['square',n,m,b,k,*[round(l,4) for l in [100*(u.sum()/v.sum()-1),*np.percentile(z,[2.5,97.5])]]])
for n in [80,320,1280,1024]:
 for grid in bases:
  if (grid,n,'LayerAngle') not in D:continue
  h,q=bases[grid];theta=math.degrees(math.atan2(h,1+q*(h+q)))
  t=a(D[grid,n,'LayerAngle'],'turn');other=a(D[grid,n,'LayerLength'],'turn')
  print(n,grid,'angle',round(theta,2),'solved',sum(t>=0),'over',sum(t>theta+1e-7),'different',sum(abs(other-t)>1e-7),'max loss',round(max(other-t),4))
