"""Bronzehorn mask warrior after bilder/v4/ember/paulo-entwuerfe/krieger-2b.png. python krieger.py [part ...] builds and caches parts"""
from bk import *
def key(*a):
    from tracht import key as k; return k(*a)
ROW=898;TOPR=50;WF=420;WS=300;CX=(236,578,930,1337);SHEET='krieger-2b.png'
CACHE=os.environ.get('CACHE','kcache')
MAN=Robe([(34,684),(56,655),(68,610),(76,560),(82,500),(84,440)],[(42,690),(86,664),(120,624),(143,568),(159,513),(172,460),(180,410)],[(44,694),(84,662),(104,610),(113,540),(118,470),(122,380),(125,300),(127,220)],-4)
LONG=Robe([(34,680),(60,640),(74,560),(80,440),(82,300)],[(38,684),(80,656),(110,614),(129,563),(141,508),(152,450),(161,370),(167,290),(170,200)],[(40,688),(79,656),(99,605),(107,540),(112,470),(117,380),(123,300),(130,190)],-4)
SK=Robe([(64,508),(72,470),(80,400),(86,320),(92,200)],[(80,508),(87,470),(103,400),(120,320),(141,200)],[(58,508),(66,470),(74,400),(80,320),(88,200)],12,.9)
TOP=Robe([(66,560),(70,520),(68,480),(74,430)],[(88,560),(84,520),(85,480),(94,430)],[(60,560),(58,520),(60,480),(66,430)],12,.9)
S_=lambda a,b,x:sst(a,b,x)
def stair(u,v,cell,tri,lo=0):
    """line of square steps that follows row tri(col); u,v in px -> True on the line"""
    c=np.floor(u/cell); r=np.floor(v/cell); a,b=tri(c),tri(c+1); return (r>=np.minimum(a,b))&(r<=np.maximum(a,b)-(a!=b)*0)
def warp(P,ph,L,s): return .9*noise(P,.35,s),.9*noise(P,.35,s+1)
def pattern_mantle(P,ph,L,H):
    """cream signs: stepped V on the back, running steps over the arms, border line; stepped edges wobble a little like weaving"""
    a=np.abs(((ph+np.pi)%(2*np.pi))-np.pi); b=np.pi-a; w0,w1=warp(P,ph,L,61); y=P[...,1]+w0; z=P[...,2]+w1; e=H-L; back=b<1.12
    ay=np.abs(y); V_=stair(ay+4,z-392-ay*.05,17,lambda c:np.clip(c,0,8)) & (ay<160)
    arc=(a-np.pi/2)*150+w0; f=stair(arc+300,e+w1-30,15,lambda c:np.abs((c%6)-3)); side=(a>.52)&(a<1.80)&f
    return np.where(b<1.25,V_,side)
def pattern_long(P,ph,L,H):
    w0,w1=warp(P,ph,L,71); e=H-L+w1; b=np.abs(((ph+np.pi)%(2*np.pi))-np.pi); b=np.pi-b; u=b*150+w0; return stair(u+4,e-26,19,lambda c:np.abs(((c+4)%8)-4))&(b<1.35)
def weave(P,ph,L,s=0): return .32*np.sin(L*1.7+1.2*noise(P,.08,s))*np.sin(ph*230+np.floor(L*.54)*np.pi)+.9*noise(P,.13,s+3)+.45*noise(P,.35,s+4)
def folds(P,ph,L,n,s,sharp=.62): q=ph*n+2.2*noise(P*[1,1,.25],.012,s)+.7*noise(P*[1,1,.3],.03,s+2); return np.abs(np.sin(q))**sharp*2-1.2
def zM(P,ph):
    a=np.abs(((ph+np.pi)%(2*np.pi))-np.pi); y=np.abs(P[...,1]); return lerp(np.interp(y,[40,184],[566,470]),318+152*y/184,sst(1.25,2.0,a))
def unter(m):
    """keeps the upper sleeve inside the short cape, so that only the cape shows"""
    q=m.v/K if np.abs(m.v).max()<20 else m.v.copy(); z=q[:,2]; w=np.interp(z,[410,460,513,568,624,664,690],[180,172,159,143,120,86,42])-13; xf=np.interp(z,[440,500,560,610,655],[84,82,76,68,56])-6; f=np.sqrt(np.clip(1-(np.clip(q[:,0]+4,-200,200)/np.maximum(xf,20))**2,.10,1)); lim=w*f; y=np.abs(q[:,1]); on=sst(470,505,z); ny=np.minimum(y,lim); q[:,1]=np.sign(q[:,1])*lerp(y,ny,on); m.v=q*K if np.abs(m.v).max()<20 else q; return m
def hemM(ph): return solve(MAN,ph,zM)
def grid(R,y0,hem,nu,nv,L0=0.,phm=None):
    u=np.linspace(0,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; ph=lerp(.5,2*np.pi-.5,u)+0*v
    for _ in range(8): H=hem(ph); L=lerp(L0,H,v); m=R.phi(y0,L) if phm is None else phm(L); ph=lerp(m,2*np.pi-m,u)
    return ph,L,hem(ph)
def mantle(q=None):
    R0=True
    q=q or V; ph,L,H=grid(MAN,40,hemM,int(1150/q),int(560/q),24.); P=MAN.at(ph,L); N=nor(P); cr=pattern_mantle(P,ph,L,H)
    t=S_(90,330,L); d=folds(P,ph,L,8.5,11)*(1.2+6.2*t)+folds(P,ph,L,19,14)*1.6*t+2.2*noise(P,.02,5); from scipy.ndimage import gaussian_filter
    c=gaussian_filter(cr.astype(float),1.6/q); d=d+knit(P,ph*120,L)+.4*noise(P,.3,2)+1.7*c; ed=S_(17,12,H-L)
    d=d+2.2*ed; c=np.maximum(c,ed); col=lerp(CLOTH*(1+.3*noise(P,.12,8)+.45*knit(P,ph*(120 if R0 else 140),L))[...,None],CREAM*.74*(1+.15*noise(P*[1,1,2],.4,4)+.25*knit(P,ph*(120 if R0 else 140),L))[...,None],c[...,None]); M=cloth(P,N,5.,d,col,1-c,'chest','cape'); Q=P+N*d[...,None]
    out=[M]; C=Q[:,-1]; dn=nrm(Q[:,-1]-Q[:,-6]); out+=fringe(C,N[:,-1],dn,13,2.5,'chest','trimM',31,2,.55,.30,col=CREAM)
    return out
def hemL(ph): b=np.abs(ph-np.pi); return np.interp(b,[0,.22,.6,1.,1.35,1.7],[LONG.len(2,176),LONG.len(2,192),LONG.len(2,226),.5*LONG.len(2,246)+.5*LONG.len(1,246),LONG.len(1,264),LONG.len(1,284)])
def longcape():
    R0=False
    q=V; ph,L,H=grid(LONG,None,hemL,int(900/q),int(640/q),70.,lambda L:np.interp(L,[70,200,330,500],[1.75,1.72,1.66,1.62])); P=LONG.at(ph,L); N=nor(P); cr=pattern_long(P,ph,L,H); from scipy.ndimage import gaussian_filter
    t=S_(150,480,L); d=folds(P,ph,L,7.5,31)*(1.+10.5*t)+folds(P,ph,L,17,34)*2.2*t; c=gaussian_filter(cr.astype(float),1.6/q); d=d+knit(P,ph*140,L)+.4*noise(P,.3,2)+1.7*c; col=lerp(CLOTH*(1+.3*noise(P,.12,8)+.45*knit(P,ph*(120 if R0 else 140),L))[...,None],CREAM*.74*(1+.15*noise(P*[1,1,2],.4,4)+.25*knit(P,ph*(120 if R0 else 140),L))[...,None],c[...,None]); M=cloth(P,N,5.,d,col,1-c,'chest','lang'); Q=P+N*d[...,None]
    out=[M]; C=Q[:,-1]; dn=nrm(Q[:,-1]-Q[:,-8]); out+=fringe(C,N[:,-1],dn,33,4.6,'chest','trimL',33,4,.5,.45); C=Q[:,-1]; out+=fringe(C,-N[:,-1],dn,29,4.6,'chest','trimL',34,2,.4,.2)
    return out
def collar():
    from tracht import pelz
    hem=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.5,1.,1.57,2.2,2.7,3.0,np.pi],[92,94,98,104,124,156,192,200]); return pelz(MAN,hem,43,0.,'chest',('collar','furC'),sd=4)[0]
