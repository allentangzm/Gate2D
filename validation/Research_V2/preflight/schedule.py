import csv,random
rng=random.Random(20261228)
rows=[]
for stage,n,items in [('straight',5,['0.4 m','1.2 m','2.0 m']),('turn',5,[f'{s*i:+d} deg' for i in [10,45,90] for s in [1,-1]]),('empty',5,['direct','early','late']),('boxes',3,['B','C'])]:
 for block in range(1,n+1):
  order=items.copy()
  rng.shuffle(order)
  for item in order:rows.append([f'P{len(rows)+1:02}',stage,block,item,'PLANNED'])
assert len(rows)==66
with open('planned_66.csv','x',newline='') as f:
 w=csv.writer(f)
 fields='id stage block condition status timestamp operator observer control_version calibration_id start_x_cm start_y_cm start_yaw_deg onboard_x_cm onboard_y_cm onboard_yaw_deg independent_x_cm independent_y_cm independent_yaw_deg contact abort_reason video_id notes'.split()
 w.writerow(fields)
 for row in rows:w.writerow(row+['']*(len(fields)-len(row)))
