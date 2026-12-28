"""Orc berserker after bilder/v3/orcs-berserker-v4-modellblatt.png. Head from the warrior's head sheet (kopf3), roaring; own naked body, spine of iron plates with embers, cleaver and sickle.
All measures are pixels of his sheet. python bers.py [part ...] builds and caches in bers/"""
import sys,os,pickle,copy,numpy as np
import orc as O
import maehne as M
from orc import *
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
V=float(os.environ.get('V','1.8')); C0=258.; X0=800.; G0=800.
q3=lambda px,f,r:A(X0-px,f-C0,G0-r)
qc=lambda px,y,r:A(X0-px,y,G0-r)
def mu(g,a,b,r,k=4.,w=1.,op='+'):
    a,b=A(*a),A(*b); d=nrm(b-a); n=nrm(np.cross(d,A(0,1,.01))); R=np.stack([d,np.cross(n,d),n],1); return g.ell((a+b)/2,(np.linalg.norm(b-a)*.56,r*w,r),k,R,op)
def vein(g,pts,r=1.9,k=2.2):
    c=spline(np.array(pts,float),26); c=g.snap(c,-.2,8); c=c+np.stack([noise(c,.05,q) for q in(3,4,5)],-1)*2.5; c=g.snap(c,-.2,4)
    for a,b in zip(c[:-1],c[1:]): g.cap(a,b,r,r,k)
TOES=((-34,46),(-12,54),(12,52),(33,42))
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-150-e,-165-e,-4),(215+e,165+e,650),vox,m=m)
    g.ell(qc(765,0,292),(122,112,92),1,rot('y',-22)); g.ell(qc(728,0,362),(82,96,74),34); g.ell(qc(800,0,395),(92,92,92),34); g.ell(qc(808,0,452),(88,86,62),26); g.ell(qc(838,0,512),(66,90,50),26)
    g.limb([(qc(700,0,272),78,72),(qc(640,0,278),64,60),(qc(590,0,292),52,50)],34)      # thick neck
    for s in(1,-1):
        g.cap(qc(630,s*22,252),qc(730,s*112,268),36,44,24)      # trapezius
        mu(g,qc(662,s*20,370),qc(698,s*104,336),40,6,1.); mu(g,qc(690,s*14,392),qc(706,s*92,372),26,9)      # chest
        for k in range(3): g.ell(qc(690+10*k,s*22,420+25*k),(17,21,12.5),9)      # belly muscles
        for k in range(5): g.cap(qc(706+17*k,s*(72+2*k),404+9*k),qc(748+17*k,s*(92-2*k),384+10*k),8,6,5)      # ribs and saw muscle
        mu(g,qc(726,s*52,440),qc(792,s*78,492),24,8); mu(g,qc(850,s*88,320),qc(858,s*42,452),40,14,.9); mu(g,qc(872,s*26,360),qc(880,s*22,490),20,8)      # flank, broad back, back cords
        g.ell(qc(862,s*44,532),(46,48,46),12)      # buttock
        g.limb([(qc(842,s*62,520),62,50),(qc(832,s*78,556),68,55),(qc(806,s*88,598),53,43),(qc(792,s*92,630),40,32),(qc(808,s*95,656),42,33),(qc(820,s*98,684),44,34),(qc(830,s*99,714),34,27),(qc(836,s*100,740),31,26),(qc(844,s*101,766),37,31)],9)
        mu(g,qc(822,s*100,520),qc(776,s*110,604),30,5,.95); mu(g,qc(798,s*66,530),qc(764,s*78,606),27,5,.9); mu(g,qc(862,s*100,536),qc(842,s*104,626),27,6,.9)      # thigh
        g.ell(qc(766,s*92,624),(21,25,22),5); g.ell(qc(772,s*93,652),(14,22,8),4)      # knee
        mu(g,qc(848,s*113,640),qc(846,s*110,702),26,5,.85); mu(g,qc(844,s*82,640),qc(842,s*88,698),23,5,.85); mu(g,qc(782,s*92,650),qc(806,s*96,732),13,7); g.cap(qc(858,s*98,696),qc(866,s*100,762),8,10,8)      # calves, shin, heel cord
        g.ell(qc(838,s*127,744),(9,8,10),5); g.ell(qc(838,s*74,742),(9,8,10),5); g.cap(qc(846,s*100,774),qc(784,s*106,780),36,26,12,.8); g.ell(qc(862,s*98,783),(29,31,20),8)
        for dy,ln in TOES:
            a=qc(790,s*(105+dy*.9),777); b=qc(762-(ln-38)*.62,s*(108+dy*1.22),782); g.cap(a,b,15.5,15,7); g.ell(b+A(3,0,1),(14.5,14.5,12.5),4); g.ell(lerp(a,b,.55)+A(0,0,12),(5,9,4),3)
    if fine:
        for s in(1,-1): vein(g,[qc(812,s*110,560),qc(790,s*124,585),qc(780,s*120,612)]); vein(g,[qc(840,s*124,650),qc(826,s*128,690),qc(828,s*126,730)],1.7)
        def sp(P):
            x,y,z=P.T; return skinfine(P,1.15)-3.*np.exp(-(y/10)**2)*(x<-10)*(z>300)+1.0*np.exp(-((z-58-6*noise(P,.03,2))/9)**2)*np.sin(z*1.0+2*noise(P,.05,4))-1.3*np.exp(-((np.hypot(x-(X0-792),z-(G0-628))-34)/12)**2)*np.abs(np.sin(np.arctan2(z-172,x-8)*9))*(np.abs(y)>50)
        g.band(sp)
    g.cut(lambda P:2.0-P[:,2]); return g
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; pt=lambda px,o,r:qc(px,s*o,r)
    ps=[(pt(742,122,300),58,48),(pt(740,140,355),56,46),(pt(746,160,415),50,43),(pt(752,176,462),47,42),(pt(722,192,505),56,49),(pt(690,202,550),47,43),(pt(664,206,596),39,35),(pt(652,205,622),40,33)]
    P=np.array([q[0] for q in ps]); e=m-9; g=S3(P.min(0)-A(95+e,85+e,185),P.max(0)+A(95+e,85+e,80+e),vox,m=m); g.limb(ps,13)
    g.ell(pt(738,146,322),(64,44,66),9); mu(g,pt(694,142,300),pt(720,174,392),29,5); mu(g,pt(776,144,296),pt(758,174,390),30,5)      # shoulder in three heads
    mu(g,pt(708,150,378),pt(708,182,470),32,5,.95); mu(g,pt(786,156,366),pt(786,184,464),31,5,.95); g.ell(pt(782,182,478),(20,20,18),6)      # biceps, triceps, elbow
    mu(g,pt(732,212,450),pt(672,222,574),33,5,.85); mu(g,pt(764,186,478),pt(694,198,578),29,5,.9); mu(g,pt(690,184,468),pt(656,198,570),27,5,.9)      # forearm
    w=ps[-1][0]; g.ell(w+A(3,s*3,-36),(51,31,45),12); T=[]
    for i,(dx,dz,ln) in enumerate(((-35,-58,0),(1,-65,7),(35,-57,-2))):
        b0=w+A(dx*.7+3,s*5,-34); b1=w+A(dx+3,s*15,dz); b2=w+A(dx*1.18+4,s*20,dz-47-ln); b3=w+A(dx*1.22+6,-s*4,dz-75-ln); b4=w+A(dx*1.2+7,-s*31,dz-72-ln)
        g.cap(b0,b1,18.5,17,8); g.ell(b1+A(0,s*5,2),(19,17,17),3); g.cap(b1,b2,15.8,14.8,3); g.ell(b2+A(0,s*4,-1),(17.8,16,16),2.5); g.cap(b2,b3,14.8,13.8,2.5); g.ell(b3+A(0,s*1,-2),(15.2,14.2,14),2.5); g.cap(b3,b4,13.4,11,2.5); T.append((b3,b4))
        g.cap(w+A(dx*.35,s*20,-4),b1+A(0,s*11,4),5,6,5); g.ell(b1+A(0,s*13,-13),(9,4,3),2.5); g.ell(b2+A(0,s*13,11),(9,4,3),2.5)
    t0=w+A(32,-s*8,-20); t1=w+A(49,-s*36,-48); t2=w+A(44,-s*47,-80); g.cap(t0,t1,23,17.5,12); g.ell(t1+A(3,-s*2,2),(19,18,18),4); g.cap(t1,t2,16,12,3); T.append((t1,t2))
    if fine:
        vein(g,[pt(700,166,350),pt(690,186,400),pt(694,204,450),pt(690,226,500)],2.); vein(g,[pt(700,226,490),pt(672,238,540),pt(650,234,585)],1.9); vein(g,[pt(730,238,500),pt(702,240,545),pt(676,236,580)],1.6)
        g.band(lambda P:skinfine(P,1.1)+.8*np.exp(-((P[:,2]-w[2]-8)/16)**2)*np.sin(P[:,2]*.75+2*noise(P,.06,3))-1.2*np.exp(-(((P[:,2]-(G0-470))/20)**2))*np.abs(np.sin(P[:,2]*.33+2*noise(P,.05,6)))*(P[:,0]<40))
    return g,T,w
