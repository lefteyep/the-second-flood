"""UN_Necromancer, Totenbeschwoerer, genau nach blatt/Necromancer.png gemessen: 350 Bildpunkte je Meter, Boden y = 898,
Mitte vorn x = 257, Seite x = 710 (Bild links = +X), hinten x = 1080. Buecher und Haende nach Vorder- und Seitenansicht gemittelt."""
from untot import *
from scipy.ndimage import map_coordinates
import fcntl,hashlib
import sdfkit,untot
DETAIL=max(DETAIL,2.0);sdfkit.DETAIL=untot.DETAIL=DETAIL                                                    # feiner waere es ueber 8 Mio. Dreiecke (nur in diesem Prozess)
H=2.52
MATS={
 'greis':dict(a='#8F8273',b='#63564C',rough=.55,metal=0,f=15,bump=.5,bf=240,edge='#C2B5A2',ew=.45,dirt='#241A16',dw=.95,sss=.05),
 'altknochen':dict(a='#A2957B',b='#665A46',rough=.6,metal=0,f=16,bump=.6,bf=150,edge='#D2C6AA',ew=.5,dirt='#1C150F',dw=.95),
 'kralle':dict(a='#4A4038',b='#1E1916',rough=.4,metal=0,f=40,bump=.3,bf=150,edge='#9A8C78',ew=.6,dirt='#0C0908',dw=.8),
 'zahn':dict(a='#B39E6E',b='#7A6540',rough=.4,metal=0,f=60,bump=.2,bf=200,edge='#DACB9E',ew=.5,dirt='#20140B',dw=.95),
 'rachen':dict(a='#3A2224',b='#170C0E',rough=.45,metal=0,f=30,bump=.4,bf=160,edge='#5A3A3A',ew=.3,dirt='#080405',dw=.9),
 'finster':dict(a='#1A1617',b='#0D0B0C',rough=.95,metal=0,f=14,bump=.4,bf=200,edge='#2B2526',ew=.2,dirt='#050404',dw=.8),
 'eisen':dict(a='#56585C',b='#2C2D31',rough=.45,metal=.85,f=13,bump=.45,bf=80,edge='#B4B6B8',ew=.95,dirt='#0F0D0C',dw=.95,rust=.22),
 'sargholz':dict(a='#51473F',b='#2A2420',rough=.75,metal=0,f=9,bump=.8,bf=70,edge='#8B7C6B',ew=.7,dirt='#0C0A08',dw=.95,aniso=1),
 'stabholz':dict(a='#4A3A2E',b='#251C16',rough=.7,metal=0,f=11,bump=.7,bf=80,edge='#86715A',ew=.7,dirt='#0C0906',dw=.95,aniso=1),
 'purpur':dict(a='#633E7C',b='#3A2548',stain=.42,rough=.9,metal=0,f=7,bump=.4,bf=420,edge='#8A6A9E',ew=.35,dirt='#140D18',dw=.75,sheen=.3,team=1),
 'nacht':dict(a='#343236',b='#1A191C',stain=.25,rough=.92,metal=0,f=6,bump=.45,bf=420,edge='#6B625A',ew=.4,dirt='#0B0909',dw=.75,sheen=.2),
 'hose':dict(a='#54514E',b='#2A2827',rough=.9,metal=0,f=8,bump=.5,bf=380,edge='#7F7567',ew=.45,dirt='#0F0C0A',dw=.85,sheen=.2,stain=.15),
 'binden':dict(a='#A3937A',b='#64563F',rough=.88,metal=0,f=12,bump=.5,bf=380,edge='#B0A085',ew=.55,dirt='#17110C',dw=.95,sheen=.15,stain=.12),
 'einband':dict(a='#6B4C33',b='#38261A',rough=.6,metal=0,f=13,bump=.7,bf=130,edge='#B08F63',ew=.9,dirt='#120B07',dw=.9),
 'altleder':dict(a='#40372F',b='#1E1915',rough=.62,metal=0,f=17,bump=.7,bf=150,edge='#8D7862',ew=.8,dirt='#0D0A08',dw=.95,stain=.4),
 'seele':dict(emit='#C9BCDC',es=.50),'seelenhell':dict(emit='#EEE8F6',es=.72),'seelendunkel':dict(emit='#5A4A72',es=.22),'augenfeuer':dict(emit='#C3A2F5',es=3.4),
 'flame':dict(emit='#FFE6C0',es=16),
}
fig=Fig('Necromancer');sdf=fig.sdf;part=fig.part
fall=lambda x,w:np.exp(-(x/F(w))**2)
def aq(P): q=P.copy();q[:,1]=np.abs(q[:,1]);return q
# ---------- Masse ----------
HO=(.405,0,1.672);KS=.0112;KD=V(.95,1.08,1.0)
SH=(.045,.195,1.435);EL_,WR=(.035,.300,1.205),(.300,.368,1.225);ER=(.045,-.325,1.235)
HIP,KN,AN=(-.07,.10,.97),(.165,.170,.530),(-.095,.245,.105)
ZT=[.60,.80,.95,1.05,1.15,1.28,1.40,1.48,1.54,1.60]
CX=[-.06,-.07,-.07,-.065,-.030,.020,.050,.090,.150,.210]
AT=[.16,.15,.14,.125,.115,.145,.160,.130,.080,.055];BT=[.20,.19,.175,.160,.140,.168,.182,.155,.090,.060]
ip=lambda z,T:np.interp(z,ZT,T).astype(F)
def torso(P,o=0.):
    z=P[:,2];a=ip(z,AT)+F(o);b=ip(z,BT)+F(o);r=np.sqrt(((P[:,0]-ip(z,CX))/a)**2+(P[:,1]/b)**2+1e-9);return (r-1)*np.minimum(a,b)*F(.9)
def rumpf(P,o=0.): return smin(torso(P,o),ell(P,(.000,0,1.40),(.120+o,.165+o,.130+o)),.04)      # mit Buckel
# Stab: leicht schraeg, unten (.454,-.437,0) oben (.483,-.483,2.05)
S0,S1=V(.454,-.437,0),V(.483,-.483,2.05);STU=norm(S1-S0);STM=basis(V(1,0,0)-STU*STU[0],STU)       # x quer, y Achse, z nach vorn
def stp(z): return S0+STU*(z/STU[2])
# ---------- Haende: x zum Knoechel, y zum Daumen, z Innenseite ----------
CG=[(34,80,32),(33,80,32),(34,80,32),(37,82,34)];TG=[(.014,.018,.010),(.044,.041,.024),(.074,.043,.050),(.097,.028,.061)]
CO=[(-14,26,36),(-4,30,40),(6,34,42),(14,38,44)];TO=[(.012,.018,.010),(.040,.046,.022),(.068,.064,.040),(.090,.066,.062)]
def klaue(q,curl,th,s,was):
    """duerre Greisenhand mit Sehnen und langen Krallen"""
    q=q/F(s);KX=(.084,.088,.083,.074);KY=(.0310,.0103,-.0112,-.0310);d=smax(tube(q,[(-.03,0,-.001),(-.008,0,-.001),(.014,0,0)],[.0165,.0170,.0195],.01),np.abs(q[:,2])-F(.0140),.010);kr=None
    d=smin(d,ell(q,(-.012,-.018,-.008),(.009,.0075,.008)),.007);d=smin(d,ell(q,(.045,0,.002),(.042,.030,.0075)),.010);d=smin(d,ell(q,(.036,.026,.010),(.028,.011,.010),rot(0,0,22)),.010)
    def kra(p,t,up,r):
        a=p-t*.004;pts=[a,a+t*.014+up*.0015,a+t*.026-up*.003,a+t*.035-up*.011];return tube(q,pts,[r*.86,r*.74,r*.46,.0005],.002)
    for i in range(4):
        b=np.array((.010,KY[i]*.50,-.001));k=np.array((KX[i],KY[i],-.0015-.002*(i in(1,2))));d=smin(d,tube(q,[b,lerp(b,k,.5),k],[.0098,.0062,.0090],.004),.0065)
        f=(.96,1.04,1.,.86)[i];Ls=np.array((.047,.031,.021))*f;r=np.array((.0088,.0078,.0068,.0052))*(1 if i<3 else .9);a=0;p=k;pts=[k];sp=(.16,.04,-.06,-.18)[i];g=None
        for j in range(3): a+=np.radians(curl[i][j]);t=np.array((np.cos(a),sp*np.cos(a)*.8,np.sin(a)));p=p+Ls[j]*t;pts.append(p)
        for j in range(3): m=lerp(pts[j],pts[j+1],.5);e=tube(q,[pts[j],lerp(pts[j],m,.6),lerp(m,pts[j+1],.4),pts[j+1]],[r[j]*1.0,r[j]*.70,r[j+1]*.76,r[j+1]*1.05],.002);g=e if g is None else smin(g,e,.003)
        a_=0
        for j in range(3):
            a0=a_;a_+=np.radians(curl[i][j]);m=(a0+a_)/2;up=np.array((np.sin(m),0,-np.cos(m)));g=smin(g,ell(q,pts[j]+up*r[j]*.42,(r[j]*.95,r[j]*.72,r[j]*.85)),.004)
            if j:
                tt=np.array((np.cos(m),0,np.sin(m)));u=(q-V(*pts[j]))@V(*tt)
                for w0 in(-.0034,0,.0034): g=g+F(.00045)*fall(u-w0,.0007)*(ln(q-V(*pts[j]))<.012)
        d=smin(d,g,.005);t=norm(t);up=np.array((np.sin(a),0,-np.cos(a)));c=kra(pts[3],t,up,r[3]);kr=c if kr is None else np.minimum(kr,c)
        s0=np.array((.000,KY[i]*.30,-.0135));s1=np.array((KX[i]-.004,KY[i],-.0118));e=ln(q-V(*s0));d=d-F(.0030)*fall(tube(q,[s0,lerp(s0,s1,.5),s1],0.),.0024)*sstep(0,.012,e)
    rr=[.0105,.0098,.0084,.0060];g=tube(q,[th[0],lerp(np.array(th[0]),np.array(th[1]),.6),th[1],lerp(np.array(th[1]),np.array(th[2]),.5),th[2],th[3]],[rr[0],.0085,rr[1]*1.08,.0072,rr[2]*1.05,rr[3]],.003);d=smin(d,g,.008)
    t=norm(np.array(th[3])-np.array(th[2]));up=norm(np.cross(t,np.cross(V(0,.55,-.83),t)));c=kra(np.array(th[3]),t,up,.0062);kr=np.minimum(kr,c)
    if was: return kr*F(s*.9)
    w=np.stack([q[:,0]*0,.0016*noise(q,60,5),q[:,0]*0],-1)
    for v in([(-.02,.004,-.013),(.015,.012,-.013),(.050,.020,-.0115)],[(.0,-.008,-.013),(.030,-.012,-.0125),(.058,-.021,-.0105)]): d=d-F(.0014)*fall(tube(q+w,v,0.),.0016)
    k=np.stack([q[:,0]*2.4,q[:,1],q[:,2]],-1).astype(F);return (d+F(.0007)*fbm(k,130,3,6)+F(.0005)*fbm(q,55,2,7))*F(s*.88)
HSZ=1.42;GRIP=V(.0935,0,.0350)*F(HSZ);FZ=1.350
HRr=hand_frame((.86,-.42,.02),STU,(.3,1,0));WRr=tuple(float(v) for v in stp(FZ)-HRr@GRIP);HLl=hand_frame((.86,.44,-.20),(.42,-.90,-.02),(0,0,-1))
def unterarm(P,e,w):
    e,w=V(*e),V(*w);n=norm(w-e);L=float(np.linalg.norm(w-e));q=P-e;t=q@n;sd=norm(np.cross(n,(0,0,1)));d=tube(P,[e,lerp(e,w,.25),lerp(e,w,.7),w+n*.012],[.034,.036,.0245,.0225],.02)
    for k,z in((1,.006),(-1,-.004)): d=smin(d,tube(P,[lerp(e,w,.2)+sd*.016*k,lerp(e,w,.6)+sd*.014*k+V(0,0,z),w+sd*.017*k],[.016,.011,.012],.004),.009)
    a=np.arctan2(q@np.cross(n,sd).astype(F),q@sd.astype(F));return d-F(.0022)*np.maximum(np.sin(a*7+3*noise(P,7,2)+t*8),-.3)*sstep(0,.1,t)+F(.0010)*fbm(P,70,3)
for sd,w,R,cu,th in(('L',WR,HLl,CO,TO),('R',WRr,HRr,CG,TG)):
    lo,hi=V(*w)-.24,V(*w)+.24;G=np.array([(-.03,-.05,-.03),(.21,.09,.115)])*HSZ;c=np.array([(R@np.array((G[i][0],G[j][1],G[k][2]),F)) for i in(0,1) for j in(0,1) for k in(0,1)]);lo=V(*w)+c.min(0);hi=V(*w)+c.max(0)
    sdf('hand'+sd,'greis','hand'+sd,lo,hi,.0010)(lambda P,w=w,R=R,cu=cu,th=th:klaue((P-V(*w))@R,cu,th,HSZ,0))
    sdf('krallen'+sd,'kralle','hand'+sd,lo,hi,.0008)(lambda P,w=w,R=R,cu=cu,th=th:klaue((P-V(*w))@R,cu,th,HSZ,1))
    e=EL_ if sd=='L' else ER;l2=np.minimum(e,w)-.05;h2=np.maximum(e,w)+.05
    sdf('unterarm'+sd,'greis','fore'+sd,l2,h2,.0013)(lambda P,e=e,w=w:unterarm(P,e,w))
    def stulpe(P,e=e,w=w):
        """Binden am Unterarm, schauen aus dem Aermel"""
        e,w=V(*e),V(*w);n=norm(w-e);L=float(np.linalg.norm(w-e));q=P-e;t=(q@n)/F(L);d=unterarm(P,e,w);sx=norm(np.cross(n,(0,0,1)));an=np.arctan2(q@np.cross(n,sx).astype(F),q@sx.astype(F));x=t*F(L)+F(.006)*np.sin(an+1)+F(.003)*noise(P,16,3)
        lag=((x/F(.021))%1);z=np.maximum(F(.30)-t,t-F(.86)-F(.03)*np.sin(an*2+1));return np.maximum(np.maximum(d-F(.0065)-F(.0045)*lag,-(d-F(.0005))),z*F(L))*F(.85)+F(.0008)*fbm(P,90,3)
    sdf('stulpe'+sd,'binden','fore'+sd,l2,h2,.0012)(stulpe)
