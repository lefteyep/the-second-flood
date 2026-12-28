"""UN_CryptColossus, Gruftkoloss: Gruftsteine, Ketten, wenige Riesenknochen. Grufttuer als Brustplatte, Steinsaeule als Keule.
Jeder Stein ist ein eigener Koerper mit eigenem Bruch; Steine sind je Glied (Knochen) zu einem Teil gesammelt."""
from untot import *
from untot import lid2d
H=3.8
KH=2.0     # Netzweite: Figur ist doppelt so gross wie der Grabwaechter
_m0=mesh
def mesh(fn,lo,hi,h,slack=0.): return _m0(fn,lo,hi,h*KH,slack)
FORMAT=(1500,1200)
fig=Fig('CryptColossus');_s0=fig.sdf;fig.sdf=lambda n,m,k,lo,hi,h,slack=0.:_s0(n,m,k,lo,hi,h*KH,slack);sdf=fig.sdf;part=fig.part
MATS={
 'gruft': dict(a='#84847F',b='#53545A',rough=.78,metal=0,f=3.2,bump=6.5,bf=24,edge='#BDB8A9',ew=.75,dirt='#12110F',dw=1.,rnd=.27,stain=.55,chip='#676860'),
 'tuer':  dict(a='#43464F',b='#2A2C33',rough=.62,metal=0,f=4,bump=4.,bf=26,edge='#868A92',ew=.75,dirt='#0E0E11',dw=.9,rnd=.05),
 'riesenknochen':dict(a='#B0A488',b='#7A6B51',rough=.62,metal=0,f=5,bump=3.,bf=45,edge='#D3C8AC',ew=.5,dirt='#221A11',dw=1.,stain=.35),
 'fuge':  dict(a='#3A3630',b='#23201C',rough=.92,metal=0,f=9,bump=2.,bf=50,edge='#575145',ew=.3,dirt='#0A0908',dw=.9),
 'kette': dict(a='#5B5E66',b='#34363C',rough=.45,metal=.92,f=12,bump=.7,bf=70,edge='#A9ADB2',ew=.85,dirt='#14100C',dw=.85,rust=.45),
 'beschlag':dict(a='#A3A4A2',b='#54565C',rough=.38,metal=1,f=9,bump=.6,bf=60,edge='#DDD8C8',ew=.8,dirt='#15130F',dw=.95,rust=.10),
}
# ---------- Gelenklagen ----------
def lr(v,s): return (v[0],v[1]*s,v[2])
HIP,KN,AN=(-.02,.42,1.42),(.10,.60,.88),(-.02,.68,.30)
SH=(.04,1.10,2.76)
EL={'L':(-.06,1.46,2.06),'R':(-.08,-1.46,2.06)};WR={'L':(.24,1.56,1.42),'R':(.44,-1.70,1.66)}
# ---------- Stein ----------
def scharf(p,seed,e=None,f=8.,a=.055,b=.020):
    """Muschelige Abschlaege (Kugelschalen mit scharfem Grat) und kleine Pickhiebe"""
    d1,_=cells(p,f,seed);c1,_=cells(p*V(1,1,.8),19.,seed+1);o=F(b)*np.maximum(F(.42)-c1,0)*(noise(p,3.3,seed+2)>-.25);k=F(a)*np.maximum(F(.50)-d1,0);return o+(k*e if e is not None else 0)
def stone(q,h,seed,tp=0.,ch=.018,brk=2,sh=None,frame=0,bands=(),tool=1.,crack=1.,deep=.10,fine=True,extra=None):
    """Behauener Quader, halbe Masse h. sh: Umriss in (y,z), dann ist x die Dicke. frame: Rahmenprofil auf +x. bands: umlaufende Kehlen"""
    r=np.random.default_rng(seed);h=np.asarray(h,F);x,y,z=q.T;s=1+F(tp)*np.clip(z/h[2],-1,1)
    if sh is None:
        D=np.stack([np.abs(x)-h[0]*s,np.abs(y)-h[1]*s,np.abs(z)-h[2]],-1);mx=D.max(-1);mid=D.sum(-1)-mx-D.min(-1);d=ln(np.maximum(D,0))+np.minimum(mx,0)
        for i,j in((0,1),(1,2),(0,2)): d=np.maximum(d,(D[:,i]+D[:,j]+F(ch))*F(.7071))
        ins=np.maximum(D[:,1],D[:,2]);rad=np.maximum(D[:,0],D[:,1])
    else:
        d2=poly(y,z,sh);dx=np.abs(x)-h[0];mx=np.maximum(d2,dx);mid=np.minimum(d2,dx);d=slab(d2,x,h[0],ch);ins=d2;rad=d2
    if frame: # Rahmen und versenktes Feld auf der Schauseite
        f=np.maximum(np.abs(ins+F(.055))-F(.011),h[0]*s-F(.018)-x);d=smax(d,-f,.004)
        if frame>1: d=smax(d,-np.maximum(ins+F(.095),h[0]*s-F(.022)-x),.008)
    for zz,w,dp in bands: d=smax(d,-(np.sqrt((z-F(zz))**2+np.maximum(-rad-0*z,0)**2)-F(w))if dp is None else -np.maximum(np.abs(z-F(zz))-F(w),-rad-F(dp)),.006)
    if extra: d=extra(q,d)
    # grosse Brueche an Ecken und Kanten
    for k in range(brk):
        n=r.choice([-1,1],3)*r.uniform(.35,1,3);
        if r.random()<.5: n[r.integers(3)]*=.12
        n=(n/np.linalg.norm(n)).astype(F)
        if sh is None: sup=(np.abs(n)*h).sum()
        else: sup=max(n[1]*a+n[2]*b for a,b in sh)+abs(n[0])*h[0]
        cut=q@n-F(sup-min(h)*r.uniform(.10,.42)*deep*10*.8);
        if fine: cut=cut+F(.020)*np.abs(noise(q,9,seed+k))+F(.007)*np.abs(noise(q,24,seed+k+3))-F(.012)
        d=smax(d,cut,.004)
    if not fine: return d
    m=np.abs(d)<.07
    if not m.any(): return d
    p=q[m];e=np.clip(1+mid[m]/F(.055),0,1);e=e*e;o=np.zeros(len(p),F);kl=F(np.clip(min(h)/.115,.30,1)) if sh is None else F(1)
    n1=noise(p,7,seed);o+=scharf(p,seed+1,e,8. if kl>.8 else 13.,.055*kl,.020*kl)+e*F(.010)*kl*np.abs(noise(p,23,seed+2))       # bestossene Kanten
    o+=F(.007)*noise(p,3.5,seed+4)+F(.0035)*np.abs(n1)+F(.0032)*fbm(p,26,3,seed+5)                                          # Flaeche
    o+=F(.016)*np.maximum(noise(p,24,seed+6)-F(.50),0)                                                                       # Loecher
    if tool: a=r.uniform(-.5,.5);t=p@V(.55,.75,.8+a);o+=F(.0017*tool)*np.sin(t*F(250)+3*n1)*sstep(-.1,.35,noise(p,3.1,seed+7))       # Scharrierung
    if crack:
        w=p+F(.05)*np.stack([noise(p,6,seed+8),noise(p,6,seed+9),n1],-1);c=noise(w,2.6,seed+10)+F(.05)*noise(p,20,seed+11)
        o+=F(.026*crack)*np.exp(-(c/F(.040))**2)*sstep(-.05,.30,noise(p,2.2,seed+12))
    d=d.copy();d[m]+=o;return d

def fr(up,fwd=(1,0,0)):
    """Rahmen: z entlang up, x moeglichst nach fwd"""
    z=norm(up);x=np.asarray(fwd,F);x=norm(x-z*(x@z));return np.stack([x,np.cross(z,x),z],-1).astype(F)
