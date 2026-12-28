"""The giant ox that carries the tent fortress (sheet zeltochse-2b). Built in the riding ox's units, the game file is TWICE that size.
Roof bands are separate pieces of unequal length (never a closed ring), bronze carries plain steps and hammer marks only."""
import sys,time,pickle; from base import *; import skin as sk,gear as ge,wool as wo,ox
from gear import part,mirror,bronze,rope,strap,gem,RED,CREAM
SCALE=2.0
def pose_head(P=(.985,0,1.555),pitch=46.):
    a=np.radians(pitch); sk.P0[:]=P; sk.AX[:]=(np.cos(a),0,-np.sin(a)); sk.FR[:]=(np.sin(a),0,np.cos(a)); sk.RH[:]=np.stack([sk.AX,sk.LAT,sk.FR],1)
pose_head(); hp=sk.hp
sk.HORN[:]=[(1.00,.09,1.62),(1.015,.24,1.64),(1.04,.385,1.53),(1.085,.455,1.33),(1.19,.475,1.155),(1.345,.470,1.105),(1.475,.445,1.20),(1.515,.420,1.36)]
for q in (sk.FL,sk.HL): pass
WO=np.array([.115,.062,.032]); WALL=np.array([.150,.034,.026]); GOLD=np.array([.62,.36,.10])
CX,FLOOR_=-.36,1.67
def torso(vox=.012):
    V=Vol((-1.5,-.78,.25),(1.30,.78,2.15),vox); x,y,z=V.grid()
    T=np.array([[-1.16,1.02,.10,.12],[-1.08,1.03,.30,.29],[-.85,1.04,.42,.41],[-.5,1.03,.46,.45],[-.1,1.06,.48,.46],[.22,1.17,.55,.47],[.50,1.33,.66,.47],[.72,1.42,.63,.43],[.92,1.43,.47,.34],[1.04,1.41,.16,.15]])
    q=[PchipInterpolator(T[:,0],T[:,i],extrapolate=True)(np.clip(V.x,-1.16,1.04))[:,None,None].astype(F) for i in (1,2,3)]
    a=np.sqrt((y/q[2])**2+((z-q[0])/q[1])**2); d=(a-1)*np.minimum(q[1],q[2]); ex=np.maximum(np.maximum(-1.16-V.x,V.x-1.04),0)[:,None,None]; V.d=(np.sqrt(np.maximum(d,0)**2+ex**2)+np.minimum(d,0)).astype(F); V.d=gaussian_filter(V.d,2.); el=(1-np.sqrt(((x-CX)/.80)**2+(y/.60)**2))*.60; ct=np.minimum(el,z-(FLOOR_-.05)); V.d=np.maximum(V.d,ct).astype(F); V.d=gaussian_filter(V.d,1.2); return V
def sheet(name,R,C,team,b,th=.007,ring=False,rough=.92):
    """closed cloth from a grid n x m of points; ring closes the first direction"""
    n,m,_=R.shape; A=np.concatenate([R[-1:],R,R[:1]]) if ring else R; N=np.cross(np.gradient(A,axis=0),np.gradient(A,axis=1)); N=N[1:-1] if ring else N; N=nrm(N); I=R-N*th; k=n*m; i,j=np.meshgrid(np.arange(n if ring else n-1),np.arange(m-1),indexing='ij'); i2=(i+1)%n; a,b_,c,d=(i*m+j).ravel(),(i2*m+j).ravel(),(i2*m+j+1).ravel(),(i*m+j+1).ravel(); f=np.r_[np.c_[a,b_,c],np.c_[a,c,d]]; e=np.sort(np.r_[f[:,:2],f[:,1:],f[:,[2,0]]],1); u,cn=np.unique(e,axis=0,return_counts=True); u=u[cn==1]; f=np.r_[f,f[:,::-1]+k,np.c_[u,u[:,1]+k],np.c_[u[:,0],u[:,1]+k,u[:,0]+k]]; v=np.r_[R.reshape(-1,3),I.reshape(-1,3)]; C=C.reshape(-1,3); p=part(name,v,f,np.r_[C,C*.45],rough,t=np.r_[team.ravel(),team.ravel()],b=b); n0=normals(v,p['f'])[:k]; 
    if (n0*N.reshape(-1,3)).sum()<0: p['v']=np.r_[(R+N*th).reshape(-1,3),R.reshape(-1,3)]
    return p
def wood(P,r,b='sattel',seg=12,name='wood',n=None,seed=0,col=WO):
    P=np.array(P,float); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); n=n or max(8,int(L/.012)); C=curve(P,n) if len(P)>2 else P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]; R=np.full(n,r)*(1+.10*noise(np.c_[np.linspace(0,L,n)*9,np.full(n,seed*3.1),0*C[:,0]],1.,seed+3)); v,f=tube(C,R,seg); g=noise(v*[1,1,1],70,seed+5); v=v+normals(v,f)*(g*.0016)[:,None]; c=col*(1+.45*g+.35*noise(v,14,seed+1))[:,None]; return part(name,v,f,c,.82,b=b)
def lash(c,ax,r,h=.045,b='sattel',seed=0):
    """rope wound round a pole"""
    ax=nrm(np.array(ax,float)); s=nrm(np.cross(ax,[.3,.2,1.] if abs(ax[2])<.9 else [1.,0,0])); w=np.cross(ax,s); t=np.linspace(0,2*np.pi*4,110); C=np.array(c)+s*np.cos(t)[:,None]*(r+.003)+w*np.sin(t)[:,None]*(r+.003)+ax*((t/t[-1]-.5)*h)[:,None]; v,f=tube(C,np.full(110,h/8*1.05),8); return part('lash',v,f,np.array([.30,.17,.075])*(1+.4*noise(v,90,seed))[:,None],.88,b=b)
