import io,json,contextlib
from pathlib import Path
cells=[]
scope={}
def add(s,code=False):
 c={'id':'cell'+str(len(cells)),'cell_type':'code' if code else 'markdown','metadata':{},'source':s}
 if code:
  f=io.StringIO()
  with contextlib.redirect_stdout(f):exec(s,scope)
  c.update(execution_count=1+sum(i['cell_type']=='code' for i in cells),outputs=[dict(output_type='stream',name='stdout',text=f.getvalue())])
 cells.append(c)
add("""# The 90° Gate | V3 evidence notebook
Run from the extracted v3 directory. This executed notebook uses only the Python standard library and reads saved rows. See README.md for the full simulation repeat. Codex implemented this verification. No hardware measurements are generated.
## The two orders in Corollary 12
Square coordinates are in grid steps. The first and second legs can exchange places without changing their dot product.""")
add("""from pathlib import Path
import csv, json, math, statistics, hashlib, collections
def read(p):
 with open(p,newline='') as f:return list(csv.DictReader(f))
for line in Path('study/frozen.sha').read_text().splitlines():
 h,p=line.split('  ')
 assert hashlib.sha256((Path('study')/p).read_bytes()).hexdigest()==h
for A in [-2,0,1]:
 B=6
 u=(1,(A>0)-(A<0));w=(B-1,A-u[1])
 print('target',(B,A),'vectors',u,w,'dot',u[0]*w[0]+u[1]*w[1])
 assert sum(a*b for a,b in zip(u,w))>0""",True)
add('## Reconstruct the off-axis performance table\nThe start rate and checks include failed searches. RMSE pools the squared endpoint errors of shared solutions.')
add("""m=json.loads(Path('study/manifest.json').read_text())
rows=read('study/routes.csv')
assert len(m)==1800 and len(rows)==15600
base=[r for r in rows if int(r['id'])<1500 and m[int(r['id'])]['goal'][1] and r['margin']=='0']
assert len(base)==6000
for t in read('study/summary.csv')[:5]:
 a=[r for r in base if r['rule']==t['method']]
 z=[r for r in a if r['mse_cm2']]
 hits=sum(int(r['start']) for r in a)
 checks=statistics.mean(int(r['checks']) for r in a)
 err=math.sqrt(statistics.mean(float(r['mse_cm2']) for r in z))
 assert len(z)==1116 and hits==int(t['start_hits']) and math.isclose(err,float(t['rmse_cm']))
 print(t['method'],hits,'of',len(a),'checks',round(checks,2),'RMSE cm',round(err,2))
print('Unique simulated paths',len({(r['id'],r['path']) for r in rows if r['length_m']}))""",True)
add('![Planning results](media/search.png)\n## Witness, coverage and angular margin')
add("""for t in read('study/lattice.csv'):
 s,h,q=[float(t[x]) for x in ['pitch_m','spacing_m','shear_m']]
 w=s*s+q*(q+h)
 assert abs(w-float(t['witness_m2']))<1e-8
 print(t['grid'],round(w,4),'any split',t['any_success'],'of',t['empty_goals'])
for t in read('study/summary.csv'):
 if t['sample']=='margin': print('margin',t['margin_deg'],'solved',t['solved'],'RMSE cm',round(float(t['rmse_cm']),2))
for t in read('study/turns.csv'):
 a=int(t['angle']);s=float(t['fitted_sd'])
 tail=sum(math.erfc((90+j*a)/s/math.sqrt(2))/2 for j in (-1,1))
 assert math.isclose(tail,float(t['fitted_prob']))
 print(a,round(100*tail,3),'percent crossing')""",True)
add('![Grid comparison](media/grids.png)\n## Replay recorded outcomes only\nLayout 40 accounts for the entire contact difference.')
add("""trials=read('history/go1/trials.csv')
choices=read('history/go1/new_cases.csv')
assert len(trials)==1070 and sum(int(t['hit']) for t in trials)==45
for method in ['Center','Rectangle']:
 for omit in [False,True]:
  keys={r[method] for r in choices if not omit or int(r['id'])!=40}
  a=[r for r in trials if r['case'] in keys]
  print(method,'excluding 40' if omit else 'all',sum(int(t['hit']) for t in a),'of',len(a))
plans=read('field/planned_66.csv')
assert len(plans)==66 and all(r['status']=='PLANNED' for r in plans)
print('Proposed D1 slots',dict(collections.Counter(r['stage'] for r in plans)))""",True)
add('## What remains open\nThe off-axis start advantage did not extend to minimum check counts. The recorded contact detector still needs prospective testing. No new D1 trial is represented. [Report](REPORT.md) · [Field plan](field/Week.md) · [Attribution](Contributions.md)')
Path('Gate.ipynb').write_text(json.dumps(dict(nbformat=4,nbformat_minor=5,cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'}}),indent=1))
