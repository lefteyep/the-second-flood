"""Tideshell: grosse Harpunenkrabbe. Meter, Z oben, Blick +X, links +Y. Riesenschere rechts (-Y) wie auf dem Blatt."""
import numpy as np, os
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
import ek
from ek import *
q=float(os.environ.get('Q','1')); ek.Q=q
SH=hexc('#b9ad9b'); SHD=hexc('#73624e'); SHR=hexc('#b39a8e'); SHB=hexc('#98a8ac'); DK=hexc('#3a3027'); HORN=hexc('#a98a60'); GOLD=hexc('#c89a45')
IRON=hexc('#3b3836'); STEEL=hexc('#8f8d88'); WOOD=hexc('#4a3322'); LEA=hexc('#35261b'); ROPE=hexc('#a58a5c'); CREAM=hexc('#c2b592'); WEED=hexc('#5d6420')
LEGS=[52,83,108,130]                      # Richtung der Beine (Grad)
RX,RY,ZR,ZT=1.27,.93,.60,.88           # Panzer: halbe Laenge, halbe Breite, Randhoehe, Woelbung
def dirv(a): a=np.radians(a); return np.array([np.cos(a),np.sin(a),0.])
def dome(x,y): r2=np.clip((x/RX)**2+(y/RY)**2,0,1.2); return ZR+ZT*np.clip(1-r2,0,1)**.56+.03*np.exp(-((x-.95)/.2)**2)
def cells(v,size,seed=0,warp=.35):
    """Plattenmuster: Abstand zur Fuge (0 = Fuge), Nummer der Platte"""
    rg=np.random.default_rng(seed); lo,hi=v.min(0),v.max(0); n=max(8,len(v)//200000+1)
    c=v[rg.permutation(len(v))[:min(len(v),60000)]]; keep=[]; t=np.floor((c-lo)/size).astype(int); _,i=np.unique(t@[1,1009,1009**2],return_index=True); s=c[i]
    w=v+size*warp*np.stack([fbm(v,1.6/size,2,seed+k) for k in range(3)],-1); d,j=cKDTree(s).query(w,k=2,workers=-1); return (d[:,1]-d[:,0])/size,j[:,0]
def shell(p,size=.30,relief=.014,seed=0,gold=0.,tip=None,rough=.58,ax=None,bumps=1.):
    """alter Krabbenpanzer: wenige grosse, schraeg uebereinander liegende Platten (ax = Richtung), Hoecker, Poren, einzelne geflickte Goldrisse"""
    p.smooth(1); v=p.v; N=p.normals(); rg=np.random.default_rng(seed+9); n=len(v); c=np.repeat(SH[None],n,0)
    big=fbm(v,1.5,4,seed+3); mid=fbm(v,6,4,seed+5); fine=fbm(v,30,3,seed+4); h=.006*mid+.0028*fine; g=np.zeros(n)
    if size:
        w=v+size*.30*np.stack([fbm(v,1.5/size,2,seed+k) for k in range(3)],-1); z=v[rg.permutation(n)[:6000]]; s=[]
        for y in z:
            if not s or ((np.asarray(s)-y)**2).sum(1).min()>(size*.62)**2: s.append(y)
        s=np.asarray(s)
        k=min(9,len(s)); d,j=cKDTree(s).query(w,k=k,workers=-1); a=np.asarray(ax(v) if callable(ax) else ax if ax is not None else (0,0,1.),float); a=np.broadcast_to(a,v.shape)
        U=((w[:,None]-s[j])*a[:,None]).sum(-1)/size; rr=rg.uniform(.78,1.02,len(s))[j]*(1+.10*mid)[:,None]; D=d/size/rr; H=np.where(D<1,U+rg.uniform(-.08,.08,len(s))[j],-9.); b=H.argmax(1); ii=np.arange(n); u=U[ii,b]; D=D[ii,b]; u=np.where(H[ii,b]>-8,u,-.6)
        lipd=(1-D)*sst(.0,.35,u); g=sst(-.02,-.42,u)*.8; h=h+relief*(1.9*np.clip(u,-.6,.8)-.9*sst(.10,.0,1-D)*(u>0)); lum=rg.uniform(.86,1.10,len(s))[j[ii,b]]; c=c*lum[:,None]; lip=sst(.20,.03,1-D)*sst(.15,.4,u); c=lerp(c,hexc('#d2c3a4'),(lip*.55)[:,None]); c=lerp(c,SHB,((rg.random(len(s))[j[ii,b]]>.72)*.40*(1-g))[:,None])
        lines=np.sin(D*40+3*mid); h=h+.0009*lines; c=c*(1+.05*lines)[:,None]
    if bumps:
        m=rg.permutation(n)[:max(4,int(n**.5*1.0*bumps))]; d,_=cKDTree(v[m]).query(v,workers=-1); _=_.astype(int); r0=.013; b=np.exp(-(d/r0)**2)*(.35+.65*(noise(v[m],3.,5)>0))[_]; h=h+.009*b; c=lerp(c,SH*1.25,(b*.5)[:,None]); c=c*(1-.10*np.exp(-((d-r0*1.8)/(r0*.7))**2))[:,None]
    pit=np.clip(noise(v,42,seed+8)*2.6-1.55,0,1); h=h-.004*pit; p.v=v+N*h[:,None]
    c=lerp(c,SHR,(sst(.0,.5,fbm(v,2.6,3,seed+12))*.45)[:,None]); c=lerp(c,SHB,(sst(.05,.45,fbm(v,3.2,3,seed+15))*.40)[:,None]); c=lerp(c,SHD,(np.clip(.16+big*1.4+mid*.6,0,1)*.62)[:,None]); c=c*(1+.22*fine+.18*mid)[:,None]; c=lerp(c,hexc('#4a3420'),np.clip(g*.95+pit*.35,0,.92)[:,None])
    under=1-sst(-.9,.0,N[:,2]); c=lerp(c,SHD*.55,(under*.5)[:,None]); r=np.clip(rough+.12*fine+.25*g-.22*sst(.05,.5,-big),.30,.95); m=np.zeros(n)
    if False:
        w=v+.25*np.stack([fbm(v,3,3,seed+50+k) for k in range(3)],-1); sd=v[rg.permutation(n)[:max(3,int(8*np.ptp(v,axis=0).max()))]]; d,_=cKDTree(sd).query(w,k=2,workers=-1); w=(1-sst(.004,.013,d[:,1]-d[:,0]))*(noise(v,1.3,seed+40)>.55-gold*2.2); c=lerp(c,GOLD*.85,w[:,None]); r=lerp(r,.40,w); m=w*.85; p.v=p.v+N*(w*.004)[:,None]
    if tip is not None: t=tip(v); c=lerp(c,HORN*(.72+.35*noise(v*[1,1,.4],16,3))[:,None],(t*.8)[:,None]); r=lerp(r,.40,t)
    p.col=np.clip(np.clip(c,0,1)**1.18*.80,0,1); p.rough=r; p.metal=m; p.team=np.zeros(n); p.glow=np.zeros(n); return p
def iron(p,rust=.35,base=IRON,rough=.62,seed=3):
    p.col=np.broadcast_to(base,(len(p.v),3)).copy(); p.metal[:]=.85; p.rough[:]=rough; n=np.clip(fbm(p.v,9,4,seed)*1.6+rust-.15,0,1); p.wear(STEEL,.6,5,.38); p.col=lerp(p.col,hexc('#5a3018'),(n*.6)[:,None]); p.metal=p.metal*(1-n*.7); p.rough=lerp(p.rough,.85,n); return p
def wood(p,ax=0,seed=1):
    s=np.full(3,34.); s[ax]=1.6; n=fbm(p.v*s,1,4,seed); k=sst(.12,.40,fbm(p.v*s*1.7,1,3,seed+7)); p.v=p.v+p.normals()*(n*.007-k*.008)[:,None]; p.col=np.clip(WOOD*(.85+.9*n)[:,None]*(1-.75*k)[:,None],0,1); p.rough[:]=.82; p.metal[:]=0; return p.wear(hexc('#75593c'),.35,4)
def box(c,s,R=np.eye(3),bev=.012,n=34,**k):
    s=np.asarray(s,float)/2; g=G(-s-.03,s+.03,max(2*s.max()/n/3,min(s.min()/5,.012)))
    d=np.sqrt(np.maximum(np.abs(g.X)-s[0]+bev,0)**2+np.maximum(np.abs(g.Y)-s[1]+bev,0)**2+np.maximum(np.abs(g.Z)-s[2]+bev,0)**2)-bev; i=np.minimum(np.maximum(np.maximum(np.abs(g.X)-s[0],np.abs(g.Y)-s[1]),np.abs(g.Z)-s[2]),0); g.d=(d+i).astype(F); return g.mesh(**k).xf(R,np.asarray(c,float))
def ball(c,r,n=20,**k): return tube([A(*c)-[0,0,r],A(*c)+[0,0,r]],lambda t:np.sqrt(np.maximum(1-(2*t-1)**2,.002))*r,n,n,**k)
def rope(P,r=.035,bone='hips',turns=9,name='rope'):
    P=np.asarray(P,float); L=np.linalg.norm(np.diff(spline(P,60),axis=0),axis=1).sum(); n=int(L/.008); k=2*np.pi*L*turns
    p=tube(P,r,n,18,disp=lambda t,a:r*.22*np.abs(np.cos(1.5*(a-k*t/3)))-r*.1,col=ROPE,rough=.9,bone=bone,name=name); g=np.abs(np.cos(1.5*(p.a-k*p.t/3))); p.col=ROPE*(.35+.75*g)[:,None]*(1+.25*noise(p.v,40))[:,None]; return p
def wavemask():
    im=np.asarray(Image.open('blatt.png').convert('RGB').crop((403,36,531,104))).astype(float); t=im[...,0]-im[...,2]*.55-im[...,1]*.18; z=8
    t=np.asarray(Image.fromarray(t.astype('f')).resize((128*z,68*z),Image.BICUBIC)); t=gaussian_filter(t,6); th=(np.percentile(t,8)+np.percentile(t,97))/2; b=t>th
    from skimage.morphology import remove_small_objects,remove_small_holes
    return gaussian_filter(remove_small_holes(remove_small_objects(b,max_size=1500),max_size=1500).astype('f'),1.5)
WM=wavemask()
def wsamp(u,v):      # u 0..1 links nach rechts, v 0..1 unten nach oben; ausserhalb 0
    h,w=WM.shape; return map_coordinates(WM,[(1-v)*h,u*w],order=1,mode='constant')
def cloth(p,mask,hem=None,seed=0,dirt=1.):
    n=fbm(p.v,5,4,seed); w=np.clip(.27*(1+.28*n+.16*noise(p.v,170,seed)),.05,1); p.col=np.repeat(w[:,None],3,1); p.team=np.ones(len(p.v)); p.rough[:]=.9
    m=np.clip(mask,0,1)*np.clip(1.15-.5*np.clip(noise(p.v,14,seed+2),0,1),0,1); p.col=lerp(p.col,CREAM*(1+.2*n)[:,None],m[:,None]); p.team=p.team*(1-m)
    if hem is not None: p.col=lerp(p.col,hexc('#94815e')*(1+.3*noise(p.v,60))[:,None],hem[:,None]); p.team=p.team*(1-hem); p.rough=lerp(p.rough,.6,hem)
    s=np.clip(fbm(p.v,2.4,4,seed+5)*1.7-.35,0,.55)*dirt; p.col=lerp(p.col,hexc('#4a4438'),s[:,None]); p.team=p.team*(1-s*.8); return p
def barnacle(c,n,r,bone,seed):
    rg=np.random.default_rng(seed); n=nrm(np.asarray(n,float)); u=nrm(np.cross(n,[.3,.5,.8])); w=np.cross(n,u); a=np.linspace(0,2*np.pi,28,endpoint=False); pr=[(1.05,-.15),(1.,.05),(.82,.40),(.62,.66),(.52,.72),(.42,.66),(.34,.40),(.15,.30),(.01,.30)]
    P=np.array([[c+(u*np.cos(b)+w*np.sin(b))*r*x*(1-.12*(x<.7))*(1+.05*np.sin(5*b+seed)+.04*np.sin(9*b))+n*r*z for b in a] for x,z in pr]); m=len(pr); p=Part(P.reshape(-1,3),grid_f(m,28,False,True),(1,1,1),.8,0,bone=bone,name='barnacle').orient()
    k=np.repeat([.5,.8,1.,1.05,1.,.6,.25,.12,.1],28); p.col=hexc('#aaa294')*(k*(1+.18*np.tile(np.sin(9*a+seed),m)))[:,None]; return p
def cluster(p,mask,n,r,bone,seed):
    rg=np.random.default_rng(seed); N=p.normals(); i=np.flatnonzero(mask(p.v,N)); o=[]
    if not len(i): print('kein Platz',seed); return o
    cs=p.v[rg.choice(i,max(2,n//9))]; t=cKDTree(p.v[i])
    for k in range(n):
        c=cs[rg.integers(len(cs))]+rg.normal(0,.13,3); _,j=t.query(c); o.append(barnacle(p.v[i[j]],N[i[j]],r*rg.uniform(.5,1.25),bone,seed*100+k))
    return o
def weed(at,n,L,bone,seed,out=(0,0,0)):
    rg=np.random.default_rng(seed); o=[]
    for k in range(n):
        s=A(*at)+rg.normal(0,.05,3)*[1,1,.4]; l=L*rg.uniform(.55,1.1); d=rg.normal(0,.05,(4,3)); d[:,2]=0; P=[s+A(*out)*t*.3+d[i]*t*1.6-[0,0,l*t] for i,t in enumerate((0,.33,.66,1.))]
        w=rg.uniform(.018,.034); p=tube(P,lambda t:w*(np.sin(np.pi*np.clip(t*.9+.08,0,1))**.5)*(1+.35*np.sin(t*l*60+k)),46,8,flat=.28,up=rg.normal(0,1,3),col=WEED,rough=.5,bone=bone,name='weed'); p.col=lerp(WEED*rg.uniform(.6,1.2),hexc('#8f8a2c'),(p.t*.6)[:,None])*(1+.25*noise(p.v,40))[:,None]; o.append(p)
    return o
def spike(c,n,r,h,bone,seed=0,bend=.2,name='spike'):
    n=nrm(np.asarray(n,float)); s=np.random.default_rng(seed).normal(0,1,3); s=s-n*(s@n); p=tube([A(*c)-n*h*.15,A(*c)+n*h*.5+s*h*.05,A(*c)+n*h+s*h*bend*.5],lambda t:r*(1-t)**.75+.002,20,14,col=SH,rough=.5,bone=bone,name=name); p.col=lerp(SHD,HORN*1.2,p.t[:,None])*(1+.25*noise(p.v,30))[:,None]; return p
# ------------------------------------------------------------ Teile
def body():
    o=[]; g=G((-1.4,-1.05,.12),(1.5,1.05,.95),.0085); g.d=g.ell((0,0,.70),(1.06,.70,.36)); g.add(g.ell((.82,0,.62),(.42,.40,.20)),.12)
    for s in(1,-1):
        for a in LEGS: d=dirv(a*s); g.add(g.ell(d*[.88,.60,0]+[0,0,.60],(.20,.20,.18)),.08)
        d=dirv(27*s); g.add(g.ell(d*[.95,.95,0]+[0,0,.62],(.22,.22,.19)),.09)
    g.d=np.maximum(g.d,g.Z-.84); p=g.mesh(bone='hips',name='body'); x,y,z=p.v.T; r=np.hypot(x,y); w=np.clip((r-.35)/.5,0,1)*(z<.55); p.v=p.v-p.normals()*((.018)*np.clip(np.abs(np.sin(r*22)),0,1)**6*w)[:,None]; o.append(shell(p,.26,.018,1,.0,ax=lambda v:nrm(v*[1,1,0]),bumps=.6)); o[-1].col*=.55; return o
def rim(t,r):
    """zerrissener Rand aus ungleichen, spitz auslaufenden Platten"""
    t=np.asarray(t,float); n=27; w=t*n/(2*np.pi)+.33*np.sin(3*t+1)+.21*np.sin(7*t); i=np.floor(w); f=w-i; h=(np.sin(i%n*12.9898+4.1)*43758.5453)%1; back=.55+.45*(np.cos(t)<.2)
    tooth=np.minimum(f/.62,(1-f)/.38)**.8*(.5+.8*h)*back; return 1-.05*sst(.8,1,r)+sst(.80,1,r)*(.0*tooth*sst(.62,.78,np.abs(np.cos(t))))+r**6*.02*noise(np.stack(np.broadcast_arrays(np.cos(t)*4,np.sin(t)*4,0*t),-1),1.4,2)
STONE=hexc('#3c3431'); OCH=hexc('#a5713d')
def back(p,rk=.35):
    p.smooth(1); v=p.v; N=p.normals(); n=len(v); R_=np.sqrt((v[:,0]/RX)**2+(v[:,1]/RY)**2); big=fbm(v,2.2,4,3); mid=fbm(v,9,4,5); fine=fbm(v,46,3,4)
    w=v+.10*np.stack([fbm(v,3.2,3,50+k) for k in range(3)],-1); rg=np.random.default_rng(4); sd=v[rg.permutation(n)[:26]]; d,_=cKDTree(sd).query(w,k=2,workers=-1); cr=(1-sst(.0,.022,d[:,1]-d[:,0]))*(noise(v,2.1,41)>-.35)
    w2=v+.05*np.stack([fbm(v,7,3,70+k) for k in range(3)],-1); sd=v[rg.permutation(n)[:240]]; d,_=cKDTree(sd).query(w2,k=2,workers=-1); c2=(1-sst(.0,.010,d[:,1]-d[:,0]))*(noise(v,3.3,47)>.05)
    ri=np.maximum(sst(.90,.98,R_+.05*mid+.02*noise(v,16,8))*sst(1.0,.8,v[:,2])*.55,.25*sst(ZR+.06,ZR-.03,v[:,2]+.11*mid+.05*noise(v,16,8))); st=np.abs(np.sin(R_*30+2.5*big)); h=.013*mid+.006*fine-.013*cr-.006*c2+.004*st**3*(1-ri)+.022*ri*np.clip(.5+noise(v,11,9),0,1)
    c=STONE*(1+.45*big+.45*mid+.30*fine)[:,None]; c=lerp(c,hexc('#6e6258'),(sst(.10,.45,mid+.5*fine)*.5)[:,None]); c=lerp(c,hexc('#2a221d'),(c2*.6)[:,None]); e=np.clip(cr*.8,0,1); c=lerp(c,OCH*(.55+.4*noise(v,30,3))[:,None],(e*.75)[:,None])
    c=lerp(c,lerp(SH*.85,OCH,np.clip(.35+.9*mid,0,1)[:,None])*(1+.3*fine)[:,None],(ri*rk)[:,None]); p.v=v+N*h[:,None]; p.col=np.clip(c,0,1); p.rough=np.clip(.66+.2*fine+.1*cr-.12*sst(.1,.5,big),.35,.95); p.metal=np.zeros(n); p.team=np.zeros(n); p.glow=np.zeros(n); return p
def knobs(p):
    """wenige grosse, stumpfe Hoecker auf dem Panzer, vorn und hinten, nicht unter Decke und Riemen"""
    o=[]; N=p.normals(); rg=np.random.default_rng(12); v=p.v; ok=np.flatnonzero((N[:,2]>.1)&((v[:,0]>.62)|(v[:,0]<-1.0))&(np.abs(np.abs(v[:,1])-.36)>.12)); used=[]
    for i in rg.permutation(ok):
        if len(used)>=17: break
        if all(np.linalg.norm(v[i]-u)>.19 for u in used): used.append(v[i]); r_=rg.uniform(.026,.048); o.append(spike(v[i],N[i]+rg.normal(0,.12,3),r_,r_*rg.uniform(.9,1.5),'hips',len(used)))
    AN=np.r_[-.70,-.50,-.32,.32,.50,.70,np.linspace(np.pi-.66,np.pi+.66,8)]; R2=np.random.default_rng(77); nu,nv=int(110*q),int(90*q)
    for lay in(1,0):
        for j,a0 in enumerate(AN):          # breite gebrochene Schindelplatten, Basalt mit Ockerkante, zwei Lagen
            hin=abs(a0)>1.5; a=a0+R2.normal(0,.02)+lay*.085; dw=R2.uniform(.125,.155)*(1.15 if hin else .85); u=np.linspace(-1,1,nu)[:,None]; t=np.linspace(0,1,nv)[None]; L_=R2.uniform(.90,1.10)*(1.13 if hin else 1.07)-.20*lay; f0=.83-.05*lay; pk=R2.uniform(-.35,.35)
            ed=1-.10*np.abs(u-pk)**1.5-.035*np.abs(noise(np.stack([u*5+j*3.1,0*u,0*u],-1),1.,lay+5)); f=f0+(L_*ed-f0)*t; th=a+dw*u*(1-.10*t**3); X=RX*f*np.cos(th); Y=RY*f*np.sin(th); fo=np.maximum(f-1,0); Z=topz(X,Y)-.045+.080*sst(0,.40,t)+.016*(1-lay)+.055*t**2*(1-.5*u**2)+.022*(1-u**2)-fo*.75; P=np.stack(np.broadcast_arrays(X,Y,Z),-1)
            p=sheet(P,.034,wu=True,edge=.02,bone='hips',name='plate2',c=(0,0,0)); T=np.broadcast_to(t,P.shape[:2]).ravel(); T=np.r_[T,T]; U=np.broadcast_to(np.abs(u),P.shape[:2]).ravel(); U=np.r_[U,U]
            rr=np.sqrt((p.v[:,0]/RX)**2+(p.v[:,1]/RY)**2); T=np.clip((rr-f0)/(L_-f0),0,1); U=np.clip(np.abs((np.arctan2(p.v[:,1]/RY,p.v[:,0]/RX)-a+np.pi)%(2*np.pi)-np.pi)/dw,0,1)
            v0=p.v.copy(); p=back(p,0.); p.v=v0+(p.v-v0)*.28; v=p.v; ew=np.clip(sst(.80,.99,T+.09*noise(v,14,j))+.55*sst(.86,1,U)*T+.25*np.clip(fbm(v,20,3,9),0,1),0,1); p.col=np.clip(lerp(STONE*(.85+.6*fbm(v,9,3,j)+.3*fbm(v,40,2,j))[:,None],lerp(OCH,SH*.8,.45)*(.9+.4*noise(v,24,3))[:,None],(ew*.75)[:,None]),0,1); o.append(p)
            if hin and lay==0:
                e=A(RX*.86*np.cos(a),RY*.86*np.sin(a),0); e[2]=topz(e[0],e[1])+.05; o.append(spike(e,A(np.cos(a),np.sin(a),1.),.034,R2.uniform(.08,.14),'hips',200+j,.35))
    for j,a in enumerate(np.linspace(.62,2*np.pi-.62,34)):       # Dornen am Rand, hinten groesser
        a+=.05*np.sin(j*5.1); bk=.5-.5*np.cos(a); q_=A(RX*np.cos(a)*.95,RY*np.sin(a)*.95,0); q_[2]=topz(q_[0],q_[1])+.02; o.append(spike(q_,A(np.cos(a),np.sin(a),.75),.020+.016*bk,.045+.065*bk*(.6+.4*np.sin(j*2.3)),'hips',60+j,.3))
    return o
def carapace():
    nu,nv=int(1100*q),int(520*q); t=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]; r=np.linspace(.03,1,nv)[None]**.8; c,s=np.cos(t),np.sin(t)
    sc=rim(t,r)
    X,Y=RX*r*c*sc,RY*r*s*sc; Z=dome(RX*r*c,RY*r*s)-.05*sst(.90,1,r)**1.5+.03*sst(.78,.9,r)+.020*np.sin(5*t+1)*r**5; P=np.stack(np.broadcast_arrays(X,Y,Z),-1)
    g=.010*np.abs(np.sin(r*34+2.*fbm(P,1.6,2,4)))**.6*sst(.3,.9,r); p=sheet(P,.06,disp=g,wu=True,edge=.05,bone='hips',name='carapace',c=(0,0,0)); return [back(p)]

def topz(x,y):
    """Oberkante Panzer an (x,y), auch ausserhalb des Randes nach unten weiter"""
    r=np.sqrt((x/RX)**2+(y/RY)**2); return dome(x,y)-.05*sst(.90,1,np.minimum(r,1))**1.5+.03*sst(.78,.9,np.minimum(r,1))
def straps():
    """zwei breite Lederriemen laengs ueber den Panzer, Naht, Nieten, um den Rand geschlagen"""
    o=[]
    for y0 in(-.36,.36):
        xe=RX*np.sqrt(1-(y0/RY)**2)*.985; x=xe*np.sin(np.linspace(-1,1,33)*np.pi/2); P=[(a,y0,topz(a,y0)+.050-.020*(abs(a+.15)>.75)) for a in x]; P=[(-xe-.045,y0,ZR-.16),(-xe-.06,y0,ZR-.05)]+P[1:-1]+[(xe+.06,y0,ZR-.05),(xe+.045,y0,ZR-.16)]
        C=spline(np.asarray(P,float),700); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S_=np.array([0,1.,0]); N=np.cross(T,S_); w=np.linspace(-1,1,60); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
        W=.088*(1+.03*noise(np.stack([L*6,0*L,0*L+y0],-1),1,3)); h=.004*fbm(np.stack([np.repeat(L[:,None],60,1)*6,np.repeat(w[None],700,0),0*np.repeat(w[None],700,0)],-1),2,3,5)+.007*sst(.72,.80,np.abs(w))[None]*(1-sst(.93,1.,np.abs(w)))[None]
        Q=C[:,None]+S_*(W[:,None,None]*w[None,:,None])+N[:,None]*h[...,None]*1.; p=sheet(Q,.022,bone='hips',name='strap'); p.col=np.broadcast_to(LEA*1.5,p.v.shape).copy(); p.rough[:]=.62; p.mott(.4,9).wear(hexc('#8a6a46'),.6,5); o.append(p)
        for i in range(24,690,34):
            for t in(-.058,.058): o.append(iron(ball(C[i]+S_*t+N[i]*.006,.0115,9,bone='hips',name='rivet'),.2,hexc('#6b665e')))
    for x0,dx in((.53,.10),(-.83,-.10)):       # breite Baender quer an beiden Kanten der Decke
        for sg in(1,-1):
         w=np.linspace(.225,1,30)*sg; ye=RY*np.sqrt(1-(x0/RX)**2); P=[]
         for a in w:
             y=ye*np.sin(np.clip(a/.86,-1,1)*np.pi/2); f=max(abs(a)-.86,0)/.14; P.append((x0+dx*abs(a)**2,y+np.sign(a)*(.055-.03*f),topz(x0,y*.999)+.060*(1-sst(.7,.86,abs(a)))+.02-f*.30))
         C=spline(np.asarray(P,float),700); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S_=np.array([1.,0,0]); S_=S_-T*(T@S_)[:,None]; S_=nrm(S_); N=np.cross(S_,T); w=np.linspace(-1,1,60); h=.007*sst(.72,.80,np.abs(w))*(1-sst(.93,1.,np.abs(w)))
         Q=C[:,None]+S_[:,None]*(.072*w)[None,:,None]+N[:,None]*h[None,:,None]; p=sheet(Q,.022,bone='hips',name='strap'); p.col=np.broadcast_to(LEA*1.5,p.v.shape).copy(); p.rough[:]=.62; p.mott(.4,9).wear(hexc('#8a6a46'),.6,5); o.append(p)
         for i in range(16,690,32):
             for t in(-.047,.047): o.append(iron(ball(C[i]+S_[i]*t+N[i]*.008,.0125,9,bone='hips',name='rivet'),.2,hexc('#6b665e')))
    return o
def holes(p,we,seed,f=17.,th=.52):
    """ausgerissene Loecher: Flaechen fallen weg, wo das Rauschen (nur aus y,z) hoch und das Gewicht we gross ist"""
    q_=p.v*[.55,.55,1]; n=noise(q_,f,seed)+.35*noise(q_,f*2.7,seed+4); k=n>th+(1-we)*3; rim_=sst(th-.35,th,n-(1-we)*3); p.col=p.col*(1-.45*rim_)[:,None]; p.f=p.f[~k[p.f].any(1)]; return p
def blanket():
    """Wolldecke quer ueber den Panzer, geschlossen unter dem Sattel, haengt ueber beide Flanken, zerrissener Saum, helle Borte"""
    nu,nv=int(560*q),int(900*q); u=np.linspace(0,1,nu)[:,None]; w=np.linspace(-1,1,nv)[None]; aw=np.abs(w); x=-.72+1.14*u; x=x+(x+.15)*.16*aw**2
    # Bogen quer: auf dem Panzer bis zum Rand, danach frei fallend
    ye=RY*np.sqrt(np.maximum(1-(x/RX)**2,.05)); a=np.minimum(aw/.60,1.); y=ye*np.sin(a*np.pi/2)*1.0; z=topz(x,np.minimum(y,ye*.999)); f=np.maximum(aw-.60,0)/.40
    rag=noise(np.concatenate([np.broadcast_to(u*26,(nu,nv))[...,None],np.zeros((nu,nv,1)),np.sign(w)[...,None]*np.ones((nu,1,1))*3],-1),1,7); fold=np.sin(u*2*np.pi*4.3+2.3*np.sin(u*6.1+np.sign(w))+np.sign(w)*.8)*(.75+.45*np.sin(u*11+2*np.sign(w)))+.35*np.sin(u*31+3*np.sin(u*9)+w*2); fr=sst(.18,.85,aw)
    y=y+.045+.10*sst(.6,1,aw)+.055*sst(.34,.60,aw)+.05*f+sst(.30,.8,aw)*(.030+.075*np.maximum(fold,-.35)); z=z-f*(.24+.085*rag+.035*np.sin(u*9+w))*1.; x=x+.050*fr*np.cos(u*2*np.pi*5.5+1.2*np.sin(u*7)+np.sign(w)*.8)
    z=z+.036*(1-sst(.6,.8,aw))+.006*fbm(np.stack(np.broadcast_arrays(x,y*np.sign(w),0*x),-1),4,3,5); P=np.stack(np.broadcast_arrays(x,y*np.sign(w),z),-1); P=np.where(np.abs(P[...,1:2])<.05,P*[1,1,1],P)
    i=np.abs(w[0]).argsort()[:nv//8]; i.sort(); 
    P[:,i,1]=np.linspace(P[:,i[0],1],P[:,i[-1],1],len(i)).T; p=sheet(P,.014,bone='hips',name='blanket'); U,Wd=np.broadcast_arrays(u,aw); m=((np.abs(Wd-.925-.004*np.sin(U*60))<.014)).astype(float); he=np.zeros_like(m); L=lambda a_:np.r_[a_.ravel(),a_.ravel()]; p=cloth(p,L(m),L(he),21,.9); p.col=p.col*.50; return [holes(p,L(sst(.72,.90,Wd)*(1-sst(.985,1.,Wd))),19)]
def face():
    o=[]
    for s in(1,-1):
        n='L' if s>0 else 'R'; b=A(1.12,s*.21,.66); t=b+A(.25,s*.055,.21); p=tube([b-[.08,0,.02],b+[.08,s*.01,.05],t],[.080,.062,.050,.058],70,34,bone='eye'+n,name='stalk'); p=shell(p,0,0,11+s,0,bumps=.4); p.col=lerp(p.col,hexc('#a07c54'),.45); o.append(p)
        e=tube([t-[.02,0,.045],t+[.03,0,.105]],lambda x:np.sqrt(np.maximum(1-(2*x-1)**2,.002))*.066,60,40,col=hexc('#07080a'),rough=.08,bone='eye'+n,name='eye'); o.append(e)
        p=tube([(1.02,s*.17,.60),(1.22,s*.21,.48),(1.28,s*.16,.36),(1.25,s*.075,.28)],lambda t:.062*(1-t)**.6+.004,110,36,flat=1.15,bone='jaw',name='mouth'); p=shell(p,.10,.004,20+s,0,bumps=0); p.col=lerp(p.col,OCH*.6,(p.t*.7)[:,None]) if hasattr(p,'t') else p.col; o.append(p)
        p=tube([(1.06,s*.25,.70),(1.25,s*.18,.66),(1.33,s*.08,.56),(1.31,s*.012,.44)],[.085,.090,.062,.010],110,40,flat=1.25,bone='jaw',name='mouth'); p=shell(p,.12,.005,24+s,0,bumps=0); p.col=lerp(p.col,OCH*.8,.35); o.append(p)
        for j in range(3): p=tube([(1.04,s*(.03+.045*j),.55),(1.14,s*(.035+.045*j),.50),(1.13,s*(.02+.03*j),.40+.015*j)],lambda t:.024*(1-t)**.5+.003,50,16,bone='jaw',name='mouth'); p.col=hexc('#4a3322')*(1+.4*noise(p.v,40))[:,None]; o.append(p)
        o.append(tube([(1.12,s*.08,.66),(1.32,s*.15,.76),(1.46,s*.30,.66)],lambda x:.010*(1-x)+.002,70,8,disp=lambda t,a:.002*np.sin(t*160),col=hexc('#7d5a38'),rough=.6,bone='jaw',name='feeler'))
    return o
def seg(P,R,rings,bone,seed,tip=False,flat=1.,n=170,m=84,name='leg'):
    """Glied mit uebereinander greifenden Ringplatten"""
    rr=np.array(R,float); r=lambda t:np.interp(t,np.linspace(0,1,len(rr)),rr)
    def d(t,a): x=t*rings+.04*np.sin(2*a+seed)+.11*np.abs(((a*6/6.2832+.13*seed)%1)*2-1); f=x%1; return r(t)*(.20*f**1.3-.20*sst(.93,1.,f)-.04+.012*np.sin(9*a+seed))*(t<.985)
    p=tube(P,r,n,m,flat=flat,disp=d,bone=bone,name=name); f=(p.t*rings+.04*np.sin(2*p.a+seed)+.11*np.abs(((p.a*6/6.2832+.13*seed)%1)*2-1))%1; T=p.t.copy(); p=shell(p,0 if tip else .13,.0035,seed,.05,bumps=0 if tip else .3,ax=nrm(np.asarray(P[-1],float)-np.asarray(P[0],float)))
    j=sst(.88,.97,f)*(T<.98); p.col=lerp(p.col,DK,(j*.75)[:,None]); w=sst(.62,.82,f)*(1-j); p.col=lerp(p.col,HORN*1.15,(w*.7)[:,None])
    if tip: k=sst(.45,1,T); p.col=lerp(p.col,HORN*(.8+.3*noise(p.v,20,2))[:,None],(k*.75)[:,None]); p.rough=lerp(p.rough,.42,k)
    return p
LEGP={}                                    # Gelenkpunkte je Bein
def legpts(i,s):
    H=A((.74,.22,-.36,-.84)[i],s*(.62,.78,.76,.58)[i],.50); T=A((1.12,.32,-.70,-1.46)[i],s*(1.20,1.66,1.74,1.38)[i],0.); D=T-H; D[2]=0; L=np.linalg.norm(D); d=D/L; f=lambda r,z:H*[1,1,0]+D*r+[0,0,z]; return H,f(.40,.62),f(.76,.50),T,d
def leg(i,s):
    n='%d%s'%(i+1,'L' if s>0 else 'R'); H,K,E,T,d=legpts(i,s); k=i*10+(3 if s>0 else 5); sd=100+k; up=(0,0,1); o=[]
    o.append(seg([H-d*.14,H+(K-H)*.5+[0,0,.03],K],[.156,.168,.160,.146],3,'hip'+n,sd,flat=.95)); o.append(seg([K-(E-K)*.06,(K+E)/2+[0,0,.05],E],[.142,.146,.130,.112],3,'knee'+n,sd+1,flat=.9,n=130))
    o.append(seg([E-d*.03+[0,0,.02],E+d*.13-[0,0,.11],E*[1,1,0]+(T-E)*[1,1,0]*.98+[0,0,.24]+d*.05,T],[.140,.130,.092,.044,.002],1,'foot'+n,sd+2,True,flat=.82,n=190))
    for c,r,b in((K,.118,'knee'+n),(E,.092,'foot'+n)): p=ball(c,r,36,col=LEA,rough=.55,bone=b,name='joint'); p.v=p.v+p.normals()*(.012*ridged(p.v,14,2))[:,None]; p.mott(.4,8); o.append(p)
    
    return o
def basis(f,u): f=nrm(A(*f)); s=nrm(np.cross(A(*u),f)); return np.stack([f,s,np.cross(f,s)],1)
def teeth(P,rad,n,r,bone,R,t0,seed,mid):
    C=spline(P,200); o=[]; rg=np.random.default_rng(seed)
    for k in range(n): i=int(48+128*k/(n-1)); T=nrm(C[min(i+3,199)]-C[i-3]); d=mid-C[i]; d=d-T*(d@T); d[1]=0; d=nrm(d); c=C[i]+d*np.interp(i/199,np.linspace(0,1,len(rad)),rad)*.93; h=r*rg.uniform(.75,1.5)*(1-.45*k/n); o.append(spike(R@c+t0,R@d,h*.80,h*1.30,bone,seed+k,0,'tooth'))
    return o
CL={'R':(A(1.08,-1.10,.74),A(1.28,-1.45,1.06),basis((.70,.70,.03),(-.12,.12,1)),.64),'L':(A(1.16,.80,.60),A(1.32,.98,.86),basis((.74,.67,.05),(-.12,-.08,1)),.33)}   # Ellbogen, Handgelenk, Richtung, Groesse
KLEIN=.68      # the small claw is painted in full size and made smaller afterwards (zusammen.py, joints in rbau.py)
def claw(big):
    s=-1 if big else 1; n='R' if big else 'L'; k=CL[n][3]; o=[]; sd=300 if big else 340
    E,W,R,_=CL[n]; vx=.0072 if big else .0045
    S=A(.92,s*.50,.60); aR=(.20,.23,.22,.20) if big else (.115,.13,.125,.105)
    o.append(seg([S-(E-S)*.1,(S+E)/2-[0,0,.03],E],aR,4,'arm'+n,sd,n=170,m=100)); p=ball(E,aR[2]*.92,44,col=LEA,rough=.55,bone='wrist'+n,name='joint'); p.mott(.4,8); o.append(p)
    o.append(seg([E-(W-E)*.35,(E+W)/2,W+R@A(.25*k,0,0)],[aR[2]*.95,aR[2]*1.08,(.40*k+.02)],2,'wrist'+n,sd+1,n=110,m=100))
    T=W+R@A(.62*k,0,0); f=1.25*k                                          # Mitte der Hand
    c_=.57; px=lambda Q:np.array([((x-85)/268*1.72-.57,0,(190-y)*.0053) for x,y,_ in Q])/c_*k; pr=lambda Q:np.array([q_[2] for q_ in Q])*.0053/c_*k; ip=lambda V_,m:np.interp(np.linspace(0,1,m),np.linspace(0,1,len(V_)),V_); NS=26
    lo=[(138,222,50),(168,258,48),(210,272,40),(255,280,28),(295,272,18),(336,235,.8)]; up=[(134,182,50),(146,138,49),(185,108,42),(235,95,29),(290,102,18),(354,147,.8)]
    def horn(Q):
        C=spline(px(Q),NS); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(px(Q),axis=0),axis=1)**.5)]; return C,np.interp(np.linspace(0,1,NS),d/d[-1],pr(Q))
    L,Lr=horn(lo); U,Ur=horn(up); Lr,Ur=(Lr,Ur) if big else (Lr*1.02,Ur*1.0); tp=lambda C:(lambda v:sst(.62,.98,cKDTree(C).query(v)[1]/(NS-1.))); yk=1.28
    def finger(C,Cr,palm):
        m=Cr.max(); g=G(C.min(0)-[m*1.15,m*1.15,m*1.15],C.max(0)+[m*.6,m*1.15,m*1.15],vx); d=np.full(g.n,9,F)
        for a in range(NS-1): d=smin(d,g.cap(C[a],C[a+1],Cr[a],Cr[a+1]),.018*k)
        g.d=d
        if palm: g.add(g.ell(px([(150,212,0)])[0]-A(.02,0,0)*k,A(.62,.50,.62)*k),.10*k); g.add(g.cap(A(-.62,0,0)*k,A(-.1,0,-.05)*k,.34*k,.42*k),.12*k)
        return g
    p=finger(L,Lr,True).mesh(bone='claw'+n,name='claw'); p=shell(p,.20*k**.6,.026*k**.6,sd+2,0.,tip=tp(L),ax=(1,0,0)); p.v[:,1]*=.84; p=p.copy(p.v@R.T+T); p.orient(); o.append(p); hand=p
    p=finger(U,Ur,False).mesh(bone='pinch'+n,name='claw'); p=shell(p,.20*k**.6,.026*k**.6,sd+3,0.,tip=tp(U),ax=(1,0,0)); p.v[:,1]*=.84; p=p.copy(p.v@R.T+T); p.orient(); o.append(p); top=p
    for C_,cr,b_,sx in((L,Lr,'claw'+n,20),(U,Ur,'pinch'+n,50)): o+=teeth(C_,cr,12 if big else 8,(.20 if big else .19)*k,b_,R,T,sd+sx,px([(268,190,0)])[0])
    if big:
        bk=lambda v,N:(((v-T)@R)[:,0]<.55)&((N@R)[:,0]<.25); o+=cluster(hand,bk,60,.040,'claw'+n,1); o+=cluster(top,bk,60,.040,'pinch'+n,2)
        pass
        for a in range(8): u=U[4+2*a]; o.append(spike(T+R@(u+nrm(u-px([(250,190,0)])[0])*Ur[4+2*a]*.92),R@nrm(u-px([(268,190,0)])[0]),(.036),.085-.005*a,'pinch'+n,a))
    
    return o
Z0=ZR+ZT
def seat():
    """Ledersattel: Mulde, Wulst vorn und hinten"""
    x0=-.24; g=G((-.75,-.42,1.20),(.28,.42,1.85),.0075); X=g.X-x0; top=Z0+.10+.13*sst(.12,.36,-X)+.09*sst(.16,.36,X); sh=np.maximum((np.abs(X)/.40)**2.6+(np.abs(g.Y)/.27)**2.6,1e-4)**.385-1
    dz=dome(g.X,g.Y)+.035; g.d=np.maximum(np.maximum(sh*.27,g.Z-top+.9*g.Y**2),dz-g.Z).astype(F); p=g.mesh(col=LEA*1.6,rough=.6,bone='hips',name='seat'); p.smooth(2); p.v=p.v+p.normals()*(.004*fbm(p.v,12,3,4))[:,None]; p.mott(.4,9).wear(hexc('#8a6a46'),.7,5); return [p]
def build():
    c_=carapace(); o=body()+c_+knobs(c_[0])+blanket()+straps()+face()+seat()
    for i in range(4): o+=leg(i,1)+leg(i,-1)
    return o+claw(True)+claw(False)
if __name__=='__main__':
    import sys,time,pickle; t=time.time(); P=build(); print('Teile',len(P),'Punkte',sum(len(p.v) for p in P),round(time.time()-t,1),'s'); a=np.concatenate([p.v for p in P]); print(a.min(0).round(2),a.max(0).round(2)); pickle.dump(P,open('teile.pkl','wb'))
