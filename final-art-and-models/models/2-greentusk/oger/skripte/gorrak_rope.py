from orc import *
def rope(C,r,bone,name,rg,sides=3):
    n,N=C.shape[:2]; T=nrm(np.gradient(C,axis=1)); q=rg.normal(size=(n,3)); X=nrm(np.cross(T,q[:,None]+0*T)); Y=np.cross(T,X); t=np.linspace(0,1,N); rr=r[:,None]*np.interp(t,[0,.15,.45,.75,1],[.25,1.,.95,.62,.05]); a=np.linspace(0,2*np.pi,sides,endpoint=False)
    W_=C[:,:,None]+X[:,:,None]*(np.cos(a)[None,None,:,None]*rr[:,:,None,None])+Y[:,:,None]*(np.sin(a)[None,None,:,None]*rr[:,:,None,None]*.6); f=grid_f(N,sides,False,True); f=(f[None]+np.arange(n)[:,None,None]*N*sides).reshape(-1,4); tone=np.repeat(rg.uniform(.65,1.45,n),N*sides); tt=np.tile(np.repeat(t,sides),n); p=Part(W_.reshape(-1,3)*K,f,HAIR*1.15,rough=.72,bone=bone,name=name); p.col=p.col*(tone*(.5+.9*tt+1.6*tt**4))[:,None]
    v=p.v; ce=np.repeat(C.reshape(-1,3),sides,0)*K; vol=np.einsum('ij,ij->i',v[f[:,0]]-ce[f[:,0]],np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])).sum(); p.f=p.f if vol>0 else p.f[:,::-1]; return p
