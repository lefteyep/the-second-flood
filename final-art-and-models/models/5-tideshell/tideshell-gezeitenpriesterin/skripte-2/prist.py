"""Gezeitenpriesterin der Tideshell, gemessen an bilder/v4/keel/einheiten/entwuerfe/gezeitenpriesterin.png (1672 x 941).
Blattpunkte: f vorwaerts, d zu ihrer Linken, y Bildhoehe (Boden 911). Haltung wie auf dem Blatt. python prist.py -> teile.pkl"""
import os,sys,pickle,numpy as np
import ek; from ek import *
from scipy.spatial import cKDTree
ek.Q=float(os.environ.get('Q','1')); QQ=ek.Q; KS=.00233; GY=911.; FX,SX,BX=224.,585.,937.
g_=lambda x,s:np.exp(-(np.asarray(x,float)/s)**2)
def P3(f,d,y): f,d,y=np.broadcast_arrays(*[np.asarray(a,float) for a in(f,d,y)]); return np.stack([f*KS,d*KS,(GY-y)*KS],-1)
def grid(nu,nv,u0=0.,u1=1.,v0=0.,v1=1.,wrap=False): nu,nv=max(8,int(nu*QQ)),max(6,int(nv*QQ)); return np.meshgrid(np.linspace(u0,u1,nu,endpoint=not wrap),np.linspace(v0,v1,nv),indexing='ij')
TEAL=hexc('#0c5a49'); LEA=hexc('#4a372a'); ROPE=hexc('#84745c'); SHELL=hexc('#b5a48c'); HAIR=hexc('#6b6663'); SKIN=hexc('#b08468'); IRON=hexc('#55504b'); WEED=hexc('#5d5423'); WOOD=hexc('#4b382a')
parts=[]
def add(*p): parts.extend(p); return p[-1]
def tint(p,c,amt=.2,f=25.,s=0): p.col=np.clip(np.asarray(c)*(1+amt*fbm(p.v,f,3,s)+.10*noise(p.v,f*9,s+3))[:,None],0,1); return p
def edge(P,wu=False):
    lu=np.r_[np.zeros((1,P.shape[1])),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=-1),0)]; lv=np.c_[np.zeros((P.shape[0],1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=-1),1)]; e=np.minimum(lv,lv[:,-1:]-lv); return (e if wu else np.minimum(e,np.minimum(lu,lu[-1:]-lu)))/KS
rim=lambda e,a=3.: sst(a,a-1.,e)
def leather(p,s=0,k=1.): tint(p,LEA*k,.35,30,s); p.rough[:]=.62; return p
def push(p,D): p.v=p.v+p.normals()*np.asarray(D)[:,None]*KS; return p
# ---------------------------------------------------------------- Rumpf und Rock
YY=[255,268,285,300,330,362,383,405,430,470,520,570,620,680,740,800,850]
WW=[30,40,60,63,62,59,57,60,70,82,92,97,102,109,118,125,130]
FF=[40,48,57,61,64,64,63,64,68,68,68,70,73,79,84,88,90]
BB=[16,28,42,48,52,52,50,52,62,74,84,90,95,99,102,105,108]
def body(t,y,o=0.,e=2.2):
    c,s=np.cos(t),np.sin(t); w,f,b=crv(y,YY,WW)+o,crv(y,YY,FF)+o,crv(y,YY,BB)+o; q=np.where(c>0,f,b); r=(np.abs(c/q)**e+np.abs(s/w)**e)**(-1/e); return P3(r*c,r*s,y)
def falten(t,y,n=17,s=0.):
    tt=t+.10*np.sin(3*t+1+s)+.045*np.sin(7*t+2*s)+.02*np.sin(y*.012+t*5); h=np.abs(np.cos(n/2*tt))**.75; kl=.35*np.sin(n*1.7*tt+y*.01+s); return (1.35*h-.75)*(.8+.35*np.sin(tt*2.3+s))+kl*.35
def zotte(t,seed,big=42.,n=11):
    rg=np.random.default_rng(seed); r=3.2*np.sin(t*23+seed)+2.6*np.sin(t*51+2*seed)+2.2*np.sin(t*97+seed)
    for c,w,h in zip(rg.uniform(-np.pi,np.pi,n),rg.uniform(.012,.045,n),rg.uniform(.35,1,n)*big): r=r-h*np.exp(-np.abs(((t-c+np.pi)%(2*np.pi)-np.pi)/w)**1.6)
    return r
