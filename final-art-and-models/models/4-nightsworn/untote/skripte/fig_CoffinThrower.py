"""UN_CoffinThrower, Sargschleuder: zwei riesige tote Sargtraeger tragen eine Bahre mit Knochenwurfarm, genau nach blatt/CoffinThrower.png (sargschleuder-c) gemessen.
Massstab 138 Bildpunkte je Meter (Laenge der Seitenansicht 621 Punkte = 4,5 m), Boden y=750, Seite Mitte x=665 (nach links = +X), vorn Mitte x=158, hinten x=1153. Keine Raeder.
Bewusste Abweichungen: Sarg am Wurfarm als klarer sechseckiger Sarg mit Deckel, Bahrtuch hinten lang wie in der Seitenansicht, Wunden sparsam und tief.
Skelett laeuft auf vier Beinen: vorderer Traeger armL/foreL/handL (Schenkel/Schienbein/Fuss) und R, hinterer thighL/shinL/footL und R."""
from untot import *
import sdfkit,os
import fig_GraveGuard as GG
H=3.95;FORMAT=(1350,1200)
BZ=-.10                                                              # Traeger tiefer in den Knien
ZL=-.23                                                              # ganze Bahre tiefer (eigene Koordinaten der Bahre, am Ende verschoben)
fig=Fig('CoffinThrower');part=fig.part
FD=1.47*sdfkit.DETAIL**.15     # gedaempft: DETAIL=1.8 rund 6,7 Mio., DETAIL=1 rund 8 Mio. Dreiecke
def sdf(n,m,b,lo,hi,h,slack=0.): return fig.sdf(n,m,b,lo,hi,h*FD/sdfkit.DETAIL,slack)
MATS={**{k:GG.MATS[k] for k in('purpur','altknochen','altleder','grabtuch')},
 'haut':dict(a='#A1958A',b='#75685F',stain=.22,rough=.55,metal=0,f=5,bump=1.4,bf=110,edge='#C2B6A9',ew=.35,dirt='#2A1E1B',dw=.9,sss=.05),
 'fleisch':dict(a='#5F2E27',b='#351613',rough=.36,metal=0,f=12,bump=1.,bf=90,edge='#8C5145',ew=.4,dirt='#1C0908',dw=.9,sss=.05),
 'nail':dict(a='#7E7262',b='#53483B',rough=.42,metal=0,f=30,bump=.2,bf=200,edge='#A89B84',ew=.4,dirt='#1A1410',dw=.8),
 'eisen':dict(a='#55514E',b='#302D2C',rough=.5,metal=.7,f=7,bump=1.4,bf=45,edge='#A89C8B',ew=.95,dirt='#100D0B',dw=.92,rust=.4),
 'platte':dict(a='#4A4847',b='#2A2929',rough=.56,metal=.55,f=5,bump=2.2,bf=34,edge='#918A80',ew=.85,dirt='#0E0C0B',dw=.92,rust=.2),
 'holz':dict(a='#4B4039',b='#241E1B',rough=.76,metal=0,f=6,bump=2.,bf=50,edge='#94836E',ew=.7,dirt='#0C0907',dw=.95),
 'riese':dict(a='#AD9B7C',b='#6E5B41',rough=.6,metal=0,f=5,bump=2.,bf=50,edge='#DDD0B4',ew=.45,dirt='#2A2015',dw=.95,sss=.04),
 'seil':dict(a='#7E6849',b='#4F3F2A',rough=.9,metal=0,f=9,bump=.8,bf=160,edge='#AB9470',ew=.45,dirt='#1C150D',dw=.95),
 'feuer0':dict(emit='#F0DDB0',es=1.9),'feuer1':dict(emit='#E2D3B0',es=1.55),'feuer2':dict(emit='#D3C6A6',es=1.2)}
# ---------- Hilfen (mus bis foot aus fig_GraveGhoul, Seil und Balken aus der alten Schleuder) ----------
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
def filt(m,ok): v,f=m;f=f[ok(v[f].mean(1))];u=np.unique(f);mp=np.zeros(len(v),int);mp[u]=np.arange(len(u));return v[u],mp[f].astype(np.int32)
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
def grain(q,ax,amp=.0022,f=16,seed=0):
    s=[1,1,1];s[ax]=.05;k=q*V(*s);n=fbm(k,f,3,seed);m=fbm(k,f*2.9,2,seed+4);c=np.maximum(F(.07)-np.abs(noise(k,f*1.3,seed+9)),0)*F(14)*sstep(.0,.35,noise(q,2.2,seed+11));return F(amp*1.1)*n+F(amp*1.0)*m+F(amp*2.0)*c
def beam(P,a,b,w,h,up=(0,0,1),ch=.012,seed=0,amp=.0022):
    a,b=V(*a),V(*b);L=np.linalg.norm(b-a);R=basis(b-a,up);q=(P-(a+b)/2)@R;w_=F(.004)*noise(q,5,seed);dx=np.abs(q[:,0])-F(w)+w_;dy=np.abs(q[:,1])-F(h)+w_;d=np.maximum(np.maximum(dx,dy),(dx+dy+F(ch))*F(.7071))
    return slab(d,q[:,2],L/2,.008)+grain(q,2,amp,18,seed)
def rope(pts,r,seed=0,turn=None):
    """Dreischlaegiges Seil"""
    p=resample(pts,r*.42*DETAIL**.5);n=len(p);T=norm(np.gradient(p,axis=0));u=norm(np.cross(T[0],(.31,.2,.93)));Us=[]
    for t in T: u=norm(u-t*(u@t));Us.append(u)
    Us=np.array(Us);Vs=np.cross(T,Us);s=np.r_[0,np.cumsum(ln(np.diff(p,axis=0)))];w=s/(r*(turn or 6.2))*2*np.pi;r1=r*(1+.05*noise(p,30,seed))
    return join([sweep(p+(np.cos(w+k*2.0944)*r1*.50)[:,None]*Us+(np.sin(w+k*2.0944)*r1*.50)[:,None]*Vs,r1*.56*np.r_[.05,np.ones(n-2),.05],max(6,int(11/DETAIL**.5))) for k in range(3)])
def coil(c,ax,R,L,n,r,seed=0,k0=0.):
    """Seilwickel um eine Achse"""
    c=V(*c);z=norm(V(*ax));x=norm(np.cross(z,(.0,.1,1) if abs(z[2])<.9 else (1,0,0)));y=np.cross(z,x);t=np.linspace(0,1,int(n*26));a=t*n*2*np.pi+k0
    return rope(c+z*((t-.5)*L)[:,None]+(np.cos(a)*R)[:,None]*x+(np.sin(a)*R)[:,None]*y,r,seed)

# ================= TRAEGER =================
class Traeger: pass
VO,HI=Traeger(),Traeger();DX=-2.30
VO.dx=0.;VO.HJ={1:V(1.00,.30,1.34+BZ),-1:V(.92,-.30,1.34+BZ)};VO.KN={1:V(1.54,.38,.89),-1:V(.93,-.38,.755)};VO.AN={1:V(1.43,.40,.24),-1:V(.38,-.41,.24)};VO.FT={1:9.,-1:-12.}
VO.SH={1:V(1.32,.47,2.13+BZ),-1:V(1.32,-.47,2.13+BZ)};VO.EL={1:V(1.815,.745,1.62),-1:V(1.80,-.745,1.62)};VO.WR={1:V(2.255,.555,2.37+ZL),-1:V(2.255,-.555,2.37+ZL)}
VO.HO=V(1.965,0,2.085);VO.seed=0
HI.dx=DX;HI.HJ={1:V(1.00,.30,1.34+BZ),-1:V(.92,-.30,1.34+BZ)};HI.KN={1:V(1.50,.40,.905),-1:V(.87,-.37,.745)};HI.AN={1:V(1.44,.40,.24),-1:V(.33,-.42,.24)};HI.FT={1:12.,-1:-8.}
HI.SH={1:V(1.29,.47,2.13+BZ),-1:V(1.29,-.47,2.13+BZ)};HI.EL={1:V(1.67,.84,1.60),-1:V(1.63,-.84,1.61)};HI.WR={1:V(1.89,.825,2.37+ZL),-1:V(1.83,-.825,2.37+ZL)}
HI.HO=V(1.95,.03,2.10);HI.seed=5
for B_ in(VO,HI):
    s=V(B_.dx,0,0)
    for k in('HJ','KN','AN','SH','EL','WR'): d_=getattr(B_,k);setattr(B_,k,{a:d_[a]+s for a in d_})
    B_.HO=B_.HO+s
HSC=3.2;GR=.0215                                                     # Handgroesse, Griffhalbmesser in Handeinheiten
VO.HF={s:hand_frame((0,0,1),(0,-s,0),(-1,0,0)) for s in(1,-1)}
HI.HF={s:hand_frame((0,0,1),(1,0,0),(0,-s,0)) for s in(1,-1)}
FS=2.70;FB=1.22
KSK=.0202                                                            # Schaedel-cm in m
VO.HR=rot(0,7,0);HI.HR=rot(3,14,-3)
# ---------- Rumpf: vornuebergebeugt, Last auf dem Nacken ----------
def rumpf(P,B):
    p=P-V(B.dx,0,BZ);q=p.copy();q[:,1]=np.abs(q[:,1]);R=rot(0,24,0)
    d=ell(p,(.96,0,1.42),(.34,.43,.27));d=smin(d,ell(p,(1.09,0,1.70),(.305,.415,.27),R),.16)                    # Becken, Bauch
    d=smin(d,ell(p,(1.20,0,2.00),(.355,.485,.37),R),.14);d=smin(d,ell(p,(1.17,0,2.25),(.36,.47,.225),rot(0,8,0)),.12)   # Brustkorb, Buckel
    d=smin(d,mus(q,V(1.02,.06,2.40),V(.72,.09,1.52),.085,.05,.045,bow=(-.05,0,0)),.05)                         # Rueckenstrecker
    d=smin(d,mus(q,V(1.24,.44,2.10),V(.80,.20,1.56),.125,.07,.03,bow=(-.03,.12,.03),peak=.38),.045)             # breiter Rueckenmuskel
    d=smin(d,ell(q,(.98,.25,2.20),(.12,.19,.21),rot(0,-24,18)),.05);d=smin(d,mus(q,V(1.05,.08,2.44),V(1.34,.46,2.30),.09,.05,.05),.06)   # Schulterblatt, Kapuzenmuskel
    d=smin(d,mus(q,V(1.36,.10,2.02),V(1.38,.46,2.10),.115,.07,.05,bow=(.10,0,-.03)),.05)                        # Brustmuskel
    for k in range(5): z=1.98-k*.085;d=smin(d,mus(q,V(1.44-.05*k,.32+.012*k,z-.05),V(1.12-.04*k,.455-.012*k,z+.02),.042,.02,.018,bow=(.01,.03,0)),.022)   # Saegemuskel, Rippen
    d=smin(d,mus(q,V(1.02,.40,1.74),V(1.16,.36,1.47),.085,.04,.05,bow=(.02,.05,0)),.05)                          # schraege Bauchmuskeln
    for k in range(4): d=smin(d,ell(q,(1.415-.052*k,.095,1.86-.105*k),(.075,.088,.056),R),.032)                 # Bauch in Feldern
    rinne=np.exp(-(q[:,1]/F(.028))**2)*(p[:,0]<1.0)*sstep(2.45,2.3,p[:,2]);d=d+F(.028)*rinne
    z=(p-V(1.05,0,2.4))@V(.33,0,.944);w=np.abs(np.cos(z*F(np.pi/.082)))**F(3);d=d-F(.014)*w*np.exp(-(q[:,1]/F(.026))**2)*(p[:,0]<1.0)          # Dornfortsaetze
    return d
def hals(P,B):
    a=V(1.36+B.dx,0,2.22+BZ);b=B.HO+B.HR@V(-4.5,0,-2.0)*F(KSK);q=P-V(0,B.HO[1]*0,0)
    d=mus(P,a,b,.125,.19,.115)
    for s in(-1,1): d=smin(d,mus(P,a+V(.0,s*.13,.04),b+V(-.0,s*.07,.03),.055,.05,.035),.04);d=smin(d,mus(P,a+V(.16,s*.05,-.14),B.HO+B.HR@V(-.6,s*6.2,-3.2)*F(KSK),.036,.03,.024),.035)
    return d
def rahmen(S,E,W,sd):
    ax=norm(E-S);a2=norm(W-E);f=norm(a2-ax*(a2@ax));l=np.cross(ax,f);return ax,a2,f,(l if l[1]*sd>0 else -l)
def arm(P,B,sd):
    S,E,W=B.SH[sd],B.EL[sd],B.WR[sd];ax,a2,f,l=rahmen(S,E,W,sd);f2=norm(-ax-a2*(-ax@a2));L1,L2=ln(E-S),ln(W-E);G=B.HF[sd];pal,thu=G[:,2],G[:,1]
    A=lambda t,u=0.,v=0.:S+ax*F(t*L1)+f*F(u)+l*F(v)
    up=norm(V(0,0,1)-ax*ax[2])
    d=mus(P,S,E,.112,.13,.088,peak=.4);d=smin(d,mus(P,E,W,.138,.115,.100,peak=.32),.07)
    d=smin(d,ell(P,S+l*F(.045)+up*F(.02),(.150,.150,.150)),.06)
    for o,bw in((up*F(.02)+V(.10,0,.0),.035),(l*F(.05)+up*F(.07),.05),(V(-.11,0,.03),.035)): d=smin(d,mus(P,S+o,A(.60,.015,.075),.098,.055,.022,bow=l*F(bw)+o*F(.25),peak=.40),.028)     # Deltamuskel
    d=smin(d,mus(P,A(.12,.045,-.045),A(1.0,.055,-.015),.102,.045,.028,bow=f*.048-l*.01,peak=.58),.034)          # Bizeps
    d=smin(d,mus(P,A(.42,.00,.055),A(1.02,.035,.035),.072,.03,.03,bow=l*.012),.03)
    ol=E-f*F(.085)+ax*F(.012)
    d=smin(d,mus(P,A(.05,-.05,.035),A(.90,-.085,.012),.098,.05,.032,bow=-f*.042+l*.028,peak=.42),.034);d=smin(d,mus(P,A(.10,-.05,-.045),A(.90,-.085,-.012),.092,.04,.03,bow=-f*.040-l*.030,peak=.52),.034)   # Trizeps
    d=smin(d,mus(P,A(.62,-.095,0),ol,.045,.02,.036,flat=f,ff=1.3),.03);d=smin(d,ell(P,ol,(.055,)*3),.035);d=smin(d,ell(P,E+l*F(.085),(.045,)*3),.04);d=smin(d,ell(P,E-l*F(.085),(.052,)*3),.04)
    d=smin(d,mus(P,A(.70,.02,.075),W+thu*F(.062)-a2*F(.03),.100,.035,.030,bow=l*.030+f2*.038,peak=.36),.036)
    d=smin(d,mus(P,E+l*F(.065),W-pal*F(.058),.100,.04,.034,bow=l*.024-pal*.026,peak=.30),.030)
    d=smin(d,mus(P,E+l*F(.03)-f*F(.04),W-pal*F(.03)-thu*F(.062),.088,.045,.032,bow=-pal*.026-f2*.034,peak=.34),.030)
    d=smin(d,mus(P,E-l*F(.075),W+pal*F(.055),.114,.045,.034,bow=-l*.026+pal*.02,peak=.32),.036)
    d=smin(d,mus(P,E-l*F(.055)-f*F(.045),W+pal*F(.02)-thu*F(.062),.092,.055,.034,bow=-l*.026-f2*.028,peak=.36),.030)
    for v in(-.030,.0,.030): d=smin(d,tube(P,[lerp(E,W,.60)-pal*F(.108)+thu*F(v*1.3),W-pal*F(.092)+thu*F(v)],[.008,.010]),.022)
    ve=[A(.30,.13,.03),A(.52,.155,.015),A(.74,.135,-.012),A(.95,.095,.02),lerp(E,W,F(.30))+f2*F(.10)+l*F(.06),lerp(E,W,F(.50))+f2*F(.06)+l*F(.085),lerp(E,W,F(.72))+l*F(.085)]
    d=smin(d,tube(P,ve,[.004,.009,.009,.008,.009,.008,.005],.01),.016)
    return d
