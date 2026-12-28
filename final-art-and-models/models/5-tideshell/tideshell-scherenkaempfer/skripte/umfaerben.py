"""python umfaerben.py NAME OUTD painted.pkl : new colours on a finished figure without a new export. The place of every texel is looked up on level 0 of the .fig,
colour, roughness, metal and team mask come from the nearest points of the newly painted parts. Shape, normals, shadows in the corners (AO), levels and movements stay.
Then only tideglb / bau.sh has to run again (about 2 minutes). The old textures are kept as *_alt.png."""
import sys,os,pickle,numpy as np,fig2glb as f2
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
Image.MAX_IMAGE_PIXELS=None; NAME,OUT,PK=sys.argv[1:4]; gl=f'{OUT}/{NAME}_glatt.fig'; L,_=f2.read(gl if __import__('os').path.exists(gl) else f'{OUT}/{NAME}.fig',0); F=L['F'].reshape(-1,3); P=L['P']*[1,-1,1]/100; U=L['U'].reshape(-1,3,2)
C=np.asarray(Image.open(f'{OUT}/T_{NAME}_C.png').convert('RGBA')); O=np.asarray(Image.open(f'{OUT}/T_{NAME}_O.png').convert('RGBA')); S=C.shape[0]
import numba as nb
@nb.njit
def place(U,X,S):
    A=np.zeros((S,S,3),np.float32); H=np.zeros((S,S),np.uint8)
    for t in range(len(U)):
        x=U[t,:,0]*S-.5; y=U[t,:,1]*S-.5; d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(d)<1e-9: continue
        for j in range(max(0,int(np.floor(y.min()))),min(S-1,int(np.ceil(y.max())))+1):
            for i in range(max(0,int(np.floor(x.min()))),min(S-1,int(np.ceil(x.max())))+1):
                b=((i-x[0])*(y[2]-y[0])-(x[2]-x[0])*(j-y[0]))/d; c=((x[1]-x[0])*(j-y[0])-(i-x[0])*(y[1]-y[0]))/d; a=1-b-c
                if a>-.02 and b>-.02 and c>-.02: A[j,i]=a*X[t,0]+b*X[t,1]+c*X[t,2]; H[j,i]=1
    return A,H
A,H=place(U.astype(np.float64),P[F].astype(np.float64),S); I=np.flatnonzero(H.ravel()); V=A.reshape(-1,3)[I]; print('texels',len(I))
Q=pickle.load(open(PK,'rb')); full=lambda p,a:np.broadcast_to(np.asarray(a,float).reshape(-1) if np.ndim(a)<2 else a,len(p.v)) if np.ndim(a)<2 else a
v=np.concatenate([p.v for p in Q]).astype(np.float32); D=np.concatenate([np.c_[np.broadcast_to(p.col,p.v.shape),full(p,p.rough),full(p,p.metal),full(p,p.team)] for p in Q]).astype(np.float32); del Q
T=cKDTree(v,balanced_tree=False,compact_nodes=False); R=np.empty((len(I),6),np.float32); R2=np.empty(len(I))
for a in range(0,len(I),2000000): d,j=T.query(V[a:a+2000000],3,workers=-1); w=1/(d+.0004)**2; w/=w.sum(1,keepdims=True); R[a:a+2000000]=(D[j]*w[...,None]).sum(1); R2[a:a+2000000]=d[:,0]
print('distance mm, median and 99 %',np.percentile(R2*1000,[50,99]).round(2)); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
old=np.asarray(C[...,:3]).reshape(-1,3)[I].astype(float)/255; new=np.clip(srgb(R[:,:3]),0,1); print('mean colour old',old.mean(0).round(3),'new',new.mean(0).round(3))
c=C.reshape(-1,4).copy(); o=O.reshape(-1,4).copy(); c[I,:3]=np.rint(new*255); c[I,3]=np.rint(np.clip(R[:,5],0,1)*255); o[I,1]=np.rint(np.clip(R[:,3],0,1)*255); o[I,2]=np.rint(np.clip(R[:,4],0,1)*255); bad=(C.reshape(-1,4)[I,:3].max(1)<10); print('texels the bake had missed',int(bad.sum())); o[I[bad],0]=225; nf=f'{OUT}/T_{NAME}_N.png'; n=np.asarray(Image.open(nf).convert('RGBA')).copy(); n.reshape(-1,4)[I[bad]]=(128,128,255,255); Image.fromarray(n).save(nf); c=c.reshape(C.shape); o=o.reshape(O.shape)
e=distance_transform_edt(H==0,return_distances=False,return_indices=True); c=c[e[0],e[1]]; o=o[e[0],e[1]]
for k,a in(('C',c),('O',o)): f=f'{OUT}/T_{NAME}_{k}.png'; os.replace(f,f[:-4]+'_alt.png'); Image.fromarray(a).save(f)
print('written')
