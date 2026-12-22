from design import *
import matplotlib.pyplot as plt
def graph(compare=False):
 rows=read('draws.csv');test=read('trials.csv') if compare else []
 fig,axes=plt.subplots(1,5,figsize=(14,4.8),sharey=True)
 for a,name in zip(axes,json.loads(Path('plan.json').read_text())):
  for data,col,size,alpha in [(rows,'#158279',6,.20),(test,'#b04115',23,.9)]:
   xy=np.array([[float(t[k]) for k in ('x','y')] for t in data if t['case']==name])
   if len(xy):a.scatter(*xy.T,s=size,color=col,alpha=alpha,edgecolors='none')
  a.scatter(2.4,.4,marker='+',s=130,color='black')
  a.set(title=name,xlabel='x (m)',xlim=(1.4,3.4),ylim=(-1,1.8),aspect='equal')
  a.grid(alpha=.2)
 axes[0].set_ylabel('y (m)')
 fig.suptitle('Go1   /   '+('Frozen forecast and MuJoCo endpoints' if compare else 'Calibrated planar forecast before evaluation'),weight='bold',fontsize=16)
 fig.text(.09,.04,'Teal: 1,000 simulated 2D endpoints     '+('Orange: 20 MuJoCo trials     ' if compare else '')+'Cross: target     |     No hardware measurements')
 fig.subplots_adjust(bottom=.18,top=.86,left=.07,right=.98)
 fig.savefig('overlay.png' if compare else 'forecast.png',dpi=220)
if __name__=='__main__':graph()
