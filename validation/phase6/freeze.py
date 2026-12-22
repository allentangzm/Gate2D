import csv,json,random,math
rng=random.Random(20270105)
seen=set()
for file in ['../../baseline/main/scenes.csv','../v1/manifest.csv','../../baseline/scaling/scaling_routes.csv']:
 for r in csv.DictReader(open(file)):
  seen.add((int(r.get('n',7)),tuple(json.loads(r['goal'])),tuple(sorted(map(tuple,json.loads(r.get('centres',r['boxes'])))))))
with open('manifest.csv','x') as f:
 w=csv.writer(f);w.writerow('id n count pattern goal boxes seed'.split());i=0
 for n in [7,13,19,25]:
  L=n-1
  for count in [1,2,4,8,12]:
   for pattern in ['random','cluster','corridor','barrier']:
    j=0
    while j<125:
     g=(2*rng.randint(L//2,L),2*rng.randint(-L//2,L//2))
     a=rng.randint(2,g[0]-1);b=round(a*g[1]/g[0]);boxes=[]
     for attempt in range(1500):
      x=rng.randint(0,2*L);y=rng.randint(-L,L)
      if attempt<120 and rng.random()<.86:
       if pattern=='cluster':x=a+rng.randint(-3,3);y=b+rng.randint(-3,3)
       if pattern=='barrier':x=a+rng.randint(-1,1)
       if pattern=='corridor':y=round(x*g[1]/g[0])+rng.choice([-4,-3,3,4])
      p=x,y
      if 0<=x<=2*L and abs(y)<=L and min(math.dist(p,g),math.hypot(x,y))>=2.75 and all(max(abs(x-u),abs(y-v))>=2 for u,v in boxes):boxes.append(p)
      if len(boxes)==count:break
     key=n,g,tuple(sorted(boxes))
     if len(boxes)!=count or key in seen:continue
     seen.add(key);w.writerow([i,n,count,pattern,json.dumps(g),json.dumps(boxes),12000000+i]);i+=1;j+=1
assert i==10000
