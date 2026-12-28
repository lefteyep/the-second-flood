"""paints dense curled wool onto the base coat of a finished figure: the full model's curls are laid flat on the surface and drawn into colour, shade and relief (no new bake)"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def raster(P,N,U,size):
    """texel -> triangle, place, normal"""
    n=len(U); X=np.full((size,size,3),np.nan,np.float32); M=np.zeros((size,size,3),np.float32); q=U*size-.5
    lo=np.floor(q.min(1)).astype(int); hi=np.ceil(q.max(1)).astype(int); w=(hi-lo+1).max(1)
    for s in np.unique(np.ceil(np.log2(np.maximum(w,2)))).astype(int):
        r=2**s; I=np.nonzero(np.ceil(np.log2(np.maximum(w,2)))==s)[0]
        for a in range(0,len(I),max(1,int(3e6/r/r))):
            i=I[a:a+max(1,int(3e6/r/r))]; gy,gx=np.mgrid[0:r,0:r]; x=lo[i,0][:,None]+gx.ravel(); y=lo[i,1][:,None]+gy.ravel(); A,B,C=q[i,0],q[i,1],q[i,2]; D=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1]); D=np.where(np.abs(D)<1e-9,1e-9,D)[:,None]
            b=((x-A[:,:1])*(C[:,1:]-A[:,1:])-(C[:,:1]-A[:,:1])*(y-A[:,1:]))/D; c=((B[:,:1]-A[:,:1])*(y-A[:,1:])-(x-A[:,:1])*(B[:,1:]-A[:,1:]))/D; e=.75/np.sqrt(np.abs(D)); k=(b>-e)&(c>-e)&(b+c<1+e)&(x>=0)&(y>=0)&(x<size)&(y<size); t,p=np.nonzero(k); j=i[t]; b=b[t,p][:,None]; c=c[t,p][:,None]; a_=1-b-c; X[y[t,p],x[t,p]]=a_*P[j,0]+b*P[j,1]+c*P[j,2]; M[y[t,p],x[t,p]]=a_*N[j,0]+b*N[j,1]+c*N[j,2]
    return X,M
def dreck(p):
    if not SCHMUTZ: return 1.
    from bk import noise
    q=p.astype(float)/.00243; d=np.clip(.35+.9*noise(q,.022,71)+.5*noise(q,.07,72),0,1)[:,None]*SCHMUTZ; return 1-d*np.array([.42,.52,.62])
GRUND=.76      # the coat stays a little darker than the curls on it, or the wool turns into a smooth pale ball in the game sun
SCHMUTZ=0.     # 0 to 1: brown dirt in soft patches
def male(tri,nor,uv,fur,rest,locks,c,o,nn,col,size,r=.0030,k=14,seed=3):
    """tri,nor,uv: solid triangles in model metres; fur/rest: points of the wool base and of everything else; locks: (centres n,m,3)"""
    m=tri.mean(1); isf=cKDTree(fur).query(m)[0]<cKDTree(rest).query(m)[0]-.0008; isf&=cKDTree(fur).query(tri.reshape(-1,3))[0].reshape(-1,3).max(1)<.008      # cloth triangles that only touch the trim stay cloth
    X,M=raster(tri[isf],nor[isf],uv[isf],size); my,mx=np.nonzero(np.isfinite(X[...,0])); p=X[my,mx]; n=nrm(M[my,mx]); rg=np.random.default_rng(seed)
    # curls laid flat onto the coat: samples every 2 mm
    L=np.linalg.norm(np.diff(locks,axis=1),axis=-1).sum(1); ns=int(np.clip(np.percentile(L,80)/.0022,8,60)); t=np.linspace(0,1,ns); s=t*(locks.shape[1]-1); i=np.minimum(s.astype(int),locks.shape[1]-2); f=(s-i)[None,:,None]; Q=locks[:,i]*(1-f)+locks[:,i+1]*f; id_=np.repeat(np.arange(len(Q)),ns); tt=np.tile(t,len(Q)); Q=Q.reshape(-1,3)
    B=cKDTree(fur); d,j=B.query(Q,workers=-1); lay=rg.uniform(0,1,len(locks)); mid=locks[:,0]; ce=mid[rg.choice(len(mid),max(8,len(mid)//45),replace=False)]; tu=cKDTree(ce).query(mid)[1]; ton=np.exp(rg.normal(0,.12,len(locks))+rg.normal(0,.24,len(ce))[tu]); lay=.55*rg.uniform(0,1,len(ce))[tu]+.45*lay; d2,j2=cKDTree(p).query(Q,workers=-1); nj=n[j2]; dq=Q-p[j2]; Q0=Q-nj*(dq*nj).sum(1,keepdims=True); ok=np.linalg.norm(Q0-p[j2],axis=1)<.006
    Q0=Q0[ok]; id_=id_[ok]; tt=tt[ok]; T=cKDTree(Q0); D,J=T.query(p,k=k,distance_upper_bound=r,workers=-1); miss=~np.isfinite(D); J=np.where(miss,0,J); rr=r*(1-.45*tt[J]); prof=np.sqrt(np.clip(1-(D/rr)**2,0,1)); prof[miss]=0
    pr=lay[id_[J]]*.75+.35*tt[J]+.35*prof; pr[prof<=0]=-1; b=pr.argmax(1); a=np.arange(len(p)); hit=pr[a,b]>0; J=J[a,b]; prof=prof[a,b]; h=np.where(hit,pr[a,b]+.25*prof,0.); sh=np.where(hit,(.55+.70*tt[J]**.8)*(.30+.85*prof)*ton[id_[J]]*(.80+.28*lay[id_[J]]),.36)
    Hh=np.zeros((size,size),np.float32); Hh[my,mx]=h; S=np.zeros((size,size),np.float32); S[my,mx]=sh; F_=np.zeros((size,size,3),np.float32); F_[my,mx]=np.asarray(col)[id_[J]]*dreck(p); mask=np.zeros((size,size),bool); mask[my,mx]=True
    e=distance_transform_edt(~mask,return_indices=True); near=(e[0]<4); fill=lambda a:a[e[1][0],e[1][1]]; Hh=fill(Hh); S=fill(S); F_=fill(F_); mm=mask|near
    g=lambda a:gaussian_filter(a,.45); Hs=g(Hh); gx=np.gradient(Hs,axis=1)*3.4; gy=np.gradient(Hs,axis=0)*3.4; q=nrm(np.stack([-gx,gy,np.ones_like(gx)],-1)); tex=float(np.median(np.linalg.norm(np.diff(X,axis=1),axis=-1)[np.isfinite(np.diff(X,axis=1)[...,0])]))
    srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055); S_=g(S)[...,None]; C=np.clip(GRUND*F_*S_*np.clip(S_,.25,1)**np.array([.10,.20,.32]),0,1); c=c.copy();o=o.copy();nn=nn.copy(); c[:size][mm,:3]=(srgb(C)[mm]*255).astype(np.uint8); c[:size][mm,3]=0; ao=o[:size][...,0]/255.; o[:size][mm]=np.stack([np.clip((.55+.45*ao)*(.62+.38*np.clip(S*1.1,0,1)),0,1)*255,np.full_like(S,.84*255),0*S],-1)[mm].astype(np.uint8); nn[:size][mm]=((q*.5+.5)*255)[mm].astype(np.uint8)
    print(f'  wool: {mask.sum()} texels, {tex*1000:.1f} mm each, covered {hit.mean():.2f}, {len(locks)} curls'); return c,o,nn
def bernstein(tri,nor,uv,stones,rest,c,o,glow,size):
    """amber that looks lit from within: honey-bright core, deep red-brown rim, cloudy veins, small flecks; the glow follows the core. stones: list of point clouds"""
    from bk import noise
    m=tri.mean(1); allp=np.concatenate(stones); num=np.repeat(np.arange(len(stones)),[len(s) for s in stones]); T=cKDTree(allp); d,j=T.query(m); dr=cKDTree(rest).query(m)[0]; big=np.array([np.ptp(s,axis=0).max() for s in stones]); kl=big[num[j]]<.046; isa=(d<dr)&(d<np.where(kl,.22,.035)*big[num[j]]+.0025)&(T.query(tri.reshape(-1,3))[0].reshape(-1,3).max(1)<np.where(kl,.16,.05)*big[num[j]]+.0035); R=cKDTree(rest); X,M=raster(tri[isa],nor[isa],uv[isa],size); my,mx=np.nonzero(np.isfinite(X[...,0])); p=X[my,mx].astype(float); n=nrm(M[my,mx].astype(float)); w=num[T.query(p)[1]]
    f=np.zeros(len(p))
    for i,s in enumerate(stones):
        k=w==i
        if not k.any(): continue
        ce=(s.min(0)+s.max(0))/2; e=np.maximum(np.ptp(s,axis=0)/2,1e-4); q=(p[k]-ce)/e; out=nrm(ce-R.data[R.query(ce,k=150)[1]].mean(0)); nk=n[k]; dv=ce-R.data[R.query(ce,k=150)[1]].mean(0); ax=np.eye(3)[np.argmin(e)]; frei=np.linalg.norm(dv)<.45*e.max(); fa=np.abs(nk@ax) if frei else np.clip(nk@out,0,1)
        if e[2]>1.35*max(e[0],e[1]): t=q[:,2]; f[k]=np.clip(1.08-((t+.28)/.78)**2,0,1)*(.48+.52*np.clip(nk@out,0,1)**.8)      # hanging drop: the belly shines, cap and tip stay dark
        else: f[k]=np.clip(1.10*fa**1.15-.22*np.clip(q[:,2],-1,1)*(1-fa)-.04,0,1)      # set stone: bright centre, dark towards the setting
    r=1/np.maximum(big[w],1e-3); v=noise(p/.00243,.05,41)+.6*noise(p/.00243,.12,42); f=np.clip(f*(1+.30*v)-.05*np.abs(v),0,1); fl=np.clip((noise(p/.00243,.35,43)-.55)*3,0,1)*.35
    A3=np.array([[.085,.014,.002],[.42,.085,.006],[.86,.30,.022],[1.,.47,.055]]); C=np.stack([np.interp(f,[0,.30,.68,1],A3[:,i]) for i in range(3)],-1)*(1-fl)[:,None]; g=np.interp(f,[0,.30,.68,1],[.02,.12,.40,.62])*(1-fl)
    srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055); mask=np.zeros((size,size),bool); mask[my,mx]=True; e_=distance_transform_edt(~mask,return_indices=True); near=e_[0]<3; I=np.zeros((size,size,4),np.float32); I[my,mx]=np.c_[srgb(np.clip(C,0,1)),g]; I=I[e_[1][0],e_[1][1]]
    c=c.copy();o=o.copy();glow=glow.copy(); bad=(glow>8)&~near; gi=distance_transform_edt(bad|near,return_distances=False,return_indices=True); c[:size][bad]=c[:size][gi[0],gi[1]][bad]; o[:size][bad]=o[:size][gi[0],gi[1]][bad]; glow[bad]=0; c[:size][near]=np.c_[I[near][:,:3]*255,np.zeros(near.sum())].astype(np.uint8); o[:size][near]=(230,28,0); glow[near]=(I[near][:,3]*255).astype(np.uint8); print(f'  amber: {len(stones)} stones, {mask.sum()} texels'); return c,o,glow
