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
LEGS=[58,86,114,143]                      # Richtung der Beine (Grad)
RX,RY,ZR,ZT=1.66,1.88,1.80,.62           # Panzer: halbe Laenge, halbe Breite, Randhoehe, Woelbung
def dirv(a): a=np.radians(a); return np.array([np.cos(a),np.sin(a),0.])
def dome(x,y): r2=np.clip((x/RX)**2+(y/RY)**2,0,1.2); return ZR+ZT*np.clip(1-r2,0,1)**.72+.05*np.exp(-((x-1.2)/.3)**2)
def cells(v,size,seed=0,warp=.35):
    """Plattenmuster: Abstand zur Fuge (0 = Fuge), Nummer der Platte"""
    rg=np.random.default_rng(seed); lo,hi=v.min(0),v.max(0); n=max(8,len(v)//200000+1)
    c=v[rg.permutation(len(v))[:min(len(v),60000)]]; keep=[]; t=np.floor((c-lo)/size).astype(int); _,i=np.unique(t@[1,1009,1009**2],return_index=True); s=c[i]
    w=v+size*warp*np.stack([fbm(v,1.6/size,2,seed+k) for k in range(3)],-1); d,j=cKDTree(s).query(w,k=2,workers=-1); return (d[:,1]-d[:,0])/size,j[:,0]
def shell(p,size=.30,relief=.014,seed=0,gold=.10,tip=None,rough=.58,ax=None,bumps=1.):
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
        m=rg.permutation(n)[:max(4,int(n**.5*1.0*bumps))]; d,_=cKDTree(v[m]).query(v,workers=-1); r0=.020; b=np.exp(-(d/r0)**2); h=h+.013*b; c=lerp(c,SH*1.25,(b*.5)[:,None]); c=c*(1-.35*np.exp(-((d-r0*1.8)/(r0*.7))**2))[:,None]
    pit=np.clip(noise(v,42,seed+8)*2.6-1.55,0,1); h=h-.004*pit; p.v=v+N*h[:,None]
    c=lerp(c,SHR,(sst(.0,.5,fbm(v,2.6,3,seed+12))*.45)[:,None]); c=lerp(c,SHB,(sst(.05,.45,fbm(v,3.2,3,seed+15))*.40)[:,None]); c=lerp(c,SHD,(np.clip(.16+big*1.4+mid*.6,0,1)*.62)[:,None]); c=c*(1+.22*fine+.18*mid)[:,None]; c=lerp(c,hexc('#2e2014'),np.clip(g*1.10+pit*.40,0,.95)[:,None])
    under=1-sst(-.9,.0,N[:,2]); c=lerp(c,SHD*.55,(under*.5)[:,None]); r=np.clip(rough+.12*fine+.25*g-.22*sst(.05,.5,-big),.30,.95); m=np.zeros(n)
    if gold:
        w=v+.25*np.stack([fbm(v,3,3,seed+50+k) for k in range(3)],-1); sd=v[rg.permutation(n)[:max(3,int(8*np.ptp(v,axis=0).max()))]]; d,_=cKDTree(sd).query(w,k=2,workers=-1); w=(1-sst(.004,.013,d[:,1]-d[:,0]))*(noise(v,1.3,seed+40)>.55-gold*2.2); c=lerp(c,GOLD*.85,w[:,None]); r=lerp(r,.40,w); m=w*.85; p.v=p.v+N*(w*.004)[:,None]
    if tip is not None: t=tip(v); c=lerp(c,HORN*(.72+.35*noise(v*[1,1,.4],16,3))[:,None],(t*.8)[:,None]); r=lerp(r,.40,t)
    p.col=np.clip(np.clip(c,0,1)**1.24*.76,0,1); p.rough=r; p.metal=m; p.team=np.zeros(n); p.glow=np.zeros(n); return p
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
    k=np.repeat([.22,.45,.85,1.05,1.,.5,.15,.05,.04],28); p.col=hexc('#9c9382')*(k*(1+.18*np.tile(np.sin(9*a+seed),m)))[:,None]; return p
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
        w=rg.uniform(.022,.040); p=tube(P,lambda t:w*(np.sin(np.pi*np.clip(t*.9+.08,0,1))**.5)*(1+.35*np.sin(t*l*60+k)),46,8,flat=.28,up=rg.normal(0,1,3),col=WEED,rough=.5,bone=bone,name='weed'); p.col=lerp(WEED*rg.uniform(.6,1.2),hexc('#8f8a2c'),(p.t*.6)[:,None])*(1+.25*noise(p.v,40))[:,None]; o.append(p)
    return o
def spike(c,n,r,h,bone,seed=0,bend=.2,name='spike'):
    n=nrm(np.asarray(n,float)); s=np.random.default_rng(seed).normal(0,1,3); s=s-n*(s@n); p=tube([A(*c)-n*h*.15,A(*c)+n*h*.5+s*h*.05,A(*c)+n*h+s*h*bend*.5],lambda t:r*(1-t)**.75+.002,20,14,col=SH,rough=.5,bone=bone,name=name); p.col=lerp(SHD,HORN*1.2,p.t[:,None])*(1+.25*noise(p.v,30))[:,None]; return p
# ------------------------------------------------------------ Teile
def body():
    o=[]; g=G((-1.65,-1.75,.50),(1.75,1.75,2.0),.0125); g.d=g.ell((0,0,1.60),(1.36,1.54,.86)); g.add(g.ell((.95,0,1.42),(.62,.80,.42)),.25)
    for s in(1,-1):
        for a in LEGS: d=dirv(a*s); g.add(g.ell(d*[1.18,1.32,0]+[0,0,1.22],(.36,.36,.34)),.16)
        d=dirv(27*s); g.add(g.ell(d*[1.35,1.45,0]+[0,0,1.35],(.42,.42,.40)),.18)
    g.d=np.maximum(g.d,g.Z-1.93); p=g.mesh(bone='hips',name='body'); x,y,z=p.v.T; r=np.hypot(x,y); w=np.clip((r-.35)/.5,0,1)*(z<1.3); p.v=p.v-p.normals()*(.035*np.clip(np.abs(np.sin(r*13)),0,1)**6*w)[:,None]; o.append(shell(p,.26,.018,1,.0,ax=lambda v:nrm(v*[1,1,0]),bumps=.6)); return o
def rim(t,r):
    c,s=np.cos(t),np.sin(t); sc=1+r**6*(.030*np.abs(np.sin(9.5*t+1.3*np.sin(2.3*t)))+.03*noise(np.stack([c*2,s*2,0*c],-1),1.4,2)-.02); return np.where(np.cos(t)>.86,sc+.05*r**4*(np.cos(t)-.86)/.14,sc)
def carapace():
    nu,nv=int(1100*q),int(520*q); t=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]; r=np.linspace(.03,1,nv)[None]**.8; c,s=np.cos(t),np.sin(t)
    sc=rim(t,r)
    X,Y=RX*r*c*sc,RY*r*s*sc; Z=dome(RX*r*c,RY*r*s)-.16*sst(.86,1,r)**1.5+.02*np.sin(5*t+1)*r**5; P=np.stack(np.broadcast_arrays(X,Y,Z),-1)
    g=.010*np.abs(np.sin(r*34+2.*fbm(P,1.6,2,4)))**.6*sst(.3,.9,r); p=sheet(P,.095,disp=g,wu=True,edge=.05,bone='hips',name='carapace',c=(0,0,0)); p=shell(p,.26,.010,5,.12,ax=lambda v:nrm(v*[1,1,0])); return [p]
