"""Mausoleum der Untoten (Kaserne), drei Stufen aus gemeinsamen Bauteilen. Grundriss und Dach sind ein Riesensarg.
Bibliothek LIB: einzelne Steine, Schindeln, Fenster usw. einmal gerechnet und ausgeduennt, danach vielfach gesetzt (st = strecken ohne die Kanten zu verziehen)."""
from untot import *
import zlib
MATS={
 'quader':  dict(a='#888784',b='#5A5A5B',rough=.78,metal=0,f=1.3,bump=5,bf=26,edge='#BFBAAE',ew=.55,dirt='#141318',dw=.9,rnd=.20,stain=.16),
 'werk':    dict(a='#99958B',b='#6A696B',rough=.74,metal=0,f=1.6,bump=4,bf=30,edge='#CDC6B5',ew=.6,dirt='#17151A',dw=.9,rnd=.12,stain=.14),
 'schindel':dict(a='#6E6E6E',b='#454547',rough=.58,metal=0,f=1.1,bump=4,bf=34,edge='#ACA79A',ew=.65,dirt='#15130F',dw=.9,rnd=.32),
 'dachsilber':dict(a='#8B8982',b='#504E4A',rough=.44,metal=.95,f=1.4,bump=2.5,bf=30,edge='#C9C6BC',ew=.7,dirt='#121217',dw=.95,rnd=.25),
 'beschlag':dict(a='#7E8086',b='#3A3C44',rough=.42,metal=1,f=3,bump=1.5,bf=45,edge='#C9C3B2',ew=.65,dirt='#121110',dw=.95),
 'eisen':   dict(a='#53565F',b='#30323A',rough=.48,metal=.9,f=6,bump=1.5,bf=45,edge='#9A9FA6',ew=.8,dirt='#17130F',dw=.8,rust=.3),
 'deckel':  dict(a='#55534F',b='#343230',rough=.6,metal=0,f=2.5,bump=3,bf=40,edge='#7E828B',ew=.7,dirt='#0E0E12',dw=.9),
 'moertel': dict(a='#2A282A',b='#19181A',rough=.95,metal=0,f=4,bump=5,bf=30,edge='#3A3836',ew=.2,dirt='#0A0A0B',dw=.6),
 'erde':    dict(a='#453D37',b='#28241F',rough=.95,metal=0,f=1.5,bump=10,bf=16,edge='#6B5B49',ew=.4,dirt='#120E0B',dw=.9),
 'scheibe': dict(emit='#C4D6D0',es=.38),
 'cloth':   dict(a='#69517A',b='#3B2C47',stain=.25,rough=.88,metal=0,f=3,bump=1,bf=160,edge='#9A83A5',ew=.3,dirt='#171019',dw=.6,sheen=.35,team=1),
 'flamme':  dict(emit='#C4D6D0',es=30),
 'wachs':   dict(a='#D9D0B6',b='#B8AB8A',rough=.42,metal=0,f=5,bump=1,bf=30,edge='#EFE8D2',ew=.3,dirt='#6B5C42',dw=.5,sss=.2),
}
rng=np.random.default_rng
UP=V(0,0,1)
# ================= Bibliothek =================
_items={}
def item(name,lo,hi,h,tris,half=None):
    def d(fn): _items[name]=(fn,lo,hi,h,tris,half);return fn
    return d
def stein(P,w,h,d,seed,rough=1.):
    """Behauener Quader: runde, ausgebrochene Kanten, grobe Flaechen, Risse"""
    hw=V(w/2,h/2,d/2);q=np.abs(P)-hw;s=np.sort(q,-1);r=rng(seed)
    e=sstep(-.075,.0,s[:,1])                                              # Naehe zur Kante
    b=box(P,(0,0,0),hw,.016)
    n1=noise(P,5.5,seed);n2=noise(P,14,seed+1);n3=fbm(P,30,2,seed+2)
    b=b+e*(F(.030)*np.maximum(n1+.35*n2-F(.12),0)+F(.006)*np.maximum(n2,0))+F(.007*rough)*fbm(P,4.5,3,seed+5)+F(.0022)*n3
    if seed%3!=1:                                                        # Riss
        x0=r.uniform(-.25,.25)*w;sl=r.uniform(-.9,.9);c=np.abs(P[:,0]-F(x0)-F(sl)*P[:,1]+F(.055)*noise(P,8,seed+7)+F(.012)*noise(P,34,seed+8))
        b=b+F(.020)*np.exp(-(c/F(.0075))**2)*sstep(-.3,.3,noise(P,3.,seed+9)+F(.25))
    if seed%4==2:                                                        # abgebrochene Ecke
        sx,sy=r.choice([-1,1]),r.choice([-1,1]);nn=norm(V(sx,sy*r.uniform(.6,1.4),1.1));c=nn@V(sx*w/2,sy*h/2,d/2)-r.uniform(.07,.12)
        b=smax(b,P@nn-F(c)+F(.018)*noise(P,9,seed+3)+F(.007)*noise(P,28,seed+4),.006)
    return b
QB=(.42,.62,.86);NQ=6
for i,w in enumerate(QB):
    for k in range(NQ):
        item(f'q{i}_{k}',(-w/2-.03,-.20,-.10),(w/2+.03,.20,.20),.0085,3000,(w/2,.17,.15))(lambda P,w=w,s=i*10+k:stein(P,w,.34,.30,s+3))
for k in range(8): item(f'v_{k}',(-.36,-.23,-.31),(.36,.23,.31),.010,5200,(.31,.18,.26))(lambda P,k=k:stein(P,.62,.36,.52,40+k))
for k in range(5):                                                       # Bodenplatte, z oben
    @item(f'pl_{k}',(-.52,-.42,-.10),(.52,.42,.10),.010,5200)
    def _(P,k=k):
        r=rng(k+90);a=np.sort(r.uniform(0,6.28,7));d=box(P,(0,0,0),(.48,.38,.065),.014)
        for j in range(2+k%2): nn=norm(V(np.cos(a[j*2]),np.sin(a[j*2]),r.uniform(-.2,.2)));d=smax(d,P@nn-F(r.uniform(.25,.40))+F(.03)*noise(P,7,k+j)+F(.008)*noise(P,30,k),.006)
        c=np.abs(P[:,0]*F(np.cos(k*2.))+P[:,1]*F(np.sin(k*2.))+F(.07)*noise(P,5,k+20));return d+F(.007)*fbm(P,6,4,k)+F(.02)*np.exp(-(c/.008)**2)
for k in range(6):                                                       # Brocken
    @item(f'br_{k}',(-.6,)*3,(.6,)*3,.016,2600)
    def _(P,k=k):
        r=rng(k+200);d=None
        for j in range(13): n=norm(r.normal(size=3).astype(F));e=P@n-F(r.uniform(.24,.46));d=e if d is None else smax(d,e,.02)
        return d+F(.05)*fbm(P,3.5,4,k)+F(.008)*noise(P,25,k)
SCHW=(.34,.62)
def schindelform(w,h): a=w/2;return [(-a,h/2),(-a,-h/2+h*.26),(-a*.55,-h/2),(a*.55,-h/2),(a,-h/2+h*.26),(a,h/2)]
for k in range(7):                                                       # Schieferplatte in Sargform, y nach oben
    @item(f's_{k}',(-.20,-.35,-.035),(.20,.34,.045),.0065,1300,(.17,.31,.02))
    def _(P,k=k):
        d2=poly(P[:,0],P[:,1],schindelform(*SCHW))+F(.014)*np.maximum(noise(P,11,k)+.4*noise(P,30,k),0)
        if k%3==2: r=rng(k);n=norm(V(r.choice([-1,1]),-1.3,0));d2=smax(d2,P@n-F(.27)+F(.03)*noise(P,9,k+3),.004)
        z=P[:,2]-F(.012)*noise(P,3.5,k+5)-F(.004)*np.round(2.2*fbm(P,5,2,k+9))
        return slab(d2,z,.015,.006)+F(.0012)*fbm(P,40,2,k)
    @item(f'm_{k}',(-.21,-.35,-.05),(.21,.34,.07),.0065,1900,(.17,.31,.02))
    def _(P,k=k):                                                        # Silberplatte mit Falz, Kante, Nieten
        vs=schindelform(.33,.62);u,y=P[:,0],P[:,1];d2=poly(u,y,vs)+F(.004)*np.maximum(noise(P,14,k),0);z=P[:,2]-F(.010)*noise(P,4,k)-F(.020)*(1-np.minimum(np.abs(u)/.165,1))
        r=slab(np.abs(d2+F(.018))-F(.016),z-F(.006),.011,.005);nv=U(*[ell(np.stack([u,y,z],-1),(x,yy,.018),(.013,.013,.011)) for x,yy in((-.09,-.272),(.09,-.272),(-.148,-.10),(.148,-.10))])
        return U(slab(d2,z,.008,.003),r,nv)+F(.0012)*fbm(P,30,2,k)
def profilstein(vs,L,seed):
    def fn(P):
        d=poly(P[:,2],P[:,1],vs);x=np.abs(P[:,0])-F(L/2);d=smax(d,x,.012);e=sstep(-.10,0,x);return d+F(.020)*np.maximum(noise(P,8,seed)+.3*noise(P,22,seed)-F(.15),0)*(F(.35)+e)+F(.004)*fbm(P,9,3,seed)
    return fn
G1=[(-.25,-.19),(.10,-.19),(.12,-.10),(.19,-.05),(.21,.04),(.31,.07),(.33,.17),(-.25,.20)]           # Gesims
G2=[(-.14,-.05),(-.17,-.11),(-.11,-.13),(-.07,.05),(0,.105),(.07,.05),(.11,-.13),(.17,-.11),(.14,-.05),(.115,.06),(.04,.155),(-.04,.155),(-.115,.06)]   # Gratziegel
for k in range(4):
    item(f'g_{k}',(-.44,-.23,-.20),(.44,.23,.36),.011,5200,(.40,.19,.33))(profilstein(G1,.80,300+k))
    item(f'gr_{k}',(-.28,-.15,-.20),(.28,.19,.20),.0085,2400,(.25,.15,.17))(profilstein(G2,.50,320+k))
SCH=[(-.30,-.20),(.30,-.20),(.30,-.13),(.24,-.10),(-.22,.34),(-.30,.34)]
for k in range(3): item(f'sch_{k}',(-.36,-.24,-.34),(.36,.38,.34),.011,4200,(.31,.2,.3))(profilstein(SCH,.62,340+k))       # Schraege auf Pfeilern
@item('fiale',(-.26,-.26,-.02),(.26,.26,1.55),.010,9000)
def _(P):                                                                # Spitze: schmaler Sarg mit Krabben
    z=P[:,2];q=np.abs(P[:,:2]);hw=np.interp(z,[0,.08,.10,.34,.42,1.30],[.19,.19,.14,.165,.12,.022]).astype(F);oc=np.maximum(np.maximum(q[:,0],q[:,1]),(q[:,0]+q[:,1])*F(.74));d=smax((oc-hw)*F(.95),np.abs(z-F(.66))-F(.66),.01)
    d=smin(d,slab(oc-F(.20),z-F(.40),.022,.01),.01)
    a=np.maximum(q[:,0],q[:,1]);b=np.minimum(q[:,0],q[:,1])
    for zz in(.62,.82,1.02): h=float(np.interp(zz,[.42,1.30],[.12,.022]));d=smin(d,ell(np.stack([a,b,z],-1),(h+.022,0,zz),(.042,.024,.030)),.018)
    return smin(d,ell(P,(0,0,1.40),(.030,.030,.10)),.02)+F(.010)*np.maximum(noise(P,12,3),0)+F(.003)*fbm(P,22,3)
