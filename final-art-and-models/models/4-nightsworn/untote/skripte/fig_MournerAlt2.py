"""HE_Mourner, Selka Klagelied: grosse aeltere Klagefrau der Untoten. Facher aus Sargdeckeln als Kopfputz, zurueckgeschlagener Schleier,
hochgeschlossenes Trauerkleid mit Teamfarbe in Bahnen, Totenglocke rechts, erhobene linke Hand mit Trauerkette."""
from untot import *
from scipy.ndimage import map_coordinates, gaussian_filter
H=2.6
fig=Fig('Mourner');part=fig.part
GROB=1.22                                                   # Raster so, dass DETAIL=1 unter 8 Mio. Dreiecken bleibt
def sdf(n,m,b,lo,hi,h,slack=0.): return fig.sdf(n,m,b,lo,hi,h*GROB,slack)
MATS={
 'cloth':  dict(a='#5F4A6C',b='#43344F',stain=.40,rough=.84,metal=0,f=7,bump=.35,bf=420,edge='#A08BAA',ew=.35,dirt='#1B1220',dw=.55,sheen=.40,team=1),
 'haut':   dict(a='#C9BBB0',b='#AD978F',rough=.50,metal=0,f=22,bump=.30,bf=520,edge='#DDD0C5',ew=.12,dirt='#7A5550',dw=.42,sss=.22),
 'lippe':  dict(a='#A8857F',b='#94706B',rough=.40,metal=0,f=30,bump=.10,bf=500,edge='#B59590',ew=.1,dirt='#4F3032',dw=.5,sss=.2),
 'auge':   dict(a='#D3CDC4',b='#C4BAB0',rough=.14,metal=0,f=30,bump=.0,bf=60,edge='#D3CDC4',ew=0,dirt='#6E504A',dw=.35,sss=.1),
 'iris':   dict(a='#6E6F6A',b='#43443F',rough=.10,metal=0,f=260,bump=.0,bf=60,edge='#66747A',ew=0,dirt='#22282B',dw=.2),
 'pupille':dict(a='#050506',b='#050506',rough=.06,metal=0,f=30,bump=.0,bf=60,edge='#050506',ew=0,dirt='#050506',dw=0),
 'haar':   dict(a='#726F77',b='#4B484F',rough=.42,metal=0,f=40,bump=.15,bf=300,edge='#A9A6AC',ew=.30,dirt='#26232A',dw=.8,rnd=.18),
 'kleid':  dict(a='#2B2433',b='#18141E',stain=.18,rough=.86,metal=0,f=6,bump=.35,bf=420,edge='#5B4F66',ew=.35,dirt='#0C090E',dw=.6,sheen=.35),
 'schleier':dict(a='#5F5868',b='#403A48',stain=.25,rough=.82,metal=0,f=5,bump=.35,bf=520,edge='#786E82',ew=.4,dirt='#100D13',dw=.55,sheen=.55),
 'bronze': dict(a='#4F4330',b='#2B251C',rough=.44,metal=.95,f=12,bump=.35,bf=80,edge='#9F8457',ew=.8,dirt='#15100A',dw=.95,rust=.10),
 'borte':  dict(a='#8F8C88',b='#5E5B5B',rough=.5,metal=.7,f=20,bump=.5,bf=600,edge='#C9C4B8',ew=.6,dirt='#17131A',dw=.9),
}
# ---------- Masse ----------
HO=(.030,0,2.300);S=.0150;HR=rot(0,5,0)                  # Kopfmitte zwischen den Ohren, cm -> m, Neigung
hd=lambda P:((P-V(*HO))@HR/F(S)).astype(F)               # Welt -> Kopf-cm
hw=lambda p:(V(*HO)+(np.asarray(p,F)*F(S))@HR.T).astype(F)
SR,ER,WRr=(0,-.225,1.935),(-.065,-.365,1.535),(.265,-.440,1.430)
SL,EL_,WL=(0,.225,1.935),(.015,.405,1.545),(.235,.470,1.815)
ZT=[1.20,1.34,1.44,1.50,1.56,1.64,1.74,1.83,1.92,1.99]
AT=[.185,.172,.145,.126,.120,.130,.146,.146,.120,.090];BT=[.225,.218,.186,.162,.155,.165,.186,.200,.195,.135]
torso=profil(ZT,AT,BT,0.)
def body(P,o=0.):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=np.maximum(torso(P,o),1.2-P[:,2])
    d=smin(d,ell(q,(.075,.078,1.775),(.098+o,.088+o,.098+o)),.075)
    d=smin(d,cap(q,(-.012,.08,1.960),(-.005,.215,1.930),.062+o,.066+o),.07)
    return smax(smin(d,cap(q,(-.020,0,1.95),(-.030,0,2.06),.100+o,.080+o),.07),P[:,2]-F(2.022)+F(.10)*P[:,0],.006)

# ================= KOPF (cm) =================
E=(6.80,3.20,-.05);RE=1.30
def lids(q):
    y=(q[:,1]-F(E[1]))/F(1.42);k=np.clip(1-y*y,0,1);t=F(-.17)*y        # aeusserer Winkel tiefer: Trauer
    return y,F(E[2])+t+F(.29)*k**.8,F(E[2])+t-F(.36)*k**.9
def groove(q,pts,w,dep): return F(dep)*np.exp(-(tube(q,pts,1e-4)/F(w))**2)
def g2d(q,pts,w,dep):   # Furche in der Vorderansicht, unabhaengig von der Tiefe
    e=q*V(0,1,1);return groove(e,[(0,*a) for a in pts],w,dep)*sstep(4.,5.5,q[:,0])
MUND=[(9.75,0,-6.72),(9.62,.6,-6.66),(9.10,1.5,-6.82),(8.35,2.45,-7.16)]
def kopf_cm(p,fein=True):
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=smin(ell(p,(-1.2,0,3.5),(9.0,7.0,7.4)),ell(p,(3.2,0,3.2),(5.75,5.7,5.2)),2.5)
    d=smin(d,ell(p,(2.6,0,-3.0),(5.7,5.15,6.2)),2.5)
    d=smax(d,-ell(q,(4.6,8.15,1.4),(3.0,2.0,3.0)),2.4)
    d=smin(d,tube(q,[(-.8,4.75,-2.5),(-.4,4.40,-6.0),(3.4,2.75,-8.7),(6.6,1.0,-9.9)],[1.1,1.05,1.0,1.15],1.),1.9)
    d=smin(d,ell(p,(7.05,0,-9.75),(1.65,1.40,1.35)),1.6)
    d=smin(d,ell(p,(5.9,0,-6.5),(3.45,2.8,2.7)),2.)
    d=smin(d,ell(q,(5.35,3.75,-2.55),(1.95,1.55,1.30),rot(0,0,35)),2.0)
    d=smin(d,tube(q,[(4.8,4.5,-2.2),(2.6,5.2,-1.6),(0,5.7,-1.0)],[.75,.55,.5]),2.0)
    d=smin(d,ell(q,(4.3,3.35,-5.7),(2.6,1.75,2.7)),2.2);d=smax(d,-ell(q,(4.9,7.2,-5.6),(2.6,1.95,2.2)),3.0)                         # hohle Wange
    d=smax(d,-ell(q,(10.0,3.15,.15),(2.7,1.75,1.15)),1.5)                       # Augenhoehle
    d=smin(d,tube(q,[(8.35,.8,1.55),(8.25,2.8,2.05),(6.75,5.0,1.45)],[.45,.55,.45],.5),1.5)
    # Lider
    c=q-V(*E);r=ln(c);yy,zu,zl=lids(q);lid=np.maximum(r-F(RE+.20),-c[:,0]+F(.1));d=smin(d,lid,.75)
    near=np.exp(-np.clip(np.abs(yy)-.75,0,9)**2*9)*(x>5.5)
    d=d+F(.085)*np.exp(-((z-zu-F(.40))/F(.10))**2)*near                          # Lidfalte
    d=d-F(.05)*np.exp(-((z-zu-F(.11))/F(.10))**2)*near-F(.045)*np.exp(-((z-zl+F(.10))/F(.09))**2)*near
    d=d-F(.075)*np.exp(-((z-zl+F(.52))/F(.20))**2)*near+F(.075)*np.exp(-((z-zl+F(.88)-F(.10)*yy)/F(.13))**2)*near  # Traenensack
    pr=np.maximum(np.maximum(z-zu,zl-z)*F(.93),np.abs(yy)*F(1.42)-F(1.42));cut=np.maximum(np.maximum(pr,F(RE-.09)-r),F(7.0)-x);d=smax(d,-cut,.07)
    # Nase
    d=smin(d,tube(p,[(7.95,0,1.2),(8.70,0,-.5),(9.60,0,-2.1),(10.05,0,-3.6)],[.55,.56,.60,.66],.5),1.35)
    d=smin(d,ell(p,(8.2,0,-2.9),(1.55,1.15,2.3)),1.0);n=smin(ell(p,(10.10,0,-3.88),(.88,.80,.70)),ell(q,(9.10,1.02,-4.22),(1.00,.56,.62),rot(0,0,-14)),.5);n=smin(n,tube(p,[(10.2,0,-4.45),(9.0,0,-4.95)],[.36,.42]),.45)
    d=smin(d,n,.42);d=smax(d,-ell(q,(9.45,.60,-4.92),(.60,.25,.36),rot(0,0,-22)),.2)
    d=d
    # Mund: schmal, Winkel nach unten
    d=smax(d,-ell(p,(9.95,0,-5.65),(.50,.30,.62)),.35)
    li=smin(tube(q,[(9.30,0,-6.32),(9.33,.50,-6.18),(8.95,1.4,-6.50),(8.25,2.35,-7.02)],[.21,.24,.20,.10],.2),tube(q,[(9.12,0,-7.28),(8.98,.9,-7.25),(8.30,2.25,-7.12)],[.31,.29,.11],.2),.12)
    d=smin(d,li,.42);d=smax(d,-(tube(q,MUND,[.035]*4)),.20)+groove(q,MUND,.11,.10)
    d=smax(d,-ell(p,(9.75,0,-8.35),(.95,1.7,.38)),.9)
    if fein:
        g=0.
        g=g+g2d(q,[(1.95,-4.1),(2.6,-5.4),(3.05,-7.0)],.34,.13)      # Nasolabialfalte
        g=g+g2d(q,[(2.62,-7.35),(2.8,-8.5)],.22,.08)                 # Mundwinkel, Wange
        g=g+g2d(q,[(.45,.9),(.62,2.3)],.15,.055)+g2d(q,[(.0,.55),(.75,.75)],.10,.025)                        # Zornesfalte
        for k,zz in enumerate((3.2,4.05,4.85,5.6)): g=g+F((.07,.085,.07,.05)[k])*np.exp(-((z-F(zz)-F(.22)*np.sin(y*.9+k)+F(.035)*y*y+F(.25)*noise(p,.6,k))/F(.12))**2)*sstep(4.6,2.5,y)*(x>5)
        for a in(-.75,-.35,.05,.45): g=g+g2d(q,[(4.80,-.1+a*.5),(5.75,-.1+a*1.7)],.085,.065)               # Kraehenfuesse
        g=g+g2d(q,[(1.75,-1.15),(3.1,-1.95),(4.4,-1.75)],.22,.075)+g2d(q,[(1.9,-.95),(3.0,-1.45)],.09,.035)
        for a in np.arange(-2,2.1,.5): g=g+groove(p,[(9.7,a,-5.9),(9.3,a*1.05,-5.35)],.06,.03)  # Lippenfaeltchen
        d=d+g+F(.034)*fbm(p,1.3,3,5)+F(.010)*fbm(p,7,3,3)
    # Hals mit Sehnen
    h=tube(p,[(-2.0,0,-3),(-2.9,0,-10),(-4.0,0,-21)],[4.5,4.15,4.7],1.);h=smin(h,tube(q,[(-1.2,5.0,-3.6),(-.3,3.7,-9.5),(.6,1.4,-17.5)],[.75,.80,.55],.4),.9)
    h=smin(h,ell(p,(.9,0,-12.3),(1.0,1.1,1.5)),1.3)
    if fein:
        h=smin(h,tube(q,[(2.6,.9,-9.8),(1.3,.85,-13),(.6,1.0,-17)],[.22,.24,.2]),.8)
        for zz in(-11.4,-13.6): h=h+F(.07)*np.exp(-((z-F(zz)-F(.25)*x*.4+F(.3)*noise(p,.5,2))/F(.13))**2)*(x>-2)
    return smin(d,h,1.6)
