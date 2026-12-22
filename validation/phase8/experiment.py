import csv,json,sys,math
import numpy as np
from motion import simulate
from planner import length,score
from scaling import validate
def rows(f):return csv.DictReader(open(f+'.csv'))
m=list(rows('../phase6/manifest'))
r={(int(x['id']),x['code']):x for x in rows('../phase6/B')}
assert len(m)==10000 and len(r)==20000
def paths(i):
 t=m[i];b=json.loads(t['boxes'])
 p=[json.loads(r[i,k]['path']) for k in ('0010','1101')]
 for v in p:validate(list(map(tuple,v)),tuple(json.loads(t['goal'])),b,int(t['n']))
 return b,p
def draws(i,b,p,seed,n):
 memo={}
 for v in p:
  k=json.dumps(v)
  if k not in memo:
   err,h=simulate(v,b,seed+i,n)
   memo[k]=(int(h.sum()),float(np.mean(err**2)))
  yield memo[k]
if sys.argv[1]=='choose':
 with open('choices.csv','x') as f:
  w=csv.writer(f);w.writerow('id different G_hits H_hits G_base H_base Base RiskOnly H-Risk'.split())
  for i in range(len(m)):
   if not r[i,'0010']['mse_cm2']:continue
   b,p=paths(i)
   hits=[x[0] for x in draws(i,b,p,21000000,128)]
   base=np.array([length(v)+math.sqrt(score(v))/.1+len(v)-2 for v in p])
   def pick(s):return 'G' if s[0]<s[1] else 'H'
   w.writerow([i,int(p[0]!=p[1]),*hits,*base,pick(base),pick(hits),pick(base+100*np.array(hits)/128)])
elif sys.argv[1]=='evaluate':
 choices=list(rows('choices'));assert len(choices)==4488
 with open('evaluation.csv','x') as f:
  w=csv.writer(f);w.writerow('id method chosen contacts mse_cm2 length_m stops'.split())
  for t in choices:
   i=int(t['id']);b,p=paths(i)
   x=list(draws(i,b,p,22000000,256))
   for name in ['G','H','Base','RiskOnly','H-Risk']:
    k=t.get(name,name);j='GH'.index(k)
    w.writerow([i,name,k,*x[j],length(p[j]),len(p[j])-2])
