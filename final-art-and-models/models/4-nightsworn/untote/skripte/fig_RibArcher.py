"""UN_RibArcher, Rippenschuetze, nach blatt/RibArcher.png vermessen: 466 Bildpunkte je Meter, Boden y = 900, Mitte x: vorn 230, Seite 735, hinten 1100.
Kein Tuch ueber dem Kopf (Paulo). Armbrust liegt schraeg vor dem Koerper, Schaft unter dem rechten Unterarm."""
from untot import *
import hashlib
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d
H=1.9
MATS={'altknochen':dict(a='#A99A7C',b='#6B5D47',rough=.62,metal=0,f=16,bump=.6,bf=150,edge='#D6CAAB',ew=.55,dirt='#1C150F',dw=.95),
 'blattstahl':dict(a='#4A4B4E',b='#25262A',rough=.45,metal=.85,f=9,bump=.3,bf=120,edge='#A9ABAE',ew=.95,dirt='#0F0D0B',dw=.95,rust=.25,rnd=.4),
 'blech':dict(a='#7E8083',b='#46484C',rough=.42,metal=.9,f=13,bump=.4,bf=70,edge='#DADBDA',ew=.95,dirt='#191512',dw=.95,rust=.2),
 'sargholz':dict(a='#4B3E34',b='#27201B',rough=.68,metal=0,f=10,bump=.6,bf=70,edge='#8A7560',ew=.7,dirt='#0C0908',dw=.95,aniso=1),
 'altleder':dict(a='#4E3A2C',b='#241A15',rough=.6,metal=0,f=17,bump=.7,bf=150,edge='#94765A',ew=.8,dirt='#0D0A08',dw=.95,stain=.4),
 'purpur':dict(a='#5B3A72',b='#33213F',stain=.55,rough=.9,metal=0,f=7,bump=.4,bf=420,edge='#8A6A9E',ew=.35,dirt='#140D18',dw=.75,sheen=.3,team=1),
 'leinen':dict(a='#83745B',b='#4F4433',stain=.6,rough=.9,metal=0,f=7,bump=.45,bf=400,edge='#B3A382',ew=.4,dirt='#1A140E',dw=.8,sheen=.2),
 'binde':dict(a='#7D6B56',b='#4C3F32',stain=.5,rough=.9,metal=0,f=9,bump=.45,bf=380,edge='#96846C',ew=.5,dirt='#15100C',dw=.9),
 'schnur':dict(a='#6E5A44',b='#3E3125',rough=.85,metal=0,f=30,bump=.4,bf=300,edge='#A08767',ew=.6,dirt='#140F0B',dw=.9),
 'haar':dict(a='#D2CFC8',b='#A5A29C',rough=.55,metal=0,f=30,bump=.2,bf=200,edge='#CFCCC6',ew=.3,dirt='#2A2724',dw=.5)}
fig=Fig('RibArcher')
def sdf(n,m,b,lo,hi,h,slack=0.): return fig.sdf(n,m,b,np.minimum(lo,hi),np.maximum(lo,hi),h,slack)
part=fig.part
def ik(s,w,l1,l2,pole):
    s,w=V(*s),V(*w);d=w-s;L=min(float(np.linalg.norm(d)),l1+l2-.002);n=norm(d);a=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-a*a,0));p=V(*pole);p=norm(p-n*(p@n));return tuple(float(v) for v in s+n*a+p*h)
def rau(P,s=0): return F(.0009)*fbm(P,55,3,s)+F(.0007)*noise(P,24,s+3)
def risse(P,f,seed,w=.05,t=.0012): n=noise(P,f,seed);return F(t)*np.exp(-(n/F(w))**2)*(noise(P,f*.5,seed+5)>.05)
def sweep(pts,r,step=.002,k=14,twist=0,strands=3,amp=.16,flach=None):
    p=resample(pts,step*DETAIL);n=len(p);r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r));t=norm(np.gradient(p,axis=0));a=norm(np.cross(t,(.13,.27,.95) if flach is None else flach));b=np.cross(t,a)
    th=np.linspace(0,2*np.pi,k,endpoint=False);s=np.arange(n)*step*DETAIL;R=r[:,None]*(1+amp*np.abs(np.cos(strands/2*(th[None]-s[:,None]*twist))) if twist else 1+0*th[None]);e=1 if flach is None else .35
    X=p[:,None]+a[:,None]*(R*np.cos(th))[...,None]+b[:,None]*(e*R*np.sin(th))[...,None];v=np.concatenate([X.reshape(-1,3),p[:1],p[-1:]]).astype(F)
    i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing='ij');A=i*k+j;B=i*k+(j+1)%k;C=B+k;E=A+k;f=np.concatenate([np.stack([A,B,C],-1).reshape(-1,3),np.stack([A,C,E],-1).reshape(-1,3)]);jj=np.arange(k)
    return v,np.concatenate([f,np.stack([(jj+1)%k,jj,jj*0+n*k],-1),np.stack([(n-1)*k+jj,(n-1)*k+(jj+1)%k,jj*0+n*k+1],-1)]).astype(np.int32)
# ---------- Masse ----------
SL,SR=(-.005,.172,1.462),(-.005,-.172,1.462)
HIPL,KNL,ANL=(0,.090,.965),(.030,.140,.505),(-.010,.190,.095)
HIPR,KNR,ANR=(0,-.090,.965),(.030,-.157,.505),(-.010,-.232,.095)
ZT=[.30,.50,.80,1.00,1.08,1.14,1.24,1.36,1.45,1.53,1.58];AT=[.205,.200,.178,.156,.146,.120,.112,.124,.118,.085,.060];BT=[.245,.235,.205,.182,.172,.140,.132,.150,.152,.110,.070]
torso=profil(ZT,AT,BT,0.)
# Armbrust lokal: x vorwaerts, y links, z oben; Ursprung im Bogenkreuz
S0=V(.520,.058,1.072);D_=norm((.932,.342,-.120));L_=norm(np.cross((0,0,1),D_));U3=norm(np.cross(D_,L_));CB=np.stack([D_,L_,U3],-1).astype(F)
def cb(P): return (P-S0)@CB
def cw(x,y,z): return S0+CB@V(x,y,z)
HS=1.12;GP_=V(.078,0,.026)*F(HS)
GC=cw(-.315,0,-.088);GY=norm(U3*.93+D_*.30);HR=hand_frame(D_*.75+L_*.60,GY,L_);WR=GC-HR@GP_
LY=norm(D_*.95+L_*.32);HL=hand_frame(-L_+D_*.3,LY,U3);LC=cw(-.225,0,-.022);WL=LC-HL@GP_
EL=ik(SL,WL,.290,.272,(-.95,.75,-.35));ER=ik(SR,WR,.295,.275,(-.75,-1,.35))
# ---------- Kopf: langer, schmaler Schaedel ----------
HO=(.038,0,1.751);KS=.0116;KD=V(.88,.90,1.03);KO,KU=.97,1.25          # Augen tief: oben gestreckt, Gesicht gestaucht
def breite(z): return 1+F(.10)*sstep(2.5,-1.5,z)+F(.34)*sstep(-5.0,-12.,z)-F(.05)*sstep(2.,6.,z)
def kopfcm(P):
    p=((P-V(*HO))/F(KS)/KD).astype(F);z=p[:,2];p[:,2]=np.where(z>0,z*F(KO)+F(KU-KO)*F(.7)*(1-np.exp(-np.maximum(z,0)/F(.7))),z*F(KU));p[:,1]*=breite(p[:,2]);return p
_zt=np.linspace(-14,18,1601);_zl=kopfcm(np.stack([_zt*0+HO[0],_zt*0,_zt*KS+HO[2]],-1).astype(F))[:,2]
def ausk(p): z=np.interp(p[:,2],_zl,_zt);return (np.stack([p[:,0]*KD[0],p[:,1]/breite(p[:,2])*KD[1],z],-1)*F(KS)+V(*HO)).astype(F)
def _oben(p):
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=ell(p,(-2.9,0,3.0),(8.7,6.85,7.4));d=smin(d,ell(p,(3.3,0,4.3),(5.2,4.9,5.5)),2.6);d=smin(d,ell(p,(.3,0,3.4),(7.6,5.9,7.0)),1.0)
    d=smax(d,-ell(q,(3.0,8.3,1.9),(3.8,2.9,4.1)),1.3)
    d=smin(d,ell(p,(4.7,0,-3.1),(4.2,3.4,3.8)),1.3)
    d=smin(d,ell(q,(-.2,3.4,-2.4),(4.2,2.2,2.4)),1.2);d=smin(d,ell(p,(-4.2,0,-2.4),(4.2,4.2,2.4)),1.5)
    d=smin(d,ell(q,(5.5,3.4,-.6),(2.5,2.4,2.6)),1.2)
    d=smin(d,tube(q,[(8.85,.45,.05),(8.45,2.2,1.00),(7.2,4.1,1.95),(5.9,5.1,1.0),(5.5,5.2,-.7)],[.70,.80,.75,.66,.62],.8),1.2)
    d=smin(d,tube(q,[(7.6,2.9,-2.3),(6.8,4.7,-2.4),(4.6,6.2,-2.2),(1.0,6.6,-1.6),(-1.6,6.1,-1.2)],[.78,.84,.62,.52,.60],.7),1.1)
    d=smin(d,tube(p,[(8.4,0,1.9),(8.65,0,.6),(9.15,0,-.5)],[.95,.80,.50],.4),.6);d=smin(d,ell(q,(-2.4,5.5,-3.2),(1.3,1.1,2.0)),.9)
    d=smax(d,-ell(q,(9.3,3.0,.20),(4.6,2.25,1.45),rot(0,0,12)@rot(25,0,0)),.30);d=smax(d,-ell(q,(6.0,2.7,-.0),(2.6,1.3,1.2)),.6);d=smax(d,-ell(q,(8.0,5.2,-.0),(2.75,3.5,1.75)),.45)
    d=smax(d,-U(ell(q,(9.4,.68,-2.6),(3.4,.66,1.55),rot(-13,0,0)),ell(p,(9.7,0,-1.45),(3.2,.45,1.15))),.28);d=smin(d,tube(p,[(6.9,0,-1.4),(7.6,0,-3.4)],[.14,.24],.2),.25)
    return smax(d,-ell(q,(5.9,5.2,-4.9),(2.9,1.75,1.75)),.7)
ZX,ZR,ZQ=3.65,5.50,.57
def _zahn(p,u,weg):
    r=np.random.default_rng(17+u);o=[]
    for s in(-1,1):
        for k in range(7):
            l=r.uniform(.88,1.10);nk=r.normal(0,4)
            if (s,k) in weg: continue
            a=(k+.5)*(.235 if u==0 else .225);R=ZR if u==0 else ZR-.35;tx=ZX+R*np.cos(a);sk=1.15*(1-np.cos(a))**.9;ty=s*R*ZQ*np.sin(a);w=(.68,.58,.58,.60,.70,.72,.68)[k]*(1 if u==0 else .92);h=(1.0,.92,1.05,.90,.84,.80,.78)[k]*l*(.90 if u==0 else .66)
            q=(p-V(tx,ty,(-5.62-h-sk) if u==0 else (-7.15-h-sk)))@rot(nk,0,np.degrees(np.arctan2(ty/ZQ**2,tx-ZX)));q=q.astype(F);v=np.abs(q)-V(w*.46,w*.45-.06,max(h-.26,.05)).astype(F)
            o.append(np.sqrt((np.maximum(v,0)**2).sum(1))+np.minimum(v.max(1),0)-F(.24))
    return SU(.03,*o)
