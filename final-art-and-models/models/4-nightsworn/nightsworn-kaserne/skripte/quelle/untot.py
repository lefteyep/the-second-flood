"""Gemeinsame Bauteile der Untoten: Knochen, Sargplatten, Zeichen, Kerzen, Siegel, Haende."""
from sdfkit import *
# ---------- Schaedel, Masse in cm, Mitte zwischen den Ohren, blickt nach +x ----------
def skull_cm(p,jaw=0.):
    q=p.copy();q[:,1]=np.abs(q[:,1]);x,y,z=q.T
    d=smin(ell(p,(-1.8,0,4.3),(9.2,7.1,7.0)),ell(p,(3.6,0,4.4),(4.9,5.5,5.2)),3)
    d=smax(d,-ell(q,(3.0,8.0,1.8),(3.6,1.9,3.4)),1.6)                                   # Schlaefengrube
    d=smin(d,tube(q,[(8.0,0,2.7),(7.9,2.6,3.1),(6.5,5.2,2.0),(5.9,5.7,.3)],[.7,.95,.85,.7],.6),.9)   # Brauen
    d=smin(d,ell(p,(5.0,0,-2.6),(3.7,3.3,3.4)),1.6)                                       # Oberkiefer
    d=smin(d,tube(q,[(6.7,2.9,-1.9),(6.0,5.2,-1.7),(3.4,6.6,-1.2),(0,6.9,-.8),(-2.0,6.3,-.6)],[1.1,1.15,.6,.5,.7],.6),.9)  # Jochbogen
    d=smin(d,tube(p,[(7.9,0,2.2),(8.6,0,.6),(9.6,0,-.7)],[.9,.65,.42],.4),.7)            # Nasenbein
    d=smin(d,ell(q,(-1.6,5.6,-2.2),(1.3,1.1,2.0)),1.)                                    # Warzenfortsatz
    d=smax(d,-smin(ell(q,(8.4,3.15,.55),(3.4,2.05,1.75),rot(0,0,14)@rot(12,0,0)),ell(q,(5.0,2.7,.5),(3.6,1.4,1.3)),.8),.55)  # Augenhoehlen
    d=smax(d,-U(ell(q,(9.0,.62,-2.6),(3.0,.78,1.15)),ell(p,(9.4,0,-1.5),(3.0,.75,1.2))),.35)                    # Nasenoeffnung
    d=smax(d,-ell(q,(6.2,4.6,-4.4),(2.0,1.6,1.7)),1.)                                    # hohle Wangen
    d=d+np.abs(noise(p,.55,3)+.6*noise(p,1.3,4))*F(-.10)+F(.05)
    s=np.abs(x-1.6+.35*noise(p,1.9,7)); d=np.where((z>5),d+.10*np.exp(-(s/.14)**2),d)   # Kranznaht
    c=np.abs(y-2.6-.3*(z-6)+.7*noise(p,.9,9));d=np.where((p[:,1]>0)&(z>4)&(x>2),d+.16*np.exp(-(c/.12)**2),d)       # Riss
    # Unterkiefer
    m=q-V(0,0,-jaw)
    j=tube(m,[(-.2,5.7,-1.2),(-.5,5.7,-4.4),(.4,5.4,-6.9),(3.4,4.3,-8.5),(6.4,2.4,-9.2),(7.5,.0,-9.3)],[.75,.95,1.15,1.05,1.05,1.1],.8)
    j=smin(j,tube(m,[(2.6,4.5,-7.4),(5.6,2.8,-7.9),(7.0,.0,-8.0)],[.75,.75,.75],.6),.7);j=smin(j,tube(m,[(-.4,5.7,-4),(1.9,5.4,-1.8)],[.8,.45],.3),.8)
    j=smin(j,ell(m,(7.9,.9,-9.6),(.9,1.1,.8)),.7)+F(.05)*noise(p,1.1,5)
    d=np.minimum(d,j)
    # Zaehne auf einem Bogen
    for zc,r0,off,hh in((-5.75,.0,0,1.05),(-7.05-jaw,-.35,.31,.95)):
        for k in range(7):
            a=(k+.5)*.235;tx=3.0+(5.1+r0)*np.cos(a)*1.0;ty=(3.45+r0*.6)*np.sin(a)*1.0
            w=.40 if k<2 else .36 if k==2 else .50
            t=ell(q,(tx,ty,zc+(.12 if k==2 else 0)*(1 if off==0 else -1)),(w*.85,w,hh*(1 if k<4 else .85)),rot(0,0,np.degrees(np.arctan2(ty,tx-3))))
            d=smin(d,t,.13)
    return d
def skull(o,s=.0108,R=None,jaw=0.):
    return lambda P: skull_cm((loc(P,o,R)/F(s)).astype(F),jaw)*F(s)