BL=[]      # alle Steine: (Teil, Knochen, Mitte, R, h, seed, opt)
_n=[100]
def add(teil,bone,c,R,h,**o): _n[0]+=7;BL.append((teil,bone,V(*c),np.asarray(R,F),np.asarray(h,F),o.pop('seed',_n[0]),o))
def course(teil,bone,c,R,h,cuts=((1,.0),),jit=.012,gap=.009,**o):
    """Steinlage: zerteilt einen Quader mit Fugen, versetzt die Stuecke leicht. cuts: (Achse, Lage -1..1)"""
    r=np.random.default_rng(_n[0]);P_=[(-np.asarray(h,F),np.asarray(h,F))]
    for ax,t in cuts:
        N=[]
        for lo,hi in P_:
            m=lerp(lo[ax],hi[ax],(t+1)/2);a=hi.copy();a[ax]=m-gap;b=lo.copy();b[ax]=m+gap;N+=[(lo,a),(b,hi)]
        P_=N
    for lo,hi in P_:
        c_=(lo+hi)/2;hh=(hi-lo)/2;hh=hh*(1+r.uniform(-.03,.05,3)).astype(F);j=r.normal(0,jit,3).astype(F);j[2]*=.3
        add(teil,bone,V(*c)+np.asarray(R,F)@(c_+j),np.asarray(R,F)@rot(*r.normal(0,1.6,3)),hh,**o)

# ---------- Rumpf: Mauerlagen ----------
ZT=[1.20,1.45,1.70,2.00,2.35,2.70,2.95,3.10];AT=[.36,.42,.44,.50,.58,.60,.52,.40];BT=[.52,.62,.60,.70,.88,.98,.90,.62]
def cx(z): return np.interp(z,[1.3,2.9],[0,.10])
def ring(z,o=0.,n=1441):
    a=np.linspace(-np.pi,np.pi,n);A=np.interp(z,ZT,AT)+o;B=np.interp(z,ZT,BT)+o;e=.80   # leicht kantig
    return np.stack([cx(z)+A*np.sign(np.cos(a))*np.abs(np.cos(a))**e,B*np.sign(np.sin(a))*np.abs(np.sin(a))**e,0*a+z],-1),a
_r=np.random.default_rng(5);zz=1.52
for j,hh in enumerate((.250,.285,.300,.300,.270)):
    zc=zz+hh/2;zz+=hh;S,a=ring(zc);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))];Lg=sl[-1]
    dy=[.40,.47,.53,.58,.52][j];i0=np.argmax((a>0)&(S[:,1]>dy));S0=sl[i0]-Lg/2          # Bogenlaenge ab Vorderseite bis zur Tuerkante
    span=Lg/2-S0;m=[4,4,4,5,4][j];w=_r.uniform(.75,1.25,m);w=w/w.sum()*span
    for sg in(1,-1):
        t=S0;ws=w if sg==1 else np.roll(w,1+j%2)
        for ww in ws:
            s0=Lg/2+sg*(t+ww/2);t+=ww;p=np.array([np.interp(s0,sl,S[:,k]) for k in range(3)]);q=np.array([np.interp(s0+.02,sl,S[:,k]) for k in range(3)])-p;q/=np.linalg.norm(q);n=np.array([q[1],-q[0],0])
            back=abs(p[1])<.42 and p[0]<0
            dep=.15;R=np.stack([n,q,[0,0,1]],-1).astype(F)@rot(_r.normal(0,1.5),-6*(j-2.2)/2+_r.normal(0,1.5),_r.normal(0,2))
            add('steinRumpf' if j>1 else 'steinBauch','chest' if j>1 else 'spine',p-n*(dep-.0)+n*_r.normal(0,.022),R,(dep,ww/2-.010,hh/2-.009),frame=int(_r.random()<.28),brk=int(_r.integers(1,4)))
# Becken
B0=fr((0,0,1))
add('steinBecken','hips',(.17,0,1.36),B0@rot(0,8,0),(.24,.25,.20),tp=.22,frame=2,brk=2)
add('steinBecken','hips',(-.22,0,1.38),B0@rot(0,-8,0),(.20,.27,.22),tp=.15,frame=1)
for s in(1,-1): course('steinBecken','hips',(-.01,s*.44,1.44),B0@rot(s*-8,0,0),(.33,.20,.145),cuts=((0,-.15*s),),tp=.10,bands=((.085,.012,.020),))
add('steinRumpf','chest',(.36,0,3.05),B0@rot(0,8,3),(.21,.235,.095),brk=2);add('steinRumpf','chest',(-.10,0,3.02),B0@rot(0,-4,-4),(.24,.27,.11),brk=2)
# Schultern: Sockelplatte mit Gesims, darauf Mauerstuecke
def shR(s): return fr((-.04,s*.24,1))
def shp_(s,p): return V(.05,s*1.08,2.99)+shR(s)@V(p[0],p[1],p[2])
def arch(q,d):   # Mauerstueck mit gebrochenem Spitzbogenfenster
    x,y,z=q.T;e=np.maximum(np.maximum(ln(np.stack([x-F(.10),z+F(.06)],-1))-F(.235),ln(np.stack([x+F(.10),z+F(.06)],-1))-F(.235)),-(z+F(.06)));e=np.minimum(e,np.maximum(np.abs(x)-F(.135),np.abs(z+F(.20))-F(.15)))
    d=smax(d,-np.maximum(e-F(.045),F(.075)-np.abs(y)),.006);d=smax(d,-e,.008)
    return smax(d,(x*F(.55)+z*F(.835))-F(.235)+F(.05)*np.abs(noise(q,6,3))+F(.012)*np.abs(noise(q,20,4)),.005)
for s,L in((1,'L'),(-1,'R')):
    R=shR(s);t='steinSchulter'+L;b='clav'+L
    course(t,b,shp_(s,(0,0,0)),R,(.48,.46,.135),cuts=((0,.12*s),(1,.05)),brk=3,bands=((-.045,.022,.045),),jit=.008)
    course(t,b,shp_(s,(.0,-s*.02,-.235)),R,(.36,.34,.095),cuts=((0,-.2*s),),tp=.14,brk=2)
    add(t,b,V(.22,s*.50,3.04),B0@rot(s*14,-4,s*10),(.25,.21,.135),brk=2);add(t,b,V(-.22,s*.50,3.05),B0@rot(s*12,5,s*-6),(.20,.22,.150),brk=3)
R=shR(1);TOP=dict(top=1)
add('steinSchulterL','clavL',shp_(1,(.02,.27,.485)),R@rot(-3,0,4),(.34,.115,.345),brk=2,extra=arch,**TOP)
course('steinSchulterL','clavL',shp_(1,(-.28,-.02,.265)),R,(.155,.20,.120),cuts=((1,.1),),brk=2,**TOP)
add('steinSchulterL','clavL',shp_(1,(-.29,.03,.480)),R@rot(3,2,13),(.125,.15,.090),brk=4,deep=.14,**TOP)
R=shR(-1)
course('steinSchulterR','clavR',shp_(-1,(-.03,-.20,.275)),R,(.39,.20,.135),cuts=((0,.25),(0,-.35)),brk=2,**TOP)
course('steinSchulterR','clavR',shp_(-1,(-.12,-.20,.515)),R,(.26,.18,.100),cuts=((0,-.2),),brk=4,deep=.14,**TOP)
add('steinSchulterR','clavR',shp_(-1,(-.24,-.17,.695)),R@rot(4,0,-14),(.13,.15,.075),brk=4,deep=.14,**TOP)
add('steinSchulterR','clavR',shp_(-1,(.30,.12,.215)),R@rot(4,0,24),(.12,.10,.075),brk=4,deep=.14,**TOP)
# Arme
def limb(teil,bone,a,b,t,h,fwd=(1,0,0),**o):
    a,b=V(*a),V(*b);course(teil,bone,lerp(a,b,F(t)),fr(a-b,fwd),h,**o)