# ---------- Kopf ----------
def kopfcm(P): return ((P-V(*HO))/F(KS)/KD).astype(F)
KW=np.radians(33);GEL=V(-.6,0,-1.6)
def kiefer_p(p):
    """Punkt im aufgerissenen Unterkiefer -> Lage bei geschlossenem Mund; Kiefer ist um ein Fuenftel laenger"""
    m=p-GEL-V(0,0,-1.6);c,s=F(np.cos(KW)),F(np.sin(KW));x=m[:,0]*c-m[:,2]*s;z=m[:,0]*s+m[:,2]*c;return np.stack([x*F(.98),m[:,1],z*F(.84)],-1).astype(F)+GEL
def ohr(q):
    e=loc(q,(-1.9,6.7,.3),rot(0,-10,0)@rot(0,0,30));x,y,z=e.T
    hel=[(1.0,.2,-.3),(1.5,.5,1.2),(1.1,.9,2.7),(-.3,1.1,3.4),(-1.7,1.1,2.7),(-2.2,1.05,1.0),(-1.9,.95,-.7),(-1.0,.7,-2.2)]
    d=slab(poly(x,z,[(1.2,-1.4),(1.4,1.2),(.9,2.8),(-.3,3.4),(-1.7,2.6),(-2.1,1.0),(-1.7,-.9),(-.7,-3.1),(.4,-3.2)]),y-.35,.18,0)-.15
    d=smin(d,tube(e,hel,[.25,.33,.36,.38,.36,.33,.3,.3]),.2);d=smin(d,tube(e,[(-.2,.75,2.4),(-1.0,.85,1.3),(-1.0,.85,0.),(-.4,.75,-1.3)],[.2,.32,.34,.3]),.3)
    return smax(d,-ell(e,(.25,.9,-.2),(.75,.85,1.05)),.35)
def zaehne(p):
    q=aq(p);m=kiefer_p(p);mq=aq(m);r=np.random.default_rng(5);d=None
    for k in range(6):
        a=(k+.5)*.25
        for sg in(-1,1):
            if (k,sg) in((3,1),(1,-1),(4,-1)): continue
            tx=3.0+5.2*np.cos(a);ty=3.5*np.sin(a)*sg;l=(1.35,1.2,1.75,1.1,1.0,.9)[k]*r.uniform(.85,1.2);t=tube(p,[(tx,ty,-5.0),(tx+.12,ty,-5.4-l*.5),(tx-.05+r.uniform(-.1,.1),ty*.98,-5.4-l)],[.46,.40,.13],.05);d=t if d is None else np.minimum(d,t)
    for k in range(6):
        a=(k+.5)*.25
        for sg in(-1,1):
            if (k,sg) in((0,1),(2,-1),(5,1)): continue
            tx=3.0+4.7*np.cos(a);ty=3.25*np.sin(a)*sg;l=(1.0,1.0,1.5,1.0,.9,.9)[k]*r.uniform(.8,1.2);t=tube(m,[(tx,ty,-7.6),(tx+.1,ty,-7.2+l*.5),(tx+r.uniform(-.1,.1),ty,-7.2+l)],[.44,.38,.13],.05);d=np.minimum(d,t)
    return d
def kopf_cm(p):
    q=aq(p);x,y,z=q.T;s=p.copy();s[:,2]=p[:,2]
    # Oberschaedel: Knochenform mit duenner Haut
    ps=p.copy();ps[:,2]=np.where(z>3,3+(z-3)*F(1.10),z);d=skull_cm(ps,300.)                                                                                       # Kiefer weit weg
    d=smin(d,smax(ell(p,(-1.8,0,4.2),(9.4,7.0,6.7)),-(z-1.5),1.),1.2)
    d=smin(d,tube(q,[(8.9,.5,1.70),(8.5,2.4,2.75),(6.9,4.9,3.7),(5.2,5.9,3.0)],[.80,1.05,.95,.5],.7),1.0)     # zornige Brauen
    d=smin(d,tube(q,[(7.2,3.2,-1.9),(6.0,5.5,-1.5),(3.2,6.6,-1.1),(.2,6.9,-.8)],[.95,1.1,.75,.6],.6),1.0)     # Jochbeine
    d=smax(d,-ell(q,(8.9,3.0,.45),(3.5,2.1,1.45),rot(0,0,14)@rot(20,0,0)),.6)                                 # Augenhoehlen
    d=smin(d,tube(q,[(5.6,2.9,-3.5),(6.9,2.5,-4.8),(8.2,0,-4.9)],[1.2,.75,.70],.6),.9)                         # Oberlippe, zurueckgezogen
    d=smax(d,-U(ell(q,(9.2,.70,-2.3),(2.8,.75,1.35)),ell(p,(9.6,0,-1.2),(2.6,.72,1.2))),.35)                  # Nasenloch
    # Unterkiefer
    m=kiefer_p(p);mq=aq(m)
    j=tube(mq,[(-.4,5.5,-1.4),(-.6,5.2,-4.4),(.4,4.7,-7.0),(3.4,3.5,-8.5),(6.4,1.9,-9.2),(7.6,0,-9.5)],[.85,1.0,1.05,1.0,1.0,1.25],.8)
    j=smin(j,tube(mq,[(2.4,3.9,-7.6),(5.6,2.6,-7.9),(7.1,0,-8.0)],[.85,.85,.85],.6),.8);j=smin(j,ell(mq,(8.1,.85,-9.9),(1.1,1.15,1.0)),.7)
    d=smin(d,j,.5)
    # gespannte Haut: Straenge zwischen Jochbein und Kiefer, dazwischen Loecher
    ks=lambda pt:tuple(((lambda v:(v[0]*np.cos(KW)+v[2]*np.sin(KW),v[1],-v[0]*np.sin(KW)+v[2]*np.cos(KW)))(((np.array(pt)-GEL)*np.array((1/.98,1,1/.84))))+np.array(GEL)+np.array((0,0,-1.6))))
    HA=[((-.2,6.5,-1.0),(-.5,5.2,-4.8),1.0,.9,.1),((1.2,6.4,-1.1),(.5,4.9,-6.8),.62,.6,-.3),((2.7,6.1,-1.4),(1.7,4.4,-7.6),.50,.5,-.75),((4.1,5.6,-1.8),(2.8,3.9,-7.9),.42,.42,-.95),((5.3,4.9,-2.6),(3.9,3.3,-8.1),.34,.34,-.95),((6.1,3.8,-4.3),(4.9,2.8,-8.0),.26,.28,-.6)]
    mb=None                                                                                                   # Haut zwischen den Straengen, eingefallen
    for a,b,w0,w1,bz in HA:
        a=np.array(a);b=np.array(ks(b));c=(a+b)/2+np.array((0,bz,0));L1,L2=lerp(a,c,.6),lerp(c,b,.4);d=smin(d,tube(q,[a,L1,L2,b],[w0*1.35,w0*.80,w1*.80,w1*1.3],.5),.55)
        e=tube(q,[a-(0,.75,0),L1-(0,.75,0),L2-(0,.70,0),b-(0,.5,0)],[.62,.52,.52,.62],.4);mb=e if mb is None else smin(mb,e,1.1)
    d=smin(d,mb+F(.10)*noise(p,1.6,8),.35)
    d=smin(d,ohr(q),.35);w=.20*noise(p,.7,11);g=lambda pts,b,t:F(t)*fall(tube(q,pts,0.)+w,b)
    # Falten, Adern, Risse
    d=d+g([(8.8,2.2,-2.9),(8.3,2.6,-4.0),(7.0,3.6,-5.0)],.28,.24)+g([(6.8,4.6,-3.2),(4.8,5.8,-3.4)],.25,.20)+g([(9.3,.62,3.6),(9.2,.55,2.6),(9.4,.50,1.6)],.20,.22)+g([(6.9,4.7,.3),(5.8,5.9,.7),(4.6,6.6,1.4)],.16,.16)+g([(6.9,4.7,0),(5.8,5.9,-.3)],.16,.16)
    wz=z+.55*noise(p,.42,21)-.16*y+.03*y*y
    for z0,t in((4.3,.14),(5.4,.17),(6.5,.15),(7.6,.12)): d=np.where(x>1,d+F(t)*fall(wz-z0,.18)*sstep(6.0,2.5,y)*sstep(1,4,x),d)
    for vn,sg in(([(5.2,6.0,3.0),(4.0,6.3,4.6),(3.6,5.7,6.6),(1.4,5.0,8.6)],1),([(.6,7.2,3.4),(-.8,7.1,5.4),(-.5,5.9,7.7)],1),([(3.9,6.2,4.7),(2.2,6.5,6.0),(.3,6.0,7.5)],1)): d=d-F(.16)*fall(tube(q+np.stack([w*0,w,w*1.5],-1),vn,0.),.20)
    for fr,th_,am,sd in((.36,.045,.12,21),(.65,.04,.08,33)): n_=noise(p,fr,sd);d=d+F(am)*np.exp(-(n_/F(th_))**2)*(z>1.0)
    d=smax(d,-(ell(p,(1.5,-5.2,8.6),(1.7,1.0,1.5))+F(.30)*noise(p,1.4,8)),.25)*1.                             # aufgeplatzte Stelle am Schaedel
    return d+F(.09)*fbm(p,1.2,3,2)+F(.05)*fbm(np.stack([p[:,0],p[:,1],p[:,2]*.45],-1),2.6,2,6)*sstep(2.,-2.,z)
@sdf('kopf','greis','head',(.265,-.115,1.42),(.545,.115,1.825),.00095)
def _(P): return kopf_cm(kopfcm(P))*F(KS*.86)
@sdf('zaehne','zahn','head',(.36,-.07,1.45),(.53,.07,1.64),.0007)
def _(P): return zaehne(kopfcm(P))*F(KS*.86)
@sdf('rachen','rachen','head',(.33,-.075,1.44),(.52,.075,1.63),.0012)
def _(P):
    p=kopfcm(P);m=kiefer_p(p);z=tube(m,[(.5,0,-6.6),(3.2,0,-6.2),(5.6,0,-6.7)],[2.2,1.75,.8],.8);bo=ell(m,(2.6,0,-8.0),(4.6,3.6,.9));rw=np.maximum(ell(p,(.6,0,-6.5),(1.4,4.9,6.0)),-(p[:,2]+13));ga=ell(p,(3.0,0,-4.6),(4.6,3.2,.8));f=F(.10)*np.sin(p[:,2]*3.2+noise(p,.8,2));return (SU(.5,z+F(.12)*fall(m[:,1],.18),bo,rw+f,ga+f)+F(.06)*fbm(p,2.,3))*F(KS*.86)
@sdf('augenfeuer','augenfeuer','head',(.44,-.055,1.655),(.505,.055,1.70),.0007)
def _(P):
    q=aq(kopfcm(P));return ell(q,(6.75,3.0,.45),(.85,.92,.78))*F(KS*.9)
@sdf('hals','greis','neck',(.03,-.10,1.40),(.42,.10,1.70),.0015)
def _(P):
    q=aq(P);d=tube(P,[(.10,0,1.475),(.21,0,1.555),(.345,0,1.640)],[.056,.044,.048],.02)
    for a,b,c in(((.20,.030,1.470),(.27,.040,1.545),(.375,.062,1.655)),((.13,.050,1.52),(.23,.046,1.600),(.34,.058,1.70)),((.215,.010,1.46),(.285,.014,1.530),(.375,.020,1.585))): d=smin(d,tube(q,[a,b,c],[.011,.0085,.010],.004),.009)
    for k in range(7): c=lerp(V(.04,0,1.51),V(.24,0,1.625),k/6);d=smin(d,ell(P,c,(.007,.008,.010)),.012)         # Dornfortsaetze
    t=(P-V(.10,0,1.475))@norm(V(.245,0,.165));d=d+F(.0014)*np.sin(t*150+5*noise(P,14,3));return d*F(.9)+F(.0012)*fbm(P,60,3)
# ---------- Offener Brustkorb: blanke Rippen vor dunkler Hoehle ----------
def ipt(z,T): return float(np.interp(z,ZT,T))
def rippe(k):
    zb=1.480-.0365*k;e=(8,7,7,7,9,17,30,48)[k];th=np.linspace(172,e,24);o=[]
    for a in th:
        s=(172-a)/(172-e);z=zb-(.060+.0045*k)*np.sin(np.clip(s/.72,0,1)*np.pi/2)+(.046+.007*k)*max(0,(s-.68)/.32)**1.25*(1 if k<7 else .3);r=np.radians(a);o.append((ipt(z,CX)+(ipt(z,AT)-.001)*np.cos(r),(ipt(z,BT)-.001)*np.sin(r),z))
    return o
