import csv,numpy as np
import matplotlib.pyplot as plt
def read(name):return list(csv.DictReader(open(name+'.csv')))
r=read('risk')
assert len(r)==3254
a=np.array([[int(t[k]) for k in ['G_votes','G_hits','H_hits','original_G']] for t in r])
v,g,h,p=a.T
print('votes',np.bincount(v),'unstable',sum((v>0)&(v<8)))
print('original switches',sum(p),'lower equal higher',*[sum((p==1)&c) for c in [g<h,g==h,g>h]])
print('original vs H delta pp on different paths',100*np.mean(p*(g-h))/1024)
print('repeat mean vs H delta pp on different paths',100*np.mean(v*(g-h)/8)/1024)
q=[t for t in read('shortcut') if t['gap_m'] and int(t['blocked'])]
gap=np.array([float(t['gap_m']) for t in q])
assert np.all(gap<=.4*(np.sqrt(2)-1)+1e-10)
print('longer with <=3 checks',sum(float(t['gap_m'])>1e-10 and int(t['checks'])<=3 for t in q))
print('mean excess pct',np.mean([float(t['excess_pct']) for t in q]))
fig,ax=plt.subplots(1,3,figsize=(12,4.5))
for first,col,label in [('1.2','#006e65','Long first'),('0.566','#ae5026','Short first')]:
 rows=[t for t in read('order') if t['first']==first]
 ax[0].plot([int(t['turn_sd_deg']) for t in rows],[float(t['exact_cm']) for t in rows],'o-',color=col,label=label)
ax[0].legend(frameon=False);ax[0].set(xlabel='Turn SD (degrees)',ylabel='Exact RMSE (cm)',title='Preset heading')
ax[1].plot(range(1,628),100*np.sort(gap),color='#006e65');ax[1].axhline(40*(np.sqrt(2)-1),ls='--',color='#ae5026',label='Proved upper bound');ax[1].legend(frameon=False,loc='center left')
ax[1].set(xlabel='Layout rank',ylabel='Extra length (cm)',title='G vs shortest route')
ax[2].bar(range(9),np.bincount(v),color=['#006e65']+['#ae5026']*7+['#006e65'])
ax[2].set(xlabel='G selections in eight repeats',ylabel='Layouts',title='H-Risk selection stability',xticks=range(9))
fig.subplots_adjust(bottom=.25,wspace=.4,top=.85)
fig.text(.08,.04,'Gate2D   /   Mathematical analysis and assumed-noise simulation   /   No physical measurements')
for ext in ['png','pdf']:fig.savefig('results.'+ext,dpi=300)
