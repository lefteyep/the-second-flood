"""Bronzehorn hero Batur after bilder/v6/dritte-helden/ergebnis/bronzehorn-batur-modellblatt-b.png and KORREKTUREN-3D.md.
The sheet is first enlarged by 1.15 and its legs stretched (batur-blatt.png, rows below 608 by 14 %), so 1 px of batur-blatt.png = K m.
zs(y): row of the painted sheet -> height; yf(x): column of its front view -> his left/right; xs(x): column of its side view -> forward"""
from tracht import *
import sys, tracht as TR, bk as BK
CREAM=TR.CREAM=hexc('#dfb58a')
def knit(P,arc,L,w=10.4,h=8.8):
    """thick hand knitting: clear columns of slanted V stitches"""
    a=arc+1.1*noise(P,.10,1); l=L+1.1*noise(P,.10,2); u=(a/w)%1; v=(l/h-np.abs(u-.5)*2.2)%1; hb=(u*2)%1
    return 1.35*(1.9*np.clip(np.sin(np.pi*v),0,1)**.6+.25*np.sin(v*18))*np.clip(np.sin(np.pi*hb),0,1)**.5-.9
TR.knit=knit
S=1.15; ROW=1073;TOPR=10;WF=480;WS=400;H_BLATT=1068;CX=(261,628,1064,1440);SHEET='batur-blatt.png';CACHE=__import__('os').environ.get('BCACHE','kcache_b')
zs=lambda y:S*(893-y+40) if y<608 else S*1.14*(893-y)
yf=lambda x:(x-227)*S
xs=lambda x:(565-x)*S
_b=np.load('batur_box.npy'); _q=np.load('batur_fit.npz'); _L=np.load('batur_lm.npy'); _e=_L[[33,133,263,362],:2].mean(0); _k=(_b[2]-_b[0])/1000.
SC=float(_q['f'])/(_q['pose'][5]*10-5)*_k*S*.94; EY=0.; EZ=zs(_b[1]+_e[1]*_k)-5; EX=70.
GREY=hexc('#c3ab9d'); SKN=hexc('#a95f46'); LE=hexc('#3f2c22'); LEH=hexc('#6b4a32'); HOLZ=hexc('#4b3626'); SEIL=hexc('#b08d62'); BRO=hexc('#87603a'); WOL=hexc('#c29b78')
MAN=Robe([(40,694),(62,682),(86,654),(97,615),(97,570)],[(40,718),(81,704),(114,672),(130,634),(137,590),(137,550)],[(6,752),(52,744),(84,700),(90,645),(90,600),(90,550)],-10,.92)
TOP=Robe([(98,570),(100,530),(98,500),(98,460)],[(106,570),(105,530),(106,500),(112,460)],[(84,570),(84,530),(86,500),(90,460)],2,.88)
SK=Robe([(90,535),(98,490),(112,400),(124,300),(136,150)],[(98,535),(108,490),(136,400),(158,300),(182,180),(186,140)],[(80,535),(88,490),(108,400),(124,300),(140,150)],2,.90)
UN=Robe([(84,520),(92,450),(104,330),(112,180)],[(90,520),(100,450),(124,330),(142,180)],[(70,520),(80,450),(96,330),(106,180)],2,.9)
WR=A(38,156,452)
POSE=False
def arm_pts(s):
    if POSE and s<0: return [(A(-14,-82,672),44,42),(A(2,-136,632),45,43),(A(14,-184,592),40,38),(A(62,-184,626),38,36),(A(108,-166,656),25,23)]
    return [(A(-16,s*82,672),44,42),(A(-24,s*114,614),45,43),(A(-26,s*140,556),40,38),(A(2,s*152,508),38,36),(A(38,s*156,452),25,23)]
def gruen(p,s=0,g=1.):
    """old dull bronze: brown, green in the hollows, bright only on worn edges"""
    q=px(p); c=np.clip(p.curv(3)*5,-1,1); n=noise(q,.05,s)+.6*noise(q,.16,s+1); f=np.clip(noise(q,.55,s+4)*1.6-.35,0,1)
    k=np.clip(.55-.35*n-1.2*c,0,1); col=lerp(p.col,hexc('#3d3222'),(.55*k)[:,None]); gr=np.clip((.25+.9*noise(q,.035,s+2)-1.*c+.4*f),0,1)*.34*g; col=lerp(col,hexc('#49604a')*(1+.3*n)[:,None],gr[:,None]); e=np.clip(c*1.5-.25,0,1); p.col=lerp(col,hexc('#b8935c'),(.75*e)[:,None]); p.rough=np.clip(.62+.2*k+.2*gr-.14*e,.46,.88); p.metal=np.clip(.62-.4*gr,0,1); return p
def leder(P,sd=0,col=LE,a=.35): return np.asarray(col)*(1+a*noise(P,.07,sd)+.18*noise(P,.4,sd+1))[...,None]
def riemen(C,N,w,bone,sd=0,name='riemen',off=3.,rn=0,col=LE,wn=None,th=4.):
    """leather strap along C with normals N, half width w: raised rubbed rims, optional rivets every rn px"""
    C=np.asarray(C,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=int(s[-1]/(V*1.1))+8; q=np.linspace(0,s[-1],n); I=lambda a:np.stack([np.interp(q,s,a[:,i]) for i in range(3)],-1); C=I(C); N=np.broadcast_to(np.asarray(N,float),(len(s),3)) ; N=nrm(I(N)); T=nrm(np.gradient(C,axis=0)); W=nrm(np.cross(T,N)); N=nrm(np.cross(W,T)); v=np.linspace(-1,1,int(2*w/(V*.8))+7)[None]
    G_=C[:,None]+W[:,None]*(v*w)[...,None]; NN=np.broadcast_to(N[:,None],G_.shape); e=(1-np.abs(v))*w; rim=S_(4.2,3.,e); d=off+1.2*rim-.8*np.exp(-((e-5.2)/.8)**2)+.8*leather(G_,sd,.9)-2.2*np.abs(v)**4+0*G_[...,0]; cc=lerp(leder(G_,sd+3,col),LEH+0*G_,(.55*rim*(.6+.6*noise(G_,.12,sd+5)).clip(0,1.4)+0*G_[...,0])[...,None]); o=[cloth(G_,NN,th,d,cc,0,bone,name,.62)]
    if rn:
        for k in np.arange(rn*.6,s[-1]-4,rn): i=int(k/s[-1]*(n-1)); o.append(rivet(C[i]+N[i]*(off+1.4),N[i],2.7,bone))
    return o
def schnalle(c,n,t,a,b,bone,r=2.6):
    """bronze frame buckle: c centre, n out, t along the strap, half sizes a (along) b (across)"""
    c,n,t=A(*c),nrm(A(*n)),nrm(A(*t)); w=np.cross(n,t); q=[c+t*x*a+w*y*b for x,y in((1,1),(1,-1),(-1,-1),(-1,1))]; P=[]
    for i in range(4): P+=[lerp(q[i],q[(i+1)%4],u) for u in(.12,.3,.5,.7,.88)]
    o=wire(np.array(P)+n*2,r,bone,'schnalle',BRO,80,10,.42,.95,closed=True,up=tuple(n)); o2=wire([c-t*a+n*3,c+n*5,c+t*(a+2)+n*3.4],r*.7,bone,'schnalle',BRO,20,8,.42,.95,up=tuple(n)); return [gruen(o,3,.5),gruen(o2,4,.5)]
def zick(u,z,z0,per,amp,h=11.):
    """thick knitted zigzag line, edges jump from stitch to stitch"""
    uq=(np.floor(u/10.4)+.5)*10.4; z=z-9.6*(np.abs((u/10.4)%1-.5)-.25); f=np.abs(((uq/per)%1)-.5)*2; return np.abs(z-(z0+amp*(f-.5)))<h
def pfahl(b='itemR',ring=True,sd=0,L=340.,w=16.):
    """stake along -Z: head at the origin, tip at -L; forged square bar, flat beaten head bent to one side"""
    def fn(t,a,LL):
        r=np.interp(t,[0,.16,.55,1],[1.,1.,.68,.03])*w; m=np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a))); sq=r*(1/np.maximum(m,.74)-1)*.96; P=np.stack([np.cos(a)*r,np.sin(a)*r,t*LL+sd*77],-1); cr=np.exp(-((np.abs(a+.3*noise(P*[0,0,1.],.05,sd)))/.05)**2); return sq+(1.1*hammer(P*[1,1,.6],sd,1.)-1.2*np.clip(np.abs(noise(P,.045,sd+9))*-8+.7,0,1))*np.clip(1.15-t,0.1,1)
    TA=[]; z=np.linspace(-14,-L,26); q=lambda z:np.interp((-14-z)/(L-14),[0,.16,.55,1],[1.,1.,.68,.03])*w
    bar=rohr([(A(1.8*np.sin(-zz*.012+sd),1.2*np.sin(-zz*.017+sd*2),zz),q(zz)) for zz in z],b,'pfahl',fn,BRO,.9,.5,m=96,n=int(L/(V*1.0)),cf=lambda t,a,c:(TA.append((t,a)),BRO+0*c)[1])
    g=S3((-50,-36,-34),(60,36,26),V*.6); R=rot('y',7)@rot('x',4*(-1)**sd); g.bx((9,0,1),(33,20,11.5),3,R,6.); g.bx((-24,0,-2),(15,17.5,12.5),7,rot('y',-13),5.); g.bx((38,0,-4),(11,18.5,8.5),7,rot('y',24),4.); g.bx((-22,0,-6),(10,14.5,9.5),6,rot('y',-16),4.); g.bx((0,0,-14),(15,14,9),8,None,4); X=np.random.default_rng(sd+5)
    for i in range(6): n=nrm(X.normal(size=3)*[1,1,.8]); o=n@(A(7,0,0)+n*[44,20,13.5]); g.cut(lambda P,n=n,o=o:P@n-o*1.04)
    g.band(lambda P:.5*hammer(P,sd+2,1.)+.35*noise(P,.08,sd)); h=g.mesh('pfahlkopf',b,BRO,1,1,rough=.5,metal=.9); out=[alt(bar,sd),alt(h,sd+3)]; t_,a_=[np.resize(x.ravel(),len(bar.v)) for x in TA[0]]; r_=np.interp(t_,[0,.16,.55,1],[1.,1.,.68,.03])*w
    if len(t_)==len(bar.v):
        b_=np.abs((a_-np.pi/4+np.pi/4)%(np.pi/2)-np.pi/4); q_=px(bar); k=np.exp(-(b_*r_*1.25/1.9)**2)*np.clip(.80+.9*noise(q_,.05,sd+51),.15,1); k=np.maximum(k,.9*S_(.94,.99,t_)); bar.col=lerp(bar.col*.66,hexc('#efd09a')+0*bar.col,k[:,None]); bar.rough=lerp(bar.rough,.32+0*bar.rough,k); bar.metal=lerp(bar.metal,.5+0*bar.metal,k)
    else: print('!! bevel mask',len(t_),len(bar.v))
    if ring:
        t=np.linspace(0,2*np.pi,40); out+=cord(np.stack([17+15*np.sin(t*.999),2*np.sin(t),-31+15*np.cos(t)],-1),3.3,b,'kordel',SEIL,ply=3); out+=cord(np.stack([(w+2.5)*np.cos(t*1.99),(w+2.5)*np.sin(t*1.99),-26-t*.9],-1),2.4,b,'kordel',SEIL,ply=2)
    return out