RIP=[rippe(k) for k in range(8)]
@sdf('rippen','altknochen','chest',(-.13,-.20,1.10),(.24,.20,1.53),.0013)
def _(P):
    d=None;Z=V(1,1,.60)
    for sg in(1,-1):
        q=P*V(1,sg,1)
        for k,R in enumerate(RIP):
            R=[(x+.002*np.sin(k*5+sg*2),y,z+.004*np.sin(k*3.1+sg)) for x,y,z in R]
            if (k,sg) in((5,-1),(3,1)): R=R[:15] if sg<0 else R                                                 # eine Rippe ist abgebrochen
            n=len(R);rad=[.0068*(1.3 if i==0 else 1.)*(1+.18*np.exp(-((i-19)/1.6)**2)-.05*np.sin(i*.9+k)) for i in range(n)]
            if n==15: rad[-1]=.0035
            e=tube(q*Z,[(x,y,z*.60) for x,y,z in R],rad,.002);d=e if d is None else np.minimum(d,e)
    zs=[1.445,1.415,1.375,1.335,1.295,1.255,1.215];st=[(ipt(z,CX)+ipt(z,AT)+.002,0,z) for z in zs];q=P*V(1.25,.62,1);br=tube(q,[(x*1.25,0,z) for x,_,z in st],[.0150,.0120,.0098,.0105,.0100,.0088,.0040],.006)      # Brustbein
    d=smin(d,br+F(.0014)*np.abs(np.sin(P[:,2]*78)),.007);a=aq(P);d=np.minimum(d,longbone(a,(ipt(1.45,CX)+ipt(1.45,AT)+.004,.020,1.452),(.075,.180,1.500),.0085,1.5,1.5,(0,0,1),(0,0,.010)))   # Schluesselbein
    return d*F(.8)+F(.0010)*fbm(P,60,3)+F(.0006)*noise(P*V(1,1,.3),150,4)
@sdf('hoehle','finster','chest',(-.20,-.23,1.02),(.20,.23,1.56),.0026)
def _(P):
    a=rumpf(P,-.006);i=torso(P,-.020);v=P[:,0]-ip(P[:,2],CX)-F(.030)+F(.012)*noise(P,16,3);return np.maximum(np.maximum(a,-i),np.maximum(v,np.maximum(1.03-P[:,2],P[:,2]-1.52)))+F(.003)*np.sin(np.arctan2(P[:,1],P[:,0]-.0)*16+2*noise(P,7))
@sdf('wirbel','altknochen','spine',(-.14,-.09,1.03),(.12,.09,1.38),.0013)
def _(P):
    d=None
    for k in range(9):
        z=1.060+.036*k;x=ipt(z,CX)+(.062 if k<4 else .062-.018*(k-3));e=vertebra(P,(x,0,z),rot(0,14 if k>2 else 6,0),1.85-.07*k);d=e if d is None else np.minimum(d,e)
    return d+F(.0010)*fbm(P,70,3)
# ---------- Halsberge mit Stacheln und zwei Sichelhoernern ----------
GC=V(.262,0,1.560);GM=rot(0,24,0)                                                                              # Ring kippt: hinten hoch, vorn tief
def ringp(a,r=.128,z=0.): a=np.radians(a);return GC+GM@V(r*.88*np.cos(a),r*np.sin(a),z)
def dorn(P,b,t,r,kn=0.):
    b,t=V(*b),V(*t);m=lerp(b,t,.45);d=tube(P,[b,m,t],[r,r*.62,.0004],.001);n=norm(t-b);q=P-b;h=q@n;c=q-h[:,None]*n;s=norm(np.cross(n,(.3,.2,1)));an=np.arctan2(c@np.cross(n,s).astype(F),c@s.astype(F));return d-F(r*.13)*np.abs(np.cos(an*2))*np.clip(1-h/ln(t-b),0,1)
@sdf('halsberge','eisen','chest',(.06,-.19,1.40),(.44,.19,1.72),.0013)
def _(P):
    q=(P-GC)@GM;x,y,z=q.T;a=np.arctan2(y,x/F(.88));r=np.sqrt((x/F(.88))**2+y**2);h=F(.036)+F(.010)*np.cos(a+np.pi);R=F(.128)+F(.012)*(z/F(.036))**2;d=slab(np.abs(z)-h,r-R,.0050,.0025)
    d=U(d,*[slab(np.abs(z-F(s)*(h-F(.004)))-F(.0055),r-R-F(.003),.0065,.0025) for s in(-1,1)]);kg=U(*[cap(P,ringp(k,.128,0),ringp(k,.142,0),.0075,.006) for k in range(-165,196,30)]);d=np.minimum(d,kg)
    return d+F(.0016)*fbm(P,42,4)
DO=[(k,1) for k in(118,150,180,210,242)]+[(k,0) for k in(0,28,50,72,95,-28,-50,-72,-95)]
@sdf('halsdornen','eisen','chest',(.0,-.31,1.30),(.52,.31,1.82),.0012)
def _(P):
    d=None
    for k,up in DO:
        n=norm(ringp(k,1.)-GC);b=ringp(k,.126,.012 if up else -.012);s=abs(k)
        if up: t=b+norm(n*.55+V(-.05,0,.9))*(.088 if k==180 else .078)
        elif k==0: t=b+norm(n*.45+V(0,0,-1))*.085
        else: t=b+norm(n*1.0+V(.0,0,(-.62 if s<40 else -.12 if s<60 else .06 if s<80 else .22)))*(.095 if s<40 else .150 if s<80 else .135)
        e=dorn(P,b-n*.004,t,.0150 if not up else .0125);d=e if d is None else np.minimum(d,e)
    for k,l in((14,.10),(-15,.09),(40,.10),(-41,.11),(62,.09),(-60,.10)):                                        # hintere Lage: haengende Klingen
        n=norm(ringp(k,1.)-GC);b=ringp(k,.118,-.020);d=np.minimum(d,dorn(P,b,b+norm(n*.35+V(-.15,0,-1))*l,.012))
    return d*F(.9)+F(.0008)*fbm(P,70,3)
HP=[(.402,.072,1.372),(.396,.076,1.440),(.388,.086,1.490),(.372,.118,1.545),(.356,.148,1.615),(.346,.156,1.700),(.344,.143,1.785),(.350,.112,1.860),(.360,.078,1.915),(.366,.060,1.985)]
@sdf('hoerner','eisen','chest',(.24,-.22,1.355),(.43,.22,2.02),.0012)
def _(P):
    q=aq(P);K=resample(resample(HP,.02),.008)
    for _i in range(6): K[1:-1]=(K[:-2]+2*K[1:-1]+K[2:])/4
    t=np.linspace(0,1,len(K));rad=np.interp(t,[0,.13,.22,.45,.70,.90,1],[.0012,.015,.027,.0315,.023,.012,.0006]).astype(F);T=norm(np.gradient(K,axis=0));best=np.full(len(q),9,F);C_=np.zeros_like(q);TT=np.zeros_like(q);R=np.zeros(len(q),F);en=np.zeros(len(q),bool);nK=len(K)-2
    for i in range(len(K)-1):                                                                                    # naechster Punkt der Mittellinie, dann ein einziger Klingenquerschnitt
        ab=K[i+1]-K[i];u=np.clip((q-K[i])@ab/(ab@ab),0,1);c=q-K[i]-u[:,None]*ab;l=ln(c);m=l<best;best[m]=l[m];C_[m]=c[m];TT[m]=T[i]+(T[i+1]-T[i])*u[m][:,None];R[m]=rad[i]+(rad[i+1]-rad[i])*u[m];en[m]=((i==0)&(u[m]<=0))|((i==nK)&(u[m]>=1))
    TT=norm(TT);sn=norm(np.cross(TT,V(1,0,0)));w=(C_*sn).sum(-1);x=(C_*np.cross(sn,TT)).sum(-1);h=(C_*TT).sum(-1);e=np.maximum(np.abs(w)*F(.52)+np.abs(x)*F(.95)-R*F(.52),np.abs(w)-R);d=np.where(en,np.sqrt(np.maximum(e,0)**2+h*h),e)
    f=smin(d*F(.85),tube(q,[(.345,.100,1.535),(.372,.112,1.540)],[.020,.022]),.008);f=np.minimum(f,cyl(q,(.36,.108,1.545),(.398,.110,1.545),.0085,.002));f=np.minimum(f,dorn(q,(.348,.165,1.66),(.335,.208,1.680),.009))
    return f+F(.0009)*fbm(P,34,3)
# ---------- Sargdeckel auf den Schultern ----------
LO=V(.053,.309,1.732);LR=np.stack([V(-.7211,.4715,.5076),V(.4903,-.1703,.8547),V(.4895,.8653,-.1084)],-1).astype(F);LR=rot(0,0,-8)@LR   # Spalten: u nach hinten aussen, v Laenge, n aussen
_m=np.array([(-.126,.387),(.143,.103),(.158,-.015),(.084,-.362),(-.067,-.307),(-.192,.194)]);_i=np.array([(-.105,.315),(.110,.285),(.170,.095),(.080,-.345),(-.072,-.345),(-.172,.110)]);LV=[tuple(v) for v in _m*.90+_i*.10]
LD=.037
def lid(P): q=(P-LO)@LR;q[:,2]+=F(LD);return q,poly(q[:,0],q[:,1],LV)                                            # n = 0 in der Mitte der Kiste
def lw(u,v,n): return LO+LR@V(u,v,n-LD)
llo,lhi=LO+V(-.32,-.27,-.36),LO+V(.36,.18,.40)
@sdf('sarg','sargholz','clav',llo,lhi,.0017)
def _(P):
    q,d=lid(P);u,v,n=q.T;k=u/F(.058)+F(.10)*np.sin(v*7)+F(.09)*noise(q*V(.3,1,1),9,2);f=np.abs(k-np.round(k))*F(.058);nr=np.round(k);t=F(LD-.011)+F(.0035)*noise(np.stack([nr*3.1,nr*0,np.sign(n)*2],-1).astype(F),1.,3)
    g=q*V(1,.10,1);m=F(.0018)*fbm(g,52,4,3)+F(.0022)*np.abs(np.sin(u*330+7*noise(g,11,5)))**3;r=slab(d+F(.004),n,t,.002)+F(.0060)*np.exp(-(f/F(.0032))**2)+m
    rs=np.abs(u-F(.03)+F(.09)*v+F(.014)*noise(q,20,6));return smax(r,-np.maximum(rs-F(.0022)*np.clip(1-np.abs(v+.12)/.13,0,1),F(LD-.030)-np.abs(n)),.001)*F(.8)
def beul(q,s): return F(.0022)*np.maximum(fbm(q,40,3,s),-.1)*2
@sdf('sargbeschlag','eisen','clav',llo,lhi,.0014)
def _(P):
    q,d=lid(P);u,v,n=q.T;d=d+beul(q,4);w=F(.0145);r=slab(np.abs(d+w)-w,np.abs(n)-F(LD-.004),.0085,.0045)
    k=F(.0014)*np.exp(-((d+w)/F(.004))**2);r=r-k;sq=q.copy();sq[:,2]=np.abs(sq[:,2]);nv=U(*[ell(sq,(a,b,LD+.0045),(.0068,.0068,.0050)) for a,b in walk(LV,.072,.0145)])
    ek=None                                                                                                     # Eckbaender um die Kante
    for a,b in LV: c=ln(np.stack([u-F(a),v-F(b)],-1))-F(.034);e=np.maximum(np.abs(d+F(.0005))-F(.0045),np.maximum(c,np.abs(n)-F(LD)));ek=e if ek is None else np.minimum(ek,e)
    return U(r,nv,ek)+F(.0013)*fbm(q,55,4,5)
SKO=lw(-.022,.060,LD+.014);SKR=np.stack([norm(LR[:,2]+LR[:,0]*.10-LR[:,1]*.10),V(0,0,0),V(0,0,0)],-1)
_x=SKR[:,0];_z=norm(LR[:,1]-_x*(LR[:,1]@_x));SKR=np.stack([_x,np.cross(_z,_x),_z],-1).astype(F)
def schaedel2(p):
    q=aq(p);d=skull_cm(p,.8);d=smin(d,tube(q,[(8.8,.5,1.75),(8.5,2.4,2.75),(7.0,4.9,3.7),(5.4,5.9,3.2)],[.8,1.0,.9,.5],.7),.8);d=smax(d,-ell(q,(8.8,3.0,.35),(3.6,2.1,1.65),rot(0,0,14)@rot(18,0,0)),.5)
    n_=noise(p,.42,21);return d+F(.12)*np.exp(-(n_/F(.05))**2)*(p[:,2]>1.5)+F(.08)*fbm(p,1.3,3,2)
@sdf('sargschaedel','altknochen','clav',SKO-.115,SKO+.125,.0011)
def _(P): p=((P-SKO)@SKR/F(.0072)).astype(F);q,_d=lid(P);return np.maximum(smax(schaedel2(p),-ell(p,(-1.,-4.2,8.5),(1.6,1.2,2.2))+F(.3)*noise(p,1.2,3),.2)*F(.0072),-(q[:,2]-F(LD-.022)))
def sdorn():
    o=[];V_=np.array(LV)
    for a,b,t,l in((1,2,.10,.072),(2,3,.18,.078),(2,3,.60,.078),(2,3,.90,.05),(4,5,.62,.040)):
        p=lerp(V_[a],V_[b],t);e=norm(V_[b]-V_[a]);nn=np.array((-e[1],e[0]));nn=nn if nn@p>0 else -nn;o.append((lw(p[0]-nn[0]*.006,p[1]-nn[1]*.006,.0),lw(*(p+nn*l+np.array((0,.018))),.010)))
    return o
@sdf('sargdornen','eisen','clav',llo-.06,lhi+.06,.0012)
def _(P):
    d=None
    for a,b in sdorn(): n=norm(b-a);e=U(dorn(P,a,b,.0165),cyl(P,a+n*.002,a+n*.012,.0215,.003));d=e if d is None else np.minimum(d,e)
    return d*F(.9)+F(.0008)*fbm(P,70,3)
def flammen(P,cs):
    """schlanke, spitze Flammen wie auf dem Blatt"""
    d=None
    for x,y,z,a,h in cs:
        l=.036+a*1.45;q=P-V(x,y,z+h+.006+l*.5);t=np.clip(q[:,2]/F(l)+.5,0,1);w=F(l*.165)*np.sqrt(np.maximum(t*(1-t)**2.1*5.6,1e-5));c=q[:,:2]-F(.0025)*np.sin(t*5)[:,None];e=np.maximum(ln(c)-w,np.abs(q[:,2])-F(l*.5))*F(.6);d=e if d is None else np.minimum(d,e)
    return d
