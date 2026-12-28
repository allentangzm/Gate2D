"""Recompute the unpaired D1 pilot from public numerical extracts, offline."""
import csv
import math
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
GROUPS = {"V4": ["P61", "P63", "P65"], "V6": ["P67", "P68", "P69"]}
TRIALS = GROUPS["V4"] + GROUPS["V6"]
GOAL = (240.0, 40.0)


def rows(name):
    with (HERE / (name + ".csv")).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def compare(record, key, value, tolerance=1e-7):
    check(abs(float(record[key]) - value) <= tolerance,
          f"{key}: recorded {record[key]}, recomputed {value}")


def window(samples, record, start):
    """Use a half-open second on the video clock. A blank pair is a missed detection."""
    compare(record, "from_video_s", start)
    compare(record, "to_video_s", start + 1)
    selected = [r for r in samples if start <= float(r["video_s"]) < start + 1]
    points = [(float(r["x_cm"]), float(r["y_cm"])) for r in selected if r["x_cm"]]
    compare(record, "sampled", len(selected))
    compare(record, "used", len(points))
    xy = tuple(median(axis) for axis in zip(*points))
    for key, val in zip(("x_cm", "y_cm"), xy):
        compare(record, key, val, 0.000051)
    return xy


def measure(trial, samples, windows, events):
    name = trial["trial"]
    onset = float(trial["turn_video_s"])
    stop = float(trial["settled_video_s"])
    times = {"start": onset - 1, "end": stop + 2, "late": stop + 2.3}
    pts = {k: window(samples, windows[k], round(t, 3)) for k, t in times.items()}
    relative = tuple(end - start for end, start in zip(pts["end"], pts["start"]))
    for key, value in zip(("forward_cm", "left_cm"), pts["end"]):
        compare(trial, key, value, 0.000051)
    for key, xy in [("error_cm", pts["end"]), ("late_check_cm", pts["late"]),
                    ("start_relative_cm", relative)]:
        compare(trial, key, math.dist(xy, GOAL), 0.000051)

    legs = 3 if name in GROUPS["V4"] else 2
    check([e["action"] for e in events] == ["turn", "walk"] * legs, name)
    starts, releases, settled = [[float(e[k]) for e in events]
                                 for k in ("start", "release", "settled")]
    for i, (a, b, c) in enumerate(zip(starts, releases, settled)):
        check(a < b <= c and (i == 0 or settled[i-1] <= a), name)
    compare(trial, "elapsed_s", releases[-1] - starts[0])
    compare(trial, "through_settling_s", settled[-1] - starts[0])
    compare(trial, "command_intervals_s", sum(b-a for a, b in zip(starts, releases)))
    compare(trial, "scheduled_mid_pauses_s", 3 * (len(events) - 1))


def rmse(group, key="error_cm"):
    return math.sqrt(mean(float(r[key]) ** 2 for r in group))


def summarize(group, ref):
    def avg(key):
        return mean(float(r[key]) for r in group)

    for key, value in {
        "n": len(group),
        "completed": sum(r["status"] == "COMPLETED" for r in group),
        "contacts": sum(int(r["contact"]) for r in group),
        "mean_elapsed_s": avg("elapsed_s"),
        "mean_settled_s": avg("through_settling_s"),
        "mean_command_intervals_s": avg("command_intervals_s"),
        "scheduled_mid_pauses_s": avg("scheduled_mid_pauses_s"),
        "scheduled_cm": avg("scheduled_cm"),
        "rmse_cm": rmse(group),
        "mean_error_cm": avg("error_cm"),
        "median_error_cm": median(float(r["error_cm"]) for r in group),
        "previous_rmse_cm": rmse(group, "previous_cm"),
        "late_rmse_cm": rmse(group, "late_check_cm"),
        "start_relative_rmse_cm": rmse(group, "start_relative_cm"),
        "bias_forward_cm": round(avg("forward_cm") - GOAL[0], 3),
        "bias_left_cm": round(avg("left_cm") - GOAL[1], 3),
    }.items():
        compare(ref, key, value, 0.0000051)
    print(f"{ref['route']}  n={len(group)}  mean {avg('elapsed_s'):.2f} s  "
          f"endpoint RMSE {rmse(group):.2f} cm")
    return avg("elapsed_s"), avg("scheduled_mid_pauses_s")


def main():
    trials, choices = rows("trials"), rows("selection")
    check([r["trial"] for r in trials] == TRIALS, "Trial IDs")
    check([r["trial"] for r in choices if r["include"] == "1"] == TRIALS, "Selection")
    check(len(choices) == 7 and [(r["order"], r["include"]) for r in choices
          if r["trial"] == "P67"] == [("1", "0"), ("2", "1")], "P67 replacement")
    samples, windows, events = rows("samples"), rows("windows"), rows("events")
    check((len(samples), len(windows), len(events)) == (414, 18, 30), "Input counts")
    check(len({(r["trial"], r["frame"]) for r in samples}) == len(samples), "Duplicate frame")
    check(all(bool(r["x_cm"]) == bool(r["y_cm"]) for r in samples), "Partial coordinates")
    for trial in trials:
        name = trial["trial"]
        check(name in GROUPS[trial["route"]], name)
        measure(trial, [r for r in samples if r["trial"] == name],
                {r["stage"]: r for r in windows if r["trial"] == name},
                [r for r in events if r["trial"] == name])

    refs = rows("summary")
    check([r["route"] for r in refs] == list(GROUPS), "Route order")
    groups = [[r for r in trials if r["route"] == route] for route in GROUPS]
    (a, pa), (b, pb) = [summarize(g, ref) for g, ref in zip(groups, refs)]
    print(f"V4 minus V6  {a-b:.2f} s  scheduled pauses {pa-pb:.2f} s  remainder {a-b-pa+pb:.2f} s")
    sensitivity = rows("sensitivity")
    check([r["omitted"] for r in sensitivity] == ["none"] + TRIALS, "Omission order")
    for ref in sensitivity:
        kept = [[r for r in g if r["trial"] != ref["omitted"]] for g in groups]
        left, right = map(rmse, kept)
        for route, group in zip(GROUPS, kept):
            compare(ref, "n_" + route, len(group))
            compare(ref, route + "_rmse_cm", rmse(group), 0.000051)
        compare(ref, "V4_minus_V6_cm", left - right, 0.000051)
        if ref["omitted"] == "P61":
            print(f"Omit P61  V4 {left:.2f} cm  V6 {right:.2f} cm")
    print("PASS: selection, marker medians, event times, summaries and leave-one-out results")


if __name__ == "__main__":
    main()
