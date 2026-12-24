from pathlib import Path as P
import re,shutil
# Match the CJK Unified Ideographs block in both source and output checks.
HAN_IDEOGRAPH = re.compile(r'[\u4e00-\u9fff]')
root=P('../..')
def tr(src,dest,lines):
 s=(root/src).read_text().splitlines()
 it=iter(lines.strip().splitlines())
 result=[]
 for line in s:
  if re.search(HAN_IDEOGRAPH,line):
   new=next(it,None)
   if new is None:raise ValueError(line)
   links=re.findall(r'\]\((.*?)\)',line)
   for j,url in enumerate(links):new=new.replace('@'+str(j),url)
   line=new
  result.append(line)
 assert next(it,None)==None,dest
 p=P(dest);p.parent.mkdir(exist_ok=True,parents=True);p.write_text('\n'.join(result)+'\n')
for p in P('../v1_en').glob('*.*'):
 P('v1').mkdir(exist_ok=True)
 shutil.copy(p,'v1')
tr('README.md','Original_guide.md',"""# The 90° Gate · 2D research handoff
This AI-assisted prototype includes locally computed paths and simulated data. No D1 SDK was used. Keep the earlier notebook in place. Review the results and distinguish personal contributions from tool assistance.
## Getting started on a Mac mini
From the extracted Gate2D directory in Terminal, run `bash start_mac.sh`. It checks the directory and opens the local interactive Codex CLI with NEXT.md. It requires an existing login and does not automatically connect to other devices. Alternatively open Codex there and ask it to read AGENTS.md, README.md and NEXT.md, run all offline tasks in NEXT.md and report the results.
For manual reproduction use Python 3 with NumPy and run `python3 -B reproduce.py`. Each run creates a new directory under runs/ and preserves baseline/. Plot with `python3 figures.py --source baseline --out runs/new_plot.png`. Two Linux baseline runs agreed using Python 3.12.16 and NumPy 2.3.5. Mac testing was pending at the original handoff. Python and NumPy versions may affect random sampling and floating-point ties. Compare scenes.csv first.
## Methods
- A 7×7 grid has 0.4 m spacing and stores coordinates in 0.2 m units. Start at (0,0) facing +x. Every segment advances, with unrestricted length and turns strictly below 90°. Each finite segment stays at least 0.55 m from box centers. Boundaries constrain the center without modeled walls. Across 15 goals we enumerated 2,065 single-box layouts and sampled 150 pairs of nonoverlapping 30 cm square boxes per goal with seed 20261221. Retain infeasible layouts. Each method starts with a fresh cache per layout. One distinct segment check can examine multiple boxes. Counts measure work, not elapsed time.
- A considers three neighbors in the next row. C uses distance-based A* to any later row. D/E/F try a direct connection at the start, followed respectively by no extra candidate, up to two nearest midpoints, or early and late lattice turns. D+/E+/G repeat these tests at each expansion. Incoming direction and turn checks precede clearance. The first feasible shortcut can end the search. G tries direct, early, then late. Pick scores feasible candidates by predicted full-route error. H adds an error-cost queue with zero heuristic and retains early return. H0 removes shortcuts and searches until the optimal goal leaves the queue. Error-based search forbids collinear subdivisions. Other methods merge straight runs before execution. Independent directed acyclic graph dynamic programming checks A and C distances. H0 minimizes predicted mean squared error, without optimizing contact probability.
- With a fixed initial orientation, each nonzero turn including the first introduces error. Independent zero-mean Gaussian standard deviations are 2% for length, 1° for initial heading and 3° for turns. Predicted MSE adds the sum of squared segment lengths times relative length variance, squared start-to-goal distance times initial heading variance, and each squared turn-to-goal distance times turn variance in radians squared. Simulation accumulates actual rotations. A disk enclosing a 46×23 cm body continuously checks square boxes. Motion continues after contact and all endpoints count. This model omits feet and physical collision measurements.
- The main motion study uses 961 solvable two-box layouts with blocked direct paths. Each has 256 matched trials, giving 246,016 endpoints per method clustered within 961 layouts. Noise changes leave routes fixed. No claim is made about retuned optima.
## Results and limits
1. S1. Of 2,250 two-box layouts, 1,004 blocked direct travel and 43 were infeasible. G saved 10.60% of E+ checks (approximate 95% goal-stratified paired layout bootstrap interval 9.02%–12.36%) and 25.01% of D+ checks. Mean detours over C on solvable cases were 0.26% for E+, 0.98% for G and 3.96% for H. The exhaustive single-box study has no sampling interval.
2. S2/S5/S9/S10. G and E+ yielded 14.06 and 14.02 cm simulated RMSE. Fewer checks need not improve accuracy. Pick changed 1/961 routes. H changed 388 relative to G and reached 13.41 cm versus 12.10 cm for H0. H changes both queue priority and segmentation, confounding attribution. Stress conditions included 0–6° turn noise, +1° bias per turn and 0.75 length-error correlation. See planning, paired, execution, execution_by_scene, routes and scenes CSV files in baseline/main/.
3. S3. Two continuous-coordinate two-box sets of 300 layouts each were sampled for development and testing with at least 0.7 m endpoint separation from boxes. For G, 0.55 m was the smallest tested radius meeting at least 80% coverage and below 1% simulated contact. The holdout gave routes on 297/300 and 689/76,032 contacts (0.906%). It includes direct paths and is less restrictive than the blocked subset with 3.564% contact. Replays only check consistency.
4. S4. baseline/forecast contains 1,000 unverified predictions per fixed route for five routes, including 256/1,000 model contacts in C. S6 used 660 additional scale and density cases. On 7×7 grids increasing boxes from one to four reduced G’s savings over D+ from 32.09% to 10.42%. Results across field sizes were nonmonotonic.
5. S7/S8. Four empty-field lattice tests admitted single decompositions for 35, 35, 34 and 34 of 35 goals respectively. This finite check cannot prove a general theorem. Tightening intermediate turns from <90° to ≤45° reduced graph coverage from 4,272 to 4,159 of 4,315 layouts, a loss of 113. Lower coverage does not imply faster search.
## File guide
scenarios.py generates layouts, planner.py searches, audit.py checks geometry and shortest paths, and run.py aggregates results. motion.py models motion and contact. execution.py pairs trials. radius.py, forecast.py, scaling.py and angles.py correspond to their result folders. See overview.png and baseline/. reproduce.py compares tables row by row and preserves failures. NEXT.md lists tasks. Experiments default to offline operation. Codex itself requires login and connectivity.""")
tr('validation/phase10/REPORT.md','phase10/REPORT.md',"""## Comparison
All methods use a forward 7×7 graph whose states include position and incoming vector. We copied C in memory and set only the remaining-distance queue term to zero for Dijkstra. C retains its Euclidean heuristic. Both terminate on goal removal. Independent dynamic programming verified reachability and shortest length on every layout. G and H allow early return. H0 uses error cost without shortcuts. All execute merged routes.
The 1,500 v1 layouts (seed 20270103) yielded 7,500 records across five methods. Mean checks and expansions include 654 blocked layouts with 27 infeasible cases. Motion analysis covers 627 layouts × 256 trials, or 160,512 endpoints per method. Seeds are 9100000 plus layout ID. Reference SDs are 2% for distance, 1° for initial heading and 3° for turns. Endpoint scoring continues after contact.
|Method|Mean checks|Mean expansions|Mean length (m)|RMSE (cm)|Contacts|
C and Dijkstra attain the same shortest distance but ties may yield different turns. G uses about 34.6% fewer checks than C, travels 2.23 cm farther on average and has slightly higher RMSE. H0 uses more checks and expansions than C with lower endpoint error. Counts do not measure runtime. This descriptive comparison reuses earlier cases without a new holdout.""")
def summary(folder,lines):
 name='RESEARCH_SUMMARY' if folder=='v2' else 'SUMMARY'
 tr('validation/'+folder+'/'+name+'_CN.md',folder+'/'+name+'.md',lines)
