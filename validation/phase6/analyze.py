import csv, itertools, numpy as np,sys
from pathlib import Path
def read(name):return list(csv.DictReader(open(name+'.csv')))
def save(name,head,rows):
 with open(name+'.csv','x') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def bootstrap(x,groups):
 rng=np.random.default_rng(20270106)
 out=np.zeros((2000,x.shape[1]))
 for g in np.unique(groups):
  ix=np.flatnonzero(groups==g)
  out+=x[rng.choice(ix,(2000,len(ix)))].sum(1)
 return np.vstack([x.mean(0),out/len(x)])
def bounds(v):return [v[0],*np.percentile(v[1:],[2.5,97.5])]
def load(study,n,k):
 r=sorted(read(study),key=lambda t:(int(t['id']),t['code']))
 assert len(r)==n*k and len(set((t['id'],t['code']) for t in r))==n*k
 def arr(a):return np.array([float(t[a] or 'nan') for t in r]).reshape(n,k)
 b=arr('blocked')[:,0]==1;s=arr('solved')[:,0]==1
 assert np.all(arr('solved')==s[:,None])
 return b,s,arr('checks'),arr('ms'),arr('mse_cm2'),arr('contacts'),arr('length_m')
def summary(idx):
 u=b&idx;v=u&s
 return [[idx.sum(),u.sum(),v.sum(),sum(u&~s),C[u,j].mean(),T[u,j].mean(),np.median(T[u,j]),np.sqrt(M[v,j].mean()),L[v,j].mean(),int(H[v,j].sum()),100*H[v,j].mean()/256] for j in range(C.shape[1])]
head='total blocked solved_blocked failed checks ms median_ms rmse_cm length_m contacts contact_pct'
if sys.argv[1]=='A':
 b,s,C,T,M,H,L=load('A',1500,16)
 g=np.arange(1500)//100
 save('cells','code '+head,[[format(i,'04b'),*r] for i,r in enumerate(summary(b|~b))])
 X=bootstrap(C[b],g[b]);Y=np.sqrt(bootstrap(M[b&s],g[b&s]))
 bits=np.array(list(itertools.product([-1,1],repeat=4)))
 rows=[]
 for k in (1,2):
  for cols in itertools.combinations(range(4),k):
   w=bits[:,cols].prod(1)/2**(4-k)
   rows.append([''.join('PNAE'[j] for j in cols),*bounds(X@w),*bounds(Y@w)])
 save('effects','term checks lo hi rmse_cm low_cm high_cm',rows)
else:
 b,s,C,T,M,H,L=load('B',10000,2)
 m=read('manifest');g=np.arange(10000)//125
 rows=[]
 for key in ['all','n','count','pattern','cell']:
  vals=np.array([str(i//125) if key=='cell' else r.get(key,'all') for i,r in enumerate(m)])
  for t in sorted(set(vals)):
   for name,r in zip(['G','H'],summary(vals==t)):rows.append([key,t,name,*r])
 save('transfer','group value method '+head,rows)
 rows=[]
 for key,x,u in [('checks',C,b),('ms',T,b),('rmse_cm',M,b&s),('length_m',L,b&s),('contact_pp',H*100/256,b&s)]:
  z=bootstrap(x[u],g[u])
  if key=='rmse_cm':z=np.sqrt(z)
  rows.append([key,*bounds(z[:,1]-z[:,0])])
 save('paired','metric H_minus_G low high',rows)
