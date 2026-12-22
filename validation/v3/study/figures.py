from design import read
from geometry import *
import numpy as np,matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import json
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bdcdd2','text.color':'#163346','axes.labelcolor':'#163346','axes.titleweight':'bold','pdf.fonttype':42})
teal,navy,red='#008473','#244969','#b24a21'
def save(f,n):
 f.savefig('../media/'+n+'.png',dpi=185);f.savefig('../media/'+n+'.pdf');plt.close(f)
s=read('summary.csv');base=s[:5]
f,axs=plt.subplots(2,2,figsize=(10.8,6.6),layout='constrained')
for ax,title,field in zip(axs.flat,['A    Routes found at start  /  1,200','B    Mean checks per layout','C    Endpoint RMSE (cm)  /  1,116 layouts','D    Rectangle contacts (%)  /  111,600 draws'],['start_hits','checks','rmse_cm','rect_pct']):
 x=np.arange(5)
 bars=ax.barh(x,[float(a[field]) for a in base],height=.6,color=[navy,navy,navy,teal,red])
 ax.bar_label(bars,fmt='%.0f' if field=='start_hits' else '%.2f',padding=4)
 ax.set_yticks(x,['Direct','Random','Midpoint','ADP','Full scan']);ax.invert_yaxis();ax.margins(x=.26)
 ax.set_title(title,loc='left',pad=10);ax.set_axisbelow(True);ax.grid(axis='x',alpha=.2)
f.suptitle('Blocked square-grid routes  /  off-axis targets',fontsize=15,weight='bold')
save(f,'search')
f,axs=plt.subplots(2,3,figsize=(10,7.3),layout='constrained')
for ax,k,a in zip(axs.flat,grids,read('lattice.csv')):
 ss,h,q,n=maps[k]
 for j in range(11):
  z=[v for (B,A),v in n.items() if B==j]
  if z:ax.plot(*np.array(z).T,'.-',c='#9fb6bb',lw=.65,ms=6)
 for i in range(-8,10):
  z=[v for (B,A),v in n.items() if A==i]
  if z:ax.plot(*np.array(z).T,c='#9fb6bb',lw=.65)
 for u in [(ss,q),(ss,q+h)]:
  ax.annotate('',xy=u,xytext=O,arrowprops=dict(arrowstyle='->',lw=2.4,color=teal if float(a['witness_m2'])>0 else red))
 ax.scatter([2*ss],[2*q+h],s=60,marker='*',c=navy)
 ax.set(xlim=(-.5,12.5),ylim=(-6.5,6.5),aspect='equal',xticks=[],yticks=[])
 ax.set_title(k+'   /   '+format(float(a['witness_m2'])+0.,'.4f')+' m²',fontsize=11)
 for b in ax.spines.values():b.set_visible(True)
f.suptitle('First-layer vectors and their sum (star)  /  dot product',weight='bold',fontsize=14)
save(f,'grids')
f,axs=plt.subplots(1,2,figsize=(10,3.8),layout='constrained')
a=axs[0];r=read('turns.csv')
for key,l,c in [('fixed_prob','Fixed 3°',navy),('fitted_prob','Interpolated SD',red)]:
 a.plot([float(u['angle']) for u in r],[100*float(u[key]) for u in r],'-o',label=l,color=c)
a.set(xlabel='Commanded turn (degrees)',ylabel='Probability (%)');a.set_title('A    Crossing ±90° under Gaussian noise');a.legend(frameon=False)
b=axs[1];z=[u for u in s if u['sample']=='margin']
bars=b.bar([u['margin_deg']+'°' for u in z],[1500-int(u['solved']) for u in z],color=teal,width=.55)
b.bar_label(bars,padding=3);b.set_ylim(0,135);b.set_title('B    Coverage cost of a stricter turn limit');b.set(xlabel='Required angular margin',ylabel='Unsolved layouts / 1,500')
save(f,'angles')
rows=read('routes.csv');data=json.load(open('manifest.json'))
def example(test):
 for i in range(1500):
  d=rows[i*8:i*8+5]
  if data[i]['goal'][1] and test(d):return i,d
f,axs=plt.subplots(1,2,figsize=(9,4.7),layout='constrained')
for a,(i,d) in zip(axs,[example(lambda d:d[3]['start']=='1' and d[2]['start']=='0'),example(lambda d:d[3]['start']=='0' and d[4]['start']=='1' and d[3]['path']!=d[4]['path'])]):
 for c in data[i]['boxes']:
  x,y=np.array(c)*.2;a.add_patch(Rectangle((x-.15,y-.15),.3,.3,color='#efba83'));a.add_patch(plt.Circle((x,y),.55,color='#c78149',fill=False,ls=':'))
 for j,c,l in [(4,red,'Full scan'),(3,teal,'ADP')]:
  x,y=np.array(json.loads(d[j]['path'])).T*.2;a.plot(x,y,'o--' if j==4 else '.-',lw=2,c=c,label=l)
 a.set(aspect='equal',xlim=(-.12,2.58),ylim=(-1.37,1.37),xlabel='Forward (m)',ylabel='Lateral (m)')
 a.set_title(f"Layout {i}  /  ADP "+('start hit' if d[3]['start']=='1' else 'needed search'))
 a.legend(frameon=False,ncol=2,loc='lower center');a.grid(alpha=.12)
save(f,'paths')
