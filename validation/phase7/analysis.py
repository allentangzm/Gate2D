import csv,numpy as np, matplotlib.pyplot as plt
from collections import defaultdict
data=defaultdict(dict)
for r in csv.DictReader(open('scene.csv')):
 data[r['mode'],int(r['sd_deg'])][int(r['id']),r['method']]=[float(r['mse_cm2']),int(r['contacts'])/2.56]
assert len(data)==6
ids=sorted({i for i,m in next(iter(data.values()))})
assert len(ids)==4488
x=np.array([[[rows[i,m] for m in 'GH'] for rows in data.values()] for i in ids])
rng=np.random.default_rng(20270112)
boot=np.zeros((2000,24))
groups=np.array(ids)//125
for group in np.unique(groups):
 ix=np.where(groups==group)[0]
 w=np.array([np.bincount(row,minlength=len(ix)) for row in rng.integers(len(ix),size=(2000,len(ix)))])
 boot+=w@x[ix].reshape(len(ix),24)
z=np.concatenate([x.mean(0)[None],boot.reshape(2000,6,2,2)/len(ids)])
z[:,:,:,0]=np.sqrt(z[:,:,:,0])
d=z[:,:,1]-z[:,:,0]
with open('paired.csv','x') as f:
 w=csv.writer(f);w.writerow('mode sd_deg delta_cm lo_cm hi_cm delta_pp lo_pp hi_pp'.split())
 for k,key in enumerate(data):
  w.writerow([*key,*np.vstack([d[0,k],np.percentile(d[1:,k],[2.5,97.5],axis=0)]).T.flatten()])
fig,axes=plt.subplots(1,2,figsize=(9,4.6))
idx=[list(data).index(('reference',s)) for s in [0,3,6,10]]
for j,a in enumerate(axes):
 for m,col in enumerate(['#1a5276','#b44b22']):
  a.plot([0,3,6,10],z[0,idx,m,j],'o-',color=col,lw=2,label='GH'[m])
 a.set_xticks([0,3,6,10]);a.set_xlabel('Turn noise SD (degrees)');a.set_ylabel(['Endpoint RMSE (cm)','Contact (%)'][j]);a.grid(alpha=.2);a.legend()
fig.suptitle('Fixed routes under increasing turn noise',weight='bold',fontsize=16)
fig.subplots_adjust(bottom=.24,wspace=.3,top=.85)
fig.text(.08,.04,'Assumed-noise simulation   /   4,488 layouts × 256 trials per method and setting   /   No hardware measurements',fontsize=9)
for ext in ['png','pdf']:fig.savefig('stress.'+ext,dpi=300)
