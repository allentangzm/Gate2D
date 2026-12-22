import numpy as np
def walk(p,boxes,seed,n=100,sd=3,aligned=False):
    v=np.diff(np.array(p),axis=0)*.2
    phi=np.arctan2(v[:,1],v[:,0])
    angle=np.diff(np.r_[phi[0] if aligned else 0,phi])
    sig=.5+.05*np.abs(np.degrees(angle)) if sd=='angle' else sd
    z=np.random.default_rng(seed).standard_normal((1+2*len(v),n))
    h=np.deg2rad(z[0]+np.cumsum((sig*(np.abs(angle)>1e-12))[:,None]*z[1::2],axis=0))
    leg=(v[:,0]+1j*v[:,1])[:,None]*(1+.02*z[2::2])*np.exp(1j*h)
    end=np.cumsum(leg,axis=0)
    hit=np.zeros(n,bool)
    for x,y in boxes:
        w=.2*complex(x,y)-(end-leg)
        t=np.clip((w*leg.conj()).real/np.maximum(abs(leg)**2,1e-30),0,1)
        hit|=np.any(abs(w-t*leg)<=.265,axis=0)
    return end[-1],100*abs(end[-1]-.2*complex(*p[-1])),hit,end
