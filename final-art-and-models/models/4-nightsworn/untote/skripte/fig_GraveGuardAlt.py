"""UN_GraveGuard, Grabwaechter: Skelett der begrabenen Leibgarde. Schuppenpanzer aus Sargdeckeln, Sargdeckel-Schild, kurzes Grabschwert."""
from untot import *
H=1.9
fig=Fig('GraveGuard');sdf=fig.sdf;part=fig.part
# ---------- Masse ----------
HO=(.035,0,1.735)                                  # Schaedelmitte
SH,EL_,WR=(0,.200,1.475),(-.035,.300,1.215),(.115,.335,1.045)          # linker Arm (Schild)
SR,ER,WRr=(0,-.200,1.475),(-.045,-.335,1.215),(.055,-.385,.985)        # rechter Arm (Schwert)
HIP,KN,AN=(0,.095,.965),(.035,.135,.515),(-.015,.165,.095)
ZT=[.66,.80,.95,1.06,1.12,1.24,1.36,1.45,1.52,1.57]
AT=[.215,.190,.160,.130,.122,.142,.162,.150,.105,.080];BT=[.245,.225,.190,.158,.150,.180,.212,.205,.130,.085]
torso=profil(ZT,AT,BT)
def hole(P):   # aufgerissene Stelle rechts an den Rippen
    return ell(P,(.085,-.165,1.215),(.105,.095,.088))+.022*noise(P,26,4)
def hem(p): return .715+.055*float(noise(np.array([[np.arctan2(p[1],p[0])*1.6,0,0]],F),2.2,3)[0])

# ---------- Kopf ----------
@sdf('schaedel','bone','head',(-.10,-.095,1.60),(.155,.095,1.865),.00085)
def _(P): return skull(HO,.0095)(P)
@sdf('hals','bonedark','neck',(-.12,-.07,1.44),(.06,.07,1.72),.0016)
def _(P): return U(*[vertebra(P,(-.028+.012*np.sin(k*.8),0,1.475+k*.030),rot(0,6-k*3,0),1.05) for k in range(7)])
def helm(P):
    q=P-V(*HO);x,y,z=q.T;f=coffin(.198,.300,.56,.74,.36);w=F(.0018)*fbm(P,30,3,5)
    d=poly(y,z+F(.012),f);s=poly(x,z,[(.100,-.112),(.118,.035),(.074,.112),(-.03,.130),(-.100,.075),(-.116,-.02),(-.100,-.095),(-.128,-.158),(-.05,-.175),(.03,-.150)]);t=poly(x,y,[(.126,.0),(.098,.054),(.015,.102),(-.07,.090),(-.126,.038),(-.126,-.038),(-.07,-.090),(.015,-.102),(.098,-.054)])
    return smax(smax(d,s,.010),t,.010)+w
def face(P,g=0.):   # Gesichtsoeffnung in Sargform
    q=P-V(*HO);return np.maximum(poly(q[:,1],q[:,2]+F(.047),coffin(.112,.165,.66,.50,.30))-F(g),-(q[:,0]-F(.030)))
@sdf('helm','iron','head',(-.13,-.14,1.46),(.18,.14,1.89),.0013)
def _(P):
    d=helm(P);y=P[:,1];return np.maximum(np.maximum(d,-(d+F(.0045))),-face(P))-F(.0045)*np.exp(-(y/.006)**2)*(P[:,2]>1.79)
@sdf('helmrand','silver','head',(-.17,-.15,1.46),(.19,.15,1.90),.0011)
def _(P):
    d=helm(P);q=P-V(*HO);fc=face(P);r=slab(np.abs(fc-F(.006))-F(.006),d+F(.001),.0055,.002);r=np.where(q[:,0]>.028,r,.01)
    band=slab(np.abs(q[:,2]-F(.046)-F(.12)*(q[:,0]-F(.12)))-F(.0085),d,.0038,.0015);band=np.where(q[:,0]<.115,band,.01)
    nas=slab(np.maximum(np.abs(q[:,1])-F(.0095)-F(.10)*np.maximum(-q[:,2]+F(.03),0),np.abs(q[:,2]-F(.008))-F(.034)),q[:,0]-F(.114),.0045,.002)
    kamm=slab(np.abs(q[:,1])-F(.0055),np.maximum(np.abs(d)-F(.010),-(q[:,2]-F(.058))),.0,.0)
    return smin(U(r,band,kamm),nas,.004)+F(.0006)*fbm(P,70,3,2)

