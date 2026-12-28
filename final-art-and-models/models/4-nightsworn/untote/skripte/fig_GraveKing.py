"""UN_GraveKing, Hadrek der Grabkoenig, nach ~/un/blatt/GraveKing.png gemessen: 263,6 Bildpunkte je Meter, Boden y = 860,
Mitte x = 250 (vorn), 655 (Seite, blickt nach links), 1061 (hinten). Alte Fassung: fig_GraveKingAlt2.py"""
from untot import *
H=2.75;FORMAT=(1050,1200)
fig=Fig('GraveKing');part=fig.part
KH=1.62
def sdf(n,m,b,lo,hi,h,slack=0.): return fig.sdf(n,m,b,np.minimum(lo,hi),np.maximum(lo,hi),h*KH,slack)
MATS={'haar':dict(a='#6F6B65',b='#46423E',rough=.6,metal=0,f=30,bump=.3,bf=300,edge='#8F8A82',ew=.35,dirt='#1C1917',dw=.5,sheen=.25),
 'wax':dict(a='#E2CC9F',b='#C4A570',rough=.36,metal=0,f=18,bump=.12,bf=60,edge='#F4E2BC',ew=.3,dirt='#75572F',dw=.45,sss=.45),'flame':dict(emit='#FFD294',es=16),
 'blech':dict(a='#46474B',b='#252529',rough=.48,metal=.75,f=8,bump=.6,bf=70,edge='#BDB3A0',ew=1.,dirt='#0F0D0B',dw=.95,rust=.15),
 'rand':dict(a='#5D5E60',b='#37373A',rough=.45,metal=.8,f=9,bump=.5,bf=80,edge='#9C9486',ew=.8,dirt='#100E0C',dw=.95,rust=.12),
 'krone':dict(a='#5B4E48',b='#332B29',rough=.42,metal=.85,f=16,bump=.4,bf=100,edge='#C9AF9C',ew=1.,dirt='#100B09',dw=1.),
 'grabstein':dict(a='#6A6A68',b='#3E3F40',rough=.82,metal=0,f=5,bump=1.4,bf=50,edge='#AFABA0',ew=.85,dirt='#131210',dw=.95),
 'gruft':dict(a='#4A494C',b='#28282C',rough=.8,metal=0,f=6,bump=1.2,bf=50,edge='#8E867C',ew=.8,dirt='#0C0B0B',dw=.95),
 'schiefer':dict(a='#46464C',b='#27272C',rough=.65,metal=0,f=7,bump=1.,bf=50,edge='#948B82',ew=.85,dirt='#0C0B0B',dw=.95,rnd=.25),
 'altknochen':dict(a='#A8987E',b='#6A5C48',rough=.6,metal=0,f=12,bump=.6,bf=120,edge='#D3C6AB',ew=.5,dirt='#1C150F',dw=.95),
 'schaedelbein':dict(a='#A6967C',b='#6E604C',rough=.55,metal=0,f=14,bump=.5,bf=130,edge='#D8CBB0',ew=.5,dirt='#18110C',dw=1.),
 'purpur':dict(a='#5B3A72',b='#33213F',stain=.6,rough=.9,metal=0,f=6,bump=.5,bf=300,edge='#8A6A9E',ew=.35,dirt='#140D18',dw=.75,sheen=.3,team=1),
 'altleder':dict(a='#40332E',b='#1E1815',rough=.62,metal=0,f=15,bump=.7,bf=130,edge='#8D7862',ew=.8,dirt='#0D0A08',dw=.95)}
# ---------- Masse ----------
HO=V(.375,0,2.365);KS=.0187;KR_=rot(0,4,0)                 # Schaedel: Mitte zwischen den Ohren
SH,EL_,WR=(.02,.505,2.20),(.02,.664,1.655),None
SR,ER=(.045,-.490,2.265),(-.050,-.637,1.726)
HIP,KN,AN=(0,.185,1.42),(.060,.350,.850),(-.070,.445,.215)
HIPR,KNR,ANR=(0,-.185,1.42),(.060,-.325,.880),(-.070,-.435,.215)
GR_,GL=V(.405,-.440,1.236),V(.375,.495,.990);HD=norm(GL-GR_);LG=float(np.linalg.norm(GL-GR_));HS=2.12
FRr=hand_frame((.62,-.05,-.78),HD,(-.78,0,-.62));FL=hand_frame((.60,.02,-.80),-HD,(-.80,0,-.60));GP=V(.078,0,.026)*HS
WRr=tuple(float(v) for v in GR_-FRr@GP);WR=tuple(float(v) for v in GL-FL@GP)
ZT=[1.05,1.25,1.42,1.55,1.70,1.90,2.05,2.18,2.30]
AT=[.225,.235,.225,.212,.240,.275,.265,.210,.130];BT=[.330,.325,.290,.275,.318,.362,.368,.305,.180];CXT=[0,0,0,.010,.040,.075,.095,.110,.150]
def cxz(z): return np.interp(z,ZT,CXT).astype(F)
def rumpf(P,o=0.):
    z=P[:,2];a=np.interp(z,ZT,AT).astype(F)+F(o);b=np.interp(z,ZT,BT).astype(F)+F(o);x=(P[:,0]-cxz(z))/a;y=P[:,1]/b
    r=(np.abs(x)**2.35+np.abs(y)**2.35+1e-9)**(1/2.35);return (r-1)*np.minimum(a,b)
def front(y,z,o=0.):
    """x der vorderen Rumpfflaeche"""
    a=np.interp(z,ZT,AT)+o;b=np.interp(z,ZT,BT)+o;return np.interp(z,ZT,CXT)+a*max(1-abs(y/b)**2.35,.02)**(1/2.35)
def riss(P,f,seed,w=.055,tiefe=.006,viel=0.):
    """Netz aus Spruengen, stellenweise"""
    q=P+F(.035/f*3)*np.stack([noise(P,f*2.2,seed+k) for k in(1,2,3)],-1);a,b=cells(q,f,seed);return F(tiefe)*sstep(w,0,b-a)*sstep(-.15,.15,noise(P,f*.55,seed+7)+F(viel))
def schale(d,th): return np.maximum(d,-(d+F(th)))
def beulen(P,s=1): return F(.004)*noise(P,9,s)+F(.0022)*noise(P,26,s+1)+F(.0012)*fbm(P,60,3,s+2)
def glatt(X,m,it=10):
    """Treppen am Rissrand glaetten"""
    from scipy.ndimage import uniform_filter,binary_opening
    m=binary_opening(m,np.ones((3,3)),border_value=0)|(m&(np.indices(m.shape).min(0)<2));z=np.pad(m,1,mode='edge');i=np.ones_like(m)
    for a in(-1,0,1):
        for b in(-1,0,1): i&=z[1+a:z.shape[0]-1+a,1+b:z.shape[1]-1+b]
    e=(m&~i);w=e.astype(F);n=uniform_filter(w,3,mode='constant')*9;X=X.copy()
    for _ in range(it):
        s_=np.stack([uniform_filter(X[...,k]*w,3,mode='constant')*9 for k in range(3)],-1);X[e]=lerp(X[e],(s_[e]/n[e][:,None]),F(.55)).astype(F)
    return X.astype(F),m
def inseln(m,anteil=.02):
    """lose Stofffetzen in der Luft entfernen"""
    from scipy.ndimage import label
    l,n=label(m)
    if n<2: return m
    c=np.bincount(l.ravel());c[0]=0;return (c>=c.max()*anteil)[l]&m&np.isin(l,np.unique(l[:,:3]))

# ---------- Kopf: massiver Schaedel, eigener Bau (Schaedel-cm) ----------
KF=V(1.,.92,1.055)                                          # schmaler und laenger
def kcm(P): return ((P-HO)@KR_/F(KS)/KF).astype(F)
def dach(p): return smin(ell(p,(-2.0,0,4.4),(9.2,7.3,7.0)),ell(p,(3.8,0,4.3),(4.8,5.7,5.7)),3)
KA=rot(0,13,0);KC=V(-.3,0,-1.2)
def schaedel_cm(p):
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T;d=dach(p)
    d=smax(d,-ell(q,(3.6,8.5,1.4),(3.9,2.2,3.9)),1.3)
    d=smin(d,tube(q,[(9.2,.8,.85),(9.1,2.9,2.30),(7.1,5.2,3.50),(5.9,6.1,1.4),(5.9,5.9,-.6)],[.95,1.00,.90,.72,.70],.6),.7)     # schwere, zornige Brauen
    d=smin(d,ell(p,(8.4,0,1.9),(1.2,1.5,.9)),.8)
    d=smin(d,ell(p,(4.6,0,-3.3),(4.1,3.75,3.5)),1.5)
    d=smin(d,tube(q,[(7.2,3.3,-2.2),(6.5,5.6,-2.1),(3.8,7.1,-1.4),(.2,7.2,-.9),(-2.0,6.4,-.6)],[1.05,1.20,.78,.62,.75],.7),.9)
    d=smin(d,tube(p,[(8.4,0,2.0),(9.2,0,.4),(10.1,0,-.7)],[.95,.70,.42],.4),.7)
    d=smin(d,ell(q,(-1.7,5.8,-2.4),(1.4,1.2,2.2)),1.)
    d=smax(d,-smin(ell(q,(8.9,3.35,.30),(4.4,2.30,1.75),rot(0,0,12)@rot(24,0,0)),ell(q,(4.8,2.8,.25),(4.0,1.5,1.45)),1.),.5)
    d=smax(d,-U(ell(q,(9.0,.74,-2.7),(3.6,.86,1.35),rot(-14,0,0)),ell(p,(9.4,0,-1.4),(3.4,.80,1.35))),.3)
    d=smin(d,tube(p,[(6.6,0,-1.6),(7.2,0,-3.5)],[.14,.24],.2),.25)
    d=smax(d,-ell(q,(5.6,5.1,-4.9),(2.6,1.75,2.2)),.9)
    for k in range(5): a=(k+.45)*.27;d=smin(d,tube(q,[(3.0+5.0*np.cos(a),3.55*np.sin(a),-4.2),(3.0+5.3*np.cos(a),3.65*np.sin(a),-5.3)],[.30,.46],.2),.7)   # Zahnwurzeln
    # Unterkiefer, weit offen
    m=(p-KC)@KA+KC;n=m.copy();n[:,1]=np.abs(n[:,1])
    j=tube(n,[(-.2,6.0,-1.0),(-.7,6.1,-4.4),(.1,6.0,-7.2),(3.2,4.9,-8.9),(6.4,2.9,-9.8),(7.9,.9,-9.9)],[.85,1.05,1.35,1.20,1.25,1.35],.9)
    j=smin(j,tube(n,[(2.4,4.3,-7.4),(3.2,3.6,-7.75),(5.7,2.9,-8.0),(7.3,1.5,-8.15),(7.8,.0,-8.2)],[.80,.80,.80,.80,.80],.6),.9);j=smin(j,tube(n,[(-.4,6.0,-4.2),(2.0,5.7,-1.6)],[.95,.45],.3),.9)
    j=smin(j,ell(n,(8.4,.8,-10.2),(1.05,1.6,1.05)),1.1);j=smax(j,-ell(n,(9.9,0,-9.0),(1.1,2.2,.55)),.5)
    d=np.minimum(d,j)
    r=np.random.default_rng(4);weg={(0,1,2),(0,-1,0),(0,1,5),(1,-1,1),(1,-1,2),(1,1,3),(0,-1,4),(1,1,0)}
    for u in(0,1):
        c=p if u==0 else m;z0=-6.0 if u==0 else -7.05
        for s in(-1,1):
            for k in range(7):
                l=r.uniform(.80,1.18);nk=r.normal(0,5)
                if (u,s,k) in weg: continue
                a=(k+.5)*.245;R0=5.55 if u==0 else 5.1;tx=3.0+R0*np.cos(a);ty=s*(R0*.655)*np.sin(a);w=(.64,.56,.54,.56,.64,.66,.64)[k]*(1 if u==0 else .88);hh=(1.15,1.05,1.35,1.05,1.0,.95,.9)[k]*l*(1 if u==0 else .85)
                d=smin(d,ell(c,(tx,ty,z0-(hh-1.1)*(.6 if u==0 else -.6)),(w*.72,w*.92,hh),rot(nk,0,np.degrees(np.arctan2(ty,tx-3)))),.12)
    return d
SPR=[[(-.6,9.5),(-.9,7.6),(-1.9,6.7),(-1.2,5.7),(-1.7,4.4)],[(-1.9,6.7),(-3.4,6.3),(-3.9,5.4)],[(3.4,9.0),(3.0,7.4),(3.9,6.3),(3.3,5.2),(4.1,4.0)],[(3.0,7.4),(1.9,6.6),(2.1,5.9)]]   # Spruenge unter der Krone (y, z)
def spruenge(p,vs):
    n=np.stack([p[:,0]*0,p[:,1]+F(.22)*noise(p,1.1,3),p[:,2]+F(.22)*noise(p,1.2,5)],-1).astype(F);return tube(n,[(0,a,b) for a,b in vs],np.linspace(.17,.07,len(vs)))
