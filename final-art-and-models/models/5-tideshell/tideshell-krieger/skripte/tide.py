"""Tideshell soldier after bilder/v4/keel/krieger/entwuerfe/krieger-a-final-b.png.
All measures are sheet pixels (1 px = 2.6 mm). X forward, Y his left, Z up. python tide.py [group ...] sculpts and caches parts in cache/"""
import sys,os,pickle,numpy as np
from sd import *
V=float(os.environ.get('V','1.6')); FLOOR=855
SHELL=hexc('#b3a486'); IRON=hexc('#38342f'); LEATHER=hexc('#2f241c'); MAIL=hexc('#1c1c1d'); RING=hexc('#5d5a55'); ROPE=hexc('#80643c'); BONE=hexc('#c39a68'); WOOD=hexc('#3b2415'); TEAM=np.array([.27]*3)
def pt(side,ay,row): return A(505-side,ay,FLOOR-row)          # side-view px, sideways, row
def R_(P): return FLOOR-P[...,2]
I_=np.interp
def smx(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
def loft(P,rows,cx,cy,af,ab,b,n=2.6,s=1.):
    """radial distance to stacked superellipses, every list is given per sheet row"""
    r=R_(P); x=P[...,0]-I_(r,rows,cx); y=s*P[...,1]-I_(r,rows,cy); a=np.where(x>0,I_(r,rows,af),I_(r,rows,ab)); w=I_(r,rows,b); q=(np.abs(x/a)**n+np.abs(y/w)**n)**(1/n); d=np.sqrt(x*x+y*y); return np.where(q>1e-3,d-d/np.maximum(q,1e-3),-np.minimum(a,w))
def capd(P,a,b,ra,rb,sy=1.):
    u=b-a; t=np.clip((P-a)@u/(u@u),0,1); q=P-a-t[...,None]*u; return np.sqrt(q[...,0]**2+(q[...,1]*sy)**2+q[...,2]**2)-(ra+(rb-ra)*t)
def limbd(P,pts,k=10):
    d=None
    for (a,ra,wa),(b,rb,wb) in zip(pts[:-1],pts[1:]): e=capd(P,a,b,ra,rb,(ra+rb)/(wa+wb)); d=e if d is None else smin(d,e,k)
    return d
def elld(P,c,r):
    q=(P-c)/r; a=np.sqrt((q*q).sum(-1)); b=np.sqrt(((q/r)**2).sum(-1)); return a*(a-1)/np.maximum(b,1e-6)
def grid(lo,hi,vox,fn,norm=False,near=14.):
    """field on a grid: coarse everywhere, exact only near the surface"""
    g=S3(lo,hi,vox); st=4; ev=lambda P:np.concatenate([np.asarray(fn(P[i:i+400000]),F) for i in range(0,len(P),400000)]) if len(P) else np.zeros(0,F)
    ca=[(g.lo[i]+np.arange((g.n[i]-1)//st+2)*vox*st) for i in range(3)]; c=ev(np.stack(np.meshgrid(*ca,indexing='ij'),-1).reshape(-1,3)).reshape([len(q) for q in ca]); out=c
    for i in range(3):
        t=np.arange(g.n[i])/st; j=t.astype(int); f=(t-j).astype(F).reshape([-1 if k==i else 1 for k in range(3)]); out=np.take(out,j,i)*(1-f)+np.take(out,j+1,i)*f
    ix=np.nonzero(np.abs(out)<near+vox*st*1.2); out[ix]=ev(np.stack([g.ax[k][ix[k]] for k in range(3)],-1).astype(float))
    if norm: G=np.sqrt(sum(q*q for q in np.gradient(out,vox))); out=out/np.clip(G,.7,6)
    g.d=out.astype(F); return g
def chunk(fn,P): return np.concatenate([np.asarray(fn(P[i:i+400000]),F) for i in range(0,len(P),400000)]) if len(P) else np.zeros(0,F)
def shell(lo,hi,vox,base,off,th,mask,relief=None,lip=0.,rd=2.,norm=True):
    """plate of real thickness that lies on `base`, cut out by mask<0, with a thicker lip along the edge"""
    g=grid(lo,hi,vox,base,norm); T=g.d.reshape(-1); near=np.flatnonzero(np.abs(T-off)<th+lip+7); i3=np.unravel_index(near,g.n); P=np.stack([g.ax[k][i3[k]] for k in range(3)],-1).astype(float); m=chunk(mask,P); keep=m<8; near,P,m=near[keep],P[keep],m[keep]; t=T[near]-off
    h=np.maximum(np.abs(t)-(th+lip*np.exp(-(np.minimum(m+2,0)/5.)**2)),-99)
    if relief is not None: h=h-np.where(t>0,1,0)*chunk(relief,P)*np.clip(1+t/2,0,1)
    d=np.where((h>-rd)&(m>-rd),np.sqrt(np.maximum(h+rd,0)**2+np.maximum(m+rd,0)**2)-rd,np.maximum(h,m)); o=np.full(T.shape,20.,F); o[near]=d; g.d=o.reshape(g.n); return g
# ---------------- surface reliefs
def crab(P,s=0,a=1.):
    n=noise(P,.15,s+3); q=noise(P,.23,s+5); c=noise(P+6*np.stack([noise(P,.03,s+8),noise(P,.03,s+9),noise(P,.03,s+10)],-1),.028,s+7); return a*(1.9*fbm(P,.022,3,s)+.7*fbm(P,.09,3,s+1)+2.6*np.clip(n-.50,0,1)-2.2*np.clip(q-.52,0,1)-.7*np.exp(-(c/.018)**2)*np.clip(noise(P,.015,s+11)*3,0,1)+1.5*np.clip(noise(P,.27,s+13)-.45,0,1)+.22*np.clip(noise(P*[1,1.3,.8],.38,s+15)*2,-.5,1)+.2*noise(P,.62,s+2))
def dent(P,s=0,a=1.): return a*(.8*fbm(P,.05,3,s)-1.6*np.clip(noise(P,.10,s+3)-.45,0,1)+.35*noise(P,.35,s+5)-.5*np.exp(-(noise(P,.05,s+7)/.03)**2)*np.clip(noise(P,.03,s+9)*3,0,1))
def hide(P,s=0,a=1.): return a*(.6*fbm(P,.05,3,s)+.28*noise(P,.4,s+2)-.45*np.exp(-(noise(P,.09,s+4)/.05)**2))
chip=lambda P,s,a=3.:a*(.7*noise(P,.07,s)+.8*np.clip(noise(P,.16,s+2)-.25,0,1)*2-.4)
# ---------------- body fields
TR=[196,215,235,250,262,285,310,335,375,405,440,480,540]
def torsoF(P):
    d=loft(P,TR,[-4,-4,-6,-8,-8,-6,-4,-2,0,0,0,0,0],[0]*13,[38,38,46,56,64,74,80,82,81,78,78,72,60],[38,40,50,60,66,72,74,75,75,75,75,72,64],[38,38,48,64,78,82,83,84,84,83,83,81,78],2.9)
    for s in(1,-1): d=smin(d,capd(P,pt(515,s*26,232),pt(520,s*92,268),24,34),18)
    return d
CHR=[250,262,275,300,340,380,404,414]
def chestF(P): return loft(P,CHR,[0]*8,[0]*8,[62,67,71,75,78,79,77,76],[70]*8,[70,74,76,77,78,78,77,76],5.)
def armpts(s): return [(pt(520,s*108,292),40,38),(pt(522,s*130,350),37,34),(pt(520,s*142,385),34,32),(pt(511,s*148,408),29,28),(pt(497,s*153,440),22,22),(pt(486,s*159,478),18,18),(pt(480,s*164,498),19,19)]
def armF(s): L=armpts(s); return lambda P:limbd(P,L,14)
def padF(s):
    def f(P):
        q=P-pt(521,s*98,304); z=np.maximum(q[...,2]+.42*np.maximum(s*q[...,1]+12,0)*np.clip(q[...,2]/12,0,1),0); fl=1+.05*np.clip(-q[...,2]/20,0,1.5); return elld(np.stack([q[...,0]/fl,q[...,1]/fl,z],-1),0.,A(61,74,84))
    return f
def legpts(s): return [(pt(505,s*48,480),58,48),(pt(508,s*62,560),52,47),(pt(508,s*70,632),46,44),(pt(508,s*77,660),45,42),(pt(512,s*85,682),38,36),(pt(516,s*91,705),39,34),(pt(520,s*96,765),31,27),(pt(521,s*97,800),31,27)]
def legF(s): L=legpts(s); return lambda P:limbd(P,L,14)
def footF(s):
    def f(P):
        d=elld(P,pt(459,s*106,828),A(34,32,24)); d=smin(d,capd(P,pt(474,s*102,820),pt(518,s*95,790),25,30),16); d=smin(d,elld(P,pt(530,s*88,822),A(31,28,34)),14); return d
    return f
def helmF(P):
    q=P-pt(492,0,180); z=np.maximum(q[...,2],0); lo=np.clip(-q[...,2],0,20); return elld(np.stack([q[...,0]/(1+.004*lo),q[...,1]/(1+.004*lo),z],-1),0.,A(58,47,50))
def skullF(P): return smin(elld(P,pt(495,0,188),A(46,38,44)),capd(P,pt(503,0,200),pt(507,0,246),37,41),12)
# ---------------- small parts
def tint(p,c,amt=.25,f=.12,s=0): p.col=np.clip(np.asarray(c)*(1+amt*fbm(p.v/K,f,3,s))[:,None],0,1); return p
def ball(c,r,bone,col,name,n=8,metal=.8,rough=.5):
    a,b=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3); return Part((np.asarray(c)+D*r)*K,grid_f(n,2*n,False,True),col,metal=metal,rough=rough,bone=bone,name=name).orient()
def base(n):
    n=nrm(np.asarray(n,float)); u=nrm(np.cross(n,A(.31,.22,1) if abs(n[2])<.9 else A(1,.1,0))); return n,u,np.cross(n,u)
def rivet(c,n,r,bone,name='rivet'): p=ball((0,0,0),r,bone,IRON*1.5,name,9); q=p.v/K; q[:,0]*=.62; p.v=(np.asarray(c)+q@np.stack(base(n)))*K; return p
def revolve(c,n,prof,m,bone,name,col,wob=None,bend=None,**k):
    """prof: [(radius,height)] in px along n"""
    n,u,w=base(n); a=np.linspace(0,2*np.pi,m,endpoint=False); pr=np.asarray(prof,float); r=pr[:,0][:,None]*np.ones(m); h=pr[:,1][:,None]*np.ones(m)
    if wob is not None: r,h=wob(r,h,a[None],pr)
    b=0 if bend is None else np.asarray(bend)*(np.clip(h/max(pr[:,1].max(),1e-6),0,1)**2)[...,None]; X=np.asarray(c)+n*h[...,None]+u*(r*np.cos(a))[...,None]+w*(r*np.sin(a))[...,None]+b; p=Part(X.reshape(-1,3)*K,grid_f(len(pr),m,False,True),col,bone=bone,name=name,**k).orient(); p.h=h.reshape(-1); return p
def spike(c,n,L,r,bone,seed=0,broken=False,bend=(0,0,0),name='spike'):
    """thorn with a swollen foot; broken ones end in a jagged stump"""
    rg=np.random.default_rng(seed); t=np.linspace(0,1,34); top=.52 if broken else 1.; pr=[(r*1.5,-3),(r*1.42,.2),(r*1.27,1.6)]+[(r*(1.16*(1-q)**.78+.05 if not broken else 1.16*(1-q*top)**.78),1.8+q*top*L) for q in t]+([(r*.36,L*top-1.5),(.01,L*top-2.5)] if broken else [(.01,L+2)]); ph=rg.uniform(0,6,4)
    def wob(R,H,a,p):
        j=1+.05*np.sin(3*a+ph[0])+.04*np.sin(7*a+ph[1]); R=R*j
        if broken: e=np.clip((H-L*top*.72)/(L*top*.28),0,1); H=H+e*(1.7*np.sin(a+ph[2])+.7*np.sin(5*a+ph[3]))*(R>r*.3)
        return R,H
    p=revolve(c,n,pr,22,bone,name,BONE,wob,np.asarray(bend,float)*L,rough=.55); q=np.clip(p.h/L,0,1); g=noise(p.v/K*[1,1,.4],.5,seed); p.col=np.clip(lerp(hexc('#8a5f36'),lerp(BONE,hexc('#d8c09a'),np.clip(q*1.3-.4,0,1)[:,None]),np.clip(q*4+.1,0,1)[:,None])*(1+.22*g)[:,None],0,1); return p
def upright(P):
    """closed parts whose faces look inwards are turned (else the export takes them and the surface under them away)"""
    for p in P:
        f=np.asarray(p.f); w=p.v-p.v.mean(0); t=f[:,:3] if f.shape[1]==3 else np.concatenate([f[:,:3],f[:,[0,2,3]]])
        if (w[t[:,0]]*np.cross(w[t[:,1]],w[t[:,2]])).sum()<0: p.f=f[:,::-1].copy()
    return P
def barn(c,n,r,bone,seed=0):
    rg=np.random.default_rng(seed); h=r*rg.uniform(.75,1.15); pr=np.array([(1.18,-.25),(1.1,.05),(.98,.22),(.84,.50),(.70,.78),(.60,.95),(.50,1.0),(.41,.93),(.35,.74),(.30,.50),(.16,.42),(.01,.40)])*[r,h]; k=rg.integers(6,9); ph=rg.uniform(0,6,3)
    def wob(R,H,a,p): e=np.clip(R/r-.35,0,1); return R*(1+(.11*np.abs(np.sin(k*a/2+ph[0]))+.06*np.sin(2*a+ph[1]))*np.clip(e*2,0,1)),H*(1+.10*np.sin(3*a+ph[2])*(R>.33*r))
    p=revolve(c,np.asarray(n)+rg.normal(0,.16,3),pr,26,bone,'barn',SHELL,wob,rough=.8); q=np.repeat(np.arange(12),26); f=np.array([.62,.72,.95,1.12,1.25,1.35,1.35,1.0,.5,.28,.22,.20])[q]; p.col=np.clip(np.where((q>7)[:,None],hexc('#7d5a35'),hexc('#b9ad97'))*f[:,None],0,1); return p
def cluster(fld,c,n0,k,R0,bone,seed,rmax=8.,off=0.):
    """group of barnacles seated on the field"""
    rg=np.random.default_rng(seed); n0,u,w=base(n0); out=[]; put=[]
    for i in range(k*6):
        if len(put)>=k: break
        r=rmax*rg.uniform(.75,1.) if len(put)<2 else rmax*rg.uniform(.28,.62); a=rg.uniform(0,6.28); d=R0*rg.uniform(0,1)**.7*(0.3 if not put else 1); q=np.asarray(c)+(u*np.cos(a)+w*np.sin(a))*d
        for _ in range(26): e=float(fld((q)[None])[0])-off; g=grad(fld,q); q=q-g*np.clip(e,-6,6)*.8
        if any(np.linalg.norm(q-o)<(r+l)*.82 for o,l in put): continue
        put.append((q,r)); out.append(barn(q-g*.6,g,r,bone,seed*50+i))
    return out
def grad(f,q,e=1.5): D=np.eye(3)*e; v=f(np.concatenate([q+D,q-D])); return nrm(v[:3]-v[3:])
def seat(f,o,d,off):
    """walk from outside point o along d until the field is off"""
    q=np.asarray(o,float); d=nrm(np.asarray(d,float))
    for _ in range(90): q=q+d*np.clip(float(f(q[None])[0])-off,-5,6)*.8
    return q,grad(f,q)
def twist(path,r,bone,name,pitch=34.,n=900,m=30,amp=.30,col=ROPE,lobes=3,team=0.):
    C=spline(np.asarray(path,float),n); L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); rr=np.atleast_1d(r); t0=np.linspace(0,1,len(rr)); R=lambda t:I_(t,t0,rr); w=L/pitch*2*np.pi/lobes
    ph=lambda tt,aa:lobes*aa/2+tt*w*lobes/2
    p=tube(C*K,lambda t:K*R(t),n=n,m=m,raw=True,disp=lambda tt,aa:K*R(tt)*(amp*np.abs(np.sin(ph(tt,aa)))**.7-amp*.75+.035*np.sin(ph(tt,aa)*9+3*np.sin(ph(tt,aa)*2))),col=col,rough=.95,team=team,bone=bone,name=name); v=np.abs(np.sin(lobes*p.a/2+p.t*w*lobes/2)); p.col=np.clip(np.asarray(col)*(.42+.75*v+.22*noise(p.v/K,.6))[:,None],0,1); return p
def ringpath(f,rowf,off,n=140,c=(0,0),a0=0.,a1=2*np.pi):
    a=np.linspace(a0,a1,n); z=FLOOR-np.array([rowf(q) for q in a]); D=np.stack([np.cos(a),np.sin(a),0*a],-1); r=np.full(n,150.); B=np.c_[c[0]+0*a,c[1]+0*a,z]
    for _ in range(80): r-=np.clip(f(B+D*r[:,None])-off,-6,8)*.7
    return B+D*r[:,None]
def buckle(c,n,up,w,h,t,bone):
    """square frame with a tongue"""
    n=nrm(np.asarray(n,float)); up=nrm(np.asarray(up,float)-n*(np.asarray(up)@n)); sd=np.cross(up,n); B=np.stack([n,sd,up],1); v=max(V*.42,.5); g=S3((-6-t,-w-6,-h-6),(6+t,w+6,h+6),v); g.bx((0,0,0),(t*.75,w,h),1,None,t*.6); g.bx((0,0,0),(t*3,w-t*1.35,h-t*1.35),1,None,1.,op='-'); g.cap((t*.5,-w+t*.5,0),(t*.8,w-t*.3,0),t*.36,t*.30,1.); g.band(lambda P:.25*fbm(P,.2,3,5),4); p=g.mesh('buckle',bone,IRON*1.6,1,1,rough=.5,metal=.7); p.v=((p.v/K)@B.T+np.asarray(c))*K; return p.orient()
def warts(P,seed=7,dens=1.,names=('helm','pad','lame','chest','tasset','greave','vambrace','backplate')):
    """small uneven warts all over the shell plates, a few bigger ones; raised in the surface, tinted ochre"""
    from scipy.spatial import cKDTree
    for i,p in enumerate(P):
        if p.name not in names or getattr(p,'warty',False): continue
        q=p.v/K; rg=np.random.default_rng(seed*100+i); area=len(q); lo,hi=q.min(0),q.max(0); L=np.sort(hi-lo); n=int(dens*L[2]*L[1]/60); c=q[rg.integers(0,len(q),n)]; r=rg.uniform(1.1,2.0,n)*(1+.75*(rg.uniform(0,1,n)>.90)); T_=cKDTree(c); d,j=T_.query(q,k=2,distance_upper_bound=9.); j=np.minimum(j,n-1); h=np.max(np.where(np.isfinite(d),(r[j]*.62)*np.clip(1-(d/(r[j]*1.25))**2,0,1)**.75,0),1); p.v=p.v+np.nan_to_num(p.normals())*(h*K)[:,None]; p.wart=np.clip(h/1.2,0,1); p.warty=True
    return P
# ---------------- groups
def helmet():
    v=V*.55; P=[]
    def rim(P_):
        q=P_-pt(497,0,179); az=np.degrees(np.arctan2(np.abs(q[...,1]),q[...,0])); return I_(az,[0,14,28,46,60,76,92,120,150,180],[179,178,176,175,178,186,187,186,185,185])
    m=lambda Q:(R_(Q)-rim(Q))*.9+chip(Q,3,1.6)
    rl=lambda Q:crab(Q,1,.85)+1.6*np.exp(-(Q[...,1]/5)**2)*np.clip((Q[...,0]-15)/25,0,1)
    g=shell((-75,-64,655),(75,64,738),v,helmF,0.,2.6,m,rl,1.6); P.append(g.mesh('helm','head',SHELL,1,1,rough=.7))
    for i,(y,px_,row,d,L,r,br,b) in enumerate(((14,484,135,(-.10,-.12,1),27,7.2,1,(-.05,-.50,.0)),(29,474,146,(.25,.75,.75),19,6.2,0,(0,-.1,.35)),(42,496,157,(-.1,1,.35),11,5.4,1,(0,0,.2)),(-24,515,141,(-.5,-.55,.8),13,5.4,0,(-.1,0,.25)),(-41,478,158,(.3,-1,.35),11,4.8,0,(0,0,.4)),(10,536,150,(-1,.15,.7),12,5.4,1,(0,0,.2)),(-14,452,150,(.8,-.3,.6),7,4.2,0,(0,0,.3)))):
        q=pt(px_,y,row); g_=grad(helmF,q); q,n=seat(helmF,q+g_*40,-g_,2.); P.append(spike(q-n*1.5,nrm(n*.55+nrm(A(*d))*.6),L,r,'head',i,bool(br),b))
    q,n=seat(helmF,pt(400,24,157),(-1,0,0),2.); P+=cluster(helmF,q,n,4,9,'head',9,7.6,2.2)
    for az,el,k,R0,s,r in((165,24,4,10,1,5.2),(-130,10,3,8,2,4.2),(140,12,3,9,3,4.4),(66,14,4,10,4,5.4),(-60,8,2,7,5,3.4)):
        a,e=np.radians([az,el]); d=A(np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)); q,n=seat(helmF,pt(497,0,179)+d*110,-d,2.); P+=cluster(helmF,q,n,k,R0,'head',s,r,2.2)
    # hood of leather, dark opening, visor of iron
    g=grid((-60,-50,600),(62,50,722),v*1.4,lambda Q:skullF(Q)-.8*hide(Q,2)-1.2*np.sin(R_(Q)*.35+2*noise(Q,.04,3))*np.clip((R_(Q)-205)/10,0,1)); P.append(g.mesh('hood','head',LEATHER*.7,1,1,rough=.85))
    VR=[165,180,195,210,228,236]; vis=lambda Q:loft(Q,VR,[8]*6,[0]*6,[56,59,60,57,49,45],[50]*6,[38,40,40,39,36,34],1.95)
    def vm(Q):
        x=Q[...,0]-10; az=np.degrees(np.arctan2(np.abs(Q[...,1]),x)); t=I_(az,[0,12,30,52,72,84],[195,194,190,181,175,177]); b=I_(az,[0,20,45,70,84],[227,224,216,206,201]); return smx(smx(t-R_(Q),R_(Q)-b,3),(az-83)*.8,3)
    P.append(shell((-15,-50,612),(80,50,690),v*.9,vis,0.,2.1,vm,lambda Q:dent(Q,4,.8)+2.4*np.exp(-(Q[...,1]/2.6)**2)-sum(4.5*np.exp(-(((np.abs(Q[...,1])-y)/1.9)**2+((R_(Q)-w)/2.3)**2)**2) for y,w in((9,205),(18,203),(27,200),(10,213),(20,211))),1.1,1.2).mesh('visor','head',IRON,1,1,rough=.62,metal=.6))
    for y,r in((-34,196),(34,196),(-30,210),(30,210),(-15,220),(15,220)): q,n=seat(vis,A(110,y,FLOOR-r),(-1,0,0),2.6); P.append(rivet(q,n,2.1,'head'))
    return P
def gorget():
    v=V*.7; P=[]
    def f(Q):
        x=Q[...,0]; h=R_(Q)-(223+.27*x); q=np.stack([(x+1)/58,Q[...,1]/54],-1); r=np.sqrt((q**2).sum(-1)); d=np.sqrt(((Q[...,:2]-A(-1,0))**2).sum(-1)); return d-d/np.maximum(r,1e-3)-I_(h,[-15,-10,0,12],[1.5,0,0,6])
    m=lambda Q:np.abs(R_(Q)-(223+.27*Q[...,0]))-13+.8*noise(Q,.07,2)
    P.append(shell((-72,-68,585),(72,68,665),v,f,0.,3.,m,lambda Q:dent(Q,6,.9),1.8,1.5).mesh('gorget','neck',IRON,1,1,rough=.62,metal=.6))
    for i,a in enumerate(np.radians([0,32,-32,68,-68,110,-110,150,-150,180])):
        d=A(np.cos(a),np.sin(a),0); q,n=seat(f,d*100+A(0,0,FLOOR-(223+.27*56*np.cos(a))),-d,3.8); P.append(rivet(q,n,3.4 if i else 4.4,'neck'))
    return P
def torso():
    v=V*1.1; g=grid((-92,-150,360),(98,150,665),v,lambda Q:torsoF(Q)+3.5-hide(Q,7,1.1)); P=[g.mesh('jerkin','chest',LEATHER,1,1,rough=.85)]
    e=lambda Q:I_(R_(Q),[250,275,310,355,412],[33,33,32,32,32])-Q[...,0]
    m=lambda Q:smx(smx(smx(262-R_(Q),R_(Q)-403,2),(np.abs(Q[...,1])+np.abs(R_(Q)-332.5))*.707-103,8),e(Q),7)+chip(Q,12,1.5)
    def cuts(Q):
        y,r=Q[...,1],R_(Q); o=0
        for y0,r0,y1,r1,w,dp in((-44,322,-10,303,.9,1.7),(22,343,50,325,.8,1.5)):
            u=A(y1-y0,r1-r0); L=np.hypot(*u); t=((y-y0)*u[0]+(r-r0)*u[1])/L**2; h=np.abs(-(y-y0)*u[1]+(r-r0)*u[0])/L; w_=w*np.sqrt(np.clip(1-(2*t-1)**2,0,1)); o=o-dp*np.clip(1-(h/np.maximum(w_,1e-3))**2,0,1)*(t>0)*(t<1)
        return o
    P.append(shell((-6,-102,440),(100,102,605),V*.62,chestF,3.,4.,m,lambda Q:crab(Q,21,.5)+.35*np.clip(noise(Q,.13,22)*2,-.6,1)+cuts(Q),1.8,2.6).mesh('chest','chest',SHELL,1,1,rough=.7))
    P.append(shell((-22,-102,440),(100,102,612),V*.7,chestF,.5,3.2,lambda Q:smx(smx(smx(250-R_(Q),R_(Q)-411,4),e(Q)-9,6),-smx(smx(262-R_(Q),R_(Q)-403,4),e(Q)+6,6),3),lambda Q:dent(Q,24,.8),.6,1.5).mesh('chestrim','chest',IRON,1,1,rough=.62,metal=.6))
    for s in(1,-1):
        for r in(278,302,330,360,388): q,n=seat(chestF,A(I_(r,[250,275,310,355,412],[33,33,32,32,32])-4,s*140,FLOOR-r),(0,-s,0),4.); P.append(rivet(q,n,3.,'chest'))
    for y,r,k,R0,s,rm in((-54,277,5,9,31,7.),(60,279,3,6,32,4.6),(61,376,7,13,33,8.),(-70,362,3,7,34,5.),(64,300,2,4,35,3.6),(-66,392,3,7,36,4.4)):
        q,n=seat(chestF,A(140,y*.93,FLOOR-r),(-1,0,0),6.); P+=cluster(chestF,q,n,k,R0,'chest',s,rm,6.4)
    # studded girdle, belt
    P.append(shell((-92,-104,425),(98,104,455),V*.8,torsoF,3.,2.6,lambda Q:np.abs(R_(Q)-414)-8.5,lambda Q:hide(Q,41,.7),.5,1.2).mesh('girdle','spine',LEATHER*.8,1,1,rough=.8))
    for a in np.linspace(0,2*np.pi,15)[:-1]: d=A(np.cos(a),np.sin(a),0); q,n=seat(torsoF,d*150+A(0,0,FLOOR-414),-d,5.8); P.append(rivet(q,n,3.2,'spine'))
    def bm(Q):
        return np.abs(R_(Q)-439)-15.5
    P.append(shell((-96,-108,394),(102,108,438),V*.75,torsoF,6.5,3.6,bm,lambda Q:hide(Q,43,.8)-1.0*np.exp(-((np.abs(R_(Q)-439)-11.5)/1.0)**2),.8,1.8).mesh('belt','hips',LEATHER*1.25,1,1,rough=.72))
    P.append(buckle(pt(505,0,437)+A(91,0,0),(1,0,0),(0,0,1),29,23,6.,'hips'))
    for y in(-72,-55,52,68): q,n=seat(torsoF,A(150,y,FLOOR-439),(-1,0,0),10.4); P.append(rivet(q,n,2.4,'hips'))
    for y in(58,): P.append(shell((40,46,396),(104,74,436),V*.6,torsoF,9.5,2.4,lambda Q:smx(np.abs(Q[...,1]-y)-6,np.abs(R_(Q)-439)-18,2),None,.3,1.2).mesh('loop','hips',LEATHER*1.2,1,1,rough=.75))
    # rope, twice around, sagging in front, knot at his right
    bf=lambda Q:torsoF(Q*A(1,1,0)+A(0,0,FLOOR-452))
    r1=ringpath(bf,lambda a:466+9*np.cos(a)-3*np.sin(a*2),16.5); r2=ringpath(bf,lambda a:468+7*np.cos(a+.5)-9*np.sin(a),15.); r1[:,2]=FLOOR-(462+12*np.clip(r1[:,0]/90,-.4,1)); r2[:,2]=FLOOR-(473-6*np.clip(r2[:,0]/90,-1,1)-14*np.clip(r2[:,0]/90,0,1)); P.append(twist(np.r_[r1[:-1],r1[:1]],8.6,'hips','rope',30,1500,34,.36)); bk=r2[(r2[:,0]<45)]; i=np.argsort(np.unwrap(np.arctan2(bk[:,1],-bk[:,0]))); P.append(twist(bk[i],8.,'hips','rope',29,1100,34,.36))
    c=A(52,-104,FLOOR-456)
    for k,(n,ro) in enumerate((((.5,-.8,.3),12),((.2,-.7,-.7),13),((.9,-.4,.1),11))): n,u,w=base(n); a=np.linspace(0,2*np.pi,30); P.append(twist([c+(u*np.cos(q)+w*np.sin(q))*ro+n*(k-1)*3 for q in a],7.4,'hips','rope',30,260,26))
    return P
def pads():
    P=[]
    for s in(1,-1):
        L='LR'[s<0]; b='pad'+L; f=padF(s); sd=60+7*s; mir=lambda Q:s*Q[...,1]; lo=lambda x0,y0,z0,x1,y1,z1:(A(x0,min(s*y0,s*y1),z0),A(x1,max(s*y0,s*y1),z1))
        inn=lambda Q:I_(R_(Q),[212,226,240,284,300,316],[74,66,59,60,84,96]); rim=lambda Q:306+3*(np.clip(mir(Q)-100,-40,80)/40)-.07*Q[...,0]
        m=lambda Q:smx(inn(Q)-mir(Q),R_(Q)-rim(Q),9)+chip(Q,sd,1.4)
        g=shell(*lo(-88,46,536,58,186,646),V*.62,f,0.,3.4,m,lambda Q:crab(Q,sd,1.),2.6,2.4); P.append(g.mesh('pad',b,SHELL,1,1,rough=.7))
        P.append(shell(*lo(-86,46,540,56,150,646),V*.62,f,5.6,2.4,lambda Q:smx(smx(inn(Q)-1-mir(Q),mir(Q)-inn(Q)-11,3),R_(Q)-I_(Q[...,0],[-60,-20,40],[296,305,300]),5),lambda Q:hide(Q,sd+3,.7),.6,1.2).mesh('padstrap',b,LEATHER,1,1,rough=.78))
        for x,r in((36,262),(30,284),(-20,223),(20,240)): q,n=seat(f,A(x if r>230 else -16,s*66,FLOOR-r+0)+A(90 if r>230 else 0,0,0 if r>230 else 90),(-1,0,0) if r>230 else (0,0,-1),7.6); P.append(rivet(q,n,3.,b))
        q,n=seat(f,A(140,s*69,FLOOR-252),(-1,0,0),7.); P.append(revolve(q-n*2,n,[(9.5,-2),(9.5,1),(8.5,2.2),(6,2.6),(5.6,3.4),(4.8,5.6),(2.8,7.2),(.01,7.8)],30,b,'rivet',IRON*1.4,rough=.5,metal=.7))
        c0=pt(521,s*100,304); S=((64,8,16,6.8,0),(40,-6,17,7.,0),(34,-48,16,6.8,0),(12,8,9,4.8,1),(48,40,8,4.2,0)) if s>0 else ((62,14,16,6.8,0),(36,4,18,7.2,0),(38,-42,15,6.6,1),(14,34,10,5.,0),(52,-20,8,4.2,0))      # (height angle outwards, forward angle, length, radius, broken)
        for i,(el,fw,l,r,br) in enumerate(S): e,w=np.radians([el,fw]); d=A(np.sin(w)*np.cos(e*.7),s*np.cos(w)*np.cos(e),np.sin(e)); d=nrm(d+A(.05,0,.12)); q,n=seat(f,c0+d*150,-d,3.); P.append(spike(q-n*1.5,nrm(n*.7+d*.3+A(0,0,.12)),l,r,b,sd+i,bool(br),(0,0,.25)))
        for x,y,z,k,R0,r in((60,30,30,8,17,8.5),(30,70,10,6,13,7.),(50,-22,8,4,9,5.4)) if s>0 else ((64,-14,34,6,13,8.),(48,34,8,6,13,6.6),(10,74,20,6,13,7.)): d=nrm(A(x,s*(y+4),z)); q,n=seat(f,c0+d*150,-d,3.); P+=cluster(f,q,n,k,R0,b,sd+40+x,r,3.4)
        # second plate over the upper arm
        lf=lambda Q:loft(Q,[285,300,330,356],[-13,-13,-14,-15],[102,109,123,135],[50,50,50,51],[49,49,49,49],[54,53,49,47],2.3,s); lm=lambda Q:smx(smx(294-R_(Q),R_(Q)-(343+.09*(mir(Q)-130)),7),I_(R_(Q),[290,320,340,350],[86,96,108,120])-mir(Q),8)+chip(Q,sd+7,1.3)
        P.append(shell(*lo(-76,70,495,48,196,570),V*.62,lf,0.,3.,lm,lambda Q:crab(Q,sd+9,.8),2.,2.).mesh('lame',b,SHELL*.93,1,1,rough=.7))
        for x,z in((26,332),(-8,336),(-36,334)): q,n=seat(lf,A(x,s*240,FLOOR-z),(0,-s,0),3.4); P.append(rivet(q,n,2.8,b))
        q,n=seat(lf,A(40,s*230,FLOOR-333),(-.25,-s,0),3.); P+=cluster(lf,q,n,4,8,b,sd+70,5.,3.2)
    return P
def arms():
    P=[]
    for s in(1,-1):
        L='LR'[s<0]; f=armF(s); lo=lambda x0,y0,z0,x1,y1,z1:(A(x0,min(s*y0,s*y1),z0),A(x1,max(s*y0,s*y1),z1)); sd=80+5*s; loc=lambda Q:s*Q[...,1]
        slv=lambda Q:f(Q)-1.5*np.sin(R_(Q)*.16+1.6*noise(Q,.03,sd))*np.clip((R_(Q)-340)/30,0,1)-I_(R_(Q),[300,380,398,410],[0,3,2,-4])
        P.append(shell(*lo(-68,55,440,42,200,600),V*.8,slv,-2.,3.,lambda Q:R_(Q)-407+1.5*noise(Q,.08,2),None,0,2.,).mesh('mail','arm'+L,MAIL,1,1,rough=.7,metal=.4))
        # rings of the mail, laid in rows on the sleeve
        ax=armpts(s); ro=np.array([FLOOR-a[0][2] for a in ax]); C=np.array([a[0] for a in ax]); Vr=[];Fr=[];o=0; rows=np.arange(318,406,5.4); seg,mm=12,6; a=np.linspace(0,2*np.pi,seg,endpoint=False); b=np.linspace(0,2*np.pi,mm,endpoint=False)
        for j,r in enumerate(rows):
            c=np.array([I_(r,ro,C[:,i]) for i in range(3)]); n=int(2*np.pi*39/6.6); an=(np.arange(n)+.5*(j%2))/n*2*np.pi; D=np.stack([np.cos(an),np.sin(an),0*an],-1); t=np.full(n,75.); 
            for _ in range(40): t-=np.clip(slv(c+D*t[:,None])-1.6,-5,6)*.8
            Q=c+D*t[:,None]; e=1.5; G=nrm(np.stack([slv(Q+np.eye(3)[i]*e)-slv(Q-np.eye(3)[i]*e) for i in range(3)],-1)); rg=np.random.default_rng(j); up=nrm(A(0,0,1)-G*G[:,2:]); sdv=np.cross(up,G); tl=np.radians(32)*(1 if j%2 else -1)+rg.normal(0,.14,n); N=nrm(G*np.cos(tl)[:,None]+sdv*np.sin(tl)[:,None]); U=nrm(np.cross(up,N)); W=np.cross(N,U); rad=4.7
            cc=Q[:,None]+rad*(U[:,None]*np.cos(a)[None,:,None]+W[:,None]*np.sin(a)[None,:,None]); T=U[:,None]*np.cos(a)[None,:,None]+W[:,None]*np.sin(a)[None,:,None]; vv=cc[:,:,None]+1.15*(T[:,:,None]*np.cos(b)[None,None,:,None]+N[:,None,None]*np.sin(b)[None,None,:,None]); Vr.append(vv.reshape(-1,3)); ff=grid_f(seg,mm,True,True); Fr.append((ff[None]+np.arange(n)[:,None,None]*seg*mm).reshape(-1,4)+o); o+=n*seg*mm
        p=Part(np.concatenate(Vr)*K,np.concatenate(Fr),RING,rough=.5,metal=.7,bone='arm'+L,name='ring'); p.col=np.clip(RING*(1+.5*noise(p.v/K,.12))[:,None],0,1); P.append(p)
        # leather forearm, iron splint on the outside, cuff, straps
        P.append(shell(*lo(-42,112,350,58,204,470),V*.75,lambda Q:f(Q)-hide(Q,sd,.8),0.,3.,lambda Q:smx(394-R_(Q),R_(Q)-489,4),None,1.,2.).mesh('sleeve','fore'+L,LEATHER,1,1,rough=.82))
        ang=lambda Q:(lambda c:np.degrees(np.arctan2(Q[...,0]-c[0],loc(Q)-c[1])))((I_(R_(Q),ro,C[:,0]),I_(R_(Q),ro,s*C[:,1])))      # 0 = outwards, + = forwards
        vf=lambda Q:f(Q)-I_(R_(Q),[395,420,470,488],[3.,1.,1.,4.5]); wd=lambda Q:np.abs(ang(Q)-12)*.5-I_(R_(Q),[396,488],[38,42])
        P.append(shell(*lo(-44,120,355,62,208,466),V*.58,vf,3.5,2.6,lambda Q:smx(smx(395-R_(Q),R_(Q)-486,4),wd(Q),5)+.6*noise(Q,.1,4),lambda Q:dent(Q,sd+2,1.)-1.2*np.exp(-((R_(Q)-477)/1.2)**2),1.4,1.6).mesh('vambrace','fore'+L,SHELL,1,1,rough=.7)); q=P[-1].v/K; e=np.clip(np.maximum(wd(q)+7,np.maximum(405-R_(q),R_(q)-476)*.8)/1.5,0,1)[:,None]; P[-1].col=P[-1].col*(1-e)+IRON*1.35*e
        cr=lambda Q:R_(Q)-(408-.10*(Q[...,0]-0))
        P.append(shell(*lo(-46,108,420,62,206,470),V*.6,vf,6.8,2.2,lambda Q:np.abs(cr(Q))-9,lambda Q:hide(Q,sd+4,.6),.7,1.2).mesh('cuff','fore'+L,LEATHER*1.2,1,1,rough=.75))
        for r0 in(440,468): P.append(shell(*lo(-46,108,360,62,206,470),V*.6,vf,5.4 if r0<460 else 5.,1.8,lambda Q:smx(np.abs(R_(Q)-r0)-5.5,-wd(Q)-1,3),lambda Q:hide(Q,sd+4,.5),.5,1.).mesh('strap','fore'+L,LEATHER*1.3,1,1,rough=.75)); d=nrm(A(-.75,-s*.65,0)); c=np.array([I_(r0,ro,C[:,i]) for i in range(3)]); q,n=seat(vf,c+d*80,-d,8.); P.append(buckle(q,n,(0,0,1),6.5,7.5,2.2,'fore'+L))
        for r0,az in((408,-20),(408,20),(408,60),(408,110),(408,-70),(481,-12),(481,24),(481,58),(428,80),(456,82)): c=np.array([I_(r0,ro,C[:,i]) for i in range(3)]); t=np.radians(az); d=A(np.sin(t),s*np.cos(t),0); q,n=seat(vf,c+d*80,-d,9. if r0==408 else 6.4); P.append(rivet(q,n,3. if r0==408 else 2.5,'fore'+L))
        P+=hand(s)
    return P
HAFT=lambda s:pt(478,s*161,531)          # the haft runs forwards through the fist
def hand(s):
    """gauntlet closed around a haft that runs along X; the back of the hand faces outwards"""
    L='LR'[s<0]; b='hand'+L; h=HAFT(s); v=V*.5; P=[]; o=lambda x,y,z:h+A(x,s*y,z)
    g=S3(np.minimum(o(-40,-30,-34),o(40,34,58)),np.maximum(o(-40,-30,-34),o(40,34,58)),v); g.cap(o(0,6,52),o(0,8,30),20,21,6); g.ell(o(0,11,16),(28,15,24),10); g.ell(o(14,2,14),(15,14,14),8)
    for i in range(4):
        x=-21.5+i*14.2; r=8.2 if i else 7.4; k=[o(x*.94,15,14),o(x,21,-4),o(x,15.5,-18),o(x,-2,-22.5),o(x,-15,-14)]
        for a,c in zip(k[:-1],k[1:]): g.cap(a,c,r,r*.95,2.2)
        g.ell(k[1]+A(0,s*2,0),(r*1.03,r*.9,r*.95),1.5)
        for q in(lerp(k[1],k[2],.5),lerp(k[2],k[3],.5)): g.cap(q-A(9,0,0),q+A(9,0,0),.1,.1,.1,op='+') if False else None
    for a,c,r in((o(22,-4,22),o(27,-15,8),9.5),(o(27,-15,8),o(16,-20,-6),8.6),(o(16,-20,-6),o(4,-18.5,-11),7.6)): g.cap(a,c,r,r*.92,3)
    g.band(lambda Q:hide(Q,90+s,.6)-.7*np.clip(np.sin((Q[...,2]-h[2])*.9),.55,1)*np.clip(((h[2]-6)-Q[...,2])/8,0,1),5); P.append(g.mesh('glove',b,LEATHER*1.1,1,1,rough=.7))
    bf=lambda Q:np.minimum(elld(Q,o(0,11,18),A(30,17,28)),capd(Q,o(-24,16,8),o(24,16,8),13.,13.)); m=lambda Q:smx(smx(np.abs(Q[...,0]-h[0])-25,np.abs(Q[...,2]-h[2]-24)-15,5),8-s*(Q[...,1]-h[1]),3)
    box=(np.minimum(o(-42,0,-24),o(42,44,54)),np.maximum(o(-42,0,-24),o(42,44,54))); P.append(shell(*box,v,bf,2.5,1.9,m,lambda Q:dent(Q,95+s,.7),1.,1.2).mesh('handplate',b,IRON*1.35,1,1,rough=.55,metal=.7))
    kf=lambda Q:capd(Q,o(-24,20,-1),o(24,20,-1),10.,10.); P.append(shell(*box,v,kf,1.6,1.7,lambda Q:smx(smx(np.abs(Q[...,0]-h[0])-29,np.abs(Q[...,2]-h[2]-1)-8,3),18-s*(Q[...,1]-h[1]),2),lambda Q:dent(Q,97+s,.5)+1.6*np.exp(-((((Q[...,0]-h[0]+21.5)/14.2+.5)%1-.5)/.28)**2),.5,1.).mesh('handplate',b,IRON*1.2,1,1,rough=.55,metal=.7))
    for x,z in((-19,34),(0,35),(19,34),(-19,16),(19,16)): q,n=seat(bf,o(x,70,z),(0,-s,0),4.6); P.append(rivet(q,n,2.,b))
    return P
def legs():
    P=[]
    for s in(1,-1):
        L='LR'[s<0]; f=legF(s); loc=lambda Q:s*Q[...,1]; lo=lambda x0,y0,z0,x1,y1,z1:(A(x0,min(s*y0,s*y1),z0),A(x1,max(s*y0,s*y1),z1)); sd=110+6*s
        gf=lambda Q:loft(Q,[650,665,700,740,780,796],[-10,-10,-12,-14,-15,-15],[86,87,91,95,97,98],[55,53,45,39,39,43],[46,46,43,38,34,34],[45,44,40,34,31,33],2.25,s); az=lambda Q:np.degrees(np.arctan2(loc(Q)-I_(R_(Q),[665,780],[87,97]),Q[...,0]+I_(R_(Q),[665,780],[10,15])))
        def gm(Q): a=az(Q); return smx(smx(I_(a,[-110,-70,-35,0,40,80,110],[680,672,663,657,660,656,668])+3*noise(Q,.09,sd)-R_(Q),R_(Q)-I_(a,[-90,-30,0,30,90],[788,790,797,790,792]),6),np.abs(a-6)*.72-I_(R_(Q),[655,700,790],[70,72,70]),7)+chip(Q,sd+8,1.8)
        inside=lambda Q:np.where(gm(Q)<7,gf(Q)+4.6,-99.)*np.where(R_(Q)>795,0,1)-99*(R_(Q)>795)
        def tr(Q):
            r=R_(Q); w=noise(Q,.022,sd); fold=np.abs(np.sin(r*.085+1.9*w+.012*loc(Q)))**.8*2-1.1; f2=np.sin(r*.16+Q[...,0]*.05+2.4*noise(Q,.03,sd+2)); k=np.clip((r-585)/50,0,1); return f(Q)-3.6*fold*k-1.6*f2*(.35+.65*k)-I_(r,[600,636,652,664],[0,4,-1,-9])-hide(Q,sd,.6)
        g=grid(*lo(-68,2,172,64,132,395),V*.9,tr); g.d=np.maximum(g.d,(FLOOR-677-g.ax[2])[None,None,:]).astype(F); X_=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); i_=np.flatnonzero((np.abs(g.d.reshape(-1))<14)&(R_(X_)>652)); g.d.reshape(-1)[i_]=np.maximum(g.d.reshape(-1)[i_],inside(X_[i_])); P.append(g.mesh('trousers','thigh'+L,LEATHER*1.05,1,1,rough=.88))
        ff=footF(s); bt=lambda Q:smin(np.maximum(f(Q)+0,668-R_(Q)),ff(Q),12)
        def boot(Q): r=R_(Q); return np.maximum(smx(np.maximum(bt(Q)-hide(Q,sd+3,.8),inside(Q))-1.3*np.sin(r*.22+2*noise(Q,.04,sd+4)+Q[...,0]*.06)*I_(r,[690,770,800,822],[.3,.5,1.,0])+1.1*np.exp(-((Q[...,0]-I_(r,[780,838],[8,24]))/1.2)**2)*(r>800),r-840,2),668-r)
        P.append(grid(*lo(-66,44,10,86,148,190),V*.8,boot).mesh('boot','shin'+L,LEATHER*.95,1,1,rough=.72))
        out=lambda Q:(lambda q:smin(smin(np.hypot((q[...,0]-46)/1.05,q[...,1]-106)-34,capd(q,A(30,102,0),A(-8,92,0),30,28),12),np.hypot(q[...,0]+25,q[...,1]-88)-30.5,12))(np.stack([Q[...,0],loc(Q),0*Q[...,0]],-1))
        sole=lambda Q:smx(smx(out(Q),np.abs(R_(Q)-847)-8,3),9-np.hypot((Q[...,0]+2)*.62,(R_(Q)-857)),2)-.5*fbm(Q,.08,3,sd); P.append(grid(*lo(-66,44,-4,92,150,24),V*.7,sole).mesh('sole','foot'+L,LEATHER*.8,1,1,rough=.8)); P[-1].v[:,2]=np.maximum(P[-1].v[:,2],0)
        # toe cap and instep plate of iron
        P.append(shell(*lo(10,60,8,92,150,60),V*.6,ff,2.2,2.,lambda Q:smx(I_(loc(Q),[80,106,132],[31,24,31])-Q[...,0],R_(Q)-839,3),lambda Q:dent(Q,sd+6,1.)+1.*np.exp(-((Q[...,0]-52)/1.6)**2),1.2,1.4).mesh('toecap','foot'+L,IRON*1.15,1,1,rough=.52,metal=.7))
        fi=lambda Q:smin(f(Q),ff(Q),12)
        for k_,(a_,b_) in enumerate(((24,43),(9,29),(-8,14))):      # overlapping iron lames over the instep, each lies on the one in front
            P.append(shell(*lo(-34,56,8,90,150,64),V*.6,fi,3.4+1.5*k_,1.5,lambda Q:smx(smx(a_+.12*np.abs(loc(Q)-104)-Q[...,0],Q[...,0]-b_+.10*np.abs(loc(Q)-104)-1.2*noise(Q,.06,sd+k_),3),R_(Q)-833+3*k_,3),lambda Q:dent(Q,sd+7+k_,.8),1.4,1.3).mesh('bootplate','foot'+L,IRON*1.2,1,1,rough=.55,metal=.7))
        P.append(shell(*lo(-64,44,14,-6,146,70),V*.6,fi,2.0,1.8,lambda Q:smx(smx(np.abs(Q[...,0]+34)-17,np.abs(R_(Q)-822)-13,5),0*Q[...,0]-1,1),lambda Q:dent(Q,sd+17,.8),1.,1.3).mesh('bootplate','foot'+L,IRON*1.1,1,1,rough=.55,metal=.7))
        for x,y,z in((48,96,90),(50,116,90),(66,106,90),(38,84,90)): q,n=seat(ff,A(x,s*y,z),(0,0,-1),6. if x<30 else 4.); P.append(rivet(q,n,2.5,'foot'+L))
        # greave of thick shell
        P.append(shell(*lo(-46,36,52,48,146,204),V*.62,gf,0.,3.4,gm,lambda Q:crab(Q,sd+9,.95)+2.*np.exp(-((loc(Q)-I_(R_(Q),[665,780],[88,98]))/4)**2)*(Q[...,0]>0),2.2,2.2).mesh('greave','shin'+L,SHELL,1,1,rough=.7))
        for r0,oo in((692,5.),(774,5.)):
            P.append(shell(*lo(-64,40,55,40,146,190),V*.62,lambda Q:smin(f(Q),gf(Q),3),5.,2.,lambda Q:smx(np.abs(R_(Q)-r0)-6.5,Q[...,0]-np.where(loc(Q)>90,8 if r0<700 else 2,-14),3),lambda Q:hide(Q,sd+12,.5),.5,1.1).mesh('strap','shin'+L,LEATHER*1.35,1,1,rough=.75))
            sf=lambda Q:smin(f(Q),gf(Q),3); q,n=seat(sf,A(-34,s*170,FLOOR-r0),(-.05,-s,0),7.6); P.append(buckle(q,n,(0,0,1),7.5,8.5,2.4,'shin'+L)); q,n=seat(sf,A(2 if r0<700 else -4,s*170,FLOOR-r0),(0,-s,0),7.2); P.append(rivet(q,n,3.,'shin'+L))
        for y,z,k,R0,r in((-26,686,4,8,6.),(14,775,6,12,6.2),(30,735,4,9,5.4),(28,668,4,8,6.4)) if s>0 else ((26,690,3,6,7.),(-20,768,5,10,6.),(34,740,4,8,5.4),(20,664,5,9,6.4)): q,n=seat(gf,A(140,s*(92+y),FLOOR-z),(-1,-s*y/60*.5,0),3.4); P+=cluster(gf,q,n,k,R0,'shin'+L,sd+y,r,3.6)
    return P