def alt(p,s=0):
    """the stakes: older and duller than the rest, grey-brown with green crust, light only along the ridges"""
    q=px(p); c=np.clip(p.curv(3)*5,-1,1); p.metal=np.clip(np.asarray(p.metal)*np.ones(len(q)),0,.55); p.rough=np.clip(p.rough*np.ones(len(q))+.1,.5,.85); g=np.clip(.30+1.2*noise(q,.03,s+31),0,1); e=np.clip(c*1.6-.25,0,1)*np.clip(.55+1.1*noise(q,.07,s+37),.1,1); base=lerp(hexc('#7a6040')+0*p.col,hexc('#566049')+0*p.col,g[:,None]*.75)*(1+.35*noise(q,.12,s+32)+.2*noise(q,.5,s+33))[:,None]; rs=np.clip(noise(q,.16,s+35)*3-1.1,0,1); base=lerp(base,hexc('#6e4a2b')+0*base,(.6*rs)[:,None]); k=np.clip((e-.18)*2.2,0,1); p.col=lerp(base,hexc('#e2bd82')+0*base,(.95*k)[:,None]); p.rough=lerp(p.rough,.36+0*p.rough,k); p.metal=lerp(p.metal,.9+0*p.metal,k); return p
def setz(P,O,Rm): 
    for p in P: p.v=((p.v/K)@np.asarray(Rm).T+A(*O))*K
    return P
def dreh(d,x):
    """rotation that lays -Z of a stake along d and its X (flat side) near x"""
    z=-nrm(A(*d)); x=A(*x)-z*(z@A(*x)); x=nrm(x); return np.stack([x,np.cross(z,x),z],1)
# ---------------- body
def zottel(Q,NQ,n,bone,name,col,sd=6,ln=42.,k=15,rb=9.,r=1.25,inner=None,flach=1.):
    """shaggy fleece in pointed tufts, as painted: k strands start side by side and run together to one tip; dark roots, pale tips"""
    from tracht import bil,sweepn
    rg=np.random.default_rng(sd); n=int(n*FQ); b=rg.uniform(0,1,n); a=rg.uniform(0,.97,n)**.9; o=np.argsort(a); b,a=b[o],a[o]; X=bil(Q,b,a); N=nrm(bil(NQ,b,a)); D=nrm(bil(Q,b,np.minimum(a+.05,1))-bil(Q,b,np.maximum(a-.05,0))); D=nrm(D+A(0,0,-.35)); D=nrm(D-N*(D*N).sum(-1,keepdims=True)); S=np.cross(N,D)
    w=noise(X,.022,sd+1)*1.1+rg.normal(0,.16,n); D2=nrm(D+S*w[:,None]*.75); L=ln*rg.uniform(.75,1.2,n); hook=(w*.6+rg.normal(0,.35,n))
    m=n*k; ii=np.repeat(np.arange(n),k); ab=rg.uniform(-1,1,m); d0=rg.uniform(-.55,.25,m); p0=X[ii]+S[ii]*(ab*rb)[:,None]+D2[ii]*(d0*rb)[:,None]; lk=L[ii]*(1.05-.30*np.abs(ab)-.1*d0)*rg.uniform(.82,1.08,m); t=np.linspace(0,1,9); zu=(1-t**1.3)                                   # the strands close in on the axis
    ax=t[None]*lk[:,None]; C=X[ii][:,None]+D2[ii][:,None]*(ax+(d0*rb)[:,None])[...,None]+S[ii][:,None]*((ab*rb)[:,None]*(.12+.88*zu)+hook[ii][:,None]*9.*t**2+1.1*np.sin(t*7+ii[:,None]))[...,None]+N[ii][:,None]*(-1.+flach*(5.5+3*np.repeat(rg.uniform(-.6,1,n),k)*1.)[:,None]*np.sin(np.pi*np.minimum(t*.8,1))**.8+1.6*(1-ab**2)[:,None]*np.sin(np.pi*t*.9)-2.0*t**2)[...,None]
    tt=np.repeat(rg.uniform(.84,1.14,n),k); c=np.asarray(col)*tt[:,None]*(1+.10*rg.normal(0,1,m))[:,None]
    return sweepn(C,r*rg.uniform(.75,1.3,m),np.interp(t,[0,.3,.6,.85,1],[.9,1.,.85,.5,.07]),bone,name,c,rg,4,.5,.50,(1.,1.),None,nrm(N[ii]+.35*S[ii]*ab[:,None]))
def kragenfell():
    def hem(ph):
        q=((ph+np.pi)%(2*np.pi))-np.pi; w=.55*np.sin(5*q+.6)+.45*np.sin(9*q+2.1)+.35*np.sin(15*q+4.); return np.interp(np.abs(q),[0,.5,.95,1.35,1.8,2.4,np.pi],[MAN.len(0,612),MAN.len(0,612),MAN.len(1,618),MAN.len(1,651),MAN.len(1,660),MAN.len(2,642),MAN.len(2,636)])+9*w*S_(.25,.8,np.abs(q))
    o,Q,NQ=pelz(MAN,hem,40,0.,'chest',('collar','furC'),n=(21000,20000,15000),l=(34,38,36),r=(1.75,1.35,1.0),lift=(.09,.14,.20),th=10,wav=2.6,curl=.22,down=.34,clump=1.25,sd=6,col=WOL,phm=lambda L:MAN.phi(np.interp(L,[0,60,120,170],[34,44,62,74]),L)); o[0].col=o[0].col*.5; return [o[0],zottel(Q,NQ,3300,'chest','zott',WOL,flach=.75)],Q,NQ
def kragen(): return kragenfell()[0]
def torso(vox):
    g=S3((-115,-140,440),(130,140,790),vox); g.ell((-8,0,660),(80,100,84),1); g.ell((4,0,590),(88,102,84),34); g.ell((6,0,520),(90,102,66),30)
    for s in(1,-1): g.ell((40,s*46,668),(44,54,48),22); g.cap((-14,s*30,722),(-16,s*80,676),32,40,24)
    g.cap((-4,0,700),(16,0,728),44,32,22); return g
def leib():
    g=torso(V); g.cut(lambda P:np.maximum(450-P[:,2],P[:,2]-(700-.25*P[:,0]))); q0=lambda P:np.arctan2(P[:,1],P[:,0]+4)*104; g.band(lambda P:knit(P,q0(P),P[:,2])*1.1+2.2*noise(P,.03,3)); T=g.mesh('aermel','chest',CLOTH,1,1,rough=.92,team=1.); x=px(T); T.col=T.col*(1+.40*knit(x,q0(x),x[:,2])+.25*noise(x,.2,3))[:,None]; out=[T]; s0=torso(2.4)
    h=torso(V); h.cut(lambda P:np.maximum(676-P[:,2],P[:,2]-738)); h.d=h.d+2.; h.band(lambda P:.6*noise(P,.10,3)+.3*noise(P,.4,4)); s_=h.mesh('haut','chest',SKN*.85,1,1,rough=.55); s_.mott(.22,3); out.append(s_)
    # dark leather jerkin: front panel to the sides, folded over at the neck
    y=np.linspace(-1,1,int(230/V))[:,None]; z=np.linspace(0,1,int(200/V))[None]; zz=lerp(538,712,z)+0*y; w=lerp(94,46,z**1.6); yy=y*w
    def fn(P,Y,Z_): e=(1-np.abs(y))*w; return 1.7*S_(6,4.6,e)+leather(P,3,1.1)+1.6*noise(P,.05,5)-1.8*np.exp(-((Y-2)/1.6)**2)*(Z_>620)
    p,Q,N=panzer(s0,yy,zz,7,fn,'chest','tunic',LE,0.,.66,cf=lambda P,c:lerp(leder(P,3,hexc('#38281f')),LEH+0*P,(.5*S_(6,4.6,(1-np.abs(y))*w))[...,None])); out.append(p)
    for s in(1,-1):        # turned lapel
        t=np.linspace(0,1,50); C,Nn=auf(s0,s*lerp(40,10,t**1.2),lerp(716,628,t),10); out+=riemen(C,Nn,7.5,'chest',7+s,'tunic',3.)
    # riveted bronze plates on the belly and chest
    for j,(z0,z1) in enumerate(((588,626),(548,588),(628,662))):
        for i,yc in enumerate((-40,-13.5,13.5,40) if j<2 else (-25,25)):
            a=np.linspace(-1,1,int(26/V)+4)[:,None]; b=np.linspace(0,1,int(42/V)+4)[None]; wq=12.4 if j<2 else 13; Y=yc+a*wq; Z=lerp(z0+1,z1-1,b)+0*a; e=np.minimum((1-np.abs(a))*wq,np.minimum(Z-z0,z1-Z)); p,Q,N=panzer(s0,Y+0*b,Z,11+1.5*((i+j)%2),lambda P,Y_,Z_:2*S_(3.4,2.2,e)+hammer(P,i+j*5,1.)+1.2*noise(P,.09,i+7),'chest','panzer',BRO); out.append(gruen(p,i+j*3,.7))
            for u,v_ in((3,3),(-4,3),(3,-4),(-4,-4)): out.append(gruen(rivet(Q[u,v_]+N[u,v_],N[u,v_],2.3,'chest'),1,.3))
    # crossed straps with rivets and one buckle
    for (a,b,o,sd) in((A(-60,700),A(84,556),17,21),(A(74,690),A(-96,560),21,22)):
        t=np.linspace(-.05,1,80); C,Nn=auf(s0,lerp(a[0],b[0],t),lerp(a[1],b[1],t),o); C=C-Nn*(26*S_(.30,.0,t))[:,None]; out+=riemen(C,Nn,8.,'chest',sd,'riemen',2.,rn=22)
        if sd==21: out+=schnalle(C[26]+Nn[26]*4,Nn[26],C[30]-C[22],10,11.5,'chest')
    # amber drop on a cord at his left
    t=np.linspace(0,1,40)
    for s,y1 in((1,52),(-1,30)): C,Nn=auf(s0,lerp(y1,yf(261),t),lerp(716,zs(371),t),15); out+=cord(C+Nn*4,1.7,'chest','kordel',LEH)
    P,N=auf(s0,[yf(261)],zs(373),25); c=P[0]; out.append(gruen(sleeve(c+A(0,0,-4),(0,0,-1),5,9,'chest',groove=False),2,.3)); out.append(drop(c+A(0,0,-7),36,11.5,'chest')); u=np.linspace(-.3,np.pi+.3,30); out.append(gruen(wire(c+A(0,0,-24)+np.stack([0*u,12.5*np.cos(u),-18*np.sin(u)],-1),1.7,'chest','schnalle',BRO,40,8,.4,.95),2,.3))
    # lining between neck and fur collar, so no dark gap opens when the head turns
    f=S3((-110,-120,650),(90,120,760),V*1.4); f.ell((-10,0,694),(78,96,36),1); f.cut(lambda P:np.maximum(672-P[:,2],P[:,2]-728)); f.band(lambda P:2.*noise(P,.09,8)+1.*noise(P,.3,9)); out.append(f.mesh('futter','chest',WOL*.38,1,1,rough=.95))
    return out