def handfaust(q):
    q=q/F(HSC);d=smin(ell(q,(.012,0,.002),(.026,.0255,.0185)),ell(q,(.044,.002,.003),(.040,.040,.0165)),.02);c=V(.078,0,.026);r0=.0122
    d=smin(d,ell(q,(.030,-.028,.010),(.034,.015,.014)),.012)
    for i,y in enumerate((.0345,.0115,-.0115,-.0335)):
        k=(1.,1.06,1.,.90)[i];r=r0*k;R=GR+r*.92;kn=V(c[0]+.004,y,c[2]-R*1.10);p=[kn]+[V(c[0]+R*np.cos(a)*1.02,y*.95,c[2]+R*np.sin(a)*1.02) for a in np.radians((-34,38,105))]
        g=smin(tube(q,[(.030,y*.75,.001),kn],[r*1.0,r*1.04]),ell(q,kn+V(.001,0,-.0025),(r*1.22,r*1.06,r*1.12)),.005)
        g=smin(g,tube(q,[(.004,y*.32,-.0165),(.040,y*.72,-.0150),kn+V(-.010,0,-r*.90)],[.0026,.0030,.0026]),.006);d=smin(d,g,.0085);g=None
        for a,b in zip(p[:-1],p[1:]): m=lerp(a,b,F(.5));t=tube(q,[a,m,b],[r*1.08,r*.90,r*1.04],.003);g=t if g is None else smin(g,t,.003)
        g=smin(g,ell(q,p[1],(r*1.14,r*1.06,r*1.14)),.003)
        for b in(p[1],p[2]): u=norm(b-c*V(1,0,1)-V(0,b[1],0));w=q-b;tt=w@np.cross(u,V(0,1,0));g=g+F(.0008)*np.cos(tt*F(2*np.pi/.0036))*np.exp(-(tt/F(.0055))**2)*np.exp(-((ln(w)-r)/F(.006))**2)*(w@u>0)
        d=smin(d,g,.0034)
    d=smin(d,ell(q,(.036,.030,.012),(.031,.016,.016),rot(0,-8,28)),.012);R=GR+.0115
    t=tube(q,[(.022,.030,.008),(.040,.050,.016),(.0395,.050,.040),(.045,.043,.060)],[.0130,.0125,.0118,.0100],.005);return smin(d,t,.0045)*F(HSC)
def hand(P,B,s):
    q=(P-B.WR[s])@B.HF[s];d=handfaust(q);return smin(d,cap(P,B.WR[s]-norm(B.WR[s]-B.EL[s])*F(.07),B.WR[s]+B.HF[s][:,0]*F(.05),.098,.094),.06)
def footq(P,B,s): q=(P-B.AN[s]*V(1,1,0))@rot(0,0,B.FT[s]);q[:,1]*=s;return q/V(FS,FS*FB,FS)
def bein(P,B,sd):
    Hj,K,A_=B.HJ[sd],B.KN[sd],B.AN[sd];ax=norm(K-Hj);a2=norm(A_-K);f=norm(ax-a2);l=np.cross(ax,f);l=l if l[1]*sd>0 else -l
    th=lambda t,u=0.,v=0.:lerp(Hj,K,F(t))+f*F(u)+l*F(v)
    sh=lambda t,u=0.,v=0.:lerp(K,A_,F(t))+f*F(u)+l*F(v)
    d=smin(cap(P,Hj,K,.205,.125),mus(P,K,A_,.146,.140,.122,peak=.36),.08);d=smin(d,ell(P,Hj+V(-.06,0,.0),(.24,.20,.25)),.08)
    d=smin(d,mus(P,th(.05,.10,.01),th(.92,.088,.0),.125,.06,.035,bow=f*.062,peak=.46),.040)
    d=smin(d,mus(P,th(.10,.04,.10),th(.97,.066,.066),.130,.06,.032,bow=l*.058+f*.026,peak=.56),.036)
    d=smin(d,mus(P,th(.34,.03,-.08),th(1.0,.05,-.075),.120,.04,.036,bow=-l*.040+f*.025,peak=.72),.036)
    d=smin(d,mus(P,th(.02,-.10,.03),sh(.08,-.065,.070),.118,.08,.028,bow=-f*.055+l*.02,peak=.42),.040);d=smin(d,mus(P,th(.02,-.08,-.07),sh(.09,-.055,-.070),.118,.08,.028,bow=-f*.055-l*.02,peak=.42),.040)
    d=smin(d,mus(P,th(.0,-.01,-.09),th(.85,.0,-.07),.125,.08,.04,peak=.4),.045)
    d=smin(d,ell(P,th(1.,.118,0),(.070,.074,.078)),.040);d=smin(d,ell(P,sh(.0,.0,.078),(.070,)*3),.045);d=smin(d,ell(P,sh(.0,.0,-.082),(.074,)*3),.045)
    d=smin(d,tube(P,[th(1.,.12,0),sh(.13,.098,0)],[.030,.030]),.030);d=smin(d,ell(P,sh(.135,.090,0),(.040,)*3),.030)
    d=smin(d,tube(P,[sh(.14,.068,-.012),sh(.55,.062,-.018),sh(.92,.030,-.03)],[.046,.038,.034],.03),.030)
    d=smin(d,mus(P,sh(.08,.030,.062),sh(.88,.040,.018),.078,.035,.022,bow=l*.034+f*.016,peak=.32),.028)
    d=smin(d,mus(P,sh(.06,-.015,.085),sh(.95,-.03,.070),.068,.035,.026,bow=l*.030,peak=.35),.024)
    d=smin(d,mus(P,sh(-.02,-.075,.052),sh(.74,-.078,.012),.122,.045,.034,bow=-f*.062+l*.048,peak=.38),.026);d=smin(d,mus(P,sh(-.02,-.075,-.055),sh(.78,-.078,-.012),.128,.045,.034,bow=-f*.066-l*.046,peak=.42),.026)
    d=smin(d,mus(P,sh(.28,-.060,0),sh(.90,-.060,0),.090,.06,.036),.040)
    he=A_*V(1,1,0)+rot(0,0,B.FT[sd])@V(-.115,0,.10);d=smin(d,tube(P,[sh(.70,-.085,0),lerp(sh(.70,-.085,0),he,F(.6))+f*F(.014),he],[.030,.032,.045],.03),.05)
    d=smin(d,ell(P,A_+l*F(.095)+V(0,0,-.01),(.040,.040,.050)),.035);d=smin(d,ell(P,A_-l*F(.095)+V(0,0,.015),(.044,.044,.050)),.035)
    ve=[sh(.12,.03,-.105),sh(.32,.02,-.150),sh(.52,.03,-.125),sh(.70,.045,-.095)];d=smin(d,tube(P,ve,[.004,.009,.009,.005],.01),.016)
    return smin(d,foot(footq(P,B,sd))*F(FS),.045)
def zehnagel(P,B,sd): q=footq(P,B,sd);return F(FS)*U(*[ell(q,(x+L+r*.42,y+(-.004,.0,.002,.004,.005)[i]*1.6,r*1.56),(r*.82,r*.66,r*.36),rot(0,18,0)) for i,(x,y,r,L) in enumerate(TOE)])
# ---------- Haut: Falten sparsam, Wunden als tiefe Schnitte mit Rand ----------
def fein(P):
    Q=P+np.stack([noise(P,6,12),noise(P,6,13),noise(P,6,14)],-1)*F(.05)
    ader=np.exp(-(noise(Q*V(1,1,.7),3.6,31)/F(.050))**2)*sstep(-.05,.35,noise(P,2.7,32))+F(.7)*np.exp(-(noise(Q*V(1,1,.6),6.5,33)/F(.075))**2)*sstep(.05,.45,noise(P,3.4,34))      # Adern, vereinzelt
    falte=np.exp(-(noise(Q*V(1,1,.45),8.5,41)/F(.085))**2)*sstep(-.25,.25,noise(P,3.1,42))                                                                            # Hautfalten
    return F(.0085)*fbm(P,7.5,3,2)-F(.0085)*ader+F(.0065)*falte+F(.0045)*np.abs(noise(Q*V(1,1,.55),17,14))+F(.0026)*np.abs(noise(P,40,4))+F(.0010)*noise(P,90,6)
RUM=lambda P,B:near(P,cap(P,V(B.dx+.96,0,1.42+BZ),V(B.dx+1.18,0,2.18+BZ),.45,.50),lambda p:rumpf(p,B),.30)
ARM=lambda P,B,s:near(P,np.minimum(cap(P,B.SH[s],B.EL[s],.20,.16),cap(P,B.EL[s],B.WR[s],.16,.10)),lambda p:arm(p,B,s),.16)
HND=lambda P,B,s:near(P,cap(P,B.WR[s],B.WR[s]+V(0,0,.30),.15,.19),lambda p:hand(p,B,s),.12)
BEI=lambda P,B,s:near(P,U(cap(P,B.HJ[s],B.KN[s],.30,.20),cap(P,B.KN[s],B.AN[s],.20,.13),cap(P,B.AN[s]*V(1,1,0)+V(0,0,.1),B.AN[s]*V(1,1,0)+V(0,0,.08)+rot(0,0,B.FT[s])@V(.50,0,0),.22)),lambda p:bein(p,B,s),.18)
def ober(P,B):
    d=smin(RUM(P,B),near(P,cap(P,V(B.dx+1.36,0,2.22+BZ),B.HO,.2,.16),lambda p:hals(p,B),.12),.07)
    for s in(1,-1): d=smin(d,smin(ARM(P,B,s),HND(P,B,s),.03),.055)
    return d
# Wunde: (Feld, Punkt nahe der Haut, Richtung laengs, halbe Laenge, halbe Breite, Kennzahl)
def wunden(B,L):
    out=[]
    for fn,c,u,a,b,k in L:
        p=V(*c)[None]
        for _ in range(60): p=p-grad(fn,p,.004)*np.clip(fn(p),-.05,.05)[:,None]
        n=grad(fn,p,.03)[0];u=np.asarray(u,F);u=norm(u-n*(u@n));out.append((p[0],np.stack([u,np.cross(n,u),n],-1),a,b,k))
    return out
def wfeld(P,W):
    """<0 im Schnitt; dazu Rand"""
    w=None
    for c,R,a,b,k in W:
        q=(P-c)@R;x=q[:,0]/F(a);e=np.abs(q[:,1]+F(b*.35)*noise(np.stack([q[:,0],0*x,0*x],-1),11,k)+F(b*.30)*np.sin(x*2.2+k))-F(b)*(1-np.minimum(np.abs(x),1.3)**2)+F(.0045)*noise(P,45,k);e=np.maximum(e,np.abs(q[:,2])-F(.13));w=e if w is None else np.minimum(w,e)
    return w
def schnitt(d,w): d=d-F(.013)*np.exp(-((w-F(.012))/F(.016))**2);u=w-F(.012)*sstep(.012,.03,-d);return smax(d,-np.maximum(u,-(d+F(.075))),.007)
def innen(P,d,W):
    w=wfeld(P,W);s=None
    for c,R,a,b,k in W:
        q=(P-c)@R;t=np.where(np.abs(q[:,2])<.2,F(.0085)*(1-2*np.abs(noise(np.stack([q[:,0]*F(.10),q[:,1],q[:,2]],-1),55,k)))+F(.012)*np.abs(q[:,1])/F(b)*0,F(0));m=(ln(q)<a*1.3);s=np.where(m,t,s if s is not None else 0)
    return smax(d+F(.032)-s-F(.016)*sstep(0,.03,w+F(.02)),w-F(.022),.004)
def beinzaehl(C,B,s):
    a=(C-B.KN[s])@norm(norm(B.KN[s]-B.HJ[s])+norm(B.AN[s]-B.KN[s]));b=(C-lerp(B.KN[s],B.AN[s],F(.80)))@norm(B.AN[s]-B.KN[s]);return np.where((b>0)|(C[:,2]<F(.19)),2,np.where(a>0,1,0))      # die Zehen des hinteren Beins gehoeren zum Fuss, auch wenn das Schienbein flach liegt
