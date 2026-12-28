"""Shared building blocks of the upright Dunefang figures: fur, leather, bandages, cloth, tusks, chains. Units: sheet pixels (sd.K metres each)."""
from sd import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
V=float(os.environ.get('V','1.6'))
GOLD=np.array([.30]*3)            # team cloth is grey, the game colours it
LEA=hexc('#41291d'); LEA2=hexc('#59341a'); LINEN=hexc('#8d6c48'); IVORY=hexc('#c9a873'); RUST=hexc('#5a3523'); DARK=hexc('#2e2622'); CLAWC=hexc('#1d1a1a'); CORD=hexc('#5a2217')
def falte(c):
    """soft cloth fold: broad rounded crest, one steeper side"""
    c=np.asarray(c)*np.pi; return np.sin(c+.45*np.sin(c))*.8+.2*np.sin(2*c+.9)
def lerp1(a,b,t): return a+(b-a)*np.asarray(t)[...,None]
def ball(c,r,bone,col,name,n=10,metal=0.,rough=.6,sq=(1,1,1)):
    a,b=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3)
    return Part((np.asarray(c)+D*r*A(*sq))*K,grid_f(n,2*n,False,True),col,metal=metal,rough=rough,bone=bone,name=name).orient()
def worley(P,cell,seed=0,fill=.75):
    """distance to the nearest of randomly placed spots, minus its own radius (cell units); <0 inside a spot"""
    q=P/cell; i=np.floor(q).astype(int); best=np.full(len(P),9.)
    def h(ix,k): v=np.sin((ix@A(127.1,311.7,74.7))+seed*13.7+k*57.31)*43758.5453; return v-np.floor(v)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                c=i+np.array([dx,dy,dz]); o=np.stack([h(c,k) for k in(1,2,3)],-1); r=.20+.20*h(c,4); r=np.where(h(c,5)<fill,r,-9); best=np.minimum(best,np.linalg.norm((c+.15+.7*o-q),axis=1)-r)
    return best
# ---------- fur
def strands(R,N,T,L,r,lift,bone,name,col,seed=0,sides=3,seg=5,root=.45,tip=1.35,curl=.10,rough=.8,wmin=.55):
    """R roots, N surface normals, T direction of growth, L length, lift = how far tips stand off (share of L), col per strand"""
    n=len(R); rg=np.random.default_rng(seed); t=np.linspace(0,1,seg+1)[None,:,None]; T=nrm(T-N*(T*N).sum(1,keepdims=True)*(1-0)); L=np.broadcast_to(L,(n,))[:,None,None]; lift=np.broadcast_to(lift,(n,))[:,None,None]
    side=np.cross(N,T); w=rg.normal(0,curl,(n,1,1)); C=R[:,None]+T[:,None]*L*t*np.sqrt(np.maximum(1-lift**2,.05))+N[:,None]*L*lift*(1.35*t-.35*t*t)+side[:,None]*L*w*t*t
    Tn=nrm(np.gradient(C,axis=1)); X=nrm(np.cross(Tn,N[:,None]+0*Tn)); Y=np.cross(Tn,X); prof=np.interp(t[0,:,0],[0,.2,.45,.7,.9,1],[.7,1.,.95,.68,.32,.05]); rr=np.broadcast_to(r,(n,))[:,None]*prof
    a=np.linspace(0,2*np.pi,sides,endpoint=False)+.5; W=C[:,:,None]+X[:,:,None]*np.cos(a)[None,None,:,None]*rr[:,:,None,None]+Y[:,:,None]*(np.sin(a)*wmin)[None,None,:,None]*rr[:,:,None,None]
    f=grid_f(seg+1,sides,False,True); f=(f[None]+np.arange(n)[:,None,None]*(seg+1)*sides).reshape(-1,4); tt=np.tile(np.repeat(t[0,:,0],sides),n); C0=np.repeat(np.broadcast_to(col,(n,3)),(seg+1)*sides,0); tone=np.repeat(rg.uniform(.72,1.3,n),(seg+1)*sides)
    p=Part(W.reshape(-1,3)*K,f,np.clip(C0*(tone*(root+(tip-root)*tt))[:,None],0,1),rough=rough,bone=bone,name=name); p.t=tt
    q=p.v[f]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); ax=np.repeat(C[:,:-1].reshape(-1,3),sides,0)*K; s=((q[:,0]-ax)*nn).sum(); p.f=f if s>0 else f[:,::-1]; return p
