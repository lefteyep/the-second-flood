"""Formen-Baukasten der Untoten: Abstandsfunktionen (SDF) in numpy -> dichte Netze.
Meter, Z oben, Figur blickt nach +X, linke Seite ist +Y. Kein bpy noetig (ausser drape)."""
import numpy as np, hashlib, os, pickle, inspect, time
from skimage.measure import marching_cubes
F=np.float32
def V(*a): return np.array(a,dtype=F)
def norm(v): v=np.asarray(v,F); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def lerp(a,b,t): return a+(b-a)*t
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

# ---------- Rauschen ----------
def _h(ix,iy,iz,s):
    n=(ix.astype(np.uint32)*np.uint32(374761393)+iy.astype(np.uint32)*np.uint32(668265263)
       +iz.astype(np.uint32)*np.uint32(2147483647)+np.uint32(s*1274126177&0xffffffff))
    n=(n^(n>>np.uint32(13)))*np.uint32(1274126177); n^=n>>np.uint32(16)
    return n
def noise(P,f=1.0,seed=0):
    """Wertrauschen, etwa -1..1"""
    p=P*F(f)+F(101.3+seed*17.17); i=np.floor(p).astype(np.int32); w=p-i; w=w*w*w*(w*(w*6-15)+10)
    out=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                h=(_h(i[...,0]+dx,i[...,1]+dy,i[...,2]+dz,seed)&np.uint32(0xffff)).astype(F)/F(32767.5)-1
                out=out+h*(w[...,0] if dx else 1-w[...,0])*(w[...,1] if dy else 1-w[...,1])*(w[...,2] if dz else 1-w[...,2])
    return out
def fbm(P,f=1.0,o=4,seed=0,g=0.5):
    r=0;a=1.;t=0
    for k in range(o): r=r+a*noise(P,f*2**k,seed+k); t+=a; a*=g
    return r/t
def cells(P,f=1.0,seed=0):
    """Abstand zum naechsten und zweitnaechsten Zellpunkt (fuer Risse, Steine)"""
    p=P*F(f)+F(57.7+seed*9.1); i=np.floor(p).astype(np.int32); w=p-i
    d1=np.full(p.shape[:-1],9,F); d2=d1.copy()
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                a,b,c=i[...,0]+dx,i[...,1]+dy,i[...,2]+dz
                q=np.stack([(_h(a,b,c,seed+k)&np.uint32(0xffff)).astype(F)/65535 for k in(1,2,3)],-1)+V(dx,dy,dz)-w
                d=np.sqrt((q*q).sum(-1)); n=np.minimum(d,d1); d2=np.where(d<d1,d1,np.minimum(d2,d)); d1=n
    return d1,d2

# ---------- Verknuepfungen ----------
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*F(.25)
def smax(a,b,k): return -smin(-a,-b,k)
def U(*d):
    r=d[0]
    for x in d[1:]: r=np.minimum(r,x)
    return r
def SU(k,*d):
    r=d[0]
    for x in d[1:]: r=smin(r,x,k)
    return r

# ---------- Grundkoerper ----------
def ln(p): return np.sqrt((p*p).sum(-1))
def sph(P,c,r): return ln(P-V(*c))-F(r)
def rot(ax=0,ay=0,az=0):
    """Drehmatrix in Grad; Spalten sind die lokalen Achsen"""
    a,b,c=np.radians([ax,ay,az]); ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c)
    X=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]);Y=np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]]);Z=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])
    return (Z@Y@X).astype(F)
def loc(P,o,R=None): q=P-V(*o); return q if R is None else q@R
def ell(P,c,r,R=None):
    q=loc(P,c,R); r=V(*r); k0=ln(q/r); k1=ln(q/(r*r)); return k0*(k0-1)/(k1+F(1e-9))
def box(P,c,h,r=0.,R=None):
    q=np.abs(loc(P,c,R))-V(*h)+F(r); return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-F(r)
