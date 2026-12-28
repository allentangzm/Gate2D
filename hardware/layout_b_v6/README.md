# D1 field comparison | One box, two routes

[49-second overview](D1_V4_V6_overview.mp4) · [Side by side, 2 min 01 s](D1_V4_V6_closeup.mp4) · [Offline viewer](index.html) · [Trial data](trials.csv) · [Verification script](verify.py)

**Every selected one-bend run finished sooner than every two-bend run.** The slowest V6 run took 22.00 s and the quickest V4 run took 31.25 s. V4 produced both the closest and the farthest finishes. Each route completed three selected trials with zero reported contacts.

The D1 followed two precomputed paths on different days. The one-bend route averaged **9.62 seconds less per run**, including **6 seconds less scheduled pause time**. Removing P61 alone reverses the ranking by endpoint error. This six-run pilot measures execution time. See the [separate desktop benchmark](../../validation/v6_speed/) for search time.

![V4 took 31.39 s on average and V6 took 21.77 s. All six endpoints passed the goal in the forward direction.](D1_comparison.png)

## How the routes were chosen

The historical V4 route had bends at (80, 80) and (200, 80) cm. For the same nominal start and goal, V6 chose (109, 89) cm. The one-bend search minimized the turn angle while keeping the planned centerline at least 60 cm from the box center. The [exhaustive check](../../validation/d1_v6_vs_v4/results/exhaustive.csv) found two tied minima among 5,638 feasible bends on the 1 cm grid. The chosen one passed on the same side as V4. The [registration extract](plan.json) lists the planned V6 lengths and holds.

The [original design](../../validation/d1_v6_vs_v4/) also proposes ten randomized pairs with a virtual obstacle. Those slots remain empty. This follow-up uses a physical box, three historical V4 runs and three selected V6 runs. It shares the V4 observations with the [original Layout B report](../layout_b/).

## What the six recordings show

| Trial | Route | Time (s) | Forward (cm) | Left (cm) | Fixed-goal error (cm) |
|---|---|---:|---:|---:|---:|
| P61 | V4 | 31.62 | 255.41 | 74.17 | 37.49 |
| P63 | V4 | 31.31 | 250.92 | 44.35 | 11.75 |
| P65 | V4 | 31.25 | 254.13 | 53.54 | 19.57 |
| P67 | V6 | 22.00 | 244.40 | 62.17 | 22.61 |
| P68 | V6 | 21.59 | 251.28 | 29.25 | 15.59 |
| P69 | V6 | 21.72 | 249.08 | 55.57 | 18.03 |

The coordinates are standing back-marker positions from E. The fixed target is 240 cm forward and 40 cm left. All six markers overshot in the forward direction. The mean forward offset was +13.49 cm for V4 and +8.26 cm for V6. Mean lateral offset was +17.36 cm for V4 and +9.00 cm for V6, with left positive.

| Measure | V4 | V6 |
|---|---:|---:|
| Scheduled travel | 289.71 cm | 280.58 cm |
| Interior bends | 2 | 1 |
| Walk commands | 3 | 2 |
| Scheduled pauses before the last release | 5 × 3 s | 3 × 3 s |
| Mean first command to last release | 31.39 s | 21.77 s |
| Mean first command to final settling | 31.94 s | 22.27 s |
| Mean summed turn and walk command intervals | 12.77 s | 10.58 s |
| Mean radial error | 22.94 cm | 18.74 cm |
| Median radial error | 19.57 cm | 18.03 cm |
| Fixed-goal endpoint RMSE | 25.34 cm | 18.96 cm |
| RMSE with measurement window shifted 0.30 s later | 25.39 cm | 18.95 cm |
| Exploratory start-relative RMSE | 41.19 cm | 34.35 cm |

**Time.** V6 reduced scheduled travel by 9.13 cm (3.15%) and mean elapsed time by 9.62 s (30.7%). The schedules differ by 6 s of intermediate pauses. After subtracting the scheduled pauses from each route, a 3.62 s difference remains, including settling and command overhead. Summed command intervals differ by 2.19 s. Controller intervals measure time between issuing and releasing a command. Physical movement can continue after release. The two experiments used precomputed sequences, so this comparison provides no measurement of search speed or online replanning.

**Accuracy.** Fixed-goal RMSE was 6.38 cm lower for V6 (25.2%). The median distance differed by only 1.54 cm. The [leave-one-out check](sensitivity.csv) changes the ordering when P61 alone is omitted. The other two V4 trials then have an RMSE of 16.14 cm, versus 18.96 cm for the three V6 trials. P61 remains in the primary result. With three selected observations per route, different days and no randomized pairing, the comparison supports a follow-up experiment rather than a general accuracy claim.

