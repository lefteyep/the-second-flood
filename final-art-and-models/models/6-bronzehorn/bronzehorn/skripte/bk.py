"""Bronzehorn kit: shared cloth, fur, braid, bronze and hand helpers. Units: sheet pixels (1 px = K m). X forward, Y his left, Z up."""
import sys,os,pickle,numpy as np
from sdb import *
V=float(os.environ.get('V','1.6')); FQ=float(os.environ.get('FQ','1'))
FUR=hexc('#d2b193'); CLOTH=np.array([.235]*3); CREAM=hexc('#cdab88'); HAIR=hexc('#2b1b12'); LEA=hexc('#3a2a22'); TRIM=hexc('#8a6038'); BRZ=hexc('#a87a35'); BRD=hexc('#5a3d1c'); WOOD=hexc('#a98a66'); SKIN=hexc('#9a6242'); AMB=hexc('#d96a08'); BONE=hexc('#c9b48c')
def smax(a,b,k): return -smin(-a,-b,k)
def prof(pts,n=400):
    C=spline(np.array(pts,float),n); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; return s,C
class Robe:
    """body-wrapping surface from three profiles (front, side, back): lists of (reach, z). Address by angle (0 front, + left) and length from the top"""
    def __init__(s,front,side,back,x0=0.,e=.85): s.p=[prof(q) for q in(front,side,back)]; s.x0=x0; s.e=e
    def g(s,i,L): S,C=s.p[i]; return np.interp(L,S,C[:,0]),np.interp(L,S,C[:,1])
    def len(s,i,z): S,C=s.p[i]; return float(np.interp(-z,-C[:,1],S))
    def at(s,ph,L):
        c,n=np.cos(ph),np.sin(ph); f,zf=s.g(0,L); d,zs=s.g(1,L); b,zb=s.g(2,L); pw=lambda v:np.sign(v)*np.abs(v)**s.e; fr=c>0
        return np.stack([s.x0+pw(c)*np.where(fr,f,b),pw(n)*d,np.where(fr,zf,zb)*c*c+zs*n*n],-1)
    def phi(s,y,L):
        """angle where the surface passes |y|"""
        d=s.g(1,L)[0]; return np.arcsin(np.clip(y/np.maximum(d,1e-3),0,.999)**(1/s.e))
def nor(P,c=(0,0)):
    N=gnormals(P); q=P-np.stack([c[0]+0*P[...,0],c[1]+0*P[...,1],P[...,2]-25],-1); return N if (N*q).sum()>0 else -N
def cloth(P,N,th,disp,col,team,bone,name,rough=.92,edge=None,**k):
    fl=bool((gnormals(P)*N).sum()<0); p=sheet((P+N*disp[...,None])*K,th*K,None,flip=fl,col=col,team=team,rough=rough,bone=bone,name=name,edge=edge,**k); p.sh=P.shape[:2]
    return p
def bil(P,u,v):
    """sample a grid P[nu,nv,..] at fractions u,v"""
    n,m=P.shape[:2]; return np.stack([map_coordinates(P[...,i],[u*(n-1),v*(m-1)],order=1) for i in range(P.shape[-1])],-1)
def locks(R,D,L,r,bend,bone,name,col=FUR,seed=0,sides=4,seg=6,flat=.4,root=.62,curl=0.,tone=(.78,1.2),N=None):
    """tapered curved tufts; wide side lies on the coat"""
    R=np.asarray(R,float); n=len(R); rg=np.random.default_rng(seed); L=np.broadcast_to(L,(n,)); r=np.broadcast_to(r,(n,)); D=nrm(np.asarray(D,float)); bend=np.broadcast_to(bend,(n,3)); t=np.linspace(0,1,seg+1)[None,:,None]
    C=R[:,None]+D[:,None]*L[:,None,None]*t+bend[:,None]*L[:,None,None]*t**2
    if np.any(curl): q=nrm(np.cross(D,rg.normal(size=(n,3)))); C=C+q[:,None]*np.sin(t*np.pi*1.7+rg.uniform(0,6.28,(n,1,1)))*t*(L*curl)[:,None,None]
    return sweepn(C,r,np.interp(t[0,:,0],[0,.25,.55,.8,1],[.8,1.,.82,.45,.04]),bone,name,col,rg,sides,flat,root,tone,None,N)
