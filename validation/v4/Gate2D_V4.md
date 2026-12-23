

# The 90° Gate

## From acute lattice decompositions to walking robot navigation

**Gate2D research project**   ·   Mathematical manuscript by Ziming Tang   ·   Version 4

![Physical D1 trial P66 at approximately 6, 21 and 36 seconds. The robot followed a fixed command sequence between two boxes.](figures/field.jpg)

### Abstract

Swapping two vectors preserves their sum. For a walking robot, the same swap can move a bend across a box or change how far a heading error propagates. We test whether a constructive result about rank-two lattices helps a planner choose that bend.

On 1,200 blocked, off-axis layouts, the construction found 292 immediate routes, compared with 224 for two random bends. A broader scan found 866 and required fewer segment checks on average. The construction improved the first decision under a limited candidate budget but conferred no general accuracy advantage.

In MuJoCo, two simulated runs reached within 12 cm of the target after contacting a box. In a separate D1 field study, 19 of 20 completed original routes ended left of the target according to video estimates. The pooled endpoint RMSE was 20.52 cm. The square of the mean lateral offset accounted for 64.0% of the mean squared error. Shared calibration and incomplete independent observations prevent attribution to the robot alone.

**Scope.** The D1 executed prescribed routes. The field observations test motion and measurement. They do not establish comparative planner performance.


# When does an acute split exist?

Ziming Tang's *Classification of acute decomposition in rank-two lattices* [1] studies a lattice L in a Euclidean plane, intersected with an open half-plane. A displacement belongs to this set if its projection on the chosen forward normal is positive. The acute decomposition property (ADP) requires that **every displacement already expressible as a sum of two members** also admit such a sum with strictly positive inner product. This convention permits straight continuation. The property concerns a lattice together with its boundary direction.

For the boundary-adapted setting of Theorem 10, the boundary contains a primitive lattice vector α. Choose a shortest first-layer vector β after basis reduction, orient α so α·β = −r and use the even-lattice notation α·α = 2m and β·β = 2N, with 0 ≤ r ≤ m. The criterion is 2N > r. In the general Euclidean version use the corresponding squared lengths. Corollary 11 identifies the witness α + 2β. Its possible split products are 2ma(1−a) + 2N−r for integer a. The maximum is 2N−r. Necessity follows from the witness. Sufficiency uses the constructive argument for every eligible target in Theorem 10.

Write α=(0,h) and β=(s,q), with forward pitch s, transverse spacing h and reduced shear −h/2 ≤ q ≤ 0. Then

    β · (α + β) = s² + q(h + q) = 2N − r.

For a shear in [−h,−h/2), using β+α and reversing α exchanges the first-layer test vectors. This is the same scalar used in the earlier Phase 9 finite-strip calculation. Its finite-row assumptions still matter. A rotated boundary, missing nodes, an obstacle or an incoming turn constraint can change the available paths.

### From a proof to two bends

For μ=Aα+Bβ with B≥2, choose u=β+sign(A)α and w=μ−u. Both advance. In the theorem's positive regime they have positive dot product. On a square grid the example (6,1)=(1,1)+(5,0) has dot product 5. At 40 cm pitch its destination is (240,40) cm. The two possible bends are (40,40) and (200,0) cm.

The planner tests w first and u last, then reverses the order. The sum and corner dot product survive reversal. Clearance, starting orientation and the distance over which a heading error acts can change. If A=0 the implementation skips this generic shortcut. Only on the square grid does that condition mean a goal on the forward axis. In a sheared grid the omission can discard a useful split. When the witness is nonpositive, we still test proposed bends individually and make no existence claim.

A code comparison with the earlier implementation matched both orders on all 630 off-axis start–goal pairs advancing at least two columns. The 105 axial pairs were skipped. This establishes correspondence for that grid. It does not establish authorship chronology or novelty.

**Engineering boundary.** An acute split restricts the angle between successive displacement vectors. A physical robot also occupies space while rotating, including when its center is stationary.


# A candidate still has to clear the box

![Two examples. Orange squares are boxes. Dotted circles mark the 55 cm center clearance. The left panel shows an immediate construction. The right shows a feasible bend outside the two initial choices.](figures/paths.png)

