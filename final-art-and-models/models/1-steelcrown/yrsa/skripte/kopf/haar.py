"""Yrsa's hair after the sheet: a closed surface whose grid lines run with the strands (hairline -> gathering point), loose wavy locks, single hairs, braid. metres, y up, z front"""
from basis import *; from scipy.interpolate import PchipInterpolator as Pc, CubicSpline; from scipy import ndimage as nd
import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
Yv=lambda v:(895-v)*K-HY; Zs=lambda u:(65-u)*K-HZ      # sheet panel pixels -> head metres (side view)
# envelope from the three outlines of the sheet: height, half width, front, back
SK=.000427; EY=.02416      # head sheet yrsa-koepfe.png: metres per pixel, height of the eye line (y 355)
Hy=lambda p:EY-(p-355)*SK; Hz=lambda p:.126-(p-566)*SK
E_=np.array([[37,8,800,905],[44,30,775,925],[66,80,742,958],[88,118,696,997],[110,139,664,1030],[132,160,645,1050],[154,176,635,1062],[176,190,631,1072],[198,198,632,1082],[220,203,634,1090],[242,206,636,1099],[264,209,638,1106],[286,213,640,1110],[308,214,642,1111],[330,212,644,1111],[352,208,646,1110],[374,203,650,1108],[396,197,655,1105],[418,190,662,1098],[440,182,670,1093],[462,172,680,1088],[484,160,690,1082],[506,148,700,1074],[528,137,710,1064],[550,128,720,1056],[590,114,740,1040],[650,100,760,1022]],float)
C0=np.array([0,Hy(330),-.012])
def env(D):
    """distance from C0 to the envelope along directions D"""
    lo,hi=np.full(len(D),.01),np.full(len(D),.2)
    for _ in range(26):
        m=(lo+hi)/2; p=C0+D*m[:,None]; v0=355-(p[:,1]-EY)/SK; v=np.clip(v0,37,650); w=np.interp(v,E_[:,0],E_[:,1])*SK; a=Hz(np.interp(v,E_[:,0],E_[:,2])); b=Hz(np.interp(v,E_[:,0],E_[:,3])); zc=(a+b)/2; h=(a-b)/2; f=(np.abs(p[:,0])/w)**2.25+(np.abs(p[:,2]-zc)/h)**2.25; out=(f>1)|(v0<37); hi=np.where(out,m,hi); lo=np.where(out,lo,m)
    return (lo+hi)/2
