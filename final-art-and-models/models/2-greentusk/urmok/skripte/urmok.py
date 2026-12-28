"""Urmok, shaman of the Greentusks, after bilder/v3/orcs-urmok-v4-modellblatt.png; newer than the sheet (menu painting v6): ragged cracks instead of stars, both forearms wrapped, empty hands.
Everything stands in the pixels of the sheet: 1 unit = 1 px = 3.1 mm, X forward (770-px of the side view), Y his left (px-240 of the front view), Z up (865-row). python urmok.py [part ...] builds and caches in urmok/"""
import sys,os,pickle,copy,numpy as np
import gorrak as GO
from gorrak import *
D_='urmok'; V=float(os.environ.get('V','1.8')); SH=os.environ.get('SHEET','/root/w/ref/orcs-urmok-v4-modellblatt.png')
q3=lambda px,y,r:A(770-px,y,865-r); weave=lambda P:.6*GO.weave(P); IRON=hexc('#4a4644')
HIP=lambda s:A(-8,s*62,300); KNEE=lambda s:A(46,s*92,186); HEEL=lambda s:A(-52,s*102,62); BALL=lambda s:A(34,s*108,20)
TOES=((-34,58,12.5),(-11,72,13),(13,72,12.5),(35,60,11.5))
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-150-e,-172-e,-4),(200+e,172+e,560),vox,m=m)
    g.ell(A(38,0,440),(82,98,86),1,rot('y',24)); g.ell(A(18,0,350),(72,80,78),40); g.ell(A(-8,0,292),(62,80,58),34); g.ell(A(-14,0,480),(70,96,58),30)
    g.limb([(A(70,0,468),52,54),(A(118,0,486),46,48),(A(160,0,502),42,44)],20)      # neck, head hangs forward
    for s in(1,-1):
        g.ell(A(34,s*98,488),(42,38,38),18); mu(g,A(120,s*26,520),A(80,s*52,440),15,10,.8); mu(g,A(104,s*18,462),A(70,s*44,424),11,8)
        g.ell(A(88,s*36,420),(30,40,30),12)      # chest
        for k in range(6): g.cap(A(96-k*7,s*14,392-k*15),A(48-k*4,s*(80-k*2),404-k*15),5,4.5,6)
        for k in range(3): g.ell(A(78-k*6,s*13,372-k*27),(9,13,14),9)
        g.limb([(HIP(s),52,46),(A(18,s*78,250),45,42),(A(36,s*88,212),36,34),(KNEE(s),31,30)],16)
        mu(g,A(24,s*106,290),A(48,s*104,196),22,8,.8); mu(g,A(34,s*66,284),A(52,s*82,204),20,8,.9); mu(g,A(-34,s*78,284),A(16,s*96,200),24,9)
        g.ell(A(68,s*92,188),(16,21,22),5); g.ell(A(58,s*92,160),(12,15,11),6)
        g.limb([(KNEE(s),30,29),(A(22,s*95,150),27,25),(A(-16,s*99,104),18,17),(HEEL(s),16.5,17)],12)
        mu(g,A(26,s*108,176),A(-28,s*110,90),17,6,.9); mu(g,A(2,s*84,172),A(-34,s*92,92),19,7,.9); mu(g,A(50,s*92,158),A(-18,s*101,84),9,6); g.cap(A(-26,s*100,124),A(-62,s*102,60),8,10,7)
        for d in(1,-1): g.ell(A(-46,s*102+d*19,64),(10,7,10),4)
        g.ell(A(-62,s*102,24),(23,22,26),8); g.limb([(A(-54,s*102,50),21,21),(A(-22,s*104,38),21,24),(A(14,s*106,27),20,34)],10); g.ell(A(20,s*107,20),(28,42,18),9)
        for y,p,r in TOES:
            a=A(4,s*(106+y*.55),32); b=A(p-28,s*(106+y*.95),24); c=A(p-4,s*(106+y*1.05),15); g.cap(A(-24,s*(103+y*.25),52),a,4.5,5.5,6); g.cap(a,b,r*1.05,r,6); g.ell(b+A(0,0,3),(r*1.14,r*1.12,r*1.08),3); g.cap(b,c,r*.96,r*.92,2.6); g.ell(c+A(0,0,1),(r*1.03,r,r*.96),2.6)
    if fine:
        for s in(1,-1):
            vein(g,[A(34,s*118,176),A(4,s*120,146),A(-26,s*119,108),A(-30,s*120,74),A(-4,s*126,48)],1.7); vein(g,[A(60,s*106,262),A(74,s*98,226),A(72,s*108,202)],1.5); vein(g,[A(44,s*78,160),A(16,s*76,130),A(-16,s*82,94)],1.5)
        def f(P):
            x,y,z=P.T; ay=np.abs(y); kn=np.hypot(x-60,z-184); an=np.hypot(x+56,z-60); neck=np.exp(-((x-118)/46)**2)*(z<520); return 1.0*skinfine(P,.9)-2.*(np.abs(np.sin((z-.7*x)*.28+1.6*noise(P,.04,4)))**.5-.5)*np.exp(-((an-20)/14)**2)-1.8*(np.abs(np.sin(kn*.30+noise(P,.05,4)*1.4))**.5-.5)*np.exp(-((kn-20)/14)**2)-2.4*(np.abs(np.sin((x+.5*z)*.13+1.5*noise(P,.03,6)))**.5-.5)*neck
        g.band(f)
    g.cut(lambda P:2.0-P[:,2]); return g
# ---------------- arms: long, thin at the wrist, huge open hands
HS=1.0; HR=rot('y',-20)      # hands hang forward
def arm_ps(L):
    s=1 if L else -1; return [(A(x,s*y,z),a,b) for x,y,z,a,b in((36,112,496,42,38),(24,136,446,38,34),(2,154,400,30,28),(-16,166,366,29,27),(4,172,332,33,29),(40,176,266,27,24),(68,178,214,20,18),(82,178,184,18.5,17))]
