import random,csv
from pathlib import Path
seed=20270202
rng=random.Random(seed)
order=['AB','BA']*5;rng.shuffle(order)
ids=list(range(101,121));rng.shuffle(ids)
with open('schedule.csv','x') as f,open('measurements.csv','x') as mf:
 log=csv.writer(f, lineterminator="\n");obs=csv.writer(mf, lineterminator="\n")
 log.writerow('pair order blind_id arm status stop_reason planner_ms first_motion_s final_stable_s intermediate_pause_s tracking actual_contact video_id telemetry_id notes'.split())
 obs.writerow('blind_id start_x_cm start_y_cm end_x_cm end_y_cm start_heading_deg nearest_virtual_center_cm observer2_start_x_cm observer2_start_y_cm observer2_end_x_cm observer2_end_y_cm observer2_nearest_cm'.split())
 for i,seq in enumerate(order):
  for j,arm in enumerate(seq):
   log.writerow([i+1,j+1,f'M{ids[2*i+j]}',arm]+['']*11)
 for num in sorted(ids):obs.writerow([f'M{num}']+['']*11)
with open('schedule.csv') as f,open('allocation.csv','x') as out:
 csv.writer(out, lineterminator="\n").writerows(row[:4] for row in csv.reader(f))
