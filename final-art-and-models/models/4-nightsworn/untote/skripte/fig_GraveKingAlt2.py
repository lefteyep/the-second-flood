"""HE_GraveKing, Hadrek Aschenkron, Grabkoenig: Skelettkoenig in schwerem Grabsilber. Offene Gruft mit Kerzen am Ruecken, Hammer aus einem Grabstein."""
from untot import *
H=2.9;FORMAT=(1120,1200)
fig=Fig('GraveKing');part=fig.part
KH=2.35                                                # grosse Figur: groberes Gitter, gleiche Dichte je Bildpunkt
def sdf(n,m,b,lo,hi,h,slack=0.): return fig.sdf(n,m,b,lo,hi,h*KH,slack)
MATS={'iron':dict(a='#828690',b='#4E515A',rough=.38,metal=.92,f=13,bump=.4,bf=80,edge='#BEC1C4',ew=.9,dirt='#15120F',dw=.85,rust=.22),
 'cloth':dict(a='#5D4B68',b='#382D40',stain=.50,rough=.88,metal=0,f=6,bump=.35,bf=300,edge='#9A83A4',ew=.4,dirt='#171019',dw=.6,sheen=.35,team=1),
 'paint':dict(a='#6B5276',b='#46384E',rough=.5,metal=0,f=10,bump=.4,bf=60,edge='#9B8A78',ew=.9,dirt='#120E12',dw=.9,chip='#3A3431',team=1),
 'krone':dict(a='#9C9482',b='#4F4A3E',rough=.32,metal=1,f=26,bump=.3,bf=110,edge='#EBE3CC',ew=.9,dirt='#14100A',dw=1.),
 'grabstein':dict(a='#7E7F80',b='#4B4D52',rough=.78,metal=0,f=5,bump=1.2,bf=55,edge='#B0AFA8',ew=.7,dirt='#17171A',dw=.95),
 'gruft':dict(a='#565A64',b='#30333B',rough=.72,metal=0,f=6,bump=1.,bf=55,edge='#93969C',ew=.8,dirt='#101013',dw=.9),
 'saeule':dict(a='#A79F8C',b='#6C6557',rough=.6,metal=0,f=9,bump=.6,bf=90,edge='#CFC7B2',ew=.6,dirt='#1C1812',dw=.95)}
# ---------- Masse ----------
HO=(.055,0,2.455);SK=.0126;HK=SK/.0095
SH,SR=(-.01,.385,2.09),(-.01,-.385,2.09)
EL_,ER=(.055,.590,1.640),(-.010,-.690,1.690)
HIP,KN,AN=(0,.170,1.42),(.045,.235,.800),(-.025,.275,.160)
# Hammer: Achse, Griffpunkte
GL,GR_=V(.480,.150,1.290),V(.480,-.400,1.735);HD=norm(GR_-GL);HS=1.62
HF=np.stack([norm(np.cross(HD,(1,-.18,.04))),HD,np.cross(norm(np.cross(HD,(1,-.18,.04))),HD)],-1).astype(F)    # x quer, y Stiel, z vorn
FL=hand_frame((.75,-.62,-.25),HD,(.0,-.5,-.8));FRr=hand_frame((.86,.42,.10),HD,(.0,-.5,-.8))
GP=V(.078,0,.026)*HS;WL,WRr=GL-FL@GP,GR_-FRr@GP
ZT=[1.08,1.30,1.45,1.56,1.68,1.82,1.96,2.08,2.18,2.27]
AT=[.300,.265,.238,.225,.235,.262,.285,.268,.205,.150];BT=[.360,.335,.298,.280,.295,.340,.375,.365,.285,.170]
SEC=np.array([(1.05,0),(.93,.42),(.56,.86),(0,1.0),(-.62,.86),(-.96,.42),(-.96,-.42),(-.62,-.86),(0,-1.0),(.56,-.86),(.93,-.42)])*.95
def bod(P,o=0.):
    z=P[:,2];a=np.interp(z,ZT,AT).astype(F);b=np.interp(z,ZT,BT).astype(F);return (poly(P[:,0]/a,P[:,1]/b,SEC)-F(.05))*np.minimum(a,b)*F(.93)-F(o)
def shell(d,th): return np.maximum(d,-(d+F(th)))
# ---------- Gravur und Sargdeckel-Platte ----------
def lancet(x,y,w,h):
    """Spitzbogen: Breite 2w, unten h, Bogenansatz bei 0"""
    a=np.abs(x);return np.maximum(np.where(y>0,np.sqrt((a+F(w))**2+y*y)-F(2*w),a-F(w)),-y-F(h))
def vine(s,t,per,amp,dot=1):
    """Rankenlinie laengs s mit Schnecken"""
    k=np.round(s/F(per/2)-.5);sg=1-2*np.mod(k,2);s0=(k+F(.5))*F(per/2);d=np.abs(t-F(amp)*np.sin(s*F(2*np.pi/per)))*F(.72)
    r=np.sqrt((s-s0)**2+(t+sg*F(amp*.15))**2);return np.minimum(d,np.minimum(np.abs(r-F(amp*.52)),np.maximum(r-F(amp*.16),0) if dot else np.abs(r-F(amp*.56))))
def groove(e,n,w,dp): return np.maximum(e-F(w),-n-F(dp))      # n = Abstand zur Oberflaeche
def lid(q,vs,th=.011,R=0,rim=.020,lift=.022,bev=.06,crease=.0,seed=0,wear=.0026,dent=.0030,eng=None,pat=None,flu=None):
    """echter Sargdeckel: Schraegen ringsum, Mittelfeld erhoeht. Gibt (Platte, Rand, (u,y,n,d))"""
    u,y,n=curved(q,R);d=poly(u,y,vs);w=max(abs(v[0]) for v in vs)
    n=n-F(lift)*np.clip((-d-F(rim))/F(bev),0,1)-F(crease)*(1-np.minimum(np.abs(u)/w,1))-F(dent)*noise(q,9,seed)
    if flu: k=u/F(flu[0]);n=n-F(flu[1])*np.sqrt(np.clip(1-(2*(k-np.floor(k))-1)**2,0,1))*sstep(rim*1.2,rim*1.9,-d)*(1 if len(flu)<3 else sstep(flu[2],flu[2]-.03,y))
    dw=d+F(wear)*np.maximum(fbm(q,32,3,seed+3),-.1)*2;t=n-F(th/2)
    b=slab(dw+F(.003),n,th/2,th*.3);g=groove(np.abs(d+F(rim*1.55)),t,.0040,.0050);g=np.minimum(g,groove(np.abs(d+F(rim+bev*.96)),t,.0036,.0040))
    if pat is not None: g=np.minimum(g,groove(np.maximum(pat(u,y),d+F(rim*1.9)),t,.0036,.0045))
    b=np.maximum(b,-g)+F(.0004)*fbm(q,85,2,seed+5)
    e=np.abs(dw+F(rim/2));r=slab(e-F(rim/2),n,th/2+.006,.0035);r=np.maximum(r,-groove(np.abs(e),n-F(th/2+.006),.0016,.0022))
    return b*F(.92),r+F(.0005)*fbm(q,48,3,seed+6),(u,y,n,d)
def ranke(s_,t_,per,amp,n,L):
    """aufgelegte Silberranke"""
    return slab(np.maximum(vine(s_,t_,per,amp,0)-F(.0030),np.abs(s_)-F(L)),n,.0050,.002)
def onlid(q,vs,pts,r,R,off): return rivets(q,pts,r,R,off)

def glatt(X,m,it=14):
    """Treppen am Rissrand glaetten: Randpunkte auf den Mittelwert ihrer Randnachbarn ziehen. Gibt (X, Maske)"""
    from scipy.ndimage import uniform_filter,binary_opening
    m=binary_opening(m,np.ones((3,3)),border_value=0)|(m&(np.indices(m.shape).min(0)<2));z=np.pad(m,1,mode='edge');i=np.ones_like(m)
    for a in(-1,0,1):
        for b in(-1,0,1): i&=z[1+a:z.shape[0]-1+a,1+b:z.shape[1]-1+b]
    e=(m&~i);w=e.astype(F);n=uniform_filter(w,3,mode='constant')*9;X=X.copy()
    for _ in range(it):
        s_=np.stack([uniform_filter(X[...,k]*w,3,mode='constant')*9 for k in range(3)],-1);X[e]=lerp(X[e],(s_[e]/n[e][:,None]),F(.55)).astype(F)
    return X.astype(F),m
def cloth(X,pin,col,k,seed,th=.0030,**kw):
    q={a:kw.pop(a) for a in('side','bot','holes') if a in kw};Z=finish(drape(X,pin,col,seed=seed,**kw),k,seed);return sheet(*glatt(Z,rag(Z.shape[0],Z.shape[1],seed,**q)),th)
# ---------- Kopf ----------
@sdf('schaedel','bone','head',(-.09,-.125,2.28),(.20,.125,2.63),.0007)
def _(P): return skull(HO,SK)(P)
@sdf('hals','bonedark','neck',(-.16,-.10,2.10),(.09,.10,2.44),.0022)
def _(P): return U(*[vertebra(P,(-.030,0,2.14+k*.042),rot(0,6-k*3,0),1.5) for k in range(7)])
def helm(P):
    q=(P-V(*HO))/F(HK);x,y,z=q.T;w=F(.0014)*fbm(P,24,3,5)
    d=poly(y,z+F(.012),coffin(.200,.312,.50,.80,.37));s=poly(x,z,[(.104,-.128),(.120,.030),(.070,.120),(-.03,.140),(-.100,.080),(-.118,-.02),(-.102,-.095),(-.150,-.170),(-.05,-.175),(.045,-.168)]);t=poly(x,y,[(.134,.0),(.100,.054),(.015,.103),(-.07,.090),(-.126,.038),(-.126,-.038),(-.07,-.090),(.015,-.103),(.100,-.054)])
    return (smax(smax(d,s,.007),t,.008)+w)*F(HK)
