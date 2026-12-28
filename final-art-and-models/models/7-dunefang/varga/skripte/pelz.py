"""Rauk's coat: slender solid locks after footmen/fell/LIESMICH.md. DICHTE scales the number of locks (full model 1)."""
import os,numpy as np,rauk
from sdr import *
from rauk import J,FUR,V
from scipy.spatial import cKDTree
D=float(os.environ.get('DICHTE','1'))
def locks(R,N,T,L,r,lift,bone,name,col,seed=0,rows=6,clump=0,tip=.08,wave=.035,grav=None):
    """R root, N body normal, T growth, L length, r half width (all px); returns a Part with body normals (nn), root-to-tip t"""
    n=len(R); rg=np.random.default_rng(seed); t=np.linspace(0,1,rows)[None,:,None]; T=nrm(T-N*(T*N).sum(1,keepdims=True)); S=np.cross(N,T); L=L[:,None,None]; lf=np.broadcast_to(lift,(n,))[:,None,None]
    ks=np.clip(L/16,.15,1); hk=rg.normal(.02,.13,(n,1,1))*ks; cu=rg.normal(0,.21,(n,1,1))*ks; wv=rg.normal(0,wave,(n,1,1)); C=R[:,None]-N[:,None]*np.minimum(1.5,L*.16)+T[:,None]*L*t+N[:,None]*(L*lf*(1.9*t-1.0*t*t)+np.minimum(1.5,L*.16)*np.minimum(t*5,1)+L*hk*t**3)+S[:,None]*L*(cu*t*t+wv*np.sin(t*7+rg.uniform(0,6,(n,1,1))))
    if grav is not None:      # long hair: starts along the flow, bends down with its weight, lies on whatever is below it
        tt_=t[0,:,0]; g_=np.broadcast_to(grav(R),(n,)); cu_=rg.normal(0,.35,n); ph=rg.uniform(0,6,n); C=np.zeros((n,rows,3)); C[:,0]=R-N*1.2; tr=collide()
        for i in range(1,rows):
            u=(tt_[i-1]+tt_[i])/2; d=nrm(T+N*(lf[:,0]*(1.6-2.6*u))+A(0,0,-1.)*(g_*u*1.7)[:,None]+S*(cu_*u+.38*np.sin(u*6+ph))[:,None]); C[:,i]=C[:,i-1]+d*(L[:,0]*(tt_[i]-tt_[i-1]))
            dd,j=tr[0].query(C[:,i],distance_upper_bound=16); ok=np.isfinite(dd); j=np.where(ok,j,0); s_=((C[:,i]-tr[1][j])*tr[2][j]).sum(1); C[:,i]+=tr[2][j]*(np.where(ok,np.clip(1.6+2.2*rg.random(n)-s_,0,14),0))[:,None]
        for _ in range(2): C[:,1:-1]=C[:,1:-1]*.5+(C[:,:-2]+C[:,2:])*.25
        d=nrm(np.diff(C,axis=1)); kink=(d[:,1:]*d[:,:-1]).sum(2).min(1); far=tr[0].query(C[:,-1])[0]; up=C[:,-1,2]-R[:,2]; k=(kink>.45)&(far<np.where(FL-R[:,2]<200,17,22))&(up<14); C,N,S,R,L,r,T=[a[k] for a in(C,N,S,R,L,r,T)]; col=np.broadcast_to(col,(n,3))[k]; n=len(R); print('long locks',n,'stray ones out',int((~k).sum()))      # no lock may stand off like a wire
    if clump:
        ci=rg.choice(n,max(2,int(n/clump)),replace=False); dd,j=cKDTree(R[ci]).query(R); k=ci[j]; pull=np.clip(1-dd/(L[:,0,0]*.9+1),0,1)[:,None,None]*(rg.random((n,1,1))<.86); C0=C[k]; C=C+(C0+(R-R[k])[:,None]*lerp(.55,tip,t)-C)*(pull*.85*np.clip(t*1.25,0,1)**1.3)
    pr=np.interp(t[0,:,0],[0,.18,.38,.65,.88,1],[.55,.9,1.,.72,.32,.03]); w=r[:,None]*pr; Tn=nrm(np.gradient(C,axis=1)); X=nrm(np.cross(N[:,None]+0*Tn,Tn)); Y=np.cross(Tn,X); P=np.stack([C-X*w[...,None],C+Y*(w*.42)[...,None],C+X*w[...,None]],2)
    a=.36; nn=np.stack([nrm(N[:,None]-X*a),nrm(N[:,None]+0*X),nrm(N[:,None]+X*a)],2); f=grid_f(rows,3); f=(f[None]+np.arange(n)[:,None,None]*rows*3).reshape(-1,4); tt=np.tile(np.repeat(t[0,:,0],3),n)
    c=np.repeat(col*rg.uniform(.6,1.5,n)[:,None],rows*3,0)*(np.interp(tt,[0,.3,.7,1],[.15,.90,2.0,4.4]))[:,None]*np.tile(np.array([.78,1.14,.78]),n*rows)[:,None]; warm=np.array([1.14,1.,.80]); c=c*lerp(np.ones(3),warm,(tt**2)[:,None])
    p=Part(P.reshape(-1,3)*K,f,np.clip(c,0,1),rough=.8,bone=bone,name=name); q=p.v[f]; g=(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*nn.reshape(-1,3)[f[:,0]]).sum(1); p.f=np.where((g>0)[:,None],f,f[:,::-1]); p.nn=nn.reshape(-1,3); p.t=tt; p.lock=np.repeat(np.arange(n),rows*3); p.root=np.repeat(R,rows*3,0)*K; return p