## Measurement and selection

The D1 ran the V4 route on 22 December 2026 and the V6 route on 23 December. The runs share a controller digest, starting pose description, protection setting in the launch records and box description. The large box was nominally centered at (120, 20) cm with dimensions 35 × 23 × 12.5 cm. The launch records list front avoidance as off. The recorded conditions do not establish precise placement, continuous clearance or actual sensor state. For P65, the operator later confirmed there was no contact. The other five records carry contact code 0. No safety inference follows from this small sample.

The operator selected the second P67 recording to replace the first. The first take remains in the private archive and is excluded from the calculations. There are seven physical recordings for these six slots. The [selection ledger](selection.csv) distinguishes them. The videos group trials by recording order. The columns do not represent matched pairs.

**Timing and alignment.** Each video starts from a standing pose 0.8 s before its estimated first visible turn. The displayed clock is relative to that visual anchor. Original speed and intermediate pauses are preserved. Each view freezes 2.5 s after that robot settles, marked FRAME HELD. There is no shared device and camera timecode. The command bars in the close-up video align the first logged command to the estimated first turn. Exact elapsed times come from the controller clock, independent of video alignment. The V4 and V6 terminal holds of 30 and 15 s are excluded. In the close-up video the three views start at 00:05, 00:41 and 01:17. Both videos are silent, cropped to the field and rendered at 1080p, 30 fps.

**Common endpoint method.** The previous V4 report used the 43-second frame and obtained 25.51 cm RMSE. The original is preserved. The new analysis remeasures V4 from original video, then recomputes V6 from its archived per-frame observations. For each trial it uses the median x and y of the marker from 2 to 3 seconds after visible settling. The same fixed nominal 40 cm marker plane, Day 4 field geometry, SIFT, MAGSAC and OpenCV seed 47 were used. Crop positions were identified from each recording. A dark quadrilateral detector located the marker. The goal error is the Euclidean distance to (240, 40) cm. RMSE is the square root of the mean squared distance over the three selected trials in each group.

Accepted endpoint frames were 30/30, 23/30, 30/30, 30/30, 29/30 and 30/30, respectively. Missed detections were omitted. All six selected trials contributed endpoints. Every finish was inside the calibration polygon. All standing starts were 3.75–5.13 cm outside it. The start-relative analysis translates the target by the measured standing start and relies on extrapolation. Paper height, tilt, calibration and timing limit absolute accuracy. The short windows quantify within-clip variation. Shared calibration errors can affect all frames together.

**Next test.** Match hold schedules and starting pose, randomize execution order within sessions and obtain an independent surveyed endpoint. This would help distinguish the effect of route geometry from extra pauses and session drift.

[Route summaries](summary.csv) · [Video windows](windows.csv) · [Device events](events.csv) · [Sensitivity](sensitivity.csv)

## Reproduce the reported numbers

Run this command from the repository root with Python 3.9 or later. The script uses only the standard library and leaves the data unchanged.

```sh
python3 -B hardware/layout_b_v6/verify.py
```

The script checks the selected takes, 18 observation windows, 30 controller events, both route summaries and all six leave-one-out comparisons. Expect 31.39 and 21.77 s for mean execution time and 25.34 and 18.96 cm for endpoint RMSE, in V4 and V6 order. Group summaries use trial distances rounded to four decimal places.

- [Marker samples](samples.csv) contain 414 distinct frame observations across the six selected clips. Blank coordinates indicate missed detections. Of 180 samples in the main endpoint windows, 172 yielded a marker. The later check overlaps the primary window by 0.70 s. The published decimals support numerical replay and do not imply that level of physical precision.
- [Window times](windows.csv) and the visual turn and settling times in [trials.csv](trials.csv) refer to each original video. [Controller events](events.csv) use each device log's clock, in seconds. The time origins differ.
- The public verification starts from projected marker coordinates and extracted controller events. Camera registration, calibration margins, contact reports and the logged setup are supplied observations. Raw recordings, original telemetry and controller programs stay outside this release.

For local playback, download the folder with both MP4 files and open [index.html](index.html) in a browser. The videos show the same six trials in two formats.

Ziming Tang supplied the mathematical work. The team supplied field recordings and experiment context. Codex assisted with evidence matching, image registration, calculations, video editing, verification and writing.
