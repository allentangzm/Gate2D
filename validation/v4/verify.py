from pathlib import Path
import numpy as np, csv, math
from statistics import mean
def read(name):
 with open('data/'+name+'.csv') as f:return list(csv.DictReader(f))
def rms(v):return math.sqrt(mean(a*a for a in v))
s=read('session')
assert len(set(x['id'] for x in s))==66 and sum(x['status']=='COMPLETED' for x in s)==64
assert sum(x['contact']=='0' for x in s)==20 and len(read('supplements'))==12 and not sum(int(x['scored']) for x in read('formal'))
for name in ['strict','routes100']:
 rows=read(name)
 for k in sorted(set(x.get('case') or x['scene']+x['route'] for x in rows)):
  g=[x for x in rows if (x.get('case') or x['scene']+x['route'])==k]
  assert sorted(int(x['seed']) for x in g)==list(range(2026122300,2026122320))
  print(k,round(rms(float(x['error_cm']) for x in g),2),sum(int(x['hit']) for x in g))
u=[x for x in read('endpoints') if x['selection']=='original']
for group in ['all','early','late','direct','B','C']:
 a=[x for x in u if group in ('all',x['condition'])]
 e=[math.hypot(float(x['x_cm'])-240,float(x['y_cm'])-40) for x in a]
 loo=[rms(e[:j]+e[j+1:]) for j in range(len(e))]
 print(group,len(a),*[round(x,2) for x in [rms(e),rms(float(x['later_error_cm']) for x in a),min(loo),max(loo)]],sum(float(x['y_cm'])>40 for x in a))
 if group=='all':
  for axis,target in [('x_cm',240),('y_cm',40)]:
   d=[float(x[axis])-target for x in a]
   print(axis,mean(d),np.std(d),mean(d)**2/mean(j*j for j in e))
if Path('data/routes.csv').exists():
 import json
 cases=json.load(open('data/manifest.json'))
 ids=[i for i in range(1500) if cases[i]['goal'][1]]
 rng=np.random.default_rng(120411)
 ix=np.hstack([rng.choice(np.arange(i,i+100),(2000,100)) for i in range(0,1200,100)])
 with open('data/routes.csv') as f:
  rows={(x['rule'],int(x['id'])):x for x in csv.DictReader(f) if x['grid']=='Square' and x['margin']=='0'}
 for row in read('intervals'):
  col='start' if row['metric']=='start_pp' else 'checks'
  diff=np.array([int(rows['ADP',i][col])-int(rows[row['ADP_minus'],i][col]) for i in ids])*(100 if col=='start' else 1)
  assert np.allclose([diff.mean(),*np.percentile(diff[ix].mean(1),[2.5,97.5])],[float(row[k]) for k in ['estimate','lower','upper']])
 print('Verified paired intervals',len(read('intervals')))
