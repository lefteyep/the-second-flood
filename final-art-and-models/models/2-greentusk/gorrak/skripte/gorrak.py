"""Gorrak Boarskull after bilder/v3/orcs-gorrak-v4-modellblatt.png. Shares cloth, chain, hair and iron methods with orc.py / werfer.py; own body, face, bone helmet, slag shoulders, furnace door, bracers and cleaver.
All measures are pixels of his own sheet (1 px = 3.1 mm, sole at row 850). python gorrak.py [part ...] builds and caches in gorrak/"""
import sys,os,pickle,copy,numpy as np
import orc as O, werfer as W
from orc import *
from werfer import mu,vein
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
V=float(os.environ.get('V','2.2')); C0=270.; X0=790.; G0=850.; D_='gorrak'
q3=lambda px,f,r:A(X0-px,f-C0,G0-r)
qc=lambda px,y,r:A(X0-px,y,G0-r)
BONE=hexc('#a89a80')
TOES=((66,718,19),(100,708,19.5),(133,713,18.5),(163,729,16.5))      # sideways, tip in side view, radius
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-140-e,-190-e,-4),(190+e,190+e,690),vox,m=m)
    g.ell(qc(788,0,312),(116,134,110),1,rot('y',-16)); g.ell(qc(742,0,400),(108,122,95),40); g.ell(qc(742,0,515),(104,116,98),34); g.ell(qc(800,0,600),(74,104,58),28)
    g.cap(qc(690,0,300),qc(630,0,318),84,66,40)
    for s in(1,-1):
        g.ell(qc(662,s*56,415),(48,56,38),8,rot('y',16)); g.cap(qc(680,s*30,255),qc(752,s*120,320),44,52,26); g.ell(qc(840,s*74,390),(50,52,92),18,rot('y',-12))      # breast, trapezius, broad back
        mu(g,qc(700,s*112,400),qc(752,s*104,520),32,10); g.ell(qc(665,s*40,585),(40,46,20),9); g.ell(qc(690,s*92,560),(48,34,26),9)      # flank, belly folds
        g.ell(qc(838,s*50,622),(50,52,50),14)
        g.limb([(qc(800,s*66,610),66,54),(qc(786,s*84,645),62,55),(qc(772,s*98,682),50,45),(qc(790,s*102,712),44,38),(qc(810,s*105,742),44,38),(qc(824,s*108,770),35,33),(qc(832,s*109,796),41,38)],10)
        g.ell(qc(731,s*96,676),(24,34,30),7); g.ell(qc(742,s*98,704),(14,25,7),5); mu(g,qc(768,s*122,600),qc(752,s*118,676),24,8,.8); mu(g,qc(756,s*76,605),qc(744,s*82,676),20,7,.8); mu(g,qc(838,s*112,690),qc(846,s*110,764),21,8)      # kneecap, thigh, calf
        g.cap(qc(866,s*108,742),qc(868,s*106,808),8,11,9); g.ell(qc(832,s*140,790),(11,8,12),4); g.ell(qc(832,s*76,788),(11,8,12),4)
        for k in range(3): g.cap(qc(786-k*4,s*76,768+k*10),qc(784-k*4,s*136,770+k*10),4.5,4.5,4)      # thick ankle folds
        g.cap(qc(836,s*106,815),qc(765,s*113,824),42,29,12,.76); g.ell(qc(856,s*104,828),(27,33,24),8)
        for y,p,r in TOES:
            a=qc(772,s*(y*.75+28),818); b=qc(p+34,s*(y*.96+4),824); c=qc(p+13,s*y,832); g.cap(a,b,r*1.05,r*1.08,6); g.ell(b+A(0,0,3),(r*1.1,r*1.08,r*1.02),2.5); g.cap(b,c,r*.98,r*.92,2.5); g.ell(c+A(1,0,1),(r*1.0,r*1.02,r*.92),2.5)
            for k in range(3): g.cap(b+A(9-k*7,-r*.6,r*.93),b+A(9-k*7,r*.6,r*.93),2.4,2.4,2.2)
    if fine:
        def sp(P):
            x,y,z=P.T; a=np.abs(y); K1=np.exp(-((np.hypot(x-qc(740,0,0)[0],z-(G0-682))-10)/22)**2)*(a>45); K2=np.exp(-((z-(G0-780))/20)**2)*(a>45)
            return skinfine(P,1.8)-1.8*(np.abs(np.sin(np.hypot(x-qc(752,0,0)[0],z-(G0-690))*.34+1.4*noise(P,.04,4)))**.5-.5)*K1-2.1*(np.abs(np.sin(z*.30+.02*x+1.6*noise(P,.035,5)))**.5-.5)*K2
        g.band(sp)
    g.cut(lambda P:2.0-P[:,2]); return g
def arm_ps(L):
    s=1 if L else -1; return [(qc(px,s*y,r),a,b) for px,y,r,a,b in((756,146,335,62,56),(750,168,398,67,60),(742,184,458,58,54),(729,193,522,54,50),(709,197,590,49,45),(692,198,650,43,38))]
HS=1.24
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; ps=arm_ps(L); pt=lambda px,o,r:qc(px,s*o,r)
    P=np.array([q[0] for q in ps]); e=(m-9)*1.; g=S3(P.min(0)-A(98+e,80+e,205),P.max(0)+A(92+e,82+e,80+e),vox,m=m); g.limb(ps,14)
    mu(g,pt(742,182,318),pt(738,204,428),42,9,.8); mu(g,pt(702,170,385),pt(690,186,492),33,7,.9); mu(g,pt(796,168,372),pt(778,186,492),33,8,.9); g.ell(pt(778,200,505),(20,22,20),7)
    mu(g,pt(702,214,492),pt(674,216,610),28,8,.85); mu(g,pt(752,206,515),pt(712,208,630),26,8,.9); mu(g,pt(716,160,515),pt(690,166,620),24,8)
    w=ps[-1][0]; h=HS; g.ell(w+A(5,s*2,-36),(43*h*.95,29*h,44*h),12); T=[]; KN_=[]
    for i,(dx,dz,ln) in enumerate(((-33,-56,0),(1,-62,5),(33,-55,-3))):
        q=lambda x,y,z:w+A(x,s*y,z)*h; b0=q(dx*.7+3,5,-34); b1=q(dx+3,14,dz); b2=q(dx*1.16+4,17,dz-44-ln); b3=q(dx*1.18+6,-4,dz-73-ln); b4=q(dx*1.14+7,-26,dz-76-ln)
        g.cap(b0,b1,18*h,17*h,9); g.ell(b1+A(0,s*4,2),A(17.5,14.5,16)*h,5); g.cap(b1,b2,16*h,15*h,2.); g.ell(b2+A(0,s*3,-1),A(16.6,15,15)*h,4); g.cap(b2,b3,14.6*h,14*h,2.); g.ell(b3+A(0,s,-2),A(14.8,13.6,13.4)*h,3.5); g.cap(b3,b4,13.6*h,11*h,2.5); T.append((b3,b4))
        KN_.append((b1,b2,b3))
        g.cap(w+A(dx*.35,s*20,-10)*A(1,1,1),b1+A(0,s*7,4),4.5,5,5)
    q=lambda x,y,z:w+A(x,s*y,z)*h; t0,t1,t2=q(28,-8,-20),q(47,-35,-46),q(43,-46,-78); g.cap(t0,t1,20*h,14.5*h,12); g.ell(t1+A(3,-s*2,2),A(16,15,15.5)*h,4); g.cap(t1,t2,13.4*h,10.8*h,3); T.append((t1,t2))
    if fine:
        vein(g,[pt(690,206,420),pt(680,212,460),pt(676,222,500)],2.2); vein(g,[pt(700,226,400),pt(696,232,440),pt(690,236,480)],1.9)
        sc=[(pt(700,204,378),pt(735,232,430)),(pt(712,214,402),pt(722,226,395)),(pt(690,208,470),pt(712,236,505))]
        for a,b in sc:      # raised old scars with a groove
            c=g.snap(spline(np.array([a,lerp(a,b,.5)+A(0,0,4),b]),24),0.); [g.cap(x,y,3.4,3.4,2.5) for x,y in zip(c[:-1],c[1:])]; n=g.grad(c); c=c+n*3.4; [g.cap(x,y,1.5,1.5,1.2,op='-') for x,y in zip(c[:-1],c[1:])]
        z0=w[2]
        def fing(P):      # bark-like folds over the knuckles
            o=0
            for bs in KN_:
                for b in bs: d=P-b; r_=np.sqrt((d**2).sum(1)); o=o-1.7*np.exp(-(r_/(20*h))**2)*(np.abs(np.sin((d[:,2]+.25*d[:,0])*.30+1.6*noise(P,.05,int(abs(b[0]))%50)))**.45-.55)*(P[:,2]<z0-40)
            return o
        g.band(fing); g.band(lambda P:skinfine(P,1.75)-1.1*(np.abs(np.sin((P[:,2]-.25*P[:,0])*.33+1.5*noise(P,.04,3)))**.5-.5)*np.exp(-((P[:,2]-z0+12)/20)**2))
    return g,T,w
def claw(bone,r,d,l,rad,bend):
    t=np.linspace(0,1,16)[:,None]; C=r+d*l*t+bend*l*.33*t**2; p=tube(C*K,lambda t:rad*K*np.sqrt(np.clip(1-t**2.2,.004,1)),n=48,m=22,raw=False,flat=.88,col=CLAW,rough=.45,bone=bone,name='claw'); n=noise(p.v/K*[.35,1,1],.30); p.v=p.v+p.normals()*(n*.5*K)[:,None]; p.col=p.col*(.7+.9*p.t**2)[:,None]*(1+.3*n)[:,None]; return p
def claws():
    P=[]
    for s in(1,-1):
        for y,p,r in TOES: P.append(claw('toes'+'LR'[s<0],qc(p+17,s*y,825),A(1,0,.05),37,r*.90,A(0,0,-1.15)))
    for L in(True,False):
        for a,b in arm_sd(L,6.,False)[1]: d=nrm(b-a); P.append(claw('claw'+'RL'[L],b-d*3,d,44,11.6,A(-.1,-(1 if L else -1)*.35,.35 if d[2]>-.5 else -.2)))
    return P
