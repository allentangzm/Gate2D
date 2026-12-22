"""Evaluate fixed paths; sweep execution noise without refitting the planner."""
import json
import numpy as np
from motion import simulate,self_check

def evaluate(out,rows,cases,save):
    self_check()
    methods=('C','D+','E+','G','Pick','H','H0')
    lookup={(r['id'],r['method']):r for r in rows if r['method'] in methods}
    setups=[('reference',3),('bias',3),('correlated',3)]+[('reference',sd) for sd in (0,.5,1,2,4,6)]
    summary=[]
    details=[]
    for mode,sd in setups:
        active=methods if mode=='reference' and sd==3 else ('G','H','H0')
        results={m:[] for m in active}
        for n,(sid,g,boxes) in enumerate(cases):
            if len(boxes)!=2 or not lookup[sid,'C']['blocked']: continue
            memo={}
            for m in active:
                r=lookup[sid,m]
                if not r['solved']: continue
                k=r['path']
                if k not in memo:
                    memo[k]=simulate(json.loads(k),boxes,31000+n,n=256,turn_deg=sd,mode=mode)
                err,hit=memo[k]
                results[m].append((err,hit))
                details.append(dict(id=sid,method=m,mode=mode,sd=sd,trials=len(err),
                                    mse_cm2=np.mean(err**2),contacts=int(hit.sum())))
        for m in active:
            errors,hits=map(np.stack,zip(*results[m]))
            summary.append(dict(mode=mode,sd=sd,method=m,N=len(errors),trials=errors.size,
                                rmse_cm=np.sqrt(np.mean(errors**2)),p95_cm=np.percentile(errors,95),
                                contacts=int(hits.sum()),contact_pct=100*np.mean(hits)))
        print(mode,sd,'| RMSE, contact %:',[(r['method'],round(float(r['rmse_cm']),3),round(float(r['contact_pct']),3)) for r in summary[-len(active):]],flush=True)
    save(out/'execution.csv',summary)
    save(out/'execution_by_scene.csv',details)
