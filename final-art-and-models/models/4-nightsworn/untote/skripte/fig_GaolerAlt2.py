"""HE_Gaoler, Morrin Gruftkette: Kerkermeister der Untoten. Sargkragen, Eisenmaske ohne Mund, Mantel aus Schluesseln und Kettengeflecht, Kette mit Haken."""
from untot import *
H=2.7
fig=Fig('GaolerAlt2');part=fig.part
GROB={'brustkasten':1.6,'rock':1.6,'rippen':1.5,'kopfkern':1.6,'kapuze':1.25,'kragen':1.15}                 # verdeckte oder glatte Teile
def sdf(n,m,b,lo,hi,h): return Fig.sdf(fig,n,m,b,lo,hi,h*max(1,1.85/DETAIL)*GROB.get(n,1))         # haelt die Figur bei DETAIL=1 unter 8 Mio. Dreiecken
MATS={
 'maske': dict(a='#6A6968',b='#3D3B3B',rough=.46,metal=.88,f=15,bump=.5,bf=80,edge='#B9B6AE',ew=.85,dirt='#140E0A',dw=.95,rust=.60),
 'eisen': dict(a='#53565E',b='#2F3138',rough=.44,metal=.9,f=13,bump=.4,bf=90,edge='#A7AAAE',ew=.85,dirt='#130F0C',dw=.9,rust=.42),
 'schluesseleisen': dict(a='#83868C',b='#50535B',rough=.38,metal=.9,f=12,bump=.3,bf=110,edge='#CDD0D2',ew=.95,dirt='#130F0C',dw=.9,rust=.35,rnd=.35),
 'messing':dict(a='#6C5936',b='#35291B',rough=.38,metal=1,f=16,bump=.3,bf=110,edge='#9A8862',ew=.7,dirt='#140E08',dw=.95,rnd=.28),
 'grabsilber':dict(a='#A9AAA9',b='#5B5D64',rough=.33,metal=1,f=18,bump=.25,bf=120,edge='#E4DFCF',ew=.85,dirt='#15130F',dw=.95,rnd=.25),
 'geflecht':dict(a='#2C2E34',b='#18191D',rough=.58,metal=.80,f=8,bump=.2,bf=110,edge='#5C6067',ew=.45,dirt='#100D0B',dw=.9,rust=.35,rnd=.30),
}
D_=np.degrees
# ---------- Masse ----------
def lean(z): return np.interp(z,[.9,1.36,1.6,1.9,2.1,2.25,2.42],[-.01,-.030,.0,.070,.135,.190,.250]).astype(F)
HO=V(.285,0,2.405);RH=rot(0,14,0)                                       # Kopf, leicht gesenkt
ML=np.stack([RH[:,1],RH[:,2],RH[:,0]],-1)                               # Maske: x quer, y hoch, z vorn
SHL,ELL_,WRL=(.115,.235,2.075),(.020,.350,1.665),(.350,.385,1.410)
SHR,ERR,WRR=(.115,-.235,2.075),(.015,-.365,1.655),(.280,-.505,1.330)
HIP,KN,AN=(-.02,.095,1.36),(.075,.130,.745),(-.020,.150,.125)
ZT=[1.02,1.15,1.28,1.40,1.50,1.62,1.78,1.95,2.08,2.17,2.24]
AT=[.170,.165,.155,.130,.108,.112,.132,.148,.135,.100,.070];BT=[.205,.200,.188,.158,.130,.135,.165,.195,.190,.135,.075]
_t=profil(ZT,AT,BT,.0)
def torso(P,o=0.): q=P.copy();q[:,0]-=lean(P[:,2]);return _t(q,o)

# ---------- Mantelflaeche: Winkel a, Hoehe z ----------
MZ=[.30,.60,.95,1.30,1.65,1.90,2.06,2.15,2.21,2.26]
MB=[.245,.285,.335,.385,.425,.430,.400,.325,.230,.140];MK=[.265,.262,.258,.252,.245,.238,.220,.195,.160,.120];MF=[.20,.20,.20,.205,.21,.21,.20,.18,.15,.12]
def op(z): return np.radians(np.interp(z,[.3,.9,1.45,1.7,1.9,2.05,2.26],[80,86,92,80,58,40,30]))
def surf(a,z,o=0.):
    a=np.asarray(a,F);z=np.asarray(z,F);c,s=np.cos(a),np.sin(a);k=sstep(-.35,.35,c);A=np.interp(z,MZ,MK)*(1-k)+np.interp(z,MZ,MF)*k;B=np.interp(z,MZ,MB)
    g=1/(np.abs(c)**2.3+np.abs(s)**2.3)**(1/2.3)
    f=np.interp(z,[.3,1.2,1.9,2.1],[.085,.055,.018,0]);r=g*(1+f*np.sin(a*11+1.6*np.sin(a*2+.6)+.7*np.sin(z*2.3))+f*.45*np.sin(a*23+2+z*1.7))
    return np.stack([lean(z)*.75-.035+(A*r+o)*c,(B*r+o)*s,z+0*a],-1).astype(F)
def sframe(a,z):
    e=.004;p=surf(a,z);da=surf(a+e,z)-surf(a-e,z);dz=surf(a,z+e)-surf(a,z-e);n=norm(np.cross(da,dz));y=norm(dz-n*(dz*n).sum(-1,keepdims=True));return p,np.stack([np.cross(y,n),y,n],-1)
_zz=np.linspace(2.26,.30,400);_ss=np.r_[0,np.cumsum(np.hypot(np.diff(np.interp(_zz,MZ,MB)),np.diff(_zz)))]
def s2z(s): return np.interp(s,_ss,_zz)
def z2s(z): return np.interp(-np.asarray(z),-_zz,_ss)
def row(z,pitch,shift=0.,pad=.0):
    """Winkel gleichmaessig verteilt auf einer Reihe"""
    o=op(z)+pad;a=np.linspace(o,2*np.pi-o,900);p=surf(a,np.full_like(a,z));s=np.r_[0,np.cumsum(ln(np.diff(p,axis=0)))];n=max(2,int(round(s[-1]/pitch)));return np.interp((np.arange(n)+.5+shift)/n*s[-1],s,a)
def mbody(P,o=0.):
    """Mantel als Koerper, fuer Kollision"""
    x=P[:,0]-(lean(P[:,2])*.75-.035).astype(F);y=P[:,1];z=np.minimum(P[:,2],2.30);A=np.where(x<0,np.interp(z,MZ,MK),np.interp(z,MZ,MF)).astype(F)+F(o);B=np.interp(z,MZ,MB).astype(F)+F(o)
    return np.maximum((np.sqrt((x/A)**2+(y/B)**2+1e-9)-1)*np.minimum(A,B)*F(.75),P[:,2]-F(2.265+o))

# ---------- Maske ----------
MV=coffin(.258,.385,.60,.40,.30);MR=.112;MO=HO+ML@V(0,-.010,.108)
def mq(P): return (P-MO)@ML
def mshape(q): y=q[:,1];k=q.copy();k[:,2]=k[:,2]+F(.55)*np.maximum(y-F(.115),0)**2*4+F(.30)*np.maximum(-y-.05,0)**2*3;return k
def slits(k):
    u,y,n=curved(k,MR);a=np.abs(u);t=y-F(.040)+F(.16)*(a-F(.045));return np.maximum(np.maximum(np.abs(t)-F(.0085)-F(.0025)*np.sin(a*60),np.abs(a-F(.0475))-F(.0305)),np.abs(n)-.05)
