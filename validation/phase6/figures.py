import matplotlib.pyplot as plt,numpy as np,csv
def rows(f):return list(csv.DictReader(open(f+'.csv')))
def finish(fig,name):
 fig.text(.03,.025,'Gate2D   /   Assumed-noise simulation   •   No physical walking measured',fontsize=9,color='#536979')
 fig.subplots_adjust(bottom=.23,top=.78,wspace=.37,left=.13,right=.97)
 for ext in ['png','pdf']:fig.savefig('figures/'+name+'.'+ext,dpi=300,bbox_inches='tight')
 plt.close(fig)
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10,'axes.edgecolor':'#81909d','axes.titleweight':'bold','pdf.fonttype':42})
colors=['#14786c','#ba5129']
fig,axes=plt.subplots(1,2,figsize=(10,4.7))
fig.suptitle('What changes when the heuristic is enabled?',fontsize=16,weight='bold')
for ax,metric,title in zip(axes,['checks','rmse_cm'],['Checks per blocked layout (654)','Endpoint RMSE in cm (627 layouts)']):
 for i,label in enumerate(['Distance cost','Error cost']):
  y=[np.mean([float(r[metric]) for r in rows('cells') if r['code'].endswith(str(a)+str(i))]) for a in [0,1]]
  ax.plot([0,1],y,'o-',lw=2,label=label,color=colors[i])
  for j,v in enumerate(y):ax.annotate(f'{v:.3f}',(j,v),xytext=(0,8),textcoords='offset points',ha='center')
 ax.set_title(title);ax.set_xticks([0,1],['Zero','Admissible']);ax.margins(x=.2,y=.23);ax.grid(axis='y',alpha=.2)
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.93),ncol=2,frameon=False)
finish(fig,'interaction')
fig,axes=plt.subplots(1,3,figsize=(12,4.6))
fig.suptitle('Transfer across lattice sizes   /   2,500 layouts per size',fontsize=16,weight='bold')
for ax,metric,title in zip(axes,['checks','rmse_cm','contact_pct'],['Checks per blocked layout','Endpoint RMSE (cm)','Contact (%)']):
 for j,m in enumerate('GH'):
  r=sorted([t for t in rows('transfer') if t['group']=='n' and t['method']==m],key=lambda t:int(t['value']))
  ax.plot([7,13,19,25],[float(t[metric]) for t in r],'o-',lw=2,color=colors[j],label=m)
 ax.set_xticks([7,13,19,25]);ax.set_xlabel('Nodes per side');ax.set_title(title);ax.grid(axis='y',alpha=.25)
axes[0].legend(frameon=False)
fig.text(.13,.085,'Blocked / solved blocked by size     '+'     ·     '.join(t['blocked']+' / '+t['solved_blocked'] for t in r))
finish(fig,'transfer')
