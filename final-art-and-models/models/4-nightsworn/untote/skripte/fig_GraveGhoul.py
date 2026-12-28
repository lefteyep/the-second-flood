"""UN_GraveGhoul, Grabghul: verwesender Totengraeber, genau nach blatt/GraveGhoul.png gemessen.
Massstab 381 Bildpunkte je Meter (Scheitel vorn y=175 = 1,75 m, Boden y=842), Mitte vorn x=233, Seite x=700 (nach links = +X), hinten x=1057.
Bewusste Abweichungen: Arme 12 % laenger, Sargfutter braun statt violett, Sarg 15 % schmaler und 4 cm hoeher."""
from untot import *
import sdfkit,hashlib,os
H=2.12
fig=Fig('GraveGhoul');part=fig.part
GROB=1.12            # Netzweite aller Teile
def DETAIL_(): return 1.8*sdfkit.DETAIL**.35*GROB      # gedaempft: DETAIL=1 gibt rund 8, DETAIL=1.8 rund 6 Mio. Dreiecke
_sdf0=fig.sdf
def sdf(n,m,b,lo,hi,h,slack=0.): return _sdf0(n,m,b,lo,hi,h*DETAIL_()/sdfkit.DETAIL,slack)
fig.sdf=sdf
MATS={
 'haut':dict(a='#A3968A',b='#6F5F56',stain=.25,rough=.50,metal=0,f=11,bump=.9,bf=240,edge='#C4B8AA',ew=.35,dirt='#2A1B18',dw=.95,sss=.06),
 'knochen':dict(a='#B8A98F',b='#7C6A54',rough=.52,metal=0,f=16,bump=.6,bf=150,edge='#DCD0B8',ew=.5,dirt='#2A1512',dw=.95),
 'fleisch':dict(a='#5F342B',b='#381A16',rough=.36,metal=0,f=20,bump=.6,bf=200,edge='#8C5A4B',ew=.4,dirt='#1C0908',dw=.95,sss=.05),
 'innen':dict(a='#5C2620',b='#331613',rough=.30,metal=0,f=22,bump=.6,bf=120,edge='#7A352C',ew=.35,dirt='#100605',dw=.95),
 'blut':dict(a='#3A1210',b='#220A09',rough=.17,metal=0,f=26,bump=.15,bf=70,edge='#6A2620',ew=.25,dirt='#120505',dw=.7),
 'nail':dict(a='#6E6250',b='#453B30',rough=.42,metal=0,f=40,bump=.2,bf=300,edge='#9A8C74',ew=.4,dirt='#1A1410',dw=.8),
 'auge':dict(a='#D5D8D6',b='#AEB3B4',rough=.08,metal=0,f=60,bump=.02,bf=80,edge='#E2E4E2',ew=0.,dirt='#6A4A46',dw=.6),
 'haar':dict(a='#8A847C',b='#4E4944',rough=.5,metal=0,f=30,bump=.2,bf=200,edge='#B5AFA6',ew=.4,dirt='#1D1916',dw=.7),
 'eisen':dict(a='#6A655F',b='#3E3935',rough=.50,metal=.75,f=14,bump=.7,bf=80,edge='#A9A59D',ew=.85,dirt='#17110D',dw=.9,rust=.45),
 'altleder':dict(a='#4D3E30',b='#2A211A',rough=.6,metal=0,f=17,bump=.7,bf=150,edge='#94795C',ew=.7,dirt='#0F0B08',dw=.95,stain=.5),
 'schuerze':dict(a='#5A4834',b='#33281D',rough=.72,metal=0,f=9,bump=.6,bf=260,edge='#97805F',ew=.5,dirt='#120D09',dw=.9,stain=.5),
 'lumpen':dict(a='#7F776D',b='#4F4840',stain=.6,rough=.92,metal=0,f=8,bump=.5,bf=420,edge='#A39885',ew=.45,dirt='#17120E',dw=.8,sheen=.2),
 'binde':dict(a='#665A4C',b='#3D342B',stain=.5,rough=.92,metal=0,f=9,bump=.55,bf=420,edge='#93856F',ew=.5,dirt='#14100C',dw=.9,sheen=.2),
 'futter':dict(a='#3E2F25',b='#231A14',stain=.6,rough=.9,metal=0,f=9,bump=.5,bf=420,edge='#66503D',ew=.4,dirt='#0C0806',dw=.9,sheen=.2),
 'sargholz':dict(a='#625D56',b='#3C3833',rough=.78,metal=0,f=9,bump=.8,bf=70,edge='#A89F8E',ew=.8,dirt='#17130F',dw=.95),
 'rope':dict(a='#8F7D61',b='#5E4F37',rough=.9,metal=0,f=20,bump=.5,bf=500,edge='#BBAA88',ew=.4,dirt='#1C150E',dw=.9),
 'purpur':dict(a='#5B3A72',b='#33213F',stain=.7,rough=.9,metal=0,f=7,bump=.4,bf=420,edge='#8A6A9E',ew=.35,dirt='#140D18',dw=.75,sheen=.3,team=1),
}
# ---------- Koerperachse = Wirbelsaeule: gerade modelliert (x vorn, y quer, s hoch), dann nach vorn gekruemmt ----------
T0=np.radians(5);RB=.66;OX,OZ=-.175,1.08;CX,CZ=OX+RB*np.cos(T0),OZ-RB*np.sin(T0);SMAX=.76;TM=T0+SMAX/RB
def fwd(x,y,s):
    """gerade -> Welt"""
    t=T0+np.clip(s,0,SMAX)/RB;e=s-np.clip(s,0,SMAX);px=CX-RB*np.cos(t)+x*np.cos(t)+e*np.sin(t);pz=CZ+RB*np.sin(t)-x*np.sin(t)+e*np.cos(t);return np.array((px,y,pz),F)
def unbend(P):
    dx,dz=P[:,0]-F(CX),P[:,2]-F(CZ);r=np.sqrt(dx*dx+dz*dz);t=np.arctan2(dz,-dx);s=(t-F(T0))*F(RB);x=F(RB)-r
    a=t<T0;b=t>TM
    for m,tt,s0 in((a,T0,0.),(b,TM,SMAX)):
        ex,ez=P[:,0]-F(CX-RB*np.cos(tt)),P[:,2]-F(CZ+RB*np.sin(tt));s=np.where(m,F(s0)+ex*F(np.sin(tt))+ez*F(np.cos(tt)),s);x=np.where(m,ex*F(np.cos(tt))-ez*F(np.sin(tt)),x)
    return np.stack([x,P[:,1],s],-1).astype(F),np.clip(np.where(a|b,1,r/F(RB)),.6,1).astype(F)
def frame(s):
    t=T0+s/RB;return np.array((np.cos(t),0,-np.sin(t)),F),np.array((np.sin(t),0,np.cos(t)),F)   # vorn, hoch
# ---------- Gelenke ----------
# ---------- Gelenke (gemessen, Arme * 1,12) ----------
SX,SY,SS=.050,.232,.650
SHO={1:fwd(SX,SY,SS),-1:fwd(SX,-SY,SS)}
ELB={1:V(.055,.366,1.160),-1:V(.050,-.402,1.165)};WRI={1:V(.198,.424,.835),-1:V(.180,-.440,.835)}
HIPJ={1:V(-.090,.100,1.000),-1:V(-.090,-.100,1.000)};KNE={1:V(.095,.220,.630),-1:V(.100,-.208,.632)};ANK={1:V(-.090,.232,.130),-1:V(-.075,-.246,.130)}
FTA={1:15.,-1:-19.}
HO=V(.490,.014,1.600);HR_=rot(3,2,0);HS=.0131                                 # Kopf, Schaedel-cm -> m
def hw(x,y,z): return HO+HR_@(V(x,y,z)*F(HS))
# ---------- Muskeln ----------
def mus(P,a,b,rm,ra=.006,rb=.006,bow=None,peak=.5,flat=None,ff=1.):
    """Muskelspindel von a nach b: Bauch rm, Enden ra/rb, bow = Woelbung, flat/ff = Achse, die um ff gestaucht wird"""
    a=np.asarray(a,F);b=np.asarray(b,F);ab=b-a;t=np.clip((P-a)@ab/F(ab@ab),0,1);u=t if peak==.5 else t**F(np.log(.5)/np.log(peak));q=P-a-t[:,None]*ab
    if bow is not None: q=q-(4*t*(1-t))[:,None]*np.asarray(bow,F)
    if flat is not None: f=norm(flat);q=q+(q@f)[:,None]*f*F(ff-1)
    return (ln(q)-lerp(F(ra),F(rb),t)-(F(rm)-lerp(F(ra),F(rb),F(.5)))*np.maximum(np.sin(np.pi*u),0)**F(1.25))*F(.92 if ff==1 else .92/max(ff,1)**.5)
def near(P,bd,fn,far=.11):
    m=bd<far;o=bd.astype(F).copy()
    if m.any(): o[m]=fn(P[m])
    return o
# ---------- Rumpf in gerader Lage ----------
def sweep(pts,ra,n=12,rb=None,up=None,bump=0.,seed=0,bf=60):
    """Koerper entlang einer Linie, Querschnitt ra (quer) x rb (entlang up). Enden gerundet durch ra -> 0"""
    p=np.asarray(pts,F);t=norm(np.gradient(p,axis=0));m=len(p);ra=np.broadcast_to(np.asarray(ra,F),(m,));rb=ra if rb is None else np.broadcast_to(np.asarray(rb,F),(m,))
    if up is None:
        u=norm(np.cross(t[0],(.31,.17,.93)));U_=[u]
        for i in range(1,m): u=norm(u-t[i]*(u@t[i]));U_.append(u)
        U_=np.array(U_)
    else: up=np.broadcast_to(np.asarray(up,F),(m,3));U_=norm(up-t*(up*t).sum(-1,keepdims=True))
    W_=np.cross(t,U_);a=np.arange(n)*2*np.pi/n
    v=(p[:,None]+U_[:,None]*(np.cos(a)[None]*rb[:,None])[...,None]+W_[:,None]*(np.sin(a)[None]*ra[:,None])[...,None]).reshape(-1,3).astype(F)
    if bump: c=np.repeat(p,n,0);v=c+(v-c)*(1+F(bump)*fbm(v,bf,3,seed))[:,None]
    I=np.arange(m*n).reshape(m,n);A,B,C,D=I[:-1],I[1:],np.roll(I[1:],-1,1),np.roll(I[:-1],-1,1);f=np.concatenate([np.stack([A,D,C],-1).reshape(-1,3),np.stack([A,C,B],-1).reshape(-1,3)])
    v=np.concatenate([v,p[[0,-1]]]);k=m*n;e0=np.stack([np.roll(I[0],-1),I[0],0*I[0]+k],-1);e1=np.stack([I[-1],np.roll(I[-1],-1),0*I[0]+k+1],-1);f=np.concatenate([f,e0,e1]).astype(np.int32)
    return v.astype(F),f
def nach_aussen(m):
    """Dreht alle Flaechen eines geschlossenen Netzes nach aussen"""
    v,f=m;a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];return (v,f) if np.einsum('ij,ij->i',a-v.mean(0),np.cross(b-a,c-a)).sum()>0 else (v,f[:,::-1].copy())
def straehnen(P,r,n=5):
    """viele Linien P[N,K,3] mit Radius r[N,K] auf einmal"""
    N,K=P.shape[:2];t=norm(np.gradient(P,axis=1));ref=np.where(np.abs(t[:,:1,2:3])<.8,V(0,0,1),V(1,.2,0));u=[norm(np.cross(t[:,0],ref[:,0]))]
    for i in range(1,K): w=u[-1];u.append(norm(w-t[:,i]*(w*t[:,i]).sum(-1,keepdims=True)))
    u=np.stack(u,1);w=np.cross(t,u);a=np.arange(n)*2*np.pi/n;v=P[:,:,None]+(u[:,:,None]*np.cos(a)[None,None,:,None]+w[:,:,None]*np.sin(a)[None,None,:,None])*r[:,:,None,None]
    I=np.arange(N*K*n).reshape(N,K,n);A,B,C,D=I[:,:-1],I[:,1:],np.roll(I[:,1:],-1,2),np.roll(I[:,:-1],-1,2);f=[np.stack([A,D,C],-1).reshape(-1,3),np.stack([A,C,B],-1).reshape(-1,3)]
    for k,s in((0,1),(K-1,-1)):
        for j in range(1,n-1): g=np.stack([I[:,k,0],I[:,k,j+1],I[:,k,j]],-1);f.append(g if s>0 else g[:,::-1])
    return v.reshape(-1,3).astype(F),np.concatenate(f).astype(np.int32)
def tropfen(L,n=10,seed=0):
    """Blutfaeden: L = (Anfang, Laenge, Radius). Oben breit, duenner Faden, unten ein Tropfen"""
    r=np.random.default_rng(seed);out=[];K=26
    for a,l,w in L:
        t=np.linspace(0,1,K);b=min(.012,l*.35)/l;prof=np.interp(t,[0,.12,.45,max(.5,1-b*1.7),1-b*.55,1-b*.15,1],[1.25,.75,.45,.38,.92,.62,.06]);p=np.asarray(a,F)+np.stack([.0022*np.sin(t*4+r.uniform(0,6))*t,.0022*np.sin(t*3+r.uniform(0,6))*t,-t*l],-1).astype(F);out.append(sweep(p,prof*w,n))
    return join(out)
def faser(P,a,b,amp=.0022,f=120,seed=0,dreh=.25):
    """Muskelfasern laengs a->b"""
    a=np.asarray(a,F);n=norm(np.asarray(b,F)-a);e=norm(np.cross(n,(.21,.93,.3)));n2=norm(n+e*F(dreh));q=P-a;q=q-(q@n2)[:,None]*n2*F(.94);w=q+np.stack([noise(P,9,seed)]*3,-1)*F(.006)
    return F(amp)*(1-F(2)*np.abs(noise(w,f,seed+1)))+F(amp*1.6)*(1-F(2)*np.abs(noise(w,f*.42,seed+2)))
# ---------- Rumpf in gerader Lage: ausgezehrt, Brustkorb breit, Bauch eingefallen ----------
def torso_s(T):
    q=T.copy();q[:,1]=np.abs(q[:,1]);x,y,s=q.T
    d=ell(q,(.085,0,.400),(.132,.196,.235));d=smin(d,ell(q,(.050,0,.600),(.100,.215,.110)),.06);d=smin(d,ell(q,(.000,0,.690),(.100,.155,.090)),.06)
    d=smin(d,ell(q,(.066,0,.130),(.078,.128,.165)),.05);d=smin(d,ell(q,(.075,0,.0),(.100,.165,.115)),.05)
    d=smin(d,ell(q,(-.020,.125,.520),(.026,.070,.095),rot(-16,0,0)),.03)
    return d
def torso(P): T,k=unbend(P);return torso_s(T)*k
def tw(T,P):
    """Oeffnungen im Rumpf: vorn und seitlich (Rippen), hinten (Wirbelsaeule). <0 = offen"""
    x,y,s=T.T;ph=np.arctan2(y,x-F(.085));a=np.degrees(np.abs(ph));n=F(.020)*noise(P,16,31)+F(.009)*noise(P,48,32)+F(.004)*noise(P,130,33)
    lim=np.interp(s,[.03,.10,.19,.25,.45,.58,.66,.70],[30,62,112,136,134,108,60,-20]).astype(F);lim=np.where(y<0,lim*F(.90)-F(3),lim);w=(a-lim)*F(np.radians(1)*.16)+n
    b=np.abs(y+F(.012)*noise(np.stack([s*0,s*0,s],-1),9,4))-np.interp(s,[-.10,.02,.30,.52,.64],[.040,.082,.078,.055,-.03]).astype(F)+n*F(.7);b=np.where(x>.03,F(.2),b)
    return np.minimum(w,b)
def carve(d,w,tief=.06,haut=.0045,kr=.0035):
    """schneidet Fenster w in die Haut d: duenner, leicht aufgeworfener Rand, darunter ausgehoehlt"""
    d=d-F(kr)*np.exp(-((w-F(.003))/F(.0055))**2);u=w-F(.030)*sstep(haut,haut+.006,-d);return smax(d,-np.maximum(u,-(d+F(tief))),.0022)
def neck(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);a=fwd(.050,0,.690);b=hw(-3.6,0,-2.2)
    d=mus(P,a,b,.060,.080,.066,bow=(-.004,0,.004))
    d=smin(d,mus(q,fwd(.150,.030,.640),hw(-1.2,6.0,-3.0),.0125,.010,.012,bow=(.004,.0,-.002)),.034)
    d=smin(d,mus(q,fwd(.060,.110,.720),hw(-5.5,3.6,-1.5),.026,.030,.018,bow=(0,-.006,.004)),.03)
    d=smin(d,tube(P,[fwd(.150,0,.660),hw(-1.0,0,-9.0),hw(.2,0,-6.0)],[.0150,.0165,.0150],.01),.012)
    n=norm(b-a);h=(P-a)@n;w=np.abs(np.cos(np.pi*(h/F(.0175)+F(1.1)*noise(P,16,7))))**F(6);return d+F(.0024)*w*(F(.6)+F(.6)*noise(P,24,9))
