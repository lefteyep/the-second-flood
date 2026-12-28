"""Bronzehorn riders: seated lower body, coat over the thighs, cape that lies on the ox, lance with pennant, reins.
Figure px as in the standing people (hips at 450). The seat point of the saddle is (0,0,ZS)."""
from tracht import *
import haeuptling as HP
ZS=404.
class Tier:
    """top surface of the ox under the rider, in rider px"""
    def __init__(s,sattel,skal,sc):
        P=np.load('ox_ruhe.npz')['P'].astype(float); q0=A(-.13,0,1.685); q=((P-q0)*skal)/(K*sc)+A(0,0,ZS); s.q=q; s.off=sattel; c=5.; s.c=c; s.lo=A(-560,-330); n=(int(860/c),int(660/c)); H=np.full(n,-999.); i=np.floor((q[:,:2]-s.lo)/c).astype(int); k=((i>=0)&(i<A(*n)))[:].all(1)&(q[:,2]<ZS+40)&(q[:,0]<150)
        np.maximum.at(H,(i[k,0],i[k,1]),q[k,2]); from scipy.ndimage import grey_closing,median_filter
        H=grey_closing(H,(7,7)); H=median_filter(H,5); H[H<-900]=150; s.H=gaussian_filter(H,1.6)
    def z(s,P): return map_coordinates(s.H,[(P[...,0]-s.lo[0])/s.c-.5,(P[...,1]-s.lo[1])/s.c-.5],order=1,mode='nearest')
    def auflegen(s,P,off=7.,k=10.):
        """push a cloth grid up onto the back (soft maximum)"""
        h=s.z(P)+off; d=P[...,2]-h; m=np.where(d>k,d,np.where(d<-k,0,(d+k)**2/(4*k))); Q=P.copy(); Q[...,2]=h+m; return Q
    def seiten(s,P,off=9.,cx=-200.):
        """push the hanging part of a cloth outwards until it clears the flanks and the rump"""
        q=s.q; q=q[(q[:,0]<130)&(q[:,2]>-120)&(q[:,2]<330)]; a=np.arctan2(q[:,1],-(q[:,0]-cx)); r=np.hypot(q[:,0]-cx,q[:,1]); na,nz=73,31; i=np.clip(((a+np.pi)/(2*np.pi)*(na-1)).round().astype(int),0,na-1); j=np.clip(((q[:,2]+120)/15).astype(int),0,nz-1); R=np.zeros((na,nz)); np.maximum.at(R,(i,j),r)
        from scipy.ndimage import grey_closing,maximum_filter
        R=grey_closing(R,(9,7)); R=gaussian_filter(maximum_filter(R,(3,3)),(1.2,1.2)); p=P-A(cx,0,0); pa=np.arctan2(p[...,1],-p[...,0]); pr=np.hypot(p[...,0],p[...,1]); h=map_coordinates(R,[(pa+np.pi)/(2*np.pi)*(na-1),(P[...,2]+120)/15-.5],order=1,mode='nearest')+off; d=pr-h; k=8.; g=h+np.where(d>k,d,np.where(d<-k,0,(d+k)**2/(4*k))); Q=P.copy(); f=g/np.maximum(pr,1); Q[...,0]=cx+p[...,0]*f; Q[...,1]=p[...,1]*f; return Q
