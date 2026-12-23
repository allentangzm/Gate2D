# Day 5 | Where did the D1 stop?

Does the location of a bend affect endpoint error? Early and Late use the same nominal segment lengths in reverse order. Early takes the diagonal first. Late takes it last. Direct uses two collinear segments. All three aim at the same point in an empty field.

**All 15 video estimates fell left of the target.** Early had the widest spread. Two recordings, P46 and P60, contributed particularly large errors of 62.66 and 46.74 cm. The 0.95 cm difference between Late and Direct is too small to rank those routes from this evidence.

![Endpoint error by route, with the P46 repeat shown as an open circle](errors.png)

| Route | Clips | RMSE (cm) | Later frame RMSE (cm) | Blocks 2–5 RMSE (cm) | Mean left offset (cm) |
|---|---:|---:|---:|---:|---:|
| Early | 5 | 38.12 | 38.86 | 28.89 | 31.17 |
| Late | 5 | 15.88 | 16.14 | 16.59 | 15.71 |
| Direct | 5 | 16.83 | 17.48 | 17.26 | 15.48 |

## Which recordings count?

These are exploratory estimates from selected physical recordings. **Zero of 15 endpoints have passed formal evidence review.** The five scheduled blocks each cover all three routes (schedule seed 20261228). The original P46 attempt ended in a protective stop. The P46 row represents a subsequent completion with forward camera protection disabled. Six protected attempts stopped, one additional run was manually stopped and another completion lacked video. These attempts remain in the research record. The selected clips cannot establish completion rates or safety. The local P47–P60 run records match the planned route labels. All 14 report completion with the same controller hash and front avoidance off. Twelve originally listed no contact. The operator later confirmed no contact for P59 and P60. The [paired ledger](paired.csv) preserves the two original blanks. Their video fields are blank, so the correspondence to these clips relies on sequence and visual review. Independent standing endpoint fields remain blank.

The later frame samples the same standing hold. It adds no independent trials. The blocks 2–5 comparison drops the entire first block, including the P46 repeat, leaving four observations per route. Early still has the highest descriptive RMSE. These measurements alone cannot identify the cause.

## Recovered records

The [P46 ledger](p46.csv) covers nine attempts, with eight telemetry traces. The manual stop has no linked trace. Four aborted traces contain non-increasing timestamps. Both completed traces have increasing timestamps. The selected 17:54 clip is provisionally paired to the second completion. Its video forward displacement was 260.02 cm versus 246.48 cm onboard. The earlier completion stays separate.

For P47–P60 the 14 traces contained 44,387 samples. In all 14 pairs the video forward displacement exceeded the standing onboard estimate by 13.49 to 22.68 cm. The onboard displacement uses median positions from 0.4 s before heading reference to reference and 2–3 s after the final logged stop, projected onto the initial heading. Video uses the field axis. Position reference, calibration and timing differ. No correction was applied. Codex assisted reconciliation.

## Measurement and limitations

The operator used the nose at the lower edge of E as a placement cue. The tracked point was the back marker. No constant correction was added. Starting marker positions required extrapolation outside the calibration quadrilateral. Manually selected marker centers were mapped to the [Day 4](../static/) reference using SIFT background features and robust projective registration (OpenCV seed 47). The static extension check missed its threshold. Marker height, lens geometry, starting heading and clock alignment require independent checks. A shared camera or placement bias could explain part of the left offset.

## Reproduce the table and figure

From the repository root with Matplotlib installed, run:

```sh
python3 -B hardware/empty/analyze.py
```

The script checks the [15 endpoint rows](endpoints.csv), prints the summary and regenerates the figure. Each row uses one early standing frame at time_s seconds. Coordinates are forward x and left y in cm. Error is Euclidean distance to (240, 40) cm. RMSE is the square root of the mean squared distances using the rounded error column. The script repeats the calculation using later_error_cm. It uses no random draws. The public replay begins with the derived table. Private footage and device records are excluded, so frame extraction cannot be independently repeated from this package.

Codex assisted frame review, computation, visualization and documentation.