def oval(th,a,b): return np.stack([CX+a*np.cos(th),b*np.sin(th)],-1)
def pieces(P,cuts,L):
    """which part of the path carries pattern"""
    m=np.zeros(P.shape,bool); e=np.full(P.shape,1e3)
    for a,b in cuts: a*=L; b*=L; q=(P>a)&(P<b); m|=q
    return m
def roof(r1,r0,z1,z0,cuts,per,step,rise,seed,sag=.06,n=760,m=150,band=(.50,.74),scal=.018,ns=9):
    """r1,r0 = (half length, half width) at the top and at the eave"""
    th=np.linspace(0,2*np.pi,n,endpoint=False); s=np.linspace(0,1,m); a=r1[0]+(r0[0]-r1[0])*s; b=r1[1]+(r0[1]-r1[1])*s; z=z1+(z0-z1)*(.46*s+.54*s**2.1); drop=st(.90,1.,s); X=CX+np.cos(th)[:,None]*(a+.0*drop); Y=np.sin(th)[:,None]*b; sc=np.abs(np.sin(th*ns/2+seed+.35*np.sin(3*th+seed)))[:,None]; rb=np.mod(th,2*np.pi)/(2*np.pi)*(20 if r0[0]>.6 else 14); dp=np.random.default_rng(seed).uniform(.6,1.4,24)[np.floor(rb).astype(int)]*.017*(r0[0]/.88)**.6; Z=z[None]-drop*(.020)-(np.abs(np.sin(np.pi*rb))*dp)[:,None]*(np.sin(np.pi*np.clip(s,0,1)**.8)+.8*s**3)[None]; R=np.stack([X,Y,Z+0*X],-1); R=R+[0,0,1]*(.006*noise(R.reshape(-1,3),5,seed).reshape(n,m)*np.sin(np.pi*s))[...,None]
    rm=np.sqrt(a*b); sl=np.r_[0,np.cumsum(np.hypot(np.diff(a),np.diff(z)))]; L=2*np.pi*rm[int(m*.62)]; P=(th/(2*np.pi)*L)[:,None]*np.ones((1,m)); S=np.broadcast_to(sl,(n,m)); mid=sl[int(m*np.mean(band))]; w=.017; h=lambda p:np.floor(np.abs(((p/per+.5)%1)-.5)*2*(per/2)/step+.5)*rise-rise*np.floor(per/2/step)/2
    h1,h2=h(P-w),h(P+w); hi,lo=np.maximum(h1,h2),np.minimum(h1,h2); on=pieces(P,cuts,L); cream=on&(S>mid-hi-w)&(S<mid-lo+w); e2=(S>sl[-1]-.022)|(S<.016); wv=noise(np.stack([P,S,0*P],-1).reshape(-1,3),75,seed).reshape(n,m); we=noise(R.reshape(-1,3),4,seed+2).reshape(n,m); g=cream|e2; C=np.where(g[...,None],CREAM*.88,RED)*(1+.30*wv+.25*we)[...,None]; C=C*(1-.30*st(.25,0,s))[None,:,None]*(1-.25*st(.8,1.,s))[None,:,None]; N=nrm(np.cross(np.gradient(np.concatenate([R[-1:],R,R[:1]]),axis=0),np.gradient(np.concatenate([R[-1:],R,R[:1]]),axis=1))[1:-1]); N*=np.sign(N[...,2:].mean()); R=R+N*((g*.0045+.002*wv)[...,None]); p=sheet('roof',R,C,np.where(g,0,1.),'sattel',.012,True); return p,R[:,-1],nrm(np.c_[np.cos(th)*r0[1],np.sin(th)*r0[0],0*th])
def motif(x,y,w,h):
    """banner pattern: a stepped mountain over two stepped chevrons, inside a border; x along -1..1 of half width w, y down from the top"""
    bx=(w-np.abs(x)<.030)|(h-y<.034)
    if w<.2: q=.024; k=np.floor(np.abs(x)/q+.5)*q; return bx|sum((np.abs(y-(y0+k*.9))<.017)&(np.abs(x)<w-.045) for y0 in (h*.22,h*.48))>0
    q=.030; k=np.floor(np.abs(x)/q+.5)*q; k1=np.floor((np.abs(x)+.004)/q+.5)*q; c=np.zeros(x.shape,bool)
    for y0,t in ((h*.50,.040),(h*.68,.030)): c|=(np.abs(y-(y0+k*.78))<t*.72)&(np.abs(x)<w-.07)&(y<h-.06)
    top=h*.16; c|=(y>top)&(y<h*.40)&(np.abs(x)<np.floor((y-top)/.036+1)*.026)&~((y>top+.085)&(np.abs(x)<np.floor((y-top-.085)/.036+1)*.016)); return bx|c
