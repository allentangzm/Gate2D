import csv,json,numpy as np
from motion import simulate
def read(f):return list(csv.DictReader(open('../'+f+'.csv')))
cases=read('phase6/manifest')
paths={(int(t['id']),t['code']):json.loads(t['path']) for t in read('phase6/B')}
with open('risk.csv','x') as f:
 w=csv.writer(f);w.writerow('id G_votes G_hits H_hits original_G'.split())
 for r in read('phase8/choices'):
  if r['different']=='0':continue
  i=int(r['id']);b=json.loads(cases[i]['boxes'])
  hits=np.array([[simulate(paths[i,m],b,23000000+j*10000+i,128)[1].sum() for m in ('0010','1101')] for j in range(8)])
  loss=hits*100/128+[float(r['G_base']),float(r['H_base'])]
  ev=[int(simulate(paths[i,m],b,24000000+i,1024)[1].sum()) for m in ('0010','1101')]
  w.writerow([i,sum(loss[:,0]<loss[:,1]),*ev,int(r['H-Risk']=='G')])
