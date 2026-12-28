"""UN_CryptColossus, Gruftkoloss, Neubau nach blatt/CryptColossus.png (= gruftkoloss-c), Gewoelbebogen und Schaedellage nach gruftkoloss-b.
Massstab 153,3 Bildpunkte je Meter, Boden y = 738, Mitte vorn x = 283, Seite x = 671, hinten x = 1030. Hoehe Sohle bis Tuch 3,30 m, Bogen bis 3,8 m.
Glieder sind Koerper, die durch Voronoi-Fugen in einzelne behauene Steine zerlegt werden (stein); Quader kommen aus quader."""
from untot import *
H=3.8
B_=os.environ.get('UNDIR',os.path.expanduser('~/un'))
FORMAT=(1200,1200)
fig=Fig('CryptColossus');sdf=fig.sdf;part=fig.part
MATS={
 'gruft': dict(a='#7E7B76',b='#4B4947',rough=.82,metal=0,f=3.2,bump=4.,bf=26,edge='#BDB9B0',ew=.85,dirt='#0E0C0B',dw=1.,rnd=.16,stain=.45),
 'grabstein':dict(a='#9C9790',b='#69655F',rough=.78,metal=0,f=4.5,bump=3.,bf=34,edge='#D6CEBE',ew=.75,dirt='#100D0B',dw=1.,stain=.1),
 'rippe':dict(a='#9C8F7B',b='#655A4B',rough=.75,metal=0,f=5,bump=3.,bf=40,edge='#CDC1AA',ew=.6,dirt='#150F0B',dw=1.,stain=.3),
 'schiefer':dict(a='#5F5F60',b='#38383B',rough=.75,metal=0,f=4,bump=3.,bf=30,edge='#A09C95',ew=.8,dirt='#0C0B0B',dw=1.,rnd=.2),
 'fuge':  dict(a='#25211E',b='#141210',rough=.95,metal=0,f=9,bump=2.,bf=50,edge='#3A342E',ew=.3,dirt='#050404',dw=.9),
 'leere': dict(a='#060506',b='#020202',rough=1.,metal=0,f=9,bump=1.,bf=50,edge='#0A0909',ew=.2,dirt='#000000',dw=.9),
 'kette': dict(a='#4A4B4F',b='#27282B',rough=.45,metal=.9,f=12,bump=.7,bf=70,edge='#A3A6A9',ew=.9,dirt='#0C0A08',dw=.85,rust=.35),
 'sarg':  dict(a='#5E6062',b='#37393B',rough=.55,metal=.25,f=6,bump=1.5,bf=45,edge='#A5A5A3',ew=.9,dirt='#0A0908',dw=.95,rust=.15),
 'purpur':dict(a='#5B3A72',b='#33213F',stain=.6,rough=.9,metal=0,f=4,bump=.8,bf=230,edge='#8A6A9E',ew=.35,dirt='#140D18',dw=.75,sheen=.3,team=1),
 'auge':  dict(emit='#E9F3F2',es=9),'augenschein':dict(emit='#9FC3C6',es=.55),
}
def lr(v,s): return (v[0],v[1]*s,v[2])
def tp(v): return tuple(float(x) for x in v)
# ---------- Gelenklagen ----------
HIP,KN,AN=(-.02,.50,1.40),(.05,.57,.95),(-.01,.62,.30)
SH={'L':(-.26,1.00,2.60),'R':(-.24,-1.10,2.60)};EL={'L':(-.30,1.13,2.22),'R':(-.24,-1.26,1.98)};WR={'L':(.28,1.02,1.60),'R':(-.02,-1.36,1.10)}
CA,CE=V(-.20,-1.52,1.12),V(.93,-.95,.32);CD=norm(CE-CA);CLEN=float(np.linalg.norm(CE-CA));CP=V(.04,-1.40,.93)     # Saeule: hinteres Ende, Bruchende
HO=V(.37,-.05,2.375);KS=.0520;KR_=rot(0,-12,0)
DO,DR=V(.80,0,1.03),basis((1,0,-.13))                                       # Sargtuer
# ---------- Steinoberflaeche ----------
def scharf(p,seed,f=8.,a=.055): d1,_=cells(p,f,seed);return F(a)*np.maximum(F(.50)-d1,0)
def rauh(p,e,seed,kl=1.,meissel=1.,riss=1.):
    """Abtrag (positiv) eines behauenen Steins; e = 0 Flaeche .. 1 Kante"""
    n1=noise(p,7,seed);o=scharf(p,seed+1,8. if kl>.7 else 12.,.060*kl)*e*(noise(p,2.6,seed+20)>-.35)+e*F(.012*kl)*np.abs(noise(p,21,seed+2))
    o+=scharf(p,seed+3,5.5,.022)+F(.006)*noise(p,3.5,seed+4)+F(.0035)*np.abs(n1)+F(.0030)*fbm(p,26,3,seed+5)+F(.016)*np.maximum(noise(p,22,seed+6)-F(.52),0)
    if meissel: t=p@V(.55,.75,.8);o+=F(.0020*meissel)*np.sin(t*F(170)+3*n1)*sstep(-.05,.35,noise(p,2.7,seed+7))
    if riss:
        w=p+F(.05)*np.stack([noise(p,6,seed+8),noise(p,6,seed+9),n1],-1);c=noise(w,2.2,seed+10)+F(.05)*noise(p,20,seed+11);o+=F(.024*riss)*np.exp(-(c/F(.030))**2)*sstep(.0,.35,noise(p,1.9,seed+12))
    return o
class stein:
    """Koerper (SDF) in einzelne Steine zerlegt. S: Steinmitten. Jeder Stein hat eigene ebene Schauflaeche, Fasen, Abschlaege."""
    def __init__(s,body,S,seed=0,gap=.009,ch=.013,flach=.05,tief=.17,weg=(),kl=1.,riss=1.,krumm=.014,vor=.016,fas=3,meissel=1.):
        s.body,s.S,s.seed,s.gap,s.ch,s.flach,s.tief,s.weg,s.kl,s.riss,s.krumm,s.vor,s.fas,s.ms=body,np.asarray(S,F),seed,gap,ch,flach,tief,weg,kl,riss,krumm,vor,fas,meissel;s.N=None
    def prep(s):
        S=s.S;K=len(S);r=np.random.default_rng(s.seed);n=grad(s.body,S,.02);c=S.copy()
        for _ in range(6): c=c-n*s.body(c)[:,None];n=grad(s.body,c,.02)
        s.DD=np.sqrt(((S[:,None]-S[None])**2).sum(-1))+np.eye(K,dtype=F)*9;rr=s.DD.min(1)/2
        nn=norm(n+r.normal(0,.07,(K,3)));s.PN=[nn.astype(F)];s.PO=[((c*nn).sum(-1)+r.uniform(-s.vor*.6,s.vor,K)).astype(F)+F(9 if s.flach>1 else 0)]
        for k in range(s.fas):
            t=norm(np.cross(n,r.normal(0,1,(K,3))));m=norm(n*.76+t*.65);s.PN.append(m.astype(F));s.PO.append(((c*m).sum(-1)+rr*.60*r.uniform(.45,1.05,K)).astype(F))
        s.N=1
    def __call__(s,P):
        if s.N is None: s.prep()
        W=P+F(s.krumm)*np.stack([noise(P,4,s.seed+31),noise(P,4,s.seed+32),noise(P,4,s.seed+33)],-1) if s.krumm else P
        D=((W[:,None]-s.S[None])**2).sum(-1);i=D.argmin(1);Di=D[np.arange(len(P)),i];b=(D-Di[:,None])/(2*s.DD[i]);b[np.arange(len(P)),i]=9;bd=b.min(1)
        f=s.body(P);g=f-F(s.flach if s.flach<1 else 0)
        for N,O in zip(s.PN,s.PO): g=np.maximum(g,(P*N[i]).sum(-1)-O[i])
        j=F(s.gap/2)-bd;d=np.maximum(np.maximum(g,j),(g+j+F(s.ch))*F(.7071));m=np.abs(d)<.06
        if m.any():
            e=np.clip(1+np.minimum(g[m],j[m])/F(.042),0,1);d=d.copy();d[m]+=rauh(P[m]+s.S[i[m]]*F(1.7),e*e,s.seed,s.kl,s.ms,s.riss)
        d=np.maximum(d,-(f+F(s.tief)))
        if len(s.weg): d=np.where(np.isin(i,s.weg),np.maximum(d,F(.05)+np.abs(j)*0),d)
        return d