def saddle():
    nu,nv=int(1000*q),int(420*q); t=np.linspace(0,2*np.pi,nu,endpoint=False)[:,None]; r=np.linspace(.02,1,nv)[None]; c,s=np.cos(t),np.sin(t); e=.955+.012*np.sin(3*t+.5)+.018*noise(np.stack([c,s,0*c],-1),4,3); R=r*e
    sc=rim(t,R)*(1+.025*R**4); X,Y=RX*R*c*sc,RY*R*s*sc; fold=.018*r**3*np.sin(17*t+2*np.sin(3*t))+.012*fbm(np.stack(np.broadcast_arrays(X,Y,0*X),-1),2.2,3,8); Z=dome(RX*R*c,RY*R*s)+.085+fold-.03*r**14-.16*sst(.86,1,R)**1.5+.02*np.sin(5*t+1)*R**5; P=np.stack(np.broadcast_arrays(X,Y,Z),-1)
    p=sheet(P,.03,wu=True,bone='hips',name='saddle',c=(0,0,0)); T,Rr=np.broadcast_arrays(t,r); m=np.zeros(T.shape)
    for a,w,f,z0,h in((-2.72,.78,0,.42,.50),(-1.78,.86,0,.46,.46),(-.86,.70,0,.40,.52),(.10,.60,1,.52,.40),(.92,.80,1,.42,.50),(1.86,.84,1,.46,.46),(2.80,.72,1,.44,.48)):
        d=(T-a+np.pi)%(2*np.pi)-np.pi; u=d/w+.5; u=u if f else 1-u; m=np.maximum(m,wsamp(u,1-(Rr-(.925-h))/h)*(np.abs(d)<w*.5))
    he=sst(.948,.953,Rr+.022*np.abs(np.sin(11*T+np.sin(3*T)))); L=lambda a:np.r_[a.ravel(),a.ravel()]; return [cloth(p,L(np.maximum(m*(Rr<.92),0)),L(he),4)]
def straps():
    o=[]
    for y in(-.66,.60): x=np.linspace(-1.42,1.36,12); o.append(rope([(a,y+.05*np.sin(a*3),dome(a,y)+.14) for a in x],.042))
    y=np.linspace(-1.62,1.62,12); o.append(rope([(-.42+.05*np.sin(b*3),b,dome(-.42,b)+.15) for b in y],.042))
    for k,(x,y) in enumerate(((1.36,.60),(1.36,-.66),(-1.42,.60),(-1.42,-.66),(-.42,1.62),(-.42,-1.62))):
        d=nrm(A(x/RX,y/RY,0)); a=A(x,y,dome(x,y)+.13); o.append(rope([a,a+d*.20-[0,0,.10],a+d*.16-[0,0,.34],a+d*.02-[0,0,.42]],.040)); o.append(rope([a+[.05,0,.03],a+[0,.06,.05],a+[-.05,0,.02],a+[0,-.06,.02],a+[.05,0,.05]],.032,turns=6)); o+=weed(a+d*.18-[0,0,.18],12,.95,'hips',60+k,d)
    for k,g_ in enumerate((40,72,128,160,200,232,288,320)): d=dirv(g_); a=A(RX*d[0]*1.0,RY*d[1]*1.0,ZR-.06); o+=weed(a,7,.62,'hips',160+k,d)
    return o
def face():
    o=[]
    for s in(1,-1):
        n='L' if s>0 else 'R'; b=A(1.42,s*.42,1.66); t=b+A(.20,s*.10,.60); p=tube([b-[.15,0,.05],b+[.10,s*.02,.16],t],[.12,.095,.085,.10],70,34,bone='eye'+n,name='stalk'); p=shell(p,0,0,11+s,0,bumps=.4); p.col=lerp(p.col,hexc('#a07c54'),.45); o.append(p)
        e=tube([t-[0,0,.05],t+[.02,0,.27]],lambda x:np.sqrt(np.maximum(1-(2*x-1)**2,.002))*.105,60,40,col=hexc('#07080a'),rough=.08,bone='eye'+n,name='eye'); o.append(e)
        for k,(y,z,l) in enumerate(((.13,1.38,.40),(.30,1.42,.44))):      # Mundwerkzeuge
            p=tube([(1.42,s*y,z+.12),(1.64,s*(y+.02),z-.04),(1.66,s*(y-.02),z-l*.8)],[.10,.115,.10,.03],70,30,flat=1.2,bone='jaw',name='mouth'); o.append(shell(p,.16,.006,20+k,.0,bumps=0))
        o.append(tube([(1.55,s*.16,1.66),(1.95,s*.32,1.86),(2.25,s*.62,1.66)],lambda x:.018*(1-x)+.004,70,8,disp=lambda t,a:.002*np.sin(t*160),col=hexc('#7d5a38'),rough=.6,bone='jaw',name='feeler'))
    o+=weed((1.70,0,1.52),14,.85,'jaw',5,(1,0,0)); return o