def aermel():
    """short wide knitted sleeves with one cream zigzag and a rolled hem"""
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); C=np.array([p[0][0]+A(0,-s*12,12),lerp(p[0][0],p[1][0],.35),p[1][0],lerp(p[1][0],p[2][0],.80)]); t=np.linspace(0,1,int(185/V)); a_=np.linspace(-np.pi,np.pi,int(390/V)); c=spline(C,len(t)); T=nrm(np.gradient(c,axis=0)); X=nrm(A(1,0,0)-T*(T@A(1,0,0))[:,None]); Y=np.cross(T,X); Y=Y*np.sign(Y[0,1]); r=np.interp(t,[0,.2,.45,.8,1],[42,53,60,63,62]); LL=t[:,None]*np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); LM=LL.max(); fo=np.sin(a_[None]*5+1.2*np.sin(a_[None]*2+s)); G_=c[:,None]+X[:,None]*(np.cos(a_)[None]*r[:,None])[...,None]+Y[:,None]*(np.sin(a_)[None]*r[:,None])[...,None]; N=nrm(G_-c[:,None])
        st=zick(a_[None]*58,-LL+LM+1.2*noise(G_,.3,3),46,46,26,10.5); cc=gaussian_filter(np.broadcast_to(st,G_.shape[:2]).astype(float),1.3/V); kk=knit(G_,a_[None]*58,LL+0*a_[None]); roll=6.5*np.sqrt(np.clip(1-((LM-LL-8)/9)**2,0,1)); d=kk*1.25+1.8*cc+2.6*fo*t[:,None]+2.4*noise(G_,.03,4)+roll*(1+.12*np.sin(a_[None]*46)); d=d-5*S_(5,0,LM-LL)
        q=cloth(G_,N,5.5,d,lerp(CLOTH*(1+.45*kk+.3*noise(G_,.12,8))[...,None],CREAM*(1+.25*kk)[...,None],cc[...,None]),1-cc,'arm'+n,'aermelW'); out.append(q)
    return out
def arm(s,n,p,sd=0,hr=None):
    """bare old forearm and upper arm: heavy muscles, veins, scars; broad old bronze cuff; fist"""
    out=[]; w=p[-1][0]; e0,e1=p[2][0],p[3][0]; al=np.array([q[0] for q in p]); g=S3(al.min(0)-65,al.max(0)+65,V*.9); g.limb(p,10); ax1=nrm(p[2][0]-p[0][0]); ax2=nrm(w-e0); fr=nrm(A(1,0,0)-ax1*(ax1@A(1,0,0))); sd_=nrm(np.cross(ax1,fr))*1.; sd_=sd_*np.sign(sd_[1]*s if abs(sd_[1])>.01 else 1); f2=nrm(fr-ax2*(ax2@fr)); s2=nrm(sd_-ax2*(ax2@sd_)); L1=np.linalg.norm(p[2][0]-p[0][0]); L2=np.linalg.norm(w-e0); u=lambda t,x,y:p[0][0]+ax1*L1*t+fr*x+sd_*y; v=lambda t,x,y:e0+ax2*L2*t+f2*x+s2*y
    g.limb([(u(.38,14,2),24,24),(u(.66,24,3),28,27),(u(.92,14,0),17,17)],8); g.limb([(u(.36,-18,4),22,22),(u(.62,-26,5),25,24),(u(.93,-12,2),15,15)],8); g.limb([(u(.92,2,18),14,14),(v(.22,6,17),19,19),(v(.55,4,12),14,14)],9); g.limb([(u(.95,0,-14),14,14),(v(.25,2,-15),19,19),(v(.6,2,-10),13,13)],9)
    AD=((0,.42,1.02,.35,.10,2.6),(0,.62,1.02,.62,.95,1.9),(0,.70,1.02,-.55,-.15,2.1),(0,.45,.95,1.75,1.25,2.2),(0,.72,1.,1.42,1.9,1.6),(0,.50,1.,-1.7,-1.3,1.9),(1,-.05,.75,.10,.55,2.6),(1,.06,.75,.18,-.55,2.1),(1,-.04,.7,.95,1.35,2.2),(1,.10,.7,1.05,.62,1.6),(1,-.05,.7,1.9,2.25,2.0),(1,-.02,.7,-1.3,-.9,2.0),(1,.14,.7,2.1,1.65,1.5),(1,.0,.7,2.9,2.6,1.7))
    def ve(P):
        o=0*P[...,0]
        for k_,(b_,t0,t1,q0,q1,w_) in enumerate(AD):
            O,ax,L_,X_,Y_=(p[0][0],ax1,L1,fr,sd_) if b_==0 else (e0,ax2,L2,f2,s2); D_=P-O; h_=D_@ax; t_=h_/L_; x_,y_=D_@X_,D_@Y_; rr=np.hypot(x_,y_); f_=np.clip((t_-t0)/(t1-t0),0,1); q_=lerp(q0,q1,f_)+.13*np.sin(h_*.10+k_*2.1+sd)+.035*np.sin(h_*.23+k_*1.3); dq=(np.arctan2(y_,x_)-q_+np.pi)%(2*np.pi)-np.pi; o=np.maximum(o,w_/2.6*np.exp(-(dq*rr/(w_*.95))**2)*S_(-.06,.10,t_-t0)*S_(.06,-.06,t_-t1))
        return o*S_(6,-10,(P-lerp(e1,w,-.10))@ax2)
    sc=lambda P:np.exp(-(noise(P@_Qa,.022,40+sd)/.022)**2)*S_(.22,.5,noise(P,.03,14))
    g.band(lambda P:.7*noise(P,.07,3)+.32*grain(P,3)-.45*np.clip(1-np.abs(noise(P*[1,1,2.2],.16,17+sd))/.10,0,1)+3.*ve(P)-1.2*sc(P),9); hc=lerp(e1,w,.75); g.cut(lambda P:(P-hc)@ax2); a=g.mesh('haut','arm'+n,SKN,1,1,rough=.51); q=px(a); a.col=a.col*(1+.20*noise(q,.05,2)+.20*noise(q,.2,3)-.16*np.clip(1-np.abs(noise(q*[1,1,2.2],.16,17+sd))/.10,0,1))[:,None]; a.col=lerp(a.col,a.col*[1.10,.98,.92],np.clip(noise(q,.03,21)*1.4,0,.8)[:,None]); a.col=lerp(a.col,a.col*[.80,.80,.95],(.85*ve(q))[:,None]); a.col=lerp(a.col,hexc('#c08c72'),(.6*sc(q))[:,None]); out.append(a)
    e=lerp(e1,w,-.10); f=lerp(e1,w,.94)
    def fn(t,a_,L):
        r_=np.interp(t,[0,1],[41,31]); u_=a_*r_; top=S_(.17,.15,t); bot=S_(.86,.88,t); P=np.stack([np.cos(a_)*34,np.sin(a_)*34,t*L+s*99],-1); lip=np.exp(-((t-.03)/.03)**2)+np.exp(-((t-.97)/.03)**2)+.7*np.exp(-((t-.165)/.018)**2)+.7*np.exp(-((t-.865)/.018)**2); sm=key(u_*1.7+300,(.15-t)*L*1.2,.10*L*1.2/7)*(t<.15)*(t>.05)*0; k=np.maximum(key(u_+300,(.84-t)*L,.33*L/7.)*(t>.50)*(t<.85),key(u_*-1+314,(.51-t)*L,.33*L/7.)*(t>.18)*(t<.52)); return 2.4*(top+bot)+2.6*lip+2.7*k+1.*hammer(P,s+sd,1.)+sm
    b=rohr([(e,41),(lerp(e,f,.3),38.5),(lerp(e,f,.7),33.5),(f,31)],'fore'+n,'schiene',fn,BRO,.95,.45,m=300,cf=lambda t,a_,c:relief(fn(t,a_,100.),.8,4.6,BRO),n=int(110/V*.9)+60); out.append(gruen(b,int(5+s),.55)); ax=nrm(f-e); M=axis(ax)
    for tt,rr in((.095,43),(.925,34)):
        for q in np.linspace(0,2*np.pi,15)[:-1]: dr=M[:,1]*np.cos(q)+M[:,2]*np.sin(q); out.append(rivet(lerp(e,f,tt)+dr*rr,dr,2.3,'fore'+n))
    h=faust(A(0,0,0),s,1.12,SKN,n); 
    if hr is not None: h.v=h.v@np.asarray(hr).T
    h.v=h.v+w*K; out.append(h); return out
