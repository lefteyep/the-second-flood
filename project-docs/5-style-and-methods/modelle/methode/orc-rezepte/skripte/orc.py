"""Orc warrior after bilder/v3/orcs-krieger-v4-modellblatt.png. All measures are sheet pixels. python orc.py [part ...] builds and caches parts in cache/"""
import sys,os,pickle,numpy as np
from sd import *
V=float(os.environ.get('V','1.6'))      # volume step in sheet pixels; final 0.8
SKIN=hexc('#6a7a2e'); IRON=hexc('#3a3a3c'); RED=np.array([.27]*3); HAIR=hexc('#2a2420'); HORN=hexc('#b99a62'); CLAW=hexc('#4a4038'); STEEL=hexc('#55565a')
# joints (side px, sideways, row)
J=dict(hips=pc(765,0,530),spine=pc(745,0,470),chest=pc(722,0,385),neck=pc(645,0,290),head=pc(575,4,318),jaw=pc(548,4,362),belly=pc(735,0,480),
 armL=p3(706,383,330),foreL=p3(695,412,462),handL=p3(645,436,628),clawL=p3(620,436,692),armR=p3(700,112,330),foreR=p3(655,64,462),handR=p3(588,44,628),clawR=p3(566,46,692),
 thigh=pc(786,64,545),shin=pc(742,92,642),foot=pc(798,96,745),toes=pc(728,102,790))
_Q1,_Q2=[np.linalg.qr(np.random.default_rng(q).normal(size=(3,3)))[0] for q in(3,8)]
def wr(P,f,s=0,amp=1.):   # crossed skin creases; turned and warped so that no grid shows
    W=P+np.stack([noise(P@_Q1,f*.6,s+20),noise(P@_Q2,f*.6,s+21),noise(P@_Q1.T,f*.6,s+22)],-1)*.55/f; A1=(W*[1,1,2.4])@_Q1; A2=(W*[1.6,1.6,1.])@_Q2; a=noise(A1,f,s)+.35*noise(A2,f*2,s+1); b=noise(A2,f*1.6,s+3)+.35*noise(A1,f*2.7,s+4)
    return amp*(-(np.exp(-(a/.14)**2)*.8+np.exp(-(b/.14)**2)*.45)+.22*noise(A2,f*3,s+5))
def skinfine(P,amp=1.): return wr(P,.036,1,1.1*amp)+wr(P,.085,7,.42*amp)
def torso_sd(vox,fine=True,m=9.):
    e=m-9.; g=S3((-140-e,-152-e,-4),(215+e,152+e,650),vox,m=m)
    g.ell(pc(742,0,292),(128,118,100),1,rot('y',-18)); g.ell(pc(700,0,375),(100,112,95),40); g.ell(pc(705,0,455),(98,101,72),30); g.ell(pc(766,0,522),(76,94,52),26)
    g.cap(pc(665,0,285),pc(585,2,322),82,58,40)          # thick neck
    for s in(1,-1):
        g.ell(pc(646,s*50,402),(52,50,38),8,rot('y',18)); g.cap(pc(640,s*30,240),pc(712,s*118,300),44,46,26)   # breast, trapezius
        g.ell(pc(790,s*70,372),(48,48,85),18,rot('y',-14))      # broad back muscle
        g.ell(pc(690,s*66,470),(66,34,34),12); g.ell(pc(645,s*30,476),(38,30,18),6); g.ell(pc(652,s*28,510),(36,30,15),6)      # flank, belly folds
        g.ell(pc(800,s*46,556),(50,50,48),14)      # buttock
        # leg: one tapering animal leg, stations read off the sheet's side and front view
        g.limb([(pc(787,s*66,545),62,50),(pc(784,s*80,578),65,49),(pc(762,s*89,610),57,43),(pc(743,s*95,640),41,38),(pc(757,s*97,660),40,35),(pc(775,s*100,684),45,38),(pc(783,s*102,714),32,30),(pc(787,s*103,742),29,27),(pc(797,s*102,768),36,32)],9)
        g.ell(pc(722,s*95,634),(20,27,23),9); g.ell(pc(726,s*97,660),(14,23,7),6); g.ell(pc(738,s*110,590),(32,22,52),18,rot('y',16)); g.ell(pc(798,s*108,678),(28,28,34),14)      # kneecap, fold, outer thigh, calf
        g.cap(pc(816,s*102,708),pc(824,s*101,764),7,10,9); g.ell(pc(790,s*127,750),(9,8,10),5); g.ell(pc(790,s*79,747),(9,8,10),5)     # heel cord, ankles
        g.cap(pc(800,s*101,776),pc(740,s*108,783),35,25,12,.78); g.ell(pc(818,s*96,787),(28,30,20),8)      # heel, instep
        for i,(dy,ln) in enumerate(((-34,38),(-12,47),(11,45),(32,34))):
            a=pc(742,s*(107+dy*.9),782); b=pc(712-(ln-38)*.55,s*(110+dy*1.18),786); g.cap(a,b,15,15,7); g.ell(b+A(3,0,1),(14,14.5,12.5),4)
    d=lambda P:np.where(P[:,2]<2.5,(P[:,2]-2.5)*1.,0)      # flat sole
    if fine: g.band(lambda P:skinfine(P)+1.0*np.exp(-((P[:,2]-58-6*noise(P,.03,2))/9)**2)*np.sin(P[:,2]*1.0+2*noise(P,.05,4)))
    g.cut(lambda P:2.0-P[:,2]); return g
def hand_dirs(L):
    return None
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1
    if L: ps=[(p3(708,380,322),54,46),(p3(712,398,385),54,45),(p3(697,412,452),55,45),(p3(674,426,525),48,46),(p3(653,434,585),43,42),(p3(642,437,632),41,33)]
    else: ps=[(p3(702,112,322),54,46),(p3(694,88,385),54,47),(p3(656,64,452),54,50),(p3(622,50,525),47,45),(p3(596,42,585),42,38),(p3(585,42,632),40,32)]
    P=np.array([q[0] for q in ps]); e=(m-9)*1.; g=S3(P.min(0)-A(85+e,75+e,175),P.max(0)+A(85+e,75+e,75+e),vox,m=m); g.limb(ps,14)
    c=lambda i,t,dx,dy,dz=0: lerp(ps[i][0],ps[i+1][0],t)+A(dx,s*dy,dz)
    g.ell(c(0,.35,4,18),(44,30,56),12); g.ell(c(1,.35,28,2),(25,30,50),10); g.ell(c(1,.4,-27,6),(27,32,54),10)   # shoulder, biceps, triceps
    g.ell(c(2,.05,-32,10),(20,22,20),8); g.ell(c(2,.55,14,16),(30,30,52),12,rot('y',-15)); g.ell(c(2,.6,-20,-4),(26,28,50),12)      # elbow, forearm bulges
    # hand: back of the hand faces outwards, fingers curl inwards around a haft that runs forwards
    w=ps[-1][0]; pa=w+A(4 if L else 3,s*2,-34); g.ell(pa,(43,27,43),12); T=[]
    kn=[(-33,-56,0),(1,-62,5),(33,-55,-3)]
    for i,(dx,dz,ln) in enumerate(kn):      # three long, separate fingers hooked under the haft, claws pointing inwards
        b0=w+A(dx*.7+3,s*5,-34); b1=w+A(dx+3,s*15,dz); b2=w+A(dx*1.18+4,s*19,dz-45-ln); b3=w+A(dx*1.22+6,-s*4,dz-73-ln); b4=w+A(dx*1.2+7,-s*30,dz-70-ln)
        g.cap(b0,b1,16,14.5,8); g.ell(b1+A(0,s*4,2),(15.5,12.5,14),3); g.cap(b1,b2,13.2,12.8,2.5); g.ell(b2+A(0,s*3,-1),(14.8,13,13.5),2.5); g.cap(b2,b3,12.6,12,2.5); g.ell(b3+A(0,s*1,-2),(13.2,12,12),2.5); g.cap(b3,b4,11.8,9.8,2.5); T.append((b3,b4))
        g.ell(b1+A(0,s*12,-12),(9,4,3),2.5); g.ell(b2+A(0,s*12,11),(9,4,3),2.5)      # knuckle folds
    t0=w+A(30,-s*8,-20); t1=w+A(47,-s*36,-46); t2=w+A(42,-s*47,-78); g.cap(t0,t1,19,14,12); g.ell(t1+A(3,-s*2,2),(15.5,14.5,15),4); g.cap(t1,t2,13,10.5,3); T.append((t1,t2))
    if fine: g.band(lambda P:skinfine(P)+.8*np.exp(-((P[:,2]-w[2]-8)/16)**2)*np.sin(P[:,2]*.75+2*noise(P,.06,3)))
    return g,T,w
