"""Varga, huntress of the Dunefang, after bilder/v6/dritte-helden/ergebnis/dunefang-varga-modellblatt-b.png, built in the stance of the sheet.
Measures are sheet pixels (1 px = 6 mm): X forward, Y her left, Z up. pc(side px, sideways, sheet row).
python varga.py [group ...] builds and caches the groups. V = volume step in pixels (preview 1.6, final .8)"""
import sys,os,pickle,time,numpy as np,cv2
from sv import *
from scipy.ndimage import map_coordinates,gaussian_filter
V=float(os.environ.get('V','1.6')); CACHE=os.environ.get('VCACHE','/root/v/cache'); SHEET='/root/v/ref/sheet.png'
FUR=hexc('#8a705d'); SKIN=hexc('#6f5645'); CLAW=hexc('#2c2724'); BONE=hexc('#b3a288'); LEATH=hexc('#4a2f22'); RED=hexc('#7a3c29'); GOLD=np.array([.27]*3); IRON=hexc('#5b3d2d'); ROPE=hexc('#7d614c'); IVORY=hexc('#b89b6c')
J=dict(hips=pc(785,0,240),spine=pc(768,0,213),chest=pc(742,0,178),neck=pc(706,0,143),head=pc(664,0,131),jaw=pc(640,0,150),
 armL=pc(735,52,150),foreL=pc(822,94,203),handL=pc(842,110,266),clawL=pc(843,114,290),armR=pc(724,-52,154),foreR=pc(672,-96,232),handR=pc(600,-122,237),clawR=pc(574,-133,236),
 thighL=pc(788,32,250),shinL=pc(846,74,332),footL=pc(948,92,352),toesL=pc(924,100,432),thighR=pc(782,-32,248),shinR=pc(664,-80,283),footR=pc(733,-104,368),toesR=pc(658,-124,430),
 tail1=pc(812,0,256),tail2=pc(846,0,330),capeA=pc(772,0,124),capeB=pc(846,0,188),skirtF=pc(752,0,246),skirtB=pc(818,0,246),earL=pc(646,18,112),earR=pc(640,-18,112),
 net1=pc(792,78,142),net2=pc(880,106,222),net3=pc(965,126,330),net4=pc(1060,140,428),net5=pc(1175,150,434),net6=pc(1290,152,436))
NETTIP=pc(1405,156,438)
GR=pc(572,-133,236); GL=pc(843,114,290)           # middle of the grips
SDIR=nrm(pc(576,-120,20)-pc(570,-143,430))         # spear, upwards
SBOT=GR-SDIR*193; SLEN=430.
U=nrm(A(.62,0,.78)); W_=nrm(A(.78,0,-.62))         # along the trunk (up), towards the belly
def lean(a,b): return a+(b-a)
def torso_sd(vox,fine=True,m=9.):
    g=S3((-115,-85,120),(150,85,345),vox,m=m); R=np.stack([W_,A(0,1,0),U],1)
    g.ell(pc(745,0,174),(38,36,56),1,R); g.ell(pc(722,0,146),(27,34,26),16,R); g.ell(pc(768,0,212),(20,24,34),14,R); g.ell(pc(788,0,242),(25,30,24),12)
    g.cap(pc(716,0,143),pc(660,0,132),25,20,14); 
    for s in(1,-1):
        a=J['arm'+'LR'[s<0]]; g.cap(pc(722,s*20,132),a,17,14.5,12); g.ell(pc(744,s*24,140),(16,12,28),9,rot('y',-30)); g.ell(pc(712,s*15,176),(12,16,18),9,R)   # shoulder, blade bone, breast muscle
        g.ell(pc(796,s*20,250),(22,16,21),12)
    if fine:
        def f(P):
            u=(P-pc(745,0,174))@U; w=(P-pc(745,0,174))@W_; ay=np.abs(P[:,1]); q=(u+.30*w-.006*(w-10)**2)/9.3+.06*noise(P,.05,3); side=sst(8,20,ay)*sst(-46,-34,u)*sst(26,8,u)*sst(-34,-20,w); r=5.2*side*(np.abs(np.sin(q*np.pi))**.55-.62)
            hol=-3.2*np.exp(-((u+50)/11)**2)*sst(6,16,ay)*sst(-24,0,w); ster=1.4*np.exp(-(ay/2.4)**2)*sst(12,24,w)*sst(-30,-10,u); bel=.9*np.sin(u/7.)*sst(8,18,w)*sst(16,9,ay)*sst(-40,-52,u); vert=1.8*np.abs(np.sin(u*np.pi/11))*np.exp(-(ay/4)**2)*sst(-10,-24,w)
            return r+hol-ster+bel+vert+tend(P,.5)
        g.band(f)
    return g
def tend(P,a=1.):      # sinews, loose skin
    q=P+np.stack([noise(P,.05,20),noise(P,.05,21),noise(P,.05,22)],-1)*6; n=noise(q@rot('x',31),.12,3); m=noise(q@rot('y',47),.23,9); return a*(-1.0*np.exp(-(n/.14)**2)-.6*np.exp(-(m/.16)**2)+.35*noise(P,.45,4))
def limb_frame(a,b,out): ax=nrm(b-a); o=nrm(out-ax*(ax@out)); return ax,o,np.cross(ax,o)
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; n='LR'[not L]; a,e,w=(J[k+n] for k in('arm','fore','hand')); P=np.array([a,e,w]); g=S3(P.min(0)-34,P.max(0)+34,vox,m=m); ax,o,f=limb_frame(a,e,A(0,s,.3)); bx,p,q=limb_frame(e,w,A(0,s,0))
    g.limb([(a-ax*3,16.5,16.5),(lerp(a,e,.3),14.5,14),(lerp(a,e,.72),11.8,11.5),(e,10,9.6),(lerp(e,w,.25),10.8,10.8),(lerp(e,w,.7),7.4,7.6),(w+bx*6,6.4,7.)],7)
    g.ell(lerp(a,e,.1)+o*4,(12,11,15),7); u=e-lerp(a,w,.5); u=nrm(u-ax*(u@ax)); g.ell(e+u*3.2,(5.6,5.6,6),4); g.cap(lerp(a,e,.2)-u*4,lerp(a,e,.8)-u*3.5,7,4,5); g.cap(lerp(a,e,.15)+u*4,lerp(a,e,.85)+u*4,6.5,3.4,4); g.cap(lerp(e,w,.05)+o*3,lerp(e,w,.6)+o*3,6,3,4)
    if fine:
        def musk(P):      # long furrows between the muscles, sinews over the elbow
            z=0
            for c,d,x,y,L_,ph in((a,ax,o,f,np.linalg.norm(e-a),((.55,.5),(2.35,-.55),(-1.7,.45),(-.55,.35))),(e,bx,p,q,np.linalg.norm(w-e),((.2,.8),(1.6,.7),(2.9,.6),(-1.4,.8)))):
                t=(P-c)@d/L_; u_=(P-c)@x; v_=(P-c)@y; r_=np.hypot(u_,v_); h=np.arctan2(v_,u_)+.25*noise(P,.05,51); win=sst(.02,.22,t)*sst(1.02,.80,t)
                for p0,tw in ph: k=np.angle(np.exp(1j*(h-p0-tw*(t-.5)*2)))*r_; z=z+win*(-2.5*np.exp(-(k/2.3)**2)+1.0*np.exp(-((np.abs(k)-5.4)/2.8)**2))
            return z
        g.band(lambda P:tend(P,.42)+musk(P)+.35*np.abs(noise((P-a)@np.stack([ax*.12,o,f],1),.22,7))-.15,7)
    return g
def fist(C,u,w,s,n0,vox):
    """closed hand: C middle of the grip, u towards the thumb, w wrist, n0 side of the knuckles, s size (Rauk's hand scaled)"""
    C0=C; w=(w-C)/s; C=A(0,0,0); u=nrm(u); up=nrm(w-u*(w@u)); n=np.cross(u,up); n=n*np.sign(n@n0); c=lambda a,r,al:u*al+(up*np.cos(np.radians(a))+n*np.sin(np.radians(a)))*r; T=[]
    g=S3((-95,-95,-95),(95,95,95),vox/s); g.cap(np.clip(w,-88,88),up*30+n*10,17,24,12); g.ell(up*25+n*17,(24,24,25),12)
    for al in(-24,-8,8,24): g.cap(up*32+n*14+u*al*.8,c(58,34,al),13,11.5,7)
    for i,al in enumerate((-29,-10,9.5,28)):
        k=1-.06*abs(i-1.3); q=[c(58,37,al),c(110,31*k,al*1.02),c(178,28*k,al*1.02),c(240,26*k,al)]; r=[12,10.6,10,8.8]
        for j in range(3): g.cap(q[j],q[j+1],r[j],r[j+1],2.2)
        g.cap(up*42+u*al*.4,q[0]+up*8,3.2,4.6,3.5)
        for j,rr in((0,13.2),(1,11.6),(2,10.4)): g.ell(q[j],(rr,)*3,2.5)
        d=nrm(c(262,24,al)-c(236,25,al)); T.append((q[3]+d*4,d,up*.25,19,6.6))
    t=[up*26+u*22-n*2,c(-32,31,37),c(-78,28,30)]; g.cap(t[0],t[1],15,12,8); g.ell(t[1],(13.5,)*3,3); g.cap(t[1],t[2],11.5,9.5,3); d=nrm(t[2]-t[1]); T.append((t[2]+d*4,d,n*.3,20,7.2))
    from rauk import skin; g.band(lambda P:skin(P,.4)+.5*noise(P,.10,9)); return g,T
