# Day 6 | Two boxes

[Watch P66](P66.mp4) · [Individual measurements](../day7/endpoints.csv) · [Field review](../day7/) · [Go1 simulation records](simulation.csv)

The D1 played fixed commands with front avoidance off. All three logs show a 112 cm first leg despite the 120 cm worksheet. No online replanning occurred. All three finished with zero reported contacts. Occlusion limits visual verification. The three trials followed the B group, so comparisons are exploratory.

| Trial | Standing marker (forward, left) cm | Distance to (240,40) cm |
|---|---|---:|
| P62 | 238.86, 54.44 | 14.48 |
| P64 | 245.81, 38.90 | 5.91 |
| P66 | 239.16, 54.28 | 14.30 |

Distances recomputed from displayed coordinates may differ by 0.01 cm from source estimates. RMSE was 12.24 cm. The silent video shows source seconds 5–37 at real speed with captions and a field crop. P66 is the median miss. The project team provided recordings. Codex assisted with analysis, editing and documentation.

The separate MuJoCo replay used a Go1 model and 20 paired seeds per configuration. Run `python3 summary.py` in this directory. The measured-size and cube scenes use different obstacles. Shift uses the measured-size boxes and a changed starting offset. Simulation cannot certify physical clearance.