# ---------------- body
WR=A(27,128,408)
def arm_pts(s): return [(A(-6,s*112,602),40,36),(A(-4,s*121,545),40,35),(A(4,s*127,482),40,36),(A(16,s*129,440),29,27),(A(27,s*128,408),21,20)]
def torso_sd(vox):
    g=S3((-85,-125,420),(105,125,706),vox); g.ell((2,0,600),(66,100,70),1); g.ell((8,0,530),(66,84,74),30); g.ell((12,0,478),(72,84,46),24)
    for s in(1,-1): g.ell((40,s*42,592),(36,46,40),20); g.cap((-8,s*30,668),(-8,s*100,625),28,34,20)
    g.cap((0,0,640),(10,0,706),44,38,20); g.cut(lambda P:432-P[:,2]); return g
def body():
    g=torso_sd(V); f=lambda P:leather(P,5,.8)-1.2*np.exp(-(P[:,1]/1.6)**2)*(P[:,0]>0)*(P[:,2]<640); g.band(f); T=g.mesh('tunic','chest',LEA,1,1,rough=.72); T.mott(.35,6); q=px(T); 
    out=[T]
    # crossed red collar with a leather edge
    for s,h in((1,0),(-1,3)):
        t=np.linspace(0,1,120); C=np.stack([0*t+80,s*lerp(34,-6,t**1.2),lerp(672,498,t)],-1); w=np.linspace(-1,1,26); D=nrm(np.stack([0*t,0*t+s*.95,0*t+.25],-1)); G_=C[:,None]+D[:,None]*(w*15)[None,:,None]; F_=G_.reshape(-1,3); X=F_[:,0].copy()
        for _ in range(40): X-=np.clip(g.at(np.c_[X,F_[:,1:]])-(4+h),-5,5)*.8
        G_=np.c_[X,F_[:,1:]].reshape(G_.shape); n=noise(G_,.06,9); G_[...,0]+=1.6*np.sin(w*4+t[:,None]*7)+1.2*n; lt=w*s*(1)<-.62; lt=np.broadcast_to(np.abs(w)>.7,G_.shape[:2]); out.append(sheet(G_*K,4*K,disp=K*1.*lt,col=np.where(lt[...,None],TRIM*.7,CLOTH*(1+.4*noise(G_,.3,3))[...,None]),team=1.-lt,rough=.9,bone='chest',name='kragen'))
    # skirt of the coat: two outer panels, inner apron
    n1,n2=int(620/V),int(330/V)
    for s in(1,-1):
        u=np.linspace(0,1,n1)[:,None]; v=np.linspace(0,1,n2)[None]; L=lerp(0,SK.len(1,250),v)+0*u; y0=lerp(30,56,v); a0=SK.phi(y0,L); ph=lerp(a0,np.pi-.03,u); P=SK.at(ph*s,L); N=nor(P,(12,0)); t=S_(30,280,L); ef=(ph-a0)*110; eb=L[:,-1:]-L; r=folds(P,ph,L,5.5,51)*6.*t*S_(20,70,ef)+4*t*S_(30,0,ef)+leather(P,7,.8)
        bd=((np.abs(ef-14)<2.)|(np.abs(ef-4)<1.8))&(eb>20)|((np.abs(eb-24)<1.8)|(np.abs(eb-44)<1.8))&(ef>4); zz=(np.abs(np.abs(((ef*0+eb)%14)-7)-(ef-6)*.95)<1.3)&(ef>5)&(ef<13)&(eb>46)|(key(ph*118+300,eb-26.5,16/7.)>.5)&(ef>17); b=(bd|zz).astype(float); from scipy.ndimage import gaussian_filter
        b=gaussian_filter(b,.8/V); r=r+1.6*b; col=lerp(LEA*(1+.5*noise(P,.07,7)+.3*noise(P,.4,8))[...,None],TRIM,b[...,None]); Q=P+N*r[...,None]; p=cloth(P,N,6,r,col,0,'hips','rock',.75); out.append(p); dn=nrm(Q[:,-1]-Q[:,-6]); out+=fringe(Q[:,-1],N[:,-1],dn,24,3.8,'hips','trimR',90+s,3,.5,.4)
        # pocket flap
        uu=np.linspace(0,1,70)[:,None]; vv=np.linspace(0,1,120)[None]; Lp=lerp(8,118,vv)+0*uu; ph=lerp(.62,1.18,uu)-.05*vv; Lp=Lp-lerp(0,26,uu)*vv; P2=SK.at(ph,Lp); N2=nor(P2,(12,0)); ed=np.minimum(np.minimum(uu,1-uu)*65,(1-vv)*110); bb=S_(3.,4.,ed)*S_(8.5,7.5,ed); rr=9+7*S_(20,120,Lp)+leather(P2,17,.6)+1.5*bb; out.append(cloth(P2 if s>0 else P2,N2,5,rr,lerp(LEA*1.15,TRIM,bb[...,None]),0,'hips','tasche',.7) if s>0 else cloth(P2*[1,-1,1],N2*[1,-1,1],5,rr,lerp(LEA*1.15,TRIM,bb[...,None]),0,'hips','tasche',.7)); Q2=(P2+N2*(rr+3)[...,None])*[1,s,1]
        for i in(14,35,56): out.append(rivet(Q2[i,112],N2[i,112]*[1,s,1],2.2,'hips'))
        for j in(20,55,90): out.append(rivet(Q2[6,j],N2[6,j]*[1,s,1],2.2,'hips'))
    u=np.linspace(-1,1,int(260/V))[:,None]; v=np.linspace(0,1,n2)[None]; L=lerp(0,SK.len(0,262),v)+0*u; y=u*lerp(46,72,v); ph=np.sign(y)*SK.phi(np.abs(y),L); P=SK.at(ph,L); N=nor(P,(12,0)); eb=L[:,-1:]-L; pt=(y>4)&(y<56)&(eb>16)&(eb<92); c=stair(y-30+92,eb-46,9.2,lambda c:3-np.abs((c%6)-3))&(np.abs(y-30)<24); ln=((np.abs(eb-24)<2)|(np.abs(eb-32)<2)|(np.abs(eb-90)<2.5))&pt; b=(c|ln)&pt; r=-7+leather(P,27,.8)+1.6*b+.8*pt; col=np.where(b[...,None],CREAM*.75,np.where(pt[...,None],hexc('#4a1a18'),LEA*(1+.4*noise(P,.07,7))[...,None])); out.append(cloth(P,N,5,r,col,0,'hips','schurz',.75)); Q=P+N*r[...,None]; out+=fringe(Q[:,-1],N[:,-1],nrm(Q[:,-1]-Q[:,-6]),16,3.2,'hips','trimR',95,2,.6,.3)
    return out