def claws():
    out=[]
    for s in(1,-1):
        for dy,ln in((-34,38),(-12,47),(11,45),(32,34)):
            b=pc(712-(ln-38)*.55,s*(110+dy*1.18),786); out.append(('toes'+'LR'[s<0],b+A(5,0,4),A(1,0,-.12),23,10.5,A(0,0,-1)))
    for L in(True,False):
        g,T,w=arm_sd(L,6.,False)
        for a,b in T: d=nrm(b-a); out.append(('claw'+'RL'[L],b-d*3,d,37,9.4,A(-.1,-(1 if L else -1)*.35,.35 if d[2]>-.5 else -.2)))
    P=[]
    for bone,r,d,l,rad,bend in out:
        t=np.linspace(0,1,14)[:,None]; C=r+d*l*t+bend*l*.33*t**2; p=tube(C*K,lambda t:rad*K*np.sqrt(np.clip(1-t**2.2,.004,1)),n=40,m=18,raw=False,flat=.85,col=CLAW,rough=.45,bone=bone,name='claw'); p.col=p.col*(.7+.9*p.t**2)[:,None]*(1+.25*noise(p.v/K*[.4,1,1],.35))[:,None]; P.append(p)
    return P
HC=pc(0,4,0)[1]
def H(px_,y_off,y): return A(745-px_,HC+y_off,805-y)
def head_sd(vox,fine=True):
    g=S3(H(625,-86,428),H(462,86,238),vox,m=7)
    g.ell(H(548,0,318),(56,47,55),1); g.cap(H(575,0,322),H(622,0,318),54,64,20)
    g.ell(H(522,0,312),(34,42,30),12)      # brow mass
    for s in(1,-1):
        g.ell(H(492,s*19,316),(15,18,11.5),5,rot('x',s*17)); g.ell(H(501,s*37,313),(15,13,10),5,rot('x',s*-6)); g.ell(H(510,s*39,344),(21,14,15),7,rot('z',s*20)); g.ell(H(530,s*42,374),(30,14,27),10)   # two heavy brow bulges, cheek, jaw muscle
    g.ell(H(507,0,362),(33,38,25),10); g.ell(H(487,0,343),(14,19,12.5),5); g.ell(H(484,0,364),(16,31,12),6); g.ell(H(480,0,341),(10,20,9),5)      # muzzle, nose, upper lip dome
    for s in(1,-1):
        g.ell(H(481,s*14,346),(11,9.5,10),3); g.ell(H(471,s*10,346.5),(10,5.6,6.6),1.6,rot('x',s*30),op='-'); g.ell(H(497,s*25,329),(17,13,7),3,op='-')
    g.cap(H(470,0,337),H(471,0,357),1.3,1.6,2,op='-')
    # lower jaw with a heavy lip, mouth slit between
    for s in(1,-1): g.cap(H(486,s*14,377),H(522,s*36,384),5.5,7,4,op='-')
    g.cap(H(482,-14,376),H(482,14,376),6.,6.,4,op='-')
    g.ell(H(512,0,394),(33,38,14),6); g.cap(H(484,-16,388),H(484,16,388),8.5,8.5,5)
    for s in(1,-1): g.cap(H(484,s*16,388),H(514,s*37,390),8.5,9,5); g.cap(H(478,s*5,364),H(488,s*27,369),4.6,5.5,4); g.cap(H(488,s*27,369),H(508,s*40,378),5.5,5,4)
    for i in range(3): g.cap(H(487+i*4,-9+0*i,331-i*5),H(487+i*4,9,331-i*5),2.2,2.2,2.5)    # folds between the brows
    for s in(1,-1):
        g.cap(H(494,s*17,337),H(502,s*34,335),3.0,3.2,3); g.cap(H(486,s*11,330),H(500,s*37,321),4.,4.4,3)   # lids
        g.cap(H(486,s*20,349),H(498,s*34,366),3.2,3.6,5)      # fold from nose to tusk
        b=H(552,s*40,308); t=H(582,s*76,270); m=lerp(b,t,.45); ax=nrm(t-b); n=nrm(A(.75,s*.45,.1)); n=nrm(n-ax*(n@ax)); R=np.stack([n,np.cross(ax,n),ax],1); L=np.linalg.norm(t-b)
        m=lerp(b,t,.34); g.ell(m,(7,17,L*.50),5,R); g.cap(m,lerp(b,t,1.12),11,.8,5); g.ell(m+n*6.8,(6.6,12.5,L*.44),2,R,op='-'); g.cap(m+n*7,lerp(b,t,.92)+n*4,5,1.2,2,op='-')
    if fine: g.band(lambda P:.55*wr(P,.075,11)+.28*wr(P,.17,14),6)
    return g