NA=V(1.44,0,2.235+BZ);NB=VO.HO+VO.HR@V(-4.5,0,-2.0)*F(KSK)
def halsteil(C): n=norm(NB-NA);q=C-NA;t=q@n;return (t>.02)&(ln(q-t[:,None]*n)<.175)&(np.abs(C[:,1])<.18)
SEG=[('thigh','shin','foot'),('arm','fore','hand')]
MX,NEG=V(0,0,0),V(0,0,0)
for B_,nm,kn in((VO,'v',1),(HI,'h',0)):
    B_.nm=nm
    dv=V(B_.dx,0,0);l_=1
    fl=lambda s,B=B_:(lambda P:bein(P,B,s))
    if nm=='v': W_=[(1,fl(1),V(1.58,.62,1.01),(.42,0,1),.165,.036,3),(1,fl(1),V(1.52,.62,.64),(.45,0,1),.115,.030,4),(-1,fl(-1),V(.70,-.55,.62),(-.5,0,1),.15,.040,6)]
    else: W_=[(1,fl(1),V(1.46,.64,.98),(.45,0,1),.185,.042,8),(-1,fl(-1),V(.86,-.55,1.05),(.5,0,1),.17,.045,9)]
    B_.WB={s:wunden(B_,[(f,c+dv,u,a,b,k) for ss,f,c,u,a,b,k in W_ if ss==s]) for s in(1,-1)}
    fo=lambda P,B=B_:ober(P,B)
    if nm=='v': W_=[(fo,V(1.56,.80,1.94),(.75,.45,-.45),.175,.042,1),(fo,V(.70,-.22,2.0),(.3,.35,1),.21,.052,2),(fo,V(1.95,-.98,2.0),(.2,0,1),.13,.034,5)]
    else: W_=[(fo,V(1.45,.85,1.94),(.6,.5,-.5),.150,.040,7),(fo,V(.48,.17,2.19),(.3,-1.1,1),.125,.036,11),(fo,V(.48,-.17,2.13),(.3,-.8,1),.105,.032,13),(fo,V(1.50,-.78,2.05),(.6,-.3,-.5),.19,.050,12)]
    if nm=='h': W_=[(f,(lambda v:shoot(fo,V(DX+1.08,v[1],v[2]+BZ)[None],V(-1,0,0)[None],.9,90)[0]-dv-V(0,0,BZ))(c) if k in(11,13) else c,u,a,b,k) for f,c,u,a,b,k in W_]
    B_.WO=wunden(B_,[(f,c+dv+V(0,0,BZ),u,a,b,k) for f,c,u,a,b,k in W_])
    blo,bhi=V(B_.dx+.52,-1.16,1.04),V(B_.dx+2.48,1.16,2.80)
    kn_o='chest' if nm=='v' else 'spine'
    obf=lambda P,B=B_:schnitt(ober(P,B)+fein(P+V(B.seed,0,0)),wfeld(P,B.WO))
    if nm=='h': sdf('haut_ober_h','haut',kn_o,blo,bhi,.0056,.03)(obf)
    else:                                                            # vorn: Hals als eigenes Teil am Knochen neck, gleiche Gitterlage, Naht deckungsgleich
        def gitter(lo,hi,ok,f=obf): hh=.0056*FD;B8=hh*8;return filt(mesh(f,np.floor(np.asarray(lo)/B8)*B8,hi,hh,.03),ok)
        fig.jobs.append(('haut_ober_v','haut','chest',lambda lo=blo,hi=bhi,g=gitter:g(lo,hi,lambda C:~halsteil(C))))
        fig.jobs.append(('haut_hals_v','haut','neck',lambda g=gitter:g(V(1.35,-.28,1.72),V(2.15,.28,2.52),halsteil)))
    sdf('wunde_ober_'+nm,'fleisch',kn_o,blo,bhi,.0052,.03)(lambda P,B=B_:innen(P,ober(P,B),B.WO))
    for s,k in((1,'L'),(-1,'R')):
        pts=np.array([B_.HJ[s],B_.KN[s],B_.AN[s],B_.AN[s]*V(1,1,0)+rot(0,0,B_.FT[s])@V(.62,0,0)]);lo,hi=pts.min(0)-V(.38,.36,.25),pts.max(0)+V(.36,.36,.30);lo[2]=-.012;hi[1 if s<0 else 0]+=0
        if s>0: lo[1]=max(lo[1],.005)
        else: hi[1]=min(hi[1],-.005)
        for j,seg in enumerate(SEG[kn]):
            def d(B=B_,s=s,lo=lo,hi=hi,j=j): return filt(mesh(lambda P:schnitt(BEI(P,B,s)+fein(P+V(B.seed,s*3,0)),wfeld(P,B.WB[s])),lo,hi,.0052*FD,.03),lambda C:beinzaehl(C,B,s)==j)
            fig.jobs.append((f'haut_{("schenkel","schiene","fuss")[j]}_{nm}{k}','haut',seg+k,d))
            def w(B=B_,s=s,lo=lo,hi=hi,j=j):
                m=mesh(lambda P:innen(P,BEI(P,B,s),B.WB[s]),lo,hi,.0050*FD,.03);return filt(m,lambda C:beinzaehl(C,B,s)==j)
            if any(beinzaehl((c[0]+c[1][:,0]*F(c[2]*g))[None],B_,s)[0]==j for c in B_.WB[s] for g in(-.75,0,.75)): fig.jobs.append((f'wunde_{("schenkel","schiene","fuss")[j]}_{nm}{k}','fleisch',seg+k,w))
        f0=B_.AN[s]*V(1,1,0);sdf(f'zehennaegel_{nm}{k}','nail',SEG[kn][2]+k,V(*(np.minimum(f0,f0+rot(0,0,B_.FT[s])@V(.6,0,0))-V(.05,.32,0))),V(*(np.maximum(f0,f0+rot(0,0,B_.FT[s])@V(.6,0,0))+V(.1,.32,.16))),.0040)(lambda P,B=B_,s=s:zehnagel(P,B,s))
    # ---------- Schaedel ----------
    def kp(P,B=B_): return ((P-B.HO)@B.HR/F(KSK)/GG.KD).astype(F)
    B_.kp=kp;kb='head' if nm=='v' else 'spine';kj='jaw' if nm=='v' else 'spine'
    def krone(P,B=B_,kp=kp,nm=nm):
        p=kp(P);d=GG.rohkopf(p);x,y,z=p.T;yy=y*(1 if nm=='v' else -1);c=np.abs(yy-F(.5)-F(.45)*noise(np.stack([z,0*z,0*z],-1).astype(F),1.1,3)-F(.18)*noise(p,2.4,4));zc=4.2 if nm=='v' else 2.6
        d=smax(d,-np.maximum(np.maximum(c-F(.17)-F(.05)*np.clip(z-zc,0,4),zc-z),np.maximum(-(d+F(1.3)),x*F(-1)-2)),.12)
        if nm=='h': d=smax(d,-np.maximum(ell(p,(3.0,5.6,6.6),(2.6,2.6,2.0))+F(.5)*noise(p,1.2,9),-(d+F(1.4))),.12)
        n_=noise(p,.42,21+B.seed);d=d+F(.10)*np.exp(-(n_/F(.045))**2)*(z>1)
        d=smin(d,GG._zahn(p,0,{(1,1)} if nm=='v' else {(-1,0),(1,3)}),.06);return GG._rauh(p,d)/F(GG.KS)*F(KSK)
    lo,hi=B_.HO-.33,B_.HO+.33
    sdf('schaedel_'+nm,'altknochen',kb,lo,hi,.0026)(krone)
    sdf('kiefer_'+nm,'altknochen',kj,lo-V(0,0,.05),hi,.0026)(lambda P,kp=kp,nm=nm:(lambda p:GG._rauh(p,smin(GG._unterkiefer(p),GG._zahn(p,1,{(-1,3)} if nm=='v' else {(1,1),(-1,5)}),.06))/F(GG.KS)*F(KSK))(kp(P)))
    sdf('rachen_'+nm,'under',kb,lo,hi,.0050)(lambda P,kp=kp:ell(kp(P),(3.6,0,-6.4),(4.0,2.9,3.0))*F(KSK))
# ================= BAHRE =================
YB,ZBk=.74,2.62                                                        # Seitenbalken: Mitte quer, Hoehe
XG=2.172;XE=-1.95                                                    # Griffbalken vorn, Querbalken hinten
def balken(P,a,b,w,h,seed=0,ch=.02): return beam(P,a,b,w,h,ch=ch,seed=seed,amp=.004)
def nieten(P,L,r): return U(*[ell(P,c,(r,r,r)) for c in L])
def kasten(P,c,h,r=.012): return box(P,c,h,r)
def rostig(P): return F(.0030)*fbm(P,16,3,3)+F(.0018)*fbm(P,48,2,5)
@sdf('bahrenbalken','holz','chest',(-2.12,-.90,2.46),(2.32,.90,2.76),.0055)
def _(P):
    d=U(*[balken(P,(-2.06,s*YB,ZBk),(2.24,s*YB,ZBk),.056,.062,3+s) for s in(-1,1)],balken(P,(XG,-.86,ZBk),(XG,.86,ZBk),.062,.056,9),balken(P,(XE,-.86,ZBk),(XE,.86,ZBk),.056,.060,8))
    return U(d,*[balken(P,(x,-.72,ZBk+.005),(x,.72,ZBk+.005),.05,.045,int(x*10)+20) for x in(1.42,.72,.02,-.62)])
def klammer(P,x,s,w=.05): return slab(np.abs(np.maximum(np.abs(P[:,1]-F(s*YB))-F(.062),np.abs(P[:,2]-F(ZBk))-F(.068))-F(.007))-F(.010),P[:,0]-F(x),w,.005)
KL=[1.50,.95,.25,-.18,-.92,-1.55]
@sdf('bahreneisen','eisen','chest',(-2.12,-.92,2.46),(2.32,.92,2.76),.0045)
def _(P):
    d=U(*[klammer(P,x,s) for x in KL for s in(-1,1)])
    for s in(-1,1):
        for x in(XG,XE): d=U(d,kasten(P,(x,s*.80,ZBk),(.082,.082,.078),.014))
        q=P-V(XG,s*.0,ZBk);d=U(d,slab(np.abs(np.maximum(np.abs(q[:,0])-F(.066),np.abs(q[:,2])-F(.060))-F(.006))-F(.009),np.abs(q[:,1])-F(0),.24,.005))
    L=[(x+k*.028,s*(YB+.080),ZBk+j) for x in KL for s in(-1,1) for k in(-1,1) for j in(-.032,.032)]+[(XG+.084,y,ZBk) for y in(-.80,-.18,0,.18,.80)]+[(XE-.084,y,ZBk) for y in(-.80,.80)]+[(x,s*.884,ZBk) for x in(XG,XE) for s in(-1,1)]
    return U(d,nieten(P,L,.0145))+rostig(P)
# ---------- Sargkoerper aus einem Umriss (x, y): Kasten, Rand, Eckleisten ----------
def umriss(L): return [(x,y) for x,y in L]+[(x,-y) for x,y in L[::-1]]
def ecken(P,vs,z0,z1,r):
    d=None
    for x,y in vs: e=np.maximum(np.maximum(np.abs(P[:,0]-F(x)),np.abs(P[:,1]-F(y)))*F(.62)+(np.abs(P[:,0]-F(x))+np.abs(P[:,1]-F(y)))*F(.28)-F(r),np.abs(P[:,2]-F((z0+z1)/2))-F((z1-z0)/2));d=e if d is None else np.minimum(d,e)
    return d
def blechhaut(P,seed=0):
    """gehaemmerte, gerissene Platten"""
    Q=P+np.stack([noise(P,5,seed),noise(P,5,seed+1),noise(P,5,seed+2)],-1)*F(.05);d1,d2=cells(Q,3.6,seed)
    return F(.0075)*np.exp(-((d2-d1)/F(.030))**2)*sstep(-.35,.25,noise(P,2.6,seed+5))+F(.0045)*fbm(P,13,3,seed)+F(.0025)*np.abs(noise(P,30,seed+1))
import inspect as _in
CELLF='f' in _in.signature(cells).parameters
BU_=umriss([(1.24,.50),(-.95,.665),(-1.68,.50)]);BZ0,BZ1=2.69,3.00
def bahrsarg(P,g=0.):
    d2=poly(P[:,0],P[:,1],BU_)-F(g);z=P[:,2];k=slab(d2,z-F((BZ0+BZ1)/2),(BZ1-BZ0)/2+g,.01);h=F(BZ1+.035+g)+np.minimum(np.maximum(-d2-F(.03),0)*F(.50),F(.125))
    return np.minimum(k,np.maximum(np.maximum(d2-F(.022),F(BZ1-.01)-z),z-h)*F(.88)),d2,h
@sdf('bahrsarg','platte','chest',(-1.98,-.70,2.66),(1.54,.74,3.22),.0050)
def _(P): d,_,_=bahrsarg(P);return d+blechhaut(P,3)
def randpunkte(vs,step,z,o=0.):
    return [(x,y,z) for x,y in walk(vs,step,-o)]
@sdf('bahrsargrand','eisen','chest',(-1.99,-.75,2.66),(1.55,.75,3.24),.0046)
def _(P):
    d,d2,h=bahrsarg(P);z=P[:,2]
    r=U(slab(np.abs(d2-F(.010))-F(.024),z-F(BZ1+.012),.026,.007),slab(np.abs(d2-F(.004))-F(.018),z-F(BZ0+.026),.024,.006),ecken(P,BU_,BZ0,BZ1+.03,.034))
    sch=np.maximum(np.abs(d-F(.004))-F(.010),F(BZ0)-z)                                                    # Baender quer ueber Kasten und Deckel
    for x in(.98,.52,-.48,-1.42): r=np.minimum(r,np.maximum(np.maximum(np.abs(P[:,0]-F(x))-F(.030),sch),-(d2+F(.30))+F(-.0) if x!=9 else sch))
    gr=np.maximum(np.maximum(np.abs(d2+F(.265))-F(.018),np.abs(z-h)-F(.014)),F(-1.8)-P[:,0]);r=np.minimum(r,gr)
    return U(r,nieten(P,randpunkte(BU_,.150,BZ1+.012,.034),.0135),nieten(P,randpunkte(BU_,.200,BZ0+.026,.022),.0115))+rostig(P)
# ---------- Eisenblock mit Lagerboecken, Achse des Wurfarms ----------
AX0=V(.06,0,3.55)
def block(P,g=0.):
    q=P-V(.04,0,0);z=q[:,2];t=np.clip((z-F(3.16))/F(.26),0,1);return np.maximum(np.maximum(np.abs(q[:,0])-lerp(F(.275),F(.200),t),np.abs(q[:,1])-lerp(F(.265),F(.205),t))*F(.95)-F(g),np.abs(z-F(3.29))-F(.13+g*.3))