def _bogen(p,z0):
    a=np.arctan2(p[:,1]/F(ZQ),p[:,0]-F(ZX));r=np.sqrt((p[:,0]-F(ZX))**2+(p[:,1]/F(ZQ))**2);w=F(.16)*np.cos(a*2*np.pi/.235+np.pi);d=np.sqrt(np.maximum(np.abs(r-F(ZR)+F(.55))-F(.55)-w,0)**2+np.maximum(np.abs(p[:,2]-F(z0)+F(1.15)*np.maximum(1-np.cos(a),0)**F(.9))-F(.55),0)**2)-F(.42);return np.maximum(d*F(.75),F(ZX-1.2)-p[:,0])
def rohkopf(p): return smin(_oben(p),_bogen(p,-4.90),.5)
def _unterkiefer(p):
    q=p.copy();q[:,1]=np.abs(q[:,1])
    d=tube(q,[(-.1,5.8,-2.2),(.9,5.2,-5.0),(2.4,4.6,-7.2),(4.6,3.7,-8.8),(7.0,2.5,-10.0),(8.2,1.4,-10.5),(8.3,0,-10.5)],[.72,.95,1.1,1.1,1.15,1.25,1.25],.9)
    d=smin(d,tube(q,[(2.9,4.7,-2.6),(4.3,4.45,-5.2),(5.2,3.7,-8.0)],[.8,1.45,1.35],.6),1.0);d=smin(d,ell(q,(1.3,5.45,-5.9),(2.3,.75,3.1),rot(0,-14,0)),.7);d=smin(d,tube(q,[(2.0,5.3,-6.2),(3.6,4.75,-7.0),(5.4,3.75,-7.9),(7.0,2.5,-8.5)],[1.0,1.05,1.0,.9],.6),1.0);d=smin(d,_bogen(p,-8.75),.9);d=smin(d,ell(q,(8.6,1.5,-11.1),(1.05,1.3,1.25)),.7)
    d=smax(d,-ell(q,(9.9,0,-9.5),(.9,2.0,.35)),.4);x,y,z=p.T                                             # gebrochen: Spalt im rechten Kieferast, ein Stueck fehlt
    br=np.abs(z+F(6.4)+F(.55)*(x-1.)+F(.35)*noise(p,1.1,4))-F(.16);d=smax(d,-np.maximum(np.maximum(br,y+F(3.0)),x-F(3.4)),.10);return smax(d,-(ell(p,(-.9,-6.3,-6.3),(1.5,1.7,1.0))+F(.25)*noise(p,1.8,6)),.12)
def _rauh(p,d): return (d+F(.08)*fbm(p,1.3,3,2)+F(.03)*noise(p,5.,6))*F(KS)*F(.70)
def naht(p,pts,w): return tube(np.stack([p[:,0]+F(.30)*noise(p,1.3,6)+F(.12)*noise(p,3.4,8),p[:,1]+F(.30)*noise(p,1.3,7)+F(.12)*noise(p,3.4,9),p[:,2]+F(.20)*noise(p,1.7,10)],-1).astype(F),pts,w)
@sdf('rachen','under','head',(-.04,-.055,1.63),(.13,.055,1.80),.0016)
def _(P): p=kopfcm(P);q=p.copy();q[:,1]=np.abs(q[:,1]);return U(ell(p,(2.2,0,-6.0),(4.2,3.9,3.4)),np.maximum(ell(q,(6.2,2.7,-.0),(2.5,2.3,1.5)),_oben(p)-F(.16)))*F(KS)*F(.70)
@sdf('schaedel','altknochen','head',(-.13,-.095,1.64),(.15,.095,1.915),.00085)
def _(P):
    p=kopfcm(P);d=rohkopf(p);z=p[:,2]
    e=U(naht(p,[(8.2,.1,2.6),(8.4,0,4.4),(8,.1,6.4),(4.5,-.1,9.0),(0,.2,10.2),(-5,0,9.4),(-10,0,5)],[.075]*7),naht(p,[(1.4,0,10.0),(1.2,3.6,8.4),(2.6,6.2,5.0)],[.07]*3),naht(p,[(1.4,0,10.0),(1.2,-3.6,8.4),(2.6,-6.2,5.0)],[.07]*3))
    b=U(naht(p,[(1.5,5.0,8.3),(-.2,6.0,6.2),(-1.2,6.3,4.6)],[.05,.13,.10]),naht(p,[(-.2,6.2,6.0),(-3.4,6.0,5.2),(-6.0,5.0,5.8)],[.12,.08,.03]),naht(p,[(-1.2,6.3,4.6),(.6,6.2,2.6),(1.6,6.0,1.6)],[.10,.07,.03]),naht(p,[(-6,-4.4,7),(-7.6,-3,5),(-9.6,-1.4,3),(-10.6,1.2,2.2)],[.05,.12,.10,.04]),naht(p,[(-9.6,-1.4,3),(-9.4,-3.4,.6)],[.09,.03]))
    d=np.where(z>-1,smax(d,-np.maximum(U(e,b),-(d+F(.42))),.09),d);d=smin(d,_zahn(p,0,{(-1,3),(1,5),(1,1)}),.06);return _rauh(p,d)
@sdf('kiefer','altknochen','jaw',(-.05,-.09,1.62),(.15,.09,1.775),.00085)
def _(P):
    """haengt nach dem Bruch schief: rechts tiefer und verschoben, Riss durchs Kinn"""
    p=kopfcm(P);g=sstep(-2.,-6.,p[:,2]);p=p.copy();y=p[:,1].copy();p[:,2]-=g*(F(.95)+F(.045)*y);p[:,1]+=g*F(.16);d=smin(_unterkiefer(p),_zahn(p,1,{(-1,0),(-1,2),(1,3)}),.06)
    k=naht(p,[(9.8,.9,-7.6),(9.8,1.3,-9.0),(9.5,.8,-10.2),(9.0,1.3,-11.6)],[.16,.11,.09,.05]);return _rauh(p,smax(d,-k,.06))
def auf_kopf(D):
    D=norm(D);C=V(-1.5,0,3.6);t=np.full(len(D),16.,F)
    for _ in range(40): t=t-np.clip(rohkopf((C+D*t[:,None]).astype(F)),-.5,1.)*F(.8)
    p=C+D*t[:,None];return ausk(p),D
@part('haar','haar','head')
def _():
    """Wenige lange, tote Straehnen vom Hinterkopf und den Schlaefen"""
    r=np.random.default_rng(5);o=[];n=28
    for i in range(n):
        s=1 if i%2 else -1;a=np.radians(r.uniform(82,178));e=np.radians(r.uniform(8,58));p,d=auf_kopf(np.array([[np.cos(a)*np.cos(e),s*np.sin(a)*np.cos(e),np.sin(e)]],F));p,d=p[0]-d[0]*.003,d[0]
        L=r.uniform(.13,.34)*(1 if i%3 else .55);t=np.linspace(0,1,30);aus=V(d[0]*.5-.35,d[1]*.8,0);ph=r.uniform(0,6.28);w=r.uniform(.010,.026)
        X=np.stack([p[0]+aus[0]*(.045*np.sqrt(t)+.10*t*L/.3*r.uniform(.3,1))+w*np.sin(t*5+ph)*t,p[1]+aus[1]*(.030*np.sqrt(t)+.05*t*r.uniform(.2,1))+w*np.cos(t*4.3+ph*2)*t,p[2]+.012*np.sin(np.pi*np.minimum(t*3,1))-L*t**1.25],-1)
        for z in range(r.integers(1,3)): o.append(sweep(X+(r.normal(0,.0028,3)*np.linspace(0,1,30)[:,None]*2),[.0007,.0009,.0007,.0002],.004,5))
    for i,(az,el_,L,sy,w) in enumerate(((168,30,.42,.09,.034),(-162,22,.47,-.14,.040),(152,14,.36,.17,.030),(-176,40,.50,.01,.044))):
        a=np.radians(az);e=np.radians(el_);p,d=auf_kopf(np.array([[np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]],F));p,d=p[0]-d[0]*.003,d[0];t=np.linspace(0,1,44);ph=i*1.7
        for z in range(2):
            j=r.normal(0,.010,3);X=np.stack([p[0]-.030*np.sqrt(t)-(.13+.05*z)*t**1.5+w*np.sin(t*7+ph+z*.3)*t+j[0]*t,p[1]+sy*t**1.2+w*np.cos(t*6+ph+z*.4)*t+j[1]*t,p[2]+.014*np.sin(np.pi*np.minimum(t*3,1))-L*(1-.10*z)*(.80*t**1.15)+.018*np.sin(t*8+ph)*t+j[2]*t],-1);o.append(sweep(X,[.0009,.0012,.0010,.0003],.004,5))
    return join(o)
NK=[(-.052+.075*(k/7)**1.25,0,1.500+k*.0265) for k in range(8)]
@sdf('hals','altknochen','neck',(-.17,-.09,1.45),(.09,.09,1.72),.0013)
def _(P):
    o=[]
    for k,c in enumerate(NK):
        M=rot(0,24-k*2,0);q=((P-V(*c))@M).astype(F);r=.0290-.0009*k;m=q.copy();m[:,1]=np.abs(m[:,1])
        a=np.maximum(np.sqrt(q[:,0]**2+(q[:,1]*F(.84))**2)-F(r)+F(.0022)*np.cos(q[:,2]*F(200)),np.abs(q[:,2])-F(.0112))-F(.0020)
        b=smin(tube(m,[(-.010,.018,.0),(-.016,.042,-.004),(-.014,.060-.001*k,-.014)],[.0100,.0080,.0072],.006),tube(m,[(-.020,.014,0),(-.050,.006,-.008),(-.073,.007,-.024)],[.010,.0080,.0075],.006),.010);o.append(smin(a,b,.008))
    return U(*o)*F(.95)+rau(P)
@sdf('bandscheiben','under','neck',(-.09,-.04,1.46),(.07,.04,1.72),.0018)
def _(P): return tube(P,NK,[.0215-.0008*k for k in range(8)],.01)
# ---------- Rumpf: offener Brustkorb ----------
def rippenlinie(k):
    z=1.436-.0290*k;s=(.60,.80,.92,.99,1.,.98,.93,.84,.70)[k];f=(.80,.90,.97,1.,1.,1.,.98,.90,.74)[k];zs=1.432-.0235*k
    p=[(-.082,.016,z+.032),(-.108,.055*s,z+.032),(-.082,.108*s,z+.020),(-.010,.138*s,z+.002),(.058*f,.118*s,z-.016),(.098*f,.078*s,z-.027)]
    p+=[(.116,.040,(z-.022+zs)/2),(.120,.014,zs)] if k<6 else [(.110,.050,1.262-.021*(k-6)),(.117,.024,1.292-.012*(k-6))] if k<8 else [(.088*f,.060*s,z-.026)]
    a=np.array(p);t=np.r_[0,np.cumsum(ln(np.diff(a,axis=0)))];u=np.linspace(0,t[-1],22);return CubicSpline(t,a)(u)