def arm(P,sd):
    S,E,W=SHO[sd],ELB[sd],WRI[sd];ax=norm(E-S);a2=norm(W-E);f=norm(a2-ax*(a2@ax));l=np.cross(ax,f);l=l if l[1]*sd>0 else -l;f2=norm(-ax-a2*(-ax@a2));L1,L2=ln(E-S),ln(W-E)
    A=lambda t,u=0.,v=0.:S+ax*F(t*L1)+f*F(u)+l*F(v)
    B=lambda t,u=0.,v=0.:E+a2*F(t*L2)+f2*F(u)+l*F(v)
    d=mus(P,S-ax*F(.01),E,.0455,.046,.034,peak=.42);d=smin(d,mus(P,E-a2*F(.01),W,.0415,.034,.0245,peak=.34),.03)
    m=lambda x,y,s:fwd(SX+x-.09,(SY+y-.25)*sd,SS+s-.578)
    d=smin(d,cap(P,fwd(.040,.085*sd,.665),S,.075,.062),.04);ins=A(.52,.004,.026);d=smin(d,mus(P,m(.125,.200,.585),ins,.028,.012,.006,bow=f*.016+l*.004,peak=.40),.018)       # Deltamuskel, drei Koepfe
    d=smin(d,mus(P,m(.070,.225,.590),ins,.030,.012,.006,bow=l*.016,peak=.45),.022);0
    d=smin(d,mus(P,m(.010,.205,.580),ins,.028,.012,.006,bow=-f*.022+l*.014,peak=.40),.018)
    d=smin(d,mus(P,A(.10,.022,-.012),A(1.02,.026,-.004),.0290,.012,.0065,bow=f*.009-l*.003,peak=.60),.016)            # Bizeps
    d=smin(d,mus(P,A(.45,.006,.022),A(1.0,.012,.012),.0210,.008,.008,bow=l*.003),.016)
    ol=E-f*F(.026)-ax*F(.004);d=smin(d,mus(P,A(.05,-.018,.012),ol-ax*.03,.0270,.012,.010,bow=-f*.011+l*.008,peak=.42),.016);d=smin(d,mus(P,A(.12,-.018,-.014),ol-ax*.03,.0260,.010,.010,bow=-f*.010-l*.009,peak=.50),.016)   # Trizeps
    d=smin(d,mus(P,A(.55,-.030,0),ol,.0140,.008,.011,flat=f,ff=1.3),.012)
    d=smin(d,ell(P,ol,(.0165,)*3),.014);d=smin(d,ell(P,E+l*F(.030)+f*F(.0),(.014,)*3),.012);d=smin(d,ell(P,E-l*F(.034),(.0155,)*3),.012)      # Ellenbogen
    G=HF[sd];pal,thu=G[:,2],G[:,1]
    d=smin(d,mus(P,A(.70,.006,.024),W+thu*F(.018),.0215,.008,.0065,bow=l*.006+f2*.007,peak=.36),.020)                   # Oberarmspeichenmuskel
    d=smin(d,mus(P,E+l*F(.026),W-pal*F(.014),.0215,.009,.0065,bow=l*.006-pal*.005,peak=.32),.013)                        # Strecker
    d=smin(d,mus(P,E+l*F(.012)-f*F(.012),W-pal*F(.010)-thu*F(.016),.0180,.010,.0065,bow=-pal*.008-f2*.007,peak=.34),.012)
    d=smin(d,mus(P,E-l*F(.030),W+pal*F(.014),.0240,.011,.0065,bow=-l*.004+pal*.005,peak=.32),.020)                       # Beuger
    d=smin(d,mus(P,E-l*F(.030)-f*F(.008),W+pal*F(.008)-thu*F(.016),.0200,.010,.0070,bow=-l*.007,peak=.36),.013)
    d=smin(d,ell(P,W-thu*F(.021)-pal*F(.008)-a2*F(.012),(.0125,)*3),.010);d=smin(d,ell(P,W+thu*F(.021)-a2*F(.006),(.0125,)*3),.010)         # Handgelenk
    for v in(-.010,.000,.010): d=smin(d,tube(P,[lerp(E,W,.55)+pal*F(.022)+thu*F(v*1.3),W+pal*F(.0225)+thu*F(v)],[.003,.0036]),.007)     # Sehnen
    for v in(-.012,.0,.012): d=smin(d,tube(P,[lerp(E,W,.62)-pal*F(.022)+thu*F(v),W-pal*F(.0215)+thu*F(v)],[.003,.0032]),.007)
    # Adern
    w=lambda t:(F(.004)*np.sin(t*9.),F(.004)*np.cos(t*7.))
    ve=[A(.30,.040,.012),A(.55,.050,.010),A(.80,.046,.002),A(1.0,.036,-.006),B(.18,.042,.004),B(.40,.036,.016)];ve=[p+l*F(.004*np.sin(i*2.1)) for i,p in enumerate(ve)];d=smin(d,tube(P,ve,[.0016,.0026,.0028,.0028,.0026,.0018])*F(.95),.0045)
    d=smin(d,mus(P,m(.030,.170,.43),A(.16,-.004,-.014),.034,.022,.016,bow=l*0),.030)                                       # hintere Achselfalte
    return d
def leg(P,sd):
    Hj,K,A_=HIPJ[sd],KNE[sd],ANK[sd];ax=norm(K-Hj);a2=norm(A_-K);f=norm(ax-a2);l=np.cross(ax,f);l=l if l[1]*sd>0 else -l
    th=lambda t,u=0.,v=0.:lerp(Hj,K,F(t))+f*F(u)+l*F(v)
    sh=lambda t,u=0.,v=0.:lerp(K,A_,F(t))+f*F(u)+l*F(v)
    d=smin(cap(P,Hj,K,.068,.042),mus(P,K,A_,.0385,.038,.026,peak=.35),.03)
    d=smin(d,mus(P,th(.05,.03,.01),th(.93,.030,0),.043,.02,.012,bow=f*.022,peak=.45),.016)
    d=smin(d,mus(P,th(.15,.01,.035),th(.95,.022,.022),.041,.02,.010,bow=l*.022+f*.010,peak=.55),.014)
    d=smin(d,mus(P,th(.35,.01,-.030),th(.97,.016,-.028),.039,.01,.011,bow=-l*.014+f*.008,peak=.70),.014)
    d=smin(d,mus(P,th(.05,-.03,.0),sh(.08,-.022,.026),.040,.03,.008,bow=-f*.018,peak=.4),.018);d=smin(d,mus(P,th(.05,-.02,-.03),sh(.10,-.018,-.026),.040,.03,.008,bow=-f*.018-l*.01,peak=.4),.018)
    d=smin(d,ell(P,th(1.,.040,0),(.021,.023,.026)),.014);d=smin(d,ell(P,sh(.0,-.004,.030),(.024,)*3),.016);d=smin(d,ell(P,sh(.0,-.004,-.032),(.026,)*3),.016)     # Kniescheibe, Gelenkknorren
    d=smin(d,tube(P,[th(1.,.042,0),sh(.12,.032,0)],[.0095,.0095]),.010);d=smin(d,ell(P,sh(.125,.031,0),(.0135,)*3),.010)
    d=smin(d,tube(P,[sh(.13,.024,-.004),sh(.55,.021,-.006),sh(.92,.010,-.012)],[.0150,.0120,.0105],.01),.012)                 # Schienbein
    d=smin(d,mus(P,sh(.10,.012,.022),sh(.86,.012,.006),.0215,.009,.005,bow=l*.010+f*.003,peak=.32),.012)
    d=smin(d,mus(P,sh(.08,-.004,.032),sh(.95,-.010,.024),.0180,.010,.006,bow=l*.008,peak=.35),.008)
    d=smin(d,mus(P,sh(.02,-.030,.020),sh(.80,-.026,.004),.0335,.012,.0085,bow=-f*.018+l*.012,peak=.36),.011);d=smin(d,mus(P,sh(.02,-.030,-.022),sh(.80,-.026,-.004),.0350,.012,.0085,bow=-f*.020-l*.012,peak=.40),.011)     # Wade
    d=smin(d,mus(P,sh(.30,-.022,0),sh(.86,-.022,0),.0290,.02,.009,flat=f,ff=1.),.014)
    q=footq(P,sd);d=smin(d,tube(P,[sh(.72,-.026,0),lerp(sh(.72,-.026,0),A_*V(1,1,0)+rot(0,0,FTA[sd])@V(-.060,0,.045),F(.6))+f*F(.006),A_*V(1,1,0)+rot(0,0,FTA[sd])@V(-.060,0,.045)],[.0095,.0100,.0150],.01),.020);d=smin(d,ell(P,A_+l*F(.031)+V(0,0,-.008),(.0135,.0135,.017)),.010);d=smin(d,ell(P,A_-l*F(.031)+V(0,0,.004),(.0145,.0145,.017)),.010)
    return smin(d,foot(q/F(FS))*F(FS),.018)
def footq(P,sd): q=(P-V(ANK[sd][0],ANK[sd][1],0))@rot(0,0,FTA[sd]);q[:,1]*=sd;return q     # y>0 = aussen
FS=1.40
TOE=[(.142,-.036,.0165,.056),(.146,-.009,.0118,.043),(.138,.0125,.0112,.038),(.126,.0315,.0106,.033),(.108,.049,.0104,.028)]
def foot(q):
    d=smin(ell(q,(-.042,0,.034),(.038,.030,.035)),ell(q,(-.008,-.002,.070),(.048,.030,.044)),.045);d=smin(d,tube(q,[(-.030,.018,.022),(.040,.036,.018),(.096,.046,.018)],[.018,.017,.016],.01),.02)
    for i,(x,y,r,L) in enumerate(TOE):
        d=smin(d,tube(q,[(.012,y*.35,.080-.004*i),(.070,y*.78,.050-.004*i),(x-.012,y,r*1.35)],[r*1.05,r*.95,r*1.15],.01),.010)
        d=smin(d,tube(q,[(.020,y*.30,.100-.004*i),(.075,y*.76,.064-.0045*i),(x-.010,y,r*2.45)],[.0030,.0026,.0024]),.007)      # Strecksehnen
    d=smin(d,ell(q,(.108,-.030,.020),(.030,.022,.018)),.012)
    for i,(x,y,r,L) in enumerate(TOE):
        dy=(-.004,.0,.002,.004,.005)[i];z=r*1.0
        t=smin(tube(q,[(x-.012,y,r*1.35),(x+L*.45,y+dy,z*(1.05 if i==0 else 1.75)),(x+L,y+dy*1.6,z*.92)],[r*1.05,r*.90,r*.98],.004),ell(q,(x+L*.52,y+dy,z*(1.3 if i==0 else 2.0)),(r*.75,r*.8,r*.7)),.004);d=smin(d,t,.0055)
        n=ell(q,(x+L+r*.38,y+dy*1.6,z*1.62),(r*.75,r*.66,r*.34),rot(0,18,0));d=smax(d,-(n-F(.0012)),.0015)
    return smax(d,-(q[:,2]-F(.0015)),.006)
def toenails(P,sd):
    q=footq(P,sd)/F(FS);return F(FS)*U(*[ell(q,(x+L+r*.42,y+(-.004,.0,.002,.004,.005)[i]*1.6,r*1.56),(r*.82,r*.66,r*.36),rot(0,18,0)) for i,(x,y,r,L) in enumerate(TOE)])
# ---------- Haende: Faust um den Quergriff der Schaufel ----------
# ---------- Haut: ein Feld, Fenster hineingeschnitten, dann je Knochen geteilt ----------
def fine(P): return F(.0024)*fbm(P,24,3,2)+F(.0024)*np.abs(noise(P*V(1,1,.45)+F(.012)*np.stack([noise(P,17,12)]*3,-1),36,14))+F(.0013)*np.abs(noise(P+F(.01)*np.stack([noise(P,20,11)]*3,-1),62,4))+F(.0005)*np.abs(noise(P,150,6))
HF={s:hand_frame((.22,s*.02,-1),(.64,-s*.77,0),(-.7,-s*.6,-.2)) for s in(1,-1)};HSC=1.72;GR=.0105
HW={s:WRI[s]+norm(WRI[s]-ELB[s])*F(.055) for s in(1,-1)}
ABD={s:lambda P,s=s:np.minimum(cap(P,SHO[s],ELB[s],.075,.055),cap(P,ELB[s],HW[s],.055,.040)) for s in(1,-1)}
LBD={s:lambda P,s=s:U(cap(P,HIPJ[s],KNE[s],.10,.065),cap(P,KNE[s],ANK[s],.065,.04),cap(P,ANK[s]*V(1,1,0)+V(0,0,.04),ANK[s]*V(1,1,0)+V(0,0,.04)+rot(0,0,FTA[s])@V(.20,0,0),.075)) for s in(1,-1)}
TBD=lambda P:np.minimum(cap(P,fwd(.07,0,.02),fwd(.07,0,.42),.17,.20),cap(P,fwd(.07,0,.42),fwd(.05,0,.68),.21,.19))
def rumpfhaut(P,arms=True):
    d=smin(near(P,TBD(P),torso,.09),near(P,cap(P,fwd(.06,0,.62),HO,.12,.10),neck),.03)
    if arms:
        for s in(1,-1): d=smin(d,near(P,ABD[s](P),lambda p:arm(p,s),.055),.022)
    return d
def limb(P,A,B,ref):
    """Laenge 0..1, Winkel um die Achse, Abstand laengs in m"""
    n=B-A;L=ln(n);n=n/L;e=norm(ref-n*(ref@n));g=np.cross(n,e);q=P-A;t=q@n;return t/L,np.arctan2(q@g,q@e),t
def armfenster(P):
    """Risse in den Armen: links am ganzen Oberarm Muskel, Unterarm nackt; rechts eine Wunde"""
    n=F(.010)*noise(P,26,41)+F(.005)*noise(P,75,42)+F(.0022)*noise(P,190,43);w=np.full(len(P),.3,F)
    t,a,m=limb(P,SHO[1],ELB[1],V(1,0,0));sp=np.abs(np.mod(a/F(np.pi)*F(1.5)+F(.65)*t+F(.25)*noise(P,7,44)+F(.5),1)-F(.5));k=(sp-F(.235)+F(.55)*np.maximum(np.abs(t-F(.50))-F(.34),0))*F(.10)+n*F(.6);w=np.minimum(w,np.where((P[:,1]>0)&(t>-.1)&(t<1.05),k,F(.3)))
    B=norm(WRI[-1]-ELB[-1]);c=ELB[-1]+B*F(.115)+V(.030,-.026,0);w=np.minimum(w,ln((P-c)*V(1,1,.8))-F(.017)+n*F(.7))                 # rechts: Loch im Unterarm
    t,a,m=limb(P,SHO[-1],ELB[-1],V(1,0,0));k=np.maximum(np.abs(a+F(.75)+F(.3)*t)-F(.30),np.abs(t-F(.17))*F(2.2)-F(.42))*F(.055)+n*F(.7);w=np.minimum(w,np.where((P[:,1]<0)&(t>-.1)&(t<1.),k,F(.3)))
    return w
def skin0(P):
    d=rumpfhaut(P);T,k=unbend(P);ta=F(.03)+0*d
    for s in(1,-1): ta=np.minimum(ta,near(P,cap(P,SHO[s],ELB[s],.06,.06),lambda p:arm(p,s)))
    w=tw(T,P);w=np.maximum(w,F(.014)-ta);halsf=np.maximum(ell(P,hw(-3.5,0,-10.5),(.10,.055,.045))*F(1.),F(.0)-P[:,0]+F(.30))+F(.008)*noise(P,30,51);w=np.minimum(w,halsf);wa=np.where(ta<.02,armfenster(P),F(.3))
    e=np.where(P[:,1]>0,(P-ELB[1])@norm(WRI[1]-ELB[1])-F(.045)+F(.022)*noise(P,24,46)+F(.010)*noise(P,70,47),F(-1.))              # links: Haut endet in Fetzen unter dem Ellbogen
    return smax(smax(carve(d,w,.062),carve(d,wa,.016,.004,.0025),.002),np.maximum(e,np.where(e>-.03,-(d+F(.005)+F(.6)*np.maximum(-e,0)),F(-1.))),.002)
LAB=[(1,'armL','foreL'),(-1,'armR','foreR')]
def label(C):
    n=['chest'];ds=[near(C,TBD(C),torso,.12)]
    for s,a,f in LAB:
        ax=norm(ELB[s]-SHO[s]);t=np.clip((C-ELB[s])@norm(ax+norm(WRI[s]-ELB[s])),-.05,.05)*F(.5);n+=[a,f];ds+=[cap(C,SHO[s]+ax*F(.02),ELB[s],.050,.043)+t,cap(C,ELB[s],WRI[s],.043,.03)-t]
    return np.array(n)[np.argmin(np.stack(ds,-1),-1)]
def filt(m,ok): v,f=m;f=f[ok(v[f].mean(1))];u=np.unique(f);mp=np.zeros(len(v),int);mp[u]=np.arange(len(u));return v[u],mp[f].astype(np.int32)
def skinpart(name,bone,lo,hi,h,ex=None):
    def d(): hh=h*DETAIL_();l=np.floor(np.asarray(lo)/hh)*hh;return filt(mesh(lambda P:skin0(P)+fine(P),l,hi,hh,.012),lambda C:(label(C)==bone)&(ex(C) if ex else True))
    fig.jobs.append((name,'haut',bone,d))
