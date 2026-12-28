"""UN_GraveGuard, Grabwaechter, genau nach bilder/v2/untote-modellblatt.jpg gemessen (460,5 Bildpunkte je Meter, Mitte x = 332, Boden y = 935)."""
from untot import *
H=1.9
MATS={'schuppe':dict(a='#4A4B4F',b='#26272B',rough=.45,metal=.85,f=9,bump=.3,bf=120,edge='#A9ABAE',ew=.95,dirt='#0F0D0B',dw=.95,rust=.3,rnd=.45),
 'blech':dict(a='#85878A',b='#4C4E52',rough=.42,metal=.9,f=13,bump=.4,bf=70,edge='#DADBDA',ew=.95,dirt='#191512',dw=.95,rust=.25),
 'sarg':dict(a='#5A5A59',b='#323231',rough=.52,metal=.6,f=9,bump=.7,bf=60,edge='#B9B8B4',ew=1.,dirt='#0F0D0B',dw=.95,rust=.1),
 'grabtuch':dict(a='#4C423F',b='#262022',rough=.92,metal=0,f=6,bump=.45,bf=420,edge='#8A7D70',ew=.45,dirt='#120F0D',dw=.75,sheen=.2,stain=.8),
 'hose':dict(a='#6B5D4B',b='#3C3229',rough=.9,metal=0,f=8,bump=.45,bf=380,edge='#94836B',ew=.4,dirt='#17120E',dw=.8,sheen=.2,stain=.6),
 'altknochen':dict(a='#9A8D75',b='#5E5342',rough=.62,metal=0,f=16,bump=.6,bf=150,edge='#C9BDA3',ew=.5,dirt='#1C150F',dw=.95),
 'purpur':dict(a='#5B3A72',b='#33213F',stain=.7,rough=.9,metal=0,f=7,bump=.4,bf=420,edge='#8A6A9E',ew=.35,dirt='#140D18',dw=.75,sheen=.3,team=1),
 'splitter':dict(a='#857868',b='#4A4037',rough=.85,metal=0,f=10,bump=.8,bf=90,edge='#C2B49C',ew=.9,dirt='#17120E',dw=.95),
 'altleder':dict(a='#40372F',b='#1E1915',rough=.62,metal=0,f=17,bump=.7,bf=150,edge='#8D7862',ew=.8,dirt='#0D0A08',dw=.95,stain=.5)}
fig=Fig('GraveGuard');sdf=fig.sdf;part=fig.part
HO=(.058,0,1.738)
SH,EL_,WR=(-.005,.205,1.475),(-.030,.287,1.245),(.030,.350,1.000)
SR,ER,WRr=(-.005,-.205,1.475),(-.040,-.296,1.232),(.015,-.402,.945)
HIP,KN,AN=(0,.098,.97),(.030,.205,.535),(-.020,.262,.095)
ZT=[.50,.66,.80,.96,1.08,1.17,1.28,1.40,1.48,1.54,1.59]
AT=[.225,.205,.185,.155,.132,.118,.132,.150,.138,.095,.070];BT=[.275,.255,.225,.185,.162,.150,.168,.186,.190,.125,.075]
torso=profil(ZT,AT,BT,.006)
def sleeve(P,s,e,o=0.):
    s,e=V(*s),V(*e);a=s+V(0,0,.01);b=lerp(s,e,.93);return cap(P,a,b,.068+o,.062+o)
def rumpf(P,o=0.):
    q=P.copy();q[:,1]=np.abs(q[:,1]);return smin(np.maximum(torso(P,o),1.0-P[:,2]),sleeve(q,SH,EL_,o),.035)

# ---------- Kopf ----------
HO=(.024,0,1.760);KS=.0112;KD=V(1.05,1.10,1.0)   # breiter, schwerer Schaedel, nach bilder/v4/untote/entwuerfe/grabwaechter-kopf-a.png; Masse in Schaedel-cm
def kopfcm(P): return ((P-V(*HO))/F(KS)/KD).astype(F)
def _oben(p):
    """Oberschaedel nach dem Blatt vermessen (Seitenansicht 11,16 Bildpunkte je cm, Null in Hoehe des unteren Augenrands)"""
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=ell(p,(-2.3,0,3.1),(8.45,6.55,7.1));d=smin(d,ell(p,(3.6,0,3.9),(5.3,5.3,5.2)),1.8)                       # Hirnschale, Stirn
    d=smax(d,-ell(q,(3.9,8.5,1.8),(3.4,2.2,3.6)),1.3)                                                         # Schlaefengrube
    d=smin(d,ell(p,(4.9,0,-3.0),(4.3,3.7,3.7)),1.3)                                                           # Oberkiefer als Masse
    d=smin(d,ell(q,(-.2,3.4,-2.4),(4.2,2.2,2.4)),1.2);d=smin(d,ell(p,(-4.2,0,-2.4),(4.2,4.2,2.4)),1.5)        # Schaedelbasis, Hinterhaupt
    d=smin(d,ell(q,(5.6,3.6,-.2),(2.6,2.6,3.4)),1.2)   # Augenrahmen als Masse
    d=smin(d,tube(q,[(8.5,.5,1.9),(8.45,2.4,2.4),(7.2,4.5,3.1),(5.3,5.7,2.1),(4.7,5.9,-.4)],[1.0,1.15,1.05,.80,.75],.6),.8)   # zornige Brauen: innen tief, aussen hoch
    d=smin(d,tube(q,[(7.7,2.9,-2.4),(6.9,4.7,-2.4),(4.6,6.2,-2.2),(1.0,6.6,-1.7),(-1.6,6.1,-1.3)],[1.15,1.20,.80,.62,.75],.7),1.1)  # Jochbogen
    d=smin(d,tube(p,[(8.5,0,1.9),(8.75,0,.6),(9.25,0,-.5)],[.95,.85,.55],.4),.6);d=smin(d,ell(q,(-2.4,5.5,-3.2),(1.3,1.1,2.0)),.9)       # Nasenbein, Warzenfortsatz
    d=smax(d,-ell(q,(9.3,3.3,-.05),(4.5,2.4,1.80),rot(0,0,12)@rot(22,0,0)),.45);d=smax(d,-ell(q,(6.0,2.7,-.1),(2.6,1.3,1.2)),.6);d=smax(d,-ell(q,(8.0,5.2,-.10),(2.75,3.5,1.85)),.45)     # Augenhoehlen, sehr tief
    d=smax(d,-U(ell(q,(9.4,.78,-2.6),(3.4,.80,1.25),rot(-16,0,0)),ell(p,(9.7,0,-1.35),(3.2,.72,1.25))),.28);d=smin(d,tube(p,[(6.9,0,-1.4),(7.6,0,-3.4)],[.14,.24],.2),.25)
    return smax(d,-ell(q,(6.5,4.6,-4.6),(1.9,1.15,1.35)),.8)                                                   # Wangengrube, nicht durchgehend