def hq(P): return (P-V(*HO))/F(HK)
def face(P):
    """Oeffnung: Augen breit, nach unten schmal wie ein Sarg"""
    q=hq(P);a=poly(q[:,1],q[:,2]+F(.050),coffin(.116,.186,.80,.34,.27));return np.maximum(a,-(q[:,0]-F(.030)))*F(HK)
@sdf('helm','iron','head',(-.17,-.17,2.20),(.24,.17,2.68),.0011)
def _(P):
    d=helm(P);q=hq(P);x,y,z=q.T;g=groove(np.maximum(vine(z,np.abs(y)-F(.052)+0*x,.052,.0085)*F(HK),np.where((z<.03)&(x<.092)&(z>-.13),-1,1)*F(1.)),d,.0014,.0026)
    sd=groove(np.maximum(np.minimum(vine(z+.02,x+F(.028),.062,.015),np.minimum(np.abs(x+F(.052)),np.abs(x+F(.004))))*F(HK),np.where((z<.03)&(z>-.13)&(np.abs(y)>.055),-1.,1.)),d,.0022,.0036)
    atm=lancet((np.mod(x-.03,.020)-.010),z+F(.105),.0045,.016)*F(HK);atm=np.maximum(atm,np.where((x>.03)&(x<.095)&(np.abs(y)>.04),-1.,1.))   # Atemschlitze
    dd=d-F(.006)*np.exp(-(y/.007)**2)*sstep(.05,.09,z);return np.maximum(np.maximum(np.maximum(np.maximum(dd,-(d+F(.008))),-face(P)),-sd),-atm)
BZ=lambda q:q[:,2]-F(.052)-F(.10)*(q[:,0]-F(.10))       # Hoehe ueber dem Kronreif
@sdf('helmrand','silver','head',(-.22,-.20,2.20),(.26,.20,2.68),.0010)
def _(P):
    d=helm(P);q=hq(P);x,y,z=q.T;fc=face(P);r=slab(np.abs(fc-F(.009))-F(.009),d+F(.001),.009,.003);r=np.where(x>.028,r,.02)
    nas=smax(slab(np.maximum(np.abs(y)-F(.0085)-F(.16)*np.maximum(.03-z,0),np.maximum(z-F(.05),-z-F(.052)+np.abs(y)*F(.8))),x-F(.120)-F(.10)*(.02-z)+np.abs(y)*F(.45),.006,.002)*F(HK),-F(1)+0*x,.001)
    br=(tube(np.stack([x,np.abs(y),z],-1),[(.128,0,.030),(.112,.034,.034),(.082,.062,.022)],[.0085,.0075,.005],.006))*F(HK)           # Brauenwulst
    neck=slab(np.abs(z+F(.150)-F(.12)*x)-F(.007),d,.006,.002);neck=np.where(x<.06,neck,.02)
    ke=slab(np.abs(y)*F(HK)-F(.007),np.abs(d)-F(.013),.0,.0);ke=np.maximum(ke,-(z-F(.085))*F(HK))
    return U(r,nas,br,neck,ke)+F(.0006)*fbm(P,60,3,2)
# Krone: Reif auf den Helm geschmiedet, Zacken als schmale Sargdeckel, geborsten
ZA=[(0,.270,.092),(36,.165,.062),(70,.230,.082),(108,.150,.062),(144,.210,.078),(180,.160,.066),(-144,.210,.078),(-108,.150,.062),(-70,.230,.082),(-36,.165,.062)]
def spike(w,h): a=w/2;v=[(.80,-.02),(.80,.05),(.52,.10),(.46,.24),(.58,.34),(1.0,.52),(.94,.60),(.50,.74),(.22,.88)];return [(a*x,h*y) for x,y in v]+[(0,h)]+[(-a*x,h*y) for x,y in v[::-1]]
def _zack():
    out=[]
    for a,h,w in ZA:
        t=np.radians(a);d=V(np.cos(t),np.sin(t)*.95,0);d=norm(d);o=V(*HO)+V(-.004*HK,0,(.052+.10*(.125*np.cos(t)-.10))*HK);p=shoot(lambda P:helm(P-V(0,0,0)),o[None],d[None],.35,120)[0];out.append((p+d*.010+V(0,0,.020),basis(d+V(0,0,-.17),(d[0]*.2,d[1]*.2,1)),h,w,a))
    return out
ZK=_zack()
def bruch(P):   # Sprung vorn links durch den Reif
    q=P-V(*HO);a=np.arctan2(q[:,1],q[:,0]);return np.abs(a-F(.40)-F(.16)*noise(P*V(1,1,2.2),16,3)-F(.6)*(q[:,2]-F(.09)))*F(.155)-F(.0055)
@sdf('krone','krone','head',(-.30,-.27,2.47),(.34,.27,2.86),.0009)
def _(P):
    d=helm(P);q=hq(P);z=BZ(q)*F(HK);a=np.arctan2(q[:,1],q[:,0]+F(.01));s=a*F(.155)
    b=slab(np.abs(z)-F(.026),d-F(.006),.0085,.003);ri=slab(np.abs(np.abs(z)-F(.023))-F(.0055),d-F(.008),.0125,.004)
    e=vine(s,z,.0487,.0115);b=np.maximum(b,-groove(e,d-F(.0145),.0018,.004));b=np.minimum(b,ri)
    zz=None
    for k,(o,R,h,w,an) in enumerate(ZK):
        l=(P-o)@R;m=np.abs(l).max(-1)<.30
        r=np.full(len(P),.2,F)
        if m.any():
            l=l[m];vs=spike(w,h);dd=poly(l[:,0],l[:,1],vs);n=l[:,2]-F(.018)*np.clip(-dd/F(.022),0,1)-F(.55)*np.maximum(l[:,1]-F(.05),0)**2
            e=slab(dd+F(.002)*np.maximum(fbm(l,40,3,k),-.1)*2,n,.0075,.002);e=np.maximum(e,-groove(np.abs(poly(l[:,0],l[:,1]-F(h*.52),coffin(w*.50,h*.34,.55,.4,.32))),n-F(.0075),.0018,.004))
            if an in(-36,70,144): c={-36:.090,70:.135,144:.130}[an];e=np.maximum(e,(l[:,1]-F(c)-F(.35)*l[:,0]*(1 if an>0 else -1)-F(.012)*noise(l,48,k)-F(.006)*noise(l,120,k)))   # abgebrochen
            r[m]=e
        zz=r if zz is None else np.minimum(zz,r)
    st=rivets(np.stack([s,z,d-F(.016)],-1),[(k*.0487+.024,0) for k in range(-10,10)],.0062)
    b=np.maximum(U(b,st),-np.maximum(bruch(P),-(d+F(.002))));return np.minimum(b,zz)+F(.0006)*fbm(P,60,3,4)
@sdf('kronklammer','iron','head',(.02,.0,2.48),(.26,.18,2.62),.0011)
def _(P):
    d=helm(P);q=hq(P);z=BZ(q)*F(HK);a=np.arctan2(q[:,1],q[:,0]);s=(a-F(.40)-F(.10)*z)*F(.155);r=None
    for zz in(-.012,.013):
        k=slab(np.maximum(np.abs(z-F(zz)-F(.2)*s)-F(.0055),np.abs(s)-F(.030)),d-F(.0215),.0045,.002);k=np.minimum(k,rivets(np.stack([s,z,d-F(.025)],-1),[(-.022,zz-.0044),(.022,zz+.0044)],.0055));r=k if r is None else np.minimum(r,k)
    return r+F(.0006)*fbm(P,70,3,8)

# ---------- Rumpf ----------
def ribs(P):   # getriebene Rippen an den Flanken
    x,y,z=P.T;t=(z+F(.42)*x-F(1.86))/F(.074);f=np.abs(t-np.round(t))*2;return F(.013)*sstep(.75,.15,f)*sstep(.13,.19,np.abs(y))*sstep(1.70,1.74,z)*sstep(2.10,2.04,z)
@sdf('kuerass','iron','chest',(-.33,-.42,1.60),(.36,.42,2.28),.0021)
def _(P):
    x,y,z=P.T;d=bod(P,.004)-ribs(P)-F(.003)*noise(P,9,3);d0=d;d=shell(d,.010)
    d=np.maximum(np.maximum(d,F(1.665)-F(.10)*np.maximum(.12-np.abs(y),0)-z),z-F(2.215));d=smax(d,-(ln(np.stack([x*1.0,(np.abs(y)-F(.41)),z-F(2.05)],-1))-F(.135)),.006)
    g=groove(np.where((np.abs(y)<.10)&(z<1.80),vine(z,np.abs(y)-F(.05),.07,.014),1.),d0,.0018,.003);return np.maximum(d,-g)+F(.0006)*fbm(P,60,2)
@sdf('kuerassrand','silver','chest',(-.34,-.43,1.60),(.38,.43,2.28),.0018)
def _(P):
    x,y,z=P.T;d=bod(P,.008);e=z-F(1.665)+F(.10)*np.maximum(.12-np.abs(y),0);r=slab(np.abs(e-F(.012))-F(.012),d,.011,.003)
    a=ln(np.stack([x*1.0,(np.abs(y)-F(.41)),z-F(2.05)],-1))-F(.135);h=slab(np.abs(a-F(.009))-F(.010),d,.009,.003);h=np.where(np.abs(y)>.2,h,.03)
    s=slab(np.maximum(np.abs(np.abs(y)-F(.165)-F(.10)*(z-F(1.9)))-F(.007),np.abs(z-F(1.93))-F(.25)),d,.010,.003);s=np.where(x>0,s,.03)
    q=slab(np.maximum(np.abs(z-F(2.128))-F(.007),np.abs(y)-F(.195)),d,.010,.003);q=np.where(x>0,q,.03);return U(r,h,s,q)+F(.0006)*fbm(P,50,3)
