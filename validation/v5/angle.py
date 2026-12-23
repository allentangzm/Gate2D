import numpy as np,csv,math
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
n=1024;x=np.arange(1,n)[None,:];y=np.arange(-n//2,n//2+1)[:,None]
with open('counts.csv','w') as f:
 w=csv.writer(f);w.writerow(['goal_y','pool','acute','bounded'])
 for g in [128,256,384]:
  d=x*(n-x)+y*(g-y);c=abs(x*g-y*n)
  w.writerow([g/n,d.size,(d>0).sum(),((d>0)&(c<=d)).sum()])
rows=list(csv.DictReader(open('extra.csv')))
for r in rows:
 if r['method']=='Cap' and not int(r['legal']):
  i=int(r['id']);a=rows[8*i]
  if int(a['legal']):break
W,g,m,*z=map(float,open('holdout.txt').readlines()[i].split());p=np.array([291,155])/n
q=np.array([1,g])-p
print(i,W,g,p,math.degrees(math.atan2(abs(p[0]*q[1]-p[1]*q[0]),p@q)))
fig,ax=plt.subplots(figsize=(7,5),layout='constrained')
d=x*(n-x)+y*(g*n-y);c=abs(x*g*n-y*n)
ax.contourf(x[0]/n,y[:,0]/n,(d>0).astype(int)+((d>0)&(c<=d)),levels=[-.5,.5,1.5,2.5],colors=['white','#d8e2ef','#99dccc'])
for u,v in zip(z[::2],z[1::2]):
 ax.add_patch(plt.Circle((u,v),.55/W,facecolor='#dd856178',edgecolor='#b04625'))
ax.plot([0,p[0],1],[0,p[1],g],'-o',color='#162c4e',lw=2.4)
ax.set(xlim=(-.03,1.03),ylim=(-.51,.51),aspect='equal',xlabel='Forward / field width',ylabel='Left / field width',title=f'Holdout {i}   |   No clear bend within 45°')
fig.text(.5,.01,'',ha='center');fig.savefig('angle.png',dpi=160)
