"""UN_RibArcher, Rippenschuetze: hageres Skelett unter dem Leichentuch, schwere Armbrust mit Bogen aus zwei Rippen, Bolzenkoecher in Sargform."""
from untot import *
import hashlib
H=1.9
fig=Fig('RibArcher');part=fig.part;GROB=1.38   # GROB haelt die Figur bei DETAIL=1 im Rahmen von 3 bis 8 Mio. Dreiecken
def sdf(n,m,b,lo,hi,h): return fig.sdf(n,m,b,lo,hi,h*GROB)
# ---------- Masse ----------
HO=(.040,0,1.728)
SL,SR=(0,.183,1.462),(0,-.183,1.462)
HIP,KN,AN=(0,.088,.965),(.035,.128,.515),(-.015,.158,.095)
ZT=[.66,.80,.95,1.06,1.12,1.24,1.36,1.45,1.52,1.57]
AT=[.178,.165,.140,.114,.098,.116,.138,.130,.092,.068];BT=[.205,.190,.168,.140,.126,.148,.178,.176,.112,.074]
torso=profil(ZT,AT,BT)
# Armbrust: lokal x vorwaerts, y links, z oben; Ursprung ueber dem Griff
S0=V(.158,-.150,1.165);D_=norm((.905,.405,-.075));L_=norm(np.cross((0,0,1),D_));U3=norm(np.cross(D_,L_));CB=np.stack([D_,L_,U3],-1).astype(F)
def cb(P): return (P-S0)@CB
def cw(x,y,z): return S0+CB@V(x,y,z)
def ik(s,w,l1,l2,pole):
    s,w=V(*s),V(*w);d=w-s;L=min(float(np.linalg.norm(d)),l1+l2-.002);n=norm(d);a=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-a*a,0));p=V(*pole);p=norm(p-n*(p@n));return tuple(float(v) for v in s+n*a+p*h)
HS=1.10
HL=hand_frame(-L_,D_,U3);WL=cw(.185,0,-.003)-HL@V(.078,0,.026)*HS
GY=norm(U3+.20*D_);GC=cw(.0,0,-.028)-GY*.050;HR=hand_frame(D_*.93+L_*.25,GY,L_);WR=GC-HR@V(.078,0,.026)*HS
EL=ik(SL,WL,.285,.250,(-.15,1,-.35));ER=ik(SR,WR,.285,.245,(-.75,-1,-.15))
def sweep(pts,r,step=.002,k=14,twist=0,strands=3,amp=.16):
    """Schnur entlang einer Linie, wahlweise gedreht"""
    p=resample(pts,step*DETAIL);n=len(p);r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r));t=norm(np.gradient(p,axis=0));a=norm(np.cross(t,(.13,.27,.95)));b=np.cross(t,a)
    th=np.linspace(0,2*np.pi,k,endpoint=False);s=np.arange(n)*step*DETAIL;R=r[:,None]*(1+amp*np.abs(np.cos(strands/2*(th[None]-s[:,None]*twist))) if twist else 1+0*th[None])
    X=p[:,None]+a[:,None]*(R*np.cos(th))[...,None]+b[:,None]*(R*np.sin(th))[...,None];v=np.concatenate([X.reshape(-1,3),p[:1],p[-1:]]).astype(F)
    i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing='ij');A=i*k+j;B=i*k+(j+1)%k;C=B+k;E=A+k;f=np.concatenate([np.stack([A,B,C],-1).reshape(-1,3),np.stack([A,C,E],-1).reshape(-1,3)]);jj=np.arange(k);f=np.concatenate([f,np.stack([(jj+1)%k,jj,jj*0+n*k],-1),np.stack([(n-1)*k+jj,(n-1)*k+(jj+1)%k,jj*0+n*k+1],-1)])
    return v,f.astype(np.int32)

# ---------- Kopf ----------
@sdf('schaedel','bone','head',(-.10,-.095,1.59),(.16,.095,1.86),.00080)
def _(P): return skull(HO,.0095,rot(0,7,0))(P)
@sdf('hals','bonedark','head',(-.12,-.07,1.43),(.07,.07,1.72),.0014)
def _(P): return U(*[vertebra(P,(-.028+.014*np.sin(k*.8),0,1.465+k*.030),rot(0,6-k*3,0),.86) for k in range(7)])
# Gesichtsoeffnung des Tuchs: Sargform aus einem Silberreif
FO=[(0,1.856),(.050,1.852),(.090,1.772),(.056,1.604)]
def fx(z): return .166-.15*(1.86-z)
def edge(a):   # Bogenlaenge auf der Saumlinie -> Punkt
    p=FO+[(.010,1.535)];s=np.r_[0,np.cumsum([np.hypot(p[i+1][0]-p[i][0],p[i+1][1]-p[i][1]) for i in range(len(p)-1)])];b=np.abs(a);y=np.interp(b,s,[q[0] for q in p]);z=np.interp(b,s,[q[1] for q in p]);return np.stack([fx(z)-.012*np.maximum((1.6-z)/.065,0),np.sign(a)*y,z],-1).astype(F),s[-1]
def head_col(P,o=.015):   # Schaedel oben, darunter Saeule bis zum Hals, damit das Tuch nie darunter gedrueckt wird
    c=V(HO[0]-.010,0,1.752);z=P[:,2];k=np.interp(z,[1.60,c[2]],[.74,1.]).astype(F);q=np.stack([(P[:,0]-c[0])/k,P[:,1]/k,np.maximum(z-c[2],0)],-1);d=ell(q,(0,0,0),(.094+o,.074+o,.086+o))*k
    d=smin(d,cap(np.stack([P[:,0],P[:,1],np.maximum(z,1.79)],-1),(.128,0,1.800),(.02,0,1.812),.030+o,.030+o),.04);return np.maximum(d,F(1.60)-z)
@sdf('reif','silver','head',(.08,-.11,1.50),(.20,.11,1.89),.0009)
def _(P):
    x,y,z=P.T;d=poly(y,z,[(-a,b) for a,b in FO[::-1]]+FO[1:]+[(.0,1.560)]);n=(x-fx(z).astype(F));r=slab(np.abs(d-F(.001))-F(.0052),n,.0060,.0022);r=np.maximum(r,F(1.606)-z)
    r=np.maximum(r,-(np.maximum(np.abs(d-F(.001))-F(.0010),F(.0045)-np.abs(n))))
    pts=[];[pts.extend([tuple(lerp(np.array(a),np.array(b),t)) for t in(.2,.5,.8)]) for a,b in zip(FO[1:-1],FO[2:])];k=np.stack([np.abs(y),z,n-F(.006)],-1)
    c=slab(poly(y,z-F(1.848),coffin(.034,.046,.62,.55,.34)),n-F(.004),.0065,.0022);c=np.maximum(c,-slab(np.abs(poly(y,z-F(1.848),coffin(.025,.036,.62,.55,.34)))-F(.0008),n-F(.0105),.0012))
    en=poly(np.abs(y)-F(.0575),z-F(1.606),coffin(.022,.036,.62,.55,.32));en=np.minimum(slab(en,n-F(.002),.0060,.002),slab(np.abs(en+F(.004))-F(.0008),n-F(.008),.0012))
    return U(r,c,en,*[ell(k,(a,b,0),(.0036,.0036,.0030)) for a,b in pts])+F(.0005)*fbm(P,70,3,2)

# ---------- Tuch ueber Kopf und Schulter, echt gerechnet ----------
def arm_col(q,o=.05): return U(cap(q,(0,.10,1.470),SL,.050+o*.4,.040+o*.4),cap(q,SL,EL,.036+o*.35,.030+o*.35))
def body2(P,o=.020,legs=False):
    d=np.minimum(np.maximum(torso(P,o),.70-P[:,2]),cap(P,(-.055,0,1.50),(-.045,0,1.640),.068,.056));d=smin(d,arm_col(P),.05);r=P*V(1,-1,1);d=smin(d,U(cap(r,(0,.10,1.470),SL,.070,.058),cap(r,SL,(ER[0],-ER[1],ER[2]),.052,.045)),.05);return d