def body(): return [torso_sd(V).mesh('body','chest',SKIN,1,1,rough=.62)]
def arms(): return [arm_sd(L,V*.75)[0].mesh('arm','arm'+'RL'[L],SKIN,1,1,rough=.62) for L in(True,False)]
# ---------------- head: built in the warrior's head pixels, then put on the sheet
HSC=1.17; EW=O.H(504,0,327); EG=qc(570,0,316)
def tohead(p): p.v=((p.v/K-EW)*HSC+EG)*K; return p
def h2g(P): return (np.asarray(P)-EW)*HSC+EG
def face_sd(vox,fine=True):
    """gorilla-like: two thick brow pads with a cleft, pouches under the eyes, ape nose with comma nostrils, long smooth upper lip, mouth corners pulled down, rolled lower lip, broad jaw"""
    g=S3(H(632,-86,430),H(450,86,240),vox,m=7)
    g.ell(H(552,0,325),(54,45,46),1); g.cap(H(575,0,324),H(625,0,322),54,60,20); g.ell(H(526,0,316),(32,38,24),12)
    g.ell(H(516,0,358),(34,40,30),12)      # muzzle core
    for s in(1,-1):
        c=[H(521,s*46,318),H(504,s*37,311.5),H(491,s*25,313),H(485,s*13,321),H(487,s*8,328)]; r=[8.,10.5,11.5,9.,5.5]
        for a,b,p,q in zip(c[:-1],c[1:],r[:-1],r[1:]): g.cap(a,b,p,q,4)
        g.cap(H(517,s*43,303),H(500,s*22,299),6,7,6)      # fold above the brow
        g.ell(H(508,s*37,341),(16,14,8),7,rot('x',-s*14)@rot('z',s*20)); g.ell(H(520,s*43,352),(20,12,19),9)      # pouch, cheek
        g.ell(H(536,s*44,376),(30,14,28),14)      # jaw muscle
        g.ell(H(499,s*24,328.5),(14,13.5,5.6),2.5,rot('x',-s*12),op='-')      # eye socket
        g.cap(H(502,s*37,322),H(496.5,s*24,323),2.6,2.7,1.6); g.cap(H(496.5,s*24,323),H(495,s*13,326.5),2.7,2.6,1.6); g.cap(H(503,s*37,331.5),H(497.5,s*24,333.6),2.3,2.3,1.6); g.cap(H(497.5,s*24,333.6),H(495,s*13,330.5),2.3,2.2,1.6)      # eyelids
    # nose: round rim, two comma holes open to the front and side
    g.ell(H(490,0,338),(15,19,13),5); g.cap(H(500,0,322),H(486,0,334),6.5,8.5,5)
    for s in(1,-1):
        c=[H(473,s*5.5,330.5),H(474,s*15.5,330.5),H(480,s*23.5,336),H(482,s*22,345),H(476.5,s*11.5,349.5)]
        for a,b in zip(c[:-1],c[1:]): g.cap(a,b,6.2,6.2,2.6)
        g.ell(H(472.5,s*12.3,340),(13,7.,7.),1.2,rot('x',s*34),op='-'); g.cap(H(472,s*16,338),H(480,s*25.5,337),3.,1.5,1.6,op='-')
    g.ell(H(475.5,0,341),(4.6,3.8,8.5),2.); g.ell(H(484,0,342),(10,16,8),4)
    # upper lip: high smooth dome with a groove in the middle, edge arched, corners down
    g.ell(H(493,0,350),(18,28,12),6)
    up=[H(479,0,356),H(479.5,11,356),H(484,22,359.5),H(493,33,367),H(505,42,379)]
    for s in(1,-1):
        c=[q*A(1,s,1) if False else A(q[0],O.HC+s*(q[1]-O.HC),q[2]) for q in up]; rr=[6.4,6.8,6.8,6.2,5.]
        for a,b,p,q in zip(c[:-1],c[1:],rr[:-1],rr[1:]): g.cap(a,b,p,q,4.5)
    g.cap(H(474,0,349),H(472,0,360),1.7,2.1,2.,op='-')
    # lower jaw: broad, lip rolled outwards, chin with a step under the lip
    g.ell(H(507,0,400),(37,42,17),7); g.ell(H(484,0,402),(17,26,12),6)
    lo=[(478,0,383),(478.5,12,383.5),(483,24,385.5),(492,35,389),(505,43,392)]
    cav=[(486,0,372),(486,12,372.5),(491,24,374.5),(501,35,380),(512,43,387)]
    for s in(1,-1):
        c=[H(a,s*b,r) for a,b,r in cav]
        for a,b,p,q in zip(c[:-1],c[1:],[7.8,7.8,6.8,5.],[7.8,6.8,5.,2.]): g.cap(a-A(12,0,0),b-A(12,0,0),p*1.5,q*1.4,2.,op='-'); g.cap(a+A(14,0,0),b+A(10,0,0),p,q,1.6,op='-')
        c=[H(a,s*b,r) for a,b,r in lo]
        for a,b in zip(c[:-1],c[1:]): g.cap(a,b,6.4,6.4,3.)
        c=[H(473,s*2,392),H(476,s*16,393),H(486,s*30,397),H(499,s*41,401)]
        for a,b in zip(c[:-1],c[1:]): g.cap(a,b,2.2,2.2,3.,op='-')      # step below the lip
        g.ell(H(478,s*10,405),(11,11,9),4)
    g.cap(H(467,0,398),H(473,0,414),1.8,2.4,3,op='-')
    for s in(1,-1):      # folds that carry the snarl
        L=(([(494,16,322),(500,27,320),(508,38,322)],2.2,2.),            # crease between brow and lid
           ([(497,14,336),(503,26,341),(511,40,349),(517,48,350)],1.9,2.5),([(498,17,342),(506,29,350),(515,43,360)],1.7,2.5),      # below the pouch
           ([(488,20,340),(494,28,350),(501,37,364),(509,43,378)],2.6,3.),([(497,34,348),(506,43,360),(514,48,374)],1.9,3.),
           ([(483,18,352),(488,26,360),(496,34,369)],1.2,2.),([(480,15,356),(484,22,363),(490,29,369)],1.,2.),([(519,53,344),(524,55,360),(527,55,378)],1.6,3.))
        for q,r,k in L:
            c=spline(np.array([H(a,s*b,z) for a,b,z in q]),24); c=g.snap(c,.4); [g.cap(a,b,r,r,k,op='-') for a,b in zip(c[:-1],c[1:])]
        for a,b,p,q in((H(512,s*22,398),H(499,s*33,401),15.,14.4),): g.cap(a,b,p,q,7)
        c0=H(498,s*36,401.5); ax0=nrm(H(494,s*50,404)-H(504,s*28,400)); u0=nrm(np.cross(ax0,[0,0,1.])); v0=np.cross(ax0,u0); cc=[c0+(u0*np.cos(t)+v0*np.sin(t))*12.2 for t in np.linspace(0,2*np.pi,17)]; [g.cap(a,b,3.4,3.4,2.2) for a,b in zip(cc[:-1],cc[1:])]      # flesh the big tusk grows out of
        # ear: pointed leaf standing beside the temple
        b=H(546,s*46,341); t=H(566,s*76,322); ax=nrm(t-b); n=nrm(A(.86,s*.35,.10)); n=nrm(n-ax*(n@ax)); w=np.cross(ax,n); R=np.stack([n,np.cross(ax,n),ax],1); L=np.linalg.norm(t-b); m=lerp(b,t,.38)
        g.cap(H(546,s*41,341),lerp(b,t,.30),11,9,7); g.ell(m,(6.5,12.5,L*.50),4,R); g.cap(m,lerp(b,t,1.12),7,.9,4); g.ell(m+n*6.5,(6.5,8.8,L*.42),1.6,R,op='-'); g.cap(m+n*5.5,lerp(b,t,.95)+n*3.5,3.6,1.,1.6,op='-')
        sd=np.cross(ax,n)*np.sign(np.cross(ax,n)[2]*-1)
        for k,e,r in((.42,12.5,3.),(.70,9.,2.4)): g.ell(lerp(b,t,k)+sd*e,(12,r,r*.8),1.,R,op='-')
    for a,b,r in(((494,29,302),(508,41,350),1.5),((505,44,348),(516,50,364),1.2)):      # blade scar through the blind left eye
        c=spline(np.array([H(*a),lerp(H(*a),H(*b),.5)+A(6,0,0),H(*b)]),30); c=c[np.abs(805-c[:,2]-327)>10]; c=g.snap(c,.3); n=g.grad(c); near=lambda x,y:np.linalg.norm(x-y)<6; [g.cap(x-u*.3,y-v*.3,r*1.35,r*1.35,2.) for x,y,u,v in zip(c[:-1],c[1:],n[:-1],n[1:]) if near(x,y)]; c=c+n*r*1.1; [g.cap(x,y,r*.75,r*.75,1.,op='-') for x,y in zip(c[:-1],c[1:]) if near(x,y)]
    if fine:
        def f(P):      # fine creases only; the big forms stay smooth
            y=np.abs(P[:,1]-O.HC); w=noise(P,.03,41)*3.; x=P[:,0]; r=805-P[:,2]; lips=np.exp(-((r-362)/8)**2)*np.exp(-(y/26)**2)*(x>H(504,0,0)[0]); o=.42*np.sin(P[:,1]*.85+w*1.4)*lips
            chin=np.exp(-((r-405)/9)**2)*np.exp(-(y/24)**2); o=o+.8*noise(P,.30,55)*chin
            nose=np.exp(-(((x-H(486,0,0)[0])/12)**2+(y/20)**2+((r-338)/14)**2)); return o+(.50*wr(P,.075,11)+.34*wr(P,.17,14)+.10*noise(P,.8,9))*(1-.75*nose)
        g.band(f,6)
    return g