def face_bits():
    P=[]; eye=hexc('#c98a1e')
    for s in(1,-1):
        c=H(498.5,s*24.5,328.); n=26; a=np.linspace(0,np.pi,n); b=np.linspace(0,2*np.pi,2*n,endpoint=False); aa,bb=np.meshgrid(a,b,indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3)
        p=Part((c+D*8.3)*K,grid_f(n,2*n,False,True),hexc('#a08a50'),rough=.15,bone='head',name='eye').orient(); q=aa.ravel(); p.col=np.where((q<.52)[:,None],eye*(1.25-.8*(q[:,None]/.52)),p.col); p.col[q<.22]=.004; p.col=np.where((q>.8)[:,None],hexc('#5a2a18'),p.col); P.append(p)
        # tusk out of the lower jaw: forwards, outwards, up
        C=[H(522,s*36,388),H(505,s*45,389),H(490,s*51,381),H(480,s*53,362),H(476,s*50,334)]; p=tube(np.array(C)*K,lambda t:K*np.interp(t,[0,.2,.55,.8,1],[10,11.5,9.6,6.4,.8]),n=90,m=28,col=HORN,rough=.5,bone='jaw',name='tusk'); p.col=p.col*(1+.22*noise(p.v/K,.9))[:,None]*lerp(np.array([.55,.42,.30]),np.ones(3),np.clip(p.t*3,0,1)[:,None]); P.append(p)
        c2=spline(np.array(C),200)
        for a,b,r in((100,142,11),(141,200,8.4)): P.append(tube(c2[a:b][::4]*K,lambda t,r=r,a=a:K*np.interp(t,[0,.12,.88,1],([10.6,11.2,9.0,8.7] if a<130 else [8.9,8.3,3.6,.5])),n=26,m=28,raw=False,col=STEEL,rough=.5,metal=.8,bone='jaw',name='band'))
        for q in range(5): t=c2[118]; a=q/5*6.28; P.append(ball(t+A(np.cos(a)*9.8,np.sin(a)*9.8,1),1.7,'jaw',STEEL,'stud'))
        for dy,h,r in((31,31,6.2),(22,15,3.9),(14.5,12,3.3),(8.5,10,2.8),(3,11,3.)): b=H(485+dy*.5,s*dy,386); t_=H(480+dy*.40,s*(dy+(3 if h>20 else 0)),386-h); P.append(tube(np.array([b,lerp(b,t_,.5)+A(2.5 if h>20 else .8,s*(2 if h>20 else 0),0),t_])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**1.8,.01,1)),n=20,m=14,col=HORN*1.1,rough=.4,bone='jaw',name='tooth'))
        for dy,h,r in((24,8,3),(15,6,2.8),(8,6,2.8),(2.6,6,2.6)): b=H(485+dy*.42,s*dy,368); P.append(tube(np.array([b,b+A(0,0,-h*.5),b+A(0,0,-h)])*K,lambda t,r=r:K*r*np.sqrt(np.clip(1-t**2,.01,1)),n=12,m=10,col=HORN,rough=.4,bone='head',name='tooth'))
    return P
def ball(c,r,bone,col,name,n=8,metal=.8,rough=.5):
    a,b=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3); return Part((np.asarray(c)+D*r)*K,grid_f(n,2*n,False,True),col,metal=metal,rough=rough,bone=bone,name=name).orient()
# ---------------- cloth
KN=p3(556,254,440)
def ragged(P,f,s,amp):
    a=fbm(P,f,4,s,.62); b=noise(P*[1,1,.12],f*3.2,s+9); c=noise(P*[1,1,.07],f*6.5,s+12); return amp*(a+.55*np.clip(b*1.6,-1,1)+.55*np.clip((np.abs(c)-.30)*2.2,-.3,1)-.35*np.clip(noise(P*[1,1,.25],f*1.3,s+4)*3,-.4,1))
def cape_sd(vox,layer=0):
    g=S3((-165,-255,290),(225,255,650),vox,m=22); o=S3((-165,-255,290),(225,255,650),vox,m=22)
    def drape(c,r,k,R=None):   # below its widest point the cloth falls straight
        c=A(*c); r=A(*r); x,y,z=o.off((slice(None),)*3,c); z=np.maximum(z,-F(6)); x=x+0*z; R_=np.asarray(np.eye(3) if R is None else R,F); x,y,z=[R_[0,i]*x+R_[1,i]*y+R_[2,i]*z for i in range(3)]
        a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2); g.d=smin(g.d,(a*(a-1)/np.maximum(b,1e-6)).astype(F),F(k))
    drape(pc(742,0,298),(140,122,116),1,rot('y',-14)); drape(p3(712,388,345),(74,54,88),66); drape(p3(702,100,345),(74,62,92),70); g.cap(pc(668,3,270),pc(588,4,418),86,34,46)
    from scipy.ndimage import gaussian_filter
    I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3)
    for b,off in((torso_sd(3.5,False,40.),14.),(arm_sd(True,3.5,False,40.)[0],13.),(arm_sd(False,3.5,False,40.)[0],13.)):
        bd=np.minimum(b.d,45); bd=gaussian_filter(bd,4/3.5*1.6); d=map_coordinates(bd,((I-b.lo)/b.vox).T,order=1,mode='constant',cval=45.).reshape(g.n).astype(F)-F(off); g.d=smin(g.d,d,F(26))
    def folds(P):
        x,y,z=P.T; w=noise(P,.012,3)*.5+noise(P,.03,5)*.16
        a1=np.arctan2(z-KN[2]+14,np.hypot(y*.85,KN[0]-x)); c1=a1*9.5+w*1.0
        a2=np.arctan2(np.sign(y)*np.maximum(np.abs(y),1),(560-z)*.75+40-x*.25); c2=a2*7.5+w*1.3
        t=sst(-20,55,x); r=lambda c:np.abs(np.sin(c*np.pi/2))**.62*2-1.25; am=.65+.6*noise(P,.02,77); h=am*(t*r(c1)+(1-t)*r(c2)); h2=(t*r(c1*2.6+1.3+w)+(1-t)*r(c2*2.6+.7+w))*(.6+.8*noise(P,.03,79)); return 7.6*h+2.6*h2+.8*wr(P,.04,21,.8)
    g.band(folds,24); g.d=np.abs(g.d+F(2.2-7.*layer))-F(2.4)
    def mask(P):
        x,y,z=P.T; p_=745-x; ay=np.abs(y); hem=np.interp(p_,[540,560,600,640,690,740,780,820,850,890],[446,440,418,390,354,352,384,408,440,474]); hem=hem+26*sst(150,205,ay)-10*sst(60,20,ay)*(p_>800)-layer*(62+34*noise(P,.012,91))
        zh=805-hem; e=(zh-z)+ragged(P,.030,31+layer*8,1.)*np.interp(p_,[570,650],[9,40+8*layer]); e=e if not layer else np.maximum(e,np.maximum(626-p_+20*noise(P,.03,95),30-ay+9*noise(P,.04,96))); e=np.maximum(e,(z-zh-0)*-1-26)
        if not layer:      # long tears running up from the hem
            rg=np.random.default_rng(12); an=np.arctan2(y,x-10); wob=.05*noise(P,.03,97)+.025*noise(P,.08,98)
            for c0 in np.r_[np.linspace(-2.9,2.9,19)]:
                if abs(c0)<.35: continue
                c0=c0+rg.normal(0,.06); hh=rg.uniform(45,125); wd=rg.uniform(5,11); u=(z-zh)/hh; dA=(an-c0+wob+np.pi)%(2*np.pi)-np.pi; e=np.maximum(e,np.where((u<1.05),wd*(1-np.clip(u,-.3,1))**.8-np.abs(dA)*150-.6,-9))
        neck=np.interp(805-z,[190,235,330,390,425,440],[612,604,588,568,547,540]); n=(neck+5*noise(P,.03,8)-p_)*.9; n=np.where(ay<14,n-0,n)
        hole=np.maximum(0,0); q=noise(P,.045,41)+.45*noise(P,.12,43); hl=(q-.95)*18-16*sst(40,120,z-zh); return np.maximum(np.maximum(e,n),hl)*.55
    g.cut(mask,8.); g.band(lambda P:.22*np.sin(P[:,2]*2.0+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*2.0)+.35*noise(P,.35,9),3); return g
