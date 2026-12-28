# Skin maps for a head: height, colour, roughness, scatter strength in the ICT texture layout
import sys; from hl import *; import cv2; from scipy.spatial import cKDTree
from project import toimg
G=lambda a,s: cv2.GaussianBlur(a.astype(np.float32),(0,0),s) if s<9 else cv2.resize(cv2.GaussianBlur(cv2.resize(a.astype(np.float32),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),s/4),a.shape[1::-1],interpolation=cv2.INTER_CUBIC)
def noise(res,cell,seed,octaves=4,per=False):
    r=np.random.default_rng(seed); o=np.zeros((res,res),np.float32); a=1
    for i in range(octaves):
        n=max(4,int(res/cell*2**i)); 
        if n>res: break
        g=r.normal(size=(n,n)).astype(np.float32); g=np.pad(g,4,mode='wrap'); k=res/n; big=cv2.resize(g,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); s=int(4*k); q=big[s:s+res,s:s+res]; o[:q.shape[0],:q.shape[1]]+=a*q; a*=.55
    return o/o.std()
_V={}
def n3(P,cell,seed,octaves=3):
    """noise in space: has no seams between texture tiles"""
    from scipy.ndimage import map_coordinates
    out=np.zeros(P.shape[:-1],np.float32); a=1.
    for o in range(octaves):
        key=(seed,o)
        if key not in _V: g=np.random.default_rng(seed*31+o).normal(size=(24,24,24)).astype(np.float32); _V[key]=g
        q=(P/cell*2**o+o*3.7); out+=a*map_coordinates(_V[key],[q[...,i].ravel() for i in range(3)],order=1 if q.size>3e7 else 3,mode='grid-wrap',prefilter=False).reshape(out.shape)*1.6; a*=.55
    return out
def tile(res=1024,n=74,seed=3):
    """repeating close-up pattern of skin: pores, and the fine net of lines between them. -> height -1..0, pore mask"""
    r=np.random.default_rng(seed); gx,gy=np.meshgrid(np.arange(n),np.arange(n)); pt=(np.stack([gx,gy],-1).reshape(-1,2)+.5+r.uniform(-.42,.42,(n*n,2)))*res/n; pt%=res
    t=cKDTree(pt,boxsize=res); y,x=np.mgrid[0:res,0:res]; q=np.stack([x,y],-1).reshape(-1,2).astype(float); D,I=t.query(q,k=3,workers=-1); s=res/n
    e=((D[:,1]-D[:,0])/s).reshape(res,res); net=-np.exp(-(e/.13)**2); dome=-(D[:,0].reshape(res,res)/s)**2*.5
    size=r.uniform(.5,1.3,n*n)*(r.random(n*n)<.6); pore=(np.exp(-(D[:,0]/(s*.17))**2)*size[I[:,0]]).reshape(res,res)
    t2=cKDTree((pt*1.0)); m=int(n*2.3); p2=(np.stack(np.meshgrid(np.arange(m),np.arange(m)),-1).reshape(-1,2)+.5+r.uniform(-.45,.45,(m*m,2)))*res/m; D2,_=cKDTree(p2%res,boxsize=res).query(q,k=2,workers=-1); fine=-np.exp(-((D2[:,1]-D2[:,0])/(res/m)/.16)**2).reshape(res,res)
    return dict(net=net.astype(np.float32),dome=dome.astype(np.float32),pore=pore.astype(np.float32),fine=fine.astype(np.float32))
def spread(t,res,rep,warp):
    y,x=np.mgrid[0:res,0:res].astype(np.float32); n=t.shape[0]; k=n*rep/res; return cv2.remap(np.pad(t,2,mode='wrap'),((x+warp[0])*k)%n+2,((y+warp[1])*k)%n+2,cv2.INTER_LINEAR)
class Skin:
    def __init__(s,name,res=2048,tile=0):
        s.name,s.res,s.tile=name,res,tile; m=np.load(f'{name}_map{tile}_{res}.npz'); s.P,s.N,s.ok=m['P'],m['N'],m['ok']; q=np.load(name+'_fit.npz'); s.q=q; c=np.load('corr.npz'); s.lm=b((q['v'][c['idx']]*c['w'][...,None]).sum(1)); s.H=np.zeros((res,res),np.float32); s.im={}
        xy=np.zeros((res,res,2)); a,_=toimg(name,s.P[s.ok].astype(float)); xy[s.ok]=a; s.xy=xy.astype(np.float32); s.L=np.load(name+'_lm.npy')
        s.mm=lambda v:v*.1   # everything in cm
    def zone(s,ids,r,sharp=2,squash=(1,1,1)):
        out=0
        for i in np.atleast_1d(ids): d=np.sqrt((((s.P-s.lm[i])/np.array(squash,np.float32))**2).sum(-1)); out=np.maximum(out,np.exp(-(d/r)**sharp))
        return out*s.ok
    def poly(s,ids,blur=3,pts=None):
        """area drawn in the portrait -> skin"""
        W_,H=[int(x) for x in s.q['size']]; m=np.zeros((H,W_),np.uint8); p=s.L[ids,:2] if pts is None else np.array(pts); cv2.fillPoly(m,[np.round(p).astype(np.int32)],255); m=cv2.GaussianBlur(m,(0,0),blur); return cv2.remap(m,s.xy[...,0],s.xy[...,1],cv2.INTER_LINEAR).astype(np.float32)/255*(s.N@np.array([0,-1.,0],np.float32)>0)*s.ok
    def line(s,pts,width,depth,fade=.2,ridge=.35):
        """fold drawn in texture pixels (of a 2048 map)"""
        k=s.res/2048; p=np.array(pts,float)*k; 
        from scipy.interpolate import make_interp_spline
        if len(p)>2: p=make_interp_spline(np.linspace(0,1,len(p)),p,k=2)(np.linspace(0,1,120))
        else: p=np.linspace(p[0],p[1],120)
        w=width*k; x0,y0=np.maximum(p.min(0)-6*w,0).astype(int); x1,y1=np.minimum(p.max(0)+6*w,s.res).astype(int)
        if x1<=x0 or y1<=y0: return
        y,x=np.mgrid[y0:y1,x0:x1]; D,I=cKDTree(p).query(np.stack([x,y],-1).reshape(-1,2)); t=I/119; f=(np.clip(t/fade,0,1)*np.clip((1-t)/fade,0,1))**.7 if fade else 1; g=np.exp(-(D/w)**2)-ridge*np.exp(-((D-2.1*w)/(1.2*w))**2); s.H[y0:y1,x0:x1]-=(depth*g*f).reshape(x.shape)
    def both(s,pts,*a,**k): s.line(pts,*a,**k); s.line([(2048-x,y) for x,y in pts],*a,**k)