def tassets():
    P=[]
    f=lambda Q:loft(Q,[470,490,600],[0]*3,[0]*3,[72,72,74],[68,68,70],[107,110,127],4.6)
    for s in(1,-1):
        L='LR'[s<0]; b='tas'+L; sd=140+7*s; loc=lambda Q:s*Q[...,1]; lo,hi=A(-90,min(s*46,s*142),245),A(92,max(s*46,s*142),388)
        e=lambda Q:smx(smx(474-R_(Q),R_(Q)-600-.02*Q[...,0],5),I_(R_(Q),[474,600],[61,62])-loc(Q),6)
        P.append(shell(lo,hi,V*.72,f,0.,3.,lambda Q:e(Q)+8+chip(Q,sd,1.),lambda Q:crab(Q,sd,.85),1.6,2.).mesh('tasset',b,SHELL,1,1,rough=.7))
        P.append(shell(lo,hi,V*.72,f,2.4,3.8,lambda Q:smx(e(Q),-e(Q)-13,2),lambda Q:dent(Q,sd+3,.8),.6,1.6).mesh('frame',b,IRON,1,1,rough=.62,metal=.6))
        for x,y,r,d in [(-100,86+14*i,594,(0,1)) for i in()]+[(140,64,r,0) for r in(482,515,555,594)]+[(140,88,594,0)]+[(-140,64,r,1) for r in(482,515,555,594)]+[(-140,90,594,1)]+[(xx,200,594,2) for xx in(-45,-15,15,45)]+[(xx,200,481,2) for xx in(-40,0,40)]: q,n=seat(f,A(x,s*y,FLOOR-r),((-1,0,0),(1,0,0),(0,-s,0))[d],6.); P.append(rivet(q,n,4.,b))
        for x,y,r,d,k,R0,rm in((140,82,500,0,3,6,5.),(140,86,572,0,3,7,6.4),(-30,200,560,2,6,12,6.4),(40,200,575,2,3,7,5.4),(20,200,505,2,3,6,4.4)): q,n=seat(f,A(x,s*y,FLOOR-r),((-1,0,0),(1,0,0),(0,-s,0))[d],3.); P+=cluster(f,q,n,k,R0,b,sd+r,rm,3.4)
    return P