def panel_sd(vox,front):
    lo,hi=((-40,-118,8),(150,118,312)) if front else ((-165,-112,8),(-30,112,318)); g=S3(lo,hi,vox); x,y,z=g.off((slice(None),)*3,(0,0,0)); sg=1 if front else -1
    from scipy.ndimage import gaussian_filter
    b=torso_sd(3.,False); Y,Z=np.meshgrid(g.ax[1],g.ax[2],indexing='ij'); X=np.full(Y.shape,170.)
    for _ in range(90): X-=np.clip(b.at(np.stack([sg*X,Y,Z],-1).reshape(-1,3)).reshape(X.shape)-5.5,0,5); X=np.maximum(X,-20.)
    r=805-Z; cx=np.interp(r,[500,530,560,620,700,790],[60,62,58,46,41,40] if front else [66,82,98,108,105,101]); X=np.where(r>560,np.minimum(X,cx+34*sst(700,560,r)),X); X=np.maximum(X,cx-(np.abs(Y)/60)**2*22*sst(620,540,r)); X=sg*gaussian_filter(X,5/vox)
    q=np.stack([0*Y,Y,Z],-1).reshape(-1,3); N_=lambda *a:noise(q,*a).reshape(Y.shape); gat=np.interp(r,[500,560,640,800],[.62,.8,1.,.8]); c=Y*gat*.092+1.5*N_(.014,3 if front else 6)+.35*N_(.04,5); sag=(r-520)*.045*np.clip(1-(r-510)/110,0,1)+np.abs(Y)*.05
    f=np.abs(np.sin(c*np.pi/2))**.7*2-1; f2=np.abs(np.sin(c*2.4*np.pi/2+1))*2-1; f3=(np.abs(np.sin(sag*2.1+.6*N_(.02,8)))**.7*2-1)*sst(600,540,r); s=(5.*f*np.interp(r,[505,590],[.45,1.])+2*f2+3.2*f3)
    d=np.abs(x-(X+sg*s)[None])*.62-2.0; w=np.interp(r,[495,520,545,575,610,660,720,760,795],[104,100,88,68,54,44,31,18,4] if front else [98,92,78,62,54,47,40,22,5]); e=np.abs(Y+4*N_(.02,8))-w+ragged(q,.034,51 if front else 57,20).reshape(Y.shape)*np.interp(r,[520,640],[.05,1.]); h=(N_(.05,61)+.45*N_(.13,63)-.78)*16; h=np.where(r>600,h,-9); m=np.maximum(np.maximum(e,h)*.55,(r-792)*.7); top=np.interp(np.abs(Y),[0,60,104],[522,512,498] if front else [508,506,500]); m=np.maximum(m,(top-r)*.8)
    g.d=np.maximum(d,m[None]).astype(F); g.band(lambda P:.22*np.sin(P[:,2]*2.0+3*noise(P,.05,2))*np.sin((P[:,0]+P[:,1])*2.0)+.35*noise(P,.35,9),3); return g
def twist(path,r,bone,name,turns=.05,n=400,m=40,amp=.22):
    C=spline(np.asarray(path,float),n); L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); rr=np.broadcast_to(r,(1,)) if np.ndim(r)==0 else np.asarray(r)
    t0=np.linspace(0,1,len(rr)); p=tube(C*K,lambda t:K*np.interp(t,t0,rr),n=n,m=m,raw=True,disp=lambda tt,aa:K*np.interp(tt,t0,rr)*(amp*(1-np.abs(np.sin(1.5*aa+tt*L*turns*np.pi)))-amp*.4+.10*np.sin(4*aa-tt*L*turns*7)),col=RED,rough=.9,team=1.,bone=bone,name=name); return p
def ring(g,rowf,off,n=140,c=(0,0),a0=0,a1=2*np.pi):
    """path around the body at height rowf(angle); angle 0 = front, + = his left"""
    a=np.linspace(a0,a1,n); z=805-np.array([rowf(q) for q in a]); D=np.stack([np.cos(a),np.sin(a),0*a],-1); r=np.full(n,170.); B=np.c_[c[0]+0*a,c[1]+0*a,z]
    for _ in range(60): r-=np.clip(g.at(B+D*r[:,None])-off,-6,9)*.75
    return B+D*r[:,None]
def link(c,t,u,l=13.5,w=7.6,r=3.7,seg=28,m=10):
    t=nrm(t); u=nrm(u-t*(u@t)); a=np.linspace(0,2*np.pi,seg,endpoint=False); e=.62; x=np.sign(np.cos(a))*np.abs(np.cos(a))**e*l; y=np.sign(np.sin(a))*np.abs(np.sin(a))**.8*w; C=c+t*x[:,None]+u*y[:,None]; T=nrm(np.roll(C,-1,0)-np.roll(C,1,0)); N=np.cross(t,u); B=np.cross(T,N); b=np.linspace(0,2*np.pi,m,endpoint=False); V_=C[:,None]+B[:,None]*np.cos(b)[None,:,None]*r+N*np.sin(b)[None,:,None]*r
    return V_.reshape(-1,3),grid_f(seg,m,True,True)
def chain(path,bone,step=19.5,seed=0,**k):
    C=spline(np.asarray(path,float),600); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=int(round(s[-1]/step)); V_=[];F_=[];o=0; rg=np.random.default_rng(seed)
    for i in range(n):
        q=(i+.5)*s[-1]/n; c=np.array([np.interp(q,s,C[:,j]) for j in range(3)]); d=np.array([np.interp(min(q+8,s[-1]),s,C[:,j])-np.interp(max(q-8,0),s,C[:,j]) for j in range(3)]); up=A(.1,.1,1) if abs(nrm(d)[2])<.8 else A(1,0,0); d=nrm(d); a=nrm(np.cross(d,up)); b=np.cross(d,a); w=(np.radians(38) if i%2 else np.radians(-52))+rg.normal(0,.12); v,f=link(c+rg.normal(0,.6,3),d,a*np.cos(w)+b*np.sin(w),**k); V_.append(v);F_.append(f+o);o+=len(v)
    p=Part(np.concatenate(V_)*K,np.concatenate(F_),hexc('#4a4a4c'),rough=.5,metal=.8,bone=bone,name='chain').orient(); n=noise(p.v/K,.35); p.v=p.v*(1+0*n[:,None]); p.col=p.col*(1+.3*n)[:,None]; return p
