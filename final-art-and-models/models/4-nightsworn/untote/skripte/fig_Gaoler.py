"""UN_Gaoler, der Henker: enthaupteter, muskelbepackter Toter, genau nach blatt/Gaoler.png (= henker-b.png) gemessen.
Massstab 287 Bildpunkte je Meter (Sohle y=880, Haubenscheitel y=220 = 2,30 m). Mitte vorn x=250, Seite x=674 (nach links = +X), hinten x=1042."""
from untot import *
import sdfkit
H=2.95
fig=Fig('Gaoler');part=fig.part
def DT(): return 1.9*sdfkit.DETAIL**.35      # Netzweite gedaempft: DETAIL=1 gibt rund 6 Mio. Dreiecke
def sdf(n,m,b,lo,hi,h,slack=0.): return fig.sdf(n,m,b,lo,hi,h*DT()/sdfkit.DETAIL,slack)
MATS={
 'haut':dict(a='#A3978C',b='#7A6B62',stain=.25,rough=.52,metal=0,f=9,bump=1.0,bf=200,edge='#C6BAAC',ew=.4,dirt='#2C1D1A',dw=.95,sss=.05),
 'fleisch':dict(a='#5F2E27',b='#381714',rough=.38,metal=0,f=20,bump=.7,bf=180,edge='#8C5446',ew=.4,dirt='#1C0908',dw=.95,sss=.05),
 'nagel':dict(a='#8A7B68',b='#5B4E41',rough=.45,metal=0,f=22,bump=.4,bf=160,edge='#B3A48D',ew=.4,dirt='#1E1611',dw=.9),
 'altknochen':dict(a='#A0927A',b='#63573F',rough=.6,metal=0,f=11,bump=.7,bf=130,edge='#CDC1A6',ew=.5,dirt='#1C150F',dw=.95),
 'zahn':dict(a='#A8966F',b='#6B5A3A',rough=.45,metal=0,f=40,bump=.3,bf=200,edge='#D0C19A',ew=.4,dirt='#150D08',dw=.95),
 'eisen':dict(a='#6E6964',b='#3B3734',rough=.5,metal=.75,f=9,bump=.8,bf=70,edge='#A39A90',ew=.9,dirt='#0F0C0A',dw=.95,rust=.32),
 'klinge':dict(a='#8E8C88',b='#56534F',rough=.45,metal=.85,f=8,bump=.7,bf=70,edge='#DEDAD2',ew=.95,dirt='#191512',dw=.9,rust=.22),
 'grabstein':dict(a='#57555A',b='#38363A',rough=.82,metal=0,f=6,bump=1.0,bf=60,edge='#8D8D90',ew=.75,dirt='#131316',dw=.9),
 'purpur':dict(a='#5B3A72',b='#33213F',stain=.25,rough=.92,metal=0,f=7,bump=.9,bf=260,edge='#8A6A9E',ew=.4,dirt='#140D18',dw=.8,sheen=.3,team=1),
 'haube':dict(a='#26252A',b='#131217',rough=.9,metal=0,f=9,bump=.6,bf=380,edge='#4A484F',ew=.4,dirt='#050506',dw=.8,sheen=.25),
 'lumpen':dict(a='#575049',b='#332E2A',rough=.92,metal=0,f=6,bump=.7,bf=330,edge='#7F7265',ew=.45,dirt='#110E0C',dw=.8,sheen=.2,stain=.3),
 'altleder':dict(a='#41372F',b='#1F1915',rough=.62,metal=0,f=17,bump=.7,bf=150,edge='#8D7862',ew=.8,dirt='#0D0A08',dw=.95,stain=.4),
 'siegel':dict(a='#74343C',b='#4C1C25',rough=.38,metal=0,f=30,bump=.2,bf=80,edge='#A9636A',ew=.6,dirt='#1C070B',dw=.7,sss=.1),
}
# ================= Hilfen (aus fig_GraveGhoul) =================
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
def sweep(pts,ra,n=12,rb=None,up=None,bump=0.,seed=0,bf=60):
    """Koerper entlang einer Linie, Querschnitt ra (quer) x rb (entlang up). Enden gerundet durch ra -> 0"""
    p=np.asarray(pts,F);t=norm(np.gradient(p,axis=0));m=len(p);ra=np.broadcast_to(np.asarray(ra,F),(m,));rb=ra if rb is None else np.broadcast_to(np.asarray(rb,F),(m,))
    if up is None:
        u=norm(np.cross(t[0],(.31,.17,.93)));U_=[u]
        for i in range(1,m): u=norm(u-t[i]*(u@t[i]));U_.append(u)
        U_=np.array(U_)
    else: up=np.broadcast_to(np.asarray(up,F),(m,3));U_=norm(up-t*(up*t).sum(-1,keepdims=True))
    W_=np.cross(t,U_);a=np.arange(n)*2*np.pi/n
    v=(p[:,None]+U_[:,None]*(np.cos(a)[None]*rb[:,None])[...,None]+W_[:,None]*(np.sin(a)[None]*ra[:,None])[...,None]).reshape(-1,3).astype(F)
    if bump: c=np.repeat(p,n,0);v=c+(v-c)*(1+F(bump)*fbm(v,bf,3,seed))[:,None]
    I=np.arange(m*n).reshape(m,n);A,B,C,D=I[:-1],I[1:],np.roll(I[1:],-1,1),np.roll(I[:-1],-1,1);f=np.concatenate([np.stack([A,D,C],-1).reshape(-1,3),np.stack([A,C,B],-1).reshape(-1,3)])
    v=np.concatenate([v,p[[0,-1]]]);k=m*n;e0=np.stack([np.roll(I[0],-1),I[0],0*I[0]+k],-1);e1=np.stack([I[-1],np.roll(I[-1],-1),0*I[0]+k+1],-1);f=np.concatenate([f,e0,e1]).astype(np.int32)
    return v.astype(F),f
def nach_aussen(m):
    """Dreht alle Flaechen eines geschlossenen Netzes nach aussen"""
    v,f=m;a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];return (v,f) if np.einsum('ij,ij->i',a-v.mean(0),np.cross(b-a,c-a)).sum()>0 else (v,f[:,::-1].copy())
def straehnen(P,r,n=5):
    """viele Linien P[N,K,3] mit Radius r[N,K] auf einmal"""
    N,K=P.shape[:2];t=norm(np.gradient(P,axis=1));ref=np.where(np.abs(t[:,:1,2:3])<.8,V(0,0,1),V(1,.2,0));u=[norm(np.cross(t[:,0],ref[:,0]))]
    for i in range(1,K): w=u[-1];u.append(norm(w-t[:,i]*(w*t[:,i]).sum(-1,keepdims=True)))
    u=np.stack(u,1);w=np.cross(t,u);a=np.arange(n)*2*np.pi/n;v=P[:,:,None]+(u[:,:,None]*np.cos(a)[None,None,:,None]+w[:,:,None]*np.sin(a)[None,None,:,None])*r[:,:,None,None]
    I=np.arange(N*K*n).reshape(N,K,n);A,B,C,D=I[:,:-1],I[:,1:],np.roll(I[:,1:],-1,2),np.roll(I[:,:-1],-1,2);f=[np.stack([A,D,C],-1).reshape(-1,3),np.stack([A,C,B],-1).reshape(-1,3)]
    for k,s in((0,1),(K-1,-1)):
        for j in range(1,n-1): g=np.stack([I[:,k,0],I[:,k,j+1],I[:,k,j]],-1);f.append(g if s>0 else g[:,::-1])
    return v.reshape(-1,3).astype(F),np.concatenate(f).astype(np.int32)
def tropfen(L,n=10,seed=0):
    """Blutfaeden: L = (Anfang, Laenge, Radius). Oben breit, duenner Faden, unten ein Tropfen"""
    r=np.random.default_rng(seed);out=[];K=26
    for a,l,w in L:
        t=np.linspace(0,1,K);b=min(.012,l*.35)/l;prof=np.interp(t,[0,.12,.45,max(.5,1-b*1.7),1-b*.55,1-b*.15,1],[1.25,.75,.45,.38,.92,.62,.06]);p=np.asarray(a,F)+np.stack([.0022*np.sin(t*4+r.uniform(0,6))*t,.0022*np.sin(t*3+r.uniform(0,6))*t,-t*l],-1).astype(F);out.append(sweep(p,prof*w,n))
    return join(out)
def faser(P,a,b,amp=.0022,f=120,seed=0,dreh=.25):
    """Muskelfasern laengs a->b"""
    a=np.asarray(a,F);n=norm(np.asarray(b,F)-a);e=norm(np.cross(n,(.21,.93,.3)));n2=norm(n+e*F(dreh));q=P-a;q=q-(q@n2)[:,None]*n2*F(.94);w=q+np.stack([noise(P,9,seed)]*3,-1)*F(.006)
    return F(amp)*(1-F(2)*np.abs(noise(w,f,seed+1)))+F(amp*1.6)*(1-F(2)*np.abs(noise(w,f*.42,seed+2)))
# ---------- Rumpf in gerader Lage: ausgezehrt, Brustkorb breit, Bauch eingefallen ----------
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
def limb(P,A,B,ref):
    """Laenge 0..1, Winkel um die Achse, Abstand laengs in m"""
    n=B-A;L=ln(n);n=n/L;e=norm(ref-n*(ref@n));g=np.cross(n,e);q=P-A;t=q@n;return t/L,np.arctan2(q@g,q@e),t
def filt(m,ok): v,f=m;f=f[ok(v[f].mean(1))];u=np.unique(f);mp=np.zeros(len(v),int);mp[u]=np.arange(len(u));return v[u],mp[f].astype(np.int32)
def wo(P,m,fn):
    """fn nur dort rechnen, wo m gilt; sonst weit weg"""
    o=np.full(len(P),.5,F)
    if m.any(): o[m]=fn(P[m])
    return o
def mir(P,s): return P if s>0 else P*V(1,-1,1)
# ================= Gelenke =================
SHO={1:V(.045,.425,1.83),-1:V(.045,-.425,1.83)};ELB={1:V(.035,.580,1.475),-1:V(.015,-.665,1.545)}
SD=norm(V(-.457,.184,.870));ED=V(.60,-.66,0);ED=norm(ED-SD*(ED@SD));AX=np.stack([ED,SD,np.cross(ED,SD)],-1).astype(F)   # Axt: x = Schneide, y = Stiel aufwaerts, z = quer
_f3=lambda v:tuple(round(float(x),4) for x in v)
GO=V(.50,-.42,1.79)                                          # Griffmitte der Axt
HSC=2.50;GRR=.0170;CZ_=.0340
HRr=hand_frame((.93,.27,.30),SD,(-.2,1,0));WRR=GO-HRr@V(.078,0,CZ_)*F(HSC)
WRI={1:V(.190,.630,1.050),-1:WRR}
HIPJ={1:V(-.03,.170,1.140),-1:V(-.03,-.170,1.140)};KNE={1:V(.060,.270,.720),-1:V(.060,-.270,.720)};ANK={1:V(-.040,.335,.170),-1:V(-.040,-.335,.170)};FTA=9.
HLl=hand_frame((.16,.03,-1),(1,.12,.16),(0,-1,0));HSL=2.50;GRL=.0125;CZL=.0285
# ================= Muskeln =================
def sm_(a,b,k): return smin(a,b,k*F(.34))      # knappe Uebergaenge: Muskeln bleiben getrennt
def limbframe(S,E,W,sd):
    ax=norm(E-S);a2=norm(W-E);f=norm(a2-ax*(a2@ax));l=np.cross(ax,f);l=l if l[1]*sd>0 else -l;return ax,a2,f,l
def arm(P,sd):
    """Arm, um die Achse verdickt"""
    d=arm0(P,sd)-F(.013)
    if sd>0:                                                    # im Panzerhandschuh: Unterarm bleibt innerhalb der Stulpe
        a=norm(ELB[1]-WRI[1]);q=P-WRI[1];t=q@a;r=ln(q-t[:,None]*a);d=smax(d,r-np.interp(t,[-.02,.0,.06,.14,.24,.34,.40,.50],[.066,.064,.066,.078,.098,.118,.17,.40]).astype(F),.012)
    return d
def arm0(P,sd):
    S,E,W=SHO[sd],ELB[sd],WRI[sd];ax,a2,f,l=limbframe(S,E,W,sd);f2=norm(-ax-a2*(-ax@a2))
    A=lambda t,u=0.,v=0.:lerp(S,E,F(t))+f*F(u)+l*F(v)
    B=lambda t,u=0.,v=0.:lerp(E,W,F(t))+f2*F(u)+l*F(v)
    d=cap(P,S,E,.090,.074);d=sm_(d,mus(P,E,W,.078,.070,.055,peak=.32),.05)
    ins=A(.66,.010,.078);y=V(0,sd,0);k=.026
    m1=mus(P,S+V(.115,0,.030)-y*F(.075),ins,.070,.040,.018,bow=f*.040+l*.030,peak=.42);m2=mus(P,S+V(.010,0,.085),ins,.080,.045,.018,bow=l*.060,peak=.45);m3=mus(P,S+V(-.125,0,.030)-y*F(.060),ins,.070,.040,.018,bow=-f*.045+l*.035,peak=.42)
    d=sm_(d,sm_(sm_(m1,m2,k),m3,k),.030)                                                                              # Deltamuskel, drei Koepfe
    b1=mus(P,A(.20,.050,-.035),A(1.02,.056,-.012),.060,.024,.018,bow=f*.034-l*.010,peak=.60);b2=mus(P,A(.22,.050,.012),A(1.02,.056,.008),.058,.024,.018,bow=f*.034+l*.014,peak=.58)
    d=sm_(d,sm_(b1,b2,.014),.022)                                                                                       # Bizeps, zwei Koepfe
    d=sm_(d,mus(P,A(.48,.012,.058),A(1.02,.030,.040),.046,.016,.016,bow=l*.012,peak=.55),.022)
    ol=E-f*F(.058)-ax*F(.004)
    t1=mus(P,A(.10,-.046,-.040),ol-ax*F(.05),.064,.026,.018,bow=-f*.030-l*.022,peak=.50);t2=mus(P,A(.10,-.046,.035),ol-ax*F(.05),.064,.026,.018,bow=-f*.024+l*.028,peak=.44)
    d=sm_(d,sm_(t1,t2,.016),.022)                                                                                       # Trizeps
    d=sm_(d,ell(P,ol,(.036,)*3),.022);d=sm_(d,ell(P,E+l*F(.064),(.034,)*3),.022);d=sm_(d,ell(P,E-l*F(.064),(.036,)*3),.022)
    G=HRr if sd<0 else HLl;pal,thu=G[:,2],G[:,1]
    d=sm_(d,mus(P,A(.70,.018,.060),W+thu*F(.036),.056,.018,.018,bow=l*.022+f2*.016,peak=.38),.018)
    d=sm_(d,mus(P,E+l*F(.060),W-pal*F(.034),.052,.022,.018,bow=l*.018-pal*.012,peak=.34),.014)
    d=sm_(d,mus(P,E+l*F(.030)-f*F(.030),W-pal*F(.024)-thu*F(.034),.044,.022,.018,bow=-pal*.020-f2*.016,peak=.36),.014)
    d=sm_(d,mus(P,E-l*F(.062),W+pal*F(.034),.058,.026,.018,bow=-l*.012+pal*.014,peak=.34),.018)
    d=sm_(d,mus(P,E-l*F(.050)-f*F(.026),W+pal*F(.018)-thu*F(.034),.050,.024,.018,bow=-l*.018-f2*.018,peak=.38),.014)
    ve=[A(.34,.112,.004),A(.55,.124,.012),A(.78,.108,-.008),A(1.0,.082,-.012),B(.16,.092,.006),B(.36,.086,.028),B(.62,.064,.018)];d=sm_(d,tube(P,ve,[.003,.0062,.0066,.0062,.0062,.0056,.003],.01),.012)
    d=sm_(d,tube(P,[A(.55,.122,.012),A(.70,.092,.052),A(.92,.050,.074)],[.0045,.0052,.003],.01),.010)
    return d
