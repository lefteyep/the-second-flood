"""Yrsa: loose swept-back chestnut hair gathered low at the back, on head 6; hull read from the front, side and back view of the sheet"""
import sys; from scene import *; from scipy.spatial import cKDTree; from scipy.interpolate import PchipInterpolator as Pc
SEAT=np.array([0,1.698,.0075]); un=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9); Z0=np.array([0,1.,3.])
full=np.load('haar6/kopf6b_voll.npz'); P=(full['P']-SEAT)*100; P=np.c_[P[:,0],-P[:,2],P[:,1]]
ear=(np.abs(P[:,0])>6.55)&(P[:,1]>-1.8)&(P[:,1]<5)&(P[:,2]<4.6)&(P[:,2]>-4); sk=P[~ear&(P[:,2]>-13)]; sk=np.r_[sk,sk*[-1,1,1]]; T=cKDTree(un(sk-Z0)); Rk=np.linalg.norm(sk-Z0,axis=1)
def rskin(d): q,i=T.query(d,k=16,workers=-1); w=1/(q+.02)**2; return (Rk[i]*w).sum(-1)/w.sum(-1)
# outline of the hair mass by height: half width, front, back (cm)
OZ=np.array([-12,-8,-5.8,-3.7,-1.6,.5,2.7,4.8,7,9.1,11.2,13.35,15.06,15.95]); OW=[3.0,3.6,4.3,5.6,7.3,8.3,8.9,9.2,9.0,8.4,7.4,5.8,3.4,.6]; OF=[-5,-6,-7,-8,-9,-9.6,-10,-10.1,-10.2,-10.2,-9.9,-7.9,-4.8,-1.5]; OB=[6.2,8,8.9,9.7,10.4,10.8,11,10.7,10.2,9.6,8.7,7.4,5.4,2.0]
fw,ff,fb=[Pc(OZ,a,extrapolate=False) for a in(OW,OF,OB)]
def inside(p):
    z=p[...,2]; w,f,b_=[np.nan_to_num(g(np.clip(z,-12,15.95)),nan=.01) for g in(fw,ff,fb)]; c=(f+b_)/2; h=(b_-f)/2
    return ((np.abs(p[...,0])/w)**2.15+(np.abs(p[...,1]-c)/h)**2.15<1)&(z<15.95)&(z>-12)
_g=np.random.default_rng(0).normal(size=(30000,3)); _g=un(_g); _a=np.zeros(30000); _b=np.full(30000,30.)
for _ in range(24): _m=(_a+_b)/2; _i=inside(Z0+_g*_m[:,None]); _a=np.where(_i,_m,_a); _b=np.where(_i,_b,_m)
TH=cKDTree(_g)
def rhull(d): q,i=TH.query(d,k=24); w=np.exp(-(q/.06)**2)+1e-6; return (_a[i]*w).sum(-1)/w.sum(-1)
def put(p,f,add=0):
    """f 0 = on the skin, 1 = on the outline"""
    d=un(p-Z0); a=rskin(d); h=np.maximum(rhull(d),a+.45); return Z0+d*(a+(h-a)*f+add)[...,None]
