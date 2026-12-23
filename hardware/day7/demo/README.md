# Gate2D reviewer demo

With Python 3.11 and NumPy installed, open this directory and run `python3 -B demo.py`. No device, credentials, internet, graphics or SDK required. See expected.txt for the tested output. Keep assertions enabled.

The first section runs the actual V3 square-grid planner and verifies reachability and legality on 1,200 fixed off-axis scenes. Immediate counts shortcuts at the starting node. Checks count unique directed segments tested per layout. A larger initial count need not mean less search. Coordinates use units of 20 cm. The model checks segment distance to inflated disks. It cannot model moving legs. The manifest also contains unused scenes. The archived motion module imports Go1 calibration, but this demo performs no motion draws.

The second section recomputes physical summaries from selected D1 standing video estimates in cm. The field goal is (240,40). P46 in the CSV is a repeat excluded from these calculations. No independent field score is claimed. The D1 played fixed commands. It did not run this planner live. This extract omits private recordings, device code and raw logs.

Ziming Tang wrote the mathematical manuscript. The project team supplied prior designs and measurements. Earlier prototypes used AI. Codex implemented the V3 study and this reviewer script and assisted analysis and presentation. The project uses a commercial D1. See https://github.com/allentangzm/Gate2D/tree/a43feebfa8362862410cafa73863a584cba27644/validation/v3/study for the related offline repository snapshot.

Use Python 3.11 for the reference output. With Python 3.9 the immediate and solved counts matched, but mean checks for Random, Midpoint and ADP were each 0.01 lower at two displayed decimal places.