summary('v2',"""# Gate2D | Offline 2D research summary
**Ordering search by predicted error substantially reduced endpoint error here. Scoring shortcuts alone changed one route.** Each effect depends on the preceding settings.
## Verification and sample
We retained the failed Python 3.9 run. All 16 CSVs and the frozen radius from the Python 3.11.18 and NumPy 2.4.6 repeat passed another check. Independent validation hashes, statistics and paired intervals agreed. G saved 13.11% of E+ checks [10.54%, 15.80%].
We reused 100 layouts for each of 15 goals (seed 20270103) without tuning or another holdout. Of 846 direct and 654 blocked layouts, 27 blocked cases were infeasible. All six methods passed feasibility checks. Counts include failures. Motion used 627 jointly solvable blocked layouts × 256 trials, giving 160,512 per method. Seeds were 9100000 plus zero-based manifest row. Paired whole layouts were resampled within goals 2,000 times with seed 20270104.
|Method|Total checks|Endpoint RMSE (cm)|Mean length (m)|Contact rate|
## Sequential ablation
- G to Pick added 762 checks and changed 1/627 routes. Forbidding collinear successor splits then saved 1,908 checks without changing executed paths.
- With distance cost, removing the heuristic changed 252 routes and increased RMSE by 0.965 cm [0.811, 1.124]. Early acceptance makes the final route sensitive to search order.
- With zero heuristic, error cost changed 231 routes and reduced RMSE by 1.586 cm [1.400, 1.780]. H improved on G by 0.621 cm overall while adding 8.07 cm and 0.244 stops on average.
- Removing early shortcut return in H0 cut another 1.322 cm at 44.40 additional checks per blocked layout.
- Holding raw paths fixed and changing only pre-execution merging affected 30 G layouts. Simulated RMSE fell from 13.8274 to 13.8215 cm with one more contact. First-order theory predicted the opposite sign. Splits change independent length variance and later random draw alignment, limiting inference.
- The original S6 density plot uses 120 layouts per level. Increasing boxes from one to four reduced G’s check savings over D+ from 32.09% to 10.42%. In layout 556 H lowered endpoint error while contacts rose from 8/256 to 50/256. Layout 17 was infeasible.
## Limits and reproduction
Independent Gaussian SDs were 2% for length, 1° for initial heading and 3° for actual turns. A disk continuously checks square boxes and continues after contact. Feet, walls and feedback are omitted. Checks cannot replace timing. Future work should use a factorial study on a fresh frozen sample, align noise by actual travel and study contact risk separately.
The user supplied the AI-assisted package and question. Codex wrote and ran experiments and produced figures and documentation. Python ran notebook cells sequentially and four CSVs matched the first run exactly. The offline HTML uses its own random generator. Routes and checks agreed in 9,000 simulated page cases. Browser layout was untested. No robot or SDK was used. Results cannot validate D1, prove the conjecture or establish novelty.
[Report](@0) · [Offline simulator](@1) · [Notebook](@2) · [Figure overview](@3)""")
summary('phase6',"""# Phase 6 | Research summary
**The effect of error cost depends on the heuristic. Across four map sizes H reduced simulated endpoint error and contact rate with longer routes. Timing showed no clear advantage.**
## Sixteen factorial configurations
Using v1 layouts (seed 20270103), we ran 1,500 × 16 plans. Of 654 blocked cases, 627 were solvable and 27 infeasible. Each configuration had 160,512 simulations with seed 9100000 plus layout ID. Five matching v2 configurations reproduced every route and check count.
- Averaged across other factors, error cost reduced endpoint RMSE by 1.147 cm (95% interval 1.014–1.281 cm). Scoring shortcut candidates added 0.99 segment checks with negligible error change.
- The heuristic reduced RMSE by about 0.964 cm under distance cost and 0.004 cm under error cost. The lower-bound formulas differ, limiting conclusions to these implementations.
- Forbidding collinear splits saved 2.89 checks on average and raised RMSE by 0.043 cm. The earlier unchanged Pick routes were configuration-specific. Allowing splits can underestimate variance after merging under error cost, so these results do not justify splits.
## Transfer to new layouts
Only prespecified G and H transferred. Seed 20270105 generated four map sizes × five box counts × four layout preferences × 125 cases. The manifest excludes duplicates from the main study, v1 and S6. There were 3,950 direct and 6,050 blocked cases, including 4,488 solvable and 1,562 independently verified failures. Both solved 84.38% overall. All 125 clustered 7×7 cases with 12 boxes failed. NaN execution means indicate missing outcomes.
Each method produced 1,148,928 endpoints using 256 paired trials per layout and seed 12000000 plus ID. Paired whole-layout bootstrap intervals for H minus G used 2,000 draws within design groups (seed 20270106). Ablations stratified by goal. Individual intervals have no multiplicity correction.
|Metric|G|H|95% interval for H minus G|
|Checks per blocked layout|2798.64|1849.48|−1041.62 to −853.96|
|Mean planning time (ms)|19.64|22.68|−0.07 to 6.24|
|RMSE (cm)|41.24|35.15|−6.34 to −5.85|
|Mean length (m)|5.854|6.260|0.391 to 0.423|
|Contact rate|22.78%|14.81%|−8.30 to −7.65 percentage points|
Median planning times were 0.753 and 0.909 ms respectively. Each method was timed once per layout. Caching, parallel load and rare long searches affect means. In layout 9643 H reduced contacts from 155/256 to 0/256 while length grew from 9.81 to 14.09 m. H still reached 27.11% contact in corridor-biased cases. Long-range heading drift and en-route risk merit study.
Layout names indicate sampling preferences. Goal distance, relative density and solvable subsets vary with scale, confounding size effects. Independent open-loop Gaussian SDs were 2% for length, 1° for heading and 3° for turns. The disk continues after contact. These offline 2D simulations cannot validate D1, prove the conjecture or establish novelty. The user supplied the project and direction. Codex refined the protocol, programmed, ran, verified and documented the work.
[Report](@0) · [Reproduction](@1) · [Interaction](@2) · [Transfer](@3)""")
summary('phase7',"""# Phase 7 | Route order and turn error
The parent D1_RUN_GUIDE_FOR_CODEX.md supplied four actions and four routes. All results are open-loop 2D simulations. No robot, SDK or external AI-assisted d1_walk.py was used. Measurement forms stayed blank.
## Four actions
Assuming 2% length SD and 3° turn SD, we simulated each action 100,000 times using seeds 20270107 through 20270110 in order. Errors exceeded 5 cm in 3,759 and 1 trials for 120 and 56.6 cm respectively. Left and right 45° turns exceeded 5° error in 9,717 and 9,567 trials. Sampling explains differences under the symmetric model. Independent measurements remain necessary.
## Four routes
Fixed targets were (160, ±40) cm, with a 1.2 m long leg and the guide’s 0.566 m diagonal. Each of 56 conditions used 100,000 paired simulations with seed 20270111. Reference SDs were 1° initial heading and 3° turn.
|Route|Prealigned RMSE|Common +x start RMSE|
|RL long first|4.91 cm|4.91 cm|
|RS short first|7.41 cm|11.40 cm|
|LL long first|4.91 cm|4.91 cm|
|LS short first|7.41 cm|11.39 cm|
Longer travel after a turn magnifies lateral drift from a given heading error. An initial turn on a short-first route adds another error source. At zero turn noise all prealigned routes had about 3.91 cm RMSE. Report the two starting conditions separately.
## Phase 6 route stress test
Of 10,000 layouts, execution used 4,488 solvable blocked routes, excluding 3,950 direct and 1,562 infeasible cases. Each method and condition used 256 trials per layout and 1,148,928 endpoints, seed 12000000 plus original ID. Reference layout MSE and contacts matched Phase 6 exactly. The paired whole-layout bootstrap used 2,000 draws within design combinations and seed 20270112.
- At zero turn noise H exceeded G by 0.32 cm RMSE (95% interval 0.29–0.35 cm) with 0.41 percentage points lower contact. Distance and starting heading errors remained.
- At 3° turn SD H lowered RMSE by 6.09 cm (95% interval 5.84–6.34 cm). Contact fell from 22.78% to 14.81%.
- H retained lower error at 6° and 10° but still had 402,312/1,148,928 contacts at 10°. H also had lower average error under separate +1° turn bias and 0.75 length-error correlation stress tests.
Routes stayed fixed without retuning. The disk continued after contact. Feedback, feet and physical stopping were absent. Results cannot identify the exact crossover, qualify D1, select joystick duration or freeze formal trials. The user supplied the package and guide. Codex programmed, ran, analyzed and documented the offline study.
[Report](@0) · [Figure](@1) · [Layout data](@2) · [Paired intervals](@3)""")
summary('phase8',"""# Phase 8 | Risk-aware route selection
Selection was limited to the original G and H paths. Of 10,000 Phase 6 layouts, excluding 3,950 direct and 1,562 infeasible cases left 4,488 jointly solvable blocked layouts. Two fresh noise sets separated selection from scoring on existing routes.
Base sums length divided by 1 m, predicted endpoint RMSE divided by 10 cm and intermediate stops. H-Risk adds predicted contact in percent. RiskOnly uses contact alone. Ties favor H. Weights were fixed in advance. Each distinct candidate received 128 risk draws (21000000 plus ID). After freezing choices, 256 independent scoring trials per layout (22000000 plus ID) yielded 1,148,928 endpoints per method.
|Method|Contacts|Contact rate|RMSE (cm)|Mean length (m)|
**Against H, H-Risk saved 3,191 contacts, 6.92 cm and 0.127 stops on average while increasing endpoint RMSE by 0.569 cm.** The contact difference had a 95% interval of −0.349 to −0.208 percentage points. Paired whole-layout resampling within original design strata used 2,000 draws and seed 20270113. Intervals condition on fixed selections and omit reselection uncertainty.
Of 737 changed routes, 326 had fewer contacts, 225 more and 186 the same. Layout 7432 predictions were G 16/128 and H 18/128. After choosing G, independent scoring yielded G 59/256 and H 18/256. Small samples can reverse risk rankings. Selection required both candidates and 990,976 extra simulations. No speed advantage is claimed.
Length, initial heading and turn SDs were 2%, 1° and 3°. Selection and evaluation share the open-loop disk model with continued motion after contact. No new layouts or hardware were tested. D1 safety remains unknown. Test ranking stability across selection seeds before transfer to unused layouts. The user supplied the package. Codex designed the rules, programmed, ran, verified and documented the experiment.
[Report and reproduction](@0) · [Comparison](@1) · [Intervals](@2)""")
summary('phase9',"""# Phase 9 | Mathematical analysis and counterexamples
## Results under explicit assumptions
1. Empty-field nodes are (jp, ih+jq), with positive p and h, −h ≤ q ≤ 0 and the same contiguous integer lateral index range containing 0 and 1 in every row. Collinear continuation is allowed and an intermediate row is required. Every goal with j ≥ 2 admits a decomposition strictly below 90° if and only if p² + q(h+q) > 0. The proof averages dot products for indices 0 and 1 in row 1 with weights. Necessity uses j=2, i=1. Checks agreed for 4,600 parameter sets and 161,000 goals. Obstacles are excluded.
2. Swap two vectors of lengths L and l with prealigned heading and one actual turn. Assume independent zero-mean Gaussian heading errors and independent length errors of equal relative variance. Short-first minus long-first endpoint MSE equals 2(L²−l²)exp(−S/2)[1−exp(−T/2)], where S and T are initial and turn variances in radians squared. Long-first wins for nonzero turn noise and L>l. Targeting the vector sum at 3°, theoretical long-first and short-first RMSEs were 4.909 and 7.401 cm. With seed 25000000 and 200,000 simulations per condition, estimates were 4.908 and 7.406 cm.
3. G expands by distance A* until its first accepted shortcut. A diagonal shortcut adds at most 0.4(√2−1) m or 16.57 cm under this grid and candidate rule. Of 1,500 v1 layouts, 27 were infeasible. Among 627 solvable blocked layouts, 186 had detours. Layout 105 returned 1.76569 m after three checks versus the shortest 1.66491 m, a 6.053% excess.
## Fixed-sample findings
Segment dot products and shared heading errors determine analytical multisegment MSE. On 4,488 fixed solvable blocked Phase 6 layouts with 2% length SD and 1° initial heading SD, pooled G and H RMSE crossed around 0.4143° turn SD. This sample polynomial root has no status as a hardware threshold. Phase 7 used 256 trials per layout with seed 12000000 plus ID.
Phase 8 had 3,254 cases with distinct candidates. Eight independent selections per case used 128 draws each and seed 23000000 + 10000 × zero-based round + ID. Both routes appeared across rounds in 818 cases. A separate 1,024 scores per route used 24000000 plus ID. Layout 7432 originally chose G but chose H in all eight repeats. Independent contacts were G 215/1024 and H 122/1024. Separate predicted differences from estimation noise and validate on new layouts.
The analysis applies only to the offline 2D model. No robot or SDK was used. The user supplied the project and direction. Codex produced the derivations, experiments, checks and report. See the [full proofs, assumptions and reproduction commands](@0).""")
summary('Research_V2',"""# Research V2 | Offline 2D study rebuilt under the revised plan
Start with [README.md](@0). The [source register](@1) indexes the preserved earlier work. Days 01–14 represent the December 21–January 3 calendar. Work was prepared and run on December 21, 2026. Future pages document available evidence and gaps without claiming completion.
## Repeat results
- Reusing 4,315 layouts (seed 20261221), 12 methods, seven clearance settings and one angle-dependent noise setting produced 414,240 planning records. All 15 CSVs matched byte for byte in a separate directory. Replays add no independent cases.
- S1 at 0.55 m. C solved 4,272 and A solved 4,028 layouts. G saved 27.56% of D+ checks across 1,535 blocked layouts but had slightly higher endpoint error on 1,249 jointly solved blocked layouts.
- S2 used 402,800 matched executions per method on 4,028 shared layouts, seed 31000 plus zero-based manifest row. At 3° turn SD, G, H and H0 achieved 11.98, 10.52 and 8.34 cm RMSE. Angle-dependent noise gave G and H 8.71 and 8.10 cm. Both models were assumptions awaiting physics calibration at this stage.
- S3 used a 0.265 m box-center contact threshold. Even the smallest tested planning radius of 0.40 m gave below 1%. The earlier study swept disks against square boxes on a separate development sample. These definitions differ and provide no hardware safety distance. S1, S2 and S4 retained the provisional 0.55 m reference.
- S4 stored 1,000 predictions per route on five routes. Seed 44000 covered three empty-field paths, 44001 and 44002 covered B and C. C had three center-distance hits. A prealigned comparison with seed 20261221 and 100,000 draws per route gave about 7.40 and 4.90 cm.
## Status at this stage
Python cells in the [calendar notebooks](@0) ran outside Jupyter. The demo animates planar trajectories. Browser rendering was unverified. This stage used no 3D software, robot or SDK and published or submitted nothing. Physics calibration, 100 route simulations, independent comparison and video were pending. No Git commit was made. Static checks cannot establish commit times. Hardware work remained in progress.
The user provided the package and plan. Codex adapted planning code, implemented the contact and error models, ran experiments and produced figures and documentation. The applicant must verify individual contributions against original evidence. This edition establishes no general conjecture, novelty or hardware validity.""")
summary('Research_V2/mujoco_02',"""# MuJoCo batch two | Planar forecasts versus physics
**Direct travel gave the lowest empty-field error. With one required turn, late beat early. Layout C exposed a flaw in the planar contact rule.**
Local commit 1bbd50e stored routes, code, planar predictions and scatter plots before 100 Go1 simulations. Nothing was uploaded. Planar predictions interpolated forward motion, lateral drift and yaw by action magnitude from 180 prior calibration trials, using 1,000 draws per route with seed 20261224. Physics used 20 trials per route with common seeds 2026122300–2026122319, varying friction, starting position and heading. All trials were retained. None met fall or timeout criteria. Scoring continued after box contact.
|Route|Calibrated 2D RMSE|3D RMSE|3D P95|3D box contacts|
|Direct|15.14 cm|11.83 cm|17.93 cm|Empty field|
|Early|32.84 cm|34.65 cm|54.40 cm|Empty field|
|Late|20.05 cm|24.35 cm|35.01 cm|Empty field|
Late reduced RMSE by 10.30 cm versus early (paired 95% reduction interval 3.44–16.83 cm). The bootstrap resampled 20 paired perturbation IDs 10,000 times with seed 20261225. All began facing +x, so initial turns also differed. Order alone cannot explain the full effect. Direct travel of 2.433 m exceeds calibration and requires extrapolation.
For C the 0.265 m box-center rule predicted 95/1,000 contacts. Applied to body-center traces every 4 ms it found 0/20. MuJoCo recorded 15/20 contacts, all first touching box one with the left front hip, calf, thigh or left rear thigh. The first seed had left front hip contact at 9.456 s. Center tracking can miss legs and box corners. Test a shape-aware model on unused layouts.
This batch completed the Go1 route comparison only. S1–S3 still awaited calibrated repeats at this point. No physical D1 or SDK was used. The user supplied the plan. The previous batch credits open-source gait and model sources. Codex adapted software, ran and analyzed trials and documented results. Videos replay the prespecified first seed.
[Report](@0) · [Video B](@1) · [Video C](@2) · [Trial results](@3) · [First contacts](@4)""")
def day(d,lines):
 p=f'day0{d}_plan_update/Day0{d}_Gate_Update.md'
 tr('validation/'+p,p,lines)
