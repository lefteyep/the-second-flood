"""Wool: guides grow from the skin, fall with gravity, slide over the body, then become ribbons with split tips."""
from base import *
def grow(V,P,Nn,D,L,K,rg,lift=.35,grav=.25,off=.03,curl=0.,wave=.1,layer=1.,phase=None):
    """guides n x K x 3. L length per root, off how far above the skin the tip rides"""
    n=len(P); b=lambda x:np.broadcast_to(np.asarray(x,float),(n,)).copy(); L,lift,grav,off,curl,wave=map(b,(L,lift,grav,off,curl,wave)); ds=(L/(K-1))[:,None]; d=nrm(D+Nn*lift[:,None]); G=np.zeros((n,K,3)); G[:,0]=P-Nn*.008; p=G[:,0].copy(); h=off*rg.uniform(.35,1.25,n)*layer
    for i in range(1,K):
        t=i/(K-1); d=nrm(d+np.array([0,0,-1.])*(grav*rg.uniform(.7,1.3,n)*(1.6/K*6))[:,None]); q=p+d*ds; s=V.at(q); w=h*np.sin(min(t*1.9,1.)*np.pi/2)
        m=(s<w); g=V.grad(q); q=q+g*(np.clip(w-s,0,.05)*m)[:,None]; far=(s>w*2.4+.02)&(grav>.0); q=q-g*(np.clip(s-w*2.4,0,.6*ds[:,0])*far*.45)[:,None]; d=nrm(.45*d+.55*nrm(q-p)); p=p+nrm(q-p)*ds; G[:,i]=p
    if curl.any():
        T=nrm(np.gradient(G,axis=1)); s=nrm(np.cross(T,Nn[:,None])); u=np.cross(s,T); t=np.linspace(0,1,K); ph=(rg.uniform(0,6.28,n) if phase is None else phase+rg.normal(0,.45,n))[:,None]; a=(curl[:,None]*t**.7); k=(2*np.pi*L/wave)[:,None]*t*rg.uniform(*((.8,1.25) if phase is None else (.93,1.08)),n)[:,None]; G=G+s*(a*np.sin(k+ph))[...,None]+u*(a*.8*np.cos(k+ph)+a*.8)[...,None]*1.
    return G
def layback(G,U,names=('mane','body','crest')):
    """locks that stand off or sink in are laid back onto the coat"""
    for g in G:
        if g['n'] not in names: continue
        Q=g['G']; n,K,_=Q.shape; cap=np.linspace(.012,.085,K)[None]; flo=np.linspace(-.004,.034,K)[None]*(1+.6*np.sin(np.arange(n)))[:,None]
        for _i in range(5):
            p=Q.reshape(-1,3); s=U.at(p).reshape(n,K); d=np.maximum(s-cap,0)-np.maximum(flo-s,0); Q=Q-(U.grad(p).reshape(n,K,3))*(d*.9)[...,None]
        g['G']=Q
def cutshort(g,bad):
    """locks that would cross something are cut short, hopeless ones dropped"""
    n,K=bad.shape; first=np.where(bad.any(1),bad.argmax(1),K); cut=(first<K)&(first>=K*.2); tq=np.linspace(0,1,K)[None]*np.where(cut,first-1,K-1)[:,None]; ia=np.minimum(tq.astype(int),K-2); fr=(tq-ia)[...,None]; ar=np.arange(n)[:,None]; g['G']=g['G'][ar,ia]*(1-fr)+g['G'][ar,ia+1]*fr; ok=~((first<K)&~cut)
    for k in ('G','N','w','col'): g[k]=g[k][ok]
def ribbons(G,Nn,wid,rg,col,prongs=3,across=2,vary=.35,puff=.35,taper=.75,u0=None):
    """guides -> ribbons. col = strip column per guide. returns v,f,uv,normal,guide index"""
    n,K,_=G.shape; T=nrm(np.gradient(G,axis=1)); s=nrm(np.cross(T,Nn[:,None])+1e-6); up=np.cross(s,T); up*=np.sign((up*Nn[:,None]).sum(-1,keepdims=True)+1e-9); s=np.cross(T,up); t=np.linspace(0,1,K); wid=np.broadcast_to(wid,(n,)); X=np.linspace(-1,1,across+1); R=[]
    for j in range(prongs):
        c=(j-(prongs-1)/2)/max(prongs/2,.5)*.62 if prongs>1 else 0; le=1-vary*rg.random(n) if prongs>1 else np.ones(n); tt=t[None]*le[:,None]; ii=tt*(K-1); a=np.minimum(ii.astype(int),K-2); fr=(ii-a)[...,None]; pick=lambda Q:np.take_along_axis(Q,a[...,None],1)*(1-fr)+np.take_along_axis(Q,(a+1)[...,None],1)*fr
        g,ss,uu=pick(G),pick(s),pick(up); sp=c*(.55+.9*t**1.6)*(1+rg.uniform(-.3,.5,n))[:,None]; hw=wid[:,None]*.5; w=hw*(1/prongs**.55)*np.clip(.55+1.6*t,0,1)*(1-t**3.2)**taper; w=np.where(t==1,hw*.03,w); g=g+ss*(sp*hw)[...,None]+uu*(rg.uniform(-.25,.35,n)[:,None]*hw*t)[...,None]
        v=g[:,:,None]+ss[:,:,None]*(w[...,None]*X)[...,None]+uu[:,:,None]*(w[...,None]*puff*(1-X**2))[...,None]
        U=(col[:,None,None]+np.clip(.5+c*.42+X[None,None]*(.5/prongs)*(.35+.65*np.sqrt(np.clip(w/(hw/prongs**.55+1e-9),0,1)))[...,None],.03,.97))/16; Vv=1-np.broadcast_to((.004+.99*t)[None,:,None],U.shape); N_=nrm(uu[:,:,None]+ss[:,:,None]*(X*.75)[None,None,:,None]); R.append((v,U,Vv,N_))
    m=across+1; base=np.arange(n*prongs)[:,None]*K*m; i,j=np.meshgrid(np.arange(K-1),np.arange(across),indexing='ij'); a=(i*m+j).ravel(); q=np.r_[np.c_[a,a+1,a+m+1],np.c_[a,a+m+1,a+m]]; f=(base[:,:,None]+q[None]).reshape(-1,3); v=np.concatenate([r[0] for r in R]).reshape(-1,3); uv=np.c_[np.concatenate([r[1] for r in R]).ravel(),np.concatenate([r[2] for r in R]).ravel()]; N_=np.concatenate([r[3] for r in R]).reshape(-1,3)
    c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); bad=(c*N_[f[:,0]]).sum(1)<0; f[bad]=f[bad][:,::-1]; return v,f,uv,N_,np.repeat(np.tile(np.arange(n),prongs),K*m)
