"""Hyena warrior after 24-hyaene-krieger-b.png. All measures are sheet pixels. python hyaene.py [part ...] builds parts in parallel into cache/"""
import sys,os,pickle,time
os.environ.setdefault('FIG','hyaene')
from fell import *
TAN=hexc('#b28353'); TAN2=hexc('#80593a'); SPOT=hexc('#2b1e17'); MANE=hexc('#cf8f3a'); SKIN=hexc('#3a2e29'); PAD=hexc('#241d1b')
# joints: (side px, front px, row), legs mirrored
J=dict(hips=pc(775,0,430),spine=pc(780,0,375),chest=pc(785,0,300),neck=pc(790,0,215),head=pc(705,0,150),jaw=pc(655,0,166),armL=p3(795,370,255),foreL=p3(805,388,352),handL=p3(700,440,393),armR=p3(785,188,255),foreR=p3(690,118,318),handR=p3(612,118,240),
 thigh=pc(770,52,455),shin=pc(692,105,560),foot=pc(802,119,655),toes=pc(725,152,738),tail1=pc(840,0,440),tail2=pc(875,0,495))
LEG=[((768,56,452),58,46),((745,73,485),52,43),((722,86,525),47,42),((710,98,558),42,40),((727,106,588),38,35),((752,109,616),31,29),((783,115,648),28,23),((788,121,678),25,22),((772,133,708),22,21),((752,143,728),21,22)]
ARML=[(p3(793,361,250),38,35),(p3(795,378,295),35,32),(p3(800,388,342),32,30),(p3(780,404,364),32,30),(p3(748,418,376),26,25),(p3(712,436,389),19,19)]
ARMR=[(p3(785,197,252),37,36),(p3(752,163,286),32,31),(p3(706,127,315),30,29),(p3(680,118,303),31,30),(p3(650,118,276),25,25),(p3(618,118,245),18,18)]
def body_sd(vox,fine=False,m=9.,arms=True):
    e=m-9.; g=S3((-110-e,-205-e,-6-e),(172+e,205+e,665),vox,m=m)
    g.ell(pc(754,0,292),(80,76,78),1); g.ell(pc(796,0,222),(58,80,48),28); g.ell(pc(757,0,362),(64,70,48),26); g.ell(pc(772,0,425),(66,80,46),24)
    g.cap(pc(792,0,212),pc(706,0,148),51,34,24,.90); g.cap(pc(740,0,215),pc(690,0,165),40,27,16)      # neck and throat
    for s in(1,-1):
        g.ell(pc(702,s*33,268),(34,36,30),14); g.cap(pc(770,s*30,190),pc(792,s*88,222),32,34,22)      # chest, trapezius
        g.ell(pc(808,s*50,290),(32,34,62),16); g.ell(pc(812,s*38,440),(38,40,38),14)       # back muscle, buttock
        g.limb([(pc(p[0],s*p[1],p[2]),a,b) for p,a,b in LEG],9)
        g.ell(pc(690,s*100,556),(24,26,30),12); g.ell(pc(775,s*92,520),(26,28,50),16,rot('y',22)); g.ell(pc(762,s*118,585),(28,22,34),12); g.cap(pc(806,s*116,626),pc(816,s*118,655),10,14,10)      # knee, back of the thigh, calf, heel cord
    if not arms: return g
    g.limb(ARML,14); g.limb(ARMR,14)
    g.ell(p3(778,392,288),(26,26,42),12); g.ell(p3(818,384,300),(22,28,44),12); g.ell(p3(770,410,362),(34,30,28),12); g.ell(p3(818,392,356),(18,20,18),8)
    g.ell(p3(742,150,272),(34,30,26),12); g.ell(p3(745,152,312),(38,30,22),12); g.ell(p3(662,116,292),(30,29,30),12); g.ell(p3(704,117,332),(20,20,16),8)
    return g
def flow_body(P,N):
    """hair grows down the trunk and back, along the limbs towards hands and feet"""
    T=np.tile(A(-.38,0,-1.),(len(P),1)); neck=P[:,2]>ZB-215; T[neck]=A(-1.,0,-.55)
    from numpy.linalg import norm
    def seg(a,b,r): d=b-a; t=np.clip((P-a)@d/(d@d),0,1); return norm(P-a-t[:,None]*d,axis=1)<r,nrm(d)
    for a,b,r in((J['armL'],J['foreL'],55),(J['foreL'],J['handL'],42),(J['armR'],J['foreR'],52),(J['foreR'],J['handR'],40)):
        m,d=seg(a,b,r); m&=np.abs(P[:,1])>82; T[m]=d*.8+A(0,0,-.55)
    for s in(1,-1):
        for a,b,r in((J['thigh'],J['shin'],62),(J['shin'],J['foot'],52)):
            m,d=seg(a*[1,s,1],b*[1,s,1],r); m&=(P[:,2]<ZB-470)&(P[:,1]*s>0); T[m]=d*.6+A(-.35,0,-.9)
    return T
def furcol(P):
    sp=worley(P*[1,1,.85]+4*np.stack([noise(P,.08,k) for k in(1,2,3)],-1),23,3,.86); k=np.clip(-sp*11+.62+.5*noise(P,.3,5),0,1)*np.where(np.abs(P[:,1])<20,.55,1); c=lerp1(TAN,TAN2,np.clip(.45+1.1*fbm(P,.02,4,7),0,1)); low=sst(ZB-560,ZB-640,P[:,2])*0; c=lerp(c,SPOT,(k*.95)[:,None]); d=sst(ZB-215,ZB-180,P[:,2])*0
    inn=np.clip(.6-np.abs(P[:,1])/60,0,.4)*(P[:,2]<ZB-470); return c*(1-inn)[:,None]
# regions where the coat is hidden or bare
def fur_keep(P):
    r=ZB-P[:,2]; ay=np.abs(P[:,1]); torso=ay<np.interp(r,[230,260,350,372],[86,78,74,82]); k=np.ones(len(P),bool)
    k&=~(torso&(r>235)&(r<440)); k&=r<612      # vest, bandages
    fl=P[:,0]-J['handL'][0]; k&=~((P[:,1]>100)&(P[:,0]>-0)&(r>335)&(r<430)&(P[:,0]>X0-772)); k&=~((P[:,1]<-120)&(r<296)&(P[:,0]>X0-690))
    for a_,b_,t0 in((J['foreR'],J['handR'],.16),(J['foreL'],J['handL'],.34)): d=b_-a_; t=(P-a_)@d/(d@d); k&=~((t>t0)&(np.linalg.norm(P-a_-np.clip(t,0,1.2)[:,None]*d,axis=1)<52))
    return k
def body():
    g=body_sd(V); p=g.mesh('koerper','chest',TAN,1,1,rough=.85); q=p.v/K; N=p.normals(); T=nrm(flow_body(q,N)); T=nrm(T-N*(T*N).sum(1,keepdims=True)); s=streak(q,T,.20,3,5,3.); kp=fur_keep(q); p.v=p.v+N*K*np.where(kp,1.5*s+.8*streak(q,T,.45,8,4,1.6),-3.2)[:,None]; p.col=np.clip(furcol(q)*(.62+.22*s)[:,None],.004,1); return [p]
def fur():
    g=body_sd(2.2); m=g.mesh('koerper','chest'); n=int(210000/V**1.5)
    ln=lambda P:np.interp(ZB-P[:,2],[150,215,300,450,600],[27,18,13,16,21]); return [coat(m,n,flow_body,ln,lambda P:np.interp(ZB-P[:,2],[170,230,320,470,560],[.8,.62,.6,.7,.9])*max(1,V**.6),.17,furcol,11,fur_keep)]
