"""Optional audit in the source workspace. No simulator imports."""
from empirical import rect
from design import read
import numpy as np,csv,json
from pathlib import Path
base=Path('../history/go1')
source=Path('../../Research_V2/preflight/traces')
plan=json.loads((base/'new_plan.json').read_text())
rows=read(base/'trials.csv')
assert len(rows)==1070
counts=np.zeros((2,4),int)
for r in rows:
 k=r['case'];s=r['seed']
 with np.load(source/f'{k}_{s}.npz') as f:
  q=f['q'];y=int(f['touch'].any())
  assert int(r['fall'])==int(f['fall'].any())
 assert y==int(r['hit'])
 t=plan[k]
 assert np.isclose(float(r['error_cm']),np.linalg.norm(q[-1,:2]-t['goal'])*100)
 w,x,b,z=q[:,3:7].T
 a=np.arctan2(2*(w*z+x*b),1-2*(b*b+z*z))
 tests=[any((np.linalg.norm(q[:,:2]-c,axis=1)<=.265).any() for c in t['boxes']),any(rect(q[:,0]+1j*q[:,1],a,c).any() for c in t['boxes'])]
 for j,h in enumerate(tests):counts[j,2*(1-y)+int(not h)]+=1
assert counts.tolist()==[[0,45,0,1025],[45,0,3,1022]]
print('PASS 1070 archived traces, TP FN FP TN',counts.tolist())
