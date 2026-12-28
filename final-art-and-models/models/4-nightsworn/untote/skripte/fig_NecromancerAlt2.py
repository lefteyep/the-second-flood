"""UN_Necromancer, Totenbeschwoerer: lebender Greis der Gruftwache. Sargkragen, Gewand in gerechneten Lagen, Stab mit Kerzenkranz."""
from untot import *
from scipy.ndimage import map_coordinates
import fcntl
H=2.0
fig=Fig('Necromancer');part=fig.part
def sdf(n,m,b,lo,hi,h): return fig.sdf(n,m,b,lo,hi,h*(1 if n in('kopf','augapfel','iris','pupille','handL','handR','ring','docht','flamme') else 1.5))
MATS={
 'greis':  dict(a='#B5A698',b='#9A7F74',rough=.52,metal=0,f=20,bump=.40,bf=330,edge='#CDBFB0',ew=.25,dirt='#5A3B36',dw=.45,sss=.12),
 'cloth':  dict(a='#584463',b='#33273D',stain=.32,rough=.88,metal=0,f=7,bump=.35,bf=420,edge='#957BA2',ew=.4,dirt='#140C18',dw=.65,sheen=.35,team=1),
 'leinen': dict(a='#B4AA97',b='#80766A',stain=.35,rough=.9,metal=0,f=8,bump=.4,bf=420,edge='#D6CDBB',ew=.4,dirt='#1E1914',dw=.75,sheen=.3),
 'nacht':  dict(a='#2D2734',b='#19161D',stain=.2,rough=.9,metal=0,f=7,bump=.35,bf=420,edge='#5A5060',ew=.35,dirt='#08070A',dw=.6,sheen=.3),
 'borte':  dict(a='#A8A69E',b='#6B6A69',rough=.42,metal=.9,f=22,bump=.25,bf=500,edge='#E0DBCB',ew=.9,dirt='#15130F',dw=1.),
 'schwarzleder':dict(a='#37323A',b='#201D23',rough=.5,metal=0,f=18,bump=.45,bf=200,edge='#77707A',ew=.7,dirt='#0A090B',dw=.85),
 'augweiss':dict(a='#B9B0A2',b='#A0948A',rough=.16,metal=0,f=60,bump=.01,bf=60,edge='#B9B0A2',ew=0,dirt='#4A2E2C',dw=.7,sss=.1),
 'iris':   dict(a='#8C8F8A',b='#5C605E',rough=.14,metal=0,f=900,bump=.01,bf=60,edge='#8C8F8A',ew=0,dirt='#1C2226',dw=.7),
 'pupille':dict(a='#050505',b='#050505',rough=.12,metal=0,f=10,bump=.01,bf=60,edge='#050505',ew=0,dirt='#000000',dw=.2),
 'greisenhaar':dict(a='#C3BEB4',b='#97928A',rough=.5,metal=0,f=40,bump=.05,bf=200,edge='#D6D2C8',ew=.2,dirt='#4C4640',dw=.6),
}
# ---------- Masse ----------
HO,HS,HR=(.058,0,1.735),.0112,rot(0,5,0)
SH,EL_,WR=(0,.185,1.470),(-.055,.300,1.195),(.150,.355,1.075)
SR,ER,WRr=(0,-.185,1.470),(-.060,-.310,1.205),(.165,-.385,1.175)
HIP,KN,AN=(0,.09,.97),(.03,.115,.52),(-.01,.13,.09)
ZT=[.66,.80,.95,1.06,1.12,1.24,1.36,1.45,1.52,1.57]
AT=[.165,.155,.142,.126,.118,.126,.140,.128,.095,.070];BT=[.205,.195,.178,.152,.143,.156,.185,.182,.120,.075]
torso=profil(ZT,AT,BT,0.)
fall=lambda x,w:np.exp(-(x/F(w))**2)
def line(q,pts): return tube(q,pts,0.)
# ---------- Kopf, cm, Mitte zwischen den Ohren ----------
AU=(6.55,3.15,.55)
def ohr(q):
    e=loc(q,(-.6,7.15,-.2),rot(0,-10,0)@rot(0,0,26));x,y,z=e.T     # x vor, y aussen, z hoch
    hel=[(1.0,.2,-.3),(1.5,.5,1.2),(1.1,.9,2.7),(-.3,1.1,3.4),(-1.7,1.1,2.7),(-2.2,1.05,1.0),(-1.9,.95,-.7),(-1.0,.7,-2.2)]
    d=slab(poly(x,z,[(1.2,-1.4),(1.4,1.2),(.9,2.8),(-.3,3.4),(-1.7,2.6),(-2.1,1.0),(-1.7,-.9),(-.7,-3.1),(.4,-3.2)]),y-.35,.18,0)-.15
    d=smin(d,tube(e,hel,[.25,.33,.36,.38,.36,.33,.3,.3]),.2)
    d=smin(d,tube(e,[(-.2,.75,2.4),(-1.0,.85,1.3),(-1.0,.85,0.),(-.4,.75,-1.3)],[.2,.32,.34,.3]),.3)
    d=smin(d,ell(e,(-.1,.5,-2.7),(.85,.4,1.05)),.5);d=smin(d,ell(e,(1.15,.55,-.4),(.4,.4,.65)),.3)
    return smax(d,-ell(e,(.25,.9,-.2),(.75,.85,1.05)),.35)