QO,QR=V(-.232,-.030,1.235),basis((-1,0,.05),(0,-.24,1));QV=coffin(.215,.470,.64,.52,.30)
def qp(P): return (P-QO)@QR
def quiver_block(P): q=qp(P);return np.maximum(np.maximum(poly(q[:,0],q[:,1]-F(.05),coffin(.25,.62,.9,.6,.3)),-q[:,2]-F(.052)),q[:,2]-F(.4))
def drape2(R,X0,pins,cols,steps=420,iters=12,damp=.975,fric=.30,bend=.12,seed=0,wind=(0,0,0)):
    """Wie drape, aber mit eigener Ruheform R, wandernden Nadeln [(Maske, Ziel, ab, bis)] und Koerpern [(SDF, ab Schritt)]"""
    nu,nv=R.shape[:2];x=R.reshape(-1,3);p=X0.reshape(-1,3).astype(F).copy();q=p.copy();W=np.ones((nu*nv,1),F);C=[];S=p.copy()
    I_=np.arange(nu*nv).reshape(nu,nv)
    def add(du,dv,k):
        a=I_[:nu-du,max(0,-dv):nv-max(0,dv)];b=I_[du:,max(0,dv):nv+min(0,dv)] if dv>=0 else I_[du:,:nv+dv];i,j=np.unravel_index(a.ravel(),(nu,nv));c=((i//max(du,1))%2 if du else (j//dv)%2)
        for z in(0,1): I=a.ravel()[c==z];J=b.ravel()[c==z];C.append((I,J,ln(x[J]-x[I])[:,None],F(k)))
    add(1,0,1);add(0,1,1);add(1,1,.30);add(1,-1,.30);add(2,0,bend);add(0,2,bend)
    dt=1/60.;g=V(0,0,-9.81)*dt*dt*.35;wd=V(*wind)*dt*dt*.35;last=1e9
    for st in range(steps):
        W[:]=1
        for m,T,a,b in pins:
            if st>=a: W[m]=0
        v=(p-q)*F(damp);l=ln(v)[:,None];v*=np.minimum(1,.016/(l+1e-9));q=p.copy();p=p+(v+g+wd*(1+.6*noise(p,4.,seed)[:,None]))*W
        for m,T,a,b in pins:
            if st==a: S[m]=p[m]
            if st>=a: p[m]=lerp(S[m],T,sstep(0,1,np.clip((st-a)/max(b-a,1),0,1)))
        for it in range(iters):
            for I,J,L,k in C:
                d=p[J]-p[I];l=ln(d)[:,None]+F(1e-9);wi,wj=W[I],W[J];s=wi+wj;c=np.where(s>0,k*(l-L)/(l*np.maximum(s,F(1e-6))),0)*d;p[I]+=c*wi;p[J]-=c*wj
            if it%3==2:
                for col,a,mx in cols:
                    if st<a: continue
                    e=col(p);m=np.nonzero((e<0)&(W[:,0]>0))[0]
                    if len(m): n=grad(col,p[m],.006);p[m]-=n*np.maximum(e[m],-mx)[:,None];t=p[m]-q[m];p[m]-=(t-n*(t*n).sum(-1,keepdims=True))*F(fric)
    return p.reshape(nu,nv,3)
HW,HB=.52,.78
def raff(aa):   # Falten an der Fibel, Ziehharmonika
    k=(np.abs(aa)-.350)/.120;return np.stack([fx(1.535)-.012+.013*np.sin(k*np.pi*7)-.010*k,np.sign(aa)*(.012+.030*k),1.536-.012*k],-1).astype(F)
def _hood():
    nu,nv=125,94;a,b=np.meshgrid(np.linspace(-HW,HW,nu),np.linspace(0,HB,nv),indexing='ij');R=np.stack([-b,a,a*0],-1).astype(F)
    X0=np.stack([.166-b,a,1.905-.03*np.abs(a)+.010*noise(np.stack([a*9,b*5,a*0],-1).astype(F),1.,3)],-1).astype(F)
    lo,hi=(-.60,-.65,.70),(.45,.65,2.0);c0=baked(head_col,lo,hi,.008);c1=baked(body2,lo,hi,.008);c2=baked(quiver_block,lo,hi,.008)
    ed=(b<1e-6).ravel();aa=a.ravel();T,L=edge(aa);top=ed&(np.abs(aa)<=.30);cl=ed&(np.abs(aa)>.350)&(np.abs(aa)<.470);T[cl]=raff(aa[cl])
    pins=[(np.nonzero(top)[0],T[top],0,150),(np.nonzero(cl)[0],T[cl],110,260)]
    return drape2(R,X0,pins,[(c0,0,.04),(c1,0,.015),(c2,210,.010)],steps=560,seed=4,wind=(-.5,0,0),bend=.05)
def hood():
    h=hashlib.md5((''.join(inspect.getsource(f) for f in(_hood,raff,drape2,body2,arm_col,head_col,quiver_block,edge,fx))+repr((FO,HW,HB,AT,BT,SL,EL,ER,HO,QO,QR,QV))).encode()).hexdigest()[:10];f=os.path.expanduser(f'~/un/cache/RibArcher_tuch_{h}.npy')
    if not os.path.exists(f): t=time.time();np.save(f,_hood());print('  Tuch gerechnet',round(time.time()-t),'s',flush=True)
    return np.load(f)
def tuchmaske(a,b,q):
    ra=.035*(.5+.5*noise(q,9,1))+.020*np.abs(noise(q,34,2))+.05*np.maximum(noise(q,4.5,5),0);rb=.05*(.5+.5*noise(q,7,3))+.022*np.abs(noise(q,30,4))+.09*np.maximum(noise(q,5,8),0)
    m=(HW-np.abs(a)>ra)&(HB-b>rb);hole=fbm(q,13,3,9);m&=~((hole>.50)&((np.abs(a)>.36)|(b>.55)));return m
PATCH=[(-.30,.36,.085,.5),(.24,.52,.070,-.3),(.36,.25,.060,.9)]
def relief(a,b,q):   # Knitter, Flicken, Saum; gilt fuer Tuch und Borte
    w=np.stack([a+.03*noise(q,6,31),b*.35,a*0],-1).astype(F);kn=.0016*(1-2*np.abs(noise(w,34,21)))+.0009*(1-2*np.abs(noise(w,80,22)));fl=0
    for ca,cb_,l,k in PATCH: d=poly((a-ca)*np.cos(k)-(b-cb_)*np.sin(k),(a-ca)*np.sin(k)+(b-cb_)*np.cos(k),coffin(l*.72,l,.66,.6,.32));fl=fl+.0018*sstep(.0012,-.0012,d)+.0016*sstep(.0030,.0014,np.abs(d+.0045))*(np.sin((a+b)*900)*.5+.5>.45)-.0012*sstep(.003,0,np.abs(d-.001))
    return (kn*sstep(.0,.05,b)+fl+.0012*sstep(.016,.010,b)*(1-.6*sstep(.0022,.0008,np.abs(b-.0125))))
def nrm(Z): n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));k=Z.shape[0]//2;return n*np.sign(n[k,Z.shape[1]//5,2]+1e-9)
@part('borte','shroud','chest')
def _():   # verblichene Webborte mit kleinen Sargdeckeln
    Z=finish(hood(),5,6);nu,nv=Z.shape[:2];a,b=np.meshgrid(np.linspace(-HW,HW,nu),np.linspace(0,HB,nv),indexing='ij');q=np.stack([a,b,a*0],-1).astype(F);n=nrm(Z)
    ea,eb=HW-np.abs(a),HB-b;e=np.minimum(ea,eb);al=np.where(ea<eb,b,a);u=(al+5)%.052-.026;m=(np.abs(e-.088)<.0026)|(np.abs(e-.130)<.0026);cf=poly(u.astype(F),(e-.109).astype(F),coffin(.021,.030,.62,.52,.3));m&=noise(q,13,41)+.35*noise(q,40,42)<.40;kk=np.floor((al+5)/.052);kn=noise(np.stack([kk*1.7,np.sign(a)*(ea<eb)*5.3,kk*0],-1).astype(F),1.,43);m|=(np.abs(cf)<.0023)&(kn<.35);m&=(b>.05)&tuchmaske(a,b,q)
    for ca,cb_,l,k in PATCH: m&=np.hypot(a-ca,b-cb_)>l*.55
    return sheet(Z+n*(relief(a,b,q)[...,None]+F(.0022)),m,.0016)