mlo,mhi=(.10,-.14,2.14),(.48,.14,2.65)
@sdf('maske','maske','head',mlo,mhi,.0011)
def _(P):
    k=mshape(mq(P));u,y,n=curved(k,MR);a,b=plate(k,MV,.0085,MR,.013,.026,.0020,.0032,3);c=F(.026)*(1-np.minimum(np.abs(u)/.129,1))
    d=smax(a,-slits(k),.003);br=slab(slits(k)-F(.0065),n-c-F(.003),.0052,.002);br=np.maximum(br,-slits(k))      # Wulst um die Schlitze
    naht=np.maximum(np.abs(u-F(.0025)*noise(P,60,3))-F(.0028)-F(.0012)*np.sin(y*520),np.maximum(y+F(.020),-y-F(.178)));naht=np.maximum(naht,np.abs(n-c-F(.004))-F(.0030)-F(.0012)*np.abs(np.sin(y*260)))   # Schweissnaht statt Mund
    kr=np.maximum(np.minimum(np.abs(u-F(.052)-F(.35)*(y+.09)),np.abs(u-F(.063)-F(.33)*(y+.08)))-F(.0011),np.abs(y+F(.088))-F(.035));kr=np.maximum(kr,np.abs(n-c-F(.005))-F(.0022))    # Kratzer
    return smax(U(smin(d,naht,.003),br),-kr,.001)+F(.0008)*fbm(P,26,4,8)
@sdf('maskenrand','eisen','head',mlo,mhi,.0011)
def _(P):
    k=mshape(mq(P));u,y,n=curved(k,MR);c=F(.026)*(1-np.minimum(np.abs(u)/.129,1));r=plate(k,MV,.0085,MR,.013,.026,.0020,.0032,3)[1];d2=poly(u,y,MV)
    q=k.copy();b1=slab(np.maximum(np.abs(y-F(.078)-F(.10)*np.abs(u))-F(.0095),d2+F(.002)),n-c-F(.0055),.0042,.0016)
    b2=slab(np.maximum(np.abs(y+F(.098)-F(.12)*np.abs(u))-F(.0085),d2+F(.002)),n-c-F(.0050),.0038,.0016)
    q[:,2]=n-c;w=np.stack([u,y,n-c],-1);rv=rivets(w,[p for p in walk(MV,.043,.0068)],.0050,0,.0052);r2=rivets(w,[(s*x,.078+.10*x) for s in(-1,1) for x in(.030,.066,.100)]+[(s*x,-.098+.12*x) for s in(-1,1) for x in(.022,.052)],.0046,0,.0092)
    return U(r,b1,b2,rv,r2)+F(.0006)*fbm(P,60,3,2)
@sdf('stirnschloss','grabsilber','head',mlo,mhi,.0009)
def _(P):
    k=mshape(mq(P));u,y,n=curved(k,MR);c=F(.026)*(1-np.minimum(np.abs(u)/.129,1));y=y-F(.126);l=coffin(.052,.076,.62,.5,.32);d=poly(u,y,l)
    kh=np.minimum(np.sqrt(u**2+(y-F(.010))**2)-F(.0072),np.maximum(np.abs(u)-F(.0030)-F(.12)*np.maximum(.008-y,0),np.maximum(y-F(.012),-y-F(.017))))
    return U(np.maximum(slab(d,n-c-F(.0060),.0055,.002),-kh),slab(np.abs(d+F(.0035))-F(.0022),n-c-F(.0105),.0035,.0012),slab(np.abs(kh-F(.003))-F(.0014),n-c-F(.0105),.003,.001))+F(.0004)*fbm(P,80,3)
@sdf('kopfkern','under','head',(.05,-.13,2.10),(.44,.13,2.64),.0030)
def _(P): q=(P-HO)@RH;return smin(ell(q,(.0,0,.03),(.100,.090,.165)),cap(P,(.21,0,2.34),(.155,0,2.15),.062,.080),.05)
@sdf('kapuze','cloth','head',(-.02,-.20,2.14),(.46,.20,2.70),.0018)
def _(P):
    q=(P-HO)@RH;x,y,z=q.T;st=np.stack([x*.5,y*.8,z*.22],-1).astype(F)
    d=smin(ell(q,(-.010,0,.020),(.140,.142,.222)),ell(q,(-.075,0,.085),(.085,.080,.120)),.09);d=smin(d,ell(q,(-.020,0,-.17),(.120,.150,.12)),.08)
    a=np.arctan2(y,-x-F(.02));d=d+F(.0085)*np.sin(a*9+z*9+3*noise(st,9,2))*sstep(.22,-.06,z)+F(.010)*noise(st,16,5)-F(.0075)*np.maximum(1-np.abs(noise(st,26,6))*3.2,0)+F(.0018)*noise(st,70,8)
    k=mshape(mq(P));u,yy,n=curved(k,MR);o=np.maximum(poly(u,yy,coffin(.275,.41,.62,.48,.30)),-(n+F(.055)))
    saum=np.exp(-(np.abs(o-F(.012))/.007)**2)*F(.0035)
    return smax(np.maximum(d-saum,-(d+F(.0060)-saum*0)),-o,.004)+F(.0006)*fbm(P,60,3)

# ---------- Kragen: offener Sarg um den Kopf ----------
KO,KR_=V(-.170,0,2.405),basis((-1,0,-.06));KV=coffin(.860,.660,.50,.62,.33);KRR=.330
def kq(P): return (P-KO)@KR_
klo,khi=(-.24,-.42,2.04),(.13,.42,2.77)
@sdf('kragen','eisen','chest',klo,khi,.0019)
def _(P):
    q=kq(P);u,y,n=curved(q,KRR);d=plate(q,KV,.010,KRR,.020,.014,.0032,.0045,11)[0]
    f=np.minimum.reduce([np.abs(np.abs(u)-F(x)-F(.16)*np.maximum(y,-9)*F(s)) for x,s in((.135,.35),(.270,.55))]);d=np.maximum(d,-np.maximum(f-F(.0022),np.abs(np.abs(n)-F(.007))-F(.0035)))
    kr=np.abs(u+F(.200)+F(.25)*(y-.2)+F(.02)*noise(P,14,4));return np.maximum(d,-np.maximum(kr-F(.0022)-F(.04)*np.maximum(y-F(.20),0),F(.13)-y))
@sdf('kragenrand','grabsilber','chest',klo,khi,.0014)
def _(P):
    q=kq(P);u,y,n=curved(q,KRR);c=F(.014)*(1-np.minimum(np.abs(u)/.43,1));m=n-c;w=np.stack([u,y,m],-1);wi=np.stack([u,y,-m],-1)
    r=plate(q,KV,.010,KRR,.020,.014,.0032,.0045,11)[1];rv=U(rivets(w,walk(KV,.066,.010),.0068,0,.008),rivets(wi,walk(KV,.066,.010),.0062,0,.008))
    kr=np.abs(u+F(.200)+F(.25)*(y-.2)+F(.02)*noise(P,14,4));r=np.maximum(r,-np.maximum(kr-F(.0022)-F(.04)*np.maximum(y-F(.20),0),F(.13)-y))
    s=U(slab(crown2d(u,y-F(.150),.095),m-F(.006),.0075,.003),slab(lid2d(u,y-F(.075),.285,.41,.0046),m-F(.006),.0052,.002),slab(np.maximum(np.abs(u)-F(.006),np.abs(y+F(.020))-F(.075)),m-F(.006),.0052,.002))
    i=slab(lid2d(u,y-F(.045),.69,.52,.0036),m+F(.0065),.0040,.0016)
    k=np.stack([np.abs(u),y,m],-1)
    for yy,hw in((.215,.17),(-.215,.15)): e=np.abs(u);hb=slab(poly(e,y-F(yy),[(.41,-.017),(hw+.035,-.017),(hw+.018,-.030),(hw-.03,0),(hw+.018,.030),(hw+.035,.017),(.41,.017)]),m-F(.007),.0052,.002);hb=np.maximum(hb,poly(u,y,KV)+F(.012));s=U(s,hb,rivets(k,[(hw+.012,yy),(hw+.07,yy),(hw+.13,yy)],.0062,0,.013))
    return U(r,rv,s,i)+F(.0007)*fbm(P,55,3,4)

