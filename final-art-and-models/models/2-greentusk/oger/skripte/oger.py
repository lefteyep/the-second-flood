"""Greentusk ogre after bilder/v3/orcs-oger-v4-modellblatt.png, sculpted in the pixels of his sheet (1 px = 4.5 mm, sole at row 838).
python oger.py [part ...] builds and caches in teile/"""
import sys,os,pickle,numpy as np
from orc import *
import orc as O
from werfer import mu,vein
from scipy.ndimage import gaussian_filter,distance_transform_edt as EDT,label,binary_opening,binary_closing
from scipy.spatial import cKDTree
V=float(os.environ.get('V','2.2')); X0=800.; C0=291.; G0=838.; HC_=5.; D_='teile'
qc=lambda px,y,r:A(X0-px,y,G0-r)
SH=Image.open('/root/o/blatt.png').convert('RGB'); S8=np.asarray(SH).astype(float); BG=np.array([128,128,128.])
rot_=(S8[...,0]>S8[...,1]*1.55)&(S8[...,0]>60)&(S8[...,2]<S8[...,0]*.75)&(S8[...,1]<95)      # team cloth of the painting
UP=4
def hem_mask(a,b,r0,r1,minr=0):
    """columns a..b: covered from the top down to the lowest cloth pixel; signed distance in px (minus = cloth)"""
    m=rot_[:,a:b].copy(); m[:r0]=0; m[r1:]=0; l,n=label(m,np.ones((3,3))); c=np.bincount(l.ravel()); c[0]=0; m=c[l]>=40; big=np.asarray(Image.fromarray(m[r0:r1].astype(np.uint8)*255).resize(((b-a)*UP,(r1-r0)*UP),3))>110
    has=big.any(0); low=np.where(has,big.shape[0]-1-big[::-1].argmax(0),-1); cov=np.arange(big.shape[0])[:,None]<=low[None]; return cov,big
def sdist(cov): return (EDT(~cov)-EDT(cov)).astype(np.float32)/UP
def samp2(S,u,v,a,r0): return map_coordinates(S,[(v-r0)*UP,(u-a)*UP],order=1,mode='nearest')
# back view is turned a little: the right half is narrower
ub=lambda y:1282-y*np.where(y<0,.745,1.)     # his left (+y) is on the left of the back view
# ---------------- body
TU=[qc(897,0,240),qc(913,0,297),qc(941,0,385),qc(952,0,455)]
TOES=((103,741,18),(146,742,16.5),(179,764,14.5),(198,794,12))
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-168-e,-215-e,-4),(218+e,215+e,628+e),vox,m=m)
    g.ell(qc(776,0,566),(184,168,112),1,rot('y',6)); g.ell(qc(800,0,440),(156,160,122),50); g.ell(qc(822,0,335),(112,140,94),46,rot('y',-10)); g.ell(qc(842,0,600),(106,150,84),34)
    g.cap(qc(752,0,372),qc(672,0,396),78,54,34)
    for s in(1,-1):
        g.ell(qc(690,s*74,462),(56,72,44),12,rot('y',14)); g.ell(qc(666,s*84,532),(48,84,58),46); g.ell(qc(778,s*118,300+30),(74,62,56),30)      # breast, belly side, shoulder
        g.ell(qc(735,s*150,585),(60,34,40),14); g.ell(qc(880,s*80,430),(70,72,90),26); g.ell(qc(902,s*78,540),(58,78,46),14)      # flank roll, back muscle, back roll
        g.ell(qc(876,s*76,612),(72,74,66),16)      # buttock
        g.limb([(qc(846,s*82,610),80,78),(qc(858,s*98,655),70,68),(qc(852,s*113,694),62,58),(qc(852,s*117,732),65,60),(qc(853,s*118,768),54,52),(qc(853,s*118,800),50,50)],10)
        g.ell(qc(800,s*121,718),(20,36,26),9); g.ell(qc(889,s*121,742),(36,48,42),14); g.ell(qc(885,s*108,655),(48,56,48),14)      # kneecap, calf, back of the thigh
        g.ell(qc(858,s*172,786),(16,9,14),5); g.ell(qc(862,s*68,784),(16,9,13),5)      # ankles
        g.cap(qc(878,s*116,806),qc(800,s*132,815),44,36,14,.80); g.ell(qc(890,s*114,818),(32,40,26),9); g.cap(qc(850,s*140,818),qc(805,s*165,824),30,22,14)
        for y,p,r in TOES:
            a=qc(800,s*(y*.62+48),808); b=qc(p+44,s*(y*.95+5),815); c=qc(p+20,s*y,821); g.cap(a,b,r*1.15,r*1.12,8); g.ell(b+A(0,0,3),(r*1.18,r*1.12,r*1.02),3); g.cap(b,c,r*1.02,r*.98,3); g.ell(c+A(1,0,1),(r*1.05,r*1.08,r*.98),3)
    [g.cap(a,b,55,55,6,op='-') for a,b in zip(TU[:-1],TU[1:])]
    def crease(pts,r,k=5): c=g.snap(spline(np.array(pts,float),26),1.); [g.cap(a,b,r,r,k,op='-') for a,b in zip(c[:-1],c[1:])]
    for s in(1,-1):
        crease([qc(640,s*20,492),qc(632,s*70,505),qc(660,s*125,498),qc(700,s*150,478)],3.4,7); crease([qc(640,s*128,552),qc(690,s*158,560),qc(740,s*172,556)],3.,7)      # under the breast, flank
        crease([qc(630,s*30,652),qc(640,s*80,640),qc(680,s*130,618),qc(730,s*160,600)],3.,6); crease([qc(945,s*20,512),qc(930,s*80,506),qc(890,s*140,500)],3.2,7); crease([qc(938,s*20,565),qc(915,s*85,562),qc(870,s*140,558)],3.2,7)
        crease([qc(925,s*50,688),qc(915,s*110,694),qc(885,s*165,692),qc(840,s*178,684)],7.,13); crease([qc(800,s*80,696),qc(790,s*120,692),qc(805,s*160,690)],4.,8); crease([qc(800,s*78,746),qc(792,s*120,744),qc(808,s*165,742)],4.,9); crease([qc(806,s*75,780),qc(796,s*120,782),qc(815,s*172,780)],5.,9); crease([qc(905,s*70,786),qc(908,s*115,788),qc(890,s*165,786)],4.,9)
    c=g.snap(np.array([qc(960,0,r) for r in range(520,650,8)]),0.); [g.cap(a,b,4.5,4.5,8,op='-') for a,b in zip(c[:-1],c[1:])]
    if fine:
        def f(P):
            x,y,z=P.T; r=G0-z; a=np.abs(y); K1=np.exp(-((r-782)/16)**2)+np.exp(-((r-698)/14)**2)*.8; ro=.85+.3*(noise(P,.018,31))
            horiz=np.abs(np.sin(r*.16+.012*x+1.9*noise(P,.018,5)+.5*noise(P,.05,6)))**.5-.55      # long hanging folds of thick hide
            return ro*skinfine(P,1.25)-1.1*horiz*(1+K1)+.5*noise(P,.045,9)
        g.band(f)
    g.cut(lambda P:2.0-P[:,2]); return g