# ---------------- cloth
def ragged(u,seed,big=1.):
    """frayed hem: how far (px) each thread column ends above or below the hem line"""
    q=np.stack([u,0*u,0*u],-1); return big*(9*noise(q,.035,seed)+5*noise(q,.11,seed+1))+4.5*noise(q,.33,seed+2)+5.5*np.clip(noise(q,.62,seed+3)-.05,-.4,1)
def weave(Y,Z,a=.35): return a*np.sin(Y*2.1)*np.sin(Z*2.1)
def cape():
    """short cape: starts under the scarf, runs under the shoulder plates and opens below them"""
    n=int(1500*min(1,1.3/V+.2)); m=int(520*min(1,1.3/V+.2)); u=np.linspace(-1,1,n); au=np.abs(u); lev=[]
    for r,xb,xe,w,ex in((222,-58,-14,84,2.4),(255,-80,-18,122,2.6),(300,-92,-44,152,3.),(345,-101,-56,176,3.),(405,-110,-62,190,2.8)): lev.append(np.stack([xb+(xe-xb)*au**ex,u*w,FLOOR-(r-(I_(r,[222,300,405],[0,8,32]))*au**2.5)],-1))
    from scipy.interpolate import CubicSpline
    hem=1+ragged(u*182,201)/185; 
    for c,h,w in((-.71,.16,.014),(-.30,.10,.010),(.18,.13,.012),(.52,.10,.011),(.80,.18,.014),(-.93,.12,.012)): hem=np.minimum(hem,1-h*np.clip(1-np.abs(u-c-.006*np.sin(u*300))/w,0,1)**.6)
    t=np.linspace(0,1,m)[:,None]*hem[None]; S=CubicSpline(np.array([0,.20,.44,.68,1.]),np.stack(lev),bc_type='natural'); G=S(np.linspace(0,1.12,420)); ix=t/1.12*419; i0=np.clip(ix.astype(int),0,418); fr=(ix-i0)[...,None]; J=np.arange(n)[None]; X=G[i0,J]*(1-fr)+G[i0+1,J]*fr
    q=np.stack([u*100,0*u,0*u],-1); ph=u*25+1.8*noise(q,.03,211)+.8*noise(q,.09,212); Q=X.reshape(-1,3); w1=noise(Q,.012,213).reshape(m,n); s1=np.abs(np.sin(ph[None]*.5+w1*.8))**.75*2-1.15; s2=np.sin(ph[None]*1.35+2+w1*1.6); am=I_(t,[0,.2,.5,1],[1.,3.,7.,11.])*(1+.5*noise(q,.05,214))[None]; N=gnormals(X); N*=np.sign((N*(X-A(20,0,480))).sum()); X=X+N*(am*(.8*s1+.32*s2)+2.4*fbm(Q,.03,3,215).reshape(m,n))[...,None]
    fs=[(torsoF,8),(armF(1),6),(armF(-1),6)]; e=1.5; G_=lambda f,Q:nrm(np.stack([f(Q+np.eye(3)[i]*e)-f(Q-np.eye(3)[i]*e) for i in range(3)],-1))
    for _ in range(5):
        Q=X.reshape(-1,3)
        for f,o in fs:
            d=f(Q)-o; b=np.flatnonzero(d<0)
            if len(b): g=G_(f,Q[b]); g[:,0]=np.minimum(g[:,0],0); g=nrm(g+A(-.25,0,0)); Q[b]+=g*np.minimum(-d[b],14)[:,None]
        for s in(1,-1):      # inside of the shoulder plates above their rim
            f=padF(s); w=np.clip((312-R_(Q))/16,0,1)*np.clip((s*Q[:,1]-62)/14,0,1); d=f(Q)+6.5; b=np.flatnonzero((d>0)&(w>0)); g=G_(f,Q[b]); Q[b]-=g*(np.minimum(d[b],14)*w[b])[:,None]
        X=Q.reshape(m,n,3)
    from scipy.ndimage import gaussian_filter
    for k in range(3): X[...,k]=gaussian_filter(X[...,k],(1.5,1.2),mode='nearest')
    d=.55*noise(X.reshape(-1,3),.5,216).reshape(m,n)+weave(X[...,1],X[...,2],.4); return [sheet(X*K,4.6*K,d*K,col=TEAM,rough=.95,team=1.,bone='chest',c=A(60,0,480)*K,name='cape')]