for s,L in((1,'L'),(-1,'R')):
    S_,E,W=lr(SH,s),EL[L],WR[L]
    limb('steinArm'+L,'arm'+L,S_,E,.20,(.25,.23,.150),cuts=((1,.15*s),),tp=.06)
    limb('steinArm'+L,'arm'+L,S_,E,.60,(.215,.20,.135),cuts=((0,-.1),),tp=.05,frame=1)
    limb('steinUnterarm'+L,'fore'+L,E,W,.24,(.215,.205,.125),cuts=((0,.2),),tp=-.07)
    limb('steinUnterarm'+L,'fore'+L,E,W,.58,(.250,.235,.130),cuts=((1,-.2*s),),tp=-.05,bands=((.0,.011,.016),))
    limb('steinUnterarm'+L,'fore'+L,E,W,.90,(.265,.250,.095),cuts=((0,-.25),),tp=.04,brk=3)
    # Beine
    H_,K,A=lr(HIP,s),lr(KN,s),lr(AN,s);b='thigh'+L;f=(1,s*.22,0)
    limb('steinSchenkel'+L,b,H_,K,.20,(.28,.235,.150),f,cuts=((0,.1*s),),tp=.08)
    limb('steinSchenkel'+L,b,H_,K,.70,(.25,.215,.120),f,cuts=((1,.2),),tp=.08,frame=1)
    b='shin'+L
    limb('steinWade'+L,b,K,A,.22,(.24,.225,.110),f,cuts=((0,-.3),),tp=-.07)
    limb('steinWade'+L,b,K,A,.58,(.275,.260,.120),f,cuts=((1,-.15*s),(0,.1)),tp=-.07)
    limb('steinWade'+L,b,K,A,.93,(.300,.285,.080),f,cuts=((0,.3),),tp=-.03,bands=((.01,.012,.022),),brk=3)
    FR_=rot(0,0,s*13);o=V(A[0],A[1],0);b='foot'+L
    course('steinFuss'+L,b,o+FR_@V(.02,0,.130),FR_,(.33,.300,.120),cuts=((0,-.35),),tp=-.05,brk=2)
    for k,(yy,wx,ln_) in enumerate(((-.205,.100,.15),(.0,.105,.175),(.205,.095,.14))): add('steinFuss'+L,b,o+FR_@V(.36+ln_,yy*1.0,.098),FR_@rot(0,5,yy*-30),(ln_,wx-.004,.092),tp=-.06,brk=3)
# Knieplatten: Sargform
def kneeR(s): return basis(norm((1,s*.24,.10)))@np.array([[0,1,0],[0,0,1],[1,0,0]],F)   # x aussen, y quer, z hoch
KV=[(a*1.0,b) for a,b in coffin(.36,.46,.62,.52,.34)]
for s,L in((1,'L'),(-1,'R')): add('steinKnie'+L,'shin'+L,V(*lr(KN,s))+V(.265,s*.06,-.02),kneeR(s),(.065,.18,.23),sh=KV,frame=2,brk=2,ch=.03)
# ---------- Haende aus Quadern. Lokal: x Handgelenk->Knoechel, y Griffachse (Daumen +y), z Innenseite ----------
def hand(L,W,HR,rg):
    W=V(*W);HR=np.asarray(HR,F);cxx,cz=.27,.10+rg;t='steinHand'+L
    def q(c,R,h,b,tt,**o): o.setdefault('deep',.055);o.setdefault('crack',.5);add(tt,b,W+HR@V(*c),HR@np.asarray(R,F),h,**o)
    q((.115,.115,.0),np.eye(3),(.125,.108,.100),'hand'+L,t,brk=2);q((.115,-.115,.0),np.eye(3),(.125,.108,.095),'hand'+L,t,brk=2)
    for i,y in enumerate((.176,.058,-.060,-.176)):
        w=.053;k=(1.,1.05,1.,.92)[i]
        q((.325*1.0,y,.030),rot(0,20,0),(.095*k,w,.075),'fing'+L,'steinFinger'+L,brk=2)                     # Grundglied
        q((cxx+rg+.085,y,cz+.010),rot(0,rg*-20,0),(.062,w-.003,.105*k if rg>.05 else .085),'fing'+L,'steinFinger'+L,brk=2) # Mittelglied
        q((cxx+.045,y,cz+rg+.065),rot(0,18,0),(.085*k,w-.005,.058),'fing'+L,'steinFinger'+L,brk=2)              # Endglied
    q((.10,.205,.115),rot(-15,-35,0),(.075,.060,.085),'thumb'+L,'steinFinger'+L,brk=0)
    q((.215,.190,cz+rg+.055),rot(0,8,-18),(.095,.057,.058),'thumb'+L,'steinFinger'+L,brk=0)
    return W+HR@V(cxx,0,cz)
CY=norm((.16,-.40,.90))                          # Saeule: Richtung zum schweren Ende
HRR=hand_frame(V(*WR['R'])-V(*EL['R']),CY,(0,1,0));RG=.135;CS=1.10
GO=hand('R',WR['R'],HRR,RG)
HRL=hand_frame(V(*WR['L'])-V(*EL['L'])*1.0,norm((1,.05,.45)),(0,-1,0));GL=hand('L',WR['L'],HRL,.02)

# ---------- Sonderstuecke ----------
DO,DR=V(.68,0,2.20),basis((1,0,-.07));DV=coffin(1.22,1.72,.62,.56,.30);DI=coffin(.98,1.47,.62,.56,.30)
BO,BR=V(-.655,0,2.74),basis((-1,0,.12));BV=coffin(1.20,2.12,.60,.50,.27)
HO=V(.47,0,3.365);HRt=rot(0,9,0)
def doorframe(P,fine=True):
    q=(P-DO)@DR;x,y,z=q.T;d2=poly(x,y,DV);d=slab(np.abs(d2+F(.075))-F(.075),z,.130,.022)
    d=smax(d,-np.maximum(np.abs(d2+F(.055))-F(.010),F(.108)-z),.005);d=smax(d,-np.maximum(np.abs(d2+F(.095))-F(.007),F(.112)-z),.004)
    d=smin(d,slab(np.maximum(np.abs(y-F(.86))-F(.055),np.abs(x)-F(.40)),z-F(.02),.150,.025),.004)                              # Sturz
    d=smin(d,slab(np.maximum(np.abs(y+F(.86))-F(.055),np.abs(x)-F(.375)),z-F(.03),.160,.025),.004)                             # Schwelle
    if not fine: return d
    # Fugen im Gewaende
    for a,b in((1,.36),(-1,.30),(1,-.18),(-1,-.27),(1,-.60),(-1,-.63)): d=np.where(x*a>0,smax(d,-np.maximum(np.abs(y-F(b))-F(.0055),F(.03)-z),.006),d)
    e=np.clip(1-np.minimum(np.abs(d2),np.abs(d2+F(.15)))/F(.05),0,1)*np.clip(1-np.abs(z-F(.13))/F(.05),0,1)
    b=np.maximum(ell(q,(-.50,.52,.13),(.13,.10,.10)),0*x-1)+F(.03)*noise(q,14,5);d=smax(d,-b,.006)
    return d+scharf(q,6,e,9.,.05,.013)+F(.004)*np.abs(noise(q,8,2))+F(.0030)*fbm(q,28,3,3)+F(.018)*np.exp(-((noise(q,3.1,9)+F(.05)*noise(q,20,4))/F(.04))**2)*(noise(q,2.3,8)>.12)
@sdf('tuerrahmen','gruft','chest',(.38,-.66,1.24),(.98,.66,3.18),.0042)
def _(P): return doorframe(P)
def wing(P):
    q=(P-DO)@DR;x,y,z=q.T;d2=poly(x,y,DI);ax=np.abs(x);d=slab(np.maximum(d2-F(.03),F(.006)-ax),z-F(.02),.062,.006)
    pn=np.maximum(np.maximum(d2+F(.085),F(.055)-ax),-1)                                      # Felder je Fluegel
    for lo,hi in((-.66,-.40),(-.33,.05),(.12,.62)): p=np.maximum(pn,np.abs(y-F((lo+hi)/2))-F((hi-lo)/2));d=smax(d,-np.maximum(p,F(.060)-z),.012);d=smin(d,np.maximum(np.maximum(p+F(.035),z-F(.076)),F(.0)-z),.010)
    e=.0;return d+F(.0035)*np.abs(noise(q,9,2))+F(.0022)*fbm(q,34,3,3)+F(.016)*np.exp(-((noise(q,2.7,19)+F(.05)*noise(q,20,4))/F(.035))**2)*(noise(q,2.0,3)>.15)