CO,CB=V(.327,0,1.945),basis((1,0,.10));CV=coffin(.300,.440,.62,.50,.29);CR_=.34
@sdf('brustplatte','iron','chest',(.17,-.18,1.69),(.40,.18,2.20),.0016)
def _(P):
    pat=lambda u,y:np.minimum(np.abs(poly(u,y,coffin(.176,.300,.62,.50,.29))),np.abs(lancet(u,y-F(.02),.030,.20))+F(.05)*(y>-.03))
    return lid((P-CO)@CB,CV,.012,CR_,.020,.020,.030,.014,seed=12,pat=pat)[0]
@sdf('brustrand','silver','chest',(.17,-.18,1.69),(.42,.18,2.20),.0014)
def _(P):
    q=(P-CO)@CB;_,r,(u,y,n,d)=lid(q,CV,.012,CR_,.020,.020,.030,.014,seed=12);t=n-F(.006)
    l=slab(np.abs(poly(u,y-F(.012),coffin(.205,.330,.62,.50,.29)))-F(.0050),t,.0060,.002);b=None
    for k in range(5): yy=-.045-.027*k;w=.056-.007*k;e=slab(np.maximum(np.abs(y-F(yy)-F(.35)*np.abs(u))-F(.0050),np.abs(u)-F(w)),t,.0055,.002);b=e if b is None else np.minimum(b,e)
    b=np.minimum(b,slab(np.maximum(np.abs(u)-F(.0065),np.abs(y+F(.095))-F(.075)),t,.0075,.003));return U(r,l,b,onlid(q,CV,walk(CV,.055,.010),.0062,CR_,.012))
@sdf('brustkrone','krone','chest',(.26,-.12,1.86),(.42,.12,2.14),.0011)
def _(P):
    u,y,n,d=lid((P-CO)@CB,CV,.012,CR_,.020,.020,.030,.014,seed=12)[2];c=crown2d(u,y-F(.050),.066);return slab(c,n-F(.008)-F(.005)*np.clip(-c/F(.012),0,1),.008,.003)+F(.0005)*fbm(P,60,3)
@sdf('bauchreifen','iron','spine',(-.33,-.40,1.24),(.36,.40,1.70),.0021)
def _(P):
    x,y,z=P.T;c=F(1.68)-F(.05)*np.maximum(.15-np.abs(y),0)-z;l=c/F(.062);fr=l-np.floor(l);d=bod(P,.0)-F(.013)*fr-F(.002)*noise(P,10,6);b=np.abs(fr-F(.80))*F(.062);d0=d
    d=np.maximum(shell(d,.012),np.maximum(-c,F(1.29)-z));return np.maximum(d,-groove(b,d0,.0030,.0035))+F(.0006)*fbm(P,60,2)
@sdf('bauchsaum','silver','spine',(-.33,-.40,1.24),(.36,.40,1.70),.0018)
def _(P):
    x,y,z=P.T;c=F(1.68)-F(.05)*np.maximum(.15-np.abs(y),0)-z;l=c/F(.062);fr=l-np.floor(l);d=bod(P,.0)-F(.013)*fr
    e=slab(np.abs(fr-F(.93))*F(.062)-F(.0045),d,.0045,.002);e=np.maximum(e,np.maximum(-c,F(1.29)-z))
    a=np.arctan2(y,x);k=np.round(a/.22);rv=ell(np.stack([(a-k*F(.22))*F(.26),(fr-F(.62))*F(.062),d],-1),(0,0,0),(.0065,.0065,.0055));return np.minimum(e,np.maximum(rv,np.maximum(-c,F(1.29)-z)))
@sdf('unterkleid','under','chest',(-.36,-.42,1.02),(.36,.42,2.24),.0050)
def _(P): d=bod(P,-.012);return np.maximum(np.maximum(d,-(d+F(.010))),np.maximum(F(1.08)-P[:,2],P[:,2]-F(2.23)))
def scale_mesh():
    vs=coffin(.066,.098,.72,.50,.34)
    def fn(q): a,b=plate(q,vs,.0048,.080,.0072,.0062,.0008,.0006);return U(a,b+F(.0018),ell(q,(0,.033,.004),(.006,.006,.004)))
    return mesh(fn,(-.038,-.054,-.016),(.038,.054,.014),.0044*DETAIL)
@part('schuppenrock','scale','skirtF')
def _(): return shingle(lambda P:bod(P,.010),np.arange(1.36,1.05,-.050),scale_mesh(),.056,10,lambda p,r:r.random()>.02,seed=2)
@sdf('kragen','iron','chest',(-.24,-.24,2.12),(.24,.24,2.36),.0018)
def _(P):
    x,y,z=P.T;o=F(.62)*np.maximum(F(2.262)-z,0)+F(.10)*np.maximum(z-F(2.262),0);hx=poly(x+F(.005),y,[(.176*np.cos(t),.176*np.sin(t)) for t in np.radians(np.arange(0,360,45))])-o
    l=(F(2.315)-z)/F(.055);fr=l-np.floor(l);hx=hx-F(.007)*fr*(l>1);d=np.maximum(np.maximum(shell(hx,.010),z-F(2.312)+F(.10)*np.maximum(x,0)),F(2.150)-z);return d*F(.85)+F(.0012)*fbm(P,34,3)
@sdf('kragenrand','silver','chest',(-.25,-.25,2.12),(.25,.25,2.36),.0015)
def _(P):
    x,y,z=P.T;o=F(.62)*np.maximum(F(2.262)-z,0)+F(.10)*np.maximum(z-F(2.262),0);hx=poly(x+F(.005),y,[(.176*np.cos(t),.176*np.sin(t)) for t in np.radians(np.arange(0,360,45))])-o
    e=z-F(2.303)+F(.10)*np.maximum(x,0);a=np.arctan2(y,x);k=np.round(a/.1963);rv=ell(np.stack([(a-k*F(.1963))*F(.18),z-F(2.268),hx],-1),(0,0,0),(.0062,.0062,.007))
    return U(slab(np.abs(e)-F(.010),hx+F(.004),.0095,.003),slab(np.abs(z-F(2.160))-F(.008),hx-F(.012),.008,.003),rv)*F(.9)

# ---------- Guertel, Siegel, Ketten ----------
BZ0=1.425
@sdf('guertel','leather','hips',(-.34,-.40,1.34),(.36,.40,1.50),.0018)
def _(P):
    z=P[:,2]-F(BZ0)-F(.02)*P[:,0];d=bod(P,.027);return slab(np.maximum(np.abs(z)-F(.040),np.abs(d)-F(.0075)),0*z,.0,0)+F(.0025)*sstep(.004,.0,np.abs(np.abs(z)-F(.030)))+F(.0014)*fbm(P,42,3)
@sdf('guertelplatten','silver','hips',(-.36,-.42,1.33),(.38,.42,1.52),.0014)
def _(P):
    x,y,z=P.T;z=z-F(BZ0)-F(.02)*x;d=bod(P,.0345);a=np.arctan2(y*F(.8),x);k=np.round(a/.36);k=np.where(k==0,np.where(a>0,1,-1),k);u=(a-k*F(.36))*F(.29);c=poly(u,z,coffin(.062,.090,.66,.5,.30));n=d-F(.007)*np.clip(-c/F(.012),0,1)
    r=slab(c,n,.0055,.002);return np.maximum(r,-groove(np.abs(c+F(.016)),n-F(.0055),.0016,.0022))+F(.0005)*fbm(P,60,3)
BK=V(.292,0,1.420);RB=basis((1,0,.05));BKV=coffin(.170,.215,.62,.50,.30)
@sdf('schnalle','silver','hips',(.20,-.12,1.28),(.37,.12,1.55),.0013)
def _(P): q=(P-BK)@RB;a,b,_=lid(q,BKV,.011,.26,.014,.012,.020,.006,seed=9,wear=.001,dent=.001);return U(a,b,rivets(q,walk(BKV,.05,.007),.0050,.26,.012))
@sdf('schnallenkrone','krone','hips',(.26,-.09,1.35),(.38,.09,1.52),.0010)
def _(P): u,y,n,_=lid((P-BK)@RB,BKV,.011,.26,.014,.012,.020,.006,seed=9,wear=.001,dent=.001)[2];c=crown2d(u,y-F(.012),.045);return slab(c,n-F(.006)-F(.004)*np.clip(-c/F(.010),0,1),.007,.002)
KP=[(.262,.165,1.395,1.215,.044),(.248,-.190,1.395,1.170,.040),(.258,-.150,1.395,1.265,.034)]
@part('ketten','silver','hips')
def _(): return join([chain(sag((x+.020,y,z),(x+.052,y+.004,e+.040),0,20),.029,.0040,i) for i,(x,y,z,e,r) in enumerate(KP)]+[chain(sag((.268,-.10,1.395),(.05,-.345,1.400),.13),.030,.0042,5),chain(sag((.268,.10,1.395),(.05,.345,1.400),.15),.030,.0042,6)])
@part('siegel','seal','hips')
def _(): return join([place(mesh(lambda q:seal(q/F(1.5),r/1.5,i)*F(1.5),(-.06,-.06,-.012),(.06,.06,.016),.0011*DETAIL),(x+.060,y+.004,e),basis((1,.15*np.sign(y),.12))) for i,(x,y,z,e,r) in enumerate(KP)])
@part('pergament','parch','hips')
def _(): return join([place(strip_paper(.040,.24+.05*i,i+k*3,90),(x+.054,y+.004+(-.014 if k else .014),e),basis((1,.15*np.sign(y),.10),(.0,.10 if k else -.10,1))) for i,(x,y,z,e,r) in enumerate(KP) for k in(0,1)])
# Hueftplatten: vorn, Seite, hinten
def tas(k):
    a,z,w,h=[(46,1.215,.270,.440),(95,1.200,.330,.520),(144,1.215,.290,.440)][k];t=np.radians(a);c,s=np.cos(t),np.sin(t);o=V((.268+.060)*c,(.335+.060)*s,z);n=norm(V(c/.27,s/.33,0));n=n+V(0,0,.20)
    return o,basis(n),coffin(w,h,.72,.46,.25)
