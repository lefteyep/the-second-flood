"""solid hair locks: fine version (many points, streaks) and light version (few triangles) of the same lock"""
from fell import *
def locken(R,N,D,L,W,col,bone,name='mane',seed=0,fine=True,bend=.10,flat=.42,rows=None,sides=None,droop=.10):
    """R roots, N normals, D growth direction, L length, W half width (all px), col per lock (n,3)"""
    n=len(R); rg=np.random.default_rng(seed); r_=rows or(13 if fine else 6); s_=sides or(15 if fine else 5); t=np.linspace(0,1,r_); D=nrm(D); N=nrm(N-D*(N*D).sum(1,keepdims=True)); S=np.cross(D,N); L=np.broadcast_to(L,(n,)); W=np.broadcast_to(W,(n,)); tw=rg.normal(0,bend,n); sd=rg.uniform(0,99,n)
    C=R[:,None]+D[:,None]*(L[:,None]*t)[...,None]-N[:,None]*(L[:,None]*droop*t**2)[...,None]+S[:,None]*((L*tw)[:,None]*t**2)[...,None]; w=W[:,None]*np.interp(t,[0,.18,.45,.75,1],[.72,1.,.86,.48,.02]); a=np.linspace(0,2*np.pi,s_,endpoint=False)+.3
    X=S[:,None,None]*np.cos(a)[None,None,:,None]+N[:,None,None]*(np.sin(a)*flat)[None,None,:,None]; k=1.
    A_=np.broadcast_to(a[None,None],(n,r_,s_)); T_=np.broadcast_to(t[None,:,None],A_.shape); q=np.stack([np.cos(A_)*2.6+sd[:,None,None],np.sin(A_)*2.6,T_*1.1],-1).reshape(-1,3); st=(noise(q,1.1,seed+3)*.7+noise(q*[1,1,.6],2.6,seed+4)*.55).reshape(A_.shape) if fine else 0*A_
    k=1+.30*st*(1-T_*.3) if fine else 1.06+0*st; V_=C[:,:,None]+X*(w[:,:,None]*k)[...,None]; f=grid_f(r_,s_,False,True); f=(f[None]+np.arange(n)[:,None,None]*r_*s_).reshape(-1,4)
    c=np.repeat(col,r_*s_,0).reshape(n,r_,s_,3)*((.62+.5*T_)*(1+.6*st)*rg.uniform(.8,1.2,n)[:,None,None])[...,None]; p=Part(V_.reshape(-1,3)*K,f,np.clip(c.reshape(-1,3),.003,1),rough=.82,bone=bone,name=name)
    g=p.v[f]; nn=np.cross(g[:,1]-g[:,0],g[:,2]-g[:,0]); s=((g[:,0]-np.repeat(C[:,:-1].reshape(-1,3),s_,0)*K)*nn).sum(); p.f=f if s>0 else f[:,::-1]; return p
def aus_haaren(p,sel,n,W,longer,seed,rows=18):
    """pick n hairs of a strands() part inside sel(root) and turn each into the axis of a lock: returns R,N,D,L,col"""
    v=p.v.reshape(-1,rows,3)/K; a=v[:,:3].mean(1); m=v[:,9:12].mean(1); e=v[:,-3:].mean(1); ok=np.flatnonzero(sel(a)); rg=np.random.default_rng(seed); pick=[]; 
    if not len(ok): raise SystemExit('no hairs there')
    ok=rg.permutation(ok)[:14*n]; t=cKDTree(a[ok]); used=np.zeros(len(ok),bool); gap=.9*np.sqrt(len(ok))      # even spacing
    lo,hi=0.5,40.
    for _ in range(14):
        g=(lo+hi)/2; used[:]=False; pick=[]
        nb=t.query_ball_point(a[ok],g)
        for i in range(len(ok)):
            if not used[i]: pick.append(i); used[nb[i]]=True
        lo,hi=(g,hi) if len(pick)>n else(lo,g)
    k=ok[pick]; D=e[k]-a[k]; L=np.linalg.norm(D,axis=1); bow=nrm(m[k]-(a[k]+e[k])/2+1e-6); c=p.col.reshape(-1,rows,3)[k,6:12].mean(1); return a[k],bow,D,L*longer,c
