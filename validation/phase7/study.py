import numpy as np,csv,json
from motion import simulate
N=100000
def writer(name,columns):
 f=open(name+'.csv','x')
 w=csv.writer(f);w.writerow(columns.split());return f,w
f,w=writer('single','command unit seed n threshold outside rmse')
for j,(v,u) in enumerate([(120,'cm'),(56.6,'cm'),(45,'deg'),(-45,'deg')]):
 seed=20270107+j
 e=np.random.default_rng(seed).normal(0,3 if j>=2 else .02*v,N)
 w.writerow([v,u,seed,N,5,int((abs(e)>5).sum()),np.sqrt(np.mean(e**2))])
f.close()
f,w=writer('routes','route setup mode turn_sd_deg seed n rmse_cm p95_cm')
for name in ['RL','RS','LL','LS']:
 s=-1 if name[0]=='R' else 1
 d=.566/np.sqrt(2)
 a=np.array([1.2,0]);b=np.array([d,s*d])
 path=np.array([[0,0],a if name[1]=='L' else b,a+b])/.2
 target=np.array([1.6,.4*s])
 assert np.linalg.norm(a+b-target)<.00032
 for aligned in [True,False]:
  for mode,sd in [('reference',i) for i in [0,1,3,6,10]]+[('bias',3),('correlated',3)]:
   seed=20270111
   err,_=simulate(path,[],seed,N,sd,mode,prealigned=aligned)
   z=np.random.default_rng(seed).standard_normal((6,N))
   l=z[:2] if mode!='correlated' else np.sqrt(.75)*z[5]+.5*z[:2]
   heading=z[2]+(not aligned and name[1]=='S')*(sd*z[4]+(mode=='bias'))
   angles=np.deg2rad([heading,heading+sd*z[3]+(mode=='bias')])
   vec=np.diff(path,axis=0)*.2
   pos=((vec[:,0]+1j*vec[:,1])[:,None]*(1+.02*l)*np.exp(1j*angles)).sum(0)
   assert np.allclose(err,100*abs(pos-complex(*(a+b))),atol=1e-10)
   e=100*abs(pos-complex(*target))
   w.writerow([name,'aligned' if aligned else 'plus_x',mode,sd,seed,N,np.sqrt(np.mean(e**2)),np.percentile(e,95)])
f.close()
def read(path):return list(csv.DictReader(open('../phase6/'+path+'.csv')))
cases=read('manifest');routes=[r for r in read('B') if r['mse_cm2']]
assert len(routes)==8976
f,w=writer('stress','mode sd_deg method layouts trials rmse_cm contacts contact_pct')
detail,dw=writer('scene','id method mode sd_deg mse_cm2 contacts')
for mode,sd in [('reference',3),('reference',0),('reference',6),('reference',10),('bias',3),('correlated',3)]:
 memo={};tot={'G':[],'H':[]}
 for r in routes:
  i=int(r['id']);c=cases[i];key=(i,r['path']);m='G' if r['code']=='0010' else 'H'
  if key not in memo:
   e,h=simulate(json.loads(r['path']),json.loads(c['boxes']),int(c['seed']),256,sd,mode)
   memo[key]=float(np.mean(e*e)),int(h.sum())
  v=memo[key]
  if (mode,sd)==('reference',3):assert v==(float(r['mse_cm2']),int(r['contacts']))
  tot[m].append(v);dw.writerow([i,m,mode,sd,*v])
 for m,v in tot.items():
  assert len(v)==4488
  mse,h=np.array(v).sum(0)
  w.writerow([mode,sd,m,len(v),len(v)*256,np.sqrt(mse/len(v)),int(h),100*h/(256*len(v))])
 f.flush()
detail.close();f.close()