@sdf('schaedel','schaedelbein','head',HO-V(.24,.19,.27),HO+V(.24,.19,.26),.0009)
def _(P):
    p=kcm(P);d=schaedel_cm(p);x,y,z=p.T
    c=bandz(p);d=smin(d,np.maximum(dach0(p)+F(.10),np.abs(c+F(.30))-F(.85)+F(.30)*noise(p,1.1,9)),1.0)                                   # Knochen fuellt den Reif
    for vs in SPR: d=np.where(x>3,smax(d,-np.maximum(spruenge(p,vs),-(d+F(.75))),.10),d)
    o=np.stack([p[:,0],p[:,1],z*0],-1).astype(F)                                                       # geborstenes Schaedeldach, von oben sichtbar
    for vs in([(5,-.5),(3,.4),(1.2,-.6),(-1.5,.5),(-4,-.4),(-7,.6)],[(1.2,-.6),(.4,-2.6),(-1.2,-3.6),(-1.6,-5.4)],[(-1.5,.5),(-1.0,2.6),(-2.6,4.2)],[(3,.4),(2.6,2.2),(3.4,3.8)]):
        e=tube(o+np.stack([F(.3)*noise(p,1.1,6),F(.3)*noise(p,1.2,7),0*x],-1),[(a,b,0) for a,b in vs],np.linspace(.24,.10,len(vs)));d=np.where(z>6,smax(d,-np.maximum(e,-(d+F(1.0))),.12),d)
    n_=noise(p,.55,21);d=d+F(.05)*np.exp(-(n_/F(.05))**2)*(z>1)
    return (d+F(.10)*fbm(p,1.1,3,2)+F(.035)*noise(p,4.5,6))*F(KS)
def bandz(p): return p[:,2]-F(7.75)+F(.03)*p[:,0]
def dach0(p): r=p.copy();r[:,2]=6.6;return dach(r)
@sdf('knochenwulst','schaedelbein','head',HO+V(-.24,-.19,.04),HO+V(.24,.19,.24),.0011)
def _(P):
    """Knochen, der ueber die eingetriebene Krone gewuchert ist"""
    p=kcm(P);c=bandz(p);a=np.arctan2(p[:,1],p[:,0]+F(1.));f=np.stack([np.cos(a)*3,np.sin(a)*3,0*a],-1).astype(F);w=F(.42)+F(.30)*noise(f,1.6,3)
    return (np.sqrt((dach0(p)-F(.15))**2+(c+F(1.55))**2)-w+F(.06)*fbm(p,1.6,3))*F(KS*.9)
ZA=[(a_,h_*.86,w_) for a_,h_,w_ in [(19,12.6,4.9),(-29,11.6,4.6),(62,6.6,3.2),(-70,7.2,3.4),(100,8.2,3.6),(-108,6.0,3.0),(143,11.6,4.6),(-147,10.4,4.3),(180,7.2,3.4)]]
def zacke(w,h): a=w/2;v=[(1.0,-.03),(.92,.05),(.52,.16),(.34,.28),(.36,.40),(.66,.52),(.60,.60),(.40,.70),(.17,.86)];return [(a*x,h*y) for x,y in v]+[(a*.05,h)]+[(-a*x*(1.12 if 3<i<7 else 1),h*(y-.035)) for i,(x,y) in list(enumerate(v))[::-1]]
def _zk():
    o=[]
    for a,h,w in ZA:
        t=np.radians(a);d=V(np.cos(t),np.sin(t),0);r=np.linspace(0,14,600)[:,None];q=V(-1,0,6.6)+d*r;k=np.argmax(dach(q.astype(F))>.95);o.append((V(q[k][0],q[k][1],8.8-.03*q[k][0]),basis(d*V(1,1.3,0)+V(0,0,-.16),(0,0,1)),h,w))
    return o
ZK=_zk()
@sdf('krone','krone','head',HO+V(-.27,-.22,.06),HO+V(.27,.22,.43),.0011)
def _(P):
    p=kcm(P);c=bandz(p);d=dach0(p)-F(.13)*np.maximum(c,0)-F(.05)*noise(p,1.1,3);a=np.arctan2(p[:,1],p[:,0]+F(1.));k=np.abs(c)-F(1.45)-F(.16)*noise(p,1.3,5)
    b=slab(k,d-F(.55),.42,.16);b=np.minimum(b,slab(np.abs(np.abs(c)-F(1.25))-F(.22),d-F(.75),.42,.14));z=None
    for i,(o,R,h,w) in enumerate(ZK):
        l=(p-o)@R;m=(np.abs(l[:,0])<4)&(np.abs(l[:,2])<4);r=np.full(len(p),3.,F)
        if m.any():
            l=l[m];dd=poly(l[:,0]+F(.10)*noise(l,1.4,i),l[:,1],zacke(w,h))+F(.10)*np.maximum(fbm(l,2.2,3,i),-.1);n=l[:,2]-F(.32)*np.clip(-dd/F(.7),0,1)+F(.012)*np.maximum(l[:,1]-2,0)**2+F(.10)*np.sin(l[:,1]*.9+i)
            r[m]=slab(dd,n,.30,.12)
        z=r if z is None else np.minimum(z,r)
    return (smin(b,z,.35)+F(.05)*fbm(p,2.4,3,8)+F(.10)*np.maximum(noise(p,2.6,4)-F(.45),0))*F(KS)
@sdf('kronnaegel','rand','head',HO+V(-.25,-.20,.06),HO+V(.25,.20,.24),.0011)
def _(P):
    """vierkantige Naegel, durch den Reif in den Knochen getrieben"""
    p=kcm(P);d=None
    for i,an in enumerate((-8,8+30,-52,80,-88,122,-128,162,-166)):
        t=np.radians(an);D=V(np.cos(t),np.sin(t),0);r=np.linspace(0,14,600)[:,None];k=np.argmax(dach((V(-1,0,6.6)+D*r).astype(F))>1.35);o=V(-1,0,6.6)+D*r[k];o[2]=7.75-.03*o[0];q=(p-o)@(basis(D,(0,0,1))@rot(6*np.sin(i*2),9*np.cos(i*3),20*i));e=np.maximum(np.abs(q[:,0]),np.abs(q[:,1]))-F(.62)+F(.55)*np.maximum(q[:,2],0);e=np.maximum(e,np.abs(q[:,2]-F(.1))-F(.42))
        d=e if d is None else np.minimum(d,e)
    return (d*F(.8)+F(.03)*noise(p,3,2))*F(KS)
def strang(K,rad,n=5):
    """eine Haarstraehne als duenner Schlauch"""
    K=np.asarray(K,F);m=len(K);T=norm(np.gradient(K,axis=0));A=norm(np.cross(T,V(.2,1,.1)));B_=np.cross(T,A);a=np.arange(n)*2*np.pi/n;v=(K[:,None]+(A[:,None]*np.cos(a)[None,:,None]+B_[:,None]*np.sin(a)[None,:,None])*np.asarray(rad,F)[:,None,None]).reshape(-1,3);v=np.concatenate([v,K[:1],K[-1:]]);f=[]
    for i in range(m-1):
        for j in range(n): k=(j+1)%n;a_,b,c,d=i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j;f+=[(a_,b,c),(a_,c,d)]
    for j in range(n): k=(j+1)%n;f+=[(m*n,k,j),(m*n+1,(m-1)*n+j,(m-1)*n+k)]
    return v.astype(F),np.array(f,np.int32)
def kw_(p): return HO+KR_@(V(*p)*KF*F(KS))
@part('haar','haar','head')
def _():
    """duenne graue Straehnen: kommen unter dem Kronreif hervor, rahmen das Gesicht und fallen vor den Schal"""
    r=np.random.default_rng(12);o=[]
    for sg in(-1,1):
        for c,(x0,L,dx) in enumerate(((4.6,.50,.050),(3.2,.62,.055),(1.6,.55,.045),(-.2,.44,.030),(-2.2,.36,.0),(-4.4,.30,-.03))):
            L=L*(1.06 if sg*(1 if c%2 else -1)>0 else .90)
            for k in range(5):
                x=x0+r.normal(0,.42);y=np.sqrt(max(1-((x+2.)/10.4)**2,.05))*7.6;b=kw_((x,sg*y,6.6));m=kw_((x+.3,sg*(y+.75),1.5));l=L*r.uniform(.66,1.06);t=np.linspace(0,1,17)[:,None];tt=t[:,0]
                e=V(m[0]+dx+r.normal(0,.007),sg*(abs(m[1])+.014+.010*np.sin(c*2.1)+r.normal(0,.006)),b[2]-l);q=(1-t)**2*b+2*t*(1-t)*V(m[0]+dx*.5,m[1]+sg*.018,b[2]-l*.45)+t*t*e;ph=c*1.9+k*.4+sg;w=np.sin(tt*np.pi*.85)*.011
                q=q+np.stack([w*np.sin(tt*8+ph),w*.7*np.cos(tt*6.5+ph*1.4),0*w],-1);o.append(strang(q,.0027*r.uniform(.7,1.4)*(1-tt)**.7*(.6+.4*np.minimum(tt*6,1))+.0005))
    return join(o)
NK=[V(*a) for a in((.115,0,2.10),(.150,0,2.165),(.190,0,2.215),(.232,0,2.255),(.272,0,2.285))]
@sdf('hals','altknochen','neck',(-.02,-.12,2.02),(.36,.12,2.38),.0022)
def _(P): return U(*[vertebra(P,tuple(o),rot(0,48-k*2,0),1.9) for k,o in enumerate(NK)])

@sdf('schlund','under','head',HO-V(.14,.12,.22),HO+V(.14,.12,.10),.0030)
def _(P): p=kcm(P);return U(ell(p,(1.6,0,-4.2),(3.6,3.0,3.6)),ell(p,(1.,0,1.),(4.2,3.6,3.0)))*F(KS)
# ---------- Rumpf: aufgerissener Panzer, Rippen, Kerze innen ----------
LOCH=[(-.175,1.93),(-.10,2.02),(.045,2.045),(.16,2.02),(.225,1.95),(.250,1.82),(.240,1.67),(.210,1.55),(.13,1.525),(.045,1.505),(-.06,1.55),(-.135,1.64),(-.18,1.78)]
# Loch weiter offen wie im Gemaelde: die Rippen sollen auch von schraeg oben zu sehen sein
WEIT=lambda y,z:(.035+(y-.035)*1.27,max(1.500,1.775+(z-1.775)*1.09))
LOCH=[WEIT(*q) for q in LOCH]
def loch(P):
    y,z=P[:,1],P[:,2];d=poly(y,z,LOCH);k=np.stack([y,z,0*z],-1).astype(F)
    d=d+F(.028)*noise(k,13,4)+F(.010)*noise(k,38,5);return np.where(P[:,0]>cxz(z),d,F(.5))
def armloch(P,s): return ln((P-V(.075,s*.375,2.12))*V(1.0,.85,1))-F(.145)
@sdf('brustpanzer','blech','chest',(-.32,-.44,1.44),(.46,.44,2.24),.0026)
def _(P):
    l=loch(P);d=rumpf(P,.010)-F(.050)*np.exp(-np.maximum(l,0)/F(.024))-beulen(P,2);d0=d;z=P[:,2]
    d=schale(d,.018);d=np.maximum(d,-l*F(.75));d=np.maximum(d,np.maximum(F(1.47)-z,z-F(2.20)));d=smax(d,-np.minimum(armloch(P,1),armloch(P,-1)),.004)
    # Lagen: drei uebereinander liegende Platten seitlich
    return d*F(.85)+riss(P,7,3,.05,.006,.22)
@sdf('brustlagen','blech','chest',(-.30,-.46,1.44),(.46,.46,2.16),.0026)
def _(P):
    """geborstene Plattenlagen an den Flanken, uebereinander wie Dachschiefer"""
    y,z=P[:,1],P[:,2];l=loch(P);r=None
    for k,(z0,h) in enumerate(((1.92,.17),(1.79,.17),(1.66,.17),(1.55,.15))):
        n=np.stack([np.arctan2(P[:,1],P[:,0])*2,0*z,0*z+k],-1).astype(F);t=z-F(z0)-F(.018)*noise(n,1.6,k)-F(.004)*noise(n,9,k+3);lap=F(.018)+F(.020)*np.clip(-t/F(h),0,1);d=slab(np.maximum(t,-t-F(h)-F(.034)*np.abs(noise(n,2.6,k+9))-F(.007)*noise(n,16,k)),rumpf(P,.010)-lap,.0110,.004);d=np.maximum(d,F(.040)-l+F(.03)*noise(P,9,k));r=d if r is None else np.minimum(r,d)
    r=smax(r,-np.minimum(armloch(P,1),armloch(P,-1)),.004);return r*F(.85)+riss(P,7,13,.05,.007,.22)+F(.0015)*fbm(P,50,3)