def girdle():
    out=[]; from scipy.ndimage import gaussian_filter
    def wrap(z0,z1,off,sd,n=int(900/V),col=CLOTH,team=1.,name='sash',tilt=0.,amp=2.6,k=5):
        a=np.linspace(-np.pi,np.pi,n)[:,None]; v=np.linspace(0,1,int(90/V))[None]; z=lerp(z1,z0,v)+tilt*np.sin(a)+4*np.sin(a*2+sd)*(tilt!=0); L=np.interp(-z,-TOP.p[1][1][:,1],TOP.p[1][0]); P=TOP.at(a+0*v,L); N=nor(P,(12,0)); w=(z1-z0); q=(v-.5)*w; f=np.abs(np.sin(q*np.pi/w*k*.5*(1+.25*noise(P,.012,sd))+1.6*noise(P*[1,1,.4],.02,sd+3)))**.6; d=off+amp*f*2+3*np.sqrt(np.clip(1-(2*v-1)**2,0,1))+.5*noise(P,.3,sd+4); return cloth(P,N,5,d,col*(.7+.5*f+.3*noise(P,.4,3))[...,None] if name=='sash' else col,team,'hips',name)
    out.append(wrap(474,520,4,3)); out.append(wrap(462,482,7,8,tilt=0.1,k=3)); out.append(wrap(440,462,6,14,tilt=16,k=3))
    # leather belt over the cloth and the buckle
    a=np.linspace(-np.pi,np.pi,int(900/V))[:,None]; v=np.linspace(-1,1,16)[None]; z=495+v*7; L=np.interp(-z,-TOP.p[1][1][:,1],TOP.p[1][0]); P=TOP.at(a+0*v,L); N=nor(P,(12,0)); e=np.abs(v)>.75; out.append(cloth(P,N,5,14+1.*e+leather(P,3,.4),np.where(np.broadcast_to(e,P.shape[:2])[...,None],TRIM,LEA),0,'hips','gurt',.6))
    fx=TOP.at(np.array([0.]),np.array([TOP.len(0,494)]))[0]; c=A(fx[0]+22,7,495); m=lambda u,v:1.5*sum((v*13<(-9+4.6*k))&(np.abs(u)*20<(16.5-4.6*k))&(v>-.8) for k in range(1,4))+3.6*S_(.86,.91,np.maximum(np.abs(u),np.abs(v)))+.5*noise(np.stack([u*20,v*14,0*u],-1),.3,4); out.append(plate(c,(0,1,0),(0,0,1),27,20,7,'hips','schnalle',m))
    for y,z in((-23,16),(23,16),(-23,-16),(23,-16)): out.append(rivet(c+A(7,y,z),(1,0,0),2.2,'hips'))
    # hanging sash with bronze clip and tassels
    def tail(y0,w0,w1,z0,z1,x_off,sd,frn=True,sw=0.):
        u=np.linspace(-1,1,int(90/V)+6)[:,None]; v=np.linspace(0,1,int((z0-z1)/V)+4)[None]; z=lerp(z0,z1,v); L=np.interp(-z,-SK.p[0][1][:,1],SK.p[0][0]); y=y0+sw*v+u*lerp(w0,w1,v**.6); ph=np.sign(y)*SK.phi(np.abs(y),L+0*u); P=SK.at(ph,L+0*u); N=nor(P,(12,0)); d=x_off+4.4*np.sin(u*5.6+2.2*noise(P*[1,1,.3],.025,sd)+sd)*(.35+.65*v)+3.2*noise(P,.022,sd)*v+5*np.sin(v*5.5+sd)*v+.5*noise(P,.4,sd+3); p=cloth(P,N,4.5,d,CLOTH*(1+.3*noise(P,.3,sd))[...,None]*(1+.25*np.sin(u*6.5))[...,None],1,'skirtF','zunge'); r=[p]
        if frn: Q=P+N*d[...,None]; r+=fringe(Q[:,-1],N[:,-1],np.tile(A(0,0,-1.),(len(Q),1)),26,3.2,'skirtF','quaste',sd,2,.6,.1,col=CREAM)
        return r,P+N*d[...,None],N
    r,Q,N=tail(-13,15,19,470,206,9,3,True,9); out+=r; r,_,_=tail(-22,13,18,472,262,4,9,True,-26); out+=r
    j=int(Q.shape[1]*.71); out.append(plate(Q[len(Q)//2,j]+A(4,0,0),(0,1,0),nrm(Q[0,j-8]-Q[0,j+8]),18,7.5,5,'skirtF','spange',lambda u,v:2*S_(.72,.82,np.maximum(np.abs(u),np.abs(v)))+.4*noise(np.stack([u*20,v*9,0*u],-1),.3,1))); [out.append(rivet(Q[len(Q)//2,j]+A(8,y,0),(1,0,0),1.8,'skirtF')) for y in(-9,0,9)]
    fx=lambda z:float(SK.at(np.array([0.]),np.array([SK.len(0,z)]))[0,0])
    out+=cord([(fx(466)+12,-46,472),(fx(430)+8,-50,430),(fx(400)+9,-51,398)],4.6,'skirtF','kordel',CREAM,ply=3); out.append(drop((fx(396)+9,-51,398),40,12,'skirtF')); out.append(sleeve((fx(398)+9,-51,402),(0,0,1),6.4,12,'skirtF'))
    out+=cord([(fx(466)+15,2,474),(fx(420)+16,4,420),(fx(330)+16,5,330),(fx(225)+14,5,214)],3.4,'skirtF','kordel',CREAM,ply=3); out.append(sleeve((fx(416)+17,4.5,418),(0,0,1),6.,11,'skirtF')); out.append(ball((fx(402)+17,4.5,400),10.5,'skirtF',AMB,'amber',20,0,.13,np.diag([1,1,1.2]),.6)); out.append(sleeve((fx(382)+17,4.5,384),(0,0,1),5.4,7,'skirtF')); out+=fringe(np.array([[fx(214)+14,2,212],[fx(214)+14,8,212.]]),np.tile(A(1,0,0.),(2,1)),np.tile(A(0,0,-1.),(2,1)),22,3.,'skirtF','quaste',12,3,1.2,.1,col=CREAM)
    # amber and bone on the chest
    for y,z,l,kind in((-38,556,34,0),(38,552,24,1)):
        g=torso_sd(6.); x=70.; 
        for _ in range(30): x-=float(np.clip(g.at(np.array([[x,y,z-12]]))[0]-9,-5,5))*.8
        out+=cord([(x-3,y*.9,z+48),(x+1,y,z+20),(x+2,y,z)],1.8,'chest','kordel',TRIM); out.append(ball((x+2,y,z+3),3.4,'chest',AMB,'amber',10,0,.2,None,.4)); out.append(drop((x+2,y,z-2),l*1.25,8. if kind else 5.5,'chest',AMB if kind else BONE,.5 if kind else 0,'amber' if kind else 'knochen'))
    return out
def arms():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); w=p[-1][0]; g=S3(w+A(-90,-62,20),w+A(45,62,245),V); g.limb(p[:4],14); g.band(lambda P:2.6*np.abs(np.sin(P[:,2]*.11+2.*noise(P,.03,n=='L')+P[:,0]*.03))**.6*S_(600,520,P[:,2])+1.6*noise(P,.06,4)+.5*noise(P,.35,5),10); g.cut(lambda P:(476-P[:,2])); a=g.mesh('aermel','arm'+n,CLOTH,1,1,rough=.92,team=1.); a.col=a.col*(1+.35*noise(px(a),.2,3))[:,None]; out.append(unter(a))
        c0=lerp(p[2][0],p[3][0],.55); ax=nrm(p[4][0]-p[2][0]); t=np.linspace(0,2*np.pi,90); M=axis(-ax); C=c0+A(0,0,22)+(M[:,1]*np.cos(t)[:,None]+M[:,2]*np.sin(t)[:,None])*33; Nn=nrm(C-c0-A(0,0,22)); out+=fringe(C,Nn,np.tile(ax,(90,1)),24,4.3,'fore'+n,'furA',40+s,4,.55,.42)
        g=S3(w+A(-40,-40,-4),w+A(28,40,62),V*.7); g.limb([(p[3][0]+A(-2,0,14),27,26),(p[4][0]+A(0,0,-1),21.5,20.5)],4); g.band(lambda P:leather(P,33,.8)); b=g.mesh('schiene','fore'+n,LEA,1,1,rough=.7); b.mott(.4,8); out.append(b)
        from tracht import rohr
        e0=lerp(p[3][0],w,-.05)+A(-2,0,8); e1=lerp(p[3][0],w,.92); Lb=np.linalg.norm(e1-e0)
        def bn(t_,a_,L_): kk=key(a_*27+200,(.86-t_)*Lb,Lb*.72/7.)*(np.abs(a_)<2.35); return 1.5*kk+1.3*(S_(.07,.05,t_)+S_(.93,.95,t_))-.9*np.exp(-((np.abs(a_)-2.6)/.05)**2)+.8*leather(np.stack([np.cos(a_)*27,np.sin(a_)*27,t_*L_+s*55],-1),s+3,.8)
        def bc(t_,a_,c_): kk=key(a_*27+200,(.86-t_)*Lb,Lb*.72/7.)*(np.abs(a_)<2.35); r_=np.maximum(kk,S_(.07,.05,t_)+S_(.93,.95,t_))[...,None]; return lerp(LEA*(1+.4*noise(np.stack([np.cos(a_)*27,np.sin(a_)*27,t_*30+s*55],-1),.08,7))[...,None],hexc('#a8855a'),r_)
        out.append(rohr([(e0,29),(e1,24.5)],'fore'+n,'schiene',bn,LEA,0.,.7,m=200,cf=bc,n=90))
        for h,rr,hh in((5,24.5,5),):
            c=lerp(w,p[3][0],h/33); tt=np.linspace(-1,1,20); out.append(tube((c-ax*(tt*hh/2)[:,None])*K,lambda q,rr=rr,hh=hh:K*(rr+(1.8*np.sqrt(np.clip(1-(2*q-1)**2,0,1)) if hh<6 else .6)),n=20,m=72,raw=True,disp=(lambda t_,aa:K*.9*(np.abs(np.sin(aa*7))>.45)*(np.abs(t_-.5)<.33)) if hh>6 else None,col=BRZ if hh<6 else BRZ*.7,metal=.95,rough=.35,bone='fore'+n,name='reif'))
        h=hand(w,s,V*.45,True,.9); m=h.mesh('hand','hand'+n,SKIN,1,1,rough=.6); q=px(m); m.col=m.col*(1+.25*noise(q,.08,2)+.12*noise(q,.4,3))[:,None]; out.append(m)
    return out
def leg_sd(s,vox): 
    g=S3((-72,s*85-72,118),(72,s*85+72,430),vox); g.limb([(A(6,s*44,400),62,42),(A(4,s*66,300),58,46),(A(2,s*80,218),56,50),(A(0,s*85,182),56,50),(A(-2,s*88,156),41,37),(A(-3,s*89,132),35,32)],12); return g
def legs():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        g=leg_sd(s,V); 
        def f(P): z=P[:,2]; a=np.arctan2(P[:,1]-s*85,P[:,0]); return 4.2*(np.abs(np.sin((z-150)*.075+1.4*np.cos(a*2+s)+1.5*noise(P,.02,7)))**.55-.6)*S_(300,220,z)+2.6*np.sin(a*9+2*noise(P,.03,9))*S_(195,150,z)+leather(P,13,.7)
        g.band(f,14); g.cut(lambda P:126-P[:,2]); p=g.mesh('hose','shin'+n,hexc('#2b211d'),1,1,rough=.85); p.mott(.4,7); out.append(p)
        # boot: shaft, foot, toe cap, straps, sole. toes turn out a little
        R=rot('z',s*7); o=A(-3,s*98,0); g=S3((-60,s*98-62,0),(108,s*98+62,152),V*.8); q=lambda x,y,z:o+R@A(x,y,z)
        g.limb([(A(-3,s*89,146),40,36),(A(-4,s*91,118),38,33),(A(-4,s*96,84),33,29),(A(-4,s*98,58),30,27.5),(q(-2,0,34),31,27)],10); g.ell(q(-10,0,26),(30,25,24),12); g.cap(q(2,0,36),q(44,0,25),25,21,18,.86); g.ell(q(55,s*1.5,18),(29,27,16),18); 
        for z,k in((66,3.4),(56,3.),(76,2.6)): t=np.linspace(0,2*np.pi,13); [g.cap(q(-2+30*np.cos(a),29*np.sin(a),z+3*np.sin(a+z)),q(-2+30*np.cos(b),29*np.sin(b),z+3*np.sin(b+z)),k,k,6) for a,b in zip(t[:-1],t[1:])]
        def f(P):
            L=(P-o)@R; e=np.abs(L[:,0]-38-.10*L[:,1]**2*.12)<2.; seam=np.exp(-((L[:,1]*s-0)/1.6)**2)*(P[:,2]>80)*(L[:,0]>0); return leather(P,23,.9)+1.6*S_(37,40,L[:,0]+.012*L[:,1]**2)*(P[:,2]<52)-1.3*seam+1.2*S_(-14,-17,L[:,0]-.0*L[:,1])*(P[:,2]<56)
        g.band(f); g.cut(lambda P:np.maximum(9-P[:,2],P[:,2]-143)); p=g.mesh('stiefel','foot'+n,LEA,1,1,rough=.66); Lp=(px(p)-o)@R; p.mott(.45,9); p.col=lerp(p.col,TRIM*.7,(.28*S_(37,42,Lp[:,0]+.012*Lp[:,1]**2)*(Lp[:,2]<52))[:,None]); out.append(p)
        g=S3((-60,s*98-62,-2),(112,s*98+62,20),V*.6); g.ell(q(-10,0,6),(34,29,26),1); g.ell(q(54,s*1.5,6),(37,34,26),1); g.cap(q(-10,0,6),q(54,0,6),27,30,12); g.cut(lambda P:np.maximum(np.maximum(-P[:,2],P[:,2]-12.5),np.minimum(5-P[:,2],8-np.abs((P-o)@R[:,0]-17)))); g.band(lambda P:.5*np.sin(P[:,2]*1.2)+.5*noise(P,.2,3)); so=g.mesh('sohle','foot'+n,hexc('#5a3c25'),1,1,rough=.8); out.append(so)
        fs=foot=S3((-60,s*98-62,0),(108,s*98+62,152),2.5); fs.limb([(A(-4,s*96,84),33,29),(A(-4,s*98,58),30,27.5),(q(-2,0,34),31,27)],10); fs.ell(q(-10,0,26),(30,25,24),12); fs.cap(q(2,0,36),q(44,0,25),25,21,18,.86)
        for base,tilt in(((14,46),.55),((-6,100),0)):
            if tilt==0: continue
            a=np.linspace(-2.2,2.2,90); D=np.stack([np.cos(a)*.35+.15,np.sin(a),0*a+.75*np.cos(a*.6)],-1); c=q(base[0],0,14); X=np.array([c+R@d*60 for d in nrm(D)]); X=fs.snap(X,3.); T=nrm(np.gradient(X,axis=0)); Nn=fs.grad(X); W=np.cross(T,Nn); w_=np.linspace(-1,1,9); G_=X[:,None]+W[:,None]*(w_*6.5)[None,:,None]; ns=np.broadcast_to(Nn[:,None],G_.shape); out.append(cloth(G_,ns,3.5,.6*(np.abs(w_)>.7)[None]+0*G_[...,0],np.where((np.abs(w_)>.7)[None,:,None],TRIM,LEA*1.2)+0*G_,0,'foot'+n,'riemen',.6)); [out.append(rivet(X[i]+Nn[i]*2,Nn[i],2.4,'foot'+n)) for i in(20,45,70)]
        t=np.linspace(0,2*np.pi,90); C=np.stack([-3+50*np.cos(t),s*87+45*np.sin(t),0*t+152],-1); out+=fringe(C,nrm(np.stack([np.cos(t),np.sin(t),0*t],-1)),np.tile(A(0,0,-1.),(90,1)),25,4.2,'shin'+n,'furB',50+s,4,.55,.40)
    return out
# ---------------- head
def pol(pts,X,Z,sc=4,m=12):
    P=np.array(pts,float); lo=P.min(0)-m; hi=P.max(0)+m; im=Image.new('L',tuple(((hi-lo)*sc).astype(int)),0); ImageDraw.Draw(im).polygon([tuple((q-lo)*sc) for q in P],fill=255); M=np.asarray(im)>127; D=((distance_transform_edt(~M)-distance_transform_edt(M))/sc).astype(F); return map_coordinates(D,[(Z-lo[1])*sc,(X-lo[0])*sc],order=1,mode='nearest')
MZ=lambda z:np.interp(z,[650,668,690,712,732,748,762],[21.5,22.5,20,16.5,13.5,13,12])
def mask_sd(vox):
    from scipy.ndimage import gaussian_filter
    g=S3((8,-50,644),(130,50,786),vox); X,Y,Z=np.meshgrid(*g.ax,indexing='ij'); ay=np.abs(Y)
    hw=np.interp(Z,[680,690,703,720,736,750,765,778],[27,31,35,38,40,40.5,39,36.5]); xf=np.interp(Z,[680,700,725,745,778],[86,80,74,75,69]); r=np.sqrt(((X-16)/(xf-16))**2+(np.abs(Y)/44.5)**2.4); plate_=(r-1)*44.; plate_=smax(plate_,ay-hw,5); plate_=smax(plate_,Z-777+ay**2*.0022,4); plate_=smax(plate_,684-Z-.25*ay,4)
    b=pol([(40,762),(69,762),(75,749),(94,722),(120,690),(121.5,664),(114,655),(88,652),(66,668),(48,700)],X,Z); beam=smax(b,(ay-MZ(Z))*.97,2.5); beam=smax(beam,(ay+(X-(75+(749-Z)*.78))*1.-MZ(Z)+1.5)*.7,1.2)      # chamfered edges of the nose bridge
    brow=np.sqrt(((X-63)/9)**2+((ay-19)/16)**2+((Z-749+.10*ay)/6.5)**2)*6.5-6.5; g.d=smin(smin(plate_,beam,4),brow.astype(F),7).astype(F)
    out=g.d.copy(); inn=out+5.5; g.d=smax(g.d,-inn,1.5); back=(20+(735-Z).clip(0)*.38)-X; g.d=smax(g.d,back.astype(F),1.5)
    for s in(1,-1):
        g.ell((60,s*33,714),(19,6.6,6.5),11); g.ell((94,s*25.5,732.5),(28,16.5,14),4,op='-'); g.cap((45,s*20,732),(90,s*25,732),8.2,9.6,1.5,1.,op='-'); g.cap((45,s*15,731.5),(90,s*20,731.5),6.,7.4,1.5,op='-'); g.cap((45,s*25,733),(90,s*29.5,733),6.,7.2,1.5,op='-')
        g.cap((104,s*9.5,679),(130,s*10,680),4.9,5.6,1.2,op='-')
    def carve(P):
        x,y,z=P.T; ay=np.abs(y); gr=noise(P*[1,1,.12]+A(0,0,0),.55,3); chip=np.round(noise(P*[1,1,.5],.07,5)*2.5+.5*noise(P,.03,6))/2.5; cr=np.exp(-((y-1.2-1.5*noise(P*[0,0,1],.05,7))/.75)**2)*(x>60)*1.6+np.exp(-((ay-29+5*noise(P*[0,0,1],.04,int(3)))/.7)**2)*(z<722)*(noise(P,.03,17)>-.1)*1.3; ch=chev(y,z)*(x>50)
        return (.45*gr+.60*chip-1.15*cr-.8*ch-.9*np.clip(1-np.abs(noise(np.stack([P[:,0]*.7+P[:,2]*.46,P[:,1],P[:,2]*.05],-1),.16,41))*13,0,1)*(noise(P,.03,42)>.0))*(x>14)
    g.d=gaussian_filter(g.d,.8); g.band(carve,6); return g
def chev(y,z):
    """two stepped V signs on the forehead"""
    ay=np.abs(y)+.0; c=np.floor(ay/3.1); o=0
    for z0,n in((757,5),(747.5,6)): b=z0+c*3.1*.85; o=o+((z>b-3)&(z<b+3.2)&(c<n))
    return np.clip(o,0,1)
def head_sd(vox):
    g=S3((-62,-58,628),(82,58,800),vox); g.ell((0,0,738),(52,42,54),1); g.ell((16,0,702),(34,26,32),18); g.cap((-6,0,700),(-4,0,630),35,40,14); g.ell((40,0,722),(16,24,26),12); g.cap((54,0,735),(62,0,716),5,8,8)
    for s in(1,-1): g.ell((47,s*20,747),(12,15,6),7); g.ell((57,s*20,735),(12,11.5,7.5),4,op='-')
    return g
def head():
    g=head_sd(V*.7); g.band(lambda P:.3*grain(P,5)); m=g.mesh('kopf','head',SKIN*.9,1,1,rough=.6); out=[m]
    for s in(1,-1):
        c=A(56,s*21,733.5); n=30; a=np.linspace(0,np.pi,n); b=np.linspace(0,2*np.pi,2*n,endpoint=False); aa,bb=np.meshgrid(a,b,indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3); p=Part((c+D*9.5)*K,grid_f(n,2*n,False,True),hexc('#a89a84'),rough=.12,glow=.04,bone='head',name='auge').orient(); q=aa.ravel(); p.col=np.where((q<.50)[:,None],hexc('#6a3a14')*1.2,p.col); p.col[q<.24]=.004; p.col[(q>.46)&(q<.54)]*=.35; out.append(p)
        for z0,ro in((1,.28),(-1,-.30)):      # lids
            t=np.linspace(-1.05,1.05,40); w=np.linspace(0,1,10); G_=np.stack([np.array([[np.cos(tt)*np.cos(e_),np.sin(tt),z0*np.sin(e_)] for e_ in lerp((.34 if z0>0 else .42)*np.cos(tt*1.35).clip(0)+.02,1.35,w)]) for tt in t]); out.append(sheet((c+nrm(G_)*10.8)*K,1.6*K,col=SKIN*.85,rough=.55,bone='head',name='lid',c=c*K))
    return out
def mask():
    g=mask_sd(V*.36); m=g.mesh('maske','head',WOOD,1,1,rough=.62); q=px(m); gr=noise(q*[1,1,.10],.5,3); m.col=m.col*(1+.22*gr+.22*noise(q,.05,9)+.12*noise(q*[1,1,.2],1.2,4))[:,None]; N=m.normals(); ins=(N[:,0]<-.2); c=m.curv(3); fl=noise(q,.035,21); so=np.exp(-(((np.abs(q[:,1])-25.5)/19)**2+((q[:,2]-732)/17)**2)**2); m.col=m.col*(1-.30*np.clip(fl*2.2,0,1)[:,None]*A(.7,1,1.35))*(1-.24*so[:,None]*A(.8,1,1.15)); m.rough=np.clip(np.zeros(len(m.v))+.60+.16*fl-.12*np.clip(c*3,0,1),.35,.9); m.col=m.col*(1-np.clip(-c*6,0,1)*.72)[:,None]*(1+np.clip(c*3,0,1)*.35)[:,None]
    ch=chev(q[:,1],q[:,2])*(q[:,0]>50)*(N[:,0]>.2)*(noise(q,.25,8)>-.95); m.col=lerp(m.col,hexc('#a3201a'),ch[:,None]*.96); m.col=np.where((ins)[:,None],m.col*.22,m.col); nose=(np.hypot(np.abs(q[:,1])-9.7,q[:,2]-679.5)<5.6)&(q[:,0]>100)&(N[:,0]<.6); m.col=np.where(nose[:,None],m.col*.15,m.col); out=[m]
    def on(y,z,o=0.): 
        x=130.
        for _ in range(70): x-=float(np.clip(g.at(np.array([[x,y,z]]))[0]-o,-3,4))*.8
        P=np.array([[x,y,z]]); return P[0],g.grad(P)[0]
    for s in(1,-1):
        for y,z,r in((26,768,2.5),(31,765,2.),(34,718,1.8),(17,662,2.4),(17.5,692,1.9),(8,659,2.)): p,n=on(s*y,z); out.append(rivet(p,n,r,'head','niet'))
        out+=dome(A(25,s*45,744),(.25,s*1.,.05),15.5,'head'); out.append(wire([(27,s*36,744),(24,s*44,744)],5,'head','dome',BRD,8,12,.5,.9))
        tx=[]; 
    # rawhide lacing that holds the mask, runs back under the hair
    for s in(1,-1): out.append(wire([(29,s*38,757),(5,s*50,758),(-25,s*48,756),(-48,s*22,752)],3.2,'head','riemenK',LEA*1.3,50,10,.7,0,0,False,.5))
    return out
def hair():
    rg=np.random.default_rng(6); out=[]; g=S3((-85,-62,650),(78,62,826),V); g.ell((0,0,744),(56,49,56),1); g.ell((-20,0,762),(52,40,44),24); g.ell((-42,0,722),(34,42,60),20)
    g.cut(lambda P:np.maximum(P[:,0]-np.interp(P[:,2],[690,740,772,800],[4,22,50,46]),-99.)); g.band(lambda P:2*noise(P*[.3,1,.6],.12,3),6); b=g.mesh('haarkern','head',HAIR,1,1,rough=.6); out.append(b); base=g
    # locks swept back over the crown
    red=CLOTH*1.0; brown=hexc('#6a4024')
    for lay,(n,r0) in enumerate(((1300,3.6),(1300,2.6),(900,1.7))):
        n=int(n*max(FQ,.5)); y=rg.uniform(-1,1,n); t0=rg.uniform(-.04,.62,n); m=15; t=np.linspace(0,1,m); C=np.zeros((n,m,3)); ln=rg.uniform(.28,.5,n); be=np.radians(y*84)
        for j in range(m):
            u=np.clip(t0+ln*t[j],-.05,1.08); th=np.radians(np.interp(u,[-.05,0,.2,.5,.8,1.08],[12,18,60,108,158,200])); h=np.interp(u,[-.05,0,.12,.3,.5,.75,1.],[70,76,77,73,69,64,60]); C[:,j]=np.stack([-14+h*np.cos(th)*np.cos(be*.92),54*np.sin(be)*np.interp(u,[0,.3,1],[.82,1.,.96]),748+h*np.sin(th)*np.cos(be)-np.maximum(u-.6,0)*60*np.abs(np.sin(be))-np.abs(np.sin(be))*8],-1)
        O=nrm(C-A(-14,0,742)); fl=np.stack([noise(C,.022,31),noise(C,.022,32),noise(C,.03,33)],-1); C=C+fl*(11*t[None,:,None])+O*(1.5+lay*2.2+4*noise(C,.03,35)[...,None]+(t[None]**2*rg.uniform(0,8,(n,1)))[...,None])+(np.sin(t[None]*7+rg.uniform(0,6.28,(n,1)))*3.4*t[None])[...,None]*A(0,1,.4); C[:,0]-=O[:,0]*5
        side=np.abs(y)+.12*noise(C[:,4],.05,8); k=rg.uniform(0,1,n); isr=(side>.42)&(side<.68)&(k<.85); isb=(~isr)&(noise(C[:,3],.05,9)+.5*k>.02); col=np.where(isr[:,None],CLOTH*.9,np.where(isb[:,None],brown,HAIR)); p=sweepn(C,r0*rg.uniform(.6,1.4,n),np.interp(t,[0,.12,.6,.85,1],[.3,1,.9,.5,.04]),'head','haar',col,rg,5,.5,.7,(.7,1.3),O); p.sn=None; del p.sn; p.team=np.repeat(isr,m*5).astype(float); p.rough[:]=.6; out.append(p)
    # long hair down the back over the collar
    from tracht import maehne,Huelle2,pelz
    hem=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.5,1.,1.57,2.2,2.7,3.0,np.pi],[92,94,98,104,124,156,192,200]); PQ=pelz(MAN,hem,43,0.,'chest',('collar','furC'),sd=4)[1:]
    out+=maehne(Huelle2(PQ,(-14,0,742),(60,53,58)),(-10,0,774),64,55,768,0,lambda q:np.interp(q,[0,.6,1.1],[215,185,140]),hexc('#46291a'),von=2.0,eng=.50,oben=False,auf_=3.,wave=5.,sd=9)
    for s in(1,-1): out+=braid([(-94,s*22,690),(-124,s*25,655),(-146,s*24,620),(-156,s*21,590)],[7,7.5,6,4],'head','zopfH'); out.append(sleeve((-134,s*25,642),(-.5,0,-1),9.5,13,'head'))
    # loose dark hair beside the cheeks
    for s in(1,-1):
        n=int(190*max(FQ,.5)); m=12; t=np.linspace(0,1,m); y=rg.uniform(0,1,n); x=rg.uniform(0,1,n); C=np.zeros((n,m,3)); L=rg.uniform(.6,1,n)
        for j in range(m): u=t[j]*L; C[:,j]=np.stack([lerp(22,-30,x)+u*16*(1-x)+2*np.sin(u*8+x*9),s*(lerp(40,49,y)+u*lerp(-6,20,y)),lerp(746,660,u)],-1)
        out.append(sweepn(C,3.6*rg.uniform(.6,1.3,n),np.interp(t,[0,.15,.6,.85,1],[.6,1,.9,.5,.05]),'head','haar',HAIR,rg,5,.6,.6))
    # headband of twisted red cloth around the back
    t=np.linspace(1.75,np.pi*2-1.75,40); C=np.stack([-10+66*np.cos(t),57*np.sin(t),0*t+774+10*np.cos(t)**2],-1); out+=cord(C,6.5,'head','band',CLOTH,26,3,team=1.,rough=.9,m=14)
    # beard
    n=int(420*max(FQ,.5)); a=rg.uniform(-1.15,1.15,n); h=rg.uniform(0,1,n); R=np.stack([30+30*np.cos(a),32*np.sin(a),lerp(700,664,h)],-1); L=rg.uniform(34,62,n)*(1-.35*np.abs(a)); out.append(locks(R,np.stack([np.cos(a)*.35,np.sin(a)*.18,0*a-1],-1)+rg.normal(0,.08,(n,3)),L,3.8*rg.uniform(.6,1.2,n),np.stack([0*a+.05,-np.sin(a)*.25,0*a],-1),'jaw','bart',HAIR,71,5,7,.6,.6,.05))
    # front braids with bronze and bone
    for s in(1,-1):
        pth=[(26,s*44,722),(38,s*43,694),(56,s*38,660),(76,s*34,618),(88,s*30,584),(92,s*28,566)]; out+=braid(pth,[6.5,7.5,9,9,6.5,5],'head','zopfV',up=(1,0,0)); C=spline(np.array(pth,float),200); T=nrm(np.gradient(C,axis=0))
        for i,r,h in((42,9.5,12),(92,12,19),(172,8.5,8)): out.append(sleeve(C[i],T[i],r,h,'head'))
        n=int(80*max(FQ,.6)); an=rg.uniform(0,6.28,n); out.append(locks(C[-4]+np.stack([np.cos(an)*4,np.sin(an)*4,0*an],-1),np.stack([np.cos(an)*.22,np.sin(an)*.22,0*an-1],-1),rg.uniform(26,44,n),3.6*rg.uniform(.6,1.2,n),np.stack([-np.cos(an)*.2,-np.sin(an)*.2,0*an],-1),'head','zopfV',HAIR,int(75+s),5,7,.6,.7,.04)); c=C[150]+A(6,-s*9,0); out+=cord([c+A(0,s*6,18),c+A(1,0,2)],1.6,'head','kordel',TRIM); out.append(drop(c,30,5,'head',BONE,0,'knochen')); out.append(ball(c+A(2,0,-24),2.6,'head',AMB,'amber',8,0,.2,None,.4))
    return out