@sdf('block','platte','chest',(-.36,-.38,3.05),(.44,.38,3.46),.0042)
def _(P): return U(block(P),kasten(P,(.04,0,3.125),(.36,.335,.040),.012))+blechhaut(P,8)*F(.8)
@sdf('blockrand','eisen','chest',(-.37,-.40,3.05),(.45,.40,3.74),.0038)
def _(P):
    d=block(P);q=P-V(.04,0,0);z=q[:,2];t=np.clip((z-F(3.16))/F(.26),0,1);ax=np.abs(q[:,0])-lerp(F(.275),F(.200),t);ay=np.abs(q[:,1])-lerp(F(.265),F(.205),t)
    e1=np.maximum(np.abs(ax),np.abs(ay))-F(.026);e2=np.maximum(np.abs(np.maximum(ax,ay))-F(.022),np.minimum(np.abs(z-F(3.185)),np.abs(z-F(3.405)))-F(.024));r=np.maximum(U(e1,e2),np.abs(z-F(3.292))-F(.142))*F(.9)
    bp=np.maximum(np.abs(np.maximum(np.abs(q[:,0])-F(.36),np.abs(q[:,1])-F(.335)))-F(.020),np.abs(z-F(3.128))-F(.047));m=np.abs(q);lt=[]
    y_=np.abs(P[:,1]);l=slab(poly(P[:,0]-F(AX0[0]),z,[(-.135,3.40),(.135,3.40),(.085,3.56),(.055,3.625),(-.055,3.625),(-.085,3.56)]),y_-F(.198),.020,.006)      # Lagerboecke
    ac=cyl(P,AX0-V(0,.235,0),AX0+V(0,.235,0),.036,.008);nu=np.maximum(np.maximum(np.maximum(np.abs(P[:,0]-AX0[0])*F(.866)+np.abs(z-AX0[2])*F(.5),np.abs(z-AX0[2]))-F(.052),y_-F(.240)),F(.215)-y_)
    ra=slab(np.abs(q[:,0])+np.abs(z-F(3.29))*F(1.25)-F(.075),y_-F(.245),.022,.012);bo=ell(np.stack([q[:,0],y_,z],-1),(0,.262,3.29),(.036,.030,.042))
    L=[(.04+a*.31,b*.335,3.128) for a in(-1,1) for b in(-1,1)]+[(.04+a*.36,b*.29,3.128) for a in(-1,1) for b in(-1,1)]+[(.04+a*.170,s*.268,z_) for a in(-1,1) for s in(-1,1) for z_ in(3.19,3.385)]
    return U(r,bp,l,ac,nu,ra,bo,nieten(P,L,.0135))+rostig(P)
# ---------- Kerzenstaender auf den vier Ecken ----------
ST=[(1.46,.615,2.690,2.950,.170,.180),(1.46,-.615,2.690,2.950,.170,.180),(-1.87,.635,2.690,2.970,.155,.170),(-1.87,-.635,2.690,2.970,.155,.170)]
@sdf('staender','holz','chest',(-2.06,-.84,2.64),(2.12,.84,3.00),.0050)
def _(P):
    d=None
    for i,(x,y,z0,z1,a,b) in enumerate(ST):
        q=P-V(x,y,0);u=np.where(np.abs(q[:,0])/F(a)>np.abs(q[:,1])/F(b),q[:,1],q[:,0]);fu=np.abs(u-np.round(u/F(.082))*F(.082)-F(.041)*np.sign(u-np.round(u/F(.082))*F(.082)));e=box(q,(0,0,(z0+z1)/2-.015),(a-.016,b-.016,(z1-z0)/2-.015),.01)+F(.007)*np.exp(-(fu/F(.005))**2)
        e=np.minimum(e,box(q,(0,0,z1-.030),(a,b,.030),.010));d=e if d is None else np.minimum(d,e)
    k=P[:,0]/F(.168);fu=np.abs(k-np.round(k))*F(.168);off=F(.004)*noise(np.stack([np.floor(k)*3.3,0*k,0*k],-1).astype(F),1.,3)      # Bretterboden der Bahre
    return U(d+grain(P,2,.004,14,5),np.maximum(np.maximum(np.abs(P[:,2]-F(2.683)-off)-F(.016),np.abs(P[:,1])-F(.690)),np.maximum(np.maximum(P[:,0]-F(2.10),-P[:,0]-F(1.93)),F(.004)-fu))*F(.95)+grain(P,1,.003,14,8))
@sdf('staendereisen','eisen','chest',(-2.08,-.86,2.66),(1.68,.86,3.02),.0046)
def _(P):
    d=None;L=[]
    for i,(x,y,z0,z1,a,b) in enumerate(ST):
        q=np.abs(P-V(x,y,0));e=np.maximum(np.maximum(np.abs(q[:,0]-F(a-.012)),np.abs(q[:,1]-F(b-.012)))-F(.024),np.abs(P[:,2]-F((z0+z1)/2-.02))-F((z1-z0)/2));m=np.maximum(q[:,0]-F(a),q[:,1]-F(b));e=np.minimum(e,np.maximum(np.abs(m-F(.004))-F(.011),np.abs(P[:,2]-F(z1-.028))-F(.017)))
        d=e if d is None else np.minimum(d,e);L+=[(x+sx*(a+.014),y+sy*b*.55,z1-.028) for sx in(-1,1) for sy in(-1,1)]+[(x+sx*a*.55,y+sy*(b+.014),z1-.028) for sx in(-1,1) for sy in(-1,1)]
    return U(d,nieten(P,L,.0125))+rostig(P)
_ck=[(.02,.03,.046,.275),(-.085,.095,.041,.165),(.095,-.055,.043,.195),(-.075,-.075,.040,.120),(.085,.100,.038,.110),(.005,-.120,.037,.075),(-.012,.105,.034,.215)]
KZ=[]
for i,(x,y,z0,z1,a,b) in enumerate(ST):
    g=1. if i<2 else 1.18
    for j,(u,v,r_,h_) in enumerate(_ck):
        w=(-1)**i;KZ.append((x+u*(1 if i<2 else -1)*(1-.12*(j%2)*(i%2)),y+v*w,z1-.004,r_,h_*g*(1-.13*((i*3+j*5)%3)/2)))
@sdf('kerzen','wax','chest',(-2.12,-.92,2.60),(1.72,.92,3.46),.0042)
def _(P):
    d=candles(P,KZ,5);r=np.random.default_rng(3)
    for i,(x,y,z0,z1,a,b) in enumerate(ST):                          # Wachs: weicher Kuchen auf dem Staender, laeuft rund ueber die Kante, haengt in Zapfen
        hu=F(.016)*noise(P,9,30+i);e=smax(ell(P,(x,y,z1-.004),(a*1.24,b*1.24,.034))-hu*F(.6),np.maximum(np.abs(P[:,0]-F(x))-F(a+.026),np.abs(P[:,1]-F(y))-F(b+.026)),.03)
        for (u,v,z_,r_,h_) in KZ[i*7:i*7+7]: e=smin(e,ell(P,(u,v,z1+.006),(r_*2.1,r_*2.1,r_*.95)),.030)
        for k in range(19):
            t=r.uniform(0,2*np.pi);c,s_=np.cos(t),np.sin(t);m=max(abs(c)/(a+.016),abs(s_)/(b+.016));px,py=x+c/m,y+s_/m;l=r.uniform(.05,.24);w=r.uniform(.85,1.3)
            e=smin(e,tube(P,[(px*.86+x*.14,py*.86+y*.14,z1+.006),(px,py,z1-.010),(px,py,z1-l*.6),(px,py,z1-l)],[.020*w,.018*w,.0105*w,.0125*w]),.030)
        d=smin(d,e,.030)
    return d+F(.0014)*noise(P,22,2)
KF=[c for i,c in enumerate(KZ) if i%7!=5]
@part('docht','under','chest')
def _(): return join([sweep([(x,y,z+h-.016),(x,y,z+h),(x+.004,y,z+h+.018),(x+.007,y,z+h+.024)],[.004,.0042,.0038,.002],6) for x,y,z,r,h in KZ])
@part('flammen','flame','chest')
def _(): return join([mesh(lambda P:flames(P,[(x,y,z+.012,r*.62,h)]),V(x,y,z+h-.02)-V(r,r,.0),V(x,y,z+h+.15)+V(r,r,0),.0036*FD**.5) for x,y,z,r,h in KF])
# ---------- Schaedelkaefig: Gegengewicht ----------
KX0,KX1,KYB,KZ0,KZ1,KZ2=1.505,2.255,.425,2.80,3.29,3.415
def kstab(P,a,b,w=.017,h=None): 
    a,b=V(*a),V(*b);L=np.linalg.norm(b-a);z=(b-a)/L;up=(0,0,1) if abs(z[2])<.8 else (1,0,0);q=(P-(a+b)/2)@basis(z,up);return slab(np.maximum(np.abs(q[:,0])-F(w),np.abs(q[:,1])-F(h or w)),q[:,2],L/2+w*.5,.005)
IX0,IX1,IY=KX0+.13,KX1-.13,KYB-.13
@sdf('kaefig','eisen','itemL',(KX0-.07,-KYB-.07,2.74),(KX1+.07,KYB+.07,3.47),.0044)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=U(kasten(P,((KX0+KX1)/2,0,2.795),((KX1-KX0)/2+.035,KYB+.035,.026),.010))
    for z in(KZ0+.035,KZ1): d=U(d,kstab(q,(KX0,KYB,z),(KX1,KYB,z),.022,.030),*[kstab(P,(x,-KYB,z),(x,KYB,z),.022,.030) for x in(KX0,KX1)])
    d=U(d,*[kstab(q,(x,KYB,KZ0),(x,KYB,KZ1),.030) for x in(KX0,KX1)],*[kstab(q,(x,KYB,KZ0),(x,KYB,KZ1),.019,.012) for x in(KX0+.195,KX0+.385,KX0+.57)],*[kstab(q,(x,y,KZ0),(x,y,KZ1),.012,.019) for x in(KX0,KX1) for y in(.095,.275)])
    d=U(d,kstab(q,(IX0,IY,KZ2),(IX1,IY,KZ2),.020,.016),*[kstab(P,(x,-IY,KZ2),(x,IY,KZ2),.020,.016) for x in(IX0,IX1)],*[kstab(q,(a,KYB,KZ1),(b,IY,KZ2),.022,.014) for a,b in((KX0,IX0),(KX1,IX1),(KX0+.25,IX0+.165),(KX0+.50,IX0+.33))],*[kstab(q,(a,.15,KZ1),(b,.10,KZ2),.020,.014) for a,b in((KX0,IX0),(KX1,IX1))],*[kstab(P,(x,-IY,KZ2),(x,IY,KZ2),.018,.012) for x in(IX0+.165,IX0+.33)])
    L=[(x,s*(KYB+.024),z) for x in(KX0,KX0+.195,KX0+.385,KX0+.57,KX1) for s in(-1,1) for z in(KZ0+.035,KZ1)]+[(KX1+.024,y,z) for y in(-.425,-.275,-.095,.095,.275,.425) for z in(KZ0+.035,KZ1)]+[(KX0-.024,y,KZ1) for y in(-.425,-.275,-.095,.095,.275,.425)]
    return U(d,nieten(P,L,.0145))+rostig(P)*F(.8)
@part('kaefigschaedel','altknochen','itemL')
def _():
    s0=.0150;out=[];r=np.random.default_rng(5);M=[]
    for k in(0,1):
        def f(P,k=k):
            p=(P/F(s0)/GG.KD).astype(F);d=smin(GG.rohkopf(p),GG._zahn(p,0,{(1,1),(-1,3)} if k else {(-1,0)}),.06)
            if k: d=np.minimum(d,smin(GG._unterkiefer(p),GG._zahn(p,1,{(1,2)}),.06))
            return (d+F(.10)*fbm(p,1.3,3,2+k))*F(s0)
        M.append(mesh(f,(-.18,-.14,-.18),(.18,.14,.16),.0036*FD))
    for lage,(z,ys) in enumerate(((2.915,(-.315,-.105,.105,.315)),(3.105,(-.21,.0,.21)),(3.255,(-.29,-.09,.12,.30)))):
        for i,x in enumerate((KX1-.165,KX0+.385,KX0+.165)):
            if i==1 and lage==0: continue
            for j,y in enumerate(ys):
                yaw=0. if i==0 else (90. if y>0 else -90.) if abs(y)>.2 else (180. if i==2 else 0.);x_=x-(.035 if lage==2 and i==0 else 0)+(.05 if lage==2 and i==2 else 0);y_=y*(.80 if lage==2 else 1.)
                k=1 if (lage*3+i+j*2)%5==0 else 0;out.append(place(M[k],(x_+r.uniform(-.012,.012),y_+r.uniform(-.010,.010),z+r.uniform(-.012,.012)+(.03 if k else 0)),rot(0,0,yaw+r.uniform(-24,24))@rot(r.uniform(-16,16),r.uniform(-6,12),0),r.uniform(.92,1.02)))
    return join(out)
# ================= WURFARM (itemR), Achse AX0 =================
TILT=3.6                                                             # vorn tiefer, Sarg hinten hoeher: der Knochen liegt schraeg auf dem Bock
def kippe(p): return ((np.asarray(p,F)-AX0)@rot(0,TILT,0).T+AX0).astype(F)
KP=[(1.33,3.480),(1.12,3.482),(.85,3.505),(.45,3.540),(.06,3.55),(-.30,3.545),(-.60,3.53)]
KRX,KRR=[-1.30,-1.12,-.95,-.75,-.35,.06,.35,.60],[.165,.136,.118,.114,.118,.128,.138,.140]
@sdf('armknochen','riese','itemR',(-.72,-.30,3.08),(1.60,.30,3.86),.0045)
def _(P):
    x=P[:,0];zc=np.interp(-x,[-a for a,_ in KP],[b for _,b in KP]).astype(F);r=np.interp(-x,KRX,KRR).astype(F)
    d=np.maximum(np.sqrt((P[:,1]*F(1.02))**2+(P[:,2]-zc)**2)-r,np.maximum(-x-F(.66),x-F(1.34)))*F(.9)
    d=smin(d,ell(P,(1.335,.075,3.625),(.182,.158,.168)),.070);d=smin(d,ell(P,(1.235,-.070,3.335),(.192,.166,.172)),.070)      # wuchtiger Doppelkopf
    d=smin(d,ell(P,(1.25,.085,3.42),(.15,.15,.14)),.07);d=smin(d,ell(P,(1.13,-.02,3.58),(.15,.12,.12)),.08);d=smax(d,-ell(P,(1.485,.0,3.480),(.115,.25,.038),rot(0,-10,0)@rot(24,0,0)),.055)
    s=P*V(.06,1,1);d=d+F(.0070)*fbm(s,16,4,3)+F(.0050)*np.maximum(fbm(P,14,3,5)-F(.12),0)*2+F(.016)*np.maximum(noise(P,26,8)-F(.60),0)
    for y0,x0,x1,k in((.02,.95,.25,3),(-.05,.20,-.25,6)):
        c=np.abs(P[:,1]-F(y0)-F(.035)*noise(np.stack([x,0*x,0*x],-1),5,k)-F(.010)*noise(P,24,k));d=d+F(.016)*np.exp(-(c/F(.0055))**2)*(P[:,2]>zc)*sstep(x1,x1+.1,x)*sstep(x0,x0-.1,x)
    c=np.abs(P[:,2]-F(3.52)-F(.03)*noise(np.stack([x,0*x,0*x],-1),4,9));return d+F(.013)*np.exp(-(c/F(.005))**2)*sstep(.30,.40,x)*sstep(.98,.85,x)