def kp(u,y,o=.0): a=u/KRR;return KO+KR_@V((KRR+o)*np.sin(a),y,(KRR+o)*np.cos(a)-KRR)
@part('kragenkette','eisen','chest')
def _():
    g=lambda a,b:np.stack([kp(*lerp(np.array(a),np.array(b),t),.026+.010*np.sin(np.pi*t)) for t in np.linspace(0,1,30)]);return join([kette(g((-.405,.075),(.34,-.225)),.050,.0074,3),kette(g((.405,.075),(-.34,-.225)),.050,.0074,6)])
LO=kp(0,-.120,.052);LR=KR_@rot(0,0,7)
def lock(q,i):
    u,y,n=q.T;d2=poly(u,y,coffin(.105,.135,.66,.58,.32));kh=np.minimum(np.sqrt(u**2+(y-F(.012))**2)-F(.0110),np.maximum(np.abs(u)-F(.0046)-F(.12)*np.maximum(.010-y,0),np.maximum(y-F(.012),-y-F(.030))))
    if i==0: b=np.maximum(np.sqrt(u**2+(np.maximum(y-F(.085),0))**2),0);bg=np.sqrt((np.sqrt(u**2+np.maximum(y-F(.080),0)**2)-F(.032))**2+n**2)-F(.0085);return U(np.maximum(slab(d2,n,.020,.005),-np.maximum(kh,-n)),np.maximum(bg,F(.050)-y))+F(.0010)*fbm(q,45,3)
    return U(slab(np.abs(d2+F(.007))-F(.0045),n-F(.021),.0040,.0016),slab(np.abs(kh-F(.005))-F(.0022),n-F(.021),.0036,.0014),rivets(q,walk(coffin(.105,.135,.66,.58,.32),.05,.007),.0045,0,.025))+F(.0005)*fbm(q,60,3)
sdf('kragenschloss','maske','chest',LO-.15,LO+.15,.0013)(lambda P:lock((P-LO)@LR,0))
sdf('kragenschlossrand','grabsilber','chest',LO-.15,LO+.15,.0011)(lambda P:lock((P-LO)@LR,1))

# ---------- Brust: vergitterter Sarg, darin Rippen und eine Kerze ----------
BZ=1.905;BO=V(float(lean(BZ))+.158,0,BZ);BR=basis((1,0,.02));BV=coffin(.235,.370,.66,.46,.30)
def bq(P): return (P-BO)@BR
blo,bhi=(-.02,-.17,1.68),(.28,.17,2.13)
@sdf('brustrahmen','eisen','chest',blo,bhi,.0013)
def _(P):
    q=bq(P);u,y,n=curved(q,.20);d=poly(u,y,BV);r=slab(np.abs(d+F(.012))-F(.017),n+F(.004),.016,.004)
    st=None
    for k in(-2,-1,0,1,2):
        x=F(k*.036)+F(.002)*np.sin(y*40+k);e=np.maximum(np.sqrt((u-x)**2+n**2)-F(.0068)-F(.0012)*noise(P,30,k+3),d);st=e if st is None else np.minimum(st,e)
    for yy in(.075,-.045): st=np.minimum(st,np.maximum(slab(np.abs(y-F(yy))-F(.0085),n-F(.002),.0052,.002),d))
    return U(r,st)+F(.0008)*fbm(P,45,3)
@sdf('brustnieten','grabsilber','chest',blo,bhi,.0011)
def _(P):
    q=bq(P);u,y,n=curved(q,.20);w=np.stack([u,y,n],-1);d=poly(u,y,BV);g=[(k*.036,yy) for k in(-2,-1,0,1,2) for yy in(.075,-.045) if abs(k)<2 or yy>0]
    return U(rivets(w,walk(BV,.050,.012),.0060,0,.012),rivets(w,g,.0056,0,.007),slab(np.abs(d-F(.0015))-F(.0035),n-F(.009),.0052,.002))+F(.0004)*fbm(P,70,3)
@sdf('brustkasten','under','chest',(-.10,-.24,1.36),(.24,.24,2.26),.0032)
def _(P):
    q=bq(P);d=torso(P,-.010);return smax(np.maximum(d,-(d+F(.008))),-np.maximum(poly(q[:,0],q[:,1],coffin(.215,.35,.66,.46,.30)),-(q[:,2]+F(.10))),.006)
@sdf('rippen','bonedark','chest',(-.06,-.17,1.68),(.19,.17,2.12),.0017)
def _(P):
    d=tube(P,[(.0,0,1.68),(-.005,0,1.85),(.02,0,2.1)],[.021]*3);q=P.copy();q[:,1]=np.abs(q[:,1])
    for k in range(7):
        z=2.045-k*.052;c=float(lean(z));t=np.radians(np.linspace(175,34 if k<5 else 62,10));A=np.interp(z,ZT,AT)*.80;B=np.interp(z,ZT,BT)*.80;pts=[(c+A*np.cos(x),B*np.sin(x),z+.022-.055*np.sin((np.pi-x)*.62)) for x in t];d=np.minimum(d,tube(q,pts,.0082)-F(.0014)*noise(P,40))
    return d+F(.0004)*fbm(P,80,2)
BC=[(.120,.0,1.765,.0200,.120),(.108,.042,1.765,.0150,.070),(.112,-.038,1.765,.0135,.045)]
@sdf('brustkerze','wax','chest',(.03,-.10,1.72),(.20,.10,1.92),.0010)
def _(P): d=candles(P,BC,4);return smin(d,np.maximum(ell(P,(.112,0,1.762),(.055,.085,.014)),1.73-P[:,2]),.01)
@sdf('brustdocht','under','chest',(.05,-.07,1.77),(.18,.08,1.92),.0007)
def _(P): return wicks(P,BC)
@sdf('brustflamme','flame','chest',(.05,-.07,1.77),(.18,.08,1.99),.0009)
def _(P): return flames(P,BC[:2])
def scale_mesh():
    vs=coffin(.040,.078,.72,.44,.32)
    def fn(q): a,b=plate(q,vs,.0034,.055,.0048,.0045,.0006,.0004);return U(a,b+F(.0014),ell(q,(0,.028,.003),(.0042,.0042,.003)))
    return mesh(fn,(-.025,-.043,-.012),(.025,.043,.010),.0025*DETAIL**.2)
@part('schuppen','scale','spine')
def _(): return shingle(lambda P:torso(P,.004),np.arange(1.735,1.46,-.038),scale_mesh(),.034,8,lambda p,r:r.random()>.02,axis=lambda z:(float(lean(z)),0),seed=1,arc=(-115,115))
@part('schuppenrock','scale','skirtF')
def _(): return shingle(lambda P:torso(P,.004),np.arange(1.385,1.08,-.038),scale_mesh(),.035,10,lambda p,r:p[2]>1.115+.05*float(noise(np.array([[p[1]*9,0,0]],F),1.,3)[0]) and r.random()>.02,axis=lambda z:(float(lean(z)),0),seed=2,arc=(-115,115))
@sdf('rock','under','hips',(-.22,-.24,1.0),(.20,.24,1.48),.0032)
def _(P): d=torso(P,-.008);return np.maximum(np.maximum(d,-(d+F(.006))),1.07+.03*noise(P,20)-P[:,2])

