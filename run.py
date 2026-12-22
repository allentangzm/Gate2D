"""Run from project root: python3 run.py --out runs/r1. Never overwrite old results."""
import argparse,csv,json,platform
from pathlib import Path
from math import isclose,isfinite
import numpy as np
from scenarios import scenes
from planner import METHODS,score,solve,length
from audit import audit,optimal,_far_enough

def save(file,rows):
    with file.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def benchmark(out):
    cases=list(scenes())
    assert len(cases)==4315 and len(set((g,b) for _,g,b in cases))==4315
    save(out/'scenes.csv',[dict(id=i,goal=json.dumps(g),boxes=json.dumps(b),seed=31000+n)
                            for n,(i,g,b) in enumerate(cases)])
    rows=[]
    for n,(sid,g,boxes) in enumerate(cases):
        direct=all(_far_enough((0,0),g,c) for c in boxes)
        ref=optimal(g,boxes)
        near=optimal(g,boxes,True)
        scores=[]
        for m in METHODS:
            p,exit_kind,k,calls,exp=solve(g,boxes,m)
            target=near if m=='A' else ref
            assert bool(p)==isfinite(target),(sid,m,p,target)
            if p:
                audit(p,g,boxes)
                L=length(p)
                if m in ('C','A','D'): assert isclose(L,target,abs_tol=1e-9)
                assert L+1e-9>=ref
                scores.append(score(p))
                if m=='H0': assert scores[-1]<=min(scores)+1e-10
            rows.append(dict(id=sid,box_count=len(boxes),blocked=int(not direct),method=m,
               solved=int(bool(p)),exit=exit_kind,checks=k,calls=calls,expanded=exp,
               length_m=L if p else '',excess_pct=100*(L/ref-1) if p else '',
               stops=len(p)-2 if p else '',predicted_cm=100*np.sqrt(scores[-1]) if p else '',
               path=json.dumps(p)))
    save(out/'routes.csv',rows)
    return rows,cases

def planning_summary(out,rows):
    table=[]
    for b in (1,2):
        for filt in ('all','blocked'):
            sub=[r for r in rows if r['box_count']==b and (filt=='all' or r['blocked'])]
            for m in METHODS:
                v=[r for r in sub if r['method']==m]
                ok=[r for r in v if r['solved']]
                means={f:np.mean([r[f] for r in (v if f in ('checks','calls','expanded') else ok)])
                       for f in ('checks','calls','expanded','excess_pct','stops','length_m')}
                table.append(dict(box_count=b,subset=filt,method=m,N=len(v),solved=len(ok),
                     shots=sum(r['exit']=='shot' for r in v),**means))
                if b==1 and filt=='blocked' and m in ('D','E','F'):
                    assert (len(v),table[-1]['shots'],round(means['checks'],2))=={
                      'D':(531,0,89.56),'E':(531,90,80.19),'F':(531,180,67.81)}[m]
    save(out/'planning.csv',table)
    for r in table:
        if r['subset']=='blocked':
            print('{box_count} {method:5} {solved}/{N} checks={checks:.2f} excess={excess_pct:.3f}%'.format(**r))
    # Resample the paired scenes within each goal, not individual noisy walks.
    stats=[]
    rng=np.random.default_rng(7619)
    for subset in ('all','blocked'):
        v=[r for r in rows if r['box_count']==2 and (subset=='all' or r['blocked'])]
        for base in ['D+','E+','F']:
            pair={m:{r['id']:r['checks'] for r in v if r['method']==m} for m in [base,'G']}
            ids=sorted(pair['G'])
            a=np.array([[pair[base][i],pair['G'][i]] for i in ids])
            totals=np.zeros((2000,2))
            for key in sorted(set(i.split('_')[1] for i in ids)):
                block=a[[i.split('_')[1]==key for i in ids]]
                totals+=block[rng.integers(len(block),size=(2000,len(block)))].sum(axis=1)
            lo,hi=np.percentile(100*(1-totals[:,1]/totals[:,0]),[2.5,97.5])
            stats.append(dict(subset=subset,baseline=base,N=len(ids),
                savings_pct=100*(1-a[:,1].sum()/a[:,0].sum()),low=lo,high=hi))
    save(out/'paired.csv',stats)
    print(stats,flush=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--planning-only',action='store_true')
    args=ap.parse_args()
    if not __debug__: raise SystemExit('Run without -O: integrity checks are required.')
    args.out.mkdir(exist_ok=False,parents=True)
    print('Python',platform.python_version(),'NumPy',np.__version__,flush=True)
    rows,cases=benchmark(args.out)
    planning_summary(args.out,rows)
    if not args.planning_only:
        from execution import evaluate
        evaluate(args.out,rows,cases,save)
    print('Complete:',args.out)
if __name__=='__main__': main()