RIP=[rippenlinie(k) for k in range(9)]
@sdf('rippen','altknochen','chest',(-.14,-.165,1.14),(.145,.165,1.50),.0012)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);w=P+F(.0035)*np.stack([noise(P,11,1),noise(P,11,2),noise(P,11,3)],-1);q=np.stack([w[:,0],np.abs(w[:,1]),w[:,2]],-1).astype(F);Q=q*V(1,1,.74);d=None
    for k,p in enumerate(RIP):
        r=np.interp(np.arange(22),[0,4,10,16,21],[.0078,.0074,.0072,.0080,.0072])*(1.12 if k<6 else 1.);e=tube(Q,p*np.array([1,1,.74]),r);d=e if d is None else smin(d,e,.0035)
    br=box(P,(.121,0,1.372),(.0075,.018,.070),.0065,rot(0,-4,0));br=smin(br,box(P,(.112,0,1.452),(.009,.030,.020),.008,rot(0,-12,0)),.014);br=smin(br,ell(P,(.120,0,1.292),(.006,.009,.024)),.010);d=smin(d,br,.010)
    return d*F(.85)+rau(P)+risse(P*V(1,1,.4),16,31)
@sdf('schulterbein','altknochen','chest',(-.14,-.23,1.33),(.13,.23,1.51),.0016)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);kl=tube(q,[(.110,.022,1.462),(.098,.07,1.478),(.052,.125,1.492),(.010,.172,1.488)],[.0125,.0090,.0085,.0125],.008)
    bl=smax(ell(q,(-.095,.105,1.41),(.010,.048,.075),rot(0,12,-22)),-ell(q,(-.088,.10,1.42),(.006,.03,.05)),.006);sp=tube(q,[(-.112,.06,1.455),(-.080,.13,1.482),(-.010,.180,1.488)],[.007,.009,.013],.008);return U(kl,smin(bl,sp,.012))*F(.9)+rau(P,4)
@sdf('wirbel','altknochen','spine',(-.20,-.085,1.00),(.02,.085,1.50),.0014)
def _(P): return U(*[vertebra(P,(np.interp(z,[1.0,1.14,1.3,1.5],[-.050,-.046,-.078,-.055]),0,z),rot(0,np.interp(z,[1.0,1.2,1.5],[-8,4,-14]),0),1.62-.030*k) for k,z in enumerate(np.arange(1.030,1.49,.0400))])*F(.9)+rau(P,2)
@sdf('becken','altknochen','hips',(-.13,-.17,.89),(.13,.17,1.10),.0018)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=ell(q,(-.005,.085,.998),(.085,.055,.066),rot(18,0,20));d=np.maximum(np.abs(d+F(.006))-F(.006),-(P[:,2]-F(.95)-F(.3)*np.abs(q[:,0])));d=np.maximum(d,-(q[:,1]-F(.045)));return smin(d,tube(q,[(-.07,0,1.02),(-.05,.05,1.0),(0,.088,.965),(.055,.05,.945),(.07,0,.935)],[.022,.018,.024,.012,.012]),.012)+F(.0012)*noise(P,40)
# ---------- Riemen vorn, Guertel ----------
RN=norm((0,.77,.64));RK=float(RN@V(0,.055,1.315))
@sdf('brustriemen','altleder','chest',(-.15,-.18,1.08),(.17,.18,1.50),.0013)
def _(P):
    t=P@RN-F(RK);d=torso(P,.018)+F(.0015)*noise(P,16);r=slab(np.abs(t)-F(.0275)-F(.0015)*noise(P,20,4),d,.0036,.0018);na=F(.0012)*sstep(.0030,.0005,np.abs(np.abs(t)-F(.0215)))*(np.sin(P[:,2]*900+P[:,0]*400)>-.3)
    return np.maximum(r+na+F(.0010)*fbm(P,55,4),np.maximum(-P[:,0]-F(.085),1.115-P[:,2]))
def vorn(y,z,o): a=np.interp(z,ZT,AT)+o;b=np.interp(z,ZT,BT)+o;x=a*np.sqrt(max(1-(y/b)**2,.05));return V(x,y,z),norm(V(x/a**2,y/b**2,0))
BP,BN=vorn(.106,(RK-RN[1]*.106)/RN[2],.024);BRm=basis(BN,(0,.64,-.77))
def schnalle(q,w,h,r=.0048):
    x,y,z=q.T;f=np.sqrt(np.maximum(np.abs(x)-F(w-.008),0)**2+np.maximum(np.abs(y)-F(h-.008),0)**2)-F(.008)+np.minimum(np.maximum(np.abs(x)-F(w-.008),np.abs(y)-F(h-.008)),0)
    return np.minimum(np.sqrt(f**2+(z*1.1)**2)-F(r),tube(q,[(0,h,.002),(0,0,.0055),(0,-h,.004)],[.0036,.0033,.0028]))
@sdf('riemenschnalle','blech','chest',BP-.06,BP+.06,.0009)
def _(P): q=(P-BP)@BRm;return U(schnalle(q,.036,.030),slab(np.maximum(np.abs(q[:,1]-F(.052))-F(.0065),np.abs(q[:,0])-F(.0315)),q[:,2]-F(.001),.0040,.0016))+F(.0005)*fbm(P,90,2)
@sdf('guertel','altleder','hips',(-.20,-.23,.98),(.21,.23,1.12),.0013)
def _(P):
    d=torso(P,.016)+F(.0018)*noise(P,14);z=P[:,2]-F(1.052)+F(.08)*P[:,0]-F(.03)*P[:,1];a=slab(np.abs(z)-F(.026),d,.0044,.002);b=slab(np.abs(z+F(.012)-F(.10)*P[:,1])-F(.0125),d-F(.0065),.0036,.0015)
    na=F(.0012)*sstep(.0030,.0005,np.abs(np.abs(z)-F(.0205)));return np.minimum(a+na,b)+F(.0011)*fbm(P,60,4)
GSO,GSN=vorn(.045,1.043,.028);GSR=basis(GSN)
@sdf('guertelschnalle','blech','hips',GSO-.06,GSO+.06,.0009)
def _(P): q=(P-GSO)@GSR;return schnalle(np.stack([q[:,1],q[:,0],q[:,2]],-1),.030,.032)+F(.0005)*fbm(P,90,2)
# ---------- Blattschuppen und Rock ----------
def blatt(w=.054,h=.096):
    vs=[(-w*.42,h/2),(-w/2,h*.10),(-w*.44,-h*.14),(-w*.24,-h*.36),(0,-h/2),(w*.24,-h*.36),(w*.44,-h*.14),(w/2,h*.10),(w*.42,h/2)]
    def fn(q):
        u,y,n=curved(q,.045);d2=poly(u,y,vs);n=n-F(.0055)*(1-np.minimum(np.abs(u)/(w/2),1))+F(.10)*np.maximum(-y/h,0)**2*F(.02);a=slab(d2+F(.0009)*noise(q,130,3),n,.0016,.0008);r=slab(np.maximum(np.abs(u)-F(.0013),np.abs(y+F(.006))-F(h*.40)),n-F(.0014),.0014,.0008);e=slab(np.abs(d2+F(.0020))-F(.0015),n-F(.0010),.0014,.0006);return smin(U(a,e),r,.001)
    return mesh(fn,(-w*.62,-h*.56,-.010),(w*.62,h*.56,.012),.0011*DETAIL)
ROCK=lambda P:torso(P,.004)
@part('blattschurz','blattstahl','skirtF')
def _():
    def k(p,r): a=np.degrees(np.arctan2(p[1]/.19,p[0]/.165));lim=.848+.045*np.sin(np.radians(a*3.1+20))+.030*np.sin(np.radians(a*7.7));return -118<a<128 and p[2]>lim and r.random()>.02
    return shingle(ROCK,np.arange(1.028,.83,-.036),blatt(),.0425,-5,k,seed=4,lift=.004)
def zipfel(s,seed,tief,fein=1.):
    """Fetzenrand: s = Lage am Saum in Metern, gibt Einrisstiefe"""
    r=np.random.default_rng(seed);out=np.zeros_like(s,F)
    for lam,am in((.125,.55),(.047,.28),(.019,.12*fein),(.0085,.05*fein)):
        n=int((s.max()-s.min())/lam)+4;k=np.cumsum(r.uniform(.45,1.55,n))*lam+s.min()-2*lam;h=r.uniform(.15,1.,n);out+=am*np.interp(s,np.sort(np.r_[k,k+r.uniform(.25,.75,n)*lam]),np.stack([h,h*0],1).ravel()[:2*n])
    return tief*out
def feldtuch(X,fe,thick):
    from scipy.ndimage import label
    from scipy.ndimage import binary_dilation
    l,_=label(fe>.0045);c=np.bincount(l.ravel());c[0]=0;k=binary_dilation(c[l]>.10*c.max(),iterations=int(14/DETAIL)+3);fe=np.where((fe>0)&~k,F(-.001),fe).astype(F)
    return _feldtuch(X,fe,thick)
def _feldtuch(X,fe,thick):
    """Tuch wie sheet, aber am Rand fe = 0 glatt geschnitten statt in Gitterstufen (Punkte: erst Vorder-, dann Rueckseite)"""
    nu,nv=X.shape[:2];I=np.arange(nu*nv).reshape(nu,nv);a,b,c,d=(x.ravel() for x in(I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]));T=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]);v=X.reshape(-1,3);g=fe.ravel();N=norm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1))).reshape(-1,3)
    p=(g>0)[T];n=p.sum(1);aus=[T[n==3]];neu=[]
    for m in(1,2):
        t=T[n==m];q=p[n==m];e=np.argmax(q if m==1 else ~q,1);k=np.arange(len(t));A,B,C=t[k,e],t[k,(e+1)%3],t[k,(e+2)%3];neu.append((m,A,B,C))
    E=np.concatenate([np.stack([x,y],1) for m,A,B,C in neu for x,y in((A,B),(A,C))]);S=np.sort(E,1);u,inv=np.unique(S,axis=0,return_inverse=True);inv=inv.ravel()+len(v);w=np.clip(g[u[:,0]]/(g[u[:,0]]-g[u[:,1]]),.03,.97)[:,None].astype(F);vv=np.concatenate([v,v[u[:,0]]*(1-w)+v[u[:,1]]*w]);NN=np.concatenate([N,norm(N[u[:,0]]*(1-w)+N[u[:,1]]*w)]);o=0
    for m,A,B,C in neu:
        L=len(A);ab=inv[o:o+L];ac=inv[o+L:o+2*L];o+=2*L
        aus+=[np.stack([A,ab,ac],1)] if m==1 else [np.stack([ab,B,C],1),np.stack([ab,C,ac],1)]
    f=np.concatenate(aus);z=np.unique(f);mp=np.zeros(len(vv),np.int64);mp[z]=np.arange(len(z));f=mp[f];vv,NN=vv[z],NN[z];h=len(vv);e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);key=np.sort(e,1);_,iv,ct=np.unique(key,axis=0,return_inverse=True,return_counts=True);r=e[ct[iv.ravel()]==1]
    return np.concatenate([vv+NN*F(thick/2),vv-NN*F(thick/2)]).astype(F),np.concatenate([f,f[:,::-1]+h,np.stack([r[:,1],r[:,0],r[:,0]+h],1),np.stack([r[:,1],r[:,0]+h,r[:,1]+h],1)]).astype(np.int32)
