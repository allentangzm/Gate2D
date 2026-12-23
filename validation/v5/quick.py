import csv,statistics as st
from collections import defaultdict
D=defaultdict(list)
for r in csv.DictReader(open('results.csv')):D[int(r['n']),r['method']].append(r)
def mean(g,col):return st.mean(float(x[col]) for x in g)
if __name__=='__main__':
 for (n,m),a in D.items():
  if n in [16,512,1024]:
   ok=[x for x in a if float(x['length_m'])]
   print(n,m,len(ok),sum(int(x['legal']) for x in a),round(mean(a,'us'),3),round(mean(a,'tests'),1))
