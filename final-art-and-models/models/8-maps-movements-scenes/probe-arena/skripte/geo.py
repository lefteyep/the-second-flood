"""Steine, Felsen, Laub als Netze (numpy -> Blender). Meissel-Methode: Koerper wird mit Ebenen zugeschnitten, dann verwittert."""
import numpy as np, bpy
from nz import *
LOW=False
def NS(a,b): return b if LOW else a
def cube(n):
    """verschweisster unterteilter Wuerfel -1..1"""
    g=np.linspace(-1,1,n+1); a,b=np.meshgrid(g,g,indexing='ij'); o=np.ones_like(a); P=[];F=[];k=0
    q=np.arange((n+1)**2).reshape(n+1,n+1); fq=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4)
    for ax in range(3):
        for s in (1,-1):
            v=[None]*3; v[ax]=o*s; v[(ax+1)%3]=a; v[(ax+2)%3]=b; P.append(np.stack(v,-1).reshape(-1,3)); F.append((fq if s>0 else fq[:,::-1])+k); k+=(n+1)**2
    P=np.concatenate(P); F=np.concatenate(F); key=np.round((P+1)*n/2).astype(np.int64); key=key[:,0]*(n+2)**2+key[:,1]*(n+2)+key[:,2]
    _,i,inv=np.unique(key,return_index=True,return_inverse=True)
    return P[i].astype(np.float32),inv.ravel()[F]
def vn(p,f):
    n=np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]]); r=np.zeros_like(p)
    for k in range(4): np.add.at(r,f[:,k],n)
    return r/(np.linalg.norm(r,axis=1,keepdims=True)+1e-9)
def block(size,seed,n=20,wear=.05,chips=5,rough=.012):
    n=NS(n,3 if n<=24 else 4) if n>5 else n
    """behauener Quader, size = Kantenlaengen"""
    r=np.random.default_rng(seed); p,f=cube(n); h=np.array(size,np.float32)/2; w=min(wear,h.min()*.6)
    p=np.sign(p)*np.abs(p)**.85*h; q=np.clip(p,-(h-w),h-w); d=p-q; l=np.linalg.norm(d,axis=1,keepdims=True); p=np.where(l>1e-6,q+d/np.maximum(l,1e-6)*np.minimum(l,w),p)
    for _ in range(chips):  # abgeschlagene Ecken und Kanten
        a=np.sign(r.normal(size=3))*r.uniform(.25,1,3); 
        if r.random()<.6: a[r.integers(3)]*=.08
        a/=np.linalg.norm(a); s=(np.abs(a)*h).sum(); k=s-r.uniform(.25,1.)*h.min()*.42; e=p@a-k; e=e+fbm3(p*9+seed,2,seed)*.02; p=p-np.maximum(e,0)[:,None]*a
    N=vn(p,f); p=p+N*(fbm3(p*2.6+seed*3.1,3,seed)*rough*1.6+fbm3(p*11+seed,3,seed+5)*rough*.7)[:,None]; return (p.astype(np.float32),f)+cubeuv(n,h)
def rock(size,seed,n=56,cuts=16,column=False,flat=.8,rough=.05):
    n=NS(n,13 if column else 8)
    r=np.random.default_rng(seed); p,f=cube(n); h=np.array(size,np.float32)/2; k=7 if column else 3; p=p/(np.abs(p)**k).sum(1,keepdims=True)**(1/k)*h*(1.0 if column else 1.12)
    A=[]
    for k in range(cuts):
        t=r.uniform(0,2*np.pi); z=r.normal(.02,.07) if column else r.uniform(-.7,.9); a=np.array([np.cos(t),np.sin(t),z]); A.append((a/np.linalg.norm(a),r.uniform(.66,.98)))
    a=np.array([r.normal(0,.10),r.normal(0,.10),1.]); A.append((a/np.linalg.norm(a),flat))
    for k in range(3 if column else 2):
        t=r.uniform(0,2*np.pi); a=np.array([np.cos(t),np.sin(t),r.uniform(.8,1.5)]); A.append((a/np.linalg.norm(a),r.uniform(.72,.88) if not column else r.uniform(.86,.95)))
    m=h.min(); 
    for a,d in A:
        s=np.linalg.norm(a*h); e=p@a-s*d+fbm3(p*(1.1/m)+seed+7*d,3,seed)*m*.05; p=p-np.maximum(e,0)[:,None]*a
    N=vn(p,f)
    # Schichten und Spalten
    u=p*(.9/m)+seed; crack=np.abs(noise3(u*np.array([1.6,1.6,.35])+3,seed+2)); lay=np.abs(noise3(u*np.array([.35,.35,2.2])+9,seed+3))
    side=1-np.clip(N[:,2],0,1); g=-(1-sm(0,.09,crack))*.07*m-(1-sm(0,.07,lay))*.045*m*side
    # facettierte Bruchflaechen
    st=fbm3(u*2.4,3,seed+4); st=np.round(st*4)/4*.6+st*.4
    p=p+N*(g+st*.06*m*side+fbm3(u*2.2,4,seed+6)*rough*m+fbm3(u*9,3,seed+8)*rough*.32*m)[:,None]; return (p.astype(np.float32),f)+cubeuv(n,h,.45 if column else None)
