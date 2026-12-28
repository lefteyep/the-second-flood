# Tonbild: python3 ton.py -> ton.png (drei Blicke)
import sys; from form import *; import cv2
Q=[A[:, :]]
h=[]
for o,r in HORN:
    for i in range(len(o)-1): q=[*o[i],*o[i+1],r[i],r[i+1],.4,1,1,1,0]; m=(o[i]+o[i+1])/2; h.append(q+[*m,np.linalg.norm(o[i+1]-o[i])/2+max(r[i],r[i+1])])
q=[0,-3,0,76,1.2,76,8,0,.1,1,1,1,2]; h.append(q+[0,-3,0,140]); B=np.vstack([A,h])
@njit(parallel=True,fastmath=True)
def bild(B,o,R,W,H,f):
    I=np.zeros((H,W)); n=len(B)
    for j in prange(H):
        for i in range(W):
            a,b=(i-W/2)/H*2*f,-(j-H/2)/H*2*f; dx=R[0,0]*a+R[1,0]*b+R[2,0];dy=R[0,1]*a+R[1,1]*b+R[2,1];dz=R[0,2]*a+R[1,2]*b+R[2,2]; l=math.sqrt(dx*dx+dy*dy+dz*dz);dx/=l;dy/=l;dz/=l; t=20.
            for _ in range(110):
                D=feld(o[0]+dx*t,o[1]+dy*t,o[2]+dz*t,B,0,n)
                if D<.08 or t>900: break
                t+=D*.85
            if t>900: I[j,i]=.25; continue
            x,y,z=o[0]+dx*t,o[1]+dy*t,o[2]+dz*t; e=.3; nx=feld(x+e,y,z,B,0,n)-feld(x-e,y,z,B,0,n);ny=feld(x,y+e,z,B,0,n)-feld(x,y-e,z,B,0,n);nz=feld(x,y,z+e,B,0,n)-feld(x,y,z-e,B,0,n); l=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9
            ao=1.
            for s in (3.,8.): ao*=min(1.,max(.35,.35+.65*feld(x+nx/l*s,y+ny/l*s,z+nz/l*s,B,0,n)/s))
            I[j,i]=(.18+.8*max(0.,(nx*.5+ny*.65-nz*.55)/l))*ao+.05
    return I
def blick(von,auf,W=800,H=600,f=.36):
    o=V(*von); v=V(*auf)-o; v/=np.linalg.norm(v); r=np.cross(v,V(0,1,0)); r/=np.linalg.norm(r); return bild(B,o,np.array([r,np.cross(r,v),v]),W,H,f)
b=np.vstack([np.hstack([blick((150,30,-330),(10,-40,-90)),blick((300,40,-160),(0,-40,-20))]),np.hstack([blick((0,20,-300),(0,-45,-130),f=.3),blick((-75,-45,-270),(0,-58,-160),f=.3)])])
cv2.imwrite('ton.png',np.clip(b**.6*255,0,255).astype(np.uint8))