def arm_ps(L):
    s=1 if L else -1; return [(qc(px,s*y,r),a,b) for px,y,r,a,b in((828,150,378,72,66),(824,184,448,67,60),(812,207,512,70,57),(788,225,562,60,53),(766,230,612,51,49),(752,228,648,51,46))]
GR=(738,217,724)      # where the haft runs through the hand
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; ps=arm_ps(L); pt=lambda px,y,r:qc(px,s*y,r); P=np.array([q[0] for q in ps]); e=(m-9)*1.; g=S3(P.min(0)-A(92+e,88+e,140),P.max(0)+A(100+e,76+e,86+e),vox,m=m); g.limb(ps,16)
    mu(g,pt(790,205,400),pt(780,232,480),46,10,.8); g.ell(pt(866,208,508),(26,30,26),9); mu(g,pt(850,214,520),pt(806,240,600),36,10,.85); mu(g,pt(760,220,520),pt(728,236,604),30,9,.85)
    g.ell(pt(744,234,668),(58,36,38),14); T=[]
    for i,(p0,p1,p2,p3_,r,dr) in enumerate(((715,702,690,694,18.5,0),(738,738,732,733,19.5,6),(764,772,772,768,18.,-2))):
        b0=pt(p0+6,232,664); b1=pt(p1,257,688+dr*.5); b2=pt(p2,260,738+dr); b3=pt(p3_,226,769+dr*.6); b4=pt(p3_+2,192,756+dr*.4)
        g.cap(b0,b1,r*1.12,r*1.08,9); g.ell(b1+A(0,s*4,2),(r*1.12,r*.92,r*.98),5); g.cap(b1,b2,r,r*.95,2.4); g.ell(b2+A(0,s*3,0),(r*1.05,r*.95,r*.90),4); g.cap(b2,b3,r*.94,r*.90,2.4); g.ell(b3+A(0,0,-2),(r*.95,r*.88,r*.86),3.5); g.cap(b3,b4,r*.88,r*.72,2.6); T.append((b3,b4))
    t0,t1,t2=pt(716,212,652),pt(690,188,690),pt(694,176,728); g.cap(t0,t1,25,19,14); g.ell(t1+A(3,-s*2,2),(20,19,19),4); g.cap(t1,t2,17.5,14,3); T.append((t1,t2))
    if fine:
        for q in([(795,240,478),(770,254,515),(752,262,540)],[(806,250,470),(788,262,500)],[(832,214,424),(806,226,416),(788,228,424)]):      # raised old scars
            c=g.snap(spline(np.array([pt(*x) for x in q]),26),0.); n=g.grad(c); [g.cap(x,y,3.2,3.2,2.5) for x,y in zip(c[:-1],c[1:])]; c=c+n*3.2; [g.cap(x,y,1.4,1.4,1.2,op='-') for x,y in zip(c[:-1],c[1:])]
        def f(P):
            x,y,z=P.T; r=G0-z; w=np.exp(-((r-625)/42)**2); fing=sst(676,700,r); el=np.exp(-(np.linalg.norm((P-pt(870,214,508))/A(30,40,30),axis=1))**2)
            ho=np.abs(np.sin((r+.35*x*s*0+.25*x)*.19+1.8*noise(P,.022,5)))**.5-.55; fi=np.abs(np.sin(r*.42+1.5*noise(P,.05,8)))**.5-.55
            return skinfine(P,1.25)-1.6*ho*(w+.35)*(1-fing)-1.5*fi*fing*.9-2.*el*(np.abs(np.sin(r*.35+noise(P,.06,3)))**.5-.5)
        g.band(f)
    return g,T
def claw(bone,r,d,l,rad,bend):
    t=np.linspace(0,1,16)[:,None]; C=r+d*l*t+bend*l*.33*t**2; p=tube(C*K,lambda t:rad*K*np.sqrt(np.clip(1-t**2.2,.004,1)),n=48,m=22,raw=False,flat=.88,col=CLAW,rough=.45,bone=bone,name='claw'); n=noise(p.v/K*[.35,1,1],.30); p.v=p.v+p.normals()*(n*.5*K)[:,None]; p.col=p.col*(1+.3*n)[:,None]; return p
def claws():
    P=[]
    for s in(1,-1):
        for y,p,r in TOES: P.append(claw('toes'+'LR'[s<0],qc(p+24,s*y,818),A(1,s*.02,.10),r*1.75,r*.86,A(0,0,-1.5)))
    for L in(True,False):
        for a,b in arm_sd(L,6.,False)[1]: d=nrm(b-a); P.append(claw('claw'+'RL'[L],b-d*2,d,33,11.5,A(-.1,-(1 if L else -1)*.35,.35 if d[2]>-.5 else -.2)))
    return P