# ---------- Schluessel: x quer, y hoch (Oese bei 0), z aussen ----------
def key(q,t,L,w=.050):
    """t: Form des Griffs. L Laenge, w Griffbreite"""
    x,y,z=q.T;r=F(.0044);h=w*.5
    def bar(d2,rr=r): return np.sqrt(d2**2+z**2)-F(rr)
    if t==0: c=-.034;d=bar(poly(x,y-F(c),coffin(w,.066,.62,.45,.32)));e=-.067                                     # Sarg
    elif t==1: d=bar(np.sqrt(x**2+(y+F(h))**2)-F(h));e=-w                                                            # Ring
    elif t==2: d=U(*[bar(np.sqrt((x-F(a))**2+(y-F(b))**2)-F(.0145),.0040) for a,b in((0,-.014),(-.0165,-.036),(.0165,-.036))]);e=-.046   # Kleeblatt
    elif t==3: d=slab(np.maximum(crown2d(x,y+F(.034),w*.56),-(np.sqrt(x**2+(y+F(.040))**2)-F(.0065))),z,.0036,.0014);d=np.minimum(d,bar(np.sqrt(x**2+(y+F(.003))**2)-F(.0085),.0030));e=-.050    # Krone
    elif t==4: k=np.abs(x)+np.abs(y+F(h*1.1));d=bar((k-F(h*1.1))*F(.7071),.0042);d=U(d,np.maximum(bar(x,.0028),k-F(h*1.1)),np.maximum(bar(y+F(h*1.1),.0028),k-F(h*1.1)));e=-w*1.1    # Raute mit Kreuz
    else: d=np.minimum(bar(np.sqrt((x/F(1.35))**2+(y+F(.017))**2)-F(.017)),0*z+9);d=np.minimum(d,bar(np.sqrt((np.abs(x)-F(.0125))**2+(y+F(.036))**2)-F(.0120),.0036));e=-.048      # Nieren
    s=np.maximum(np.sqrt(x**2+z**2)-F(.0050)-F(.0008)*np.sin(y*90),np.maximum(y-F(e+.004),-y-F(L)));d=smin(d,s,.004)
    for yy,rr,hh in((e-.006,.0098,.0036),(e-.017,.0082,.0024),(-L+.046,.0080,.0024),(-L+.002,.0066,.0040)): d=smin(d,cyl(q,(0,yy-hh,0),(0,yy+hh,0),rr,.0015),.002)
    B={0:[(.006,.004),(.021,.004)],1:[(.012,.005)],2:[(.004,.003),(.014,.003),(.024,.003)],3:[(.013,.0035),(.024,.0045)],4:[(.009,.0065)],5:[(.017,.004)]}[t];bw=.026+.004*(t%3);bh=.034
    yb=y+F(L-.006);b=np.maximum(np.maximum(-x,x-F(bw)),np.maximum(-yb,yb-F(bh)))
    for a,c in B: b=np.maximum(b,-np.maximum(np.abs(yb-F(a+.003))-F(c*.62),F(bw*(.42 if t%2 else .55))-x))
    b=np.maximum(b,-np.maximum(np.abs(x-F(bw*.36))-F(.0022),np.abs(yb-F(bh*.62))-F(.0065))) if t in(0,4) else b
    if t in(1,3): m=np.maximum(np.maximum(x,-x-F(bw*.62)),np.maximum(-yb+F(.006),yb-F(bh*.75)));m=np.maximum(m,-np.maximum(np.abs(yb-F(.016))-F(.003),x+F(.009)));b=np.minimum(b,m)
    return smin(d,slab(b,z,.0032,.0012),.002)+F(.0005)*noise(q,130,t)
KL=[.150,.165,.138,.172,.158,.145]
def keymesh(t,h=.0030,s=1.): return place(mesh(lambda q:key(q,t,KL[t]),(-.044,-KL[t]-.008,-.014),(.044,.016,.014),h*DETAIL**.35),(0,0,0),None,s)
def layout():
    """Alle Schluessel des Mantels: (Art, Metall, Ort, Drehung, Groesse)"""
    r=np.random.default_rng(12);out=[];ss=[z2s(2.085)]
    while s2z(ss[-1])>.80: ss.append(ss[-1]+(.094 if s2z(ss[-1])>1.62 else .122))
    for j,(s,kl) in enumerate([(s,0) for s in ss]+[(s+.052,1) for s in ss[:-1]]):    # kl: kleine Schluessel in der unteren Lage
        z=float(s2z(s));cape=z>1.62;p=(.060 if cape else .070)*(1.12 if kl else 1)
        for a in row(z,p,.25 if j%2 else -.25,.04):
            if r.random()<(.04 if cape else .08+.14*sstep(1.2,.6,z)): continue
            t=int(r.choice([0,0,0,1,2,3,3,4,5]));sz=(1.22 if cape else 1.50)*r.uniform(.88,1.14)*(1.22 if r.random()<.12 else 1)*(.74 if kl else 1);L=KL[t]*sz
            s0=s+r.uniform(-.014,.014);P=surf(np.array(a),s2z(s0));Q=surf(np.array(a),s2z(s0+L*.9));M,FR_=sframe(np.array(a),s2z(s0+L*.45))
            y=norm(P-Q);n=norm(FR_[:,2]-y*(FR_[:,2]@y));bul=max(0.,float((M-(P+Q)/2)@n));R=np.stack([np.cross(y,n),y,n],-1)@rot(-4.5+r.normal(0,1.5),r.normal(0,16),r.normal(0,5.5));g=sstep(.7,2.1,z);k=r.random()
            m=1 if k<.12 else 2 if k<.12+.20+.25*g else 0;out.append((t,m,P+R@V(0,.012,.016+bul-.006*kl+.006*r.random()),R,sz))
    return out
def keys(m):
    M=[keymesh(t) for t in range(6)];return join([place(M[t],o,R,s) for t,k,o,R,s in layout() if k==m])
part('schluesselE','schluesseleisen','capeA')(lambda:keys(0))
part('schluesselM','messing','capeA')(lambda:keys(1))
part('schluesselS','grabsilber','capeA')(lambda:keys(2))
def torusmesh(R,r,n,m):
    a,b=np.meshgrid(np.arange(n)*2*np.pi/n,np.arange(m)*2*np.pi/m,indexing='ij');v=np.stack([(R+r*np.cos(b))*np.cos(a),(R+r*np.cos(b))*np.sin(a),r*np.sin(b)],-1).reshape(-1,3).astype(F)
    i,j=np.meshgrid(np.arange(n),np.arange(m),indexing='ij');A=i*m+j;B=((i+1)%n)*m+j;C=((i+1)%n)*m+(j+1)%m;E=i*m+(j+1)%m;return v,np.concatenate([np.stack([A,B,C],-1).reshape(-1,3),np.stack([A,C,E],-1).reshape(-1,3)]).astype(np.int32)
def many(m,P,R,s=None):
    v,f=m;n=len(P);w=np.einsum('nij,vj->nvi',np.asarray(R,F),v)*(1 if s is None else np.asarray(s,F)[:,None,None])+np.asarray(P,F)[:,None];return w.reshape(-1,3).astype(F),(f[None]+np.arange(n)[:,None,None]*len(v)).reshape(-1,3).astype(np.int32)
@part('geflecht','geflecht','capeA')
def _():
    """Echtes Geflecht: jeder Ring ein eigenes Netz, Reihen gegenlaeufig gekippt"""
    r=np.random.default_rng(3);P=[];R=[];s=.03;j=0
    while s<z2s(.66):
        z=float(s2z(s));a=row(z,.0215,.25 if j%2 else -.25);hem=.72+.09*noise(np.stack([a*2.2,a*0,a*0],-1).astype(F),1.,5);k=(z>hem)&(r.random(len(a))>.012);a=a[k]
        if len(a): p,f=sframe(a,np.full(len(a),z));T=np.stack([rot((27 if j%2 else -27)+x,y,0) for x,y in r.normal(0,5,(len(a),2))]);P.append(p+f[:,:,2]*.004);R.append(f@T)
        s+=.0150;j+=1
    return many(torusmesh(.0132,.0024,12,5),np.concatenate(P),np.concatenate(R))
