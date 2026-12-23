from quick import *
from math import hypot,atan2,pi,isclose
def check(row,pts,W,g,obs):
 n=int(row['n']);assert pts[0]==(0,0) and pts[-1]==(n,g*n)
 last=(1,0);legal=True;length=0
 for (x,y),(u,v) in zip(pts,pts[1:]):
  assert 0<=u<=n and abs(v)<=n/2
  a,b=u-x,v-y;length+=hypot(a,b)
  legal=legal and a>0 and a*last[0]+b*last[1]>0
  last=a,b
  for cx,cy in obs:
   t=max(0,min(1,((cx*n-x)*a+(cy*n-y)*b)/(a*a+b*b)))
   assert hypot(x+t*a-cx*n,y+t*b-cy*n)*W/n>=.55-1e-10
 assert legal==bool(int(row['legal'])) and isclose(length*W/n,float(row['length_m']),rel_tol=6e-6)
traces={}
for line in open('traces.txt'):
 n,i,k,*z=map(int,line.split());traces[n,i,k]=list(zip(z[::2],z[1::2]))
for tag,src,ora in [('results','scenes','oracle'),('extra','holdout','oracle2')]:
 scenes=[]
 for line in open(src+'.txt'):
  W,g,m,*b=map(float,line.split());scenes.append((W,g,list(zip(b[::2],b[1::2]))))
 oracle={}
 for line in open(ora+'.txt'):
  n,i,a,c=map(int,line.split());oracle[n,i]=a,c
 count=0;seen=set()
 for row in csv.DictReader(open(tag+'.csv')):
  n,i,m=int(row['n']),int(row['id']),row['method'];a,c=oracle[n,i]
  assert (n,i,m) not in seen;seen.add((n,i,m))
  W,g,obs=scenes[i]
  success=float(row['length_m'])>0
  if m in ['Astar','WAstar'] or 'Theta' in m:
   if float(row['x'])<0:
    key=n,i,{'Astar':0,'WAstar':2}.get(m,1)
    assert success==(key in traces)
    if success:check(row,traces[key],W,g,obs);count+=1
    continue
  elif m in ['Cap','Cap45']:assert success==c
  elif tag=='extra' or m not in ['ADP','Dyadic','Random2']:assert success==a
  if success:
   assert a
   x,y=int(row['x']),int(row['y'])
   check(row,[(0,0),(x,y),(n,g*n)],W,g,obs);count+=1
   if m in ['Cap','Cap45']:assert abs(atan2(y,x)-atan2(g*n-y,n-x))<=pi/4+1e-10
 assert len(seen)==(25200 if tag=='results' else 3840)
 print(tag,len(seen),count,'successful paths checked',len(oracle),'oracle pairs')