_Qa=np.linalg.qr(np.random.default_rng(77).normal(size=(3,3)))[0]
def HR(s):
    if POSE and s<0: d=nrm(A(.80,.34,.50)); u=nrm(A(.12,.02,1)-d*(A(.12,.02,1)@d)); return np.stack([u,np.cross(-d,u),-d],1)
    return rot('y',-24)
def armeP():
    global POSE; POSE=True; return arm(-1,'R',arm_pts(-1),1,HR(-1))
def aermelP():
    global POSE; POSE=True; 
    o=[p for p in aermel() if p.bone=='armR']
    for p in o: q=px(p); k=S_(-150,-85,q[:,1])*S_(610,680,q[:,2]); p.v=(q+k[:,None]*A(-6,14,-20))*K
    return o
def rechtsP():
    global POSE; POSE=True; c=griff(-1); d=nrm(A(-.05,-.10,-1.)); return setz(pfahl('itemR',True,0),c-d*74,dreh(d,A(.15,1.,0)))
def arme(): return sum([arm(s,n,arm_pts(s),k,HR(s)) for k,(s,n) in enumerate(((1,'L'),(-1,'R')))],[])
def rock():
    """knee-long knitted coat, open in front, notch in the back hem, two cream zigzag lines"""
    n1,n2=int(1150/V),int(440/V); u=np.linspace(0,1,n1)[:,None]; v=np.linspace(0,1,n2)[None]; ab=lambda ph:np.abs(((ph+np.pi)%(2*np.pi))-np.pi)
    hz=lambda ph:np.interp(ab(ph),[0,.45,.9,1.57,2.4,np.pi],[SK.len(0,158),SK.len(0,160),.5*SK.len(0,176)+.5*SK.len(1,176),SK.len(1,190),.5*SK.len(1,186)+.5*SK.len(2,180),SK.len(2,176)])+20*np.exp(-((ab(ph)-2.72)/.16)**2)-34*np.exp(-((ab(ph)-np.pi)/.07)**2); ph=lerp(.4,2*np.pi-.4,u)+0*v
    for _ in range(8): H_=hz(ph); L=lerp(0,H_,v); m=SK.phi(lerp(36,64,v**.8),L); ph=lerp(m,2*np.pi-m,u)
    kn=150.
    def pat(P,ph,L,H_):
        w0,w1=warp(P,ph,L,61); z=P[...,2]+2*w1; uu=(ph-np.pi)*kn+w0; per=2*np.pi*kn/14; e=(H_-L>8); return (zick(uu,z,318,per,50,13)|zick(uu,z,246,per,50,13))&e
    p,Q,N=tuch(SK,ph,L,H_,'hips','rock',pat,(5.5,1.5,6.5,30,390),kn,edge=0,sd=71,rib=1.35,th=6.); out=[p]; se=np.r_[0,1]
    # rolled knitted edges
    for C,Nn in((Q[:,-1],N[:,-1]),(Q[0,int(n2*.05):],N[0,int(n2*.05):]),(Q[-1,int(n2*.05):],N[-1,int(n2*.05):])):
        w_=wire(C-Nn*3,4.6,'hips','rock',CLOTH*.95,int(len(C)*.8),12,.92,0.,1.,raw=True); q=px(w_); w_.v=w_.v+w_.normals()*(1.1*noise(q,.22,3)+.7*np.sin(q@A(.7,.7,.9)))[:,None]*K; out.append(w_)
    return out
def unter():
    ph=np.linspace(-np.pi,np.pi,int(700/V))[:,None]; Lh=np.interp(np.abs(ph),[0,1.57,np.pi],[UN.len(0,196),UN.len(1,196),UN.len(2,196)])+9*np.sign(np.sin(ph*4.5))*1.+5*noise(np.concatenate([np.cos(ph)*80,np.sin(ph)*80,0*ph],1),.12,3)[:,None]; vv=np.linspace(0,1,int(340/V))[None]; L=lerp(40,Lh,vv); P=UN.at(ph+0*vv,L); Nn=nor(P,(2,0)); sp=np.abs(np.sin(ph*4.5)); r=folds(P,ph+0*vv,L,7,61)*(1+5*S_(80,300,L))+leather(P,7,1.)-5*np.exp(-(sp/.06)**2)*S_(150,260,L); eb=Lh-L; bd=(np.abs(eb-10)<1.6).astype(float); return [cloth(P,Nn,5,r+.9*bd,lerp(leder(P,7,hexc('#2f241d')),LEH+0*P,bd[...,None]*.5),0,'hips','unter',.8)]
def platten():
    """three rows of three riveted old bronze plates hanging from the belt, the middle column biggest"""
    out=[]; k=0
    R3=[(zs(520),zs(578),.92),(zs(568),zs(636),1.08),(zs(626),zs(698),1.16)]
    for j,(z1,z0,f) in enumerate(R3):
        for yc,w,dz,o in((-25*f,14.5*f,6,0),(25*f,14.5*f,4,0),(0,18.5*f,-6,5)):
            k+=1; a=np.linspace(-1,1,int(w*2/.62)+3)[:,None]; b=np.linspace(-1,1,int((z1-z0)/.62)+3)[None]; h=(z1-z0)/2; rc=1-.13*S_(.86,1.,np.abs(b))**2; Y=yc+a*w*(1-.09*b)*rc+0*b; Z=(z0+z1)/2+dz+b*h*(1-.05*S_(.8,1.,np.abs(a))**2); LLL=np.interp(-Z,-SK.p[0][1][:,1],SK.p[0][0]); L=LLL; ph=np.sign(Y)*SK.phi(np.abs(Y),L); P=SK.at(ph,L); N=nor(P,(2,0)); e=np.minimum((1-np.abs(a))*w,(1-np.abs(b))*h); fl=S_(0,3.2,e); d=19-3.4*j-4*(b*.5+.5)+o+3.*fl-1.3*np.exp(-((e-6.2)/1.1)**2)+3.2*(1-a**2)+.8*hammer(P*.55,k,1.)+.35*noise(P,.3,k)
            c_=BRO*(1.25 if o else .80)*(1+.30*noise(P,.07,k)+.12*noise(P,.28,k+3))[...,None]*(.55+.45*S_(1.,5.,np.abs(e-6.2)))[...,None]; c_=lerp(c_,hexc('#b9945c')+0*c_,(.8*np.exp(-((e-3.2)/1.3)**2)*np.clip(.7+noise(P,.09,k+5),.2,1))[...,None]); c_=lerp(c_,hexc('#4f5c46')+0*c_,(.26*np.clip(noise(P,.05,k+8)*2-.2,0,1)*(e>5))[...,None])
            p=cloth(P,N,4,d,c_,0,'skirtF','tasset',.62,metal=.6); out.append(p); Q=P+N*d[...,None]; ni,nj=Q.shape[:2]
            for i_ in(.24,.76):
                for j_ in((.17,.83) if not o else (.15,.85)): i,jj=int(i_*ni),int(j_*nj); out.append(gruen(rivet(Q[i,jj]+N[i,jj]*.8,N[i,jj],3.3,'skirtF'),k,.1))
    return out
def ring(R,z0,z1,off,fn,tilt=(0.,0.),name='gurt',rough=.62,n=None,c0=(2,0)):
    a=np.linspace(-np.pi,np.pi,n or int(950/V))[:,None]; v=np.linspace(0,1,int(90/V))[None]; z=lerp(z1,z0,v)+tilt[0]*np.sin(a)+tilt[1]*np.cos(a); L=np.interp(-z,-R.p[1][1][:,1],R.p[1][0]); P=R.at(a+0*v,L); N=nor(P,c0); w=z1-z0; q=(v-.5)*w; d,c=fn(P,q,w,a); return cloth(P,N,5,off+d,c,0.,'hips',name,rough),P+N*(off+d)[...,None],N,a