# ---------- Fenster, lokal x quer, y hoch, z aussen ----------
FW,FH=.66,1.55
def ringstein(P,w,h,t,dz,dep,seed,top=.62,bot=.55,sh=.30,fug=.34):
    """Sargfoermiger Rahmen aus Keilsteinen"""
    u,y,z=P.T;d0=poly(u,y,coffin(w,h,top,bot,sh))
    d=np.maximum(-d0,d0-F(t));ys=h/2-h*sh;g=np.where(y<ys+.02,np.abs(((y-F(ys-.10))/F(fug)+.5)%1-.5)*F(fug),np.where(y>h/2-.02,np.abs(np.abs(u)-F(w*top*.22)),np.abs((np.abs(u)*.45+(y-ys))-F(h*sh*.55))))
    step=np.where(d0<t*.45,F(0),F(.035));d=slab(d,z-F(dz)+step,dep,.010)
    return d+F(.022)*np.exp(-(g/.010)**2)+F(.016)*np.maximum(noise(P,8,seed)-F(.1),0)+F(.0045)*fbm(P,9,3,seed)
for k in range(3): item(f'fr_{k}',(-.62,-1.08,-.16),(.62,1.08,.26),.011,15000)(lambda P,k=k:ringstein(P,FW,FH,.17,.02,.15,k))
@item('fb',(-.62,-.13,-.16),(.62,.13,.40),.011,5000)
def _(P): return stein(P-V(0,0,.09),1.10,.16,.46,3,.6)
@item('fg',(-.40,-.84,-.10),(.40,.84,.10),.0085,9000)
def _(P):                                                                # Masswerk: Mittelstab, Raute, Krone
    u,y,z=P.T;o=poly(u,y,coffin(FW,FH));b=U(np.abs(o+F(.022))-F(.022),np.abs(u)-F(.016),np.abs(np.abs(u)-F(.62)*(y+F(.78)))-F(.012)+100*(y>-.42),np.abs(y-F(.28))-F(.016),np.abs(y+F(.30))-F(.013))
    b=np.maximum(b,o);ra=np.maximum(U(*[np.abs(((u*F(1.)+k_*y*F(.62))/F(.15)+F(.5))%1-F(.5))*F(.15)*F(.85) for k_ in(1,-1)])-F(.0105),o);return U(slab(b,z,.030,.012),slab(ra,z+F(.010),.018,.005),slab(crown2d(u,y-F(.47),.15),z-F(.02),.035,.012))+F(.002)*fbm(P,20,2)
# ---------- Kerzen, 4-fach vergroessert gesetzt ----------
KC=[[(0,0,0,.016,.085),(.034,.012,0,.012,.050),(-.026,.026,0,.013,.062),(.006,-.036,0,.011,.036),(-.034,-.016,0,.010,.026)],[(0,0,0,.015,.060),(.030,-.014,0,.012,.092),(-.030,.008,0,.012,.034)],[(0,0,0,.017,.050),(.034,.0,0,.011,.026)]]
for k,cs in enumerate(KC):
    item(f'kw_{k}',(-.08,-.08,-.01),(.08,.08,.11),.0022,4200)(lambda P,cs=cs,k=k:smin(candles(P,cs,k),ell(P,(0,0,-.002),(.058,.052,.010))+F(.006)*noise(P,50,k),.010))
    item(f'kd_{k}',(-.06,-.06,.0),(.06,.06,.11),.0010,250)(lambda P,cs=cs:wicks(P,cs)-F(.0006))
    item(f'kf_{k}',(-.06,-.06,.0),(.06,.06,.19),.0018,900)(lambda P,cs=cs:flames(P,[c for c in cs if c[4]>.03]))
for k in range(3):
    @item(f'lauf_{k}',(-.56,-.72,-.34),(.56,.10,.09),.009,7000)
    def _(P,k=k):                                                        # Wachs laeuft ueber eine Kante; Ursprung an der Kante
        r=rng(k+400);d=None;x=-.48
        while x<.48:
            L=r.uniform(.10,.40)*(1.55 if r.random()<.3 else 1)*(1-.8*(abs(x)/.62)**2);w=r.uniform(.020,.036);a=.02*r.normal();e=tube(P,[(x*.8,.0,-.24),(x,.012,-.02),(x+a,-.03,.022),(x+a,-L*.55,.016),(x+a*1.4,-L,.014)],[w,w*1.1,w,w*.62,w*1.15],.02);d=e if d is None else smin(d,e,.030);x+=r.uniform(.045,.105)
        return smin(d,ell(P,(0,-.005,-.14),(.47,.030,.17))+F(.02)*noise(P,9,k),.03)+F(.002)*fbm(P,14,2)
# ---------- Grabstein, Krone, Glocke, Sarg ----------
@item('grab',(-.42,-.80,-.14),(.42,.80,.18),.010,14000)
def _(P):
    u,y,z=P.T;d2=poly(u,y,coffin(.72,1.5,.62,.72,.24))+F(.022)*np.maximum(noise(P,7,4)-F(.1),0);d=slab(d2,z,.085,.02);d=smax(d,-slab(np.abs(d2+F(.085))-F(.012),z-F(.085),.016),.004)
    d=smin(d,slab(crown2d(u,y-F(.30),.17),z-F(.085),.022,.008),.004);c=np.abs(y+F(.1)+F(.4)*u+F(.06)*noise(P,8,2));return d+F(.02)*np.exp(-(c/.008)**2)+F(.006)*fbm(P,8,4,3)
@item('krone',(-.90,-.62,-.90),(.90,.80,.90),.012,30000)
def _(P):                                                                # geborstene Krone als Reif mit Lanzettzacken in Sargform, y nach oben
    y=P[:,1]+F(.35);r=np.sqrt(P[:,0]**2+P[:,2]**2);a=np.arctan2(P[:,0],P[:,2]);RR=F(.60)+F(.13)*np.maximum(y,0);n=r-RR
    k=np.round(a/F(np.pi/4));u=(a-k*F(np.pi/4))*r;kk=(k.astype(int)%8);tall=(kk%2==0)
    t1=poly(u,y,[(-.125,.10),(.125,.10),(.165,.52),(0,1.06),(-.165,.52)]);t2=poly(u,y,[(-.085,.10),(.085,.10),(.11,.40),(0,.68),(-.11,.40)]);t=np.where(tall,t1,t2);dach=F(.03)*(1-np.minimum(np.abs(u)/F(.16),1))
    t=np.where(kk==2,np.maximum(t,y-F(.50)-F(.5)*u+F(.05)*noise(P,9,3)),t);t=np.where(kk==5,np.maximum(t,y-F(.36)+F(.6)*u+F(.04)*noise(P,9,4)),t)
    z=slab(t,n-dach,.028,.01);rip=slab(np.maximum(np.abs(t+F(.028))-F(.014),t),n-dach,.045,.012)
    b=slab(np.abs(y-F(.06))-F(.13),n,.040,.012);w=U(slab(np.abs(y-F(.18))-F(.030),n,.068,.02),slab(np.abs(y+F(.07))-F(.035),n,.075,.02))
    s=slab(poly(u,y-F(.055),coffin(.12,.15)),n-F(.04),.035,.012);return U(z,rip,b,w,s)+F(.010)*np.maximum(noise(P,9,3),0)+F(.004)*fbm(P,18,3)
@item('lanze',(-.20,-.06,-.10),(.20,.80,.10),.009,5000)
def _(P):                                                                # Firstzier, y nach oben
    u,y,z=P.T;d=poly(u,y,[(-.05,-.05),(.05,-.05),(.05,.16),(.115,.42),(0,.76),(-.115,.42),(-.05,.16)]);d=np.maximum(d,-(poly(u,y,[(.05,.40),(0,.60),(-.05,.40),(0,.27)])));e=U(slab(d,z-F(.02)*(1-np.minimum(np.abs(u)/F(.11),1)),.028,.012),slab(np.maximum(np.abs(u)-F(.18),np.abs(y-F(.10))-F(.022)),z,.022,.01),slab(np.maximum(np.abs(u)-F(.10),np.abs(y-F(.20))-F(.020)),z,.045,.012));return e+F(.003)*fbm(P,16,3)
GL=[(0,.62),(.12,.62),(.20,.55),(.245,.40),(.27,.22),(.33,.08),(.42,0),(.40,-.035),(.345,-.02),(.24,.16),(.205,.36),(.15,.50),(0,.54)]
@item('glocke',(-.46,-.46,-.12),(.46,.46,.80),.009,26000)
def _(P):
    r=np.sqrt(P[:,0]**2+P[:,1]**2);z=P[:,2];d=poly(r,z,GL)
    for zz,rr in((.09,.325),(.13,.305),(.47,.23)): d=smin(d,np.sqrt((r-F(rr))**2+(z-F(zz))**2)-F(.012),.008)
    a=np.arctan2(P[:,1],P[:,0]);s=np.round(a/F(np.pi/2))*F(np.pi/2);d=np.minimum(d,slab(crown2d((a-s)*F(.26),z-F(.29),.075),r-F(.268),.012,.004))
    q=np.stack([np.abs(P[:,0]),P[:,1],z],-1);d=smin(d,tube(q,[(.0,0,.60),(.10,0,.66),(.09,0,.74),(0,0,.76)],.028),.02);return smin(np.minimum(d,U(cap(P,(0,0,.5),(0,0,.02),.018,.024),ell(P,(0,0,-.03),(.07,.07,.08)))),d,.004)+F(.002)*fbm(P,16,3)
@item('sarg',(-.45,-1.1,-.30),(.45,1.1,.34),.012,16000)
def _(P):                                                                # Steinsarg, liegend: y Laenge, z oben
    u,y,z=P.T;f=coffin(.80,2.05,.62,.55,.28);d=poly(u,y,f);b=slab(d+F(.04),z+F(.07),.20,.02);l=slab(d+F(.05)*np.maximum(z-F(.16),0)/F(.1),z-F(.17),.055,.03);t=slab(d+F(.15),z-F(.23),.04,.03)
    c=slab(np.maximum(np.abs(u)-F(.025),np.abs(y)-F(.75)),z-F(.27),.02,.008);k=slab(crown2d(u,y-F(.40),.14),z-F(.275),.026,.008);return U(b,l,t,c,k)+F(.012)*np.maximum(noise(P,8,2),0)+F(.004)*fbm(P,10,3)