def claw(b,d,bend,l,r,bone,n=16):
    t=np.linspace(0,1,n)[:,None]; C=b+d*l*t+np.asarray(bend)*l*.55*t**2; p=tube(C*K,lambda t:r*K*np.sqrt(np.clip(1-t**2.1,.004,1)),n=36,m=16,flat=.8,col=CLAW,rough=.35,bone=bone,name='claw'); p.col=p.col*(.7+1.3*p.t**2)[:,None]; return p
YAW={'L':16,'R':-10}
def leg_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; n='LR'[not L]; h,k,a,b=(J[x+n] for x in('thigh','shin','foot','toes')); P=np.array([h,k,a,b]); lo=P.min(0)-44; lo[2]=-6; g=S3(lo,P.max(0)+46,vox,m=m); f=A(np.cos(np.radians(YAW[n])),np.sin(np.radians(YAW[n])),0); si=A(-f[1],f[0],0); ax,o,q=limb_frame(h,k,A(0,s,0)); bx,p,_=limb_frame(k,a,A(0,s,0)); fw=nrm(k-lerp(h,a,.5)); fw=nrm(fw-ax*(fw@ax)); bw=nrm(k-lerp(h,a,.5)); bw=nrm(bw-bx*(bw@bx))
    g.limb([(h+ax*2,24,20),(lerp(h,k,.35),21,19),(lerp(h,k,.7),16,15.5),(k,12.8,12.5),(lerp(k,a,.25),13.5,12.5),(lerp(k,a,.55),10.5,10),(lerp(k,a,.85),7.6,7.6),(a,8,7.6),(lerp(a,b,.35)+A(0,0,1),7.6,8.4),(lerp(a,b,.75)+A(0,0,3),8.4,11),(b+A(0,0,3),8.5,14)],8)
    g.ell(lerp(h,k,.35)-fw*7,(15,14,24),9,np.stack([fw,np.cross(ax,fw),ax],1)); g.ell(lerp(h,k,.4)+fw*5,(12,14,26),8,np.stack([fw,np.cross(ax,fw),ax],1)); g.ell(k+fw*4+bw*3,(8,8,9),5); g.ell(lerp(k,a,.25)-bw*5,(9,9,17),7,np.stack([bw,np.cross(bx,bw),bx],1)); g.ell(a-bw*-1+nrm(a-lerp(k,b,.5))*5,(6.5,6.5,7),4)      # hamstring, thigh, kneecap, calf, heel
    for i,(o_,l,r) in enumerate(((-17.5,20,6.6),(-6,27,7.2),(6,27,7.2),(17.5,20,6.6))):
        dr=nrm(f+si*o_*.016); q0=b+si*o_*.72+A(0,0,3); q1=b+si*o_*1.08+dr*l*.55+A(0,0,4.5); q2=q1+dr*l*.55-A(0,0,5.2); g.cap(q0,q1,r+.6,r,4); g.ell(q1+A(0,0,.6),(r+1.1,)*3,2); g.cap(q1,q2,r-.8,r-1.4,2); g.ell(q2+A(0,0,.6),(r-.4,)*3,1.5); g.cap(lerp(a,b,.7)+si*o_*.45+A(0,0,11),q1+A(0,0,r-1),1.2,1.8,2.5)
    g.ell(b-f*3-A(0,0,5),(10,13,5),4,np.stack([f,si,A(0,0,1)],1))
    if fine: g.band(lambda P:tend(P,.7)*np.clip(.35+(1-sst(60,130,P[:,2]))*.8,0,1))
    g.cut(lambda P:.8-P[:,2]); return g
def toeclaws(n):
    b=J['toes'+n]; f=A(np.cos(np.radians(YAW[n])),np.sin(np.radians(YAW[n])),0); si=A(-f[1],f[0],0); P=[]
    for o_,l,r in((-17.5,20,6.6),(-6,27,7.2),(6,27,7.2),(17.5,20,6.6)): dr=nrm(f+si*o_*.016); q1=b+si*o_*1.08+dr*l*.55+A(0,0,4.5); q2=q1+dr*(l*.55+3)-A(0,0,2.4); P.append(claw(q2,nrm(dr+A(0,0,.10)),A(0,0,-1.0),13.5,3.5,'toes'+n))
    return P
def fused(P): return P
SCARS=[(pc(752,66,152),pc(800,86,186),3.6),(pc(772,60,160),pc(790,80,180),2.6),(pc(690,-40,262),pc(712,-24,256),3.2),(pc(664,-92,300),pc(668,-90,318),3.4),(pc(690,-80,196),pc(684,-86,214),3.),(pc(846,84,322),pc(858,86,342),3.2),(pc(836,70,300),pc(822,60,285),3.)]
def scar(P):
    d=np.full(len(P),99.)
    for a,b,w in SCARS: u=b-a; t=np.clip((P-a)@u/(u@u),0,1); d=np.minimum(d,np.linalg.norm(P-a-t[:,None]*u,axis=1)/w+1.2*noise(P,.25,8))
    r=443-P[:,2]; sx=241+P[:,1]; fr=790-P[:,0]<735
    for (x0,y0),(x1,y1),w in(((190,243),(206,262),2.6),((186,250),(196,262),1.8),((292,272),(318,296),2.8),((300,268),(320,284),1.9),((181,196),(172,212),2.)): u=A(x1-x0,y1-y0); q=np.stack([sx-x0,r-y0],1); t=np.clip(q@u/(u@u),0,1); d=np.where(fr,np.minimum(d,np.linalg.norm(q-t[:,None]*u,axis=1)/w+1.2*noise(P,.25,8)),d)
    return d
def skincol(p):
    q=p.v/K; c=np.clip(p.curv(4)*3,-1,1); d=scar(q); k=1+.35*fbm(q,.07,4,2)+.18*noise(q,.6,3)+.45*np.clip(c,0,1)-.75*np.clip(-c,0,1); p.col=np.clip(lerp(p.col*k[:,None],hexc('#7c2a1e')*(1+.5*noise(q,.7,5))[:,None],np.clip(1.5-d,0,1)[:,None]*.9),.004,1); return p
def body():
    P=[]; n=lambda L:'LR'[not L]
    t=torso_sd(V)
    P.append(t.mesh('body','chest',FUR,1,1,rough=.85))
    for L in(True,False): P.append(leg_sd(L,V).mesh('leg','shin'+n(L),FUR,1,1,rough=.85)); P+=toeclaws(n(L)); P.append(arm_sd(L,V).mesh('arm','fore'+n(L),FUR,1,1,rough=.8))
    for m,C,u,nn,s in(('R',GR,SDIR,A(0,-1,0),.47),('L',GL,A(1,0,.12),A(0,1,0),.46)):
        g,T=fist(C,u,J['hand'+m],s,nn,V*.55); p=g.mesh('hand','hand'+m,SKIN,1,1,rough=.7); p.v=((p.v/K)*s+C)*K; P.append(p)
        for b,d,bd,l,r in T: P.append(claw(b*s+C,d,bd,l*s*1.1,r*s,'claw'+m))
    P.append(tube(np.array([pc(796,0,246),pc(812,0,256),pc(830,0,290),pc(848,0,334),pc(866,0,372),pc(884,0,402)])*K,lambda t:K*np.interp(t,[0,.15,.5,.8,1],[10,12,15,11,2]),n=150,m=40,col=FUR,rough=.85,bone='tail1',name='tail'))
    for p in P:
        if p.name in('body','leg','arm','hand','tail'): skincol(p)
    return P