def banner(c,du,w,h,b,seed,bul=.02,n=150,tass=9):
    """hanging cloth: c = middle of its upper edge, du = unit direction along the edge"""
    du=np.array(du,float); out=np.cross(du,[0,0,1.]); out*=np.sign(out@(np.array(c)*[1,1,0]-[CX,0,0])) or 1; m=int(n*h/(2*w)); x=np.linspace(-w,w,n)[:,None]*np.ones((1,m)); y=np.linspace(0,h,m)[None]*np.ones((n,1)); f=.012*np.sin(x*17+seed)*(y/h)**1.2+.010*np.sin(x*9+y*5+seed*2)*(y/h)+bul*np.sin(np.pi*y/h*.8); R=np.array(c)+du*x[...,None]+out*(f+.0)[...,None]-np.array([0,0,1.])*y[...,None]; cr=motif(x,y,w,h); wv=noise(np.stack([x,y,0*x],-1).reshape(-1,3),80,seed).reshape(n,m); we=noise(R.reshape(-1,3),5,seed).reshape(n,m); C=np.where(cr[...,None],CREAM*.88,RED)*(1+.3*wv+.25*we)[...,None]; dirt=st(.5,1,y/h)*np.clip(.4+we,0,1)*.4; C=C*(1-dirt[...,None])+np.array([.07,.045,.03])*dirt[...,None]; R=R+out*((cr*.004+.002*wv)[...,None]); A=[sheet('banner',R,C,np.where(cr,0,1-dirt*.8),b,.009)]; k=np.round(np.linspace(4,n-5,tass)).astype(int)
    v,f_=tube(R[:,-1]-[0,0,.004],np.full(n,.009),8); A.append(part('hem',v,f_,GOLD*.55*(1+.4*noise(v,80,2))[:,None],.7,b=b))
    for i in k:
        p=R[i,-1]-[0,0,.008]; L=.085*(1+.15*np.sin(i*7.)); t=np.linspace(0,1,14); v,f_=tube(p-np.c_[0*t,0*t,t*L],np.interp(t,[0,.12,.22,.30,.6,1],[.007,.013,.009,.013,.018,.021]),18); a=np.arctan2(v[:,1]-p[1],v[:,0]-p[0]); g=.6+.4*np.sin(a*9); c_=np.where((v[:,2]>p[2]-L*.27)[:,None],GOLD*.6,RED*1.05)*g[:,None]; A.append(part('tassel',v,f_,c_,.85,t=(v[:,2]<p[2]-L*.27)*1.,b=b))
    return A
def pennant(p,dirn,L,w,seed,b='sailA'):
    """long torn streamer"""
    n,m=150,15; t=np.linspace(0,1,n); d=nrm(np.array(dirn,float)); sd=np.cross(d,[0,0,1.]); A=[]
    for q,(l,dz,ww) in enumerate(((1.,.0,1.),(.72,-.035,.7))):
        c=np.array(p)+d*(t*L*l)[:,None]+sd*(.045*np.sin(t*9+seed+q)*t**.8)[:,None]+[0,0,1.]*((.035*np.sin(t*11+seed*2+q*1.3)*t+dz*t-.05*t**2))[:,None]; hw=w*ww*(.5-.36*t+.05*np.sin(t*23+seed))*np.where(t>.97,.4,1); x=np.linspace(-1,1,m); R=c[:,None]+[0,0,1.]*(hw[:,None]*x)[...,None]+sd*(.008*np.sin(t*30+seed)[:,None]*x)[...,None]; wv=noise(R.reshape(-1,3),60,seed).reshape(n,m); A.append(sheet('pennant',R,RED*(1+.35*wv)[...,None]*1.0,np.ones((n,m)),b,.004))
    return A