def tq(P,k,seed=0):
    o,R,vs=tas(k);w=vs[4][0];pat=lambda u,y:np.maximum(vine(y,np.abs(u)-F(w*.55),.075,.015),np.abs(y)-F(.105));return (P-o)@R,vs,pat
@sdf('hueftplatten','iron','hips',(-.36,.08,.88),(.38,.50,1.46),.0019)
def _(P): return U(*[lid(*tq(P,k)[:2],.011,.20,.017,.018,.034,.008,seed=50+k,flu=(.045,.008,-.070),pat=tq(P,k)[2])[0] for k in range(3)])
@sdf('hueftrand','silver','hips',(-.36,.08,.88),(.38,.50,1.46),.0016)
def _(P):
    r=[]
    for k in range(3):
        q,vs,_=tq(P,k);_,b,(u,y,n,d)=lid(q,vs,.011,.20,.017,.018,.034,.008,seed=50+k);c=poly(u,y+F(.0),coffin(.080,.165,.62,.5,.3));w=vs[4][0];r+=[b,ranke(y-F(.02),np.abs(u)-F(w*.62),.10,.018,n-F(.005),.10),slab(np.abs(c)-F(.0045),n-F(.004),.0070,.002),slab(crown2d(u,y-F(.0),.021),n-F(.004),.0070,.002),rivets(q,walk(vs,.075,.0085),.0062,.20,.011)]
    return U(*r)

# ---------- Schultern: grosse Sargdeckel, dreifach geschichtet ----------
def pau(k):
    y,z,up,w,h,R=[(.545,2.240,.86,.600,.520,.34),(.395,2.345,1.12,.400,.300,.30),(.700,1.985,.14,.500,.250,.205),(.690,1.865,-.02,.430,.215,.185)][k]
    n=np.array((0,np.cos(up),np.sin(up)));return V(-.01,y,z),basis(n,(0,-n[2],n[1])),coffin(w,h,*((.62,.66,.32) if k<2 else (.94,.70,.42))),R
PLP=[dict(flu=(.056,.010),dent=.0016,th=.014,rim=.027,lift=.052,bev=.066,crease=.016),dict(flu=(.040,.008),th=.012,rim=.018,lift=.022,bev=.040,crease=.010),dict(flu=(.050,.009),th=.011,rim=.018,lift=.012,bev=.030,crease=.008),dict(flu=(.047,.009),th=.011,rim=.018,lift=.012,bev=.030,crease=.008)]
def pl(P,k,pat=None): o,R,vs,r=pau(k);return lid((P-o)@R,vs,R=r,seed=k+60,pat=pat,**PLP[k])
def ppat(k):
    if k==0: return lambda u,y:9+0*u
    if k==1: return lambda u,y:lancet(np.abs(np.abs(u)-F(.045))-F(.0),y-F(.02),.016,.06)*F(1)
    return lambda u,y:np.abs(lancet(np.mod(u+F(.028),.056)-F(.028),y+F(.030),.019,.035))
PL,PH=(-.33,.20,1.70),(.33,.86,2.52)
@sdf('schulter','iron','clav',PL,PH,.0014)
def _(P): return U(*[pl(P,k,ppat(k))[0] for k in range(4)])
def pfeld(u,y): return poly(u,y-F(.010),coffin(.300,.345,.62,.60,.32))
@sdf('schulterfeld','paint','clav',PL,PH,.0018)
def _(P): u,y,n,d=pl(P,0)[2];return slab(pfeld(u,y),n-F(.0075),.0045,.002)+F(.0008)*fbm(P,40,3,3)
@sdf('schulterrand','silver','clav',PL,PH,.0016)
def _(P):
    r=[];
    for k in range(4):
        _,b,(u,y,n,d)=pl(P,k);r.append(b);o,R,vs,c=pau(k);q=(P-o)@R
        r.append(rivets(q,walk(vs,.066 if k else .072,.009 if k else .012),.0062 if k else .0085,c,.012))
        if k==0: r+=[slab(np.abs(pfeld(u,y))-F(.0070),n-F(.0075),.0085,.003)]
        if k==1: r+=[slab(np.maximum(np.abs(u)-F(.006),np.abs(y)-F(.105)),n-F(.006),.008,.003)]
    return U(*r)
@sdf('schulterkrone','krone','clav',PL,PH,.0014)
def _(P): u,y,n,d=pl(P,0)[2];c=crown2d(u,y-F(.022),.092);return slab(c,n-F(.010)-F(.007)*np.clip(-c/F(.014),0,1),.009,.003)+F(.0006)*fbm(P,55,3)

# ---------- Gruft auf dem Ruecken ----------
CX0,CX1=-.325,-.560                                   # vorn, hinten
CO2=[(-.250,1.640),(.250,1.640),(.520,2.380),(.335,2.915),(-.335,2.915),(-.520,2.380)]
def inset(d,k): return d+F(k)
def cr(P): x,y,z=P.T;return -(x-F(CX0)),y,z            # Tiefe ab Vorderkante
def oc(y,z): return poly(y,z,CO2)
CS=[(.375,2.300),(.215,2.300)]                          # Saeulen in der vorderen Nische (y, Fuss z)
@sdf('gruft','gruft','chest',(-.61,-.56,1.60),(-.28,.56,2.96),.0024)
def _(P):
    t,y,z=cr(P);D=F(CX0-CX1);c=oc(y,z);cw=c+F(.004)*np.maximum(fbm(P,16,3,2),-.1)*2;d=slab(cw,t-D/2,D/2,.010)
    fn=np.maximum(c+F(.075),t-F(.128));d=smax(d,-fn,.004)                                                    # Nische vorn
    fu=np.abs(z*F(12)+F(.0)-np.round(z*F(12)))/F(12);ro=np.floor(z*F(12));fv=np.abs(np.mod(y+ro*F(.055),.11)-F(.055));jo=np.minimum(fu,F(.055)-np.abs(fv-F(0)) if 0 else np.abs(fv));d=np.maximum(d,-np.maximum(jo-F(.0045),np.maximum(np.abs(t-F(.128))-F(.007),c+F(.075))))    # Quaderfugen hinten in der Nische
    b=D-t;la=lancet(y,z-F(2.36),.150,.44);d=smax(d,-np.maximum(la,b-F(.072)),.004)                              # Nische hinten
    d=np.minimum(d,np.maximum(slab(np.abs(la-F(.026))-F(.014),b,.014,.005),F(1.93)-z))                          # Bogenwulst
    g=np.abs(c+F(.050));d=np.maximum(d,-np.maximum(g-F(.003),np.abs(b)-F(.004)))
    ys=np.abs(y)-F(.268)-F(.32)*(z-F(2.1));vv=np.maximum(vine(z-F(2.10),ys*np.where(z<2.38,1,0)+np.where(z<2.38,0,1),.150,.028)-F(.0045),np.maximum(np.abs(z-F(2.10))-F(.27),0*z-1))
    fr=np.maximum(np.abs(lancet(np.mod(y+F(.03),.06)-F(.03),z-F(1.725),.021,.055))-F(.004),np.maximum(np.abs(y)-F(.205),np.abs(z-F(1.73))-F(.062)))
    ge=np.abs(c+F(.088))-F(.0035);d=np.maximum(d,-np.maximum(np.minimum(ge,np.minimum(vv,fr)),np.abs(b)-F(.008)))
    s=slab(np.maximum(np.abs(y)-F(.205),np.abs(z-F(1.905))-F(.022)),b+F(.022),.045,.006);d=np.minimum(d,s)     # Sims hinten
    u=np.maximum(np.abs(np.abs(y)-F(.300))-F(.130),np.abs(z-F(2.272))-F(.024));d=np.minimum(d,slab(np.maximum(u,c+F(.02)),t-F(.050),.085,.006))   # Sims vorn
    r=np.abs(cells(P*V(1,1,.6),7,4)[0]-cells(P*V(1,1,.6),7,4)[1]);d=d+F(.004)*sstep(.05,.0,r)*(noise(P,4,8)>.15)
    return d*F(.95)+F(.0018)*fbm(P,26,4)