def lkerzen():
    T1,T2,S2=[np.array(LV[i]) for i in(0,1,2)];o=[]
    for t,n,r,h in((.05,.010,.011,.036),(.19,-.004,.0195,.105),(.35,.014,.0115,.038),(.50,-.006,.0195,.118),(.68,.010,.0115,.040),(.86,-.002,.0140,.060)):
        p=lerp(T1,T2,t);c=lw(p[0],p[1],n);o.append((float(c[0]),float(c[1]),float(c[2])-.002,r,h))
    return o
LK=lkerzen()
@sdf('sargwachs','wax','clav',LO+V(-.16,-.20,-.02),LO+V(.38,.20,.48),.0013)
def _(P):
    T1,T2,S2=[np.array(LV[i]) for i in(0,1,2)];r=np.random.default_rng(4);d=candles(P,LK,3);q,dd=lid(P);p2=lambda t:lerp(T1,T2,t) if t<=1 else lerp(T2,S2,t-1)
    bl=tube(q,[(*p2(t),0) for t in(.0,.25,.5,.75,.97)],[.014,.022,.018,.022,.011],.01)*1.;d=smin(d,bl*F(.9),.008)
    dn=LR.T@V(0,0,-1);dn[2]=0;dn=dn/np.linalg.norm(dn)
    for sd in(1,-1):
        for t in np.linspace(.02,.99,13):
            t=t+r.uniform(-.03,.03);p=p2(t);l=r.uniform(.022,.105);e=norm(p2(min(t+.02,1))-p2(t-.02));w=r.uniform(.0036,.0060);a=np.array((*(p*1.),0));b=np.array((*p,sd*(LD+.003)));c=b+np.array((0,0,sd*.002))+dn*.012;f=b+dn*l;m=lerp(c,f,.6);d=smin(d,tube(q,[a,b*np.array((1,1,.6)),b,c,m,f],[w*1.3,w*1.4,w*1.25,w*1.05,w*.62,w*1.0],.004),.007)
    return d+F(.0006)*fbm(P,60,2)
@sdf('sargdocht','finster','clav',LO+V(-.16,-.20,.2),LO+V(.38,.20,.54),.0007)
def _(P): return wicks(P,LK)
@sdf('sargflamme','flame','clav',LO+V(-.16,-.20,.2),LO+V(.38,.20,.60),.0009)
def _(P): return flammen(P,LK)
# Traeger: Eisensattel auf der Schulter, zwei Winkelbaender zur Innenseite des Sargs, Riemen zur Halsberge
SAT=V(.030,.190,1.475)
def band(P,pts,w,th,up): 
    """flaches Eisenband entlang pts, Breite w in Richtung up"""
    d=None;pts=np.asarray(pts,F)
    for a,b in zip(pts[:-1],pts[1:]):
        ab=b-a;L=np.linalg.norm(ab);t=ab/L;s=norm(V(*up)-t*(V(*up)@t));n=np.cross(t,s);q=P-(a+b)/2;e=np.maximum(np.maximum(np.abs(q@t)-F(L/2+th*.8),np.abs(q@s)-F(w/2)),np.abs(q@n)-F(th));d=e if d is None else np.minimum(d,e)
    return d
@sdf('sargtraeger','eisen','clav',(-.24,.02,1.36),(.26,.36,1.92),.0014)
def _(P):
    d=None;NI=-2*LD-.003;add=lambda e:e if d is None else np.minimum(d,e)
    # Sattel: liegt auf dem Mantel ueber der Schulter
    c=V(*SH);q=P-c;s=ln(q*V(.80,1,1))-F(.108);pl=np.maximum(s,-(s+F(.006)));vz=-(q@norm(V(-.05,.35,.9)))+F(.040);kan=np.maximum(np.abs(vz+F(.004))-F(.006),np.abs(s)-F(.0055));d=U(np.maximum(pl,vz),kan)
    for u,v0,v1,bx in((-.070,-.02,.17,.085),(.035,-.09,.13,-.050)):
        a=lw(u,v0,NI+LD);b=lw(u,v1,NI+LD);f=c+V(bx,.010,.104);k=lerp(f,a,.55)+V(0,-.012,.020);d=np.minimum(d,band(P,[f-V(0,.0,.012),f+V(0,.004,.02),k,a,b],.036,.0050,LR[:,0]))
        for t in(.12,.5,.88): p=lerp(a,b,t);d=np.minimum(d,ell(P-p,-LR[:,2]*.006,(.008,.008,.008)))
        d=np.minimum(d,ell(P,f+V(0,0,.004),(.017,.017,.012)))
    a=ringp(100,.130,.0);d=np.minimum(d,band(P,[a,lerp(a,c+V(.05,.0,.10),.5)+V(0,0,.006),c+V(.045,.005,.103)],.030,.0042,(1,0,.3)));d=np.minimum(d,ell(P,a+V(0,.006,0),(.010,.010,.010)))
    return d*F(.9)+F(.0011)*fbm(P,50,4)
# ---------- Stab: Sarglaterne, Kerzen, Knochenmanschetten ----------
def st(P): return (P-S0)@STM                                                                                  # y laengs
KB=stp(2.205);KM=rot(0,0,24)@np.stack([V(0,1,0),V(0,0,1),V(1,0,0)],-1).astype(F);KM[:,1]=norm(STU*V(.6,.6,1));KM[:,0]=norm(np.cross(KM[:,1],KM[:,2]));KM[:,2]=np.cross(KM[:,0],KM[:,1])
KPV=[(-.064,.160),(-.103,.070),(-.062,-.160),(.062,-.160),(.103,.070),(.064,.160)];KT=.074
def kas(P): q=(P-KB)@KM;return q,poly(q[:,0],q[:,1],KPV)
def kw(u,v,n): return KB+KM@V(u,v,n)
klo,khi=KB-V(.19,.19,.24),KB+V(.19,.19,.24)
@sdf('laterne','sargholz','itemR',klo,khi,.0014)
def _(P):
    q,d=kas(P);u,v,n=q.T;r=slab(np.abs(d+F(.011))-F(.0065),n,KT-.004,.002);f=np.abs(((n/F(.040))+.5)%1-.5)*F(.040);return r+F(.0035)*np.exp(-(f/F(.0024))**2)+F(.0016)*fbm(q*V(1,.12,1),55,4,3)
@sdf('laternenbeschlag','eisen','itemR',klo,khi,.0012)
def _(P):
    q,d=kas(P);u,v,n=q.T;d=d+beul(q,6)*F(.7);w=F(.0095);r=slab(np.abs(d+w)-w,np.abs(n)-F(KT-.004),.0075,.004)
    sq=q.copy();sq[:,2]=np.abs(sq[:,2]);nv=U(*[ell(sq,(a,b,KT+.0035),(.0052,.0052,.004)) for a,b in walk(KPV,.062,.0095)]);ek=None
    for a,b in KPV: c=ln(np.stack([u-F(a),v-F(b)],-1))-F(.017);e=np.maximum(np.abs(d+F(.002))-F(.0045),np.maximum(c,np.abs(n)-F(KT)));ek=e if ek is None else np.minimum(ek,e)
    sk=st(P);ha=np.maximum(ln(sk[:,[0,2]])-np.interp(sk[:,1],[1.935,1.965,2.02,2.045],[.026,.030,.040,.062]).astype(F),np.maximum(1.935-sk[:,1],sk[:,1]-2.047));return U(r,nv,ek,ha*F(.8))+F(.0011)*fbm(q,60,4,5)
LSK=[(kw(.0,-.012,.020),1),(kw(0,-.012,-.020),-1)]
@sdf('laternenschaedel','altknochen','itemR',klo,khi,.0011)
def _(P):
    d=None
    for c,sg in LSK: R=np.stack([KM[:,2]*sg,KM[:,0]*sg,KM[:,1]],-1).astype(F);p=((P-c)@R/F(.0083)).astype(F);e=np.maximum(schaedel2(p+V(0,0,0)),-(p[:,0]+1.5));d=e if d is None else np.minimum(d,e)
    q,_=kas(P);w=U(*[ell(q,(0,-.150+.020*k,0),(.022,.0085,.022)) for k in range(4)]);return np.minimum(d*F(.0083),w)+F(.0006)*fbm(P,80,2)
def kk():
    o=[]
    for u,n,r,h in((-.018,.026,.0195,.108),(.047,-.026,.0145,.072),(-.052,-.030,.0115,.055),(.022,.038,.0105,.040),(-.088,.010,.0180,.082),(.090,.020,.0125,.056),(.012,-.042,.0110,.050)):
        v=float(np.interp(abs(u),[0,.064,.103],[.160,.160,.070]));c=kw(u,v,n);o.append((float(c[0]),float(c[1]),float(c[2])-.003,r,h))
    return o
SK=kk()
@sdf('stabwachs','wax','itemR',KB+V(-.17,-.17,-.10),KB+V(.17,.17,.32),.0012)
def _(P):
    d=candles(P,SK,5);q,dd=kas(P);r=np.random.default_rng(9);C=[np.array(v) for v in(KPV[1],KPV[0],KPV[5],KPV[4])]
    p2=lambda t:lerp(C[int(min(t,2.999))],C[int(min(t,2.999))+1],t-int(min(t,2.999)));bl=None
    for n in(-.042,.0,.042): e=tube(q,[(*p2(t),n) for t in np.linspace(.05,2.95,13)],[.011,.016,.013,.010,.014,.016,.012,.015,.016,.011,.013,.015,.010],.01);bl=e if bl is None else smin(bl,e,.012)
    d=smin(d,bl,.008);dn=KM.T@V(0,0,-1)
    for sd in(1,-1):
        for t in np.linspace(.1,2.9,15):
            p=p2(t+r.uniform(-.06,.06));l=r.uniform(.022,.090);w=r.uniform(.0030,.0048);b=np.array((p[0],p[1],sd*(KT+.003)));d=smin(d,tube(q,[(p[0],p[1],sd*.045),b+np.array((0,.003,0)),b-np.array((0,.010,-sd*.002)),b-np.array((0,l*.6,-sd*.002)),b-np.array((0,l,-sd*.002))],[w*1.5,w*1.4,w*1.1,w*.62,w],.004),.006)
        for n in np.linspace(-.062,.062,6):
            n=n+r.uniform(-.008,.008);l=r.uniform(.05,.125);w=r.uniform(.0032,.0050);b=np.array((sd*.103,.070,n));f=np.array((sd*(.103-.041*(l-.0)/.23),.070-l,n));d=smin(d,tube(q,[(sd*.092,.088,n),b+np.array((sd*.004,.002,0)),lerp(b,f,.6)+np.array((sd*.004,0,0)),f+np.array((sd*.004,0,0))],[w*1.6,w*1.3,w*.65,w*1.05],.004),.006)
    return d+F(.0006)*fbm(P,60,2)
@sdf('docht','finster','itemR',KB+V(-.14,-.14,.08),KB+V(.14,.14,.34),.0007)
def _(P): return wicks(P,SK)
@sdf('flamme','flame','itemR',KB+V(-.14,-.14,.08),KB+V(.14,.14,.42),.0009)
def _(P): return flammen(P,SK)
MA=[(1.028,1.130),(.815,.903),(.700,.746),(.571,.608)]
def sr(y): return np.interp(y,[0,.08,.6,1.0,1.4,1.95],[.0185,.0190,.0200,.0205,.0215,.0230]).astype(F)
@sdf('stab','stabholz','itemR',S0+V(-.045,-.10,.03),S1+V(.045,.045,-.05),.0014)
def _(P):
    q=st(P);y=q[:,1];a=np.arctan2(q[:,2],q[:,0]);r=ln(q[:,[0,2]]);k=np.stack([np.cos(a)*1.6,np.sin(a)*1.6,y*3],-1).astype(F);R=sr(y)+F(.0030)*noise(np.stack([y*0,y*0,y*11],-1).astype(F),1.)+F(.0028)*np.sin(a*3+y*14)+F(.0020)*np.abs(np.sin(a*4+y*5+2*noise(k,1.,4)))
    return np.maximum(r-R,np.maximum(.05-y,y-1.97))*F(.8)+F(.0014)*fbm(np.stack([np.cos(a)*2,np.sin(a)*2,y*3],-1).astype(F),4,4,3)
@sdf('stabwicklung','altleder','itemR',S0+V(-.05,-.10,.60),S1+V(.05,.05,-.05),.0012)
def _(P):
    q=st(P);y=q[:,1];a=np.arctan2(q[:,2],q[:,0]);r=ln(q[:,[0,2]]);R=sr(y)+F(.0035);d=None
    for sg,p in((1,.052),(-1,.071),(1,.11)):                                                                    # Riemen ueber Kreuz
        s=(y+F(.004)*noise(P,20,3))/F(p)+sg*a/(2*np.pi);e=np.abs(s-np.round(s))*F(p);e=slab(e-F(.0065),r-R-F(.001*sg),.0032,.0014);z=np.maximum(np.maximum(.60-y,y-1.965),-(np.abs(y-1.35)-F(.03))*0-9)
        if p==.052: z=np.maximum(z,np.maximum(1.62-y,-9))
        if p==.071: z=np.maximum(z,np.minimum(np.abs(y-1.55)-F(.10),np.minimum(np.abs(y-.98)-F(.035),np.minimum(np.abs(y-1.88)-F(.07),np.abs(y-.775)-F(.03)))))
        e=np.maximum(e,z);d=e if d is None else np.minimum(d,e)
    for z0 in(1.945,1.475,1.70): d=np.minimum(d,slab(np.abs(y-F(z0)-F(.003)*np.sin(a*2))-F(.014),r-R-F(.003),.0040,.002)+F(.0012)*np.abs(np.sin(y*420)))
    return d*F(.85)+F(.0009)*fbm(P,80,3)
