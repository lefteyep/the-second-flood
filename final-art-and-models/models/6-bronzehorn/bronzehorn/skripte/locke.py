"""python3 locke.py in.glb out.glb : curls the cream mane locks of the ox (points only, same triangles, weights and texture places). Neighbouring locks (6 to 7 cm cells) share wave and direction and run together at the tip, so they read as tufts of curled wool."""
import sys,numpy as np,glbsicht as g
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
raw=bytearray(open(sys.argv[1],'rb').read()); G=g.G(sys.argv[1]); j=G.j; m=j['meshes'][0]['primitives'][0]; at=m['attributes']
P0=g.acc(j,G.b,at['POSITION']).astype(float); N0=g.acc(j,G.b,at['NORMAL']); U=g.acc(j,G.b,at['TEXCOORD_0']); U=U/65535. if U.dtype==np.uint16 else U; F=g.acc(j,G.b,m['indices']).reshape(-1,3).astype(int)
print('types',N0.dtype,U.dtype); fN=127. if N0.dtype==np.int8 else 32767. if N0.dtype==np.int16 else 1.; N=N0[:,:3]/fN
n,l=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(P0),len(P0))),directed=False)
x=U*2048; s=(x[:,0]<222)&(x[:,1]>=512)&(x[:,1]<=1272.5); ids=np.unique(l[s]); assert (np.bincount(l,minlength=n)[ids]==15).all(); k=np.flatnonzero(np.isin(l,ids)); k=k[np.argsort(l[k],kind='stable')].reshape(-1,15)  # 7 pairs + tip
Q=P0[k]; D=N[k]; pr=np.array([[0,1],[3,2],[5,4],[7,6],[9,8],[11,10],[13,12],[14,14]]); C=Q[:,pr].mean(2); half=(Q[:,pr[:,1]]-Q[:,pr[:,0]])/2; nm=D[:,pr].mean(2)
t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=1),axis=2).mean(0))]; t/=t[-1]; L=np.linalg.norm(np.diff(C,axis=1),axis=2).sum(1); print('locks',len(k),'length',np.percentile(L,[5,50,95]).round(3))
rg=np.random.default_rng(5); ZELL,AMP,W,SAM=.09,.043,1.2,.38
z=np.floor((C[:,0]+rg.uniform(-.018,.018,(len(k),3)))/ZELL).astype(int); _,c=np.unique(z,axis=0,return_inverse=True); c=c.ravel(); nc=c.max()+1; cnt=np.bincount(c,minlength=nc); print('tufts',nc,'locks each',cnt.mean().round(1))
M=np.stack([np.stack([np.bincount(c,C[:,a,b],nc)/cnt for b in range(3)],1) for a in range(8)],1)
q0=M[c,2]*.6+C[:,2]*.4; ph=2.6*np.sin(q0@[9,5,4]+1)+2.2*np.sin(q0@[-6,8,11])+1.4*np.sin(q0@[17,-13,9]+2)+rg.normal(0,.35,len(k)); sg=np.ones(len(k)); am=AMP*np.clip((L/.36)**1.6,.15,1.15)*rg.uniform(.8,1.25,nc)[c]
tan=np.gradient(C,axis=1); tan/=np.linalg.norm(tan,axis=2,keepdims=True)+1e-9; nn=nm-(nm*tan).sum(2,keepdims=True)*tan; nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9; sd=np.cross(tan,nn)
ramp=np.clip(t*3.2,0,1)[None]; a=ph[:,None]+6.283*W*t[None]**.9*sg[:,None]; o1=np.sin(a)-np.sin(ph)[:,None]*(1-ramp); o2=(.5*np.cos(a)+.2)*(1-.6*ramp*t[None])
C2=C+(SAM*np.clip((t-.2)/.8,0,1)**1.2)[None,:,None]*(M[c]-C)*np.array(1.)+(am[:,None]*ramp)[...,None]*(o1[...,None]*sd+o2[...,None]*nn)
t2=np.gradient(C2,axis=1); t2/=np.linalg.norm(t2,axis=2,keepdims=True)+1e-9
hw=np.linalg.norm(half,axis=2,keepdims=True); h2=half-(half*t2).sum(2,keepdims=True)*t2; s2=np.cross(t2,nn); vz=np.sign((h2[:,1:7]*s2[:,1:7]).sum(2)); print('ribbon side',(vz>0).mean().round(2),'on edge',(np.abs((h2*s2).sum(2)/(np.linalg.norm(h2,axis=2)*np.linalg.norm(s2,axis=2)+1e-9))[:,1:7]<.5).mean().round(2)); s2*=np.sign(vz.sum()); s2/=np.linalg.norm(s2,axis=2,keepdims=True)+1e-9; h2=.3*h2/(np.linalg.norm(h2,axis=2,keepdims=True)+1e-9)+.7*s2; h2*=hw/(np.linalg.norm(h2,axis=2,keepdims=True)+1e-9); h2*=(.78*np.r_[1.1,1.1,1.1,1.15,1.15,1.1,.9,0])[None,:,None]
n2=nn-.55*(nn*t2).sum(2,keepdims=True)*t2+.25*np.sin(a)[...,None]*sd; n2/=np.linalg.norm(n2,axis=2,keepdims=True)
R=P0.copy(); RN=N.copy()
for r,(p,q) in enumerate(pr): R[k[:,p]]=C2[:,r]-h2[:,r]; R[k[:,q]]=C2[:,r]+h2[:,r]; RN[k[:,p]]=RN[k[:,q]]=n2[:,r]
print('moved cm',np.percentile(np.linalg.norm(R-P0,axis=1)[k]*100,[50,95,100]).round(1))
off=len(raw)-len(G.b) if raw[len(raw)-len(G.b):]==bytes(G.b) else raw.find(bytes(G.b[:4096]))
def put(ai,z):
    A=j['accessors'][ai]; v=j['bufferViews'][A['bufferView']]; assert not v.get('byteStride') or v['byteStride']==z.dtype.itemsize*z.shape[1]; o=off+v.get('byteOffset',0)+A.get('byteOffset',0); b=z.tobytes(); raw[o:o+len(b)]=b
put(at['POSITION'],R.astype('<f4')); NN=N0.copy(); NN[:,:3]=np.round(RN*fN) if fN>1 else RN; put(at['NORMAL'],NN); open(sys.argv[2],'wb').write(raw)
