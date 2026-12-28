"""Puts the fur locks (and cloth fringe) onto the baked solid mesh: whole-lock weights, body normals kept, colours from a palette strip at the foot of the texture."""
import os,numpy as np,rauk,game_rauk as g
from sdr import K
from PIL import Image
ST=.0625                                          # share of the texture for the palette strip
LEV={0:(46000,1.1,4),1:(6400,1.65,4),2:(2300,2.2,4),3:(1000,2.9,3),4:(330,4.2,3)}      # locks, width factor, rows
NB=128; NF=10
_d=None
def data():
    global _d
    if _d is not None: return _d
    P=[p for p in rauk.load(['fur','scarf']) if p.name in g.LOCK]; X=[];N=[];W=[];C=[];B=[]; Fc=[]
    for p in P: n=len(p.v)//18; X.append(p.v.reshape(n,6,3,3)); N.append(p.nn.reshape(n,6,3,3)); W.append(g.locks_w(p).reshape(n,18,-1)[:,0]); C.append(p.col.reshape(n,6,3,3)); B.append(np.full(n,p.name=='fringe')); Fc.append(np.full(n,p.name=='mane' and p.col is not None and np.median(np.linalg.norm(p.v.reshape(n,6,3,3)[:,-1,1]-p.v.reshape(n,6,3,3)[:,0,1],axis=1))/K<10))
    X,N,W,C,B=[np.concatenate(a) for a in(X,N,W,C,B)]; W=W/np.maximum(W.sum(1,keepdims=True),1e-9); l=C.mean((1,2,3)); b=np.zeros(len(X),int)
    for m,lo,hi in((~B,0,NB-NF),(B,NB-NF,NB)): o=np.argsort(np.argsort(l[m])); b[m]=lo+o*(hi-lo)//max(m.sum(),1)
    pal=np.stack([C[b==i].mean(0) if (b==i).any() else np.zeros((6,3,3)) for i in range(NB)]); L=np.linalg.norm(X[:,-1,1]-X[:,0,1],axis=1)/K; pr=np.clip(L/18,.06,1.3)*np.where(B,.8,1); Fc=np.concatenate(Fc); ky=np.random.default_rng(4).random(len(X))**(1/np.where(Fc,.45,pr)); o=np.argsort(-ky); near=o[~Fc[o]][:LEV[1][0]]; rest=o[~np.isin(o,near)]; o=np.r_[near,rest]; print('short face locks',Fc.sum(),'in the full model',Fc[o[:LEV[0][0]]].sum());      # the short coat of the face only counts in the full model
    _d=dict(X=X[o],N=N[o],W=W[o],b=b[o],pal=pal,B=B[o]); print('locks',len(X)); return _d
GAME=os.environ.get('GAME')
def grade(c,o):      # the game's sun is brighter than the studio: fur and leather a little darker and greyer, bare metal clearly darker
    c=c.astype(float); m=(o[...,2:3]/255.); t=c[...,3:4]/255.; g_=c[...,:3].mean(-1,keepdims=True); q=c[...,:3]*(1-.18)+g_*.18; ivory=np.clip((g_-105)/40,0,1); k=(.86*(1-m)+.8*m); k=k+(1-k)*np.maximum(t,ivory); c[...,:3]=q*k*(1-t)+c[...,:3]*t; return np.clip(c,0,255).astype(np.uint8)
def atlas(path,k):
    im=atlas_(path,k)
    if GAME and k=='C': o=np.asarray(atlas_(path.replace('_C.','_O.'),'O')); im=Image.fromarray(grade(np.asarray(im),o),'RGBA')
    return im