# ---------- Rumpf ----------
@sdf('rippen','bone','chest',(-.18,-.21,1.02),(.17,.21,1.50),.0017)
def _(P):
    d=tube(P,[(-.085,0,1.02),(-.10,0,1.2),(-.095,0,1.36),(-.05,0,1.5)],[.02]*4)
    q=P.copy();q[:,1]=np.abs(q[:,1])
    for k in range(9):
        z=1.455-k*.040;s=np.interp(k,[0,3,6,8],[.60,.93,1.0,.86]);a=np.radians(np.linspace(178,28 if k<6 else 70,10));pts=[(np.interp(z,ZT,AT)*.80*s*np.cos(t),np.interp(z,ZT,BT)*.84*s*np.sin(t),z+.022-.055*np.sin((np.pi-t)*.62)) for t in a]
        d=np.minimum(d,tube(q,pts,.0072)-F(.0014)*noise(P,40))
    return smin(d,box(P,(.118,0,1.36),(.007,.018,.075),.006),.006)+F(.0004)*fbm(P,80,2)
@sdf('unterkleid','under','chest',(-.24,-.27,.72),(.24,.27,1.56),.0030)
def _(P):
    d=torso(P,-.007);return smax(np.maximum(np.maximum(d,-(d+F(.006))),np.maximum(.742+.03*noise(P,20)-P[:,2],P[:,2]-1.545)),-hole(P)+F(.004),.004)
def scale_mesh():
    vs=coffin(.047,.070,.72,.50,.34)
    def fn(q):
        a,b=plate(q,vs,.0034,.055,.0052,.0045,.0006,.0004);return U(a,b+F(.0014),ell(q,(0,.024,.003),(.0042,.0042,.003)))
    return mesh(fn,(-.028,-.039,-.012),(.028,.039,.010),.0011*DETAIL)
SC=lambda P:torso(P,.004)
def keep(p,r):
    return p[2]>hem(p)+.02 and hole(p[None])[0]>.012 and r.random()>.018
@part('schuppen','scale','chest')
def _(): return shingle(SC,np.arange(1.475,1.055,-.0365),scale_mesh(),.0400,8,keep,seed=1)
@part('schuppenrock','scale','skirtF')
def _(): return shingle(SC,np.arange(1.050,.70,-.0365),scale_mesh(),.0415,10,keep,seed=2)
@sdf('guertel','leather','hips',(-.2,-.23,1.02),(.2,.23,1.13),.0014)
def _(P):
    z=P[:,2]-1.075-.012*P[:,0];d=torso(P,.021);return slab(np.maximum(np.abs(z)-F(.025),np.abs(d)-F(.0045)),0*z,.0,0)-F(.0015)+F(.0015)*sstep(.004,.0,np.abs(np.abs(z)-F(.018)))+F(.0012)*fbm(P,50,3)
BK=V(np.interp(1.075,ZT,AT)+.030,0,1.075);RB=basis((1,0,.0))
@sdf('schnalle','silver','hips',(.12,-.065,1.0),(.20,.065,1.15),.0009)
def _(P):
    q=(P-BK)@RB;a,b=plate(q,coffin(.088,.118,.6,.5,.3),.006,.16,.010,.004,.0008,.0008);u,y,n=curved(q,.16);return U(a,b,slab(crown2d(u,y-F(.004),.024),n-F(.006),.005,.002))
def hang(y0,z0,x0,z1,s):
    return chain(sag((x0,y0,z0),(x0+.012,y0+.004,z1),0,20),.019,.0026,s)