def cap(P,a,b,ra,rb=None):
    a=V(*a);b=V(*b);rb=ra if rb is None else rb; ab=b-a; t=np.clip((P-a)@ab/(ab@ab),0,1)
    return ln(P-a-t[...,None]*ab)-lerp(F(ra),F(rb),t)
def tube(P,pts,rad,k=0.0):
    rad=np.broadcast_to(rad,(len(pts),)); r=None
    for i in range(len(pts)-1):
        d=cap(P,pts[i],pts[i+1],rad[i],rad[i+1]); r=d if r is None else (smin(r,d,k) if k else np.minimum(r,d))
    return r
def cyl(P,a,b,r,rnd=0.):
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);n=(b-a)/L; q=P-(a+b)/2; z=q@n; rr=ln(q-z[...,None]*n)
    dx=rr-F(r)+F(rnd); dz=np.abs(z)-F(L/2)+F(rnd)
    return np.minimum(np.maximum(dx,dz),0)+np.sqrt(np.maximum(dx,0)**2+np.maximum(dz,0)**2)-F(rnd)
def torus(q,R,r): return np.sqrt((np.sqrt(q[...,0]**2+q[...,1]**2)-F(R))**2+q[...,2]**2)-F(r)
def poly(x,y,vs):
    """Abstand zu einem Vieleck in der Ebene"""
    vs=np.asarray(vs,F); n=len(vs); d=np.full(x.shape,1e9,F); s=np.ones(x.shape,bool)
    for i in range(n):
        a=vs[i];b=vs[i-1]; ex,ey=b-a; wx=x-a[0]; wy=y-a[1]
        t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1); d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2)
        c1=y>=a[1];c2=y<b[1];c3=ex*wy>ey*wx; f=(c1&c2&c3)|(~c1&~c2&~c3); s^=f
    return np.where(s,1,-1)*np.sqrt(d)
def slab(d2,z,h,ch=0.):
    """Flaeche d2 auf halbe Dicke h gebracht, Kanten mit Fase ch"""
    dz=np.abs(z)-F(h); d=np.minimum(np.maximum(d2,dz),0)+np.sqrt(np.maximum(d2,0)**2+np.maximum(dz,0)**2)
    return np.maximum(d,(d2+dz+F(ch))*F(.7071)) if ch else d
def coffin(w,h,top=.62,bot=.55,sh=.30):
    """Sargdeckel-Umriss: Breite w an der Schulter, Hoehe h, Mitte bei 0. sh = Lage der Schulter von oben"""
    a=w/2; return [(-a*top,h/2),(-a,h/2-h*sh),(-a*bot,-h/2),(a*bot,-h/2),(a,h/2-h*sh),(a*top,h/2)]
def bend(P,R):
    """Biegt eine Platte um die Z-Achse: gibt (Bogenlaenge, z, Abstand nach aussen)"""
    r=np.sqrt(P[...,0]**2+P[...,1]**2); a=np.arctan2(P[...,1],P[...,0]); return a*F(R),P[...,2],r-F(R)
def longbone(P,a,b,r,h0=1.9,h1=1.8,side=(0,1,0),bow=(0,0,0)):
    """Roehrenknochen mit Gelenkkoepfen"""
    a=V(*a);b=V(*b);n=norm(b-a);s=V(*side);s=norm(s-n*(s@n));m=(a+b)/2+V(*bow)
    d=tube(P,[a,lerp(a,m,.5),m,lerp(m,b,.5),b],[r*1.15,r*.9,r*.82,r*.9,r*1.15],r*.6)
    for c,q in((a,h0),(b,h1)):
        for k in(-1,1): d=smin(d,ell(P,c+s*k*r*.75*q/1.8,(r*q*.62,)*3),r*.9)
    return d+fbm(P,60,3)*F(r*.05)