ZX,ZR,ZQ=3.75,6.05,.60      # Zahnbogen: Mitte, Radius, Breite zu Tiefe
def _zahn(p,u,weg):
    r=np.random.default_rng(7+u);o=[]
    for s in(-1,1):
        for k in range(7):
            l=r.uniform(.9,1.08);nk=r.normal(0,3)
            if (s,k) in weg: continue
            a=(k+.5)*(.235 if u==0 else .225);R=ZR if u==0 else ZR-.35;tx=ZX+R*np.cos(a);ty=s*R*ZQ*np.sin(a);w=(.70,.60,.60,.62,.72,.74,.70)[k]*(1 if u==0 else .92);h=(.95,.88,1.05,.88,.84,.80,.78)[k]*l
            q=(p-V(tx,ty,(-5.75+(1.05-h)) if u==0 else (-7.30-(1.0-h)*.6)))@rot(nk,0,np.degrees(np.arctan2(ty/ZQ**2,tx-ZX)));q=q.astype(F);v=np.abs(q)-V(w*.46,w*.52-.06,h-.28).astype(F)
            o.append(np.sqrt((np.maximum(v,0)**2).sum(1))+np.minimum(v.max(1),0)-F(.24))
    return SU(.03,*o)
@sdf('rachen','under','head',(-.05,-.06,1.64),(.14,.06,1.79),.0016)
def _(P): p=kopfcm(P);q=p.copy();q[:,1]=np.abs(q[:,1]);return U(ell(p,(4.2,0,-6.4),(4.3,3.0,3.0)),np.maximum(ell(q,(6.4,2.7,-.1),(2.5,2.3,1.5)),_oben(p)-F(.16)))*F(KS)   # Rachen, dunkler Grund der Augenhoehlen
def rohkopf(p): return smin(_oben(p),_bogen(p,-4.55),.5)
def _bogen(p,z0):   # Zahnfach mit Wurzelwuelsten
    a=np.arctan2(p[:,1]/F(ZQ),p[:,0]-F(ZX));r=np.sqrt((p[:,0]-F(ZX))**2+(p[:,1]/F(ZQ))**2);w=F(.16)*np.cos(a*2*np.pi/.235+np.pi);d=np.sqrt(np.maximum(np.abs(r-F(ZR)+F(.55))-F(.55)-w,0)**2+np.maximum(np.abs(p[:,2]-F(z0))-F(.55),0)**2)-F(.42);return np.maximum(d*F(.75),F(ZX-1.2)-p[:,0])
def _unterkiefer(p):
    q=p.copy();q[:,1]=np.abs(q[:,1])
    d=tube(q,[(-.1,5.9,-2.2),(.3,6.05,-5.0),(.9,5.95,-7.6),(3.2,5.0,-9.2),(6.6,3.1,-10.0),(8.3,1.2,-10.2),(8.6,0,-10.2)],[.75,1.05,1.45,1.30,1.30,1.35,1.35],.9)
    d=smin(d,tube(q,[(1.5,5.7,-3.0),(1.6,5.6,-6.0),(3.2,4.7,-7.9)],[.55,.95,1.0],.6),1.0);d=smin(d,_bogen(p,-8.75),.9);d=smin(d,ell(q,(8.9,1.0,-10.5),(1.05,1.5,.95)),.9)
    return smax(d,-ell(q,(10.2,0,-9.35),(1.0,2.0,.45)),.4)
def _rauh(p,d): return (d+F(.08)*fbm(p,1.3,3,2)+F(.03)*noise(p,5.,6))*F(KS)
@sdf('schaedel','altknochen','head',(-.14,-.115,1.635),(.16,.115,1.905),.00085)
def _(P):
    p=kopfcm(P);d=rohkopf(p);x,y,z=p.T
    # Schwerthieb: von der Nasenwurzel schraeg ueber die linke Braue und den Scheitel, dazu ein ausgebrochenes Stueck
    lin_=y-F(1.2)-F(.42)*np.clip(z-2.4,0,7.6)+F(.20)*noise(p,.8,3)+F(.08)*noise(p,2.6,4);tief=-(d+F(1.5));br=F(.16)+F(.14)*np.clip(z-3,0,4)/4;d=smax(d,-np.maximum(np.maximum(np.abs(lin_)-br,tief),np.maximum(2.2-z,-(x+4.5))),.10)
    d=smax(d,-np.maximum(np.maximum(np.abs(x-3.6)+np.abs(y-4.3)*.9-F(1.25)+F(.3)*noise(p,1.5,8),5.0-z),-(d+F(1.7))),.10)
    o=np.stack([x+F(.35)*noise(p,1.2,6),p[:,1]+F(.35)*noise(p,1.2,7),0*x],-1).astype(F)                      # Pfeilnaht und Kranznaht
    e=U(tube(o,[(7,.2,0),(3,-.1,0),(-2,.2,0),(-7,0,0)],[.10]*4),tube(o,[(.6,0,0),(.0,3,0),(1.6,6.4,0)],[.11]*3),tube(o,[(.6,0,0),(.2,-3,0),(1.6,-6.4,0)],[.11]*3));d=np.where(z>3.5,smax(d,-np.maximum(e,-(d+F(.30))),.08),d)
    n_=noise(p,.42,21);d=d+F(.10)*np.exp(-(n_/F(.045))**2)*(z>.5)
    d=smin(d,_zahn(p,0,{(1,1)}),.06);return _rauh(p,d)
@sdf('kiefer','altknochen','jaw',(-.05,-.095,1.60),(.16,.095,1.755),.00085)
def _(P):
    p=kopfcm(P);d=smin(_unterkiefer(p),_zahn(p,1,{(-1,3)}),.06);return _rauh(p,d)
def _platte(az):   # untere Kante der Wachsplatte als Hoehenwinkel: breit ueber die rechte Schlaefe, ungleich
    u=(az+F(1.62))/F(1.18);return F(.30)+F(.95)*np.abs(u)**2.6+F(.10)*np.sin(az*F(5.3)+1.)+F(.07)*np.sin(az*F(11.7)+.4)
def wachskopf():
    C=V(-1.,0,3.6);bah=[]
    def auf(dirs):
        dirs=dirs/np.linalg.norm(dirs,axis=1,keepdims=True);t=np.full(len(dirs),16.,F)
        for _ in range(40): t=t-np.clip(rohkopf((C+dirs*t[:,None]).astype(F)),-.5,1.)*F(.8)
        return C+dirs*t[:,None]
    for az,ln,w in((-2.42,.10,.30),(-2.10,.26,.42),(-1.86,.07,.30),(-1.55,.34,.50),(-1.36,.12,.34),(-1.05,.20,.40),(-.82,.05,.26)):   # kurze, ungleiche Tropfen an der Kante
        e0=float(_platte(np.array([az],F))[0])+.12;e=np.linspace(e0,e0-.12-ln,8);D=np.stack([np.cos(az)*np.cos(e),np.sin(az)*np.cos(e),np.sin(e)],-1);pts=auf(D.astype(F));n=pts-C;n=n/np.linalg.norm(n,axis=1,keepdims=True);bah.append((pts+n*.12,np.linspace(1.15,.85,8)*w))
    t0=V(1.2,-2.6,6.6);return auf((t0/np.linalg.norm(t0))[None].astype(F))[0],bah
