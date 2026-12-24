import csv,statistics,sys
with open(sys.argv[1] if len(sys.argv)>1 else 'results/timing.csv') as f:
 rows=list(csv.DictReader(f))
assert len(rows)==40
medians=[]
for k in ['TreeAngle','LayerAngle']:
 group=[r for r in rows if r['method']==k]
 assert len(group)==20 and sum(r['order']=='1' for r in group)==10
 assert {int(r['block']) for r in group}==set(range(1,21))
 times=[float(r['us_per_solve']) for r in group]
 median=statistics.median(times);medians.append(median)
 print(k, 'solves',sum(int(r['solves']) for r in group),'median us/solve',round(median,4),'block range',round(min(times),4),round(max(times),4),'bends',sorted({(r['bend_x_cm'],r['bend_y_cm']) for r in group}))
print('Ratio of block medians, TreeAngle / LayerAngle',round(medians[0]/medians[1],2))