def coat(mesh,n,flow,length,radius,lift,colf,seed,keep=None,bone=None,name='pelz',**k):
    """scatter short hairs over a mesh (Part); flow(P,N), length(P), keep(P)->bool"""
    rg=np.random.default_rng(seed); v=mesh.v/K; N=mesh.normals(); i=rg.integers(0,len(v),n); P=v[i]+rg.normal(0,.4,(n,3)); N=N[i]
    if keep is not None: m=keep(P); P,N=P[m],N[m]
    m=len(P); T=flow(P,N)+rg.normal(0,.16,(m,3)); L=length(P)*rg.uniform(.65,1.25,m); return strands(P-N*.8,N,T,L,(radius(P) if callable(radius) else radius)*rg.uniform(.7,1.3,m),np.clip(lift(P) if callable(lift) else lift,0,.95)*rg.uniform(.6,1.3,m),bone or mesh.bone,name,colf(P),seed,**k)
def streak(P,D,f,seed=0,n=7,h=2.2):
    """noise drawn out along D"""
    s=0
    for k in range(-n,n+1): s=s+noise(P+D*k*h,f,seed)
    return s/np.sqrt(2*n+1)/.62
# ---------- limbs wrapped in strips
def axisat(pts,t):
    c=spline(np.array(pts,float),200); return np.stack([np.interp(t,np.linspace(0,1,200),c[:,i]) for i in range(3)],-1)
def sleeve(sdf,pts,bands,off=2.,tilt=.25,seed=0,nu=420,nv=260,th=2.2,gap=.06,bone='x',name='wickel',cols=(LINEN,),shuffle=.18,r0=70.,amp=1.,fold=.5,ends=(1,1),rough=.9,edge=1.2):
    """bandage or leather strips wound round a limb along pts, lying on the volume sdf"""
    nu=int(nu/V**.5*1.26); nv=int(nv/V**.5*1.26); C=axisat(pts,np.linspace(0,1,nu)); T,X,Y=frames(C,(1,.1,.1) if abs(nrm(C[-1]-C[0])[0])<.8 else (0,0,1)); a=np.linspace(0,2*np.pi,nv,endpoint=False); D=X[:,None]*np.cos(a)[None,:,None]+Y[:,None]*np.sin(a)[None,:,None]
    r=np.full((nu,nv),3.)
    for _ in range(60):
        q=sdf.at((C[:,None]+D*r[...,None]).reshape(-1,3)).reshape(nu,nv); r=r+np.clip(-q+0,-4,4)*.8
        r=np.clip(r,2,r0)
    r=gaussian_filter(r,(nu/60,nv/40),mode=('nearest','wrap')); P=C[:,None]+D*r[...,None]; u=np.linspace(0,1,nu)[:,None]; rg=np.random.default_rng(seed)
    w=noise(P,.03,seed)*.5+noise(P,.09,seed+3)*.18; s=u*bands+a[None]/(2*np.pi)*1.+tilt*np.sin(a[None]+seed+1.7*noise(np.stack([u[:,0]*4,0*u[:,0],0*u[:,0]],-1),1.,seed)[:,None])+w*shuffle*3
    k=np.floor(s).astype(int); g=s-k; hh=np.random.default_rng(seed+1).random(400); kk=np.clip(k+5,0,399)
    prof=np.sqrt(np.clip(g/.14,0,1))*(1-.55*g)+.12*np.sin(g*np.pi*3+hh[kk]*6)*fold; e=np.exp(-(g/gap)**2); d=th*(prof-.7*e)*(.75+.5*hh[kk])+fold*1.0*streak(P.reshape(-1,3),(nrm(np.cross(np.repeat(T,nv,0),D.reshape(-1,3)))),.16,seed+5,3,3.).reshape(nu,nv)*.5+.35*noise(P,.5,seed+8)
    uu=np.minimum(u/.03,1)*ends[0]+(1-ends[0]); vv=np.minimum((1-u)/.03,1)*ends[1]+(1-ends[1]); end=np.sqrt(uu*vv); H=(off+amp*d)*end-2.5*(1-end); P=P+D*H[...,None]
    C_=np.array(cols)[(hh[kk]*len(cols)).astype(int)] if len(cols)>1 else np.broadcast_to(cols[0],P.shape); C_=C_*((.70+.5*np.clip(prof,0,1))*(1-.55*e)*(1+.18*noise(P,.25,seed+9)+.22*fbm(P,.05,3,seed+4)))[...,None]
    f=grid_f(nu,nv,False,True); p=Part(P.reshape(-1,3)*K,f,np.clip(C_.reshape(-1,3),0,1),rough=rough,bone=bone,name=name); q=p.v[f]; s_=(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*(np.repeat(D[:-1].reshape(-1,3),1,0))).sum(); p.f=f if s_>0 else f[:,::-1]; p.k=k; return p