# ---------------------------------------------------------------- head
HS=.765; HE=pc(615.5,0,142.5); RE=np.array([680-556.,0.,754-208.]); HR=rot('y',float(os.environ.get('HPITCH','-1')))
JAWC=np.array([680-592.,0.,754-243.])
def r2v0(v):      # Rauk's head pixels -> Varga: mouth less wide open, narrower, longer muzzle
    q=np.asarray(v,float).copy(); x=680-q[:,0]; r=754-q[:,2]; t=(x-522)/55; j=sst(-2.5,3,r-lerp(259,243,t))*(1-sst(577,606,x)); a=np.radians(-8)*j; d=q-JAWC; c,s=np.cos(a),np.sin(a); q=np.stack([JAWC[0]+c*d[:,0]+s*d[:,2],q[:,1],JAWC[2]-s*d[:,0]+c*d[:,2]],1)
    x=680-q[:,0]; r=754-q[:,2]; e=np.maximum(r-262,0); r=r-e*.42*sst(262,275,r); q[:,2]=754-r; y=q[:,1]*lerp(.93,.84,sst(580,535,x))*lerp(1,.80,sst(572,625,x))*lerp(1.,.68,sst(224,256,r)*sst(655,600,x)); r=np.where(x<526,226+(r-226)*lerp(.80,1.,sst(516,526,x)),r); q[:,2]=754-r; q=np.stack([q[:,0]+.06*np.clip(560-x,0,None),y,q[:,2]],1); o=(q-RE)@HR.T*HS; o[:,2]*=np.where(o[:,2]<0,.95,.84); return o+HE
_bend=None
def r2v(v):
    global _bend
    if _bend is None: import lm; _bend=lm.bend(r2v0)[0]
    q=r2v0(v); return q+_bend(q)
EARS={'L':(pc(645,18.5,115),pc(667,29,86),A(.62,.72,.2),14.5),'R':(pc(638,-18.5,114),pc(640,-30,80),A(.80,-.55,.2),14.5)}
def ear(n,vox):
    b,t,f,wd0=EARS[n]; ax=nrm(t-b); f=nrm(f-ax*(f@ax)); o=np.cross(ax,f); o=o*np.sign(o[1])*(1 if n=='L' else -1); R=np.stack([f,o,ax],1); g=S3(np.minimum(b,t)-24,np.maximum(b,t)+22,vox); b0=b-ax*7
    for q in np.linspace(0,1,24): wd=wd0*(1-q)**.72*(1+.55*q)+.7; c=lerp(b0,t,q)-f*3.4*q*(1-q)*2; g.ell(c,(max(wd*.5,1.1),wd*.92,3.4),3,R)
    for q in np.linspace(.16,.88,20): wd=(wd0-3.2)*(1-q)**.78*(1+.55*q); c=lerp(b0,t,q)-f*3.4*q*(1-q)*2+f*(wd*.55+1.5); g.ell(c,(wd*.60,wd*.74,3.),1.2,R,op='-')
    if n=='L':      # torn half away: the outer upper half is missing, ragged edge
        L_=np.linalg.norm(t-b); 
        def cut(P): u=(P-b)@ax/L_; w=(P-b)@o; return (w-(1.5-13*(u-.62)+4.*noise(P,.16,3)+2.6*noise(P,.42,5)))*sst(.22,.36,u)-40*(u<.22)
        g.cut(cut,12)
        g.cut(lambda P:-(np.linalg.norm((P-(lerp(b,t,.42)+o*8))*[1,1,1],axis=1)-3.6-1.5*noise(P,.3,8)),12)
    g.band(lambda P:.35*noise(P,.35,3)+.5*noise(P@R*[1,1,.2],.5,6),5); p=g.mesh('ear','ear'+n,FUR,1,1,rough=.85); q=p.v/K; inn=sst(.15,.55,p.normals()@f); p.col=lerp(FUR*.8,hexc('#4a2d25')*(1+.5*noise(q,.5,4))[:,None],inn[:,None])
    if n=='L': u=(q-b)@ax/np.linalg.norm(t-b); w=(q-b)@o; red=sst(-5.5,-1.,w-(1.5-13*(u-.62)))*sst(.2,.34,u); p.col=lerp(p.col,hexc('#7a2418')*(1+.6*noise(q,.6,6))[:,None],np.clip(red,0,1)[:,None])
    p.col=np.clip(p.col,.004,1); return p
def iris(p):
    """her right eye amber, the scarred left one ice blue and clouded; both with a dark pupil and a dark ring"""
    q=p.winkel; li=p.v[:,1].mean()>0; a,b,c,w=[hexc(x) for x in(('#1f5f8a','#58a9d2','#a6dcef','#4d5658') if li else ('#a8480a','#f0a01c','#ffd860','#7a5a34'))]; P0,I0=(.25,.62) if li else (.23,.62)
    t=np.clip((q-P0)/(I0-P0),0,1)[:,None]; f=np.clip(1+.30*np.sin(p.dreh*23+2*np.sin(p.dreh*7))+.16*np.sin(p.dreh*41+1),.5,1.5)[:,None]; k=np.where(t<.35,lerp(c,b,t/.35),lerp(b,a,(t-.35)/.65))*lerp(1,f,.8*np.minimum(t*3,1)); k=lerp(k,A(.004,.004,.005),sst(P0+.035,P0-.02,q)[:,None]*(.97 if li else 1)); k=lerp(k,A(.006,.005,.005),(sst(I0-.07,I0-.01,q))[:,None]); k=np.where((q>I0+.05)[:,None],w*np.clip(1.1-(q-I0)*.9,.12,1)[:,None],k); p.col=np.clip(k,.003,1); p.glow=sst(P0-.01,P0+.04,q)*sst(I0-.01,I0-.07,q)
def head():
    import rkopf as rk; P=[]; rk.FUR=FUR; h=rk.head_col(rk.head_sd(V*.45/HS*.9).mesh('head','head',FUR,1,1,rough=.8)); h.raw=h.v/.0041; P.append(h)
    import malblatt as MB; q_=r2v(h.raw); h_=Part(q_*K,h.f,h.col); c_,t_=MB.kopf(q_,h_.normals()); ra=h.raw; de=np.hypot((680-ra[:,0]-558)/1.35,np.hypot(np.abs(ra[:,1])-20,754-ra[:,2]-205)); t_=t_*sst(11,19,de); h.col=np.clip(lerp(h.col,c_*1.2,(t_*.8*(1-h.inner))[:,None]),.004,1)
    for p in rk.bits(): p.raw=p.v/.0041; P.append(p)
    for p in P:
        if 'eye' in p.name: iris(p)
        p.v=r2v(p.raw)*K
    return P+[ear('L',V*.38),ear('R',V*.38)]
# ---------------------------------------------------------------- cloth
def _cl(P,n):
    from scipy.interpolate import CubicSpline
    Q=np.r_[P,P[:1]]; return CubicSpline(np.linspace(0,1,len(Q)),Q,bc_type='periodic')(np.linspace(0,1,n,endpoint=False))
def clothcol(p,seed,a=1.):
    q=p.v/K; c=np.clip(p.curv(5)*3.,-1,1); st=noise(q,.9,seed)*.14+fbm(q,.06,4,seed+2)*.55+.30*noise(q*[1,1,.12],.55,seed+8)+.22*noise(q*[1,1,.2],1.3,seed+9); dt=np.clip(fbm(q,.05,3,seed+12)*2.6-.05,0,1)*.72; kind='gold' if p.team is not None and np.max(p.team)>.5 else 'rot'; import malblatt as MB; c_,t_=MB.stoff(q,p.normals(),kind); c_=c_ if kind=='gold' else np.c_[c_[:,0],np.minimum(c_[:,1:],c_[:,:1]*[.30,.20])]*np.minimum(1,.26/np.maximum(c_[:,:1],1e-3)**.8*.9); p.col=lerp(p.col,c_*(1.25 if kind=='gold' else 1.45),(t_*.72)[:,None]); p.col=np.clip(p.col*((1+a*(st+.8*np.clip(c,0,1)-1.6*np.clip(-c,0,1))).clip(.08)*(1-dt))[:,None],.004,1); return p