skinpart('haut_rumpf','chest',(-.30,-.33,.93),(.44,.33,1.76),.0015)
for s,k in((1,'L'),(-1,'R')):
    a,b,c=SHO[s],ELB[s],WRI[s]
    skinpart('haut_arm'+k,'arm'+k,np.minimum(a,b)-.10,np.maximum(a,b)+.10,.0014)
    skinpart('haut_unterarm'+k,'fore'+k,np.minimum(b,c)-.08,np.maximum(b,c)+.08,.0014,ex=lambda C,s=s:(C-WRI[s])@norm(WRI[s]-ELB[s])<.02)
# ---------- Fleisch unter der Haut ----------
@sdf('brusthoehle','innen','chest',(-.26,-.24,1.02),(.36,.24,1.70),.0017)
def _(P):
    T,k=unbend(P);x,y,s=T.T;ph=np.arctan2(y,x-F(.085));m=np.exp(-(ph/F(.42))**2)*sstep(.24,.34,s)*(1-sstep(.60,.70,s))
    d=torso_s(T)+F(.043)-F(.027)*m*(F(.75)+F(.5)*noise(P,24,3))-F(.010)*sstep(.02,.12,F(.18)-s)
    fl=F(.011)*fbm(P,26,3,5)+F(.0045)*(1-2*np.abs(noise(P*V(1,1,.5),46,6)))+F(.0020)*np.abs(noise(P,120,8));q=T.copy();q[:,1]=np.abs(y)
    z=F(.0035)*np.sqrt(np.abs(np.cos(np.pi*(s+F(.42)*x)/F(.0545))))*(1-m)                                                       # Zwischenrippenmuskeln
    return (d-fl-z)*k*F(.85)
@part('darm','fleisch','spine')
def _():
    """Gedaerm: eine lange Schlinge im offenen Bauch, haengt ueber den Guertel"""
    from scipy.interpolate import splprep,splev
    pts=[(.120,-.060,.300),(.150,-.020,.270),(.135,.045,.262),(.105,.080,.225),(.120,.040,.190),(.150,-.010,.225),(.120,-.080,.215),(.110,-.070,.160),(.145,-.015,.175),(.140,.040,.150),(.110,.075,.165),(.120,.055,.115),(.140,-.030,.142),(.110,-.070,.118),(.140,-.020,.100),(.140,.030,.098),(.112,.060,.070)]
    tck,_=splprep(np.array([fwd(*p) for p in pts]).T,s=0,k=3);n=int(420/DETAIL_()**.5);t=np.linspace(0,1,n);p=np.stack(splev(t,tck),-1).astype(F);r=.0190*(1+.10*np.sin(t*83+4*np.sin(t*17))+.10*np.sin(t*37))*np.minimum(1,np.minimum(t,1-t)*40+.05)
    return sweep(p,r,int(34/DETAIL_()**.5),bump=.10,seed=4,bf=55)
def rippe(k,sd):
    """gibt Weg in gerader Lage (Punkte, Aussenrichtung, Winkel)"""
    s0=.225+.0545*k;drop=[.055,.080,.098,.110,.112,.104,.085,.060][k];e=[76,50,34,24,19,17,17,22][k]
    if (k,sd) in((3,1),(5,-1)): e=74                                            # abgebrochen
    if (k,sd)==(1,-1): e=64
    a=np.radians(np.linspace(174,e,64));q=(np.pi-a)/np.pi;s=s0-drop*np.sin(np.clip(q*1.25,0,1)*np.pi/2)+.030*np.clip((q-.72)/.28,0,1)**1.5*(k>1)
    D=np.stack([np.cos(a),sd*np.sin(a),0*a],-1).astype(F);O=np.stack([0*a+.085,0*a,s],-1).astype(F);p=shoot(lambda T:torso_s(T)+F(.0135),O,D,.4,120);n=grad(torso_s,p,.006);return p,n,a
def welt(p): return np.array([fwd(*q) for q in p],F)
def rippen(fett=0.,ab=None,nur=None):
    out=[]
    for k in range(8):
        for sd in(1,-1):
            p,n,a=rippe(k,sd);w=welt(p);w2=welt(p+n*F(.01));N=norm(w2-w);u=np.linspace(0,1,64);sh=(k,sd) in((3,1),(5,-1),(1,-1))
            rq=np.interp(u,[0,.04,.10,.5,.85,1],[.0150,.0140,.0110,.0128,.0140,.0140 if not sh else .0070])*(.88+.03*min(k,4));rd=rq*.58
            if ab is not None:
                m=(u>ab+.12*np.sin(k*2.3+sd))
                if m.sum()<6: continue
                w,N,rq,rd,u=w[m],N[m],rq[m],rd[m],u[m];zz=np.clip((u-u[0])/.10,0,1)**.5;rq=(rq+fett)*zz+.0004;rd=(rd+fett)*zz+.0004
            w=resample(w,.0022*DETAIL_()) if 0 else w
            tt=np.linspace(0,1,len(u));m2=int(230/DETAIL_()**.6);t2=np.linspace(0,1,m2);g=lambda A:np.stack([np.interp(t2,tt,A[:,i]) for i in range(3)],-1).astype(F)
            end=np.sqrt(np.clip(np.minimum(t2*60,(1-t2)*60),0.02,1));m=sweep(g(w),np.interp(t2,tt,rq)*end,int(26/DETAIL_()**.5),np.interp(t2,tt,rd)*end,g(N),bump=.16 if ab is None else .22,seed=k+20*sd+30,bf=70);out.append(m)
    return join(out)
@part('rippen','knochen','chest')
def _(): return rippen()
@part('rippenblut','blut','chest')
def _(): return rippen(.0013,.86)
def wirbelform(P,seed):
    """Lendenwirbel: Koerper, Querfortsaetze, Dornfortsatz nach hinten unten"""
    q=P.copy();q[:,1]=np.abs(q[:,1]);z=q[:,2];d=cyl(q,(.006,0,-.0165),(.006,0,.0165),.0245,.004)+F(.0040)*(1-np.clip(np.abs(z)/F(.0165),0,1)**2)
    d=smin(d,tube(q,[(-.012,.010,.002),(-.020,.030,.004),(-.018,.054,.001)],[.0115,.0080,.0088],.004),.007)
    d=smin(d,tube(q,[(-.012,0,.001),(-.032,0,-.006),(-.050,0,-.016)],[.0110,.0062,.0085],.004),.008)
    d=smin(d,ell(q,(-.024,.0165,.017),(.0085,.0078,.0125),rot(0,-14,0)),.005);d=smin(d,ell(q,(-.026,.0145,-.017),(.0080,.0070,.0115)),.005)
    return d+F(.0011)*fbm(P,70,3,seed)+F(.0006)*np.abs(noise(P,190,seed+4))
@part('wirbel','knochen','spine')
def _():
    v=[mesh(lambda P,i=i:wirbelform(P,i*7),(-.07,-.07,-.036),(.04,.07,.036),.0011*DETAIL_()) for i in range(3)];out=[]
    for k in range(12):
        s=.128+.0490*k;f,u=frame(max(s,0));R=np.stack([f,V(0,1,0),u],-1);g=1.34-.016*k;out.append(place(v[k%3],fwd(-.002,.0,s),R@rot((k*37%7-3)*1.2,(k*23%5-2)*1.5,(k*17%7-3)*1.4),g))
    return join(out)
@part('bandscheiben','fleisch','spine')
def _():
    out=[]
    for k in range(12):
        s=.1035+.0490*k;f,u=frame(max(s,0));o=fwd(.010,0,s);a=np.linspace(0,2*np.pi,30);out.append(mesh(lambda P:smax(ell((P-o)@np.stack([f,V(0,1,0),u],-1),(0,0,0),(.034,.034,.017)),-ell((P-o)@np.stack([f,V(0,1,0),u],-1),(0,0,0),(.001,.001,.001)),.001)+F(.0012)*fbm(P,80,2,k),o-.042,o+.042,.0018*DETAIL_()))
    return join(out)
@part('rueckenstraenge','fleisch','chest')
def _():
    """Muskelstraenge neben der Wirbelsaeule und Sehnen quer ueber den Spalt"""
    r=np.random.default_rng(5);out=[]
    for sd in(1,-1):
        for j in range(9):
            y=.040+.0050*j;s=np.linspace(.03+r.uniform(0,.03),.60-r.uniform(0,.08),70);x=-.008+.008*np.sin(j*1.7)+.004*np.sin(s*22+j)+(.016-.0022*j);p=welt(np.stack([x,sd*(y+.004*np.sin(s*15+j*2)),s],-1));e=np.clip(np.minimum(np.arange(70),np.arange(70)[::-1])/5,.08,1);out.append(sweep(resample(p,.004),np.interp(np.linspace(0,1,len(resample(p,.004))),np.linspace(0,1,70),.0085*e*(.8+.45*np.sin(s*9+j))),12,bump=.25,seed=j,bf=90))
        for j in range(9):
            s=.05+.05*j+r.uniform(-.01,.01);u=np.linspace(0,1,24);p=welt(np.stack([-.046+.012*u+.012*np.sin(u*np.pi),sd*(.030+.056*u),s+.030*u*(1 if j%2 else -1)],-1));out.append(sweep(p,.0026*(1+.9*np.abs(u-.5)**1.5*3),9,bump=.2,seed=j))
    return join(out)
# ---------- linker Unterarm: nur zwei Knochen mit getrockneten Sehnen; Muskel unter der Armhaut ----------
E_,W_=ELB[1],WRI[1];AX=norm(W_-E_);SD=norm(np.cross(AX,V(.35,.94,0)));VD=np.cross(AX,SD)
for s,k in((1,'L'),(-1,'R')):
    a,b=SHO[s],ELB[s]
    fig.sdf('armmuskel'+k,'fleisch','arm'+k,np.minimum(a,b)-.09,np.maximum(a,b)+.07,.0014,.004)(lambda P,s=s,a=a,b=b:np.maximum(near(P,cap(P,a,b,.06,.05),lambda p:arm(p,s))+F(.0072)-faser(P,a,b,.0030,125,3,.35),(P-b)@norm(b-a)-F(.012)))
sdf('wundfleisch','fleisch','foreR',ELB[-1]-V(.07,.10,.24),ELB[-1]+V(.12,.07,.02),.0014)(lambda P:np.maximum(near(P,ABD[-1](P),lambda p:arm(p,-1))+F(.0078)-faser(P,ELB[-1],WRI[-1],.0026,130,9),ln(P-(ELB[-1]+norm(WRI[-1]-ELB[-1])*F(.115)+V(.030,-.026,0)))-F(.036)))
@sdf('unterarmknochen','knochen','foreL',np.minimum(E_,W_)-.08,np.maximum(E_,W_)+.08,.0012)
def _(P):
    a,b=E_-AX*F(.010),W_+AX*F(.045);u=longbone(P,a+SD*F(.024)-AX*F(.022),b+SD*F(.017),.0135,1.9,1.5,VD,SD*F(.010));v=longbone(P,a-SD*F(.021),b-SD*F(.018),.0125,1.8,1.7,VD,-SD*F(.012));d=U(u,v)
    d=smin(d,ell(P,E_+V(-.030,.004,.004),(.021,.024,.026)),.012);d=smin(d,longbone(P,E_-norm(E_-SHO[1])*F(.10),E_+AX*F(.004),.017,1.,2.2,SD),.004)        # Ellenbogenhoecker, Oberarmknochen
    return d+F(.0012)*fbm(P,42,3,7)+F(.0012)*np.maximum(noise(P*V(1,1,.5),95,8)-F(.3),0)
def strang(A,B,r,sag_=0.,dreh=0.,n=60,seed=0,rad=.012,ax=None):
    """Sehne von A nach B; dreh = Umdrehungen um die Knochen"""
    t=np.linspace(0,1,n);p=lerp(np.asarray(A,F),np.asarray(B,F),t[:,None]);q=2*np.pi*dreh*t+seed;w=np.sin(np.pi*t)**.7*rad;p=p+SD*(np.cos(q)*w*bool(dreh))[:,None]+VD*(np.sin(q)*w*bool(dreh)+np.sin(np.pi*t)*sag_)[:,None]
    return sweep(p.astype(F),r*(1+.9*np.abs(2*t-1)**2.2)*np.clip(np.minimum(t,1-t)*30,.1,1),10,bump=.25,seed=seed+3,bf=90)
@part('sehnen_unterarm','fleisch','foreL')
def _():
    r=np.random.default_rng(3);out=[]
    for j in range(13):
        a=E_+AX*F(r.uniform(.01,.05))+SD*F(r.uniform(-.034,.034))+VD*F(r.uniform(-.020,.020));b=W_+AX*F(r.uniform(-.02,.05))+SD*F(r.uniform(-.020,.020))+VD*F(r.uniform(-.014,.014));out.append(strang(a,b,r.uniform(.0022,.0048),r.uniform(-.012,.012),0,70,j))
    out.append(strang(E_+AX*.02+SD*.03,E_+AX*.17-SD*.02,.0042,0,.8,80,1,.034));out.append(strang(E_+AX*.05-SD*.03,W_+SD*.01,.0034,0,.9,80,4,.030));out.append(strang(E_+AX*.10+SD*.02,W_-SD*.01,.0028,0,-.8,80,2,.027))
    return join(out)
@part('armsehnen','fleisch','armL')
def _():
    r=np.random.default_rng(8);out=[];ax=norm(E_-SHO[1]);e=norm(np.cross(ax,V(1,0,0)));g=np.cross(ax,e)
    for j in range(15):
        q0=r.uniform(-1.6,2.6);t=np.linspace(0,1,60);l0,l1=r.uniform(.02,.12),r.uniform(.26,.40);L=lerp(l0,l1,t);q=q0+r.uniform(-.7,.7)*t;c=SHO[1]+ax*L[:,None].astype(F);D=(e*np.cos(q)[:,None]+g*np.sin(q)[:,None]).astype(F);p=shoot(lambda P:arm(P,1),c,D,.12,60)-D*F(.0035);out.append(sweep(p,r.uniform(.0028,.0052)*np.clip(np.minimum(t,1-t)*9,.12,1),10,bump=.25,seed=j,bf=90))
    return join(out)
# ---------- Haende: gehaeutet, nass; Blut als eigene Schicht ----------
def fleshfist(q):
    q=q/F(HSC);d=smin(ell(q,(.012,0,.002),(.026,.0255,.0185)),ell(q,(.044,.002,.003),(.040,.040,.0165)),.02);c=V(.078,0,.026);r0=.0102
    d=smin(d,ell(q,(.030,-.028,.012),(.034,.015,.016)),.012)                             # Kleinfingerballen
    for i,y in enumerate((.0345,.0115,-.0115,-.0335)):
        k=(1.,1.05,1.,.88)[i];r=r0*k;R=GR+r*1.02;kn=V(c[0]-.006,y,c[2]-R*1.22);p=[kn]+[V(c[0]+R*np.cos(a)*1.10,y*.95,c[2]+R*np.sin(a)*1.10) for a in np.radians((-30,45,122))]
        g=smin(tube(q,[(.030,y*.75,.001),kn],[r*1.0,r*1.02]),ell(q,kn+V(-.001,0,-.0025),(r*1.10,r*1.0,r*1.0)),.006)
        g=smin(g,tube(q,[(.004,y*.32,-.0165),(.040,y*.72,-.0150),kn+V(-.010,0,-r*.90)],[.0026,.0028,.0024]),.006);d=smin(d,g,.009)
        g=None
        for a,b in zip(p[:-1],p[1:]): m=lerp(a,b,F(.5));t=tube(q,[a,m,b],[r*1.06,r*.88,r*1.02],.003);g=t if g is None else smin(g,t,.003)
        g=smin(g,ell(q,p[1],(r*1.08,r*1.05,r*1.08)),.003)
        for b in(p[1],p[2]):                                                              # Gelenkfalten
            u=norm(b-c*V(1,0,1)-V(0,b[1],0));w=q-b;tt=w@np.cross(u,V(0,1,0));m=np.exp(-((ln(w)-r)/F(.006))**2)*(w@u>0);g=g+F(.0007)*np.cos(tt*F(2*np.pi/.0032))*np.exp(-(tt/F(.0050))**2)*m
        d=smin(d,g,.0036)
    d=smin(d,ell(q,(.036,.030,.016),(.031,.016,.016),rot(0,-8,28)),.012);R=GR+.0115       # Daumen
    t=tube(q,[(.024,.030,.010),(.050,.052,.020),(.074,.0505,.026+R*.92),(.098,.036,.029+R*1.0)],[.0125,.0122,.0112,.0098],.005);t=smin(t,ell(q,(.0745,.0525,.026+R*.92),(.0118,)*3),.004)
    n=ell(q,(.099,.0385,.0405+R*1.0),(.0100,.0068,.0030),rot(0,6,-26));t=smax(t,-(n-F(.0010)),.0012)
    d=smin(d,t,.0045)
    return d*F(HSC)