# ---------- horn and tusk
def tusk(pts,r,bone,n=150,m=44,seed=0,both=False,name='stosszahn',col=IVORY):
    """curved tusk; both = both ends taper"""
    pr=(lambda t:r*np.sqrt(np.clip(1-np.abs(2*t-1)**2.6,.004,1))) if both else (lambda t:r*np.interp(t,[0,.02,.35,.7,.92,1],[.80,.95,1.,.72,.30,.03]))
    n=int(n/V**.5*1.26); m=int(m/V**.5*1.26); p=tube(np.array(pts,float)*K,lambda t:K*pr(t),n=n,m=m,flat=.9,col=col,rough=.45,bone=bone,name=name); q=p.v/K; t=p.t; g=np.stack([t*30,np.cos(p.a)*1.4,np.sin(p.a)*1.4],-1); long_=noise(g*[.25,3,3],1.,seed)+.5*noise(g*[.4,8,8],1.,seed+1); cr=np.exp(-(noise(g*[.5,2.2,2.2],1.,seed+2)/.06)**2)
    N=p.normals(); p.v=p.v+N*K*(.30*long_-.55*cr)[:,None]*np.clip(r/9,.3,1); d=np.clip(1-np.minimum(t,1-t if both else 9)*7,0,1); p.col=p.col*((1+.22*long_)*(1-.6*cr)*(1-.45*d))[:,None]*lerp(np.ones(3),np.array([.85,.70,.52]),np.clip(.4+.9*fbm(q,.05,3,seed+3),0,1)[:,None]); return p
def twist(path,r,bone,name,turns=.05,n=400,m=36,amp=.22,col=None,team=1.,rough=.92):
    n=int(n/V**.5*1.26); C=spline(np.asarray(path,float),n); L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); rr=np.broadcast_to(r,(1,)) if np.ndim(r)==0 else np.asarray(r); t0=np.linspace(0,1,len(rr))
    return tube(C*K,lambda t:K*np.interp(t,t0,rr),n=n,m=m,raw=True,disp=lambda tt,aa:K*np.interp(tt,t0,rr)*(amp*(1-np.abs(np.sin(1.5*aa+tt*L*turns*np.pi)))-amp*.4+.10*np.sin(4*aa-tt*L*turns*7)),col=GOLD if col is None else col,rough=rough,team=team,bone=bone,name=name)
def cord(c,ax,r,bone,turns=4,rc=2.2,wide=8.,seed=0,flat=1.,col=CORD):
    """cord wound round something at c, axis ax"""
    ax=nrm(A(*ax)); a=nrm(np.cross(ax,A(.3,.2,1))); b=np.cross(ax,a); q=np.linspace(0,2*np.pi*turns,40*turns); rg=np.random.default_rng(seed); s=np.linspace(-1,1,len(q))*wide/2+1.2*np.sin(q*.63+seed); P=np.asarray(c)+(a*np.cos(q)[:,None]+b*np.sin(q)[:,None]*flat)*(r+rc*.55+.5*np.sin(q*2.3+seed))[:,None]+ax*s[:,None] if True else 0
    return twist(P,rc,bone,'schnur',.25,60*turns,12,.3,col,0.,.85)
