"""Orc axe thrower after bilder/v3/orcs-axtwerfer-v4-modellblatt.png. Shares head, cloth, chain, claw and axe methods with orc.py; own lean body, own back outline (fan of six axes).
All measures are pixels of his own sheet. python werfer.py [part ...] builds and caches in werfer/"""
import sys,os,pickle,copy,numpy as np
import orc as O
from orc import *
from scipy.ndimage import gaussian_filter
V=float(os.environ.get('V','1.6')); C0=245.; X0=690.; G0=829.
q3=lambda px,f,r:A(X0-px,f-C0,G0-r)
qc=lambda px,y,r:A(X0-px,y,G0-r)
KN=q3(566,245,455)
def mu(g,a,b,r,k=4.,w=1.,op='+'):
    """a muscle: long egg from a to b"""
    a,b=A(*a),A(*b); d=nrm(b-a); n=nrm(np.cross(d,A(0,1,.01))); R=np.stack([d,np.cross(n,d),n],1); return g.ell((a+b)/2,(np.linalg.norm(b-a)*.56,r*w,r),k,R,op)
def vein(g,pts,r=1.7,k=2.2):
    c=spline(np.array(pts,float),26); c=g.snap(c,-.2,8); c=c+np.stack([noise(c,.05,q) for q in(3,4,5)],-1)*2.5; c=g.snap(c,-.2,4)
    for a,b in zip(c[:-1],c[1:]): g.cap(a,b,r,r,k)
