"""Bronzehorn amber caller after bilder/v4/ember/paulo-entwuerfe/bernsteinruferin.png. 1 px = K m"""
from tracht import *
import sys, haeuptling as HP
ROW=902;TOPR=20;WF=400;WS=290;CX=(228,545,897,1290);SHEET='bernsteinruferin.png'; CACHE='kcache_b'
EY,EZ,SC=kopfort('alte',236,ROW); EX=33.; GRAU=hexc('#8a8580'); WEISS=hexc('#cfc3b2')
MAN=Robe([(36,712),(52,697),(66,670),(72,630),(74,590)],[(40,716),(72,702),(98,670),(110,630),(112,590),(110,550)],[(42,718),(62,704),(76,670),(82,620),(84,570),(84,510)],-4)
COAT=Robe([(40,704),(58,676),(66,600),(72,500),(80,360),(96,150),(106,14)],[(44,708),(88,684),(98,640),(92,560),(94,480),(110,370),(138,190),(168,14)],[(44,708),(64,684),(78,610),(82,500),(94,370),(116,190),(140,14)],-2,.92)
TOP=Robe([(74,620),(78,560),(84,500),(88,440)],[(80,620),(84,560),(92,500),(100,440)],[(52,620),(52,560),(54,500),(58,440)],-2,.9)
WR=A(22,148,446)
def arm_pts(s): return [(A(-4,s*98,656),34,33),(A(-6,s*116,596),32,30),(A(-1,s*132,536),28,25),(A(10,s*143,488),21,19),(A(22,s*148,446),16,14.5)]
SKN=SKIN*A(1.42,1.30,1.22); LB=hexc('#33241c')
def kragenfell():
    hem=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.5,1.,1.57,2.2,2.7,3.0,np.pi],[86,92,106,122,140,160,176,182]); return pelz(MAN,hem,50,0.,'chest',('collar','furC'),n=(12500,12500,9000),l=(33,35,31),r=(2.0,1.5,1.05),lift=(.26,.36,.50),th=14,wav=3.2,curl=.40,down=.20,clump=1.35,sd=8)
def kragen(): return kragenfell()[0]
def muster(P,ph,L,H_):
    """steps that fall from the front edges round the sides to a point on the middle of the back, one row above the other"""
    ds=np.linalg.norm(np.diff(P,axis=0),axis=-1); s=np.cumsum(np.r_[np.zeros((1,P.shape[1])),ds],0); s=np.abs(s-s[len(s)//2]); w0,w1=warp(P,ph,L,61); o=np.zeros(L.shape,bool)
    for i in range(7): o|=stair((s+w0)*1.18,P[...,2]+w1-(446-133*i),20.,lambda c:c)
    return o&(H_-L>20)&(L>20)
def mantel():
    n1,n2=int(1300/V),int(1000/V); u=np.linspace(0,1,n1)[:,None]; v=np.linspace(0,1,n2)[None]; hemz=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,1.57,np.pi],[COAT.len(0,26),COAT.len(1,24),COAT.len(2,20)]); ph=lerp(.6,2*np.pi-.6,u)+0*v
    for _ in range(10): H_=hemz(ph); L=lerp(10,H_,v); z=np.interp(L,*(lambda q:(q[0],q[1][:,1]))(COAT.p[0])); m=COAT.phi(np.interp(-z,[-700,-640,-520,-400,-20],[30,44,42,34,86]),L); ph=lerp(m,2*np.pi-m,u)
    p,Q,N=tuch(COAT,ph,L,H_,'hips','mantel',muster,(9,1.5,15.,120,800),130,edge=0,sd=51,rib=1.3); out=[p]; out+=saum(Q,N,17,3.6,'hips','trimR',90,4,.6,.40)
    for j,s in((0,-1),(-1,1)): C=Q[j,int(n2*.04):]; dn=np.tile(A(.1,-s*-1.,-.55),(len(C),1)); out+=fringe(C,N[j,int(n2*.04):],dn,9,3.,'hips','trimR',97+s,2,.6,.35,col=CREAM)
    return out