# ---------- Kolonnade: ein Joch mit Sargbogen, x Laenge, y hoch (0 = Boden) ----------
JO=1.32
for k in range(3):
    @item(f'jo_{k}',(-.70,-.02,-.24),(.70,3.0,.26),.0125,22000)
    def _(P,k=k):
        u,y,z=P.T;o=poly(u,y-F(1.17),coffin(.88,2.42,.60,.66,.27));d=slab(np.maximum(np.maximum(np.abs(u)-F(JO/2-.004),np.abs(y-F(1.45))-F(1.45)),-o),z,.17,.012)
        r=slab(np.maximum(np.maximum(-o,o-F(.115)),np.abs(u)-F(JO/2-.004)),z,.215,.018);n=np.floor(y/.36);g=np.minimum(np.abs(y/F(.36)-np.round(y/F(.36)))*F(.36),np.where((np.abs(u)<.44)&(y>2.4),np.abs(np.abs(u)-F(.20)),9.))
        d=np.minimum(d,r);d=smin(d,slab(crown2d(u,y-F(2.64),.13),z-F(.175),.028,.01),.004);return d+F(.020)*np.exp(-(g/.010)**2)+F(.020)*np.maximum(noise(P,7,k)-F(.12),0)+F(.005)*fbm(P,8,3,k)
@item('saeule',(-.30,-.30,0),(.30,.30,3.05),.0115,26000)
def _(P):                                                                # achteckige Saeule, Schaft wie ein Sarg nach oben breiter
    z=P[:,2];q=np.abs(P[:,:2]);oc=np.maximum(np.maximum(q[:,0],q[:,1]),(q[:,0]+q[:,1])*F(.72));sq=np.maximum(q[:,0],q[:,1])
    s=smax((oc-np.interp(z,[.4,2.1,2.5],[.135,.180,.150]).astype(F)),np.abs(z-F(1.5))-F(1.3),.01);b=U(slab(sq-F(.27),z-F(.13),.13,.03),slab(oc-F(.235),z-F(.33),.06,.03),slab(oc-F(.20),z-F(.43),.03,.015),slab(oc-F(.20),z-F(2.42),.028,.012),slab(oc-F(.19)-F(.22)*np.clip(z-2.55,0,.25),z-F(2.67),.12,.02),slab(sq-F(.28),z-F(2.88),.085,.02))
    g=np.minimum(np.abs(z-F(1.15)),np.abs(z-F(1.85)));return smin(s,b,.02)+F(.016)*np.exp(-(g/.009)**2)+F(.022)*np.maximum(noise(P,7,5)-F(.15),0)+F(.005)*fbm(P,9,3,2)
def _mach(a):
    n,det,tmp=a;fn,lo,hi,h,tris,half=_items[n];v,f=mesh(fn,lo,hi,h*det)
    ziel=tris/det**1.25
    if len(f)>ziel*1.1:
        import bpy
        me=bpy.data.meshes.new('x');me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new('x',me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('d','DECIMATE');m.ratio=ziel/len(f);m.use_collapse_triangulate=True
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=np.zeros(len(e.vertices)*3,F);e.vertices.foreach_get('co',v);e.calc_loop_triangles();f=np.zeros(len(e.loop_triangles)*3,np.int32);e.loop_triangles.foreach_get('vertices',f);v=v.reshape(-1,3);f=f.reshape(-1,3)
    return n,(v,f)
LIB={}
def lib():
    """Bibliothek laden oder rechnen (nur geaenderte Stuecke)"""
    if LIB: return LIB
    src=open(__file__).read();cf=os.path.join(os.environ.get('UNDIR',os.path.expanduser('~/un')),'cache',f'haus_untot_lib_{DETAIL}.pkl');old=pickle.load(open(cf,'rb')) if os.path.exists(cf) else {}
    glob=''.join(inspect.getsource(x) for x in(stein,ringstein,profilstein))+str((G1,G2,SCH,KC,GL,FW,FH,JO,SCHW,QB))
    def key(n): fn,*r=_items[n];s=inspect.getsource(fn);dd=[d for d in(fn.__defaults__ or ()) if isinstance(d,(int,float))];return zlib.crc32((s+str(r)+str(dd)+(glob)).encode())
    todo=[n for n in _items if n not in old or old[n][0]!=key(n)]
    if todo:
        import multiprocessing as mp;t=time.time()
        with mp.get_context('fork').Pool(3) as p: r=p.map(_mach,[(n,DETAIL,0) for n in todo],chunksize=1)
        for n,m in r: old[n]=(key(n),m)
        tmp=cf+f'.{os.getpid()}';pickle.dump(old,open(tmp,'wb'),protocol=4);os.replace(tmp,cf);print(f'  Bibliothek: {len(todo)} Stuecke {time.time()-t:.0f}s')
    for n in _items: LIB[n]=old[n][1]
    return LIB
def st(n,size=None,mg=.05,flip=0):
    """Stueck auf Mass bringen: Mitte strecken, Raender behalten"""
    v,f=LIB[n];v=v.copy();h=_items[n][5]
    if size is not None:
        for i,s in enumerate(size):
            if s is None: continue
            e0,e1=h[i],s/2;m=min(mg,e1*.6);a=np.abs(v[:,i]);v[:,i]=np.sign(v[:,i])*np.where(a<e0-m,a*(e1-m)/(e0-m),a-e0+e1)
    if flip&1: v[:,0]*=-1
    if flip&2: v[:,1]*=-1
    if flip in(1,2): f=f[:,::-1]
    return v,f
# ================= Bauen =================
def frame(t,n): t=norm(V(*t));n=norm(V(*n));return np.stack([t,np.cross(n,t),n],-1).astype(F)      # Spalten: laengs, hoch, aussen
def cut(vs,y):
    xs=[]
    for i in range(len(vs)):
        (x0,y0),(x1,y1)=vs[i-1],vs[i]
        if (y0<=y)!=(y1<=y): xs.append(x0+(y-y0)/(y1-y0)*(x1-x0))
    return (min(xs),max(xs)) if len(xs)>1 else None
def minus(iv,h):
    out=[]
    for l,r in iv:
        if h[1]<=l or h[0]>=r: out.append((l,r));continue
        if h[0]>l: out.append((l,h[0]))
        if h[1]<r: out.append((h[1],r))
    return out
def reihen(r,z0,z1,h=.34): n=max(1,round((z1-z0)/h));w=r.uniform(.85,1.15,n);return z0+np.r_[0,np.cumsum(w)]/w.sum()*(z1-z0)
def feld(r,O,R,vs,rows,holes=(),fug=.016,out=.02,luecke=.0):
    """Fuellt ein Vieleck in der Ebene (O,R) mit Quadern"""
    M=[]
    for a,b in zip(rows[:-1],rows[1:]):
        c=cut(vs,(a+b)/2)
        if c is None: continue
        iv=[c]
        for h in holes:
            k=cut(h,(a+b)/2)
            if k: iv=minus(iv,k)
        for l,q in iv:
            x=l
            while x<q-.02:
                w=r.choice(QB)*r.uniform(.8,1.12)
                if q-x-w<.26: w=q-x
                if w>1.15: w=w/2
                if r.random()>=luecke:
                    i=int(np.argmin([abs(w-k) for k in QB]));m=st(f'q{i}_{r.integers(NQ)}',(max(w-fug,.05),b-a-fug,None),flip=int(r.integers(4)))
                    M.append(place(m,V(*O)+R@V(x+w/2,(a+b)/2,-.15+r.uniform(-1,1)*out),R@rot(r.normal(0,.7),r.normal(0,.7),r.normal(0,.35))))
                x+=w
    return M
def block(r,c,size,R=None,j=.6):
    s=list(size);R=np.eye(3,dtype=F) if R is None else R
    return place(st(f'v_{r.integers(8)}',s,.06,int(r.integers(4))),c,R@rot(r.normal(0,j),r.normal(0,j),r.normal(0,j)))
def reihe(r,a,b,R,key,n,L,size=(None,None),fug=.012,off=(0,0),j=.4):
    """Setzt Stuecke hintereinander von a nach b"""
    a,b=V(*a),V(*b);D=np.linalg.norm(b-a);k=max(1,round(D/L));t=(b-a)/D;M=[]
    for i in range(k): M.append(place(st(f'{key}_{r.integers(n)}',(D/k-fug,)+tuple(size),.05,int(r.integers(2))),a+t*(D*(i+.5)/k)+R@V(0,*off),R@rot(r.normal(0,j),r.normal(0,j),r.normal(0,j))))
    return M
def einzug(p,d):
    """Vieleck (gegen den Uhrzeiger) um d nach innen"""
    p=np.asarray(p,float);n=len(p);L=[]
    for i in range(n):
        a,b=p[i],p[(i+1)%n];t=(b-a)/np.linalg.norm(b-a);nn=np.array((-t[1],t[0]));L.append((a+nn*d,t))
    out=[]
    for i in range(n):
        (a,t),(b,s)=L[i-1],L[i];k=np.linalg.solve(np.stack([t,-s],-1),b-a);out.append(a+t*k[0])
    return np.array(out)
def kanten(p): return [(p[i],p[(i+1)%len(p)]) for i in range(len(p))]
def wandrahmen(a,b): t=(b-a)/np.linalg.norm(b-a);return frame((*t,0),(t[1],-t[0],0)),np.linalg.norm(b-a)
def prisma(p,z0,z1,skip=(),deckel=False):
    M=[]
    for i,(a,b) in enumerate(kanten(p)):
        if i in skip: continue
        M.append((np.array([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],F),np.array([(0,1,2),(0,2,3)],np.int32)))
    if deckel: n=len(p);M.append((np.array([(*q,z1) for q in p],F),np.array([(0,i,i+1) for i in range(1,n-1)],np.int32)))
    return M
def dachflaechen(p0,z0,p1,z1):
    out=[]
    for (a,b),(c,d) in zip(kanten(p0),kanten(p1)):
        A,B,C,D=[V(*q,z) for q,z in((a,z0),(b,z0),(d,z1),(c,z1))];t=norm(B-A);u=(D-A)-t*((D-A)@t);S=np.linalg.norm(u);u=u/S;R=np.stack([t,u,np.cross(t,u)],-1).astype(F)
        out.append((A,R,S,[(0,0),(float((B-A)@t),0),(float((C-A)@t),S),(float((D-A)@t),S)]))
    return out
def dach(r,p0,z0,p1,z1,key='s',ex=.255,w=.335,fehl=.02,skip=(),n=7):
    """Schieferdach aus Einzelplatten, unten doppelt gedeckt"""
    M=[]
    for fi,(A,R,S,vs) in enumerate(dachflaechen(p0,z0,p1,z1)):
        if fi in skip: continue
        k=int(np.ceil(S/ex));e=S/k
        for j in range(-1,k):
            y=max(j,0)*e+.31-.05 if j>=0 else .20;c=cut(vs,min(max(j,0)*e+.12,S-.01))
            if c is None: continue
            m=max(1,round((c[1]-c[0])/w));ww=(c[1]-c[0])/m;sh=ww/2 if j%2 else 0
            for i in range(m+(1 if sh else 0)):
                l=max(c[0],c[0]+i*ww-sh);q=min(c[1],c[0]+(i+1)*ww-sh)
                if q-l<.07 or (j>=0 and r.random()<fehl): continue
                schief=r.random()<.035;yy=y-(.07 if schief else 0)+r.normal(0,.008);yy=min(yy,S+.20)
                M.append(place(st(f'{key}_{r.integers(n)}',(q-l-.006,None,None),.04,int(r.integers(2))),A+R@V((l+q)/2,yy,.050+r.uniform(0,.008)),R@rot(-4.2+r.normal(0,.5),r.normal(0,.9),r.normal(0,.9)+(r.choice([-9,8]) if schief else 0))))
    return M
def grate(r,p0,z0,p1,z1,skip=(),key='gr'):
    """Abdeckung der Dachgrate"""
    M=[]
    for i,(a,b) in enumerate(zip(p0,p1)):
        if i in skip: continue
        A,B=V(*a,z0),V(*b,z1);t=norm(B-A);n=norm(UP-t*(UP@t));M+=reihe(r,A-t*.10+n*.05,B+t*.06+n*.05,frame(t,np.cross(t,n)),key,4,.46,fug=.004,j=.5)
    return M
def pfeiler(r,x,y,ang,w,d,z0,z1,abs_=1,kopf=True,fiale=1.):
    """Strebepfeiler, ang = Richtung nach aussen in Grad. Gibt Quader, Werkstuecke"""
    a=np.radians(ang);n=V(np.cos(a),np.sin(a),0);R=frame((-np.sin(a),np.cos(a),0),n);o=V(x,y,0);Q=[];W=[];rows=reihen(r,z0,z1,.36);stufen=np.linspace(z0,z1,abs_+2)[1:-1] if abs_ else []
    dep=d
    for i,(p,q) in enumerate(zip(rows[:-1],rows[1:])):
        nd=d-.20*sum((p+q)/2>s for s in stufen)
        if nd<dep: W.append(place(st(f'sch_{r.integers(3)}',(w+.06,None,None)),o+n*(dep-.22)+V(0,0,p+.10),R));dep=nd
        ww=w+r.uniform(-.02,.02)
        if i%2 and w>.5: Q+= [block(r,o+n*(dep/2-.1)+R@V(s*ww*.25,(p+q)/2,0),(ww/2-.008,q-p-.014,dep+.2),R) for s in(-1,1)]
        else: Q.append(block(r,o+n*(dep/2-.1+r.uniform(-.012,.012))+V(0,0,(p+q)/2),(ww,q-p-.014,dep+.2),R))
    if kopf:
        W.append(block(r,o+n*(dep/2-.06)+V(0,0,z1+.07),(w+.14,.15,dep+.30),R,.2))
        if fiale: W.append(place(LIB['fiale'],o+n*(dep-.26)+V(0,0,z1+.13),R@np.array([[1,0,0],[0,0,1],[0,-1,0]],F),fiale))
    return Q,W
def kerzen(L):
    """L: (x,y,z,Groesse,Drehung,Art) -> Wachs, Docht, Flamme"""
    return [join([place(LIB[f'{t}_{k}'],(x,y,z),rot(0,0,a),s) for x,y,z,s,a,k in L]) for t in('kw','kd','kf')]
# ---------- Stoff ----------
def tuch(X,pin,col,k=5,seed=0,rand=None,zeichen=(),steps=170,**kw):
    """Gerechneter Stoff + aufgestickte Zeichen in Silberfaden (auf beiden Seiten). zeichen: (u,v,Groesse,drehen) in Metern"""
    r={a:kw.pop(a) for a in('side','bot','holes') if a in kw};Y=drape(X,pin,col,seed=seed,steps=steps,**kw);Z=upgrid(Y,max(5,round(k/DETAIL)));n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));Z=Z+n*(.004*fbm(Z,9,3,seed))[...,None]
    lu=ln(np.diff(X[:,0],axis=0)).sum();lv=ln(np.diff(X[0],axis=0)).sum();U_,T=g2(*Z.shape[:2]);m=rag(*Z.shape[:2],seed,**r);u,v=U_*lu,T*lv;f=None
    if rand: e=np.minimum(u,lu-u);f=np.abs(e-rand)-.022
    for a,b,s,d in zeichen: g=crown2d(((u-a)*d).astype(F),((b-v)*d).astype(F),s);f=g if f is None else np.minimum(f,g)
    M=[sheet(Z,m,.012)]
    if f is None: return M[0],None
    m2=rag(*Z.shape[:2],seed,**r)&(f<F(.006));return M[0],join([sheet(Z+n*s*.011,m2,.006) for s in(1,-1)])