PEN=[]
def tent():
    A=[]; rg=np.random.default_rng(3); fr=[]     # fringe paths: (points, outward)
    a0,b0=.88,.655
    # platform: planks across, a rim beam, skids on the back
    x0=CX-a0*.93; nb=17
    for i in range(nb):
        x=x0+(i+.5)*(2*a0*.93/nb); y=b0*.93*np.sqrt(max(0,1-((x-CX)/(a0*.945))**2)); w=a0*.93/nb*.96; V=Vol((x-w-.01,-y-.02,FLOOR_-.045),(x+w+.01,y+.02,FLOOR_+.02),.0075); X,Y,Z=np.meshgrid(V.x-x,V.y,V.z-FLOOR_+.012,indexing='ij'); q=np.maximum(np.maximum(np.abs(X)-w+.004,np.abs(Y)-y),np.abs(Z)-.018)-.003; V.d=q.astype(F); v,f=V.mesh(); g=noise(v*[1,.12,1],70,i); A.append(part('plank',v,f,WO*(.8+.3*rg.random()+.35*g)[:,None],.85,b='sattel'))
    th=np.linspace(0,2*np.pi,160); A.append(wood(np.c_[oval(th,a0*.95,b0*.95),np.full(160,FLOOR_-.012)],.026,n=260,seed=1,name='rail'))
    for s in (1,-1): A.append(wood([(CX-a0*.98,s*.30,FLOOR_-.055),(CX,s*.31,FLOOR_-.062),(CX+a0*.98,s*.30,FLOOR_-.050)],.040,seed=2+s,name='beam'))
    for x in (-.85,-.36,.12): A.append(wood([(x,-b0*1.02,FLOOR_-.07),(x,b0*1.02,FLOOR_-.07)],.030,seed=int(x*10)+20,name='beam'))
    # railing
    k=19; T=np.linspace(0,2*np.pi,k,endpoint=False)+.08; rz=(FLOOR_+.075,FLOOR_+.165)
    for i,t in enumerate(T):
        p=oval(t,a0*.95,b0*.95); lean=rg.normal(0,.012,2); A.append(wood([(*p,FLOOR_-.05),(*(p+lean),FLOOR_+.20+.02*rg.random())],.0165,seed=30+i,name='post')); A.append(lash((*(p+lean*.8),rz[1]),(0,0,1),.019,.035,seed=i))
    for j,z in enumerate(rz): t=np.linspace(0,2*np.pi,200); A.append(wood(np.c_[oval(t,a0*.965,b0*.965),z+.010*np.sin(t*5+j*2)+.006*np.sin(t*11)],.0145,n=420,seed=60+j,name='rail'))
    # inner tent: standing cloth between posts
    n,m=420,40; t=np.linspace(0,2*np.pi,n,endpoint=False); s=np.linspace(0,1,m); f_=1+.018*np.sin(t*34)[:,None]*np.ones((1,m)); R=np.stack([CX+.60*np.cos(t)[:,None]*f_,.43*np.sin(t)[:,None]*f_,FLOOR_+.01+s*.50*np.ones((n,1))],-1); wv=noise(R.reshape(-1,3)*[1,1,.3],60,5).reshape(n,m); A.append(sheet('wall',R,WALL*(1+.4*wv)[...,None]*(.55+.45*st(1.,.5,s))[None,:,None],np.zeros((n,m)),'sattel',.008,True))
    for i,t in enumerate(np.linspace(0,2*np.pi,14,endpoint=False)+.2): p=oval(t,.625,.455); A.append(wood([(*p,FLOOR_),(*(p*[1,1]),FLOOR_+.50)],.017,seed=80+i,name='post'))
    # roofs
    r,e,nn=roof((.40,.31),(a0,b0),2.52,2.115,[(.02,.21),(.27,.40),(.47,.71),(.79,.95)],.30,.030,.030,1); A.append(r); fr.append((e,nn))
    n=300; t=np.linspace(0,2*np.pi,n,endpoint=False); s=np.linspace(0,1,8); R=np.stack([CX+.40*np.cos(t)[:,None]*np.ones((1,8)),.31*np.sin(t)[:,None]*np.ones((1,8)),2.46+s*.10*np.ones((n,1))],-1); A.append(sheet('wall',R,np.broadcast_to(WALL*.6,(n,8,3)).copy(),np.zeros((n,8)),'sattel',.008,True))
    r,e,nn=roof((.125,.115),(.50,.405),2.86,2.545,[(.06,.30),(.39,.55),(.63,.93)],.235,.026,.026,4,sag=.05,n=620,m=110,ns=7,scal=.012); A.append(r); fr.append((e,nn))
    # dome: smooth, with a hammered skin, rim, amber and spike
    n=90; a=np.linspace(0,np.pi/2,40); pr=np.r_[[[.172,2.835],[.180,2.842],[.180,2.856],[.170,2.864]],np.c_[.160*np.cos(a)**.9,2.864+.125*np.sin(a)][:-1],[[.012,2.990]]]
    def lathe(pr,name,c=(CX,0),seg=96,col=None,bone='sattel',ham=.0018,z0=0.):
        k=len(pr); C=np.c_[np.full(k,c[0]),np.full(k,c[1]),pr[:,1]+z0]; t=np.linspace(0,2*np.pi,seg,endpoint=False); v=(C[:,None]+np.stack([np.cos(t)[None]*pr[:,:1],np.sin(t)[None]*pr[:,:1],0*t[None]*pr[:,:1]],-1)).reshape(-1,3); i,j=np.meshgrid(np.arange(k-1),np.arange(seg),indexing='ij'); q=(i*seg+j).ravel(); w=(i*seg+(j+1)%seg).ravel(); f=np.r_[np.c_[q,w,w+seg],np.c_[q,w+seg,q+seg]]; v=np.r_[v,C[[0,-1]]]; M=len(v); j=np.arange(seg); f=np.r_[f,np.c_[0*j+M-2,(j+1)%seg,j],np.c_[0*j+M-1,(k-1)*seg+j,(k-1)*seg+(j+1)%seg]]; f=orient(v,f); h=np.minimum(noise(v,34,3),0); v=v+normals(v,f)*(h*ham)[:,None]; c_,ro,me=bronze(v,f); return part(name,v,f,c_*1.15,ro,me,b=bone)
    A.append(lathe(pr,'dome'))
    def tip(c,z,k,bone='sattel'):   # collar, amber, spike
        out=[lathe(np.array([[.010,0],[.022,.004],[.024,.012],[.014,.020],[.012,.030]])*k,'cap',c,28,bone=bone,z0=z)]; t=np.linspace(0,1,22); pr=np.c_[np.sqrt(np.clip(1-(2*t-1)**2,0,1))**.9*.030+.0005,.028+t*.078]*k; g=lathe(pr,'amber',c,30,bone=bone,ham=.003,z0=z); n_=noise(g['v'],20,5); g['C']=np.clip(ge.AM*(.75+.7*st(-.3,.7,n_))[:,None],0,1); g['M'][:]=[.10,0,.10]; out.append(g); out.append(lathe(np.array([[.010,.100],[.022,.104],[.020,.114],[.010,.120],[.013,.140],[.008,.170],[.0012,.215]])*k,'cap',c,24,bone=bone,z0=z)); return out
    A+=tip((CX,0),2.985,1.25)
    # poles at the four corners
    for i,(x,y,h) in enumerate(((.24,.52,3.02),(.20,-.56,2.86),(-.98,.50,2.80),(-1.02,-.48,2.66))):
        A.append(wood([(x,y,FLOOR_-.12),(x+.01,y,2.2),(x*1.0-.005,y*1.01,h)],.026,seed=100+i,name='pole')); [A.append(lash((x+.005,y,z),(0,0,1),.028,.05,seed=i)) for z in (FLOOR_+.10,2.16,h-.10)]; A+=tip((x-.005,y*1.01),h-.006,1.05); PEN.append((x-.02,y*1.01,h-.045)); A+=pennant((x-.02,y*1.01,h+.05 if False else h-.045),(-1.,.18*np.sign(y)*(-1 if i%2 else 1),.10),.46+.06*(i%2),.085,i+1); g=gem(np.array([x+.03,y+.035*np.sign(y),2.055]),.150,.040,i,'sattel'); A+=g
    PEN.append((CX-.02,0,3.045)); A+=pennant((CX-.02,0,3.045),(-1,.12,.12),.70,.10,7)
    # ambers under the eave and on the railing
    for i,t in enumerate((.02,.62,1.25,1.95,2.55,3.14,3.75,4.35,5.0,5.65)): p=oval(t,a0*.985,b0*.985); A+=gem(np.array([*p,2.03]),.125+.03*(i%3==0),.034+.006*(i%3==0),i+20,'sattel')
    for i,t in enumerate((.55,.98,1.32,1.9,2.35,2.85,3.42,3.95,4.4,4.98,5.32,5.75)): p=oval(t,a0*1.005,b0*1.02); A+=gem(np.array([*p,FLOOR_-.055]),.15+.04*(i%2),.038+.006*(i%2),i+40,'sattel')
    # banners
    for s,b in ((1,'flapL'),(-1,'flapR')): A+=banner((CX-.10,s*(b0+.030),FLOOR_-.035),(1,0,0),.385,.60,b,2+s,tass=10); A+=banner((CX+.42+.02,s*(b0*.90+.03),FLOOR_-.03),nrm(np.array([.90,-s*.42,0])),.105,.34,b,5+s,tass=4,n=60)
    A+=banner((CX-a0*.98-.035,0,FLOOR_-.035),(0,1,0),.36,.56,'sailB',9,tass=9); return A,fr