def seg(P,R,rings,bone,seed,tip=False,flat=1.,n=170,m=84,name='leg'):
    """Glied mit uebereinander greifenden Ringplatten"""
    rr=np.array(R,float); r=lambda t:np.interp(t,np.linspace(0,1,len(rr)),rr)
    def d(t,a): x=t*rings+.10*np.sin(2*a+seed)+.05*np.sin(5*a); f=x%1; return r(t)*(.15*f**1.3-.15*sst(.93,1.,f)-.04+.012*np.sin(9*a+seed))*(t<.985)
    p=tube(P,r,n,m,flat=flat,disp=d,bone=bone,name=name); f=(p.t*rings+.10*np.sin(2*p.a+seed)+.05*np.sin(5*p.a))%1; T=p.t.copy(); p=shell(p,.15,.007,seed,.05,bumps=.5,ax=nrm(np.asarray(P[-1],float)-np.asarray(P[0],float)))
    j=sst(.88,.97,f)*(T<.98); p.col=lerp(p.col,DK,(j*.75)[:,None]); w=sst(.62,.82,f)*(1-j); p.col=lerp(p.col,HORN*1.15,(w*.7)[:,None])
    if tip: k=sst(.45,1,T); p.col=lerp(p.col,HORN*(.8+.3*noise(p.v,20,2))[:,None],(k*.75)[:,None]); p.rough=lerp(p.rough,.42,k)
    return p
LEGP={}                                    # Gelenkpunkte je Bein
def legpts(i,s):
    a=LEGS[i]; d=dirv(a*s); H=d*[1.30,1.45,0]+[0,0,1.22]; L=(1.,1.06,1.06,.98)[i]; f=lambda r,z:H+d*r*L+[0,0,z]; return H,f(.80,.52),f(1.42,.22),f(1.70,-1.22),d
def leg(i,s):
    n='%d%s'%(i+1,'L' if s>0 else 'R'); H,K,E,T,d=legpts(i,s); k=i*10+(3 if s>0 else 5); sd=100+k; up=(0,0,1); o=[]
    o.append(seg([H-d*.12,H+(K-H)*.5+[0,0,.07],K],[.24,.29,.31,.27],5,'hip'+n,sd,flat=.92)); o.append(seg([K-(E-K)*.06,(K+E)/2+[0,0,.10],E],[.27,.30,.27,.22],4,'knee'+n,sd+1,flat=.9,n=130))
    o.append(seg([E-[0,0,-.03]-d*.05,E+d*.24-[0,0,.42],E+d*.30-[0,0,.95],T],[.215,.19,.115,.012],4,'foot'+n,sd+2,True,flat=.8,n=190))
    for c,r,b in((K,.235,'knee'+n),(E,.19,'foot'+n)): p=ball(c,r,36,col=LEA,rough=.55,bone=b,name='joint'); p.v=p.v+p.normals()*(.012*ridged(p.v,14,2))[:,None]; p.mott(.4,8); o.append(p)
    o+=weed(K+(E-K)*.35-[0,0,.18],8 if (i+k)%2 else 5,.66,'knee'+n,sd)
    return o
def basis(f,u): f=nrm(A(*f)); s=nrm(np.cross(A(*u),f)); return np.stack([f,s,np.cross(f,s)],1)
def teeth(P,rad,n,r,bone,R,t0,seed,mid):
    C=spline(P,200); o=[]; rg=np.random.default_rng(seed)
    for k in range(n): i=int(34+150*k/(n-1)); T=nrm(C[min(i+3,199)]-C[i-3]); d=mid-C[i]; d=d-T*(d@T); d[1]=0; d=nrm(d); c=C[i]+d*np.interp(i/199,np.linspace(0,1,len(rad)),rad)*.93; h=r*rg.uniform(.75,1.5)*(1-.45*k/n); o.append(spike(R@c+t0,R@d,h*.8,h*1.5,bone,seed+k,0,'tooth'))
    return o