# Splitter: (y,z am Lochrand, Richtung in der Flaeche (Grad, 0 = +y, 90 = oben), Laenge, Breite, Auswaerts)
SPL=[(-.150,1.985,205,.22,.17,.35),(-.17,1.88,222,.17,.13,.50),(-.175,1.76,205,.20,.15,.42),(-.15,1.64,240,.19,.14,.40),(-.09,1.56,75,.15,.12,.35),(.02,1.515,95,.13,.12,.35),(.12,1.525,60,.17,.13,.35),(.20,1.57,-60,.14,.12,.50),(.235,1.70,-35,.18,.15,.45),(.245,1.83,-50,.21,.16,.40),(.215,1.955,-58,.24,.19,.32),(.12,2.035,-105,.19,.18,.30),(.0,2.045,-125,.17,.15,.28),(-.08,2.03,-70,.13,.13,.30)]
SPL=[(*WEIT(y,z),an,L*.74,w*.86,au*1.45) for y,z,an,L,w,au in SPL]
@sdf('panzersplitter','blech','chest',(-.02,-.48,1.36),(.62,.52,2.16),.0022)
def _(P):
    r=np.full(len(P),.3,F)
    for i,(y,z,an,L,w,au) in enumerate(SPL):
        o=V(front(y,z,.012),y,z);n=norm(np.array([rumpf((o+V(*e)*.004)[None],.0)[0]-rumpf((o-V(*e)*.004)[None],.0)[0] for e in((1,0,0),(0,1,0),(0,0,1))]));a=np.radians(an);t=V(0,np.cos(a),np.sin(a));t=norm(t-n*(t@n));u=norm(t+n*au);s=norm(np.cross(n,t));m=np.cross(u,s);m=m if m@n>0 else -m
        q=P-o;k=np.abs(q).max(-1)<.27
        if not k.any(): continue
        q=q[k];x,yy,nn=q@s,q@u,q@m;nn=nn-np.maximum(yy,0)**2/F(L)*F(.30)-F(.012)*(1-np.minimum(np.abs(x)/F(w*.5),1));a=w/2
        vs=[(-a*1.0,-L*.28),(a*1.0,-L*.28),(a*.98,L*.10),(a*.55,L*.25),(a*.66,L*.42),(a*.22,L*.62),(a*.10,L),(-a*.12,L*.66),(-a*.46,L*.52),(-a*.42,L*.30),(-a*.90,L*.18)]
        d=slab(poly(x,yy,vs)+F(.004)*noise(q,40,i),nn,.0085,.0035)*F(.75);r[k]=np.minimum(r[k],d)
    return r+F(.0012)*fbm(P,55,3)
@sdf('halsberge','rand','chest',(-.10,-.33,2.00),(.42,.33,2.24),.0022)
def _(P):
    y,z=P[:,1],P[:,2];l=z-F(2.115)-F(.55)*y*y;d=rumpf(P,.026);b=slab(np.abs(l+F(.010))-F(.026)-F(.004)*noise(P,30,2),d,.0075,.003);b=np.where(P[:,0]>.05,b,.05)
    a=np.round(y/F(.062))*F(.062);return np.minimum(b,np.where(P[:,0]>.05,ell(np.stack([y-a,l+F(.010),d-F(.008)],-1),(0,0,0),(.0085,.0085,.0075)),.05))*F(.85)+F(.0014)*fbm(P,45,3)
def rippe(k,s):
    z0=2.075-.078*k;f=(.62,.74,.82,.86,.88,.86,.80)[k];z1=z0-(.075+.012*k);e=[0,0,5,11,14,17,24][k]*(1.5 if s>0 and k in(2,3) else 1. if s>0 else .55 if k<3 else .75);pts=[]
    for a in np.linspace(176,e,16):
        t=np.radians(a);w=(1-np.cos(np.pi-t))/2;w=(176-a)/176;z=lerp(z0+.03,z1,w**1.15)+.012*np.sin(w*np.pi);zz=np.clip(z,1.5,2.2);A=(np.interp(zz,ZT,AT)-.040);B=(np.interp(zz,ZT,BT)-.075)*(f*.25+.80);pts.append((np.interp(zz,ZT,CXT)+A*np.sign(np.cos(t))*abs(np.cos(t))**.85,s*B*abs(np.sin(t))**.85,z))
    return pts
RIP=[(k,s,rippe(k,s)) for k in range(7) for s in(-1,1)]
@sdf('rippen','altknochen','chest',(-.26,-.40,1.44),(.40,.40,2.16),.0022)
def _(P):
    d=None
    for k,s,pts in RIP:
        r=np.interp(np.arange(16),[0,2,8,13,15],[.021,.018,.0195,.021,.025]).astype(F);q=P.copy();m=np.array(pts);z=None
        e=tube(P*V(1,1,.80),[(a,b,c*.80) for a,b,c in pts],list(r),.004);d=e if d is None else np.minimum(d,e)
    br=tube(P*V(.55,1,1),[(front(0,2.05,-.040)*.55,0,2.05),(front(0,1.98,-.038)*.55,.004,1.98),(front(0,1.93,-.036)*.55,.010,1.93)],[.036,.027,.012],.02)
    d=smin(d,br,.010);e=riss(P,16,31,.05,.004);return d+e+F(.0016)*fbm(P*V(1,1,2),45,3)
@sdf('wirbel','altknochen','spine',(-.36,-.14,1.30),(.16,.14,2.14),.0028)
def _(P): return U(*[vertebra(P,(np.interp(z,ZT,CXT)-np.interp(z,ZT,AT)+.105,0,z),rot(0,10,0),2.3) for z in np.arange(1.46,2.10,.070)])
@sdf('unterkleid','under','chest',(-.36,-.44,1.00),(.40,.44,2.20),.0050)
def _(P):
    z=P[:,2];d=schale(rumpf(P,-.010),.012);d=np.maximum(d,-np.maximum(loch(P)-F(.03),-1+0*z));boden=slab(rumpf(P,-.012),z-F(1.485),.012,.002);return np.maximum(np.minimum(d,boden),np.maximum(F(1.02)-z,z-F(2.18)))
BC=[(.168,.050,1.502,.046,.196)]
@sdf('brustkerze','wax','chest',(-.02,-.10,1.47),(.30,.22,1.78),.0016)
def _(P): return smin(smin(candles(P/F(1.4),[tuple(np.array(BC[0])/1.4)],5)*F(1.4),ell(P,(.13,.05,1.500),(.115,.12,.020)),.02),cyl(P,(.168,.050,1.50),(.168,.050,1.575),.062,.012),.012)+F(.0014)*noise(P,40,3)
def gross(fn,cs,k=1.7): return lambda P:fn(P/F(k),[tuple(np.array(c)/k) for c in cs])*F(k)
@sdf('brustdocht','under','chest',(.11,.00,1.64),(.23,.10,1.76),.0011)
def _(P): return gross(wicks,BC)(P)
@sdf('brustflamme','flame','chest',(.09,-.03,1.66),(.25,.13,1.96),.0016)
def _(P): return gross(flames,[(BC[0][0],BC[0][1],1.676,.042,.040)],1.0)(P)

# ---------- Guertel ----------
def guertz(P): return P[:,2]-F(1.452)+F(.04)*P[:,1]
@sdf('guertel','rand','hips',(-.30,-.38,1.36),(.30,.38,1.56),.0022)
def _(P):
    z=guertz(P);d=rumpf(P,.026);b=slab(np.abs(z)-F(.034),d,.0075,.003);b=np.minimum(b,slab(np.abs(np.abs(z)-F(.029))-F(.006),d-F(.004),.0075,.003));a=np.arctan2(P[:,1],P[:,0]);k=np.round(a/.30);b=np.minimum(b,ell(np.stack([(a-k*F(.30))*F(.28),z,d-F(.007)],-1),(0,0,0),(.011,.011,.009)))
    fu=np.abs((a/F(.60)-np.round(a/F(.60))))*F(.60*.27);return np.maximum(b,-np.maximum(fu-F(.0025),-(d-F(-.004))))*F(.9)+F(.0016)*fbm(P,45,3)
@sdf('guertelleder','altleder','hips',(-.30,-.38,1.30),(.32,.38,1.50),.0024)
def _(P): z=P[:,2]-F(1.398)-F(.10)*P[:,1];d=rumpf(P,.026)+F(.003)*noise(P,12);return slab(np.abs(z)-F(.021),d,.0065,.003)*F(.9)+F(.0016)*fbm(P,50,4)
GO=V(front(.10,1.45,.045),.10,1.448);GRo=basis((1,.12,0))
@sdf('schnalle','rand','hips',GO-V(.05,.08,.07),GO+V(.05,.08,.07),.0014)
def _(P):
    q=(P-GO)@GRo;a=slab(np.abs(box(np.stack([q[:,0],q[:,1],0*q[:,0]],-1),(0,0,0),(.040,.046,1.),.010))-F(.008),q[:,2],.0085,.003);return U(a,cap(q,(-.040,0,.006),(.036,0,.010),.0055,.004))+F(.0010)*fbm(P,60,3)
def vorn_x(y,z,o): return front(y,min(max(z,1.42),2.),o)
KB=[(.0,1.432),(.285,1.440)]
@part('guertelkette','rand','hips')
def _():
    def bo(y0,z0,y1,z1,d,n=40): t=np.linspace(0,1,n);y=y0+(y1-y0)*t;z=z0+(z1-z0)*t-4*d*t*(1-t);return np.array([(front(a,1.42,.062+.010),a,b) for a,b in zip(y,z)],F)
    r=[chain(bo(.0,1.432,.285,1.440,.095),.044,.0062,3)]
    x=front(.285,1.42,.074);r.append(chain(np.array([(x+.012*t,.285+.004*t,1.44-.145*t) for t in np.linspace(0,1,20)],F),.044,.0062,5))
    for y in(.0,.285): xx=front(y,1.42,.052);r.append(mesh(lambda P:np.minimum(np.sqrt((np.sqrt((P[:,1]-F(y))**2+(P[:,2]-F(1.440))**2)-F(.021))**2+(P[:,0]-F(xx+.012))**2)-F(.0062),box(P,(xx-.004,y,1.462),(.014,.013,.016),.005)),(xx-.03,y-.04,1.39),(xx+.04,y+.04,1.50),.0016*DETAIL))
    return join(r)
def gsiegel(o,R,r,k,h=.0013): return place(mesh(lambda q:seal(q/F(r/.022),.022,k)*F(r/.022)+F(.0006)*noise(q,60,k),(-r*1.3,-r*1.3,-.012),(r*1.3,r*1.3,.020),h*DETAIL),o,R)
SV=V(front(.285,1.42,.090),.290,1.262);SRv=basis((1,.45,.05))
@part('siegel','seal','hips')
def _(): return gsiegel(SV,SRv,.046,1)
@part('pergament','parch','hips')
def _(): return join([place(strip_paper(.036,.30-.03*k,k*3+1,90),SV+SRv@V((-.019,.021)[k],-.012,-.010),SRv) for k in(0,1)])

# ---------- Beine ----------
def glied(P,a,b,vorn=(1,0,0)):
    """Laenge t ab a, Winkel um die Achse (0 = vorn, + = links), Abstand zur Achse"""
    a,b=V(*a),V(*b);n=norm(b-a);L=float(np.linalg.norm(b-a));q=P-a;t=q@n;c=q-t[:,None]*n;f=V(*vorn);f=norm(f-n*(f@n));s=np.cross(-n,f);return t,np.arctan2(c@s,c@f),ln(c),L
def kante(an,k,seed,A,fr=2.0): n=np.stack([np.cos(an)*1.3,np.sin(an)*1.3,0*an+k],-1).astype(F);return F(A)*(noise(n,fr,seed)+F(.22)*noise(n,fr*4.1,seed+1))
def schenkel(P,s,reiss):
    h,k=(HIP,KN) if s>0 else (HIPR,KNR);t,an,r,L=glied(P,h,k);R=np.interp(t/L,[0,.3,.7,1.0,1.1],[.190,.180,.152,.140,.142]).astype(F);d=r-R-beulen(P,4);return t,an,d,L