@sdf('stabknochen','altknochen','itemR',S0+V(-.05,-.08,.54),S0+V(.06,.05,1.16),.0011)
def _(P):
    q=st(P);y=q[:,1];a=np.arctan2(q[:,2],q[:,0]);r=ln(q[:,[0,2]]);d=None
    for k,(u,o) in enumerate(MA): m=(u+o)/2;h=(o-u)/2;t=np.abs(y-m)/h;R=F(.0262)+F(.0085)*np.clip((t-.45)/.55,0,1)**2*(1+.35*np.cos(a*2+k))-F(.0040)*sstep(.92,1.02,t);e=np.maximum(r-R,np.abs(y-m)-F(h)-F(.003)*np.cos(a*2+k));e=np.maximum(e,F(.019)-r);d=e if d is None else np.minimum(d,e)
    n_=noise(P,38,4);return d*F(.8)+F(.0014)*fbm(P*V(1,1,.5),55,4)+F(.0014)*np.exp(-(n_/F(.05))**2)
@sdf('stabspitze','eisen','itemR',S0-V(.05,.05,.002),S0+V(.05,.05,.12),.0011)
def _(P):
    q=st(P);y=q[:,1];a=np.arctan2(q[:,2],q[:,0]);r=ln(q[:,[0,2]])*(1+.045*np.abs(np.cos(a*3)));d=np.maximum(r-np.interp(y,[0,.045,.050,.085,.090],[.013,.028,.029,.0255,.0245]).astype(F),np.abs(y-.045)-F(.045));return np.minimum(d,slab(np.abs(y-F(.087))-F(.006),r-F(.026),.0035,.0015))*F(.9)+F(.0010)*fbm(P,60,3)
# ---------- Zwei gefesselte Seelen, mit Ketten am Stab ----------
SE=[(V(.655,-.665,2.080),kw(-.095,-.010,.045),1.0),(V(.625,-.615,1.900),kw(-.070,-.150,.045),1.0)]            # Kopf, Anker am Kasten
SBL=[rot(0,14,-24),rot(0,10,-10)]                                                                               # Blickrichtung x
SS=.0066
def bogenzug(A,B,C_,n=13): t=np.linspace(0,1,n)[:,None];return (1-t)**2*A+2*t*(1-t)*B+t*t*C_
def wege(i):
    c,a,_=SE[i];R=SBL[i];h=c+R@V(-.022,0,.030);n=13;sp=lambda r0,p=1.3:list(np.maximum(r0*(1-np.linspace(0,1,n))**p,.0010));m=lerp(h,a,.45)+V(0,-.004,.045 if i==0 else .035);k=1. if i==0 else .92;u=c+R@V(-.004,0,-.052)
    return [(h,m,a,[.030,.0285,.0265,.024,.021,.018,.015,.0122,.0098,.0078,.006,.0046,.0034]),(h+V(0,-.012,.012),m+V(.01,-.012,.030),lerp(h,a,.86)+V(0,-.004,.034),sp(.014)),(h+V(0,.016,-.010),m+V(0,.010,-.040),lerp(h,a,.72)+V(0,.006,-.040),sp(.012)),
     (u,u+V(-.010,-.018,-.120)*k,u+V(-.045,.062,-.235)*k,[.0265,.0262,.0255,.0240,.0215,.0188,.0160,.0132,.0105,.0080,.0056,.0034,.0010]),(u+V(0,-.014,.0),u+V(0,-.040,-.10)*k,u+V(-.010,-.010,-.185)*k,sp(.0135)),(u+V(0,.012,-.02),u+V(0,.020,-.10)*k,u+V(-.02,.088,-.165)*k,sp(.0125))]
def seel(P,i,was):
    """was 0: Schleier und Kopf, 1: Augen- und Mundschatten"""
    c,a,_=SE[i];R=SBL[i];p=((P-c)@R/F(SS)).astype(F);q=aq(p)
    kopf=smin(ell(p,(-.8,0,3.2),(8.4,6.4,6.6)),ell(p,(2.6,0,-5.5),(4.6,4.0,6.8)),4.);loch=U(ell(q,(6.6,2.9,1.0),(3.4,2.0,2.4),rot(14,0,0)),ell(p,(7.6,0,-8.0),(3.6,2.3,4.3)),ell(q,(7.6,.7,-2.4),(2.2,.6,1.2)))
    if was: return np.maximum(loch,smax(kopf,-(kopf+1.1),.1)*1.+0*0)*F(SS) if 0 else np.maximum(U(ell(q,(6.6,2.9,1.0),(3.4,2.0,2.4),rot(14,0,0))+F(.15),ell(p,(7.6,0,-8.0),(3.6,2.3,4.3))+F(.15),ell(q,(7.6,.7,-2.4),(2.2,.6,1.2))+F(.05)),kopf+F(1.0))*F(SS)
    d=smax(kopf,-loch,.6)*F(SS);w=lambda t,k:V(np.sin(t*5+k*2.1+i),np.cos(t*4+k*1.7),np.sin(t*3.3+k))*F(.014)*np.sin(np.pi*min(t,1))**.7
    for A,B,C_,rad in wege(i): d=smin(d,tube(P,bogenzug(A,B,C_),rad,.004),.014)
    return d*F(.9)
for i in(0,1):
    c=SE[i][0];lo=np.minimum(c,SE[i][1])-V(.07,.08,.0);hi=np.maximum(c,SE[i][1])+V(.09,.10,.06);lo[2]=c[2]-.30
    sdf('seele%d'%(i+1),'seele','itemR',lo,hi,.0015)(lambda P,i=i:seel(P,i,0))
    sdf('seelengesicht%d'%(i+1),'seelendunkel','itemR',c-.07,c+.07,.0009)(lambda P,i=i:seel(P,i,1))
def seelschein(P,i):
    """helle Schlieren auf Schweif und Leib, dazu Stirn, Jochbein und Nasenbein"""
    c,a,_=SE[i];R=SBL[i];p=((P-c)@R/F(SS)).astype(F);q=aq(p);d=tube(p,[(4.8,2.2,8.3),(-.5,2.6,10.0),(-6,2.,8.)],[.15,.40,.15])*F(SS)
    for k,(A,B,C_,rad) in enumerate(wege(i)):                                                                   # zwei feine Lichtlinien je Zipfel
        K=bogenzug(A,B,C_);r0=np.asarray(rad);o=V(.90,-.30,.0);o2=V(.80,.45,.12)
        for g,(v,z0,z1) in enumerate(((o,1,11),(o2,2,9))):
            if k not in(0,3) and g: continue
            Q=K+norm(v)*(r0*.97)[:,None];m=z1-z0;d=np.minimum(d,tube(P,list(Q[z0:z1+1]),[.0004+.0022*np.sin(np.pi*j/m)**.7 for j in range(m+1)]))
    return d
for i in(0,1):
    c=SE[i][0];lo=np.minimum(c,SE[i][1])-V(.07,.08,.0);hi=np.maximum(c,SE[i][1])+V(.09,.10,.06);lo[2]=c[2]-.30
    sdf('seelenschein%d'%(i+1),'seelenhell','itemR',lo,hi,.0010)(lambda P,i=i:seelschein(P,i))
def reif(c,n,r,w): M=basis(n);return place(mesh(lambda q:torus(q*V(1,1,1),r,w),(-r-.01,-r-.01,-w*2),(r+.01,r+.01,w*2),.0009*DETAIL),c,M)
@part('seelenketten','eisen','itemR')
def _():
    o=[]
    for i,(c,a,_) in enumerate(SE):
        n=norm(a-c);hc=c+SBL[i]@V(-.030,0,.006)+n*.020;o+=[reif(hc,n,.036,.0042),reif(hc+n*.016,n,.030,.0036)]     # Fessel um den Schweif am Hinterkopf
        o+=[chain(sag(hc+n*.004+V(0,.034,-.010),a+V(0,.0,.006),.030,40),.0215,.0032,i),chain(sag(hc+n*.010+V(.030,-.004,-.014),a-V(0,0,.010),.075,44),.0215,.0032,i+5)]
        o.append(reif(a,norm(V(.3,1,.2)),.0125,.0036))
        o.append(mesh(lambda P:ell(P,a+(KB-a)*.06+V(0,.0,.004),(.012,.012,.012)),a-.03,a+.03,.001*DETAIL))
    b=SE[0][1];o.append(chain(resample([b,b-V(-.006,.004,.09),b-V(.0,-.004,.155)],.01),.020,.0030,12))
    for s in(-1,1):                                                                                             # Schlaufen vom Kasten zum Schaft
        p=kw(s*.056,-.160,.050);e=stp(1.955)+(p-stp(2.05))*V(.45,.45,0)+0;o+=[reif(p-V(0,0,.004),V(1,0,0),.010,.0030),chain(sag(p-V(0,0,.012),e,.045,30),.0195,.0029,20+s)]
        p=kw(s*.056,-.160,-.050);e=stp(1.955)+(p-stp(2.05))*V(.45,.45,0);o+=[reif(p-V(0,0,.004),V(1,0,0),.010,.0030),chain(sag(p-V(0,0,.012),e,.045,30),.0195,.0029,24+s)]
    return join(o)
# ---------- Beine und Mumienfuesse ----------
HIPv,KNv,ANv=V(*HIP),V(*KN),V(*AN);FYAW=15.;FM=rot(0,0,FYAW);FO=V(AN[0]-.004,AN[1],0);FS=1.12
def bein(P):
    n=norm(ANv-KNv);L=float(np.linalg.norm(ANv-KNv));q=P-KNv;t=q@n;c=q-t[:,None]*n;an=np.arctan2(c[:,1],c@norm(np.cross(V(0,1,0),n)).astype(F));x=t/F(L);R=np.interp(x,[-.08,.0,.10,.32,.62,.88,1.0,1.1],[.050,.056,.050,.056,.043,.035,.037,.036]).astype(F);return t,x,ln(c)-R,an,L
@sdf('schienbein','greis','shinL',(-.18,.06,.07),(.26,.32,.62),.0016)
def _(P):
    t,x,d,an,L=bein(P);k=smin(d,ell(P,KNv+V(.022,0,.0),(.044,.047,.052)),.02);k=smin(k,tube(P,[KNv+V(.036,-.004,-.05),lerp(KNv,ANv,.5)+V(.036,-.006,0),ANv+V(.030,-.008,.03)],[.012,.010,.010]),.014);return np.maximum(k,-(t+F(.07)))*F(.9)+F(.0016)*fbm(P,42,3)
@sdf('beinbinden','binden','shinL',(-.20,.06,.055),(.26,.34,.60),.0013)
def _(P):
    """Mullbinden, ueber Kreuz, mit Luecken"""
    t,x,d,an,L=bein(P);r=[]
    for sg,p,o in((1,.052,.0065),(-1,.078,.0110)):
        s=(t+F(.006)*noise(P,15,2+sg))/F(p)+sg*an/(2*np.pi);nr=np.round(s);e=np.abs(s-nr)*F(p);w=F(.0205 if sg>0 else .0165)+F(.004)*noise(np.stack([nr*2.3,an,nr*0],-1).astype(F),1.,5);f=F(.0013)*np.sin(e*900);r.append(slab(e-w,d-F(o)-F(.0050)*(s-nr)*2+f*.4,.0046,.0018))
    z=np.maximum(-t+F(.02)+F(.012)*noise(P,20,4),t-F(L+.03));return np.maximum(U(*r),z)*F(.85)+F(.0011)*fbm(P,80,3)
RAY=[(-.040,.0135,.0125),(-.0165,.0105,.0100),(.0045,.0100,.0095),(.0235,.0095,.0090),(.0415,.0095,.0085)]      # grosse Zehe innen
def fk(P): return ((P-FO)@FM)/F(FS)
def fuss_(q,was=0):
    d=smin(ell(q,(-.042,0,.036),(.040,.031,.036)),tube(q,[(.002,0,.135),(.002,0,.085)],[.031,.034],.01),.022);d=smin(d,tube(q,[(-.045,0,.050),(-.030,0,.13)],[.012,.010]),.016)
    for s in(-1,1): d=smin(d,ell(q,(.004,s*.034,.082-.008*(s>0)),(.014,.010,.016)),.010)
    d=smin(d,ell(q,(.045,-.004,.052),(.055,.030,.026),rot(0,22,0)),.018);kr=None
    for i,(y,r,rt) in enumerate(RAY):
        x1=(.150,.158,.153,.143,.128)[i];b=np.array((.045,y*.55,.070-.006*i));k=np.array((x1,y*1.25,.0225));d=smin(d,tube(q,[b,lerp(b,k,.5)+np.array((0,0,.004)),k],[r*.95,r*.62,r*1.12],.003),.0065)
        l=(.040,.036,.034,.032,.028)[i];sp=(-.06,.0,.05,.10,.18)[i];p1=k+np.array((l*.62,l*sp,.0135));p2=k+np.array((l*1.30,l*sp*2,.0060));p3=k+np.array((l*1.78,l*sp*2.4,-.0085))
        if i==0: p1=k+np.array((l*.8,l*sp,.004));p2=k+np.array((l*1.5,l*sp*2,.003));p3=k+np.array((l*1.95,l*sp*2.4,-.0045))
        d=smin(d,tube(q,[k,lerp(k,p1,.5),p1,lerp(p1,p2,.5),p2,p3],[r*1.1,rt*.72,rt*1.08,rt*.72,rt*.98,rt*.80],.0025),.004);t=norm(p3-p2);c=tube(q,[p3-t*.004,p3+t*.012+np.array((.002,0,.003)),p3+np.array((.026,0,-.0075))],[rt*.80,rt*.62,.0006],.002);kr=c if kr is None else np.minimum(kr,c)
    return kr if was else smax(d,-(q[:,2]-F(.002)),.004)