The team fixed the design and scene manifest before scoring. All 1,500 square layouts have a blocked direct line. There are 100 per goal, including 300 axial layouts. Seed 120410 generated two nonoverlapping continuous 30 cm boxes per layout with centers at least 55 cm from both endpoints. The center field is 2.4 m square. There are no walls. Rejection sampling makes this a conditional stress test. These are new geometries with reused goals and motion calibration.

States include position and incoming direction. The common search uses Euclidean distance already traveled plus straight distance to the goal, a forward move constraint, strict positive turn products and a fresh segment cache per solve. Direct tries a clear final segment at every expansion. Other policies then propose up to two intermediate nodes without using box information to order them. Random samples without replacement. Midpoint takes the two closest to the midpoint. ADP takes the two vector orders when available. Full scan uses midpoint order and stops at the first valid bend. It gives a ceiling for feasibility with one bend at the start only. It has a larger candidate budget and no shortest-route guarantee.

Each accepted path passed a separate angle and clearance check. Dynamic programming independently verified reachability by tracking incoming directions through successive rows. All 15,600 planner rows, including 1,073 failed method rows, reproduced exactly except timing. The run included 5,733 distinct solved scene–path pairs, 100 paired planar draws each, or 573,300 simulated endpoints. Shared trajectories appear in several method rows.

**Correction before final scoring.** An early command converter omitted the update to the previous heading. An unusually large error prompted inspection. The team restored that update, checked segment angles and repeated the evaluation with unchanged cases and seeds. The superseded run remains outside the primary analysis.


# What did two candidates buy?

Primary comparison on 1,200 off-axis layouts. The execution columns use 1,116 common solves and 111,600 draws per method. Mean checks and timing include failures. Time is the mean of three-run per-layout medians in milliseconds on the local machine, with graph preparation outside timing. The order rotates. Timing is descriptive.

|Policy|Immediate routes|Checks|ms|Length m|RMSE cm|Rectangle contact %|
|---|---:|---:|---:|---:|---:|---:|
|Direct|0|79.20|0.148|2.467|24.47|4.36|
|Random|224|58.51|0.159|2.543|25.44|5.76|
|Midpoint|178|69.23|0.158|2.473|24.59|4.90|
|ADP|292|64.81|0.134|2.487|25.47|5.33|
|Full scan|866|32.16|0.098|2.505|24.25|4.82|

ADP increased immediate success by 5.67 percentage points versus Random (95% interval 2.92 to 8.50) and 9.50 versus Midpoint (7.83 to 11.33). It used 6.30 more checks than Random (4.20 to 8.45) and 4.43 fewer than Midpoint (3.49 to 5.39). These are paired percentile intervals from 2,000 layout resamples within goals, seed 120411. They condition on the realized random choices. A post hoc calculation enumerating valid first bends and computing the exact two-draw success probability gave an expected 242.35 Random successes, higher than the observed 224. For n available bends of which k work, the chance of a hit is 1−(n−k)(n−k−1)/(n(n−1)).

![First-bend feasibility, work, execution error and contact on the same comparison.](figures/search.png)

Broader screening often avoided later node expansion, explaining how a longer candidate list can require fewer segment checks. ADP gained no overall accuracy advantage. On the 300 axial layouts it tried no initial bend and Random succeeded immediately 45 times. All five methods solved 1,396/1,500 after fallback. Across the full sample ADP used 66.04 checks against Direct's 78.76, a reduction of 16.15%. Differences from the earlier 27.56% reflect different layouts and implementations.


# What changes with the grid?

The second manifest uses 300 paired layouts (seed 120412). All grids have equal fundamental cell area 0.16 m² and the same field bounds. We snapped five nominal goals to nearest grid points, retained only box pairs blocking all six direct segments, and repeated both the signed construction and the full scan. This selects a special subset. Actual goal distances, direction and finite node counts vary. The rectangular grid loses the last 40 cm forward. None of these differences estimates the effect of ADP class alone.

![Arrows show the two first-layer vectors. The star is the Corollary 11 witness. Values are dot products in square metres.](figures/grids.png)

