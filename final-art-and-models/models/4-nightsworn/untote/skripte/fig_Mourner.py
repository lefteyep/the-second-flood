"""HE_Mourner, Selka, nach ~/un/blatt/Mourner.png gemessen: 340 Bildpunkte je Meter, Boden y = 905, Mitte x = 228 (vorn), 580 (Seite, blickt nach
links; gemalt ist dort die Glockenseite, also mit der eigenen rechten Seite gespiegelt vergleichen), 1029 (hinten). Alte Fassung: fig_MournerAlt2.py.
Nimmt Knochenarme und Tuchhelfer aus fig_GraveKing, Zaehne und Kieferbogen aus fig_GraveGuard."""
from untot import *
import fig_GraveKing as GK, fig_GraveGuard as GG
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import binary_opening,map_coordinates, maximum_filter, gaussian_filter
H=2.66;FORMAT=(1000,1200)
fig=Fig('Mourner');part=fig.part
KH=1.25
def sdf(n,m,b,lo,hi,h,slack=0.): return fig.sdf(n,m,b,np.minimum(lo,hi),np.maximum(lo,hi),h*KH,slack)
MATS={k:dict(GK.MATS[k]) for k in('altknochen','schaedelbein','altleder','rand')}
MATS.update({
 'schlund':dict(a='#0B0607',b='#050304',rough=.8,metal=0,f=8,bump=.3,bf=120,edge='#120A0A',ew=.1,dirt='#020101',dw=.9),
 'purpur':dict(a='#5F3E68',b='#372240',stain=.15,rough=.92,metal=0,f=6,bump=.5,bf=300,edge='#A083A6',ew=.70,dirt='#120A15',dw=.8,sheen=.25,team=1),
 'kleid':dict(a='#1F1E23',b='#101013',stain=.10,rough=.9,metal=0,f=6,bump=.5,bf=300,edge='#4E4850',ew=.35,dirt='#0A080A',dw=.7,sheen=.25),
 'mumie':dict(a='#6E5A47',b='#4A3A2D',rough=.55,metal=0,f=16,bump=.6,bf=160,edge='#9A8468',ew=.45,dirt='#1A110B',dw=.95,sss=.03),
 'eisen':dict(a='#3A383B',b='#1F1E21',rough=.45,metal=.8,f=12,bump=.5,bf=90,edge='#8E8782',ew=.9,dirt='#0B0A0A',dw=.95,rust=.10),
 'deckel':dict(a='#2B292D',b='#19181B',rough=.62,metal=.2,f=7,bump=1.2,bf=60,edge='#6C6667',ew=.7,dirt='#0A090A',dw=.9),
 'deckelrand':dict(a='#7A6F68',b='#4C4441',rough=.45,metal=.8,f=12,bump=.6,bf=80,edge='#BBAEA2',ew=.9,dirt='#15110F',dw=.95),
 'glocke':dict(a='#453A2D',b='#231D17',rough=.5,metal=.55,f=9,bump=.6,bf=70,edge='#94784F',ew=.9,dirt='#120D09',dw=.95,rust=.15),
 'haar':dict(a='#626065',b='#343237',rough=.6,metal=0,f=40,bump=.2,bf=300,edge='#96949A',ew=.35,dirt='#1F1D20',dw=.8,rnd=.2)})
if os.environ.get('TON'): MATS.update({k:dict(a='#8A8580',b='#8A8580',rough=.75,metal=0,f=5,bump=.1,bf=100,edge='#A09A94',ew=.15,dirt='#4A4541',dw=.5) for k in list(MATS)+['wax','parch','flame','under']})
K_=340.
def vp(px,py,x=0.): return V(x,(px-228)/K_,(905-py)/K_)          # Punkt aus der Vorderansicht
def pch(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float);o=np.argsort(a);f=PchipInterpolator(a[o],b[o]);lo,hi=a.min(),a.max();return lambda z:f(np.clip(z,lo,hi)).astype(F)
def netz(b,h,s=.0050): k=s*.72*DETAIL**.65;return g2(int(b/k),int(h/k))
def falten(ph,t,seed):
    """weiche, unregelmaessige Falten: laufen zusammen und auseinander, jede eigene Tiefe"""
    n=lambda a,b,k:noise(np.stack([ph*a,t*b,0*t],-1).astype(F),1.,seed+k);q=ph+.85*n(.33,.9,0)+.22*n(.9,2.2,3);k=np.floor(q);g=np.clip(.60+.75*noise(np.stack([k*3.7,t*1.1,0*t],-1).astype(F),1.,seed+1),.12,1.15)
    f=(1-np.abs(2*(q-k)-1)**1.7)*g;p=q*1.9+.4*n(1.1,1.7,5);e=1-np.abs(2*(p-np.floor(p))-1)**1.5;return .80*f+.24*e*(.5+.6*n(.7,2.4,6))*np.clip(t*2,.2,1)
def lumpen(X,seed,tief=.3,zunge=.16,loch=.60,seite=0.,schlitz=.5):
    """zerfetzter Saum in Metern: lange spitze Zungen, daran kleinere, Fransen; Risse laufen nach oben, Loecher laenglich mit gezackten Raendern"""
    n,v=X.shape[:2];B=float(np.median(np.linalg.norm(np.diff(X,axis=0),axis=-1).sum(0)));L=float(np.median(np.linalg.norm(np.diff(X,axis=1),axis=-1).sum(1)));U_,T=np.meshgrid(np.linspace(0,B,n),np.linspace(0,1,v),indexing='ij');y=T*L
    N=lambda a,b,k,o=1:(noise if o==1 else (lambda p,f,sd:fbm(p,f,o,sd)))(np.stack([U_*a,y*b,0*y],-1).astype(F),1.,seed+k)
    ph=U_/zunge+.8*noise(np.stack([U_/zunge*.6,0*y,0*y],-1).astype(F),1.,seed);w=.09*N(7,5,11)+.10*N(34,24,12)+.08*N(80,50,13);k0=np.floor(ph+w);g=.55+.45*noise(np.stack([k0*5.3,0*y,0*y],-1).astype(F),1.,seed+3)
    zz=lambda x:np.abs((x%1)-.5)*2;c=tief/L*(.95*zz(ph+w)**.72*np.clip(g+.25,.35,1.2)+.30*(.5+.5*noise(np.stack([k0*2.9,0*y,0*y],-1).astype(F),1.,seed+4))+.24*zz(ph*2.7+w*3)**1.3+.13*zz(ph*6.7+w*5)+.07*zz(ph*17+w*8))
    m=T<1-np.clip(c,0,.95);d=np.abs(ph-np.round(ph)+.5*w);m&=~((d<.035*np.clip((T-(1-tief/L*(1+.5*schlitz)))*L/max(tief*.5,.02),0,1)))
    h=fbm(np.stack([U_*7.5,y*2.3,0*y],-1).astype(F),1.,3,seed+4)+.16*N(38,16,5)+.10*N(80,40,6);m&=~((h>loch)&(y>.16));e=np.minimum(U_,B-U_)
    if seite>0: m&=e>seite*np.clip(y*2.2,0,1)*(.55+.9*np.abs(N(3,7,7))+.45*np.abs(N(3,22,8))+.35*np.abs(N(3,60,9)))
    return m
_GL=GK.glatt
def legen(X,seed,mask,col=None,th=.0032,fein=.0022,runden=5):
    gl=_GL;GK.glatt=lambda Z,m:gl(Z,GK.inseln(binary_opening(m,np.ones((3,3)))|(m&(np.indices(m.shape).min(0)<2))),3)
    try: return GK.legen(X,seed,lambda Z:lumpen(Z,seed,**mask),col,th,fein,runden)
    finally: GK.glatt=gl
def tz(**k): return k

# ================= KOPF (Schaedel-cm) =================
HO=V(-.062,.014,2.345);KS=.0128;HM=rot(3,-38,2)
hd=lambda P:((P-HO)@HM/F(KS)).astype(F)
hw=lambda p:(HO+(np.asarray(p,F)*F(KS))@HM.T).astype(F)
KC=V(-.3,0,-1.4);KA=rot(0,41,0)                                 # Unterkiefer weit offen
def ab(p): q=p.copy();q[:,1]=np.abs(q[:,1]);return q
def hoehlen(q,k=1.): return smin(ell(q,(9.0,3.25,-.05),(4.3,2.25*k,1.95*k),rot(0,0,12)@rot(-18,0,0)),ell(q,(5.4,2.8,-.1),(3.4,1.45*k,1.35*k)),.8)
def masse(p):
    q=ab(p)
    d=ell(p,(-2.0,0,3.4),(8.6,6.5,7.0));d=smin(d,ell(p,(3.6,0,4.3),(5.1,5.1,5.3)),1.8)
    d=smax(d,-ell(q,(3.9,8.4,1.8),(3.4,2.2,3.6)),1.3)
    d=smin(d,ell(p,(4.9,0,-3.0),(4.3,3.5,3.7)),1.3);d=smin(d,ell(q,(-.2,3.4,-2.4),(4.2,2.2,2.4)),1.2);d=smin(d,ell(p,(-4.2,0,-2.4),(4.2,4.2,2.4)),1.5)
    d=smin(d,ell(q,(5.6,3.5,-.2),(2.6,2.6,3.4)),1.2)
    d=smin(d,tube(q,[(8.35,.6,2.75),(8.3,2.3,2.95),(7.2,4.4,2.35),(5.5,5.6,1.1),(4.9,5.8,-.7)],[.75,.80,.80,.72,.72],.6),.8)      # trauernde Brauen: aussen tief
    d=smin(d,tube(q,[(7.6,2.9,-2.3),(6.8,4.8,-2.4),(4.6,6.2,-2.2),(1.0,6.5,-1.7),(-1.6,6.0,-1.3)],[1.05,1.15,.72,.58,.72],.7),1.)
    d=smin(d,tube(p,[(8.4,0,1.9),(8.75,0,.6),(9.35,0,-.5)],[.80,.68,.45],.4),.6);return smin(d,ell(q,(-2.4,5.4,-3.2),(1.3,1.1,2.0)),.9)