@sdf('tuerfluegel','tuer','chest',(.60,-.56,1.42),(.86,.56,3.0),.0038)
def _(P): return wing(P)
def strap(x,y,yy,L):
    """Tuerband mit Lilienspitze, von der Kante zur Mitte"""
    u=np.abs(x);w=np.interp(u,[.06,.10,.16,.20,.5],[.0,.036,.016,.026,.040]).astype(F);d=np.maximum(np.abs(y-F(yy))-w,F(.05)-u)*F(.85)
    c=np.abs(np.sqrt((u-F(.185))**2+(np.abs(y-F(yy))-F(.055))**2)-F(.036))-F(.011);return np.minimum(d,c)
@sdf('tuerbeschlag','beschlag','chest',(.64,-.60,1.38),(.96,.60,3.02),.0030)
def _(P):
    q=(P-DO)@DR;x,y,z=q.T;d2=poly(x,y,DI);o=F(.0035)*noise(q,16,3);z=z+o
    rim=slab(np.abs(d2+F(.022))-F(.020),z-F(.085),.014,.006);b=[slab(np.maximum(strap(x,y,yy,0),d2+F(.004)),z-F(.094),.0125,.005) for yy in(.085,-.365)]
    sp=slab(np.maximum(np.abs(np.abs(x)-F(.030))-F(.020),np.maximum(d2+F(.02),0*x-1)),z-F(.086),.012,.005);sp=np.maximum(sp,-(np.abs(x)-F(.008)))
    cr=slab(crown2d(x,y-F(.365),.245),z-F(.098),.030,.011);ld=slab(np.maximum(lid2d(x,y-F(.36),.66,.60,.011),0*x-1),z-F(.092),.014,.005)
    es=slab(poly(x,y+F(.155),coffin(.20,.24,.62,.55,.34)),z-F(.095),.030,.010);kn=ell(q,(0,-.115,.140),(.036,.036,.045));hol=slab(np.maximum(np.minimum(np.sqrt(x*x+(y+F(.205))**2)-F(.013),np.maximum(np.abs(x)-F(.006),np.abs(y+F(.225))-F(.018))),0*x-1),z-F(.12),.02)
    kk=np.stack([x,y,z],-1);w1=walk(DI,.150,.022);rv=rivets(kk,w1,.0125,0,.100);r2=rivets(kk,[(sx*xx,yy) for yy in(.085,-.365) for sx in(1,-1) for xx in(.24,.34)],.0125,0,.108)
    return U(rim,*b,sp,ld,cr,smax(es,-hol,.003),kn,rv,r2)+F(.0022)*fbm(q,24,3,4)+F(.012)*np.maximum(noise(q,13,8)-F(.55),0)
RT=basis((.97,0,.25));RO=DO+DR@V(0,-.235,.155)
@sdf('tuerring','beschlag','chest',RO-V(.12,.20,.20),RO+V(.12,.20,.20),.0026)
def _(P):
    q=(P-RO)@DR;q=q@rot(6,0,0);a=np.arctan2(q[:,0],q[:,1]);r=F(.0195)+F(.004)*np.sin(a*14)*(np.abs(a)>.7)+F(.004)*(np.abs(np.abs(a)-F(.75))<.07);return torus(q,.125,0)-r+F(.0014)*fbm(q,40,2)
@sdf('rueckenstein','tuer','chest',(-1.0,-.68,1.55),(-.30,.68,3.92),.0042)
def _(P):
    q=(P-BO)@BR;p=np.stack([q[:,2],q[:,0],q[:,1]],-1);u,y=q[:,0],q[:,1]
    def ex(p,d):
        n=np.abs(p[:,0]);d2=poly(p[:,1],p[:,2],BV);d=smax(d,-np.maximum(d2+F(.105),F(.070)-n),.012);d=smin(d,slab(np.abs(d2+F(.165))-F(.012),n-F(.070),.016,.008),.005)
        d=smin(d,slab(crown2d(p[:,1],p[:,2]-F(.42),.255),n-F(.070),.034,.012),.006);c=np.abs(p[:,1]);d=smin(d,slab(np.abs(poly(p[:,1],p[:,2]+F(.36),coffin(.42,.86,.62,.55,.30)))-F(.016),n-F(.070),.022,.010),.006)
        return smax(d,-(np.maximum(np.abs(d2+F(.045))-F(.009),F(.078)-n)),.004)
    return stone(p,(.095,.60,1.06),77,sh=BV,ch=.03,brk=3,extra=ex,crack=1.4,deep=.35,tool=.25)
# ---------- Kopf: Grabhelm aus Stein ----------
def helmsolid(q):
    x,y,z=q.T;f=poly(y,z,coffin(.40,.56,.60,.66,.38));s=poly(x,z,[(.215,-.27),(.255,-.05),(.235,.10),(.130,.255),(-.13,.27),(-.22,.12),(-.23,-.25)]);t=poly(x,y,[(.262,.0),(.215,.105),(.05,.215),(-.17,.19),(-.23,.09),(-.23,-.09),(-.17,-.19),(.05,-.215),(.215,-.105)])
    return smax(smax(f,s,.012),t,.012)
@sdf('kopf','gruft','head',HO-V(.32,.28,.36),HO+V(.34,.28,.36),.0017)
def _(P):
    q=(P-HO)@HRt;x,y,z=q.T;d=helmsolid(q);ay=np.abs(y)
    fc=poly(y,z+F(.075),coffin(.250,.330,.72,.50,.30));d=smax(d,-np.maximum(fc,F(.130)-x),.010)     # versenktes Gesichtsfeld
    d=smin(d,smax(ell(q,(.120,0,-.09),(.105,.112,.20)),-(z+F(.255)),.01),.012)                                              # gemeisseltes Antlitz
    d=smin(d,tube(np.stack([x,ay,z],-1),[(.226,0,.012),(.212,.055,.022),(.165,.108,.004)],[.021,.021,.018]),.016)          # Brauenbalken
    d=smin(d,tube(q,[(.225,0,.01),(.238,0,-.060),(.247,0,-.098)],[.012,.016,.021]),.014)                                   # Nase
    d=smax(d,-ell(np.stack([x,ay,z],-1),(.225,.053,-.026),(.060,.033,.021),rot(-8,0,0)),.008)                               # leere Augen
    d=smax(d,-(np.maximum(np.maximum(np.abs(z+F(.150)+F(.10)*ay)-F(.0035),ay-F(.044)),F(.205)-x)),.004)                               # geschlossener Mund
    d=smin(d,smax(ell(q,(.190,0,-.232),(.045,.060,.050)),-(z+F(.28)),.01),.014)
    d=smax(d,-(np.maximum(np.abs(ay-F(.006))-F(.0045),np.maximum(F(.06)-z,-(d+F(.012))))),.004)
    m=np.abs(d)<.05;o=np.zeros(len(d),F);p=q[m];o[m]=scharf(p*F(1.7),5,None,b=.007)+F(.0040)*np.abs(noise(p,16,2))+F(.0022)*fbm(p,42,3,3)+F(.014)*np.exp(-((noise(p,4.3,11)+F(.06)*noise(p,24,4))/F(.040))**2)*(noise(p,3.,8)>.1)+F(.02)*np.maximum(np.abs(noise(p,13,7))-F(.42),0)
    return d+o
@sdf('kopfreif','beschlag','head',HO-V(.34,.30,.10),HO+V(.36,.30,.46),.0026)
def _(P):
    q=(P-HO)@HRt;x,y,z=q.T;d=helmsolid(q);a=np.arctan2(y,x);zb=z-F(.092)-F(.02)*np.cos(a);band=slab(np.abs(zb)-F(.030),d-F(.006),.013,.006)
    k=a/F(2*np.pi/9);kk=np.round(k);u=(k-kk);brok=np.isin(np.mod(kk,9),(2,6));top=np.where(brok,F(.052),F(.150)+F(.03)*np.cos(a));wd=F(.33)*(1-np.clip((zb-F(.02))/top,0,1))+F(.02)
    zk=np.maximum(np.maximum((np.abs(u)-wd)*F(.13),zb-top+F(.02)*noise(q,30,2)),-zb);rr=np.maximum(d,-1);tt=poly(x,y,[(.262,.0),(.215,.105),(.05,.200),(-.17,.17),(-.23,.09),(-.23,-.09),(-.17,-.17),(.05,-.200),(.215,-.105)]);sp=slab(zk,tt+F(.012)-F(.10)*(zb-F(.03)),.014,.005)
    return U(band,sp,rivets(np.stack([a*F(.24),zb,d],-1),[(t*.24*.698,0) for t in range(-4,5)],.011,0,.019))+F(.0016)*fbm(q,40,3,3)
