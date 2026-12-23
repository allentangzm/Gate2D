from design import read,commands
import numpy as np
from functools import lru_cache
cal=read('calibration.csv')
actions={}
for t in cal:
 k=(t['action'],float(t['target']))
 actions.setdefault(k,[]).append([float(t[x]) for x in ('forward_m','lateral_m','yaw_deg')])
assert len(actions)==9 and all(len(t)==20 for t in actions.values())
actions={k:np.array(v) for k,v in actions.items()}
scale_sd=float(np.sqrt(np.mean([(v[:,0].std(ddof=1)/x)**2 for (k,x),v in actions.items() if k=='walk'])))
angle_sd=[float(np.sqrt(np.mean([actions['turn',s*x][:,2].var(ddof=1) for s in (-1,1)]))) for x in (10,45,90)]
@lru_cache(None)
def response(kind,v):
 a=[0,.4,1.2,2] if kind=='walk' else [0,10,45,90]
 j=min(3,np.searchsorted(a,abs(v)));lo,hi=a[j-1:j+1];s=np.sign(v)
 x=actions[kind,s*lo] if lo else 0.
 return x+(actions[kind,s*hi]-x)*((abs(v)-lo)/(hi-lo))
def rect(z,a,b):
 dx=z.real-b[0];dy=z.imag-b[1]
 c=np.cos(a);s=np.sin(a);u=abs(c);v=abs(s)
 return ((abs(dx)<=.15+.369*u+.145*v)&(abs(dy)<=.15+.145*u+.369*v)&
 (abs(dx*c+dy*s)<=.369+.15*(u+v))&(abs(dy*c-dx*s)<=.145+.15*(u+v)))
def walk(p,boxes,seed,n=100,sd=None):
 rng=np.random.default_rng(seed);idx=rng.integers(20,size=n)
 x,y,a=rng.uniform([-.01,-.01,-2],[.01,.01,2],(n,3)).T
 z=x+1j*y;hit=np.zeros(n,bool);shape=hit.copy()
 bx=[(.2*b[0],.2*b[1]) for b in boxes]
 for kind,val in commands(p):
  dx,dy,da=response(kind,val)[idx].T
  u=(dx+1j*dy)*np.exp(1j*np.radians(a))
  steps=max(1,int(np.ceil(max(abs(u).max()/.04,abs(da).max()/4))))
  f=np.linspace(0,1,steps+1)[:,None]
  pts=z+f*u;angles=np.radians(a+f*da)
  for b in bx:
   r=complex(*b)-z
   hit|=abs(r-u*np.clip((r*u.conj()).real/np.maximum(abs(u)**2,1e-20),0,1))<=.265
   shape|=rect(pts,angles,b).any(axis=0)
  z+=u;a+=da
 return z,100*abs(z-.2*complex(*p[-1])),hit,shape
