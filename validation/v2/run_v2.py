import numpy as np, csv,json,math,sys
from pathlib import Path
from ablation import solve,length,score
from motion import simulate
from audit import optimal,audit,_far_enough
root=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir()
M='G Pick PickNoSplit PickZero H H0'.split()
old={(r['id'],r['method']):r for r in csv.DictReader(open(root/'../v1/routes.csv'))}
z=np.load(root/'../v1/stats.npz')
C=[];D=[];B=[];A=[];paths=[];errors=[]
with open(out/'routes.csv','x') as f:
 w=csv.writer(f);w.writerow('id method blocked exit checks calls expanded path raw length stops mse_cm2 contacts'.split())
 for i,r in enumerate(csv.DictReader(open(root/'../v1/manifest.csv'))):
  g=tuple(json.loads(r['goal']));b=tuple(map(tuple,json.loads(r['boxes'])))
  assert int(r['seed'])==9100000+i
  ok=math.isfinite(optimal(g,b));blocked=not all(_far_enough((0,0),g,c) for c in b)
  counts=[];metrics=[];routes=[];err=[]
  for m in M:
   p,k,c,a,e,raw=solve(g,b,m)
   assert bool(p)==ok
   if p:audit(p,g,b)
   counts.append(c);routes.append(json.dumps(p))
   if (str(i),m) in old:
    t=old[str(i),m]
    assert [str(c),str(a),str(e),k,json.dumps(p)]==[t[x] for x in 'checks calls expanded exit path'.split()]
   mse=h=''
   if ok and blocked:
    x,y=simulate(p,b,9100000+i,n=256)
    mse=np.mean(x*x);h=int(y.sum())
    if m in ('G','Pick','H','H0'):
     j=['G','Pick','H','H0'].index(m)+3
     assert np.array_equal(x,z['errors'][len(A),j]) and h==round(z['data'][len(A),j,3]*2.56)
    metrics.append([mse,length(p),len(p)-2,h/2.56,score(raw)*1e4,score(p)*1e4,int(raw!=p)])
    err.append(x)
   w.writerow([i,m,int(blocked),k,c,a,e,json.dumps(p),json.dumps(raw),length(p) if p else '',len(p)-2 if p else '',mse,h])
  if blocked:
   B.append(i//100);C.append(counts)
   if ok:
    A.append(i//100);D.append(metrics);paths.append(routes);errors.append(err)
assert (i,len(B),len(A))==(1499,654,627)
C=np.array(C);D=np.array(D);paths=np.array(paths)
rng=np.random.default_rng(20270104)
def weights(groups):
 return sum((np.array([np.bincount(row,minlength=len(groups)) for row in rng.choice(ix,(2000,len(ix)))],dtype=float) for ix in [np.flatnonzero(np.array(groups)==j) for j in range(15)]))
W=weights(B);V=weights(A)
def ci(x):return np.percentile(x,[2.5,97.5],axis=0).T
avg=D.mean(0);avg[:,0]=np.sqrt(avg[:,0]);avg[:,4:6]=np.sqrt(avg[:,4:6])
with open(out/'means.csv','x') as f:
 w=csv.writer(f);w.writerow('method checks rmse_cm m stops contact_pct raw_pred_cm merged_pred_cm merged_cases p95_cm contacts'.split())
 for m,c,v,q,h in zip(M,C.sum(0),avg,np.percentile(errors,95,axis=(0,2)),D.sum(0)):
  w.writerow([m,c,*v[:6],round(h[6]),q,round(h[3]*2.56)])
boot=V@D[:,:,0]/627
with open(out/'effects.csv','x') as f:
 w=csv.writer(f);w.writerow('method changed delta_checks_per_scene lo hi delta_rmse_cm lo_cm hi_cm'.split())
 for j in range(1,6):
  x=C[:,j]-C[:,j-1]
  w.writerow([M[j],sum(paths[:,j]!=paths[:,j-1]),x.mean(),*ci(W@x/654),avg[j,0]-avg[j-1,0],*ci(np.sqrt(boot[:,j])-np.sqrt(boot[:,j-1]))])
print('PASS',ci(100*(1-(W@C[:,0])/(W@z['checks'][:,2]))),ci(np.sqrt(boot[:,4])-np.sqrt(boot[:,0])))