LINE=np.array([[655,183],[663,190],[675,208],[690,235],[716,277],[745,320],[778,356],[812,384],[826,364],[846,334],[874,315],[906,315],[932,332],[943,374],[940,430],[938,480],[944,530],[960,580],[982,636],[1000,672]],float)
GP=np.array([.001,Hy(352),Hz(1112)])
class Kappe:
    def __init__(s,P,F,seed=4):
        s.t=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(i) for i in f) for f in F]); r=np.random.default_rng(seed); s.g=r.normal(size=(64,512)); s.g2=r.normal(size=(256,1024)); s.r=r
        L=np.c_[Hz(LINE[:,0]),Hy(LINE[:,1])]; q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; q/=q[-1]; k=np.linspace(0,1,220); zy=np.stack([Pc(q,L[:,i])(k) for i in(0,1)],1); X=[]
        for i,(z,y) in enumerate(zy):
            h=s.t.ray_cast(Vector((.2,y,z)),Vector((-1,0,0))); X.append(h[0].x if h[0] is not None else np.nan)
        X=np.array(X); X[:3]=[0,.004,.008]; ok=np.isfinite(X); X=np.interp(k,k[ok],X[ok]); lim=np.interp(k,[0,.12,.36,.44,.5,.62,.7,.85,1],[.01,.045,.078,.079,.0785,.079,.074,.058,0]); X=np.minimum(X,lim); X[-1]=0; X=nd.gaussian_filter1d(X,2,mode='nearest'); X[0]=0; X[-1]=0
        # how far the skin lies from the middle, for every direction: hair must never sink below it at brow and crown
        th=np.linspace(-np.pi/2,np.pi/2,91); ph=np.linspace(-np.pi,np.pi,181); s.R0=np.zeros((91,181))
        for i,a in enumerate(th):
            for j,b in enumerate(ph): h=s.t.ray_cast(Vector(C0),Vector((np.cos(a)*np.sin(b),np.sin(a),np.cos(a)*np.cos(b)))); s.R0[i,j]=h[3] if h[0] is not None else 0
        s.k=k; s.H=np.c_[X,zy[:,1],zy[:,0]]
        # the skin hit from the front near the middle
        for i in range(60):
            h=s.t.ray_cast(Vector((s.H[i,0],s.H[i,1],.3)),Vector((0,0,-1)))
            if h[0] is not None and i<40: w=sst(40,15,i); s.H[i,2]=s.H[i,2]*(1-w)+h[0].z*w
    def noise(s,a,b,fa,fb,o=0,g=None):
        g=s.g2 if g is None else g; return nd.map_coordinates(g,[np.asarray(a)*fa+o*37.3,np.asarray(b)*fb+o*11.7],order=3 if np.size(a)<2e5 else 1,mode='wrap')
    def locks(s,T,S):
        """T perimeter -1..1 (her right .. left), S along 0..1 -> height -1..1 of the big locks, shade per lock, position in lock"""
        best=None
        for o,(N,am,wf) in enumerate(((13,.030,1.6),(19,.022,2.3),(30,.013,3.1))):
            w=am*1.5*np.sin(S*wf*6.28+s.noise(T,0*S,5,1,o)*1.6)*sst(0,.3,S)+.030*s.noise(T,S,2.2,2.2,o+4)*sst(0,.35,S); q=(T+w)*N+.4*s.noise(T,0*S,3,1,o+8); i=np.floor(q); f=q-i; rnd=nd.map_coordinates(s.g2,[i*3.7+o*50,0*i+o],order=0,mode='wrap'); h=(1-(2*f-1)**2)**.6*(.75+.25*np.tanh(rnd))+.24*np.tanh(rnd)+.30*np.sin(S*(3.5+rnd)+rnd*9)*sst(0,.2,S)-(0,.16,.34)[o]
            if best is None: best=[h,rnd,f,i+100*o]
            else: m=h>best[0]; best=[np.where(m,x,y) for x,y in zip((h,rnd,f,i+100*o),best)]
        return best
    def at(s,T,S,lift=0.,relief=1.,jag=1.):
        T=np.asarray(T,float); S=np.asarray(S,float); a=np.abs(T); H=np.stack([np.interp(a,s.k,s.H[:,i]) for i in range(3)],-1); H[...,0]*=np.sign(T)
        S0=-.018*jag*(.5+.9*s.noise(T,0*T,1,170,3)); S=S0*(1-S)**3+S
        d=H-C0; r0=np.linalg.norm(d,axis=-1); d0=d/r0[...,None]; g=GP-C0; d1=g/np.linalg.norm(g); om=np.arccos(np.clip((d0*d1).sum(-1),-1,1)); so=np.maximum(np.sin(om),.05)
        D=unit(d0*(np.sin((1-S)*om)/so)[...,None]+d1*(np.sin(S*om)/so)[...,None])
        # strands do not run straight: they sag over the temple and swing
        side=unit(np.cross(d1,D)); D=unit(D+side*((.035*np.sin(S*5.5+a*7)+.045*s.noise(T,S,2.,1.6,20))*np.sin(np.pi*np.clip(S,0,1)))[...,None])
        vb=.30*np.tanh(a/.05)*np.exp(-(a/.30)**2)*np.sin(np.pi*np.clip(S*1.5+.02,0,1)); D=unit(D+np.stack([np.sign(T)*vb,.25*vb*0,0*vb],-1))
        R=env(D.reshape(-1,3)).reshape(a.shape); oh=sst(.24,.36,a)*sst(.72,.58,a); k=(sst(-.02,.20,S)*.62+.38*sst(0,.42,S))*(1-oh)+oh*sst(-.03,.50,S); mitte=np.exp(-(a/.035)**2)*sst(.62,.05,S); r=(r0-.0006)*(1-k)+R*k
        h,rn,f,i=s.locks(T,S); amp=.0115*sst(.0,.16,S)*sst(1.,.86,S)*(1+.5*sst(.16,.3,a)*sst(.62,.45,a)); r=r+relief*amp*(h-.55)-mitte*.0025
        rs=nd.map_coordinates(s.R0,[(np.arcsin(np.clip(D[...,1],-1,1))/np.pi+.5)*90,(np.arctan2(D[...,0],D[...,2])/(2*np.pi)+.5)*180],order=1); w=sst(.52,.40,a); r=np.where(w>0,np.maximum(r,(rs+.0002+.0030*sst(.0,.07,S)*(.65+.35*h))*w),r)+lift; r=r-.010*sst(.93,1.,S)
        return C0+D*r[...,None]
    def grid(s,nt,ns,relief=1.):
        tq=np.linspace(-1,1,nt); sq=np.linspace(0,1,ns)**1.12; T,S=np.meshgrid(tq,sq,indexing='ij'); P=s.at(T,S,0.,relief).reshape(-1,3); i=(np.arange(nt-1)[:,None]*ns+np.arange(ns-1)[None]).ravel(); F=np.concatenate([np.stack([i,i+ns,i+ns+1],1),np.stack([i,i+ns+1,i+1],1)]); return P,F[:,::-1] if out_(P,F) else F,np.stack([(T.ravel()+1)/2,S.ravel()],1)