def gurte():
    out=[]; lf=lambda sd:(lambda P,q,w,a:((1.5*S_(w*.5-4.4,w*.5-3.2,np.abs(q))-.9*np.exp(-((np.abs(q)-w*.5+6)/.9)**2)+leather(P,sd,.9)-1.5*(np.abs(2*q/w))**4),lerp(leder(P,sd),LEH+0*P,(.55*S_(w*.5-4.4,w*.5-3.2,np.abs(q))+0*P[...,0])[...,None])))
    sf=lambda P,q,w,a:(4.4*np.abs(np.sin(q*.17+2.2*noise(P*[1,1,.4],.018,3)))**.6+4*np.sqrt(np.clip(1-(2*q/w)**2,0,1))+leather(P,5,.8),leder(P,6,hexc('#3a2a21'))*(.72+.45*np.abs(np.sin(q*.17+2.2*noise(P*[1,1,.4],.018,3)))[...,None]))
    out.append(ring(TOP,518,556,7,sf,name='tunic')[0])
    p,Q,N,a=ring(TOP,486,516,12,lf(3),(0,-3)); out.append(p); m=Q.shape[1]//2
    for t in np.arange(-3.0,3.1,.21): 
        if abs(t)>.35 and abs(t)<2.9: i=int((t+np.pi)/(2*np.pi)*(len(Q)-1)); out.append(gruen(rivet(Q[i,m],N[i,m],2.8,'hips'),1,.3))
    for t in(.62,-.7): i=int((t+np.pi)/(2*np.pi)*(len(Q)-1)); T=Q[i+4,m]-Q[i-4,m]; out+=riemen([Q[i,0]+N[i,0]*2+A(0,0,2),Q[i,m]+N[i,m]*3,Q[i,-1]+N[i,-1]*2-A(0,0,2)],[N[i,m]]*3,7,'hips',5,'gurt',2.)
    i=int(.985*(len(Q)-1)); i=len(Q)-1; c=Q[0,m]; n_=nrm(A(-1,0,.05)); pl=plate(c+n_*4,(0,-1,0),(0,0,1),27,17,4,'hips','panzer',lambda u,v:2*S_(.80,.88,np.maximum(np.abs(u),np.abs(v)))+1.1*hammer(np.stack([u*27,v*17,0*u],-1),4,1.),BRO); out.append(gruen(pl,4,.8)); out+=[gruen(rivet(c+n_*7+A(0,y,z),n_,2.6,'hips'),1,.3) for y in(-21,21) for z in(-11,11)]
    # buckle at the front
    i=len(Q)//2; out+=schnalle(Q[i,m]+N[i,m]*3,N[i,m],(0,1,0),13,17,'hips',3.2)
    # second belt, slung from his right waist down over his left hip and the back
    B2=Robe([(a+3,b) for a,b in SKP[0]],[(a+3,b) for a,b in SKP[1]],[(a+3,b) for a,b in SKP[2]],2,.90); p,Q,N,a=ring(B2,456,482,14,lf(9),(-14,10)); out.append(p); m=Q.shape[1]//2
    for t in np.arange(-3.0,3.1,.24): i=int((t+np.pi)/(2*np.pi)*(len(Q)-1)); out.append(gruen(rivet(Q[i,m],N[i,m],2.8,'hips'),1,.3))
    i=int((2.75+np.pi)/(2*np.pi)*(len(Q)-1)); out+=schnalle(Q[i,m]+N[i,m]*3,N[i,m],Q[i+3,m]-Q[i-3,m],12,16,'hips',3.)
    # long tail that falls in front of the case
    t=np.linspace(0,1,60); y=lerp(-6,-66,t**.9); z=lerp(492,364,t**1.15); L=np.interp(-z,-SK.p[0][1][:,1],SK.p[0][0]); ph=-SK.phi(np.abs(y),L); C=SK.at(ph,L); Nn=nrm(np.stack([C[:,0]*1.,C[:,1]*.9,0*z+14],-1)); out+=riemen(C+Nn*17,Nn,12,'hips',14,'riemen',3.,rn=24)
    return out
SKP=([(90,535),(98,490),(112,400),(124,300)],[(98,535),(108,490),(136,400),(158,300)],[(80,535),(88,490),(108,400),(124,300)])
def fall_pfahl():
    """where the four stakes sit in the case: (head point, direction)"""
    out=[]
    for i in range(4):
        u=i/3.; c=lerp(A(104,-52,524),A(24,-146,532),u); d=nrm(lerp(A(.12,-.10,-1),A(-.05,-.20,-1),u)); out.append((c,d))
    return out
def koecher():
    out=[]; F_=fall_pfahl(); row=nrm(F_[3][0]-F_[0][0]); aus=nrm(np.cross(row,A(0,0,1))); aus=aus*np.sign(aus[1]*-1)
    for i,(c,d) in enumerate(F_):
        R=dreh(d,row*.05+aus); out+=setz(pfahl('hips',False,i+2,L=286.,w=13.),c,R)
        # leather sheath per stake
        def fn(t,a,L,i=i): P=np.stack([np.cos(a)*18,np.sin(a)*18,t*L+i*60],-1); return 2.2*S_(.05,.035,t)+1.5*leather(P,i,1.)+1.2*np.exp(-((np.abs(a)-2.6)/.08)**2)+1.*noise(P,.05,i)
        P=[(c+d*q,r) for q,r in((90,18.6),(94,20.),(112,19.6),(136,18.6),(154,17.6),(158,16.2))]; b=rohr(P,'hips','riemen',fn,LE,0.,.66,m=60,n=int(90/V),up=tuple(aus),cf=lambda t,a,c_:leder(np.stack([np.cos(a)*18,np.sin(a)*18,t*70+i*60],-1),i,hexc('#3f2d24'))); out.append(b)
        for q,r in((102,22.2),(145,20.6)):
            t=np.linspace(0,2*np.pi,50); M=np.stack([d,aus-d*(aus@d),np.cross(d,aus)],1); M=np.stack([nrm(M[:,k]) for k in range(3)],1); D=M[:,1]*np.cos(t)[:,None]+M[:,2]*np.sin(t)[:,None]; out+=riemen(c+d*q+D*(r-3),D,8.5,'hips',i,'gurt',1.); out.append(gruen(rivet(c+d*q+M[:,1]*(r+1.5),M[:,1],3.2,'hips'),1,.3))
    # back plate of leather that joins them, hung from the belt
    s=np.linspace(-.16,1.16,int(150/V))[:,None]; t=np.linspace(0,1,int(190/V))[None]; G_=lerp(F_[0][0],F_[3][0],0)+0; G_=np.asarray(F_[0][0])[None,None]+(np.asarray(F_[3][0])-np.asarray(F_[0][0]))[None,None]*s[...,None]+(nrm(F_[0][1]+F_[3][1]))[None,None]*(lerp(28,184,t)-26*np.abs(2*s-1)**3*t)[...,None]-aus*17; N=np.broadcast_to(aus,G_.shape); d=leather(G_,5,1.1)+2*noise(G_,.03,3); out.append(cloth(G_,N,5,d,leder(G_,5),0,'hips','riemen',.66))
    return out
ROLC=A(-114,0,799); RX,RZ,RL=68.,62.,190.
def roll(a,y,o=0.):
    """rolled wool rug: soft, sagging, a little different at both ends; a=0 back, +pi/2 up"""
    k=1+.03*np.sin(y*.021+1)+.02*np.sin(y*.05+a)+.030*np.sin(2*a+.9+y*.006)+.018*np.sin(3*a+y*.011); ca,sa=np.cos(a),np.sin(a); pw=lambda q:np.sign(q)*np.abs(q)**.93; e=1-.07*S_(130,190,np.abs(y)); return np.stack([ROLC[0]-pw(ca)*(RX*k*e+o),y+0*a,ROLC[2]+pw(sa)*(np.where(sa>0,RZ,RZ*.90)*k*e+o)-3.*np.cos(y*.018)-3.*S_(120,190,np.abs(y))],-1)
KANTE=2.35      # angle where the outer layer of the rug ends (up and towards his head)
def ende(sd):
    """open end of the rolled rug: thick wool layers wound unevenly, squashed, the core pushed off centre, cream stitches where the pattern runs out"""
    na,nt=int(430/V),int(66/(V*.55)); A_=np.linspace(0,2*np.pi,na)[:,None]; t=np.linspace(0,1,nt)[None]; R0=66.; W=4.6; rim=roll(A_,0*A_+sd*RL,0.)[:,0]; c0=ROLC+A(5.*sd,0,-7.)
    w=t**1.05; X=lerp(rim[:,0][:,None],c0[0],w); Z=lerp(rim[:,2][:,None],c0[2],w); u=1-w
    wob=.24*np.sin(2*A_+1.3*sd+5*u)+.15*np.sin(3*A_-2*sd+9*u)+.07*np.sin(7*A_+17*u); s_=u*W+sd*0+(A_-KANTE)/(2*np.pi)*1.+wob*S_(0.,.25,u)*S_(1.,.93,u); f=s_%1.; lay=np.floor(s_); rg=np.random.default_rng(8+sd); h=rg.uniform(-1,1,40)[(lay+8).astype(int)%40]; h1=rg.uniform(-1,1,40)[(lay+9).astype(int)%40]
    hh=lerp(h,h1,S_(.86,1.,f)); rund=np.sqrt(np.clip(1-(np.abs(f-.5)/.5)**2.6,0,1)); core=S_(.13,.03,u)
    G0=np.stack([X,0*X+sd*RL,Z],-1); d=(10.5*rund-7.5+4.2*hh+3.*np.sin(A_+2.2*sd)*u+2.2*np.sin(2*A_+lay*1.7)*(1-core))*S_(1.,.965,u)-3.*S_(.95,1.,u)
    st=np.abs(((A_*np.maximum(u,.12)*R0/7.5+1.2*noise(G0,.06,4))%1)-.5)*2; d=d+1.5*(1-st**2)*rund*S_(.12,.3,u)+.9*noise(G0,.10,5)+.45*noise(G0,.4,6)
    G_=G0+A(0,sd,0)*d[...,None]*.9; N=gnormals(G_); N=N*np.sign((N*A(0,sd,0)).sum(-1).mean())
    ar=(A_+2*np.pi*lay)*2.1; cr=S_(.30,.42,np.sin(ar*.93+sd)+.8*np.sin(ar*.41+2.*sd)-.75)*S_(.20,.34,rund)*S_(.30,.42,u); cr=gaussian_filter(cr,.8/V); sh=(.30+.80*rund)*(1+.20*noise(G0,.12,8)+(.16*(1-st**2)-.08)*S_(.12,.3,u)); cc=lerp(CLOTH*sh[...,None],CREAM*(.92*sh)[...,None],cr[...,None]); return cloth(G_,N,4,0*d,cc,1-cr,'chest','rolle',.93)