def thumbnail(q): R=GR+.0115;return ell(q/F(HSC),(.0995,.0385,.0397+R*1.0),(.0104,.0068,.0030),rot(0,6,-26))*F(HSC)
def handform(P,s):
    q=(P-HW[s])@HF[s];d=fleshfist(q);a=WRI[s]-norm(WRI[s]-ELB[s])*F(.02);d=smin(d,cap(P,a,HW[s]+HF[s][:,0]*F(.02),.0385,.043),.03)
    r=smin(d,ell(q,(.030,.036,.018),(.040,.024,.026),rot(0,0,24)),.02);h=q[:,0]
    for y in(-.046,-.018,.012,.040): r=smin(r,tube(q,[(-.060,y*.45,-.030),(.040,y*.80,-.0300),(.105,y*1.25,-.0270)],[.0042,.0040,.0030]),.008)
    return r
for s,k in((1,'L'),(-1,'R')):
    lo,hi=HW[s]-V(.12,.13,.22),HW[s]+V(.14,.13,.09)
    fig.sdf('hand'+k,'fleisch','hand'+k,lo,hi,.0012,.004)(lambda P,s=s:handform(P,s)-faser(P,HW[s],HW[s]+HF[s][:,0],.0012,120,5)*F(.7)+F(.0012)*fbm(P,60,3))
    fig.sdf('daumennagel'+k,'nail','hand'+k,lo,hi,.0010,.004)(lambda P,s=s:thumbnail((P-HW[s])@HF[s]))
    fig.sdf('handblut'+k,'blut','hand'+k,lo,hi,.0013,.004)(lambda P,s=s:smax(handform(P,s)-F(.0030)-F(.0012)*noise(P,40,8),F(.0012)+F(.010)*(noise(P*V(1,1,.45),19,12+s)+F(.35)*noise(P*V(1,1,.4),50,13)-F(.05)),.004))
# ================= KOPF (cm, Mitte zwischen den Ohren, x vorn) =================
def hq(P): return (loc(P,HO,HR_)/F(HS)).astype(F)
OZ_=[(-3.0,1.5,.52),(-2.25,1.15,.44),(-1.45,.80,.40),(-.72,1.05,.42),(.05,1.20,.46),(.80,1.10,.44),(1.55,.95,.42),(2.30,1.75,.50),(3.05,1.05,.50),(3.60,.85,.55),(-3.60,.95,.55)]   # Oberzaehne: Bogenlage, Laenge, Breite
def kran_cm(p):
    """echter Schaedel ohne Unterkiefer: schwere, zornige Brauen, tiefe Hoehlen, einzelne lange Zaehne"""
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=smin(ell(p,(-1.8,0,4.3),(9.2,7.1,7.0)),ell(p,(3.6,0,4.4),(4.9,5.5,5.2)),3);d=smax(d,-ell(q,(3.0,8.1,1.8),(3.6,2.0,3.4)),1.6)
    d=smin(d,tube(q,[(8.6,.4,1.75),(8.55,2.2,2.55),(7.3,4.7,3.75),(5.9,5.8,2.6),(5.7,5.9,.4)],[.95,1.15,1.05,.85,.75],.7),.9)
    d=smin(d,ell(p,(5.0,0,-2.6),(3.7,3.4,3.5)),1.6)
    d=smin(d,tube(q,[(7.0,2.9,-1.9),(6.3,5.4,-1.5),(3.6,6.9,-1.0),(0,7.0,-.8),(-2.0,6.3,-.6)],[1.15,1.30,.75,.55,.7],.6),.9)
    d=smin(d,tube(p,[(8.1,0,2.0),(8.8,0,.5),(9.8,0,-.8)],[.9,.65,.40],.4),.7);d=smin(d,ell(q,(-1.6,5.6,-2.2),(1.3,1.1,2.0)),1.)
    d=smax(d,-smin(ell(q,(8.7,3.20,.45),(3.7,2.15,1.80),rot(0,0,14)@rot(20,0,0)),ell(q,(5.0,2.8,.5),(3.6,1.5,1.4)),.8),.5)
    d=smax(d,-U(ell(q,(9.0,.68,-2.5),(3.2,.80,1.25)),ell(p,(9.4,0,-1.3),(3.2,.80,1.35))),.30);d=smax(d,-ell(q,(6.4,4.9,-4.4),(2.2,1.7,1.8)),1.)
    d=smax(d,-ell(p,(2.0,0,-6.2),(5.6,3.0,2.3)),.8)                                                                    # Gaumen offen
    d=d+np.abs(noise(p,.55,3)+.6*noise(p,1.3,4))*F(-.13)+F(.06)
    s=np.abs(x-1.6+.35*noise(p,1.9,7));d=np.where((z>5),d+.12*np.exp(-(s/.16)**2),d);c=np.abs(p[:,1]-3.0-.3*(z-6)+.7*noise(p,.9,9));d=np.where((z>3.2)&(x>1),d+.34*np.exp(-(c/.15)**2),d)
    c=np.abs(p[:,1]+4.2+.5*(z-8)+.8*noise(p,.8,19));d=np.where((z>5)&(p[:,1]<0),d+.26*np.exp(-(c/.13)**2),d)
    for a,l,w in OZ_:
        th=a*.40;tx=3.2+5.3*np.cos(th);ty=3.75*np.sin(th);zc=-5.35-l*.62;d=smin(d,ell(p,(tx,ty,zc),(w*.9,w,l),rot(6*np.sin(a*5),5*np.cos(a*7),np.degrees(np.arctan2(ty,tx-3.2)))),.16);d=smin(d,ell(p,(tx-.1,ty,-4.6),(w*.95,w*.8,1.0),rot(0,0,np.degrees(np.arctan2(ty,tx-3.2)))),.35)
    return d+F(.045)*fbm(p,1.6,3,2)
def KH(P): p=hq(P);return p,near(P,ell(P,hw(0,0,0),(.175,.125,.175)),lambda A:kran_cm(hq(A)),.10) if 0 else kran_cm(p)
Hlo,Hhi=HO-V(.19,.14,.16),HO+V(.17,.14,.18)
@sdf('schaedel','knochen','head',Hlo,Hhi,.00098)
def _(P): return kran_cm(hq(P))*F(HS)
def hautform(p,P):
    d=kran_cm(p)-F(.36);q=p.copy();q[:,1]=np.abs(q[:,1]);d=smin(d,ell(q,(1.0,5.3,-3.6),(2.4,1.0,3.2)),1.2)                   # Rest vom Kaumuskel
    fl=F(.16)*(np.abs(np.cos((p[:,2]-F(.3)*np.cos(p[:,1])-F(.5)*noise(p,.45,5))*F(np.pi/1.05)))**F(6))*sstep(4.,5.2,p[:,2])*(1-sstep(8.,9.5,p[:,2]))*sstep(2.,5.,p[:,0])      # Stirnfalten
    return smin((d+fl)*F(HS),near(P,cap(P,fwd(.06,0,.62),HO,.12,.10),neck),.022)
def kopffenster(p):
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T;n=F(.55)*noise(p,.55,3)+F(.28)*noise(p,1.5,4)+F(.12)*noise(p,3.8,5)
    w=U(ell(q,(8.6,3.2,.40),(3.6,2.55,2.15)),ell(p,(9.6,0,-1.4),(3.2,1.7,2.4)),ell(p,(8.8,3.3,1.15),(3.6,2.7,2.45)),np.maximum(2.6-x,z+F(2.6)-F(.22)*y),ell(q,(5.6,6.6,-3.2),(4.2,2.6,2.7)))
    w=np.minimum(w,U(ell(p,(1.5,-5.2,9.0),(3.3,2.6,2.6)),ell(p,(6.6,3.3,7.2),(2.4,1.7,2.2)),ell(p,(-6.5,3.5,8.6),(2.6,2.8,2.2)),ell(p,(7.4,-1.6,5.2),(1.4,1.5,1.0)),ell(p,(4.0,-6.6,3.2),(1.8,1.6,2.4))));return w+n
@sdf('kopfhaut','haut','head',HO-V(.20,.14,.21),Hhi,.00105)
def _(P):
    p=hq(P);d=hautform(p,P);w=np.maximum(kopffenster(p),F(-3.))*F(HS);cut=(P-(HO+V(-.085,0,-.045)))@norm(V(1,0,.45))                # hinten weiter mit haut_rumpf
    d=d+F(.0006)*fbm(P,60,3)+F(.0007)*np.abs(noise(P,95,4));k=carve(d,w,.022,.0030,.0026);return np.maximum(k,-cut-F(.070))
@sdf('auge','auge','head',HO-V(0,.01,.05),HO+V(.13,.10,.06),.0009)
def _(P): p=hq(P);return smin(ln(p-V(7.05,3.10,.35))-F(1.80),ell(p,(8.62,3.15,.25),(.42,.85,.80)),.3)*F(HS)
@sdf('augenrand','fleisch','head',HO+V(.02,-.08,-.06),HO+V(.13,.08,.06),.0009)
def _(P):       # nasser Rand um das Auge, ausgelaufene rechte Hoehle
    p=hq(P);w=p-V(7.05,3.10,.35);a=np.sqrt((w[:,1]*F(.92))**2+(w[:,2]*F(1.12))**2);l=smax(np.sqrt((a-F(2.0))**2+(w[:,0]-F(.35))**2)-F(.42)-F(.16)*noise(p,1.5,3),-(ln(w)-F(1.86)),.1)
    g=smax(ell(p,(4.6,-3.1,.1),(1.7,2.0,1.7))-F(.35)*noise(p,1.1,8),-1.+0*a,.1);return np.minimum(l,g)*F(HS)
@sdf('ohren','haut','head',HO-V(.075,.14,.07),HO+V(.03,.14,.07),.0009)
def _(P):
    p=hq(P);s=np.where(p[:,1]>0,1,-1);q=p.copy();q[:,1]=np.abs(q[:,1]);q=(q-V(-1.2,7.55,-.6))@rot(0,14,0)@rot(0,0,-24);x,y,z=q.T
    e=ell(q,(0,0,0),(1.75,.62,2.95));e=smax(e,-ell(q,(.25,.75,.35),(1.15,.62,2.05)),.25);e=smin(e,tube(q,[(.9,.15,-1.2),(.35,.35,-.2),(-.5,.3,1.0)],[.30,.28,.22],.2),.25)
    e=smax(e,-(ell(p,(-1.6,-8.0,2.0),(2.2,2.,1.9))+F(.5)*noise(p,1.2,4)),.15);return (e+F(.07)*fbm(p,1.3,3,6))*F(HS)      # rechtes Ohr oben abgerissen
# ---------- Unterkiefer: ausgehaengt, weit offen, leicht schief ----------
KJ=V(-.2,0,-1.2);KV=V(1.7,.70,-3.2);KR=rot(5,23,3);KK=1.13;KQ=V(1,.88,1)
def kq(p): return (((p-KJ-KV)@KR/F(KK)+KJ)/KQ).astype(F)
def kw(x,y,z): m=KJ+KV+KR@((V(x,y,z)*KQ-KJ)*F(KK));return hw(*m)
UZ_=[(-3.2,.80,.50),(-2.5,1.15,.44),(-1.75,.95,.40),(-1.05,.55,.40),(.30,1.0,.42),(1.02,1.15,.42),(1.70,.80,.40),(2.45,1.30,.46),(3.2,.80,.50)]
def kiefer_cm(m):
    q=m.copy();q[:,1]=np.abs(q[:,1])
    j=tube(q,[(-.3,5.7,-1.0),(-.5,5.8,-4.2),(.4,5.5,-6.9),(3.4,4.4,-8.7),(6.4,2.5,-9.5),(7.6,.0,-9.7)],[.75,1.0,1.25,1.15,1.15,1.2],.8);j=smin(j,ell(q,(-.3,5.7,-1.0),(.85,1.15,.75)),.4)
    j=smin(j,tube(q,[(2.4,4.5,-7.4),(5.6,2.9,-7.9),(7.1,.0,-8.0)],[.8,.8,.8],.6),.7);j=smin(j,tube(q,[(-.4,5.7,-4),(1.9,5.4,-1.6)],[.9,.45],.3),.8);j=smin(j,ell(q,(8.1,.95,-10.0),(1.0,1.2,.95)),.7)
    for a,l,w in UZ_:
        th=a*.42;tx=2.8+4.9*np.cos(th);ty=3.35*np.sin(th);j=smin(j,ell(m,(tx,ty,-7.35+l*.45),(w*.9,w,l),rot(7*np.sin(a*4),6*np.cos(a*6),np.degrees(np.arctan2(ty,tx-2.8)))),.16)
    return j+F(.09)*fbm(m,1.0,3,5)
_kp=np.array([kw(x,y,z) for x in(-2,10) for y in(-7.5,7.5) for z in(-12,1.5)]);Klo,Khi=_kp.min(0),_kp.max(0)
@sdf('kiefer','knochen','jaw',Klo,Khi,.00098)
def _(P): return kiefer_cm(kq(hq(P)))*F(HS*KK)
@sdf('kieferfleisch','fleisch','jaw',Klo-.01,Khi+.01,.0011)
def _(P):       # Zahnfleisch, Kinnrest, Zunge
    m=kq(hq(P));d=kiefer_cm(m);n=F(.6)*noise(m,.5,9)+F(.35)*noise(m,1.3,10);q=m.copy();q[:,1]=np.abs(q[:,1]);a=smax(d-F(.42)-F(.28)*noise(m,.9,11),np.maximum(m[:,2]+F(7.35)+n*F(.5),F(1.2)-m[:,0]+n*2),.3)
    zu=tube(m,[(-1.5,0,-6.2),(1.5,.1,-5.9),(4.2,.3,-6.4),(6.2,.7,-7.0),(7.3,1.2,-7.0)],[1.5,1.55,1.35,1.0,.55],.8);zu=smax(zu,-tube(m,[(0,0,-4.4),(4,.3,-5.0),(6.5,.8,-6.0)],[.30,.25,.15]),.3);bo=smax(ell(m,(1.5,0,-8.2),(5.4,3.6,1.6)),d*0-1,.1)+n*F(.4);return np.minimum(np.minimum(a,zu),bo)*F(HS*KK)
@sdf('kieferhaut','haut','jaw',Klo-.012,Khi+.012,.0011)
def _(P):       # Hautlappen am hinteren Kiefer, vorn abgerissen
    m=kq(hq(P));d=kiefer_cm(m);n=F(.9)*noise(m,.5,19)+F(.45)*noise(m,1.4,20);k=np.abs(d-F(.0))-F(.0);o=smax(d-F(.40)-F(.12)*np.abs(noise(m*V(1,1,.4),1.6,21)),np.maximum(m[:,0]-F(3.6)+n*F(1.5),m[:,2]+F(3.0)-n),.12);return smax(o,-(d-F(.05)),.05)*F(HS*KK*.9)
@sdf('rachen','innen','head',HO-V(.10,.075,.19),HO+V(.07,.075,-.035),.0014)
def _(P):       # dunkler Schlund zwischen Schaedel und Kiefer
    p=hq(P);d=tube(p,[(-1.5,0,-3.2),(-2.6,0,-7.0),(-3.2,.4,-11.5)],[3.6,3.4,3.0],1.);d=smax(d,-tube(p,[(4.,0,-6.2),(-.4,0,-6.4),(-1.6,0,-8.5)],[2.3,1.5,.9],.5),.6);r=F(.35)*np.abs(np.sin(p[:,2]*F(2.1)+noise(p,.5,3)*2));return (d-r-F(.35)*fbm(p,.7,3,4))*F(HS)
@part('kiefersehnen','fleisch','head')
def _():
    """Wangenreste und Sehnen spannen vom Jochbein zum Unterkiefer"""
    r=np.random.default_rng(6);out=[]
    for sd in(1,-1):
        for j in range(17):
            u=r.uniform(0,1);a=hw(5.6-6.4*u+r.uniform(-.3,.3),sd*(6.3+.6*np.sin(u*3)),-1.7-.3*u);b=kw(4.6-5.0*u+r.uniform(-.5,.5),sd*(3.9+1.9*u),-7.6+2.9*u*r.uniform(.5,1));t=np.linspace(0,1,44);p=lerp(a,b,t[:,None]);p=p+V(-.008,-sd*.012,0)*np.sin(np.pi*t)[:,None]*F(r.uniform(.2,1.3))+np.stack([.0016*np.sin(t*9+j),0*t,0*t],-1)
            if j%6==5: p=p[:int(44*r.uniform(.45,.65))]+0;t=np.linspace(0,.96,len(p))                                 # gerissen, haengt
            out.append(sweep(p.astype(F),r.uniform(.0024,.0052)*(1+1.1*np.abs(2*t-1)**2.4)*np.clip(np.minimum(t+.02,1.02-t)*14,.1,1),10,bump=.3,seed=j,bf=95,rb=None))
    return join(out)
