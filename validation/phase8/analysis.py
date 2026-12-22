import csv,numpy as np
import matplotlib.pyplot as plt
def read(k):return list(csv.DictReader(open(k+'.csv')))
a=read('choices');e=read('evaluation')
names=['G','H','Base','RiskOnly','H-Risk']
assert len(e)==22440 and len(a)==4488
ids=np.array([int(t['id']) for t in a]);assert len(set(ids))==4488
for i,t in enumerate(a):
 q=e[5*i:5*i+5]
 assert [r['method'] for r in q]==names
 for r in q:
  assert r['id']==t['id'] and r['chosen']==t.get(r['method'],r['method'])
  for k in ['contacts','mse_cm2','length_m','stops']:assert r[k]==q['GH'.index(r['chosen'])][k]
x=np.array([[float(r[k]) for k in ['contacts','mse_cm2','length_m','stops']] for r in e]).reshape(-1,5,4)
hits=x[:,:,0].sum(0);x[:,:,0]*=100/256
rng=np.random.default_rng(20270113)
boot=np.zeros((2000,20))
for g in np.unique(ids//125):
 ix=np.flatnonzero(ids//125==g)
 w=np.array([np.bincount(row,minlength=len(ix)) for row in rng.integers(len(ix),size=(2000,len(ix)))])
 boot+=w@x[ix].reshape(len(ix),20)
z=np.concatenate([x.mean(0)[None],boot.reshape(2000,5,4)/len(ids)])
z[:,:,1]=np.sqrt(z[:,:,1])
print('different',sum(int(t['different']) for t in a))
with open('summary.csv','x') as f:
 w=csv.writer(f);w.writerow('method contacts pct rmse_cm length_m stops changed_from_H lower_hits higher_hits'.split())
 for j,name in enumerate(names):
  diff=x[:,j,0]-x[:,1,0]
  w.writerow([name,int(hits[j]),*z[0,j],sum(t.get(name,name)=='G' and int(t['different']) for t in a),sum(diff<0),sum(diff>0)])
with open('paired.csv','x') as f:
 w=csv.writer(f);w.writerow('contrast metric delta low high'.split())
 for i,j in [(4,1),(4,2),(4,3),(3,1),(0,1)]:
  d=z[:,i]-z[:,j]
  for k,s in enumerate(['contact_pp','rmse_cm','length_m','stops']):
   w.writerow([names[i]+' minus '+names[j],s,d[0,k],*np.percentile(d[1:,k],[2.5,97.5])])
j=np.argmax(x[:,4,0]-x[:,1,0]);print('largest increase',a[j],e[5*j:5*j+2])
fig,axes=plt.subplots(1,3,figsize=(10,4),sharey=True)
for i,ax in enumerate(axes):
 v=z[0,:,i];ax.barh(names,v,color=['#627387','#254761','#627387','#627387','#007967'],height=.6)
 ax.set_xlim(0,1.3*v.max());ax.set_xlabel(['Contact (%)','Endpoint RMSE (cm)','Mean length (m)'][i])
 for k,h in enumerate(v):ax.text(h,k,f' {h:.2f}',va='center')
 ax.spines[['top','right']].set_visible(False)
axes[0].invert_yaxis()
fig.suptitle('Selecting between fixed G and H routes',weight='bold',fontsize=15)
fig.subplots_adjust(left=.12,bottom=.23,top=.86)
fig.text(.09,.04,'Assumed-noise simulation   /   4,488 layouts × 256 evaluation trials per method   /   No physical measurements',fontsize=9)
for ext in ['png','pdf']:fig.savefig('comparison.'+ext,dpi=300)