# ---------- Netz aus SDF ----------
def mesh(fn,lo,hi,h,slack=0.0):
    lo=np.asarray(lo,F);hi=np.asarray(hi,F);B=8
    nb=np.maximum(np.ceil((hi-lo)/(h*B)).astype(int),1); n=nb*B+1
    ax=[lo[i]+h*B*(np.arange(nb[i])+.5) for i in range(3)]
    C=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3).astype(F)
    dc=np.concatenate([fn(c) for c in np.array_split(C,max(1,len(C)//60000))]).astype(F)
    keep=np.abs(dc)<h*B*.87*1.7+slack
    vol=np.repeat(np.repeat(np.repeat(np.where(dc>0,F(1),F(-1)).reshape(nb),B,0),B,1),B,2)
    vol=np.pad(vol,((0,1),)*3,mode='edge')
    g=np.stack(np.meshgrid(*[np.arange(B+1)]*3,indexing='ij'),-1).reshape(-1,3)
    idx=np.stack(np.unravel_index(np.nonzero(keep)[0],nb),-1)*B
    for ch in np.array_split(idx,max(1,len(idx)//400)):
        if not len(ch): continue
        I=(ch[:,None]+g[None]).reshape(-1,3); vol[I[:,0],I[:,1],I[:,2]]=fn(lo+I.astype(F)*F(h))
    v,f,_,_=marching_cubes(vol,0.,gradient_direction='ascent',allow_degenerate=False)
    return (v*h+lo).astype(F),f[:,::-1].astype(np.int32).copy()
def grad(fn,P,e=1e-3):
    return norm(np.stack([fn(P+V(*o)*e)-fn(P-V(*o)*e) for o in((1,0,0),(0,1,0),(0,0,1))],-1))
def shoot(fn,o,d,tmax=.6,n=70):
    """Von innen nach aussen bis zur Oberflaeche"""
    t=np.linspace(0,tmax,n,dtype=F); Q=o[:,None]+d[:,None]*t[None,:,None]; s=fn(Q.reshape(-1,3)).reshape(len(o),n)
    k=n-1-np.argmax(s[:,::-1]<0,1); k=np.clip(k,0,n-2); a=s[np.arange(len(o)),k];b=s[np.arange(len(o)),k+1]
    return o+d*(t[k]+(t[1]-t[0])*np.clip(-a/(b-a+1e-9),0,1))[:,None]

# ---------- Netze zusammensetzen ----------
def join(ms):
    v=[];f=[];n=0
    for a,b in ms: v.append(a);f.append(b+n);n+=len(a)
    return np.concatenate(v),np.concatenate(f)
def place(m,o,R=None,s=1.): v=m[0]*F(s); return ((v if R is None else v@np.asarray(R,F).T)+V(*o)).astype(F),m[1]
def basis(z,up=(0,0,1)):
    """Matrix mit Spalten x (quer), y (hoch), z (nach aussen)"""
    z=norm(z);u=np.asarray(up,F);x=norm(np.cross(u,z));return np.stack([x,np.cross(z,x),z],-1).astype(F)
def resample(pts,step):
    pts=np.asarray(pts,F);s=np.r_[0,np.cumsum(ln(np.diff(pts,axis=0)))];n=max(2,int(round(s[-1]/step))+1)
    t=np.linspace(0,s[-1],n);return np.stack([np.interp(t,s,pts[:,i]) for i in range(3)],-1).astype(F)
def sag(a,b,d,n=30):
    t=np.linspace(0,1,n)[:,None];p=lerp(V(*a),V(*b),t);p[:,2]-=(4*d*t*(1-t))[:,0];return p.astype(F)
def chain(pts,L=.022,w=.0032,seed=0):
    """Kettenglieder entlang einer Linie"""
    def fn(q): x=np.maximum(np.abs(q[...,0])-F(L*.28),0); return torus(np.stack([x,q[...,1],q[...,2]],-1),L*.32,w)
    e=L*.72; lk=mesh(fn,(-e,-e*.7,-w*2),(e,e*.7,w*2),w*.5); p=resample(pts,L*.80); r=np.random.default_rng(seed); out=[]
    for i in range(len(p)-1):
        t=norm(p[i+1]-p[i]);s=norm(np.cross(t,(0.13,.21,.97) if abs(t[2])<.9 else (1,.1,0)));u=np.cross(t,s)
        a=np.radians((45 if i%2 else -45)+r.uniform(-14,14));y=s*np.cos(a)+u*np.sin(a);out.append(place(lk,(p[i]+p[i+1])/2,np.stack([t,y,np.cross(t,y)],-1)))
    return join(out)
def shingle(fn,rows,scale,pitch,tilt=12,keep=None,axis=lambda z:(0,0),seed=0,lift=.002,arc=(-180,180)):
    """Setzt Schuppen reihenweise auf einen Koerper. scale: Netz, x quer, y hoch, z aussen"""
    r=np.random.default_rng(seed);out=[]
    for j,z in enumerate(rows):
        cx,cy=axis(z); a0=np.linspace(np.radians(arc[0]),np.radians(arc[1]),721); D=np.stack([np.cos(a0),np.sin(a0),0*a0],-1).astype(F)
        S=shoot(fn,np.tile(V(cx,cy,z),(721,1)),D); s=np.r_[0,np.cumsum(ln(np.diff(S,axis=0)))]
        n=int(round(s[-1]/pitch)); t=(np.arange(n)+(.5 if j%2 else 0))*s[-1]/n
        P=np.stack([np.interp(t,s,S[:,i]) for i in range(3)],-1).astype(F); N=grad(fn,P,.006)
        for p,m in zip(P,N):
            if keep is not None and not keep(p,r): continue
            R=basis(m)@rot(tilt+r.normal(0,2.5),r.normal(0,2),r.normal(0,2.5)); out.append(place(scale,p+m*lift,R,r.uniform(.95,1.05)))
    return join(out)
def sheet(X,mask=None,thick=.003):
    """Tuch aus einem Punktgitter X[nu,nv,3]; mask waehlt sichtbare Felder"""
    nu,nv=X.shape[:2]; I=np.arange(nu*nv).reshape(nu,nv); a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]
    ok=np.ones(a.shape,bool) if mask is None else mask[:-1,:-1]&mask[1:,1:]&mask[1:,:-1]&mask[:-1,1:]
    q=np.stack([a,b,c,d],-1)[ok]; N=norm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1))).reshape(-1,3); v=X.reshape(-1,3)
    f=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); m=len(v)
    e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); key=np.sort(e,1); _,inv,ct=np.unique(key,axis=0,return_inverse=True,return_counts=True)
    r=e[ct[inv.ravel()]==1]
    ff=np.concatenate([f,f[:,::-1]+m,np.stack([r[:,1],r[:,0],r[:,0]+m],-1),np.stack([r[:,1],r[:,0]+m,r[:,1]+m],-1)])
    vv=np.concatenate([v+N*thick/2,v-N*thick/2]); u=np.unique(ff); mp=np.zeros(len(vv),int); mp[u]=np.arange(len(u))
    return vv[u].astype(F),mp[ff].astype(np.int32)