TOES=((88,604),(110,610),(132,626),(153,646))      # distance from the middle, tip in side view: the inner toe is the longest
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-165-e,-178-e,-4),(195+e,178+e,590),vox,m=m)
    g.ell(qc(690,0,352),(92,84,66),1,rot('y',-26)); g.ell(qc(655,0,400),(62,72,66),24,rot('y',-20)); g.ell(qc(716,0,452),(50,46,56),22,rot('y',-24)); g.ell(qc(752,0,510),(48,46,44),18); g.ell(qc(775,0,548),(50,54,36),16)
    g.cap(qc(640,0,332),qc(560,0,352),60,48,22)
    for s in(1,-1):
        g.ell(qc(628,s*34,405),(28,38,26),6,rot('y',18)); g.cap(qc(640,s*18,318),qc(655,s*92,352),30,32,18); g.ell(qc(735,s*44,392),(34,30,62),10,rot('y',-24))      # flat breast, trapezius, back muscle
        mu(g,qc(700,s*62,380),qc(748,s*40,476),17,6)
        for k in range(6): g.cap(qc(640+17*k,s*24,418+15*k),qc(705+16*k,s*(68-6*k),398+17*k),6.,5,3.2)      # ribs
        for k in range(4): g.ell(qc(676+20*k,s*13,462+17*k),(10,12,10),4)      # belly muscles
        mu(g,qc(735,s*36,470),qc(778,s*26,540),12,5); g.ell(qc(804,s*36,556),(32,33,36),7)      # back cords, buttock
        # thin crouched leg: long thigh forward, shin far back, raised heel
        g.limb([(qc(778,s*42,554),40,29),(qc(730,s*68,574),35,28),(qc(680,s*92,594),28,24),(qc(648,s*100,612),24,22)],9)
        mu(g,qc(778,s*62,548),qc(658,s*114,600),17,3.5,.9); mu(g,qc(772,s*44,530),qc(652,s*100,594),18,3.5); mu(g,qc(752,s*36,560),qc(656,s*84,606),16,3.5,.9); mu(g,qc(790,s*56,584),qc(672,s*102,632),14,4)      # three front muscles and the back one
        g.ell(qc(630,s*101,607),(13,16,15),3); g.ell(qc(637,s*101,630),(12,14,8),3)
        for d in(1,-1): g.ell(qc(644,s*100+d*16,616),(13,8,12),4)
        g.limb([(qc(652,s*99,630),21,19),(qc(686,s*95,672),21,18),(qc(722,s*88,712),15,14),(qc(746,s*84,746),16,15)],8)
        mu(g,qc(668,s*108,636),qc(726,s*97,714),16,3.5,.85); mu(g,qc(668,s*82,638),qc(730,s*78,722),15,3.5,.85); mu(g,qc(642,s*99,640),qc(732,s*84,744),9,4); g.cap(qc(724,s*88,704),qc(762,s*84,750),7,7.5,4)      # calf heads, shin, heel cord
        for d in(1,-1): g.ell(qc(742,s*84+d*16,748),(8,5,8),3)
        g.ell(qc(758,s*84,758),(16,16,20),6); g.ell(qc(752,s*85,802),(19,17,24),7); g.cap(qc(738,s*85,768),qc(690,s*98,800),19,16,9,.8); g.cap(qc(750,s*86,800),qc(690,s*98,806),21,15,10,.9); g.cap(qc(746,s*90,806),qc(684,s*120,812),17,13,10,.9)
        for y,p in TOES:
            r0,r1,r2=qc(p+66,s*(y*.55+38),796),qc(p+34,s*(y*.92+9),803),qc(p+11,s*y,814); g.cap(qc(724,s*(y*.35+58),768),r0,6,8,6); g.cap(r0,r1,11.5,11,4); g.ell(r1+A(-2,0,3),(11.5,10.6,10.5),2); g.cap(r1,r2,9.4,9.2,1.6); g.ell(r2+A(1,0,1.5),(10.5,9.8,9.6),1.6)
        if fine:
            vein(g,[qc(740,s*88,548),qc(712,s*104,566),qc(690,s*112,574),qc(664,s*122,596)]); vein(g,[qc(712,s*104,566),qc(700,s*112,584),qc(682,s*120,600)],1.4); vein(g,[qc(690,s*112,650),qc(706,s*108,676),qc(712,s*104,700),qc(738,s*102,740)],1.5); vein(g,[qc(728,s*100,765),qc(705,s*118,780),qc(684,s*122,790)],1.4)
    if fine:
        def sp(P):      # backbone knuckles, creases at knee and ankle, skin
            x,y,z=P.T; t=(z*.75-x*.65); a=np.abs(y); K1=np.exp(-((np.hypot(x-qc(634,0,0)[0],z-qc(0,0,612)[2])-8)/16)**2)*(a>50); K2=np.exp(-((x-qc(742,0,0)[0])**2+(z-qc(0,0,752)[2])**2)/420)*(a>40)
            return skinfine(P,1.15)-2.8*np.exp(-(y/9)**2)*np.clip(np.sin(t*.30),-.2,1)*(x<-10)*(z>270)-.9*(np.abs(np.sin(np.hypot(x-qc(646,0,0)[0],z-qc(0,0,616)[2])*.52+noise(P,.05,4)))**.5-.5)*K1-.9*(np.abs(np.sin((z*.8+x*.6)*.42+noise(P,.05,5)))**.5-.5)*K2
        g.band(sp)
    g.cut(lambda P:2.0-P[:,2]); return g
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; pt=lambda px,o,r:qc(px,s*o,r)
    ps=[(pt(655,98,352),29,26),(pt(645,112,410),23,21),(pt(630,126,470),19,17),(pt(620,134,515),19,18),(pt(603,144,565),20,18),(pt(578,154,625),15,14),(pt(566,158,655),16,13)]
    P=np.array([q[0] for q in ps]); e=m-9; g=S3(P.min(0)-A(62+e,62+e,150),P.max(0)+A(62+e,62+e,55+e),vox,m=m); g.limb(ps,8)
    mu(g,pt(655,112,350),pt(642,126,420),19,4); mu(g,pt(632,104,392),pt(616,130,504),13.5,3.,.9); mu(g,pt(668,114,388),pt(642,136,508),14,3.,.9); mu(g,pt(664,98,392),pt(640,122,500),11,3.)      # shoulder, biceps, two heads behind
    g.ell(pt(638,137,520),(11,12,13),2.5); mu(g,pt(616,146,508),pt(584,160,606),12.5,3.,.9); mu(g,pt(626,136,528),pt(590,146,622),11,3.); mu(g,pt(606,130,520),pt(572,148,616),11.5,3.,.9)      # elbow, forearm cords
    g.ell(pt(578,166,644),(7,6,7),2.5)
    w=ps[-1][0]; g.ell(w+A(3,s*2,-26),(28,15,32),8); T=[]
    for dx,dz,ln in((-24,-44,0),(0,-50,7),(23,-44,0)):
        b0=w+A(dx*.7+2,s*3,-28); b1=w+A(dx+2,s*10,dz); b2=w+A(dx*1.2+4,s*13,dz-38-ln); b3=w+A(dx*1.25+6,-s*4,dz-64-ln); b4=w+A(dx*1.25+8,-s*25,dz-68-ln)
        g.cap(b0,b1,10,9.4,4); g.cap(w+A(dx*.3,s*12,-6),b1+A(0,s*5,0),3.4,3.8,3); g.ell(b1+A(0,s*3,2),(11.5,9.8,10.5),2.); g.cap(b1,b2,7.6,7.4,2); g.ell(b2+A(0,s*2,0),(10.4,9.4,9.8),1.8); g.cap(b2,b3,7.4,6.9,2); g.ell(b3,(8.8,8,8),2); g.cap(b3,b4,7.2,6.2,2); T.append((b3,b4))
    t0=w+A(20,-s*5,-16); t1=w+A(34,-s*27,-38); t2=w+A(31,-s*36,-66); g.cap(t0,t1,13,9.5,7); g.ell(t1,(11,10,10.5),2.5); g.cap(t1,t2,8.4,6.8,2); T.append((t1,t2))
    if fine:
        vein(g,[pt(622,122,430),pt(612,134,470),pt(606,146,510),pt(596,160,550),pt(584,166,600),pt(572,172,650)],1.7); vein(g,[pt(606,146,510),pt(592,146,540),pt(578,158,585)],1.5); vein(g,[pt(640,132,440),pt(628,144,480),pt(618,152,520),pt(604,160,560)],1.4); vein(g,[pt(572,172,650),pt(560,172,672),pt(552,170,690)],1.4)
        g.band(lambda P:skinfine(P,1.05)-.9*np.exp(-(noise(P*[1,1,.25],.05,60+s)/.07)**2)*(P[:,2]<400))
    return g,T,w
gripR=lambda:arm_sd(False,6.,False)[2]+A(5,13,-72)
gripL=lambda:arm_sd(True,6.,False)[2]+A(5,-13,-72)
def body(): return [torso_sd(V).mesh('body','chest',SKIN,1,1,rough=.62)]
def arms(): return [arm_sd(L,V*.7)[0].mesh('arm','arm'+'RL'[L],SKIN,1,1,rough=.62) for L in(True,False)]
def claw(bone,r,d,l,rad,bend):
    t=np.linspace(0,1,14)[:,None]; C=r+d*l*t+bend*l*.33*t**2; p=tube(C*K,lambda t:rad*K*np.sqrt(np.clip(1-t**2.2,.004,1)),n=40,m=18,raw=False,flat=.85,col=CLAW,rough=.45,bone=bone,name='claw'); p.col=p.col*(.7+.9*p.t**2)[:,None]; return p