def scarf():
    """heavy cloth wound around the neck: deep in front, high behind the head, over the inner edge of both shoulders"""
    v=V*.85; g=S3((-118,-134,560),(98,134,682),v); a=np.linspace(0,2*np.pi,73); rg=np.random.default_rng(3)
    # strand: front/back/side reach, rows in front, at the side, at the back, radius
    for i,(xf,xb,w,rf,rs,rb,r) in enumerate(((52,-54,55,231,193,191,9.5),(60,-63,67,239,197,193,10.5),(69,-73,80,246,203,200,10.),(75,-83,93,253,210,210,10.5),(77,-92,103,260,217,220,9.5),(72,-97,109,254,226,232,9.),(60,-96,106,246,233,243,8.))):
        ph=rg.uniform(0,6.28,3); c,q=np.cos(a),np.sin(a); x=np.where(c>0,xf,-xb)*np.sign(c)*np.abs(c)**.96; y=w*np.sign(q)*np.abs(q)**.97; row=rs+np.where(c>0,(rf-rs)*c**1.5 if False else (rf-rs)*np.abs(c)**2.3,(rb-rs)*np.abs(c)**1.6)+2.6*np.sin(2*a+ph[0])+1.6*np.sin(5*a+ph[1]); y=y+2.*np.sin(3*a+ph[2]); C=np.stack([x,y,FLOOR-row],-1); rr=r*(1+.13*np.sin(3*a+ph[1])+.07*np.sin(7*a+ph[0]))
        for j in range(72): g.cap(C[j],C[j+1],rr[j],rr[j+1],2.6)
    def folds(Q):
        an=np.arctan2(Q[:,1],Q[:,0]); rd=np.hypot(Q[:,0]*1.1,Q[:,1]); w=noise(Q,.022,221); k=np.abs(np.sin(rd*.17+Q[:,2]*.06+2.2*w+.6*np.sin(an*2)))**.7*2-1.1; return .7*k+.55*np.sin(rd*.42+an*3+3*noise(Q,.03,222))+.9*fbm(Q,.05,3,223)+.35*noise(Q,.5,224)+.25*np.sin(Q[:,2]*2.1)*np.sin(an*150)
    g.band(folds,10); p=g.mesh('scarf','chest',TEAM,1,1,rough=.95,team=1.); return [p]