def schmal(p): p=p.copy();p[:,1]*=F(1)+F(.20)*sstep(-1.8,-4.2,p[:,2])*sstep(2,6,p[:,0]);return p
def oben(p):
    p=schmal(p);q=ab(p);d=smax(masse(p),-hoehlen(q,1.22),.45)
    d=smax(d,-U(ell(q,(9.4,.76,-2.6),(3.4,.80,1.35),rot(-16,0,0)),ell(p,(9.7,0,-1.35),(3.2,.70,1.3))),.28);d=smin(d,tube(p,[(6.9,0,-1.4),(7.6,0,-3.4)],[.14,.24],.2),.25)
    return smin(smax(d,-ell(q,(6.3,4.7,-4.6),(2.0,1.3,1.6)),.8),GG._bogen(p,-4.55),.5)
def kieferp(p): q=((p-KC)@KA+KC).astype(F);q[:,1]*=F(1)+F(.20)+F(.14)*sstep(-3.5,-8.5,q[:,2])*sstep(0,6,q[:,0]);return q
def grenze(p): return p[:,1]-F(.10)+F(.35)*noise(p,.7,31)+F(.16)*noise(p,2.4,32)       # Haut nur auf ihrer rechten Haelfte
HLO,HHI=HO-V(.17,.13,.20),HO+V(.19,.13,.17)
@sdf('schaedel','schaedelbein','head',HLO,HHI,.0009)
def _(P):
    p=hd(P);d=oben(p);p=schmal(p);x,y,z=p.T
    o=np.stack([x+F(.35)*noise(p,1.2,6),y+F(.35)*noise(p,1.2,7),0*x],-1).astype(F);e=U(tube(o,[(7.6,.6,0),(5.4,1.6,0),(3.6,1.2,0),(2,2.4,0)],[.12,.11,.10,.05]),tube(o,[(5.4,1.6,0),(4.6,3.0,0),(4.9,4.4,0)],[.09,.07,.04]))
    d=np.where(z>3.0,smax(d,-np.maximum(e,-(d+F(.45))),.10),d);n_=noise(p,.42,21);d=d+F(.10)*np.exp(-(n_/F(.045))**2)*(z>.5)
    return GG._rauh(p,smin(d,GG._zahn(p,0,{(1,2),(-1,4)}),.06))/F(GG.KS)*F(KS)
@sdf('kiefer','schaedelbein','jaw',HO-V(.12,.12,.28),HO+V(.19,.12,.06),.0009)
def _(P): p=kieferp(hd(P));return GG._rauh(p,smin(GG._unterkiefer(p),GG._zahn(p,1,{(1,1)}),.06))/F(GG.KS)*F(KS)
@sdf('rachen','schlund','head',HLO-V(0,0,.04),HHI,.0022)
def _(P): p=hd(P);q=ab(p);return U(ell(p,(1.2,0,-6.6),(3.4,2.8,3.6)),np.maximum(ell(q,(6.2,2.7,-.1),(2.4,2.2,1.5)),oben(p)-F(.16)))*F(KS)
def runzeln(p):
    g=0.
    for k,z in enumerate((4.2,5.1,6.0,6.9)): g=g+F(.13)*np.exp(-((p[:,2]-F(z)-F(.35)*noise(p,.5,k)+F(.05)*p[:,1]**2)/F(.15))**2)*(p[:,0]>3)
    w=np.stack([p[:,0]*.5,p[:,1]*1.2,p[:,2]*.35],-1).astype(F);return g+F(.10)*np.abs(noise(w,2.1,5))+F(.05)*noise(p,3.2,8)
@sdf('haut','mumie','head',HLO,HHI,.0009)
def _(P):
    """lederne Haut, auf den Knochen geschrumpft: halb zugefallenes Auge, Ohr, eingefallene Wange, zurueckgezogene Lippe"""
    p=schmal(hd(P));q=ab(p);d=masse(p)-F(.30);d=smin(d,ell(q,(5.2,3.9,-4.2),(2.7,1.45,2.9)),1.4);d=smax(d,-ell(q,(6.0,6.3,-4.6),(2.6,1.7,2.0)),1.3)
    d=smin(d,tube(q,[(8.8,1.0,-4.25),(8.0,2.8,-4.35),(5.8,4.0,-4.9)],[.55,.50,.45],.4),.5)                                   # Lippe ueber den Zaehnen
    e=smax(d,-ell(q,(8.9,3.2,-.35),(3.6,2.1,1.5),rot(0,0,12)@rot(-20,0,0)),.35);e=smax(e,-ell(q,(5.6,2.8,-.2),(3.2,1.7,1.45)),.6)
    e=smax(e,-U(ell(q,(9.6,.80,-2.7),(3.2,.62,1.1),rot(-16,0,0)),ell(p,(10.0,0,-1.5),(3.0,.5,1.0))),.25)
    for r in(1.45,1.95,2.5): e=e+F(.09)*np.exp(-((ln((q-V(8,3.2,-.35))*V(0,.72,1.))-F(r))/F(.10))**2)*(p[:,0]>4)                  # Falten ums Auge
    m=p-V(-.9,-6.5,-1.6);oh=smax(ell(m,(0,-.5,0),(1.35,.55,2.1),rot(0,-8,0)@rot(0,0,-22)),-ell(m,(.35,-.95,.2),(.75,.5,1.25)),.25);e=smin(e,oh,.35)
    e=np.maximum(e+runzeln(p),grenze(p));return np.maximum(e,-(p[:,2]+F(6.3)))*F(KS)
@sdf('kieferhaut','mumie','jaw',HO-V(.12,.12,.28),HO+V(.19,.12,.06),.0009)
def _(P):
    r=hd(P);p=kieferp(r);q=ab(p);d=GG._unterkiefer(p)-F(.28);d=smin(d,tube(q,[(8.9,.9,-8.55),(7.8,2.6,-8.4),(5.2,4.2,-7.6),(3.4,5.0,-5.4)],[.40,.42,.42,.5],.4),.5)
    s=smin(d,tube(q,[(2.2,5.3,-1.6),(3.4,5.2,-4.4),(3.8,4.7,-7.6)],[.55,.42,.5],.5),.8);return np.maximum(np.maximum(s+runzeln(p),grenze(p)),p[:,2]+F(1.5))*F(KS)
# Wachstraenen: laufen senkrecht aus den Augenhoehlen und haengen vom Kiefer
def gesicht(p): return U(oben(p),GG._unterkiefer(kieferp(p)))
def traenen():
    out=[]
    for y,z0,z1,w in((.0400,-.2,2.205,.0026),(.0525,-.6,2.155,.0036),(.0465,-.4,2.285,.0024),(-.0400,-.2,2.170,.0033),(-.0515,-.6,2.235,.0026),(-.0460,-.4,2.300,.0024)):
        sg=1 if y>0 else -1;s0=hw([(7.5,sg*3.2,-1.75),(8.3,sg*3.2,-1.9),(8.7,sg*3.2,-2.25)]);zz=np.linspace(s0[-1][2]-.006,z1,26);n=60;xs=np.linspace(.22,-.10,n);Y=float(HO[1])+y
        Q=np.stack([np.tile(xs,(26,1)),np.full((26,n),Y),np.repeat(zz[:,None],n,1)],-1).astype(F);D=gesicht(hd(Q.reshape(-1,3))).reshape(26,n)<.12;x=np.where(D.any(1),xs[np.argmax(D,1)],-.05)
        for i in range(26):                                         # straffe Linie ueber die Vorspruenge
            for a in range(i):
                for b in range(i+1,26): x[i]=max(x[i],x[a]+(x[b]-x[a])*(i-a)/(b-a))
        P3=np.concatenate([s0,np.stack([x+.002,np.full(26,Y)+.0015*np.sin(zz*60),zz],-1)]);r=w*np.interp(np.linspace(0,1,29),[0,.12,.55,.88,1],[1.5,1.35,.85,.70,1.15]);out.append((P3,r))
    return out
@sdf('wachstraenen','wax','head',HO-V(.05,.10,.27),HO+V(.20,.10,.05),.0009)
def _(P):
    d=None
    for a,r in _tr(): e=tube(P,[tuple(v) for v in a],list(r),.003);d=e if d is None else smin(d,e,.003)
    p=hd(P)
    for s in(1,-1): d=smin(d,ell(p,(7.6,s*3.2,-1.75),(.8,1.15,.20),rot(-s*18,0,0))*F(KS),.004)
    return d+F(.0010)*noise(P,70,4)
