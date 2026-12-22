from robot import *
import csv
m=load()
with open('gate_repeat.csv','x') as f:
 w=csv.writer(f);w.writerow('seed mu walk_m forward_m lateral_m turn_deg turn_drift_m min_up min_z fall'.split())
 for seed in range(2026122200,2026122220):
  mu,x,y,angle=np.random.default_rng(seed).uniform([.45,-.01,-.01,-2],[.75,.01,.01,2])
  m.geom('floor').friction[0]=mu
  s=Sim(m);d=s.d;d.qpos[:2]=[x,y];a=np.radians(angle)/2
  d.qpos[3:7]=[np.cos(a),0,0,np.sin(a)];mj.mj_forward(m,d)
  tr=[]
  for n,u in [(50,[0,0,0]),(105,[.5,0,0]),(50,[0,0,0]),(94,[0,0,1]),(50,[0,0,0])]:
   for j in range(n):s.tick(u);tr.append(s.pose())
  tr=np.asarray(tr);a,b,c=tr[[49,204,-1]]
  v=complex(*(b[:2]-a[:2]))*np.exp(-1j*a[3])
  up=tr[:,4].min();z=tr[:,2].min()
  w.writerow([seed,mu,abs(v),v.real,v.imag,np.degrees(c[3]-b[3]),np.linalg.norm(c[:2]-b[:2]),up,z,int(up<.5 or z<.15)])
t=np.loadtxt('gate_repeat.csv',delimiter=',',skiprows=1)
for j in [2,3,4,5,6,9]:print(j,t[:,j].mean(),t[:,j].std(ddof=1),t[:,j].min(),t[:,j].max())
print('joint tolerance 5cm planar endpoint, 5deg',np.sum((np.hypot(t[:,3]-1,t[:,4])<=.05)&(abs(t[:,5]-90)<=5)))