def vertebra(P,o,R,s=1.):
    q=loc(P,o,R)/F(s);b=np.abs(q)*V(1,1,1)
    d=smax(cyl(q,(0,0,-.011),(0,0,.011),.019,.004),-(ln(q[:,:2]-V(0,0))*0+F(.0)-F(1)),.001)
    d=smin(d,tube(q,[(-.012,0,0),(-.035,0,-.004),(-.058,0,-.018)],[.011,.007,.006],.004),.006)
    qq=q.copy();qq[:,1]=np.abs(qq[:,1]);return smin(d,tube(qq,[(-.015,.008,0),(-.022,.034,.002)],[.008,.006]),.006)*F(s)

# ---------- Platten in Sargform. Lokal: x quer, y hoch, z aussen ----------
def curved(q,R): 
    if not R: return q[:,0],q[:,1],q[:,2]
    return np.arctan2(q[:,0],q[:,2]+F(R))*F(R),q[:,1],np.sqrt(q[:,0]**2+(q[:,2]+F(R))**2)-F(R)
def plate(q,vs,th=.006,R=0,rim=.012,crease=.012,wear=.0018,dent=.002,seed=0,bulge=0.):
    """gibt (Platte, Randbeschlag)"""
    u,y,n=curved(q,R);d2=poly(u,y,vs);w=max(abs(v[0]) for v in vs)
    n=n-F(crease)*(1-np.minimum(np.abs(u)/w,1))-F(dent)*noise(q,14,seed);d2=d2+F(wear)*np.maximum(fbm(q,45,3,seed+3),-.1)*2
    if bulge: H_=max(v[1] for v in vs);n=n-F(bulge)*(1-np.minimum((y/F(H_))**2,1))
    body=slab(d2+F(.002),n,th/2,th*.3)
    body=np.maximum(body,-(np.maximum(np.abs(d2+F(rim*1.75))-F(.0014),np.abs(n-F(th/2))-F(.0014))))
    t=slab(np.abs(d2+F(rim/2))-F(rim/2),n,th/2+.0032,.0025)
    d3=d2-F(wear)*np.maximum(fbm(q,45,3,seed+3),-.1)*F(1.4);t=slab(np.abs(d3+F(rim/2))-F(rim/2),n,th/2+.0032,.0025)
    return body+F(.0003)*fbm(q,120,2,seed+5),t+F(.0004)*fbm(q,60,3,seed+6)
def rivets(q,pts,r,R=0,off=0.):
    u,y,n=curved(q,R);k=np.stack([u,y,n-F(off)],-1);d=None
    for p in pts: e=ell(k,(p[0],p[1],0),(r,r,r*.7));d=e if d is None else np.minimum(d,e)
    return d
def walk(vs,step,inset):
    """Punkte entlang des Umrisses, nach innen versetzt"""
    vs=np.asarray(vs,float);c=vs.mean(0);out=[]
    k=len(vs);cr=sum(vs[i][0]*vs[(i+1)%k][1]-vs[(i+1)%k][0]*vs[i][1] for i in range(k));sg=1 if cr>0 else -1
    for i in range(k):
        a,b=vs[i],vs[(i+1)%k];t=(b-a)/np.linalg.norm(b-a);nn=np.array([-t[1],t[0]])*sg;L=np.linalg.norm(b-a);m=max(1,int(round(L/step)))
        out+= [tuple(a+t*L*(j+.5)/m+nn*inset) for j in range(m)]
    return out
def crown2d(x,y,s):
    """Zeichen: geborstene Krone (s = halbe Breite)"""
    x=x/F(s);y=y/F(s);v=[(-.82,-.62),(.82,-.62),(.86,-.30),(1.0,.42),(.60,-.02),(.45,.62),(.17,.02),(0,.95),(-.17,.02),(-.45,.62),(-.60,-.02),(-.80,.12),(-.86,-.30)]
    d=poly(x,y,v)
    for c in((1.0,.50),(.45,.70),(0,1.05),(-.45,.70)): d=np.minimum(d,np.sqrt((x-F(c[0]))**2+(y-F(c[1]))**2)-F(.105))
    d=np.maximum(d,-(np.abs(y+F(.40))-F(.035)));return d*F(s)
def lid2d(x,y,w,h,t): return np.abs(poly(x,y,coffin(w,h)))-F(t)