def upgrid(X,k):
    from scipy.ndimage import zoom
    nu,nv=X.shape[:2]; return np.stack([zoom(X[...,i],((nu-1)*k+1)/nu if 0 else (((nu-1)*k+1)/nu,((nv-1)*k+1)/nv),order=3,mode='nearest',grid_mode=False) for i in range(3)],-1).astype(F)
def baked(fn,lo,hi,h=.010):
    """SDF auf ein Gitter gelegt, fuer schnelle Kollision"""
    from scipy.ndimage import map_coordinates
    lo=V(*lo);n=np.ceil((V(*hi)-lo)/h).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3).astype(F)
    v=np.concatenate([fn(c) for c in np.array_split(g,max(1,len(g)//60000))]).reshape(n)
    return lambda P:map_coordinates(v,((P-lo)/h).T,order=1,mode='nearest').astype(F)
def drape(X,pin,col,steps=260,iters=12,wind=(0,0,0),bendk=.10,damp=.985,fric=.35,closed=False,floor=.01,seed=0,gust=.5):
    """Stoff rechnen (Position Based Dynamics) mit SDF als Koerper. X[nu,nv,3], pin 0..1, col: SDF"""
    X=X.astype(F).copy();P=X.copy();Q=X.copy();w=(1-np.clip(pin,0,1)).astype(F)[...,None];nu,nv=X.shape[:2];C=[]
    def add(du,dv,k):
        a=[(i,j) for i in range(nu-du) for j in range(max(0,-dv),nv-max(0,dv))];a=np.array(a);c=((a[:,0]//max(du,1))%2 if du else (a[:,1]//dv)%2)
        for q in(0,1):
            b=a[c==q];I=b[:,0]*nv+b[:,1];J=(b[:,0]+du)*nv+b[:,1]+dv;x=X.reshape(-1,3);C.append((I,J,ln(x[J]-x[I])[:,None],F(k)))
    add(1,0,1);add(0,1,1);add(1,1,.35);add(1,-1,.35);add(2,0,bendk);add(0,2,bendk)
    if closed: I=np.arange(nv);J=(nu-1)*nv+I;C.append((I,J,np.zeros((nv,1),F),F(1)))
    p=P.reshape(-1,3);q=Q.reshape(-1,3);W=w.reshape(-1,1);pp=X.reshape(-1,3);dt=1/60.;g=V(0,0,-9.81)*dt*dt*.35;wd=V(*wind)*dt*dt*.35
    for st in range(steps):
        v=(p-q)*F(damp);q=p.copy();gu=1+gust*noise(p+V(0,0,st*.01),3.,seed)[:,None] if any(wind) else 0
        p=p+(v+g+wd*gu)*W
        for it in range(iters):
            for I,J,L,k in C:
                d=p[J]-p[I];l=ln(d)[:,None]+F(1e-9);wi,wj=W[I],W[J];s=wi+wj;c=np.where(s>0,k*(l-L)/(l*np.maximum(s,F(1e-6))),0)*d;p[I]+=c*wi;p[J]-=c*wj
            if it%4==3:
                e=col(p);m=(e<0)&(W[:,0]>0)
                if m.any(): m=np.nonzero(m)[0];n=grad(col,p[m],.006);p[m]-=n*e[m][:,None];t=p[m]-q[m];p[m]-=(t-n*(t*n).sum(-1,keepdims=True))*F(fric)
                p[:,2]=np.maximum(p[:,2],F(floor))
    return p.reshape(nu,nv,3)

# ---------- Teile sammeln, parallel rechnen, zwischenspeichern ----------
class Fig:
    def __init__(s,name): s.name=name;s.jobs=[]
    def part(s,name,mat,bone,**kw):
        def d(fn): s.jobs.append((name,mat,bone,fn));return fn
        return d
    def sdf(s,name,mat,bone,lo,hi,h,slack=0.):
        def d(fn): s.jobs.append((name,mat,bone,lambda:mesh(fn,lo,hi,h*DETAIL,slack)));return fn
        return d
    def build(s,procs=int(os.environ.get("PROCS","3")),only=None):
        import multiprocessing as mp
        global _J;_J=[j for j in s.jobs if only is None or j[0] in only]
        with mp.get_context('fork').Pool(procs,maxtasksperchild=1) as p: r=p.map(_run,range(len(_J)),chunksize=1)
        for j,(m,t) in zip(_J,r): print(f'  {j[0]:18s}{len(m[1]):9d} Dreiecke {t:5.1f}s')
        return [(j[0],j[1],j[2],m) for j,(m,t) in zip(_J,r)]
DETAIL=float(os.environ.get('DETAIL','1'))
def _run(i): t=time.time();return _J[i][3](),time.time()-t
def mirror(m): return m[0]*V(1,-1,1),m[1][:,::-1].copy()