for sd,s in(('L',1),('R',-1)):
    h,k,a=((HIP,KN,AN) if s>0 else (HIPR,KNR,ANR));lo=np.minimum(h,k)-V(.24,.24,.16);hi=np.maximum(h,k)+V(.26,.24,.04)
    def thigh(P,s=s):
        t,an,d,L=schenkel(P,s,0);e=[]
        for j,(t0,t1) in enumerate(((.16,.36),(.31,.50),(.44,L+(.055 if s>0 else .035)))):
            y=t-F(t0);u=t-F(t1)-kante(an,j,5+j,.014 if j<2 or s>0 else .045);lap=F(.006)+F(.018)*np.clip(y/F(t1-t0),0,1)+(F(.012)*np.clip((t-F(L-.05))/F(.08),0,1) if j==2 else 0);e.append(slab(np.maximum(-y,u),d-lap,.0110,.004))
        return U(*e)*F(.85)+riss(P,7,41+s,.05,.007,.22)
    sdf('beinplatten'+sd,'blech','thigh'+sd,lo,hi,.0027)(thigh)
    def thighr(P,s=s):
        t,an,d,L=schenkel(P,s,0);e=[]
        for j,(t0,t1) in enumerate(((.16,.36),(.31,.50),(.44,L+(.055 if s>0 else .035)))):
            u=t-F(t1)-kante(an,j,5+j,.014 if j<2 or s>0 else .045);lap=F(.024)+(F(.012)*np.clip((t-F(L-.05))/F(.08),0,1) if j==2 else 0);e.append(slab(np.abs(u+F(.013))-F(.012),d-lap,.0115,.004))
            k=np.round(an/F(.42))*F(.42);e.append(ell(np.stack([(an-k)*F(.16),u+F(.040),d-lap+F(.003)],-1),(0,0,0),(.0085,.0085,.009)))
        return U(*e)*F(.85)+F(.0016)*fbm(P,45,3)
    sdf('beinrand'+sd,'rand','thigh'+sd,lo,hi,.0024)(thighr)
    sdf('hosen'+sd,'under','thigh'+sd,lo,hi,.0050)(lambda P,h=h,k=k:np.maximum(cap(P,h,k,.158,.105)-F(.004)*noise(P,14),k[2]+F(.03)-P[:,2]))
def tibia(P,k,a):
    k,a=V(*k),V(*a);n=norm(a-k);s=norm(np.cross(n,(1,0,0)));f=np.cross(s,n);s=s if s[1]>0 else -s;f=f if f[0]>0 else -f;o=1 if k[1]>0 else -1
    q=P;d=tube(q,[k+n*.01,k+n*.07,lerp(k,a,.35)+f*.012,lerp(k,a,.7)+f*.004,a-n*.04,a],[.044,.032,.0265,.0245,.028,.034],.03)
    for c in(-1,1): d=smin(d,ell(q,k+s*c*.032+n*.005,(.040,.036,.030)),.022)
    d=smin(d,ell(q,k+n*.055+f*.026,(.018,.018,.030)),.018);kn=k+s*o*.066+n*.045-f*.018
    w=tube(q,[kn,kn+n*.05,lerp(kn,a,.5)+s*o*.030,a+s*o*.040],[.030,.018,.0155,.024],.016);w=smin(w,ell(q,kn,(.030,.028,.026)),.012);return np.minimum(d,w)
@sdf('unterbeinR','altknochen','shinR',V(-.20,-.62,.16),V(.20,-.20,1.00),.0022)
def _(P):
    k=V(*KNR)-V(0,0,.045);d=tibia(P,k,ANR);fe=U(ell(P,k+V(.004,-.036,.055),(.046,.040,.044)),ell(P,k+V(.004,.034,.055),(.046,.040,.044)),cap(P,k+V(0,0,.07),k+V(-.01,.02,.18),.040,.034));ks=ell(P,k+V(.062,0,.050),(.020,.032,.036));return U(d,smin(fe,fe,.01),ks)+F(.0022)*fbm(P*V(1,1,.35),40,4)+riss(P*V(1,1,.4),13,51,.05,.004)
def shin(P,s):
    k,a=(KN,AN) if s>0 else (KNR,ANR);t,an,r,L=glied(P,k,a,(1,.18*s,0));x=t/F(L);R=np.interp(x,[-.05,.12,.35,.62,.86,1.0,1.1],[.128,.132,.140,.126,.112,.116,.124]).astype(F)+F(.014)*np.maximum(-np.cos(an),0)*np.sin(np.clip(x,0,1)*np.pi).astype(F);return t,an,r-R-beulen(P,6),L,x
SLO,SHI=V(-.27,.20,.10),V(.24,.66,1.00)
@sdf('schienbeinL','blech','shinL',SLO,SHI,.0027)
def _(P):
    t,an,d,L,x=shin(P,1);a=schale(d,.018);a=np.maximum(a,np.maximum(F(-.02)-t,t-F(L+.02)));fr=-F(.020)*(1-np.minimum(np.abs(an)/F(.75),1));v=slab(np.maximum(np.abs(an)-F(.80)-F(.10)*noise(P,9,3),np.maximum(F(.10)-t,t-F(L*.93)))*F(.12),d-F(.012)+fr,.0080,.003)
    w=[]
    for j,(t0,t1) in enumerate(((.12,.24),(.22,.34),(.32,.46),(.44,.58))): y=t-F(t0);w.append(slab(np.maximum(np.maximum(-y,t-F(t1)-kante(an,j,9,.010)),(F(1.5)-np.abs(an))*F(.13)),d-F(.004)-F(.016)*np.clip(y/F(t1-t0),0,1),.0100,.004))
    return U(a,v,*w)*F(.85)+riss(P,7,61,.05,.007,.22)
@sdf('schienbeinrandL','rand','shinL',SLO,SHI,.0024)
def _(P):
    t,an,d,L,x=shin(P,1);e=[]
    c=t-F(.045)-F(.055)*np.abs(np.sin(an*.5))-F(.03)*np.maximum(np.cos(an),0);e.append(slab(np.abs(c)-F(.026),d-F(.018),.0110,.004));k=np.round(an/F(.50))*F(.50);e.append(ell(np.stack([(an-k)*F(.14),c,d-F(.029)],-1),(0,0,0),(.012,.012,.010)))      # Kniereif
    g=t-F(L-.045)+F(.050)*np.cos(an);e.append(slab(np.abs(g)-F(.018),d-F(.012)-F(.22)*np.maximum(g,0),.0150,.004))                                                                                    # gespitzter Knoechelrand
    st=slab(np.maximum(np.abs(an-F(1.35))*F(.14)-F(.023),np.maximum(F(.13)-t,t-F(L-.10))),d-F(.024),.0070,.003);e.append(st);e+= [ell(np.stack([(an-F(1.35))*F(.14),t-F(v),d-F(.031)],-1),(0,0,0),(.012,.012,.010)) for v in(.17,L-.14)]
    for v,kp in((.27,.06),(.40,-.05)): y=t-F(v)-F(kp)*(an-F(2.));q=slab(np.abs(y)-F(.015),d-F(.022),.0070,.003);e.append(np.where(np.abs(an)>1.15,q,.03))
    return U(*e)*F(.85)+F(.0016)*fbm(P,45,3)
RLO,RHI=V(-.27,-.66,.10),V(.24,-.18,.66)
def rissrand(P,an): return kante(an,0,17,.060,2.2)+kante(an,2,19,.020,8)
@sdf('stiefelschaftR','blech','shinR',RLO,RHI,.0026)
def _(P):
    t,an,d,L,x=shin(P,-1);z0=F(.285)-rissrand(P,an)+F(.05)*np.maximum(np.cos(an),0);d1=d+F(.004)-F(.024)*np.exp(-np.maximum(t-z0,0)/F(.03));a=np.maximum(schale(d1,.018),np.maximum(z0-t,t-F(L+.02)));v=slab(np.maximum((np.abs(an)-F(.8))*F(.12),np.maximum(z0+F(.05)-t,t-F(L*.93))),d-F(.012)+F(.020)*(1-np.minimum(np.abs(an)/F(.75),1))*-1,.0080,.003);return np.minimum(a,v)*F(.85)+riss(P,7,71,.05,.006,.22)
@sdf('stiefelrandR','rand','shinR',RLO,RHI,.0024)
def _(P): t,an,d,L,x=shin(P,-1);g=t-F(L-.045)+F(.050)*np.cos(an);return slab(np.abs(g)-F(.018),d-F(.012)-F(.22)*np.maximum(g,0),.0150,.004)*F(.85)+F(.0016)*fbm(P,45,3)
@sdf('schaftwachsR','wax','shinR',RLO,RHI,.0020)
def _(P):
    t,an,d,L,x=shin(P,-1);z0=F(.285)-rissrand(P,an)+F(.05)*np.maximum(np.cos(an),0);r=np.random.default_rng(3);e=None
    for a0 in(-1.2,-.75,-.3,.05,.45,.9): l=r.uniform(.03,.11);w=r.uniform(.006,.010);y=t-z0;c=np.sqrt(((an-F(a0))*F(.135))**2+np.maximum(np.maximum(F(.006)-y,y-F(l)),0)**2+(d-F(.006)-F(.020)*np.exp(-np.maximum(y,0)/F(.03)))**2)-F(w)*(1+F(.35)*np.clip(y/F(l),0,1));e=c if e is None else smin(e,c,.006)
    return e*F(.75)
FS=1.72;FW={1:rot(0,0,24),-1:rot(0,0,-24)}
def fussf(P,s):
    a=AN if s>0 else ANR;q=(P-V(a[0]+.010,a[1],0))@FW[s]/F(FS);x,y,z=q.T;y=y*F(s)/F(1.22);top=np.interp(x,[-.085,-.04,.02,.08,.15,.20,.235],[.112,.132,.124,.096,.074,.056,.026]).astype(F);w=np.interp(x,[-.095,-.05,.04,.11,.165,.210,.240],[.036,.046,.050,.060,.060,.046,.012]).astype(F)+F(.003)*(y>0)*(x>.08)
    return x,y,z,top,w
def lamellen(x):
    l=(x-F(-.004))/F(.046);fr=l-np.floor(l);return np.where((x>-.004)&(x<.182),fr,0)
for sd,s in(('L',1),('R',-1)):
    a=AN if s>0 else ANR;lo,hi=V(-.30,a[1]-.32,-.01),V(.46,a[1]+.32,.29)
    def eisen(P,s=s):
        x,y,z,top,w=fussf(P,s);fr=lamellen(x+F(.10)*y*y*8);st=F(.0065)*(1-fr)*(x>-.004)*(x<.182);t=top+st;v=w+st*.8;d=smax(np.abs(y)-v*np.sqrt(np.clip(1-np.clip(z/t,0,1)**2.5*.80,.04,1)),z-t+np.abs(y)*F(.46),.014);d=smax(smax(d,smax(-x-F(.092),x-F(.236),.012),.018),-(z-F(.014)),.003);return d*F(.62*FS)+beulen(P,8)*F(.7)+riss(P,10,81+s,.05,.006)
    sdf('eisenschuh'+sd,'blech','foot'+sd,lo,hi,.0026)(eisen)
    def saum(P,s=s):
        x,y,z,top,w=fussf(P,s);X=x+F(.10)*y*y*8;l=(X-F(-.004))/F(.046);fr=l-np.round(l);t=top+F(.0065);v=w+F(.0060);d=smax(np.abs(y)-v*np.sqrt(np.clip(1-np.clip(z/t,0,1)**2.5*.80,.04,1)),z-t+np.abs(y)*F(.46),.014);d=smax(d,-(z-F(.014)),.003);r=slab(np.abs(fr+F(.07))*F(.046)-F(.0030),d,.0032,.0014);r=np.where((X>-.016)&(X<.19),r,.02)
        w2=np.interp(x,[-.098,-.05,.04,.11,.165,.215,.247],[.038,.050,.050,.063,.065,.052,.016]).astype(F)+F(.003)*(y>0)*(x>.08);d2=np.maximum(np.abs(y)-w2,np.maximum(-x-F(.100),x-F(.245)));so=U(slab(d2,z-F(.0135),.0045,.0018),slab(np.maximum(d2+F(.002),x+F(.012)),z-F(.0065),.0062,.002),slab(np.maximum(d2+F(.002),-(x-F(.035))),z-F(.0085),.0045,.002));return np.minimum(r,so)*F(.8*FS)+F(.0018)*fbm(P,40,3)
    sdf('fussrand'+sd,'rand','foot'+sd,lo,hi,.0024)(saum)
# Hueftplatte rechts (Bild links): Lederriemen haelt eine schwere, eingerissene Platte; links drei Lagen Blattplatten
def hplatte(k):
    a,z,w,h=[(-50,1.330,.270,.300),(-98,1.300,.300,.330),(50,1.300,.250,.330),(98,1.290,.300,.340)][k];t=np.radians(a);o=V(.255*np.cos(t)+.012,.375*np.sin(t),z);n=norm(V(np.cos(t)/.24,np.sin(t)/.36,.9));return o,basis(n),[(-w*.46,h*.5),(-w*.52,h*.08),(-w*.40,-h*.34),(-w*.08,-h*.5),(w*.18,-h*.40),(w*.44,-h*.30),(w*.52,h*.10),(w*.46,h*.5)]
@sdf('hueftplatten','blech','hips',(-.34,-.52,1.04),(.40,.52,1.54),.0025)
def _(P):
    r=[]
    for k in range(4): o,R,vs=hplatte(k);q=(P-o)@R;a,b=plate(q,vs,.014,.22,.018,.014,.0030,.0040,60+k);r.append(a)
    return U(*r)+riss(P,7,91,.05,.006,.22)