def kopf_cm(p0):
    p=p0+np.stack([p0[:,0]*0,F(.16)*noise(p0,.13,1),F(.13)*noise(p0,.12,2)],-1);q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=smin(ell(p,(-1.6,0,4.6),(9.5,7.4,7.2)),ell(p,(3.8,0,4.7),(4.9,5.8,5.4)),3)
    d=smax(d,-ell(q,(4.3,8.7,2.2),(3.1,2.1,3.2)),2.)
    d=smin(d,ell(p,(3.0,0,-2.4),(5.3,5.9,5.6)),2.6);d=smin(d,ell(p,(5.3,0,-5.3),(3.65,3.0,2.9)),1.8)
    d=smin(d,tube(q,[(-.8,5.7,-1.6),(-.4,5.5,-5.0),(3.2,4.4,-7.9),(6.4,2.2,-9.1),(7.3,0,-9.3)],[.9,.95,1.0,1.1,1.2],1.),2.8)
    d=smin(d,ell(q,(8.0,.55,-9.2),(1.25,1.3,1.15)),1.2)
    d=smin(d,tube(q,[(7.8,0,2.5),(8.0,1.9,2.9),(7.2,4.3,2.6),(6.0,5.6,1.2)],[.95,.95,.8,.6],.8),1.3)
    d=smin(d,tube(q,[(7.0,3.2,-2.0),(6.0,4.8,-1.7),(3.4,6.0,-1.1),(0,6.5,-.5)],[.95,1.05,.65,.5],1.),2.4)
    d=smax(d,-ell(q,(9.0,3.05,.55),(2.3,1.95,1.25),rot(0,0,16)),1.0)
    d=smax(d,-ell(q,(6.2,7.1,-4.9),(3.0,1.8,2.3)),3.2)
    # Nase
    n=tube(p,[(7.9,0,2.2),(8.9,0,.7),(9.9,0,-.9),(10.55,0,-2.3)],[.90,.74,.80,.84],.6)
    n=smin(n,ell(q,(10.75,.28,-2.75),(.80,.62,.72)),.5);n=smin(n,ell(q,(9.35,1.30,-3.0),(1.0,.55,.72),rot(0,18,-14)),.55)
    n=smin(n,tube(q,[(7.6,1.15,1.1),(8.0,1.55,-.8),(8.0,1.95,-2.5)],[.45,.62,.85],.5),1.1)
    n=smin(n,tube(q,[(8.3,.65,.7),(8.75,1.05,-1.2),(8.8,1.30,-2.6)],[.5,.72,.70],.4),.7)
    n=smin(n,ell(q,(8.6,.55,-1.9),(1.35,1.25,1.6)),.8)
    d=smin(d,n,.9);d=smax(d,-ell(q,(9.80,.58,-3.78),(.70,.29,.50),rot(0,-15,-14)),.25)
    # Augen: Lider als Schale um den Augapfel
    e=q-V(*AU);ball=ln(e)-F(1.47);yn=np.clip(e[:,1]/F(1.20),-1,1);tilt=-.06*e[:,1]
    up=.21*(1-yn**2)*(1-.18*yn)+tilt;lo=-.46*(1-yn**2)*(1+.15*yn)+tilt
    op=np.maximum(np.maximum(e[:,2]-up,lo-e[:,2]),np.abs(e[:,1])-1.17)
    d=smin(d,tube(q,[(7.75,1.7,1.75),(7.95,3.0,1.95),(7.2,4.6,1.1),(6.5,5.2,.2)],[.35,.5,.45,.3],.4),.55)       # Deckfalte
    d=smin(d,tube(q,[(7.75,1.95,-.65),(7.55,3.2,-1.15),(6.75,4.5,-.75)],[.22,.36,.22],.3),.55)                    # Traenensack
    d=smin(d,ball,.42);d=smax(d,-np.maximum(op,-(e[:,0]-F(.35))),.09)
    d=d+F(.10)*fall(np.abs(ln(e)-1.5)+3*np.abs(e[:,2]-(.62*(1-yn**2)+.12+tilt))*(e[:,0]>0)+9*(e[:,0]<=0),.35)      # Lidfurche
    # Mund
    zm=F(-5.25)-.055*y**2;fr=x>6.5
    d=smin(d,tube(q,[(8.75,0,-4.85),(8.6,.9,-4.80),(7.9,2.1,-5.15)],[.42,.36,.12],.2),.45);d=smin(d,tube(q,[(8.75,0,-5.72),(8.45,1.1,-5.72),(7.7,2.1,-5.55)],[.42,.36,.10],.2),.5)
    ms=np.sqrt((z-zm)**2+np.maximum(y-F(2.55),0)**2);d=np.where(fr,d+F(.34)*fall(ms,.13)+F(.10)*fall(ms,.34),d)
    d=d+F(.22)*fall(line(p,[(9.8,0,-3.9),(9.2,0,-4.6)]),.33)
    d=d+F(.35)*fall(line(q,[(8.7,0,-7.05),(8.2,1.3,-6.95),(7.4,2.4,-6.7)]),.55)
    # Falten
    w=.16*noise(p,.7,11);g=lambda pts,b,t:F(t)*fall(line(q,pts)+w*.5,b)
    d=smin(d,tube(q,[(8.9,1.9,-2.7),(8.1,3.0,-4.2),(7.0,3.8,-5.9)],[.3,.55,.4],.4),.9)
    d=d+g([(8.75,2.25,-2.9),(8.6,2.35,-3.7),(8.1,2.85,-5.0),(7.4,3.25,-6.6)],.26,.21)
    d=d+g([(7.9,2.65,-5.6),(7.5,2.95,-6.9),(6.9,3.1,-8.0)],.20,.20)+g([(5.7,4.9,-3.4),(5.6,4.6,-5.2),(5.2,4.6,-6.9)],.24,.16)+g([(4.8,5.6,-3.6),(4.5,5.3,-5.6)],.2,.11)
    d=d+g([(7.9,2.2,-1.35),(7.7,3.1,-1.85),(6.9,4.4,-1.55)],.22,.17)+g([(9.3,.62,3.4),(9.25,.52,2.6),(9.6,.50,1.7)],.19,.17)+g([(8.9,0,1.75),(8.7,1.0,1.6)],.18,.07)
    for a in((6.4,5.15,1.3),(6.1,5.7,.6),(6.1,5.7,-.2),(6.2,5.4,-1.0)): d=d+g([(6.85,4.65,.35),a,(a[0]-1.0,a[1]+.6,a[2]+(a[2]-.3)*.9)],.13,.13)
    wz=z+.45*noise(p,.42,21)-.10*y+.018*y*y
    for z0,t in((4.4,.10),(5.45,.13),(6.5,.12),(7.5,.08)): d=np.where(x>2,d+F(t)*fall(wz-z0,.17)*sstep(6.2,3.2,y)*sstep(2,5,x),d)
    v=line(p,[(5.0,6.0,3.0),(4.2,6.2,4.3),(4.6,5.9,5.6),(3.4,5.9,6.9)]);d=d-F(.07)*fall(v,.18)                            # Schlaefenader
    # Haut: feine Knitter und Poren
    lo_=sstep(5.,0.,np.abs(z+3.));k=np.stack([p[:,0]*1.2,p[:,1]*1.2,p[:,2]*3.2],-1);d=d+F(.055)*fbm(k,.9,3,31)*lo_+F(.014)*noise(p,4.6,32)+F(.05)*fbm(p,.5,2,33)
    d=smin(d,ohr(q),.35)
    return d