def bein_sitz(s,n,H,Kn,An,r=(50,44,40),turn=24,col='#33261f',top=150,sc=.93,sh=.9,cuff=None,boot=LEA,tilt=.85):
    """trousers along hip, knee, ankle; boot set on the lower leg. returns parts and the joint places"""
    m=lambda q:A(q[0],s*q[1],q[2]); h,k,a=m(H),m(Kn),m(An); out=[]; lo=np.minimum(np.minimum(h,k),a)-A(75,75,40); hi=np.maximum(np.maximum(h,k),a)+A(75,75,75); g=S3(lo,hi,V); g.limb([(h,r[0]+8,r[0]+6),(lerp(h,k,.55),r[0],r[0]),(k,r[1],r[1]),(lerp(k,a,.45),r[2]*.93,r[2]*.90),(a,r[2]*.8,r[2]*.8)],14)
    T=nrm(k-h); U=nrm(a-k)
    def f(P):
        t=((P-h)@T)/np.linalg.norm(k-h); u=((P-k)@U); return 4.4*(np.abs(np.sin(((P-k)@nrm(T-U))*.085+1.6*noise(P,.02,7)+s))**.6-.55)*np.exp(-(np.linalg.norm(P-k,axis=1)/85)**2)+3.2*np.sin((P@nrm(np.cross(T,A(0,0,1))))*.10+2.4*noise(P,.018,9))*S_(0,.6,t)*.5+leather(P,13,.7)+.35*noise(P,.5,3)
    g.band(f,14); g.cut(lambda P:((P-a)@U)+(top-54*sc)-26); p=g.mesh('hose','shin'+n,hexc(col),1,1,rough=.85); p.mott(.4,7); out.append(p)
    b=stiefel(s,n,A(-2,0,54*sc),(6,0),turn,top,boot,sc,True,sh); ax=-U; ax=nrm(lerp(A(0,0,1.),ax,tilt)); w=np.cross(A(0,0,1.),ax); sn=np.linalg.norm(w); w=w/max(sn,1e-6); an=np.arcsin(min(sn,1)); Kx=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); R=np.eye(3)+np.sin(an)*Kx+(1-np.cos(an))*Kx@Kx; b=zurechnen(b,(-2,0,54*sc),a,R); out+=b
    if cuff:
        L_,rr=cuff; c0=a+ax*(top-54*sc); M=axis(ax); t=np.linspace(0,2*np.pi,90); N=M[:,1][None]*np.cos(t)[:,None]+M[:,2][None]*np.sin(t)[:,None]; out+=fringe(c0+N*rr,N,np.tile(-ax,(90,1)),L_,4.2,'shin'+n,'furB',50+s,4,.55,.42,col=CREAM)
    return out,(h,k,a)
def schossteil(s,n,H,Kn,r,t1,off,name,col,team,sd,fur=0,sector=2.35,pat=None,knit_=True,flare=1.,trim=None):
    """a coat panel that lies over the thigh"""
    m=lambda q:A(q[0],s*q[1],q[2]); h,k=m(H),m(Kn); T=nrm(k-h); L=np.linalg.norm(k-h); up=nrm(A(.15,s*.45,1.)); n1=int(sector*2*(r+off)/V); n2=int(L*(t1+.18)/V); a=np.linspace(-sector,sector,n1)[:,None]; t=np.linspace(-.18,t1,n2)[None]; X=nrm(up-T*(T@up)); Y=np.cross(T,X); rr=(r+off)*(1+flare*.10*np.clip(t,0,1)); tt=t+0*a; c=h+T*(tt*L)[...,None]; rg=(rr+0*a)*(1+.10*np.cos(a*2)); P=c+X*(np.cos(a)*rg)[...,None]+Y*(np.sin(a)*rg*1.05)[...,None]; P[...,2]-=np.clip(np.abs(a)-1.35,0,9)*16; N=gnormals(P); N=N*np.sign((N*(P-c)).sum()); LL=(t+.18)*L+0*a; w=S_(.0,.9,tt)
    d=2.5*w*np.sin(a*6+2.2*noise(P,.018,sd))+3*noise(P,.03,sd+1)*w+.4*noise(P,.3,sd+2); cr=np.zeros(P.shape[:2])
    if pat: cr=gaussian_filter(pat(a*(r+off),LL.max()-LL,P).astype(float),1.4/V)
    kk=knit(P,a*(r+off)+0*t,LL) if knit_ else leather(P,sd,1.); e=np.minimum(LL.max()-LL,(sector-np.abs(a))*(r+off)); tr=(S_(7,5.5,e)*S_(2.,3.5,e+3)) if trim is not None else 0*e
    cc=lerp(np.asarray(col)*(1+.3*noise(P,.12,8)+.4*kk*(1 if knit_ else .4))[...,None],CREAM*(1+.2*kk)[...,None],cr[...,None]); cc=cc if trim is None else lerp(cc,np.asarray(trim)+0*cc,(tr*.85)[...,None]); p=cloth(P,N,4.5,d+kk*(1 if knit_ else .8)+1.6*cr+1.2*tr,cc,team*(1-cr),'thigh'+n,name,.92 if knit_ else .7); Q=P+N*d[...,None]; out=[p]
    if fur: out+=saum(Q,N,fur,4.6,'thigh'+n,'trimR',sd+5,4,.5,.42); [out.extend(fringe(Q[j,int(n2*.35):],N[j,int(n2*.35):],np.tile(Y*s_*1.+A(0,0,-.3),(n2-int(n2*.35),1)),13,3.,'thigh'+n,'trimR',sd+7+j,2,.5,.35,col=CREAM)) for j,s_ in((0,-1),(-1,1))]
    return out