def leib():
    g=S3((-95,-120,440),(110,120,740),V); g.ell((0,0,640),(56,88,70),1); g.ell((8,0,560),(60,78,90),30); g.ell((8,0,490),(62,80,60),24)
    for s in(1,-1): g.ell((30,s*30,622),(32,34,38),20); g.cap((-6,s*26,700),(-6,s*92,664),24,32,20)
    g.cap((-4,0,680),(-2,0,712),36,34,18); g.cut(lambda P:np.maximum(452-P[:,2],P[:,2]-(712-.42*P[:,0]))); g.band(lambda P:1.6*np.sin(P[:,1]*.42+.6*noise(P,.05,3))*(P[:,0]>0)+1.2*noise(P,.04,3)+.6*noise(P,.35,5)); T=g.mesh('tunic','chest',CLOTH*.92,1,1,rough=.92,team=1.); T.col=T.col*(1+.3*noise(px(T),.2,3))[:,None]; out=[T]
    t=np.linspace(.35,2*np.pi-.35,70); out.append(wire(np.stack([-2+37*np.cos(t),36*np.sin(t),707-13*np.cos(t)],-1),5,'chest','kragen',LB*1.2,120,12,.8,0,0)); g2=g
    f=lambda y,z,o=3.:auf(g,[y],z,o)[0][0]
    for z in(676,650,624): out.append(ball(f(0,z,2.),2.4,'chest',BRZ,'perle',8,.95,.35))
    # necklace: cord, bronze beads, three ambers
    ch=[A(4,-30,722),f(-29,704,8),f(-24,688,9),f(-10,676,9),f(3,670,9),f(16,677,9),f(29,688,9),f(33,704,8),A(4,33,722)]; out+=cord(ch,1.9,'chest','kordel',hexc('#5e2418'),ply=2)
    for y,z,l,r in((-24,686,40,12.),(29,686,38,12.),(3,668,52,15.5)): q=f(y,z,8); out.append(sleeve(q,(0,0,-1),4.6,7,'chest',groove=False)); out.append(drop(q+A(1,0,-3),l,r,'chest'))
    return out