line=lambda pts:(lambda a,l:Pc(np.r_[0,np.cumsum(l)]/l.sum(),a))(np.array(pts,float),np.linalg.norm(np.diff(np.array(pts,float),axis=0),axis=1))
HL=line([(0,-9.75,9.35),(1.5,-9.45,9.65),(3.2,-8.75,9.1),(4.7,-7.8,7.9),(5.7,-6.85,6.4),(6.1,-5.9,5.2),(6.5,-4.6,3.9),(6.8,-3.3,2.9),(7.0,-2.0,2.7),(7.1,-.4,4.0),(7.0,1.6,4.3),(6.8,2.7,3.0),(6.6,3.2,1.0),(6.3,3.2,-1.2),(5.8,3.6,-3.4),(4.6,4.8,-5.8),(2.6,5.8,-7.2),(0,6.2,-7.5)])
G=np.array([-.2,10.4,1.9])
V=[];F=[];U=[];N=[];n0=0; UVBOX=(.004,.004,.742,.242); LOD=0; r=np.random.default_rng(4)
def lock(path,rad,sides=8,flat=.55,tip=(.1,.5),up=None,mixn=.45,keep=False,vr=None):
    global n0
    if up is None and len(path)>9:
        for _ in range(2): path=np.r_[path[:1],(path[:-2]+2*path[1:-1]+path[2:])/4,path[-1:]]
    if LOD:                       # smaller sizes are built with fewer points, never reduced afterwards
        if rad<(0,.0,.05,.2)[LOD] and not keep: return
        big=rad>=.2; kk=(0,13 if big else 8,8,6)[LOD]; kk=kk if up is None or len(path)<60 else (0,64,34,20)[LOD]; ix=np.unique(np.linspace(0,len(path)-1,min(kk,len(path))).round().astype(int)); path=path[ix]; up=None if up is None else up[ix]
        sides=(0,(9 if rad>1 else 5) if big else 3,(6 if keep and rad>1 else 3),(5 if keep and rad>1 else 3))[LOD]; rad=rad*(1,1.03,1.45,1.9)[LOD]; mixn=max(mixn,(0,.45,.7,.8)[LOD]) if not (keep and sides>4) else mixn
    k=len(path); t=un(np.gradient(path,axis=0)); o=un(path-Z0) if up is None else up; s=un(np.cross(t,o)); o=np.cross(s,t); q=np.linspace(0,1,k); w=rad*(tip[0]+(1-tip[0])*np.clip(q/(.42 if tip[0]<.07 else .28),0,1)**(1.15 if tip[0]<.07 else .8))*(tip[1]+(1-tip[1])*np.clip((1-q)/.3,0,1)**.7)
    a=np.linspace(0,2*np.pi,sides+1); c=path[:,None]+s[:,None]*(np.cos(a)[None,:,None]*w[:,None,None])+o[:,None]*(np.sin(a)[None,:,None]*w[:,None,None]*flat); nn=un(s[:,None]*np.cos(a)[None,:,None]*flat+o[:,None]*np.sin(a)[None,:,None]); nn=un(nn*(1-mixn)+un(c-Z0)*mixn)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; ln=.90 if L[-1]>9 else .5; u0=r.uniform(0,1-ln) if L[-1]>9 else r.uniform(.1,.45); wv=min(.36,max(.03,rad*.42)); v0=r.uniform(0,.98-wv) if vr is None else r.uniform(*vr)*(1-wv); u=np.stack(np.broadcast_arrays((u0+ln*L/L[-1])[:,None],(v0+wv*np.abs(np.linspace(-1,1,sides+1)))[None]),-1); u=np.stack([UVBOX[0]+u[...,0]*(UVBOX[2]-UVBOX[0]),UVBOX[1]+u[...,1]*(UVBOX[3]-UVBOX[1])],-1)
    i=np.arange(k-1)[:,None]*(sides+1)+np.arange(sides)[None]; i=i.ravel()+n0; m=sides+1; f=np.stack([i,i+1,i+m+1,i+m],1); V.append(c.reshape(-1,3)); N.append(nn.reshape(-1,3)); U.append(u.reshape(-1,2)); F.append(f); n0+=k*m
def ctrl(t):
    """middle point of the sweep for a root at place t of the hairline"""
    return CT(t)