def head():
    p=face_sd(V*.36).mesh('head','head',SKIN,1,1,rough=.6); p.mir=None; tohead(p); r=G0-p.v[:,2]/K; x=X0-p.v[:,0]/K; p.dunkel=(1-sst(276,290,r))*(x<640); p.col=p.col*(1-.93*p.dunkel)[:,None]; return [p]
def face():
    P=[]
    for s in(1,-1):
        c=H(507.5,s*25,327.5); n=30; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3)@(rot('z',s*7)@rot('y',5)).T
        blind=s>0; eye=hexc('#a9a69c') if blind else hexc('#e07a14'); p=Part((c+D*8.4)*K,grid_f(n,2*n,False,True),hexc('#6f5a40'),rough=.12,bone='head',name='eye').orient(); q=aa.ravel(); p.col=np.where((q<.62)[:,None],eye*(1.25-.7*(q[:,None]/.62)),p.col)
        if not blind: p.col[q<.22]=.004; p.glow=np.where((q<.55)&(q>=.22),.5,0)
        else: p.col=np.where((q<.24)[:,None],hexc('#cfccc2'),p.col)
        p.col=np.where((q>.85)[:,None],hexc('#4a2014'),p.col); P.append(p)
        C=np.array([H(506,s*24,399),H(498,s*38,403),H(495,s*52,398.5),H(496,s*58.5,382),H(496,s*57.5,360),H(498,s*51.5,336)]); rad=lambda t:np.interp(t,[0,.2,.45,.7,.88,1],[9.,11.4,11.2,8.0,4.4,.6])
        p=tube(C*K,lambda t:K*rad(t)*(1+.025*np.sin(t*70)),n=130,m=36,col=HORN,rough=.5,bone='jaw',name='tusk'); nn=noise(p.v/K*[1,1,.3],.7); p.v=p.v+p.normals()*(nn*.45*K)[:,None]; p.col=p.col*(1+.22*nn)[:,None]*lerp(np.array([.5,.38,.27]),np.ones(3),np.clip(p.t*3,0,1)[:,None]); P.append(p)
        c2=spline(C,200); tt=np.linspace(84,128,14).astype(int); rr=rad(tt/199.)+1.6; rr[[0,1,-2,-1]]+=1.4; rr[[0,-1]]-=.6; P.append(tube(c2[tt]*K,lambda t,rr=rr:K*np.interp(t,np.linspace(0,1,14),rr),n=36,m=36,raw=False,col=STEEL,rough=.45,metal=.8,bone='jaw',name='band'))
        t0=c2[106]; ax=nrm(c2[110]-c2[102]); u=nrm(np.cross(ax,[0,0,1.])); v=np.cross(ax,u)
        for q in range(6): a=q/6*6.28+.4; P.append(ball(t0+(u*np.cos(a)+v*np.sin(a))*(rad(106/199)+1.9),2.1,'jaw',STEEL*1.4,'stud'))
        for dy,h,r in((29,31,7.8),(18.5,21,5.),(11.5,18,4.1),(6.2,15,3.2),(1.6,16,3.3)):
            if s>0 and dy==18.5: h=12      # one broken tooth
            z=6. if h>20 else 0; r0=388+dy*.05; b=H(484+dy*dy*.012-z,s*dy,r0); t_=H(480+dy*dy*.012-z*1.2,s*(dy+(1.5 if h>20 else 0)),r0-h); p=tube(np.array([b,lerp(b,t_,.5)+A(2.5 if h>20 else .8,s*(2 if h>20 else 0),0),t_])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**1.8,.01,1)),n=26,m=18,col=HORN*1.05,rough=.4,bone='jaw',name='tooth'); p.col=p.col*lerp(.45,1.,np.clip(p.t*2.2,0,1))[:,None]; P.append(p)
        for dy,h,r in((20,8,3.2),(13,7,3.),(7.5,7.5,3.),(2.6,7,2.9)): b=H(488+dy*.35,s*dy,359+dy*dy*.018); P.append(tube(np.array([b,b+A(0,0,-h*.5),b+A(0,0,-h)])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**2,.01,1)),n=14,m=12,col=HORN*.8,rough=.4,bone='head',name='tooth'))
    g=S3(H(530,-34,398),H(478,34,374),.8); g.ell(H(512,0,388),(24,20,6),2); g.cap(H(524,0,381),H(488,0,381),1.5,1.5,3,op='-'); P.append(g.mesh('zunge','jaw',hexc('#5a2622'),1,1,rough=.35)); [tohead(p) for p in P]; return P
def helm():
    """boar skull worn as a helmet: long snout over the brow, eye holes, two nose openings, flared cheekbones, hole for the chain"""
    v=V*.42; g=S3((160-0,-110,535),(272+18,110,676),v,m=8.); hd=face_sd(2.2,False); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=map_coordinates(hd.d,(((I-EG)/HSC+EW-hd.lo)/hd.vox).T,order=1,mode='constant',cval=40.).reshape(g.n)*HSC; ears=np.abs(g.ax[1])[None,:,None]; d=np.where(I[:,0].reshape(g.n)<qc(640,0,0)[0],40,d); del I
    g.limb([(qc(536,0,294),17,24),(qc(551,0,268),21,27),(qc(568,0,242),27,31),(qc(585,0,218),24,25),(qc(595,0,194),12,11)],12)
    g.cap(qc(592,0,212),qc(595,0,184),13,3.5,8)      # crest
    for s in(1,-1):
        g.limb([(qc(566,s*20,250),20,20),(qc(580,s*44,252),20,17),(qc(594,s*66,272),18,12),(qc(602,s*81,289),15,8),(qc(604,s*91,301),12,5.5)],12)      # cheekbone flaring out
        g.cap(qc(590,s*30,234),qc(616,s*50,240),22,20,12); g.cap(qc(605,s*62,262),qc(622,s*58,250),14,14,10)
        g.cap(qc(536,s*15,290),qc(541,s*22,303),9,7,5)
    g.d=smin(g.d,gaussian_filter(np.clip(d,-40,40),1.6/v)-F(8),F(9)); th=4.6
    ey=[]
    for s in(1,-1): ey.append((qc(566,s*38,241),s))
    g.d=np.maximum(g.d,-(g.d+F(2*th)))      # hollow
    def low(P):
        x,y,z=P.T; a=np.abs(y); r=G0-z; p=X0-x; e=np.interp(a,[0,3,6,14,20,24,29,33,40,52,62,72,84,92],[291,294,305,301,310,305,291,281,277,275,277,284,299,304]); e=e+2.2*noise(P,.12,3)+1.5*noise(P,.3,4)*(a<34); back=p-(np.interp(r,[195,215,235,262,280,300],[602,618,632,632,626,618])+5*noise(P,.07,5)+2.5*noise(P,.2,6))
        return np.maximum(r-e,back)
    g.cut(low)
    for c,s in ey:      # eye sockets with a raised rim, nose openings, chain holes
        n=nrm(A(.72,s*.62,.25)); g.cap(c-n*40-A(0,0,3),c+n*40-A(0,0,3),13.5,15.5,3,op='-'); g.cap(c-n*40+A(0,0,6),c+n*40+A(0,0,6),12,14.5,3,op='-')
        k=qc(612,s*52,240); m=nrm(A(.1,s*1.,.1)); g.cap(k-m*30,k+m*30,10.5,12,3,op='-')
        o=qc(545,s*10.5,274); m=nrm(A(.85,s*.12,.42)); u=nrm(A(-.42,s*.10,.86)); g.cap(o-u*9-m*34,o-u*9+m*34,9.,9.,2,op='-'); g.cap(o+u*2-m*34,o+u*2+m*34,8.4,8.4,2,op='-'); g.cap(o+u*13-m*34,o+u*13+m*34,5.6,5.6,3,op='-')
        for w,r in((0,0),): pass
    n=nrm(A(.80,0,.55)); 
    def f(P):
        x,y,z=P.T; r=G0-z; a=np.abs(y); W_=P+np.stack([noise(P,.05,q) for q in(1,2,3)],-1)*5; seam=np.exp(-((y+1.6*noise(P,.12,9))/1.5)**2)*(r<262)*(r>206); cr=0
        for f_,s_,w_ in((.035,11,.05),(.06,15,.06),(.09,21,.07)): cr=cr+np.exp(-(noise(W_,f_,s_)/w_)**2)*np.clip(noise(P,.03,s_+30)*2.2,0,1)
        rim=0
        for c,s in ey: d=np.linalg.norm((P-c)-((P-c)@nrm(A(.72,s*.62,.25)))[:,None]*nrm(A(.72,s*.62,.25)),axis=1); rim=rim+1.8*np.exp(-((d-19)/3.8)**2)*(y*s>8)
        grain=noise(P*np.array([.35,1.,.35]),.45,7)*.45+noise(P*np.array([.3,1.4,.3]),1.1,8)*.22; pit=-.9*np.clip(noise(P,.5,12)-.45,0,1)*2*np.clip(noise(P,.06,13)*2+.3,0,1)
        return 1.6*fbm(P,.05,3,2)-1.9*seam-1.3*cr+rim+grain+pit
    g.band(f,5); return [g.mesh('schaedel','head',BONE,1,60,rough=.72)]
# ---------------- cloth
KN=qc(606,0,432)
def base_(g,off=14.):
    I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3)
    for b,o in((torso_sd(3.5,False,40.),off),(arm_sd(True,3.5,False,40.)[0],off-1),(arm_sd(False,3.5,False,40.)[0],off-1)):
        bd=gaussian_filter(np.minimum(b.d,45),2.); g.d=smin(g.d,map_coordinates(bd,((I-b.lo)/b.vox).T,order=1,mode='constant',cval=45.).reshape(g.n).astype(F)-F(o),F(28))
def drape(g,c,r,k,R=None):
    c=A(*c); r=A(*r); x,y,z=g.off((slice(None),)*3,c); z=np.maximum(z,-F(6)); x=x+0*z; R_=np.asarray(np.eye(3) if R is None else R,F); x,y,z=[R_[0,i]*x+R_[1,i]*y+R_[2,i]*z for i in range(3)]
    a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2); g.d=smin(g.d,(a*(a-1)/np.maximum(b,1e-6)).astype(F),F(k))