# ---------- head
def H(px,y,row): return pc(px,y,row)
def head_sd(vox):
    g=S3(H(708,-46,212),H(583,46,92),vox,m=7)
    g.ell(H(676,0,130),(35,27,29),1); g.cap(H(682,0,140),H(712,0,152),33,40,16); g.cap(H(656,0,134),H(607,0,142),22,14.5,14,.88); g.ell(H(632,0,147),(27,23.5,11),8)
    g.ell(H(598,0,140.5),(9.5,13,9),3); g.ell(H(604,0,151),(11,14.5,7.5),4)            # nose, front lip
    for s in(1,-1):
        g.cap(H(627,s*7,126),H(646,s*25,117.5),6.2,5.4,6); g.cap(H(642,s*17,121),H(664,s*20,112),7,7,9); g.cap(H(628,s*20,137.5),H(652,s*28,141),5,7,7); g.ell(H(668,s*24,155),(22,14,20),10)      # brow, cheekbone, jaw muscle
        g.ell(H(616,s*14.5,150),(18,8,8),4); g.ell(H(636,s*20,155),(13,7,8.5),4)          # hanging upper lip
        g.ell(H(631.5,s*19,130.),(10.5,7,6.2),2.,rot('x',s*14),op='-')             # eye socket
        g.ell(H(590.8,s*6.6,140.5),(5,3.6,3.2),1.2,rot('x',s*25),op='-'); g.cap(H(594,s*9.5,142.5),H(600,s*10.5,140),1.5,1.,1.2,op='-')
    g.cap(H(589,0,145),H(592,0,153),1.0,1.2,1.5,op='-')
    # open mouth
    for f_,w in((0,1),): 
        g.cap(H(642,0,168),H(588,0,169),7,14.5,3,.60,op='-')
    # lower jaw
    j=[(H(664,s_*22,164),H(634,s_*16.5,183),H(613,s_*10,189)) for s_ in(1,-1)]
    for a,b,c in j: g.cap(a,b,11,7,8); g.cap(b,c,7,5.5,4)
    g.ell(H(612,0,190),(9,13,7),5); g.ell(H(632,0,189),(20,12,6.5),6); g.cap(H(640,0,186),H(690,0,176),13,30,12)
    g.cap(H(652,0,170),H(618,0,181),9,6,3,op='-')      # floor of the mouth
    for i in range(4):          # wrinkled bridge of the nose
        for s in(1,-1): g.cap(H(612+i*7,s*2,131.5-i*2.2),H(618+i*6,s*13,141-i*2),1.4,1.2,2.2)
    return g
def headcol(q,N):
    px=X0-q[:,0]; r=ZB-q[:,2]; ay=np.abs(q[:,1]); c=lerp1(TAN,TAN2,np.clip(.5+1.0*fbm(q,.04,4,17),0,1)); muz=np.clip(sst(652,622,px+.8*np.maximum(0,128-r)+3*noise(q,.1,3)),0,1); c=lerp(c,hexc('#3d322d'),(muz*.85)[:,None])
    eye=np.exp(-(((px-634)/13)**2+((r-131)/7)**2))*(ay>8); c=lerp(c,hexc('#1f1714'),np.clip(eye*1.3,0,1)[:,None]*.9); nose=sst(605,600,px+.5*np.abs(r-141))*(r<150); c=lerp(c,hexc('#121113'),nose[:,None])
    lip=np.exp(-((r-np.interp(px,[600,642],[156,163]))/4)**2)*(px<650)+np.exp(-((r-np.interp(px,[606,650],[184,172]))/4)**2)*(px<652); c=lerp(c,hexc('#17120f'),np.clip(lip,0,1)[:,None]*.8); return c,nose,muz
def inmouth(q): px=X0-q[:,0]; r=ZB-q[:,2]; return (px>594)&(px<656)&(np.abs(q[:,1])<np.interp(px,[596,640],[8,14]))&(r>np.interp(px,[596,640],[154.,160.]))&(r<np.interp(px,[606,650],[186,174]))
def head():
    g=head_sd(V*.36); p=g.mesh('kopf','head',TAN,1,1,rough=.7); q=p.v/K; N=p.normals(); c,nose,muz=headcol(q,N); T=nrm(np.tile(A(-1,0,-.15),(len(q),1))); st=streak(q,T,.7,5,4,1.); w=np.stack([noise(q,.12,k) for k in(21,22,23)],-1)*2; pore=noise(q,1.3,9); cr=np.exp(-(noise(q+w,.22,31)/.09)**2)
    p.v=p.v+N*K*(.30*st*(1-muz)-.45*cr*muz*(1-nose)+.14*pore*muz)[:,None]; sc=np.exp(-((np.abs((X0-q[:,0])-(664+.42*(ZB-q[:,2]-140))+1.5*noise(q,.15,2)))/1.1)**2)*(q[:,1]>8)*(np.abs(ZB-q[:,2]-143)<13); p.v=p.v-N*K*(1.2*sc)[:,None]; c=lerp(c,hexc('#6a3a30'),(.9*sc)[:,None]); m=inmouth(q); c=c*(1+.16*st-.3*cr*muz)[:,None]; c=np.where(m[:,None],hexc('#5a211d')*(1+.3*pore)[:,None],c); p.col=np.clip(c*.85,.003,1); p.rough=np.where(m,.25,np.where(nose>.5,.28,.7)); return [p]
def ear(s):
    """cupped round ear; the one on his right has two bites"""
    nu,nv=int(150/V**.5),int(170/V**.5); u=np.linspace(0,1,nu)[:,None]; a=np.linspace(-np.pi,np.pi,nv)[None]; cen=H(690,s*47,117); up=nrm(A(-.10,s*.20,1)); fw=nrm(A(.80,s*.60,.05)); fw=nrm(fw-up*(fw@up)); la=np.cross(up,fw)
    R=1-.0*a; out=23*(1-.10*np.cos(a)); h=30*(1+.0*a); X=np.sign(np.sin(a))*np.abs(np.sin(a))**.85*out*u; Z=np.sign(np.cos(a))*np.abs(np.cos(a))**.9*h*u; Z=np.where(Z<0,Z*1.02,Z); dep=-11*(1-u**2.0)+2.2*np.sin(a*2)*u**2; edge=2.0*u**8; P=cen+la*(X*1)[...,None]+up*Z[...,None]+fw*(dep+0*X)[...,None]+fw*edge[...,None]
    if s<0:
        for a0,wd,dp in((.95,.16,.30),(1.65,.10,.16),(.45,.07,.10)):
            k=np.exp(-((a+a0*1.)/wd)**2)*dp*u**1.5; P=P-(P-cen)*k[...,None]
    P=P+fw*(1.0*noise(P,.12,5)[...,None]*u[...,None]); p=sheet(P*K,th=2.6*K,flip=False,edge=2.4*K,col=TAN2,rough=.8,bone='head',name='ohr'); q=p.v/K; n=nu*nv; f=((q-cen)@fw); rad=np.r_[np.repeat(u,nv,1).ravel()]*1.; inner=np.zeros(len(q)); N=p.normals(); inner=(N@fw>.0)
    c=np.where(inner[:,None],lerp(hexc('#3d2721'),hexc('#7a5242'),np.clip(np.r_[rad,rad]*1.1-.15+.3*noise(q,.2,3),0,1)[:,None]),TAN2*(1+.2*noise(q,.3,4))[:,None]); p.col=np.clip(c,0,1); p.v=p.v+N*K*(.3*noise(q,.5,6))[:,None]
    rg=np.random.default_rng(7); i=rg.integers(0,len(q),int(9000/V)); i=i[(~inner[i])|(np.r_[rad,rad][i]>.88)|((q[i]-cen)@la*s<-6)]; T=up*.9-A(.5,0,0)+rg.normal(0,.2,(len(i),3)); fu=strands(q[i],N[i],T,rg.uniform(2.5,5,len(i)),.26*V**.5,.12,'head','fell',np.where(inner[i][:,None],hexc('#8a6a48'),TAN),8); return [p,fu]