def scarf():
    from scipy.interpolate import PchipInterpolator
    R=[[pc(664,0,176),pc(674,22,164),pc(698,31,134),pc(722,24,116),pc(734,0,110),pc(722,-24,116),pc(698,-31,138),pc(674,-22,168)],
       [pc(651,0,181),pc(663,33,166),pc(696,42,130),pc(728,32,111),pc(744,0,104),pc(728,-31,112),pc(696,-41,137),pc(664,-31,172)],
       [pc(646,0,197),pc(659,42,181),pc(697,54,137),pc(740,40,115),pc(760,0,109),pc(738,-39,118),pc(698,-50,146),pc(660,-41,186)],
       [pc(656,2,214),pc(668,46,200),pc(702,62,150),pc(748,46,125),pc(774,0,117),pc(746,-43,128),pc(704,-56,158),pc(670,-44,202)],
       [pc(676,2,222),pc(686,44,212),pc(710,65,164),pc(752,48,136),pc(778,0,126),pc(750,-45,138),pc(712,-59,170),pc(688,-44,212)]]
    c_=pc(706,0,150); g_=[torso_sd(2.,False,14.),arm_sd(True,2.,False,14.),arm_sd(False,2.,False,14.)]
    def eng(q,k,ab):      # pulled in towards the neck, never into the body
        q=c_+(np.array(q)-c_)*[k,k,lerp(1,k,.6)]
        for _ in range(6):
            for g in g_: ins=((q>g.lo+3)&(q<np.array([x[-1] for x in g.ax])-3)).all(1); d=np.where(ins,g.at(q)-ab,1.); m_=d<0; q[m_]-=g.grad(q[m_])*d[m_,None]
        return q
    n=int(760/V**.5); m=int(240/V**.5); C=np.stack([eng(_cl(np.array(r),n),k,ab) for r,k,ab in zip(R,(.95,.88,.82,.80,.82),(3.,5.5,7.5,7.,3.5))],1); P=PchipInterpolator(np.linspace(0,1,5),C,axis=1)(np.linspace(0,1,m)); a=np.linspace(0,1,n,endpoint=False)[:,None]; v=np.linspace(0,1,m)[None]; ca,sa=np.cos(2*np.pi*a),np.sin(2*np.pi*a)
    Q=np.stack([ca*42+0*v,sa*42+0*v,v*55+0*a],-1); w=noise(Q,.024,3)*1.6+noise(Q,.07,5)*.5
    c=v*5.2+w*.85+1.5*np.sin(2*np.pi*a+1)+.8*np.sin(6*np.pi*a+2); am=np.clip(.85+.8*noise(Q,.045,15),.3,1.5); fl=np.abs(np.sin(c*np.pi)); mx=sst(-.25,.25,noise(Q,.05,77)); fl=lerp(fl**.75,1-np.abs(np.cos(c*np.pi))**.8,mx); d=5.4*am*(fl-.55)+1.6*noise(Q*[.4,.4,1],.2,27)+1.*np.clip(.4+noise(Q,.06,41),0,1)*(np.abs(np.sin((c*2.6+a*4+w)*np.pi))**.7-.5)+.5*noise(Q,.16,19)+.7*noise(Q*[.06,.06,1],.8,9)
    N=gnormals(P,True); c0=pc(702,0,150); N=N*np.sign((N*(P-c0)).sum()); P=P+N*d[...,None]
    jag=np.clip(noise(np.stack([ca[:,0]*42,sa[:,0]*42,0*a[:,0]],-1),.5,6)*1.3,-.2,1)*5; k=m//7; P[:,-k:,2]-=np.linspace(0,1,k)[None]*jag[:,None]
    p=clothcol(sheet(P*K,.013,wu=True,c=c0*K,col=GOLD,rough=.92,team=1.,bone='chest',name='scarf'),1); k=fl.size; sh=lerp(.30,1.12,np.clip(fl.ravel()*1.5,0,1)**.8)*(1+.25*noise(np.stack([c.ravel()*9,a.repeat(m,1).ravel()*20,0*c.ravel()],-1),1.,5)); p.col[:k]*=(sh*lerp(.55,1.,sst(-10,40,(p.v[:k,2]/K-pc(0,0,205)[2]))))[:,None]; p.col=np.clip(p.col,.003,1); out=[p]
    # torn end hanging before the right shoulder
    out+=panel([pc(684,-38,186),pc(674,-42,204),pc(672,-44,224),pc(675,-45,250)],A(.45,-.75,0),[7,9,8,5],'chest','scarfend',GOLD,31,team=1.,rag=.45); return out
def bst(L,ax=-1): return np.stack(np.broadcast_arrays(*L),ax)
def panel(C,side,wd,bone,name,col,seed,team=0.,rag=.3,th=.010,fold=2.2,nf=2.5,holes=.5,c0=None,arch=0.,rough=.92,curve=None,strips=3.2,spitz=0.,zack=None,seite=0.):
    """hanging torn cloth: centre line C, sideways direction, half widths along it. The lower end is ragged, long strips and holes"""
    L=np.linalg.norm(np.diff(np.array(C),axis=0),axis=1).sum(); W=max(wd); nv=int(L*2.6/V**.5); nu=max(12,int(W*5.5/V**.5)); c=spline(np.array(C),nv); u=np.linspace(-1,1,nu); w=np.interp(np.linspace(0,1,nv),np.linspace(0,1,len(wd)),wd); T=nrm(np.gradient(c,axis=0)); S=nrm(side-T*(T@side)[:,None]) if np.ndim(side)==1 else side; N=np.cross(S,T); t=np.linspace(0,1,nv)
    uu=u[:,None]; tt=t[None]; e=noise(bst([uu*W*0+np.sign(uu)*9+seed,0*uu+tt*L,0*uu*tt],-1),.09,seed)*.16+noise(bst([np.sign(uu)*9+0*tt+seed,uu*0+tt*L,0*uu*tt],-1),.33,seed+1)*.10
    P=c[None]+S[None]*((uu*(1+e*np.abs(uu)**3*np.clip(tt*3,0,1))*w[None])[...,None])+N[None]*((fold*np.clip(.35+tt,0,1.2)*np.sin(uu*np.pi*nf+2*noise(bst([uu*0+seed,uu*0+tt*L*.4,0*uu*tt],-1),.05,seed+3)+seed)+arch*uu**2+1.1*noise(bst([uu*W,tt*L,0*uu*tt],-1),.08,seed+4)))[...,None]
    p=sheet(P*K,th,col=col,rough=rough,team=team,bone=bone,name=name); clothcol(p,seed,.9)
    um=np.repeat(u[:,None],nv,1).ravel(); tm=np.repeat(t[None],nu,0).ravel(); q=bst([um*W,0*um+seed*3.3,tm*L*.16],-1); cut=1-rag*np.clip(.45+1.1*noise(q,strips/W*.9,seed+7)+.4*noise(q,1.1,seed+8),0,1.15); hole=(noise(bst([um*W,tm*L*.55,0*um+seed],-1),.12,seed+9)>1-.62*holes*np.clip(tm*1.5,0,1))
    if zack:      # painted look: a pointed end with long torn tips, and slits up the sides whose tips hang down
        rg=np.random.default_rng(seed); cut=np.ones(len(um)); cut-=spitz*np.abs(um-rg.uniform(-.15,.15))**1.25
        for n_,dp in zack: xx=(um*.5+.5)*n_+.55*noise(q*[1,1,.0],.10,seed+11)+rg.uniform(); j=np.floor(xx).astype(int); fx=xx-j; md=rg.uniform(.3,.7,60)[j%60]; tooth=np.where(fx<md,1-fx/md,(fx-md)/(1-md)); cut-=dp*(rg.uniform(.35,1.,60)[j%60]*tooth**.75+.45*rg.uniform(0,1,60)[(j+7)%60])
        for sg in(-1,1):
            yy=tm*L/24.+rg.uniform()+.9*noise(bst([tm*L,0*tm+sg*9,0*tm+seed],-1),.11,seed+13); j=np.floor(yy).astype(int); fy=yy-j; lim=1-seite*rg.uniform(.25,1.,80)[j%80]*(.75*np.clip(1-fy*1.15,0,1)**.8+.35*np.abs(2*((fy*2.7+j*.37)%1)-1))*np.clip(tm*4-.25,0,1); cut=np.where(um*sg>lim,0,cut)
    dead=(tm>cut)|hole; k=len(um); dd=np.zeros(len(p.v),bool); dd[:k]=dead; dd[k:2*k]=dead; p.uv0=np.r_[np.c_[um,tm],np.c_[um,tm],np.zeros((len(p.v)-2*k,2))]
    f=p.f[~dd[p.f].any(1)]
    if zack:      # no loose crumbs
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        e=np.concatenate([f[:,[a_,a_+1]] for a_ in range(f.shape[1]-1)]); lb=cc(sp.coo_matrix((np.ones(len(e)),e.T),shape=(len(p.v),)*2),False)[1]; f=f[lb[f[:,0]]==np.bincount(lb[f[:,0]]).argmax()]
    used=np.unique(f); mp=np.full(len(p.v),-1); mp[used]=np.arange(len(used)); p.f=mp[f]
    for a in('v','col','rough','metal','team','glow','uv0'): setattr(p,a,getattr(p,a)[used])
    ed=np.clip((tm-np.maximum(cut,.0)+.10)/.10,0,1); ed=np.r_[ed,ed,np.zeros(0)]; ed=np.r_[ed,np.zeros(max(0,len(mp)-len(ed)))][used]; p.col=p.col*(1-.35*ed)[:,None]; p.len=L; return [p]