def tasche(y,z,w,h,ph0=None,flap=.55,sd=1,o=16):
    """leather belt pouch with a flap, stitched rim and bronze stud"""
    out=[]; L=float(TOP.len(0,z)); a=float(TOP.phi(abs(y),L))*np.sign(y); P=TOP.at(np.array([a]),np.array([L]))[0]; n=nrm(A(P[0]+2,P[1]*1.15,0)); X=A(-n[1],n[0],0); c=P+n*o; b=S3(c-A(60,60,60),c+A(60,60,60),V*.55); R=np.stack([X,A(0,0,1),n],1)
    def bx(Q,hx,hy,hz,r): q=np.abs(Q)-A(hx-r,hy-r,hz-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    G_=np.stack(np.meshgrid(*b.ax,indexing='ij'),-1); q=(G_-c)@R; d1=bx(q-A(0,-h*.10,0),w,h*.9,12+3*0,9); fl=h*(1-2*flap)+.012*q[...,0]**2*0+(np.abs(q[...,0])/w)**2.5*h*.42; d2=np.maximum(bx(q-A(0,h*.15,3),w+2.5,h*.95,15,8),fl-q[...,1]); b.d=np.minimum(d1,d2).astype(F)
    def f(P): p=(P-c)@R; e=w-np.abs(p[:,0]); fz=h*(1-2*flap)+(np.abs(p[:,0])/w)**2.5*h*.42; r=np.abs(p[:,1]-fz-4.5); return leather(P,sd,.9)-.9*np.exp(-(r/1.)**2)*(p[:,2]>8)-.8*np.exp(-((e-4)/1.)**2)*(p[:,2]>8)
    b.band(f,4); m=b.mesh('tasche','hips',LB*1.25,1,1,rough=.62); p=(px(m)-c)@R; fz=h*(1-2*flap)+(np.abs(p[:,0])/w)**2.5*h*.42; k=np.exp(-((p[:,1]-fz-1.5)/1.8)**2)*(p[:,2]>8); m.col=lerp(m.col*(1+.4*noise(px(m),.08,sd))[:,None],TRIM*.9,(k*.8)[:,None]); out.append(m); out.append(rivet(c+R@A(0,h*(1-2*flap)+9,18),n,5.,'hips')); return out
def guertel():
    out=[]; n=int(700/V)
    def wrap(z0,z1,off,f_,tilt=0.,name='gurt',team=0.,rough=.62,lim=1.75):
        a=np.linspace(-lim,lim,n)[:,None]; v=np.linspace(0,1,int(130/V))[None]; z=lerp(z1,z0,v)+tilt*np.sin(a); L=np.interp(-z,-TOP.p[1][1][:,1],TOP.p[1][0]); P=TOP.at(a+0*v,L); N=nor(P,(-2,0)); w=z1-z0; q=(v-.5)*w; d,c=f_(P,q,w); return cloth(P,N,5,off+d,c,team,'hips',name,rough)
    lf=lambda P,q,w:(1.6*(np.abs(q)>w*.40)+leather(P,3,.9),np.where((np.abs(q)>w*.42)[...,None],TRIM*.8,LB*1.2)+0*P)
    lf2=lambda P,q,w:(1.4*(np.abs(q)>w*.44)+leather(P,7,1.)+2.2*np.abs(np.sin(q*.075+.8*noise(P,.02,4)))**.6,np.where((np.abs(q)>w*.46)[...,None],TRIM*.7,LB)+0*P)
    out.append(wrap(486,606,4,lf2)); out.append(wrap(550,584,11,lf)); fx=float(TOP.at(np.array([0.]),np.array([TOP.len(0,567)]))[0,0])
    def bk_(u,v): r=np.maximum(np.abs(u),np.abs(v)); m=(np.abs(u)<.62)*(np.abs(v)<.56); X_,Y_=u*22,v*17; l=((np.abs(X_)<4.6)&(np.abs(Y_-7.)<1.9))|((np.abs(np.abs(X_)-4.6)<1.9)&(np.abs(Y_)<8.8))|((np.abs(np.abs(X_)-9.6)<6.)&(np.abs(Y_+7.)<1.9)); return 3.2*S_(.74,.80,r)-1.2*S_(.93,.98,r)+2.2*gaussian_filter((l&m).astype(float),1.2)+.5*noise(np.stack([X_,Y_,0*u],-1),.2,1)
    c=A(fx+17,2,567); out.append(patina(plate(c,(0,1,0),(0,0,1),23,18,5,'hips','spange',bk_),3,.7))
    for y in(-66,-52,-38,38,52,66): ph=float(TOP.phi(abs(y),TOP.len(0,567)))*np.sign(y); P=TOP.at(np.array([ph]),np.array([TOP.len(0,567)]))[0]; nn=nrm(A(P[0]+2,P[1]*1.1,0)); out.append(rivet(P+nn*14.5,nn,2.8,'hips'))
    for i,(y,z,w,h,o) in enumerate(((-52,470,26,36,23),(52,472,26,36,23),(-86,476,20,30,20),(86,476,20,30,20),(-74,520,22,17,14),(74,520,22,17,14))): out+=tasche(y,z,w,h,sd=i+3,o=o)
    # rope of red and cream, knot and hanging ends
    pt=lambda y,z,o=14:A(-2+86*np.sqrt(max(1-(y/104.)**2,.03))+o,y,z); kn=pt(-3,532,17); dn=[]
    for sg in(1,-1): out+=cord([kn,pt(sg*30,534,17),pt(sg*62,538,15),pt(sg*92,542,8)],3.2,'hips','kordel',hexc('#6e231a'),ply=2)
    out.append(ball(kn,8.5,'hips',CREAM*.75,'kordel',14,0,.85)); a1=[kn,pt(-6,500,20),pt(-5,450,22),pt(-6,400,24),A(100,-7,352)]; out+=braid([tuple(q) for q in a1],[6,6.5,6.5,6.,5.5],'skirtF','seil',CREAM*.82,up=(1,0,0)); out+=cord([kn,pt(6,498,20),pt(10,440,22),A(100,10,380)],3.6,'skirtF','kordel',hexc('#6e231a'),ply=3); out+=cord([kn,pt(-24,506,20),pt(-34,480,18),pt(-44,470,30)],3.2,'hips','kordel',CREAM*.8,ply=3)
    for q,l,cl,sd in((A(100,-7,352),46,CREAM*.9,5),(A(100,10,380),40,CLOTH*1.1,6)): out.append(ball(q,5.6,'skirtF',cl,'kordel',12,0,.85)); t=quaste(q+A(0,0,-3),l,5.,90,'skirtF','quaste',cl,sd,1. if sd==6 else 0.); out.append(t)
    # dark apron behind the ropes
    u=np.linspace(-1,1,int(60/V))[:,None]; v=np.linspace(0,1,int(230/V))[None]; z=lerp(492,284,v); y=4+u*22; P=np.stack([lerp(80,88,v)-.004*y**2,y+0*v,z+0*u],-1); N=np.broadcast_to(A(1.,0,0),P.shape); e=np.minimum((1-np.abs(u))*22,(1-v)*208); out.append(cloth(P,N,4,leather(P,9,1.)+1.2*(e<4)+2*np.sin(u*3+1)*v,np.where((e<4)[...,None],TRIM*.7,LB*.95)+0*P,0,'skirtF','schurz',.7)); return out
def arme():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); w=p[-1][0]; g=S3(w+A(-90,-90,-10),w+A(60,70,290),V); g.limb(p,10); g.band(lambda P:1.5*np.abs(np.sin(P[:,2]*.16+2.*noise(P,.03,n=='L')))**.6+leather(P,4,.6),8); g.cut(lambda P:452-P[:,2]); a=g.mesh('armel','fore'+n,LB*1.1,1,1,rough=.8); out.append(a)
        c0=A(-2,s*92,672); pts=[c0,A(-6,s*112,604),A(2,s*134,530),A(10,s*144,468)]; C=np.array(pts); m1,m2=int(230/V),int(420/V); t=np.linspace(0,1,m1); a_=np.linspace(-np.pi,np.pi,m2); c=spline(C,m1); T=nrm(np.gradient(c,axis=0)); X=nrm(A(1,0,0)-T*(T@A(1,0,0))[:,None]); Y=np.cross(T,X); Y=Y*np.sign(Y[0,1]); r=np.interp(t,[0,.3,.65,1],[25,39,50,60])[:,None]; rx=r*1.; ry=r*np.interp(t,[0,1],[1.,.80])[:,None]; dz=np.interp(np.cos(a_-s*0),[-1,1],[-8,4])[None]*t[:,None]**2; G_=c[:,None]+X[:,None]*(np.cos(a_)[None]*rx)[...,None]+Y[:,None]*(np.sin(a_)[None]*ry)[...,None]+A(0,0,1.)*(dz)[...,None]; N=nrm(G_-c[:,None]); LL=t[:,None]*np.linalg.norm(np.diff(c,axis=0),axis=1).sum()+0*a_[None]; w0,w1=.8*noise(G_,.35,3),.8*noise(G_,.35,4); o=np.zeros(LL.shape,bool)
        for z0 in(96,168): o|=stair((np.abs(a_[None])*46+w0),(LL.max()-LL)+w1-(LL.max()-z0),14.,lambda q:np.abs(((q+4)%8)-4.)*.9)
        o|=(LL>LL.max()-7); cc=gaussian_filter(o.astype(float),1.4/V); kk=knit(G_,a_[None]*50+0*LL,LL); d=1.2*kk+1.6*cc+3.5*np.sin(a_[None]*5+2*noise(G_,.02,7))*t[:,None]+2*noise(G_,.03,4); q=cloth(G_,N,5,d,lerp(CLOTH*(1+.5*kk+.3*noise(G_,.12,8))[...,None],CREAM*.80*(1+.25*kk)[...,None],cc[...,None]),1-cc,'arm'+n,'aermelW'); out.append(q); Q=G_+N*d[...,None]; out+=fringe(Q[-1],N[-1],np.tile(T[-1],(m2,1)),8,3.,'arm'+n,'furA',40+s,3,.6,.40)
        e=lerp(p[3][0],p[4][0],.35); f=lerp(p[3][0],p[4][0],1.0); out.append(patina(rohr([(e,22),(f,18.5)],'fore'+n,'schiene',lambda t,a_,L:2.4*((t<.16)|(t>.84)|(np.abs(t-.5)<.09))+.5*np.sin(a_*22)*(np.abs(np.abs(t-.5)-.21)<.1),m=110),3,.6))
        if s<0: out.append(faust(w,s,.80,SKN,n))
        else:
            from heldin import offene_hand
            m=offene_hand(w,s,.82).mesh('hand','hand'+n,SKN,1,1,rough=.6); q=px(m); m.col=m.col*(1+.22*noise(q,.08,2)+.1*noise(q,.4,3))[:,None]; out.append(m)
    return out
