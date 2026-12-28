"""Tools: distance volumes in metres, swept shapes, mesh parts. X forward, Y left, Z up."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
F=np.float32
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1))
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
class Vol:
    def __init__(s,lo,hi,vox):
        s.lo=np.array(lo,float); s.vox=vox; s.n=np.ceil((np.array(hi)-s.lo)/vox).astype(int)+1; s.d=np.full(s.n,1.,F)
        s.x,s.y,s.z=[(s.lo[i]+np.arange(s.n[i])*vox).astype(F) for i in range(3)]
    def grid(s): return s.x[:,None,None],s.y[None,:,None],s.z[None,None,:]
    def add(s,d,k=.03): s.d=smin(s.d,d.astype(F),k); return s
    def sub(s,d,k=.015): s.d=-smin(-s.d,d.astype(F),k); return s
    def ell(s,c,r,k=.03,R=None,op='+'):
        x,y,z=s.grid(); x,y,z=x-c[0],y-c[1],z-c[2]
        if R is not None: x,y,z=[R[0,i]*x+R[1,i]*y+R[2,i]*z for i in range(3)]
        a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2); d=a*(a-1)/np.maximum(b,1e-6)
        return s.add(d,k) if op=='+' else s.sub(d,k)
    def cap(s,a,b,ra,rb,k=.03,op='+',sy=1.):
        a,b=np.array(a,float),np.array(b,float); x,y,z=s.grid(); u=b-a; x,y,z=x-a[0],y-a[1],z-a[2]; t=np.clip((x*u[0]+y*u[1]+z*u[2])/(u@u),0,1)
        d=np.sqrt((x-t*u[0])**2+((y-t*u[1])*sy)**2+(z-t*u[2])**2)-(ra+(rb-ra)*t); return s.add(d,k) if op=='+' else s.sub(d,k)
    def chain(s,pts,k=.04):
        """pts: [(xyz, r)]"""
        for (a,ra),(b,rb) in zip(pts[:-1],pts[1:]): s.cap(a,b,ra,rb,k)
        return s
    def at(s,P): return map_coordinates(s.d,((np.asarray(P)-s.lo)/s.vox).T,order=1,mode='nearest')
    def grad(s,P,e=None): e=e or s.vox*1.2; I=np.eye(3)*e; return nrm(np.stack([s.at(P+I[i])-s.at(P-I[i]) for i in range(3)],-1))
    def snap(s,P,off=0,it=10):
        P=np.array(P,float)
        for _ in range(it): P-=s.grad(P)*np.clip(s.at(P)-off,-.05,.05)[:,None]*.8
        return P
    def mesh(s,iso=0.):
        from skimage.measure import marching_cubes
        v,f,_,_=marching_cubes(np.pad(s.d,1,constant_values=1.),iso,allow_degenerate=False); return (v-1)*s.vox+s.lo,f[:,::-1].copy()
def normals(v,f):
    n=np.zeros_like(v); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):
        for k in range(3): n[:,k]+=np.bincount(f[:,i],c[:,k],len(v))
    return nrm(n)
def orient(v,f):
    vol=(v[f[:,0]]*np.cross(v[f[:,1]],v[f[:,2]])).sum(); return f if vol>0 else f[:,::-1].copy()
def noise(P,f,seed=0,oct=3):
    """smooth 3D value noise -1..1"""
    rg=np.random.default_rng(seed); g=rg.uniform(-1,1,(32,32,32)).astype(F); o=0; a=1; t=0
    for i in range(oct): o=o+a*map_coordinates(g,(np.asarray(P)*f*2**i+7.3*i+seed).T,order=1,mode='wrap'); t+=a; a*=.5
    return o/t*1.6
def sample(v,f,n,rg,w=None):
    a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); a=a if w is None else a*w; i=rg.choice(len(f),n,p=a/a.sum()); u=rg.random((n,2)); m=u.sum(1)>1; u[m]=1-u[m]; t=f[i]; return v[t[:,0]]*(1-u.sum(1))[:,None]+v[t[:,1]]*u[:,:1]+v[t[:,2]]*u[:,1:]
def spread(P,r,rg):
    """drops points closer than r (r per point)"""
    o=rg.permutation(len(P)); P=P[o]; r=np.broadcast_to(r,len(o) if np.ndim(r)==0 else None) if np.ndim(r)==0 else r[o]; t=cKDTree(P); on=np.ones(len(P),bool); nb=t.query_ball_point(P,r)
    for i in range(len(P)):
        if on[i]:
            for j in nb[i]:
                if j>i: on[j]=False
    return o[on]
def tube(C,R,seg=16,up=(0,0,1),cap=True,prof=None):
    """C k x 3 centre line, R k or k x 2 (side, up). returns v,f,uv"""
    C=np.array(C,float); R=np.array(R,float); R=np.c_[R,R] if R.ndim==1 else R; d=nrm(np.gradient(C,axis=0)); s=np.zeros_like(C); a=nrm(np.cross(up,d[0])) if abs(np.dot(up,d[0]))<.95 else nrm(np.cross((1,0,0),d[0]))
    for i in range(len(C)): a=nrm(a-d[i]*(a@d[i])); s[i]=a
    w=np.cross(d,s); t=np.linspace(0,2*np.pi,seg,endpoint=False); rr=np.ones(seg) if prof is None else prof(t); v=(C[:,None]+s[:,None]*(np.cos(t)*rr)[None,:,None]*R[:,None,:1]+w[:,None]*(np.sin(t)*rr)[None,:,None]*R[:,None,1:]).reshape(-1,3); k=len(C); i,j=np.meshgrid(np.arange(k-1),np.arange(seg),indexing='ij'); a=(i*seg+j).ravel(); b=(i*seg+(j+1)%seg).ravel(); f=np.r_[np.c_[a,b,b+seg],np.c_[a,b+seg,a+seg]]
    if cap: v=np.r_[v,C[[0,-1]]]; m=len(v); j=np.arange(seg); f=np.r_[f,np.c_[0*j+m-2,(j+1)%seg,j],np.c_[0*j+m-1,(k-1)*seg+j,(k-1)*seg+(j+1)%seg]]
    return v,orient(v,f)
def curve(P,n): P=np.array(P,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(t/t[-1],P)(np.linspace(0,1,n))
