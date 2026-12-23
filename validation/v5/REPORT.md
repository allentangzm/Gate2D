# The 90° Gate | Does ADP accelerate large lattice searches?

**Gate2D V5 · Offline geometry experiments · 720 new scenes · No robot or SDK**

The original two candidates almost disappeared as useful shortcuts at fine resolution. Trying the same direction at multiple physical scales recovered a large speed advantage over an unseeded search. A simple low-discrepancy sequence was faster on average on fresh data and returned shorter routes. The most useful contribution of the paper here is a geometric way to propose and analyze bends. It does not establish the fastest planner.

![Fixed physical scenes across resolutions, then fresh scenes with an optimized fallback. Ring enumerates from the midpoint. Tree subdivides the field. DyTree tries multiscale bends before Tree.](search.png)

## 1. What the angle bound actually guarantees

Let α = (0,h) and β = (s,q) with s,h positive and −h/2 ≤ q ≤ 0 in the boundary-adapted reduced basis. Let θ be the angle between β and β+α. Assume their dot product is positive, as in Theorem 10 of Ziming Tang's *Classification of acute decomposition in rank-two lattices* (supplied manuscript, pp. 10–11). The following minimax argument is a derivation for this study.

**In the infinite obstacle-free half-plane, the largest minimum attainable split angle is exactly θ.** For a target Aα+Bβ with B ≥ 2, write A = kB+r with integer k and 0 ≤ r < B. When r > 0, take

    u = (B−r)(β+kα)
    v = r(β+(k+1)α).

Both advance and their sum is the target. For r = 0, split B parallel copies into two nonempty groups. In the first case the angle is the integral of s/(s²+t²) from q+kh to q+(k+1)h. The integrand is even and decreases with distance from zero. The length-h interval with center closest to zero maximizes the integral. Reduction ensures k = 0 attains that maximum. For the witness α+2β, each forward summand must advance exactly one layer. Its two transverse indices are a and 1−a. Their direction interval contains the interval from β to β+α, so the best possible angle equals θ.

This statement bounds the **best available split for each displacement**. On the square grid θ = 45°. Even in free space (2,1)+(2,−1) gives an acute 53.13° turn. Also, the particular Corollary 12 construction need not realize the minimax bound for a general basis. For α=(0,1), β=(2,0), A=5, B=2, its split (2,1)+(2,4) turns 36.87° while θ is 26.57°. The balanced construction above fixes that issue. An obstacle can block both balanced orders. Divisible coordinates may give a collinear split directly through the obstacle.

### A searchable region

For target D and intermediate point p measured from the start, let d=p·(D−p), c=det(p,D). Acuteness requires d>0. The angle cap additionally requires |c| ≤ d tan θ. At 45° the allowed region is the intersection of two disks defined by d+c ≥ 0 and d−c ≥ 0. For general θ use d ± c cot θ ≥ 0. Each quadratic has a separable maximum over an axis-aligned tile. If either maximum is negative, every candidate in that tile violates the cap. This gives a cheap bound when a cap really is required.

At N=1024 the admissible intermediate columns contain 1,048,575 lattice points. Before obstacle tests the three absolute goal slopes retain 812,296 / 798,188 / 780,613 acute candidates and 303,911 / 317,981 / 341,405 capped ones. The cap removes about 60% of acute candidates. A smaller region does not guarantee earlier success.

![Fresh scene 0. Green is the 45° region inside the larger acute disk. Orange disks are excluded. The dark route minimizes the corner angle among all clear acute bends.](angle.png)

The 2.4 m field has target (1024,−384) in grid units. Exhaustive enumeration found 42,819 clear acute bends. The minimum angle is 64.3701° at (291,155). A fixed cap discards all solutions to this one-bend query. A route with additional bends might still exist. When minimizing maximum angle, use θ as an initial probe, then widen if necessary. A known feasible incumbent angle permits safe pruning for that objective. For shortest path or first feasible path, retain unrestricted fallback.

## 2. Large-scale experiment

The primary set used 240 direct-blocked fields with two regimes. The tight field was 2.4 m square with two boxes. The open field was 12 m square with eight. Each used 20 scenes per goal for six signed goal slopes ±1/8, ±1/4 and ±3/8. Coordinates are fractions of field width with the start at (0,0) and the goal at (1,g). Nonoverlapping 30 cm boxes have uniform center proposals and 55 cm center clearance at both endpoints. Segments must stay at least 55 cm from each center. Field boundaries constrain the center. This is a disk proxy with no leg motion, turning footprint or measurement noise.