def L(P): return (loc(P,HO,HR)/F(HS)).astype(F)
def W(p): return (np.asarray(p,F)*F(HS))@HR.T+V(*HO)
@sdf('kopf','greis','head',(-.09,-.12,1.605),(.195,.12,1.885),.00088)
def _(P): return np.maximum(kopf_cm(L(P))*F(HS*.85),F(1.61)-P[:,2])
def hals(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=tube(P,[(-.020,0,1.43),(-.005,0,1.55),(.020,0,1.67)],[.066,.056,.060],.02)
    d=smin(d,tube(q,[(.060,.014,1.485),(.030,.044,1.575),(-.010,.070,1.690)],[.012,.013,.016]),.014)                      # Kopfwender
    d=smin(d,ell(P,(.066,0,1.570),(.013,.012,.018)),.014);d=smin(d,tube(q,[(.055,.010,1.48),(.066,.008,1.59),(.115,.012,1.622)],[.004,.004,.005]),.014)
    w=P[:,2]+.006*noise(P,18,3)-.35*np.maximum(P[:,0],0)
    for z0 in(1.500,1.522,1.546,1.566): d=d+F(.0016)*fall(w-z0,.0022)*(P[:,0]>0)
    return d+F(.0004)*fbm(P,160,3)
@sdf('hals','greis','neck',(-.12,-.11,1.43),(.14,.11,1.70),.0010)
def _(P): return hals(P)
BL=norm(V(1,0,-.10))
def auge(s): return W((AU[0],s*AU[1],AU[2]))
for nm,mt,r,cut in(('augapfel','augweiss',1.25,None),('iris','iris',1.268,.60),('pupille','pupille',1.280,.29)):
    def f(P,r=r,cut=cut):
        o=None
        for s in(1,-1):
            c=auge(s);q=P-c;d=ln(q)-F(r*HS);bl=norm(BL+V(0,-.03*s,0))
            if cut: a=q@bl;d=np.maximum(np.maximum(d,ln(q-a[:,None]*bl)-F(cut*HS)),-a)
            o=d if o is None else np.minimum(o,d)
        return o
    c=auge(1);sdf(nm,mt,'head',(c[0]-.017,-c[1]-.017,c[2]-.017),(c[0]+.017,c[1]+.017,c[2]+.017),.0004)(f)
# ---------- Haar: einzelne Straehnen als Roehren ----------
def tubes(C,R,k=4):
    n,m=C.shape[:2];T=norm(np.gradient(C,axis=1));a=norm(np.cross(T,V(.31,.83,.42)));b=np.cross(T,a);t=np.arange(k)*2*np.pi/k
    v=C[:,:,None]+R[:,:,None,None]*(a[:,:,None]*np.cos(t)[None,None,:,None]+b[:,:,None]*np.sin(t)[None,None,:,None]);I=np.arange(n*m*k).reshape(n,m,k);J=np.roll(I,-1,2)
    A,B,Cc,D=I[:,:-1],J[:,:-1],J[:,1:],I[:,1:];f=np.concatenate([np.stack([A,B,Cc],-1).reshape(-1,3),np.stack([A,Cc,D],-1).reshape(-1,3)])
    return v.reshape(-1,3).astype(F),f.astype(np.int32)
def proj(p,n=5):
    for _ in range(n): p=p-kopf_cm(p)[:,None]*grad(kopf_cm,p,.05)
    return p.astype(F)
def grow(p,n0,L_,sink,m,seed,kl=9,clump=.55,lift=.25,wave=.18,avoid=None,r0=.045):
    """Straehnen in cm: Wurzel p, Anfangsrichtung n0, Laenge L_, sink = Zielrichtung je Straehne"""
    r=np.random.default_rng(seed);n=len(p);C=np.zeros((n,m,3),F);C[:,0]=p-n0*.12;D=norm(n0*lift+sink*.35);st=(L_/(m-1))[:,None]
    for i in range(1,m):
        t=i/(m-1);D=norm(D*(.72)+sink*.28+.06*np.stack([noise(np.stack([p[:,0]*3,p[:,1]*3,p[:,2]*0+t*4],-1).astype(F),1.,seed+a) for a in range(3)],-1)*wave/.18);c=C[:,i-1]+D*st
        if avoid is not None:
            e=avoid(c);b=e<.12
            if b.any(): c[b]+=grad(avoid,c[b],.05)*(.14-e[b])[:,None]
        C[:,i]=c
    g=C[r.choice(n,min(kl,n),replace=False)];j=np.argmin(((C[:,None,0]-g[None,:,0])**2).sum(-1),1);t=np.linspace(0,1,m)[None,:,None];k=clump*sstep(.1,1.,t);C=C*(1-k)+(g[j]+ (C[:,:1]-g[j][:,:1])*.25)*k
    rad=r0*r.uniform(.6,1.25,(n,1))*np.interp(np.linspace(0,1,m),[0,.1,.6,1],[.8,1,.85,.15])[None];return C.astype(F),rad.astype(F)
def toworld(cr): C,R=cr;return (C.reshape(-1,3)@HR.T*F(HS)+V(*HO)).reshape(C.shape).astype(F),R*F(HS)
def seeds(n,lo,hi,seed,ok=None):
    r=np.random.default_rng(seed);p=proj(r.uniform(lo,hi,(n*2,3)).astype(F));
    if ok is not None: p=p[ok(p)]
    p=p[:n];return p,grad(kopf_cm,p,.05)
DN=lambda p,x,y=0.:norm(np.stack([p[:,0]*0+x,-p[:,1]*y,p[:,0]*0-1],-1))
@part('bart','greisenhaar','jaw')
def _():
    o=[];r=np.random.default_rng(2)
    p,n=seeds(1300,(6.0,-2.3,-10.6),(9.6,2.3,-7.4),1,lambda p:p[:,2]<-7.3);o.append(grow(p,n,r.uniform(9,21,len(p))*(1-.10*np.abs(p[:,1])),DN(p,.10,.045),26,3,20,.72,.5,.25,kopf_cm,.028))
    p,n=seeds(800,(1.5,-6.0,-9.8),(6.5,6.0,-7.2),4,lambda p:(p[:,2]<-6.6));o.append(grow(p,n,r.uniform(3,8,len(p)),DN(p,.35,.03),14,5,24,.5,.5,.2,kopf_cm,.024))
    p,n=seeds(520,(8.0,-2.7,-4.9),(9.6,2.7,-3.9),6,lambda p:(p[:,2]<-3.9)&(np.abs(p[:,1])>.35));s=np.stack([p[:,0]*0+.05,np.sign(p[:,1])*np.interp(np.abs(p[:,1]),[0,2.5],[1.1,.45]),p[:,0]*0-1],-1);o.append(grow(p,n,np.interp(np.abs(p[:,1]),[0,2.6],[1.6,6.5])*r.uniform(.7,1.2,len(p)),norm(s),14,7,14,.5,.45,.15,kopf_cm,.025))
    return join([tubes(*toworld(c)) for c in o])
@part('brauen','greisenhaar','head')
def _():
    p,n=seeds(620,(6.2,-5.6,2.2),(9.6,5.6,3.6),11,lambda p:(np.abs(p[:,1])>1.1)&(np.abs(p[:,2]-np.interp(np.abs(p[:,1]),[1.1,3.4,5.6],[2.5,3.15,2.2]))<.36));r=np.random.default_rng(12)
    s=norm(np.stack([p[:,0]*0-.25,np.sign(p[:,1])*1.,.34-.16*np.abs(p[:,1])],-1));return tubes(*toworld(grow(p,n,r.uniform(.8,1.7,len(p)),s,9,13,30,.25,.16,.35,kopf_cm,.020)))
@part('haar','greisenhaar','head')
def _():
    r=np.random.default_rng(20);avoid=lambda c:np.minimum(kopf_cm(c),hals(W(c))/F(HS)-.1)
    ok=lambda p:(p[:,0]<1.6)&(p[:,2]>-4)&(p[:,2]<5.2-.25*p[:,0]+.8*noise(p,.8,3))&~((p[:,0]>-3.2)&(np.abs(p[:,1])>4.6)&(p[:,2]<5.2))
    p,n=seeds(2600,(-11,-7.6,-4),(1.6,7.6,6),21,ok);s=norm(np.stack([np.where(p[:,0]>-3,-.75,-.12),p[:,1]*.03,p[:,0]*0-1],-1))
    return tubes(*toworld(grow(p,n,np.interp(p[:,2],[-4,5],[14,25])*r.uniform(.7,1.1,len(p)),s,22,23,60,.72,.4,.25,avoid,.028)))
# ---------- Haende: x zum Knoechel, y zum Daumen, z Innenseite ----------
def hand(q,curl,th,s=1.08,ulna=1.):
    """curl: je Finger (Grund, Mitte, Ende) in Grad, th: Daumenpunkte"""
    q=q/F(s);d=tube(q,[(-.06,.0,-.001),(-.02,.0,-.001),(.012,.0,.0)],[.0235,.0205,.021],.01);d=smax(d,np.abs(q[:,2])-F(.0170),.012)
    d=smin(d,ell(q,(-.014,-.019,-.010),(.010,.008,.008)),.010);KX=(.084,.088,.083,.074);KY=(.0300,.0098,-.0110,-.0300);nails=None;seh=None
    for i in range(4):
        b=np.array((.012,KY[i]*.52,.002));k=np.array((KX[i],KY[i],-.0015-.002*(i in(1,2))));d=smin(d,tube(q,[b,lerp(b,k,.55),k],[.0125,.0098,.0096]),.011)
    d=smin(d,ell(q,(.036,.026,.012),(.030,.014,.013),rot(0,0,22)),.012);d=smin(d,ell(q,(.036,-.024,.010),(.032,.012,.012)),.012)       # Daumen-, Kleinfingerballen
    for i in range(4):
        k=np.array((KX[i],KY[i],-.0015-.002*(i in(1,2))));f=(.94,1.,.95,.80)[i];Ls=np.array((.046,.029,.0225))*f;r=np.array((.0086,.0074,.0067,.0056))*(.97 if i<3 else .88);a=0;p=k;pts=[k];sp=(.10,.03,-.04,-.12)[i]
        for j in range(3): a+=np.radians(curl[i][j]);p=p+Ls[j]*np.array((np.cos(a),sp*np.cos(a)*.8,np.sin(a)));pts.append(p)
        g=None
        for j in range(3): m=lerp(pts[j],pts[j+1],.5);e=tube(q,[pts[j],m,pts[j+1]],[r[j]*1.04,r[j]*.90,r[j+1]*1.05]);g=e if g is None else smin(g,e,.004)
        a_=0
        for j in range(3):                                       # Knoechel und Querfalten
            a0=a_;a_+=np.radians(curl[i][j]);m=(a0+a_)/2;up=np.array((np.sin(m),0,-np.cos(m)));g=smin(g,ell(q,pts[j]+up*r[j]*(.42 if j else .35),(r[j]*.85,r[j]*(.40 if j else .66),r[j]*.80)),.005)
            if j:
                t=np.array((np.cos(m),0,np.sin(m)));u=(q-V(*pts[j]))@V(*t);o=((q-V(*pts[j]))@V(*up)>0)&(ln(q-V(*pts[j]))<.014)
                for w0 in(-.0032,0,.0032): g=g+F(.00028)*fall(u-w0*.9,.0006)*o
        t=np.array((np.cos(a),0,np.sin(a)));up=np.array((np.sin(a),0,-np.cos(a)));sd=np.array((0,1,0));c=pts[3]-t*.0035+up*r[3]*.72;Rn=np.stack([t,sd,up],-1).astype(F);n=ell(q,c,(.0078,.0050*(r[3]/.006),.0026),Rn);g=np.minimum(g,n);g=g+F(.0009)*fall(n-F(.0006),.0006)
        d=smin(d,g,.0055)
        s0=np.array((.004,KY[i]*.35,-.0165));s1=np.array((KX[i]-.006,KY[i],-.0125));e=line(q,[s0,lerp(s0,s1,.5)+np.array((0,0,-.0002)),s1]);d=d-F(.0025)*fall(e,.0026)*sstep(.0,.018,ln(q-s0.astype(F)))*sstep(.0,.014,ln(q-s1.astype(F)))   # Strecksehnen
    e=None
    for a,b in zip(th[:-1],th[1:]): pass
    rr=[.0115,.0098,.0090,.0064];g=tube(q,[th[0],th[1],lerp(np.array(th[1]),np.array(th[2]),.5),th[2],th[3]],[rr[0],rr[1]*1.05,.0082,rr[2],rr[3]],.004);d=smin(d,g,.009)
    t=norm(np.array(th[3])-np.array(th[2]));up=norm(np.cross(t,np.cross(V(0,.55,-.83),t)));c=np.array(th[3])-t*.004+up*.0050;Rn=np.stack([t,np.cross(up,t),up],-1).astype(F);n=ell(q,c,(.0088,.0062,.0026),Rn);d=np.minimum(d,n)+F(.0009)*fall(n-F(.0006),.0006)
    w=np.stack([q[:,0]*0,.0014*noise(q,60,5),q[:,0]*0],-1)                                                       # Adern
    for v in([(-.03,.004,-.016),(.005,.010,-.017),(.035,.020,-.016),(.060,.020,-.0155)],[(.018,.0135,-.017),(.040,.002,-.0165),(.066,-.001,-.0155)],[(-.02,-.012,-.016),(.020,-.013,-.016),(.050,-.020,-.015),(.064,-.021,-.0145)],[(.028,.008,-.017),(.045,.010,-.0165),(.072,.020,-.0145)]): d=d-F(.0015)*fall(line(q+w,v),.0017)*sstep(.0,.018,np.minimum(ln(q-V(*v[0])),ln(q-V(*v[-1]))))
    k=np.stack([q[:,0]*2.6,q[:,1],q[:,2]],-1).astype(F);return (d+F(.00035)*fbm(k,170,3,6)+F(.0003)*fbm(q,60,2,7))*F(s*.9)
CG=[(32,80,30),(31,80,30),(32,80,30),(35,82,32)];TG=[(.014,.018,.010),(.044,.039,.024),(.074,.041,.050),(.097,.028,.061)]
CO_=[(14,24,14),(24,34,20),(32,40,24),(36,42,24)];TO=[(.014,.018,.010),(.046,.040,.022),(.078,.050,.034),(.101,.050,.040)]
GRIP=V(.0935,0,.0345)*F(1.08)
STX,STY=.262,-.418                                              # Stab senkrecht
HRr=hand_frame((.93,-.30,.02),(0,0,1),(0,1,0) if 0 else (.3,1,0));WRr=tuple(float(v) for v in V(STX,STY,1.185)-HRr@GRIP)
HLl=hand_frame((.88,.02,-.42),(-.18,-.93,-.30),(-.35,.1,-1))
@sdf('handR','greis','handR',V(*WRr)+V(-.09,-.10,-.09),V(*WRr)+V(.20,.10,.10),.0009)
def _(P): return hand((P-V(*WRr))@HRr,CG,TG)
@sdf('handL','greis','handL',V(*WR)+V(-.09,-.10,-.17),V(*WR)+V(.21,.10,.08),.0009)
def _(P): return hand((P-V(*WR))@HLl,CO_,TO)
@sdf('ring','silver','handL',V(*WR)+V(0,-.08,-.12),V(*WR)+V(.16,.08,.05),.0006)
def _(P):
    q=((P-V(*WR))@HLl)/F(1.08);a=np.radians(24);t=V(np.cos(a),.024,np.sin(a));c=V(.088,.0098,-.0035)+t*.020;u=V(np.sin(a),0,-np.cos(a));e=q-c;x=e@t;rr=ln(e-x[:,None]*t)
    d=np.maximum(np.abs(rr-F(.0093))-F(.0011),np.abs(x)-F(.0024))
    return smin(d,slab(poly(e[:,1],x,coffin(.013,.018,.62,.55,.32)),e@u-F(.0105),.0016,.0008),.001)*F(1.08)
# ---------- Kragen in Sargform ----------
KO,KR,KV,KRad=V(-.172,0,1.735),basis((-1,0,.16)),coffin(.640,.620,.56,.40,.30),.225
klo,khi=(-.30,-.26,1.39),(.09,.26,2.06)
def krag(P): q=(P-KO)@KR;u,y,n=curved(q,KRad);return q,u,y,n,poly(u,y,KV)
@sdf('kragen','schwarzleder','chest',klo,khi,.0023)
def _(P):
    q,u,y,n,d=krag(P);rib=.0045*np.maximum(fall(np.abs(u)-.095-.045*y,.006),fall(np.abs(u)-.20-.10*y,.006));n=n-rib-F(.0016)*fbm(q,18,3,3)
    return smax(slab(d+F(.004),n-F(.003),.0045,.001),F(-1.)*(d+F(.5)),.001)
@sdf('kragenfutter','cloth','chest',klo,khi,.0023)
def _(P):
    q,u,y,n,d=krag(P);a=(u*1.0+y*.62)/.052;b=(u*1.0-y*.62)/.052;s=lambda t:np.abs(t-np.round(t));pf=np.minimum(s(a),s(b));p=F(.0062)*np.sqrt(np.clip(pf*2,0,1))
    return slab(d+F(.017),n+F(.0045)+p*.5,.0025+p*.5,0)*F(.8)+F(.0004)*fbm(P,90,2)
def rand_(d,n,w,off,th): return slab(np.abs(d+F(w))-F(w),n-F(off),th,.002)
@sdf('kragenrand','silver','chest',klo,khi,.0012)
def _(P):
    q,u,y,n,d=krag(P);n2=n;r=rand_(d,n,.0085,0,.0095);r=smin(r,np.sqrt((d+.002)**2+n**2)-F(.0098),.003);r=r+F(.0012)*fall(np.abs(d+F(.0085))-F(.0045),.0009)
    i=slab(np.abs(d+F(.030))-F(.0018),n-F(.0075),.0028,.001)
    c=slab(crown2d(u,y-F(.115),.070),n-F(.0085),.0050,.002);li=slab(lid2d(u,y-F(.085),.21,.36,.0035),n-F(.0080),.0042,.0015);b=slab(np.maximum(np.abs(u)-F(.0045),np.abs(y+F(.165))-F(.075)),n-F(.008),.004,.0015)
    nv=rivets(q,walk(KV,.052,.0085),.0045,KRad,.0100)
    nk=rivets(q,[((a+b)*.026,(a-b)*.026/.62) for a in range(-14,15) for b in range(-14,15) if poly(np.array([(a+b)*.026],F),np.array([(a-b)*.026/.62],F),KV)[0]<-.030],.0032,KRad,-.0068)
    return U(r,i,c,li,b,nv,nk)+F(.0006)*fbm(P,60,3,5)
# ---------- Schulterstuecke: zwei Sargplatten je Seite auf dem Mantel ----------
def epau(k):
    y,z,up,w,h,r=((.238,1.528,.50,.150,.190,.110),(.336,1.440,.10,.128,.130,.095))[k];n=np.array((0,np.cos(up*1.9),np.sin(up*1.9)));return V(-.012,y,z),basis(n,(0,-n[2],n[1])),coffin(w,h,.62,.55 if k else .78,.32),r
def ep(P,k,i): o,R,vs,r=epau(k);return plate((P-o)@R,vs,.0055,r,.011,.010,.0014,.0016,k+7)[i]
elo,ehi=(-.12,.08,1.32),(.10,.40,1.69)
@sdf('schulter','schwarzleder','clav',elo,ehi,.0013)
def _(P): return U(ep(P,0,0),ep(P,1,0))
@sdf('schulterrand','silver','clav',elo,ehi,.0011)
def _(P):
    d=U(ep(P,0,1),ep(P,1,1))
    for k in(0,1):
        o,R,vs,r=epau(k);q=(P-o)@R;u,y,n=curved(q,r);n=n-F(.010)*(1-np.minimum(np.abs(u)/(.075 if k==0 else .064),1));d=U(d,rivets(q,walk(vs,.040,.006),.0036,r,.006),slab(lid2d(u,y,vs[4][0]*1.28,(vs[0][1]*2)*.70,.0016),n-F(.0026),.0030,.001))
        d=U(d,slab(crown2d(u,y-F(.018 if k==0 else .012),.026 if k==0 else .021),n-F(.003),.0045,.0018))
    return d+F(.0004)*fbm(P,70,3)
# ---------- Stoff: Rechnung zwischenspeichern, Lagen stossen an die Lage darunter ----------
def sim(name,fn,ver):
    d=os.path.expanduser('~/un/cache');f=f'{d}/Necro_{name}_{ver}.npy'
    with open(f'{d}/Necro_{name}.lock','w') as l:
        fcntl.flock(l,fcntl.LOCK_EX)
        if os.path.exists(f): return np.load(f)
        X=fn();np.save(f,X);return X
def body(P,o=0.,legs=True,arms=False):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=np.maximum(torso(P,o),.80-P[:,2])
    if legs: d=smin(d,U(cap(q,HIP,KN,.080+o,.072+o),cap(q,KN,AN,.072+o,.055+o)),.05);d=smin(d,cap(q,(-.02,.13,.04),(.17,.15,.03),.05,.04),.03)
    if arms: d=smin(d,cap(q,(0,.12,1.470),(-.025,.255,1.36),.066+o,.075+o),.05)
    return d
def col(f): return baked(f,(-.75,-.65,-.05),(.75,.65,1.75))
def shell(Z,base,o=.008,k=1):
    """Unterlage plus schon gerechnete Lage: groesster Radius je Winkel und Hoehe"""
    from scipy.ndimage import maximum_filter,gaussian_filter
    Zf=upgrid(Z,5).reshape(-1,3);na,nz=240,180;a=((np.arctan2(Zf[:,1],Zf[:,0])/(2*np.pi)+.5)*na).astype(int)%na;z=np.clip((Zf[:,2]/1.7*nz).astype(int),0,nz-1);g=np.zeros((na,nz),F);np.maximum.at(g,(a,z),ln(Zf[:,:2]))
    g=gaussian_filter(maximum_filter(g,(2*k+1,5),mode=('wrap','nearest')),(.8*k,.8),mode=('wrap','nearest'))
    def fn(P):
        t=np.stack([((np.arctan2(P[:,1],P[:,0])/(2*np.pi)+.5)*na)%na-.5,P[:,2]/1.7*nz-.5]);r=map_coordinates(g,t,order=1,mode='grid-wrap').astype(F);return np.minimum(base(P),(ln(P[:,:2])-r-F(o))*F(.7)+np.where(r<.02,F(1),F(0)))
    return fn
def ring(nu,nv,z0,L_,r0,r1,am,fr,seed,ex=lambda a:0*a,a0=-np.pi,a1=np.pi,pw=1.):
    u,t=g2(nu,nv);a=a0+(a1-a0)*u;c=np.stack([np.cos(a)*2,np.sin(a)*2,0*a],-1).astype(F);ax=np.interp(z0,ZT,AT);bx=np.interp(z0,ZT,BT);w=np.sin(a*fr+1.6*noise(c,1.1,seed))
    e=r0+(r1-r0)*t**pw+am*(.25+t)*w+ex(a)*t;return np.stack([(ax+e)*np.cos(a),(bx+e)*np.sin(a),z0-L_*t],-1).astype(F),t
def s_unter():
    X,t=ring(170,58,1.075,1.045,.010,.15,.026,19,3,lambda a:.02*np.cos(a));X[-1]=X[0]
    return drape(X,(t<.03).astype(F),col(lambda P:body(P,.012)),closed=True,seed=3,steps=230)
def s_robe():
    X,t=ring(170,66,1.085,1.09,.024,.27,.034,15,5,lambda a:.16*np.maximum(-np.cos(a),0)**2,np.radians(26),np.radians(334));X[...,2]-=(.10*np.maximum(-np.cos(np.arctan2(X[...,1],X[...,0])),0)**2*t)
    U0=sim('unter',s_unter,VER);return drape(X,(t<.03).astype(F),col(shell(U0,lambda P:body(P,.024),.012)),seed=5,steps=260,wind=(-.8,0,0),floor=.014)
def s_mantel():
    u,t=g2(180,30);a=u*2*np.pi-np.pi;r=.092+.285*t;X=np.stack([-.015+r*np.cos(a)*.92,r*np.sin(a)*1.08,1.560-.03*t+.011*np.sin(a*15+np.sin(a*3))*t],-1).astype(F);X[-1]=X[0]
    return drape(X,(t<.05).astype(F),col(lambda P:body(P,.030,False,True)),closed=True,seed=41,steps=220)
def s_stola():
    M=sim('mantel',s_mantel,VER);R_=sim('robe',s_robe,VER);U0=sim('unter',s_unter,VER);c=col(shell(M,shell(U0,shell(R_,lambda P:body(P,.034,True,True),.010,5),.010,5),.010,2));out=[]
    for s in(1,-1):
        u,t=g2(14,96);a=(u-.5)*2;K=[(0,-.100,.012,1.562),(.05,-.082,.062,1.566),(.10,-.030,.100,1.566),(.15,.040,.100,1.550),(.20,.105,.086,1.510),(.26,.165,.078,1.440),(.32,.215,.080,1.370),(.42,.245,.088,1.24),(.55,.235,.094,1.08),(.70,.265,.092,.90),(1.,.33,.090,.53)]
        c0=np.stack([np.interp(t,[k[0] for k in K],[k[i] for k in K]) for i in(1,2,3)],-1);B=[(0,-.75,.12,-.55),(.05,-.6,.5,-.5),(.10,-.1,.9,-.4),(.15,.25,.95,-.25),(.20,.1,1,-.1),(.26,0,1,0),(1,0,1,0)];wd=norm(np.stack([np.interp(t,[k[0] for k in B],[k[i] for k in B]) for i in(1,2,3)],-1))
        X=c0+wd*(a*(.030+.022*sstep(.12,.9,t)))[...,None]+np.array((.03,0,0))*(t>.2)[...,None]*0;X[...,1]*=s
        out.append(drape(X.astype(F),(t<.12).astype(F),c,seed=50+s,steps=260))
    return np.stack(out)
def s_aermel(s):
    S,E,W_=(SH,EL_,WR) if s>0 else (SR,ER,WRr);S,E,W_=V(*S),V(*E),V(*W_);u,t=g2(76,60);a=u*2*np.pi;P0=S+(E-S)*.12;l1,l2=np.linalg.norm(E-P0),np.linalg.norm(W_-E)*.93;d=t*(l1+l2);k=np.clip(d/l1,0,1)[...,None];m=np.clip((d-l1)/l2,0,1)[...,None]
    c=P0+(E-P0)*k+norm(W_-E)*l2*m;b=sstep(l1-.07,l1+.07,d)[...,None];n=norm(norm(E-S)*(1-b)+norm(W_-E)*b);sd=norm(np.cross(n,np.broadcast_to(V(0,0,1),n.shape)+V(.0,0,0)));up=np.cross(sd,n);r=np.interp(t,[0,.45,1],[.078,.088,.135])+.010*np.sin(a*7+t*3)*(.3+t)
    X=c+(np.cos(a)*r)[...,None]*sd+(np.sin(a)*r)[...,None]*up;X[...,2]-=(r-.056)*np.interp(t,[0,.25],[0,1])+np.maximum(-np.sin(a),0)**1.3*np.interp(t,[0,.4,1],[0,.03,.19]);X=X.astype(F);X[-1]=X[0]
    pin=np.maximum((t<.03),.0).astype(F);pin=np.maximum(pin,sstep(.55,.92,t)*sstep(.55,.95,np.sin(a))*.999).astype(F)
    f=lambda P:U(cap(P,S,E,.058,.052),cap(P,E,W_,.052,.043),torso(P,.030))
    return drape(X,pin,baked(f,(-.40,-.70,.55),(.45,.70,1.65)),closed=True,seed=60+s,steps=240)
VER='5'
def fein(Z,k,seed): return finish(Z,k,seed)
def smp(Z,u,t): nu,nv=Z.shape[:2];return np.stack([map_coordinates(Z[...,i],[u*(nu-1),t*(nv-1)],order=1,mode='nearest') for i in range(3)],-1).astype(F)
def borte(Z,ua,ub,ta,tb,quer='t',step=.0024,off=.0023,ok=None,per=.040,flip=1):
    """Silberborte auf dem fertigen Tuch Z: Kordeln am Rand, Saerge in der Mitte. quer: Richtung der Breite"""
    if quer=='t': ll=smp(Z,np.linspace(ua,ub,200),np.full(200,(ta+tb)/2));lw=smp(Z,np.full(20,(ua+ub)/2),np.linspace(ta,tb,20))
    else: ll=smp(Z,np.full(200,(ua+ub)/2),np.linspace(ta,tb,200));lw=smp(Z,np.linspace(ua,ub,20),np.full(20,(ta+tb)/2))
    L_=ln(np.diff(ll,axis=0)).sum();wd=ln(np.diff(lw,axis=0)).sum();h=step*DETAIL;n,m=max(8,int(L_/h)),max(8,int(wd/(h*.75)));s,c=g2(n,m)
    X=smp(Z,ua+(ub-ua)*s,ta+(tb-ta)*c) if quer=='t' else smp(Z,ua+(ub-ua)*c,ta+(tb-ta)*s);ss,cc=s*L_,(c-.5)*wd;per=L_/max(1,round(L_/per));x=(ss/per-np.floor(ss/per)-.5)*per
    r=np.abs(np.abs(cc)-(wd/2-.0032));kord=.0017*np.sqrt(np.clip(1-(r/.0030)**2,0,1))*(.82+.18*np.sin(ss*1500+cc*900*np.sign(cc)))
    v=poly((cc if quer=='u' else x).astype(F),((-x if quer=='u' else cc)*flip).astype(F),coffin(min(wd*.42,per*.5),min(wd*.60,per*.8),.62,.55,.32));sg=.0016*sstep(.0006,-.0010,v)-.0009*sstep(-.0024,-.0036,v);pk=.0012*np.sqrt(np.clip(1-((np.minimum(np.abs(x-per/2),np.abs(x+per/2)))**2+cc**2)/.0026**2,0,1))
    N=norm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1)));web=.00025*np.sin(ss*2600)*np.sin(cc*2600)
    D=(kord+np.maximum(sg,0)+pk+web+off)[...,None];M=np.ones(X.shape[:2],bool) if ok is None else ok(s,c,ss,cc)
    a=sheet((X+N*D).astype(F),M,.0012);b=sheet((X-N*D).astype(F),M,.0012);return join([a,b])
