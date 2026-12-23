from check import *
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import json
s=[list(map(float,l.split())) for l in open('scenes.txt')]
d=[r for r in read('fresh') if r['grid']=='square' and r['n']=='1280']
methods=['HaltonFirst','LayerFirst','LayerAngle','LayerLength']
data=[{'w':w,'g':g,'centers':list(zip(b[::2],b[1::2])),'routes':{}} for w,g,m,*b in s]
for r in d:
 if r['method'] in methods:
  data[int(r['id'])]['routes'][r['method']]=[float(r[k]) for k in ('x','y','length','turn','layers','tests')]
assert all(len(r['routes'])==4 for r in data)
P=Path
P('Explorer.html').write_text(P('viewer.in').read_text().replace('##DATA##',json.dumps(data,separators=(',',':'))))
colors=['#ad4c28','#247aa2','#007564','#604384']
labels=['Halton + tree','First feasible','Minimum turn','Shortest']
fig,axs=plt.subplots(1,2,figsize=(11,5.3),layout='constrained')
for a,i in zip(axs,[25,230]):
 r=data[i];w=r['w'];g=r['g']
 x,y=np.meshgrid(np.linspace(0,1,500),np.linspace(-.5,.5,500))
 dot=x*(1-x)+y*(g-y)
 a.contourf(x*w,y*w,(dot>0).astype(int)+(abs(x*g-y)<=dot).astype(int),levels=[-.5,.5,1.5,2.5],colors=['#fafafb','#dee9f1','#b0e2da'])
 for cx,cy in r['centers']:
  a.add_patch(plt.Circle((cx*w,cy*w),.55,facecolor='#d3984e50',edgecolor='#b77a32',lw=1))
 a.plot([0,w],[0,g*w],':',color='#616c74')
 for j in ([0,2] if i==25 else [3,2]):
  xx,yy,l,theta,*_=r['routes'][methods[j]]
  a.plot([0,xx*w/1280,w],[0,yy*w/1280,g*w],'-o',color=colors[j],ms=4,lw=2,label=f'{labels[j]}   {theta:.1f}°   {l:.3f} m')
 a.set(xlim=(-w*.02,w*1.02),ylim=(-w*.52,w*.52),aspect='equal',title=f'Scene {i}   /   '+('Same target, different bends' if i==25 else 'Different optima'),xlabel='Forward (m)',ylabel='Left (m)')
 a.legend(loc='lower left',fontsize=9,framealpha=.94)
fig.savefig('routes.png',dpi=185)
fig,axs=plt.subplots(1,3,figsize=(12,4),layout='constrained')
a,b,c=axs;table=read('summary')
for j,k in enumerate(methods):
 rows=[r for r in table if r['method']==k and r['grid']=='square' and r['B']=='1280' and r['group']!='all']
 a.bar(np.arange(3)+(j-1.5)*.2,[float(r['mean_us']) for r in rows],.19,color=colors[j],label=labels[j])
a.set(xticks=range(3),xticklabels=['Tight','Open','Cluttered'],ylabel='Mean time (µs, log scale)',yscale='log',title='Including infeasible queries')
a.legend(fontsize=8,frameon=False,loc='upper left')
v=np.sort([float(r['turn']) for r in d if r['method']=='LayerAngle' and float(r['x'])>0])
b.plot(v,np.arange(1,len(v)+1),color=colors[2],lw=2);b.plot([0,45,45],[215,215,0],'--',color=colors[0]);b.text(3,230,'215 of 274',color=colors[0]);b.set(xlim=(0,90),ylim=(0,290),xlabel='Turn limit (degrees)',title='Reachable with a single bend',ylabel='Number of fields')
u=np.sort([float(r['layers']) for r in d if r['method']=='LayerAngle' and float(r['x'])>0])
c.step(u,np.arange(1,len(u)+1)/len(u)*100,color=colors[1],lw=2);c.set(xscale='log',xlim=(1,2600),ylim=(0,105),ylabel='Solved queries (%)',xlabel='Layer visits (log scale)',title='Visits before certification')
c.axvline(7,ls=':',color='grey');c.text(8,20,'Median 7',color=colors[1])
for a in axs:a.spines[['top','right']].set_visible(False)
fig.savefig('results.png',dpi=185)