def cape():
    C=[pc(716,2,113),pc(742,2,107),pc(772,3,111),pc(806,4,128),pc(842,5,156),pc(868,5,192),pc(885,4,234),pc(896,2,282),pc(902,0,346)]; p=panel(C,A(0,1,0),[26,33,36,36,36,36,36,35,32],'capeA','cape',GOLD,17,team=1.,rag=.22,th=.007,fold=3.4,nf=2.4,holes=.78,arch=-13.,strips=3.,spitz=.03,zack=((5,.20),(13,.09)),seite=.42)[0]
    u,t=p.uv0.T; x=u*32; y=t*p.len; b=np.abs(x); fr=np.abs(b-7.6)<.75; z=(y/13.)%1; r_=np.abs(np.abs(x)/6.4+np.abs(z-.5)*2-1)<.17; r2=np.abs(np.abs(x)/6.4+np.abs(z-.5)*2-.45)<.13; k=((fr|((b<6.6)&(r_|r2)))&(y>16)&(y<p.len*.86)&(noise(p.v/K,.13,3)>-.6)).astype(float); p.band=k; p.col=lerp(p.col,hexc('#2c1a0c'),(k*.95)[:,None]); p.team=p.team*(1-k); return [p]
def waist(a,r=0.,z=0.):      # point on the belt line
    c=pc(781,0,243); return c+A(np.cos(a)*(33+r),np.sin(a)*(34+r),z-np.cos(a)*-1.5)
def skirt():
    P=[]; q=np.radians
    for i,(a,w,l,sp,z1) in enumerate(((3,25,152,.62,.10),(-24,13,112,.30,.24),(31,14,98,.30,.24),(-50,19,74,.16,.22),(56,17,72,.16,.26),(-84,19,98,.22,.26),(82,18,88,.22,.26),(-114,20,108,.25,.26),(112,20,104,.25,.26),(-146,20,112,.22,.26),(146,20,112,.22,.26),(-68,14,84,.25,.3),(98,14,98,.25,.3),(-100,13,116,.3,.3),(130,13,118,.3,.3))):
        o=A(np.cos(q(a)),np.sin(q(a)),0); s=A(-o[1],o[0],0); k=(3.2 if i==0 else (i%3)*1.1-(i>10)*1.2); b=waist(q(a),-1+k,3); e=-10 if i<1 else -2 if i<3 else 7+k; C=[b,b+o*(8+k)-A(0,0,l*.18),b+o*(9+k*1.4)-A(0,0,l*.5),b+o*e-A(0,0,l)]; auf=-70<a<-20
        if auf: C=[b,b+o*10-A(0,0,2),b+o*24-A(0,0,8),b+o*36-A(0,0,22)]
        p=panel(C,s,[w*.92,w*1.05,w*1.05,w*.95],'skirtF' if abs(a)<90 else 'skirtB','rag',RED*(.8+.4*((i*7)%5)/5),40+i,rag=.3,fold=0.,nf=1.6,holes=.5,th=.006,rough=.9,strips=3.,spitz=sp,zack=((3 if w>17 else 2,z1),(9 if w>17 else 6,.10)),seite=.30,arch=0. if auf else w*w/72.)[0]; p.side=(o,k,i,auf); P.append(p)
    gs=[leg_sd(L,2.5,False,16.) for L in(True,False)]+[torso_sd(2.5,False,16.)]
    for p in P:
        x=p.v/K; o,k,i,auf=p.side; u,t=p.uv0.T
        if auf:
            for _ in range(3):
                for g in gs:
                    for _ in range(3): m=((x>g.lo+3)&(x<np.array([a[-1] for a in g.ax])-3)).all(1); d=np.where(m,g.at(x)-3.-k,1.); m=d<0; gr=g.grad(x[m])*([1,1,1] if auf else [1,1,.1])+o*(0. if auf else .35); go=(gr*o).sum(1,keepdims=True)<0; x[m]+=np.where(go&False,o*np.minimum(3.5,.8-d[m,None]),-nrm(gr)*d[m,None]*np.where(go,0,1))
        else:      # laid on from outside like falling cloth: the first place that touches hip or thigh carries it
            from scipy.ndimage import gaussian_filter as gf, maximum_filter as mf
            s_=np.full(len(x),34.); live=np.ones(len(x),bool)
            for _ in range(40):
                y=x[live]+o*s_[live,None]; d=np.full(len(y),9.)
                for g in gs: m=((y>g.lo+3)&(y<np.array([a_[-1] for a_ in g.ax])-3)).all(1); d[m]=np.minimum(d[m],g.at(y[m])-3.-k)
                s_[live]-=np.clip(d,0,4)*.8; j=np.flatnonzero(live); live[j[(d<.25)|(s_[j]<=0)]]=False
                if not live.any(): break
            s_=np.maximum(s_,0); a_=np.clip(((u+1)*12).astype(int),0,24); b_=np.clip((t*40).astype(int),0,40); G=np.zeros((25,41)); np.maximum.at(G,(a_,b_),s_)
            for c_ in range(1,41): G[:,c_]=np.maximum(G[:,c_],G[:,c_-1]*.965)      # below the bulge it falls almost straight
            G=gf(mf(G,3),1.6,mode='nearest'); from scipy.ndimage import map_coordinates as mc; x=x+o*mc(G,[(u+1)*12,t*40],order=1,mode='nearest')[:,None]
        f=np.sin(u*5.5+i+2.2*noise(np.stack([u*0+i,t*3,0*t],-1),.7,i))*2.3+1.5*np.sin(u*12+i*3+t*3)*.8+1.4*noise(np.stack([u*12,t*40,0*t+i],-1),.09,i+5); x=x+(nrm(o+A(0,0,1.)) if auf else o)*((f*np.clip(.3+t*1.4,0,1.15)+1.5))[:,None]; p.v=x*K; c=np.clip(f/3.4,-1,1); p.col=np.clip(p.col*(1+.45*c)[:,None],.003,1)
    return P
def strapring(C,N,w,t,bone,name,col): return strap(C,N,w,t,bone,name,col)
def strap(C,N,w,t,bone,name,col,closed=False,rough=.75):
    C=np.asarray(C,float); T=nrm(np.gradient(C,axis=0)); N=nrm(N-T*(N*T).sum(1,keepdims=True)); S=np.cross(T,N); h=np.linspace(-1,1,9); wv=1+.12*noise(C,.12,int(w*7)); off=t*.5*(1-np.abs(h)**4)[None]
    P=C[:,None]+S[:,None]*(h[None]*(w/2*wv)[:,None])[...,None]+N[:,None]*(off+.25*noise(C[:,None]+S[:,None]*(h[None]*w)[...,None],.35,3))[...,None]; p=sheet(P*K,t*K*.8,col=col,rough=rough,bone=bone,name=name); x=p.v/K; cv=np.clip(p.curv(2)*3,-1,1); p.col=np.clip(p.col*(1+.45*noise(x,.12,5)+.35*noise(x,.7,7)+1.2*np.clip(cv,0,1)-.75*np.clip(-cv,0,1)).clip(.12)[:,None],.003,1); return p
def belts():
    P=[]; a=np.linspace(0,2*np.pi,160); 
    for z,w,r,sd in((1,9,5.2,0),(8,5,3.6,2),(-6,4.5,5.6,4)): C=np.stack([waist(t,r,z+1.6*np.sin(2*t+sd)) for t in a]); N=np.stack([A(np.cos(t),np.sin(t),0) for t in a]); P.append(strap(C,N,w,2.2,'hips','belt',LEATH*(1.+.2*(sd==0))))
    for t,l,k in((-.50,30,1),(-.24,26,-1),(.16,38,1),(.42,28,-1),(.95,32,1),(1.35,26,-1)):      # broken tusk points
        b=waist(t,14.5+9*(abs(t)>.85),-5); o=A(np.cos(t),np.sin(t),0); s=A(-o[1],o[0],0); p=tube(np.array([b,b-A(0,0,l*.5)+o*1.5+s*k*1.,b-A(0,0,l)+s*k*6+o*2])*K,lambda q:K*3.9*np.sqrt(np.clip(1.02-q**1.6,.02,1)),n=40,m=16,col=IVORY,rough=.5,bone='skirtF',name='tusk'); x=p.v/K; p.col=np.clip(p.col*(1+.35*noise(x*[1,1,.3],.5,3))[:,None]*lerp(hexc('#7d5a38')/IVORY*.8,np.ones(3),np.clip(p.t*3,0,1)[:,None]),0,1); P.append(p); th=np.linspace(0,5*np.pi,60); P.append(tube((b-A(0,0,2)+np.stack([np.cos(th)*0,0*th,0*th],-1)+o*np.cos(th)[:,None]*3.3+s*np.sin(th)[:,None]*3.3+A(0,0,1)*(np.linspace(2.4,-2.4,60))[:,None])*K,1.*K,n=60,m=7,raw=True,col=LEATH*.8,rough=.85,bone='skirtF',name='wrap'))
    return P