def tooth(b,t,r,bone,bend=(0,0,0),col=hexc('#cbb083')):
    b,t=A(*b),A(*t); p=tube(np.array([b,lerp(b,t,.5)+A(*bend),t])*K,lambda x:K*r*np.sqrt(np.clip(1-x**1.7,.006,1)),n=26,m=16,col=col,rough=.28,bone=bone,name='zahn'); p.col=p.col*np.interp(p.t,[0,.25,1],[.55,.9,1.12])[:,None]*(1+.12*noise(p.v/K,.9))[:,None]; return p
def face():
    P=ear(1)+ear(-1)
    for s in(1,-1):
        c=H(635.3,s*17.6,130.2); D_=nrm(A(.86,s*.50,-.02)); p=ball((0,0,0),5.7,'head',hexc('#1a120c'),'auge',40,0,.08); q=p.v/K; k=nrm(q)@D_; up=q[:,2]; p.col=np.where((k>.74)[:,None],lerp(hexc('#6e3204'),hexc('#d8861a'),np.clip((k-.74)/.18,0,1)[:,None]),p.col); p.col[k>.968]=.003; p.glow=np.where((k>.76)&(k<.968),.6,0); p.v=p.v+c*K; P.append(p)
        # lids
        for q0,q1,q2,rr in((-.2,3.9,6.0,2.5),(-4.4,-5.4,-2.4,1.8)): P.append(tube(np.array([c+A(6.6,-s*5.2,-2.4),c+A(6.2,-s*1.,q0),c+A(4.9,s*3.0,q1),c+A(-1.2,s*5.6,q2),c+A(-6.5,s*5.4,2.2)])*K,K*rr,n=40,m=14,col=hexc('#1c1411'),rough=.5,bone='head',name='lid'))
        L=lambda px,y,row:H(px,s*y,row)
        P+= [tooth(L(605,7.6,153),L(603,8.6,170),2.9,'head',(1.2,s*.4,0)),tooth(L(616,10,155),L(616.5,10.8,163),2.5,'head'),tooth(L(623.5,11.4,156),L(624,12.2,165),3.0,'head'),tooth(L(631.5,12.6,157.5),L(632,13,165),2.9,'head'),tooth(L(638.5,13.6,159),L(639,13.8,165),2.4,'head')]
        P+= [tooth(L(597.5,y,155),L(596.5,y,161.5+(y>4)*1.),1.5,'head') for y in(1.4,4.2)]
        P+= [tooth(L(611,7.2,186),L(608.5,8.2,170.5),2.7,'jaw',(1.3,s*.5,0)),tooth(L(621,10,183.5),L(621,10.4,176),2.2,'jaw'),tooth(L(628,11.6,181),L(628,12,172.5),2.6,'jaw'),tooth(L(635.5,12.8,178.5),L(636,13,170.5),2.7,'jaw'),tooth(L(642.5,13.8,175.5),L(643,14,169.5),2.2,'jaw')]
        P+= [tooth(L(605,y,186),L(603.5,y,180.5),1.35,'jaw') for y in(1.3,3.9)]
    t=S3(H(660,-13,192),H(600,13,160),V*.4,7); t.cap(H(655,0,172),H(630,0,178),8,8,4,.8); t.cap(H(630,0,178),H(612,0,181),8,5.5,4,.85); t.cap(H(650,0,163),H(612,0,172.5),.9,1.1,2.5,op='-'); t.band(lambda P:.25*noise(P,.9,3),4); P.append(t.mesh('zunge','jaw',hexc('#8a3a34'),1,1,rough=.22)); return P
def flow_head(P,N):
    px=X0-P[:,0]; r=ZB-P[:,2]; T=np.stack([0*px-1.,np.sign(P[:,1])*.05,-np.clip((r-120)/45,-.35,.9)],-1); return T
def headfur():
    m=head_sd(1.4).mesh('kopf','head'); m2=body_sd(2.4).mesh('koerper','neck'); keep=lambda P:(~((P[:,1]>8)&(np.abs(ZB-P[:,2]-143)<13)&(np.abs((X0-P[:,0])-(664+.42*(ZB-P[:,2]-140)))<2.6)))&(~inmouth(P))&((X0-P[:,0])>np.where(ZB-P[:,2]>160,622,606))&((((X0-P[:,0]-633)/12)**2+((ZB-P[:,2]-130.)/9)**2>1)|(np.abs(P[:,1])<9))
    def ln(P): px=X0-P[:,0]; r=ZB-P[:,2]; return np.interp(px,[606,640,665,700],[1.8,3.2,7,17])*np.interp(r,[100,130,175],[.6,.9,1.15])
    col=lambda P:headcol(P,None)[0]*1.12
    out=[coat(m,int(110000/V),flow_head,ln,lambda P:np.interp(X0-P[:,0],[606,650,690],[.20,.28,.46])*V**.3,lambda P:np.interp(X0-P[:,0],[610,660,700],[.08,.13,.22]),col,21,keep,'head',name='fell',curl=.08)]
    # ruff: longer pointed tufts on cheeks and throat, seen in the outline
    def kr(P): px=X0-P[:,0]; r=ZB-P[:,2]; return (px>655)&(r>np.interp(px,[655,700],[140,112]))&(np.abs(P[:,1])>4)
    out.append(coat(m,int(9000/V**.5),lambda P,N:np.stack([-.75+0*P[:,0],np.sign(P[:,1])*.12,-.95+0*P[:,0]],-1),lambda P:np.interp(X0-P[:,0],[655,700],[13,28]),1.0*V**.2,.26,lambda P:headcol(P,None)[0]*1.25,22,kr,'head',name='krause',curl=.16)); return out
CR=np.array([(628,113,9),(640,103,13),(655,98,16),(672,96,18),(690,97,20),(710,101,22),(730,108,25),(750,117,28),(768,127,30),(786,140,32),(803,156,33),(820,175,33),(838,196,32)],float)
def mane():
    """stiff crest from the brow to the back; pointed tufts of many hairs"""
    rg=np.random.default_rng(5); P=[]; body=body_sd(2.4); hd=head_sd(1.6); nt=int(215)
    i=np.r_[rg.beta(1.05,1.1,nt)]*(len(CR)-1.01); c=np.stack([np.interp(i,np.arange(len(CR)),CR[:,k]) for k in range(3)],-1); j=np.clip(rg.normal(0,.5,nt),-1.1,1.1); y=j*c[:,2]; o=np.stack([X0-c[:,0],y,ZB-c[:,1]-j**2*c[:,2]*.35+6],-1); lab=i<4.6
    o2=o.copy()
    for g,m in((hd,lab),(body,~lab)):
        q=o[m]
        for _ in range(40): d=g.at(q); q=q-np.stack([0*d+.15,0*d,0*d+1],-1)*np.clip(d+3,-3,4)[:,None]*.7
        o2[m]=q
    L=np.interp(i,[0,2,5,8,12],[24,42,56,60,50])*rg.uniform(.7,1.25,nt)*(1-.38*np.abs(j)); up=np.stack([-np.interp(i,[0,2,6,12],[.35,.62,.95,1.15]),j*.55+rg.normal(0,.10,nt),np.interp(i,[0,6,12],[1.,.78,.45])],-1); up=nrm(up)
    k=int(130/V**.5); n=nt*k; R=np.repeat(o2,k,0)+rg.normal(0,1,(n,3))*A(5.2,4.0,1.0); tip=np.repeat(o2+up*L[:,None],k,0); q=np.repeat(L,k)*rg.uniform(.6,1.0,n); D=tip-R+rg.normal(0,.55,(n,3)); N=nrm(np.tile(A(.25,0,1.),(n,1))+rg.normal(0,.05,(n,3))); N=nrm(np.cross(np.cross(D,N),D)); l2=np.linalg.norm(D,axis=1)
    dark=np.clip(np.repeat(np.abs(j),k)*1.0-.25+rg.normal(0,.15,n),0,1); col=lerp1(MANE,hexc('#4a3220'),dark); f=np.repeat(lab,k)
    for m,b in((f,'head'),(~f,'neck')): P.append(strands(R[m],N[m],D[m],np.minimum(l2,q*1.05)[m],.62*V**.3,.10,b,'maehne',col[m],6,3,5,.42,1.35,.03,wmin=.8))
    P[0].tuft=(o2,up,L*1.0,c[:,2]*0+1,MANE); 
    # underlayer
    m=body_sd(2.4).mesh('koerper','neck'); P.append(coat(m,int(26000/V**1.4),lambda P,N:np.tile(A(-1,0,.12),(len(P),1)),lambda P:26+0*P[:,0],.7*V**.4,.22,lambda P:lerp1(hexc('#5a3c22'),hexc('#8a5a28'),rg.uniform(0,1,len(P))),24,lambda P:(np.abs(P[:,1])<34)&(P[:,2]>ZB-200)&(N_up(m,P)),'neck',name='maehne')); return P