def link(c,t,u,l=13.5,w=7.6,r=3.7,seg=40,m=14):
    t=nrm(t); u=nrm(u-t*(u@t)); a=np.linspace(0,2*np.pi,seg,endpoint=False); e=.62; x=np.sign(np.cos(a))*np.abs(np.cos(a))**e*l; y=np.sign(np.sin(a))*np.abs(np.sin(a))**.8*w; C=c+t*x[:,None]+u*y[:,None]; T=nrm(np.roll(C,-1,0)-np.roll(C,1,0)); N=np.cross(t,u); B=np.cross(T,N); b=np.linspace(0,2*np.pi,m,endpoint=False); return (C[:,None]+B[:,None]*np.cos(b)[None,:,None]*r+N*np.sin(b)[None,:,None]*r).reshape(-1,3),grid_f(seg,m,True,True)
def rusty(p,seed=0,base=hexc('#2f2c2b'),amt=1.,pit=.5,edge=.35,mehr=0.):
    """old pitted iron: dark metal, orange rust in patches"""
    q=p.v/K; N=p.normals(); a=fbm(q,.055,4,seed); b=noise(q,.35,seed+4); c=np.clip(noise(q,.20,seed+8)-.32,0,1); fine=fbm(q,.9,3,seed+11); flake=np.clip(fbm(q,.16,4,seed+14)*3.2,-1,1); m=sst(-.35-mehr,.30-mehr,a*amt+.22*b+.18+.25*fine)
    p.v=p.v+N*K*(pit*(.7*a+.45*flake*m+.35*fine)-2.6*pit*c)[:,None]; k=np.clip(p.curv(2)*2.2,-1,1); t=np.clip(.45+.9*noise(q,.13,seed+2)+.7*fine,0,1); rust=lerp(hexc('#3a2016'),hexc('#8f4f27'),t[:,None]); rust=lerp(rust,hexc('#b5733a'),(np.clip(fbm(q,.3,3,seed+21)*3-.7,0,1)*.6)[:,None])
    col=lerp(np.broadcast_to(base,q.shape)*(1+.5*fine)[:,None],rust,m[:,None])*(1-.65*np.clip(c*2.5,0,1))[:,None]; e=np.clip(k,0,1)*edge*(.5+.5*noise(q,.25,seed+30)); col=lerp(col,hexc('#8d837a'),np.clip(e,0,1)[:,None])*(1-.6*np.clip(-k,0,1))[:,None]; p.col=np.clip(col,.003,1); p.metal=np.clip(.8-.75*m,0,1); p.rough=np.clip(.58+.32*m+.15*fine,.3,1); return p
def leather(p,seed=0,base=LEA,edge=LEA2,amt=.8,cr=.6):
    q=p.v/K; N=p.normals(); w=q+np.stack([noise(q,.05,seed+k) for k in(1,2,3)],-1)*7; cre=np.exp(-(noise(w*[1,1,.6],.045,seed)/.035)**2)*.45*np.clip(noise(q,.02,seed+30)*2+.4,0,1)+np.exp(-(noise(w,.55,seed+5)/.14)**2)*.28; p.v=p.v+N*K*(-cr*cre+.22*noise(q,.4,seed+7))[:,None]; c=np.clip(p.curv(3)*3,-1,1); p.col=np.broadcast_to(base,q.shape)*(1+.35*fbm(q,.04,4,seed+9)-.45*cre+.15*noise(q,.5,seed+3))[:,None]; p.col=lerp(p.col,np.broadcast_to(edge,q.shape),(np.clip(c,0,1)*amt)[:,None])*(1-.45*np.clip(-c,0,1))[:,None]; p.col=np.clip(p.col,.002,1); p.rough=np.clip(.62+.2*cre-.1*np.clip(c,0,1),.3,1); return p
def clothcol(p,seed=0,grain=1.):
    """team cloth: tone only, colour comes from the game"""
    q=p.v/K; N=p.normals(); w=q+np.stack([noise(q,.05,seed+k) for k in(11,12,13)],-1)*6; cre=np.exp(-(noise(w*[1,1,1.6],.055,seed+20)/.10)**2)*(.5+.5*noise(q,.03,seed+22)); slub=noise(q*[1,1,.12],1.4,seed+23)+noise(q*[.12,.12,1],1.4,seed+24); p.v=p.v+N*K*(-.55*cre+.16*slub*grain+.35*noise(q,.12,seed+25))[:,None]; c=np.clip(p.curv(4)*2.2,-1,1); s=.09*slub*grain-.10*cre+noise(q,1.1,seed)*.06+fbm(q,.045,4,seed+2)*.35; st=np.clip(worley(q,34,seed+5,.35)*-6,0,1); p.col=np.clip(p.col*(.92+s+.40*np.clip(c,0,1)-.70*np.clip(-c,0,1)-.5*st)[:,None],.01,1); return p