def cloth():
    v=V*.75; P=[panel_sd(v,True).mesh('loinF','skirtF',RED,1,150,rough=.92,team=1.),panel_sd(v,False).mesh('loinB','skirtB',RED,1,150,rough=.92,team=1.)]
    g=torso_sd(3.,False); row=lambda a:np.interp(np.cos(a),[-1,-.4,.2,1],[512,516,520,548]); r=ring(g,row,5,c=(-20,0)); r=np.r_[r[:-1],r[:1]]; P.append(twist(r,8,'hips','sash',.035,700)); r2=ring(g,lambda a:row(a)+9+5*np.sin(a*2),4,c=(-20,0)); P.append(twist(np.r_[r2[:-1],r2[:1]],6,'hips','sash',.05,700))
    c=KN+A(13,0,-12); P.append(ball(c,19,'chest',RED,'knot',24,0,.9)); P[-1].team[:]=1
    for k,(n,ro,rt,of,ph) in enumerate((((.15,.80,.60),19,7.5,(2,-6,0),0),((.15,.80,.60),20,7.,(2,7,3),1),((.30,-.70,.65),20,7.5,(4,-5,-2),2),((.30,-.70,.65),20,7.,(4,8,-6),3),((.25,.05,1.),23,8,(0,0,13),4),((.95,.1,.2),23,7,(2,0,0),5))):      # bands of cloth wound over each other
        n=nrm(A(*n)); a=nrm(np.cross(n,A(1,.1,.2) if abs(n[0])<.9 else A(0,1,0))); b=np.cross(n,a); t=np.linspace(0,2*np.pi,25); C=np.array([c+A(*of)+(a*np.cos(q)+b*np.sin(q))*ro for q in t]); P.append(twist(C,rt,'chest','knot',.012,260,40,.16))
    for i,(dy,ln,dx,wd) in enumerate(((-15,98,3,1.05),(13,108,-1,1.),(0,72,8,.95))):
        t=S3(c+A(-34,-48,-ln-24),c+A(34,48,4),v); x,y,z=t.off((slice(None),)*3,c); q=np.stack(np.broadcast_arrays(x*0,y,z),-1)[0]; u=-q[...,2]/ln; s=dx+4.2*np.sin(q[...,1]*.38+i+1.2*noise(q,.03,i))+2.*noise(q,.05,i+4); e=np.abs(q[...,1]-dy*np.clip(u*1.4,0,1)-3*noise(q,.03,i+7))-wd*np.interp(u,[0,.15,.5,.8,1.08],[8,14,19,17,4])+ragged(q,.05,70+i,12)*np.clip(u*1.6-.2,0,1); t.d=np.maximum(np.abs(x-s[None])*.7-1.9,np.maximum(e*.6,(-ln-14-z)*.7)).astype(F); P.append(t.mesh('tail','chest',RED,1,80,rough=.92,team=1.))
    return P
# ---------------- iron
def dent(P,a=1.,s=0): n=fbm(P,.035,4,s); return a*(1.5*n+1.1*np.clip(noise(P,.11,s+3),-.1,1)-1.4*np.exp(-(noise(P,.06,s+7)/.10)**2)*.6+.5*noise(P,.4,s+5))
def anvil_sd(vox):
    up=nrm(A(.36,-.34,.87)); lat=nrm(A(0,1,0)-up*up[1]); fw=np.cross(lat,up); R=np.stack([fw,lat,up],1); B=p3(632,72,328); T=p3(602,122,202); H_=float(np.linalg.norm(T-B)); o=B; tilt=(T-B)-up*((T-B)@up); g=S3(np.minimum(B,T)-A(140,140,90),np.maximum(B,T)+A(140,140,150),vox)
    at=lambda t,f,l,u=0:o+up*(H_*t+u)+tilt*t+fw*f+lat*l
    def sh(P):
        q=P-o; u=q@up; t=np.clip(u/H_,-.3,1.3); c=q-tilt*t[:,None]; f=c@fw; l=c@lat; tt=[-.16,-.02,.09,.13,.24,.36,.48,.60,.72,.82,.90,.96,1.01,1.06]; hf=np.interp(t,tt,[50,56,55,47,36,30,28,29,34,41,49,57,64,65]); hl=np.interp(t,tt,[55,62,60,51,39,33,31,33,41,53,68,85,100,102]); hl=hl-7*sst(0,60,f)*sst(.7,.95,t)
        n1=3*fbm(P,.022,3,6); a=np.abs(f)-hf-n1; b=np.abs(l)-hl-n1; e=np.maximum(u-H_*1.05-2*fbm(P,.03,3,8),-H_*.16-u); s_=lambda p,q_,k:np.logaddexp(p/k,q_/k)*k; d=s_(s_(a,b,1.6),e/.8,1.6)
        ch=np.maximum(np.abs(f)-hf,-99)+np.abs(l)-hl+9+8*noise(P,.03,14); return np.maximum(d,ch*.6)*.72      # chipped corners
    x,y,z=np.meshgrid(*g.ax,indexing='ij'); P=np.stack([x,y,z],-1).reshape(-1,3); g.d=np.concatenate([sh(P[k:k+2000000]) for k in range(0,len(P),2000000)]).reshape(g.n).astype(F); del P,x,y,z
    for t,f,l,r in((.02,1,-26,11),(.05,1,20,12),(.30,1,30,8),(.03,0,-60,10)):
        d=fw if f else lat; c=at(t,46 if f else 0,l if f else l); g.cap(c-d*40,c+d*40,r,r,2,op='-')
    g.bx(at(1.05,-6,34),(9,22,16),2,R,1,op='-'); g.cap(at(1.05,-30,-30,4),at(1.05,-30,-30,-14),7,7,2,op='-'); g.cap(at(1.0,-70,-96,20),at(.8,-86,-70,-10),20,26,5,op='-'); g.cap(at(1.0,66,104,25),at(.8,86,96,-20),18,20,4,op='-'); g.cap(at(.1,66,62,20),at(-.1,70,56,-20),16,18,4,op='-')
    g.band(lambda P:dent(P,1.15,2),7); return g
def plate_sd(vox):
    b=torso_sd(max(vox*1.3,2.),False); g=S3((-105,-15,235),(170,150,445),vox); I=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1).reshape(-1,3); d=map_coordinates(b.d,((I-b.lo)/b.vox).T,order=1,mode='nearest').reshape(g.n)
    from scipy.ndimage import gaussian_filter; d=gaussian_filter(d,3.5/vox); g.d=(np.abs(d-F(13))-F(4.6)).astype(F); hs=[]
    def m(P):
        x,y,z=P.T; r=805-z; f=y+CF; s=745-x; lo=np.interp(s,[590,650,700,760,850],[545,520,502,494,480]); hi=np.interp(s,[590,650,700,760,850],[418,402,392,384,376]); e=np.maximum(np.maximum(r-lo,hi-r),np.maximum(np.where(x>20,272-f,-99),s-832)); return e+4*fbm(P,.05,4,5)+3*np.clip(noise(P,.09,6)*2,-.3,1)
    g.cut(m); q=[]
    pts=[(1,312,466,11),(1,331,449,8),(1,331,494,11.5),(1,311,508,6),(1,297,491,5),(1,322,425,6),(1,350,470,7),(0,628,456,9),(0,642,430,8),(0,802,443,13),(0,770,418,8),(0,795,400,8),(0,775,460,6),(0,725,440,8),(0,690,470,9),(0,820,470,7)]
    for k,a,r,R_ in pts:
        z=805-r
        if k: o=A(200,a-CF,z); D=A(-1,0,0)
        else: o=A(745-a,190,z); D=A(0,-1,0)
        for _ in range(80): o=o+D*max(min(float(b.at(o[None])[0])-13,6),.0)
        n=b.grad(o[None],4)[0]; g.cap(o-n*16,o+n*16,R_,R_,2.5,op='-'); q.append((o,n))
    rv=[]
    for k,a,r in((1,280,533),(1,345,520),(1,284,440),(1,352,428),(0,815,478),(0,760,480),(0,640,500),(0,822,398),(0,745,398)):
        z=805-r; o,D=(A(200,a-CF,z),A(-1,0,0)) if k else (A(745-a,190,z),A(0,-1,0))
        for _ in range(80): o=o+D*max(min(float(b.at(o[None])[0])-17,6),0.)
        rv.append((o,b.grad(o[None],4)[0]))
    g.band(lambda P:dent(P,.45,4),6); return g,rv,b