def claws():
    P=[]
    for s in(1,-1):
        for y,p in TOES: P.append(claw('toes'+'LR'[s<0],qc(p+10,s*y,811),A(1,0,.06),25,7.4,A(0,0,-1.1)))
    for L in(True,False):
        for a,b in arm_sd(L,6.,False)[1]: d=nrm(b-a); P.append(claw('claw'+'RL'[L],b-d*2,d,29,6.4,A(-.1,-(1 if L else -1)*.35,.3 if d[2]>-.5 else -.2)))
    return P
def head_sd(vox,fine=True):
    """his own face: narrow, long upper lip, flat wide nose, deep eyes, raised ears"""
    g=S3(qc(640,-80,436),qc(446,80,290),vox,m=7); q=lambda s,px,y,r:qc(px,s*y,r)
    g.ell(qc(533,0,358),(48,40,46),1); g.cap(qc(560,0,350),qc(610,0,340),45,56,16); g.ell(qc(505,0,340),(25,33,20),9)
    for s in(1,-1):
        g.ell(q(s,489,20,341),(13,17,9.5),3.5,rot('x',s*20)); g.ell(q(s,499,34,340),(13,10,9),3.5,rot('x',s*-8)); g.ell(q(s,496,22,357),(10,12,6.5),4,op='-'); g.ell(q(s,507,34,369),(20,9,8),10,rot('z',s*22)); g.ell(q(s,534,38,384),(27,11,25),9)      # brows, eye pits, cheekbone, jaw muscle
        g.cap(q(s,493.5,12,351.5),q(s,500,31,353.5),4.2,3.8,3); g.cap(q(s,500,31,353.5),q(s,510,40,360),3.8,3,3); g.cap(q(s,493,14,362.5),q(s,500,31,363),3.4,3.2,3)      # lids
        g.cap(q(s,484,17,372),q(s,497,33,392),2.8,3.4,4); g.cap(q(s,489,21,366),q(s,500,33,377),2.,2.4,3)
    g.ell(qc(494,0,388),(25,30,20),8); g.ell(qc(481,0,372),(12,18,9.5),3.5); g.ell(qc(484,0,361),(9,9,12),5); g.ell(qc(480,0,388),(11,26,11),5)
    for s in(1,-1): g.ell(q(s,477,12,373),(9.5,8,8),2.); g.ell(q(s,468,9.5,375),(9,5.2,5.4),1.3,rot('x',s*34),op='-')
    g.cap(qc(467,0,379),qc(467,0,396),1.4,1.6,2,op='-')
    for s in(1,-1): g.cap(q(s,476,10,401),q(s,512,33,404),4.6,6,3,op='-')
    g.cap(qc(472,-12,401),qc(472,12,401),5.4,5.4,3,op='-')
    g.ell(qc(502,0,413),(36,33,10),5); g.cap(qc(472,-14,409),qc(472,14,409),7.,7.,4)
    for s in(1,-1):
        g.cap(q(s,472,14,409),q(s,504,33,409),7.,7.5,4)
        for k in range(3): g.cap(q(s,488+7*k,8+3*k,331-3*k),q(s,494+7*k,26,329-3*k),1.7,1.7,2.2)
        b=q(s,545,38,345); t=q(s,575,64,306); ax=nrm(t-b); n=nrm(A(.80,s*.40,.1)); n=nrm(n-ax*(n@ax)); R=np.stack([n,np.cross(ax,n),ax],1); L=np.linalg.norm(t-b); m=lerp(b,t,.36); g.ell(m,(6.5,15.5,L*.50),4,R); g.cap(m,lerp(b,t,1.08),10,.8,4); g.ell(m+n*6.2,(6.,11.,L*.43),1.8,R,op='-'); g.cap(m+n*6.4,lerp(b,t,.9)+n*3.6,4.6,1.1,1.8,op='-'); g.cap(b+n*3,b+n*5+ax*9,3,2.4,2)
    for s in(1,-1):      # neck: cords from behind the ear and from the jaw into the shoulders, heavy nape
        for a,b,ra,rb in(((548,36,352),(622,54,384),9,14),((552,30,372),(622,40,404),8,12),((546,14,394),(618,18,412),6,10),((556,30,318),(622,44,300),11,17)): g.cap(q(s,*a),q(s,*b),ra,rb,4.5)
        for a,b in(((566,44,346),(600,56,352)),((572,40,362),(604,50,374))): g.cap(q(s,*a),q(s,*b),2.2,3.,2.5)
    def fold(P):      # skin folds around the neck, deepest under the jaw
        p=X0-P[:,0]; w=sst(550,562,p); u=p+.30*np.abs(P[:,1])+.25*(G0-P[:,2]-350)+17*noise(P,.016,31); a=np.abs(np.sin(u*np.pi/19+1.1*noise(P,.045,32))); a2=np.clip(noise(P,.022,35)*1.6+.55,.1,1.3); return w*(2.4*(1-(1-np.clip(a,0,1))**3)*a2-1.4+1.6*noise(P,.05,36)+.8*noise(P,.12,33))
    g.band(fold,8)
    if fine: g.band(lambda P:.75*wr(P,.075,11)+.36*wr(P,.17,14),6)
    return g