def ragged(P,f,s,amp):
    a=fbm(P,f,4,s,.62); b=noise(P*[1,1,.12],f*3.2,s+9); c=noise(P*[1,1,.07],f*6.5,s+12); return amp*(a+.55*np.clip(b*1.6,-1,1)+.55*np.clip((np.abs(c)-.30)*2.2,-.3,1)-.35*np.clip(noise(P*[1,1,.25],f*1.3,s+4)*3,-.4,1))
def curtain(body,vox,y0,y1,rtop,rbot,sg,off,xlim,mask,folds,holes=.8,seed=0,smooth=6,th=1.8,limsoft=0):
    """cloth hanging on the front (sg=1) or back (sg=-1) of the body: x=f(y,z). rtop/rbot sheet rows; mask(y,r,q)<0 = cloth; xlim(r) nearest x (px from X0) the cloth may reach"""
    lo=A(min(sg*200,sg*-70),y0,ZB-rbot); hi=A(max(sg*200,sg*-70),y1,ZB-rtop); y=np.arange(y0,y1+vox,vox); z=np.arange(lo[2],hi[2]+vox,vox); Y,Z=np.meshgrid(y,z,indexing='ij'); X=np.full(Y.shape,190.)
    for _ in range(110): X-=np.clip(body.at(np.stack([sg*X,Y,Z],-1).reshape(-1,3)).reshape(X.shape)-off,0,5); X=np.maximum(X,-40.)
    r=ZB-Z; X=np.maximum(X,xlim(Y,r)); X=gaussian_filter(X,smooth/vox,mode='nearest'); q=np.stack([0*Y,Y,Z],-1).reshape(-1,3); s=folds(Y,r,q); XS=sg*(X+s); g=S3((XS.min()-6,y0,lo[2]),(XS.max()+6,y1,hi[2]),vox); XS=XS[:g.n[1],:g.n[2]] if XS.shape[0]>=g.n[1] and XS.shape[1]>=g.n[2] else np.pad(XS,((0,max(0,g.n[1]-XS.shape[0])),(0,max(0,g.n[2]-XS.shape[1]))),mode='edge')[:g.n[1],:g.n[2]]
    yy,zz=np.meshgrid(g.ax[1],g.ax[2],indexing='ij'); q=np.stack([0*yy,yy,zz],-1).reshape(-1,3); gx,gz=np.gradient(XS,vox); m=mask(yy,ZB-zz,q); h=(noise(q,.06,seed+61)+.45*noise(q,.15,seed+63)).reshape(yy.shape); m=np.maximum(m,(h-holes)*16-3)*.55; sl=1/np.sqrt(1+np.minimum(gx**2+gz**2,9)); x=g.ax[0][:,None,None]; g.d=np.maximum(np.abs(x-XS[None])*sl[None]-th,m[None]).astype(F); return g

