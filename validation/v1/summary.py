import numpy as np
import matplotlib.pyplot as plt
z=np.load('stats.npz')
M='C D+ E+ G Pick H H0'.split()
rng=np.random.default_rng(20270104)
def boot(g):
 return np.hstack([rng.choice(ix,(2000,len(ix))) for ix in [np.where(g==k)[0] for k in range(15)]])
c=z['checks'];d=z['data'];e=z['errors']
def savings(t):return 100*(1-t[...,3,None]/t[...,[2,1,4]])
s=savings(c.sum(0));ci=np.percentile(savings(c[boot(z['groups'])].sum(1)),[2.5,97.5],axis=0)
print(c.sum(0),s,ci)
def stats(d,e):
 a=d.mean(0);a[:,0]=np.sqrt(a[:,0])
 return np.column_stack([a,np.percentile(e,95,axis=(0,2))])
a=stats(d,e)
print('RMSE length stops contact changed p95 hits changes')
for m,r,t in zip(M,a,d.sum(0)):print(m,*r,round(t[3]*2.56),round(t[4]/100))
idx=boot(z['active'])
d=d[:,[3,5,4]];e=e[:,[3,5,4]]
def delta(i):
 x=stats(d[i],e[i])
 return x[1:]-x[0]
bounds=np.percentile([delta(i) for i in idx],[2.5,97.5],axis=0)
print(delta(slice(None)),bounds)
title='Assumed-noise simulation | No real walking measured'
fig,ax=plt.subplots(figsize=(8,4))
ax.barh(['vs E+','vs D+','vs Pick'],s,xerr=np.abs(ci-s),capsize=5,color='#197770')
ax.set_xlabel('G check savings (%) with paired 95% intervals | 654 blocked scenes')
ax.set_title(title);ax.axvline(0,color='black',lw=.7)
fig.tight_layout();fig.savefig('checks.png',dpi=180)
fig,axes=plt.subplots(1,3,figsize=(10,4),sharey=True)
for ax,j,label in zip(axes,[0,5,3],['RMSE (cm)','P95 (cm)','Contact (%)']):
 ax.barh(M,a[:,j],color=['#899bac']*3+['#d77436','#899bac','#197770','#899bac'])
 ax.set_xlabel(label);ax.set_xlim(0,a[:,j].max()*1.3)
 for k,v in enumerate(a[:,j]):ax.text(v,k,f' {v:.2f}',va='center')
fig.suptitle(title+'\n627 paired scenes x 256 walks per method')
fig.tight_layout();fig.savefig('motion.png',dpi=180)
