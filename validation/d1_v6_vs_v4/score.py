"""Offline scorer. No live I/O. Blank cells never represent successful attempts."""
import csv,sys,math,statistics,itertools,collections
from pathlib import Path
def read(f):
 with open(f,encoding='utf-8-sig') as h:return list(csv.DictReader(h))
def number(r,key):
 v=float(r[key])
 if not math.isfinite(v):raise ValueError(f"Nonfinite entry {key}")
 return v
def med(a):return round(statistics.median(a),3) if a else 'NA'
def avg(a):return round(statistics.mean(a),3) if a else 'NA'
def score(schedule,observations):
 rows=read(schedule); obs=read(observations)
 index={v['blind_id']:v for v in obs}
 if len(rows)!=20 or len(index)!=len(obs) or len(set(r['blind_id'] for r in rows))!=20 or set(index)!=set(r['blind_id'] for r in rows):
  raise ValueError('Expect 20 unique primary IDs matched to the observer file. Keep retries separate.')
 if set((r['arm'],int(r['pair'])) for r in rows)!=set(itertools.product('AB',range(1,11))):raise ValueError('Invalid pair or policy')
 if sorted((r['blind_id'],r['pair'],r['arm'],r['order']) for r in rows)!=sorted((r['blind_id'],r['pair'],r['arm'],r['order']) for r in read(Path(__file__).with_name('allocation.csv'))):
  raise ValueError('Allocation changed')
 status=collections.defaultdict(collections.Counter);E={};mins={};elapsed={};moving={};dx={};dy={};contacts={};qc=[];recheck={}
 for r in rows:
  k=r['arm'];tag=(int(r['pair']),k);s=r['status'].strip().lower() or 'pending';v=index[r['blind_id']]
  if s not in ('pending','withheld','aborted','completed','timeout'):raise ValueError('Unknown status')
  status[k][s]+=1
  if s in ('pending','withheld'):continue
  if s in ('timeout','aborted') and not r['stop_reason']:qc.append((r['blind_id'],'missing stop reason'))
  if r['tracking'] not in ('','full','partial','missing'):raise ValueError('Unknown tracking code')
  if r['actual_contact'] not in ('','unknown','yes','no'):raise ValueError('Unknown contact code')
  if r['actual_contact'] in ('yes','no'):contacts[tag]=r['actual_contact']
  if s!='completed':continue
  if r['final_stable_s'] and r['first_motion_s']:
   t=number(r,'final_stable_s')-number(r,'first_motion_s')
   if t<=0:raise ValueError('Bad interval')
   elapsed[tag]=t
   if r['intermediate_pause_s']:
    p=number(r,'intermediate_pause_s')
    if p<0 or p>t:raise ValueError('Invalid pause')
    moving[tag]=t-p
  if r['tracking']=='full' and v['nearest_virtual_center_cm']:
   m=number(v,'nearest_virtual_center_cm')
   if m<0:raise ValueError('Negative distance')
   mins[tag]=m
   if v['observer2_nearest_cm'] and (number(v,'observer2_nearest_cm')<60)!=(m<60):qc.append((r['blind_id'],'disk disagreement'))
  for prefix in ('','observer2_'):
   fields=[prefix+key for key in ('start_x_cm','start_y_cm','end_x_cm','end_y_cm')]
   if not all(v[f] for f in fields):continue
   x,y,u,w=[number(v,f) for f in fields]
   if prefix:
    recheck[tag]=math.hypot(u-x-240,w-y-40)
    if tag in E and math.hypot(u-x-240-dx[tag],w-y-40-dy[tag])>3:qc.append((r['blind_id'],'observer gap >3 cm'))
   else:
    dx[tag]=u-x-240;dy[tag]=w-y-40;E[tag]=math.hypot(dx[tag],dy[tag])
 print('A = V4 fixed geometry | B = V6 matched radius | All errors use the trial standing origin.')
 for k in 'AB':
  c=[v for t,v in contacts.items() if t[1]==k];ms=[v for t,v in mins.items() if t[1]==k]
  n=status[k]['completed']+status[k]['aborted']+status[k]['timeout']
  print(k,dict(status[k]),'completions/started',status[k]['completed'],n,'known physical contacts/known reports',c.count('yes'),len(c),'virtual incursions/scorable completed tracks',sum(v<60 for v in ms),len(ms),'unscored completions',status[k]['completed']-sum(t[1]==k for t in E))
  print(k,'center distance below 57 / 60 / 63 cm', [sum(v<t for v in ms) for t in [57,60,63]],'of',len(ms))
 print('Observer and log flags',qc)
 def pairs(d):return [(d[i,'A'],d[i,'B']) for i in range(1,11) if (i,'A') in d and (i,'B') in d]
 ep=pairs(E)
 if not ep:print('No matched endpoint data. No advantage estimated.');return
 change=[b-a for a,b in ep]
 print('Pair differences in cm, B minus A',[(i,round(E[i,'B']-E[i,'A'],3)) for i in range(1,11) if (i,'A') in E and (i,'B') in E])
 print('Primary pairs',len(ep),'mean cm',avg(change),'median cm',med(change),'V6 closer',sum(c<0 for c in change))
 for j,k in enumerate('AB'):
  print(k,'paired RMSE cm',round(math.sqrt(statistics.mean(q[j]**2 for q in ep)),3),'mean forward bias cm',avg([q[j] for q in pairs(dx)]),'mean left bias cm',avg([q[j] for q in pairs(dy)]))
 for name,d in [('elapsed s',elapsed),('pause-adjusted s',moving),('minimum virtual center distance cm',mins),('observer 2 error cm',recheck)]:
  u=pairs(d);print(name,'pairs',len(u),'mean B minus A',avg([b-a for a,b in u]))

 if len(ep)!=10:print('Incomplete paired series. Missing pairs can bias conditional results.')
if __name__=='__main__':
 a=sys.argv[1:] or ['schedule.csv','measurements.csv']
 if len(a)!=2:raise SystemExit('python3 score.py schedule.csv measurements.csv')
 score(*a)
