# The 90° Gate

[Read the ten-page report](Gate2D_Research.pdf). It combines the original one-bend study, a second experiment on new fields, a clearance sensitivity analysis and a proposed D1 pilot. The two included briefs retain their own page numbers. Use the PDF bookmarks to move between studies.

**Field update.** The report predates the [six-run Layout B comparison](../../hardware/layout_b_v6/). The D1 later followed a fixed V6 route in a separate unpaired pilot. The proposed randomized study remains open.

## Try one field

After downloading the repository, open [demo/Explorer.html](demo/Explorer.html) in a local browser. Choose field 25 and lower the maximum turn from 45° to 40°. The reported minimum is 41.59°. The viewer filters stored answers.

## Run the search

From this directory, with a C++17 compiler, run the following.

```sh
cd demo
clang++ -O3 -std=c++17 review.cpp -o review
./review
```

The program checks the nominal one-box and two-box layouts, then solves 360 fields and checks the answers against the exhaustive reference. Expect 274 feasible fields. The timing loop runs 1,008,000 queries per method per round by repeating each field 2,800 times. Reported medians use seven shuffled rounds after a warm-up. Scene seed 20270121 and shuffle seed 20270126 identify the data and schedule. [An example run](demo/example.txt) shows the output format. Keep assertions enabled.

To regenerate the subset of reference answers from scratch, use the following from the demo directory. This takes considerably longer than running the check.

```sh
clang++ -O3 -std=c++17 oracle.cpp -o oracle
./oracle < scenes.txt > enumerated.csv
awk -F, '$2=="square" && $3==1280 {print $1,$4,$5,$6}' enumerated.csv > rebuilt.txt
diff reference.txt rebuilt.txt
```

Each row gives a field ID, count, minimum turn in degrees and shortest length in meters. The two optima may occur at different bends. Floating-point rounding can change the last digits.

## Recheck the nominal field

From the directory containing this README, run `python3 field_check.py`. Compare [recorded calculations](calculations.txt). The deterministic check evaluates 57,599 positions per nominal layout and varies the exclusion radius on B. It reads the V4 video endpoint table and the new speed study. The observed 20.52 cm endpoint RMSE covers the 20 completed original routes with video estimates. The proposed paired experiment has no physical V6 outcomes.

## Further checks

- [V4](../v4/) includes field records, simulation summaries and a verifier. [P66](../../hardware/layout_c/P66.mp4) shows fixed two-turn playback with front avoidance off. The marker's final position does not establish body clearance. The clip is historical documentation.
- [V5](../v5/) provides the earlier shortcut and graph comparisons. [V6](../v6/) contains the geometric derivation, comparison methods, test cases and numerical correction history.
- [The follow-up benchmark](../v6_speed/) includes the 720 new scenes, a second timing design, graph comparisons and paired confidence intervals. From that directory run `sh reproduce.sh check` with Python 3.11, NumPy and shasum. Use `sh reproduce.sh run` to repeat the timed experiment with clang++.

## Report assembly

To rebuild the report in a disposable checkout, run `python3 build.py` in this directory and print `tmp/pdfs/additions.html` to `tmp/pdfs/additions.pdf` using Chrome in A4 format at 100% with no margins or browser headers. Use `python3 merge.py` with PyMuPDF and pypdf to add the two original reports, build navigation links and check the page contents. It writes Gate2D_Research.pdf. Inspect the pages after rendering because fonts and printers vary.

Ziming Tang authored the mathematical manuscript. The project team supplied field observations and project direction. Codex assisted with the extensions, software, comparisons, checks, figures and writing. The reports discuss earlier work and limits on the claims.