gripR=lambda:arm_sd(False,6.,False)[2]+A(6,20,-92)
gripL=lambda:arm_sd(True,6.,False)[2]+A(6,-20,-92)
def body(): return [torso_sd(V).mesh('body','chest',SKIN,1,1,rough=.62)]
def arms(): return [arm_sd(L,V*.85)[0].mesh('arm','arm'+'RL'[L],SKIN,1,1,rough=.62) for L in(True,False)]
def claw(bone,r,d,l,rad,bend):
    t=np.linspace(0,1,16)[:,None]; C=r+d*l*t+bend*l*.33*t**2; p=tube(C*K,lambda t:rad*K*np.sqrt(np.clip(1-t**2.2,.004,1)),n=44,m=20,raw=False,flat=.85,col=CLAW,rough=.45,bone=bone,name='claw'); p.col=p.col*(.7+.9*p.t**2)[:,None]; return p
def claws():
    P=[]
    for s in(1,-1):
        for dy,ln in TOES: P.append(claw('toes'+'LR'[s<0],qc(757-(ln-38)*.62,s*(108+dy*1.22),779),A(1,0,-.10),25,10.8,A(0,0,-1)))
    for L in(True,False):
        for a,b in arm_sd(L,6.,False)[1]: d=nrm(b-a); P.append(claw('claw'+'RL'[L],b-d*2,d,31,10.6,A(-.1,-(1 if L else -1)*.35,.3 if d[2]>-.5 else -.2)))
    return P
