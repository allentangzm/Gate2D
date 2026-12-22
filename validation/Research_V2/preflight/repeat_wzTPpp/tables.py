from pathlib import Path
import csv,sys,math
from statistics import mean
from planner import METHODS
out=Path(sys.argv[1])
def table(name,header,rows):
 with (out/name).open('x') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
summary=[]
for tag in ['55','40','45','50','60','65','70']:
 by={m:[] for m in METHODS}
 for r in csv.DictReader(open(out/(tag+'.csv'))):by[r['method']].append(r)
 for m,rows in by.items():
  assert len(rows)==4315
  for subset in ['all','blocked']:
   rr=[r for r in rows if subset=='all' or int(r['blocked'])]
   good=[r for r in rr if r['solved']=='1'];common=[r for r in rr if r['common']=='1']
   def avg(k,l):return mean(float(t[k]) for t in l)
   summary.append([tag,subset,m,len(rr),len(good),sum(int(t['search']) for t in rr),avg('checks',rr),len(common),avg('ratio',common),avg('stops',common),math.sqrt(avg('mse_cm2',common)),avg('hits',common),sum(int(t['hits']) for t in good),avg('hits',good),avg('shape',common),avg('shape',good)])
table('summary.csv','setting subset method N solved searches mean_checks common length_ratio stops rmse_cm common_hit_pct all_solved_hits all_solved_hit_pct common_rect_pct solved_rect_pct',summary)
floors=[]
for name,h,p,q in [('square',40,40,0),('diagonal_scaled',40,20,-20),('Day02_negative',64,25,-32),('legacy_shear',40,15,-20)]:
 for i in range(-3,4):
  for j in range(2,7):
   def dot(k,r):return r*(j-r)*p*p+(k*h+r*q)*((i-k)*h+(j-r)*q)
   floors.append([name,h,p,q,i,j,(i>0)-(i<0),dot((i>0)-(i<0),1),max(dot(k,r) for k in range(-3,4) for r in range(1,j))])
table('floor_detail.csv','name h p q i j k shot_dot best_dot',floors)
for name in dict.fromkeys(v[0] for v in floors):
 print(name,[sum(v[j]>0 for v in floors if v[0]==name) for j in (-2,-1)])