# ---------- Haar: duenne Straehnen, an der Kopfhaut entlang, dann frei haengend ----------
@part('haare','haar','head')
def _():
    r=np.random.default_rng(21);N0=150;S=9;K=34
    az=np.radians(r.uniform(-1,1,N0)*172);el=np.radians(r.uniform(8,82,N0));el=np.where(np.abs(np.degrees(az))<62,np.radians(r.uniform(58,86,N0)),el)
    D=np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],-1).astype(F);C=V(-1.2,0,3.4);sf=lambda p:kran_cm(p)-F(.42);t=np.full(N0,15.,F)
    for _i in range(40): t=t-np.clip(sf(C+D*t[:,None]),-.6,1.)*F(.8)
    R=C+D*t[:,None];ok=kopffenster(R)>.35;R=R[ok];n0=len(R);g=np.repeat(np.arange(n0),S);X=R[g]+r.normal(0,.55,(n0*S,3)).astype(F);L=(r.uniform(9,22,n0)[g]*r.uniform(.7,1.1,n0*S)).astype(F);sd=np.sign(R[g][:,1])
    ph=r.uniform(0,6.28,n0)[g];st=L/K;hin=np.clip((R[g][:,0]*-1+3)/8,0,1);v=norm(np.stack([-.55-.5*hin+0*ph,sd*.75,.1+0*ph],-1)+r.normal(0,.16,X.shape));P=[X.astype(F)]
    for i in range(K-1):
        fr=(X[:,2]<1.);a=np.stack([-.22-.25*hin+.34*np.sin(i*.30+ph),sd*np.where(fr,.02,.30)+.30*np.cos(i*.27+ph*1.7),-.85+0*ph],-1);v=norm(v*F(.80)+a.astype(F)*F(.30));X=X+v*st[:,None]
        d=sf(X);m=d<.12+.10*(np.arange(len(X))%S)/S
        if m.any(): gn=grad(sf,X[m],.05);X[m]=X[m]+gn*(F(.16)+F(.10)*(np.arange(len(X))[m]%S)/S-d[m])[:,None]
        cl=np.stack([np.bincount(g,X[:,k])/S for k in range(3)],-1)[g];X=(X+(cl-X)*F(.055)).astype(F);P.append(X.copy())
    P=np.stack(P,1);rad=(np.linspace(1,.22,K)[None]*r.uniform(.045,.085,len(P))[:,None]).astype(F);W=(P@HR_.T)*F(HS)+HO;return straehnen(W.astype(F),rad*F(HS),5)
# ---------- Blut am Kopf ----------
@sdf('gesichtsblut','blut','head',HO+V(-.02,-.11,-.13),HO+V(.15,.10,.02),.00095)
def _(P):
    p=hq(P);x,y,z=p.T;n=F(.9)*noise(p,.55,61)+F(.5)*noise(p,1.4,62);lauf=np.abs(noise(np.stack([y,0*y,0*y],-1),1.15,63))
    m1=np.maximum(np.maximum(z-F(.2)+F(.35)*np.abs(y+3.3)**1.6+n*F(.6),-z-F(5.2)+F(7.)*(F(.5)-lauf).clip(0,1)),np.abs(y+F(3.4))-F(2.1)+n*F(.4))                      # aus der rechten Hoehle
    m2=np.maximum(z+F(4.1)+n*F(.8)+F(.5)*lauf,-(x-F(3.0)));d=kran_cm(p)-F(.17)-F(.09)*noise(p,1.3,64);return smax(d,np.minimum(m1,m2)*F(.7),.22)*F(HS)
@sdf('kieferblut','blut','jaw',Klo-.015,Khi+.015,.00095)
def _(P):
    m=kq(hq(P));d=kiefer_cm(m);n=F(.7)*noise(m,.6,71)+F(.35)*noise(m,1.6,72);a=smax(d-F(.62)-F(.34)*noise(m,.8,73)-F(.10)*np.abs(noise(m,2.2,74)),np.maximum(m[:,2]+F(7.75)+n,F(3.4)-m[:,0]+n*F(1.6)),.35)
    for x,y,z,r in((8.3,.6,-11.2,1.0),(7.4,-1.6,-11.0,.8),(5.6,2.6,-10.6,.75),(6.6,-2.6,-10.2,.65)): a=smin(a,ell(m,(x,y,z),(r,r,r*1.5)),.7)
    return a*F(HS*KK)
@part('kiefertropfen','blut','jaw')
def _(): return tropfen([(kw(8.4,.6,-11.9),.185,.0052),(kw(7.4,-1.6,-11.6),.105,.0044),(kw(5.6,2.7,-11.2),.075,.0038),(kw(6.6,-2.7,-10.8),.055,.0036),(kw(8.0,1.7,-11.0),.062,.0034),(kw(3.8,-4.2,-9.4),.095,.0034),(kw(3.4,4.3,-9.4),.050,.0030)],14,3)
@part('zahntropfen','blut','head')
def _(): return tropfen([(hw(3.2+5.3*np.cos(a*.4),3.75*np.sin(a*.4),-5.6-l),L,.0024) for a,l,L in((-2.25,1.0,.040),(-.72,.9,.030),(.8,1.,.022),(2.3,1.7,.048),(-3.,1.3,.034))]+[(hw(7.6,-3.4,-2.9),.050,.0030),(hw(6.7,-4.7,-2.8),.085,.0030)],12,5)
# ================= BEINE =================
def beinfeld(P,s): return near(P,LBD[s](P),lambda p:leg(p,s),.07)
def beinfenster(P,s):
    n=F(.010)*noise(P,24,81+s)+F(.005)*noise(P,70,82)+F(.002)*noise(P,190,83);t,a,m=limb(P,HIPJ[s],KNE[s],V(1,0,0));a=a*s
    w=np.maximum(np.abs(a+F(.15)+F(.9)*(t-F(.6)))-F(.62),np.abs(t-F(.46))*F(3.0)-F(1.02))*F(.065)+n
    t2,a2,m2=limb(P,KNE[s],ANK[s],V(1,0,0));a2=np.abs(np.mod(a2*s-F(2.2)+np.pi,2*np.pi)-F(np.pi));w=np.minimum(w,np.maximum(a2-F(.62),np.abs(t2-F(.20))*F(5.)-F(.62))*F(.06)+n);return w
for s,k in((1,'L'),(-1,'R')):
    a,b,c=HIPJ[s],KNE[s],ANK[s]
    def bp(name,bone,lo,hi,h,ok,s=s):
        def d(): hh=h*DETAIL_();l=np.floor(np.asarray(lo)/hh)*hh;return filt(mesh(lambda P:carve(beinfeld(P,s),beinfenster(P,s),.016,.004,.0026)+fine(P)-faser(P,KNE[s],ANK[s]+V(0,0,.1),.0008,64,21,.12),l,hi,hh,.012),ok)
        fig.jobs.append((name,'haut',bone,d))
    kn=lambda C,s=s:(C-KNE[s])@norm(norm(KNE[s]-HIPJ[s])+norm(ANK[s]-KNE[s]))
    bp('haut_schenkel'+k,'thigh'+k,np.minimum(a,b)-V(.12,.12,.10),np.maximum(a,b)+V(.12,.12,-.03),.0015,lambda C,kn=kn:kn(C)<0)
    bp('haut_wade'+k,'shin'+k,np.minimum(b,c)-V(.12,.12,0),np.maximum(b,c)+V(.12,.12,.10),.0015,lambda C,kn=kn,c=c:(kn(C)>=0)&(C[:,2]>c[2]+.03))
    bp('haut_fuss'+k,'foot'+k,c*V(1,1,0)+V(-.17,-.17,-.005),c*V(1,1,0)+V(.36,.17,.19),.0013,lambda C,c=c:C[:,2]<=c[2]+.03)
    fig.sdf('zehennaegel'+k,'nail','foot'+k,c*V(1,1,0)+V(.05,-.17,-.0),c*V(1,1,0)+V(.36,.17,.08),.0011)(lambda P,s=s:toenails(P,s))
    fig.sdf('schenkelmuskel'+k,'fleisch','thigh'+k,np.minimum(a,b)-V(.11,.11,.06),np.maximum(a,b)+V(.11,.11,-.04),.0015,.004)(lambda P,s=s,a=a,b=b:np.maximum(beinfeld(P,s)+F(.0075)-faser(P,a+V(0,s*.10,0),b,.0036,105,3,.2),P[:,2]*F(-1)+b[2]+F(.045)))
    fig.sdf('wadenmuskel'+k,'fleisch','shin'+k,np.minimum(b,c)+V(-.10,-.10,.22),np.maximum(b,c)+V(.08,.10,.02),.0015,.004)(lambda P,s=s,b=b,c=c:np.maximum(beinfeld(P,s)+F(.0075)-faser(P,b,c+V(-.05,0,0),.0030,115,6,.3),np.abs(P[:,2]-b[2]+F(.12))-F(.10)))
@sdf('gesaess','fleisch','hips',(-.33,-.23,.74),(.02,.23,1.16),.0017,.004)
def _(P):       # blankes Muskelfleisch unter dem zerrissenen Rock
    d=near(P,TBD(P),torso,.09)
    for s in(1,-1): d=smin(d,near(P,cap(P,HIPJ[s],KNE[s],.10,.065),lambda p:leg(p,s)),.04)
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=smin(d,ell(q,(-.165,.072,.985),(.070,.080,.105)),.03);d=d-faser(P,V(-.2,.0,1.12),V(-.2,.0,.7),.0042,95,3,.0)+F(.004)*np.exp(-(q[:,1]/F(.012))**2)
    return smax(smax(d+F(.003),P[:,0]+F(.03),.01),np.maximum(P[:,2]-F(1.13),F(.80)-P[:,2]+F(.03)*noise(P*V(1,1,0),34,4)),.01)
# ---------- Binden ----------
def binde(P,d,a,b,pitch,seed,th=.0030,links=1):
    """gewickelte Binde auf der Haut d zwischen a und b, Lagen schraeg, Kanten stehen ab"""
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);n=(b-a)/F(L);z=(P-a)@n;e=norm(np.cross(n,(.3,1,.2)));g=np.cross(n,e);an=np.arctan2((P-a)@g,(P-a)@e)*F(links)
    t=z/F(pitch)+an/F(2*np.pi)+F(.42)*np.sin(an+seed)+F(.22)*noise(P,8,seed);k=t-np.floor(t);lag=np.floor(t);dd=d-F(th)-F(.0068)*(1-k)**F(.55)-F(.0018)*np.abs(noise(P*V(1,1,2.5),52,seed+1))-F(.004)*noise(np.stack([lag*3.3,0*lag,0*lag],-1).astype(F),1.,seed)
    dd=dd-F(.0016)*np.cos(k*F(18)+F(3)*noise(P,14,seed+4))*sstep(.1,.4,k);return smax(smax(dd,-z+F(.008)*noise(P,60,seed),.002),z-F(L)+F(.008)*noise(P,60,seed+2),.002)
for s,k in((1,'L'),(-1,'R')):
    K,A_=KNE[s],ANK[s]
    fig.sdf('wadenbinde'+k,'binde','shin'+k,np.minimum(K,A_)-.12,np.maximum(K,A_)+.11,.0016,.010)(lambda P,s=s,K=K,A_=A_:np.minimum(binde(P,beinfeld(P,s)-F(.004),lerp(K,A_,F(.27)),lerp(K,A_,F(1.0)),.062,3+s),binde(P,beinfeld(P,s)-F(.0075),lerp(K,A_,F(.255)),lerp(K,A_,F(.42)),.050,11+s,links=-1)))
    def kreuz(P,s=s,K=K,A_=A_):       # schmale Streifen ueber Kreuz
        a=lerp(K,A_,F(.30));n=norm(A_-K);z=(P-a)@n;e=norm(np.cross(n,(.3,1,.2)));g=np.cross(n,e);an=np.arctan2((P-a)@g,(P-a)@e);d=beinfeld(P,s)-F(.0150);r=None
        for lk,ph in((1,.3),(-1,1.9)): t=z/F(.150)+lk*an/F(2*np.pi)+F(ph)+F(.05)*noise(P,10,5);u=np.abs(t-np.round(t))*F(.150);b=slab(u-F(.0125)-F(.003)*noise(P,30,7),d,.0032,.0012);r=b if r is None else np.minimum(r,b)
        return np.maximum(r,np.maximum(-z,z-F(.34)))+F(.0010)*fbm(P,60,3)
    fig.sdf('kreuzbinde'+k,'binde','shin'+k,np.minimum(K,A_)-.12,np.maximum(K,A_)+.10,.0016,.010)(kreuz)
    fig.sdf('fussbinde'+k,'binde','foot'+k,A_*V(1,1,0)+V(-.17,-.16,-.003),A_*V(1,1,0)+V(.30,.18,.20),.0015,.010)(lambda P,s=s,A_=A_:np.maximum(binde(P,beinfeld(P,s)-F(.002),A_*V(1,1,0)+rot(0,0,FTA[s])@V(-.045,0,.120),A_*V(1,1,0)+rot(0,0,FTA[s])@V(.080,0,.060),.045,8+s),F(.0008)-P[:,2]))
# ================= GUERTEL =================
SB=.070;BM=.070
def _hull():
    from scipy.spatial import ConvexHull
    a=np.radians(np.arange(0,360,4));D=np.stack([np.cos(a),np.sin(a),0*a],-1).astype(F);p=shoot(torso_s,np.tile(V(BM,0,SB),(len(a),1)),D,.3,90)[:,:2];return p[ConvexHull(p).vertices]
BHU=_hull()
def belt_d(P): T,_=unbend(P);return poly(T[:,0],T[:,1],BHU),T
def ring_pt(a,s=SB,o=.027):
    h=lambda T:poly(T[:,0],T[:,1],BHU)-F(o);p=shoot(h,V(BM,0,s)[None],V(np.cos(a),np.sin(a),0)[None],.4,200)[0];n=norm(grad(h,p[None],.01)[0]*V(1,1,0));f,u=frame(max(s,0));return fwd(p[0],p[1],s),norm(f*n[0]+V(0,n[1],0)),u
@sdf('guertel','altleder','hips',(-.32,-.25,.98),(.18,.25,1.26),.0014)
def _(P):
    d,T=belt_d(P);a=np.arctan2(T[:,1],T[:,0]-F(BM));z=T[:,2]-F(SB)-F(.006)*np.sin(a*2+1)-F(.003)*noise(P,8,2);kz=F(.0030)*np.maximum(noise(P,34,6),-.2);r=slab(np.abs(z)-F(.033)+kz,d-F(.0225)-F(.003)*noise(P,12,3),.0052,.002)
    na=F(.0016)*np.exp(-((np.abs(z)-F(.0265))/F(.0016))**2)*(np.mod(a*17,1)<.6);loch=np.sqrt(((np.mod(a*8+.5,1)-.5)*F(.0205))**2+z**2)-F(.0036);loch=np.where((np.abs(a)>.28)&(np.abs(a)<.75),loch,F(.1));kn=F(.0014)*np.abs(noise(P*V(1,1,.6),38,9))
    return smax(r,-loch,.001)+na*F(.6)+kn+F(.0012)*fbm(P,46,3)
@sdf('bundtuch','lumpen','hips',(-.32,-.25,.98),(.18,.25,1.28),.0015)
def _(P):       # umgeschlagener, zerknitterter Rockbund ueber dem Guertel
    d,T=belt_d(P);a=np.arctan2(T[:,1],T[:,0]-F(BM));q=np.stack([np.cos(a),np.sin(a),0*a],-1).astype(F);h=F(.030)+F(.016)*noise(q,2.4,3)+F(.007)*noise(q,7,4);z=T[:,2]-F(SB)-F(.026)
    fa=F(.0070)*np.sin(a*13+z*90+2*noise(q,3,5))+F(.0035)*np.abs(noise(P,42,6));r=slab(np.abs(z)-h,d-F(.006)-fa,.0085,.006);return np.maximum(r,F(.013)-np.abs(np.abs(a)-F(np.pi))*F(.13))+F(.0012)*fbm(P,60,3)
BP,BN,BU=ring_pt(0.);BB=basis(BN,BU)
@sdf('schnalle','eisen','hips',BP-.10,BP+.10,.0011)
def _(P):
    q=(P-BP-BN*F(.0055))@BB;u,y,n=curved(q,.16);r=np.abs(np.maximum(np.abs(u)-F(.044),np.abs(y)-F(.036))+F(.0055))-F(.0055);a=slab(r,n,.0055,.0025);dn=tube(np.stack([u,y,n],-1),[(.036,.0,.001),(.012,0,.0075),(-.041,0,.0070)],[.0050,.0044,.0036],.002)
    return U(a,dn,*[slab(np.maximum(np.abs(u-F(.052*k))-F(.004),np.abs(y)-F(.012)),n,.004,.001) for k in(-1,1)])+F(.0009)*fbm(P,70,3)
@sdf('guertelschlaufen','altleder','hips',(-.32,-.25,.98),(.18,.25,1.26),.0014)
def _(P):
    d,T=belt_d(P);z=T[:,2]-F(SB);r=None
    for a in(-.62,.60,1.75,-1.8):
        p,n,u=ring_pt(a);t=norm(np.cross(n,u));w=np.abs((P-p)@t+F(.004)*np.sin(z*60+a*5))-F(.0135);b=slab(np.maximum(w,np.abs(z)-F(.0425)),d-F(.0315),.0036,.0015);b=np.where((P-p)@n>-.06,b,F(.1));r=b if r is None else np.minimum(r,b)
    return r+F(.0011)*fbm(P,60,3)