@part('kapuze','cloth','chest')
def _():
    Z=finish(hood(),5,6);nu,nv=Z.shape[:2];a,b=np.meshgrid(np.linspace(-HW,HW,nu),np.linspace(0,HB,nv),indexing='ij');q=np.stack([a,b,a*0],-1).astype(F)
    Z=Z+nrm(Z)*relief(a,b,q)[...,None]
    return sheet(Z,tuchmaske(a,b,q),.0032)
@sdf('fibel','silver','chest',(.06,-.06,1.44),(.18,.06,1.60),.0009)
def _(P):
    R=basis((1,0,.35));q=(P-V(fx(1.53)+.002,0,1.522))@R;r,t=plate(q,coffin(.052,.076,.62,.52,.32),.006,.09,.0075,.005,.0006,.0006);return U(r,t,slab(crown2d(q[:,0],q[:,1]-F(.004),.0145),q[:,2]-F(.005),.0040,.0015))

# ---------- Rumpf: offener Brustkorb, Wirbelsaeule, Becken ----------
@sdf('rippen','bone','chest',(-.18,-.20,1.13),(.16,.20,1.50),.0014)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=None;Q=q*V(1,1,.72)
    for k in range(9):
        z=1.452-k*.034;s=np.interp(k,[0,3,6,8],[.60,.94,1.0,.84]);a=np.radians(np.linspace(178,(10,9,9,9,10,14)[k] if k<6 else 66,19));pts=[(np.interp(z,ZT,AT)*.92*s*np.cos(t),np.interp(z,ZT,BT)*.93*s*np.sin(t),(z+.026-.066*np.sin((np.pi-t)*.62))*.72) for t in a]
        r=np.interp(np.arange(19),[0,3,13,18],[.0082,.0064,.0062,.0070]);e=tube(Q,pts,r);d=e if d is None else np.minimum(d,e)
    br=box(P,(.122,0,1.375),(.007,.019,.070),.006,rot(0,-6,0));br=smin(br,box(P,(.112,0,1.462),(.008,.028,.018),.007,rot(0,-10,0)),.012);br=smin(br,ell(P,(.122,0,1.292),(.006,.010,.020)),.008)
    kl=tube(q,[(.110,.022,1.468),(.095,.07,1.482),(.055,.12,1.488),(.02,.165,1.482)],[.010,.0075,.007,.010],.006);d=smin(d,br,.010);return np.minimum(d,kl)+F(.0005)*noise(P,19)+F(.0004)*fbm(P,90,2)
