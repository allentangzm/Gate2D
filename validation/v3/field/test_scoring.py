from score import read,summarize
import numpy as np
from check import points,order,score
rows=read('planned_66.csv')
assert sum(t['attempts'] for t in summarize(rows).values())==0
for r in rows:
 r.update(observer='test',control_version='test',video_id='test',calibration_id='test',status='COMPLETED',contact='0',start_x_cm='0',start_y_cm='0',start_yaw_deg='0',independent_x_cm='243',independent_y_cm='44')
 if r['stage']=='turn':r['independent_yaw_deg']=str(float(r['condition'].split()[0])+360)
 if r['stage']=='straight':r['independent_x_cm']=str(float(r['condition'].split()[0])*100);r['independent_y_cm']='0'
for (stage,cond),t in summarize(rows).items():assert all(abs(x-(5 if stage in ['empty','boxes'] else 0))<1e-8 for x in t['errors'])
rows[0].update(status='ABORTED',abort_reason='test',contact='1')
rows[1].update(video_id='')
r=summarize(rows)
assert sum(t['aborts'] for t in r.values())==1 and sum(len(t['errors']) for t in r.values())==64 and sum(t['contacts'] for t in r.values())==1
a=np.array([points[k] for k in order],float);b=(a@np.array([[4,.4],[.5,-3]])+[600,800])/(1+a[:,0:1]*.001)
assert score(b,a)[0].max()<1e-8
a[6,0]+=3
assert abs(score(b,a)[0][6]-3)<1e-8
print('PASS synthetic camera, wraparound, endpoints, missing evidence and abort checks. No physical observations.')
