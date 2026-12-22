from robot import *
import csv,sys
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir()
s=Sim(load())
seq=[('Settle',50,[0,0,0]),('Walk',int(sys.argv[2]),[.5,0,0]),('Hold',50,[0,0,0]),('Turn',int(sys.argv[3]),[0,0,1]),('Stop',50,[0,0,0])]
states=[];ends=[]
with open(out/'trace.csv','x') as f:
 w=csv.writer(f);w.writerow('time_s phase vx_cmd vy_cmd yaw_cmd x_m y_m z_m yaw_rad up_z contacts'.split())
 for name,n,u in seq:
  for j in range(n):
   s.tick(u);v=s.pose()
   w.writerow([s.d.time,name,*u,*v,s.d.ncon])
   states.append(s.d.qpos.copy())
  ends.append(v);print(name,v)
np.save(out/'qpos.npy',states)
a,_,b,_,c=ends
print('Walk displacement m',np.linalg.norm(b[:2]-a[:2]),'delta x,y m',b[:2]-a[:2],'turn deg',np.degrees(c[3]-b[3]),'turn displacement m',np.linalg.norm(c[:2]-b[:2]))