def umhang(R,tier,hem,pat,open_=1.36,L0=60.,sd=31,fur=46,bone='chest',nfold=9,off=8.,amp=13.,tief=None):
    """cape from the shoulders onto the back of the ox"""
    ph,L,H_=grid(R,None,hem,int((1700 if tief else 1200)/V),int((980 if tief else 620)/V),L0,(lambda q:0*q+open_)); P0=R.at(ph,L); N0=nor(P0,(R.x0,0)); fo=folds(P0,ph,L,nfold,sd)*(1.+amp*S_(90,420,L))+folds(P0,ph,L,nfold*2.1,sd+3)*(.2+2.6*S_(90,420,L)); P1=P0+N0*fo[...,None]; P=tier.auflegen(P1,off); w=((1-S_(tief[1],tief[0],P1[...,2]))*S_(260,420,L))[...,None] if tief else 0.; P=lerp(P,tier.seiten(P1),w) if tief else P; P=np.stack([gaussian_filter(P[...,i],2.2/V,mode='nearest') for i in range(3)],-1); N=nor(P,(R.x0,0)); cr=pat(P,ph,L,H_).astype(float); c=gaussian_filter(cr,1.6/V); kk=knit(P,ph*150,L); d=kk+.4*noise(P,.3,sd+2)+1.7*c; col=lerp(CLOTH*(1+.3*noise(P,.12,8)+.45*kk)[...,None],CREAM*.74*(1+.15*noise(P*[1,1,2],.4,4)+.25*kk)[...,None],c[...,None]); p=cloth(P,N,5.,d,col,1-c,bone,'lang'); Q=P+N*d[...,None]; out=[p]+saum(Q,N,fur,5.4,bone,'trimL',sd+2,5,.5,.45)
    for j,s in((0,1),(-1,-1)): m=int(Q.shape[1]*.25); C=Q[j,m:]; dn=nrm(Q[j,m:]-Q[j+(6 if j==0 else -6),m:])+A(0,0,-.35); out+=fringe(C,N[j,m:],dn,15,3.2,bone,'trimL',sd+9+s,2,.5,.35,col=CREAM)
    return out
def lanze(g,ln=(-250,560),blade=92,r=7.2,wrap=(),b='itemR',amber=False,metal=BRZ*.85,bw=15.):
    """lance along +X through the grip point g"""
    x0,x1=ln; n=int((x1-x0)/1.1); x=np.linspace(x0,x1,n); C=np.stack([x,0*x,0*x],-1); sh=tube(C*K,r*K,n=n,m=30,raw=True,disp=lambda t,a:K*(.5*np.sin(a*5+t*40)+.6*np.sin(t*90+2*np.sin(a))),col=hexc('#5a3a26'),rough=.72,bone=b,name='schaft'); sh.col=sh.col*(1+.45*noise(px(sh)*[.3,1,1],.4,3))[:,None]; out=[sh]
    s=S3((x1-14,-14,-bw-8),(x1+blade+8,14,bw+8),V*.45); X,Y,Z=np.meshgrid(*s.ax,indexing='ij'); w=np.interp(X,[x1-6,x1+4,x1+blade*.22,x1+blade*.6,x1+blade],[5,6,bw,bw*.62,.4]); th=np.interp(X,[x1-6,x1+blade*.3,x1+blade],[6,6.5,.6]); s.d=(((np.abs(Z)/w)+(np.abs(Y)/th))-1)*np.minimum(th,w)*.8; s.d=np.maximum(s.d,x1-6-X).astype(F); s.band(lambda P:hammer(P,3,.35)); m=s.mesh('klinge',b,metal,1,1,rough=.36,metal=.95); patina(m,5,.7); out.append(m)
    out.append(patina(rohr([(A(x1-34,0,0),r+2),(A(x1-6,0,0),r+3.4),(A(x1+6,0,0),r-.5)],b,'zwinge',lambda t,a,L:1.6*((t<.12)|(np.abs(t-.75)<.06))+0*a,m=60,up=(0,0,1)),4)); out.append(patina(rohr([(A(x0-4,0,0),r-1),(A(x0+30,0,0),r+2)],b,'zwinge',lambda t,a,L:1.4*(t>.86)+0*a,m=60,up=(0,0,1)),6))
    for xa,xb,c,tm in wrap: k=int((xb-xa)/4.4); t=np.linspace(0,1,k*22); h=np.stack([lerp(xa,xb,t),(r+1.6)*np.cos(t*k*6.283),(r+1.6)*np.sin(t*k*6.283)],-1); out.append(wire(h,2.2,b,'kordel',c,len(t),7,.9,0.,tm))
    return zurechnen(out,(0,0,0),g,np.eye(3))
