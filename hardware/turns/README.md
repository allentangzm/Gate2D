# D1 turn calibration

How closely do the onboard heading and a camera tracking a marker on the robot agree? Across all ten 90° turns, the late video estimate exceeded the onboard reading in magnitude. The mean gap was 5.0° for left turns and 5.65° for right turns. The two measurements used different time windows, so the gap alone cannot identify which reading was closer to the true heading.

![Onboard and video deviations for six turn commands](figures/comparison.png)

## Trial design

One D1 performed five blocks of six in-place turns (schedule seed 20261228). Each block included left and right turns of 10°, 45° and 90°. The operator stopped P30 during the hold after missing the recording. P30_R1 filled that slot. The [data](measurements.csv) cover all 30 recorded trials from 31 attempts. These observations do not test route completion or obstacle avoidance.

The onboard reading comes from the controller's hold message. Early and late estimates measure changes in marker orientation relative to a standing reference before the turn. Tracking used rectified video, a 0.5° refinement grid and differences between window medians. The analysis excludes lowering. Window timing varies by clip. Marker shift in centimeters includes rotation around an offset pivot and cannot directly measure body-center displacement.

## Results

Angles are in degrees, positive for left and negative for right. Each row gives means for five trials and the square root of the mean squared difference between late marker yaw and command. The plots reverse the sign for right turns so that positive deviations always indicate more rotation in the commanded direction.

| Command | Hold | Early | Late | Late RMSE |
|---:|---:|---:|---:|---:|
| +10 | 8.20 | 9.60 | 6.25 | 3.78 |
| -10 | -9.20 | -9.80 | -9.00 | 4.29 |
| +45 | 43.60 | 47.50 | 46.70 | 2.27 |
| -45 | -43.40 | -46.30 | -46.10 | 2.14 |
| +90 | 88.60 | 93.50 | 93.60 | 3.95 |
| -90 | -88.60 | -94.30 | -94.25 | 4.42 |

![Deviation of each late marker angle from its command](figures/error.png)

P23 reached a late estimate of only 0.75° to the right after an early estimate of 6.25°. Keeping this observation makes the 10° right group's variability visible even though its mean is close to target.

![Change in marker angle during standing](figures/hold.png)

All five 10° left turns showed less marker rotation late in the hold. The mean fell from 9.60° to 6.25°. Marker curvature, an assumed 40 cm marker plane, registration error and changes in posture limit interpretation. A repeat with a rigid marker and synchronized windows could help distinguish measurement effects from physical motion.

## Reproduce the summary

Run these commands from this directory with Python 3.11. The first uses only the standard library. The second regenerates the plots with Matplotlib 3.6 or later.

```sh
python3 summarize.py
python3 summarize.py --figures
```

The public data support recomputing statistics from rounded trial estimates. Raw recordings remain private, so pixel tracking cannot be independently repeated from this package. Codex assisted with trial execution, tracking, analysis, figures and documentation.
