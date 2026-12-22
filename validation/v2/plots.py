import csv,json,sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as p
from matplotlib.patches import Rectangle,Circle
here=Path(__file__).resolve().parent
d=Path(sys.argv[1]);out=d/'figures';out.mkdir()
def read(path):return list(csv.DictReader(open(path)))
rows=read(d/'means.csv');effects=read(d/'effects.csv')
names=[r['method'] for r in rows]
def values(k,R=rows):return np.array([float(r[k]) for r in R])
ink='#17364b';teal='#00786c';gold='#bf5324'
colors=[ink,'#526781','#447da0',gold,teal,'#63488f']
p.rcParams.update({'font.size':11,'text.color':ink,'axes.labelcolor':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9eafb9','axes.axisbelow':True,'pdf.fonttype':42})
def frame(title,subtitle,n=1,size=(8,4.8)):
 global fig
 fig,ax=p.subplots(1,n,figsize=size)
 fig.subplots_adjust(left=.2 if n==1 else .11,right=.95,bottom=.21,top=.77,wspace=.35)
 fig.text(.055,.9,title,weight='bold',size=17)
 fig.text(.055,.825,subtitle,size=10)
 fig.text(.055,.045,'Gate2D   /   Assumed-noise simulation   •   No physical walking measured',size=9,color='#526781')
 return ax
def save(name):
 for ext in ['pdf','png']:fig.savefig(out/(name+'.'+ext),dpi=320,bbox_inches='tight')
 p.close(fig)
for title,label,key,v,n in [('Search effort','Distinct segment checks per blocked layout','01_search',values('checks')/654,'654 blocked layouts, including 27 without a route'),('Endpoint error','Pooled endpoint RMSE (cm)','02_rmse',values('rmse_cm'),'627 solved, blocked layouts  ×  256 matched trials per method')]:
 a=frame(title,n);a.barh(names,v,color=colors,height=.64);a.invert_yaxis();a.grid(axis='x',alpha=.2);a.set_xlim(0,v.max()*1.16);a.set_xlabel(label)
 for i,x in enumerate(v):a.text(x,i,f'  {x:.2f}',va='center')
 save(key)
a=frame('Travel distance and accuracy','Mean route length versus pooled error   /   627 solved, blocked layouts')
a.grid(alpha=.23)
for i,t in zip([0,3,4,5],['G, Pick, PickNoSplit','PickZero','H','H0']):
 x,y=values('m')[i],values('rmse_cm')[i];a.scatter(x,y,color=colors[i],s=85)
 a.annotate(t,(x,y),xytext=((-10 if i==5 else 9),0),textcoords='offset points',ha='right' if i==5 else 'left',va='center')
a.set_ylim(11.5,15.2);a.set_xlabel('Mean path length (m)');a.set_ylabel('Endpoint RMSE (cm)');save('03_tradeoff')
R=read(here/'../../baseline/scaling/scaling.csv')
a=frame('Savings decline as boxes are added','Archived S6 planning sample   /   7 × 7 grid   /   120 layouts per box count')
for sub,col in [('all',teal),('blocked',gold)]:
 def pick(m):return [r for r in R if (r['n'],r['subset'],r['method'])==('7',sub,m)]
 y=100*(1-values('checks',pick('G'))/values('checks',pick('D+')))
 a.plot(range(1,5),y,'o-',color=col,lw=2,label=sub.title()+'  (n = '+', '.join(r['N'] for r in pick('G'))+')')
a.set_xticks(range(1,5));a.set_ylim(0,38);a.set_xlabel('Boxes');a.set_ylabel('G checks saved vs D+ (%)');a.grid(alpha=.2);a.legend(frameon=False,fontsize=9);save('04_density')
cases=read(here/'../v1/manifest.csv');routes=read(d/'routes.csv')
axes=frame('A detour and a blocked goal','G planner   /   dashed line = direct segment   /   shaded radius = 0.55 m clearance',2,(9,5.6))
for a,i in zip(axes,[556,17]):
 r=cases[i];g=np.array(json.loads(r['goal']))*.2
 for c in np.array(json.loads(r['boxes']))*.2:
  a.add_patch(Circle(c,.55,color=gold,alpha=.13));a.add_patch(Rectangle(c-.15,.3,.3,color=gold))
 a.plot([0,g[0]],[0,g[1]],'--',color=ink);path=json.loads(routes[6*i]['path'])
 if path:a.plot(*(np.array(path)*.2).T,'o-',lw=2.5,color=teal)
 a.scatter([0],[0],marker='s',color=ink,zorder=5);a.scatter(*g,marker='*',s=180,color=ink,zorder=6)
 a.set(xlim=(-.2,2.6),ylim=(-1.5,1.4),aspect='equal',xlabel='x (m)',ylabel='y (m)',title=f'#{i}  /  '+('Solved' if path else 'No feasible route'));a.grid(alpha=.2)
save('05_routes')
axes=frame('Effects of successive planner changes','Each row compares with its predecessor   /   paired 95% bootstrap intervals',2,(10,5))
fig.subplots_adjust(left=.24)
for a,k,l,h,t in zip(axes,['delta_checks_per_scene','delta_rmse_cm'],['lo','lo_cm'],['hi','hi_cm'],['Δ checks per blocked layout','Δ RMSE (cm)']):
 x=values(k,effects);a.axvline(0,color='#8c9ba4',ls='--');a.errorbar(x,range(5),xerr=[x-values(l,effects),values(h,effects)-x],fmt='o',capsize=4,color=teal)
 a.set_yticks(range(5),[u+' → '+v for u,v in zip(names,names[1:])] if a==axes[0] else ['']*5);a.invert_yaxis();a.set_xlabel(t);a.grid(axis='y',alpha=.22)
save('06_ablation')