def sweepn(C,r,pr,bone,name,col,rg,sides=4,flat=.5,root=.5,tone=(.62,1.3),out=None,SN=None):
    n,m=C.shape[:2]; T=nrm(np.gradient(C,axis=1)); o=C-np.array([0,0,0.])*0 if out is None else out; up=np.broadcast_to(SN[:,None],C.shape) if SN is not None else (np.stack([C[...,0],C[...,1],0*C[...,2]+20],-1) if out is None else out); X=nrm(np.cross(T,up)); Y=np.cross(X,T); a=np.linspace(0,2*np.pi,sides,endpoint=False); rr=r[:,None]*pr[None]
    W=C[:,:,None]+X[:,:,None]*np.cos(a)[None,None,:,None]*rr[:,:,None,None]+Y[:,:,None]*(np.sin(a)*flat)[None,None,:,None]*rr[:,:,None,None]
    f=(grid_f(m,sides,False,True)[None]+np.arange(n)[:,None,None]*m*sides).reshape(-1,4); tn=np.repeat(rg.uniform(*tone,n),m*sides); tt=np.tile(np.repeat(np.linspace(0,1,m),sides),n)
    p=Part(W.reshape(-1,3)*K,f,np.repeat(col,m*sides,0) if np.ndim(col)==2 else col,rough=.8,bone=bone,name=name); p.col=p.col*(tn*(root+(1.12-root)*tt**.7))[:,None]; p.t=tt; p.lk=(n,m,sides); p.up=nrm(np.broadcast_to(up,C.shape)[:,m//3]).copy()
    a0=p.v[f[:,0]]; nf=np.cross(p.v[f[:,1]]-a0,p.v[f[:,2]]-a0); cc=np.repeat(C.reshape(-1,3),sides,0)[f[:,0]]*K
    if ((a0-cc)*nf).sum()<0: p.f=p.f[:,::-1]
    if SN is not None: p.sn=np.repeat(nrm(SN),m*sides,0)
    return p
def S_(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def _hsh(a,b,k=0): q=np.sin(a*127.1+b*311.7+k*74.7)*43758.5453; return q-np.floor(q)
def fell(U,L,sd=0,ln=30.,wd=11.):
    """painted and modelled wool: soft curled tufts lying over each other along +L. returns height 0..1 and tone 0..1"""
    q=lambda f,g,k:noise(np.stack([U*f,L*g,0*U+sd*3.7],-1),1.,sd+k); w=13.*q(.014,.008,1)+5.*q(.035,.017,2)+1.6*q(.09,.045,3); H=np.zeros(U.shape); tn=np.zeros(U.shape)
    for k,(W_,Ln,am) in enumerate(((wd,ln,1.),(wd*.8,ln*.78,.94),(wd*.62,ln*.62,.84))):
        u=(U+w+wd*.20*np.sin(L*(6.6/Ln)+4*q(.02,.01,5+k)))/W_+k*.37; c=np.floor(u); x=(u-c-.5)*2; v=L/Ln+_hsh(c,0*c,k+sd); r=np.floor(v); f=v-r; h2=_hsh(c,r,k+7+sd); wdt=(1.08-.80*f**1.6); sh=np.clip(1-np.abs(x/wdt)**2.2,0,1)**.6; h=am*(.42+.58*h2)*sh*(.30+.70*f**.7)*S_(1.,.93,f); t=.34+.56*f+.24*(h2-.5); m=h>H; H=np.where(m,h,H); tn=np.where(m,t,tn)
    U2=U+w; q2=lambda f,g,k:noise(np.stack([U2*f,L*g,0*U+sd*3.7],-1),1.,sd+k); st=q2(.30,.020,9)*.55+q2(.62,.026,12)*.45; return np.clip(.62*H+.20*st+.12,0,1.2),np.clip(tn*.8+.15+.34*st+.22*(H-.4),0,1.15)
def fellcol(col,t): return np.asarray(col)*(.52+.62*t)[...,None]*np.stack([1+.03*(t-.5),1+0*t,1-.07*(.6-t)],-1)
def fringe(C,N,dn,L,r,bone,name,seed,rows=3,dens=.5,out=.35,**k):
    """fleece band along curve C (outward normals N) that hangs along dn: a thick soft roll of modelled wool with short curled tufts, no spikes"""
    C=np.asarray(C,float); N=nrm(np.asarray(N,float)); dn=nrm(np.asarray(dn,float)); rg=np.random.default_rng(seed); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; col=np.asarray(k.pop('col',FUR)); n1=max(12,int(s[-1]/(V*1.05))); q=np.linspace(0,s[-1],n1); I=lambda a:np.stack([np.interp(q,s,a[:,i]) for i in range(3)],-1); c,nn,d=I(C),nrm(I(N)),nrm(I(dn)); ln=L*(1+.10*noise(np.stack([q*.02,0*q,0*q+seed],-1),1.,seed))[:,None]
    g=np.linspace(-1,1,max(14,int(L*1.5/(V*1.05)))); th=2.2+L*.17; pil=np.clip(1-np.abs(g)**2.6,0,1)**.55; hh,tn=fell(q[:,None]+0*g[None],(g[None]+1)*ln*.52,seed%7,max(16.,L*.95),max(7.,L*.30)); am=1.2+L*.085; G_=c[:,None]+d[:,None]*(g[None]*ln*.46-ln*.02)[...,None]+nn[:,None]*(pil[None]*(th+am*hh))[...,None]; b=sheet(G_*K,2.4*K,col=fellcol(col,tn*(.80+.20*pil)[None]),rough=.92,bone=bone,name=name+'0'); b.sh=G_.shape[:2]; P=[b]
    for j,(p0,l_,o_,dd) in enumerate(((.16,.66,.12,1.25),(-.06,.64,.24,1.2),(-.26,.62,.30,1.1),(-.46,.62,.34,1.))[:rows+1]):
        rr=min(r*.40,1.5); n=max(4,int(s[-1]*dens*FQ/rr*2.6*dd)); a=np.sort(rg.uniform(0,s[-1],n)); J=lambda A_:np.stack([np.interp(a,s,A_[:,i]) for i in range(3)],-1); c1,n_,d_=J(C),nrm(J(N)),nrm(J(dn)); e=nrm(np.cross(n_,d_)); w=1.0*noise(np.stack([a*.05,0*a,0*a+j],-1),1.,seed+j)[:,None]; R=c1+d_*(L*p0*1.0+rg.normal(0,L*.05,n)[:,None])+n_*(th*(1-abs(p0+.1)**2.)*.95+am*.35)
        ll=L*l_*rg.uniform(.75,1.2,n); ce=a[rg.choice(n,max(4,n//11),replace=False)]; ce.sort(); ix=np.clip(np.searchsorted(ce,a),1,len(ce)-1); cn=np.where(np.abs(ce[ix]-a)<np.abs(ce[ix-1]-a),ce[ix],ce[ix-1]); tg=nrm(np.stack([np.interp(a,s,np.gradient(C[:,i],s)) for i in range(3)],-1)); zug=tg*((cn-a)*.32/ll)[:,None]
        P.append(locks(R,d_+n_*o_+e*(w+rg.normal(0,.12,(n,1))),ll,rr*rg.uniform(.8,1.5,n),zug-n_*(o_+.16)-e*w*.9+rg.normal(0,.08,(n,3)),bone,name,col,seed=seed*7+j,seg=7,flat=.40,root=.78,curl=.24,tone=(.86,1.12),N=n_))
    return P
def wire(path,r,bone,name,col,n=None,m=10,rough=.6,metal=0.,team=0.,closed=False,flat=1.,up=(0,0,1),raw=False):
    C=np.asarray(path,float); C=np.r_[C,C[:1]] if closed else C; n=n or max(8,int(np.linalg.norm(np.diff(C,axis=0),axis=1).sum()/2.5)); rr=(lambda t:np.interp(t,np.linspace(0,1,len(r)),r)*K) if np.ndim(r) else r*K
    return tube(C*K,rr,n=n,m=m,col=col,rough=rough,metal=metal,team=team,bone=bone,name=name,flat=flat,up=up,raw=raw)
def cord(path,r,bone,name,col,pitch=None,ply=2,n=None,rough=.85,team=0.,m=9):
    C0=spline(np.asarray(path,float),400); L=np.linalg.norm(np.diff(C0,axis=0),axis=1).sum(); n=n or int(L/1.8)+8; C=spline(np.asarray(path,float),n); T,X,Y=frames(C); t=np.linspace(0,1,n); pitch=pitch or r*4.5; P=[]
    for i in range(ply): a=2*np.pi*(t*L/pitch+i/ply); P.append(tube((C+(X*np.cos(a)[:,None]+Y*np.sin(a)[:,None])*r*.5)*K,r*.62*K,n=n,m=m,raw=True,col=col,rough=rough,team=team,bone=bone,name=name))
    return P
def braid(path,r,bone,name,col=HAIR,seed=0,fl=.55,m=14,up=(0,0,1)):
    """three real strands; r: list along the length; every strand is grooved like hair"""
    C0=spline(np.asarray(path,float),400); L=np.linalg.norm(np.diff(C0,axis=0),axis=1).sum(); n=int(L/1.5)+10; C=spline(np.asarray(path,float),n); T=nrm(np.gradient(C,axis=0)); u=np.asarray(up,float); X=nrm(np.cross(T,u)); Y=np.cross(X,T); t=np.linspace(0,1,n); rr=np.interp(t,np.linspace(0,1,len(r)),r); w=np.cumsum(np.gradient(t*L)/np.maximum(rr*4.6,1)); P=[]
    for i in range(3):
        a=2*np.pi*(w+i/3); q=C+X*(np.sin(a)*rr*.60)[:,None]+Y*(np.sin(2*a)*rr*.34)[:,None]
        p=tube(q*K,lambda tt,rr=rr:np.interp(tt,t,rr)*.60*K,n=n,m=m,raw=True,flat=1.,disp=lambda tt,aa,i=i:K*.07*np.interp(tt,t,rr)*np.sin(5*aa+tt*L*.13+i),col=col,rough=.55,bone=bone,name=name); p.col=p.col*(1+.6*np.sin(5*p.a+p.t*L*.13+i))[:,None]*1.1; P.append(p)
    return P
def harz(p,l=1.):
    """amber: deep orange above, glowing honey below, cloudy veins and small dark flecks"""
    q=p.v/K; z=q[:,2]; t=(z.max()-z)/max(np.ptp(z),1e-6); r=max(np.ptp(q,axis=0).max(),1.); n=noise(q,2.6/r,4)+.5*noise(q,6./r,5); f=np.clip((noise(q,9./r,8)-.62)*4,0,1); k=np.clip(.10+.95*t**1.2+.28*n,0,1)[:,None]; p.col=lerp(hexc('#8f2c02'),hexc('#ff9c1c'),k)*(1-.55*f)[:,None]; p.glow=np.zeros(len(p.v))+np.clip(.30+.42*t+.14*n-.2*f,.1,.85)*l; return p
def ball(c,r,bone,col,name,n=10,metal=0.,rough=.4,sq=None,glow=0.):
    a,b=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3); D=D if sq is None else D@np.asarray(sq).T
    p=Part((np.asarray(c)+D*r)*K,grid_f(n,2*n,False,True),col,metal=metal,rough=rough,bone=bone,name=name,glow=glow).orient(); return harz(p) if col is AMB else p
def axis(d):
    """matrix whose first column is d"""
    d=nrm(np.asarray(d,float)); u=nrm(np.cross(d,A(0,0,1) if abs(d[2])<.9 else A(1,0,0))); return np.stack([d,u,np.cross(d,u)],1)
def rivet(c,d,r,bone,name='rivet',h=.6): return ball(c,r,bone,BRZ,name,7,.9,.35,axis(d)*np.array([h,1,1]))
def dome(c,d,r,bone,name='dome',rim=True):
    M=axis(d); a=np.linspace(0,2*np.pi,49)[:-1]; P=[ball(c,r,bone,BRZ,name,22,.95,.28,M*np.array([.55,1,1]))]
    if rim: C=A(*c)+(M[:,1]*np.cos(a)[:,None]+M[:,2]*np.sin(a)[:,None])*r*1.0-M[:,0]*r*.02; P.append(wire(C,r*.13,bone,name,BRZ,96,10,.3,.95,closed=True))
    return P
def sleeve(c,d,r,h,bone,name='ringb',lips=2,groove=True):
    """bronze tube ring around a strand, with two raised lips"""
    d=nrm(A(*d)); n=36; t=np.linspace(-1,1,n); rr=r*(1+.16*np.exp(-((np.abs(t)-.9)/.1)**2)); rr[0]*=.8; rr[-1]*=.8; C=A(*c)+d*(t*h/2)[:,None]
    return tube(C*K,lambda q:np.interp(q,np.linspace(0,1,n),rr)*K,n=n,m=26,raw=True,disp=(lambda tt,aa:K*r*.055*np.where((np.abs(tt-.5)<.28)&(np.sin(aa*6)>0),1,0)) if groove else None,col=BRZ,rough=.35,metal=.95,bone=bone,name=name)
def drop(c,l,r,bone,col=AMB,glow=.5,name='amber'):
    t=np.linspace(0,1,24); return tube((A(*c)-A(0,0,1)*(t*l)[:,None])*K,lambda q:K*r*np.interp(q,[0,.1,.45,.75,.93,1],[.25,.6,1,.85,.4,.05]),n=24,m=18,raw=True,col=col,rough=.13,bone=bone,name=name,glow=glow) if col is not AMB else harz(tube((A(*c)-A(0,0,1)*(t*l)[:,None])*K,lambda q:K*r*np.interp(q,[0,.08,.30,.62,.85,1],[.22,.45,.74,1.,.80,.06]),n=30,m=22,raw=True,col=col,rough=.13,bone=bone,name=name,glow=glow))
def scuff(p,amt=1.,s=0):
    """old leather: darker hollows, copper-brown rubbed edges and short scratches"""
    q=px(p); f=p.curv(3)*K*400; n1=noise(q@_Q1*[1,1,.45],.16,s); n2=noise(q@_Q2*[.45,1,1],.15,s+3); g=noise(q,.035,s+5)*.5+.5; l=np.maximum(np.exp(-(n1/.045)**2)*(noise(q,.06,s+7)>.05),np.exp(-(n2/.045)**2)*(noise(q,.06,s+8)>.12)); e=np.clip(p.curv(3)*4-.15+.3*n1,0,1)
    m=np.clip(.62*l*g+.55*e,0,.8)*amt; p.col=lerp(p.col*(.78+.5*g+.22*noise(q,.4,s+9))[:,None],TRIM*1.05,m[:,None]); p.rough=np.clip(p.rough+.12*(g-.5)-.12*m,.35,.95); return p
def meander(u,v):
    """stepped key sign in a unit square, >0 on the raised line"""
    pts=[(-.86,-.45),(-.86,.0),(-.5,.0),(-.5,.55),(.5,.55),(.5,.0),(.86,.0),(.86,-.45),(.22,-.45),(.22,.12),(-.22,.12),(-.22,-.45),(-.86,-.45)]; d=np.full(np.shape(u),9.)
    for (a,b),(c,e) in zip(pts[:-1],pts[1:]): L=(c-a)**2+(e-b)**2; t=np.clip(((u-a)*(c-a)+(v-b)*(e-b))/L,0,1); d=np.minimum(d,np.maximum(np.abs(u-a-t*(c-a)),np.abs(v-b-t*(e-b))))
    return d
def plate(c,X,Y,hx,hy,th,bone,name='plate',fn=None,col=BRZ,metal=.95,rough=.36,n=None,rnd=3.):
    """bronze plate: relief fn(u,v) in px, u,v in -1..1; darker in the depths"""
    c,X,Y=A(*c),nrm(A(*X)),nrm(A(*Y)); Z=np.cross(X,Y); nu=int(hx*2/ .8)+4; nv=int(hy*2/.8)+4; u,v=np.meshgrid(np.linspace(-1,1,nu),np.linspace(-1,1,nv),indexing='ij'); h=np.zeros(u.shape) if fn is None else fn(u,v); P=c+X*(u*hx)[...,None]+Y*(v*hy)[...,None]+Z*(h)[...,None]
    hh=np.clip((h-h.min())/max(np.ptp(h),1e-6),0,1); cc=lerp(BRD,np.asarray(col),(.25+.75*hh)[...,None]) if fn is not None else col; return sheet(P*K,th*K,col=cc,metal=metal,rough=rough,bone=bone,name=name)
def knit(P,arc,L,w=6.2,h=5.0):
    """thick knitted wool: rows of V stitches"""
    a=arc+.8*noise(P,.12,1); l=L+.8*noise(P,.12,2); u=(a/w)%1; v=(l/h-np.abs(u-.5)*1.5)%1; return 1.25*np.clip(np.sin(np.pi*v),0,1)**.55*np.clip(np.sin(np.pi*((u*2)%1)),0,1)**.4-.6
def solve(R,ph,zf,lo=0.,hi=620.):
    """length at which the surface reaches height zf(point)"""
    lo=np.full(np.shape(ph),lo); hi=np.full(np.shape(ph),hi)
    for _ in range(26): m=(lo+hi)/2; P=R.at(ph,m); up=P[...,2]>zf(P,ph); lo=np.where(up,m,lo); hi=np.where(up,hi,m)
    return lo
def grain(P,s=0,a=1.): return a*(.8*noise(P,.09,s)+.5*noise(P,.22,s+3)+.25*noise(P,.5,s+5))
def leather(P,s=0,a=1.): n=noise(P@_Q1,.10,s); return a*(-.9*np.exp(-(n/.10)**2)+.5*noise(P,.05,s+2)+.35*noise(P@_Q2,.33,s+4))
_Q1,_Q2=[np.linalg.qr(np.random.default_rng(q).normal(size=(3,3)))[0] for q in(3,8)]
def hand(w,s,vox,fist=True,sc=1.):
    """human hand hanging from wrist w, palm towards the body, closed around a haft that runs along X; s = side"""
    g=S3(w+A(-44,-48,-100)*sc,w+A(56,34,34)*sc,vox); q=lambda x,y,z:w+A(x,s*y,z)*sc; C=lambda a,b,r,r2=None,k=4:g.cap(q(*a),q(*b),r*sc,(r if r2 is None else r2)*sc,k)
    C((0,0,30),(0,0,0),19,16.5); C((0,0,2),(4,2,-22),16,19,8); g.ell(q(5,2,-33),A(27,12.5,25)*sc,10); g.ell(q(24,-4,-24),A(13,11,17)*sc,10)
    for i,(x,l,r) in enumerate(((26,1.,7.6),(12,1.08,8.),(-2.,1.02,7.7),(-15,.86,6.9))):
        a=(x*.92+3,5,-42); b=(x+4,8.5,-55-3*l); c=(x*1.02+4,1.5,-73*l-5*(1-l)-2); d=(x*1.0+5,-14,-76*l-3); e=(x*.98+5,-23,-63*l-6)
        C(a,b,8.2,r+.8,6); g.ell(q(*b),A(r+1.4,r+1.,r+1.)*sc,2); C(b,c,r*.97,r*.93,2.5); g.ell(q(*c),A(r+.5,r+.6,r+.5)*sc,2); C(c,d,r*.92,r*.88,2.5); C(d,e,r*.88,r*.74,2.5)
    C((25,-2,-16),(39,-11,-36),11,8.6,8); g.ell(q(39,-11,-36),A(9,9,9)*sc,3); C((39,-11,-36),(35,-24,-52),8,7.,3)
    for x in(24,10,-4,-16): C((x*.75+3,12.5,-16),(x*.95+3,14,-44),1.3,1.6,4)       # tendons
    g.band(lambda P:.22*grain(P,3)+.4*np.exp(-((P[:,2]-w[2]+4)/5)**2)*np.sin(P[:,2]*1.3)); return g
def grip(w,s,sc=1.): return w+A(5,-s*9.5,-58)*sc