def loch(ss,cc,seed,w=.55): return noise(np.stack([ss*14,cc*30,ss*0],-1).astype(F),1.,seed)<w
def saum(Z,seed,tief=.05,n=5,ring_=True,th=.0032):
    """Tuch endet auf einer ausgefransten Linie: Gitter wird gestaucht, nicht ausgestanzt"""
    nu,nv=Z.shape[:2];nu=int(nu*1.15);u=np.linspace(0,1,nu);c=(np.stack([np.cos(u*2*np.pi)*3,np.sin(u*2*np.pi)*3,u*0],-1) if ring_ else np.stack([u*4,u*0,u*0],-1)).astype(F);r=np.random.default_rng(seed)
    e=tief*(.5+.5*noise(c,1.2,seed)+.35*noise(c,5,seed+1)).clip(0,1)+.005*np.abs(noise(c,26,seed+2))
    for k in range(n): p=r.uniform(.06,.94);w=r.uniform(.002,.006);e=np.maximum(e,(tief*r.uniform(1.1,1.9))*np.clip(1-np.abs(u-p)/w,0,1)**.7)
    U_,T=np.meshgrid(u,np.linspace(0,1,nv),indexing='ij');return sheet(smp(Z,U_,T*(1-e)[:,None]),None,th)
def s_bahn():
    R_=sim('robe',s_robe,VER);c=col(shell(R_,lambda P:body(P,.034),.010,3));u,t=g2(24,50);a=(u-.5)*2;w=.070+.045*t;y=a*w
    x=-(np.interp(1.07,ZT,AT)+.036)-.16*t+.03*(a*a);return drape(np.stack([x,y,1.075-.74*t],-1).astype(F),(t<.03).astype(F),c,seed=80,steps=240)
