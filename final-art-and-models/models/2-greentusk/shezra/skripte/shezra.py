"""Shezra, blade dancer of the Greentusks. Body and bearing after the menu painting (bilder/v6/menue/einheit), legs, claws, crest blades, iron and cloth after bilder/v3/orcs-shezra-v4-modellblatt.png.
1 unit = 3.1 mm, X forward, Y her left, Z up, ground 0. python shezra.py [part ...] builds and caches in shezra/"""
import sys,os,pickle,copy,numpy as np
import gorrak as G
from gorrak import *
D_='shezra'; V=float(os.environ.get('V','1.8')); SH=os.environ.get('SHEET','/root/w/ref/orcs-shezra-v4-modellblatt.png')
S=lambda x,y,z:A(x,y,z)
# ---------------- body
HIP=lambda s:A(-6,s*34,318); KNEE=lambda s:A(40,s*47,192); HEEL=lambda s:A(-42,s*50,88); BALL=lambda s:A(10,s*54,17)
TOES=((-21,50,8.6),(-7,60,9.2),(8,57,8.8),(23,44,7.8))
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-92-e,-100-e,-4),(98+e,100+e,592),vox,m=m)
    g.ell(A(-2,0,452),(35,48,54),1,rot('y',-6)); g.ell(A(0,0,396),(24.5,31.5,56),22); g.ell(A(-6,0,328),(37,54,41),28); g.ell(A(-12,0,488),(27,50,26),16)
    g.limb([(A(-18,0,496),18,21),(A(-10,0,528),15,15.5),(A(4,0,562),15,15.5),(A(10,0,586),17,18)],12)      # long neck, leaning forward
    for s in(1,-1):
        g.cap(A(-16,s*13,526),A(-13,s*56,503),13,13,14)      # trapezius
        g.cap(A(8,s*6,506),A(-4,s*62,511),5.5,5.5,5)      # collarbone
        mu(g,A(-6,s*17,574),A(10,s*5,509),6.5,5,.8)      # neck cord
        g.ell(A(30,s*24.5,450),(25,24.5,25),7,rot('z',s*14)); g.ell(A(18,s*34,476),(18,20,18),9)      # breast under the binding
        mu(g,A(-22,s*42,482),A(-12,s*32,402),17,9)      # back
        for k in range(5): g.cap(A(21-k*3,s*12,424-k*9),A(-2-k*2,s*(41-k*1.5),432-k*9),3.2,3.,4)      # ribs
        for k in range(3): g.ell(A(22.5-k*.5,s*8,404-k*18),(4.4,7.4,9.4),7)      # belly
        mu(g,A(14,s*22,420),A(18,s*27,350),8,6); g.ell(A(8,s*39,344),(13,13,14),14)      # side of the belly, hip bone
        g.ell(A(-32,s*27,316),(32,30,35),9)      # buttock
        g.limb([(A(-4,s*35,316),39,33),(A(12,s*41,272),35,31),(A(28,s*45,226),27,25),(A(37,s*47,196),21,20)],10)
        mu(g,A(8,s*58,318),A(38,s*56,212),17,6,.8); mu(g,A(18,s*36,312),A(42,s*42,214),17,6,.9); mu(g,A(-26,s*44,300),A(16,s*50,204),19,7); mu(g,A(16,s*22,300),A(32,s*34,222),14,7)
        g.ell(A(53,s*47,194),(10.5,13,14),5); g.ell(A(50,s*47,176),(9,11,8),4)      # kneecap
        g.limb([(A(37,s*47,186),20,19),(A(18,s*47,158),19.5,18.5),(A(-12,s*49,122),13.5,13),(A(-36,s*50,96),12.5,12)],8)
        mu(g,A(18,s*56,180),A(-20,s*55,112),13,5,.9); mu(g,A(12,s*38,178),A(-22,s*43,112),13,5,.9); mu(g,A(44,s*47,174),A(-18,s*49,102),7,5); g.cap(A(-24,s*50,122),A(-51,s*50,92),6,7,5)
        for d in(1,-1): g.ell(A(-36,s*50+d*12.5,90),(7,4.5,7),3)
        g.ell(HEEL(s)+A(-3,0,0),(13,12.5,15),5); g.limb([(HEEL(s),13.5,12.5),(A(-20,s*51,54),12.5,13.5),(A(4,s*54,24),14.5,20)],8); g.ell(A(8,s*54,18),(19,24,14),6)
        for y,p,r in TOES:
            a=A(2,s*(54+y*.62),22); b=A(p-24,s*(54+y*.98),17); c=A(p-8,s*(54+y*1.06),11); g.cap(A(-26,s*(50+y*.25),62),a,3.,4.,4); g.cap(a,b,r*1.02,r,4); g.ell(b+A(0,0,2),(r*1.12,r*1.1,r*1.06),2); g.cap(b,c,r*.95,r*.9,1.8); g.ell(c+A(0,0,.8),(r*1.02,r,r*.95),1.8)
    if fine:
        for s in(1,-1): vein(g,[A(20,s*60,170),A(-4,s*62,140),A(-24,s*61,112),A(-26,s*62,80),A(-6,s*66,46)],1.2); vein(g,[A(38,s*58,250),A(50,s*56,226),A(52,s*60,206)],1.1)
        for a,b in((A(40,54,270),A(44,34,232)),(A(26,-66,268),A(46,-52,240)),(A(24,-22,398),A(27,8,382)),(A(27,8,372),A(20,28,362)),(A(12,-54,176),A(34,-60,160))): scar(g,a,b)
        g.band(lambda P:.45*skinfine(P,.34)+.16*noise(P,.9,81)-1.0*(np.abs(np.sin((P[:,2]-.7*P[:,0])*.42+1.5*noise(P,.05,4)))**.5-.5)*np.exp(-((np.hypot(P[:,0]+42,P[:,2]-88)-16)/9)**2)-.8*(np.abs(np.sin(np.hypot(P[:,0]-34,P[:,2]-188)*.5+noise(P,.06,4)))**.5-.5)*np.exp(-((np.hypot(P[:,0]-44,P[:,2]-188)-14)/9)**2)-1.6*np.exp(-(P[:,1]/6)**2)*np.clip(np.sin(P[:,2]*.42),-.2,1)*(P[:,0]<-8)*(P[:,2]>330))
    g.cut(lambda P:2.0-P[:,2]); return g
def scar(g,a,b,r=2.3):
    c=g.snap(spline(np.array([a,lerp(a,b,.5)+A(0,0,3),b]),22),0.); [g.cap(x,y,r,r,2.2) for x,y in zip(c[:-1],c[1:])]; n=g.grad(c); c=c+n*r; [g.cap(x,y,r*.45,r*.45,.9,op='-') for x,y in zip(c[:-1],c[1:])]