_T=[None]
def _tr(): _T[0]=_T[0] or traenen();return _T[0]
# Halswirbel
HW=[V(*a) for a in((-.050,0,1.985),(-.046,.001,2.025),(-.044,.002,2.065),(-.044,.004,2.105),(-.047,.006,2.145),(-.053,.008,2.185),(-.062,.010,2.225))]
@sdf('hals','altknochen','neck',(-.21,-.11,1.95),(.05,.11,2.29),.0012)
def _(P):
    o=[]
    for k,c in enumerate(HW):
        q=((P-c)@rot(0,8-k*4,0)).astype(F);r=.040-.0012*k;o.append(np.maximum(np.sqrt(q[:,0]**2+(q[:,1]*F(.90))**2)-F(r)+F(.0055)*np.cos(q[:,2]*F(160)),np.abs(q[:,2])-F(.0155))-F(.002))
        m=ab(q);o.append(smin(tube(m,[(-.016,.024,0),(-.026,.050,-.004),(-.020,.068,-.012)],[.013,.011,.009],.006),tube(m,[(-.030,.02,0),(-.070,.008,-.008),(-.105,.008,-.022)],[.013,.011,.009],.006),.012))
    return SU(.006,*o)+GK.riss(P,18,61,.05,.003)+F(.0012)*noise(P,55,3)
@sdf('halskern','under','neck',(-.12,-.05,1.93),(.0,.06,2.29),.0022)
def _(P): return tube(P,[tuple(c+V(-.004,0,0)) for c in HW],[.031]*7,.01)

# ---------- Haar ----------
XL=lambda z:np.interp(z,[-4,-1.5,0,2,4,6.3,7.6,9],[-1.2,-.4,.6,1.8,3.0,5.0,6.6,8.0]).astype(F)
def kuppe(p): return smin(ell(p,(-1.8,0,3.6),(8.8,6.8,7.3)),ell(p,(3.6,0,4.3),(5.3,5.3,5.6)),1.8)
@sdf('haarkappe','haar','head',HLO,HHI,.0013)
def _(P):
    p=hd(P);a=np.arctan2(p[:,1],p[:,2]-F(.5));w=noise(np.stack([a*0,a*22,p[:,0]*.12],-1).astype(F),1.,3)+.6*noise(np.stack([a*0,a*60,p[:,0]*.15],-1).astype(F),1.,4)
    d=kuppe(p)-F(.10)-F(.16)*w;d=smax(d,p[:,0]-XL(p[:,2])+F(.3)*noise(np.stack([a*0,a*18,a*0],-1).astype(F),1.,8),.5);return np.maximum(d,-(p[:,2]+F(3.5)))*F(KS)
def sweep(Q,R,m=6):
    n,k=Q.shape[:2];T=norm(np.gradient(Q,axis=1));A=norm(np.cross(T,V(.31,.17,.93)));B=np.cross(T,A);a=np.arange(m)*2*np.pi/m;R=np.broadcast_to(R,(n,k)).astype(F)
    v=(Q[:,:,None]+R[:,:,None,None]*(np.cos(a)[None,None,:,None]*A[:,:,None]+np.sin(a)[None,None,:,None]*B[:,:,None])).astype(F).reshape(-1,3)
    I=np.arange(n*k*m).reshape(n,k,m);J=np.roll(I,-1,2);a0,b0,c0,d0=I[:,:-1],J[:,:-1],J[:,1:],I[:,1:];f=np.concatenate([np.stack([a0,b0,c0],-1).reshape(-1,3),np.stack([a0,c0,d0],-1).reshape(-1,3)])
    e=[];
    for j,s in((0,1),(k-1,-1)):
        for i in range(1,m-1): e.append(np.stack([I[:,j,0],I[:,j,i+1 if s>0 else i],I[:,j,i if s>0 else i+1]],-1))
    return v,np.concatenate([f]+e).astype(np.int32)
def straehnen(n,seed,rmin,rmax,m):
    """Straehnen: am Scheitel beginnend, ueber die Schlaefe, dann frei nach unten vor die Schulter"""
    r=np.random.default_rng(seed);k=30;Q=np.empty((n,k,3),F);R=np.empty((n,k),F);t=np.linspace(0,1,k)
    for i in range(n):
        s=1 if i%2 else -1;u=r.random();a0=s*(.06+.30*r.random());a1=s*(1.50+.22*r.random());zz=.5;x0=float(XL(np.array([6.8]))[0])+.4-2.6*u;x1=-.6-3.6*u+r.normal(0,.3)
        a=np.linspace(a0,a1,14);xx=np.linspace(x0,x1,14)+.25*np.sin(a*3+i);D=np.stack([a*0,np.sin(a),np.cos(a)],-1).astype(F);o=np.stack([xx,0*xx,0*xx+zz],-1).astype(F);p=shoot(kuppe,o,D,12,70)+D*(F(.12)+F(.9*r.random())*np.linspace(0,1,14)[:,None]**1.5).astype(F);w=hw(p)
        e=w[-1];vo=u<.55;L=r.uniform(.30,.56);zf=np.linspace(0,1,17)[1:];y1=s*r.uniform(.105,.180)+.01;x_=r.uniform(-.115,-.020) if vo else r.uniform(-.13,-.03);wa=r.uniform(.003,.012);ph=r.uniform(0,6)
        f=np.stack([e[0]+(x_-e[0])*zf**1.3+wa*np.sin(zf*7+ph),e[1]+(y1-e[1])*zf**1.2+s*.034*np.sin(np.pi*np.clip(zf*1.5,0,1))*r.uniform(.3,1.2)+wa*np.cos(zf*6+ph),e[2]-(min(L,max(.06,float(e[2])-r.uniform(2.045,2.21))) if vo else min(L,max(.10,float(e[2])-2.10)))*zf],-1);g=sstep(2.12,2.03,f[:,2]);f[:,0]+=(np.maximum(front(f[:,1],np.minimum(f[:,2],2.0),.018),f[:,0])-f[:,0])*g*vo;Q[i]=np.concatenate([w,f])
        R[i]=r.uniform(rmin,rmax)*np.interp(t,[0,.12,.55,.85,1],[.35,.9,1.,.6,.08])
    return sweep(Q,R,m)
@part('locken','haar','head')
def _(): return straehnen(700,3,.0012,.0027,5)
@part('haarfein','haar','head')
def _(): return straehnen(800,5,.0007,.0013,4)

# ---------- Kamm aus Zaunspitzen ----------
#      vorn: Spitze (px,py), Fuss (px,py); seitlich: Spitze x, Fuss x; Halbbreite, gross?
ZS=[((227.5,10),(228,60),631,606,.0095,1),((214.5,33),(214.5,62),626,611,.0055,0),((201,28),(205,64),641,617,.0085,1),((194,48),(197,76),643,628,.0050,0),((181.5,55),(190,92),656,640,.0080,1),((177.5,79),(186,108),664,652,.0065,2)]
def spitzen():
    o=[]
    for (a,b,sa,sb,w,g) in ZS:
        for s in((1,) if g==1 and a[0]>220 else (1,-1)):
            f=lambda q,sx:V((580-sx)/K_,s*(q[0]-228)/K_,(905-q[1])/K_);A,B=f(a,sa),f(b,sb);A=A+V(0,.006*s*0,0);o.append((B,A,w,g))
    return o
SP=spitzen();KLO,KHI=V(-.29,-.19,2.28),V(-.02,.19,2.66)
# Niedrige, zerbrochene Krone: Laenge je Zinke (Anteil des alten Stabes), Art: s = heile Spitze, b = abgebrochen (schraeger, ausgefranster Stumpf), k = umgeknickt
KR={0:(.34,'b'),1:(.58,'s'),2:(.30,'b'),3:(.42,'s'),4:(.46,'k'),5:(.26,'b'),6:(.55,'s'),7:(.50,'k'),8:(.20,'b'),9:(.40,'b'),10:(.50,'s')}
@sdf('kamm','eisen','head',KLO,KHI,.0011)
def _(P):
    d=None
    for i,(b,a,w,g) in enumerate(SP):
        n=norm(a-b);R=basis(norm(V(1,.0,.0)-n*n[0]),n);q=(P-b)@R;x,y,z=q.T;an,art=KR[i];w=max(w,.0062)*1.25;L=float(np.linalg.norm(a-b))*an+.012
        if art=='k':                                              # ab dem Knick zur Seite und nach hinten gebogen
            k=L*.55;s=(-1)**i;u=F(np.radians(40))*sstep(-.008,.012,y-F(k));c_,s_=np.cos(u),np.sin(u)*s;x,y,z=x*c_+(y-F(k))*s_,F(k)+(y-F(k))*c_-x*s_,z+F(.30)*np.maximum(y-F(k),0)
        r=F(.0012)*np.maximum(fbm(q,60,2,i),-.2)
        if art=='b':                                              # Bruch: schraeg, mit Zacken
            e=slab(poly(x,y,[(-w,-.012),(w,-.012),(w*.92,L-w*1.5),(w*.45,L-w*.2),(w*.15,L-w*1.0),(-w*.35,L+w*.7),(-w*.55,L-w*.5),(-w*.92,L-w*.1)] if i%2 else [(-w,-.012),(w,-.012),(w*.92,L+w*.5),(w*.5,L-w*.7),(w*.05,L-w*.1),(-w*.4,L-w*1.5),(-w*.92,L-w*1.1)])+r,z,w*.62,.0012)
        else:
            e=slab(poly(x,y,[(-w,-.012),(w,-.012),(w*.85,L-.024),(-w*.85,L-.024)])+r,z,w*.62,.0015);e=np.minimum(e,slab(poly(x,y,[(-w*1.0,L-.028),(-w*1.8,L-.020),(0,L+.004),(w*1.8,L-.020),(w*1.0,L-.028)])+r,z,w*.60,.002))
        d=e if d is None else np.minimum(d,e)
    br=lambda t:[tuple(lerp(SP[j][0],SP[j][1],t[k])) for k,j in enumerate(ZI)]
    def bo(tab):                                                  # Hoehe des Reifens je Abstand von der Mitte
        o=[]
        for j in ZI: b,a=SP[j][0],SP[j][1];z=(905-np.interp(abs((a[1]+b[1])/2)*K_,[0,13,25,33,42,47],tab))/K_;o.append(tuple(b+(a-b)*np.clip((z-b[2])/(a[2]-b[2]),.05,.93)))
        return o
    u=np.array(bo([51,53,57,69,86,105]));d=np.minimum(d,tube(P,br([-.12]*11),.0125,.004))
    d=np.minimum(d,tube(P,u[:5],[.0062]*4+[.0030],.003));d=np.minimum(d,tube(P,[u[10],u[9],u[8],u[7],u[7]*.55+u[6]*.45+V(.004,0,-.012)],[.0062]*4+[.0028],.003))   # Querreif in der Mitte gerissen, ein Ende haengt
    return d+F(.0014)*fbm(P,60,3)