@sdf('kopf','haut','head',(-.12,-.125,2.00),(.225,.125,2.47),.00100,.004)
def _(P):
    p=hd(P);d=kopf_cm(p);return np.maximum(d,(p[:,2]-F(9.5)))*F(S)
@sdf('lippen','lippe','head',(.13,-.050,2.165),(.20,.050,2.225),.00050)
def _(P):
    p=hd(P);q=p.copy();q[:,1]=np.abs(q[:,1]);y=q[:,1]
    zu=np.interp(y,[0,.5,1.4,2.4],[-6.24,-6.12,-6.44,-7.0]).astype(F);zl=np.interp(y,[0,.9,1.8,2.4],[-7.46,-7.41,-7.27,-7.05]).astype(F)
    m=np.maximum(np.maximum(p[:,2]-zu,zl-p[:,2]),y-F(2.4));d=kopf_cm(p)-F(.028);d=d+F(.02)*noise(np.stack([y*0,p[:,1]*4,p[:,2]*.6],-1).astype(F),1.7,4)
    return np.maximum(smax(d,m*F(.8),.05),-(d+F(.10)))*F(S)
BLICK=norm((1,0,-.20))
def eye(P,f):
    p=hd(P);q=p.copy();q[:,1]=np.abs(q[:,1]);c=q-V(*E);return f(c,ln(c),c@BLICK)*F(S)
EB=((.11,-.075,2.265),(.165,.075,2.33))
@sdf('augen','auge','head',*EB,.00045)
def _(P): return eye(P,lambda c,r,b:smin(r-F(RE),ell(c,(1.0,-1.22,-.12),(.32,.26,.20)),.12))
@sdf('irisse','iris','head',*EB,.00030)
def _(P): return eye(P,lambda c,r,b:np.maximum(np.maximum(r-F(RE+.035),F(RE-.1)-r),ln(c-b[:,None]*BLICK)-F(.60)))
@sdf('pupillen','pupille','head',*EB,.00025)
def _(P): return eye(P,lambda c,r,b:np.maximum(np.maximum(r-F(RE+.045),F(RE-.1)-r),ln(c-b[:,None]*BLICK)-F(.24)))

# ---------- Straehnen: viele Rohre auf einmal ----------
def sweep(Q,R,m=6):
    n,k=Q.shape[:2];T=norm(np.gradient(Q,axis=1));A=norm(np.cross(T,V(.31,.17,.93)));B=np.cross(T,A);a=np.arange(m)*2*np.pi/m;R=np.broadcast_to(R,(n,k)).astype(F)
    v=(Q[:,:,None]+R[:,:,None,None]*(np.cos(a)[None,None,:,None]*A[:,:,None]+np.sin(a)[None,None,:,None]*B[:,:,None])).astype(F).reshape(-1,3)
    I=np.arange(n*k*m).reshape(n,k,m);J=np.roll(I,-1,2);a0,b0,c0,d0=I[:,:-1],J[:,:-1],J[:,1:],I[:,1:];return v,np.concatenate([np.stack([a0,b0,c0],-1).reshape(-1,3),np.stack([a0,c0,d0],-1).reshape(-1,3)]).astype(np.int32)
XH=lambda z:np.interp(z,[-4,-1.5,0,2,4,6.3,7.4,9],[.4,1.6,2.5,3.7,4.9,6.4,7.3,8.4]).astype(F)
def haar_cm(p):
    d=smin(ell(p,(-1.2,0,3.5),(9.35,7.35,7.75)),ell(p,(3.2,0,3.2),(6.0,5.95,5.55)),2.5);d=smin(d,ell(p,(-1.5,0,-1.5),(4.5,6.9,4.5)),1.5)
    a=np.arctan2(p[:,1],p[:,2]-F(.5));w=noise(np.stack([a*0,a*34,p[:,0]*.10+a*0],-1).astype(F),1.,3)+.6*noise(np.stack([a*0,a*85,p[:,0]*.12],-1).astype(F),1.,4)
    d=d+F(.13)+F(.05)*w+F(.12)*np.exp(-(p[:,1]/F(.16))**2)*(p[:,2]>5);return smax(d,p[:,0]-XH(p[:,2])+F(.28)+F(.22)*noise(np.stack([a*0,a*22,a*0],-1).astype(F),1.,8),.55)
@sdf('haar','haar','head',(-.13,-.13,2.22),(.17,.13,2.48),.0013)
def _(P): return haar_cm(hd(P))*F(S)
@part('straehnen','haar','head')
def _():
    r=np.random.default_rng(3);n=3400;k=12;a=r.uniform(-1.95,1.95,n);t=np.linspace(0,1,k);out=[]
    base=lambda p:smin(ell(p,(-1.2,0,3.5),(9.35,7.35,7.75)),ell(p,(3.2,0,3.2),(6.0,5.95,5.55)),2.5)
    X0=np.empty(n);D=np.stack([a*0,np.sin(a),np.cos(a)],-1).astype(F);xs=np.linspace(8.6,0,60)
    for i in range(n):   # Haaransatz suchen
        o=np.stack([xs,0*xs,0*xs+.5],-1).astype(F);p=shoot(base,o,np.tile(D[i],(60,1)),12,60);h=np.nonzero(p[:,0]<XH(p[:,2]))[0];X0[i]=xs[h[0]] if len(h) else 2
    x=X0[:,None]+r.uniform(-.45,.8,(n,1))-t[None]*(X0[:,None]-1.2);A=a[:,None]+.05*np.sin(t*3+r.uniform(0,6,(n,1)))*r.uniform(-1,1,(n,1));dd=np.stack([A*0,np.sin(A),np.cos(A)],-1).astype(F).reshape(-1,3)
    o=np.stack([x,0*x,0*x+.5],-1).astype(F).reshape(-1,3);p=shoot(base,o,dd,12,80);lift=(np.sin(np.pi*np.minimum(t*1.6,1)*.5)[None]*r.uniform(.03,.17,(n,1))-.45*(1-t[None])**3).reshape(-1,1)
    p=p+dd*lift.astype(F);R=np.interp(t,[0,.25,1],[.014,.036,.042])[None]*r.uniform(.6,1.25,(n,1));return sweep(hw(p).reshape(n,k,3),R*S,5)
@part('brauen','haar','head')
def _():
    r=np.random.default_rng(8);n=170;k=6;u=r.uniform(0,1,n)**.9;y0=1.15+u*3.7;z0=np.interp(u,[0,.55,1],[2.10,2.25,1.20])+r.normal(0,.13,n)*(1.1-u);t=np.linspace(0,1,k);L=r.uniform(.55,.95,n)
    Y=y0[:,None]+L[:,None]*t*np.interp(u,[0,.3,1],[.35,.85,1])[:,None];Z=z0[:,None]+L[:,None]*t*np.interp(u,[0,.3,.7,1],[.85,.40,-.05,-.45])[:,None];o=np.stack([Y*0+3,Y*0+Y*.75,Z],-1).astype(F)
    dv=norm(np.stack([Y*0+5.,Y*.25,Z*0],-1)).reshape(-1,3);p=shoot(lambda p:kopf_cm(p,False),o.reshape(-1,3),dv,9,90).reshape(n,k,3)+dv.reshape(n,k,3)*(.02+.07*t[None,:,None]).astype(F)
    m=sweep(hw(p),np.array([.022,.034,.032,.026,.018,.006])[None]*S,5);p2=p*V(1,-1,1);return join([m,sweep(hw(p2),np.array([.022,.034,.032,.026,.018,.006])[None]*S,5)])