WK=None
def _wk():
    global WK
    WK=WK or wachskopf();return WK
@sdf('kerzenwachs','wax','head',(-.14,-.125,1.64),(.14,.09,1.965),.00085)
def _(P):
    p=kopfcm(P);T,bah=_wk();T=V(*T);k=rohkopf(p);c=p-V(-1.,0,3.6).astype(F);az=np.arctan2(c[:,1],c[:,0]);az=np.where(az>1.5,az-F(2*np.pi),az);el=np.arctan2(c[:,2],np.sqrt(c[:,0]**2+c[:,1]**2))
    d=smax(k-F(.34)-F(.14)*noise(p,.8,5),(_platte(az)-el)*F(6.)*np.clip(np.cos(el),.15,1),.45);d=smin(d,ell(p,T+V(0,0,-.1),(2.6,2.4,.8)),.6)
    for pts,rad in bah: d=smin(d,tube(p,[tuple(v) for v in pts],list(rad),.3),.5);d=smin(d,ell(p,tuple(pts[-1]),(rad[-1]*1.2,)*2+(rad[-1]*1.5,)),.35)
    q=p-T;rr=np.sqrt(q[:,0]**2+q[:,1]**2);a=np.arctan2(q[:,1],q[:,0]);rand=F(1.75)+F(.22)*np.sin(a*3+1)+F(.12)*np.sin(a*7)
    st=np.maximum(np.abs(rr-rand+F(.15))-F(.42),np.abs(q[:,2]-F(.75))-F(1.0)-F(.25)*np.sin(a*2+2));st=smin(st,np.maximum(rr-rand,np.abs(q[:,2]-F(.3))-F(.75)),.25);d=smin(d,st-F(.1),.4)
    return (d+F(.05)*noise(p,1.8,3))*F(KS)
@sdf('docht','under','head',(-.06,-.085,1.82),(.08,.03,1.985),.0008)
def _(P): p=kopfcm(P);T,_b=_wk();return tube(p,[tuple(V(*T)+V(*v)) for v in((0,0,.3),(.05,0,2.0),(.45,.1,3.1))],[.24,.22,.16],.1)*F(KS)
@sdf('hals','altknochen','neck',(-.15,-.085,1.44),(.09,.085,1.74),.0013)
def _(P):
    o=[]
    for k in range(7):
        c=V(-.028+.007*k,0,1.472+k*.034);M=rot(0,9-k*4,0);q=((P-c)@M).astype(F);r=.0265-.0012*k
        o.append(np.maximum(np.sqrt(q[:,0]**2+(q[:,1]*F(.86))**2)-F(r)+F(.0035)*np.cos(q[:,2]*F(190)),np.abs(q[:,2])-F(.0125))-F(.002));m=q.copy();m[:,1]=np.abs(m[:,1])
        o.append(smin(tube(m,[(-.012,.018,.0),(-.018,.040,-.004),(-.014,.054,-.010)],[.010,.0085,.007],.006),tube(m,[(-.022,.016,0),(-.050,.006,-.006),(-.078,.007,-.018)],[.010,.0085,.0075],.006),.010))
    return SU(.005,*o)+F(.0010)*noise(P,55,3)
@sdf('bandscheiben','under','neck',(-.07,-.04,1.45),(.06,.04,1.71),.0018)
def _(P): return tube(P,[(-.028+.007*k,0,1.472+k*.034) for k in range(7)],[.0215-.0008*k for k in range(7)],.01)

# ---------- Halstuch ----------
def ringe(P,k):
    """Tuchwickel um den Hals: Schlaufe k, vorn tiefer"""
    r0,z0,w,dip,ph=[(.083,1.628,.021,.020,0.),(.098,1.598,.026,.034,1.7),(.116,1.565,.028,.044,3.1),(.098,1.572,.030,.022,4.4),(.137,1.548,.027,.046,2.3)][k];q=P-V(-.002,0,0);a=np.arctan2(q[:,1],q[:,0]);r=np.sqrt(q[:,0]**2+q[:,1]**2)
    f=np.stack([np.cos(a)*1.6,np.sin(a)*1.6,a*0+k*3],-1).astype(F);zc=F(z0)-F(dip)*np.cos(a)*.7+F(.010)*noise(f,1.3,k);R=F(r0)*(1+.16*np.abs(np.sin(a))**2)+F(.008)*noise(f,1.7,k+4)
    dr=r-R;dz=z_=q[:,2]-zc;th=np.arctan2(dz,dr);fold=F(.0035)*np.sin(th*3+a*2+ph)+F(.0030)*np.sin(th*5-a*3+2*ph)+F(.0024)*noise(np.stack([th*1.2,np.cos(a)*5,np.sin(a)*5],-1).astype(F),1.6,k)
    return (np.sqrt((dr*1.0)**2+(dz*.82)**2)-F(w)-fold)*F(.8)
@sdf('halstuch','purpur','chest',(-.21,-.21,1.45),(.21,.21,1.70),.0012)
def _(P): return SU(.004,*[ringe(P,k) for k in range(5)])+F(.0005)*fbm(P,90,2)

# ---------- Rumpf ----------
RISS=[((.105,-.115,1.375),(.06,.045,.052)),((.118,.060,1.345),(.05,.045,.034)),((-.13,.095,1.385),(.05,.040,.055))]
def hole(P): return U(*[ell(P,c,r) for c,r in RISS])+F(.014)*noise(P,40,4)
@sdf('unterkleid','under','chest',(-.21,-.38,.98),(.21,.38,1.60),.0026)
def _(P):
    d=rumpf(P,-.008);q=P.copy();q[:,1]=np.abs(q[:,1]);el=V(*EL_)-V(*SH);el=el/np.linalg.norm(el);t=(q-V(*SH))@el;arm=(q[:,1]>.21);return np.maximum(np.maximum(d,-(d+F(.005))),np.maximum(np.where(arm,t-F(.215)-F(.01)*noise(P,40),-1),P[:,2]-1.560))
def blatt(w=.030,h=.050,rau=.0006):
    vs=[(-w/2,h/2),(-w/2,-h*.12),(-w*.27,-h*.38),(0,-h/2),(w*.27,-h*.38),(w/2,-h*.12),(w/2,h/2)]
    def fn(q):
        u,y,n=curved(q,.030);d2=poly(u,y,vs);n=n-F(.0042)*(1-np.minimum(np.abs(u)/(w/2),1))-F(.0015)*np.maximum(-y/h,0);return slab(d2+F(rau)*noise(q,160,3),n,.0013,.0008)
    return mesh(fn,(-w*.62,-h*.56,-.006),(w*.62,h*.56,.0085),.0010*DETAIL)
SC=lambda P:torso(P,.002)
def reihen(a,b,s=.0225): return np.arange(a,b,-s)
def torso_keep(want):
    def k(p,r):
        h=hole(p[None])[0]<0;arm=sleeve(p[None]*V(1,np.sign(p[1]) or 1,1),SH,EL_,-.006)[0]<0;h=h and noise(p[None]*90,1.,3)[0]>-.25;return (h if want else not h) and not arm and r.random()>.012
    return k