def headparts():
    P=[head_sd(V*.5).mesh('head','head',SKIN,1,1,rough=.6)]; eye=hexc('#d08a1c')
    for s in(1,-1):
        c=qc(500,s*22,356.5); n=24; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3); p=Part((c+D*6.7)*K,grid_f(n,2*n,False,True),hexc('#8a7a44'),rough=.15,bone='head',name='eye').orient(); q=aa.ravel(); p.col=np.where((q<.55)[:,None],eye*(1.3-.8*(q[:,None]/.55)),p.col); p.col[q<.2]=.004; p.col=np.where((q>.8)[:,None],hexc('#3a1c14'),p.col); P.append(p)
        C=[qc(506,s*29,410),qc(492,s*36,410),qc(480,s*39,404),qc(473,s*39,394),qc(472,s*36,378)]; p=tube(np.array(C)*K,lambda t:K*np.interp(t,[0,.2,.55,.8,1],[8.5,9.6,8,5.2,.7]),n=80,m=26,col=HORN,rough=.5,bone='jaw',name='tusk'); p.col=p.col*(1+.22*noise(p.v/K,.9))[:,None]; P.append(p); c2=spline(np.array(C),200)
        for a,b,r in((98,130,9.),(129,200,7.)): P.append(tube(c2[a:b][::4]*K,lambda t,a=a:K*np.interp(t,[0,.12,.88,1],([8.9,9.4,7.9,7.6] if a<120 else [7.6,7.1,3.2,.5])),n=24,m=26,raw=False,col=STEEL if a<120 else HORN*1.1,rough=.5,metal=.8 if a<120 else 0.,bone='jaw',name='band' if a<120 else 'tusk'))
        for q in range(4): a=q/4*6.28; P.append(ball(c2[112]+A(np.cos(a)*8.2,np.sin(a)*8.2,1),1.5,'jaw',STEEL,'stud'))
        for dy,h,r in((22,14,3.6),(14.5,9,2.7),(9,7,2.4),(3.2,8,2.5)): b=qc(473+dy*.55,s*dy,405); P.append(tube(np.array([b,b+A(1,0,h*.5),b+A(0,0,h)])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**1.8,.01,1)),n=16,m=12,col=HORN*1.1,rough=.4,bone='jaw',name='tooth'))
        for dy,h,r in((18,6,2.6),(11,5,2.4),(4,5,2.4)): b=qc(474+dy*.5,s*dy,398); P.append(tube(np.array([b,b+A(0,0,-h*.5),b+A(0,0,-h)])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**2,.01,1)),n=12,m=10,col=HORN,rough=.4,bone='head',name='tooth'))
    return P
def cape_sd(vox,layer=0):
    g=S3((-190,-175,275),(190,175,590),vox,m=20); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3)
    for b,off in((torso_sd(3.5,False,36.),13.),(arm_sd(True,3.5,False,36.)[0],12.),(arm_sd(False,3.5,False,36.)[0],12.)):
        bd=gaussian_filter(np.minimum(b.d,42),2.); g.d=smin(g.d,map_coordinates(bd,((I-b.lo)/b.vox).T,order=1,mode='constant',cval=42.).reshape(g.n).astype(F)-F(off),F(24))
    del I
    g.ell(qc(700,0,345),(112,104,72),20,rot('y',-26)); g.cap(qc(628,0,318),qc(588,0,432),62,30,34)
    def folds(P):
        x,y,z=P.T; w=noise(P,.014,3)*.5+noise(P,.035,5)*.16; a1=np.arctan2(z-KN[2]+12,np.hypot(y*.85,KN[0]-x)); a2=np.arctan2(np.sign(y)*np.maximum(np.abs(y),1),(520-z)*.75+36-x*.25); t=sst(-20,50,x); r=lambda c:np.abs(np.sin(c*np.pi/2))**.62*2-1.25; am=.65+.6*noise(P,.024,77); c1=a1*9+w; c2=a2*7+w*1.3
        return am*6.*(t*r(c1)+(1-t)*r(c2))+2.*(t*r(c1*2.6+1.3+w)+(1-t)*r(c2*2.6+.7+w))+.7*wr(P,.045,21,.8)
    g.band(folds,22); g.d=np.abs(g.d+F(2.-6.*layer))-F(2.1)
    def mask(P):
        x,y,z=P.T; p=X0-x; ay=np.abs(y); r=G0-z; hem=np.interp(p,[545,570,600,640,680,720,760,800,840],[455,448,420,388,372,392,432,470,492])+18*sst(105,140,ay)-layer*(48+28*noise(P,.014,91)); zh=G0-hem
        e=(zh-z)+ragged(P,.036,31+layer*8,1.)*np.interp(p,[575,640],[9,34+8*layer]); e=e if not layer else np.maximum(e,np.maximum(612-p+16*noise(P,.03,95),22-ay+9*noise(P,.04,96))); e=np.maximum(e,(zh-z)-26)
        if not layer:
            rg=np.random.default_rng(5); an=np.arctan2(y,x+5); wob=.05*noise(P,.03,97)
            for c0 in np.linspace(-2.9,2.9,17):
                if abs(c0)<.4: continue
                c0=c0+rg.normal(0,.06); hh=rg.uniform(35,90); wd=rg.uniform(4,9); u=(z-zh)/hh; d=(an-c0+wob+np.pi)%(2*np.pi)-np.pi; e=np.maximum(e,np.where(u<1.05,wd*(1-np.clip(u,-.3,1))**.8-np.abs(d)*115-.6,-9))
        n=(np.interp(r,[230,265,295,340,390,430,455],[640,622,594,573,563,558,552])+5*noise(P,.03,8)-p)*.9; q=noise(P,.05,41)+.45*noise(P,.13,43); return np.maximum(np.maximum(e,n),(q-.9)*18-16*sst(30,100,z-zh))*.55
    g.cut(mask,8.); g.band(lambda P:.2*np.sin(P[:,2]*2.0+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*2.0)+.35*noise(P,.35,9),3); return g