def mesh(name,p,f,uv=None,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); k=f.shape[1]; me.vertices.add(len(p)); me.vertices.foreach_set('co',np.asarray(p,np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); 
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None: me.uv_layers.new(name='UV').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    me.update(); me.validate(); 
    if mat: me.materials.append(mat)
    return me
def join(parts):
    P=[];F=[];U=[];I=[];k=0;c=0
    for q in parts:
        P.append(q[0]);F.append(q[1]+k);k+=len(q[0])
        if len(q)>2: U.append(q[2]);I.append(q[3]+c);c+=q[3].max()+1
    return (np.concatenate(P),np.concatenate(F))+((np.concatenate(U),np.concatenate(I)) if U else ())
def xf(pf,loc=(0,0,0),rz=0,rx=0,ry=0,s=1):
    p,f=pf[:2]; c,n=np.cos,np.sin
    X=np.array([[1,0,0],[0,c(rx),-n(rx)],[0,n(rx),c(rx)]]);Y=np.array([[c(ry),0,n(ry)],[0,1,0],[-n(ry),0,c(ry)]]);Z=np.array([[c(rz),-n(rz),0],[n(rz),c(rz),0],[0,0,1]])
    return ((p*np.asarray(s))@(Z@Y@X).T.astype(np.float32)+np.array(loc,np.float32),f)+tuple(pf[2:])
def lathe(prof,seg=28,rough=.006,seed=0,sq=0):
    """Drehkoerper aus (r,z); sq>0 macht ihn eckig"""
    pr=np.array(prof,float); t=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]); m=len(pr) if seg==6 else max(12,int(t[-1]/.03)) if not LOW else max(len(pr),int(t[-1]/.11)); seg=seg if not LOW or seg<=9 else 10; s=t if m==len(pr) else np.linspace(0,t[-1],m); r=np.interp(s,t,pr[:,0]); z=np.interp(s,t,pr[:,1])
    a=np.arange(seg)/seg*2*np.pi; p=np.stack([np.outer(r,np.cos(a)),np.outer(r,np.sin(a)),np.repeat(z[:,None],seg,1)],-1).reshape(-1,3).astype(np.float32)
    i=np.arange(m-1)[:,None]*seg+np.arange(seg)[None]; j=np.arange(m-1)[:,None]*seg+(np.arange(seg)[None]+1)%seg; f=np.stack([i,j,j+seg,i+seg],-1).reshape(-1,4)
    if rough: p=p+vn(p,f)*(fbm3(p*9+seed,3,seed)*rough)[:,None]
    return (p.astype(np.float32),f)+stripuv(s,max(pr[:,0].max()*.75,.05)*2*np.pi,seg)
def stripuv(s,w,seg):
    m=len(s); u=np.arange(seg)/seg*w; U0,V0=np.meshgrid(u,s); d=w/seg; q=np.stack([np.stack([U0[:-1],V0[:-1]],-1),np.stack([U0[:-1]+d,V0[:-1]],-1),np.stack([U0[:-1]+d,V0[1:]],-1),np.stack([U0[:-1],V0[1:]],-1)],2)
    return q.reshape(-1,4,2).astype(np.float32),np.zeros((m-1)*seg,int)
def gear(R,teeth,th,hole=.62,spokes=6):
    """Zahnrad in der xy-Ebene als Hoehenfeldkranz"""
    seg=teeth*8; a=np.arange(seg)/seg*2*np.pi; ph=(np.arange(seg)%8); out=np.where((ph>=2)&(ph<=5),R*1.11,R*.985); P=[];F=[]
    prof=[(hole*R,-1),(hole*R,1),(hole*R+.05*R,1.12),(R*.86,1.12),(R*.88,.82),(None,.82),(None,-1)]
    p=[]
    for r,z in prof:
        rr=out if r is None else np.full(seg,r); p.append(np.stack([rr*np.cos(a),rr*np.sin(a),np.full(seg,z*th/2)],-1))
    m=len(prof); p=np.concatenate(p); i=np.arange(m)[:,None]*seg+np.arange(seg)[None]; j=np.arange(m)[:,None]*seg+(np.arange(seg)[None]+1)%seg; k=(np.arange(m)[:,None]+1)%m*seg
    f=np.stack([i,i-np.arange(m)[:,None]*seg+k,j-np.arange(m)[:,None]*seg+k,j],-1).reshape(-1,4); sv=np.concatenate([[0],np.cumsum([th,.05*R,.8*R*0+.33*R,.1*R,.2*R,th,.4*R])]); u8,_=stripuv(sv,R*2*np.pi*.8,seg); parts=[(p.astype(np.float32),f,u8,np.zeros(len(f),int))]
    for s in range(spokes):
        parts.append(xf(block((R*.52,R*.13,th*.7),s,NS(8,3),.03,2,.004),(R*.40*np.cos(s/spokes*6.283),R*.40*np.sin(s/spokes*6.283),0),rz=s/spokes*6.283))
    parts.append(lathe([(0.001,th*.95),(R*.1,th*.95),(R*.15,th*.7),(R*.17,th*.6),(R*.25,th*.55),(R*.25,-th*.5),(0.001,-th*.5)],24,.0)); return join(parts)
def cubeuv(n,h,fold=None):
    """UV je Flaechenecke in Metern und Inselnummer, passend zu cube(n)"""
    g=np.linspace(-1,1,n+1); a,b=np.meshgrid(g,g,indexing='ij'); q=np.arange((n+1)**2).reshape(n+1,n+1); fq=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4); U=[]
    fz=(lambda t,ax: t*h[ax]) if fold is None else (lambda t,ax: t*h[ax] if ax<2 else np.where(t>0,t*h[2],t*h[2]*fold))
    for ax in range(3):
        for s in (1,-1): uv=np.stack([fz(a,(ax+1)%3),fz(b,(ax+2)%3)],-1).reshape(-1,2); U.append(uv[fq if s>0 else fq[:,::-1]])
    return np.concatenate(U).astype(np.float32),np.repeat(np.arange(6),n*n)
