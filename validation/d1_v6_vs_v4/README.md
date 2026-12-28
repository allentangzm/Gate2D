# Gate2D | D1 comparison of the V4 and V6 routes

**Study status.** The desktop checks are complete. The proposed ten randomized pairs remain unrecorded. A [separate hardware pilot](../../hardware/layout_b_v6/) compares three selected V6 runs with the three historical V4 runs. It used a physical box on different days and leaves the paired sheets here blank.

Open [the interactive figure](D1_V4_vs_V6.html) locally to compare the planned paths.

## Question and scope

Can replacing the V4 two-bend detour with one acute V6 bend reduce endpoint error on the same D1 without increasing entries into a virtual exclusion disk? The comparison is between two complete routes. Length, initial heading change, final leg, final heading and pause count can all affect the answer. This single, previously studied scene is an exploratory engineering test. It cannot establish general superiority or mathematical novelty.

Use the Mac to compute and record the proposed path before a trial. A qualified operator would use the same separately verified protected controller to execute either approved plan. No onboard planner, online obstacle sensing demonstration or closed-loop replanning is assumed. No controller integration has been tested here.

## 1. Freeze the geometry

Use Layout B from P61, P63 and P65. Coordinates are centimeters, forward along the surveyed field axis, left positive. Let S be the median position of the back marker in the last stationary second before the first turn. Keep the field axes fixed even if the robot has an initial yaw error. Translate the plan, goal and virtual object together by S. Do not recenter after a turn.

| Quantity | A · V4 fixed geometry | B · V6 LayerAngle |
|---|---|---|
| Points relative to S | (0,0) → (80,80) → (200,80) → (240,40) | (0,0) → (109,89) → (240,40) |
| Interior bends | 2 | 1 |
| Ideal path | 289.71 cm | 280.58 cm |
| Largest interior turn | 45.00° | 59.74° |
| Absolute yaw including departure from +x | 135.00° | 98.97° |
| Nearest center distance | 60.00 cm | 60.40 cm |
| Last segment | 56.57 cm | 139.86 cm |
| Endpoint displacement from a 3° final-leg error alone | 2.96 cm | 7.32 cm |

Draw the 35 × 23 cm box footprint with its long side forward, centered at S + (120,20), in the calibrated video only. Radius 60 cm is a matched modeling choice based on the V4 ideal path, distinct from the usual 55 cm V6 case. The marker may touch the circle. Its center strictly inside is an incursion. A 4 mm nominal surplus for V6 is smaller than plausible field uncertainty. The circle cannot represent leg sweep or prove collision avoidance.

The unchanged V6 solver searches one forward bend P on a square grid, with P·(T−P) > 0 in start-relative coordinates. It minimizes the unsigned turn among two-segment paths clearing the disk. An independent integer and rational scan checked every x from 1 to 239 and y from −120 to 120. At 60 cm, 5,638 of 57,599 bends work. The two minima are (109,89) and (131,−49). The solver returned the first, on the same side as V4. At 55 and 65 cm there are 7,986 and 3,607 feasible bends. No tuning follows field outcomes. Layout C with centers (80,60) and (160,−20) has zero feasible one-bend paths for either 55 or 60 cm. Show this rejection on screen. Multi-bend routes remain possible.

## 2. What the archive supports

Three matching D1 route logs share one controller identity and the same stored steps. V4 video estimates at 43 s missed the original E-based target by 38.21, 11.06 and 19.25 cm. RMSE was 25.51 cm for n = 3. The original starts were approximately 22 cm behind E. Recalculating against a hypothetical standing-relative target gives 40.73 cm. These start estimates were outside the calibrated polygon, so this is a sensitivity check only. Reported contacts were 0/3, with retrospective evidence for P65. The originals used a physical box and recorded front avoidance off. Keep them separate from the new protected overlay comparison.

The previous placement cue of the nose at the lower edge of E can help reset the robot. Measure S for each trial. Never add a blanket 28 cm correction. Check the marker stays within the calibrated region at the start, bends and end. Match starting position and heading as closely as possible, log actual deviations and retain every started attempt.