@part('unterkleid','nacht','skirtF')
def _(): Z=fein(sim('unter',s_unter,VER),3,3);return saum(Z,8,.045)
@part('unterborte','borte','skirtF')
def _(): return borte(fein(sim('unter',s_unter,VER),3,3),0,1,.915,.940,ok=lambda s,c,a,b:loch(a,b,3),per=.03)
@part('gewand','cloth','skirtB')
def _(): return saum(fein(sim('robe',s_robe,VER),3,5),15,.05,9,False)
@part('gewandborte','borte','skirtB')
def _(): Z=fein(sim('robe',s_robe,VER),3,5);return join([borte(Z,.008,.992,.895,.928,ok=lambda s,c,a,b:loch(a,b,5)),borte(Z,.010,.026,.02,.90,'u',ok=lambda s,c,a,b:loch(a,b,6)),borte(Z,.974,.990,.02,.90,'u',ok=lambda s,c,a,b:loch(a,b,7))])
@part('mantel','nacht','chest')
def _(): Z=fein(sim('mantel',s_mantel,VER),3,4);return saum(Z,18,.06,6)
@part('mantelborte','borte','chest')
def _(): return borte(fein(sim('mantel',s_mantel,VER),3,4),0,1,.80,.90,ok=lambda s,c,a,b:loch(a,b,9,.7))
def fst(i):
    from scipy.ndimage import gaussian_filter
    from_=sim('stola',s_stola,VER)[i];return fein(np.stack([gaussian_filter(from_[...,k],(.8,.8),mode='nearest') for k in range(3)],-1),5,70+i)