KP=[(.128,-.098,1.052,.90,.030),(.122,.108,1.052,.93,.026)]
@part('ketten','silver','hips')
def _(): return join([hang(y,z,x+.028,e+.028,i) for i,(x,y,z,e,r) in enumerate(KP)]+[chain(sag((.150,-.055,1.055),(.03,-.200,1.050),.075),.019,.0026,5)])
@part('siegel','seal','hips')
def _(): return join([place(mesh(lambda q:seal(q,r,i),(-.04,-.04,-.008),(.04,.04,.012),.0008*DETAIL),(x+.050,y+.004,e),basis((1,.15*np.sign(y),.12))) for i,(x,y,z,e,r) in enumerate(KP)])
@part('pergament','parch','hips')
def _(): return join([place(strip_paper(.026,.15+.03*i,i+k*3),(x+.045,y+.004+(-.009 if k else .009),e),basis((1,.15*np.sign(y),.10),(.0,.10 if k else -.10,1))) for i,(x,y,z,e,r) in enumerate(KP) for k in(0,1)])
# Huefttaschen: je ein Sargdeckel ueber den Schuppen
def tasset(s):
    o=V(.035,s*.232,.915);R=basis((.16,s*1,.30),(0,-s*.0,1))
    return o,R,coffin(.165,.265,.70,.48,.26)
@sdf('hueftplatten','iron','hips',(-.09,.13,.75),(.16,.31,1.08),.0014)
def _(P): o,R,vs=tasset(1);return plate((P-o)@R,vs,.0055,.13,.013,.010,.0022,.0025,3)[0]
@sdf('hueftrand','silver','hips',(-.09,.13,.75),(.16,.31,1.08),.0012)
def _(P): o,R,vs=tasset(1);q=(P-o)@R;return U(plate(q,vs,.0055,.13,.013,.010,.0022,.0025,3)[1],plate(q,coffin(.055,.105,.62,.5,.3),.012,.13,.006,.004)[0])

# ---------- Schulterplatten und hohe Rueckenplatte ----------
def pauldron(k):
    a=[(.200,1.553,.50,.240,.265),(.290,1.448,.17,.205,.155),(.316,1.372,.05,.180,.140)][k];y,z,up,w,h=a
    n=np.array((0,np.cos(up*1.9),np.sin(up*1.9)));o=V(-.005,y,z);R=basis(n,(0,-n[2],n[1]));return o,R,coffin(w,h,.66 if k==0 else .92,.70,.34 if k==0 else .45),(.125,.105,.095)[k]
def pl(P,k,i): o,R,vs,r=pauldron(k);return plate((P-o)@R,vs,.0065,r,.014,.012 if k==0 else .006,.0024,.003,k+7)[i]
@sdf('schulter','iron','clav',(-.15,.05,1.27),(.15,.39,1.70),.0014)
def _(P): return U(*[pl(P,k,0) for k in range(3)])
@sdf('schulterrand','silver','clav',(-.15,.05,1.27),(.15,.39,1.70),.0012)
def _(P):
    o,R,vs,r=pauldron(0);q=(P-o)@R;u,y,n=curved(q,r);n=n-F(.012)*(1-np.minimum(np.abs(u)/.12,1))
    return U(*[pl(P,k,1) for k in range(3)],rivets(q,walk(vs,.052,.0065),.0048,r,.006),slab(crown2d(u,y-F(.012),.036),n-F(.003),.0048,.002),slab(np.maximum(np.abs(u)-F(.004),np.abs(y+F(.075))-F(.035)),n-F(.003),.0045,.002))
BO,BR,BV=V(-.198,0,1.560),basis((-1,0,.13)),coffin(.285,.560,.58,.50,.27)
@sdf('ruecken','iron','chest',(-.30,-.17,1.24),(-.10,.17,1.88),.0015)
def _(P): return plate((P-BO)@BR,BV,.008,.24,.018,.016,.003,.004,11)[0]
@sdf('rueckenrand','silver','chest',(-.30,-.17,1.24),(-.10,.17,1.88),.0012)
def _(P):
    q=(P-BO)@BR;u,y,n=curved(q,.24);n=n-F(.016)*(1-np.minimum(np.abs(u)/.1425,1))
    return U(plate(q,BV,.008,.24,.018,.016,.003,.004,11)[1],rivets(q,walk(BV,.062,.009),.0058,.24,.007),slab(crown2d(u,y-F(.105),.062),n-F(.004),.006,.0025),slab(lid2d(u,y-F(.085),.17,.27,.0035),n-F(.004),.0045,.0015))