@sdf('hueftrand','rand','hips',(-.34,-.52,1.04),(.40,.52,1.56),.0022)
def _(P):
    r=[]
    for k in range(4):
        o,R,vs=hplatte(k);q=(P-o)@R;a,b=plate(q,vs,.014,.22,.018,.014,.0030,.0040,60+k);u,y,n=curved(q,.22);h=vs[0][1];st=slab(np.maximum(np.abs(y-F(h-.050))-F(.022),np.abs(u)-F(abs(vs[1][0])*1.0)),n-F(.013),.0080,.003);r+=[b,st,rivets(q,[(x,h-.050) for x in(-.09,-.03,.03,.09)],.0095,.22,.021)]
    return U(*r)+F(.0014)*fbm(P,45,3)

# ---------- Schulter links: ganzer Sarg ----------
PO=V(.015,.585,2.105);_up=norm(V(.0,-.40,.92));_n=norm(V(.42,.78,.40));_n=norm(_n-_up*(_n@_up));PR=basis(_n,_up)
PVS=coffin(.480,.735,.60,.60,.27)
def pq(P): q=(P-PO)@PR;return q[:,0],q[:,1],q[:,2],q
PLO,PHI=PO-V(.36,.36,.46),PO+V(.36,.36,.44)
@sdf('sargkasten','blech','clavL',PLO,PHI,.0026)
def _(P):
    u,y,n,q=pq(P);d=poly(u,y,PVS)+F(.004)*np.maximum(fbm(q,20,3,2),-.1)*2;k=slab(d+F(.022),n+F(.105),.105,.006);k=np.maximum(k,-np.maximum(d+F(.045),n+F(.030)))
    for t in(-.050,-.115): k=np.maximum(k,-np.maximum(np.abs(n-F(t))-F(.0035),-(d+F(.030))))
    dl=slab(d+F(.004),n-F(.022),.022,.010);dl=smax(dl,-np.maximum(d+F(.050),F(.032)-n),.003)
    # grosser Sprung quer ueber den Deckel, fehlende Ecke
    l=y-F(.02)-F(.9)*u-F(.030)*noise(q,11,3)-F(.012)*noise(q,34,4);sp=np.maximum(np.abs(l)-F(.0050),np.maximum(F(-.0)-n+F(.004),np.abs(u)-F(.15)));l2=u-F(.02)-F(.030)*noise(q,12,8)-F(.010)*noise(q,36,9);sp=np.minimum(sp,np.maximum(np.abs(l2)-F(.0045),np.maximum(-n+F(.006),np.abs(y+F(.08))-F(.17))))
    r=smax(np.minimum(k,dl),-sp,.003);r=smax(r,-ell(q,(-.20,.12,.02),(.030,.045,.05)),.004);return r+beulen(P,9)*F(.8)+riss(P,8,101,.055,.008,.1)
@sdf('sargbeschlag','rand','clavL',PLO,PHI,.0024)
def _(P):
    u,y,n,q=pq(P);d=poly(u,y,PVS);w=F(.003)*np.maximum(fbm(q,28,3,5),-.1)*2;e=slab(np.abs(d+F(.014)+w)-F(.014),n-F(.030),.021,.006);i=slab(np.abs(d+F(.056))-F(.006),n-F(.037),.010,.004);bruchkante=np.abs(y-F(.055)-F(.05)*noise(q,14,2))-F(.05);i=np.where(u>0,i,np.maximum(i,-bruchkante))
    b=slab(np.maximum(np.abs(y+F(.200))-F(.026),d-F(.014)),n+F(.078),.143,.006);b=np.maximum(b,-slab(d+F(.004),n+F(.090),.130,.001))
    c=np.abs(y-F(.115)-F(.55)*(u-F(.05)))-F(.024);c=slab(np.maximum(np.maximum(c,d-F(.012)),F(-.055)-u+F(.022)*noise(q,40,3)),n-F(.050),.011,.004)
    c2=slab(np.maximum(np.maximum(np.abs(y-F(.115)-F(.55)*(u-F(.05)))-F(.024),np.abs(d)-F(.014)),F(.05)-u),n+F(.050),.105,.005)
    pts=[(x,-.200) for x in(-.135,-.050,.050,.135)];r=[e,i,b,c,c2,rivets(q,pts,.0125,0,.066),rivets(q,[(.05,.115),(.13,.160)],.0125,0,.062)]
    r.append(rivets(np.stack([n+F(.055),y,np.abs(u)],-1),[(0,-.200)],.012,0,.165))
    return U(*r)*F(.95)+F(.0016)*fbm(P,42,3)
@sdf('oberarmlagen','blech','armL',V(-.16,.44,1.60),V(.20,.82,1.96),.0024)
def _(P):
    t,an,r,L=glied(P,SH,EL_);e=[]
    for j,(a,b,R) in enumerate(((.24,.40,.105),(.36,.475,.098))): y=t-F(a);e.append(slab(np.maximum(-y,t-F(b)-kante(an,j,3+j,.018)),r-F(R)-F(.022)*np.clip(y/F(b-a),0,1)-beulen(P,3),.0070,.003));e.append(slab(np.abs(t-F(b)-kante(an,j,3+j,.018)+F(.012))-F(.010),r-F(R+.024)-beulen(P,3),.0100,.004))
    return U(*e)*F(.85)+riss(P,9,111,.05,.004)

# ---------- Arme: blanke Knochen ----------
def humerus(P,s,e,innen):
    m=(V(*s)+V(*e))/2;k=F(1.28);n=norm(V(*e)-V(*s));L=float(np.linalg.norm(V(*e)-V(*s)));return humerus0((P-m)/k+m,tuple(m-n*(L/2/k)),tuple(m+n*(L/2/k)),innen)*k
def humerus0(P,s,e,innen):
    """innen: Richtung zum Koerper"""
    s,e=V(*s),V(*e);n=norm(e-s);i=V(*innen);i=norm(i-n*(i@n));f=np.cross(n,i);f=f if f[0]>0 else -f
    d=tube(P,[s+n*.02,s+n*.09-i*.006,lerp(s,e,.35)-i*.008+f*.006,lerp(s,e,.62)-i*.002+f*.010,lerp(s,e,.85),e-n*.02],[.046,.037,.029,.0265,.031,.036],.03)
    d=smin(d,ell(P,s+i*.036-n*.012,(.052,.050,.050)),.018);d=smin(d,ell(P,s-i*.030+n*.012,(.034,.036,.040)),.022);d=smin(d,ell(P,s+f*.034+n*.020,(.022,.022,.032)),.018)
    d=smax(d,-tube(P,[s+f*.052-i*.010-n*.02,s+f*.046-i*.008+n*.12],.011),.012)
    for c in(-1,1): d=smin(d,ell(P,e+i*c*.046-n*.012,(.032,.030,.034)),.020)
    d=smin(d,cyl(P,e-i*.042+n*.012,e+i*.042+n*.012,.031,.012),.014);return smax(d,-ell(P,e-f*.044-n*.020,(.022,.022,.026)),.012)
def unterarm(P,e,w,innen):
    m=(V(*e)+V(*w))/2;k=F(1.28);n=norm(V(*w)-V(*e));L=float(np.linalg.norm(V(*w)-V(*e)));return unterarm0((P-m)/k+m,tuple(m-n*(L/2/k)),tuple(m+n*(L/2/k)),innen)*k
def unterarm0(P,e,w,innen):
    e,w=V(*e),V(*w);n=norm(w-e);i=V(*innen);i=norm(i-n*(i@n));f=np.cross(n,i);f=f if f[0]>0 else -f;a=e+n*.034;b=w-n*.012
    ul=tube(P,[a+i*.016,a+i*.020+n*.09,lerp(a,b,.5)+i*.032,b+i*.026-n*.05,b+i*.026],[.036,.027,.0195,.017,.022],.020);ul=smin(ul,ell(P,e-f*.030+i*.012+n*.004,(.030,.030,.036)),.018)
    ra=tube(P,[a-i*.030+n*.005,a-i*.026+n*.06,lerp(a,b,.5)-i*.036,b-i*.026-n*.06,b-i*.020],[.027,.0175,.019,.024,.035],.018);ra=smin(ra,cyl(P,a-i*.030-n*.004,a-i*.030+n*.020,.031,.008),.010);d=np.minimum(ul,ra)
    for c in range(4): d=np.minimum(d,ell(P,w+n*(.010+.010*(c%2))+i*(.033-.022*c),(.019,.019,.017)))
    return d
def knarbe(P,s): return F(.0020)*fbm(P,34,4,s)+riss(P*V(1,1,.5),12,s+121,.045,.004)
for sd,s,e,w in(('L',SH,EL_,WR),('R',SR,ER,WRr)):
    k=1 if sd=='L' else -1
    sdf('oberarm'+sd,'altknochen','arm'+sd,np.minimum(s,e)-.15,np.maximum(s,e)+.15,.0021)(lambda P,s=s,e=e,k=k:humerus(P,s,e,(0,-k,.1))+knarbe(P,3))
    sdf('unterarm'+sd,'altknochen','fore'+sd,np.minimum(e,w)-.14,np.maximum(e,w)+.14,.0021)(lambda P,e=e,w=w,k=k:unterarm(P,e,w,(.45,-k,0))+knarbe(P,5))
@sdf('schluesselbein','altknochen','chest',(-.16,-.58,2.10),(.24,-.06,2.42),.0022)
def _(P):
    d=tube(P,[(.205,-.10,2.100),(.205,-.20,2.140),(.155,-.32,2.215),(.075,-.42,2.315),(.035,-.480,2.345)],[.032,.022,.021,.026,.030],.02);a=tube(P,[(-.115,-.26,2.16),(-.090,-.36,2.27),(-.030,-.46,2.340),(.035,-.500,2.345)],[.020,.022,.028,.026],.02);bl=ell(P,(-.10,-.30,2.10),(.030,.12,.17),rot(0,10,-20));g=ell(P,(.01,-.405,2.25),(.045,.030,.055));c=tube(P,[(-.01,-.39,2.29),(.07,-.395,2.30),(.105,-.42,2.275)],[.022,.018,.017],.01);return SU(.014,d,a,bl,g,c)+knarbe(P,9)
for sd,W,R in(('L',V(*WR),FL),('R',V(*WRr),FRr)): sdf('hand'+sd,'altknochen','hand'+sd,W-.30,W+.30,.0018)(lambda P,W=W,R=R:fist((P-W)@R,HS,.0205,1.28)+F(.0012)*fbm(P,60,3))

# ---------- Hammer: Grabstein, lokal x hoch (Steinlaenge), y Stiel, z vorn ----------
_u=V(-.26,0,1.);_u=norm(_u-HD*(_u@HD));_f=np.cross(HD,_u);_f=_f if _f[0]>0 else -_f;HF=np.stack([_u,HD,_f],-1).astype(F)
def hm(P): return (P-GR_)@HF
YM=LG+.405;SB,SL,ST=.250,.770,.150                     # Stein: halbe Breite, Laenge, halbe Dicke
def steinform(x,y,o=0.):
    """Grabstein-Umriss: breiter Sockel unten, Rundbogen mit Schultern oben"""
    u=np.abs(y-F(YM));w=F(SB-.012-o);b=np.maximum(u-w,np.maximum(-x-F(SL/2),x-F(SL/2-.215)));a=np.sqrt(u*u+(x-F(SL/2-.215))**2)-F(.205-o);return np.minimum(b+0*x,a)+0*x
HC=HF@V(0,YM,0)+GR_;HLO,HHI=HC-V(.36,.42,.52),HC+V(.36,.42,.52)
@sdf('grabstein','grabstein','itemR',HLO,HHI,.0032)
def _(P):
    q=hm(P);x,y,z=q.T;d=steinform(x,y)+F(.010)*np.maximum(fbm(q,16,3,3),0)+F(.004)*noise(q,45,4);b=slab(d,z,ST,.016)
    f=np.abs(z)-F(ST);i=steinform(x,y,.055);i=np.maximum(i,-x-F(SL/2-.115));b=smax(b,-np.maximum(i,-f-F(.020)),.004)                                     # vertieftes Feld
    cx,cy=-(y-F(YM)),x-F(.170);c=poly(cx,cy,coffin(.150,.255));b=smin(b,slab(c,f+F(.013)-F(.010)*np.clip(-c/F(.02),0,1),.013,.003),.002)                                                                              # glatter Sarg als Relief: Krone und duenne Linien sahen aus der Spielkamera wie eine Hand aus
    r=None
    for k in range(3): xx=-.045-.052*k;e=np.maximum(np.abs(x-F(xx))-F(.0065)-F(.004)*np.sign(noise(q*V(1,1,0),34,k)),np.abs(y-F(YM))-F(.13-.02*k));r=e if r is None else np.minimum(r,e)                          # verwitterte Schriftzeilen
    b=np.maximum(b,-np.maximum(np.maximum(r,-noise(q*V(.2,1,0),60,7)*F(.03)-F(.005)),-f-F(.030)))
    so=slab(np.maximum(np.abs(y-F(YM))-F(SB+.016),np.abs(x+F(SL/2-.050))-F(.050)),z,ST+.020,.012);b=np.minimum(b,so+F(.008)*np.maximum(fbm(q,18,3,5),0))                                                          # Sockel
    l=(y-F(YM))-F(.03)+F(.55)*(x+F(.10))-F(.05)*noise(q,7,3)-F(.016)*noise(q,24,4);sp=np.maximum(np.abs(l)-F(.0065)*np.clip((F(.06)-x)*8,0,1.6),np.maximum(x-F(.06),-f-F(.055)));b=smax(b,-sp,.004)                       # Spalt
    for o,rr in(((.330,YM+.185,.10),(.10,.075,.11)),((-.345,YM+.255,.12),(.085,.070,.09)),((-.38,YM-.24,-.12),(.07,.06,.10)),((.05,YM+.262,.14),(.06,.022,.035))): b=smax(b,-(ell(q,o,rr)+F(.014)*noise(q,26,6)),.004)
    return b*F(.9)+F(.0030)*fbm(P,22,4,2)+riss(P,6,131,.05,.008,.1)