@part('stola','leinen','chest')
def _(): return join([saum(fst(i),72+i,.05,3,False,.0036) for i in(0,1)])
@part('bahn','nacht','skirtB')
def _(): return saum(fein(sim('bahn',s_bahn,VER),6,81),82,.06,4,False,.0036)
@part('bahnborte','borte','skirtB')
def _():
    Z=fein(sim('bahn',s_bahn,VER),6,81);nu,nv=Z.shape[:2];o=[borte(Z,.02,.12,.0,.90,'u'),borte(Z,.88,.98,.0,.90,'u'),borte(Z,.13,.87,.86,.90)]
    return join(o+stick(Z,.5,.61,.18,.74,.036))
def stick(Z,uc,tc,w,L_,k,lid=True):
    """Krone unter Sargdeckel, mit Silberfaden gestickt. w, L_: wahre Breite und Laenge des Tuchs"""
    hu,ht=k*1.75/w,k*3.3/L_;h=max(.0007,k*.026)*DETAIL;u,t=g2(int(k*3.5/h),int(k*6.6/h));U0,T0=uc+hu*(2*u-1),tc+ht*(2*t-1);X=smp(Z,U0,T0);N=norm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1)));x=((U0-uc)*w).astype(F);y=(-(T0-tc)*L_).astype(F)
    d=crown2d(x,y-F(k*.1),k);d=np.minimum(d,lid2d(x,y,k*3.27,k*6.2,k*.088)) if lid else d;D=.0035*sstep(.0012,-.0012,d)+.0004*np.sin(x*2400+y*900)*(d<0);m=d<.0010+k*.016;return [sheet((X+N*D[...,None]*q).astype(F),m,.0012) for q in(1,-1)]
@part('stolaborte','borte','chest')
def _():
    o=[]
    for i in(0,1): Z=fst(i);o+=[borte(Z,.02,.17,.02,.955,'u',.0019),borte(Z,.83,.98,.02,.955,'u',.0019),borte(Z,.18,.82,.905,.945,'t',.0016)]+[e for tc in((.335,.555,.69,.862) if i==0 else (.335,.51,.71,.862)) for e in stick(Z,.5,tc,.092,1.25,.0135)]
    return join(o)
for sd,s in(('L',1),('R',-1)):
    part('aermel'+sd,'cloth','fore'+sd)(lambda s=s,sd=sd:(lambda Z:saum(Z,30+s,.05,4))(fein(sim('aermel'+sd,lambda:s_aermel(s),VER),3,60+s)))
    part('aermelborte'+sd,'borte','fore'+sd)(lambda s=s,sd=sd:borte(fein(sim('aermel'+sd,lambda:s_aermel(s),VER),3,60+s),0,1,.865,.925,ok=lambda a,c,b,e:loch(b,e,12+s,.7)))
    def f(P,e=EL_ if s>0 else ER,w=WR if s>0 else WRr):
        e,w=V(*e),V(*w);n=norm(w-e);z=(P-e)@n;L_=np.linalg.norm(w-e);r=ln(P-e-z[:,None]*n);f_=np.interp(z,[0,L_*.6,L_*.93],[.044,.036,.0295]).astype(F)
        d=np.abs(r-f_-F(.0022)*np.sin(z*230+3*noise(P,16,3))*sstep(L_*.2,L_*.5,z)-F(.002)*noise(P,30))-F(.0022);d=np.maximum(d,np.abs(z-L_*.47)-L_*.47);return smin(d,np.sqrt((r-F(.031))**2+(z-F(L_*.935))**2)-F(.0045),.003)*F(.8)
    e,w=V(*(EL_ if s>0 else ER)),V(*(WR if s>0 else WRr));fig.sdf('innenaermel'+sd,'nacht','fore'+sd,np.minimum(e,w)-.05,np.maximum(e,w)+.05,.0019)(f)
# ---------- Oberkleid, Halstuch, Guertel ----------
@sdf('oberkleid','cloth','chest',(-.24,-.27,1.03),(.24,.27,1.56),.0022)
def _(P):
    a=np.arctan2(P[:,1],P[:,0]);f=np.sin(a*24+2.2*noise(P,9,3))*F(.0055)*sstep(1.36,1.13,P[:,2]);d=torso(P,.013)-f;return np.maximum(np.maximum(d,-(d+F(.016))),P[:,2]-1.54)*F(.8)+F(.001)*fbm(P,40,3)
@sdf('halstuch','nacht','chest',(-.14,-.13,1.46),(.14,.13,1.62),.0011)
def _(P):
    x,y,z=P.T;a=np.arctan2(y,x+.012);c=x+.012-.10*np.maximum(z-1.50,0);r=np.sqrt(c**2+(y*1.03)**2);R=.079+.10*np.maximum(1.545-z,0);top=1.578+.012*np.cos(a)*-1;d=np.maximum(np.maximum(np.abs(r-R-.0014*np.sin(z*420+2*noise(P,20)))-F(.0032),z-top),1.47-z);return np.maximum(smin(d,np.sqrt((r-R)**2+(z-top)**2)-F(.0050),.002),0.0035-np.where(x>0,np.abs(y),1)-.0)+F(.0006)*fbm(P,70,3)
GZ=1.082
def gz(P): return P[:,2]-F(GZ)-F(.05)*P[:,0]
@sdf('guertel','schwarzleder','hips',(-.22,-.25,1.02),(.24,.25,1.15),.0013)
def _(P):
    z=gz(P);d=torso(P,.044);return np.maximum(np.abs(z)-F(.029),np.abs(d)-F(.0045))-F(.0015)+F(.0016)*(np.abs(np.abs(z)-F(.0215))<.0012)*(np.sin(np.arctan2(P[:,1],P[:,0])*150)>-.3)+F(.0010)*fbm(P,50,3)
def gp(a,o=.052): a=np.radians(a);z=GZ;r=np.interp(z,ZT,AT)+o,np.interp(z,ZT,BT)+o;p=V(r[0]*np.cos(a),r[1]*np.sin(a),z);p[2]+=.05*p[0];return p,norm(V(np.cos(a)/r[0],np.sin(a)/r[1],0))
BK,_n=gp(0,.050);RB=basis((1,0,0))
@sdf('guertelsilber','silver','hips',(-.23,-.26,1.0),(.25,.26,1.17),.0010)
def _(P):
    q=(P-BK)@RB;a,b=plate(q,coffin(.100,.132,.6,.5,.3),.006,.16,.010,.004,.0008,.0008);u,y,n=curved(q,.16);d=U(a,b,slab(crown2d(u,y-F(.004),.027),n-F(.006),.005,.002))
    for k in(38,62,92,125,155,180,-38,-62,-92,-125,-155):
        p,m=gp(k,.050);r=(P-p)@basis(m);d=np.minimum(d,slab(poly(r[:,0],r[:,1],coffin(.024,.036,.62,.55,.32)),r[:,2],.0030,.0012));d=np.minimum(d,ell(r,(0,.003,.003),(.004,.004,.003)))
    return d+F(.0004)*fbm(P,80,2)
