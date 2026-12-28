"""pixel masks of the fitted head in the painted front view: where the eyeball is visible between the lids"""
import numpy as np,cv2; from scipy.spatial.transform import Rotation as R
d=np.load('/root/w/ges/ict.npz'); F=d['F'];M=d['M']; SK=np.isin(M,[0,1]); EB=np.isin(M,[4,5,6,7])
def tri(F): F=F[(F[:,:3]>=0).all(1)]; q=F[F[:,3]>=0]; return np.r_[F[:,[0,1,2]],q[:,[0,2,3]]]
FS,FE=tri(F[SK]),tri(F[EB])
def proj(q,v):
    x0,y0,S=q['crop']; s=float(q['s']); r=R.from_euler('yxz',q['pose'][:3]).apply(v); return np.stack([q['pose'][3]*s+x0+S/2+s*r[:,0],y0+S/2-q['pose'][4]*s-s*r[:,1],s*r[:,2]],1)
def unproj(q,p): 
    x0,y0,S=q['crop']; s=float(q['s']); r=np.stack([(p[:,0]-q['pose'][3]*s-x0-S/2)/s,(y0+S/2-q['pose'][4]*s-p[:,1])/s,p[:,2]/s],1); return R.from_euler('yxz',q['pose'][:3]).inv().apply(r)
def zbuf(p,T,box,k):
    x0,y0,w,h=box; Z=np.full((h*k,w*k),-1e9); P=(p[:,:2]-[x0,y0])*k; t=P[T]; ok=(t.max(1)>0).all(1)&(t[...,0].min(1)<w*k)&(t[...,1].min(1)<h*k); T=T[ok]; t=t[ok]; z=p[:,2][T]
    for a,zz in zip(t,z):
        xa,xb=int(max(a[:,0].min(),0)),int(min(a[:,0].max()+1,w*k-1)); ya,yb=int(max(a[:,1].min(),0)),int(min(a[:,1].max()+1,h*k-1))
        if xb<xa or yb<ya: continue
        X,Y=np.meshgrid(np.arange(xa,xb+1),np.arange(ya,yb+1)); D=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1])
        if abs(D)<1e-9: continue
        b=((X-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(Y-a[0,1]))/D; c=((a[1,0]-a[0,0])*(Y-a[0,1])-(X-a[0,0])*(a[1,1]-a[0,1]))/D; m=(b>=0)&(c>=0)&(b+c<=1); q=zz[0]+b*(zz[1]-zz[0])+c*(zz[2]-zz[0]); s=Z[ya:yb+1,xa:xb+1]; s[m]=np.maximum(s[m],q[m])
    return Z
def auge(q,v,box,k=6): p=proj(q,v); return zbuf(p,FE,box,k)>zbuf(p,FS,box,k)