def hq(L): s=1 if L else -1; w=arm_ps(L)[-1][0]; return lambda x,y,z:w+HR@(A(x,s*y,z)*HS)
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; ps=arm_ps(L); q3_=lambda x,y,z:A(x,s*y,z); P=np.array([q[0] for q in ps]); e=(m-9); g=S3(P.min(0)-A(66+e,70+e,190),P.max(0)+A(112+e,66+e,56+e),vox,m=m); g.limb(ps,14)
    mu(g,q3_(30,122,500),q3_(8,154,412),30,9,.85); mu(g,q3_(44,130,456),q3_(8,162,380),20,6,.9); mu(g,q3_(-2,140,462),q3_(-24,164,384),20,6,.9); g.ell(q3_(-34,168,364),(14,16,17),7)
    mu(g,q3_(22,166,356),q3_(62,176,232),20,6,.85); mu(g,q3_(-10,180,350),q3_(44,186,236),19,6,.9); mu(g,q3_(-6,158,346),q3_(50,166,240),18,6); g.ell(q3_(66,192,200),(9,8,9),5)
    q=hq(L); h=HS; g.ell(q(6,2,-36),A(39,23,44)*h,12,HR); T=[]; KN_=[]
    for i,(dx,dz,ln) in enumerate(((-34,-58,-6),(-12,-66,4),(12,-66,5),(34,-58,-8))):
        b0=q(dx*.7+3,4,-32); b1=q(dx+3,13,dz); b2=q(dx*1.16+5,17,dz-36-ln); b3=q(dx*1.24+9,8,dz-66-ln*1.5); b4=q(dx*1.24+13,-7,dz-90-ln*1.7); f=.80
        g.cap(b0,b1,16*h*f,15.5*h*f,7); g.ell(b1+A(2,s*4,2),A(17,15,17)*h*f,5); g.cap(b1,b2,13.6*h*f,12.6*h*f,2.4); g.ell(b2+A(0,s*2.5,0),A(16.4,14.6,15.4)*h*f,4); g.cap(b2,b3,12.4*h*f,11.8*h*f,2.4); g.ell(b3+A(1,s*1.5,0),A(14.4,13,13.6)*h*f,3.4); g.cap(b3,b4,11.4*h*f,9.2*h*f,2.4); T.append((b3,b4)); KN_.append((b1,b2,b3)); g.cap(q(dx*.25,8,-8),b1+A(0,s*5,3),3.6,4.,4)
    t0,t1,t2,t3=q(28,-6,-20),q(52,-22,-46),q(60,-28,-78),q(63,-33,-104); g.cap(t0,t1,17*h,13*h,10); g.ell(t1+A(2,-s,1),A(14.5,13.6,14)*h,4); g.cap(t1,t2,11.6*h,10.6*h,3); g.ell(t2,A(12.6,12,12.6)*h,3); g.cap(t2,t3,10.4*h,8.4*h,2.4); T.append((t2,t3)); KN_.append((t1,t2))
    if fine:
        vein(g,[q3_(46,128,440),q3_(34,150,404),q3_(18,166,370),q3_(36,184,316),q3_(58,190,260)],2.1); vein(g,[q3_(4,168,430),q3_(-6,180,392),q3_(4,188,346)],1.8); [vein(g,[q(a,12,-4),q(b,20,-26),q(c,21,-50)],1.7) for a,b,c in((-10,-20,-23),(4,2,-1),(14,22,23))]
        z0=ps[-1][0]
        def fing(P):
            o=0
            for bs in KN_:
                for b in bs: d=P-b; o=o-1.5*np.exp(-((d**2).sum(1))/(17*h)**2)*(np.abs(np.sin((d[:,2]+.25*d[:,0])*.36+1.4*noise(P,.05,3)))**.45-.55)*(P[:,2]<z0[2]-34)
            return o
        el=ps[3][0]; g.band(fing); g.band(lambda P:skinfine(P,.9)-1.9*(np.abs(np.sin((P[:,2]+.35*P[:,0])*.27+1.5*noise(P,.04,3)))**.5-.5)*np.exp(-(((P-z0)@A(.4,0,-.9)-4)/16)**2)-1.8*(np.abs(np.sin(np.linalg.norm(P-el,axis=1)*.26+1.6*noise(P,.04,8)))**.5-.5)*np.exp(-((np.linalg.norm(P-el,axis=1)-30)/14)**2))
    return g,T,ps[-1][0]
def body(): return [torso_sd(V).mesh('body','chest',SKIN,2,1,rough=.62)]
def arms(): return [arm_sd(L,V*.85)[0].mesh('arm','arm'+'RL'[L],SKIN,1,1,rough=.62) for L in(True,False)]
def claws():
    P=[]
    for s in(1,-1):
        for y,p,r in TOES: P.append(claw('toes'+'LR'[s<0],A(p-2,s*(106+y*1.06),17),A(1,s*y*.003,.05),32,r*.80,A(0,0,-1.1)))
    for L in(True,False):
        for a,b in arm_sd(L,6.,False)[1]: d=nrm(b-a); P.append(claw('claw'+'RL'[L],b-d*3,d,33,7.6,A(-.1,-(1 if L else -1)*.35,-.1)))
    return P
# ---------------- head
h=lambda px,y,r:A(770-px,y,865-r)
def face_sd(vox,fine=True):
    """an old ape's head: low heavy brow, wide long muzzle, thrust out lower jaw"""
    g=S3((112,-102,402),(282,102,584),vox,m=9)
    g.ell(h(608,0,336),(56,50,54),1,rot('y',12)); g.ell(h(578,0,320),(42,43,34),16,rot('y',28)); g.ell(h(568,0,372),(36,42,36),14); g.ell(h(545,0,402),(30,35,24),12)
    for s in(1,-1):
        g.cap(h(610,s*36,404),h(568,s*40,428),20,17,18); g.cap(h(568,s*40,428),h(524,s*22,434),17,14,16)      # heavy jaw
        g.ell(h(552,s*37,362),(17,15,12),12,rot('z',s*35)); g.cap(h(556,s*42,358),h(594,s*47,350),8,8,14)
        c=[h(566,s*45,330),h(546,s*38,331),h(533,s*25,336),h(528,s*11,343)]; r=[6,10.5,11.5,8.]
        for a,b,p,q in zip(c[:-1],c[1:],r[:-1],r[1:]): g.cap(a,b,p,q,7.)
        for k,(dz,am) in enumerate(((-17,4.4),(-29,3.8),(-40,3.2))): g.cap(h(548+k*8,s*36,333+dz),h(537+k*8,s*10,341+dz),am,am,7)      # folds of the forehead
        g.ell(h(534,s*29,350),(12,13.5,7.),3,rot('x',-s*16),op='-')
        g.cap(h(544,s*41,343.4),h(533,s*27,346.2),3.4,3.8,2); g.cap(h(533,s*27,346.2),h(531,s*14,353.5),3.6,3.,2)
        g.cap(h(544,s*41,352.5),h(534,s*28,357.5),2.8,3.,2); g.cap(h(534,s*28,357.5),h(531,s*15,357.5),3.,2.6,2)
        for k in range(3): g.cap(h(539+k*3,s*(17+k*3),362+k*6),h(548+k*5,s*(38+k*2),368+k*6),2.4,2.6,4)      # bags under the eyes
    g.cap(h(532,0,346),h(524,0,360),11,12.5,8); g.ell(h(517,0,366),(12,17,11),7)      # broad ape nose
    for s in(1,-1):
        c=[h(511,s*7,357),h(511,s*16,358),h(518,s*21.5,365),h(520,s*18.5,374),h(512,s*9,378)]
        for a,b in zip(c[:-1],c[1:]): g.cap(a,b,5.2,5.2,3)
        g.ell(h(508.5,s*10.4,367.5),(11,6.4,6.4),1.6,rot('x',s*28),op='-')
    g.ell(h(511.5,0,367),(4.5,3.4,8),2)
    g.ell(h(534,0,390),(25,33,21),9)
    P_=lambda L,s:[h(a,s*b,r) for a,b,r in L]
    up=[(512,0,397),(513,11,397.5),(518,23,401),(530,34,408),(545,39,418)]; lo=[(504,0,423),(505,12,423),(511,25,423.5),(524,36,424),(542,41,427)]; cav=[(513,0,408),(514,11,408.5),(519,23,411),(531,33,415.5),(546,38,421)]
    g.ell(h(530,0,428),(28,36,15),8)
    for s in(1,-1):
        c=P_(up,s); [g.cap(a,b,p,q,5) for a,b,p,q in zip(c[:-1],c[1:],[5.4,5.6,5.2,4.4],[5.6,5.2,4.4,3.])]
        c=P_(cav,s); [(g.cap(a+A(14,0,0),b+A(14,0,0),p,q,1.8,op='-'),g.cap(a-A(11,0,0),b-A(11,0,0),p*1.3,q*1.2,2,op='-')) for a,b,p,q in zip(c[:-1],c[1:],[7.4,7.2,5.8,3.6],[7.2,5.8,3.6,1.2])]
        c=P_(lo,s); [g.cap(a,b,6.4,6.,4) for a,b in zip(c[:-1],c[1:])]
        c=P_([(500,1,434),(503,14,434.5),(512,28,437)],s); [g.cap(a,b,1.9,1.9,3.,op='-') for a,b in zip(c[:-1],c[1:])]
        g.ell(h(513,s*7,442),(15,14,9),9)
        for q,r,k in(([(526,11,362),(527,26,366),(536,38,366)],1.8,3),([(520,23,372),(524,31,386),(532,37,398),(546,42,412)],2.4,3.6),([(530,14,326),(524,5,344)],1.7,2.6),([(552,44,376),(566,46,396),(586,45,412)],2.,4.),([(518,14,384),(520,18,394)],1.4,2.6)):
            c=g.snap(spline(np.array([h(a,s*b,z) for a,b,z in q]),20),.2); [g.cap(a,b,r,r,k,op='-') for a,b in zip(c[:-1],c[1:])]
        b=h(592,s*46,338); t=h(622,s*92,300); ax=nrm(t-b); n=nrm(A(.84,s*.42,.05)); n=nrm(n-ax*(n@ax)); w=np.cross(ax,n); R=np.stack([n,w,ax],1); L=np.linalg.norm(t-b); f=lambda u:lerp(b,t,u)
        g.cap(b,f(.25),11,11,7); g.ell(f(.36),(6.5,18.,L*.42),5,R); g.cap(f(.45),f(1.04),8.5,1.2,5); g.ell(f(.38)+n*6.6,(6.2,12.4,L*.33),2.2,R,op='-'); g.cap(f(.45)+n*6,f(.88)+n*3.6,4.2,1.2,2,op='-'); g.cap(b+n*6,f(.25)+n*9,4.,3.6,3)
        sd=w*np.sign(-w[2]); [g.ell(f(k)+sd*e,(18,r,r*.8),1.2,R,op='-') for k,e,r in((.44,18.,3.2),(.70,11.5,2.6))]
    if fine:
        def f(P):
            y=np.abs(P[:,1]); r=865-P[:,2]; px_=770-P[:,0]; lip=np.exp(-((r-394)/10)**2)*np.exp(-(y/30)**2)*(px_<545); low=np.exp(-((r-436)/10)**2)*np.exp(-(y/34)**2)*(px_<540); nose=np.exp(-(((px_-514)/12)**2+(y/20)**2+((r-366)/12)**2))
            fore=1.5*np.sin((r+.30*y)*.46+1.9*noise(P,.035,9))*np.exp(-((r-312)/18)**2)*(px_<590)
            return 1.*np.sin(P[:,1]*.62+noise(P,.10,41)*2.4)*lip+1.1*np.sin(P[:,1]*.5+noise(P,.08,42)*2.6)*low+fore+(.85*wr(P,.07,11)+.5*wr(P,.16,14)+.14*noise(P,.8,9))*(1-.7*nose)
        g.band(f,6)
    return g