@part('schuppen','schuppe','chest')
def _(): return shingle(SC,reihen(1.548,1.13),blatt(),.0262,-10,torso_keep(False),seed=1)
@part('schuppenhell','altknochen','chest')
def _(): return shingle(SC,reihen(1.548,1.13),blatt(),.0262,-10,torso_keep(True),seed=1)
for sd,s,e in(('L',SH,EL_),('R',SR,ER)):
    def aermel(s=s,e=e,sd=sd):
        ax=lambda z:tuple((V(*s)+(V(*e)-V(*s))*((z-s[2])/(e[2]-s[2])))[:2])
        def kp(p,r): return p[2]>1.285+.018*float(noise(np.array([[p[0]*22,p[1]*22,0]],F),1.,5)[0]) and torso(p[None],-.004)[0]>0 and r.random()>.02
        return shingle(lambda P:sleeve(P,s,e,.002),reihen(1.500,1.255),blatt(.029,.048),.0258,-13,kp,axis=ax,seed=7 if sd=='L' else 8)
    fig.part('aermel'+sd,'schuppe','arm'+sd)(aermel)
    def riemen(P,s=s,e=e):
        s_,e_=V(*s),V(*e);n=norm(e_-s_);t=(P-s_)@n-F(.150);d=sleeve(P,s,e,.013);return slab(np.abs(t+F(.004)*noise(P,14))-F(.0125),d,.0032,.0015)+F(.0009)*fbm(P,60,3)
    m=(V(*s)+V(*e))/2;fig.sdf('armriemen'+sd,'altleder','arm'+sd,m-.13,m+.13,.0013)(riemen)
# Schulterriemen: von der linken Schulter zur rechten Huefte
def bandebene(P): return F(.81)*P[:,1]-F(.586)*P[:,2]+F(.806)
@sdf('schulterriemen','altleder','chest',(-.20,-.20,1.09),(.20,.20,1.60),.0014)
def _(P):
    t=bandebene(P);d=torso(P,.0155);naht=F(.0012)*sstep(.003,.0005,np.abs(np.abs(t)-F(.0145)))*(np.sin((P[:,2]+P[:,0])*650)>-.2)
    return np.maximum(slab(np.abs(t)-F(.0205)-F(.002)*noise(P,18),d,.0032,.0015),P[:,2]-1.575)+naht+F(.0011)*fbm(P,55,4)
RS_=V(np.interp(1.115,ZT,AT)*.62+.030,-.128,1.108);RR=basis((.80,-.60,.0))
@sdf('rundschnalle','blech','hips',RS_-.045,RS_+.045,.0008)
def _(P):
    q=(P-RS_)@RR;r=np.sqrt(q[:,0]**2+(q[:,1]*.82)**2);z=q[:,2];a=slab(np.abs(r-F(.0265))-F(.0045),z,.0052,.002);b=slab(r-F(.024),z+F(.002),.0025,.001);return U(a,b,slab(crown2d(q[:,0],q[:,1],.0145),z-F(.001),.0035,.0012))+F(.0006)*fbm(P,120,2)
@sdf('guertel','altleder','hips',(-.21,-.23,1.08),(.21,.23,1.23),.0013)
def _(P):
    d=torso(P,.0165)+F(.0018)*noise(P,14);z=P[:,2]-1.157+F(.010)*P[:,1];a=slab(np.abs(z)-F(.024),d,.0040,.002);z2=P[:,2]-1.118-F(.10)*P[:,1]*np.sign(P[:,0]);b=slab(np.abs(z2)-F(.0135),d-F(.004),.0036,.0015)
    an=np.arctan2(P[:,1],P[:,0]);loch=np.sqrt(((an*7-np.round(an*7))*.022)**2+z**2)-F(.0032);return np.maximum(U(a,b),-np.maximum(loch,-(d-F(.001))))+F(.0010)*fbm(P,60,4)
BK=V(np.interp(1.157,ZT,AT)+.0235,0,1.157);RB=basis((1,0,0))
@sdf('schnalle','blech','hips',BK-V(.03,.075,.035),BK+V(.03,.075,.035),.0008)
def _(P):
    q=(P-BK)@RB;u,y,n=curved(q,.13);a=slab(poly(u,y,[(-.062,0),(-.040,.012),(-.018,.014),(0,.025),(.018,.014),(.040,.012),(.062,0),(.040,-.012),(.018,-.014),(0,-.025),(-.018,-.014),(-.040,-.012)]),n,.0030,.0014)
    return U(a,ell(np.stack([u,y,n],-1),(0,0,.003),(.0095,.0095,.0055)),*[ell(np.stack([u,y,n],-1),(s*k,0,.002),(.0045,.0045,.004)) for s in(-1,1) for k in(.028,.050)])+F(.0005)*fbm(P,120,2)
@sdf('tasche','altleder','hips',(-.20,.02,1.06),(-.08,.19,1.20),.0013)
def _(P):
    q=loc(P,(-.137,.105,1.125),rot(0,0,-28));d=box(q,(0,0,0),(.022,.030,.034),.010);k=box(q,(-.004,0,.020),(.022,.033,.017),.008);return U(d,k,sph(q,(-.027,0,.008),.0055))+F(.0014)*fbm(P,45,4)
# Schulterstuecke: Sargform, hochgezogener Innenrand
def schulter(P,i):
    q=P.copy();o=V(-.004,.226,1.572);n=norm(V(0,.62,.785));R=basis(n,(0,-n[2],n[1]));q=(q-o)@R;vs=[(-.092,.072),(-.118,.008),(-.080,-.100),(.080,-.100),(.118,.008),(.092,.072)]
    a,b=plate(q,vs,.0060,.125,.013,.016,.0018,.0026,7);u,y,n_=curved(q,.125);n_=n_-F(.016)*(1-np.minimum(np.abs(u)/.118,1))
    if i==0: return a+F(.002)*np.exp(-(np.abs(u+.3*y-.01)/.004)**2)*(np.abs(y)<.04)
    kr=slab(np.maximum(np.abs(y-F(.070)-F(.10)*(n_))-F(.0042),np.abs(u)-F(.089)),n_-F(.011),.0145,.002);st=slab(np.abs(poly(u,y,[(x*.70,y_*.70) for x,y_ in vs]))-F(.0022),n_-F(.0025),.0030,.0012);gr=slab(np.maximum(np.abs(u)-F(.0032),np.abs(y+.01)-F(.080)),n_-F(.002),.0045,.002)
    return U(b,kr,st,gr,rivets(q,walk(vs,.055,.0065),.0042,.125,.018*0+.004))
for i,(n,m) in enumerate((('schulter','blech'),('schulterrand','blech'))): fig.sdf(n,m,'clav',(-.14,.09,1.44),(.13,.36,1.70),.0012)(lambda P,i=i:schulter(P,i))

