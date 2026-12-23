from audit import check
import csv
from pathlib import Path
paths={}
for l in open('graphpaths.txt'):
 i,m,*z=map(int,l.split());pts=list(zip(z[::2],z[1::2]))
 assert paths.setdefault((i,m),pts)==pts
a=list(csv.DictReader(open('graph.csv')));b=list(csv.DictReader(open('graphcheck.csv')))
assert len(a)==len(b)==2400
ss=open('scenes.txt').readlines()
ok=0
for x,y in zip(a,b):
 assert all(x[k]==y[k] for k in x if k not in ['us','t1','t2','t3','t4','t5'])
 i=int(x['id']);m=x['method']
 W,g,count,*z=map(float,ss[i].split())
 if int(x['front']):
  pts=[(0,0),(int(x['x']),int(x['y'])),(512,int(g*512))]
 else:pts=paths.get((i,{'Astar':0,'Theta':1,'WAstar':2}.get(m,3)))
 assert bool(pts)==bool(float(x['length_m']))
 if pts:check(x,pts,W,g,list(zip(z[::2],z[1::2])));ok+=1
print('Graph replay identical except time',len(a),'checked routes',ok)