def beine():
    out=[]
    for s,n in((1,'L'),(-1,'R')): out+=bein(s,n,(2,36,430,46,42),(6,48,235,42,38),(0,54,150,33,30),(0,57,0),12,hem=138,cuff=172,cufr=(37,36),puff=.9,top=146,sc=.88,sh=.86,cufL=30)
    return out
def kopf_():
    out,m=H.kopf('alte',(EX,EY,EZ),SC,level=2,neck=-14,photo=1.,skin=SKN,age=1.9); altern(m); keep=px(m)[m.f].mean(1)[:,2]>668; m.f=m.f[keep]; out.append(H.brauen(m,170,.8,ln=.8,r=.045,col=GRAU*.55)); return out,m
def altern(m):
    """wrinkles of the old woman, drawn over the face picture of the sheet and pressed into the skin (cm)"""
    import cv2
    li=[(([425,455],[395,530],[350,610],[315,670],[318,770]),13,.17),(([375,680],[352,740],[342,805]),12,.12),(([285,395],[345,432],[405,402],[442,362]),9,.11),(([300,362],[350,392],[410,376]),7,.05),(([250,345],[205,318]),7,.07),(([245,368],[195,372]),7,.08),(([250,390],[205,425]),7,.07),(([250,500],[315,445]),8,.06),(([235,540],[290,480]),8,.05),(([478,275],[470,215],[482,150]),9,.10),(([465,290],[500,297]),7,.08),(([300,185],[400,168],[500,180]),8,.08),(([320,150],[410,132],[500,143]),8,.08),(([445,575],[441,602]),5,.05),(([475,570],[474,597]),5,.05),(([255,640],[262,720],[300,800]),10,.07),(([400,745],[450,722],[500,718]),9,.08)]
    D_=np.zeros((1000,1000),np.float32); U=D_.copy()
    for pt,w,d in li:
        for mir in(0,1):
            q=np.array(pt,float); q[:,0]=1000-q[:,0] if mir else q[:,0]; q=spline(np.c_[q,0*q[:,0]],60)[:,:2] if len(q)>2 else q; t=np.zeros_like(D_); cv2.polylines(t,[np.int32(q)],False,1.,int(w),cv2.LINE_AA); t=cv2.GaussianBlur(t,(0,0),w*.45); D_=np.maximum(D_,t/t.max()*d); U=np.maximum(U,cv2.GaussianBlur(t,(0,0),w*1.1)/t.max()*d*.75)
    y,x=np.mgrid[:1000,:1000]; g=lambda a,b,r,h:np.exp(-((np.abs(x-500)-(500-a))/r)**2-((y-b)/h)**2)
    Q=-D_+U*.8-.42*g(255,610,62,85)-.20*g(262,250,40,60)-.10*g(355,350,60,34)+.16*g(255,455,55,34)+.14*g(275,790,45,45)
    q=m.toimg(m.P0); s=lambda I:map_coordinates(I.astype(float),[np.clip(q[:,1],0,999),np.clip(q[:,0],0,999)],order=1); n=m.normals(); f=np.clip((n[:,0]+.05)/.35,0,1)*((q[:,1]>60)&(q[:,1]<940)); m.v=m.v+n*(s(Q)*f*SC*K)[:,None]
    m.col=np.clip(m.col*(1-np.clip(s(D_)*f*4.2,0,.55))[:,None]*lerp(np.ones(3),A(.95,1.02,1.06),.8),.004,1); return m
