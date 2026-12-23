import random,math
r=random.Random(20270121)
with open('scenes.txt','x') as f:
 for W,m in [(2.4,2),(12,8),(6,18)]:
  for g in [-.375,-.25,-.125,.125,.25,.375]:
   for i in range(20):
    while True:
     b=[]
     while len(b)<m:
      x,y=r.random(),r.random()-.5
      if min(math.hypot(x,y),math.hypot(1-x,g-y))<.55/W or any(max(abs(x-u),abs(y-v))<.3/W for u,v in b):continue
      b.append((x,y))
     if any(0<x+g*y<1+g*g and abs(y-g*x)<.55/W*math.hypot(1,g) for x,y in b):break
    print(W,g,m,*sum(b,()),file=f)