ZI=[10,8,6,4,2,0,1,3,5,7,9]
@sdf('kammreif','eisen','head',HLO-V(.03,.02,0),HHI+V(0,.02,.02),.0013)
def _(P):
    """Reif: vom Kammfuss ueber die Schlaefen hinter die Ohren"""
    p=hd(P);e=(p-V(-1.2,0,5.0))@rot(0,38,0)[:,0];d=kuppe(p)-F(.55);b=slab(np.abs(e)-F(.55),d,.22,.1);return np.maximum(b,-(p[:,2]+F(1.)))*F(KS)+F(.0008)*fbm(P,60,2)

# ================= SARGDECKEL =================
LO=V(-.165,.176,2.158);_o=norm(V(-.30,.33,1.));_n=norm(V(.90,-.42,.25));_n=norm(_n-_o*(_n@_o));LR=np.stack([norm(np.cross(_o,_n)),_o,_n],-1).astype(F);LVS=coffin(.285,.450,.44,.54,.34)
LL,LH=V(-.40,-.02,1.86),V(.06,.40,2.42)
@sdf('deckel','deckel','clav',LL,LH,.0016)
def _(P):
    q=(P-LO)@LR;u,y,n=q.T;d=poly(u,y,LVS)+F(.003)*np.maximum(fbm(q,24,3,2),-.1);b=slab(d+F(.010),n,.011,.003);a,c=cells(q*V(1,1,0)+F(.010)*np.stack([noise(q,20,k) for k in(1,2,3)],-1),13,5);r=F(.0040)*sstep(.07,0,c-a)*sstep(-.25,.15,noise(q,9,4))
    return b+r*(np.abs(n)>.006)+F(.0018)*fbm(q,26,4,7)
@sdf('deckelrand','deckelrand','clav',LL,LH,.0014)
def _(P):
    q=(P-LO)@LR;u,y,n=q.T;w=F(.0022)*np.maximum(fbm(q,32,3,5),-.1)*2;d=poly(u,y,LVS)+w;b=slab(np.abs(d+F(.0115))-F(.0115),n,.0200,.0045)
    return np.minimum(b,rivets(np.stack([u,y,np.abs(n)],-1),walk(LVS,.125,.0135),.0048,0,.0205))+F(.0010)*fbm(P,50,3)

# ================= RUMPF =================
ZT=[1.36,1.48,1.56,1.64,1.74,1.86,1.95,2.02,2.08,2.14]
AT=[.165,.148,.134,.132,.150,.170,.160,.135,.100,.070];BT=[.190,.172,.162,.165,.190,.208,.205,.180,.120,.085];CX=[0,0,.005,.008,.010,.0,-.010,-.020,-.035,-.045]
def cxz(z): return np.interp(z,ZT,CX).astype(F)
def rumpf(P,o=0.):
    z=P[:,2];a=np.interp(z,ZT,AT).astype(F)+F(o);b=np.interp(z,ZT,BT).astype(F)+F(o);return (np.sqrt(((P[:,0]-cxz(z))/a)**2+(P[:,1]/b)**2+1e-9)-1)*np.minimum(a,b)
def front(y,z,o=0.):
    a=np.interp(z,ZT,AT)+o;b=np.interp(z,ZT,BT)+o;return np.interp(z,ZT,CX)+a*np.sqrt(np.maximum(1-(np.asarray(y)/b)**2,.02))
OE=[(a,b) for a,b in [((x-228)/K_,(905-y)/K_) for x,y in((196,208),(172,240),(162,275),(163,310),(176,340),(200,352),(212,372),(226,358),(240,380),(252,356),(272,344),(290,322),(299,284),(290,244),(262,208),(240,214),(226,206))]]
def loch(P):
    y,z=P[:,1],P[:,2];k=np.stack([y*1.6,z*.7,0*z],-1).astype(F);d=poly(y,z,OE)+F(.020)*noise(k,16,4)+F(.013)*np.abs(noise(k,40,5))+F(.006)*noise(k,90,6);return np.where(P[:,0]>cxz(z),d,F(.5))
@sdf('mieder','kleid','chest',(-.22,-.26,1.40),(.24,.26,2.12),.0018)
def _(P):
    l=loch(P);z=P[:,2];y=P[:,1];a=np.arctan2(y,P[:,0]);w=np.stack([y*9,z*2.0+y*2,P[:,0]*5],-1).astype(F)
    d=rumpf(P,.014)-F(.012)*np.abs(noise(w,2.2,3))**.8*sstep(1.98,1.6,z)-F(.006)*noise(w,5,4)-F(.012)*np.exp(-np.maximum(l,0)/F(.012));d=GK.schale(d,.010);d=np.maximum(d,-l*F(.7));return np.maximum(d,np.maximum(F(-.012)-guertz(P),z-F(2.030)))*F(.85)+F(.0010)*fbm(P,50,3)
@sdf('unterkleid','under','chest',(-.20,-.25,1.38),(.20,.25,2.05),.0036)
def _(P):
    z=P[:,2];d=GK.schale(rumpf(P,-.004),.010);d=np.maximum(d,-np.maximum(loch(P)-F(.02),-1+0*z));return np.maximum(np.minimum(d,slab(rumpf(P,-.008),guertz(P),.010)),np.maximum(F(-.010)-guertz(P),z-F(2.03)))
def rippe(k,s):
    z0=2.010-.056*k;f=(.62,.80,.92,.98,1.0,.97)[k];z1=z0-(.030+.018*k);e=(0,2,6,9,14,30)[k];pts=[]
    for a in np.linspace(174,e,18):
        t=np.radians(a);w=(174-a)/174;z=z0+.03*(1-w)-(z0-z1)*w**1.2-.022*np.sin(w*np.pi);zz=np.clip(z,1.5,2.05);A=np.interp(zz,ZT,AT)-.026;B=(np.interp(zz,ZT,BT)-.030)*f;pts.append((np.interp(zz,ZT,CX)+A*np.sign(np.cos(t))*abs(np.cos(t))**.9,.010+s*(B*abs(np.sin(t))**.9+.016*w),z+(.020*(w-.8)*5*(k>2) if w>.8 else 0)))
    return pts
RIP=[(k,s,rippe(k,s)) for k in range(6) for s in(-1,1)]
@sdf('rippen','altknochen','chest',(-.20,-.23,1.60),(.21,.24,2.08),.0014)
def _(P):
    d=None
    for k,s,pts in RIP:
        r=np.interp(np.arange(18),[0,3,10,15,17],[.010,.0088,.0098,.0100,.0125]);e=tube(P*V(1,1,.72),[(a,b,c*.72) for a,b,c in pts],list(r),.004);d=e if d is None else np.minimum(d,e)
    x=lambda z:float(front(.01,z,-.022));st=tube(P*V(1.5,1,1),[(x(z)*1.5,.012+dy,z) for z,dy in((2.015,0),(1.96,.002),(1.90,-.002),(1.84,.001),(1.785,0),(1.735,.003))],[.034,.027,.022,.025,.021,.008],.016)/F(1.3);d=smin(d,st,.012)
    return d+GK.riss(P,20,31,.05,.003)+F(.0012)*fbm(P*V(1,1,2),45,3)
@sdf('wirbel','altknochen','spine',(-.20,-.10,1.40),(.09,.10,2.0),.0020)
def _(P): return U(*[vertebra(P,(lerp(-.045,-.075,min(1,(z-1.44)/.4)),.004,z),rot(0,4,0),1.75) for z in np.arange(1.45,1.98,.052)])
@sdf('schluesselbein','altknochen','chest',(-.10,-.24,1.94),(.14,.24,2.10),.0014)
def _(P): q=ab(P);return tube(q,[(.080,.024,2.045),(.082,.070,2.062),(.045,.14,2.070),(-.01,.205,2.050)],[.017,.0115,.0110,.014],.01)+F(.0010)*fbm(P,50,3)
# Kerzen auf den Rippen
KE=[(216,262,.0180,.050),(267,288,.0175,.046),(200,311,.0190,.050)]
def kerzort(i): px,py,r,h=KE[i];y,z=(px-228)/K_,(905-py)/K_;return (float(front(y,z,.004)),y,z,r,h)
CD=[kerzort(i) for i in range(3)]
@sdf('kerzen','wax','chest',(.04,-.13,1.60),(.24,.17,2.02),.0010)
def _(P):
    d=candles(P,CD,3);r=np.random.default_rng(6)
    for i,(x,y,z,a,h) in enumerate(CD):
        d=smin(d,ell(P,(x-.004,y,z-.003),(a*1.25,a*1.35,a*.40)),.005)
        for k in range(6):
            dy=(k-2.5)*a*.46;L=(.03,.065,.10,.045,.080,.025)[(k+i)%6]*r.uniform(.8,1.15);xb=x+a*(1.12-.10*(k-2.5)**2);w=r.uniform(.0026,.0038);d=smin(d,tube(P,[(xb-.012,y+dy,z+.004),(xb,y+dy,z-.004),(xb+.001,y+dy+.001,z-L*.6),(xb+.000,y+dy,z-L)],[w*1.3,w*1.2,w*.75,w*1.25]),.004)
    return d+F(.0007)*noise(P,60,3)