def hood():
    """lowered fur cap: two thick flaps from the temples to the back"""
    out=[]; rg=np.random.default_rng(8)
    for s in(1,-1):
        g=S3((-125,min(s*20,s*110),618),(30,max(s*20,s*110),782),V*1.3); g.ell((-14,s*55,736),(38,15,32),1,rot('z',s*8)); g.ell((-26,s*44,764),(30,15,16),12); g.ell((-52,s*62,712),(40,20,38),20); g.ell((-76,s*58,684),(30,22,38),18); g.band(lambda P:2.5*noise(P,.06,3),8); out.append(g.mesh('kappe','head',FUR*.75,1,1,rough=.9)); n=int(12000*FQ); d=rg.normal(size=(n,3)); d[:,1]=np.where(rg.uniform(0,1,n)<.75,np.abs(d[:,1])*1.2,-np.abs(d[:,1]))*s; d=nrm(d); R=np.stack([rg.uniform(-100,20,n),0*d[:,0]+s*60,rg.uniform(655,776,n)],-1)+d*32; R=g.snap(R,-1.); N=g.grad(R); ok=N[:,1]*s>-.97; R,N=R[ok],N[ok]; m=len(R); fl=np.tile(A(-.55,s*.12,-.72),(m,1)); fl=nrm(fl-N*(fl*N).sum(1,keepdims=True)); out.append(locks(R,fl+N*.22+A(0,1,.3)*(noise(R,.05,9)[:,None]*.7)+rg.normal(0,.12,(m,3)),30*rg.uniform(.7,1.25,m),1.9*rg.uniform(.65,1.3,m),A(-.1,0,-.2)-N*.15+rg.normal(0,.12,(m,3)),'head','furH',seed=77,curl=.22,seg=8,root=.80,tone=(.88,1.12),N=N))
    return out
