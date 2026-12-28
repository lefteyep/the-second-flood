"""python dehnbild.py out.jpg clip:frac.. ; A: old mantle weights, B: from tuchgew_u.npz ; coloured by stretch"""
import sys,json,pickle,numpy as np,fig2glb as f2,game_u as g; from PIL import Image,ImageDraw; from gemalt_splat import splat; from scipy.spatial import cKDTree
f2.OUT='/root/w/outu'; L,A=f2.read(f2.OUT+'/Urmok.fig',0); C=np.array(f2.C,float); P=L['P']@C.T/100; J=L['J'].astype(int); W=L['W'].astype(float); J=np.where(W>0,J,0); W/=W.sum(1,keepdims=True); F=L['F'].reshape(-1,3); n=len(P); D0=np.zeros((n,30)); [np.add.at(D0,(np.arange(n),J[:,k]),W[:,k]) for k in range(W.shape[1])]
Q=(L['P']/100)*[1,-1,1]; M=pickle.load(open('/tmp/tuch_u.pkl','rb')); d,_=cKDTree(np.concatenate([p.v for p in M])[::2]).query(Q,workers=4); ix=g.R.names.index; al=[ix(x) for x in('armL','armR','capeA','chest')]; m=(d<.006)&(D0[:,al].sum(1)>.999)&((D0[:,al]>0).sum(1)>1); print('mantle points',m.sum())
D1=D0.copy(); w=g.w_mantel(Q[m]); D1[m]=0
for k,v in w.items(): D1[m,ix(k)]=v
b=json.load(open('/root/w/um/bew/out/urmok.json')); BK=np.fromfile('/root/w/um/bew/out/urmok.bin','<f4').reshape(-1,30,3,4).astype(float); S=460; T=[]; E=np.r_[F[:,:2],F[:,1:]]; mf=m[F].all(1)
def bild(D,M,v):
    V=np.einsum('nb,bij->nij',D,M); V=np.einsum('nij,nj->ni',V[...,:3],P)+V[...,3]; v=np.array(v,float); v/=np.linalg.norm(v); r=np.cross([0,1.,0],v); r/=np.linalg.norm(r); u=np.cross(v,r); s=S/3.2; c=np.array([0,1.15,.1]); a0=np.linalg.norm(P[F]-np.roll(P[F],1,1),axis=2).max(1); a1=np.linalg.norm(V[F]-np.roll(V[F],1,1),axis=2).max(1); st=((a1/np.maximum(a0,.004))>3)&mf
    zb=np.full((S,S),-1e9,np.float32); splat(zb,F,S/2+(V-c)@r*s,S/2-(V-c)@u*s,V@v); zc=np.full((S,S),-1e9,np.float32); splat(zc,F[mf],S/2+(V-c)@r*s,S/2-(V-c)@u*s,V@v); hit=zb>-1e8; z=np.where(hit,zb,0)*s; gy,gx=np.gradient(z); q=np.dstack([-gx,gy,np.ones_like(gx)]); q/=np.linalg.norm(q,axis=2,keepdims=True); l=np.where(hit,40+200*np.clip(q@np.array([-.45,.6,.66]),0,1),110); o=np.dstack([l]*3); t=hit&(zc>=zb-1e-4); o[t]*=[1.,.45,.4]; return o.astype('u1'),int(st.sum())
for a in sys.argv[2:]:
    n,f=a.split(':'); c=[c for c in b['clips'] if c['name']==n][0]; M=BK[c['start']+int(round(float(f)*(c['frames']-1)))]; Z=[]
    for D in(D0,D1): i,s=bild(D,M,(.3,.25,1)); j,_=bild(D,M,(-.3,.4,-1)); i=Image.fromarray(np.hstack([i,j])); ImageDraw.Draw(i).text((5,5),f'{a} stretched {s}',fill=(255,255,0)); Z.append(np.array(i))
    T.append(np.hstack(Z))
Image.fromarray(np.vstack(T)).save(sys.argv[1],quality=88)