def foot2(q):
    """Fuss in Einheiten von foot(), etwas breiter"""
    return foot(q*V(1,1/1.12,1))
FS=2.02;FOX=.030
def footq(P,sd): q=mir(P,sd);q=(q-V(ANK[1][0]+FOX,ANK[1][1],0))@rot(0,0,FTA);return q     # y>0 = aussen
def leg(P,sd):
    """linkes Bein, das rechte wird gespiegelt"""
    P=mir(P,sd);Hj,K,A_=HIPJ[1],KNE[1],ANK[1];ax,a2,_,_=limbframe(Hj,K,A_,1);f=norm(ax-a2);l=np.cross(ax,f);l=l if l[1]>0 else -l
    th=lambda t,u=0.,v=0.:lerp(Hj,K,F(t))+f*F(u)+l*F(v)
    sh=lambda t,u=0.,v=0.:lerp(K,A_,F(t))+f*F(u)+l*F(v)
    d=sm_(cap(P,Hj,K,.120,.078),mus(P,K,A_,.088,.080,.076,peak=.35),.05)
    q1=mus(P,th(.02,.05,.012),th(.93,.066,0),.086,.044,.022,bow=f*.040,peak=.48);q2=mus(P,th(.12,.012,.070),th(.96,.046,.044),.086,.040,.020,bow=l*.034+f*.012,peak=.62);q3=mus(P,th(.30,.020,-.046),th(1.0,.036,-.050),.068,.024,.024,bow=-l*.020+f*.012,peak=.64)
    d=sm_(d,sm_(sm_(q1,q2,.024),q3,.030),.030)                                                                         # Quadrizeps
    d=sm_(d,mus(P,th(.02,-.050,.020),sh(.10,-.050,.056),.076,.05,.016,bow=-f*.034+l*.010,peak=.45),.026);d=sm_(d,mus(P,th(.02,-.040,-.050),sh(.10,-.044,-.056),.076,.05,.016,bow=-f*.030-l*.018,peak=.42),.026)
    d=sm_(d,ell(P,th(1.,.084,0),(.040,.043,.050)),.020);d=sm_(d,ell(P,sh(.02,-.004,.062),(.044,)*3),.024);d=sm_(d,ell(P,sh(.02,-.004,-.064),(.046,)*3),.024)
    d=sm_(d,tube(P,[th(1.02,.086,0),sh(.17,.066,0)],[.018,.018]),.018);d=sm_(d,ell(P,sh(.17,.066,0),(.024,)*3),.016)
    d=sm_(d,tube(P,[sh(.17,.052,-.006),sh(.58,.050,-.012),sh(.95,.030,-.016)],[.030,.027,.027],.01),.022)               # Schienbein
    d=sm_(d,mus(P,sh(.10,.030,.046),sh(.92,.026,.014),.050,.020,.014,bow=l*.022+f*.010,peak=.34),.014)
    d=sm_(d,mus(P,sh(.08,-.006,.066),sh(.98,-.020,.046),.044,.022,.016,bow=l*.020,peak=.38),.014)
    g1=mus(P,sh(-.04,-.055,.044),sh(.84,-.046,.012),.096,.034,.022,bow=-f*.050+l*.034,peak=.40);g2_=mus(P,sh(-.04,-.055,-.046),sh(.86,-.046,-.012),.098,.034,.022,bow=-f*.054-l*.034,peak=.44)
    d=sm_(d,sm_(g1,g2_,.013),.022)                                                                                      # Wade, zwei Koepfe
    d=sm_(d,mus(P,sh(.22,-.040,0),sh(.95,-.044,0),.070,.04,.022,bow=l*0,peak=.42),.030)
    R=rot(0,0,FTA);he=A_*V(1,1,0)+V(FOX,0,0)+R@V(-.086,0,.075).astype(F);d=sm_(d,tube(P,[sh(.72,-.060,0),lerp(sh(.72,-.060,0),he,F(.6)),he],[.024,.022,.032],.01),.032)
    ve=[sh(.16,-.020,-.088),sh(.34,-.030,-.106),sh(.52,-.014,-.092),sh(.72,.006,-.070),sh(.95,.020,-.066)];d=sm_(d,tube(P,ve,[.003,.006,.0062,.006,.003],.01),.012)
    d=sm_(d,tube(P,[th(.55,.105,-.075),th(.72,.102,-.070),th(.86,.082,-.082),sh(.05,.040,-.094)],[.003,.006,.006,.003],.01),.012)
    d=sm_(d,ell(P,A_+l*F(.066)+V(FOX,0,-.004),(.030,.028,.034)),.022);d=sm_(d,ell(P,A_-l*F(.066)+V(FOX,0,.012),(.030,.028,.034)),.022)
    q=(P-V(A_[0]+FOX,A_[1],0))@R;return smin(d,near(q,box(q,(.13,0,.10),(.30,.20,.16)),lambda p:foot2(p/F(FS))*F(FS),.06),.040)