def N_up(m,P):
    t=cKDTree(m.v[::6]/K); _,i=t.query(P); return m.normals()[::6][i][:,2]>.25
def tail():
    rg=np.random.default_rng(9); c=spline([pc(826,0,424),pc(858,0,446),pc(880,0,480),pc(884,0,522)],80); g=S3((-165,-30,200),(-50,30,360),2.); [g.cap(a,b,7,6,3) for a,b in zip(c[:-1:8],c[8::8])]; core=g.mesh('schwanz','tail1',SPOT,1,1,rough=.9)
    n=int(30000/V); t=rg.uniform(0,1,n)**.8; C=np.stack([np.interp(t,np.linspace(0,1,80),c[:,k]) for k in range(3)],-1); T=np.gradient(c,axis=0); T=nrm(np.stack([np.interp(t,np.linspace(0,1,80),T[:,k]) for k in range(3)],-1)); X=np.tile(A(0,1,0),(n,1)); Y=np.cross(T,X); a=rg.uniform(0,6.283,n); N=X*np.cos(a)[:,None]+Y*np.sin(a)[:,None]; r=np.interp(t,[0,.3,1],[7,9,5]); col=lerp1(TAN,hexc('#2a1e18'),np.clip(t*1.5-.35+rg.normal(0,.18,n),0,1)); P=[core]
    for m,b in((t<.45,'tail1'),(t>=.45,'tail2')): P.append(strands(C[m]+N[m]*(r[m]*.8)[:,None],N[m],T[m]+A(0,0,-.18),np.interp(t[m],[0,.5,1],[26,44,50])*rg.uniform(.6,1.1,m.sum()),.95*V**.5,.36,b,'quaste',col[m],10,curl=.14))
    return P
# ---------- feet, hands
def feet():
    P=[]
    for s,n in((1,'L'),(-1,'R')):
        g,T=paw_sd(V*.55,pc(716,s*152,0),pc(757,s*142,722),s*12.,31,46,11.5); P.append(skincol(g.mesh('fuss','toes'+n,SKIN,1,1),SKIN*1.15,30+s)); P+=[claw(b,d,(0,0,-1),17,4.4,'toes'+n) for b,d in T]
    return P
WR_=J['handR']; TIP=p3(520,62,146); GRIP=p3(598,117,222); SHAFT=nrm(TIP-GRIP)      # weapon axis
def hands():
    P=[]
    # his left: open claw hand, palm forward and inward
    w=J['handL']; g=S3(w-A(26,58,62),w+A(108,66,60),V*.5,m=8); fw=nrm(A(1,.20,-.04)); out=nrm(A(-.15,.80,-.30)); up=nrm(np.cross(fw,out)); up=up if up[2]>0 else -up; at=lambda f,o,u:w+fw*f+out*o+up*u; T=[]
    g.cap(at(-8,0,0),at(12,1,0),17,17,2); g.ell(at(26,2,-2),(25,13,24),10,np.stack([fw,out,up],1))
    for u,ln,sp in((14,1.,.35),(-1,1.06,.02),(-16,.96,-.34)):
        a=at(42,3,u); b=a+(fw*27+up*sp*16+out*5)*ln; c_=b+(fw*19+up*sp*6-out*10)*ln; e=c_+(fw*8+up*sp*2-out*13)*ln; finger(g,[at(28,3,u*.75),a,b,c_,e],8.6,2.6); T.append((e,nrm(e-c_)+fw*.35,-out*.9))
    a=at(12,0,17); b=at(24,-10,33); c_=at(41,-17,42); e=at(52,-22,40); finger(g,[a,b,c_,e],9.4,3); T.append((e,nrm(e-c_)+up*.25,-out*.5-up*.3)); P.append(skincol(g.mesh('hand','handL',SKIN,1,1),SKIN*1.15,41)); P+=[claw(b-nrm(A(*d))*1.5,d,bd,20,4.6,'clawL') for b,d,bd in T]
    # his right: fist round the shaft
    w=J['handR']; h=GRIP; sh=SHAFT; ar=nrm(w-J['foreR']); g=S3(np.minimum(w,h)-A(52,52,48),np.maximum(w,h)+A(52,52,52),V*.45,m=8)
    # frame round the shaft: bk = where the palm lies (towards the wrist), sd = to the side on which the knuckles stand
    bk=(w-ar*4)-h; bk=nrm(bk-sh*(bk@sh)); kn=nrm(np.cross(sh,bk)); kn=kn if kn[0]<0 else -kn; pt=lambda z,an,r:h+sh*z+(bk*np.cos(np.radians(an))+kn*np.sin(np.radians(an)))*r
    g.cap(w-ar*12,w+ar*8,17.5,19,2); R3=np.stack([bk,kn,sh],1); g.ell(pt(2,30,19),(11,17,25),7,R3); g.cap(w+ar*6,pt(1,25,18),18,15,9)
    for k in range(4):
        z=19.5-12.8*k; q=[pt(z,ang,rr) for ang,rr in((62,24.5),(108,25.5),(160,21.),(214,18.),(262,16.))]; r=[8.4,8.6,8.3,7.4][k]
        for i,(p0,p1) in enumerate(zip(q[:-1],q[1:])): g.cap(p0,p1,r*(1-.05*i),r*(.95-.05*i),1.6)
        for i,c_ in enumerate(q[1:3]): g.ell(c_+(c_-pt(z,0,0))*.03,(r*1.10,)*3,2.)
    q=[pt(14,-15,20),pt(22,-70,22),pt(19,-125,23),pt(9,-165,24.5)]
    for i,(p0,p1) in enumerate(zip(q[:-1],q[1:])): g.cap(p0,p1,10.5-1.*i,9.5-1.*i,3)
    P.append(skincol(g.mesh('hand','handR',SKIN,1,1),SKIN*1.15,42)); nl=nrm(q[-1]-q[-2]); P.append(claw(q[-1]+nl*4,nl,-(q[-1]-h)/25,13,4.2,'handR')); return P