# ---------- Kern (Moertel und Bruchstein hinter den Fugen) ----------
def rubble(P,s=0): a,b=cells(P,7.5,s);return F(.022)*np.exp(-((b-a)/F(.12))**2)+F(.005)*fbm(P,22,3,s)
def torso(P,o=0.):
    z=P[:,2];a=np.interp(z,ZT,AT).astype(F)+F(o);b=np.interp(z,ZT,BT).astype(F)+F(o);return (np.sqrt(((P[:,0]-cx(z).astype(F))/a)**2+(P[:,1]/b)**2+1e-9)-1)*np.minimum(a,b)
@sdf('kernRumpf','fuge','chest',(-.75,-1.05,1.45),(.85,1.05,3.22),.0060)
def _(P): return U(smax(torso(P,-.105),np.maximum(1.50-P[:,2],P[:,2]-3.02),.04),cap(P,(.20,0,2.85),(.38,0,3.10),.22,.13),box(P,DO-V(.10,0,0),(.13,.40,.60),.05),box(P,BO+V(.16,0,-.1),(.12,.42,.55),.05))+rubble(P)
@sdf('kernBecken','fuge','hips',(-.50,-.72,1.10),(.50,.72,1.66),.0060)
def _(P): return U(ell(P,(0,0,1.45),(.34,.56,.24)),box(P,(0,0,1.36),(.28,.24,.18),.05))+rubble(P,3)
for s,L in((1,'L'),(-1,'R')):
    S_,E,W=V(*lr(SH,s)),V(*EL[L]),V(*WR[L]);lo,hi=np.minimum(S_,E)-.26,np.maximum(S_,E)+.26
    fig.sdf('kernSchulter'+L,'fuge','clav'+L,shp_(s,(0,0,0))-V(.45,.45,.35),shp_(s,(0,0,0))+V(.45,.45,.35),.0060)(lambda P,s=s:cap(P,(.03,s*.80,2.86),(.03,s*1.18,2.90),.22,.19)+rubble(P,4))
    fig.sdf('kernArm'+L,'fuge','arm'+L,lo,hi,.0060)(lambda P,S_=S_,E=E:cap(P,S_+V(0,0,.05),lerp(S_,E,F(.68)),.18,.15)+rubble(P,5))
    lo,hi=np.minimum(E,W)-.24,np.maximum(E,W)+.24
    fig.sdf('kernUnterarm'+L,'fuge','fore'+L,lo,hi,.0060)(lambda P,E=E,W=W:cap(P,lerp(E,W,F(.22)),lerp(E,W,F(1.02)),.15,.17)+rubble(P,6))
    Hp,K,A=V(*lr(HIP,s)),V(*lr(KN,s)),V(*lr(AN,s))
    fig.sdf('kernSchenkel'+L,'fuge','thigh'+L,np.minimum(Hp,K)-.27,np.maximum(Hp,K)+.27,.0060)(lambda P,Hp=Hp,K=K:cap(P,Hp,lerp(Hp,K,F(.8)),.20,.16)+rubble(P,7))
    fig.sdf('kernWade'+L,'fuge','shin'+L,np.minimum(K,A)-.27,np.maximum(K,A)+.27,.0060)(lambda P,K=K,A=A:cap(P,lerp(K,A,F(.2)),A,.16,.20)+rubble(P,8))
    # Riesenknochen: Oberarm und Schenkel, sichtbar an Ellbogen und Knie
    n=norm(E-S_);fig.sdf('knochenArm'+L,'riesenknochen','arm'+L,lo-V(.1,.1,0),np.maximum(S_,E)+.22,.0034)(lambda P,S_=S_,E=E:longbone(P,S_,E-norm(E-S_)*.02,.088,1.7,2.1,(.35,1,0)))
    u=norm(W-E);sd=norm(np.cross(u,(0,1,0)));fig.sdf('knochenUnterarm'+L,'riesenknochen','fore'+L,lo,hi,.0034)(lambda P,E=E,W=W,u=u,sd=sd:U(longbone(P,E+u*.05+sd*.045,W,.066,1.7,1.4),ell(P,E-sd*.095+u*.0,(.075,.085,.085))))
    k=norm(A-K);fig.sdf('knochenBein'+L,'riesenknochen','thigh'+L,np.minimum(Hp,K)-.25,np.maximum(Hp,K)+.25,.0034)(lambda P,Hp=Hp,K=K,s=s:longbone(P,Hp,K+V(0,0,.04),.100,1.6,2.1,(-s*.2,1,0)))
# Riesenrippen umgreifen die Flanken
RP=[(2.02,.30,.055),(1.80,.27,.050),(1.60,.25,.046)]
def ribs(P,s):
    q=P*V(1,s,1);d=None
    for z,dr,r in RP:
        S,a=ring(z,.050);pts=[];
        for t in np.linspace(168,24,13): i=np.argmin(np.abs(a-np.radians(t)));p=S[i].copy();p[2]=z+.16-dr*((168-t)/144)**1.3;pts.append(p)
        k=np.linspace(0,1,13);rr=r*(1.25-.55*k**1.5);e=tube(q,pts,rr,.02);d=e if d is None else np.minimum(d,e)
    return d+F(.007)*noise(q,9,3)+F(.006)*np.abs(noise(q*V(.5,.5,2.2),15,5))+F(.0025)*fbm(q*V(1,1,2),40,3)+F(.010)*np.maximum(noise(q,21,6)-F(.45),0)+F(.008)*np.exp(-(noise(q,6,8)/F(.05))**2)*(noise(q,4,2)>.2)
for s,L in((1,'L'),(-1,'R')):
    fig.sdf('rippen'+L,'riesenknochen','spine',(-.75,.0,1.25) if s>0 else (-.75,-.95,1.25),(.75,.95,2.32) if s>0 else (.75,.0,2.32),.0036)(lambda P,s=s:ribs(P,s))

# ---------- Koerper fuer Kollision (grobe Steine) ----------
_C={}
def body(top=True):
    if top in _C: return _C[top]
    from scipy.ndimage import map_coordinates
    lo=V(-1.5,-2.2,-.1);hh=.022;n=np.array([150,200,190]);v=np.full(n,.5,F)
    def put(fn,a,b):
        i0=np.maximum(np.floor((np.asarray(a)-lo)/hh).astype(int),0);i1=np.minimum(np.ceil((np.asarray(b)-lo)/hh).astype(int)+1,n)
        g=np.stack(np.meshgrid(*[lo[k]+hh*np.arange(i0[k],i1[k]) for k in range(3)],indexing='ij'),-1).astype(F);w=v[i0[0]:i1[0],i0[1]:i1[1],i0[2]:i1[2]];np.minimum(w,fn(g.reshape(-1,3)).reshape(w.shape),out=w)
    for t,b,c,R,h,sd,o in BL:
        if o.get('top') and not top: continue
        e=np.abs(R)@h+.22;put(lambda P:box((P-c)@R,(0,0,0),h,.02),c-e,c+e)
    put(lambda P:doorframe(P,False),(.2,-.9,1.1),(1.2,.9,3.3));put(lambda P:box((P-DO)@DR,(0,0,0),(.5,.70,.09),.03),(.2,-.9,1.1),(1.2,.9,3.3))
    put(lambda P:slab(poly(*((P-BO)@BR).T[:2],BV),((P-BO)@BR)[:,2],.10),(-1.2,-.9,1.3),(-.2,.9,4.0));put(lambda P:helmsolid((P-HO)@HRt)-F(.02),HO-.5,HO+.5)
    put(lambda P:torso(P,-.05)+np.maximum(P[:,2]-3.0,0),(-.9,-1.2,1.3),(.9,1.2,3.15))
    for s in(1,-1): put(lambda P:ribs(P,s),(-.9,-1.1,1.2),(.9,1.1,2.4))
    for s,L in((1,'L'),(-1,'R')): put(lambda P:U(cap(P,lr(SH,s),EL[L],.17),cap(P,EL[L],WR[L],.16),cap(P,lr(HIP,s),lr(KN,s),.2),cap(P,lr(KN,s),lr(AN,s),.2)),(-.6,-1.9 if s<0 else 0,.1),(.7,1.9 if s>0 else 0,3.1))
    f=lambda P:map_coordinates(v,((np.asarray(P,F)-lo)/hh).T,order=1,mode='nearest').astype(F);_C[top]=f;return f