def cloths():
    P=[]
    for front in(True,False):
        n,m=900,760; w=72 if front else 68; sg=1 if front else -1; u=np.linspace(-1,1,n); r0,r1=(459,641) if front else (456,632); hem=1+ragged(u*w,231 if front else 241,.8)/(r1-r0); t=np.linspace(0,1,m)[:,None]*hem[None]; r=r0+(r1-r0)*t; q=np.stack([u*w,0*u,0*u],-1); Q=np.stack([0*r,u[None]*w+0*r,r],-1).reshape(-1,3); wv=noise(Q,.012,232).reshape(m,n)
        fo=np.abs(np.sin(u[None]*4.6+1.1*wv+.6))**.8*2-1.2; X=sg*(I_(r,[448,470,500,560,640],[85,82,84,86,87] if front else [79,79,82,86,90])-5*np.abs(u[None])**2.6*I_(r,[448,520,640],[2.4,1.2,.8])+I_(t,[0,.25,1],[.6,3.4,6.8])*fo+1.8*fbm(Q,.03,3,233).reshape(m,n)); Y=u[None]*w*(.95+.07*t+.02*np.sin(t*5))+1.6*wv; ta=loft(np.stack([0*r+sg*40,Y,FLOOR-r],-1),[470,490,600],[0]*3,[0]*3,[72,72,74],[68,68,70],[107,110,127],4.6); lim=(np.interp(r,[470,490,600],[72,72,74] if front else [68,68,70]))*(1-np.clip(np.abs(Y)/np.interp(r,[470,490,600],[107,110,127]),0,1)**4.6)**(1/4.6)+I_(np.abs(Y),[50,60],[4,9.5]); X=sg*np.maximum(sg*X,lim); S=np.stack([X,Y,FLOOR-r],-1)
        d=.5*noise(S.reshape(-1,3),.5,234).reshape(m,n)+weave(S[...,1],S[...,2],.4)-1.*np.exp(-((r-(r1-14))/1.2)**2); P.append(sheet(S*K,4.4*K,d*K,col=TEAM,rough=.95,team=1.,bone='skirtF' if front else 'skirtB',c=A(0,0,300)*K,name='loinF' if front else 'loinB'))
    return P