@sdf('steinband','rand','itemR',HLO,HHI,.0026)
def _(P):
    q=hm(P);x,y,z=q.T;s=slab(steinform(x,y),z,ST,.016);b=[]
    for xx,h,kp in((.030,.034,.0),(-.225,.030,.0)):
        c=np.abs(x-F(xx))-F(h)-F(.002)*noise(q,20,3);b.append(np.maximum(slab(c,s-F(.007),.0105,.004),-(s+F(.004))));b.append(np.maximum(slab(np.abs(c+F(.006))-F(.006),s-F(.012),.0105,.004),-(s+F(.004))))
    pts=[(xx,YM+k) for xx in(.030,-.225) for k in(-.19,-.065,.065,.19)];b.append(rivets(np.stack([x,y,np.abs(z)-F(ST+.017)],-1),pts,.0165));b.append(rivets(np.stack([x,z,np.abs(y-F(YM))-F(SB+.004)],-1),[(xx,k) for xx in(.030,-.225) for k in(-.08,.08)],.0165))
    m=slab(np.maximum(np.abs(x)-F(.085),np.abs(z)-F(.085)),y-F(YM-SB-.012),.022,.008);rr=np.sqrt(x*x+z*z);b+=[m,slab(np.abs(y-F(YM-SB-.055))-F(.030),rr-F(.052),.016,.006)]
    return U(*b)*F(.9)+F(.0018)*fbm(P,38,3)
YB=-.315
@sdf('stiel','altleder','itemR',np.minimum(GR_+HD*(YB-.06),GR_+HD*YM)-.10,np.maximum(GR_+HD*(YB-.06),GR_+HD*YM)+.10,.0024)
def _(P):
    q=hm(P);x,y,z=q.T;r=np.sqrt(x*x+z*z);a=np.arctan2(z,x);s=np.mod(y+a*F(.062/6.2832),.062)/F(.062);d=r-F(.0405)-F(.0050)*np.clip(s*6,0,1)*np.clip((1-s)*3,0,1)-F(.0025)*noise(q,16,3);return np.maximum(d,np.maximum(F(YB)-y,y-F(YM-SB)))*F(.85)+F(.0018)*fbm(P*V(1,1,1),45,4)
@sdf('stielringe','rand','itemR',np.minimum(GR_+HD*(YB-.12),GR_+HD*YM)-.12,np.maximum(GR_+HD*(YB-.12),GR_+HD*YM)+.12,.0022)
def _(P):
    q=hm(P);x,y,z=q.T;r=np.sqrt(x*x+z*z);b=[]
    for v,h in((.165,.026),(.350,.026),(.545,.026),(.690,.030),(.775,.012),(-.165,.018)): b.append(np.maximum(slab(np.abs(y-F(v))-F(h),r-F(.048),.0095,.004),-(r-F(.036))))
    for v in(.165,.350,.545,.690): b.append(ell(np.stack([x,y-F(v),z],-1),(.012,0,.057),(.011,.011,.009)))
    a=np.arctan2(z,x);k=np.pi/4;h8=r*np.cos(np.mod(a+k/2,k)-k/2);po=slab(np.abs(y-F(YB+.012))-F(.034),h8-F(.055),.0170,.006);po=np.maximum(np.abs(y-F(YB+.012))-F(.034),h8-F(.072));kn=np.maximum(h8-F(.060)-F(.55)*(y-F(YB-.022)),np.maximum(F(YB-.075)-y,y-F(YB)));b+=[smax(po,h8+np.abs(y-F(YB+.012))-F(.098),.003),kn]
    return U(*b)*F(.85)+F(.0020)*fbm(P,40,3)+riss(P,12,141,.05,.004)

# ---------- Gruft: niedriger und breiter als gemalt ----------
CX0,CX1=-.065,-.490;CD=CX0-CX1;ZE,ZD,ZS=2.435,2.775,2.405              # Traufe, First, Kerzensims
CO=[(-.315,1.86),(.315,1.86),(.470,ZE),(.325,ZD),(-.325,ZD),(-.470,ZE)]
def cr(P):
    """Tiefe ab Vorderkante. Der Stein verjuengt sich nach oben (Seitenansicht) und nach hinten; unter dem Tuch laeuft die Rueckwand nach innen"""
    x,y,z=P.T;h=np.clip((z-F(ZE-.06))/F(ZD-ZE+.06),0,1.15);x0=F(CX0)-F(.045)*h;x1=F(CX1)+F(.125)*h;t=(x0-x)/(x0-x1)*F(CD);k=np.clip(t/F(CD),0,1)
    y=y*(1+F(.10)*k);z=z+F(.050)*k*np.clip((z-F(ZE-.10))/F(ZD-ZE+.10),0,1.2);return np.where(t>.05,F(.05)+(t-F(.05))/(1-F(.75)*np.clip(F(2.28)-z,0,.42)),t),y,z
def oc(y,z): return poly(y,z,CO)
def quader(a,b,w,h,seed):
    """Fugen eines Mauerverbands in der Ebene (a, b): Abstand zur Fuge"""
    r=np.floor(b/F(h));v=b-r*F(h);j=F(.5)*np.mod(r,2)*F(w)+F(.02)*np.sin(r*3.1+seed);u=np.mod(a+j,w);return np.minimum(np.minimum(v,F(h)-v),np.minimum(u,F(w)-u))
CLO,CHI=V(-.62,-.58,1.84),V(.02,.58,2.94)
@sdf('gruftmauer','gruft','chest',CLO,CHI,.0032)
def _(P):
    t,y,z=cr(P);c=oc(y,z)-F(.020);kn=np.maximum(np.abs(c),np.minimum(np.abs(t),np.abs(t-F(CD))));c=c+F(.010)*noise(P,5,31)+F(.0045)*noise(P,17,32)
    d=slab(c,t-CD/2,CD/2-.004,.020)+F(.030)*np.maximum(noise(P,8,33)-F(.12),0)*np.exp(-(kn/F(.055))**2)+F(.016)*np.maximum(noise(P,21,34)-F(.2),0)*np.exp(-(kn/F(.035))**2);n=oc(y,z)+F(.062)+F(.004)*noise(P,14,3)      # ein Block, Kanten verwittert und ausgebrochen
    ni=np.maximum(np.maximum(n,t-F(.235)),F(ZS)-z);nh=np.maximum(np.maximum(n,F(CD-.165)-t),F(ZS-.02)+F(.05)*np.abs(y-F(.03))-F(.02)+F(.018)*noise(P,13,5)-z);d=smax(smax(d,-ni,.006),-nh,.006)
    duenn=np.clip(n/F(.02)+1,.15,1)      # die duenne Rueckwand der Nische darf nicht durchbrechen
    q=P+F(.030)*np.stack([noise(P,7,41+k) for k in range(3)],-1)+F(.009)*np.stack([noise(P,24,45+k) for k in range(3)],-1)                      # wenige lange Spruenge statt Fugen
    for (nx,ny,nz),o,m,rr in(((.75,.25,.60),2.42*.60-.30*.75+.10,(-.28,.45,2.52),.30),((-.55,.35,.75),2.60*.75+.30*.55+.12,(-.30,.40,2.60),.22),((.65,-.30,.68),2.55*.68-.28*.65+.10,(-.28,-.42,2.55),.32),((-.30,-.2,.93),2.36*.93+.09,(-.30,-.45,2.36),.24),((.2,.95,.25),2.6*.25-.06,(-.28,0,2.72),.34)):
        n_=norm(V(nx,ny,nz));e=np.abs(q@n_-F(o/float(np.sqrt(nx*nx+ny*ny+nz*nz))));l=ln(P-V(*m));d=d+F(.016)*duenn*np.exp(-(e/(F(.0048)*np.clip(1.3-l/F(rr),.05,1)))**2)*(l<F(rr*1.25))
    return d*F(.80)+F(.0065)*fbm(P,9,5,4)+F(.0030)*np.maximum(noise(P,40,8)-F(.35),0)+riss(P,4.2,151,.026,.009,.10)*duenn
@sdf('gruftrahmen','rand','chest',CLO,CHI,.0026)
def _(P):
    t,y,z=cr(P);c=oc(y,z);w=F(.004)*np.maximum(fbm(P,20,3,3),-.1)*2;r=None;ob=F(ZE-.012)-z
    for q in(t,t-F(CD)):
        e=slab(np.maximum(np.abs(c-F(.012)+w)-F(.030),ob),q,.026,.007);i=slab(np.abs(c+F(.052))-F(.0095),q,.016,.005);un=slab(np.abs(c+F(.012))-F(.020),q,.012,.005);b=U(e,i,un);r=b if r is None else np.minimum(r,b)
    tr=slab(np.maximum(np.abs(np.abs(y)-F(.486))-F(.028),np.abs(z-F(ZE-.004))-F(.021)),t-F(CD/2),CD/2+.030,.007);fi=slab(np.maximum(np.abs(np.abs(y)-F(.328))-F(.016),np.abs(z-F(ZD+.022))-F(.018)),t-F(CD/2),CD/2+.022,.006)
    k=np.stack([y,z,np.abs(t-F(CD/2))-F(CD/2+.026)],-1);nv=rivets(k,[(s*lerp(.470,.325,v),lerp(ZE,ZD,v)) for s in(-1,1) for v in(.12,.5,.88)]+[(v,ZD+.008) for v in(-.2,0,.2)],.0105);fu=np.abs(np.mod(z*F(1)+np.abs(y)*F(.6),.135)-F(.067))-F(.0025)
    return U(np.maximum(r,-np.maximum(fu,-(np.abs(t-F(CD/2))-F(CD/2+.020)))),tr,fi,nv)*F(.88)+F(.0024)*fbm(P,34,3)
HZ=-.052;FIN=[(CX0-.052,y,h) for y,h in((-.310,.105),(-.200,.118),(-.070,.140),(.070,.142),(.200,.116),(.310,.105))]+[(CX1+.142,y*.90,h) for y,h in((-.310,.100),(-.160,.120),(0,.142),(.160,.122),(.310,.100))]
@sdf('gruftspitzen','rand','chest',(-.56,-.38,2.68),(-.01,.38,2.98),.0019)
def _(P):
    d=None
    for i,(x,y,h) in enumerate(FIN):
        zz=F(0 if i<6 else HZ);m=np.abs(P-V(x,y,ZD+.09+zz)).max(-1);q=(P-V(x,y,ZD+.018+zz))@rot(3*np.sin(i*2.1),4*np.cos(i*3.3),45);z=q[:,2];a=np.maximum(np.abs(q[:,0]),np.abs(q[:,1]));R=np.interp(z,[0,.010,.016,h*.45,h*.50,h*.56,h*.60,h*.72,h],[.022,.020,.0125,.0100,.0165,.0165,.0115,.0215,.001]).astype(F);e=np.maximum((a-R)*F(.75),np.maximum(-z-F(.01),z-F(h)));e=np.where(m<.16,e,m-F(.10));d=e if d is None else np.minimum(d,e)
    return d+F(.0010)*fbm(P,55,3)
CF=[(-.120,-.300,ZS,.0265,.075),(-.150,-.225,ZS,.0265,.155),(-.110,-.170,ZS,.020,.055),(-.125,.225,ZS,.0275,.165),(-.150,.305,ZS,.0275,.105),(-.105,.170,ZS,.0200,.070)]
CB_=[(CX1+.085,.225,ZS-.005,.0300,.105),(CX1+.080,.125,ZS-.018,.0230,.060),(CX1+.080,-.145,ZS-.018,.0270,.075),(CX1+.090,-.235,ZS-.004,.0300,.140),(CX1+.070,-.310,ZS,.0220,.055)]
def nah(P,cs,fn,pad=.12):
    c=np.array(cs);lo=c[:,:3].min(0)-pad;hi=np.array([c[:,0].max(),c[:,1].max(),(c[:,2]+c[:,4]).max()])+pad;q=np.maximum(np.maximum(lo.astype(F)-P,P-hi.astype(F)),0);d=ln(q)+F(.03);m=d<F(.0301)
    if m.any(): d[m]=fn(P[m],cs)
    return d