def rivet(c,n,r,bone): p=ball((0,0,0),r,bone,STEEL,'rivet',9); u=nrm(np.cross(n,A(.3,.2,1))); v=p.v/K; v[:,0]*=.6; p.v=(c+v@np.stack([n,u,np.cross(n,u)]))*K; return p
def iron():
    P=[]; a=anvil_sd(V*.9).mesh('anvil','chest',IRON,1,1,rough=.72,metal=.6); P.append(a); g,rv,b=plate_sd(V*.7); P.append(g.mesh('plate','chest',IRON,1,1,rough=.7,metal=.6)); P+= [rivet(c,n,5,'chest') for c,n in rv]
    P.append(chain(b.snap(np.array([p3(690,150,392),p3(630,172,412),p3(605,200,436),p3(590,226,450),p3(585,238,452)]),7),'chest',seed=1))
    q=ring(b,lambda a:np.interp(a,[1.9,3.3],[468,512]),6,60,(-20,0),2.0,3.25); P.append(chain(q,'spine',seed=2)); q=ring(b,lambda a:np.interp(a,[.7,1.3,2.4],[548,528,510]),13,60,(-20,0),.75,2.35); P.append(chain(q,'hips',seed=3))
    g,_,_=arm_sd(True,3.,False)
    def wrap(r0,tilt,r1,ph,n=80):
        a=np.linspace(0,2*np.pi*r1,n); out=[]
        for q in a:
            z=805-(r0+tilt*np.cos(q-ph)+q/6.28*5); t=np.clip((z-(805-452))/((805-585)-(805-452)),0,1); c=lerp(p3(697,412,452),p3(653,434,585),t); c[2]=z; r=90.; D=A(np.cos(q),np.sin(q),0)
            for _ in range(40): r-=np.clip(float(g.at((c+D*r)[None])[0])-6,-6,8)*.75
            out.append(c+D*r)
        return np.array(out)
    P.append(chain(wrap(530,-15,1.0,0),'foreL',step=20,seed=4,l=14.5,w=8.4,r=4.1)); w=wrap(578,-10,1.02,.3); P.append(chain(w,'foreL',step=20,seed=5,l=14.5,w=8.4,r=4.1)); e=p3(690,392,590); P.append(chain(g.snap(np.array([e,e+A(0,-2,-16),e+A(2,-3,-38)]),6),'foreL',step=19,seed=6))
    return P
# ---------------- weapons, built on the sheet and then put into the hands
def poly2(pts,n=700,box=(1405,90,1672,820)):
    im=Image.new('L',((box[2]-box[0])*3,(box[3]-box[1])*3),0); ImageDraw.Draw(im).polygon([((x-box[0])*3,(y-box[1])*3) for x,y in pts],fill=255); m=np.asarray(im)>127; return ((distance_transform_edt(~m)-distance_transform_edt(m))/3).astype(F)
def flat_sd(vox,pts,th,box,holes=(),edge=None,bow=None):
    """plate in the sheet plane: u = sheet x, v = -sheet y, w = thickness"""
    S_=poly2(pts); g=S3((box[0],-box[3],-26),(box[2],-box[1],26),vox); u,v,w=g.off((slice(None),)*3,(0,0,0)); U,V2=np.meshgrid(g.ax[0],g.ax[1],indexing='ij'); d2=map_coordinates(S_,[(-V2-90)*3,(U-1405)*3],order=1,mode='nearest')
    for h in holes: d2=np.maximum(d2,-(np.hypot(U-h[0],-V2-h[1])-h[2]) if len(h)==3 else -h[0](U,-V2))
    T=th if edge is None else edge(U,-V2,d2); w0=0 if bow is None else bow(U,-V2); a=np.abs(w-np.broadcast_to(w0,U.shape)[...,None])-np.broadcast_to(T,U.shape)[...,None]; b=np.broadcast_to(d2[...,None],a.shape); q=np.maximum(a,b); g.d=np.where((a>-3)&(b>-3),np.sqrt(np.maximum(a+3,0)**2+np.maximum(b+3,0)**2)-3,q).astype(F); return g
AXE=[(1497,118),(1530,125),(1560,127),(1590,120),(1613,108),(1618,140),(1622,180),(1620,225),(1614,258),(1604,266),(1598,262),(1592,268),(1583,258),(1570,240),(1555,222),(1535,206),(1515,196),(1494,198)]
SHD=[(1428,500),(1450,478),(1475,462),(1520,447),(1566,436),(1600,440),(1628,437),(1650,447),(1656,462),(1655,490),(1660,505),(1655,518),(1646,528),(1644,545),(1650,565),(1658,590),(1658,620),(1646,665),(1630,710),(1610,755),(1585,778),(1555,790),(1530,808),(1515,800),(1495,785),(1478,765),(1470,735),(1452,712),(1440,690),(1430,660),(1424,620),(1420,575),(1421,530)]
def star(U,Y):
    x,y=(U-1601)/1.,(Y-545)/1.; a=np.arctan2(y,x); r=np.hypot(x,y); s=np.full(U.shape,-99.)
    for an,l in((-90,40),(90,40),(-4,34),(176,38),(42,24),(130,26),(-48,16),(-132,14)): t=np.radians(an); p=x*np.cos(t)+y*np.sin(t); q=np.abs(-x*np.sin(t)+y*np.cos(t)); s=np.maximum(s,np.where(p>-2,6.5*(1-p/l)-q,-99))
    return -s