def head(): return [face_sd(V*.5).mesh('head','head',SKIN,1,1,rough=.6)]
def face():
    P=[]
    for s in(1,-1):
        c=h(539.3,s*28,350.6); n=72; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D0=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3); D=D0@(rot('z',s*8)@rot('y',4)).T
        p=Part((c+D*10.2)*K,grid_f(n,2*n,False,True),hexc('#ffc070'),rough=.3,bone='head',name='eye').orient(); q=aa.ravel(); fas=1+.16*np.sin(bb.ravel()*23+3*np.sin(bb.ravel()*5)); u=np.clip(q/.64,0,1); iris=lerp(hexc('#f2a024'),hexc('#b8420c'),(u**1.5)[:,None])*fas[:,None]; rand=np.clip((q-.55)/.09,0,1); slit=np.sqrt((D0[:,1]/.115)**2+(D0[:,2]/.36)**2); pu=np.clip((1.12-slit)/.24,0,1)*(D0[:,0]>0)
        p.col=lerp(lerp(iris,hexc('#1c0a05'),rand[:,None]),lerp(hexc('#1c0a05'),hexc('#5a3018'),np.clip((q-.66)/.12,0,1)[:,None]),(q>.64)[:,None]*1.); p.col=lerp(p.col,np.full(3,.004),pu[:,None]); p.glow=(.62*(1-.35*u)*(1-rand)*(1-pu)*(q<.64)).astype(np.float32); P.append(p)      # amber iris with fibres, dark rim, slit pupil; glows like an ember, not like a lamp
        C=np.array([h(527,s*42,428),h(520,s*46,414),h(512,s*49,398),h(511,s*48,384),h(514,s*45,370)]); rad=lambda t:np.interp(t,[0,.2,.45,.7,.88,1],[9.,10.,9.2,6.4,3.3,.5])
        p=tube(C*K,lambda t:K*rad(t)*(1+.02*np.sin(t*50)),n=120,m=36,col=HORN,rough=.5,bone='jaw',name='tusk'); nn=noise(p.v/K*[1,1,.3],.7); p.v=p.v+p.normals()*(nn*.4*K)[:,None]; p.col=p.col*(1+.22*nn)[:,None]*lerp(np.array([.5,.38,.27]),np.ones(3),np.clip(p.t*2.4,0,1)[:,None]); P.append(p)
        c2=spline(C,200); tt=np.linspace(10,74,14).astype(int); rr=rad(tt/199.)+2.; rr[[0,1,-2,-1]]+=1.5; P.append(tube(c2[tt]*K,lambda t,rr=rr:K*np.interp(t,np.linspace(0,1,14),rr),n=40,m=36,raw=False,col=IRON,rough=.6,metal=.7,bone='jaw',name='band')); ax=nrm(c2[60]-c2[20]); u=nrm(np.cross(ax,A(0,1,0))); v=np.cross(ax,u)
        for a in np.arange(5)/5*2*np.pi+.4: D_v=u*np.cos(a)+v*np.sin(a); P.append(rivet(c2[42]+D_v*12.6,D_v,2.7,'jaw'))
        for dy,hh,r,o in((29,24,5.2,1),(21,11,3.2,0),(14.5,9,3.,0),(8.3,8.5,2.9,0),(2.7,8.,2.8,0)):
            b=h(515+dy*dy*.011,s*dy,421); t_=b+A(1.5,s*(3.2 if o else .5),hh); P.append(tube(np.array([b,lerp(b,t_,.5)+A(1,s*(1.6 if o else 0),0),t_])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**1.8,.01,1)),n=22,m=16,col=HORN*1.05,rough=.4,bone='jaw',name='tooth')); P[-1].col*=lerp(.45,1.,np.clip(P[-1].t*2.,0,1))[:,None]
        for dy,hh,r in((20,8,3.),(13,7,2.8),(7.4,7,2.8),(2.4,7,2.8)): b=h(518+dy*dy*.012,s*dy,401.5+dy*.13); P.append(tube(np.array([b,b+A(0,0,-hh*.5),b+A(0,0,-hh)])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**2,.01,1)),n=14,m=14,col=HORN*.8,rough=.4,bone='head',name='tooth'))
    g=S3(h(566,-34,434),h(508,34,404),1.); g.ell(h(538,0,420),(26,26,6),2); P.append(g.mesh('zunge','jaw',hexc('#4a2420'),1,1,rough=.4)); return P
# ---------------- the kettle on his back
KC=A(-62,0,580); KR_=(126,136,122); RN=nrm(A(.33,0,.95)); RC=A(4,0,690)      # middle, radii, axis and middle of the mouth
def crack(rg,c,d,L,w):
    """ragged tear: jagged middle line on the ball, wide in the middle"""
    n=nrm((c-KC)/A(*KR_)**2); d=nrm(d-n*(d@n)); e=np.cross(n,d); m=11; u=np.linspace(-1,1,m); o=np.cumsum(rg.normal(0,5.5,m)); o=o-np.linspace(o[0],o[-1],m); return [c+d*L*.5*a+e*b for a,b in zip(u,o)],[w*np.sqrt(max(1-a*a,.03))*rg.uniform(.55,1.3) for a in u]