def rumpf(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=ell(q,(.025,0,1.735),(.250,.385,.330));d=smin(d,ell(q,(-.100,0,1.930),(.225,.345,.205)),.10)                       # Brustkorb, Buckel
    d=smin(d,ell(q,(.085,0,1.430),(.258,.290,.215)),.11);d=smin(d,ell(q,(.030,0,1.200),(.215,.290,.170)),.08)             # Bauch, Becken
    d=smin(d,cap(P,(.02,0,1.99),(.155,0,2.070),.150,.100),.07)                                                              # Halsstumpf
    d=smin(d,mus(q,V(-.05,.10,2.06),SHO[1]+V(-.02,-.03,.07),.085,.09,.05,bow=(0,0,.030)),.05)                             # Kapuzenmuskel
    p=mus(q,V(.262,.040,1.655),SHO[1]+V(.10,-.06,-.03),.094,.050,.035,bow=(.046,0,-.040),peak=.42);p2=mus(q,V(.235,.035,1.780),SHO[1]+V(.10,-.06,.00),.072,.040,.035,bow=(.040,0,.0),peak=.45)
    d=smin(d,smin(p,p2,.030),.022)                                                                                        # Brustmuskel
    d=smin(d,mus(q,V(.05,.330,1.60),V(.06,.235,1.30),.070,.03,.03,bow=(0,.040,0),peak=.4),.030);d=smin(d,mus(q,V(-.13,.300,1.80),V(-.09,.18,1.32),.090,.04,.03,bow=(-.03,.045,0),peak=.35),.04)  # Flanke, breiter Rueckenmuskel
    for k,(zc,yy,r) in enumerate(((1.530,.066,.046),(1.445,.072,.052),(1.355,.078,.056))): d=smin(d,ell(q,(np.interp(zc,[1.36,1.46,1.56],[.284,.288,.262]),yy,zc),(.052,r*1.28,r*.95)),.024)      # Bauchmuskeln
    for k in range(4): d=smin(d,ell(q,(.195-.022*k,.205+.026*k,1.605-.058*k+.0),(.058,.052,.034),rot(-28,0,20)),.022)     # Saegemuskel
    m=sstep(1.28,1.36,z)*(1-sstep(1.78,1.86,z))*(x>.05);d=d+F(.014)*np.exp(-((y+F(.006)*np.sin(z*40))/F(.013))**2)*m                    # Mittelfurche
    return d
TBD=lambda P:np.minimum(cap(P,(.06,0,1.20),(.07,0,1.45),.27,.27),cap(P,(.03,0,1.70),(.03,0,1.95),.38,.36))
ABD={s:lambda P,s=s:np.minimum(cap(P,SHO[s],ELB[s],.150,.125),cap(P,ELB[s],WRI[s],.125,.075)) for s in(1,-1)}
def LBD(P,s): q=mir(P,s);return U(cap(q,HIPJ[1],KNE[1],.17,.125),cap(q,KNE[1],lerp(KNE[1],ANK[1],F(.4))+V(-.03,0,0),.13,.15),cap(q,lerp(KNE[1],ANK[1],F(.4)),ANK[1],.14,.09),box(q,(.09,.36,.08),(.28,.17,.12)))
def koerper(P,arms=True,legs=True):
    d=near(P,TBD(P),rumpf,.14)
    if arms:
        for s in(1,-1): d=smin(d,near(P,ABD[s](P),lambda p:arm(p,s),.09),.040)
    if legs:
        b=[near(P,LBD(P,s),lambda p:leg(p,s),.09) for s in(1,-1)];d=smin(d,np.minimum(*b),.050)
    return d
# ---------- Wunden: Mitte, Laengsrichtung, Aussenrichtung, halbe Laenge, halbe Breite ----------
WU=[((.36,.085,1.500),(0,.80,.60),(1,.2,0),.150,.040),((.34,-.045,1.690),(0,.35,-.94),(1,0,0),.050,.0065),
 ((.060,.60,1.690),(-.72,.0,.70),(.1,1,.1),.150,.043),((.19,.49,1.600),(0,.30,.95),(1,.3,0),.070,.012),
 ((.21,-.300,.950),(0,.52,.86),(1,-.2,0),.105,.021),((.02,-.60,1.720),(-.55,0,.83),(.1,-1,.1),.120,.030),((.19,-.255,.700),(0,.18,-.98),(1,0,0),.100,.006),((.08,-.385,.500),(.1,.42,-.90),(1,-.25,0),.170,.038),
 ((.12,.300,.460),(0,.75,.66),(1,0,0),.095,.013),((.02,.46,.600),(-.70,0,.70),(0,1,0),.135,.032),
 ((-.20,.300,.480),(0,-.74,.67),(-1,0,0),.125,.028),((-.20,.385,.610),(0,-.4,-.9),(-1,.4,0),.060,.008),((-.20,-.350,.540),(0,-.62,.78),(-1,-.2,0),.140,.030),
 ((.17,-.385,.165),(.35,.92,.1),(.4,-.1,1),.055,.007),((-.20,-.330,.120),(0,.15,1),(-1,0,0),.055,.006)]
def _snap():
    """Wundmitten auf die Oberflaeche schieben"""
    C=np.array([c for c,*_ in WU],F);N=norm(np.array([n for _,_,n,_,_ in WU],F));o=C-N*F(.25);t=np.linspace(0,.5,51,dtype=F);D=np.stack([koerper(o+N*x) for x in t],1);r=[]
    for i,(c,tt,n,L,B) in enumerate(WU):
        k=np.nonzero((D[i,:-1]<0)&(D[i,1:]>=0))[0]
        if not len(k): print('Wunde ohne Koerper',i);r.append(WU[i]);continue
        k=k[np.argmin(np.abs(t[k]-.25))];r.append((tuple(float(v) for v in o[i]+N[i]*t[k]),tt,n,L,B))
        if abs(t[k]-.25)>.05: print('Wunde',i,'verschoben',round(float(t[k]-.25),3))
    return r
WU=_snap()
def wunde(P):
    """<0 = offen; Feld in Metern quer zur Wunde"""
    w=np.full(len(P),.3,F)
    for i,(c,t,n,L,B) in enumerate(WU):
        q=P-V(*c);m=(q*q).sum(1)<(L+.12)**2
        if not m.any(): continue
        q=q[m];t=norm(V(*t));n=norm(V(*n));n=norm(n-t*(n@t));b=np.cross(n,t);a=q@t;v=q@b;v=v-F(.12)*a*a/F(L)+F(B*.30)*noise(P[m],24,i+3)+F(B*.16)*noise(P[m],70,i+5)
        hw=F(B)*(1-np.clip(np.abs(a)/F(L),0,1.3)**2.2);e=np.maximum(np.abs(v)-hw,np.abs(q@n)-F(.085))*F(.85);w[m]=np.minimum(w[m],e)
    return w
def ulnafenster(P):
    """aufgerissene Haut an beiden Unterarmen: Muskel und Elle liegen frei"""
    o=np.full(len(P),.3,F)
    for s in(1,-1):
        S,E,W=SHO[s],ELB[s],WRI[s];ax,a2,f,l=limbframe(S,E,W,s);m=ln(P-E)<.30
        if not m.any(): continue
        p=P[m];q=p-E;t=q@a2;b=q@norm(-f*F(.9)+l*F(.55 if s>0 else .35));n_=F(.022)*noise(p,17,21)+F(.010)*noise(p,46,22)+F(.004)*noise(p,120,23)
        k=np.maximum(np.maximum(F(.010)-t,t-F(.40 if s>0 else .11)),F(.015)-b)
        if s>0: k=np.maximum(k,F(.020)-(q@l))
        o[m]=np.minimum(o[m],k+n_)
    return o
FUR=[(V(.30,0,1.605),.0),(V(.33,0,1.415),.0)]
FAR=rot(31,22,47)
def falten(P):
    """Haut: weiche, unregelmaessige Furchen und laengs gezogene Muskelstraenge"""
    w=np.stack([noise(P,6,61),noise(P,6,62),noise(P,6,63)],-1)*F(.05);Q=((P+w)@FAR).astype(F);m=sstep(-.25,.45,noise(Q,5,40))
    a=np.abs(noise(Q*V(1,.6,1.7),7.5,31)+F(.35)*noise(Q,19,32));L=(P+w*F(.35)).astype(F)
    return F(.0120)*np.exp(-(a/F(.10))**2)*m-F(.0070)*noise(L*V(1,1,.20),26,34)+F(.0100)*(np.abs(noise(L*V(1,1,.15),40,35))-F(.3))+F(.0052)*(np.abs(noise(L*V(1,1,.20),92,36))-F(.3))
def fein(P): return F(.0022)*fbm(P,26,3,2)+F(.0016)*np.abs(noise(P*V(1,1,.45)+F(.012)*np.stack([noise(P,17,12)]*3,-1),58,14))+F(.0006)*np.abs(noise(P,170,6))
def haut(P):
    d=koerper(P);d=d+falten(P);w=np.minimum(wunde(P),ulnafenster(P))
    lip=F(.0052)*np.exp(-((w-F(.006))/F(.0065))**2);r=F(.0030)*np.exp(-((w-F(.020))/F(.008))**2);d=d-lip+r;return smax(d,-np.maximum(w,-(d+F(.055))),.003)+fein(P)
# ================= Haende =================
def fleshfist(q,GR,CZ,r0=.0104):
    """Faust in Handeinheiten: x Handgelenk->Knoechel, y Daumenseite, z Innenseite. GR = Griffradius"""
    d=smin(ell(q,(.012,0,.002),(.028,.0275,.0205)),ell(q,(.044,.002,.003),(.041,.0415,.0180)),.02);c=V(.078,0,CZ)
    d=smin(d,ell(q,(.030,-.028,.014),(.034,.016,.018)),.012)
    for i,y in enumerate((.0350,.0118,-.0118,-.0345)):
        k=(1.,1.06,1.,.90)[i];r=r0*k;R=GR+r*1.02;kn=V(c[0]-.004,y,c[2]-R*1.16);p=[kn]+[V(c[0]+R*np.cos(a)*1.08,y*.96,c[2]+R*np.sin(a)*1.08) for a in np.radians((-32,38,112))]
        g=smin(tube(q,[(.030,y*.75,.001),kn],[r*1.0,r*1.05]),ell(q,kn+V(-.001,0,-.0020),(r*1.18,r*1.08,r*1.10)),.006)
        g=smin(g,tube(q,[(.004,y*.32,-.0175),(.040,y*.72,-.0155),kn+V(-.010,0,-r*.90)],[.0026,.0030,.0026]),.006);d=smin(d,g,.008)
        g=None
        for a,b in zip(p[:-1],p[1:]): m=lerp(a,b,F(.5));t=tube(q,[a,m,b],[r*1.08,r*.92,r*1.04],.003);g=t if g is None else smin(g,t,.003)
        g=smin(g,ell(q,p[1],(r*1.12,r*1.06,r*1.12)),.003);g=smin(g,ell(q,p[2],(r*1.09,r*1.04,r*1.09)),.003)
        for b in(p[1],p[2]):
            u=norm(b-c*V(1,0,1)-V(0,b[1],0));w=q-b;tt=w@np.cross(u,V(0,1,0));m=np.exp(-((ln(w)-r)/F(.006))**2)*(w@u>0);g=g+F(.0007)*np.cos(tt*F(2*np.pi/.0034))*np.exp(-(tt/F(.0054))**2)*m
        d=smin(d,g,.0030)
    d=smin(d,ell(q,(.036,.030,.018),(.032,.017,.018),rot(0,-8,28)),.012);R=GR+.0115
    t=tube(q,[(.024,.030,.012),(.050,.054,CZ-.002),(.076,.0530,CZ+R*.92),(.100,.038,CZ+.003+R*1.0)],[.0128,.0125,.0115,.0100],.005);t=smin(t,ell(q,(.0765,.0545,CZ+R*.92),(.0121,)*3),.004)
    return smin(d,t,.0045)
def faustR(P):
    q=(P-WRR)@HRr/F(HSC);d=fleshfist(q.astype(F),GRR,CZ_)*F(HSC);a=WRR-norm(WRR-ELB[-1])*F(.05);d=smin(d,cap(P,a,WRR+HRr[:,0]*F(.03),.068,.066),.045)
    for i,(p) in enumerate((((-.02,.004,-.021),(.012,.016,-.0215),(.030,.004,-.0205),(.050,.022,-.0185)),((.012,.016,-.0215),(.030,.026,-.019),(.052,-.006,-.0180)))): d=smin(d,tube(P,[WRR+HRr@(V(*v)*F(HSC)) for v in p],[.004]+[.0055]*(len(p)-2)+[.003],.01),.010)
    return d
@sdf('handR','haut','handR',WRR-.20,WRR+V(.30,.26,.24),.0019,.01)
def _(P):
    d=smin(faustR(P),near(P,ABD[-1](P),lambda p:arm(p,-1),.05),.02) if 0 else faustR(P);return np.maximum(d+F(.6)*falten(P)+fein(P)*F(.8),-((P-WRR)@norm(WRR-ELB[-1]))-F(.030))
LAB=None
def label(C):
    """Knochen je Hautflaeche"""
    n=[];ds=[]
    z=C[:,2];n+=['chest','spine','hips'];tb=near(C,TBD(C),rumpf,.16);ds+=[np.where(z>1.52,tb,.9),np.where((z<=1.52)&(z>1.33),tb,.9),np.where(z<=1.33,tb,.9)]
    for s,k in((1,'L'),(-1,'R')):
        ax=norm(ELB[s]-SHO[s]);t=np.clip((C-ELB[s])@norm(ax+norm(WRI[s]-ELB[s])),-.06,.06)*F(.6);n+=['arm'+k,'fore'+k];ds+=[cap(C,SHO[s]+ax*F(.02),ELB[s],.125,.105)+t,cap(C,ELB[s],WRI[s],.105,.06)-t]
        q=mir(C,s);n+=['thigh'+k,'shin'+k,'foot'+k];g=LBD(C,s);ds+=[np.where((q[:,2]>.71)&(q[:,2]<1.18),cap(q,HIPJ[1],KNE[1],.14,.125),.9),np.where((q[:,2]<=.71)&(q[:,2]>.215),g,.9),np.where(q[:,2]<=.215,g,.9)]
    return np.array(n)[np.argmin(np.stack(ds,-1),-1)]
def hautteil(name,bone,lo,hi,h=.0023,ex=None):
    def d(): hh=h*DT();l=np.floor(np.asarray(lo)/hh)*hh;return filt(mesh(haut,l,hi,hh,.016),lambda C:(label(C)==bone)&(ex(C) if ex else True))
    fig.jobs.append((name,'haut',bone,d))
hautteil('haut_brust','chest',(-.40,-.50,1.50),(.45,.50,2.26))
hautteil('haut_bauch','spine',(-.30,-.42,1.31),(.45,.42,1.54))
hautteil('haut_becken','hips',(-.30,-.40,1.00),(.40,.40,1.35))
for s,k in((1,'L'),(-1,'R')):
    a,b,c=SHO[s],ELB[s],WRI[s];hautteil('haut_arm'+k,'arm'+k,np.minimum(a,b)-.21,np.maximum(a,b)+.21);hautteil('haut_unterarm'+k,'fore'+k,np.minimum(b,c)-.17,np.maximum(b,c)+.17,ex=(lambda C:(C-ELB[1])@norm(WRI[1]-ELB[1])<.24) if s>0 else (lambda C:(C-WRR)@norm(WRR-ELB[-1])<.0))
    y0,y1=(.02,.56) if s>0 else (-.56,-.02)
    hautteil('haut_schenkel'+k,'thigh'+k,(-.28,y0,.68),(.28,y1,1.22));hautteil('haut_wade'+k,'shin'+k,(-.26,y0,.20),(.24,y1,.74));hautteil('haut_fuss'+k,'foot'+k,(-.24,y0,-.01),(.46,y1,.24))
# ---------- rohes Fleisch in Wunden und Rissen ----------
def fleisch(P,A,B): d=koerper(P);w=np.minimum(wunde(P),ulnafenster(P));return np.maximum(d+F(.019)+F(.022)*sstep(-.002,.010,w)-faser(P,A,B,.0045,62,3,.25)+F(.0012)*fbm(P,60,3),w-F(.030))
def fleischteil(name,bone,lo,hi,A,B,h=.0026):
    def d():
        hh=h*DT()
        try: return filt(mesh(lambda P:fleisch(P,V(*A),V(*B)),lo,hi,hh,.03),lambda C:label(C)==bone)
        except ValueError: return np.zeros((0,3),F),np.zeros((0,3),np.int32)
    fig.jobs.append((name,'fleisch',bone,d))
fleischteil('fleisch_brust','chest',(.10,-.26,1.50),(.42,.30,1.72),(.3,-.1,1.4),(.3,.1,1.75));fleischteil('fleisch_bauch','spine',(.10,-.26,1.34),(.42,.30,1.54),(.3,-.1,1.4),(.3,.1,1.75))
for s,k in((1,'L'),(-1,'R')):
    a,b,c=SHO[s],ELB[s],WRI[s];fleischteil('fleisch_arm'+k,'arm'+k,np.minimum(a,b)-.17,np.maximum(a,b)+.17,a,b);fleischteil('fleisch_unterarm'+k,'fore'+k,np.minimum(b,c)-.13,np.maximum(b,c)+.13,b,c)
    y0,y1=(.10,.54) if s>0 else (-.54,-.10);M=V(1,s,1);fleischteil('fleisch_schenkel'+k,'thigh'+k,(.0,y0,.70),(.26,y1,1.08),HIPJ[s],KNE[s]);fleischteil('fleisch_wade'+k,'shin'+k,(-.25,y0,.28),(.22,y1,.72),KNE[s],ANK[s]);fleischteil('fleisch_fuss'+k,'foot'+k,(-.24,y0,.05),(.30,y1,.24),KNE[s],ANK[s])
# ---------- Knochensplitter, die aus den Oberarmen ragen ----------
def splitter(s):
    i=2 if s>0 else 5;c,t,n,L,B=WU[i];t=norm(V(*t));n=norm(V(*n));n=norm(n-t*(n@t));b=np.cross(n,t);o=[]
    for j,(a,v,l,r,ka,kb) in enumerate(((-.050,.004,.115,.017,-.55,.10),(-.018,-.010,.150,.021,-.28,-.22),(.016,.008,.095,.015,.10,.25),(.046,-.002,.125,.018,.50,-.10),(.074,.004,.070,.012,.75,.15))):
        u=norm(n+t*F(ka)+b*F(kb));m=basis(u,t);bs=V(*c)+t*F(a)+b*F(v)-n*F(.045);H_=l+.030
        def fn(q,H_=H_,r=r,j=j):
            z=q[:,2];w=np.interp(z,[0,H_*.35,H_*.8,H_],[r,r*.92,r*.55,r*.10]).astype(F);an=np.arctan2(q[:,1],q[:,0]);k=ln(q[:,:2]*V(1,1.55))*(1+F(.12)*np.cos(an*3+j)+F(.06)*np.cos(an*7+2*j));zk=z-F(H_)+F(.022)*np.abs(np.sin(an*2.5+j))+F(.006)*noise(q,120,j)
            d=np.maximum(np.maximum((k-w)*F(.85),zk*F(.6)),-z);return np.maximum(d,-(ln(q[:,:2]*V(1,1.55))-w*F(.42)))+F(.0010)*fbm(q*V(1,1,.3),90,2,j)
        o.append(place(mesh(fn,(-.032,-.026,-.004),(.032,.026,H_+.004),.0014*DT()),bs,m))
    return join(o)
for s,k in((1,'L'),(-1,'R')): part('splitter'+k,'altknochen','arm'+k)(lambda s=s:splitter(s))
# ---------- blanke Elle mit Ellenbogenhoecker ----------
def elle(P,s):
    S,E,W=SHO[s],ELB[s],WRI[s];ax,a2,f,l=limbframe(S,E,W,s);o=norm(-f*F(.9)+l*F(.45));O=E+o*F(.082)-a2*F(.006)
    e=lerp(E,W,F(.62 if s>0 else .40))+o*F(.052);d=tube(P,[O,O+a2*F(.075)-o*F(.008),lerp(O,e,F(.6)),e],[.036,.027,.021,.022],.02)
    if s<0: tip=O+V(-.030,-.055,-.085);d=smin(d,tube(P,[O,lerp(O,tip,F(.5)),tip],[.034,.025,.026],.02),.015);d=smin(d,ell(P,tip+l*F(.018),(.026,)*3),.012);d=smin(d,ell(P,tip-l*F(.018),(.028,)*3),.012)
    d=smin(d,ell(P,O+l*F(.030),(.030,.026,.030)),.016);d=smin(d,ell(P,O-l*F(.024)-a2*F(.012),(.028,)*3),.016)
    return smax(d,-ell(P,O+o*F(.040)+a2*F(.010),(.016,.016,.030)),.012)+F(.0022)*fbm(P*V(1,1,.5),42,3)+F(.0010)*np.abs(noise(P,90,4))
for s,k in((1,'L'),(-1,'R')): sdf('elle'+k,'altknochen','fore'+k,np.minimum(ELB[s],WRI[s])-.25,np.maximum(ELB[s],WRI[s])+.12,.0018,.01)(lambda P,s=s:elle(P,s))
for s,k in((1,'L'),(-1,'R')): sdf('naegel'+k,'nagel','foot'+k,(.05,min(s*.14,s*.60),-.01),(.48,max(s*.14,s*.60),.11),.0016)(lambda P,s=s:(lambda q:F(FS)*U(*[ell(q,(x+L+r*.42,y+(-.004,.0,.002,.004,.005)[i]*1.6,r*1.56),(r*.82,r*.66,r*.36),rot(0,18,0)) for i,(x,y,r,L) in enumerate(TOE)]))(footq(P,s)/F(FS)*V(1,1/1.12,1)))
#TEIL2
def link(L,w,seed=0,h=None):
    def fn(q): x=np.maximum(np.abs(q[...,0])-F(L*.30),0);return torus(np.stack([x,q[...,1],q[...,2]],-1),L*.33,w)+F(w*.10)*noise(q,1/L*2.2,seed)-F(w*.12)*np.exp(-((q[...,1]-F(L*.33))**2+(q[...,0]-F(L*.05))**2)/F((w*1.0)**2))
    e=L*.68+w;return mesh(fn,(-e,-L*.34-w*1.4,-w*1.4),(e,L*.34+w*1.4,w*1.4),(h or w*.36)*DETAIL**.4)
def kette(pts,L,w,seed=0,h=None):
    M=[link(L,w,k,h) for k in range(3)];p=resample(pts,L*.98);r=np.random.default_rng(seed);out=[]
    for i in range(len(p)-1):
        t=norm(p[i+1]-p[i]);s=norm(np.cross(t,(.13,.21,.97) if abs(t[2])<.9 else (1,.1,0)));u=np.cross(t,s);a=np.radians((45 if i%2 else -45)+r.uniform(-12,12));y=s*np.cos(a)+u*np.sin(a);out.append(place(M[i%3],(p[i]+p[i+1])/2,np.stack([t,y,np.cross(t,y)],-1)))
    return join(out)
def rolle(P,A,B,n):
    """Rotationskoordinaten um A->B: Laenge, Radius, Winkel"""
    e=norm(np.asarray(B,F)-np.asarray(A,F));x=norm(np.asarray(n,F)-e*(np.asarray(n,F)@e));y=np.cross(e,x);q=P-np.asarray(A,F);t=q@e;a=q@x;b=q@y;return t,np.sqrt(a*a+b*b),np.arctan2(b,a)
def ringweg(A,B,n,t0,R,dreh=360,steig=0.,kipp=0.,a0=0.,m=90):
    e=norm(np.asarray(B,F)-np.asarray(A,F));x=norm(np.asarray(n,F)-e*(np.asarray(n,F)@e));y=np.cross(e,x);a=np.radians(a0+np.linspace(0,dreh,m));t=t0+steig*np.linspace(0,1,m)+kipp*np.cos(a);r=np.array([R(v) for v in t]) if callable(R) else R
    return (np.asarray(A,F)+e*t[:,None]+x*(np.cos(a)*r)[:,None]+y*(np.sin(a)*r)[:,None]).astype(F)
def balken(P,a,b,hx,hy,up=(0,0,1),fase=.004):
    a=np.asarray(a,F);b=np.asarray(b,F);R=basis(b-a,up);L=ln(b-a);q=np.abs((P-(a+b)/2)@R)-V(hx,hy,L/2);d=ln(np.maximum(q,0))+np.minimum(q.max(-1),0);return np.maximum(d,(q[:,0]+q[:,1]+F(fase))*F(.7071))
def rost(P,s=1.): return F(.0007*s)*fbm(P,30,3,3)+F(.0018*s)*np.maximum(noise(P,75,8)-F(.42),0)*2-F(.0020*s)*np.maximum(noise(P,55,12)-F(.55),0)*2   # Hammerschlag, Narben
# ================= Kopf: abgeschlagen, haengt schief unter der Haube (Masse in Schaedel-cm) =================
KS=.0132;HO=V(.352,.0,2.120);HR=rot(0,0,4)@rot(9,0,0)@rot(0,23,0);KD=V(1.05,1.10,1.0)
def kopfcm(P): return ((P-HO)@HR/F(KS)/KD).astype(F)
def kw(x,y,z): return HO+HR@(V(x,y,z)*KD*F(KS))
def _oben(p):
    """Oberschaedel nach dem Blatt vermessen (Seitenansicht 11,16 Bildpunkte je cm, Null in Hoehe des unteren Augenrands)"""
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=ell(p,(-2.3,0,3.1),(8.45,6.55,7.1));d=smin(d,ell(p,(3.6,0,3.9),(5.3,5.3,5.2)),1.8)                       # Hirnschale, Stirn
    d=smax(d,-ell(q,(3.9,8.5,1.8),(3.4,2.2,3.6)),1.3)                                                         # Schlaefengrube
    d=smin(d,ell(p,(4.9,0,-3.0),(4.3,3.7,3.7)),1.3)                                                           # Oberkiefer als Masse
    d=smin(d,ell(q,(-.2,3.4,-2.4),(4.2,2.2,2.4)),1.2);d=smin(d,ell(p,(-4.2,0,-2.4),(4.2,4.2,2.4)),1.5)        # Schaedelbasis, Hinterhaupt
    d=smin(d,ell(q,(5.6,3.6,-.2),(2.6,2.6,3.4)),1.2)   # Augenrahmen als Masse
    d=smin(d,tube(q,[(9.0,.5,1.7),(9.2,2.4,2.25),(8.2,4.5,3.3),(6.3,5.6,2.0),(6.0,5.7,-.4)],[1.05,1.35,1.20,.85,.80],.6),.8)   # zornige Brauen: innen tief, aussen hoch
    d=smin(d,tube(q,[(7.7,2.9,-2.4),(6.9,4.7,-2.4),(4.6,6.2,-2.2),(1.0,6.6,-1.7),(-1.6,6.1,-1.3)],[1.15,1.20,.80,.62,.75],.7),1.1)  # Jochbogen
    d=smin(d,tube(p,[(8.6,0,1.9),(9.5,0,.6),(10.2,0,-.5)],[.85,.68,.44],.4),.6);d=smin(d,ell(q,(-2.4,5.5,-3.2),(1.3,1.1,2.0)),.9)       # Nasenbein, Warzenfortsatz
    d=smax(d,-ell(q,(9.3,3.3,-.05),(4.5,2.4,1.80),rot(0,0,12)@rot(22,0,0)),.45);d=smax(d,-ell(q,(6.0,2.7,-.1),(2.6,1.3,1.2)),.6)     # Augenhoehlen, sehr tief
    d=smax(d,-U(ell(q,(9.4,.78,-2.6),(3.4,.80,1.25),rot(-16,0,0)),ell(p,(9.7,0,-1.35),(3.2,.72,1.25))),.28);d=smin(d,tube(p,[(6.9,0,-1.4),(7.6,0,-3.4)],[.14,.24],.2),.25)
    return smax(d,-ell(q,(6.5,4.6,-4.6),(1.9,1.15,1.35)),.8)                                                   # Wangengrube, nicht durchgehend
ZX,ZR,ZQ=3.6,6.05,.60      # Zahnbogen: Mitte, Radius, Breite zu Tiefe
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
def rohkopf(p): return smin(_oben(p),_bogen(p,-4.55),.5)
def _bogen(p,z0):   # Zahnfach mit Wurzelwuelsten
    a=np.arctan2(p[:,1]/F(ZQ),p[:,0]-F(ZX));r=np.sqrt((p[:,0]-F(ZX))**2+(p[:,1]/F(ZQ))**2);w=F(.16)*np.cos(a*2*np.pi/.235+np.pi);d=np.sqrt(np.maximum(np.abs(r-F(ZR)+F(.55))-F(.55)-w,0)**2+np.maximum(np.abs(p[:,2]-F(z0))-F(.55),0)**2)-F(.42);return np.maximum(d*F(.75),F(ZX-1.2)-p[:,0])
def _unterkiefer(p):
    q=p.copy();q[:,1]=np.abs(q[:,1])
    d=tube(q,[(-.1,5.9,-2.2),(.3,6.05,-5.0),(.9,5.95,-7.6),(3.2,5.0,-9.2),(6.6,3.1,-10.0),(8.3,1.2,-10.2),(8.6,0,-10.2)],[.75,1.05,1.45,1.30,1.30,1.35,1.35],.9)
    d=smin(d,tube(q,[(1.5,5.7,-3.0),(1.6,5.6,-6.0),(3.2,4.7,-7.9)],[.55,.95,1.0],.6),1.0);d=smin(d,_bogen(p,-8.75),.9);d=smin(d,ell(q,(8.9,1.0,-10.5),(1.05,1.5,.95)),.9)
    return smax(d,-ell(q,(10.2,0,-9.35),(1.0,2.0,.45)),.4)
def _rauh(p,d): return (d+F(.08)*fbm(p,1.3,3,2)+F(.03)*noise(p,5.,6))*F(KS)
Klo,Khi=(.12,-.20,1.90),(.56,.20,2.36)
@sdf('rachen','under','head',Klo,Khi,.0024)
def _(P): p=kopfcm(P);return ell(p,(3.8,0,-6.4),(4.2,3.0,3.0))*F(KS)
@sdf('schaedel','altknochen','head',Klo,Khi,.0014)
def _(P): p=kopfcm(P);n_=noise(p,.42,21);d=rohkopf(p)+F(.12)*np.exp(-(n_/F(.05))**2);return _rauh(p,d)
@sdf('zaehneO','zahn','head',Klo,Khi,.0011)
def _(P): p=kopfcm(P);return _zahn(p,0,{(1,2)})*F(KS)+F(.0003)*noise(P,200,3)
@sdf('kiefer','altknochen','jaw',Klo,Khi,.0014)
def _(P): p=kopfcm(P);return _rauh(p,_unterkiefer(p))
@sdf('zaehneU','zahn','jaw',Klo,Khi,.0011)
def _(P): p=kopfcm(P);return _zahn(p,1,{(-1,1)})*F(KS)+F(.0003)*noise(P,200,3)
@sdf('lippen','fleisch','jaw',Klo,Khi,.0014)
def _(P):      # eingetrocknete Hautreste am Unterkiefer
    p=kopfcm(P);return smax(_unterkiefer(p)-F(.20)-F(.10)*noise(p,1.6,4),F(.25)+F(1.1)*noise(p*V(1,1,.6),.55,14)+F(.5)*noise(p,1.8,15),.15)*F(KS)
@sdf('halsstumpf','fleisch','neck',(.10,-.13,1.96),(.34,.13,2.20),.0026)
def _(P): A,B=V(.15,0,2.06),V(.262,0,2.105);d=np.maximum(cap(P,A,B,.082,.076),(P-B)@norm(B-A)+F(.012)*noise(P,24,3));return d-faser(P,A,B,.004,60,2,.1)
@sdf('halswirbel','altknochen','neck',(.18,-.09,2.02),(.36,.09,2.18),.0018)
def _(P): return vertebra(P,V(.266,0,2.108),basis(norm(V(.93,0,.36)),(0,1,0))@rot(0,0,90),1.7)+F(.001)*fbm(P,60,3)
HBC=V(.330,0,2.125)
def kopfkoll(P):
    p=kopfcm(P);d=np.minimum(rohkopf(p),_unterkiefer(p))*F(KS);return np.minimum(d,ell(P,HBC+V(-.030,0,.022),(.150,.138,.130)))
_H=None
def haubentuch():
    """rundes Tuch, faellt vom Scheitel ueber den Kopf"""
    global _H
    if _H is None:
        nu,nv=150,62;u,t=g2(nu,nv);a=u*2*np.pi-np.pi;s=.0015+.4805*t;R0=.150;ph=np.clip(s/R0,0,np.pi/2);hang=np.maximum(s-R0*np.pi/2,0);k=np.stack([np.cos(a)*1.5,np.sin(a)*1.5,0*a],-1).astype(F)
        r=R0*np.sin(ph)+.010*sstep(0,.05,s)+sstep(.05,.30,s)*(.016*np.sin(a*9+2.4*noise(k,1.6,3))*(1+.6*noise(k,2.,4))+.010*np.sin(a*17+3*noise(k,2.,5)))+.10*hang;X=np.stack([HBC[0]-.012+r*np.cos(a)*1.02,r*np.sin(a)*.96,HBC[2]+.170+R0*(np.cos(ph)-1)-hang],-1).astype(F)
        c=baked(kopfkoll,HBC-V(.40,.40,.55),HBC+V(.40,.40,.30),.010);Y=drape(X,(t<.02).astype(F),lambda P:c(P)-F(.012),steps=120,iters=12,seed=2,bendk=.10,damp=.97,fric=.5,closed=True);_H=upgrid(Y,3)
    return _H
@part('haube','haube','head')
def _():
    Z=haubentuch();n=Z.shape[0];uu=np.linspace(-180,180,n);lim=(lin(uu,[-180,-110,-70,-48,-30,-16,0,14,28,44,66,110,180],[.42,.42,.40,.376,.318,.285,.277,.280,.297,.340,.39,.42,.42])/.482)[:,None]
    m=fransen(n,Z.shape[1],4,lim,16,.16,.62,.45);m[-1]=m[0];N=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));q=(Z*V(1,1,.55)).astype(F);U_,T=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,Z.shape[1]),indexing='ij');k=np.stack([np.cos(U_*2*np.pi)*3,np.sin(U_*2*np.pi)*3,T*.8],-1).astype(F)
    return sheet(Z+N*(F(.0055)*(F(.5)-np.abs(noise(k,2.2,9))*2)*sstep(.05,.4,T)+F(.0022)*fbm(q,34,3,3)+F(.0008)*noise(q,150,4))[...,None],m,.0045)