|Grid|Witness m²|Empty signed / any / eligible|Mean goal shift cm|Start ADP / scan|Solved of 300|
|---|---:|---:|---:|---:|---:|
|Square|0.1600|35 / 35 / 35|0.0|46 / 236|287|
|Rectangular|0.2500|21 / 21 / 21|41.5|28 / 205|256|
|Oblique|0.0499|29 / 29 / 29|21.4|44 / 229|286|
|A₂|0.0924|27 / 27 / 27|17.2|35 / 223|282|
|Critical|0|27 / 31 / 32|22.2|54 / 227|285|
|Negative|−0.0399|23 / 27 / 28|22.6|46 / 229|290|

Empty counts test the prescribed first vector, including A=0, then existence of any allowed intermediate point. A₂ uses a root-aligned boundary. At zero or negative margin the witness fails. Many other goals still have valid splits. The critical grid had the most ADP start successes under obstruction despite failing the universal empty-grid property. Full transfer outcomes use 256 shared solvable layouts for execution.


# How far does a heading error travel?

For prealigned legs of lengths L > l with a single turn, the earlier independent Gaussian model gives short-first minus long-first endpoint MSE of

    2(L²−l²) exp(−S/2) [1−exp(−T/2)].

S and T are initial and turn variances in radians squared. A longer leg after the turn magnifies heading error. At L=1.2 m and l=0.566 m the reference long-first and short-first RMSEs are 4.91 and 7.40 cm. This identity does not include a different startup turn, bias or obstacle response.

The planar model uses 180 archived Go1 calibration trials, nine actions × 20 seeds (2026122100–2026122119). One common calibration index per trial supplies signed forward, lateral and yaw response, with interpolation and extrapolation. Initial position varies by ±1 cm per axis and yaw by ±2°. Paired seeds are 122000000 plus scene ID. Motion continues through modeled contact. The yaw-aligned 73.8 × 29 cm rectangle is checked against 30 cm squares at steps up to 4 cm or 4° along action chords. This proxy misses articulation. Reusing a small calibration set and extrapolating outside the sampled range limit transfer.

### Angular margins

Define the angular margin as 90° minus absolute commanded turn. For 100,000 paired normal draws per magnitude (seed 120413), the interpolated centered model crossed ±90° in 187 trials at 80°, 7,970 at 85° and 39,339 at 89°. At 89° the exact Gaussian probability is 39.26%. Direct interpolation of the archived signed responses gave 17/20 negative-direction and 7/20 positive-direction crossings at 89°. This small directional sample shows why a symmetric model needs checking. A threshold crossing does not measure contact.

![Single-turn sensitivity and the number of blocked layouts without a plan.](figures/angles.png)

|Required margin|Solved / 1,500|RMSE cm|Rectangle contact %|
|---|---:|---:|---:|
|0°|1,396|24.88|5.280|
|5°|1,395|24.86|5.282|
|10°|1,395|25.04|5.283|
|15°|1,385|25.11|5.170|

Each threshold is strict and includes the startup turn. All four accepted 292 initial shortcuts. The execution comparison uses 1,385 shared layouts. The largest margin lost 11 solutions and did not improve RMSE. The small contact difference is descriptive. No safety threshold was chosen.


# Why a shortcut can cost more

The earlier raster used 2,065 one-box and 2,250 two-box layouts. Of 1,535 blocked layouts, only the early order worked in 251 and only the late order in 228. Both failed in 788 and 268 were axial. The 479 immediate successes left 1,056 searches, of which 1,013 succeeded and 43 failed. Across all blocked layouts the geometric planner G checked 90,338 segments against 124,713 for direct shortcuts at every expansion (D+), a 27.56% reduction. G also tries shortcuts at later states, so the full reduction cannot be credited to the first move.

The earlier research archive includes the v1 benchmark, sequential and 16-cell factorial ablations and the 10,000-layout transfer study. On 627 jointly solved blocked v1 layouts, distance A*, G, H and H0 had endpoint RMSE of 13.76, 13.82, 13.20 and 11.88 cm. Candidate scoring alone changed 1/627. The average factorial error-cost effect reduced RMSE by 1.147 cm under assumed noise. H changed both costs and segmentation. H0 disabled early shortcuts. The fresh comparison isolates candidate generation with distance search, so the earlier cost effects are separate evidence.

### Distinguishing the comparisons

| Study | Unit of analysis | What changes |
|---|---|---|
| Earlier raster | 1,535 blocked layouts | Shortcut policy throughout search |
| Earlier motion ablation | 627 common solutions | Cost, search and segmentation |
| Square benchmark | 1,200 off-axis layouts | First-bend proposals and fallback |
| Lattice comparison | 300 paired layouts | Grid, goal snapping and node set |
| Physical D1 | 20 original completed routes | Prescribed route and field setup |

