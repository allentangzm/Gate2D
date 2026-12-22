"""S6: exploratory 2D scaling study. Run as a standalone Python process.

Each side n spans (n-1)*0.4 m. Coordinates are integer ticks of 0.2 m.
The 15 original target positions scale with floor side; equal repetitions.
Box counts 2, 7, 15 approximate constant density, not exact equality.
For repeatable nested clutter, smaller counts are prefixes of a four-box
placement on the 7x7 floor. Sample placements sequentially without overlap;
this is not uniform sampling over all possible unordered box sets.
"""
import argparse
import csv
import json
from contextlib import contextmanager
from math import dist
from pathlib import Path
from random import Random
from statistics import mean

import planner

METHODS = ('C', 'D+', 'E+', 'G')
# Size, number of repeats for each of 15 goals, box counts.
DESIGN = ((7,8,(1,2,3,4)), (13,8,(7,)), (19,4,(15,)))


@contextmanager
def grid(n):
    """Clear precomputed neighbours and choices on both transitions."""
    def change(nodes):
        planner.NODES = nodes
        planner.successors.cache_clear()
        planner.candidates.cache_clear()
    prev = planner.NODES
    change(tuple((x,y) for x in range(0,2*n,2) for y in range(1-n,n,2)))
    try:
        yield
    finally:
        change(prev)


def layouts(n, repeats, counts):
    scale = (n-1)//6
    for k in range(15*repeats):
        goal = (scale*(8+2*((k%15)//5)), scale*(-4+2*(k%5)))
        seed = 60270000 + n*1000 + k
        rnd = Random(seed)
        boxes = []
        while len(boxes)<max(counts):
            p = rnd.randint(0,2*n-2), rnd.randint(1-n,n-1)
            if min(dist(p,(0,0)), dist(p,goal)) < 2.75:
                continue
            if any(max(abs(p[0]-x),abs(p[1]-y))<1.5 for x,y in boxes):
                continue
            boxes.append(p)
        for count in counts:
            yield seed,goal,tuple(boxes[:count])


def legal_segment(a,b,c):
    """Integer check of distance >= 11/4 ticks, including endpoints."""
    v = complex(*b)-complex(*a)
    w = complex(*c)-complex(*a)
    proj = (v.conjugate()*w).real
    vv = (v.conjugate()*v).real
    if proj<=0 or proj>=vv:
        x,y = a if proj<=0 else b
        return 16*((c[0]-x)**2+(c[1]-y)**2) >= 121
    return 16*(v.conjugate()*w).imag**2 >= 121*vv


def validate(path,g,boxes,n):
    assert path[0]==(0,0) and path[-1]==g
    heading = 1+0j
    for a,b in zip(path,path[1:]):
        assert a[0]<b[0]<=2*n-2 and abs(b[1])<=n-1 and not (b[0]%2 or b[1]%2)
        step=complex(*b)-complex(*a)
        assert (heading.conjugate()*step).real>0
        assert all(legal_segment(a,b,c) for c in boxes)
        heading=step


def run(n,repeats,counts):
    rows=[]
    with grid(n):
        for seed,g,boxes in layouts(n,repeats,counts):
            blocked = not all(legal_segment((0,0),g,c) for c in boxes)
            for method in METHODS:
                p,kind,checks,calls,states = planner.solve(g,boxes,method)
                length = planner.length(p) if p else None
                if method=='C':
                    optimum=length
                assert bool(length)==bool(optimum)
                if p:
                    validate(p,g,boxes,n)
                    assert length>=optimum-1e-9
                rows.append(dict(n=n,boxes=len(boxes),seed=seed,goal=json.dumps(g),
                     centres=json.dumps(boxes),blocked=int(blocked),method=method,
                     solved=int(bool(p)),exit=kind,checks=checks,calls=calls,
                     expanded=states,length_m=length,
                     excess_pct=100*(length/optimum-1) if p else None,path=json.dumps(p)))
    return rows


def summarize(rows,n,counts):
    for k in counts:
        for subset in ('all','blocked'):
            selected=[r for r in rows if r['boxes']==k and (subset=='all' or r['blocked'])]
            for m in METHODS:
                data=[r for r in selected if r['method']==m]
                ok=[r for r in data if r['solved']]
                yield dict(n=n,box_count=k,subset=subset,method=m,
                           N=len(data),solved=len(ok),start_shots=sum(r['exit']=='shot' for r in data),
                           checks=mean(r['checks'] for r in data) if data else None,
                           mean_m=mean(r['length_m'] for r in ok) if ok else None,
                           excess_pct=mean(r['excess_pct'] for r in ok) if ok else None)


def save(path,rows):
    with path.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True,type=Path)
    folder=parser.parse_args().out
    if not __debug__:
        raise SystemExit('Do not disable assertions.')
    folder.mkdir(parents=True,exist_ok=False)
    data,summary=[],[]
    for n,repeats,counts in DESIGN:
        rows=run(n,repeats,counts)
        data.extend(rows)
        summary.extend(summarize(rows,n,counts))
        print(n,'x',n,':',len(rows)//len(METHODS),'scenes validated',flush=True)
    save(folder/'scaling_routes.csv',data)
    save(folder/'scaling.csv',summary)


if __name__ == '__main__':
    main()