def axe():
    v=V*.6; e=lambda U,Y,d:np.where(True,np.interp(U,[1490,1520,1590,1624],[13,8,5.5,.8]),0); g=flat_sd(v,AXE,0,(1480,95,1632,365),((1608,185,4),),e)
    for x,y0,l,r in((1536,205,34,5),(1563,226,50,5),(1587,255,92,5),(1603,262,46,4)):
        g.cap((x-1,-y0+10,0),(x,-(y0+l*.6),0),r*1.15,r*.62,7); g.ell((x,-(y0+l-4),0),(r*.85,r*1.7,r*.85),4)
    g.band(lambda P:dent(P,.75,9)*np.interp(P[:,0],[1590,1615],[1,.25]),6); B=g.mesh('axeblade','itemR',IRON,1,1,rough=.6,metal=.6)
    g=S3((1428,-172,-34),(1510,-90,34),v); g.bx((1468,-130,0),(29,28,25),1,rot('z',-6),5); g.bx((1492,-150,0),(12,20,17),6,None,4); g.ell((1486,-128,26),(6,9,5),3,op='-'); g.band(lambda P:dent(P,1.,12),6); H_=g.mesh('axehead','itemR',IRON,1,1,rough=.7,metal=.6)
    g=S3((1440,-425,-30),(1510,-140,30),v); g.cap((1473,-150,0),(1473,-385,0),16,15,2); g.ell((1477,-402,0),(22,16,18),10); g.band(lambda P:1.2*noise(P*[1,.12,1],.12,3)+.5*noise(P*[1,.1,1],.4,5),7); S=g.mesh('haft','itemR',hexc('#3a2f24'),1,1,rough=.8)
    out=[B,H_,S]
    for y,r,t in((242,20,8),(300,20,9)): out.append(tube(np.array([[1473+20.5*np.cos(a),-y+3*np.sin(a),19*np.sin(a)] for a in np.linspace(0,2*np.pi,50)])*K,4.6*K,n=60,m=12,raw=True,flat=1.5,col=hexc('#3b3026'),rough=.8,bone='itemR',name='strap'))
    for a0,a1 in((254,288),(312,356)): th=np.linspace(0,2*np.pi*4.3,200); out.append(twist(np.stack([1473+18.5*np.cos(th),-np.linspace(a0,a1,200)+3*np.sin(th*1.3),17.5*np.sin(th)],-1),6.6,'itemR','wrap',.03,600,14,.3))
    for i,(x,l) in enumerate(((1452,74),(1460,58),(1449,60))): out.append(twist([(x+4,-350,10),(x,-372,13),(x-2,-350-l*.8,12),(x-1,-350-l,11)],[5,5.5,3.5,.6],'itemR','wrap',.04,70,12,.35))
    return out
def shield():
    v=V*.72; bow=lambda U,Y:10-((U-1535)/118)**2*16-((Y-620)/190)**2*7; hs=[(1568,507,6),(1639,470,5),(1563,581,10),(1627,577,5),(1475,635,6),(1584,651,9),(1622,651,6),(1563,684,9),(1599,683,6),(1585,709,6.5),(1565,729,5.5),(1590,583,3),(star,)]
    g=flat_sd(v,SHD,4.6,(1408,425,1672,815),hs,None,bow); g.band(lambda P:dent(P,.9,15),6); out=[g.mesh('shield','itemL',IRON,1,1,rough=.72,metal=.6)]
    def strip(p,h,seed):
        g=flat_sd(v*.95,p,4.2,(1405,425,1672,815),(),None,lambda U,Y:bow(U,Y)+7.); g.band(lambda P:dent(P,.6,seed),5); out.append(g.mesh('strip','itemL',IRON*1.15,1,1,rough=.65,metal=.65))
        for x,y,r in h: out.append(rivet(A(x,-y,bow(x,y)+11),A(0,0,1),r,'itemL'))
    strip([(1496,474),(1519,466),(1520,800),(1512,798),(1494,776)],[(1507,491,5.5),(1507,547,5.5),(1507,605,5.5),(1507,662,5.5),(1506,718,5.5),(1505,772,5.5)],20)
    strip([(1522,612),(1658,596),(1661,620),(1523,637)],[(1533,626,5.5),(1607,615,5.5),(1650,611,5.5)],21); strip([(1416,520),(1430,497),(1474,456),(1500,452),(1568,430),(1572,455),(1500,480),(1450,512),(1438,530),(1436,578),(1414,576)],[(1434,506,6),(1483,472,6),(1553,447,6),(1423,560,5.5)],22); strip([(1470,740),(1482,738),(1492,752),(1489,764),(1474,758)],[(1482,748,4.5)],23); strip([(1420,630),(1434,622),(1444,634),(1438,650),(1424,648)],[(1431,636,6)],24)
    g=S3((1500,-685,-62),(1580,-515,16),v); g.cap((1540,-535,-40),(1540,-665,-40),12.5,12.5,1)
    for y in(530,670): g.bx((1540,-y,-40),(17,11,16),2,None,3); g.cap((1540,-y,-34),(1540,-y,4),10,12,3); g.bx((1540,-y,3),(26,20,4),3,None,2)
    g.band(lambda P:dent(P,.6,31),5); out.append(g.mesh('griff','itemL',IRON*1.1,1,1,rough=.62,metal=.6)); out.append(twist([(1540+15*np.cos(a),-575-50*a/22,-40+15*np.sin(a)) for a in np.linspace(0,22,120)],5.5,'itemL','strap',0,500,12,.06)); out[-1].col[:]=hexc('#3b3026'); out[-1].team[:]=0
    return out
def place(P,U_,V_,W_,o,at): 
    """sheet axes u,v,w -> figure; sheet point o lands on at"""
    R=np.stack([U_,V_,W_],1)
    for p in P: p.v=((p.v/K-o)@R.T+at)*K; (np.linalg.det(R)<0) and setattr(p,'f',p.f[:,::-1])
    return P