def panel_sd(vox,front):
    lo,hi=((-50,-85,8),(150,85,345)) if front else ((-170,-85,60),(-30,85,350)); g=S3(lo,hi,vox); x,y,z=g.off((slice(None),)*3,(0,0,0)); sg=1 if front else -1; b=torso_sd(3.,False); Y,Z=np.meshgrid(g.ax[1],g.ax[2],indexing='ij'); X=np.full(Y.shape,170.)
    for _ in range(90): X-=np.clip(b.at(np.stack([sg*X,Y,Z],-1).reshape(-1,3)).reshape(X.shape)-5.,0,5); X=np.maximum(X,-40.)
    r=G0-Z; cx=np.interp(r,[500,540,580,650,790],[0,2,6,-2,-4] if front else [122,140,146,140,130]); X=np.where(r>555,cx,np.maximum(X,cx-22)); X=sg*gaussian_filter(X,6/vox); q=np.stack([0*Y,Y,Z],-1).reshape(-1,3); N_=lambda *a:noise(q,*a).reshape(Y.shape)
    c=Y*np.interp(r,[500,560,640,800],[.7,.8,.8,.7])*.075+1.1*noise(q*[1,1,.45],.016,3 if front else 6).reshape(Y.shape)+.5*noise(q*[1,1,.35],.05,5).reshape(Y.shape); am=np.clip(.75+1.1*N_(.018,33),.15,1.6); s=5.2*am*(np.abs(np.sin(c*np.pi/2))**.7*2-1)*np.interp(r,[505,580],[.4,1.])+1.8*(np.abs(np.sin(c*2.7*np.pi/2+1+2*N_(.03,8)))*2-1)+2.5*N_(.05,18)
    d=np.abs(x-(X+sg*s)[None])*.62-1.8; w=np.interp(r,[505,525,550,590,650,700,750,795],[62,56,50,47,44,38,27,14]) if front else np.interp(r,[505,530,560,600,650,700,738],[62,56,50,46,40,30,14]); e=np.abs(Y+5*N_(.02,8))-w+ragged(q,.038,51 if front else 57,22).reshape(Y.shape)*np.interp(r,[520,610],[.05,1.]); rg=np.random.default_rng(8 if front else 9)
    for _ in range(10):      # strips: tears running up from below, hanging to different lengths
        y0=rg.uniform(-36,36); top=rg.uniform(560,700); wd=rg.uniform(1.8,5.); e=np.maximum(e,np.where(r>top,wd*np.clip((r-top)/70,0,1)**.7-np.abs(Y-y0-6*N_(.02,int(y0*7)%97))-.4,-9))
    len_=(790 if front else 740)-70*np.abs(fbm(q,.03,3,71 if front else 72,.6).reshape(Y.shape))-np.maximum(np.abs(Y)-6,0)*1.5; e=np.maximum(e,r-len_)
    h=np.where(r>585,(N_(.055,61)+.45*N_(.14,63)-.95)*15,-9); m=np.maximum(e,h)*.55; m=np.maximum(m,((514 if front else 510)-r)*.8); g.d=np.maximum(d,m[None]).astype(F); return g
def cloth():
    v=V*.75; P=[panel_sd(v,True).mesh('loinF','skirtF',RED,1,2500,rough=.92,team=1.),panel_sd(v,False).mesh('loinB','skirtB',RED,1,2500,rough=.92,team=1.)]; g=torso_sd(3.,False)
    def rg_(row,off): a=np.linspace(0,2*np.pi,140); z=G0-np.array([row(q) for q in a]); D=np.stack([np.cos(a),np.sin(a),0*a],-1); r=np.full(140,150.); B=np.c_[-68+0*a,0*a,z]; [r.__isub__(np.clip(g.at(B+D*r[:,None])-off,-6,9)*.75) for _ in range(60)]; return B+D*r[:,None]
    row=lambda a:np.interp(np.cos(a),[-1,0,1],[512,520,536]); R=rg_(row,5); P.append(twist(np.r_[R[:-1],R[:1]],6.5,'hips','sash',.04,600)); R=rg_(lambda a:row(a)+8+4*np.sin(2*a),8); P.append(chain(R,'hips',14.5,3,l=10.,w=5.8,r=2.7))
    return P+knot()