CT=line([(2.4,-4.8,22.6),(5.8,-4.6,21.4),(9.4,-4,18.6),(11.2,-3,15.5),(12.6,-2,12.3),(13,-1,10),(13,1,7.5),(12.5,2,6),(12.,3,6),(11,4.5,6.5),(10,6,5.5),(9,7.5,3.6),(8.,8.4,1.4),(7,8.8,-.6),(5.5,9,-2.2),(3.6,9.2,-3.4),(1.8,9.3,-4),(0,9.4,-4)])
TT=np.linspace(0,1,18); _h=np.array([HL(i) for i in np.linspace(0,1,400)])
_p=np.array([(0,-9.75,9.35),(1.5,-9.45,9.65),(3.2,-8.75,9.1),(4.7,-7.8,7.9),(5.7,-6.85,6.4),(6.1,-5.9,5.2),(6.5,-4.6,3.9),(6.8,-3.3,2.9),(7.0,-2.0,2.7),(7.1,-.4,4.0),(7.0,1.6,4.3),(6.8,2.7,3.0),(6.6,3.2,1.0),(6.3,3.2,-1.2),(5.8,3.6,-3.4),(4.6,4.8,-5.8),(2.6,5.8,-7.2),(0,6.2,-7.5)]); _l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_p,axis=0),axis=1))]; _l/=_l[-1]
_c=np.array([(2.4,-4.8,22.6),(5.8,-4.6,21.4),(9.4,-4,18.6),(11.2,-3,15.5),(12.6,-2,12.3),(13,-1,10),(13,1,7.5),(12.5,2,6),(12.,3,6),(11,4.5,6.5),(10,6,5.5),(9,7.5,3.6),(8.,8.4,1.4),(7,8.8,-.6),(5.5,9,-2.2),(3.6,9.2,-3.4),(1.8,9.3,-4),(0,9.4,-4)],float); CT=Pc(_l,_c)
wave=lambda s,t,sd:np.sin(s*6.5+t*23+sd)+.5*np.sin(s*13+t*41+2*sd)
NC=15; _cr=np.random.default_rng(21); CO=[[(_cr.random(),_cr.normal(),_cr.normal(),_cr.random()) for _ in range(NC+1)] for _ in range(2)]
def sweep(t,sg,f1,back=0.,k=24,amp=.32,jit=0.,sd=0.,ro=0.,rise=.30,cl=.75,dA=None):
    """one lock from the hairline at t to the gather. Neighbours belong to a clump: they run together in the middle, share its wave and its height"""
    t=float(np.clip(t,0,1)); ci=min(int(t*NC),NC-1); tc=(ci+.5)/NC; h_,w_,b2,p_=CO[int(sg>0)][ci]
    lo=np.clip((t-.58)/.36,0,1); lo=lo*lo*(3-2*lo); a=t*np.pi; B0=G+[.75*np.sin(a)+.1,-.2,.8*np.cos(a)]; B1=np.array([-1.3,9.7,-2.6]) if sg>0 else np.array([-3.4,8.9,-5.0]); B1=B1*[sg,1,1]; B=B0*(1-lo)+(B1+[0,0,(1-t)*3])*lo
    A=HL(t)+(0 if dA is None else dA); C=CT(t); C=C*(1-.25*lo)+B*.25*lo; q=np.linspace(back,1,k); Q=q[:,None]; Cc=CT(tc); Ac=HL(tc); g=(cl*np.sin(np.pi*np.clip(q,0,1)**.8)**1.2)[:,None]
    p=(1-Q)**2*A+2*Q*(1-Q)*C+Q*Q*B; pc=(1-Q)**2*Ac+2*Q*(1-Q)*Cc+Q*Q*B; p=p+(pc-p)*g*.62
    side=un(np.cross(np.gradient(p,axis=0),p-Z0)); w=1.0*np.sin(q*(5.2+1.6*p_)+w_*1.6)+.45*np.sin(q*12+b2*3+sd*.3); p=p+side*((.62*w+amp*wave(q,t,sd)+jit*np.sin(np.pi*q))*np.sin(np.pi*np.clip(q*1.02,0,1))**.7)[:,None]
    s=np.linspace(0,1,k); u=(t*NC-ci-.5)*2; f=f1*np.clip(s/rise,0,1)**.62; f=f*(1-.45*np.clip((s-.80)/.2,0,1)); prof=np.sin(np.pi*np.clip(s*1.05,0,1))
    x=put(p,f,ro+prof*((h_-.5)*.9-.40*u*u+.25)+.10*wave(q*1.3,t,sd+1)*np.clip(s*4,0,1)); return x*[sg,1,1]
