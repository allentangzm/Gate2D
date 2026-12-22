from design import read,setup
from empirical import rect
import numpy as np,csv,json
from pathlib import Path
plan=json.loads(Path('new_plan.json').read_text())
cases=read('new_cases.csv')
rows=read('trials.csv')
pred={t['key']:t for t in read('prediction.csv') if t['key']}
assert len(rows)==10*len(plan) and len(cases)==50
results={}
for k,t in plan.items():
 group=[r for r in rows if r['case']==k]
 assert len(group)==10
 data=[]
 for j,r in enumerate(group):
  seed=int(r['seed']);assert seed==28000000+t['id']*10+j
  assert np.allclose(setup(seed),[float(r[x]) for x in ('mu','x0','y0','yaw0_deg')])
  with np.load(f'traces/{k}_{seed}.npz') as file:
   q=file['q'];y=int(file['touch'].any());fall=int(file['fall'].any())
  assert y==int(r['hit']) and fall==int(r['fall'])
  assert len(q)==min(7500,sum(a[2]*5 for a in t['seq']))
  assert np.isclose(float(r['error_cm']),np.linalg.norm(q[-1,:2]-t['goal'])*100)
  w,x,b,z=q[:,3:7].T
  angle=np.arctan2(2*(w*z+x*b),1-2*(b*b+z*z))
  rec=any(rect(q[:,0]+1j*q[:,1],angle,c).any() for c in t['boxes'])
  center=any((np.linalg.norm(q[:,:2]-c,axis=1)<=.265).any() for c in t['boxes'])
  assert center==bool(int(r['proxy']))
  data.append([y,int(center),int(rec),float(r['error_cm'])**2,fall,int(r['timeout']),*( (float(pred[k][s])-y)**2 for s in ['center_p','rect_p'])])
 results[k]=np.array(data)
d=np.vstack(list(results.values()))
print('unique routes, trials, hits, falls, timeouts',len(plan),len(d),d[:,[0,4,5]].sum(0))
print('Brier',d[:,6:].mean(0))
with open('diagnostic.csv','x') as f:
 w=csv.writer(f);w.writerow('proxy TP FN FP TN Brier'.split())
 for j,name in enumerate(['center','rectangle'],1):
  counts=[sum((d[:,0]==a)&(d[:,j]==b)) for a,b in [(1,1),(1,0),(0,1),(0,0)]]
  w.writerow([name,*counts,d[:,j+5].mean()])
keep=[r for r in cases if r['G']]
print('available',len(keep),'switches',sum(t['Center']!=t['Rectangle'] for t in keep))
def summary(r,m):
 x=results[r[m]]
 return [100*x[:,0].mean(),x[:,3].mean(),float(pred[r[m]]['length_m']),x[:,4].sum(),x[:,5].sum()]
with open('comparison.csv','x') as f:
 w=csv.writer(f);w.writerow('method layouts trials hits hit_pct rmse_cm length_m falls timeouts'.split())
 for m in ['G','H','Wide','Center','Rectangle']:
  x=np.array([summary(r,m) for r in keep if r[m]])
  w.writerow([m,len(x),len(x)*10,round(x[:,0].sum()/10),x[:,0].mean(),np.sqrt(x[:,1].mean()),x[:,2].mean(),*x[:,3:].sum(0)])
arr=np.array([[summary(r,m)[:3] for m in ['Center','Rectangle']] for r in keep])
rng=np.random.default_rng(20261227)
g=np.array([int(r['id'])//10 for r in keep])
ix=np.hstack([rng.choice(a,(2000,len(a))) for a in [np.where(g==i)[0] for i in np.unique(g)]])
s=np.concatenate([arr.mean(0)[None],arr[ix].mean(1)])
s[:,:,1]=np.sqrt(s[:,:,1])
diff=s[:,1]-s[:,0]
with open('intervals.csv','x') as f:
 w=csv.writer(f);w.writerow('Rectangle_minus_Center estimate lower upper'.split())
 for i,name in enumerate(['contact_pp','rmse_cm','length_m']):
  w.writerow([name,diff[0,i],*np.percentile(diff[1:,i],[2.5,97.5])])
with open('changes.csv','x') as f:
 w=csv.writer(f);w.writerow('id Center Rectangle center_hits rect_hits'.split())
 for r in keep:
  if r['Center']!=r['Rectangle']:w.writerow([r['id'],r['Center'],r['Rectangle'],*[int(results[r[m]][:,0].sum()) for m in ('Center','Rectangle')]])
