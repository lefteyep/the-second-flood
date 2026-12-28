"""UN_GraveGhoul, Grabghul: gebeugter Totengraeber der Leibgarde. Graue, unversehrte Haut, eiserne Grabschaufeln, Sargdeckel als Buckelschutz."""
from untot import *
H=1.95
fig=Fig('GraveGhoul');part=fig.part
GROB=1.4            # Netzweite aller Teile: bei DETAIL=1 rund 7 bis 8 Mio. Dreiecke
_sdf0=fig.sdf
def sdf(n,m,b,lo,hi,h,slack=0.): return _sdf0(n,m,b,lo,hi,h*GROB,slack)
fig.sdf=sdf
MATS={
 'skin':dict(a='#87857E',b='#595252',stain=.30,rough=.58,metal=0,f=13,bump=.95,bf=260,edge='#A9A498',ew=.28,dirt='#241C1C',dw=.95,sss=.07),
 'nail':dict(a='#6E6250',b='#453B30',rough=.42,metal=0,f=40,bump=.2,bf=300,edge='#9A8C74',ew=.4,dirt='#1A1410',dw=.8),
 'eye': dict(a='#A8A697',b='#8B8778',rough=.12,metal=0,f=60,bump=.02,bf=80,edge='#A8A697',ew=0.,dirt='#1E1614',dw=.9),
 'pupille':dict(a='#08080A',b='#050506',rough=.08,metal=0,f=60,bump=.01,bf=80,edge='#08080A',ew=0.,dirt='#050505',dw=.2),
 'iris':dict(a='#4C5657',b='#2B3032',rough=.10,metal=0,f=60,bump=.02,bf=80,edge='#23242A',ew=0.,dirt='#0A0808',dw=.5),
 'rust':dict(a='#77736F',b='#47423E',rough=.46,metal=.9,f=15,bump=.6,bf=80,edge='#C2BFB8',ew=.95,dirt='#17110D',dw=.85,rust=.30),
 'leinen':dict(a='#6B6256',b='#3F3931',stain=.8,rough=.9,metal=0,f=8,bump=.45,bf=430,edge='#928877',ew=.35,dirt='#14100D',dw=.8,sheen=.25),
 'rope':dict(a='#85745A',b='#57492F',rough=.9,metal=0,f=20,bump=.5,bf=500,edge='#B5A483',ew=.4,dirt='#1C150E',dw=.9),
}
# ---------- Koerperachse: Rumpf wird gerade modelliert (x vorn, y quer, s hoch) und dann nach vorn gebogen ----------
T0=np.radians(8);RB=.95;OX,OZ=-.12,.98;CX,CZ=OX+RB*np.cos(T0),OZ-RB*np.sin(T0);SMAX=.70;TM=T0+SMAX/RB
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
SHL=fwd(.090,.250,.578);SHR=SHL*V(1,-1,1)
ELB={1:V(.130,.392,1.075),-1:V(.100,-.405,1.085)};WRI={1:V(.300,.452,.765),-1:V(.250,-.492,.765)}
HIPJ={1:V(-.060,.100,.940),-1:V(-.060,-.100,.940)};KNE={1:V(.130,.178,.530),-1:V(.070,-.188,.520)};ANK={1:V(.020,.198,.100),-1:V(-.100,-.215,.100)}
FTA={1:14.,-1:-20.}
SHO={1:SHL,-1:SHR}
HO=V(.352,0,1.640);HR_=rot(0,9,0)@rot(2.5,0,0);HS=.0106                                 # Kopf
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
def torso_s(T):
    q=T.copy();q[:,1]=np.abs(q[:,1]);x,y,s=q.T
    d=ell(q,(.090,0,.395),(.118,.160,.215));d=smin(d,ell(q,(.066,0,.545),(.088,.190,.088)),.05);d=smin(d,ell(q,(.070,0,.455),(.098,.188,.115)),.04)     # Brustkorb, Schulterguertel
    d=smin(d,ell(q,(.064,0,.165),(.078,.120,.14)),.05);d=smin(d,ell(q,(.055,0,.005),(.088,.148,.105)),.06)  # Bauch, Becken
    d=smin(d,ell(q,(.048,.120,.592),(.060,.115,.040)),.035);d=smin(d,ell(q,(.000,.158,.560),(.046,.075,.058)),.03)      # Schulterdach
    d=smin(d,ell(q,(-.012,.070,-.045),(.080,.080,.085)),.03)
    d=smin(d,ell(q,(.098,0,.150),(.062,.092,.135)),.045)  # gerader Bauchmuskel
    d=smin(d,ell(q,(.055,.060,.150),(.075,.072,.130)),.05)      # schraeger Bauchmuskel
    d=smin(d,tube(q,[(.140,.105,.055),(.095,.138,.095),(.030,.130,.115),(-.012,.070,.090)],[.012,.012,.012,.008],.01),.022)   # Beckenkamm
    # Rippen: schraeg nach vorn fallend
    c=(s+F(.42)*x+F(.10)*y)/F(.0385);rm=sstep(.045,.085,y)*sstep(.0,.035,s-np.interp(x,[0,.055,.11,.16,.19,.21],[.14,.160,.185,.230,.285,.335]).astype(F))*(1-sstep(.43,.50,s))*sstep(-.03,.03,x)
    rib=np.sqrt(np.abs(np.cos(np.pi*c)));d=d-F(.0092)*(rib-F(.55))*rm
    fr=sstep(.16,.19,x)*(1-sstep(.05,.075,y))*sstep(.30,.34,s)*(1-sstep(.52,.55,s));d=d-F(.0028)*np.cos(2*np.pi*(s-F(.25)*y)/F(.038))*fr   # Rippenansaetze am Brustbein
    d=smin(d,tube(q,[(.208,.014,.335),(.192,.060,.285),(.160,.105,.232),(.110,.140,.190),(.055,.140,.165)],[.009,.0115,.0120,.0105,.008],.01),.026)  # Rippenbogen
    d=smax(d,-ell(q,(.212,0,.268),(.030,.040,.050)),.03)                                          # Magengrube
    for k,(a,b) in enumerate((((.128,.150,.345),(.165,.112,.325)),((.120,.156,.310),(.155,.122,.288)),((.120,.150,.380),(.165,.108,.362)))): d=smin(d,mus(q,a,b,.0095,.005,.004),.022)   # Saegemuskel
    # Ruecken
    d=smin(d,mus(q,(-.022,.034,.03),(-.030,.040,.36),.026,.014,.012,flat=(1,0,0),ff=1.2),.02)
    d=smax(d,-tube(q,[(-.056,0,.02),(-.062,0,.30),(-.050,0,.52)],[.012]*3),.022)
    e=(s/F(.036));k=np.round(np.clip(e,1,18));d=smin(d,ln(q*V(1,1,0)-V(-.030,0,0)+np.stack([0*s,0*s,(s-k*F(.036))*F(.8)],-1))-F(.0125),.012)      # Dornfortsaetze
    d=smin(d,mus(q,(.005,.085,.13),(.045,.190,.50),.034,.010,.016,bow=(-.012,.006,0),peak=.62,flat=(1,-.5,0),ff=1.3),.035)    # Latissimus
    d=smin(d,ell(q,(-.030,.128,.485),(.017,.060,.080),rot(-18,0,0)),.018)                         # Schulterblatt
    d=smin(d,tube(q,[(-.040,.075,.525),(-.040,.140,.572),(-.005,.200,.615),(.045,.226,.622)],[.007,.0095,.0105,.012],.01),.013)
    d=smin(d,tube(q,[(-.040,.074,.53),(-.043,.084,.47),(-.036,.108,.408)],[.007,.008,.013],.01),.013)
    d=smin(d,mus(q,(-.032,.118,.455),(.040,.225,.545),.024,.010,.010),.014)                          # Untergraetenmuskel
    d=smin(d,mus(q,(-.030,.012,.44),(-.020,.130,.585),.018,.006,.006,flat=(1,0,0),ff=1.4),.016)
    # Schluesselbein und Gruben
    d=smax(d,-ell(q,(.120,.110,.655),(.022,.050,.024)),.026)
    d=smin(d,tube(q,[(.182,.017,.558),(.176,.065,.580),(.140,.125,.606),(.095,.180,.622),(.055,.222,.626)],[.0130,.0100,.0090,.0100,.0125],.01),.013)
    d=smax(d,-ell(q,(.196,0,.572),(.020,.013,.018)),.012)                                          # Drosselgrube
    d=smax(d,-ell(q,(.190,.120,.565),(.022,.045,.013),rot(22,0,0)),.014)
    # Bauchfalten und Nabel, Linea alba
    fo=(1-sstep(.10,.14,y))*sstep(.03,.07,s)*(1-sstep(.20,.25,s))*sstep(.05,.10,x);d=d+F(.0050)*np.exp(-((s-F(.158)+F(.25)*y*y/F(.1)+F(.006)*noise(T,14,3))/F(.006))**2)*fo+F(.0050)*np.exp(-((s-F(.112)+F(.2)*y+F(.005)*noise(T,14,4))/F(.006))**2)*fo
    d=d+F(.0016)*np.exp(-(y/F(.008))**2)*sstep(.05,.09,s)*(1-sstep(.26,.31,s))*sstep(.06,.1,x)
    return d