def body(): return [torso_sd(V).mesh('body','chest',SKIN,1,1,rough=.62)]
def arms(): return [arm_sd(L,V*.85)[0].mesh('arm','arm'+'RL'[L],SKIN,1,1,rough=.62) for L in(True,False)]
# ---------------- head
def hp(px,y,r): return qc(px,y,r)
def head_sd(vox,fine=True):
    g=S3(hp(735,-100,470),hp(566,100,318),vox,m=7)
    g.ell(hp(676,0,386),(62,64,54),1); g.cap(hp(690,0,390),hp(728,0,388),58,70,20); g.ell(hp(650,0,372),(38,46,28),14)
    g.ell(hp(634,0,424),(50,72,29),14); g.ell(hp(668,0,415),(50,78,36),16)      # broad jaw
    for s in(1,-1):
        g.ell(hp(660,s*56,400),(34,24,30),12); g.cap(hp(610,s*10,363.5),hp(615,s*24,359),7.6,9.6,4); g.cap(hp(615,s*24,359),hp(624,s*36,360),9.6,9.,4); g.cap(hp(624,s*36,360),hp(647,s*45,366),9.,6.5,5)      # cheek, brow pad
        g.ell(hp(615,s*22.5,372.5),(15,11,3.8),2.2,rot('x',-s*8),op='-'); g.cap(hp(617,s*31,379),hp(610,s*15,380),3.4,3,3.)      # socket, lower lid
        g.ell(hp(622,s*30,389),(20,18,11),7)
    g.ell(hp(608,0,372),(12,10,16),6); g.ell(hp(606,0,384),(13,16.5,10),4)      # nose
    g.ell(hp(607,0,397),(22,38,13),8)      # muzzle
    for s in(1,-1):
        c=[hp(596,s*4,376.5),hp(597,s*12,376),hp(602,s*17.5,381),hp(603,s*16,388.5),hp(598,s*9,391.5)]; [g.cap(a,b,4.2,4.2,2.) for a,b in zip(c[:-1],c[1:])]
        g.ell(hp(595.5,s*9.6,383.6),(9,5.2,4.8),1.,rot('x',s*24),op='-')
    g.cap(hp(592,0,378),hp(592,0,398),1.7,1.5,2.,op='-')
    lip=[(583,0,404),(584,12,405),(589,24,409),(598,33,414.5)]
    for s in(1,-1):
        c=[hp(a-2,s*b,r) for a,b,r in lip]; [g.cap(a,b,5.4,5.4,3.) for a,b in zip(c[:-1],c[1:])]
        c=[hp(a+1,s*b,r+6) for a,b,r in lip]; [g.cap(a,b,5.8,5.8,4.) for a,b in zip(c[:-1],c[1:])]
        c=[hp(a-5,s*b,r-5.0) for a,b,r in lip]+[hp(612,s*40,421)]; [g.cap(a,b,1.6,1.6,1.4,op='-') for a,b in zip(c[:-1],c[1:])]      # mouth line, bent down
        c=[hp(585,s*2,418),hp(588,s*16,420),hp(597,s*28,425)]; [g.cap(a,b,1.7,1.7,3.,op='-') for a,b in zip(c[:-1],c[1:])]
        for px_,y,r,q in((609,41,424,12.),(638,61,418,11.)): g.ell(hp(px_,s*y,r+4),(q*1.2,q*1.1,q),6)      # flesh around the tusks
    g.ell(hp(594,0,430),(14,26,12),8); g.cap(hp(580,0,424),hp(588,0,446),1.4,1.8,3,op='-')
    for s in(1,-1):
        for q,r,k in(([(604,19,389),(612,28,397),(622,35,408)],1.7,3.),([(622,34,378),(634,45,388),(642,50,402)],1.4,3.),([(608,8,352),(616,24,347),(632,38,349)],1.2,2.6),([(615,3,345),(622,20,340),(638,36,342)],1.1,2.6),([(646,52,372),(652,60,386),(655,66,402)],1.4,3.),([(600,8,368),(602,3,364),(605,0,360)],1.2,2.)):
            c=g.snap(spline(np.array([hp(a,s*b,z) for a,b,z in q]),20),.3); [g.cap(a,b,r,r,k,op='-') for a,b in zip(c[:-1],c[1:])]
        b=hp(668,s*52,357); t=hp(690,s*78,333); ax=nrm(t-b); n=nrm(A(.80,s*.45,.05)); n=nrm(n-ax*(n@ax)); R=np.stack([n,np.cross(ax,n),ax],1); L=np.linalg.norm(t-b); m=lerp(b,t,.36)
        g.cap(hp(668,s*46,358),lerp(b,t,.28),11,8,7); g.ell(m,(5.6,12.5,L*.54),4,R); g.cap(m,lerp(b,t,1.1),6,.8,4); g.ell(m+n*5.6,(5.4,8.8,L*.46),1.4,R,op='-'); g.cap(m+n*5.,lerp(b,t,.94)+n*3.,3.2,.9,1.4,op='-')
    if fine: g.band(lambda P:.30*wr(P,.075,11)+.16*wr(P,.17,14)+.08*noise(P,.7,9)-.35*(np.abs(np.sin(np.hypot(P[:,0]-hp(612,0,0)[0],np.abs(P[:,1])-34)*.42+1.6*noise(P,.05,3)))**.5-.55)*np.exp(-((np.abs(P[:,1])-52)/18)**2),5)
    return g
def head():
    p=head_sd(V*.36).mesh('head','head',SKIN,1,1,rough=.6); p.v[:,1]+=HC_*K; return [p]
TUSK=[((610,42,425),(607,45,408),(612,41,381),12.0),((639,63,419),(638,66,402),(637,54,375),12.2)]
def face():
    P=[]
    for s in(1,-1):
        c=hp(618.8,s*22.5,372.6); n=24; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3)@(rot('z',s*8)).T; q=aa.ravel()
        p=Part((c+D*6.4)*K,grid_f(n,2*n,False,True),hexc('#3a2416'),rough=.15,bone='head',name='eye').orient(); ir=q<.62; p.col=np.where(ir[:,None],hexc('#ff8a1a')*(1.2-.8*(q[:,None]/.62)),p.col); p.col[q<.17]=.004; p.glow=np.where(ir&(q>=.17),1.1,0); P.append(p)
        for a,b,t,r in TUSK:
            C=np.array([hp(a[0],s*a[1],a[2]),hp(b[0],s*b[1],b[2]),lerp(hp(b[0],s*b[1],b[2]),hp(t[0],s*t[1],t[2]),.55)+A(1.5,s*2.5,0),hp(t[0],s*t[1],t[2])]); p=tube(C*K,lambda t,r=r:K*r*np.interp(t,[0,.3,.6,.85,1],[.92,.92,.70,.36,.04]),n=110,m=34,col=HORN,rough=.5,bone='jaw',name='tusk'); nn=noise(p.v/K*[1,1,.3],.7); p.v=p.v+p.normals()*(nn*.4*K)[:,None]; P.append(p)
            c2=spline(C,200); P.append(tube(c2[4:80:6]*K,lambda t,r=r:K*(r+.6)*np.interp(t,[0,.05,.12,.88,.95,1],[.92,1.10,1.02,1.02,1.12,.96]),n=36,m=36,raw=False,col=STEEL,rough=.5,metal=.7,bone='jaw',name='band'))
            ax=nrm(c2[50]-c2[30]); u=nrm(A(1,s*.4,0)-ax*(A(1,s*.4,0)@ax)); P.append(ball(c2[40]+u*(r+1.4),1.9,'jaw',STEEL*1.4,'stud'))
        b=hp(592,s*25.5,410); P.append(tube(np.array([b,b+A(1,0,5),b+A(0,-s*.6,12.5)])*K,lambda t:K*3.7*np.sqrt(np.clip(1-t**1.8,.01,1)),n=26,m=16,col=HORN,rough=.4,bone='jaw',name='tooth'))
        b=hp(606,s*33,414); P.append(tube(np.array([b,b+A(1,0,4),b+A(0,0,9)])*K,lambda t:K*2.8*np.sqrt(np.clip(1-t**1.8,.01,1)),n=20,m=14,col=HORN,rough=.4,bone='jaw',name='tooth'))
    for p in P: p.v[:,1]+=HC_*K
    return P
# ---------------- shawl: smooth shell, hem and tears from the painting
def grid_pts(g): return np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3)
def base_(g,off=11.,k=30):
    I=grid_pts(g)
    for b,o in((torso_sd(3.5,False,40.),off),(arm_sd(True,3.5,False,40.)[0],off),(arm_sd(False,3.5,False,40.)[0],off)):
        bd=gaussian_filter(np.minimum(b.d,45),2.6); g.d=smin(g.d,map_coordinates(bd,((I-b.lo)/b.vox).T,order=1,mode='constant',cval=45.).reshape(g.n).astype(F)-F(o),F(k))
