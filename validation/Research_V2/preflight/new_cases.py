from design import commands
from study import check
from planner import solve,length,clearance
from empirical import walk
import json,numpy as np,csv
from pathlib import Path
rng=np.random.default_rng(20261226)
plan={};base=Path('scene.xml').read_text()
with open('new_cases.csv','x') as f,open('prediction.csv','x') as out:
 w=csv.writer(f);w.writerow('id goal boxes_ticks G H Wide Center Rectangle'.split())
 z=csv.writer(out);z.writerow('id candidate key checks length_m center_p rect_p rmse_cm'.split())
 for i in range(50):
  g=(12,(i//10-2)*2)
  while True:
   b=rng.uniform([0,-6],[12,6],(2,2))
   if np.max(abs(b[0]-b[1]))<1.5 or min(np.linalg.norm(b-x,axis=1).min() for x in [(0,0),g])<2.75:continue
   if min(clearance((0,0),g,c) for c in b)<.55:break
  boxes=(b*.2).tolist()
  cube=''.join(f'<geom name="box{j}" type="box" pos="{x} {y} .15" size=".15 .15 .15" rgba=".91 .34 .09 1" condim="3"/>' for j,(x,y) in enumerate(boxes))
  Path(f'case{i:02}.xml').write_text(base.replace('</worldbody>',cube+'</worldbody>'))
  routes={};options=[];keys=[]
  for m,algo,r in [('G','G',.55),('H','H',.55),('Wide','G',.65)]:
   p,k,n,_,_=solve(g,b,algo,r)
   if not p:
    keys.append('');z.writerow([i,m,'',n,'','','','']);continue
   check(p,g,b,r);key=routes.setdefault(tuple(p),f'{i:02}_{m}')
   keys.append(key)
   if key not in plan:
    seq=[('settle',0,50)]
    for kind,v in commands(p):seq.extend([(kind,v,round(105*v if kind=='walk' else 94*abs(v)/90)),('hold',0,50)])
    plan[key]=dict(id=i,boxes=boxes,path=p,seq=seq,goal=(np.array(g)*.2).tolist())
   _,e,c,h=walk(p,b,27000000+i,n=1000)
   options.append((c.mean(),h.mean(),length(p),key))
   z.writerow([i,m,key,n,length(p),c.mean(),h.mean(),np.sqrt(np.mean(e**2))])
  assert bool(keys[0])==bool(keys[1])
  for j in (0,1):keys.append(min(options,key=lambda o:(o[j],o[2]))[-1] if options else '')
  w.writerow([i,json.dumps(g),json.dumps(b.tolist()),*keys])
Path('new_plan.json').write_text(json.dumps(plan,indent=1))
print(len(plan),'distinct paths')