@sdf('guertelnieten','eisen','hips',(-.32,-.25,.98),(.18,.25,1.26),.0011)
def _(P):
    r=None
    for t in(.95,1.25,2.2,2.65,3.14,-1.05,-1.35,-2.3,-2.75): p,n,u=ring_pt(t);e=ell(P,p+n*F(.001),(.0070,.0070,.0050),basis(n,u));r=e if r is None else np.minimum(r,e)
    return r
@part('schluesselbund','eisen','skirtF')
def _():
    p,n,u=ring_pt(-.62,SB-.043,.040);o=[chain(np.stack([p+n*F(.006)+V(0,0,-.085*t) for t in np.linspace(0,1,10)]),.021,.0030,1)];q0=p+n*F(.007)+V(0,0,-.108)
    def fn(P):
        q=(P-q0)@basis(n*V(1,1,0),(0,0,1));r=torus(np.stack([q[:,0],q[:,1],q[:,2]],-1),.021,.0032)
        for w,l in((-16,.078),(10,.092)): c=q@rot(0,0,w)+V(0,.019,0) if 0 else (q+V(0,.020,0))@rot(0,0,w);r=np.minimum(r,U(np.sqrt((np.sqrt(c[:,0]**2+(c[:,1]+F(.010))**2)-F(.0095))**2+c[:,2]**2)-F(.0032),cap(c,(0,-.020,0),(0,-l,0),.0034),box(c,(.008,-l+.010,0),(.008,.0075,.0022),.001)))
        return r+F(.0004)*fbm(P,80,2)
    return join(o+[mesh(fn,q0-.13,q0+.05,.0010*DETAIL_())])
# ================= FESSELN, KETTEN =================
FE={s:WRI[s]+norm(HW[s]-WRI[s])*F(.012) for s in(1,-1)};FN={s:norm(norm(WRI[s]-ELB[s])+V(.10*s,.05,0)) for s in(1,-1)}
def fessel(P,s):
    q=(P-FE[s])@basis(FN[s],(-.2,s,0));r=np.sqrt(q[:,0]**2+q[:,1]**2);z=q[:,2];b=F(.0012)*noise(P,18,3);d=slab(np.abs(z)-F(.043),r-F(.0610)-b,.0058,.0025);d=np.minimum(d,slab(np.abs(np.abs(z)-F(.0375))-F(.0060),r-F(.0625)-b,.0070,.0025));a=np.arctan2(q[:,1],q[:,0])
    fuge=np.abs(np.mod(a*F(1/np.pi)+F(.25),1)-F(.5))*F(.19)-F(.0012);d=smax(d,-np.maximum(fuge,-(r-F(.055))),.001);na=np.abs(np.mod(a*F(4/np.pi)+F(.5),1)-F(.5))*F(np.pi/4*.068);d=np.minimum(d,ell(np.stack([na,z,r-F(.0665)],-1),(0,0,0),(.0065,.0065,.0055)))
    k=box(q,(0,.0745,0),(.012,.012,.0105),.003);o=q-V(0,.092,0);k=np.minimum(k,torus(np.stack([o[:,1],o[:,2],o[:,0]],-1),.0150,.0046));return np.minimum(d,k)+F(.0011)*fbm(P,50,4)
for s,k in((1,'L'),(-1,'R')):
    fig.sdf('fessel'+k,'eisen','fore'+k,FE[s]-.13,FE[s]+.13,.0013)(lambda P,s=s:fessel(P,s))
    A0=FE[s]+basis(FN[s],(-.2,s,0))@V(0,.104,0);o=norm(V(-.1,s,0))
    fig.jobs.append(('fesselkette'+k,'eisen','kette'+k,lambda A0=A0,s=s,o=o:chain(np.stack([A0+V(0,0,.008)+o*F(.020*np.sin(min(t*2.2,1)*np.pi/2))-V(0,0,(.265 if s>0 else .245)*t) for t in np.linspace(0,1,24)]),.050,.0068,7+s)))
# ================= GRABSCHAUFELN =================
GO={s:HW[s]+HF[s]@V(.078,0,.026)*F(HSC) for s in(1,-1)}
def _sf(s): x=norm(V(.03,s*.015,-1));y=HF[s][:,1];y=norm(y-x*(y@x));z=np.cross(x,y);z=z if z@V(1,s*.5,0)>0 else -z;return np.stack([x,y,z],-1).astype(F)      # x nach unten, y Griffachse, z nach vorn aussen
SF={s:_sf(s) for s in(1,-1)}
def schq(P,s): return (P-GO[s])@SF[s]
ZIP={s:float(GO[s][2]) for s in(1,-1)}
def blatt(s):
    t=float(GO[s][2])-.040       # laengste Spitze 4 cm ueber dem Boden
    v=[(-.074,.118),(-.112,.152),(-.132,.200),(-.133,.285),(-.124,.380),(-.108,t-.10),(-.098,t-.030),(-.082,t-.082),(-.062,t-.092),(-.036,t),(-.016,t-.058),(.006,t-.066),(.026,t-.014),(.044,t-.098),(.070,t-.108),(.090,t-.040),(.106,t-.115),(.124,.375),(.133,.280),(.131,.198),(.110,.150),(.074,.118),(.0,.106)]
    if s<0: v[6]=(-.100,t-.008);v[9]=(-.034,t-.022);v[12]=(.020,t-.004);v[15]=(.088,t-.055)
    return v
BLV={s:blatt(s) for s in(1,-1)}
def bl(P,s):
    q=schq(P,s);u,v,n=q[:,1],q[:,0],q[:,2];n=n+F(1.15)*u*u-F(.013)*np.maximum(1-np.abs(u)/F(.022),0)*sstep(.12,.17,v)*sstep(.60,.42,v)-F(.0050)*noise(P,15,5+s)-F(.0034)*np.abs(noise(P,36,7+s))-F(.0016)*np.maximum(F(1)-F(9)*np.abs(noise(P*V(1,1,.5),30,17+s)),0);p=np.stack([u,v,0*u],-1).astype(F)
    d=poly(u,v,BLV[s])+F(.0050)*np.maximum(noise(p,42,3+s)-F(.2),0)+F(.0025)*np.maximum(noise(p,120,4)-F(.2),0);return u,v,n,d,p
def eisen(P,s):
    u,v,n,d,p=bl(P,s);t=BLV[s][9][1];th=np.minimum(F(.0050),np.maximum(-d,0)*F(.25)+F(.0008)+F(.004)*(v<.36));b=np.maximum(d*F(.95),(np.abs(n)-th)*F(.92));rim=slab(np.maximum(np.abs(d+F(.0060))-F(.0068),v-F(.42)-F(.02)*noise(p,30,3)),n,.0088,.0035);b=smin(b,rim,.004)
    return b*F(.92)+F(.0009)*fbm(P,50,4,6)
def griff(P,s):
    u,v,n,d,p=bl(P,s);q=schq(P,s);r=None
    for k in(-1,1):
        pf=np.stack([q[:,0],0*u,q[:,2]+F(1.15*.076**2)*sstep(.05,.13,q[:,0])],-1);b=slab(tube(pf,[(-.010,0,.0),(.050,0,.004),(.110,0,.0130),(.195,0,.0140)],[.0150,.0120,.0115,.0120],.004),q[:,1]-F(k*.076)+0*v,.0072,.0025) if 0 else None
        w=np.abs(q[:,1]-F(k*.074))-F(.0125);z0=np.interp(q[:,0],[-.02,.05,.108,.125,.21],[0,0,.0045,.0125,.0125]).astype(F)-F(1.15*.074**2)*sstep(.06,.125,q[:,0]);b=np.maximum(slab(w,q[:,2]-z0,.0066,.0028),np.maximum(-q[:,0]-F(.0185),q[:,0]-F(.205)));r=b if r is None else np.minimum(r,b)
    c=cyl(q,(0,-.088,0),(0,.088,0),GR*HSC-.0012,.003);r=smin(r,c,.004)
    for k in(-1,1):
        for x in(.137,.190): r=np.minimum(r,ell(q,(x,k*.074,.0200-1.15*.074**2),(.0072,.0072,.0055)))
    return r+F(.0008)*fbm(P,60,3)
def klingenblut(P,s):
    """Blut ueberzieht die Zacken, nach oben in Fingern auslaufend"""
    u,v,n,d,p=bl(P,s);q=np.stack([u,0*u,0*u],-1).astype(F);seite=np.where(n>0,0.,3.7).astype(F);q[:,1]=seite;l=F(BLV[s][9][1]-.185)+F(.075)*noise(q,17,20+s)+F(.115)*np.abs(noise(q,40,23+s))-F(.03)+F(.012)*noise(p,60,8)
    wu=F(.0022)+F(.0016)*np.maximum(noise(P*V(1,1,.35),44,30),-.6)+F(.0018)*np.exp(-((v-l-F(.012))/F(.010))**2);th=np.minimum(F(.0050),np.maximum(-d,0)*F(.25)+F(.0008));k=np.maximum(d-F(.0020),(np.abs(n)-th-wu)*F(.92));return smax(k,l-v,.006)*F(.92)
def klingentropfen(s):
    out=[];r=np.random.default_rng(4+s)
    for i in(6,9,12,15):
        u,v=BLV[s][i];o=GO[s]+SF[s]@V(v-.012,u,-1.15*u*u);l=min(float(o[2])-.004,r.uniform(.045,.075));out.append((o,l,.0052))
    for i in(8,13): u,v=BLV[s][i];o=GO[s]+SF[s]@V(v-.004,u,-1.15*u*u);out.append((o,r.uniform(.035,.07),.0040))
    return tropfen(out,12,3+s)
for s,k in((1,'L'),(-1,'R')):
    x=np.array([GO[s]+SF[s]@V(a,b,c) for a in(-.05,.60) for b in(-.15,.15) for c in(-.045,.045)]);lo,hi=x.min(0),x.max(0)
    fig.sdf('schaufel'+k,'eisen','item'+k,lo,hi,.0014,.006)(lambda P,s=s:eisen(P,s));fig.sdf('schaufelgriff'+k,'eisen','item'+k,lo,hi,.0013,.004)(lambda P,s=s:griff(P,s))
    fig.sdf('schaufelblut'+k,'blut','item'+k,lo,hi,.0014,.008)(lambda P,s=s:klingenblut(P,s));fig.jobs.append(('schaufeltropfen'+k,'blut','item'+k,lambda s=s:klingentropfen(s)))
    fig.jobs.append(('handtropfen'+k,'blut','hand'+k,lambda s=s:tropfen([(HW[s]+HF[s]@V(x,y,z)*F(HSC),l,.0036) for x,y,z,l in((.098,.012,.020,.045),(.098,-.031,.022,.070),(.094,.032,.022,.030))],12,2+s)))
# ================= SARG AUF DEM RUECKEN =================
LU=norm((.447,0,.894));LN=norm((-.894,0,.447));LO=V(.018,0,1.680);LB=basis(LN,LU)       # lokal: u quer (+u = Koerper rechts/links siehe SU), y hoch, n nach hinten; n=0 Vorderkante
SU=1 if LB[1,0]>0 else -1
BW,BH,BT=.306,.850,.118;BV=coffin(BW,BH,.58,.54,.27);BVi=[(a*.86,b*.955) for a,b in BV]
Llo,Lhi=V(-.40,-.22,1.24),V(.24,.22,2.16)
def lq(P): return (P-LO)@LB
def lpt(u,y,n): return LO+LB@V(u*SU,y,n)
def maser(p,ax,f=70,seed=0,amp=.0014):
    """Holzfaser laengs ax plus Risse"""
    w=p*V(*[.05 if i==ax else 1 for i in range(3)]);w=w+F(.006)*np.stack([noise(p,7,seed)]*3,-1);return F(amp)*(1-F(2)*np.abs(noise(w,f,seed+1)))+F(amp*.6)*noise(w,f*2.3,seed+2)-F(amp*2.4)*np.maximum(np.abs(noise(w,f*.55,seed+5))*F(-9)+F(.9),0)
def bruchf(p):
    """unten herausgebrochener Boden, <0 = weg"""
    u,y=p[:,0],p[:,1];r=np.stack([u,y,0*u],-1).astype(F);return -(y+F(.165)+F(2.2)*np.maximum(np.abs(u)-F(.02),0)-F(.05)*noise(r*V(1,.25,1),26,3)-F(.022)*noise(r*V(1,.25,1),75,4)+0*u)
@sdf('sargboden','sargholz','chest',Llo,Lhi,.0017)
def _(P):       # Rueckwand aus zwei breiten Brettern, unten zersplittert
    p=lq(P);u,y,n=p.T;d=poly(u,y,BV);fu=np.abs(u+F(.0015)*noise(p*V(0,1,0),9,3))-F(.0016);off=F(.0025)*(u>0);b=slab(d+F(.012),n-F(BT-.010)-off,.0095,.003);b=np.maximum(b,-fu);return smax(b,bruchf(p),.002)*F(.85)-maser(p,1,64,3,.0015)*F(.8)
@sdf('sargwand','sargholz','chest',Llo,Lhi,.0017)
def _(P):       # Seitenbretter und Kopfbrett, laufen unten ueber den Bruch hinaus
    p=lq(P);u,y,n=p.T;d=poly(u,y,BV);r=slab(np.abs(d+F(.0095))-F(.0095),n-F(BT/2),BT/2-.004,.003);r=smax(r,-fussweg(u,y),.002);r=smax(r,-(y+F(BH/2-.020)+F(.035)*(u*SU>0)-F(.020)*noise(p*V(1,.2,1),40,6)),.002);nah=np.abs(np.abs(n-F(BT*.5))-F(.001))-F(.0010);r=smax(r,-np.maximum(nah,-(d+F(.0035))),.001);return r*F(.9)-maser(p,1,58,9,.0015)*F(.8)
def fussweg(u,y): return np.maximum(np.abs(u)-F(BW/2*.54-.022),y+F(.36))
def leiste(p,n0,seed):
    """Rahmenleisten rundum mit Gehrungsfugen"""
    u,y,n=p.T;d=poly(u,y,BV);w=F(.0016)*np.maximum(noise(p,26,seed),-.2);r=slab(np.abs(d+F(.013))-F(.0185)+w,n-F(n0),.0085,.0035);r=smax(r,-fussweg(u,y),.002);r=smax(r,-(y+F(BH/2-.045)+F(.03)*(u*SU>0)-F(.014)*noise(p*V(1,.2,1),44,seed)),.002);j=F(1.)
    for i in range(6):
        a=V(*BV[i],0);b0=V(*BV[i-1],0);b1=V(*BV[(i+1)%6],0);h=norm(norm(b0-a)+norm(b1-a));q=p*V(1,1,0)-a;j=np.minimum(j,np.maximum(np.abs(q@np.cross(h,V(0,0,1)))-F(.0013),ln(q)-F(.045)))
    return smax(r,-j,.0012)
@sdf('sargrahmen','sargholz','chest',Llo,Lhi,.0016)
def _(P): p=lq(P);return np.minimum(leiste(p,.004,3),leiste(p,BT+.004,5))*F(.9)-maser(p,1,80,12,.0011)*F(.8)
def nagel(P,L,r=.0058): return U(*[ell(P,c,(r,r,r*.75),LB) for c in L])
@sdf('sargnaegel','eisen','chest',Llo,Lhi,.0012)
def _(P):
    L=[]
    for n0 in(-.0045,BT+.0125): L+=[lpt(a,b,n0) for a,b in walk(BV,.115,.013) if b>-.38]
    return nagel(P,L)+F(.0004)*fbm(P,90,2)
@sdf('sargfutter','futter','chest',Llo,Lhi,.0016)
def _(P):       # verrottetes Steppfutter, braun
    p=lq(P);u,y,n=p.T;d=poly(u,y,BV)+F(.021);w=.066;a=(u+y*F(.60))/F(w);b=(u-y*F(.60))/F(w);fa=np.abs(a-np.round(a));fb=np.abs(b-np.round(b));st=np.minimum(fa,fb);kn=np.exp(-((fa*fa+fb*fb)/F(.022)))
    puff=F(.020)*np.sqrt(np.clip(st*2,0,1))*(1-F(.8)*kn)+F(.0032)*np.abs(noise(p*V(1.6,.7,1),40,4))+F(.0016)*noise(p,90,3);fl=n-F(BT-.024)+puff;riss=np.minimum(ell(p,(.055,.10,0),(.030,.060,9),rot(0,0,-25)),ell(p,(-.075,.25,0),(.016,.040,9),rot(0,0,20)))+F(.016)*noise(p,36,7)
    bod=np.maximum(np.maximum(np.maximum(d,-fl),n-F(BT-.018)),-riss);sei=slab(np.abs(d+F(.006)+puff*F(.45))-F(.0045)-puff*F(.45),n-F(BT*.52),BT*.40,.004);r=np.minimum(bod,sei);return np.maximum(r,bruchf(p)+F(.02)-F(.2)*0)*F(.62)