day(5,"""# Day 5 addendum | Measurement design and stationary heading drift
December 21, 2026. Read alongside the [original Day 5 notebook](@0). This follows the December 20 Robot dog path finding: plan guide for submission scope, physics calibration and later hardware testing. Original records remain unchanged.
**Day 5 established an independent measurement design and preserved stationary sensor data. Whether walking measurements can resolve an endpoint difference near 2.5 cm remains unknown.** The revised plan marks hardware work in progress. Keep process evidence for January 3 and test dynamic accuracy later.
## 1. Original questions and evidence
### E19 | Can the camera resolve the Day 4 prediction?
Day 4 simulated an endpoint RMSE difference of about 2.51 cm between two route orders. E19 designed an independent camera check to assess whether measurement error might obscure it.
- Use the start as origin with +x forward and +y left in cm. Keep the camera, resolution, focal length, viewing angle and distortion correction fixed. Match target-center and marker heights.
- Fit corners A–D. E–I cover the start, left and right targets, long-first turn and left short-first turn. Two placements per check yield four fit observations and ten independent checks. Measure actual coordinates separately.
- The proposed maximum position error was 2 cm. Passing alone would not establish power to distinguish RMSEs. The E19 evaluation cell saved no output. The later right turn point J belongs to [Day 6](@0) and was never backfilled.
### E20 | Software preparation and stationary records
E20A recorded offline verification and staging of four SDK files. E20B listed environment checks. Neither shows that commands ran, stopping was accurate or onboard position could replace external measurement.
We reread [five E20E stationary CSVs](@0) using E20F’s fixed-bias method. Each had 600 rows. Mean Z angular velocity over the first 200 readings of recording one (nominally 10 seconds) estimated bias. For the other four, we measured heading change from each first frame and subtracted fixed bias times actual elapsed time. No refitting or device changes occurred.
|Quantity|Verified result|
|Fixed angular velocity bias|−0.093615 °/s|
|Held-out records|4 nominal 30-second recordings, 2,400 readings|
|Raw heading change RMS|1.6533°|
|RMS after offline bias removal|0.0418°|
|Relative reduction|97.47%|
These observations reflect short-term drift on one device assumed stationary. The 2,400 sequential readings are dependent. Without external angular ground truth, 0.0418° cannot supply planar turn SD or replace dynamic calibration. Historical recordings have no random seed. See [E32 window checks](@0).
## 2. Use under the revised plan
|Stage|Decision|
|January 3 submission|Keep measurement design, authentic setup photos and drift analysis. Mark only documented work complete. Label hardware validation Work in progress.|
|Pre-submission physics calibration|Plan 20 repetitions per action at 0.4, 1.2 and 2.0 m and turns of 10°, 45° and 90°, varying friction and starting pose. Update planar parameters and test forecasts on separate physics routes. This addendum performed none of these trials.|
|Post-submission D1 calibration|Use five trials per straight distance and per signed turn at three magnitudes. The earlier three trials each at 0.566 m, 1.2 m and ±45° were a pilot design and receive no credit toward new totals.|
The Day 5 plan for 40 formal trials is historical. Later attempts and 1.2 m overshoot appear in [Day 7](@0) separately from stationary data.
## 3. Draft caption
The team supplied records and the plan. Codex recalculated historical readings and prepared this addendum. There were zero new hardware trials and no robot connection, SDK use or 3D run.""")
day(6,"""# Day 6 addendum | Field calibration, control checks and experiment design
Original experiment December 19, 2026. Addendum December 21 under the December 20 Robot dog path finding: plan guide. See the [original journal](@0), [notebook](@1) and [illustrated report](@2).
**Keep the static measurements and offline rehearsals. The old calibration failed the maximum-error screen and did not cover the expanded field.** Retain taped-grid evidence, point diagrams, photos and failures for January 3. Immediate reshooting is unnecessary. Recheck before hardware scoring.
## 1. E21–E22 | Camera and coverage
E21 camera stability follows the handoff record. E22 uses 17 stops from continuous video, keeping the earlier 1.82 cm estimate separate. A–D fit the mapping, E–J were checked twice each and a final return to A tested drift. J adds the right short-first turn (40, −40) cm to Day 5. Second-pass G followed J. Point IDs preserved observations despite the order change.
|Continuous-video check|Result|
|Validation observations|12 at six positions|
|Pooled RMSE against design points|1.63 cm|
|Maximum deviation|First E, 2.88 cm|
|Above the original 2 cm maximum|3/12 at E 2.88, I 2.03 and G 2.26 cm|
|Start-to-end difference at A|About 0.35 cm|
Deviations include placement and reference errors. Agreement at A cannot establish interior accuracy. Mean error or RMSE cannot replace the original maximum criterion. Historical static video has no random seed. [Point results](@0) · [Verification method](@1)
|Range (cm)|Forward x|Lateral y|
|Original four-corner fit|−20 to 180|−60 to 60|
|Revised 7×7 nodes|0 to 240|−120 to 120|
Grid spacing of 40 cm, origin, forward direction and positive left remain consistent. Keep original route points. The new goal (240, 40) cm lies beyond the fit. **The calibrated region can differ from the visible image.** Check camera settings and marker height, surround actual paths with fit points and report individual independent errors. Prioritize E, I, G and new far points. Record a fresh mapping after camera, zoom or marker-height changes.
## 2. E23–E34 | Evidence and limits
|Record|Retained evidence|Limit|
|E23 and E26 controls|Environment checks, fault lockout and simulated stops|Dry runs did not measure braking distance or motion after real connection loss.|
|[E24](@0) and [E25](@1)|Statistical assessment and rehearsal for the old 40-trial plan. E24 simulated 10,000 reference sets with seed 241219. Long-first sample RMSE was lower in 97.97% and also passed a two-sided test in 34.88%.|These simulated proportions cannot measure D1 success. All 40 E25 entries were synthetic.|
|[E27](@0) heading|Across six nonzero single-marker placements, two algorithms gave about 2.27° and 2.28° RMSE against nominal angles.|Independent angle truth was absent. These cannot estimate turn noise. All 12 E27-B pilots were synthetic.|
|[E28](@0) sensitivity|Seeds 241219 and 280620, 10,000 sets per scenario. Ranking reversed in 1.34% with fixed targets and localization noise versus 18.52% with artificial target rotation and noise.|Fix field targets and log initial heading separately. Rates depend on assumptions.|
|[E29](@0) through [E31](@1)|Block design, order sensitivity and randomization.|E18 and E31 were alternatives for one planned study.|
|[E32](@0) through [E34](@1)|Static drift review, timing sensitivity and a two-leg error model. E34 used seed 340620 and 200,000 sets per scenario across 12 scenarios.|Analytical and simulated agreement checks implementation only. External measurement is still needed.|
## 3. Revised plan
**Before submission.** Focus on the planner, planar experiments and physics simulations. Label footage, dry runs, planar forecasts and physics execution separately. Separate physics calibration from evaluation routes. Static readings cannot substitute for motion calibration. The old 40 trials are no longer required for submission.
**After submission.** Verify control and actual stopping before the revised [Day 5](@0) actions. Score direct, early and late routes to one goal five times each by independent overhead video. Test B and C three times each. Supervise and randomize, retaining failures and aborts. Record onboard and external measurements separately. See [Day 7](@1) for later RL attempts and E173.
## 4. Draft caption
The team supplied original video analysis, field records and plans. Codex checked documents and historical data and drafted this addendum. No new measurements, remote connection, SDK operation or 3D run occurred.""")
day(7,"""# Day 7 hardware addendum | Revised December 20 plan
Recorded December 20, 2026 and updated December 21. Based on “What is submitted on January 3” and later hardware work in Robot dog path finding: plan guide. Read with the [journal](@0). E35–E167 findings and chronology remain intact.
**Exploration and archiving are complete. D1 validation remains in progress and formal collection is deferred.** Through E167 no route could be independently scored. This review adds zero hardware trials.
## 1. Plan changes
The January 3 submission centers on the planner, planar experiments and physics simulation. At this point physics calibration of planar parameters and separate route tests were planned. Show the taped field, attempts, failures and open issues as **Work in progress**. Physics simulations cannot count as D1 measurements.
E18 and E31 are two alternative orders for one 40-trial study with ten blocks each. Neither started. Retain both forms and the historical 0/40 status. The revised submission does not require those trials. Earlier practice receives no new trial credit.
## 2. Day 7 evidence
|Practice|Target and order|Onboard leg one / turn / leg two|Assessment|
|E96-P1|Right, long first|101.04 cm / −28.45° / 81.36 cm|No independent endpoint|
|E96-P2|Right, short first|74.29 cm / +36.55° / 77.21 cm|No independent endpoint|
|E116-P1|Right, long first|109.16 cm / −54.06° / 66.14 cm|Manual correction, no independent endpoint|
The target was (160, −40) cm with left positive. Only RL and RS were attempted. LL and LS remained untested. Scorable app runs numbered 0/3. Changing the heading reference for E96 run two changed estimated error from 26.15 to 17.74 cm, reversing its rank against 20.60 cm on run one. The day cannot establish which order was more accurate.
[Segment data](@0) · [E96 recalculation](@1) · [Coverage](@2)
Six short SDK diagnostics lasted 483.76–513.10 ms from request to stop request. They establish neither displacement nor braking distance. E162 showed front-leg movement without obvious forward body movement. Retain fault and recovery records. Later walking does not reclassify those six tests.
[Short tests](@0) · [E167 audit](@1)
## 3. Later work counted separately
The later RL archive spans late December 20 and early December 21 Pacific time. It used the AI-assisted external tool d1_walk.py. Two attempts completed movements and one aborted on collision avoidance. Keep the abort. The third used a different avoidance setting. All lacked independent starting and ending positions, giving 0/3 scorable trials. Some command sequences executed, but accuracy and stopping remain unverified.
E173 targeted 120 cm. Field reports gave 150 cm on all three attempts, using the corrected field value for the first. Stationary onboard estimates were 121, 119 and 119 cm. Field distances exceeded target by 30 cm or 25% each. The old ±5 cm screen passed 0/3. Odometry, stopping and measurement reference remain possible causes. Do not apply a 25% correction or substitute these data for physics calibration.
[Later RL archive](@0) · [E173 trials](@1)
## 4. Field and measurement
Keep the 40 cm taped grid, origin, +x forward and +y left. E22 fitted x from −20 to 180 cm and y from −60 to 60 cm. Twelve continuous-video checks against design points gave 1.63 cm RMSE and 2.88 cm maximum. Placement errors contribute. Three of 12 exceeded 2 cm.
The revised 7×7 grid spans x from 0 to 240 cm and y from −120 to 120 cm. Goal (240, 40) cm exceeds the calibration. Keep earlier evidence. Before measurement, check overhead coverage, marker height and independent reference errors. Separate onboard and external readings. Expanded-field accuracy remains unknown.
[E22 validation](@0)
## 5. Hardware work after January 3
All entries are planned. Independently verify program control, physical stopping and measurement conditions first. Supervise every attempt, randomize order and retain failures and aborts without replacement by successes.
|Task|Revised design|Planned trials|
|Straight calibration|0.4, 1.2 and 2.0 m, five each|15|
|In-place turn calibration|10°, 45° and 90°, five per direction per magnitude|30|
|Empty-field accuracy|One goal, five each direct, early and late, overhead scoring|15|
|Obstacle routes|Three each on B and C|6|
Counting each signed turn separately gives 66 trials excluding control and stopping checks. The 90° action is for calibration only. Planned route turns stay strictly below 90°. Fix one goal and record prealignment or initial turns. The four mirrored historical routes cannot stand in for the revised three routes.
Planned box centers are (1.2, +0.2) m in B and (0.8, +0.6) and (1.6, −0.2) m in C. Goal (2.4, +0.4) m. These coordinates await physical verification.
## 6. Draft Maker Portfolio caption
Use authentic field photos and corresponding raw material with operator and contributor credits. The team supplied the plan and records. Codex reviewed sources, recalculated and edited this addendum without new physical measurements. Logs, equipment state and experiment versions remain unchanged.""")
pf='Research_V2/preflight'
summary(pf,"""# The 90° Gate | Offline findings
**The clearest finding is a blind spot in the original contact rule.** The physics engine registered obstacle contact in 45 of 1,070 Go1 trials. When applied to recorded poses, center distance missed all 45. A rectangle rotating with heading detected all 45 and produced three false alarms. It omits leg articulation and cannot establish physical safety margins.
Before execution the selectors differed on only two of 50 new layouts. Contacts fell from 27/500 to 23/500, a change of −0.8 percentage points with a goal-stratified paired bootstrap 95% interval of −2.4 to 0. Layout 40 accounted for the entire reduction. Excluding it leaves 23/490 for both. Endpoint RMSE changed from 36.47 to 36.50 cm. The evidence remains insufficient to establish consistent prevention.
Across 4,315 existing planar layouts, G used 27.6% fewer checks than D+ on the 1,535 with blocked direct paths. Raising G’s radius from 55 to 65 cm cut coverage from 4,272 to 3,334 layouts. Compare contact rates alongside coverage.
All 18 replay file comparisons passed. Replays add no observations. The report documents models, seeds and limits. The project team supplied plans and historical records. Codex assisted with programming, execution, verification, video and writing. All new results are simulations. D1 validation remains pending.""")
tr('validation/'+pf+'/HANDOFF_CN.md',pf+'/HANDOFF.md',"""# D1 field handoff | Collection pending
At this handoff **0/66** formal hardware trials under the revised design have been collected. Measurement follows the January 3 submission. Earlier practice, simulation repeats and aborts do not count as valid new observations. Field personnel should review the following.
1. **Recalibrate the field.** The original corners spanned x from −20 to 180 cm and y within ±60 cm. Goal (240, 40) cm lies outside. Earlier validation gave 1.63 cm RMSE and 2.88 cm maximum with three of 12 checks above 2 cm. Cover the full 240 × 240 cm field and actual motion boundaries. Record origin, positive axes, body reference point, camera location and independent checkpoint errors. Set acceptance criteria before testing and pause if they fail.
2. **Check measurement consistency.** For three earlier 120 cm commands, onboard readings were 121, 119 and 119 cm while all field reports gave 150 cm. Compare tape and overhead measurements, endpoints, scale and signs. These data alone cannot justify a correction factor.
3. **Confirm field authorization.** Allen, Jeff and the site lead should confirm control method, supervisor, independent stopping capability, boundaries and abort criteria. Document control and stopping checks separately. Pause if any item remains unresolved. This document grants no equipment authorization.
4. **Preserve evidence.** Copy planned_66.csv to a fresh collection folder. The suggested order uses seed 20261228 to shuffle conditions within each block of each stage. Freeze actual order only after confirming conditions. Retain original videos, independent starting and ending poses, onboard estimates, contacts and abort reasons. Leave missing values blank and preserve failures. Assign new IDs to additional trials. Use cm and degrees and verify positive axes on site. Compute Euclidean distance from independent endpoint to planned goal. Report valid, attempted and missing counts separately.
|Stage|Conditions|Planned count|
|Straight|0.4, 1.2 and 2.0 m, five each|15|
|Turns|±10°, ±45° and ±90°, five per signed angle|30|
|Empty field|Direct, early and late, five each. Fix goal and initial heading and record prealignment.|15|
|Obstacles|B and C, three each|6|
Reserve 90° for isolated calibration. All route turns must stay strictly below 90°. Planned goal (2.4, 0.4) m, B box center (1.2, 0.2) m, C centers (0.8, 0.6) and (1.6, −0.2) m. Verify physical dimensions and boundaries first. Separate hardware calibration and evaluation. Freeze predictions before scoring. Three trials per layout are exploratory.
The applicant still needs to verify individual contributions, authentic photos and permissions. Credit AI, model and control-policy sources. Nothing has been uploaded or submitted.""")
tr('validation/'+pf+'/index.html',pf+'/index.html','''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gate2D · Offline research</title>
<h1>Can detecting contact help prevent it?</h1>
<p>On recorded trajectories the rectangle detected all 45 contact trials with three false alarms. Before execution it changed route choice on only two of 50 layouts. <b>All four avoided contacts came from one layout.</b></p>
<nav><a href="Gate_Final.mp4">Film · 1 min 43 s</a><a href="SUMMARY.md">Summary</a><a href="REPORT.md">Full report</a><a href="Gate_Final.ipynb">Notebook</a><a href="HANDOFF.md">Field handoff</a><a href="planned_66.csv">Planned trials</a></nav>
<h2>Search efficiency and coverage</h2><img src="planar.png" alt="Planar checks, endpoint error, contact rate and coverage">
<nav><a href="planar.pdf">Vector figure</a><a href="calibrated/summary.csv">Planar summary</a><a href="trials.csv">Go1 simulations</a><a href="comparison.csv">Methods</a><a href="intervals.csv">Paired intervals</a><a href="changes.csv">Changed layouts</a><a href="protocol.md">Protocol</a></nav>
<footer>Go1 · MuJoCo Menagerie / MuJoCo Playground · Codex assisted with development, analysis and production. Formal D1 trials completed 0/66.</footer></main></html>''')
import zipfile,hashlib,subprocess,os,base64,html
with zipfile.ZipFile('../'+pf+'/Offline_review.zip') as z:
 for name in z.namelist():
  if name not in ['index.html','SHA256SUMS'] and '_CN' not in name:
   z.extract(name,pf)