# ---------------- head: the warrior's head sheet model, smaller, jaw torn open, one great tusk on his left
KB=.00128; AU=(qc(530,0,297))*K; HINGE=(735.,566.); JAW=33.
def kopf():
    import neukopf3 as N; Q=pickle.load(open('/root/w/kopf3/kopf.pkl','rb')); P=[]; GW=None; a=np.radians(JAW); c_=A(N.PX-HINGE[0],0,N.ROW-HINGE[1]); R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
    def auf(p,w): v=(p.v-N.AUGE)/N.KH; u=(v-c_)@R.T+c_; p.v=(v+(u-v)*w[:,None])*KB+AU; return p
    for p in Q:
        p=copy.copy(p); p.v=p.v.copy(); v=(p.v-N.AUGE)/N.KH; m=np.median(v,0); r=N.ROW-v[:,2]; px=N.PX-v[:,0]
        if p.name=='mane': continue
        if p.name in('tusk','band','stud'):
            left=m[1]>0
            if not left: continue      # the painting has one great tusk only
            if p.name!='tusk' or v[:,2].mean()>-75: continue      # iron rings and tips of the warrior go
            C=np.array([(668,74,606),(630,92,626),(592,112,628),(566,130,600),(556,140,552),(560,140,500),(574,132,452)] if left else [(668,-74,606),(632,-90,622),(602,-102,622),(588,-108,600)],float); t=np.linspace(0,1,len(C)); rr=np.array([29,31,30,26,20,12,1.2] if left else [27,28,22,9.]); 
            q=N.stueck(C,rr,110 if left else 60,40,N.HORN if hasattr(N,'HORN') else HORN,'tusk'); q.col=np.array([.50,.36,.17])*np.clip(1+.2*noise(q.v*[.4,1,1],.09,2)+.15*noise(q.v,.35,3)-.4*(q.t[:,None][:,0]<.12)-(.0 if left else .35)*(q.t>.8),.3,1.4)[:,None]; q.v=q.v*N.KH+N.AUGE; q.f=p.f if False else q.f; p=q; p.neu=True; w=np.ones(len(p.v))
        elif p.name=='tooth': w=np.full(len(p.v),1. if p.bone=='jaw' else 0.)
        elif p.name=='eye': w=np.zeros(len(p.v))
        else: w=N.gewicht(p.v)['jaw'] if p.name=='head' else (np.ones(len(p.v)) if p.bone=='jaw' else N.gewicht(np.tile(np.zeros(3),(len(p.v),1))+p.v)['jaw']*0)
        zz=np.clip(4*w*(1-w)*1.5-.35,0,1)*np.clip((672-(N.PX-v[:,0]))/14,0,1) if p.name=='head' else None
        if zz is not None: p.col=p.col*(1-zz[:,None])+zz[:,None]*np.array([.050,.014,.011])*np.clip(1+.5*noise(v*[1,1,.25],.12,5),.5,1.6)[:,None]
        gw=N.gewicht(p.v) if p.name=='head' else None; p=auf(p,w); p.fertig=True; GW=(p.v,gw) if gw is not None else GW; P.append(p)
    pickle.dump(GW,open('bers/kopfgewicht.pkl','wb'),4)
    # throat and tongue fill the open mouth
    z=lambda px,y,r,j:((lambda v:(v+(((v-c_)@R.T+c_)-v)*j)*KB+AU)(A(N.PX-px,y,N.ROW-r)))/K
    g=S3(z(780,-70,700,.5)-12,z(560,70,560,0.)+22,.8,m=6); g.ell(z(690,0,610,.5),(26,24,27),1); g.cap(z(690,0,628,.6),z(612,0,634,1.),13,11,8); g.cap(z(630,0,634,1.),z(580,0,622,1.),11,7.5,5); g.band(lambda P:.5*noise(P,.25,3)-.8*np.exp(-(P[:,1]/2.)**2)); p=g.mesh('zunge','jaw',np.array([.20,.045,.035]),1,1,rough=.35); d=np.clip((p.v[:,0]/K-z(690,0,610,.5)[0])/36,0,1); p.col=p.col*(.10+.95*d**1.2)[:,None]; p.fertig=True; P.append(p); return P