_cov=None
def cover():
    global _cov
    if _cov is None:
        Q=[p.v[::3]/K for k in('scarf','belts','pad','bracers') for p in rauk.load([k]) if p.name not in('tusk','knife','rag','iron')]; _cov=cKDTree(np.concatenate(Q))
    return _cov
_sk=None
def under():      # the skirt swings: hair below it stays, but short and flat
    global _sk
    if _sk is None: _sk=cKDTree(np.concatenate([p.v[::3]/K for p in rauk.load(['skirt'])]))
    return _sk
_co=None
def collide():
    global _co
    if _co is None:
        Q=[(p.v[::2]/K,p.normals()[::2]) for k in('body','scarf','pad') for p in rauk.load([k]) if p.name in('body','scarf','pad','tusk','wrap')]+[(p.raw[::2]/K,p.normals()[::2]) for p in rauk.load(['head']) if p.name=='head']; V_=np.concatenate([a for a,_ in Q]); N_=np.concatenate([b for _,b in Q]); k_=~((FL-V_[:,2]<178)&(np.abs(V_[:,1])>14)&(V_[:,0]>SX-630)); V_,N_=V_[k_],N_[k_]; _co=(cKDTree(V_),V_,N_)
    return _co
def sample(p,n,rg):
    v=p.v/K; f=p.f; a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1); 
    if f.shape[1]==4: ar=ar+np.linalg.norm(np.cross(c-a,v[f[:,3]]-a),axis=1)
    i=rg.choice(len(f),n,p=ar/ar.sum()); u=rg.random((n,2)); u=np.where(u.sum(1)[:,None]>1,1-u,u); P=a[i]+(b[i]-a[i])*u[:,:1]+(c[i]-a[i])*u[:,1:]; N=p.normals()[f[i,0]]; return P,N
def grow(p,n,flow,length,width,lift,bone,name,seed,colf=None,strays=.05,**kw):
    """groups of 2 to 3 locks from nearly the same root"""
    rg=np.random.default_rng(seed); n=int(n*D); m=n//2; P,N=sample(p,m,rg); P=np.r_[P,P+rg.normal(0,1.8,P.shape)]; N=np.r_[N,N]; L=length(P,N); k=L>1; P,N,L=P[k],N[k],L[k]; T=nrm(flow(P,N)); ok=np.linalg.norm(T-N*(T*N).sum(1,keepdims=True),axis=1)>.22; P,N,T,L=P[ok],N[ok],T[ok],L[ok]; T=nrm(T+rg.normal(0,.17,T.shape)); L=L*rg.uniform(.7,1.2,len(L)); st=rg.random(len(L))<strays; L=np.where(st,L*1.35,L); r=width(P)*rg.uniform(.7,1.25,len(P))*np.where(st,.5,1); lf=np.broadcast_to(lift(P) if callable(lift) else lift,(len(P),))*rg.uniform(.55,1.4,len(P))*np.where(st,1.6,1)
    t=cover(); d=np.min([t.query(P+N*h,distance_upper_bound=14)[0] for h in(2,8,15)],0); keep=d>7.5; P,N,T,L,r,lf=[x[keep] for x in(P,N,T,L,r,lf)]
    d=np.min([under().query(P+N*h,distance_upper_bound=14)[0] for h in(2,8,15)],0); m=d<8.5; L=np.where(m,np.minimum(L,11),L); lf=np.where(m,.03,lf)
    if 'grav' in kw: L=np.where((d<8.5)&(L<20),L,L)
    for _ in range(0 if 'grav' in kw else 2): d=t.query(P+T*L[:,None]*.8+N*(L*lf*.8)[:,None],distance_upper_bound=14)[0]; L=np.where(d<5.5,L*.6,L)
    c=np.broadcast_to(FUR,(len(P),3)) if colf is None else colf(P); c=c*(.95+.30*noise(P,.03,seed)+.40*noise(P,.09,seed+3))[:,None]; return locks(P,N,T,L,r,lf,bone,name,c,seed,**dict(dict(clump=7),**kw))
