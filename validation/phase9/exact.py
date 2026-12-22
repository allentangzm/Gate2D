"""Exact endpoint MSE for independent multiplicative distance and accumulated Gaussian heading noise."""
import csv,json,math,numpy as np
from planner import score
def exact(p,sd):
 v=np.diff(np.asarray(p),axis=0)*.2
 # Use integer directions to detect collinearity.
 w=np.diff(np.asarray(p),axis=0)
 u=np.vstack(([1,0],w[:-1]))
 turns=np.cumsum(u[:,0]*w[:,1]!=u[:,1]*w[:,0])
 var=math.radians(1)**2+turns*math.radians(sd)**2
 means=np.exp(-var/2)
 kernel=np.exp(-np.abs(var[:,None]-var)/2)-means[:,None]-means+1
 gram=v@v.T
 return 1e4*((kernel*gram).sum()+.02**2*np.trace(gram))
def read(f):return csv.DictReader(open(f+'.csv'))
r={(int(t['id']),t['method']):json.loads(t['path']) for t in read('../v1/routes') if t['mse_cm2'] and t['method'] in ['H','H0']}
for sd in [3]:
 d=[(exact(r[i,'H0'],sd)-exact(p,sd),i) for (i,m),p in r.items() if m=='H']
 print('H0 higher exact MSE than H',sum(v>1e-8 for v,i in d),max(d))
paths={(int(t['id']),'G' if t['code']=='0010' else 'H'):json.loads(t['path']) for t in read('../phase6/B') if t['mse_cm2']}
with open('exact.csv','x') as f:
 wr=csv.writer(f);wr.writerow('sd method n first_order_cm exact_cm simulated_cm'.split())
 for sd in [0,3,6,10]:
  for m in 'GH':
   rows=[t for t in read('../phase7/scene') if t['mode']=='reference' and int(t['sd_deg'])==sd and t['method']==m]
   assert len(rows)==4488
   ps=[paths[int(t['id']),m] for t in rows]
   wr.writerow([sd,m,len(rows),100*np.sqrt(np.mean([score(p,sd) for p in ps])),np.sqrt(np.mean([exact(p,sd) for p in ps])),np.sqrt(np.mean([float(t['mse_cm2']) for t in rows]))])