# ---------------- cloth
def cape_sd(vox,layer=0):
    g=S3((-165,-215,320),(225,215,655),vox,m=20); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3)
    for b,off in((torso_sd(3.5,False,45.),9.),(arm_sd(True,3.5,False,45.)[0],9.),(arm_sd(False,3.5,False,45.)[0],9.)):
        bd=gaussian_filter(np.minimum(b.d,45),6.); g.d=smin(g.d,map_coordinates(bd,((I-b.lo)/b.vox).T,order=1,mode='constant',cval=45.).reshape(g.n).astype(F)-F(off),F(26))
    del I
    KN_=qc(600,0,392); r_=lambda c:np.exp(-((((c+1)%2)-1)/.30)**2)-.2
    def folds(P):
        x,y,z=P.T; w=noise(P,.014,3)*.7; a1=np.arctan2(z-KN_[2]+12,np.hypot(y*.85,KN_[0]-x)); a2=np.arctan2(np.sign(y)*np.maximum(np.abs(y),1),(600-z)*.75+40-x*.25); t=sst(-20,55,x); am=.7+.5*noise(P,.02,77)
        return 8.5*am*(t*r_(a1*4.6+w)+(1-t)*r_(a2*4.2+w))+3.2*(t*r_(a1*10.5+1.3+w)+(1-t)*r_(a2*8.5+.7+w))+1.2*noise(P,.012,55)
    g.band(folds,24); g.d=np.abs(g.d+F(2.2-6.5*layer))-F(2.3)
    def mask(P):
        x,y,z=P.T; p=X0-x; ay=np.abs(y); r=G0-z; hem=hemrow(p,ay)-layer*(44+26*noise(P,.014,91)); zh=G0-hem; e=(zh-z)+ragged(P,.034,31+layer*8,1.)*np.interp(p,[600,690],[8,30+8*layer]); e=np.maximum(e,(zh-z)-26)
        if layer: e=np.maximum(e,np.maximum(660-p+16*noise(P,.03,95),34-ay+9*noise(P,.04,96)))
        else:
            rg=np.random.default_rng(6); an=np.arctan2(y,x-5); wob=.05*noise(P,.03,97)
            for c0 in np.linspace(-2.95,2.95,27):
                if abs(c0)<.4: continue
                c0=c0+rg.normal(0,.06); hh=rg.uniform(90,230); wd=rg.uniform(6,15); u=(z-zh)/hh; d=(an-c0+wob+np.pi)%(2*np.pi)-np.pi; e=np.maximum(e,np.where(u<1.05,wd*(1-np.clip(u,-.3,1))**.8-np.abs(d)*130-.6,-9))
        n=(np.interp(r,[185,215,250,300,350,385,405],[668,656,640,624,606,592,586])+5*noise(P,.03,8)-p)*.9; q=noise(P,.05,41)+.45*noise(P,.13,43); return np.maximum(np.maximum(e,n),np.where((q>1.12)&(z-zh<90),(q-1.12)*18,-9))*.55
    g.cut(mask,8.); g.band(lambda P:.22*np.sin(P[:,2]*2.0+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*2.0)+.35*noise(P,.35,9),3); return g
def hemrow(p,ay): return np.interp(p,[590,620,650,690,730,770,800,830,870,910],[404,392,345,300,286,300,330,378,420,452])+np.where(p<700,34*sst(110,40,ay)*sst(700,650,p),0)-20*sst(24,0,ay)*(p>800)
def panel_sd(vox,front):
    lo,hi=((-40,-112,8),(160,112,335)) if front else ((-165,-112,8),(-20,112,335)); g=S3(lo,hi,vox); x,y,z=g.off((slice(None),)*3,(0,0,0)); sg=1 if front else -1; b=torso_sd(3.,False); Y,Z=np.meshgrid(g.ax[1],g.ax[2],indexing='ij'); X=np.full(Y.shape,170.)
    for _ in range(90): X-=np.clip(b.at(np.stack([sg*X,Y,Z],-1).reshape(-1,3)).reshape(X.shape)-5.5,0,5); X=np.maximum(X,-40.)
    r=G0-Z; cx=np.interp(r,[480,520,560,620,700,790],[70,66,58,50,44,40] if front else [92,104,112,114,108,104]); X=np.where(r>550,np.minimum(X,cx+34*sst(680,550,r)),X); X=np.maximum(X,cx-(np.abs(Y)/60)**2*22*sst(610,530,r)); X=X+sg*0; q=np.stack([0*Y,Y,Z],-1).reshape(-1,3); N_=lambda *a:noise(q,*a).reshape(Y.shape)
    u=np.clip((r-520)/240,0,1); X=X+(20*u**1.8+(9*N_(.03,7)+6*np.sin(u*6+Y*.05))*u)*(1 if front else .6); X=sg*gaussian_filter(X,5/vox); c=Y*np.interp(r,[490,560,640,770],[.62,.8,1.,.8])*.088+1.2*N_(.014,3 if front else 6); sag=(r-505)*.05*np.clip(1-(r-500)/110,0,1)+np.abs(Y)*.05
    s=4.6*(np.abs(np.sin(c*np.pi/2))**.7*2-1)*np.interp(r,[495,580],[.45,1.])+1.8*(np.abs(np.sin(c*2.4*np.pi/2+1))*2-1)+3.*(np.abs(np.sin(sag*2.1+.6*N_(.02,8)))**.7*2-1)*sst(590,530,r)
    d=np.abs(x-(X+sg*s)[None])*.62-2.0; w=np.interp(r,[485,510,535,570,620,680,730,768],[95,74,51,43,39,33,21,5]); e=np.abs(Y+5*N_(.02,8))-w+ragged(q,.034,51 if front else 57,20).reshape(Y.shape)*np.interp(r,[510,620],[.05,1.]); rg=np.random.default_rng(3 if front else 4)
    for _ in range(7): y0=rg.uniform(-34,34); tp=rg.uniform(610,700); wd=rg.uniform(2,5); e=np.maximum(e,np.where(r>tp,wd*np.clip((r-tp)/70,0,1)**.7-np.abs(Y-y0-6*N_(.02,int(y0*7)%97))-.4,-9))
    h=np.where(r>590,(N_(.05,61)+.45*N_(.13,63)-1.25)*16,-9); m=np.maximum(np.maximum(e,h)*.55,(r-764)*.7); top=np.interp(np.abs(Y),[0,60,104],[506,496,482] if front else [494,490,484]); m=np.maximum(m,(top-r)*.8); g.d=np.maximum(d,m[None]).astype(F); g.band(lambda P:.22*np.sin(P[:,2]*2.0+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*2.0)+.35*noise(P,.35,9),3); return g