def limb_dir(pts):
    a=np.array(pts); 
    def f(P,N):
        best=np.full(len(P),1e9); o=np.zeros_like(P)
        for u,v in zip(a[:-1],a[1:]): d=v-u; s=np.clip((P-u)@d/(d@d),0,1); e=np.linalg.norm(P-u-s[:,None]*d,axis=1); m=e<best; best[m]=e[m]; o[m]=nrm(d)
        return o
    return f
def fbody(P,N):
    x,y,z=P.T; r=FL-z; px_=SX-x; leg=limb_dir([pc(690,64,430),pc(630,104,540),pc(620,116,575),pc(728,120,626),pc(700,140,700),pc(650,150,745)])(P*[1,1,1]*[1,1,1]+0 if False else np.stack([x,np.abs(y),z],-1),N); leg=leg*np.stack([1+0*y,np.sign(y),1+0*y],-1); leg=lerp(leg,np.broadcast_to(A(1.,0,-.25),leg.shape),(sst(684,700,r)*sst(700,680,px_))[:,None]); leg=lerp(leg,np.broadcast_to(A(-.2,0,-1.),leg.shape),(.8*sst(480,520,r)*sst(640,600,r))[:,None]); leg[:,1]+=N[:,1]*.1
    mane=np.stack([-1.+0*x,np.sign(y)*.35*sst(5,60,np.abs(y)),-.25-.55*sst(20,70,np.abs(y))],-1); tor=np.stack([-.25+0*x,-.10*np.sign(y),-1+0*x],-1); w=sst(430,475,r)[:,None]; u=sst(262,205,r)[:,None]; return lerp(lerp(tor,mane,u),leg,w)
def lbody(P,N):
    x,y,z=P.T; r=FL-z; px_=SX-x; back=sst(640,760,px_)*(r<480); L=np.interp(r,[130,215,260,320,400,460,540,590,640,690,722,736],[30,32,28,19,13,19,22,18,16,13,9,5]); L=L+16*sst(275,235,r)*(px_<720)+8*back*(r<330)+9*((px_>715)&(r>575)&(r<650)); L=np.where((px_<645)&(r>705),np.where(px_<606,0,np.where(r<724,7.5,4.)),L); L=np.where((r>731)|((r>686)&(px_<640)),0,L); L=np.where((px_<632)&(r<240),0,L); return np.where((r>300)&(r<400)&(px_<650)&(np.abs(y)<55),L*.62,L)
def farm(L_):
    n='LR'[not L_]; f=limb_dir([J['arm'+n]+A(0,0,30),J['fore'+n],J['hand'+n]]); return lambda P,N:f(P,N)+A(-.12,0,-.45)
def larm(L_):
    n='LR'[not L_]; a,e,w=J['arm'+n],J['fore'+n],J['hand'+n]; ax=nrm(w-e)
    def f(P,N): s=((P-e)@ax)/np.linalg.norm(w-e); b=np.clip(-(P-e)@nrm(A(1,0,.1)),0,30)/30; return np.interp(s,[-1.4,-.7,-.2,.1,.5,.95,1.05],[27,24,21,24,17,8,0])+11*b*np.exp(-((s-.0)/.22)**2)
    return f
def fhead_(P,N):
    x,y,z=P.T; px_=SX-x; r=FL-z; s=sst(6,40,np.abs(y))*np.sign(y); o=np.stack([-1.+0*x,s*(.50-.25*sst(205,235,r)),.45*sst(214,196,r)*(px_<600)-1.7*sst(200,235,r)*sst(570,590,px_)-.8*sst(205,240,r)-.1],-1); ear=(r<171)&(np.abs(y)>17); return np.where(ear[:,None],A(-.12,0,1.),o)
def lhead(P,N):
    x,y,z=P.T; px_=SX-x; r=FL-z; ay=np.abs(y); L=np.interp(px_,[549,551,560,583,603,640],[0.,7.,14.,38,72,84]); L=np.where((r<200)&(px_<590),np.interp(px_,[546,548,560,590],[0,6.,11,23]),L); L=L*np.where((r>205)&(px_>575)&(ay>20)&(r>225),1.25,1); ear=(r<171)&(ay>17); L=np.where((r<190)&(px_>=590),L*np.interp(r,[150,190],[.62,.9]),L); L=np.where((r>245)&(ay<27)&(px_<625),np.minimum(L,np.interp(px_,[570,600,625],[9,18,34])),L); L=np.where(ear,np.where(N@nrm(A(.80,0,.1))+.6*N[:,1]*np.sign(y)>.62,np.interp(r+9*noise(P,.35,77)+.5*ay-14,[148,149,171],[0,7.,15.]),np.interp(r,[117,120,150,171],[0,5.,8.,12.])),L)
    q=np.clip((px_-522)/55,0,1.6); zm=lerp(259,243,q); mouth=(np.abs(r-zm)<lerp(24,19,np.clip(q,0,1)))&(px_<592)&(ay<30); eye=np.hypot((px_-556)/1.5,np.hypot(ay-19.5,r-206.5))<13; L=np.where(mouth|eye|(px_<529)|(px_>674),0,L); return np.where((r>274)&(px_<580),np.where(px_<560,0,6),L)