# ---------------- tower shield, built flat: u right (sheet), v down, w outwards; centre 0/0
SU,SV=1.04,.785; su=lambda x:(x-1472.5)*SU; sv=lambda y:(y-508)*SV
OUT=[(1370,276),(1373,264),(1382,258),(1410,255),(1417,250),(1426,247),(1440,240),(1458,236),(1475,233),(1492,237),(1505,243),(1510,248),(1504,262),(1511,276),(1521,283),(1524,291),(1538,290),(1541,302),(1549,312),(1556,316),(1570,321),(1574,330),(1575,470),(1574,640),(1575,786),(1568,793),(1376,793),(1370,786),(1371,600),(1369,430)]
def poly(pts,box,k=3):
    im=Image.new('L',(int((box[2]-box[0])*k),int((box[3]-box[1])*k)),0); ImageDraw.Draw(im).polygon([((x-box[0])*k,(y-box[1])*k) for x,y in pts],fill=255); m=np.asarray(im)>127; S=((distance_transform_edt(~m)-distance_transform_edt(m))/k).astype(F); return lambda u,v:map_coordinates(S,[(np.asarray(v)-box[1])*k-.5,(np.asarray(u)-box[0])*k-.5],order=1,mode='nearest')
def shield():
    b='itemL'; P=[]; o2=poly([(su(x),sv(y)) for x,y in OUT],(-125,-240,125,250)); bow=lambda u,v:-(u/108)**2*17-(v/235)**2*9; W=lambda Q:Q[...,2]-bow(Q[...,0],Q[...,1])
    lines=((1505,293,1450,360,2.2,4.5),(1555,343,1484,398,2.4,4.5),(1420,640,1452,622,1.2,2.)); top=lambda Q:np.clip((sv(262)-Q[...,1])/6,0,1)
    def rel(Q):
        u,v=Q[...,0],Q[...,1]; h=1.7*fbm(Q,.022,3,301)+1.1*fbm(Q,.08,3,302)+2.4*np.clip(noise(Q,.17,303)-.42,0,1)+.5*np.abs(noise(Q,.30,304))-1.8*np.clip(noise(Q,.21,305)-.5,0,1); h=h+3.4*np.exp(-((v-sv(266)+3*np.sin(u*.10))/3.2)**2)*(np.abs(u-su(1462))<48)
        for x0,y0,x1,y1,w,dp in lines: a,c=A(su(x0),sv(y0)),A(su(x1),sv(y1)); e=c-a; L=np.hypot(*e); t=((u-a[0])*e[0]+(v-a[1])*e[1])/L**2; k=np.abs((u-a[0])*e[1]-(v-a[1])*e[0])/L; ww=w*np.sqrt(np.clip(1-(2*t-1)**2,0,1)); on=(t>0)&(t<1); h=h-dp*np.clip(1-(k/np.maximum(ww,1e-3))**2,0,1)*on+1.2*np.exp(-((k-w-1.5)/1.5)**2)*on
        return h
    g=shell((-116,-236,-36),(116,246,16),V*.72,W,0.,4.4,lambda Q:o2(Q[...,0],Q[...,1])+1.5*noise(Q,.09,306)*np.clip((su(1500)<Q[...,0])*(Q[...,1]<sv(325)),.15,1)*2,rel,1.,2.2,False); p=g.mesh('shield',b,hexc('#3d3831'),1,1,rough=.75); q=p.v/K; u,v=q[:,0],q[:,1]
    band=smin(v+44,46-v,.1); wr_=noise(q,.10,311)+.7*noise(q,.28,312)+.5*noise(q,.6,313); on=np.clip(band*1.2+.5,0,1)*np.clip((.95-wr_)*3.5,0,1)*(W(q)>0); p.team=on; p.base=p.col.copy(); p.band=on
    P.append(p)
    ir=lambda a,b_:poly([(su(x),sv(y)) for x,y in a],(-125,-240,125,250)) if b_ is None else None
    st=[[(1367,276),(1371,262),(1382,255),(1411,252),(1414,262),(1408,276),(1396,284),(1389,286),(1389,774),(1557,774),(1557,336),(1556,322),(1578,320),(1579,796),(1366,797)]]
    for k,a in enumerate(st): s2=ir(a,None); P.append(shell((-120,-240,-36),(120,250,22),V*.62,W,2.,6.4,lambda Q:s2(Q[...,0],Q[...,1])+.6*noise(Q,.08,321),lambda Q:dent(Q,322,1.1),.6,2.,False).mesh('shieldrim',b,IRON*1.1,1,1,rough=.6,metal=.65))
    at=lambda x,y,h=0.:(lambda a,c:A(a,c,bow(a,c)+h))(su(x),sv(y)); nw=lambda x,y:nrm(A(2*su(x)/108**2*17,2*sv(y)/235**2*9,1))
    for x,y in [(1379.5,yy) for yy in(275,318,361,403,445,488,522,560,609,656,703,748,784)]+[(1566,yy) for yy in(334,360,402,443,483,522,560,609,656,700,744,784)]+[(xx,784) for xx in(1410,1441,1472,1505,1537)]: P.append(rivet(at(x,y,8.6),nw(x,y),4.8,b))
    P.append(rivet(at(1404,267,8.6),nw(1404,267),3.6,b))
    # square iron plate under the spike
    pl=lambda Q:smx(np.maximum(np.abs(Q[...,0]),np.abs(Q[...,1]))-33,(np.abs(Q[...,0])+np.abs(Q[...,1]))*.707-43,2); P.append(shell((-40,-40,-8),(40,40,22),V*.5,lambda Q:Q[...,2]-bow(0,0),6.,4.,pl,lambda Q:dent(Q,331,.8),.8,1.8,False).mesh('boss',b,IRON*1.2,1,1,rough=.58,metal=.65))
    for a in(-1,1):
        for c in(-1,1): P.append(rivet(A(a*25,c*25,10.4),A(0,0,1),3.6,b))
    P.append(revolve(A(0,0,9),A(.0,.06,1),[(21,-2),(21,3),(18,6),(14,8),(11.5,14),(8,24),(5,35),(2.4,45),(.01,51)],32,b,'bossspike',IRON*1.6,lambda R,H,a,p:(R*(1+.07*np.sign(np.sin(3*a))*np.abs(np.sin(3*a))**.5*(H>8)),H),rough=.5,metal=.7))
    for i,(x,y,l,r,d,br) in enumerate(((1424,250,27,9.5,(-.12,-1,.15),0),(1475,238,34,11.5,(.0,-1,.12),0),(1511,252,24,9.,(.5,-.85,.15),0))): P.append(spike(at(x,y,0)+A(0,5,0),nrm(A(*d)),l,r,b,340+i,bool(br),(0,0,0)))
    sf=lambda Q:np.maximum(W(Q),o2(Q[...,0],Q[...,1]))
    for i,(x,y,k,R0,r) in enumerate(((1414,297,8,17,9.),(1412,418,6,14,8.),(1547,412,4,9,6.),(1400,590,7,17,8.5),(1413,622,4,10,7.),(1395,690,3,7,6.),(1488,694,3,7,6.5),(1536,575,8,18,8.),(1535,738,8,18,8.5),(1420,755,7,16,7.),(1540,318,4,9,5.5))): P+=cluster(sf,at(x,y,4),nw(x,y),k,R0,b,350+i,r,4.4)
    # grip on the back
    g=S3((-46,-16,-64),(46,16,4),V*.6); g.cap((-34,0,-38),(34,0,-38),9.,9.,1)
    for x in(-36,36): g.bx((x,0,-26),(5,8,18),3,None,2.5); g.bx((x,0,-8),(9,14,3.5),3,None,1.5)
    g.band(lambda Q:dent(Q,371,.5),4); P.append(g.mesh('grip',b,IRON,1,1,rough=.65,metal=.6)); a=np.linspace(0,2*np.pi*11,240); P.append(tube(np.stack([-24+48*a/a[-1],9.6*np.cos(a),-38+9.6*np.sin(a)],-1)*K,2.7*K,n=900,m=8,col=LEATHER*1.2,rough=.8,bone=b,name='strap'))
    return P