def torso(P): T,k=unbend(P);return torso_s(T)*k
def neck(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);a=fwd(.045,0,.640);b=hw(-3.2,0,-3.0)
    d=mus(P,a,b,.056,.066,.052,bow=(-.004,0,.008))
    d=smin(d,mus(P,fwd(.110,0,.585),hw(3.0,0,-7.2),.046,.058,.046),.04);m=hw(-.8,6.2,-3.2);d=smin(d,mus(q,fwd(.186,.014,.560),m,.0165,.0075,.013,bow=(.004,.012,0)),.016)            # Kopfwender
    d=smin(d,mus(q,fwd(.150,.075,.600),m+V(-.006,0,-.01),.0115,.006,.010,bow=(.0,.006,0)),.010)
    d=smin(d,mus(q,fwd(.045,.215,.618),hw(-6.5,2.8,-.5),.030,.012,.022,bow=(-.022,-.040,-.010),flat=(-.4,.3,.8),ff=1.2),.045)    # Kapuzenmuskel
    d=smin(d,mus(P,fwd(-.012,0,.56),hw(-8.,0,-1.),.040,.026,.030,bow=(-.012,0,.012)),.028)
    d=smin(d,tube(P,[fwd(.165,0,.60),lerp(fwd(.165,0,.60),hw(4.6,0,-10.5),.42),lerp(fwd(.165,0,.60),hw(4.6,0,-10.5),.72)],[.015,.0165,.013],.01),.014)      # Luftroehre
    d=smin(d,ell(P,lerp(fwd(.165,0,.60),hw(4.6,0,-10.5),.60)+V(.010,0,-.006),(.014,.011,.017)),.010)                      # Kehlkopf
    0 and smin(d,tube(q,[hw(5.2,2.0,-9.6),lerp(hw(5.,2.2,-9.6),fwd(.180,.045,.585),.55)+V(.006,0,-.004),fwd(.182,.050,.585)],[.0055,.0050,.0050]),.018)    # Halsfalten
    n=norm(b-a);h=(P-a)@n;w=np.abs(np.cos(np.pi*(h/F(.0165)+F(1.1)*noise(P,16,7))))**F(7);d=d+F(.0022)*w*(F(.6)+F(.6)*noise(P,24,9))*sstep(-.02,.01,h)      # Querfalten
    return d
def arm(P,sd):
    S,E,W=SHO[sd],ELB[sd],WRI[sd];ax=norm(E-S);a2=norm(W-E);f=norm(a2-ax*(a2@ax));l=np.cross(ax,f);l=l if l[1]*sd>0 else -l;f2=norm(-ax-a2*(-ax@a2));L1,L2=ln(E-S),ln(W-E)
    A=lambda t,u=0.,v=0.:S+ax*F(t*L1)+f*F(u)+l*F(v)
    B=lambda t,u=0.,v=0.:E+a2*F(t*L2)+f2*F(u)+l*F(v)
    d=mus(P,S-ax*F(.01),E,.0455,.046,.034,peak=.42);d=smin(d,mus(P,E-a2*F(.01),W,.0415,.034,.0245,peak=.34),.03)
    m=lambda x,y,s:fwd(x,y*sd,s)
    ins=A(.52,.004,.026);d=smin(d,mus(P,m(.120,.200,.612),ins,.028,.012,.006,bow=f*.024+l*.010,peak=.40),.018)       # Deltamuskel, drei Koepfe
    d=smin(d,mus(P,m(.055,.232,.624),ins,.032,.015,.006,bow=l*.031,peak=.42),.022);d=smin(d,ell(P,m(.052,.226,.612),(.017,)*3),.022)
    d=smin(d,mus(P,m(-.010,.205,.605),ins,.028,.012,.006,bow=-f*.022+l*.014,peak=.40),.018)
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
    # Pectoralis: Faecher vom Brustbein zum Oberarm
    I=A(.20,.026,-.010)
    for k,(o,r) in enumerate((((.160,.080,.572),.0190),((.186,.024,.530),.0230),((.203,.022,.488),.0240),((.212,.024,.445),.0225),((.208,.034,.408),.0190))):
        d=smin(d,mus(P,m(*o),I+ax*F(.012*(2-k)),r,.007,.0075,bow=fwd(.02,0,.45)*0+frame(.45)[0]*F(.010)-V(0,sd*.004,0)+V(0,0,-.004*k),peak=.50,flat=frame(.45)[0],ff=1.25),.017)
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
FS=1.13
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
HF={}
for _s in(1,-1):
    HF[_s]=hand_frame(WRI[_s]-ELB[_s],(.62,-_s*.74,.10),(-.7,-_s*.7,-.2))
HSC=1.16;GR=.0135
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
# ---------- Kopf, cm, Mitte zwischen den Ohren ----------
def face_cm(p):
    p=p.copy();p[:,1]+=F(.10)*np.sin(p[:,2]*F(.35))+F(.05);q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=smin(ell(p,(-1.7,0,4.4),(9.4,7.3,7.2)),ell(p,(3.4,0,4.6),(5.5,5.9,5.8)),3.)
    d=smax(d,-ell(q,(3.8,8.7,2.0),(4.0,2.3,3.9)),2.)                                                          # Schlaefen
    d=smin(d,ell(p,(4.6,0,-3.4),(4.5,4.0,4.8)),2.);d=smin(d,ell(p,(1.0,0,-4.),(5.2,5.3,5.)),2.)
    d=smin(d,tube(q,[(-.6,6.1,-1.6),(-.7,6.0,-4.8),(.6,5.6,-7.3),(3.6,4.4,-9.0),(6.6,2.3,-9.9),(7.7,0,-10.1)],[1.0,1.1,1.25,1.1,1.15,1.3],.8),1.5)          # Unterkiefer
    d=smin(d,ell(q,(8.2,.85,-9.9),(1.35,1.35,1.25)),1.0)                                                     # Kinn
    d=smin(d,tube(q,[(7.6,2.9,-1.7),(6.5,4.7,-1.5),(4.0,5.7,-.9),(.4,6.1,-.4)],[1.05,1.15,.95,.75],.7),1.6)       # Jochbein
    d=smin(d,tube(q,[(8.75,0,2.7),(8.75,2.5,3.35),(7.3,4.8,2.7),(6.1,5.35,1.0)],[.80,1.10,.92,.68],.6),1.1)       # Brauenbogen
    d=smax(d,-smin(ell(q,(9.6,3.25,.55),(3.2,2.15,1.75),rot(0,0,12)),ell(q,(9.4,2.0,.4),(2.0,1.2,1.3)),.8),1.1)         # Augenhoehle
    d=smin(d,ell(q,(5.3,3.3,-4.0),(3.1,2.5,3.6)),2.);d=smax(d,-ell(q,(6.6,6.9,-5.0),(2.7,2.0,2.6),rot(0,15,0)),2.4)                                               # hohle Wange
    # Nase
    n=tube(p,[(8.7,0,2.4),(9.5,0,.9),(10.55,0,-.5),(11.45,0,-2.0)],[.72,.66,.74,.86],.7);n=smin(n,ell(p,(11.35,0,-2.35),(1.05,.95,.88)),.6);n=smin(n,ell(q,(10.2,1.12,-2.70),(1.15,.72,.84),rot(0,20,0)),.55)
    n=smin(n,ell(p,(9.8,0,-2.6),(1.5,1.1,1.1)),.9);n=smax(n,-ell(q,(10.75,.62,-3.35),(.78,.34,.75),rot(0,25,10)),.30);d=smin(d,n,.75)
    # Mund, geschlossen
    zm=F(-6.15)-F(.055)*y*y+F(.05)*np.sin(p[:,1]*3.);xm=F(9.35)-F(.12)*y*y
    d=smin(d,ell(p,(6.6,0,-5.7),(2.9,2.9,2.3)),1.2)
    lp=np.sqrt((x-xm+F(.55))**2*F(.8)+((z-zm-F(.42))*F(1.15))**2);lu=np.maximum(lp-F(.62)*np.sqrt(np.clip(1-(y/F(2.75))**2,.02,1)),y-F(2.9));d=smin(d,lu,.55)
    lp=np.sqrt((x-xm+F(.62))**2*F(.8)+((z-zm+F(.52))*F(1.05))**2);lo=np.maximum(lp-F(.74)*np.sqrt(np.clip(1-(y/F(2.5))**2,.02,1)),y-F(2.7));d=smin(d,lo,.55)
    mk=1-sstep(2.5,3.15,y);d=d+F(.42)*np.exp(-((z-zm)/F(.17))**2)*mk*(x>5)
    d=smax(d,-ell(q,(8.2,3.05,-6.85),(1.0,.35,.75),rot(18,0,0)),.6)                                               # Mundwinkel
    d=smax(d,-ell(p,(10.2,0,-7.95),(1.15,1.9,.42)),.7);d=smax(d,-ell(p,(10.75,0,-4.35),(.95,.26,.85)),.35)           # Kinnfurche, Philtrum
    # Falten
    def crease(pts,w,h,k): 
        nonlocal d
        t=tube(q,pts,.0);d=d+F(h)*np.exp(-(t/F(w))**2)
    d=smin(d,tube(q,[(9.0,2.5,-2.3),(8.1,3.9,-3.9),(7.0,4.5,-5.9)],[.35,.60,.35],.4),1.5)
    for pts,w,h in(([(10.0,1.95,-2.2),(9.2,2.75,-3.7),(8.3,3.45,-5.4),(7.4,3.65,-7.0)],.28,.34),([(8.3,2.9,-7.1),(7.8,2.95,-8.4),(7.3,2.8,-9.3)],.22,.26),([(8.7,1.6,-.75),(8.3,2.9,-1.55),(7.4,4.4,-1.25)],.26,.22),([(8.4,1.9,-1.55),(7.9,3.2,-2.35),(7.0,4.6,-2.2)],.2,.18),
        ([(9.6,.60,2.1),(9.55,.68,3.0),(9.1,.95,3.9)],.26,.20),([(6.6,5.3,.5),(5.6,6.3,.9),(4.4,6.9,1.6)],.16,.18),([(6.5,5.3,.0),(5.4,6.4,-.1),(4.2,7.0,.1)],.16,.18),([(6.6,5.2,.9),(5.7,6.1,1.7),(4.7,6.7,2.6)],.15,.14),
        ([(5.6,5.0,-3.2),(5.4,4.9,-5.5),(5.0,4.7,-7.6)],.28,.22),([(4.2,5.6,-3.4),(4.1,5.5,-5.6),(3.9,5.2,-7.6)],.28,.16),([(9.6,.3,.75),(9.3,1.0,.55)],.16,.22)): crease(pts,w,h,0)
    fm=sstep(3.6,4.6,z)*(1-sstep(7.5,9.0,z))*sstep(3.0,5.5,x);zz=z-F(.28)*np.cos(y*F(.95))-F(.35)*noise(p,.45,5);d=d+F(.13)*fm*(np.abs(np.cos(zz*F(np.pi/1.05)))**F(8))*(F(.7)+F(.5)*noise(p,.6,8))
    # Lider
    c=V(6.95,3.20,.55);w=q-c;rr=ln(w);op=np.abs(w[:,2]+F(.18)+F(.10)*w[:,1])-F(.40)*np.sqrt(np.clip(1-(w[:,1]/F(1.35))**2,0,1));op=np.maximum(op,np.abs(w[:,1])-F(1.40))
    lid=np.maximum(np.maximum(rr-F(1.66),F(1.30)-rr),-op);lid=smax(lid,-(w[:,0]+F(.1)),.3);d=smin(d,lid,.42)
    d=d+F(.13)*np.exp(-((rr-F(1.62)-F(.25)*(w[:,2]>0))/F(.13))**2)*(w[:,2]>.55)*(w[:,0]>-.6)
    d=np.maximum(d,-np.maximum(np.maximum(op,F(.9)-rr),rr-F(2.0)))
    return d+F(.050)*fbm(p,1.1,4,3)+F(.022)*np.abs(noise(p,3.2,6))+F(.012)*noise(p,6.5,7)
