import numpy as np,numba as nb
@nb.njit(cache=True)
def _s(zb,f,x,y,z):
    H,W=zb.shape
    for i in range(len(f)):
        a,b,c,d=f[i]; x0=min(x[a],x[b],x[c],x[d]); x1=max(x[a],x[b],x[c],x[d]); y0=min(y[a],y[b],y[c],y[d]); y1=max(y[a],y[b],y[c],y[d]); k=min(max(int(np.ceil(max(x1-x0,y1-y0)*1.3))+1,1),24)
        for p in range(k):
            s=(p+.5)/k
            for q in range(k):
                t=(q+.5)/k; w0=(1-s)*(1-t); w1=s*(1-t); w2=s*t; w3=(1-s)*t; X=int(np.rint(x[a]*w0+x[b]*w1+x[c]*w2+x[d]*w3)); Y=int(np.rint(y[a]*w0+y[b]*w1+y[c]*w2+y[d]*w3))
                if 0<=X<W and 0<=Y<H:
                    v=z[a]*w0+z[b]*w1+z[c]*w2+z[d]*w3
                    if v>zb[Y,X]: zb[Y,X]=v
def splat(zb,f,x,y,z):
    """depth picture of whole faces, not only their corner points"""
    f=f if f.shape[1]==4 else np.c_[f,f[:,2]]; _s(zb,np.ascontiguousarray(f).astype(np.int64),x.astype(np.float64),y.astype(np.float64),z.astype(np.float64))