_c={}
def views():
    if _c: return _c
    f,_=hem_mask(30,545,230,480); s,sb=hem_mask(675,975,270,505); b,bb=hem_mask(1015,1485,230,515)
    k=np.arange(f.shape[0])/UP+230<372; f[k]=binary_closing(np.pad(f[k],((0,0),(140,140))),np.ones((1,97)))[:,140:-140]
    for (cov,a,r0,L) in((s,675,270,((848,343,17,11,.35),(906,372,8,20,-.4),(778,345,5,12,.6))),(b,1015,230,((1110,378,11,20,.35),(1415,378,9,17,-.3),(1166,385,5,16,.2)))):      # holes
        U,W=np.meshgrid(np.arange(cov.shape[1])/UP+a,np.arange(cov.shape[0])/UP+r0); nz=np.stack([U,W,0*U],-1); w=.22*noise(nz,.12,5)+.18*noise(nz,.3,6)
        for x,y,rx,ry,an in L: c_,s_=np.cos(an),np.sin(an); X,Y=U-x,W-y; cov&=~(np.hypot((X*c_+Y*s_)/rx,(-X*s_+Y*c_)/ry)+w<1)
    _c.update(f=sdist(f),s=sdist(s),b=sdist(b)); return _c
def cover(P,N):
    """signed distance to the painted cloth, blended by where the surface looks"""
    v=views(); x,y,z=P.T; r=G0-z; an=np.arctan2(y,x+40); a=np.abs(an); wf=1-sst(.75,1.15,a); wb=sst(2.0,2.4,a); ws=1-wf-wb; p=X0-x
    return wf*samp2(v['f'],C0+y,r,30,230)+ws*samp2(v['s'],p,r,675,270)+wb*samp2(v['b'],ub(y),r,1015,230)
weave=lambda P:.5*np.sin(P[:,2]*1.9+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*1.9)+.35*noise(P,.35,9)
def shell(vox): g=S3((-190,-300,262),(190,300,640),vox,m=22); base_(g); return g
def cape():
    g=shell(V*.85)
    def folds(P):
        x,y,z=P.T; r=G0-z; a=np.arctan2(y,x+20); w=noise(P*[1,1,.4],.012,3)*.8+noise(P,.03,5)*.25; rr=lambda c:np.abs(np.sin(c*np.pi/2))**.65*2-1.2; dn=sst(300,430,r); return (1.6+4.6*dn)*(.75+.6*noise(P,.02,77))*rr(a*7.5+w)+2.2*dn*rr(a*17+1.3+2*w)*(.6+.8*noise(P,.03,79))+1.2*wr(P,.045,21,.8)
    g.band(folds,24); g.d=np.abs(g.d+F(1.6))-F(1.7)
    rg=np.random.default_rng(11); H1=rg.uniform(.35,1.25,64); H2=rg.uniform(.2,1.2,160)
    def fetzen(P):
        # long pointed tatters as in the painting: notches between them reach 15 to 60 px up into the cloth, finer teeth on top
        x,y,z=P.T; s=np.arctan2(y,x+20)*172+9*noise(P,.022,61)+3*noise(P,.09,62); u=s/25+30; i=np.floor(u).astype(int)%64; q=np.abs(u-np.floor(u)-.5)*2; w=s/7.5+80; j=np.floor(w).astype(int)%160; q2=np.abs(w-np.floor(w)-.5)*2
        h=lerp(H1[i],H1[(i+np.where(u-np.floor(u)>.5,1,-1))%64],.5*q); h2=lerp(H2[j],H2[(j+np.where(w-np.floor(w)>.5,1,-1))%160],.5*q2)
        return 19*h*np.clip((q-.12)/.88,0,1)**1.1+11*h2*np.clip((q2-.15)/.85,0,1)
    def risse(P):
        # a few slits in the lower half, running down with the threads
        x,y,z=P.T; s=np.arctan2(y,x+20)*172; m=noise(np.stack([s*1.,z*.16,0*s],1),.085,63); return m
    def mask(P):
        x,y,z=P.T; p=X0-x; e0=cover(P,None); e=e0+1.2*noise(P,.12,31)-12+fetzen(P)*sst(-62,-24,e0); e=np.maximum(e,np.where((e0>-95)&(e0<-14),(risse(P)-.88)*16,-9)); fr=np.where(np.abs(y)<62+9*noise(P,.05,12)+4*noise(P,.16,13),(1-sst(700,745,p))*30,0); r_=G0-z; zu=r_-np.interp(p,[640,740,800,880,930],[472,484,500,536,540])-14*noise(P,.03,64)-9*noise(P,.11,65)-26*(fetzen(P)/24-.5); return np.maximum(np.maximum(e*.75,fr-4),zu*.7)      # no single strips far below the hem: they stretched at the armpits
    g.cut(mask,8.); l_,n_=label(g.d<0); c_=np.bincount(l_.ravel()); c_[0]=0; g.d[(l_>0)&(c_[l_]<.05*c_.max())]=2.; g.band(weave,3); return [g.mesh('cape','chest',RED,1,500,rough=.92,team=1.)]
# ---------------- belt, knots, aprons
BELT=[(628,0,676),(636,48,668),(655,100,644),(690,142,618),(735,172,604),(800,184,594),(870,164,586),(925,108,584),(950,50,590),(956,0,594)]
def beltpath():
    b=torso_sd(3.,False); c=spline(np.array([qc(*q) for q in BELT]),80); c=b.snap(c,7.); c=gaussian_filter(c,[1.5,0]); c[0,1]=0; c[-1,1]=0; return np.concatenate([c,(c[::-1]*[1,-1,1])[1:-1]])
def knot(c,out,seed,s):
    """soft double knot with two torn tails"""
    P=[]; n=nrm(out); u=nrm(np.cross(n,A(0,0,1))); w=np.cross(u,n); at=lambda a,b,d:c+u*a+w*b+n*d
    P.append(twist([at(-17,2,0),at(-8,14,9),at(8,12,14),at(15,-2,9),at(4,-14,7),at(-10,-8,13),at(-6,6,18),at(8,4,16),at(13,-10,4)],[7,9,9.5,9,9,9,8,6],'hips','knot',.05,260,30,.25))
    P.append(twist([at(-14,8,2),at(0,15,8),at(14,8,4)],[6,8.5,6],'hips','knot',.05,120,28,.25)); return P
def tails(c,out,s):
    P=[]; n=nrm(out); u=nrm(np.cross(n,A(0,0,1)))*s; rg=np.random.default_rng(3)
    for k,(du,ln,wd,lean) in enumerate(((-9,88,15,-6),(8,76,13,6),(0,62,10,1))):
        N,M=90,22; t=np.linspace(0,1,N); a=np.linspace(-1,1,M); T,B=np.meshgrid(t,a,indexing='ij'); q=np.stack([T*3+k*5,B,0*T],-1); w_=wd*np.interp(T,[0,.15,.6,1],[.55,1.,.9,.35])*.5
        rag=(1-.35*np.clip(noise(q*[4,3,1],1.,k+4*s),0,1)); X=c+n*(5+k*1.5)+u*(du+lean*T)[...,None]+u*(B*w_*rag)[...,None]+n*(3.2*np.sin(B*4+T*3+k)+3*noise(q,1.2,7+k))[...,None]-A(0,0,1)*(6+T*ln*(1-.18*np.abs(noise(np.stack([B*3+k*7,0*B,0*B],-1),1.3,5+k))))[...,None]
        p=sheet(X*K,.0085,col=RED,rough=.9,team=1.,bone='hips',name='tail'); P.append(p)
    return P