# ---------------- harpoon spear along +X; built with u = along the haft towards the tip
HEAD=[(a*.775,c*.95) for a,c in [(0,0),(64,-6.),(99,-7.),(144,-21.),(133,-8.),(192,-12.),(192,13.),(144,14),(159,31),(111,14),(88,13.5),(101,39),(61,20)]]      # (distance from the tip, sideways)
LEN=735.
def spear():
    b='itemR'; P=[]; X=lambda y:LEN-y; pts=[(X(a),c) for a,c in HEAD]; o2=poly(pts,(570,-40,750,50),4); T=lambda Q:np.minimum(np.maximum(-o2(Q[...,0],Q[...,1]),0)*.62,10.5+0*Q[...,0])
    def f(Q): e=o2(Q[...,0],Q[...,1]); return np.maximum((np.abs(Q[...,2])-T(Q))*.8,e)-.4*dent(Q,401,.9)
    P.append(grid((575,-44,-16),(742,50,16),V*.45,f).mesh('blade',b,IRON*1.7,1,1,rough=.48,metal=.75))
    P.append(revolve(A(X(189),0,0),(1,0,0),[(12,-4),(15.6,-3.5),(16.4,-1),(16.2,3),(15.4,5),(15.2,37),(16.2,39),(16.4,43),(15.4,45),(11,46)],40,b,'collar2',IRON*1.1,rough=.6,metal=.65))
    for x in(160,176):
        for a in range(6): t=a/6*6.28+.3; n=A(0,np.cos(t),np.sin(t)); P.append(rivet(A(X(x),0,0)+n*15,n,3.6,b))
    n,m=1500,40; x=np.linspace(6,X(180),n); a=np.linspace(0,2*np.pi,m,endpoint=False); xx,aa=np.meshgrid(x,a,indexing='ij'); q=np.stack([xx*.10,6*np.cos(aa),6*np.sin(aa)],-1).reshape(-1,3); r=12.3+(.9*noise(q,.35,411)+.55*noise(q,.9,412)-.8*np.clip(noise(q,.6,413)-.35,0,1)).reshape(n,m); S=np.stack([xx,r*np.cos(aa),r*np.sin(aa)],-1); p=Part(S.reshape(-1,3)*K,grid_f(n,m,False,True),WOOD,rough=.7,bone=b,name='haft').orient(); p.col=np.clip(WOOD*(1+.7*noise(q,.45,414)+.4*noise(q,1.1,415))[:,None],0,1); P.append(p)
    for y0,y1,r in((192,241,14.),(329,369,14.8),(371,416,14.2),(596,664,14.)):
        k=int((y1-y0)/6.4); t=np.linspace(0,2*np.pi*k,k*26); rg=np.random.default_rng(int(y0)); C=np.stack([X(y0+(y1-y0)*t/t[-1]+1.2*np.sin(t*.5+1)),(r+.8*np.sin(t*.31))*np.cos(t),(r+.8*np.sin(t*.31))*np.sin(t)],-1); P.append(twist(C,3.9,b,'rope',11,len(t)*5,12,.22))
    for d,z in((1,0),(-1,.8)): t=np.linspace(-1,1,40); P.append(twist(np.stack([X(350+0*t)+d*t*15,17.5*np.cos(t*1.9+z),17.5*np.sin(t*1.9+z)],-1),4.,b,'rope',12,300,12,.22))
    P.append(revolve(A(0,0,0),(1,0,0),[(.01,-1),(11,0),(13.6,2),(14.2,8),(13.6,12),(14.,40),(15,43),(15,48),(12,50)],36,b,'collar2',IRON*1.1,rough=.6,metal=.65))
    for x in(20,34):
        for a in range(4): t=a/4*6.28+.5; n=A(0,np.cos(t),np.sin(t)); P.append(rivet(A(x,0,0)+n*13.6,n,3.,b))
    return P