def steinteil(teil,bone,lo,hi,h,st,innen=.085):
    """Steine als Netz; Flaechen, die tiefer als innen liegen, steckt der dunkle Kern zu und werden weggelassen"""
    def f():
        v,t=mesh(st,lo,hi,h*DETAIL);b=np.concatenate([(torso(c) if teil=='mauerRumpf' else st.body(c)) for c in np.array_split(v,max(1,len(v)//60000))])<-F(innen);t=t[~b[t].all(1)];u=np.unique(t);m=np.zeros(len(v),np.int32);m[u]=np.arange(len(u));return v[u],m[t].astype(np.int32)
    part(teil,'gruft',bone)(f)
def fr(up,fwd=(1,0,0)):
    z=norm(up);x=np.asarray(fwd,F);x=norm(x-z*(x@z));return np.stack([x,np.cross(z,x),z],-1).astype(F)
def saat(a,b,R,rows,seed=0,jit=.16,fwd=(1,0,0)):
    """Steinmitten rund um eine Achse. rows: (t, Zahl, Radiusfaktor)"""
    a,b=V(*a),V(*b);M=fr(b-a,fwd);r=np.random.default_rng(seed);o=[]
    for t,n,k in rows:
        p0=r.uniform(0,6.28)
        for i in range(n): w=p0+(i+r.uniform(-jit,jit))*2*np.pi/n;o.append(lerp(a,b,t+r.uniform(-.02,.02))+M@V(np.cos(w)*R*k,np.sin(w)*R*k,0))
    return np.array(o,F)
def ringkoerper(a,b,t,rx,ry,h,wand=.16,fwd=(1,0,0),kipp=(0,0)):
    """Kantiger Steinring um ein Glied: Achtkant mit Hoehe 2h"""
    a,b=V(*a),V(*b);M=fr(b-a,fwd)@rot(kipp[0],kipp[1],0);c=lerp(a,b,F(t));vs=[(rx*np.cos(w),ry*np.sin(w)) for w in np.arange(9)*2*np.pi/9+.2]
    def fn(P): q=(P-c)@M;d=poly(q[:,0],q[:,1],vs);return np.maximum(np.maximum(d,-(d+F(wand))),np.abs(q[:,2])-F(h))
    return fn,c,M
def ringsaat(c,M,r,n,seed=0): w=np.arange(n)*2*np.pi/n+.35+np.random.default_rng(seed).uniform(-.10,.10,n);return np.array([c+M@V(r*np.cos(k),r*np.sin(k),0) for k in w],F)
# ---------- Einzelne Quader ----------
BL=[]
def quader(q,h,seed,tap=0.,ch=.018,brk=2,deep=.10,kl=1.,riss=1.):
    r=np.random.default_rng(seed);h=np.asarray(h,F);x,y,z=q.T;s=1+F(tap)*np.clip(z/h[2],-1,1);D=np.stack([np.abs(x)-h[0]*s,np.abs(y)-h[1]*s,np.abs(z)-h[2]],-1);mx=D.max(-1);mid=D.sum(-1)-mx-D.min(-1);d=ln(np.maximum(D,0))+np.minimum(mx,0)
    for i,j in((0,1),(1,2),(0,2)): d=np.maximum(d,(D[:,i]+D[:,j]+F(ch))*F(.7071))
    for k in range(brk):
        n=r.choice([-1,1],3)*r.uniform(.35,1,3)
        if r.random()<.5: n[r.integers(3)]*=.12
        n=(n/np.linalg.norm(n)).astype(F);cut=q@n-F((np.abs(n)*h).sum()-min(h)*r.uniform(.10,.42)*deep*8)+F(.018)*np.abs(noise(q,9,seed+k))-F(.008);d=np.maximum(d,cut)
    m=np.abs(d)<.06
    if m.any(): e=np.clip(1+mid[m]/F(.055),0,1);d=d.copy();d[m]+=rauh(q[m]+F(seed%97*.31),e*e,seed,kl*float(np.clip(min(h)/.10,.35,1)),1.,riss)
    return d
_n=[100]
def add(teil,bone,mat,c,R,h,**o): _n[0]+=7;BL.append((teil,bone,mat,V(*c),np.asarray(R,F),np.asarray(h,F),o.pop('seed',_n[0]),o))
def quaderteil(teil):
    out=[]
    for t,b,mt,c,R,h,sd,o in BL:
        if t==teil: e=h*(1+abs(o.get('tap',0)))+.02;out.append(place(mesh(lambda q:quader(q,h,sd,**o),-e,e,(.0052 if max(h)<.14 else .0062)*DETAIL),c,R))
    return join(out)

# ---------- Rumpf: Gruftmauer, vorn offen ----------
ZT=[1.15,1.35,1.70,2.10,2.50,2.80,3.02,3.12];AT=[.34,.40,.44,.50,.56,.58,.55,.45];BT=[.52,.60,.66,.76,.88,.96,.98,.90];CX=[0,0,-.02,-.06,-.12,-.16,-.18,-.18]
def torso(P,o=0.):
    z=P[:,2];a=np.interp(z,ZT,AT).astype(F)+F(o);b=np.interp(z,ZT,BT).astype(F)+F(o);x=P[:,0]-np.interp(z,ZT,CX).astype(F);e=F(2.6);r=((np.abs(x)/a)**e+(np.abs(P[:,1])/b)**e+1e-9)**(1/e);return (r-1)*np.minimum(a,b)*F(.9)
def offen(P):   # >0 ausserhalb der Brustoeffnung
    w=np.interp(P[:,2],[1.40,2.0,2.2,2.75,2.95],[.80,.80,.58,.52,.30]).astype(F);return np.maximum(np.maximum(np.abs(P[:,1])-w,-(P[:,0]-F(-.06))),np.maximum(P[:,2]-F(2.92),F(1.38)-P[:,2]))
def mauerk(P): return np.maximum(np.maximum(torso(P),-offen(P)),np.maximum(F(1.42)-P[:,2],P[:,2]-F(2.95)))
def _ts():
    r=np.random.default_rng(3);o=[]
    for j,z in enumerate(np.arange(1.54,3.0,.262)):
        n=[9,9,11,11,12,12][j];p0=.3*(j%2)
        for i in range(n):
            w=(i+p0+r.uniform(-.14,.14))*2*np.pi/n;a,b=np.interp(z,ZT,AT),np.interp(z,ZT,BT);o.append((np.interp(z,ZT,CX)+a*.9*np.sign(np.cos(w))*abs(np.cos(w))**.8,b*.95*np.sign(np.sin(w))*abs(np.sin(w))**.8,z+r.uniform(-.04,.04)))
    return np.array(o,F)
class mauerstein(stein):   # hohl: hinter 20 cm Mauer ist nichts, die Brustoeffnung bleibt schwarz
    def __call__(s,P): return np.maximum(super().__call__(P),-(torso(P)+F(.20)))
steinteil('mauerRumpf','chest',(-.86,-1.06,1.36),(.50,1.06,3.12),.0064,mauerstein(mauerk,_ts(),11,tief=.20),.125)
@sdf('leere','leere','chest',(-.72,-.92,1.30),(.50,.92,3.02),.011)
def _(P): d=np.maximum(torso(P,-.10),np.maximum(F(1.36)-P[:,2],P[:,2]-F(2.98)));return smax(d,-ell(P,(.52,-.02,2.15),(.72,.52,.86)),.05)+F(.012)*noise(P,9,3)
# Becken
def beckenk(P): return smax(smin(box(P,(-.02,0,1.36),(.34,.52,.17),.08),box(P,(.02,0,1.18),(.30,.24,.16),.08),.05),-(P[:,2]-F(1.02)),.02)
sdf('steinBecken','gruft','hips',(-.44,-.62,.98),(.44,.62,1.60),.0055)(stein(beckenk,[(x*.30,y,z) for x in(-1,1) for y,z in((-.46,1.38),(-.16,1.42),(.18,1.40),(.46,1.36),(-.12,1.14),(.13,1.16))],17))
# Rippen aus Stein
RP=[(2.02,.054,.56),(1.85,.062,.60),(1.68,.060,.58),(1.51,.054,.52)]
def ribs(P,s):
    q=P*V(1,s,1);o=[]
    for k,(z,r,y0) in enumerate(RP):
        pts=[(-.30,.64,z+.20),(-.02,.755,z+.13),(.24,.76,z+.05),(.43,.665,z-.010),(.53,.52,z-.035),(.545,.36+.04*(k%2)+(.03 if s<0 else 0),z-.010)];e=tube(q,pts,[r*.9,r*1.05,r*1.1,r*1.08,r*1.0,r*.95],.03)
        n=norm(V(.05,1,.25*(-1)**k));o.append(np.maximum(e,(F(.335+.045*(k%2)+(.03 if s<0 else 0))-(q-V(.53,0,z))@n)+F(.02)*noise(q,14,k)))                                          # abgebrochene Enden
    d=U(*o);return d+scharf(q,3,9.,.03)+F(.006)*noise(q,9,3)+F(.0025)*fbm(q*V(1,1,2),40,3)+F(.010)*np.exp(-(noise(q,5,8)/F(.04))**2)*(noise(q,3,2)>.1)
for s,L in((1,'L'),(-1,'R')): sdf('rippen'+L,'rippe','chest',(-.38,.28 if s>0 else -.88,1.40),(.66,.88 if s>0 else -.28,2.30),.0042)(lambda P,s=s:ribs(P,s))

# ---------- Glieder ----------
def glied(teil,bone,a,b,r0,r1,rows,seed,ab=1.12,**k):
    a_,b_=V(*a),V(*b);M=fr(b_-a_);bd=lambda P:cap((P-a_)@M*V(1/ab,1,1),(0,0,0),(0,0,float(np.linalg.norm(b_-a_))),r0,r1);R=max(r0,r1)*ab+.06
    steinteil(teil,bone,np.minimum(a_,b_)-R,np.maximum(a_,b_)+R,.0060,stein(bd,saat(a,b,(r0+r1)/2*.92,rows,seed),seed,**k))
    sdf(teil+'Kern','fuge',bone,np.minimum(a_,b_)-R,np.maximum(a_,b_)+R,.012)(lambda P:bd(P)+F(.055)+F(.01)*noise(P,12,seed))
def ringe(teil,bone,a,b,L,seed):
    kk=[ringkoerper(a,b,*r[:4],kipp=r[5] if len(r)>5 else (0,0)) for r in L];fs=[stein(k[0],ringsaat(k[1],k[2],(r[1]+r[2])/2*.92,r[4],seed+i),seed+i*5,flach=.0,ch=.018,krumm=.006,vor=.003,fas=0,gap=.008,kl=.85) for i,(k,r) in enumerate(zip(kk,L))];C=np.array([k[1] for k in kk]);m=max(r[1] for r in L)+.10
    sdf(teil,'gruft',bone,C.min(0)-m,C.max(0)+m,.0052)(lambda P:U(*[f(P) for f in fs]))
for s,L in((1,'L'),(-1,'R')):
    S_,E,W=SH[L],EL[L],WR[L];u=norm(V(*W)-V(*E))
    glied('steinArm'+L,'arm'+L,S_,E,.285,.265,((.0,5,1),(.55,6,1),(1.05,5,.9)),21 if s>0 else 23)
    glied('steinUnterarm'+L,'fore'+L,E,W,.275,.250,((-.10,4,.8),(.20,5,1),(.55,6,1),(.92,6,1)),27 if s>0 else 29)
    ringe('ringArm'+L,'fore'+L,E,W,[(.24,.400,.390,.105,6,(4,-5)),(.64,.410,.400,.120,5,(-4,4))],33 if s>0 else 35)
    H_,K,A=lr(HIP,s),lr(KN,s),lr(AN,s)
    glied('steinSchenkel'+L,'thigh'+L,H_,K,.285,.290,((.05,5,1),(.80,6,1)),41 if s>0 else 43,1.10)
    glied('steinWade'+L,'shin'+L,K,A,.270,.255,((.02,5,1),(.45,6,1),(.95,6,1)),45 if s>0 else 47,1.14)
    ringe('ringBein'+L,'shin'+L,K,A,[(.60,.390,.350,.110,5),(.945,.360,.320,.055,5)],51 if s>0 else 53)
    # Fuss: vorn drei Zehenbloecke, hinten grosse Quader
    b='foot'+L;t='steinFuss'+L;y0=s*.62;Z=rot(0,0,s*5)
    for x,y,hx,hy,hz,o in((-.225,-.19,.150,.185,.120,{}),(-.215,.19,.145,.175,.118,{}),(.090,-.20,.160,.180,.128,{}),(.095,.185,.150,.185,.124,{})): add(t,b,'gruft',V(A[0],y0,hz)+Z@V(x,y*s,0),Z@rot(0,0,1.5*s),(hx,hy,hz),tap=-.05,**o)
    for y,hx,hy,hz in((-.265,.150,.112,.112),(-.015,.170,.125,.122),(.245,.140,.118,.106)): add(t,b,'gruft',V(A[0],y0,hz)+Z@V(.260+hx,y*s,0),Z@rot(0,2,-3*s),(hx,hy,hz),tap=-.08,brk=3)
    # Steinschuppen an der Huefte
    for k,(x,y,z,ax,h) in enumerate(((.10,.79,1.22,(28,8,0),(.17,.038,.16)),(-.10,.86,1.04,(20,-12,0),(.15,.036,.15)),(.20,.86,.99,(24,14,0),(.13,.034,.14)))): add('steinHuefte'+L,'thigh'+L,'gruft',(x,s*y,z),rot(s*ax[0],ax[1],s*(-10+k*8)),h,tap=.12,brk=4,deep=.14)

# ---------- Schultern: Schieferdach auf Kragsteinen ----------
RAND={1:1.40,-1:1.60}
def rahmen(n,neig):   # x = Dachneigung nach aussen (n), z = Normale
    a=np.radians(neig);x=norm(V(n[0]*np.cos(a),n[1]*np.cos(a),-np.sin(a)));y=np.cross((0,0,1),V(n[0],n[1],0));return np.stack([x,y,np.cross(x,y)],-1).astype(F)
_r=np.random.default_rng(8)
for s,L in((1,'L'),(-1,'R')):
    Y1=RAND[s];t='dach'+L;x0,x1=-.86,.24
    for reihe,(ein,z,ne) in enumerate(((.17,2.895,15),(.40,2.985,20))):
        def lage(n,a0,a1,rest,quer):
            m=max(2,int(round((a1-a0)/.27)));w=_r.uniform(.8,1.25,m);w=w/w.sum()*(a1-a0);p=a0
            for k in w:
                c=(rest,p+k/2) if quer else (p+k/2,rest);p+=k;add(t,'chest','schiefer',(c[0],c[1],z+_r.normal(0,.007)),rahmen(n,ne+_r.normal(0,2.5))@rot(_r.normal(0,1.5),0,_r.normal(0,1.5)),(.245,k/2-.004,.068 if reihe==0 else .045),brk=int(_r.integers(2,4)),deep=.13,ch=.014)
        ya,yb=sorted((s*.52,s*(Y1-ein*.35)));lage((1,0),ya,yb,x1-ein,True);lage((-1,0),ya,yb,x0+ein,True);lage((0,s),x0+ein*.9,x1-ein*.9,s*(Y1-ein),False)
    for x in(-.62,-.36,-.10,.10): add('kragstein'+L,'chest','gruft',(x-.02,s*(Y1-.36),2.765),rot(s*4,0,_r.normal(0,3)),(.118,.20,.062),brk=3)
    for y in(.62,.86,1.10): 
        for x in(-.04,-.56): add('kragstein'+L,'chest','gruft',(x,s*y,2.765+.01*_r.normal()),rot(0,3,_r.normal(0,3)),(.17,.112,.062),brk=3)
    add('kragstein'+L,'chest','gruft',(-.30,s*(Y1-.62),2.90),np.eye(3),(.42,.42,.17),brk=1)
    # verkeilte Bloecke unter dem Dach (vorn sichtbar)
    for c,R,h in(((.10,s*.80,2.62),rot(s*12,8,4),(.13,.20,.075)),((.08,s*1.02,2.60),rot(s*-14,6,-8),(.14,.15,.085)),((-.60,s*.95,2.60),rot(s*8,-6,5),(.13,.22,.09))): add('kragstein'+L,'chest','gruft',c,R,h,brk=4)
# Dachplatte in der Mitte und Firststeine hinten
for y in(-.36,0.,.36): add('dachmitte','chest','gruft',(-.22+.02*abs(y),y,3.04),rot(_r.normal(0,2),0,_r.normal(0,3)),(.46,.172,.09),brk=2)

# ---------- Gewoelbebogen (Bild b), stehen auf den Schultern, ragen aus dem Tuch ----------
def bogenk(a,wd,bein,hoch):
    """Spitzbogenring in der Ebene (u quer, w hoch); a halbe lichte Weite, wd Ringdicke, hoch > 1 steiler. Gibt (Ring, Abstand von der Laibung)"""
    c=a*(hoch-1);R=a+c
    def fn(u,w):
        x=np.abs(u);k=np.where(w>0,np.sqrt((x+F(c))**2+np.maximum(w,0)**2)-F(R),x-F(a));return np.maximum(np.maximum(k-F(wd),-k),-w-F(bein)),k
    return fn,c,R
class bogen:
    def __init__(s,o,az,kipp,a,wd,dp,bein,hoch,weg=(),seed=0,n=4,xs=(0,),stufe=.05):
        s.o=V(*o);s.R=rot(0,0,az)@rot(kipp[0],kipp[1],0);s.fn,c,R=bogenk(a,wd,bein,hoch);s.dp,s.a,s.wd,s.bein,s.stufe=dp,a,wd,bein,stufe;S=[];am=np.arccos(c/(R+wd/2))
        for x in xs:
            for sg in(-1,1):
                S.append((x,sg*(a+wd/2),-bein*.6))
                for k in range(n): t=am*(k+.5)/(n+.42);S.append((x,sg*((R+wd/2)*np.cos(t)-c),(R+wd/2)*np.sin(t)))
            S.append((x,0,np.sqrt((R+wd*.55)**2-c*c)))
        s.top=float(np.sqrt((R+wd)**2-c*c));S=np.array(S,F);s.rad=float(max(a+wd,s.top,dp))+.08;s.S=s.o+S@s.R.T;s.st=stein(s.body,s.S,seed,flach=9.,ch=.014,gap=.009,krumm=.006,vor=.0,fas=0,tief=9.,weg=weg,kl=.75)
    def body(s,P):
        q=(P-s.o)@s.R;d,k=s.fn(q[:,1],q[:,2]);x=np.abs(q[:,0]);d=np.maximum(d,x-F(s.dp));return np.maximum(d,-np.maximum(k-F(s.wd*.42),F(s.dp-s.stufe)-x)) if s.stufe else d
    def lo(s): return s.o-V(s.rad,s.rad,s.bein+.05)
    def hi(s): return s.o+V(s.rad,s.rad,s.top+.08)
# (Ort des Kaempfers, Drehung, Kippung, lichte halbe Weite, Ringdicke, halbe Tiefe, Bein, Steilheit, fehlende Steine)
BG={'L':[bogen((-.50,.74,3.135),20,(-7,-16),.125,.125,.118,.16,1.7,(),61,2,(0,),.032)],
    'R':[bogen((-.48,-1.10,3.115),-18,(8,-16),.130,.128,.120,.16,1.7,(),65,2,(0,),.032)]}
for L in 'LR':
    sdf('bogen'+L,'gruft','chest',np.min([b.lo() for b in BG[L]],0),np.max([b.hi() for b in BG[L]],0),.0036)(lambda P,L=L:U(*[b.st(P) for b in BG[L]]))
def bogenalle(P): return U(*[b.st(P) for L in 'LR' for b in BG[L]])

# ---------- Schaedel: aus Grabstein gehauen (Schaedel-cm) ----------
def kcm(P): return ((P-HO)@KR_/F(KS)).astype(F)
def pt(c): return tp(HO+KR_@(V(*c)*F(KS)))
def dach_(p): return smin(ell(p,(-1.9,0,3.9),(7.9,7.6,8.3)),ell(p,(3.5,0,4.3),(5.4,6.7,6.7)),2.)
def _zahnk(p,c,yaw,L,w,neig,auf,b=1.):
    q=(p-V(*c))@rot(0,0,yaw)@rot(neig,0,0);z=q[:,2]*F(auf);k=np.clip(z/F(L),0,1);r=F(w)*(1-k**1.5*.80);d=np.sqrt((q[:,0]*1.02)**2+(q[:,1]/F(b))**2)-r;d=np.maximum(d,(np.abs(q[:,0])+np.abs(q[:,1])/F(b))*F(.74)-r*F(.98));return np.maximum(d*F(.8*b),np.maximum(z-F(L),-z-F(.9)))
def zaehne(p,u,weg,stumpf=()):
    r=np.random.default_rng(5+u);o=[]
    for s in(-1,1):
        for k in range(7):
            l=r.uniform(.72,1.12)*(.80 if u==0 else (1.0,.62,.95,.55,.85,.6,.7)[k]*.92);nk=r.normal(0,6)
            if (s,k) in weg: continue
            a=(k+.5)*.232;R=6.35 if u==0 else 6.15;tx=3.4+R*np.cos(a);ty=s*R*.62*np.sin(a);L=(2.0,1.85,2.75,1.9,1.7,1.5,1.3)[k]*l*(1. if u==0 else 1.02)*(.45 if (s,k) in stumpf else 1);w=(.80,.70,.84,.74,.80,.82,.76)[k]*r.uniform(.86,1.14)*(1 if u==0 else (1.2,.85,1.25,.8,1.1,.8,.8)[k]);tx+=r.normal(0,.12);ty+=r.normal(0,.07)
            o.append(_zahnk(p,(tx,ty,-5.0 if u==0 else -8.75),np.degrees(np.arctan2(ty/.38,tx-3.4)),L,w,nk,-1 if u==0 else 1,(.56,.58,.66,.70,.80,.90,.95)[k]))
    return SU(.05,*o)
def oben(p):
    p=p*np.stack([1+0*p[:,0],1+F(.17)*sstep(1.,-6.,p[:,2]),1+0*p[:,0]],-1).astype(F);q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T;d=dach_(p)
    d=smax(d,-ell(q,(3.6,9.0,1.6),(3.6,2.5,3.9)),.9)                                                          # Schlaefengrube
    d=smin(d,ell(p,(4.8,0,-3.0),(4.5,3.6,3.5)),1.2);d=smin(d,ell(q,(-.4,3.6,-2.4),(4.4,2.4,2.5)),1.2);d=smin(d,ell(p,(-4.2,0,-2.0),(4.4,4.6,2.8)),1.5)
    d=smin(d,ell(q,(5.2,3.7,-.3),(2.9,2.9,3.4)),.9)
    d=smax(d,-ell(q,(9.4,3.65,-.05),(6.4,2.75,1.70),rot(31,0,0)),.4);d=smax(d,-ell(q,(4.6,3.2,-.1),(3.6,2.1,1.75)),.5)                                # Augenhoehlen, sehr tief
    def fl(vs,xf,k): e=poly(y,z,vs);return np.maximum(np.maximum(np.maximum(e,x-xf),(e+x-xf+F(k))*F(.7071)),F(2.6)-x)*F(.85)
    jo=fl([(1.5,-1.9),(3.0,-1.95),(4.9,-1.55),(6.0,-.7),(6.05,.6),(6.2,2.3),(7.0,2.4),(7.0,.7),(7.8,-.3),(7.6,-1.4),(6.4,-2.3),(5.3,-3.9),(4.3,-4.4),(3.4,-4.5),(1.9,-3.4)],F(9.15)-F(.080)*y*y+F(.18)*(z+2),.55);d=smin(d,jo,.30)                     # Joch, kantig gehauen
    d=smin(d,tube(q,[(5.4,7.0,-1.3),(3.0,7.45,-1.4),(.4,7.2,-1.2),(-1.8,6.4,-1.0)],[1.05,.85,.78,.8],.4),.6)
    br=fl([(0,.35),(.9,-.95),(2.0,-.55),(4.2,.95),(6.2,2.05),(6.9,1.75),(7.0,2.7),(6.3,3.75),(4.3,3.25),(2.5,2.35),(1.2,2.0),(0,1.95)],F(10.9)-F(.085)*y*y-F(.55)*np.maximum(z-F(.3)-F(.62)*y,0),.7);d=smin(d,br,.28)            # zornige Brauen
    d=smax(d,-tube(p,[(10.9,.1,1.0),(10.4,-.05,2.4),(9.3,.1,4.0),(8.6,0,5.2)],[.55,.42,.30,.12],.2),.2)                                      # Zornfalten
    for k in(-1,1): d=smax(d,-tube(p,[(10.5,k*1.35,2.9),(9.6,k*1.8,4.4),(8.7,k*1.55,5.6)],[.34,.26,.10],.1),.2)
    d=smin(d,tube(p,[(8.9,0,1.4),(9.9,0,.3),(10.35,0,-.65)],[1.0,.78,.42],.3),.4);d=smin(d,ell(q,(-2.2,5.9,-3.0),(1.4,1.2,2.2)),.8)
    d=smax(d,-U(ell(q,(9.6,.92,-2.75),(3.8,.92,1.55),rot(-20,0,0)),ell(p,(10.0,0,-1.45),(3.6,.80,1.45))),.22);d=smin(d,tube(p,[(6.9,0,-1.6),(7.8,0,-3.9)],[.16,.28],.2),.2)
    d=smax(d,-ell(q,(6.9,5.0,-5.2),(2.4,1.45,1.6)),.7)
    a=np.arctan2(p[:,1]/F(.62),p[:,0]-F(3.4));r=np.sqrt((p[:,0]-F(3.4))**2+(p[:,1]/F(.62))**2);w=F(.30)*np.cos(a*2*np.pi/.232+np.pi);bo=np.sqrt(np.maximum(np.abs(r-F(5.7))-F(.45)-w,0)**2+np.maximum(np.abs(p[:,2]+F(4.45))-F(.75),0)**2)-F(.42);d=smin(d,np.maximum(bo*F(.72),F(2.4)-p[:,0]),.45)
    return d
JK=rot(0,-3,0);JR=rot(16,0,-4);JC=V(-.4,5.8,-1.0)      # Kiefer haengt links, rechts abgebrochen
def jcm(p): return ((p-JC-V(-.7,.5,1.7))@JR@JK+JC).astype(F)
def unten(p):
    q=p.copy();q[:,1]=np.abs(q[:,1]);d=tube(q,[(-.2,6.3,-1.6),(-.1,6.5,-4.8),(.8,6.2,-7.4),(3.4,5.3,-9.3),(7.0,3.4,-10.4),(8.9,1.6,-10.8),(9.2,0,-10.8)],[.55,.80,1.15,1.40,1.45,1.50,1.45],.35)
    d=smin(d,tube(q,[(1.6,5.9,-3.0),(1.9,5.8,-6.2),(3.4,4.9,-8.6)],[.55,1.0,1.1],.5),.9);d=smin(d,ell(q,(2.6,5.35,-7.3),(3.6,1.35,3.6),rot(0,24,-16)),.6);d=smin(d,ell(q,(5.6,4.2,-9.3),(3.4,1.5,2.5),rot(0,12,-30)),.6)
    a=np.arctan2(p[:,1]/F(.62),p[:,0]-F(3.4));r=np.sqrt((p[:,0]-F(3.4))**2+(p[:,1]/F(.62))**2);w=F(.10)*np.cos(a*2*np.pi/.232+np.pi);bo=np.sqrt(np.maximum(np.abs(r-F(5.5))-F(.75)-w,0)**2+np.maximum(np.abs(p[:,2]+F(9.9))-F(1.5),0)**2)-F(.42);d=smin(d,np.maximum(bo*F(.72),F(2.0)-p[:,0]),.3)
    d=smin(d,ell(q,(9.4,1.1,-11.9),(1.3,1.5,1.7)),.6);d=np.maximum(d,p@norm(V(1,0,-.28))-F(12.95));d=np.maximum(d,p@norm(V(.45,0,-1))-F(16.6));d=np.maximum(d,p@norm(V(.8,.62,-.25))-F(12.6))
    return smax(d,-(p[:,1]+F(2.7)+F(.35)*np.abs(noise(p,.5,3))-F(.45)*(p[:,2]+F(10))),.25)        # Bruch: schraeg, unten laenger
RV=[[(-.5,10.8),(.2,9.0),(-.7,7.6),(.35,6.4),(-.5,5.0),(-1.9,3.4)],[(.35,6.4),(1.7,5.6),(2.0,4.4)],[(-.7,7.6),(-2.4,7.2),(-3.4,5.9)]]
RO_=[[(9,.0),(5.5,.3),(3,-.5),(.4,.4),(-3,-.5),(-7,.5),(-11,.2)],[(.4,.4),(.0,3.2),(1.4,5.2),(.8,8.)],[(.4,.4),(-.8,-3.0),(.8,-5.4),(.4,-8.)],[(-3,-.5),(-4.6,-3.2),(-4.0,-6)],[(3,-.5),(3.6,-2.6),(5.2,-3.9)]]
def zspr(q,vs,a,b,k):
    n=q+np.stack([F(.32)*noise(q,1.0,k),F(.32)*noise(q,1.1,k+1),0*q[:,0]],-1);return tube(n.astype(F),[(0+0*u,u,v) if 0 else (u,v,0) for u,v in vs],np.linspace(a,b,len(vs)))
def hauen(p,d,e=1.):
    """Bildhauerspuren: flache Abschlaege mit Graten, Meisselrillen, feine Spruenge"""
    c1,_=cells(p,.36,5);c2,_=cells(p,.95,6);o=F(.62*e)*np.maximum(F(.66)-c1,0)*F(.95)+F(.16*e)*np.maximum(F(.55)-c2,0)
    t=p@V(.35,.55,.76);o+=F(.055)*np.sin(t*F(7.5)+2.2*noise(p,.6,4))*sstep(-.25,.25,noise(p,.33,8));n_=noise(p+F(.6)*np.stack([noise(p,.9,1),noise(p,.9,2),noise(p,.9,3)],-1),.27,21);o+=F(.32)*np.exp(-(n_/F(.028))**2)*sstep(-.05,.25,noise(p,.2,12))
    return d+o+F(.06)*fbm(p,.9,3,2)+F(.30)*np.maximum(noise(p,1.9,9)-F(.66),0)
@sdf('schaedel','grabstein','head',HO-V(.66,.48,.42),HO+V(.66,.48,.72),.0036)
def _(P):
    p=kcm(P);d=hauen(p,oben(p));x,y,z=p.T;yz=np.stack([y,z,0*x],-1).astype(F);xy=np.stack([x,y,0*x],-1).astype(F)
    for k,vs in enumerate(RV): d=np.where(x>4,np.maximum(d,-np.maximum(zspr(yz,vs,.17,.08,3+k),-(oben_c(p)+F(1.3)))),d)
    for k,vs in enumerate(RO_): d=np.where(z>5.2,np.maximum(d,-np.maximum(zspr(xy,vs,.24 if k==0 else .17,.10,9+k),-(dach_(p)+F(1.4)))),d)
    d=smax(d,-(np.abs(x-F(3.4))+np.abs(y-F(5.4))*.9+np.abs(z-F(8.6))-F(1.5)+F(.4)*noise(p,1.3,8))*F(.6),.1)               # ausgebrochene Ecke am Scheitel
    d=smin(d,zaehne(p,0,{(-1,5)},{(1,1),(-1,3)})+F(.05)*noise(p,2.,3),.10);return d*F(KS)
def oben_c(p): return dach_(p)
@sdf('kiefer','grabstein','jaw',HO+V(-.20,-.40,-1.22),HO+V(.72,.60,.02),.0036)
def _(P):
    p=kcm(P)-V(0,0,.8);x,y,z=p.T;e=poly(y,z,[(-1.5,-10.8),(-.7,-10.2),(0,-10.5),(3,-9.5),(5.6,-8.4),(6.1,-7.5),(6.6,-6.9),(7.5,-7.3),(7.5,-9.2),(5.4,-12.0),(2.4,-14.4),(-.3,-15.0),(-1.6,-13.3),(-1.1,-12.1)])+F(.18)*noise(p,.8,5)
    xf=F(9.7)-F(.085)*y*y+F(.22)*(z+F(10));d=np.maximum(np.maximum(np.maximum(e,x-xf),(e+x-xf+F(.75))*F(.7071)),xf-F(3.0)-x)*F(.85);c1,_=cells(p,.42,5);d=d+F(.40)*np.maximum(F(.62)-c1,0)
    d=smin(d,tube(p,[(.0,6.4,-1.8),(.8,6.7,-4.6),(3.0,6.6,-7.4)],[.6,.9,1.3],.4),.8);o=[]
    for y0,L,w,nk in((-.75,1.6,.74,-9),(.50,2.25,.80,5),(1.75,1.5,.76,-5),(2.95,2.2,.78,8),(4.10,1.3,.70,-4),(5.10,1.5,.66,10)): o.append(_zahnk(p,(9.7-.085*y0*y0-1.35-.1,y0,-10.5+.36*y0),np.degrees(np.arctan2(.17*y0,1.)),L,w,nk,1,.85))
    d=smin(d,SU(.05,*o),.18);k=np.stack([y,z,0*x],-1).astype(F);d=np.maximum(d,-np.maximum(zspr(k,[(1.9,-9.6),(2.3,-11.2),(1.6,-12.4)],.16,.06,4),xf-F(1.0)-x));return (d+F(.07)*fbm(p,.9,3,2))*F(KS)
@sdf('augenhoehle','leere','head',HO-V(.10,.33,.22),HO+V(.40,.33,.22),.006)
def _(P): p=kcm(P);q=p.copy();q[:,1]=np.abs(q[:,1]);return ell(q,(3.2,3.1,-.1),(2.6,2.7,2.3))*F(KS)
HV=[(-.34+.105*k,-.01*k,2.24-.012*k+.004*k*k) for k in range(5)]
@sdf('hals','rippe','neck',(-.50,-.24,1.96),(.36,.22,2.46),.0045)
def _(P):
    o=[]
    for k,c in enumerate(HV): q=(P-V(*c))@rot(0,82-k*2,0);o.append(vertebra(q.astype(F),(0,0,0),np.eye(3),4.0-.12*k))
    return SU(.01,*o)+scharf(P,3,11.,.03)+F(.004)*noise(P,14,3)

# ---------- Haende ----------
HL=hand_frame(V(.93,-.10,-.28),norm((.05,-.97,.16)),(-.4,0,-1));WL=V(*WR['L'])    # linke Faust: Daumen zur Mitte
def fauststein(c,R,h,**o): add('faustL','handL','gruft',WL+HL@(V(*c)*F(1.22)),HL@np.asarray(R,F),V(*h)*F(1.22),**{**dict(brk=2,deep=.07,riss=.5,ch=.022),**o})
fauststein((.10,.12,-.01),np.eye(3),(.14,.125,.125));fauststein((.10,-.12,-.01),np.eye(3),(.14,.125,.118))
for y,k in((.182,.96),(.062,1.05),(-.062,1.02),(-.180,.90)):
    fauststein((.315,y,.000),rot(0,12,0),(.115*k,.056,.090));fauststein((.415,y,.125),rot(0,-6,0),(.066,.054,.098*k));fauststein((.300,y,.235),rot(0,14,0),(.095*k,.052,.060))
fauststein((.130,.262,.090),rot(0,-32,0),(.115,.062,.072));fauststein((.275,.262,.200),rot(0,10,-14),(.100,.060,.062),brk=3)
@sdf('faustKern','fuge','handL',WL-.42,WL+.55,.012)
def _(P): q=(P-WL)@HL/F(1.22);return smin(box(q,(.12,0,.0),(.13,.19,.08),.04),box(q,(.30,0,.10),(.10,.19,.10),.04),.03)+F(.01)*noise(P,12,3)
# rechte Hand: Steine um die Saeule gewachsen
CR=fr(CD,(0,0,1));CRAD=.230
def handRk(P):
    w=V(*WR['R']);a=(P-CA)@CD;r=ln(P-CA-a[:,None]*CD);t=float((CP-CA)@CD);huelle=np.maximum(np.abs(a-F(t)-F(.0))-F(.20),r-F(CRAD+.115));return smin(huelle,cap(P,w+V(0,0,.12),CP+V(0,0,.10),.25,.23),.08)
sdf('steinHandR','gruft','handR',V(-.42,-1.86,.52),V(.52,-.96,1.40),.0052)(stein(handRk,np.array([CP+CR@V(np.cos(w)*.30,np.sin(w)*.30,z) for z,p0 in((-.12,.2),(.13,.65)) for w in np.arange(6)*2*np.pi/6+p0]+[V(*WR['R'])+V(x,y,.10) for x,y in((.2,.12),(-.2,.1),(.02,-.23),(.18,-.16))],F),71,tief=.13))
for k,w in enumerate((-.95,-.35,.25,.85)):     # vier Fingerbloecke greifen ueber den Schaft
    for j,(dz,h) in enumerate((((.27),(.050,.062,.095)),)): c=CP+CR@V(np.cos(w)*(CRAD+.075),np.sin(w)*(CRAD+.075),.10+.16);add('fingerR','handR','gruft',c,CR@rot(0,0,np.degrees(w))@rot(0,-7,0),(.062,.066,.135),brk=3,riss=.5,deep=.08)
# ---------- Saeule: kanneliert, vorn geborsten und hohl ----------
def saeulek(P,fein=True):
    q=(P-CA)@CR;x,y,z=q.T;r=np.sqrt(x*x+y*y)+F(1e-6);a=np.arctan2(y,x);R=np.interp(z,[0,.10,.16,.30,1.0,1.4],[.250,.262,.232,.228,.250,.262]).astype(F);n=14;k=((a/(2*np.pi/n))%1)-.5;fl=np.abs(k)*F(2*np.pi/n)*r
    d=r-R;d=np.maximum(d,-(np.sqrt(fl*fl+(r-R-F(.012))**2)-F(.042))*(z>.16)-9*(z<=.16)) if fein else d
    br=F(CLEN-.055)+F(.085)*np.sin(a*2+1.1)+F(.055)*noise(np.stack([np.cos(a)*1.5,np.sin(a)*1.5,0*a],-1).astype(F),1.3,5)+F(.05)*(np.floor(a/(2*np.pi/7))%2)-F(.05)*np.abs(noise(q,7,3))
    d=np.maximum(d,(z-br)*F(.8));d=np.maximum(d,-z+F(.03)*np.abs(noise(q,8,2)))
    hoehl=np.maximum(ln(q[:,:2]*V(1,1.08))-F(.140)-F(.030)*noise(q,6,8)-F(.03)*np.clip((z-F(CLEN-.25))/.25,0,1),F(CLEN-.42)-z);return np.maximum(d,-hoehl),q,r-R,z-br
@sdf('saeule','grabstein','itemR',np.minimum(CA,CE)-.34,np.maximum(CA,CE)+.36,.0046)
def _(P):
    d,q,ra,bz=saeulek(P);m=np.abs(d)<.05
    if m.any(): e=np.clip(1+np.minimum(np.abs(ra[m]+.02)*-1,bz[m]*0-.0)/F(.05),0,1)*sstep(-.16,-.01,bz[m])*.9+.12;d=d.copy();d[m]+=rauh(q[m],e,81,1.,0.,1.3)
    S=np.stack([np.floor((np.arctan2(q[:,1],q[:,0])+.4)/(2*np.pi/3))],-1);j=np.abs(q[:,2]-F(.66)-F(.03)*np.sin(np.arctan2(q[:,1],q[:,0])*2)-F(.03)*noise(q,6,4));return np.maximum(d,-np.maximum(j-F(.007),-(ra+F(.05))))            # Fuge der Trommel

# ---------- Sargtuer ----------
DV=coffin(.80,1.12,.60,.62,.33);DI=coffin(.56,.88,.60,.62,.33)
def tuerq(P): q=(P-DO)@DR;return q,poly(q[:,0],q[:,1],DV)
dlo,dhi=DO-V(.26,.46,.64),DO+V(.24,.46,.64)
@sdf('sargrahmen','sarg','chest',dlo,dhi,.0036)
def _(P):
    q,d2=tuerq(P);x,y,z=q.T;d2=d2+F(.010)*np.maximum(fbm(q,14,3,3)-.05,0);a=slab(np.abs(d2+F(.048))-F(.046),z,.092,.016);b=slab(np.abs(d2+F(.112))-F(.020),z+F(.012),.085,.010);d=U(a,b);w=np.arctan2(y,x)
    for u,v,ang in((-.28,.50,20),(.28,.50,-20),(-.38,.18,60),(.38,.18,-60),(.30,-.30,-10),(-.29,-.34,10)): s_,c_=np.sin(np.radians(ang)),np.cos(np.radians(ang));l=np.abs((x-F(u))*F(c_)+(y-F(v))*F(s_)) if abs(ang)<30 else np.abs((y-F(v))*F(1)+(x-F(u))*F(.3));d=np.maximum(d,-np.maximum(l-F(.0045),np.maximum(ln(q[:,:2]-V(u,v))-F(.12),F(.05)-z)))
    for c in((.40,.17,.10),(-.23,-.56,.10),(-.25,.56,.09)): d=smax(d,-(ell(q,c,(.05,.045,.05))+F(.012)*noise(q,20,2)),.004)
    return d+scharf(q,4,9.,.02)*.6+F(.003)*fbm(q,24,3,3)+F(.004)*np.abs(noise(q,10,2))
@sdf('sargblatt','sarg','chest',dlo,dhi,.0036)
def _(P):
    q,d2=tuerq(P);x,y,z=q.T;pl=np.minimum.reduce([np.abs(x-F(c)-F(.02)*y) for c in(-.17,-.055,.06,.175)]);k=np.floor((x+F(.5))/F(.115));z=z-F(.050);q=np.stack([x,y,z],-1);d=slab(d2+F(.10),z+F(.045)-F(.008)*np.sin(k*2.4),.050,.003);d=smax(d,-np.maximum(pl-F(.0055),-(z+F(.02))),.006)
    d=d+F(.0045)*np.abs(np.sin(x*150+3*noise(q*V(1,.12,1),16,3)))*.6+F(.004)*noise(q*V(1,.2,1),18,4)
    for u0,v0,u1,v1 in((-.12,.30,.02,-.05),(.14,-.10,.05,-.38),(-.16,-.12,-.10,-.36)): d=smax(d,-tube(q,[(u0,v0,.012),((u0+u1)/2+.015,(v0+v1)/2,.010),(u1,v1,.014)],[.004,.010,.003]),.003)
    return d+F(.002)*fbm(q,40,2,3)
@sdf('sargbeschlag','kette','chest',dlo,dhi+V(.05,0,0),.0030)
def _(P):
    q,d2=tuerq(P);x,y,z=q.T;q0=q;q=q-V(0,0,.050);n=F(.003)*noise(q,16,3);bar=lambda c,h,zz,t:box(q,(c[0],c[1],zz),(h[0],h[1],t),.006);D=[bar((0,.10),(.150,.028),.035,.014),bar((0,.375),(.105,.017),.032,.013),bar((.0,.235),(.012,.14),.026,.010),bar((0,-.40),(.10,.018),.030,.012)]
    for u in(-.105,.0,.105): D.append(ell(q,(u,.10,.050),(.013,.013,.011)))
    for s in(-1,1): D.append(tube(q,[(s*.085,.075,.045),(s*.085,-.03,.047),(s*.085-.012,-.066,.047),(s*.085-.045,-.070,.047),(s*.085-.055,-.035,.047)],[.0125,.0115,.011,.0105,.008],.004))                                                       # Haken
    D.append(torus((q-V(0,.415,.062))@rot(80,0,0),.030,.0085))
    rv=rivets(q0,walk(DV,.115,.047),.0135,0,.092);rr=rivets(q0,walk(DI,.16,-.012),.009,0,.073);return U(*D,rv,rr)+n+F(.0015)*fbm(q,40,2)
@sdf('sarghalter','fuge','chest',(.10,-.40,.98),(.76,.40,1.52),.010)
def _(P): return box(P,(.46,0,1.24),(.27,.26,.15),.05)+F(.014)*noise(P,8,3)

# ---------- Koerper fuer Stoff und Ketten ----------
HUEGEL=[((-.50,.74,3.02),(.27,.30,.19)),((-.48,-1.10,3.0),(.27,.30,.19)),((-.30,0,3.02),(.50,.34,.17))]
KZ=[(.04,1.06,3.165,.074,.21),(.09,1.18,3.150,.046,.085),(-.05,1.17,3.155,.040,.05),(.10,-.70,3.255,.078,.235),(.13,-.555,3.225,.050,.100),(.21,-.72,3.215,.042,.045)]      # Kerzen: x,y,z,Radius,Hoehe
SOCKEL=[((.03,1.11,3.07),.20,3.130),((.11,-.67,3.12),.215,3.200)]
_C={}
def body(art='kette'):
    """art 'tuch': mit Buckeln unter dem Tuch, ohne Bogen; 'kette': harte Oberflaeche"""
    if art in _C: return _C[art]
    from scipy.ndimage import map_coordinates
    lo=V(-1.4,-2.1,-.1);hh=.024;n=np.array([130,176,172]);v=np.full(n,.5,F)
    def put(fn,a,b):
        i0=np.maximum(np.floor((np.asarray(a)-lo)/hh).astype(int),0);i1=np.minimum(np.ceil((np.asarray(b)-lo)/hh).astype(int)+1,n);g=np.stack(np.meshgrid(*[lo[k]+hh*np.arange(i0[k],i1[k]) for k in range(3)],indexing='ij'),-1).astype(F);w=v[i0[0]:i1[0],i0[1]:i1[1],i0[2]:i1[2]];np.minimum(w,fn(g.reshape(-1,3)).reshape(w.shape),out=w)
    for t,b,mt,c,R,h,sd,o in BL: e=np.abs(R)@h+.2;put(lambda P:box((P-c)@R,(0,0,0),h,.02),c-e,c+e)
    put(lambda P:np.maximum(torso(P)-F(.045),P[:,2]-F(3.06)),(-1.,-1.3,1.2),(.8,1.3,3.3))
    put(lambda P:slab(poly(*((P-DO)@DR).T[:2],DV),((P-DO)@DR)[:,2],.095),DO-.8,DO+.8);put(beckenk,(-.7,-.9,.9),(.7,.9,1.8))
    ex=lambda P:P[:,0]
    for L,s in(('L',1),('R',-1)):
        a,b,c=SH[L],EL[L],WR[L];put(lambda P:U(cap(P,a,b,.345,.32),cap(P,b,c,.31,.28)),np.minimum(np.minimum(a,b),c)-V(.6,.6,.6),np.maximum(np.maximum(a,b),c)+.6)
        for r in((.24,.385,.095),(.64,.40,.11)): m=lerp(V(*b),V(*c),F(r[0]));u=norm(V(*c)-V(*b))*F(r[2]);put(lambda P:cyl(P,m-u,m+u,r[1]),m-.7,m+.7)
        a,b,c=lr(HIP,s),lr(KN,s),lr(AN,s);put(lambda P:U(cap(P,a,b,.31,.31),cap(P,b,c,.29,.28)),np.minimum(np.minimum(a,b),c)-.6,np.maximum(np.maximum(a,b),c)+.6)
        for r in((.60,.375,.105),(.945,.345,.05)): m=lerp(V(*b),V(*c),F(r[0]));u=norm(V(*c)-V(*b))*F(r[2]);put(lambda P:cyl(P,m-u,m+u,r[1]),m-.7,m+.7)
        put(lambda P:ribs(P,s)-F(.02),(-.6,-1.1,1.2),(.7,1.1,2.4))
    put(lambda P:dach_(kcm(P))*F(KS)-F(.01),HO-.9,HO+.9);put(lambda P:U(handRk(P),cyl(P,CA,CE,.235)),(-.6,-1.9,0),(1.3,-.6,1.6))
    if art=='tuch':
        for c,r in HUEGEL: put(lambda P:ell(P,c,r),V(*c)-.8,V(*c)+.8)
        for c,r,z in SOCKEL: put(lambda P:cyl(P,(c[0],c[1],2.9),(c[0],c[1],z),r,.03),V(*c)-.5,V(*c)+.5)
    f=lambda P:map_coordinates(v,((np.asarray(P,F)-lo)/hh).T,order=1,mode='nearest').astype(F);_C[art]=f;return f
def sim(name,fn):
    """Stoffrechnung einmal je Aenderung: Ergebnis liegt im Zwischenspeicher (NEUTUCH=1 oder Namen nennen zum Neurechnen)"""
    f=f'{B_}/cache/CryptColossus_sim_{name}.npy'
    if os.path.exists(f) and name not in os.environ.get('NEUTUCH','').split(','): return np.load(f)
    t=time.time();X=fn();np.save(f,X);print('  Stoff',name,X.shape,round(time.time()-t,1),'s',flush=True);return X
def falten(u,n,seed): k=np.stack([u*3.1,u*0,u*0],-1).astype(F);return np.cos(2*np.pi*(n*u+.55*noise(k,1.,seed)))*(.62+.55*noise(k,1.3,seed+1))
def tuchOben():
    nx,ny=86,132;u,v=g2(nx,ny);x=lerp(1.25,-1.80,u);y=lerp(-2.62,2.42,v);k=np.stack([x*1.1,y*1.1,0*x],-1).astype(F);z=3.62+.05*noise(k,1.6,3)-.10*np.maximum(np.abs(y)-1.2,0)
    X=np.stack([x*.97,y*.97,z],-1).astype(F);return drape(X,0*u,lambda P:body('tuch')(P)-F(.030),steps=210,iters=9,bendk=.05,damp=.975,fric=.55,seed=3,floor=.05)
def tuchRuecken():
    nu,nv=104,100;u,t=g2(nu,nv);y=lerp(-1.10,1.06,u)*(1-.06*t);f=falten(u,6.2,5);dip=.20*np.sin(u*np.pi)**2;zt=3.10-.06*np.abs(y)
    X=np.stack([-.92+.10*t+(.24+.26*t)*np.abs(2*u-1)**3-.075*f*(.25+.75*t),y+.03*np.sin(u*23)*t,zt-3.02*t],-1).astype(F)
    X[:,0,2]-=dip[:,0]*.0
    return drape(X,(t<.012).astype(F),lambda P:body('tuch')(P)-F(.034),steps=200,iters=9,bendk=.06,wind=(.42,0,0),gust=.8,seed=5,floor=.05)
def tuchVorn():
    u,t=g2(40,52);y=lerp(-.36,.36,u);X=np.stack([.50+.05*falten(u,4,9)*(.3+.7*t),y*(1-.15*t),1.12-.92*t],-1).astype(F);return drape(X,(t<.02).astype(F),lambda P:body('tuch')(P)-F(.03),steps=130,iters=8,seed=7,floor=.05)
def tuchHuefte():
    u,t=g2(34,46);a=np.radians(lerp(-118,-62,u));f=.06*falten(u,3,14)*(.3+.7*t);X=np.stack([.02+(.52+f)*np.cos(a),(.80+f)*np.sin(a),1.46-.86*t],-1).astype(F);return drape(X,(t<.02).astype(F),lambda P:body('tuch')(P)-F(.03),steps=130,iters=8,seed=8,floor=.05)
KH_=[([(1.00,2.72),(.33,2.30),(-.72,1.76)],.03),([(.30,2.27),(-.50,2.86)],.10),([(-.50,2.86),(-1.02,2.66)],.03)]
def fertig(Z0,k,seed): return finish(Z0.astype(F),k,seed)
def raus(Z,o=.030):
    """Tuch nach dem Faltenlegen wieder vor die Steine schieben"""
    p=Z.reshape(-1,3).astype(F).copy();fn=body('tuch')
    for _ in range(4):
        d=fn(p);m=np.nonzero(d<o)[0]
        if len(m): p[m]+=grad(fn,p[m],.03)*np.clip(F(o)-d[m],0,.03)[:,None]
    return p.reshape(Z.shape)
def welle(a,seed=0):
    """Faltenquerschnitt 0..1: breite runde Ruecken, enge Taeler"""
    k=a+.55*noise(np.stack([a*.7,0*a,0*a],-1).astype(F),1.,seed);c=np.floor(k);h=.55+.45*noise(np.stack([c*3.7,0*c,0*c],-1).astype(F),1.,seed+3);return h*(1-np.abs((k-c)*2-1)**2.2)
def rueckhuelle(nu=250,nv=300):
    """ruhige Huelle des Rueckens: der Stoff haengt vom weitesten Stein senkrecht herab"""
    from scipy.ndimage import map_coordinates,gaussian_filter,minimum_filter
    fn=body('tuch');ys=np.linspace(-1.3,1.3,105);zs=np.linspace(3.14,.1,120);xs=np.linspace(-1.45,.3,110);A,B=np.meshgrid(ys,zs,indexing='ij');T=np.full(A.shape,.0,F);off=np.ones(A.shape,bool)
    for x in xs: d=fn(np.stack([0*A.ravel()+x,A.ravel(),B.ravel()],-1).astype(F)).reshape(A.shape);h=off&(d<.04);T[h]=x;off&=~h
    T=np.maximum(T,-1.12);T=minimum_filter(T,(9,7))
    for k in range(1,T.shape[1]): T[:,k]=np.minimum(T[:,k],T[:,k-1]+.0050)
    T=gaussian_filter(T,(5,4));u,t=g2(nu,nv);y=lerp(-1.02,.98,u)*(1-.34*t);z=3.08-.05*np.abs(y)-2.86*t;x=map_coordinates(T,[(y+1.3)/2.6*104,(3.14-z)/3.04*119],order=1,mode='nearest');return np.stack([x-.03+.16*np.abs(2*u-1)**4,y+.02*np.sin(u*19)*t,z],-1).astype(F)
def form(name):
    """Gerechneter Stoff plus schwere, gemeisselte Falten (immer nach aussen)"""
    Z=upgrid(sim('oben',tuchOben).astype(F),2) if name=='oben' else rueckhuelle();nu,nv=Z.shape[:2];u,v=g2(nu,nv);N=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)))
    if name=='oben':
        N=np.where((N[...,2:3]+.6*(N*np.stack([Z[...,0]+.25,Z[...,1]*.7,0*u],-1)).sum(-1,keepdims=True))<0,-N,N);x0=lerp(1.25,-1.80,u);y0=lerp(-2.62,2.42,v);k=np.stack([x0,y0,0*u],-1).astype(F);n1=noise(k,1.3,3);n2=noise(k,2.6,4)
        steil=1-np.abs(N[...,2]);fx=np.abs(N[...,0])/(np.abs(N[...,0])+np.abs(N[...,1])+1e-3);fx=sstep(.35,.65,fx)
        f=fx*welle(y0*6.5+.5*n1*x0+.25*n2,1)+(1-fx)*welle(x0*6.5+.5*n1+.25*n2,2)
        lag=x0+.18*np.abs(y0)**1.6+.32*n1+.10*n2;obenf=.62*welle(lag*3.1+.35*n2+.5*y0,5)+.45*welle(y0*3.2+1.2*x0+.6*n1,6)*sstep(.35,.9,np.abs(y0))
        gi=sstep(-.72,-.98,x0)*sstep(1.05,.75,np.abs(y0));f=f*(1-gi)+gi*welle((x0-.42*y0*y0-.10*y0)*4.6+.6*n1,9)*1.25;w=sstep(.25,.7,steil);amp=w*.125*f+(1-w)*.105*obenf;amp=amp*sstep(0,.03,feld(lambda P:np.full(len(P),1.,F),Z))
    else:
        N=np.where(N[...,:1]>0,-N,N);y,z=Z[...,1],Z[...,2];k=np.stack([y,z*.5,0*u],-1).astype(F);n1=noise(k,1.6,3);t=np.clip((3.0-z)/2.6,0,1)
        s_=welle((u-.5)*(6.6+2.*sstep(.3,.8,t))+.9*n1+.45*np.sin(t*3.2+u*6),11)+.40*welle((u-.5)*15+1.3*n1+.5*t,12)*sstep(-.3,.4,n1+t-.4);ub=welle((z-.62*(y-.05)**2+.10*y)*3.4+1.1*n1,13);q=(1-sstep(.10,.42,t))*sstep(1.0,.55,np.abs(y-.02))
        amp=.175*s_*sstep(.0,.25,t)*(1-.55*q)+.085*ub*q;kd=np.full(y.shape,9.,F)
        for pts,sg_ in KH_:
            c_=resample(np.array([(0,a_,b_) for a_,b_ in pts],F),.03);tt_=np.linspace(0,1,len(c_));c_[:,2]-=sg_*4*tt_*(1-tt_)
            for g_ in c_: kd=np.minimum(kd,np.sqrt((y-g_[1])**2+(z-g_[2])**2))
        amp=amp*(1-.80*np.exp(-(kd/.055)**2))+.030*np.exp(-((kd-.125)/.055)**2)          # die Ketten schnueren das Tuch ein
    return raus(Z+N*amp[...,None].astype(F))
def fetzen(nu,nv,seed,spitz=0.,tief=.30,holes=.50,zack=7,mitte=.5):
    U_,T=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');p=np.stack([U_*zack,T*0,T*0],-1).astype(F);q=np.stack([U_*7,T*9,T*0],-1).astype(F);s=np.abs(((U_*zack+.8*noise(p,.6,seed))%1)-.5)*2
    b=tief*(.10+.62*s*(.55+.45*noise(p,.8,seed+3))+.28*(.5+.5*noise(p,2.6,seed+1)))+spitz*np.abs(U_-mitte)*2*.8+.016*np.abs(noise(p,13,seed+2))+.007*np.abs(noise(p,40,seed+5));m=T<1-np.clip(b,0,.9)
    sl=np.abs(U_*zack+.8*noise(p,.6,seed)-np.round(U_*zack+.8*noise(p,.6,seed)))<.016*np.clip((T-.55)*4,0,1.5);return m&~sl&~((fbm(q,.8,3,seed+4)>holes)&(T>.45))
def ganz(m,frac=.03):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v,f=m;n=len(v);_,l=connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n)),directed=False);c=np.bincount(l);ok=c[l]>frac*n;mp=np.cumsum(ok)-1;return v[ok],mp[f[ok[f[:,0]]]].astype(np.int32)
def hem(X,m,th=.0075,it=12):
    """Rand des Tuchs glaetten, damit keine Treppen bleiben"""
    m=m.copy();a=m[:-1,:-1]&m[1:,1:]&m[1:,:-1]&m[:-1,1:];k=np.zeros_like(m);k[:-1,:-1]|=a;k[1:,1:]|=a;k[1:,:-1]|=a;k[:-1,1:]|=a;X=X.copy();n=np.zeros(m.shape,F)
    pk=np.pad(k,1);inn=pk[2:,1:-1]&pk[:-2,1:-1]&pk[1:-1,2:]&pk[1:-1,:-2]&pk[2:,2:]&pk[:-2,:-2]&pk[2:,:-2]&pk[:-2,2:];r=k&~inn;pr=np.pad(r,1)
    for _ in range(it):
        P=np.pad(X,((1,1),(1,1),(0,0)),mode='edge');su=0;w=0
        for i,j in((0,1),(2,1),(1,0),(1,2),(0,0),(0,2),(2,0),(2,2)):
            q=(i if i<2 else 2,j);A=slice(q[0],q[0]+X.shape[0]);B=slice(q[1],q[1]+X.shape[1]);g=pr[A,B][...,None]*F(1);su=su+P[A,B]*g;w=w+g
        X=np.where(r[...,None]&(w>1),X*.5+.5*su/np.maximum(w,1),X)
    return ganz(sheet(X.astype(F),k,th))