The planner receives the already blocked direct query. Every intermediate point must advance strictly and the corner must be acute. Ring scans outward in square rings from the midpoint. Tree recursively splits the longer axis, rejecting a tile if all four corners are in the shadow of the same obstacle from the same endpoint. That shadow is convex because it consists of dilations of a convex disk by factors at least one. The first feasible answer need not be shortest.

| Cells across | Literal ADP | Two random | Multiscale | Any acute | ≤45° |
|---:|---:|---:|---:|---:|---:|
| 16 | 60 | 82 | 180 | 227 | 166 |
| 32 | 31 | 55 | 180 | 227 | 173 |
| 64 | 15 | 85 | 180 | 228 | 177 |
| 128 | 6 | 86 | 180 | 229 | 180 |
| 256 | 2 | 91 | 180 | 229 | 181 |
| 512 | 1 | 83 | 180 | 229 | 181 |
| 1024 | 1 | 93 | 180 | 229 | 181 |

Each count is out of 240. These are repeated resolutions of the same scenes. Literal ADP tries (1, sign g) as the first or last step in grid units. At high resolution that step has negligible physical reach. The maximum distance between the proposed bend and the direct segment is at most √2 times cell pitch. For a fixed direct line penetrating a disk by a positive margin, both orders eventually fail as the grid is refined. This is the mechanism behind the loss of useful shortcuts.

Multiscale tries k(1, sign g) at both ends, k=N/2,N/4,…,1. Each bend still has to pass both geometric checks. This is an engineering extension, not a guarantee of Corollary 12. In particular a scaled proposal may turn more than 45°. The same coarse bends remain available at every resolution. It spends up to 20 probes at 1024 rather than two.

Ring took 552.77 µs on average at 1024. Tree took 1.55 µs and multiscale plus Tree 0.836 µs. Comparing only to Ring would give the mathematical construction credit for a large speedup due to spatial indexing.

## 3. New holdout against stronger alternatives

After inspecting the primary results we specified a second test with 480 fresh fields, 40 per goal and regime. All methods here share a stronger Tree that also bounds the angle quadratics over each tile. Except for the restrictive cap, each found all 462 one-bend solutions. Eighteen had none. Probe hits exclude the fallback. Stretch averages the ratio of route length to direct distance over solved queries. Time includes failures.

| N=1024 | Probe hits | Mean µs | Median µs | p95 µs | Disk tests | Stretch |
|---|---:|---:|---:|---:|---:|---:|
| Tree only | — | 0.588 | 0.350 | 1.241 | 488 | 1.144 |
| Literal + Tree | 4 | 0.597 | 0.363 | 1.179 | 497 | 1.143 |
| Multiscale + Tree | 366 | 0.211 | 0.021 | 0.701 | 158 | 1.202 |
| Random + Tree | 399 | 0.200 | 0.046 | 0.680 | 118 | 1.163 |
| Halton + Tree | 406 | 0.181 | 0.033 | 0.667 | 117 | 1.137 |
| Center column + Tree | 386 | 0.189 | 0.029 | 0.644 | 130 | 1.122 |
| Cap then widen | — | 0.979 | 0.635 | 2.045 | 728 | 1.077 |

The equal-budget alternatives use up to 20 independent uniform draws with replacement, rounded Halton points in bases 2 and 3, or base-2 van der Corput heights on the middle column. All stop on the first valid bend. Multiscale had the lowest median latency here, but very short timings are sensitive to batching. Relative to Tree alone its mean time fell **64.1%** (paired 95% interval 54.1–73.7%) while stretch rose 5.1%. Relative to Halton it took **16.9% longer** (3.7–37.8%) and stretch rose 5.7% (4.9–6.7%). Halton had more early hits in both regimes, 175 vs 153 on tight fields and 231 vs 213 on open fields.

Hard 45° pruning solved 382 of 480, losing 80 of 462 feasible cases (17.3%). Widening restored coverage and reduced mean stretch by 5.8% relative to Tree. It cost 66.4% more time. The implementation restarts the search on a miss. Reusing rejected tiles is a future optimization.

## 4. Multibend planners

