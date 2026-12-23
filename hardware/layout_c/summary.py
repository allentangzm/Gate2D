import csv
from math import sqrt
from statistics import mean

with open('simulation.csv') as source:
    rows = list(csv.DictReader(source))

assert len(rows) == 120
for scene, route in sorted({(r['scene'], r['route']) for r in rows}):
    group = [r for r in rows if (r['scene'], r['route']) == (scene, route)]
    assert sorted(int(r['seed']) for r in group) == list(range(2026122300, 2026122320))
    hits = sum(int(r['hit']) for r in group)
    rmse = sqrt(mean(float(r['error_cm'])**2 for r in group))
    print(scene, route, f'{hits}/20 contacts, RMSE {rmse:.2f} cm')