def lining(o,z0,z1,nu,nv):
    u,t=g2(nu,nv);z=z0+(z1-z0)*t;a=op(z)*(1+0*u)+(2*np.pi-2*op(z))*u;return u,t,a,z,surf(a,z,o)
@part('futter','under','capeA')
def _(): u,t,a,z,X=lining(-.010,2.255,.80,int(260/DETAIL**.5),int(220/DETAIL**.5));return sheet(X,None,.0030)

# ---------- Ketten ----------
def link(L,w,seed=0,h=None):
    def fn(q): x=np.maximum(np.abs(q[...,0])-F(L*.30),0);return torus(np.stack([x,q[...,1],q[...,2]],-1),L*.33,w)+F(w*.10)*noise(q,1/L*2.2,seed)-F(w*.12)*np.exp(-((q[...,1]-F(L*.33))**2+(q[...,0]-F(L*.05))**2)/F((w*1.0)**2))
    e=L*.68+w;return mesh(fn,(-e,-L*.34-w*1.4,-w*1.4),(e,L*.34+w*1.4,w*1.4),(h or w*.36)*DETAIL**.4)
def kette(pts,L,w,seed=0,h=None):
    M=[link(L,w,k,h) for k in range(3)];p=resample(pts,L*.98);r=np.random.default_rng(seed);out=[]
    for i in range(len(p)-1):
        t=norm(p[i+1]-p[i]);s=norm(np.cross(t,(.13,.21,.97) if abs(t[2])<.9 else (1,.1,0)));u=np.cross(t,s);a=np.radians((45 if i%2 else -45)+r.uniform(-12,12));y=s*np.cos(a)+u*np.sin(a);out.append(place(M[i%3],(p[i]+p[i+1])/2,np.stack([t,y,np.cross(t,y)],-1)))
    return join(out)
def spline(pts,n=200):
    from scipy.interpolate import CubicSpline
    p=np.asarray(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.5)];return CubicSpline(t,p)(np.linspace(0,t[-1],n)).astype(F)
# ---------- Haende und grosse Kette ----------
FS=1.42
HL=hand_frame(V(*WRL)-V(*ELL_),(.62,-.76,.10),(0,0,-1));HR=hand_frame(V(*WRR)-V(*ERR),(.30,.92,.05),(0,0,-1))
GL=V(*WRL)+HL@V(.078,0,.026)*F(FS);GR_=V(*WRR)+HR@V(.078,0,.026)*F(FS);AL,AR=HL[:,1],HR[:,1]
HKT=GR_-AR*.105+V(.012,0,-.215)                                                              # Oese des Hakens
KLW=(.058,.0088)
@part('kette','eisen','itemR')
def _():
    a=GR_-AR*.105;b=GR_+AR*.095;c=GL+AL*.10
    m=[b+V(.012,.02,-.10),b+V(.05,.06,-.42),V(.44,-.12,.50),V(.46,.05,.44),V(.46,.20,.60),c+V(.03,-.03,-.42),c+V(.01,-.01,-.10)]
    return kette(spline([HKT+V(0,0,.028),a+V(.004,0,-.10),a+V(0,0,-.022),GR_,b+V(0,0,-.020),*m,c+V(0,0,-.012),GL]),*KLW,1)
@part('kettenrolle','eisen','itemL')
def _():
    r=np.random.default_rng(4);T=norm(np.cross(AL,(0,0,1)));pts=[]
    for k in range(5):
        o=GL+AL*(-.070+.034*k);hh=.225+r.uniform(-.045,.035);ww=.105+r.uniform(-.015,.02)
        for t in np.linspace(0,2*np.pi,28,endpoint=False): s=np.sin(t/2)**1.4;pts.append(o+AL*(.034*t/6.28)+T*ww*np.sin(t)*(.35+.65*s)+V(0,0,1)*(-hh*(1-np.cos(t))))
    return kette(np.array(pts),*KLW,2)
for sd,w,hr in(('L',WRL,HL),('R',WRR,HR)):
    sdf('hand'+sd,'bone','hand'+sd,V(*w)-.20,V(*w)+.20,.0012)(lambda P,w=w,hr=hr:fist((P-V(*w))@hr,FS,.0165,.95)+F(.0004)*fbm(P,100,3))

@part('mantelborte','eisen','capeA')
def _():
    z=np.linspace(2.13,.80,90);o=np.array([op(k) for k in z]);return join([kette(surf(a,z,.014),.040,.0058,i) for i,a in enumerate((o,2*np.pi-o))])
# ---------- Haken ----------
HS_=1.18
_HP=np.array([(0,-.115),(0,-.20),(-.012,-.27),(-.030,-.335),(-.030,-.40),(.000,-.470),(.060,-.512),(.128,-.512),(.182,-.468),(.202,-.400),(.186,-.335),(.158,-.282)],F)
_HP=spline(np.c_[_HP,0*_HP[:,:1]],60)[:,:2];_HS=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_HP,axis=0),axis=1))];_HS=_HS/_HS[-1]
HW=norm((-.46,-.88,0));HRR=np.stack([HW,V(0,0,1),np.cross(HW,V(0,0,1))],-1).astype(F)
hlo,hhi=HKT+V(-.20,-.34,-.67),HKT+V(.20,.15,.06)
def hq(P): return (P-HKT)@HRR/F(HS_)
@sdf('haken','eisen','itemR',hlo,hhi,.0013)
def _(P):
    q=hq(P);x,y,z=q.T;best=np.full(len(P),9,F);T=best*0
    for i in range(len(_HP)-1):
        a=_HP[i];e=_HP[i+1]-a;t=np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e),0,1);d=np.hypot(x-a[0]-t*e[0],y-a[1]-t*e[1]);m=d<best;best=np.where(m,d,best);T=np.where(m,_HS[i]+t*(_HS[i+1]-_HS[i]),T)
    r=np.interp(T,[0,.12,.35,.60,.80,.93,1],[.018,.017,.022,.030,.024,.013,.0015]).astype(F);hz=np.interp(T,[0,.35,.60,.85,1],[.013,.015,.018,.012,.001]).astype(F)
    d=np.maximum(slab(best-r,z,hz,.0),(best-r+np.abs(z)-hz*F(.45))*F(.72));b=poly(x,y,[(.196,-.362),(.134,-.380),(.180,-.418)]);b=np.maximum(b,np.abs(z)-F(.0015)-F(.20)*np.maximum(x-F(.134),0));d=smin(d,b,.014)*F(HS_)
    n=F(.006)*np.maximum(noise(P,30,2)-F(.45),0);return d+n+F(.0011)*fbm(P,34,4,3)
@sdf('hakenkopf','grabsilber','itemR',hlo,hhi,.0011)
def _(P):
    q=hq(P);x,y,z=q.T;v=coffin(.070,.115,.62,.52,.32);d2=poly(x,y+F(.075),v);c=F(.006)*(1-np.minimum(np.abs(x)/.035,1));d=slab(d2,np.abs(z)-c,.0165,.004)
    d=np.maximum(d,-slab(np.abs(d2+F(.0085))-F(.0013),np.abs(z)-F(.018)-c,.003));k=slab(crown2d(x,y+F(.066),.019),np.abs(z)-F(.018)-c,.0030,.001);o=torus(np.stack([x,y,z],-1),.024,.0085)
    b=[slab(np.abs(y-F(yy))-F(.0065),np.maximum(np.abs(x)-F(.0205),np.abs(z)-F(.0175)),0.,.0)-F(.0015) for yy in(-.150,-.172)];return U(d,k,o,*b)*F(HS_)+F(.0006)*fbm(P,60,3)