def onball(D): D=nrm(D); r=1/np.sqrt((D[...,0]/KR_[0])**2+(D[...,1]/KR_[1])**2+(D[...,2]/KR_[2])**2); return KC+D*r[...,None]
CR=[]
def _cr():
    rg=np.random.default_rng(4)
    for (az,el),ang,L,w in(((62,34),10,84,8),((118,18),60,96,9),((158,40),-20,70,7),((-60,30),-15,88,8.5),((-112,24),50,92,9),((-150,46),10,66,6.5),((180,6),75,84,8),((92,-8),15,70,7),((-92,-6),-30,72,7),((140,-18),30,60,6),((-142,-14),-25,64,6.5),((26,30),5,64,6.5),((-24,33),-10,70,7)):
        a,e=np.radians(az),np.radians(el); D=A(np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)); c=onball(D); t=nrm(np.cross(A(0,0,1),D)); b=np.cross(D,t); an=np.radians(ang); CR.append(crack(rg,c,t*np.cos(an)+b*np.sin(an),L,w))
_cr()
def kettle_sd(vox):
    g=S3((-206,-150,440),(120,150,762),vox,m=12); g.ell(KC,KR_,1); g.cap(RC-RN*44,RC-RN*8,97,88,20)
    I=None; x,y,z=np.meshgrid(*g.ax,indexing='ij'); t=((x-RC[0])*RN[0]+(z-RC[2])*RN[2]).astype(F); rr=np.sqrt(np.maximum((x-RC[0]-t*F(RN[0]))**2+y**2+(z-RC[2]-t*F(RN[2]))**2,0)); d0=g.d.copy()
    col=np.maximum(np.abs(rr-F(88))-F(8),np.abs(t-F(0))-F(12)); g.d=smin(g.d,col.astype(F),F(5)); lip=np.sqrt((rr-88)**2+(t-12)**2)-7.5; g.d=smin(g.d,lip.astype(F),F(3)); band=np.maximum(np.abs(rr-F(94))-F(5),np.abs(t+F(15))-F(5)); g.d=smin(g.d,band.astype(F),F(2))
    # iron straps: over the back and around the belly of the kettle
    st=np.maximum(np.maximum(d0-F(6),np.abs(y)-F(11)),np.maximum(x+20,t+8).astype(F)); g.d=smin(g.d,st,F(2)); s2=np.maximum(np.maximum(d0-F(6.5),np.abs(z-F(518)-.12*(x+66))-F(12)),(x-30).astype(F)); g.d=smin(g.d,s2.astype(F),F(2))
    g.band(lambda P:(dent(P,.6,5)+facet(P,.075,5,1.5)+facet(P,.14,8,.8)+.6*noise(P,.30,7))*(.35+.65*(((P-RC)@RN)<-22)),6)
    inner=d0+F(8); inner=np.minimum(inner,np.maximum(rr-F(83.5),-(t+F(60)))); g.d=np.maximum(g.d,-inner).astype(F); del x,y,z,rr,col,lip,band,st,s2,inner
    for pts,w in CR:
        for a,b,p,q in zip(pts[:-1],pts[1:],w[:-1],w[1:]): n=nrm(a-KC); g.cap(a-n*22,a+n*26,p,p*1.3,1.,op='-'); m=(a+b)/2; g.cap(m-n*22,m+n*26,(p+q)/2,(p+q)/2*1.3,1.,op='-')
    rg=np.random.default_rng(9)
    for i in range(46): D=rg.normal(size=3); D[2]*=.7; c=onball(D); n=nrm(c-KC); r=rg.uniform(1.6,4.2); (c-RC)@RN<-26 and g.cap(c-n*22,c+n*22,r,r*1.4,1.,op='-')
    for i in range(16): a=rg.uniform(0,6.28); u=nrm(np.cross(RN,A(0,1,0))); v=np.cross(RN,u); drip(g,RC+RN*7+(u*np.cos(a)+v*np.sin(a))*97,rg.uniform(10,26),rg.uniform(2,3.2),i)
    return g
def kettle():
    P=[kettle_sd(V*1.0).mesh('kessel','chest',IRON,1,300,rough=.75,metal=.5)]
    g=S3(KC-A(122,130,116),KC+A(122,130,118),4.); g.ell(KC,(108,116,102),1); g.cap(RC-RN*60,RC-RN*8,78,78,20); g.band(lambda P:3*noise(P,.05,3),20); g.cut(lambda P:(P-RC)@RN+36); q=g.mesh('glut','chest',hexc('#ff5a14'),1,1,rough=.9); n=noise(q.v/K,.045,8)+.5*noise(q.v/K,.12,9); q.col=lerp(hexc('#3a0a04'),hexc('#ff9a30'),np.clip(.80+.8*n,.15,1)[:,None]); q.glow=np.clip(.85+.6*n,.40,1.); P.append(q)
    rg=np.random.default_rng(3); u=nrm(np.cross(RN,A(0,1,0))); v=np.cross(RN,u)
    for i in range(96):      # coals in the mouth
        r=74*np.sqrt(rg.random()); a=rg.uniform(0,6.28); c=RC-RN*(33-9*(1-(r/76)**2)-rg.uniform(0,7))+(u*np.cos(a)+v*np.sin(a))*r*.93; s=rg.uniform(8,15); g=S3(c-s*1.7,c+s*1.7,V*.75); g.ell(c,(s,s*rg.uniform(.7,1),s*rg.uniform(.65,.95)),1); g.band(lambda P:facet(P,.09,i,2.4)+.8*noise(P,.3,i),6); p=g.mesh('kohle','chest',hexc('#181412'),0,1,rough=.95); n=p.normals(); q=p.v/K; hot=np.clip(.86-(n@RN)*.75+.8*noise(q,.10,i)+rg.uniform(-.3,.25),0,1); p.col=lerp(hexc('#120e0c'),lerp(hexc('#c8280a'),hexc('#ffb040'),hot[:,None]**2),(hot**1.5)[:,None]); p.glow=np.clip(hot*1.6-.25,0,1); P.append(p)
    for i in range(7): z=np.radians(-20+i*24); c=KC+A(-np.cos(z)*(KR_[0]+6),0,np.sin(z)*(KR_[2]+6)); (c-RC)@RN<-24 and P.append(rivet(c,nrm(c-KC),5.6,'chest'))
    for i in range(12): a=np.radians(62+i*21.5); D=A(np.cos(a),np.sin(a),0); r=1/np.sqrt((D[0]/KR_[0])**2+(D[1]/KR_[1])**2); zc=518+.12*D[0]*r; k=np.sqrt(max(1-((zc-KC[2])/KR_[2])**2,.1)); P.append(rivet(A(KC[0]+D[0]*(r*k+7.5),D[1]*(r*k+7.5),zc),D,5.2,'chest')) if KC[0]+D[0]*r*k<26 else 0
    return P
# ---------------- robe
def grid(g): return np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3)
def samp(b,P,c=45.): return map_coordinates(b.d,((P-b.lo)/b.vox).T,order=1,mode='constant',cval=c)
def under(g,arms=True,off=6.,k=10,blur=2.5):
    I=grid(g)
    for b,o in((torso_sd(4.,False,40.),off),)+(((arm_sd(True,4.,False,40.)[0],off-1),(arm_sd(False,4.,False,40.)[0],off-1)) if arms else ()):
        c=copy.copy(b); c.d=gaussian_filter(np.minimum(b.d,45),blur); g.d=smin(g.d,samp(c,I).reshape(g.n).astype(F)-F(o),F(k))