def tears(P,zh,seed,n,hh_=(45,120),gap=.35,cx=10.,wd_=(5,11)):
    x,y,z=P.T; rg=np.random.default_rng(seed); an=np.arctan2(y,x-cx); wob=.05*noise(P,.03,97)+.025*noise(P,.08,98); e=np.full(len(P),-99.)
    for c0 in np.linspace(-3.05,3.05,n):
        if abs(c0)<gap: continue
        c0=c0+rg.normal(0,.05); hh=rg.uniform(*hh_); wd=rg.uniform(*wd_); u=(z-zh)/hh; d=(an-c0+wob+np.pi)%(2*np.pi)-np.pi; e=np.maximum(e,np.where(u<1.05,wd*(1-np.clip(u,-.3,1))**.8-np.abs(d)*150-.6,-9))
    return e
def zack(P,cx=10.,seed=0,amp=1.,ns=(15,47,150),deps=((60,165),(16,62),(5,20))):
    """pointed torn hem: how far it hangs below the hem line"""
    x,y,z=P.T; an=np.arctan2(y,x-cx)+.045*noise(P*[1,1,.6],.028,seed+1)+.02*noise(P,.08,seed+2); o=0
    for k,(n,(a,b)) in enumerate(zip(ns,deps)):
        u=an/(2*np.pi)*n; rg=np.random.default_rng(seed*7+k); of=rg.uniform(-.28,.28,n+4); dp=a+(b-a)*rg.random(n+4)**1.6; i=np.floor(u).astype(int); best=0
        for j in(-1,0,1): q=(i+j)%n; c=i+j+.5+of[q]; best=np.maximum(best,dp[q]*np.clip(1-np.abs(u-c)/(.56+.14*np.sin(q*5.)),0,1)**1.25)
        o=o+best
    return o*amp
weave=lambda P:.24*np.sin(P[:,2]*1.7+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*1.7)+.4*noise(P,.35,9)
def cape_sd(vox):
    """the shawl: crossed under the chin, over the shoulders, long torn point down the back"""
    g=S3((-190,-275,255),(230,275,700),vox,m=22); drape(g,qc(792,0,306),(136,146,128),1,rot('y',-12)); 
    for s in(1,-1): drape(g,qc(756,s*158,345),(82,66,92),66)
    g.cap(qc(705,0,285),qc(622,0,424),96,40,46); g.cap(qc(664,0,268),qc(650,0,300),70,70,40); base_(g)
    def folds(P):
        x,y,z=P.T; w=noise(P,.012,3)*.5+noise(P,.03,5)*.16; a1=np.arctan2(z-KN[2]+14,np.hypot(y*.85,KN[0]-x)); a2=np.arctan2(np.sign(y)*np.maximum(np.abs(y),1),(600-z)*.75+40-x*.25); t=sst(-20,55,x); r=lambda c:np.abs(np.sin(c*np.pi/2))**.62*2-1.25; am=.65+.6*noise(P,.02,77); c1=a1*9.5+w; c2=a2*8.2+w*1.3
        return am*4.1*(t*r(c1*1.25)+(1-t)*r(c2*1.2))+1.8*(t*r(c1*2.6+1.3+w)+(1-t)*r(c2*2.6+.7+w))*(.6+.8*noise(P,.03,79))+.9*wr(P,.045,21,.8)*1.5
    x,y,z=g.off((slice(None),)*3,(0,0,0)); g.d=g.d-(15*sst(370,455,G0-z)*sst(830,880,X0-x)).astype(F)      # the hem stands off the layer below
    g.band(folds,24); g.d=np.abs(g.d+F(1.7))-F(1.8)
    def mask(P):
        x,y,z=P.T; p=X0-x; ay=np.abs(y); hem=np.interp(p,[590,620,650,690,730,770,810,850,890,925],[430,426,414,386,366,364,384,414,446,462]); mid=1-sst(40,125,ay); hem=hem-(1-mid)*np.interp(p,[800,850,925],[0,25,60]); hem=hem+20*sst(200,235,ay); zh=G0-hem
        e=(zh-z-zack(P,10.,3,1.,(17,53,160),((45,120),(16,50),(5,18)))*np.interp(p,[600,680,800,880],[.25,.60,.85,1.15]))*.6+3*noise(P,.09,31); e=np.maximum(e,tears(P,zh,12,9,(20,60),.5,10.,(1.5,4))); e=np.maximum(e,tears(P,zh,112,14,(20,48),1.5,10.,(4,10))); r=G0-z; n=(np.interp(r,[150,180,215,250,300,360,410,440],[668,650,640,634,628,614,600,592])+6*noise(P,.03,8)-p)*.9; q=noise(P,.045,41)+.45*noise(P,.12,43); return np.maximum(np.maximum(e,n),(q-.93)*18-16*sst(40,130,z-zh))*.55
    g.cut(mask,8.); g.band(weave,3); return g
def cape2_sd(vox):
    """long lower cloth: falls from under the shawl down to the calves, open in front"""
    g=S3((-195,-215,55),(110,215,560),vox,m=22); b=torso_sd(3.5,False,40.); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); bd=gaussian_filter(np.minimum(b.d,45),2.); 
    x,y,z=g.off((slice(None),)*3,(0,0,0)); c=np.interp(g.ax[2],[100,200,350,520],[-52,-46,-40,-34]); rx=np.interp(g.ax[2],[100,200,350,520],[100,96,92,84]); ry=np.interp(g.ax[2],[100,200,350,520],[164,152,138,128]); X,Y=np.broadcast_arrays(x-c[None,None],y+0*x); a=np.sqrt((X/rx)**2+(Y/ry)**2); cyl=((a-1)*np.minimum(rx,ry)[None,None]*1.05).astype(F)
    g.d=smin(cyl,map_coordinates(bd,((I-b.lo)/b.vox).T,order=1,mode='constant',cval=45.).reshape(g.n).astype(F)-F(9),F(16)); del I
    def folds(P): x,y,z=P.T; a=np.arctan2(y,x+42); w=noise(P*[1,1,.35],.014,13)*.9+noise(P*[1,1,.4],.035,15)*.3; r=lambda c:np.abs(np.sin(c*np.pi/2))**.7*2-1.1; g_=sst(560,330,z); return (4.+3*g_)*(.6+.7*noise(P,.02,16))*r(a*5.6+w)+1.2*r(a*13+1.+3*w)*(.6+.8*noise(P,.03,17))+.9*wr(P,.045,22,.8)*1.7
    g.band(folds,22); g.d=np.abs(g.d+F(1.7))-F(1.8)
    def mask(P):
        x,y,z=P.T; p=X0-x; zh=G0-672-30*noise(P*[1,1,.1],.02,30); e=(zh-z-zack(P,-42.,5,.85,(23,71,190),((18,52),(12,34),(5,15))))*.6+3*noise(P,.09,61); e=np.maximum(e,tears(P,zh,19,8,(25,80),.7,-42,(1.5,4))); e=np.maximum(e,tears(P,zh,119,14,(18,45),.8,-42,(4,9))); f=(742-22*sst(250,130,z)-p)+ragged(P*[1,1,1],.03,63,15.); q=noise(P,.042,46)+.45*noise(P,.12,47); return np.maximum(np.maximum(e,f),(q-.95)*18-10*sst(90,220,z-zh))*.55
    g.cut(mask,8.); g.band(weave,3); return g