def feld(fn,Z): return np.concatenate([fn(c) for c in np.array_split(Z.reshape(-1,3),max(1,Z.size//180000))]).reshape(Z.shape[:2])
@part('tuchOben','purpur','chest')
def _():
    Z=fertig(form('oben'),3,31);nu,nv=Z.shape[:2];u,v=g2(nu,nv);x0=lerp(1.25,-1.80,u);y0=lerp(-2.62,2.42,v);p=np.stack([x0,y0,0*u],-1).astype(F);w=np.arctan2(y0*.72,x0-.05);ww=np.stack([np.cos(w)*4.2,np.sin(w)*4.2,0*w],-1).astype(F)
    # Rand: vorn zwei lange Bahnen neben dem Schaedel, ueber den Dachecken frei, an den Ecken Zipfel, hinten ein haengender Saum
    ax=lambda a,b:np.interp(a,*zip(*b));zu=lambda c,k:np.abs(((c*k+.9*noise(np.stack([c*2.2,0*c,0*c],-1).astype(F),1.,int(k)))%1)-.5)*2;fein=.05*np.abs(noise(p,7.,7))+.02*np.abs(noise(p,22.,8))
    fx=ax(y0,[(-2.7,.42),(-1.60,.40),(-1.52,.10),(-1.04,.12),(-.98,.66),(-.70,.72),(-.50,1.0),(.36,1.0),(.52,.74),(.72,.68),(.79,.14),(1.26,.10),(1.33,.36),(2.5,.36)]);sy=np.where(y0<0,ax(x0,[(-1.8,1.7),(-1.0,2.35),(-.80,2.2),(-.70,1.50),(-.12,1.47),(.0,2.25),(.25,2.62),(.45,2.1)]),ax(x0,[(-1.8,1.55),(-1.0,2.1),(-.80,1.95),(-.70,1.31),(-.12,1.29),(.0,1.9),(.25,2.3),(.45,1.9)]))
    lf=np.clip(fx-.3,0,1);ls=np.clip(sy-(1.55 if 0 else np.where(y0<0,1.6,1.4)),0,1);m=(x0<fx-(.05+.75*lf*(np.abs(y0+.07)>.42))*zu(y0,6.2)*(.55+.45*noise(p*V(.2,1,1),2.4,6))-fein)&(np.abs(y0)<sy-(.05+.65*ls)*zu(x0,6.8)-fein)&(x0>np.where(np.abs(y0)<.95,-1.52+.42*y0*y0+.03*noise(p,2.5,4)+.4*fein,-1.14-.30*sstep(.95,1.2,np.abs(y0))+.24*zu(y0,4.3)*sstep(.95,1.2,np.abs(y0))+fein))
    m&=~((fbm(p*F(2.2),1.,3,9)>.46)&(x0>1.0))
    z=Z[...,2];s=feld(lambda P:kcm(P)[:,0]*0+dach_(kcm(P)),Z);kx=(Z-HO)@KR_/F(KS);m&=~((kx[...,0]>-2.2)&(Z[...,0]>.22)&((np.abs(kx[...,1]+.0)/(8.1+.5*noise(p,3.,8)))**2+(np.maximum(kx[...,2]+3.,0)/(12.6+.5*noise(p,2.5,3)))**2<1)&(kx[...,2]>-16))      # Gesicht frei, Saum liegt auf dem Hinterkopf
    b=feld(bogenalle,Z);m&=b>F(.012)+F(.02)*np.abs(noise(p,14,5));return hem(Z,m)
for L,ya,yb,zl,sd in(('R',-1.06,-.60,1.62,3),('L',.56,.98,1.86,5)):
    def _ba(L=L,ya=ya,yb=yb,zl=zl,sd=sd):
        def st():
            u,t=g2(34,72);y=lerp(ya,yb,u);f=welle(u*2.6+.3*np.sin(t*3),sd);X=np.stack([.17+.27*sstep(0,.12,t)+.03*np.sin(u*9)+.05*t,y+.02*np.sin(t*7+u*5),3.13-.05*sstep(0,.12,t)-zl*t],-1).astype(F);return drape(X,(t<.05).astype(F),lambda P:body('tuch')(P)-F(.03),steps=130,iters=9,bendk=.06,seed=sd,floor=.05)
        Z=upgrid(sim('bahn'+L,st).astype(F),2);u,t=g2(*Z.shape[:2]);k=np.stack([u*2,t*3,0*u],-1).astype(F);Z=Z+np.stack([.070*welle(u*2.7+.7*noise(k,1.2,sd)+.25*np.sin(t*4),sd)*(.35+.65*sstep(0,.3,t))+.035*welle(u*6+noise(k,1.5,sd+2),sd+1)*t,0*u,0*u],-1).astype(F)
        Z=fertig(raus(Z,.042),4,sd+50);return hem(Z,fetzen(*Z.shape[:2],sd+60,.0,.80,.44,4))
    part('bahn'+L,'purpur','chest')(_ba)
@part('umhang','purpur','capeA')
def _():
    Z=fertig(form('ruecken'),4,33);m=fetzen(*Z.shape[:2],41,.24,.36,.44,8,.47);b=feld(bogenalle,Z);m&=b>.015;u,t=g2(*Z.shape[:2]);kk=np.stack([t*9,(u>.5)*5.,0*u],-1).astype(F);m&=np.minimum(u,1-u)>(.035+.075*np.abs(noise(kk,1.,3))+.03*np.abs(noise(kk,4.,4)))*sstep(.10,.35,t);return hem(Z,m)
for s,L in((1,'L'),(-1,'R')):
    def _am(s=s,L=L):
        def st():
            u,t=g2(60,30);a=np.radians(lerp(-125,125,u));c=SH[L];X=np.stack([c[0]+.04+(.47+.03*t)*np.sin(a),c[1]*1.0+s*(.44+.03*t)*np.cos(a)-s*.02,2.74-.84*t],-1).astype(F);return drape(X,(t<.03).astype(F),lambda P:body('tuch')(P)-F(.03),steps=90,iters=8,seed=9,floor=.05)
        Z=upgrid(sim('aermel'+L,st).astype(F),2);u,t=g2(*Z.shape[:2]);c=V(*SH[L]);o=norm((Z-c)*V(1,1,0));Z=Z+o*(.075*welle(u*13+.4*np.sin(t*4+u*7),21+s)*(.35+.65*t))[...,None].astype(F);Z=fertig(raus(Z,.045),3,39);return hem(Z,fetzen(*Z.shape[:2],53+s,.0,1.15,.40,9))
    part('aermeltuch'+L,'purpur','arm'+L)(_am)
@part('schurz','purpur','skirtF')
def _(): Z=fertig(sim('vorn',tuchVorn),6,35);return hem(Z,fetzen(*Z.shape[:2],43,.10,.66,.42,7))
@part('hueftfetzen','purpur','skirtB')
def _(): Z=fertig(sim('huefte',tuchHuefte),6,37);return hem(Z,fetzen(*Z.shape[:2],47,.10,.80,.40,5))

# ---------- Ketten ----------
def taut(cp,off,step=.03,it=140,closed=False,pull=.5,fn=None):
    fn=fn or body();p=resample(cp,step)
    for k in range(it):
        q=p.copy();m=(np.roll(p,1,0)+np.roll(p,-1,0))/2;p=p+(m-p)*F(pull)
        if not closed: p[0],p[-1]=q[0],q[-1]
        for _ in range(2):
            d=fn(p);w=d<off
            if w.any(): p[w]+=grad(fn,p[w],.03)*(off-d[w])[:,None]
        if not closed: p[0],p[-1]=q[0],q[-1]
    return p
def kette(pts,L=.128,w=.0180,seed=0):
    lk=[]
    for k in range(3):
        def fn(q): x=np.maximum(np.abs(q[:,0])-F(L*.25),0);d=torus(np.stack([x,q[:,1],q[:,2]],-1),L*.31,w);d=np.maximum(d,np.abs(q[:,2])-F(w*.88));return d-F(w*.14)*np.exp(-((q[:,0]-F(L*.1*k))/F(w*.7))**2)*(q[:,1]>0)+F(w*.16)*noise(q,1.1/w*.35,k)+F(w*.05)*fbm(q,2/w*.5,2,k)
        e=L*.80;lk.append(mesh(fn,(-e,-e*.75,-w*1.5),(e,e*.75,w*1.5),w*.25*DETAIL**.6))
    p=resample(pts,L*.78);r=np.random.default_rng(seed);out=[]
    for i in range(len(p)-1):
        t=norm(p[i+1]-p[i]);s=norm(np.cross(t,(.13,.21,.97) if abs(t[2])<.9 else (1,.1,0)));u=np.cross(t,s);a=np.radians((45 if i%2 else -45)+r.uniform(-12,12));y=s*np.cos(a)+u*np.sin(a);out.append(place(lk[r.integers(3)],(p[i]+p[i+1])/2,np.stack([t,y,np.cross(t,y)],-1)))
    return join(out)
def reif(a,b,t,r,kipp,seed,L=.128,w=.0180,dreh=0.):
    a,b=V(*a),V(*b);M=fr(b-a)@rot(kipp[0],kipp[1],0);k=np.linspace(0,2*np.pi,90)+dreh;p=(lerp(a,b,F(t))+np.stack([r*np.cos(k),r*np.sin(k),0*k],-1)@M.T).astype(F);p=taut(p[:-1],w*1.25,it=60,closed=True);return kette(np.concatenate([p,p[:1]]),L,w,seed)
for s,L in((1,'L'),(-1,'R')):
    part('ketteArm'+L,'kette','fore'+L)(lambda L=L,s=s:join([reif(EL[L],WR[L],.44,.46,(6*s,8),3),reif(EL[L],WR[L],.84,.44,(-5*s,-7),5)] if s<0 else [reif(EL[L],WR[L],.44,.46,(6*s,8),3),reif(EL[L],WR[L],.84,.44,(-5*s,-7),5)]))
    part('ketteBein'+L,'kette','shin'+L)(lambda s=s:reif(lr(KN,s),lr(AN,s),.82,.40,(3*s,-3),9,.115,.0165))
@part('ketteSaeule','kette','handR')
def _(): return join([reif(CA,CE,(float((CP-CA)@CD)+.30)/CLEN,.40,(14,-20),13),reif(CA,CE,(float((CP-CA)@CD)-.10)/CLEN,.44,(-12,14),14)])
def vornauf(pts,off=.030): return taut(np.array(pts,F),off,it=120)
@part('ketteTuer','kette','chest')
def _():
    a=vornauf([(-.05,.80,1.50),(.42,.66,1.42),(.92,.36,1.20),(.95,.05,.90),(.90,-.33,.64)]);b=vornauf([(-.05,-.84,1.52),(.38,-.74,1.42),(.72,-.44,1.27),(.93,-.33,1.20)]);h=taut(np.array([(-.05,.80,1.50),(-.50,.62,1.46),(-.62,0,1.40),(-.50,-.64,1.47),(-.05,-.84,1.52)],F),.030);return join([kette(a,seed=1),kette(b,seed=2),kette(h,seed=3)])
def oese(p,n,s=1.):
    vs=coffin(.115,.150,.62,.55,.32)
    def g(q): pl=slab(poly(q[:,0],q[:,1],vs),q[:,2],.013,.006);b=torus(np.stack([q[:,0],q[:,2]-F(.018),q[:,1]],-1),.034,.0125);return U(smin(pl,b,.004),rivets(q,[(0,.050),(0,-.052),(.036,.018),(-.036,.018)],.0095,0,.013))+F(.0016)*fbm(q,38,3)
    return place(mesh(g,(-.075,-.095,-.02),(.075,.095,.075),.0028*DETAIL),V(*p),basis(n,(0,0,1)),s)
@part('oesen','kette','chest')
def _(): return join([oese(DO+DR@V(y,z,.088),DR[:,2]) for y,z in((-.33,-.40),(-.345,.16))])
# Ketten hinten liegen auf dem Umhang
_K={}
def rueckfl():
    """x der aeussersten Tuchflaeche hinten ueber (y, z)"""
    if 'r' in _K: return _K['r']
    from scipy.ndimage import minimum_filter,gaussian_filter
    T=np.full((150,170),9.,F)
    for n,k in(('ruecken',4),('oben',4)):
        Z=upgrid(form(n),k//2);Z=(Z if n=='ruecken' else Z[:int(Z.shape[0]*.86)]).reshape(-1,3);Z=Z[(Z[:,0]<-.35)&(np.abs(Z[:,1])<1.45)];i=((Z[:,1]+1.5)/.02).astype(int);j=(Z[:,2]/.02).astype(int);np.minimum.at(T,(i,np.clip(j,0,169)),Z[:,0])
    T=minimum_filter(T,3);T=np.where(T>5,-.75,T);T=np.minimum(gaussian_filter(T,1.6),T+.02)
    def f(y,z): return T[np.clip(((np.asarray(y)+1.5)/.02).astype(int),0,149),np.clip((np.asarray(z)/.02).astype(int),0,169)]
    _K['r']=f;return f
def hinten(pts,off=.030,sag_=0.):
    q=resample(np.array([(0,y,z) for y,z in pts],F),.03);t=np.linspace(0,1,len(q));q[:,2]-=sag_*4*t*(1-t);x=rueckfl()(q[:,1],q[:,2]);x=np.convolve(np.pad(x,3,mode='edge'),np.ones(7)/7,'valid');q[:,0]=np.minimum(x,rueckfl()(q[:,1],q[:,2])+.02)-off;return q.astype(F)
@part('ketteRuecken','kette','capeA')
def _(): return join([kette(hinten(p,sag_=s),.150,.0215,20+i) for i,(p,s) in enumerate(KH_)])
SG=[(.34,2.13,.078,.36),(-.47,1.58,.072,.36),(-.60,2.63,.078,.38),(-.92,2.52,.060,.30)]
def sgort(y,z,r): f=rueckfl();x=float(min(f(y+a,z+b) for a in(-r*.7,0,r*.7) for b in(-r*.7,0,r*.7)));return V(x-.018,y,z)
@part('siegel','seal','capeA')
def _():
    o=[place(mesh(lambda q:seal(q/F(r/.022),.022,i)*F(r/.022),(-r*1.35,-r*1.35,-.03),(r*1.35,r*1.35,.045),.0032*DETAIL),sgort(y,z,r),basis((-1,0,.05))) for i,(y,z,r,l) in enumerate(SG)];return join(o)
@part('siegelbaender','parch','capeA')
def _():
    o=[]
    for i,(y,z,r,l) in enumerate(SG):
        for k in(-1,1):
            u=np.linspace(-.026,.026,8);t=np.linspace(0,1,44);A,T=np.meshgrid(u,t,indexing='ij');yy=y+k*.034+A+k*.02*T;zz=z-r*.6-(l-.04*(k>0))*T;xx=np.array([[sgort(a,b,.03)[0] for b in zz[0]] for a in(yy[0,0],)]);X=np.stack([np.repeat(xx,8,0)-.004+.008*np.sin(T*8+i+k),yy,zz],-1).astype(F);m=T<.97-.12*np.abs(noise(np.stack([A,0*T,0*T],-1).astype(F),60,i*3+k+5));o.append(sheet(X,m,.004))
    return join(o)
@part('siegelringe','kette','capeA')
def _(): return join([place(mesh(lambda q:torus(q,.036,.0075),(-.05,-.05,-.012),(.05,.05,.012),.0022*DETAIL),sgort(y,z+r*1.15,.04)+V(-.006,0,0),basis((-.35,1,0))) for y,z,r,l in SG])
# Siegel vorn an der Hueftkette
@part('siegelV','seal','hips')
def _(): return join([place(mesh(lambda q:seal(q/F(r/.022),.022,i)*F(r/.022),(-r*1.35,-r*1.35,-.03),(r*1.35,r*1.35,.045),.0032*DETAIL),c,basis(n)) for i,(c,n,r) in enumerate(((V(.46,-.52,1.10),(1,-.25,0),.070),))])
@part('siegelbandV','parch','hips')
def _(): return join([place(strip_paper(.050,.36-.05*k,k+7),V(.455,-.52+.035*(2*k-1),1.07),basis((1,-.25,0)),1.) for k in(0,1)])

# ---------- Kerzen ----------
def _laeufe(c,W):
    """Wachsfaeden: kriechen vom Sockel ueber die Kante und haengen verschieden lang herab"""
    o=[];fn=body('tuch')
    for w,l,r in W:
        a=np.radians(w);h=V(np.cos(a),np.sin(a),0);p=[]
        for s_ in np.linspace(.08,.42,14):
            q=V(c[0],c[1],0)+h*F(s_);zz=np.linspace(3.45,2.45,160,dtype=F);d=fn(np.stack([q[0]+0*zz,q[1]+0*zz,zz],-1));k=int(np.argmax(d<.030));z=float(zz[k]) if (d<.030).any() else -9
            if p and (z<p[-1][2]-.09): e=p[-1];p+=[(e[0]+h[0]*.020,e[1]+h[1]*.020,e[2]-.03),(e[0]+h[0]*.024,e[1]+h[1]*.024,e[2]-l*.55),(e[0]+h[0]*.022,e[1]+h[1]*.022,e[2]-l)];break
            p.append((float(q[0]),float(q[1]),z))
        n=len(p);t=np.linspace(0,1,n);o.append((p,list(np.interp(t,[0,.5,.85,1],[r*1.5,r*1.1,r*.75,r*1.05]))))
    return o
LAEUFE={'L':_laeufe((.04,1.09),((-26,.20,.017),(-4,.11,.013),(11,.27,.018),(33,.15,.014))),'R':_laeufe((.12,-.67),((-38,.16,.015),(-12,.25,.018),(6,.12,.013),(27,.21,.016)))}
for L,cs in(('L',KZ[:3]),('R',KZ[3:])):
    C=np.array([c[:3] for c in cs]).mean(0);lo,hi=C-V(.30,.34,.62),C+V(.52,.34,.46)
    def wx(P,cs=cs,L=L):
        d=candles(P,cs,3);b=body('tuch')(P)-F(.055);c=np.mean([k[:3] for k in cs],0);r=ln(P[:,:2]-V(c[0],c[1]));w=np.arctan2(P[:,1]-F(c[1]),P[:,0]-F(c[0]));rand=F(.158)+F(.018)*np.sin(w*2+1)+F(.010)*np.sin(w*5+2)
        for pf,r_ in LAEUFE[L]: d=smin(d,tube(P,pf,r_,.006),.014)
        return smin(d,np.maximum(np.maximum(b-F(.018)-F(.010)*noise(P,14,2),(r-rand)*F(.7)),np.maximum(P[:,2]-F(max(k[2] for k in cs)+.05),F(min(k[2] for k in cs)-.10)-F(.018)*np.sin(w*7+1)-P[:,2])),.020)+F(.002)*fbm(P,24,2)
    sdf('kerzen'+L,'wax','chest',lo,hi,.0040)(wx);sdf('docht'+L,'under','chest',lo,hi,.0030)(lambda P,cs=cs:U(*[tube(P,[(x,y,z+h-.01),(x+.004,y,z+h+.026)],[.006,.0045]) for x,y,z,a,h in cs]));sdf('flamme'+L,'flame','chest',lo,hi,.0034)(lambda P,cs=cs:flames(P,cs))

for t in dict.fromkeys(b[0] for b in BL): part(t,next(b[2] for b in BL if b[0]==t),next(b[1] for b in BL if b[0]==t))(lambda t=t:quaderteil(t))
def parts(only=None):
    body();body('tuch')
    T={'tuchOben':('oben',tuchOben),'umhang':('ruecken',tuchRuecken),'schurz':('vorn',tuchVorn),'hueftfetzen':('huefte',tuchHuefte)};need=[v for k,v in T.items() if only is None or k in only or (k in('tuchOben','umhang') and {'ketteRuecken','siegel','siegelbaender','siegelringe'}&set(only))]
    import multiprocessing as mp
    if need:
        with mp.get_context('fork').Pool(3) as p: p.starmap(_sim1,[(n,) for n,_ in need])
        os.environ['NEUTUCH']=''
    return fig.build(only=only)
def _sim1(n): sim(n,{'oben':tuchOben,'ruecken':tuchRuecken,'vorn':tuchVorn,'huefte':tuchHuefte}[n])
_b=dict(target=(0,0,1.744),span=6.138*.70,el=2,lens=200)
CLOSE={'blattv':dict(_b,az=0),'blatts':dict(_b,az=90),'blatth':dict(_b,az=180),'kopf':dict(target=(.9,0,2.50),span=1.55,az=-20,el=5),'kopfspiel':dict(target=(.7,0,2.6),span=1.9,az=-20,el=50),'schultern':dict(target=(-.2,0,3.0),span=3.6,az=-28,el=28),'faust':dict(target=(.2,1.0,1.7),span=1.7,az=50,el=8),'saeule':dict(target=(.4,-1.2,.9),span=2.0,az=-35,el=12),'tuer':dict(target=(.7,0,1.3),span=1.7,az=-18,el=6),'spiel50':dict(target=(0,0,1.75),span=4.6,az=-25,el=50)}
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.36)),'spine':('hips',(0,0,1.55)),'chest':('spine',(-.05,0,2.0)),'neck':('chest',(.0,0,2.30)),'head':('neck',(.42,-.03,2.36)),'jaw':('head',tp(V(.79,-.05,2.47)+KR_@(V(-.4,5.8,-1.5)*F(KS)))),
 'capeA':('chest',(-.74,0,3.02)),'capeB':('capeA',(-.86,0,1.75)),'skirtF':('hips',(.45,0,1.15)),'skirtB':('hips',(-.45,0,1.42)),
 'armL':('chest',SH['L']),'foreL':('armL',EL['L']),'handL':('foreL',WR['L']),'itemL':('handL',tp(WL+HL@V(.25,0,.12))),'armR':('chest',SH['R']),'foreR':('armR',EL['R']),'handR':('foreR',WR['R']),'itemR':('handR',tp(CP))}
for s,L in((1,'L'),(-1,'R')): JOINTS.update({'thigh'+L:('hips',lr(HIP,s)),'shin'+L:('thigh'+L,lr(KN,s)),'foot'+L:('shin'+L,lr(AN,s))})