def out_(P,F): t=P[F]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); return (n*(t.mean(1)-C0)).sum()<0
def tube(path,w,seg,seed=0,flat=.24,taper=.04,sides=4,start=.06):
    """closed lock with a lens-shaped section; UV u across 0..1, v along"""
    p=np.array(path); q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; L=q[-1]; k=np.linspace(0,1,seg+1); p=CubicSpline(q/L,p)(k); T=unit(np.gradient(p,axis=0)); N=unit(p-C0); N=unit(N-T*(N*T).sum(1)[:,None]); B=np.cross(T,N); w=np.interp(k,np.linspace(0,1,len(w)),w) if np.ndim(w) else w; ww=w*.5*np.minimum(1,start+(1-start)*sst(0,.18,k))*(1-(1-taper)*sst(.4,1,k)); an=np.arange(sides)/sides*2*np.pi; R=p[:,None]+B[:,None]*(np.cos(an)[None,:,None]*ww[:,None,None])+N[:,None]*(np.sin(an)[None,:,None]*ww[:,None,None]*flat)
    V=R.reshape(-1,3); r=np.random.default_rng(seed); u0=r.uniform(0,.75); U=np.stack([np.broadcast_to(u0+.25*np.abs(((np.arange(sides)/sides*2+.5)%2)-1),(seg+1,sides)),np.broadcast_to(k[:,None],(seg+1,sides))],-1).reshape(-1,2); F=[]
    for i in range(seg):
        for j in range(sides): a,b,c,d=i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j; F+=[[a,b,c],[a,c,d]]
    F=np.array(F); t=V[F]; nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); cm=p[F[:,0]//sides]; F=F[:,::-1] if (nn*(t.mean(1)-cm)).sum()<0 else F; return V,F,U
class Zopf:
    """three loose strands down the back, over her right shoulder to the chest"""
    MID=np.array([[.000,Hy(362)+.004,Hz(1098)+.012],[-.012,Hy(410),Hz(1112)],[-.032,Hy(475),Hz(1112)],[-.070,Yv(106),Zs(113)],[-.094,Yv(121),Zs(100)],[-.105,Yv(131),Zs(84)],[-.106,Yv(136),Zs(68)],[-.099,-.150,.058],[-.091,-.176,.102],[-.087,-.215,.130],[-.084,-.260,.160],[-.081,-.310,.173],[-.079,-.360,.169],[-.075,-.405,.160]])
    def __init__(s):
        q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.MID,axis=0),axis=1))]; s.L=q[-1]; s.cs=CubicSpline(q/s.L,s.MID); k=np.linspace(0,1,400); p=s.cs(k); T=unit(np.gradient(p,axis=0)); o=np.array([[0,.0,-1.],[-.25,.1,-1],[-.75,.5,-.6],[-.45,.9,.1],[-.5,.45,.75],[-.25,.1,1],[-.2,0,1]]); ko=[0,.18,.32,.42,.53,.68,1]; N=np.stack([np.interp(k,ko,o[:,i]) for i in range(3)],1); N=nd.gaussian_filter1d(N,12,axis=0,mode='nearest'); N=unit(N-T*(N*T).sum(1)[:,None]); s.kk,s.p,s.N,s.B=k,p,N,np.cross(T,N)
    def strand(s,j,k):
        f=lambda A:np.stack([np.interp(k,s.kk,A[:,i]) for i in range(3)],1); p,N,B=f(s.p),unit(f(s.N)),unit(f(s.B)); w=np.interp(k,[0,.06,.25,.6,.9,1],[.5,.75,1.02,1.,.85,.6]); ph=2*np.pi*(k*s.L/.128+j/3); return p+B*(np.sin(ph)*.0165*w)[:,None]+N*(np.sin(2*ph)*.0085*w)[:,None],w*.0152*np.interp(k,[0,.03,.95,1],[.7,1,1,.45]),N,B,ph
    def mesh(s,nk,ns):
        VV=[];FF=[];UU=[];n=0; k=np.linspace(0,1,nk); r=np.random.default_rng(3)
        for j in range(3):
            c,rad,N,B,ph=s.strand(j,k); T=unit(np.gradient(c,axis=0)); n1=unit(N-T*(N*T).sum(1)[:,None]); b1=np.cross(T,n1); a=np.linspace(0,2*np.pi,ns+1); ru=1+.09*np.sin(a[None]*3+k[:,None]*30+j)+.07*np.sin(a[None]*5-k[:,None]*47+2*j); ru[:,-1]=ru[:,0]
            P=c[:,None]+(b1[:,None]*np.cos(a)[None,:,None]*1.12+n1[:,None]*np.sin(a)[None,:,None]*.88)*(rad[:,None]*ru)[...,None]; U=np.stack(np.broadcast_arrays(((a/(2*np.pi))[None]+j)/3,k[:,None]),-1); i=(np.arange(nk-1)[:,None]*(ns+1)+np.arange(ns)[None]).ravel(); F=np.concatenate([np.stack([i,i+1,i+ns+2],1),np.stack([i,i+ns+2,i+ns+1],1)]); P=P.reshape(-1,3); t=P[F]; nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); cm=np.repeat(c,ns+1,0)[F[:,0]]
            if (nn*(t.mean(1)-cm)).sum()<0: F=F[:,::-1]
            VV.append(P);FF.append(F+n);UU.append(U.reshape(-1,2)); n+=len(P)
        return np.concatenate(VV),np.concatenate(FF),np.concatenate(UU)
