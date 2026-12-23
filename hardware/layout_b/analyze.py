"""Recompute field errors from published coordinates. Python standard library."""
import csv
import math
import statistics
from pathlib import Path

with Path(__file__).with_name("trials.csv").open() as source:
    rows = list(csv.DictReader(source))
assert [r["trial"] for r in rows] == ["P61", "P63", "P65"]
errors = []
for r in rows:
    assert r["status"] == "COMPLETED"
    dx = float(r["x_cm"]) - 240
    dy = float(r["y_cm"]) - 40
    error = math.hypot(dx, dy)
    assert round(error, 2) == float(r["error_cm"])
    print(f"{r['trial']}  forward {dx:+.2f}  left {dy:+.2f}  error {error:.2f} cm")
    errors.append(error)

def rms(values):
    return math.sqrt(statistics.mean(x*x for x in values))

known = [int(r["contact"]) for r in rows if r["contact"] != ""]
print(f"Reported contacts {sum(known)}/{len(known)}")
print(f"Mean radial error {statistics.mean(errors):.2f} cm")
print(f"RMSE {rms(errors):.2f} cm")
print(f"Later hold RMSE {rms(float(r['later_error_cm']) for r in rows):.2f} cm")