HS=.585
def arm_ps(L):
    s=1 if L else -1; return [(A(x,s*y,z),a,b) for x,y,z,a,b in((-9,65,496,22,21),(-10,75,468,20.5,19),(-13,88,424,16.5,15.5),(-15,97,390,15.5,14.5),(-11,102,364,17,15.5),(0,109,318,12.5,11.5),(7,113,284,10.5,8.8))]
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; ps=arm_ps(L); q3_=lambda x,y,z:A(x,s*y,z); P=np.array([q[0] for q in ps]); e=(m-9); g=S3(P.min(0)-A(48+e,60+e,125),P.max(0)+A(52+e,50+e,38+e),vox,m=m); g.limb(ps,9)
    mu(g,q3_(-9,68,505),q3_(-10,88,448),17,5,.85); mu(g,q3_(2,72,476),q3_(-2,95,402),12.5,3.5,.9); mu(g,q3_(-24,76,474),q3_(-24,95,402),12.5,3.5,.9); g.ell(q3_(-27,97,389),(7.5,9,9),4)
    mu(g,q3_(0,102,392),q3_(4,111,322),11.5,3.5,.85); mu(g,q3_(-20,103,386),q3_(-6,112,318),11,3.5,.9); mu(g,q3_(-8,92,384),q3_(2,103,324),10.5,3.5); g.ell(q3_(-2,116,288),(5,4.5,5),3)
    w=ps[-1][0]; h=HS; g.ell(w+A(5,s*2,-34)*A(h,h,h),(39*h,25*h,42*h),9); T=[]; KN_=[]
    for i,(dx,dz,ln) in enumerate(((-33,-56,1),(-11,-62,8),(12,-61,7),(33,-54,-2))):
        q=lambda x,y,z:w+A(x,s*y,z)*h; b0=q(dx*.7+3,5,-32); b1=q(dx+3,14,dz); b2=q(dx*1.10+4,17,dz-46-ln); b3=q(dx*1.10+6,-7,dz-76-ln); b4=q(dx*1.06+6,-31,dz-64-ln); f=.80
        g.cap(b0,b1,16*h*f,15.5*h*f,6); g.ell(b1+A(0,s*3,1),A(15.5,13.5,15)*h*f,3.5); g.cap(b1,b2,13.4*h*f,12.6*h*f,1.6); g.ell(b2+A(0,s*2,0),A(15,13.4,13.6)*h*f,2.8); g.cap(b2,b3,12.6*h*f,12*h*f,1.6); g.ell(b3+A(0,s,-1),A(13,12,12)*h*f,2.4); g.cap(b3,b4,11.8*h*f,9.6*h*f,1.8); T.append((b3,b4)); KN_.append((b1,b2,b3)); g.cap(w+A(dx*.25,s*8,-8),b1+A(0,s*4,3),2.4,2.8,3)
    q=lambda x,y,z:w+A(x,s*y,z)*h; t0,t1,t2=q(26,-8,-20),q(45,-33,-46),q(42,-46,-78); g.cap(t0,t1,16*h,12*h,8); g.ell(t1+A(2,-s,1),A(13.5,12.6,13)*h,3); g.cap(t1,t2,11*h,9*h,2); T.append((t1,t2))
    if fine:
        vein(g,[q3_(8,86,440),q3_(8,96,408),q3_(9,106,374),q3_(12,112,340)],1.4); vein(g,[q3_(-4,104,440),q3_(-6,108,410),q3_(-4,116,380)],1.2); vein(g,[w+A(-2,s*9,-2),w+A(4,s*13,-18),w+A(10,s*13,-36)],1.2); vein(g,[w+A(6,s*10,4),w+A(-8,s*14,-16),w+A(-16,s*13,-34)],1.1); vein(g,[q3_(-14,110,372),q3_(-2,118,346),q3_(4,118,312),w+A(6,s*10,4)],1.3)
        for a,b in((q3_(10,86,470),q3_(-6,106,446)),(q3_(11,92,430),q3_(-8,109,414))): scar(g,a,b)
        z0=w[2]
        def fing(P):
            o=0
            for bs in KN_:
                for b in bs: d=P-b; o=o-.6*np.exp(-((d**2).sum(1))/(11*h)**2)*(np.abs(np.sin((d[:,2]+.25*d[:,0])*.55+1.3*noise(P,.07,3)))**.45-.55)*(P[:,2]<z0-28)
            return o
        g.band(fing); g.band(lambda P:.45*skinfine(P,.34)+.14*noise(P,.9,82)-.6*(np.abs(np.sin((P[:,2]-.2*P[:,0])*.5+1.4*noise(P,.05,3)))**.5-.5)*np.exp(-((P[:,2]-z0+8)/12)**2))
    return g,T,w
def body(): return [torso_sd(V).mesh('body','chest',SKIN,3,1,rough=.62)]
def arms(): return [arm_sd(L,V*.7)[0].mesh('arm','arm'+'RL'[L],SKIN,1,1,rough=.62) for L in(True,False)]
def claws():
    P=[]
    for s in(1,-1):
        for y,p,r in TOES: P.append(claw('toes'+'LR'[s<0],A(p-6,s*(54+y*1.06),11),A(1,s*y*.004,.10),25,r*.80,A(0,0,-1.15)))
    for L in(True,False):
        for a,b in arm_sd(L,5.,False)[1]: d=nrm(b-a); P.append(claw('claw'+'RL'[L],b-d*2,d,15,4.6,A(-.1,-(1 if L else -1)*.2,.5 if d[2]>-.5 else -.2)))
    return P
# ---------------- head, built in the pixels of the sheet's head and scaled
HSC=.86; EYE=A(30,0,600.)
h=lambda p,y,r:A(450-p,y,352-r)
def slim(v):
    v=v.copy(); r=352-v[...,2]; p=450-v[...,0]; v[...,1]*=1-.20*sst(362,404,r)*(1-sst(478,505,p)); return v