# ---------- strips
def wraps():
    g=body_sd(2.0,False,14.); P=[]; d0=hexc('#432b1d')
    for s,n in((1,'L'),(-1,'R')):
        q=[A(*(pc(px,s*y,r))) for (px,y,r),_,_ in LEG]; kn=lambda px,y,r:pc(px,s*y,r)
        up=[kn(739,107,601),kn(752,110,616),kn(766,112.5,631)]; mid=[kn(762,112,627),kn(780,115,646),kn(789,118.5,664),kn(790,121,680)]; low=[kn(790,120,676),kn(784,126,692),kn(770,134,709),kn(757,141,724)]
        P.append(sleeve(g,mid,10.5,2.6,.75,5+s,bone='shin'+n,name='binde'+n,cols=(LINEN,LINEN*.85,LINEN*1.12),nu=420,th=3.4,r0=48)); P.append(sleeve(g,low,12.5,2.8,.8,15+s,bone='foot'+n,name='binde'+n,cols=(hexc('#5d4028'),LINEN,LINEN*.8,hexc('#6d4a2c'),LINEN*1.05),nu=440,th=3.4,r0=44)); P.append(sleeve(g,up,2.4,2.8,.35,25+s,bone='shin'+n,name='binde'+n,cols=(d0,hexc('#3b271c')),nu=240,th=3.4,r0=58,fold=.35,rough=.7))
    a=ARML; P.append(sleeve(g,[lerp(a[3][0],a[4][0],.10),a[4][0],lerp(a[5][0],J['handL'],.9)+A(6,1,-1)],9.5,3.8,1.5,33,bone='foreL',name='binde',cols=(d0,hexc('#3d2a20'),hexc('#4f3322')),nu=560,th=3.6,r0=48,fold=.8,rough=.68))
    a=ARMR; P.append(sleeve(g,[lerp(a[3][0],a[4][0],.35),a[4][0],lerp(a[5][0],J['handR'],.8)+(J['handR']-a[4][0])*.05],9.5,3.8,1.5,43,bone='foreR',name='binde',cols=(d0,hexc('#3d2a20'),hexc('#4f3322')),nu=560,th=3.6,r0=48,fold=.8,rough=.68)); return P
# ---------- chain mace: shaft, ring, links, spiked ball
BALLC=p3(516,55,345)
def weapon():
    P=[]; sh=SHAFT; L=np.linalg.norm(TIP-GRIP); a0=GRIP-sh*62; n=int(420/V**.5); X=nrm(np.cross(sh,A(0,1,0))); Y=np.cross(sh,X); at=lambda t:GRIP+sh*t
    p=tube(np.stack([a0,GRIP,TIP-sh*8])*K,lambda t:K*(9.4+.9*np.sin(t*9)+.8*np.sin(t*23)),n=n,m=int(90/V**.5),disp=lambda tt,aa:K*(.5*np.sin(aa*3+tt*4)),col=hexc('#4a3020'),rough=.8,bone='itemR',name='schaft'); q=p.v/K; gr=noise(np.stack([(q-GRIP)@sh*.05,(q-GRIP)@X*.5,(q-GRIP)@Y*.5],-1),1.,3)+.6*noise(np.stack([(q-GRIP)@sh*.08,(q-GRIP)@X*1.4,(q-GRIP)@Y*1.4],-1),1.,4); p.v=p.v+p.normals()*K*(.8*gr)[:,None]; p.col=np.clip(p.col*(1+.45*gr)[:,None],.003,1); P.append(p)
    # leather winding between fist and head, iron sleeve and pommel
    cyl=S3(np.minimum(a0,TIP)-30,np.maximum(a0,TIP)+30,2.); cyl.cap(a0,TIP,10,10,1); P.append(sleeve(cyl,[at(30),at(50),at(70)],6.5,1.2,.3,51,bone='itemR',name='griff',cols=(hexc('#4d3222'),hexc('#38251b')),nu=260,nv=120,th=2.2,r0=22,fold=.3,rough=.75))
    def ring(t0,t1,r,flare=0.,seed=0):
        t=np.linspace(0,1,40); prof=lambda x:K*(r+flare*x+2.0*np.exp(-((x-.06)/.07)**2)+2.0*np.exp(-((x-.94)/.07)**2)); return rusty(tube(np.stack([at(t0),at((t0+t1)/2),at(t1)])*K,prof,n=int(130/V**.5),m=int(110/V**.5),bone='itemR',name='eisen'),seed)
    P+= [ring(L-34,L+3,12.5,1.5,61),ring(-66,-50,12.0,0,62)]
    for k in range(6): a=k*np.pi/3; P.append(rusty(ball(at(L-17)+(X*np.cos(a)+Y*np.sin(a))*13.2,2.7,'itemR',(.1,)*3,'niete'),63+k))
    # eye on the end, then five links down to the ball; everything from the third link on moves with the ball
    top=at(L+7)+A(3,0,-2); v,f=link(at(L+5),sh,X,15,11,3.9,70,24); P.append(rusty(Part(v*K,f,(.1,)*3,bone='itemR',name='oese').orient(),70)); r=18.; bot=BALLC+A(0,0,53)*.0; e=BALLC+A(0,0,50); s0=at(L+15)+A(0,0,-9); nl=5; step=(e-s0)/(nl-.0)
    for i in range(nl):
        c=s0+step*(i+.5); a=np.radians(35 if i%2 else -55); v,f=link(c,-step,A(np.cos(a),np.sin(a),0),np.linalg.norm(step)*.5+6.4,12.6,5.0,72,26); P.append(rusty(Part(v*K,f,(.1,)*3,bone='ball',name='glied').orient(),71+i,pit=.45))
    g=S3(BALLC-A(72,72,72),BALLC+A(72,72,72),V*.62); g.ell(BALLC,(40,40,40),1); g.cap(BALLC+A(0,0,36),BALLC+A(0,0,46),13,11,5); g.ell(BALLC+A(0,0,48.5),(8,8,9),3); g.cap(BALLC+A(-14,0,52),BALLC+A(14,0,52),3.4,3.4,1,op='-')
    k=16; i=np.arange(k)+.5; ph=np.arccos(1-2*i/k); th=np.pi*(1+5**.5)*i; D=np.stack([np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),np.cos(ph)],-1); D=D[D[:,2]<.80]
    for j,d in enumerate(D): u=nrm(np.cross(d,A(.3,.5,.8))); br=j in(4,9,12); g.cap(BALLC+d*36,BALLC+d*((49 if br else 58)+3*np.sin(j*2.3)),11.5,(5.5 if br else .9),2.5); br and g.ell(BALLC+d*55+u*3,(6,6,4.5),1,np.stack([u,np.cross(d,u),d],1),op='-'); g.ell(BALLC+d*39,(12.8,12.8,3.6),1.5,np.stack([u,np.cross(d,u),d],1))
    rg=np.random.default_rng(4)
    for j in range(16): d=nrm(rg.normal(size=3)); g.ell(BALLC+d*42,(rg.uniform(4,9),rg.uniform(4,9),4),2,op='-')      # dents
    for q in(A(.5,.6,-.62),A(.8,-.5,.33),A(-.3,.9,.2)): q=nrm(q); g.cap(BALLC+q*41+nrm(np.cross(q,A(0,.2,1)))*-15,BALLC+q*41+nrm(np.cross(q,A(.3,.2,1)))*15,2.2,.6,1.5,op='-')
    p=rusty(g.mesh('kugel','ball',(.1,)*3,1,1),90,amt=.9,pit=.9); c=np.clip(p.curv(3)*2.5,0,1); p.col=lerp(p.col,hexc('#77706a'),(c*.35)[:,None]); P.append(p); return P