def belt():
    c=beltpath(); P=[twist(np.r_[c,c[:1]],11.,'hips','sash',.022,900,40,.24)]; b=torso_sd(3.,False)
    for s in(1,-1):
        k=b.snap(qc(738,s*166,606)[None],10.)[0]; o=nrm(A(.35,s*1.,.05)); P+=knot(k,o,3,s)+tails(k,o,s)
    return P
def apron(front):
    a,b_,r0,r1=(200,392,590,842) if front else (1186,1374,585,842); cov,_=hem_mask(a,b_,r0,r1); S=sdist(cov); b=torso_sd(3.,False)
    v=V*.55; g=S3((60,-108,-2),(215,108,190),v) if front else S3((-200,-108,-2),(-40,108,268),v); Y,Z=np.meshgrid(g.ax[1],g.ax[2],indexing='ij'); r=G0-Z; sg=1. if front else -1.
    X=np.full(Y.shape,215. if front else -200.)
    for _ in range(110): X-=sg*np.clip(b.at(np.stack([X,Y,Z],-1).reshape(-1,3)).reshape(X.shape)-5.,0,4); X=np.where(sg*X<(60 if front else 40),sg*(60 if front else 40),X)
    cx=(X0-np.interp(r,[660,690,740,840],[634,640,646,656])) if front else (X0-np.interp(r,[590,640,720,840],[958,958,946,936])); fall=cx-sg*(np.abs(Y)/92)**2*(46 if front else 40)
    X=np.maximum(fall,X) if front else np.minimum(fall,X); X=gaussian_filter(X,5/v); u=C0+Y if front else ub(Y); lum=gaussian_filter(np.log(S8.mean(2)+8),.7); ok=rot_; i=EDT(~ok,return_indices=True)[1]; lum=lum[i[0],i[1]]; lum=lum-gaussian_filter(lum,16); rel=map_coordinates(lum,[r,u],order=1,mode='nearest')
    q=np.stack([0*Y,Y,Z],-1).reshape(-1,3); N_=lambda *a:noise(q,*a).reshape(Y.shape); top=682-26*(np.abs(Y)/80)**1.5 if front else 604+0*Y; c=Y*np.interp(r,[620,700,820],[.045,.07,.10])+1.2*N_(.014,3)+.3*N_(.04,5); X=X+sg*(4.*(np.abs(np.sin(c*np.pi/2))**.7*2-1)+7.*np.clip(rel,-.6,.6))
    e=samp2(S,u.ravel(),r.ravel(),a,r0).reshape(Y.shape); e=np.maximum(e,(top-22-r)*.9) if front else np.maximum(e,586-r); g.d=np.maximum(np.abs(g.ax[0][:,None,None]-X[None])*.72-1.7,e[None]*.8).astype(F); g.band(weave,3); return g.mesh('loinF' if front else 'loinB','skirtF' if front else 'skirtB',RED,1,400,rough=.92,team=1.)
def cloth(): return [apron(True),apron(False)]
# ---------------- iron
def slag(P,a,s): return a*(1.3*fbm(P,.035,3,s)+1.0*np.clip(noise(P,.075,s+3),-.1,1)+.8*np.maximum(noise(P,.05,s+20),0)-1.6*np.exp(-(noise(P,.03,s+7)/.05)**2)*np.clip(noise(P,.02,s+8)*2,0,1))
AX=np.array([qc(886,0,84),qc(888,0,150),qc(891,0,215),qc(909,0,297),qc(937,0,385),qc(949,0,455),qc(953,0,545)])
CRACK=[[(289,136),(287,150),(296,158),(305,170),(302,182),(291,196),(292,206),(286,216)],[(305,175),(318,178),(330,183)],[(318,178),(323,190),(329,194)]]
CRACKB=[[(1284,118),(1282,140),(1275,168),(1281,184),(1291,200),(1284,214),(1268,228),(1262,240)],[(1291,200),(1308,205),(1313,215)],[(1284,230),(1284,250),(1278,285)],[(1279,342),(1281,365),(1277,390),(1281,425)]]
CRACKS=[[(885,140),(884,158),(897,170),(903,190),(906,205),(903,222),(908,232)],[(903,190),(918,196),(928,205)]]
def chimney():
    v=V*.72; g=S3((-215,-66,285),(-22,66,762),v,m=6); I=grid_pts(g); C=spline(AX,400); T=cKDTree(C); d,i=T.query(I,workers=2); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; row=G0-C[i,2]; tz=I[:,2]-G0+84; tan=nrm(np.gradient(C,axis=0)); al=((I-C[i])*tan[i]).sum(1); rad=np.sqrt(np.maximum(d*d-al*al,0)); del d
    R=np.interp(row,[84,215,300,440,545],[50.5,51,47,42,36]); wall=np.maximum(rad-R,(R-9)-rad)
    ta=-al*(i==0)      # above the mouth
    def ringd(r0,r1,out,rd=2.5): a=np.abs(rad-(out+R-9)/2)-(out-R+9)/2; b=np.abs(row-(r0+r1)/2+ta*0)-(r1-r0)/2; b=np.where(i==0,al*-1+r0-84+0*al,b) if r0<=84 else b; return np.sqrt(np.maximum(a+rd,0)**2+np.maximum(b+rd,0)**2)+np.minimum(np.maximum(a,b)+rd,0)-rd
    d0=np.maximum(wall,np.where(i==0,np.abs(al),-9)); d0=smin(d0.astype(F),ringd(84,109,57.5).astype(F),F(2)); d0=smin(d0,ringd(108,131,53.5).astype(F),F(2)); an=np.arctan2(I[:,1],I[:,0]-C[i,0]); q=np.stack([np.cos(an)*3,np.sin(an)*3,0*an],-1); sp=0
    for k,(n,a_) in enumerate(((13,46),(37,20))): u=an/(2*np.pi)*n; f=np.abs((u+.3*np.sin(an*5+k))%1-.5)*2; sp=sp+a_*(1-f)**1.2*(.6+.8*noise(q,1.4,k+3))
    d0=np.maximum(d0,(row-488-sp+16*noise(q,1.,9))*.6); g.d=d0.reshape(g.n).astype(F); plug=np.maximum(rad-(R-8),np.abs(row-150)-6)      # glowing bed inside
    def cr(P):
        o=0; r=G0-P[:,2]; x,y=P[:,0],P[:,1]; cx=np.interp(r,[84,215,300,440],[886,891,905,942]); ang=np.arctan2(y,x-(X0-cx))
        for L_,u,w in((CRACK,C0+y,np.abs(ang)<.95),(CRACKB,ub(np.where(y<0,y*1.3,y)),np.abs(ang)>2.2),(CRACKS,X0-x,(np.abs(ang)>=.95)&(np.abs(ang)<=2.2))):
            for c in L_:
                c=np.array(c,float); dd=np.full(len(P),99.)
                for a,b in zip(c[:-1],c[1:]): e=b-a; tt=np.clip(((u-a[0])*e[0]+(r-a[1])*e[1])/(e@e),0,1); dd=np.minimum(dd,np.hypot(u-a[0]-tt*e[0],r-a[1]-tt*e[1]))
                o=np.maximum(o,np.where(w,np.exp(-((dd+.9*noise(P,.35,3))/1.45)**2),0))
        return o
    g.band(lambda P:slag(P,1.1,2)+.12*noise(P,.5,8)-1.8*np.exp(-(noise(P,.045,33)/.045)**2)*np.clip(noise(P,.03,34)*2,0,1),5); g.band(lambda P:5.2*cr(P),5)
    rg=np.random.default_rng(4)
    for k in range(26): a=rg.uniform(0,6.28); rr=57.5; c=AX[0]+A(np.cos(a)*rr,np.sin(a)*rr,rg.choice([0,-24,-46])); g.ell(c,(rg.uniform(3,8),rg.uniform(3,8),rg.uniform(2,6)),1.5,op='-')
    p=g.mesh('kamin','chest',IRON,1,300,rough=.75,metal=.5); q=p.v/K; h=np.clip(cr(q)*1.6-.55,0,1); T2=T.query(q); rd=np.hypot(q[:,0]-C[T2[1],0],q[:,1]); rw=G0-q[:,2]; inn=np.clip((46-rd)/5,0,1)*(rw<175); p.riss=h; p.innen=inn
    b=S3((-150,-48,672),(-24,48,712),v*1.2); b.ell(qc(888,0,152),(37,37,9),1); b.band(lambda P:6*np.abs(noise(P,.09,3))+3*noise(P,.2,4),12); b=b.mesh('glut','chest',(.02,.012,.01),1,60,rough=.95); return [p,b]