def knot():
    c=KN+A(4,0,0); P=[ball(c,15,'chest',RED,'knot',24,0,.9)]; P[-1].team[:]=1
    for k,(n,ro,rt,of,ph) in enumerate((((.15,.80,.60),15,6.2,(2,-5,0),0),((.15,.80,.60),16,5.8,(2,6,2),1),((.30,-.70,.65),16,6.2,(3,-4,-2),2),((.30,-.70,.65),16,5.8,(3,6,-5),3),((.25,.05,1.),18,6.6,(0,0,10),4),((.95,.1,.2),18,5.8,(2,0,0),5))):
        n=nrm(A(*n)); a=nrm(np.cross(n,A(1,.1,.2) if abs(n[0])<.9 else A(0,1,0))); b=np.cross(n,a); P.append(twist(np.array([c+A(*of)+(a*np.cos(q)+b*np.sin(q))*ro for q in np.linspace(0,2*np.pi,25)]),rt,'chest','knot',.012,220,36,.16))
    for i,(dy,ln,dx,wd) in enumerate(((-9,88,2,.8),(9,98,-1,.75),(0,66,6,.75))):
        t=S3(c+A(-30,-40,-ln-24),c+A(30,40,4),V*.75); x,y,z=t.off((slice(None),)*3,c); q=np.stack(np.broadcast_arrays(x*0,y,z),-1)[0]; u=-q[...,2]/ln; s=dx+3.6*np.sin(q[...,1]*.42+i+1.2*noise(q,.03,i))+2.*noise(q,.05,i+4); e=np.abs(q[...,1]-dy*np.clip(u*1.4,0,1)-3*noise(q,.03,i+7))-wd*np.interp(u,[0,.15,.5,.8,1.08],[8,14,18,15,4])+ragged(q,.05,70+i,11)*np.clip(u*1.6-.2,0,1); t.d=np.maximum(np.abs(x-s[None])*.7-1.8,np.maximum(e*.6,(-ln-14-z)*.7)).astype(F); P.append(t.mesh('tail','chest',RED,1,80,rough=.92,team=1.))
    return P
FAN=[((632,163,188),(610,166,95)),((680,205,214),(665,227,122)),((715,135,232),(711,118,146)),((750,119,264),(766,85,195)),((778,108,318),(803,68,250))]      # socket mouth, axe head: side px, front px, row
def beam(g,a,b,w=16.,t=10.5):
    d=nrm(b-a); n=nrm(A(-.55,-.75,.15)); n=nrm(n-d*(d@n)); R=np.stack([d,np.cross(n,d),n],1); g.bx((a+b)/2,(np.linalg.norm(b-a)/2+5,w,t),1.5,R,2.2); g.bx((a+b)/2+n*t,(np.linalg.norm(b-a)/2,w*.42,2.2),1.2,R,1.2)
def fan():
    """fork of two flat iron beams with five sockets, the axes fanned out, two chains across the back"""
    P=[]; one=[q3(*q) for q in((640,162,214),(700,146,238),(744,130,276),(772,132,326),(780,160,398))]; two=[q3(*q) for q in((682,206,226),(704,168,268),(752,136,318))]; m=np.array(one+two+[q3(*f[0]) for f in FAN]); g=S3(m.min(0)-34,m.max(0)+34,V*.7)
    for c in(one,two): [beam(g,a,b) for a,b in zip(c[:-1],c[1:])]
    dirs=[]; L=np.concatenate([np.linspace(a,b,20) for c in(one,two) for a,b in zip(c[:-1],c[1:])])
    for a,b in FAN:
        t,h=q3(*a),q3(*b); d=nrm(h-t); j=L[np.argmin(np.linalg.norm(L-(t-d*22),axis=1))]; dirs.append((t,d)); g.cap(j,t-d*8,12.5,11.,5); g.cap(t-d*20,t+d*6,10.5,18.,3); Q_=np.stack([nrm(np.cross(d,A(0,1,.1))),nrm(np.cross(d,np.cross(d,A(0,1,.1)))),d],1); g.bx(t-d*9,(14.5,14.5,3.6),1.2,Q_,2.); g.bx(t-d*9,(14.5,14.5,3.6),1.2,Q_@rot('z',45),2.); g.cap(t+d*4,t+d*30,9.5,13.,1.,op='-')
    g.band(lambda P:dent(P,.95,12)+.9*np.abs(noise(P,.055,5))-.4,6); P.append(g.mesh('faecher','chest',IRON,1,1,rough=.62,metal=.6)); n=nrm(A(-.55,-.75,.15)); P+=[rivet(c[i]+n*13.5,n,6.5,'chest') for c,k in((one,(0,1,2,3,4)),(two,(0,1))) for i in k]
    ax=axe_raw()
    for t,d in dirs:      # edge turned out and back
        S=.50; f_=A(-.60,-.78,0); f=nrm(f_-d*(f_@d)); w=np.cross(d,f); R=np.stack([d,w,-f],1)
        for p in ax: q=copy.copy(p); q.v=((p.v/K*S)@R.T+t+d*(118*S-30))*K; q.bone='chest'; q.f=p.f[:,::-1] if np.linalg.det(R)<0 else p.f; P.append(q)
    C_=np.concatenate([p.v/K for p in pickle.load(open('werfer/cape.pkl','rb'))]); C_=C_[::3]; n=60; u=np.linspace(0,1,n)
    for k,(y0,z0,y1,z1,sag) in enumerate(((92,540,-104,520,72),(100,520,-92,440,34))):      # hang across the back from his left shoulder to the rack, lying on the cloth
        y=lerp(y0,y1,u); z=lerp(z0,z1,u)-sag*np.sin(np.pi*u)**.8; x=np.array([np.min(C_[(np.abs(C_[:,1]-a)<9)&(np.abs(C_[:,2]-b)<9)][:,0],initial=60.) for a,b in zip(y,z)]); x=gaussian_filter(np.minimum(x,40),2.5)-5; P.append(chain(np.stack([x,y,z],-1),'chest',15,10+k,l=10.5,w=6.,r=2.9))
    return P
