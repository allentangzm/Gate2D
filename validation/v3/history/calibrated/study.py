from pathlib import Path
import sys,csv,json,math
import numpy as np
from planner import solve,length,METHODS
from audit import optimal,_far_enough,GRID
from scenarios import scenes
from empirical import walk

def check(p,g,b,r):
    assert p[0]==(0,0) and p[-1]==g
    d=1+0j
    for a,t in zip(p,p[1:]):
        v=complex(*t)-complex(*a)
        assert t in GRID and v.real>0 and (v*d.conjugate()).real>0
        for c in b:
            w=complex(*c)-complex(*a)
            u=max(0,min(1,(w*v.conjugate()).real/(v.real**2+v.imag**2)))
            assert abs(w-u*v)*.2>=r-1e-12
        d=v

def run(out,tag):
    cases=list(scenes())
    if tag=='manifest':
        out.mkdir()
        with (out/'scenes.csv').open('x') as f:
            w=csv.writer(f);w.writerow(['id','goal','boxes','seed'])
            for i,(sid,g,b) in enumerate(cases):w.writerow([sid,json.dumps(g),json.dumps(b),31000+i])
        return
    sd='fit'
    r=.55 if tag=='angle' else int(tag)/100
    with (out/(tag+'.csv')).open('x') as f:
        w=csv.writer(f);w.writerow('id method blocked solved common search exit checks calls expanded length_m ratio stops mse_cm2 hits shape path'.split())
        for i,(sid,g,b) in enumerate(cases):
            results={m:solve(g,b,m,r,sd) for m in METHODS}
            cp=results['C'][0];common=all(v[0] for v in results.values())
            blocked=not all(abs(complex(*c)-complex(*g)*max(0,min(1,(c[0]*g[0]+c[1]*g[1])/(g[0]**2+g[1]**2))))*.2>=r for c in b)
            if tag=='55':
                for m,near in [('A',True),('C',False)]:
                    path=results[m][0]
                    assert math.isclose(length(path) if path else math.inf,optimal(g,b,near))
                q=solve(g,b,'C',zero=True)[0]
                assert bool(q)==bool(cp) and (not q or math.isclose(length(q),length(cp)))
            memo={}
            for m,(p,k,c,a,e) in results.items():
                assert bool(p)==bool(results['A'][0] if m in ('A','B') else cp)
                l=ratio=s=mse=hits=shape=''
                if p:
                    check(p,g,b,r);l=length(p);ratio=l/length(cp);s=len(p)-2
                    assert ratio>=1-1e-10
                    key=tuple(p)
                    if key not in memo:
                        _,err,h,mask=walk(p,b,31000+i,sd=sd)
                        memo[key]=np.mean(err**2),int(h.sum()),int(mask.sum())
                    mse,hits,shape=memo[key]
                w.writerow([sid,m,int(blocked),int(bool(p)),int(common),int(k not in ('shot','direct')),k,c,a,e,l,ratio,s,mse,hits,shape,json.dumps(p)])
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2])