# ---------- Wachssiegel an Ketten ----------
# Ketten und Siegel liegen auf dem Tuch: rockflaeche.npz haelt die aeusserste Tuchflaeche (rockflaeche.py), je Seite x ueber (y, z)
import os
_rf=os.path.join(os.path.dirname(os.path.abspath(__file__)),'rockflaeche.npz');RFL=np.load(_rf) if os.path.exists(_rf) else None
def auf(s,y,z,o=.004,w=.0):
    """x auf der Tuchflaeche, s = +1 vorn, -1 hinten; w: groesster Wert im Umkreis"""
    if RFL is None: return s*.2
    T=RFL['v' if s>0 else 'h'];n=int(np.ceil(w/.004));a=int(round((y+.3)/.004));b=int(round((z-.6)/.004));return s*(float(T[a-n:a+n+1,b-n:b+n+1].max())+o)
SG=[(1,-.128,1.085,.945,.031),(1,.118,1.085,.950,.031),(-1,.105,1.085,.925,.031),(-1,-.020,1.075,.985,.024)]
def kette(s,Q,k,pitch=.0185,r=.0025):
    Q=np.array([(0,y,z) for y,z in Q],float);Q=np.asarray(resample(Q,.008));return chain(np.array([(auf(s,y,z,.0050,.006),y,z) for _,y,z in Q],F),pitch,r,k)
def bogen(y0,z0,y1,z1,d): t=np.linspace(0,1,24);return [(y0+(y1-y0)*a,z0+(z1-z0)*a-4*d*a*(1-a)) for a in t]
OSE=[(1,-.128,1.093),(1,.118,1.093),(-1,.105,1.093),(-1,-.020,1.083),(-1,-.125,1.090)]
@part('ketten','blech','hips')
def _():
    c=[kette(s,[(y,z),(y,e+r+.002)],k) for k,(s,y,z,e,r) in enumerate(SG)]+[kette(1,bogen(-.128,1.085,.118,1.085,.080),9),kette(-1,bogen(-.125,1.085,.105,1.085,.065),11)]
    for s,y,z in OSE:                                              # Oesen am Guertel
        x=auf(s,y,z,.004,.010);c.append(mesh(lambda P:U(torus(P,(x,y,z),(s,0,0),.0125,.0032) if 0 else np.sqrt((np.sqrt((P[:,1]-F(y))**2+(P[:,2]-F(z))**2)-F(.0125))**2+(P[:,0]-F(x))**2)-F(.0034),ell(P,(x-s*.001,y,z+.017),(.0055,.0095,.0095))),(x-.02,y-.03,z-.03),(x+.02,y+.03,z+.04),.0009))
    return join(c)
def wachs(q,r,k):
    d=smin(slab(np.sqrt(q[:,0]**2+(q[:,1]*.86)**2)-F(r)*(1+.020*np.sin(np.arctan2(q[:,1],q[:,0])*3+k)+.015*np.sin(np.arctan2(q[:,1],q[:,0])*2+2*k)),q[:,2],.0040)-F(.0022),q[:,2]*0+1,.001);d=smax(d,-slab(np.sqrt(q[:,0]**2+(q[:,1]*.86)**2)-F(r*.72),q[:,2]-F(.0066),.0032),.0015);d=smin(d,slab(crown2d(q[:,0],q[:,1],r*.42),q[:,2]-F(.0030),.0026),.001)
    for x,l,w in((-.010,.030,.0036),(.001,.062,.0044),(.0095,.040,.0036),(.016,.018,.003)): x*=r/.027;l*=r/.027;d=smin(d,tube(q,[(x,-r*1.0,0),(x*.95,-r-l*.6,.001),(x*.95,-r-l,.001)],[w*1.1,w*.7,w]),.005)
    return d+F(.0006)*fbm(q,70,3,k)
def siegelort(s,y,e,r):
    """liegt an: Neigung aus dem Tuch oben und unten"""
    o,u=abs(auf(s,y,e+r*.8,0,.012)),abs(auf(s,y,e-r*1.6,0,.012));x=max((o+u)/2,abs(auf(s,y,e,0,.016)));return (s*(x+.0065),y,e),basis((s,0,(u-o)/(r*2.4)*-1 if 0 else (o-u)/(r*2.4)*-1))
@part('siegel','wax','hips')
def _(): return join([place(mesh(lambda q:wachs(q,r,k),(-.036,-.11,-.010),(.036,.036,.012),.0008),*siegelort(s,y,e,r)) for k,(s,y,z,e,r) in enumerate(SG)])
KX_=auf(1,.012,.985,.004,.012)
@sdf('knoechel','altknochen','hips',(KX_-.05,-.03,.92),(KX_+.05,.06,1.05),.0009)
def _(P): return U(tube(P,[(KX_,.012,1.008),(KX_+.001,.018,.985),(KX_+.002,.008,.958)],[.007,.0055,.009],.004),ell(P,(KX_+.002,.018,.956),(.008,.007,.011)))

# ---------- Arme ----------
def bracer(P,e,w,i,hand=False):
    e,w=V(*e),V(*w);n=norm(w-e);L=float(np.linalg.norm(w-e));q=P-e;t=q@n;r=ln(q-t[:,None]*n);x=t/F(L);R=np.interp(x,[.18,.24,.40,.70,.93,1.0],[.066,.058,.050,.044,.040,.042]).astype(F);s=np.cross(n,(1,.2,.1));s=s/np.linalg.norm(s);an=np.arctan2(q@np.cross(n,s).astype(F),q@s.astype(F))
    wob=F(.0022)*noise(P,22,3);d=r-R-wob
    if i==0:
        zack=F(.012)*np.abs(np.sin(an*2.5));lag=F(.0032)*((x*5.2)%1);g=np.maximum(np.maximum(d-lag,-(d-lag+F(.0055))),np.maximum(F(.17)*L+zack-t,t-F(L*.99)));return g+F(.0014)*fbm(P,55,4)
    b=[slab(np.abs(t-F(L*k)-F(.003)*np.sin(an+k*9))-F(.0085),d-F(.0050),.0028,.0013) for k in(.30,.52,.74,.93)];return U(*b)+F(.0009)*fbm(P,70,3)
for sd,s,e,w in(('L',SH,EL_,WR),('R',SR,ER,WRr)):
    lo=np.minimum(np.minimum(s,e),w)-.085;hi=np.maximum(np.maximum(s,e),w)+.085;l2=np.minimum(e,w)-.08;h2=np.maximum(e,w)+.08
    fig.sdf('armknochen'+sd,'altknochen','arm'+sd,lo,hi,.0013)(lambda P,s=s,e=e,w=w:arm_bones(P,s,e,w))
    fig.sdf('armschiene'+sd,'altleder','fore'+sd,l2,h2,.0012)(lambda P,e=e,w=w:bracer(P,e,w,0))
    fig.sdf('armschnallen'+sd,'altleder','fore'+sd,l2,h2,.0012)(lambda P,e=e,w=w:bracer(P,e,w,1))