def kr(x): return float(np.interp(-x,KRX,KRR))
def kz(x): return float(np.interp(-x,[-a for a,_ in KP],[b for _,b in KP]))
@sdf('armringe','eisen','itemR',(-.62,-.27,3.23),(.24,.27,3.83),.0038)
def _(P):
    d=None
    for x,w,g in((.06,.105,.0),(-.37,.045,.036)):
        r=np.sqrt(P[:,1]**2+(P[:,2]-F(kz(x)))**2);R=kr(x)+.012+g;e=U(slab(np.abs(r-F(R))-F(.012),P[:,0]-F(x),w,.005),*[slab(np.abs(r-F(R+.009))-F(.014),P[:,0]-F(x+s*(w-.018)),.018,.005) for s in(-1,1)])
        L=[(x+s*(w-.018),(R+.024)*np.cos(a),kz(x)+(R+.024)*np.sin(a)) for s in(-1,1) for a in np.arange(7)*2*np.pi/7+.3]+[(x,(R+.012)*np.cos(a),kz(x)+(R+.012)*np.sin(a)) for a in np.arange(5)*2*np.pi/5+1.57];e=U(e,nieten(P,L,.0135));d=e if d is None else np.minimum(d,e)
    y_=np.abs(P[:,1]);return U(d,np.maximum(np.sqrt((P[:,0]-AX0[0])**2+(P[:,2]-AX0[2])**2)-F(.060),np.abs(y_-F(.156))-F(.020)))+rostig(P)*F(.8)
@part('armseile','seil','itemR')
def _():
    r=.0165;o=[coil((.925,0,kz(.93)),(1,.10,.12),kr(.93)+.012,.15,6,r,1),coil((.915,0,kz(.92)),(1,-.22,-.10),kr(.93)+.036,.13,3.6,r,2,1.),coil((-.475,0,kz(-.47)),(1,.05,.05),kr(-.47)+.030,.125,5,.0195,3),coil((-.470,0,kz(-.47)),(1,-.12,.02),kr(-.47)+.060,.11,3.4,.0195,4,2.)]
    for y in(-.05,.05): o.append(rope([(.90+y,y*1.6,kz(.9)-.115),(.90+y,y*1.7,kz(.9)-.165),(.905+y*1.2,y*1.7,kz(.9)-.205)],.012,7))
    return join(o)
@part('spannseil','seil','chest')
def _(): 
    t=np.linspace(0,1,24)[:,None];o=[]
    for s in(-1,1): a,b=kippe((.88,s*.10,3.335)),V(.375,s*.125,3.175);p=lerp(a,b,t.astype(F));p[:,2]-=(.10*t*(1-t))[:,0]*1.;o.append(rope(p,.0165,5+s))
    return join(o)
# ---------- Der Sarg: lang, sechseckig, an den Schultern breit, am Fuss schmal, Deckel mit Rand ----------
SX=[(-.52,.205),(-1.52,.445),(-1.985,.275)];SU_=umriss(SX);SZ0,SZ1,SZ2=3.110,3.500,3.560;SCH=.42      # SCH = Schraege der unteren Waende
def sarg_h(d2): return F(SZ2)+np.minimum(np.maximum(-d2-F(.030),0)*F(.90),F(.265))
def sarg(P):
    x,y,z=P.T;d2=poly(x,y,SU_);b=slab((d2+F(SCH)*np.maximum(F(SZ1)-z,0))*F(.92),z-F((SZ0+SZ1)/2),(SZ1-SZ0)/2,.012);dl=d2-F(.024)
    l=np.maximum(np.maximum(dl,F(SZ1+.004)-z),z-sarg_h(dl))*F(.80);return b,l,d2,dl
_L=lambda x,y:(x,y,float(sarg_h(poly(np.array([x],F),np.array([y],F),SU_)-F(.024))[0]))
def _S(x,s,z): return (x,s*(float(np.interp(-x,[-a for a,_ in SX],[b for _,b in SX]))-SCH*1.06*max(SZ1-z,0)),z)
def _E(y,z): return (-1.990+SCH*max(SZ1-z,0),y,z)
RIS=[[_L(-.62,.02),_L(-.80,-.05),_L(-.98,.05),_L(-1.15,-.04),_L(-1.33,.06),_L(-1.50,-.03),_L(-1.68,.05),_L(-1.84,-.02),_L(-1.985,.03),(-2.01,.03,3.53),_E(-.03,3.44),_E(.03,3.36),_E(-.01,3.26)],
 [_L(-1.33,.06),_L(-1.40,.20),_L(-1.36,.33),_L(-1.42,.45),_S(-1.43,1.08,3.53),_S(-1.38,1.0,3.52),_S(-1.45,1.0,3.44),_S(-1.40,1.0,3.35)],
 [_L(-1.15,-.04),_L(-1.10,-.18),_L(-1.17,-.29),_L(-1.12,-.38),_S(-1.13,-1.10,3.53),_S(-1.19,-1.0,3.52),_S(-1.13,-1.0,3.42)],
 [_L(-.98,.05),_L(-.92,.16),_L(-.96,.27),_L(-.93,.33),_S(-.94,1.12,3.53),_S(-.90,1.0,3.53),_S(-.96,1.0,3.46)],
 [_L(-1.68,.05),_L(-1.72,.18),_L(-1.68,.28),_L(-1.74,.37)],[_L(-1.68,.05),_L(-1.62,-.14),_L(-1.68,-.27),_L(-1.62,-.42),_S(-1.63,-1.08,3.53),_S(-1.58,-1.,3.50),_S(-1.64,-1.,3.41)]]
def riss_d(P,k=1.):
    Q=P+np.stack([noise(P,9,1),noise(P,9,2),noise(P,9,3)],-1)*F(.022)+np.stack([noise(P,26,1),noise(P,26,2),noise(P,26,3)],-1)*F(.008);d=None
    for i,L in enumerate(RIS):
        n=len(L);r=np.linspace(1.,.45,n)*(.020 if i==0 else .017)*k;e=tube(Q,L,r,.0);d=e if d is None else np.minimum(d,e)
    return d
SLO,SHI=(-2.10,-.54,3.06),(-.42,.54,3.90)
@sdf('sarg','platte','itemR',SLO,SHI,.0042)
def _(P): b,l,_,_=sarg(P);d=np.minimum(b,l)+blechhaut(P,12);return smax(d,-riss_d(P),.008)
@sdf('sargbeschlag','eisen','itemR',SLO,SHI,.0040)
def _(P):
    b,l,d2,dl=sarg(P);x,y,z=P.T;h=sarg_h(dl)
    r=U(slab(np.abs(dl-F(.004))-F(.022),z-F((SZ1+SZ2)/2+.004),(SZ2-SZ1)/2+.012,.008),slab(np.abs(d2+F(SCH)*np.maximum(F(SZ1)-z,0))-F(.020),z-F(SZ0+.026),.028,.007),slab(np.abs(d2+F(SCH*.028)-F(.002))-F(.015),z-F(SZ1-.028),.018,.005),*[cap(P,V(vx,vy,SZ1),V(vx+(.0 if abs(vx+1.52)<.01 else .5 if vx>-1 else .9)*(1 if vx<-1.6 else -1)*SCH*(SZ1-SZ0),vy-np.sign(vy)*SCH*(SZ1-SZ0)*.95,SZ0),.034,.030) for vx,vy in SU_])
    g=np.maximum(np.maximum(np.abs(dl+F(.290))-F(.016),np.abs(z-h)-F(.013)),0*z-1);r=np.minimum(r,g)                                            # Kante des Mittelfelds
    for vx,vy in SU_:                                                    # Grate vom Deckelrand zum Mittelfeld
        k_=SU_.index((vx,vy));a=V(vx,vy,0);t=-norm(norm(V(*SU_[k_-1],0)-a)+norm(V(*SU_[(k_+1)%len(SU_)],0)-a))*F(-1);q=P-a;u=q[:,0]*t[0]+q[:,1]*t[1];v=np.abs(-q[:,0]*t[1]+q[:,1]*t[0]);r=np.minimum(r,np.maximum(np.maximum(v-F(.020),np.abs(z-h)-F(.014)),np.maximum(np.maximum(-u-F(.02),-dl-F(.290)),dl)))
    hu=np.minimum(b,l)
    for xb,w in((-.78,.034),(-1.22,.034),(-1.80,.032)): r=np.minimum(r,np.maximum(np.maximum(np.abs(x-F(xb))-F(w),np.abs(hu-F(.006))-F(.012)),z-F(SZ1+.01)))
    L=randpunkte(SU_,.125,(SZ1+SZ2)/2+.004,.050)+[(x_*1.0+(.0),y_-np.sign(y_)*SCH*(SZ1-SZ0-.026),z_) for x_,y_,z_ in randpunkte(SU_,.17,SZ0+.026,.020) if x_>-1.9 and abs(y_)>.18]
    for xb in(-.78,-1.22,-1.80):
        w_=float(np.interp(-xb,[.52,1.52,1.985],[.205,.445,.275]));L+=[(xb,s*(w_+.016-SCH*(SZ1-z_)),z_) for s in(-1,1) for z_ in(3.21,3.40)]
    # Deckelnaegel, dick
    return smax(U(r,nieten(P,L,.0135))+rostig(P),-riss_d(P,1.),.006)