On the square benchmark, scanning more candidates sometimes finished the search before the planner expanded another node. The full scan therefore checked fewer distinct segments on average. This count omits sorting and other work. Clock time depends on implementation and hardware.

The empirical motion model also changes the interpretation of an error-aware cost. H scores motion error under assumed noise. A ranking obtained with that model need not persist when a robot has a systematic heading bias. The field data cannot distinguish H from H0 because they contain no randomized comparison of those planners.

**Reading the metrics.** An immediate route avoids further expansion. A solved layout admits a route after fallback. Endpoint RMSE measures distance from the goal. Neither completion nor a small final error records what the robot touched on the way.


# Contact can hide behind a good endpoint

The earlier five-route test used matching seeds 2026122300–2026122319, with 20 trials per route. Calibrated planar draws used seed 20261224 and 1,000 per path. Recalculation from 100 recorded trials confirmed the following.

|Route|Planar RMSE cm|Go1 RMSE cm|Go1 contacts|
|---|---:|---:|---:|
|Direct|15.14|11.83|Empty|
|Early|32.84|34.65|Empty|
|Late|20.05|24.35|Empty|
|B|33.18|33.20|0/20|
|C|35.38|59.87|15/20|

Late reduced RMSE by 10.30 cm relative to early (paired 95% interval 3.44 to 16.83 cm). The +x starts also changed startup turns. C's discrepancy cannot be attributed to contact alone.

### Detecting contact versus selecting a route

The center rule missed all 15 contacts on C. A later frozen comparison used 50 new layouts and 107 distinct paths. The earlier audit rechecked all 1,070 recorded traces. Among 45 contact trials, the 26.5 cm center rule missed all 45. The rectangular proxy identified all 45 with three false positives. No falls or timeouts were recorded. The prospective Brier score changed from 0.03020 to 0.02682.

Before motion, the two selectors changed routes only on layouts 15 and 40. Contact fell from 27/500 to 23/500, a change of −0.8 percentage points (paired 95% interval −2.4 to 0). Excluding layout 40 leaves 23/490 each. Endpoint RMSE changed from 36.47 to 36.50 cm.

### Why the original C route matters

The original C route above produced 15 contacts in 20 simulations. Its 59.87 cm RMSE belongs to that earlier route. The later two-box study changed the commands and tested different box geometry. Pooling the two designs would obscure the effect of both changes.

All physics results here use a simulated Go1 model and a MuJoCo Playground walking policy. The D1 has different body geometry, control software and sensing. Identical nominal turns do not imply identical physical motion.


# Eight centimeters changed the test

The Layout C worksheet specified 120 cm forward. The desktop route and all three D1 logs specify 112 cm. Both variants then turn 35° left, advance 70 cm, turn 40° right and advance 65 cm. The replay preserves four 3 s pauses and a 30 s final hold.

The Go1 replay used MuJoCo 4.2.0, 50 control ticks per second, 105 ticks per commanded meter and 94 ticks per 90° turn, rounded. After 1 s of settling, the controller played timed actions. Each setting reused seeds 2026122300–2026122319 for friction and initial perturbations of ±1 cm per axis and ±2°.

### Paired sensitivity study

| Geometry | First leg | Contacts | RMSE at 2 s | RMSE at 30 s |
|---|---:|---:|---:|---:|
| Measured boxes | 112 cm | 0/20 | 18.69 cm | 18.72 cm |
| Measured boxes | 120 cm | 0/20 | 18.91 cm | 18.95 cm |
| Shifted start | 112 cm | 0/20 | 39.15 cm | 39.19 cm |
| Shifted start | 120 cm | 0/20 | 33.04 cm | 33.09 cm |
| Original cubes | 112 cm | 0/20 | 18.69 cm | 18.72 cm |
| Original cubes | 120 cm | 2/20 | 18.93 cm | 18.97 cm |

Box centers were (80, 60) and (160, −20) cm. Measured cuboids were 35 × 23 × 12.5 and 29.5 × 22 × 11.2 cm. The cube condition used 30 cm edges. The shifted condition added (−22.83, +3.63) cm to the base with measured boxes, leaving the goal fixed at (240, 40) cm. Hold times start at the end of the final translation.