def ringat(g,cen,row,off,n=120,tilt=0.,ph=0.,r0=110.):
    a=np.linspace(0,2*np.pi,n); D=np.stack([np.cos(a),np.sin(a),0*a],-1); z=G0-(row+tilt*np.cos(a-ph)); B=np.stack([0*a+cen[0],0*a+cen[1],z],-1); r=np.full(n,r0)
    for _ in range(70): r-=np.clip(g.at(B+D*r[:,None])-off,-6,8)*.75
    return B+D*r[:,None]
def cloth():
    v=V*.75; P=[panel_sd(v,True).mesh('loinF','skirtF',RED,1,1,rough=.92,team=1.),panel_sd(v,False).mesh('loinB','skirtB',RED,1,1,rough=.92,team=1.)]; g=torso_sd(3.,False); row=lambda a:np.interp(np.cos(a),[-1,-.4,.2,1],[488,490,490,508])
    for off,rr,k,am in((4,7.,-1,0),(4,6.,9,5)):
        a=np.linspace(0,2*np.pi,140); z=G0-(row(a)+k+am*np.sin(2*a)); D=np.stack([np.cos(a),np.sin(a),0*a],-1); B=np.stack([0*a-25,0*a,z],-1); r=np.full(140,170.); [r.__isub__(np.clip(g.at(B+D*r[:,None])-off,-6,9)*.75) for _ in range(60)]; R=B+D*r[:,None]; P.append(twist(np.r_[R[:-1],R[:1]],rr,'hips','sash',.035,700))
    for L in(True,False):      # arm bands with a knot behind and two torn tails
        s=1 if L else -1; b,_,_=arm_sd(L,3.,False,20.); c=qc(746,s*156,398)
        for j,(rw,rr,ti) in enumerate(((386,6.5,12),(396,7.,6),(406,6.,14),(400,5.,-8))): R=ringat(b,c,rw,5,90,ti,2.6); P.append(twist(np.r_[R[:-1],R[:1]],rr,'arm'+'RL'[L],'binde',.03,420,24,.2))
        R=ringat(b,c,398,9,90,8,2.6); k=R[np.argmin(np.abs(np.linspace(0,2*np.pi,90)-(2.5 if L else 2*np.pi-2.5)))]; n=nrm((k-c)*A(1,1,0)); P.append(ball(k+n*4,14,'arm'+'RL'[L],RED,'binde',20,0,.9)); P[-1].team[:]=1
        for i,(o,l) in enumerate(((-7,74),(6,58),(1,84))): t=nrm(np.cross(n,A(0,0,1))); P.append(twist(np.array([k+n*6,k+n*13+t*o*.6+A(0,0,-12),k+n*9+t*o+A(0,0,-l*.55),k+n*11+t*o*1.5+A(0,0,-l)]),[6,9,8,1.],'arm'+'RL'[L],'binde',.02,120,16,.3))
    c=qc(603,0,398)      # torn scarf ends below the chin
    P.append(ball(c+A(0,0,4),17,'chest',RED,'knot',22,0,.9)); P[-1].team[:]=1
    for i,(o,l) in enumerate(((-9,46),(7,60),(0,36))): P.append(twist(np.array([c+A(2,o*.4,0),c+A(6,o,-14),c+A(3,o*1.2,-l*.6),c+A(1,o*1.5,-l)]),[8,10,8,1.],'chest','knot',.02,120,18,.3))
    return P
# ---------------- iron
SP=[(752,186,40,44),(806,196,46,50),(858,222,56,56),(895,266,62,58),(914,320,60,54),(921,370,50,46),(920,412,42,38),(916,446,36,32),(908,474,30,26)]      # centre of each plate in side view, half width x2, height
def stern(a,b,r):
    t=np.arctan2(a,b); q=np.hypot(a,b); s=(t/(2*np.pi/5))%1; s=np.abs(s-.5)*2; return q-r*(.50+.50*s**1.25)      # five uneven points, broken out of the iron
