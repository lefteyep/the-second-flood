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
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-165-e,-168-e,-4),(195+e,168+e,590),vox,m=m)
    g.ell(qc(690,0,352),(92,84,66),1,rot('y',-26)); g.ell(qc(655,0,400),(62,72,66),24,rot('y',-20)); g.ell(qc(716,0,452),(52,50,58),22,rot('y',-24)); g.ell(qc(752,0,510),(50,50,46),20); g.ell(qc(775,0,548),(52,56,38),18)
    g.cap(qc(640,0,335),qc(548,0,350),58,47,26)
    for s in(1,-1):
        g.ell(qc(628,s*34,405),(28,38,26),8,rot('y',18)); g.cap(qc(640,s*18,318),qc(655,s*92,352),30,32,18); g.ell(qc(735,s*44,392),(34,30,62),14,rot('y',-24))      # flat breast, trapezius, back muscle
        for k in range(5): g.cap(qc(640+17*k,s*26,418+15*k),qc(705+16*k,s*(66-6*k),398+17*k),5.5,5,6)      # ribs
        g.ell(qc(800,s*38,552),(36,34,36),12)
        # thin crouched leg: long thigh forward, shin far back, raised heel
        g.limb([(qc(778,s*40,552),44,32),(qc(730,s*68,572),40,32),(qc(680,s*92,592),33,28),(qc(646,s*100,612),27,25)],11); g.ell(qc(716,s*74,560),(46,26,24),12,rot('y',18)); g.ell(qc(636,s*101,612),(20,23,23),6); g.ell(qc(640,s*101,634),(15,18,8),4)
        g.limb([(qc(650,s*99,630),25,22),(qc(686,s*95,672),26,23),(qc(722,s*88,712),18,16),(qc(746,s*84,746),17,16)],9); g.ell(qc(702,s*93,676),(20,20,34),9,rot('y',42)); g.ell(qc(752,s*84,752),(17,16,18),7)
        g.cap(qc(744,s*85,760),qc(690,s*98,800),20,18,10,.8); g.cap(qc(690,s*98,802),qc(640,s*108,812),19,16,9,.72); g.ell(qc(722,s*92,808),(26,20,18),10)
        for dy,ln in((-29,34),(-10,42),(10,40),(28,30)): a=qc(652,s*(107+dy*.8),810); b=qc(626-(ln-34)*.6,s*(112+dy*1.2),814); g.cap(a,b,11.5,11,5); g.ell(b+A(2,0,1),(11.5,11,10.5),3)
    if fine:
        def sp(P):      # backbone knuckles and skin
            x,y,z=P.T; t=(z*.75-x*.65); return skinfine(P,.9)-2.6*np.exp(-(y/9)**2)*np.clip(np.sin(t*.30),-.2,1)*(x<-10)*(z>270)
        g.band(sp)
    g.cut(lambda P:2.0-P[:,2]); return g
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; pt=lambda px,o,r:qc(px,s*o,r)
    ps=[(pt(655,98,352),31,28),(pt(645,112,410),28,26),(pt(630,126,470),23,21),(pt(620,134,515),23,21),(pt(603,144,565),25,23),(pt(578,154,625),18,16),(pt(566,158,655),18,14)]
    P=np.array([q[0] for q in ps]); e=m-9; g=S3(P.min(0)-A(62+e,62+e,150),P.max(0)+A(62+e,62+e,55+e),vox,m=m); g.limb(ps,9)
    g.ell(pt(640,112,425),(17,18,38),8); g.ell(pt(660,116,440),(15,17,40),8); g.ell(pt(636,136,518),(12,13,13),5); g.ell(pt(600,150,562),(17,18,36),8,rot('y',-16))
    w=ps[-1][0]; g.ell(w+A(3,s*2,-26),(29,16,33),9); T=[]
    for dx,dz,ln in((-24,-44,0),(0,-50,7),(23,-44,0)):
        b0=w+A(dx*.7+2,s*3,-28); b1=w+A(dx+2,s*10,dz); b2=w+A(dx*1.2+4,s*13,dz-38-ln); b3=w+A(dx*1.25+6,-s*4,dz-64-ln); b4=w+A(dx*1.25+8,-s*25,dz-68-ln)
        g.cap(b0,b1,11,10,6); g.ell(b1+A(0,s*3,2),(11.5,9.5,10.5),2.5); g.cap(b1,b2,8.6,8.2,2); g.ell(b2+A(0,s*2,0),(10.2,9.2,9.6),2); g.cap(b2,b3,8.2,7.6,2); g.ell(b3,(8.8,8,8),2); g.cap(b3,b4,7.6,6.4,2); T.append((b3,b4))
    t0=w+A(20,-s*5,-16); t1=w+A(34,-s*27,-38); t2=w+A(31,-s*36,-66); g.cap(t0,t1,13,9.5,8); g.ell(t1,(11,10,10.5),3); g.cap(t1,t2,8.8,7,2); T.append((t1,t2))
    if fine: g.band(lambda P:skinfine(P,.8)-1.1*np.exp(-(noise(P*[1,1,.25],.05,60+s)/.07)**2)*(P[:,2]<470))      # raised veins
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
        for dy,ln in((-29,34),(-10,42),(10,40),(28,30)): b=qc(626-(ln-34)*.6,s*(112+dy*1.2),814); P.append(claw('toes'+'LR'[s<0],b+A(4,0,3),A(1,0,-.12),22,8,A(0,0,-1)))
    for L in(True,False):
        for a,b in arm_sd(L,6.,False)[1]: d=nrm(b-a); P.append(claw('claw'+'RL'[L],b-d*2,d,29,6.4,A(-.1,-(1 if L else -1)*.35,.3 if d[2]>-.5 else -.2)))
    return P