@part('wimpern','pupille','head')
def _():
    n=46;u=np.linspace(-.90,.96,n);k=5;t=np.linspace(0,1,k);y=E[1]+u*1.42;q=np.stack([0*y,y,0*y],-1).astype(F);_,zu,_=lids(q);x=E[0]+np.sqrt(np.maximum((RE+.16)**2-(y-E[1])**2-(zu-E[2])**2,.0))
    L=(.20+.16*np.clip(u+.4,0,1))[:,None];p=np.stack([x[:,None]+L*t*.9,y[:,None]+L*t*(.55*u[:,None]),zu[:,None]+L*(-.25*t+.75*t*t)],-1).astype(F);R=np.array([.020,.017,.013,.009,.003])[None]*S
    return join([sweep(hw(p),R,4),sweep(hw(p*V(1,-1,1)),R,4)])

# ---------- Kopfputz: Faecher aus Sargdeckeln (Kopf-cm) ----------
def reif(p):
    a=np.arctan2(p[:,1],p[:,2]-F(1.2));q=p.copy();x0=F(3.0)-F(1.9)*sstep(.5,1.9,np.abs(a));r=smin(ell(p,(-1.2,0,3.5),(9.35,7.35,7.75)),ell(p,(3.2,0,3.2),(6.0,5.95,5.55)),2.5)
    return a,p[:,0]-x0,r-F(.28)
KP=[(0,9.8,4.7)]+[(k*g,h,w) for g,h,w in((27,8.3,4.0),(50,6.6,3.5),(71,5.0,3.0)) for k in(1,-1)]
def plm(q,vs,i,th=.0055,rim=.0055):   # Platte in Metern rechnen, Ergebnis in cm
    return [e/F(S) for e in plate(q*F(S),[(a*S,b*S) for a,b in vs],th,0,rim,.0075,.0006,.0010,i)]
def fan(i):
    g,h,w=KP[i];a=np.radians(g);b_=a*.34;x0=3.0-1.9*float(sstep(.5,1.9,abs(a)));up=norm((-.36,np.sin(b_),np.cos(b_)));ra=np.interp(abs(g),[0,24,47,69],[9.3,8.6,7.7,7.0])
    o=V(x0+.35,ra*np.sin(a),1.2+ra*np.cos(a))+up*F(h*.5-.7);return o,basis((1,.35*np.sin(a),.36),up),coffin(w,h,.52,.56,.30)
KB=((-.14,-.29,2.24),(.16,.29,2.70))
@sdf('kopfputz','iron','head',*KB,.0012)
def _(P):
    p=hd(P);d=None
    for i in range(7): o,R,vs=fan(i);e=plm((p-o)@R,vs,i)[0];d=e if d is None else np.minimum(d,e)
    return d*F(S)
@sdf('kopfputzrand','silver','head',*KB,.0011)
def _(P):
    p=hd(P);d=None
    for i in range(7):
        o,R,vs=fan(i);q=(p-o)@R;h=KP[i][1];w=KP[i][2];n=q[:,2]-F(.55)*(1-np.minimum(np.abs(q[:,0])/F(w/2),1));e=plm(q,vs,i)[1]
        e=np.minimum(e,slab(crown2d(q[:,0],q[:,1]-F(h*.17),w*.27),n-F(.2),.16,.05));e=np.minimum(e,slab(np.maximum(np.abs(q[:,0])-F(.09),np.abs(q[:,1]+F(h*.17))-F(h*.17)),n-F(.2),.13,.05))
        d=e if d is None else np.minimum(d,e)
    a,x,r=reif(p);w=F(1.15);b=slab(np.maximum(np.abs(x)-w,np.abs(a)-F(1.78)),r,.20,.08);b=np.minimum(b,slab(np.maximum(np.abs(np.abs(x)-w+F(.18))-F(.18),np.abs(a)-F(1.78)),r-F(.1),.27,.08))
    k=a*F(7.2);m=(k+.0)-np.round(k/1.0)*1.0;b=np.minimum(b,slab(poly(m,x,coffin(.55,1.15,.55,.55,.3)),r-F(.16),.18,.07))
    q=p.copy();q[:,1]=np.abs(q[:,1]);sc=(q-V(1.0,7.55,-1.2))@basis((.15,1,.05));b=U(b,*plm(sc,coffin(3.4,4.8,.6,.55,.32),4,.005,.0055),slab(crown2d(sc[:,0],sc[:,1]-F(.3),.85),sc[:,2]-F(.42),.14,.05))
    return np.minimum(d,b)*F(S)+F(.0002)*fbm(P,120,2)
@part('schlaefenketten','silver','head')
def _():
    out=[];tr=mesh(lambda q:U(plate(q,coffin(.020,.034,.6,.5,.3),.003,0,.004,.003,.0002,.0002)[1],plate(q,coffin(.020,.034,.6,.5,.3),.003,0,.004,.003,.0002,.0002)[0]),(-.013,-.021,-.006),(.013,.021,.010),.0006*DETAIL)
    for s in(1,-1):
        for j,(dx,L) in enumerate(((-.9,.075),(.0,.115),(.9,.090))):
            a=hw((1.0+dx,s*7.75,-3.3));out+=[chain([a,a+V(.004,s*.010,-L)],.0125,.0016,j),place(tr,a+V(.004,s*.011,-L-.018),basis((.35,s,.0)))]
    return join(out)

# ================= HAENDE (cm). x Handgelenk->Finger, y Daumenseite, z Innenseite =================
MCP=[(9.0,2.95,-.25),(9.35,1.0,-.45),(9.0,-.95,-.35),(8.3,-2.7,-.05)];LG=[(4.5,2.7,2.2),(5.0,3.1,2.3),(4.6,2.9,2.3),(3.5,2.1,2.0)]
def hand_cm(p,curl,spread,thumb):
    d=tube(p*V(1,.80,1.25),[(-4.5,0,.1),(-3,0,0),(.6,0,.1)],[1.9,1.92,1.95])
    d=smin(d,U(*[tube(p,[(.8,b[1]*.52,.05),b],[1.15,.88]) for b in MCP]),1.5);d=smin(d,ell(p,(5.0,.2,.35),(4.0,2.7,.9)),1.)
    d=smin(d,ell(p,(3.6,2.3,1.0),(3.0,1.35,1.2),rot(0,0,18)),1.2);d=smin(d,ell(p,(3.6,-2.0,.8),(3.3,1.1,1.05)),1.2)
    d=smax(d,-ell(p,(5.8,.0,2.5),(2.6,1.7,1.35)),1.3);F_=[]
    for i,b in enumerate(MCP):
        a=0;sp=np.radians(spread[i]);k=(1.,1.04,.98,.86)[i];pts=[np.array(b)]
        for L,c in zip(LG[i],curl[i]): a+=np.radians(c);pts.append(pts[-1]+L*np.array((np.cos(a)*np.cos(sp),np.sin(sp)*np.cos(a),np.sin(a))))
        up=np.array((-np.sin(a),0,np.cos(a)));F_.append((pts,[.84*k,.74*k,.66*k,.54*k],-up))
    F_.append((thumb[0],[1.05,.92,.80,.60],thumb[1]))
    for pts,R,back in F_:
        f=None
        for j in range(3):
            A,B=np.array(pts[j]),np.array(pts[j+1]);e=tube(p,[A,lerp(A,B,.5),B],[R[j]*1.0,(R[j]+R[j+1])*.485,R[j+1]*1.03]);f=e if f is None else smin(f,e,.18)
        t=norm(np.array(pts[3])-np.array(pts[2]));bk=norm(np.asarray(back,F)-t*(np.asarray(back,F)@t));tip=np.array(pts[3])-t*.12;RN=np.stack([t,np.cross(bk,t),bk],-1).astype(F);m=p-(tip+bk*R[3]*.62-t*.15).astype(F)
        f=np.minimum(f,smax(ell(m,(0,0,0),(.70,R[3]*.84,.30),RN),-(m@t)-F(.42),.1));f=f+F(.06)*np.exp(-(np.abs(ell(m,(-.03,0,0),(.72,R[3]*.93,.45),RN))/F(.07))**2)*(ln(m)<1.3)
        for j in(1,2):   # Knoechelfalten
            c=np.array(pts[j]);tt=norm(np.array(pts[j+1])-np.array(pts[j-1])).astype(F);w=(p-c.astype(F));l=w@tt;f=f+F(.035)*np.exp(-((np.abs(l)-F(.16))/F(.06))**2)*(ln(w)<R[j]*1.6)
        d=smin(d,f,.55)
    for b in MCP: d=smin(d,tube(p,[(1.2,b[1]*.35,-1.25),(5,b[1]*.75,-1.12),(b[0]-.3,b[1],b[2]-.72)],[.12,.17,.24]),.6)     # Strecksehnen
    v=[(2.0,-1.2,-1.45),(4.2,-.1,-1.28),(6.3,-1.9,-1.05),(7.6,-1.7,-.95)];d=smin(d,tube(p,v,.10),.35);d=smin(d,tube(p,[(4.2,-.1,-1.28),(5.8,1.9,-1.10),(7.6,2.0,-1.0)],.09),.35)
    pl=p*V(1,1,0);vo=(p[:,2]>0)
    for L_,w in(([(7.6,-3.4),(6.6,-.6),(7.6,2.0)],.13),([(3.9,-2.8),(5.2,.2),(6.4,3.1)],.13),([(1.0,.4),(3.4,.7),(5.2,2.0),(6.3,3.2)],.15)): d=d+F(.075)*np.exp(-(tube(pl,[(*a,0) for a in L_],1e-4)/F(w))**2)*vo      # Handlinien
    for pts,R,back in F_:
        for j in(1,2): c=np.array(pts[j],F);tt=norm(np.array(pts[j+1])-np.array(pts[j-1]));w=p-c;l=w@tt;d=d+F(.05)*np.exp(-(l/F(.07))**2)*(ln(w)<R[j]*1.5)*((w@np.asarray(back,F))<0)
    return d+F(.018)*fbm(p,2.2,3,4)