@sdf('docht','under','chest',(.04,-.13,1.70),(.24,.17,2.03),.0008)
def _(P): return wicks(P,CD)
@sdf('flammen','flame','chest',(.04,-.14,1.70),(.24,.18,2.09),.0010)
def _(P): return GK.gross(flames,[(x,y,z+h-.004,a*.85,.004) for x,y,z,a,h in CD],1.0)(P)

# ================= ARME, HAENDE =================
SR,ER,WR=(-.045,-.205,1.975),(-.010,-.322,1.585),(.095,-.462,1.310)
SL,EL,WL=(-.045,.205,1.975),(-.010,.340,1.625),(.065,.462,1.905)
AK=.64
for sd,s,e,w in(('L',SL,EL,WL),('R',SR,ER,WR)):
    k=1 if sd=='L' else -1
    def _hu(P,s=s,e=e,k=k): m=(V(*s)+V(*e))/2;n=norm(V(*e)-V(*s));L=float(np.linalg.norm(V(*e)-V(*s)));return GK.humerus0((P-m)/F(AK)+m,tuple(m-n*(L/2/AK)),tuple(m+n*(L/2/AK)),(0,-k,.1))*F(AK)+F(.0010)*fbm(P,45,3)
    def _ua(P,e=e,w=w,k=k): m=(V(*e)+V(*w))/2;n=norm(V(*w)-V(*e));L=float(np.linalg.norm(V(*w)-V(*e)));return GK.unterarm0((P-m)/F(AK)+m,tuple(m-n*(L/2/AK)),tuple(m+n*(L/2/AK)),(.45,-k,0))*F(AK)+F(.0010)*fbm(P,45,3)+GK.riss(P*V(1,1,.5),18,71,.045,.002)
    sdf('oberarm'+sd,'altknochen','arm'+sd,np.minimum(s,e)-.07,np.maximum(s,e)+.07,.0016)(_hu);sdf('unterarm'+sd,'altknochen','fore'+sd,np.minimum(e,w)-.08,np.maximum(e,w)+.08,.0013)(_ua)
HS=1.52;HRr=hand_frame((.16,-.06,-1.),(0,1,0),(-1,0,0));GR=V(*WR)+HRr@(V(.078,0,.026)*F(HS))
HRl=hand_frame((.02,.40,.91),(-.96,.20,.0),(.28,-.90,.3))
def finger(q,pts,r,spitz=True):
    d=None
    for j,(a,b) in enumerate(zip(pts[:-1],pts[1:])):
        a=np.array(a);b=np.array(b);l=j==len(pts)-2 and spitz;e=tube(q,[a,lerp(a,b,.18),lerp(a,b,.55),lerp(a,b,.88),b],[r[j]*1.12,r[j]*.92,r[j]*.70,r[j]*(.55 if l else .86),r[j]*(.16 if l else 1.0)],.002);d=e if d is None else smin(d,e,.0016)
    return d
def offen(q):
    # geschlossene Kralle: gespreizt las sich die Hand aus der Spielkamera als Handzeichen
    d=None
    for k in range(7): e=ell(q,(.002+.012*(k%2),(-.020,-.013,-.004,.003,.011,.017,.022)[k],.001*(k%3)),(.0095,.0085,.0090));d=e if d is None else smin(d,e,.0022)
    for i,(y,sp,cu,ls) in enumerate(((.030,-2,(92,138,172),.98),(.0105,-1,(76,126,166),1.04),(-.010,1,(88,136,172),1.02),(-.029,2,(70,122,164),.96))):
        r=.0061*(1.,1.04,1.,.90)[i];kn=np.array((.086-.004*abs(i-1),y,-.002));pts=[np.array((.016,y*.55,0)),kn];s=np.radians(sp)
        for L,c in zip((.056,.041,.036),cu): c=np.radians(c);pts.append(pts[-1]+ls*L*np.array((np.cos(c)*np.cos(s),np.cos(c)*np.sin(s)+.15*np.sin(s),np.sin(c))))
        d=smin(d,finger(q,pts,[r*1.02,r*.98,r*.90,r*.82]),.0025)
    return smin(d,finger(q,[(.008,.020,.006),(.024,.036,.032),(.044,.026,.060),(.070,.004,.072)],[.0076,.0068,.0062]),.0025)
@sdf('handR','altknochen','handR',V(*WR)-V(.14,.12,.24),V(*WR)+V(.14,.12,.07),.0011)
def _(P): return fist((P-V(*WR))@HRr,HS,.0095,.84)+F(.0006)*fbm(P,90,2)
@sdf('handL','altknochen','handL',V(*WL)-V(.16,.24,.06),V(*WL)+V(.22,.22,.42),.0011)
def _(P): return offen(((P-V(*WL))@HRl)/F(HS))*F(HS)+F(.0006)*fbm(P,90,2)

# ================= GLOCKE =================
RG=.046;GT=GR+V(0,0,-RG*2-.018)                                      # Oberkante des Glockenkoerpers
GF=1.;BP=[(0,.012),(.060,.012),(.072,.004),(.074,-.012),(.092,-.040),(.118,-.070),(.121,-.110),(.124,-.150),(.132,-.215),(.146,-.290),(.164,-.350),(.190,-.405),(.207,-.445),(.205,-.462),(.186,-.460),(.160,-.400),(.140,-.340),(.120,-.250),(.108,-.120),(.085,-.055),(.05,-.020),(0,-.016)]
def gl(P):
    q=P-GT;r=np.sqrt(q[:,0]**2+q[:,1]**2);a=np.arctan2(q[:,1],q[:,0]);z=q[:,2];d=poly(r,z,BP);ra=np.interp(-z,[0,.012,.04,.07,.11,.15,.215,.29,.35,.405,.445],[.073,.074,.092,.118,.121,.124,.132,.146,.164,.190,.207]).astype(F);return q,r,a,z,d,r-ra
glo,ghi=GT-V(.23,.23,.62),GT+V(.23,.23,.16)
def krone2(x,y,s):
    """flache Krone wie auf dem Blatt: Reif, drei Zacken, runde Enden"""
    x=x/F(s);y=y/F(s);d=poly(x,y,[(-.72,-.62),(.72,-.62),(.80,-.32),(1.05,.45),(.50,.0),(0,.85),(-.50,.0),(-1.05,.45),(-.80,-.32)]);d=np.minimum(d,np.minimum(np.sqrt((np.abs(x)-F(1.05))**2+(y-F(.50))**2),np.sqrt(x*x+(y-F(.90))**2))-F(.13));return np.maximum(d,-(np.abs(y+F(.38))-F(.05)))*F(s)
@sdf('glocke','glocke','itemR',glo,ghi,.0021)
def _(P):
    q,r,a,z,d,n=gl(P);d=d-F(.0022)*fbm(P,18,4,2)+F(.0012)*noise(P,55,3)
    for zz,w,h in((-.088,.005,.006),(-.128,.004,.005),(-.300,.004,.006),(-.316,.0025,.004),(-.378,.006,.006),(-.440,.007,.005)): d=smin(d,slab(np.abs(z-F(zz))-F(w),n,h,.001),.003)
    k=a*F(13/np.pi);k=(k-np.round(k))*F(np.pi/13*.12);d=smin(d,ell(np.stack([k,z+F(.108),n],-1),(0,0,.003),(.0068,.0068,.0065)),.002)
    ph=(a+np.pi/3)%F(2*np.pi/3)-F(np.pi/3);u=ph*F(.134);d=smin(d,slab(krone2(u,z+F(.215),.047),n,.0075,.002),.0025)
    l=(a-F(.02))*F(.16)-F(.45)*(z+F(.30))-F(.016)*noise(P,22,3)-F(.006)*noise(P,60,4);cr=np.abs(l)-F(.0016)-F(.020)*np.clip(-z-F(.25),0,.25);d=np.maximum(d,-np.maximum(cr,z+F(.235)))                                           # alter Riss bis zum Rand
    for an,rr in((.42,.030),(-1.1,.022),(2.4,.028),(-2.6,.020)): d=smax(d,-(ell(q,(.205*np.cos(an),.205*np.sin(an),-.462),(rr,rr,rr*.8))+F(.006)*noise(P,50,2)),.004)
    ring=torus(np.stack([q[:,1],z-F(RG+.018),q[:,0]],-1),RG,.0135)*F(1)+F(.0012)*noise(P,40,8);return np.minimum(d,smin(ring,cyl(q,(0,0,0),(0,0,.022),.036,.005),.010))
@sdf('kloeppel','altknochen','itemR',GT-V(.07,.07,.62),GT+V(.07,.07,.02),.0016)
def _(P): q=P-GT;d=longbone(q,(0,0,-.10),(.004,-.006,-.545),.0195,1.5,1.95,(0,1,0));return smin(d,ell(q,(.004,-.006,-.535),(.026,.030,.026)),.012)+F(.0014)*fbm(P,45,3)+GK.riss(P*V(1,1,.4),16,55,.05,.003)