# ---------- Buch in Sargform (links), Schluessel (rechts), Ketten, Siegel ----------
BP,BN=V(.207,.264,.665),basis((.62,.78,.06),(.02,.03,1));BVS=coffin(.150,.225,.62,.55,.30);blo,bhi=BP-.15,BP+.15
def bu(P): q=(P-BP)@BN;return q,poly(q[:,0],q[:,1],BVS)
@sdf('buch','schwarzleder','hips',blo,bhi,.0011)
def _(P):
    q,d=bu(P);x,y,z=q.T;c=np.maximum(np.abs(np.abs(z)-F(.0215))-F(.0032),d);sp=np.maximum(np.maximum(np.abs(z)-F(.0245),d),-(d+F(.0065)));sp=np.where(x<-.02,sp,1);sp=sp-.0025*fall(np.abs(np.abs(y+.02)-.035),.004)*(x<-.04);return U(c,sp)-F(.001)+F(.0008)*fbm(P,70,3)
@sdf('buchseiten','parch','hips',blo,bhi,.0009)
def _(P): q,d=bu(P);return np.maximum(np.maximum(d+F(.0085)+F(.0007)*np.sin(q[:,2]*2600)+F(.0008)*noise(np.stack([q[:,0]*0,q[:,1]*0,q[:,2]*500],-1).astype(F),1.),np.abs(q[:,2])-F(.0195)),-q[:,0]-F(.066))
@sdf('buchbeschlag','silver','hips',blo,bhi,.0009)
def _(P):
    q,d=bu(P);x,y,z=q.T;n=np.abs(z)-F(.0250);rim=np.maximum(slab(np.abs(d+F(.005))-F(.006),n,.0022,.0008),-(np.minimum(np.abs(y-.045),np.abs(y+.075))-F(.018)) if 0 else -9);i=slab(lid2d(x,y,.104,.166,.0018),n,.0022,.0008);cr=slab(crown2d(x,y-F(.012),.027),n,.0036,.0012)
    cl=U(*[np.maximum(np.maximum(np.abs(y-yy)-F(.0075),np.abs(z)-F(.0285)),np.maximum(d-F(.0045),-(d+F(.014)))) for yy in(.035,-.055)]);cl=np.where(x>0,cl,1);o=torus(np.stack([x,z,y-F(.121)],-1)[:,[0,2,1]],.0085,.0022);return U(rim,i,cr,cl,o)+F(.0004)*fbm(P,80,2)
SP,SN=gp(-48,.060);SP=SP+V(0,0,-.125);SRr=basis(SN)
def key(q,l,k):
    x,y,z=q.T;d=np.maximum(np.abs(np.sqrt((x/1.15)**2+(y+.012)**2)-F(.0105))-F(.0024),np.abs(z)-F(.0022));d=np.minimum(d,cyl(q,(0,-.022,0),(0,-l,0),.0030,.0006));d=np.minimum(d,U(*[cyl(q,(0,-yy,0),(0,-yy-.003,0),.0046,.001) for yy in(.024,.031,l-.03)]))
    b=np.maximum(np.maximum(-x,x-F(.018)),np.maximum(np.abs(y+F(l-.012))-F(.009),np.abs(z)-F(.0018)));b=np.maximum(b,-(np.maximum(np.abs(x-F(.011))-F(.0022),np.abs(y+F(l-.012+.004*(k%3-1)))-F(.0045))));return U(d,b,np.maximum(np.abs(crown2d(x,y-.004,.008)),np.abs(z)-.0016) if k==2 else b)
@part('schluessel','silver','hips')
def _():
    o=[mesh(lambda q:torus(q,.034,.0028)+F(.0004)*fbm(q,80,2),(-.04,-.04,-.004),(.04,.04,.004),.0008*DETAIL)];o=[place(o[0],SP,SRr)]
    for k,(a,l) in enumerate(((-34,.085),(-16,.112),(2,.098),(17,.125),(33,.078))):
        m=mesh(lambda q:key(q,l,k),(-.02,-l-.004,-.006),(.022,.006,.006),.0008*DETAIL);p=V(.034*np.sin(np.radians(a)),-.034*np.cos(np.radians(a))+.004,.004*(k%2)+.003);o.append(place(m,SP+SRr@p,SRr@rot(0,(k%2)*24-12,a*.55)))
    return join(o)
@part('ketten','silver','hips')
def _():
    c=[];a,_=gp(46,.056);b,_=gp(74,.056);t=BP+BN@V(0,.129,0)
    c+=[chain(sag(a-V(0,0,.024),t,.012),.017,.0024,1),chain(sag(b-V(0,0,.024),t,.012),.017,.0024,2)]
    a,_=gp(-48,.058);c.append(chain(sag(a-V(0,0,.024),SP+V(0,0,.036),0),.017,.0024,3))
    a,_=gp(-22,.056);b,_=gp(-88,.060);c.append(chain(sag(a-V(0,0,.024),b-V(0,0,.024),.085),.017,.0024,4));return join(c)
def auf_stola(i,u,t):
    Z=sim('stola',s_stola,VER)[i];nu,nv=Z.shape[:2];N=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));p=smp(Z,np.array([u]),np.array([t]))[0];n=smp(N,np.array([u]),np.array([t]))[0];n=n if n[0]>0 else -n;n=norm(n*V(1,1,.3)+V(.3,0,0));return p,n
SG=[(0,.50,.49,.024,1),(1,.50,.60,.027,2),(0,.48,.76,.026,3),(1,.52,.82,.023,4),(1,.46,.42,.020,5)]
@part('siegel','seal','chest')
def _(): 
    o=[]
    for i,u,t,r,s in SG: p,n=auf_stola(i,u,t);o.append(place(mesh(lambda q:seal(q,r,s),(-.04,-.04,-.008),(.04,.04,.012),.0007*DETAIL),p+n*.0085,basis(n)@rot(0,0,s*23)))
    return join(o)
@part('pergament','parch','chest')
def _():
    o=[]
    for i,u,t,r,s in SG:
        p,n=auf_stola(i,u,t)
        for k in((0,1) if s!=5 else (0,)): o.append(place(strip_paper(.024,.11+.035*((s+k)%3),s+k*3,90),p+n*(.0035+.002*k)-V(0,0,.010),basis(n*V(1,1,0)+V(0,0,.05),(0,.13*(1 if k else -1),1))))
    return join(o)
# Amtskette auf dem Mantel
def _amt():
    M=sim('mantel',s_mantel,VER);f=shell(M,lambda P:body(P,.030,False,True),.006);a=np.linspace(-1,1,61);y=.150*np.sin(a*np.pi/2);z=1.545-.215*np.cos(a*np.pi/2)**1.0;P=np.stack([y*0+.01,y,z],-1).astype(F);D=np.tile(V(1,0,0),(61,1));Q=shoot(f,P,D,.4,120);Q[:,0]=np.maximum(Q[:,0],.03);return Q+V(.006,0,0)
@part('amtskette','silver','chest')
def _():
    Q=_amt();o=[chain(Q,.020,.0030,9)];c=Q[30]+V(.012,0,-.050);R=basis((1,0,.12));vs=coffin(.072,.105,.62,.52,.30)
    def f(q): a,b=plate(q,vs,.006,.10,.008,.004,.0006,.0006);u,y,n=curved(q,.10);return U(a,b,slab(crown2d(u,y-.004,.021),n-F(.005),.005,.0018),torus((q-V(0,.058,0))[:,[1,0,2]],.007,.002))+F(.0004)*fbm(q,80,2)
    o.append(place(mesh(f,(-.045,-.06,-.03),(.045,.072,.016),.0008*DETAIL),c,R));return join(o)
# ---------- Stab mit Kerzenkranz ----------
SO=V(STX,STY,0);KZ=1.945;KRR=.115;tlo,thi=SO+V(-.17,-.17,0),SO+V(.17,.17,2.2)
@sdf('stab','wood','itemR',SO+V(-.05,-.05,.03),SO+V(.05,.05,1.86),.0014)
def _(P):
    q=P-SO;z=q[:,2];a=np.arctan2(q[:,1],q[:,0]);r=ln(q[:,:2]);R=.0148+.0012*noise(np.stack([z*0,z*0,z*9],-1).astype(F),1.)+.0014*np.sin(a*3+z*16);return np.maximum(r-R,np.abs(z-.94)-F(.90))*F(.85)+F(.0011)*fbm(np.stack([a*2,a*0,z*2.2],-1).astype(F),5,4,3)