for name in ['v2/RESEARCH_REPORT.md',*[f'phase{i}/REPORT.md' for i in range(6,10)],'phase11/MANUSCRIPT.md','Research_V2/REPORT.md','Research_V2/mujoco_01/README.md','Research_V2/mujoco_02/REPORT.md']:
 p=P(name);p.parent.mkdir(exist_ok=True,parents=True);shutil.copy(P('..')/p,p)
docs=sorted(P('.').rglob('*.md'))
def adjust(m):
 url=m[1]
 if url.startswith(('https:','http:','#')):return m[0]
 if '07_Research_Journal/' in url and '_EN.' in url:
  return ']('+P(url).name.replace('_EN.','.')+')'
 if url=='../v1_en/REPORT.md':return '](../v1/REPORT.md)'
 url=url.replace('SUMMARY_CN' ,'SUMMARY').replace('HANDOFF_CN','HANDOFF')
 target=p.parent/url
 if not target.is_file() or (p.parent==P('v1') and url.startswith('../v1/')):
  orig=P('..')/p.parent/url
  if orig.exists():url=os.path.relpath(orig,p.parent)
  else: print('missing',p,url);return ']('+url+')'
 return ']('+url+')'
for p in docs:
 text=p.read_text().replace('This English edition uses','This report uses').replace('This English translation was prepared after scoring.', 'This copy was prepared after scoring.').replace('English protocol','protocol')
 p.write_text(re.sub(r'\]\(([^)]+)\)',adjust,text))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