def spear():
    """in the sheet's own axes: x = across, z = up, y = thickness; row 17..910, laid through the right hand afterwards"""
    b='itemR'; X0=1594; Z=lambda y:-float(y); out=[]; hw=lambda z:np.interp(-z,[17,40,75,100,112,122],[.3,8.5,17.5,20,13,6]); g=S3((-30,-14,-150),(30,14,-12),V*.5); X,Y,Z_=np.meshgrid(*g.ax,indexing='ij'); w=hw(Z_); t=np.interp(np.abs(X)/np.maximum(w,.3),[0,.12,.2,1],[5.6,4.4,3.4,.5]); g.d=(smax((np.abs(Y)-t)*.9,(np.abs(X)-w)*.8,1.)).astype(F); g.d=np.maximum(g.d,Z_+17).astype(F); g.d=np.maximum(g.d,-122-Z_).astype(F)
    for s in(1,-1): g.limb([(A(s*5,0,-128),7,4),(A(s*15,0,-133),5.5,3.4),(A(s*21,0,-126),4,2.6),(A(s*23,0,-117),.8,.8)],3)
    g.cap((0,0,-118),(0,0,-148),7,9,4); g.band(lambda P:.22*np.round(noise(P,.09,3)*2)/2+.2*noise(P,.4,4),5); m=g.mesh('klinge',b,BRZ,1,1,rough=.36,metal=.95); q=px(m); m.col=m.col*(1+.45*noise(q,.08,5)+.2*noise(q,.3,6))[:,None]; out.append(m)
    ln=np.linspace(150,905,900); C=np.stack([0*ln,0*ln,-ln],-1); p=tube(C*K,7.*K,n=900,m=30,raw=True,disp=lambda t,a:K*(.45*np.sin(a*5+3*np.sin(t*40))+.5*np.sin(a*3+t*90)*np.sin(t*37)),col=hexc('#3d271a'),rough=.7,bone=b,name='schaft'); p.col=p.col*(1+.5*noise(px(p)*[1,1,.08],.5,3))[:,None]; out.append(p)
    def cyl(y0,y1,r,fn=None,col=BRZ,metal=.95,rough=.35,name='zwinge',team=0.): n=int((y1-y0)/.7)+6; q=-np.linspace(y0,y1,n); out.append(tube(np.stack([0*q,0*q,q],-1)*K,lambda t:r*K,n=n,m=60,raw=True,disp=fn,col=col,rough=rough,metal=metal,team=team,bone=b,name=name))
    lip=lambda t,a:K*2.*((t<.12)|(t>.88)); key=lambda t,a:lip(t,a)+K*1.4*(np.abs((t-.5)*5-np.round(2*np.abs(((a/(2*np.pi)*4)%1)*2-1))*.7+.7)<.33)*(np.abs(t-.5)<.36)
    cyl(154,186,10,key); cyl(430,462,9,lip); cyl(612,636,8.4,lambda t,a:K*(.8*np.sin(t*24*3)),CLOTH*.8,0,.85,'wickel',1.); cyl(792,816,8.4,lambda t,a:K*(.8*np.sin(t*24*3)),LEA,0,.8,'wickel'); cyl(138,152,8.6,lambda t,a:K*(.8*np.sin(t*15*3)),LEA,0,.8,'wickel'); cyl(560,600,8.2,lambda t,a:K*(.7*np.sin(t*40*3)),LEA*1.2,0,.8,'wickel'); cyl(852,884,10.5,key); cyl(884,908,9.5,lambda t,a:K*(2.5*np.exp(-((t-.75)/.18)**2)))
    out.append(ball((0,0,-205),11.5,b,AMB,'amber',26,0,.12,np.diag([1,1,1.12]),.6)); cyl(191,196,8.5,None); cyl(215,221,9,lip); rg=np.random.default_rng(3); n=int(150*max(FQ,.6)); a=rg.uniform(0,6.28,n); out.append(locks(np.stack([np.cos(a)*7.5,np.sin(a)*7.5,0*a-222],-1),np.stack([np.cos(a)*.25,np.sin(a)*.25,0*a-1],-1),rg.uniform(48,72,n),3.*rg.uniform(.7,1.2,n),np.stack([-np.cos(a)*.18,-np.sin(a)*.18,0*a],-1),b,'troddel',CLOTH*1.2,4,5,7,.7,.7,.03)); out[-1].team[:]=1.
    mp=lambda r:np.interp(r,[222,905],[132,949])
    for p in out:
        r=-(p.v[:,2]/K); c_=r.mean()
        if p.name=='schaft': p.v[:,2]=-np.interp(r,[150,222,905],[42,132,949])*K
        elif c_<330: q=p.v/K-A(0,0,-222.); p.v=(q*1.27+A(0,0,-132.))*K
        else: p.v[:,2]-=(mp(c_)-c_)*K
    G=grip(A(27,-128,408),-1); R=np.stack([A(0,0,1.),A(0,1.,0),A(1.,0,0)],1); R=R if np.linalg.det(R)>0 else R*[-1,1,1]
    for p in out: p.v=((p.v/K-A(0,0,-500.))@R.T+G)*K
    return out