@sdf('stabgriff','leather','itemR',SO+V(-.03,-.03,1.08),SO+V(.03,.03,1.31),.0010)
def _(P): q=P-SO;z=q[:,2];a=np.arctan2(q[:,1],q[:,0]);s=(z*70+a/(2*np.pi));return np.maximum(ln(q[:,:2])-F(.0172)+F(.0016)*np.abs((s-np.round(s))*2)**3,np.abs(z-1.193)-F(.102))*F(.8)
def ferr(q,z,h,r): e=q-V(0,0,z);d=np.maximum(ln(e[:,:2])-F(r),np.abs(e[:,2])-F(h));return U(d,torus(e-V(0,0,h),r,.0032),torus(e+V(0,0,h),r,.0032))
CK=[(KRR*np.cos(t),KRR*np.sin(t),KZ+.012,r,h) for t,r,h in zip(np.radians(np.arange(0,360,45)+10),(.0135,.0150,.0125,.0145,.0130,.0155,.0125,.0140),(.062,.095,.045,.080,.055,.102,.070,.036))]+[(0,0,KZ+.010,.020,.118)]
CK=[(float(SO[0]+a),float(SO[1]+b),c,r,h) for a,b,c,r,h in CK]
@sdf('stabsilber','silver','itemR',SO+V(-.16,-.16,0),SO+V(.16,.16,2.0),.0011)
def _(P):
    q=P-SO;x,y,z=q.T;r=ln(q[:,:2]);a=np.arctan2(y,x);d=U(ferr(q,1.075,.010,.0185),ferr(q,1.312,.010,.0185),ferr(q,.10,.055,.0178),ferr(q,.62,.012,.0180),ferr(q,1.60,.022,.0190),np.maximum(r-np.interp(z,[0,.05],[.003,.017]),np.abs(z-.026)-F(.026)))
    n=16;b=(a/(2*np.pi)*n);b=(b-np.round(b))*2*np.pi/n*KRR
    rg=slab(np.maximum(np.abs(z-F(KZ))-F(.0135),-9),r-F(KRR),.0040,.001);rg=U(rg,np.sqrt((r-F(KRR+.002))**2+(np.abs(z-F(KZ))-F(.0145))**2)-F(.0038),slab(poly(b,z-F(KZ),coffin(.017,.020,.62,.55,.32)),r-F(KRR+.004),.0024,.0008))
    n=4;t=np.radians(32);b4=a-t;b4=(b4-np.round(b4/(np.pi/2))*np.pi/2);w=b4*r;p=np.stack([r,w,z],-1).astype(F)   # vier geschwungene Arme
    ar=tube(p,[(.014,0,1.700),(.040,0,1.735),(.062,0,1.800),(.090,0,1.850),(.112,0,1.895),(.113,0,KZ-.01)],[.0062,.0064,.0056,.0056,.0060,.0050],.004);ar=smin(ar,ell(p,(.062,0,1.800),(.010,.010,.010)),.004);ar=smin(ar,tube(p,[(.062,0,1.800),(.088,0,1.795),(.096,0,1.815),(.086,0,1.826)],[.0045,.0036,.0030,.0036]),.004)
    sp=tube(p,[(.012,0,KZ-.004),(KRR,0,KZ-.004)],.0042);te=U(np.maximum(r-np.interp(z,[1.60,1.70,1.76,1.86,1.93,1.955],[.0185,.0215,.0125,.0125,.030,.036]),np.abs(z-1.778)-F(.177)),torus(q-V(0,0,1.700),.0225,.0045),torus(q-V(0,0,1.955),.036,.003),torus(q-V(0,0,1.80),.0135,.004))
    tl=U(*[np.maximum(np.sqrt((x-c[0]+SO[0])**2+(y-c[1]+SO[1])**2)-F(.0215+.25*0),np.abs(z-c[2]+.002)-F(.0022)) for c in CK[:8]])
    cr=np.maximum(crown2d(b4*F(KRR),z-F(KZ+.032),.024),np.abs(r-F(KRR+.006))-F(.0030));cr=np.where(np.abs(b4)<.35,cr,1)
    lid=slab(poly(y,z-1.775,coffin(.066,.110,.62,.52,.30)),np.abs(x)-F(.0165),.0030,.001);lk=slab(crown2d(y,z-1.780,.018),np.abs(x)-F(.0205),.0028,.001);lr=slab(lid2d(y,z-1.775,.060,.103,.0022),np.abs(x)-F(.020),.0026,.0008)
    return U(d,rg,ar,sp,te,tl,cr,lid,lk,lr)+F(.0005)*fbm(P,70,3)
@sdf('kerzen','wax','itemR',SO+V(-.16,-.16,1.72),SO+V(.16,.16,2.09),.0012)
def _(P):
    d=candles(P,CK,3);q=P-SO;r=np.random.default_rng(8);e=None
    for i,c in enumerate(CK[:8]):
        t=np.arctan2(c[1]-SO[1],c[0]-SO[0])
        for k in range(4):
            a=t+(k-1.5)*.13+r.uniform(-.03,.03);l=r.uniform(.03,.115)*(1 if k in(1,2) else .55);R=KRR+.0075;p=lambda z,g=0:(( R+g)*np.cos(a),(R+g)*np.sin(a),z);b=tube(q,[((R-.02)*np.cos(a),(R-.02)*np.sin(a),KZ+.015),p(KZ+.013),p(KZ-.012,.001),p(KZ-.012-l*.6),p(KZ-.012-l)],[.0060,.0062,.0042,.0030,.0046]);e=b if e is None else smin(e,b,.006)
    for k in range(6): a=k*1.05+.3;l=.03+.05*r.random();b=tube(q,[(.030*np.cos(a),.030*np.sin(a),1.963),(.040*np.cos(a),.040*np.sin(a),1.955),(.034*np.cos(a),.034*np.sin(a),1.930),(.024*np.cos(a),.024*np.sin(a),1.930-l)],[.007,.006,.004,.0045]);e=smin(e,b,.006)
    return smin(d,e,.006)+F(.0004)*fbm(P,60,2)
@sdf('docht','under','itemR',SO+V(-.14,-.14,1.95),SO+V(.14,.14,2.10),.0006)
def _(P): return wicks(P,CK)
@sdf('flamme','flame','itemR',SO+V(-.14,-.14,1.95),SO+V(.14,.14,2.16),.0008)
def _(P): return flames(P,CK)
@part('stabketten','silver','itemR')
def _():
    o=[];a=np.radians(np.array((32,122,212,302))+45);p=lambda t,z:SO+V(KRR*np.cos(t),KRR*np.sin(t),z)
    for i in range(4): o.append(chain(sag(p(np.radians(32+90*i),KZ-.020),p(np.radians(122+90*i),KZ-.020),.055),.013,.0018,i))
    o.append(chain(sag(p(np.radians(32),1.90),p(np.radians(32),1.66),0),.013,.0018,8));return join(o)
@part('stabsiegel','seal','itemR')
def _(): t=np.radians(32);n=V(np.cos(t),np.sin(t),0);return place(mesh(lambda q:seal(q,.024,3),(-.04,-.04,-.008),(.04,.04,.012),.0007*DETAIL),SO+n*(KRR+.004)+V(0,0,1.645),basis(n))
@part('stabpergament','parch','itemR')
def _(): t=np.radians(32);n=V(np.cos(t),np.sin(t),0);return join([place(strip_paper(.024,.16+.03*k,4+k,90),SO+n*(KRR+.0005-.002*k)+V(0,0,1.645),basis(n,(0,.12*(1 if k else -1),1))) for k in(0,1)])
# ---------- Schuhe ----------
@sdf('schuh','schwarzleder','footL',(-.13,.04,-.005),(.26,.26,.17),.0016)
def _(P): return boot(P,(.005,.13),1.02)
def parts(only=None):
    r=fig.build(only=only);out=[]
    for n,m,b,g in r:
        out.append((n,m,b,g))
        if b=='clav': out[-1]=(n,m,'clavL',g);out.append((n+'_R',m,'clavR',mirror(g)))
        if b=='footL': out.append((n+'_R',m,'footR',mirror(g)))
    return out
CLOSE={'gesicht':dict(target=(.09,0,1.735),span=.36,az=-30,el=4),'gesichtv':dict(target=(.09,0,1.735),span=.36,az=0,el=2),'profil':dict(target=(.05,0,1.72),span=.40,az=-90,el=2),'buest':dict(target=(.0,0,1.66),span=.80,az=-25,el=6),'handr':dict(target=(STX-.03,STY,1.18),span=.30,az=-55,el=12),'handl':dict(target=(.20,.36,1.04),span=.32,az=20,el=22),'kranz':dict(target=(STX,STY,1.90),span=.55,az=-20,el=10),'guert':dict(target=(.1,0,1.0),span=.80,az=-10,el=6),'saum':dict(target=(0,0,.35),span=.95,az=-30,el=14)}
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.0)),'spine':('hips',(0,0,1.10)),'chest':('spine',(0,0,1.26)),'neck':('chest',(-.02,0,1.49)),'head':('neck',(.01,0,1.63)),'jaw':('head',(.05,0,1.70)),
 'skirtF':('hips',(.13,0,1.05)),'skirtB':('hips',(-.13,0,1.05)),
 'armL':('chest',SH),'foreL':('armL',EL_),'handL':('foreL',WR),'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',WRr),'itemR':('handR',(STX,STY,1.185)),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',(HIP[0],-HIP[1],HIP[2])),'shinR':('thighR',(KN[0],-KN[1],KN[2])),'footR':('shinR',(AN[0],-AN[1],AN[2]))}