# ---------- Arme, Handfesseln ----------
def binde(P,a,b,ra,rb,n,seed=0,slant=.35,gap=0.):
    """Binde, spiralig gewickelt: jede Lage liegt auf der vorigen, franst leicht aus"""
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);t=(b-a)/L;q=P-a;z=q@t;e=q-z[:,None]*t;rad=ln(e);u=norm(np.cross(t,(.3,1,.2)));v=np.cross(t,u);w=np.arctan2(e@v,e@u)/F(2*np.pi)
    f=z/L*n+w+F(slant)*noise(np.stack([z*9,w*2,z*0],-1).astype(F),1.2,seed);k=np.floor(f);x=f-k;rr=lerp(F(ra),F(rb),np.clip(z/L,0,1))+F(.0052)*(1-x)*sstep(0,.10,x)+F(.0022)*noise(np.stack([k*3.1,w*4,z*0],-1).astype(F),1.,seed+1)+F(.0011)*np.sin((z+w*F(.03))*420+k)
    d=np.maximum(np.abs(rad-rr+F(.0028))-F(.0032),np.maximum(-z,z-F(L))-F(.006)*noise(P,60,seed+2))
    if gap: d=np.maximum(d,F(.010)*(noise(np.stack([k*2.3,w*3.2,z*0],-1).astype(F),1.,seed+3)-F(1-gap)))
    return d*F(.72)
def shackle(P,e,w,i):
    n=norm(V(*w)-V(*e));o=V(*w)-n*.055;R=basis(norm(V(.3,-1 if w[1]<0 else 1,.35)-n*(V(.3,-1 if w[1]<0 else 1,.35)@n)),n);q=(P-o)@R;x,y,z=q.T;r=np.sqrt(x*x+z*z);s=np.minimum(np.abs(y),.05)
    if i==0:
        d=slab(np.abs(r-F(.0445))-F(.0065),y,.031,.003);d=np.minimum(d,slab(np.abs(r-F(.0475))-F(.0055),np.abs(y)-F(.026),.0055,.002));b=box(q,(.0,0,.056),(.024,.026,.016),.004);b=np.maximum(b,-np.maximum(np.minimum(np.sqrt(x*x+(y-F(.005))**2)-F(.0060),np.maximum(np.abs(x)-F(.0026),np.abs(y+F(.006))-F(.010))),F(.064)-z))
        h=np.maximum(np.sqrt(x*x+(z+F(.054))**2)-F(.0085),np.abs(y)-F(.033));return U(d,b,h)+F(.0009)*fbm(P,45,3)
    v=U(*[ell(q,(F(.052)*np.cos(a),yy,F(.052)*np.sin(a)),(.005,.005,.005)) for a in np.radians((20,-20,160,200)) for yy in(-.012,.012)]);return np.minimum(v,torus(np.stack([x,z+F(.070),y],-1)[:,[0,1,2]],.013,.0045))
for sd,s,e,w in(('L',SHL,ELL_,WRL),('R',SHR,ERR,WRR)):
    lo=np.minimum(np.minimum(s,e),w)-.09;hi=np.maximum(np.maximum(s,e),w)+.09;l2=np.minimum(e,w)-.09;h2=np.maximum(e,w)+.09
    sdf('armknochen'+sd,'bone','arm'+sd,lo,hi,.0017)(lambda P,s=s,e=e,w=w:arm_bones(P,s,e,w)-F(.0022))
    sdf('armwickel'+sd,'shroud','fore'+sd,lo,hi,.0016)(lambda P,s=s,e=e,w=w:U(binde(P,lerp(V(*s),V(*e),.30),lerp(V(*s),V(*e),.93),.0225,.0215,11,1),binde(P,lerp(V(*e),V(*w),.06),lerp(V(*e),V(*w),.74),.0300,.0265,11,2))+F(.0014)*fbm(P,55,3))
    sdf('fessel'+sd,'maske','fore'+sd,l2,h2,.0013)(lambda P,e=e,w=w:shackle(P,e,w,0))
    sdf('fesselniete'+sd,'grabsilber','fore'+sd,l2,h2,.0011)(lambda P,e=e,w=w:shackle(P,e,w,1))
def shpt(e,w): n=norm(V(*w)-V(*e));k=V(.3,-1 if w[1]<0 else 1,.35);return V(*w)-n*.055-norm(k-n*(k@n))*.080
@part('fesselkette','eisen','foreL')
def _(): return join([kette(np.stack([p+V(0,0,-.006),p+V(.004,.0,-.10),p+V(.008,.004,-z)]),.030,.0044,i) for i,(p,z) in enumerate(((shpt(ELL_,WRL),.20),(shpt(ERR,WRR),.24)))])

# ---------- Guertel und Schluesselring ----------
@sdf('guertel','leather','hips',(-.18,-.22,1.34),(.18,.22,1.50),.0016)
def _(P):
    z=P[:,2]-1.425-.03*P[:,1];d=torso(P,.021);return slab(np.maximum(np.abs(z)-F(.030),np.abs(d)-F(.0050)),0*z,.0,0)-F(.0015)+F(.0015)*sstep(.004,.0,np.abs(np.abs(z)-F(.022)))+F(.0014)*fbm(P,50,3)
GS=V(float(lean(1.425))+float(np.interp(1.425,ZT,AT))+.030,0,1.425);GB=basis((1,0,.0))
@sdf('schnalle','grabsilber','hips',(.08,-.09,1.33),(.19,.09,1.53),.0010)
def _(P):
    q=(P-GS)@GB;a,b=plate(q,coffin(.110,.150,.6,.5,.3),.007,.15,.012,.006,.0008,.0008);u,y,n=curved(q,.15);k=np.minimum(np.sqrt(u**2+(y-F(.014))**2)-F(.0105),np.maximum(np.abs(u)-F(.0045)-F(.10)*np.maximum(.012-y,0),np.maximum(y-F(.014),-y-F(.034))))
    return U(np.maximum(a,-k),b,slab(np.abs(k-F(.004))-F(.0018),n-F(.008),.004,.0014))+F(.0005)*fbm(P,60,3)
RO=V(.195,-.105,1.300);RR=basis(norm((.86,-.50,.10)))
@sdf('ring','eisen','hips',RO-.13,RO+.15,.0011)
def _(P): q=(P-RO)@RR;d=torus(q,.092,.0072)+F(.0006)*fbm(P,60,3);return U(d,tube(P,[RO+RR@V(0,.092,0),RO+V(-.03,.01,.118),RO+V(-.055,.012,.128)],[.0075,.0085,.011],.004))
@part('ringschluessel','grabsilber','hips')
def _(): return ringkeys((0,2,4,6))
@part('ringschluessel2','messing','hips')
def _(): return ringkeys((1,5))
@part('ringschluessel3','schluesseleisen','hips')
def _(): return ringkeys((3,7))
def ringkeys(sel):
    out=[];r=np.random.default_rng(8)
    for i in range(8):
        a=np.radians(-90+(i-3.5)*17);p=RO+RR@(V(np.cos(a),np.sin(a),0)*F(.092));t=(3,0,4,1,3,2,0,5)[i];R=RR@rot(-4+r.normal(0,3),35*(1 if i%2 else -1)+r.normal(0,10),np.degrees(a+np.pi/2)*.55)
        if i in sel: out.append(place(keymesh(t,.0018,1.0),p+R@V(0,.008,0)*F(1.45)+RR[:,2]*(.006*(i%3-1)),R,(1.45,1.25,1.5,1.3,1.6,1.4,1.3,1.5)[i]))
    return join(out)

# ---------- Beine ----------
@sdf('beinknochen','bonedark','thighL',(-.10,.02,.05),(.15,.24,1.42),.0020)
def _(P):
    d=longbone(P,HIP,KN,.0205,2.1,2.0);a=V(*KN)-V(0,0,.035);b=V(*AN);return U(d,longbone(P,a+V(.006,-.008,0),b+V(.004,-.010,.01),.0175,2.1,1.7),longbone(P,a+V(-.020,.024,-.01),b+V(-.014,.024,.005),.0090,1.6,1.7),ell(P,V(*KN)+V(.040,0,0),(.016,.026,.030)))