def gruppen(P,fn): return U(nah(P,CF[:3],fn),nah(P,CF[3:],fn),nah(P,CB_[:2],fn),nah(P,CB_[2:],fn))
@sdf('gruftkerzen','wax','chest',(-.62,-.42,2.10),(.02,.42,2.92),.0018)
def _(P):
    d=gruppen(P,lambda p,c:candles(p,c,3));r=np.random.default_rng(5)
    # Wachs in ungleichen Zungen: eine breite, daneben ein einzelner langer Lauf. Fuenf gleiche nebeneinander sahen von oben wie eine Knochenhand aus
    def lauf(ys,x,z0):
        e=None;sg=np.sign(x+.28)
        for yy,l,w in ys: c=tube(P,[(x-.02*sg,yy,z0+.006),(x+.004*sg,yy,z0),(x+.006*sg,yy+.004,z0-l*.55),(x+.005*sg,yy+.002,z0-l)],[w*1.25,w*1.15,w*.72,w*.80]);e=c if e is None else smin(e,c,.022)
        return e
    L=[lauf(((-.318,.105,.015),(-.283,.050,.017),(-.215,.020,.014),(.200,.022,.015),(.262,.048,.018),(.312,.115,.015)),CX0+.010,ZS),lauf(((.272,.170,.015),(.240,.090,.018),(.198,.040,.018),(-.150,.030,.017),(-.205,.115,.018),(-.238,.060,.018),(-.292,.200,.015)),CX1-.010,ZS-.010),lauf(((-.085,.085,.012),(-.060,.030,.012),(.055,.045,.013)),CX0-.020,ZD+.030),lauf(((-.14,.070,.012),(.11,.030,.013)),CX1+.108,ZD-.020)]
    pf=slab(np.maximum(np.abs(np.abs(P[:,1])-F(.240))-F(.105)-F(.02)*noise(P,20),0*P[:,0]-1),P[:,2]-F(ZS+.002),.0065,.003);t=cr(P)[0];pf=np.maximum(pf,np.minimum(np.abs(t-F(.055))-F(.062),np.abs(t-F(CD-.070))-F(.075)));return smin(smin(d,U(*L),.008),pf,.012)+F(.0010)*noise(P,45,3)
@sdf('gruftdocht','under','chest',(-.55,-.36,2.44),(-.05,.36,2.66),.0013)
def _(P): return gruppen(P,wicks)
@sdf('gruftflammen','flame','chest',(-.56,-.38,2.44),(-.04,.38,2.76),.0018)
def _(P): return gruppen(P,flames)
@sdf('traeger','rand','chest',(-.34,-.34,1.80),(.06,.34,2.30),.0040)
def _(P): q=P.copy();q[:,1]=np.abs(q[:,1]);return U(box(q,(-.13,.17,2.12),(.08,.03,.03),.006),box(q,(-.17,.17,1.92),(.09,.03,.03),.006))+F(.002)*fbm(P,30,3)

# ---------- Tuch ----------
def koll(o=.02,bein=True):
    def fn(P):
        t,y,z=cr(P);d=np.minimum(rumpf(P,o),slab(oc(y,z)-F(.040),t-F(CD/2),CD/2+.02)-F(o));q=P.copy();q[:,1]=np.abs(q[:,1]);d=np.minimum(d,U(cap(q,(.02,.36,2.23),(-.02,.42,2.18),.105+o),cap(q,HIP,KN,.200+o,.175+o),cap(q,KN,AN,.170+o,.150+o)));return d
    return baked(fn,(-1.0,-1.0,-.05),(.75,1.0,2.7),.016)
def zack_(x): return np.abs((x%1)-.5)*2
def fetzen(nu,nv,seed,tief=.30,zack=7,holes=.50,spitz=0.,ein=.0,rand=.012):
    """Zerfetzter Saum: spitze Zungen, daran kleinere Zungen, Fransen und Widerhaken"""
    U_,T=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');p=np.stack([U_*zack,T*0,T*0],-1).astype(F);q=np.stack([U_*zack*1.1,T*7,T*0],-1).astype(F);ph=U_*zack+.7*noise(p,.6,seed);w=.10*noise(q,2.6,seed+11)
    b=tief*(.50*zack_(ph+w)**1.1*(.62+.38*noise(p,.8,seed+3))+.26*(.5+.5*noise(p,1.1,seed+1))+.20*zack_(ph*2.63+w*2+.3)+.11*zack_(ph*6.1+w*3)+.05*zack_(ph*14.3))+spitz*np.abs(U_-.5)*2+tief*.10*noise(q,4.5,seed+12);m=T<1-np.clip(b,0,.92)
    sl=np.abs(ph-np.round(ph)+w*.5)<.030*np.clip((T-(1-tief*1.5))*4,0,1.6);e=np.minimum(U_,1-U_);m&=e>(rand+ein*T)*(1+np.abs(noise(q,1.6,seed+8))*2)*np.clip(T*4,0,1)
    return m&~sl&~((fbm(q*V(1,.55,1),1.6,3,seed+4)>holes)&(T>.35))
def tuch(X,pin,col,k,seed,mask,th=.0055,**kw):
    Z=finish(drape(X,pin,col,seed=seed,**kw),k,seed);m=mask(Z) if callable(mask) else fetzen(Z.shape[0],Z.shape[1],seed,**mask);return sheet(*glatt(Z,inseln(m)),th)
def falten(ph,t,seed):
    """0 im scharfen Tal, 1 auf dem runden Ruecken; jede Falte eigene Staerke, unten Nebenfalten"""
    ph=ph+.32*noise(np.stack([ph*.55,t*1.3,0*t],-1).astype(F),1.,seed)+.05*noise(np.stack([ph*1.5,t*4,0*t],-1).astype(F),1.,seed+3);k=np.floor(ph);g=.62+.38*noise(np.stack([k*3.7,t*.9,0*t],-1).astype(F),1.,seed+1)
    f=np.abs(np.sin(np.pi*ph))**.72*g;n=np.abs(np.sin(np.pi*(ph*2.37+.3)))**.8;return f*(.86-.22*sstep(.2,.7,t))+n*(.10+.26*sstep(.1,.8,t))*(.6+.4*noise(np.stack([ph*.8,t*2,0*t],-1).astype(F),1.,seed+5))
def legen(X,seed,mask,col=None,th=.0055,fein=.0022,runden=5):
    """fertige Flaeche: aus dem Koerper schieben, feine Webfalten, zerfetzen"""
    X=X.astype(F);n,v=X.shape[:2]
    if col is not None:
        for _ in range(runden):
            q=X.reshape(-1,3);e=col(q);m=np.nonzero(e<0)[0]
            if not len(m): break
            q[m]-=grad(col,q[m],.012)*e[m][:,None]
            from scipy.ndimage import uniform_filter
            Y=np.stack([uniform_filter(X[...,k],5,mode='nearest') for k in range(3)],-1);h=np.zeros(n*v,F);h[m]=1;h=uniform_filter(h.reshape(n,v),9)[...,None];X=lerp(X,Y,np.clip(h*1.5,0,1)).astype(F)
    N=norm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1)));X=X+N*(F(fein)*fbm(X*V(1,1,.6),32,4,seed)+F(.0016)*noise(X*V(1,1,.35),70,seed+2))[...,None];m=mask(X) if callable(mask) else fetzen(n,v,seed,**mask);return sheet(*glatt(X,inseln(m)),th)
def netz(b,h,s=.0050): k=s*DETAIL**.65;return g2(int(b/k),int(h/k))
def huelle(a,o=0.):
    """Grundriss des Umhangs oben: um Schultern und Gruft"""
    return -.085+(.400+o)*np.sign(np.cos(a))*np.abs(np.cos(a))**.62,(.450+o)*np.sign(np.sin(a))*np.abs(np.sin(a))**.62
def umhang(a0,a1,z0,L,seed,o,mask,weit=.20,amp=.075,nf=11.,hinten=.05,oben=.30,fs=3,col=1):
    u,t=netz(np.radians(a1-a0)*.62,L);a=np.radians(lerp(a0,a1,u));x,y=huelle(a,o);f=falten(a*nf/np.pi,t*L/2.1,fs);w=weit*t**1.1;h=amp*(oben+(1-oben)*np.clip(t*L/1.4,0,1)**.8)*f
    X=np.stack([x+np.cos(a)*(w*hinten/.20+h),y+np.sin(a)*(w+h),z0-L*t+0*a],-1);X[...,2]=np.maximum(X[...,2],.02);return legen(X,seed,mask,koll(.012) if col else None)
@part('umhang','purpur','capeA')
def _(): return umhang(92,268,2.16,2.27,11,-.015,dict(tief=.34,zack=9,holes=.42),.215)
@part('umhangmitte','purpur','capeA')
def _(): return umhang(97,263,2.17,1.60,27,.012,dict(tief=.56,zack=8,holes=.40),.180)
@part('umhangoben','purpur','capeA')
def _(): return umhang(100,260,2.18,1.02,35,.038,dict(tief=.66,zack=9,holes=.42),.130)
def wulst(P,k):
    """Kapuzenring um den Hals: vorn tief unter dem Kinn, hinten hoch vor der Gruft"""
    cx,rx,ry,zc,dz,w,ph=[(.150,.180,.190,2.285,.150,.030,.0),(.140,.200,.220,2.278,.165,.034,1.7),(.132,.212,.258,2.235,.115,.034,3.1),(.100,.185,.330,2.262,.110,.038,4.4),(.120,.222,.240,2.200,.090,.028,2.2)][k]      # rund 28 Prozent duenner, vorn hoeher
    a=np.arctan2(P[:,1]/F(ry),(P[:,0]-F(cx))/F(rx));c,s=np.cos(a),np.sin(a);f=np.stack([c*1.6,s*1.6,0*a+k*3],-1).astype(F);R=1+F(.05)*noise(f,1.4,k+4);px,py=F(cx)+F(rx)*c*R,F(ry)*s*R;pz=F(zc)-F(dz)*c-F(.045 if k<2 else .015)*np.maximum(c,0)**10+F(.018)*noise(f,1.2,k);nx,ny=c/F(rx),s/F(ry);l=np.sqrt(nx*nx+ny*ny);dr=(P[:,0]-px)*nx/l+(P[:,1]-py)*ny/l;dz_=P[:,2]-pz;th=np.arctan2(dz_,dr)
    fo=F(.0100)*np.sin(th*3+a*2.2+ph)+F(.0085)*np.sin(th*5-a*3+2*ph)+F(.0045)*noise(np.stack([th*1.2,c*5,s*5],-1).astype(F),1.5,k);return (np.sqrt(dr**2+(dz_*.80)**2)-F(w)-fo)*F(.72)
@sdf('kapuzenring','purpur','chest',(-.17,-.47,1.86),(.50,.47,2.60),.0026)
def _(P): return SU(.010,*[wulst(P,k) for k in range(5)])+F(.0016)*fbm(P,55,3)
@part('schultertuch','purpur','chest')
def _():
    """liegt ueber beiden Schultern; rechts ist der Arm durch einen Riss im Tuch gestossen"""
    u,t=netz(2.4,.50);a=u*2*np.pi-np.pi;c,s=np.cos(a),np.sin(a);L=.030+.055*(c<0)+.31*np.abs(s)**(3.4*(c>0)+2.2*(c<=0));f=falten(a*19/(2*np.pi),t*.5,9);f=np.where(np.abs(a)>3.0,f*np.clip((np.pi-np.abs(a))/.14,0,1),f);h=np.sin(np.clip(t,0,1)*np.pi/2);tief=1-np.cos(np.clip(t,0,1)*np.pi/2)
    X=np.stack([.118+(.192+L*h*.36+.040*f*t)*c*(1-.35*(c<0)*t),(.235+L*h*.80+.050*f*t)*s,2.240-.140*c+.030*s*s+.030*f*(1-t)-L*tief*1.05],-1);X[...,0]=np.maximum(X[...,0],CX0+.035);X[-1]=X[0]
    def K(P): return U(rumpf(P,.052),cap(P,(.02,-.26,2.25),(.02,-.40,2.28),.060,.066),cap(P,(.02,.30,2.26),(.02,.46,2.20),.060,.085),cap(P,(.215,-.10,2.15),(.10,-.38,2.33),.040))
    def m(Z):
        n,v=Z.shape[:2];q=Z.reshape(-1,3).astype(F);U_,T=g2(n,v);M=fetzen(n,v,44,tief=.46,zack=21,holes=.80,rand=-1.)
        d=cap(q,V(*SR)+V(0,.040,.02),lerp(V(*SR),V(*ER),.7),.115,.15)+F(.035)*noise(q,12,3)+F(.012)*noise(q,45,4);l=(q-PO)@PR;d=np.minimum(d,slab(poly(l[:,0],l[:,1],PVS)-F(.01),l[:,2]-F(.15),.275,.0));return M&(d.reshape(n,v)>0)
    return legen(X,43,m,baked(K,(-.5,-1.,1.5),(.75,1.,2.7),.013))
