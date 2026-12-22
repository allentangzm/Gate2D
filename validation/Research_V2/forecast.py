import csv,json,sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from planner import solve,S,METHODS,candidates,clearance
from study import check
from simulate import walk
from audit import audit
out=Path(sys.argv[1])
g=(12,2)
layouts={'Empty':(), 'A':((6,4),),'B':((6,1),),'C':((4,3),(8,-1)),'D':((6,-4),(6,0),(6,4))}
def valid(v,b):
    return all(clearance(a,t,c)>=.55 for a,t in zip(v,v[1:]) for c in b)
with (out/'layouts.csv').open('x') as f:
 w=csv.writer(f);w.writerow(['layout','boxes','direct','late','early','method','checks','path'])
 for label,b in layouts.items():
    paths=[ [S,g] ]+[[S,t,g] for t in candidates(S,g,False)]
    flags=[valid(v,b) for v in paths]
    print(label,flags)
    for m in METHODS:
        p,k,c,_,_=solve(g,b,m)
        if p:audit(p,g,b)
        if label=='D':assert p is None
        if label=='C' and m in ('C','A'):assert bool(p)==(m=='C')
        if label=='B' and m=='G':assert not any(flags) and len(p)==4
        w.writerow([label,json.dumps(b),*flags,m,c,json.dumps(p)])
with (out/'floor.csv').open('x') as f:
 w=csv.writer(f);w.writerow('name h_cm p_cm q_cm criterion_cm2 valid targets'.split())
 for name,h,p,q in [('square',40,40,0),('diagonal_scaled',40,20,-20),('shear',40,15,-20)]:
    assert -h/2<=q<=0
    ok=0
    for j in range(2,7):
     for i in range(-3,4):
        k=int(np.sign(i))
        ok+=p*p*(j-1)+(h*k+q)*(h*(i-k)+q*(j-1))>0
    w.writerow([name,h,p,q,p*p+q*q+h*q,ok,35])
    print(name,ok)
print('Day 4 aligned RMSE cm')
for t in [(2,2),(6,0)]:
 p=[S,t,(8,2)]
 err=walk(p,[],20261221,100000,aligned=True)[1]
 v=float(np.sqrt(np.mean(err**2)))
 print(t,v)
 assert abs(v-(7.5 if t==(2,2) else 5))<.25
fig,axes=plt.subplots(1,5,figsize=(13,3.6),sharey=True)
with (out/'forecast.csv').open('x') as f,(out/'endpoints.csv').open('x') as raw:
 w=csv.writer(f);w.writerow('case seed boxes path rmse_cm p95_cm hits trials'.split())
 z=csv.writer(raw);z.writerow('case trial x_m y_m error_cm hit'.split())
 for i,name in enumerate(['Direct','Early','Late','B','C']):
    b=layouts.get(name,())
    p=[[S,g],[S,(2,2),g],[S,(10,0),g]][i] if i<3 else solve(g,b,'G')[0]
    audit(p,g,b)
    seed=44000+max(0,i-2)
    end,e,h,_=walk(p,b,seed,1000)
    w.writerow([name,seed,json.dumps(b),json.dumps(p),np.sqrt(np.mean(e**2)),np.percentile(e,95),h.sum(),len(e)])
    for j,v in enumerate(end):z.writerow([name,j,v.real,v.imag,e[j],int(h[j])])
    ax=axes[i];ax.scatter(end.real,end.imag,c=np.where(h,'#b94618','#007970'),s=3,alpha=.42)
    ax.plot(2.4,.4,'k+',ms=11);ax.set(xlim=(1.8,3),ylim=(-.6,1.4),title=name,xlabel='x (m)')
axes[0].set_ylabel('y (m)')
fig.suptitle('S4   /   Provisional 2D forecasts   •   1,000 walks per route',weight='bold')
fig.subplots_adjust(bottom=.25,top=.78)
fig.text(.065,.04,'Assumed noise only. Orange marks a center-distance hit. Black crosses mark the target. No 3D or physical data.')
fig.savefig(out/'forecast.png',dpi=240)
