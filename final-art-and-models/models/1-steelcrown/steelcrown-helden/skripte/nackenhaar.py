"""python3 nackenhaar.py : after falten.py orv, before bau.sh orv. Orvell's skin comes through the short hair behind his ear on the side with negative y (torn patch in the colour sheet).
Repaints that strip, on both layers, with the hair of the clean side, mirrored. Starts from T_..._C.png.nah (written at the first run; delete it after a new export)."""
import struct,numpy as np,os,shutil,sys
from PIL import Image
from scipy.spatial import cKDTree
D='/root/w/ex_orv/'; t=D+'T_HE_StormMage_C.png'
if not os.path.exists(t+'.nah'): shutil.copy(t,t+'.nah')
C=np.asarray(Image.open(t+'.nah')).copy(); C0=C[...,:3].astype(np.float32); H,Wd=C.shape[:2]
fg=D+'HE_StormMage.fig'
if not os.path.exists(fg+'.nah'): shutil.copy(fg,fg+'.nah')
b=open(fg+'.nah','rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; n,k=struct.unpack_from('<II',b,o); o+=8
g=lambda c,t,q,o: np.frombuffer(b,t,q*c,o).reshape(-1,c)
P=g(3,'<f4',n,o); o+=n*36; F=g(3,'<i4',k,o); o+=k*12; U=g(6,'<f4',k,o).reshape(-1,3,2)
q2=np.sqrt(.5)
def loc(p,side): return (p[...,0]*q2*side - p[...,1]*q2)*-1*1. if 0 else (-(p[...,0])*np.sin(np.pi*.75*side)+p[...,1]*np.cos(np.pi*.75*side))
c=P[F].mean(1); head=(c[:,2]>172)&(c[:,2]<196)&(np.hypot(c[:,0]+2,c[:,1])<12.5)&(c[:,0]<4)
def texels(idx):
    ys,xs,ps=[],[],[]
    for f in idx:
        u=U[f]*[Wd,H]-.5; lo=np.floor(u.min(0)).astype(int)-1; hi=np.ceil(u.max(0)).astype(int)+2
        if (hi-lo).max()>400: continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1])); e1,e2=u[1]-u[0],u[2]-u[0]; de=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(de)<1e-6: continue
        dx,dy=X-u[0,0],Y-u[0,1]; a=(dx*e2[1]-dy*e2[0])/de; b_=(dy*e1[0]-dx*e1[1])/de; s=(a>-.35)&(b_>-.35)&(a+b_<1.35)&(X>=0)&(Y>=0)&(X<Wd)&(Y<H)
        a,b_=a[s],b_[s]; q=P[F[f]]; ys.append(Y[s]); xs.append(X[s]); ps.append(q[0]+a[:,None]*(q[1]-q[0])+b_[:,None]*(q[2]-q[0]))
    return np.concatenate(ys),np.concatenate(xs),np.concatenate(ps)
gy,gx,gp=texels(np.flatnonzero(head&(c[:,1]>0))); r=np.hypot(gp[:,0]+2,gp[:,1]); cg=C0[gy,gx]; r=np.where((cg[:,0]-cg[:,2]>32)&(gp[:,2]>177.5),-99,r)
by,bx,bp=texels(np.flatnonzero(head&(c[:,1]<0)&(np.abs(loc(c,-1))<7)))
# keep only the outer layer of the clean side: mirrored neighbour with the largest radius
T=cKDTree(gp); mp=bp*[1,-1,1]; d,i=T.query(mp,k=24,distance_upper_bound=1.2); rr=np.where(np.isfinite(d),np.r_[r,0][np.minimum(i,len(r))]-.6*np.where(np.isfinite(d),d,0),-1); j=np.take_along_axis(i,rr.argmax(1)[:,None],1)[:,0]; ok=rr.max(1)>0
sst=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
x=loc(bp,-1); w=sst(-5.6,-4.4,x)*(1-sst(.6,1.3,x))*sst(174.6,175.6,bp[:,2])*(1-sst(189,191,bp[:,2]))*ok
col=C0[gy[np.minimum(j,len(gy)-1)],gx[np.minimum(j,len(gx)-1)]]; ist=C0[by,bx]
C[by,bx,:3]=np.clip(ist+(col-ist)*w[:,None]+.5,0,255).astype(np.uint8); Image.fromarray(C).save(t); print('texels',int((w>.01).sum()))

# faces with next to no room in the colour sheet show flat grey or skin-coloured splinters: they borrow the place of the clean side's hair
B=bytearray(b); o=16
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o); o+=8; P=g(3,'<f4',n,o); o+=n*36; F=g(3,'<i4',k,o); o+=k*12; uo=o; U=g(6,'<f4',k,o).reshape(-1,3,2).copy(); o+=k*24+k*36
    c=P[F].mean(1); head=(c[:,2]>172)&(c[:,2]<196)&(np.hypot(c[:,0]+2,c[:,1])<12.5)&(c[:,0]<4); u=U*[Wd,H]; e1,e2=u[:,1]-u[:,0],u[:,2]-u[:,0]; ar=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2
    q=P[F]; a3=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2; dens=ar/np.maximum(a3,1e-6); m_=np.median(dens[head]); px=np.clip(u.mean(1).astype(int),0,Wd-1); co=C[px[:,1],px[:,0],:3].astype(int); red=co[:,0]-co[:,2]>32; xl=loc(c,-1)
    zone=head&(c[:,1]<0)&(xl>-5)&(xl<.9)&(c[:,2]>175.2)&(c[:,2]<190); bad=zone&((dens<.25*m_)|(red&(c[:,2]>177.8)))
    good=np.flatnonzero(head&(c[:,1]>0)&(dens>.4*m_)&(a3>.01)&(~red|(c[:,2]<177))); rg=np.hypot(c[good,0]+2,c[good,1]); T=cKDTree(c[good]); bi=np.flatnonzero(bad)
    for f in bi:
        p=P[F[f]]*[1,-1,1]; d,i=T.query(p.mean(0),k=min(12,len(good))); s_=good[i[np.argmin(d-.5*rg[i])]]; a,b1,c1=P[F[s_]]; M=np.stack([b1-a,c1-a],1); ab=np.linalg.lstsq(M,(p-a).T,rcond=None)[0].T
        U[f]=U[s_][0]+ab[:,:1]*(U[s_][1]-U[s_][0])+ab[:,1:]*(U[s_][2]-U[s_][0])
    B[uo:uo+k*24]=U.astype('<f4').tobytes(); print('level',l,'zone',zone.sum(),'borrowed',len(bi))
open(fg,'wb').write(B)
