"""Offline geometry, independent verification and calibration sensitivity. No control interface."""
from itertools import product
from math import atan2,atan,degrees,radians,cos,sin,dist,sqrt,hypot
from fractions import Fraction
from statistics import mean
import csv

def read(path):
 with open(path) as f:return list(csv.DictReader(f))
def save(path,head,rows):
 with open(path,'w',newline='') as f:
  w=csv.writer(f, lineterminator="\n");w.writerow(head.split());w.writerows(rows)
def rms(x):return sqrt(mean(a*a for a in x))
S=(0,0);T=(240,40);C=(120,20)
V4=[S,(80,80),(200,80),T] # ideal geometry. Stored lengths rounded to 0.01 cm
def gap2(a,b,c):
 x,y=b[0]-a[0],b[1]-a[1];u,v=c[0]-a[0],c[1]-a[1]
 q=x*x+y*y;t=u*x+v*y
 if t<=0:return u*u+v*v
 if t>=q:return (u-x)**2+(v-y)**2
 return Fraction((x*v-y*u)**2,q)
def sweep():
 summary=[]; selected=None
 for r in read('results/solver.csv'):
  centers=[C] if r['case']=='B' else [(80,60),(160,-20)]
  radius=int(r['radius_cm']);best=None;winners=[];count=0
  for x,y in product(range(1,240),range(-120,121)):
   cross=abs(40*x-240*y); dot=x*(240-x)+y*(40-y)
   if dot<=0 or any(gap2(a,(x,y),c)<radius**2 for c in centers for a in [S,T]):continue
   count+=1;t=Fraction(cross,dot)
   if best is None or t<best:best=t;winners=[(x,y)]
   elif t==best:winners.append((x,y))
  assert bool(count)==bool(int(r['feasible']))
  angle=None
  if count:
   q=(int(r['raw_x']),int(r['raw_y'])); angle=degrees(atan(best))
   assert q in winners and abs(float(r['angle_deg'])-angle)<1e-8
   assert abs(dist(S,q)+dist(q,T)-float(r['length_cm']))<1e-8
   if radius==60 and r['case']=='B':
    assert q[1]*240>q[0]*40
    selected=[S,q,T]
  summary.append([r['case'],radius,57599,count,angle,str(winners)])
 save('results/exhaustive.csv','layout radius_cm positions feasible min_turn_deg tied_bends_cm',summary)
 return selected

def moves(path):
 prev=0
 for a,b in zip(path,path[1:]):
  h=degrees(atan2(b[1]-a[1],b[0]-a[0]))
  yield h-prev,dist(a,b)
  prev=h

def geo(p):
 m=list(moves(p));internal=[abs(x) for x,y in m[1:]]
 span=min(sqrt(gap2(a,b,C)) for a,b in zip(p,p[1:]))
 return [len(m),len(internal),sum(y for x,y in m),sum(internal),max(internal),sum(abs(x) for x,y in m),span,m[-1][1],2*m[-1][1]*sin(radians(3)/2)]

def samples(plan):
 # Pair adjacent settings by their original within-setting order, as in Day 6.
 d=read('inputs/straight.csv');t=read('inputs/turns_measured.csv')
 def interp(value,settings,fetch):
  assert settings[0]<=value<=settings[-1]
  for a,b in zip(settings,settings[1:]):
   if a<=value<=b:
    u,v=fetch(a),fetch(b);assert len(u)==len(v)==5
    return [c+(e-c)*(value-a)/(b-a) for c,e in zip(u,v)]
 for win in ['early','late']:
  responses=[]
  for yaw,length in moves(plan):
   turn=interp(abs(yaw),[10,45,90],lambda h:[float(r[win+'_deg']) for r in t if int(r['command_deg'])==(h if yaw>0 else -h)])
   lengths=interp(length,[40,120,200],lambda k:[float(r['standing_video_cm']) for r in d if int(r['command_cm'])==k])
   responses.append(list(product(turn,lengths)))
  for yaw0 in (0,-2,2):
   offsets=[];mind=[]
   for draw in product(*responses):
    heading=yaw0;x=y=0.;nearest=1e6
    for da,ds in draw:
     heading+=da
     dx=ds*cos(radians(heading));dy=ds*sin(radians(heading))
     f=max(0.,min(1.,((120-x)*dx+(20-y)*dy)/(ds*ds)))
     nearest=min(nearest,hypot(x+f*dx-120,y+f*dy-20))
     x+=dx;y+=dy
    offsets.append((x-T[0],y-T[1]));mind.append(nearest)
   yield [win,yaw0,len(offsets),rms(hypot(x,y) for x,y in offsets),mean(x for x,y in offsets),mean(y for x,y in offsets),min(mind),sum(z<60 for z in mind)]

if __name__=='__main__':
 v6=sweep()
 plans={'A':V4,'B':v6}
 rows=[]
 for k,route in plans.items():
  rows.append([k,str(route),*geo(route)])
 save('results/geometry.csv','arm ideal_path_cm legs bends length_cm bend_sum_deg largest_bend_deg total_abs_yaw_with_start_deg min_center_distance_cm last_leg_cm final_3deg_only_drift_cm',rows)
 assert geo(V4)[6]==60 and geo(v6)[6]>=60
 save('results/sensitivity.csv','arm turn_window initial_deg combinations model_endpoint_rmse_cm mean_x_error_cm mean_y_error_cm min_center_distance_cm inside_virtual_60cm_count',([k,*r] for k,p in plans.items() for r in samples(p)))
 h=read('inputs/v4_B.csv')
 assert len(h)==3
 print('Historical B only, fixed E-frame RMSE',rms(float(v['radial_cm']) for v in h))
 print('If scoring from the standing-marker origin instead, historical RMSE',rms(hypot(float(v['stop_x_cm'])-float(v['start_x_cm'])-240,float(v['stop_y_cm'])-float(v['start_y_cm'])-40) for v in h))
 print('The second estimate uses extrapolated starts. Neither historical result is a matched control.')
 print('Shorter by cm',geo(V4)[2]-geo(v6)[2],'percent',100*(1-geo(v6)[2]/geo(V4)[2]))