@part('haar','haube','head')
def _():
    """verfilzte, flache Straehnen ueber Stirn und Kapuze; vorne enden sie knapp ueber dem Gebiss"""
    Z=haubentuch();nu,nv=Z.shape[:2];N=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));N=N*np.sign((N*(Z-HBC)).sum(-1).mean());g=np.random.default_rng(17);A=_augen(Z);out=[];K=30
    zahn=float(kw(9.6,0,-5.0)[2]);uu=np.linspace(-180,180,nu)
    BU=g.uniform(-78,78,17)
    for i in range(215):
        front=i<165;b_=BU[g.integers(0,len(BU))];w0=b_+g.normal(0,7) if front else g.uniform(75,285);lage=g.integers(0,3);t0=g.uniform(.20,.42) if lage else g.uniform(.34,.52);dr=(b_-w0)*.8+g.normal(0,8) if front else g.normal(0,12);w1=(w0+dr+180)%360-180
        # Ende: vorne ueber den Zaehnen, seitlich am Kiefer entlang, hinten im Kragen
        ziel=zahn+(g.uniform(.006,.060) if abs(w1)<30 else g.uniform(-.075,.045) if abs(w1)<62 else g.uniform(-.040,.09))
        t=np.linspace(0,1,K);phase=g.uniform(0,6);w=w0+dr*t**1.3+6.5*np.sin(t*g.uniform(4,9)+phase)*t;col=((w+180)%360)/360*(nu-1);ci=np.rint(col).astype(int)
        zc=Z[ci[-1],:,2];te=np.argmax(zc<ziel)/(nv-1) if (zc<ziel).any() else .7
        if te-t0<.08: continue
        tt=(t0+(te-t0)*t)*(nv-1);ti=np.clip(np.rint(tt).astype(int),0,nv-1);p=Z[ci,ti].copy();n=N[ci,ti]
        from scipy.ndimage import gaussian_filter1d as gf
        p=gf(p,1.4,axis=0,mode='nearest');n=norm(gf(n,2.,axis=0,mode='nearest'));off=.0035+.0045*lage+g.uniform(0,.003);p=p+n*(off*np.minimum(t*7,1)+.010*t**3*g.uniform(0,1))[:,None]
        if min(float(ln(p[:,1:]-a[1:]).min()) if abs(w1)<60 else 1 for a in A)<.0125: continue
        b=g.choice((.0032,.0048,.0070,.0098))*g.uniform(.85,1.15)*(1 if lage else 1.2);pr=np.interp(t,[0,.10,.55,.85,1],[.25,.95,1,.60,.06]);out.append(sweep(p.astype(F),pr*b,9,pr*b*.36+.0004,up=n,bump=.35,seed=i,bf=160))
        if g.random()<.6: j=int(K*g.uniform(.45,.65));q=p[j:]+np.cross(np.gradient(p,axis=0)[j:],n[j:])/.006*0;q=q+V(0,1,0)*(g.choice((-1,1))*.016*np.linspace(0,1,K-j)**1.2)[:,None]+n[j:]*.002;q[:,2]-=np.linspace(0,1,K-j)*g.uniform(-.01,.016);pq=np.linspace(1,.08,K-j)*b*.45;out.append(sweep(q.astype(F),pq,6,pq*.5+.0003,up=n[j:]))
    return join(out)
@sdf('augenglimmen','glow','head',(.36,-.12,1.98),(.60,.12,2.20),.0008)
def _(P): Z=haubentuch().reshape(-1,3);o=[];return U(*[ln(P-c)-F(.0028) for c in _augen(Z)])
def _augen(Z):
    o=[]
    for y,z in((-.040,2.098),(.040,2.104)): k=(np.abs(Z[:,1]-y)<.006)&(np.abs(Z[:,2]-z)<.006)&(Z[:,0]>.33);o.append(V(float(Z[k,0].max())+.0110 if k.any() else .46,y,z))
    return o
# ================= Halseisen =================
KC=V(.225,0,2.070);KT=norm(V(-.70,0,.714));KN_=norm(V(.714,0,.70));KRA,KRB=.238,.218
def kring(a,k=1.,n=0.): a=np.asarray(a,F);return KC-KT*(KRA*k*np.cos(a))[...,None]+V(0,1,0)*(KRB*k*np.sin(a))[...,None]+KN_*F(n)
def kq_(P): q=P-KC;return -(q@KT),q[:,1],q@KN_        # vorn, links, Achse
@sdf('halseisen','eisen','chest',KC-.31,KC+.31,.0014)
def _(P):
    u,y,n=kq_(P);a=np.arctan2(y/F(KRB),u/F(KRA));k=np.mod(a*F(12/(2*np.pi))+F(.5),1)-F(.5);r=np.sqrt((u/F(KRA))**2+(y/F(KRB))**2)*F(.225)*(1+F(.035)*np.cos(k*F(np.pi*2/12)*2)-F(.035))
    d=r-F(.225)-F(.10)*n;b=slab(np.abs(n)-F(.036),d,.0095,.004);rim=slab(np.abs(np.abs(n)-F(.032))-F(.0065),d-F(.004),.0095,.003);b=np.minimum(b,rim)
    b=np.maximum(b,-np.maximum(np.abs(np.abs(k)-F(.5))*F(.118)-F(.0016),F(.006)-d));nk=np.sqrt((np.abs(np.abs(k)-F(.34))*F(.118))**2+n**2);b=np.minimum(b,np.sqrt(nk**2+(d-F(.008))**2)-F(.0085));return b+rost(P)