# ---------- vest, straps, chest tusks
def shell(vox,off,th,maskf,seed=0,sm=4.):
    """leather layer on the trunk: smoothed distance to the body, cut by maskf(P)<0"""
    b=body_sd(2.6,False,30.,False); g=S3((-104,-112,ZB-440),(104,112,ZB-200),vox); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=map_coordinates(gaussian_filter(np.minimum(b.d,40),sm/2.6),((I-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n); g.d=(np.abs(d-F(off))-F(th)).astype(F); g.cut(maskf); return g
def vest():
    def m(P):
        r=ZB-P[:,2]; y=P[:,1]; ay=np.abs(y); lim=np.interp(r,[225,250,290,330,372],[66,70,78,82,90]); return np.maximum(np.maximum(ay-lim+2.5*noise(P,.06,4),(r-388)),215-r)*.7
    g=shell(V*.7,4.5,3.0,m)
    def det(P):
        r=ZB-P[:,2]; y=P[:,1]; w=noise(P,.03,6)*5; sm=0
        for a,b_ in((-20,.55),(38,-.42),(-62,.1)): u=np.abs(y-a-(r-300)*b_+w); sm=sm-1.6*np.exp(-(u/1.6)**2)+1.1*np.exp(-((u-4.6)/2.0)**2)*(.6+.4*np.sign(np.sin(P[:,2]*1.1)))
        fold=2.2*np.sin((r-w*2.2+.35*np.abs(y))*.30)*sst(318,350,r)+1.3*noise(P*[1,1,2.2],.035,8); return sm+fold
    g.band(det,8); p=leather(g.mesh('weste','chest',LEA,1,200,rough=.6),3,hexc('#33251e'),hexc('#6b4128'),.55); P=[p]
    b=body_sd(2.6,arms=False)
    def onto(f,row,off):
        o=A(150,f-CF,ZB-row)
        for _ in range(80): o=o-A(1,0,0)*max(min(float(b.at(o[None])[0])-off,6),0.)
        return o
    for i,(a,m_,e,r) in enumerate((((238,303),(262,292),(293,276),6.6),((234,328),(262,319),(303,297),7.2),((241,346),(270,341),(309,320),7.0))):
        q=[onto(*a,13),onto(*m_,16),onto(lerp(m_[0],e[0],.55),lerp(m_[1],e[1],.45),16.5),onto(*e,13)]; P.append(tusk(q,r,'chest',110,36,20+i,True,name='rippe')); ax=nrm(q[3]-q[2]); P.append(cord(lerp(q[2],q[3],.72),ax,r*.80,'chest',3,1.7,6,i,1.)); P.append(cord(lerp(q[0],q[1],.55),q[1]-q[0],r*.86,'chest',2,1.3,4,i+5,1.)) if i!=1 else None
        for k in(-1,1): P.append(twist([lerp(q[2],q[3],.75)+A(0,0,k*2),onto(e[0]+7,e[1]+5+k*7,9),onto(e[0]+15,e[1]+3+k*13,7)],[1.7,1.6,1.2],'chest','schnur',.3,60,10,.3,CORD,0.,.85))
    return P
# ---------- scarf and back cloth
def zig(u,v,period=17.,amp=1.):
    """painted band: two lines and a zigzag, v in -1..1 across"""
    z=np.abs(((u/period)%1)*2-1)*1.1-.55; return np.clip(np.maximum.reduce([1-np.abs(v-z)/.24,1-np.abs(np.abs(v)-.93)/.10,0*v])*3,0,1)
def scarf():
    P=[]; b=body_sd(2.6,False,34.); nu,nv=int(1000/V**.5),int(230/V**.5); a=np.linspace(0,2*np.pi,nu,endpoint=False); v=np.linspace(0,1,nv)
    # upper (inner) and lower (outer) edge round the neck, angle 0 = front, + = his left
    deg=np.degrees(a); I=lambda ys:np.interp(deg,[0,30,60,90,125,155,180,205,235,270,300,330,360],ys)
    Up=np.stack([I([62,58,40,8,-30,-58,-66,-58,-30,8,40,58,62]),I([0,30,55,66,58,30,0,-30,-58,-66,-55,-30,0]),ZB-I([212,206,190,176,168,168,169,168,168,176,190,206,212])],-1)
    Lo=np.stack([I([92,86,62,12,-40,-78,-88,-78,-40,12,62,86,92]),I([-2,44,82,102,88,46,0,-46,-88,-98,-82,-46,-2]),ZB-I([278,260,228,198,198,212,222,212,200,208,234,264,278])],-1)
    k=int(nu/40); sm=lambda X:np.stack([gaussian_filter(X[:,i],k,mode='wrap') for i in range(3)],-1); Up,Lo=sm(Up),sm(Lo); out=nrm(np.stack([np.cos(a),np.sin(a),0*a+.75],-1)); t=v[None,:,None]; Q=Up[:,None]*(1-t)+Lo[:,None]*t+out[:,None]*(17*np.sin(np.pi*t**.8)); q=Q.reshape(-1,3)
    for _ in range(14): d=b.at(q); G_=b.grad(q); q=q+G_*np.clip(9.5-d,0,4)[:,None]*.8
    Q=q.reshape(nu,nv,3); Q=np.stack([gaussian_filter(Q[...,i],(nu/160,nv/50),mode=('wrap','nearest')) for i in range(3)],-1)
    ang=a[:,None]; C_=np.stack([np.cos(ang)*1.6+0*v,np.sin(ang)*1.6+0*v,0*ang+v*1.2],-1); w=noise(C_,1.1,3)*.9+noise(C_,2.3,5)*.35; u=v[None]*3.7+w*1.15+.95*np.sin(ang*1+.8)+.55*np.sin(2*ang+2); f=falte(u*1.7+.3*w); f2=falte(u*4.1+w*3+1); am=.75+.6*noise(C_,1.7,31); H=6.0*f*am+1.5*f2*am+1.0*streak(Q.reshape(-1,3),nrm(np.gradient(Q,axis=0)).reshape(-1,3),.14,4,4,3.).reshape(nu,nv)*.6
    ends=np.sin(np.pi*np.clip(v,0.02,.98))**.35; p=sheet(Q*K,3.4*K,H*ends[None]*K,wu=True,edge=3*K,col=GOLD,rough=.92,team=1.,bone='chest',c=np.array([0,0,(ZB-260)*K]),name='schal'); P.append(clothcol(p,7))
    b=body_sd(2.6,False,34.,False)
    top=lambda y:np.interp(y,[-90,0,90],[196,186,196])
    def folds(Y,r,q): yy=Y.ravel(); rr=r.ravel(); c=yy*np.interp(rr,[180,260,350],[.055,.085,.10])+1.3*noise(q,.016,4)+.4*noise(q,.05,5); z=np.clip((rr-190)/60,0,1); drape_=np.abs(np.sin((rr-.0042*yy**2*-1.0*0-np.sqrt((yy-8)**2*.32+200)*-.0-(-np.abs(yy-10)*.52))*.085*np.pi/2+.5*noise(q,.02,8)))**.7; return (falte(c*.8)*5.5*z*(.8+.6*noise(q,.02,31))+(1-z)*3.*(drape_*2-1)+1.4*falte(c*2.1+1)*z).reshape(Y.shape)
    def mask(Y,r,q):
        hem=np.interp(Y,[-88,-70,-52,-34,-14,8,30,48,64,84],[300,312,352,338,300,306,318,352,330,262]); w=np.interp(r,[180,205,232,300,360],[52,66,84,74,60]); rg=ragged(q,.045,33,15).reshape(Y.shape); e=np.maximum((r-hem)+rg*1.1,(np.abs(Y)-w)*1.1+rg*sst(215,260,r)*.8); return np.maximum(e*.55,(top(Y)-r)*.8)
    g=curtain(b,V*.62,-100,100,178,372,-1,9.,lambda Y,r:np.interp(r,[180,215,250,300,370],[60,86,95,92,84]),mask,folds,1.05,3); p=g.mesh('umhang','capeA',GOLD,1,150,rough=.92,team=1.); q=p.v/K; r=ZB-q[:,2]; y=q[:,1]
    # band follows a V across the back
    c=r-(222+44*np.sqrt(np.clip(1-((y-0)/92)**2,0,1))**1.0+0-22); wn=noise(q,.05,3)*2; z=zig(y*.85+wn,(c+wn)/14.5); wear=np.clip(.80+.7*noise(q,.22,9),0,1); p=clothcol(p,9); k_=(z*wear*.92*(np.abs(c)<17)*(q[:,0]<-30))[:,None]; p.col=lerp(p.col,hexc('#241a14'),k_); p.team=p.team*(1-k_[:,0]*.92); P.append(p); return P
# ---------- shoulder: leather pad, two arched tusks
def shoulder():
    b=body_sd(2.6,False,34.); c=p3(794,380,262); g=S3(c-A(75,62,60),c+A(75,75,82),V*.6); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=map_coordinates(gaussian_filter(np.minimum(b.d,40),2.2),((I-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n)
    P=[]
    for i,(off,r0,r1,y0) in enumerate(((6.5,218,287,352),(12.5,196,262,342))):
        h=S3(c-A(75,62,60),c+A(75,75,82),V*.6); h.d=(np.abs(d-F(off))-F(2.4)).astype(F)
        def m(P_,r0=r0,r1=r1,y0=y0,i=i):
            r=ZB-P_[:,2]; an=np.arctan2(P_[:,1]-c[1]+22,P_[:,0]-c[0]); sc=np.abs(np.sin(an*2.6+.6+i)); return np.maximum(np.maximum(r-(r1-13*(1-sc)**1.0)+2*noise(P_,.07,i),(y0-CF)-P_[:,1]),r0-60-r)*.7
        h.cut(m); h.band(lambda P_,i=i,r1=r1:(lambda r,an:1.6*np.exp(-((r-(r1-13*(1-np.abs(np.sin(an*2.6+.6+i))))+6)/2.2)**2)+1.2*noise(P_,.05,i+5))(ZB-P_[:,2],np.arctan2(P_[:,1]-c[1]+22,P_[:,0]-c[0])),7); P.append(leather(h.mesh('schulter','armL',LEA,1,200),13+i,hexc('#3a281e'),hexc('#7a4a2a'),.75))
    T=[([(728,352,276),(742,362,240),(770,388,208),(806,408,203),(838,398,222),(852,384,248)],11.5),([(742,372,283),(752,392,250),(776,418,232),(808,428,230),(838,424,250),(850,414,284)],12.5)]
    for i,(q,r) in enumerate(T):
        Q=np.array([p3(*x) for x in q])
        for _ in range(12): Q=Q+b.grad(Q)*np.clip(17+3*i-b.at(Q),0,6)[:,None]*np.array([.35,.8,1,1,.8,.35])[:,None]
        cc=spline(Q,60); P.append(tusk(Q,r,'armL',210,48,40+i,True)); [P.append(cord(cc[k],cc[k+1]-cc[k-1],r*(.94 if abs(k-30)<14 else .88),'armL',5,1.55,10,k+i)) for k in((20,37) if i==0 else (18,33))]
        if i: T0=cc
        else: T1=cc
    for k0,k1 in((20,18),(37,33)): P.append(twist([T1[k0]+A(0,3,3),lerp(T1[k0],T0[k1],.5)+A(0,7,7),T0[k1]+A(0,3,3)],1.8,'armL','schnur',.3,60,12,.3,CORD,0.,.85))
    return P
# ---------- belt cloth, knot, hanging strips, leather skirt
def ring(g,rowf,off,n=160,c=(0,0),a0=0,a1=2*np.pi):
    a=np.linspace(a0,a1,n); z=ZB-np.array([rowf(q) for q in a]); D=np.stack([np.cos(a),np.sin(a),0*a],-1); r=np.full(n,150.); B=np.c_[c[0]+0*a,c[1]+0*a,z]
    for _ in range(70): r-=np.clip(g.at(B+D*r[:,None])-off,-6,7)*.75
    r=gaussian_filter(r,3,mode='wrap' if a1-a0>6.2 else 'nearest'); return B+D*r[:,None]
def flap(g,a0,wd,r0,r1,off,flare,seed,bone,nu=150,nv=110):
    """one hanging leather piece of the skirt; pointed, torn at the edge"""
    nu,nv=int(nu/V**.5),int(nv/V**.5); u=np.linspace(0,1,nu); s=np.linspace(-1,1,nv); row=lerp(r0,r1,u); w=wd*np.interp(u,[0,.25,.5,.8,1],[.85,1.,.84,.42,.03]); top=ring(g,lambda a:r0,0,240,(-18,0)); rt=np.hypot(top[:,0]+18,top[:,1]); at_=np.linspace(0,2*np.pi,240); jag=noise(np.stack([u*9,0*u+seed,0*u],-1),1.,seed)*.12+noise(np.stack([u*26,0*u+seed,0*u],-1),1.,seed+2)*.10
    jr=noise(np.stack([u*9,0*u+seed+5,0*u],-1),1.,seed)*.12+noise(np.stack([u*26,0*u+seed+5,0*u],-1),1.,seed+3)*.10; W=np.where(s[None]<0,(w*(1+jag*np.clip(u*3,0,1.6)))[:,None],(w*(1+jr*np.clip(u*3,0,1.6)))[:,None]); A_=a0+s[None]*W; Rr=np.interp(A_%(2*np.pi),at_,rt); R0=Rr+off+flare*(u[:,None]**1.1); P=np.stack([-18+np.cos(A_)*R0,np.sin(A_)*R0,ZB-row[:,None]-6*np.abs(s[None])**2*np.clip(1-u[:,None]*2,0,1)+0*A_],-1); q=P.reshape(-1,3)
    b=body_sd(2.6,False,34.,False) if not hasattr(flap,'b') else flap.b; flap.b=b
    for _ in range(10): q=q+b.grad(q)*np.clip(off*.6+2-b.at(q),0,4)[:,None]*.8
    P=q.reshape(nu,nv,3); bend=3.*np.sin(s[None]*2.2+seed)*u[:,None]+1.6*noise(P,.04,seed)+1.4*np.exp(-(s[None]/.05)**2)*(1-u[:,None]); return leather(sheet(P*K,3.4*K,bend*K,edge=2.6*K,col=LEA,rough=.65,bone=bone,c=np.array([-.05,0,(ZB-440)*K]),name='schurz'),seed,hexc('#33251e'),hexc('#6b4128'),.8)
# leather skirt: long pointed pieces below, short ones laid over them like scales
SCHURZ=[(sg*(a+d),w,398,r1+e,6,f) for sg,d,e in((1,0,0),(-1,.05,-7)) for a,w,r1,f in((.40,.27,512,10),(.82,.29,524,20),(1.24,.30,506,27),(1.66,.30,528,27),(2.08,.29,512,22),(2.50,.28,540,15),(2.92,.24,520,10))]+[(sg*(a+d),w,398,r1+e,15,f) for sg,d,e in((1,0,0),(-1,-.04,6)) for a,w,r1,f in((.60,.25,462,16),(1.02,.27,474,25),(1.45,.28,460,31),(1.87,.28,476,29),(2.30,.27,464,23),(2.72,.25,480,16))]
def belt():
    P=[]; g=body_sd(2.6,False,34.,False); row=lambda a:np.interp(np.cos(a),[-1,-.4,.3,1],[384,388,392,396]); w=sin_=np.sin
    for i,(dr,of,r,tn) in enumerate(((-14,8,7.6,.030),(-2,10,8.6,.026),(9,9,7.6,.034))):
        q=ring(g,lambda a:row(a)+dr+4*np.sin(a*2+i*1.7)*(np.cos(a)<.75)*(1),of,160,(-18,0)); P.append(clothcol(twist(np.r_[q[:-1],q[:1]],r,'hips','guertel',tn,820,44,.30),30+i))
    f=ring(g,lambda a:397,13,7,(-18,0),-.1,.1)[3]; c=f+A(3,-1,0); P.append(clothcol(ball(c,14,'hips',GOLD,'knoten',30,0,.92),40)); P[-1].team[:]=1
    for k,(n,ro,rt,of) in enumerate((((.2,.85,.5),14,6.4,(1,-4,0)),((.2,.85,.5),14.5,6.,(1,5,2)),((.35,-.75,.6),15,6.4,(3,-3,-1)),((.35,-.75,.6),14.5,6.,(3,6,-4)),((.25,.05,1.),17,6.4,(0,0,9)),((.95,.1,.2),17.5,5.6,(1,0,0)))):
        n=nrm(A(*n)); a=nrm(np.cross(n,A(1,.1,.2) if abs(n[0])<.9 else A(0,1,0))); b_=np.cross(n,a); t=np.linspace(0,2*np.pi,25); P.append(clothcol(twist([c+A(*of)+(a*np.cos(q)+b_*np.sin(q))*ro for q in t],rt,'hips','knoten',.014,280,40,.22),41+k))
    P+= [flap(g,a,w_,r0,r1,o_,fl,60+i,'skirtF' if abs(a)<1.5 else 'skirtB') for i,(a,w_,r0,r1,o_,fl) in enumerate(SCHURZ)]; return P
def tails():
    b=body_sd(2.6,False,34.,False); P=[]
    fo=lambda Y,r,q:(lambda c,z:(falte(c*.62)*5.6*z*(.8+.7*noise(q,.018,31))+1.3*falte(c*1.7+1)*z+1.6*noise(q,.035,9)).reshape(Y.shape))(Y.ravel()*np.interp(r.ravel(),[400,460,560,640],[.19,.125,.10,.11])+1.2*noise(q,.013,4)+.4*noise(q,.05,6),np.interp(r.ravel(),[400,430],[.35,1.]))
    def mf(Y,r,q): rg=ragged(q,.05,51,14).reshape(Y.shape); Y=Y+3-3*noise(q,.02,2).reshape(Y.shape); wl=np.interp(r,[405,430,480,530,580,620,656],[10,17,23,25,24,14,2]); wr=np.interp(r,[405,430,480,515,560,590,656],[10,17,30,38,22,18,2]); return np.maximum(np.maximum(-Y-wl,Y-wr)+rg*np.interp(r,[420,500],[.1,1.]),(r-655)+rg)*.55
    P.append(clothcol(curtain(b,V*.6,-46,56,404,662,1,6.,lambda Y,r:np.interp(r,[400,440,520,660],[60,64,62,58])-np.abs(Y)*.06,mf,fo,.86,5).mesh('bahnV','skirtF',GOLD,1,150,rough=.92,team=1.),51))
    def mb(Y,r,q): rg=ragged(q,.05,57,14).reshape(Y.shape); wl=np.interp(r,[392,430,470,500,520],[22,34,36,20,-8]); wr=np.interp(r,[392,430,500,560,600,645],[14,24,40,40,20,2]); return np.maximum(np.maximum(-Y-wl,Y-wr)+rg*np.interp(r,[410,480],[.1,1.]),(r-640)+rg)*.55
    P.append(clothcol(curtain(b,V*.6,-48,60,392,650,-1,7.,lambda Y,r:np.interp(r,[390,430,480,560,650],[84,96,102,98,92])+np.where(Y<0,0,6)-0*Y,mb,fo,.86,7).mesh('bahnH','skirtB',GOLD,1,150,rough=.92,team=1.),52))
    # strip over his right hip
    n1,n2=int(330/V**.5),int(90/V**.5); u=np.linspace(0,1,n1); c=spline([pc(705,-46,397),pc(706,-80,420),pc(700,-108,462),pc(690,-128,508),pc(682,-138,552)],n1); s=np.linspace(-1,1,n2); wd=np.interp(u,[0,.2,.6,.85,1],[6,11,16,12,2]); j=noise(np.stack([u*14,0*u,0*u],-1),1.,3)*.35+noise(np.stack([u*40,0*u,0*u],-1),1.,4)*.3; j2=noise(np.stack([u*14,0*u+9,0*u],-1),1.,3)*.35+noise(np.stack([u*40,0*u+9,0*u],-1),1.,4)*.3; T=nrm(np.gradient(c,axis=0)); la=nrm(np.cross(T,A(.55,-.8,.1))); W=np.where(s[None]<0,(wd*(1+j*np.clip(u*2,0,1)))[:,None],(wd*(1+j2*np.clip(u*2,0,1)))[:,None]); Q=c[:,None]+la[:,None]*(s[None]*W)[...,None]; q=Q.reshape(-1,3)
    for _ in range(12): q=q+b.grad(q)*np.clip(15-b.at(q),0,4)[:,None]*.8
    Q=q.reshape(n1,n2,3); f=falte(s[None]*1.25+noise(Q,.03,3)*.7)*3.4*np.clip(u*5,.3,1)[:,None]; P.append(clothcol(sheet(Q*K,2.8*K,f*K,edge=2*K,col=GOLD,rough=.92,team=1.,bone='skirtF',c=np.array([-.05,0,(ZB-470)*K]),name='bahnS'),53)); return P
def hidefur():
    """second pass: no hair under or through what is worn"""
    H=lambda k:pickle.load(open(f'cache/hyaene_{k}.pkl','rb')); cov=[p for k in('scarf','vest','shoulder','belt','wraps','tails') for p in H(k) if p.name not in('schnur','rippe')]; T=cKDTree(np.concatenate([q.v[::7]/K for q in cov]))
    for k in('fur','headfur','mane'):
        P=H(k)
        for p in P:
            rows=18; v=p.v.reshape(-1,rows,3)/K; r0=v[:,:3].mean(1); r1=v[:,9:12].mean(1); r2=v[:,-3:].mean(1); up=nrm(r1-r0); hit=np.isfinite(T.query(r1,distance_upper_bound=4.)[0])|np.isfinite(T.query(r2,distance_upper_bound=3.2)[0])
            # root below the cloth: look outwards
            c=body_sd(4.) if k=='fur' and not hasattr(hidefur,'b') else getattr(hidefur,'b',None)
            if k=='fur': hidefur.b=c
            if k!='headfur' and hidefur.b is not None:
                N=hidefur.b.grad(r0)
                for h in(5.,10.,15.): hit|=np.isfinite(T.query(r0+N*h,distance_upper_bound=4.6)[0])
            if k=='mane': hit&=(ZB-r0[:,2]>172)
            weg(p,rows,hit); print(p.name,'weg',round(hit.mean(),2))
        pickle.dump(P,open(f'cache/hyaene_{k}.pkl','wb'),4)
GROUPS=dict(body=body,vest=vest,scarf=scarf,shoulder=shoulder,belt=belt,tails=tails,fur=fur,head=head,face=face,headfur=headfur,mane=mane,tail=tail,feet=feet,hands=hands,wraps=wraps,weapon=weapon)
def load(which=None):
    out=[]
    for k in(which or GROUPS): out+=pickle.load(open(f'cache/hyaene_{k}.pkl','rb'))
    return out
if __name__=='__main__':
    baue(sys.modules['__main__']); hidefur()
