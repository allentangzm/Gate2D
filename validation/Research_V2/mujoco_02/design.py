import csv,json,math
import numpy as np
from pathlib import Path
from audit import audit
def read(f):
 with open(f) as s:return list(csv.DictReader(s))
def commands(path):
 last=0.
 for a,b in zip(path,path[1:]):
  x,y=np.subtract(b,a);theta=math.atan2(y,x)
  if abs(theta-last)>1e-9:yield 'turn',math.degrees(theta-last)
  yield 'walk',.2*math.hypot(x,y)
  last=theta
def setup(seed):
 return np.random.default_rng(seed).uniform([.45,-.01,-.01,-2],[.75,.01,.01,2])
def build():
 plan={}
 for t in read('routes.csv'):
  name=t['case'];b=json.loads(t['boxes']);p=json.loads(t['path'])
  audit(p,(12,2),b)
  seq=[['settle',0,50]]
  for kind,v in commands(p):
   seq.extend([[kind,v,round(105*v if kind=='walk' else 94*abs(v)/90)],['hold',0,50]])
  assert sum(x[2] for x in seq)<1500
  boxes=(np.array(b)*.2).tolist()
  cube=''.join(f'<geom name="box{i}" type="box" pos="{x} {y} .15" size=".15 .15 .15" rgba=".91 .34 .09 1" condim="3"/>' for i,(x,y) in enumerate(boxes))
  marks=''.join(f'<site type="cylinder" pos="{x*.2} {y*.2} .001" size=".055 .001" rgba="0 .7 .55 1"/>' for x,y in p)
  Path(name+'.xml').write_text(Path('scene.xml').read_text().replace('</worldbody>',cube+marks+'</worldbody>'))
  plan[name]=dict(boxes=boxes,path=p,seq=seq)
 Path('plan.json').write_text(json.dumps(plan,indent=2))
 return plan
if __name__=='__main__':
 plan=build()
 cal=read('calibration.csv')
 assert len(cal)==180 and all(int(r['fall'])==0 for r in cal)
 def response(kind,v,index):
  keys=[0,.4,1.2,2] if kind=='walk' else [0,10,45,90]
  data=np.zeros((4,20,3))
  for r in cal:
   t=float(r['target'])
   if kind==r['action'] and t*v>0:
    data[keys.index(abs(t)),int(r['seed'])-2026122100]=[float(r[k]) for k in ['forward_m','lateral_m','yaw_deg']]
  j=min(3,np.searchsorted(keys,abs(v)))
  return (data[j-1]+(data[j]-data[j-1])*(abs(v)-keys[j-1])/(keys[j]-keys[j-1]))[index].T
 rng=np.random.default_rng(20261224);idx=rng.integers(20,size=1000)
 x,y,ang=rng.uniform([-0.01,-0.01,-2],[.01,.01,2],(1000,3)).T
 with open('forecast.csv','x') as f,open('draws.csv','x') as raw:
  w=csv.writer(f);w.writerow('case rmse_cm p95_cm hits n'.split())
  d=csv.writer(raw);d.writerow('case i calibration_index x y error_cm hit'.split())
  for name,t in plan.items():
   z=x+1j*y;a=ang.copy();hit=np.zeros(1000,bool)
   for kind,v,n in t['seq']:
    if not v:continue
    dx,dy,da=response(kind,v,idx)
    u=(dx+1j*dy)*np.exp(1j*np.radians(a))
    for b in t['boxes']:
     r=complex(*b)-z
     hit|=abs(r-u*np.clip((r*u.conj()).real/np.maximum(abs(u)**2,1e-20),0,1))<=.265
    z+=u;a+=da
   err=100*abs(z-(2.4+.4j))
   w.writerow([name,np.sqrt(np.mean(err**2)),np.percentile(err,95),sum(hit),1000])
   d.writerows(zip([name]*1000,range(1000),idx,z.real,z.imag,err,hit.astype(int)))