def wraps():
    """leather strips wound round forearms and shins, two crossing layers"""
    P=[]
    for L in(True,False):
        n='LR'[not L]
        for kind in('arm','shin'):
            g=arm_sd(L,2.,False,20.) if kind=='arm' else leg_sd(L,2.,False,20.); a,b=(J['fore'+n],J['hand'+n]) if kind=='arm' else (J['shin'+n],J['foot'+n]); t0,t1=(.17,.94) if kind=='arm' else (.30,.90); bone=('fore' if kind=='arm' else 'shin')+n; ax=nrm(b-a); u=nrm(np.cross(ax,A(0,1,.1))); w=np.cross(ax,u)
            def path(t,th,off):
                D=u*np.cos(th)[:,None]+w*np.sin(th)[:,None]; c=lerp(a,b,t[:,None]); r=np.full(len(t),30.)
                for _ in range(50): r-=np.clip(g.at(c+D*r[:,None])-off,-4,4)*.7
                return c+D*r[:,None],D
            ln=np.linalg.norm(b-a)*(t1-t0); th=np.linspace(0,2*np.pi,48,endpoint=False); ts=np.linspace(t0+.02,t1-.02,24); S=np.stack([path(np.full(48,t),th,.6)[0] for t in ts],1); p=sheet(S*K,.008,wu=True,c=lerp(a,b,.6)*K,disp=K*.7*noise(S,.2,3),col=LEATH*.62,rough=.8,bone=bone,name='bracer'); p.col=p.col*(1+.4*noise(p.v/K,.25,4))[:,None]; P.append(p)
            k=max(4,int(ln/7.4)); s=np.linspace(0,1,k*30); th=s*k*2*np.pi+.5*np.sin(s*17); C,N=path(lerp(t0+.03,t1-.03,s),th,1.8+.7*np.sin(s*31)); P.append(strap(C,N,6.6,1.6,bone,'strap',LEATH*1.0))
            for sg,q in((-1,1.),(1,2.1)):
                k2=max(2,int(k*.45)); s=np.linspace(0,1,k2*34); th=q-sg*s*k2*2*np.pi; C,N=path(lerp(t0+.05,t1-.05,s),th,3.3+.5*np.sin(s*23+q)); P.append(strap(C,N,2.9,1.5,bone,'strap',hexc('#6b4430')))
            for t in(t0,t1): th=np.linspace(0,2*np.pi,60); C,N=path(lerp(t,t+.015*np.sin(1),np.ones(60)*0)+.012*np.sin(th),th,2.6); P.append(strap(C,N,4.2,1.8,bone,'strap',LEATH*1.15))
    return P
def pad():
    """three cracked bone plates on the right shoulder"""
    P=[]; a=J['armR']; 
    for i,(c,ax,r,w,ph,dr) in enumerate((c+A(3,-3.5,3),ax,r*1.10,w*1.12,ph,dr) for c,ax,r,w,ph,dr in((pc(728,-38,145),A(.05,-1,-.42),30,28,94,3.),(pc(720,-51,155),A(.12,-.88,-.62),28.5,26,92,2.),(pc(712,-61,168),A(.22,-.72,-.80),26.5,24,88,1.5))):
        ax=nrm(ax); o=nrm(A(-.05,-.35,1)-ax*(A(-.05,-.35,1)@ax)); s=np.cross(ax,o); nu=int(150/V**.5); nv=int(70/V**.5); f=np.linspace(-1,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; phi=f*np.radians(ph); wd=w*(1-.18*np.abs(f)**2.5); rr=r+dr*v**2*2.2-1.5*(1-v)**2+1.2*np.cos(phi*2); q=(o*np.cos(phi)[...,None]+s*np.sin(phi)[...,None])*rr[...,None]*np.where(np.abs(f)>.8,1,1)[...,None]+c+ax*((v-.35)*wd)[...,None]
        ck=noise(q,.075,30+i)+.45*noise(q,.22,33+i); ks=np.exp(-(ck/.028)**2)*sst(.05,.25,noise(q,.05,40+i)); rl=1.1*noise(q,.10,5+i)+.5*noise(q,.35,8+i)-1.6*ks; ch=np.clip(noise(q,.22,60+i)*2.2-.75,0,1)*sst(.80,1,v); bt=np.minimum(1-np.abs(f)+0*v,1-v+0*f); rl=rl+.9*np.exp(-((bt-.09)/.05)**2); q=q-ax*(ch*5)[...,None]
        p=sheet(q*K,.022,disp=rl*K,edge=.011,c=(c-ax*6)*K,col=BONE,rough=.62,bone='armR',name='plate'); x=p.v/K; k2=np.tile(ks.ravel(),2); n2=len(k2); k2=np.r_[k2,np.zeros(len(x)-n2)] if len(x)>n2 else k2; vv=np.r_[np.tile(v[0],nu),np.tile(v[0],nu)]; vv=np.r_[vv,np.ones(max(0,len(x)-len(vv)))]; cv=np.clip(p.curv(3)*2.5,-1,1); dirt=np.clip(.35+.9*fbm(x,.06,4,3+i)+.5*sst(.45,0,vv),0,1); p.col=np.clip(lerp(BONE*A(1.03,.95,.84),hexc('#5e4632'),(dirt*.85)[:,None])*(1+.22*noise(x,.5,7)+.35*np.clip(cv,0,1)-.7*np.clip(-cv,0,1))[:,None]*(1-.75*k2)[:,None],.004,1); P.append(p)
        for e in(-.86,.86): z=q[int((e+1)/2*(nu-1)),int(nv*.45)]; d=nrm(z-c); P.append(tube((z+d*2.2+np.stack([ax*t for t in np.linspace(-6,6,20)]))*K,1.5*K,n=20,m=8,raw=True,col=LEATH*.9,rough=.85,bone='armR',name='wrap'))
    return P
# ---------------------------------------------------------------- spear, straight from the large drawing at the right edge of the sheet
def spearmask():
    s=cv2.imread(SHEET)[...,::-1].astype(int); bg=np.median(s[:10].reshape(-1,3),0); sub=s[:,1555:1655]; m=(np.abs(sub-bg).max(-1)>26).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); n,l,st,_=cv2.connectedComponentsWithStats(m); return (l==1+st[1:,4].argmax()).astype('u1')