HS=.84; HA=O.H(575,0,318); HB=qc(526,2,352)
def headparts():
    """the warrior's head with face, tusks and beard, smaller and leaner"""
    R=[]
    for k in('head','face','hair'):
        for p in pickle.load(open(f'cache_frozen/{k}.pkl','rb')):
            if k=='hair' and p.name!='beard': continue
            q=copy.copy(p); q.v=((p.v/K-HA)*[HS*1.02,HS*.88,HS*1.0]@rot('y',-4).T+HB)*K; R.append(q)
    return R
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
        n=(np.interp(r,[230,270,340,390,430,455],[628,612,590,574,560,552])+5*noise(P,.03,8)-p)*.9; q=noise(P,.05,41)+.45*noise(P,.13,43); return np.maximum(np.maximum(e,n),(q-.9)*18-16*sst(30,100,z-zh))*.55
    g.cut(mask,8.); g.band(lambda P:.2*np.sin(P[:,2]*2.0+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*2.0)+.35*noise(P,.35,9),3); return g
def panel_sd(vox,front):
    lo,hi=((-50,-85,8),(150,85,345)) if front else ((-170,-85,60),(-30,85,350)); g=S3(lo,hi,vox); x,y,z=g.off((slice(None),)*3,(0,0,0)); sg=1 if front else -1; b=torso_sd(3.,False); Y,Z=np.meshgrid(g.ax[1],g.ax[2],indexing='ij'); X=np.full(Y.shape,170.)
    for _ in range(90): X-=np.clip(b.at(np.stack([sg*X,Y,Z],-1).reshape(-1,3)).reshape(X.shape)-5.,0,5); X=np.maximum(X,-40.)
    r=G0-Z; cx=np.interp(r,[500,540,580,650,790],[0,2,6,-2,-4] if front else [122,140,146,140,130]); X=np.where(r>555,cx,np.maximum(X,cx-22)); X=sg*gaussian_filter(X,6/vox); q=np.stack([0*Y,Y,Z],-1).reshape(-1,3); N_=lambda *a:noise(q,*a).reshape(Y.shape)
    c=Y*np.interp(r,[500,560,640,800],[.7,.9,1.,.8])*.115+1.5*N_(.016,3 if front else 6)+.35*N_(.045,5); s=4.4*(np.abs(np.sin(c*np.pi/2))**.7*2-1)*np.interp(r,[505,580],[.45,1.])+1.8*(np.abs(np.sin(c*2.4*np.pi/2+1))*2-1)
    d=np.abs(x-(X+sg*s)[None])*.62-1.9; w=np.interp(r,[505,525,550,590,650,710,760,795],[66,58,48,42,38,30,16,4]) if front else np.interp(r,[505,530,560,600,650,700,738],[64,58,50,44,38,24,5]); e=np.abs(Y+4*N_(.02,8))-w+ragged(q,.038,51 if front else 57,19).reshape(Y.shape)*np.interp(r,[520,620],[.05,1.]); h=np.where(r>600,(N_(.055,61)+.45*N_(.14,63)-.72)*15,-9); m=np.maximum(np.maximum(e,h)*.55,(r-(796 if front else 742))*.7); m=np.maximum(m,((514 if front else 510)-r)*.8); g.d=np.maximum(d,m[None]).astype(F); return g
