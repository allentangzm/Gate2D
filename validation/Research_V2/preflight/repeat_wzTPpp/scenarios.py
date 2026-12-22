"""Reproducible geometries, 0.20 m per integer unit."""
from itertools import combinations
from random import Random
from math import dist

SEED = 20261221
GOALS = [(x,y) for x in (8,10,12) for y in range(-4,5,2)]
CENTRES = [(x,y) for x in range(13) for y in range(-6,7)]

def scenes():
    rng = Random(SEED)
    for i, g in enumerate(GOALS):
        eligible = [c for c in CENTRES if min(dist(c,(0,0)),dist(c,g)) >= 2.75]
        for j,c in enumerate(eligible):
            yield f'one_{i:02}_{j:03}',g,(c,)
        pairs = [(a,b) for a,b in combinations(eligible,2)
                 if max(abs(a[k]-b[k]) for k in (0,1)) >= 1.5]
        for j,boxes in enumerate(rng.sample(pairs,150)):
            yield f'two_{i:02}_{j:03}',g,boxes

if __name__ == '__main__':
    data = list(scenes())
    assert len({(g,boxes) for _,g,boxes in data}) == len(data)
    assert [sum(len(boxes)==n for _,_,boxes in data) for n in (1,2)] == [2065,2250]
    print('Scene checks passed.')