HS=.0148
GRIP=[(35,75,65)]*3+[(38,72,60)];THG=([(1.6,2.3,.7),(4.6,4.3,2.6),(7.6,4.2,4.9),(10.2,3.0,6.0)],(0,.3,1))
OPEN=[(6,14,10),(14,22,16),(24,30,20),(20,26,18)];THO=([(1.6,2.3,.6),(4.8,4.9,1.4),(7.7,6.3,1.6),(10.0,6.9,1.3)],(.1,.1,-1))
HF=norm((.95,-.10,-.30));HRr=hand_frame(HF,norm(np.cross((0,0,1),HF)),(0,0,-1))
HX=norm((.40,.12,.92));PALM=norm((.80,-.45,-.30));HRl=hand_frame(HX,norm(np.cross(PALM,HX)),PALM)
@sdf('handR','haut','handR',V(*WRr)-V(.06,.10,.14),V(*WRr)+V(.24,.12,.09),.0012,.004)
def _(P): return np.maximum(hand_cm(((P-V(*WRr))@HRr/F(HS)).astype(F),GRIP,(3,1,-1,-3),THG),-((P-V(*WRr))@HRr[:,0])-F(.05))*F(1)*1. if 0 else hand_cm(((P-V(*WRr))@HRr/F(HS)).astype(F),GRIP,(3,1,-1,-3),THG)*F(HS)
@sdf('handL','haut','handL',V(*WL)-V(.10,.14,.10),V(*WL)+V(.22,.14,.32),.0012,.004)
def _(P): return hand_cm(((P-V(*WL))@HRl/F(HS)).astype(F),OPEN,(7,1,-5,-13),THO)*F(HS)
@part('trauerkette','silver','handL')
def _():
    f=lambda p:V(*WL)+HRl@(V(*p)*F(HS));a=f((7.6,-3.75,.3));b=f((7.2,.2,2.0));c=f((7.4,3.95,.2));bk=[f((7.6,2.9,-1.55)),f((7.9,0,-1.75)),f((7.7,-2.7,-1.45))]
    lo=resample(np.array([c,*bk,a]),.004);out=[chain(lo,.015,.0021,2)]
    m=(a+c)/2+V(.05,-.01,-.27);l=sag(a,m,.05,16);wp=[f((7.7,3.95,.6)),f((6.9,4.05,1.7)),f((6.2,3.6,2.9))];r=np.concatenate([sag(m,wp[2],.04,16),np.array([wp[1],wp[0],c],F)]);out+=[chain(l,.015,.0021,3),chain(r,.015,.0021,4)];vs=coffin(.062,.105,.6,.52,.3);o=m+V(.004,0,-.065)
    out+=[place(mesh(lambda q:U(*plate(q,vs,.007,0,.008,.008,.0006,.0006,3),slab(crown2d(q[:,0],q[:,1]-F(.014),.018),q[:,2]-F(.010),.004,.001),torus(np.stack([q[:,0],q[:,1]-F(.058),q[:,2]],-1),.008,.002)),(-.036,-.058,-.010),(.036,.072,.020),.0009*DETAIL),o,basis((.95,.1,.12)))];return join(out)

# ================= GLOCKE =================
BAR=V(*WRr)+HRr@(V(10.2,0,2.9)*F(HS));BX=HRr[:,1]          # Griffachse
GT=BAR+V(0,0,-.085);GH=.40                                  # Oberkante der Glocke
BP=[(0,0),(.052,0),(.078,-.012),(.092,-.045),(.100,-.12),(.110,-.20),(.128,-.28),(.158,-.345),(.186,-.392),(.184,-.402),(.166,-.400),(.140,-.340),(.112,-.28),(.096,-.20),(.086,-.12),(.076,-.05),(.060,-.028),(0,-.026)]
def gl(P):
    q=P-GT;r=np.sqrt(q[:,0]**2+q[:,1]**2);a=np.arctan2(q[:,1],q[:,0]);z=q[:,2];d=poly(r,z,BP);ra=np.interp(-z,[0,.012,.045,.12,.20,.28,.345,.392],[.052,.078,.092,.100,.110,.128,.158,.186]).astype(F);return q,r,a,z,d,r-ra
glo,ghi=GT+V(-.20,-.20,-.46),GT+V(.20,.20,.115)
@sdf('glocke','bronze','itemR',glo,ghi,.0018)
def _(P):
    q,r,a,z,d,n=gl(P);d=d-F(.0008)*fbm(P,26,4,2)
    for zz,w,h in((-.055,.0035,.0045),(-.067,.0022,.003),(-.262,.0035,.0045),(-.274,.0022,.003),(-.335,.005,.005),(-.350,.0028,.003)): d=smin(d,slab(np.abs(z-F(zz))-F(w),n,h,.001),.002)
    ph=a-F(-.75);ph=(ph+np.pi/4)%F(np.pi/2)-F(np.pi/4);u=ph*F(.108);y=z+F(.165)                   # vier Felder: Krone unter Sargdeckel
    d=smin(d,slab(lid2d(u,y,.098,.158,.0028),n*F(.95),.0060,.0018),.002);d=smin(d,slab(crown2d(u,y+F(.006),.030),n*F(.95),.0070,.002),.0025);d=smin(d,slab(np.maximum(np.abs(u)-F(.0025),np.abs(y+F(.048))-F(.018)),n,.0055,.001),.002)
    k=a*F(14/np.pi);k=(k-np.round(k))*F(np.pi/14*.142);d=smin(d,slab(poly(k,z+F(.305),coffin(.018,.036,.6,.5,.3)),n*F(.85),.0045,.0015),.0015)      # Fries aus kleinen Deckeln
    k2=a*F(12/np.pi);k2=(k2-np.round(k2))*F(np.pi/12*.075);d=smin(d,ell(np.stack([k2,z+F(.026),n],-1),(0,0,.004),(.0062,.0075,.007)),.002)
    cr=np.abs((a+F(.15))*F(.17)-F(.012)*noise(P,30,3)-F(.10)*(z+F(.4)));d=np.maximum(d,-np.maximum(cr-F(.0013)-F(.012)*np.maximum(-z-F(.36),0),z+F(.31)))        # alter Riss
    d=smax(d,-(ell(q,(.10,-.158,-.405),(.022,.020,.016))+F(.004)*noise(P,60,2)),.003)
    b=q@BX;s=ln((q-b[:,None]*BX)[:,:2]);yo=slab(np.maximum(np.abs(np.maximum(np.abs(b)-F(.062)-F(.0),-(z-F(.006))))*0+np.abs(np.abs(b)-F(.082)-F(.12)*np.clip(-(z-F(.05)),0,1))-F(.0095),np.abs(z-F(.048))-F(.056)),s,.013,.004)
    yo=smin(yo,cyl(q,(0,0,-.006),(0,0,.016),.050,.005),.012);return np.minimum(d,smin(yo,cyl(q,tuple(-BX*.085+V(0,0,.012)),tuple(BX*.085+V(0,0,.012)),.013,.004),.012))
@sdf('griff','leather','itemR',BAR-.10,BAR+.10,.0010)
def _(P): q=P-BAR;b=q@BX;s=ln(q-b[:,None]*BX);t=np.arctan2(q[:,2],q@norm(np.cross(BX,(0,0,1))));return np.maximum(s-F(.0135)-F(.0016)*np.abs(np.sin(b*170+t)),np.abs(b)-F(.074))
@sdf('griffkappen','silver','itemR',BAR-.12,BAR+.12,.0010)
def _(P): q=P-BAR;b=q@BX;s=ln(q-b[:,None]*BX);return U(*[slab(s-F(.0190),np.abs(b)-F(x),w,.002) for x,w in((.082,.0125),(.097,.004))])+F(.0004)*fbm(P,60,2)
@sdf('kloeppel','iron','itemR',GT+V(-.06,-.06,-.50),GT+V(.06,.06,.0),.0012)
def _(P): q=P-GT;return smin(tube(q,[(0,0,-.03),(.008,-.006,-.25),(.014,-.010,-.385)],[.010,.0085,.012]),smin(ell(q,(.0155,-.011,-.415),(.036,.036,.040)),tube(q,[(.016,-.012,-.44),(.018,-.013,-.475)],[.014,.009]),.012),.012)+F(.0012)*fbm(P,40,3)

# ================= KLEID, OBERTEIL =================
def arm(P,s,e,w,o=0.): return SU(.03,cap(P,s,e,.070+o,.056+o),cap(P,e,lerp(V(*e),V(*w),.93),.056+o,.044+o))
@sdf('mieder','kleid','chest',(-.22,-.33,1.42),(.22,.33,2.08),.0024)
def _(P):
    d=body(P);q=P.copy();q[:,1]=np.abs(q[:,1]);y=q[:,1];z=P[:,2];fr=P[:,0]>0
    sm=np.abs(y-np.interp(z,[1.48,1.56,1.72,1.86,1.96],[.045,.040,.072,.105,.145]).astype(F));d=d+F(.0030)*np.exp(-(sm/F(.0035))**2)-F(.0016)*np.exp(-((sm-F(.009))/F(.004))**2)           # Naehte
    a=np.arctan2(P[:,1],P[:,0]);pl=np.abs(np.sin(a*F(26)));d=d-F(.0014)*sstep(1.985,1.95,z)*pl*np.where(y<np.interp(z,[1.48,1.72,1.96],[.045,.072,.145]),sstep(.018,.03,y),.35)                                  # Biesen
    fo=np.sin((z*F(60)+F(18)*y*np.where(fr,1,-1)+F(2.4)*noise(P,7,3)))*sstep(1.64,1.52,z);d=d-F(.0028)*fo
    d=d-F(.0035)*noise(np.stack([P[:,0]*9,P[:,1]*9,z*4],-1).astype(F),1.6,6)+F(.0008)*fbm(P,45,3)-F(.004)*np.exp(-(y/F(.016))**2)*fr
    return np.maximum(d,-(d+F(.012)))
@sdf('aermel','kleid','arm',(-.16,-.55,1.36),(.30,.55,2.03),.0026)
def _(P):
    d=None
    for s,e,w in((SR,ER,WRr),(SL,EL_,WL)):
        k=arm(P,s,e,w);t=(P-V(*e))@norm(V(*w)-V(*e));u=(P-V(*s))@norm(V(*e)-V(*s));k=k-F(.0045)*np.sin(t*F(85)+F(5)*noise(P,9,2))*sstep(-.05,.02,t)*sstep(.36,.22,t)-F(.005)*np.exp(-(np.abs(t)/F(.06))**2)*np.sin(u*95+4*noise(P,8,5));k=k-F(.003)*noise(P,12,8)+F(.0008)*fbm(P,45,3);d=k if d is None else np.minimum(d,k)
    return d