@sdf('kragen','iron','chest',(-.15,-.15,1.47),(.15,.15,1.62),.0014)
def _(P):
    x,y,z=P.T;a=np.arctan2(y,x);R=.108+.10*(1.575-z)+.0*a;hx=poly(x,y,[((.112+.0)*np.cos(t)*.95-.012,.112*np.sin(t)) for t in np.radians(np.arange(0,360,60))])-F(.55)*np.maximum(F(1.565)-z,0)
    top=z-1.585-.014*np.cos(a)*-1;d=np.maximum(np.maximum(np.abs(hx)-F(.0032),top),1.495-z);l=np.abs(z-1.528)-F(.004);return np.maximum(d,-np.maximum(l,-(hx-F(.0015))))+F(.0015)*fbm(P,40,3)

# ---------- Kerzen auf der linken Schulter ----------
def on_p(lx,ly,r,h):
    o,R_,vs,c=pauldron(0);a=lx/c;q=o+R_@V((c+.006)*np.sin(a),ly,(c+.006)*np.cos(a)-c);return (*[float(k) for k in q],r,h)
CD=[on_p(.066,.020,.0135,.052),on_p(.034,.040,.0115,.034),on_p(.060,-.014,.0125,.024)]
@sdf('kerzen','wax','clavL',(-.14,.06,1.48),(.05,.32,1.75),.0009)
def _(P):
    d=candles(P,CD,3);u=pl(P,0,0);pool=np.maximum(u-F(.007)-F(.004)*noise(P,40,2),ell(P,(CD[0][0]+.012,CD[0][1]+.005,CD[0][2]-.012),(.052,.050,.045))+F(.008)*noise(P,55,8));return smin(d,pool,.007)
@sdf('docht','under','clavL',(-.14,.06,1.5),(.05,.32,1.76),.0006)
def _(P): return wicks(P,CD)
@sdf('flamme','flame','clavL',(-.14,.06,1.5),(.05,.32,1.80),.0008)
def _(P): return flames(P,CD[:2])

# ---------- Arme ----------
def brace(P,e,w,out,i):
    e,w=V(*e),V(*w);n=norm(e-w);o=lerp(e,w,.48)+norm(V(*out)-n*(V(*out)@n))*.030;R=basis(norm(V(*out)-n*(V(*out)@n)),n);q=(P-o)@R
    vs=coffin(.108,.205,.74,.56,.28);r=plate(q,vs,.005,.040,.010,.006,.0018,.002,21)[i]
    if i: r=np.minimum(r,rivets(q,walk(vs,.05,.005),.0038,.040,.005))
    return r
def cop(P,e,out,i):
    out=norm(out);q=(P-V(*e)-out*.030)@basis(out);return plate(q,coffin(.095,.115,.66,.55,.36),.0055,.055,.010,.014,.0018,.002,31)[i]
for sd,s,e,w,out,eo in(('L',SH,EL_,WR,(.25,1,.25),(-.55,.8,.1)),('R',SR,ER,WRr,(.05,-1,.1),(-.6,-.75,.1))):
    lo=np.minimum(np.minimum(s,e),w)-.075;hi=np.maximum(np.maximum(s,e),w)+.075
    fig.sdf('armknochen'+sd,'bone','arm'+sd,lo,hi,.0014)(lambda P,s=s,e=e,w=w:arm_bones(P,s,e,w))
    fig.sdf('armwickel'+sd,'shroud','arm'+sd,lo,hi,.0014)(lambda P,s=s,e=e,w=w:wraps(P,s,e,w)+F(.001)*fbm(P,60,3))
    fig.sdf('armschiene'+sd,'iron','fore'+sd,lo,hi,.0013)(lambda P,e=e,w=w,out=out,eo=eo:U(brace(P,e,w,out,0),cop(P,e,eo,0)))
    fig.sdf('armrand'+sd,'silver','fore'+sd,lo,hi,.0011)(lambda P,e=e,w=w,out=out,eo=eo:U(brace(P,e,w,out,1),cop(P,e,eo,1)))
