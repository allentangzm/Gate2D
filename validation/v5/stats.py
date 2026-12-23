import csv, numpy as np, os
from collections import defaultdict
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
D=defaultdict(list)
for name,total in [('results',25200),('extra',3840),('graph',2400)]:
 if not Path(name+'.csv').exists():continue
 a=list(csv.DictReader(open(name+'.csv')))
 if len(a)!=total:continue
 for x in a:D[name,int(x['n']),x['method']].append(x)
def vec(d,c):return np.array([float(x[c]) for x in d])
def rel(d):return vec(d,'length_m')/vec(d,'width')/np.hypot(1,vec(d,'g'))
with open('summary.csv','w') as f:
 w=csv.writer(f);w.writerow('file N method regime n solved legal probe_hits mean_us median_us p95_us tests predicates stretch'.split())
 for (study,n,m),d in D.items():
  for g in ['all','tight','open']:
   a=[x for x in d if g=='all' or (g=='tight')==(x['width']=='2.4')]
   t=vec(a,'us');r=rel(a);ok=r>0
   row=[study,n,m,g,len(a),sum(ok),sum(vec(a,'legal')),int(sum(vec(a,'front')==1)) if 'front' in a[0] else '',*[round(z,5) for z in [t.mean(),np.median(t),np.percentile(t,95),vec(a,'tests').mean()]],round(vec(a,'pred').mean(),2) if 'pred' in a[0] else '',round(r[ok].mean(),5) if any(ok) else '']
   w.writerow(row)
   if g=='all' and (study!='results' or n==1024): print(*row[2:])
with open('paired.csv','w') as f:
 w=csv.writer(f);w.writerow('study N method baseline metric estimate lo hi'.split())
 for study,n,pairs in [('results',1024,[('DyTree','Tree'),('ADPtree','Tree'),('Widen','Tree')]),('results',512,[('DyTheta','Theta'),('DyTreeTheta','TreeTheta')]),('extra',1024,[('Dyadic','Tree'),('Dyadic','Halton'),('Literal','Tree'),('Widen','Tree'),('Dyadic','Uniform'),('Dyadic','Column')]),('graph',512,[('DyLazy','Lazy'),('DyLazy','HaltonLazy'),('DyTreeLazy','TreeLazy'),('DyTreeLazy','HaltonTreeLazy'),('LiteralLazy','Lazy')])]:
  if (study,n,pairs[0][0]) not in D:continue
  size=40 if study=='extra' else 20
  rng=np.random.default_rng(20270120 if study=='extra' else 20270118)
  ix=np.hstack([rng.integers(i,i+size,(2000,size)) for i in range(0,12*size,size)])
  for m,b in pairs:
   a=D[study,n,m];d=D[study,n,b];assert np.array_equal(vec(a,'id'),vec(d,'id'))
   assert np.array_equal(rel(a)>0,rel(d)>0)
   for col in ['us','stretch']+(['pred'] if 'pred' in a[0] else []):
    x,y=[rel(z) if col=='stretch' else vec(z,col) for z in (a,d)]
    vals=[100*(x.sum()/y.sum()-1),*np.percentile(100*(x[ix].sum(1)/y[ix].sum(1)-1),[2.5,97.5])]
    w.writerow([study,n,m,b,col,*[round(v,3) for v in vals]])
ns=[16,32,64,128,256,512,1024]
fig,axes=plt.subplots(1,3,figsize=(14,4.6),layout='constrained')
colors=['#ae4724','#096a71','#385493','#ad760d']
for ax in axes:
 ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
for m,c in zip(['ADP','Dyadic','Ring','Cap45'],colors):
 axes[0].plot(range(7),[sum(vec(D['results',n,m],'legal')) for n in ns],'.-',color=c,label={'ADP':'Literal ADP','Dyadic':'Multiscale','Ring':'Any acute','Cap45':'At most 45°'}[m])
axes[0].set(ylim=(-5,245),title='Feasible bends found / 240');axes[0].legend(frameon=False,fontsize=9,loc='lower left',bbox_to_anchor=(.27,.23))
for m,c in zip(['Ring','DyTree','Tree'],colors):
 axes[1].plot(range(7),[vec(D['results',n,m],'us').mean() for n in ns],'.-',color=c,label=m)
axes[1].set_yscale('log');axes[1].set_title('Mean time (µs, log scale)');axes[1].legend(frameon=False)
for ax in axes[:2]:ax.set(xticks=range(7),xticklabels=ns,xlabel='Cells across field')
ms=['Halton','Column','Uniform','Dyadic','Tree','Literal','Widen']
vals=[vec(D['extra',1024,m],'us').mean() for m in ms]
axes[2].barh(ms,vals,color=['#096a71' if x=='Dyadic' else '#536985' for x in ms]);axes[2].invert_yaxis();axes[2].set_title('Fresh 480 scenes · 1,024 cells');axes[2].set_xlabel('Mean time including fallback (µs)')
fig.savefig('search.png',dpi=170)