@sdf('sargglut','feuer1','itemR',SLO,SHI,.0060)
def _(P): b,l,_,_=sarg(P);return np.maximum(np.minimum(b,l)+F(.018),riss_d(P,2.2))
def fl_list():
    """Zungen: (Fuss, Hoehe, halbe Breite, Richtung der Breite, Neigung nach hinten, Kennzahl)"""
    r=np.random.default_rng(12);L=[];p=resample(np.array(RIS[0][:9],F),.150)
    for i,o in enumerate(p[:-1]):
        t=i/(len(p)-1);h=(.15+.23*np.sin(np.pi*min(t*1.0+.05,1))**.8+.07*t)*r.uniform(.78,1.12)*(1.08 if i%2 else .92);L.append((o,h,.100+.080*h,r.uniform(-35,35),.30+.12*r.uniform(-1,1),i))
        if i%2==0 and 0<i: y=(-1)**(i//2)*r.uniform(.10,.17);q=_L(float(o[0])+r.uniform(-.05,.05),float(o[1])+y);L.append((np.array(q,F),h*.62,.070,r.uniform(20,75)*np.sign(y),.26,40+i))
    return L
FL=fl_list()
def fire(P):
    """weiche, breite Schleier: flache Zungen mit runder Kante, unten ineinander verschmolzen. Gibt Abstand und Hoehe 0..1"""
    Q=P+np.stack([noise(P*V(1,1,.6),5,1),noise(P*V(1,1,.6),5,2),0*P[:,2]],-1)*F(.030);d=None;tt=None
    for o,h,w,g,nei,k in FL:
        q=Q-V(*o)+V(0,0,.05);t=np.clip(q[:,2]/F(h+.05),-.2,1.3);c=np.clip(t,0,1);a=np.radians(g);u=V(np.cos(a),np.sin(a),0);n=V(-np.sin(a),np.cos(a),0)
        s_=np.sin(c*F(4.4)+F(k*1.7))*c**F(1.1)*F(w*.60);x=q@u+F(nei*h)*c**F(1.5)*F(abs(np.cos(a)))-s_;y=q@n+F(.03)*np.sin(c*F(3.2)+F(k))*c
        br=F(w)*(F(1.05)-F(.25)*c)*np.sqrt(np.maximum(1-c**F(2.1),0))+F(.004);di=F(.030)*(1-F(.72)*c)+F(.004)
        e=(np.sqrt((x/br)**2+(y/di)**2)-1)*np.minimum(br,di)*F(.80);e=np.maximum(e,np.maximum(-t*F(h),(t-1)*F(h)));e=np.clip(e,-1,1)
        if d is None: d,tt=e,t
        else: tt=np.where(e<d,t,tt);d=smin(d,e,.045)
    return d,tt
@sdf('sargfeuer','feuer1','itemR',(-2.36,-.55,3.52),(-.42,.55,4.42),.0056)
def _(P): d,t=fire(P);_,l,_,_=sarg(P);return np.maximum(d,-l-F(.012))
# ================= SCHELLEN, KETTEN, GUERTEL =================
def quer(fn,c,n,rmax,m=48):
    """Umriss des Glieds in der Ebene durch c mit Achse n: Mitte und groesster Halbmesser"""
    e=norm(np.cross(n,(.31,.2,.93)));g=np.cross(n,e);a=np.arange(m)*2*np.pi/m;D=(np.cos(a)[:,None]*e+np.sin(a)[:,None]*g).astype(F);p=shoot(fn,np.tile(c.astype(F),(m,1)),D,rmax,50);o=(p.max(0)+p.min(0))/2;q=p-o;return o,float(np.percentile(ln(q),96))
class Schelle:
    def __init__(s,fn,A,B_,t,h,luft,kipp=(0,0,0),rmax=.32):
        n=norm(B_-A);s.c,r=quer(fn,lerp(A,B_,F(t)),n,rmax);s.r=r+luft;s.R=(basis(n)@rot(*kipp)).astype(F);s.h=h
    def sdf(s,P,k=0):
        q=(P-s.c)@s.R;rr=ln(q[:,:2]);z=q[:,2]+F(.004)*noise(P,7,k);a=np.arctan2(q[:,1],q[:,0]);d=slab(np.abs(rr-F(s.r+.012)-F(.004)*noise(P,9,k+1))-F(.013),z,s.h,.005)
        for e in(-1,1): d=np.minimum(d,slab(np.abs(rr-F(s.r+.019))-F(.016),z-F(e*(s.h-.016)),.016,.006))
        d=np.maximum(d,-np.maximum(np.abs(a)*F(s.r)-F(.005),F(s.r+.022)-rr));m=int(round(s.r*2*np.pi/.15));st=F(2*np.pi/m);af=a-(np.floor(a/st)+F(.5))*st
        d=np.minimum(d,ell(np.stack([rr*np.cos(af),rr*np.sin(af),z],-1),(s.r+.026,0,0),(.015,.017,.017)));return d+rostig(P)*F(.8)
    def p(s,ang,z=0.,o=.055): a=np.radians(ang);return s.c+s.R@V((s.r+o)*np.cos(a),(s.r+o)*np.sin(a),z)
    def naechst(s,ziel): q=(V(*ziel)-s.c)@s.R;return float(np.degrees(np.arctan2(q[1],q[0])))
    def oese(s,P,ang): o=s.p(ang,0,.045);R=basis(norm(o-s.c),s.R[:,2]);return torus((P-o)@R@rot(0,90,0),.030,.009)
AS,BS={},{}
for B_ in(VO,HI):
    for s in(1,-1):
        for j,(t,h,l) in enumerate(((.93,.054,.004),(.58,.052,.004))): AS[B_.nm,s,j]=Schelle(lambda P,B=B_,s=s:arm(P,B,s),B_.EL[s],B_.WR[s],t,h,l,(5*s,4-8*j,0))
        BS[B_.nm,s]=Schelle(lambda P,B=B_,s=s:bein(P,B,s),B_.KN[s],B_.AN[s],.80 if s>0 else .74,.075,.012,(3,-4 if s>0 else 10,0),.32 if s>0 else .17)
OES={}
def aussen_ang(S,B,s,v): return S.naechst(S.c+V(*v))
for B_ in(VO,HI):
    for s in(1,-1):
        v=(.6,.8*s,0) if B_.nm=='v' else (.75,.65*s,0)
        for j in(0,1): OES[B_.nm,s,j]=aussen_ang(AS[B_.nm,s,j],B_,s,v)
@sdf('armschellen_v','eisen','chest',(1.75,-1.20,1.55),(2.60,1.20,2.45),.0044)
def _(P): return U(*[S.sdf(P,j+s) for (n,s,j),S in AS.items() if n=='v'],*[AS[k].oese(P,a) for k,a in OES.items() if k[0]=='v'])
@sdf('armschellen_h','eisen','spine',(DX+1.45,-1.25,1.55),(DX+2.35,1.25,2.45),.0044)
def _(P): return U(*[S.sdf(P,j+s) for (n,s,j),S in AS.items() if n=='h'],*[AS[k].oese(P,a) for k,a in OES.items() if k[0]=='h'])
for (n,s),S in BS.items(): sdf(f'fussschelle_{n}{"L" if s>0 else "R"}','eisen',('fore' if n=='v' else 'shin')+('L' if s>0 else 'R'),S.c-.34,S.c+.34,.0044)(lambda P,S=S,s=s:S.sdf(P,3+s))
KG,KW=.078,.0108
def armketten(B,n):
    o=[]
    for s in(1,-1):
        a,b=[AS[n,s,j].p(OES[n,s,j],0,.075) for j in(0,1)];q=norm(V(.6,.8*s,0));t=np.linspace(0,1,40)[:,None].astype(F);p=lerp(a,b,t);p=p+q*(F(.075)*np.maximum(np.sin(np.pi*t),0)**F(.8))-V(0,0,1)*(F(.10)*np.sin(np.pi*t));o.append(chain(p,KG*.8,KW*.95,s+3))        # zwischen den Schellen
        v=V(.95,-.35*s,0) if n=='v' else V(.95,.30*s,0);S=AS[n,s,1];g=S.naechst(S.c+v);a,b=S.p(g-17,-.02,.048),S.p(g+17,-.02,.048);z0=1.36 if s>0 else 1.46;tt=np.linspace(-1,1,70)[:,None].astype(F);e=np.abs(tt)**F(2.4);m=(a+b)/2;m2=m+norm(v)*F(.10)
        p=(lerp(a,b,(tt+1)/2)*e+(m2+(b-a)*tt*F(.42))*(1-e))*V(1,1,0)+V(0,0,1)*(F(z0)+((a[2]+b[2])/2-F(z0))*e);o.append(chain(p,KG*.88,KW,s+9))
    return join(o)
@part('armketten_v','eisen','chest')
def _(): return armketten(VO,'v')
@part('armketten_h','eisen','spine')
def _(): return armketten(HI,'h')
# lange Kette aussen an der Bahre, mit Siegeln
YK=YB+.098
def seitenkette(s):
    o=[];y=lambda n:np.full(n,s*YK)
    for (x0,z0),(x1,z1),d,k in(((1.30,2.86),(.42,2.605),.075,1),((.42,2.605),(-.305,2.80),.11,2),((-.305,2.80),(-.66,2.665),.035,3),((2.06,2.665),(1.63,2.86),.05,4),((1.30,2.80),(.60,2.56),.12,5)):
        t=np.linspace(0,1,40);p=np.stack([lerp(x0,x1,t),y(40)*(1 if k!=5 else .985)+s*(.015 if k==5 else 0),lerp(z0,z1,t)-4*d*t*(1-t)],-1).astype(F);o.append(chain(p,KG,KW,k+s))
    return o
@part('bahrenketten','eisen','chest')
def _(): 
    o=seitenkette(1)+seitenkette(-1)
    for s in(-1,1):
        for x,z in((.60,2.545),(.375,2.500)): o.append(chain(np.array([(x,s*(YK+.004),z+.02),(x,s*(YK+.006),z-.085)],F),.052,.0080,3))
    return join(o)
@sdf('kettenhalter','eisen','chest',(-1.40,-.95,2.50),(2.20,.95,2.98),.0050)
def _(P):
    y=np.abs(P[:,1]);r=[]
    for x,z in((1.30,2.86),(1.63,2.86),(-.305,2.80),(2.06,2.65),(-.66,2.65),(.42,2.62)):
        q=np.stack([P[:,0]-F(x),y-F(YK),P[:,2]-F(z)],-1);r+= [torus(q@rot(90,0,0),.030,.010),cyl(q,(0,-.12 if z<2.8 else -.10,.0),(0,-.022,.0),.015,.004)]
    # Eisenbuegel vom Sarg ueber den Balken, traegt die Kette
    q=np.stack([P[:,0]+F(.305),y,P[:,2]],-1);r.append(np.maximum(kasten(q,(0,.725,2.86),(.052,.020,.155),.006),-F(1)));r.append(kasten(q,(0,.66,3.005),(.052,.085,.014),.006));r.append(nieten(q,[(0,.747,2.95),(-.03,.747,2.74),(.03,.747,2.74)],.014))
    return U(*r)+rostig(P)*F(.8)
SG=[(.60,2.375),(.375,2.330)]
@part('siegel','seal','chest')
def _():
    o=[]
    for s in(-1,1):
        for i,(x,z) in enumerate(SG): r=.080;o.append(place(mesh(lambda q:seal(q,r,i+s),(-r*1.4,-r*1.4,-.02),(r*1.4,r*1.4,.03),.0034*FD),(x,s*(YK+.012),z),basis((0,s,0))))
    return join(o)
@part('pergament','parch','chest')
def _(): return join([place(strip_paper(.052,.27+.07*((i+k)%2),i+k*3+s),V(x+(k-1)*.036,s*(YK+.004-.004*k),z-.04),basis((0,s,0),((k-1)*.05,0,1))) for s in(-1,1) for i,(x,z) in enumerate(SG) for k in(0,1,2)])
# ---------- Guertel, Riemen, Platten, Lumpenrock ----------
GN=norm(V(.29,0,.957));GC=V(1.03,0,1.560+BZ);GE=np.cross(V(0,1,0),GN)          # GE zeigt nach vorn, GN nach oben
def ring(B,a,o=0.,z=0.):
    """Punkt auf dem Rumpf in der Guertelebene, Winkel a (0 = vorn, + = links)"""
    a=np.atleast_1d(np.asarray(a,F));D=(np.cos(a)[:,None]*GE+np.sin(a)[:,None]*V(0,1,0)).astype(F);c=GC+GN*F(z)+V(B.dx,0,0);p=shoot(lambda P:RUM(P,B),np.tile(c,(len(a),1)),D,.75,70)
    return p+D*F(o),D
for B_,kn in((VO,'chest'),(HI,'hips')):
    lo,hi=V(B_.dx+.52,-.62,1.14),V(B_.dx+1.56,.62,1.78)
    def rumpfglatt(P,B=B_):
        q=(P-GC-V(B.dx,0,0));u=q@GE;v=q[:,1];a=np.arctan2(v,u);r=np.sqrt(u*u+v*v);return r-np.interp(a,GA,B.GR).astype(F),q@GN,a
    GA=np.linspace(-np.pi,np.pi,181).astype(F);p_=ring(B_,GA)[0]-GC-V(B_.dx,0,0);r_=np.sqrt((p_@GE)**2+p_[:,1]**2);k_=np.exp(-(np.arange(-8,9)/5.)**2);r_=np.convolve(np.r_[r_[-9:-1],r_,r_[1:9]],k_/k_.sum(),'valid');B_.GR=r_+.018;B_.rg=rumpfglatt
    def gu(P,B=B_,f=rumpfglatt):
        d,z,a=f(P);z=z+F(.012)*np.sin(a*2+B.seed)+F(.004)*noise(P,9);w=slab(np.abs(z)-F(.056),d-F(.014),.016,.006);w=np.minimum(w,slab(np.abs(np.abs(z)-F(.047))-F(.008),d-F(.024),.014,.005))
        z2=z+F(.115)+F(.03)*np.sin(a+1);w=np.minimum(w,slab(np.abs(z2)-F(.030),d-F(.020),.013,.005));return w+F(.0035)*fbm(P,16,4,3)
    sdf('guertel_'+B_.nm,'altleder',kn,lo,hi,.0046)(gu)
    def gn(P,B=B_,f=rumpfglatt):
        d,z,a=f(P);r=ln((P-GC-V(B.dx,0,0))*V(1,1,0));m=26;st=F(2*np.pi/m);af=(a-(np.floor(a/st)+F(.5))*st)*F(.42);d1=ell(np.stack([af,z,d-F(.032)],-1),(0,0,0),(.0145,.0145,.013));b=np.abs(af)
        sch=slab(np.abs(np.maximum(np.abs(a*F(.42))-F(.085),np.abs(z)-F(.075)))-F(.016),d-F(.040),.016,.006);dorn=slab(np.maximum(np.abs(z)-F(.010),np.abs(a*F(.42))-F(.085)),d-F(.052),.010,.004);return U(d1,sch,dorn)+rostig(P)*F(.8)
    sdf('guerteleisen_'+B_.nm,'eisen',kn,lo,hi,.0042)(gn)
# ================= TUCH =================
import hashlib
from scipy.ndimage import label as label_
def merk(key,fn):
    f=f'/tmp/ct_tuch_{key}_{hashlib.md5(_in.getsource(fn).encode()).hexdigest()[:8]}.npy'
    if os.path.exists(f): return np.load(f)
    r=fn();np.save(f+'.tmp.npy',r);os.replace(f+'.tmp.npy',f);return r
def koll(B,o,arme=True,beine=True):
    def f(P):
        d=RUM(P,B)
        if arme:
            for s in(1,-1): d=np.minimum(d,U(cap(P,B.SH[s],B.EL[s],.20,.15),cap(P,B.EL[s],B.WR[s],.185,.14)))
        if beine:
            for s in(1,-1): d=np.minimum(d,U(cap(P,B.HJ[s],B.KN[s],.29,.21),cap(P,B.KN[s],B.AN[s],.20,.15)))
        return d-F(o)
    return f
def saum(U_,T,seed,zack,tief,basis_=None,fein_=.02):
    """keep-Maske: lange spitze Zungen unten. basis_(u) = Ende ohne Zungen (0..1)"""
    p=np.stack([U_*zack,0*T,0*T],-1).astype(F);v=U_*zack+.9*noise(p,.55,seed);s=np.abs(v%1-.5)*2;s2=np.abs((v*2.7+.8*noise(p,1.3,seed+7))%1-.5)*2;b=tief*(.62*s**.8*(.45+.55*(.5+.5*noise(p,.7,seed+3)))+.25*s2+.20*(.5+.5*noise(p,1.9,seed+1)))+fein_*np.abs(noise(p,11,seed+2))+fein_*.5*np.abs(noise(p,34,seed+5))
    e=1. if basis_ is None else basis_(U_);return T<e-b
def loecher(U_,T,seed,zu,zv,ab=.62,von=.35):
    q=np.stack([U_*zu,T*zv,0*T],-1).astype(F);return (fbm(q,1.,3,seed)>ab)&(T>von)
def webe(Z,seed,amp=.006,fz=0.,fa=.010,quer_=False):
    n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));U_,T=g2(*Z.shape[:2]);a,b=(T,U_) if quer_ else (U_,T);p=np.stack([a*fz*.35,b*1.6,0*a],-1).astype(F);v=a*fz+1.3*noise(p,1.,seed+9);f=F(fa)*(2*np.sqrt(((v%1-.5)*2)**2+.05)-1)*sstep(-.5,.2,noise(p,1.4,seed+11))*sstep(.02,.25,b) if fz else 0   # Faltenwuerfe: runde Ruecken, enge Taeler
    return Z+n*(f+F(amp)*fbm(Z*V(1,1,.35),11,3,seed)+F(amp*.35)*noise(Z,36,seed+2))[...,None]
def glatt(Z,m,n=6):
    """glaettet die Schnittkanten, sonst Treppen aus dem Gitter"""
    ok=m[:-1,:-1]&m[1:,1:]&m[1:,:-1]&m[:-1,1:];I=np.arange(m.size).reshape(m.shape);q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1)[ok];e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]);k,c=np.unique(np.sort(e,1),axis=0,return_counts=True);k=k[c==1];v=Z.reshape(-1,3).copy()
    ct=np.bincount(k.ravel(),minlength=len(v)).astype(F)
    for _ in range(n):
        s=np.zeros_like(v);np.add.at(s,k[:,0],v[k[:,1]]);np.add.at(s,k[:,1],v[k[:,0]]);b=ct>0;v[b]=v[b]*F(.4)+s[b]/ct[b][:,None]*F(.6)
    return v.reshape(Z.shape)
def fertig(Y,k,seed,mask,th=.011,amp=.006,**kw):
    Z=webe(upgrid(Y,max(2,round(k/FD))),seed,amp,**kw);U_,T=g2(*Z.shape[:2]);m=mask(U_,T,Z);l_,n_=label_(m);g_=np.bincount(l_.ravel());g_[0]=0;m=g_[l_]>.02*g_.max();return sheet(glatt(Z,m),m,th)   # lose Fetzen weg
def teile(m,wahl):
    v,f=m;c=v[f].mean(1);return filt((v,f),lambda C:wahl(C))