Exploratory follow-up on the original 240 fields at N=512. All have the same 8-neighbor fallback domain and continuous disk tests. The A* baseline uses octile distance and is shortest on its 8-neighbor graph. Weighted A* uses weight 1.5. Basic Theta* tries a visible parent while relaxing edges. Lazy Theta* defers parent visibility until expansion, repairing from closed neighbors. Both use Euclidean distance. These are local C++ implementations adapted to analytic obstacle geometry. The grid methods allow lateral or backward travel. Legal counts require strict forward progress and positive successive dot products on the returned path. These algorithms do not guarantee that constraint.

| Planner | Solved | Legal | Mean µs | p95 µs | Stretch |
|---|---:|---:|---:|---:|---:|
| A* | 239 | 207 | 4056.0 | 8380.5 | 1.101 |
| Weighted A* | 239 | 201 | 582.2 | 2777.8 | 1.123 |
| Basic Theta* | 239 | 239 | 1022.5 | 3342.9 | 1.040 |
| Lazy Theta* | 239 | 239 | 1002.9 | 3246.6 | 1.040 |
| Literal → Lazy | 239 | 239 | 975.9 | 3209.6 | 1.040 |
| Multiscale → Lazy | 239 | 239 | 474.6 | 3158.6 | 1.177 |
| Halton → Lazy | 239 | 239 | 434.7 | 2952.0 | 1.126 |
| Tree → Lazy | 239 | 239 | 139.4 | 2.43 | 1.146 |
| Multiscale → Tree → Lazy | 239 | 239 | 139.5 | 1.68 | 1.202 |
| Halton → Tree → Lazy | 239 | 239 | 139.0 | 1.10 | 1.146 |

All methods missed one grid query. Only 11/240 required fallback after Tree. Those expensive cases explain why the mean exceeds p95. Multiscale before Lazy saved 52.7% mean time (43.6–63.5%) with 13.1% more stretch. Adding it before Tree and Lazy changed mean time by +0.12% (−0.49 to +0.70%) and increased stretch by 4.84%. The literal shortcut worked once. Small wall-clock differences should not be attributed to that one success.

**Choice for this workload.** For low average query time use a small distributed probe set with spatial search and an unrestricted fallback. For shorter paths the two Theta* variants were preferable. If strict forward and acute turns are compulsory, validate the fallback path and use a direction-state search when it fails. This benchmark does not prove fastest performance on other map families or shortest continuous paths.

### Comparison limits and references

[Theta*](https://s.aaai.org/Papers/JAIR/Vol39/JAIR-3912.pdf) and [Lazy Theta*](https://aaai.org/papers/00153-18152-lazy-theta-any-angle-path-planning-and-path-length-analysis-in-3d/) motivated the graph baselines. Strong exact alternatives include [Anya](https://harabor.net/data/papers/hgoa-oaapip-16.pdf) on blocked-cell grids and [Polyanya](https://www.ijcai.org/proceedings/2017/70) on navigation meshes. We did not time them. Rasterization or polygonization changes this continuous disk problem, and their shortest-path objective differs from first feasible acute bend. No state-of-the-art claim is warranted. Future benchmarks should include a shared polygonal map, matched path-quality targets, rotated grids, narrow corridors and an external suite.

## 5. Audit and reproducibility

The primary protocol and scene hashes precede scoring. Scene seeds were 20270117 and 20270119. One scene is the sampling unit. Percentile intervals use 2,000 paired resamples within each goal and regime (20270118 primary and graph, 20270120 holdout). Timings use arithmetic means of per-scene medians. Intervals describe scene uncertainty conditional on one machine and fixed random choices. They do not cover machine variability, multiple comparisons or broader map families.

Apple clang 21.0.0, arm64, C++17 -O3. File I/O, generation and obstacle scaling excluded. Primary run used three rotated rounds, batches of 200 for short probes, five for spatial search and one for Ring and graph methods. Holdout used three rounds of ten. Separate graph run used five rotated rounds of ten with reusable node storage, 18 probes at 512, and fresh priority queues. Timing includes returned route inspection. The primary tests column mixes segment calls with single-disk shadow checks. The follow-ups count individual disk predicates separately. Avoid comparing raw counts across these definitions.

An independent row scan using projected distance and atan2 confirmed acute and capped feasibility on 1,680 primary and 480 holdout cases. The path audit checked 21,218 primary, 3,616 holdout and 2,390 graph successes, including repeats across methods. Graph replay matched apart from timing. These are 31,440 method rows, not independent trials. No outcomes were removed. See summary.csv, paired.csv and README.md. Codex designed and implemented the extensions, executed tests and prepared this analysis using the project records and Ziming Tang's manuscript. No new robot, SDK or MuJoCo trials were performed.