# ---------- Schwert: lokal y = Klinge ----------
GY=norm((.80,-.05,-.60));HRr=hand_frame(V(*WRr)-V(*ER),GY,(0,1,0));GO=V(*WRr)+HRr@V(.078,0,.026)
SWR=np.stack([norm(np.cross(GY,(0,1,0))),GY,np.cross(norm(np.cross(GY,(0,1,0))),GY)],-1).astype(F)
def sw(P): return (P-GO)@SWR
slo,shi=GO+V(-.15,-.13,-.48),GO+V(.60,.13,.15)
@sdf('handR','bone','handR',V(*WRr)-.14,V(*WRr)+.14,.0010)
def _(P): return fist((P-V(*WRr))@HRr,1.12,.0145)+F(.0003)*fbm(P,120,2)
@sdf('klinge','steel','itemR',slo,shi,.0013)
def _(P):
    x,y,z=sw(P).T;w=np.interp(y,[.05,.12,.46,.58,.63],[.038,.036,.041,.030,.0]).astype(F);e=np.abs(x)-w+F(.006)*np.maximum(noise(P,38,2)-F(.35),0)+F(.003)*np.maximum(noise(P,110,5)-F(.2),0)
    th=np.minimum(F(.0062),np.maximum(-e,0)*F(.34)+F(.0004))-F(.0028)*sstep(.0085,.005,np.abs(x))*(y<.40);d=np.maximum(np.maximum(e*.95,(np.abs(z)-th)*F(.92)),np.maximum(.04-y,y-F(.63)));return d+F(.0004)*fbm(P,60,3,3)
@sdf('gefaess','silver','itemR',slo,shi,.0011)
def _(P):
    q=sw(P);x,y,z=q.T;g=slab(poly(x,y,[(-.078,.052),(-.090,.078),(-.060,.070),(0,.082),(.060,.070),(.090,.078),(.078,.052),(0,.046)]),z,.0125,.004)
    k=slab(poly(x,y+F(.098),coffin(.052,.066,.62,.55,.34)[::1]),z,.0125,.005);r=slab(crown2d(x,y+F(.096),.014),np.abs(z)-F(.012),.0028,.001)
    return U(g,smax(k,-(slab(poly(x,y+F(.098),coffin(.034,.046,.62,.55,.34)),np.abs(z)-F(.0125),.0025)),.001),r)+F(.0005)*fbm(P,70,3)
@sdf('griff','leather','itemR',slo,shi,.0011)
def _(P): q=sw(P);y=q[:,1];return np.maximum(np.sqrt((q[:,0]*.86)**2+(q[:,2]*1.1)**2)-F(.0132)-F(.0016)*np.abs(np.sin(y*230+q[:,0]*60)),np.abs(y+F(.008))-F(.062))

# ---------- Schild: Sargdeckel, lokal x quer, y hoch, z aussen ----------
SO,SRt=V(.215,.415,.905),basis((.80,.60,.05),(0.03,-.02,1));SV=coffin(.56,1.16,.60,.50,.25);RS=.75
def sq(P): return (P-SO)@SRt
def shp(P):
    q=sq(P);u,y,n=curved(q,RS);p=np.stack([u,y,n*0],-1).astype(F);bite=np.maximum(ell(p,(.255,.10,0),(.045,.055,9)),-1)+.020*noise(p,30,5);b2=ell(p,(-.15,-.56,0),(.06,.035,9))+.02*noise(p,34,6)
    d=poly(u,y,SV);return u,y,n,np.maximum(d,-np.minimum(bite,b2)),d,p