def faltenlinie(u,n,seed,stark=.35):
    """ungleich breite Falten: verzerrt u monoton"""
    r=np.random.default_rng(seed);k=np.r_[0,np.cumsum(r.uniform(1-stark*1.6,1+stark*1.6,n))];k/=k[-1];x=np.interp(u,k,np.arange(n+1));am=r.uniform(.45,1.2,n+1);return x,am[np.clip(np.floor(x).astype(int),0,n)].astype(F)
def pfalten(t): t=t-np.floor(t);return (np.sin(np.pi*t)**.9).astype(F)
def fallen(HU,X0,su,sv,pin,col,steps,seed,fuehr=.05,iters=9,sig=(9,8)):
    """Stoff rechnen: Ruhelaengen der Huelle HU mal su (quer) und sv (laengs); die grobe Form bleibt weich an der Huelle, die Falten sind frei"""
    from scipy.ndimage import gaussian_filter
    HU=HU.astype(F);p=X0.astype(F).copy();q=p.copy();w=(1-pin).astype(F)[...,None];C=[]
    for du,dv,k in((1,0,1.),(0,1,1.),(1,1,.25),(1,-1,.25),(2,0,.05),(0,2,.10)):
        A=(slice(0,HU.shape[0]-du),slice(max(0,-dv),HU.shape[1]-max(0,dv)));B=(slice(du,None),slice(max(0,dv),HU.shape[1]+min(0,dv)));D=HU[B]-HU[A];m=.5*(su[A]+su[B]);L=np.sqrt((D*D).sum(-1))*(m if dv==0 else sv if du==0 else np.sqrt(.5*(m**2+sv**2)));ax=0 if du else 1;st=2*max(du,dv if not du else 0)
        for o in range(st//2 if st>2 else 1):
            for par in(0,1):
                s_=slice(o+par*(st//2),None,st);i=(s_,slice(None)) if ax==0 else (slice(None),s_);C.append((A,B,i,L[i][...,None].astype(F),F(k)))
    g=V(0,0,-9.81)*F(1/3600*.35);form=p.shape
    for t in range(steps):
        v=(p-q)*F(.965);l=np.sqrt((v*v).sum(-1,keepdims=True));v*=np.minimum(1,.012/(l+1e-9));q=p.copy();d=HU-p;G=np.stack([gaussian_filter(d[...,i],sig,mode='nearest') for i in range(3)],-1);p=p+(v+g+G*F(fuehr))*w
        for it in range(iters):
            for A,B,i,L,k in C:
                a,b=p[A][i],p[B][i];d=b-a;l=np.sqrt((d*d).sum(-1,keepdims=True))+F(1e-9);wa,wb=w[A][i],w[B][i];c=np.where(wa+wb>0,k*(l-L)/(l*np.maximum(wa+wb,F(1e-6))),0)*d;a+=c*wa;b-=c*wb
            if it%4==3 or it==iters-1:
                P=p.reshape(-1,3);e=col(P);m=np.nonzero((e<0)&(w.ravel()>0))[0]
                if len(m): P[m]-=grad(col,P[m],.006)*np.maximum(e[m],-.02)[:,None]
    return p.reshape(form)
def merken(name,fn,*dep):
    h=hashlib.md5((''.join(inspect.getsource(f) for f in dep)+repr((UR.tolist(),SL,SR,EL,ER,ZT,AT,BT))).encode()).hexdigest()[:10];f=os.path.expanduser(f'~/un/cache/RibArcher_{name}_{h}.npy')
    if not os.path.exists(f): t=time.time();X=fn();np.save(f+'.tmp.npy',X);os.replace(f+'.tmp.npy',f);print('  Tuch gerechnet',name,round(time.time()-t),'s',flush=True)
    return np.load(f)
def fein(X,nu,nv):
    from scipy.ndimage import map_coordinates
    a,b=np.meshgrid(np.linspace(0,X.shape[0]-1,nu),np.linspace(0,X.shape[1]-1,nv),indexing='ij');return np.stack([map_coordinates(X[...,i],[a,b],order=3,mode='nearest') for i in range(3)],-1).astype(F)
def nrm(X): return norm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1)))
def beine(P): return U(cap(P,HIPL,KNL,.050,.045),cap(P,KNL,ANL,.050,.050),cap(P,HIPR,KNR,.050,.045),cap(P,KNR,ANR,.050,.050))
def rockkoerper(P): return smin(np.maximum(torso(P,.006),.90-P[:,2]),beine(P),.03)
def _rock(a0,a1,o,L0,seed,nf):
    nu,nv=int(abs(a1-a0)*.62),62;u,v=g2(nu,nv);hem=np.interp(u,np.linspace(0,1,len(L0)),L0);z=1.062-(1.062-hem)*v;a=np.radians(a0+(a1-a0)*u);A=np.interp(z,ZT,AT)+o;B=np.interp(z,ZT,BT)+o;D=np.stack([np.cos(a),np.sin(a),0*a],-1);HU=np.stack([A*np.cos(a),B*np.sin(a),z],-1)
    x,am=faltenlinie(u,nf,seed);f=(pfalten(x)*am-.45)*.030*np.clip(v*1.8,0,1)**.7;q=np.stack([u*5,v*2,u*0],-1).astype(F);f=f+.012*noise(q,1.5,seed)*v;return fallen(HU,HU+D*f[...,None],1.02+.24*v,1.0,(v<.04)*1.,baked(rockkoerper,(-.4,-.4,.15),(.4,.4,1.2),.008),130,seed,.035,sig=(6,8))
def tuch(name,a0,a1,o,L0,seed,tief,nf):
    from scipy.ndimage import gaussian_filter
    nu,nv=int(abs(a1-a0)*3.4/DETAIL**.8),int(520/DETAIL**.8);u,v=g2(nu,nv);hem=np.interp(u,np.linspace(0,1,len(L0)),L0);z=1.062-(1.062-hem)*v;a=np.radians(a0+(a1-a0)*u);A=np.interp(z,ZT,AT)+o;B=np.interp(z,ZT,BT)+o;D=np.stack([np.cos(a),np.sin(a),0*a],-1);X=np.stack([A*np.cos(a),B*np.sin(a),z],-1).astype(F)
    x,am=faltenlinie(u,nf,seed);f=(pfalten(x+.25*noise(np.stack([u*5,v*2,u*0],-1).astype(F),1.,seed))*am-.45)*.022*np.clip(v*1.6,0,1);hh=falten_rock();C,w=ansichten(X,D);w[0]*=1.5;h=sum(k*lesen(hh,c) for k,c in zip(w[:2],C))/(w[0]+w[1]+w[2]);X=X+D*(f*(.35+.65*(D[...,0]<-.2))+(F(.0055)+F(.004)*v)*gaussian_filter(h,.8)*sstep(.25,.5,v)-.006*sstep(.5,.2,v))[...,None]
    X=X+D*(F(.0010)*fbm(X*V(1,1,.45),50,3,seed))[...,None];X=X.astype(F)
    W=abs(a1-a0)/57.3*.21;s=u*W;q=np.stack([s,(1-v)*.22,s*0],-1).astype(F);fe=(1-v)*(1.062-hem)-zipfel(s,seed,tief);fe=np.minimum(fe,(.40-fbm(q*V(1,.6,1),24,3,seed+4)+.5*np.clip(.45-v,0,1))*.05);r=.014*np.abs(noise(q*V(0,4,0),30,seed));return feldtuch(X,np.minimum(fe,np.minimum(s-r,W-s-.8*r)-.001),.0030)
@part('unterrock','leinen','skirtB')
def _(): return tuch('unterrock',96,266,-.032,[.25,.30,.21,.29,.23,.31,.26],27,.24,10)
_FR=None
def falten_rock():
    """Relief der Roecke: Helligkeit unterhalb der Schuppen, ohne Hintergrund"""
    global _FR
    if _FR is None:
        from scipy.ndimage import gaussian_filter as G,binary_erosion
        _,_,L,A=blatt_();m=np.abs(A-V(112,112,112)).max(-1)>14;m[:500]=False;m=binary_erosion(m,iterations=2).astype(F);n=lambda s:G(L*m,s)/np.maximum(G(m,s),.02);h=(n((12.,2.6))-n(18.))*G(m,2.);_FR=(np.tanh(h/h[m>0].std()/2)*2).astype(F)
    return _FR
@part('rockleinen','leinen','skirtF')
def _(): return tuch('leinen',-172,16,-.002,[.40,.46,.50,.50,.30,.34],11,.24,9)
@part('rockpurpur','purpur','skirtF')
def _(): return tuch('rock',4,190,.008,[.40,.36,.40,.34,.36,.38],23,.20,9)
# ---------- Umhang: aus den gemessenen Umrissen der drei Ansichten ----------
UR=np.array([
 [(.128,-.012,1.515),(.094,-.054,1.545),(.010,-.074,1.578),(-.080,-.062,1.592),(-.112,0,1.596),(-.080,.062,1.592),(.010,.076,1.578),(.094,.054,1.545),(.128,.012,1.515)],
 [(.136,-.020,1.500),(.120,-.105,1.512),(.012,-.172,1.540),(-.135,-.125,1.550),(-.178,0,1.545),(-.135,.128,1.550),(.008,.180,1.540),(.118,.100,1.512),(.136,.020,1.500)],
 [(.137,-.045,1.462),(.128,-.165,1.430),(.010,-.248,1.440),(-.155,-.200,1.430),(-.212,0,1.415),(-.155,.188,1.430),(-.005,.238,1.440),(.110,.140,1.425),(.134,.050,1.452)],
 [(.135,-.120,1.390),(.090,-.250,1.310),(-.005,-.330,1.290),(-.145,-.275,1.265),(-.218,0,1.245),(-.150,.222,1.265),(-.055,.272,1.285),(.045,.262,1.290),(.092,.172,1.340)],
 [(.055,-.350,1.225),(.000,-.392,1.160),(-.065,-.392,1.120),(-.172,-.300,1.085),(-.210,0,1.055),(-.172,.208,1.085),(-.110,.262,1.120),(-.060,.288,1.145),(-.025,.282,1.190)],
 [(.020,-.325,.840),(-.020,-.362,.820),(-.090,-.356,.800),(-.180,-.268,.780),(-.226,0,.760),(-.185,.192,.780),(-.120,.256,.800),(-.075,.282,.820),(-.035,.268,.840)],
 [(.005,-.290,.355),(-.025,-.322,.335),(-.090,-.318,.300),(-.165,-.235,.245),(-.196,0,.165),(-.168,.180,.235),(-.118,.242,.285),(-.075,.266,.320),(-.040,.254,.350)]])