EYC=(6.95,3.20,.55)
def hq(P): return (loc(P,HO,HR_)/F(HS)).astype(F)
def headskin(P):
    bd=ell(P,hw(1.,0,0),(.135,.105,.155));h=near(P,bd,lambda p:face_cm(hq(p))*F(HS),.09);return smin(h,neck(P),.018)
# ---------- Haut als ein Feld ----------
def fine(P): return F(.0016)*fbm(P,24,3,2)+F(.0009)*np.abs(noise(P+F(.01)*np.stack([noise(P,20,11)]*3,-1),62,4))+F(.0004)*np.abs(noise(P,150,6))+F(.0002)*noise(P,260,5)
ABD={s:lambda P,s=s:np.minimum(cap(P,SHO[s],ELB[s],.075,.055),cap(P,ELB[s],WRI[s],.055,.035)) for s in(1,-1)}
LBD={s:lambda P,s=s:U(cap(P,HIPJ[s],KNE[s],.10,.065),cap(P,KNE[s],ANK[s],.065,.04),cap(P,ANK[s]*V(1,1,0)+V(0,0,.04),ANK[s]*V(1,1,0)+V(0,0,.04)+rot(0,0,FTA[s])@V(.15,0,0),.06)) for s in(1,-1)}
def chestpec(P,s): return cap(P,SHO[s],fwd(.17,.03*s,.47),.07,.07)
def skin(P,legs=True,arms=True):
    d=smin(near(P,cap(P,fwd(.06,0,-.02),fwd(.07,0,.52),.19,.20),torso,.09),near(P,cap(P,fwd(.06,0,.60),HO,.11,.09),neck),.022)
    if arms:
        for s in(1,-1): d=smin(d,near(P,np.minimum(ABD[s](P),chestpec(P,s)),lambda p:arm(p,s),.055),.014)
    if legs:
        for s in(1,-1): d=smin(d,near(P,LBD[s](P),lambda p:leg(p,s),.06),.03)
    return d
def label(C):
    """welcher Knochen gehoert zu welchem Dreieck"""
    n=['chest','head'];ds=[near(C,cap(C,fwd(.06,0,-.02),fwd(.07,0,.52),.19,.20),torso,.09)+.0,cap(C,lerp(fwd(.05,0,.64),HO,.52),HO,.055,.10)]
    for s,k in((1,'L'),(-1,'R')):
        a=norm(ELB[s]-SHO[s]);n+=['arm'+k,'fore'+k,'thigh'+k,'shin'+k,'foot'+k]
        ds+=[cap(C,SHO[s]+a*F(.02),ELB[s],.050,.043),cap(C,ELB[s],WRI[s],.043,.03),cap(C,HIPJ[s],KNE[s],.08,.045),cap(C,KNE[s],ANK[s]+V(0,0,.03),.045,.03),cap(C,ANK[s]*V(1,1,0)+V(-.03,0,.04),ANK[s]*V(1,1,0)+V(0,0,.02)+rot(0,0,FTA[s])@V(.13,0,0),.045,.04)]
    C_=C
    for s,i in((1,2),(-1,7)):
        for J,a,b,u,v in((ELB[s],SHO[s],WRI[s],i,i+1),(KNE[s],HIPJ[s],ANK[s],i+2,i+3)): t=np.clip((C_-J)@norm(norm(J-a)+norm(b-J)),-.05,.05)*F(.5);ds[u]=ds[u]+t;ds[v]=ds[v]-t      # Schnitt quer durchs Gelenk
    return np.array(n)[np.argmin(np.stack(ds,-1),-1)]
def skinpart(name,bone,lo,hi,h,ex=None,fn=None):
    def d():
        hh=h*GROB*DETAIL_();l=np.floor(np.asarray(lo)/hh)*hh;v,f=mesh((lambda P:skin(P)+fine(P)) if fn is None else fn,l,hi,hh,.012);C=v[f].mean(1);ok=label(C)==bone
        if ex is not None: ok&=ex(C)
        f=f[ok];u=np.unique(f);mp=np.zeros(len(v),int);mp[u]=np.arange(len(u));return v[u],mp[f].astype(np.int32)
    fig.jobs.append((name,'skin',bone,d))
import sdfkit
def DETAIL_(): return sdfkit.DETAIL
skinpart('haut_rumpf','chest',(-.20,-.32,.90),(.32,.32,1.66),.0014)
for s,k in((1,'L'),(-1,'R')):
    a,b,c=SHO[s],ELB[s],WRI[s]
    skinpart('haut_arm'+k,'arm'+k,np.minimum(a,b)-.10,np.maximum(a,b)+.10,.0014)
    skinpart('haut_unterarm'+k,'fore'+k,np.minimum(b,c)-.08,np.maximum(b,c)+.08,.0014,ex=lambda C,s=s:(C-WRI[s])@norm(WRI[s]-ELB[s])<-.014)
    a,b,c=HIPJ[s],KNE[s],ANK[s]
    skinpart('haut_knie'+k,'thigh'+k,b-.11,b+V(.11,.11,.16),.0014,ex=lambda C:C[:,2]<.67)
    skinpart('haut_wade'+k,'shin'+k,np.minimum(b,c)-.10,np.maximum(b,c)+.10,.0014)
    skinpart('haut_fuss'+k,'foot'+k,c*V(1,1,0)+V(-.13,-.13,-.005),c*V(1,1,0)+V(.26,.13,.18),.0011)
    fig.sdf('zehennaegel'+k,'nail','foot'+k,c*V(1,1,0)+V(.05,-.13,-.0),c*V(1,1,0)+V(.26,.13,.06),.0009)(lambda P,s=s:toenails(P,s))
    fig.sdf('hand'+k,'skin','hand'+k,WRI[s]-.17,WRI[s]+.17,.0010,.004)(lambda P,s=s:smin(fleshfist((P-WRI[s])@HF[s]),cap(P,WRI[s]-norm(WRI[s]-ELB[s])*.05,WRI[s]+norm(WRI[s]-ELB[s])*.01,.0245,.0255),.016)+F(.35)*fine(P))
    fig.sdf('daumennagel'+k,'nail','hand'+k,WRI[s]-.17,WRI[s]+.17,.0008,.004)(lambda P,s=s:thumbnail((P-WRI[s])@HF[s]))
skinpart('gesicht','head',(.20,-.13,1.44),(.52,.13,1.80),.00085,fn=lambda P:headskin(P)+F(.0004)*fbm(P,40,2))
@sdf('augen','eye','head',(.38,-.07,1.60),(.46,.07,1.69),.0008)
def _(P): q=hq(P);q[:,1]=np.abs(q[:,1]);return (ln(q-V(*EYC))-F(1.34))*F(HS)
@sdf('iris','iris','head',(.38,-.07,1.60),(.46,.07,1.69),.0006)
def _(P):
    q=hq(P);q[:,1]=np.abs(q[:,1]);w=q-V(*EYC);a=norm((1,.0,-.10));return np.maximum(np.abs(ln(w)-F(1.33))-F(.05),ln(w-(w@a)[:,None]*a)-F(.66))*F(HS)