# ---------- Kerzen, Wachs, Siegel ----------
def candles(P,cs,seed=0):
    """cs: (x,y,z,radius,hoehe). Gibt Wachs mit Laufspuren"""
    d=None;r=np.random.default_rng(seed)
    for x,y,z,a,h in cs:
        q=P-V(x,y,z);e=cyl(q,(0,0,-.004),(0,0,h),a,.003);e=smax(e,-ell(q,(0,0,h+a*.25),(a*.72,a*.72,a*.7)),.002)
        e=smin(e,ell(q,(0,0,0),(a*1.9,a*1.9,a*.55)),.006)
        for k in range(5):
            t=r.uniform(0,6.28);l=r.uniform(.35,.95)*h;c,s=np.cos(t)*a,np.sin(t)*a;e=smin(e,tube(q,[(c*.92,s*.92,h-.002),(c*1.06,s*1.06,h-l*.6),(c*1.1,s*1.1,h-l)],[a*.16,a*.17,a*.27]),.003)
        d=e if d is None else smin(d,e,.006)
    return d
def wicks(P,cs): return U(*[tube(P,[(x,y,z+h-.004),(x+.001,y,z+h+.007)],[.0014,.001]) for x,y,z,a,h in cs])
def flames(P,cs):
    r=None
    for x,y,z,a,h in cs:
        q=P-V(x,y,z+h+.004+a*1.35);t=np.clip(q[:,2]/F(a*1.9)+.5,0,1);w=F(a*.62)*np.sqrt(np.maximum(t*(1-t)**1.6*3.6,1e-4));e=np.maximum(ln(q[:,:2])-w,np.abs(q[:,2])-F(a*1.9))*F(.6)
        r=e if r is None else np.minimum(r,e)
    return r
def seal(q,r=.022,seed=0):
    """Wachssiegel, lokal z aussen"""
    a=np.arctan2(q[:,1],q[:,0]);rr=np.sqrt(q[:,0]**2+q[:,1]**2);w=F(r)*(1+.09*np.sin(a*5+seed)+.05*np.sin(a*9+seed*2))
    d=slab(rr-w,q[:,2],.0022)-F(.0022);d=smax(d,-slab(rr-F(r*.74),q[:,2]-F(.005),.0035),.0015)
    return smin(d,slab(crown2d(q[:,0],q[:,1]+F(r*.12),r*.42),q[:,2]-F(.0015),.0022),.001)
def strip_paper(w,L,seed=0,n=60):
    """Pergamentstreifen, haengt nach -y"""
    u=np.linspace(-w/2,w/2,10);t=np.linspace(0,1,n);U_,T=np.meshgrid(u,t,indexing='ij');X=np.stack([U_+.004*np.sin(T*5+seed),-T*L,.006*np.sin(T*7+seed)+.004*T*np.cos(U_*90)],-1).astype(F)
    m=T<.97-.10*np.abs(noise(np.stack([U_*0+U_,0*T,0*T],-1).astype(F),120,seed));return sheet(X,m,.0009)

# ---------- Knochenhand. Lokal: x Handgelenk->Knoechel, y Griffachse (Daumen +y), z Handinnenseite ----------
def fist(q,s=1.,g=.016,fat=1.):
    q=q/F(s);d=ell(q,(.010,0,0),(.017,.023,.013));c=V(.078,0,.026)
    for i,y in enumerate((.034,.0115,-.011,-.032)):
        k=(1.,1.04,1.,.90)[i];r=.0068*fat*k;R=g+r*1.05
        kn=(c[0]-.006,y,c[2]-R*1.25);pts=[kn]+[(c[0]+R*np.cos(a)*1.08,y*.97,c[2]+R*np.sin(a)*1.08) for a in np.radians((-28,48,125))]
        d=smin(d,tube(q,[(.018,y*.55,0),lerp(np.array((.018,y*.55,0)),np.array(kn),.5),kn],[r*1.05,r*.72,r*1.2],.004),.006)
        for a,b in zip(pts[:-1],pts[1:]):
            m=lerp(np.array(a),np.array(b),.5);d=smin(d,tube(q,[a,m,b],[r*1.12,r*.74,r*1.0]),.0022)
    d=smin(d,tube(q,[(.014,.020,.006),(.040,.047,.014)],[.0085*fat,.0085*fat]),.005);R=g+.008
    d=smin(d,tube(q,[(.040,.047,.014),(.066,.048,.026+R*.9),(.092,.036,.030+R*.9)],[.0088*fat,.0078*fat,.0066*fat]),.003)
    return d*F(s)
def hand_frame(x,y,palm):
    """x: Richtung Unterarm->Knoechel, y: Griffachse, palm: grobe Richtung der Innenseite. Auch gespiegelt erlaubt"""
    y=norm(y);x=np.asarray(x,F);x=norm(x-y*(x@y));z=np.cross(x,y);z=z if z@np.asarray(palm,F)>0 else -z;return np.stack([x,y,z],-1).astype(F)