@part('halsdornen','eisen','chest')
def _():
    out=[];g=np.random.default_rng(4)
    for i in range(12):
        a=i*np.pi/6;c=kring(np.array(a),1.03);rd=norm(c-KC);u=norm(rd*.92-KN_*.40);L=(.245,.245,.235,.215,.195,.185,.185)[min(i,12-i)]*g.uniform(.95,1.05);R=basis(u,(0,1,.2))
        def fn(q,L=L,i=i):
            z=q[:,2];w=np.interp(z,[-.02,0,.02,L*.5,L*.9,L],[.031,.031,.025,.0150,.0045,.0008]).astype(F);an=np.arctan2(q[:,1],q[:,0]);r=ln(q[:,:2])*(1+F(.05)*np.cos(an*6));return np.maximum(np.maximum((r-w)*F(.92),z-F(L)),-z-F(.02))+rost(q+F(i),.7)
        out.append(place(mesh(fn,(-.036,-.036,-.022),(.036,.036,L+.004),.0016*DT()),c+u*F(.006),R))
    return join(out)
# ================= offener Sargkaefig =================
def _boden(x,y,o=.040):
    z=np.linspace(2.45,1.7,300,dtype=F);d=koerper(np.stack([z*0+F(x),z*0+F(y),z],-1),True,False);return float(z[np.argmax(d<o)])
KX0=-.105;KY0=.045
KF={(sx,sy):(V(KX0+sx*.135,KY0+sy*.158,2.700),V(KX0+sx*.205,KY0+sy*.278,2.445),V(KX0+sx*.160,KY0+sy*.215,_boden(KX0+sx*.160,KY0+sy*.215,.075)+.012)) for sx in(1,-1) for sy in(1,-1)}
KLO,KHI=(-.36,-.30,1.95),(.16,.40,2.76)
@sdf('kaefig','eisen','chest',KLO,KHI,.0015)
def _(P):
    o=[];h=F(.0145)
    for (sx,sy),(T,M,B) in KF.items():
        for a,b in((T,M),(M,B)):
            for dx,dy in((0,0),(-sx*.036,0),(0,-sy*.036)): v=V(dx,dy,0);o.append(balken(P,a+v,b+v,.0135,.0135,(sx,sy*.2,0)))        # Eckstab aus drei Leisten
            o.append(np.maximum(balken(P,a+V(-sx*.018,-sy*.004,0),b+V(-sx*.018,-sy*.004,0),.022,.0045,(0,1,0)),-1))
        o.append(box(P,M+V(-sx*.014,-sy*.014,0),(.036,.036,.022),.007)-F(0));o.append(box(P,B+V(-sx*.014,-sy*.014,-.006),(.046,.046,.010),.004));o.append(box(P,T+V(-sx*.012,-sy*.012,-.002),(.032,.032,.020),.006))
        for dx,dy in((.022,.0),(-.030,-.028)): o.append(ell(P,M+V(sx*dx,sy*dy,.0),(.009,.009,.009)))
    for s in(1,-1):
        a,b=KF[(s,1)][0],KF[(s,-1)][0]
        for dz,dx in((0,0),(-.040,0)): o.append(balken(P,a+V(-s*dx,0,dz),b+V(-s*dx,0,dz),.013,.013))
        o.append(balken(P,a+V(-s*.004,0,-.02),b+V(-s*.004,0,-.02),.005,.020));a,b=KF[(1,s)][0],KF[(-1,s)][0]
        for dz in(0,-.040): o.append(balken(P,a+V(0,0,dz),b+V(0,0,dz),.013,.013))
        o.append(balken(P,a+V(0,-s*.004,-.02),b+V(0,-s*.004,-.02),.005,.020))
    for y in(KY0-.082,KY0+.082): o.append(balken(P,(KX0-.135,y,2.672),(KX0+.135,y,2.672),.011,.011));o.append(np.sqrt((np.sqrt((P[:,0]-F(KX0))**2+(P[:,2]-F(2.650))**2)-F(.014))**2+(P[:,1]-F(y))**2)-F(.0045))
    return U(*o)+rost(P)
@sdf('kaefigbrett','eisen','chest',(-.27,-.15,2.69),(.06,.24,2.75),.0022)
def _(P): b=np.minimum.reduce([np.abs(P[:,1]-F(KY0+y)) for y in(-.055,.052)]);return np.maximum(box(P,(KX0,KY0,2.716),(.146,.170,.010),.004),-np.maximum(F(.0016)-b*0+b-F(.0035),F(2.719)-P[:,2]))+rost(P)
KZ=[(KX0+.075,KY0-.112,2.724,.042,.050),(KX0,KY0+.006,2.724,.045,.128),(KX0-.075,KY0+.108,2.724,.024,.075)]
@sdf('kerzen','wax','chest',(-.30,-.20,2.60),(.09,.28,2.90),.0014)
def _(P):
    d=candles(P,KZ,4);r=np.random.default_rng(9)
    for x,y,z,a,h in KZ: d=smin(d,ell(P,(x,y,z+.002),(a*2.0,a*1.9,.010)),.010)
    for x,y,l,w in((.043,-.150,.045,.008),(.045,-.125,.075,.0075),(.046,-.098,.105,.0085),(.044,-.070,.050,.007),(.040,.075,.050,.0065),(.046,.095,.100,.0075),(.044,.125,.060,.007),(-.253,.120,.085,.0075),(-.254,.090,.050,.0065),(-.252,-.10,.060,.007),(-.254,.02,.040,.0065)):
        c=KZ[0] if y<-.05 else KZ[2] if y>.05 else KZ[1];y=y+KY0;d=smin(d,tube(P,[(lerp(c[0],x,.4),lerp(c[1],y,.6),2.729),(x-np.sign(x+.1)*.012,y,2.727),(x+np.sign(x+.1)*.002,y,2.712),(x+np.sign(x+.1)*.004,y,2.724-l*.75),(x+np.sign(x+.1)*.004,y,2.724-l)],[w*1.5,w*1.3,w,w*.62,w*.95],.004),.008)
    return d+F(.0006)*noise(P,60,2)
@sdf('dochte','under','chest',(-.22,-.11,2.76),(.0,.20,2.90),.0009)
def _(P): return wicks(P,KZ)-F(.0008)
@sdf('flammen','flame','chest',(-.22,-.11,2.76),(.01,.20,3.04),.0012)
def _(P): return flames(P,[(x,y,z,max(a*.62,.0205),h) for x,y,z,a,h in KZ])
@part('fesselketten','eisen','chest')
def _(): return join([kette([(KX0,y,2.652),(KX0,y,2.440)],.0400,.0050,k,None) for k,y in enumerate((KY0-.082,KY0+.082))])
@part('fesseln','eisen','chest')
def _():
    def fn(q): r=ln(q[:,:2]);d=slab(np.abs(r-F(.0365))-F(.0062),q[:,2],.0165,.003);return U(d,np.sqrt((np.sqrt(q[:,0]**2+(q[:,1]-F(.050))**2)-F(.0095))**2+q[:,2]**2)-F(.0042),box(q,(.0,-.045,0),(.011,.006,.010),.002))+rost(q,.6)
    m=mesh(fn,(-.05,-.056,-.022),(.05,.068,.022),.0014*DT());return join([place(m,(KX0,y,2.382),basis(norm(V(.9,s*.42,0)))@rot(0,0,s*4)) for s,y in((-1,KY0-.082),(1,KY0+.082))])
# Joch hinten: Bogen mit drei Dornen, haelt den Kaefig
def _joch():
    p=[]
    for y in np.linspace(-.23,.32,23):
        z=2.165-.020*(1-((y-KY0)/.275)**2);x=np.linspace(-.75,-.05,350,dtype=F);d=koerper(np.stack([x,x*0+F(y),x*0+F(z)],-1),True,False);p.append((float(x[np.argmax(d<.105)]),y,z))
    p=np.array(p);from_=np.convolve(np.pad(p[:,0],3,mode='edge'),np.ones(7)/7,'valid');p[:,0]=np.minimum(p[:,0],from_);return p.astype(F)
JO=_joch()
@sdf('joch','eisen','chest',JO.min(0)-.06,JO.max(0)+.06,.0015)
def _(P):
    x=np.interp(P[:,1],JO[:,1],JO[:,0]).astype(F);z=np.interp(P[:,1],JO[:,1],JO[:,2]).astype(F);d=np.maximum(slab(np.abs(P[:,2]-z)-F(.030),(P[:,0]-x)*F(.85),.0095,.004),np.abs(P[:,1]-F(KY0))-F(.244));k=np.abs(np.mod(P[:,1]/F(.092)+F(.5),1)-F(.5))*F(.092);d=np.maximum(d,-np.maximum(np.abs(k-F(.046))-F(.0016),P[:,0]-x+F(.005)))
    o=[d]+[sph(P,(np.interp(y,JO[:,1],JO[:,0])-.009,y,np.interp(y,JO[:,1],JO[:,2])),.0095) for y in(KY0-.21,KY0-.09,KY0+.09,KY0+.21)]
    for s in(1,-1): B=KF[(-1,s)][2];o.append(balken(P,B+V(0,-s*.01,.030),(np.interp(KY0+s*.215,JO[:,1],JO[:,0])+.004,KY0+s*.215,2.172),.016,.010))
    return U(*o)+rost(P)
@part('jochdornen','eisen','chest')
def _():
    out=[]
    for i,(y,L) in enumerate(((-.165,.175),(0,.215),(.165,.175))):
        u=norm(V(-.50,y*2.6,-.80));y=y+KY0;c=V(np.interp(y,JO[:,1],JO[:,0])-.006,y,np.interp(y,JO[:,1],JO[:,2])-.004)
        def fn(q,L=L): z=q[:,2];w=np.interp(z,[-.02,0,.02,L*.5,L*.9,L],[.030,.030,.024,.0140,.0045,.0008]).astype(F);an=np.arctan2(q[:,1],q[:,0]);r=ln(q[:,:2])*(1+F(.05)*np.cos(an*6));return np.maximum(np.maximum((r-w)*F(.92),z-F(L)),-z-F(.02))+rost(q+F(i),.7)
        out.append(place(mesh(fn,(-.036,-.036,-.022),(.036,.036,L+.004),.0016*DT()),c,basis(u,(0,1,.1))))
    return join(out)
# ================= Axt: Oberschenkelknochen, Grabstein, narbiges Halbmondblatt =================
def axt(P): return (P-GO)@AX
def aw(e,u,n=0.): return GO+AX@V(e,u,n)
_ec=[aw(e,u,n) for e in(-.14,.68) for u in(-.10,1.12) for n in(-.12,.12)];ALO,AHI=np.min(_ec,0)-.01,np.max(_ec,0)+.01
_sc=[aw(e,u,n) for e in(-.13,.13) for u in(-.62,.56) for n in(-.13,.13)];SLO_,SHI_=np.min(_sc,0),np.max(_sc,0)
@sdf('stiel','altknochen','itemR',SLO_,SHI_,.0019,.01)
def _(P):
    q=axt(P);u=q[:,1];r=np.interp(u,[-.44,-.37,-.28,-.14,0,.16,.30,.40,.50],[.062,.052,.043,.0385,.0375,.0385,.045,.055,.064]).astype(F);e=q[:,0]-F(.016)*np.sin((u+F(.4))*3.2);n=q[:,2];a=np.arctan2(n,e)
    d=np.maximum(np.sqrt((e*F(1.02))**2+(n*F(.96))**2)-r-F(.0022)*np.maximum(np.cos(a*2+1.2),0),np.maximum(u-F(.55),-u-F(.47)))*F(.95)
    for s,R in((1,(.060,.078,.056)),(-1,(.064,.084,.054))): d=smin(d,ell(q,(-.006,-.470,s*.056),R),.030)
    d=smin(d,ell(q,(.040,-.435,0),(.036,.050,.040)),.030);d=smax(d,-ell(q,(-.014,-.560,0),(.060,.055,.020)),.026)
    k=np.abs(noise(np.stack([a*F(1.1),u*F(3.),u*0],-1).astype(F),1.7,5));d=d+F(.0024)*np.exp(-(k/F(.045))**2);por=np.maximum(noise(q,85,4)-F(.30),0)*sstep(-.36,-.46,u);return d+F(.0022)*fbm(q*V(1,.35,1),34,4,2)+F(.004)*por
STV=[(-.070,.50),(-.080,.86),(-.055,.985),(.015,1.050),(.080,1.015),(.135,1.045),(.215,.985),(.245,.90),(.250,.72),(.268,.62),(.300,.50),(.315,.425),(.235,.365),(.190,.430),(.10,.440),(.02,.475)]
def stein(q):
    e,u,n=q.T;w=q.copy();w[:,2]=0;d2=poly(e+F(.010)*noise(w,14,2)+F(.006)*noise(w,38,3),u+F(.010)*noise(w,15,5)+F(.006)*noise(w,40,6),STV);h=F(.062)+F(.004)*noise(w,9,8);dz=np.abs(n)-h;d=np.maximum(d2,dz);f=F(.020)+F(.012)*noise(q,12,9)
    d=np.maximum(d,(d2+dz+f)*F(.7071));s=np.where(n>0,1.,-1.).astype(F)
    sch=np.minimum(noise(q*V(1,.55,1),9,11),F(.55))*F(.010);d=d+sch                                                                   # grob gespaltene Flaechen
    c1,c2=cells(q*V(1,.75,.35)+F(.02)*np.stack([noise(q,20,4)]*3,-1),7.5,3);c=(c2-c1)/F(7.5);ri=np.where(noise(w,5.5,17)>-.12,F(.010)*np.exp(-(c/F(.0045))**2),0);d=d+ri
    L=np.floor((n*F(1.)+F(.012)*noise(w,10,13))/F(.030));d=np.where(d2>-.020,d+F(.004)*noise(np.stack([L*3.1,e*8,u*8],-1).astype(F),1.,14),d);return d+F(.0030)*fbm(q,30,4,7)+F(.0016)*np.maximum(noise(q,80,15)-F(.2),0)
@sdf('grabstein','grabstein','itemR',ALO,AHI,.0024,.012)
def _(P): return stein(axt(P).astype(F))*F(.9)
EK=[(.375,1.045),(.470,.925),(.545,.785),(.602,.620),(.630,.450),(.622,.290),(.580,.140),(.512,.020),(.425,-.075)]
BL=EK+[(.448,.030),(.438,.095),(.405,.135),(.335,.165),(.200,.250),(.200,.900),(.270,.960),(.345,.935),(.352,.985)]
def _spline(p,n=60):
    from scipy.interpolate import CubicSpline
    p=np.array(p);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];return CubicSpline(t,p)(np.linspace(0,t[-1],n))