@item('glr',(-.80,-.04,-.20),(.80,1.72,.24),.011,20000)
def _(P):                                                                # Schalloeffnung im Glockenturm
    u,y,z=P.T;o=poly(u,y-F(.72),coffin(1.02,1.42,.60,.66,.30));d=slab(np.maximum(np.maximum(np.abs(u)-F(.76),np.abs(y-F(.83))-F(.83)),-o),z,.14,.012);r=slab(np.maximum(np.maximum(-o,o-F(.10)),-y),z,.185,.016)
    g=np.minimum(np.abs(y/F(.33)-np.round(y/F(.33)))*F(.33),np.where((np.abs(u)<.4)&(y>1.42),np.abs(np.abs(u)-F(.17)),9.));return np.minimum(d,r)+F(.018)*np.exp(-(g/.010)**2)+F(.018)*np.maximum(noise(P,7,3)-F(.12),0)+F(.005)*fbm(P,8,3,3)
# ================= Entwurf =================
C=np.array([(2.9,-1.75),(2.9,1.75),(1.1,2.65),(-3.7,1.45),(-3.7,-1.45),(1.1,-2.65)])      # Grundriss der Gruft: ein Sarg, Kopfende vorn
TR=0.;Z1,Z2=3.2,3.40;R0,R1=einzug(C,-.36),einzug(C,1.05);RZ=5.12;RM=einzug(C,.70);RMZ=Z2+(RZ-Z2)*(1.06/1.41)
XF=3.55;FA=[(-1.55,.45),(1.55,.45),(2.10,3.95),(1.20,5.25),(-1.20,5.25),(-2.10,3.95)];FR_=frame((0,1,0),(1,0,0))
DW,DH=1.70,2.95;DZ=.50+DH/2;DOOR=[(x,y+DZ) for x,y in coffin(DW,DH)]
U0,U1=einzug(RM,-.30),einzug(RM,.50);UZ1,UZ2,UZ3=6.30,6.52,7.90
XG=2.80;FB=[(-1.32,4.9),(1.32,4.9),(1.66,6.95),(.88,8.02),(-.88,8.02),(-1.66,6.95)]
JX=1.483;JY=1.467;KX=-5.0;KY=4.40
TX,TY,TH=.55,4.15,1.02
def quadrat(cx,cy,h): return np.array([(cx+h,cy-h),(cx+h,cy+h),(cx-h,cy+h),(cx-h,cy-h)])
def huelle(p0,z0,p1,z1,o=0.,unten=None):
    """Dach als Koerper (SDF) fuer Stoff"""
    E=[(R[:,2],float(R[:,2]@A)) for A,R,S,vs in dachflaechen(p0,z0,p1,z1)]
    def fn(P):
        d=P[:,2]-F(z1)
        for n,c in E: d=np.maximum(d,P@n-F(c))
        return np.maximum(d,F(z0 if unten is None else unten)-P[:,2])-F(o)
    return fn
def rohr(pts,rad,h=.012,k=.0):
    p=np.asarray(pts,F);R=np.max(rad);return mesh(lambda P:tube(P,pts,rad,k)+F(.002)*fbm(P,12,2),p.min(0)-R-.03,p.max(0)+R+.03,h*DETAIL)