def rings(P,a,b,r,n,w=.004,jit=.3,seed=0):
    """Wickel um einen Knochen"""
    a=np.asarray(a,F);b=np.asarray(b,F);L=np.linalg.norm(b-a);t=(b-a)/L;q=P-a;z=q@t;rad=ln(q-z[:,None]*t);k=np.round(z/L*n);k=np.clip(k,0,n);ph=noise(np.stack([k*3.3+seed,k*0,k*0],-1).astype(F),1.)
    e=q-z[:,None]*t;s=np.cross(t,(.3,1,.2));s=s/np.linalg.norm(s);zz=z-k*F(L/n)-(e@s.astype(F))*jit*ph*3;return np.sqrt(np.maximum(np.abs(rad-F(r)-F(.001)*ph)-F(w*.25),0)**2+np.maximum(np.abs(zz)-F(L/n*.42),0)**2)-F(w*.5)

# ---------- Koerperteile und Stoff, fuer alle Figuren ----------
def profil(ZT,AT,BT,folds=.012):
    """Rumpf aus Halbachsen AT (vorn) und BT (seitlich) ueber der Hoehe ZT. Gibt torso(P, o) zurueck, o = Abstand nach aussen"""
    def torso(P,o=0.):
        z=P[:,2];a=np.interp(z,ZT,AT).astype(F)+F(o);b=np.interp(z,ZT,BT).astype(F)+F(o);r=np.sqrt((P[:,0]/a)**2+(P[:,1]/b)**2+1e-9)
        return (r-1-F(folds)*np.sin(np.arctan2(P[:,1],P[:,0])*9)*sstep(ZT[4],ZT[1],z))*np.minimum(a,b)
    return torso
def arm_bones(P,s,e,w):
    n=norm(V(*w)-V(*e));sd=norm(np.cross(n,(0,0,1)));d=longbone(P,s,e,.0135,2.0,1.9,(1,0,0))
    a=V(*e)+n*.018;b=V(*w)-n*.006;return U(d,longbone(P,a+sd*.012,b+sd*.013,.0088,1.5,1.6,bow=sd*.006),longbone(P,a-sd*.012,b-sd*.012,.0082,1.8,1.4,bow=-sd*.006))
def wraps(P,s,e,w): s,e,w=V(*s),V(*e),V(*w);return U(rings(P,lerp(s,e,.55),lerp(s,e,.86),.0225,5,.006,.35,1),rings(P,lerp(e,w,.70),lerp(e,w,.95),.0265,4,.005,.35,2))
FR=rot(0,0,16)
def boot(P,an=(-.015,.165),s=1.):
    """Eisenschuh links, Knoechel ueber an"""
    q=(P-V(an[0]-.005,an[1],0))@FR/F(s);x,y,z=q.T;top=np.interp(x,[-.07,-.02,.04,.11,.18,.215],[.105,.125,.100,.066,.044,.026]).astype(F);w=np.interp(x,[-.075,-.03,.05,.12,.175,.215],[.036,.048,.055,.060,.046,.008]).astype(F)
    lam=(x+.0)/.036;fr=lam-np.floor(lam);st=F(.0045)*fr*(x>.0);top=top+st;w=w+st
    d=smax(np.abs(y)-w*np.sqrt(np.clip(1-(np.clip(z/top,0,1))**2.6*.72,0.05,1)),z-top+np.abs(y)*F(.42),.014);return smax(smax(d,-(z-F(.004)),.004),smax(-x-F(.072),x-F(.215),.01),.012)*F(.72*s)+F(.0012)*fbm(P,40,3)
def rag(nu,nv,seed,side=.05,bot=.16,holes=.60):
    U_,T=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');p=np.stack([U_*4,T*0,T*0],-1).astype(F);q=np.stack([U_*6,T*9,T*0],-1).astype(F)
    m=T<1-bot*(.5+.5*noise(p,1.1,seed)+.35*noise(p,4.5,seed+1)).clip(0,1)-.012*np.abs(noise(p,22,seed+2));e=np.minimum(U_,1-U_);m&=e>side*np.maximum(noise(q,.7,seed+3),0)*T
    return m&~((fbm(q,.75,3,seed+4)>holes)&(T>.35))
def finish(Y,k,seed):
    Z=upgrid(Y,max(2,round(k/DETAIL)));n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));return Z+n*(.0016*fbm(Z,38,3,seed))[...,None]
def cloth(X,pin,col,k,seed,th=.0030,**kw):
    r={a:kw.pop(a) for a in('side','bot','holes') if a in kw};Z=finish(drape(X,pin,col,seed=seed,**kw),k,seed);return sheet(Z,rag(Z.shape[0],Z.shape[1],seed,**r),th)
def g2(nu,nv): return np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij')