@sdf('knoepfe','silver','chest',(.02,-.03,1.60),(.24,.03,2.02),.0008)
def _(P):
    d=None
    for z in np.arange(1.625,1.99,.030):
        x=shoot(body,V(0,0,z)[None],V(1,0,0)[None],.3,60)[0];m=grad(body,x[None],.004)[0]*V(1,0,1);q=(P-x-m*F(.0035))@basis(norm(m));e=np.minimum(slab(poly(q[:,0],q[:,1],coffin(.015,.021,.6,.55,.3)),q[:,2],.0035,.0015),ell(q,(0,.001,.004),(.004,.006,.003)));d=e if d is None else np.minimum(d,e)
    return d
NA=lambda z:np.interp(z,[1.48,1.56,1.72,1.86,1.96],[.045,.040,.072,.105,.145]).astype(F)
@sdf('miederborte','borte','chest',(-.02,-.20,1.54),(.24,.20,2.02),.0013)
def _(P):
    d=body(P);y=np.abs(P[:,1])-NA(P[:,2]);b=np.maximum(np.abs(y+F(.012))-F(.0062),F(.02)-P[:,0]);c=np.maximum(np.abs(y+F(.024))-F(.0014),F(.02)-P[:,0]);e=np.maximum(np.maximum(P[:,2]-F(1.995),F(1.55)-P[:,2]),0*y-1)
    k=P[:,2]/F(.052);k=(k-np.round(k))*F(.052);z=slab(np.maximum(np.abs(poly(y+F(.047),k,coffin(.019,.034,.6,.55,.3)))-F(.0014),F(.02)-P[:,0]),d-F(.004),.0022)
    return np.maximum(U(slab(b,d-F(.0035),.0030,.001),slab(c,d-F(.0035),.0024),z),e)+F(.0004)*np.sin((P[:,2]+P[:,1])*900)
@part('kettenspangen','silver','chest')
def _():
    vs=coffin(.040,.074,.60,.52,.30);m=mesh(lambda q:U(*plate(q,vs,.006,.09,.006,.006,.0006,.0006,3),ell(q,(0,.006,.005),(.007,.010,.005))),(-.026,-.042,-.012),(.026,.042,.018),.0010*DETAIL);out=[]
    for k in(1,-1): o=on_body([(.075,k*.158,1.952)],.012)[0];out.append(place(m,o,basis(grad(body,o[None],.006)[0],(0,-k*.35,1))))
    return join(out)
# Stehkragen in Sargform, hinten hoch
def krag(P):
    x,y,z=(P-V(-.030,0,0)).T;a=np.arctan2(y,x);b=np.abs(a)/F(np.pi);top=F(2.055)+F(.095)*sstep(.30,.80,b);r=F(.094)+F(.30)*np.maximum(z-F(2.03),0)*(.25+b)+F(.018)*b
    h=np.max([np.cos(t)*x+np.sin(t)*y for t in np.radians(np.arange(30,390,60))],0)/F(.93)-r;e=np.maximum(np.maximum(z-top,F(1.960)-z)*F(.9),F(.16)-np.abs(a)+F(.0)*z if 0 else (F(.0012)+F(.55)*np.maximum(z-2.035,0)-np.abs(y))*np.where(x>0,1,-9)-np.where(x>0,0,1));return h,e,a,z
KG=((-.20,-.17,1.97),(.12,.17,2.24))
@sdf('kragen','kleid','chest',*KG,.0018)
def _(P): h,e,a,z=krag(P);return slab(e,h-F(.0014)*np.sin(a*36),.0035,.001)+F(.0008)*fbm(P,50,3)
@sdf('kragenrand','silver','chest',*KG,.0013)
def _(P): h,e,a,z=krag(P);rim=slab(np.abs(e+F(.0055))-F(.0055),h,.0068,.002);i=np.minimum(rim,slab(np.abs(e+F(.019))-F(.0016),h,.0052,.001));return np.maximum(i,F(1.985)-z)+F(.0004)*fbm(P,60,3)
# Guertel
@sdf('guertel','leather','hips',(-.22,-.24,1.44),(.24,.24,1.63),.0020)
def _(P):
    z=P[:,2]-1.530+F(.10)*P[:,0];d=body(P,.0125);w=F(.040)+F(.020)*sstep(.06,.0,np.abs(P[:,1]));return slab(np.abs(z)-w,d,.0085,.002)+F(.0012)*np.exp(-((np.abs(z)-w+F(.008))/F(.0018))**2)+F(.001)*fbm(P,45,3)
@sdf('guertelbeschlag','silver','hips',(-.22,-.24,1.42),(.26,.24,1.65),.0014)
def _(P):
    z=P[:,2]-1.530+F(.10)*P[:,0];d=body(P,.016);w=F(.040)+F(.020)*sstep(.06,.0,np.abs(P[:,1]));r=slab(np.abs(np.abs(z)-w)-F(.0042),d,.0088,.0025)
    a=np.arctan2(P[:,1],P[:,0]*F(1.25));k=a*F(9/np.pi);j=np.round(k);k=(k-j)*F(np.pi/9*.17);r=np.minimum(r,np.where(np.abs(j)>.5,slab(poly(k,z,coffin(.030,.056,.6,.55,.3)),d-F(.004),.0065,.003),.02))
    q=(P-V(.186,0,1.520))@basis((1,0,.10));vs=coffin(.105,.150,.60,.52,.30);u,y,n=curved(q,.13);A,B=plate(q,vs,.008,.13,.012,.008,.001,.001,4);return U(r,A,B,slab(crown2d(u,y-F(.016),.030),n-F(.010),.006,.002),slab(np.maximum(np.abs(u)-F(.003),np.abs(y+F(.036))-F(.022)),n-F(.010),.005,.001))+F(.0004)*fbm(P,70,2)

# ---------- Schultern: schmale, hohe Sargdeckel ----------
def pauldron(k):
    a=[(.232,2.030,.52,.190,.350),(.338,1.905,.17,.176,.200),(.372,1.795,.06,.156,.180),][k];y,z,up,w,h=a
    n=np.array((0,np.cos(up*1.9),np.sin(up*1.9)));o=V(-.005,y,z);return o,basis(n,(0,-n[2],n[1])),coffin(w,h,.60 if k==0 else .92,.64,.32 if k==0 else .45),(.120,.110,.100)[k]
def pl(P,k,i): o,R,vs,r=pauldron(k);return plate((P-o)@R,vs,.0075,r,.014,.014 if k==0 else .007,.0024,.003,k+7)[i]
@sdf('schulter','iron','clav',(-.15,.05,1.66),(.15,.47,2.22),.0018)
def _(P): return U(*[pl(P,k,0) for k in range(3)])
@sdf('schulterrand','silver','clav',(-.15,.05,1.66),(.15,.47,2.22),.0014)
def _(P):
    o,R,vs,r=pauldron(0);q=(P-o)@R;u,y,n=curved(q,r);n=n-F(.014)*(1-np.minimum(np.abs(u)/.095,1));o1,R1,v1,r1=pauldron(1);u1,y1,n1=curved((P-o1)@R1,r1)
    return U(*[pl(P,k,1) for k in range(3)],rivets(q,walk(vs,.050,.0065),.0048,r,.007),slab(crown2d(u,y-F(.040),.034),n-F(.0035),.0055,.002),slab(np.maximum(np.abs(u)-F(.0035),np.abs(y+F(.060))-F(.055)),n-F(.0035),.005,.002),slab(lid2d(u,y-F(.0),.120,.262,.0022),n-F(.0035),.0045,.0012),rivets((P-o1)@R1,walk(v1,.055,.0065),.0045,r1,.007))
def on_p(lx,ly,r,h):
    o,R_,vs,c=pauldron(0);a=lx/c;q=o+R_@V((c+.010)*np.sin(a),ly,(c+.010)*np.cos(a)-c);return (*[float(k) for k in q],r,h)
CD=[on_p(.030,-.020,.0190,.105),on_p(-.022,-.062,.0165,.070),on_p(.056,-.075,.0150,.050),on_p(-.050,.000,.0170,.085),on_p(.010,-.112,.0140,.034)]
KB2=((-.15,.05,1.86),(.14,.44,2.32))
@sdf('kerzen','wax','clavL',*KB2,.0013)
def _(P):
    d=candles(P,CD,3);u=pl(P,0,0);pool=None
    for i,c in enumerate(CD): e=ell(P,(c[0],c[1]+.012,c[2]-.012),(.046,.050,.045));pool=e if pool is None else smin(pool,e,.02)
    o,R,vs,rr=pauldron(0);U1,Y1,_n=curved((P-o)@R,rr);pool=smax(pool,poly(U1,Y1,vs)-F(.002),.01);pool=np.maximum(u-F(.008)-F(.0025)*noise(P,30,2),pool+F(.005)*noise(P,28,8));d=smin(d,pool,.008)
    for i,(lx,ly,L) in enumerate(((.085,-.03,.075),(.090,-.075,.10),(.045,-.150,.085),(.0,-.165,.11),(-.03,-.155,.07),(-.085,-.04,.08))):
        a=V(*on_p(lx,ly,0,0)[:3]);d=smin(d,tube(P,[a+V(0,0,-.002),a+V(0,.003,-L*.5),a+V(0,.004,-L)],[.0085,.0055,.0085],.004),.010)
    return d
@sdf('docht','under','clavL',(-.15,.05,1.9),(.14,.40,2.36),.0006)
def _(P): return wicks(P,CD)
@sdf('flamme','flame','clavL',(-.15,.05,1.9),(.14,.40,2.42),.0008)
def _(P): return flames(P,CD[:4])