def tohead(p): p.v=(slim(p.v/K)*HSC+EYE)*K; return p
def face_sd(vox,fine=True):
    g=S3((-78,-92,-78),(58,92,74),vox,m=7)
    g.ell(h(474,0,328),(47,35,41),1); g.ell(h(455,0,346),(32,31.5,28),10); g.ell(h(443,0,374),(24,24,33),10)
    g.cap(h(470,0,376),h(492,0,424),20,19,14)      # throat
    for s in(1,-1):
        g.cap(h(483,s*23,368),h(464,s*19,391),10,8.5,14); g.cap(h(464,s*19,391),h(430,s*7,409),8.5,8,12)      # slim jaw
        g.ell(h(441,s*25,362),(12,9,7.5),9,rot('z',s*40)); g.cap(h(446,s*28,359),h(470,s*31,353),5,5,11)      # high cheekbone
        c=[h(446,s*31,334),h(434,s*26,335.5),h(426,s*17,340),h(422.5,s*8.5,346)]; r=[3.6,6.6,7.4,5.2]
        for a,b,p,q in zip(c[:-1],c[1:],r[:-1],r[1:]): g.cap(a,b,p,q,6.)
        g.cap(h(441,s*25,326),h(429,s*11,331),2.4,3.,6)      # fold above
        g.ell(h(428.5,s*17.5,353),(9,9.6,4.6),2.2,rot('x',-s*17),op='-')
        g.cap(h(433.5,s*27,347.3),h(428,s*17,350.),2.1,2.3,1.2); g.cap(h(428,s*17,349.2),h(427.4,s*8.6,354.6),2.,1.8,1.2)
        g.cap(h(434,s*27,353.5),h(428.6,s*17.5,357.2),1.6,1.7,1.2); g.cap(h(428.6,s*17.5,357.2),h(427.2,s*9,357.),1.7,1.6,1.2)
    # broad low nose
    g.cap(h(429,0,347),h(419,0,368),6.2,7.4,6); g.ell(h(415.5,0,373),(7.5,8.5,6.8),4)
    for s in(1,-1):
        c=[h(410.5,s*4,368.6),h(411.5,s*10,369),h(416,s*13.6,373),h(417,s*11.5,379),h(413,s*5.5,381)]
        for a,b in zip(c[:-1],c[1:]): g.cap(a,b,3.4,3.4,1.8)
        g.ell(h(410.3,s*7.4,375),(7.5,4.,3.9),1.,rot('x',s*30),op='-')
    g.ell(h(411.8,0,375.4),(3,2.3,4.6),1.4)
    # muzzle, lips drawn down at the corners, teeth showing
    g.ell(h(429,0,388),(17.5,20,14),6)
    up=[(413.5,0,391),(414,6,391),(417,12.5,392.6),(424,18,397),(432,22,403)]
    lo=[(411.5,0,404),(412,7,404.4),(415.5,13,405.3),(423,18.5,406.5),(431,22,407.5)]
    cav=[(415,0,397.6),(416,6,397.8),(419,12.5,399.4),(426,18,402.),(434,22,405.5)]
    P_=lambda L,s:[h(a,s*b,r) for a,b,r in L]
    g.ell(h(427,0,408),(15,18,9),4)
    for s in(1,-1):
        c=P_(up,s); [g.cap(a,b,p,q,3.6) for a,b,p,q in zip(c[:-1],c[1:],[3.,3.3,3.2,2.8],[3.3,3.2,2.8,2.])]
        c=P_(cav,s); [(g.cap(a+A(9,0,0),b+A(9,0,0),p,q,1.1,op='-'),g.cap(a-A(7,0,0),b-A(7,0,0),p*1.4,q*1.3,1.2,op='-')) for a,b,p,q in zip(c[:-1],c[1:],[4.,4.,3.3,2.2],[4.,3.3,2.2,.8])]
        c=P_(lo,s); [g.cap(a,b,3.2,3.1,2.4) for a,b in zip(c[:-1],c[1:])]
        c=P_([(409,1,409.8),(411,9,410.4),(417,17,412.5)],s); [g.cap(a,b,1.2,1.2,2.,op='-') for a,b in zip(c[:-1],c[1:])]
        g.ell(h(418,s*3,414.5),(8.5,7.5,6),7)
        c0=h(420,s*16.5,405.5); ax=nrm(A(.35,s*.55,.75)); u=nrm(np.cross(ax,A(1,0,0))); v=np.cross(ax,u); cc=[c0+(u*np.cos(t)+v*np.sin(t))*6.4 for t in np.linspace(0,6.2832,15)]; [g.cap(a,b,1.9,1.9,1.4) for a,b in zip(cc[:-1],cc[1:])]
        for q,r,k in(([(424,9,362),(425,17,364),(430,25,363)],1.1,1.8),([(419,13,371),(422,18,379),(427,23,389),(433,27,400)],1.4,2.2),([(425,10,341),(421,4,349)],1.,1.6),([(431,29,372),(440,31,384),(452,30,396)],1.2,3.),([(421,10,358),(421.5,12,365)],.9,1.6)):
            c=g.snap(spline(np.array([h(a,s*b,z) for a,b,z in q]),20),.2); [g.cap(a,b,r,r,k,op='-') for a,b in zip(c[:-1],c[1:])]
        b=h(474,s*31,358); t=h(499,s*78,312); ax=nrm(t-b); n=nrm(A(.80,s*.55,.05)); n=nrm(n-ax*(n@ax)); w=np.cross(ax,n); R=np.stack([n,w,ax],1); L=np.linalg.norm(t-b); f=lambda u:lerp(b,t,u)      # long pointed ear
        g.cap(b,f(.25),7,6.5,5); g.ell(f(.36),(4.4,11.,L*.42),3,R); g.cap(f(.45),f(1.06),5.4,.6,3); g.ell(f(.38)+n*4.4,(4.2,7.6,L*.33),1.4,R,op='-'); g.cap(f(.45)+n*4,f(.90)+n*2.4,2.8,.8,1.4,op='-'); g.cap(b+n*4,f(.25)+n*6,2.6,2.4,2)
        sd=w*np.sign(-w[2]); [g.ell(f(k)+sd*e,(12,r,r*.8),.8,R,op='-') for k,e,r in((.46,11.3,2.2),(.70,7.4,1.8))]
    c=g.snap(spline(np.array([h(426,24,324),h(428,30,342),h(434,33,366),h(440,33,378)]),26),.2); n=g.grad(c); [g.cap(x,y,1.25,1.25,1.4) for x,y in zip(c[:-1],c[1:])]; c=c+n*1.1; [g.cap(x,y,.6,.6,.7,op='-') for x,y in zip(c[:-1],c[1:])]      # scar over the left eye
    if fine:
        def f(P):
            y=np.abs(P[:,1]); r=352-P[:,2]; lips=np.exp(-((r-394)/5)**2)*np.exp(-(y/17)**2)*(P[:,0]>20); nose=np.exp(-(((P[:,0]-36)/9)**2+(y/14)**2+((r-374)/9)**2))
            fore=.55*np.sin((r+.25*y)*.75+1.8*noise(P,.05,9))*np.exp(-((r-326)/9)**2)*(P[:,0]>5)
            return .35*np.sin(P[:,1]*1.2+noise(P,.05,41)*3)*lips+fore+(.36*wr(P,.12,11)+.24*wr(P,.27,14)+.08*noise(P,1.1,9))*(1-.7*nose)
        g.band(f,5)
    return g
def head(): p=face_sd(V*.36).mesh('head','head',SKIN,1,1,rough=.6); p.lok=p.v/K; tohead(p); return [p]
def face():
    P=[]
    for s in(1,-1):
        c=h(433.2,s*17.6,353.2); n=26; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3)@(rot('z',s*8)@rot('y',4)).T
        p=Part((c+D*6.6)*K,grid_f(n,2*n,False,True),hexc('#7a6a48'),rough=.12,bone='head',name='eye').orient(); q=aa.ravel(); p.col=np.where((q<.66)[:,None],hexc('#f0a01c')*(1.25-.7*(q[:,None]/.66)),p.col); sl=(np.abs(D[:,1])<.10)&(np.abs(D[:,2])<.34)&(D[:,0]>0); p.col[sl]=.004; p.glow=np.where((q<.6)&~sl,.45,0); p.col=np.where((q>.95)[:,None],hexc('#3a1a12'),p.col); P.append(p)
        C=np.array([h(424,s*15,407),h(417.5,s*17.5,404),h(412,s*21,397),h(410.5,s*23,387),h(413,s*21.5,376)]); rad=lambda t:np.interp(t,[0,.2,.45,.7,.88,1],[4.2,5.,4.7,3.4,1.8,.3])
        p=tube(C*K,lambda t:K*rad(t)*(1+.025*np.sin(t*60)),n=110,m=30,col=HORN,rough=.5,bone='jaw',name='tusk'); nn=noise(p.v/K*[1,1,.3],1.1); p.v=p.v+p.normals()*(nn*.25*K)[:,None]; p.col=p.col*(1+.22*nn)[:,None]*lerp(np.array([.5,.38,.27]),np.ones(3),np.clip(p.t*3,0,1)[:,None]); P.append(p)
        if s<0:
            c2=spline(C,200); tt=np.linspace(92,128,12).astype(int); rr=rad(tt/199.)+.9; rr[[0,1,-2,-1]]+=.7; P.append(tube(c2[tt]*K,lambda t,rr=rr:K*np.interp(t,np.linspace(0,1,12),rr),n=26,m=30,raw=False,col=STEEL,rough=.5,metal=.8,bone='jaw',name='band'))
        for dy,hh,r in((12.4,9.5,2.1),(8.6,6,1.7),(5.2,6,1.7),(1.8,6,1.7)): b=h(415+dy*dy*.03,s*dy,403.5); t_=b+A(1,s*.4,hh); P.append(tube(np.array([b,lerp(b,t_,.5)+A(.6,0,0),t_])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**1.8,.01,1)),n=18,m=14,col=HORN*1.05,rough=.4,bone='jaw',name='tooth')); P[-1].col*=lerp(.5,1.,np.clip(P[-1].t*2.2,0,1))[:,None]
        for dy,hh,r in((13,5.5,1.9),(8,4,1.6),(4.6,4,1.6),(1.5,4,1.6)): b=h(417+dy*dy*.03,s*dy,394.2+dy*.12); P.append(tube(np.array([b,b+A(0,0,-hh*.5),b+A(0,0,-hh)])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**2,.01,1)),n=12,m=12,col=HORN*.85,rough=.4,bone='head',name='tooth'))
        # rings in the ears
        b=h(474,s*31,358); t=h(499,s*78,312)
        for u,r in((.14,10.5),(.33,8.5),(.50,7.)):
            if s<0 and u==.30: continue
            c=lerp(b,t,u)+A(5,s*7,-7-r*.75); P.append(ringp(c,nrm(A(.75,-s*.6,.1)),r,1.75,'head'))
    g=S3(h(450,-22,412),h(416,22,392),.7); g.ell(h(432,0,404),(14,15,3.6),1.4); P.append(g.mesh('zunge','jaw',hexc('#5a2622'),1,1,rough=.35)); [tohead(p) for p in P]; return P