# ---------------- hair
def strands(R,D,L,r,bend,bone,name,sides=3,seg=5,seed=0,col=HAIR,wmin=.5):
    """R roots, D directions, L lengths, bend = added offset at the tip (all px)"""
    n=len(R); rg=np.random.default_rng(seed); D=nrm(D); t=np.linspace(0,1,seg+1)[None,:,None]; C=R[:,None]+D[:,None]*L[:,None,None]*t+bend[:,None]*L[:,None,None]*t**2; T=nrm(np.gradient(C,axis=1)); q=rg.normal(size=(n,3)); X=nrm(np.cross(T,q[:,None]+0*T)); Y=np.cross(T,X); rr=(np.broadcast_to(r,(n,))[:,None]*(np.array([.75,1.,.92,.72,.42,.06]) if seg==5 else np.interp(t[0,:,0],[0,.2,.4,.6,.8,1],[.75,1.,.92,.72,.42,.06])))
    a=np.linspace(0,2*np.pi,sides,endpoint=False); W=C[:,:,None]+X[:,:,None]*(np.cos(a)*1.0)[None,None,:,None]*rr[:,:,None,None]+Y[:,:,None]*(np.sin(a)*wmin)[None,None,:,None]*rr[:,:,None,None]; N=seg+1; f=grid_f(N,sides,False,True); f=(f[None]+np.arange(n)[:,None,None]*N*sides).reshape(-1,4); tone=np.repeat(rg.uniform(.6,1.5,n),N*sides); tt=np.tile(np.repeat(t[0,:,0],sides),n)
    p=Part(W.reshape(-1,3)*K,f,col,rough=.75,bone=bone,name=name); p.col=p.col*(tone*(.55+.9*tt))[:,None]; p.f=np.concatenate([p.f]); p.t=tt; vol=np.einsum('ij,ij->i',p.v[f[:,0]]-np.repeat(C.mean(1),N*sides//sides*sides,0)[f[:,0]]*K,np.cross(p.v[f[:,1]]-p.v[f[:,0]],p.v[f[:,2]]-p.v[f[:,0]])).sum(); p.f=p.f if vol>0 else p.f[:,::-1]; return p
CR=np.array([(494,304,9),(501,291,20),(516,272,32),(536,256,42),(562,238,48),(600,208,52),(640,182,52),(680,166,46),(720,160,37),(760,172,27),(800,194,18),(842,242,12),(874,306,9),(889,370,7),(892,428,6),(882,484,5),(868,530,4)],float)
def lift(R,N,m):
    """push roots outwards along N until they sit on the red cloth"""
    from scipy.spatial import cKDTree
    try: C=pickle.load(open('cache/cape.pkl','rb'))[0].v/K
    except Exception: return R
    C=C[(np.abs(C[:,1])<70)&(C[:,0]<120)]; R=R.copy(); T=cKDTree(C)
    for i in np.nonzero(m)[0]:
        j=T.query_ball_point(R[i],55); q=C[j]-R[i]; h=q@N[i]; p=np.linalg.norm(q-h[:,None]*N[i],axis=1)<7
        if p.any(): R[i]+=N[i]*max(h[p].max()-2.5,0)
    return R
def hair():
    rg=np.random.default_rng(5); P=[]
    for lay,(n,l0,r0) in enumerate(((1300,45,3.1),(900,32,2.7))):
        t=rg.beta(1.,1.35,n)*.97; i=t*(len(CR)-1); c=np.stack([np.interp(i,np.arange(len(CR)),CR[:,k]) for k in range(3)],-1); j=np.clip(rg.normal(0,.55,n),-1.15,1.15); y=j*c[:,2]; e=np.interp(i,np.arange(len(CR)),np.r_[[4]*5,[2]*12]); d=np.stack([np.interp(np.clip(i+q,0,16),np.arange(17),CR[:,0]) for q in(.4,-.4)],0); d2=np.stack([np.interp(np.clip(i+q,0,16),np.arange(17),CR[:,1]) for q in(.4,-.4)],0); T=nrm(np.stack([-(d[0]-d[1]),0*i,-(d2[0]-d2[1])],-1)); N=nrm(np.stack([-T[:,2]*-1*-1,0*i,T[:,0]],-1)); N=np.where((N[:,2:]*0+np.sum(N*np.stack([745-c[:,0]-20,0*i,805-c[:,1]-430],-1),1)[:,None])<0,-N,N)
        R=np.stack([745-c[:,0],y+4*(i<5),805-c[:,1]-(j**2)*c[:,2]*.42],-1)-N*4; R=lift(R,N,i>5.2); L=l0*np.interp(i,[0,2,5,9,13,16],[.62,.85,1.15,.98,.72,.6])*rg.uniform(.7,1.25,n); D=N*np.interp(i,[0,4,8,13,16],[.70,.62,.58,.48,.35])[:,None]+T*np.interp(i,[0,4,16],[.95,.9,.9])[:,None]+np.stack([0*i,j*.55+rg.normal(0,.13,n),rg.normal(0,.12,n)],-1); B=T*.30+A(0,0,-.12)+rg.normal(0,.13,(n,3))
        h=i<4.6; p=[strands(R[m],D[m],L[m],r0*rg.uniform(.7,1.3,m.sum()),B[m],b,'mane',3,5,lay*7+k) for k,(m,b) in enumerate(((h,'head'),(~h,'chest')))]; P+=p
    # beard and cheeks
    n=800; s=rg.choice([-1,1],n); u=rg.uniform(0,1,n); a=rg.uniform(0,1,n); R=np.stack([lerp(486,578,u),s*np.interp(u,[0,.3,1],[10,34,48])*np.where(a<.45,rg.uniform(.05,1,n),1.),np.where(a<.45,403-4*u,lerp(400,322,rg.uniform(0,1,n)**1.4*np.clip((u-.35)*1.8,0,1)))],-1); g=head_sd(2.,False); R=np.stack([745-R[:,0],HC+R[:,1],805-R[:,2]],-1); R=g.snap(R,-2.); N=g.grad(R); D=N*.35+np.stack([-.45-.2*u,s*.12,-.9+.15*u],-1)+rg.normal(0,.13,(n,3)); P.append(strands(R,D,rg.uniform(10,30,n)*(1.05-.2*u),1.9*rg.uniform(.7,1.3,n),np.tile(A(-.12,0,-.22),(n,1))+rg.normal(0,.16,(n,3)),'jaw','beard',3,5,31))
    return P
def body(): g=torso_sd(V); return [g.mesh('body','chest',SKIN,1,1,rough=.62)]
def arms():
    r=[]
    for L in(True,False): g,_,_=arm_sd(L,V*.8); r.append(g.mesh('arm','arm'+'RL'[L],SKIN,1,1,rough=.62))
    return r
def fur():
    rg=np.random.default_rng(9); P=[]
    for L in(True,False):
        g,_,w=arm_sd(L,2.5,False); s=1 if L else -1; n=800; z=w[2]+rg.uniform(-10,215,n); k=(z-w[2])/170; c=w+np.stack([k*55*(1 if not L else .9)*-1,s*-k*24,z-w[2]],-1); a=rg.normal(-.12,.40,n); R=g.snap(c+np.stack([-np.sin(a)*55,s*np.cos(a)*55,0*a],-1),-1.); N=g.grad(R); D=N*.26+np.tile(A(-.12,0,-1.),(n,1))+rg.normal(0,.15,(n,3)); up=z>g.lo[2]+0; f=z<J['fore'+'RL'[L]][2]
        for m,b in((f,'fore'),(~f,'arm')): P.append(strands(R[m],D[m],rg.uniform(9,19,m.sum()),.95*rg.uniform(.7,1.4,m.sum()),np.tile(A(0,0,-.12),(m.sum(),1)),b+'RL'[L],'fur',3,3,40+L,hexc('#34351f')))
    return P
GROUPS=dict(cape=lambda:[cape_sd(V*.75).mesh('cape','chest',RED,1,400,rough=.92,team=1.)],cape2=lambda:[cape_sd(V*.8,1).mesh('cape','chest',RED,1,400,rough=.92,team=1.)],body=body,arms=arms,claws=claws,head=lambda:[head_sd(V*.42).mesh('head','head',SKIN,1,1,rough=.6)],face=face_bits,cloth=cloth,iron=iron,axe=axe,shield=shield,hair=hair,fur=fur)
def gripR(): w=p3(585,42,632); return w+A(5,20,-90)          # haft runs forwards through the curled fingers
def gripL(): w=p3(642,437,632); return w+A(5,-20,-90)
def load(which=None):
    out=[]
    for k in(which or GROUPS): out+=pickle.load(open(f'cache/{k}.pkl','rb'))
    return out
if __name__=='__main__':
    os.makedirs('cache',exist_ok=True); import time
    from multiprocessing import get_context
    todo=sys.argv[1:] or list(GROUPS)
    def run(k):
        t=time.time(); P=GROUPS[k]()
        if k=='axe': P=place(P,A(0,0,-1.),A(1.,0,0),A(0,-1.,0),A(1473,-300,0),gripR())
        if k=='shield': P=place(P,A(0,1.,0),A(1.,0,0),A(0,0,-1.),A(1540,-600,-40),gripL())
        pickle.dump(P,open(f'cache/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
    import __main__; __main__.run=run
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,todo,1)