def cloth():
    v=V*.75; P=[panel_sd(v,True).mesh('loinF','skirtF',RED,1,150,rough=.92,team=1.),panel_sd(v,False).mesh('loinB','skirtB',RED,1,150,rough=.92,team=1.)]; g=torso_sd(3.,False)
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
FAN=[(632,176,176),(668,184,212),(706,148,232),(746,118,262),(778,104,292)]      # collar mouths: side px, front px, row
def fan():
    """curved iron holder with five sockets on the right shoulder blade, five throwing axes in it, two chains across the back"""
    P=[]; arc=[(650,186,236),(672,172,240),(706,150,262),(738,132,290),(764,120,322),(784,112,372)]; a=[q3(*q) for q in arc]; m=np.array(a); g=S3(m.min(0)-40,m.max(0)+A(40,40,70),V*.75); [g.cap(p,q,11,11,5,1.) for p,q in zip(a[:-1],a[1:])]
    dirs=[]
    for i,(sx,fx,r) in enumerate(FAN):
        t=q3(sx,fx,r); j=int(np.argmin(np.linalg.norm(m-t,axis=1))); b=a[j]; d=nrm(t-b+A(0,0,14)); dirs.append((t,d)); g.cap(b,t,7,8.5,4); Q_=np.stack([nrm(np.cross(d,A(0,1,.1))),nrm(np.cross(d,np.cross(d,A(0,1,.1)))),d],1); g.bx(t-d*3,(11.5,11.5,7),2,Q_,2.5); g.cap(t-d*2,t+d*16,7.,7.,1.5,op='-')
    g.ell(a[0],(14,14,14),4); g.ell(a[-1],(15,13,17),4); g.band(lambda P:dent(P,.8,12),6); P.append(g.mesh('faecher','chest',IRON,1,1,rough=.62,metal=.6)); P+=[rivet(a[i]+A(-10,-6,2),nrm(A(-.8,-.5,.2)),5,'chest') for i in(1,2,3,4)]
    ax=pickle.load(open('cache_frozen/axe.pkl','rb')); o=gripR_old()
    for i,(t,d) in enumerate(dirs):      # small axes stand in the sockets, edge turned backwards
        s=.37; f_=A(-.55,-.8,.1); f=nrm(f_-d*(f_@d)); w=np.cross(d,f); R=np.stack([d,w,-f],1)
        for p in ax:
            if p.name=='wrap' and p.v[:,2].max()<0: continue
            q=copy.copy(p); q.v=(((p.v/K-o)*s)@R.T+t+d*44)*K; q.bone='chest'; np.linalg.det(R)<0 and setattr(q,'f',p.f[:,::-1]); P.append(q)
    C_=np.concatenate([p.v/K for p in pickle.load(open('werfer/cape.pkl','rb'))]); C_=C_[::3]; n=60; u=np.linspace(0,1,n)
    for k,(y0,z0,y1,z1,sag) in enumerate(((84,522,-126,436,44),(100,496,-112,478,70))):      # hang across the back, lying on the cloth
        y=lerp(y0,y1,u); z=lerp(z0,z1,u)-sag*np.sin(np.pi*u)**.8; x=np.array([np.min(C_[(np.abs(C_[:,1]-a)<9)&(np.abs(C_[:,2]-b)<9)][:,0],initial=60.) for a,b in zip(y,z)]); x=gaussian_filter(np.minimum(x,40),2.5)-5; P.append(chain(np.stack([x,y,z],-1),'chest',15,10+k,l=10.5,w=6.,r=2.9))
    return P
def gripR_old(): return O.gripR()
def axe():
    s=.62; P=[]
    for p in pickle.load(open('cache_frozen/axe.pkl','rb')): q=copy.copy(p); q.v=((p.v/K-O.gripR())*s+gripR())*K; P.append(q)
    return P
def bracer():
    """perforated iron forearm plate and chains on his right arm"""
    b,_,w=arm_sd(False,2.2,False,16.); lo,hi=A(w[0]-10,w[1]-45,w[2]+2),A(w[0]+85,w[1]+75,w[2]+115); g=S3(lo,hi,V*.7); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=gaussian_filter(map_coordinates(b.d,((I-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n),3/g.vox); g.d=(np.abs(d-F(7))-F(3.)).astype(F); rg=np.random.default_rng(3)
    g.cut(lambda P:np.maximum(w[2]+14+4*noise(P,.07,3)-P[:,2],P[:,2]-(w[2]+100+4*noise(P,.07,4)))); c=lambda z:lerp(w,qc(603,-144,565),(z-w[2])/90)
    for i in range(20): z=w[2]+rg.uniform(26,90); a=rg.uniform(-np.pi,np.pi); q=c(z); D=A(np.cos(a),np.sin(a),0); g.cap(q+D*12,q+D*52,rg.uniform(2.6,5.5),None,1.5,op='-')
    g.band(lambda P:dent(P,.5,14),6); P=[g.mesh('schiene','foreR',IRON*1.15,1,60,rough=.6,metal=.6)]
    for k,z in enumerate((w[2]+108,w[2]+122,w[2]+138)):
        a=np.linspace(0,2*np.pi,60); q=c(z); r=26.+0*a; D=np.stack([np.cos(a),np.sin(a),.22*np.cos(a+k)],-1); [r.__isub__(np.clip(b.at(q+D*r[:,None])-6,-4,4)*.7) for _ in range(30)]; P.append(chain(q+D*r[:,None],'foreR',14.5,20+k,l=10.2,w=6.,r=2.9))
    return P
CR=np.array([(486,318,8),(500,296,20),(530,272,30),(562,252,34),(596,238,36),(632,234,34),(668,246,26),(704,268,20),(736,300,15),(764,340,11),(786,390,8),(800,440,6)],float)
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