def taut(cp,off,step=.03,it=160,closed=False,pull=.5,ends=False):
    """Spannt eine Kette straff ueber den Koerper: glaetten und wieder hinausschieben"""
    fn=body();p=resample(cp,step)
    if ends:
        for i in(0,-1):
            for _ in range(8): p[i]+=grad(fn,p[i:i+1] if i==0 else p[-1:],.03)[0]*np.clip(off-fn(p[i:i+1] if i==0 else p[-1:])[0],-.05,.05)
    for k in range(it):
        q=p.copy();a=np.roll(p,1,0);b=np.roll(p,-1,0);m=(a+b)/2;p=p+(m-p)*F(pull)
        if not closed: p[0],p[-1]=q[0],q[-1]
        for _ in range(2): d=fn(p);w=d<off;
        if w.any(): p[w]+=grad(fn,p[w],.03)*(off-d[w])[:,None]
        if not closed: p[0],p[-1]=q[0],q[-1]
    return p
def kette(pts,L=.125,w=.0165,seed=0,h=None):
    """Grobe Schmiedeglieder, drei Formen, geschlagene Flaechen"""
    lk=[]
    for k in range(3):
        def fn(q):
            x=np.maximum(np.abs(q[:,0])-F(L*.26),0);d=torus(np.stack([x,q[:,1],q[:,2]],-1),L*.31,w);d=np.maximum(d,np.abs(q[:,2])-F(w*.86));return d-F(w*.16)*np.exp(-((q[:,0]-F(L*.1*k))/F(w*.7))**2)*(q[:,1]>0)+F(w*.16)*noise(q,1.1/w*.35,k)+F(w*.05)*fbm(q,2/w*.5,2,k)
        e=L*.78;lk.append(mesh(fn,(-e,-e*.75,-w*1.5),(e,e*.75,w*1.5),(h or w*.25)*DETAIL**.6))
    p=resample(pts,L*.80);r=np.random.default_rng(seed);out=[];
    for i in range(len(p)-1):
        t=norm(p[i+1]-p[i]);s=norm(np.cross(t,(.13,.21,.97) if abs(t[2])<.9 else (1,.1,0)));u=np.cross(t,s);a=np.radians((45 if i%2 else -45)+r.uniform(-12,12));y=s*np.cos(a)+u*np.sin(a);out.append(place(lk[r.integers(3)],(p[i]+p[i+1])/2,np.stack([t,y,np.cross(t,y)],-1)))
    return join(out)
def loop(c,R,rx,ry,t0,t1,dz=0.,n=60):
    """Schraubenlinie um ein Glied. R: Rahmen, z entlang"""
    a=np.radians(np.linspace(t0,t1,n));return (V(*c)+np.stack([rx*np.cos(a),ry*np.sin(a),np.linspace(0,1,n)*dz],-1)@np.asarray(R,F).T).astype(F)

def oese(p,out,s=1.):
    """Schmiedeplatte in Sargform mit Buegel, haelt ein Kettenende"""
    fn=body();p=V(*p);n=grad(fn,p[None],.03)[0] if out is None else norm(out);up=(0,0,1) if abs(n[2])<.9 else (1,0,0);vs=coffin(.115,.150,.62,.55,.32)
    def g(q):
        pl=slab(poly(q[:,0],q[:,1],vs),q[:,2],.013,.006);b=torus(np.stack([q[:,0],q[:,2]-F(.018),q[:,1]],-1),.034,.0125);rv=rivets(q,[(0,.050),(0,-.052),(.036,.018),(-.036,.018)],.0095,0,.013);return U(smin(pl,b,.004),rv)+F(.0016)*fbm(q,38,3)
    return place(mesh(g,(-.075,-.095,-.02),(.075,.095,.075),.0017*DETAIL),p-n*.020,basis(n,up),s)
# ---------- Ketten ----------
def dp(x,y,z=.17): return DO+DR@V(x,y,z)
@part('ketteBrust','kette','chest')
def _():
    out=[]
    for s in(1,-1):
        for y,x,z1 in((.33,.59,2.62),(-.30,.52,2.02)):
            S,a=ring(z1,.16);m=(a>np.radians(48))&(a<np.radians(150));q=S[m][::40]*V(1,s,1);out+=[kette(taut(np.concatenate([[dp(s*(x-.035),y,.165)],q,[V(-.62,s*.50,z1+.02)]]),.026),seed=s+3),oese(dp(s*(x-.045),y,.150),DR[:,2])]
    return join(out)
@part('ketteQuer','kette','chest')
def _(): return kette(taut([shp_(1,(.42,-.30,.10)),V(.78,.62,2.75),V(.95,.30,2.0),V(.90,-.05,1.62),V(.62,-.50,1.50),V(.1,-.74,1.50)],.030),.140,.0190,5)
@part('ketteHuefte','kette','hips')
def _():
    a=np.radians(np.linspace(-180,180,80));p=np.stack([.05+.58*np.cos(a),.82*np.sin(a),1.45-.07*np.cos(a)],-1).astype(F);b=taut(p[:-1],.026,closed=True);b=np.concatenate([b,b[:1]])
    hg=[sag((.56,.30,1.40),(.50,.44,1.37),.20),sag((.55,-.34,1.40),(.60,-.36,.86),0),sag((-.50,.30,1.42),(-.46,-.32,1.42),.22)]
    return join([kette(b,.13,.0175,7)]+[kette(q,.105,.0140,8+i) for i,q in enumerate(hg)])
for s,L in((1,'L'),(-1,'R')):
    def _f(s=s,L=L):
        a,b=V(*EL[L]),V(*WR[L]);R=fr(a-b);c=lerp(a,b,F(.30));p=loop(c,R,.33,.32,s*20,s*20+620,-.30,120);p=taut(p,.022,it=90,ends=True);return join([kette(p,.112,.0150,11),oese(p[0],None,.9),oese(p[-1],None,.9)])
    part('ketteArm'+L,'kette','fore'+L)(_f)
    def _g(s=s,L=L):
        a,b=V(*lr(HIP,s)),V(*lr(KN,s));R=fr(a-b);p=loop(lerp(a,b,F(.42)),R,.40,.36,0,360,-.03,80);return kette(taut(p,.022,it=90),.112,.0150,13)
    part('ketteBein'+L,'kette','thigh'+L)(_g)
@part('ketteHandL','kette','foreL')
def _(): w=V(*WR['L']);return kette(resample([w+V(.02,.29,.10),w+V(.04,.33,-.05),w+V(.03,.290,-.30),w+V(.05,.33,-.62)],.03),.118,.0165,17)
# eiserne Baender
def band(P,a,b,t,h,w,th=.012,s=0):
    a,b=V(*a),V(*b);q=(P-lerp(a,b,F(t)))@fr(a-b);d=box(q,(0,0,0),(h[0],h[1],2.),.035);d2=slab(np.abs(q[:,2])-F(w),d-F(th*.4),th,.004);rv=None
    for sx in(-1,1):
        for v in(-.6,0,.6):
            for e in(ell(q,(sx*(h[0]+th*1.3),v*h[1],0),(.014,.017,.017)),ell(q,(v*h[0],sx*(h[1]+th*1.3),0),(.017,.014,.017))): rv=e if rv is None else np.minimum(rv,e)
    return np.minimum(np.minimum(d2,slab(np.abs(np.abs(q[:,2])-F(w*.8))-F(w*.2),d-F(th*.7),th,.004)),rv)+F(.003)*noise(q,14,s)+F(.0014)*fbm(q,40,3,s)