@sdf('wirbel','bonedark','spine',(-.19,-.07,.98),(-.02,.07,1.50),.0014)
def _(P): return U(*[vertebra(P,(np.interp(z,[1.0,1.12,1.3,1.5],[-.072,-.060,-.098,-.060]),0,z),rot(0,np.interp(z,[1.0,1.2,1.5],[-8,8,-14]),0),1.42-.03*k) for k,z in enumerate(np.arange(1.005,1.49,.0375))])
@sdf('becken','bonedark','hips',(-.13,-.17,.90),(.13,.17,1.10),.0018)
def _(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=ell(q,(-.005,.085,.998),(.085,.055,.066),rot(18,0,20));d=np.maximum(np.abs(d+F(.006))-F(.006),-(P[:,2]-F(.95)-F(.3)*np.abs(q[:,0])));d=np.maximum(d,-(q[:,1]-F(.045)));d=smin(d,tube(q,[(-.07,0,1.02),(-.05,.05,1.0),(0,.088,.965),(.055,.05,.945),(.07,0,.935)],[.022,.018,.024,.012,.012]),.012);return d+F(.0012)*noise(P,40)
@sdf('bauchwickel','shroud','spine',(-.15,-.17,1.05),(.15,.17,1.20),.0015)
def _(P):   # Leinenbinden um die Taille
    z=P[:,2]+F(.16)*P[:,1]*np.sign(P[:,0]+F(1e-6))*0+F(.10)*P[:,1]+F(.004)*noise(P,16,3);k=z/F(.021);fr=k-np.floor(k);d=torso(P,-.004)+F(.0040)*fr-F(.0010)*noise(np.stack([np.floor(k)*3.1,k*0,k*0],-1).astype(F),1.,2)
    return np.maximum(np.maximum(d,-(d+F(.0065))),np.maximum(F(1.062)-P[:,2],P[:,2]-F(1.142)-F(.022)*noise(P,13,4)-F(.006)*noise(P,60,5)))+F(.0009)*fbm(P*V(1,1,2),45,3)
def az(P): return np.degrees(np.arctan2(P[:,1],P[:,0]))
def vest(P):   # ein Lederwams, das nur die linke Seite deckt; rechts liegt der Brustkorb frei
    z=P[:,2];n=torso(P,.012);t=P[:,1]+F(.020)-F(.10)*(z-F(1.30))+F(.010)*noise(P,14,5);t=np.where(P[:,0]<0,P[:,1]+F(.055)+F(.008)*noise(P,14,6),t);lo=F(1.118)+F(.030)*np.abs(P[:,0])/F(.1)*0+F(.006)*noise(P,16,2)-z
    return n,np.maximum(np.maximum(-t,lo),z-F(1.485))
@sdf('wams','leather','chest',(-.20,-.12,1.10),(.19,.24,1.50),.0016)
def _(P):
    n,e=vest(P);fo=F(.0016)*fbm(P*V(1,1,.45),46,3,7);r=slab(e,n-fo,.0036,.002);r=smin(r,slab(np.abs(e+F(.009))-F(.008),n-F(.003),.0036,.0025),.002)
    st=np.abs(e+F(.0165))-F(.0010);r=np.maximum(r,-np.maximum(st,-(n-F(.0028))));th=(P[:,2]-F(1.225))
    return r+F(.0005)*fbm(P,120,2)
def scale_mesh(w=.043,h=.066):
    vs=coffin(w,h,.72,.50,.34)
    def fn(q): a,b=plate(q,vs,.0032,.055,.0048,.0045,.0006,.0004);return U(a,b+F(.0014),ell(q,(0,h*.34,.003),(.0038,.0038,.003)))
    return mesh(fn,(-w*.6,-h*.56,-.012),(w*.6,h*.56,.010),.0016*DETAIL)
SC=lambda P:torso(P,.016)
@part('schuppen','scale','chest')
def _():
    def k(p,r): n,e=vest(p[None]);return e[0]<-.018 and p[2]<1.255+.03*(p[1]/.15) and r.random()>.03
    return shingle(SC,np.arange(1.262,1.13,-.034),scale_mesh(),.0365,9,k,seed=1)
@part('schuppenrock','scale','skirtF')
def _():
    def k(p,r):
        a=abs(np.degrees(np.arctan2(p[1],p[0])));lim=.80+.07*abs(np.sin(np.radians(a-90)))+(.05 if p[1]<0 else 0);return 38<a<148 and p[2]>lim and r.random()>.04
    return shingle(lambda P:torso(P,.018),np.arange(1.030,.77,-.0345),scale_mesh(),.0385,9,k,seed=2)
def band(P,c,w,o,t=.0042): d=torso(P,o);return np.maximum(np.abs(c)-F(w),np.abs(d)-F(t)),d
@sdf('guertel','leather','hips',(-.19,-.21,1.0),(.19,.21,1.12),.0013)
def _(P):
    c=P[:,2]-1.063-.10*P[:,0]-.05*P[:,1];r,d=band(P,c,.021,.028);r=r+F(.0015)*sstep(.004,0,np.abs(np.abs(c)-F(.0155)))
    c2=P[:,2]-1.048+.16*P[:,1]-.05*P[:,0];r2,_d=band(P,c2,.011,.037,.0034);return np.minimum(r,r2)+F(.0011)*fbm(P,50,3)
def st(P): return F(.832)*P[:,1]+F(.555)*P[:,2]-F(.745)   # Riemenebene: rechte Schulter -> linke Huefte
@sdf('gurt','leather','chest',(-.20,-.22,1.08),(.20,.23,1.50),.0012)
def _(P):
    c=st(P);r,d=band(P,c,.0185,.027,.0032);r=r+F(.0013)*sstep(.0035,0,np.abs(np.abs(c)-F(.0135)));return np.maximum(r,1.10-P[:,2])+F(.0008)*fbm(P,60,3)
def on_torso(z,y,o): x=np.interp(z,ZT,AT)+o;b=np.interp(z,ZT,BT)+o;x*=np.sqrt(max(1-(y/b)**2,.05));p=V(x,y,z);n=norm(V(x/(np.interp(z,ZT,AT)+o)**2,y/b**2,0));return p,n
BP,BN=on_torso(1.300,(.745-.555*1.300)/.832,.030);BRm=basis(BN,(0,.555,-.832))
@sdf('gurtschnalle','silver','chest',BP-.055,BP+.055,.0008)
def _(P):
    q=(P-BP)@BRm;x,y,z=q.T;f=poly(x,y,coffin(.056,.070,.62,.55,.34));r=slab(np.abs(f+F(.004))-F(.0045),z-F(.001),.0036,.0015);r=np.minimum(r,tube(q,[(0,.030,.004),(0,-.034,.006)],[.0030,.0022]));l=slab(np.maximum(np.abs(y-F(.052))-F(.005),np.abs(x)-F(.021)),z-F(.0015),.004,.0015)
    return U(r,l)+F(.0004)*fbm(P,80,2)
BK=V(np.interp(1.075,ZT,AT)+.036,0,1.073);RB=basis((1,0,.0))
@sdf('schnalle','silver','hips',(.10,-.06,1.0),(.19,.06,1.15),.0008)
def _(P):
    q=(P-BK)@RB;a,b=plate(q,coffin(.074,.100,.6,.5,.3),.006,.14,.009,.004,.0008,.0008);u,y,n=curved(q,.14);return U(a,b,slab(crown2d(u,y-F(.004),.020),n-F(.006),.0048,.002))
# ---------- Ketten und Siegel ----------
def bel(y,o=.036): x=(np.interp(1.05,ZT,AT)+o)*np.sqrt(1-(y/(np.interp(1.05,ZT,BT)+o))**2);return float(x)
KP=[(.092,.930,.026,1),(.118,.885,.030,2)]
def kh(y,e): x=bel(y);b=torso;return [(x+.004,y,1.048),(x+.020,y+.004,1.0),(x+.036,y+.010,e+.02)]
@part('ketten','silver','hips')
def _(): return join([chain(kh(y,e),.017,.0024,i) for i,(y,e,r,s) in enumerate(KP)]+[chain(sag((bel(-.03),-.03,1.050),(bel(-.135),-.135,1.055),.055),.017,.0024,5),chain(sag((bel(-.03),-.03,1.050),(bel(-.135),-.135,1.055),.095),.017,.0024,6)])
@part('siegel','seal','hips')
def _(): return join([place(mesh(lambda q:seal(q,r,s),(-.04,-.04,-.008),(.04,.04,.012),.0011*DETAIL),V(*kh(y,e)[-1])+V(.004,.0,-.02),basis((1,.35,.12))) for y,e,r,s in KP])
@part('pergament','parch','hips')
def _(): return join([place(strip_paper(.024,.13+.035*i,i+k*3),V(*kh(y,e)[-1])+V(-.002,-.008 if k else .008,-.02),basis((1,.35,.10),(.0,.10 if k else -.10,1))) for i,(y,e,r,s) in enumerate(KP) for k in(0,1)])

# ---------- Koecher in Sargform ----------
qlo,qhi=(-.36,-.22,.94),(-.15,.18,1.56)
QC=QV
def q_out(q): return poly(q[:,0],q[:,1],QC)
@sdf('koecher','wood','chest',qlo,qhi,.0015)
def _(P):
    q=qp(P);x,y,z=q.T;d=q_out(q)-F(0);b=slab(d,z,.042,.005);inn=np.maximum(np.maximum(d+F(.010),np.abs(z)-F(.033)),-(y+F(.19)));op=np.maximum(np.maximum(np.abs(x)-F(.060),np.abs(z)-F(.033)),-(y-F(.20)));b=np.maximum(b,-np.minimum(inn,op))
    k=(x+F(.5))/F(.036);fr=np.abs(k-np.round(k))*F(.036);b=np.maximum(b,-np.maximum(fr-F(.0010),F(.0385)-np.abs(z)));return b+F(.0010)*fbm(np.stack([x*9,y*.7,z*9],-1),13,3)
@sdf('koecherrand','silver','chest',qlo,qhi,.0011)
def _(P):
    q=qp(P);x,y,z=q.T;d=q_out(q);r=slab(np.abs(d+F(.003))-F(.0075),np.abs(z)-F(.0405),.0042,.002);bn=[slab(np.abs(y-F(t))-F(.0085),np.maximum(d,np.abs(z)-F(.042)),.0032,.0012) for t in(-.165,.045)]
    lid=slab(np.abs(poly(x,y+F(.045),coffin(.118,.235,.64,.52,.30)))-F(.0028),z-F(.0425),.0034,.0012);cr=slab(crown2d(x,y+F(.020),.036),z-F(.043),.0042,.0018);cr=np.minimum(cr,slab(np.maximum(np.abs(x)-F(.0035),np.abs(y+F(.100))-F(.040)),z-F(.043),.0036,.0014))
    k=np.stack([x,y,np.abs(z)-F(.0440)],-1);rv=None
    for p in walk(QC,.050,.003): e=ell(k,(p[0],p[1],0),(.0046,.0046,.0034));rv=e if rv is None else np.minimum(rv,e)
    return U(r,*bn,lid,cr,rv)+F(.0006)*fbm(P,60,3,4)
KC=[(*[float(v) for v in QO+QR@V(x,.090,.070)],r,h) for x,r,h in((-.012,.0125,.050),(.015,.0105,.030))]
klo,khi=np.array(KC[0][:3])-.06,np.array(KC[0][:3])+(.06,.07,.13)
@sdf('kerzenhalter','silver','chest',klo,khi,.0009)
def _(P):
    q=qp(P)-V(0,.090,.070);k=np.stack([q[:,0],q[:,2],q[:,1]],-1);t=slab(poly(q[:,0],q[:,2],coffin(.066,.060,.7,.7,.4)),q[:,1]+F(.004),.0028,.0012);rm=slab(np.abs(poly(q[:,0],q[:,2],coffin(.066,.060,.7,.7,.4))+F(.001))-F(.0022),q[:,1]+F(.001),.0052,.0015)
    return U(t,rm,tube(q,[(0,-.006,.012),(0,-.026,-.006),(0,-.048,-.024)],[.0050,.0045,.0060],.004),slab(poly(q[:,0],q[:,1]+F(.020),coffin(.030,.060,.62,.55,.3)),q[:,2]+F(.0255),.0025,.001))+F(.0004)*fbm(P,80,2)
@sdf('kerzen','wax','chest',klo,khi,.0008)
def _(P):
    d=candles(P,KC,3);x,y,z=KC[0][:3];return smin(d,U(tube(P,[(x-.018,y+.004,z),(x-.022,y+.004,z-.020),(x-.0225,y+.004,z-.043)],[.0050,.0032,.0050],.003),tube(P,[(x-.017,y-.012,z),(x-.021,y-.012,z-.012),(x-.0215,y-.012,z-.026)],[.0045,.0030,.0044],.003)),.005)
@sdf('docht','under','chest',klo,khi,.0006)
def _(P): return wicks(P,KC)
@sdf('flamme','flame','chest',klo,khi,.0007)
def _(P): return flames(P,KC[:1])
def bolt_part(what):
    """Bolzen lokal entlang +y, Nocke oben bei y=0"""
    def fn(q):
        x,y,z=q.T
        if what=='wood': r=cap(q,(0,-.36,0),(0,0,0),.0052,.0056);r=np.maximum(r,-np.maximum(np.abs(x)-F(.0016),-(y+F(.007))));return r
        if what=='parch':
            r=None;a=np.arctan2(z,x);rr=np.sqrt(x*x+z*z)
            for k in range(3):
                t=np.radians(90+120*k);u=x*F(np.cos(t))+z*F(np.sin(t));v=-x*F(np.sin(t))+z*F(np.cos(t));h=np.interp(y,[-.105,-.045,-.016,-.012],[.006,.0205,.0225,.006]).astype(F)-F(.0022)*np.abs(np.sin(y*190+u*90));v=v+F(.0016)*np.sin(y*60+k)
                e=np.maximum(np.maximum(u-h,F(.002)-u),np.maximum(np.maximum(-.106-y,y+.010),np.abs(v)-F(.0009)));r=e if r is None else np.minimum(r,e)
            return r*F(.8)
        return U(*[np.maximum(np.abs(y-F(c))-F(w),np.sqrt(x*x+z*z)-F(.0066)-F(.0006)*np.sin(y*2600)) for c,w in((-.112,.007),(-.007,.0035))])
    lo,hi={'wood':((-.009,-.37,-.009),(.009,.008,.009)),'parch':((-.026,-.108,-.026),(.026,-.008,.026)),'shroud':((-.009,-.122,-.009),(.009,-.001,.009))}[what]
    return mesh(fn,lo,hi,.0013*DETAIL)
r_=np.random.default_rng(8);QB=[(-.043,.012,.02),(-.021,-.014,.09),(.004,.013,.05),(.026,-.012,.115),(.046,.011,.035),(-.046,-.018,.055),(.048,-.020,.065)]
QB=[(V(x,.235+h,z),rot(0,0,0)@rot(r_.normal(0,3.0),r_.uniform(0,120),r_.normal(0,3)-x*60)) for x,z,h in QB]
for w_,n_ in(('wood','bolzen'),('parch','federn'),('shroud','bolzenwickel')):
    def mk(w_=w_): m=bolt_part(w_);return join([place(m,QO+QR@o,QR@R) for o,R in QB])
    part(n_,w_,'chest')(mk)

# ---------- Arme ----------
def brace(P,e,w,out,i,sc=1.):
    e,w=V(*e),V(*w);n=norm(e-w);o=lerp(e,w,.50)+norm(V(*out)-n*(V(*out)@n))*.029;R=basis(norm(V(*out)-n*(V(*out)@n)),n);q=(P-o)@R
    vs=coffin(.088*sc,.185,.74,.56,.28);r=plate(q,vs,.005,.036,.009,.006,.0018,.002,21)[i]
    if i: r=np.minimum(r,rivets(q,walk(vs,.045,.0045),.0034,.036,.005))
    return r
for sd,s,e,w,out in(('L',SL,EL,WL,(.45,.8,.35)),('R',SR,ER,WR,(-.1,-1,.35))):
    lo=np.minimum(np.minimum(s,e),w)-.075;hi=np.maximum(np.maximum(s,e),w)+.075
    sdf('armknochen'+sd,'bone','arm'+sd,lo,hi,.0012)(lambda P,s=s,e=e,w=w:arm_bones(P,s,e,w))
    sdf('armwickel'+sd,'shroud','arm'+sd,lo,hi,.0012)(lambda P,s=s,e=e,w=w:U(wraps(P,s,e,w),rings(P,lerp(V(*e),V(*w),.02),lerp(V(*e),V(*w),.16),.029,3,.005,.4,9))+F(.001)*fbm(P,60,3))
    sdf('armriemen'+sd,'leather','fore'+sd,lo,hi,.0012)(lambda P,e=e,w=w:rings(P,lerp(V(*e),V(*w),.28),lerp(V(*e),V(*w),.74),.0315,2,.0045,.1,12)+F(.0005)*fbm(P,80,2))
    sdf('armschiene'+sd,'iron','fore'+sd,lo,hi,.0012)(lambda P,e=e,w=w,out=out:brace(P,e,w,out,0))
    sdf('armrand'+sd,'silver','fore'+sd,lo,hi,.0010)(lambda P,e=e,w=w,out=out:brace(P,e,w,out,1))
def hand(q,s=1.,g=.0155,ang=(-28,48,118),thumb=None):
    """Knochenhand mit waehlbarem Griff: g Radius des Griffs, ang Winkel der Fingerglieder"""
    q=q/F(s);d=ell(q,(.010,0,0),(.017,.023,.013));c=V(.078,0,.026)
    for i,y in enumerate((.034,.0115,-.011,-.032)):
        k=(1.,1.04,1.,.90)[i];r=.0068*k;R=g+r*1.05;kn=(c[0]-.008,y,c[2]-R*1.22)
        pts=[kn]+[(c[0]+R*np.cos(a)*1.06,y*.97,c[2]+R*np.sin(a)*1.06) for a in np.radians(ang)]
        d=smin(d,tube(q,[(.018,y*.55,0),lerp(np.array((.018,y*.55,0)),np.array(kn),.5),kn],[r*1.05,r*.70,r*1.2],.004),.006)
        for a,b in zip(pts[:-1],pts[1:]):
            a=np.array(a);b=np.array(b);m=lerp(a,b,.5);d=smin(d,tube(q,[a,m,b],[r*1.12,r*.72,r*.98]),.0022)
    R=g+.008;th=thumb or [(.066,.048,.026+R*.95),(.092,.036,.030+R*.95)]
    d=smin(d,tube(q,[(.014,.020,.006),(.040,.047,.014)],[.0085,.0085]),.005);return smin(d,tube(q,[(.040,.047,.014)]+th,[.0088,.0078,.0066]),.003)*F(s)
@sdf('handR','bone','handR',WR-.14,WR+.15,.0009)
def _(P): return hand((P-WR)@HR,HS)+F(.0003)*fbm(P,120,2)
@sdf('handL','bone','handL',WL-.14,WL+.15,.0009)
def _(P): return hand((P-WL)@HL,HS,.0245,(-30,22,66),[(.040,.060,.036),(.046,.074,.054)])+F(.0003)*fbm(P,120,2)

# ---------- Armbrust ----------
def bb(a,b): c=np.array([cw(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]);return c.min(0),c.max(0)
SP=[(-.185,.020),(-.185,-.078),(-.165,-.084),(-.105,-.046),(-.045,-.032),(.060,-.034),(.135,-.027),(.240,-.027),(.300,-.036),(.365,-.034),(.372,.004),(.350,.020),(.060,.021),(.030,.030),(-.010,.026),(-.060,.010),(-.110,.012)]
def grip(q): return cap(q,cb(np.array([GC+GY*.055]))[0],cb(np.array([GC-GY*.052]))[0],.0148,.0165)
@sdf('schaft','wood','itemR',*bb((-.20,-.05,-.17),(.39,.05,.05)),.0011)
def _(P):
    q=cb(P);x,y,z=q.T;h=np.interp(x,[-.185,-.10,-.03,.03,.10,.14,.25,.29,.37],[.023,.020,.017,.021,.023,.0195,.0195,.025,.024]).astype(F);d=smax(poly(x,z,SP),np.abs(y)-h,.012)
    d=smin(d,np.maximum(grip(q),z+F(.02)),.010);d=smax(d,-cap(q,(.085,0,.0265),(.40,0,.0265),.0085),.002);d=np.maximum(d,-box(q,(.082,0,.02),(.020,.0085,.022)))
    gr=fbm(np.stack([x*.7,y*9,z*9],-1),12,3);car=np.minimum(np.abs(poly(x,z,[(a*.97-.002,b*.70-.002) for a,b in SP])),1);car=np.where((x>-.04)&(x<.12)|(x>.27),1,car);return np.maximum(d,-np.maximum(car-F(.0013),h-F(.0018)-np.abs(y)))+F(.0015)*gr+F(.0010)*np.maximum(noise(P,60,5),.35)
@sdf('griffwickel','leather','itemR',*bb((-.06,-.05,-.15),(.32,.05,.06)),.0010)
def _(P):
    q=cb(P);a=cb(np.array([GC]))[0];ay=GY@CB;t=(q-a)@ay;g=np.maximum(cap(q,a+ay*.05,a-ay*.05,.0158,.0172)+F(.0014)-F(.0018)*np.abs(np.sin(t*260+np.arctan2(q[:,1],q[:,0])*.5)),np.abs(t+F(.002))-F(.047))
    x,y,z=q.T;k=box(q,(.185,0,-.003),(.047,.0218,.0255),.008);k=np.maximum(k,-(np.abs(x-F(.185))-F(.047))*0-1)-F(.0014)*np.abs(np.sin(x*250+z*14));k=np.maximum(k,-(cap(q,(.085,0,.0275),(.40,0,.0275),.0095)));return np.minimum(g,k)
@sdf('schaftsilber','silver','itemR',*bb((-.205,-.05,-.16),(.40,.05,.06)),.0009)
def _(P):
    q=cb(P);x,y,z=q.T;h=np.interp(x,[-.185,-.10,-.03,.03,.10,.14,.25,.29,.37],[.023,.020,.017,.021,.023,.0195,.0195,.025,.024]).astype(F);s=smax(poly(x,z,SP),np.abs(y)-h,.010);gv=cap(q,(.085,0,.0265),(.40,0,.0265),.0092)
    bands=U(*[np.maximum(np.abs(s)-F(.0030),np.abs(x-F(c)-F(.10)*z)-F(w)) for c,w in((-.150,.0060),(.118,.0075),(.252,.0075),(.300,.0060))]);bands=np.maximum(bands,-gv)
    ba=np.maximum(np.abs(s)-F(.0045),x+F(.172));ay=np.abs(y)-h
    pl=lambda cx,cz,w,l,a:slab(poly((z-F(cz))*F(np.cos(a))-(x-F(cx))*F(np.sin(a)),(x-F(cx))*F(np.cos(a))+(z-F(cz))*F(np.sin(a)),coffin(w,l,.62,.5,.3)),ay-F(.0010),.0026,.0012)
    lk=pl(.066,-.004,.044,.080,0);bt=pl(-.105,-.016,.036,.066,-.16);cr=slab(crown2d(-(x-F(.066)),z+F(.006),.0115) if 0 else crown2d((x-F(.066)),z+F(.006),.0125),ay-F(.0035),.0022,.0008)
    rv=U(*[ell(np.stack([x,z,ay],-1),(a,b,.0035),(.0030,.0030,.0022)) for a,b in((.036,-.004),(.098,-.004),(-.132,-.020),(-.080,-.012))])
    nut=np.maximum(cyl(q,(.082,-.0082,.020),(.082,.0082,.020),.0155,.001),-box(q,(.090,0,.037),(.0055,.012,.006)))
    trg=tube(q,[(.085,0,-.028),(.070,0,-.046),(.052,0,-.066),(.050,0,-.092),(.058,0,-.112)],[.0042,.0042,.0038,.0036,.0042],.004);cap_=ell(q,cb(np.array([GC-GY*.060]))[0],(.0205,.0195,.0095))
    return U(bands,ba,lk,bt,cr,rv,nut,trg,cap_)+F(.0004)*fbm(P,80,3)
@sdf('buegel','iron','itemR',*bb((.33,-.10,-.07),(.50,.10,.05)),.0011)
def _(P):
    q=cb(P);x,y,z=q.T;r=np.sqrt(poly(y,x-F(.420),coffin(.100,.115,.62,.60,.36))**2+(z+F(.012))**2)-F(.0052)-F(.0008)*noise(P,60)
    bl=smax(box(q,(.352,0,-.008),(.026,.036,.036),.006),-box(q,(.36,0,.034),(.05,.0095,.014)),.003);return np.minimum(r,bl)+F(.0007)*fbm(P,60,3)
RP=[(0,.338,-.004),(.045,.358,.002),(.11,.398,.018),(.20,.428,.040),(.30,.414,.056),(.39,.355,.054),(.455,.275,.040),(.485,.205,.024)]
def ribq(P): q=cb(P);y=np.abs(q[:,1]);return q,y
RAD=[.0150,.0138,.0122,.0116,.0112,.0100,.0082,.0062];FL=.40
def _fein(n=34):
    from scipy.interpolate import CubicSpline
    a=np.array(RP);t=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))];u=np.linspace(0,t[-1],n);c=CubicSpline(t,a)(u);return [tuple(float(v) for v in p) for p in c],np.interp(u,t,RAD).tolist()