def vorb():
    if HP.KM is None: HP.KM=kopf_(); HP.EZ=EZ; HP.SC=SC; HP.PQ=kragenfell()[1:]
    return HP.KM
def kopf():
    out,m=vorb(); out=list(out); v=m.v/K; k=np.abs(v[:,2]-(EZ-24))<4
    for s in(1,-1): q=v[k&(v[:,1]*s>0)]; c=q[np.argmax(q[:,1]*s)]; c=A(c[0]+2,c[1]+s*2.5,EZ-30); out.append(sleeve(c,(0,0,-1),3.6,6,'head',groove=False)); d=drop(c+A(0,s*1.,-3),32,8.2,'head',BRZ*1.1,0,'ringb'); d.metal=np.zeros(len(d.v))+.95; d.rough=np.zeros(len(d.v))+.35; out.append(d)
    return out
def haar():
    """grey hair under the circlet, falling to the collar, two long braids over the chest"""
    out,m=vorb(); out=[]; g=HP.Huelle(12); e=m.eyes; P=m.P0; v=m.v/K; z0=EZ+26; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); c_=A((xf+xb)/2,0,z0); mix=A(.40,.395,.39)
    out+=maehne(g,c_,(xf-xb)/2+1,hw+1,z0,0,lambda q:np.interp(q,[0,.6,1.1,1.6],[118,112,102,92]),mix*.62,von=1.45,eng=.60,auf_=2.,wave=6.8,sd=9,hoch=4.5)
    hl=((P[:,1]-e[1])-np.interp(np.abs(P[:,0]),[0,3,5.5,7,8],[6.6,6.3,5.,1.4,-2.5]))>0; back=(P[:,2]<-1.2)&(P[:,1]>e[1]-4.8); k=(hl&(P[:,1]>e[1]+.5))|back; sc_=m.copy(); q_=px(m); rl=np.abs(np.sin(np.arctan2(q_[:,1]*1.,np.abs(q_[:,2]-EZ)+30)*37+2.2*noise(q_,.03,5)))**.7; sc_.v=m.v+m.normals()*((1.8+2.4*rl)[:,None])*K; sc_.f=m.f[k[m.f].all(1)]; sc_.col=sc_.col*0+A(.33,.325,.32)*.6*(.45+.95*rl)[:,None]; sc_.rough[:]=.7; sc_.name='haarkern'; out.append(sc_)
    for s in(1,-1):
        pth=[(-14,s*42,EZ-18),(-4,s*48,EZ-50),(26,s*51,EZ-86),(60,s*50,EZ-122),(80,s*48,EZ-160),(90,s*48,EZ-205),(97,s*49,EZ-250),(101,s*50,EZ-292),(101,s*50,EZ-330)]; b=braid(pth,[7,10,11.5,11.5,11,10,9,8.5,7],'head','zopfV',WEISS*.80,up=(1,0,0)); out+=b; C=spline(np.array(pth,float),240); T=nrm(np.gradient(C,axis=0)); z=C[:,2]
        for zz in(570,486):
            i=int(np.argmin(np.abs(z-zz))); out.append(ball(C[i],12.8,'head',AMB,'amber',16,0,.15,axis(T[i])*A(1.35,1.,1.),glow=.4)); 
            for d_ in(-17,17): out.append(sleeve(C[i]+T[i]*d_,T[i],10.5,6,'head',groove=False))
        out.append(quaste(C[-3],72,7.5,230,'head','zopfV',WEISS*.85,int(60+s)))
    return out
