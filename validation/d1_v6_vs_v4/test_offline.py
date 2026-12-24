"""No device, network or real trial inputs. Test fixtures exist only in a temporary folder."""
from contextlib import redirect_stdout
from pathlib import Path
import csv,io,subprocess,sys,tempfile
from score import score,read
def save(path,rows):
 with open(path,'w') as out:
  w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run(s,m):
 output=io.StringIO()
 with redirect_stdout(output):score(s,m)
 return output.getvalue()
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 tmp=Path(d)
 subprocess.run([sys.executable,root/'sheets.py'],cwd=d,check=True)
 for name in ['schedule.csv','measurements.csv','allocation.csv']:
  assert (tmp/name).read_bytes()==(root/name).read_bytes(),name
 s,m=tmp/'schedule.csv',tmp/'measurements.csv'
 assert 'No matched endpoint data' in run(s,m)
 rows,obs=read(s),read(m)
 assert sum(r['order']=='1' and r['arm']=='A' for r in rows)==5
 for r in rows[:2]:
  v=next(v for v in obs if v['blind_id']==r['blind_id'])
  a=r['arm']=='A'
  r.update(status='completed',first_motion_s=2,final_stable_s=42 if a else 32,
           intermediate_pause_s=15 if a else 9,tracking='full',actual_contact='no')
  for p in ['','observer2_']:
   for key,y in zip(['start_x_cm','start_y_cm','end_x_cm','end_y_cm'],[-20,3,223 if a else 222,47 if a else 43]):
    v[p+key]=y
  v['nearest_virtual_center_cm']=60 if a else 59
  v['observer2_nearest_cm']=61
 rows[2].update(status='aborted',stop_reason='fixture',actual_contact='unknown')
 rows[3].update(status='withheld')
 save(s,rows);save(m,obs)
 result=run(s,m)
 for marker in ['Primary pairs 1 mean cm -3.0','A paired RMSE cm 5.0','B paired RMSE cm 2.0',
                'elapsed s pairs 1 mean B minus A -10.0','pause-adjusted s pairs 1 mean B minus A -4.0',
                'completions/started 1 2','virtual incursions/scorable completed tracks 1 1',
                'virtual incursions/scorable completed tracks 0 1','disk disagreement','Incomplete paired']:
  assert marker in result,(marker,result)
 rows[0]['tracking']='partial';save(s,rows)
 assert 'virtual incursions/scorable completed tracks 0 0' in run(s,m)
 rows[0]['order']='2'
 save(s,rows)
 try:run(s,m)
 except ValueError as err:assert 'Allocation' in str(err)
 else:raise AssertionError('Invalid allocation not detected')
 print('PASS | Frozen order, blank data, matched errors, time, strict disk boundary, missing track, stop and tamper checks. Synthetic fixtures only.')