def ringp(c,n,r,w,bone,name='ring'):
    n=nrm(n); u=nrm(np.cross(n,A(.1,.2,1))); v=np.cross(n,u); a=np.linspace(0,2*np.pi,37)[:-1]; b=np.linspace(0,2*np.pi,9)[:-1]; D=u*np.cos(a)[:,None]+v*np.sin(a)[:,None]; W=(c+D*r)[:,None]+D[:,None]*np.cos(b)[None,:,None]*w+n*np.sin(b)[None,:,None]*w; return Part(W.reshape(-1,3)*K,grid_f(36,8,True,True),hexc('#5a5856'),rough=.5,metal=.7,bone=bone,name=name).orient()
# ---------------- cloth
def grid(g): return np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3)
def samp(b,P,c=45.): return map_coordinates(b.d,((P-b.lo)/b.vox).T,order=1,mode='constant',cval=c)
def under(g,arms=True,off=6.,k=10,blur=2.):
    I=grid(g)
    for b,o in((torso_sd(3.,False,40.),off),)+(((arm_sd(True,3.,False,40.)[0],off-1),(arm_sd(False,3.,False,40.)[0],off-1)) if arms else ()):
        c=copy.copy(b); c.d=gaussian_filter(np.minimum(b.d,45),blur); g.d=smin(g.d,samp(c,I).reshape(g.n).astype(F)-F(o),F(k))
weave0=weave; weave=lambda P:.85*weave0(P*.72)+.35*noise(P,.55,19)
def breit(q,sd,sc,k,up=4,far=75.,near=14.):
    """painted blade made broader and its spine straighter: x moves along the row, the base stays"""
    m=sd<0; j=np.arange(m.shape[1]); w_=m.sum(1); mid=np.where(w_>0,(m*j).sum(1)/np.maximum(w_,1),np.nan); i=np.arange(len(mid)); ok=~np.isnan(mid); mid=np.interp(i,i[ok],mid[ok]); c=gaussian_filter(mid,near*up,mode='nearest')/up*sc; cs=gaussian_filter(mid,far*up,mode='nearest')/up*sc; y=-q[:,1]/sc*up; n=len(mid); t=1-sst(n*.90,n*1.,y); a=np.interp(y,i,c); b=np.interp(y,i,cs); o=q.copy(); o[:,0]=q[:,0]*(1-t)+t*(a+.6*(b-a)+(q[:,0]-a)*k); return o