def braid():
    pts=np.array([(.3,8.6,3.0),(-1.0,9.7,.2),(-2.9,9.2,-3.6),(-4.6,7.6,-7.2),(-6.2,5.0,-9.7),(-7.4,1.6,-10.9),(-7.9,-2.2,-12.2),(-7.7,-6.0,-15.0),(-7.4,-8.0,-19),(-7.2,-8.6,-24),(-7.1,-8.6,-29)],float); c=line(pts); n={0:150,1:120,2:90,3:66}[LOD]; q=np.linspace(0,1,n); c=c(q); t=un(np.gradient(c,axis=0)); o=un(c-np.array([0,1.5,0])*[1,1,0]-c*[0,0,1]); o=un(o-t*(o*t).sum(1,keepdims=True)); s=np.cross(t,o); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; g=.55+.45*np.clip(q/.10,0,1); g=g*(1-.35*np.clip((q-.6)/.4,0,1))
    for b_ in range(3):
        a=L*2*np.pi/9.6+b_*2*np.pi/3+.6; p=c+s*(np.sin(a)*1.45*g)[:,None]+o*(np.sin(2*a)*.72*g)[:,None]; tt=un(np.gradient(p,axis=0)); ss=un(np.cross(tt,o)); oo=np.cross(ss,tt)
        lock(p,1.18,sides=12,flat=.78,tip=(.75,.5),up=o,mixn=0,keep=True,vr=(0,.9))
        for j in range({0:26,1:12,2:0,3:0}[LOD]):
            e=r.uniform(0,6.28); rr=r.uniform(.86,1.0); tw=q*r.uniform(5,7); lock(p+(ss*np.cos(e+tw)[:,None]*rr*g[:,None]+oo*np.sin(e+tw)[:,None]*rr*.78*g[:,None]),r.uniform(.10,.30),sides=6,tip=(.5,.4),up=un(ss*np.cos(e+tw)[:,None]+oo*np.sin(e+tw)[:,None]),mixn=0)
    if LOD==0:
        for j in range(160):
            i=r.integers(4,n-16); k=r.integers(8,15); a=r.uniform(0,6.3); h=1.9*g[i]; p=c[i:i+k]+(s[i:i+k]*np.cos(a)+o[i:i+k]*np.sin(a))*(h+r.uniform(.2,.8)*np.sin(np.linspace(0,np.pi*r.uniform(.6,1),k)))[:,None]; lock(p,.018,sides=3,flat=1,tip=(.6,.3),up=o[i:i+k])
def schale(nt,nq):
    """closed hair surface below the locks: keeps the smaller sizes free of bald gaps"""
    global n0
    for sg in(1,-1):
        g=np.stack([sweep(t,sg,.62 if LOD<3 else .75,{1:.13,2:.07,3:.03}[LOD],k=nq,amp=0,cl=.5) for t in np.linspace(0,1,nt)]); du=np.gradient(g,axis=0); dv=np.gradient(g,axis=1); n=un(np.cross(du,dv)); n=n*np.sign((n*(g-Z0)).sum(-1,keepdims=True)); n=un(n*.6+un(g-Z0)*.4)
        q=np.linspace(.12,.95,nq); v=np.abs((np.linspace(0,6 if LOD<3 else 1.6,nt)+1)%2-1)*.9+.05; uv=np.stack(np.broadcast_arrays(q[None],v[:,None]),-1); uv=np.stack([UVBOX[0]+uv[...,0]*(UVBOX[2]-UVBOX[0]),UVBOX[1]+uv[...,1]*(UVBOX[3]-UVBOX[1])],-1); i=(np.arange(nt-1)[:,None]*nq+np.arange(nq-1)[None]).ravel()+n0; V.append(g.reshape(-1,3)); N.append(n.reshape(-1,3)); U.append(uv.reshape(-1,2)); F.append(np.stack([i,i+1,i+nq+1,i+nq],1)); n0+=nt*nq
