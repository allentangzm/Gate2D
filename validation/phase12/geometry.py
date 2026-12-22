from math import sqrt,hypot,dist
O=(0,0)
grids={'Square':(2,0),'Rectangle':(1.6,0),'Oblique':(2.5,-.3),'A2':(sqrt(8/sqrt(3)),-.5),'Critical':(sqrt(8),-.5),'Negative':(3.2,-.5)}
def grid(k):
 h,r=grids[k];s=4/h;q=h*r
 return s,h,q,{(j,i):(s*j,h*i+q*j) for j in range(13) for i in range(-20,21) if s*j<=12+1e-9 and abs(h*i+q*j)<=6+1e-9}
maps={k:grid(k) for k in grids}
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def gap(a,b,c):
 d=sub(b,a);w=sub(c,a);t=max(0,min(1,dot(w,d)/dot(d,d)))
 return hypot(w[0]-t*d[0],w[1]-t*d[1])
def goal(k,g):
 nodes=maps[k][3];return min(nodes,key=lambda n:(dist(nodes[n],g),n))