@sdf('pupillen','pupille','head',(.38,-.07,1.60),(.46,.07,1.69),.0005)
def _(P):
    q=hq(P);q[:,1]=np.abs(q[:,1]);w=q-V(*EYC);a=norm((1,.0,-.10));return np.maximum(np.abs(ln(w)-F(1.385))-F(.05),ln(w-(w@a)[:,None]*a)-F(.27))*F(HS)

# ================= AUSRUESTUNG =================
import hashlib
_CD=os.path.expanduser('~/un/cache')
def merk(key,arr,fn):
    """Zwischenspeicher fuer gerechneten Stoff"""
    f=f'{_CD}/GraveGhoul_{hashlib.md5(key.encode()+b"".join(np.round(a,5).tobytes() for a in arr)).hexdigest()[:12]}.npy'
    if os.path.exists(f): return np.load(f)
    r=fn();np.save(f,r);return r
def sweep(pts,r,n=10):
    """Schlauch entlang einer Linie"""
    p=np.asarray(pts,F);t=norm(np.gradient(p,axis=0));u=norm(np.cross(t[0],(.31,.17,.93)));U_=[u]
    for i in range(1,len(p)): u=norm(u-t[i]*(u@t[i]));U_.append(u)
    U_=np.array(U_);W_=np.cross(t,U_);a=np.arange(n)*2*np.pi/n;r=np.broadcast_to(r,(len(p),))
    v=(p[:,None]+(U_[:,None]*np.cos(a)[None,:,None]+W_[:,None]*np.sin(a)[None,:,None])*r[:,None,None]).reshape(-1,3);f=[]
    I=np.arange(len(p)*n).reshape(len(p),n);A,B,C,D=I[:-1],I[1:],np.roll(I[1:],-1,1),np.roll(I[:-1],-1,1);f=np.concatenate([np.stack([A,D,C],-1).reshape(-1,3),np.stack([A,C,B],-1).reshape(-1,3)])
    v=np.concatenate([v,p[[0,-1]]]);m=len(p)*n;e0=np.stack([np.roll(I[0],-1),I[0],0*I[0]+m],-1);e1=np.stack([I[-1],np.roll(I[-1],-1),0*I[0]+m+1],-1);return v.astype(F),np.concatenate([f,e0,e1]).astype(np.int32)
def rope(pts,R,pitch=6.):
    """Geschlagenes Seil aus drei Litzen, jede mit feinen Garnen"""
    p=resample(pts,.0032*DETAIL_());t=norm(np.gradient(p,axis=0));u=norm(np.cross(t[0],(.31,.17,.93)));us=[u]
    for i in range(1,len(p)): u=norm(u-t[i]*(u@t[i]));us.append(u)
    us=np.array(us);w=np.cross(t,us);s=np.arange(len(p))*.0032*DETAIL_();out=[]
    for k in range(3):
        a=s*2*np.pi/(R*pitch)+k*2*np.pi/3;c=p+(us*np.cos(a)[:,None]+w*np.sin(a)[:,None])*F(R*.50);v,f=sweep(c,R*.56,14);m=len(p)*14
        i=np.arange(m);j,l=i//14,i%14;cc=c[j];v[:m]=cc+(v[:m]-cc)*(1+.075*np.cos(l*2*np.pi/14*5+s[j]*2*np.pi/(R*2.2)))[:,None].astype(F);out.append((v,f))
    return join(out)
def onto(pts,fn,off,it=8):
    p=np.asarray(pts,F).copy()
    for _ in range(it): p-=grad(fn,p,.004)*(fn(p)-F(off))[:,None]*F(.9)
    for _ in range(4): p[1:-1]=p[1:-1]*F(.5)+(p[:-2]+p[2:])*F(.25)
    return p
# ---------- Hose, Binden ----------
def hosenfeld(P):
    d=near(P,cap(P,fwd(.06,0,-.02),fwd(.07,0,.2),.19,.20),torso,.09)
    for s in(1,-1): d=smin(d,near(P,cap(P,HIPJ[s],KNE[s],.10,.065),lambda p:leg(p,s)),.05)
    return d
def saum(P): return F(.632)+F(.028)*noise(P*V(1,1,.0),16,5)+F(.012)*noise(P*V(1,1,0),50,6)
def hose(P):
    z=P[:,2];w=P*V(1,1,.55)+np.stack([noise(P,6,8)*F(.02)]*3,-1);fa=F(.0085)*np.abs(noise(w,15,3))+F(.0026)*np.abs(noise(w,55,4));kn=np.exp(-((z-F(.70))/F(.055))**2)*F(.0016)*np.sin((z+F(.24)*np.abs(P[:,0])+F(.02)*noise(P,12,2))*F(300))
    d=hosenfeld(P)-F(.0135)-fa-F(.010)*sstep(.74,.64,z);h=saum(P);d=d-F(.0022)*(np.abs(z-h-F(.012))<.006)
    return smax(smax(d,h-z,.004),z-F(1.050),.006)+F(.0004)*fbm(P,130,2)
def filt(m,ok): v,f=m;f=f[ok(v[f].mean(1))];u=np.unique(f);mp=np.zeros(len(v),int);mp[u]=np.arange(len(u));return v[u],mp[f].astype(np.int32)
HMAT='leinen'
_hb=lambda C:np.where(C[:,2]>.90-.35*np.abs(C[:,1]),0,np.where(C[:,1]>0,1,-1))
for nm,bn,k,lo,hi in(('hose_becken','hips',0,(-.25,-.26,.76),(.16,.26,1.07)),('hoseL','thighL',1,(-.20,-.02,.57),(.26,.30,.94)),('hoseR','thighR',-1,(-.22,-.31,.57),(.20,.02,.94))):
    fig.jobs.append((nm,HMAT,bn,lambda k=k,lo=lo,hi=hi:filt(mesh(hose,np.floor(np.array(lo)/(.0025*DETAIL_()))*.0025*DETAIL_(),hi,.0025*DETAIL_(),.012),lambda C:_hb(C)==k)))
def binde(P,d,a,b,pitch,seed,th=.0022):
    """gewickelte Leinenbinde auf der Haut d zwischen a und b"""
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);n=(b-a)/F(L);z=(P-a)@n;e=norm(np.cross(n,(.3,1,.2)));g=np.cross(n,e);an=np.arctan2((P-a)@g,(P-a)@e)
    t=z/F(pitch)+an/F(2*np.pi)+F(.30)*noise(P,9,seed);k=t-np.floor(t);dd=d-F(th)-F(.0032)*(1-k)**F(.6)-F(.0011)*np.abs(noise(P*V(1,1,2.5),60,seed+1))
    return smax(smax(dd,-z+F(.004)*noise(P,60,seed),.002),z-F(L)+F(.004)*noise(P,60,seed+2),.002)
for s,k in((1,'L'),(-1,'R')):
    K,A_=KNE[s],ANK[s];lo,hi=np.minimum(K,A_)-.10,np.maximum(K,A_)+.10
    fig.sdf('wadenbinde'+k,'shroud','shin'+k,lo,hi,.0013,.006)(lambda P,s=s,K=K,A_=A_:binde(P,near(P,LBD[s](P),lambda p:leg(p,s)),lerp(K,A_,F(.50 if s>0 else .62)),lerp(K,A_,F(.93)),.030,3+s))
    fig.sdf('fussbinde'+k,'shroud','foot'+k,A_*V(1,1,0)+V(-.12,-.12,-.005),A_*V(1,1,0)+V(.2,.12,.14),.0012,.006)(lambda P,s=s,A_=A_:np.maximum(binde(P,near(P,LBD[s](P),lambda p:leg(p,s)),A_*V(1,1,0)+rot(0,0,FTA[s])@V(-.012,0,.075),A_*V(1,1,0)+rot(0,0,FTA[s])@V(.072,0,.040),.032,8+s),F(.0008)-P[:,2]))
fig.sdf('armbindeL','shroud','foreL',np.minimum(ELB[1],WRI[1])-.08,np.maximum(ELB[1],WRI[1])+.08,.0012,.006)(lambda P:binde(P,near(P,ABD[1](P),lambda p:arm(p,1)),lerp(ELB[1],WRI[1],F(.16)),lerp(ELB[1],WRI[1],F(.60)),.030,17))
# ---------- Guertel ----------
SB=.072
def _hull():
    from scipy.spatial import ConvexHull
    a=np.radians(np.arange(0,360,4));D=np.stack([np.cos(a),np.sin(a),0*a],-1).astype(F);p=shoot(torso_s,np.tile(V(.055,0,SB),(len(a),1)),D,.3,90)[:,:2];return p[ConvexHull(p).vertices]
BHU=_hull()
def belt_d(P):
    T,_=unbend(P);return poly(T[:,0],T[:,1],BHU),T
@sdf('guertel','leather','hips',(-.24,-.24,.95),(.16,.24,1.16),.0014)
def _(P):
    d,T=belt_d(P);z=T[:,2]-F(SB)-F(.004)*noise(P,8,2);r=slab(np.maximum(np.abs(z)-F(.030),np.abs(d-F(.0205))-F(.0052)),0*z,.0,0)
    return r-F(.0018)*sstep(.0045,.0025,np.abs(np.abs(z)-F(.0245)))+F(.0012)*fbm(P,46,3)