@sdf('gruftrand','silver','chest',(-.62,-.57,1.60),(-.28,.57,2.97),.0022)
def _(P):
    t,y,z=cr(P);D=F(CX0-CX1);c=oc(y,z);w=c+F(.002)*np.maximum(fbm(P,28,3,3),-.1)*2;r=None
    for tt in(.0,1.):
        q=t-D*F(tt);e=slab(np.abs(w+F(.012))-F(.020),q,.011,.004);e=np.minimum(e,slab(np.abs(c+F(.060))-F(.0055),q,.008,.003));r=e if r is None else np.minimum(r,e)
        pts=walk(CO2,.105,.012);k=np.stack([y,z,q*(-1 if tt==0 else 1)-F(.011)],-1);r=np.minimum(r,rivets(k,pts,.0095))
    # Masswerk vorn oben: Spitzboegen im Giebel
    g=np.minimum(np.abs(lancet(np.abs(y)-F(.294),z-F(2.63),.078,.03)),np.abs(lancet(y,z-F(2.64),.205,.05)));o=np.abs(np.sqrt((np.abs(y)-F(.294))**2+(z-F(2.675))**2)-F(.030));o=np.minimum(o,np.abs(np.sqrt(y*y+(z-F(2.815))**2)-F(.040)))
    m=np.maximum(np.minimum(g,o)-F(.0075),np.maximum(c+F(.055),F(2.605)-z));r=np.minimum(r,slab(m,t-F(.030),.010,.004))
    for yy,zz in((.452,2.575),(.478,2.500),(-.470,2.523)): h=np.abs(yy);u=(y*np.sign(yy)-F(h));r=np.minimum(r,slab(np.maximum(np.abs(u+F(.005))-F(.040),np.abs(t-F(-(-.43 if zz>2.55 else -.49 if zz<2.51 else -.40)+CX0))-F(.032)),z-F(zz-.009),.0065,.003))
    b=slab(np.maximum(np.abs(np.abs(z-F(2.05))-F(.33))-F(.020),oc(y,z)-F(.010)),t-D/2,D/2+.004,.004);b=np.maximum(b,-(oc(y,z)-F(.001)));return np.minimum(r,b)+F(.0008)*fbm(P,44,3)
@sdf('gruftfeld','paint','chest',(-.56,-.57,2.36),(-.32,.57,2.96),.0016)
def _(P):
    """bemalte Felder auf Dach und oberen Flanken: Teamfarbe von oben"""
    t,y,z=cr(P);D=F(CX0-CX1);c=oc(y,z);e=np.maximum(np.maximum(np.abs(t-D/2)-D/2+F(.034),F(2.425)-z),np.where(z<2.905,z-F(2.875),np.abs(y)-F(.300)))
    a=np.where(np.abs(y)<F(.31),np.minimum(np.abs(np.abs(y)-F(.17)),1),1.);return np.maximum(slab(np.maximum(e,F(.016)-a),c-F(.003),.0065,.003),-groove(np.abs(e+F(.014)),c-F(.0095),.0024,.003))+F(.0009)*fbm(P,34,3,3)
@sdf('gruftzeichen','krone','chest',(-.62,-.18,2.60),(-.52,.18,2.92),.0016)
def _(P):
    t,y,z=cr(P);b=t-F(CX0-CX1);c=crown2d(-y,z-F(2.775),.095);return slab(c,b-F(.004)-F(.008)*np.clip(-c/F(.018),0,1),.010,.003)+F(.0006)*fbm(P,50,3)
def column(P,x,y,z0,z1,r):
    q=P-V(x,y,0);z=q[:,2];R=ln(q[:,:2]);a=np.arctan2(q[:,1],q[:,0]);tw=R-F(r)*(F(.80)+F(.13)*np.sin(a*3+(z-F(z0))*F(75)))
    d=np.maximum(tw*F(.72),np.abs(z-F((z0+z1)/2))-F((z1-z0)/2))
    for zz,rr,hh in((z0+.010,1.45,.010),(z0+.027,1.2,.007),(z1-.010,1.5,.010),(z1-.028,1.22,.008)): d=smin(d,slab(R-F(r*rr),z-F(zz),hh,.003) if hh<.009 else slab(np.maximum(np.abs(q[:,0]),np.abs(q[:,1]))-F(r*rr),z-F(zz),hh,.003),.003)
    return d
@sdf('saeulen','saeule','chest',(-.67,-.45,1.90),(-.31,.45,2.70),.0017)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);return U(column(q,CX0-.030,.380,2.296,2.612,.0190),column(q,CX0-.030,.215,2.296,2.612,.0170),column(q,CX1-.014,.178,1.927,2.37,.0200))+F(.0006)*fbm(P,60,3)
CF=[(-.385,.255,2.296,.0235,.150),(-.390,.330,2.296,.0260,.215),(-.425,.285,2.296,.0210,.255),(-.350,.318,2.296,.0190,.085),
    (-.385,-.262,2.296,.0250,.205),(-.388,-.335,2.296,.0225,.120),(-.425,-.300,2.296,.0220,.260),(-.348,-.300,2.296,.0190,.070)]
CB_=[(-.560,.0,1.927,.0270,.210),(-.550,.075,1.927,.0230,.135),(-.555,-.070,1.927,.0245,.165),(-.582,.040,1.927,.0170,.070),(-.585,-.030,1.927,.0170,.050),(-.565,-.118,1.927,.0190,.090)]
CT=[(-.43,.452,2.575,.0240,.110),(-.49,.478,2.500,.0200,.095),(-.40,-.470,2.523,.0230,.120)]
def near(P,cs,fn,pad=.11):
    c=np.array(cs);lo=c[:,:3].min(0)-pad;hi=np.array([(c[:,0]).max(),c[:,1].max(),(c[:,2]+c[:,4]).max()])+pad;q=np.maximum(np.maximum(lo.astype(F)-P,P-hi.astype(F)),0);d=ln(q)+F(.03);m=d<F(.0301)
    if m.any(): d[m]=fn(P[m],cs)
    return d
def gruppen(P,fn): return U(near(P,CF[:4],fn),near(P,CF[4:],fn),near(P,CB_,fn),near(P,CT[:2],fn),near(P,CT[2:],fn))
@sdf('kerzen','wax','chest',(-.68,-.48,1.84),(-.30,.48,2.80),.0014)
def _(P):
    d=gruppen(P,lambda p,c:candles(p,c,3));t,y,z=cr(P);r=np.random.default_rng(2)
    def lauf(xs,x,z0,k):      # Wachs laeuft ueber die Kante
        e=None
        for yy in xs: l=r.uniform(.03,.13);c=tube(P,[(x,yy,z0+.002),(x+k*.004,yy,z0-l*.5),(x+k*.002,yy+.003,z0-l)],[.0105,.0075,.0115]);e=c if e is None else smin(e,c,.012)
        return e
    e=np.minimum(lauf((.235,.262,.300,.345,-.225,-.27,-.29,-.33),CX0+.033,2.294,1),lauf((-.12,-.085,-.05,.0,.02,.06,.11),CX1-.070,1.925,-1))
    sh=np.minimum(slab(np.maximum(np.abs(np.abs(y)-F(.295))-F(.070)-F(.02)*noise(P,24),0*y-1),z-F(2.298),.006,.003),9);sh=np.maximum(sh,np.abs(t-F(.042))-F(.080));s2=np.maximum(np.maximum(np.abs(z-F(1.930))-F(.005),np.abs(y)-F(.15)-F(.02)*noise(P,24)),np.abs(t-F(.255))-F(.056))
    return smin(smin(d,e,.012),np.minimum(sh,s2),.012)
ALLC=CF+CB_+CT
@sdf('docht','under','chest',(-.68,-.48,1.94),(-.30,.48,2.80),.0010)
def _(P): return gruppen(P,wicks)
@sdf('flamme','flame','chest',(-.68,-.48,1.94),(-.30,.48,2.86),.0016)
def _(P): return gruppen(P,flames)
@sdf('gruftfirst','silver','chest',(-.62,-.44,2.86),(-.26,.44,3.10),.0018)
def _(P):
    """Kamm aus kleinen Sargdeckeln und Spitzboegen auf der Oberkante, vorn und hinten"""
    x,y,z=P.T;t=-(x-F(CX0));D=F(CX0-CX1);n=np.minimum(np.abs(t-F(.020)),np.abs(t-D+F(.020)));k=np.clip(np.round(y/F(.105)),-3,3);u=y-k*F(.105);h=F(.105)-F(.016)*np.abs(k);v=z-F(2.915)-h*F(.52)
    e=poly(u/F(1),v/h*F(.10),coffin(.052,.100,.45,.62,.34));l=n-F(.006)*np.clip(-e/F(.016),0,1);d=slab(e,l,.0075,.003);d=np.maximum(d,-groove(np.abs(e+F(.012)),l-F(.0075),.0016,.0024))
    a=np.abs(np.sqrt((np.abs(u)-F(.0525))**2+(z-F(2.930))**2)-F(.024))-F(.005);d=np.minimum(d,np.maximum(slab(a,n,.0055,.002),np.abs(y)-F(.315)))
    b=slab(np.maximum(np.abs(z-F(2.922))-F(.011),np.abs(y)-F(.350)),n,.016,.004);c=slab(np.maximum(np.abs(np.abs(y)-F(.17))-F(.010),np.abs(z-F(2.918))-F(.010)),t-D/2,D/2,.003);return U(d,b,c)+F(.0006)*fbm(P,50,3)
@part('gruftketten','iron','chest')
def _():
    out=[]
    for s in(-1,1): out+=[chain(sag((-.335,s*.440,2.44),(-.20,s*.520,2.37),.05),.034,.0050,3),chain(sag((-.578,s*.455,2.42),(-.605,s*.0,1.80),.20,60),.034,.0050,7)]
    return join(out)
@sdf('traeger','iron','chest',(-.36,-.36,1.68),(-.18,.36,2.36),.0024)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);return U(box(q,(-.290,.150,2.18),(.045,.030,.050),.006),box(q,(-.290,.150,1.80),(.055,.030,.040),.006),tube(q,[(-.18,.19,2.24),(-.27,.19,2.33),(-.33,.19,2.33)],.016,.01))+F(.0012)*fbm(P,40,3)
RZ,RX=1.700,-.605
@sdf('mantelstange','silver','capeA',(-.67,-.66,1.62),(-.50,.66,1.77),.0015)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T;d=cyl(q,(RX,-.1,RZ),(RX,.600,RZ),.0145,.004);e=np.maximum(np.abs(np.mod(y,.075)-F(.0375))-F(.006),y-F(.59));d=np.minimum(d,np.maximum(np.maximum(ln(np.stack([x-F(RX),z-F(RZ)],-1))-F(.021),e),-(ln(np.stack([x-F(RX),z-F(RZ)],-1))-F(.010))))
    k=poly(x-F(RX),z-F(RZ),coffin(.060,.080,.62,.5,.3));return U(d,slab(k,y-F(.612),.012,.004),box(q,(RX+.030,.19,RZ),(.034,.014,.016),.004))
