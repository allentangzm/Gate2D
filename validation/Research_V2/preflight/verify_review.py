import csv,math,random
def read(name):
 with open(name,newline='') as f:return list(csv.DictReader(f))
cases=read('new_cases.csv')
trials=read('trials.csv')
assert len(cases)==50 and len(trials)==len({(r['case'],r['seed']) for r in trials})==1070
groups={}
for r in trials:groups.setdefault(r['case'],[]).append(r)
for c in cases:
 for m in ['G','H','Wide','Center','Rectangle']:
  if c[m]:assert sorted(int(r['seed']) for r in groups[c[m]])==list(range(28000000+10*int(c['id']),28000010+10*int(c['id'])))
def score(m,cs):
 rows=[r for c in cs if c[m] for r in groups[c[m]]]
 return len(rows),sum(int(r['hit']) for r in rows),math.sqrt(sum(float(r['error_cm'])**2 for r in rows)/len(rows))
for row in read('comparison.csv'):
 m=row['method']
 n,h,e=score(m,cases)
 assert (n,h)==(int(row['trials']),int(row['hits'])) and math.isclose(e,float(row['rmse_cm']))
 print(m,h,n,round(e,3))
shared=[c for c in cases if c['Wide']]
print('Same 38 layouts, contacts / 380 and RMSE in cm')
for m in ['G','H','Wide','Center','Rectangle']:
 n,h,e=score(m,shared);print(m,h,round(e,3))
delta=[score('Rectangle',[c])[1]-score('Center',[c])[1] for c in cases]
assert [(i,d) for i,d in enumerate(delta) if d]==[(40,-4)]
print('Without layout 40',score('Center',cases[:40]+cases[41:])[:2],score('Rectangle',cases[:40]+cases[41:])[:2])
# Only layout 40 changes the contact total. Its multiplicity is Binomial(10, 0.1).
p=[math.comb(10,k)*.1**k*.9**(10-k) for k in range(11)]
def quantile(q):return next(-.8*k for k in reversed(range(11)) if sum(p[k:])>=q)
ci=[quantile(.025),quantile(.975)]
assert all(math.isclose(v,float(read('intervals.csv')[0][k])) for v,k in zip(ci,['lower','upper']))
print('Exact bootstrap percentile limits (pp)',ci)