def axe_raw():
    """throwing axe: shaft along +X, edge down (-Z), broken off in drips; middle of the grip = 0"""
    import pickle as pk
    f=f'werfer/axe_raw_{V}.pkl'
    if os.path.exists(f): return pk.load(open(f,'rb'))
    v=V*.75; g=S3((20,-22,-128),(190,22,34),v); u,_,z=g.off((slice(None),)*3,(0,0,0)); U,Z=np.meshgrid(g.ax[0],-g.ax[2],indexing='ij')      # Z: distance towards the edge
    pl=np.array([(122,-6),(158,-4),(153,24),(158,60),(163,106),(142,113),(115,115),(80,114),(46,108),(62,88),(80,62),(98,34),(110,14)],float); q=np.stack([U,Z],-1); d=np.full(U.shape,1e9); ins=np.zeros(U.shape,bool)
    for a,b in zip(pl,np.roll(pl,-1,0)):
        e=b-a; w=q-a; t=np.clip((w@e)/(e@e),0,1); d=np.minimum(d,np.linalg.norm(w-t[...,None]*e,axis=-1)); c=(a[1]>q[...,1])!=(b[1]>q[...,1]); ins^=c&(q[...,0]<(b[0]-a[0])*(q[...,1]-a[1])/(b[1]-a[1]+1e-9)+a[0])
    d=np.where(ins,-d,d); pq=np.stack([U,0*U,Z],-1).reshape(-1,3); d=d+(2.4*noise(pq,.09,3)+1.2*noise(pq,.24,4)).reshape(U.shape); th=np.interp(Z,[0,30,80,104,116],[10,7.5,5,3,.7]); y=np.abs(g.ax[1])[None,:,None]; g.d=np.maximum(d[:,None,:]*.8,(y-th[:,None,:])*.95).astype(F)
    g.bx((148,0,4),(27,14,21),3,None,3); g.bx((148,0,4),(20,16.5,15),2,None,3); g.cap((100,0,0),(180,0,0),13,13,2)
    rg=np.random.default_rng(4)
    for zz in np.linspace(36,104,6): ln=rg.uniform(12,50); u0=np.interp(zz,[14,34,62,88,108],[110,98,80,62,46])+4; g.cap((u0,0,-zz),(u0-ln*.6,0,-zz),4.2,2.,3); g.cap((u0-ln*.6,0,-zz),(u0-ln,0,-zz),1.8,2.4,1.5)
    g.band(lambda P:dent(P,1.5,9)+1.2*np.maximum(noise(P,.10,8),0),7); P=[g.mesh('axtkopf','itemR',IRON*1.1,1,1,rough=.55,metal=.75)]
    h=S3((-100,-26,-26),(185,26,26),v); h.cap((-86,0,0),(180,0,0),13.5,13,1); h.ell((-88,0,0),(9,16.5,16.5),3); h.band(lambda P:.9*np.sin(np.arctan2(P[:,1],P[:,2])*7+3*noise(P*[.15,1,1],.08,3))+.5*noise(P*[.1,1,1],.3,6)); P.append(h.mesh('stiel','itemR',hexc('#3c2a1c'),1,1,rough=.8))
    w=S3((-80,-26,-26),(80,26,26),v*.9); w.cap((-62,0,0),(66,0,0),16.5,16.5,1)
    def wrap(P): a=np.arctan2(P[:,1],P[:,2]); t=P[:,0]+a*3.2+4*noise(P,.03,5); b=P[:,0]*.7-a*3.4+6*noise(P,.025,6); return 2.4*np.abs(np.sin(t*.155))**.6-1.6+1.6*(np.abs(np.sin(b*.10))>.9)+.6*noise(P,.2,7)
    w.band(wrap); w.cut(lambda P:np.maximum(P[:,0]-58-5*noise(P,.08,3),-56-P[:,0]-6*noise(P,.09,4))); P.append(w.mesh('wrap','itemR',RED,1,60,rough=.9,team=1.)); pk.dump(P,open(f,'wb'),4); return P
def gripR_old(): return O.gripR()
def axe():
    P=[]
    for p in axe_raw(): q=copy.copy(p); q.v=(p.v/K*.56+gripR())*K; P.append(q)
    return P