EKs=_spline(EK,26);BLs=[tuple(v) for v in EKs]+BL[len(EK):]
def blattmass(q):
    e,u,n=q.T;w=q.copy();w[:,2]=0;d2=poly(e,u,BLs);t=None
    for a,b in zip(EKs[:-1],EKs[1:]): ab=b-a;s=np.clip(((e-F(a[0]))*F(ab[0])+(u-F(a[1]))*F(ab[1]))/F(ab@ab),0,1);x=np.sqrt((e-F(a[0])-s*F(ab[0]))**2+(u-F(a[1])-s*F(ab[1]))**2);t=x if t is None else np.minimum(t,x)
    sch=F(.007)*np.maximum(noise(w,16,21)-F(.28),0)*3+F(.0035)*np.maximum(noise(w,46,22)-F(.25),0)*2
    for k,(i,r) in enumerate(((4,.016),(8,.022),(12,.013),(17,.020),(21,.012))): c=EKs[i];sch=np.maximum(sch,F(r)-np.sqrt((e-F(c[0]))**2+((u-F(c[1]))*F(1.7))**2)+F(.004)*noise(w,60,k))
    return e,u,n,w,np.maximum(d2,sch-t),t
BREIT=.092
@sdf('schneide','klinge','itemR',ALO,AHI,.0018,.012)
def _(P):
    q=axt(P).astype(F);e,u,n,w,d2,t=blattmass(q);g=t+F(.010)*noise(w,11,24)+F(.004)*noise(w,40,25);h=np.minimum(F(.0016)+t*F(.215),F(.0215))-F(.0030)*np.maximum(noise(w,30,26)-F(.15),0)-F(.0022)*np.maximum(noise(w,75,27)-F(.2),0)
    return np.maximum(np.maximum(d2,(np.abs(n)-h)*F(.95)),g-F(BREIT))+F(.0012)*fbm(q,46,3,28)
@sdf('blattkoerper','eisen','itemR',ALO,AHI,.0021,.012)
def _(P):
    q=axt(P).astype(F);e,u,n,w,d2,t=blattmass(q);g=t+F(.010)*noise(w,11,24)+F(.004)*noise(w,40,25);h=F(.0175)+F(.004)*noise(w*V(1.6,.7,1),13,29)+F(.0022)*noise(w*V(2,.6,1),34,30);return np.maximum(np.maximum(d2+F(.004)*noise(w,34,31),(np.abs(n)-h)*F(.95)),F(BREIT-.004)-g)+F(.0020)*fbm(q,30,3,32)
def bandh(e): return np.interp(e,[-.2,.265,.300,.325,.60],[.0710,.0710,.056,.0300,.0275]).astype(F)
@sdf('axtbaender','eisen','itemR',ALO,AHI,.0015,.012)
def _(P):
    q=axt(P).astype(F);e,u,n=q.T;o=[]
    for k,(u0,e1) in enumerate(((.560,.455),(.875,.430))):
        v=u-F(u0)-F(.03)*(e-F(.2))-F(.003)*noise(q,14,k);h=bandh(e);r=np.maximum(np.abs(np.abs(n)-h)-F(.0065),np.maximum(np.maximum(e-F(e1),-e-F(.095)),np.abs(v)-F(.0335)));b=np.maximum(np.maximum(np.abs(e+F(.0925))-F(.0065),np.abs(n)-F(.0775)),np.abs(v)-F(.0335));r=np.minimum(r,b)
        r=np.maximum(r,(np.abs(v)-F(.0335)+np.abs(np.abs(n)-h)-F(.0025))*F(.7071)) if 0 else r
        for x in(-.040,.095,.205,.395):
            for s in(1,-1): o.append(ell(q,(x,u0+.03*(x-.2),s*(float(bandh(np.array(x)))+.006)),(.0125,.0125,.010)))
        o.append(r)
    # Eisenschelle am Stielansatz, mit Kante und Bolzen
    r=np.sqrt(e**2+n**2);a=np.arctan2(n,e);rr=r*(1+F(.045)*np.cos(a*8)-F(.045));s=slab(np.abs(u-F(.435)-F(.012)*np.cos(a))-F(.044),rr-F(.080),.0125,.004);o+=[s,slab(np.abs(np.abs(u-F(.435)-F(.012)*np.cos(a))-F(.038))-F(.007),rr-F(.088),.0085,.003),box(q,(-.105,.435,0),(.036,.032,.024),.006),cyl(q,(-.115,.435,-.038),(-.115,.435,.038),.013,.003)]
    return U(*o)+rost(P)
def stielr(u): return float(np.interp(u,[-.44,-.37,-.28,-.14,0,.16,.30,.40,.50],[.062,.052,.043,.0385,.0375,.0385,.045,.055,.064]))
@part('stielketten','eisen','itemR')
def _():
    A,B=aw(0,0),aw(0,1);o=[]
    for k,(u0,kp,st) in enumerate(((.335,.012,.0),(.275,-.012,0),(.205,.010,.0),(.128,-.006,0),(-.152,.012,0))): Rf=lambda t:stielr(t)+.0085;L=2*np.pi*Rf(u0);n=max(5,int(round(L/.0475)));W=ringweg(A,B,AX[:,0],u0,lambda t:Rf(t),360,st,kp,40*k,120);o.append(kette(W,L/n/.98*1.0,.0068,k))
    return join(o)
# ================= linker Panzerhandschuh =================
WL,EL=WRI[1],ELB[1];AL=norm(EL-WL);SCHR=lambda x:np.interp(x,[-.02,.0,.06,.14,.24,.34,.37],[.090,.088,.090,.102,.122,.143,.148])
CLO,CHI=np.minimum(WL-V(.13,.13,.05),WL+AL*.36-.19),np.maximum(WL+V(.13,.13,.05),WL+AL*.36+.19)
@sdf('stulpe','eisen','foreL',CLO,CHI,.0021)
def _(P):
    t,r,a=rolle(P,WL,EL,(0,1,0));k=np.mod(a*F(7/(2*np.pi)),1)-F(.5);R=SCHR(t).astype(F);d=r*(1-F(.020)+F(.020)*np.cos(k*F(2*np.pi/7)*2.2))-R+F(.003)*noise(P,14,5);kante=F(.350)+F(.012)*np.cos(a+1.)
    g=slab(np.maximum(t-kante,-t-F(.030)),d,.0085,.003);g=np.maximum(g,-np.maximum(np.abs(np.abs(k)-F(.5))*r*F(2*np.pi/7)-F(.0022),F(.002)-d))
    o=[g,slab(np.abs(t-kante+F(.012))-F(.014),d-F(.0065),.0085,.003),slab(np.abs(t-F(.012))-F(.018),d-F(.006),.0075,.003)]
    for x in(.012,):
        pass
    kk=np.abs(k)*r*F(2*np.pi/7);o.append(np.sqrt(kk**2+(t-kante+F(.012))**2+(d-F(.014))**2)-F(.0085));return U(*o)+rost(P,1.2)
@sdf('stulpenfutter','altleder','foreL',CLO,CHI,.0028)
def _(P): t,r,a=rolle(P,WL,EL,(0,1,0));R=SCHR(t).astype(F);d=r-R+F(.0105);return np.maximum(np.maximum(d,-(d+F(.005))),np.maximum(t-F(.325)-F(.01)*noise(P,30),-t-F(.02)))+F(.0012)*fbm(P,40,3)
@part('stulpenketten','eisen','foreL')
def _():
    f=lambda t:float(SCHR(t))+.0185;o=[]
    for k,(t0,st,kp,a0) in enumerate(((.285,-.010,.022,20),(.180,.0,-.026,200),(.082,.0,.020,80))): W=ringweg(WL,EL,(0,1,0),t0,f,360,0*st,kp,a0,160);L=float(ln(np.diff(W,axis=0)).sum());n=int(round(L/.080));o.append(kette(W,L/n/.98,.0098,k))
    W=ringweg(WL,EL,(0,1,0),.205,f,150,-.075,.0,-60,90);o.append(kette(W,.0816,.0098,7));return join(o)
HLO,HHI=WL-V(.17,.20,.36),WL+V(.24,.15,.10)
def fingerpunkte(i):
    y=(.0350,.0118,-.0118,-.0345)[i];k=(1.,1.06,1.,.90)[i];r=.0125*k;R=GRL+r*1.02;c=V(.078,0,CZL);kn=V(c[0]-.002,y,c[2]-R*1.10);return [V(.010,y*.64,-.0165),V(kn[0]-.004,y*1.02,-.0135)]+[V(c[0]+R*np.cos(a)*1.10,y*.97,c[2]+R*np.sin(a)*1.10) for a in np.radians((-34,36,110))],r
@sdf('handschuh','under','handL',HLO,HHI,.0023)
def _(P): q=(P-WL)@HLl/F(HSL);d=fleshfist(q.astype(F),GRL,CZL,.0100)*F(HSL);return smin(d,cap(P,WL+AL*F(.03),WL-AL*F(.05),.070,.068),.03)
@sdf('panzerhand','eisen','handL',HLO,HHI,.0012,.01)
def _(P):
    q=((P-WL)@HLl/F(HSL)).astype(F);o=[]
    def glied(a,b,w,h,up,g=.0025,lap=.003):
        z=norm(b-a);u=np.asarray(up,F);x=norm(np.cross(u,z));R=np.stack([x,np.cross(z,x),z],-1);L=ln(b-a);v=(q-(a+b)/2)@R;xx,yy,zz=v.T;w_=F(w)*(1+F(.10)*zz/F(L/2));d=np.maximum(np.maximum(np.abs(xx)-w_,np.abs(yy)-F(h)),np.abs(zz)-F(L/2+lap));d=np.maximum(d,(np.abs(xx)-w_+yy-F(h)+F(g*2.2))*F(.7071));grat=np.maximum(np.maximum(np.abs(xx)-F(.0013),np.abs(yy-F(h))-F(.0014)),np.abs(zz)-F(L/2));return np.minimum(np.maximum(d,-(yy+F(h*.35))),grat)
    for i in range(4):
        p,r=fingerpunkte(i);c=V(.078,p[1][1],CZL)
        o.append(glied(p[0],p[1],.0112,.0082,(0,0,-1),.0035));o.append(glied(lerp(p[0],p[1],F(.84)),p[1],.0118,.0104,(0,0,-1),.003,.001));o.append(np.maximum(ell(q,p[1]+V(.001,0,-.0045),(.0095,.0118,.0085)),-1))
        for a,b in((p[1],p[2]),(p[2],p[3]),(p[3],p[4])): m=(a+b)/2;o.append(glied(a,b,r*.95,r*1.10,norm((m-c)*V(1,0,1)),.0036,-.0008))
        for b in(p[2],p[3]): o.append(ell(q,b+norm((b-c)*V(1,0,1))*F(r*.42),(r*.80,r*.94,r*.80)))
    R=GRL+.0125;T=[V(.022,.032,.010),V(.048,.054,CZL-.002),V(.074,.0545,CZL+R*.88),V(.097,.040,CZL+.003+R*1.0)]
    for a,b in zip(T[:-1],T[1:]): o.append(glied(a,b,.0118,.0118,norm(V(.1,1,.1))))
    o.append(ell(q,T[1]+V(0,.004,0),(.012,.0115,.012)));o.append(ell(q,T[2]+V(0,.004,0),(.0115,.011,.0115)))
    x,y,z=q.T;o.append(np.maximum(slab(np.abs(x-F(.006))-F(.0075),np.sqrt((y/F(.0385))**2+((z-F(.000))/F(.0270))**2)*F(.030)-F(.0305),.0032,.0012),-1))
    return U(*o)*F(HSL)+rost(P)
# ================= Kette mit Haken =================
GL_=WL+HLl@V(.078,0,CZL)*F(HSL);RI=GL_+V(.004,0,-.050)
@sdf('griffring','eisen','itemL',RI-.12,RI+.12,.0017)
def _(P): q=P-RI;x,y,z=q.T;zz=np.maximum(np.abs(z)-F(.022),0);return np.sqrt((np.sqrt(x**2+zz**2)-F(.056))**2+y**2)-F(.0125)+rost(P,.7)
KET0=RI-V(0,0,.078)            # Unterkante des Rings, innen
KP=.0900
def _weg():
    """Kettenweg: haengt vom Ring, setzt aussen neben dem Fuss auf und schleift im Bogen nach vorn"""
    from scipy.interpolate import CubicSpline
    x,y,z=KET0;p=np.array([(x,y,z+.012),(x,y,z-.15),(x+.002,y+.003,.38),(x+.006,y+.012,.22),(x+.014,y+.034,.105),(x+.034,y+.086,.040),(x+.078,y+.150,.026),(x+.150,y+.195,.026),(x+.235,y+.205,.026)]);d=np.r_[0,np.cumsum(ln(np.diff(p,axis=0)))];c=CubicSpline(d,p)(np.linspace(0,d[-1],900));c[:,2]=np.maximum(c[:,2],.026);return c.astype(F),np.r_[0,np.cumsum(ln(np.diff(c,axis=0)))]
WEG,WEGL=_weg()
def wp(s): return np.array([np.interp(s,WEGL,WEG[:,k]) for k in range(3)],F)
NG=9;KNOT=(0,3,6,9)            # Glieder je Kettengelenk
def glied3(i):
    m=link(.1000,.0122,i%3);s_=.0565-.0+i*KP;c=wp(s_);t=norm(wp(s_+.03)-wp(s_-.03));q=norm(np.cross(t,V(0,0,1))) if abs(t[2])<.85 else norm(V(1,.15,0)-t*(V(1,.15,0)@t));r=np.cross(t,q);w=np.radians((0 if i%2 else 90)+(5,-7,4,6,-5,9,-12,16,-10)[i]) if t[2]<-.6 else np.radians((28 if i%2 else -58));y=q*F(np.cos(w))+r*F(np.sin(w));return place(m,c,np.stack([t,y,np.cross(t,y)],-1))