def wimpel(g,x,h,l,cell=9.,sd=3,tails=4,cut=.42,zig=(3,0)):
    """torn pennant: hangs on the lance from x-h to x and flies backwards (+Z in the grip frame)"""
    out=[]; r=7.; wob=lambda z,xx:np.stack([-.20*z*(z/l)**.6-10*np.sin(z*.018+.6)*(z/l),16*np.sin(z*.030+.4+xx*.01)*(.25+z/l)+5*np.sin(z*.07)*(z/l)],-1)
    def surf(u,w): z=u; X=x-h*w; o=wob(z,X); return np.stack([X+o[...,0],o[...,1],r+z],-1)
    def bahn(lz,lw,wmap,nm,sd):
        n1,n2=int((lz[1]-lz[0])/V),max(8,int(h*(lw[1]-lw[0])/V)); u=np.linspace(lz[0],lz[1],n1)[:,None]; v=np.linspace(0,1,n2)[None]; w=wmap(u,v); P=surf(u+0*v,w); N=gnormals(P); kk=knit(P,u+0*v,w*h); st=stair(u+0*v,(w-.5)*h,cell,lambda c:np.abs(((c)%(zig[0]*2))-zig[0])*1.-zig[0]/2)&(u<l*cut*1.05)&(u>6); c=gaussian_filter(st.astype(float),1.2/V); e=np.minimum(np.minimum(v,1-v)*h*(lw[1]-lw[0]),99); out.append(cloth(P,N,2.4,.7*kk+1.*c+.8*noise(P,.12,sd),lerp(CLOTH*(1+.4*kk+.35*noise(P,.12,8))[...,None],CREAM*(1+.2*kk)[...,None],c[...,None]),1-c,'flag',nm))
    k=l*cut; bahn((0,k),(0,1),lambda u,v:.5+(v-.5)*(1-.12*u/k),'fahne',sd); rg=np.random.default_rng(sd); W=np.linspace(0,1,tails+1)
    for i in range(tails):
        a,b=W[i],W[i+1]; m=(a+b)/2; L=l*rg.uniform(.72,1.); sp=(m-.5)*rg.uniform(.5,1.)
        bahn((k*.94,L),(a,b),lambda u,v,a=a,b=b,m=m,L=L,sp=sp,q=rg.uniform(0,6): .5+((m-.5)*.88+(v-.5)*(b-a)*.93*np.clip(1-((u-k*.94)/(L-k*.94)),0,1)**.75+sp*((u-k)/(l-k)).clip(0)+.10*np.sin(u*.05+q)*((u-k)/(l-k)).clip(0)),'fahne',sd+i)
        z=np.linspace(k,L-4,24); 
    return zurechnen(out,(0,0,0),g,np.eye(3))
def zuegel(hand,ziel,col='#5b3d28',r=3.6,sag=26):
    out=[]
    for s in(1,-1):
        z=A(ziel[0],s*ziel[1],ziel[2]); t=np.linspace(0,1,9)[:,None]; C=lerp(hand+A(0,s*3,0),z,t)-A(0,0,1)*sag*4*t*(1-t)+A(0,s*1.,0)*22*4*t*(1-t); out+=cord(C,r,'zuegel','zuegel',hexc(col),ply=3)
    return out

def zuegel_fell(hand,r=6.2,skal=1.,sc=1.,col='#6b4a30'):
    """two twisted reins that lie on the wool: from the left hand over the hump to the harness on both sides"""
    from scipy.ndimage import grey_closing
    q=(np.load('ox_ruhe.npz')['P'].astype(float)-A(-.13,0,1.685))*skal/(K*sc)+A(0,0,ZS); c=8.; lo=A(-20,-300); n=(65,75); H=np.full(n,-999.); i=np.floor((q[:,:2]-lo)/c).astype(int); k=((i>=0)&(i<A(*n))).all(1); np.maximum.at(H,(i[k,0],i[k,1]),q[k,2]); H=grey_closing(H,(5,5)); H[H<-900]=120; H=gaussian_filter(H,1.); out=[]
    z_=lambda P:map_coordinates(H,[(P[:,0]-lo[0])/c-.5,(P[:,1]-lo[1])/c-.5],order=1,mode='nearest')
    for s in(1,-1):
        f=skal/sc; t=np.linspace(0,1,70); X=lerp(hand[0],325*f,t**1.05); Y=lerp(hand[1]+s*3,s*207*f,t**(.8 if s>0 else .62)) ; P=np.stack([X,Y,0*X],-1); z=z_(P)+15; z=gaussian_filter(np.maximum(z,-1e3),1.5); P[:,2]=lerp(hand[2],z,S_(0,.16,t)); out+=cord(P[::3],r,'zuegel','zuegel',hexc(col),ply=3)
    return out