slo2,shi2=V(-.02,.10,.28),V(.42,.72,1.52)
@sdf('schildholz','wood','itemL',slo2,shi2,.0017)
def _(P):
    u,y,n,d,_,p=shp(P);k=(u+.28)/.080+.03*np.sin(y*3);fr=np.abs(k-np.round(k))*.080;gr=.0010*fbm(np.stack([u*9,y*.6,np.floor(k+.5)*3],-1).astype(F),14,3)
    off=.0025*noise(np.stack([np.round(k)*5.,k*0,k*0],-1).astype(F),1.,2);return np.maximum(slab(d,n-off,.0105,.003),-(np.maximum(fr-F(.0016),-(np.abs(n)-F(.006)))))+gr
@sdf('schildfeld','paint','itemL',slo2,shi2,.0016)
def _(P):
    u,y,n,d,_,p=shp(P);i=poly(u,y,coffin(.40,.955,.58,.48,.25));c=F(.011)*(1-np.minimum(np.abs(u)/.2,1));cr=np.abs(u+.055-.10*(y-.1)+.018*noise(p,14,4));crack=np.where((y>-.12)&(y<.38),cr-.0016,1.)
    return np.maximum(slab(np.maximum(i,d+F(.02)),n-F(.0125)-c,.0055,.0045),-crack)+F(.0009)*fbm(np.stack([u*5,y,n*0],-1).astype(F),16,3,3)
@sdf('schildbeschlag','silver','itemL',slo2,shi2,.0013)
def _(P):
    u,y,n,d,d0,p=shp(P);c=F(.011)*(1-np.minimum(np.abs(u)/.2,1));rim=slab(np.abs(d0+F(.013))-F(.017),n,.0165,.004);rim=np.maximum(rim,-(-d-F(.0)) if 0 else d-F(.0045))
    inn=slab(np.abs(poly(u,y,coffin(.40,.955,.58,.48,.25))+F(.004))-F(.0055),n-F(.018),.0045,.002);q=sq(P)
    b=[slab(np.maximum(np.abs(y-yy-F(.02)*np.abs(u)/.2)-F(.017),np.abs(u)-hw),n-F(.0165)-c,.0050,.0018) for yy,hw in((-.235,.205),(-.43,.170))]
    cw=slab(crown2d(u,y-F(.135),.135),n-F(.0165)-c,.0095,.004);sp=slab(np.maximum(np.abs(u)-F(.013),np.abs(y)-F(.475)),n-F(.0150)-c,.0050,.002);kn=slab(poly(u,y-F(.052),coffin(.050,.060,.6,.55,.36)),n-F(.0165)-c,.0150,.005)
    rv=np.maximum(rivets(q,walk(SV,.078,.013),.0075,RS,.0165),d-F(.004));r2=rivets(q,[(x,yy+.02*abs(x)/.2) for yy in(-.235,-.43) for x in(-.15,-.09,.09,.15)],.0062,RS,.0245)
    return U(rim,inn,*b,cw,sp,kn,rv,r2)+F(.0009)*fbm(P,55,3,4)
@sdf('schildgriff','leather','itemL',slo2,shi2,.0015)
def _(P): return U(*[slab(np.maximum(np.abs(np.sqrt(((sq(P)[:,0]-F(x0))/.055)**2+((sq(P)[:,2]+F(.008))/dp)**2)-1)*F(.05)-F(.0028),sq(P)[:,2]+F(.004)),sq(P)[:,1]-F(yy),.017,.002) for x0,yy,dp in((.0,.135,.060),)])
WL=V(*WR);HL=hand_frame(V(*WR)-V(*EL_),(0,0,1),(.75,.66,0))
@sdf('handL','bone','handL',WL-.14,WL+.14,.0010)
def _(P): return fist((P-WL)@HL,1.10,.0145)+F(.0003)*fbm(P,120,2)
@sdf('schildstange','iron','itemL',WL-.16,WL+.18,.0012)
def _(P): c=WL+HL@V(.0858,0,.0286);n=SRt[:,2];return tube(P,[c+V(0,0,-.085)+n*.045,c+V(0,0,-.075),c+V(0,0,.075),c+V(0,0,.085)+n*.045],.0135,.008)
@sdf('schildwachs','wax','itemL',slo2,shi2,.0012)
def _(P):
    u,y,n,d,d0,p=shp(P);r=np.random.default_rng(5);e=None
    for x in(-.125,-.095,-.06,-.02,.035,.07,.10): l=r.uniform(.05,.20);k=tube(np.stack([u,y,n-F(.017)],-1),[(x,.585,0),(x+.003,.57-l*.6,.001),(x+.001,.57-l,.001)],[.0085,.0055,.0085]);e=k if e is None else smin(e,k,.010)
    return smin(e,slab(np.maximum(np.abs(y-.583)-F(.010)-F(.006)*noise(p,30),np.abs(u)-F(.135)),n,.019,.004),.012)