# Schwert zeigt nach unten, leicht nach aussen
GY=norm((.10,-.185,-.97));HRr=hand_frame(V(*WRr)-V(*ER)+V(.10,0,0),GY,(0,1,0))
# Handgelenk oben, Griff laeuft durch die Faust: Unterarm und Klinge fast in einer Linie, daher Faust um 62 Grad angewinkelt
XH=norm(V(.80,.10,-.42));HRr=hand_frame(XH,GY,(0,1,0));GO=V(*WRr)+HRr@V(.0874,0,.0291)
_sx=norm(np.cross(GY,(1,0,0)));_sx=norm(.94*_sx+.34*np.cross(_sx,GY));SWR=np.stack([_sx,GY,np.cross(_sx,GY)],-1).astype(F)
def sw(P): return (P-GO)@SWR
slo,shi=GO+V(-.14,-.26,-.90),GO+V(.18,.12,.16)
@sdf('handR','altknochen','handR',V(*WRr)-.15,V(*WRr)+.15,.0010)
def _(P): return fist((P-V(*WRr))@HRr,1.12,.0145)+F(.0003)*fbm(P,120,2)
@sdf('klinge','blech','itemR',slo,shi,.0012)
def _(P):
    x,y,z=sw(P).T;w=np.interp(y,[.09,.12,.62,.73,.82],[.029,.028,.026,.021,.0]).astype(F);e=np.abs(x)-w+F(.011)*np.maximum(noise(P,17,2)-F(.42),0)+F(.0025)*np.maximum(noise(P,90,5)-F(.45),0)
    th=np.minimum(F(.0058),np.maximum(-e,0)*F(.42)+F(.0004))-F(.0026)*sstep(.0070,.0045,np.abs(x))*(y<.56);return np.maximum(np.maximum(e*.95,(np.abs(z)-th)*F(.92)),np.maximum(.085-y,y-F(.82)))+F(.0004)*fbm(P,60,3,3)
@sdf('gefaess','blech','itemR',slo,shi,.0010)
def _(P):
    q=sw(P);x,y,z=q.T;g=slab(poly(x,y,[(-.070,.078),(-.074,.100),(-.052,.098),(0,.104),(.052,.098),(.074,.100),(.070,.078),(0,.080)]),z,.0115,.003);hb=slab(np.maximum(np.abs(x)-F(.030),np.abs(y-F(.112))-F(.012)),z,.0085,.002)
    return U(g,hb,sph(q,(0,-.098,0),.0215),cyl(q,(0,-.082,0),(0,-.070,0),.0145,.002))+F(.0005)*fbm(P,70,3)
@sdf('griff','altleder','itemR',slo,shi,.0010)
def _(P): q=sw(P);y=q[:,1];return np.maximum(np.sqrt((q[:,0]*.86)**2+(q[:,2]*1.1)**2)-F(.0125)-F(.0022)*np.abs(np.sin(y*190+np.arctan2(q[:,2],q[:,0])*.5)),np.abs(y-F(.005))-F(.077))

# ---------- Schild: schwerer Sargdeckel ----------
SO,SRt=V(.205-.030,.352-.030,.945),basis((.707,.707,.02));SV=[(-.099,.455),(-.206,.222),(-.092,-.335),(-.030,-.455),(.012,-.455),(.092,-.335),(.206,.222),(.099,.455)];SVo=[(-.099,.455),(-.206,.222),(-.076,-.425),(.076,-.425),(.206,.222),(.099,.455)]      # Schild 4 cm naeher am Arm als frueher
def shp(P): q=(P-SO)@SRt;u,y,n=q.T;return u,y,n,poly(u,y,SVo),np.stack([u,y,n],-1).astype(F)
slo2,shi2=SO-V(.21,.21,.50),SO+V(.21,.21,.48)
def bruch(p): return -(p[:,1]+F(.318)-F(.018)*noise(p*V(1,.2,1),34,6)-F(.012)*noise(p*V(1,.2,1),90,3))   # >0 unterhalb der Bruchkante
@sdf('schildrahmen','sarg','itemL',slo2,shi2,.0014)
def _(P):
    u,y,n,d,p=shp(P);w=F(.0016)*np.maximum(fbm(p,38,3,2),-.1)*2;d=d+w;k=np.maximum(np.abs(d+F(.021))-F(.021),0*d-1);aus=slab(k,n-F(.004),.026,.0085);inn=slab(np.abs(d+F(.050))-F(.0085),n-F(.013),.0140,.005)
    r=np.maximum(U(aus,inn),bruch(p));kerbe=ell(p,(.198,.12,.03),(.016,.020,.03));return smax(smax(r,-kerbe,.002),-ell(p,(-.165,-.02,.032),(.014,.011,.02)),.002)+F(.0010)*fbm(P,45,4,4)
@sdf('schildfeld','sarg','itemL',slo2,shi2,.0014)
def _(P):
    u,y,n,d,p=shp(P);f=slab(d+F(.030),n+F(.001),.0135,.002);lst=np.minimum(np.abs(u)-F(.0085),np.abs(np.abs(u)-F(.052)-F(.055)*np.maximum(y+.32,0))-F(.0045));lst=slab(np.maximum(lst,d+F(.055)),n-F(.0140),.0095,.0035)
    # Masswerk oben: zwei Spitzbogen und Kreis
    b=None
    for s in(-1,1):
        for cx,r in((s*.066,.066),(s*.0,.105)): a=np.abs(np.sqrt((u-F(cx))**2+(y-F(.235))**2)-F(r));a=np.maximum(a-F(.0038),-(y-F(.235)));b=a if b is None else np.minimum(b,a)
    b=np.minimum(b,np.abs(np.sqrt(u**2+(y-F(.335))**2)-F(.024))-F(.0036));b=slab(np.maximum(b,d+F(.052)),n-F(.0125),.0055,.002);riss=np.abs(u-.030+.05*(y+.05)+.010*noise(p,26,4));riss=np.where((y>-.16)&(y<.10),riss-F(.0011),1.)
    return smax(np.maximum(U(f,lst,b),bruch(p)),-np.maximum(riss,-(n-F(.004))),.001)+F(.0016)*fbm(p*V(1,.35,1),32,4,3)
@sdf('schildholz','splitter','itemL',slo2,shi2,.0014)
def _(P):
    u,y,n,d,p=shp(P);sp=poly(u,y,[(-.082,-.29),(-.066,-.375),(-.045,-.350),(-.030,-.425),(-.004,-.462),(.016,-.415),(.030,-.440),(.046,-.352),(.068,-.385),(.082,-.29)]);g=F(.0022)*np.abs(np.sin(u*150+2*noise(p*V(1,.12,1),20)));a=slab(sp+F(.006)*noise(p*V(1,.25,1),70,8),n+F(.001),.0115,.003)
    rueck=slab(d+F(.030),n+F(.0225),.0050,.001);return np.maximum(U(a,np.maximum(rueck,-(y+F(.33)))),-F(1))+g+F(.0008)*fbm(p*V(1,.12,1),60,3)
