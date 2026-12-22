import csv,sys,math
from pathlib import Path
import numpy as np
points=dict(A=(-20,-140),B=(260,-140),C=(260,140),D=(-20,140),E=(0,0),F=(120,0),G=(240,40),H=(240,-40),I=(40,40),J=(40,-40),K=(120,120),L=(120,-120))
order='ABCDEFGHIJKLEFGHIJKLA'
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def score(uv,xy):
 assert np.isfinite(uv).all() and np.isfinite(xy).all()
 mat=[]
 for (u,v),(x,y) in zip(uv[:4],xy[:4]):
  mat.extend([[u,v,1,0,0,0,-x*u,-x*v],[0,0,0,u,v,1,-y*u,-y*v]])
 h=np.r_[np.linalg.solve(mat,xy[:4].flatten()),1].reshape(3,3)
 q=np.c_[uv,np.ones(len(uv))]@h.T
 assert np.all(q[:,2]*q[0,2]>0)
 pred=q[:,:2]/q[:,2,None]
 return np.linalg.norm(pred-xy,axis=1),pred
def run(rows,cols):
 data=np.array([[float(r[k]) for k in cols] for r in rows])
 e,p=score(data[:,:2],data[:,2:])
 t=e[4:-1]
 for r,x,d in zip(rows[4:],p[4:],e[4:]):print(r['label'],*(round(a,3) for a in x),'error cm',round(d,3))
 print('held out',len(t),'RMSE cm %.3f max cm %.3f over 2 cm %d'%(np.sqrt(np.mean(t*t)),max(t),sum(t>2)))
 print('A return shift cm %.3f'%np.linalg.norm(p[-1]-p[0]))
 return t
if __name__=='__main__':
 if sys.argv[1]=='history':
  root=Path('../../../')
  old=read(root/'04_Calibration/Day06_static/continuous/results.csv')
  t=run(old,'u v design_x design_y'.split())
  assert round(np.sqrt(np.mean(t*t)),2)==1.63 and round(max(t),2)==2.88 and sum(t>2)==3
  for file in ['E173/single_trials.csv','E174/timed_trials.csv']:
   for target in (120,56.6):
    vals=[float(r['measured_cm']) for r in read(root/'Day05_Calibration'/file) if r['target_cm'] and float(r['target_cm'])==target]
    print(file,target,vals,'mean signed deviation cm',round(np.mean(vals)-target,2))
 else:
  rows=read(sys.argv[1])
  if ''.join(r['label'] for r in rows)!=order or any(not r[k].strip() for r in rows for k in 'video frame height_cm u v measured_x_cm measured_y_cm'.split()):sys.exit('Incomplete capture. No score.')
  assert len({r['video'] for r in rows})==len({float(r['height_cm']) for r in rows})==1
  frames=[int(r['frame']) for r in rows]
  assert frames==sorted(set(frames))
  run(rows,'u v measured_x_cm measured_y_cm'.split())