def ring_pt(a,s=SB,o=.027):
    p=shoot(lambda T:poly(T[:,0],T[:,1],BHU)-F(o),V(.055,0,s)[None],V(np.cos(a),np.sin(a),0)[None],.4,200)[0];n=norm(grad(lambda T:poly(T[:,0],T[:,1],BHU),p[None],.01)[0]*V(1,1,0));f,u=frame(max(s,0));return fwd(p[0],p[1],s),norm(f*n[0]+V(0,n[1],0)),u
BP,BN,BU=ring_pt(0.);BB=basis(BN,BU);BKV=coffin(.112,.140,.62,.52,.30)
@sdf('schnalle','silver','hips',BP-.10,BP+.10,.0010)
def _(P):
    q=(P-BP-BN*F(.004))@BB;a,b=plate(q,BKV,.0065,.17,.011,.006,.0010,.0012,3);u,y,n=curved(q,.17);return U(a,b,slab(crown2d(u,y-F(.006),.030),n-F(.0075),.005,.002),rivets(q,walk(BKV,.05,.0055),.0036,.17,.005))
@sdf('guertelnieten','silver','hips',(-.25,-.25,.95),(.17,.25,1.16),.0012)
def _(P):
    d,T=belt_d(P);a=np.arctan2(T[:,1],T[:,0]-F(.055));r=None
    for k in range(3,22):
        t=2*np.pi*k/24
        p,n,u=ring_pt(t);e=ell(P,p,(.0062,.0062,.0045),basis(n,u));r=e if r is None else np.minimum(r,e)
    return r
def tasche(P):
    p,n,u=ring_pt(np.radians(78),SB-.045,.045);return (P-p)@basis(n,(0,0,1))
@sdf('tasche','leather','hips',(-.18,.10,.86),(.14,.30,1.10),.0013)
def _(P):
    q=tasche(P)+V(.0,.012,0);x,y,z=q.T;b=box(q*V(1,1,1+0.),(0,-.012,0),(.056-.0,.060,.026),.020)+F(.004)*np.sin(x*F(70))*sstep(.0,.04,y)*.5+F(.0022)*fbm(P,30,3,4)
    fl=slab(np.maximum(np.maximum(np.abs(x)-F(.060),np.abs(y-F(.022))-F(.030)-F(.010)*np.cos(x*26)),-z-F(.02)),z-F(.028)+F(4.5)*np.minimum(x*x,.01)-F(.004)*0,.0032,.001);st=box(q,(0,.0,.030),(.010,.042,.004),.002)
    return U(b,fl,st)+F(.0008)*fbm(P,60,2)
# ---------- Seilgeschirr ----------
def hautrumpf(P): 
    d=smin(torso(P),neck(P),.022)
    for s in(1,-1): d=smin(d,near(P,np.minimum(ABD[s](P),chestpec(P,s)),lambda p:arm(p,s)),.014)
    return d
BSC=fwd(.232,0,.425);BSF,BSU=frame(.425);BSB=basis(BSF,BSU);BSV=coffin(.098,.128,.62,.50,.30)
SEILE=[[(-.125,-.120,.62),(-.06,-.132,.655),(.04,-.135,.655),(.11,-.128,.63),(.17,-.105,.575),(.21,-.075,.51),(.225,-.035,.46)],
       [(-.125,.120,.62),(-.06,.132,.655),(.04,.135,.655),(.11,.128,.63),(.17,.105,.575),(.21,.075,.51),(.225,.035,.46)],
       [(.225,-.032,.395),(.205,-.075,.35),(.165,-.120,.300),(.10,-.155,.255),(.03,-.155,.215),(-.03,-.130,.19)],
       [(.225,.032,.395),(.205,.075,.35),(.165,.120,.300),(.10,.155,.255),(.03,.155,.215),(-.03,.130,.19)]]
def seil(k):
    a=SEILE[k];p=resample(np.array([fwd(*q) for q in a]),.012);q=onto(p,hautrumpf,.0125)
    if k<2: e=lpt(.118 if k==0 else -.118,.262,-.040);m=lerp(e,q[1],F(.5))+V(0,0,.012);q=np.concatenate([[e],[m],q[2:]])
    else: q[-1]=p[-1]
    return resample(q,.010)
@part('seile','rope','chest')
def _():
    r=[rope(seil(k),.0098) for k in range(4)]
    for k in(-1,1):        # Schlinge um die Leiste
        for j in(-1,0,1): r.append(rope(np.array([lpt(k*.118+j*.017+.004*np.sin(t),.262+.036*np.cos(t),-.022+.020*np.sin(t)) for t in np.linspace(0,2*np.pi,26)]),.0085))
    return join(r)
@sdf('brustschliesse','silver','chest',BSC-.09,BSC+.09,.0010)
def _(P):
    q=(P-BSC)@BSB;a,b=plate(q,BSV,.0060,.16,.0105,.008,.0012,.0015,5);u,y,n=curved(q,.16);return U(a,b,slab(crown2d(u,y-F(.008),.028),n-F(.0085),.0048,.002),rivets(q,[(x,y_) for x in(-.033,.033) for y_ in(-.040,.047)],.0055,.16,.006))
@part('guertelseil','rope','hips')
def _():
    p=[];
    for t in np.radians(np.arange(-150,215,6)): q,n,u=ring_pt(t,SB-.047-.012*np.cos(t-.6),.026);p.append(q)
    a,n,u=ring_pt(np.radians(-42),SB-.050,.034)
    e=[a+V(.004,-.004,-.02*k)+V(.004*np.sin(k),.003*np.cos(k*1.3),0) for k in range(12)];f=[a+V(-.004,-.012,-.02*k)+V(.004*np.cos(k),.003*np.sin(k*1.1),0) for k in range(9)]
    kn=[a+V(*(basis(n,(0,0,1))@V(.017*np.cos(t),.014*np.sin(2*t),.012+.008*np.sin(t)))) for t in np.linspace(0,6.6,30)]
    return join([rope(p,.0090),rope(np.array(e),.0085),rope(np.array(f),.0085),rope(np.array(kn),.0088)])
# ---------- Sargdeckel auf dem Ruecken ----------
LU=norm((.342,0,.940));LN=norm((-.940,0,.342));LO=V(-.090,0,1.452);LB=basis(LN,LU);LV=coffin(.430,.860,.60,.50,.25);LR=.62;LF=coffin(.285,.640,.58,.48,.25)
def lq(P):
    q=(P-LO)@LB;u,y,n=curved(q,LR);d=poly(u,y,LV);p=np.stack([u,y,n*0],-1).astype(F);bite=ell(p,(-.215,.02,0),(.030,.060,9))+F(.016)*noise(p,34,5);b2=ell(p,(.10,-.43,0),(.050,.028,9))+F(.016)*noise(p,38,6)
    lift=F(.024)*np.clip((-d-F(.030))/F(.050),0,1);return q,u,y,n-lift,np.maximum(d,-np.minimum(bite,b2)),d,p
def lpt(u,y,n): return LO+LB@V((LR+n)*np.sin(u/LR),y,(LR+n)*np.cos(u/LR)-LR)
Llo,Lhi=V(-.34,-.24,1.00),V(.12,.24,1.92)
@sdf('sargholz','wood','chest',Llo,Lhi,.0016)
def _(P):
    q,u,y,n,d,_,p=lq(P);k=(u+.215)/.0717+.03*np.sin(y*4);fr=np.abs(k-np.round(k))*F(.0717);g=F(.0013)*fbm(np.stack([u*9,y*.6,np.floor(k+.5)*3],-1).astype(F),14,4);off=F(.0030)*noise(np.stack([np.round(k)*5.,k*0,k*0],-1).astype(F),1.,2)
    return np.maximum(slab(d,n-off,.0095,.003),-np.maximum(fr-F(.0017),-(np.abs(n)-F(.005))))*F(.93)+g
@sdf('sargfeld','paint','chest',Llo,Lhi,.0015)
def _(P):
    q,u,y,n,d,_,p=lq(P);i=poly(u,y,LF);cr=np.abs(u-F(.050)+F(.12)*(y+F(.05))+F(.018)*noise(p,14,4));crack=np.where((y>-.24)&(y<.12),cr-F(.0017),F(1.))
    return np.maximum(slab(np.maximum(i,d+F(.02)),n-F(.0110),.0050,.004),-crack)*F(.93)+F(.0009)*fbm(np.stack([u*5,y,n*0],-1).astype(F),16,3,3)
LB_=[(.195,.205),(-.130,.185),(-.300,.150)]
@sdf('sargbeschlag','silver','chest',Llo,Lhi,.0013)
def _(P):
    q,u,y,n,d,d0,p=lq(P);rim=np.maximum(slab(np.abs(d0+F(.012))-F(.016),n,.0150,.004),d-F(.0045));inn=slab(np.abs(poly(u,y,LF)+F(.004))-F(.0055),n-F(.0160),.0045,.002)
    b=[slab(np.maximum(np.abs(y-F(yy)-F(.03)*np.abs(u)/F(.2))-F(.0155),np.abs(u)-F(hw_)),n-F(.0150),.0048,.0018) for yy,hw_ in LB_[1:]]
    cw=slab(crown2d(u,y-F(.105),.100),n-F(.0150),.0090,.004);sp=slab(np.maximum(np.abs(u)-F(.0105),np.maximum(np.abs(y+F(.12))-F(.190),y-F(.04))),n-F(.0140),.0048,.002)
    k=np.stack([u,y,n],-1);rv=U(*[ell(k,(a,c,.0150),(.0066,.0066,.0055)) for a,c in walk(LV,.072,.012)]);rv=np.maximum(rv,d-F(.004));r2=U(*[ell(k,(x,yy+.03*abs(x)/.2,.0205),(.0055,.0055,.0045)) for yy,_h in LB_[1:] for x in(-.12,-.06,.06,.12)])
    return U(rim,inn,*b,cw,sp,rv,r2)*F(.93)+F(.0009)*fbm(P,55,3,4)
