# From acute decomposition to a minimum-turn lattice path

**Gate2D V6 • Research note • Offline, one intermediate bend**

A proof that a split exists need not supply the gentlest split. Using the forward layers of Ziming Tang's *Classification of acute decomposition in rank-two lattices*, we derive an optimal free-space construction and a separate algorithm for fields with circular exclusions. Both exploit the same freedom: the first leg may advance more than one layer.

**Main result.** On 360 fresh fields at 1,280 forward intervals, the layer search found a feasible acute bend in 274 fields and ruled one out in 86. It used 89.2% less mean query time than a Halton-seeded spatial tree in the matched first-feasible comparison. Optimizing the turn reduced the mean bend from 56.54° for that baseline to 26.37°. An independent exhaustive scan agreed on all 5,880 geometry–resolution cases, including the optimum turn and the shortest acute length. These results concern a specified subproblem. They do not establish a general autonomous navigation improvement or a priority claim.

[Explore all 360 square fields](Explorer.html) · [Proofs](#proofs) · [Comparison with prior work](#prior)

![Computed examples on the finest fresh square lattice. Blue shows the acute region, green its 45° subset, and orange disks the exclusions. Scene 25 illustrates an improvement. Scene 230 illustrates a tradeoff.](routes.png)

## 1. The problem and its origin

In the supplied manuscript, Section 4.3, Theorem 10 reduces the empty-half-plane acute decomposition property (ADP) to a neighboring-vector test. Corollary 11 identifies the critical displacement α+2β. Corollary 12 proposes a first-layer summand. The paper's classification concerns all decomposable vectors, with no obstacles. V6 asks what changes for **one specific destination** with a finite field and obstructed legs.

Choose the boundary-adapted reduced basis α=(0,h), β=(s,q) with h,s positive and −h/2 ≤ q ≤ 0. Write the destination as D=Aα+Bβ=(L,Y) with B≥2. The project sets s=1 in grid units. Every legal bend has a unique representation

    p = iα + jβ = (sj, hi + qj),   i integer,   1 ≤ j < B.

Here j is the forward layer. Both legs advance. The bend angle φ is the change between the two travel directions, with no cost or constraint on starting and ending orientation. Straight continuation is allowed. We require d=p·(D−p)>0, so φ<90°. A straight segment through any open clearance disk fails. Tangency is allowed. A failed query rules out a single bend within these assumptions. More bends may still work.

**Operational difference.** The manuscript supplies at least one acute split on an ADP lattice. It does not promise a minimum angle or a collision-free split. The algorithm retains the paper's coordinates, determinant and height constraints. Its tangent bounds come from the obstacles. It remains usable for individual targets even on lattices failing the universal property.

## 2. What the circle and the angle actually do

The acute region is the open disk with diameter from the current point to the goal. In local coordinates,

    d = ‖D‖²/4 − ‖p−D/2‖²,     c = det(p,D) = sh(jA−iB).

The two inequalities d ± c cot τ ≥ 0, together with d>0, select the lens for a turn no larger than τ, 0<τ≤90°. This region is a **filter on a two-leg completion**. It is not a safe global constraint on every waypoint of a longer path.

The paper's critical angle is θ=angle(β,β+α), with cot θ=[s²+q(h+q)]/(sh). V5 showed that θ bounds the *minimum achievable* split angle in the empty half-plane. We tested two uses.

* **Fixed cap.** At 1,280 intervals the square lattice has θ=45°. Only 215 of 274 feasible fields admitted a bend that small. The hard cap lost 59 solutions. The 26.57° fine grid lost 115 and the 63.43° oblique grid lost 21. These grids differ in sampling as well as angle.
* **Adaptive cap.** Once a real clear bend is found, its measured angle is a valid upper bound on the optimum. Tighten the lens whenever that angle improves. This preserves the optimum. Trying θ first and restarting if necessary cost 21.7% more mean time in the fresh square benchmark (95% paired interval 17.0–26.7%). The historical difference was inconclusive. The underlying cap cost depends on implementation. The test restarted from scratch.

![Time for all queries by regime, exact angle coverage, and cumulative visits for solved cases. A visit means one forward layer on one side of the chord.](results.png)

## 3. Two improvements to the original split {#proofs}

### 3.1 Free space. Find the best pair of directions

If gcd(A,B)=d₀>1, take one copy of D/d₀ and the remaining d₀−1 copies. The angle is zero. For a primitive target solve Aj−Bi=1 with 1≤j<B using the modular inverse of A modulo B. Take (i,j) and (A−i,B−j) in the paper's basis.

**Proof.** Their coefficient slopes i/j and (A−i)/(B−j) straddle A/B and have cross-difference one. Any integer pair whose slope lies strictly between them has positive integer coordinates in this unimodular pair. Its height is therefore at least B. Every admissible split uses two smaller heights, so its slopes must enclose this same interval. Direction is the increasing function arctan((q+ht)/s) of coefficient slope t. Hence no split turns less. With either ordering fixed, the narrower pair also gives the shortest length by the nested-triangle argument below. If the minimum reaches 90°, no acute split exists for the target.

The underlying arithmetic is the classical Farey parent construction. Its use here gives a constant number of candidates after a logarithmic integer calculation. It also recovers the worst-case angle: the optimal interval fits between consecutive integer directions k and k+1. Their angular gap is the integral of s/(s²+t²) from q+kh to q+(k+1)h. The reduced choice makes the interval at k=0 closest to the peak at zero. The witness α+2β attains its gap.

**Example.** For D=(6,1) on the square grid, Corollary 12 gives (1,1)+(5,0), turning 45°. The optimal split (1,0)+(5,1) turns 11.31°. On each of five bases, the calculation matched a separate fixed-layer minimization for A from −32 through 32 and B from 2 through 32. Exactly 1,800 of 2,015 coefficient pairs per basis reduced the angle relative to the specific signed first-layer split. These 10,075 deterministic checks include nonprimitive targets and targets on non-ADP grids. They are not a distribution of obstacle successes. The direction-optimal pair can still hit a box.

### 3.2 Obstructed fields. Use the full layer structure

The search below is separate from the Farey calculation. The performance results do not count a Farey shortcut. Reflect vertically for the lower side so it suffices to describe bends above the chord. Write g=Y/L in these reflected coordinates. For a bend at (x,y), its graph over the field is

    f(t) = min(a t, Y + b(L−t)),   0 ≤ t ≤ L,
    a = y/x ≥ g,     b = (y−Y)/(L−x) ≥ −g.

A larger a or b raises this graph pointwise, and the turn is arctan a + arctan b. The length is also nondecreasing in this partial order. To see this, an inner apex lies in the triangle formed by the outer apex and the endpoints. The sum of its distances to the endpoints is convex, so its value is bounded by the largest value at the three vertices, which occurs at the outer apex.

**Lemma 1. Mandatory obstacles.** Start with lower slope bounds (a₀,b₀)=(g,−g). If their graph intersects the interior of a disk, *every* feasible graph on this side must pass above that disk within the strip. Indeed every candidate lies above the bounds at the intersection point. A continuous clear graph cannot switch sides within a connected open disk intersected with the strip. Equivalently the continuous function f(t)−v on disk points (t,v) has a constant sign there. It is nonnegative at the witness and must be positive in the interior.

The necessary updates are the maximum of the current bounds and the two suprema of v/t and (v−Y)/(L−t) over open disk points in the strip. Applied to a disk centered at (u,v) of radius R with u>R, the start tangency slope is

    (u v + R √(u²+v²−R²)) / (u²−R²).

Use reflected endpoint coordinates (L−u,v−Y) at the goal. When u≤R and v≥0 there is no finite upper route past a forced disk with the endpoint strictly outside it. For v<0 the equivalent rationalized formula (v²−R²)/(uv−R√(u²+v²−R²)) covers u=R. The code assumes centers within the strip and endpoints strictly outside the disks. For a forced disk extending through the opposite boundary, either its upper section there exceeds that endpoint, ruling out that side, or the upper tangent extremum lies inside the strip. In the latter case the disk rises above the direct chord somewhere inside and is no higher than the chord at the opposite boundary. Concavity of the upper semicircle prevents a larger slope beyond that boundary.

Each promoted disk is satisfied by both supporting lines. There are at most m promotions for m disks. In exact arithmetic the final clear lower graph, if it fits the field, is the least continuous graph on that side. Its apex is

    x* = (Y + L b₀)/(a₀ + b₀),     y* = a₀ x*.

Here the starting chord is strictly blocked, so at least one promotion is required. If no side works, the solver returns a failure for this model.

**Lemma 2. Discrete layer jumps.** At x=sj the necessary height is the *maximum* of the two required line heights because both candidate slopes must exceed their bounds. The graph itself uses a minimum. With side sign ε=±1 applied to the original y coordinate, the first admissible height on that layer is bounded below by

    Hⱼ = max(a₀sj, Y+b₀(L−sj))
    yⱼ = εqj + h ceil((Hⱼ−εqj)/h).

Here Y, a₀ and b₀ already incorporate reflection. The term εqj is essential on a sheared grid. Test the rounded bend. If it hits another disk, every higher feasible bend on this same layer must pass above that disk by Lemma 1. Apply its tangent bounds **locally** and jump to the next possible lattice height. Do not impose a local promotion globally. Once the first clear point is found, all higher ones have larger turns and no shorter lengths. A fixed layer requires at most m promotions, with no scan through every transverse index.

**Lemma 3. Outward stopping.** The continuous layer lower bound Hⱼ has its cusp at x*. Left of x*, b stays at b₀ while a increases as x decreases. Right of x*, a stays at a₀ while b increases as x increases. Thus both continuous lower bounds on angle and length are monotone on each outward sweep. Start at the two layers bracketing x*. Once a continuous lower bound cannot beat a verified incumbent, terminate that sweep. Use the angle inequality for minimum turn or the sum of distances for minimum length. Optimizing length with an angle incumbent would be unsound.

These arguments give completeness and optimality under exact arithmetic for the stated one-bend model. Setting the first-feasible mode stops at the first accepted point, without an optimality guarantee. Straight scans of m disks at each promotion give a conservative worst case O((1+B)m²) time and O(m) storage for this implementation. The argument avoids the quadratic enumeration of lattice nodes at fixed m. It does not give a uniform constant bound.

### 3.3 A conditional refinement bound

Fix the physical geometry, one side and its least continuous apex strictly inside the field, with turn strictly under 90°. Suppose all unpromoted disks have positive separation from that graph. Refine the physical lattice with forward pitch s approaching zero and h=O(s), preserving the same endpoint. The nearest forward layer has |x−x*|≤s/2. Since H is Lipschitz with constant M=max(|a₀|,|b₀|), rounding upward costs at most Ms/2+h in vertical displacement from the apex. The rounded path clears promoted disks by construction. Positive slack preserves the other constraints for sufficiently fine pitch.

Away from the endpoints the angle and length functions are locally Lipschitz, so that candidate is within O(s) of the continuous optimum. On either side of x*, the continuous angle lower bound has strictly positive outward derivative magnitude there. For example on the left its magnitude is (Y+Lb₀)/(x*²(1+a₀²)). This follows by differentiating arctan a with b=b₀. Hence competitive layers lie within O(s) of x*, or O(1) layer visits for this fixed nondegenerate side. The constants depend on the scene. This conditional conclusion need not describe fields with pinches or nearly parallel supports. In the fresh square run, the median was seven visits over both sides among solved queries. The maximum over all queries was 1,192 visits.
## 4. Comparison and evidence

We fixed the scene files and design before scoring. A fresh set of 360 independent fields (seed 20270121) uses six signed slopes ±1/8, ±1/4, ±3/8, with 20 per slope in each regime. Tight fields measure 2.4 m across with two boxes, open fields 12 m with eight, cluttered fields 6 m with 18. Centers are sampled uniformly, rejecting overlapping 30 cm boxes, endpoint violations and direct-clear queries. The geometric test uses 55 cm exclusion radii, including in clutter where disks can overlap. The start is (0,0) and the goal is (width, slope × width). Field ordinates are within half the width on either side of zero.

The same fields were tested at 80, 320 and 1,280 forward intervals on each grid. The bases (h,q) are square (1,0), fine (0.5,0), oblique (1.25,−0.5), critical (2,−1) and negative (2.5,−1.25). At s=1 the last two fail the strict universal ADP condition. They still have many individually soluble instances. Cell areas and transverse densities differ. These repeated tests are not independent field samples.

### Matched comparisons at 1,280 intervals

The square field admits 1,279 × 1,281 = 1,638,399 potential intermediate points before the angle test. The following are measured means including failures for time and disk tests. Turn and stretch (length divided by direct distance) use the same 274 solved cases. The 86 failures are retained.

| Method | Mean µs | Median µs | p95 µs | Disk tests | Turn | Stretch |
|---|---:|---:|---:|---:|---:|---:|
| Halton + spatial tree | 0.761 | 0.075 | 3.498 | 733 | 56.54° | 1.1286 |
| Multiscale ADP + tree | 0.772 | 0.067 | 3.536 | 782 | 65.51° | 1.1799 |
| Layer first feasible | 0.082 | 0.067 | 0.192 | 50 | 31.97° | 1.0491 |
| Layer minimum turn | 0.169 | 0.142 | 0.309 | 88 | 26.37° | 1.0368 |
| Layer shortest acute | 0.179 | 0.142 | 0.300 | 83 | 26.44° | 1.0367 |

The matched feasibility comparison against Halton reduced mean time by 89.2% (paired 95% interval 87.3–90.8%), disk tests by 93.2% and mean stretch by 7.04%. Among successes alone, mean time was 0.067 versus 0.368 µs. Among failures it was 0.130 versus 2.013 µs. A disproportionate share of the aggregate gain came from difficult cluttered cases. The arithmetic is more trustworthy than generalizing tiny absolute times to other machines.

**Counterevidence.** In open fields Halton's median was 0.042 µs versus 0.067 µs for layer first, and Halton's mean of 0.197 µs beat 0.238 µs for minimum turn. First feasible and optimizing are different tasks. The exact-turn search beat first-feasible Halton on aggregate mean time in the fresh mix, but in the historical sample its 95% interval for the difference included zero. Timing is not a universal ranking.

**Path quality.** On 55 of 274 fresh square successes, the shortest acute answer used a larger turn than the minimum-turn answer. Scene 230 trades about 2.15 cm more travel for a 10.13° smaller turn. Scene 25 reduces the Halton bend from 81.64° to 41.59° with 149,040 clear acute points available. These examples were selected after analysis to show different effects.

### Which change mattered?

| Exact objective and strategy | Mean µs | Mean layer visits |
|---|---:|---:|
| Angle, spatial branch-and-bound | 350.276 | — |
| Angle, every layer with local disk jumps | 59.014 | 2,558 |
| Angle, also propagate globally forced disks | 4.251 | 1,552.6 |
| Angle, also stop by the current best lens | 0.169 | 12.95 |
| Angle, try paper angle first then restart | 0.206 | 12.72 |
| Length, spatial branch-and-bound | 14.571 | — |
| Length, layer search with length bounds | 0.179 | 12.69 |

The spatial controls seed with Halton points, split rectangles, discard tiles in a common disk shadow, and bound the angular quadratics or broken-line length over tiles. They are research implementations of geometric search. Their ordering can be poor for proving optimality. The internal ablation above is more informative than using the slowest implementation as the headline. Global propagation alone saved 92.8% versus the full layer sweep. Outward stopping saved another 96.0% relative to the propagated scan. The time savings combine geometry, inspection order and early rejection. The paper's empty-grid test alone explains none of these percentages.

### Scale, replay and independent validation

| Square intervals | Fields | Solved | Mean first µs | Mean optimum-turn µs | Mean optimum turn |
|---|---:|---:|---:|---:|---:|
| 80 | 360 | 272 | 0.084 | 0.150 | 27.21° |
| 320 | 360 | 274 | 0.080 | 0.148 | 26.56° |
| 1,280 | 360 | 274 | 0.082 | 0.169 | 26.37° |
| 1,024, historical | 480 | 462 | 0.050 | 0.139 | 24.32° |

We separately replayed the archived V5 sample (seed 20270119). The common V6 harness adapts the tree for non-square grids. Its midpoint rounding differs on some negative indices. Halton returned 467/480 identical bend records including failures, and dyadic 453/480. All changes were in fallback cases. The unchanged V5 program reproduced every non-timing field in its 3,840 records. Under the V6 harness, the mean time advantage for first feasibility over Halton was 71.7% (58.2–80.3%) but its median was slower, 0.050 versus 0.042 µs.

A separate shuffled batch check used the original V5 functions with a wider obstacle array. It included query preparation and accumulated lengths. Median across 21 whole-field passes (seed 20270123), in µs per query, for the fresh square set was 1.775 for V5 Halton, 1.708 for V5 dyadic, 1.615 for a single-blocker tangent heuristic with Halton fallback, 0.292 for layer first and 0.536 for layer minimum turn. The one-blocker control suggests that inspecting all forced constraints matters. The initial comparison adapter failed on the new 18-box regime because the V5 array held eight. Its incomplete timings were discarded. See correction.md.

**Audit.** The independent C++ enumeration scans every available transverse index at every layer. It uses projected point-to-segment distance, integer comparisons of angular ratios, and separate minima for angle and length. A separate Python checker re-evaluates the returned points. All 58,800 method rows across 5,400 fresh and 480 historical queries passed. That includes 45,630 successful method outputs. The same scene can yield many rows. The verification compares angles in degrees and lengths in meters to 1e−7. This is numerical evidence, not certified exact real arithmetic.

**Failure and repair.** Integer stress tests exposed 43 erroneous method outputs on 12 scenes in the original solver. An intermediate tangent rounded into an obstacle could cause an unjustified promotion. The repair requires a conservative penetration margin for that intermediate inference only. It does not shrink disks in the final tests. A near-tangent constraint can be deferred to the discrete stage. All 20,000 small blocked integer scenes (seed 20270124) then passed four solver modes against integer collision tests, including 8,291 scenes admitting a tangent route. Of these 20,000 scenes 14,932 were solvable. The stress set was reused after diagnosis. A fresh post-repair run (seed 20270125) also passed all 50,000 problems, 37,286 soluble and 20,675 admitting at least one tangent route. We reran the primary tests and no returned point or objective changed. The first run remains in first_pass. Near-degenerate real inputs still warrant robust predicates.

**Timing and uncertainty.** Apple clang 21.0.0 on arm64 at -O3, single thread. We rotated method order, timed five calls per round over five rounds and used the median per-call time for each query. File parsing, setup and final common unit conversion were excluded. Percentile intervals use 2,000 paired scene resamples within each slope and regime, seed 20270122. They describe scene uncertainty conditional on timings, not cross-machine variance. Historical checks, the shuffled comparison and integer stress tests are distinct from the primary fresh comparison.

## 5. What may be original? {#prior}

### Prior art and claim boundaries

**The ingredients have precedents.** Thales' disk, the constant-angle lens, rational neighbors, tangents, interval search and branch-and-bound are established ideas. The following sources informed a focused search of the public web and arXiv. Search terms included acute lattice decomposition, Farey parents, acute stencils, one-bend visibility, two-link shortest paths, minimum turn, disk tangents and grid intervals.

| Earlier work | Related idea and distinction |
|---|---|
| Tang, supplied manuscript, Theorem 10 and Corollaries 11–12 | Height, reduced basis, neighboring directions and a witness. V6 changes existence into constrained optimization. |
| [Farey sequences and Stern–Brocot mediants](https://r-knott.surrey.ac.uk/Fractions/fareySB.html) | Classical rational arithmetic behind the free-space pair. |
| [Liu and Arimoto, tangent graphs](https://journals.sagepub.com/doi/10.1177/027836499201100409) | Curved obstacles and tangent paths predate this project. V6 uses tangent inequalities to bound a lattice bend directly. |
| [Mirebeau, efficient fast marching](https://arxiv.org/abs/1208.1430) | Acute lattice stencils for distance computations. The task differs from selecting a two-leg decomposition with disk exclusions. |
| [LIAN](https://arxiv.org/abs/1506.01864) and [eLIAN](https://arxiv.org/abs/1811.00797) | Explicit angle constraints and adaptive segment lengths on grids. Their goal permits sequences of links. |
| [Anya](https://harabor.net/data/papers/hgoa-oaapip-16.pdf) | Interval representation in optimal any-angle grid search. V6 uses a forward layer with integer offset and a two-endpoint obstruction bound. |
| [Kostitsyna et al., minimum-link paths](https://arxiv.org/abs/1603.06972) | Minimizes the number of links under geometric constraints. Here there are exactly two, with the angle or length optimized. |

**Candidate contribution for independent review.** We did not find an exact match for the following combination in the sources examined: propagate unavoidable disk constraints from both endpoints to obtain the least continuous two-leg graph on each side, translate it into a sheared lattice ceiling, then stop two outward layer sweeps using a verified objective bound. The conditional refinement argument is a second candidate for review. These are derivations and implementations prepared for this project. Priority remains unresolved. A search may miss equivalent results under terms such as constrained visibility, digital geometry, arithmetic geometry of lines or convex corridor optimization. We did not benchmark third-party binaries or exhaust all journals, theses or patents. No claim of a world first or state-of-the-art general path planning follows.

### What to test next

A successful one-bend check can supply a route candidate or an upper bound inside a longer planner. A failure must leave longer routes available. The disk on a chord applies to its one intermediate point. For example, (1,2), (1,0), (1,−2) have positive consecutive dot products, but the first waypoint lies outside the disk for the total displacement (3,0). Additional work should test a direction-state fallback, arbitrary headings, realistic shapes and externally supplied maps. V6 tested neither an onboard controller nor physical safety.

**Attribution.** Ziming Tang supplied the mathematical foundation as author of the manuscript. The user suggested circle and maximum-angle pruning. Codex developed the new derivations, code, comparisons, error diagnosis, visualizations and text using the Gate2D project and literature above. The new work should undergo human mathematical review before any scholarly or application claim. No robot connection, SDK or new physics simulation was involved.