# ---------- Arme ----------
def tubeplate(P,a,b,ra,rb,out,sd,lam=0):
    """kantige Roehre um eine Achse a->b, 'out' = Grat"""
    a,b=V(*a),V(*b);L=float(np.linalg.norm(b-a));n=(b-a)/L;R=basis(norm(V(*out)-n*(V(*out)@n)),n);q=(P-a)@R;y=q[:,1];r=lerp(F(ra),F(rb),np.clip(y/F(L),0,1))
    d=(poly(q[:,2]/r,q[:,0]/r,OCT)-F(.06))*r;return d,y,L,q
OCT=np.array([(1.08,0),(.80,.62),(.10,.98),(-.70,.72),(-.95,0),(-.70,-.72),(.10,-.98),(.80,-.62)])*.95
def armor_arm(P,s,e,w,out,eo):
    s,e,w=V(*s),V(*e),V(*w);I=[];S=[]
    d,y,L,q=tubeplate(P,e,s,.088,.096,eo,0);fr=np.mod(y,.066)/F(.066);d0=d+F(.010)*fr;c=np.maximum(np.maximum(shell(d0,.009),F(.062)-y),y-F(L*.99));I.append(c);S.append(np.maximum(slab(np.abs(fr-F(.10))*F(.066)-F(.0045),d0,.0045,.002),np.maximum(F(.062)-y,y-F(L*.97))))
    d,y,L,q=tubeplate(P,w,e,.071,.105,out,1);g=groove(np.maximum(vine(y,np.abs(q[:,0])-F(.040),.07,.013),np.abs(y-F(L*.5))-F(L*.24)),d,.0036,.0048);lo,hi=F(.022),F(L*.86);I.append(np.maximum(np.maximum(shell(d,.010),np.maximum(lo-y,y-hi)),-g))
    for yy in(.035,L*.86-.012): S.append(slab(np.abs(y-F(yy))-F(.011),d,.0085,.003))
    # Deckel auf dem Unterarm und Ellbogenkachel
    n=norm(e-w);on=norm(V(*out)-n*(V(*out)@n));o=lerp(w,e,.48)+on*.100;vs=coffin(.135,L*.66,.72,.52,.28);a,b,(u,yy,nn,dd)=lid((P-o)@basis(on,n),vs,.010,.075,.013,.014,.022,.006,seed=21);I.append(a);S+=[b,rivets((P-o)@basis(on,n),walk(vs,.07,.0065),.0055,.075,.010),ranke(yy,u,.095,.019,nn-F(.005),L*.21)]
    eo=norm(V(*eo));q=(P-e-eo*.088)@basis(eo);vs=coffin(.205,.250,.60,.50,.34);a,b,(u,yy,nn,dd)=lid(q,vs,.012,.115,.016,.034,.050,.0,seed=31,flu=(.042,.010,-.03));I.append(a);S+=[b,rivets(q,walk(vs,.066,.008),.0065,.115,.011),slab(np.abs(poly(u,yy,coffin(.070,.090,.6,.5,.34)))-F(.0045),nn-F(.005),.0065,.002)]
    return U(*I)+F(.0006)*fbm(P,55,2),U(*S)+F(.0006)*fbm(P,50,3)
ARM=(('L',SH,EL_,tuple(WL),(.50,.62,.30),(-.30,1.,.0)),('R',SR,ER,tuple(WRr),(.30,-.80,.45),(-.55,-1.,-.10)))
for sd,s,e,w,out,eo in ARM:
    lo=np.minimum(np.minimum(s,e),w)-.15;hi=np.maximum(np.maximum(s,e),w)+.15
    sdf('armknochen'+sd,'bone','arm'+sd,lo,hi,.0022)(lambda P,s=s,e=e,w=w:arm_bones((P-V(*e))/F(1.5)+V(*e),lerp(V(*e),V(*s),1/1.5),e,lerp(V(*e),V(*w),1/1.5))*F(1.5))
    sdf('armschiene'+sd,'iron','fore'+sd,lo,hi,.0019)(lambda P,a=(s,e,w,out,eo):armor_arm(P,*a)[0])
    sdf('armrand'+sd,'silver','fore'+sd,lo,hi,.0016)(lambda P,a=(s,e,w,out,eo):armor_arm(P,*a)[1])
def glove(P,W,R):
    """Handruecken- und Fingerplatten ueber der Knochenhand"""
    q=(P-W)@R/F(HS);x,y,z=q.T;a=slab(poly(y,x-F(.044),[(-.040,.034),(.042,.034),(.034,-.040),(-.030,-.040)]),z+F(.0155)-F(.10)*(x-F(.03))+F(5)*y*y,.0035,.0012);k=[a]
    for i,yy in enumerate((.034,.0115,-.011,-.032)): k.append(np.maximum(shell(ell(q,(.079,yy,-.004),(.017,.0115,.015)),.003),z+F(.0005)))
    f=np.maximum(shell(np.sqrt(((y)/1.18)**2+(z*1.25)**2)-F(.028)-F(.35)*np.maximum(.012-x,0),.004),np.maximum(x-F(.020),-x-F(.030)));k.append(f)
    return U(*k)*F(HS)+F(.0006)*fbm(P,60,3)
for sd,W,R in(('L',WL,FL),('R',WRr,FRr)):
    sdf('hand'+sd,'bone','hand'+sd,W-.24,W+.24,.0016)(lambda P,W=W,R=R:fist((P-W)@R,HS,.0165,1.12)+F(.0004)*fbm(P,90,2))
    sdf('handschuh'+sd,'iron','hand'+sd,W-.24,W+.24,.0016)(lambda P,W=W,R=R:glove(P,W,R))

# ---------- Hammer: lokal x quer, y Stiel, z vorn, Ursprung am rechten Griff ----------
def hm(P): return (P-GR_)@HF
YB,YS,YM=-1.30,.560,.735                              # Stielende, Steinfuss, Steinmitte
ST=[(-.270,-.185),(.270,-.185),(.325,.075),(.200,.235),(0,.300),(-.200,.235),(-.325,.075)]
HLO,HHI=(.20,-1.42,1.85),(.80,-.50,2.78)
def stone2(x,y): return poly(x,y-F(YM),ST)
@sdf('hammerstein','grabstein','itemR',HLO,HHI,.0026)
def _(P):
    q=hm(P);x,y,z=q.T;d=stone2(x,y);p=np.stack([x,y,np.abs(z)],-1).astype(F);d=d+F(.007)*np.maximum(fbm(q,26,3,3),0)
    b=slab(d,z,.150,.030);ab=np.minimum(np.abs(d),np.abs(np.abs(z)-F(.150)));b=np.maximum(b,F(-.004)-F(.020)*sstep(.10,.45,noise(q,11,9))+F(.004)*noise(q,38,2)+(d+np.abs(z)-F(.150))*F(.7)+F(.028));f=np.abs(z)-F(.150);i=poly(x,y-F(YM),[(a*.72,c*.72+.008) for a,c in ST]);b=smax(b,-np.maximum(i,-f-F(.018)),.003)
    c=crown2d(x,y-F(YM-.005),.135);b=smin(b,slab(c,f+F(.004)-F(.010)*np.clip(-c/F(.022),0,1),.018,.003),.0015)
    w=np.maximum(np.abs(np.abs(y-F(YM+.115))-F(.0))-F(.0),0)*0+9;b=np.minimum(b,b+w)
    e1,e2=cells(q*V(1,1,.7),4.5,6);cr=(e2-e1);b=b+F(.010)*sstep(.045,.0,cr)*(noise(q,3,4)>.05)*(c>F(.012))
    ms=F(.0011)*np.sin((x*F(.6)+y)*F(330)+noise(q,14,8)*3)*(noise(q,7,11)>-.1)*(np.abs(z)<F(.146));return b*F(.92)+F(.0016)*fbm(q,30,4,2)+F(.0014)*np.maximum(noise(q,75,2)-F(.1),0)+ms
@sdf('hammerband','iron','itemR',HLO,HHI,.0021)
def _(P):
    q=hm(P);x,y,z=q.T;s=slab(stone2(x,y)-F(.004),z,.156,.022);r=[]
    for xx in(-.215,.215): r.append(np.maximum(np.abs(x-F(xx))-F(.026),np.maximum(s-F(.009),-(s-F(-.004)))))
    r.append(np.maximum(np.abs(y-F(YS+.022))-F(.026),np.maximum(s-F(.012),-(s+F(.004)))))
    pts=[(xx,yy) for xx in(-.215,.215) for yy in(YS+.022,YM-.06,YM+.05,YM+.15)]+[(-.12,YS+.022),(-.04,YS+.022),(.04,YS+.022),(.12,YS+.022)]
    r.append(rivets(np.stack([x,y,np.abs(z)-F(.166)],-1),pts,.0125))
    # Schlagflaechen: Sargdeckel aus Eisen an beiden Enden
    for sg in(-1,1):
        k=sg*x;l=np.stack([z,y-F(YM-.055),k-F(.318)-F(.20)*(y-F(YM-.055))],-1);d=poly(l[:,0],l[:,1],coffin(.270,.270,.66,.62,.32));n=l[:,2]-F(.022)*np.clip(-d/F(.045),0,1);r.append(slab(d,n,.016,.006))
    return U(*r)*F(.95)+F(.0010)*fbm(P,38,3)