# Deckel: Scharnier an der linken Laengsseite, nach hinten aufgeklappt
LD=norm(V(BV[3][0]-BV[4][0],BV[3][1]-BV[4][1],0));DE=V(BV[4][0],BV[4][1],0);DO=norm(np.cross(V(0,0,1),LD));DO=DO if DO[0]>0 else -DO
PHI=np.radians(44);DP=V(.010,0,BT+.006);DA=DO*F(np.cos(PHI))+V(0,0,1)*F(np.sin(PHI));DNn=-DO*F(np.sin(PHI))+V(0,0,1)*F(np.cos(PHI))       # DA: vom Scharnier weg, DNn: Innenseite
_dv=[V(a,b,0)-DE for a,b in BV];DV=[(float(q@-DO),float(q@LD)) for q in _dv]              # (Abstand vom Scharnier, laengs)
def dq(P):
    p=lq(P)*V(SU,1,1)-DE-DP;return np.stack([p@DA,p@LD,p@DNn],-1).astype(F)
def dpt(a,b,c): x=DE+DP+DA*F(a)+LD*F(b)+DNn*F(c);return LO+LB@(x*V(SU,1,1))
_dc=np.array([dpt(a,b,c) for a in(-.03,BW+.03) for b in(-.28,.70) for c in(-.05,.05)]);Dlo,Dhi=_dc.min(0),_dc.max(0)
@sdf('sargdeckel','sargholz','chest',Dlo,Dhi,.0017)
def _(P):
    p=dq(P);a,b,n=p.T;d=poly(a,b,DV);k=(a-F(.02))/F(.094)+F(.02)*np.sin(b*5);fu=np.abs(k-np.round(k))*F(.094)-F(.0014);br=slab(d+F(.008),n+F(.002)*np.round(k)%2*F(.001),.0095,.003);br=np.maximum(br,-np.maximum(fu,-(np.abs(n)-F(.005))));w=F(.0025)*np.maximum(noise(p,26,8),-.2)
    r=slab(np.abs(d+F(.013))-F(.0170)+w,n,.0170,.0035);kr=slab(np.maximum(np.minimum(np.abs(b-F(.06))-F(.017),np.abs(b-F(.40))-F(.017)),d+F(.02)),n-F(.014),.0085,.003);return np.minimum(np.minimum(br,r),kr)*F(.88)-maser(p,1,64,16,.0015)*F(.8)
@sdf('deckelnaegel','eisen','chest',Dlo,Dhi,.0012)
def _(P):
    M=np.stack([dpt(1,0,0)-dpt(0,0,0),dpt(0,1,0)-dpt(0,0,0),dpt(0,0,1)-dpt(0,0,0)],-1);L=[dpt(a,b,c) for a,b in walk(DV,.12,.013) for c in(-.0170,.0170)];return U(*[ell(P,c,(.0058,.0058,.0045),M) for c in L])
@sdf('scharniere','eisen','chest',Dlo-.05,Dhi+.05,.0013)
def _(P):
    p=lq(P)*V(SU,1,1)-DE-DP;q=dq(P);r=None;o=p@DO;l=p@LD;n=p[:,2]
    for b in(.10,.47):
        z=np.abs(l-F(b))-F(.036);k=np.maximum(np.abs(np.mod((l-F(b)+F(.036))/F(.0144),1)-F(.5))*F(.0144)-F(.0068),z);zy=np.maximum(np.sqrt((o-F(.004))**2+(n+F(.001))**2)-F(.0075),k);f1=np.maximum(slab(np.maximum(z,np.abs(n+F(.034))-F(.034)),o+F(.0065),.0032,.001),-1.);f2=slab(np.maximum(np.abs(q[:,1]-F(b))-F(.036),np.abs(q[:,0]-F(.024))-F(.026)),q[:,2]+F(.0195),.0032,.001) if 0 else slab(np.maximum(np.abs(q[:,1]-F(b))-F(.036),np.abs(q[:,2])-F(.018)),q[:,0]+F(.002),.0030,.001)
        e=U(zy,f1,f2);
        for y in(-.022,.022):
            for x in(-.022,-.050): e=np.minimum(e,ell(np.stack([n-F(x),l-F(b+y),o+F(.0022)],-1),(0,0,0),(.0050,.0050,.0035)))
        r=e if r is None else np.minimum(r,e)
    return r+F(.0009)*fbm(P,55,3)
def rope(pts,R,pitch=6.):
    """Geschlagenes Seil aus drei Litzen"""
    st=.0036*DETAIL_()**.6;p=resample(pts,st);t=norm(np.gradient(p,axis=0));u=norm(np.cross(t[0],(.31,.17,.93)));us=[u]
    for i in range(1,len(p)): u=norm(u-t[i]*(u@t[i]));us.append(u)
    us=np.array(us);w=np.cross(t,us);s=np.arange(len(p))*st;out=[]
    for k in range(3):
        a=s*2*np.pi/(R*pitch)+k*2*np.pi/3;c=p+(us*np.cos(a)[:,None]+w*np.sin(a)[:,None])*F(R*.50);v,f=sweep(c,R*.56,14);m=len(p)*14;i=np.arange(m);j,l=i//14,i%14;cc=c[j];v[:m]=cc+(v[:m]-cc)*(1+.085*np.cos(l*2*np.pi/14*5+s[j]*2*np.pi/(R*2.2)))[:,None].astype(F);out.append((v,f))
    return join(out)
def huelle(y,mit=True,off=.0125):
    """Seilweg: konvexe Huelle um Sarg und Deckel in der Ebene y"""
    from scipy.spatial import ConvexHull
    vs=np.array(BV);w=np.interp(y,[vs[2][1],vs[1][1],vs[0][1]],[BV[3][0],BV[4][0],BV[5][0]])+.008;pts=[(sx*w,z) for sx in(-1,1) for z in(-.006,BT+.013)]
    if mit:
        c=np.array([lpt(0,0,0)]);
        for a in np.linspace(0,BW,30):
            for cc in(-.02,.02):
                b=(y-(DE+DP+DA*F(a)+DNn*F(cc))[1])/LD[1];x=DE+DP+DA*F(a)+LD*F(b)+DNn*F(cc)
                if poly(np.array([a],F),np.array([b],F),DV)[0]<.004: pts.append((x[0],x[2]))
    pts=np.array(pts);h=pts[ConvexHull(pts).vertices];n=len(h);out=[]
    for i in range(n):         # um off nach aussen, Ecken gerundet
        a,b,c=h[i-1],h[i],h[(i+1)%n];n0=np.array([(b-a)[1],-(b-a)[0]])/np.linalg.norm(b-a);n1=np.array([(c-b)[1],-(c-b)[0]])/np.linalg.norm(c-b)
        for t in np.linspace(0,1,5): m=n0*(1-t)+n1*t;out.append(b+m/np.linalg.norm(m)*off)
    out.append(out[0]);return resample(np.array([(a,0,b) for a,b in out]),.008)[:,[0,2]]
@part('seile','rope','chest')
def _():
    out=[]
    for y,mit in((.090,True),(-.135,True)):
        for j in(0,1):
            h=huelle(y,mit,.0125);t=np.linspace(0,1,len(h));out.append(rope(np.array([lpt(a,y+(j-.5)*.024+.012*np.sin(t_*6.28+j*2.4+y*30)-.010*np.sin(t_*3.14),n) for (a,n),t_ in zip(h,t)]),.0118))
    for sd in(1,-1):                                     # Traggurte: aus dem Sarg ueber die Schultern unter das Tuch
        out.append(rope(np.array([lpt(sd*.098,.16,.070),lpt(sd*.106,.10,.030),lpt(sd*.108,.055,-.004),lpt(sd*.112,.0,-.035),lpt(sd*.120,-.06,-.075)]),.0135))
    return join(out)
# ================= LATERNE =================
HK_=[(.115,.060,1.560),(.215,.064,1.680),(.292,.072,1.775),(.362,.092,1.905),(.445,.122,2.010),(.545,.160,2.060),(.640,.196,2.040),(.694,.216,1.975),(.702,.220,1.935)]
def stab():
    from scipy.interpolate import splprep,splev
    tck,_=splprep(np.array(HK_).T,s=0,k=3);return np.stack(splev(np.linspace(0,1,150),tck),-1).astype(F)
@part('laternenstab','eisen','chest')
def _():
    p=resample(stab(),.004);u=np.linspace(0,1,len(p));m=sweep(p,np.interp(u,[0,.35,.9,1],[.0135,.0120,.0088,.0070])*(1+.05*np.sin(u*70)),20,bump=.12,seed=3,bf=45);i=int(.30*len(p));t=norm(p[i+3]-p[i-3]);k=mesh(lambda P:U(cyl(P,p[i]-t*.022,p[i]+t*.022,.0185,.004),torus((P-p[i]-t*F(.020))@basis(t,(0,1,0)),.0165,.0060),torus((P-p[i]+t*F(.020))@basis(t,(0,1,0)),.0165,.0055))+F(.0008)*fbm(P,60,3),p[i]-.05,p[i]+.05,.0012*DETAIL_())
    e=p[-1];o=mesh(lambda P:torus((P-e+V(0,0,.012))[:,[0,2,1]],.0140,.0042),e-.03,e+.03,.0010*DETAIL_());return join([m,k,o])
LC=V(.702,.220,1.770);LK=1.18
def lam(P): return (P-LC)/F(LK)
def sechs(q,r,k=6,o=0.): a=np.arctan2(q[:,1],q[:,0])+F(o);s=F(2*np.pi/k);a=np.mod(a+s/2,s)-s/2;return ln(q[:,:2])*np.cos(a)-F(r)
@sdf('laterne','eisen','lampe',LC-V(.09,.09,.13),LC+V(.09,.09,.16),.0011)
def _(P):
    q=lam(P);x,y,z=q.T;o=np.pi/6;b=slab(sechs(q,.050,6,o),z+F(.075),.0065,.002);b=np.minimum(b,slab(sechs(q,.040,6,o),z+F(.088),.0070,.003));t=slab(sechs(q,.050,6,o),z-F(.050),.0050,.002)
    dach=np.maximum(sechs(q,.060,6,o)+(z-F(.054))*F(1.05),np.maximum(F(.054)-z,z-F(.092)))*F(.7);dach=np.maximum(dach,-(np.maximum(sechs(q,.055,6,o)+(z-F(.054))*F(1.05),F(.050)-z)*F(.7)));kn=U(slab(sechs(q,.021,6,o),z-F(.093),.005,.002),slab(ln(q[:,:2])-F(.013),z-F(.103),.009,.004))
    a=np.arctan2(y,x);s=np.pi/3;a2=np.mod(a+s/2+np.pi/6,s)-s/2;r=ln(q[:,:2]);c=np.stack([r*np.cos(a2),r*np.sin(a2),z],-1);st=cap(c,(.0545,0,-.072),(.0545,0,.050),.0038);gr=cap(c,(.0655,0,.057),(.022,0,.094),.0030)
    w=np.maximum(np.abs(z+F(.012))-F(.0026),np.abs(sechs(q,.0475,6,o))-F(.0022));rg=torus(np.stack([x,z-F(.121),y],-1),.0110,.0030);return (U(b,t,dach,kn,st,w,rg,gr)+F(.0009)*fbm(P,60,3))*F(LK)
LCD=[(float(LC[0])+.002,float(LC[1])-.001,float(LC[2])-.081,.0235,.068),(float(LC[0])-.027,float(LC[1])+.018,float(LC[2])-.081,.0130,.030),(float(LC[0])+.018,float(LC[1])+.030,float(LC[2])-.081,.0115,.020)]
@sdf('kerze','wax','lampe',LC-.10,LC+V(.075,.075,.02),.0010)
def _(P): return candles(P,LCD,4)
@sdf('docht','under','lampe',LC-.08,LC+.06,.0007)
def _(P): return wicks(P,LCD)-F(.0007)
@sdf('flamme','flame','lampe',LC-.08,LC+.08,.0008)
def _(P): return flames(P,LCD[:1])
@part('laternenkette','eisen','lampe')
def _(): e=stab()[-1]-V(0,0,.024);return chain(np.array([e+V(0,0,.004),LC+V(0,0,.121*LK+.006)]),.024,.0036,2)
# ================= TUCH =================
_CD=os.path.expanduser('~/un/cache')
def merk(key,arr,fn):
    """Zwischenspeicher fuer gerechneten Stoff"""
    f=f'{_CD}/GraveGhoul_{hashlib.md5(key.encode()+b"".join(np.round(a,5).tobytes() for a in arr)).hexdigest()[:12]}.npy'
    if os.path.exists(f): return np.load(f)
    r=fn();np.save(f,r);return r
def koerper(P,o,beine=True,huefte=0.,bein=0.):
    d=rumpfhaut(P)
    if beine:
        for s in(1,-1): d=np.minimum(d,np.minimum(cap(P,HIPJ[s]+V(0,s*bein,0),KNE[s],.092+bein,.070),cap(P,KNE[s],ANK[s],.085,.075)))
        d=np.minimum(d,ell(P,V(-.10,0,1.00),(.115+huefte,.185+huefte,.13)))
    return d-(F(o) if np.isscalar(o) else o)
def tuch(Y,k,seed,mask,th,relief=None,off=0.,ins=None):
    """Feinnetz mit Webfalten, gerissenem Rand und Rolle am Saum. ins: Punkt innen, legt aussen fest"""
    Z=upgrid(Y,max(2,round(k/DETAIL_())));n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)))
    if ins is not None: n=n*np.sign(((Z-np.asarray(ins,F))*n).sum())
    U_,T=g2(*Z.shape[:2]);r=F(.0022)*fbm(Z,30,3,seed)+F(.0016)*np.abs(noise(Z,70,seed+3)).astype(F)+F(.0052)*(F(.5)-np.abs(noise(Z*V(1,1,.55)+F(.02)*np.stack([noise(Z,9,seed+5)]*3,-1),15,seed+6))).astype(F)
    if relief is not None: r=r+relief(U_,T,Z).astype(F)
    M=mask(U_,T,Z);W=(Z+n*(r+F(off))[...,None]).astype(F);R=np.pad(M,1);R=M&~(R[:-2,1:-1]&R[2:,1:-1]&R[1:-1,:-2]&R[1:-1,2:])      # Rissraender glaetten, sonst Treppen
    for _i in range(6):
        S=np.zeros_like(W);c=np.zeros(M.shape+(1,),F);Wp=np.pad(W*R[...,None],((1,1),(1,1),(0,0)));Rp=np.pad(R,1)
        for i in(-1,0,1):
            for j in(-1,0,1): S+=Wp[1+i:Wp.shape[0]-1+i,1+j:Wp.shape[1]-1+j];c+=Rp[1+i:Rp.shape[0]-1+i,1+j:Rp.shape[1]-1+j][...,None]
        W=np.where(R[...,None]&(c>1),W*F(.35)+S/np.maximum(c,1)*F(.65),W).astype(F)
    return sheet(W,M,th)
def riss(U_,T,L,B,seed,zack=.10,tief=.16,loch=.55,spitz=None,seite=.012):
    """True = Tuch. L Laenge (m, ueber U), B Breite (m); zack Abstand der Zungen in m, tief Tiefe in m"""
    x=(U_*B).astype(F);l=np.interp(U_[:,0],np.linspace(0,1,len(L)),L).astype(F)[:,None] if np.ndim(L) else F(L);p=np.stack([x,0*x,0*x],-1);y=(T*l).astype(F);p2=np.stack([x,y,0*x],-1)
    k=x/F(zack)+F(.9)*noise(p,F(.55/zack),seed);s=np.abs(k-np.floor(k)-F(.5))*2;h=F(.55)+F(.45)*noise(np.stack([np.floor(k),0*x,0*x],-1).astype(F),1.7,seed+1)
    b=F(tief)*(s*h+F(.30)*(F(.5)+F(.5)*noise(p,F(2.2/zack),seed+2)))+F(.012)*np.abs(noise(p2,75,seed+3))+F(.006)*np.abs(noise(p2,210,seed+4))
    if spitz is not None: b=b+F(spitz)*np.abs(U_-F(.5))*2
    m=y<l-b;e=np.minimum(U_,1-U_)*F(B);m&=e>F(seite)*np.maximum(noise(p2,13,seed+5)+F(.5)*noise(p2,45,seed+6),0)*np.clip(T*3,0,1)
    kr=np.round(k);sl=noise(np.stack([kr,0*x,0*x],-1).astype(F),2.3,seed+8)>.05;an=l-F(tief)*(F(1.15)+F(.35)*noise(np.stack([kr,0*x,0*x],-1).astype(F),1.3,seed+9))
    m&=~(sl&(y>an)&(np.abs(k-kr)*F(zack)+F(.003)*noise(p2,60,seed+10)<F(.012)*np.clip((y-an)/F(tief),0,1)));m&=~((fbm(p2,11,3,seed+7)>F(loch))&(T>.25));return m
def oben(fn,x,y):
    """hoechste Stelle des Koerpers ueber (x,y)"""
    z=np.linspace(1.95,1.0,120,dtype=F);P=np.stack([np.repeat(x[:,None],120,1),np.repeat(y[:,None],120,1),np.repeat(z[None],len(x),0)],-1).astype(F);d=fn(P.reshape(-1,3)).reshape(len(x),120);i=np.argmax(d<0,1);return np.where((d<0).any(1),z[i],1.55).astype(F)