for j in range(3): part(f'kette{j+1}','eisen',f'chain{j+1}')(lambda j=j:join([glied3(i) for i in range(KNOT[j],KNOT[j+1])]))
HEYE=wp(.0565+NG*KP-.020);HEYE[2]=.030;HRAD=.100;_g=norm((wp(.0565+NG*KP)-wp(.0565+NG*KP-.05))*V(1,1,0));_s=norm(np.cross(V(0,0,1),_g));_s=norm(_s*F(np.cos(np.radians(24)))+V(0,0,1)*F(np.sin(np.radians(24))));HM=np.stack([np.cross(_s,-_g),_s,-_g],-1).astype(F)      # lokal: z = Schaft aufwaerts, y = Oeffnung
HC=V(0,HRAD,-(.115+.012))
HTIP=HEYE+HM@V(0,HRAD*.5,-.125)
@sdf('haken','eisen','chain3',HEYE-.34,HEYE+.34,.0018)
def _(P):
    P=((P-HEYE)@HM).astype(F);y=P[:,1]-F(HC[1]);z=P[:,2]-F(HC[2]);x=P[:,0];a=np.degrees(np.arctan2(z,y));a=np.where(a>150,a-360,a)                 # -210 .. 150; Schaft bei -180, unten -90, Spitze oben
    r=np.sqrt(y*y+z*z);s=np.interp(a,[-182,-150,-90,-30,30,75,103],[.0135,.021,.0305,.027,.018,.0092,.0008]).astype(F);m=F(HRAD)-F(.010)*sstep(20,100,a);dr=r-m;d=np.maximum(np.maximum(np.abs(dr)-s,np.abs(x)-s*F(.80)),(np.abs(dr)+np.abs(x)*F(1.1)-s*F(1.25))*F(.70));d=np.maximum(d,np.maximum(a-F(104),F(-184)-a)*F(.0015))
    sh=smin(cap(P,(0,0,HC[2]),(0,0,-.012),.0140,.0130),d,.010);oe=np.sqrt((np.sqrt(P[:,0]**2+(P[:,2]-F(.012))**2)-F(.0235))**2+P[:,1]**2)-F(.0098);return smin(sh,oe,.006)+rost(P)
# ================= Guertel, Sargplatten, Siegel =================
@sdf('leibbinde','lumpen','hips',(-.36,-.42,1.20),(.46,.42,1.46),.0022,.01)
def _(P):
    d=near(P,TBD(P),rumpf,.14);a=np.arctan2(P[:,1],P[:,0]-F(.06));o=[];Q=np.stack([np.cos(a)*F(.35),np.sin(a)*F(.35),P[:,2]*F(1.)],-1).astype(F)
    for k,(z0,kp,ph,w,off) in enumerate(((1.395,.012,.4,.032,.012),(1.355,.030,2.2,.034,.020),(1.315,.034,-.7,.036,.026),(1.270,.022,1.2,.038,.018),(1.372,.045,-2.4,.022,.031))):
        z=P[:,2]-F(z0)-F(kp)*np.cos(a-F(ph))-F(.006)*noise(Q,7,k);t=z/F(w);fa=F(.0050)*noise(Q*V(1,1,6),7,k+9)+F(.0030)*noise(Q*V(1,1,9),13,k+20);o.append(np.sqrt(np.maximum(np.abs(z)-F(w*.72),0)**2+(np.maximum(np.abs(d-F(off)-fa+F(.006)*t*t)-F(.004),0))**2)-F(.0055))
    return np.maximum(SU(.004,*o),-(d+F(.004)))+F(.0008)*fbm(P,80,2)
BZ0=1.292
def guertelz(a): return F(BZ0)-F(.016)*np.cos(a)+F(.010)*np.sin(a*2)
@sdf('guertel','altleder','hips',(-.38,-.44,1.20),(.48,.44,1.40),.0021,.01)
def _(P):
    d=near(P,TBD(P),rumpf,.14);a=np.arctan2(P[:,1],P[:,0]-F(.06));z=P[:,2]-guertelz(a);b=slab(np.abs(z)-F(.0275)-F(.002)*noise(P,18),d-F(.044),.0065,.002);l=np.sqrt(((np.mod(a*F(14)+F(.5),1)-F(.5))*F(.024))**2+z**2)-F(.0048);l=np.where(np.abs(a-F(.55))<.42,l,9)
    na=F(.0016)*sstep(.0035,.0006,np.abs(np.abs(z)-F(.0215)))*(np.sin(a*F(190))>-.2);return np.maximum(b,-np.maximum(l,-.05))-na+F(.0014)*fbm(P,45,4)
def strahl(a,z,f=None,o0=(.06,0.)):
    """aeusserster Punkt des Rumpfs in Richtung a (Grad) auf Hoehe z und seine Aussenrichtung"""
    a=np.radians(a);D=V(np.cos(a),np.sin(a),0);t=np.linspace(0,.6,400,dtype=F);p=V(o0[0],o0[1],z)+D*t[:,None];d=(f or (lambda P:koerper(P,False,True)))(p.astype(F));i=np.nonzero(d<0)[0][-1];return p[i],D
_bp,_bd=strahl(9,1.290,rumpf);BS=_bp+_bd*F(.068)
@sdf('schnalle','eisen','hips',BS-.08,BS+.08,.0011)
def _(P):
    q=(P-BS)@basis(_bd);x,y,z=q.T;z=z+F(1.6)*x*x;r=slab(np.abs(np.maximum(np.abs(x)-F(.030),np.abs(y)-F(.036)))-F(.0068),z,.0065,.0025);return U(r,box(np.stack([x,y,z],-1),(-.010,0,.006),(.030,.0055,.0045),.003),box(np.stack([x,y,z],-1),(.062,0,.004),(.009,.034,.0055),.003))+rost(P,.7)
SGV=coffin(.182,.312,.60,.56,.32)
PLT=[(-34,1.165,-4),(-76,1.165,7),(-130,1.135,4),(36,1.155,6),(78,1.160,-6),(131,1.125,-4)]
def huefte(a,z,da=.385,db=.415):
    a=np.radians(a);return V(.055+da*np.cos(a),db*np.sin(a),z),norm(V(np.cos(a)/da,np.sin(a)/db,0))
def _plo(i): a,z,nk=PLT[i];c,D=huefte(a,z);return c,basis(norm(D+V(0,0,.17)))@rot(0,0,nk)
PLO=[_plo(i) for i in range(6)]
def platten(P,j):
    r=None
    for i,(c,R) in enumerate(PLO):
        q=((P-c)@R).astype(F);m=ln(q)<.26
        def fn(q):
            x,y,n=q.T;d2=poly(x,y,SGV)+F(.0012)*np.maximum(fbm(q,34,3,i),-.1)*2
            if j==0: return np.maximum(slab(d2+F(.006),n+F(.006),.0150,.003),-(np.maximum(np.maximum(d2+F(.024),-n-F(.0)),-.05)))+rost(q+F(i),1.4)+F(.0012)*np.maximum(noise(q,22,i),0)
            k=slab(np.abs(d2+F(.0105))-F(.0105),n-F(.002),.0190,.0050);la=np.maximum(box(q,(0,.172,.0),(.026,.040,.007),.002),-9);return U(k,la,np.sqrt(x**2+(y-F(.182))**2+(n-F(.008))**2)-F(.0075))+rost(q+F(i),1.1)
        d=wo(q,m,fn);r=d if r is None else np.minimum(r,d)
    return r
_lo,_hi=np.min([c for c,_ in PLO],0)-.25,np.max([c for c,_ in PLO],0)+.25
sdf('sargplatten','eisen','hips',_lo,_hi,.0018,.012)(lambda P:platten(P,0))
sdf('plattenrand','eisen','hips',_lo,_hi,.0015,.012)(lambda P:platten(P,1))
# ================= Stoff =================
def koll(arms=True,h=.018): return baked(lambda P:koerper(P,arms,True),(-.62,-1.0,-.02),(.75,1.0,2.36),h)
def fransen(nu,nv,seed,lim,zack=9,tief=.20,holes=.55,hs=.35):
    """zerfetzter Saum: lim(u) = Laenge 0..1; breite Zungen, die in schmale, eiszapfenartige Faeden auslaufen, einzelne Loecher"""
    U_,T=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');z=lambda k,f,s:noise(np.stack([U_*k,T*0,T*0],-1).astype(F),f,s)
    ph=lambda n,s_:np.abs(((U_*n+F(.8)*z(n,.7,s_))%1)-.5)*2
    b=tief*((F(.55)+F(.45)*z(zack,.7,seed+3))*ph(zack,seed)**1.2*.75+(F(.6)+F(.4)*z(zack*3,.8,seed+6))*ph(zack*3.1,seed+8)**1.1*.42+ph(zack*8.3,seed+9)**1.2*.17);m=T<lim-b
    q=np.stack([U_*zack*1.1,T*5,T*0],-1).astype(F);return m&~((fbm(q,.9,3,seed+4)>holes)&(T>hs))
def filz(Z,amp=.0030,seed=0,ff=1.,zz=.62):
    """grobe, verfilzte Oberflaeche: Straehnen laufen mit dem Tuch abwaerts"""
    n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));lu=float(ln(np.diff(Z,axis=0)).sum(0).mean());lv=float(ln(np.diff(Z,axis=1)).sum(1).mean());U_,T=np.meshgrid(np.linspace(0,lu,Z.shape[0]),np.linspace(0,lv,Z.shape[1]),indexing='ij')
    w=F(.030)*noise(Z,8*ff,seed)+F(.010)*noise(Z,24*ff,seed+1);p=lambda a,b:np.stack([(U_+w)*a*ff,(T+w*.5)*b*ff,0*T+seed],-1).astype(F)
    return Z+n*(F(amp)*(1-2*np.abs(noise(p(60,15),1.,seed+3)))+F(amp*.55)*(1-2*np.abs(noise(p(125,34),1.,seed+4)))+F(amp*.45)*fbm(Z,16,2,seed+5))[...,None]
def fein_(Y,k): return upgrid(Y,3)
def lin(u,x,y): return np.interp(u,x,y).astype(F)
def mantel(o,seed,phi,LL,LR_,RR,nu,nv,zack,tief,holes,falt,amp,slo,offen=11.,saum=.30):
    u,t=g2(nu,nv);g=lerp(offen,360-offen,u);a=np.radians(g);w=np.where(g>180,360-g,g);L=np.where(g>180,lin(w,phi,LR_),lin(w,phi,LL));R1=lin(w,phi,RR);s=L*t
    c=kring(a,.93,-.030);rd=np.stack([np.cos(a),np.sin(a),0*a],-1);k=np.stack([np.cos(a)*1.5,np.sin(a)*1.5,0*a+seed],-1).astype(F)
    out=R1*(1-np.exp(-s/R1));down=s-out;sl=lin(w,(0,60,120,180),slo);wv=np.sin(a*falt+2.2*noise(k,1.4,seed))*(1+.5*noise(k,2.,seed+1))*amp*sstep(.04,.45,s)
    X=c+rd*(out+wv+o*sstep(0,.08,s))[...,None]+V(0,0,1)*(-down+sl*out)[...,None]+V(0,0,1)*(o*sstep(.0,.08,s))[...,None]
    Y=drape(X.astype(F),(t<.02).astype(F),lambda P:KOLL()(P)-F(o),steps=190,iters=10,seed=seed,bendk=.14,damp=.975,fric=.55);Z=fein_(Y,6)
    U_,T=np.meshgrid(np.linspace(0,1,Z.shape[0]),np.linspace(0,1,Z.shape[1]),indexing='ij');q1=np.stack([U_*6+.6*T,T*2.6,0*T+seed],-1).astype(F);q2=np.stack([U_*14,T*1.1,0*T+seed],-1).astype(F);n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));n=n*np.sign((n*(Z-V(0,0,1.75))).sum(-1).mean())
    hg=lambda k,s_:F(1)-np.minimum(np.abs(noise(k,1.,s_))*F(3.2),1)          # schmale Grate, breite tiefe Taeler
    w_=F(.16)*noise(q1*V(1.2,1.6,1),1.,seed+33);qa=np.stack([(U_+w_*F(.12))*11,T*.9,0*T+seed],-1).astype(F);qb=np.stack([(U_+w_*F(.10))*25,T*1.5,0*T+seed+5],-1).astype(F);qc=np.stack([U_*7+T*2.2,T*5.5-U_*3,0*T+seed+9],-1).astype(F)
    fold=(F(.034)*hg(qa,seed+30)**F(1.2)+F(.020)*hg(qb,seed+31)+F(.004)*hg(qc,seed+32)*(1-F(.5)*T)-F(.006))*sstep(.04,.20,T);Z=Z+n*np.maximum(fold,F(-.005))[...,None]          # tiefe Laengsfalten, quer zerknittert; nie in den Koerper hinein
    k1=np.stack([np.linspace(0,9,Z.shape[0]),0*np.linspace(0,1,Z.shape[0]),0*np.linspace(0,1,Z.shape[0])],-1).astype(F);lim=(1-F(saum)*np.clip(F(.5)+F(1.1)*noise(k1,1.,seed+40)+F(.5)*noise(k1,2.7,seed+41),0,1))[:,None]
    return Z,fransen(Z.shape[0],Z.shape[1],seed,lim,zack,tief,holes)
_K=None
def KOLL():
    global _K
    if _K is None: _K=koll()
    return _K
@part('mantel_unten','purpur','chest')
def _():
    Z,m=mantel(.034,3,(0,24,36,50,62,78,92,108,130,180),(.18,.18,.22,.33,.44,.48,.45,.66,1.05,1.42),(.18,.18,.25,.46,.62,.74,.82,.92,1.10,1.42),(.10,.11,.13,.22,.32,.42,.47,.47,.47,.44),200,66,22,.36,.66,11,.060,(-.75,-.35,-.10,-.16),22.);return sheet(filz(Z,.0050,3),m,.0055)
@part('mantel_mitte','purpur','chest')
def _():
    Z,m=mantel(.062,23,(0,24,36,50,62,78,92,108,130,180),(.15,.15,.20,.29,.38,.42,.39,.55,.88,1.24),(.15,.15,.22,.38,.52,.62,.66,.74,.92,1.24),(.10,.11,.14,.23,.34,.44,.49,.49,.49,.46),190,60,25,.40,.62,12,.066,(-.72,-.34,-.08,-.13),25.,.42);return sheet(filz(Z,.0050,23),m,.0055)
@part('mantel_oben','purpur','chest')
def _():
    Z,m=mantel(.092,11,(0,24,36,50,62,78,92,108,130,180),(.13,.13,.16,.22,.28,.30,.28,.36,.54,.78),(.13,.13,.18,.27,.35,.40,.43,.48,.58,.78),(.11,.12,.15,.24,.36,.46,.52,.52,.52,.49),190,56,23,.42,.66,11,.070,(-.70,-.33,-.05,-.08),24.,.38);return sheet(filz(Z,.0050,12),m,.0055)