WL=V(*WR);GL=norm((.707,-.707,0));HL=hand_frame(V(.05,.05,-.97),GL,(.707,.707,0));GP=WL+HL@V(.0858,0,.0286)
@sdf('handL','altknochen','handL',WL-.14,WL+.14,.0010)
def _(P): return fist((P-WL)@HL,1.10,.0145)+F(.0003)*fbm(P,120,2)
@sdf('schildgriff','altleder','itemL',GP-.15,GP+.15,.0012)
def _(P):
    n=SRt[:,2];ab=float((SO-GP)@n)-.020;return tube(P,[GP-GL*.075+n*ab,GP-GL*.068,GP+GL*.068,GP+GL*.075+n*ab],.0125,.006)+F(.0012)*np.abs(np.sin(((P-GP)@GL)*210))
@sdf('armschlaufe','altleder','itemL',WL-V(.17,.17,.0),WL+V(.17,.17,.22),.0013)
def _(P):
    m=lerp(V(*EL_),WL,.45);n=SRt[:,2];ab=float((SO-m)@n)-.018;q=P-m;a=q@GL;b=q@n;w=np.maximum(b,0);r=np.sqrt(a**2+(b-w)**2)-F(.056);r=np.where(b>0,np.abs(a)-F(.056),r);return slab(np.maximum(np.abs(q[:,2])-F(.017),b-ab),r,.0026,.0012)+F(.0008)*fbm(P,60,3)

# ---------- Beine ----------
KNv,ANv,HIPv=V(*KN),V(*AN),V(*HIP)
@sdf('hosen','hose','thighL',(-.13,.0,.44),(.16,.31,1.02),.0017)
def _(P):
    n=norm(KNv-HIPv);t=(P-HIPv)@n;d=cap(P,HIPv,KNv+V(-.008,.004,0),.082,.060);s=P@np.cross(n,(1,0,0)).astype(F);f=F(.0065)*np.sin(t*62+3*noise(P,8,2)+s*14)*sstep(.10,.38,t)+F(.006)*noise(P*V(1,1,.6),17,5);return (d-f)*F(.85)+F(.0008)*fbm(P,60,3)
def stiefel(P):
    a=KNv-V(.004,-.004,.040);b=ANv+V(-.006,0,.0);n=norm(b-a);L=float(np.linalg.norm(b-a));q=P-a;t=q@n;c=q-t[:,None]*n;x=t/F(L);R=np.interp(x,[-.05,.02,.10,.35,.70,.95,1.1],[.082,.080,.074,.073,.062,.055,.058]).astype(F);r=ln(c*V(.94,1,1));an=np.arctan2(c[:,1],c[:,0]);return a,n,L,q,t,x,r-R,an
@sdf('stiefel','altleder','shinL',(-.13,.10,.03),(.15,.36,.56),.0015)
def _(P):
    a,n,L,q,t,x,d,an=stiefel(P);fal=F(.0035)*np.sin(x*38+2.5*noise(P,9,3)+np.sin(an)*1.5)*sstep(.45,.95,x)+F(.0055)*noise(P,24,4)+F(.003)*fbm(P,34,3,8);k=np.maximum(d-fal,np.maximum(-t-F(.012)+F(.006)*noise(P,30),t-F(L+.02)));return smax(k,-(np.maximum(d+F(.007),t-F(.03))),.002)*F(.9)+F(.0016)*fbm(P,55,4)
@sdf('stiefelplatten','altleder','shinL',(-.13,.10,.03),(.16,.37,.56),.0014)
def _(P):
    """Kragen und fuenf gezackte Lederlagen vorn, dazu Riemen"""
    a,n,L,q,t,x,d,an=stiefel(P);r=[np.maximum(slab(np.abs(t-F(.022))-F(.026)-F(.004)*noise(P,26),d-F(.0055),.0045,.002),-1+0*d)];an=an-F(.18)
    for k in range(5):
        z0=.055+.056*k;u=an*F(.060);y=t-F(z0);w=.066-.005*k;lap=F(.0105)*np.clip(y/.07,0,1)+F(.004)+F(.004)*noise(P,30,k+9);zk=y-F(.066)+F(.020)*np.abs(np.sin(an*2.2+k))+F(.004)*noise(P,60,k);r.append(slab(np.maximum(np.maximum(zk,-y),np.abs(u)-F(w)-F(.006)*noise(P,28,k)),d-lap,.0038,.0015))
    for z,kipp in((.105,.012),(.205,-.014),(.300,.010),(.375,-.008)): r.append(slab(np.abs(t-F(z)-F(kipp)*np.sin(an))-F(.0085),d-F(.0085)-F(.002)*noise(P,24,3),.0075,.0018))
    schn=[box(q@basis((1,.18,0),n),(0,0,0),(.001,.001,.001))+1];return U(*r)+F(.0013)*fbm(P,60,4)
@sdf('knie','blech','shinL',(-.04,.12,.46),(.13,.30,.61),.0012)
def _(P):
    c=KNv+V(.030,.004,-.002);q=P-c;s=ln(q)-F(.050);d=np.maximum(np.maximum(s,-(s+F(.005))),-(q@norm(V(1,.10,.05)))+F(.004));e=slab(np.abs(q@norm(V(1,.10,.05))-F(.008))-F(.005),s,.0038,.0015);return U(d,e,slab(np.abs(q[:,1]-F(.1)*q[:,0])-F(.0028),np.maximum(s-F(.001),-(q[:,0]-F(.01))),.0025,.001))+F(.0012)*fbm(P,45,3)
FW=rot(0,0,20)
def fussf(P):
    q=(P-V(AN[0]-.008,AN[1],0))@FW;x,y,z=q.T;top=np.interp(x,[-.085,-.04,.02,.08,.15,.205,.235],[.100,.128,.122,.086,.062,.048,.024]).astype(F);w=np.interp(x,[-.095,-.05,.04,.11,.165,.215,.240],[.034,.046,.050,.058,.058,.046,.012]).astype(F);w=w+F(.004)*(y>0)*(x>.08)
    d=smax(np.abs(y)-w*np.sqrt(np.clip(1-np.clip(z/top,0,1)**2.4*.80,.04,1)),z-top+np.abs(y)*F(.50),.016);d=smax(d,smax(-x-F(.092),x-F(.236),.012),.018);return q,d*F(.75)
@sdf('fuss','altleder','footL',(-.16,.13,-.005),(.26,.42,.17),.0014)
def _(P):
    q,d=fussf(P);x,y,z=q.T;ze=np.minimum.reduce([np.abs(y-F(c)-F(.10)*(x-.15)) for c in(-.030,-.006,.018,.038)]);k=F(.0045)*np.exp(-(ze/.0035)**2)*sstep(.115,.150,x);fa=F(.0030)*np.sin(x*105+2*noise(P,15,2))*sstep(.02,.05,x)*sstep(.12,.10,x);d=d+k-fa
    return smax(d,-(z-F(.014)),.003)+F(.0045)*noise(P,26,7)+F(.0025)*fbm(P,45,4)