def bau(lod=0,zopf=False):
    global LOD,n0,r; LOD=lod; n0=0; r=np.random.default_rng(4); [q_.clear() for q_ in(V,F,U,N)]
    if zopf: braid(); return
    M={0:1,1:.72,2:.30,3:.15}[lod]; TR=bool(lod)
    if lod: schale(*{1:(40,16),2:(26,10),3:(16,7)}[lod])
    for sg in(1,-1):
        for n,rad,f,bk,am in((26,1.25,.30,0,.1),(42,.85,.52,0,.15),(56,.60,.80,0,.22),(66,.40,.96,0,.28),(70,.24,1.02,0,.34)):
            n=int(n*M); of=r.uniform(0,1)
            for j in range(n):
                t=np.clip((j+of+r.uniform(-.4,.4))/n,0,1)**1.05; b_=r.uniform(.04,.25) if rad<.7 and r.random()<.4 else 0; dA=un(HL(t)-Z0)*0+[0,r.uniform(-.25,.7),r.uniform(-.2,.35)]; lock(sweep(t,sg,f*r.uniform(.88,1.05),b_,amp=am,sd=sg*1.3+r.normal()*.4,jit=r.normal()*.25,dA=dA,rise=r.uniform(.16,.34)),rad*r.uniform(.7,1.25),tip=(.015,.5))
        # the middle: locks that cross the centre line, so no bald parting shows from above or behind
        for j in range(int(30*M)):
            t=r.uniform(0,.10); x=sweep(t,sg,r.uniform(.55,1.0),r.uniform(0,.12),amp=.2,jit=r.normal()*.3,sd=r.normal(),cl=.2); q=np.linspace(0,1,len(x)); x[:,0]-=sg*np.sin(np.pi*q**.8)*r.uniform(.3,1.9); lock(x,r.uniform(.3,.75),tip=(.015,.5))
        # a loose wave from the forehead over the temple to the ear and back
        for j in range(int({0:120,1:76,2:20,3:7}[lod])):
            t=r.uniform(.015,.40)**.9; e=min(t/.36,1.1); A=HL(t)+[0,r.uniform(-.2,.9),r.uniform(-.1,.7)]; w_=r.normal()*.55; o_=r.uniform(-.5,1.5); pts=[A,A*(1-.45)+np.array([7.2,-6.0,8.9])*.45+[0,.3*o_,.55*(1-e)+o_],[7.3,-5.2,7.3-1.7*e+w_+.6*o_],[8.3,-2.4,6.3-1.7*e+w_],[8.8,.8,5.9-1.5*e-w_],[8.4,4.4,4.6-1.0*e],[5.6,8.4,3.2-.6*e],G+[.6,0,.3]]; x=line(pts)(np.linspace(0,1,26)); q=np.linspace(0,1,26); f=r.uniform(.62,1.04)*np.clip(q/.22,0,1)**.7*(1-.4*np.clip((q-.85)/.15,0,1)); x=put(x,f,.14*np.sin(q*9+e*2+sg)*np.clip(q*4,0,1)+.12*np.sin(np.pi*q)); lock(x*[sg,1,1],r.uniform(.18,.5) if j%3 or lod>1 else r.uniform(.02,.06),sides=7,tip=(.015,.5))
        for j in range(int(26*M)):      # closes the small notch where the parting starts
            t=r.uniform(0,.035); x=sweep(t,sg,r.uniform(.12,.5),0,k=16,amp=.1,jit=r.normal()*.2,cl=.1,dA=[-sg*0+r.uniform(-.5,.2),r.uniform(-.25,.3),r.uniform(-.25,.2)],rise=.6); q=np.linspace(0,1,16); x[:,0]-=sg*2.0*np.sin(np.pi*q**.8)*r.uniform(.3,1); lock(x,r.uniform(.07,.28),sides=6,tip=(.015,.5))
        # nape: short hair combed towards the braid, closes the edge behind the ear
        for j in range(int(70*M)):
            t=r.uniform(.70,1); lock(sweep(t,sg,r.uniform(.12,.5),0,k=14,amp=.15,jit=r.normal()*.3,cl=.3,dA=[0,r.uniform(-.9,.5),r.uniform(-.9,.4)],rise=.5),r.uniform(.12,.42),sides=6,tip=(.015,.5),vr=(.0,1))
        for j in range(int(90*M)):      # neck edge, right over the painted roots
            z=r.uniform(-8.2,-1.5); y=np.interp(z,[-8.2,-5,-1.5],[5.2,3.5,3.1])+abs(r.normal())*1.1-.25; A=put(np.array([[6.0 if z>-4 else 5.4,y,z]]),0)[0]; B=np.array([1.2,9.6,-3.2+.25*z]); C=(A+B)/2+[1.6,.6,-.3]; Q=np.linspace(0,1,14)[:,None]; p=(1-Q)**2*A+2*Q*(1-Q)*C+Q*Q*B; q=Q[:,0]; p[:,2]+=.25*np.sin(q*7+z)*q; lock(put(p,.62*np.sin(np.pi*q*.62)**.9*r.uniform(.6,1.1))*[sg,1,1],r.uniform(.06,.34),sides=6,tip=(.015,.5),vr=(0,1))
        if lod<2:
            for j in range(900 if lod==0 else 620):      # fine ones that make the hairline
                t=r.uniform(0,.93)**1.1; lock(sweep(t,sg,r.uniform(.35,1.0),0,k=12,amp=.4,jit=r.normal()*1.1,sd=sg*1.3,ro=.02,rise=r.uniform(.12,.4),dA=[0,r.uniform(-.8,.3),r.uniform(-.45,.2)]),r.uniform(.014,.06),sides=4,tip=(.3,.4),vr=(.2,1))
        if lod<2:
            for j in range(330 if lod==0 else 60): lock(sweep(r.uniform(0,1),sg,r.uniform(1.0,1.16),r.uniform(0,.4),k=16,amp=r.uniform(.4,.9),jit=r.normal()*1.6,sd=r.uniform(0,6)),.017,sides=3,flat=1,tip=(.8,.3),vr=(.4,1))
            for j in range(46 if lod==0 else 20):      # flyaways standing off the outline
                t=r.uniform(0,.8); x=sweep(t,sg,1.,0,k=22,sd=r.uniform(0,6)); i=r.integers(3,14); y=x[i:i+7]; o=un(y-Z0); lock(y+o*(np.linspace(0,1,7)**1.4*r.uniform(.5,1.5))[:,None],.016,sides=3,flat=1,tip=(.8,.3),vr=(.4,1))
        # loose curved strands in front of and behind the ear
        for j in range({0:26,1:14,2:3,3:0}[lod]):
            front=j%3!=2; y,z,x0=(r.uniform(-4.6,-2.2),r.uniform(2.9,4.4),6.9) if front else (r.uniform(3.2,4.8),r.uniform(-2,1),6.6); l=r.uniform(6,14.5) if front else r.uniform(5,10); q=np.linspace(0,1,30); d=q*l; zz=z+.35*np.sin(q*np.pi)-d; base=np.interp(zz,[-15,-9,-5,0,4],[4.4,5.3,6.6,7.5,7.2]); ph=(1.2 if front else 4)+sg*.8+r.normal()*.55; am=r.uniform(.25,.7); x=base+.25+r.uniform(0,1.5)*q**.8+am*.6*np.sin(d*.75+ph)*q; yy=y+r.uniform(-.16,.30)*d+am*(np.cos(d*.75+ph)-np.cos(ph)); x[0]=x0-.2; x[1]=x0+.25
            lock(np.c_[x*sg,yy,zz],(r.uniform(.03,.055) if j<6 else .018),sides=5 if j<6 else 3,flat=.6,tip=(.5,.12),up=np.tile([sg*1.,0,0],(30,1)),mixn=.1,keep=lod==2,vr=(.3,1))