def ruecken(seed,off,breit,L,lims,zack,tief,holes,falt):
    nu,nv=130,120;u,t=g2(nu,nv);v=u*2-1;z=1.92-L*t;zz=np.linspace(1.92,1.0,24);ys=v[:,0]*breit;xs=np.zeros(nu)
    for i,y in enumerate(ys):                                         # hinterste Stelle des Rueckens je Spalte
        X=np.linspace(-.75,0,300,dtype=F);p=np.stack(np.meshgrid(X,F(y),zz,indexing='ij'),-1).reshape(-1,3).astype(F);d=KOLL()(p).reshape(300,-1);m=(d<.016).any(0);xs[i]=X[np.argmax(d<.016,0)][m].min() if m.any() else -.2
    xs=np.convolve(np.pad(xs,8,mode='edge'),np.ones(17)/17,'valid')[:,None];k=np.stack([v*2.,t*.5,0*t+seed],-1).astype(F);fa=1.7*noise(k,1.9,seed)+1.3*noise(k*V(1,1.4,1),3.6,seed+1)
    x=xs-off-(.012+.070*sstep(.06,.6,t))*(fa+1.2)*.60;y=v*(breit+.13*sstep(0,.35,t)-.07*t)+.030*noise(k*V(.5,2.5,1),2.2,seed+4);X=np.stack([x+0*t,y,z],-1).astype(F)
    Y=drape(X,(t<.02).astype(F),lambda P:KOLL()(P)-F(.012+off*.7),steps=150,iters=12,seed=seed,bendk=.10,damp=.97);Z=fein_(Y,8);n=Z.shape[0]
    U_,T=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,Z.shape[1]),indexing='ij');N=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));N=N*np.sign(-N[...,0].mean());w_=noise(np.stack([U_*3,T*3,0*T+seed],-1).astype(F),1.,seed+8)
    g=lambda a,b,s_:F(1)-np.minimum(np.abs(noise(np.stack([(U_+F(.035)*w_)*a,T*b,0*T+seed],-1).astype(F),1.,s_))*F(3.),1)
    Z=Z+N*((F(falt)*g(8,1.3,seed+9)+F(falt*.45)*g(19,2.4,seed+10)+F(falt*.35)*g(7,8,seed+11))*sstep(.03,.2,T))[...,None]
    lim=lin(np.linspace(-1,1,n),np.linspace(-1,1,len(lims)),lims)[:,None];return sheet(filz(Z,.0048,seed),fransen(n,Z.shape[1],seed,lim,zack,tief,holes),.0055)
@part('umhang','purpur','capeA')
def _(): return ruecken(6,.004,.36,1.80,(.44,.62,.50,.74,.60,.86,.78,.96,.84,.93,.66,.80,.55,.68,.42),11,.30,.46,.045)
@part('umhang_oben','purpur','capeA')
def _(): return ruecken(31,.050,.33,1.50,(.40,.52,.44,.70,.55,.62,.86,.66,.74,.50,.78,.60,.46,.56,.38),13,.34,.44,.045)
def rockflaeche(a0,a1,n,o,falt,amp,L,seed,z0=1.300,weit=.110,steps=170):
    u,t=g2(n,72);g=lerp(a0,a1,u);a=np.radians(g);r0=np.array([ln((strahl(float(x),1.27)[0]-V(.06,0,1.27))) for x in g[:,0]],F)[:,None];r0=np.maximum(r0,1/np.sqrt((np.cos(a)/.315)**2+(np.sin(a)/.345)**2));rr=np.array([ln((strahl(float(x),1.27,rumpf)[0]-V(.06,0,1.27))) for x in g[:,0]],F)[:,None]+F(.014);k=np.stack([np.cos(a)*2,np.sin(a)*2,t*.5+seed],-1).astype(F);r=lerp(rr,np.maximum(r0+o,rr)+weit*t,sstep(0,.22,t))+(amp*1.2*sstep(.03,.5,t))*(np.sin(a*falt+seed+1.6*noise(k,1.2,seed))+.8*noise(k,2.6,seed+1))
    X=np.stack([.06+r*np.cos(a),r*np.sin(a),z0-L*t],-1).astype(F);return fein_(drape(X,(t<.02).astype(F),lambda P:KOLL()(P)-F(.012),steps=steps,seed=seed,iters=11,bendk=.14,damp=.975),6)
def rockteil(a0,a1,n,o,falt,amp,seed,grad,laenge,zack,tief,holes):
    Z=rockflaeche(a0,a1,n,o,falt,amp,.86,seed);uu=np.linspace(a0,a1,Z.shape[0]);lim=(lin(uu,grad,laenge)/.86)[:,None];return sheet(filz(Z,.0016,seed,1.2,.9),fransen(Z.shape[0],Z.shape[1],seed,lim,zack,tief,holes,.3),.0045)
@part('rock_vorn','lumpen','skirtF')
def _(): return rockteil(-100,100,150,.012,5,.012,8,(-100,-74,-62,-54,-33,-26,-16,0,10,24,38,50,62,75,100),(.42,.34,.26,.15,.13,.52,.70,.80,.86,.80,.80,.74,.62,.50,.50),9,.24,.56)
@part('rock_hinten','lumpen','skirtB')
def _(): return rockteil(92,268,130,.012,7,.026,9,(92,130,180,230,268),(.52,.50,.54,.50,.43),13,.20,.62)
@part('rock_unter','lumpen','skirtF')
def _(): return rockteil(-18,62,80,.030,11,.020,14,(-18,-10,4,20,40,62),(.42,.60,.74,.68,.58,.40),7,.20,.60)
# ---------- Siegel mit Wachstropfen, an Schnueren vom Guertel ----------
def stoffx(y,z):
    """vorderste Stoffflaeche bei y,z (gemessen am gerechneten Rock)"""
    global _S
    if _S is None: _S=np.concatenate([rockflaeche(-100,100,150,.012,5,.012,.86,8).reshape(-1,3),rockflaeche(-18,62,80,.030,11,.020,.86,14).reshape(-1,3)])
    k=(np.abs(_S[:,1]-y)<.022)&(np.abs(_S[:,2]-z)<.022)&(_S[:,0]>.0);return float(_S[k,0].max()) if k.any() else float(strahl(np.degrees(np.arctan2(y,.3)),z)[0][0])
_S=None
SIG=[(-.050,1.060,.043,.200),(.195,.985,.045,.215)]
def siegelfr(i):
    y,z,r,L=SIG[i];o,u=stoffx(y,z+.05),stoffx(y,z-.12);n=norm(V(1,.35*y/.2,float(np.clip((u-o)/.17,-.25,.25))));return V(max((o*.7+u*.3),stoffx(y,z))+.012,y,z),basis(n),r,L
@part('siegel','siegel','skirtF')
def _():
    out=[]
    for i in range(2):
        c,R,r,L=siegelfr(i)
        def fn(q,r=r,i=i):
            x,y,z=q.T;a=np.arctan2(y,x);rr=np.sqrt(x*x+y*y);w=F(r)*(1+F(.022)*np.sin(a*3+i)+F(.014)*np.sin(a*5+2*i));d=slab(rr-w,z,.0062,.002)-F(.0022);d=smax(d,-slab(rr-F(r*.76),z-F(.0105),.0052),.002);sp=np.abs(np.mod(rr/F(r*.235)-a/F(2*np.pi),1)-F(.5))*F(r*.235);return smin(d,np.maximum(np.maximum(sp-F(.0024),rr-F(r*.70)),np.abs(z-F(.0045))-F(.0042)),.0015)+F(.0008)*fbm(q,50,3,i)
        out.append(place(mesh(fn,(-.055,-.055,-.012),(.055,.055,.014),.0013*DT()),c,R))
    return join(out)
@part('siegelwachs','wax','skirtF')
def _():
    out=[];g=np.random.default_rng(5)
    for i in range(2):
        c,R,r,L=siegelfr(i);xs=np.linspace(-r*.80,r*.80,6);ls=np.array([.45,.32,.66,1.0,.52,.60] if i==0 else [.55,.38,.72,1.0,.46,.62])*L;ls=ls*g.uniform(.92,1.08,6)
        def fn(q,r=r,xs=xs,ls=ls):
            d=box(q,(0,-r*.95,-.004),(r*.80,.012,.0048),.003)
            for x,l in zip(xs,ls): d=smin(d,tube(q,[(x,-r*.8,-.003),(x*.98,-r-l*.55,-.002),(x*.97,-r-l,-.001)],[.0066,.0054,.0036],.002),.0030);d=smin(d,ell(q,(x*.97,-r-l,-.001),(.0050,.0085,.0050)),.003)
            return d+F(.0012)*noise(q,40,3)
        out.append(place(mesh(fn,(-.055,-r-L*1.12,-.018),(.055,-r*.3,.012),.0014*DT()),c,R))
    return join(out)
@part('siegelschnur','altleder','skirtF')
def _():
    out=[]
    for i in range(2):
        c,R,r,L=siegelfr(i);n=R[:,2]
        for s in(-1,1):
            top=1.285;p=[]
            for t in np.linspace(0,1,26): z=lerp(top,c[2]+r*.9,t);y=c[1]+s*lerp(.022,.008,t);x=lerp(strahl(np.degrees(np.arctan2(c[1],.36)),1.27)[0][0]+.052,c[0]+.002,sstep(0,.35,t));x=max(x,stoffx(y,min(z,1.24))+.010) if t>.15 else x;p.append((x,y,z))
            p=np.array(p);p[:,0]=np.convolve(np.pad(p[:,0],2,mode='edge'),np.ones(5)/5,'valid');q=resample(p,.0035);k=np.arange(len(q))*.55
            for ph in(0,np.pi): out.append(nach_aussen(sweep(q+np.stack([np.sin(k+ph)*.0045,np.cos(k+ph)*.0045,0*k],-1),.0052,8)))
        out.append(place(mesh(lambda q:ell(q,(0,0,0),(.013,.012,.011))+F(.0012)*noise(q,120,2),(-.018,)*3,(.018,)*3,.0014*DT()),c+R@V(0,r*1.06,.002)))
    return join(out)
# ================= Fussschellen =================
def schelle(s):
    A=lerp(KNE[1],ANK[1],F(.80));A=V(-.028,float(A[1])+.004,.272);return A*V(1,s,1),norm(V(-.05,s*.06,1))
SRX,SRY=.138,.124
def schellemass(s):
    """Halbachsen so, dass der Ring die Wade gerade umschliesst"""
    c,n=schelle(s);a=np.linspace(0,2*np.pi,48,endpoint=False);D=np.stack([np.cos(a),np.sin(a),0*a],-1).astype(F);r=0;m=np.zeros(48)
    for z in(-.035,0,.035):
        t=np.linspace(.03,.22,120,dtype=F);p=(c+V(0,0,z))+D[:,None]*t[None,:,None];d=koerper(p.reshape(-1,3).astype(F),False,True).reshape(48,-1);m=np.maximum(m,t[np.argmax(d>0,1)])
    P_=D[:,:2]*m[:,None];lo,hi=P_.min(0),P_.max(0);return c+V(*(lo+hi)/2,0),n,(hi-lo)/2+.012
SM={s:schellemass(s) for s in(1,-1)}
def schellenq(P,s): c,n,r=SM[s];return ((P-c)@basis(n,(0,1,0))).astype(F),r
def osen(s):
    """Oesen: aussen und innen hinten; Richtung in der Ringebene"""
    c,n,r=SM[s];R=basis(n,(0,1,0));o=[]
    for w in((V(-.10,s*1.,0)),(V(-.62,-s*.80,0))): d=norm(w@R*V(1,1,0));e=F(1/np.sqrt((d[0]/(r[0]+.016))**2+(d[1]/(r[1]+.016))**2));o.append((c+R@(d*(e+F(.006))+V(0,0,-.012)),R@d))
    return o
for s,k in((1,'L'),(-1,'R')):
    c=SM[s][0]
    @sdf('schelle'+k,'eisen','shin'+k,c-V(.20,.20,.09),c+V(.20,.20,.09),.0015)
    def _(P,s=s):
        q,r=schellenq(P,s);m=float(min(r));k_=np.sqrt((q[:,0]/F(r[0]+.008))**2+(q[:,1]/F(r[1]+.008))**2);d=(k_-1)*F(m+.008);z=q[:,2];o=[slab(np.abs(z)-F(.043),d,.0085,.003),slab(np.abs(np.abs(z)-F(.037))-F(.0062),d-F(.004),.0085,.003)]
        a=np.arctan2(q[:,1],q[:,0]);t=np.mod(a*F(8/(2*np.pi))+F(.25),1)-F(.5);o.append(np.sqrt((t*F(m*2*np.pi/8))**2+z**2+(d-F(.008))**2)-F(.0085))
        for p,D in osen(s): o.append(np.sqrt((np.sqrt(((P-p)@D-F(.006))**2+((P-p)@V(0,0,1))**2)-F(.0145))**2+((P-p)@norm(np.cross(D,(0,0,1))))**2)-F(.0060))
        return U(*o)+rost(P,1.1)
    @part('schellenketten'+k,'eisen','shin'+k)
    def _(s=s):
        out=[]
        for j,(p,D) in enumerate(osen(s)):
            p=p+D*F(.018)-V(0,0,.010);D=norm(D*V(1,1,0));l=(.130,.095)[j];e=p+D*F(l);e[2]=.016;t=np.linspace(0,1,40)[:,None];w=(1-t)**2*p+2*t*(1-t)*(p*V(1,1,0)+D*F(l*.22)+V(0,0,.030))+t*t*e;w[:,2]=np.maximum(w[:,2],.0155);out.append(kette(w,.0480,.0068,3*j+s+2))
        return join(out)
def parts(only=None): return [p for p in fig.build(only=only) if len(p[3][1])]
_b=dict(target=(0,0,1.429),span=941/287,el=1,lens=140)
CLOSE={'blattv':dict(_b,az=0),'blatts':dict(_b,az=90),'blatth':dict(_b,az=180),'kopf':dict(target=(.35,0,2.08),span=.72,az=-14,el=2),'hand':dict(target=(.18,.60,1.0),span=1.0,az=52,el=6),'guertel':dict(target=(.2,0,1.12),span=1.0,az=-8,el=4),'axt':dict(target=(.45,-.55,2.30),span=1.35,az=-12,el=8),'axth':dict(target=(.3,-.45,2.2),span=1.4,az=150,el=10),'schulter':dict(target=(0,0,1.85),span=1.5,az=120,el=22),'rumpf':dict(target=(.05,0,1.65),span=1.5,az=-15,el=4),'bein':dict(target=(0,0,.5),span=1.2,az=-20,el=6)}
JOINTS={'root':(None,(0,0,0)),'hips':('root',(-.04,0,1.22)),'spine':('hips',(-.05,0,1.38)),'chest':('spine',(-.03,0,1.60)),'neck':('chest',(.10,0,1.98)),'head':('neck',(.255,0,2.10)),
 'jaw':('head',_f3(kw(-.3,0,-1))),'capeA':('chest',(-.20,0,1.96)),'capeB':('capeA',(-.32,0,1.45)),'skirtF':('hips',(.22,0,1.22)),'skirtB':('hips',(-.24,0,1.22)),
 'armL':('chest',_f3(SHO[1])),'foreL':('armL',_f3(ELB[1])),'handL':('foreL',_f3(WRI[1])),'itemL':('handL',_f3(RI)),
 'armR':('chest',_f3(SHO[-1])),'foreR':('armR',_f3(ELB[-1])),'handR':('foreR',_f3(WRI[-1])),'itemR':('handR',_f3(GO)),
 'chain1':('itemL',_f3(KET0)),'chain2':('chain1',_f3(wp(KNOT[1]*KP+.012))),'chain3':('chain2',_f3(wp(KNOT[2]*KP+.012)))}
for _s,_k in((1,'L'),(-1,'R')):
    _m=V(1,_s,1);_z=V(ANK[1][0]+FOX,ANK[1][1],0)+rot(0,0,FTA)@V(.108*FS,0,.012)
    JOINTS.update({'thigh'+_k:('hips',_f3(HIPJ[1]*_m)),'shin'+_k:('thigh'+_k,_f3(KNE[1]*_m)),'foot'+_k:('shin'+_k,_f3(ANK[1]*_m)),'toes'+_k:('foot'+_k,_f3(_z*_m))})
