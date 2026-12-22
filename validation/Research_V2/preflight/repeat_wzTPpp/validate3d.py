from design import *
from robot import Sim,load,mj
def trial(m,name,t,seed):
 mu,x,y,angle=setup(seed)
 m.geom('floor').friction[0]=mu
 s=Sim(m);d=s.d;d.qpos[:2]=[x,y];a=np.radians(angle)/2
 d.qpos[3:7]=[np.cos(a),0,0,np.sin(a)]
 mj.mj_forward(m,d)
 ids={m.geom('box'+str(i)).id for i in range(len(t['boxes']))}
 tr=[];touch=[];phase=[]
 def log(d):
  tr.append(d.qpos.copy())
  touch.append(any(int(i) in ids for i in d.contact.geom.ravel()) if ids else False)
 for j,(kind,v,n) in enumerate(t['seq']):
  u=[.5 if kind=='walk' else 0,0,np.sign(v) if kind=='turn' else 0]
  for k in range(n):
   s.tick(u,log);phase.extend([j]*5)
   if len(tr)>=7500:break
  if len(tr)>=7500:break
 q=np.array(tr);assert np.isfinite(q).all()
 up=1-2*(q[:,4]**2+q[:,5]**2)
 fall=(q[:,2]<.15)|(up<.5)
 proxy=any(np.min(np.linalg.norm(q[:,:2]-b,axis=1))<=.265 for b in t['boxes'])
 np.savez_compressed(f'traces/{name}_{seed}.npz',q=q,phase=phase,touch=touch,fall=fall)
 end=q[-1,:2]
 return [name,seed,mu,x,y,angle,*end,100*np.linalg.norm(end-t['goal']),int(any(touch)),int(proxy),int(fall.any()),int(len(tr)>=7500),len(tr)*.004,min(up),min(q[:,2]),np.linalg.norm(d.qvel[:2])]
if __name__=='__main__':
 Path('traces').mkdir()
 with open('trials.csv','x',buffering=1) as f:
  w=csv.writer(f);w.writerow('case seed mu x0 y0 yaw0_deg x y error_cm hit proxy fall timeout seconds min_up min_z end_speed'.split())
  for name,t in json.loads(Path('new_plan.json').read_text()).items():
   i=t['id'];m=load(f'case{i:02}.xml')
   for seed in range(28000000+i*10,28000010+i*10):w.writerow(trial(m,name,t,seed))
   print(name,flush=True)
