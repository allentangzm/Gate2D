"""Summarize a new copy of the field sheet without changing raw data."""
import csv,sys,math,collections
from pathlib import Path
def read(p):
 with open(p,newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def summarize(rows):
 plans=read(Path(__file__).with_name('planned_66.csv'))
 by={r['id']:r for r in rows}
 if len(rows)!=len(by) or set(by)!={p['id'] for p in plans}:raise ValueError('Expected original 66 unique slot IDs. Keep extra attempts in a separate ledger.')
 result={}
 for p in plans:
  r=by[p['id']]
  for k in ['stage','block','condition']:
   if r[k]!=p[k]:raise ValueError((p['id'],k))
  s=r['status'].strip().upper()
  if s not in ('PLANNED','WITHHELD','ABORTED','COMPLETED'):raise ValueError((p['id'],'status'))
  z=result.setdefault((p['stage'],p['condition']),dict(slots=0,attempts=0,withheld=0,aborts=0,contacts=0,known=0,errors=[]))
  z['slots']+=1
  if s in ('PLANNED','WITHHELD'):
   z['withheld']+=int(s=='WITHHELD')
   if any(r[k] for k in ['independent_x_cm','independent_y_cm','independent_yaw_deg','contact']):raise ValueError((p['id'],'unattempted outcome'))
   continue
  z['attempts']+=1
  if r['contact'] not in ('0','1',''):raise ValueError('contact must be 1, 0 or blank')
  if r['contact']:
   z['known']+=1;z['contacts']+=int(r['contact'])
  if s=='ABORTED':
   z['aborts']+=1
   if not r['abort_reason'].strip():raise ValueError((p['id'],'missing abort reason'))
   continue
  if not all(r[k].strip() for k in ['observer','calibration_id','video_id','controller_version' if 'controller_version' in r else 'control_version']):continue
  cols={'turn':['start_yaw_deg','independent_yaw_deg'],'straight':['start_x_cm','start_y_cm','start_yaw_deg','independent_x_cm','independent_y_cm']}.get(p['stage'],['independent_x_cm','independent_y_cm'])
  if not all(r[k].strip() for k in cols):continue
  v=[float(r[k]) for k in cols]
  if not all(map(math.isfinite,v)):raise ValueError('Nonfinite measurement')
  if p['stage']=='turn':e=(v[1]-v[0]-float(p['condition'].split()[0])+180)%360-180
  elif p['stage']=='straight':
   angle=math.radians(v[2]);d=100*float(p['condition'].split()[0])
   e=math.hypot(v[3]-v[0]-d*math.cos(angle),v[4]-v[1]-d*math.sin(angle))
  else:e=math.hypot(v[0]-240,v[1]-40)
  z['errors'].append(e)
 return result
if __name__=='__main__':
 if len(sys.argv)!=2:sys.exit('Pass a copy of the complete 66-slot CSV.')
 w=csv.writer(sys.stdout)
 w.writerow('stage condition planned attempts withheld aborted scored missing_complete contacts known_contact_status rmse unit'.split())
 for (stage,name),t in summarize(read(sys.argv[1])).items():
  e=t['errors'];n=len(e)
  w.writerow([stage,name,t['slots'],t['attempts'],t['withheld'],t['aborts'],n,t['attempts']-t['aborts']-n,t['contacts'] if t['known'] else '',t['known'],round(math.sqrt(sum(x*x for x in e)/n),4) if n else '','deg' if stage=='turn' else 'cm'])