def place(P,U,V_,W,o,at):
    R=np.stack([U,V_,W],1)
    for p in P: p.v=((p.v/K-o)@R.T+at)*K; (np.linalg.det(R)<0) and setattr(p,'f',p.f[:,::-1])
    return P
GROUPS=dict(helmet=helmet,torso=torso,arms=arms,legs=legs,pads=pads,cape=cape,tassets=tassets,cloths=cloths,shield=shield,spear=spear,scarf=scarf)
GRIP=300.      # px from the butt
def build(k):
    P=GROUPS[k]()
    if k=='spear': P=place(P,A(1.,0,0),A(0,0,1.),A(0,-1.,0),A(GRIP,0,0),HAFT(-1))
    if k=='shield': P=place(P,A(0,1.,0),A(-1.,0,0),A(0,0,-1.),A(0,-10,-38),HAFT(1))      # fist grip: lies under the hanging fist, stands upright when the forearm points forwards
    return P
def load(which=None):
    out=[]
    for k in(which or GROUPS): out+=pickle.load(open(f'cache/{k}.pkl','rb'))
    return [p for p in out if p.name!='instep']
def run(k):
    import time,traceback; t=time.time()
    try: P=build(k); pickle.dump(P,open(f'cache/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
    except Exception: print('FAILED',k); traceback.print_exc()
if __name__=='__main__':
    os.makedirs('cache',exist_ok=True); from multiprocessing import get_context
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,sys.argv[1:] or list(GROUPS),1)