RP,RAD=_fein()
def ribc(P):   # breite, flache Rippe; Abstand nach dem Gefaelle berichtigt
    q,y=ribq(P);zc=np.interp(y,[p[0] for p in RP],[p[2] for p in RP]).astype(F);dz=q[:,2]-zc;Q=np.stack([q[:,0],y,dz*F(FL)],-1);d=tube(Q,[(b,a,0) for a,b,c in RP],RAD)
    r=np.interp(y,[p[0] for p in RP],RAD).astype(F);a2=np.maximum((d+r)**2-(F(FL)*dz)**2,0);g=np.sqrt((a2+(F(FL*FL)*dz)**2+1e-10)/(a2+(F(FL)*dz)**2+1e-10));return d/np.maximum(g,F(FL))*F(.9),q,y,zc
for sd,sg in(('L',1),('R',-1)):
    a_,b_=bb((.15,min(0,sg*.53),-.06),(.47,max(0,sg*.53),.12))
    def rib(P,sg=sg):
        d,q,y,zc=ribc(P);d=smin(d,ell(np.stack([q[:,0],y,q[:,2]],-1),(.337,.052,.010),(.021,.019,.034)),.014);d=smin(d,ell(np.stack([q[:,0],y,q[:,2]],-1),(.350,.092,.030),(.013,.017,.013)),.012)
        g=tube(np.stack([q[:,0],y,(q[:,2]-zc)],-1),[(b-.0125,a,-.010) for a,b,c in RP[9:28:3]],[.001,.0046,.0052,.0052,.0050,.0042,.001]);d=smax(d,-g,.006)
        cr=np.abs(q[:,2]-zc-F(.004)-F(.05)*(y-F(.25))+F(.006)*noise(P,30,3))-F(.0005);d=d+F(.0012)*np.exp(-(np.maximum(cr,0)/F(.0009))**2)*sstep(.10,.16,y)*sstep(.36,.27,y)
        return np.maximum(d,-q[:,1]*F(sg)-F(.0))+F(.0007)*noise(P,15,2)+F(.0005)*fbm(P,70,3)
    sdf('bogen'+sd,'bone','bow'+sd,a_,b_,.0011)(rib)