_MOD=None
def _run(k):
    import pickle,time; t=time.time()
    try: P=_MOD.GROUPS[k]()
    except Exception: import traceback; print('FEHLER',k); traceback.print_exc(); return
    bad=[p.name for p in P if not np.isfinite(p.v).all()]; pickle.dump(P,open(f'cache/{FIG}_{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),bad or '',flush=True)
def baue(mod):
    global _MOD; import sys; _MOD=mod; os.makedirs('cache',exist_ok=True); from multiprocessing import get_context
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(_run,sys.argv[1:] or list(mod.GROUPS),1)
# ---------- paws and hands
def finger(g,pts,r,k=3.,pads=True):
    """finger or toe from joints; thick knuckles, thinner between"""
    pts=[A(*p) for p in pts]
    for i,(a,b) in enumerate(zip(pts[:-1],pts[1:])): g.cap(a,b,r*(1-.10*i),r*(.94-.10*i),k)
    for i,p in enumerate(pts[1:-1]): g.ell(p,(r*(1.07-.09*i),)*3,k)
def claw(b,d,bend,l,r,bone,col=CLAWC):
    d=nrm(A(*d)); t=np.linspace(0,1,14)[:,None]; C=A(*b)+d*l*t+A(*bend)*l*.42*t**2; p=tube(C*K,lambda t:r*K*np.sqrt(np.clip(1-t**2.0,.004,1)),n=int(44/V**.4),m=int(22/V**.4),flat=.72,col=col,rough=.32,bone=bone,name='kralle'); q=p.v/K; p.col=np.clip(p.col*(.75+2.2*p.t**3)[:,None]*(1+.3*noise(q*[.5,1,1],.6))[:,None],.003,1); return p
def skincol(p,base,seed=0,dark=.6):
    """bare thick skin: folds, pads, fine grain"""
    q=p.v/K; N=p.normals(); w=q+np.stack([noise(q,.10,seed+k) for k in(1,2,3)],-1)*2.5; cr=np.exp(-(noise(w,.16,seed)/.09)**2)*.8+np.exp(-(noise(w,.42,seed+4)/.12)**2)*.45; p.v=p.v+N*K*(-.42*cr+.12*noise(q,1.2,seed+6))[:,None]; c=np.clip(p.curv(3)*2.5,-1,1); p.col=np.clip(np.broadcast_to(base,q.shape)*(1+.3*fbm(q,.05,4,seed+8)-.35*cr+.45*np.clip(c,0,1)-dark*np.clip(-c,0,1))[:,None],.003,1); p.rough=np.clip(.58+.2*cr-.08*np.clip(c,0,1),.3,1); return p
def paw_sd(vox,ball,heel,yaw_,w=30.,l=44.,r=11.):
    """wolf's foot: ball = point under the middle knuckles (z=0 ground), heel = where the pastern enters; returns volume and claw list"""
    c,s=np.cos(np.radians(yaw_)),np.sin(np.radians(yaw_)); fw=A(c,s,0); la=A(-s,c,0); B=A(ball[0],ball[1],0); g=S3(np.minimum(B-A(60,60,3),A(*heel)-A(34,34,60)),np.maximum(B+A(80,70,48),A(*heel)+A(34,34,14)),vox,m=8); T=[]
    g.cap(heel,B+A(0,0,21)-fw*6,21,17,2); g.ell(B-fw*4+A(0,0,14),(24,w*.86,13),10,np.stack([fw,la,A(0,0,1)],1)); g.ell(B-fw*13+A(0,0,7),(15,w*.6,8),6,np.stack([fw,la,A(0,0,1)],1))
    for i,(y,ln) in enumerate(((-.92,.80),(-.32,1.),(.32,1.),(.92,.80))):
        d=nrm(fw+la*y*.24); a=B+la*w*y*.80+fw*2+A(0,0,19); b=a+d*l*.40*ln+A(0,0,3.5); e=b+d*l*.36*ln+A(0,0,-10.5); finger(g,[a,b,e],r,3.2); g.ell(e+A(0,0,-1)+d*1.5,(9,9,7.5),2.5); T.append((e+d*6+A(0,0,1.5),d+A(0,0,-.12)))
    g.cut(lambda P:-P[:,2]+1.0*0); return g,T

def bedeckt(R,N,covers,far=13.,step=5):
    """True where something worn lies directly above a hair root"""
    C=np.concatenate([p.v[::step]/K for p in covers]); T=cKDTree(C); o=np.zeros(len(R),bool)
    for h in(4.,8.,12.):
        d,i=T.query(R+N*h,distance_upper_bound=5.); o|=np.isfinite(d)
    return o
def trimm(p,covers,rows,roots_n=None):
    """drop whole hairs below worn parts; rows = points per hair"""
    v=p.v.reshape(-1,rows,3)/K; mid=v[:,:rows].mean(1); T=cKDTree(np.concatenate([q.v[::5]/K for q in covers])); hit=np.zeros(len(v),bool)
    for q in(v[:,:3].mean(1),mid,v[:,-3:].mean(1)): hit|=np.isfinite(T.query(q,distance_upper_bound=4.2)[0])
    return hit
def weg(p,rows,kill):
    keep=~kill; n=len(keep); m=np.repeat(keep,rows); ix=np.cumsum(m)-1; f=p.f[m[p.f].all(1)]
    for k in('v','col','rough','metal','team','glow'): setattr(p,k,getattr(p,k)[m])
    if hasattr(p,'t'): p.t=p.t[m]
    p.f=ix[f]; return p