SCUFF=dict(tunic=.7,rock=.75,tasche=.8,schurz=.4,gurt=.9,schiene=1.,stiefel=1.1,sohle=.7,riemen=.9,hose=.45,schaft=.6)
GROUPS=dict(mantle=mantle,longcape=longcape,collar=collar,body=body,girdle=girdle,arms=arms,legs=legs,head=head,mask=mask,hair=hair,hood=hood,spear=spear)
ZT=((0,60,222,420,520,600,684,900),(0,61,241,450,547,617,694,910))
def strecke(P,J=None):
    from tracht import strecke as st
    g=lambda f:grip(f(WR)*[1,-1,1],-1); return st(P,J,ZT,.965,1.02,10.,(0,0,684),dict(itemR=(g(lambda q:q),g(lambda q:st(q,None,ZT,.965)))) if isinstance(P,list) else ())
MALEN=True
def load(which=None):
    out=[]
    for k in(which or GROUPS): out+=pickle.load(open(f'{CACHE}/{k}.pkl','rb'))
    if which is None and MALEN: import farbe; farbe.malen(out,'krieger-2b.png',CX[:3],ROW,fit=(.98,890.,[228,570,930]))
    from tracht import anlegen_haar
    return anlegen_haar(strecke(out))
def run(k):
    import time; t=time.time(); mod=sys.modules['__main__']
    try:
        P=mod.GROUPS[k]()
        for i,p in enumerate(P):
            if p.name in SCUFF: scuff(p,SCUFF[p.name],i)
    except Exception: import traceback; traceback.print_exc(); return
    import copy as cp_; P=[cp_.copy(p) for p in P]
    for p in P: [delattr(p,q) for q in('put','toimg','P0','L0','lm','eyes','C') if hasattr(p,q)]
    pickle.dump(P,open(f'{mod.CACHE}/{k}.pkl','wb'),4); print(k,len(P),'points',sum(len(p.v) for p in P),'tris',sum(len(p.f)*(p.f.shape[1]-2) for p in P),round(time.time()-t,1),'bad' if not all(np.isfinite(p.v).all() for p in P) else '',flush=True)
def build(mod):
    from multiprocessing import get_context; os.makedirs(mod.CACHE,exist_ok=True)
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,sys.argv[1:] or list(mod.GROUPS),1)
if __name__=='__main__': build(sys.modules['__main__'])
