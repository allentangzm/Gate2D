import csv,json,math
from math import exp,radians,sqrt,cos,pi
import numpy as np
from planner import solve,length
from audit import optimal,audit
from motion import simulate
def dot(h,p,q,j,i,r,k):
 return r*(j-r)*p*p+(k*h+r*q)*((i-k)*h+(j-r)*q)
n=0
with open('lattice.csv','x') as f:
 w=csv.writer(f);w.writerow('h p q criterion worst_best_dot'.split())
 for h in range(1,21):
  for p in range(1,21):
   for q in range(-h,1):
    c=p*p+q*(h+q)
    vals=[max(dot(h,p,q,j,i,r,k) for r in range(1,j) for k in range(-3,4)) for i in range(-3,4) for j in range(2,7)]
    assert min(vals)==c
    n+=len(vals);w.writerow([h,p,q,c,min(vals)])
print('targets',n)
with open('order.csv','x') as f:
 w=csv.writer(f);w.writerow('turn_sd_deg first exact_cm simulated_cm se_mse_cm2'.split())
 for sd in (0,1,3,6,10):
  s=exp(-radians(1)**2/2);t=exp(-radians(sd)**2/2)
  ms=[]
  for a,b in [(1.2,.566),(.566,1.2)]:
   mse=(a*a+b*b)*.02**2+2*a*a*(1-s)+2*b*b*(1-s*t)+2*a*b*cos(pi/4)*(1+t-s-s*t)
   ms.append(mse)
   u=np.array([1.2,0]);v=np.array([1,1])*.566/sqrt(2)
   path=np.array([[0,0],u if a>b else v,u+v])/.2
   e=simulate(path,[],25000000,200000,sd,prealigned=True)[0]
   se=(e**2).std(ddof=1)/sqrt(len(e))
   assert abs((e**2).mean()-1e4*mse)<6*se
   w.writerow([sd,a,100*sqrt(mse),np.sqrt((e**2).mean()),se])
  assert math.isclose(ms[1]-ms[0],2*(1.2**2-.566**2)*s*(1-t),abs_tol=1e-14)
def read(f):return list(csv.DictReader(open(f+'.csv')))
old={int(r['id']):r for r in read('../v1/routes') if r['method']=='G'}
records=[]
with open('shortcut.csv','x') as f:
 w=csv.writer(f);w.writerow('id blocked exit checks C_m G_m gap_m excess_pct C_path G_path'.split())
 for i,r in enumerate(read('../v1/manifest')):
  g=tuple(json.loads(r['goal']));b=tuple(map(tuple,json.loads(r['boxes'])))
  opt=optimal(g,b);p,k,c,_,_=solve(g,b,'G');q=solve(g,b,'C')[0]
  assert json.dumps(p)==old[i]['path'] and c==int(old[i]['checks'])
  assert bool(p)==bool(q)==math.isfinite(opt)
  if not p:
   w.writerow([i,1,k,c,'','','','','null','null']);continue
  audit(p,g,b);audit(q,g,b);assert math.isclose(length(q),opt)
  gap=length(p)-opt
  assert -1e-10<=gap<=.4*sqrt(2)+1e-10
  row=[i,int(old[i]['blocked']),k,c,opt,length(p),gap,100*gap/opt,json.dumps(q),json.dumps(p)]
  w.writerow(row)
  if row[1]:records.append(row)
print('solved blocked, longer',len(records),sum(r[6]>1e-10 for r in records))
for j in [6,7]:print(max(records,key=lambda r:r[j]))
