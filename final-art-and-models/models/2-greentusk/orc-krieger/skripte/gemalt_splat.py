import numpy as np
def splat(zb,f,x,y,z):
    """depth picture of whole faces, not only their corner points"""
    H,W=zb.shape; f=f if f.shape[1]==4 else np.c_[f,f[:,2]]; X,Y,Z=x[f],y[f],z[f]; n=np.maximum(np.ptp(X,1),np.ptp(Y,1)); n=np.clip(np.ceil(n*1.3).astype(int)+1,1,24)
    for k in np.unique(n):
        s=np.flatnonzero(n==k); t=(np.arange(k)+.5)/k if k>1 else np.array([.5])
        for a in t:
            for b in t:
                w=np.array([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]); ix=np.rint(X[s]@w).astype(int); iy=np.rint(Y[s]@w).astype(int); o=(ix>=0)&(ix<W)&(iy>=0)&(iy<H); np.maximum.at(zb,(iy[o],ix[o]),(Z[s]@w)[o].astype(np.float32))