flo,fhi=(-.24,.10,-.004),(.24,.48,.19)
@sdf('fuss','greis','footL',flo,fhi,.0012)
def _(P): q=fk(P);return (fuss_(q)+F(.0016)*fbm(q*V(.5,1,1),70,3)+F(.0010)*noise(q,130,3))*F(FS*.85)
@sdf('fusskrallen','kralle','footL',flo,fhi,.0009)
def _(P): return fuss_(fk(P),1)*F(FS*.9)
@sdf('fussbinden','binden','footL',flo,fhi,.0012)
def _(P):
    q=fk(P);d=fuss_(q)
    # Unterlage glatt: Binden spannen ueber die Strahlen
    h=smin(ell(q,(-.042,0,.036),(.043,.034,.038)),smin(tube(q,[(.002,0,.150),(.002,0,.085)],[.034,.037],.01),box(q,(.075,.001,.037),(.062,.047,.012),.011,rot(0,17,0)),.035),.03);b=np.minimum(d,h);r=[]
    for k,(n,c,w) in enumerate((((.97,.10,-.25),.108,.013),((.95,-.22,-.22),.080,.014),((.93,.25,-.25),.052,.013),((.80,.05,-.60),.004,.013),((.62,.0,.78),.076,.013),((.25,.15,.95),.118,.013),((-.30,.10,.95),.100,.012),((.88,-.30,.35),.090,.010))):
        n=norm(V(*n));z=q@n-F(c)-F(.004)*noise(q,16,k);r.append(slab(np.abs(z)-F(w),b-F(.0060+.0026*(k%3)),.0042,.0016)+F(.0004)*np.sin(z*900))
    e=np.maximum(U(*r),q[:,0]-F(.128));return smax(e,-(q[:,2]-F(.001)),.002)*F(FS*.85)+F(.0010)*fbm(P,85,3)
@sdf('hosen','hose','thighL',(-.22,-.04,.24),(.30,.34,1.03),.0019)
def _(P):
    a,b,c=HIPv,KNv,lerp(KNv,ANv,.62);d1=cap(P,a,b,.092,.074);d2=cap(P,b,c,.074,.082);d=smin(d1,d2,.03);n=norm(b-a);t=(P-a)@n;an=np.arctan2(P[:,1]-F(.16),P[:,0]-.05);kn=ln(P-b)
    f=F(.0125)*np.sin(t*46+3*noise(P,7,2)+an*1.5)*sstep(.02,.25,t)*sstep(.02,.16,kn)+F(.0085)*np.sin(kn*95+2*noise(P,9,4))*np.exp(-(kn/F(.14))**2)+F(.0095)*noise(P*V(1,1,.45),17,5)+F(.0050)*np.abs(np.sin(an*4+t*19+4*noise(P,8,7)))
    m=norm(c-b);s=(P-b)@m;z=s-F(.150)-F(.075)*np.abs(np.sin(an*2.5+noise(P*V(1,1,0),6,3)))+F(.02)*noise(P,34,6)*2;g=np.maximum(d-f,z);g=smax(g,-np.maximum(d-f+F(.007),F(.035)-s),.002)
    lo=noise(P,13,9);return np.maximum(g,-np.maximum(np.maximum(F(.55)-lo,-(d+F(.012)))*F(.06),F(.03)-s))*F(.8)+F(.0010)*fbm(P,60,3)
# ---------- Tuch: Rechnung zwischenspeichern, aeussere Lagen stossen an die inneren ----------
def sim(name,fn):
    """Schluessel: Name und SIMV-Stand; bei Aenderung Zahl erhoehen"""
    d=os.path.expanduser('~/un/cache');f=f'{d}/Necromancer_sim_{name}_{SIMV.get(name,1)}.npy'
    with open(f'{d}/Necromancer_sim_{name}.lock','w') as l:
        fcntl.flock(l,fcntl.LOCK_EX)
        if os.path.exists(f): return np.load(f)
        X=fn();np.save(f,X);return X
SIMV=dict(unterV=3,unterH=2,robe=2,panR=3,panL=3,umh2=3,umh=3,revL=3,revR=3,aerL=3,aerR=3)
def body(P,o=0.,legs=True,arms=True):
    q=aq(P);d=np.maximum(rumpf(P,o),.80-P[:,2])
    if legs: d=smin(d,U(cap(q,HIP,KN,.092+o,.082+o),cap(q,KN,AN,.082+o,.066+o)),.05);d=np.minimum(d,cap(q,(-.09,.24,.05),(.10,.29,.03),.06,.05))
    if arms: d=np.minimum(d,U(cap(q,SH,(.04,.31,1.22),.074+o,.070+o),cap(P,EL_,WR,.052+o,.040+o),cap(P,ER,WRr,.052+o,.040+o)))
    return d
def col(f): return baked(f,(-.80,-.75,-.05),(.60,.75,1.75),.012)
AX=-.07
def shell(Zs,base,o=.010,k=2):
    """Unterlage plus gerechnete Lagen: groesster Radius um die Achse x = AX je Winkel und Hoehe"""
    from scipy.ndimage import maximum_filter,gaussian_filter
    na,nz=240,180;g=np.zeros((na,nz),F)
    for Z in Zs: Zf=upgrid(Z,5).reshape(-1,3)-V(AX,0,0);a=((np.arctan2(Zf[:,1],Zf[:,0])/(2*np.pi)+.5)*na).astype(int)%na;z=np.clip((Zf[:,2]/1.7*nz).astype(int),0,nz-1);np.maximum.at(g,(a,z),ln(Zf[:,:2]))
    g=gaussian_filter(maximum_filter(g,(2*k+1,5),mode=('wrap','nearest')),(.8*k,.8),mode=('wrap','nearest'))
    def fn(P):
        q=P-V(AX,0,0);t=np.stack([((np.arctan2(q[:,1],q[:,0])/(2*np.pi)+.5)*na)%na-.5,q[:,2]/1.7*nz-.5]);r=map_coordinates(g,t,order=1,mode='grid-wrap').astype(F);return np.minimum(base(P),(ln(q[:,:2])-r-F(o))*F(.7)+np.where(r<.04,F(1),F(0)))
    return fn
def rockX(a0,a1,L,nu,nv,o,weit,falten,amp,seed,z0=1.06,hinten=.0,vorn=0.):
    """Startlage: Bahn um die Huefte, Winkel in Grad, 0 vorn, 90 links"""
    u,t=g2(nu,nv);a=np.radians(lerp(a0,a1,u));z=z0-L*t;f=np.sin((a-np.radians(a0))*falten+seed+.8*np.sin(a*3+seed));k=1+amp*(.35+t)*f
    e=o+weit*t+hinten*t**1.6*np.maximum(-np.cos(a),0)**2+vorn*np.sin(np.pi*np.clip(t*1.2,0,1))*np.maximum(np.cos(a),0)**2;ax=np.interp(z,ZT,AT)*0+ipt(z0,AT)+e;bx=ipt(z0,BT)+e
    return np.stack([ipt(z0,CX)+ax*np.cos(a)*k,bx*np.sin(a)*k,z],-1).astype(F),t
def s_unterV(): X,t=rockX(-44,44,1.03,56,62,.030,.12,9,.10,3,1.055,0,.10);return drape(X,(t<.03).astype(F),col(lambda P:body(P,.006,True,False)),seed=3,steps=230)
def s_unterH(): X,t=rockX(84,276,1.05,104,62,.012,.15,13,.10,5,1.055,.16);return drape(X,(t<.03).astype(F),col(lambda P:body(P,.006,True,False)),seed=5,steps=230,floor=.012)
def s_robe():
    X,t=rockX(64,296,1.07,116,64,.026,.19,11,.11,8,1.060,.20);U0=sim('unterH',s_unterH);return drape(X,(t<.03).astype(F),col(shell([U0],lambda P:body(P,.022,True,False),.012)),seed=8,steps=250,floor=.016)
def s_pan(s):
    X,t=rockX(*((-118,-9) if s<0 else (9,118)),.86,64,54,.036,.17,9,.11,11+s,1.065,.0,.06);return drape(X,(t<.03).astype(F),col(shell([sim('unterV',s_unterV),sim('robe',s_robe)],lambda P:body(P,.030,True,False),.012)),seed=12+s,steps=230)
def s_umh2():
    X,t=rockX(100,262,.88,80,58,.055,.17,8,.12,17,1.30,.12);X[...,0]-=.030*(1-t);return drape(X,(t<.03).astype(F),col(shell([sim('robe',s_robe)],lambda P:body(P,.034,True,False),.016)),seed=17,steps=230)
NK=V(.165,0,1.560)
def umhX(a0,a1,L,nu,nv,seed,falten,amp,flare,r0=.112):
    """vom Halsring ueber Buckel und Schultern, dann hinab"""
    u,t=g2(nu,nv);a=np.radians(lerp(a0,a1,u));s=t*L;ca,sa=np.cos(a),np.sin(a);ox=np.where(ca<0,.265,.17);oy=.335;ro=1/np.sqrt((ca/ox)**2+(sa/oy)**2);s1=ro-r0;fl=np.sin((a-np.radians(a0))*falten+seed+.7*np.sin(a*4+seed));r=r0+np.minimum(s,s1)+np.maximum(s-s1,0)*flare;r=r*(1+amp*sstep(.05,.8,s/s1)*fl*(1+.8*t));z=NK[2]-.62*np.minimum(s,s1)-np.maximum(s-s1,0)*np.sqrt(1-flare**2)+.045*np.maximum(-ca,0)*(1-t)
    return np.stack([NK[0]+r*ca,r*sa,z],-1).astype(F),t
def s_umh():
    X,t=umhX(57,303,1.06,150,70,23,9,.085,.16);C=col(shell([sim('umh2',s_umh2),sim('robe',s_robe)],lambda P:body(P,.034,False,True),.014));return drape(X,(t<.045).astype(F),C,seed=23,steps=270)
def s_rev(s):
    """Vorderkante des Umhangs: haengt vor den Schultern, rahmt die Rippen"""
    u,t=g2(26,54);L=.70;y=lerp(.122,.235,u);k=np.clip(t*L/.17,0,1);x=lerp(.215,.205,u)-.02*t+.030*np.sin(u*15+s)*(.3+t);zt=1.535-.02*u;X=np.stack([lerp(.150,x,k),y+.018*t*np.sin(u*9+s),zt-.05*k-np.maximum(t*L-.13,0)],-1).astype(F);X[...,1]*=s
    return drape(X,(t<.05).astype(F),col(lambda P:np.minimum(body(P,.022,False,True),1+0*P[:,0])),seed=31+s,steps=220)
def s_aer(s):
    """Aermel: offenes Tuch ueber dem Arm, haengt vorn und hinten in Fetzen herab"""
    S,E,W_=(SH,EL_,WR) if s>0 else ((SH[0],-SH[1],SH[2]),ER,WRr);S,E,W_=V(*S),V(*E),V(*W_);W_=E+(W_-E)*(.84 if s>0 else .80);u,t=g2(110,46);l1,l2=np.linalg.norm(E-S),np.linalg.norm(W_-E);d=t*(l1+l2);k=np.clip(d/l1,0,1)[...,None];m=np.clip((d-l1)/l2,0,1)[...,None]
    c=S+(E-S)*k+(W_-E)*m;b=sstep(l1-.09,l1+.09,d)[...,None];n=norm(norm(E-S)*(1-b)+norm(W_-E)*b);auss=V(.0,s,0)                                    # Querrichtung: am Oberarm nach vorn/hinten, am Unterarm nach links/rechts
    q=norm(np.cross(n,norm(V(0,0,1)*b+auss*(1-b))));up=norm(np.cross(q,n));up=np.where((up@V(0,s,1.))[...,None]<0,-up,up);q=np.cross(n,up)
    a=(u-.5)*2;R=np.interp(t,[0,.3,.55,1],[.090,.092,.092,.084]);bo=np.clip(np.abs(a)/.42,0,1)*np.pi/2;hang=np.interp(t,[0,.25,.45,.62,.8,1],[.06,.16,.26,.38,.54,.60] if s>0 else [.06,.20,.50,.66,.66,.56]);h=np.clip((np.abs(a)-.42)/.58,0,1)*hang
    f=.020*np.sin(t*21+a*2+s)*np.clip(np.abs(a)-.25,0,1)*1.4;X=c+q*(np.sign(a)*np.sin(bo)*R)[...,None]+up*(np.cos(bo)*R)[...,None];X[...,2]-=h;X+=q*(f*np.sign(a))[...,None];X[...,1]+=s*h*.10
    pin=((np.abs(a)<.10)*.9+(t<.03)*1.).clip(0,1).astype(F);g=lambda P:U(cap(P,S,E,.066,.060),cap(P,E,W_+(W_-E)*.3,.056,.048),rumpf(P,.028),smin(cap(aq(P),HIP,KN,.12,.11),torso(P,.05),.05));return drape(X.astype(F),pin,col(g),seed=60+s,steps=230,wind=(-.25,0,0))
BUCHTIEF={45:.020,48:.000,52:.008,47:.0}                                                                       # je Lage (Saat) Abstand hinter dem Buch
def hinterbuch(X,tief):
    """Tuch der linken Seite liegt hinter dem Buch: neben dem Buch gibt die Grenze schraeg nach"""
    q=bu(X.reshape(-1,3));d=np.maximum(np.maximum(np.abs(q[:,0])-F(BB+.010),np.abs(q[:,1])-F(BH+.012)),0);li=F(-BD-.014-tief)+d*F(1.3);v=q[:,2]-li;m=(v>0)&(d<.16)&(np.abs(q[:,2])<.22);k=F(.012);nz=np.where(m,li+k*(1-np.exp(-v/k))*np.clip(d/F(.04),0,1),q[:,2]);nz=nz+(q[:,2]-nz)*sstep(.09,.16,d)
    return (X.reshape(-1,3)+(nz-q[:,2])[:,None]*BN[:,2]).reshape(X.shape).astype(F)