_gz=norm(np.cross(np.cross(V(*KN)-V(*AN),(1,.18,0)),V(*KN)-V(*AN)));GG=basis(_gz,V(*KN)-V(*AN));GOO=lerp(V(*AN),V(*KN),.50)+_gz*.052
def legpl(P,i):
    q=(P-GOO)@GG;vs=coffin(.128,.500,.70,.50,.20);a=plate(q,vs,.0065,.052,.012,.018,.0024,.0035,41,.016)[i];k=(P-V(*KN)-V(.060,.012,.0))@basis((1,.18,.15));vk=coffin(.128,.200,.62,.50,.34);b=plate(k,vk,.007,.064,.013,.022,.002,.002,42)[i]
    if i: a=U(a,rivets(q,walk(vs,.08,.006),.0050,.060,.007))
    return np.minimum(a,b)
sdf('beinschiene','eisen','shinL',(-.05,.02,.12),(.18,.27,.90),.0016)(lambda P:legpl(P,0))
sdf('beinrand','grabsilber','shinL',(-.05,.02,.12),(.18,.27,.90),.0014)(lambda P:legpl(P,1))
@sdf('beinwickel','shroud','shinL',(-.12,.05,.10),(.15,.27,1.03),.0019)
def _(P): a,b=V(*KN)+V(-.004,.006,-.03),V(*AN)+V(-.004,.006,.01);return U(binde(P,lerp(a,b,.05),lerp(a,b,.45),.038,.036,8,4),binde(P,lerp(a,b,.55),lerp(a,b,.98),.036,.040,9,6),binde(P,V(*KN)+V(0,-.004,.05),V(*KN)+V(-.013,-.006,.26),.034,.031,9,9))+F(.0014)*fbm(P,55,3)
BS=1.22
sdf('fuss','eisen','footL',(-.16,.02,-.005),(.30,.34,.21),.0017)(lambda P:boot(P*F(1),AN,BS))
@sdf('fussrand','grabsilber','footL',(-.16,.02,-.005),(.30,.34,.21),.0015)
def _(P): q=(P-V(AN[0]-.005,AN[1],0))@FR/F(BS);return U(slab(np.abs(q[:,2]*F(BS)-F(.016))-F(.008),boot(P,AN,BS),.0040,.0015),slab(np.abs(q[:,2]-F(.108)-F(.1)*q[:,0])-F(.007),(np.sqrt(((q[:,0]+.018)/1.25)**2+q[:,1]**2)-F(.047)),.0045,.002)*F(BS))

# ---------- Schulterplatten in Sargform ----------
def pauldron(k):
    x,y,z,up,w,h=((.050,.318,2.195,52,.285,.345),(.030,.432,2.050,20,.245,.200))[k];up=np.radians(up);n=np.array((0,np.cos(up),np.sin(up)));return V(x,y,z),basis(n,(0,-n[2],n[1])),coffin(w,h,.62 if k==0 else .92,.72 if k==0 else .66,.36 if k==0 else .45),(.170,.150)[k]
def pl(P,k,i): o,R,vs,c=pauldron(k);return plate((P-o)@R,vs,.0080,c,.017,.014 if k==0 else .008,.0028,.0036,k+7)[i]
plo,phi=(-.15,.12,1.90),(.24,.53,2.40)
sdf('schulter','eisen','clav',plo,phi,.0014)(lambda P:U(pl(P,0,0),pl(P,1,0)))
@sdf('schulterrand','grabsilber','clav',plo,phi,.0012)
def _(P):
    o,R,vs,c=pauldron(0);q=(P-o)@R;u,y,n=curved(q,c);n=n-F(.014)*(1-np.minimum(np.abs(u)/.1425,1));w=np.stack([u,y,n],-1);o1,R1,v1,c1=pauldron(1);q1=(P-o1)@R1
    return U(pl(P,0,1),pl(P,1,1),rivets(w,walk(vs,.055,.008),.0058,0,.007),rivets(q1,walk(v1,.060,.008),.0052,c1,.008),slab(crown2d(u,y-F(.040),.046),n-F(.004),.0060,.0025),slab(lid2d(u,y-F(.010),.165,.235,.0036),n-F(.004),.0046,.0016),slab(np.maximum(np.abs(u)-F(.0045),np.abs(y+F(.045))-F(.040)),n-F(.004),.0046,.0016))
def on_p(lx,ly,r,h):
    o,R_,vs,c=pauldron(0);a=lx/c;q=o+R_@V((c+.007)*np.sin(a),ly,(c+.007)*np.cos(a)-c);return (*[float(k) for k in q],r,h)
CD=[on_p(-.070,-.015,.0200,.105),on_p(-.028,.010,.0160,.070),on_p(-.092,.035,.0170,.050),on_p(-.040,-.055,.0135,.036),on_p(.018,-.030,.0155,.046)]
@sdf('kerzen','wax','clavL',(-.14,.12,2.06),(.24,.50,2.46),.0010)
def _(P):
    d=candles(P,CD,3);u=pl(P,0,0);c=V(*CD[1][:3]);pool=np.maximum(u-F(.007)-F(.004)*noise(P,40,2),ell(P,c,(.105,.075,.070))+F(.010)*noise(P,45,8));return smin(d,pool,.008)
sdf('docht','under','clavL',(-.14,.12,2.06),(.24,.50,2.46),.0007)(lambda P:wicks(P,CD))
sdf('flamme','flame','clavL',(-.14,.12,2.06),(.24,.50,2.50),.0009)(lambda P:flames(P,[CD[0],CD[1],CD[4]]))
# ---------- Halsfessel, Brustketten, Siegel ----------
@sdf('halseisen','maske','chest',(.0,-.16,2.08),(.38,.16,2.34),.0013)
def _(P):
    q=(P-V(.195,0,2.205))@rot(0,16,0);x,y,z=q.T;r=np.sqrt((x/1.05)**2+y*y);d=slab(np.abs(r-F(.112))-F(.0065),z,.026,.003);d=U(d,slab(np.abs(r-F(.114))-F(.0070),np.abs(z)-F(.022),.0050,.002))
    return U(d,*[ell(q,(1.05*.119*np.cos(a),.119*np.sin(a),0),(.007,.007,.007)) for a in np.radians((-75,-50,-25,25,50,75))],torus(np.stack([y,z+F(.030),x-F(.128)],-1),.019,.0055))+F(.0009)*fbm(P,45,3)
@part('brustketten','eisen','chest')
def _():
    o=[]
    for k,s in enumerate((-1,1)):
        c=BO+BR@V(s*.072,.165,.012);o.append(kette(sag(c,(.170,s*.235,2.165),.030),.036,.0050,k));o.append(kette(sag(BO+BR@V(s*.112,.065,.004),(.10,s*.262,1.93),.050),.036,.0050,k+4))
    return join(o)
# ---------- Tuch ----------
def body_col(o=.022,kind='bein'):
    def fn(P):
        q=P.copy();q[:,1]=np.abs(q[:,1])
        if kind=='bein': d=np.maximum(torso(P,o),1.08-P[:,2]);return smin(d,U(cap(q,HIP,KN,.080,.082),cap(q,KN,AN,.088,.085)),.05)
        d=mbody(P,o);d=np.minimum(d,np.maximum(torso(P,o+.02),1.6-P[:,2]));return np.minimum(d,ell(P,(.195,0,2.22),(.095,.140,.10)))
    return baked(fn,(-.60,-.60,-.05),(.60,.60,2.75),.012)