## 3. Field sheet

1. **Static rehearsal.** Confirm the model and follow the [FX Aegis safety guide](https://www.ff.com/us/aegis/hello/), the project run guide and site rules. Use a flat, dry, hard indoor floor with at least 2 m of free space around the moving robot throughout, allowing for the body, drift and stopping. Keep people, pets, tripods, boxes and stands clear. A room limited to the 3.10 × 3.09 m taped area is insufficient. Keep protections active. Resolve the conflicting stop descriptions in project notes and verify an independent stop for the actual mode with manufacturer-approved procedures. A network command alone is insufficient for this design. Adult supervision is required for a minor. If any condition is uncertain, use only the offline overlay and V4 archive.
2. **Calibrate first.** Fix a wide tripod view, tracking off, fixed lens and zoom, ideally 1× and 60 fps. Survey the marker height in standing posture. Check camera mapping with a stand at that height, including held-out points around S, the turns and T. Record maximum and median errors. Recalibrate before trials if any point lies outside coverage or the held-out maximum exceeds the proposed 3 cm measurement threshold. Remove the stand. Check the overlaid turns with a full-size footprint template while stationary. Verify that the controller supports both plans including angle resolution, limits and stop behavior. Archive the exact rounded plan and independently recompute clearance. Withhold a plan that fails. No controller setting changes are part of this study.
3. **Two-take demonstration.** If cleared, film one A and one B as separate attempts, excluded from the paired series. Start video before standing and keep recording beyond the scoring window. Save synchronized raw video, commands, controller log, plan, actual start heading, battery and reasons for any stop. Use the same controller build, speed, gait, surface and 3 s hold between adjacent actions. Do not impose a terminal heading. Obtain a fresh on-site “go” before each movement trial. Stop immediately for abnormal motion, loss of tracking, uncertain clearance, protection alerts, lost status, or anyone entering the area. Follow the approved stop procedure. Never resume automatically.
4. **Ten fresh pairs.** Use a working copy of schedule.csv in its fixed order. Five AB and five BA, shuffled with Python seed 20270202. Reset for each attempt under the operator's safe procedure. Take a break or recharge between pairs if needed. Keep both arms of a pair in the same session. Do not replace failures. Store retries in a separate file. Stop the session when conditions deteriorate. Ten pairs are a pilot with no power claim.
5. **Review.** Give two reviewers anonymized clips in ID order without planner labels or overlaid plans. The path shape may reveal the assignment. Save each reviewer's raw track independently. Keep original videos and logs private. For a short demonstration show the solver result, one synchronized pair at real speed, then the complete outcome table with stops. Do not select the best pair. Distinguish planning time, walking time and video playback.

## 4. Scoring contract

Use separate copies of schedule.csv and measurements.csv. Keep allocation.csv frozen beside score.py. Record status as completed, aborted, timeout, withheld before motion, or blank for pending. Use the controller's unchanged timeout. For a stop give stop_reason. Record actual_contact as yes, no or unknown for unintended physical contact. Use tracking full, partial or missing. Enter file IDs and matching timing in seconds from the same clock. The measured interval runs from the first turn onset to the start of the stable final window. Subtract only observed intermediate holds for the secondary pause-adjusted time. Planner timing is separate. Leave a missing value blank, including planner time for the fixed A route.

- Take the median x and y over the last stationary second before motion and the standing interval 2–3 seconds after the final translation stops, before lying down. Missing or unstable windows stay unscored. Keep surveyed absolute coordinates in measurements.csv. Record initial yaw in degrees. The primary observer scores the trial. Observer 2 independently repeats the measurements. Preserve both results, flag displacement disagreement over 3 cm or conflicting disk classification and review the footage.
- For a complete calibrated track use the smallest point-to-segment distance from S + (120,20) along consecutive measured positions including turns. Do not bridge missing footage. Retain raw points and frame times. Enter this minimum in nearest_virtual_center_cm. Report strict crossings below 60 cm with the full-track denominator. Also report counts below 57 and 63 cm to expose sensitivity. This band is illustrative. Discuss measured uncertainty and frame sampling. Review incomplete and stopped tracks separately, including any observed crossings.
- Each completed endpoint error is the Euclidean norm of (end − S) − (240,40) in cm. The primary contrast is the mean paired error difference B minus A, with individual differences, median and count favoring B. Negative favors B. Report both arms' RMSE on the same matched subset, forward and lateral bias, duration, pauses, completions per started attempt, physical contacts per known reports and missing data. Do not impute endpoints for stops. Missing pairs can bias this estimate.
- A smaller error with more incursions or more stops is a tradeoff. Report all counts and sensitivity results. Near-boundary disagreements preclude a strong clearance claim. Even an excellent result would support only this route comparison.

## 5. Offline checks already run

The deterministic model uses 15 old straight responses and 30 signed turn responses, five per setting. It interpolates adjacent settings by original within-setting index and takes the Cartesian product of five responses per rotation and translation. It assumes straight segments and no turn-center displacement, footprint, correlation or online feedback. The combinations reuse observations. They are neither new trials nor independent probability samples.

| Zero initial yaw | A endpoint RMSE | B endpoint RMSE | A inside disk | B inside disk |
|---|---:|---:|---:|---:|
| Early turn readings | 29.16 cm | 24.57 cm | 0/15,625 | 0/625 |
| Late turn readings | 30.28 cm | 25.18 cm | 0/15,625 | 125/625 |

At −2° initial yaw with late readings B enters in 500/625 combinations. At +2° it enters in 0/625. See results/sensitivity.csv. The apparent benefit in endpoint distance motivates a test. The crossing count is extremely sensitive to assumptions.

**Optional timing demonstration.** A fixed V4 plan needs no search. For a matched search question we separately compared V6 LayerAngle with the local Halton-seeded TreeAngle minimum-turn solver. Both produced (109,89). Median block means on this Mac were 0.0890 and 16.1201 microseconds per solve. The ratio was 181.21 for this single repeatedly solved input. Each method had 200 warm-ups then 20 alternating blocks of 2,000 calls, 40,000 measured solves each. Timing includes problem setup, solving and checksum accumulation. It excludes sensing, visualization, communications and robot action. This warm-cache result cannot be generalized to other scenes or interpreted as a walking speedup. The earlier review brief proposed comparing search methods. Identical paths make those methods a poor physical A/B control here.

## 6. Reproduce offline

Run in a disposable copy of the extracted kit with Python 3.9+ and a C++17 compiler. Keep the original sheets untouched. The following commands write new outputs only inside a fresh check directory.

```sh
python3 -B test_offline.py
python3 -B score.py
mkdir check && cp -R inputs check/ && cp plans.cpp analysis.py timing.cpp time_summary.py check/
cd check
mkdir results
clang++ -O3 -std=c++17 plans.cpp -o plans
./plans > results/solver.csv
python3 analysis.py > results/recheck.txt
for file in solver.csv recheck.txt geometry.csv exhaustive.csv sensitivity.csv
do
  diff "../results/$file" "results/$file"
done
clang++ -O3 -std=c++17 timing.cpp -o timing
./timing > results/timing.csv
python3 time_summary.py
```

Timing varies. Equivalent floating-point output can differ in the last digits on other platforms. For future scoring, run `python3 -B score.py work/schedule.csv work/measurements.csv` from the kit directory. Blank sheets report no matched data. test_offline.py uses temporary synthetic fixtures only.

The local sources are validation/v6/solver.hpp, the straight and turn tables from runs/20261222_day4, validation/v4/data/endpoints.csv, projective estimates from the three Day 6 video reviews, and matching D1_Run_Box logs. The private log reader is omitted. The analysis uses the included numerical extracts. The kit includes de-identified numerical extracts. It excludes raw video, private logs, drivers and executables. Ziming Tang supplied the mathematical manuscript. The team contributed field records and experiment context. Codex assisted with the design, analysis, code, testing and presentation.
