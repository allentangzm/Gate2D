import matplotlib.pyplot as plt,csv
with open('calibrated/summary.csv') as f:r=list(csv.DictReader(f))
s=[a for a in r if a['setting']=='55' and a['subset']=='all' and a['method'] in ('D+','G','H','H0')]
g=sorted([a for a in r if a['method']=='G' and a['subset']=='all'],key=lambda a:a['setting'])
def vals(t,k):return [float(a[k]) for a in t]
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10,'text.color':'#123047','axes.edgecolor':'#acbdc5'})
f,axs=plt.subplots(2,2,figsize=(10,6.8),layout='constrained')
blue,green,red='#295579','#008275','#ba501b'
for ax,title in zip(axs.flat,['A    Search effort · all 4,315 layouts','B    Endpoint RMSE · 4,028 shared layouts','C    Predicted contact · solved layouts only','D    Coverage · all 4,315 layouts']):
 ax.set_title(title,loc='left',pad=12,weight='bold',fontsize=12);ax.grid(axis='y',alpha=.22);ax.set_axisbelow(True)
for ax,k,y in zip(axs[0],['mean_checks','rmse_cm'],['Mean checks per layout','RMSE (cm)']):
 b=ax.bar([a['method'] for a in s],vals(s,k),color=[blue,green,green,blue],width=.56);ax.bar_label(b,fmt='%.2f',padding=3);ax.margins(y=.2);ax.set_ylabel(y)
x=vals(g,'setting')
for k,label,c in [('solved_rect_pct','Rectangle',red),('all_solved_hit_pct','Center',blue)]:
 axs[1,0].plot(x,vals(g,k),'o-',label=label,color=c)
axs[1,0].legend(frameon=False);axs[1,0].set_ylabel('Simulated contact (%)')
axs[1,1].plot(x,vals(g,'solved'),'o-',color=green);axs[1,1].set_ylabel('Layouts solved');axs[1,1].set_ylim(3000,4500)
for a in axs[1]:a.set_xlabel('G planning radius (cm)')
f.suptitle('Planar simulation    /    Go1 calibration    /    A–B at 55 cm',fontsize=16,weight='bold')
f.savefig('planar.png',dpi=190);f.savefig('planar.pdf')