def schnitt(X,G,th):
    """Tuch X[nu,nv,3], sichtbar wo G > 0; die Kante laeuft genau auf G = 0, keine Treppen"""
    from scipy.ndimage import label
    l,n=label(G>0);c=np.bincount(l.ravel());c[0]=0;G=np.where((G>0)&(c[l]<c.max()*.02),-np.abs(G),G);G=np.where(np.abs(G)<1e-5,1e-5,G)
    nu,nv=G.shape;I=np.arange(nu*nv).reshape(nu,nv);a,b,cc,d=[k.ravel() for k in(I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:])];T=np.concatenate([np.stack([a,b,cc],-1),np.stack([a,cc,d],-1)]);v=X.reshape(-1,3);g=G.ravel();N=norm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1))).reshape(-1,3)
    k=(g[T]>0).sum(1);out=[T[k==3]];E=[]
    def dreh(T,m):                                                                                              # Ecke mit Sonderstellung nach vorn
        j=np.argmax(m,1);r_=np.arange(len(T));return T[r_,j],T[r_,(j+1)%3],T[r_,(j+2)%3]
    T1=T[k==1];T2=T[k==2];p,q,w=dreh(T1,g[T1]>0);p2,q2,w2=dreh(T2,g[T2]<=0);n1,n2=len(p),len(p2)
    E=np.concatenate([np.stack([p,q],-1),np.stack([p,w],-1),np.stack([q2,p2],-1),np.stack([w2,p2],-1)]);key=np.sort(E,1);uq,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel()+len(v);A,B=uq[:,0],uq[:,1];t=(g[A]/(g[A]-g[B]))[:,None].clip(.02,.98)
    v=np.concatenate([v,v[A]+(v[B]-v[A])*t]);N=np.concatenate([N,norm(N[A]+(N[B]-N[A])*t)]);e1,e2,e3,e4=inv[:n1],inv[n1:2*n1],inv[2*n1:2*n1+n2],inv[2*n1+n2:]
    f=np.concatenate(out+[np.stack([p,e1,e2],-1),np.stack([q2,w2,e4],-1),np.stack([q2,e4,e3],-1)])
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,iv,ct=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True);r=e[ct[iv.ravel()]==1];m=len(v);rand=np.zeros(m,bool);rand[r.ravel()]=True;h=(th/2*np.where(rand,.45,1.))[:,None]
    ff=np.concatenate([f,f[:,::-1]+m,np.stack([r[:,1],r[:,0],r[:,0]+m],-1),np.stack([r[:,1],r[:,0]+m,r[:,1]+m],-1)]);vv=np.concatenate([v+N*h,v-N*h]);u=np.unique(ff);mp=np.zeros(len(vv),int);mp[u]=np.arange(len(u));return vv[u].astype(F),mp[ff].astype(np.int32)
def falten(Z,n,amp,seed,t0=.0,t1=.35,quer=0):
    """schwere, unregelmaessige Falten nach aussen aufgelegt"""
    U_,T=np.meshgrid(np.linspace(0,1,Z.shape[0]),np.linspace(0,1,Z.shape[1]),indexing='ij');a,b=(T,U_) if quer else (U_,T);c=np.stack([a*n*.45,b*1.3,a*0],-1).astype(F);x=a*n+.85*noise(c,1.,seed)+.25*noise(c,2.7,seed+1);k=np.floor(x);h=.55+.45*noise(np.stack([k*1.7,b*.9,k*0],-1).astype(F),1.,seed+2)
    w=np.abs(np.sin(np.pi*x));p=(1-w)**1.5*0+w**.75;D=amp*h*p+amp*.30*np.abs(np.sin(np.pi*(x*2.6+noise(c,3.,seed+3))));D=D*sstep(t0,t1,T if not quer else 1.)
    N=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));o=Z-V(-.02,0,0);o=o*V(1,1,.0);s=np.sign((N*o).sum(-1).mean());return Z+N*(D*s)[...,None]
def saum(Z,k,seed,hem,tief,zack,fa=None,holes=.44,seite=.03,th=.0034):
    """Zerfetzter Saum: hem = Saumlage (0..1) an Stuetzpunkten ueber die Breite, tief = Zungenlaenge"""
    k=max(2,round(k*1.5/DETAIL))*DETAIL;Z=finish(Z,k,seed)
    if fa: Z=falten(Z,*fa)
    nu,nv=Z.shape[:2];U_,T=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');p=np.stack([U_*zack,T*0,T*0],-1).astype(F);q=np.stack([U_*zack*1.1,T*7,T*0],-1).astype(F)
    x=U_*zack+.9*noise(p,.7,seed)+.22*noise(q,.9,seed+9)+.07*noise(q,3.1,seed+10);s=np.abs((x%1)-.5)*2;h=np.interp(U_,np.linspace(0,1,len(hem)),hem);pf=p+np.stack([T*0,T*9,T*0],-1).astype(F)
    e=h-tief*(.72*s**1.2*(.55+.45*noise(p,.8,seed+3))+.24*(.5+.5*noise(p,2.6,seed+1)))-.030*np.abs(noise(pf,7,seed+2))-.018*np.abs(noise(pf,19,seed+5));tz=U_*zack*4.6+1.1*noise(p,1.9,seed+11);kz=np.floor(tz);e=e-tief*.42*(.5+.5*noise(np.stack([kz*2.3,T*0,T*0],-1).astype(F),1.,seed+12))*np.abs((tz-kz)-.5)*2;G=e-T
    st=h-tief*(1.0+.5*noise(np.stack([np.round(x)*2.1,T*0,T*0],-1).astype(F),1.,seed+6));sl=np.abs(x-np.round(x))-.07*np.clip((T-st)/tief,0,1);lo=np.maximum((holes-fbm(q,.9,3,seed+4)),(h-tief*1.9)-T);sd=np.minimum(U_,1-U_)-seite*np.maximum(noise(np.stack([T*7,U_.round()*5,T*0],-1).astype(F),1.,seed+7)+.25,0)-seite*.3*np.abs(noise(pf,11,seed+8))
    if seed in BUCHTIEF: Z=hinterbuch(Z,BUCHTIEF[seed])
    return schnitt(Z,np.minimum(np.minimum(G,np.where(T>st,sl*.5,1)),np.minimum(lo*.4,sd)),th)
@part('unterrockV','nacht','skirtF')
def _(): return saum(sim('unterV',s_unterV),6,41,[.80,.93,1.0,.97,.84],.24,5,(5,.020,71,.0,.3))
@part('unterrockH','nacht','skirtB')
def _(): return saum(sim('unterH',s_unterH),6,42,[.95,1.03,1.0,1.03,1.03,1.0,1.03,.95],.17,9,(12,.018,72,.05,.4))
@part('robe','purpur','skirtB')
def _(): return saum(sim('robe',s_robe),6,43,[.98,1.06,.92,.86,.70,.86,.94,1.06,.98],.28,8,(11,.026,73,.05,.4))
@part('bahnR','purpur','skirtF')
def _(): return saum(sim('panR',lambda:s_pan(-1)),6,44,[1.0,1.0,1.0,.92,.78,.74],.26,5,(6,.026,74,.05,.4))
@part('bahnL','purpur','skirtF')
def _(): return saum(sim('panL',lambda:s_pan(1)),6,45,[.92,.95,.92,.96,1.0,1.0],.26,5,(6,.026,75,.05,.4))
@part('umhangU','purpur','capeB')
def _(): return saum(sim('umh2',s_umh2),6,46,[1.0,1.03,.98,.72,.30,.12],.24,6,(8,.030,76,.0,.3))
@part('umhang','purpur','capeA')
def _(): return saum(sim('umh',s_umh),5,47,[.29,.33,.38,.56,.92,1.0,.98,.84,.66,.62,.50,.46,.38,.33,.29],.17,13,(19,.030,77,.03,.30))
@part('reversL','purpur','chest')
def _(): return saum(sim('revL',lambda:s_rev(1)),6,48,[.72,.92,1.0,.90],.30,3,(3,.016,78,.05,.3))
@part('reversR','purpur','chest')
def _(): return saum(sim('revR',lambda:s_rev(-1)),6,49,[.80,1.0,.90,.96],.30,3,(3,.016,79,.05,.3))
def aermel(s,seed):
    Z=finish(sim('aerL' if s>0 else 'aerR',lambda:s_aer(s)),6,seed);nu,nv=Z.shape[:2];U_,T=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');a=np.abs(U_-.5)*2;sg=np.sign(U_-.5);t_=np.stack([T*3.2+sg*3,a*1.1,T*0],-1).astype(F)
    x=T*6+sg*.4+.8*noise(t_,1.,seed+20);D=.020*(.55+.45*noise(np.stack([np.floor(x)*1.7,sg,T*0],-1).astype(F),1.,seed+21))*np.abs(np.sin(np.pi*x))**.75*sstep(.12,.55,a)+.006*np.abs(np.sin(np.pi*(x*2.7+noise(t_,3.,seed+22))))
    y=a*7+noise(t_,2.,seed+23);D=D+.007*np.abs(np.sin(np.pi*y))*sstep(.6,.2,a);N=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));m=nu//2;ns=np.sign(N[m-3:m+3,:,2].mean());Z=Z+N*(D*ns)[...,None]
    p=np.stack([T*6+sg*7,T*0,T*0],-1).astype(F);q=np.stack([T*6,U_*18,T*0],-1).astype(F);pf=p+np.stack([T*0,a*9,T*0],-1).astype(F);x=T*4.6+sg*.3+.8*noise(p,.7,seed)+.20*noise(q,.9,seed+9)+.07*noise(q,3.,seed+10);z=np.abs((x%1)-.5)*2
    e=1.0-.46*(.68*z**1.2*(.55+.45*noise(p,.8,seed+3))+.28*(.5+.5*noise(p,2.2,seed+1)))-.040*np.abs(noise(pf,6,seed+2))-.022*np.abs(noise(pf,17,seed+5));r=np.stack([U_*14,T*6,T*0],-1).astype(F);tz=T*22+1.2*noise(p,1.6,seed+11);kz=np.floor(tz);e=e-.15*(.5+.5*noise(np.stack([kz*2.3,sg,T*0],-1).astype(F),1.,seed+12))*np.abs((tz-kz)-.5)*2;cu=1-.07*(.5+.5*noise(r,1.1,seed+8))-.022*np.abs(noise(r,5,seed+9))-T
    sl=np.abs(x-np.round(x))-.075*np.clip((a-.62)*2.6,0,1);lo=np.maximum(.42-fbm(q,.8,3,seed+4),.60-a);Z=hinterbuch(Z,BUCHTIEF[52]) if s>0 else Z;return schnitt(Z,np.minimum(np.minimum(e-a,cu),np.minimum(np.where(a>.62,sl*.5,1),lo*.4)),.0034)
for sd,s in(('L',1),('R',-1)): part('aermel'+sd,'purpur','arm'+sd)(lambda s=s:aermel(s,51+s))
@sdf('innenhemd','finster','chest',(-.05,-.40,1.17),(.13,.40,1.53),.0028)
def _(P): q=aq(P);d=cap(q,SH,(.04,.31,1.21),.058,.046);return np.maximum(d,-(rumpf(P,-.004)))+F(.003)*np.sin((P[:,2]+P[:,0]*.4)*95+3*noise(P,8,2))
# ---------- Guertel: Tuchwulst, Knochenkette, haengende Gebeine ----------
GZ=1.052
def gring(P,o,z0,kip=.0): a=np.arctan2(P[:,1],P[:,0]-F(ipt(GZ,CX)));A=ipt(GZ,AT)+o;B=ipt(GZ,BT)+o;x=(P[:,0]-F(ipt(GZ,CX)));r=np.sqrt((x/A)**2+(P[:,1]/B)**2+1e-9);return a,(r-1)*min(A,B),P[:,2]-F(z0)-F(kip)*x
def gpt(a,o,z=GZ): a=np.radians(a);A=ipt(GZ,AT)+o;B=ipt(GZ,BT)+o;n=norm(V(np.cos(a)/A,np.sin(a)/B,0));return V(ipt(GZ,CX)+A*np.cos(a),B*np.sin(a),z),n
@sdf('hueftwulst','purpur','hips',(-.28,-.26,1.00),(.16,.26,1.16),.0014)
def _(P):
    d=None
    for k,(o,z,w,kp) in enumerate(((.022,1.082,.022,.10),(.030,1.058,.020,-.10),(.024,1.108,.017,.02))):
        a,r,h=gring(P,o,z+.0,kp);c=np.stack([np.cos(a)*2,np.sin(a)*2,a*0+k*3],-1).astype(F);h=h-F(.010)*noise(c,1.2,k)-F(.008)*np.cos(a)*(k==2);r=r-F(.006)*noise(c,1.7,k+3);th=np.arctan2(h,r);f=F(.0032)*np.sin(th*3+a*4+k)+F(.0030)*np.sin(th*4-a*7+k*2);e=(np.sqrt(r**2+(h*.80)**2)-F(w)-f)*F(.75);d=e if d is None else smin(d,e,.004)
    return d+F(.0008)*fbm(P,80,3)
def knoch(P,a,b,r,s=(0,1,0)): return longbone(P,a,b,r,2.1,1.9,s)
def bro(k,L,r):                                                                                                 # Knochen auf dem Guertel
    return mesh(lambda q:longbone(q,(-L/2,0,0),(L/2,0,0),r,2.1,1.9,(0,1,0))+F(.0006)*fbm(q,80,2,k),(-L/2-.02,-.022,-.018),(L/2+.02,.022,.018),.0009*DETAIL)
@part('knochenguertel','altknochen','hips')
def _():
    o=[];r=np.random.default_rng(6);B=[bro(k,l,w) for k,(l,w) in enumerate(((.050,.0068),(.042,.0080),(.036,.0060)))];wi=mesh(lambda q:vertebra(q,(0,0,0),rot(0,0,0),1.05)+F(.0008)*fbm(q,80,2),(-.075,-.045,-.03),(.03,.045,.03),.0010*DETAIL);sc=mesh(lambda q:schaedel2((q/F(.0034)).astype(F))*F(.0034),(-.045,-.032,-.045),(.04,.032,.045),.0008*DETAIL)
    a=-178;k=0
    while a<180:
        p,n=gpt(a,.058,GZ-.006+r.uniform(-.004,.004));T=norm(V(-n[1],n[0],0));R=np.stack([T,V(0,0,1),n],-1).astype(F)
        o.append(place(B[k%3],p+n*.004,R@rot(0,0,r.uniform(-24,24)),1.15));o.append(place(B[(k+1)%3],p+n*.000-V(0,0,.021),R@rot(0,0,r.uniform(-30,30)),.95))
        if k%3==1: o.append(place(wi,p+n*.012+V(0,0,.004),basis(n)@rot(0,r.uniform(60,110),0)@rot(0,0,90),1.))
        a+=np.degrees(.043/ln(p[None,:2]-np.array([[ipt(GZ,CX),0]]))[0]);k+=1
    for a,z in((22,-.022),(48,-.026),(-62,-.022),(-160,-.022)): p,n=gpt(a,.066,GZ+z);o.append(place(sc,p+n*.004,np.stack([n,V(-n[1],n[0],0),V(0,0,1)],-1).astype(F)@rot(0,8,0),1.15))
    return join(o)
