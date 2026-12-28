# Gate2D | The 90° Gate

When the straight line is blocked, can a planner pick a clear bend with the smallest possible turn? Gate2D uses lattice geometry to skip impossible bends, then tests how much computation this saves and where the method stops working.

**[Read the research report (PDF)](validation/Gate2D_Final/Gate2D_Research.pdf)** · [Run the offline demo](validation/Gate2D_Final/) · [Verify the benchmark](validation/v6_speed/) · [Watch six D1 runs](hardware/layout_b_v6/D1_V4_V6_overview.mp4)

## D1 follow-up · One box, two routes

The [Layout B field comparison](hardware/layout_b_v6/) follows the original report. In three runs per route, the D1 took **31.39 s** on average for the two-bend V4 path and **21.77 s** for the one-bend V6 path. Two fewer scheduled pauses account for 6 s of the 9.62 s difference. The D1 followed precomputed commands. The [search benchmark](validation/v6_speed/) measures computation separately.

[![Controller timing and all six endpoints. V4 had both the closest and the farthest finish.](hardware/layout_b_v6/D1_comparison.png)](hardware/layout_b_v6/)

Endpoint RMSE was 25.34 cm for V4 and 18.96 cm for V6. [Omitting P61 alone](hardware/layout_b_v6/sensitivity.csv) reverses that ordering. The groups ran on different days, and the operator selected a replacement take for P67. All six selected runs finished with zero reported contacts.

[Side-by-side video](hardware/layout_b_v6/D1_V4_V6_closeup.mp4) · [Trial data](hardware/layout_b_v6/trials.csv) · [Reproduce the results](hardware/layout_b_v6/#reproduce-the-reported-numbers) · [Planned paths and proposed paired study](validation/d1_v6_vs_v4/)

## Main findings

| Experiment | Result | Scope |
|---|---|---|
| One bend, 720 new fields | V6 averaged 0.078 µs versus 0.873 µs for cached Halton + tree. Both solved the same 559 cases. | 1,280 intervals, common C++ implementation. Cached Halton had a lower median. |
| General planning on those fields | V6 + Lazy Theta* averaged 67.2 µs versus 68.6 µs with the Halton + tree shortcut. Both solved 702 cases. | 160 intervals. The fallback allowed more turns and dominated the running time. |
| Nominal one-box layout | The smallest turn was 53.87°. Its centerline passed 0.49 mm beyond the 55 cm exclusion radius. | Modeled margin. Actual body clearance requires separate measurement. |
| D1 field observations | Video placed the marker left of the target on 19 of 20 completed original routes. Endpoint RMSE was 20.52 cm. | The [Day 7 count](hardware/day7/) predates P67–P69. It already includes the three V4 runs used in the follow-up. |

Timings include failures and depend on hardware and scene mix. The study uses local implementations. V6's one-bend rejection leaves longer routes possible. See the [method and proofs](validation/v6/REPORT.md), [measurement limitations](validation/v4/Gate2D_V4.md) and [paired comparisons](validation/v6_speed/results/paired.csv).

## Quick start

Download the repository and open [Explorer.html](validation/Gate2D_Final/demo/Explorer.html) locally to review 360 scenes. For an actual search and correctness check, run the following from the repository root with a C++17 compiler.

```sh
cd validation/Gate2D_Final/demo
clang++ -O3 -std=c++17 review.cpp -o review
./review
```

The demo checks all 360 answers, then repeats the scenes to make the timing measurable. The [separate 720-field study](validation/v6_speed/) includes the raw timings, source, seeds and independent exhaustive reference. All checks run offline.

## How the research developed

- [V4 · From acute decomposition to walking](validation/v4/Gate2D_V4.pdf) compares two mathematical candidates with broader search and separates Go1 simulations from D1 observations.
- [V5 · Spatial search](validation/v5/REPORT.md) tests sample order, angle caps and general graph search.
- [V6 · One-bend optimization](validation/v6/brief/Gate2D_Reviewer_Brief.pdf) uses tangent constraints and forward layers to minimize turn or length. [Numerical correction](validation/v6/correction.md).
- [V6 follow-up · Computing speed](validation/v6_speed/output/pdf/V6_Search_Benchmark.pdf) compares 22 one-bend configurations and 12 general planning configurations. Open the [interactive tables](validation/v6_speed/output/pdf/V6_Search_Benchmark.html) locally.

## Hardware calibration and field observations

[Day 2 straight-line calibration](hardware/straight/) covers 15 D1 trials at three commanded distances. The report separates standing video estimates from resting tape readings and includes a script to reproduce the summary. These trials do not evaluate obstacle avoidance.

[Day 3 turn calibration](hardware/turns/) compares onboard heading with video estimates across 30 recorded D1 turns. In all ten 90° trials the late marker angle exceeded the onboard reading in magnitude. The report includes individual trials, measurement limitations and reproducible plots.

[Day 4 static camera calibration](hardware/static/) reports five recordings and a placement repeatability study. All 16 main-field checks met the revised 3 cm limit on the final recording. The separate extension check missed it.

[Day 5 empty-field routes](hardware/empty/) compares 15 selected D1 recordings. All estimated endpoints fell left of the target. The report includes the P46 repeat, measurement limitations and a reproducible sensitivity analysis.

[Day 6 single-box detours](hardware/layout_b/) reports three D1 runs with the same commands. Endpoint error ranged from 11.06 to 38.21 cm. The analysis includes the change in trial order, camera limitations and contact evidence.

[V6 Layout B pilot](hardware/layout_b_v6/) compares P67–P69 with P61, P63 and P65 using the same endpoint window. Run `python3 -B hardware/layout_b_v6/verify.py` to recheck the public data.

[Day 6 two-box trials](hardware/layout_c/) includes a cropped [D1 video](hardware/layout_c/P66.mp4) and a separate sensitivity analysis of 120 Go1 simulations.

[Day 7 field review](hardware/day7/) reconciles 66 original slots and 12 supplementary entries. On 20 completed original routes, 19 video estimates fell left of the target. Formal independent scores remain unavailable. [Run the 1,200-scene demo](hardware/day7/demo/).

## Original 2D baseline

Download and extract the repository. Open [the simulator](validation/v2/simulator.html) in a browser. To rerun the original 2D baseline from the repository root with Python 3.11 or later, use a fresh environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B reproduce.py
```

Each run writes a new directory under runs and compares outputs with baseline. The original two-box sampling seed is 20261221.

## Source guide

- Start with planner.py, scenarios.py and execution.py. See validation/v1 and validation/v2 for validation and ablations.
- [Earlier V3 protocol](validation/v3/study/protocol.md) and [heading correction](validation/v3/study/correction.md). The superseded phase12 code is retained for audit only.
- Research_V2 under validation contains earlier simulations, including MuJoCo source. The archived scripts and notebooks may require separate model assets, packages, historical data or report files. The newer studies include their own reproduction instructions.
- Notebook outputs and embedded attachments are omitted. The archive includes selected field images and the cropped P66 clip and two silent edits of the Layout B comparison. Raw camera recordings, the private mathematical manuscript, third-party model bundles and hardware credentials are excluded.

Codex assisted with implementation, analysis, visualization, documentation and preparation of this source snapshot. The snapshot does not reconstruct individual authorship or a development timeline.