def shell(g,t=1.7): g.d=np.abs(g.d+F(t*.8))-F(t)
rf=lambda c,p=.65:np.abs(np.sin(c*np.pi/2))**p*2-1.15
_KT=None
def kettendruck(P,tief):
    """the chains pull the cloth in and push up a small roll beside them"""
    global _KT
    if _KT is None:
        from scipy.spatial import cKDTree
        _KT=cKDTree(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ketten.npy'))/K)
    d=np.minimum(_KT.query(P,distance_upper_bound=40,workers=4)[0],40.); d=np.maximum(d-3.,0); return tief*(-np.exp(-(d/5.5)**2)+.42*np.exp(-((d-11)/4.5)**2))
def bahnen(c,rand=.16):
    """bands pulled tight and laid over each other: slow rise, short step"""
    u=c-np.floor(c); return np.where(u<1-rand,u/(1-rand),(1-u)/rand)
def bust_sd(vox):
    """torn strips bound round the chest"""
    g=S3((-62,-72,395),(78,72,505),vox,m=20); under(g,False,3.6,6)
    def folds(P): x,y,z=P.T; w=noise(P,.03,3)*1.3+noise(P,.08,4)*.35; a=np.arctan2(y,x); c=(z+.42*y)*.070+.22*w; fr=sst(-10,12,x); return fr*(5.4*bahnen(c)+.45*rf((z+.42*y)*.62+.7*w)+.35*rf((z+.55*y)*1.15+w))+(1-fr)*(2.2*rf((z+.2*y)*.082+w))+.15*wr(P,.09,21,.8)+kettendruck(P,2.6)
    g.band(folds,20); shell(g,1.6)
    def mask(P):
        x,y,z=P.T; a=np.arctan2(y,x); lo=421+5*np.cos(a)+.10*y+4*noise(P,.05,8); hi=481+7*np.abs(np.sin(a))-6*np.exp(-(y/13)**2)*(x>0)+3*noise(P,.07,9); e=np.maximum((lo-z-zack(P,0.,31,.20,(23,60,170)))*.8,z-hi+1.5*noise(P,.2,3)); q=noise(P,.07,41)+.45*noise(P,.18,43); return np.maximum(e,(q-1.02)*12)*.6
    g.cut(mask,7.); g.band(weave,2.5); return g
def shawl_sd(vox):
    """torn cloth lying round the neck and over both shoulders, crossed on the breast"""
    g=S3((-72,-118,340),(76,118,560),vox,m=20); drape(g,A(-8,0,486),(41,60,34),1)
    for s in(1,-1): drape(g,A(-9,s*66,482),(29,29,34),16)
    g.cap(A(20,-32,508),A(38,22,462),9,8,12); under(g,True,6.5,12)
    def folds(P):
        x,y,z=P.T; w=noise(P,.02,3)*.55+noise(P,.05,5)*.22; ay=np.abs(y); ph=np.arctan2(x+9,z-468); fr=sst(-6,20,x)*(1-sst(28,48,ay)); c1=(z*.62+.80*y)*.060+1.5*w; c2=(x+9)*(.075+.012*sst(505,440,z))+.010*(z-468)*np.sign(x+9)*0+1.9*w+.012*(500-z); am=.45+.9*noise(P,.03,77); q=np.clip(am,.12,1.4)
        g_=z*.62+.80*y; b1=g_*.052+.30*w; return fr*(6.6*(.75+.5*np.clip(am,0,1))*bahnen(b1)+.40*rf(g_*.55+1.2*w)+.30*rf(g_*1.1+1.5*w))+(1-fr)*(q*1.6*rf(c2,.8)+4.6*sst(40,62,ay)*bahnen((z*.9-.35*x)*.058+.25*w)+.5*np.clip(noise(P,.04,78)+.1,0,1.2)*rf(c2*2.4+1.1+w))+.14*wr(P,.08,21,.8)+kettendruck(P,2.8)
    g.band(folds,20); shell(g,1.7)
    def mask(P):
        x,y,z=P.T; ay=np.abs(y); a=np.arctan2(y,x+8); fr=x>0
        hem=np.interp(ay,[0,20,45,60,85,110],[462,462,470,476,466,462]); hem=np.where(fr,np.where(y>0,hem-8*np.exp(-((y-18)/22)**2),hem+4),np.interp(ay,[0,40,70,110],[425,436,456,462])); hem=hem+np.interp(ay,[50,72,95],[0,10,16]); e=(hem-z-zack(P,-8.,3,np.interp(ay,[30,60],[.42,.72]),(17,46,150)))*.7; e=np.maximum(e,tears(P,hem,12,23,(16,46),.0,-8.,(2.5,6.5)))
        nx=np.where(x>8,518-.55*(x-8)-.10*y,540)-24*np.clip(1-np.abs(y-6)/34,0,1)*(x>0)+5*np.abs(noise(P,.13,81))*(x>0); r=np.hypot((x+7)/1.0,y/1.0); neck=(z-nx+3*noise(P,.07,8)); q=noise(P,.07,45)+.45*noise(P,.18,47); return np.maximum(np.maximum(e,neck*.8),(q-.92)*12-14*sst(20,55,z-hem))*.6
    g.cut(mask,7.); g.band(weave,2.5); return g
def strips_sd(vox):
    """long torn strips from the shawl down the back and sides"""
    g=S3((-92,-92,95),(20,92,492),vox,m=20); x,y,z=g.off((slice(None),)*3,(0,0,0)); zz=[95,200,300,360,420,470,492]; c=np.interp(g.ax[2],zz,[-26,-24,-22,-18,-14,-10,-10]); rx=np.interp(g.ax[2],zz,[56,53,50,38,33,33,30]); ry=np.interp(g.ax[2],zz,[78,72,66,55,55,60,56]); X,Y=np.broadcast_arrays(x-c[None,None],y+0*x); g.d=((np.sqrt((X/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)[None,None]*1.03).astype(F); under(g,False,6.,8)
    def folds(P): x,y,z=P.T; a=np.arctan2(y,x+18); w=noise(P*[1,1,.5],.03,13)*1.7+noise(P*[1,1,.6],.07,15)*.5; return 4.2*(.65+.9*noise(P*[1,1,.6],.035,16))*rf(a*3.7+w)+.7*np.clip(noise(P,.04,18)*2,0,1)*rf(a*9+1.+3*w)+.22*wr(P,.09,22,.8)
    g.band(folds,20); shell(g,1.6)
    def mask(P):
        x,y,z=P.T; an=np.arctan2(y,-(x+18)); e=np.full(len(P),-99.); wob=.05*noise(P*[1,1,.5],.05,31)+.02*noise(P,.14,32)
        for c0,w0,ln in((-1.22,.17,205),(-.80,.15,262),(-.36,.20,150),(.12,.17,235),(.50,.15,130),(.92,.19,225),(1.28,.13,285)):
            u=np.clip((492-z)/(492-ln),0,1.3); w=w0*(1.15-.5*u)*(1-sst(.80,1.0,u))+.0; e=np.maximum(e,(w-np.abs(an+wob-c0))*48)
        e=np.maximum(-e,-99.)+2.6*np.abs(noise(P,.17,33))+2.*np.abs(noise(P,.06,34)); q=noise(P,.06,46)+.45*noise(P,.16,47); return np.maximum(e,(q-.80)*12)*.6
    g.cut(mask,7.); g.band(weave,2.5); return g
def skirt_sd(vox):
    """torn skirt hanging from the hips, open over the right thigh"""
    g=S3((-88,-98,78),(98,98,388),vox,m=20); x,y,z=g.off((slice(None),)*3,(0,0,0)); zz=[78,150,230,300,340,365,388]; c=np.interp(g.ax[2],zz,[4,4,3,0,-3,-2,-1]); rx=np.interp(g.ax[2],zz,[70,68,60,50,43,36,32]); ry=np.interp(g.ax[2],zz,[86,82,75,66,58,48,43]); X,Y=np.broadcast_arrays(x-c[None,None],y+0*x); g.d=((np.sqrt((X/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)[None,None]*1.03).astype(F); under(g,False,5.,8)
    def folds(P): x,y,z=P.T; a=np.arctan2(y,x); w=noise(P*[1,1,.5],.028,13)*1.9+noise(P*[1,1,.6],.065,15)*.5; g_=sst(385,250,z); return (2.4+4.8*g_)*(.65+.9*noise(P*[1,1,.6],.033,16))*rf(a*3.8+w+z*.006)+.9*rf(a*9+1.+3*w)*np.clip(noise(P,.04,17)*2,0,1)+.22*wr(P,.09,22,.8)
    g.band(folds,20); shell(g,1.6)
    def mask(P):
        x,y,z=P.T; a=np.arctan2(y,x); hem=np.interp(a,[-3.15,-2.4,-1.9,-1.3,-.95,-.55,0,.5,1.,1.5,2.1,2.6,3.15],[150,165,185,240,236,175,160,182,188,205,175,160,150]); e=(hem-z-zack(P,0.,5,.95,(15,44,150)))*.7; e=np.maximum(e,tears(P,hem,19,15,(40,110),.0,0,(2.,5.))); e=np.maximum(e,tears(P,hem,119,13,(50,120),.0,0,(4,9)))
        sl=(.02+.30*sst(352,250,z)); e=np.maximum(e,(sl-np.abs(a+.93+.04*noise(P,.06,7)))*55+2.*noise(P,.13,8)); q=noise(P,.06,46)+.45*noise(P,.16,47); top=z-377+3*noise(P,.09,5); return np.maximum(np.maximum(e,top),(q-.86)*12-9*sst(90,150,z-hem))*.6
    g.cut(mask,7.); g.band(weave,2.5); return g
def around(b,zf,off,n=140,c=(0,0),a0=0,a1=2*np.pi):
    a=np.linspace(a0,a1,n); z=np.array([zf(q) for q in a]); D=np.stack([np.cos(a),np.sin(a),0*a],-1); r=np.full(n,120.); B=np.c_[c[0]+0*a,c[1]+0*a,z]
    for _ in range(70): r-=np.clip(b.at(B+D*r[:,None])-off,-5,6)*.75
    return B+D*r[:,None]
def sash():
    P=[]; b=torso_sd(2.6,False,20.)
    for zf,o,r,tn in((lambda q:373+3*np.sin(2*q),4.5,5.6,.05),(lambda q:365+4*np.sin(q+1),5.,6.2,.045),(lambda q:357+3*np.sin(2*q+2),5.,5.,.06)): c=around(b,zf,o); P.append(twist(np.r_[c[:-1],c[:1]],r,'hips','sash',tn,560,26))
    return P
def cloth(): return [skirt_sd(V*.62).mesh('rock','hips',RED,1,300,rough=.92,team=1.)]+sash()
def shawl(): return [shawl_sd(V*.55).mesh('tuch','chest',RED,1,300,rough=.92,team=1.),bust_sd(V*.55).mesh('brust','chest',RED,1,300,rough=.92,team=1.)]
def strips(): return [strips_sd(V*.62).mesh('streifen','capeA',RED,1,300,rough=.92,team=1.)]
# ---------------- iron after the painted outlines of the sheet
_im=None
def outline(box,flood=None,up=4):
    """signed distance (sheet pixels, inside negative) of what is painted in a box, with the painted holes left out"""
    from scipy.ndimage import label,binary_closing,zoom
    a=np.asarray(Image.open(SH).convert('RGB')).astype(np.float32); x0,y0,x1,y1=box; c=a[y0:y1,x0:x1]; m=np.abs(c-126.3).max(2); m=zoom(gaussian_filter(m,.5),up,order=1); m=binary_closing(m>15,iterations=3); 
    if flood is not None: m=flood(m,up)
    l,n=label(m); k=np.bincount(l.ravel()); k[0]=0; m=l==k.argmax(); l,n=label(~m); k=np.bincount(l.ravel()); m=m|((k<60)[l]&~m); return ((distance_transform_edt(~m)-distance_transform_edt(m))/up).astype(F)
def pits(P,g,n,seed,r=(1.6,3.6),d=1.):
    pass
def plate(box,sd,sc,th,vox,edge,seed,holes,grow=0.,bot=None):
    """flat iron: outline -> plate with worn edge. local axes: x = sheet x, y = -(sheet y), z = thickness, all times sc"""
    h_,w_=sd.shape; x0,y0,x1,y1=box; g=S3((-3,-(y1-y0)*sc-3,-th-4),((x1-x0)*sc+3,3,th+4),vox); U,Y=np.meshgrid(g.ax[0],-g.ax[1],indexing='ij'); up=h_/(y1-y0); d2=map_coordinates(sd,[Y/sc*up,U/sc*up],order=1,mode='constant',cval=30)*sc-grow; q=np.stack([U,-Y,0*U],-1).reshape(-1,3); d2=d2+.35*noise(q,.4,3).reshape(U.shape)
    e=edge(U/sc,Y/sc)*sc; T=np.interp(e,[-1,1.,5,10,16],[.35,.7,th*.62,th*.9,th]); in_=np.interp(-d2,[0,1.2,3.5],[.55,.85,1.]); T=np.minimum(T,T*in_+.2); a=np.abs(g.ax[2])[None,None]-T[...,None]; b=np.broadcast_to(d2[...,None],a.shape); g.d=np.where((a>-1)&(b>-1),np.sqrt(np.maximum(a+1,0)**2+np.maximum(b+1,0)**2)-1,np.maximum(a,b)).astype(F)
    rg=np.random.default_rng(seed); ok=np.argwhere((d2<-3.2)&(e>7)); 
    for k in range(holes):
        i,j=ok[rg.integers(len(ok))]; c=A(U[i,j],-Y[i,j],0); r=rg.uniform(1.,2.5)*(1.25 if k%5==0 else 1); an=rg.uniform(0,3.14); v=A(np.cos(an),np.sin(an),0)*r*.7
        if -d2[i,j]>r*1.6 and k%2==0: g.cap(c-v-A(0,0,9),c-v+A(0,0,9),r*.7,r*.7,.7,op='-'); g.cap(c+v*.5-A(0,0,9),c+v*.5+A(0,0,9),r*.6,r*.6,.7,op='-')
        else: z=rg.choice([-1,1]); g.ell(c+A(0,0,z*(th+.2)),(r*1.5,r*1.1,th*.55),.6,rot('z',np.degrees(an)),op='-')
    g.band(lambda P:.42*fbm(P,.12,3,seed)+.5*np.clip(noise(P,.33,seed+3),-.1,1)-.45*np.exp(-(noise(P,.17,seed+7)/.10)**2)+facet(P,.13,seed,.45),3); return g
CREST=((516,62,604,231),(584,106,653,229),(640,142,706,235),(691,178,754,250),(738,214,790,267),(776,242,818,289),(810,272,851,309))
CP=((25,675,10,.62),(-17,684,-8,.58),(-54,673,-28,.60),(-82,647,-46,.66),(-102,604,-60,.74),(-113,559,-70,.82),(-115,512,-78,.86))      # base x, z, tilt, scale
def front_edge(sd,up,side=-1):
    """distance from the cutting side of a painted blade, column by column"""
    m=sd<0; first=np.where(m.any(1),m.argmax(1) if side<0 else m.shape[1]-1-m[:,::-1].argmax(1),0).astype(float); first=gaussian_filter(first,2.); return lambda U,Y:(U*up-np.interp(Y*up,np.arange(len(first)),first))/up*(1 if side<0 else -1)
def crest():
    P=[]
    for i,(b,(x,z,t,sc)) in enumerate(zip(CREST,CP)):
        import klinge as KL; S=KL.C1 if i==0 else KL.C2; sc=(.178,.150,.131,.115,.101,.091,.082)[i]; y0=-(S['y']-66)*sc; cx=S['cx']*sc*1.13; wd=68*sc*(1 if i==0 else 1.3); si=max(sc/.13,.7)
        p=KL.blade(S,sc,3.3 if i==0 else 2.9*si**.6,V*(.30 if i==0 else .24*si),60+i,bw=26.,wide=1.13,cell=6.*si,fuss=.85); p.name='kamm'; p.bone='head' if i<4 else 'capeA'; sink=(20,20,18,16,14,12,11)[i]
        v=p.v/K; p.v=(v-A(0,sink,0))*K; y0-=sink*.4; root=S3((cx-wd-9,y0-20,-11),(cx+wd+9,y0+16,11),V*.5); [root.cap((cx-wd*.8,y0-9+9*j,0),(cx+wd*.8,y0-9+9*j,0),r_*si**.5,r_*si**.5,3) for j,r_ in enumerate((7.,5.4,3.6))]; root.band(lambda Q:slag(Q*2,.36,90+i),4); rp=root.mesh('kamm',p.bone,IRON*.8,1,1,rough=.7,metal=.6); rp.schneide=0*rp.rough; y0+=sink*.4
        for w in(p,rp):
            v=w.v/K-A(cx,y0,0); v[:,2]+=(.5*np.sin(i*2.2))*v[:,1]*.10; ya=np.radians((7,-8,8,-7,8,-7,6)[i]); v=np.stack([v[:,0]*np.cos(ya)-v[:,2]*np.sin(ya),v[:,1],v[:,0]*np.sin(ya)+v[:,2]*np.cos(ya)],-1); a=np.radians(t); X=-v[:,0]; Z=v[:,1]; w.v=np.stack([x+X*np.cos(a)+Z*np.sin(a),v[:,2],z-3-X*np.sin(a)+Z*np.cos(a)],-1)*K; w.orient(); P.append(w)
    return P
def bracers():
    P=[]
    for L in(True,False):
        s=1 if L else -1; b,_,w=arm_sd(L,2.,False,24.); a0,a1=A(-11,s*102,372),A(4,s*111.5,296); ax=nrm(a1-a0); Ln=np.linalg.norm(a1-a0); g=S3(np.minimum(a0,a1)-A(34,34,20),np.maximum(a0,a1)+A(34,34,14),V*.40); I=grid(g); d=gaussian_filter(samp(b,I,30.).reshape(g.n),3/g.vox); t=((I-a0)@ax).reshape(g.n)
        n=(1.4*noise(I,.09,3+L)+.8*noise(I,.24,5+L)).reshape(g.n); f=lambda off,th,lo_,hi_:np.maximum(np.maximum(np.abs(d-off)-th,(lo_-t+n)*.9),(t-hi_-n)*.9); g.d=f(2.6,1.5,2,Ln-2).astype(F); g.d=smin(g.d,f(3.6,2.1,0,8).astype(F),F(1.6)); g.d=smin(g.d,f(3.4,2.,Ln-7,Ln).astype(F),F(1.6)); del I
        u=nrm(np.cross(ax,A(0,1,0))); v_=np.cross(ax,u); rg=np.random.default_rng(3+L); near=lambda c,D,o:c+D*next((r for r in np.arange(8,45,.4) if float(b.at((c+D*r)[None])[0])>o),22.)
        for i in range(34):      # rusted through
            a=i*2.4+rg.normal(0,.3); tt=rg.uniform(13,Ln-12); c=a0+ax*tt; D=u*np.cos(a)+v_*np.sin(a); q=near(c,D,2.2); r_=rg.uniform(1.1,2.6); e=nrm(ax*rg.normal(0,1)+np.cross(ax,D)*rg.normal(0,1))*r_*rg.uniform(.6,2.); g.cap(q-e-D*4,q-e+D*9,r_,r_*1.2,.8,op='-'); g.cap(q+e-D*4,q+e+D*9,r_*.75,r_,.8,op='-'); g.cap(q-e*.6,q+e*.6,r_*.8,r_*.8,.8,op='-')
        for i in range(9): a=rg.uniform(0,6.28); c=a0+ax*(8 if i<5 else Ln-1); D=u*np.cos(a)+v_*np.sin(a); drip(g,near(c,D,4.6 if i<5 else 4.2),rg.uniform(6,17),rg.uniform(1.2,1.9),i+60*L)
        g.band(lambda P:slag(P*2,.36,31+L),4); P.append(g.mesh('schiene','fore'+'RL'[L],IRON*1.05,1,60,rough=.7,metal=.6))
        for tt,o in((4.,5.6),(Ln-3.5,5.2)):
            for i in range(7): a=i/7*2*np.pi+.3; c=a0+ax*tt; D=u*np.cos(a)+v_*np.sin(a); P.append(rivet(near(c,D,o),D,2.4,'fore'+'RL'[L]))
    return P
# ---------------- glaive
GB=(1508,82,1652,652); GS=.46; GG=A(20.5,-392,0)      # box of the painted blade, scale, grip point
def glaive():
    import klinge as KL; sc=262.2/1294; B=KL.blade(KL.GB,sc,3.6,V*.27,9); q=B.v/K; out=[B]
    y0=-262.2; cx=float(181*sc*1.15); GG[0]=cx; L=300.; c=lambda t:A(cx+2.2*np.sin(t*5.)+1.*np.sin(t*13),y0-L*t,1.6*np.sin(t*7+1))
    g=S3((cx-16,y0-L-6,-14),(cx+16,y0+14,14),V*.45); [g.cap(c(a),c(b),7.4-.5*np.sin(a*9),7.4-.5*np.sin(b*9),2) for a,b in zip(np.linspace(0,1,25)[:-1],np.linspace(0,1,25)[1:])]
    g.band(lambda P:.8*noise(P*[1,.10,1],.55,5)+.45*noise(P*[1,.15,1],1.3,6)-1.1*np.exp(-(noise(P*[1,.12,1],.35,8)/.09)**2)+.5*np.sin(np.arctan2(P[:,0]-cx,P[:,2])*2+P[:,1]*.05),4); out.append(g.mesh('haft','itemR',hexc('#33241a'),1,1,rough=.85))
    g=S3((cx-20,y0-24,-17),(cx+20,y0+26,17),V*.4); g.cap(A(cx,y0+2,0),A(cx,y0-9,0),11.5,10.5,3); g.cap(A(cx,y0+16,0),A(cx,y0-2,0),6.5,10,4); g.cap(A(cx,y0-10,0),A(cx,y0-13,0),12.5,12.5,2); [drip(g,A(cx+a,y0-12,b),l,1.7,i) for i,(a,b,l) in enumerate(((8,6,10),(-9,4,14),(2,-11,9),(-4,10,12)))]
    g.band(lambda P:.45*fbm(P,.16,3,19)+facet(P,.16,19,.5),4); out.append(g.mesh('axehead','itemR',IRON*.95,1,40,rough=.7,metal=.6))
    s2=.066*1.45; p=KL.blade(KL.RB,s2,3.,V*.24,21,bw=36.); q=p.v/K; v=q-A(263*s2*1.15,-(860-66)*s2,0); ye=y0-L; p.v=np.stack([cx+v[:,0],ye+6-v[:,1],-v[:,2]],-1)*K; p.orient(); out.append(p)
    g=S3((cx-17,ye-14,-15),(cx+17,ye+24,15),V*.4); g.cap(A(cx,ye+14,0),A(cx,ye-2,0),10.5,9.5,3); g.cap(A(cx,ye+14,0),A(cx,ye+11,0),11.6,11.6,2); g.band(lambda P:.45*fbm(P,.16,3,29)+facet(P,.16,29,.5),4); out.append(g.mesh('axehead','itemR',IRON*.95,1,40,rough=.7,metal=.6))
    for k,(ya,yb,n) in enumerate(((18,62,5.2),(148,196,5.6),(206,232,3.2))):
        a=np.linspace(0,2*np.pi*n,int(80*n)); t=np.interp(a,[0,a[-1]],[ya,yb])/L; C=np.array([c(q) for q in t]); out.append(twist(C+np.stack([8.6*np.cos(a),4*np.sin(a*1.03+k),8.6*np.sin(a)],-1),[2.2]+[4.]*6+[2.],'itemR','wrap',.05,int(130*n),14,.34))
    for i,(t,l,sx) in enumerate(((62,34,1),(58,26,-1),(196,36,1),(232,30,-1),(230,22,1))): a=c(t/L); out.append(twist([a+A(7*sx,3,7),a+A(10*sx,-6,8),a+A(9*sx,-l*.6,6),a+A(7*sx,-l,5)],[2.8,3.4,2.3,.4],'itemR','wrap',.05,70,12,.35))
    return out
def grip(L): w=arm_ps(L)[-1][0]; return w+A(6,(-1 if L else 1)*19,-91)*HS
gripR=lambda:grip(False); gripL=lambda:grip(True)
def put_glaive(P):
    R=np.stack([A(0,1.,0),A(1.,0,0),A(0,0,-1.)],1); GG[0]=float(np.median(np.concatenate([p.v[:,0] for p in P if p.name=='haft']))/K)
    for p in P: p.v=((p.v/K-GG)@R.T+gripR())*K; (np.linalg.det(R)<0) and setattr(p,'f',p.f[:,::-1])
    return P
# ---------------- mane, chains, rings
def hull(vox,m=14.,shr=0.):
    """outer form of the combed mane; the face stays free"""
    g=S3((-135,-92,300),(70,92,700),vox,m=m); r=shr
    g.ell(A(0,0,628),(51-r,41-r,48-r),1); g.ell(A(-38,0,608),(47-r,50-r,56-r),22); g.ell(A(-66,0,540),(40-r,60-r,74-r),24); g.ell(A(-66,0,458),(34-r,58-r,84-r),24); g.ell(A(-56,0,392),(22-r,40-r,64-r),20)
    for s in(1,-1): a,b=[h(p,s*y,q)*HSC+EYE for p,y,q in((466,40,352),(494,82,308))]; g.cap(a,b,9+r*.3,9+r*.3,7,op='-'); g.cap(a+A(16,0,0),b+A(22,0,0),12,12,7,op='-')
    return g
def hairline(P):
    """> 0 in front of the hairline"""
    q=(P-EYE)/HSC; p=450-q[:,0]; y=np.abs(q[:,1]); r=352-q[:,2]; top=np.interp(y,[0,6,14,25,33,40],[331,324,314,309,318,340]); return np.where(p<474,r-top,np.where(p<490,(484-p)*(r>330)+(r-352)*(r<=330)*.3,-9.))
def field(P,rg_=None):
    x,y,z=P.T; t=np.clip(sst(-18,-62,x)+sst(600,560,z),0,1)[:,None]; a=np.stack([-np.ones_like(x),y*.012,.30*np.ones_like(x)],-1); b=np.stack([-.10*np.ones_like(x),y*.004*(z>470)-y*.006*(z<430),-np.ones_like(x)],-1); return nrm(a*(1-t)+b*t)
def hair():
    rg=np.random.default_rng(6); q_=float(os.environ.get('HAAR','1')); P=[]; g=hull(3.)
    c=hull(V*.8,m=12.,shr=6.)      # dark combed body under the locks
    def comb(P): d=field(P); w=P+np.stack([noise(P,.03,q) for q in(1,2,3)],-1)*9; s_=np.cross(d,g.grad(P)); u=(w*s_).sum(1); return 2.6*(np.abs(noise(np.stack([u,0*u+3,(w*d).sum(1)*.06],-1),.16,5))*2-.7)+1.1*noise(np.stack([u,0*u+3,(w*d).sum(1)*.08],-1),.5,6)
    c.band(comb,10); c.cut(lambda P:hairline(P)+2.,10.); m=c.mesh('maehne','head',HAIR*.55,1,200,rough=.8); P.append(m)
    N0=int(26000*q_); I=np.argwhere(np.abs(g.d)<3.); X=g.lo+I[rg.integers(0,len(I),N0)]*g.vox+rg.uniform(-1.5,1.5,(N0,3)); X=g.snap(X); X=X[(hairline(X)<-1)&((X[:,2]>395)|(rg.random(N0)<.4))]
    def grow(R,L,seg,lift,wild,ns,sp,off):
        n=len(R); C=[R]; p=R.copy(); wv=rg.normal(0,wild,(n,3)); st_=(L/seg)[:,None]
        for k in range(seg):
            d=field(p)+wv*(.5+k/seg)+.35*np.stack([noise(p,.035,q) for q in(11,12,13)],-1); N=g.grad(p); d=nrm(d-N*(d*N).sum(1)[:,None]); p=p+d*st_; e=g.at(p); p=p-g.grad(p)*np.clip(e,-3,60)[:,None]*np.where(p[:,2]<360,.15,.85)[:,None]; C.append(p)
        C=np.stack(C,1); t=np.linspace(0,1,seg+1)[None,:,None]; N=g.grad(C.reshape(-1,3)).reshape(C.shape); C=C+N*(off[:,None,None]+lift[:,None,None]*t**2.2-3.*(1-t)**4)
        if ns>1:
            C=np.repeat(C,ns,0); tt=np.repeat(t,1,0); of=rg.normal(0,sp,(len(C),3)); C=C+of[:,None]*(1-.82*t**.9)*sst(0,.12,t)
        return C
    k=lambda n:X[rg.integers(0,len(X),int(n*q_))]
    for n,ns,L0,r0,sp,seg,lf,wd,o0 in((620,6,(70,150),1.75,3.4,9,(0,9),.10,(-2.5,.5)),(560,6,(60,140),1.7,3.,9,(4,26),.18,(-.5,2.5)),(900,1,(60,150),.75,0,9,(4,26),.26,(0,3))):
        R=k(n); a=len(R); L=rg.uniform(*L0,a)*np.where(R[:,2]<430,.62,1.); C=grow(R,L,seg,rg.uniform(*lf,a)**1.,wd,ns,sp,rg.uniform(*o0,a)); mid=C[:,seg//2]; hd=(mid[:,2]>560)
        for h_,b in((hd,'head'),(~hd,'capeA')): P.append(rope(C[h_],r0*rg.uniform(.7,1.3,h_.sum()),b,'mane',rg))
    # short hairs along the hairline
    I=X[(hairline(X)>-7)&(X[:,2]>590)]; R=I[rg.integers(0,len(I),int(420*q_))]; C=grow(R,rg.uniform(26,60,len(R)),7,rg.uniform(1,8,len(R)),.16,3,1.6,rg.uniform(-1,1.5,len(R))); P.append(rope(C,1.15*rg.uniform(.7,1.3,len(C)),'head','mane',rg))
    return P
def cloud(*ks): return np.concatenate([p.v for k in ks for p in pickle.load(open(f'{D_}/{k}.pkl','rb')) if p.name not in('mane',)])/K
def lay(C,pts,n,off,c0=A(-5,0),sm=3.,rad=7.):
    """a path pushed out onto what is already there"""
    c=spline(np.array(pts,float),n); a=np.arctan2(c[:,1]-c0[1],c[:,0]-c0[0]); D=np.stack([np.cos(a),np.sin(a)],-1); T=cKDTree(C[:,2:3]); r=np.zeros(n)
    for i in range(n):
        k=C[T.query_ball_point(c[i,2:3],rad*.6)]-A(c0[0],c0[1],0); al=k[:,:2]@D[i]; la=np.abs(k[:,0]*D[i,1]-k[:,1]*D[i,0]); ok=(la<rad*.6)&(al>0); r[i]=al[ok].max() if ok.any() else np.nan
    i=np.arange(n); g_=np.isfinite(r); r=np.interp(i,i[g_],r[g_]); r=gaussian_filter(np.maximum(r,gaussian_filter(r,sm)),sm); return np.c_[c0[0]+D[:,0]*(r+off),c0[1]+D[:,1]*(r+off),c[:,2]]
LK=dict(l=8.2,w=4.9,r=2.15); ST=11.4
def loop(C,zf,off,n=150,a0=0.,a1=2*np.pi,**k): a=np.linspace(a0,a1,n); return lay(C,np.stack([-5+40*np.cos(a),40*np.sin(a),np.array([zf(q) for q in a])],-1),n,off,**k)
def chains():
    P=[]; C=cloud('body','shawl','cloth'); B=np.concatenate([p.v for p in pickle.load(open(f'{D_}/shawl.pkl','rb')) if p.name=='brust']+[p.v for p in pickle.load(open(f'{D_}/body.pkl','rb'))]+[p.v[np.abs(p.v[:,1]/K)<40] for p in pickle.load(open(f'{D_}/shawl.pkl','rb')) if p.name=='tuch'])/K; tip=lambda s:1
    F0_=C[(np.abs(C[:,1])<56)&(C[:,2]>400)]
    for s in(1,-1): P.append(chain(lay(F0_,[(-22,s*33,528),(2,s*35,519),(24,s*28,500),(37,s*14,473),(40,-s*8,449),(27,-s*33,431),(2,-s*44,424),(-24,-s*34,418),(-36,0,412)],110,3.6+(s>0)*.9,rad=8.),'chest',ST,1+s,**LK))
    P.append(chain(loop(B,lambda a:414+5*np.sin(a+2),3.4),'chest',ST,3,**LK))
    H_=C[(np.abs(C[:,1])<72)&(C[:,2]<395)]; P.append(chain(loop(H_,lambda a:343+13*np.sin(a-.9),3.4),'hips',ST,4,**LK)); P.append(chain(loop(H_,lambda a:334-15*np.sin(a-.5),4.),'hips',ST,5,**LK))
    F_=C[C[:,2]>330]
    for s in(1,-1):      # braids in front, with iron rings, and thin chains from the hair
        q=[A(-26,s*37,592),A(-24,s*45,566),A(-14,s*51,542)]; low=lay(F_,[(6,s*53,522),(24,s*48,494),(33,s*43,462),(34,s*38,428),(33,s*34,388 if s<0 else 402)],40,3.4,rad=9.); c=spline(np.concatenate([np.array(q),low[::4]]),420); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; T=nrm(np.gradient(c,axis=0)); u=nrm(np.cross(T,A(0,1,.01))); v=np.cross(T,u); ph=L*.21; tp=np.interp(L/L[-1],[0,.1,.85,1],[.8,1,.8,.25])
        for k in range(3): a=ph+k*2*np.pi/3; W=c+(u*np.sin(a)[:,None]*3.1+v*(np.sin(2*a)*1.4)[:,None])*tp[:,None]; b=tube(W*K,lambda t,tp=tp:K*2.9*np.interp(t,np.linspace(0,1,420),tp),n=300,m=12,raw=False,disp=None,col=HAIR,rough=.75,bone='chest',name='zopf'); n_=noise(b.v/K*[1,1,.3],1.2,k); b.v=b.v+b.normals()*(n_*.5*K)[:,None]; b.col=b.col*(1+.5*n_)[:,None]; P.append(b)
        rg=np.random.default_rng(3+(s>0)); e=c[-14]; W=e+np.linspace(0,1,8)[None,:,None]*(A(0,0,-24)+rg.normal(0,1,(40,1,3))*A(3.5,3.5,5))+rg.normal(0,1.6,(40,1,3)); P.append(rope(W,rg.uniform(.7,1.3,40),'chest','mane',rg))
        for k in(120,215,330,398): P.append(tube(c[k:k+9]*K,lambda t:K*4.7*np.interp(t,[0,.2,.8,1],[1.1,1,1,1.1])*np.interp(k,[0,420],[1,.86]),n=12,m=20,raw=False,col=STEEL,rough=.55,metal=.7,bone='chest',name='band'))
        c2=lay(F_,[(4,s*36,548),(16,s*42,520),(30,s*36,496),(38,s*20,474),(40,s*6,452)],50,3.2,rad=8.); P.append(chain(np.concatenate([[A(-14,s*42,592),A(-6,s*42,570)],c2[::4]]),'chest',ST*.86,20+s,l=7.1,w=4.2,r=1.85)) if s>0 else 0
    g=hull(3.); rg=np.random.default_rng(12)
    for x,y,z in((14,28,650),(12,-30,648),(-30,38,632),(-34,-40,626),(-62,42,590),(-66,-40,582),(-78,30,540),(-80,-34,528),(-84,18,486),(-80,-22,470)):
        q=g.snap(np.array([A(x,y,z)]),1.5)[0]; n=g.grad(q[None])[0]; b='head' if z>560 else 'capeA'; P.append(ringp(q,nrm(np.cross(n,field(q[None])[0])+.35*rg.normal(size=3)),rg.uniform(4.6,6.2),1.25,b)); d=field(q[None])[0]
        if z>600: P.append(chain(np.array([q+n*2+d*4,q+n*3+d*14,q+n*3+d*24-A(0,0,4),q+n*2+d*31-A(0,0,9)]),b,8.4,int(abs(x*7)),l=5.9,w=3.5,r=1.5))
    return P
GROUPS=dict(cloth=cloth,shawl=shawl,strips=strips,body=body,arms=arms,claws=claws,head=head,face=face,crest=crest,bracers=bracers,glaive=lambda:put_glaive(glaive()),hair=hair,chains=chains)
LATE=('chains',)
#--ENDE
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