CL={'R':(A(1.66,-2.44,1.34),A(2.10,-2.90,1.80),basis((.62,.76,-.20),(-.57,.44,.68)),1.0),'L':(A(1.84,1.86,1.32),A(2.02,2.12,1.84),basis((.70,-.42,-.42),(.10,.75,.62)),.56)}   # Ellbogen, Handgelenk, Richtung, Groesse
AUF={'R':24,'L':30}      # Grad, um die der Oberfinger in Ruhe weiter offen steht
def claw(big):
    s=-1 if big else 1; n='R' if big else 'L'; k=1.0 if big else .56; o=[]; sd=300 if big else 340
    E,W,R,_=CL[n]; vx=.0125 if big else .0095
    S=A(1.22,s*.72,1.38); aR=(.36,.42,.40,.36) if big else (.21,.25,.24,.20)
    o.append(seg([S-(E-S)*.1,(S+E)/2-[0,0,.06],E],aR,4,'arm'+n,sd,n=170,m=100)); p=ball(E,aR[2]*.92,44,col=LEA,rough=.55,bone='wrist'+n,name='joint'); p.mott(.4,8); o.append(p)
    o.append(seg([E-(W-E)*.35,(E+W)/2,W+R@A(.25*k,0,0)],[aR[2]*.95,aR[2]*1.08,.40*k+.04],2,'wrist'+n,sd+1,n=110,m=100))
    T=W+R@A(.62*k,0,0); f=1.25*k                                          # Mitte der Hand
    g=G(A(-1.0,-.68,-1.36)*k*1.12,A(2.15,.68,.95)*k*1.12,vx); g.d=g.ell(A(-.05,0,-.04)*k,A(.92,.54,.80)*k); g.add(g.cap(A(-.72,0,0)*k,A(-.2,0,0)*k,.34*k,.46*k),.15*k)
    L=spline([(.05,0,-.36),(.52,0,-.82),(1.10,-.03,-.96),(1.62,-.05,-.74),(1.98,-.06,-.20)],15)*k; Lr=np.interp(np.linspace(0,1,15),[0,.25,.5,.78,1],[.50,.47,.37,.21,.02])*k
    d=np.full(g.n,9,F)
    for a in range(14): d=smin(d,g.cap(L[a]*[1,1,1],L[a+1],Lr[a],Lr[a+1]),.05*k)
    g.add(d,.16*k); m=lambda v:None; p=g.mesh(bone='claw'+n,name='claw'); tp=lambda v:sst(1.05*k,1.75*k,v[:,0]); p=shell(p,.23*k**.6,.020*k**.6,sd+2,.16 if big else .08,tip=tp,ax=(1,0,0)); p.v[:,1]*=.86; loc=p; p=p.copy(p.v@R.T+T); p.orient(); o.append(p); hand=p
    g=G(A(-.62,-.62,-.15)*k*1.1,A(2.15,.62,1.72)*k*1.1,vx); U=spline([(-.06,0,.44),(.42,0,1.00),(1.04,.02,1.18),(1.66,.03,.86),(2.0,.04,.22)],15)*k; Ur=np.interp(np.linspace(0,1,15),[0,.22,.5,.78,1],[.50,.56,.44,.24,.02])*k; d=np.full(g.n,9,F)
    for a in range(14): d=smin(d,g.cap(U[a],U[a+1],Ur[a],Ur[a+1]),.05*k)
    g.d=d; p=g.mesh(bone='pinch'+n,name='claw'); p=shell(p,.23*k**.6,.020*k**.6,sd+3,.16 if big else .08,tip=tp,ax=(1,0,0)); p.v[:,1]*=.86; p=p.copy(p.v@R.T+T); p.orient(); o.append(p); top=p
    for C_,cr,b_,sx in((L,Lr,'claw'+n,20),(U,Ur,'pinch'+n,50)): o+=teeth(C_[::2],cr[::2],13 if big else 9,.13*k**.7,b_,R,T,sd+sx,A(1.15,0,.08)*k)
    if big:
        bk=lambda v,N:(((v-T)@R)[:,0]<.9)&(N[:,2]>-.1)&((N@R)[:,0]<.45); o+=cluster(hand,bk,170,.056,'claw'+n,1); o+=cluster(top,bk,150,.056,'pinch'+n,2)
        for a,(x,y) in enumerate(((-.75,-.12),(-.55,-.28),(-.2,-.34),(.2,-.30),(.5,-.2))): o+=weed(T+R@A(x,y,-.52),10,1.02,'claw'+n,80+a)
        for a in range(7): u=U[1+a]; o.append(spike(T+R@(u+[0,0,Ur[1+a]*.94]),R@A(-.45,0,1),.075,.20-.012*a,'pinch'+n,a))
    else: o+=weed(W-[0,0,.18],10,.70,'wrist'+n,90)+weed(E-[0,0,.16],8,.60,'arm'+n,91)
    pv=T+R@A(-.05*k,0,.40*k); ax=np.cross(R[:,2],R[:,0]); a_=np.radians(-AUF[n]); K_=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); D_=np.eye(3)+np.sin(a_)*K_+(1-np.cos(a_))*K_@K_
    for p in o:
        if p.bone=='pinch'+n: p.v=(p.v-pv)@D_.T+pv
    return o
Z0=ZR+ZT
def mount():
    o=[]; b='hips'; z=Z0+.10
    for y in(-.30,.30): o.append(wood(box((-.18,y,z+.03),(1.45,.15,.16),bone=b,name='beam'),0,3))
    for x in(-.72,.36): o.append(wood(box((x,0,z+.12),(.16,.88,.13),bone=b,name='beam'),1,int(x*9)+20))
    for t in range(3):
        for s_ in(1,-1): o.append(wood(box((-.18,s_*.215,z+.27+t*.185),(1.02,.07,.175),bone=b,name='beam'),0,30+t*2+s_))
    for t in range(3): o.append(wood(box((-.70,0,z+.27+t*.185),(.07,.40,.175),bone=b,name='beam'),1,50+t)); o.append(wood(box((.34,0,z+.25+t*.13),(.07,.40,.12),bone=b,name='beam'),1,60+t))
    for x in(-.62,-.18,.27):
        for s_ in(1,-1): o.append(iron(box((x,s_*.262,z+.45),(.10,.035,.60),bone=b,name='strap')))
        for s_ in(1,-1):
            for h in(.22,.45,.68): o.append(iron(ball((x,s_*.285,z+h),.022,8,bone=b,name='rivet')))
    for x in(-.62,.27): o.append(iron(box((x,0,z+.765),(.11,.56,.04),bone=b,name='strap')))
    o.append(wood(box((-.16,0,z+.66),(1.30,.20,.12),bone='gun',name='beam'),0,9))
    P=[(-1.0,0,z+.79),(.8,0,z+.79),(2.28,0,z+.79)]; o.append(wood(tube(P,.062,300,30,bone='bolt',name='shaft'),0,12))
    for x in(-.95,2.16,2.24): o.append(iron(tube([(x-.05,0,z+.79),(x+.05,0,z+.79)],lambda t:.068+.014*np.sin(np.pi*t),12,28,bone='bolt',name='ring'),.05))
    o.append(rope([(1.05+.012*k,.075*np.cos(k*1.5),z+.79+.075*np.sin(k*1.5)) for k in range(30)],.018,'bolt',14))
    o.append(rope([(1.95+.022*k,.075*np.cos(k*1.5),z+.79+.075*np.sin(k*1.5)) for k in range(12)],.018,'bolt',14))
    a=z+.79      # Spitze: dicke Klinge mit zwei Widerhaken
    pr=np.array([(2.18,.052),(2.26,.055),(2.11,.145),(2.10,.165),(2.42,.085),(2.48,.075),(2.33,.165),(2.32,.185),(2.64,.095),(2.70,.085),(2.55,.175),(2.54,.195),(2.86,.105),(3.08,.060),(3.32,.004)]); 
    from skimage.draw import polygon2mask
    vx=.006; gx=np.arange(2.06,3.36,vx); gy=np.arange(-.42,.42,vx); poly=np.r_[pr,pr[::-1]*[1,-1]]; mk=polygon2mask((len(gx),len(gy)),(poly-[2.06,-.42])/vx); D=distance_transform_edt(mk)*vx-distance_transform_edt(~mk)*vx; ek.Q=1; gg=G((2.06,-.42,a-.075),(3.36,.42,a+.075),vx); ek.Q=q; D=D[:gg.n[0],:gg.n[1]]; D=np.pad(D,((0,gg.n[0]-D.shape[0]),(0,gg.n[1]-D.shape[1])),constant_values=-.1)
    th=np.clip(D,-1,.10)*.62; gg.d=(np.abs(gg.Z-a)-th[:,:,None]).astype(F); p=gg.mesh(bone='bolt',name='blade'); p=iron(p,.32,hexc('#4c4843'),.45,8); o.append(p)
    for s in(1,-1): o.append(rope([(.5,s*.12,z+.80),(-.3,s*.20,z+.74),(-.95,s*.05,z+.80)],.022,'gun',12))
    return o