def lash(P,ys,w):
    d,q,y,zc=ribc(P);d=smin(d,ell(np.stack([q[:,0],y,q[:,2]],-1),(.337,.052,.010),(.021,.019,.034)),.014);r=None
    for c,h,n in ys: k=(y-F(c)+F(.10)*(q[:,2]-zc)+F(.0012)*noise(P,55,int(n)))/F(h/n);f=np.abs(k-np.round(np.clip(k,-n,n)))*F(h/n);e=np.sqrt(f**2+(d-F(w*.6))**2)-F(w*.62);r=e if r is None else np.minimum(r,e)
    return r,d,q,y,zc
@sdf('bogenwickel','shroud','itemR',*bb((.15,-.54,-.07),(.46,.54,.12)),.0012)
def _(P): return lash(P,[(.078,.021,6),(.232,.010,3),(.440,.018,6)],.0034)[0]
@sdf('bogensilber','silver','itemR',*bb((.15,-.54,-.07),(.46,.54,.12)),.0011)
def _(P):
    d,q,y,zc=ribc(P);b=U(np.maximum(np.abs(d-F(.001))-F(.0026),np.abs(y-F(.142))-F(.0085)),np.maximum(d-F(.0032),np.abs(y-F(.482))-F(.010)))
    b=np.minimum(b,np.maximum(np.abs(d-F(.0030))-F(.0018),np.abs(np.abs(y-F(.142))-F(.0085))-F(.0018)));b=np.minimum(b,tube(np.stack([q[:,0],y,q[:,2]],-1),[(.215,.484,.026),(.190,.496,.021),(.180,.504,.020)],[.0085,.0055,.0065],.003))
    x,yy,z=q.T;f=slab(poly(yy,z-F(.004),coffin(.070,.092,.62,.52,.32)),x-F(.380),.0045,.002);f=U(f,slab(np.abs(poly(yy,z-F(.004),coffin(.070,.092,.62,.52,.32))+F(.004))-F(.004),x-F(.383),.0045,.002),slab(crown2d(yy,z+F(.012),.018),x-F(.385),.0040,.0015));f=np.maximum(f,-box(q,(.36,0,.034),(.05,.0095,.0125)))
    return U(b,f)+F(.0005)*fbm(P,70,3)