# ---------- Bahrtuch: liegt quer ueber dem hinteren Sarg und haengt nur an den Seiten lang herab, hinten bleibt der Ruecken frei ----------
BX0,BX1=-.36,-1.70
def bahrtuch_():
    nu,nv=84,176;u,t=g2(nu,nv);a=u*(BX0-BX1);b=(t*2-1)*(2.70+.12*np.sin(u*5));h=np.clip(np.abs(b)-.80,0,1)
    X=np.stack([BX0-a-h*(.26+.20*u),b,3.215+ZL+.012*np.sin(a*19)+.055*h**.6*np.sin(a*17+1.6*np.sin(a*5+np.sign(b))+1.0*np.sin(b*2))],-1).astype(F);B=koll(HI,.045);L_=V(0,0,ZL)
    def f(P0): P=P0-L_;bs,d2,_=bahrsarg(P);return U(bs-F(.045),box(P,(.05,0,ZBk+.03),(2.115,.905,.110),.03),block(P)-F(.03),*[box(P,(x,y,(z0+z1)/2-.12),(a_-.03,b_-.03,(z1-z0)/2+.12),.02) for x,y,z0,z1,a_,b_ in ST[2:]],np.where(P0[:,2]<2.62+ZL,B(P0),F(1)))
    pin=((np.abs(b)<.30)&(np.arange(nu)[:,None]%4==0)).astype(F)
    return drape(X,pin,baked(f,(-3.0,-1.75,-.1),(.4,1.75,3.3),.028),seed=5,steps=340,iters=14,wind=(-.10,0,0),gust=.8,bendk=.06,fric=.25)
def bt_maske(U_,T,Z):
    s=np.abs(T-.5)*2;sg=np.sign(T-.5);a=U_*(BX0-BX1);p=np.stack([U_*7+sg*20,0*T,0*T],-1).astype(F);v=U_*8.5+sg*.3+.9*noise(p,.6,4);z1=np.abs(v%1-.5)*2;z2=np.abs((v*2.7)%1-.5)*2
    ende=np.interp(U_,[0,.10,.30,.60,1.],[.46,.60,.78,.93,.98])-(.62*z1**.85*(.30+.70*(.5+.5*noise(p,.8,6)))+.16*z2)*np.interp(U_,[0,.2,1],[.18,.24,.30])-.010*np.abs(noise(p,11,9))-.006*np.abs(noise(p,34,3))
    q=np.stack([s*22+sg*9,0*s,0*s],-1).astype(F);k=s*13+1.1*noise(q,.5,8);q2=np.stack([s*5+sg*3,0*s,0*s],-1).astype(F);kante=.02+(.13*(np.abs(k*.6%1-.5)*2)**1.3*(.2+.8*np.clip(.5+noise(q2,1.,17),0,1))+.05*np.abs(noise(q,2.3,5))+.012*np.abs(noise(q,9,6)))*np.minimum(s*2.2+.25,1);seite=(U_>kante)&(U_<1-kante*.8)
    q=np.stack([U_*6+sg*5,s*4.2,0*a],-1).astype(F);l=(fbm(q,1.,3,21)>.46)&(Z[...,2]<1.95);return (s<ende)&seite&~l
def bahrtuch(): return fertig(merk('bahr3',bahrtuch_),4,51,bt_maske,.013,.010,fz=9,fa=.012)
CAPZ=1.72
@part('bahrtuch_oben','purpur','capeA')
def _(): return teile(bahrtuch(),lambda C:C[:,2]>=CAPZ)
@part('bahrtuch_unten','purpur','capeB')
def _(): return teile(bahrtuch(),lambda C:C[:,2]<CAPZ)
# ---------- Tuch unter der Bahre, zwischen den Traegern ----------
def mitteltuch_():
    u,t=g2(64,56);x=.62-1.10*u;X=np.stack([x,.06*np.sin(u*2*np.pi*5.5+.8*np.sin(u*9))*(.5+.5*t)+.02*np.sin(u*40),2.575+ZL-1.13*t],-1).astype(F);return drape(X,(t<.02).astype(F),baked(lambda P:np.minimum(koll(VO,.03)(P),koll(HI,.05)(P)),(-.9,-.9,.7),(1.2,.9,2.5),.03),seed=3,steps=160,wind=(0,.5,0))
@part('mitteltuch','purpur','chest')
def _(): return fertig(merk('mitte2',mitteltuch_),4,61,lambda U_,T,Z:saum(U_,T,61,6.,.62)&~loecher(U_,T,62,7,5,.50),.011)
# ---------- Schultertuch: Umhang ueber den Buckel, Latz vorn ----------
def umhang_(B=VO,L=2.45):
    def lauf():
        nu,nv=66,74;u,t=g2(nu,nv);y=(u*2-1)*1.12;x=1.64-L*t-.10*(np.abs(y)/1.12)**2*(t<.3);X=np.stack([x+B.dx,y,2.412+.010*np.sin(y*17+t*4)-.05*np.maximum(np.abs(y)-.4,0)],-1).astype(F);pin=((np.abs(y)<.30)&(np.abs(x-1.20)<.12)).astype(F)
        k=koll(B,.028);f=lambda P:np.minimum(np.minimum(k(P),F(2.430)-P[:,2]+F(0)),near(P,cap(P,B.HO-V(.05,0,0),B.HO+V(.05,0,0),.2,.2),lambda p:ell(p,B.HO+V(.0,0,.02),(.27,.21,.25)),9)-F(.01))
        return drape(X,pin,baked(f,(B.dx-.6,-1.25,.4),(B.dx+2.4,1.25,2.60),.028),seed=9+B.seed,steps=300,iters=14,wind=(-.35,0,0),bendk=.07,fric=.45)
    return lauf
def umhang_v(): return umhang_(VO)()
def umhang_h(): return umhang_(HI,1.08)()
def um_maske(sd,L):
    def m(U_,T,Z):
        s=np.abs(U_*2-1);e=lambda u:np.interp(np.abs(u*2-1),[0,.55,.8,1.],[.99,.97,.80,.66]);k=saum(U_,T,sd,7.,.36,e);p=np.stack([T*11,0*T,0*T],-1).astype(F);v=T*9+.9*noise(p,.6,sd+(3 if 0 else 1));seite=s<1-(.17*np.abs(v%1-.5)*2+.05*np.abs(noise(p,5,sd))+.03*np.abs(noise(p,18,sd+3)))
        vorn=T>.03+.05*np.abs(noise(np.stack([U_*12,0*T,0*T],-1).astype(F),1.,sd));return k&seite&vorn&~loecher(U_,T,sd+4,7,7,.52,.45)
    return m
@part('umhang_v','purpur','chest')
def _(): return fertig(merk('umv2',umhang_v),5,31,um_maske(31,2.05),.012,fz=15,fa=.010)
@part('umhang_h','purpur','spine')
def _(): return fertig(merk('umh2',umhang_h),5,37,um_maske(37,1.22),.013,fz=15,fa=.016)
# ---------- Zwei Tuchbahnen kreuzweise um den Oberkoerper des hinteren Traegers, hinten verknotet ----------
def bahn(a,z,br,off,ver,seed,nv=22,falt=3.2,tiefe=.016):
    """Tuchbahn um den Rumpf: Winkel a (Grad, 180 = hinten, + = links), Hoehe z der Mitte, Breite br, Abstand off; ver = Versatz der Falten"""
    n=len(a);s=np.linspace(-1,1,nv);mz=lambda z_:V(HI.dx,0,0)+V(1,0,0)*F(1.03+.27*(z_-1.46))
    m=[]
    for i in range(n):
        d=V(np.cos(a[i]),np.sin(a[i]),0);o=[];dz=np.gradient(z)[i];da=np.gradient(a)[i]*.42;q=np.array([dz,-da]);q=q/np.linalg.norm(q)*(1 if da<0 else -1)      # quer zur Bahn: (seitlich, hoch)
        for x in s: zz=z[i]+q[1]*x*br[i]/2*(-1 if q[1]<0 else 1);aa=a[i]+q[0]*x*br[i]/2/.42*(-1 if q[1]<0 else 1);o.append((aa,zz))
        m.append(o)
    m=np.array(m);aa,zz=m[...,0].ravel(),m[...,1].ravel();O=np.stack([HI.dx+1.03+.27*(zz-1.46),0*zz,zz],-1).astype(F);D=np.stack([np.cos(aa),np.sin(aa),0*aa],-1).astype(F);p=shoot(lambda P:RUM(P,HI),O,D,.8,70)
    X=p.reshape(n,nv,3)
    for _ in range(5): X[1:-1]=(X[:-2]+X[1:-1]*2+X[2:])/4;X[:,1:-1]=(X[:,:-2]+X[:,1:-1]*2+X[:,2:])/4       # Tuch spannt ueber die Mulden
    u=np.linspace(0,1,n)[:,None];w=s[None];f=np.sin(w*np.pi*falt+ver+1.6*np.sin(u*5+ver))*.6+np.sin(w*np.pi*falt*1.9+2*ver+u*7)*.4;h=(off[:,None]+tiefe*(f+1)*np.sqrt(np.clip(1-w**2,0,1)+.15)+.018*(1-w**2))
    q=X-O.reshape(n,nv,3);tief=np.maximum(-RUM(X.reshape(-1,3).astype(F),HI).reshape(n,nv)*-1,-9)
    d=RUM(X.reshape(-1,3).astype(F),HI).reshape(n,nv);h=np.maximum(h-np.maximum(d,0),0)+np.maximum(-d,0);return (X+D.reshape(n,nv,3)*h[...,None]).astype(F)
_g=np.radians
def _verl(L,n=150): k=np.linspace(0,1,len(L));u=np.linspace(0,1,n);from scipy.interpolate import PchipInterpolator as PI_;return [PI_(k,[l[i]*(.86 if i==2 else 1) for l in L])(u).astype(F) for i in range(4)]
# (Winkel, Hoehe, Breite, Abstand)
S1=[(300,1.78,.20,.012),(265,1.98,.25,.012),(235,1.99,.27,.014),(205,1.87,.25,.016),(180,1.74,.22,.020),(155,1.63,.21,.018),(125,1.56,.22,.014),(90,1.55,.24,.012),(50,1.60,.22,.012)]        # rechte Schulter -> linke Huefte
S2=[(60,1.80,.20,.014),(95,1.86,.23,.014),(130,1.80,.24,.016),(158,1.73,.22,.026),(180,1.68,.21,.036),(205,1.61,.22,.024),(235,1.55,.24,.014),(270,1.54,.24,.012),(310,1.58,.22,.012)]        # linke Flanke -> rechte Huefte
def schaerpe(L,seed,ver,fr):
    a,z,b,o=_verl(L);Y=bahn(_g(a),z,b,o,ver,seed)
    def m(U_,T,Z):
        q=np.stack([U_*30,0*T,0*T],-1).astype(F);e=.05+.05*np.abs(noise(q,1.,seed))+.03*np.abs(noise(q,4,seed+1));return ((T>e) if fr else (T>e*.6))&(T<1-e)
    return fertig(Y,4,seed,m,.012,.006)
@part('schaerpe1_h','purpur','spine')
def _(): return schaerpe(S1,81,.4,1)
@part('schaerpe2_h','purpur','spine')
def _(): return schaerpe(S2,83,2.1,1)
# zerfetztes Huefttuch unter der Schaerpe, kurz
def hueft_():
    nu,nv=84,30;u,t=g2(nu,nv);a=_g(100+165*u);P0,D=ring(HI,a[:,0],.045,.02);L=np.interp(u,[0,.12,.5,.88,1.],[.50,.36,.34,.36,.56])
    X=P0[:,None]+(D*V(1,1,.1))[:,None]*(.10*t+.022*np.sin(u*46+2*np.sin(u*9))*(.15+t))[...,None].astype(F)-V(0,0,1)*(L*t)[...,None].astype(F);return drape(X.astype(F),(t<.04).astype(F),baked(koll(HI,.060),(HI.dx-.1,-1.,.1),(HI.dx+2.1,1.,1.8),.028),seed=4,steps=170,iters=12,wind=(-.2,0,0),bendk=.05)
@part('huefttuch_h','purpur','hips')
def _(): return fertig(merk('hueft',hueft_),4,87,lambda U_,T,Z:saum(U_,T,87,9.,.55),.012,fz=9,fa=.010)
KNO=[None]
def knoten_ort():
    if KNO[0] is None: p=shoot(lambda P:RUM(P,HI),V(HI.dx+1.03+.27*.25,0,1.70)[None],V(-1,.0,0)[None],.8,70)[0];KNO[0]=p+V(-.062,0,0)
    return KNO[0]
@sdf('knoten_h','purpur','spine',(HI.dx+.25,-.24,1.46),(HI.dx+1.05,.24,1.94),.0040)
def _(P):
    c=knoten_ort();q=(P-c)@rot(28,0,0);y,z=q[:,1],q[:,2];d=ell(q,(0,0,0),(.066,.088,.070));r=np.sqrt((y/F(1.25))**2+z*z);w=np.arctan2(z,y)
    d=smin(d,smin(ell(q,(.010,.095,.030),(.045,.075,.055)),ell(q,(.010,-.095,-.030),(.045,.075,.055)),.02),.02)                                   # Tuch laeuft in den Knoten
    ring_=np.sqrt((q[:,0]*F(.8)+F(.012))**2+(y+F(.012))**2)-F(.074);d=smin(d,np.maximum(np.sqrt((q[:,0]+F(.012))**2*F(.8)+z**2)-F(.080),np.abs(y+F(.30)*z)-F(.036)),.008)      # Schlinge quer darueber
    return (d+F(.0055)*np.sin(z*95+y*40+F(3)*noise(P,9,3))+F(.004)*noise(P,24,4))*F(.85)
def zipfel_():
    o=[];c=knoten_ort()
    for k,(y0,L,g) in enumerate(((.035,.34,8),(-.045,.42,-10))):
        nu,nv=16,34;u,t=g2(nu,nv);w=(u-.5)*(.05+.13*np.minimum(t*3,1));a=_g(g);X=np.stack([c[0]-.045-.03*np.sin(np.pi*t)+.018*np.sin(u*9+k)*np.minimum(t*4,1),c[1]+y0+w*np.cos(a)+np.sin(a)*t*L,c[2]-.02-t*L*np.cos(a)+w*np.sin(a)],-1).astype(F)
        o.append(drape(X,(t<.06).astype(F),baked(koll(HI,.075,False),(HI.dx-.1,-.6,.9),(HI.dx+1.2,.6,2.),.025),seed=11+k,steps=120,iters=12,wind=(-.25,0,0),bendk=.08))
    return np.stack(o)
@part('knotenzipfel_h','purpur','spine')
def _(): Z=merk('zipfel',zipfel_);return join([fertig(Z[k],4,91+k,lambda U_,T,Z_,k=k:saum(U_,T,91+k,2.6,.34),.012) for k in(0,1)])