# ================= TUCH =================
ZR_=[1.56,1.50,1.42,1.33,1.19,.90,.60,.31,.14,.05,0]
RY=pch(ZR_,[.158,.160,.178,.203,.238,.290,.340,.420,.500,.575,.615]);RF=pch(ZR_,[.128,.130,.150,.180,.212,.240,.262,.298,.335,.365,.385]);RB=pch(ZR_,[.128,.130,.155,.190,.232,.295,.368,.450,.530,.610,.660])
def rockring(a0,a1,z0,z1,o,nf,amp,seed,mask,s=.0050,saum=0.,lauf=1.9,fein=.0026):
    """Bahn des Rocks zwischen den Winkeln a0 und a1 (0 = vorn, + = links): eng unter dem Guertel, nach unten weit"""
    u,t=netz(np.radians(a1-a0)*.42,z0-z1,s);a=np.radians(lerp(a0,a1,u));z=z0+(z1-z0)*t;c,sn=np.cos(a),np.sin(a);b=np.clip((1.56-z)/.34,0,1)
    f=falten(a*nf/(2*np.pi)+20,(z0-z)/lauf*1.4,seed);g=noise(np.stack([a*1.6,z*1.1,0*a],-1).astype(F),1.,seed+9);h=amp*(.22+.78*np.clip((1.45-z)/1.25,0,1)**.8);bod=sstep(.20,0.,z)
    d=o*(.35+.65*b)+h*(f-.35)+.026*g*np.clip((1.45-z)/.8,0,1)+bod*(.03*np.sin(a*nf*.9+3*g)+.035*g)+.022*t**5*(1+g);rx=np.where(c>0,RF(z),RB(z));z=z+saum*bod*(.5+.5*np.sin(a*nf*.8+g*4))**1.5
    X=np.stack([c*(rx+d),sn*(RY(z)+d),np.maximum(z,.006)],-1);return legen(X,seed,mask,None,.0034,fein)
@part('unterrock','kleid','skirtB')
def _(): return rockring(-186,186,1.52,.0,-.052,17,.062,3,tz(tief=.085,zunge=.09,loch=9.),saum=.030)
@part('rock','purpur','skirtF')
def _(): return rockring(-118,118,1.52,.020,-.008,17,.074,5,tz(tief=.20,zunge=.13,loch=.62),saum=.028)
@part('rock2','purpur','skirtF')
def _(): return rockring(-116,116,1.52,.10,.020,16,.070,33,tz(tief=.62,zunge=.13,loch=.60,seite=.05,schlitz=.9))
@part('ueberrockL','kleid','skirtB')
def _(): return rockring(40,176,1.52,.03,.022,19,.066,7,tz(tief=.62,zunge=.15,loch=.60,seite=.07,schlitz=.9))
@part('ueberrockR','kleid','skirtB')
def _(): return rockring(-176,-38,1.52,.02,.022,19,.066,11,tz(tief=.58,zunge=.15,loch=.60,seite=.07,schlitz=.9))
@part('ueberrock2','kleid','skirtB')
def _(): return join([rockring(a,b,1.52,z,.036,18,.058,s,tz(tief=.50,zunge=.12,loch=.58,seite=.06,schlitz=.9)) for a,b,z,s in((43,172,.34,37),(-172,-42,.36,39))])
@part('huefttuch','kleid','skirtB')
def _(): return join([rockring(a,b,1.52,z,.044,17,.052,s,tz(tief=.52,zunge=.13,loch=.58,seite=.06,schlitz=.9)) for a,b,z,s in((46,166,.62,17),(-166,-46,.66,19))])
# Schultermantel: vorn offen
ZM=[2.09,2.065,2.03,1.96,1.83,1.65,1.45]
MY=pch(ZM,[.120,.175,.240,.292,.322,.345,.372]);MF=pch(ZM,[.070,.095,.125,.160,.190,.196,.200]);MB=pch(ZM,[.110,.140,.175,.210,.232,.245,.260])
def mantel(a0,a1,z1,o,nf,amp,seed,mask,s=.0045):
    u,t=netz(np.radians(a1-a0)*.32,2.10-z1,s);a=np.radians(lerp(a0,a1,u));zz=pch([0,.12,.24,.38,1.],[2.090,2.068,2.030,1.95,z1]);z=zz(t);c,sn=np.cos(a),np.sin(a);f=falten(a*nf/(2*np.pi)+9,t*1.2,seed);w=.022*noise(np.stack([a*1.7,z*2.2,0*a],-1).astype(F),1.,seed+9)
    d=o+amp*(f-.2)*np.clip(t*1.5,.05,1)+w*np.clip(t*2,0,1);rx=np.where(c>0,MF(z),MB(z));return legen(np.stack([-.03+c*(rx+d),sn*(MY(z)+d),z+.016*np.abs(sn)],-1),seed,mask,None,.0034,.0024)
@part('mantel','kleid','chest')
def _(): return mantel(33,327,1.42,.004,15,.046,23,tz(tief=.36,zunge=.085,loch=.62,seite=.045,schlitz=.8))
@part('mantelunten','kleid','chest')
def _(): return mantel(48,312,1.27,-.022,14,.040,29,tz(tief=.34,zunge=.10,loch=.62,seite=.05,schlitz=.8))
@part('halstuch','kleid','chest')
def _():
    """zerrissener Kragen: weiter Ausschnitt, hinten hochgestellt, vorn Zipfel ueber der Brust"""
    u,t=netz(1.0,.20,.0036);a=u*2*np.pi-np.pi;c,s=np.cos(a),np.sin(a);f=falten(a*13/(2*np.pi)+5,t*.8,41);hi=np.clip(-c+.25,0,1.25);z0=2.046+.105*hi**1.2+.012*noise(np.stack([a*2,0*a,0*a],-1).astype(F),1.,43);L=.110+.07*hi;z=z0-L*t**1.25+.010*np.exp(-t/.06)
    R=.108+.012*hi+np.interp(t,[0,.10,.3,1],[.004,.0,.016,.062])+.020*(f-.3)*np.clip(t*2,.15,1);fx=np.where(c>0,1.05+.55*c*t,1.);X=np.stack([-.045+c*R*fx,s*(R*1.12+.020*t),z],-1);X[-1]=X[0]
    return legen(X,41,tz(tief=.10,zunge=.052,loch=.72,schlitz=.3),lambda P:rumpf(P,.018),.0034,.0024)
# Aermel: Schlauch bis zum Ellbogen, dann haengende weite Oeffnung
def aermel(P,s,e,o,r0,r1,r2):
    q=P-V(*s);n=norm(V(*e)-V(*s));t=q@n;b=q@norm(np.cross(n,(1,0,0)));w=np.stack([q[:,0]*9+t*3,b*9+t*2,t*2.6],-1).astype(F);d=SU(.04,cap(P,s,e,r0,r1),cap(P,e,o,r1,r2));return d+F(.020)*np.abs(noise(w,1.3,3))**.7+F(.010)*np.abs(noise(w,2.9,5))-F(.012)
OR_=lerp(V(*ER),V(*WR),.26);OL_=lerp(V(*EL),V(*WL),.50)
for sd,s,e,o,rr in(('R',SR,ER,OR_,(.070,.078,.074)),('L',SL,EL,OL_,(.070,.078,.066))):
    def _ae(P,s=s,e=e,o=o,rr=rr): n=norm(V(*o)-V(*e));t=(P-o)@n;q=P-o;l=ln(q-t[:,None]*n);d=aermel(P,s,e,o,*rr);d=np.maximum(d,t+F(.030)*np.abs(noise(P,22,4))+F(.016)*np.abs(noise(P,60,5)));return smax(d,-np.maximum(l-F(rr[2]-.012),-t-F(.12)),.004)*F(.85)+F(.0010)*fbm(P,50,3)
    sdf('aermel'+sd,'kleid','arm'+sd,np.minimum(np.minimum(s,e),o)-.13,np.maximum(np.maximum(s,e),o)+.12,.0022)(_ae)
def vorhang(A,B,ztop,z1,dick,nf,amp,seed,mask,u0=0.,u1=1.,o=0.,schw=(0,0),s=.0048):
    """haengende Aermelbahn: Schlaufe um die Linie A-B (waagrecht), oben auf der Hoehe ztop(l), l = 0 bei A, 1 bei B"""
    A,B=V(*A),V(*B);d=B-A;d[2]=0;L=float(np.linalg.norm(d));d=d/L;n=V(-d[1],d[0],0);U_L=(2*L+4*dick)*(u1-u0);H_=float(np.max(ztop(np.linspace(0,1,9))))-z1;u,t=netz(U_L,H_,s);w=lerp(u0,u1,u)*2*np.pi;c,sn=np.cos(w),np.sin(w);cs=np.sign(c)*np.abs(c)**.8;l=.5+.5*cs;zt=ztop(l)-.03*np.abs(sn)**2
    f=falten(w*nf/(2*np.pi)+4,t*.8,seed);g=np.clip(t*2.4,0,1);r=(dick*(.55+.45*g)+o)*np.sign(sn)*np.abs(sn)**.7;h=amp*(f-.3)*g;m=(A+B)/2;z=zt+(z1-zt)*t
    X=m*V(1,1,0)+d*((cs*(L/2+o+.02*g)+h*c)[...,None])+n*((r+h*sn)[...,None]);X=X+V(1,0,0)*(schw[0]*t**1.3)[...,None]+V(0,1,0)*(schw[1]*t**1.3)[...,None];X[...,2]=z;return legen(X,seed,mask,None,.0034,.0024)