def strandtex(w=1536,h=512):
    """left = root, right = end of a lock: dark roots, a warm sheen band, darker towards the braid; bunches of hairs differ in tone"""
    g=np.random.default_rng(3); H=np.zeros((h,w),np.float32); C=np.zeros_like(H); x=np.arange(w)
    for i in range(2300):
        y0=g.uniform(-10,h+10); wd=int(g.choice([1,1,1,2,2,3])); y=y0+g.uniform(1,6)*np.sin(x/g.uniform(140,420)+g.uniform(0,6.3)); a=int(g.uniform(-w*.5,w*.8)); e=a+int(g.uniform(.4,1.2)*w); pt=np.stack([x,y],1)[max(a,0):max(min(e,w),2)][::12]
        if len(pt)>2: v=float(g.uniform(.1,1)**1.3); cv2.polylines(H,[np.round(pt*8).astype(np.int32)],False,v,wd,cv2.LINE_AA,3); cv2.polylines(C,[np.round(pt*8).astype(np.int32)],False,float(g.uniform(0,1)),wd,cv2.LINE_AA,3)
    X,Y=np.meshgrid(x/w,np.arange(h)/h); yb=np.arange(h); tone=np.interp(yb,np.linspace(0,h,38),g.random(38))*.6+np.interp(yb,np.linspace(0,h,11),g.random(11))*.4; tone=tone[:,None]; sh=(np.interp(yb,np.linspace(0,h,24),g.normal(size=24))*.07)[:,None]
    bump=lambda c,s:np.exp(-((X+sh-c)/s)**2); L=1.05-.05*np.clip(X/.10,0,1); L=L*(.62+1.0*bump(.26,.12)+.55*bump(.60,.10))*(1-.45*np.clip((X-.8)/.2,0,1)); L=L*(.45+1.1*tone)
    dark=np.array([.013,.0038,.0018]); mid=np.array([.105,.027,.0095]); hi=np.array([.33,.108,.040]); k=np.clip(H*1.15,0,1)[...,None]; c_=np.clip(C*.8+.35*(L-.8),0,1)[...,None]**1.3; col=(dark*(1-k)+(mid*(1-c_)+hi*c_)*k)*np.clip(L,.18,1.9)[...,None]
    b_=cv2.GaussianBlur(H+.0*C,(0,0),.8)+.8*cv2.GaussianBlur(np.broadcast_to(tone,H.shape).astype(np.float32),(0,0),3)*3; gy=np.gradient(b_,axis=0)*1.3; n=np.stack([-np.gradient(b_,axis=1)*.8,gy,np.ones_like(H)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); o=np.stack([.45+.55*np.clip(H*1.4,0,1)*np.clip(.5+tone,0,1),.58+.14*(1-H),np.zeros_like(H)],-1); return col,n,o
def fertig(lod,name,zopf=False):
    bau(lod,zopf); v=np.concatenate(V);f=np.concatenate(F);u=np.concatenate(U);n=np.concatenate(N); tri=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); fn=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]]); fl=(fn*n[tri].sum(1)).sum(1)<0; tri[fl]=tri[fl][:,::-1]; print('hair',name,len(tri)); return v,n,tri,u[tri]
def schreib(name,v,n,tri,uv): m_=lambda p:np.c_[p[:,0],p[:,2],-p[:,1]]; np.savez_compressed(f'haar6/{name}.npz',P=(m_(v)/100+SEAT).astype(np.float32),N=m_(n).astype(np.float32),F=tri.astype(np.int32),UV=uv.astype(np.float32))
if __name__=='__main__':
    os.makedirs('haar6',exist_ok=True); import shutil; w=sys.argv[1] if len(sys.argv)>1 else 'alles'
    schreib('haar_voll',*fertig(0,'voll')); schreib('zopf_voll',*fertig(0,'zopf',True))
    if w=='alles':
        for lv in(0,1,2): schreib(f'haar_{lv}',*fertig(lv+1,f'haar {lv}')); schreib(f'zopf_{lv}',*fertig(lv+1,f'zopf {lv}',True))
    c,n,o=strandtex(); sr=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)
    for f,a in(('C',sr(c)),('N',n*.5+.5),('O',o)): im=cv2.imread(f'kopf6/T_Yrsa6_{f}.png'); im[1536:,:1536]=(a.clip(0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(f'haar6/T_Yrsa6_{f}.png',im)
