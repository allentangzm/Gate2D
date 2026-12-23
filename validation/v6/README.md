# Gate2D V6 | Reproduction notes

Open REPORT.html for the English research note and embedded interactive viewer. Explorer.html also runs independently. The interactive plots are stored route results at 1,280 forward intervals. The slider filters stored answers, it does not command any robot. The companion PROVENANCE information appears in the final section of the paper and in correction.md.

Work in a disposable copy. Run the following with Python 3.11, NumPy 2.4.6, Matplotlib 3.11.2, clang++ with C++17, Pandoc and a shell. Only the compile and optional regenerate steps need the corresponding tools. No network or hardware required. Old timing numbers will vary on a new run. Outputs with sub-microsecond timing reflect the particular batch design.

    shasum -a 256 -c frozen.sha
    shasum -a 256 -c implementation.sha
    python3 check.py
    python3 stats.py
    python3 details.py
    python3 free.py
    python3 plots.py
    python3 assemble.py

The first checker reads both the supplied oracle minima and the candidate paths. To regenerate all numerical data from the original frozen inputs before running the analysis above:

    python3 adapter.py
    for p in runner oracle stress independent batch; do clang++ -O3 -std=c++17 "$p.cpp" -o "$p" || exit 1; done
    ./runner > fresh.csv
    ./runner historical > replay.csv
    ./oracle < scenes.txt > oracle.csv
    ./oracle historical < historical.txt > oldoracle.csv
    ./stress
    ./independent
    ./batch > batch_idle.csv
    (cd archivecheck && clang++ -std=c++17 -O3 extra.cpp -o old && ./old > original.csv)
    python3 compare_old.py

scenes.py uses exclusive file creation. Run it in an empty directory and compare its scenes.txt hash to frozen.sha. Source inputs for the historical set were V5 holdout.txt and extra.csv. The optional Apple JavaScriptCore UI logic check is 'swift viewtest.swift' in this folder, using a mock canvas. The rendering code for the viewer is viewer.in. The paper retains the recorded timing summaries rather than overwriting them with numbers from other computers.

## Data dictionary

* Each line of scenes.txt or historical.txt is field width in meters, goal slope, disk count and pairs of normalized centers. IDs are zero-based file order. fresh.csv and replay.csv store method rows, one per (id, grid, n, method). x and y are in forward-pitch units after shear. Negative x means failure. length is in meters, turn in degrees, and tests count disk predicates. Times are microseconds per solve (t0 through t4 and median us). forced counts bound updates including both sides, and restart indicates a second pass with the universal cap lifted.
* TreeAngle and TreeLength are spatial branch-and-bound controls. RowAngle uses local layer jumps. ClosureAngle adds mandatory-disk propagation. LayerAngle also stops outward sweeps. PaperAngle tries the critical cap before widening. LayerFirst stops upon any success. LayerLength optimizes the sum of lengths. Numerical ties may select different equivalent bends.
* summary.csv is grouped by method, resolution, basis and field width. paired.csv records relative changes in percent (method divided by ref minus one, times 100). The oracle files count all clear acute candidates and store the two separate optima. Each checksum in the batch experiment is the sum of lengths in pitch units. batch.csv is the initial successful shuffled run. The separately repeated batch_idle.csv is used for the reported follow-up. first_pass preserves the superseded continuous-tangency handling and old main timing rows. The raw manuscript and any private identifying details are excluded.