# ---------- Beine ----------
def leg(P): 
    d=longbone(P,HIP,KN,.0175,2.1,2.0);a=V(*KN)-V(0,0,.03);b=V(*AN)
    return U(d,longbone(P,a+V(.006,-.008,0),b+V(.004,-.010,.01),.0150,2.1,1.7),longbone(P,a+V(-.018,.022,-.01),b+V(-.012,.022,.005),.0078,1.6,1.7),ell(P,V(*KN)+V(.036,0,0),(.014,.022,.025)))
@sdf('beinknochen','bonedark','thighL',(-.09,.03,.04),(.10,.24,1.0),.0017)
def _(P): return leg(P)
GR=basis((1,.22,.03),(-.05,.05,1));GOO=V(.050,.158,.302)
def legpl(P,i):
    q=(P-GOO)@GR;vs=coffin(.150,.405,.72,.60,.24);a=plate(q,vs,.006,.056,.012,.016,.0022,.003,41,.014)[i]
    k=(P-V(*KN)-V(.052,.010,.0))@basis((1,.18,.12));vk=coffin(.128,.165,.66,.52,.36);b=plate(k,vk,.0065,.062,.012,.020,.002,.002,42)[i]
    if i: a=U(a,rivets(q,walk(vs,.07,.006),.0045,.055,.006))
    return np.minimum(a,b)
@sdf('beinschiene','iron','shinL',(-.05,.04,.09),(.14,.27,.63),.0014)
def _(P): return legpl(P,0)
@sdf('beinrand','silver','shinL',(-.05,.04,.09),(.14,.27,.63),.0012)
def _(P): return legpl(P,1)
@sdf('beinwickel','shroud','shinL',(-.12,.05,.09),(.12,.27,.52),.0016)
def _(P):
    a,b=V(*KN)+V(-.004,.006,-.03),V(*AN)+V(-.004,.006,.01);return U(rings(P,lerp(a,b,.20),lerp(a,b,.42),.040,4,.007,.35,4),rings(P,lerp(a,b,.62),lerp(a,b,.95),.043,5,.007,.35,6))+F(.0012)*fbm(P,60,3)
@sdf('fuss','iron','footL',(-.13,.05,-.005),(.24,.32,.16),.0015)
def _(P): return boot(P,AN)
@sdf('fussrand','silver','footL',(-.13,.05,-.005),(.24,.32,.17),.0013)
def _(P):
    q=(P-V(-.02,.165,0))@FR;return U(slab(np.abs(q[:,2]-F(.013))-F(.007),boot(P,AN),.0035,.0015),slab(np.abs(q[:,2]-F(.108)-F(.1)*q[:,0])-F(.007),(np.sqrt(((q[:,0]+.018)/1.25)**2+q[:,1]**2)-F(.047)),.0045,.002))

# ---------- Tuch (echt gerechnet) ----------
def body_col(o=.024,legs=False,arm=False):
    def fn(P):
        q=P.copy();q[:,1]=np.abs(q[:,1]);d=np.maximum(torso(P,o),.70-P[:,2])
        if legs: d=smin(d,U(cap(q,HIP,KN,.075,.080),cap(q,KN,AN,.088,.080)),.05)
        if arm: d=smin(d,cap(q,(0,.12,1.475),(-.02,.28,1.44),.075,.070),.05)
        return d
    return baked(fn,(-.55,-.55,-.05),(.55,.55,1.75))