TIERS=((5.,(652,646,622,588),(19,61,170),((26,66),(14,42),(5,16)),760,31),(11.,(588,578,552,520),(16,55,160),((30,80),(16,46),(5,18)),778,41),(17.,(528,516,488,446),(15,51,150),((34,92),(16,50),(5,18)),796,51))      # how far out, hem rows from the middle to the side, teeth, front edge, seed
def tier_sd(vox,T=TIERS[0]):
    """torn layers on the back between shawl and long cloth: each hangs over the next like shingles and stands off a little at the hem"""
    out,hem,ns,deps,front,sd=T; g=S3((-220,-225,70),(90,225,530),vox,m=22); x,y,z=g.off((slice(None),)*3,(0,0,0)); zz=[100,200,350,440,500,530]; c=np.interp(g.ax[2],zz,[-52,-46,-42,-40,-38,-36]); lift=out*np.interp(G0-g.ax[2],[340,420,hem[0]],[.55,.75,1.12]); rx=np.interp(g.ax[2],zz,[100,97,94,90,76,58])+lift; ry=np.interp(g.ax[2],zz,[164,152,140,134,106,86])+lift; X,Y=np.broadcast_arrays(x-c[None,None],y+0*x); g.d=((np.sqrt((X/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)[None,None]*1.05).astype(F)
    def folds(P): x,y,z=P.T; a=np.arctan2(y,x+46); w=noise(P*[1,1,.35],.014,sd+2)*.9+noise(P*[1,1,.4],.035,sd+4)*.3; r=lambda c:np.abs(np.sin(c*np.pi/2))**.7*2-1.1; return 4.2*(.6+.7*noise(P,.02,sd+5))*r(a*6.6+w)+1.4*r(a*14+1.+3*w)*(.6+.8*noise(P,.03,sd+6))+.9*wr(P,.045,sd+7,.8)*1.7
    g.band(folds,22); g.d=np.abs(g.d+F(1.7))-F(1.8)
    def mask(P):
        x,y,z=P.T; p=X0-x; ay=np.abs(y); zh=G0-(np.interp(ay,[0,60,130,170],hem)+22*noise(P*[1,1,.1],.022,sd)); e=(zh-z-zack(P,-46.,sd+8,1.,ns,deps))*.6+3*noise(P,.09,sd+9); e=np.maximum(e,tears(P,zh,sd+10,14,(16,48),.7,-46,(3,8))); f=np.maximum((front-p)+ragged(P,.03,sd+11,18.),(z-526)*.9); q=noise(P,.042,sd+12)+.45*noise(P,.12,sd+13); return np.maximum(np.maximum(e,f),(q-.95)*18-12*sst(70,170,z-zh))*.55
    g.cut(mask,8.); g.band(weave,3); return g
def apron_sd(vox):
    g=S3((60,-112,88),(235,112,345),vox); x,y,z=g.off((slice(None),)*3,(0,0,0)); b=torso_sd(3.,False); Y,Z=np.meshgrid(g.ax[1],g.ax[2],indexing='ij'); r=G0-Z; cx=X0-np.interp(r,[520,580,640,700,760],[640,640,655,676,690]); X=np.full(Y.shape,230.)
    for _ in range(90): X-=np.clip(b.at(np.stack([X,Y,Z],-1).reshape(-1,3)).reshape(X.shape)-6.,0,5); X=np.maximum(X,60.)
    X=np.where(r>600,np.maximum(cx-(np.abs(Y)/70)**2*14,np.where(np.abs(Y)<60,-99,X)),np.maximum(X,cx-30)); X=gaussian_filter(X,7/vox); q=np.stack([0*Y,Y,Z],-1).reshape(-1,3); N_=lambda *a:noise(q,*a).reshape(Y.shape)
    c=Y*np.interp(r,[520,600,740],[.05,.075,.10])+1.3*N_(.014,3)+.35*N_(.04,5); s=6*(np.abs(np.sin(c*np.pi/2))**.7*2-1)+2.2*(np.abs(np.sin(c*2.5*np.pi/2+1))*2-1)+2.*(np.abs(np.sin((r-.35*np.abs(Y))*.085+N_(.02,8)))*2-1); d=np.abs(x-(X+s)[None])*.62-2.
    w=np.interp(r,[530,600,630],[100,98,90]); ln=np.interp(np.abs(Y+6*N_(.02,8)),[0,30,60,90],[708,686,655,632]); q2=np.stack([0*Y+120.,Y,Z],-1).reshape(-1,3); e=np.maximum(np.abs(Y+4*N_(.02,8))-w,(r-ln-zack(q2,-120.,11,.62,(60,170,420),((25,85),(8,30),(3,12))).reshape(Y.shape))); rg=np.random.default_rng(8)
    for _ in range(5): y0=rg.uniform(-60,60); top=rg.uniform(620,690); wd=rg.uniform(1.8,5.); e=np.maximum(e,np.where(r>top,wd*np.clip((r-top)/60,0,1)**.7-np.abs(Y-y0-6*N_(.02,int(y0*7)%97))-.4,-9))
    m=np.maximum(np.maximum(e*.55,(r-748)*.7),(524-r)*.8); g.d=np.maximum(d,m[None]).astype(F); g.band(weave,3); return g
def cloth(): return [apron_sd(V*.8).mesh('loinF','skirtF',RED,1,250,rough=.92,team=1.)]
# ---------------- iron
def drip(g,p,ln,r,seed=0):
    rg=np.random.default_rng(seed); a=A(*p); b=a+A(rg.uniform(-2,2),rg.uniform(-2,2),-ln); g.cap(a,lerp(a,b,.35),r*1.5,r*.8,6); g.cap(lerp(a,b,.35),b,r*.8,r*.55,2); g.ell(b,(r*.95,r*.95,r*1.9),2.5)
def rimdrips(g,n,seed,ln,rd,ok):
    """drips from the lowest iron of random columns, only where ok(P) says it is the outer rim"""
    rg=np.random.default_rng(seed); I=np.argwhere((g.d<-1.).any(2)); I=I[rg.permutation(len(I))]; k=[]
    for i,j in I:
        c=np.flatnonzero(g.d[i,j]<-1.)[0]; p=g.lo+np.array([i,j,c])*g.vox
        if ok(p) and all(np.linalg.norm((p-q)[:2])>9 for q in k): k.append(p)
        if len(k)>=n: break
    for m,p in enumerate(k): drip(g,p+A(0,0,3),rg.uniform(*ln)*(1 if m%3 else 1.35),rg.uniform(*rd),seed+m)
    print('drips',len(k))
def slag(P,a,s): return dent(P,a,s)+a*.8*np.maximum(noise(P,.10,s+20),0)
def facet(P,f,s,a):      # broken faces: cells with flat, tilted planes
    q=P*f+np.stack([noise(P,f*.7,s+i) for i in range(3)],-1)*.5; i=np.floor(q); h=np.sin(i@np.array([12.9898,78.233,37.719])+s)*43758.5453; h=h-np.floor(h); t=q-i-.5; k=np.sin(i@np.array([39.3,11.1,83.2])+s)*6.28; return a*((h-.5)*1.2+.9*(t[:,0]*np.cos(k)+t[:,2]*np.sin(k)))
def knap(g,n,seed,Rs,ds):
    """shallow scallops with crisp ridges, like broken slag; a ball is skipped if it would cut deeper than meant anywhere"""
    rg=np.random.default_rng(seed); d0=g.d.copy(); i=np.stack(np.nonzero(np.abs(d0)<g.vox*.8),1); i=i[rg.integers(0,len(i),n*6)]; P=g.lo+i*g.vox; N=g.grad(P,5.); S=nrm(rg.normal(size=(300,3)))*rg.random((300,1))**.4; k=0
    for p,m in zip(P,N):
        if k>=n: break
        if not np.isfinite(m).all() or m[2]<-.6: continue
        R=rg.uniform(*Rs); d=rg.uniform(*ds); m=nrm(m+rg.normal(0,.12,3)); c=p+m*(R-d); q=c+S*R
        if map_coordinates(d0,((q-g.lo)/g.vox).T,order=1,mode='constant',cval=9.).min()<-d*1.5: continue
        g.ell(c,(R,R,R),.6,op='-'); k+=1
    return k
def anvilL():
    """half a broken anvil: smooth waist, pale broken horn pointing back and up, underside melted into drips"""
    v=V*.7; o=q3(722,432,266); g=S3(o-A(140,112,185),o+A(140,150,110),v)
    top=nrm(A(.02,.46,.89)); fw=nrm(A(-.91,.02,.42)); o=o+A(0,8,4); fw=nrm(fw-top*(fw@top)); lat=np.cross(top,fw); lat=lat*np.sign(lat[1]); R=np.stack([fw,lat,top],1)
    at=lambda f,l,u:o+fw*f+lat*l+top*u
    g.bx(at(-36,0,20),(68,62,22),2,R@rot('z',7),5); g.bx(at(-40,20,-22),(50,46,40),16,R@rot('y',10),9); g.bx(at(-12,56,-54),(74,48,21),20,R@rot('z',-6),6); g.bx(at(-20,46,-26),(56,34,40),22,R,9); g.cap(at(10,0,14),at(112,2,34),44,26,16); g.cap(at(60,0,14),at(118,2,36),30,25,6)
    g.cap(at(62,78,-10),at(58,125,-14),30,38,10,op='-'); g.cap(at(-62,92,-4),at(-62,128,-4),24,32,12,op='-'); g.cap(at(34,-50,-14),at(28,-80,-20),30,30,10,op='-'); g.cap(at(92,60,-80),at(84,54,14),44,31,5,op='-'); g.cap(at(-122,62,-80),at(-116,54,12),38,25,5,op='-')      # waist
    for c,r in((at(-108,46,40),20),(at(-112,-30,2),18),(at(-20,74,44),12),(at(40,52,46),11),(at(-106,4,50),12)): g.ell(c,(r*1.4,r,r),2.5,R,op='-')
    def rand(P): q=P-o; f,l,u=q@fw,q@lat,q@top; e=np.maximum(np.abs(f+36)-68,np.abs(l)-63)+11*noise(P,.045,35)+7*noise(P,.12,36); return np.where((u>-2)&~((f>10)&(np.abs(l)<34)),e*.8,-9)
    g.cut(rand,3.); g.cut(lambda P:((P-at(118,2,36))@nrm(fw*1.+top*.15)+4*noise(P,.09,3)+2.5*noise(P,.22,4)))
    g.band(lambda P:slag(P,.45,2)-2.6*np.exp(-(noise(P,.022,33)/.035)**2)*np.clip(noise(P,.02,34)*3+.4,0,1),9); print('chips',knap(g,34,3,(60,150),(1.2,2.6))); rimdrips(g,26,7,(22,66),(3.6,6.6),lambda p:(p-o)@lat>52 or ((p-o)@lat>30 and (p-o)@fw>34) or ((p-o)@lat>30 and (p-o)@fw<-88))
    g.band(lambda P:dent(P,.35,5),4); p=g.mesh('anvil','armL',IRON,1,80,rough=.72,metal=.6)
    e=((p.v/K-at(118,2,36))@fw); m=sst(-15,-9,e); p.col=lerp(p.col,hexc('#8d8478'),m[:,None]); p.bruch=m; return [p]
def shardR():
    v=V*.65; o=q3(742,76,276); g=S3(o-A(85,72,135),o+A(85,72,85),v); n=nrm(A(.05,-.55,.83)); fw=A(1,0,0.); fw=nrm(fw-n*(fw@n)); lat=np.cross(n,fw); lat=lat*np.sign(-lat[1]); R=np.stack([fw,lat,n],1); at=lambda f,l,u:o+fw*f+lat*l+n*u      # l runs down over the shoulder
    g.bx(at(0,0,0),(52,58,17),2,R,5); g.bx(at(-8,-34,8),(36,20,19),8,R,5); g.cap(at(6,-46,8),at(12,-60,34),15,4,8); g.cap(at(-34,14,6),at(-54,28,16),12,5,8); g.cap(at(30,38,2),at(44,56,-2),14,9,8)
    for c,r in((at(50,-14,8),17),(at(-52,-14,0),15),(at(-46,48,4),16),(at(62,24,16),12)): g.ell(c,(r*1.1,r,r*1.3),2.5,R,op='-')
    g.cut(lambda P:(np.maximum(np.abs((P-o)@fw)-46,np.abs((P-o)@lat)-52)+14*noise(P,.05,45)+8*noise(P,.13,46))*.8,3.); g.cap(at(-14,-26,30),at(-14,-26,-30),7,7,2,op='-'); g.band(lambda P:slag(P,.45,12)-2.2*np.exp(-(noise(P,.03,43)/.04)**2)*np.clip(noise(P,.03,44)*3+.4,0,1),9); print('chips',knap(g,30,4,(40,90),(1.,2.2))); rimdrips(g,20,17,(18,58),(3.2,5.6),lambda p:(p-o)@lat>28 or abs((p-o)@fw)>44)
    g.band(lambda P:dent(P,.3,6),4); return [g.mesh('anvil','armR',IRON,1,80,rough=.72,metal=.6)]
def star2(U,Vv,c,r,rot_=0.):
    x,y=U-c[0],Vv-c[1]; a=np.arctan2(x,y)+rot_; k=2*np.pi/5; a=np.abs((a+k/2)%k-k/2); d=np.hypot(x,y); px_,py=d*np.cos(a),d*np.sin(a); ri=r*.42; e=A(ri*np.cos(k/2)-r,ri*np.sin(k/2)); n=nrm(A(e[1],-e[0])); return (px_-r)*n[0]+py*n[1]
HC_=qc(592,4,563); HR=95.
STARS=[(a*1.07,b*1.07,c*1.05) for a,b,c in [(-26,54,7),(0,60,8.5),(13,53,5),(36,49,4.5),(-45,40,7.5),(-10,41,9),(27,40,6.5),(48,28,7.5),(-28,24,9),(15,24,9),(-55,11,9),(-8,3,9),(35,7,8),(-34,-5,9),(1,-10,5),(20,-13,10),(-55,-19,7),(-16,-24,9.5),(-40,-37,8),(4,-40,9),(36,-36,8.5),(-15,-52,7),(-30,-57,7),(23,-56,8),(1,-65,7),(54,-20,5)]]
def hatch():
    """round furnace door on chains over the belly: riveted rim, domed plate with star holes, glowing coals behind"""
    v=V*.55; g=S3(HC_-A(42,126,112),HC_+A(52,126,112),v,m=6); x,y,z=g.off((slice(None),)*3,HC_); r=np.sqrt(y*y+z*z); r3=np.broadcast_to(r,g.n); x3=np.broadcast_to(x,g.n)
    R_=165.; dome=np.abs(np.sqrt((x+R_-25)**2+r3**2)-R_)-3.6; dome=np.maximum(dome,r3-86)
    Y,Z=np.meshgrid(g.ax[1]-HC_[1],g.ax[2]-HC_[2],indexing='ij'); st=np.full(Y.shape,99.)
    for i,(a,b,q) in enumerate(STARS): st=np.minimum(st,star2(Y,Z,(a,b),q*1.05,.25*np.sin(i*7)))
    dome=np.maximum(dome,-st[None]*.9); a=np.abs(r3-90)-10.5; b=np.abs(x3-1)-18; rim=np.sqrt(np.maximum(a+4,0)**2+np.maximum(b+4,0)**2)+np.minimum(np.maximum(a+4,b+4),0)-4; a=np.abs(r3-89)-4; b=np.abs(x3+20)-20; back=np.maximum(a,b); pl=np.maximum(r3-90,np.abs(x3+31)-3.5)
    g.d=smin(smin(dome,rim,F(3)),np.minimum(back,pl),F(2)).astype(F)
    for s in(1,-1):
        g.bx(HC_+A(14,s*98,1),(9,30 if s>0 else 24,12),2,None,3.5); g.bx(HC_+A(-2,s*110,1),(12,9,14),3,None,3)
    for i,a_ in enumerate((.62,1.05,-.62+np.pi,-1.05+np.pi)): c=HC_+A(-10,np.cos(a_)*102,np.sin(a_)*102); g.cap(c-A(0,0,2),c+A(0,0,6),9,8,3); g.cap(c-A(20,0,-2),c+A(20,0,2),4.2,4.2,1.5,op='-')
    g.band(lambda P:slag(P,.62,22)+.5*np.exp(-(noise(P,.05,24)/.07)**2),5); P=[g.mesh('ofentuer','belly',IRON*1.1,1,60,rough=.66,metal=.6)]
    for i in range(14): a_=(i+.5)/14*2*np.pi+np.pi/2; P.append(rivet(HC_+A(18.5,np.cos(a_)*90,np.sin(a_)*90),A(1,0,0),6.6,'belly'))
    for s,u in((1,(80,96,113)),(-1,(84,108))): P+=[rivet(HC_+A(22.5,s*q,1),A(1,0,0),5.2 if s<0 or q!=96 else 3.4,'belly') for q in u]
    c=S3(HC_-A(30,76,76),HC_+A(22,76,76),v*1.3); x,y,z=c.off((slice(None),)*3,HC_); r=np.sqrt(y*y+z*z); sag=np.interp(c.ax[2]-HC_[2],[-70,-10,30],[7,-10,-22])[None,None]; c.d=np.maximum(np.broadcast_to(x,c.n)-sag,np.maximum(np.broadcast_to(r,c.n)-72,-28-np.broadcast_to(x,c.n))).astype(F); c.band(lambda P:5*noise(P,.085,3)+3.5*np.abs(noise(P,.17,4))+1.*noise(P,.5,5),12); p=c.mesh('glut','belly',(.02,.012,.01),1,60,rough=.95); q=p.v/K-HC_; h=np.clip(1-(q[:,2]+66)/72,0,1)**1.2*np.clip(.5+1.4*noise(p.v/K,.10,8),0,1); p.glow=h*3.; p.col=lerp(np.array([.02,.012,.01]),np.array([1.,.20,.02]),np.clip(h*1.5,0,1)[:,None]); P.append(p)
    c=S3(HC_-A(16,84,84),HC_+A(26,84,84),v*1.3); x,y,z=c.off((slice(None),)*3,HC_); r3=np.broadcast_to(np.sqrt(y*y+z*z),c.n); c.d=np.maximum(np.abs(np.sqrt((x+R_-15)**2+r3**2)-R_)-1.6,r3-81).astype(F); c.band(lambda P:1.6*noise(P,.12,3)+.8*noise(P,.4,5),5); p=c.mesh('glut','belly',(.02,.012,.01),1,60,rough=.95); q=p.v/K-HC_; n=noise(p.v/K,.07,8)+.5*noise(p.v/K,.2,9); h=np.clip(np.interp(q[:,2],[-80,-45,0,45,80],[1.,.95,.62,.34,.22])*(1+.45*n),.10,1.15); p.glow=h*3.; p.col=np.stack([np.interp(h,[0,.3,.7,1.1],[.25,.75,1.,1.]),np.interp(h,[0,.3,.7,1.1],[.02,.075,.22,.46]),np.interp(h,[0,.3,.7,1.1],[.004,.006,.02,.09])],1); P.append(p); return P
LK=dict(l=17.,w=10.,r=4.7)
def chains():
    P=[]; b=torso_sd(3.,False)
    for i,(y0,z0,pts) in enumerate(((66,62,[(612,76,486),(640,88,440),(668,96,400)]),(44,80,[(600,46,468),(626,40,436),(640,24,416)]),(-58,68,[(612,-72,486),(640,-88,440),(668,-98,400)]),(-44,80,[(600,-46,468),(626,-40,436),(640,-24,416)]))):
        Q=np.array([HC_+A(-10,y0*1.15,z0*1.15+4)]+[qc(*q) for q in pts]); d=b.at(Q); Q[1:]=np.where((d[1:]<9)[:,None],b.snap(Q[1:],9),Q[1:]); P.append(chain(Q,'chest',23,i+1,**LK))
    Q=np.array([HC_+A(-8,-50,102),qc(606,-26,452),qc(608,0,447),qc(606,26,452),HC_+A(-8,50,102)]); P.append(chain(Q,'chest',23,9,**LK))
    for s in(1,-1):      # from the hinges around the belly to the back
        for k,(r0,r1) in enumerate(((556,532),(596,592))):
            Q=[HC_+A(-6,s*(119 if k==0 else 92),0 if k==0 else -28)]
            for t in np.linspace(.22,1,12):
                a=s*(np.radians(48)+t*np.radians(85)); z=G0-lerp(r0,r1,t)-8*np.sin(np.pi*t); c=A(20,0,z); D=A(np.cos(a),np.sin(a),0); r=200.
                for _ in range(70): r-=np.clip(float(b.at((c+D*r)[None])[0])-9,-6,8)*.75
                Q.append(c+D*r)
            P.append(chain(np.array(Q),'belly',23,20+k*2+(s>0),**LK))
    C=np.concatenate([p.v/K for p in pickle.load(open(f'{D_}/cape.pkl','rb'))]); T=cKDTree(C[::2]); C2=C[::2]
    def lay(pts,n=60,out=9.):      # pulled down onto the shawl
        c=spline(np.array(pts,float),n); o=qc(780,0,380)
        for _ in range(3):
            d,i=T.query(c,24); N=nrm(c-o); h=((C2[i]-c[:,None])*N[:,None]).sum(-1).max(1); m=np.r_[np.zeros(5),np.ones(n-5)]; out=out+np.interp(np.abs(c[:,1]),[0,45],[16,0])*(c[:,0]<-60); h=gaussian_filter(h+out,2.); c=c+N*(h*m*(d[:,0]<60))[:,None]
        return c
    for s in(1,-1):
        P.append(chain(lay([qc(612,s*58,238),qc(622,s*70,226),qc(650,s*86,200),qc(690,s*97,182),qc(735,s*102,176),qc(785,s*100,180),qc(830,s*88,198),qc(870,s*68,226),qc(908,s*38,258),qc(932,s*2,280)]),'chest',23,30+s,**LK)); P[-1].oben=1
        P.append(chain(lay([qc(700,s*90,172),qc(712,s*112,186),qc(722,s*136,206)],20),'chest',23,40+s,**LK))
    return P
def bracers():
    P=[]
    for L in(True,False):
        s=1 if L else -1; b,_,w=arm_sd(L,2.4,False,30.); ps=arm_ps(L); a0,a1=qc(734,s*193,518),qc(690,s*198,655); ax=nrm(a1-a0); Ln=np.linalg.norm(a1-a0); lo=np.minimum(a0,a1)-A(88,82,72); hi=np.maximum(a0,a1)+A(88,82,40); g=S3(lo,hi,V*.7); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=gaussian_filter(map_coordinates(b.d,((I-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n),7/g.vox); t=((I-a0)@ax).reshape(g.n)
        n=(3.4*noise(I,.05,3+L)+2.*noise(I,.13,5+L)).reshape(g.n); f=lambda off,th,lo_,hi_,k=2.:np.maximum(np.maximum(np.abs(d-off)-th,(lo_-t+n)*.9),(t-hi_-n)*.9); g.d=f(9,4.,6,Ln-4).astype(F); g.d=smin(g.d,f(15,6.,2,36).astype(F),F(4)); g.d=smin(g.d,f(14,5.5,Ln-34,Ln+2).astype(F),F(4)); del I; rg=np.random.default_rng(3+L); near=lambda c,D,o:c+D*next((r for r in np.arange(30,110,1.) if float(b.at((c+D*r)[None])[0])>o),70.)
        u=nrm(np.cross(ax,A(0,1,0))); v_=np.cross(ax,u)
        for i in range(17):
            top=i<9; a=rg.uniform(0,2*np.pi); c=a0+ax*(33 if top else Ln-2); D=u*np.cos(a)+v_*np.sin(a); q=near(c,D,17 if top else 14); drip(g,q,rg.uniform(14,44) if top else rg.uniform(16,52),rg.uniform(3.4,5.6),i+60*L)
        g.band(lambda P:slag(P,.85,31+L),7); P.append(g.mesh('schiene','fore'+'RL'[L],IRON*1.05,1,60,rough=.7,metal=.6))
        for k,tt in((0,19.),(1,Ln-16)):
            for i in range(8): a=i/8*2*np.pi+.3*k; c=a0+ax*tt; D=u*np.cos(a)+v_*np.sin(a); q=near(c,D,20.5 if k==0 else 19.); P.append(rivet(q,D,6.4,'fore'+'RL'[L]))
    return P
# ---------------- cleaver, built on the sheet and then put into the hand
CL=[(1548,44),(1572,43),(1580,36),(1604,38),(1626,33),(1640,29),(1650,21),(1654,44),(1659,62),(1656,84),(1661,112),(1655,132),(1657,152),(1652,166),(1656,196),(1649,204),(1650,222),(1645,238),(1647,262),(1641,282),(1642,306),(1637,322),(1640,346),(1635,372),(1634,408),(1626,398),(1614,386),(1597,379),(1578,381),(1572,392),(1548,392)]
CST=[(1597,74,11),(1625,97,9),(1579,109,12.5),(1612,130,13),(1599,160,8),(1629,157,6),(1578,182,12),(1615,198,12.5),(1587,242,12.5),(1611,270,11.5),(1587,298,12.5),(1610,326,8)]
CSC=.78; CG=A(1552,-640,0)
def cleaver():
    v=V*.62; box=(1500,10,1672,420); im=Image.new('L',((box[2]-box[0])*3,(box[3]-box[1])*3),0); ImageDraw.Draw(im).polygon([((x-box[0])*3,(y-box[1])*3) for x,y in CL],fill=255); m=np.asarray(im)>127; S_=((distance_transform_edt(~m)-distance_transform_edt(m))/3).astype(F)
    g=S3((1505,-420,-34),(1668,-14,34),v); U,Y=np.meshgrid(g.ax[0],-g.ax[1],indexing='ij'); d2=map_coordinates(S_,[(Y-box[1])*3,(U-box[0])*3],order=1,mode='nearest'); q=np.stack([U,-Y,0*U],-1).reshape(-1,3); d2=d2+(1.4*noise(q,.10,3)+1.*noise(q,.26,4)).reshape(U.shape)*sst(1600,1640,U)
    for x,y,r in CST: d2=np.maximum(d2,-star2(U,-Y,(x,-y),r,.2*np.sin(x)))
    ed=np.interp(Y,[20,110,200,300,405],[1652,1658,1654,1643,1636]); T=np.interp(ed-U,[-4,2,12,26,34,100],[.5,1.2,4.5,7.5,8.6,10.5]); w=np.abs(g.ax[2])[None,None]; a=w-T[...,None]; b=np.broadcast_to(d2[...,None],a.shape); g.d=np.where((a>-3)&(b>-3),np.sqrt(np.maximum(a+3,0)**2+np.maximum(b+3,0)**2)-3,np.maximum(a,b)).astype(F)
    rg=np.random.default_rng(5)
    for y in np.linspace(40,395,16): x=np.interp(y,[20,110,200,300,405],[1652,1658,1654,1643,1636]); z=rg.choice([-1,1]); c=A(x-rg.uniform(4,15),-y-rg.uniform(-8,8),z*rg.uniform(7,11)); g.ell(c,(rg.uniform(7,12),rg.uniform(8,17),6.5),1.,op='-')      # knapped edge
    g.band(lambda P:slag(P,.8,9)*np.interp(P[:,0],[1625,1650],[1,.25])+facet(P,.06,5,1.3),6); B=g.mesh('axeblade','itemR',IRON,1,1,rough=.6,metal=.6); xx,yy=B.v[:,0]/K,-B.v[:,1]/K; e=np.interp(yy,[20,110,200,300,405],[1652,1658,1654,1643,1636])-xx; mm=1-sst(12,20,e+3*noise(B.v/K,.12,3)); B.col=lerp(B.col,hexc('#a8a498'),mm[:,None]); B.schneide=mm; out=[B]
    g=S3((1500,-412,-38),(1590,-8,38),v); g.bx((1536,-218,0),(17,186,17),2,None,5); g.bx((1546,-215,0),(9,172,22),3,None,3)
    for y0,h,x,w_ in((36,17,1526,27),(62,9,1532,22),(154,12,1535,26),(322,14,1536,28),(388,16,1546,29)): g.bx((x,-y0,0),(w_,h,26),3,None,4)
    g.ell((1524,-28,0),(24,19,22),6)
    g.band(lambda P:slag(P,.8,19),6); out.append(g.mesh('axehead','itemR',IRON*.95,1,1,rough=.7,metal=.6))
    for y in(80,154,228,322,388): out+=[rivet(A(1549,-y,z*(25.5 if y in(154,322,388) else 22.5)),A(0,0,z),6.6,'itemR') for z in(1,-1)]
    g=S3((1518,-860,-34),(1588,-395,34),v); g.cap((1552,-400,0),(1552,-780,0),18,17,2); g.band(lambda P:1.*np.sin(np.arctan2(P[:,0]-1552,P[:,2])*1+P[:,1]*.36+1.5*noise(P,.03,3))*sst(.3,.9,np.abs(np.sin(P[:,1]*.09+np.arctan2(P[:,0]-1552,P[:,2]))))+.8*noise(P*[1,.12,1],.3,5),7); out.append(g.mesh('haft','itemR',hexc('#33241a'),1,1,rough=.8))
    g=S3((1515,-862,-40),(1592,-400,40),v)
    for y,h,r in((416,11,23.5),(668,7,20.5),(770,8,21.5)): g.cap((1552,-y+h-3,0),(1552,-y-h+3,0),r,r,2)
    g.cap((1552,-782,0),(1552,-806,0),20,24,5); g.cap((1552,-812,0),(1552,-840,0),29,27,6); g.d=np.where(np.broadcast_to(np.abs(g.ax[1]+0)[None,:,None],g.n)>852,np.maximum(g.d,0.5),g.d); g.band(lambda P:slag(P,.8,29),6); out.append(g.mesh('knauf','itemR',IRON,1,60,rough=.7,metal=.6))
    th=lambda n:np.linspace(0,2*np.pi*n,int(90*n))
    for k,(y0,y1,n) in enumerate(((452,484,2.4),(512,572,4.2),(584,628,3.3),(684,742,4.2))): a=th(n); out.append(twist(np.stack([1552+20.8*np.cos(a),-np.interp(a,[0,a[-1]],[y0,y1])+7*np.sin(a*1.03+k),20.8*np.sin(a)],-1),[4.5]+[7.2]*6+[4.],'itemR','wrap',.03,int(150*n),16,.32))
    for i,(x,y,l) in enumerate(((1571,620,40),(1574,606,58),(1536,738,52))): out.append(twist([(x-2,-y+8,8),(x+3,-y-8,10),(x+3,-y-l*.6,8),(x+1,-y-l,7)],[5,6,4.2,.6],'itemR','wrap',.04,80,14,.35))
    return out
def gripR(): w=arm_ps(False)[-1][0]; return w+A(6,19,-91)*HS
def gripL(): w=arm_ps(True)[-1][0]; return w+A(6,-19,-91)*HS
def put_cleaver(P):
    """head forwards, edge down"""
    R=np.stack([A(0,0,-1.),A(1.,0,0),A(0,-1.,0)],1)
    for p in P: p.v=((p.v/K-CG)*CSC@R.T+gripR())*K; (np.linalg.det(R)<0) and setattr(p,'f',p.f[:,::-1])
    return P
# ---------------- mane
CR=np.array([(602,222,24),(612,206,38),(632,190,52),(660,178,64),(695,170,71),(732,168,72),(770,172,66),(808,184,56),(846,206,45),(880,238,34),(906,278,25),(924,326,17),(934,376,11),(938,424,7)],float)
def lock(C,r,n,seg,bone,rg,name='mane'):
    pass
def hair():
    """mane in locks: every lock is a bundle of fine strands that meet at a curved, slightly twisted guide; plus loose flyaways"""
    rg=np.random.default_rng(6); P=[]; n_=len(CR)-1; C=pickle.load(open(f'{D_}/cape.pkl','rb'))[0].v/K; T_=cKDTree(C[::2]); C=C[::2]; at=lambda j,k:np.interp(np.clip(j,0,n_),np.arange(n_+1),CR[:,k]); q_=float(os.environ.get('HAAR','1'))
    def root(i,j):
        c=np.stack([at(i,k) for k in range(3)],-1); T=nrm(np.stack([-(at(i+.4,0)-at(i-.4,0)),0*i,-(at(i+.4,1)-at(i-.4,1))],-1)); N=np.stack([T[:,2],0*i,-T[:,0]],-1); N=np.where(N[:,2:]*1.-N[:,:1]*.8<0,-N,N); R=np.stack([X0-c[:,0],j*c[:,2],G0-c[:,1]-j**2*c[:,2]*.40],-1)-N*4
        for q in range(len(i)):
            k=T_.query_ball_point(R[q],40)
            if len(k):
                v=C[k]-R[q]; h=v@N[q]; ok=np.linalg.norm(v-h[:,None]*N[q],axis=1)<8
                if ok.any(): R[q]+=N[q]*np.clip(h[ok].max()-3,-30,40)
        return R,T,N
    LN=lambda i:np.interp(i,[0,1,3,5,7,9,11,13],[44,76,120,122,94,62,42,28]); seg=8; t=np.linspace(0,1,seg+1)[None,:,None]
    for lay_,(nl,ns,l0,r0,sp) in enumerate(((int(480*q_),9,.98,2.3,9.),(int(560*q_),8,.62,2.7,10.),(int(600*q_),1,1.12,1.25,0.))):
        i=np.sort(rg.beta(1.,1.25,nl))*n_; j=np.clip(rg.normal(0,.58,nl),-1.15,1.15); R,T,N=root(i,j); L=LN(i)*l0*rg.uniform(.62,1.22,nl)
        tw=(1.,1.7,1.)[lay_]; D=nrm(N*np.interp(i,[0,4,8,11,13],[.92,.78,.42,.10,.0])[:,None]+tw*T*np.interp(i,[0,3,6,9,13],[.62,.80,.95,1.05,1.2])[:,None]+np.stack([rg.normal(0,.15,nl),j*.36+rg.normal(0,.13,nl),rg.normal(0,.13,nl)],-1)); S_=nrm(np.cross(D,T+rg.normal(0,.5,(nl,3)))); B=T*rg.uniform(.35,.80,nl)[:,None]+A(0,0,-.30)*rg.uniform(.3,1.5,nl)[:,None]; am=rg.normal(0,.10,nl)[:,None,None]; ph=rg.uniform(0,6.28,nl)[:,None,None]
        G_=R[:,None]+D[:,None]*L[:,None,None]*t+B[:,None]*L[:,None,None]*t**2.2+S_[:,None]*L[:,None,None]*am*np.sin(t*4.2+ph)*t      # guides
        k=np.repeat(np.arange(nl),ns); n=len(k); of=rg.normal(size=(n,3)); of=of-(of*D[k]).sum(1)[:,None]*D[k]; of=of*sp*.62; cut_=rg.uniform(.62,1.08,n)[:,None,None]; tt=t*cut_; idx=np.clip(tt[...,0]*seg,0,seg); f0=np.minimum(idx.astype(int),seg-1); fr=(idx-f0)[...,None]; ex=np.maximum(tt-1,0); gk=G_[k]; W_=np.take_along_axis(gk,f0[...,None]+0*gk[:,:1,:].astype(int)*0,1)*(1-fr)+np.take_along_axis(gk,(f0+1)[...,None]+0*gk[:,:1,:].astype(int)*0,1)*fr
        W_=W_+of[:,None]*(1-.86*np.clip(tt,0,1)**.8)+ (rg.normal(0,.035,(n,3))[:,None]*L[k][:,None,None]*tt**1.6)
        for h_,b in((i[k]<1.6,'head'),(i[k]>=1.6,'chest')): P.append(rope(W_[h_],r0*rg.uniform(.7,1.3,h_.sum()),b,'mane',rg))
    # heavy tapered locks with combed grooves fill the mane from the root, so it reads as one mass of hair from the battle camera
    nl=int(330*q_); i=np.sort(rg.beta(1.,1.2,nl))*n_; j=np.clip(rg.normal(0,.55,nl),-1.1,1.1); R,T,N=root(i,j); L=LN(i)*.92*rg.uniform(.7,1.15,nl); D=nrm(N*np.interp(i,[0,4,8,11,13],[.92,.78,.42,.10,.0])[:,None]+T*np.interp(i,[0,3,6,9,13],[.62,.80,.95,1.05,1.2])[:,None]+np.stack([rg.normal(0,.10,nl),j*.36+rg.normal(0,.10,nl),rg.normal(0,.10,nl)],-1)); B=T*rg.uniform(.35,.80,nl)[:,None]+A(0,0,-.30)*rg.uniform(.3,1.5,nl)[:,None]; t2=np.linspace(0,1,15)[None,:,None]
    C2_=R[:,None]-N[:,None]*4+D[:,None]*L[:,None,None]*t2+B[:,None]*L[:,None,None]*t2**2.2
    for h_,b in((i<1.6,'head'),(i>=1.6,'chest')): P.append(straehne(C2_[h_],rg.uniform(6.5,11.5,h_.sum()),b,rg))
    return P
def straehne(C,r,bone,rg,sides=18):
    n,M=C.shape[:2]; T=nrm(np.gradient(C,axis=1)); q=rg.normal(size=(n,3)); X=nrm(np.cross(T,q[:,None]+0*T)); Y=np.cross(T,X); t=np.linspace(0,1,M); a=np.linspace(0,2*np.pi,sides,endpoint=False); ph=rg.uniform(0,6.28,(n,2)); gr=1+.20*np.cos(a[None]*5+ph[:,:1])+.12*np.cos(a[None]*8+ph[:,1:]); rr=r[:,None,None]*np.interp(t,[0,.12,.35,.65,.88,1],[.7,1.,1.,.72,.30,.02])[None,:,None]*gr[:,None]; tw=(rg.uniform(-1.2,1.2,n)[:,None]*t[None])[:,:,None]; aa=a[None,None]+tw
    W_=C[:,:,None]+X[:,:,None]*(np.cos(aa)*rr)[...,None]+Y[:,:,None]*(np.sin(aa)*rr*.6)[...,None]; f=grid_f(M,sides,False,True); f=(f[None]+np.arange(n)[:,None,None]*M*sides).reshape(-1,4); p=Part(W_.reshape(-1,3)*K,f,HAIR*1.15,rough=.74,bone=bone,name='mane'); tone=(rg.uniform(.7,1.25,n)[:,None,None]*np.interp(t,[0,.3,1],[.55,.9,1.7])[None,:,None]*np.clip(1+1.7*(gr[:,None]-1),.35,1.6)).reshape(-1); p.col=p.col*tone[:,None]
    v=p.v; ce=np.repeat(C.reshape(-1,3),sides,0)*K; vol=np.einsum('ij,ij->i',v[f[:,0]]-ce[f[:,0]],np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])).sum(); p.f=p.f if vol>0 else p.f[:,::-1]; return p
def rope(C,r,bone,name,rg,sides=3):
    n,N=C.shape[:2]; T=nrm(np.gradient(C,axis=1)); q=rg.normal(size=(n,3)); X=nrm(np.cross(T,q[:,None]+0*T)); Y=np.cross(T,X); t=np.linspace(0,1,N); rr=r[:,None]*np.interp(t,[0,.15,.45,.75,1],[.8,1.,.95,.62,.05]); a=np.linspace(0,2*np.pi,sides,endpoint=False)
    W_=C[:,:,None]+X[:,:,None]*(np.cos(a)[None,None,:,None]*rr[:,:,None,None])+Y[:,:,None]*(np.sin(a)[None,None,:,None]*rr[:,:,None,None]*.6); f=grid_f(N,sides,False,True); f=(f[None]+np.arange(n)[:,None,None]*N*sides).reshape(-1,4); tone=np.repeat(rg.uniform(.65,1.45,n),N*sides); tt=np.tile(np.repeat(t,sides),n); p=Part(W_.reshape(-1,3)*K,f,HAIR*1.15,rough=.72,bone=bone,name=name); p.col=p.col*(tone*(.5+.9*tt+1.6*tt**4))[:,None]
    v=p.v; ce=np.repeat(C.reshape(-1,3),sides,0)*K; vol=np.einsum('ij,ij->i',v[f[:,0]]-ce[f[:,0]],np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])).sum(); p.f=p.f if vol>0 else p.f[:,::-1]; return p
