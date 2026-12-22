from design import *
from robot import mj,load
plan=json.loads(Path('plan.json').read_text());rows=read('trials.csv')
assert len(rows)==100 and len(set((t['case'],t['seed']) for t in rows))==100
rng=np.random.default_rng(20261225)
ix=rng.integers(0,20,(10000,20))
rmse=lambda e:np.sqrt((e**2).mean(axis=-1))
samples={}
with open('scores.csv','x') as f,open('contacts.csv','x') as cf:
 w=csv.writer(f);w.writerow('case n old2D_cm calibrated2D_cm MuJoCo_cm boot_low boot_high P95_cm calibrated_hits_per1000 physical_model_hits proxy_hits falls timeouts'.split())
 cw=csv.writer(cf);cw.writerow('case seed first_s box body phase min_center_distance_m'.split())
 for i,(name,t) in enumerate(plan.items()):
  m=load(name+'.xml');d=mj.MjData(m)
  r=[v for v in rows if v['case']==name]
  assert len(r)==20
  for j,v in enumerate(r):
   seed=int(v['seed']);assert seed==2026122300+j
   assert np.allclose(setup(seed),[float(v[k]) for k in ('mu','x0','y0','yaw0_deg')])
   z=np.load(f'traces/{name}_{seed}.npz')
   q=z['q'];assert len(q)==sum(a[2] for a in t['seq'])*5
   assert np.isclose(np.linalg.norm(q[-1,:2]-[2.4,.4])*100,float(v['error_cm']))
   assert z['touch'].any()==bool(int(v['hit'])) and z['fall'].any()==bool(int(v['fall']))
   if z['touch'].any():
    step=np.flatnonzero(z['touch'])[0];assert step>0
    d.qpos[:]=q[step-1];mj.mj_forward(m,d)
    pairs=[]
    for c in d.contact:
     for a,b in [c.geom,c.geom[::-1]]:
      if m.geom(a).name.startswith('box'):pairs.append((m.geom(a).name,m.body(m.geom_bodyid[b]).name))
    assert pairs
    near=min(np.linalg.norm(q[:,:2]-b,axis=1).min() for b in t['boxes'])
    cw.writerow([name,seed,step*.004,*pairs[0],t['seq'][z['phase'][step]][0],near])
  e=np.array([float(v['error_cm']) for v in r]);samples[name]=e
  old=read('routes.csv')[i];pre=read('forecast.csv')[i];assert old['case']==pre['case']==name
  w.writerow([name,len(e),old['rmse_cm'],pre['rmse_cm'],rmse(e),*np.percentile(rmse(e[ix]),[2.5,97.5]),np.percentile(e,95),pre['hits'],*[sum(int(v[k]) for v in r) for k in ('hit','proxy','fall','timeout')]])
for a,b in [('Late','Early'),('Direct','Late')]:
 x=samples[a];y=samples[b]
 print(a,b,rmse(x)-rmse(y),np.percentile(rmse(x[ix])-rmse(y[ix]),[2.5,97.5]),sum(x<y))
print('planar proxy minimum',min(float(r['min_center_distance_m']) for r in read('contacts.csv')))
