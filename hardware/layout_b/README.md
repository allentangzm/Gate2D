# Day 6 | One box, three physical D1 runs

All three runs finished beyond and left of the target. **Leftward error varied by 30.62 cm across runs, compared with 6.39 cm forward.** The same commands produced different endpoints. Three observations cannot isolate the cause.

| Trial | Forward error (cm) | Left error (cm) | Radial error (cm) | Contact evidence |
|---|---:|---:|---:|---|
| P61 | +16.82 | +34.31 | 38.21 | No, run record |
| P63 | +10.43 | +3.69 | 11.06 | No, run record |
| P65 | +13.73 | +13.49 | 19.25 | No, operator follow-up |

Mean radial error was 22.84 cm. RMSE was 25.51 cm across three endpoints. Sampling the same holds later gave 25.50 cm. The [data](trials.csv) preserve the original blank contact field for P65. Zero reported contacts in three runs cannot establish safety. Forward camera protection was disabled on all three. These observations concern a preset detour, not autonomous obstacle detection.

## What changed in the field

The original schedule alternated layouts. The field runner grouped the three single-box trials together, so any future comparison across layouts may also reflect order effects. No two-box results are included. A stationary control check and a separate shifted-box attempt are excluded. The latter aborted during floor recognition before any route motion. Neither replaced a scheduled observation.

The recorded setup specified one 35 × 23 × 12.5 cm box centered at (120, 20) cm with the long axis forward. Placement was reported restored after the shifted test. No fresh independent survey established the exact center. All runs shared a controller digest, command sequence and starting cue. The operator aligned the nose to the lower edge of E while prone. The standing back marker began behind E, so net displacement differs from the endpoint coordinate.

## How to read the data

Coordinates use E as origin, positive x forward and positive y left. Each error is the distance from the video marker to (240, 40) cm. The first sample is at 43 s and the sensitivity sample at 67 s. Manual center selection and SIFT projective registration used the [static calibration](../static/) and OpenCV seed 47. Starting positions required extrapolation. The standing video and onboard estimates lack shared timecode and use different axes. Sampled footage cannot measure continuous clearance. These are exploratory measurements with no formal endpoint adjudication.

Run `python3 -B hardware/layout_b/analyze.py` from the repository root. It recomputes errors from the published coordinates before rounding, and uses rounded distances for the later hold. Video, robot logs and control software are excluded from this public dataset. Codex assisted measurement, analysis and documentation.
