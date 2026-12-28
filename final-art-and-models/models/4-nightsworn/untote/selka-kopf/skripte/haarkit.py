"""locks and closed surfaces for hair, shared helper"""
import numpy as np; from scipy.interpolate import PchipInterpolator as Pc
un=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9); sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
line=lambda pts:(lambda a,l:Pc(np.r_[0,np.cumsum(l)]/l.sum(),a))(np.array(pts,float),np.linalg.norm(np.diff(np.array(pts,float),axis=0),axis=1))
V=[];F=[];U=[];N=[];PT=[];n0=0;LOD=0;r=np.random.default_rng(4);TEIL=0;VR=(0,1.);Z0=np.zeros(3)
PTS=dict(lang=(26,14,9,6,5),fein=(12,6,4,4,4)); SID=dict(lang=(4,3,3,3,3),fein=(3,)*5); FAT=(1,1.6,2.2,3.0,4.2)
def add(c,n,u,f):
    global n0
    V.append(c);N.append(n);U.append(np.c_[u[:,0],VR[0]+.012+u[:,1]*(VR[1]-VR[0]-.024)]);F.append(f+n0);PT.append(np.full(len(f),TEIL));n0+=len(c)
def lock(path,rad,art='kopf',flat=.55,tip=(.10,.3),mixn=.5,ctr=None,uv=None,up=None,anl=.16):
    k0=len(path); k=min(PTS[art][LOD],k0); ix=np.linspace(0,k0-1,k); i0=np.floor(ix).astype(int).clip(0,k0-2); w=(ix-i0)[:,None]; ip=lambda a:a[i0]*(1-w)+a[i0+1]*w; path=ip(path); sd=SID[art][LOD]; rad=rad*FAT[LOD]; t=un(np.gradient(path,axis=0)); ce=Z0 if ctr is None else ctr; o=un(path-ce) if up is None else ip(up); s=un(np.cross(t,o)); o=np.cross(s,t); q=np.linspace(0,1,k)
    w=rad*(tip[0]+(1-tip[0])*np.clip(q/anl,0,1)**.8)*(tip[1]+(1-tip[1])*np.clip((1-q)/.35,0,1)**.7); a=np.linspace(0,2*np.pi,sd+1); c=path[:,None]+s[:,None]*(np.cos(a)[None,:,None]*w[:,None,None])+o[:,None]*(np.sin(a)[None,:,None]*w[:,None,None]*flat)
    nn=un(s[:,None]*np.cos(a)[None,:,None]*flat+o[:,None]*np.sin(a)[None,:,None]); nn=un(nn*(1-mixn)+o[:,None]*mixn)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; ln,u0=uv if uv else (.92,.04); wv=min(.4,max(.04,rad*.30)); v0=r.uniform(0,1-wv); u=np.stack(np.broadcast_arrays((u0+ln*L/L[-1])[:,None],(v0+wv*np.abs(np.linspace(-1,1,sd+1)))[None]),-1)
    m=sd+1; i=(np.arange(k-1)[:,None]*m+np.arange(sd)[None]).ravel(); f=np.stack([i,i+1,i+m+1,i+m],1); add(c.reshape(-1,3),nn.reshape(-1,3),u.reshape(-1,2),np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]))
def flaeche(g,ctr,u01=(.06,.95),rep=5):
    a,b=g.shape[:2]; n=un(np.cross(np.gradient(g,axis=0),np.gradient(g,axis=1))); n=n*np.where((n*(g-ctr)).sum(-1,keepdims=True)<0,-1,1); u=np.stack(np.broadcast_arrays(np.linspace(*u01,b)[None],(np.abs((np.linspace(0,rep,a)+1)%2-1)*.94+.03)[:,None]),-1); i=(np.arange(a-1)[:,None]*b+np.arange(b-1)[None]).ravel(); f=np.stack([i,i+1,i+b+1,i+b],1); add(g.reshape(-1,3),n.reshape(-1,3),u.reshape(-1,2),np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]))
def bau(l,teile):
    global LOD,n0,r
    LOD=l;n0=0;r=np.random.default_rng(4);[a.clear() for a in(V,F,U,N,PT)]
    for f in teile: f()
    v,f,u,n=map(np.concatenate,(V,F,U,N)); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fl=(fn*n[f].sum(1)).sum(1)<0; f[fl]=f[fl][:,::-1]; return v,f,u,n