# ================= STOFF =================
SIM=os.path.join(os.environ.get('UNDIR',os.path.expanduser('~/un')),'cache')
def simc(name,X,pin,col,ver=1,**kw):
    f=f"{SIM}/Mourner_sim_{name}_{hashlib.md5(X.tobytes()+pin.tobytes()+repr((ver,sorted(kw.items()))).encode()).hexdigest()[:10]}.pkl"
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    Z=drape(X,pin,col(),**kw);t=f+str(os.getpid());pickle.dump(Z,open(t,'wb'));os.replace(t,f);return Z
def fold(Z,k,seed,cl=False):
    if cl: Z=np.concatenate([Z[-4:-1],Z,Z[1:4]]);
    Y=upgrid(Z,k);Y=Y[3*k:-3*k] if cl else Y;n=norm(np.cross(np.gradient(Y,axis=0),np.gradient(Y,axis=1)));Y=Y+n*(.0018*fbm(Y,30,4,seed))[...,None]
    if cl: Y[-1]=Y[0]
    return Y.astype(F)
def nrm(Y):   # Normalen, immer vom Koerper weg
    N=norm(np.cross(np.gradient(Y,axis=0),np.gradient(Y,axis=1))).astype(F);return N if (N*(Y-Y.mean(0,keepdims=True))).sum(-1).mean()>0 else -N
def stick(Y,N,m,iu,iv,s=1.):
    """Netz (x quer, y hoch, z aussen) auf ein Tuchgitter kleben; iu, iv Gitterstelle"""
    i,j=int(round(iu)),int(round(iv));i0,i1=max(i-1,0),min(i+1,Y.shape[0]-1);j0,j1=max(j-1,0),min(j+1,Y.shape[1]-1);du=ln(Y[i1,j]-Y[i0,j])/(i1-i0);dv=ln(Y[i,j1]-Y[i,j0])/(j1-j0)
    v=m[0]*F(s);c=np.stack([iu+v[:,0]/du,iv-v[:,1]/dv]);g=lambda A:np.stack([map_coordinates(A[...,k],c,order=1,mode='nearest') for k in range(3)],-1);w=(np.cross(Y[i1,j]-Y[i0,j],Y[i,j0]-Y[i,j1])@N[i,j])>0;return (g(Y)+norm(g(N))*v[:,2:3]).astype(F),m[1] if w else m[1][:,::-1].copy()
KK=lambda k:max(2,round(k*.8/DETAIL))
WA=1.505
def unter(P):   # Unterrock als Kegel
    x,y,z=P.T;t=np.clip((F(WA)-z)/F(WA),0,1);cx=F(-.05)*t;a=np.interp(t,[0,.12,.3,.6,1],[.135,.178,.225,.285,.350]).astype(F);b=np.interp(t,[0,.12,.3,.6,1],[.170,.228,.262,.305,.355]).astype(F)
    r=np.sqrt(((x-cx)/a)**2+(y/b)**2+1e-9);return np.maximum((r-1)*np.minimum(a,b)*F(.95),z-F(WA+.03))
def col_rock(): return baked(lambda P:np.minimum(unter(P),body(P,.004)),(-.8,-.7,-.03),(.7,.7,1.75),.011)
def rock_sim():
    n=241;u,t=g2(n,92);a=u*2*np.pi-np.pi;bk=.5-.5*np.cos(a);L=1.535+.36*(np.cos(a)*-.5+.5)**2.2;s=t*L;r0a,r0b=.140,.176;fl=.215+.06*(np.cos(a)*-.5+.5);pl=.020*np.sin(a*30)+.012*np.sin(a*17+1.3)
    d=s*fl+0*s;z=WA-s*np.sqrt(1-fl**2);over=np.maximum(.012-z,0);d=d+pl*np.minimum(s*3,1.6)*np.clip(1-over/.10,.12,1);z=np.maximum(z,.012+.01*np.abs(pl)*20);d=d+over*.9
    X=np.stack([np.cos(a)*(r0a+d),np.sin(a)*(r0b+d),z],-1).astype(F);X[-1]=X[0];return simc('rock',X,(t<.015).astype(F),col_rock,2,closed=True,steps=230,iters=12,seed=4,bendk=.07,fric=.5)
def rock():
    Y=fold(rock_sim(),KK(3),3,True);b=sstep(.07,.02,Y[...,2]);n=noise(Y*V(1,1,0),11,4)+.5*noise(Y*V(1,1,0),24,6);Y[...,2]+=b*(.004+.020*np.maximum(1-np.abs(n)*2.6,0)**1.5);return Y
def auf(Y,U_,T): c=np.stack([np.clip(U_,0,1)*(Y.shape[0]-1),np.clip(T,0,1)*(Y.shape[1]-1)]);return np.stack([map_coordinates(Y[...,k],c,order=1,mode='nearest') for k in range(3)],-1).astype(F)
def saum(u,seed,b=.05,ring=True):   # Saumlinie: T-Wert, an dem der Stoff endet
    c=np.stack([np.cos(u*2*np.pi)*3,np.sin(u*2*np.pi)*3,u*0],-1).astype(F) if ring else np.stack([u*9,u*0,u*0],-1).astype(F);return 1-b*(.35+.5*noise(c,1.4,seed)+.30*noise(c,4,seed+1)+.10*noise(c,11,seed+2)).clip(0,1)
nz=lambda n:max(12,int(n*.75/DETAIL))
def laengs(Y,N,uf,w,t0,t1,off,n=600,m=7,th=.003,maske=None):
    """Streifen den Stoff hinab: uf(t) Mitte, w(t) halbe Breite, t1(s) Ende"""
    S_,K=g2(nz(m) if m>30 else m,nz(n));S_=S_*2-1;T=t0+((t1(S_) if callable(t1) else t1)-t0)*K;U_=uf(T)+S_*(w(T) if callable(w) else w);X=auf(Y,U_,T)+norm(auf(N,U_,T))*F(off);return sheet(X,maske(U_,T) if maske else None,th)
def quer(Y,N,tf,w,u0,u1,off,n=1500,m=7,th=.003):
    K,S_=g2(nz(n),m);U_=u0+(u1-u0)*K;T=tf(U_)+(S_*2-1)*w;return sheet(auf(Y,U_,T)+norm(auf(N,U_,T))*F(off),None,th)
SA=lambda u:saum(u,5,.028)
@part('rock','kleid','skirtB')
def _():
    Y=rock();U_,T=g2(*Y.shape[:2]);return sheet(auf(Y,U_,T*SA(U_)),None,.0035)
BAHN=[(.0,.062,.0,.95),(1.,.062,.0,.95)]          # Mitte u, halbe Breite, von, bis
BW=lambda i:(lambda T:BAHN[i][1]*(.72+.40*T))
@part('bahnen','cloth','skirtF')
def _():
    Y=rock();N=nrm(Y);out=[]
    for i,(c,w,a,b) in enumerate(BAHN):
        en=lambda S_,i=i:BAHN[i][3]-.055*(.35+.5*noise(np.stack([S_*3,S_*0+i,S_*0],-1).astype(F),1.,3)+.3*noise(np.stack([S_*3,S_*0+i,S_*0],-1).astype(F),4,6)).clip(0,1)
        loch=lambda U_,T,i=i:~((fbm(np.stack([U_*70,T*14,T*0+i],-1).astype(F),.6,3,9)>.60)&(T>.62));out.append(laengs(Y,N,lambda T,c=c:c+0*T,BW(i),a,en,.0055,700,90,.0030,loch))
    return join(out)
@part('borten','borte','skirtF')
def _():
    Y=rock();N=nrm(Y);out=[]
    for i,(c,w,a,b) in enumerate(BAHN):
        for k in(1,-1):
            out.append(laengs(Y,N,lambda T,c=c,k=k,i=i:c+k*(BW(i)(T)-.0035),.0036,a,b-.015,.0090))
            if 1: out.append(laengs(Y,N,lambda T,c=c,k=k,i=i:c+k*(BW(i)(T)-.0105),.0011,a,b-.03,.0085,m=5))
    out+=[quer(Y,N,lambda u:SA(u)-.020,.0048,0,1,.0060),quer(Y,N,lambda u:SA(u)-.034,.0014,0,1,.0055,m=5)];return join(out)
# Freie Bahnen vorn: haengen ueber dem Rock, gerechnet
def huelle():
    Y=rock_sim();a=np.arctan2(Y[...,1],Y[...,0]).ravel();rr=np.hypot(Y[...,0],Y[...,1]).ravel();z=Y[...,2].ravel();ia=np.floor((a+np.pi)/(2*np.pi)*96).astype(int)%96;iz=np.clip((z/1.56*52).astype(int),0,51);R=np.zeros((96,52));np.maximum.at(R,(ia,iz),rr)
    from scipy.ndimage import maximum_filter
    for j in range(50,-1,-1): R[:,j]=np.where(R[:,j]<.05,R[:,j+1],R[:,j])
    R[:,51]=np.maximum(R[:,51],.15);R=maximum_filter(R,(5,3),mode=('wrap','nearest'));return gaussian_filter(R,(1.6,1.),mode=('wrap','nearest')).astype(F)
_HU=[None]
def hu(a,z):
    if _HU[0] is None: _HU[0]=np.concatenate([huelle()]*2)
    a=np.asarray(a);c=np.stack([((a+np.pi)/(2*np.pi)*96-.5)%96,np.asarray(z)/1.56*52-.5]);return map_coordinates(_HU[0],c,order=1,mode='nearest').astype(F)
def pol(a,z,o): R=hu(a,z)+o;return np.stack([R*np.cos(a),R*np.sin(a),np.asarray(z)*np.ones_like(R)],-1).astype(F)
def col_bahn(): return baked(lambda P:np.maximum(np.hypot(P[:,0],P[:,1])-hu(np.arctan2(P[:,1],P[:,0]),P[:,2])-F(.004),P[:,2]-F(1.60))*F(.85),(-.7,-.75,-.05),(.8,.75,1.7),.011)
FB=[(.0,.125,.045,1.34),(.86,.062,.02,1.22),(-.86,.062,.02,1.22)]      # Winkel, halbe Breite oben, Zuwachs, Laenge
def fbahn_sim(i):
    al,w,dw,L=FB[i];u,t=g2(41 if i==0 else 25,104);q=(u-.5)*2;z=1.530-L*t;R0=hu(al+0*z,z);X=pol(al+q*(w+dw*t)/R0,z,.016+.010*np.cos(q*9+i)*t);return simc(f'bahn{i}',X,(t<.012).astype(F),col_bahn,1,steps=190,iters=14,seed=30+i,bendk=.12,wind=(.9*np.cos(al),.9*np.sin(al),0),fric=.3)