@sdf('hammersilber','silver','itemR',(.20,-1.42,1.85),(.80,-.40,2.80),.0019)
def _(P):
    q=hm(P);x,y,z=q.T;c=poly(x,y-F(YS-.050),coffin(.125,.175,.60,.55,.34)[::1]);d=slab(c,z,.052,.014);d=np.maximum(d,-groove(np.abs(c+F(.018)),np.abs(z)-F(.052),.002,.003));rr=ln(q[:,[0,2]])
    e=[slab(np.abs(y-F(yy))-F(.010),rr-F(.036),.008,.004) for yy in(YS-.165,YS-.150+.0)]
    i=slab(np.abs(poly(x,y-F(YM),[(a*.72,b*.72+.008) for a,b in ST]))-F(.0045),np.abs(z)-F(.150),.006,.002);k=slab(poly(x,y-F(YM+.318),coffin(.085,.120,.5,.7,.3)),z,.050,.010)
    return U(d,*e,i,k)+F(.0007)*fbm(P,45,3)
@part('hammerketten','iron','itemR')
def _():
    out=[]
    def loop(f,L=.040,w=.0062,s=0): out.append(chain((np.array([f(t) for t in np.linspace(0,1,80)],F)@HF.T+GR_).astype(F),L,w,s))
    def around(t,sl):      # schraeg um den Stein
        a=t*2*np.pi;c,s=np.cos(a),np.sin(a);r=.166/max(abs(s),1e-3);k=min(1.,r/1.);x=.150*np.sign(c)*min(1,abs(c)*3.2);z=.176*np.sign(s)*min(1,abs(s)*2.2);return (x+0*z,YM-.165+sl*x/.150*.0+.0*s,z)
    for sg in(-1,1):
        loop(lambda t,sg=sg:(sg*lerp(.205,.045,t),YM-.125-.10*np.sin(np.pi*t)*.35-.10*t,.178+.012*np.sin(np.pi*t)),s=3)
        loop(lambda t,sg=sg:(sg*lerp(.205,.045,t),YM-.125-.10*np.sin(np.pi*t)*.35-.10*t,-.178-.012*np.sin(np.pi*t)),s=4)
    p0=HF@V(-.245,YM-.02,.17)+GR_;out.append(chain(sag(p0,p0+V(.01,.0,-.36),0,24),.040,.0062,9));p1=HF@V(-.245,YM-.10,.165)+GR_;out.append(chain(sag(p1,HF@V(-.06,YS-.14,.040)+GR_,.13,30),.034,.0052,10))
    return join(out)
SPO=HF@V(-.245,YM-.02,.17)+GR_+V(.012,0,-.40)
@part('hammersiegel','seal','itemR')
def _(): return place(mesh(lambda q:seal(q/F(1.7),.030,2)*F(1.7),(-.07,-.07,-.014),(.07,.07,.018),.0012*DETAIL),SPO,basis((1,-.15,.05)))
SLO,SHI=np.minimum(GR_+HF@V(0,YB,0),GR_+HF@V(0,YS,0))-.07,np.maximum(GR_+HF@V(0,YB,0),GR_+HF@V(0,YS,0))+.07
@sdf('stiel','wood','itemR',SLO,SHI,.0020)
def _(P): q=hm(P);x,y,z=q.T;return np.maximum(ln(q[:,[0,2]])-F(.0255)-F(.0015)*noise(q*V(1,.12,1),70,3),np.abs(y-F((YB+YS)/2))-F((YS-YB)/2))
@sdf('stielwickel','leather','itemR',SLO,SHI,.0017)
def _(P):
    q=hm(P);x,y,z=q.T;a=np.arctan2(z,x);r=ln(q[:,[0,2]]);s=np.mod(y+a*F(.034/6.2832),.034)/F(.034);d=r-F(.0265)-F(.0050)*np.sqrt(np.clip(1-(2*s-1)**2,0,1));L=float((GL-GR_)@HD);m=np.minimum(np.abs(y)-F(.120),np.abs(y-F(L))-F(.120));return np.maximum(d,m)*F(.9)+F(.0006)*fbm(P,60,2)
@sdf('stielringe','silver','itemR',SLO,SHI,.0016)
def _(P):
    q=hm(P);x,y,z=q.T;r=ln(q[:,[0,2]]);L=float((GL-GR_)@HD);e=[slab(np.abs(y-F(v))-F(.0105),r-F(.0270),.0085,.004) for v in(.132,-.132,L+.132,L-.132,YB+.17)]
    c=poly(x,y-F(YB+.030),coffin(.098,.190,.45,.62,.55));k=slab(c,z,.030,.010);k=np.maximum(k,-groove(np.abs(c+F(.014)),np.abs(z)-F(.030),.0018,.003));k=np.minimum(k,slab(crown2d(x,-(y-F(YB+.030)),.026),np.abs(z)-F(.030),.005,.002));fe=slab(poly(np.abs(x),y-F(.330),[(0,-.165),(.010,-.135),(.0075,-.05),(.013,.0),(.0075,.05),(.012,.14),(-.02,.14),(-.02,-.165)]),np.abs(z)-F(.0265),.0055,.002);nn=rivets(np.stack([x,y,np.abs(z)-F(.032)],-1),[(0,v) for v in(.205,.265,.330,.395)],.0060);sp=np.abs(np.mod(y+np.arctan2(z,x)*F(.05/6.2832),.05)-F(.025))-F(.0032);sp=np.maximum(slab(sp,r-F(.0258),.0030,.001),np.maximum(y-F(-.150),-y+F(L+.150)));return U(*e,k,fe,nn,sp)+F(.0006)*fbm(P,50,3)

# ---------- Beine ----------
@sdf('beinknochen','bonedark','thighL',(-.15,.08,.10),(.17,.38,1.48),.0030)
def _(P): a=V(*KN)-V(0,0,.05);b=V(*AN);return U(longbone(P,HIP,KN,.027,2.1,2.0),longbone(P,a,b,.024,2.1,1.7),longbone(P,a+V(-.03,.03,-.01),b+V(-.02,.03,0),.012,1.6,1.7))
LF=(1,.22,0)
@sdf('knieleder','leather','shinL',(-.14,.08,.62),(.20,.40,1.02),.0020)
def _(P):
    d,y,L,q=tubeplate(P,V(*KN)+V(0,0,-.16),V(*KN)+V(0,0,.17),.098,.106,LF,0);f=np.mod(y,.030)/F(.030);d=d-F(.007)*np.sqrt(np.clip(1-(2*f-1)**2,0,1));return np.maximum(np.maximum(shell(d,.012),F(.01)-y),y-F(L-.01))*F(.85)+F(.0010)*fbm(P,60,3)
def legs_(P):
    I=[];S=[];K,A,B=V(*KN),V(*AN),V(*HIP)
    d,y,L,q=tubeplate(P,K+V(.0,0,.02),B,.122,.162,LF,0);fr=np.mod(y,.105)/F(.105);d0=d+F(.012)*fr;I.append(np.maximum(shell(d0,.011),np.maximum(F(.06)-y,y-F(L*.74))));S.append(np.maximum(slab(np.abs(fr-F(.07))*F(.105)-F(.006),d0,.005,.002),np.maximum(F(.06)-y,y-F(L*.70))))
    # Beinroehre mit Wade
    d,y,L,q=tubeplate(P,A+V(-.005,0,-.01),K+V(-.01,0,-.06),.098,.114,LF,1);d=d-F(.016)*np.sin(np.clip(y/F(L),0,1)*np.pi)*(1-F(.6)*(q[:,2]>0));I.append(np.maximum(shell(d,.011),np.maximum(F(.01)-y,y-F(L*.96))))
    for yy in(.030,L*.94): S.append(slab(np.abs(y-F(yy))-F(.013),d,.009,.003))
    ax=norm(K-A);R=basis(norm(V(*LF)),ax);o=lerp(A,K,.46)+R[:,2]*.122;vs=coffin(.220,.480,.70,.56,.25);pat=lambda u,y:np.maximum(vine(y,np.abs(u)-F(.043),.082,.013),np.abs(y)-F(.150));a,b,(u,yy,n,dd)=lid((P-o)@R,vs,.012,.105,.018,.020,.030,.010,seed=41,flu=(.040,.008,-.08),pat=pat);I.append(a);S+=[b,rivets((P-o)@R,walk(vs,.085,.009),.0068,.105,.012),ranke(yy-F(.045),np.abs(u)-F(.044),.105,.017,n-F(.005),.112),slab(np.maximum(np.abs(u)-F(.006),np.abs(yy+F(.02))-F(.17)),n-F(.006),.008,.003)]
    R=basis((1,.22,.10));o=K+R[:,2]*.134+V(0,0,.012);vs=coffin(.245,.310,.62,.50,.36);a,b,(u,yy,n,dd)=lid((P-o)@R,vs,.013,.120,.018,.042,.055,.0,seed=43,flu=(.050,.012,-.02));I.append(a);S+=[b,rivets((P-o)@R,walk(vs,.07,.009),.0070,.120,.012),slab(crown2d(u,yy-F(.012),.034),n-F(.006),.009,.003)]
    s=norm(V(-.22,1,0));o=K+s*.124;a,b,_=lid((P-o)@basis(s),coffin(.150,.190,.62,.5,.34),.010,.10,.013,.016,.030,.0,seed=44);I.append(a);S.append(b)
    return U(*I)+F(.0006)*fbm(P,50,2),U(*S)+F(.0007)*fbm(P,45,3)
