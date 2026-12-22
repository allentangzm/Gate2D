"""S7/S8 geometry supplements. Run: python3 angles.py --out new_directory

S7 exhausts intermediate lattice nodes on a finite, empty 7x7 grid. It does
not test a particular closed-form split or prove an infinite-lattice theorem.
S8 compares minimum length under different intermediate-turn rules on a
fixed finite graph. It does not measure A* pruning or planner runtime.
"""
import argparse
import csv
import math
from pathlib import Path

from audit import _graph, _far_enough
from scenarios import scenes


def empty_floor_test(folder):
    # Geometry in integer cm, so a right angle has exactly zero dot product.
    floors = [('square',40,40,0), ('pass_shear',40,30,-20),
              ('critical',40,20,-20), ('fail',40,15,-20)]
    with (folder/'S7_empty.csv').open('x',newline='') as f:
        w=csv.writer(f)
        w.writerow(['floor','h_cm','p_cm','q_cm','test_cm2','goal_col','goal_row',
                    'acute_split_count','best_turn_deg','best_col','best_row'])
        for name,h,p,q in floors:
            criterion = p*p + q*q + h*q
            count=0
            for j in range(2,7):
                for i in range(-3,4):
                    options=[]
                    for r in range(1,j):
                        for k in range(-3,4):
                            x,y=r*p,k*h+r*q
                            u,v=(j-r)*p,(i-k)*h+(j-r)*q
                            dot=x*u+y*v
                            angle=math.degrees(math.atan2(abs(x*v-y*u),dot))
                            options.append((angle,k,r,dot))
                    theta,col,row,_ = min(options)
                    valid=sum(dot>0 for _,_,_,dot in options)
                    count+=bool(valid)
                    w.writerow([name,h,p,q,criterion,i,j,valid,round(theta,8),col,row])
            print(f'S7 {name}: test={criterion} cm^2, {count}/35 have an acute split')


LIMITS = ('lt90','le60','le45','le30')


def lengths(goal, boxes):
    """DP over last edges; positive dot rejects all right/obtuse turns.
    For non-initial turns compare tan²(angle) exactly against 3, 1, 1/3.
    Keep four optimal prefix costs per last edge; share only edge geometry.
    """
    graph = _graph(goal,False)
    labels=[[] for _ in graph]
    labels[0]=[(1,0,[0.]*4)]
    for i,(a,moves) in enumerate(graph):
        if not labels[i]:
            continue
        for j,b,x,y,step in moves:
            if not all(_far_enough(a,b,c) for c in boxes):
                continue
            best=[math.inf]*4
            for dx,dy,costs in labels[i]:
                dot=dx*x+dy*y
                if dot<=0:
                    continue
                cross2=(dx*y-dy*x)**2
                dot2=dot**2
                # No cap on the initial heading change. Increasingly tight caps.
                n=4 if i==0 or 3*cross2<=dot2 else (
                    3 if cross2<=dot2 else 2 if cross2<=3*dot2 else 1)
                for m in range(n):
                    if costs[m]+step<best[m]:
                        best[m]=costs[m]+step
            if math.isfinite(best[0]):
                labels[j].append((x,y,best))
    return [min((v[k] for _,_,v in labels[-1]), default=math.inf)*.2 for k in range(4)]


def turn_test(folder):
    results=[]
    with (folder/'S8_lengths.csv').open('x',newline='') as f:
        w=csv.writer(f)
        w.writerow(['scene','boxes']+[s+'_m' for s in LIMITS])
        for sid,goal,boxes in scenes():
            row=lengths(goal,boxes)
            assert all(x<=y+1e-10 for x,y in zip(row,row[1:]))
            results.append(row)
            w.writerow([sid,len(boxes)]+[round(x,10) if math.isfinite(x)
                                            else 'NO_ROUTE' for x in row])
    assert len(results)==4315
    with (folder/'S8_summary.csv').open('x',newline='') as f:
        w=csv.writer(f)
        w.writerow(['rule','total','solved','unsolved','mean_ratio_vs_lt90_common'])
        for k,rule in enumerate(LIMITS):
            ratios=[r[k]/r[0] for r in results if math.isfinite(r[k])]
            ratio=math.fsum(ratios)/len(ratios)
            w.writerow([rule,len(results),len(ratios),len(results)-len(ratios),ratio])
            print(f'S8 {rule}: {len(ratios)}/{len(results)}, mean ratio {ratio:.6f}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True,type=Path)
    folder=parser.parse_args().out
    folder.mkdir(parents=True,exist_ok=False)
    empty_floor_test(folder)
    turn_test(folder)
