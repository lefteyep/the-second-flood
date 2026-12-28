"""fast reduction of the big sculpt parts (Blender's own simplifier can hang on thin cloth)"""
import numpy as np,fast_simplification as fs
from scipy.spatial import cKDTree
def tris(f):
    if f.shape[1]==3: t=f
    else: t=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]])
    return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def cloth(p,cols=230,rows=40):
    """cloth is two point grids (outside, inside): take every n-th row and column, stays closed and clean"""
    f=p.f[0]; N=len(p.v)//2; nv=int(max(abs(f[1]-f[0]),abs(f[2]-f[1]),abs(f[3]-f[0]))); nv=nv if N%nv==0 else nv-1; nu=N//nv; assert nu*nv==N,(N,nv)
    a,b=(rows,cols); i=np.unique(np.r_[np.linspace(0,nu-1,min(a,nu)).round().astype(int)]); j=np.unique(np.linspace(0,nv-1,min(b,nv)).round().astype(int)); ix=(i[:,None]*nv+j).ravel(); v=np.concatenate([p.v[ix],p.v[ix+N]]); m,n=len(i),len(j); k=np.arange(m*n).reshape(m,n); q=np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1]],-1).reshape(-1,4)
    d=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,3]]-v[q[:,0]]); o=(v[q[:,0]]-v[q[:,0]+m*n]); s=1 if (d*o).sum()>0 else -1; q=q if s>0 else q[:,::-1]; r=np.concatenate([k[0,:],k[1:,-1],k[-1,-2::-1],k[-2::-1,0]]); r0,r1=r[:-1],r[1:]; w=np.stack([r0,r0+m*n,r1+m*n,r1],-1); w=w if s>0 else w[:,::-1]
    return v,np.concatenate([q,q[:,::-1]+m*n,w])
def reduce(v,f,n,agg=7):
    t=tris(np.asarray(f)); v=np.asarray(v,float)
    if len(t)<=n: return v,t
    if len(t)>8*n:      # merge points finer than the goal first
        ar=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1).sum()/2; c=min(np.sqrt(2*ar/(5*n)),.0050); _,i,k=np.unique(np.floor(v/c).astype(np.int64)@np.array([1,100003,100003**2]),return_index=True,return_inverse=True); k=k.ravel(); w=np.bincount(k); v=np.stack([np.bincount(k,v[:,j])/w for j in range(3)],1); t=k[t]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; _,i=np.unique(np.sort(t,1),axis=0,return_index=True); t=t[np.sort(i)]
        if len(t)<=n: return v,t
    s=1000.; a,b=fs.simplify((v*s).astype(np.float32),t.astype(np.int32),target_count=int(n),agg=agg); u=np.unique(b); m=np.full(len(a),-1); m[u]=np.arange(len(u)); return a[u].astype(float)/s,m[b]