def reif():
    """bronze circlet with key, front amber and two short horns"""
    out,m=vorb(); out=[]; v=m.v/K; z0=EZ+27; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); cx=(xf+xb)/2; rx=(xf-xb)/2+4.; ry=hw+4.5; a=np.linspace(-np.pi,np.pi,520); w=np.linspace(-1,1,60); P=np.stack([cx+rx*np.cos(a)-5*(np.cos(a)<0)*np.abs(np.cos(a)),ry*np.sin(a),z0+1+7*np.cos(a)],-1); N=nrm(np.stack([np.cos(a)/rx,np.sin(a)/ry,0*a],-1)); G_=P[:,None]+A(0,0,1)*(w*11.5)[None,:,None]+N[:,None]*(-1.6*w*(w>0))[None,:,None]*1.; NN=np.broadcast_to(N[:,None],G_.shape); arc=np.cumsum(np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1)]); k=key(arc[:,None]+0*w[None],(w*11.5+7.2)[None]+0*arc[:,None],14.4/7.); d=2.+2.2*(np.abs(w)>.74)[None]+1.9*k*(np.abs(w)<.68)[None]+.4*hammer(G_,3); out.append(patina(cloth(G_,NN,4,d,relief(d,1.9,4.,BRZ),0,'head','reif',.40,metal=.95),4,.5))
    ip=lambda q:A(*[np.interp(q,a,P[:,i]) for i in range(3)]); inn=lambda q:nrm(A(*[np.interp(q,a,N[:,i]) for i in range(3)])); p,n=ip(0.),inn(0.); t=np.linspace(0,2*np.pi,50)[:-1]; p=p+A(0,0,4); out.append(patina(wire(np.stack([p[0]+5+0*t,p[1]+13.5*np.sin(t),p[2]+13.5*np.cos(t)],-1),2.6,'head','reif',BRZ,80,9,.36,.95,closed=True),3)); out.append(ball(p+n*4,12.5,'head',AMB,'amber',20,0,.12,np.diag([.62,1,1]),glow=.5))
    for s in(1,-1):
        p=ip(s*1.42); dd=nrm(A(.05,s*1.,0)); out.append(patina(rohr([(p-dd*1,10.5),(p+dd*9,9.5)],'head','ringH',lambda t,a_,L:1.8*((t<.25)|(t>.75)),m=60),3)); C=spline(np.array([p+dd*6,p+dd*16+A(1,0,-3),p+dd*27+A(3,0,3),p+dd*32+A(6,0,16),p+dd*29+A(9,0,30),p+dd*23+A(11,0,42)],float),120); h=tube(C*K,lambda q:K*np.interp(q,[0,.3,.6,.85,1],[9.2,8.6,6.2,3.,.5]),n=300,m=44,raw=True,disp=lambda q,a_:K*(.7*np.abs(np.sin(q*50))**.5*np.clip(1-1.5*q,0,1)+.3*np.sin(a_*7+q*9)*(1-q)),col=BONE,rough=.45,bone='head',name='horn'); x=px(h); u=np.repeat(np.linspace(0,1,300),44)[:len(h.v)] if len(h.v)>=13200 else np.linspace(0,1,len(h.v)); h.col=np.clip(lerp(h.col*(1+.25*noise(x,.10,3))[:,None],hexc('#5a4230'),(S_(.70,1,u)*.6+np.clip(.35-u,0,1))[:,None]),.01,1); out.append(h)
    return out