folder=P(pf)
files=sorted(x for x in folder.rglob('*') if x.is_file() and x.name!='SHA256SUMS')
(folder/'SHA256SUMS').write_text(''.join(digest(x)+'  '+str(x.relative_to(folder))+'\n' for x in files))
for url in re.findall('(?:href|src)="([^"]+)"',(folder/'index.html').read_text()):assert (folder/url).is_file()
subprocess.run(['python3','verify_review.py'],cwd=folder,check=True,stdout=subprocess.DEVNULL)
with zipfile.ZipFile('Offline_review.zip','w',zipfile.ZIP_DEFLATED) as z:
 for x in files+[folder/'SHA256SUMS']:z.write(x,x.relative_to(folder))
head='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gate2D | Research library</title><style>body{margin:auto;max-width:940px;padding:4vw;font:17px/1.65 system-ui;color:#143346}a{color:#006c68}h1,h2,h3{line-height:1.24}section{border-top:3px solid #008875;margin-top:3em;overflow:auto;break-before:page}table{border-collapse:collapse;font-size:.9em}td,th{border-bottom:1px solid #9ebbbd;padding:.45em;text-align:left}th{background:#e0efec}img{max-width:100%}pre{overflow:auto;background:#eff5f5;padding:1em}nav{display:grid;gap:.45em}small{color:#476374}code{overflow-wrap:anywhere}@media print{section,pre{overflow:visible}pre{white-space:pre-wrap}}</style><main id="top"><small>GATE2D</small><h1>The 90° Gate</h1><p>Start with the final offline review. Earlier reports preserve the evidence and open questions at each stage. Hardware observations appear separately in the Day 5–7 addenda. Codex compiled this report from the project records.</p>'''
order=[folder/'SUMMARY.md',folder/'REPORT.md',folder/'HANDOFF.md']
order+= [p for p in docs if p not in order]
links=[];sections=[]
for i,p in enumerate(order):
 s=p.read_text()
 label=str(p).replace('/','  /  ').replace('.md','').replace('_',' ')
 def media(m):
  pic,txt,url=m.groups()
  if url.startswith(('https://','http://')):return m[0]
  if pic and (p.parent/url).is_file() and url.endswith(('.jpg','.png')):
   return '!['+txt+'](data:image/png;base64,'+base64.b64encode((p.parent/url).read_bytes()).decode()+')'
  return txt
 s=re.sub(r'(!?)\[([^\]]+)\]\(([^)]+)\)',media,s)
 block=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--id-prefix',f'd{i}-'],input=s,text=True)
 links.append(f'<a href="#doc{i}">{label}</a>')
 sections.append(f'<section id="doc{i}"><p><a href="#top">Contents</a> · {label}</p>'+block+'</section>')
P('Reports.html').write_text(head+'<nav>'+''.join(links)+'</nav>'+''.join(sections)+'</main></html>')
P('index.html').write_text(head+'<p><a href="Reports.html">Read all reports in one page</a> · <a href="'+pf+'/index.html">Watch the film and review data</a> · <a href="Offline_review.zip">Download the review package</a></p><nav>'+''.join(f'<a href="{p}">{p}</a>' for p in order)+'</nav></main></html>')
for p in P('.').rglob('*'):
 if not p.is_symlink() and p.suffix in ['.md','.html','.ipynb','.csv','.json']:
  assert not re.search(HAN_IDEOGRAPH,p.read_text()),p
print(len(docs),'English documents')
with zipfile.ZipFile('Offline_review.zip','a',zipfile.ZIP_DEFLATED) as z:z.write('Reports.html')
with zipfile.ZipFile('Offline_review.zip') as z:
 assert z.testzip() is None
 for name in z.namelist():
  if name.endswith(('.md','.html','.ipynb','.csv','.json','.py')):assert not re.search(HAN_IDEOGRAPH,z.read(name).decode()),name
 print('Verified',len(z.namelist()),'archive entries')