@sdf('sargpolster','leather','chest',(-.26,-.15,1.10),(.16,.15,1.66),.0022)
def _(P):
    q=(P-LO)@LB;r=None
    for y0 in(-.27,-.04): t=tube(np.stack([q[:,0],(q[:,1]-F(y0)),q[:,2]+F(.035)+F(.5)*q[:,0]**2],-1),[(-.11,0,0),(.11,0,0)],.034);r=t if r is None else np.minimum(r,t)
    return r+F(.005)*fbm(P,18,3,2)+F(.0010)*fbm(P,70,2)
@part('sargsiegel','seal','chest')
def _(): return place(mesh(lambda q:seal(q,.030,2),(-.05,-.05,-.008),(.05,.05,.012),.0008*DETAIL_()),lpt(-.055,-.215,.044),LB@rot(0,0,14))
@part('sargpergament','parch','chest')
def _(): return join([place(strip_paper(.034,.17+.04*k,k*3+2),lpt(-.055+(-.010 if k else .012),-.218,.040+.002*k),LB@rot(4,0,-7 if k else 9)) for k in(0,1)])
@sdf('sargleisten','wood','chest',Llo,Lhi,.0016)
def _(P):       # Querleisten innen
    q,u,y,n,d,_d,p=lq(P);r=U(*[slab(np.maximum(np.abs(y-F(a)-F(.02)*noise(p,5,3))-F(.027),np.abs(u)-F(b)),n+F(.020),.0100,.003) for a,b in((.262,.155),(-.29,.120))]);return r+F(.0012)*fbm(np.stack([u,y*9,n*4],-1),14,4,6)
@sdf('sargnaegel','rust','chest',Llo,Lhi,.0011)
def _(P): q,u,y,n,d,_d,p=lq(P);k=np.stack([u,y,n],-1);return U(*[ell(k,(x,a+.008*(-1)**i,-.0305),(.0062,.0062,.0045)) for a in(.262,) for i,x in enumerate((-.125,-.065,-.012,.05,.115))])
@sdf('sargfutter','cloth','chest',Llo,Lhi,.0015)
def _(P):       # gestepptes Totenkissen im Deckel, Teamfarbe
    q,u,y,n,d,_d,p=lq(P);w=.062;a=(u+y*F(.62))/F(w);b=(u-y*F(.62))/F(w);fa=np.abs(a-np.round(a));fb=np.abs(b-np.round(b));ste=np.minimum(fa,fb)      # Steppnaht als Rauten
    knopf=np.sqrt(fa*fa+fb*fb);puff=F(.020)*np.sqrt(np.clip(ste*2,0,1))*(1-F(.75)*np.exp(-(knopf/F(.16))**2))+F(.0022)*noise(p,34,3)+F(.0016)*np.abs(noise(p*V(1,2.5,1),70,4))*sstep(.0,.15,ste)
    c=poly(u,y,coffin(.350,.770,.60,.50,.25))+F(.012)*noise(p,22,8);riss=np.maximum(ell(p,(.115,.16,0),(.040,.085,9),rot(0,0,18)),ell(p,(-.10,-.20,0),(.035,.06,9)) if 0 else -1.)+F(.020)*noise(p,30,7)
    i=-n-F(.0085);e=np.clip(-c/F(.016),0,1);t=puff*e;return np.maximum(np.maximum(np.maximum(c,i-t-F(.004)),-i-F(.002)),-riss)*F(.62)
# ---------- Laterne am Hakenstab ----------
HK_=[lpt(-.150,.02,.030),lpt(-.170,.20,.034),lpt(-.190,.33,.034),V(.100,.232,1.858),V(.185,.275,1.892),V(.270,.310,1.872),V(.298,.322,1.835),V(.290,.318,1.812)]
@sdf('laternenstab','rust','chest',(-.26,.05,1.38),(.34,.38,1.93),.0011)
def _(P):
    from scipy.interpolate import splprep,splev
    tck,_=splprep(np.array(HK_).T,s=0,k=3);p=np.stack(splev(np.linspace(0,1,56),tck),-1).astype(F);d=tube(P,p,np.r_[np.full(34,.0088),np.linspace(.0088,.0050,22)]);d=smin(d,ell(P,p[-1],(.0075,)*3),.003)
    for yy in(.045,.20): d=np.minimum(d,box((P-lpt(-.158 if yy<.1 else -.170,yy,.032))@LB,(0,0,0),(.026,.009,.013),.003))
    return d+F(.0006)*fbm(P,60,3)
LC=V(.300,.322,1.640)          # Mitte der Laterne
def lam(P): return P-LC
def sechs(q,r,k=6,o=0.): a=np.arctan2(q[:,1],q[:,0])+F(o);s=F(2*np.pi/k);a=np.mod(a+s/2,s)-s/2;return ln(q[:,:2])*np.cos(a)-F(r)
@sdf('laterne','rust','lampe',LC-V(.08,.08,.11),LC+V(.08,.08,.15),.0009)
def _(P):
    q=lam(P);x,y,z=q.T;o=np.pi/6;b=slab(sechs(q,.047,6,o),z+F(.072),.0060,.002);b=np.minimum(b,slab(sechs(q,.038,6,o),z+F(.082),.0050,.002));t=slab(sechs(q,.046,6,o),z-F(.052),.0050,.002)
    dach=np.maximum(sechs(q,.054,6,o)+(z-F(.056))*F(1.05),np.maximum(F(.056)-z,z-F(.098)))*F(.7);dach=np.maximum(dach,-(np.maximum(sechs(q,.050,6,o)+(z-F(.056))*F(1.05),F(.050)-z)*F(.7)));kn=slab(sechs(q,.0165,6,o),z-F(.100),.007,.002)
    a=np.arctan2(y,x);s=np.pi/3;a2=np.mod(a+s/2+np.pi/6,s)-s/2;r=ln(q[:,:2]);c=np.stack([r*np.cos(a2),r*np.sin(a2),z],-1);st=cap(c,(.0505,0,-.070),(.0505,0,.052),.0034)
    w=np.maximum(np.abs(np.abs(z+F(.012))-F(.0))-F(.0026),np.abs(sechs(q,.0440,6,o))-F(.0022))        # Querreif
    rg=torus(np.stack([x,z-F(.121),y],-1),.0125,.0028);return U(b,t,dach,kn,st,w,rg)+F(.0005)*fbm(P,80,3)
LCD=[(float(LC[0])+.002,float(LC[1])-.001,float(LC[2])-.066,.0185,.050),(float(LC[0])-.019,float(LC[1])+.016,float(LC[2])-.066,.0110,.024)]
@sdf('kerze','wax','lampe',LC-.075,LC+V(.06,.06,.0),.0008)
def _(P): return candles(P,LCD,4)
@sdf('docht','under','lampe',LC-.06,LC+.05,.0006)
def _(P): return wicks(P,LCD)-F(.0007)
@sdf('flamme','flame','lampe',LC-.06,LC+.07,.0007)
def _(P): return flames(P,LCD)
@part('laternenkette','rust','lampe')
def _(): return chain(np.array([HK_[-1]+V(.0,0,.004),lerp(HK_[-1],LC+V(0,0,.128),F(.5)),LC+V(0,0,.128)]),.020,.0028,2)
# ---------- Grabschaufeln ----------
GO={s:WRI[s]+HF[s]@V(.078,0,.026)*F(HSC) for s in(1,-1)}
def schq(P,s): return (P-GO[s])@HF[s]
def blatt(s):
    v=[(-.052,.078),(-.120,.122),(-.134,.166),(-.130,.320),(-.122,.440),(-.101,.598),(-.084,.606),(-.056,.490),(-.040,.486),(-.013,.634),(.011,.638),(.040,.488),(.056,.492),(.083,.612),(.100,.600),(.122,.440),(.130,.320),(.134,.166),(.120,.122),(.052,.078)]
    if s<0: v[5]=(-.108,.548);v[6]=(-.080,.566);v[9]=(-.016,.612)
    return v
SR_=.150
def bl(P,s):
    q=schq(P,s);c=np.stack([q[:,1],q[:,0],-q[:,2]+F(.42)*np.maximum(q[:,0]-F(.10),0)**2],-1);u,y,n=curved(c,SR_);n=n-F(.0022)*noise(P,16,5+s);p=np.stack([u,y,0*u],-1).astype(F)
    d=poly(u,y,blatt(s))+F(.0045)*np.maximum(noise(p,42,3+s)-F(.25),0)+F(.0022)*np.maximum(noise(p,120,4)-F(.2),0);return q,u,y,n,d,p