for s,L in((1,'L'),(-1,'R')):
    W=V(*WR[L]);fig.sdf('schelle'+L,'kette','fore'+L,W-.36,W+V(.36,.36,.40),.0036)(lambda P,L=L,s=s:U(band(P,EL[L],WR[L],.90,(.290,.275),.045,.014,3),torus((P-V(*WR[L])-V(.02,s*.315,.115))@rot(0,90,0),.060,.016)))
# ---------- Saeule (Keule). Lokal z = Richtung schweres Ende ----------
CR=fr(CY,(0,0,1));lo_=GO-V(.60,1.45,.95);hi_=GO+V(1.15,.65,1.95)
def sq(P): return (P-GO)@CR/F(CS)
def rad8(x,y,k=8): a=np.arctan2(y,x);s=2*np.pi/k;a=(a+s/2)%s-s/2;r=np.sqrt(x*x+y*y);return r*np.cos(a),r*np.sin(a)
Z1,Z2=-.62,1.42
def bruch(q):
    d=None
    for n,o in(((.55,.45,.70),1.27),((-.65,.55,.52),1.02),((.2,-.9,.38),.835),((-.3,-.3,.9),1.42)):
        e=q@norm(n)-F(o)+F(.085)*np.abs(noise(q,5.5,int(o*10)))+F(.030)*np.abs(noise(q,14,3))-F(.035);d=e if d is None else np.maximum(d,e)
    return d
def column(P):
    q=sq(P);x,y,z=q.T;r=np.sqrt(x*x+y*y);ap,_=rad8(x,y);R=np.interp(z,[-.7,.2,.95],[.105,.115,.150]).astype(F)
    a=np.arctan2(y,x);fl=np.abs(((a/(2*np.pi/12))%1)-.5)*F(2*np.pi/12)*r                 # Kanneluren
    d=np.maximum(r-R,np.maximum(-z-F(.55),z-F(1.02)));d=smax(d,-(np.sqrt(fl*fl+(r-R-F(.006))**2)-F(.026))-0*z+F(0)*(z<.3),.006)
    def tor(z0,rr,t): return np.sqrt(np.maximum(r-F(rr),0)**2+(z-F(z0))**2)-F(t)
    d=U(d,tor(-.40,.115,.028),tor(.82,.155,.022))
    b=slab(ap-F(.175),z+F(.50),.075,.02);d=U(d,b,slab(ap-F(.135),z+F(.62),.050,.02))                                    # Fuss
    e=np.interp(z,[.86,.93,1.05,1.12],[.16,.195,.25,.265]).astype(F);cp=np.maximum(ap-e,np.abs(z-F(.99))-F(.14))*F(.85)           # Kapitell
    lf,lg=rad8(x,y,8);le=slab(poly(lg,z-F(.985),[(-.0,-.125),(-.050,-.03),(-.055,.06),(0,.13),(.055,.06),(.050,-.03)][::-1]),lf-e-F(.004),.020,.010);cp=smin(cp,le,.008)
    ab=box(q,(0,0,1.235),(.290,.290,.125),.02);k=np.maximum(np.abs(x),np.abs(y));ab=smax(ab,-(np.maximum(np.abs(z-F(1.155))-F(.012),F(.270)-k)),.005);ab=smax(ab,-(np.maximum(np.abs(z-F(1.30))-F(.009),F(.273)-k)),.005)
    ab=smin(ab,box(q@rot(0,0,17),(.03,-.02,1.41),(.17,.19,.075),.02),.012);d=smin(d,U(cp,ab),.008)
    d=smax(d,bruch(q),.004)
    m=np.abs(d)<.06;o=np.zeros(len(d),F);p=q[m];zz=z[m];o[m]=scharf(p,31,np.clip((zz-F(.75))/F(.2),.35,1),7.)+F(.005)*np.abs(noise(p,8,2))+F(.0028)*fbm(p,28,3,3)+F(.030)*np.maximum(np.abs(noise(p,10,7))-F(.38),0)+F(.020)*np.exp(-((noise(p*V(1,1,.6),4,11)+F(.06)*noise(p,20,4))/F(.045))**2)*(noise(p,2.6,8)>.05)
    return d+o
@sdf('saeule','gruft','itemR',lo_,hi_,.0036)
def _(P): return column(P)*F(CS)
@sdf('saeulenband','kette','itemR',lo_,hi_,.0034)
def _(P):
    q=sq(P);x,y,z=q.T;r=np.sqrt(x*x+y*y);d=None
    for z0,R in((.30,.135),(.70,.152)): e=slab(np.abs(z-F(z0))-F(.034),r-F(R)-F(.004)*noise(q,12),.013,.004);d=e if d is None else np.minimum(d,e)
    k=np.maximum(np.abs(x),np.abs(y));d=np.minimum(d,slab(np.abs(z-F(1.228))-F(.036),box(q,(0,0,1.235),(.290,.290,2),.02)-F(.004),.013,.004))
    for sx in(-1,1):
        for v in(-.22,0,.22): d=U(d,ell(q,(sx*.305,v,1.228),(.018,.022,.022)),ell(q,(v,sx*.305,1.228),(.022,.018,.022)))
    return (np.maximum(d,bruch(q)-F(.010))+F(.002)*fbm(q,24,3))*F(CS)
@part('ketteSaeule','kette','itemR')
def _():
    n=160;t=np.linspace(0,1,n);a=t*2*np.pi*1.5+.6;z=lerp(.36,.66,t);R=np.interp(z,[-.7,.2,.95],[.105,.115,.150])+.022;p=GO+np.stack([R*np.cos(a),R*np.sin(a),z],-1).astype(F)@CR.T*F(CS)
    return join([kette(p,.095,.0125,21)])
# ---------- Kerzen ----------
def sp(s,x,y,z): return tuple(float(k) for k in shp_(s,(x,y,z)))
CL=[(*sp(1,.32,.02,.140),.046,.170),(*sp(1,.22,-.06,.140),.038,.100),(*sp(1,.36,-.12,.140),.034,.070),(*sp(1,-.28,.02,.572),.042,.130)]
CRr=[(*sp(-1,.24,-.16,.405),.046,.150),(*sp(-1,.14,-.05,.405),.036,.090),(*sp(-1,.30,.12,.288),.040,.110),(*sp(-1,-.25,-.16,.768),.042,.130)]
for C_,L,s in((CL,'L',1),(CRr,'R',-1)):
    lo,hi=(-.60,.70,2.85),(.70,1.70,4.15);lo,hi=(lo,hi) if s>0 else ((lo[0],-1.60,lo[2]),(hi[0],-.70,hi[2]))
    def wx(P,C_=C_,s=s):
        d=candles(P,C_,3);b=body()(P)
        for i,(x,y,z,a,h) in enumerate(C_): d=smin(d,np.maximum(b-F(.048 if s>0 and i<3 else .012)-F(.008)*noise(P,18,2),ell(P,(x+(.0 if s>0 and i<3 else .03),y,z+(.03 if s>0 and i<3 else -.04)),(a*3.2,a*3.0,.075 if s>0 and i<3 else .12+.04*(i%2)))+F(.020)*noise(P,16,8+i)),.014)
        return d+F(.0015)*fbm(P,30,2)
    fig.sdf('kerzen'+L,'wax','clav'+L,lo,hi,.0026)(wx)
    fig.sdf('docht'+L,'under','clav'+L,lo,hi,.0022)(lambda P,C_=C_:U(*[tube(P,[(x,y,z+h-.01),(x+.003,y,z+h+.018)],[.0045,.0035]) for x,y,z,a,h in C_]))
    fig.sdf('flamme'+L,'flame','clav'+L,lo,hi,.0024)(lambda P,C_=C_:flames(P,C_))
# ---------- Tuch ----------
def ganz(m,frac=.04):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v,f=m;n=len(v);_,l=connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n)),directed=False)
    c=np.bincount(l);ok=c[l]>frac*n;mp=np.cumsum(ok)-1;return v[ok],mp[f[ok[f[:,0]]]].astype(np.int32)