@sdf('beinschiene','iron','shinL',(-.20,.04,.11),(.30,.47,1.36),.0021)
def _(P): return legs_(P)[0]
@sdf('beinrand','silver','shinL',(-.20,.04,.11),(.31,.48,1.36),.0018)
def _(P): return legs_(P)[1]
BS=1.86
@sdf('fuss','iron','footL',(-.20,.12,-.005),(.35,.52,.24),.0020)
def _(P): return boot(P,(-.025,.275),BS)
@sdf('fussrand','silver','footL',(-.20,.12,-.005),(.35,.52,.25),.0017)
def _(P):
    q=(P-V(-.030,.275,0))@FR/F(BS);b=boot(P,(-.025,.275),BS);r=[slab(np.abs(q[:,2]*F(BS)-F(.014))-F(.011),b,.0055,.002)]
    l=q[:,0]/F(.72)/F(.036);fr=l-np.floor(l);r.append(np.where((q[:,0]>.03)&(q[:,0]<.12),slab(np.abs(fr-F(.90))*F(.036*.72*BS)-F(.0028),b,.0030,.001),.02));k=np.stack([q[:,1]*F(BS),q[:,0]*F(BS)-F(.15),q[:,2]*F(BS)-F(.115)],-1)
    return U(*r)+F(.0006)*fbm(P,50,3)

# ---------- Tuch (echt gerechnet) ----------
def body_col(o=.03):
    def fn(P):
        q=P.copy();q[:,1]=np.abs(q[:,1]);d=np.maximum(bod(P,o+.052*1.0),F(1.0)-P[:,2]);d=smin(d,U(cap(q,HIP,KN,.150+o,.130+o),cap(q,KN,AN,.150+o,.115+o)),.05)
        t,y,z=cr(P);return np.minimum(d,slab(oc(y,z),t-F((CX0-CX1)/2),(CX0-CX1)/2)-F(.022))
    return baked(fn,(-1.45,-.95,-.05),(.75,.95,2.40),.016)
@part('umhang','cloth','capeA')
def _():
    u,t=g2(118,120);a=(u-.5)*2;w=.580+.26*t;X=np.stack([RX-.010-.36*t**1.15+.034*np.cos(a*np.pi*8)*(.75+t*.5),a*w,RZ-.012-1.60*t],-1).astype(F);X[...,2]=np.maximum(X[...,2],.03)
    return cloth(X,(t<.012).astype(F),body_col(),3,11,.0042,wind=(-2.0,1.0,0),bot=.20,side=.10,holes=.66)
def tab(s,L,wd,seed,wind,yc=0.):
    u,t=g2(44,86);a=(u-.5)*2;z=1.395-L*t;y=yc+a*(wd+.035*t);o=.036+.02*np.clip(t*12,0,1);ax=np.interp(z,ZT,AT)+o;bx=np.interp(z,ZT,BT)+o;x=ax*np.sqrt(np.clip(1-(y/bx)**2,.05,1))+.012+.013*np.cos(a*8+seed)*t
    return cloth(np.stack([s*x,y,z],-1).astype(F),(t<.02).astype(F),baked(lambda P:np.minimum(np.maximum(bod(P,.040),F(1.05)-P[:,2]),U(*[cap(P*V(1,k,1),A,B,r,q) for k in(-1,1) for A,B,r,q in((HIP,KN,.165,.150),(KN,AN,.165,.135))])),(-.7,-.6,-.05),(.75,.6,1.6),.014),4,seed,.0040,wind=wind,bot=.17,side=.08,holes=.60)
@part('schurzV','cloth','skirtF')
def _(): return tab(1,1.12,.125,21,(1.2,0,0))
@part('schurzH','cloth','skirtB')
def _(): return tab(-1,.98,.170,31,(-.8,0,0))
@part('schultertuch','cloth','chest')
def _():      # kurzer, zerschlissener Kragen unter den Schulterplatten
    u,t=g2(150,26);a=u*2*np.pi-np.pi;L=.235-.060*np.exp(-(a/.4)**2);q=1+(.05+.10*t)*(1+np.sin(a*17+.6*np.sin(a*3)))/2;X=np.stack([(.205+.235*t)*np.cos(a)*q+.004,(.225+.235*t)*np.sin(a)*q,2.236+.012*np.cos(a*17)*(1-t)-L*t*.55],-1).astype(F);X[-1]=X[0]
    def c(P):
        l=(P-CO)@CB;return U(bod(P,.030),slab(poly(l[:,0],l[:,1],CV),l[:,2],.040,.0))
    Z=finish(drape(X,(t<.045).astype(F),baked(c,(-.6,-.65,1.7),(.6,.65,2.4),.012),closed=True,seed=43,steps=160),4,6);U_,T=g2(*Z.shape[:2]);k=np.stack([np.cos(U_*2*np.pi)*3,np.sin(U_*2*np.pi)*3,T*0],-1).astype(F)
    return sheet(*glatt(Z,T<.98-.42*(.5+.5*noise(k,1.3,7)+.35*noise(k,5,8)).clip(0,1)),.0042)
FB=[(V(.262,s*.205,2.148),norm(V(.80,s*.42,.62))) for s in(-1,1)]
@sdf('fibeln','silver','chest',(.17,-.29,2.05),(.36,.29,2.25),.0009)
def _(P):
    d=None
    for o,n in FB:
        q=(P-o)@basis(n);vs=coffin(.074,.094,.62,.5,.32);a,b,(u,y,m,e)=lid(q,vs,.010,0,.009,.012,.014,seed=77,wear=.0008,dent=.0008);k=U(a,b,slab(crown2d(u,y-F(.004),.017),m-F(.005),.006,.002),box(q,(0,0,-.018),(.010,.010,.016),.003));d=k if d is None else np.minimum(d,k)
    return d
@part('brustkette','silver','chest')
def _():
    a,b=[o+n*.012+V(0,0,-.040) for o,n in FB];out=[]
    for dz,L in((.040,.028),(.205,.034)): p=sag(a,b,dz,50);p[:,0]+=(.122*np.sin(np.linspace(0,np.pi,50))**.6).astype(F);out.append(chain(p,L,L*.14,int(dz*100)))
    return join(out)
@part('hammertuch','cloth','itemR')
def _():
    u,t=g2(26,64);a=(u-.5)*2;p0=GR_+HD*.335;w=.050+.040*np.sqrt(t);X=p0+HD*(a*w)[...,None]*V(1,1,.55)+np.stack([.036+.05*t+.014*np.cos(a*7)*(.5+t),0*t,-.66*t],-1);X=X.astype(F)
    return cloth(X,(t<.02).astype(F),lambda P:cap(P,GR_-HD*.3,GR_+HD*.5,.034),5,17,.0036,wind=(1.2,-1.6,0),bot=.22,side=.10,holes=.62,steps=200)
@sdf('hammerknoten','cloth','itemR',GR_+HD*.335-.13,GR_+HD*.335+.13,.0016)
def _(P):
    q=hm(P);y=q[:,1]-F(.335);r=ln(q[:,[0,2]]);a=np.arctan2(q[:,2],q[:,0]);k=y+F(.010)*np.sin(a+1);f=np.abs(np.mod(k,.022)-F(.011));d=np.maximum(np.sqrt(np.maximum(np.abs(r-F(.033))-F(.002),0)**2+np.maximum(f-F(.004),0)**2)-F(.0055),np.abs(y)-F(.058))
    return smin(d,ell(np.stack([q[:,0],y,q[:,2]],-1),(.0,.0,.042),(.024,.032,.018),rot(0,0,25))-F(.003)*np.sin(q[:,0]*F(260)+y*F(120)),.008)+F(.0012)*fbm(P,55,3)
def parts(only=None):
    r=fig.build(only=only);out=[]
    for n,m,b,g in r:
        if b in('thighL','shinL','footL') or n in('hueftplatten','hueftrand'): out+=[(n,m,b,g),(n+'_R',m,b.replace('L','R') if b!='hips' else b,mirror(g))]
        elif b=='clav': out+=[(n,m,'clavL',g),(n+'_R',m,'clavR',mirror(g))]
        else: out.append((n,m,b,g))
    return out
CLOSE={'kopf':dict(target=(-.05,0,2.52),span=1.05,az=-26,el=6),'brust':dict(target=(.1,0,1.85),span=1.25,az=-24,el=8),'hammer':dict(target=(.48,-.95,2.2),span=1.1,az=-20,el=6),'gruft':dict(target=(-.5,0,2.3),span=1.6,az=155,el=14),'haende':dict(target=(.4,-.1,1.5),span=.95,az=-8,el=12),'bein':dict(target=(.05,.0,.55),span=1.35,az=-30,el=10)}

JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.45)),'spine':('hips',(0,0,1.60)),'chest':('spine',(0,0,1.80)),'head':('chest',(0,0,2.28)),'jaw':('head',(.03,0,2.42)),
 'capeA':('chest',(RX,0,RZ)),'capeB':('capeA',(-.82,0,.90)),'skirtF':('hips',(.28,0,1.38)),'skirtB':('hips',(-.28,0,1.38)),
 'clavL':('chest',(-.01,.24,2.20)),'clavR':('chest',(-.01,-.24,2.20)),
 'armL':('chest',SH),'foreL':('armL',EL_),'handL':('foreL',tuple(float(v) for v in WL)),'itemL':('handL',tuple(float(v) for v in GL)),
 'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',tuple(float(v) for v in WRr)),'itemR':('handR',tuple(float(v) for v in GR_)),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',(HIP[0],-HIP[1],HIP[2])),'shinR':('thighR',(KN[0],-KN[1],KN[2])),'footR':('shinR',(AN[0],-AN[1],AN[2]))}
