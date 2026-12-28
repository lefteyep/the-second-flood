import bpy
import numpy as np,fig2glb as f2
from mathutils import Vector; from mathutils.bvhtree import BVHTree
L,_=f2.read('out/Reiter.fig',0); P=L['P']*[1,-1,1]/100; F=L['F'].reshape(-1,3); N=L['N'].reshape(-1,3,3).mean(1)*[1,-1,1]
c=P[F].mean(1); K=np.flatnonzero((c[:,1]<-.5)&(c[:,0]>.8)&(c[:,2]>.3)); b=BVHTree.FromPolygons([Vector(p) for p in P],[tuple(map(int,F[i])) for i in K])
d=np.array([.3,-.5,.8]); d/=np.linalg.norm(d); r=np.cross([0,0,1.],d); r/=np.linalg.norm(r); u=np.cross(d,r); T=np.array([1.7,-1.55,1.4])
def ray(x,y):
    o=T+r*x+u*y+d*5; h=b.ray_cast(Vector(o),Vector(-d)); return h
X=np.arange(-.75,.75,.008); D=np.full((len(X),len(X)),np.nan); back=np.zeros_like(D,bool)
for i,y in enumerate(X):
    for j,x in enumerate(X):
        h=ray(x,y)
        if h[0] is not None: D[i,j]=5-h[3]; back[i,j]=N[K[h[2]]]@d<-.05
from scipy.ndimage import label,median_filter
M=median_filter(np.nan_to_num(D,nan=-9),15); l,n=label((back|(D<M-.07))&(M>-5))
for q in range(1,n+1):
    m=l==q
    if m.sum()>4: i,j=np.argwhere(m).mean(0); z=np.median(M[m]); print(m.sum(),'back',back[m].mean().round(2),'px',round(400+X[int(j)]*500),round(400-X[int(i)]*500),'place',(T+r*X[int(j)]+u*X[int(i)]+d*z).round(3),'size',(np.ptp(np.argwhere(m),axis=0)*.008).round(3))
print('---'); from PIL import Image
C=np.asarray(Image.open('out/T_Reiter_C.png').convert('RGB')); O=np.asarray(Image.open('out/T_Reiter_O.png').convert('RGB')); NM=np.asarray(Image.open('out/T_Reiter_N.png').convert('RGB')); s=C.shape[0]; U=L['U'].reshape(-1,3,2)
for px,py in((545,88),(550,100),(530,95),(560,75),(500,100),(600,110)):
    h=ray((px-400)/500,(400-py)/500); f=K[h[2]]; q=np.array(h[0]); t=P[F[f]]; w=np.linalg.lstsq(np.r_[t.T,[[1,1,1]]],np.r_[q,1],rcond=None)[0]; uv=w@U[f]; i=int(uv[1]*s)%s; j=int(uv[0]*s)%s; print(px,py,q.round(3),'n.d',round(float(N[f]@d),2),'C',C[i,j],'O',O[i,j],'N',NM[i,j],'uv',uv.round(3),'tri',np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0])).round(5), 'depth',round(5-h[3],3))