def eisen(P,s):
    q,u,y,n,d,p=bl(P,s);b=slab(d+F(.017)*sstep(.20,.25,y),n,.0042,.0025);tr=np.maximum(np.abs(poly(u,y,blatt(s))+F(.0065))-F(.0075),y-F(.172));b=smin(b,slab(tr,n,.0085,.004),.003)      # Trittkante
    b=smin(b,np.maximum(tube(np.stack([u,y,n],-1),[(0,.070,.004),(0,.17,.004),(0,.265,-.006)],[.0200,.0145,.007]),-n-F(.002)),.006)           # Tuelle
    for sg in(-1,1): b=smin(b,slab(np.maximum(np.abs(np.abs(u)-F(.076)+F(.10)*(y-F(.2)))-F(.0035),np.abs(y-F(.310))-F(.120)),n-F(.003),.0042,.002),.003)
    k=np.stack([u,y,n],-1);b=U(b,*[ell(k,(x,yy,.006 if x else .0165),(.0062,.0062,.0052)) for x,yy in((-.082,.150),(.082,.150),(0,.120),(0,.180),(-.104,.21),(.104,.21))])
    b=np.minimum(b,slab(crown2d(u,F(.345)-y,.050),n-F(.004),.0042,.0018))
    x,yy,z=q.T;l=np.stack([x,0*x,z],-1);br=slab(tube(l,[(-.235,0,-.030),(-.09,0,-.030),(-.02,0,-.004),(.05,0,.0),(.135,0,.018)],[.0125,.0115,.0105,.0110,.0120],.01),np.abs(yy)-F(.0710),.0062,.002)
    rg=np.sqrt((yy*F(.88))**2+(z+F(.030))**2);cf=slab(np.maximum(np.abs(np.abs(x+F(.205))-F(0))-F(.0235),np.abs(rg-F(.0580))-F(.0040)),0*x,.0,0)-F(.001);cr=slab(np.maximum(np.abs(np.abs(x+F(.205))-F(.0215))-F(.0040),np.abs(rg-F(.0590))-F(.0058)),0*x,.0,0)-F(.001)
    rv=U(*[ell(np.stack([x,np.abs(yy),z],-1),(xx,.0752,zz),(.0062,.0045,.0062)) for xx,zz in((-.205,-.030),(-.150,-.030),(0,0),(.095,.008))])
    return U(b,br,cf,cr,rv)+F(.0007)*fbm(P,55,4,6)
def schneide(P,s):
    q,u,y,n,d,p=bl(P,s);e=np.maximum(-d,0);w=F(.024);th=np.minimum(F(.0038),e*F(.22)+F(.0005));return np.maximum(np.maximum(np.maximum(d,np.abs(n)-th),-(d+w)),F(.200)-y)+F(.0002)*fbm(P,90,2)
def fessel(P,s):
    q=schq(P,s);x,y,z=q.T;x=x+F(.118)+F(.06)*y;z=z+F(.029);r=np.sqrt((y*F(.90))**2+z*z);d=slab(np.maximum(np.abs(x)-F(.0165),np.abs(r-F(.0375))-F(.0042)),0*x,.0,0)-F(.0012);d=np.minimum(d,slab(np.maximum(np.abs(np.abs(x)-F(.0145))-F(.0032),np.abs(r-F(.0385))-F(.0056)),0*x,.0,0)-F(.001))
    k=np.stack([x,y,z],-1);d=np.minimum(d,box(k,(0,0,-.0475),(.0125,.013,.008),.002));o=k-V(0,0,-.0590);d=np.minimum(d,torus(np.stack([o[:,1],o[:,2],o[:,0]],-1),.0110,.0034));return d+F(.0006)*fbm(P,60,3)
for s,k in((1,'L'),(-1,'R')):
    x=np.array([GO[s]+HF[s]@V(a,b,c) for a in(-.26,.62) for b in(-.13,.13) for c in(-.09,.09)]);lo,hi=x.min(0),x.max(0)
    fig.sdf('schaufel'+k,'rust','item'+k,lo,hi,.0012,.006)(lambda P,s=s:eisen(P,s));fig.sdf('schneide'+k,'steel','item'+k,lo,hi,.0011,.006)(lambda P,s=s:schneide(P,s))
    fig.sdf('quergriff'+k,'leather','item'+k,GO[s]-.09,GO[s]+.09,.0011)(lambda P,s=s:np.maximum(ln((schq(P,s))[:,[0,2]])-F(GR*HSC-.0008)-F(.0010)*np.abs(np.sin(schq(P,s)[:,1]*260+schq(P,s)[:,0]*50)),np.abs(schq(P,s)[:,1])-F(.068)))
    fig.sdf('fessel'+k,'rust','fore'+k,WRI[s]-.12,WRI[s]+.12,.0010)(lambda P,s=s:fessel(P,s))
    fig.sdf('riemen'+k,'leather','fore'+k,WRI[s]-.22,WRI[s]+.22,.0013)(lambda P,s=s:np.maximum(near(P,ABD[s](P),lambda p:arm(p,s))-F(.0105)-F(.0016)*fbm(P,40,3),np.abs(schq(P,s)[:,0]+F(.205))-F(.034)))
    A0=GO[s]+HF[s]@V(-.118,0,-.029-.068);fig.jobs.append(('fesselkette'+k,'rust','kette'+k,lambda A0=A0,s=s,o=norm(-HF[s][:,2]*V(1,1,0)):chain(np.stack([A0+V(0,0,.006)+o*F(.034*np.sin(min(t*2.2,1)*np.pi/2))-V(0,0,(.215 if s>0 else .165)*t) for t in np.linspace(0,1,24)]),.030,.0044,7+s)))
# ---------- Lederhaube ----------
def haube_a(p):
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=smin(ell(p,(-1.6,0,4.6),(11.0,8.7,8.6)),ell(p,(2.4,0,3.6),(8.6,8.2,8.4)),2.);d=smin(d,ell(p,(-1.2,0,-4.5),(8.6,8.7,9.5)),3.);d=smin(d,ell(p,(-5.5,0,-12),(9.5,10.,10.)),4.)
    f=poly(y,z,[(0,13.4),(3.4,12.9),(8.3,6.2),(9.6,-6.),(11.5,-16.),(0,-16.),(-1.,0.)]);g=poly(x,z,[(-13.8,1.),(-10.4,9.4),(-3.0,13.6),(5.2,12.6),(10.4,7.6),(10.1,-2.),(5.5,-14.),(3.5,-20.),(-17.,-20.),(-14.,-8.)])
    d=smax(smax(d,f,1.5),g,1.3);return d
def oeff(p):
    y,z=p[:,1],p[:,2];return poly(y,z,[(-3.6,8.3),(3.6,8.3),(6.1,4.6),(6.0,-3.),(5.3,-9.),(3.6,-13.5),(3.0,-20.),(-3.0,-20.),(-3.6,-13.5),(-5.3,-9.),(-6.0,-3.),(-6.1,4.6)])
def hb(P):
    p=hq(P);d=haube_a(p);x,y,z=p.T;fo=F(.22)*np.sin(z*F(1.35)+np.abs(y)*F(.5)-x*F(.5)+F(1.6)*noise(p,.25,4))*sstep(2.,-6.,z)+F(.30)*fbm(p,.22,3,5);d=d-fo;return p,d,oeff(p)
@sdf('haube','leather','head',(.14,-.14,1.41),(.49,.14,1.80),.0011,.004)
def _(P):
    p,d,o=hb(P);x,y,z=p.T;n=np.abs(y+F(.10)*np.sin(z*2));d=d-F(.22)*np.exp(-(n/F(.42))**2)*(z>-4)+F(.16)*np.exp(-((n-F(.62))/F(.09))**2)*(z>-4);st=np.exp(-((n-F(.95))/F(.10))**2)*(np.mod((x-z)*F(1.1),1)<.55)*(z>-4);d=d-F(.12)*st
    sd=np.abs(x+F(1.8)+F(.25)*z);d=d+F(.15)*np.exp(-(sd/F(.10))**2)*(np.abs(y)>4.)*(z<8)-F(.10)*np.exp(-((sd-F(.4))/F(.10))**2)*(np.abs(y)>4.)*(np.mod(z*F(1.1),1)<.55)
    s=np.maximum(d,-(d+F(.42)+F(.9)*np.exp(-(np.maximum(-o,0)/F(1.2)))*(o<2.5)*(x>2)));s=np.maximum(s,-np.maximum(o,-(x-F(2.))));return np.maximum(s,F(-19.5)-z-F(.25)*np.minimum(x,0))*F(HS*.9)+F(.0004)*fbm(P,110,3)
@sdf('haubensaum','leather','head',(.17,-.13,1.43),(.50,.13,1.80),.0010,.004)
def _(P):
    p,d,o=hb(P);x,y,z=p.T;t=np.maximum(np.sqrt((o-F(.15))**2+(d+F(.10))**2)-F(.52),-(x-F(2.)));t=t+F(.08)*np.sin((z+y*F(1.))*F(5.2));return np.maximum(t,F(-18.)-z)*F(HS*.9)
@sdf('haubenschild','silver','head',(.30,-.06,1.68),(.52,.06,1.82),.0009,.004)
def _(P):       # Stirnplatte: kleiner Sargdeckel mit Krone
    p,d,o=hb(P);y,z=p[:,1],p[:,2];c=poly(y,z-F(9.6),coffin(4.3,5.2,.62,.52,.32));r=slab(c,d-F(.05),.22,.08);r=np.minimum(r,slab(np.abs(c+F(.25))-F(.25),d-F(.05),.36,.1));r=np.minimum(r,slab(crown2d(y,z-F(9.75),1.15),d-F(.2),.28,.1));return np.maximum(r,-(p[:,0]-F(1.)))*F(HS*.8)