@part('umhang','cloth','capeA')
def _():
    u,t=g2(66,90);a=(u-.5)*2;w=.170+.16*t;X=np.stack([-.150-.16*t**.6+.022*np.cos(a*24)*(.25+t)+.05*a*a*(1-t),a*w,1.520-1.02*t],-1).astype(F)
    return cloth(X,(t<.02).astype(F),body_col(.024,True),6,11,wind=(-2.2,.8,0),bot=.20,side=.10,holes=.50)
def tab(s,L,wd,seed,wind):
    u,t=g2(36,60);a=(u-.5)*2;z=1.062-L*t;y=a*(wd+.03*t);ax=np.interp(z,ZT,AT)+.026;bx=np.interp(z,ZT,BT)+.026;x=ax*np.sqrt(np.clip(1-(y/bx)**2,.05,1))+.008+.010*np.cos(a*8+seed)*t
    return cloth(np.stack([s*x,y,z],-1).astype(F),(t<.02).astype(F),body_col(.019,True),7,seed,wind=wind,bot=.20,side=.08,holes=.54)
@part('schurzV','cloth','skirtF')
def _(): return tab(1,.70,.105,21,(1.5,0,0))
@part('schurzH','cloth','skirtB')
def _(): return tab(-1,.60,.110,31,(-.8,0,0))
@part('mantel','cloth','chest')
def _():
    n=150;u,t=g2(n,34);a=u*2*np.pi-np.pi;r=.118+.235*t;X=np.stack([-.012+r*np.cos(a)*.95,r*np.sin(a)*1.06,1.600-.02*t+.012*np.sin(a*13)*t],-1).astype(F);X[-1]=X[0]
    Z=finish(drape(X,(t<.04).astype(F),body_col(.026,arm=True),closed=True,seed=41,steps=200),6,4);U_,T=g2(*Z.shape[:2]);c=np.stack([np.cos(U_*2*np.pi)*3,np.sin(U_*2*np.pi)*3,T*0],-1).astype(F)
    return sheet(Z,T<.97-.30*(.5+.5*noise(c,1.2,7)+.3*noise(c,5,8)).clip(0,1),.0030)
def parts(only=None):
    r=fig.build(only=only);out=[]
    for n,m,b,g in r:
        if b in('thighL','shinL','footL') or n in('hueftplatten','hueftrand'): out+=[(n,m,b,g),(n+'_R',m,b.replace('L','R') if b!='hips' else b,mirror(g))]
        elif b=='clav': out+=[(n,m,'clavL',g),(n+'_R',m,'clavR',mirror(g))]
        else: out.append((n,m,b,g))
    return out
CLOSE={'kopf':dict(target=(.02,0,1.66),span=.62,az=-28,el=6),'brust':dict(target=(0,0,1.30),span=.85,az=-35,el=8),'schild':dict(target=(.2,.4,.92),span=1.3,az=36,el=4),'schwert':dict(target=(.2,-.38,.85),span=.75,az=-60,el=10),'fuss':dict(target=(0,0,.3),span=.8,az=-30,el=12)}

# Gelenke fuer Unreal: Name -> (Elternknochen, Lage)
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.0)),'spine':('hips',(0,0,1.10)),'chest':('spine',(0,0,1.26)),'head':('chest',(0,0,1.60)),'jaw':('head',(.02,0,1.70)),
 'capeA':('chest',(-.16,0,1.50)),'capeB':('capeA',(-.24,0,1.02)),'skirtF':('hips',(.15,0,1.03)),'skirtB':('hips',(-.15,0,1.03)),
 'armL':('chest',SH),'foreL':('armL',EL_),'handL':('foreL',WR),'itemL':('handL',tuple(float(v) for v in WL+HL@V(.0858,0,.0286))),
 'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',WRr),'itemR':('handR',tuple(float(v) for v in GO)),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',(HIP[0],-HIP[1],HIP[2])),'shinR':('thighR',(KN[0],-KN[1],KN[2])),'footR':('shinR',(AN[0],-AN[1],AN[2]))}