_cl=cloth
def cloth(*a,**k): return ganz(_cl(*a,**k))
def tuch(X,pin,k,seed,o=.030,**kw): kw.setdefault('steps',220);return cloth(X.astype(F),pin.astype(F),lambda P:body()(P)-F(o),k,seed,th=.0065,floor=.05,**kw)
def schultertuch(s,x0,x1,L,seed):
    u,t=g2(64,96);x=lerp(x0,x1,u);y=-.34+(.86+L)*t;ov=np.maximum(y-.50,0);p=np.stack([x+.03*np.sin(t*9+u*4),s*np.minimum(y,.50+.25*ov),.185+.012*np.cos(u*31)-ov],-1)
    X=V(.05,s*1.08,2.99)+p@shR(s).T;return cloth(X.astype(F),((y<.30)&(np.abs(u-.5)<.42)&(y>-.33)).astype(F),lambda P:body(False)(P)-F(.030),4,seed,th=.0065,floor=.05,steps=220,wind=(.4,s*.8,0),bot=.42,side=.12,holes=.46)
@part('tuchSchulterL','cloth','clavL')
def _(): return schultertuch(1,.47,-.44,.62,51)
@part('tuchSchulterR','cloth','clavR')
def _(): return schultertuch(-1,.46,-.46,.50,52)
def falten(u,n,seed):
    k=np.stack([u*3.1,u*0,u*0],-1).astype(F);return np.cos(2*np.pi*(n*u+.55*noise(k,1.,seed)))*(.62+.55*noise(k,1.3,seed+1))
def saum(s,u): return np.stack([-.60-.05*np.sin(u*np.pi),s*lerp(.40,1.02,u),2.93-.13*np.sin(u*np.pi)+.05*u],-1)
for s,L in((1,'L'),(-1,'R')):
    def _f(s=s):
        u,t=g2(80,92);f=falten(u+.05*np.sin(t*5+s)*t+.02*np.sin(t*11+u*5),4.6,int(3+s))*(1-.35*np.sin(t*4+u*3)**2);B_=saum(s,u);X=B_+np.stack([-.24*t**.7-.085*f*(.35+.65*t),s*(.12*t*(u-.3)+.03*np.sin(u*17)*t),-(2.05+.22*s)*t],-1);X=X if s<0 else X[::-1]
        return tuch(X,t<.02,4,53+s,wind=(-.7,-s*.3,0),gust=1.5,bot=.46,side=.14,holes=.44)
    part('umhang'+L,'cloth','capeA')(_f)
    part('ketteUmhang'+L,'kette','chest')(lambda s=s:kette(taut(saum(s,np.linspace(-.12,1.10,40))+V(-.03,0,.0),.026,it=40),.112,.0150,31))
@part('tuchNacken','cloth','chest')
def _():
    u,t=g2(100,48);x=lerp(-.60,.26,t);y=lerp(-.92,.92,u);k=np.stack([u*5,t*2.2,u*0],-1).astype(F);z=3.32-.02*np.abs(y)+.030*noise(k,1.6,3)+.018*np.cos(t*26+4*u)
    col=body(False);m=(t<.03)&(np.abs(y)>.15);return cloth(np.stack([x,y,z],-1).astype(F)[:, :],m.astype(F)*0+((np.abs(y)>.86)&(t<.5)).astype(F),lambda P:col(P)-F(.026),4,61,th=.0065,floor=.05,steps=240,bot=.40,side=.10,holes=.50)
@part('schurzV','cloth','skirtF')
def _():
    u,t=g2(40,76);a=(u-.5)*2;X=np.stack([.60+.05*t+.075*falten(u,3.6,9)*(.35+.65*t)-.05*a*a,a*(.27+.04*t),1.46-1.10*t],-1);return tuch(X,t<.02,5,54,wind=(1.6,0,0),bot=.24,side=.10,holes=.48)
for s,L in((1,'L'),(-1,'R')):
    def _f(s=s):
        u,t=g2(52,60);a=np.radians(lerp(62,128,u));f=.075*falten(u,3.4,int(14+s))*(.3+.7*t);X=np.stack([.03+(.62+.06*t+f)*np.cos(a),s*(.84+.08*t+f)*np.sin(a),1.47-.80*t],-1);X=X if s>0 else X[::-1];return tuch(X,t<.02,4,55+s,wind=(.3,s*1.6,0),bot=.45,side=.16,holes=.44)
    part('tuchHuefte'+L,'cloth','skirt'+L)(_f)
@part('schurzH','cloth','skirtB')
def _():
    u,t=g2(44,70);a=(u-.5)*2;X=np.stack([-.60-.06*t-.07*falten(u,3.6,21)*(.3+.7*t)+.06*a*a,-a*(.36+.05*t),1.47-1.02*t],-1);return tuch(X,t<.02,4,58,wind=(-1.4,0,0),bot=.28,side=.12,holes=.46)
# ---------- Siegel ----------
SG=[((.665,-.36,.80),.075,1),((.66,.37,1.13),.060,4)]
@part('siegel','seal','hips')
def _(): return join([place(mesh(lambda q:seal(q/F(2.6),r/2.6,i)*F(2.6),(-.12,-.12,-.03),(.12,.12,.035),.0026*DETAIL),c,basis((1,.1*np.sign(c[1]),.08))) for c,r,i in SG])
@part('pergament','parch','hips')
def _(): return join([place(strip_paper(.030,.15+.03*i,i+k*3),V(*c)+V(-.012,(-.03 if k else .03),0),basis((1,.1*np.sign(c[1]),.05),(.0,.12 if k else -.12,1)),2.3) for c,r,i in SG for k in(0,1)])

# ---------- Steine sammeln ----------
def stones(teil):
    out=[]
    for t,b,c,R,h,sd,o in BL:
        if t!=teil: continue
        tp=abs(o.get('tp',0));e=h*(1+tp)+.02;hh=(.0036 if max(h)<.13 else .0042)*DETAIL;out.append(place(mesh(lambda q:stone(q,h,sd,**{a:b for a,b in o.items() if a!='top'}),-e,e,hh),c,R))
    return join(out)
for t in dict.fromkeys(b[0] for b in BL): part(t,'gruft',next(b[1] for b in BL if b[0]==t))(lambda t=t:stones(t))
def parts(only=None):
    body();body(False);return fig.build(only=only)
CLOSE={'kopf':dict(target=(.3,0,3.15),span=1.25,az=-28,el=8),'tuer':dict(target=(.6,0,2.2),span=2.0,az=-24,el=6),'schulterL':dict(target=(0,1.0,3.1),span=1.5,az=32,el=18),'saeule':dict(target=(.75,-1.95,2.2),span=2.3,az=-62,el=10),'faust':dict(target=(.3,1.55,1.5),span=1.5,az=38,el=6),'fuss':dict(target=(.1,0,.6),span=1.7,az=-28,el=10)}
def tp(v): return tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.42)),'spine':('hips',(0,0,1.55)),'chest':('spine',(.02,0,2.05)),'head':('chest',(.32,0,3.02)),
 'capeA':('chest',(-.72,0,2.90)),'capeB':('capeA',(-.95,0,1.85)),'skirtF':('hips',(.60,0,1.45)),'skirtB':('hips',(-.60,0,1.45)),'skirtL':('hips',(.1,.86,1.45)),'skirtR':('hips',(.1,-.86,1.45))}
for s,L in((1,'L'),(-1,'R')): JOINTS.update({'clav'+L:('chest',(.05,s*.70,2.95)),'arm'+L:('clav'+L,lr(SH,s)),'fore'+L:('arm'+L,EL[L]),'hand'+L:('fore'+L,WR[L]),'fing'+L:('hand'+L,tp(V(*WR[L])+(HRL if s>0 else HRR)@V(.25,0,0))),'thumb'+L:('hand'+L,tp(V(*WR[L])+(HRL if s>0 else HRR)@V(.06,.19,.06))),
 'thigh'+L:('hips',lr(HIP,s)),'shin'+L:('thigh'+L,lr(KN,s)),'foot'+L:('shin'+L,lr(AN,s))})
JOINTS['itemR']=('handR',tp(GO))