def stab():
    """twisted root staff, fork with two horns, great amber between them (sheet axes, z up)"""
    b='itemR'; cz=880.; Z=lambda y:cz-float(y); out=[]; n=1400; z=np.linspace(Z(222),Z(870),n); C=np.stack([3.*np.sin(z*.021),3.*np.cos(z*.017),z],-1)
    def disp(t,a): zz=lerp(222,870,t); q=a+zz*.046; return K*(2.6*np.abs(np.cos(q))**.8*1.4+1.3*np.sin(a*7+zz*.12+2*np.sin(zz*.05))*.6+.5*np.sin(a*13+zz*.1)-1.2)
    sh=tube(C*K,10.5*K,n=n,m=54,raw=True,disp=disp,col=hexc('#3d2a1d'),rough=.75,bone=b,name='schaft'); q=px(sh); r=np.hypot(q[:,0]-3.*np.sin(q[:,2]*.021),q[:,1]-3.*np.cos(q[:,2]*.017)); sh.col=lerp(hexc('#24170f'),hexc('#5a4029'),S_(9,14,r)[:,None])*(1+.35*noise(q*[1,1,.2],.3,3))[:,None]; out.append(sh)
    for s in(1,-1):
        c=spline(np.array([(s*2,0,Z(214)),(s*8,s*2,Z(192)),(s*22,0,Z(170)),(s*37,0,Z(154))],float),200); f=tube(c*K,lambda t:K*np.interp(t,[0,.5,1],[10,11,13.5]),n=260,m=48,raw=True,disp=lambda t,a:K*(1.3*np.sin(a*5+t*9)+.7*np.sin(a*11+t*14)),col=hexc('#46301f'),rough=.75,bone=b,name='schaft'); f.col=f.col*(1+.5*noise(px(f)*[1,1,.4],.25,4))[:,None]; out.append(f)
        H0=[(s*34,0,Z(157)),(s*56,0,Z(139)),(s*74,0,Z(112)),(s*80,0,Z(84)),(s*74,0,Z(57)),(s*58,0,Z(35)),(s*36,0,Z(19))]; c=spline(np.array(H0,float),200); u_=np.repeat(np.linspace(0,1,700),60); h=tube(c*K,lambda t:K*np.interp(t,[0,.25,.55,.8,1],[15,16.5,14.,7.5,.5]),n=700,m=60,raw=True,disp=lambda t,a:K*(.9*np.abs(np.sin(t*34))**.35*np.clip(1.2-1.3*t,0,1)+.35*np.sin(a*9+t*11)*(1-t)),col=BONE,rough=.42,bone=b,name='horn'); u=u_[:len(h.v)] if len(h.v)>=42000 else np.linspace(0,1,len(h.v)); gr=np.exp(-(np.sin(u*34)/.16)**2)*np.clip(1.2-1.3*u,0,1); h.col=np.clip(h.col*(1.04-.45*gr+.16*noise(px(h),.08,3)-.25*np.clip(noise(px(h)*[1,1,.3],.2,5)*-6+.6,0,1))[:,None],.01,1); out.append(h)
        d=nrm(A(s*22,0,18)); out.append(patina(rohr([(A(s*35,0,Z(156))-d*7,17.5),(A(s*35,0,Z(156))+d*7,18.5)],b,'zwinge',lambda t,a,L:2.*((t<.2)|(t>.8))+.5*np.sin(a*16),m=90),4)); out+=cord([(s*62,0,Z(40)),(s*34,2,Z(58)),(0,0,Z(66))],2.6,b,'kordel',hexc('#5e2418'),ply=3); t=np.linspace(0,2*np.pi,24); out+=cord([A(s*62,0,Z(40))+A(s*4*np.cos(q),9*np.sin(q),7*np.cos(q)) for q in t],2.2,b,'kordel',hexc('#5e2418'),ply=2)
    out.append(ball((0,0,Z(68)),7,b,hexc('#5e2418'),'kordel',14,0,.8)); am=drop(A(0,0,Z(70)),76,24,b,AMB,.7); out.append(am)
    for y0,y1,r in((190,226,16.5),(372,402,16.),(620,652,16.),(852,900,17.)): out.append(patina(rohr([(A(0,0,Z(y0)),r),(A(0,0,Z(y1)),r)],b,'zwinge',lambda t,a,L:2.4*((t<.13)|(t>.87))+2.*key(a*16+100,(1-t)*L-L*.18,L*.64/7.)*(np.abs(t-.5)<.33)+.5*hammer(np.stack([np.cos(a)*12,np.sin(a)*12,t*L+y0],-1),4,.5),m=150),4,.7))
    out.append(ball((0,0,Z(899)),16.5,b,BRZ,'zwinge',18,.95,.35,np.diag([1,1,.45])))
    return anlegen(out,(0,0,cz-478),grip(WR*[1,-1,1],-1,.80))
SCUFF=dict(gurt=.9,stiefel=1.1,sohle=.7,riemen=.9,hose=.45,tasche=.9,schurz=.6)
GROUPS=dict(mantel=mantel,kragen=kragen,leib=leib,guertel=guertel,arme=arme,beine=beine,kopf=kopf,haar=haar,reif=reif,stab=stab)
MALEN=True
def load(which=None):
    out=sum([pickle.load(open(f'{CACHE}/{k}.pkl','rb')) for k in(which or GROUPS)],[])
    if which is None and MALEN: import farbe; farbe.malen(out,'bernsteinruferin.png',CX[:3],ROW,no=('gurt','haarL','zopfV','haarkern'))
    return anlegen_haar(out)
if __name__=='__main__': sys.modules['ruferin']=sys.modules['__main__']; build(sys.modules['__main__'])