def last():
    out=[]; n1,n2=int(2*np.pi*68/V),int(2*RL/V); a=np.linspace(0,2*np.pi,n1)[:,None]; y=np.linspace(-RL,RL,n2)[None]; P=roll(a,y); N=nrm(P-(ROLC+np.stack([0*a*y,0*a+y,0*a*y],-1))); arc=a*67; w0=.9*noise(P,.35,5); per=RL*2/6.
    c=np.zeros(P.shape[:2]); 
    for q in np.arange(4): c=np.maximum(c,zick(y+w0+per*.5,((arc-20-q*105.+w0+210)%421)-210,0,per,46,12.5)*1.)
    c=gaussian_filter(c,1.4/V); kk=knit(P,y+0*arc,arc); lay=2.6*np.abs(np.sin(arc*.012+1.2*noise(P*[1,.25,1],.02,3)))**.5; d=1.35*kk+1.8*c+lay+3*noise(P,.02,9)-9*(np.exp(-((np.abs(y)-76)/15)**2)); out.append(cloth(P,N,6,d,lerp(CLOTH*(1+.45*kk+.3*noise(P,.12,8))[...,None],CREAM*(1+.25*kk)[...,None],c[...,None]),1-c,'chest','rolle',.92)); s=(np.arange(n1)*0)
    out+=[ende(1),ende(-1)]
    # loose outer edge of the rug along the roll, with a corner that hangs open at his right
    y_=np.linspace(-RL-3,RL+3,int(2*RL/V))[:,None]; q=np.linspace(0,1,int(74/V))[None]; los=S_(-96,-186,y_)+.35*S_(120,190,y_); a_=KANTE+.62-(.62+.30*los+.05*np.sin(y_*.05))*q; G_=roll(a_,y_+0*q,0.); Nn=nrm(G_-(ROLC+np.stack([0*G_[...,0],G_[...,1],0*G_[...,0]],-1))); of=2.+5.*S_(0,.35,q)+(15*los+2.*np.sin(y_*.09))*q**2-6*np.exp(-((np.abs(y_)-76)/16)**2)*S_(.1,.5,q); kk2=knit(G_,y_+0*q,a_*67); ed=np.clip((1-q)*74,0,99); c2=zick(y_+0*q,a_*67-KANTE*67+16,0,126.7,30,9.)*1.; c2=gaussian_filter(c2,1.3/V); out.append(cloth(G_,Nn,6.5,of+1.35*kk2+1.6*c2+3.*np.exp(-((ed-5)/4.5)**2),lerp(CLOTH*(1+.45*kk2+.3*noise(G_,.12,8))[...,None],CREAM*(1+.25*kk2)[...,None],c2[...,None]),1-c2,'chest','rolle',.92))
    # two straps round roll, post and beam
    for s_ in(1,-1):
        a=np.linspace(0,2*np.pi,120); C=roll(a[:,None],np.full((1,1),s_*76.),0)[:,0]; Nn=nrm(C-A(ROLC[0],s_*76,ROLC[2])); out+=riemen(C-Nn*3,Nn,11.5,'chest',11+s_,'riemen',4.)
        for q in(np.pi*.98,.02): i=int(q/(2*np.pi)*119); i=max(3,min(i,115)); out+=schnalle(C[i]+Nn[i]*4,Nn[i],C[i+2]-C[i-2],13,15,'chest',3.)
    # carrying frame: two uprights on the back, two beams, posts in front of the roll that carry the horns
    def holz(a,b,h1,h2,sd,tw=0.):
        a,b=A(*a),A(*b); d=nrm(b-a); x=nrm(np.cross(d,A(0,1.,0)) if abs(d[1])<.9 else np.cross(d,A(0,0,1.))); y_=np.cross(d,x); R=np.stack([x,y_,d],1); L=np.linalg.norm(b-a); g=S3(np.minimum(a,b)-26,np.maximum(a,b)+26,V*.85); g.bx((a+b)/2,(h1,h2,L/2),2,R,3.); 
        def rel(P): q=(P-(a+b)/2)@R; st=noise(q*[1,1,.07],.22,sd); return 1.*st+.8*noise(q,.05,sd+1)-1.8*np.clip(np.abs(noise(q*[1,1,.05],.10,sd+3))*-7+.6,0,1)
        g.band(rel); p=g.mesh('holz','chest',HOLZ,1,1,rough=.78); q=(px(p)-(a+b)/2)@R; c=np.clip(p.curv(3)*4,-1,1); p.col=p.col*(1+.35*noise(q*[1,1,.07],.22,sd)+.25*noise(q,.06,sd))[:,None]; p.col=lerp(p.col,hexc('#8d6a47'),np.clip(c*1.3-.2,0,.7)[:,None]); p.col=p.col*(1-.5*np.clip(-c,0,1))[:,None]; return p
    U0=lambda s_:A(-138,s_*80,716); U1=lambda s_:A(-122,s_*88,520)
    for s_ in(1,-1): out.append(holz(U0(s_)+A(0,0,8),U1(s_),8,9.5,3+s_)); out.append(holz(A(-104,s_*78,724),A(-48,s_*78,724),7,8,15+s_)); out.append(holz(A(-48,s_*77,712),A(-52,s_*76,868),7.5,9.5,7+s_))
    out.append(holz((-140,-118,724),(-140,118,724),8.5,8.5,21)); out.append(holz((-142,-108,694),(-142,108,694),8,9,22)); out.append(holz((-48,-104,716),(-48,104,716),7,7.5,23)); out.append(holz((-122,-96,528),(-122,96,528),7,7,24))
    # rope lashings and the rope V
    def bund(c,ax1,ax2,r1,r2,n=3,bone='chest'):
        o=[]; c=A(*c)
        for k in range(n):
            for sg in(1,-1): t=np.linspace(0,2*np.pi,40); u_=nrm(A(*ax1)+sg*A(*ax2)*(r2/r1)); n_=nrm(np.cross(A(*ax1),A(*ax2))); sh=nrm(np.cross(u_,n_))*(k-(n-1)/2)*4.6; o+=cord(c+sh+u_*np.cos(t)[:,None]*np.hypot(r1,r2)*.95+n_*np.sin(t)[:,None]*17,2.9,bone,'kordel',SEIL,ply=2)
        return o
    for s_ in(1,-1): out+=bund((-138,s_*80,694),(0,1,0),(0,0,1),12,12); out+=bund((-120,s_*87,556),(0,1,0),(0,0,1),11,11)
    out+=bund((-140,0,696),(0,1,0),(0,0,1),10,13)
    for s_ in(1,-1): out+=cord([(-154,0,692),(-150,s_*30,642),(-142,s_*64,592),(-130,s_*86,560)],4.6,'chest','kordel',SEIL,ply=3); out+=cord([(-152,s_*4,690),(-147,s_*36,640),(-140,s_*69,592),(-128,s_*90,562)],4.0,'chest','kordel',SEIL,ply=3)
    # strap from the post down round the end of the beam (side view of the sheet)
    for s_ in(1,-1): C=spline(np.array([(-40,s_*92,800),(-44,s_*92,762),(-68,s_*93,734),(-112,s_*94,716),(-146,s_*95,706)],float),60); out+=riemen(C,A(.5,s_*1.,-.3),9.5,'chest',31+s_,'riemen',2.); out+=schnalle(C[34]+A(0,s_*3,0),(.2,s_,0),C[38]-C[30],10,12,'chest')
    return out