**Failure case.** Seeds 2026122308 and 2026122311 produced contact with the second cube during the pause after the first advance. Both ended within 12 cm of the goal. No falls occurred in the 120 records.

At the nominal start the two measured-box RMSEs differed by 0.23 cm. A shifted start changed their ranking. A reviewer comparing simulations with video must first match the starting reference, obstacle dimensions and time window.


# How the field was measured

![Tape boundaries and the reference corner during setup. The raised marker required a separate calibration plane.](figures/setup.jpg)

The field team recorded calibration and route trials on 21–23 December 2026, Pacific time. The seven days denote protocol stages. Coordinates are in centimeters relative to E, with positive x forward and positive y left. The goal is T = (240, 40). Layout B used one box. Layout C used two. The D1 followed fixed commands without online replanning.

- **Days 1 and 4.** Outer tape 310 × 309 cm, both diagonals 437.5 cm. Nominal marker height 40 cm. Main static check RMSE 1.723 cm, maximum 2.9994 cm under the revised 3 cm limit. Extension X reached 3.0071 cm and missed the limit. Static residuals do not bound moving-marker error. Some start projections extend outside the fitted quadrilateral.
- **Day 2.** Mean standing video distances were 50.33, 133.95 and 220.53 cm for 40, 120 and 200 cm commands (five each). Pooled scalar discrepancy RMSE 15.74 cm. P03 retained. Tape after lowering measures a different posture.
- **Day 3.** Thirty recorded turns, five per signed angle at 10°, 45° and 90°, include P30_R1. Early and late signed-angle error RMSE was 2.77° and 3.59°. For +10°, the means moved from +9.6° to +6.25°. Signed means retain the direction. These summaries are exploratory.
- **Day 4 forecast.** The conditional model predicted 28.39, 30.72 and 28.35 cm for direct, early and late using early yaw. The nominal origin changed when the prone nose was aligned at the lower edge of E. The back marker starts behind E. Field coordinates already include that shift. Adding 28 cm again would double-count it. No matched frozen forecast permits a confirmatory model test.

The forecast modeled a different start reference. Its errors provide historical context only. The measured trajectories cannot serve as a matched test of that forecast.


# Which attempts count?

Day 7 involved offline analysis only. The original ledger and extra attempts preserve distinct attempts.

| Original slots | Completed | Stopped | Known contact status | Independently scored |
|---|---:|---:|---:|---:|
| Straight P01–15 | 15 | 0 | 0 | 0 |
| Turn P16–45 | 29 | 1 | 0 | 0 |
| Empty P46–60 | 14 | 1 | 14 | 0 |
| Boxes P61–66 | 6 | 0 | 6 | 0 |
| Total | 64 | 2 | 20 | 0 |

**Formal RMSE is unavailable.** The unchanged scorer output has 0/66 eligible observations. Independent pose, observer and calibration documentation are incomplete. No missing value was filled with an onboard estimate. P30 was stopped during a hold without recording. P46 stopped under protection. Its five protective retries, two completions and one manual stop are separate. P03-R1, P30_R1, standing check S01 and floor-learning stop S02 (box shifted) bring the total to 12 supplementary entries, five completed and seven stopped. These include setup events. The manually stopped P46 lacks linked telemetry.

Front avoidance was off on the 20 completed original routes. Contact was reported absent in 14/14 empty and 6/6 box runs, including retrospective reports for P59, P60 and P65. The other 46 original statuses remain unknown. Occlusion limits video confirmation. S02 is relevant to setup risk even though outside the six box trials. With zero reports among three per layout, a two-sided exact 95% binomial interval is 0 to 70.8% per layout (upper bound 1 − 0.025^(1/3)). Independence, common risk and perfect reporting are assumptions. Safety is unresolved.

### Camera and controller comparison

The team matched video to telemetry using sequence, timing and operator identification without common timecode. For 21 selected records, median onboard positions span the 0.4 s before heading reference and seconds 2–3 after the last standing event, rotated into initial heading. Video displacement uses the field axis. Video forward displacement exceeded onboard forward displacement by 13.49–24.48 cm (median 17.14). Different origins, orientation, timing, start extrapolation and body reference points limit interpretation. The discrepancy is not a calibrated odometry correction.

