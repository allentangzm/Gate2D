# Gate2D | From lattice geometry to navigation

Can a two-segment construction from lattice geometry help a planner find clear paths? This offline study compares candidate generation, search effort and endpoint error. In 1,200 nonaxial blocked layouts the geometric candidates succeeded immediately in 292 cases versus 224 for random selection. That advantage did not consistently reduce collision checks or endpoint error. Simulation cannot establish hardware performance.

## Hardware calibration and field observations

[Day 2 straight-line calibration](hardware/straight/) covers 15 D1 trials at three commanded distances. The report separates standing video estimates from resting tape readings and includes a script to reproduce the summary. These trials do not evaluate obstacle avoidance.

[Day 3 turn calibration](hardware/turns/) compares onboard heading with video estimates across 30 recorded D1 turns. In all ten 90° trials the late marker angle exceeded the onboard reading in magnitude. The report includes individual trials, measurement limitations and reproducible plots.

[Day 4 static camera calibration](hardware/static/) reports five recordings and a placement repeatability study. All 16 main-field checks met the revised 3 cm limit on the final recording. The separate extension check missed it.

[Day 5 empty-field routes](hardware/empty/) compares 15 selected D1 recordings. All estimated endpoints fell left of the target. The report includes the P46 repeat, measurement limitations and a reproducible sensitivity analysis.

[Day 6 single-box detours](hardware/layout_b/) reports three D1 runs with the same commands. Endpoint error ranged from 11.06 to 38.21 cm. The analysis includes the change in trial order, camera limitations and contact evidence.

[Day 6 two-box trials](hardware/layout_c/) includes a cropped [D1 video](hardware/layout_c/P66.mp4) and a separate sensitivity analysis of 120 Go1 simulations.

[Day 7 field review](hardware/day7/) reconciles 66 original slots and 12 supplementary entries. On 20 completed original routes, 19 video estimates fell left of the target. Formal independent scores remain unavailable. [Run the 1,200-scene demo](hardware/day7/demo/).

## Try it locally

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
- [Current study protocol](validation/v3/study/protocol.md) and [heading correction](validation/v3/study/correction.md). The superseded phase12 code is retained for audit only.
- Research_V2 under validation contains earlier simulations, including MuJoCo source. The archived scripts and notebooks may require separate model assets, packages, historical data or report files. Only the root baseline is packaged for a self-contained replay after dependency installation.
- Notebook outputs and embedded attachments are omitted. No physical trial photos, private manuscript, third-party model bundles or hardware credentials are distributed.

Codex assisted with implementation, analysis, visualization, documentation and preparation of this source snapshot. The snapshot does not reconstruct individual authorship or a development timeline.