def tab(s,L,wd,seed,wind,z0=1.412,**k):
    u,t=g2(36,84);a=(u-.5)*2;z=z0-L*t;y=a*(wd+.02*t);ax=np.interp(z,ZT,AT)+.030;bx=np.interp(z,ZT,BT)+.030;x=lean(z)+s*(ax*np.sqrt(np.clip(1-(y/bx)**2,.05,1))+.008+.010*np.cos(a*8+seed)*t)
    return cloth(np.stack([x,y,z],-1).astype(F),(t<.02).astype(F),body_col(.020),4,seed,wind=wind,bot=.24,side=.10,**{'holes':.50,**k})
part('schurz','cloth','skirtF')(lambda:tab(1,1.08,.098,21,(1.3,0,0)))
part('schurzH','shroud','skirtB')(lambda:tab(-1,1.02,.13,31,(-.5,0,0)))
@part('mantelsaum','cloth','capeB')
def _():
    """Tuch unter den Schluesseln, haengt unten frei und zerfetzt heraus"""
    u,t,a,z,X=lining(-.020,1.05,.12,96,60);X=X+(X-surf(a,z,-.12))*(.45*sstep(.35,1,t)*np.sin(a*17+2*np.sin(a*3)))[...,None];Z=finish(drape(X,(1-sstep(.25,.50,t)).astype(F),body_col(.018),wind=(-1.6,.5,0),seed=5,steps=200,bendk=.2),5,5)
    U_,T=g2(*Z.shape[:2]);q=np.stack([U_*3,T*0,T*0],-1).astype(F);f=U_*19+1.1*noise(q,3.,7)+.10*noise(np.stack([U_*8,T*7,T*0],-1).astype(F),2.,3);k=np.floor(f);x=np.abs(f-k-.5)*2;kk=noise(np.stack([k*3.7,k*0,k*0],-1).astype(F),1.,9)
    L=.74+.26*kk-.10*np.abs(U_-.5)*2;m=x<1.02-sstep(.50,1.,T/L)*.98-.04*np.abs(noise(np.stack([U_*90,T*60,T*0],-1).astype(F),1.,4));m|=T<.36;h=np.stack([U_*14,T*7,T*0],-1).astype(F)
    return sheet(Z,m&(T<L)&~((fbm(h,.8,3,4)>.50)&(T>.45)),.0032)
def stola(s,seed):
    u,t=g2(34,70);z=2.150-.66*t;y=s*(.208+(u-.5)*(.070+.050*t)-.012*np.sin(t*3.1));bx=np.interp(z,ZT,BT)+.055;ax=np.interp(z,ZT,AT)+.034
    x=lean(z)+ax*np.sqrt(np.clip(1-(y/bx)**2,.10,1))+.014+(.006+.012*t)*np.cos(u*22+seed);return cloth(np.stack([x,y,z],-1).astype(F),(t<.02).astype(F),body_col(.022),4,seed,wind=(.6,s*.3,0),bot=.34,side=.10,holes=.48)
@part('rueckentuch','cloth','capeB')
def _():
    u,t=g2(44,96);z=2.115-1.22*t;a=np.pi+(u-.5)*(.66+.42*t)+.05*np.sin(t*4);X=surf(a,z,.098)+0;X[...,0]-=.017*np.cos(u*31+1.5*np.sin(u*7)+t)*(.55+.45*t)
    return cloth(X,(t<.02).astype(F),baked(lambda P:mbody(P,.072),(-.60,-.60,.5),(.60,.60,2.75),.012),4,77,wind=(-.7,.6,0),bot=.42,side=.16,holes=.46)
SG=[(kp(.325,-.075,.014),basis(KR_@V(np.sin(.325/KRR),0,np.cos(.325/KRR))),.030,.24),(kp(-.330,.060,.014),basis(KR_@V(np.sin(-.330/KRR),0,np.cos(.330/KRR))),.034,.30)]
for _y,_r,_l in((.118,.028,.22),(-.150,.024,.17)):
    _x=float(lean(1.425))+(float(np.interp(1.425,ZT,AT))+.034)*np.sqrt(1-(_y/(float(np.interp(1.425,ZT,BT))+.034))**2);SG.append((V(_x,_y,1.425),basis((1,_y*5,.0)),_r,_l))
part('siegel','seal','chest')(lambda:join([place(mesh(lambda q:seal(q,rr,i),(-.05,-.05,-.008),(.05,.05,.012),.0011*DETAIL),o+R[:,2]*.004,R) for i,(o,R,rr,l) in enumerate(SG)]))
part('pergament','parch','chest')(lambda:join([place(strip_paper(rr*1.05,l*(1-.2*k),i+k*3,int(90/DETAIL**.5)),o+R@V((k-.5)*rr*.8,0,-.001+.002*k),R@rot(-2,0,(k-.5)*13)) for i,(o,R,rr,l) in enumerate(SG) for k in(0,1)]))
part('stolaL','cloth','chest')(lambda:stola(1,51))
part('stolaR','cloth','chest')(lambda:stola(-1,62))
@part('halstuch','cloth','chest')
def _():
    n=150;u,t=g2(n,38);a=u*2*np.pi-np.pi;c=np.cos(a);k=sstep(-.3,.6,c);r=.112+.028*k+t*(.130*(1-k)+.190*k+.14*np.abs(np.sin(a)));X=np.stack([.165+r*c*.95,r*np.sin(a)*1.10,2.330-.02*t+.012*np.sin(a*13)*t],-1).astype(F);X[-1]=X[0]
    Z=finish(drape(X,(t<.04).astype(F),body_col(.040,'hals'),closed=True,seed=41,steps=200),4,4);U_,T=g2(*Z.shape[:2]);q=np.stack([np.cos(U_*2*np.pi)*3,np.sin(U_*2*np.pi)*3,T*0],-1).astype(F)
    return sheet(Z,T<.97-.32*(.5+.5*noise(q,1.2,7)+.3*noise(q,5,8)).clip(0,1),.0032)
def parts(only=None):
    r=fig.build(only=only);out=[]
    for n,m,b,g in r:
        if b=='clav': out+=[(n,m,'clavL',g),(n+'_R',m,'clavR',mirror(g))]
        elif b in('thighL','shinL','footL'): out+=[(n,m,b,g),(n+'_R',m,b.replace('L','R'),mirror(g))]
        else: out.append((n,m,b,g))
    return out
CLOSE={'kopf':dict(target=(.14,0,2.36),span=.95,az=-28,el=5),'brust':dict(target=(.05,0,1.85),span=1.05,az=-30,el=6),'mantel':dict(target=(-.05,-.1,1.7),span=1.1,az=-130,el=10),'haken':dict(target=(.28,-.52,.95),span=.95,az=-40,el=6),'rolle':dict(target=(.35,.35,1.25),span=.8,az=-20,el=8),'guertelnah':dict(target=(.12,-.05,1.3),span=.7,az=-30,el=6),'fuss':dict(target=(0,0,.4),span=1.0,az=-30,el=10)}
_f=lambda v:tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',(-.015,0,1.40)),'spine':('hips',(-.01,0,1.52)),'chest':('spine',(.03,0,1.80)),'head':('chest',(.19,0,2.25)),
 'clavL':('chest',(.05,.20,2.16)),'clavR':('chest',(.05,-.20,2.16)),'capeA':('chest',(-.08,0,2.05)),'capeB':('capeA',(-.27,0,1.00)),'skirtF':('hips',(.13,0,1.40)),'skirtB':('hips',(-.15,0,1.40)),
 'armL':('chest',SHL),'foreL':('armL',ELL_),'handL':('foreL',WRL),'itemL':('handL',_f(GL)),'armR':('chest',SHR),'foreR':('armR',ERR),'handR':('foreR',WRR),'itemR':('handR',_f(GR_)),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',(HIP[0],-HIP[1],HIP[2])),'shinR':('thighR',(KN[0],-KN[1],KN[2])),'footR':('shinR',(AN[0],-AN[1],AN[2]))}