def spine():
    P=[]; C=np.array([qc(p,0,r) for p,r,_,_ in SP]); T=nrm(np.gradient(C,axis=0)); cp=pickle.load(open('bers/cape.pkl','rb'))[0].v/K; bd=pickle.load(open('bers/body.pkl','rb'))[0].v/K; H_=np.concatenate([cp,bd]); H_=H_[(np.abs(H_[:,1])<14)]
    for i,(c,t,(_,_,w,h)) in enumerate(zip(C,T,SP)):
        n=nrm(np.cross(t,A(0,1,0))); n=n if n@(c-qc(760,0,360))>0 else -n; q=H_-c; m=np.abs(q@t)<h*.4; top=(q@n)[m]; c=c+n*((np.percentile(top,97) if m.any() else 0)+7); R=np.stack([t,A(0,1,0),n],1); w2=w*.70; g=S3(c-w-24,c+w+24,V*.55)
        def f(P,c=c,R=R,w2=w2,h=h,i=i):
            u,l,d=((P-c)@R).T; e=h*.485; wd=w2*(1-.20*np.clip(np.abs(u)/e,0,1.2)**2); b=-(np.abs(l)/w2)**2*9; a=np.maximum(np.abs(u)-e-2.2*noise(P,.09,i),np.abs(l)-wd-2.6*noise(P,.08,i+9)); th=np.abs(d-b)-6.; ch=np.maximum(a,-60)*.7+(d-b)*.7-1.; q=np.maximum(np.maximum(a,th),ch); st=stern(l,-u,h*.25+.8); return np.maximum(q,-np.maximum(st,-(d-b)-1.5))*.72
        X=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); g.d=f(X).reshape(g.n).astype(F)
        g.band(lambda P:dent(P,.8,40+i),5); p=g.mesh('platte','chest' if i<4 else 'spine',IRON,1,60,rough=.7,metal=.6); u,l,d=((p.v/K-c)@R).T; b=-(np.abs(l)/w2)**2*9; st=stern(l,-u,h*.25+.8); p.glow=np.clip(1-(st+1.)/2.6,0,1)*np.clip((3.8-(d-b))/2.,0,1); p.glow=np.maximum(p.glow,np.clip(1-st/7,0,1)*.22); P.append(p)
        for a_ in(1,-1): P.append(rivet(c+R@A(0,a_*w2*.72,6.-(.72**2)*9),n,3.6,p.bone))
    s=np.linspace(0,len(C)-1,90); G=np.stack([np.interp(s,np.arange(len(C)),C[:,k]) for k in range(3)],-1); N_=np.array([(lambda n:n if n@(c-qc(760,0,360))>0 else -n)(nrm(np.cross(t,A(0,1,0)))) for c,t in zip(G,nrm(np.gradient(G,axis=0)))])
    for k,(c,n) in enumerate(zip(G,N_)): q=H_-c; m=np.linalg.norm(q-(q@n)[:,None]*n,axis=1)<16; G[k]=c+n*((np.percentile((q@n)[m],95) if m.any() else 0)-5.)
    G=gaussian_filter(G,(2,0)); p=tube(G*K,lambda t:K*np.interp(t,[0,.15,.5,.8,1],[7,12,14,11,6]),n=240,m=24,raw=False,flat=.55,col=np.array([.03,.02,.018]),rough=.8,bone='chest',name='glut'); p.glow=np.clip(.75+.7*noise(p.v/K,.10,3),0,1); P.append(p)      # embers show between the plates
    # iron cuffs with a torn chain
    for L in(True,False):
        s=1 if L else -1; b,_,w=arm_sd(L,2.6,False,20.); c=lerp(qc(664,s*206,596),qc(690,s*202,550),.12); ax=nrm(qc(690,s*202,550)-qc(652,s*205,622)); g=S3(c-85,c+85,V*.6); X=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=gaussian_filter(map_coordinates(b.d,((X-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n),7/g.vox); u=((X-c)@ax).reshape(g.n); nn=noise(X,.07,5+L).reshape(g.n)
        g.d=np.maximum(np.abs(d-9-1.5*np.exp(-((np.abs(u)-15)/4)**2))-5.5,np.abs(u)-20-1.8*nn).astype(F); e1=nrm(np.cross(ax,A(0,0,1))); e2=np.cross(ax,e1)
        for a,r in((.6,7),(2.4,4.5),(4.1,6),(5.4,4)): D=e1*np.cos(a)+e2*np.sin(a); g.cap(c+D*20,c+D*85,r,None,1.5,op='-')
        g.band(lambda P:dent(P,.9,60+L),5); P.append(g.mesh('schelle','fore'+'RL'[L],IRON,1,60,rough=.7,metal=.6)); D=nrm(A(-.55,s*.75,0)); h=c+D*84
        for _ in range(60): h=h-D*np.clip(float(g.at(h[None])[0])-5,-3,3)
        P.append(chain(np.array([h+A(0,0,6),h+D*4+A(0,0,-14),h+D*5+A(0,0,-50),h+D*3+A(0,0,-92)]),'fore'+'RL'[L],step=20,seed=3+L,l=15,w=8.6,r=4.2))
    return P
BEIL=[(1508,119),(1560,119),(1600,121),(1640,123),(1645,160),(1650,200),(1647,250),(1640,280),(1623,307),(1621,285),(1612,262),(1598,240),(1580,222),(1560,213),(1540,214),(1522,219),(1506,210)]
SICH=[(1500,512),(1512,503),(1530,485),(1555,470),(1578,465),(1605,470),(1630,485),(1650,510),(1660,540),(1662,574),(1655,555),(1645,540),(1630,530),(1610,526),(1598,523),(1580,530),(1565,543),(1552,560),(1545,582),(1541,612),(1530,606),(1510,590)]
def waffe(R_):
    v=V*.6; it='itemR' if R_ else 'itemL'; pl=BEIL if R_ else SICH; box=(1480,100,1668,325) if R_ else (1480,448,1676,632); hx=(lambda y:1492.) if R_ else (lambda y:np.interp(y,[520,790],[1506,1525])); top,wr0,wr1,end=(128,246,374,402) if R_ else (520,624,752,782)
    dd=lambda U,Y,d:np.minimum(np.interp(-d,[0,4,18,45],[.7,2.2,5.5,8.5]),np.interp(U,[1500,1530,1660],[12,8,6.])); g=flat_sd(v,pl,0,box,((1521,203,3.),) if R_ else (),dd); g.band(lambda P:dent(P,.9,9 if R_ else 12)*np.interp(np.abs(P[:,2]),[1,4],[.3,1]),6); p=g.mesh('klinge',it,IRON,1,1,rough=.6,metal=.6)
    S_=poly2(pl); u=p.v/K; d=map_coordinates(S_,[(-u[:,1]-90)*3,(u[:,0]-1405)*3],order=1,mode='nearest'); keil=((u[:,0]>1585)|(-u[:,1]>205)&(u[:,0]>1530)) if R_ else ((u[:,0]-1590)**2+(-u[:,1]-560)**2>50**2)|(u[:,0]>1560); p.edge=np.clip(1+d/(13+6*noise(u,.06,4)),0,1)*np.where(keil,1.,.35); P=[p]
    y0=top; g=S3((1440,-end-30,-40),(1560,-top+40,40),v); g.limb([(A(hx(y),-y,0),15.5,14.5) for y in(top,(top+end)/2,end-14)],1)
    if R_: g.bx((1491,-146,0),(23,25,19),5,rot('z',4),8); g.ell((1484,-130,8),(18,13,14),6); g.ell((1497,-158,-9),(20,12,14),6); g.bx((1514,-160,0),(17,24,16),5,rot('z',-14),4)
    else: g.bx((1507,-535,0),(20,24,18),5,rot('z',12),8); g.ell((1498,-520,7),(15,13,13),6); g.ell((1512,-550,-8),(17,13,13),6); g.bx((1522,-560,0),(15,36,14),5,rot('z',-8),4)
    g.cap(A(hx(end-16),-end+16,0),A(hx(end),-end,0),17,24,3); g.bx((hx(end),-end-34,0),(44,34,44),2,None,1,op='-'); g.band(lambda P:dent(P,1.,17+R_),6); P.append(g.mesh('schaft',it,IRON,1,60,rough=.7,metal=.6))
    th=np.linspace(0,2*np.pi*9.5,420); yy=np.linspace(wr0,wr1,420); P.append(twist(np.stack([[hx(y) for y in yy]+18.5*np.cos(th),-yy+3*np.sin(th*1.3)+2*np.sin(th*.37),17.5*np.sin(th)],-1),7.4,it,'wrap',.03,1300,16,.3))
    for i,(x,l,y) in enumerate(((-20,72,wr1-30),(-16,54,wr1-16),(20,48,wr0+16))): x=hx(y)+x; P.append(twist([(x+3,-y,9),(x,-y-20,12),(x-3,-y-l*.8,11),(x-2,-y-l,10)],[5,6,4,.7],it,'wrap',.04,80,12,.35))
    at=gripR() if R_ else gripL(); S=1.25; c=A(hx((wr0+wr1)/2),-(wr0+wr1)/2,0)
    for p in P: p.v=((p.v/K-c)*S+c)*K
    return place(P,A(0,0,-1.),A(1.,0,0),A(0,-1.,0),c,at)
def waffen(): return waffe(True)+waffe(False)
CR=np.array([(514,274,12),(522,256,24),(542,238,38),(573,224,48),(608,214,52),(648,202,50),(688,192,44),(724,186,36),(752,186,28),(770,188,20)],float)
def dick(C,r,bone,seed,tone,sides=12):
    """solid flat locks: one tapered body per lock with combed grooves, so the mane reads as heavy hair and not as wire"""
    n,m,_=C.shape; T=nrm(np.gradient(C,axis=1)); rg=np.random.default_rng(seed); q=rg.normal(size=(n,1,3)); X=nrm(np.cross(T,q+0*T)); Y=np.cross(T,X); t=np.linspace(0,1,m); pr=np.interp(t,[0,.10,.30,.55,.8,.93,1],[.55,.9,1.,.86,.52,.22,.02]); a=np.arange(sides)*2*np.pi/sides; ph=rg.uniform(0,6.28,(n,1,1)); k=1+.17*np.sin(4*a+ph+t[None,:,None]*3)+.10*np.sin(7*a+2*ph)
    W=C[:,:,None]+(X[:,:,None]*(np.cos(a)*k)[...,None]+Y[:,:,None]*(np.sin(a)*k*.55)[...,None])*(r[:,None]*pr)[:,:,None,None]; f=grid_f(m,sides,False,True); f=(f[None]+np.arange(n)[:,None,None]*m*sides).reshape(-1,4); p=Part(W.reshape(-1,3)*K,f,HAIR,rough=.8,bone=bone,name='mane'); tt=np.tile(np.repeat(t,sides),n); p.t=tt; g=(k-1+0*t[None,:,None]).reshape(-1); p.col=p.col*(np.repeat(tone,m*sides)*(.50+.75*tt)*np.clip(1+3.4*g,.35,1.9))[:,None]
    c=np.repeat(C.reshape(-1,3),sides,0)*K; k_=f[:,0]; nn=np.cross(p.v[f[:,1]]-p.v[k_],p.v[f[:,2]]-p.v[k_]); p.f=p.f if np.einsum('ij,ij->i',p.v[k_]-c[k_],nn).sum()>0 else p.f[:,::-1]; return p
def lock(C,r,bone,seed,tone):
    """round strands along free paths C (n,m,3), radius r (n,)"""
    n,m,_=C.shape; T=nrm(np.gradient(C,axis=1)); q=np.random.default_rng(seed).normal(size=(n,1,3)); X=nrm(np.cross(T,q+0*T)); Y=np.cross(T,X); t=np.linspace(0,1,m); pr=np.interp(t,[0,.12,.35,.6,.85,1],[.7,1.,.95,.66,.30,.05]); a=np.arange(3)*2*np.pi/3
    W=C[:,:,None]+(X[:,:,None]*np.cos(a)[None,None,:,None]+Y[:,:,None]*np.sin(a)[None,None,:,None]*.6)*(r[:,None]*pr)[:,:,None,None]; f=grid_f(m,3,False,True); f=(f[None]+np.arange(n)[:,None,None]*m*3).reshape(-1,4); p=Part(W.reshape(-1,3)*K,f,HAIR,rough=.75,bone=bone,name='mane'); tt=np.tile(np.repeat(t,3),n); p.t=tt; p.col=p.col*(np.repeat(tone,m*3)*(.45+.95*tt))[:,None]
    c=np.repeat(C.reshape(-1,3),3,0)*K; k=f[:,0]; nn=np.cross(p.v[f[:,1]]-p.v[k],p.v[f[:,2]]-p.v[k]); p.f=p.f if np.einsum('ij,ij->i',p.v[k]-c[k],nn).sum()>0 else p.f[:,::-1]; return p
def hair():
    """wild long mane from the brow over the skull to the first spine plates, blown back and to his left; hairs of one lock share bend and wave and run together"""
    rg=np.random.default_rng(6); n_=len(CR)-1; HK=np.concatenate([[p for p in pickle.load(open('bers/kopf.pkl','rb')) if p.name=='head'][0].v/K]+[pickle.load(open(f'bers/{q}.pkl','rb'))[0].v/K for q in('cape','body')]); HK=HK[(np.abs(HK[:,1])<90)&(HK[:,2]>420)]; HT=cKDTree(HK); at=lambda j,c:np.interp(np.clip(j,0,n_),np.arange(n_+1),CR[:,c])
    def root(i,j):
        T=nrm(np.stack([-(at(i+.4,0)-at(i-.4,0)),0*i,-(at(i+.4,1)-at(i-.4,1))],-1)); N=np.stack([T[:,2],0*i,-T[:,0]],-1); N=np.where(N[:,2:]<0,-N,N); return np.stack([X0-at(i,0),j*at(i,2),G0-at(i,1)-j**2*at(i,2)*.40],-1)-N*6,T,N
    # guides leave the skin rising and turn into one flow over the back and a little to his left, tips hang
    nt=190; ti=rg.uniform(0,1,nt)**1.1*n_; tj=np.clip(rg.uniform(-1.05,1.05,nt),-1,1); tR,tT,tN=root(ti,tj); o1=np.ones(nt); up=np.interp(ti,[0,2,4,6,9],[1.5,1.55,1.4,1.0,.7])*rg.uniform(.6,1.15,nt)*(1-.25*np.abs(tj)); d0=nrm(tT*.62+tN*up[:,None]+np.stack([0*ti,tj*.50+.04,0*ti],-1)); fall=np.interp(ti,[0,3,6,9],[.34,.12,-.25,-.60])-.30*np.abs(tj)+rg.normal(0,.12,nt)
    d1=nrm(np.stack([-o1,.26+tj*.42+rg.normal(0,.10,nt),fall+rg.normal(0,.05,nt)],-1)); tL=np.interp(ti,[0,1.5,3,6,9],[225,262,268,232,185])*rg.uniform(.72,1.18,nt)*(1-.18*np.abs(tj)); m=16; Gd=M.fluss(tR,d0,d1,tL,m,.85); Gd=M.welle(Gd,rg,rg.uniform(5,12,nt),rg.uniform(.6,1.1,nt),rg.uniform(0,6.28,nt)); P=[]; tone=rg.uniform(.75,1.25,nt); pickle.dump(Gd,open('bers/guides.pkl','wb'))
    h=ti<4.6; P.append(M.kern(Gd[::1],'chest',11.,2.,.42))
    for lay,(n,rr,stre,conv) in enumerate(((950,7.6,20,.62),(1000,4.4,30,.50),(420,2.3,40,.30))):
        k=np.arange(n)%nt if lay==0 else rg.integers(0,nt,n); i=np.clip(ti[k]+rg.normal(0,.24,n),0,n_); j=np.clip(tj[k]+rg.normal(0,.13,n),-1.05,1.05); R,_,N=root(i,j)
        for q in range(n):
            a=HT.query_ball_point(R[q],50); v=HK[a]-R[q]; hh=v@N[q]; ok=np.linalg.norm(v-hh[:,None]*N[q],axis=1)<7
            if ok.any(): R[q]+=N[q]*(hh[ok].max()-3)
        L=rg.uniform(.60,1.02,n) if lay==0 else rg.uniform(.70,1.0,n); C=M.bueschel(Gd,k,R-tR[k],L,conv,rg,(9,15,24)[lay])
        for q,(w,b) in enumerate(((h[k],'head'),(~h[k],'chest'))): P.append(M.strang(C[w],rr*rg.uniform(.75,1.25,w.sum()),b,lay*7+q,(tone[k]*rg.uniform(.85,1.18,n))[w],(12,8,4)[lay],(.52,.6,.8)[lay],(1,1,0)[lay]))
    return P
GROUPS=dict(cape=lambda:[cape_sd(V*.8).mesh('cape','chest',RED,1,400,rough=.92,team=1.)],cape2=lambda:[cape_sd(V*.85,1).mesh('cape','chest',RED,1,400,rough=.92,team=1.)],body=body,arms=arms,claws=claws,kopf=kopf,cloth=cloth,waffen=waffen,spine=spine,hair=hair)
def load(which=None): return sum((pickle.load(open(f'bers/{k}.pkl','rb')) for k in(which or GROUPS)),[])
if __name__=='__main__':
    import time; from multiprocessing import get_context
    def run(k):
        t=time.time()
        try: P=GROUPS[k](); pickle.dump(P,open(f'bers/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
        except Exception: import traceback; print('FEHLER',k); traceback.print_exc()
    import __main__; __main__.run=run; todo=sys.argv[1:] or list(GROUPS); late=[k for k in todo if k in('hair','spine')]; first=[k for k in todo if k not in late]
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,first,1); pool.map(run,late,1)
