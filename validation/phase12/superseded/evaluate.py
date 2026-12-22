from geometry import *
from empirical import angle_sd,response
from design import read
import json,math,csv,numpy as np
from pathlib import Path
def write(file,keys,items):
 with open(file+'.csv','x') as f:
  w=csv.writer(f);w.writerow(keys.split());w.writerows(items)
cases=json.load(open('manifest.json'));r=read('routes.csv')
assert len(r)==15600
out={}
for a in r:
 i=int(a['id']);key=(a['grid'],a['rule'],int(a['margin']))
 assert i not in out.setdefault(key,{})
 out[key][i]=a
assert len({(a['id'],a['path']) for a in r if a['length_m']})>0
print('unique solved paths by scene',len({(a['id'],a['path']) for a in r if a['length_m']}))
summary=[];ints=[]
rng=np.random.default_rng(120411)
def groups(label,keys,ids):
 rows=[[out[c][i] for i in ids] for c in keys]
 val=lambda attr:np.array([[float(a[attr] or 'nan') for a in line] for line in rows])
 start=val('start');checks=val('checks');length=val('length_m')
 solved=np.isfinite(length);common=solved.all(axis=0)
 if label in ('nonaxial','axial','pooled'):
  assert np.all(start<=start[-1]) and (solved==solved[0]).all()
  assert np.all(start[0]==0)
  assert np.all(start[3]<=start[4])
 for j,c in enumerate(keys):
  summary.append([label,*c,len(ids),int(start[j].sum()),int(solved[j].sum()),int(common.sum()),checks[j].mean(),val('ms')[j].mean(),length[j,common].mean(),np.sqrt(val('mse_cm2')[j,common].mean()),val('rect_hits')[j,common].mean()])
 if label=='nonaxial':
  ix=np.hstack([rng.choice(np.arange(i,i+100),(2000,100)) for i in range(0,len(ids),100)])
  for j in [1,2,0]:
   for name,d in [('start_pp',100*(start[3]-start[j])),('checks',checks[3]-checks[j])]:
    ints.append([keys[j][1],name,d.mean(),*np.percentile(d[ix].mean(axis=1),[2.5,97.5])])
keys=[('Square',m,0) for m in ('Direct','Random','Midpoint','ADP','Exhaustive')]
for label in ('nonaxial','axial','pooled'):
 groups(label,keys,[i for i in range(1500) if label=='pooled' or bool(cases[i]['goal'][1])==(label=='nonaxial')])
groups('margin',[('Square','ADP',m) for m in (0,5,10,15)],range(1500))
groups('transfer',[(k,m,0) for k in grids for m in ('ADP','Exhaustive')],range(1500,1800))
write('summary','sample grid method margin_deg layouts start_hits solved shared checks mean_ms length_m rmse_cm rect_pct',summary)
write('intervals','ADP_minus metric estimate lower upper',ints)
empty=[]
for k,(s,h,q,nodes) in maps.items():
 margin=s*s+q*(h+q)
 witness=max(dot((s,q+i*h),(s,q+(1-i)*h)) for i in range(-30,31))
 assert abs(witness-margin)<1e-8
 eligible=success=best=0
 for (B,A),d in nodes.items():
  if B<2:continue
  eligible+=1
  u=nodes[1,(A>0)-(A<0)]
  valid=lambda u:dot(u,sub(d,u))>1e-9
  success+=valid(u)
  best+=any(valid(z) for (b,a),z in nodes.items() if 0<b<B)
 snaps=[.2*dist((12,y),nodes[goal(k,(12,y))]) for y in range(-4,5,2)]
 empty.append([k,len(nodes),s*.2,h*.2,q*.2,round(.04*margin,8),eligible,success,best,np.mean(snaps),max(snaps)])
write('lattice','grid nodes pitch_m spacing_m shear_m witness_m2 empty_goals signed_success any_success mean_snap_m max_snap_m',empty)
noise=np.random.default_rng(120413).normal(size=100000)
stress=[]
for a in (30,45,60,75,80,85,89):
 row=[a,90-a]
 for sd in [3,np.interp(a,[10,45,90],angle_sd)]:
  exact=sum(math.erfc((90+sign*a)/(sd*sqrt(2)))/2 for sign in [-1,1])
  row.extend([sd,exact,np.count_nonzero(abs(a+noise*sd)>=90)])
 for sign in [-1,1]:row.append(sum(abs(response('turn',sign*a)[:,2])>=90))
 stress.append(row)
write('turns','angle margin fixed_sd fixed_prob fixed_count fitted_sd fitted_prob fitted_count negative_of20 positive_of20',stress)