def frei(Z,B):
    """Latz endet vor den Armen"""
    p=Z-V(B.dx,0,0);n=F(.05)*noise(Z,9,3)+F(.02)*noise(Z,30,4);return (np.abs(p[...,1])<F(.44)+n)|(p[...,2]>F(2.26)+n)|(p[...,0]>F(1.80)+n)
def latz_(B,sd):
    def lauf():
        nu,nv=78,46;u,t=g2(nu,nv);w=u*2-1;c=np.cos(w*np.pi/2)
        kr_=(.72 if B is VO else .55);k0=np.stack([1.44+kr_*c**.75,.40*np.sin(w*np.pi/2),2.375-(.60 if B is VO else .44)*c**2.6],-1);k1=np.stack([1.50+(.34 if B is VO else .26)*c,.45*np.sin(w*np.pi/2),1.92-.68*c**.8],-1);X=k0*(1-t[...,None])+k1*t[...,None]
        X[...,0]+=.10*np.sin(np.pi*t)*c;f=.034*np.sin(t*2*np.pi*4.2+.6*np.sin(w*3))*np.maximum(c,0)**.4*np.minimum(t*6,1);X[...,0]+=f*.8;X[...,2]+=f*.5;X=(X+np.array([B.dx,0,0])).astype(F)
        pin=((t<.03)&(np.arange(nu)[:,None]%3==0)|(t<.25)&(np.abs(w)>.88)).astype(F);k=koll(B,.030);J=lambda P:ell(P,B.HO+B.HR@V(3,0,-11 if B is VO else -6)*F(KSK),(.22,.17,.18))-F(.02)
        return drape(X,pin,baked(lambda P:np.minimum(k(P),J(P)),(B.dx+.7,-1.1,.7),(B.dx+2.4,1.1,2.60),.025),seed=sd,steps=80,iters=14,bendk=.10,fric=.5)
    return lauf
def latz_v(): return latz_(VO,3)()
def latz_h(): return latz_(HI,8)()
@part('latz_v','purpur','chest')
def _(): return fertig(merk("lav4",latz_v),5,43,lambda U_,T,Z:frei(Z,VO)&saum(U_,T,43,10.,.34)&~loecher(U_,T,45,9,3,.55,.5),.013,fz=5.5,fa=.026,quer_=True)
@part('latz_h','purpur','spine')
def _(): return fertig(merk('lah2',latz_h),5,47,lambda U_,T,Z:frei(Z,HI)&saum(U_,T,47,9.,.40)&~loecher(U_,T,48,9,3,.52,.5),.013,fz=5.5,fa=.026,quer_=True)
# ---------- Lumpenrock mit Platten und Riemen ----------
def rock_(B):
    def lauf():
        nu,nv=150,40;u,t=g2(nu,nv);a=(u*2-1)*np.pi;P0,D=ring(B,a[:,0],.036,-.060);L=np.interp(np.abs(a),[0,.9,1.6,2.4,np.pi],[.66,.50,.58,.95,1.0]);fa=np.sin(a*17+1.5*np.sin(a*5+B.seed))
        X=P0[:,None]+(D*V(1,1,.15))[:,None]*(.16*t+.030*fa*(.2+t))[...,None].astype(F)-V(0,0,1)*(L*t)[...,None].astype(F);return drape(X.astype(F),(t<.03).astype(F),baked(koll(B,.026,False),(B.dx-.1,-1.,.1),(B.dx+2.1,1.,1.8),.028),seed=B.seed+2,steps=200,iters=12,closed=True,wind=(-.25,0,0),bendk=.05)
    return lauf
def rock_v(): return rock_(VO)()
def rock_h(): return rock_(HI)()
PL=[(0,.085,.74,0),(33,.115,.36,1),(-33,.115,.36,1),(62,.120,.37,1),(-62,.120,.37,1),(17,.055,.46,0),(-17,.055,.42,0),(93,.115,.38,1),(-93,.115,.38,1),(122,.058,.50,0),(-122,.058,.46,0),(146,.115,.35,1),(-146,.115,.35,1),(170,.056,.64,0),(-168,.056,.60,0),(78,.05,.46,0),(-78,.05,.50,0),(48,.05,.40,0),(-48,.05,.44,0)]
def rockplatten(B,Y,was):
    o=[];r=np.random.default_rng(3+B.seed);nu,nv=Y.shape[:2];co=Y.mean(0)
    for i,(g,w,L,ei) in enumerate(PL):
        L=L*r.uniform(.92,1.06);g=g+r.uniform(-3,3);j=(np.radians(g)/np.pi+1)/2*(nu-1);dn=max(2,int(w/ (2*np.pi*.5/nu)));js=[int(k)%nu for k in np.arange(j-dn,j+dn+1)];S=Y[js];arc=np.r_[0,np.cumsum(ln(np.diff(S.mean(0),axis=0)))];k=int(np.searchsorted(arc,L));k=min(k,nv-1)
        c0=(GC+V(B.dx,0,0));aus=norm(np.cos(np.radians(g))*V(1,0,0)+np.sin(np.radians(g))*V(0,1,0));h0=(S[:,:3]-c0)@aus;hk=(S[:,max(k-6,1):k+1]-c0)@aus
        p0,_D=ring(B,[np.radians(g)],.060,-.035);p0=p0[0];z1=p0[2]-L*.97;d1=max(float(hk.max())+.028,float((p0-c0)@aus)+.02);mid=float(((S[:,k//2]-c0)@aus).max())+.030;t0=float((p0-c0)@aus);d1=max(d1,2*mid-t0)
        q=np.cross(V(0,0,1),aus);lat=float((p0-c0)@q);p1=c0*V(1,1,0)+aus*d1+q*lat*1.03+V(0,0,z1);y=norm(p0-p1);LL=ln(p0-p1);R=basis(norm(aus-y*(aus@y)),y);m=(p0+p1)/2;f=1.12
        if ei: vs=[(-w*.92,LL/2),(-w*f,-LL*.33),(-w*.66,-LL/2),(w*.66,-LL/2),(w*f,-LL*.33),(w*.92,LL/2)]
        else: vs=[(-w*.95,LL/2),(-w*1.0,-LL*.42),(-w*.3,-LL/2),(w*.25,-LL*.47),(w*1.0,-LL*.40),(w*.95,LL/2)]
        lo,hi=(-w*1.4,-LL*.56,-.05),(w*1.4,LL*.56,.07)
        if ei:
            if was=='platte': fn=lambda q:plate(q,vs,.020,.55,.024,.018,.006,.006,i)[0]+blechhaut(q+V(i,0,0),i)*F(.6)
            elif was=='eisen': fn=lambda q:np.minimum(plate(q,vs,.020,.55,.024,.018,.006,.006,i)[1],rivets(q,walk(vs,.13,.013),.0125,.55,.016))+rostig(q+V(i,0,0))*F(.7)
            else: fn=lambda q:slab(np.maximum(np.abs(q[:,0])-F(w*.55),np.abs(q[:,1]-F(LL/2-.02))-F(.055)),q[:,2]-F(.006),.016,.005)+F(.003)*fbm(q+V(i,0,0),18,3)
        else:
            if was=='platte': continue
            if was=='eisen': fn=lambda q:rivets(q,[(0,LL/2-.07-.115*k) for k in range(int((LL-.10)/.115))],.0125,0,.016)
            else: fn=lambda q:(lambda d2:slab(d2+F(.012)*noise(q+V(i,0,0),16),q[:,2]+F(.010)*np.sin(q[:,1]*9+i),.012,.004)-F(.004)*np.exp(-((d2+F(.014))/F(.004))**2)+F(.0035)*fbm(q+V(i,0,0),18,4))(poly(q[:,0],q[:,1],vs))
        o.append(place(mesh(fn,lo,hi,.0042*FD),m,R))
    return join(o)
for B_,fn_,kn in((VO,rock_v,'skirtF'),(HI,rock_h,'skirtB')):
    n=B_.nm
    fig.part('rock_'+n,'grabtuch',kn)(lambda fn_=fn_,n=n,B=B_:fertig(merk('rock2'+n,fn_),4,71+B.seed,lambda U_,T,Z:saum(U_,T,71+B.seed,15.,.46,None,.03)&~loecher(U_,T,73+B.seed,22,4,.50,.45),.012))
    for was,mat in(('platte','platte'),('eisen','eisen'),('leder','altleder')): fig.part(f'rock{was}_{n}',mat,kn)(lambda fn_=fn_,n=n,B=B_,was=was:rockplatten(B,merk('rock2'+n,fn_),was))
# ---------- Bahre absenken, Wurfarm kippen ----------
BAHRE=set('bahrenbalken bahreneisen bahrsarg bahrsargrand block blockrand staender staendereisen kerzen docht flammen kaefig kaefigschaedel spannseil bahrenketten kettenhalter siegel pergament'.split());ARMTEILE=set('armknochen armringe armseile sarg sargbeschlag sargglut sargfeuer'.split())
def _schieb(fn,kipp):
    def f(): v,t=fn();return ((kippe(v) if kipp else v)+V(0,0,ZL)).astype(F),t
    return f
fig.jobs[:]=[(n,m,b,_schieb(fn,n in ARMTEILE)) if n in BAHRE or n in ARMTEILE else (n,m,b,fn) for n,m,b,fn in fig.jobs];assert (BAHRE|ARMTEILE)<={j[0] for j in fig.jobs}
def zurueck(P): return ((np.asarray(P,F)-V(0,0,ZL)-AX0)@rot(0,TILT,0)+AX0).astype(F)          # Baupunkt des Wurfarms -> eigene Koordinaten (fuer das Malen)
def parts(only=None): return fig.build(only=only)
_b=dict(target=(0,0,(750-471)/138),span=1000/138*.8,el=1,lens=200)
CLOSE={'blatts':dict(_b,az=90),'blattv':dict(_b,az=0),'blatth':dict(_b,az=180),'blattr':dict(_b,az=-90),'schraeg':dict(target=(0,0,1.75),span=5.2,az=35,el=14),'schraegh':dict(target=(0,0,1.75),span=5.2,az=145,el=16),'von50':dict(target=(0,0,1.6),span=6.2,az=32,el=50),
 'armnah':dict(target=(1.7,.7,2.1),span=1.6,az=62,el=2),'beinnah':dict(target=(1.0,0,.7),span=1.9,az=62,el=6),'kopfnah':dict(target=(1.85,0,2.3),span=1.1,az=20,el=-2),'hintenah':dict(target=(-.7,.6,2.0),span=1.8,az=70,el=2),'ruecken':dict(target=(-1.4,0,1.8),span=2.4,az=180,el=5),'sargnah':dict(target=(-1.1,0,3.4),span=2.2,az=60,el=32),'kaefignah':dict(target=(1.9,0,3.0),span=1.7,az=25,el=12)}
# ---------- Gelenke an den echten Gelenkmitten. itemR, itemL, skirtF und die Vorderbeine (arm*) haengen an chest (an der Bahre), nicht an Hand oder Huefte ----------
_t=lambda v:tuple(round(float(x),3) for x in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',_t(V(DX+.96,0,1.42+BZ))),'spine':('hips',(0.,0.,2.62+ZL)),'chest':('spine',(1.20,0.,2.05+BZ)),'neck':('chest',_t(NA)),'head':('neck',_t(NB)),'jaw':('head',_t(VO.HO+VO.HR@V(-.1,0,-2.4)*F(KSK))),
 'itemR':('chest',_t(AX0+V(0,0,ZL))),'itemL':('chest',((KX0+KX1)/2,0.,2.77+ZL)),'capeA':('chest',(-1.40,0.,2.80+ZL)),'capeB':('capeA',(-1.40,0.,CAPZ)),'skirtF':('chest',_t(GC+GN*F(-.05))),'skirtB':('hips',_t(GC+GN*F(-.05)+V(DX,0,0)))}
for s,k in((1,'L'),(-1,'R')):
    JOINTS.update({'arm'+k:('chest',_t(VO.HJ[s])),'fore'+k:('arm'+k,_t(VO.KN[s])),'hand'+k:('fore'+k,_t(VO.AN[s])),'thigh'+k:('hips',_t(HI.HJ[s])),'shin'+k:('thigh'+k,_t(HI.KN[s])),'foot'+k:('shin'+k,_t(HI.AN[s]))})

# ---------- Spiel: 82 % der Bauhoehe, vier Beine (arm*/skirtF = vorderer Traeger, thigh*/skirtB = hinterer) ----------
MASS=.82
def _fest(b): return lambda P:{b:np.ones(len(P))}
def _rock(oben,rock,beinL,beinR,gelenk):
    def g(P):
        t=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));z0=JOINTS[gelenk][1][2]*MASS;d=t(z0+.06,z0-.42,P[:,2]);s=t(-.10,.10,P[:,1]);k=.6*d*t(0,.10,np.abs(P[:,1])+.02)
        return {oben:1-d,rock:d-k,beinL:k*s,beinR:k*(1-s)}
    return g
JOINTS['coffin']=('itemR',_t(kippe(V((SLO[0]+SHI[0])/2,0,(SLO[2]+SHI[2])/2))+V(0,0,ZL)))
SPIEL=dict(tris=96000,teile={**{t:dict(gewicht=_fest('coffin')) for t in 'sarg sargbeschlag sargglut'.split()},**{t:dict(gewicht=_fest('coffin'),keep=6.,klein=.0,durch=True) for t in ('sargfeuer',)},**{t:dict(gewicht=_fest('chest')) for t in 'bahrenbalken bahreneisen block blockrand staendereisen kerzen docht flammen spannseil armschellen_v armketten_v bahrenketten kettenhalter siegel pergament guertel_v guerteleisen_v mitteltuch haut_ober_v wunde_ober_v bahrsarg bahrsargrand staender umhang_v latz_v'.split()},
    **{t:dict(gewicht=_fest('spine')) for t in 'haut_ober_h schaedel_h kiefer_h rachen_h armschellen_h armketten_h wunde_ober_h umhang_h latz_h schaerpe1_h schaerpe2_h knoten_h knotenzipfel_h'.split()},**{t:dict(gewicht=_fest('hips')) for t in('guertel_h','guerteleisen_h','huefttuch_h')},
    **{t+'_v':dict(gewicht=_rock('chest','skirtF','armL','armR','skirtF')) for t in('rock','rockplatte','rockeisen','rockleder')},**{t+'_h':dict(gewicht=_rock('hips','skirtB','thighL','thighR','skirtB')) for t in('rock','rockplatte','rockeisen','rockleder')}})