NK=[cw(.192,s*.494,.021) for s in(1,-1)];NU=cw(.0905,0,.034)
@part('sehne','shroud','itemL')
def _():
    a=[cw(.0905,s*.012,.034) for s in(1,-1)];o=[sweep([a[i],NK[i]],.0036,.0012,16,900,4,.28) for i in(0,1)]+[sweep([a[0],a[1]],.0036,.0012,16,900,4,.28)]
    o+=[sweep([lerp(a[i],NK[i],t) for t in(0,.10)],.0052,.0008,14) for i in(0,1)]+[sweep([lerp(a[i],NK[i],t) for t in(.90,.985)],.0050,.0008,14) for i in(0,1)]
    return join(o)
BRO=np.stack([-L_,-D_,U3],-1).astype(F);BO=cw(.094,0,.0345);BRO=np.stack([L_,-D_,-U3],-1).astype(F)*V(1,1,1)
BRO=np.stack([np.cross(-D_,U3),-D_,U3],-1).astype(F)
for w_,n_ in(('wood','geschoss'),('parch','geschossfedern'),('shroud','geschosswickel')):
    def mk2(w_=w_): return place(bolt_part(w_),BO,BRO)
    part(n_,w_,'itemL')(mk2)
@sdf('spitze','steel','itemL',*bb((.42,-.035,.0),(.56,.035,.07)),.0007)
def _(P):
    q=cb(P)-V(.505,0,.0345);x,y,z=q.T;d=poly(y,x,[(-.0065,-.045),(-.0195,.0),(0,.050),(.0195,.0),(.0065,-.045)]);th=np.maximum(-d,0)*F(.42)+F(.0006);b=np.maximum(d,np.abs(z)-th)*F(.9);return smin(b,cyl(q,(-.072,0,0),(-.030,0,0),.0082,.002),.004)+F(.0004)*fbm(P,90,3)
@sdf('hebel','iron','itemR',*bb((-.27,-.05,-.03),(.12,.05,.12)),.0010)
def _(P):
    q=cb(P);x,y,z=q.T;m=np.stack([x,np.abs(y),z*F(1)],-1);a=tube(m*V(1,1,1),[(.046,.0275,.004),(.040,.0275,.030),(.014,.0250,.054),(-.030,.0140,.064),(-.060,.006,.066)],[.0062,.0055,.0055,.0055,.0065],.003);a=np.minimum(a,cyl(m,(.046,.018,.004),(.046,.0345,.004),.0095,.002))
    k=tube(m,[(.020,.0245,.050),(.052,.0155,.053),(.076,.0135,.045),(.081,.0135,.034)],[.0050,.0046,.0040,.0030],.003);h=tube(q,[(-.055,0,.066),(-.120,0,.070),(-.200,0,.066),(-.232,0,.060)],[.0075,.0065,.0068,.0085],.003);return U(a,k,h)+F(.0005)*fbm(P,70,3)
@sdf('hebelgriff','leather','itemR',*bb((-.24,-.03,.03),(-.11,.03,.10)),.0009)
def _(P): q=cb(P);x=q[:,0];return np.maximum(tube(q,[(-.120,0,.070),(-.200,0,.066),(-.232,0,.060)],[.0100,.0105,.0108],.003)-F(.0016)*np.abs(np.sin(x*300)),np.abs(x+F(.172))-F(.047))
@sdf('hebelknauf','silver','itemR',*bb((-.27,-.04,.02),(-.10,.04,.11)),.0009)
def _(P): q=cb(P);return U(ell(q,(-.236,0,.0590),(.0125,.0145,.0145)),cyl(q,(-.225,0,.0618),(-.217,0,.0632),.0132,.002),cyl(q,(-.128,0,.0700),(-.119,0,.0702),.0125,.002))+F(.0004)*noise(P,80)
@part('armbrustkette','silver','itemR')
def _(): return chain([cw(.300,0,-.040),cw(.300,0,-.075)+V(0,0,-.01),cw(.300,0,-.075)+V(0,0,-.055)],.015,.0021,3)
@part('armbrustsiegel','seal','itemR')
def _(): return place(mesh(lambda q:seal(q,.022,4),(-.03,-.03,-.008),(.03,.03,.012),.0011*DETAIL),cw(.300,0,-.075)+V(.006,0,-.076),basis((1,.2,.05)))

# ---------- Beine ----------
@sdf('beinknochen','bonedark','thighL',(-.09,.03,.04),(.10,.24,1.0),.0014)
def _(P):
    d=longbone(P,HIP,KN,.0165,2.2,2.1);a=V(*KN)-V(0,0,.03);b=V(*AN);return U(d,longbone(P,a+V(.006,-.008,0),b+V(.004,-.010,.01),.0140,2.3,1.7),longbone(P,a+V(-.018,.022,-.01),b+V(-.012,.022,.005),.0072,1.6,1.7),ell(P,V(*KN)+V(.036,0,0),(.014,.022,.025)))
GR=basis((1,.22,.03),(-.05,.05,1));GOO=V(.044,.150,.300)
def legpl(P,i):
    q=(P-GOO)@GR;vs=coffin(.112,.300,.72,.60,.24);a=plate(q,vs,.0055,.050,.010,.013,.0022,.003,41,.010)[i];return U(a,rivets(q,walk(vs,.06,.005),.0040,.050,.006)) if i else a
@sdf('beinschiene','iron','shinL',(-.05,.04,.09),(.14,.27,.50),.0013)
def _(P): return legpl(P,0)
@sdf('beinrand','silver','shinL',(-.05,.04,.09),(.14,.27,.50),.0011)
def _(P): return legpl(P,1)
@sdf('beinwickel','shroud','shinL',(-.12,.04,.07),(.12,.27,.66),.0014)
def _(P):
    a,b=V(*KN)+V(-.004,.006,-.03),V(*AN)+V(-.004,.006,.01);h=lerp(V(*HIP),V(*KN),.80);return U(rings(P,lerp(a,b,.06),lerp(a,b,.30),.036,5,.007,.45,4),rings(P,lerp(a,b,.52),lerp(a,b,.99),.037,9,.007,.40,6),rings(P,h,V(*KN)+V(0,0,.035),.034,4,.007,.5,11))+F(.0012)*fbm(P,60,3)