def locken(kp,l,seed=21):
    """separate locks over the dark base, three layers, all running from the hairline to the gathering point: list of (path, width)"""
    r=np.random.default_rng(seed); out=[]; tt=np.linspace(-.97,.97,801); dens=.42*tt+.16*np.tanh(tt/.13); inv=lambda u:np.interp(u,(dens-dens[0])/(dens[-1]-dens[0]),tt)
    for lay,(n,w,h,fl) in enumerate((((46,1.75,-.0012,.30),(64,1.15,.0002,.34),(70,.62,.0018,.40)),((26,1.9,.0002,.30),(30,1.1,.0020,.34)),((16,2.,.0004,.30),))[l]):
        for i in range(n):
            u=np.clip((i+.5+r.uniform(-.25,.25)+.5*(lay%2))/n,0,1); T0=inv(u); dT=(inv(min(u+.5/n,1))-inv(max(u-.5/n,0)))/2; s0=r.uniform(0,.03) if lay<1 or r.random()<.6 else r.uniform(.05,.35); s1=r.uniform(.93,.97) if lay<1 or r.random()<.6 else r.uniform(.65,.9); m=(15,10,7)[l]; k=np.linspace(0,1,m); S=s0+(s1-s0)*k; ph=r.uniform(0,6.28); sw=np.clip(dT*9,.3,1.); T=T0+sw*(r.uniform(.006,.018)*np.sin(ph+S*r.uniform(4,8))*sst(0,.25,S)+r.uniform(-.025,.025)*S); T=np.clip(T,-1,1)
            lift=(h+r.uniform(-.0006,.0009))*sst(0,.18,k)*sst(1.02,.80,k)+.0011*np.sin(ph*2+S*r.uniform(6,11))*sst(0,.3,k)*sst(1,.7,k); p=kp.at(T,S,lift,.75,.4); e=np.linalg.norm(kp.at(np.clip(T+dT,-1,1),S,0.,.0,0.)-kp.at(np.clip(T-dT,-1,1),S,0.,.0,0.),axis=1); ww=np.clip(e*w*r.uniform(.8,1.2),.0022,.030); d=unit(p[0]-p[1]); p[0]=p[0]+d*.002-unit(p[0]-C0)*.0022; out.append((p,ww,fl))
    return out
