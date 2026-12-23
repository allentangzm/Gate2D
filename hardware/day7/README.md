# Where did the robot stop?

**Gate2D · Day 7 | D1 field evidence | 21–23 December 2026, Pacific time**

The clearest pattern is directional. **19 of 20 completed original routes ended with the back marker left of the target.** The estimated mean offset was 2.68 cm forward and 16.41 cm left. The pooled radial RMSE was 20.52 cm. This describes the recorded setup. It cannot separate a misplaced heading reference, camera bias, marker movement and physical drift.

![Distances use the first selected standing window. The cross marks a later P46 attempt.](figures/endpoints.png)

[Run the planner and recompute endpoint summaries](demo/) · [Watch the D1 trial](../layout_c/P66.mp4)

## What counts

The seven days are protocol stages. The records span three calendar days. Day 7 involved offline analysis only. The [original ledger](session.csv) and [extra attempts](supplements.csv) preserve distinct attempts.

| Original slots | Completed | Stopped | Known contact status | Independently scored |
|---|---:|---:|---:|---:|
| Straight P01–15 | 15 | 0 | 0 | 0 |
| Turn P16–45 | 29 | 1 | 0 | 0 |
| Empty P46–60 | 14 | 1 | 14 | 0 |
| Boxes P61–66 | 6 | 0 | 6 | 0 |
| Total | 64 | 2 | 20 | 0 |

**Formal RMSE is unavailable.** The unchanged [scorer output](formal.csv) has 0/66 eligible observations. Independent pose, observer and calibration documentation are incomplete. No missing value was filled with an onboard estimate. P30 was stopped during a hold without recording. P46 stopped under protection. Its five protective retries, two completions and one manual stop are separate. P03-R1, P30_R1, standing check S01 and floor-learning stop S02 (box shifted) bring the total to 12 supplementary entries, five completed and seven stopped. These include setup events. The manually stopped P46 lacks linked telemetry.

Front avoidance was off on the 20 completed original routes. Contact was reported absent in 14/14 empty and 6/6 box runs, including retrospective reports for P59, P60 and P65. The other 46 original statuses remain unknown. Occlusion limits video confirmation. S02 is relevant to setup risk even though outside the six box trials. With zero reports among three per layout, a two-sided exact 95% binomial interval is 0 to 70.8% per layout (upper bound 1 − 0.025^(1/3)). Independence, common risk and perfect reporting are assumptions. Safety is unresolved.

## Measurement chain

- **Day 1 and 4.** Outer tape 310 × 309 cm, both diagonals 437.5 cm. Nominal marker height 40 cm. Main static check RMSE 1.723 cm, maximum 2.9994 cm under the revised 3 cm limit. Extension X reached 3.0071 cm and missed the limit. Static residuals do not bound moving-marker error. Some start projections extend outside the fitted quadrilateral.
- **Day 2.** Mean standing video distances were 50.33, 133.95 and 220.53 cm for 40, 120 and 200 cm commands (five each). Pooled scalar discrepancy RMSE 15.74 cm. P03 retained. Tape after lowering measures a different posture.
- **Day 3.** Thirty recorded turns, five per signed angle at 10°, 45° and 90°, include P30_R1. Early and late signed-angle error RMSE was 2.77° and 3.59°. For +10°, the means moved from +9.6° to +6.25°. [Signed means](stats.txt) retain the direction. These summaries are exploratory.
- **Day 4 forecast.** The [conditional model](predictions.csv) predicted 28.39, 30.72 and 28.35 cm for direct, early and late using early yaw. The nominal origin changed when the prone nose was aligned at the lower edge of E. The back marker starts behind E. Field coordinates already include that shift. Adding 28 cm again would double-count it. No matched frozen forecast permits a confirmatory model test.

## Routes and sensitivity

For each standing video estimate in cm, subtract target (240 forward, 40 left) relative to E. Take the square root of the mean of the sums of squared coordinate differences. A later frame from the same hold is a sensitivity check. Leave-one-out ranges show leverage, not confidence intervals.

| Sample | n | RMSE cm | Later cm | Leave-one-out cm |
|---|---:|---:|---:|---:|
| Early originals | 4 | 28.89 | see individual rows | — |
| Early with P46 at 17:54 | 5 | 38.12 | 38.85 | 28.89–42.12 |
| Late | 5 | 15.88 | 16.14 | 15.30–16.59 |
| Direct | 5 | 16.83 | 17.48 | 14.69–18.26 |
| B, one box | 3 | 25.51 | 25.50 | 15.70–30.25 |
| C, two boxes | 3 | 12.24 | 12.33 | 10.95–14.40 |
| Original completions | 20 | 20.52 | 20.88 | 18.11–21.01 |
| With selected repeat | 21 | 24.25 | 24.67 | 20.52–24.81 |

The P46 repeat missed by 62.66 cm. Excluding it still leaves P60 at 46.74 cm. Late beat direct in three of five blocks by individual distance. Their RMSE difference of 0.95 cm does not justify selecting a winner. B ran before C despite the intended interleaving. C had different geometry, commands and timing. Its lower observed RMSE cannot be attributed to obstacle count or planner quality.

## Camera and controller audit

Private video and telemetry pairings use sequence, timing and operator identification without common timecode. For 21 selected records, median onboard positions span the 0.4 s before heading reference and seconds 2–3 after the last standing event, rotated into initial heading. Video displacement uses the field axis. Video forward displacement exceeded onboard forward displacement by 13.49–24.48 cm (median 17.14). Different origins, orientation, timing, start extrapolation and body reference points limit interpretation. The discrepancy is not a calibrated odometry correction.

A second extraction one second after each selected frame used image registration and a revised marker detector (OpenCV seed 20261223). Visual inspection informed the revision. P65 selected a joint, leaving 20/21 usable pairs. Median separation 1.31 cm, maximum 2.34 cm. P65 stays in the original analysis. This tests repeatability under shared calibration, without independent observer validation.

## Why the simulation matters

All three C logs match 112 cm forward, 35° left, 70 cm forward, 40° right, 65 cm forward with 3 s pauses and a final 30 s hold. The worksheet began at 120 cm. The [archived Go1 replay](../layout_c/) used 20 shared seeds 2026122300–19 in each of six settings. We recomputed 120 records. With measured box dimensions C112 had 0/20 contacts and 18.72 cm final RMSE. Applying the S01 offset changed this to 39.19 cm. C120 with original cubes produced 2/20 contacts despite both endpoints falling within 12 cm. Endpoint accuracy alone misses contact. Go1 dynamics, policy, geometry and contact sensing differ from D1. No real C120 comparison or hardware validation follows.

## Next test

Survey a start inside the camera polygon. Independently score heading and endpoints with a second blinded observer and synchronized timestamps. Check an externally measured stationary marker and a second viewpoint before attributing the leftward pattern to actuation. Freeze the route file digest, protection state and measurement windows before fresh trials. Counterbalance route order and record clearance separately from goal error. Keep these data for exploration.

**Attribution.** The project team supplied the field setup, recordings and operator reports. Codex assisted software implementation, reanalysis, checks, figures and writing. [Attribution record](demo/README.md). [Individual results](endpoints.csv) · [Group metrics](groups_cm.csv) · [Runnable analysis](demo/)