def fbahn(i):   # oberes Ende unter den Guertel gesteckt
    Y=fold(fbahn_sim(i),KK(3),33+i);a=np.arctan2(Y[...,1],Y[...,0]);R=np.hypot(Y[...,0],Y[...,1]);k=sstep(1.468,1.494,Y[...,2]);g=1+k*(1/np.sqrt((np.cos(a)/.1395)**2+(np.sin(a)/.1755)**2)/R-1);Y=Y.copy();Y[...,0]*=g;Y[...,1]*=g;return Y
FE=lambda i:(lambda u:1-.085*(.30+.5*noise(np.stack([u*4,u*0+i,u*0],-1).astype(F),1.2,3)+.30*noise(np.stack([u*4,u*0+i,u*0],-1).astype(F),4.5,6)).clip(0,1))
FL=lambda U_,T:~((fbm(np.stack([U_*5,T*16,T*0],-1).astype(F),.9,3,9)>.60)&(T>.66))
@part('freiebahnen','cloth','skirtF')
def _():
    out=[]
    for i in range(3): Y=fbahn(i);U_,T=g2(*Y.shape[:2]);T=T*FE(i)(U_);out.append(sheet(auf(Y,U_,T),FL(U_,T),.0034))
    return join(out)
@part('freieborten','borte','skirtF')
def _():
    out=[]
    for i in range(3):
        Y=fbahn(i);N=nrm(Y);N=N if (N*(Y*V(1,1,0))).sum(-1).mean()>0 else -N;b=.045 if i==0 else .085
        for k in(1,-1): out+=[laengs(Y,N,lambda T,k=k:.5+k*(.5-b*.62)+0*T,b*.36,.0,.905,.0036),laengs(Y,N,lambda T,k=k:.5+k*(.5-b*1.5)+0*T,b*.11,.0,.905,.0033,m=5)]
        out+=[quer(Y,N,lambda u:.905+0*u,.0065,b*.3,1-b*.3,.0044,500),quer(Y,N,lambda u:.925+0*u,.0018,b*.3,1-b*.3,.0038,500,5)]
    return join(out)
def kleb(Y,N,m,c,t,s=1.): return stick(Y,N,m,c*(Y.shape[0]-1),t*(Y.shape[1]-1),s)
@part('stickerei','borte','skirtF')
def _():
    Y=rock();N=nrm(Y);h=.0016*DETAIL
    big=mesh(lambda q:U(slab(crown2d(q[:,0],q[:,1],.050),q[:,2]-F(.009),.0030,.001),slab(lid2d(q[:,0],q[:,1]-F(.0),.15,.24,.0030),q[:,2]-F(.009),.0028,.001),slab(np.maximum(np.abs(q[:,0])-F(.003),np.abs(q[:,1]+F(.072))-F(.030)),q[:,2]-F(.009),.0025,.001)),(-.085,-.13,.003),(.085,.13,.015),h)
    sm=mesh(lambda q:U(slab(lid2d(q[:,0],q[:,1],.040,.066,.0020),q[:,2]-F(.009),.0026,.001),ell(q,(0,.004,.009),(.006,.010,.003))),(-.024,-.036,.003),(.024,.036,.014),h)
    out=[kleb(Y,N,big,.004,t,.95) for t in(.45,.62)];Z=schleier();M=nrm(Z);out+=[kleb(Z,M,big,.5,.55,.85)]
    for i in range(3):
        Z=fbahn(i);M=nrm(Z);M=M if (M*(Z*V(1,1,0))).sum(-1).mean()>0 else -M
        out+=[kleb(Z,M,big,.5,t,k) for t,k in((.40,1.),(.76,1.2))]+[kleb(Z,M,sm,.5,t,.8) for t in(.22,.58)] if i==0 else [kleb(Z,M,sm,.5,t,1.15) for t in np.arange(.14,.9,.095)]
    return join(out)
@part('saumwachs','wax','skirtF')
def _():
    Y=rock();N=nrm(Y);r=np.random.default_rng(12);out=[]
    ms=[mesh(lambda q,k=k:smin(ell(q,(0,0,.004),(.013,.010,.0050))+F(.003)*noise(q,70,k),tube(q,[(0,0,.005),(.002,-.03-.012*k,.005),(.002,-.045-.02*k,.0055)],[.0052,.0036,.0058]),.008),(-.024,-.10,-.004),(.024,.022,.018),.0019*DETAIL) for k in range(3)]
    for c0,n in((.60,26),(.68,18),(.42,9)):
        for _ in range(n): out.append(kleb(Y,N,ms[r.integers(3)],c0+r.normal(0,.030),1-abs(r.normal(0,.20))-.05,r.uniform(.4,1.1)))
    return join(out)
# Weite Aermel
def col_arm(): 
    f=lambda P:U(arm(P,SR,ER,WRr,.012),arm(P,SL,EL_,WL,.012),body(P,.012),unter(P)-F(.035),ell(P,tuple(GT+V(0,0,-.18)),(.17,.17,.24)))
    return baked(f,(-.55,-.85,.55),(.65,.85,2.15),.011)
def weit_sim(s):
    S_,E_,W_=((SR,ER,WRr),(SL,EL_,WL))[s];S_,E_,W_=V(*S_),V(*E_),V(*W_);n=97;u,t=g2(n,46);a=u*2*np.pi;c0=lerp(S_,E_,.60);L1=ln(E_-c0);L2=ln(W_-E_)*.80;s_=t*(L1+L2);k=sstep(L1-.07,L1+.07,s_)
    C=np.where((s_<L1)[...,None],c0+(E_-c0)*(s_/L1)[...,None],E_+(W_-E_)*((s_-L1)/ln(W_-E_))[...,None]);d1=norm(E_-c0);d2=norm(W_-E_);T=norm(d1*(1-k)[...,None]+d2*k[...,None])
    dn=V(0,0,-1) if s==0 else norm(V(-.55,.15,-.8));dn=norm(dn-T*(T@dn)[...,None]);sd=np.cross(T,dn);r=.072+.035*t;ex=.44*t**1.5;ca=np.cos(a);w=np.clip(ca,0,1)**1.2
    X=C+dn*(ca*r+w*ex)[...,None]+sd*(np.sin(a)*r*(1+.5*t)+.010*np.sin(a*11)*t)[...,None];X[-1]=X[0];return simc(f'aermel{s}',X.astype(F),(t<.03).astype(F),col_arm,2,closed=True,steps=170,iters=12,seed=5+s,bendk=.08)
for s_,sd_ in((0,'R'),(1,'L')):
    def _w(s=s_,q=0):
        Y=fold(weit_sim(s),KK(3),7+s,True);U_,T=g2(*Y.shape[:2]);o=1 if s_==9 else 1
        f=lambda u:saum(u,20+s,.04)
        if q==0: return sheet(auf(Y,U_,T*f(U_)),None,.0034)
        N=nrm(Y);return join([quer(Y,N,lambda u:f(u)-.030,.0095,0,1,.0045,1100),quer(Y,N,lambda u:f(u)-.062,.0028,0,1,.0042,1100,5)])
    part('weitaermel'+sd_,'kleid','fore'+sd_)(_w);part('aermelborte'+sd_,'borte','fore'+sd_)(lambda s=s_,w=_w:w(s,1))
# Schleier
def col_kopf():
    def f(P):
        p=hd(P);d=np.minimum(haar_cm(p)-F(.5),reif(p)[2]-F(.35)*(np.abs(reif(p)[1])<1.3))*F(S);q=P.copy();q[:,1]=np.abs(q[:,1]);h,e,a,z=krag(P);d=smin(d,np.maximum(h-F(.012),np.maximum(z-F(2.215)*1,F(1.9)-z)) if 0 else ell(P,(-.050,0,2.075),(.165,.155,.13)),.03)
        d=smin(d,body(P,.022),.04);o,R,vs,r=pauldron(0);u,y,n=curved((q-o)@R,r);d=np.minimum(d,slab(poly(u,y,vs)-F(.004),n+F(.02),.045));d=np.minimum(d,cap(q,(0,.30,1.93),(-.03,.40,1.62),.105,.075));d=np.minimum(d,unter(P)-F(.045))
        for c in CD: d=np.minimum(d,cap(P,(c[0],c[1],c[2]),(c[0],c[1],c[2]+c[4]+.05),.045))
        return d
    return baked(f,(-1.,-.8,.5),(.45,.8,2.62),.011)
SPANGE=[V(-.082,k*.292,1.968) for k in(1,-1)]
def schleier_sim():
    from scipy.interpolate import PchipInterpolator
    nu,nv=161,112;u,t=g2(nu,nv);f=u[:,0]*2-1;th=f*np.radians(104);b=np.abs(th);x0=3.0-1.9*sstep(.5,1.9,b)-1.2;o=np.stack([x0,0*b,0*b+1.2],-1).astype(F);dv=np.stack([0*th,np.sin(th),np.cos(th)],-1).astype(F)
    fn=lambda p:smin(ell(p,(-1.2,0,3.5),(9.35,7.35,7.75)),ell(p,(3.2,0,3.2),(6.0,5.95,5.55)),2.5);A=hw(shoot(fn,o,dv,14,80)+dv*F(.75))
    c,s_,q=np.cos(f*np.pi/2),np.sin(f*np.pi/2),f*f;wv=np.sin(f*31)
    B=np.stack([-.005-.165*c,.165*s_,2.375-.155*q],-1);C=np.stack([-.082-.188*c-.012*wv*(1-q),.292*s_,1.985-.017*q],-1);D=np.stack([-.170-.205*c-.030*wv,.43*s_,1.13+.38*q],-1);E_=np.stack([-.150-.215*c-.024*wv,.38*s_,(C[:,2]+D[:,2])/2],-1)
    X=np.empty((nu,nv,3))
    for i in range(nu):
        k=np.stack([A[i],B[i],C[i],E_[i],D[i]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))];X[i]=PchipInterpolator(l,k)(t[0]*l[-1])
        if i in(0,nu-1): js=int(round(l[2]/l[-1]*(nv-1)))
    pin=(t<.012).astype(F)
    for i in(0,1,2,nu-3,nu-2,nu-1): pin[i,js-1:js+2]=1
    return simc('schleier',X.astype(F),pin,col_kopf,7,steps=260,iters=13,seed=9,bendk=.06,wind=(-.3,0,0),fric=.45)