def lose(kp,zo,seed=9):
    """loose locks and single hairs: list of (path, width, kind)"""
    r=np.random.default_rng(seed); out=[]
    def auf(T0,s0,s1,lift,wave,m=12,dT=0.):
        k=np.linspace(0,1,m); ph=r.uniform(0,6.28); S=s0+(s1-s0)*k; T=T0+dT*k+wave*np.sin(ph+k*(s1-s0)*r.uniform(8,13)); return kp.at(np.clip(T,-1,1),S,lift*np.sin(np.pi*np.clip(k*.94+.03,0,1))**.7-.0010,.55,0.)
    for i in range(60):      # strands lying on the hair, wavy, all lengths, thin ones prevail
        s0=r.uniform(-.0,.55); ln=r.uniform(.25,.6); out.append((auf(r.uniform(-.97,.97),s0,min(s0+ln,.97),r.uniform(.0004,.0020),r.uniform(.008,.03),dT=r.uniform(-.03,.03)),float(np.clip(.0010+.0050*r.beta(1.0,2.6),0,.0052)),'auf'))
    for i in range(340):     # roots: short fine hairs grow out of the skin in front of the edge and run into the hair, so the edge is never a line
        T0=r.uniform(-.60,.60); k=np.linspace(0,1,7); q=kp.at(np.clip(T0+r.uniform(-.015,.015)*k,-1,1),np.linspace(.0,r.uniform(.08,.20),7),.0006+r.uniform(.0002,.0016)*np.sin(np.pi*k)**.8,.4,0.); d=unit(q[0]-q[2]); q0=q[0]+d*r.uniform(.002,.009); u=unit(q0-C0); h=kp.t.ray_cast(Vector(C0),Vector(u)); q[0]=C0+u*(h[3]-.0002) if h[0] is not None else q0; q[1]=(q[1]*2+q[0]+q[2]*1)/4+unit(q[1]-C0)*.0008; out.append((q,r.uniform(.0004,.0013),'wurzel'))
    for s in(-1,1):
        for i in range(26):    # waves that stand off at the temple and over the ear
            s0=r.uniform(.05,.4); out.append((auf(s*r.uniform(.2,.62),s0,s0+r.uniform(.2,.45),r.uniform(.002,.006),r.uniform(.004,.014),dT=s*r.uniform(-.01,.05)),r.uniform(.0009,.0028),'welle'))
    def haengt(p,e,L,wave,curl,off,g=1.):
        m=12; k=np.linspace(0,1,m); ph=r.uniform(0,6.28); e=unit(np.array(e,float)); b=np.cross(e,[0,1,0]); y=L*k; return p+e*(off*np.sin(np.pi*np.minimum(k*.8,1))+wave*np.sin(ph+y*curl)*k**.6)[:,None]+b*(wave*np.cos(ph+y*curl*.9)*k**.6)[:,None]+np.array([0,-1,0.])*(y*g)[:,None]
    for s in(-1,1):
        for i in range(24):     # before and over the ear, falling beside the jaw
            T0=s*r.uniform(.26,.56); p=kp.at(np.array([T0]),np.array([r.uniform(.0,.10)]),-.001)[0]; out.append((haengt(p,(s*1.,0,r.uniform(-.5,.35)),r.uniform(.05,.12),r.uniform(.002,.006),r.uniform(55,100),r.uniform(.004,.012)),r.uniform(.0006,.0022),'schlaefe'))
        for i in range(8):     # behind the ear, nape
            T0=s*r.uniform(.66,.95); p=kp.at(np.array([T0]),np.array([r.uniform(.05,.5)]),-.001)[0]; out.append((haengt(p,(s*.8,0,-.7),r.uniform(.05,.11),r.uniform(.003,.007),r.uniform(50,90),r.uniform(.004,.013)),r.uniform(.0009,.0026),'nacken'))
        for i in range(8):     # thin ones into the forehead
            T0=s*r.uniform(.05,.22); p=kp.at(np.array([T0]),np.array([.03]),0)[0]; out.append((haengt(p,(s*.75,0,.65),r.uniform(.02,.055),.002,70,r.uniform(.003,.006)),r.uniform(.0005,.0009),'stirn'))
        for i in range(34):    # single flying hairs on the outline
            s0=r.uniform(.02,.7); T0=s*r.uniform(.02,.95); ln=r.uniform(.12,.3); out.append((auf(T0,s0,min(s0+ln,.98),r.uniform(.006,.015),r.uniform(.01,.03),9,s*r.uniform(-.05,.05)),r.uniform(.0004,.0008),'flug'))
    for i in range(90):        # the braid is rough: tufts
        j=r.integers(3); a=r.uniform(.04,.86); k=np.linspace(a,a+r.uniform(.05,.12),8); c,rad,N,B,ph=zo.strand(j,np.clip(k,0,1)); th=r.uniform(-.6,3.7); q=np.linspace(0,1,8); mid=np.stack([np.interp(k,zo.kk,zo.p[:,i]) for i in range(3)],1); e=unit(N*np.sin(th)+B*np.cos(th)+unit(c-mid+1e-9)*.9); out.append((c+e*(rad*.92+r.uniform(.003,.013)*q**1.6)[:,None]-np.array([0,1,0])*(.004*q*q)[:,None],r.uniform(.0006,.0026),'zopf'))
    return out
