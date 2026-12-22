"""Recompute descriptive statistics from rounded, trial-level measurements."""
import csv
from pathlib import Path
from statistics import mean, stdev

with Path(__file__).with_name("measurements.csv").open(newline="") as source:
    rows = list(csv.DictReader(source))
assert [r["trial"] for r in rows] == [f"P{i:02}" for i in range(1, 16)]
print("| Command (cm) | Video n | Video mean (cm) | Sample SD (cm) | Tape n | Tape mean (cm) |")
print("|---:|---:|---:|---:|---:|---:|")
for target in (40, 120, 200):
    group = [r for r in rows if int(r["command_cm"]) == target]
    video = [float(r["standing_video_cm"]) for r in group]
    tape = [float(r["resting_tape_cm"]) for r in group if r["resting_tape_cm"]]
    assert len(video) == 5
    print(f"| {target} | {len(video)} | {mean(video):.2f} | {stdev(video):.2f} | {len(tape)} | {mean(tape):.2f} |")