@part('guertelkette','eisen','hips')
def _():
    c=[]
    for z,o in((GZ+.013,.056),(GZ-.030,.054)): c.append(chain(np.array([gpt(a,o,z+.004*np.sin(a*.13))[0] for a in np.linspace(-180,180,90)]),.024,.0033,int(z*100)))
    for a,l in((-10,.085),(-30,.10),(8,.05)): p,n=gpt(a,.066,GZ-.034);c.append(chain(resample([p,p+n*.022-V(0,0,l)],.01),.016,.0024,int(a+50)))
    p,n=gpt(2,.074,GZ-.030);c.append(place(mesh(lambda q:dorn(q,(0,0,0),(0,0,-.062),.012)*F(.9),(-.02,-.02,-.066),(.02,.02,.016),.0009*DETAIL),p));return join(c)
GB=[(-24,.250,.0118,-.42,.050),(-7,.235,.0110,-.12,.046),(-128,.215,.0100,.16,.050),(-152,.230,.0105,.05,.050)]    # Winkel, Laenge, Dicke, Neigung seitlich, Ausladung nach unten
def gbx(k): a,L,r,s,w=GB[k];p,n=gpt(a,.080,GZ+.010);T=norm(V(-n[1],n[0],0));e=p+T*(s*L)+n*w-V(0,0,L*np.sqrt(1-s*s));return p,e,T,r,n
@part('haengeknochen','altknochen','hips')
def _():
    o=[]
    for k in range(4):
        p,e,T,r,n=gbx(k)
        def f(P):
            d=longbone(P,p,e,r,2.25,1.75,T,n*.004);n_=noise(P,40,k);d=d+F(.0012)*np.exp(-(n_/F(.05))**2)
            if k in(1,2): t=(P-e)@norm(p-e);d=np.maximum(d,-(t-F(.012)-F(.010)*np.abs(noise(P,130,k))))               # unten abgesplittert
            return d+F(.0010)*fbm(P*V(1,1,.5),60,4)
        o.append(mesh(f,np.minimum(p,e)-.035,np.maximum(p,e)+.035,.0012*DETAIL))
    return join(o)
@part('knochenriemen','altleder','hips')
def _():
    o=[]
    for k in range(4):
        p,e,T,r,n=gbx(k);x=norm(e-p);c=p+x*.030
        o.append(mesh(lambda P:band_ring(P,c,x,T,r*1.05),c-.04,c+.04,.0010*DETAIL))
        o.append(mesh(lambda P:tube(P,[c+n*(-r*1.1),p-n*.012+V(0,0,-.005),gpt(GB[k][0],.052,GZ+.020)[0]],[.0045,.0050,.0055],.003)+F(.0008)*fbm(P,90,2),c-.09,c+.09,.0011*DETAIL))
    return join(o)
def band_ring(P,c,x,T,r):
    q=P-V(*c);h=q@V(*x);e=q-h[:,None]*V(*x);d=ln(e)-F(r)
    return U(*[np.sqrt((np.maximum(np.abs(d-.0015)-F(.001),0))**2+(h-F(k)-F(.003)*np.sin(k*900))**2)-F(.0030) for k in(-.008,-.002,.004,.010)])
# ---------- Folterbuch an Ketten, Wachssiegel ----------
BP=V(.165,.265,.775);BN=basis((.80,.59,.10),(.17,-.02,1));BH,BB,BD=.142,.098,.030                             # halbe Hoehe, Breite, Dicke
def bu(P): return (P-BP)@BN
def bw(x,y,z): return BP+BN@V(x,y,z)
blo,bhi=BP-.21,BP+.21
@sdf('buch','einband','hips',blo,bhi,.0013)
def _(P):
    q=bu(P);x,y,z=q.T;bieg=F(.0030)*np.sin(x*22)+F(.0030)*noise(q,12,4);k=F(.0022)*fbm(q,42,4,3);d=np.maximum(np.abs(x)-F(BB),np.abs(y)-F(BH));ecke=np.maximum(np.abs(x)-BB+.02,0)+np.maximum(np.abs(y)-BH+.02,0);d=np.maximum(d,(ecke-F(.030)))+F(.0045)*np.maximum(noise(q,34,7),0)
    cv=slab(d,np.abs(z-bieg)-F(BD),.0046,.002);ru=np.maximum(np.maximum(np.sqrt(((x-F(BB-.014))/1.)**2+(z*.62)**2)-F(.0225),-(np.sqrt((x-F(BB-.014))**2+(z*.62)**2)-F(.0165))),np.maximum(np.abs(y)-F(BH-.002),F(BB-.016)-x))
    rib=[slab(np.abs(y-F(h))-F(.0060),np.sqrt((x-F(BB-.014))**2+(z*.62)**2)-F(.0235),.0032,.002) for h in(-.105,-.035,.035,.105)];rib=np.where(x>BB-.016,U(*rib),1)
    # Flickennaehte und Pressung auf dem Deckel
    rn=slab(np.abs(np.maximum(np.abs(x)-F(BB-.020),np.abs(y)-F(BH-.020)))-F(.0022),np.abs(z-bieg)-F(BD+.004),.0014,.0008);nt=np.abs(y+F(.35)*x-F(.045)+F(.006)*noise(q,30,2));st_=np.maximum(np.maximum(nt-F(.008),np.abs(((x/F(.013))%1)-.5)*F(.013)-F(.0016)),np.abs(np.abs(z-bieg)-F(BD+.0045))-F(.0022));st_=np.maximum(st_,np.abs(x)-F(BB-.004))
    cv=cv+F(.0022)*np.exp(-(nt/F(.0018))**2);return U(cv+k,ru+k,rib+k*.6,rn,st_)*F(.85)
@sdf('buchseiten','binden','hips',blo,bhi,.0012)
def _(P): q=bu(P);x,y,z=q.T;w=F(.0022)*np.sin(z*1500+2*noise(q,18,3))+F(.0040)*noise(np.stack([x*0+z*160,y*0,z*0],-1).astype(F),1.,3);return np.maximum(np.maximum(np.abs(y)-F(BH-.010)+w,F(-BB+.008)-x-w*-1),np.maximum(np.abs(z)-F(BD-.004),x-F(BB-.018)))*F(.7)
@sdf('buchriemen','altleder','hips',blo,bhi,.0011)
def _(P):
    q=bu(P);x,y,z=q.T;d=np.maximum(np.abs(x)-F(BB+.004),np.abs(z)-F(BD+.0075));y=y+F(.004)+F(.0015)*noise(q,20,3);return np.maximum(slab(np.abs(y)-F(.0135),d,.0032,.0015),-9)+F(.0010)*fbm(q,60,3)
@sdf('buchbeschlag','eisen','hips',blo,bhi,.0010)
def _(P):
    q=bu(P);x,y,z=q.T;zz=np.abs(z)-F(BD+.0050);e=None
    for sx in(-1,1):
        for sy in(-1,1): u=F(BB)-x*sx;v=F(BH)-y*sy;c=np.maximum(np.maximum(-u-F(.002),-v-F(.002)),u+v-F(.052)+F(.006)*np.abs(np.sin((u-v)*110)));k=np.minimum(slab(c,zz,.0030,.0014),ell(np.stack([u-F(.013),v-F(.013),zz],-1),(0,0,.002),(.0055,.0055,.0045)));e=k if e is None else np.minimum(e,k)
    sch=slab(np.abs(np.maximum(np.abs(x+.030)-F(.0155),np.abs(y+.004)-F(.0185)))-F(.0032),z-F(BD+.0125),.0028,.0012);sch=np.minimum(sch,cap(q,(-.046,-.004,BD+.0135),(-.012,-.004,BD+.0145),.0026,.0022))
    for sx in(-.062,.058): sch=np.minimum(sch,ell(q,(sx,-.004,BD+.0105),(.0065,.0065,.0045)))
    oes=U(*[np.sqrt((np.sqrt((x-F(sx))**2+(y-F(BH+.007))**2)-F(.0115))**2+(z-F(.0))**2)-F(.0034) for sx in(-.052,.052)]+[box(q,(sx,BH-.006,0),(.013,.010,BD+.007),.002) for sx in(-.052,.052)]);return U(e,sch,oes)+F(.0008)*fbm(q,70,3)
WS=(.010,-.088)
@sdf('buchsiegel','wax','hips',blo,bhi,.0010)
def _(P):
    q=bu(P)-V(WS[0],WS[1],BD+.0145);d=smin(slab(np.sqrt(q[:,0]**2+q[:,1]**2)-F(.0370)*(1+.022*np.sin(np.arctan2(q[:,1],q[:,0])*3+1)+.016*np.sin(np.arctan2(q[:,1],q[:,0])*5)),q[:,2],.0050)-F(.0024),q[:,2]*0+1,.001);d=smax(d,-slab(np.sqrt(q[:,0]**2+q[:,1]**2)-F(.0265),q[:,2]-F(.0082),.0036),.0016);d=smin(d,slab(crown2d(q[:,0],q[:,1]+F(.003),.0150),q[:,2]-F(.0042),.0030),.001)
    for x,l,w in((-.016,.034,.0048),(-.003,.092,.0062),(.010,.050,.0050),(.021,.024,.004)): d=smin(d,tube(q,[(x,-.034,0),(x*.95,-.036-l*.6,.001),(x*.95,-.036-l,.001)],[w*1.1,w*.7,w*1.05],.003),.006)
    return d+F(.0007)*fbm(q,70,3)
@part('buchketten','eisen','hips')
def _():
    c=[];o1,o2=bw(-.052,BH+.018,0),bw(.052,BH+.018,0)
    for (a,o) in((24,o2),(58,o1)):
        p,n=gpt(a,.074,GZ-.026);c+=[reif(p,V(-n[1],n[0],0),.0125,.0036),chain(sag(p-V(0,0,.010),o,.012,40),.025,.0036,int(a))]
    c.append(chain(np.array([bw(.012,BH+.004,BD+.013),bw(.004,.090,BD+.0125),bw(.012,.035,BD+.0125),bw(.004,.012,BD+.0165),bw(.010,-.030,BD+.0150),bw(.010,-.052,BD+.0135)]),.022,.0032,7))
    c.append(chain(np.array([o1+V(0,0,.010),lerp(o1,bw(.012,BH+.004,BD+.013),.5)-V(0,0,.004),bw(.012,BH+.004,BD+.013)]),.022,.0032,8));return join(c)
# ---------- Zusammenbau ----------
def parts(only=None):
    out=[]
    for n,m,b,g in fig.build(only=only):
        if b in('thighL','shinL','footL'): out+=[(n,m,b,g),(n+'_R',m,b[:-1]+'R',mirror(g))]
        elif b=='clav': out+=[(n,m,'clavL',g),(n+'_R',m,'clavR',mirror(g))]
        else: out.append((n,m,b,g))
    return out
_Z=1.2214;_S=2.6886
CLOSE={'blattv':dict(target=(0,0,_Z),span=_S,az=0,el=2,lens=200),'blatts':dict(target=(0,0,_Z),span=_S,az=90,el=2,lens=200),'blatth':dict(target=(0,0,_Z),span=_S,az=180,el=2,lens=200),
 'kopfn':dict(target=(.40,0,1.63),span=.55,az=-28,el=4),'kopfv':dict(target=(.40,0,1.63),span=.62,az=0,el=2),'kopfs':dict(target=(.38,0,1.63),span=.55,az=88,el=2),'brust':dict(target=(.1,0,1.32),span=.62,az=-8,el=4),'sarg':dict(target=(.05,.30,1.78),span=.95,az=48,el=6),'sargi':dict(target=(0,.15,1.68),span=.85,az=-35,el=12),
 'laterne':dict(target=(.52,-.52,2.12),span=.92,az=12,el=4),'huefte':dict(target=(.0,.05,.92),span=.70,az=8,el=5),'buch':dict(target=(.03,.28,.86),span=.62,az=62,el=4),'fuesse':dict(target=(0,0,.20),span=.95,az=-18,el=12),'fausts':dict(target=(.42,-.44,1.33),span=.42,az=-20,el=5),'hand':dict(target=(.42,.42,1.18),span=.50,az=40,el=12),'spielnah':dict(target=(.05,0,1.2),span=2.9,az=-25,el=50)}
_m=lambda p:(p[0],-p[1],p[2])
JOINTS={'root':(None,(0,0,0)),'hips':('root',(-.07,0,1.0)),'spine':('hips',(-.05,0,1.10)),'chest':('spine',(.0,0,1.26)),'neck':('chest',(.10,0,1.49)),'head':('neck',(.345,0,1.640)),'jaw':('head',(.40,0,1.645)),
 'capeA':('chest',(-.06,0,1.52)),'capeB':('capeA',(-.22,0,1.24)),'skirtF':('hips',(.06,0,1.05)),'skirtB':('hips',(-.19,0,1.05)),'clavL':('chest',(.02,.10,1.49)),'clavR':('chest',(.02,-.10,1.49)),
 'armL':('chest',SH),'foreL':('armL',EL_),'handL':('foreL',WR),'armR':('chest',_m(SH)),'foreR':('armR',ER),'handR':('foreR',WRr),'itemR':('handR',tuple(float(v) for v in stp(FZ))),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',_m(HIP)),'shinR':('thighR',_m(KN)),'footR':('shinR',_m(AN))}