def harness(U):
    A=[]
    for x,z0 in ((.02,1.30),(-.60,1.30)):   # two broad belly straps with plain stepped buckles
        a=np.linspace(-.62,np.pi+.62,60); a=np.linspace(np.radians(35),np.radians(-215),70); P=np.c_[np.full(70,x),.60*np.cos(a),1.0+.60*np.sin(a)]; P=U.snap(P,.118,30); P[:,0]=x; C=curve(P,240); N=U.grad(C); N[:,0]=0; N=nrm(N); A.append(strap(C,N,.105,.013,b='spine' if x>-.3 else 'hips'))
        for s in (1,-1):
            i=np.argmin(np.abs(C[:,2]-(1.02 if x>-.3 else .93))+(C[:,1]*s<0)*9); c,nn=C[i],N[i]; T=nrm(np.cross(nn,[1.,0,0])); W=Vol((-.085,-.085,-.02),(.085,.085,.05),.0042); X,Y,Z=np.meshgrid(W.x,W.y,W.z,indexing='ij'); box=lambda a,b,z0,z1,r=.006:np.maximum(np.maximum(np.abs(X)-a,np.abs(Y)-b),np.maximum(z0-Z,Z-z1))-.0; d=np.minimum(np.minimum(box(.072,.066,.0,.016),box(.056,.050,0,.024)),box(.036,.030,0,.032)); d=np.maximum(d,-np.maximum(np.maximum(np.abs(X)-.018,np.abs(Y)-.014),.02-Z)); W.d=gaussian_filter(d.astype(F),.8); v,f=W.mesh(); v=c+v[:,:1]*np.array([1.,0,0])+v[:,1:2]*T+v[:,2:]*nn; f=orient(v,f); h=np.minimum(noise(v,40,3),0); v=v+normals(v,f)*(h*.002)[:,None]; q=bronze(v,f); A.append(part('buckle',v,f,*q,b='spine' if x>-.3 else 'hips'))
    a=np.linspace(-1,1,31); P=np.c_[1.0-.85*np.abs(a)**2.2,.62*np.sin(a*np.pi/2),.74+.50*np.abs(a)**1.6]; P=U.snap(P,.135,20); P[:,1]=(P[:,1]-P[::-1,1])/2; P[:,[0,2]]=(P[:,[0,2]]+P[::-1][:,[0,2]])/2; A.append(rope(P,.026,n=300,b='chest',name='chestrope'))
    return A
def wraps():
    """three bronze bands with ambers round each horn's root"""
    C=curve(sk.HORN,260); out=[]; r=PchipInterpolator([0,.12,.3,.55,.8,.95,1],[.108,.110,.094,.071,.044,.016,.002])
    for q,(a,b) in enumerate(((.085,.155),(.165,.225),(.235,.285))):
        t=np.linspace(a,b,16); c=C[(t*259).astype(int)]; w=np.interp(np.linspace(0,1,16),[0,.06,.14,.2,.8,.86,.94,1],[.004,.016,.016,.009,.009,.016,.016,.004]); v,f=tube(c,np.c_[r(t)+w,(r(t)*(1.18-.18*st(.1,.4,t))+w)],64); h=np.minimum(noise(v,34,q),0); v=v+normals(v,f)*(h*.002)[:,None]; out.append(part('wrap',v,f,*bronze(v,f),b='head'))
    n=48
    for t,k in ((.12,.030),(.195,.024)):
        i=int(t*259); T=nrm(C[i+1]-C[i-1]); o=nrm(np.cross(T,[0,-1.,.0])); o=o if o[0]>0 else -o; o=nrm(o+np.array([0,.25,.15])); p=C[i]+o*(r(t)*1.10+.010); d=nrm(np.random.default_rng(1).normal(size=(4,3))); u,v_=np.meshgrid(np.linspace(0,np.pi,24),np.linspace(0,2*np.pi,32,endpoint=False),indexing='ij'); s=np.stack([np.cos(u),np.sin(u)*np.cos(v_),np.sin(u)*np.sin(v_)],-1).reshape(-1,3); i_,j=np.meshgrid(np.arange(23),np.arange(32),indexing='ij'); q=(i_*32+j).ravel(); e=(i_*32+(j+1)%32).ravel(); f=np.r_[np.c_[q,e,e+32],np.c_[q,e+32,q+32]]; g=part('gem',p+s*k*[.8,1.,1.],f,ge.AM*(.9+.4*noise(s,2,3))[:,None],.10,0,.1,b='head'); out.append(g)
    return out+[mirror(x) for x in out]