# links: von der Koerperseite bis zur Oeffnung am Unterarm
zl=lambda l:np.interp(l,[0,.35,.7,1.],[1.60,1.60,1.70,1.765]);zr=lambda l:np.interp(l,[0,.4,1.],[1.62,1.60,1.525])
AL,BL=(-.060,.290,0),(.040,.420,0);AR,BR=(-.085,-.240,0),(.030,-.350,0)
@part('aermelbahnL','kleid','foreL')
def _(): return vorhang(AL,BL,zl,.70,.070,12,.034,51,tz(tief=.42,zunge=.10,loch=.60,schlitz=.8),o=.006,schw=(-.05,-.01))
@part('aermelfutterL','purpur','foreL')
def _(): return vorhang(AL,BL,zl,.86,.070,12,.034,53,tz(tief=.36,zunge=.10,loch=.60,seite=.03),.52,.93,.016,schw=(-.03,-.01))
@part('aermelbahnR','kleid','foreR')
def _(): return vorhang(AR,BR,zr,.62,.062,11,.032,57,tz(tief=.46,zunge=.10,loch=.60,schlitz=.8),o=.004,schw=(-.10,.045))
@part('aermelfutterR','purpur','foreR')
def _(): return vorhang(AR,BR,zr,1.02,.064,11,.030,59,tz(tief=.30,zunge=.09,loch=.60,seite=.03),-.12,.48,.014,schw=(-.06,.03))
# Schleier: mehrere zerfetzte Lagen, vom Kamm bis zum Boden
ZV=[2.500,2.455,2.400,2.338,2.16,1.985,1.69,1.37,1.07,.72,.485,.20,.05,0]
VX=pch(ZV,[-.120,-.172,-.222,-.258,-.300,-.335,-.372,-.405,-.445,-.515,-.570,-.640,-.690,-.720]);VW=pch(ZV,[.014,.050,.082,.100,.140,.172,.215,.262,.300,.345,.370,.405,.440,.455]);VD=pch(ZV,[.01,.03,.045,.05,.06,.10,.20,.26,.30,.34,.36,.38,.40,.40])
def schl(z0,z1,o,nf,amp,seed,mask,br=1.,s=.0050):
    u,t=netz(.95*br,z0-z1,s);a=(u-.5)*2;z=z0+(z1-z0)*t;f=falten(a*nf/2+15,(2.5-z)/2.2,seed);g=noise(np.stack([a*1.8,z*1.1,0*a],-1).astype(F),1.,seed+7);w=a*np.radians(82);gr=np.clip((2.52-z)/.40,.10,1);d=o*gr+amp*(f-.3)*gr+.030*g*gr+.085*t**4*(1.1+1.6*g);bod=sstep(.14,0,z)
    d=d+bod*(.03*np.sin(a*nf*2.1)+.02*g);sn=np.sin(w)/np.sin(np.radians(82));X=np.stack([VX(z)+VD(z)*(1-np.cos(w))-d*np.cos(w),VW(z)*br*sn+d*np.sin(w)*.7,np.maximum(z+bod*.022*np.abs(np.sin(a*nf*1.6)),.008)],-1)
    def K(P): return np.minimum((kuppe(hd(P))-F(.95))*F(KS),P[:,2]*0+1)
    return legen(X,seed,mask,K if z0>2.3 else None,.0038,.0022)
@part('schleier','purpur','capeA')
def _(): return schl(2.500,.012,-.010,13,.066,13,tz(tief=.16,zunge=.13,loch=.62,seite=.015))
def _lage(z1,o,nf,amp,seed,tief,br): return schl(2.500,z1,o,nf,amp,seed,tz(tief=tief,zunge=.125,loch=.55,seite=.05,schlitz=.8),br)
@part('schleier2','purpur','capeA')
def _(): return _lage(.24,.016,13,.056,15,.52,.98)
@part('schleier3','purpur','capeA')
def _(): return _lage(.62,.036,12,.050,17,.52,.96)
@part('schleier4','purpur','capeA')
def _(): return _lage(1.02,.056,12,.046,19,.52,.94)
@part('schleier5','purpur','capeA')
def _(): return _lage(1.42,.074,11,.040,21,.50,.90)
@part('schleier6','purpur','capeA')
def _(): return _lage(1.80,.088,10,.034,25,.36,.84)

# ================= GUERTEL, KETTEN, SIEGEL =================
def guertz(P): return P[:,2]-F(1.555)+np.where(P[:,0]>0,F(.105)*np.clip(1-np.abs(P[:,1]-F(.02))/F(.17),0,1),0)
def huefte(P,o): z=P[:,2]*0+F(1.50);a=F(.166)+F(o);b=F(.188)+F(o);return (np.sqrt((P[:,0]/a)**2+(P[:,1]/b)**2+1e-9)-1)*F(.19)
@sdf('guertel','eisen','hips',(-.23,-.25,1.40),(.24,.25,1.62),.0015)
def _(P):
    z=guertz(P);d=huefte(P,.010);b=slab(np.abs(z)-F(.0310),d,.0065,.0025);b=np.minimum(b,slab(np.abs(np.abs(z)-F(.0268))-F(.0045),d-F(.004),.0065,.002));a=np.arctan2(P[:,1]-F(.02),P[:,0]);k=np.round(a/.23)*F(.23);return np.minimum(b,ell(np.stack([(a-k)*F(.2),z,d-F(.007)],-1),(0,0,0),(.0058,.0058,.0055)))*F(.9)+F(.0012)*fbm(P,50,3)
def hx(y,o=0.): return .166*np.sqrt(max(1-(y/.188)**2,.02))+o
KL=[(200,384),(287,379)]
@sdf('guertelschlaufen','deckelrand','hips',(.0,-.16,1.46),(.27,.24,1.62),.0012)
def _(P):
    d=huefte(P,.010);r=[]
    for px,py in KL: y,z=(px-228)/K_,(905-py)/K_;e=np.maximum(np.abs(P[:,1]-F(y)-F(.2)*(P[:,2]-F(z)))-F(.020),np.abs(P[:,2]-F(z))-F(.037));e=np.where(P[:,0]>0,e,F(.1));r+=[slab(e,d-F(.006),.0115,.003),slab(np.abs(e+F(.004))-F(.004),d-F(.012),.0095,.002)]
    return U(*r)*F(.9)+F(.0010)*fbm(P,55,3)
# Huellflaeche: groesster Abstand ueber (Winkel, Hoehe) aus fertigen Tuechern
def feld(namen,cx=0.):
    f=os.path.expanduser(f'~/un/cache/Mourner_{DETAIL:g}.pkl');C=pickle.load(open(f,'rb')) if os.path.exists(f) else {};w=np.concatenate([C[k][3][0] for k in namen if k in C]);a=np.arctan2(w[:,1],w[:,0]-cx);r=np.hypot(w[:,0]-cx,w[:,1]);T=np.zeros((180,140));np.maximum.at(T,(((a+np.pi)/(2*np.pi)*180).astype(int)%180,np.clip((w[:,2]/.02).astype(int),0,139)),r)
    T=maximum_filter(T,3,mode=('wrap','nearest'));return gaussian_filter(T,(1.2,.8),mode=('wrap','nearest')),cx
def an(T,a,z,o):
    t,cx=T;a=np.asarray(a,float);z=np.asarray(z,float)*np.ones_like(a);r=map_coordinates(t,[((a+np.pi)/(2*np.pi)*180-.5)%180,z/.02-.5],order=1,mode='nearest')+o;return np.stack([cx+r*np.cos(a),r*np.sin(a),z],-1).astype(F)
def anyz(T,y,z,o):
    """Punkt vorn auf der Huelle mit festem y"""
    y=np.asarray(y,float);a=np.zeros_like(y)
    for _ in range(12): r=np.hypot(*(an(T,a,z,o)[...,:2]-np.array((T[1],0))).T).T;a=np.arcsin(np.clip(y/r,-.98,.98))
    return an(T,a,z,o)
def bogen(a,b,d,n=40): t=np.linspace(0,1,n);return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-4*d*t*(1-t)
def yz(px,py): return (px-228)/K_,(905-py)/K_
@part('guertelketten','rand','hips')
def _():
    T=feld(('rock','rock2','ueberrockL','ueberrockR','ueberrock2','huefttuch'));out=[]
    def k(P2,o,L,w,s): y,z=P2;out.append(chain(anyz(T,y,z,o),L,w,s))
    k(bogen(yz(202,398),yz(285,394),.235),.016,.046,.0058,1);k(bogen(yz(208,420),yz(292,515),.215),.016,.046,.0058,2);k(bogen(yz(196,398),yz(194,466),0,14),.018,.036,.0050,3);k(bogen(yz(288,394),yz(295,514),0,22),.018,.036,.0050,4)
    a=np.linspace(-.72,-2.35,46);z=1.50-.17*np.sin(np.linspace(0,np.pi,46))**.9;out.append(chain(an(T,a,z,.012),.044,.0056,5));return join(out)
