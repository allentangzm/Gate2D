# D1 straight-line calibration

These are exploratory hardware observations from one robot in one setting. The operator ran five blocks with one trial per distance in each block (schedule seed 20261228). The video estimate measures straight-line displacement of the top marker between two standing windows. Tape readings were taken after lowering. Their start reference was unconfirmed. Keep the two measurements separate.

| Command (cm) | Video n | Video mean (cm) | Sample SD (cm) | Tape n | Tape mean (cm) |
|---:|---:|---:|---:|---:|---:|
| 40 | 5 | 50.33 | 2.60 | 5 | 44.80 |
| 120 | 5 | 133.95 | 1.41 | 4 | 129.00 |
| 200 | 5 | 220.53 | 4.17 | 5 | 220.40 |

Mean video displacement exceeded the command at all three distances. The 40 cm group had the largest relative difference. P14 failed the initial image alignment and used floor markers instead. Removing P14 lowers the short-distance video mean to 49.25 cm. P08 also had weak alignment. Camera registration, an assumed 40 cm marker plane and marker tilt can bias the estimates. Variation across runs does not capture these shared errors.

P03 has no resting tape reading. Its supplemental repeat is excluded. These observations cannot establish endpoint RMSE, obstacle avoidance performance or a correction factor for other settings.

Run `python3 summarize.py` to reproduce the table from [rounded measurements](measurements.csv) with the Python standard library. The private recordings are excluded, so the image analysis cannot be independently reproduced from this package. Codex assisted with trial execution, video analysis, calculations and documentation.