def shell(g,t=2.4): g.d=np.abs(g.d+F(t*.8))-F(t)
rf=lambda c,p=.65:np.abs(np.sin(c*np.pi/2))**p*2-1.15
CX=6.
def robe_sd(vox):
    """long torn robe: back and sides to the calves, one tongue between the legs"""
    g=S3((-190,-206,78),(150,206,500),vox,m=26); x,y,z=g.off((slice(None),)*3,(0,0,0)); zz=[78,160,250,330,400,450,500]; c=np.interp(g.ax[2],zz,[-26,-24,-18,-10,0,6,8]); rx=np.interp(g.ax[2],zz,[128,122,112,102,98,92,80]); ry=np.interp(g.ax[2],zz,[158,152,142,132,124,116,100]); X,Y=np.broadcast_arrays(x-c[None,None],y+0*x); g.d=((np.sqrt((X/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)[None,None]*1.03).astype(F); under(g,False,8.,18)
    def folds(P): x,y,z=P.T; a=np.arctan2(y,x-CX); w=noise(P*[1,1,.5],.016,13)*1.9+noise(P*[1,1,.6],.04,15)*.5; g_=sst(430,260,z); return (3.+6.5*g_)*(.6+.85*noise(P*[1,1,.6],.022,16))*rf(a*6.2+w)+1.9*rf(a*17+1.+3*w)*(.6+.8*noise(P,.03,17))+.5*wr(P,.05,22,.8)
    g.band(folds,28); shell(g,2.3)
    def mask(P):
        x,y,z=P.T; a=np.arctan2(y,x-CX); hem=np.interp(np.abs(a),[0,.22,.40,.55,.95,1.3,1.8,2.5,3.15],[185,200,290,300,285,215,185,175,190]); e=(hem-z-zack(P,CX,5,1.05,(19,52,150),((50,120),(18,55),(5,20))))*.7; e=np.maximum(e,tears(P,hem,19,21,(50,140),.0,CX,(4,9))); e=np.maximum(e,tears(P,hem+40,119,15,(20,60),.0,CX,(2,5)))
        q=noise(P,.036,46)+.45*noise(P,.09,47); return np.maximum(np.maximum(e,z-470+72*np.exp(-(a/.75)**4)+9*noise(P,.05,49)),(q-.86)*24-16*sst(120,230,z-hem))*.6
    g.cut(mask,9.); g.band(weave,3); return g
def mantle_sd(vox,k=0):
    """torn mantle: from the rim of the kettle over shoulders and upper arms, open at the throat, back of the kettle free"""
    g=S3((-190,-240,200+k*36),(166,240,740),vox,m=26); drape(g,A(-6,0,480),(110,130,86),1); g.ell(KC,np.array(KR_)+7,26); g.limb([(A(40,0,520),84,70),(A(62,0,480),84,70)],40); [drape(g,A(20,s*118,470),(66,68,74),40) for s in(1,-1)]; under(g,True,11.,22); g.d-=F(k*7.5)
    def folds(P):
        x,y,z=P.T; w=noise(P*[1,1,.4],.013,3+k*30)*.9+noise(P*[1,1,.4],.03,5+k*30)*.35; a=np.arctan2(y,x+20); am=np.clip(.55+.95*noise(P,.018,77),.12,1.5)*sst(700,590,z); low=sst(560,400,z)
        c1=a*(5.2+0*low)+.8*w-.010*(z-500)*np.sign(y); c2=(z+.55*np.abs(y)+.25*x)*.045+.6*w      # hanging folds, above them slack ones slung across
        return am*((2.5+4.5*low)*rf(c1,.75)+(1-low)*2.2*rf(c2,.9))+1.7*np.clip(noise(P,.025,78)+.5,0,1.2)*rf(c1*2.7+1.1+w)+.6*wr(P,.05,21,.8)
    g.band(folds,28); shell(g,2.5)
    def mask(P):
        x,y,z=P.T; ay=np.abs(y); a=np.arctan2(y,x-CX); hem=np.interp(np.abs(a),[0,.5,.9,1.3,1.8,2.4,3.15],[540,520,500,478,470,470,480] if k else [470,440,400,372,366,372,392])+(22 if k else 12)*noise(P,.012,5+k); e=(hem-z-zack(P,CX,3+k*20,1.4,(15,43,140),((50,120),(18,55),(5,18))))*.7; e=np.maximum(e,tears(P,hem,14+k*9,34,(40,120 if k else 125),.0,CX,(4,10)))
        nk=np.where(z<540,72-np.hypot((x-158)*.72,y*1.05),(1-np.sqrt(((x-165)/92)**2+(y/70)**2+((z-540)/84)**2))*66)
        fr=(z-np.minimum(650+1.12*(x+10),(528 if k else 548)+10*np.exp(-((ay-105)/45)**2)))*.66+9*noise(P,.03,6)+7*noise(P,.09,7)+4*noise(P,.2,8);      # collar ends at the shoulders, the kettle stands free behind it
        rim=(P-RC)@RN+20
        q=noise(P,.036,45)+.45*noise(P,.09,48); return np.maximum(np.maximum(np.maximum(e,nk),np.maximum(fr,rim)),(q-.88)*24-20*sst(20,100,z-hem))*.6
    g.cut(mask,9.); g.band(weave,3); return g
def tier_sd(vox):
    """second torn layer over back and sides"""
    g=S3((-200,-214,196),(140,214,520),vox,m=26); x,y,z=g.off((slice(None),)*3,(0,0,0)); zz=[196,280,360,430,480,520]; c=np.interp(g.ax[2],zz,[-24,-18,-10,0,4,6]); rx=np.interp(g.ax[2],zz,[142,132,120,112,104,92]); ry=np.interp(g.ax[2],zz,[172,162,150,140,130,116]); X,Y=np.broadcast_arrays(x-c[None,None],y+0*x); g.d=((np.sqrt((X/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)[None,None]*1.03).astype(F); under(g,False,15.,18)
    def folds(P): x,y,z=P.T; a=np.arctan2(y,x-CX); w=noise(P*[1,1,.5],.016,33)*1.9+noise(P*[1,1,.6],.04,35)*.5; return 5.5*(.6+.85*noise(P*[1,1,.6],.022,36))*rf(a*5.6+w)+1.8*rf(a*16+1.+3*w)*(.6+.8*noise(P,.03,37))+.5*wr(P,.05,42,.8)
    g.band(folds,28); shell(g,2.2)
    def mask(P):
        x,y,z=P.T; a=np.arctan2(y,x-CX); aa=np.abs(a+.10*noise(P,.02,9)); hem=np.interp(aa,[0,.9,1.2,1.6,2.2,2.7,3.15],[400,380,330,306,282,300,270]); e=(hem-z-zack(P,CX,15,1.15,(19,50,160),((50,120),(18,55),(5,20))))*.7; e=np.maximum(e,tears(P,hem,29,25,(45,125),.0,CX,(4,9))); q=noise(P,.036,56)+.45*noise(P,.09,57); return np.maximum(np.maximum(np.maximum(e,(.95-aa)*70),z-505),(q-.84)*24-14*sst(60,150,z-hem))*.6
    g.cut(mask,9.); g.band(weave,3); return g
def robe(): return [robe_sd(V*.9).mesh('robe','hips',RED,1,300,rough=.92,team=1.)]
def mantle(): return [mantle_sd(V*1.1).mesh('mantel','chest',RED,1,300,rough=.92,team=1.)]
def kragen(): return [mantle_sd(V*1.1,1).mesh('mantel','chest',RED,1,300,rough=.92,team=1.)]
def tier(): return [tier_sd(V*.9).mesh('lage','chest',RED,1,300,rough=.92,team=1.)]
# ---------------- wraps of the forearms
def wraps():
    P=[]
    for L in(True,False):
        s=1 if L else -1; b,_,w=arm_sd(L,2.5,False,24.); a0=A(-6,s*169,352); a1=A(78,s*178,196); ax=nrm(a1-a0); Ln=np.linalg.norm(a1-a0); u=nrm(np.cross(ax,A(0,1,0))); v=np.cross(ax,u); rg=np.random.default_rng(5+L); near=lambda c,D,o:c+D*next((r for r in np.arange(8,60,.8) if float(b.at((c+D*r)[None])[0])>o),30.)
        g=S3(np.minimum(a0,a1)-A(50,50,34),np.maximum(a0,a1)+A(50,50,30),V*.8); I=grid(g); d=gaussian_filter(samp(b,I,30.).reshape(g.n),2.5/g.vox*1.); t=((I-a0)@ax).reshape(g.n); an=np.arctan2((I-a0)@v,(I-a0)@u).reshape(g.n)      # layers of a wound strip, each lapping over the next
        n=(noise(I,.035,3+L)*1.0+noise(I,.09,8+L)*.4).reshape(g.n); ph=(t/19.+an/(2*np.pi)+.33*n+.12*np.sin(an*2+t*.05)); fr=ph-np.floor(ph); tk=5.2+5.*(1-fr)**1.3*np.clip(1.1+.6*n,.3,1.6)-3.4*np.exp(-(fr/.05)**2)+.5*np.sin(t*1.9+3*n); e=(3.*noise(I,.06,17)+2*noise(I,.16,18)).reshape(g.n)
        g.d=np.maximum(np.maximum(d-tk,-(d-1.)),np.maximum(-t+e,t-Ln+e)*.8).astype(F); del I,t,an,n,ph,fr,tk,e
        g.band(lambda P:.7*wr(P,.09,31,.8)+.5*noise(P,.5,4),4); P.append(g.mesh('binde','fore'+'RL'[L],hexc('#1e1c1e'),1,60,rough=.95))
        for i in range(26):      # loose shreds
            tt=rg.uniform(6,Ln-2); a=rg.uniform(0,6.28); c=a0+ax*tt; D=u*np.cos(a)+v*np.sin(a); q=near(c,D,9.); T=nrm(np.cross(ax,D)*rg.choice([-1,1])*.6+A(0,0,-1)*.9+ax*.4); l=rg.uniform(14,46)*(1.5 if tt>Ln*.75 else 1); w_=rg.uniform(3.,7.); C=np.stack([q,q+T*l*.3+D*4,q+T*l*.6+A(0,0,-l*.15)+D*5,q+T*l*.8+A(0,0,-l*.35)+D*3]); P.append(twist(C,[w_*.8,w_,w_*.8,w_*.35,.3],'fore'+'RL'[L],'fetzen',.012,46,10,.4)); P[-1].team=0*P[-1].team; P[-1].col=0*P[-1].col+hexc('#1e1c1e')
    return P
# ---------------- hair
def hull(vox,m=14.,shr=0.):
    g=S3((30,-128,200),(262,128,710),vox,m=m); r=shr
    g.ell(A(158,0,560),(66-r,64-r,62-r),1); g.ell(A(112,0,560),(56-r,74-r,64-r),30)
    for s in(1,-1): g.limb([(A(140,s*50,580),30-r,30-r),(A(126,s*73,520),31-r,28-r),(A(122,s*82,440),28-r,24-r),(A(126,s*80,370),21-r*.9,18-r*.9),(A(130,s*74,310),13-r*.7,11-r*.7),(A(132,s*70,262),6-r*.4,5-r*.4)],16)
    for s in(1,-1): a,b=h(590,s*46,340),h(624,s*96,298); g.cap(a,b,14+r*.3,14+r*.3,9,op='-'); g.cap(a+A(26,0,0),b+A(34,0,0),18,18,9,op='-')
    g.cap(A(226,0,530),A(232,0,380),50+r*.2,52+r*.2,14,op='-'); g.cap(A(120,0,440),A(150,0,330),42,46,14,op='-'); return g
def hairline(P):
    px_=770-P[:,0]; y=np.abs(P[:,1]); r=865-P[:,2]; top=np.interp(y,[0,12,26,40,50,60],[290,287,290,306,322,345]); return np.where(px_<592,r-top,np.where(px_<612,(600-px_)*(r>338)+(r-350)*(r<=338)*.3,-9.))
def field(P,rg_=None):
    x,y,z=P.T; sg=np.where(np.abs(y)<1,1.,np.sign(y)); top=sst(560,622,z); fr=sst(150,205,x)*top; a=np.stack([-.75+.9*fr,sg*(.35+.55*np.clip(np.abs(y)/50,0,1)),.35-.02*np.abs(y)],-1); b=np.stack([.03+0*x,-sg*.10*(z<430),-np.ones_like(x)],-1); return nrm(a*top[:,None]+b*(1-top)[:,None]+1e-6)
def hair():
    rg=np.random.default_rng(6); q_=float(os.environ.get('HAAR','1')); P=[]; g=hull(3.); HG=hexc('#7a7470')
    c=hull(V,m=12.,shr=9.)
    def comb(P): d=field(P); w=P+np.stack([noise(P,.02,q) for q in(1,2,3)],-1)*12; s_=np.cross(d,g.grad(P)); u=(w*s_).sum(1); return 3.4*(np.abs(noise(np.stack([u,0*u+3,(w*d).sum(1)*.06],-1),.11,5))*2-.7)+1.5*noise(np.stack([u,0*u+3,(w*d).sum(1)*.08],-1),.35,6)
    c.band(comb,10); c.cut(lambda P:hairline(P)+2.,10.); c.cut(lambda P:(395+26*noise(P,.05,33)+16*noise(P,.14,34)-P[:,2]),12.); m=c.mesh('maehne','head',HG*.4,1,200,rough=.85); P.append(m)
    N0=int(30000*q_); I=np.argwhere(np.abs(g.d)<3.); X=g.lo+I[rg.integers(0,len(I),N0)]*g.vox+rg.uniform(-1.5,1.5,(N0,3)); X=g.snap(X); X=X[(hairline(X)<-1)&(X[:,2]>300)&(X[:,0]>40)]
    def ear(C):
        o=np.zeros(len(C),bool)
        for s in(1,-1):
            a,b=h(590,s*50,340),h(622,s*92,300); d=b-a; t=np.clip((C-a)@d/(d@d),0,1); e=C-a-t[...,None]*d; o|=(np.hypot(np.hypot(e[...,1],e[...,2]),np.minimum(e[...,0],0))<8.5).any(1)      # nothing over the ears, seen from the front
        return o
    def grow(R,L,seg,lift,wild,ns,sp,off):
        n=len(R); C=[R]; p=R.copy(); wv=rg.normal(0,wild,(n,3)); st_=(L/seg)[:,None]
        for k in range(seg):
            d=field(p)+wv*(.5+k/seg)+.42*np.stack([noise(p,.024,q) for q in(11,12,13)],-1); N=g.grad(p); d=nrm(d-N*(d*N).sum(1)[:,None]); p=p+d*st_; e=g.at(p); p=p-g.grad(p)*np.clip(e,-3,60)[:,None]*np.interp(p[:,2],[290,440],[.05,.85])[:,None]; C.append(p)
        C=np.stack(C,1); dz=np.diff(C,axis=1); fl=((np.abs(dz[...,2])<.45*np.linalg.norm(dz,axis=2))&(C[:,1:,2]<500)).sum(1)>1; ok=~ear(C)&~fl; C=C[ok]; n=len(C); lift=lift[:n]; off=off[:n]; t=np.linspace(0,1,seg+1)[None,:,None]; N=g.grad(C.reshape(-1,3)).reshape(C.shape); C=C+N*(off[:,None,None]+lift[:,None,None]*t**2.2-3.*(1-t)**4)
        if ns>1: C=np.repeat(C,ns,0); tt=np.repeat(t,1,0); of=rg.normal(0,sp,(len(C),3)); C=C+of[:,None]*(1-.75*t**.9)*sst(0,.12,t)
        return C
    k=lambda n:X[rg.integers(0,len(X),int(n*q_))]

    for n,ns,L0,r0,sp,seg,lf,wd,o0 in((640,6,(90,250),1.7,4.4,12,(0,14),.16,(-3,.5)),(560,6,(80,240),1.5,4.2,12,(6,40),.28,(-.5,3)),(1500,1,(60,240),.75,0,12,(6,46),.36,(0,5))):
        R=k(n); a=len(R); L=np.minimum(rg.uniform(*L0,a),np.maximum(40,R[:,2]-215)); C=grow(R,L,seg,rg.uniform(*lf,a),wd,ns,sp,rg.uniform(*o0,a)); p=rope(C,r0*rg.uniform(.7,1.3,len(C)),'head','mane',rg); p.col=p.col/np.maximum(HAIR*1.15,1e-6)*HG; P.append(p)
    I=X[(hairline(X)>-10)&(X[:,2]>530)]; R=I[rg.integers(0,len(I),int(520*q_))]; C=grow(R,rg.uniform(34,80,len(R)),7,rg.uniform(4,30,len(R)),.3,3,2.,rg.uniform(-1,2,len(R))); p=rope(C,1.25*rg.uniform(.7,1.3,len(C)),'head','mane',rg); p.col=p.col/np.maximum(HAIR*1.15,1e-6)*HG; P.append(p)
    f=face_sd(3.,False); a=rg.uniform(-1,1,700); R=np.stack([770-(512+np.abs(a)*46+rg.uniform(-6,14,700)),a*44,865-(446+rg.uniform(-9,4,700))],-1); R=f.snap(R); L=rg.uniform(6,20,700); d=nrm(A(.25,0,-1)+rg.normal(0,.25,(700,3))); C=R[:,None]+d[:,None]*(np.linspace(0,1,5)[None,:,None]*L[:,None,None]); p=rope(C,.75*rg.uniform(.7,1.3,700),'jaw','mane',rg); p.col=p.col/np.maximum(HAIR*1.15,1e-6)*HG*.8; P.append(p)      # beard bristles
    return P
# ---------------- chains, bells, bones, stones
LK=dict(l=15.,w=9.,r=4.1); ST=20.5
def cloud(*ks): return np.concatenate([p.v for k in ks for p in pickle.load(open(f'{D_}/{k}.pkl','rb')) if p.name not in('mane',)])/K
def lay(C,pts,n,off,c0=A(6,0),sm=3.,rad=14.):
    c=spline(np.array(pts,float),n); a=np.arctan2(c[:,1]-c0[1],c[:,0]-c0[0]); D=np.stack([np.cos(a),np.sin(a)],-1); T=cKDTree(C[:,2:3]); r=np.zeros(n)
    for i in range(n):
        k=C[T.query_ball_point(c[i,2:3],rad*.5)]-A(c0[0],c0[1],0); al=k[:,:2]@D[i]; la=np.abs(k[:,0]*D[i,1]-k[:,1]*D[i,0]); ok=(la<rad*.5)&(al>0); r[i]=al[ok].max() if ok.any() else np.nan
    i=np.arange(n); g_=np.isfinite(r); r=np.interp(i,i[g_],r[g_]); r=gaussian_filter(np.maximum(r,gaussian_filter(r,sm)),sm); return np.c_[c0[0]+D[:,0]*(r+off),c0[1]+D[:,1]*(r+off),c[:,2]]
BRONZE=hexc('#6b5a45')
def place(p,c,d=A(0,0,-1),tw=0.,sc=1.):
    """charm built hanging down from the origin -> to place c, hanging along d"""
    d=nrm(d); u=nrm(np.cross(d,A(np.cos(tw),np.sin(tw),.01))); w=np.cross(d,u); q=p.v/K*sc; p.v=(c+q[:,:1]*u+q[:,1:2]*np.cross(w,u)*0+q[:,1:2]*w-q[:,2:3]*d)*K; return p.orient()
def bell(c,s,bone,d=A(0,0,-1),seed=0):
    z=np.array([0,-1,-3,-8,-16,-26,-33,-37,-40,-40,-38,-30,-18,-6]); r=np.array([.3,5,8.4,10.6,12.2,14.,16.8,20.,21.4,19.6,17.,12.6,9.6,4]); t=np.linspace(0,1,len(z)); u=np.linspace(0,1,90); Z=np.interp(u,t,z); R=np.interp(u,t,r); a=np.linspace(0,2*np.pi,48,endpoint=False); P=[]
    R=R+.9*np.exp(-((Z+30)/1.6)**2)*(u<.65)+.9*np.exp(-((Z+9)/1.4)**2)*(u<.65); W=np.stack([R[:,None]*np.cos(a),R[:,None]*np.sin(a),Z[:,None]+0*a],-1).reshape(-1,3)*s; W=W+nrm(W*[1,1,.3])*(.55*noise(W,.12,seed)+.35*noise(W,.4,seed+1))[:,None]; p=Part(W*K,grid_f(90,48,False,True),BRONZE,rough=.6,metal=.6,bone=bone,name='glocke'); P.append(place(p,c-nrm(d)*-10*s,d,seed)); q=ball((0,0,-41*s),4.6*s,bone,BRONZE*.6,'glocke',10,.6,.6); P.append(place(q,c-nrm(d)*-10*s,d,seed)); e=nrm(d); P.append(chain(np.array([c-e*9*s,c+e*3*s,c+e*13*s]),bone,8.6*s,seed,l=6.6*s,w=4.2*s,r=1.7*s)); return P
def knochen(c,s,bone,d=A(0,0,-1),seed=0):
    g=S3((-18,-14,-76),(18,14,8),V*.6); rg=np.random.default_rng(seed); g.cap(A(0,0,-6),A(2,0,-58),5.4,6.,3,1.1); g.ell(A(0,0,-4),(7.6,6.6,7),5)
    for k in(1,-1): g.ell(A(2+k*6.6,0,-64),(7.4,7.,8),4); g.ell(A(k*4.,0,-2),(5,5.6,5),3)
    g.band(lambda P:.5*noise(P*[1,1,.25],.3,seed)+.4*np.clip(noise(P,.2,seed+3),-1,0)*2,4); p=place(g.mesh('knochen',bone,hexc('#b09a74'),1,1,rough=.6),c+nrm(d)*12*s,d,seed,s); q=[p]; a=np.linspace(0,2*np.pi*4.2,150); W=np.stack([8.4*np.cos(a),7.6*np.sin(a),-8-a*.42],-1); t=tube(W*K,lambda t:K*1.5+0*t,n=150,m=8,raw=True,col=hexc('#5a4030'),rough=.9,bone=bone,name='schnur'); q.append(place(t,c+nrm(d)*12*s,d,seed,s)); q.append(tube(np.array([c-nrm(d)*6,c+nrm(d)*4+A(2,2,0),c+nrm(d)*14*s])*K,lambda t:K*1.7+0*t,n=20,m=8,col=hexc('#5a4030'),rough=.9,bone=bone,name='schnur')); return q
def stein(c,s,bone,d=A(0,0,-1),seed=0):
    g=S3((-26,-26,-52),(26,26,4),V*.7); rg=np.random.default_rng(seed); g.ell(A(0,0,-27),(18,16,20),1); [g.ell(A(*(rg.normal(0,8,2)),-27+rg.normal(0,9)),rg.uniform(9,14)*A(1,1,1),3) for _ in range(5)]; [g.ell(A(*(nrm(rg.normal(size=3))*18))+A(0,0,-27),rg.uniform(4,8)*A(1,1,1),1.5,op='-') for _ in range(12)]; g.band(lambda P:facet(P,.09,seed,1.8)+.6*noise(P,.35,seed),5); return [place(g.mesh('stein',bone,hexc('#3a3c3e'),0,1,rough=.8),c+nrm(d)*4,d,seed,s),chain(np.array([c-nrm(d)*8,c+nrm(d)*2,c+nrm(d)*10]),bone,8.,seed,l=6.2,w=4.,r=1.6)]
NECK=lambda s:[A(26,s*132,556),A(66,s*132,505),A(98,s*124,448),A(116,s*108,396),A(122,s*80,346),A(120,s*40,312),A(118,0,302)]
def chains():
    P=[]; C=cloud('body','robe','mantle','kragen','tier','arms'); C=C[np.abs(C[:,1])<150]; Kt=cloud('kettle'); u=nrm(np.cross(RN,A(0,1,0))); v=np.cross(RN,u); rim=lambda a,r=104,t=-12:RC+RN*t+(u*np.cos(a)+v*np.sin(a))*r; sg=np.sign(u[0]); f=lambda a:np.pi*(sg<0)+a*(1 if sg*v[1]>0 else -1)
    P.append(chain(np.array([rim(a,103,-14) for a in np.linspace(0,2*np.pi,40)]),'chest',ST,1,**LK))      # round the neck of the kettle
    kd=cKDTree(Kt[::3]); hz=lambda C_,k:C_
    for s in(1,-1):
        a0=np.radians(78)*s; p0=rim(f(a0),110,-22); al=NECK(s); Q=lay(np.r_[C,Kt],al,46,8.,c0=A(20,0)); q=np.concatenate([[p0],Q[::3],[Q[-1]]]); P.append(chain(q,'chest',ST,3+s,**LK))
        b=np.radians(np.linspace(40,-6,9)); az=np.radians(52+6*s)*s; W=onball(np.stack([np.cos(b)*np.cos(az),np.cos(b)*np.sin(az),np.sin(b)],-1)); W=W+nrm(W-KC)*8; P.append(chain(W,'chest',ST,40+s,**LK))      # over the free front of the kettle down to the shoulders
        for a in(2.2,):      # over the ball down to the strap
            b=np.radians(np.linspace(38,-34,9)); az=np.radians(a*57.3); az=np.radians(100+18*(a-2)); W=onball(np.stack([np.cos(b)*np.cos(s*az),np.cos(b)*np.sin(s*az),np.sin(b)],-1)); W=W+nrm(W-KC)*8; P.append(chain(W,'chest',ST,8+s,**LK))
    al=np.linspace(np.radians(74),np.radians(286),30); W=np.stack([-40+150*np.cos(al),150*np.sin(al),np.interp(al,[al[0],np.pi,al[-1]],[470,398,470])],-1); W=lay(np.r_[C,Kt],W,80,8.,c0=A(-30,0)); P.append(chain(W[::3],'chest',ST,17,**LK)); back=W
    # charms on the necklace
    N={s:lay(np.r_[C,Kt],NECK(s),60,17.,c0=A(20,0)) for s in(1,-1)}; at=lambda s,t:N[s][int(t*59)]-A(0,0,9)
    ou=lambda s,t,o=9.:at(s,t)+nrm(A(.75,s*.75,.25))*o      # on the shoulders, clear of hair and arms
    n0=len(P); P+=bell(ou(-1,.03),1.5,'chest',seed=1)+knochen(ou(-1,.13,12.),1.4,'chest',A(0,-.1,-1),2)+bell(ou(-1,.24,14.),1.4,'chest',seed=3)+stein(at(-1,.97),1.15,'belly',seed=4)+knochen(ou(1,.03),1.4,'chest',A(0,.1,-1),5)+bell(ou(1,.13,12.),1.5,'chest',seed=7)+knochen(ou(1,.24,14.),1.4,'chest',A(0,.2,-1),6)
    for p in P[n0:]:
        if p.bone=='chest': c_=p.v.mean(0)/K; p.anhang=min((at(s_,t_) for s_ in(1,-1) for t_ in(.03,.13,.24)),key=lambda q:np.linalg.norm(q-c_))*K      # swings with the cloth it lies on
    P+=knochen(at(1,.60),1.15,'belly',A(0,.1,-1),8)+bell(at(-1,.60),1.15,'belly',seed=9)
    for t,k in((.22,0),(.38,1),(.52,2),(.68,3),(.80,0)):
        c=back[int(t*79)]; o=nrm(A(c[0]+30,c[1],0)); c=c+o*8-A(0,0,8); P+=[bell,knochen,stein,bell][k](c,1.,'capeB',seed=20+int(t*50))
    for L in(True,False):      # chain round the elbow end of the wraps with a bell
        s=1 if L else -1; b=arm_sd(L,3.,False,24.)[0]; a0=A(0,s*170,344); ax=nrm(A(84,s*9,-156)); u_=nrm(np.cross(ax,A(0,1,0))); w_=np.cross(ax,u_); W=[]
        for a in np.linspace(0,2*np.pi,28): c=a0+ax*(4+7*np.sin(a+1)); D=u_*np.cos(a)+w_*np.sin(a); r=next((r for r in np.arange(8,70,1.) if float(b.at((c+D*r)[None])[0])>19),44.); W.append(c+D*r)
        P.append(chain(np.array(W),'fore'+'RL'[L],ST*.86,30+s,l=12.6,w=7.6,r=3.4)); W=np.array(W); i=(W[:,1]*s).argmax(); j=(W[:,0]).argmin(); P+=bell(W[i]+A(0,s*4,-8),.9,'fore'+'RL'[L],seed=33+s)+bell(W[j]+A(-3,0,-8),.8,'fore'+'RL'[L],seed=35+s)
    return P
GROUPS=dict(body=body,arms=arms,claws=claws,head=head,face=face,kettle=kettle,robe=robe,mantle=mantle,kragen=kragen,tier=tier,wraps=wraps,hair=hair,chains=chains)
LATE=('chains',)
def load(which=None): return sum((pickle.load(open(f'{D_}/{k}.pkl','rb')) for k in(which or GROUPS)),[])
def run(k):
    import time; t=time.time()
    try: P=GROUPS[k](); pickle.dump(P,open(f'{D_}/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
    except Exception: import traceback; print('FEHLER',k); traceback.print_exc()
if __name__=='__main__':
    from multiprocessing import get_context; os.makedirs(D_,exist_ok=True); todo=sys.argv[1:] or list(GROUPS)
    for L in([k for k in todo if k not in LATE],[k for k in todo if k in LATE]):
        if L:
            with get_context('fork').Pool(min(len(L),int(os.environ.get('N','4')))) as pool: pool.map(run,L,1)
