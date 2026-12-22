"""S3: hold out continuous two-box layouts and test a frozen clearance radius.

Usage: python3 radius.py --out runs/radius1
Coordinates are in 0.2 m ticks; radii in metres. Only G is evaluated.
The contact flag is simulated swept disk vs square, not a hardware safety claim.
"""
import argparse
import csv
import json
from math import dist, hypot
from pathlib import Path
from random import Random

from scenarios import GOALS
from planner import solve
from motion import simulate

RADII = (0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70)
SEEDS = {'dev': (174403, 611000), 'test': (231109, 721000)}
PER_GOAL, TRIALS = 20, 256


def save(path, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def sample(split):
    layout_seed, motion_base = SEEDS[split]
    rng = Random(layout_seed)
    for i, g in enumerate(GOALS):
        for j in range(PER_GOAL):
            while True:
                a, b = [(rng.uniform(0, 12), rng.uniform(-6, 6)) for _ in range(2)]
                # Reject as a pair. Keep the same endpoint exclusions at all radii.
                if min(dist(c, p) for c in (a, b) for p in ((0, 0), g)) < 3.5:
                    continue
                if max(abs(a[k]-b[k]) for k in (0, 1)) >= 1.5:
                    break
            yield (f'{split}_{i:02}_{j:02}', g, (a, b),
                   motion_base + i*PER_GOAL + j)


def validate(route, goal, boxes, radius):
    """Independent finite-segment and turn checks for non-raster box positions."""
    assert route[0] == (0, 0) and route[-1] == goal
    heading = 1+0j
    for p, q in zip(route, route[1:]):
        assert q[0] in range(0, 13, 2) and q[1] in range(-6, 7, 2)
        leg = complex(*q) - complex(*p)
        assert leg.real > 0 and (heading.conjugate()*leg).real > 0
        for c in boxes:
            # Rotate local segment onto the real axis.
            rel = (complex(*c)-complex(*p))*leg.conjugate()/abs(leg)
            gap = max(0., -rel.real, rel.real-abs(leg))
            assert 0.2*hypot(gap, rel.imag) >= radius-1e-12
        heading = leg


def evaluate(split, cases, radius, records):
    solved = hits = 0
    for sid, goal, boxes, seed in cases:
        route, kind, checks, _, _ = solve(goal, boxes, 'G', radius=radius)
        if route:
            validate(route, goal, boxes, radius)
            _, touched = simulate(route, boxes, seed, n=TRIALS)
            contacts = int(touched.sum())
            hits += contacts
            solved += 1
        records.append(dict(id=sid, radius_m=radius, exit=kind, checks=checks,
                            route_ticks=json.dumps(route), trials=TRIALS if route else 0,
                            contacts=contacts if route else ''))
    n = solved*TRIALS
    passed = hits*100 < n and solved*5 >= len(cases)*4
    return dict(split=split, radius_m=radius, cases=len(cases), solved=solved,
                coverage_pct=100*solved/len(cases), trials=n, contacts=hits,
                contact_pct=100*hits/n if n else '', meets_both=int(passed))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', required=True, type=Path)
    out = ap.parse_args().out
    if not __debug__:
        raise SystemExit('Use normal Python without -O to retain validation.')
    out.mkdir(exist_ok=False, parents=True)
    cases = {split: list(sample(split)) for split in SEEDS}
    assert len({tuple(sorted(b)) for rows in cases.values() for _, _, b, _ in rows}) == 600
    save(out/'radius_cases.csv',
         [dict(id=sid, goal_ticks=json.dumps(g), boxes_ticks=json.dumps(b),
               layout_seed=SEEDS[split][0], motion_seed=seed)
          for split, rows in cases.items() for sid, g, b, seed in rows])
    records = []
    summary = [evaluate('dev', cases['dev'], r, records) for r in RADII]
    frozen = next((s['radius_m'] for s in summary if s['meets_both']), None)
    # Commit the selection on disk before any test execution. No retuning.
    selection = dict(method='G', radius_m=frozen, rule='smallest dev radius with '
                     'solvability >=80% of all scenes and contact <1% of simulated '
                     'trials on solved scenes. No qualifying radius: test not run.',
                     caveat='Swept disk proxy under assumed noise; no safety guarantee.')
    (out/'radius_selection.json').write_text(json.dumps(selection, indent=2)+'\n',
                                              encoding='utf-8')
    if frozen is not None:
        summary.append(evaluate('test', cases['test'], frozen, records))
    save(out/'radius_results.csv', records)
    save(out/'radius_summary.csv', summary)
    print(selection)
    for row in summary:
        print(row)


if __name__ == '__main__':
    main()
