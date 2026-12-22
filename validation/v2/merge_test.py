"""Allow collinear legs only in the diagnostic copy. Suppress turn noise there."""
from pathlib import Path
import csv,json,sys,numpy as np
import motion
src=Path(motion.__file__).read_text()
guard="    if not turns[1:].all():\n        raise ValueError('Merge straight continuations before simulation')"
assert src.count(guard)==1
ns={'__name__':'diagnostic'}
exec(src.replace(guard,''),ns)
out=Path(sys.argv[1])
cases=list(csv.DictReader(open(Path(__file__).parent/'../v1/manifest.csv')))
with open(out/'merge.csv','x') as f:
 w=csv.writer(f);w.writerow('id method raw_mse_cm2 merged_mse_cm2 raw_contacts merged_contacts'.split())
 for r in csv.DictReader(open(out/'routes.csv')):
  if r['mse_cm2'] and r['path']!=r['raw']:
   i=int(r['id']);b=json.loads(cases[i]['boxes'])
   e,h=ns['simulate'](json.loads(r['raw']),b,9100000+i)
   w.writerow([i,r['method'],np.mean(e**2),r['mse_cm2'],int(h.sum()),r['contacts']])
for r in csv.DictReader(open(out/'means.csv')):
 rows=[x for x in csv.DictReader(open(out/'merge.csv')) if x['method']==r['method']]
 assert len(rows)==int(r['merged_cases'])
 print(r['method'],len(rows),np.sqrt(float(r['rmse_cm'])**2+sum(float(x['raw_mse_cm2'])-float(x['merged_mse_cm2']) for x in rows)/627),sum(int(x['raw_contacts'])-int(x['merged_contacts']) for x in rows))