SG=[(194.5,485,.050,0),(295,534,.047,1)]
def siegelort(i): T=feld(('rock','rock2','ueberrockL','ueberrockR','ueberrock2','huefttuch'));px,py,r,k=SG[i];y,z=yz(px,py);x=max(float(anyz(T,np.array([y+a]),z+b,.018)[0][0]) for a in(-.04,0,.04) for b in(-.04,0,.04));return V(x,y,z),basis((1,y*.9,-.02)),r,k
def wachs(q,r,k):
    a=np.arctan2(q[:,1],q[:,0]);rr=np.sqrt(q[:,0]**2+q[:,1]**2);w=F(r)*(1+.035*np.sin(a*3+k)+.025*np.sin(a*7+k*2));d=slab(rr-w,q[:,2],.0065,.002)-F(.002);d=smax(d,-slab(rr-F(r*.80),q[:,2]-F(.0105),.0050),.002);d=smin(d,slab(krone2(q[:,0],q[:,1]+F(r*.05),r*.45),q[:,2]-F(.0045),.0045,.001),.0015)
    for j,(x,l,wd) in enumerate(((-.55,.45,.10),(-.12,.95,.14),(.28,.55,.10),(.62,.80,.09))): l*=1.+.2*np.sin(j+k*2);y0=-np.sqrt(1-x*x);d=smin(d,tube(q,[(r*x,r*(y0+.08),.004),(r*x,r*(y0-l*.6),.005),(r*x,r*(y0-l),.005)],[r*wd*1.3,r*wd*.75,r*wd*1.1]),.006)
    return smin(d,np.maximum(torus(q-V(0,r*1.12,0),r*.15,r*.05),-q[:,1]-1),.002)+F(.0008)*noise(q,70,k)
@part('siegel','wax','hips')
def _(): 
    o=[]
    for i in range(2): c,R,r,k=siegelort(i);o.append(place(mesh(lambda q:wachs(q,r,k),(-r*1.3,-r*2.5,-.014),(r*1.3,r*1.5,.018),.0011*DETAIL),c,R))
    return join(o)
@part('pergament','parch','hips')
def _():
    T=feld(('rock','rock2','ueberrockL','ueberrockR','ueberrock2','huefttuch'));o=[]
    for i,(L1,L2) in enumerate(((.40,.30),(.33,.22))):
        c,R,r,k=siegelort(i)
        for j,(dx,L,w) in enumerate(((-.010,L1,.046),(.020,L2,.032))):
            v,f=place(strip_paper(w,L,i*3+j*5+1,90),c+R@V(dx,-r*.55,-.010-.004*j),R);v=v.copy();n=len(v)//2;a=np.arctan2(v[:,1],v[:,0]);z=v[:,2];g=an(T,a,z,.007-.003*j);r1=np.hypot(v[:,0],v[:,1]);r2=np.hypot(g[:,0],g[:,1]);r2[:n]+=.0011;m=r1<r2;v[m,0]*=(r2/r1)[m];v[m,1]*=(r2/r1)[m];o.append((v,f))
    return join(o)
@part('schulterketten','rand','chest')
def _():
    out=[];B=('mantel','mantelunten','aermelL','aermelR','halstuch')
    for s,k in((1,0),(-1,3)):
        C=V(-.045,s*.13,1.80)
        for j,K in enumerate(([(.035,.118,2.075),(.005,.20,2.03),(-.045,.275,1.985),(-.11,.31,1.93),(-.165,.27,1.875)],[(.045,.125,2.065),(.070,.21,1.94),(.045,.29,1.82),(-.02,.33,1.755),(-.09,.33,1.755),(-.140,.30,1.80),(-.168,.265,1.872)])):
            p=np.array(K,float)*(1,s,1);t=np.linspace(0,1,56);q=PchipInterpolator(np.linspace(0,1,len(p)),p)(t)
            h=[]
            for v in q: n=norm((v-C)*(1,1,.8 if v[2]>1.95 else .25));h.append((n,max(0.,_auf(B,v.astype(F),n,.022)+.0105)))
            H_=np.maximum(gaussian_filter(np.array([b for a,b in h]),2.),np.array([b for a,b in h])*.9);q=q+np.stack([a for a,b in h])*H_[:,None];out.append(chain(q,.042,.0056,j+k))
    return join(out)
_W={}
def _auf(namen,p,n,r):
    """wie weit der Stoff um p in Richtung n ueber p hinausragt"""
    if namen not in _W: C=pickle.load(open(os.path.expanduser(f'~/un/cache/Mourner_{DETAIL:g}.pkl'),'rb'));_W[namen]=np.concatenate([C[k][3][0] for k in namen if k in C])
    q=_W[namen]-p;n=np.asarray(n,F);h=q@n;m=(np.abs(h)<.12)&(ln(q-h[:,None]*n)<r);return float(np.percentile(h[m],97)) if m.any() else 0.
def revers(s): x,y=.040,s*.128;return V(x,y,_auf(('mantel','halstuch','mantelunten'),V(x,y,2.0),V(0,0,1),.02)+2.004),basis(norm(V(.55,s*.40,.74)),(-.3,-s*.35,1.))
RV=[(-.030,.036),(-.034,-.040),(.026,-.048),(.032,.030)]
@part('revers','altleder','chest')
def _(): return join([place(mesh(lambda q:slab(poly(q[:,0]*F(s),q[:,1],RV)+F(.002)*noise(q,40,2),q[:,2]+F(1.6)*q[:,0]**2+F(.8)*q[:,1]**2,.0050,.002)+F(.0010)*fbm(q,60,3),(-.066,-.075,-.022),(.066,.070,.012),.0012*DETAIL),*revers(s)) for s in(1,-1)])
@part('reversbeschlag','eisen','chest')
def _(): return join([place(mesh(lambda q:U(slab(np.abs(poly(q[:,0]*F(s),q[:,1],RV)+F(.003))-F(.0020),q[:,2]+F(1.6)*q[:,0]**2+F(.8)*q[:,1]**2,.0068,.002),rivets(np.stack([q[:,0]*F(s),q[:,1],q[:,2]+F(1.6)*q[:,0]**2+F(.8)*q[:,1]**2],-1),[(-.021,-.030),(.016,-.036),(-.018,.025),(.021,.020)],.0042,0,.005)),(-.066,-.075,-.022),(.066,.070,.016),.0012*DETAIL),*revers(s)) for s in(1,-1)])

SPAET=('guertelketten','siegel','pergament','schulterketten','revers','reversbeschlag')
def _teilen(r):
    out=[]
    for n,m,b,g in r:
        if b=='clav': out+=[(n,m,'chest',g),(n+'_R',m,'chest',mirror(g))]
        else: out.append((n,m,b,g))
    return out
def parts(only=None):
    al=[j[0] for j in fig.jobs];frueh=[n for n in al if n not in SPAET and (only is None or n in only or n+'_R' in only)];r=_teilen(fig.build(only=frueh)) if frueh else [];s=[n for n in SPAET if only is None or n in only]
    if s:                                                        # Ketten und Siegel brauchen das fertige Tuch
        f=os.path.expanduser(f'~/un/cache/Mourner_{DETAIL:g}.pkl');C=pickle.load(open(f,'rb')) if os.path.exists(f) and only is not None else {};C.update({p[0]:p for p in r});pickle.dump(C,open(f+'.neu','wb'),protocol=4);os.replace(f+'.neu',f);r+=fig.build(only=s)
    return r
def _blatt(az): return dict(target=(0,0,1.297),span=2.7676,az=az,el=1,lens=300)          # 941 Bildpunkte hoch = 2,768 m
CLOSE={'blattv':_blatt(0),'blatts':_blatt(-90),'blatth':_blatt(180),'kopf':dict(target=(-.05,0,2.36),span=.72,az=-26,el=4),'kopfv':dict(target=(-.05,.0,2.36),span=.72,az=0,el=1),'kopfl':dict(target=(-.05,0,2.36),span=.72,az=35,el=8),'profil':dict(target=(-.08,0,2.36),span=.72,az=90,el=1),
 'brust':dict(target=(.05,0,1.82),span=.85,az=-14,el=4),'guertelnah':dict(target=(.1,.02,1.36),span=.80,az=-8,el=4),'glockenah':dict(target=tuple(float(v) for v in GT+V(0,0,-.12)),span=.95,az=-14,el=5),'handnah':dict(target=(.13,.45,1.95),span=.65,az=0,el=3),'gesicht':dict(target=(.02,0,2.35),span=.40,az=-8,el=2),'kamera':dict(target=(0,0,1.25),span=3.0,az=-18,el=50,lens=300),'kopfspiel':dict(target=(-.02,0,2.2),span=1.1,az=-20,el=50)}
def _t(v): return tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.40)),'spine':('hips',(-.02,0,1.54)),'chest':('spine',(-.03,0,1.72)),'neck':('chest',(-.050,0,1.985)),'head':('neck',(-.060,.008,2.235)),'jaw':('head',_t(hw((-.3,0,-1.4)))),
 'capeA':('chest',(-.20,0,2.02)),'capeB':('capeA',(-.40,0,1.25)),'skirtF':('hips',(.18,0,1.48)),'skirtB':('hips',(-.17,0,1.48)),
 'armL':('chest',SL),'foreL':('armL',EL),'handL':('foreL',WL),'itemL':('handL',_t(V(*WL)+HRl@V(.13,0,.04))),'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',WR),'itemR':('handR',_t(GR)),
 'thighL':('hips',(0,.11,1.36)),'shinL':('thighL',(.03,.13,.74)),'footL':('shinL',(-.02,.14,.13)),'thighR':('hips',(0,-.11,1.36)),'shinR':('thighR',(.03,-.13,.74)),'footR':('shinR',(-.02,-.14,.13))}
SPIEL=dict(tris=150000,teile={**{t:dict(keep=2.2) for t in('haut','schaedel','kiefer','kieferhaut')},'handL':dict(keep=1.6),'handR':dict(keep=1.4),'rippen':dict(keep=1.5),'kerzen':dict(keep=1.8),'deckel':dict(keep=1.5),'unterrock':dict(keep=.45),'glocke':dict(keep=.8),'schleier':dict(keep=.7)})