@sdf('sohle','leather','footL',(-.16,.13,-.005),(.27,.42,.05),.0014)
def _(P):
    q,_=fussf(P);x,y,z=q.T;w=np.interp(x,[-.098,-.05,.04,.11,.165,.215,.245],[.036,.050,.050,.060,.062,.050,.014]).astype(F)+F(.004)*(y>0)*(x>.08);d2=np.maximum(np.abs(y)-w,np.maximum(-x-F(.099),x-F(.243)));h=np.where(x<-.015,.0,.0);return U(slab(d2,z-F(.0125),.0055,.002),slab(np.maximum(d2+F(.002),x+F(.018)),z-F(.006),.006,.002),slab(np.maximum(d2+F(.002),-(x-F(.045))),z-F(.007),.005,.002))+F(.0010)*fbm(P,60,3)
@sdf('fussriemen','altleder','footL',(-.16,.13,-.005),(.27,.42,.19),.0013)
def _(P):
    q,d=fussf(P);x,y,z=q.T;r=[slab(np.maximum(np.abs((q@V(*n))-F(c))-F(.0085),-(z-F(.016))),d-F(.0025),.0032,.0014) for n,c in(((.94,.10,-.32),.050),((.90,-.38,-.2),.078),((.55,0,.835),.095))];return U(*r)+F(.0010)*fbm(P,60,3)

# ---------- Tuch ----------
def body_col(o=.024):
    def fn(P):
        q=P.copy();q[:,1]=np.abs(q[:,1]);d=np.where(P[:,2]>.90,torso(P,o),torso(P*V(1,1,0)+V(0,0,.90),o)+np.maximum(.90-P[:,2],0));return smin(d,U(cap(q,HIP,KN,.092,.085),cap(q,KN,AN,.090,.080)),.05)
    return baked(fn,(-.55,-.55,-.05),(.55,.55,1.75))
def fetzen(nu,nv,seed,spitz=0.,tief=.30,holes=.50,zack=7):
    """Zerrissener Saum mit langen Zungen; spitz > 0: Mitte haengt tiefer"""
    U_,T=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');p=np.stack([U_*zack,T*0,T*0],-1).astype(F);q=np.stack([U_*7,T*9,T*0],-1).astype(F);s=np.abs(((U_*zack+.8*noise(p,.6,seed))%1)-.5)*2
    b=tief*(.10+.62*s*(.55+.45*noise(p,.8,seed+3))+.28*(.5+.5*noise(p,2.6,seed+1)))+spitz*np.abs(U_-.5)*2*.8+.018*np.abs(noise(p,13,seed+2))+.008*np.abs(noise(p,40,seed+5));m=T<1-np.clip(b,0,.9)
    sl=np.abs(U_*zack+.8*noise(p,.6,seed)-np.round(U_*zack+.8*noise(p,.6,seed)))<.018*np.clip((T-.55)*4,0,1.5);return m&~sl&~((fbm(q,.8,3,seed+4)>holes)&(T>.45))
def rock(a0,a1,L,n,seed,o,mat_spitz,tief,zack,pinr=0.,falten=9,z0=1.135,holes=.50,weit=.05,wind=(0,0,0),amp=.045):
    u,t=g2(n,64);a=np.radians(lerp(a0,a1,u));z=z0-L*t;ax=np.interp(z,ZT,AT)+o+weit*t;bx=np.interp(z,ZT,BT)+o+weit*t;k=1+(amp+(amp+.005)*t)*np.sin((a-np.radians(a0))*falten+seed);X=np.stack([ax*np.cos(a)*k,bx*np.sin(a)*k,z+pinr*np.cos((u-.5)*np.pi)*-1*(1-t)],-1).astype(F)
    Z=finish(drape(X,(t<.02).astype(F),body_col(.010+o-.020),seed=seed,steps=220,wind=wind),6,seed);return sheet(Z,fetzen(Z.shape[0],Z.shape[1],seed,mat_spitz,tief,holes,zack),.0030)
@part('rockR','purpur','skirtF')
def _(): return rock(-150,5,.68,92,21,.024,0,.62,6,holes=.42)
@part('rockL','purpur','skirtF')
def _(): return rock(-5,150,.68,92,27,.024,0,.62,6,holes=.42)
@part('rockH','purpur','skirtB')
def _(): return rock(128,232,.78,74,33,.026,.36,.50,6,holes=.42)
@part('schurzV','grabtuch','skirtF')
def _(): return rock(-60,60,.84,104,41,.040,1.02,.30,9,.050,15,1.152,.40,.05,amp=.085)
@part('schurzH','grabtuch','skirtB')
def _(): return rock(134,226,.70,84,53,.040,.90,.36,7,.050,11,1.146,.36,.05,amp=.080)
@part('tuchzipfel','purpur','capeA')
def _(): return rock(112,248,.40,96,66,.040,1.05,.66,4,.030,6,1.590,.34,.0,amp=.07)
def blaetter(P): return torso(P,.036)
@part('huefte','schuppe','hips')
def _():
    def kp(p,r): a=abs(np.degrees(np.arctan2(p[1],p[0])));return 72<a<118 and p[2]>.86+.03*float(noise(np.array([[p[0]*30,0,0]],F),1.,3)[0]) and r.random()>.02
    return shingle(blaetter,reihen(1.105,.83),blatt(),.0262,-10,kp,seed=5)
def parts(only=None):
    out=[]
    for n,m,b,g in fig.build(only=only):
        if b in('thighL','shinL','footL'): out+=[(n,m,b,g),(n+'_R',m,b[:-1]+'R',mirror(g))]
        elif b=='clav': out+=[(n,m,'clavL',g),(n+'_R',m,'clavR',mirror(g))]
        else: out.append((n,m,b,g))
    return out
CLOSE={'kopfl':dict(target=(.02,0,1.76),span=.36,az=90,el=0),'kopfr':dict(target=(.02,0,1.76),span=.36,az=-90,el=0),'kopfv':dict(target=(.02,0,1.76),span=.36,az=0,el=0),'kopf':dict(target=(.02,0,1.67),span=.56,az=-24,el=5),'brust':dict(target=(0,0,1.33),span=.75,az=-20,el=5),'schild':dict(target=tuple(float(v) for v in SO),span=1.08,az=45,el=2),'bein':dict(target=(0,0,.36),span=.85,az=-22,el=8),
 'blattv':dict(target=(0,0,.928),span=2.076,az=0,el=2,lens=200),'blatts':dict(target=(0,0,.928),span=2.076,az=90,el=2,lens=200),'blatth':dict(target=(0,0,.928),span=2.076,az=180,el=2,lens=200)}
_m=lambda p:(p[0],-p[1],p[2])
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.0)),'spine':('hips',(0,0,1.12)),'chest':('spine',(0,0,1.27)),'head':('chest',(.0,0,1.61)),'jaw':('head',(.03,0,1.735)),'capeA':('chest',(-.13,0,1.585)),'capeB':('capeA',(-.19,0,1.44)),'skirtF':('hips',(.13,0,1.10)),'skirtB':('hips',(-.13,0,1.10)),
 'armL':('chest',SH),'foreL':('armL',EL_),'handL':('foreL',WR),'itemL':('handL',tuple(float(v) for v in GP)),'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',WRr),'itemR':('handR',tuple(float(v) for v in GO)),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',_m(HIP)),'shinR':('thighR',_m(KN)),'footR':('shinR',_m(AN))}