A second extraction one second after each selected frame used image registration and a revised marker detector (OpenCV seed 20261223). Visual inspection informed the revision. P65 selected a joint, leaving 20/21 usable pairs. Median separation 1.31 cm, maximum 2.34 cm. P65 stays in the original analysis. This tests repeatability under shared calibration, without independent observer validation.


# A consistent leftward offset

For each standing video estimate in cm, subtract target (240 forward, 40 left) relative to E. Take the square root of the mean of the sums of squared coordinate differences. A later frame from the same hold is a sensitivity check. Leave-one-out ranges show leverage, not confidence intervals.

| Sample | n | RMSE cm | Later cm | Leave-one-out cm |
|---|---:|---:|---:|---:|
| Early originals | 4 | 28.89 | 29.49 | 19.61–32.51 |
| Early with P46 at 17:54 | 5 | 38.12 | 38.85 | 28.89–42.12 |
| Late | 5 | 15.88 | 16.14 | 15.30–16.59 |
| Direct | 5 | 16.83 | 17.48 | 14.69–18.26 |
| B, one box | 3 | 25.51 | 25.50 | 15.70–30.25 |
| C, two boxes | 3 | 12.24 | 12.33 | 10.95–14.40 |
| Original completions | 20 | 20.52 | 20.88 | 18.11–21.01 |
| With selected repeat | 21 | 24.25 | 24.67 | 20.52–24.81 |

![Distances use the first selected standing window. The cross marks a later P46 attempt.](figures/endpoints.png)

The mean error was +2.68 cm forward and +16.41 cm left. P66 ended at (239.16, 54.28) cm, a 14.30 cm miss, the median in C.

The P46 repeat missed by 62.66 cm. Excluding it still leaves P60 at 46.74 cm. Late beat direct in three of five blocks by individual distance. Their RMSE difference of 0.95 cm does not justify selecting a winner. B ran before C despite the intended interleaving. C had different geometry, commands and timing. Its lower observed RMSE cannot be attributed to obstacle count or planner quality.


# Separating offset from dispersion

Let eᵢ = (xᵢ − 240, yᵢ − 40) be the signed error vector for one of the 20 completed original routes. The mean of the squared distances equals the squared length of the average error plus the average squared distance from that mean.

    mean ‖eᵢ‖² = ‖mean e‖² + mean ‖eᵢ − mean e‖²

| Coordinate | Mean error | SD with divisor n | Squared mean / total MSE |
|---|---:|---:|---:|
| Forward | +2.68 cm | 6.03 cm | 1.7% |
| Left | +16.41 cm | 10.39 cm | 64.0% |

The lateral term alone accounts for nearly two thirds of the observed squared distance. This descriptive calculation uses the same 20 endpoints for estimation and evaluation. Subtracting the mean from those observations would make the reported errors smaller by construction. We did not apply such a correction.

### Competing explanations

A shared reference error would affect many routes together. A small initial heading error could also accumulate over a long forward run. The back marker can move relative to the ground projection of the robot base. Shared setup and repeated commands make independent left–right coin flips an inappropriate null model without further evidence.

### A discriminating experiment

Survey a start inside the camera polygon. Independently score heading and endpoints with a second blinded observer and synchronized timestamps. Check an externally measured stationary marker and a second viewpoint before attributing the leftward pattern to actuation. Freeze the route file digest, protection state and measurement windows before fresh trials. Counterbalance route order and record clearance separately from goal error. Keep these data for exploration.

### Conclusion

The proof supplies two inexpensive choices. Their practical value depends on which alternatives the planner can inspect and how much later search a successful choice saves. The most informative D1 result was a repeated directional error across several route types. Testing its cause requires independent pose measurements before adapting the planner.


# The standing marker record

Coordinates and distances are in centimeters. Times refer to the selected video frame in seconds. The second reading comes from a later window in the same hold. Each original completion contributes once to the primary exploratory summary.

