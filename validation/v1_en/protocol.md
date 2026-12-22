# Validation protocol

This English translation was prepared after scoring. The [original frozen protocol](../v1/protocol.md) and [manifest](../v1/manifest.csv) remain unchanged.

1. Follow the order of scenarios.GOALS and combinations of CENTRES. Require each box center to lie at least 2.75 coordinate units from both endpoints. Require the largest absolute coordinate difference between box centers to be at least 1.5 units. Exclude every unordered pair already used for the same goal in the baseline. Use Python Random(20270103) to sample 100 pairs per goal without replacement.
2. For zero-based row i, use motion seed 9100000 + i and 256 matched trials under the default reference model. Run C, D+, E+, G, Pick, H and H0 on every layout. Verify geometry with audit and feasibility and C lengths with optimal.
3. On all direct-blocked layouts, including unsolved cases, calculate 100 × (1 − total G checks / total E+ checks). Repeat against D+ and Pick.
4. On blocked layouts solved by all methods, compare H minus G and Pick minus G for pooled RMSE, pooled linear-interpolation P95, mean route length, intermediate stops, contact rate and the proportion of changed routes.
5. Within each analysis set, resample paired layouts with replacement within goal, preserving stratum sizes. Use one continuous NumPy default_rng(20270104) stream for 2,000 replicates per set. Report 95% percentile intervals. Do not tune parameters.