def atlas_(path,k):
    im=Image.open(path).convert('RGBA'); s=im.size[0]; h=int(round(s*ST)); d=data(); ch=[np.asarray(c.resize((s,s-h),Image.LANCZOS)) for c in im.split()]; top=np.dstack(ch); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055)
    t=np.clip((np.arange(h)-h*.04)/(h*.92),0,1)*5; i=np.minimum(t.astype(int),4); f=(t-i)[None,:,None,None]; col=d['pal'][:,i]*(1-f)+d['pal'][:,i+1]*f; u=(np.arange(s)*NB/s); bk=u.astype(int).clip(0,NB-1); x=np.clip(((u-bk)-.15)/.70,0,1)*2; a=np.minimum(x.astype(int),1); w=(x-a)[None,:,None]; J=np.arange(h)[:,None]; c=col[bk[None],J,a[None]]*(1-w)+col[bk[None],J,a[None]+1]*w; te=(bk>=NB-NF)[None]*np.ones((h,1))
    if k=='C': b=np.dstack([srgb(np.clip(c,0,1)),te])
    elif k=='O': b=np.dstack([np.broadcast_to(np.interp(t/5,[0,.35,1],[.45,.85,1.])[:,None],(h,s)),np.full((h,s),.82),np.zeros((h,s)),np.zeros((h,s))])
    else: b=np.dstack([np.full((h,s),.5),np.full((h,s),.5),np.ones((h,s)),np.ones((h,s))])
    return Image.fromarray(np.r_[top,(np.clip(b,0,1)*255+.5).astype(np.uint8)],'RGBA')
def join(L,lv):
    L=dict(L,F=L['F'].reshape(-1,3)); d=data(); n,wf,rows=LEV[lv]; n=min(n,len(d['X'])); ri=[0,2,3,5] if rows==4 else [0,3,5]; X=d['X'][:n][:,ri]; N=d['N'][:n][:,ri]; c=X[:,:,1:2]; w=wf*np.where(d['B'][:n],min(1.6,wf),wf)[:,None,None,None]/wf; X=c+(X-c)*w; X=X*100*[1,-1,1]; N=N*[1,-1,1]      # Unreal axes, cm, as in the .fig
    R=rows-1; V=np.concatenate([X[:,:R].reshape(n,-1,3),X[:,R,1:2]],1); Nn=np.concatenate([N[:,:R].reshape(n,-1,3),N[:,R,1:2]],1); m=V.shape[1]; F=[]
    for r in range(R-1):
        for q in(0,1): a=r*3+q; F+=[(a,a+1,a+4),(a,a+4,a+3)]
    a=(R-1)*3; F+=[(a,a+1,m-1),(a+1,a+2,m-1)]; F=np.array(F); tv=np.array(ri)/5.; uu=np.array([.15,.5,.85]); U=np.r_[np.stack([np.tile(uu,R),np.repeat(tv[:R],3)],-1),[[.5,1.]]]
    # faces look the way their body normal looks
    p=V[:,F]; fn=np.cross(p[:,:,1]-p[:,:,0],p[:,:,2]-p[:,:,0]); s=np.sign((fn*Nn[:,F].mean(2)).sum((1,2))); q=L['P'][L['F']]; so=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); sg=np.sign((so*L['N'].reshape(-1,3,3).sum(1)).sum()); FF=np.broadcast_to(F,(n,*F.shape)).copy(); fl=s!=sg; FF[fl]=FF[fl][:,:,::-1]
    ix=np.arange(n)[:,None,None]; UV=np.stack([(d['b'][:n][:,None,None]+U[FF][...,0])/NB,1-ST+ST*(.04+.92*U[FF][...,1])],-1); NL=Nn[ix[...,None] if False else np.arange(n)[:,None,None],FF]; o=len(L['P']); W=d['W'][:n]; top=np.argsort(-W,1)[:,:3]; ww=np.take_along_axis(W,top,1); ww/=ww.sum(1,keepdims=True); U0=L['U']*[1,1-ST]
    return dict(P=np.r_[L['P'],V.reshape(-1,3)],J=np.r_[L['J'],np.repeat(top,m,0)],W=np.r_[L['W'],np.repeat(ww,m,0)],F=np.r_[L['F'],(FF+ix*m+o).reshape(-1,3)],U=np.r_[U0,UV.reshape(-1,2)],N=np.r_[L['N'],NL.reshape(-1,3)],H=np.r_[np.zeros(len(L['F'])*3,bool),np.ones(FF.size,bool)])