| ID | Route | Time | Forward | Left | Error | Later error |
|---|---|---:|---:|---:|---:|---:|
| P46† | early | 59 | 238.00 | 102.63 | 62.66 | 63.78 |
| P47 | late | 27 | 241.41 | 52.55 | 12.63 | 12.30 |
| P48 | direct | 43 | 235.88 | 54.43 | 15.01 | 15.73 |
| P49 | early | 45 | 252.28 | 44.25 | 12.99 | 12.58 |
| P50 | direct | 23 | 233.20 | 62.52 | 23.52 | 23.79 |
| P51 | late | 28 | 242.36 | 57.25 | 17.41 | 18.12 |
| P52 | early | 33 | 241.35 | 67.64 | 27.67 | 27.84 |
| P53 | late | 28 | 240.97 | 55.44 | 15.47 | 15.78 |
| P54 | direct | 25 | 239.21 | 52.01 | 12.04 | 12.49 |
| P55 | early | 33 | 242.47 | 54.61 | 14.82 | 15.64 |
| P56 | direct | 25 | 236.93 | 60.02 | 20.25 | 21.64 |
| P57 | late | 23 | 239.77 | 55.32 | 15.32 | 15.67 |
| P58 | late | 28 | 240.85 | 57.98 | 18.00 | 18.12 |
| P59 | direct | 25 | 243.48 | 48.42 | 9.11 | 9.45 |
| P60 | early | 33 | 238.68 | 86.72 | 46.74 | 47.97 |
| P61 | B | 43 | 256.82 | 74.31 | 38.21 | 38.14 |
| P62 | C | 36 | 238.86 | 54.44 | 14.48 | 14.60 |
| P63 | B | 43 | 250.43 | 43.69 | 11.06 | 10.91 |
| P64 | C | 36 | 245.81 | 38.90 | 5.91 | 6.17 |
| P65 | B | 43 | 253.73 | 53.49 | 19.25 | 19.41 |
| P66 | C | 36 | 239.16 | 54.28 | 14.30 | 14.31 |

† P46 at 17:54 is a selected repeat. The original attempt stopped under protection. IDs follow the plan. The field team ran P61, P63 and P65 before P62, P64 and P66. Rounded coordinates can give differences of 0.01 cm relative to earlier reports.


# Sources and reproducibility

### Contributions and status

Ziming Tang is the author named on the mathematical manuscript. The project team supplied the research direction, earlier AI-assisted prototypes, experimental plans, physical setup, recordings and operator observations. The commercial D1 platform and the simulated Go1 are distinct. Individual engineering roles have not been independently verified.

Codex implemented the V3 comparison, assisted with simulation, analysis and verification, and assembled this paper and its figures from project records. V4 recomputed paired benchmark intervals, Go1 group results and D1 summaries from existing data. It added the decomposition of squared error and did not run new hardware or physics trials. This is a project research report. It makes no claim of peer review, algorithmic priority or hardware safety.

### References

1. Ziming Tang, Classification of acute decomposition in rank-two lattices, supplied manuscript, pp. 9–11 and 13–14. No publication status is inferred.
2. Dijkstra (1959), [A note on two problems in connexion with graphs](https://www.cs.cornell.edu/courses/cs2110/2017sp/online/shortestPath/1959dijkstra.pdf). Hart, Nilsson and Raphael (1968), [A formal basis for the heuristic determination of minimum cost paths](https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/astar.pdf).
3. [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) for Unitree Go1 and [MuJoCo Playground](https://github.com/google-deepmind/mujoco_playground) for its walking policy. Earlier reports retain model and implementation details.

4. Gate2D project archive. [Planning protocol and source](https://github.com/allentangzm/Gate2D/tree/5cc5ea8d44108a285e7787133385a1e125d4c2be/validation/v3/study), [physical evidence summaries](https://github.com/allentangzm/Gate2D/tree/5cc5ea8d44108a285e7787133385a1e125d4c2be/hardware) and [reproducible planner demo](https://github.com/allentangzm/Gate2D/tree/5cc5ea8d44108a285e7787133385a1e125d4c2be/hardware/day7/demo). Repository snapshot 5cc5ea8.

### Reproduction guide

The companion data directory contains the square and lattice summaries, paired intervals, 100 original Go1 observations, 120 revised simulation records, D1 session and supplementary ledgers, and standing endpoint estimates. Run verify.py with Python and NumPy to reproduce the numerical checks. The included route table and manifest support all six paired interval checks. The public demo checks reachability on 1,200 layouts. Private recordings and raw controller logs remain outside the distribution.

**Reading the archive.** V3 predates the field series. Its pending hardware status describes that snapshot. The current field results appear in Sections 9–12 and Appendix A.