def schleier():
    Y=fold(schleier_sim(),KK(3),13);U_,T=g2(*Y.shape[:2]);a=(U_-.5)*46;w=noise(np.stack([U_*9,T*2.2,T*0],-1).astype(F),1.,5);h=(np.abs(np.sin(a+2.2*w))**1.6-.4)*(.6+.6*noise(np.stack([U_*14,T*1.5,T*0],-1).astype(F),1.,8))
    return (Y+nrm(Y)*(F(.0110)*h*sstep(.02,.12,T)*sstep(.75,.35,T))[...,None]).astype(F)
VS=lambda u:saum(u,17,.075,False)
def loch(U_,T): q=np.stack([U_*7,T*10,T*0],-1).astype(F);return ~((fbm(q,1.5,3,23)>.60)&(T>.5))
@part('schleier','schleier','capeA')
def _(): Y=schleier();U_,T=g2(*Y.shape[:2]);T=T*VS(U_);return sheet(auf(Y,U_,T),loch(U_,T),.0026)
VB=lambda T:.10+.03*T
@part('schleierbahn','cloth','capeA')
def _(): Y=schleier();return laengs(Y,nrm(Y),lambda T:.5+0*T,VB,.36,lambda S_:VS(.5+S_*.12)-.035,.0045,500,140,.0028,loch)
@part('schleierborte','borte','capeA')
def _():
    Y=schleier();N=nrm(Y);out=[quer(Y,N,lambda u:VS(u)-.016,.0055,.004,.996,.0055,1600),quer(Y,N,lambda u:VS(u)-.030,.0016,.004,.996,.0050,1600,5),quer(Y,N,lambda u:.36+0*u,.006,.5-VB(.36),.5+VB(.36),.0080,400)]
    for k in(1,-1): out+=[laengs(Y,N,lambda T,k=k:.5+k*.4925,.0050,.03,.965,.0050),laengs(Y,N,lambda T,k=k:.5+k*.480,.0014,.03,.95,.0045,m=5),laengs(Y,N,lambda T,k=k:.5+k*VB(T),.0034,.36,.93,.0080)]
    return join(out)
@part('spangen','silver','chest')
def _():
    vs=coffin(.052,.086,.60,.52,.30);m=mesh(lambda q:U(*plate(q,vs,.006,.09,.007,.007,.0006,.0006,3),slab(crown2d(q[:,0],q[:,1]-F(.012),.015),q[:,2]-F(.008),.004,.001)),(-.032,-.050,-.012),(.032,.050,.020),.0008*DETAIL)
    Y=schleier();N=nrm(Y);out=[]
    for i,p in((Y.shape[0]-1,0),(0,1)): j=int(np.argmin(np.minimum(*[ln(Y[i]-V(*q)) for q in SPANGE])));out.append(kleb(Y,N,m,.045 if i==0 else .955,j/(Y.shape[1]-1),.85))
    return join(out)
for sd_,e_,w_ in(('L',EL_,WL),('R',ER,WRr)):
    def _m(P,e=V(*e_),w=V(*w_)):
        n=norm(w-e);c=lerp(e,w,.90);z=(P-c)@n;q=P-c-z[:,None]*n;d=ln(q)-F(.0475);a=np.arctan2(q@norm(np.cross(n,(0,1,0))),q@np.cross(n,norm(np.cross(n,(0,1,0)))));k=a*F(5/np.pi);k=(k-np.round(k))*F(np.pi/5*.0475)
        return U(slab(np.abs(np.abs(z)-F(.021))-F(.0035),d,.0058,.002),slab(np.abs(z)-F(.021),d+F(.001),.0032),slab(poly(k,z,coffin(.017,.032,.6,.55,.3)),d-F(.002),.0050,.002))+F(.0003)*fbm(P,70,2)
    fig.sdf('manschette'+sd_,'silver','fore'+sd_,lerp(V(*e_),V(*w_),.9)-.08,lerp(V(*e_),V(*w_),.9)+.08,.0010)(_m)

# ================= KETTEN, SIEGEL =================
def on_body(p,off):
    p=np.asarray(p,F);c=p*V(0,0,1);d=p-c;d=norm(d);return shoot(body,c,d,.4,80)+d*F(off)
@part('brustketten','silver','chest')
def _():
    out=[]
    for i,(y0,z0,dz,w) in enumerate(((.150,1.965,.155,.0025),(.165,1.955,.235,.0030),(.175,1.945,.330,.0025))):
        t=np.linspace(-1,1,40);y=y0*np.sign(t)*np.abs(t)**.9;z=z0-dz*(1-np.abs(t)**2.0);x=.12-.04*np.abs(t);out.append(chain(on_body(np.stack([x,y,z],-1),.012),.0195,w,i))
    vs=coffin(.080,.130,.60,.52,.30);o=on_body([(.12,0,1.670)],.022)[0]
    out.append(place(mesh(lambda q:U(*plate(q,vs,.008,.12,.010,.009,.0008,.0008,3),slab(crown2d(q[:,0],q[:,1]-F(.018),.023),q[:,2]-F(.012),.005,.0015),slab(np.maximum(np.abs(q[:,0])-F(.0025),np.abs(q[:,1]+F(.026))-F(.022)),q[:,2]-F(.011),.004,.001),torus(np.stack([q[:,0],q[:,1]-F(.070),q[:,2]],-1),.009,.0025)),(-.045,-.070,-.014),(.045,.085,.024),.0009*DETAIL),o,basis((1,0,-.10))))
    return join(out)
def rockpunkt(c,t,off):
    Y=rock_sim();N=nrm(Y);i,j=c*(Y.shape[0]-1),t*(Y.shape[1]-1);g=lambda A:np.array([float(map_coordinates(A[...,k],[[i],[j]],order=1)[0]) for k in range(3)],F);return g(Y)+norm(g(N))*F(off)
HG=[(.425,.30,.026),(.455,.44,.030),(.575,.36,.028),(.30,.24,.024),(.72,.28,.026)]
HA=[(-.42,.36,.026),(-.20,.52,.030),(.36,.44,.028),(-1.22,.30,.024),(1.30,.33,.026)]
def haenger(i): a,L,r_=HA[i];z=1.485-L*np.linspace(0,1,15);return pol(a+0*z,z,.034)
@part('guertelketten','silver','hips')
def _():
    out=[chain(haenger(i),.020,.0026,i) for i in range(5)]
    for a,b,d in((-.42,.36,.17),(-1.22,-.42,.12),(.36,1.30,.12)):
        k=np.linspace(0,1,24);p=pol(a+(b-a)*k,1.485-d*4*k*(1-k),.034);out.append(chain(p,.020,.0026,int(a*99+500)))
    return join(out)
@part('siegel','seal','hips')
def _():
    out=[]
    for i in range(5): p=haenger(i)[-1];n=norm(p*V(1,1,0));out.append(place(mesh(lambda q:seal(q,HA[i][2]*1.15,i),(-.045,-.045,-.008),(.045,.045,.012),.0009*DETAIL),p+n*.012+V(0,0,-.02),basis(n+V(0,0,.2))))
    return join(out)
@part('pergament','parch','hips')
def _():
    out=[]
    for i in range(5):
        p=haenger(i)[-1];n=norm(p*V(1,1,0))
        for k in(0,1): out.append(place(strip_paper(.030,.17+.03*((i+k)%3),i+k*3),p+n*(.006+.003*k)+V(0,0,-.03),basis(n+V(0,0,.24),(0,.10 if k else -.12,1))))
    return join(out)

def parts(only=None):
    r=fig.build(only=only);out=[]
    for n,m,b,g in r:
        if b=='clav': out+=[(n,m,'clavL',g),(n+'_R',m,'clavR',mirror(g))]
        elif b=='arm':
            c=g[0][g[1]].mean(1)[:,1]
            for s,k in((c>0,'L'),(c<=0,'R')): u,i=np.unique(g[1][s],return_inverse=True);out.append((n+'_'+k,m,'arm'+k,(g[0][u],i.reshape(-1,3).astype(np.int32))))
        else: out.append((n,m,b,g))
    return out
CLOSE={'gesicht':dict(target=(.08,0,2.285),span=.44,az=-24,el=2),'gesichtv':dict(target=(.08,0,2.285),span=.44,az=0,el=0),'profil':dict(target=(.06,0,2.285),span=.46,az=-88,el=0),'kopfputz':dict(target=(.03,0,2.35),span=.80,az=-30,el=8),'brust':dict(target=(.05,0,1.86),span=1.15,az=-28,el=8),
 'glocke':dict(target=(.36,-.46,1.20),span=.78,az=-50,el=6),'hand':dict(target=(.28,.47,1.90),span=.50,az=-10,el=5),'handr':dict(target=(.36,-.46,1.38),span=.34,az=-60,el=12),'saum':dict(target=(.1,0,.45),span=1.2,az=-25,el=12)}
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.36)),'spine':('hips',(0,0,1.52)),'chest':('spine',(0,0,1.72)),'head':('chest',(-.02,0,2.10)),'jaw':('head',(.02,0,2.26)),
 'capeA':('head',(-.12,0,2.30)),'capeB':('capeA',(-.24,0,1.70)),'skirtF':('hips',(.12,0,1.48)),'skirtB':('hips',(-.12,0,1.48)),'clavL':('chest',(0,.10,1.95)),'clavR':('chest',(0,-.10,1.95)),
 'armL':('chest',SL),'foreL':('armL',EL_),'handL':('foreL',WL),'itemL':('handL',tuple(float(v) for v in V(*WL)+HRl@V(.12,0,.03))),
 'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',WRr),'itemR':('handR',tuple(float(v) for v in BAR)),
 'thighL':('hips',(0,.13,1.32)),'shinL':('thighL',(.03,.15,.72)),'footL':('shinL',(-.02,.16,.13)),'thighR':('hips',(0,-.13,1.32)),'shinR':('thighR',(.03,-.15,.72)),'footR':('shinR',(-.02,-.16,.13))}