def robe():
    t,v=grid(900,300,-np.pi,np.pi,wrap=True); y=lerp(258,412,v); wr=1.6*np.sin(y*.21+2*np.sin(3*t))*sst(300,370,y)+1.6*np.sin(9*t+y*.03)*sst(380,350,y); p=sheet(body(t,y,wr-1),4*KS,0.,wu=True,c=P3(5,0,330),bone='chest',name='robe'); tint(p,A(.27,.27,.27),.2); p.team[:]=1; p.rough[:]=.88; add(p)
    t,v=grid(2000,900,-np.pi,np.pi,wrap=True); hem=842+zotte(t,3,64.,22)+7*np.sin(2*t)+5*np.sin(5*t+1); y=lerp(384,hem,v); am=12.*sst(388,560,y)+4.*sst(600,840,y); knit=.5*noise(body(t,y).reshape(-1,3),170,5).reshape(t.shape)
    P=body(t,y,falten(t,y)*am); p=sheet(P,4.5*KS,(knit+.8*fbm(P.reshape(-1,3),14,3,2).reshape(t.shape))*KS,wu=True,c=P3(5,0,600),bone='hips',name='rock',icol=A(.03,.03,.03)); tint(p,A(.27,.27,.27),.2); p.team[:len(p.v)//2]=1; dh=np.r_[(hem-y).ravel()]*2 if False else np.r_[(hem-y).ravel(),(hem-y).ravel()]; k=np.clip(sst(150,30,dh+55*fbm(p.v*A(1,1,.5),13,4,6))+np.r_[0*y.ravel(),0*y.ravel()+1],0,1)*np.clip(.8+.5*fbm(p.v,30,3,6),0,1); p.team*=1-.85*k; p.col=lerp(p.col,hexc('#5a5347')*(1+.5*noise(p.v,50,4))[:,None],(.92*k)[:,None]); p.rough[:]=.9; mm=len(p.v)//2; ho=np.r_[(fbm(p.v[:mm],24,3,31)+.10*fbm(p.v[:mm],120,2,8)),]; ho=np.r_[ho,ho] if len(p.v)==2*mm else np.r_[ho,ho,np.zeros(len(p.v)-2*mm)]; loch=(ho>.40+.30*sst(20,95,dh))&(dh<95)&(dh>5); p.f=p.f[~loch[p.f].any(1)]; add(p)
    t,v=grid(700,240,-np.pi,np.pi,wrap=True); y=lerp(212,270,v); fo=2.6*np.sin(2*np.pi*(y-212)/13.5+.8*np.sin(2*t)+.5*np.sin(5*t))*sst(0,.12,v); o=lerp(0,9,sst(.6,1,v)); P=P3(22+(28+fo+o)*np.cos(t)-2*sst(.7,0,v),(24+fo+o)*np.sin(t),y+5*np.cos(t)*sst(.5,0,v)); p=sheet(P,4*KS,.5*np.sin(t*90)*np.sin(y*1.3)*KS,wu=True,c=P3(22,0,240),bone='neck',name='kragen',icol=A(.03,.03,.03)); tint(p,A(.27,.27,.27)); p.team[:len(p.v)//2]=1; p.rough[:]=.88; add(p)
def platte():
    u,v=grid(760,640,-1,1); y=lerp(268+9*np.abs(u)**2.2-3*np.cos(u*3),366-13*np.abs(u)**3+1.6*np.sin(u*17),v); t=u*lerp(.98,1.12,v)*(1-.10*sst(.35,0,v)); t=t*lerp(.60,.80,sst(0,.42,v)); P=body(t,y,lerp(2.6,6.5,sst(0,.35,v))+1.5*np.cos(u*1.4),lerp(2.2,2.7,sst(0,.4,v))); e=edge(P); q=P.reshape(-1,3); r=ridged(q+.02*noise(q,9,3)[:,None],13,2,5).reshape(u.shape); cr=sst(.90,.985,r); D=.9*fbm(q,12,4,4).reshape(u.shape)+.5*fbm(q,60,3,8).reshape(u.shape)+1.2*rim(e,3.5)-1.5*cr
    p=sheet(P,7*KS,D*KS,c=P3(0,0,320),bone='chest',name='platte'); tint(p,SHELL,.18,22,3); k=np.r_[cr.ravel(),0*cr.ravel()]; p.col=lerp(p.col,hexc('#7a5a2c'),(.8*k)[:,None]); p.rough[:]=.62; add(p); platte.P=P
def niete(c,n,r,bone,name='niete',col=IRON):
    n=nrm(np.asarray(n,float)); x=nrm(np.cross(n,A(0,.3,1))); z=np.cross(n,x); a,h=np.meshgrid(np.linspace(0,2*np.pi,10,endpoint=False),np.linspace(0,1,5),indexing='ij'); rr=np.cos(h*np.pi/2)*r*KS; V=np.asarray(c)+x*(rr*np.cos(a))[...,None]+z*(rr*np.sin(a))[...,None]+n*(np.sin(h*np.pi/2)*r*.7*KS)[...,None]; return tint(Part(V.reshape(-1,3),grid_f(10,5,True),col,.45,.7,bone=bone,name=name).orient(),col,.2,50)
def seepocke(c,n,r,bone,s=0):
    n=nrm(np.asarray(n,float)); x=nrm(np.cross(n,A(.1,.3,1))); z=np.cross(n,x); a,h=np.meshgrid(np.linspace(0,2*np.pi,20,endpoint=False),np.linspace(0,1,9),indexing='ij'); pr=np.interp(h,[0,.55,.7,1],[1,.62,.42,.30])*(1+.08*np.cos(a*6+s)); hh=np.interp(h,[0,.55,.7,1],[-.2,.75,.80,.25]); V=np.asarray(c)+(x*(pr*np.cos(a))[...,None]+z*(pr*np.sin(a))[...,None]+n*hh[...,None])*r*KS; p=Part(V.reshape(-1,3),grid_f(20,9,True),SHELL,.7,bone=bone,name='seepocke').orient(); p.col=SHELL*np.interp(h.ravel(),[0,.6,.8,1],[.7,1.1,.7,.12])[:,None]; return p
def seil(path,r,bone,name='seil',pitch=3.4,col=ROPE,n=None):
    C=spline(np.asarray(path),500); L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum()/KS; n=int(max(40,L*1.1)); C=spline(np.asarray(path),n); T=nrm(np.gradient(C,axis=0)); up=A(.31,.2,.93); X=nrm(np.cross(T,up)); Y=np.cross(T,X); t=np.linspace(0,1,n); ph=t*L/(pitch*r)*2*np.pi/2; e=np.clip(np.minimum(t,1-t)*L/6,.35,1); out=[]
    for k in range(3):
        a=ph+k*2*np.pi/3; D=C+(X*np.cos(a)[:,None]+Y*np.sin(a)[:,None])*(.50*r*e*KS)[:,None]; p=tube(D,.60*r*KS,n,14,raw=True,bone=bone,name=name,disp=lambda tt,aa:.07*r*KS*np.cos(5*aa+tt*L*1.1)); tint(p,col,.28,60,int(L)+k); p.col*=(.82+.28*np.cos(5*p.a+p.t*L*1.1))[:,None]; p.rough[:]=.9; out.append(p)
    parts.extend(out[:2]); return out[2]
def schnalle(c,x,y,n,w,h,r,bone):
    q=np.array([[-1,-1],[1,-1],[1,1],[-1,1]],float); q=np.array([lerp(q[j],q[(j+1)%4],i/8) for j in range(4) for i in range(8)]); q*=(1-.10*(np.abs(q).min(1)**4))[:,None]; C=np.asarray(c)+(x*(q[:,:1]*w/2)+y*(q[:,1:]*h/2)+n*2)*KS; a=tint(tube(np.r_[C,C[:1]],r*KS,150,12,bone=bone,name='schnalle',metal=.8,rough=.42),IRON*1.3,.3,60); b=tint(tube(np.asarray(c)+(x*np.linspace(-w/2,w*.45,6)[:,None]+n*3)*KS,.6*r*KS,40,10,bone=bone,name='schnalle',metal=.8,rough=.42),IRON*1.3,.3,60); return a,b
def guertel():
    def ring(y0,h,o,s,tilt=lambda t:0*t):
        t,v=grid(1000,90,-np.pi,np.pi,-1,1,wrap=True); y=y0+tilt(t)+v*h; P=body(t,y0+0*y,o); P[...,2]=P3(0,0,y)[...,2]; p=sheet(P,4*KS,(.9*rim((1-np.abs(v))*h,2.2)+.4*fbm(P.reshape(-1,3),40,3,s).reshape(t.shape))*KS,wu=True,c=P3(5,0,y0),bone='hips',name='gurt'); add(leather(p,s,1.1)); return t
    ring(383,9.5,7,1); c=body(A(.0),A(383.),13)[0]; add(*schnalle(c,A(0,1,0),A(0,0,1),A(1,0,0),26,24,2.2,'hips'))
    for a in(-1.0,-.62,.55,.95,1.5,-1.6,2.2,-2.2): q=body(A(a),A(383.),11.5)[0]; add(niete(q,(q-P3(5,0,383))*[1,1,0],2.2,'hips'))
    ring(414,8.,11,2,lambda t:-9*np.cos(t)+4*np.sin(t))
    t=np.linspace(.35,2*np.pi+.35,40); add(seil(body(t,400+7*np.cos(t)*-1+3*np.sin(2*t),15.),5.8,'hips')); t=np.linspace(.35,2*np.pi+.35,40); add(seil(body(t,414-6*np.sin(t+.6)+5*np.cos(2*t),17.5),5.8,'hips'))
    for a0,a1,dp in((.45,1.75,46),(-1.75,.25,40),(1.9,3.0,34),(-3.0,-1.9,38)):
        a=np.linspace(a0,a1,14); u=np.linspace(-1,1,14); add(seil(body(a,410+dp*(1-u**2),17.+5*(1-u**2)),4.6,'hips'))
    K=body(A(.35),A(405.),22)[0]/KS
    k3=lambda *q:np.array([K+A(b,a,-c) for a,b,c in q])*KS      # (links, vor, tiefer)
    add(seil(k3((-14,-4,6),(-6,4,-9),(8,6,-8),(13,3,4),(2,7,11),(-11,5,5),(-9,2,-6),(6,-3,-10)),5.6,'hips')); add(seil(k3((-3,8,-10),(3,11,0),(0,9,11),(-3,5,16)),5.4,'hips'))
    e1=k3((0,4,8),(5,8,40),(12,9,80),(16,10,120),(19,12,158)); e2=k3((-4,3,8),(-3,8,36),(-1,9,70),(3,9,104)); add(seil(e1,5.4,'skirtF')); add(seil(e2,5.,'skirtF'))
    for q in(e1[-1],e2[-1]):
        for i in range(9): rg=np.random.default_rng(i+int(q[2]*1000)); d=rg.normal(size=2)*3.4; add(tint(tube(np.array([q+A(0,0,4)*KS,q+A(d[0]*.6,d[1]*.6,-8)*KS,q+A(d[0],d[1],-19-rg.uniform(0,8))*KS]),lambda t:(1.7-1.1*t)*KS,16,6,bone='skirtF',name='franse',rough=.9),ROPE*.9,.3,80,i))
def tang(path,w,bone,seed,name='tang'):
    C=spline(np.asarray(path),max(24,int(90*QQ))); n=len(C); T=nrm(np.gradient(C,axis=0)); rg=np.random.default_rng(seed); a=rg.uniform(0,6)+np.linspace(0,rg.uniform(2,5),n); x=np.cross(T,A(0,0,1)+.3*rg.normal(size=3)); x=nrm(x); y=np.cross(T,x); S=x*np.cos(a)[:,None]+y*np.sin(a)[:,None]; N=np.cross(T,S); u=np.linspace(-1,1,9); s=np.linspace(0,1,n); W=w*np.sin(np.pi*np.clip(s*.92+.08,0,1))**.6*(1+.30*np.sin(s*38+seed)); P=C[:,None]+S[:,None]*(u[None,:,None]*W[:,None,None]*KS)+N[:,None]*((np.sin(s*30+seed)[:,None]*u[None]**2*1.8)[...,None]*KS); p=sheet(P,1.8*KS,.5*(1-np.abs(u))[None]*KS,bone=bone,name=name); tint(p,WEED*rg.uniform(.7,1.25),.4,45,seed); p.rough[:]=.5; return p
def haenger(c,n,l,sp,bone,seed,out=A(1,0,0),k=0.):
    rg=np.random.default_rng(seed); c=np.asarray(c,float)
    for i in range(n):
        q=c+A(rg.normal()*.25,rg.normal(),0)*sp; L=l*rg.uniform(.45,1.05); w=np.array([q,q+A(k*.3,rg.normal()*3,L*.33),q+A(k*.7,rg.normal()*5,L*.66),q+A(k,rg.normal()*6,L)]); C=spline(w,40); add(tang(P3(*w.T),rg.uniform(1.6,2.4),bone,seed*50+i))
        m=int(L/15)
        for g in range(m):
            h=(g+.6)/m; b=C[int(h*39)]; sd=1 if g%2 else -1; ll=rg.uniform(17,30)*(1.1-.4*h); f_=rg.normal()*4; add(tang(P3(*np.array([b,b+A(f_*.5,sd*ll*.30,ll*.35),b+A(f_,sd*ll*.42,ll*.75),b+A(f_,sd*ll*.34,ll*1.15)]).T),rg.uniform(3.2,5.2),bone,seed*900+i*40+g))
# ---------------------------------------------------------------- Platten auf dem Ruecken
SL=dict(gross=(64,-80,12,335,36,20,.11,11),mittel=(-3,-61,64,194,33,13,.0,12),klein=(-61,-68,138,335,26,16,-.10,13))   # Mitte links, vor, oben, unten, halbe Breite, halbe Dicke, Neigung
def wuchs(D,Y,sx,wa,cd,w,y0):
    """Zuwachslinien einer Auster: Boegen um das Schloss unten innen, gewellt; 0..1 je Lage, 1 = Lippe"""
    sg=1 if cd>=0 else -1; q=(np.hypot((D*sg+w)*1.05,(y0-Y)*.62)+40*wa+7*sx)/20.; return q-np.floor(q)
def felsen(name,cd,f,y1,y0,w,th,lean,seed):
    lo=P3(f-th-12,cd-w-22,y0+10); hi=P3(f+th+12,cd+w+30,y1-12); g=G(np.minimum(lo,hi),np.maximum(lo,hi),.0017); Y=GY-g.Z/KS; h=np.clip((y0-Y)/(y0-y1),0,1); X=g.X/KS-f; D=g.Y/KS-cd-lean*(y0-Y)*.6
    bg=fbm(np.stack([0*Y.ravel(),0*Y.ravel()+seed*.7,Y.ravel()*KS],-1),9,3,seed).reshape(Y.shape); ww=w*np.interp(h,[0,.12,.35,.62,.82,1],[.55,.78,.95,1.04,.86,.55])*(1+.16*bg); tt=th*np.interp(h,[0,.2,.6,1],[.75,1,.95,.55])*(1+.2*bg); P=np.stack(np.broadcast_arrays(g.X,g.Y,g.Z),-1).reshape(-1,3)
    n1=fbm(P*A(1,1,.45),9,3,seed).reshape(g.n); n2=ridged(P*A(.7,1,.38),11,2,seed+3).reshape(g.n); Yb,Sb=[np.asarray(a).ravel() for a in np.broadcast_arrays(Y+0*X+0*D,np.sign(D)+0*Y+0*X)]; bz=(noise(np.stack([0*Yb,Sb*.35+seed,Yb*KS],-1),27,seed+2)+.22*noise(np.stack([0*Yb,Sb*.35+seed,Yb*KS],-1),95,seed+4)).reshape(g.n); ww=ww*(1.06+.15*bz+.05*noise(np.stack([0*Yb,Sb*.35+seed,Yb*KS],-1),150,seed+14).reshape(g.n)); r=np.abs(X/tt)**1.25+np.abs(D/ww)**2.6; d=(r-1)*np.minimum(ww,tt)*.8; wa=fbm(P*A(1,1,.5),12,4,seed+21).reshape(g.n); saw=wuchs(D,Y,np.sign(X),wa,cd,w,y0); step=saw*sst(1.,.90,saw); lip=np.exp(-((.90-saw)/.13)**2); kr=noise(P,52,seed+31).reshape(g.n); n3=ridged(P*A(1,1,.33)+.03*noise(P,9,seed+9)[:,None],19,2,seed+6).reshape(g.n); d=d-2.2*n1-1.6*(n2-.62)-2.0*(n3-.62)-8.5*(step-.45)-lip*(1.5+4.6*kr)
    st=noise(P*A(1,1,0),17,seed+7).reshape(g.n); st2=noise(P*A(1,1,0),45,seed+8).reshape(g.n); top=y1+4+13*np.round(st*2.6)/2.6+7*st2-.55*D*(1 if cd>0 else -1); d=np.maximum(d,(top-Y)*.8); d=np.maximum(d,Y-y0)
    g.d=(d*KS).astype(F); p=g.mesh(bone='slab',name='fels'); v=p.v; no=p.normals(); lay=ridged(v*A(1,1,.35),26,2,seed+5); push(p,.7*fbm(v,60,3,seed)-.8*sst(.86,.98,lay)); tint(p,hexc('#c6bcaa'),.20,14,seed); D_=v[:,1]/KS-cd-lean*(y0-(GY-v[:,2]/KS))*.6; wa_=fbm(v*A(1,1,.5),12,4,seed+21); sa=wuchs(D_,GY-v[:,2]/KS,np.sign(v[:,0]/KS-f),wa_,cd,w,y0); p.col*=(.72+.42*sa)[:,None]; p.col=lerp(p.col,hexc('#7a5428'),(.22*sst(.84,.92,sa)*sst(1.,.95,sa)+.40*sst(.07,.0,sa))[:,None]); p.kante=sa; p.rough[:]=.78; add(p); p.sl=name
    T=cKDTree(v); rg=np.random.default_rng(seed); no=p.normals(); 
    for i in rg.integers(0,len(v),14 if name=='gross' else 9): add(seepocke(v[i]-no[i]*.6*KS,no[i],rg.uniform(3,5.4),'slab',i))
def geschirr():
    for n,a in SL.items(): felsen(n,*a)
    for s in(1,-1):
        d=s*33.+1; path=[P3(-64,d,386),P3(-88,d,356),P3(-106,d*1.03,326),P3(-109,d*1.06,292)]; C=spline(np.array(path),max(30,int(260*QQ))); T=nrm(np.gradient(C,axis=0)); N=nrm(np.cross(A(0,1,0),T)); N=N*np.sign(-N[:,:1]); u=np.linspace(-1,1,max(9,int(60*QQ))); P=C[:,None]+A(0,1,0)*(u[None,:,None]*10*KS)-0*N[:,None]; p=sheet(P,4.5*KS,.8*rim((1-np.abs(u))*10,2.2)[None]*KS,c=P3(0,d,340),bone='chest',name='gurt'); add(leather(p,5,1.1))
        q=P3(-107,d*1.03,322); n=nrm(A(-1,0,.2)); y=nrm(np.cross(A(0,1,0),n)); add(*schnalle(q+n*3*KS,A(0,1,0),y,n,27,24,2.4,'chest'))
        for yy,ff in((372,-77),(350,-93),(300,-110)): q=P3(ff,d,yy); add(niete(q+A(-1,0,.3)*2*KS,A(-1,0,.3),2.3,'chest'))
        t=np.linspace(-.2,1.,8); u,v=grid(240,60,0,1,-1,1); a=lerp(.55,2.35,u)*s; P=body(a,lerp(277,330,u**1.3)+v*7,lerp(9,8,u)); p=sheet(P,3.6*KS,.7*rim((1-np.abs(v))*7,2)*KS,c=P3(0,0,310),bone='chest',name='gurt'); add(leather(p,7,1.))
    t,v=grid(500,80,-1,1,-1,1); P=P3(-100-10*np.cos(t*1.5),t*70-6,298+v*9+5*t); p=sheet(P,4.5*KS,.8*rim((1-np.abs(v))*9,2.2)*KS,c=P3(0,0,300),bone='slab',name='gurt'); add(leather(p,8,1.05)); [add(niete(P3(-112+6*abs(x),x*66-6,298+5*x),A(-1,0,0),2.4,'slab')) for x in(-.85,-.3,.2,.8)]
    haenger(A(-104,58,250),7,120,6,'slab',5,k=-3); haenger(A(-80,-88,262),5,95,5,'slab',6); haenger(A(-96,70,90),4,70,4,'slab',7)
# ---------------------------------------------------------------- Aermel, Haende
ARM=dict(L=[(-4,60,287),(4,84,335),(20,112,392),(36,133,428),(52,146,452)],R=[(-4,-60,287),(6,-88,338),(38,-112,385),(72,-126,366),(92,-131,350)])
def aermel(n):
    s=1 if n=='L' else -1; C0=np.array([A(f,d,-y) for f,d,y in ARM[n]],float); C=spline(C0,max(40,int(520*QQ))); T=nrm(np.gradient(C,axis=0)); up=A(0,0,1); X=nrm(np.cross(T,up)); m=max(60,int(760*QQ)); a=np.linspace(0,2*np.pi,m,endpoint=False); u=np.linspace(0,1,len(C)); U,AA=np.meshgrid(u,a); U=U; r=crv(U,[0,.12,.45,.8,1],[19,24,29,28,24]); hang=crv(U,[0,.25,.45,.62,.85,1],[0,6,40,100,(150 if n=='L' else 160),(150 if n=='L' else 160)])
    lowr=np.clip(-np.sin(AA),0,1); fo=(2.6*np.sin(U*34+2.2*np.sin(AA+1)+s)*sst(1.,.2,lowr)+1.6*np.sin(U*61+3*AA))*sst(0,.15,U); rag=zotte(AA*1.3,21+s,46,14)*.8*sst(.45,1,lowr)
    side=np.cos(AA); th=lerp(1.,.62,lowr**2*sst(.3,1,U)); dr=(lowr**1.35)*(hang+rag*sst(.4,.9,U)); wav=(4.5*np.sin(dr*.02+U*17+s)+3.2*np.sin(U*31+1))*sst(10,90,dr)
    CC=C[:,None].transpose(1,0,2).repeat(m,0); XX=X[None].repeat(m,0); YYv=nrm(np.cross(X,T))[None].repeat(m,0); P=CC+XX*((r+fo)*side*th+wav)[...,None]+YYv*((r+fo)*np.sin(AA))[...,None]; P[...,2]-=dr; P[...,0]-=dr*.10*sst(.5,1,U)
    P=np.stack([P[...,0]*KS,P[...,1]*KS,(GY+P[...,2])*KS],-1); kn=.5*noise(P.reshape(-1,3),170,6).reshape(U.shape); p=sheet(P,3.8*KS,(kn+.7*fbm(P.reshape(-1,3),16,3,4).reshape(U.shape))*KS,wu=True,bone='arm'+n,name='aermel',icol=A(.03,.03,.03)); N=p.normals()[:U.size]; ctr=CC.reshape(-1,3)*KS+A(0,0,GY*KS); 
    if (N*(p.v[:U.size]-ctr))[(U<.4).ravel()].sum()<0: p=sheet(P,3.8*KS,kn*KS,wu=True,flip=True,bone='arm'+n,name='aermel',icol=A(.03,.03,.03))
    tint(p,A(.27,.27,.27)); k_=U.size; p.team[:k_]=1; p.team[k_:]=0; k=np.r_[(sst(.90,1.,U)*sst(.3,.8,lowr)).ravel(),np.ones(k_)]*np.clip(.6+.8*fbm(p.v,20,3,9),0,1); p.team*=1-.8*k; p.col=lerp(p.col,hexc('#3b342b'),(.75*k)[:,None]); p.rough[:]=.9; p.U=np.r_[U.ravel(),U.ravel()]; p.low=np.r_[(dr/170).ravel(),(dr/170).ravel()]; add(p)
def unterarm(n):
    a,b=[A(f,d,y) for f,d,y in(ARM[n][-2],ARM[n][-1])]; w=b+(b-a)*(.45 if n=='L' else .10); q=np.array([P3(*(a-(b-a)*.25)),P3(*lerp(a,b,.4)),P3(*b),P3(*w)]); add(tint(tube(q,[16*KS,15*KS,12.5*KS,11*KS],80,40,bone='fore'+n,name='haut'),SKIN,.08))
    c=np.array([P3(*(b-(b-a)*.35)),P3(*lerp(b,w,.5)),P3(*w)]); p=tube(c,[17*KS,15.5*KS,14.5*KS],120,60,bone='fore'+n,name='gurt',disp=lambda t,x:(1.4*(sst(.10,.05,t)+sst(.90,.95,t))+.5*np.sin(t*40))*KS); add(leather(p,12+len(n),1.15)); return P3(*w),nrm(P3(*b)-P3(*a))
STAB=(P3(97,-133,908),P3(117,-143,140)); SAX=nrm(STAB[1]-STAB[0]); at_y=lambda y:lerp(STAB[0],STAB[1],(908-y)/768.)
def haende():
    import iva; iva.K=iva.K; 
    w,ax=unterarm('L'); src=iva.WR; a0=nrm(iva.FIN-iva.WR); b0=nrm(A(0,1,0)-a0*a0[1]); f0=np.cross(b0,a0); f0=f0 if f0[0]>0 else -f0
    d1=nrm(A(.62,.62,-.50)); bk=nrm(A(.25,.25,1)-d1*(A(.25,.25,1)@d1)); fw=np.cross(bk,d1); fw=-fw if (np.linalg.det(np.stack([a0,b0,f0]))*np.linalg.det(np.stack([d1,bk,fw])))<0 else fw
    M=np.stack([a0,b0,f0]).T@np.stack([d1,bk,fw]); sc=KS/iva.K*1.02; p=iva.hand('L',0.); p.v=((p.v-src)@M)*sc+w; p.name='hand'; p.bone='handL'; add(p)
    p=iva.hand('L',1.); c,sd,_b=iva.grip(); m=A(1,-1,1); c,sd=c*m,nrm(sd*m)
    g=at_y(338); el=P3(*ARM['R'][2]); y1=SAX; ax1=nrm((g-el)-y1*((g-el)@y1)); back=np.cross(y1,ax1); back=back if back[1]<0 else -back; z0=nrm(a0-sd*(a0@sd)); b1=nrm(b0-sd*(b0@sd)-z0*(b0@z0)); Mx=np.stack([sd,b1,z0]).T@np.stack([y1,back,ax1])
    p.v=((p.v-c)@Mx)*sc+g; p.bone='handR'; p.name='hand'
    if np.linalg.det(Mx)<0: p.f=p.f[:,::-1]
    q=(src-c)@Mx*sc+g; print('Handgelenk rechts',np.round((q-g)/KS)); ARM['R'][-1]=tuple((q/KS*A(1,1,-1)+A(0,0,GY))); add(p); unterarm('R')
# ---------------------------------------------------------------- Stab
def stab():
    B='staff'; L=np.linalg.norm(STAB[1]-STAB[0])/KS; kn=lambda t,a:(1.0*np.sin(a*3+t*30+np.sin(t*50))+.9*np.sin(a*7-t*70)+1.3*noise(np.stack([np.cos(a),np.sin(a),t*22],-1).reshape(-1,3),1.4,3).reshape(a.shape))*KS; p=tube(np.array([STAB[0],lerp(*STAB,.33)+A(1,1.5,0)*KS,lerp(*STAB,.66)-A(1.5,1,0)*KS,STAB[1]]),[9.2*KS,8.8*KS,8.6*KS,8.2*KS],1000,60,bone=B,name='stab',disp=kn); tint(p,WOOD,.35,40,2); r=np.linalg.norm(np.cross(p.v-STAB[0],SAX),axis=1); p.col*=np.interp(r/KS,[6.5,10.5],[.45,1.5])[:,None]; p.rough[:]=.8; add(p)
    x=nrm(np.cross(SAX,A(0,1,0))); z=np.cross(SAX,x); ring=lambda y,a,r:at_y(y)+(x*np.cos(a)[...,None]+z*np.sin(a)[...,None])*(r*KS if np.isscalar(r) else (r*KS)[...,None])
    for y,h in((292,6),(478,10),(500,2.5),(872,8),(150,8)):
        a,v=grid(160,30,0,2*np.pi,-1,1,wrap=True); P=np.stack([at_y(y+i*h) for i in v[0]])[None]+(x*np.cos(a)[...,None]+z*np.sin(a)[...,None])*(10.6*KS); p=sheet(P,2.6*KS,.6*rim((1-np.abs(v))*h,1.6)*KS,wu=True,c=at_y(y),bone=B,name='band'); add(tint(p,hexc('#3d342c'),.3,60,int(y))); p.metal[:]=.65; p.rough[:]=.5
    for y0,y1,nw,r in((168,212,4.,4.8),(398,460,1.6,4.2),(545,600,1.6,4.2),(690,745,1.7,4.2),(330,352,0.,0.)):
        if r: s=np.linspace(0,1,int(16*nw)); add(seil(np.stack([ring(lerp(y0,y1,i),A(i*nw*2*np.pi+y0),11.8)[0] for i in s]),r,B))
    rg=np.random.default_rng(4)
    for y,n in((640,7),(585,2),(800,3),(235,3)):
        for i in range(n): a=rg.uniform(0,6.28); q=ring(y+rg.uniform(-14,14),A(a),8.6)[0]; add(seepocke(q,q-at_y(y),rg.uniform(3.2,6),B,i))
    # Auster: Schloss hinten rechts, Oeffnung nach vorn links
    U=nrm(A(1,1,0)); S=nrm(A(1,-1,0)); O=at_y(118)/KS; HG=O-U*50+A(0,0,14)
    def schale(oben):
        a,r=grid(900,300,0,2*np.pi,0,1,wrap=True); Lx,Wy=60.,50.; ex=1+.05*np.sin(a*3+1)+.035*np.sin(a*8+2); lx=(np.cos(a)*r*ex+.92)*Lx; wy=np.sin(a)*r*ex*Wy*(.78+.22*np.clip(lx/80,0,1)); ruf=(3.4*np.sin(a*9+.7)+2.2*np.sin(a*17+2))*r**5; dome=(30 if oben else 22)*(1-r**2.2); th=np.radians(27 if oben else -4); hz=(dome if oben else -dome)+ruf; xx=lx*np.cos(th)-hz*np.sin(th); zz=lx*np.sin(th)+hz*np.cos(th); P=(HG+U*xx[...,None]+S*wy[...,None]+A(0,0,1)*(zz+(3 if oben else -3))[...,None])*KS; lam=np.abs(np.sin(r*34+1.4*np.sin(a*4)+.8*noise(P.reshape(-1,3),30,3).reshape(a.shape)))**.6; mid=(HG+U*60+A(0,0,14))*KS; p=sheet(P,6*KS,(2.4*lam*sst(0,.2,r)+1.6*fbm(P.reshape(-1,3),40,3,5).reshape(a.shape))*KS,wu=True,flip=not oben,bone=B,name='auster'); o=p.normals()[:a.size]; 
        if (o*(p.v[:a.size]-mid)).sum()<0: p=sheet(P,6*KS,(2.4*lam*sst(0,.2,r)+1.6*fbm(P.reshape(-1,3),40,3,5).reshape(a.shape))*KS,wu=True,flip=oben,bone=B,name='auster')
        tint(p,SHELL,.2,25,3+oben); k=np.r_[(.55+.55*lam).ravel(),0*lam.ravel()+.9]; p.col*=k[:,None]; p.rough[:]=.65; add(p); n=p.normals(); T=np.flatnonzero((r.ravel()>.2)&(r.ravel()<.9)); 
        for i in rg.choice(T,12 if oben else 6): add(seepocke(p.v[i],n[i],rg.uniform(3,6),B,i))
    schale(True); schale(False)
    p=tube(np.array([HG+S*-16,HG-U*5,HG+S*16])*KS,[7*KS,11*KS,7*KS],60,40,bone=B,name='auster',disp=lambda t,a:1.6*np.sin(a*4+t*9)*KS); add(tint(p,SHELL*.55,.3,40)); p=tube(np.array([STAB[1]-SAX*6*KS,(HG+U*38-A(0,0,20))*KS]),[10*KS,17*KS],60,40,bone=B,name='gurt',disp=lambda t,a:1.2*np.sin(a*5+t*7)*KS); add(leather(p,30,.9))
    # klare Glaskugel mit einem Licht darin (die Farbe malt den Durchblick: oben dunkel, unten gesammeltes Licht, Lichtkern zur Oeffnung hin)
    c=(HG+U*60+A(0,0,5))*KS; a,h=grid(260,160,0,2*np.pi,0,1,wrap=True); z=np.cos(h*np.pi); N=U*(np.sin(h*np.pi)*np.cos(a))[...,None]+S*(np.sin(h*np.pi)*np.sin(a))[...,None]+A(0,0,1)*z[...,None]; n=N.reshape(-1,3); p=Part(c+n*24.5*KS,grid_f(a.shape[0],a.shape[1],True),SHELL,.05,bone='wasser',name='wasser').orient()
    k=.5+.5*fbm(n*.05,26,3,7); licht=np.exp(-(np.arccos(np.clip(n@nrm(U*.8+A(0,0,.45)),-1,1))/.27)**2); hof=np.exp(-(np.arccos(np.clip(n@nrm(U*.8+A(0,0,.45)),-1,1))/.85)**2); bogen=np.exp(-((n[:,2]+.52)/.22)**2)
    p.col=lerp(hexc('#051a21'),hexc('#184750'),np.clip(.25+.35*k-.35*n[:,2],0,1)[:,None]); p.col=lerp(p.col,hexc('#7fc4c8'),(.42*bogen*(.55+.6*k))[:,None]); p.col=lerp(p.col,hexc('#58b3bb'),(.28*hof)[:,None]); p.col=lerp(p.col,hexc('#e6fbf8'),(.9*licht)[:,None]); p.rough=np.full(len(n),.05); p.glow=.04+.16*bogen+.10*hof+.45*licht; p.metal=np.zeros(len(n)); add(p)
    haenger(A(116,-152,170),4,80,4,B,9)
# ---------------------------------------------------------------- Kopf und Haar
CMP=3.35; HF=lambda c:P3(53-(12.88-c[...,2])*CMP,c[...,0]*CMP*1.,190-(c[...,1]+.24)*CMP)
def altern(p,c,K_):
    """Falten und eingefallene Wangen, Masse in cm; aendert c, gibt die Faltentiefe fuer die Farbe zurueck"""
    N=p.normals(); n=np.stack([N[:,1],N[:,2],N[:,0]],1); d=np.zeros(len(c)); dark=np.zeros(len(c)); fr=(c[:,2]>2.)&(c[:,1]>-9.5)
    def linie(Q,w,t,wulst=.5):    # Furche entlang eines Zuges, darueber ein weicher Wulst
        C=spline(np.array(Q,float),60); D,i=cKDTree(C).query(c,distance_upper_bound=2.2); ok=np.isfinite(D)&fr; e=np.zeros(len(c)); i=np.where(ok,i,0); f=np.sin(np.pi*np.clip(i/59*.86+.10,0,1))**.6; e[ok]=np.exp(-(D[ok]/w)**2)*f[ok]; out=np.zeros(len(c)); sg=np.sign(c[:,0]-C[i][:,0])*np.sign(np.mean(C[:,0])+1e-6); out[ok]=np.exp(-((D[ok]-2.3*w)/(1.7*w))**2)*f[ok]*(sg[ok]>0); return t*(-e+wulst*out),e*t
    def add_(x): nonlocal d,dark; d=d+x[0]; dark=np.maximum(dark,x[1])
    bl=lambda q,s_,t:t*np.exp(-(((c-np.asarray(q))**2/np.asarray(s_)**2).sum(1)))
    for s,al,mu,ei,ea in((1,35,54,42,45),(-1,31,48,39,36)):
        a,m,i_,o_=K_[al],K_[mu],K_[ei],K_[ea]; X=A(s,1,1)
        add_(linie([a+X*A(.35,.55,-.2),a+X*A(1.0,-.4,-.4),m+X*A(1.05,.45,.1),m+X*A(1.0,-.75,0)],.20,.27,.75)); add_(linie([m+X*A(.12,-.05,0),m+X*A(.55,-.9,0),m+X*A(.72,-2.0,-.2)],.18,.20,.6))
        lo=(K_[46]+K_[47])/2 if s>0 else (K_[40]+K_[41])/2; add_(linie([i_+X*A(.1,-.45,0),lo+A(0,-.62,0),o_+X*A(-.1,-.55,0)],.16,.13,-.0)); add_(linie([i_+X*A(.25,-.95,.1),lo+A(0,-1.35,0),o_+X*A(.2,-1.25,0)],.20,.12,0)); d+=bl(lo+A(0,-.95,.2),(1.5,.32,1.6),.10)
        for g in(-.75,-.1,.5): add_(linie([o_+X*A(.45,g*.4,-.1),o_+X*A(1.0,g*.9,-.5),o_+X*A(1.6,g*1.5,-1.1)],.09,.07,0))
        d+=bl(m+X*A(2.3,1.0,-1.6),(1.3,1.7,2.2),-.42); d+=bl(o_+X*A(.5,-2.0,-.3),(1.4,.7,2.),.16); d+=bl(m+X*A(1.7,-2.4,-1.4),(1.2,.9,1.8),.20); d+=bl(o_+X*A(.9,1.4,-.8),(.9,1.1,1.6),-.20)
        c[:,1]-=.38*np.exp(-(((c-m)/A(1.0,.8,2.))**2).sum(1)); b=K_[22] if s>0 else K_[21]; add_(linie([b+X*A(-.45,-.75,.2),b+X*A(-.55,.15,.1),b+X*A(-.35,1.0,-.1)],.11,.14,.5))
    by=(K_[21]+K_[22])/2
    for g,t in((1.5,.07),(2.25,.08),(3.0,.06)): add_(linie([by+A(-3.2,g-.15,-1.4),by+A(-1.4,g+.12,-.3),by+A(0,g-.05,0),by+A(1.5,g+.14,-.3),by+A(3.2,g-.1,-1.4)],.12,t,.4))
    d+=.022*noise(c,2.3,3)*fr+.010*noise(c,6.,5)*fr; c+=n*d[:,None]; return np.clip(dark/.20,0,1)
def kopf():
    s=np.load('/root/p/g/prist_sub2.npz'); d=np.load('/root/p/g/ict.npz'); ft=np.load('/root/p/g/prist_fit.npz'); v,Fq=s['v'],s['F']; o=np.argsort([0]); k=np.unique(Fq); c=v.copy(); c=np.stack([v[:,0],v[:,2],-v[:,1]],1) ; mp=np.zeros(len(v),int); mp[k]=np.arange(len(k)); c=c[k]; p=Part(HF(c),mp[Fq],SKIN,.52,bone='head',name='gesicht').orient(); LMI=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]; K_=ft['v'][LMI]; p.cm=c.copy(); p.falte=altern(p,c,K_); p.v=HF(c); keep=c[:,1]>-13; f=p.f[keep[p.f].all(1)]; p.f=f; tint(p,SKIN,.06,40); add(p)
    for ms,nm in(((4,6),'auge'),((5,7),'iris')):
        ff=d['F'][np.isin(d['M'],ms)]; i=np.unique(ff); i=i[i>=0]; mp=-np.ones(len(ft['v'])+1,int); mp[i]=np.arange(len(i)); q=np.where(ff>=0,mp[ff],mp[ff[:,[0,1,2,2]]]); add(Part(HF(ft['v'][i]),q,hexc('#a9aaa6') if nm=='auge' else hexc('#a3adad'),.16,bone='head',name=nm).orient())
SK=lambda th,ph,k=1.:P3(10+np.where(np.cos(th)>0,40,45)*k*np.cos(th)*np.sin(ph),37*k*np.sin(th)*np.sin(ph),181-43*k*np.cos(ph))
def ansatz(th): return np.interp(np.abs(th),[0,.35,.7,1.0,1.2,1.35,1.6,3.15],[.72,.80,.98,1.22,1.55,1.95,2.2,2.35])    # Haaransatz: Winkel vom Scheitel
def haar():
    rg=np.random.default_rng(8)
    # dunkle Haarhaut knapp ueber dem Kopf, beginnt hinter dem Ansatz und laeuft flach aus
    u,v=grid(1000,300,-1,1); th=np.pi+u*3.14; tn=(th+np.pi)%(2*np.pi)-np.pi; ph=v*(ansatz(tn)-.05)+.02; st=np.sin(th*60+3*np.sin(v*5+th)); P=SK(th,ph,1.0+.045*sst(1.,.72,v)); p=sheet(P,3*KS,.9*st*KS*sst(.05,.3,v),c=P3(8,0,185),bone='head',name='haar'); tint(p,HAIR*.42,.2,40,5); p.rough[:]=.6; add(p); L=[]
    def buendel(Q,n,br,r0,am,seed,hell=1.,start=.25):
        """n Straehnen entlang einer Fuehrung: gleiche Welle, an der Wurzel gefaechert, unterwegs zusammenlaufend, zur Spitze wieder offen"""
        q=np.random.default_rng(seed); C=spline(np.array(Q),max(34,int(150*QQ))); m=len(C); t=np.linspace(0,1,m); T=nrm(np.gradient(C,axis=0)); cn=P3(6,0,np.clip(GY-C[:,2]/KS,185,420)); O=C-cn; O=nrm(O-(O*T).sum(1)[:,None]*T); X=np.cross(T,O); f=q.uniform(2.8,4.4); f0=q.uniform(0,6.28); env=sst(start-.06,start+.24,t)*(1-.55*sst(.72,1.,t)); wx=np.sin(t*f*6.28+f0)*env*am; wo=.55*np.cos(t*f*6.28+f0+.5)*env*am
        for i in range(n):
            a=(i+.5)/n*2-1; fan=br*(a*np.interp(t,[0,.3,.62,1],[1.,.72,.45,.50])+.12*q.normal()); lift=(1-a*a)*2.0*sst(0,.25,t)+q.uniform(-.6,1.4)*sst(0,.2,t); j1=q.uniform(-.5,.5); own=np.sin(t*f*6.28*q.uniform(.9,1.15)+f0+j1)*env*am*.35; e=1-q.uniform(0,.16)*(q.random()<.6); D=C+X*((fan+wx+own)*KS)[:,None]+O*((lift+wo)*KS)[:,None]; D=D[:max(12,int(m*e))]; r=r0*q.uniform(.55,1.2); k=int(q.integers(3,6)); tw=q.uniform(-5,5); c=HAIR*hell*q.choice([.5,.75,1.,1.35,1.9],p=[.2,.25,.25,.18,.12])
            p=tube(D,lambda t:r*KS*np.interp(t,[0,.10,.3,.75,1],[.12,.6,1,.8,.06]),len(D),14,raw=True,bone='hair',name='haar',disp=lambda t,x:.22*r*KS*np.cos(k*x+tw*t*3)); tint(p,c,.12,60,seed+i); p.col*=((.72+.38*np.cos(k*p.a+tw*p.t*3))*np.interp(p.t,[0,.12,.3,1],[.62,.8,1.,1.05]))[:,None]; p.rough[:]=.42; p.C=D; add(p); L.append(p)
    for s in(1,-1):
        U=rg.uniform
        vorn=lambda:[P3(20+U(-9,9),s*U(34,41),206),P3(20+U(-9,11),s*U(31,42),234),P3(38+U(-8,8),s*U(38,52),272),body(s*U(.62,.98),332,10+U(-2,3)),body(s*U(.62,.98),lerp(350,388,rg.random()),10+U(-2,3))]
        seit=lambda:[P3(-4+U(-10,8),s*U(38,44),204),P3(-14+U(-10,8),s*U(40,50),230),P3(-26+U(-12,8),s*U(50,62),264),P3(-42+U(-10,8),s*U(50,62),304),P3(-50+U(-8,6),s*U(42,60),U(338,385))]
        for i in range(10):    # vom Scheitel zur Seite
            pr=lerp(.66,-.55,(i+U(.2,.8))/10); rt=SK(0 if pr>0 else np.pi,abs(pr),1.03)+A(0,s*1.0,0)*KS; w=(i+.5)/10; t1=lerp(.55,2.1,w); Q=[rt,SK(s*lerp(.62,2.3,w),max(abs(pr),.35)*.95+.12,1.08),SK(s*lerp(.95,2.1,w),.98,1.11),SK(s*lerp(1.22,1.95,w),1.45,1.10)]+(vorn() if i<4 else seit()); buendel(Q,9,6.5,2.5,U(6,10.5),100*i+(s>0)*7+1,U(.85,1.2))
        for i in range(11):    # Ansatz an Stirn und Schlaefe: duenn, springt erst hoch
            a=lerp(.05,1.22,(i+U(.2,.8))/11); f0=ansatz(a); Q=[SK(s*a,f0+.02,.995),SK(s*(a+.10),f0-.07,1.06),SK(s*(a*.75+.42),max(f0+.08,.85),1.075),SK(s*(a*.35+.92),1.42,1.06)]+(vorn() if i%3 or i>8 else seit()); buendel(Q,8,4.2,1.6,U(5,9.5),900+100*i+(s>0)*7,U(.95,1.3),.32)
        for i in range(9):    # Hinterkopf
            a=lerp(1.75,3.1,(i+.5)/9); w=(np.pi-a)/1.4; Q=[SK(s*a,.22,1.03),SK(s*a,.8,1.10),SK(s*a,1.4,1.12),P3(-36-5*(1-w)+U(-3,3),s*lerp(4,44,w),238),P3(-46+U(-4,3),s*lerp(6,50,w),285),P3(-56+U(-4,3),s*lerp(5,46,w),330),P3(-60+U(-4,3),s*lerp(4,42,w),U(350,382))]; buendel(Q,8,6.5,2.6,U(5,9),2100+100*i+(s>0)*7,U(.7,1.))
        for i in range(34):    # einzelne lose Haare
            a=U(.05,1.6); f0=ansatz(a); Q=[SK(s*a,f0-.10*rg.random(),1.0),SK(s*(a+.15),f0+.02,1.10+.05*rg.random()),SK(s*(a*.5+.95+U(-.1,.1)),1.4,1.17+.05*rg.random())]+(vorn() if rg.random()<.6 else seit()); buendel(Q,1,2.,.75,U(6,12),5000+10*i+(s>0),U(1.,1.7),.3)
    for i in range(26):    # langer Fall ueber den Ruecken, zwischen den grossen Schalen
        w=((i+.5)/26*2-1); lay=i%3*3.; f0=lambda a,o:P3(-a-lay+U(-2,2),w*o+U(-3,3),0.)*[1,1,0]; at=lambda a,o,y:f0(a,o)+A(0,0,(GY-y)*KS); Q=[SK(np.pi-w*1.15,1.0,1.06),at(46,33,184),at(78,36,212+U(-5,5)),at(96,34,248),at(115,29,296),at(116,25,340),at(104,20,U(360,402))]; q0=len(L); buendel(Q,9,6.0,2.5,U(6,10),7000+100*i,U(.75,1.25),.2)
        for p in L[q0:]: p.bone='hairback'
    M=[p for p in L if p.t.max()>0 and len(p.C)>40]
    for z,i in enumerate(rg.choice(len(M),28,replace=False)):    # Muscheln im Haar
        C=M[i].C; j=int(len(C)*rg.uniform(.30,.88)); c=C[j]; ax=nrm(C[min(j+3,len(C)-1)]-C[j-3]); o=nrm((c-P3(0,0,GY-c[2]/KS))*[1,1,0]); a,h=np.meshgrid(np.linspace(0,2*np.pi,22,endpoint=False),np.linspace(0,1,18),indexing='ij'); x=nrm(np.cross(ax,o)); g_=rg.uniform(.7,1.25); r=np.sin(np.pi*np.clip(h*.94+.03,0,1))**.7*(3.4+.7*np.cos(a*6+h*7))*g_; V=c+o*4.5*KS+(ax*((h-.5)*15*g_)[...,None]+x*(r*np.cos(a))[...,None]+o*(r*np.sin(a))[...,None])*KS; add(tint(Part(V.reshape(-1,3),grid_f(22,18,True),SHELL*1.05,.5,bone='hair',name='muschel').orient(),SHELL*1.05,.25,80,z))
# ---------------------------------------------------------------- Schultern und Stiefel vom Krieger
def krieger():
    L=pickle.load(open('/root/r/t/mann.pkl','rb')); g=lambda p,k_:p[k_] if isinstance(p,dict) else getattr(p,k_)
    for p in L:
        n,b=g(p,'name'),str(g(p,'bone')); s=1 if b[-1]=='L' else -1; f=lambda k_:np.array(g(p,k_),float)
        if n in('pad','lame'): continue
        if n in('pad','lame') and b[:3]=='pad': k_,c0,c1=.65,A(-.045,s*.31,1.50),P3(-3,s*72,284)
        elif n in('boot','sole','toecap','bootplate') or (n in('strap','buckle') and b[:4]=='shin'): k_,c0,c1=.735,A(.03,s*.255,0.),A(.05,s*62*KS,0.)
        else: continue
        v=(f('v')-c0)*k_+c1; q=Part(v,np.array(g(p,'f')),f('col'),.6,bone=b if n in('pad','lame') else 'foot'+b[-1],name={'pad':'schulter','lame':'schulter'}.get(n,'stiefel')); q.col=f('col'); q.rough=f('rough'); q.metal=f('metal'); q.team=f('team'); q.glow=f('glow'); add(q)
    for s,n in((1,'L'),(-1,'R')): add(tint(tube(np.array([P3(0,s*32,420),P3(10,s*46,600),P3(4,s*60,770),P3(6,s*62,840)]),[40*KS,30*KS,22*KS,20*KS],80,40,bone='leg'+n,name='bein',rough=.95),A(.03,.032,.03),.2))
def schulter():
    HH=[0,.25,.5,.75,1.]; Rr=[13,30,39,43,44]; Yh=[264,268,282,303,325]
    for s,n in((1,'L'),(-1,'R')):
        S=lambda a,h,o=0.:P3(-4+crv(h,HH,Rr)*1.02*np.sin(a)+o*np.sin(a)*.8,s*(58+crv(h,HH,Rr)*np.cos(a)+o*np.cos(a)*.8),crv(h,HH,Yh)-o*.55+(9*np.cos(a)-3)*h)
        a,h=grid(300,120,-2.0,2.0,0.,.96); p=sheet(S(a,h,-1.),3*KS,0.,c=P3(-4,s*58,320),bone='pad'+n,name='schulter'); tint(p,SHELL*.42,.3,40,3); p.rough[:]=.7; add(p)
        rg=np.random.default_rng(5 if s>0 else 6)
        for row,(h0,m,L,B) in enumerate(((.66,8,34,15.5),(.44,7,35,15.5),(.22,6,33,15),(.02,4,33,14))):
            for i in range(m):
                a0=lerp(-1.75,1.75,(i+.5)/m)+rg.normal()*.05; l=L*rg.uniform(.88,1.1); w=B*rg.uniform(.92,1.12); sd=int(rg.integers(1e6)); u,v=grid(90,110,-1,1,0,1)
                e=np.sin(u*7+sd)*.035+np.sin(u*17+sd)*.02; vv=v*(1-.52*np.abs(u)**1.9+1.5*e); W_=w*(.70+.42*np.sin(np.pi*np.clip(v*.80+.12,0,1))); hh=np.clip(h0+vv*l/98.,0,1.25); aa=a0+u*W_/np.maximum(crv(np.minimum(hh,1),HH,Rr)*1.0+6,22); o=1.5+2.6*(1-u**2)+4.0*vv**1.4+5.5*np.clip(vv-.45,0,1)**2*3.3*(1-.35*np.abs(u))+2.0*np.sin(u*5.2+sd)*vv**2+(3-row)*.3+row*.8; ex=np.maximum(hh-1,0)*98; P=S(aa,np.minimum(hh,1.),o); P[...,2]-=ex*KS
                rip=np.cos(u*24+.6*np.sin(v*5+sd)); gr=np.sin(v*30+3*np.abs(u)+sd); p=sheet(P,2.6*KS,(.12*rip*sst(0,.4,v)+.22*gr+.8*fbm(P.reshape(-1,3),60,3,sd).reshape(u.shape))*KS,c=P3(-4,s*58,330),bone='pad'+n,name='schulter'); tint(p,hexc('#cdbfab')*rg.uniform(.85,1.12),.25,24,sd); k=np.r_[np.maximum(sst(.89,.95,v),sst(.88,.96,np.abs(u))*sst(.25,.5,v)).ravel(),np.zeros(u.size)]; k=np.r_[k,np.zeros(len(p.v)-len(k))]; t=np.r_[(.48+.56*sst(0,.7,v)+.035*rip+.09*gr-.10*sst(.2,-.5,noise(P.reshape(-1,3),30,sd).reshape(u.shape))).ravel(),np.full(u.size,.4)]; t=np.r_[t,np.full(len(p.v)-len(t),.6)]; p.col*=t[:,None]; p.col=lerp(p.col,hexc('#7d5a26'),(.60*k)[:,None]); p.metal[:]=.25*k; p.rough[:]=.55-.12*k; add(p)
def aermelR():
    e=A(*ARM['R'][-1]); a=A(*ARM['R'][-2]); ARM['R'][-1]=tuple(a+(e-a)*.62); aermel('R')
def build():
    parts.clear(); 
    for f in(robe,platte,guertel,geschirr,krieger,schulter,lambda:aermel('L'),haende,aermelR,stab,kopf,haar): f()
    haenger(A(70,34,436),8,300,7,'skirtF',2,k=20); haenger(A(66,-34,440),4,190,6,'skirtF',3,k=16); haenger(A(-72,0,420),10,270,9,'skirtB',4,k=-24); return parts
if __name__=='__main__':
    P=build(); print(len(P),sum(len(p.f) for p in P)); 
    for p in P:
        for k in list(p.__dict__):
            if k not in('v','f','col','rough','metal','team','glow','bone','name','U','low','cm','falte'): delattr(p,k)
    pickle.dump(P,open('teile.pkl','wb'))