SQ=SLEN/915.; EDGE=nrm(A(.80,-.60,0)-SDIR*(SDIR@A(.80,-.60,0))); FLAT=np.cross(SDIR,EDGE)      # edge looks forward
def sheetcol(cx,row,sharp=.6):
    global _S4
    try: _S4
    except NameError: s=cv2.imread(SHEET)[...,::-1].astype('f4')/255; g=cv2.resize(s,None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4); _S4=np.clip(g+sharp*(g-cv2.GaussianBlur(g,(0,0),3)),0,1)
    c=np.stack([map_coordinates(_S4[...,k],[np.asarray(row)*4+1.5,np.asarray(cx)*4+1.5],order=1,mode='nearest') for k in range(3)],-1); c=np.clip(c,0,1); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def spear():
    M=spearmask(); top,bot=np.flatnonzero(M.any(1))[[0,-1]]; P=[]; cx=lambda r:50.7+0*r
    big=cv2.resize(M.astype('f4')*255,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)>127; e=cv2.erode(big.astype('u1'),np.ones((3,3),'u1')); inside=cv2.distanceTransform(big.astype('u1'),cv2.DIST_L2,5)/4; outside=cv2.distanceTransform((~big).astype('u1'),cv2.DIST_L2,5)/4; D2=(outside-inside)*SQ
    loc=lambda q:np.stack([(q[:,2]-0),q[:,0],q[:,1]],-1)
    # blade volume: x sideways (edge -), y along (down the sheet), z thickness
    vx=max(.32,V*.38); g=S3((-24,0,-5),(24,98,5),vx); x,y,z=np.meshgrid(*g.ax,indexing='ij'); q=np.stack([x,y,z],-1).reshape(-1,3); sx=q[:,0]/SQ+50.7; sy=q[:,1]/SQ+top; d2=map_coordinates(D2,[sy*4+1.5,sx*4+1.5],order=1,cval=20.)
    rl=.28*noise(q,.25,3)+.30*np.clip(noise(q,.6,5)-.2,0,1)+.16*noise(q,1.1,7); lft=np.array([np.flatnonzero(M[int(np.clip(r,top,bot))])[0] for r in np.arange(0,240)]); ew=(sx-lft[np.clip(sy,0,239).astype(int)])*SQ; th=np.clip(np.minimum(-d2*.75,ew*.24+.10),0,2.0)-rl; g.d=np.maximum(d2,np.abs(q[:,2])-th).reshape(g.n).astype(F)*.8
    tipn=nrm(A(.55,-1,0)); g.cut(lambda p:(p-A(2.4,6.2,0))@tipn+.5*noise(p,.6,9),30); g.cut(lambda p:p[:,1]-96)
    p=g.mesh('blade','itemR',(.3,)*3,1,1,rough=.5,metal=1.); q=p.v/K; col=sheetcol(q[:,0]/SQ+50.7+1555,q[:,1]/SQ+top); lum=col.mean(1); warm=(col[:,0]-col[:,2])/np.maximum(lum,.02); rust=np.clip((warm-.42)/.5,0,1); p.col=col; p.metal=np.clip(.95-rust*.75,0,1); p.rough=np.clip(.46+.35*rust-.12*sst(.25,.5,lum),.3,.95); p.v=(SBOT+SDIR*(SLEN-q[:,1:2])+EDGE*-q[:,:1]*1.+FLAT*q[:,2:3])*K; p.orient(); P.append(p)
    # shaft: turned from the outline, painted from the sheet
    r0=top+198; rows=np.linspace(r0,bot,int(900/V**.5)); w=np.array([np.ptp(np.flatnonzero(M[int(r)])) for r in rows])/2*SQ; w=gaussian_filter(np.minimum(w,7.6),1.)*1.02; mm=int(110/V**.5); th=np.linspace(0,2*np.pi,mm,endpoint=False); S=[]; C=np.array([np.flatnonzero(M[int(r)]).mean() for r in rows]); C=gaussian_filter(C,14)
    s_=(rows-top)*SQ; cen=SBOT+SDIR*(SLEN-s_)[:,None]-EDGE*((C-50.7)*SQ)[:,None]; R_=np.stack([np.sin(th),np.cos(th)],1); G=cen[None]+EDGE*0+(-EDGE*R_[:,:1]+FLAT*R_[:,1:])[:,None]*(w[None]*np.where(rows>r0+4,1,.75))[...,None]
    sx=C[None]+np.sin(th)[:,None]*(w/SQ*.93)[None]+1555; col=sheetcol(sx.ravel(),np.broadcast_to(rows[None],sx.shape).ravel()); lum=gaussian_filter(col.reshape(mm,-1,3).mean(2),1.2); sh=np.clip(lum/np.maximum(gaussian_filter(lum,9),.01)-1,-1,1)*.9; G=G+(-EDGE*R_[:,:1]+FLAT*R_[:,1:])[:,None]*sh[...,None]
    p=Part(G.reshape(-1,3)*K,grid_f(mm,len(rows),True,False),np.clip(col*1.15*(.9+.25*np.abs(np.sin(th)))[:,None].repeat(len(rows),1).reshape(-1,1),.004,1),rough=.8,bone='itemR',name='shaft'); cap=[]; n0=len(p.v)
    e=np.array([[k*len(rows)+len(rows)-1 for k in range(mm)]])[0]; p.v=np.r_[p.v,(cen[-1:]-SDIR*1.2)*K]; [setattr(p,a,np.r_[getattr(p,a),getattr(p,a)[e[:1]]]) for a in('col','rough','metal','team','glow')]; p.f=np.r_[p.f,np.stack([e,np.full(mm,n0),np.full(mm,n0),np.roll(e,-1)],1)]; P.append(p.orient()); return P
# ---------------------------------------------------------------- the net
NT=np.array([(716,54,130,15,8),(738,60,121,18,18),(770,60,125,21,32),(806,66,142,26,52),(850,82,178,34,88),(900,112,232,40,120),(950,126,278,46,134),(1000,136,308,52,122),(1050,144,332,58,104),(1120,150,358,64,80),(1200,154,380,68,58),(1300,156,400,66,38),(1400,158,424,54,15)],float)
NC=NT[:,:3]; NW=NT[:,3]; NA=NT[:,4]      # ridge line, half width, how far the edges hang lower
def netS(u,v,seed=0):
    """surface of the net: u across (-1 towards the body, 1 outside), v along 0..1"""
    n=len(NC); i=np.linspace(0,1,n); from scipy.interpolate import PchipInterpolator as PI
    c=PI(i,np.stack([pc(*r) for r in NC]))(v); w=PI(i,NW)(v); a=PI(i,NA)(v); gr=sst(.55,.75,v); t=PI(i,np.stack([pc(*r) for r in NC])).derivative()(v); t=nrm(t); s=nrm(np.cross(A(0,0,1),t)*A(1,1,0)); s=s*np.sign(s[...,1:2]); up=nrm(np.cross(t,s)); up=up*np.sign(up[...,2:3])
    f=(1-gr)*(5.5*np.sin(u*np.pi*2.6+1.3+2*np.sin(v*5))+2.5*np.sin(u*9+v*14))+gr*(2.2+2.6*np.sin(v*47+u*2.2)+2.*np.sin(u*8+v*9)); lat=u*w+(1-gr)*3.2*np.sin(u*np.pi*5.2+v*8)+gr*4*np.sin(v*31+u*3)
    p=c+s*lat[...,None]+up*f[...,None]-A(0,0,1)*(a*np.abs(u)**1.35*np.where(u>0,lerp(.35,1.,sst(.10,.24,v)),1.))[...,None]; p=p+t*(gr*5*np.sin(u*4+v*20))[...,None]; p[...,2]=np.maximum(p[...,2],3.2); return p
NU,NVV=13,32
HEM=24      # the row where the battle net ends (kurz.py)
def ropes():
    """[(points, radius, brightness, kind)] long strands, cross pieces, loose ends; knots [(point, radius)]"""
    rg=np.random.default_rng(5); R=[]; Kn=[]; us=np.linspace(-1,1,NU); vs=np.r_[np.linspace(.0,.62,18),np.linspace(.655,1.,NVV-18)]; ju=rg.normal(0,.035,(NU,NVV)); jv=rg.normal(0,.005,(NU,NVV)); uu=np.clip(us[:,None]+ju,-1.03,1.03); vv=np.clip(vs[None]+jv,0,1); G=netS(uu,vv); sag=lambda a,b,k:np.stack([lerp(a,b,t)-A(0,0,1)*4*k*t*(1-t) for t in np.linspace(0,1,7)])
    body_=_push(); G=body_(G.reshape(-1,3),2.6).reshape(G.shape)
    for i in range(NU):
        e=int(NVV-1-rg.integers(0,3)*(rg.random()<.5)); q=G[i,:e+1]; c=spline(q,e*7+1); c=body_(c,2.4); c[:,2]=np.maximum(c[:,2],2.4); R.append((c,2.1 if i not in(0,NU-1) else 2.6,1.,'long'))
        d=nrm(q[-1]-q[-2]); l=rg.uniform(10,22); R.append((np.stack([q[-1]+d*l*t+A(0,rg.normal()*8*t*t,0)-A(0,0,0) for t in np.linspace(0,1,7)]),1.7,1.,'end'))
        if i%3!=2: d2=nrm(d+A(0,rg.normal()*.9,0)); R.append((np.stack([q[-1]+d2*l*.8*t+A(0,0,0) for t in np.linspace(0,1,6)]),1.4,.9,'end'))
    for j in range(1,NVV):
        for i in range(NU-1):
            a,b=G[i,j],G[i+1,j]
            if rg.random()<.05: continue
            c=body_(sag(a,b,rg.uniform(.2,1.6)*(vs[j]<.62)),2.); c[:,2]=np.maximum(c[:,2],2.); R.append((c,2.05,rg.uniform(.6,1.35),'cross'))
        for i in range(NU): Kn.append((G[i,j],3.9+rg.normal()*.4))
    # a second, tighter layer below fills the hanging part: the net lies double there
    for i in range(11):
        u=np.linspace(-.9,.9,11)[i]; v=np.linspace(.03,.66,60); q=netS(np.full(60,u)+.05*np.sin(v*20+i),v)-A(0,0,1)*(6+3*np.sin(v*9+i*2))[:,None]; q=body_(q,1.8); q[:,2]=np.maximum(q[:,2],2.); R.append((q,2.3,.42,'inner'))
    # strands that hang down in front of the left shoulder
    for i,(x,y,l) in enumerate(((716,50,46),(712,57,70))):
        a=pc(x+8,y-6,120+i*1.5); C=np.array([a,pc(x-2,y,130+i),pc(x-3+i*.6,y+2,130+l*.5),pc(x+rg.normal()*4,y+rg.normal()*3,130+l)]); c=body_(spline(C,26),2.); R.append((c,2.1,.9,'front')); 
        if i<5: R.append((np.stack([lerp(c[-4],c[-4]+A(1,7,-3),t) for t in np.linspace(0,1,5)]),1.6,.85,'front'))
        Kn.append((c[-4],3.2))
    return R,Kn,G
_pb=None
def _push():
    """keeps ropes outside of body and left arm"""
    global _pb
    if _pb is None: _pb=[torso_sd(2.5,False,14.),arm_sd(True,2.5,False,14.),leg_sd(True,2.5,False,14.)]
    def f(P,r):
        P=np.asarray(P,float).copy()
        for g in _pb:
            ins=lambda P:((P>g.lo+3)&(P<np.array([a[-1] for a in g.ax])-3)).all(1)
            for _ in range(4): k=ins(P); d=np.where(k,g.at(P)-r-1.2,1.); m=d<0; P[m]-=g.grad(P[m])*d[m,None]
        return P
    return f