def chead(P): return lerp(FUR,hexc('#7a614c'),(rauk.mask_(P)*.7)[:,None])*(1-.35*sst(8,3,np.abs(P[:,1]))*sst(600,570,SX-P[:,0]))[:,None]
def fface(P,N):      # short coat of the muzzle: back from the nose, down on the lips and chin
    x,y,z=P.T; r=FL-z; s=np.sign(y); return np.stack([-1.+0*x,s*.25,-.55*sst(222,240,r)+.15*sst(215,205,r)],-1)
def lface(P,N):
    x,y,z=P.T; p=SX-x; r=FL-z; ay=np.abs(y); q=np.clip((p-522)/55,0,1.6); zm=lerp(259,243,q); mouth=(np.abs(r-zm)<lerp(15.5,12,np.clip(q,0,1)))&(p<588)&(ay<27)&(p>526); eye=np.hypot((p-556)/1.5,np.hypot(ay-19.5,r-208))<10.5; nose=((p-511)/14.5)**2+(y/16.5)**2+((r-226.5)/14.5)**2<1; L=np.interp(p,[520,535,555,590],[2.,2.8,4.2,8.])*np.where((ay<13)&(r<232),.62,1)*np.where((r<212)&(p<580),.7,1); L=np.where(r>272,np.interp(p,[540,560,590],[5,8,12]),L); return np.where(mouth|eye|nose|(p>592)|(r<180)|(L<1.8),0,L)
def cface(P): r=FL-P[:,2]; return lerp(hexc('#33281f'),hexc('#7d644e'),(rauk.mask_(P)*.8+.1)[:,None].clip(0,1))*(1-.45*sst(8,3,np.abs(P[:,1]))*sst(236,226,r))[:,None]
def all_():
    B={}; b=rauk.load(['body']); P=[]; body=[p for p in b if p.name=='body'][0]; arms=[p for p in b if p.name=='arm']; tail=[p for p in b if p.name=='tail'][0]; hd=[p for p in rauk.load(['head']) if p.name=='head'][0]; hd.v=hd.raw
    wd=lambda P_:np.interp(FL-P_[:,2],[130,260,420,560,700],[2.2,2.1,1.7,1.8,1.3]); P.append(grow(body,25000,fbody,lbody,wd,lambda P_:np.interp(FL-P_[:,2],[150,240,262,330,450,600,680,700],[.05,.07,.16,.14,.16,.16,.12,.05]),'chest','fur',1,lambda P_:lerp(np.broadcast_to(FUR,P_.shape),rauk.SKIN*1.0,(.55*sst(600,735,FL-P_[:,2]))[:,None]),.06))
    for p in arms: L_=p.bone=='foreL'; P.append(grow(p,7500,farm(L_),larm(L_),lambda P_:1.9+0*P_[:,0],.17,p.bone,'fur',2+L_,None,.07))
    ax=np.array([pc(738,0,452),pc(762,0,490),pc(792,0,550),pc(824,0,618),pc(836,0,668),pc(832,0,706)]); fd=limb_dir(ax); P.append(grow(tail,9000,lambda P_,N:fd(P_,N)+A(0,0,-.2),lambda P_,N:np.interp(FL-P_[:,2],[450,500,600,680,705],[20,32,40,34,26]),lambda P_:2.1+0*P_[:,0],.20,'tail1','fur',5,None,.07))
    P.append(grow(hd,70000,fhead_,lhead,lambda P_:np.interp(SX-P_[:,0],[540,570,600,640],[.30,.48,.95,1.25])*np.where((FL-P_[:,2]<171)&(np.abs(P_[:,1])>17),.55,1),lambda P_:np.interp(SX-P_[:,0],[540,575,610,640],[.02,.10,.42,.30])*np.where((FL-P_[:,2]<171)&(np.abs(P_[:,1])>17),1.,1),'head','mane',7,chead,.0,clump=20,tip=.26,wave=.05,grav=lambda P_:1.25*sst(568,600,SX-P_[:,0])*sst(165,205,FL-P_[:,2])+.25)); P.append(grow(hd,90000,fface,lface,lambda P_:.27+0*P_[:,0],.0,'head','mane',8,cface,.0,clump=5,tip=.4))
    for m in P[-2:]: m.v=rauk.hwarp(m.v); m.root=rauk.hwarp(m.root)
    import malen; [malen.hair(m) for m in P[-2:]]
    return P