def bracer():
    """perforated iron forearm plate and chains on his right arm"""
    b,_,w=arm_sd(False,2.2,False,16.); lo,hi=A(w[0]-10,w[1]-45,w[2]+2),A(w[0]+85,w[1]+75,w[2]+115); g=S3(lo,hi,V*.7); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=gaussian_filter(map_coordinates(b.d,((I-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n),3/g.vox); g.d=(np.abs(d-F(7))-F(3.)).astype(F); rg=np.random.default_rng(3)
    g.cut(lambda P:np.maximum(w[2]+4+4*noise(P,.07,3)-P[:,2],P[:,2]-(w[2]+100+4*noise(P,.07,4)))); c=lambda z:lerp(w,qc(603,-144,565),(z-w[2])/90)
    for i in range(34): z=w[2]+rg.uniform(16,92); a=rg.uniform(-np.pi,np.pi); q=c(z); D=A(np.cos(a),np.sin(a),0); g.cap(q+D*12,q+D*52,rg.uniform(2.6,5.5),None,1.5,op='-')
    g.band(lambda P:dent(P,.5,14),6); P=[g.mesh('schiene','foreR',IRON*1.15,1,60,rough=.6,metal=.6)]
    for k,z in enumerate((w[2]+108,w[2]+122,w[2]+138)):
        a=np.linspace(0,2*np.pi,60); q=c(z); r=26.+0*a; D=np.stack([np.cos(a),np.sin(a),.22*np.cos(a+k)],-1); [r.__isub__(np.clip(b.at(q+D*r[:,None])-6,-4,4)*.7) for _ in range(30)]; P.append(chain(q+D*r[:,None],'foreR',14.5,20+k,l=10.2,w=6.,r=2.9))
    return P
CR=np.array([(481,336,7),(496,318,19),(524,305,30),(556,288,36),(592,260,38),(632,234,34),(668,246,26),(704,268,20),(736,300,15),(764,340,11),(786,390,8),(800,440,6)],float)
def hair():
    rg=np.random.default_rng(6); P=[]; n_=len(CR)-1; C=pickle.load(open('werfer/cape.pkl','rb'))[0].v/K; from scipy.spatial import cKDTree; T_=cKDTree(C)
    HK=np.concatenate([p.v/K for k in('kopf','body') for p in pickle.load(open(f'werfer/{k}.pkl','rb')) if p.name in('head','body')]); HT=cKDTree(HK)
    for lay,(n,l0,r0) in enumerate(((1000,40,2.8),(700,28,2.4))):
        i=rg.beta(1.,1.25,n)*.98*n_; at=lambda j,k:np.interp(np.clip(j,0,n_),np.arange(n_+1),CR[:,k]); c=np.stack([at(i,k) for k in range(3)],-1); j=np.clip(rg.normal(0,.55,n),-1.15,1.15); T=nrm(np.stack([-(at(i+.4,0)-at(i-.4,0)),0*i,-(at(i+.4,1)-at(i-.4,1))],-1)); N=np.stack([T[:,2],0*i,-T[:,0]],-1); N=np.where(N[:,2:]*1.+N[:,:1]*-.8<0,-N,N); R=np.stack([X0-c[:,0],j*c[:,2],G0-c[:,1]-j**2*c[:,2]*.42],-1)-N*4
        for q in np.flatnonzero(i>3.6):
            k=T_.query_ball_point(R[q],45); v=C[k]-R[q]; h=v@N[q]; ok=np.linalg.norm(v-h[:,None]*N[q],axis=1)<7
            if ok.any(): R[q]+=N[q]*max(h[ok].max()-2.5,0)
        for q in np.flatnonzero(i<=4.2):      # on the skull and neck: down onto the skin
            k=HT.query_ball_point(R[q],60); v=HK[k]-R[q]; h=v@N[q]; ok=np.linalg.norm(v-h[:,None]*N[q],axis=1)<8
            if ok.any(): R[q]+=N[q]*(h[ok].max()-3)
        L=l0*np.interp(i,[0,2,5,8,11],[.6,.9,1.1,.9,.6])*rg.uniform(.7,1.25,n); D=N*np.interp(i,[0,4,11],[.7,.6,.4])[:,None]+T*.9+np.stack([0*i,j*.5+rg.normal(0,.13,n),rg.normal(0,.12,n)],-1); B=T*.3+A(0,0,-.12)+rg.normal(0,.13,(n,3)); h=i<3.4
        P+=[strands(R[m],D[m],L[m],r0*rg.uniform(.7,1.3,m.sum()),B[m],b,'mane',3,5,lay*7+k) for k,(m,b) in enumerate(((h,'head'),(~h,'chest')))]
    rn=np.random.default_rng(11); p_=X0-HK[:,0]; r_=G0-HK[:,2]; a_=np.abs(HK[:,1])
    for k,(m,n,l,rad,D0,bone) in enumerate((((p_>545)&(p_<600)&(r_>285)&(r_<420)&(a_>22)&((p_>572)|(r_>366)),520,21,1.8,A(-.95,0,-.15),'neck'),((p_>512)&(p_<556)&(r_>372)&(r_<412)&(a_>30),380,12,1.4,A(-.45,0,-.8),'jaw'),((p_>468)&(p_<512)&(r_>414)&(r_<426)&(a_<26),360,17,1.7,A(-.10,0,-1.),'jaw'))):
        i=rn.choice(np.flatnonzero(m),n); R=HK[i]; o=np.stack([0*R[:,0],np.sign(R[:,1])*np.clip(a_[i]/30,0,1),0*R[:,0]],-1); P.append(strands(R,nrm(D0+o*.32+rn.normal(0,.16,(n,3))),l*rn.uniform(.6,1.25,n),rad*rn.uniform(.7,1.2,n),A(0,0,-.35)+rn.normal(0,.12,(n,3)),bone,'beard' if k else 'mane',3,5,40+k))
    return P
GROUPS=dict(cape=lambda:[cape_sd(V*.8).mesh('cape','chest',RED,1,400,rough=.92,team=1.)],cape2=lambda:[cape_sd(V*.85,1).mesh('cape','chest',RED,1,400,rough=.92,team=1.)],body=body,arms=arms,claws=claws,kopf=headparts,cloth=cloth,fan=fan,axe=axe,bracer=bracer,hair=hair)
def load(which=None): return sum((pickle.load(open(f'werfer/{k}.pkl','rb')) for k in(which or GROUPS)),[])
if __name__=='__main__':
    import time; from multiprocessing import get_context
    def run(k):
        t=time.time()
        try: P=GROUPS[k](); pickle.dump(P,open(f'werfer/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
        except Exception: import traceback; print('FEHLER',k); traceback.print_exc()
    import __main__; __main__.run=run; todo=sys.argv[1:] or list(GROUPS); late=[k for k in todo if k in('hair','fan')]; first=[k for k in todo if k not in late]
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,first,1)
    [run(k) for k in late]