def bundle():
    """gathered net in the left claw: loops above, a hanging sheaf below"""
    rg=np.random.default_rng(8); R=[]; Kn=[]
    for i in range(11):
        a=2*np.pi*i/11; o=A(np.cos(a)*5,np.sin(a)*4,0); l=rg.uniform(40,66); s=A(np.cos(a)*13+rg.normal()*3-6,np.sin(a)*12+rg.normal()*3,0); C=np.array([GL+o*.6+A(rg.normal()*4,0,7),GL+o*.6,GL+o*1.1-A(0,0,16),GL+s*.8-A(0,0,l*.6),GL+s-A(0,0,l)]); c=spline(C,34); R.append((c,2.1,.7+.5*(i%3)/2,'bund'))
        Kn.append((c[-3],3.2)); Kn.append((c[20],3.1))
        if i: q=R[-2][0]; q=prev if False else q; [R.append((np.stack([lerp(c[k],pr[k],t)-A(0,0,1)*5*t*(1-t) for t in np.linspace(0,1,5)]),1.7,.9,'bund')) for k in(16,25,31)]
        pr=c
    for i in range(5): a=rg.uniform(-1,1); th=np.linspace(-.3,np.pi+.3,18); c=GL+np.stack([np.cos(th)*(10+3*i%4)*1.,0*th+(i-2)*3.,np.sin(th)*(9+2*i)+3],-1); R.append((c,2.1,.9,'bund'))
    return R,Kn
def hook(c,d,o,s,bone):
    """rusty hook: shank along d, bent towards o"""
    th=np.linspace(0,np.radians(215),26); C=np.r_[[c,c+d*s*.55],[c+d*s+o*(1-np.cos(t))*s*.36+d*np.sin(t)*s*.36 for t in th]]; C=spline(C[::2],44); p=tube(C*K,lambda t:K*np.interp(t,[0,.05,.8,.9,1],[2.1,2.0,1.95,1.7,.2]),n=44,m=10,col=IRON,rough=.65,metal=.55,bone=bone,name='hook'); rust(p); e=C[-1]; b=tube(np.array([C[-7],C[-7]-o*s*.10-d*s*.22])*K,lambda t:K*1.0*(1-t*.9),n=8,m=7,col=IRON,rough=.65,metal=.5,bone=bone,name='hook'); r=tube((c+np.stack([d*np.cos(a)*2.3+o*np.sin(a)*2.3 for a in np.linspace(0,2*np.pi,18)]))*K,.8*K,n=18,m=7,raw=True,col=IRON,rough=.65,metal=.5,bone=bone,name='hook'); return [p,rust(b),rust(r)]
def rust(p,a=1.):
    x=p.v/K; f=fbm(x,.12,4,9); q=np.clip(.5+1.3*f+.35*noise(x,.6,3),0,1); p.col=np.clip(lerp(hexc('#40352f'),hexc('#63402a'),q[:,None])*(1+.35*noise(x,.9,5)+.7*np.clip(p.curv(2)*3,0,1))[:,None],.004,1); p.metal=np.clip(.75-.6*q,0,1); p.rough=np.clip(.5+.35*q,0,1); return p
def lump(c,s,seed,bone):
    from scipy.spatial import ConvexHull
    rg=np.random.default_rng(seed); g=S3((-13,-13,-13),(13,13,13),.4); x,y,z=np.meshgrid(*g.ax,indexing='ij'); q=np.stack([x,y,z],-1).reshape(-1,3); D=np.r_[np.eye(3),-np.eye(3),nrm(np.array([[a,b,c_] for a in(-1,1) for b in(-1,1) for c_ in(-1,1)],float))]; D=nrm(D+rg.normal(0,.16,D.shape)); h=np.r_[np.full(6,6.6),np.full(8,8.2)]*rg.uniform(.9,1.1,14); d=((q@D.T)-h); g.d=(np.log(np.exp(d/.35).sum(1))*.35+.35*noise(q,.3,seed)+.25*noise(q,.8,seed+1)).reshape(g.n).astype(F); p=g.mesh('lump',bone,IRON,1,1); p.v=(p.v/K*s+c)*K; rust(p); p.metal=p.metal*.35; p.col=np.clip(p.col*1.55,.004,1); return p
def netparts():
    """hooks and iron lumps: (parts, their places)"""
    R,Kn,G=ropes(); P=[]; rg=np.random.default_rng(3)
    for i,j,s in((NU-1,4,14),(NU-1,7,15),(NU-1,10,15),(NU-1,13,15),(NU-1,16,15),(NU-1,19,15),(NU-1,22,15),(0,9,14),(0,13,14),(0,17,14),(0,21,15),(2,HEM,15),(5,HEM,16),(8,HEM,15),(11,HEM,16),(5,12,13)):
        a=G[i,j]; low=a[2]<14; sd=1 if i>5 else -1; th=rg.uniform(-.6,.6); d=A(np.sin(th)*.25,sd*.18,-1) if not low else nrm(A(-.3,sd,.02)); o=nrm(A(1 if i%2 else -1,.3*sd,0)) if not low else nrm(A(-1,-.3*sd,.05)); c=a+nrm(d)*4; c[2]=max(c[2],1.8); P+=hook(c,nrm(d),o,s*1.4,'net')
    for k,(i,j) in enumerate(((3,10),(8,11),(NU-1,15),(NU-1,18),(0,15),(0,19),(6,15),(9,20),(3,20),(1,HEM),(3,HEM),(4,HEM),(6,HEM),(7,HEM),(9,HEM),(10,HEM),(NU-1,HEM))): a=G[i,j]; P.append(lump(a+A(0,0,-4 if a[2]>16 else 4.),(1.25 if a[2]>16 else 1.55)+.35*rg.random(),20+k,'net'))
    return P
def ropemesh(R,Kn,m=10,step=1.,shade=1.):
    """preview mesh of the ropes with twisted strands"""
    P=[]
    for c,r,b,k in R:
        L=np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); n=max(4,int(L/step)); C=spline(c,n) if len(c)>3 else spline(c,n); s=np.linspace(0,L,n)
        p=tube(C*K,r*K,n=n,m=m,raw=True,col=ROPE*b*(.5+.85*((len(P)*5)%7)/7),rough=.9,bone='net',name='rope',disp=lambda tt,aa:K*r*.30*(np.abs(np.sin(1.5*aa+tt*L*.42*2.3/r))-.6)); x=p.v/K; P.append(p); p.col=np.clip(p.col*(1+.4*noise(x,.35,3)+.3*noise(x,1.,4))[:,None]*(.70+.75*np.clip(p.curv(1)*2,-.7,1))[:,None],.003,1)
    rg=np.random.default_rng(4); a=np.linspace(0,2*np.pi,15)
    for c,r in Kn:
        for h in range(3): e=nrm(rg.normal(size=3)); g=nrm(np.cross(e,rg.normal(size=3))); q=np.cross(e,g); P.append(tube((c+e*rg.normal()*.9+(g*np.cos(a)[:,None]+q*np.sin(a)[:,None])*r*.62)*K,r*.45*K,n=15,m=7,raw=True,cap=False,col=ROPE*rg.uniform(.8,1.25),rough=.9,bone='net',name='knot'))
    return P
def ball(c,r,bone,col,name,n=8,metal=0.,rough=.85,sc=(1,1,1)):
    a,b=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3)*sc
    p=Part((np.asarray(c)+D*r)*K,grid_f(n,2*n,False,True),col,metal=metal,rough=rough,bone=bone,name=name).orient(); x=p.v/K; p.v+=K*.7*noise(x,.6,3)[:,None]*D; p.col=p.col*(1+.45*noise(x,.7,6))[:,None]; return p
def net(): R,Kn,G=ropes(); B,KB=bundle(); return ropemesh(R+B,Kn+KB)+netparts()
GROUPS=dict(body=body,head=head,scarf=scarf,cape=cape,skirt=skirt,belts=belts,wraps=wraps,pad=pad,spear=spear,net=net)
def load(ks=None,force=()):
    P=[]; os.makedirs(CACHE,exist_ok=True)
    for k in ks or GROUPS:
        f=f'{CACHE}/{k}_{V}.pkl'
        if k in force or not os.path.exists(f): t=time.time(); p=GROUPS[k](); pickle.dump(p,open(f,'wb')); print(k,len(p),'parts',sum(len(x.v) for x in p),'points',round(time.time()-t,1),'s',flush=True)
        P+=pickle.load(open(f,'rb'))
    return P
if __name__=='__main__': load(sys.argv[1:] or None,sys.argv[1:] or GROUPS)