# ---------- Tuch ----------
def koerper(P,o,hoser=True):
    d=skin(P,legs=False)
    if hoser: d=np.minimum(d,np.minimum(hosenfeld(P)-F(.026),np.maximum(belt_d(P)[0]-F(.024),np.abs(P[:,2]-F(1.05))-F(.06))))
    for s in(1,-1): d=np.minimum(d,near(P,LBD[s](P),lambda p:leg(p,s))-F(.006))
    return d-F(o)
def fertig(Y,k,seed,mask,th,relief=None):
    Z=upgrid(Y,max(2,round(k/DETAIL_())));n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));U_,T=g2(*Z.shape[:2]);r=F(.0016)*fbm(Z,38,3,seed)
    if relief is not None: r=r+relief(U_,T).astype(F)
    Z=Z+n*r[...,None];return sheet(Z,mask(U_,T,Z),th)
VER='3'
@part('mantel','cloth','chest')
def _():
    n,m=190,46;u,t=g2(n,m);a=u*2*np.pi-np.pi;f,up=frame(.655);c=fwd(.058,0,.690)
    L=np.interp(np.degrees(a[:,0]),[-180,-140,-90,-45,0,40,80,115,145,180],[.075,.085,.150,.185,.245,.360,.420,.380,.170,.075]);L=np.convolve(np.r_[L[-9:],L,L[:9]],np.ones(9)/9,'same')[9:-9];L[-1]=L[0]
    r0=.098;r=r0+L[:,None]*t*.92;h=.020*(1-t)-.10*L[:,None]*t**1.5+.007*np.sin(a*14)*t+.008*np.sin(a*9+1.3)*t+.006*np.sin(a*23+.7)*t;X=(c+f*(r*np.cos(a)*1.02)[...,None]+V(0,1,0)*(r*np.sin(a)*1.02)[...,None]+up*h[...,None]).astype(F);X[-1]=X[0]
    def calc(): return drape(X,(t<.03).astype(F),baked(lambda P:np.minimum(koerper(P,.017,False),np.maximum(ln(P-HO)-F(.0),.5)),(-.25,-.40,.95),(.55,.62,1.75),.013),closed=True,seed=41,steps=230,gust=0)
    Y=merk('mantel'+VER,[X],calc)
    N_=norm(np.cross(np.gradient(Y,axis=0),np.gradient(Y,axis=1)))[1:6];Y=np.concatenate([Y,Y[1:6]+N_*(.0012*np.arange(1,6))[:,None,None].astype(F)*np.sign((N_*(Y[1:6]-np.asarray(fwd(.05,0,.60)))).sum(-1,keepdims=True))])      # Saum ueberlappt
    def ms(U_,T,Z): q=np.stack([np.cos(U_*2*np.pi)*3,np.sin(U_*2*np.pi)*3,T*0],-1).astype(F);w=np.stack([np.cos(U_*2*np.pi)*3,np.sin(U_*2*np.pi)*3,T*5],-1).astype(F);return (T<.98-.34*(.5+.5*noise(q,1.4,7)+.55*noise(q,4,8)).clip(0,1)-.02*np.abs(noise(q,22,9)))&~((fbm(w,1.3,3,14)>.50)&(T>.45))
    return fertig(Y,5,4,ms,.0032)
def rock(a0,a1,Lf,seed,n,m,flare,wind):
    u,t=g2(n,m);a=lerp(np.radians(a0),np.radians(a1),u);P0=[ring_pt(x,SB-.020,.034) for x in a[:,0]];p=np.array([q[0] for q in P0]);nn=np.array([norm(q[1]*V(1,1,0)) for q in P0]);L=np.array([Lf(np.degrees(x)) for x in a[:,0]])[:,None]
    X=(p[:,None]+nn[:,None]*(flare*t*L+(.020 if seed==31 else .010)*np.sin(a*17+seed)*t**.6)[...,None]+V(0,0,-1)*(L*t)[...,None]).astype(F)
    return merk(f'rock{seed}'+VER,[X],lambda:drape(X,(t<.03).astype(F),baked(lambda P:koerper(P,.012),(-.45,-.45,.20),(.45,.45,1.12),.013),seed=seed,steps=230,wind=wind))
@part('huefttuch','cloth','skirtB')
def _():
    Y=rock(58,302,lambda d:np.interp(d,[58,80,110,150,180,215,250,285,302],[.22,.34,.44,.56,.60,.56,.46,.36,.24]),31,150,52,.42,(-1.0,.3,0));return fertig(Y,5,32,lambda U_,T,Z:rag(*U_.shape,33,.06,.24,.52),.0032)
@part('schurz','leather','skirtF')
def _():
    Y=rock(-50,50,lambda d:.60-.05*(abs(d)/50)**2,21,60,62,.36,(.8,0,0))
    def rel(U_,T): e=np.minimum(np.minimum(U_,1-U_)*.34,(1-T)*.60);r=-.0016*np.exp(-((e-.016)/.0022)**2)+.0016*np.exp(-((e-.016)/.003)**2)*(np.mod((U_*.34+T*.6)/.011,1)<.5);h=np.maximum(np.abs(U_-.70)-.17,np.abs(T-.44)-.13);r=r+.0045*sstep(.006,-.006,h)+.0025*np.exp(-((T-.335)/.012)**2)*(h<0)-.0014*np.exp(-((h+.020)/.004)**2);return r
    def ms(U_,T,Z): q=np.stack([U_*4,T*0,T*0],-1).astype(F);return (T<.985-.07*np.abs(noise(q,2.2,3))-.10*(np.abs(U_-.24)<.012+.018*(T-.8))*(T>.8))
    return fertig(Y,6,22,ms,.0055,rel)
@part('schurznieten','silver','skirtF')
def _():
    out=[];k=mesh(lambda q:ell(q,(0,0,0),(.0075,.0075,.0050)),(-.01,-.01,-.007),(.01,.01,.007),.0009*DETAIL_())
    for t in(-46,-32,32,46): p,n,u=ring_pt(np.radians(t),SB-.030,.040);out.append(place(k,p,basis(n,u)))
    return join(out)
SP=[(-58,.150,.028,.17),(-66,.105,.023,.13)]
@part('siegelketten','silver','hips')
def _():
    out=[]
    for i,(t,l,r,pl) in enumerate(SP): p,n,u=ring_pt(np.radians(t),SB-.02,.040);out.append(chain(sag(p,p+n*V(1,1,0)*.045+V(0,0,-l),0,20),.019,.0026,i))
    return join(out)
def sp(i): t,l,r,pl=SP[i];p,n,u=ring_pt(np.radians(t),SB-.02,.040);return p+n*V(1,1,0)*.055+V(0,0,-l-r*.7),basis(n*V(1,1,0)+V(0,0,.10))
@part('siegel','seal','hips')
def _(): return join([place(mesh(lambda q:seal(q,SP[i][2],i),(-.04,-.04,-.008),(.04,.04,.012),.0008*DETAIL_()),*sp(i)) for i in range(2)])
@part('pergament','parch','hips')
def _(): return join([place(strip_paper(.026,SP[i][3]+.03*k,i+k*3),sp(i)[0]-sp(i)[1][:,2]*F(.005+.002*k)+V(0,0,-.004),sp(i)[1]@rot(0,0,-6 if k else 7)) for i in range(2) for k in(0,1)])

def parts(only=None): return fig.build(only=only)
CLOSE={'schulter':dict(target=(.10,-.17,1.40),span=.62,az=-75,el=32),'schaufel':dict(target=(.36,-.52,.42),span=.62,az=-48,el=14),'kopf':dict(target=(.36,0,1.63),span=.46,az=-26,el=2),'kopfv':dict(target=(.36,0,1.63),span=.42,az=0,el=0),'brust':dict(target=(.10,0,1.32),span=.90,az=-30,el=8),'arm':dict(target=(.20,-.42,1.05),span=.95,az=-62,el=8),
 'hand':dict(target=(.28,-.48,.72),span=.42,az=-50,el=14),'fuss':dict(target=(.05,0,.30),span=.75,az=-28,el=14),'ruecken':dict(target=(0,0,1.35),span=1.,az=150,el=18)}

# Gelenke fuer Unreal: Name -> (Elternknochen, Lage)
_t=lambda v:tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',_t(fwd(.05,0,.02))),'spine':('hips',_t(fwd(.03,0,.16))),'chest':('spine',_t(fwd(.03,0,.34))),'head':('chest',_t(fwd(.045,0,.66))),
 'skirtF':('hips',_t(ring_pt(0.)[0])),'skirtB':('hips',_t(ring_pt(np.pi)[0])),'lampe':('chest',_t(HK_[-1]))}
for s,k in((1,'L'),(-1,'R')):
    JOINTS.update({'arm'+k:('chest',_t(SHO[s])),'fore'+k:('arm'+k,_t(ELB[s])),'hand'+k:('fore'+k,_t(WRI[s])),'item'+k:('hand'+k,_t(GO[s])),'kette'+k:('fore'+k,_t(GO[s]+HF[s]@V(-.118,0,-.097))),
     'thigh'+k:('hips',_t(HIPJ[s])),'shin'+k:('thigh'+k,_t(KNE[s])),'foot'+k:('shin'+k,_t(ANK[s]))})