@sdf('beinriemen','leather','shinL',(-.12,.04,.09),(.12,.27,.50),.0013)
def _(P): a,b=V(*KN)+V(-.002,.006,-.03),V(*AN)+V(-.002,.006,.01);return U(*[rings(P,lerp(a,b,t),lerp(a,b,t+.03),.0425,1,.005,.1,int(t*50)) for t in(.28,.66)])
@sdf('schuh','leather','footL',(-.13,.05,-.005),(.24,.32,.16),.0013)
def _(P): return boot(P,AN,.96)
@sdf('schuhrand','silver','footL',(-.13,.05,-.005),(.24,.32,.17),.0011)
def _(P):
    q=(P-V(-.02,.158,0))@FR;b=boot(P,AN,.96);x,y,z=q.T;t=slab(np.maximum(np.abs(b),F(.128)-x),0*z,.0040);return U(t,slab(np.abs(z-F(.062)-F(.25)*(x-F(.05)))-F(.0060),np.abs(b)-F(.0005),.0026,.001))
@sdf('schuhkappe','iron','footL',(-.13,.05,-.005),(.24,.32,.17),.0011)
def _(P):
    q=(P-V(-.02,.158,0))@FR;b=boot(P,AN,.96);x,y,z=q.T;c=np.maximum(np.abs(b-F(.0015))-F(.0024),F(.122)+F(.18)*np.abs(y)-x);h=np.maximum(np.abs(b-F(.0015))-F(.0024),np.maximum(x+F(.022)-F(.25)*(z-F(.03)),z-F(.066)));return np.minimum(c,h)+F(.0009)*fbm(P,45,3)
@sdf('schuhband','shroud','footL',(-.13,.05,-.005),(.24,.32,.17),.0011)
def _(P):
    q=(P-V(-.02,.158,0))@FR;b=boot(P,AN,.96);x,y,z=q.T;r=None
    for c,t,w in((.082,.62,.0075),(.099,.50,.0070),(.060,.95,.0080),(.115,.34,.0065)): k=x*F(np.cos(t))+z*F(np.sin(t))-F(c)+F(.10)*y*(1 if c>.09 else -1)+F(.003)*noise(P,28,int(c*999));e=np.sqrt(np.maximum(np.abs(k)-F(w*.8),0)**2+(b-F(.0008))**2)-F(.0026);r=e if r is None else np.minimum(r,e)
    return np.maximum(r,F(.006)-z)+F(.0007)*fbm(P,70,3)
# ---------- Leichentuch unten ----------
def low_col(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);z=P[:,2];d=np.maximum(torso(P,-.006),.74-z);d=smin(d,U(cap(q,HIP,KN,.060,.055),cap(q,KN,AN,.062,.055)),.05);return np.minimum(d,np.where(z>.835,F(.009)-torso(P,0),F(9)))
@part('leichentuch','shroud','skirtB')
def _():
    n=170;u,t=g2(n,56);a=u*2*np.pi-np.pi;z=1.045-.60*t;fo=1+.075*np.sin(a*15+1.2*np.sin(a*2))*np.minimum(t*2.4,1);ax=(np.interp(z,ZT,AT)+.002)*fo;bx=(np.interp(z,ZT,BT)+.002)*fo;X=np.stack([ax*np.cos(a),bx*np.sin(a),z],-1).astype(F);X[-1]=X[0]
    Z=finish(drape(X,(t<.05).astype(F),baked(low_col,(-.45,-.45,.2),(.45,.45,1.2),.008),closed=True,seed=51,steps=260,wind=(-.7,.5,0)),4,14);U_,T=g2(*Z.shape[:2]);c=np.stack([np.cos(U_*2*np.pi)*3,np.sin(U_*2*np.pi)*3,T*0],-1).astype(F);k=c+V(0,0,1)*T[...,None].astype(F)*2.2
    m=T<.98-.42*(.5+.5*noise(c,1.0,7)+.45*noise(c,3.6,8)).clip(0,1)-.03*np.abs(noise(c,14,9));m&=~((fbm(k,1.5,3,12)>.40)&(T>.40));return sheet(Z,m,.0028)
def body_col3(P):
    q=P.copy();q[:,1]=np.abs(q[:,1]);d=np.maximum(torso(P,.034),.70-P[:,2]);return smin(d,U(cap(q,HIP,KN,.085,.090),cap(q,KN,AN,.095,.085)),.05)
def tab(s,L,wd,seed,wind):
    u,t=g2(36,64);a=(u-.5)*2;z=1.055-L*t;y=a*(wd+.022*t);ax=np.interp(z,ZT,AT)+.036;bx=np.interp(z,ZT,BT)+.036;x=ax*np.sqrt(np.clip(1-(y/bx)**2,.05,1))+.008+.012*np.cos(a*8+seed)*t
    return cloth(np.stack([s*x,y,z],-1).astype(F),(t<.02).astype(F),baked(body_col3,(-.55,-.55,-.05),(.55,.55,1.75)),6,seed,wind=wind,bot=.22,side=.09,holes=.50)
@part('schurzV','cloth','skirtF')
def _(): return tab(1,.64,.070,21,(1.2,0,0))
@part('schurzH','cloth','skirtB')
def _(): return tab(-1,.72,.120,31,(-1.4,.4,0))
def parts(only=None):
    if only is None or 'kapuze' in only: hood()
    r=fig.build(only=only);out=[]
    for n,m,b,g in r:
        if b in('thighL','shinL','footL'): out+=[(n,m,b,g),(n+'_R',m,b.replace('L','R'),mirror(g))]
        else: out.append((n,m,b,g))
    return out
CLOSE={'kopf':dict(target=(.03,0,1.68),span=.60,az=-28,el=4),'brust':dict(target=(.05,0,1.28),span=.85,az=-35,el=10),'bogen':dict(target=tuple(float(v) for v in cw(.2,0,.02)),span=1.15,az=5,el=38),'schaft':dict(target=tuple(float(v) for v in cw(.05,0,0)),span=.62,az=-62,el=14),'griffL':dict(target=tuple(float(v) for v in cw(.15,0,0)),span=.55,az=70,el=8),'koecher':dict(target=(-.22,-.02,1.30),span=.85,az=155,el=14),'fuss':dict(target=(0,0,.35),span=.9,az=-30,el=10)}
_t=lambda v:tuple(float(k) for k in v)
JOINTS={'root':(None,(0,0,0)),'hips':('root',(0,0,1.0)),'spine':('hips',(0,0,1.10)),'chest':('spine',(0,0,1.26)),'head':('chest',(0,0,1.60)),'jaw':('head',(.02,0,1.70)),
 'capeA':('chest',(-.16,0,1.50)),'capeB':('capeA',(-.24,0,1.02)),'skirtF':('hips',(.15,0,1.03)),'skirtB':('hips',(-.15,0,1.03)),
 'armL':('chest',SL),'foreL':('armL',EL),'handL':('foreL',_t(WL)),'armR':('chest',SR),'foreR':('armR',ER),'handR':('foreR',_t(WR)),'itemR':('handR',_t(S0)),'itemL':('itemR',_t(NU)),
 'bowL':('itemR',_t(cw(.34,.03,0))),'bowR':('itemR',_t(cw(.34,-.03,0))),
 'thighL':('hips',HIP),'shinL':('thighL',KN),'footL':('shinL',AN),'thighR':('hips',(HIP[0],-HIP[1],HIP[2])),'shinR':('thighR',(KN[0],-KN[1],KN[2])),'footR':('shinR',(AN[0],-AN[1],AN[2]))}