def bau(fig,S):
    """S = Ausbaustufe 1 bis 3"""
    sdf,part=fig.sdf,fig.part
    # ---------- Gruft ----------
    @part('sockel','quader','root')
    def _():
        r=rng(1);p=einzug(C,-.17);M=[]
        for i,(a,b) in enumerate(kanten(p)):
            if i==0: continue
            R,L=wandrahmen(a,b);M+=feld(r,(*a,0),R,[(0,-.2),(L,-.2),(L,.66),(0,.66)],[-.12,.28,.64],out=.03,fug=.02)
        return join(M)
    FE=[(e,f) for e in(2,4) for f in(.235,.755)]
    def kante(p,e): return kanten(p)[e]
    def fensterplatz(p,e,f,z,o): a,b=kante(p,e);R,L=wandrahmen(a,b);return V(*(a+(b-a)*f),z)+R[:,2]*o,R,f*L
    @part('wand','quader','root')
    def _():
        r=rng(2);M=[];rows=reihen(r,.66,Z1,.33)
        for i,(a,b) in enumerate(kanten(C)):
            if i==0: continue
            R,L=wandrahmen(a,b);h=[[(x+f*L,y+2.02) for x,y in coffin(FW+.24,FH+.24)] for e,f in FE if e==i];M+=feld(r,(*a,0),R,[(0,.6),(L,.6),(L,Z1+.1),(0,Z1+.1)],rows,h,luecke=.012)
        return join(M)
    @part('mauerkern','moertel','root')
    def _(): return join(prisma(einzug(C,.05),0,Z2,skip=(0,))+prisma(einzug(C,-.10),0,.62,skip=(0,))+[(m[0],m[1][:,::-1]) for m in prisma(einzug(C,.5),.4,3.3,skip=(0,))])
    @part('gesims','werk','root')
    def _():
        r=rng(3);M=[]
        for i,(a,b) in enumerate(kanten(C)):
            if i==0: continue
            R,L=wandrahmen(a,b);M+=reihe(r,(*a,Z1+.02),(*b,Z1+.02),R,'g',4,.74);M+=reihe(r,(*(a+R[:2,2]*.09),.70),(*(b+R[:2,2]*.09),.70),R,'g',4,.8,size=(.16,None),off=(0,-.17))
        return join(M)
    fens=[fensterplatz(C,e,f,2.02,.02) for e,f in FE]
    if S>=3:
        for e in(2,4):
            for f in((.125,.375,.625,.875) if e==2 else (.125,.375,.625,.875)): o,R,_u=fensterplatz(RM,e,f,5.52,.0);fens.append((o,R,.74))
    fens=[(a[0],a[1],1. if i<4 else .74) for i,a in enumerate(fens)]
    def turmfenster(cy,z,s=.8): return [(V(TX+TH,cy,z),frame((0,1,0),(1,0,0)),s),(V(TX,cy+np.sign(cy)*TH,z),frame((-np.sign(cy),0,0),(0,np.sign(cy),0)),s)]
    tuerme=[]
    if S>=2: tuerme.append((TY,4.70,1,6.52,(8.00 if S==2 else 9.15)))
    if S>=3: tuerme.append((-TY,3.90,0,5.72,7.90))
    for cy,zw,gl,zg,zs in tuerme: fens+=turmfenster(cy,1.9)[1:]
    gross=[(V(XG+.0,0,6.42),FR_,1.42)] if S>=3 else []
    @part('fensterrahmen','werk','root')
    def _(): r=rng(4);return join([place(LIB[f'fr_{r.integers(3)}'],o,R,s) for o,R,s in fens+gross]+[place(LIB['fb'],o-R[:,1]*s*(FH/2+.10),R,s) for o,R,s in fens+gross])
    @part('fenstergitter','beschlag','root')
    def _(): return join([place(LIB['fg'],o+R[:,2]*.01,R,s) for o,R,s in fens+gross])
    @part('fensterlicht','scheibe','root')
    def _(): v=np.array([(x,y,0) for x,y in coffin(FW,FH)],F);f=np.array([(0,2,1),(0,3,2),(0,4,3),(0,5,4)],np.int32);f=np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,5)],np.int32);return join([place((v,f),o-R[:,2]*.03,R,s) for o,R,s in fens+gross])
    def pf():
        r=rng(5);Q=[];W=[]
        L=[(*C[2],72),(*C[5],-72),(*C[3],140),(*C[4],-140)]
        for e in(2,4): a,b=C[e],C[(e+1)%6];m=(a+b)/2;t=(b-a)/np.linalg.norm(b-a);L.append((*m,np.degrees(np.arctan2(-t[0],t[1]))))
        for x,y,a in L:
            q,w=pfeiler(r,x,y,a,.62,.78,-.1,2.90,2,fiale=0);Q+=q;W+=w
        if S>=3:                                                         # Pfeiler unter den Strebeboegen
            for s in(1,-1):
                for x in(KX,KX+JX,KX+2*JX,KX+3*JX): q,w=pfeiler(r,x,s*(KY-.20),90*s,.40,.44,3.10,3.95,0,fiale=.95);Q+=q;W+=w
        return Q,W
    part('strebepfeiler','quader','root')(lambda:join(pf()[0]));part('pfeilerkappen','werk','root')(lambda:join(pf()[1]))
    # ---------- Dach der Gruft: ein Sargdeckel ----------
    p1,z1=(R1,RZ) if S<3 else (RM,RMZ);vorn=()
    @part('dach','schindel','root')
    def _(): return join(dach(rng(6),R0,Z2,p1,z1))
    @part('dachgrund','moertel','root')
    def _(): return join(prisma(R0,Z2-.02,Z2+.01)+[(np.array([(*a,Z2+.01),(*b,Z2+.01),(*d,z1),(*c,z1)],F),np.array([(0,1,2),(0,2,3)],np.int32)) for (a,b),(c,d) in zip(kanten(R0),kanten(p1))]+[(np.array([(*q,Z2-.02) for q in R0],F),np.array([(0,i+1,i) for i in range(1,5)],np.int32))])
    @part('dachgrate','beschlag','root')
    def _():
        r=rng(7);M=grate(r,R0,Z2,p1,z1)
        if S<3:
            for a,b in kanten(R1): M+=reihe(r,(*a,RZ+.02),(*b,RZ+.02),wandrahmen(a,b)[0],'gr',4,.44)
        return join(M)
    if S<3:
        lo=(R1[:,0].min()-.05,R1[:,1].min()-.05,RZ-.12);hi=(R1[:,0].max()+.05,R1[:,1].max()+.05,RZ+.35)
        @sdf('deckel','deckel','root',lo,hi,.016)
        def _(P): d=poly(P[:,0],P[:,1],R1);return np.maximum(slab(d+F(.06),P[:,2]-F(RZ),.10,.03),-(np.maximum(np.abs(d+F(.20))-F(.02),F(RZ+.075)-P[:,2])))+F(.010)*fbm(P,5,4,3)
        @sdf('deckelkrone','beschlag','root',(-1.2,-1.0,RZ),(1.7,1.0,RZ+.35),.012)
        def _(P): u,y=P[:,1],-(P[:,0]-F(.95));return slab(crown2d(u,y,.62),P[:,2]-F(RZ+.13),.075,.03)+F(.004)*fbm(P,10,3)
    # ---------- Portal ----------
    def giebel(vs,xf,holes,seed,rows0): 
        r=rng(seed);z=[v[1] for v in vs];return feld(r,(xf,0,0),FR_,vs,reihen(r,rows0,max(z)-.05,.33),holes,out=.018)
    @part('innenwand','quader','root')
    def _(): return join(feld(rng(13),(.10,0,0),FR_,[(-1.7,.5),(1.7,.5),(1.7,3.3),(-1.7,3.3)],reihen(rng(14),.5,3.3,.34))+[place(LIB['krone'],(.30,0,2.45),FR_,.45)])
    def giebelrand(vs,xf,dep,seed):
        r=rng(seed);M=[];c=np.array(vs)
        for i in(1,2,3,4,5):
            a,b=V(*c[i]),V(*c[(i+1)%6]);L=np.linalg.norm(b-a);n=max(1,round(L/.46));t=(b-a)/L;nn=V(-t[1],t[0]);R=FR_@np.stack([V(*t,0),V(*nn,0),V(0,0,1)],-1)
            for j in range(n):
                w=.36+.10*(j%2);p=a+t*(L*(j+.5)/n)+nn*(w/2-.10);M.append(block(r,V(xf-dep/2+.05,p[0],p[1]),(L/n-.014,w,dep+.12+.05*(j%2)),R,.4))
            M.append(place(st('g_1',(L+.05,.20,None)),V(xf-.16,*(a+t*L/2-nn*.06)),R@rot(0,0,180) if 0 else FR_@np.stack([V(*-t,0),V(*-nn,0),V(0,0,1)],-1)) if i in(2,3,4) else block(r,V(xf-dep/2,a[0]*1.0,.30),(.5,.6,dep+.3),FR_))
        return M
    G=[(FA,XF,.66,[DOOR],11,.45)]
    if S>=3: G.append((FB,XG,.62,[[(x*1.42,y*1.42+6.42) for x,y in coffin(FW+.22,FH+.22)]],12,4.9))
    @part('giebelwand','quader','root')
    def _(): return join([m for vs,xf,dep,h,s,z in G for m in giebel(vs,xf,h,s,z)])
    @part('giebelrand','werk','root')
    def _(): return join([m for vs,xf,dep,h,s,z in G for m in giebelrand(vs,xf,dep,s+5)])
    for gi,(vs,xf,dep,hs,s,z) in enumerate(G):
        c=np.array(vs);lo=(xf-dep-.05,c[:,0].min()-.05,c[:,1].min()-.05);hi=(xf-.02,c[:,0].max()+.05,c[:,1].max()+.05)
        @sdf(f'giebelkern{gi}','moertel','root',lo,hi,.03)
        def _(P,vs=vs,xf=xf,dep=dep,h=hs[0],gi=gi): d=np.maximum(poly(P[:,1],P[:,2],vs)+F(.03),np.abs(P[:,0]-F(xf-dep/2-.03))-F(dep/2-.02));return np.maximum(d,-poly(P[:,1],P[:,2],h)) if gi==0 else d
    @sdf('portalrahmen','werk','root',(XF-.45,-1.3,.35),(XF+.34,1.3,3.95),.012)
    def _(P): return ringstein((P-V(XF,0,DZ))@FR_,DW,DH,.34,.0,.24,7,fug=.40)
    @sdf('portalsilber','beschlag','root',(XF-.45,-1.0,.40),(XF+.35,1.0,3.60),.012)
    def _(P): q=(P-V(XF,0,DZ))@FR_;o=poly(q[:,0],q[:,1],coffin(DW,DH));return U(slab(np.abs(o-F(.02))-F(.03),q[:,2]-F(.215),.028,.012),slab(np.abs(o+F(.02))-F(.02),q[:,2]+F(.05),.27,.01))+F(.003)*fbm(P,14,3)
    WO=(XF+.03,0,4.50)
    @sdf('wappenplatte','deckel','root',(XF-.12,-.62,3.85),(XF+.35,.62,5.20),.011)
    def _(P): return plate((P-V(*WO))@FR_/F(4),[(a/4,b/4) for a,b in coffin(1.02,1.18,.62,.52,.32)],.030,rim=.020,crease=.012,wear=.0022,dent=.0025,seed=4)[0]*F(4)
    @sdf('wappenkrone','beschlag','root',(XF-.12,-.62,3.85),(XF+.35,.62,5.20),.010)
    def _(P): q=(P-V(*WO))@FR_;return U(plate(q/F(4),[(a/4,b/4) for a,b in coffin(1.02,1.18,.62,.52,.32)],.030,rim=.020,crease=.012,wear=.0022,dent=.0025,seed=4)[1]*F(4),slab(crown2d(q[:,0],q[:,1]-F(.05),.30),q[:,2]-F(.10),.05,.018))
    @part('giebelkrone','beschlag','root')
    def _(): return place(LIB['krone'],(XF-.28,0,5.72),FR_,.62) if S<3 else place(LIB['krone'],(XG-.28,0,8.52),FR_,.72)
    # ---------- Tuerfluegel: ein Sargdeckel in zwei Haelften ----------
    TW,THo=1.98,3.12;HX=XF+.36
    for sd,ang,k in((1,121,'L'),(-1,-132,'R')):
        full=coffin(TW,THo);vs=[(0,THo/2),(0,-THo/2)]+([full[3],full[4],full[5]] if sd>0 else [full[2],full[1],full[0]]);vs=[(x/4,y/4) for x,y in vs]
        HR=rot(0,0,ang)@FR_;o=V(HX,sd*TW/2,.53+THo/2);t0=HR[:,0]*(-sd*TW/2);lo=np.minimum(o,o+t0)-V(.25,.25,THo/2+.06);hi=np.maximum(o,o+t0)+V(.25,.25,THo/2+.06)
        def lokal(P,o=o,HR=HR,sd=sd): return (P-o)@HR+V(sd*TW/2,0,0)
        fig.sdf('tuer'+k,'deckel','door'+k,lo,hi,.012)(lambda P,l=lokal,vs=vs,sd=sd:np.minimum(plate(l(P)/F(4),vs,.026,rim=.022,crease=.010,wear=.002,dent=.003,seed=5+sd)[0],1)*F(4))
        @fig.sdf('tuerrand'+k,'beschlag','door'+k,lo,hi,.010)
        def _(P,l=lokal,vs=vs,sd=sd):
            q=l(P);u,y,z=q.T;c=F(.04)*(1-np.minimum(np.abs(u)/F(TW/2),1));a=plate(q/F(4),vs,.026,rim=.022,crease=.010,wear=.002,dent=.003,seed=5+sd)[1]*F(4);vv=[(x*4,y_*4) for x,y_ in vs];d0=poly(u,y,vv)
            b=[slab(np.maximum(np.abs(y-F(yy))-F(.055),d0+F(.02)),z-F(.062)-c,.018,.007) for yy in(-.95,-.05,.62)];k_=slab(np.maximum(crown2d(u,y-F(.95),.33),d0+F(.05)),z-F(.065)-c,.03,.01)
            rv=U(*[ell(q,(sd*x,yy,.095),(.028,.028,.022)) for yy in(-.95,-.05,.62) for x in(.16,.40,.62)]);bi=[slab(np.maximum(np.abs(y-F(yy))-F(.055),d0+F(.02)),c-z-F(.062),.018,.007) for yy in(-.95,-.05,.62)]+[slab(np.maximum(crown2d(u,y-F(.95),.33),d0+F(.05)),c-z-F(.065),.03,.01),slab(np.maximum(np.abs(d0+F(.15))-F(.012),d0),c-z-F(.055),.014,.005)];rv=np.minimum(rv,U(*[ell(q,(sd*x,yy,-.065),(.028,.028,.022)) for yy in(-.95,-.05,.62) for x in(.40,.62)]));rg=torus(np.stack([u-F(sd*.20),y+F(.42),z-F(.085)],-1),.10,.017);st_=slab(np.maximum(np.abs(u-F(sd*TW/2)),np.abs(y-F(.62)))-F(.07),z-F(.02),.08,.01)
            return U(a,k_,rv,rg,st_,*b,*bi)
    @part('tuerangeln','eisen','root')
    def _(): return join([rohr([(HX,s*TW/2,.45),(HX,s*TW/2,3.75)],.045)]+[] if 0 else [m for s in(1,-1) for m in(rohr([(HX,s*(TW/2+.03),.45),(HX,s*(TW/2+.03),3.70)],.045),rohr([(HX,s*(TW/2+.03),3.55),(XF-.1,s*(TW/2+.03),3.55)],.04),rohr([(HX,s*(TW/2+.03),.75),(XF-.1,s*(TW/2+.03),.75)],.04))])
    @part('sarkophag','werk','root')
    def _(): return place(LIB['sarg'],(1.35,0,.86),rot(0,0,-90),1.)
    # ---------- Treppe ----------
    @part('treppe','werk','root')
    def _():
        r=rng(20);M=[]
        for j,(x0,x1,z,hw) in enumerate(((.10,4.35,.50,1.75),(4.35,4.75,.33,1.95),(4.75,5.15,.17,2.15))):
            nx=6 if j==0 else 1
            for a in range(nx):
                y=-hw
                while y<hw-.05:
                    w=min(r.uniform(.7,1.0),hw-y);w=hw-y if hw-y-w<.4 else w;d=(x1-x0)/nx;M.append(block(r,(x0+d*(a+.5)+(.04 if j else 0),y+w/2,z-.16),(w-.016,.34,d+.05 if j else d-.014),frame((0,1,0),(1,0,0)),.8));y+=w
        return join(M)
    # ---------- Kolonnade ----------
    if S>=2:
        nodes=[];felder=[];nr=5 if S==2 else 3
        for i in range(4): nodes.append((KX+i*JX,KY))
        for i in range(nr+1): nodes.append((KX+i*JX,-KY))
        for i in range(1,6): nodes.append((KX,-KY+i*JY))
        for i in range(3): felder.append((KX+(i+.5)*JX,KY,JX,(0,1,0)))
        for i in range(nr): felder.append((KX+(i+.5)*JX,-KY,JX,(0,-1,0)))
        for i in range(6): felder.append((KX,-KY+(i+.5)*JY,JY,(-1,0,0)))
        @part('kolonnade','quader','root')
        def _():
            r=rng(30);M=[]
            for x,y,L,n in felder: R=frame(np.cross(UP,V(*n)),n);v,f=LIB[f'jo_{r.integers(3)}'];M.append(place((v*V(L/JO,1,1),f),(x,y,.0),R))
            return join(M)
        @part('standsaerge','deckel','root')
        def _():
            r=rng(33);M=[]
            for i,(x,y,L,n) in enumerate(felder):
                if i%3==1: continue
                R=frame(np.cross(UP,V(*n)),n);M.append(place(LIB['sarg'],V(x,y,1.03)-R[:,2]*.36,R@rot(-4+r.normal(0,1.5),0,r.normal(0,2.5)),.94))
            return join(M)
        @part('saeulen','werk','root')
        def _(): r=rng(31);return join([place(LIB['saeule'],(x-(.17 if x<KX+.1 else 0),y+(.17*np.sign(y) if abs(y)>KY-.1 else 0),-.02),rot(0,0,90*r.integers(4)),1.) for x,y in nodes])
        @part('kolonnadengesims','werk','root')
        def _():
            r=rng(32);M=[]
            for x,y,L,n in felder:
                R=frame(np.cross(UP,V(*n)),n)
                for s in(1,-1): Rs=R if s>0 else frame(-R[:,0],-R[:,2]);t=R[:,0]*L/2;M+=reihe(r,V(x,y,2.98)-t*s,V(x,y,2.98)+t*s,Rs,'g',4,.72,size=(.22,None),off=(0,-.02))
            return join(M)
    # ---------- Tuerme ----------
    if tuerme:
        @part('turmwand','quader','root')
        def _():
            r=rng(40);M=[]
            for cy,zw,gl,zg,zs in tuerme:
                for i,(a,b) in enumerate(kanten(quadrat(TX,cy,TH))):
                    R,L=wandrahmen(a,b);h=[[(x*.8+L/2,y*.8+1.9) for x,y in coffin(FW+.24,FH+.24)]] if (i==1 if cy>0 else i==3) else [];M+=feld(r,(*a,0),R,[(0,-.1),(L,-.1),(L,zw+.1),(0,zw+.1)],reihen(r,-.1,zw,.34),h)
                for (x,y),w in zip(quadrat(TX,cy,TH-.10),(-45,45,135,-135)):
                    for p,q in zip(*(lambda z:(z[:-1],z[1:]))(reihen(r,-.1,zw,.38))): g=.62-.05*min(p,2.4)/2.4*2+r.uniform(-.015,.015);M.append(block(r,(x,y,(p+q)/2),(g+.03*(r.random()>.5),q-p-.014,g),frame((0,1,0),(1,0,0))))
                    for p,q in zip(*(lambda z:(z[:-1],z[1:]))(reihen(r,zw+.20,zg-.05,.36))): g=.44+r.uniform(-.012,.012);M.append(block(r,(x+.02*np.sign(x-TX)*-1,y,(p+q)/2),(g,q-p-.014,g),frame((0,1,0),(1,0,0))))
            return join(M)
        @part('turmkern','moertel','root')
        def _(): return join([m for cy,zw,gl,zg,zs in tuerme for m in prisma(quadrat(TX,cy,TH-.06),0,zw+.16,deckel=True)])
        @part('turmgesims','werk','root')
        def _():
            r=rng(41);M=[]
            for cy,zw,gl,zg,zs in tuerme:
                for z,o,h in((.62,.06,.20),(2.88,.0,.18),(zw+.04,.02,None),(zg+.0,-.02,.30)):
                    p=quadrat(TX,cy,TH+o+.03)
                    for a,b in kanten(p): R,L=wandrahmen(a,b);M+=reihe(r,(*a,z),(*b,z),R,'g',4,.7,size=(h,None))
                for i,(a,b) in enumerate(kanten(quadrat(TX,cy,TH-.10))): R,L=wandrahmen(a,b);M.append(place(LIB['glr'],V(*(a+b)/2,zw+.20),R))
                if S>=3 or 1:
                    for (x,y),w in zip(quadrat(TX,cy,TH+.02),range(4)): M.append(place(LIB['fiale'],(x,y,zg+.18),None,.62 if S<3 else .9))
            return join(M)
        @part('turmdach','schindel' if S==2 else 'dachsilber','root')
        def _(): r=rng(42);return join([m for cy,zw,gl,zg,zs in tuerme[:1] for m in dach(r,quadrat(TX,cy,TH+.16 if S==2 else TH-.02),zg+.12,quadrat(TX,cy,.10),zs,key='s' if S==2 else 'm',w=.32)])
        @part('turmdachgrund','moertel','root')
        def _(): return join([m for cy,zw,gl,zg,zs in tuerme[:1] for m in [(np.array([(*a,zg+.12),(*b,zg+.12),(*d,zs),(*c,zs)],F),np.array([(0,1,2),(0,2,3)],np.int32)) for (a,b),(c,d) in zip(kanten(quadrat(TX,cy,TH+.16 if S==2 else TH-.02)),kanten(quadrat(TX,cy,.10)))]+[(np.array([(*q,zg+.10) for q in quadrat(TX,cy,TH+.10)],F),np.array([(0,2,1),(0,3,2)],np.int32))]])
        @part('turmgrate','beschlag','root')
        def _():
            r=rng(43);M=[]
            for cy,zw,gl,zg,zs in tuerme[:1]:
                M+=grate(r,quadrat(TX,cy,TH+.16 if S==2 else TH-.02),zg+.12,quadrat(TX,cy,.10),zs);M.append(place(LIB['fiale'],(TX,cy,zs-.12),None,.55));M.append(place(LIB['krone'],(TX,cy,zs+.24),FR_,.30))
            return join(M)
        GZ=tuerme[0][1]+.42
        @part('glocke','beschlag','bell')
        def _(): return place(LIB['glocke'],(TX,TY,GZ),rot(0,0,0),1.15)
        @part('glockenjoch','eisen','bell')
        def _(): return join([rohr([(TX,TY-.95,GZ+.95),(TX,TY+.95,GZ+.95)],.05),mesh(lambda P:slab(poly(P[:,1]-F(TY),P[:,2]-F(GZ+1.02),[(-.42,-.10),(.42,-.10),(.30,.12),(-.30,.12)]),P[:,0]-F(TX),.09,.03)+F(.004)*fbm(P,12,2),(TX-.15,TY-.5,GZ+.85),(TX+.15,TY+.5,GZ+1.2),.014*DETAIL)])
    # ---------- Stundenkerze: zwoelf Ringe, oben halb herabgebrannt ----------
    KZ={1:(-.2+2.35,-2.0,0,0),3:(TX,-TY,5.72+.10,4.20)}.get(S if S==3 else 0)
    if KZ:
        kx,ky,kz,kh=KZ;kr=.60;top=kz+kh
        def kq(P): x,y=P[:,0]-F(kx),P[:,1]-F(ky);return x,y,P[:,2],np.sqrt(x*x+y*y),np.arctan2(y,x)
        def rand(a): return top-.25+.16*np.sin(a+.6)+.07*np.sin(3*a)      # ausgelaufener Rand
        @sdf('stundenplatte','werk','root',(kx-1.35,ky-1.35,kz-.12),(kx+1.35,ky+1.35,kz+.42),.016)
        def _(P): x,y,z,ra,a=kq(P);o=np.maximum(np.maximum(np.abs(x),np.abs(y)),(np.abs(x)+np.abs(y))*F(.72));return U(slab(o-F(TH+.12),z-F(kz+.05),.11,.03),slab(o-F(.90),z-F(kz+.24),.10,.03))+F(.010)*fbm(P,5,4,3)
        @sdf('stundenkerze','wachs','root',(kx-1.15,ky-1.15,kz+.25),(kx+1.15,ky+1.15,top+.12),.016)
        def _(P):
            x,y,z,ra,a=kq(P);t=(z-F(kz))/F(kh);R=F(kr)*(1.06-.14*t)+F(.030)*noise(P*V(1,1,.35),2.4,3)+F(.012)*noise(P*V(1,1,.3),7,4);d=smax(ra-R,z-rand(a),.05);d=smax(d,-ell(P,(kx,ky,top-.10),(.40,.40,.34)),.05)
            rr=rng(77)
            for i in range(26):                                          # Laeufe
                w=rr.uniform(0,6.283);L=rr.uniform(.35,2.6)*(1 if i%3 else 1.4);r0=rr.uniform(.045,.085);zt=float(rand(np.float32(w)));f=lambda q:kr*(1.06-.14*(q-kz)/kh)+.012;z2=max(kz+.45,zt-L)
                d=smin(d,tube(P,[(kx+f(zt)*np.cos(w)*.9,ky+f(zt)*np.sin(w)*.9,zt-.06),(kx+f(zt)*np.cos(w),ky+f(zt)*np.sin(w),zt-.22),(kx+f(z2)*np.cos(w+.05),ky+f(z2)*np.sin(w+.05),z2)],[r0,r0*.8,r0*1.25],.04),.07)
            fu=slab(ra-F(.86)-F(.16)*noise(np.stack([np.cos(a)*1.5,np.sin(a)*1.5,0*a],-1).astype(F),1.6,5),z-F(kz+.36),.07,.03);return smin(d,fu,.22)+F(.004)*fbm(P,12,3)
        @sdf('stundenringe','beschlag','root',(kx-.85,ky-.85,kz+.55),(kx+.85,ky+.85,top-.3),.011)
        def _(P):
            x,y,z,ra,a=kq(P);st_=F((kh-1.35)/11);k=np.clip(np.round((z-F(kz+.75))/st_),0,11);dz=z-F(kz+.75)-k*st_;R=F(kr)*(1.06-.14*(z-F(kz))/F(kh))+F(.045);h=np.where(k%3==0,F(.075),F(.040));e=np.maximum(np.abs(ra-R)-np.where(k%3==0,F(.050),F(.034)),np.abs(dz)-h)
            na=np.round(a/F(np.pi/6))*F(np.pi/6);n=np.where(k%3==0,np.sqrt(((a-na)*R)**2+dz**2+(ra-R-F(.05))**2)-F(.042),1.);return np.minimum(e,n)*F(.8)+F(.004)*fbm(P,9,3)
        @part('stundendocht','under','root')
        def _(): return mesh(lambda P:tube(P,[(kx,ky,top-.45),(kx+.02,ky,top-.05),(kx+.07,ky+.03,top+.16)],[.055,.045,.035],.02),(kx-.2,ky-.2,top-.5),(kx+.25,ky+.25,top+.25),.012*DETAIL)
        @part('stundenflamme','flamme','root')
        def _(): return mesh(lambda P:smin(ell(P,(kx+.07,ky+.03,top+.36),(.155,.155,.26)),tube(P,[(kx+.07,ky+.03,top+.45),(kx+.05,ky+.02,top+.72),(kx+.10,ky+.02,top+.98)],[.12,.065,.012],.05),.06),(kx-.3,ky-.3,top-.05),(kx+.4,ky+.35,top+1.05),.014*DETAIL)
    # ---------- Oberbau der Kathedrale ----------
    if S>=3:
        @part('oberwand','quader','root')
        def _():
            r=rng(50);M=[];rows=reihen(r,RMZ-.1,UZ1,.32)
            for i,(a,b) in enumerate(kanten(RM)):
                if i==0: continue
                R,L=wandrahmen(a,b);h=[[(x*.74+f*L,y*.74+5.52) for x,y in coffin(FW+.24,FH+.24)] for f in(.125,.375,.625,.875)] if i in(2,4) else [];M+=feld(r,(*a,0),R,[(0,4),(L,4),(L,7),(0,7)],rows,h)
            for i,(x,y) in enumerate(RM):
                if i<2: continue
                a=np.degrees(np.arctan2(y,(x+.4)*.6));q,w=pfeiler(r,x,y,a,.36,.26,RMZ-.1,UZ1,0,kopf=False);M+=q
            return join(M)
        @part('oberkern','moertel','root')
        def _(): return join(prisma(einzug(RM,.06),RMZ-.2,UZ2))
        @part('obergesims','werk','root')
        def _():
            r=rng(51);M=[]
            for i,(a,b) in enumerate(kanten(RM)): R,L=wandrahmen(a,b);M+=reihe(r,(*a,UZ1+.04),(*b,UZ1+.04),R,'g',4,.7)
            return join(M)
        @part('silberdach','dachsilber','root')
        def _(): return join(dach(rng(52),U0,UZ2,U1,UZ3,key='m'))
        @part('silbergrund','moertel','root')
        def _(): return join([(np.array([(*a,UZ2+.01),(*b,UZ2+.01),(*d,UZ3),(*c,UZ3)],F),np.array([(0,1,2),(0,2,3)],np.int32)) for (a,b),(c,d) in zip(kanten(U0),kanten(U1))]+[(np.array([(*q,UZ2-.01) for q in U0],F),np.array([(0,i+1,i) for i in range(1,5)],np.int32)),(np.array([(*q,UZ3) for q in U1],F),np.array([(0,i,i+1) for i in range(1,5)],np.int32))])
        @part('silbergrate','beschlag','root')
        def _():
            r=rng(53);M=grate(r,U0,UZ2,U1,UZ3)
            for a,b in kanten(U1): M+=reihe(r,(*a,UZ3+.02),(*b,UZ3+.02),wandrahmen(a,b)[0],'gr',4,.44)
            for x in np.arange(-2.3,1.6,.36): M.append(place(LIB['lanze'],(x,0,UZ3+.10),frame((1,0,0),(0,-1,0)),.95))
            return join(M)
        @sdf('silberdeckel','deckel','root',(U1[:,0].min()-.05,U1[:,1].min()-.05,UZ3-.1),(U1[:,0].max()+.05,U1[:,1].max()+.05,UZ3+.2),.016)
        def _(P): return slab(poly(P[:,0],P[:,1],U1)+F(.05),P[:,2]-F(UZ3),.09,.03)+F(.008)*fbm(P,6,3)
        for i in range(4):
            x=KX+i*JX;yi=cut([tuple(q) for q in RM[:,::-1]],np.clip(x,RM[:,0].min()+.05,9));yi=abs(yi[1]);so=KY-.05;si=yi if i else .7
            if i==0: continue
            lo=(x-.26,min(si,so)-.1,2.9);hi=(x+.26,so+.12,6.15)
            def bogen(P,x=x,so=so,si=si):
                s,z=P[:,1],P[:,2];th=np.linspace(0,np.pi/2,14);un=[(so-.12+(si-so+.12)*(1-np.cos(t)),3.15+(5.25-3.15)*np.sin(t)) for t in th];ob=[(si-.03,6.02),(so+.05,4.22),(so+.05,3.15)];d=poly(s,z,un+ob);m=(6.02-4.22)/(si-so);li=(z-F(4.22)-F(m)*(s-F(so)))/F(np.hypot(1,m));L=(s-F(so))*F(1/np.hypot(1,m))+(z-F(4.22))*F(m/np.hypot(1,m));g=np.abs((L/F(.36))%1-.5)*F(.36)
                e=U(slab(d,P[:,0]-F(x),.15,.015),slab(np.maximum(np.maximum(d,-li-F(.17)),li),P[:,0]-F(x),.215,.03));return e+F(.018)*np.exp(-(g/.010)**2)+F(.018)*np.maximum(noise(P,7,i)-F(.12),0)+F(.004)*fbm(P,9,3,i)
            part(f'strebebogen{i}','werk','root')(lambda b=bogen,lo=lo,hi=hi:(lambda m:join([m,mirror(m)]))(mesh(b,lo,hi,.0125*DETAIL)))
    # ---------- Kerzen ----------
    wachsorte=[];_r=rng(90)
    for i,(a,b) in enumerate(kanten(einzug(C,-.27))):                    # auf der Kante des Sockelgesimses
        if i==0: continue
        R,L=wandrahmen(a,b)
        for f in np.arange(.55,L-.3,1.05): wachsorte.append((V(*(a+(b-a)*(f+_r.uniform(-.15,.15))/L),.70),R,_r.uniform(.75,1.05)))
    for y in np.arange(-1.0,1.01,.5): wachsorte.append((V(XF+.13,y+_r.uniform(-.1,.1),5.36),FR_,_r.uniform(.7,1.)))
    @part('wachslauf','wachs','root')
    def _():
        r=rng(61);M=[]
        def l(o,R,s,b=1.): v,f=LIB[f'lauf_{r.integers(3)}'];M.append(place((v*V(b,1,1),f),o,R,s))
        for y in((-.82,.82) if S<3 else (-.92,.0,.92)): l((XF+.13,y,5.36),FR_,.95 if S==3 else .75)
        for s in(1,-1): l((4.34,s*1.55,.505),FR_,.55);l((4.74,s*1.72,.335),FR_,.45)
        for o,R,_s in fens[:4]: l(o-R[:,1]*(FH/2+.02)+R[:,2]*.33,R,.62)
        for o,R,g in wachsorte: l(o,R,g)
        if S>=2:
            for x,y,L,n in felder:
                R=frame(np.cross(UP,V(*n)),n)
                for f in((0,) if S==2 else (r.uniform(-.2,.2),)): l(V(x,y,3.075)+R[:,2]*.33+R[:,0]*f*L,R,.72)
        return join(M)
    def licht():
        r=rng(60);K=[]
        def k(x,y,z,s,a=None): K.append((x,y,z,s*r.uniform(.9,1.1),r.uniform(0,360) if a is None else a,int(r.integers(3))))
        for s in(1,-1): k(4.10,s*1.62,.50,4.6);k(4.55,s*1.75,.33,3.6);k(4.95,s*1.95,.17,3.2);k(3.0,s*.62,.50,3.4)
        k(2.15,.0,1.12,3.4);k(1.2,.12,1.14,4.);[k(x,s*y,.50,g) for s in(1,-1) for x,y,g in((2.35,.78,4.2),(1.3,.95,5.),(.45,.8,5.))]
        for o,R,_s in fens[:4]: p=o-R[:,1]*(FH/2+.02)+R[:,2]*.26;k(*(p+R[:,0]*.20),2.6);k(*(p-R[:,0]*.17),2.9)
        for j,(o,R,g) in enumerate(wachsorte[:-5]):
            if j%2==0: q=o-R[:,2]*.10;k(*q,3.6*g);k(*(q+R[:,0]*.17),2.6*g);k(*(q-R[:,0]*.15),2.2*g)
        if S<3: [k(XF-.10,y,5.38,3.6) for y in(-.82,.82)]
        else:
            for y in np.linspace(-1.05,1.05,7): k(XF-.12,y,5.37,3.6+.9*(abs(y)<.5))
        if S>=2:
            for x,y,L,n in felder: [k(x+n[1]*f*L+n[0]*.12,y+n[0]*f*L+n[1]*.12,3.08,(3.2 if S==2 else 3.6)) for f in((0,) if S==2 else (-.22,.10,.29) if r.random()<.6 else (.05,))]
            cy,zw=tuerme[0][:2];[k(TX+a*.72,cy+b*.72,zw+.17,2.6) for a,b in((1,.45),(1,-.45),(.45,-1))]
        if S>=3:
            cy,zw=tuerme[1][:2];k(TX,cy,zw+.17,8.5);[k(TX+.45*np.cos(a),cy+.45*np.sin(a),zw+.17,5.) for a in(0.3,1.6,2.9,4.1,5.4)]
        return kerzen(K)
    for i,(n,m) in enumerate((('wachs','wachs'),('docht','under'),('flammen','flamme'))): part(n,m,'root')(lambda i=i:licht()[i])
    # ---------- Tuecher in Teamfarbe ----------
    def bahre(p0,z0,p1,z1,x0,x1,seed,un,over,ho=.145,ze=.34):
        """Bahrtuch quer ueber dem Dach"""
        n=max(12,int((x1-x0)/.075));u=np.linspace(0,1,n);hw0=abs(cut([tuple(q) for q in p0[:,::-1]],(x0+x1)/2)[1]);hw1=abs(cut([tuple(q) for q in p1[:,::-1]],(x0+x1)/2)[1]);S_=np.hypot(hw0-hw1,z0-z1);prof=[(-hw0-.16,z0-over),(-hw0-.12,z0+.12),(-hw1-.05,z1+.24),(hw1+.05,z1+.24),(hw0+.12,z0+.12),(hw0+.16,z0-over)];p=resample([(0,a,b) for a,b in prof],.075);m=len(p);U_,T=g2(n,m)
        X=np.stack([x0+U_*(x1-x0)+.05*np.sin(T*23+seed)*(U_-.5),np.tile(p[:,1],(n,1)),np.tile(p[:,2],(n,1))+.05+.05*np.sin(U_*9+3*T+seed)],-1).astype(F)
        kern=huelle(p0,z0,p1,z1+.12,ho);wa=huelle(einzug(np.asarray(p0),.10),un,einzug(np.asarray(p0),.12),z0,.02);col=baked(lambda P:np.minimum(kern(P),wa(P)),(x0-.5,-hw0-.9,un),(x1+.5,hw0+.9,z1+.7),.06)
        lv=(m-1)*.075;w=x1-x0;pin=((np.abs(T-.5)<.012)).astype(F);z=[(w/2,over+S_*.55,ze,-1),(w/2,lv-over-S_*.55,ze,1)]
        return tuch(X,pin,col,4,seed,rand=.10,zeichen=z,steps=150,fric=.5,wind=(.3,.2,0),side=.10,bot=.05,holes=2.)
    def fahne(o,b,L,R,seed,ze=.27,wand=None):
        """haengende Fahne; o = Mitte der Querstange, R = Rahmen (quer, hoch, nach vorn)"""
        nu=max(14,int(b/.06));nv=int(L/.06);u,t=g2(nu,nv);X=(np.stack([(u-.5)*b*(1-.05*t),-L*t,.03*np.sin(u*13+seed)*t+.03],-1).reshape(-1,3).astype(F)@R.T+V(*o)).reshape(nu,nv,3).astype(F);n=R[:,2];c=float(n@V(*o))
        col=(lambda P:P@n-F(c-.03)) if wand else (lambda P:P[:,2]+F(1))
        return tuch(X,(t<.02).astype(F),col,4,seed,rand=.07,zeichen=[(b/2,L*.36,ze,1)],steps=110,wind=tuple(float(q) for q in n*1.6+R[:,0]*1.),side=.10,bot=.24,holes=2.)
    T=[];ST=[(4.55,2.62),(4.55,-2.62)]
    for i,(x,y) in enumerate(ST): T.append(lambda x=x,y=y,i=i:fahne((x+.07,y,3.45),1.15,2.35,FR_,60+i,.31))
    if S<3: T.append(lambda:bahre(R0,Z2,R1,RZ,-2.25,-.05,71,1.9,.75,ze=.42,ho=.10))
    if S>=3:
        T.append(lambda:bahre(U0,UZ2,U1,UZ3,-.75,.85,72,4.9,.90,ze=.34));T.append(lambda:bahre(U0,UZ2,U1,UZ3,-2.35,-1.15,73,4.9,.90,ze=.32))
        T.append(lambda:fahne((TX+TH+.24,-TY,3.72),1.30,2.75,FR_,75,.30,1))
    if S>=2: T.append(lambda:fahne((TX+TH+.24,TY,4.50),1.30,3.10,FR_,74,.30,1))
    for i,f in enumerate(T):
        part(f'tuch{i}','cloth','root')(f)                               # liefert (Stoff, Zeichen), teile() trennt sie
    @part('standarten','eisen','root')
    def _():
        M=[]
        for x,y in ST:
            M+=[rohr([(x,y,-.1),(x,y,3.92)],[.055,.042]),mesh(lambda P:ell(P,(x,y,3.89),(.155,.155,.035)),(x-.2,y-.2,3.82),(x+.2,y+.2,3.96),.010*DETAIL),rohr([(x+.05,y-.68,3.47),(x+.05,y+.68,3.47)],.032),place(LIB['krone'],(x,y,3.98),FR_,.24)]+[mesh(lambda P,s=s:ell(P,(x+.05,y+s*.70,3.47),(.05,.06,.05)),(x-.1,y+s*.7-.1,3.35),(x+.2,y+s*.7+.1,3.6),.012*DETAIL) for s in(1,-1)]
        for cy,z in ([(TY,4.52)] if S>=2 else [])+([(-TY,3.74)] if S>=3 else []): M+=[rohr([(TX+TH+.20,cy-.75,z),(TX+TH+.20,cy+.75,z)],.035)]+[rohr([(TX+TH-.1,cy+s*.5,z+.0),(TX+TH+.20,cy+s*.5,z)],.03) for s in(1,-1)]
        return join(M)
    @part('ketten','eisen','root')
    def _():
        M=[]
        for s in(1,-1):
            M.append(chain(sag((4.55,s*2.62,3.30),(XF+.05,s*2.0,3.95),.55,40),.17,.021,s+3));M.append(chain(sag((4.55,s*2.62,1.05),(5.75,s*2.15,.95),.25,24),.17,.021,s+5));M.append(rohr([(5.75,s*2.15,-.1),(5.75,s*2.15,1.0)],[.075,.05]));M.append(place(LIB['lanze'],(5.75,s*2.15,.95),FR_,.55))
            for x in(-1.2,): M.append(chain(sag((XF+.02,s*1.95,3.75),(XF+.16,s*.62,4.05),.45,30),.15,.019,s+9))
        if S>=2: M.append(chain(sag((TX+.62,TY-.60,tuerme[0][1]+.25),(TX+1.3,TY-.62,2.4),.0,30),.15,.019,2))
        return join(M)
    @part('siegel','seal','root')
    def _():
        m=mesh(lambda q:seal(q,.030,2),(-.045,-.045,-.010),(.045,.045,.016),.0009*DETAIL);M=[place(m,(XF+.20,s*1.28,3.62),FR_@rot(0,0,s*8),6.) for s in(1,-1)]
        return join(M)
    # ---------- Boden: aufgebrochene Erde ----------
    ax,ay=(6.0,4.8) if S==1 else (6.35,6.0)
    EX,XM=(2.8,.45) if S==1 else (4.,.1)
    def hoehe(x,y):
        P=np.stack([x,y,0*x],-1).astype(F);r=(np.abs((x-XM)/ax)**EX+np.abs(y/ay)**EX)**(1/EX)+.07*noise(P,.8,3)+.014*noise(P,3,4);d=poly(x.astype(F),y.astype(F),C);auf=.26*np.exp(-np.maximum(d,0)/.55)
        d1,d2=cells(np.stack([x,y,0*x],-1).astype(F),.95,5);ri=np.exp(-((d2-d1+.05*noise(P,6,8))/.055)**2);h=.10+auf+.07*fbm(P,1.6,4,5)+.055*np.abs(fbm(P,5,4,6))-.17*ri*sstep(1.02,.8,r)+.022*np.abs(noise(P,11,8))+.012*noise(P,24,9)
        return np.where(r<.93,np.maximum(h,.015),h)*sstep(1.,.86,r)-.12*sstep(.93,1.06,r)
    @part('grabsteine','deckel','root')
    def _():
        L=[(2.35,2.72,24,7,.9),(-.9,-2.62,-14,-7,.95),(-2.6,-2.2,-10,6,.8),(-1.6,2.45,14,8,.9),(-4.22,.55,180,6,.85)] if S==1 else [(2.35,2.72,24,7,.9),(-.9,-2.62,-14,-7,.95),(-2.6,-2.2,-10,6,.8)]
        return join([place(LIB['grab'],(x,y,-.02),rot(0,0,a)@rot(0,k,0)@rot(k*.6,0,0)@FR_,s) for x,y,a,k,s in L])