GROUPS=dict(cape=lambda:[cape_sd(V*.85).mesh('cape','chest',RED,1,500,rough=.92,team=1.)],cape2=lambda:[cape2_sd(V*.85).mesh('capelang','capeB',RED,1,500,rough=.92,team=1.)],tier0=lambda:[tier_sd(V*.85,TIERS[0]).mesh('capelang','capeB',RED,1,500,rough=.92,team=1.)],tier1=lambda:[tier_sd(V*.85,TIERS[1]).mesh('capelang','capeB',RED,1,500,rough=.92,team=1.)],tier2=lambda:[tier_sd(V*.85,TIERS[2]).mesh('capelang','capeB',RED,1,500,rough=.92,team=1.)],body=body,arms=arms,claws=claws,head=head,face=face,helm=helm,cloth=cloth,anvil=anvilL,shard=shardR,hatch=hatch,bracers=bracers,cleaver=lambda:put_cleaver(cleaver()),chains=chains,hair=hair)
def load(which=None): return sum((pickle.load(open(f'{D_}/{k}.pkl','rb')) for k in(which or GROUPS)),[])
if __name__=='__main__':
    import time; from multiprocessing import get_context; os.makedirs(D_,exist_ok=True)
    def run(k):
        t=time.time()
        try: P=GROUPS[k](); pickle.dump(P,open(f'{D_}/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
        except Exception: import traceback; print('FEHLER',k); traceback.print_exc()
    import __main__; __main__.run=run; todo=sys.argv[1:] or list(GROUPS); late=[k for k in todo if k in('hair','chains')]; first=[k for k in todo if k not in late]
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,first,1); 
    with get_context('fork').Pool(2) as pool: pool.map(run,late,1)
