import numpy as np
n=1024;W,g,_,*b=map(float,open('holdout.txt').readline().split())
x=np.arange(1,n)[None,:]/n;y=np.arange(-n//2,n//2+1)[:,None]/n
d=x*(1-x)+y*(g-y)
theta=np.degrees(np.arctan2(abs(g*x-y),d))
ok=d>0
for u,v in zip(b[::2],b[1::2]):
 for a,c in [(0,0),(1,g)]:
  t=np.clip(((u-a)*(x-a)+(v-c)*(y-c))/((x-a)**2+(y-c)**2),0,1)
  ok&=(a+t*(x-a)-u)**2+(c+t*(y-c)-v)**2>=(.55/W)**2
j,i=np.unravel_index(np.argmin(np.where(ok,theta,200)),d.shape)
print('Holdout 0, count, minimum corner angle, bend in grid units',ok.sum(),theta[j,i],i+1,j-n//2)
