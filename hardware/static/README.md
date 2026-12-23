# Day 4 | How accurately can a fixed camera locate a marker?

22 December 2026 · Gate2D · Static field measurements

**The main field passed the revised coarse screen. The full screen failed at X.** In the first recording evaluated prospectively under the revised rule, all 16 main-field errors were within 3 cm and positional RMSE was 1.723 cm. The separate extension check measured 3.0071 cm against a 3 cm limit. The historical 2 cm criterion also failed. Keep the extension and route evaluation on hold.

![Recording 05 position errors in centimeters](positions.svg)

## What was measured

An operator placed a printed marker on a nominally 40 cm high box at surveyed locations. A camera viewed the field obliquely. A–D determined a planar mapping from pixels to field coordinates. E–L were each visited twice, followed by a return to A and one placement at X beyond the fitted quadrilateral. The main score is the square root of the mean of 16 squared Euclidean position errors. A return and X are reported separately. Shared reference coordinates and repeated sites limit independence. No robot motion or simulated result enters these scores.

## How the procedure changed

Recording 01 was development footage. The retrospective junction method gave RMSE 1.403 cm and maximum 2.191 cm. The locked locator on recording 02 failed at the first G. Its formal score is unavailable. A post hoc recovery gave RMSE 2.782 cm and maximum 4.118 cm. Affine background registration reduced that recovered RMSE to 1.633 cm. The candidate procedure combined translated template initialization, junction refinement and background registration. The original fixed-seed replay remained separate and had invalid observations in all three subsequent recordings.

| Recording | Main RMSE cm | Maximum cm | Within 2 cm | Within 3 cm | Return A cm | X cm |
|---|---:|---:|---:|---:|---:|---:|
| 03 | 1.233 | 2.860 | 13/16 | 16/16 | 0.966 | 1.063 |
| 04 | 1.566 | 2.849 | 11/16 | 16/16 | 0.130 | 2.454 |
| 05 | 1.723 | 2.9994 | 10/16 | 16/16 | 0.178 | 3.0071 |

The 3 cm column for 03 and 04 is retrospective. Those results informed the revised protocol. It required 22 valid detections, visual review, all 16 grid errors at most 3 cm, RMSE at most 2 cm and X at most 3 cm. Only recording 05 tested this rule on new data. Its 22 detections passed review. Both E, F and J visits exceeded the historical limit. No placement correction, alternate reference or replacement frame was applied.

## Repeatability and accuracy

The guide comparison used three visits per site in each of two short recordings. The largest separation between visit means fell from 1.816 to 0.381 cm at E and from 1.332 to 0.227 cm at J. Those reductions of 79% and 83% are descriptive. The 54 and 58 sampled frames represent six placements per recording. Practice, recording order and setup changes remain confounded. The largest within-hold spread at E rose from 0.070 to 0.269 cm.

In recording 05 the J visits were only 0.062 cm apart, yet each was almost 3 cm from the survey point. Close agreement between visits did not establish absolute accuracy. The follow-up J observation concerned the base, which was 1 cm toward I during the check. The top offset was estimated by eye. Neither establishes the displacement in earlier frames.

## Why X remains unresolved

The locked X result exceeded the threshold by 0.0714 mm. Five frames from one hold gave errors of 2.956–3.034 cm and a maximum pairwise separation of 1.017 mm. This is descriptive variation, not a confidence interval. The numerical decision is reproducible, but the physical margin is unresolved.

**Practical interpretation.** For a centimeter-scale description, X was approximately at the 3 cm limit. The observed frame variation spans the cutoff, so we give the 0.0714 mm excess no practical weight when describing camera performance. We retain the original decision and would not repeat the recording solely to obtain a value below the cutoff. Independent coverage of the extension remains a separate question.

Independent AX and DX measurements placed X just 0.035 cm from its frozen reference. The BX and CX solution was sensitive to range rounding because X lies close to line BC. Equal weighting of all four ranges yielded an exploratory discrepancy of 2.787 cm on recording 05. It cannot replace the locked result. The earlier E-based tape coordinates also differed from the survey. Keep these references distinct.

## Implications and next experiment

The conditional forecasts are model outputs, not route trials. Small predicted differences among paths cannot be resolved from this static screen. Coverage beyond the fitted field, independent pose evidence and controller provenance remain open. P46–P66 have no evaluation outcomes.

For a future measurement study, place independent reference markers at the same height around the extension so the region of interest is inside the calibrated area. Reserve separate check points, verify base-to-marker alignment and predefine scoring before collecting new observations. A separate dynamic validation would still be needed.

## Reproduction and data scope

Run the following from the repository root with Python 3 and NumPy installed.

```sh
cd hardware/static
python3 -B summarize.py
```

[Placements](placements.csv) contains 22 rows per clip in capture order. Indices start at zero. Coordinates use forward x and left y in centimeters. Clips 01 and 02 supply projected positions from development and diagnostic processing only. Clips 03–05 supply background-registered pixel coordinates for refitting the four-point mapping. The script reports both cutoffs for descriptive comparison. Only the final clip used the revised rule prospectively.

[Guide samples](guides.csv) contains projected positions in centimeters for visits 0–5 alternating E and J. The script averages frames within each visit and computes the maximum pairwise distance between three visit means per site. These summaries are deterministic. The upstream registration used OpenCV seed 42.

The release contains numeric tables and a vector chart. Source footage and photographs remain private. The script reproduces the coordinate-based scores. Frame selection, marker detection and visual quality checks require the private recordings.

The operator supplied recordings, manual measurements and placement observations. Codex assisted with code, frame review, analysis, visualization and writing.