def bracket(row,cx,blk,w=17.):
    pass
def fittings():
    P=[]; v=V*.62; C=spline(AX,400); at=lambda r:np.array([np.interp(r,G0-C[:,2],C[:,k]) for k in(0,1,2)]); dirn=lambda r:nrm(at(r-6)-at(r+6))
    for row,R,h in((300,47.5,13.5),(437,42.5,12.)):
        c=at(row); up=dirn(row); fw=nrm(A(1,0,0)-up*up[0]); Rm=np.stack([fw,A(0,1,0),up],1); g=S3(c-A(75,86,42),c+A(70,86,42),v); I=(grid_pts(g)-c)@Rm; rad=np.hypot(I[:,0],I[:,1]); d=np.maximum(np.maximum(np.abs(rad-R-3)-4.,np.abs(I[:,2])-h),I[:,0]-18); g.d=d.reshape(g.n).astype(F)
        for s in(1,-1):
            b=c+fw*(-12)+A(0,s*(R+13),0); g.bx(b,(20,14,22),3,Rm@rot('y',4*s),3.5); g.bx(b+fw*-20,(4,11,17),2,Rm,2)
        g.band(lambda P:slag(P,.8,row%17),5); P.append(g.mesh('beschlag','chest',IRON,1,300,rough=.7,metal=.55))
        for s in(1,-1): P+=[rivet(c+fw*(-37)+A(0,s*(R+13),0),-fw,5.5,'chest'),rivet(c+fw*(-12)+A(0,s*(R+28),0),A(0,s,0),6.,'chest')]
    for s in(1,-1):      # straps between the clamps
        pts=[at(r)+A(-14,s*(np.interp(r,[300,437],[47.5,42.5])+10),0) for r in(312,350,390,428)]; g=S3(np.min(pts,0)-20,np.max(pts,0)+20,v); [g.cap(a,b,7.5,7.5,2,.62) for a,b in zip(pts[:-1],pts[1:])]; g.band(lambda P:slag(P,.7,5)+1.5*np.exp(-(noise(P,.12,6)/.1)**2)*-1,4); P.append(g.mesh('beschlag','chest',IRON,1,200,rough=.7,metal=.55))
    # slanted collar from the front of the chimney down to the upper clamp
    a=np.linspace(-2.2,2.2,60); c0=at(222); pts=np.stack([c0[0]+np.cos(a)*54,np.sin(a)*54.5,G0-np.interp(np.cos(a),[-.6,-.2,.4,1],[268,250,226,217])],-1); g=S3(pts.min(0)-16,pts.max(0)+16,v); [g.cap(x,y,6.2,6.2,1) for x,y in zip(pts[:-1],pts[1:])]; g.band(lambda P:slag(P,.7,15),4); P.append(g.mesh('beschlag','chest',IRON,1,200,rough=.7,metal=.55))
    return P
SLOT=[(257,565,6.2,10),(280,562,7.4,12),(304,562,7.0,12.5),(327,564,6.8,11),(346,568,5.,9),(255,593,7,12),(279,593,7.6,12.5),(303,593,7.4,12.5),(327,593,6.8,12),(348,593,6.2,11.5),(256,621,6.6,10),(279,624,7.6,12),(302,625,7.6,12),(326,623,6.8,11),(347,620,5.4,9)]
def grate():
    """oval stove grate grown into the belly, coals glow behind"""
    b=torso_sd(3.,False,30.); c=qc(600,8,592); v=V*.5; g=S3(c-A(55,92,70),c+A(30,92,70),v); I=grid_pts(g); d=gaussian_filter(b.d,1.5); d=map_coordinates(d,((I-b.lo)/b.vox).T,order=1,mode='nearest'); y,z=I[:,1]-c[1],I[:,2]-c[2]; e=(np.hypot((y-(-1.))/71,(z+2)/55)-1)*60+2.6*noise(I,.05,3)+1.2*noise(I,.12,4); pl=np.maximum(np.abs(d+1.)-4.0,e); lip=np.maximum(np.abs(d-.2)-4.0,np.abs(e+2.6)-2.6); pl=smin(pl.astype(F),lip.astype(F),F(3)); s=np.full(len(I),99.); r=G0-I[:,2]; u=C0+I[:,1]
    for i,(a,q,w,h) in enumerate(SLOT): X=np.abs(u-a)-w+3.6; Y=np.abs(r-q)-h+3.6; s=np.minimum(s,np.hypot(np.maximum(X,0),np.maximum(Y,0))+np.minimum(np.maximum(X,Y),0)-3.6)
    rim=np.exp(-((s-1.8)/1.7)**2)*1.5; pl=np.maximum(pl-rim*(d>4),-s); g.d=pl.reshape(g.n).astype(F); g.band(lambda P:slag(P,.7,22)+.35*noise(P,.6,4),4); P=[g.mesh('rost','belly',IRON,1,300,rough=.75,metal=.5)]
    h=S3(c-A(55,80,58),c+A(26,80,58),v*1.6); I=grid_pts(h); d=map_coordinates(gaussian_filter(b.d,1.5),((I-b.lo)/b.vox).T,order=1,mode='nearest'); e=(np.hypot((I[:,1]-c[1]+1)/67,(I[:,2]-c[2]+2)/51)-1)*56; h.d=np.maximum(np.abs(d+11)-3.2,e).reshape(h.n).astype(F); h.band(lambda P:2.*noise(P,.12,3)+1.5*np.abs(noise(P,.25,4)),8); p=h.mesh('glut','belly',(.02,.012,.01),1,60,rough=.95); P.append(p)
    P.append(rivet(b.snap(qc(600,7,543)[None],9.)[0],A(1,0,.5),3.4,'belly')); return P