def crown():
    """brow cloth in a bronze frame with two plain stepped chevrons"""
    p=ge.brow(); q=(p['v']-sk.P0)/sk.HS; u=q@sk.AX; y=np.abs(q[:,1]); g=p['C'].sum(1); inner=(p['M'][:,1]<.0)|0; lum=p['C'].max(1); top=np.percentile(lum,70); red=st(.30,.16,lum); n=noise(p['v'],80,3); p['C']=np.clip(p['C']*(1-red)[:,None]*1.2+RED*(1+.3*n)[:,None]*red[:,None],0,1); p['M'][:,1]*=(1-red); p['M'][:,0]=p['M'][:,0]*(1-red)+.9*red; p['t']=red*1.; return p
def build(density=1.,seed=1,log=print):
    t0=time.time(); rg=np.random.default_rng(seed); T=torso(); H=sk.head(); L={'F':sk.leg(sk.FL),'H':sk.leg(sk.HL,hind=True)}
    for k in L: L[k].d=L[k].d-F(.022)
    U,P=ox.union(); ox.field(U,P,[(T,.05,0),(H,.05,0),(L['F'],.06,1),(L['H'],.06,1)]); parts=[]; G=[]; dark=np.array([.024,.015,.010])
    def skinpart(n,V,c,rough,b,mir=False):
        v,f=V.mesh(); p=part(n,v,f,c(v) if callable(c) else c,rough,b=b); parts.append(p)
        if mir: parts.append(mirror(p,b.replace('L','R')))
        return p
    bt=skinpart('skin',T,dark,.9,'torso')
    def hc(v): m=v-hp(.590,0,-.030); k=st(-.05,.03,m[:,0]); return dark*1.3*(1-k)[:,None]+np.array([.036,.024,.020])*k[:,None]*(1+.5*noise(v,60,3))[:,None]
    hd=skinpart('headskin',H,hc,.55,'headjaw'); lg={k:skinpart('legskin',L[k],dark*1.4,.9,'leg'+k+'L',True) for k in 'FH'}
    for k,q in (('F',sk.FL),('H',sk.HL)):
        c0=np.array([q['fe'][0],q['fe'][1],0]); 
        for v,f in sk.hoof(q): v=c0+(v-c0)*[1.22,1.22,1.12]; v[:,2]-=min(0,0); c=np.array([.050,.038,.032])*(1+.45*noise(v*[1,1,.25],70,5)+.5*st(.03,0,v[:,2]))[:,None]; p=part('hoof',v,f,c,.48,b='toes'+k+'L'); parts.append(p); parts.append(mirror(p,'toes'+k+'R'))
    v,f,k=sk.horn(n=320); n=noise(v,24,6); g=np.clip(st(.0,.45,k)+.25*n,0,1); c=np.array([.26,.175,.095])*(1-g)[:,None]+np.array([.56,.45,.29])*g[:,None]; tip=st(.90,.995,k)[:,None]; c=c*(1-tip)+np.array([.30,.22,.14])*tip; c=c*(1+.18*noise(v*[1,1,.4],90,2))[:,None]*(1-.35*st(.35,.8,noise(v,30,11)))[:,None]; p=part('horn',v,f,c,.38,b='head'); parts+=[p,mirror(p)]
    parts.append(crown()); parts.extend(ge.eyes()); parts.extend(wraps()); A,fr=tent(); parts.extend(A); parts.extend(harness(U)); log('solid',round(time.time()-t0,1),sum(len(p['f']) for p in parts))
    e0=hp(.12,.185,-.09); e1=e0+np.array([-.08,.15,-.09]); v,f=tube(curve([e0,(e0+e1)/2+[0,0,.012],e1],24),np.c_[.012+.045*np.sin(np.linspace(.35,np.pi,24))**.8,.008+.014*np.sin(np.linspace(.5,np.pi,24))],20,up=(1,0,.4)); p=part('ear',v,f,dark*1.6,.9,b='earL'); parts+=[p,mirror(p,'earR')]
    R3=lambda n,a:rg.normal(0,a,(n,3))
    def patch(name,V,mesh,count,fn,b,K=11,mir=False,prongs=3,coll=None):
        Pp=sample(mesh['v'],mesh['f'],int(count*density),rg); Nn=V.grad(Pp); q=fn(Pp,Nn); on=q.pop('on'); Pp,Nn=Pp[on],Nn[on]; q={k:(x[on] if isinstance(x,np.ndarray) and len(x)==len(on) else x) for k,x in q.items()}; wid=q.pop('w'); col=q.pop('col'); D=q.pop('D'); D=nrm(D-Nn*(D*Nn).sum(1,keepdims=True)+1e-6); g=wo.grow(coll or U,Pp,Nn,D,q.pop('L'),K,rg,**q); d=dict(n=name,G=g,N=Nn,w=wid,col=col,b=b,prongs=prongs); G.append(d)
        if mir: G.append(dict(d,G=g*[1,-1,1],N=Nn*[1,-1,1],b=b.replace('L','R')))
    def body(P,N,want):
        x,y,z=P.T; n=len(P); q=noise(P,3,11)*.10; edge=.20+.10*np.clip((1.35-z)/.6,-.5,1)+q; cream=x>edge; chest=st(1.15,.7,z)*(x>.55); under=(z>1.44)&(x<.05)|(x<-.95)&(z>1.5); sg=np.sign(y+rg.normal(0,.03,n)); fr=st(.45,.85,x); D=np.c_[-.55+.55*fr,sg*(.55+.55*st(0,.12,np.abs(y)))+rg.normal(0,.10,n),-.60-.6*st(1.6,1.1,z)]+R3(n,.07); D[cream]+=np.c_[noise(P,4,21),noise(P,4,22),noise(P,4,23)][cream]*.30; D=nrm(D-N*(D*N).sum(1,keepdims=True)); D=np.where((D[:,2:]>.02)&(N[:,2:]<.97),-D,D)
        L=np.where(cream,.46+.12*chest,.24+.13*st(1.05,.7,z))*rg.uniform(.72,1.2,n); shade=3.+2.2*noise(P,3,31)+rg.normal(0,.9,n)-2.4*st(1.5,.8,z); col=np.where(cream,np.clip(np.round(shade),0,6),7+np.clip(np.round(shade+1.),0,6)).astype(int); col=np.where(cream&(rg.random(n)<.55*st(1.05,.65,z)),15,col); return dict(on=~under&(cream==bool(want)),L=L,D=D,w=np.where(cream,.045,.050)*rg.uniform(.7,1.3,n),col=col,phase=2*np.pi/.23*((2.-z)-.45*x)+1.7*noise(P,3.,41),lift=np.where(cream,.17-.07*st(.6,.95,N[:,2]),.18),grav=np.where(cream,.16,.34),off=np.where(cream,.066,.055),curl=np.where(cream,.050,.010)*rg.uniform(.75,1.25,n),wave=np.where(cream,.23,.24))
    patch('mane',T,bt,56000,lambda P,N:body(P,N,1),'torso',K=20); patch('body',T,bt,34000,lambda P,N:body(P,N,0),'torso',K=12)
    def crest(P,N):
        r=body(P,N,1); n=len(P); r['on']&=np.abs(P[:,1])<.18; r['D']=np.c_[np.where(P[:,0]+rg.normal(0,.09,n)>.50,1.,-1.),np.sign(P[:,1])*.35+rg.normal(0,.35,n),-.3+0*P[:,0]]; x_=np.abs(P[:,0]-.50)<.11; r['D'][x_]=np.c_[rg.normal(0,.5,n),-np.sign(P[:,1]),0*P[:,0]][x_]; r['L']=.36*rg.uniform(.7,1.2,n); r['grav']=np.full(n,.08); return r
    patch('crest',T,bt,50000,crest,'torso',K=20)
    def skirt(P,N):   # dark belly wool in long tufts
        x,y,z=P.T; n=len(P); on=(z>.66)&(z<1.02)&(N[:,2]<.35)&(x<.92)&(rg.random(n)<np.where(z<.80,1.,.5)); low=.50+.07*noise(P*[1,1,0],5,61)+.05*rg.normal(0,1,n); L=np.clip(z-low,.12,.50)*rg.uniform(.85,1.08,n); D=np.c_[-.10+.12*rg.normal(0,1,n),N[:,1]*.10+.10*rg.normal(0,1,n),-1.+0*z]; return dict(on=on,L=L,D=D,w=.054*rg.uniform(.7,1.3,n),col=np.clip(np.round(9.2+1.8*noise(P,4,33)+rg.normal(0,1.2,n)),7,13).astype(int),lift=np.where(x<.05,.10,.22),grav=.55,off=.05,curl=.012*rg.uniform(.5,1.5,n),wave=.26)
    patch('skirt',T,bt,24000,skirt,'torso',K=14)
    for g in G:     # neighbouring locks gather into tufts
        if g['n'] not in ('mane','crest'): continue
        Q=g['G']; n,K,_=Q.shape; ld=rg.permutation(n)[:max(40,int(n*(.040 if g['n']=='mane' else .12)))]; d,j=cKDTree(Q[ld,0]).query(Q[:,0]); t_=np.linspace(0,1,K)[None,:,None]; k=.84*st(.15,.06,d)[:,None,None]*t_**1.1; g['G']=Q*(1-k)+(Q[ld][j]+(Q[:,:1]-Q[ld][j][:,:1])*.25)*k
    for g in G:     # locks that stand off are laid back onto the coat
        if g['n'] not in ('mane','body','crest'): continue
        Q=g['G']; n,K,_=Q.shape; cap=np.linspace(.012,.105,K)[None]
        for _i in range(5):
            pq=Q.reshape(-1,3); sd_=U.at(pq).reshape(n,K); d=np.maximum(sd_-cap,0)-np.maximum(np.linspace(-.004,.034,K)[None]*(1+.6*np.sin(np.arange(n)))[:,None]-sd_,0); Q=Q-(U.grad(pq).reshape(n,K,3))*(d*.9)[...,None]
        if g['n'] in ('mane','crest'):     # never under the skin shell of the game file
            tg=np.interp(np.linspace(0,1,K),[0,.18,1],[0,.050,.070])[None]
            for _i in range(2): pq=Q.reshape(-1,3); s_=T.at(pq).reshape(n,K); Q=Q+T.grad(pq).reshape(n,K,3)*np.maximum(tg*(1+.12*np.sin(np.arange(n)*1.7))[:,None]-s_,0)[...,None]
        g['G']=Q
    for g in G:     # no lock stands off the body or points up
        if g['n']=='skirt': continue
        e=g['G'][:,-1]; ok=(U.at(e)<np.where(g['N'][:,2]>.5,.125,.14))&(e[:,2]<g['G'][:,0,2]+.05); print(g['n'],'kept',round(float(ok.mean()),2))
        for k in ('G','N','w','col'): g[k]=g[k][ok]
    hz=curve(sk.HORN,60); hz=cKDTree(np.r_[hz,hz*[1,-1,1]])
    for g in G:
        q=(g['G']-sk.P0)/sk.HS; u=q@sk.AX; w=q@sk.FR; y=np.abs(g['G'][...,1]); d=hz.query(g['G'])[0]; z=g['G'][...,2]; x=g['G'][...,0]; bad=((d<.08)|((w>.02)&(y<.24)&(u>-.12))|((w>-.06)&(y<.27)&(u>.12))|((z>FLOOR_-.10)&(((x-CX)/.78)**2+(y/.58)**2<1))); wo.cutshort(g,bad)
    def beardy(P,N):
        q=(P-sk.P0)/sk.HS; u=q@sk.AX; w=q@sk.FR; y=P[:,1]/sk.HS; n=len(P); a=np.abs(y); eye=np.linalg.norm(np.c_[u-.235,a-.150,w-.055]/[.030,.05,.026],axis=1)<1; m=P-hp(.590,0,-.030); nose=(m[:,0]>.045)&(m[:,2]>-.16); nose|=(m[:,0]>.0)&(np.abs(m[:,2])<.085); lip=(m[:,0]>-.03)&(np.abs(m[:,2]+.05)<.035); plate=(u<.17-.5*a)&(w>.07); jaw=w<-.13; D=sk.AX*.85+np.outer(np.sign(y),sk.LAT)*(.55*np.clip(a/.15,0,1))[:,None]-sk.FR*(.35*(a/.15))[:,None]+R3(n,.13); L=np.where(jaw,.17+.14*st(.62,.2,u),.045+.035*st(.45,.0,u))*rg.uniform(.7,1.25,n); L=np.where(u>.46,L*.55,L); L=np.where(np.hypot(u-.235,w-.05)<.085,L*.5,L); return dict(on=~eye&~nose&~lip&~plate,L=L,D=D,w=np.clip(L*.20,.010,.032),col=np.where(jaw,8+rg.integers(0,5,n),np.where(rg.random(n)<.45,14,9+rg.integers(0,4,n))),lift=np.where(jaw,.3,.16),grav=np.where(jaw,.4,.05),off=np.where(jaw,.03,.006),curl=np.where(jaw,.005,.0008),wave=.12)
    patch('face',H,hd,17000,beardy,'headjaw',K=7,coll=H,prongs=2)
    for k in 'FH':
        def shank(P,N):
            z=P[:,2]; n=len(P); D=np.c_[-.25+0*z,0*z,-1+0*z]+N*.12+R3(n,.13); L=np.interp(z,[.10,.2,.45,.75,1.],[.10,.14,.20,.27,.28])*rg.uniform(.75,1.2,n); light=st(.60,.12,z+rg.normal(0,.05,n)); col=np.clip(np.round(11.5-4.3*light+rg.normal(0,1.2,n)),7,13).astype(int); col=np.where((z<.34)&(rg.random(n)<.75),15,col); ok=(z>.115)&(z<1.15); return dict(on=ok,L=L,D=D,w=np.interp(z,[.1,.5,1],[.026,.038,.048]),col=col,lift=.35,grav=.32,off=np.interp(z,[.1,.3,.8],[.032,.048,.055]),curl=.004,wave=.15)
        patch('leg'+k,L[k],lg[k],6500,shank,'leg'+k+'L',K=9,mir=True,prongs=3,coll=L[k])
    n=260; a=rg.random(n); Pp=e0+(e1-e0)*a[:,None]+rg.normal(0,.012,(n,3)); Nn=nrm(rg.normal(0,1,(n,3))+[0,0,.6]); D=nrm(np.tile(e1-e0,(n,1))+[0,0,-.06]+rg.normal(0,.05,(n,3))); far=Vol((5,5,5),(5.1,5.1,5.1),.05); g=wo.grow(far,Pp,Nn,D,.09*rg.uniform(.7,1.3,n),7,rg,lift=.25,grav=.18,off=.0); d=dict(n='ear',G=g,N=Nn,w=np.full(n,.020),col=8+rg.integers(0,5,n),b='earL',prongs=2); G+=[d,dict(d,G=g*[1,-1,1],N=Nn*[1,-1,1],b='earR')]
    n=700; Pp=np.c_[-1.19+rg.normal(0,.03,n),rg.normal(0,.07,n),rg.uniform(.80,1.24,n)]; Nn=np.tile([-1.,0,0],(n,1)); g=wo.grow(far,Pp,Nn,np.c_[-.12+0*Pp[:,0],rg.normal(0,.12,n),-np.ones(n)],rg.uniform(.28,.42,n),12,rg,lift=.25,grav=.3,off=0,curl=.008,wave=.2); G.append(dict(n='tail',G=g,N=Nn,w=rg.uniform(.035,.055,n),col=8+rg.integers(0,5,n),b='tail1',prongs=3))
    for (e,nn),q in zip(fr,(3000,1700)):     # wool fringe under both roofs
        n=int(q*density); i=rg.integers(0,len(e),n); g=wo.grow(far,e[i]+[0,0,.012]+rg.normal(0,.004,(n,3)),nn[i],-np.array([0,0,1.])+nn[i]*.10+rg.normal(0,.14,(n,3)),rg.uniform(.085,.125,n),9,rg,lift=.30,grav=.3,off=0,curl=.012,wave=.085,phase=e[i][:,0]*40+e[i][:,1]*31); G.append(dict(n='fringe',G=g,N=nn[i],w=rg.uniform(.026,.042,n),col=rg.integers(0,4,n),b='sattel',prongs=2))
    log('guides',sum(len(g['G']) for g in G),{g['n']:len(g['G']) for g in G},round(time.time()-t0,1)); return dict(parts=parts,wool=G,U=U,T=T,H=H,L=L,seat=np.array([CX,0,FLOOR_]),pen=PEN)
if __name__=='__main__':
    import look; O=build(float(sys.argv[1])); pickle.dump(O,open('/root/w/tent.pkl','wb'),4)