VER='9'
AM=np.radians(np.array([42,320]))
LMx=[42,48,56,68,90,118,150,180,210,242,270,288,298,308,320]
LM1=[.32,.42,.48,.40,.375,.45,.48,.42,.48,.45,.365,.30,.25,.19,.13]
LM2=[.28,.50,.61,.46,.430,.55,.62,.48,.62,.55,.420,.36,.29,.21,.14]
def mantel(L,seed,o,n=190,m=54):
    u,t=g2(n,m);a=lerp(AM[0],AM[1],u);l=np.interp(np.degrees(a[:,0]),LMx,L)[:,None]+.050*np.clip(-np.cos(a[:,:1]),0,1);r0=.078;r=r0+l*t;C=V(.335,0,0);x=C[0]+r*np.cos(a);y=r*np.sin(a)
    col=baked(lambda P:koerper(P,o,False),(-.45,-.62,.75),(.60,.62,1.90),.013);z0=oben(col,x[:,0].astype(F),y[:,0].astype(F))[:,None]+.006;z=z0+(1.80-z0)*np.clip(t*5,0,1)+.010*np.sin(a*11+seed)*t+.008*np.sin(a*23+seed*2)*t;X=np.stack([x,y,z],-1).astype(F)
    pin=((t<.03)&(np.abs(np.degrees(a)-180)<128)).astype(F)
    return merk(f'mantel{seed}'+VER,[X,np.array([o]),SHO[1],BHU],lambda:drape(X,pin,col,seed=seed,steps=250,iters=12,gust=0,bendk=.14)),L
def loecher(Z,L,seed): return U(*[ell(Z,c,r).reshape(Z.shape[:2]) if 0 else ell(Z.reshape(-1,3),c,r).reshape(Z.shape[:2]) for c,r in L])+(F(.012)*noise(Z,34,seed)+F(.006)*noise(Z,95,seed+1))
@part('mantel','purpur','chest')
def _():
    Y,L=mantel(LM1,41,.036);LL=np.interp(np.linspace(42,320,60),LMx,L)
    def ms(U_,T,Z): return riss(U_,T,LL,1.75,41,.115,.115,.60)&(loecher(Z,[((.130,.285,1.565),(.060,.09,.036)),((.095,.300,1.545),(.030,.09,.030)),((.24,-.255,1.535),(.030,.05,.026)),((-.055,-.215,1.50),(.05,.05,.034)),((-.05,.225,1.50),(.045,.05,.032))],5)>0)
    return tuch(Y,6,4,ms,.0042,ins=(.05,0,1.3))
@part('mantelunten','purpur','chest')
def _():
    Y,L=mantel(LM2,57,.022);LL=np.interp(np.linspace(42,320,60),LMx,L);return tuch(Y,5.5,8,lambda U_,T,Z:riss(U_,T,LL,2.05,57,.095,.22,.50),.0036,ins=(.05,0,1.3))
@part('mantelsaum','purpur','chest')
def _():       # dicker Wulst um den Halsausschnitt
    Y,L=mantel(LM1,41,.036);r=[]
    for j in range(3):
        p=Y[:,1+j]+V(.012-.010*j,0,.004+.003*j);p=np.stack([np.convolve(np.r_[[p[0,i]]*3,p[:,i],[p[-1,i]]*3],np.ones(7)/7,'valid') for i in range(3)],-1);p=resample(p,.006);t=np.linspace(0,1,len(p));r.append(sweep(p,(.019-.003*j)*(1+.22*np.sin(t*31+j*2)+.12*np.sin(t*73))*np.clip(np.minimum(t,1-t)*14,.1,1)**.6,26,rb=.012*np.clip(np.minimum(t,1-t)*14,.1,1)**.6,bump=.22,seed=j+3,bf=36))
    return join(r)
def bahn(y0,y1,L,seed,n=46,m=96):
    """lange Tuchbahn am Ruecken neben der Wirbelsaeule"""
    u,t=g2(n,m);y=lerp(y0,y1,u);xs=np.linspace(-.40,.20,240,dtype=F);z=1.60
    d=koerper(np.stack([xs,0*xs+(.12 if y0>0 else -.12),0*xs+z],-1).astype(F),.012,False);x0=float(xs[np.argmax(d<0)])-.004;s=t*L;x=x0-.20*np.clip(s/.40,0,1);zz=z-np.where(s<.40,s*.866,.346+(s-.40));ym=(y0+y1)/2;w=.42+.60*np.clip(t*3.2,0,1)**.8;ym=ym*(.62+.38*np.clip(t*3.2,0,1))
    X=np.stack([x+(.004+.022*np.clip(t*3,0,1))*np.sin(u*13+seed),ym+(y-(y0+y1)/2)*w,zz],-1).astype(F)
    col=baked(lambda P:koerper(P,np.interp(P[:,2],[1.12,1.36],[.040,.012]).astype(F),True,.026,.020),(-.50,-.50,.30),(.40,.50,1.72),.013);return merk(f'bahn{seed}'+VER,[X],lambda:drape(X,(t<.02).astype(F),col,seed=seed,steps=240,wind=(-.5,0,0),gust=.4,bendk=.14))
for nm,y0,y1,L,sd in(('bahnL',.066,.325,1.08,61),('bahnR',-.325,-.066,1.02,67)):
    fig.jobs.append((nm,'purpur','capeA',lambda y0=y0,y1=y1,L=L,sd=sd:tuch(bahn(y0,y1,L,sd),7,sd,lambda U_,T,Z:riss(U_,T,L,.27,sd,.080,.36,.46,None,.030),.0040,relief=lambda U_,T,Z:.7*falten(U_*.27,T,sd),ins=(.1,0,1.0))))
def rock(a0,a1,Lf,seed,n,m,flare,wind,o,top=0.,amp=.026,wellen=12):
    u,t=g2(n,m);a=lerp(np.radians(a0),np.radians(a1),u);P0=[ring_pt(x,SB+.012,o) for x in a[:,0]];p=np.array([q[0] for q in P0]);nn=np.array([norm(q[1]*V(1,1,0)) for q in P0]);L=np.array([Lf(np.degrees(x)) for x in a[:,0]])[:,None] if callable(Lf) else Lf
    X=(p[:,None]+nn[:,None]*(flare*t*L+amp*np.sin(a*wellen+seed)*t**.5)[...,None]+V(0,0,-1)*(L*t)[...,None]).astype(F)
    return merk(f'rock{seed}'+VER,[X],lambda:drape(X,(t<.025).astype(F),baked(lambda P:koerper(P,o,True,.006,.016),(-.52,-.50,.10),(.42,.50,1.24),.013),seed=seed,steps=220,wind=wind,bendk=.14))
INS=(-.09,0,.9)
B_=lambda n:.36 if n>70 else .19
def falten(x,T,sd):
    """schwere, unregelmaessige Laengsfalten, oben gerafft"""
    q=np.stack([x+.012*np.sin(T*5+sd),T*.10,0*T],-1).astype(F);return (.012*noise(q,22,sd)+.0075*(.5-np.abs(noise(q,34,sd+1))))*np.clip(T*7,0,1)
for nm,mat,a0,a1,L,sd,n,m,o,z,tf,lo,k,bn in(
  ('rockobenL','lumpen',37,162,.34,31,96,36,.0165,.085,.17,.55,5,'skirtF'),('rockobenR','lumpen',-162,-37,.33,37,96,38,.0235,.090,.19,.55,5,'skirtF'),
  ('rockuntenL','lumpen',46,167,.50,33,96,50,.0105,.100,.22,.50,4.5,'skirtB'),('rockuntenR','lumpen',-167,-48,.47,39,96,48,.0105,.095,.22,.50,4.5,'skirtB'),
  ('huefttuchL','purpur',58,112,.60,43,52,62,.0125,.070,.34,.46,5,'skirtF'),('huefttuchR','purpur',-124,-50,.74,47,60,66,.0205,.075,.30,.46,5,'skirtF')):
    fig.jobs.append((nm,mat,bn,lambda a0=a0,a1=a1,L=L,sd=sd,n=n,m=m,o=o,z=z,tf=tf,lo=lo,k=k:tuch(rock(a0,a1,L,sd,n,m,.22,(0,0,0),o),k,sd,lambda U_,T,Z:riss(U_,T,L,.36 if n>70 else .19,sd,z,tf,lo),.0038,relief=lambda U_,T,Z:falten(U_*B_(n),T,sd),ins=INS)))
@part('hinterschurz','schuerze','skirtB')
def _():
    Y=rock(138,222,1.02,53,60,92,.10,(-.1,0,0),.010,amp=.016,wellen=9);return tuch(Y,6,53,lambda U_,T,Z:riss(U_,T,1.02,.28,53,.075,.24,.52,.30,.03),.0050,ins=INS)
@part('fleischfetzen','fleisch','skirtB')
def _():
    """zerfaserter Gesaessmuskel haengt durch den Riss im Rock"""
    r=np.random.default_rng(12);out=[]
    for j in range(44):
        y=r.uniform(-.066,.066);l=(.52-.28*(abs(y)/.066)**1.4)*r.uniform(.75,1.08);t=np.linspace(0,1,60);z0=1.150-.115*(abs(y)/.066)**2.2+r.uniform(-.035,.012);x=np.interp(z0-l*t,[.6,.75,.95,1.05,1.12,1.17],[-.236,-.246,-.258,-.250,-.232,-.200])+r.uniform(-.006,.010);p=np.stack([x+.004*np.sin(t*5+j),y*(1-.45*t)+.009*np.sin(t*6+j*1.3),z0-l*t],-1).astype(F);out.append(sweep(p,r.uniform(.0040,.0115)*np.interp(t,[0,.12,.5,.9,1],[.15,.9,1,.45,.10]),14,bump=.35,seed=j,bf=80))
    return join(out)
# ---------- Schuerze vorn ----------
SL=.90
def schurzgitter():
    n,m=64,92;a=np.linspace(-1.35,1.35,400);R=np.array([ring_pt(x,SB+.012,.0145) for x in a],dtype=object);P0=np.stack(R[:,0]).astype(F);u,t=g2(n,m);yy=np.linspace(-.142,.158,n);p=np.stack([np.interp(yy,P0[:,1],P0[:,i]) for i in range(3)],-1)
    B=.300;X=np.stack([p[:,None,0]+.05*np.clip(t*4,0,1)+.006*np.sin(u*np.pi*5)*np.clip(t*3,0,1),p[:,None,1]+(np.linspace(-B/2,B/2,n)+.008-yy)[:,None]*np.clip(t*4,0,1),p[:,None,2]-t*SL],-1).astype(F)
    return merk('schurz'+VER,[X],lambda:drape(X,(t<.02).astype(F),baked(lambda P:koerper(P,.034),(-.30,-.45,.05),(.42,.45,1.24),.013),seed=71,steps=230,wind=(.25,0,0),gust=.4,bendk=.50))
def schurzmaske(U_,T,Z): return riss(U_,T,SL,.30,71,.100,.27,.66,.08,.006)
@part('schurz','schuerze','skirtF')
def _():
    def rel(U_,T,Z):
        e=np.minimum(U_,1-U_)*.30;r=-.0022*np.exp(-((e-.014)/.0025)**2)+.0020*np.exp(-((e-.014)/.0030)**2)*(np.mod(T*SL/.013,1)<.5)+.0018*(e<.013);q=np.stack([U_*.30,T*SL*.5,0*T],-1).astype(F);r=r+.0030*np.abs(noise(q,22,5))+.0016*(1-2*np.abs(noise(q,50,6)));h=np.maximum(np.abs(U_-.30)-.17,np.abs(T-.40)-.060);return r+.0035*sstep(.006,-.006,h)-.0014*np.exp(-((h+.022)/.005)**2)*(np.mod((U_+T*3)*20,1)<.5)
    return tuch(schurzgitter(),6.5,22,schurzmaske,.0055,rel,ins=(-.5,0,.6))
def blutlauf(U_,T,seed,B):
    """Laufspuren: je Spalte ein Anfang und ein Ende"""
    q=np.stack([U_*B,0*U_,0*U_],-1).astype(F);p=np.stack([U_*B,T*SL*.35,0*U_],-1).astype(F);a=np.exp(-((U_-.60)/.23)**2);n=noise(q,26,seed)+.5*noise(q,60,seed+1);return (a*(1+.6*n)+.30*noise(p,18,seed+2)+.16*noise(p,48,seed+4)-.62+.55*np.clip((T-.48)*2.2,-.9,.55)-F(2.6)*np.clip(F(.44)+.10*n-T,0,1))
@part('schurzblut','blut','skirtF')
def _():
    def rel(U_,T,Z): g=blutlauf(U_,T,81,.30);return .0030*np.clip(g*6,0,1)**.5+.0014*np.maximum(noise(np.stack([U_*.30,T*SL*.4,0*T],-1).astype(F),40,7),0)-.0010
    return tuch(schurzgitter(),6.5,22,lambda U_,T,Z:schurzmaske(U_,T,Z)&(blutlauf(U_,T,81,.30)>0),.0030,lambda U_,T,Z:rel(U_,T,Z)+.0030*np.abs(noise(np.stack([U_*.30,T*SL*.5,0*T],-1).astype(F),22,5)),.0040,ins=(-.5,0,.6))
@part('schurztropfen','blut','skirtF')
def _():
    Z=upgrid(schurzgitter(),4);U_,T=g2(*Z.shape[:2]);m=schurzmaske(U_,T,Z);out=[];r=np.random.default_rng(2)
    for u in(.40,.50,.60,.68,.77,.86):
        i=int(u*(len(Z)-1));w=slice(max(0,i-7),i+8);e=np.array([np.nonzero(c)[0].max() if c.any() else 0 for c in m[w]]);k=int(np.argmax(e));p=Z[w][k,e[k]-2];out.append((p+V(.003,0,.004),min(float(p[2])-.03,r.uniform(.045,.12)),.0042))
    return tropfen(out,12,8)
# ================= BLUT AUF DER BRUST =================
@sdf('brustblut','blut','chest',(-.10,-.20,1.08),(.36,.20,1.60),.0016)
def _(P):
    T,k=unbend(P);x,y,s=T.T;ph=np.arctan2(y,x-F(.085));m=np.exp(-(ph/F(.42))**2)*sstep(.24,.34,s)*(1-sstep(.60,.70,s));d=torso_s(T)+F(.043)-F(.027)*m*(F(.75)+F(.5)*noise(P,24,3))-F(.010)*sstep(.02,.12,F(.18)-s)-F(.011)*fbm(P,26,3,5)-F(.0045)*(1-2*np.abs(noise(P*V(1,1,.5),46,6)))
    n=F(.35)*noise(P*V(1,1,.35),24,91)+F(.25)*noise(P*V(1,1,.4),60,92);return smax((d-F(.0045)-F(.0025)*noise(P*V(1,1,.4),50,93))*k,(np.abs(ph)-F(.55)-n)*F(.07),.004)*F(.85)
@part('rippentropfen','blut','chest')
def _():
    r=np.random.default_rng(31);out=[]
    for k in range(1,7):
        for sd in(1,-1):
            p,n,a=rippe(k,sd);w=welt(p)
            for j in range(1): i=int(r.uniform(.72,.98)*63);out.append((w[i]+V(.002,0,-.006),r.uniform(.022,.085),r.uniform(.0026,.0042)))
    return tropfen(out,10,9)
def parts(only=None): return fig.build(only=only)
_b=dict(target=(0,0,(842-471)/381),span=1000/381,el=1,lens=130)
CLOSE={'blattv':dict(_b,az=0),'blatts':dict(_b,az=90),'blatth':dict(_b,az=180),
 'kopf':dict(target=(.48,0,1.56),span=.52,az=-26,el=4),'kopfl':dict(target=(.46,0,1.56),span=.56,az=70,el=4),'brust':dict(target=(.12,0,1.36),span=.80,az=-16,el=0),'seite':dict(target=(0,0,1.38),span=.85,az=88,el=4),'ruecken':dict(target=(-.05,0,1.42),span=1.1,az=165,el=8),
 'schaufel':dict(target=(.20,-.44,.42),span=.92,az=-30,el=6),'bein':dict(target=(0,0,.45),span=1.0,az=-25,el=8),'laterne':dict(target=(.55,.16,1.86),span=.55,az=-30,el=6)}

# Gelenke: Name -> (Elternknochen, Lage)
_t=lambda v:tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',_t(fwd(.06,0,.0))),'spine':('hips',_t(fwd(.0,0,.14))),'chest':('spine',_t(fwd(.0,0,.36))),'head':('chest',_t(fwd(.05,0,.70))),'jaw':('head',_t(kw(-.3,0,-1.0))),
 'capeA':('chest',(-.13,0.,1.58)),'skirtF':('hips',_t(ring_pt(0.)[0])),'skirtB':('hips',_t(ring_pt(np.pi)[0])),'lampe':('chest',_t(stab()[-1]))}
for s,k in((1,'L'),(-1,'R')):
    JOINTS.update({'arm'+k:('chest',_t(SHO[s])),'fore'+k:('arm'+k,_t(ELB[s])),'hand'+k:('fore'+k,_t(HW[s])),'item'+k:('hand'+k,_t(GO[s])),'kette'+k:('fore'+k,_t(FE[s]+basis(FN[s],(-.2,s,0))@V(0,.104,0))),
     'thigh'+k:('hips',_t(HIPJ[s])),'shin'+k:('thigh'+k,_t(KNE[s])),'foot'+k:('shin'+k,_t(ANK[s]))})