UV=[0,.075,.17,.32,.50,.74,1.]
def huelle(u,v):
    A=np.stack([CubicSpline(np.linspace(0,1,9),UR[k],axis=0)(u) for k in range(7)],0);return PchipInterpolator(UV,A,axis=0)(v).transpose(1,0,2)
def koerper(P):
    q=P*V(1,1,1);d=np.maximum(torso(P,.016),.95-P[:,2]);d=smin(d,np.maximum(torso(P,.034),P[:,2]-1.09),.03)
    for S,E,W in((SL,EL,WL),(SR,ER,WR)): d=smin(d,U(cap(P,(-.02,S[1]*.3,1.515),V(*S)+V(0,0,.012),.044,.042),cap(P,S,E,.038,.036),cap(P,E,lerp(V(*E),V(*W),.35),.040,.050 if S[1]>0 else .036)),.03)
    return smin(d,cap(P,(-.06,0,1.50),(-.045,0,1.62),.055,.045),.03)
NG=(170,118)
def _umhang():
    """grosse Zuege von der Fibel um die Schultern, unten schwere senkrechte Falten; danach faellt der Stoff frei"""
    u=np.linspace(0,1,NG[0]);v=np.linspace(0,1,NG[1])**1.12;HU=huelle(u,v);U_,W=np.meshgrid(u,v,indexing='ij');n=nrm(HU);n=n*np.sign(-n[NG[0]//2,NG[1]//2,0]);q=np.stack([U_*4,W*2.2,U_*0],-1).astype(F)
    e=np.sqrt((.5-np.sqrt((U_-.5)**2+.0012))**2+.0004);st=(W-.035+.07*noise(q,1.0,4)*sstep(.02,.2,e))/(e*1.35+.055);x,am=faltenlinie(np.clip(st/1.25,0,1),6,6,.45);am=am*(.7+.7*noise(q,1.1,10));oben=sstep(1.25,.8,st)*sstep(0,.05,W)*sstep(.60,.34,W)
    f1=(pfalten(x+.45*noise(q,.8,5))*am-.35)*(.012+.024*sstep(.02,.22,e));x2,a2=faltenlinie(np.clip(U_+.03*noise(q*V(.6,1,1),1.2,7)*W,0,1),13,8,.45);unten=sstep(.28,.60,W);f2=(pfalten(x2)*a2-.5)*(.012+.030*W);f=f1*oben+f2*unten*(1-oben*.8)+.010*noise(q,1.7,12)*sstep(.05,.3,W)
    su=1.03+.16*sstep(.05,.25,W)+.12*sstep(.3,.9,W);rand=(W<.02)|((np.minimum(U_,1-U_)<.012)&(W<.10));return fallen(HU,HU+n*f[...,None],su,1.05,rand*1.,baked(koerper,(-.45,-.5,.1),(.45,.5,1.75),.008),150,3)
BPX=466.;_BL=None
def blatt_():
    """aus dem gemalten Blatt: Faltenrelief (geglaettete Helligkeit im Tuch) und Abstand zum Tuchrand in m, je Ansicht"""
    global _BL
    if _BL is None:
        from PIL import Image,ImageDraw
        from scipy.ndimage import gaussian_filter as G,binary_opening,binary_closing,binary_fill_holes,distance_transform_edt as E,label
        A=np.asarray(Image.open(os.path.expanduser('~/un/blatt/RibArcher.png')).convert('RGB')).astype(F);r,g,b=(A[...,i] for i in range(3));L=A.mean(-1);s=lambda x:G(x,1.);P=(np.minimum(s(r)-s(g),s(b)-s(g))>4.5)&(s(L)<125);P=binary_opening(P);lab,_=label(P);c=np.bincount(lab.ravel());c[0]=0;P=c[lab]>250
        Q=P.copy();fern=np.abs(A-V(112,112,112)).max(-1)>16;fern=binary_opening(fern,iterations=2)
        k=Image.new('L',(A.shape[1],A.shape[0]));ImageDraw.Draw(k).polygon([(1078,340),(1130,372),(1052,430),(1026,388)],fill=1);Q[:,968:1340]|=np.asarray(k)[:,968:1340]>0
        yy,xx=np.mgrid[:A.shape[0],:A.shape[1]];Q|=fern&(xx>968)&(xx<1300)&(yy<345)&(yy>158);Q[158:300,690:880]=binary_fill_holes(binary_closing(Q[158:300,690:880],iterations=4));Q=binary_opening(Q,iterations=1);l2,_=label(Q);c=np.bincount(l2.ravel());c[0]=0;Q=c[l2]>1500;Q[150:320,60:350]=binary_fill_holes(binary_closing(Q[150:320,60:350],iterations=3))
        Q[:,660:744]&=(yy<330)[:,660:744];ab=lambda M:(E(M)-E(~M)).astype(F)/F(BPX);M=G(P.astype(F),1.2)*P;n=lambda sg:G(L*P,sg)/np.maximum(G(P.astype(F),sg),.02)
        un=sstep(330,430,yy.astype(F));h1=n((2.6,2.6))-n(20.);h2=n((13.,3.0))-n((26.,20.));h=(h1/h1[P].std()*(1-un)+h2/h2[P].std()*un)*G(P.astype(F),2.);h=h/h[P].std();_BL=(np.tanh(h/2.2)*F(2.2)).astype(F),G(ab(Q),.8),L,A
    return _BL
def ansichten(X,n):
    """Bildpunkte (Spalte, Zeile) und Gewichte: vorn, Seite, hinten"""
    x,y,z=X[...,0],X[...,1],X[...,2];ze=900-z*BPX;re=(y<0)*F(.05);w=[np.maximum(n[...,0],0)**2,np.abs(n[...,1])**2,np.maximum(-n[...,0],0)**2+F(1e-4)];return [(230+y*BPX,ze),(735-(x-re)*BPX,ze),(1100-y*BPX,ze)],w
def lesen(I,c,ord=1):
    from scipy.ndimage import map_coordinates
    return map_coordinates(I,[c[1],c[0]],order=ord,mode='nearest').astype(F)
def umhang(v1,o,seed=3,unten=0.):
    """Huelle aus den gemessenen Umrissen, Falten und Rand aus dem Blatt. Gibt auch das Randfeld"""
    from scipy.ndimage import gaussian_filter
    nu,nv=int(900/DETAIL**.85),int(960*v1/DETAIL**.85);u=np.linspace(0,1,nu);v=np.linspace(0,v1,nv);X=huelle(u,v).astype(F);U_,W=np.meshgrid(u,v,indexing='ij');n=nrm(X);n=n*np.sign(-n[nu//2,nv//2,0]);nn=norm(np.stack([gaussian_filter(n[...,i],nu/60) for i in range(3)],-1))
    hh,sd,_,_=blatt_();C,w=ansichten(X,nn);w[0]=w[0]*sstep(1.10,1.20,X[...,2]);s=w[0]+w[1]+w[2];h=sum(a*lesen(hh,c) for a,c in zip(w,C))/s;fe=sum(a*np.clip(lesen(sd,c),-.04,.04) for a,c in zip(w,C))/s
    q=np.stack([U_*4,W*2.2,U_*0],-1).astype(F);gross=.016*noise(q*V(3.2,.35,1),1.,12)*sstep(.35,.8,W)
    d=F(o)-F(unten)*sstep(.3,.9,W)+(F(.0068)+F(.0085)*W)*gaussian_filter(h,.8)*sstep(0,.03,W)*(1-F(.62)*sstep(.22,.5,W))+gross*F(.35)
    x_,am_=faltenlinie(np.clip(U_+.012*noise(q*V(.8,.7,1),1.3,17),0,1),17,21,.42);d=d+((pfalten(x_)*am_-.55)*(.022+.040*W)*sstep(.16,.45,W)).astype(F)
    return (X+nn*(d+F(.0010)*fbm(X*V(1,1,.6),60,3,seed))[...,None]).astype(F),U_,W,fe
BREITE=1.55
RISSE=[(.115,.66,.012,.085),(.205,.70,.010,.060),(.335,.60,.013,.095),(.415,.80,.010,.070),(.545,.62,.011,.075),(.60,.83,.012,.080),(.70,.58,.012,.100),(.81,.72,.011,.085),(.90,.55,.009,.070),(.27,.86,.010,.06)]
def fetzenfeld(U_,W,ende,tief,seed,risse=RISSE):
    s=U_*BREITE;w=W*1.36;q=np.stack([s,w*.30,s*0],-1).astype(F);fe=ende*1.36-w-zipfel(s,seed,tief);k=F(.007)*noise(np.stack([s,w*.6,s*0],-1).astype(F),55,seed+3)
    for u,v,b,l in risse: y=(w-v*1.36)/l;fe=np.minimum(fe,np.abs(s-u*BREITE-.012*np.sin(y*2.2+u*30))-b*np.maximum(1-y*y,-1.)-k)
    r=.012*np.abs(noise(q*V(0,4,0),24,seed+5))+.020*np.maximum(noise(q*V(0,4,0),7,seed+6),0);return np.minimum(fe,np.minimum(s-r,BREITE-s-r)-.001)
@part('umhang','purpur','capeA')
def _(): X,U_,W,fe=umhang(.95,-.008,3,.018);return feldtuch(X,fetzenfeld(U_,W,.96,.46,31),.0034)
@part('ueberwurf','purpur','capeA')
def _():
    """obere Lage: Rand, Risse und Falten wie gemalt"""
    X,U_,W,fe=umhang(1.02,.006);s=U_*BREITE;w_=W*1.36;z1=noise(np.stack([s*52,w_*13,s*0],-1).astype(F),1.,41);z2=noise(np.stack([s*120,w_*30,s*0],-1).astype(F),1.,43);fe=fe+F(.0045)-F(.016)*np.abs(z1)-F(.008)*np.abs(z2);fe=fe-sstep(.42,.75,W)*np.clip(zipfel(s,77,.17),0,.13);return feldtuch(X,np.minimum(fe+F(.002),np.minimum(np.minimum(s,BREITE-s),W*1.36+.002)-.001),.0034)
_AH=None
def aussen(y,z):
    """x der aeussersten Tuchflaeche hinten bei (y, z)"""
    global _AH
    if _AH is None:
        T=[]
        for v1,o in((1.,-.008),(.55,.006)): X=umhang(v1,o)[0];T.append(X[X[...,0]<-.05])
        T=np.concatenate(T);g=np.full((160,320),0.,F);a=((T[:,1]+.4)/.005).astype(int).clip(0,159);b=(T[:,2]/.005).astype(int).clip(0,319);np.minimum.at(g,(a,b),T[:,0]);_AH=g
    a,b=int((y+.4)/.005),int(z/.005);return float(_AH[a-3:a+4,b-3:b+4].min())
@sdf('fibel','blech','chest',(.10,-.06,1.43),(.19,.06,1.57),.0008)
def _(P):
    R=basis((1,0,.26));q=(P-V(.152,.004,1.500))@R;vs=coffin(.056,.082,.62,.60,.32);r,t=plate(q,vs,.012,.10,.0085,.006,.0006,.0006);x,y,z=q.T;s=slab(np.minimum(np.maximum(np.abs(x)-F(.0022),np.abs(y)-F(.024)),np.maximum(np.abs(y-F(.008))-F(.0020),np.abs(x)-F(.010))),z-F(.0075),.0040,.0014)
    return U(r,t-F(.0012),s)+F(.0004)*fbm(P,90,2)
# ---------- Koecher: kleiner Sarg ----------
QR=basis((-1,0,.05),(0,-.262,1));QO=V(min(aussen(-.10,z) for z in(1.25,1.35,1.45))-.020,-.098,1.352);QV=coffin(.166,.365,.60,.56,.27)
def qp(P): return (P-QO)@QR
QL,QH=QO-V(.10,.18,.27),QO+V(.10,.18,.34)
@sdf('koecher','sargholz','chest',QL,QH,.0013)
def _(P):
    q=qp(P);x,y,z=q.T;d=poly(x,y,QV);b=slab(d+F(.002),z,.028,.004);b=np.maximum(b,-np.maximum(np.maximum(d+F(.012),np.abs(z)-F(.022)),-(y+F(.10))));b=np.maximum(b,-np.maximum(np.maximum(np.abs(x)-F(.038),np.abs(z)-F(.022)),-(y-F(.12))))
    k=x/F(.034)+F(.5);fr=np.abs(k-np.round(k))*F(.034);b=np.maximum(b,-np.maximum(fr-F(.0011),F(.0275)-np.abs(z)));return b+F(.0016)*fbm(np.stack([x*9,y*.8,z*9],-1),13,3)
@sdf('koecherbeschlag','blech','chest',QL,QH,.0010)
def _(P):
    q=qp(P);x,y,z=q.T;d=poly(x,y,QV);r=slab(np.abs(d+F(.004))-F(.0068),np.abs(z)-F(.0275),.0048,.002);bn=[slab(np.maximum(np.abs(y-F(t))-F(h),F(c)-np.abs(x)),np.maximum(d-F(.002),np.abs(z)-F(.031)),.0040,.0015) for t,h,c in((-.128,.0135,0.),(.076,.0125,.052))]
    k=np.stack([x,y,np.abs(z)-F(.0350)],-1);rv=[ell(k,(a,b,0),(.0052,.0052,.0042)) for a,b in((-.040,-.128),(0,-.128),(.040,-.128),(-.070,.076),(.070,.076),(-.038,.166),(.038,.166))];return U(np.maximum(r,-(np.maximum(np.maximum(np.abs(x)-F(.038),np.abs(z)-F(.022)),-(y-F(.12))))),*bn,*rv)+F(.0006)*fbm(P,60,3,4)
def knochenbolzen(L,r,seed):
    def fn(q):
        d=tube(q,[(0,-L,0),(0,-L*.5,0),(0,-.012,0)],[r*.95,r*.78,r*1.0],.004)
        for s in(-1,1): d=smin(d,ell(q,(s*r*.80,0,r*.1),(r*.85,r*1.15,r*.95)),r*.6)
        d=smax(d,-tube(q,[(0,.004,r),(0,-L*.6,r*1.5)],r*.35),r*.4);return d*F(.9)+F(.0007)*fbm(q,80,3,seed)
    return mesh(fn,(-r*2.2,-L-.01,-r*2),(r*2.2,r*1.6,r*2),.0011*DETAIL)
QB=[(-.026,-.004,.262,-7,.0125),(.000,.006,.285,2,.0130),(.022,-.008,.300,5,.0115),(.034,.008,.262,13,.0125),(-.012,-.012,.232,-3,.0115)]
@part('bolzen','altknochen','chest')
def _(): return join([place(knochenbolzen(.24,r,i),QO+QR@V(x,y,z),QR@rot(0,20*i,-a)) for i,(x,z,y,a,r) in enumerate(QB)])
@part('bolzenholz','sargholz','chest')
def _(): return join([sweep([QO+QR@V(x+.012+.02*np.sin(np.radians(a)),y-.18,z),QO+QR@V(x+.010+.22*np.sin(np.radians(a)),y+.024,z)],[.0062,.0060],.003,12) for x,z,y,a,r in QB[1:4]])
@part('rueckenriemen','altleder','chest')
def _():
    def bahn(pts,w=.0225):
        p=resample(pts,.004*DETAIL);p[:,0]=gaussian_filter1d(np.array([aussen(y,z) for _,y,z in p]),4)-.0065;e=(len(p)-1-np.arange(len(p)))*.004*DETAIL;p[:,0]+=.060*sstep(.050,.0,e);t=norm(np.gradient(p,axis=0));n=np.tile(V(-1,0,.03),(len(p),1));s=norm(np.cross(n,t));k=np.linspace(-1,1,24);X=p[:,None]+s[:,None]*(k*w)[None,:,None]+n[:,None]*(.0016*(1-k**6)-.0016*np.exp(-((np.abs(k)-.80)/.05)**2))[None,:,None];return sheet(X.astype(F),None,.0060)
    return join([bahn([(0,-.030,1.250),(0,.055,1.165),(0,.125,1.095),(0,.185,1.045),(0,.238,1.005)]),bahn([(0,-.130,1.46),(0,-.175,1.505),(0,-.195,1.525)],.0205)])
@sdf('rueckenschnalle','blech','chest',V(aussen(.052,1.168)-.045,.0,1.11),V(aussen(.052,1.168)+.03,.11,1.23),.0009)
def _(P): q=(P-V(aussen(.052,1.168)-.011,.052,1.168))@basis((-1,0,.05),(0,.70,-.71));return schnalle(q,.027,.017,.0036)
# ---------- Arme ----------
def oberarm(P,s,e,innen):
    s,e=V(*s),V(*e);n=norm(e-s);i=V(*innen);i=norm(i-n*(i@n));f=np.cross(n,i);f=f if f[0]>0 else -f;d=tube(P,[s,s+n*.045,lerp(s,e,.4)-i*.003+f*.003,lerp(s,e,.8)+f*.002,e-n*.01],[.0225,.0155,.0128,.0135,.0170],.02)
    d=smin(d,ell(P,s+i*.014-n*.004,(.026,.025,.025)),.010)
    for c in(-1,1): d=smin(d,ell(P,e+i*c*.0190,(.0165,.0165,.0185)),.010)
    return smax(d,-ell(P,e+f*.017-n*.016,(.010,.010,.013)),.006)*F(.95)+rau(P,3)+risse(P*V(1,1,.4),17,41)
def unterarm(P,e,w,innen):
    e,w=V(*e),V(*w);n=norm(w-e);i=V(*innen);i=norm(i-n*(i@n));f=np.cross(n,i);f=f if f[0]>0 else -f;a=e+n*.014;b=w-n*.004
    u=tube(P,[a+i*.009,a+i*.011+n*.05,lerp(a,b,.5)+i*.0165,b+i*.013-n*.03,b+i*.013],[.0170,.0130,.0098,.0088,.0115],.010);u=smin(u,ell(P,e-f*.014+i*.004,(.0165,.0165,.0195)),.010)
    r=tube(P,[a-i*.015,a-i*.014+n*.035,lerp(a,b,.5)-i*.0185,b-i*.014-n*.03,b-i*.010],[.0140,.0092,.0098,.0120,.0165],.010);d=np.minimum(u,r)
    for c in range(4): d=np.minimum(d,ell(P,w+n*(.006+.006*(c%2))+i*(.017-.0115*c),(.0098,.0098,.009)))
    return d+rau(P,5)
def hand(q,s=1.,g=.0155,ang=(-28,48,118),thumb=None):
    q=q/F(s);d=ell(q,(.010,0,0),(.015,.022,.011));c=V(.078,0,.026)
    for i,y in enumerate((.034,.0115,-.011,-.032)):
        k=(1.,1.05,1.,.88)[i];r=.0070*k;R=g+r*1.05;kn=(c[0]-.008,y,c[2]-R*1.22);pts=[kn]+[(c[0]+R*np.cos(a)*1.06,y*.97,c[2]+R*np.sin(a)*1.06) for a in np.radians(ang)]
        mk=lerp(np.array((.018,y*.55,0)),np.array(kn),.5);d=smin(d,tube(q,[(.018,y*.55,0),mk,kn],[r*1.10,r*.66,r*1.28],.004),.004)
        for a,b in zip(pts[:-1],pts[1:]): a=np.array(a);b=np.array(b);m=lerp(a,b,.5);d=smin(d,tube(q,[a,m,b],[r*1.18,r*.72,r*1.02]),.0018)
    R=g+.008;th=thumb or [(.066,.048,.026+R*.95),(.092,.036,.030+R*.95)];d=smin(d,tube(q,[(.014,.020,.006),(.040,.047,.014)],[.0088,.0085]),.005);return smin(d,tube(q,[(.040,.047,.014)]+th,[.0092,.0074,.0068]),.0025)*F(s)
for sd,s,e,w in(('L',SL,EL,WL),('R',SR,ER,WR)):
    k=1 if sd=='L' else -1
    sdf('oberarm'+sd,'altknochen','arm'+sd,np.minimum(s,e)-.05,np.maximum(s,e)+.05,.0012)(lambda P,s=s,e=e,k=k:oberarm(P,s,e,(.4,-k,.1)))
    sdf('unterarm'+sd,'altknochen','fore'+sd,np.minimum(e,w)-.05,np.maximum(e,w)+.05,.0012)(lambda P,e=e,w=w,k=k:unterarm(P,e,w,(.1,-k*.4,-1)))
@sdf('handR','altknochen','handR',WR-.15,WR+.15,.0009)
def _(P): return hand((P-WR)@HR,HS,.0165)+F(.0004)*fbm(P,110,2)
@sdf('handL','altknochen','handL',WL-.15,WL+.15,.0009)
def _(P): return hand((P-WL)@HL,HS,.0335,(-38,8,46),[(.030,.066,.040),(.042,.080,.062)])+F(.0004)*fbm(P,110,2)
ALo,AHi=np.minimum(EL,WL)-.075,np.maximum(EL,WL)+.075
def schiene(P):
    e,w=V(*EL),WL;n=norm(w-e);L=float(np.linalg.norm(w-e));q=P-e;t=q@n;c=q-t[:,None]*n;r=ln(c);x=t/F(L);s=norm(np.cross(n,(0,0,1)));b=np.cross(n,s);an=np.arctan2(c@b.astype(F),c@s.astype(F));R=np.interp(x,[.05,.14,.30,.60,.88,1.0],[.056,.053,.049,.041,.035,.036]).astype(F);return n,L,t,x,an,r-R-F(.0020)*noise(P,20,3),s,b
@sdf('armschiene','altleder','foreL',ALo,AHi,.0011)
def _(P):
    n,L,t,x,an,d,s,b=schiene(P);pl=np.abs((an*F(7/6.2832))-np.round(an*F(7/6.2832)))*F(6.2832/7*.045);g=np.maximum(np.maximum(d,-(d+F(.0055))),np.maximum(F(.13*L)-t+F(.006)*np.cos(an),t-F(.93*L)))+F(.0030)*np.exp(-((F(.0643/2)-0*pl-pl)/F(.0022))**2)*0+F(.0032)*np.exp(-(pl/F(.0020))**2)
    st=[slab(np.abs(t-F(L*k)-F(.002)*np.sin(an+k*9))-F(h),d-F(.0040),.0032,.0014) for k,h in((.165,.0085),(.34,.0105),(.62,.0105),(.885,.0080))];return U(g,*st)+F(.0010)*fbm(P,60,4)
@sdf('armschnallen','blech','foreL',ALo,AHi,.0009)
def _(P):
    n,L,t,x,an,d,s,b=schiene(P);o=[]
    for k,a in((.34,.6),(.62,.75)):
        r=float(np.interp(k,[.05,.14,.30,.60,.88,1.0],[.056,.053,.049,.041,.035,.036]))+.0085
        for a_ in(a,a+3.1): z=s*np.cos(a_)+b*np.sin(a_);R=np.stack([np.cross(n,z),n,z],-1).astype(F);o.append(schnalle((P-(V(*EL)+n*L*k+z*r))@R,.0155,.0185,.0028))
    return U(*o)
# ---------- Armbrust ----------
def bb(a,b): c=np.array([cw(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]);return c.min(0),c.max(0)
SP=[(-.640,.030),(-.655,-.052),(-.610,-.060),(-.500,-.036),(-.400,-.034),(-.290,-.044),(-.150,-.050),(.0,-.044),(.012,-.030),(.012,.022),(-.10,.026),(-.300,.030),(-.390,.026),(-.480,.012),(-.560,.016)]
@sdf('schaft','sargholz','itemR',*bb((-.67,-.05,-.17),(.03,.05,.05)),.0012)
def _(P):
    q=cb(P);x,y,z=q.T;h=np.interp(x,[-.65,-.50,-.40,-.28,-.15,.0],[.026,.019,.020,.026,.0265,.027]).astype(F);d=smax(poly(x,z,SP),np.abs(y)-h,.012);d=smin(d,np.maximum(cap(q,(-.300,0,-.030),(-.335,0,-.140),.0160,.0175),z+F(.02)),.012);d=smax(d,-cap(q,(-.27,0,.034),(.05,0,.030),.0085),.002)
    return d*F(.95)+F(.0020)*fbm(np.stack([x*.7,y*9,z*9],-1),12,3)+F(.0012)*np.maximum(noise(P,50,5),.3)
def achteck(y,z,a,b,c): return smax(np.maximum(np.abs(y)-F(a),np.abs(z)-F(b)),(np.abs(y)+np.abs(z)-F(a+b-c))*F(.7071),.001)
@sdf('armbrusteisen','blech','itemR',*bb((-.67,-.055,-.17),(.06,.055,.14)),.0010)
def _(P):
    q=cb(P);x,y,z=q.T;h=np.interp(x,[-.65,-.50,-.40,-.28,-.15,.0],[.026,.019,.020,.026,.0265,.027]).astype(F);s=smax(poly(x,z,SP),np.abs(y)-h,.010);ri=cap(q,(-.29,0,.036),(.05,0,.032),.0090)
    k=slab(achteck(y,z+F(.002),.037,.050,.016),x-F(.004),.034,.004);k=np.maximum(k,-slab(achteck(y,z+F(.002),.026,.039,.012),x-F(.040),.0045,.001));k=np.minimum(k,slab(np.abs(achteck(y,z+F(.002),.040,.053,.017))-F(.0045),np.abs(x-F(.004))-F(.030),.0065,.002))
    bd=U(*[np.maximum(np.abs(s-F(.001))-F(.0042),np.abs(x-F(c)-F(.08)*z)-F(w)) for c,w in((-.125,.0085),(-.262,.0085),(-.445,.0070))]);ka=np.maximum(np.abs(s)-F(.0045),x+F(.628))
    rl=slab(np.maximum(np.abs(np.abs(y)-F(.0165))-F(.0055),np.abs(x+F(.135))-F(.135)),z-F(.031),.0075,.002)                                                     # zwei Schienen
    sp=slab(poly(x,z,[(-.355,.010),(-.355,.058),(-.338,.098),(-.318,.106),(-.300,.094),(-.292,.062),(-.225,.048),(-.215,.012)]),np.abs(y)-F(.0245),.0050,.002)     # Seitenplatten mit Visier
    qr=U(cyl(q,(-.330,-.032,.036),(-.330,.032,.036),.0085,.002),cyl(q,(-.250,-.032,.030),(-.250,.032,.030),.0075,.002),cyl(q,(-.320,-.025,.092),(-.320,.025,.092),.0075,.0015));nu_=np.maximum(cyl(q,(-.272,-.015,.034),(-.272,.015,.034),.0165,.0015),-box(q,(-.262,0,.053),(.0060,.0085,.006)))
    blk=np.minimum(slab(np.maximum(achteck(y,z-F(.052),.0335,.064,.013),-achteck(y,z-F(.066),.0135,.036,.006)),x+F(.012),.0125,.003),slab(np.abs(achteck(y,z-F(.052),.0355,.066,.014))-F(.0035),x+F(.012),.0165,.0015));k=np.minimum(k,blk)
    he=tube(np.stack([x,np.abs(y),z],-1),[(-.215,.030,.034),(-.150,.031,.050),(-.075,.030,.058)],[.0062,.0055,.0075],.003);ab=tube(q,[(-.262,0,-.040),(-.275,0,-.070),(-.290,0,-.094),(-.282,0,-.116)],[.0045,.0042,.0040,.0044],.004)
    return np.maximum(U(k,bd,ka,rl,sp,qr,nu_,he),-ri)*F(1.)*(1)+F(.0006)*fbm(P,70,3) if 0 else np.minimum(np.maximum(U(k,bd,ka,rl,sp,qr,nu_,he),-ri),ab)+F(.0006)*fbm(P,70,3)
@sdf('sporn','blech','itemR',*bb((.02,-.06,-.06),(.27,.06,.06)),.0009)
def _(P):
    q=cb(P)-V(0,0,-.004);x,y,z=q.T;w=np.interp(x,[.034,.082,.090,.112,.250],[.0135,.0125,.046,.037,.0005]).astype(F)-F(.35)*np.maximum(F(.100)-x,0)*(x>F(.086));a=np.maximum((np.abs(y)+np.abs(z)*F(1.35)-w)*F(.60),np.maximum(F(.048)-x,x-F(.252)));g=F(.0035)*np.exp(-((np.abs(y)-np.abs(z))/F(.004))**2)*(x<.19)*(x>.095);return U(a+g,slab(achteck(y,z,.013,.013,.006),x-F(.044),.012,.002))+F(.0004)*fbm(P,90,3)
BG_=[(.004,0,0),(.012,.07,-.003),(.012,.16,-.008),(.000,.25,-.010),(-.022,.330,-.003),(-.052,.400,.014),(-.086,.448,.038),(-.118,.470,.066),(-.142,.466,.092),(-.154,.446,.106)]
def _bf(n=44):
    a=np.array(BG_);t=np.r_[0,np.cumsum(ln(np.diff(a,axis=0)))];u=np.linspace(0,t[-1],n);r=np.interp(u/t[-1],[0,.2,.55,.75,.92,1.],[.0255,.0245,.0215,.0180,.0155,.0165]);return CubicSpline(t,a)(u),r
BGP,BGR=_bf()
def rib(P): q=cb(P);y=np.abs(q[:,1]);Q=np.stack([q[:,0],y,q[:,2]],-1).astype(F);g=V(0,0,1)*F(.42);return smin(tube(Q,BGP+BGR[:,None]*g,BGR*.80,.012),tube(Q,BGP-BGR[:,None]*g,BGR*.80,.012),.0035),Q,q
@sdf('bogen','altknochen','itemR',*bb((-.24,-.52,-.07),(.07,.52,.16)),.0013)
def _(P):
    d,Q,q=rib(P);d=smin(d,ell(Q,(-.153,.453,.115),(.014,.013,.011)),.010);d=smin(d,ell(Q,(-.160,.444,.094),(.012,.013,.011)),.010);d=smax(d,-ell(Q,(-.163,.430,.108),(.009,.011,.007)),.006)
    y=Q[:,1];lg=F(.0016)*np.sin((q[:,2]*210+q[:,0]*120)+3*noise(np.stack([q[:,0],y*.35,q[:,2]],-1).astype(F),16,2))*sstep(.05,.1,y);return (d+lg)*F(.92)+F(.0022)*noise(q*V(1,.4,1),18,3)+rau(P,7)+risse(q*V(1,.25,1),22,51,.05,.0022)
def ring(P,c,h,o,t=.004):
    d,Q,q=rib(P);i=int(np.argmin(np.abs(BGP[:,1]-c)+(np.arange(len(BGP))>34)*9));p=BGP[i];n=norm(BGP[i+1]-BGP[i-1]);u=(Q-p.astype(F))@n;fern=ln(Q-p.astype(F))-F(.055);return np.maximum(U(np.maximum(np.abs(u)-F(h),np.abs(d-F(o))-F(t)),np.maximum(np.abs(np.abs(u)-F(h))-F(.0025),np.abs(d-F(o+.0025))-F(t))),fern),Q,p,n
@sdf('bogenringe','blech','itemR',*bb((-.24,-.52,-.07),(.07,.52,.16)),.0011)
def _(P):
    a,Q,p,n=ring(P,.345,.0115,.0012);b,_,_,_=ring(P,.285,.0045,.0008,.003);return U(a,b,*[ell(Q,p+np.cross(n,(0,0,1))*s*.0245,(.0048,.0048,.0048)) for s in(-1,1)])+F(.0006)*fbm(P,70,3)
TIP=lambda s:cw(-.160,s*.438,.106);NUT=lambda s:cw(-.262,s*.012,.052)
@part('sehne','schnur','itemR')
def _():
    o=[]
    for s in(1,-1):
        a,b=NUT(s),TIP(s);o+=[sweep([a,b],.0042,.0012,16,900,3,.30),sweep([lerp(a,b,.90),b],.0068,.0010,16,700,3,.3),sweep([cw(-.225,s*.030,.030),cw(-.052,s*.345,.012)],.0036,.0012,16,900,3,.30)]
        o+=[sweep([b+V(0,0,.0)+CB@V(.018*np.cos(t),.004*s*np.sin(2*t),.016*np.sin(t)) for t in np.linspace(0,6.283,14)],.0036,.0015,12)]
    return join(o+[sweep([NUT(1),NUT(-1)],.0042,.0012,16,900,3,.3)])
@part('geschoss','altknochen','itemL')
def _(): return place(knochenbolzen(.27,.0068,9),cw(-.245,0,.0445),np.stack([np.cross(-D_,U3),-D_,U3],-1))
@sdf('geschossspitze','blech','itemL',*bb((.0,-.02,.02),(.10,.02,.07)),.0007)
def _(P): q=cb(P)-V(0,0,.0445);x,y,z=q.T;w=np.interp(x,[.015,.035,.080],[.005,.0115,.0004]).astype(F);return np.maximum((np.abs(y)+np.abs(z)-w)*F(.69),np.maximum(F(.012)-x,x-F(.082)))
# ---------- Kette mit Wachssiegel ----------
SGY=.168
def rockx(y,z,o): return float((np.interp(z,ZT,AT)+o)*np.sqrt(max(1-(y/(np.interp(z,ZT,BT)+o))**2,.02)))
SGP=V(rockx(SGY,.80,.058),SGY,.800);SGR=basis(norm((.62,.78,.08)))
@part('siegelkette','blech','hips')
def _():
    p=[V(rockx(SGY,z,o),SGY,z) for z,o in((1.046,.032),(1.00,.042),(.93,.050),(.845,.056))];g=mesh(lambda q:torus(q,.0155,.0030),(-.02,-.02,-.004),(.02,.02,.004),.0009*DETAIL);return join([chain([p[0],p[1]],.019,.0026,2),place(g,p[1]+V(.002,.002,-.012),basis(norm((.62,.78,.1)))),chain([p[1]+V(.002,.002,-.026),p[2],p[3]],.021,.0029,7)])
def wachs(q,r):
    a=np.arctan2(q[:,1],q[:,0]);R=np.sqrt(q[:,0]**2+q[:,1]**2);d=slab(R-F(r)*(1+.03*np.sin(a*3+1)+.018*np.sin(a*2)),q[:,2],.0050)-F(.0022);d=smax(d,-slab(R-F(r*.72),q[:,2]-F(.0075),.0034),.0015);k=np.abs(poly(q[:,0],q[:,1],coffin(r*.74,r*1.04)))-F(.0014);return smin(d,slab(np.minimum(k,np.maximum(np.abs(q[:,0])-F(.0012),np.abs(q[:,1])-F(r*.30))),q[:,2]-F(.0036),.0022),.001)+F(.0006)*fbm(q,70,3)
@part('siegel','wax','hips')
def _(): return place(mesh(lambda q:wachs(q,.030),(-.038,-.038,-.010),(.038,.038,.013),.0008*DETAIL),SGP,SGR)
@part('siegelband','leinen','hips')
def _(): return join([place(strip_paper(.016,.105+.02*k,k*3+1,80),SGP+SGR@V((-.008,.009)[k],-.022,-.004+.003*k),SGR) for k in(0,1)])
# ---------- Beine ----------
def schienbein(P,k,a):
    k,a=V(*k),V(*a);n=norm(a-k);o=1 if k[1]>0 else -1;s=V(0,1,0)*o;f=V(1,0,0);d=tube(P,[k+n*.006,k+n*.04,lerp(k,a,.35)+f*.006,lerp(k,a,.7)+f*.002,a-n*.02,a],[.0250,.0185,.0150,.0135,.0150,.0190],.02)
    for c in(-1,1): d=smin(d,ell(P,k+s*c*.0175+n*.004,(.0225,.0195,.0165)),.012)
    d=smin(d,ell(P,k+n*.034+f*.013,(.010,.010,.017)),.010);kn=k+s*.034+n*.024-f*.010;w=tube(P,[kn,kn+n*.03,lerp(kn,a,.5)+s*.012,a+s*.022],[.0155,.0098,.0088,.0130],.009);return np.minimum(d,w)
for sd,h,k,a in(('L',HIPL,KNL,ANL),('R',HIPR,KNR,ANR)):
    kv=V(*k);hv=V(*h);av=V(*a)
    @sdf('oberschenkel'+sd,'altknochen','thigh'+sd,np.minimum(h,k)-.06,np.maximum(h,k)+.06,.0014)
    def _(P,hv=hv,kv=kv):
        n=norm(kv-hv);e=kv-n*.018;d=tube(P,[hv,hv+n*.05,lerp(hv,e,.5)+V(.010,0,0),lerp(hv,e,.85),e],[.024,.0195,.0165,.0190,.0230],.02)
        for c in(-1,1): d=smin(d,ell(P,e+V(-.004,c*.0195,.002),(.0255,.0205,.0225)),.012)
        return U(smax(d,-ell(P,e+V(.026,0,-.004),(.012,.007,.02)),.006),ell(P,kv+V(.034,0,.010),(.0125,.0195,.0215)))+rau(P,8)+risse(P*V(1,1,.35),16,61)
    @sdf('unterschenkel'+sd,'altknochen','shin'+sd,np.minimum(k,a)-.06,np.maximum(k,a)+.06,.0014)
    def _(P,kv=kv,av=av): return schienbein(P,kv-V(0,0,.024),av+V(0,0,.012))+rau(P,9)+risse(P*V(1,1,.35),16,71)
    @sdf('beinbinde'+sd,'binde','shin'+sd,np.minimum(k,a)-V(.09,.08,.05),V(max(k[0],a[0])+.09,max(k[1],a[1])+.08,.40),.0012)
    def _(P,kv=kv,av=av,sd=sd):
        """gewickelte Stoffbahnen, die sich kreuzen und ueberlappen"""
        g=2 if sd=='L' else 5;n=norm(av-kv);t0=.150;q=P-kv;t=q@n;c=q-t[:,None]*n;c=c-V(-.002,.004 if kv[1]>0 else -.004,0);an=np.arctan2(c[:,1],c[:,0]);z=(t-F(t0))/F(float(np.linalg.norm(av-kv))-t0+.018);R=np.interp(z,[0,.12,.45,.80,1.0],[.0310,.0310,.0280,.0200,.0240]).astype(F);r=ln(c)-R-F(.003)*noise(P,16,g);lag=None
        for (p,ti,w,o_,ph) in((.052,.55,.034,0.,.0),(.074,-.95,.021,.0045,1.3),(.105,1.30,.017,.0080,2.6)):
            y=t+F(ti*.050)*np.sin(an+ph)+F(.006)*noise(P,9,g+int(ph*7));k_=y/F(p)-np.floor(y/F(p));e=np.abs(k_-F(.5))*F(p)-F(w)-F(.0022)*noise(P,38,g+3);m=slab(e,r-F(o_)-F(.0050)*k_-F(.0011)*np.sin(y*F(700)/F(1.6)),.0042,.0018);lag=m if lag is None else np.minimum(lag,m)
        kern=r+F(.003);d=np.minimum(kern,lag);return np.maximum(d,np.maximum(-z-F(.006)*noise(P,34,g),z-F(1.02)))*F(.8)+F(.0010)*fbm(P,75,3)
    FW=rot(0,0,14 if a[1]>0 else -20);sg=1 if a[1]>0 else -1
    def fq(P,av=av,FW=FW,sg=sg): q=(P-av*V(1,1,0))@FW;return (q*V(1,sg,1)).astype(F)
    FL_,FH_=av*V(1,1,0)-V(.10,.12,.002),av*V(1,1,0)+V(.23,.12,.15)
    @sdf('fuss'+sd,'altknochen','foot'+sd,FL_,FH_,.0011)
    def _(P,fq=fq):
        q=fq(P);d=smin(ell(q,(-.036,.002,.029),(.030,.021,.028)),ell(q,(-.002,0,.066),(.029,.021,.030)),.022);d=smin(d,ell(q,(.036,-.002,.056),(.030,.030,.022)),.020);d=smin(d,ell(q,(.030,.020,.036),(.030,.017,.018)),.014)
        for i,(y0,y1,x1,L,r) in enumerate(((-.018,-.031,.112,.062,.0150),(-.008,-.0085,.120,.062,.0112),(.004,.0115,.115,.057,.0106),(.015,.0300,.106,.052,.0100),(.024,.0470,.094,.045,.0095))):
            a_=np.array((.050-.004*i,y0,.050-.006*i));b=np.array((x1,y1,r*1.55));m=lerp(a_,b,.5)+(0,0,.004);d=smin(d,tube(q,[a_,m,b],[r*1.05,r*.68,r*1.18],.004),.006);dy=(y1-y0)*.35;c0=np.array((x1+L*.48,y1+dy*.6,r*2.0));c1=np.array((x1+L*.78,y1+dy*.8,r*1.25));c2=np.array((x1+L,y1+dy,r*.85))
            for u_,v_ in((b,c0),(c0,c1),(c1,c2)): d=smin(d,tube(q,[u_,lerp(u_,v_,.5),v_],[r*1.06,r*.70,r*.98],.003),.0022)
        return smax(d,-(q[:,2]-F(.001)),.003)*F(.95)+rau(P,11)*F(.8)
    @sdf('fussbinde'+sd,'binde','foot'+sd,FL_,FH_,.0012)
    def _(P,fq=fq):
        q=fq(P);x,y,z=q.T;f=smin(ell(q,(-.006,0,.072),(.040,.034,.052)),tube(q,[(.0,0,.060),(.055,.002,.040)],[.034,.034],.02),.02);o=[]
        for (nx,nz,c,w,l) in((.35,.94,.098,.013,.0),(.80,.60,.074,.0125,.003)): k_=x*F(nx)+z*F(nz)-F(c)+F(.004)*noise(P,20,int(w*9999))+F(.08)*y;o.append(slab(np.abs(k_)-F(w),f-F(l)-F(.0010)*np.sin(k_*440),.0040,.0016))
        return np.maximum(U(*o),F(.004)-z)*F(.85)+F(.0010)*fbm(P,75,3)
def parts(only=None): return fig.build(only=only)
_bl=lambda az:dict(target=(0,0,.922),span=2.019,az=az,el=0,lens=200)
CLOSE={'blattv':_bl(0),'blatts':_bl(90),'blatth':_bl(180),'blattr':_bl(-90),'kopf':dict(target=(.03,0,1.74),span=.46,az=-24,el=5),'kopfv':dict(target=(.03,0,1.76),span=.36,az=0,el=0),'kopfl':dict(target=(.03,0,1.76),span=.36,az=90,el=0),'brust':dict(target=(.1,0,1.25),span=.85,az=-10,el=6),'waffe':dict(target=(.3,0,1.08),span=.85,az=40,el=30),'waffer':dict(target=(.3,-.1,1.1),span=.85,az=-55,el=14),'bein':dict(target=(0,0,.30),span=.72,az=-18,el=8),'koecher':dict(target=(-.2,-.08,1.38),span=.70,az=196,el=8)}
_t=lambda v:tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.0)),'spine':('hips',(-.03,0,1.10)),'chest':('spine',(-.05,0,1.24)),'neck':('chest',(-.050,0,1.505)),'head':('neck',(.012,0,1.675)),'jaw':('head',(.036,0,1.750)),'capeA':('chest',(-.13,0,1.560)),'capeB':('capeA',(-.205,0,1.15)),'skirtF':('hips',(.14,0,1.05)),'skirtB':('hips',(-.14,0,1.05)),
 'armL':('chest',SL),'foreL':('armL',EL),'handL':('foreL',_t(WL)),'itemL':('handL',_t(cw(-.245,0,.0445))),'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',_t(WR)),'itemR':('handR',_t(GC)),
 'thighL':('hips',HIPL),'shinL':('thighL',KNL),'footL':('shinL',ANL),'thighR':('hips',HIPR),'shinR':('thighR',KNR),'footR':('shinR',ANR)}
