import csv,json,math
from run import solve, verify
cases=[r for r in json.load(open('manifest.json')) if r['id']<1500 and r['goal'][1]]
assert len(cases)==1200
print('Method    Immediate / 1200   Mean checks   Solved')
for rule,expected in [('Random',224),('Midpoint',178),('ADP',292),('Exhaustive',866)]:
 hits=checks=solved=0
 for r in cases:
  g=tuple(r['goal'])
  path,kind,n=solve('Square',g,r['boxes'],r['id'],rule,0)
  verify('Square',g,r['boxes'],0,path)
  hits+=kind=='start'
  checks+=n
  solved+=bool(path)
 print(f'{rule:12} {hits:5} {checks/1200:16.2f} {solved:9}')
 assert hits==expected and solved==1116
rows=[r for r in csv.DictReader(open('estimates.csv')) if r['selection']=='original']
assert len(rows)==20
for group in ['all','B','C']:
 a=[r for r in rows if group in ('all',r['condition'])]
 d=[(float(r['x_cm'])-240,float(r['y_cm'])-40) for r in a]
 print(group,len(a),'routes,',sum(y>0 for x,y in d),'left, RMSE',round(math.sqrt(sum(x*x+y*y for x,y in d)/len(d)),2),'cm')