def teile(fig,only):
    lib();out=[]
    for n,m,b,g in fig.build(only=only):
        if n.startswith('tuch'): out+=[(n,m,b,g[0]),('stickerei'+n[4:],'beschlag',b,g[1])]
        else: out.append((n,m,b,g))
    return out
def gelenke(S):
    g={'root':(None,(0,0,0)),'doorL':('root',(XF+.36,.99,.53)),'doorR':('root',(XF+.36,-.99,.53))}
    if S>=2: g['bell']=('root',(TX,TY,4.70+.42+.95))
    return g
def nah(H):
    k=H/6.2;b=1 if H<7 else 1.18
    return {'dreiviertel':dict(target=(.4,0,H*.42),span=11.0*b,az=-34,el=17),'vorn':dict(target=(.4,0,H*.42),span=11.*b,az=0,el=8),'hinten34':dict(target=(0,0,H*.42),span=11.*b,az=142,el=20),'seite':dict(target=(0,0,H*.42),span=11.*b,az=-90,el=10),
     'spiel':dict(target=(.2,0,H*.28),span=13.*b,az=-25,el=57),'tor':dict(target=(3.6,0,2.6),span=6.6,az=-22,el=8),'dachnah':dict(target=(0,0,H*.68),span=6.5,az=-48,el=32),'mauer':dict(target=(-1.,-2.6,1.7),span=4.2,az=-70,el=10),'fussnah':dict(target=(4.2,-2.2,.7),span=3.4,az=-38,el=20)}
