"""Freeze 2D-only predictions before any 3D or hardware validation."""
import argparse
from pathlib import Path
import numpy as np
from planner import solve,S
from audit import audit
from motion import simulate
from run import save

def forecast(out):
    out.mkdir(parents=True,exist_ok=False)
    g=(12,2)
    cases=[('direct',[],[S,g]),('early',[],[S,(2,2),g]),('late',[],[S,(10,0),g])]
    for k,boxes in [('B',[(6,1)]),('C',[(4,3),(8,-1)])]:
        path=solve(g,boxes,'G')[0]
        cases.append((k,boxes,path))
    table=[]
    raw=[]
    for i,(label,boxes,path) in enumerate(cases):
        audit(path,g,boxes)
        seed=44000+max(0,i-2)
        e,h=simulate(path,boxes,seed,n=1000)
        table.append(dict(layout=label,seed=seed,goal_ticks=g,boxes_ticks=boxes,path_ticks=path,
                   n=len(e),rmse_cm=np.sqrt(np.mean(e**2)),p95_cm=np.percentile(e,95),contacts=int(h.sum())))
        for j in range(len(e)):
            raw.append(dict(layout=label,trial=j,error_cm=e[j],contact=int(h[j])))
    save(out/'predictions.csv',table)
    save(out/'trials.csv',raw)
    print('Five 2D forecasts saved, no physical measurements.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    forecast(p.parse_args().out)