LK=dict(l=14.6,w=8.6,r=4.0)
def chains():
    P=[]; b=torso_sd(3.,False,30.); C=np.concatenate([p.v/K for p in pickle.load(open(f'{D_}/cape.pkl','rb'))]); T=cKDTree(C[::2]); C2=C[::2]; o=qc(800,0,430)
    def lay(pts,n=90,out=8.):
        c=spline(np.array([qc(*q) for q in pts],float),n); y0=c[:,1].copy()
        for _ in range(4):
            c=b.snap(c,np.maximum(out,0)) if _==0 else c; d,i=T.query(c,20); N=nrm((c-o)*[1,.15,1]); h=((C2[i]-c[:,None])*N[:,None]).sum(-1).max(1); m=d[:,0]<34; h=np.where(m,h+out,0); c=c+N*gaussian_filter(np.clip(h,-3,25),1.5)[:,None]; c=gaussian_filter(c,[1.2,0],mode='nearest'); c[:,1]=lerp(c[:,1],y0,.7)
            dd=b.at(c); c=np.where((dd<out-1)[:,None],b.snap(c,out),c)
        return c
    for s in(1,-1):
        P.append(chain(lay([(914,s*60,292),(870,s*78,272),(815,s*100,272),(765,s*118,300),(722,s*124,342),(690,s*116,390),(655,s*92,432),(622,s*52,476),(603,s*8,512)],110),'chest',20.5,30+s,**LK)); P[-1].oben=1
        P.append(chain(lay([(603,s*8,512),(612,s*-48,540),(632,s*-98,570),(662,s*-128,592),(730,s*-164,604)],50,9.),'belly',20.5,40+s,**LK))
        P.append(chain(lay([(938,s*56,452),(945,s*78,490),(938,s*108,530),(918,s*132,566),(862,s*160,586)],40,7.),'spine',20.5,50+s,**LK))
    return P
# ---------------- hammer: the anvil of the sheet on a wrist-thick haft
HK=.76; HG=A(1541,-640,0)
AN=[(1424,142),(1434,138),(1475,140),(1479,146),(1486,140),(1575,139),(1580,150),(1602,155),(1630,155),(1666,150),(1652,172),(1630,192),(1606,206),(1590,216),(1586,232),(1590,252),(1605,263),(1607,284),(1600,287),(1456,287),(1450,282),(1453,266),(1476,262),(1481,244),(1479,226),(1470,212),(1436,208),(1427,196),(1422,165)]
def hammer():
    v=V*.7; box=(1410,125,1680,300); im=Image.new('L',((box[2]-box[0])*4,(box[3]-box[1])*4),0); ImageDraw.Draw(im).polygon([((x-box[0])*4,(y-box[1])*4) for x,y in AN],fill=255); m=np.asarray(im)>127; S_=((EDT(~m)-EDT(m))/4).astype(F)
    g=S3((1412,-298,-62),(1676,-128,62),v); U,Y=np.meshgrid(g.ax[0],-g.ax[1],indexing='ij'); d2=map_coordinates(S_,[(Y-box[1])*4,(U-box[0])*4],order=1,mode='nearest'); q=np.stack([U,-Y,0*U],-1).reshape(-1,3); d2=d2+(1.6*noise(q,.06,3)+.9*noise(q,.2,4)).reshape(U.shape)
    wd=np.interp(Y,[138,206,224,246,262,288],[50,48,33,33,50,54])*np.interp(U,[1560,1585,1640,1668],[1.,.82,.40,.06]); a=np.abs(g.ax[2])[None,None]-wd[...,None]; b=np.broadcast_to(d2[...,None],a.shape); rd=5.; g.d=(np.sqrt(np.maximum(a+rd,0)**2+np.maximum(b+rd,0)**2)+np.minimum(np.maximum(a,b)+rd,0)-rd).astype(F)
    rg=np.random.default_rng(6)
    for k in range(60): x=rg.uniform(1425,1600); y=rg.choice([139,208,264,287]); z=rg.choice([-1,1])*rg.uniform(20,52); r=rg.uniform(4,13)*(.45 if y in(208,264) else 1.); g.ell((x,-y,z),(r*1.3,r*.55,r),1.5,op='-')
    for c in([(1478,139),(1484,165),(1478,190),(1490,212)],[(1572,142),(1555,162),(1530,178),(1500,196),(1484,214)]):
        for z in(52,-52): p=spline(np.array([(x,-y,z) for x,y in c],float),30); p=g.snap(p,.0); p+=rg.normal(0,.8,p.shape); [g.cap(a_,b_,2.6,2.6,2.,op='-') for a_,b_ in zip(p[:-1],p[1:])]
    g.band(lambda P:slag(P,1.3,3)+.5*noise(P,.45,5),6); out=[g.mesh('amboss','itemR',IRON,1,300,rough=.66,metal=.6)]
    g=S3((1500,-850,-40),(1582,-280,40),v); g.bx((1541,-560,0),(26,278,26),2,None,9)
    g.band(lambda P:1.7*noise(P*[1,.035,1],.30,5)+1.1*noise(P*[1,.06,1],.8,6)-2.4*np.exp(-(noise(P*[1,.05,1],.14,9)/.07)**2)-3*np.maximum(noise(P,.03,12)-.55,0)*4,6); out.append(g.mesh('haft','itemR',hexc('#4a3420'),1,1,rough=.85))
    g=S3((1496,-848,-46),(1586,-262,46),v)
    for y,h,w in((287,18,33),(390,18,32),(593,17,32),(818,21,34)): g.bx((1541,-y,0),(w,h,w),1,None,6); g.bx((1541,-y+h-3,0),(w+1.5,3,w+1.5),2,None,2.5); g.bx((1541,-y-h+3,0),(w+1.5,3,w+1.5),2,None,2.5)
    g.band(lambda P:slag(P,.9,9),5); out.append(g.mesh('knauf','itemR',IRON,1,100,rough=.68,metal=.6))
    for y in(290,390,593,818):
        for n in(A(0,0,1.),A(0,0,-1.),A(1.,0,0),A(-1.,0,0)): out.append(rivet(A(1541,-y,0)+n*33.5,n,6.,'itemR'))
    return out