@part('rueckentuch','purpur','capeA')
def _():
    """grosse Schlaufe quer ueber dem Ruecken, schwere Querfalten"""
    u,v=netz(2.1,.95);nu,nv=u.shape;A=np.radians(lerp(97,281,u));x,y=huelle(A,.0);sch=(u-.5)*2;c=np.clip(1-sch**2,0,1);k=np.stack([u*3,v*0,v*0],-1).astype(F)
    top=2.470-.220*c**1.45;L=.130+.470*c**1.5+.16*np.abs(sch)**6;ph=v*5.2+.55*noise(np.stack([u*2.6,v*2.2,0*u],-1).astype(F),1.,3)+.35*sch;K=np.floor(ph);fa=np.abs(np.sin(ph*np.pi))**.62*(.62+.38*noise(np.stack([u*2.4,K*2.7,0*u],-1).astype(F),1.,5));fb=np.abs(np.sin((ph*2.3+.4*sch)*np.pi))**.8
    o=.020+.022*np.sin(v*np.pi)**.6+.082*fa*(.12+.88*c)*np.clip(1.15-v*.35,0,1)+.020*fb+.040*falten(A*9/np.pi,v,3)*v**2-.045*np.exp(-v/.04)
    nx,ny=np.cos(A),np.sin(A);z=top-L*v-.020*np.sin(ph*2*np.pi)*(.4+.6*c)+.020*np.exp(-v/.03);X=np.stack([x+nx*o,y+ny*o,z],-1);return legen(X,47,dict(tief=.42,zack=9,holes=.62),None,.0065,.0026)
def lende(y0,wd,z0,L,seed,mask,o,amp,nf,weit=.05,aus=.0):
    u,t=netz(wd*2.6,L);a=(u-.5)*2;y=y0+a*(wd+weit*t);x=np.vectorize(lambda b:front(b,1.42,o))(y0+a*wd);f=falten(u*nf+.2,t*L/1.4,seed);x=x+amp*f*(.35+.65*np.clip(t*2.2,0,1))+aus*t+.022*np.sin(t*4.2+seed)*t;y=y+.02*noise(np.stack([u*2,t*3,0*u],-1).astype(F),1.,seed)*t
    def K(P): return U(np.maximum(rumpf(P,.030),F(1.02)-P[:,2]),*[cap(P,A,B,r1,r2) for A,B,r1,r2 in((HIP,KN,.185,.158),(HIPR,KNR,.185,.158),(KN,AN,.155,.13),(KNR,ANR,.150,.13))])
    return legen(np.stack([x,y,z0-L*t],-1),seed,mask,baked(K,(-.6,-.8,-.05),(.7,.8,1.7),.015))
@part('lendentuch','purpur','skirtF')
def _(): return lende(.03,.185,1.418,1.52,21,dict(tief=.30,zack=5,holes=.56,spitz=.13),.030,.060,5.2,.045,-.04)
@part('lendentuchoben','purpur','skirtF')
def _(): return lende(.085,.105,1.415,.98,31,dict(tief=.55,zack=4,holes=.56),.075,.045,3.2,.05,-.03)
@part('hueftfetzen','purpur','skirtF')
def _(): return lende(-.20,.085,1.40,.66,37,dict(tief=.60,zack=4,holes=.46),.048,.045,2.6,.03)
@part('rockinnen','purpur','skirtB')
def _(): return umhang(104,256,1.42,1.38,53,-.14,dict(tief=.46,zack=9,holes=.44),.20,.055,9.,.05,fs=8,col=0)
AS,AE=lerp(V(*SR),V(*ER),.40),lerp(V(*SR),V(*ER),.62)
@sdf('armschlinge','purpur','armR',V(-.24,-.74,1.82),V(.20,-.38,2.16),.0024)
def _(P):
    """Tuchrest, um den Oberarmknochen gewickelt"""
    t,an,r,L=glied(P,SR,ER);d=None
    for k,(t0,kp,R,w) in enumerate(((.235,.050,.058,.026),(.285,-.045,.062,.030),(.335,.040,.055,.025))): c=t-F(t0)-F(kp)*np.sin(an+k*1.3+.5);dr=r-F(R)-F(.010)*np.sin(an*2+k);th=np.arctan2(c,dr);e=np.sqrt(dr**2+(c*.75)**2)-F(w)-F(.0050)*np.sin(th*3+an*3+k)-F(.0035)*np.sin(th*5-an*2);d=e if d is None else smin(d,e,.008)
    return d*F(.72)+F(.0014)*fbm(P,55,3)
@part('armfetzen','purpur','armR')
def _():
    u,t=g2(84,40);a=u*2*np.pi;m=lerp(V(*SR),V(*ER),.50);r=.082+.05*t;f=np.sin(a*7);X=np.stack([m[0]+np.cos(a)*r*(1+.12*f*t),m[1]+np.sin(a)*r*(1+.12*f*t),m[2]+.02*np.sin(a)-.31*t],-1).astype(F);X[-1]=X[0]
    def K(P): return U(cap(P,SR,ER,.055,.070),cap(P,ER,WRr,.075,.06))
    def M(Z): n,v=Z.shape[:2];U_,T=g2(n,v);return fetzen(n,v,61,tief=.72,zack=8,holes=.5)&(T<.95-.50*np.clip(np.cos(U_*2*np.pi-.4),0,1))
    return tuch(X,(t<.03).astype(F),K,5,61,M,closed=True,wind=(-.8,-.4,0),steps=140)
@part('armfetzenL','purpur','capeA')
def _():
    u,t=g2(46,64);a=(u-.5)*2;X=np.stack([-.10+a*.10+.02*np.sin(a*7)*t,.560+.10*t+.03*np.sin(a*5),2.02-.95*t],-1).astype(F);return tuch(X,(t<.02).astype(F),lambda P:cap(P,SH,EL_,.13,.10),5,67,dict(tief=.45,zack=4,holes=.5),wind=(-.6,.3,0),steps=140)

# ---------- Rueckenketten und Siegel: liegen auf dem gerechneten Tuch ----------
def rueckfeld():
    """aeusserste Tuchflaeche hinten: groesstes -x ueber (y, z), aus den fertigen Tuechern"""
    import pickle;from scipy.ndimage import maximum_filter,gaussian_filter
    f=os.path.expanduser(f'~/un/cache/GraveKing_{DETAIL:g}.pkl');C=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
    n=[k for k in('umhang','umhangmitte','umhangoben','rueckentuch') if k in C];T=np.full((161,221),.50)
    if n:
        T[:]=0;w=np.concatenate([C[k][3][0] for k in n]);w=w[(w[:,0]<-.2)&(np.abs(w[:,1])<.79)&(w[:,2]>.61)&(w[:,2]<2.79)];np.maximum.at(T,(np.rint((w[:,1]+.8)/.01).astype(int),np.rint((w[:,2]-.6)/.01).astype(int)),-w[:,0]);T=maximum_filter(T,5)
    return T
def ruecken(T,y,z,o): return -(float(T[int(round((y+.8)/.01)),int(round((z-.6)/.01))])+o)
SHy,SHz=.080,1.250
@part('rueckenketten','rand','capeA')
def _():
    T=rueckfeld();out=[]
    def linie(P2,s):
        q=resample(np.array([(0,y,z) for y,z in P2],F),.010);x=np.array([ruecken(T,y,z,.009) for _,y,z in q]);from scipy.ndimage import uniform_filter1d,maximum_filter1d
        x=uniform_filter1d(-maximum_filter1d(-x,7),5);q[:,0]=x;out.append(chain(q,.046,.0062,s))
    def bo(a,b,d,n=40): t=np.linspace(0,1,n);return [(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k-4*d*k*(1-k)) for k in t]
    linie(bo((.205,1.98),(-.300,1.98),.36),1);linie(bo((.215,1.96),(-.325,1.96),.47),2);linie([(.195,1.98),(.170,1.75),(.110,1.45),(SHy,SHz+.045)],3);linie([(-.055,1.490),(-.01,1.37),(SHy,SHz+.045)],4)
    return join(out)
def srort():
    T=rueckfeld();x=min(ruecken(T,SHy+a,SHz+b,.010) for a in(-.04,0,.04) for b in(-.04,0,.04));return V(x,SHy,SHz),basis((-1,0,.02))
@part('rueckensiegel','seal','capeA')
def _(): o,R=srort();return gsiegel(o,R,.054,2)
@part('rueckenpergament','parch','capeA')
def _():
    T=rueckfeld();o,R=srort();r=[]
    for k in(0,1):
        v,f=place(strip_paper(.040,.37-.04*k,k*5+2,100),o+R@V((-.022,.024)[k],-.02,-.006),R);v=v.copy();from scipy.ndimage import maximum_filter;T2=maximum_filter(T,5);lim=np.array([ruecken(T2,a,b,.020) for a,b in zip(v[:,1],v[:,2])],F);n=len(v)//2;aus=(v[:n,0]<v[n:2*n,0]);lim[:n]-=.0022*aus;lim[n:2*n]-=.0022*~aus;t=np.clip((o[2]-v[:,2])/.08,0,1);v[:,0]=np.minimum(v[:,0],lim)*t+v[:,0]*(1-t);r.append((v,f))
    return join(r)
import os
SPAET=('rueckenketten','rueckensiegel','rueckenpergament')
def parts(only=None):
    r=fig.build(only=[j[0] for j in fig.jobs if j[0] not in SPAET] if only is None else [n for n in only if n not in SPAET]) if only is None or any(n not in SPAET for n in only) else []
    s=[n for n in SPAET if only is None or n in only]
    if s:                                                        # Ketten brauchen das fertige Tuch
        import pickle;f=os.path.expanduser(f'~/un/cache/GraveKing_{DETAIL:g}.pkl');C=pickle.load(open(f,'rb')) if os.path.exists(f) and only is not None else {};C.update({p[0]:p for p in r});pickle.dump(C,open(f+'.neu','wb'),protocol=4);os.replace(f+'.neu',f);r+=fig.build(only=s)
    return r
def _blatt(az): return dict(target=(0,0,1.48),span=3.57,az=az,el=1,lens=200)
CLOSE={'brust':dict(target=(.2,0,1.80),span=1.0,az=0,el=12),'brusto':dict(target=(.2,0,1.85),span=1.2,az=-20,el=48),'oben':dict(target=(.1,0,2.2),span=1.6,az=0,el=2),'hinten':dict(target=(-.35,0,2.45),span=1.3,az=180,el=45),'obens':dict(target=(-.1,0,2.35),span=1.5,az=90,el=2),'blattv':_blatt(0),'blatts':_blatt(90),'blatth':_blatt(180),'kopf':dict(target=(.30,0,2.42),span=.85,az=-24,el=5),'kopfv':dict(target=(.30,0,2.40),span=.75,az=0,el=2),'brust':dict(target=(.15,0,1.85),span=1.15,az=-20,el=5),'schulterL':dict(target=(0,.45,2.1),span=1.2,az=50,el=10),'schulterR':dict(target=(0,-.40,2.1),span=1.1,az=-40,el=14),'gruft':dict(target=(-.25,0,2.4),span=1.25,az=152,el=16),'hammer':dict(target=tuple(float(v) for v in HC),span=1.15,az=12,el=8),'haende':dict(target=(.36,.02,1.15),span=1.35,az=-6,el=10),'bein':dict(target=(.05,0,.52),span=1.35,az=-18,el=8)}
def _t(v): return tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.42)),'spine':('hips',(0,0,1.56)),'chest':('spine',(.03,0,1.78)),'neck':('chest',(.115,0,2.10)),'head':('neck',(.28,0,2.30)),
 'capeA':('chest',(-.30,0,2.16)),'capeB':('capeA',(-.52,0,1.25)),'skirtF':('hips',(.25,0,1.41)),'skirtB':('hips',(-.24,0,1.41)),'clavL':('chest',(.0,.28,2.24)),'clavR':('chest',(.0,-.20,2.24)),
 'armL':('clavL',SH),'foreL':('armL',EL_),'handL':('foreL',WR),'itemL':('handL',_t(GL)),'armR':('clavR',SR),'foreR':('armR',ER),'handR':('foreR',WRr),'itemR':('handR',_t(GR_)),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',HIPR),'shinR':('thighR',KNR),'footR':('shinR',ANR)}

def _haar(P):
    w=.35*np.clip((2.12-P[:,2])/.25,0,1);return {'head':1-w,'chest':w}
SPIEL=dict(teile={'haar':dict(art='netz',keep=2.2,gewicht=_haar)})