HOCH=.16       # so viel hoeher als frueher kniet die Mannschaft: auf dem Sattelgestell
def sattel(s):
    """niedriges Sattelgestell aus dunklem Holz und Eisen unter und hinter einem Kanonier: Bohlenboden, Seitenbretter dem Panzer angepasst, Rueckenlehne mit Lederpolster. Trennt den Reiter von der blauen Decke."""
    b='hips'; o=[]; zc=dome(-.28,.8)+.09+HOCH; X0,X1,Y0,Y1=-.80,.42,.43,1.20
    dk=lambda p,f=.55: (setattr(p,'col',np.clip(p.col*f,0,1)),p)[1]
    def brett(c,sz,ax,seed,f=.55,name='sattelholz'): return dk(wood(box((c[0],s*c[1],c[2]),sz,bone=b,name=name),ax,seed),f)
    n=5; w=(Y1-Y0)/n
    for i in range(n): o.append(brett(((X0+X1)/2+.012*(i%2),Y0+w*(i+.5),zc-.035),(X1-X0-.04,w-.012,.05),0,200+i,.50+.07*(i%3)))
    def wange(lo,hi,seed,ax):      # Seitenbrett, unten der Woelbung nach ausgeschnitten
        lo,hi=A(*lo),A(*hi); lo2,hi2=lo.copy(),hi.copy()
        if s<0: lo2[1],hi2[1]=-hi[1],-lo[1]
        g=G(lo2-.03,hi2+.03,.009); c=(lo2+hi2)/2; h=(hi2-lo2)/2; q_=[np.abs(a-c[i])-h[i] for i,a in enumerate((g.X,g.Y,g.Z))]; d=np.maximum(np.maximum(q_[0],q_[1]),q_[2]); g.d=np.maximum(d+.004,dome(g.X,g.Y)+.055-g.Z).astype(F); return dk(wood(g.mesh(bone=b,name='sattelholz'),ax,seed),.62)
    o.append(wange((X0-.03,Y1-.02,zc-.55),(X1+.03,Y1+.06,zc+.045),210,0)); o.append(wange((X1-.02,Y0-.02,zc-.50),(X1+.06,Y1+.06,zc+.02),212,1)); o.append(wange((X0-.06,Y0-.02,zc-.55),(X0+.02,Y1+.06,zc+.045),214,1))
    # Eisen: Kante aussen und vorn, Winkel an den Ecken, Nieten
    ei=lambda c,sz: iron(box((c[0],s*c[1],c[2]),sz,bone=b,name='sattelband'),.18)
    o.append(ei(((X0+X1)/2,Y1+.02,zc+.055),(X1-X0+.14,.10,.022))); o.append(ei((X1+.02,(Y0+Y1)/2+.02,zc+.03),(.10,Y1-Y0+.10,.022)))
    for x in(X0+.10,-.19,X1-.10): o.append(ei((x,Y1+.068,zc-.085),(.075,.020,.27))); o+= [iron(ball((x,s*(Y1+.082),zc+z),.017,9,bone=b,name='rivet')) for z in(-.02,-.17)]
    for y in(Y0+.08,Y1-.10): o.append(ei((X1+.068,y,zc-.06),(.020,.075,.19))); o.append(iron(ball((X1+.082,s*y,zc-.03),.017,9,bone=b,name='rivet')))
    # Rueckenlehne: zwei Pfosten mit Eisenkappe, geschwungenes Brett, Lederpolster nach vorn
    for y in(Y0+.06,Y1-.04): o.append(dk(wood(tube([(X0-.02,s*y,zc-.25),(X0-.05,s*y,zc+.20),(X0-.10,s*y,zc+.56)],.046,90,20,bone=b,name='sattelholz'),2,int(y*30)),.6)); o.append(iron(tube([(X0-.095,s*y,zc+.51),(X0-.108,s*y,zc+.63)],lambda t:.060*np.sqrt(np.maximum(1-np.maximum(t-.5,0)**2*3.9,.01)),26,22,bone=b,name='sattelband'),.15))
    ym=(Y0+Y1)/2+.01; nu,nv=int(150*q)+20,int(90*q)+16; u=np.linspace(-1,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; ob=.50+.07*(1-u*u)
    def lehne(dx,rand,th,name):
        Y=s*(ym+u*((Y1-Y0)/2-.05-rand)); Z=zc+.10+rand+(ob-.10-2*rand)*v; X=X0-.02-.075*((Z-zc)/.5)+dx+.05*u*u; return sheet(np.stack(np.broadcast_arrays(X,Y,Z),-1),th,bone=b,name=name,c=(-3 if dx<0 else 3,s*ym,zc+.3))
    p=lehne(0,0,.045,'sattelholz'); o.append(dk(wood(p,1,230),.60))
    p=lehne(.035,.055,.035,'sattelleder'); p.col=np.broadcast_to(LEA*.85,p.v.shape).copy(); p.rough[:]=.6; p.metal[:]=0; p.v=p.v+p.normals()*(.006*fbm(p.v,12,3,5))[:,None]; o.append(p.wear(hexc('#6b4c34'),.5,6))
    o.append(iron(tube([(X0-.02-.075*(.5+.07*(1-a*a))/.5+.05*a*a,s*(ym+a*((Y1-Y0)/2-.05)),zc+.50+.07*(1-a*a)) for a in np.linspace(-1,1,9)],.026,120,14,bone=b,name='sattelband'),.15))
    return o
def banner():
    o=[]; x=-1.02; zb=dome(x,.7); W_=.74; top=4.15; bot=3.22; b='flag'
    for s in(1,-1): o.append(wood(tube([(x,s*W_,zb-.02),(x-.03,s*W_,3.2),(x,s*W_,top+.12)],[.042,.036,.032],150,18,bone=b,name='pole'),2,s+5)); o.append(iron(tube([(x,s*W_,top+.10),(x,s*W_,top+.34)],lambda t:.045*np.sin(np.pi*np.clip(t*.93+.06,0,1))**.8+.003,30,16,bone=b,name='tip')));  o.append(iron(tube([(x,s*W_,zb+.02),(x,s*W_,zb+.20)],.062,16,20,bone=b,name='ring')))
    for z,r in((top,.034),(bot-.05,.028)): o.append(wood(tube([(x,-W_-.14,z),(x,W_+.14,z)],r,150,16,bone=b,name='pole'),1,int(z*3)))
    nu,nv=int(420*q),int(270*q); u=np.linspace(0,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; Y=(u-.5)*2*(W_-.05); e=.03*noise(np.stack([u*9,0*u,0*u],-1),1,4)
    Zc=bot+(top-.03-bot)*(1-(1-v)*(1+e)); Xc=x+.045*np.sin(u*9+v*2)*(1-v*.7)+.02*np.sin(u*21); P=np.stack(np.broadcast_arrays(Xc,Y,Zc),-1); p=sheet(P,.016,bone='cloth',name='banner'); U,V_=np.broadcast_arrays(u,v); m=wsamp(np.clip(U,0,1),V_*1.0); m=m*(V_<.93)*(V_>.05); h=np.maximum(sst(.965,.975,V_),1-sst(.02,.03,V_)); L=lambda a:np.r_[a.ravel(),a.ravel()]; o.append(cloth(p,L(m),L(h),11,.7))
    for k in range(9): y=(k/8-.5)*2*(W_-.08); o.append(rope([(x+.045,y,top-.05),(x+.03,y+.01,top+.045),(x-.045,y,top+.0),(x-.03,y-.01,top-.05)],.011,b,20))
    return o
def gunner(s):
    """kniender Kanonier in der schweren Ruestung (vereinfacht, spaeter Koerper des Soldaten)"""
    b='crewL' if s>0 else 'crewR'; C=A(-.28,s*.80,0); C[2]=dome(C[0],C[1])+.09+HOCH; Rz=rot('z',-s*20); o=[]; Lw=lambda *a:C+Rz@A(*a); sg=70+s
    def add(p): o.append(p); return p
    def blob(lo,hi,fn,col,name,rough=.75,met=0.,vx=.010): g=G(lo,hi,vx); fn(g); p=g.mesh(col=col,rough=rough,metal=met,bone=b,name=name).xf(Rz,C); return add(p)
    # Beine: linkes Knie am Boden, rechtes aufgestellt
    def legs(g): g.d=g.cap((0,.13,.42),(.30,.17,.12),.125,.105); g.add(g.cap((.30,.17,.11),(-.16,.18,.09),.10,.075),.03); g.add(g.cap((0,-.13,.42),(.40,-.17,.46),.125,.11),.04); g.add(g.cap((.40,-.17,.46),(.36,-.17,.08),.10,.075),.03); g.add(g.ell((0,0,.45),(.20,.25,.16)),.05)
    p=blob((-.32,-.38,-.05),(.60,.38,.68),legs,LEA,'leder',.78); p.v=p.v+p.normals()*(.010*fbm(p.v,9,3,4))[:,None]; p.mott(.4,9).wear(hexc('#6b5038'),.5,5)
    p=blob((.20,-.34,.04),(.62,.0,.50),lambda g:setattr(g,'d',np.maximum(np.maximum(g.cap((.41,-.17,.44),(.37,-.17,.10),.122,.094),-g.cap((.36,-.17,.44),(.32,-.17,.10),.118,.090)),np.maximum(g.Z-.40,.13-g.Z)).astype(F)),SH,'plate',.6,vx=.0075); shell(p,.12,.003,sg,.08,ax=(0,0,-1.),bumps=.3)
    for z in(.17,.33): add(tube([Lw(.375+.03*(z-.17)/.16+.108*np.cos(a),-.17+.108*np.sin(a),z) for a in np.linspace(0,2*np.pi,15)],.016,60,8,flat=.5,col=LEA,rough=.6,bone=b,name='belt'))
    for c_ in((.405,-.17,.455),(.315,.17,.115)): p=blob(tuple(A(*c_)-.17),tuple(A(*c_)+.17),lambda g:setattr(g,'d',np.maximum(np.maximum(g.ell(c_,(.128,.122,.110)),-g.ell(A(*c_)-[.02,0,.02],(.115,.110,.098))),-(g.X-c_[0]+.02+.5*(g.Z-c_[2]))).astype(F)),IRON,'plate',.6,.6,.0075); iron(p,.3)
    for x,y in((.42,-.17),(-.20,.18)): p=blob((x-.2,y-.14,-.06),(x+.24,y+.14,.16),lambda g:setattr(g,'d',g.ell((x+.05,y,.035),(.16,.085,.075))),IRON,'boot',.6,.5); iron(p,.3)
    oben=len(o); Uo=rot('z',-s*16)@rot('y',22); p0=A(0,0,.50); griff=lambda *w:(Uo.T@(Rz.T@(A(*w)-C)-p0))+p0
    # Rumpf: kantiger Kasten, Kettenhemd, eine flache Brustplatte
    n0=lambda *a: np.sqrt(sum(np.maximum(x,0)**2 for x in a)); rb=lambda g,c,h,r_: n0(np.abs(g.X-c[0])-h[0]+r_,np.abs(g.Y-c[1])-h[1]+r_,np.abs(g.Z-c[2])-h[2]+r_)-r_
    def mail(p): k=np.abs(np.sin(p.v[:,1]*150+p.v[:,0]*150))*np.abs(np.sin(p.v[:,2]*150+(np.sin(p.v[:,1]*75)>0)*1.57)); p.v=p.v+p.normals()*(.007*k)[:,None]; p.col=np.clip(hexc('#55524e')*(.35+1.0*k)[:,None],0,1); p.metal[:]=.6; p.rough[:]=.55; return p
    mail(blob((-.32,-.42,.40),(.42,.42,1.24),lambda g:setattr(g,'d',smin(rb(g,(.0,0,.86),(.17,.27,.30),.11),g.ell((0,0,.56),(.20,.27,.16)),.06).astype(F)),IRON,'leder',.6,.6))
    p=blob((.0,-.40,.56),(.36,.40,1.18),lambda g:setattr(g,'d',np.maximum(np.maximum(np.abs(np.sqrt((g.X+.62)**2+g.Y**2)-.845)-.026,n0(np.abs(g.Y)-.255+.05+.10*np.maximum(.86-g.Z,0),np.abs(g.Z-.865)-.235+.05)-.05),-g.X).astype(F)),SH,'plate',.6,vx=.0075); shell(p,.12,.003,sg+1,.10,ax=(0,0,-1.),bumps=.25)
    for y in(-.225,.225):
        for z in(.68,.86,1.05): add(iron(ball(Lw(-.62+np.sqrt(.873**2-y*y)+.004,y,z),.017,9,bone=b,name='rivet')))
    ov=lambda rx,ry,z:[Lw(rx*np.cos(a)+.01,ry*np.sin(a),z+.01*np.sin(3*a)) for a in np.linspace(0,2*np.pi,15)]
    add(tube(ov(.235,.295,.60),.055,150,14,flat=.35,up=Rz@A(1,0,0),col=LEA,rough=.6,bone=b,name='belt').mott(.3,9)); add(iron(box(Lw(.262,0,.60),(.03,.11,.10),Rz,bone=b,name='buckle'),.1,hexc('#77736c'))); add(rope(ov(.245,.305,.525),.024,b,12))
    # Schultern: zwei Lagen, breit; Arme im Kettenhemd, Unterarmschienen, Lederhandschuhe
    for t in(1,-1):
        c=A(.0,t*.36,1.07); Q_=rot('x',-t*28)
        for L_,(dz,sc) in enumerate(((0,1.),(-.095,.90))):
            cc=c+[0,t*.035*L_,dz]; p=blob((-.28,t*.40-.28,.72),(.28,t*.40+.28,1.32),lambda g:setattr(g,'d',np.maximum(np.maximum(g.ell(cc,(.205*sc,.185*sc,.155),Q_),-g.ell(cc-[0,t*.01,.02],(.18*sc,.16*sc,.135),Q_)),-(g.Z-(.955+dz))).astype(F)),SH,'plate',.6,vx=.0075); shell(p,.12,.004,sg+4+t+L_*9,.0,ax=(0,t*.8,-.6),bumps=.4)
        for j,(x,yy,h) in enumerate(((.05,.10,.10),(.12,.17,.07),(-.10,.12,.085))): d=A(x,t*yy,.13); add(spike(Lw(*(c+nrm(d/[.205,.185,.155])*[.20,.18,.15])),Rz@d,.028,h,b,j+sg))
        hand=griff(-.10,s*.27,Z0+.10+.805) if t==-s else griff(.28,s*.29,Z0+.10+.805); el=(c+hand)/2+A(-.10,t*.10,-.16); f=nrm(hand-el); up_=nrm(np.cross(f,A(0,0,1)))
        mail(blob((-.35,-.80,.40),(.60,.80,1.20),lambda g:setattr(g,'d',g.cap(c+[0,t*.02,-.05],el,.105,.085)),LEA,'leder',.7))
        p=blob((-.35,-.80,.35),(.72,.80,1.20),lambda g:setattr(g,'d',g.cap(el-f*.02,hand-f*.07,.092,.070)),LEA,'leder',.7); p.mott(.4,10).wear(hexc('#7a6146'),.5,5)
        p=blob((-.35,-.80,.35),(.72,.80,1.20),lambda g:setattr(g,'d',np.maximum(g.cap(el+f*.01,hand-f*.09,.108,.086),-(((g.X-el[0])*(-f[2]*f[0])+(g.Y-el[1])*(-f[2]*f[1])+(g.Z-el[2])*(1-f[2]**2)))+.0).astype(F)),SH,'plate',.6,vx=.0085); shell(p,.10,.003,sg+15+t,.08,ax=f,bumps=.4)
        for z in(.12,.75): m_=el+(hand-f*.09-el)*z; add(tube([Lw(*(m_-f*.018)),Lw(*(m_+f*.018))],.112-.024*z,10,40,col=LEA,rough=.6,bone=b,name='belt'))
        def fist(g):
            g.d=g.ell(hand+f*.01,(.068,.062,.055))
            for k in range(4): y=(k-1.5)*.030; o_=up_*y; g.add(g.cap(hand+f*.045+o_+[0,0,.022],hand+f*.095+o_-[0,0,.012],.021,.019),.008); g.add(g.cap(hand+f*.095+o_-[0,0,.012],hand+f*.055+o_-[0,0,.050],.019,.016),.006)
            g.add(g.cap(hand-up_*t*.055,hand+f*.07-up_*t*.045-[0,0,.04],.022,.018),.01)
        p=blob(tuple(hand-.17),tuple(hand+.19),fist,LEA,'glove',.65,vx=.0055); p.mott(.35,12).wear(hexc('#7a6146'),.6,5)
    # Kopf: Eisenmaske mit Sehschlitz und Loechern, runder Krabbenhelm, wenige ungleiche Hoerner seitlich oben
    def mask(g):
        g.d=np.maximum(g.ell((.02,0,1.27),(.158,.135,.165)),-g.ell((.0,0,1.27),(.135,.115,.15))); g.d=np.maximum(g.d,g.Z-1.325); g.d=np.maximum(g.d,-(g.X+.03)).astype(F)
        for y in(-.06,-.02,.02,.06):
            for z in(1.19,1.235): g.sub(g.cap((.10,y,z),(.22,y*1.3,z),.0085),.002)
    blob((-.17,-.16,1.10),(.20,.16,1.46),lambda g:setattr(g,'d',g.ell((.0,0,1.28),(.128,.112,.155))),hexc('#0d0b0a'),'leder',.9,.0,.008); iron(blob((-.05,-.17,1.08),(.24,.17,1.36),mask,IRON,'mask',.55,.7,.0055),.25); mail(blob((-.20,-.20,1.08),(.20,.20,1.34),lambda g:setattr(g,'d',np.maximum(g.ell((-.03,0,1.22),(.150,.150,.17)),g.X-.03)),IRON,'leder'))
    p=blob((-.26,-.24,1.24),(.28,.24,1.58),lambda g:setattr(g,'d',np.maximum(np.maximum(g.ell((.0,0,1.355),(.200,.178,.175)),-g.ell((-.005,0,1.345),(.172,.150,.155))),-(g.Z-1.352+.22*np.maximum(-g.X,0))).astype(F)),SH,'plate',.6,vx=.0065); hs=shell(p,.11,.004,sg+9,.0,bumps=.45)
    add(tube([Lw(.193*np.cos(a),.171*np.sin(a),1.358-.22*max(-.193*np.cos(a),0)) for a in np.linspace(0,2*np.pi,25)],.013,120,10,col=HORN*.8,rough=.6,bone=b,name='rim'))
    for j,(a,el_,h,w) in enumerate(((-58*s,48,.105,.030),(-86*s,34,.055,.030),(-30*s,30,.045,.024),(-110*s,55,.06,.024),(70*s,40,.03,.022),(160,40,.035,.022))): d=A(np.cos(np.radians(a))*np.cos(np.radians(el_)),np.sin(np.radians(a))*np.cos(np.radians(el_)),np.sin(np.radians(el_))); add(spike(Lw(*(A(0,0,1.355)+d*[.193,.172,.168])),Rz@d,w,h,b,j+sg*3,.5))
    o+=cluster(hs,lambda v,N:N[:,2]>.2,5,.022,b,sg*5)
    # Umhang
    nu,nv=int(260*q),int(200*q); u=np.linspace(-1,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; a=u*2.0; sh=sst(0,.32,v); X=-np.cos(a)*(.17+.13*sh+.09*v)+.0+.040*np.sin(u*17+.6*np.sin(u*5))*v**.7; Y=np.sin(a)*(.19+.36*sh+.03*v)+.030*np.sin(u*17+1.4)*v**.7; Z=1.225-.02*sh-(.86-.42*np.abs(u)**1.5)*v**1.25+.035*noise(np.stack([u*9,0*u,0*u],-1),1,sg)*v**9; P=np.stack(np.broadcast_arrays(X,Y,Z),-1)@Rz.T+C; p=sheet(P,.022,bone=b,name='cape',c=C+[0,0,.7]); U,V_=np.broadcast_arrays(u,v); L=lambda z:np.r_[z.ravel(),z.ravel()]; add(cloth(p,L(0*U),None,15,.6))
    for h,(rx,ry,z_,w) in enumerate(((.235,.285,1.165,.058),(.215,.240,1.205,.050))):
        p=tube([Lw(rx*np.cos(a)+.01,ry*np.sin(a),z_+.02*np.sin(2*a+h)-.085*np.cos(a)-.02) for a in np.linspace(0,2*np.pi,15)],w,150,28,flat=1.15,disp=lambda t,a_:.012*np.sin(4*a_+t*25)+.008*np.sin(7*a_-t*38),bone=b,name='cape'); add(cloth(p,0*p.v[:,0],None,16+h,.5))
    B_=Rz@Uo@Rz.T; q0=C+Rz@p0
    for p in o[oben:]: p.v=(p.v-q0)@B_.T+q0
    return o
def build():
    o=body()+carapace()+saddle()+straps()+face()
    for i in range(4): o+=leg(i,1)+leg(i,-1)
    o+=claw(True)+claw(False)+mount()+sattel(1)+sattel(-1)+banner()+gunner(1)+gunner(-1); return o
if __name__=='__main__':
    import sys,time,pickle; t=time.time(); P=build(); print('Teile',len(P),'Punkte',sum(len(p.v) for p in P),round(time.time()-t,1),'s'); a=np.concatenate([p.v for p in P]); print(a.min(0).round(2),a.max(0).round(2)); pickle.dump(P,open('teile.pkl','wb'))
