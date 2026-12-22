from robot import *
import csv,sys
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir()
m=load()
with open(out/'trials.csv','x') as f:
 w=csv.writer(f);w.writerow('seed friction start_dx_m start_dy_m start_deg action target ticks forward_m lateral_m planar_m yaw_deg error min_z min_up end_speed_m_s fall'.split())
 traces=[]
 for seed in range(2026122100,2026122120):
  mu,x,y,ang=np.random.default_rng(seed).uniform([.45,-.01,-.01,-2],[.75,.01,.01,2])
  m.geom('floor').friction[0]=mu
  for name,targets in [('walk',[.4,1.2,2]),('turn',[10,-10,45,-45,90,-90])]:
   for t in targets:
    sim=Sim(m);d=sim.d;d.qpos[:2]=[x,y];a=np.radians(ang)/2
    d.qpos[3:7]=[np.cos(a),0,0,np.sin(a)];mj.mj_forward(m,d)
    n=round(105*t if name=='walk' else 94*abs(t)/90)
    u=[.5,0,0] if name=='walk' else [0,0,np.sign(t)]
    tr=[]
    for j in range(n+100):
     sim.tick(u if 50<=j<50+n else [0,0,0])
     tr.append(sim.pose())
    tr=np.array(tr);traces.append(tr)
    a=tr[49];b=tr[-1];z=complex(*(b[:2]-a[:2]))*np.exp(-1j*a[3])
    yaw=np.degrees(np.unwrap(tr[:,3])[-1]-np.unwrap(tr[:,3])[49])
    error=(z.real-t)*100 if name=='walk' else yaw-t
    low=tr[:,2].min();up=tr[:,4].min()
    w.writerow([seed,mu,x,y,ang,name,t,n,z.real,z.imag,abs(z),yaw,error,low,up,np.linalg.norm(d.qvel[:2]),int(low<.15 or up<.5)])
np.savez_compressed(out/'poses.npz',**{'trial_%03d'%i:t for i,t in enumerate(traces)})
rows=list(csv.DictReader(open(out/'trials.csv')))
assert len(rows)==180
with open(out/'summary.csv','x') as f:
 w=csv.writer(f);w.writerow('action target unit N falls bias sd rmse mean_planar_m mean_lateral_m'.split())
 for key in dict.fromkeys((r['action'],r['target']) for r in rows):
  allr=[r for r in rows if (r['action'],r['target'])==key]
  ok=[r for r in allr if r['fall']=='0']
  err=np.array([float(r['error']) for r in ok])
  w.writerow([*key,'cm' if key[0]=='walk' else 'deg',len(allr),20-len(ok),err.mean(),err.std(ddof=1),np.sqrt(np.mean(err**2)),*[np.mean([float(r[col]) for r in ok]) for col in ('planar_m','lateral_m')]])