def hoerner():
    """two heavy musk ox horns in leather sockets on the posts of the frame"""
    out=[]; 
    for s_ in(1,-1):
        pt=[A(-54,s_*74,866),A(-54,s_*88,880),A(-56,s_*110,897),A(-62,s_*141,919),A(-80,s_*175,953),A(-101,s_*203,998),A(-117,s_*214,1044),A(-125,s_*208,1084),A(-128,s_*196,1112)]; C=spline(np.array(pt,float),240); d0=nrm(C[12]-C[0]); n=900; C2=spline(np.array(pt,float),n)
        rib=lambda q:np.abs(np.sin(q*64+.8*np.sin(q*23)))**.5*np.clip(1.1-1.5*q,0,1); R_=lambda q:np.interp(q,[0,.12,.3,.5,.7,.86,1],[29,28.5,26,21,14.5,8,.8])
        h=tube(C2*K,lambda q:K*R_(q),n=n,m=110,raw=True,disp=lambda q,a_:K*(1.*rib(q)-.4+.5*np.sin(a_*9+q*7)*(1-q)),col=hexc('#5e4936'),rough=.55,bone='chest',name='horn'); u=np.repeat(np.linspace(0,1,n),110); u=u[:len(h.v)] if len(u)>=len(h.v) else np.r_[u,np.ones(len(h.v)-len(u))]; x=px(h); q=x*[1,1,.45]; kr=np.clip(np.maximum(np.abs(noise(q,.055,5))*-11+1,np.abs(noise(x*[.6,1,1],.045,9))*-11+1),0,1)*np.clip(1.15-1.3*u,0,1); st=noise(np.stack([h.a*9 if hasattr(h,'a') and len(h.a)==len(h.v) else x[:,0]*.3,u*6,0*u],-1),1.,3)
        h.v=h.v-h.normals()*(1.9*kr*K)[:,None]; h.col=lerp(hexc('#5c4231')+0*h.col,hexc('#d9a678')+0*h.col,(S_(.50,.86,u)*.92)[:,None])*(1+.42*st+.22*noise(x,.09,3))[:,None]; h.col=lerp(h.col,hexc('#a07c58'),(kr*.55*(1-S_(.5,.8,u)))[:,None]); h.col=lerp(h.col,h.col*.55,(S_(.93,1,u)*.6)[:,None]); out.append(h)
        # leather socket, bronze band with key relief
        def fs(t,a,L): P=np.stack([np.cos(a)*30,np.sin(a)*30,t*L],-1); return 1.1*np.abs(np.sin(a*4+2*noise(P,.03,3)))**.6+leather(P,4,1.)+2*S_(.12,.04,t)
        out.append(rohr([(C[0]-d0*14,15),(C[0],20),(C[14],27),(C[26],30)],'chest','riemen',fs,LE,0,.68,m=110,cf=lambda t,a,c:leder(c*0+np.stack([np.cos(a)*30,np.sin(a)*30,t*50],-1),4)))
        def fb(t,a,L): P=np.stack([np.cos(a)*30,np.sin(a)*30,t*L+s_*40],-1); return 3.*(S_(.16,.10,t)+S_(.84,.90,t))+2.4*key(a*31+300,(.80-t)*L,.60*L/7.)*(t>.18)*(t<.82)+.9*hammer(P,3+s_,1.)
        i0,i1=28,58; out.append(gruen(rohr([(C[i0],33),(C[(i0+i1)//2],32),(C[i1],30.5)],'chest','ringH',fb,BRO,.95,.45,m=230,n=int(46/V)+40,cf=lambda t,a,c:relief(fb(t,a,36.),.3,4.,BRO)),int(6+s_),.6))
        # leather strap with buckle in front of the post, as painted
        C_=np.array([(-46,s_*77,716),(-37,s_*77,730),(-37,s_*77,790),(-38,s_*76,846),(-44,s_*76,864)],float); C_=spline(C_,60); out+=riemen(C_,A(1.,0,0),12.,'chest',41+s_,'riemen',3.,rn=0); out+=schnalle(C_[27]+A(5,0,0),(1,0,0),(0,0,1),13,15,'chest',3.)
    return out
def beine():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        out+=bein(s,n,(0,56,450,66,58),(6,100,236,60,56),(-4,120,150,47,46),(-6,128,0),14,hem=128,fur=False,top=128,sc=1.26,sh=1.02,puff=1.45,boot=hexc('#41312a'),col='#43352a')
        t=np.linspace(0,2*np.pi,120); C=np.stack([-4+56*np.cos(t),s*120+55*np.sin(t),0*t+136],-1); Nn=nrm(np.stack([np.cos(t),np.sin(t),0*t],-1)); a_=np.linspace(0,2*np.pi,160); b_=np.linspace(0,1,40); rr=lerp(50,66,np.sin(b_*1.5)); G_=np.stack([-4+np.cos(a_)[:,None]*rr,s*120+np.sin(a_)[:,None]*rr*.97,0*a_[:,None]+lerp(152,108,b_)],-1); NG=nrm(np.stack([np.cos(a_)[:,None]+0*b_,np.sin(a_)[:,None]+0*b_,.25+0*a_[:,None]*b_],-1)); ho=sheet(G_*K,6*K,col=WOL*.45,rough=.95,bone='shin'+n,name='furB0'); out+=[ho,zottel(G_,NG,900,'shin'+n,'zott',WOL,40+s,23.,15,6.5,.95)]
        p_=[p for p in out if p.name=='stiefel' and p.bone[-1]==n][-1]; q=px(p_); o_=A(-6,s*128,0); R_=rot('z',s*14); l=(q-o_)@R_/1.26; low=l[:,2]<60     # stitched toe cap, side seam, worn cracks
        cap=l[:,0]+.014*l[:,1]**2-36; sm=lambda e,b:np.exp(-(e/b)**2); d=-1.9*sm(cap,1.5)*low+1.5*S_(0,4,cap)*low-1.5*sm(l[:,2]-(30+.25*l[:,0]),1.4)*(cap<-3)*(l[:,0]>-26)+1.2*sm(l[:,2]-13,2.2)-.4*np.clip(1-np.abs(noise(q*[1,1,.8],.05,5))/.05,0,1); p_.v=p_.v+p_.normals()*(d*K)[:,None]; p_.col=p_.col*(1-.35*sm(cap,2.2)*low-.25*S_(26,12,l[:,2]))[:,None]
        for z,r in((93,48),(74,45)): t=np.linspace(0,2*np.pi,60); D=np.stack([np.cos(t),np.sin(t),0*t],-1); out+=riemen(np.stack([-4+(r+(4 if z<80 else 0))*np.cos(t),s*121+(r-2)*np.sin(t),0*t+z+4*np.cos(t)],-1),D,6.5,'shin'+n,int(z),'riemenK',1.5,col=hexc('#4a3425'))
    return out
# ---------------- head
KM=None; CH=next(i for i in(152,175,199,200) if np.load('corr.npz')['idx'][i,0]>=0)
def kopf_():
    out,m=H.kopf('batur',(EX,0,EZ),SC,level=2,skin=SKN,photo=.72,neck=-14,age=.5,rough=.50); L=m.L0; P=m.P0; N=m.normals()
    # two old notches in the left ear (+x of the fitted head = his left)
    r_=np.stack([-P[:,2]-.2,P[:,1]-2.2],1); rr=np.hypot(r_[:,0]/2.2,r_[:,1]/3.5); an=np.arctan2(r_[:,1],r_[:,0]); on=np.clip((P[:,0]-7.7)/.35,0,1)*(rr<1.35); cut=np.zeros(len(P))
    for a0,w,dp in((.98,.17,.36),(-.02,.21,.30)): cut=np.maximum(cut,dp*np.clip(1-np.abs(an-a0)/w,0,1)**.7)
    lim=1.-cut*1.15; k=np.where((cut>0)&(on>0)&(rr>lim),lerp(1.,lim/np.maximum(rr,.1),on),1.); Q=P.copy(); Q[:,2]=-(r_[:,0]*k+.2); Q[:,1]=r_[:,1]*k+2.2; m.v=m.v+(m.put(Q)-m.put(P))*K; m.col[:]=lerp(m.col,hexc('#7d4636'),(.55*(k<.97))[:,None]); print('kerben',(k<.97).sum(),rr[on>.5].max())
    # old scars on the skull: pale raised lines
    def strich(pts,w,h,col):
        T=np.array(pts,float); d=np.full(len(P),9.)
        for a,b in zip(T[:-1],T[1:]): q=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); d=np.minimum(d,np.linalg.norm(P-a-q[:,None]*(b-a),axis=1))
        k=np.exp(-(d/w)**2); m.v[:]=m.v+N*(h*k*SC*K)[:,None]; m.col[:]=lerp(m.col,np.asarray(col),(.65*k)[:,None])
    t=P[:,1].max(); fz=lambda x,y:P[np.argmin((P[:,0]-x)**2+(P[:,1]-y)**2-.02*P[:,2])]
    top=lambda x,z:P[np.argmin((P[:,0]-x)**2+(P[:,2]-z)**2-.05*P[:,1])]
    strich([fz(.6,L[10][1]+.4),fz(.9,L[10][1]+2.),fz(1.7,L[10][1]+3.6),top(2.2,L[10][2]-5)],.10,-.09,hexc('#7a4030')); strich([top(-1.5,L[10][2]-4),top(-3.4,L[10][2]-8),top(-4.6,L[10][2]-11)],.13,.06,hexc('#c79a80')); strich([top(3.6,L[10][2]-6),top(5.,L[10][2]-9)],.11,.06,hexc('#c79a80')); m.col=m.col*[.90,.97,1.02]*(1+.10*noise(P*8,.10,33)+.05*noise(P*8,.5,34))[:,None]; al=np.clip(noise(P*8,.22,35)*2.2-.9,0,1)*np.clip((P[:,1]-L[10][1])/2,0,1); m.col=lerp(m.col,m.col*[.62,.52,.45],(.45*al)[:,None])
    keep=px(m)[m.f].mean(1)[:,2]>700; m.f=m.f[keep]; out.append(H.brauen(m,420,1.45,ln=1.7,r=.06,col=GREY*.95,lift=.1)); return out,m
def km():
    global KM
    KM=KM or kopf_(); return KM
def kopf(): return km()[0]
BR_=[(A(102,0,676),18.4),(A(112,0,634),17.2),(A(119,0,592),16.),(A(123,0,556),14.6)]      # rings of the beard
def straehnen(P0,P1,bul,n_,r,name,col,sd,seg=16,wav=.10,flat=.5,tone=(.70,1.28),tip=None,bone='head',root=.7):
    """locks from P0 to P1 that bulge out by bul (vector per lock), neighbours share their wave"""
    rg=np.random.default_rng(sd); t=np.linspace(0,1,seg)[None,:,None]; C=P0[:,None]*(1-t)+P1[:,None]*t+bul[:,None]*(4*t*(1-t))**.8; ln=np.linalg.norm(P1-P0,axis=1)[:,None,None]; w=np.stack([noise(C*[1,1,.35],.05,sd+k) for k in(1,2,3)],-1); C=C+w*ln*wav*np.sin(np.pi*t)**.7; pr=np.interp(t[0,:,0],[0,.1,.5,.9,1],[.35,.9,1.,.8,.5]) if tip is None else np.interp(t[0,:,0],*tip); return sweepn(C,np.broadcast_to(r,(len(P0),))*rg.uniform(.7,1.35,len(P0)),pr,bone,name,col,rg,5,flat,root,tone,None,np.broadcast_to(n_,(len(P0),3)))
def bart():
    out,m=km(); out=[]; L=m.L0; P=m.P0; N=m.normals(); v=m.v/K; mo=L[[61,291]].mean(0); no=L[2]; rg=np.random.default_rng(3); q=max(FQ,.6)
    x=np.abs(P[:,0]); y=P[:,1]-mo[1]; fr=P[:,2]>np.interp(y,[-3,.5],[mo[2]-7.6,mo[2]-9.3])
    low=(y<-.9)&(y>-6.)&fr&(x<8.2); side=(x>np.interp(y,[-1.2,0,1.5,3.5,5.5],[0,3.3,5.2,6.4,6.9]))&(y<4.8)&(y>-6.)&fr&(x<8.); mask=(low|side).astype(float)*np.interp(y,[-6,-1,2,5],[1,1,.8,.45]); ch=m.lm[CH]
    # closed core below the locks so no gaps show
    g=S3(ch+A(-70,-66,-70),ch+A(70,66,60),V); c1=BR_[0][0]
    g.limb([(ch+A(-26,0,4),17,32),(ch+A(-20,0,-8),20,34),(lerp(ch,c1,.5)+A(-4,0,0),21,28),(c1+A(-1,0,6),14,15)],10); print('kinn',ch,'SC',SC,'mund',m.lm[61],'auge',m.lm[33]); gr=lambda P_:np.arctan2(P_[:,1],P_[:,0]-ch[0]+24); g.band(lambda P_:2.4*np.abs(np.sin(gr(P_)*13+2*noise(P_*[1,1,.3],.03,3)))**.7+1.2*np.sin(gr(P_)*41+3*noise(P_*[1,1,.2],.04,5)),9); k=g.mesh('bartkern','head',GREY*.62,1,1,rough=.7); u=gr(px(k)); k.col=k.col*(.7+.5*np.abs(np.sin(u*13+2*noise(px(k)*[1,1,.3],.03,3))))[:,None]; out.append(k)
    n=int(11500*q); i=rg.choice(len(P),n,p=mask/mask.sum()); p0=v[i]-N[i]*1.; s_=np.sign(p0[:,1]); an=np.arctan2(p0[:,1],np.maximum(p0[:,0]-ch[0]+30,4)); e=c1+np.stack([np.cos(an*1.2)*13.5,np.sin(an*1.2)*14.5,rg.uniform(-2,10,n)],-1); hi=np.clip((p0[:,2]-ch[2]-10)/70,0,1); bul=np.stack([20*np.cos(an)+7+0*an,p0[:,1]*.50*(1-.25*hi),-10-22*hi],-1)*rg.uniform(.75,1.15,(n,1)); nn=nrm(np.stack([np.cos(an),np.sin(an)*1.2,0*an+.25],-1)); cut=rg.uniform(0,1,n)<.38; end=np.where(cut[:,None],p0+(e-p0)*rg.uniform(.45,.85,(n,1))+nn*rg.uniform(2,8,(n,1)),e); out.append(straehnen(p0,end,bul,nn,.72,'bart',GREY,5,18,.13,tone=(.6,1.32),root=.5,tip=([0,.1,.5,.85,1],[.5,.95,1.,.7,.12])))
    # moustache: from under the nose out and down over the corners of the mouth
    ms=((y>.25-np.clip(x-1.6,0,9)*.55)&(P[:,1]<no[1]-.05)&(x<3.9)&(P[:,2]>mo[2]-3.)&(y<2.3-np.clip(x-1.2,0,9)*.42)).astype(float); n=int(3000*q); i=rg.choice(len(P),n,p=ms/ms.sum()); p0=v[i]-N[i]*.6; s_=np.sign(P[i][:,0]+rg.normal(0,.1,n)); ax=np.abs(P[i][:,0]); ln=np.interp(ax,[0,1.5,4],[5.2,6.4,6.2])*SC*rg.uniform(.75,1.15,n); d=nrm(np.stack([.10+0*ax,s_*(.78-.05*ax),-.62-.10*ax],-1)); e=p0+d*ln[:,None]+np.stack([-ln*.20,0*ln,-ln*.26],-1); bul=N[i]*7+np.stack([0*ln+2,s_*ln*.08,ln*.10],-1); out.append(straehnen(p0,e,bul,nrm(N[i]+A(.3,0,.3)),.72,'bart',GREY*1.04,9,14,.07,tone=(.65,1.3),root=.5,tip=([0,.12,.5,.85,1],[.5,1.,.95,.55,.08])))
    # plaited sections, rings, tuft
    pts=[c1]+[q_[0] for q_ in BR_[1:]]
    for j in range(3):
        a,b=BR_[j],BR_[j+1]; n=int(np.linalg.norm(a[0]-b[0])/(V*.7)); 
        def fn(t,an,LL,j=j):
            z=t*LL; w=np.abs(((an+np.pi/2)%np.pi)-np.pi/2); sgn=np.where(np.cos(an)>0,1,-1); ph=np.abs(((an+np.pi)%np.pi)-np.pi/2); ch_=z*.30+ph*3.1*1.; pl=np.abs(np.sin(ch_))**.55; fine=np.sin(ch_*7+an*3+np.sin(z*.4)); mid=np.exp(-((ph-np.pi/2)/.10)**2)+0*w; return 3.4*pl+.7*fine-1.5*np.exp(-(ph/.10)**2)*0-1.6*np.exp(-((np.abs(np.sin(an)))/.09)**2)
        bz=lambda t:np.sin(np.pi*np.clip(t,0,1))**.62
        r=[(lerp(a[0],b[0],t),lerp(a[1],b[1],t)*.52+11.*bz(t)) for t in np.linspace(0,1,21)]; p=rohr(r,'head','bart',fn,GREY,0.,.55,m=130,n=n+10,cf=lambda t,an,c,fn=fn:GREY*(.45+.24*fn(t,an,44.))[...,None].clip(.3,1.35)); out.append(p); rg2=np.random.default_rng(j); n3=int(60*q); an=rg2.uniform(-np.pi,np.pi,n3); t0=rg2.uniform(.05,.5,n3); D=np.stack([np.cos(an),np.sin(an),0*an],-1); p0=lerp(a[0][None],b[0][None],t0[:,None])+D*13.; out.append(straehnen(p0,p0+A(0,0,-1)*rg2.uniform(8,18,n3)[:,None]+D*2,D*4,D,.7,'bart',GREY*1.1,50+j,8,.1,tip=([0,.2,.8,1],[.4,1,.6,.1])))
    for j,(c,r) in enumerate(BR_):
        T=nrm((BR_[min(j+1,3)][0]-BR_[max(j-1,0)][0])); h=10.5 if j else 13
        def fr_(t,a,LL,j=j): P_=np.stack([np.cos(a)*16,np.sin(a)*16,t*LL+j*30],-1); return 2.*(S_(.20,.12,t)+S_(.80,.88,t))+1.5*key(a*17+200,(.76-t)*LL,.52*LL/7.)*(t>.22)*(t<.78)+.6*hammer(P_,j,1.)
        out.append(gruen(rohr([(c-T*h,r-1),(c-T*h*.8,r+.6),(c+T*h*.8,r+.6),(c+T*h,r-1)],'head','ringb',fr_,BRO,.95,.45,m=150,n=int(30/V)+26,cf=lambda t,a,c_,fr_=fr_:relief(fr_(t,a,24.),0,2.8,BRO)),j,.45))
    c,_=BR_[3]; n=int(2100*q); an=rg.uniform(0,2*np.pi,n); rr=np.sqrt(rg.uniform(0,1,n)); D=np.stack([np.cos(an)*rr,np.sin(an)*rr,0*an],-1); p0=c+D*11+A(0,0,-4); e=c+D*rg.uniform(3,9,(n,1))+A(5,0,-1.)*1.+A(0,0,-1)*(rg.uniform(52,84,n)*(1.1-.35*rr))[:,None]; out.append(straehnen(p0,e,D*13.,nrm(D+A(.05,0,.05)),.72,'bart',GREY,31,12,.13,tone=(.6,1.3),tip=([0,.1,.5,.85,1],[.8,1.,1.,.6,.06])))
    return out
def griff(s,p=None,hr=None): w=(arm_pts(s)[-1][0] if p is None else p); h=(HR(s) if hr is None else np.asarray(hr)); return w+h@(A(6,-s*9.5,-58)*1.12)
def links():
    """stake in the left fist, head forward and up, rope to the belt"""
    c=griff(1); d=nrm(A(-.45,.19,-.87)); R=dreh(d,A(.5,.3,.2)); out=setz(pfahl('itemL',False,1),c-d*52,R); h=c-d*30; sp=cord([A(100,20,488),A(118,34,430),A(128,56,352),A(122,86,330),A(104,118,372),h+A(4,-6,-6)],5.0,'seil','seil',SEIL,ply=3); t=np.linspace(0,2*np.pi*2.2,60); M=axis(d); sp2=cord(h+M[:,1]*(np.cos(t)*17)[:,None]+M[:,2]*(np.sin(t)*17)[:,None]+d*((t-6)*1.4)[:,None],3.6,'itemL','kordel',SEIL,ply=2)
    for p in sp: p.bone='hips'
    return out+sp+sp2
def rechts():
    """stake in the right fist"""
    c=griff(-1); d=nrm(A(-.62,-.10,-.80)); return setz(pfahl('itemR',True,0),c-d*70,dreh(d,A(.5,-.3,.2)))
SCUFF=dict(tunic=.7,gurt=.8,stiefel=1.1,sohle=.7,riemen=.8,hose=.45,kappe=.7,geschirr=.8,unter=.5)
GROUPS=dict(armeP=armeP,aermelP=aermelP,rechtsP=rechtsP,kragen=kragen,leib=leib,aermel=aermel,arme=arme,rock=rock,unter=unter,platten=platten,gurte=gurte,koecher=koecher,last=last,hoerner=hoerner,beine=beine,kopf=kopf,bart=bart,links=links,rechts=rechts)
MALEN=True
def roh(which=None): return sum([pickle.load(open(f'{CACHE}/{k}.pkl','rb')) for k in(which or [g for g in GROUPS if g[-1]!='P'])],[])
def malen(P):
    import farbe; farbe.BL=''; farbe.FUR|={'zott'}; farbe.TUCH|={'rolle','aermelW'}; farbe.LED|={'kappe','unter','riemenK','geschirr'}; farbe.malen(P,SHEET,CX[:3],ROW,fit=(1.,ROW,list(CX[:3])),staerke=.8); farbe_nach(P); return P
def farbe_nach(P):
    for p in P:
        q=px(p)
        if p.name in('stiefel','hose','horn','unter'):       # light cracks of old leather and horn, as painted
            k=np.maximum(np.clip(1-np.abs(noise(q*[1,1,.8],.06,5))/.055,0,1),np.clip(1-np.abs(noise(q,.09,15))/.06,0,1))*np.clip(.4+noise(q,.03,8)*2,0,1)+.45*np.clip(p.curv(3)*9-.55,0,1)*(p.name!='horn'); k=np.clip(k,0,1); a={'stiefel':.62,'hose':.3,'horn':.35,'unter':.3}[p.name]; p.col=lerp(p.col,hexc('#a87f58')+0*p.col,(a*k)[:,None])
        if hasattr(p,'ton'): n,m,sd=p.lk; p.col=np.clip(p.col*np.repeat(np.clip(p.ton,.55,1.5),m*sd)[:,None],0,1)
def load(which=None): P=roh(which); return malen(P) if MALEN and which is None else P
def load_pose():
    P=roh(['kragen','leib','rock','unter','platten','gurte','koecher','last','hoerner','beine','kopf','bart','links','armeP','aermelP','rechtsP']+['arme','aermel']); L=[];
    n=len(roh(['arme']))+len(roh(['aermel'])); return malen(P[:-n]+[p for p in P[-n:] if p.bone[-1]!='R'])
if __name__=='__main__': sys.modules['batur']=sys.modules['__main__']; build(sys.modules['__main__'])