def grip(L): return qc(GR[0],(1 if L else -1)*GR[1],GR[2])
def put(P):
    """haft runs forwards through the right hand, anvil in front, horn up"""
    R=np.stack([A(0,0,1.),A(1.,0,0),A(0,1.,0)],1); 
    for p in P: p.v=((p.v/K-HG)*HK@R.T+grip(False))*K; (np.linalg.det(R)<0) and setattr(p,'f',p.f[:,::-1])
    return P
# ---------------- mane and fur collar
from gorrak_rope import rope
def hairline(y,x):
    """lowest row of the hair for a point of the hump (front: to the brow, sides over the shawl, back beside the chimney)"""
    a=np.abs(y); p=X0-x; return np.interp(a,[0,30,60,110,150,185],[352,328,306,284,282,290])+np.interp(p,[660,700,860,930,975],[10,0,0,20,36])*np.interp(a,[40,110,160],[1,.4,.0])
def hair():
    rg=np.random.default_rng(6); q_=float(os.environ.get('HAAR','1')); P=[]; g=shell(3.); hd=head_sd(2.5,False); I=grid_pts(g); hd_=map_coordinates(hd.d,((I-A(0,HC_,0)-hd.lo)/hd.vox).T,order=1,mode='constant',cval=40.).reshape(g.n); G2=S3((-190,-300,300),(200,300,640),3.,m=22)
    I=grid_pts(G2); d=np.minimum(map_coordinates(g.d,((I-g.lo)/g.vox).T,order=1,mode='constant',cval=45.),map_coordinates(hd.d,((I-A(0,HC_,0)-hd.lo)/hd.vox).T,order=1,mode='constant',cval=45.)-1.); G2.d=gaussian_filter(d.reshape(G2.n),1.2).astype(F)
    def roots(n0,fr=False):
        n=n0*(6 if fr else 1)
        o=qc(800,0,400); D=nrm(np.stack([rg.normal(0,1,n*9),rg.normal(0,1,n*9),np.abs(rg.normal(0,.9,n*9))],-1)); R=o+D*170; R=G2.snap(R,0.,30); ok=np.abs(G2.at(R))<2; p=X0-R[:,0]; r=G0-R[:,2]; a=np.abs(R[:,1]); ok&=r<hairline(R[:,1],R[:,0])+8*noise(R,.06,3); ok&=~((np.abs(R[:,1])<58)&(p>838)); ok&=p>628; ok&=~((p<668)&(a>np.interp(p,[628,650,668],[6,26,46]))); ok&=(p<708)|(not fr); R=R[ok]; return R[:n0]
    def flow(R):
        N=G2.grad(R,4.); p=X0-R[:,0]; y=R[:,1]; a=np.abs(y); sd=np.sign(y+1e-6)*np.clip(a/95,0,1)**.8; T=np.stack([-np.interp(p,[640,720,820,880,950],[1.,1.,.75,.35,.1]),sd*np.interp(p,[640,700,800,900],[.35,.65,1.,1.]),np.interp(p,[640,700,780,860],[.45,.30,0,-.35])-.45*np.clip(a/130,0,1)],-1); T=T-(T*N).sum(1)[:,None]*N; return N,nrm(T)
    seg=8; t=np.linspace(0,1,seg+1)[None,:,None]
    for (nl,ns,l0,r0,sp,li) in((int(1300*q_),9,.72,1.7,9.,.62),(int(2300*q_),10,1.,1.35,9.,.42),(int(1900*q_),9,.72,1.5,10.,.24),(int(700*q_),1,1.15,1.1,0.,.60)):
        R=roots(nl,l0==.72 and sp<9.5); nl=len(R); N,T=flow(R); p=X0-R[:,0]; a=np.abs(R[:,1]); L=np.interp(p,[630,660,720,800,900],[27,52,80,86,78])*l0*rg.uniform(.6,1.45,nl)*np.interp(a,[0,90,150,190],[1,1.05,1.05,.95]); D=nrm(T+N*(li+.08+rg.normal(0,.20,nl))[:,None]+rg.normal(0,.13,(nl,3))); S_=nrm(np.cross(D,N)+rg.normal(0,.3,(nl,3))); am=rg.normal(0,.11,nl)[:,None,None]; ph=rg.uniform(0,6.28,nl)[:,None,None]; B=T*.25-N*.10+A(0,0,-.34)*rg.uniform(.4,1.5,nl)[:,None]
        C=R[:,None]-N[:,None]*9+D[:,None]*L[:,None,None]*t+B[:,None]*L[:,None,None]*t**2.2+S_[:,None]*L[:,None,None]*am*np.sin(t*4.2+ph)*t
        k=np.repeat(np.arange(nl),ns); n=len(k); of=rg.normal(size=(n,3)); of-=(of*D[k]).sum(1)[:,None]*D[k]; of*=sp*.55; W_=C[k]; cut=rg.uniform(.72,1.05,n)[:,None,None]; W_=W_[:,:1]+(W_-W_[:,:1])*cut+of[:,None]*(1-.86*t**.8)+rg.normal(0,.035,(n,3))[:,None]*L[k][:,None,None]*t**1.6
        hd_b=(X0-R[k][:,0])<672
        for h_,b in((hd_b,'head'),(~hd_b,'chest')): P.append(rope(W_[h_],r0*rg.uniform(.7,1.3,h_.sum()),b,'mane',rg))
    # dark undercoat below the locks
    I=grid_pts(G2); r=G0-I[:,2]; p=X0-I[:,0]; a=np.abs(I[:,1]); e=r-hairline(I[:,1],I[:,0])+6+7*noise(I,.07,5); e=np.maximum(e,np.where(p<668,(a-np.interp(p,[628,650,668],[2,22,42]))*1.,-9)); e=np.maximum(e,(632-p)); e=np.maximum(e,np.where((p>835),56-a,-9)); G2.d=np.maximum(np.abs(G2.d+F(1.0))-F(1.8),(e*.6).reshape(G2.n)).astype(F); G2.band(lambda P:1.2*noise(P*[.3,1,1],.4,4),4); u=G2.mesh('unterfell','chest',HAIR*.5,1,300,rough=.9); P.append(u); return P
GROUPS=dict(cape=cape,body=body,arms=arms,claws=claws,head=head,face=face,belt=belt,cloth=cloth,chimney=chimney,fittings=fittings,grate=grate,hammer=lambda:put(hammer()),chains=chains,hair=hair)
def load(which=None): return sum((pickle.load(open(f'{D_}/{k}.pkl','rb')) for k in(which or GROUPS)),[])
if __name__=='__main__':
    import time; from multiprocessing import get_context; os.makedirs(D_,exist_ok=True)
    def run(k):
        t=time.time()
        try: P=GROUPS[k](); pickle.dump(P,open(f'{D_}/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
        except Exception: import traceback; print('FEHLER',k); traceback.print_exc()
    import __main__; __main__.run=run; todo=sys.argv[1:] or list(GROUPS); late=[k for k in todo if k=='chains']; first=[k for k in todo if k not in late]
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,first,1); pool.map(run,late,1)
