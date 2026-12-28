"""Rauk, wolf hero, after bilder/v4/dune/paulo/entwuerfe/20-rauk-real-b.png. Measures are sheet pixels (1 px = 4.1 mm).
python rauk.py [group ...] builds and caches the groups. V = volume step in pixels (preview 2, final 1)."""
import sys,os,pickle,time,numpy as np
from sdr import *
V=float(os.environ.get('V','2')); CACHE=os.environ.get('RCACHE','/root/w/cache')
FUR=hexc('#3c2e25'); SKIN=hexc('#5c3f2e'); CLAW=hexc('#2c2724'); IVORY=hexc('#b89b6c'); LEATH=hexc('#593213'); DLEA=hexc('#3e2a1f'); IRON=hexc('#3a342f'); BRONZE=hexc('#6b5230'); RED=hexc('#481a15'); GOLD=np.array([.27]*3); WOOD=hexc('#4a3322'); STONE=hexc('#262524'); STEEL=hexc('#8b8782')
J=dict(hips=pc(680,0,436),spine=pc(675,0,376),chest=pc(690,0,304),neck=pc(690,0,232),head=pc(606,0,212),jaw=pc(585,0,232),
 armL=p3(698,314,270),foreL=p3(712,360,370),handL=p3(646,376,464),clawL=p3(636,371,502),armR=p3(698,142,270),foreR=p3(652,104,347),handR=p3(565,72,388),clawR=p3(530,66,398),
 thigh=pc(675,64,462),shin=pc(614,116,566),foot=pc(730,120,628),toes=pc(655,157,738),tail1=pc(742,0,462),tail2=pc(795,0,565),
 capeA=pc(770,0,215),capeB=pc(800,0,340),skirtF=pc(608,0,436),skirtB=pc(738,0,436),earL=pc(594,33,170),earR=pc(594,-33,170))
C_H=p3(632,371,506)                                   # middle of the grip
HDIR=nrm(p3(447,179,632)-C_H)                         # haft, from the hand to the head
HLEN=np.linalg.norm(p3(447,179,632)-C_H)
def torso_sd(vox,fine=True,m=9.):
    g=S3((-190,-240,-6),(150,240,640),vox,m=m)
    g.ell(pc(690,0,302),(82,68,84),1,rot('y',-14)); g.ell(pc(716,0,242),(62,68,50),34); g.ell(pc(676,0,384),(54,58,56),34); g.ell(pc(684,0,440),(58,70,48),26)
    g.cap(pc(712,0,232),pc(612,0,206),58,42,30)
    for s in(1,-1):
        g.cap(pc(692,s*32,218),pc(700,s*84,268),36,36,24); g.ell(pc(626,s*30,312),(30,34,34),12,rot('x',s*12)); g.ell(pc(735,s*46,330),(38,34,72),20,rot('y',-10)); g.ell(pc(668,s*48,350),(42,20,44),12)
        for r,w,o in((352,20,0),(374,19,2),(396,18,5)): g.ell(pc(624+o,s*18,r),(12,w,11.5),6)      # belly muscles
        g.ell(pc(716,s*42,456),(40,40,42),16)
        g.limb([(pc(678,s*60,458),58,46),(pc(655,s*84,500),58,48),(pc(636,s*104,540),45,43),(pc(621,s*115,568),35,34),(pc(652,s*117,590),32,31),(pc(695,s*119,610),25,24),(pc(724,s*120,626),21,20),(pc(718,s*127,660),20,22),(pc(700,s*140,700),22,27),(pc(680,s*150,724),25,33)],10)
        g.ell(pc(665,s*117,590),(34,28,24),14,rot('y',-28)); g.ell(pc(612,s*116,560),(16,24,22),8); g.ell(pc(735,s*120,622),(14,15,17),6); g.ell(pc(625,s*122,520),(30,28,46),16,rot('y',22))   # calf, kneecap, heel, thigh muscle
        g.cap(pc(690,s*150,735),pc(662,s*158,738),20,20,12,.62)
        for i,(y0,y1,x1,r) in enumerate(((132,137,616,14),(148,164,602,15),(163,190,607,15),(176,208,626,13.5))):
            a=pc(674,s*y0,722); k=pc(x1+25,s*(y0+(y1-y0)*.6),716); b=pc(x1+5,s*y1,737); g.cap(a,k,17,r,7); g.ell(k+A(2,0,1),(r+3,r+1,r+1),3); g.cap(k,b,r-1.5,r-2.5,3); g.ell(b+A(-2,0,1),(r+1,r-.5,r),2.5); g.cap(b+A(-4,0,-9),b+A(-14,0,-10),r-4,r-4,3)
        for (y0,x0),(y1,x1) in (((141,648),(151,600)),((156,646),(177,598)),((169,648),(199,606))): g.cap(pc(x0-8,s*(y0+1),702),pc(x1,s*y1,717),.3,3.6,5,op='-')
    if fine: g.band(lambda P:.5*relief(P)*sst(60,90,P[:,2])+skin(P,.8)*(1-sst(50,80,P[:,2])))
    g.cut(lambda P:1.5-P[:,2]); return g
def torso_low(): return torso_sd(3.,False)
def relief(P):   # lying fur: soft streaks running down
    w=P+np.stack([noise(P,.03,1),noise(P,.03,2),0*P[:,0]],-1)*9; return 1.5*noise(w*[1,1,.18],.22,5)+.9*noise(w*[1,1,.15],.45,8)
def skin(P,a=1.):
    q=P+np.stack([noise(P,.05,20),noise(P,.05,21),noise(P,.05,22)],-1)*7; n=noise(q@rot('x',31),.10,3); m=noise(q@rot('y',47),.21,9); return a*(-1.2*np.exp(-(n/.14)**2)-.7*np.exp(-(m/.16)**2)+.35*noise(P,.5,4))
def arm_sd(L,vox,fine=True,m=9.):
    s=1 if L else -1; a,e,w=(J[k+('L' if L else 'R')] for k in('arm','fore','hand')); P=np.array([a,e,w]); g=S3(P.min(0)-A(95,85,110),P.max(0)+A(95,85,75),vox,m=m); ax=nrm(e-a); fx=nrm(w-e); out=nrm(A(0,s,0)-ax*(ax[1]*s)); fw=np.cross(ax,out); fw=fw*np.sign(fw[0])
    g.limb([(a-ax*4,38,36),(lerp(a,e,.35),35,33),(lerp(a,e,.75),30,28),(e,26,25),(lerp(e,w,.28),30,29),(lerp(e,w,.65),25,25),(w,20,22)],12)
    g.ell(a+out*12+A(0,0,-4),(34,24,42),10); g.ell(lerp(a,e,.5)+fw*12,(22,22,36),9); g.ell(lerp(a,e,.5)-fw*12,(22,22,40),9); g.ell(lerp(e,w,.3)+out*8,(24,20,30),10); g.ell(e-fw*12,(15,17,15),6)
    if fine: g.band(lambda P:.5*relief(P))
    return g
def hand(L,vox):
    """returns the hand volume and the claw bases (point, direction, bend, length)"""
    w=J['handL' if L else 'handR']; T=[]
    if L:
        u=HDIR; up=nrm((w-C_H)-u*((w-C_H)@u)); n=np.cross(u,up); n=n*np.sign(n[1]+n[0]); c=lambda ang,r,al:C_H+u*al+(up*np.cos(np.radians(ang))+n*np.sin(np.radians(ang)))*r
        g=S3(C_H-A(85,85,80),C_H+A(85,85,95),vox); g.cap(w+A(0,0,6),lerp(w,C_H+up*30+n*14,.6),23,26,12); g.ell(C_H+up*24+n*21,(26,24,27),12); 
        for al in(-24,-8,8,24): g.cap(C_H+up*32+n*18+u*al*.8,c(64,37,al),13,12,7)
        for i,al in enumerate((-29,-10,9.5,28)):
            k=1-.06*abs(i-1.3); q=[c(62,37,al),c(112,33*k,al*1.02),c(180,30*k,al*1.02),c(243,28.5*k,al)]; r=[12,11,10.3,9.2]
            for j in range(3): g.cap(q[j],q[j+1],r[j],r[j+1],2.2)
            g.cap(lerp(w,C_H+up*30+n*14,.35)+up*17+u*al*.35,q[0]+up*7.5,3.4,4.6,3.5)      # tendon to the knuckle
            if i: v_=lerp(al,(-29,-10,9.5,28)[i-1],.5); g.cap(c(66,46,v_),c(112,45*k,v_*1.02),2.,2.8,2.5,op='-')
            for j,rr in((0,14.6),(1,12.8),(2,11.4)): g.ell(q[j],(rr,)*3,2.5)
            d=nrm(c(262,27,al)-c(236,28,al)); T.append((q[3]+d*4,d,up*.25-n*-.1,19,6.8))
        t=[C_H+up*26+u*22-n*2,c(-32,33,37),c(-78,30,30)]; g.cap(t[0],t[1],16,12.5,8); g.ell(t[1],(14,)*3,3); g.cap(t[1],t[2],12,10,3); d=nrm(t[2]-t[1]); T.append((t[2]+d*4,d,n*.3,20,7.5))
    else:
        h=nrm(A(.90,-.20,-.30)); nb=nrm(A(.25,-.22,1)-h*(A(.25,-.22,1)@h)); sd=np.cross(nb,h); sd=sd*np.sign(sd[1])
        g=S3(w-A(60,85,95),w+A(125,85,60),vox); pal=w+h*30; g.cap(w-h*6,w+h*14,21,22,10); R=np.stack([h,sd,nb],1); g.ell(pal,(28,28,15),12,R)
        for i,(o,sp,l) in enumerate(((21,.34,.95),(8,.12,1.08),(-7,-.12,1.05),(-21,-.38,.9))):
            k=w+h*(50-abs(o)*.22)+sd*o+nb*4; d1=nrm(h+sd*sp+nb*.22); d2=nrm(h*.72+sd*sp*.7-nb*.75); d3=nrm(h*.10+sd*sp*.3-nb); p1=k+d1*27*l; p2=p1+d2*23*l; p3_=p2+d3*13*l
            g.cap(w+h*22+sd*o*.8,k,11.5,11,7); g.cap(w+h*8+sd*o*.35+nb*13,k+nb*9.5,3.2,4.,3.5); g.ell(k+nb*1,(12.8,)*3,3); g.cap(k,p1,10.5,9.8,3); g.ell(p1+nb*1.5,(11.6,)*3,2.5); g.cap(p1,p2,9.6,9,2.2); g.ell(p2,(10.2,)*3,2.2); g.cap(p2,p3_,8.8,8,2); T.append((p3_-d3*2,d3,-h*.55,25,7))
        t0=w+h*18+sd*20-nb*4; t1=w+h*38+sd*40-nb*8; t2=t1+nrm(h*.8+sd*.35-nb*.6)*21; g.cap(t0,t1,16,12.5,9); g.ell(t1,(13.6,)*3,3); g.cap(t1,t2,11.3,9,2.5); d=nrm(h*.35-nb-sd*.15); T.append((t2-d*2,d,-h*.5,25,7.5))
    g.band(lambda P:skin(P,.22)+.16*noise(P,.25,9)); return g,T
def claw(b,d,bend,l,r,bone):
    t=np.linspace(0,1,14)[:,None]; C=b+d*l*t+np.asarray(bend)*l*.55*t**2; p=tube(C*K,lambda t:r*K*np.sqrt(np.clip(1-t**2.1,.004,1)),n=36,m=18,flat=.82,col=CLAW,rough=.35,bone=bone,name='claw'); p.col=p.col*(.7+1.1*p.t**2)[:,None]; return p
def ball(c,r,bone,col,name,n=8,metal=0.,rough=.5,sc=(1,1,1),R=None):
    a,b=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3)*sc
    return Part((np.asarray(c)+(D if R is None else D@np.asarray(R).T)*r)*K,grid_f(n,2*n,False,True),col,metal=metal,rough=rough,bone=bone,name=name).orient()
# ---------------------------------------------------------------- head
H=lambda px,y,row:pc(px,y,row)
def head_sd(vox,fine=True):
    g=S3(H(690,-85,320),H(495,85,105),vox,m=8)
    g.ell(H(596,0,196),(42,37,36),1); g.cap(H(612,0,205),H(668,0,215),46,56,20)
    g.cap(H(570,0,206),H(531,0,223.5),20.5,15.,12,1.16); g.ell(H(527,0,230),(12,12.5,13),6)          # muzzle
    for s in(1,-1):
        g.ell(H(566,s*15,193),(16,14,10),6,rot('x',s*-20)); g.cap(H(548,s*7,208),H(573,s*29,193.6),6.6,9.6,5)     # angry brow
        g.ell(H(589,s*27,217),(27,14,21),12); g.ell(H(549,s*11,231),(21,8.5,10),6); g.ell(H(531,s*6.2,238),(9,7,8),4)          # cheek, whisker pads
        g.ell(H(555.5,s*20.5,207.8),(12,9.5,7),2,rot('z',s*-28),op='-')
        g.cap(H(546.5,s*12,217.0),H(565,s*29,211.),2.9,3.4,2); g.cap(H(543,s*9,207),H(558,s*30,197.4),5.2,6.0,3); g.cap(H(551,s*17,221),H(569,s*31,221),3.2,4.5,4)          # lower lid
        g.cap(H(541,s*13,226),H(566,s*24,229),2.6,3,3)
        # ear: cone, hollow to the front and outside
        b=H(600,s*29,182); t=H(586,s*40,116); ax=nrm(t-b); f=nrm(A(.80,s*.60,.1)); f=nrm(f-ax*(f@ax)); R=np.stack([f,np.cross(ax,f),ax],1)
        for q in np.linspace(0,1,16):
            wd=21.5*(1-q)**.70*(1+.45*q)+.8; c=lerp(b,t,q)-f*5*q*(1-q)*2; g.ell(c,(max(wd*.55,1.4),wd,7),5,R)
        for q in np.linspace(.12,.84,13):
            wd=16.5*(1-q)**.78*(1+.45*q); c=lerp(b,t,q)-f*5*q*(1-q)*2+f*(wd*.62+1.6); g.ell(c,(wd*.62,wd*.74,6),1.5,R,op='-')
    for s in(1,-1): g.ell(H(634,s*31,212),(36,29,50),16)      # the mass of the mane behind the cheeks
    # open mouth: wedge from the corner to the front
    for q in np.linspace(0,1,15): x=lerp(574,520,q); z=lerp(244,261,q); h=lerp(8,17,q**.8); g.ell(H(x,0,z),(7,lerp(32,30,q),h),2,rot('y',18),op='-')
    # lower jaw
    for s in(1,-1):
        g.cap(H(597,s*24,240),H(574,s*16.5,267),12,7.5,7); g.cap(H(574,s*17.5,267),H(552,s*7,279),6.5,5.5,5); g.cap(H(577,s*21.5,234),H(572,s*20,256),4.2,4,4)
    for s in(1,-1):      # rolled dark lips round the corner of the mouth
        C=[H(*q) for q in((549,s*14,233.5),(562,s*20.5,233),(573,s*25,239),(575,s*24.5,248),(569,s*20,260),(559,s*12.5,271),(549,s*9,275))]
        for p_,q_ in zip(C[:-1],C[1:]): g.cap(p_,q_,2.9,2.9,1.2)
    g.ell(H(551,0,280),(9.5,10,6.5),4); g.cap(H(560,0,280),H(600,0,258),9,20,8,.8); g.ell(H(620,0,255),(36,34,36),16)
    for q in np.linspace(0,1,9): g.ell(H(lerp(590,556,q),0,lerp(246,268,q)),(7,lerp(14,7,q),lerp(9,5,q)),2,rot('y',30),op='-')     # throat and bed of the tongue
    g.ell(H(516.5,0,223.5),(9.5,12.,7.),2.5); g.ell(H(514.,0,229),(8.5,9.8,9.),3)                                     # nose
    for s in(1,-1): g.ell(H(506.5,s*5.4,227.5),(4.4,3.,2.8),1.,op='-'); g.cap(H(508,s*7.6,229),H(516,s*11.5,230.5),1.3,1.6,1.2,op='-')
    g.cap(H(505.5,0,229),H(515,0,244),.9,1.1,1,op='-')
    b=H(600,29,182); t=H(586,40,116); ax=nrm(t-b); f=nrm(A(.80,.60,.1)); f=nrm(f-ax*(f@ax)); o_=np.cross(ax,f); o_=o_*np.sign(o_[1]); [g.ell(lerp(b,t,q)+o_*w,(12,r_,r_*.9),.6,np.stack([f,o_,ax],1),op='-') for q,w,r_ in((.66,14.,4.6),(.72,11.5,3.2),(.50,17.5,2.6))]      # old notch in his left ear
    def snarl(P):
        P=np.asarray(P)
        x,y,z=P.T; p_=SX-x; r_=FL-z; ay=np.abs(y); u=(p_-532-.55*ay+3*noise(P,.07,33))/6.2; m=sst(528,538,p_)*sst(566,556,p_-.35*ay)*sst(240,233,r_)*sst(2,6,ay); w1=np.abs(np.sin(u*np.pi))**.6
        f=np.exp(-((ay-3.2-.10*(p_-548))/2.4)**2)*sst(541,552,p_)*sst(585,565,p_)*sst(222,212,r_); ch=(r_-222-.55*(p_-560)+3*noise(P,.06,35))/7.; c=(np.abs(np.sin(ch*np.pi))**.6-.45)*sst(556,564,p_)*sst(592,578,p_)*sst(212,220,r_)*sst(246,236,r_)*(ay>12)
        return 2.9*m*(w1-.45)-2.8*f+1.8*c
    if fine: g.band(snarl,8)
    if fine: g.band(lambda P:.35*skin(P,1.)*np.clip(1-(580-(SX-P[:,0]))*0,0,1)*sst(75,110,P[:,0])+.6*fhead(P)*(1-sst(80,112,P[:,0])),6)
    return g
def fhead(P): w=P+np.stack([noise(P,.04,1),noise(P,.04,2),noise(P,.04,3)],-1)*6; return 1.2*noise(w*[.25,1,.8],.22,5)+.7*noise(w*[.2,1,1],.5,8)
def mask_(P):      # a wolf's markings: lighter cheeks, muzzle sides and spots above the eyes, dark bridge and forehead
    x,y,z=P.T; p_=SX-x; r=FL-z; ay=np.abs(y); a=sst(212,232,r)*sst(640,600,p_)*sst(5,14,ay); b=np.exp(-(((p_-553)/12)**2+((ay-14)/8)**2+((r-196)/6)**2)); return np.clip(a+.8*b,0,1)
def head_col(p):
    P=p.v/K; x,y,z=P.T; px_=SX-x; r=FL-z; f=sst(585,545,px_)*sst(200,214,r); sk_=(1+.45*noise(P*[.22,1,1],.55,4)+.40*noise(P*[.18,1,1],1.1,8)+.25*noise(P,.12,6)).clip(.2); c=lerp(FUR*.95,hexc('#4a392e')*sk_[:,None],(f*.95)[:,None]); mk=mask_(P); c=lerp(c,hexc('#80664f')*sk_[:,None],(mk*.75)[:,None]); br=sst(9,4,np.abs(y))*sst(520,528,px_)*sst(600,570,px_)*sst(236,226,r); c=c*(1-.45*br)[:,None]; nose=np.exp(-(((px_-511)/13)**2+(y/15.5)**2+((r-226.5)/13)**2)**4); c=lerp(c,hexc('#17130f'),nose[:,None]); rough=lerp(.8,.5,nose)
    q=(px_-522)/(577-522); zm=lerp(259,243,q); hh=lerp(17,5,np.clip(1-np.clip(1-q,0,1)**.8,0,1)); g_=(np.abs(r-zm)<hh+3)&(np.abs(y)<lerp(10,18.5,np.clip(q,0,1)))&(px_>527)&(px_<592); n=p.normals(); m=np.clip(g_*((n[:,1]*np.sign(y)<.35)*1.),0,1); p.inner=np.clip(m*1.,0,1); c=lerp(c,hexc('#5a1f1c'),(m*.9)[:,None]); rough=lerp(rough,.3,m)
    from scipy.spatial import cKDTree; LP=spline(np.array([H(549,14,233.5),H(562,20.5,233),H(573,25,239),H(575,24.5,248),H(569,20,260),H(559,12.5,271),H(549,9,275),H(544,0,278)]),60); lip=np.clip(1.6-cKDTree(LP).query(np.c_[x,np.abs(y),z])[0]/3.6,0,1); c=lerp(c,CLAW*.6,(lip*.75)[:,None]); s=np.sign(y); ear=(r<176)&(n[:,0]>.15); c=lerp(c,hexc('#3a2c23')*(1+.5*noise(P*[1,1,.2],.6,14))[:,None].clip(.2),(ear*.8*(np.abs(y)>18))[:,None]); e_=np.exp(-((np.hypot((px_-556)/1.5,np.hypot(np.abs(y)-20,(r-207.5)*1.2))/11)**2)**1.5); c=c*(1-.6*e_)[:,None]; cv=np.clip(p.curv(2)*3,-1,1); c=c*(1+.5*np.clip(cv,0,1)-.65*np.clip(-cv,0,1))[:,None]; p.col=np.clip(c,.002,1); p.rough=rough; return p
def bits():
    P=[]
    for s in(1,-1):
        c=H(558.2,s*19.0,208.2); n=26; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3)@rot('z',s*17).T@rot('y',3).T
        p=Part((c+D*8.2)*K,grid_f(n,2*n,False,True),hexc('#e08a14'),rough=.12,bone='head',name='eye').orient(); q=aa.ravel(); iris=np.clip(1-q/.52,0,1); p.col=np.where((q<.52)[:,None],hexc('#f09a12')*(.55+.9*iris)[:,None],hexc('#7a3d0c')*np.clip(1.25-q*.9,.15,1)[:,None]); p.col[q<.17]=.003; p.glow=np.where((q>.17)&(q<.52),1.,0.); P.append(p)
        def tooth(b,t,r,bone,bow=0): b,t=A(*b),A(*t); P.append(tube(np.array([b,lerp(b,t,.5)+A(bow,0,0),t])*K,lambda q,r=r:K*r*np.sqrt(np.clip(1-q**1.7,.006,1)),n=18,m=12,col=hexc('#a58a5c')*lerp(.55,1.2,0) if False else hexc('#b8935f'),rough=.4,bone=bone,name='tooth')); q_=P[-1]; w_=q_.v/K; q_.col=np.clip(lerp(hexc('#4f3017')*np.ones((len(w_),3)),q_.col*(1+.35*noise(w_*[1,1,.4],.5,int(abs(b[0]*7))))[:,None],np.clip(q_.t*2.6-.25,0,1)[:,None]),.003,1)
        tooth(H(538.5,s*10.2,237),H(541,s*11.4,253),3.6,'head',2.4); tooth(H(547,s*7.0,279),H(543,s*8.6,268.5),2.9,'jaw',1.6)
        for i,(x,y,r,h) in enumerate(((524,1.6,243,4.2),(525,4.5,242.5,5),(527.2,6.9,242,6))): tooth(H(x,s*y,r-2),H(x-.6,s*y,r+h),1.7,'head')
        for x,y,r,h in((547,13.0,237,4.5+s*.8),(554,15.0,236,8.-s),(562.5,17.6,236,5.5+s*1.1)): tooth(H(x,s*y,r-3),H(x+1.5,s*y,r+h),3.,'head')
        for x,y,r,h in((544.5,1.7,276,3.4+s*.5),(545.2,4.4,276,4.4-s*.6),(557,10.2,275.5,4.6+s*.7),(565.5,14.0,270.5,6.6-s*.8)): tooth(H(x,s*y,r+3),H(x-1.2,s*y,r-h),2.5 if x>550 else 1.9,'jaw')
    t=tube(np.array([H(596,0,250),H(582,0,254),H(566,0,264),H(553,0,266),H(547,0,262)])*K,lambda q:K*np.interp(q,[0,.3,.8,1],[7,9,7,2]),n=60,m=28,flat=1.35,col=hexc('#6e2a29'),rough=.42,bone='jaw',name='tongue',up=(0,0,1)); v=t.v/K; t.v[:,2]-=K*2.2*np.exp(-(v[:,1]/2.2)**2); P.append(t); return P
# ---------------------------------------------------------------- cloth
def closed(pts,n): return cpoly(pts,1).__class__ and _cl(np.asarray(pts,float),n)
def _cl(P,n):
    from scipy.interpolate import CubicSpline
    Q=np.r_[P,P[:1]]; return CubicSpline(np.linspace(0,1,len(Q)),Q,bc_type='periodic')(np.linspace(0,1,n,endpoint=False))
def cloth_(p,seed):
    q=p.v/K; c=np.clip(p.curv(5)*3.,-1,1); st=noise(q,.7,seed)*.12+noise(q,1.3,seed+5)*.10+fbm(q,.04,4,seed+2)*.38+.22*noise(q*[1,1,.15],.45,seed+8); dt=np.clip(noise(q,.035,seed+12)*1.4-.1,0,1)*.45; p.col=np.clip(p.col*((1+st+.75*np.clip(c,0,1)-1.05*np.clip(-c,0,1)).clip(.12)*(1-dt))[:,None],.004,1); return p
def fringe(E,D,L,bone,name,seed,r=1.1,out=None):
    '''loose threads along an edge: points E, L long, D direction'''
    import pelz; rg=np.random.default_rng(seed); n=len(E); T=nrm(D+rg.normal(0,.16,(n,3))); N=nrm(out if out is not None else np.cross(T,A(0,1,0))+1e-3); l=L*rg.uniform(.35,1.25,n)*np.where(rg.random(n)<.12,1.7,1); p=pelz.locks(E,N,T,l,r*rg.uniform(.6,1.4,n),rg.normal(0,.05,n),bone,name,np.broadcast_to(GOLD*.62,(n,3)),seed); p.col=np.clip(p.col.mean(1,keepdims=True).clip(.05,.4),0,1)*np.ones(3); p.team[:]=1; return p
def scarf():
    n=int(900/V**.5); m=int(230/V**.5); h=lambda px_,f,r:p3(px_,228+np.sign(f)*np.interp(abs(f),[0,40,112],[0,38,86]),r)
    # rings, each: front, front-left, left, back-left, back, back-right, right, front-right
    R=[[h(592,0,302),h(610,46,270),h(676,80,212),h(735,66,196),h(766,0,212),h(742,-62,212),h(672,-76,236),h(608,-50,280)],
       [h(576,0,303),h(604,50,268),h(674,96,199),h(752,78,184),h(784,0,204),h(758,-76,204),h(672,-92,236),h(594,-62,286)],
       [h(564,-6,324),h(598,56,290),h(668,112,208),h(772,84,206),h(800,-6,240),h(772,-88,234),h(666,-101,262),h(580,-68,308)],
       [h(572,-12,350),h(604,48,322),h(662,112,232),h(778,74,248),h(800,-10,280),h(772,-88,262),h(662,-98,288),h(588,-70,334)],
       [h(588,-14,360),h(612,40,334),h(672,104,240),h(764,64,262),h(782,-12,298),h(758,-78,284),h(668,-88,304),h(602,-62,346)]]
    C=np.stack([_cl(np.array(r),n) for r in R],1); from scipy.interpolate import PchipInterpolator
    P=PchipInterpolator(np.linspace(0,1,5),C,axis=1)(np.linspace(0,1,m)); a=np.linspace(0,1,n,endpoint=False)[:,None]; v=np.linspace(0,1,m)[None]
    Q=np.stack([np.cos(2*np.pi*a)*60+0*v,np.sin(2*np.pi*a)*60+0*v,v*70+0*a],-1); w=noise(Q,.016,3)*1.5+noise(Q,.045,5)*.45
    c=v*4.4+w*.8+1.5*np.sin(2*np.pi*a+1)+.7*np.sin(6*np.pi*a+2); am=np.clip(.85+.8*noise(Q,.03,15),.25,1.5); wv_=np.sin(2*np.pi*a*round(n/5))*np.sin(2*np.pi*v*round(m/5)); d=.42*wv_+8.5*am*(np.abs(np.sin(c*np.pi/1.))**.75-.6)+2.6*noise(Q*[.4,.4,1],.13,27)+1.3*np.clip(.4+noise(Q,.04,41),0,1)*(np.abs(np.sin((c*2.6+a*4+w)*np.pi))**.7-.5)+.8*noise(Q,.10,19)+1.1*noise(Q*[.06,.06,1],.55,9)+.5*noise(Q*[.1,.1,1],1.2,10)
    hem=1+.10*noise(Q[:,:1]*0+np.stack([np.cos(2*np.pi*a)*60,np.sin(2*np.pi*a)*60,0*a],-1),.12,7)
    N=gnormals(P,True); c0=pc(680,0,270); sg=np.sign((N*(P-c0)).sum()); P=P+N*(sg*d)[...,None]
    jag=np.clip(noise(np.stack([np.cos(2*np.pi*a[:,0])*60,np.sin(2*np.pi*a[:,0])*60,0*a[:,0]],-1),.42,6),-.2,1)*13; P[:,-m//9:,2]-=np.linspace(0,1,m//9)[None]*jag[:,None] if P[:,-m//9:].shape[1]==m//9 else np.linspace(0,1,P[:,-m//9:].shape[1])[None]*jag[:,None]
    p=cloth_(sheet(P*K,.013,wu=True,c=c0*K,col=GOLD,rough=.92,team=1.,bone='chest',name='scarf'),1); vv=np.r_[np.tile(v[0],n),np.tile(v[0],n)]; aa=np.r_[np.repeat(a[:,0],m),np.repeat(a[:,0],m)]; ln=vv-.60-.05*np.sin(4*np.pi*aa); zz=(np.abs(((aa*34)%2)-1)-.5)*.13; k=(np.abs(ln)<.085)*((np.abs(np.abs(ln)-.076)<.010)|(np.abs(ln-zz)<.014))*(noise(p.v/K,.09,3)>-.55); p.col=lerp(p.col,hexc('#3a2010'),(1.*k)[:,None]); p.team=p.team*(1-k); p.col=np.clip(p.col*(1+.32*np.tile(wv_.ravel(),2)+.22*noise(p.v/K,.5,61))[:,None],.004,1)
    i=np.random.default_rng(3).integers(0,n,int(900)); i=i[(P[i,-1,0]>-60)]; return [p,fringe(P[i,-1],np.broadcast_to(A(0,0,-1.),(len(i),3)),21,'chest','fringe',11,1.2,nrm(P[i,-1]-c0))]
def cape():
    n=int(420/V**.5); m=int(620/V**.5); u=np.linspace(-1,1,n)[:,None]; v=np.linspace(0,1,m)[None]
    q=np.c_[u[:,0]*60,0*u[:,0],0*u[:,0]]; L=np.interp(u[:,0],[-1,-.75,-.5,-.2,.12,.35,.6,.85,1],[300,340,372,424,392,345,330,300,262]); L=L+26*noise(q,.11,3)+58*np.clip(np.abs(noise(q,.20,8))*2-.35,-.35,1)+22*noise(q,.6,4)
    r=205+(L[:,None]-205+205*0)*v; r=205+L[:,None]*v
    cy=np.interp(r,[200,300,420,520,640],[-10,-14,-12,-24,-38]); hw=np.interp(r,[200,240,330,440,520,640],[50,53,50,45,38,25]); e=np.sign(u)*np.abs(u)**3*(9*noise(np.stack([0*r,0*r+np.sign(u)*50,r],-1),.05,5)+5*noise(np.stack([0*r,0*r+np.sign(u)*50,r],-1),.14,6)); sw=lambda k,s_:((r/k+1.3*noise(np.stack([0*r,0*r+np.sign(u)*50,r],-1),.03,s_))%1.); e=e+np.sign(u)*np.abs(u)**5*sst(230,300,r)*(13*sw(74,3)+6*sw(31,6)-8); Y=cy+u*hw+e
    X=np.interp(r,[200,240,300,360,440,520,600,640],[772,800,812,816,826,840,850,854]); X=X-14*(np.abs(u)**2.2)
    Q=np.stack([Y,0*Y,r*.16],-1); w=noise(Q,.02,11); am=np.clip(.6+1.3*noise(Q,.035,14),.05,1.5); f=9*am*np.interp(r,[205,300,450],[.35,.8,1.])*(np.abs(np.sin((Y*.045+1.5*w+(r-300)*.0025)*np.pi/2*1.6))**.85-.55)+2.2*noise(np.stack([Y,0*Y,r],-1),.05,31)+2.6*noise(np.stack([Y,0*Y,r*.3],-1),.12,12); P=np.stack([SX-(X+f),-Y*-1,FL-r],-1)
    p=sheet(P*K,.009,c=pc(600,0,400)*K,col=GOLD,rough=.92,team=1.,bone='capeA',name='cape'); t=p.v/K; rr=FL-t[:,2]; line=(t[:,1]+22)-(rr-430)*-.28; bnd=np.abs(line)<15; ed=np.abs(np.abs(line)-13)<1.7; zz=np.abs(((rr*.09)%2)-1)*18-9; zg=np.abs(line-zz)<2.; k=(bnd&(ed|zg))*(noise(t,.12,3)>-.5); p.col=lerp(p.col,hexc('#3a2010'),(1.*k)[:,None]); p.team=p.team*(1-k); h_=noise(t*[0,1,.22],.075,57)+.35*noise(t*[0,1,.5],.22,52)+.22*noise(t*[0,1,1],.6,53); low=sst(330,560,rr); bad=(h_>.98-.24*low)&(rr>345); p.f=p.f[~bad[p.f].any(1)]; p=cloth_(p,2)
    rg=np.random.default_rng(5); i=rg.integers(0,n,520); E=P[i,-1]; j=rg.integers(m//5,m,420); j=np.where(rg.random(420)<.75,m-1,j); sd_=rg.integers(0,2,420); E2=P[np.where(sd_>0,n-1,0),j]; E=np.r_[E,E2]; D=np.r_[np.broadcast_to(A(0,0,-1.),(520,3)),np.stack([0*j,np.where(sd_>0,.55,-.55),0*j-1.],-1)]; return [p,fringe(E,D,np.r_[np.full(520,20.),np.full(420,11.)],'capeB','fringe',12,1.2,np.broadcast_to(A(-1.,0,0),(940,3)))]
def strap(C,N,w,th,bone,name,col=LEATH,bulge=.25,**k):
    """leather band along points C with outward normals N; w wide, th thick"""
    C,N=np.asarray(C,float),nrm(np.asarray(N,float)); T=nrm(np.gradient(C,axis=0)); B=nrm(np.cross(T,N)); s=np.linspace(-.5,.5,9); P=C[:,None]+B[:,None]*(s*w)[None,:,None]+N[:,None]*((.25-s**2)*th*bulge*4)[None,:,None]
    p=sheet(P*K,th*K,c=(C-N*30).mean(0)*K,col=col,rough=.75,bone=bone,name=name,**k); v=p.v/K; p.col=p.col*(1+.25*noise(v,.12,3)+.2*noise(v,.5,4))[:,None]; return p
def around(g,rowf,off,a0=0,a1=2*np.pi,n=160,c=(4,0)):
    a=np.linspace(a0,a1,n); z=FL-np.array([rowf(q) for q in a]); D=np.stack([np.cos(a),np.sin(a),0*a],-1); r=np.full(n,170.); B=np.c_[c[0]+0*a,c[1]+0*a,z]
    for _ in range(70): r-=np.clip(g.at(B+D*r[:,None])-off,-6,9)*.75
    return B+D*r[:,None],D
def rivets(C,N,step,r,bone,off=2.,side=0.,col=BRONZE):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; T=nrm(np.gradient(C,axis=0)); B=nrm(np.cross(T,N)); out=[]
    for q in np.arange(step/2,s[-1],step): i=int(np.searchsorted(s,q)); out.append(ball(C[i]+N[i]*off+B[i]*side,r,bone,col,'rivet',7,.8,.45))
    return out
def tusk(pts,r,bone,wraps=((.02,.30),),flat=.92):
    p=tube(np.array(pts)*K,lambda t:K*np.interp(t,[0,.25,.6,.85,1],[r,r*1.02,r*.78,r*.4,r*.05]),n=110,m=32,flat=flat,col=IVORY,rough=.45,bone=bone,name='tusk'); v=p.v/K; ck=np.exp(-(noise(v,.10,3)/.05)**2); p.col=p.col*(1+.18*noise(v,.35))[:,None]*(1-.45*ck)[:,None]*lerp(np.array([.5,.38,.28]),np.ones(3),np.clip(p.t*3.2,0,1)[:,None])*(1-.25*sst(.8,1,p.t))[:,None]; out=[p]
    C=spline(np.array(pts,float),200); T,X,Y=frames(C)
    for a,b in wraps:
        k=int(4+(b-a)*10); th=np.linspace(0,2*np.pi*k,k*26); q=a+(b-a)*th/th[-1]; i=(q*199).astype(int); rr=r*1.02+2.6; c=C[i]+X[i]*(np.cos(th)*rr*flat)[:,None]+Y[i]*(np.sin(th)*rr)[:,None]; w_=tube(c*K,3.6*K,n=len(c),m=10,raw=True,disp=lambda t_,a_:K*(.55*noise(np.stack([t_*k*40,np.cos(a_)*3,np.sin(a_)*3],-1),.35,5)+.35*np.sin(a_*2+t_*k*9)),col=hexc('#46281b'),rough=.88,bone=bone,name='wrap'); x_=w_.v/K; w_.col=np.clip(w_.col*(1+.55*noise(x_,.16,4)+.45*noise(x_,.6,8))[:,None],.004,1); hi=np.clip(1.5*noise(x_,.3,12)-.35,0,1); w_.col=lerp(w_.col,hexc('#7a5a42'),(hi*.6)[:,None]); out.append(w_)
    return out
def belts():
    g=torso_low(); P=[]; row=lambda a:np.interp(np.cos(a),[-1,1],[396,417]); 
    for off,dr,w,th in((3,0,20,5),(5,-15,13,5),(6,9,12,5)): C,N=around(g,lambda a:row(a)+dr+3*np.sin(2*a+dr),off); P.append(strap(C,N,w,th,'hips','belt',DLEA if dr else LEATH)); P+=rivets(C,N,26,2.2,'hips',3.5) if not dr else []
    f=around(g,lambda a:417,14,0,.1,2)[0][0]; 
    p=ball(f,22,'hips',BRONZE,'buckle',28,.85,.42,(.42,1,1)); v=(p.v/K-f)/22; rr=np.hypot(v[:,1],v[:,2]); d=np.exp(-((rr-.86)/.06)**2)*-1.6+.5*noise(p.v/K@rot('x',33),.13,5)+.35*noise(p.v/K@rot('x',20),.4,6); p.v[:,0]+=K*d*(v[:,0]>0); p.col=p.col*(1+.35*noise(p.v/K,.12,7))[:,None]; P.append(p)
    # cross strap: from the right shoulder under the scarf to the left hip
    a=np.linspace(-.9,1.35,90); C,N=around(g,lambda q:np.interp(q,[-.9,0,.75,1.35],[318,352,392,412]),3.5,-.9,1.35,90); P.append(strap(C,N,17,5,'chest','strap',LEATH)); P+=rivets(C,N,34,2.2,'chest',3.5)
    P.append(ball(C[40]+N[40]*3,1,'chest',BRONZE,'plate',12,.8,.5,(4,9,11)))
    # teeth hanging from the belt at his left
    for i,(yy,l) in enumerate(((34,34),(48,58),(62,54))):
        aa=np.arctan2(yy,58); c,n=around(g,lambda q:426,16,aa,aa+.02,2); c=c[0]+n[0]*7; P+=tusk([c,c+A(16,4,-l*.45),c+A(22,9 if i else -4,-l)],5.2+i*.7*(i>0),'hips',((.0,.28),)); 
    return P
def flap(g,a,w,l,r0,tip,name,bone,seed,col=DLEA,th=4.5,flare=.8,ragged_=0,team=0.,off=9,rough=.8,rim=True):
    """hanging piece at angle a (radians, 0 = front): w half width at the belt, l length, tip = how pointed (0..1)"""
    nu=int(70 if not ragged_ else 130); nv=int(90 if not ragged_ else 150); u=np.linspace(-1,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; q=np.stack([u[:,0]*w,0*u[:,0]+seed*31,0*u[:,0]],-1)
    L=l*(1-tip*np.abs(u[:,0])**1.25); L=L+(ragged_*(noise(q,.13,seed)+.8*np.clip(np.abs(noise(q,.3,seed+2))*2-.4,-.4,1)) if ragged_ else 0); L=np.broadcast_to(L,(nu,))[:,None]
    wd=w*(1+.18*np.sin(np.pi*np.clip(v*1.1,0,1))+(.12*v)); base,_=around(g,lambda q:r0,off,a-1.2,a+1.2,121); an=a+u*wd/np.linalg.norm(base[60,:2]-A(4,0)); ia=(an-(a-1.2))/2.4*120; B=np.stack([np.interp(ia,np.arange(121),base[:,k]) for k in range(3)],-1); D=np.stack([np.cos(an),np.sin(an),0*an],-1)
    s=L*v; out=s*flare*.62*(1-.25*v); P=B+D*(out)[...,None]; P[...,2]=FL-r0-s*np.sqrt(np.clip(1-(flare*.5)**2,.3,1)); P0=P.copy()
    fold=(noise(np.stack([u*w*1.+0*v,0*u+0*v+seed*7,s*.12],-1),.11,seed+4)*6*v if ragged_ else 1.2*noise(P,.05,seed)+.8*noise(P,.16,seed+1)); P=P+D*np.asarray(fold)[...,None]
    p=sheet(P*K,th*K,c=(pc(676,0,r0))*K,col=col,rough=rough,team=team,bone=bone,name=name); x=p.v/K; c_=np.clip(p.curv(4)*3,-1,1); p.col=p.col*(1+.3*noise(x,.10,seed)+.25*noise(x,.33,seed+3)+.4*np.clip(c_,0,1)-.5*np.clip(-c_,0,1))[:,None]; out=[p]
    if rim:
        e=np.r_[P[0],P[:,-1],P[::-1][0][::-1]] ; e=e+nrm(e-pc(676,0,r0)*[1,1,0]-A(0,0,1)*e[:,2:])*1.5; out.append(tube(e*K,2.8*K,n=len(e),m=8,raw=True,col=LEATH*1.15,rough=.7,bone=bone,name='rim'))
    return out
def skirt():
    g=torso_low(); P=[]; q=np.radians
    for i,(a,w,l,rg) in enumerate(((8,30,118,24),(-28,24,66,18),(38,26,60,18),(-62,30,72,20),(66,30,70,20),(-96,30,78,20),(98,30,72,20),(-130,32,104,24),(132,32,112,24),(-158,18,120,24),(158,18,92,22))): P+=flap(g,q(a),w,l,424,.12,'rag','skirtF' if abs(a)<90 else 'skirtB',40+i,RED,3.,.62 if abs(a)>20 else .30,rg,off=6,rough=.92,rim=False)
    for i,(a,w,l,t,f) in enumerate(((-34,34,58,.55,1.0),(36,33,56,.5,1.0),(-72,36,64,.5,1.15),(74,36,64,.5,1.15),(-112,38,64,.5,1.15),(114,38,64,.5,1.15),(-150,30,54,.5,.95),(150,30,54,.5,.95),(-4,31,74,.62,.72))): P+=flap(g,q(a),w,l,420,t,'flap','skirtF' if abs(a)<90 else 'skirtB',60+i,DLEA,5.,f,off=9+(i%2)*2.5+(4 if i==8 else 0))
    return P
# ---------------------------------------------------------------- shoulder armour
PROF=np.array([(56,206),(76,193),(100,194),(122,208),(140,232),(151,260),(156,290),(155,320)],float)      # sideways, row
def pad():
    P=[]; from scipy.interpolate import CubicSpline
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PROF,axis=0),axis=1))]; pr=CubicSpline(s/s[-1],PROF); nu=int(200/V**.5); nv=int(110/V**.5); f=np.linspace(-1,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]
    for i,(a,b,off,ph,Rx) in enumerate(((.0,.34,9,1.38,56),(.22,.56,5.,1.45,64),(.45,.79,0.,1.45,67),(.68,1.,-5,1.22,61))):
        t=a+(b-a)*v; t=t*np.ones_like(f); y,r=np.moveaxis(pr(t),-1,0); d=pr(t,1); n=np.stack([-d[...,1],d[...,0]],-1); n=n/np.linalg.norm(n,axis=-1,keepdims=True); n=n*np.where((n[...,1:]*1>0),-1,1) if False else n*-1; n=np.where((n[...,0:1]*(y[...,None]-84)+(-n[...,1:])*1.*(300-r[...,None]))<0,-n,n); lift=off+9*v**2.2; y=y+n[...,0]*lift; r=r+n[...,1]*lift
        phi=f*ph; tipd=(15 if i==3 else 9)*np.exp(-((np.abs(f)-.86)/.13)**2)*v**2-(0 if i<3 else 6)*np.exp(-(f/.5)**2)*v**2; Y0=80.; X=(SX-703)+Rx*np.sin(phi)*(1+.05*v); Y=Y0+(y-Y0)*np.where(y>Y0,np.cos(phi)**.74,1.); Z=FL-(r+tipd+(1-np.cos(phi))*74*(1.-.42*t)); S=np.stack([X,Y,Z],-1)
        ck=noise(S,.045,30+i)+.4*noise(S,.12,33+i); rl=1.2*noise(S,.07,5+i)+.7*noise(S,.2,8+i)-2.2*np.exp(-(ck/.05)**2)*(noise(S,.03,40+i)>.05); N=gnormals(S); 
        e,h_,_=cells((S.reshape(-1,3)-A(SX-703,66,FL-300)),38.,70+i,9.); cr=(np.exp(-(e/1.3)**2)*(h_[:,2]>.3)).reshape(S.shape[:2]); rl=rl-2.2*cr+1.4*(h_[:,1].reshape(cr.shape)-.5); bt=np.minimum(1-np.abs(f)+0*v,(1-v)*1.0+0*f); rl=rl+1.5*np.exp(-((bt-.10)/.03)**2)
        p=sheet(S*K,.021,disp=rl*K,edge=.012,c=A(SX-703,66,FL-300)*K,col=hexc('#4b4138'),rough=.66,metal=.5,bone='armL',name='pad'); x=p.v/K; c2=np.tile(cr.ravel(),2); e2=np.tile(sst(.16,.02,bt).ravel(),2); p.col=p.col*(1-.7*c2)[:,None]; p.col=lerp(p.col,hexc('#33291f'),(.4+.5*noise(x,.05,3)).clip(0,1)[:,None])*(1+.4*noise(x,.18,4)+.35*noise(x,.7,14))[:,None].clip(.2); f_=fbm(x,.05,4,12+i); rs=np.clip(sst(.04,.14,f_)*(.7+.6*noise(x,.35,13))+.5*c2+.45*e2*sst(-.1,.2,noise(x,.1,15)),0,1); p.col=lerp(p.col,hexc('#5f2f18')*(1+.5*noise(x,.5,16))[:,None].clip(.3),(rs*.75)[:,None]); p.metal=np.clip(.55-rs*.6-.4*c2,0,1); p.rough=np.clip(.66+.22*rs+.14*noise(x,.12,77)+.1*noise(x,.7,78),.42,.95); cv=np.clip(p.curv(6)*2,-1,1); p.col=lerp(p.col*(1-.6*np.clip(-cv-.1,0,1))[:,None],hexc('#85786a'),(.55*np.clip(cv*1.6-.5+.3*noise(x,.1,9),0,1))[:,None]); p.col*=(1-.35*sst(.25,0,np.r_[np.tile(v[0],nu),np.tile(v[0],nu)]))[:,None]; p.col=lerp(p.col,hexc('#7d6c5a'),(e2*np.clip(.45+.8*noise(x,.13,51),0,1)*.75)[:,None]); P.append(p)
        ns=nrm(S-A(SX-703,66,FL-300)); e=np.r_[S[0][::1],S[:,-1],S[-1][::-1]]+np.r_[ns[0],ns[:,-1],ns[-1][::-1]]*2.5; P.append(tube(e*K,3.5*K,n=len(e),m=12,raw=True,flat=.8,col=hexc('#5a4632'),rough=.55,metal=.4,bone='armL',name='rim'))
        for j in range(4,nu,nu//9): P.append(ball(S[j,int(nv*.86)]+ns[j,int(nv*.86)]*5,2.6,'armL',BRONZE,'rivet',7,.8,.45))
        if i<3:      # lashing
            for jf in(.13,.87): c=S[int(nu*jf)]; nn=ns[int(nu*jf)]; k=slice(int(nv*.35),nv); P.append(tube((c[k]+nn[k]*5+A(0,0,0))*K,3.6*K,n=nv-int(nv*.35),m=8,raw=True,col=hexc('#4a2418'),rough=.8,bone='armL',name='wrap'))
    h=lambda px_,f,r:p3(703+(px_-703)*1.0,f-20,r+3)
    P+=tusk([h(650,322,238),h(622,306,248),h(598,290,274),h(594,285,300),h(604,289,324)],11.5,'armL',((.10,.34),)); P+=tusk([h(662,352,264),h(634,338,270),h(606,321,298),h(598,312,330),h(612,314,360)],14,'armL',((.10,.34),))
    P+=tusk([h(746,322,238),h(768,308,250),h(784,298,278),h(784,294,306)],10.5,'armL',((.08,.34),)); P+=tusk([h(738,344,258),h(762,334,268),h(782,322,294),h(782,312,330)],12.5,'armL',((.08,.34),))
    # small guard on the right shoulder
    P+=tusk([h(664,184,236),h(634,176,244),h(612,170,268),h(614,172,304)],10,'armR',((.05,.36),)); P+=tusk([h(735,196,234),h(758,185,242),h(772,174,264),h(768,170,292)],10,'armR',((.05,.36),))
    g=S3(p3(760,115,282)-A(10,10,10),p3(640,205,215)+A(10,10,14),max(V*.8,1.)); b=S3(*[(-190,-230,350),(120,20,640)],3.,m=30.); b.ell(J['armR']+A(0,-6,-2),(42,32,48),1); b.ell(pc(716,0,242),(62,68,50),20)
    x,y,z=np.meshgrid(*g.ax,indexing='ij'); q=np.stack([x,y,z],-1).reshape(-1,3); d=b.at(q)
    e=np.hypot((q[:,0]-(SX-702))/48,(q[:,1]+68)/25)-1; g.d=np.maximum(np.abs(d-13)-3.4,e*24+2*noise(q,.08,3)).reshape(g.n).astype(F); g.band(lambda P:.9*noise(P,.12,4)+.5*noise(P,.4,5),5); P.append(g.mesh('guard','armR',DLEA,1,1,rough=.75)); return P
def bracers():
    P=[]
    for L in(True,False):
        g=arm_sd(L,3.,False,30.); n='L' if L else 'R'; e,w=J['fore'+n],J['hand'+n]; ax=nrm(w-e); u=nrm(np.cross(ax,A(0,1,.1))); v=np.cross(ax,u)
        def ring(t,off,til=0.,k=90):
            a=np.linspace(0,2*np.pi,k); D=u*np.cos(a)[:,None]+v*np.sin(a)[:,None]; c=lerp(e,w,t)+ax*(til*np.cos(a+1))[:,None]; r=np.full(k,80.)
            for _ in range(60): r-=np.clip(g.at(c+D*r[:,None])-off,-6,9)*.75
            return c+D*r[:,None],D
        ts=np.linspace(.22,.98,26) if L else np.linspace(.30,.96,22); S=np.stack([ring(t,3.5)[0] for t in ts],1); q=S+0; rl=1.6*noise(q,.09,3)+1.*noise(q*[1,1,3],.12,5); p=sheet(S*K,.014,disp=rl*K,c=lerp(e,w,.6)*K,col=DLEA,rough=.8,bone='fore'+n,name='bracer'); p.col=p.col*(1+.3*noise(p.v/K,.15,2))[:,None]; P.append(p)
        for i,t in enumerate((.26,.43,.60,.77,.93) if L else(.33,.52,.72,.92)):
            C,N=ring(t,8,5*(-1)**i); P.append(strap(C,N,12.5 if L else 13,4.5,'fore'+n,'strap',LEATH)); P+=rivets(C,N,24,2.1,'fore'+n,3.2)
            if i in(0,4,3): P.append(tube((C+N*2-ax*7)*K,2.3*K,n=90,m=8,raw=True,col=hexc('#4a2418'),rough=.8,bone='fore'+n,name='wrap'))
        if L:      # two knives on the outside
            for i,yy in enumerate((-.36,.34)):
                a=np.arctan2((A(.62,.8,0)@v),(A(.62,.8,0)@u))+yy; D=u*np.cos(a)+v*np.sin(a); c=lambda t:lerp(e,w,t)+D*46.; q0,q1=c(.02+.06*i),c(.88+.04*i); d=nrm(q1-q0); bn=np.cross(d,D)
                l=np.linalg.norm(q1-q0); t=np.linspace(0,1,40)[:,None]; w_=5.6*np.sqrt(np.clip(1-((t-.15)/.86).clip(0)**3,0.002,1)); base=q0+d*(l*.42)
                S=base+d*l*.58*t+0; S=np.stack([S+bn*w_*k for k in np.linspace(-1,1,9)],1)+D*(2.2*(1-np.abs(np.linspace(-1,1,9))))[None,:,None] if False else np.stack([S+bn*w_*k+D*2.4*(1-abs(k)) for k in np.linspace(-1,1,9)],1); P.append(sheet(S*K,.007,c=(base-D*20)*K,col=STEEL,rough=.35,metal=.9,bone='foreL',name='knife'))
                P.append(tube(np.array([q0+d*4,q0+d*l*.38])*K,lambda t:K*(4.6+.5*np.sin(t*40)),n=60,m=14,col=hexc('#5a2a1c'),rough=.7,bone='foreL',name='grip')); P.append(ball(q0+d*2,6,'foreL',IVORY,'pommel',12,0,.4,(1,1,1))); P.append(tube(np.array([base-bn*9-d*2,base+bn*9-d*2])*K,2.7*K,n=12,m=10,col=BRONZE,rough=.45,metal=.8,bone='foreL',name='guard2'))
                for tt in(.46,.72): z=q0+d*l*tt; th=np.linspace(-1.2,1.2,16)[:,None]; P.append(strap(z+bn*np.sin(th)*11+D*(np.cos(th)*8-3),nrm(bn*np.sin(th)+D*np.cos(th)),8,3,'foreL','strap',LEATH))
    return P
# ---------------------------------------------------------------- hammer
BREAK={1:[((98,-42,-40),(.62,-.55,-.62)),((106,53,26),(.75,.66,.1))],-1:[((-103,38,-42),(-.7,.45,-.62)),((-102,-48,37),(-.55,-.8,.35))]}      # broken corners: point, direction (head's own axes)
CRK={1:22.,-1:-14.}; FAC={1:-1,-1:1}
def cells(q,size,seed,warp=5.):
    from scipy.spatial import cKDTree
    rg=np.random.default_rng(seed); n=int(np.prod(A(250,190,190)/size)); pt=rg.uniform(A(-125,-95,-95),A(125,95,95),(n,3)); w=q+warp*np.stack([noise(q,.07,seed+1),noise(q,.07,seed+2),noise(q,.07,seed+3)],-1)
    d,i=cKDTree(pt).query(w,k=2); h=rg.random((n,4)); return d[:,1]-d[:,0],h[i[:,0]],((w-pt[i[:,0]])*(h[i[:,0],1:]*2-1)).sum(1)/size
def hammer():
    """built along its own axes (u head axis, h haft), then put into the left hand"""
    v=V*.8; ha=HDIR; hd=nrm(A(-.28,.45,-.87)-ha*(A(-.28,.45,-.87)@ha)); si=np.cross(ha,hd); R=np.stack([hd,si,ha],1); c0=C_H+ha*HLEN; P=[]; tc=np.arctan2(A(1,0,.15)@ha,A(1,0,.15)@si)      # local x = head axis, y = side, z = haft
    def put(p): p.v=((p.v/K)@R.T+c0)*K; return p.orient()
    def block(sg,seed):
        lo=(26,-86,-86) if sg>0 else (-112,-86,-86); hi=(112,86,86) if sg>0 else (-26,86,86); g=S3(lo,hi,v); x,y,z=np.meshgrid(*g.ax,indexing='ij'); q=np.stack([x,y,z],-1).reshape(-1,3); X=q[:,0]*sg; a=np.abs(q[:,1]); b=np.abs(q[:,2]); w=68+1.5*sst(40,70,X)-3*sst(98,108,X)-3*sst(44,36,X)+2.5*noise(q*[.3,1,1],.03,seed+50)
        n=1.6*noise(q,.018,seed)+.35*noise(q,.05,seed+1); rd=np.hypot(a,b); d=rd-w; d=np.logaddexp(d/1.2,np.maximum(X-104-2*noise(q,.03,seed+2),36-X)/1.2)*1.2+n*.8
        m=np.abs(d)<12; qq=q[m]; th=np.arctan2(qq[:,2],qq[:,1]); da=(th-tc+np.pi)%(2*np.pi)-np.pi; e1,h1,t1=cells(qq,17.,seed); e2,h2,t2=cells(qq,42.,seed+5)
        ed=np.clip(((rd[m]-w[m])+9)/9,0,1)*sst(86,103,X[m]); chip=np.clip(noise(qq,.05,seed+7)*2.4-.7,0,1)*13*ed+np.clip(noise(qq,.10,seed+8)*3-1.1,0,1)*3*ed
        fl=fbm(qq,.035,3,seed+60); flk=-.7*sst(.05,.075,fl)-.6*sst(.14,.165,fl)-.35*sst(.05,.12,fl)*noise(qq,.35,seed+43)          # rust stands off in thin layers
        dent=2.4*sst(.45,.7,h2[:,0])*sst(1,16,e2)-1.8*sst(.3,.1,h1[:,3])*sst(0,7,e1)          # hammer blows of the smith, old dents
        pit=(1.0*np.clip(noise(qq,.6,seed+71)-.5,0,1)+1.*np.clip(noise(qq,.3,seed+72)-.55,0,1))*sst(-.1,.3,noise(qq,.05,seed+75)); sc=np.exp(-(noise(qq@rot('x',37)*[.12,1,1],.22,seed+73)/.022)**2)*(noise(qq,.04,seed+74)>.15)*1.1
        big=0*da
        for c_,n_ in BREAK[sg]: n_=nrm(A(*n_)); big=np.maximum(big,(qq-A(*c_))@n_+3*(h1[:,0]-.5)*2+4*noise(qq,.06,seed+20))
        crk=0*da
        if sg<0:       # deep crack across the upper end
            ln=da*66-(X[m]-78)*-1.15+7*noise(np.c_[qq[:,0],0*da,0*da],.06,seed+9)+3.5*noise(qq,.16,seed+10)-4; crk=np.clip(1.4-np.abs(ln)/lerp(2.5,8.5,sst(48,96,X[m])),0,1)*24*(rd[m]>28)
        else:          # a piece is missing from the lower rim
            pc_=A(106,np.cos(tc+.25)*60,np.sin(tc+.25)*60); crk=np.clip((27+7*noise(qq,.07,seed+9)+5*(h1[:,1]-.5)-np.linalg.norm((qq-pc_)*[.9,1,1],axis=1)),0,20)
        d[m]=np.maximum(d[m]+.4+flk-.5*dent+pit*.35+sc*.7+.4*t1+chip*.42+crk,np.where(big>0,big*.8,-99)); g.d=d.reshape(g.n).astype(F); p=g.mesh('iron','itemL',hexc('#57524d'),1,1,rough=.5,metal=1.); q=p.v/K; X=q[:,0]*sg; rd_=np.hypot(q[:,1],q[:,2])
        e1,h1,_=cells(q,17.,seed); fl=fbm(q,.035,3,seed+60); W=68+1.5*sst(40,70,X)-3*sst(98,108,X)-3*sst(44,36,X)+2.5*noise(q*[.3,1,1],.03,seed+50); gone=sst(5,11,W-rd_)*sst(100,95,X)        # torn metal inside crack and break
        edge=np.exp(-(((W-rd_)-1)/5)**2)*np.exp(-((X-102)/5)**2); wear=np.clip(1.25*edge*(.8+.7*noise(q,.10,seed+30))+.42*sst(.45,.7,noise(q@rot('x',29)*[.10,1,1],.35,seed+36))*sst(.1,.45,noise(q,.045,seed+37)),0,1)
        rust=np.clip(sst(.05,.09,fl)*(.62+.38*sst(-.3,.3,noise(q,.35,seed+43)))+.75*sst(.20,.5,noise(q,.33,seed+42))*sst(-.10,.05,fl)+.6*gone,0,1)*(1-.7*wear); pit=sst(.45,.7,noise(q,.6,seed+71))
        steel=hexc('#544e48')*(1+.28*(h1[:,1]-.5)+.22*noise(q,.05,seed+31)+.18*noise(q*[2,.3,.3],.5,seed+32))[:,None]; steel=lerp(steel,hexc('#a39a8e'),(wear*.85)[:,None])
        rc=lerp(hexc('#24160f'),hexc('#643318'),np.clip(.15+.45*sst(.13,.17,fl)+.7*noise(q,.12,seed+40)+.9*noise(q,.4,seed+41),0,1)[:,None])
        p.col=np.clip(lerp(steel,rc,rust[:,None])*(1-.35*pit)[:,None]*(1-.6*gone)[:,None],.003,1); p.rough=np.clip(.46+.10*noise(q,.12,seed+33)+.10*noise(q*[1.6,.25,.25],.6,seed+34)+rust*.45-wear*.12+.2*pit,.28,.95); p.metal=np.clip(1.-rust*1.05-gone*.4,0,1); return put(p)
    P+=[block(1,3),block(-1,17)]
    g=S3((-46,-66,-66),(46,66,66),v); g.cap((-60,0,0),(60,0,0),55,55,1); g.cut(lambda q:np.abs(q[:,0])-44); 
    def st(q):
        e,h,t=cells(q,24.,61); f,k,o=cells(q,11.,62); return 1.6*noise(q,.05,63)+.35*noise(q,.4,65)+3.*(h[:,0]-.5)-3.2*t-.9*o-4.2*np.exp(-(e/1.9)**2)-1.0*np.exp(-(f/1.)**2)*(k[:,0]>.5)
    g.band(st,8); p=g.mesh('stone','itemL',STONE,1,1,rough=.9); q=p.v/K; cv=np.clip(p.curv(2)*4,-1,1); e,h,_=cells(q,24.,61); p.col=np.clip(p.col*(.75+.6*h[:,1]+.3*noise(q,.4,7)+.6*np.clip(cv,0,1)-.7*np.clip(-cv,0,1))[:,None]*(1-.6*np.exp(-(e/2.2)**2))[:,None],.003,1); P.append(put(p))
    a=np.linspace(0,2*np.pi,240,endpoint=False)
    for x0,til,k0 in((-33,.10,3),(33,-.05,5)):
        s=np.linspace(-9.5,9.5,28); S=np.stack([x0+s[None]+60*til*np.cos(a+k0)[:,None]+1.8*noise(np.stack([np.cos(a)*60,np.sin(a)*60,0*a],-1),.05,k0)[:,None],np.cos(a)[:,None]*(60+0*s)[None],np.sin(a)[:,None]*(60+0*s)[None]],-1); p=sheet(S*K,.022,disp=K*(1.1*noise(S,.08,3)+.5*noise(S,.3,4)+1.8*(np.abs(s)>6.5)[None]),wu=True,edge=.010,c=(0,0,0),col=IRON*.85,rough=.6,metal=.7,bone='itemL',name='band'); p.col=lerp(p.col,hexc('#553421'),np.clip(.55+.9*noise(p.v/K,.07,15)+.4*noise(p.v/K,.3,16),0,1)[:,None]*.6)*(1+.3*noise(p.v/K,.2,5))[:,None]; p.rough[:]=.6; p.metal[:]=.65; P.append(put(p))
        for q in np.arange(16)/16*2*np.pi: (P.append(put(ball((x0+60*til*np.cos(q+k0),np.cos(q)*67,np.sin(q)*67),4.,'itemL',hexc('#4a3d30'),'rivet',10,.5,.6))) if int(q*10+k0)%7 else None)
    s=np.linspace(-8.5,8.5,24); S=np.stack([-76+s[None]+20*np.cos(a+2.2)[:,None]+2.2*noise(np.stack([np.cos(a)*60,np.sin(a)*60,0*a],-1),.05,9)[:,None],np.cos(a)[:,None]*(71.5+0*s)[None],np.sin(a)[:,None]*(71.5+0*s)[None]],-1); S[...,1:]*=(1+.022*noise(S,.04,8))[...,None]; p=sheet(S*K,.022,disp=K*(1.1*noise(S,.08,3)+.5*noise(S,.3,4)+1.6*(np.abs(s)>6)[None]),wu=True,edge=.010,c=(0,0,0),col=IRON*.85,rough=.6,metal=.65,bone='itemL',name='clamp'); p.col=lerp(p.col,hexc('#553421'),np.clip(.55+.9*noise(p.v/K,.07,15)+.4*noise(p.v/K,.3,16),0,1)[:,None]*.85); P.append(put(p))
    for k_,q in enumerate(np.arange(17)/17*2*np.pi):      # the crooked band over the crack, two rivets lost
        if k_ not in(4,11): P.append(put(ball((-76+20*np.cos(q+2.2),np.cos(q)*75.5,np.sin(q)*75.5),4.2,'itemL',hexc('#4a3d30'),'rivet',10,.5,.6)))
    for sg,face in():      # iron clamp across the crack
        zc=CRK[sg]; t=np.linspace(-1,1,60); C=np.stack([sg*(80+3*t),0*t,zc+t*30],-1) if sg>0 else np.stack([sg*(80+3*t),zc+t*30,0*t],-1); ax=1 if sg>0 else 2; C[:,ax]=face*(67.5+2*(1-t**8)); N=np.zeros_like(C); N[:,ax]=face; b_=strap(C,N,17,5,'itemL','clamp',IRON); b_.col=lerp(b_.col,hexc('#5a2c16'),np.clip(.4+noise(b_.v/K,.12,sg+4),0,1)[:,None]); b_.metal[:]=.4; b_.rough[:]=.8; P.append(put(b_)); P+=[put(ball(C[i]+N[i]*4,4.6,'itemL',hexc('#4a3d30'),'rivet',10,.5,.6)) for i in(7,52)]
    # haft: from the socket to the pommel
    top=-(HLEN+74); n=int(520/V**.5); C=np.stack([0*np.linspace(0,1,n),0*np.linspace(0,1,n),np.linspace(-50,top,n)],-1); C[:,0]=2.5*np.sin(np.linspace(0,5,n))*np.sin(np.linspace(0,np.pi,n))
    def w(tt,aa): q=np.stack([np.cos(aa)*16,np.sin(aa)*16,tt*300*.10],-1); return K*(1.0*noise(q,.16,3)+1.1*noise(q,.4,4)-2.0*np.exp(-(noise(q*[1,1,.7],.12,6)/.06)**2)+.8*noise(np.stack([0*tt,0*tt,tt*300],-1),.03,8))
    p=tube(C*K,16.*K,n=n,m=int(150/V**.5),raw=True,disp=w,col=WOOD,rough=.8,bone='itemL',name='haft'); q=p.v/K; p.col=p.col*(1+.45*noise(q*[1,1,.08],.35,5)+.2*noise(q,.05,6))[:,None]*(1+.6*np.clip(p.curv(2)*3,-1,1))[:,None]; P.append(put(p))
    def cuff(z0,z1,r,k,col,rr): t=np.linspace(0,1,60); return put(tube(np.stack([0*t,0*t,lerp(z0,z1,t)],-1)*K,lambda t:K*(r+rr*np.exp(-((t-.12)/.07)**2)+rr*np.exp(-((t-.88)/.07)**2)+rr*.6*np.exp(-((t-.5)/.06)**2)),n=60,m=60,raw=True,disp=lambda tt,aa:K*.6*noise(np.stack([np.cos(aa)*20,np.sin(aa)*20,tt*30],-1),.12,k),col=col,rough=.5,metal=.75,bone='itemL',name='cuff'))
    P.append(cuff(-46,-84,21,3,hexc('#4a3424'),3.5)); P.append(cuff(-66,-73,25,4,IRON,1.)); P.append(cuff(top+26,top+4,19,5,hexc('#4a2c1c'),3)); P[-1].metal[:]=.3; P[-1].rough[:]=.8; p=ball((0,0,top+2),19,'itemL',WOOD*.8,'haftend',26,0,.85,(1,1,.42)); p.v+=K*.9*noise(p.v/K,.25,4)[:,None]*p.normals(); P.append(put(p))
    for z0,z1,k in((-96,-128,1.),(-150,-176,-1.),(46+top,96+top,1.),(-HLEN+38,-HLEN+52,1.)):      # old leather windings
        nt_=max(2,int(abs(z1-z0)/7)); th=np.linspace(0,2*np.pi*nt_,nt_*40); t=th/th[-1]; rr=18.6+.5*np.sin(th*3.1); P.append(put(tube(np.stack([np.cos(th*k)*rr,np.sin(th*k)*rr,lerp(z0,z1,t)],-1)*K,3.9*K,n=len(th),m=10,raw=True,flat=.55,col=hexc('#4a2a1a'),rough=.85,bone='itemL',name='wrap')))
    top+=0
    for q in np.arange(9)/9*2*np.pi: P.append(put(ball((np.cos(q)*20.5,np.sin(q)*20.5,top+15),2.4,'itemL',hexc('#6a5a42'),'rivet',8,.7,.45)))
    return P
def _x():pass
def tail_core():
    p=tube(np.array([pc(738,0,452),pc(762,0,490),pc(792,0,550),pc(824,0,618),pc(836,0,668),pc(832,0,700)])*K,lambda t:K*np.interp(t,[0,.2,.55,.8,1],[20,22,25,18,3]),n=150,m=48,col=FUR,rough=.85,bone='tail1',name='tail'); return p
def patina(P,names,amp=1.,edge='#80604a',seed=0):      # old leather and skin: stains, grain, scuffed edges, dark creases
    for p in P:
        if p.name not in names: continue
        x=p.v/K; q=fbm(x,.05,4,seed+3); g_=noise(x,.55,seed+5); f_=noise(x,1.2,seed+6); k=(1+amp*(.75*q+.32*g_+.22*f_)).clip(.25,2.2); c=p.col*k[:,None]; cv=np.clip(p.curv(3)*3,-1,1); sc=np.exp(-(noise(x@rot('x',31)*[.12,1,1],.5,seed+9)/.03)**2)*(noise(x,.07,seed+10)>.1)
        hi=np.clip(1.2*np.clip(cv-.12,0,1)*(.6+noise(x,.2,seed+11))+.45*sc,0,.75)*amp; c=lerp(c,hexc(edge),hi[:,None]); p.col=np.clip(c*(1-.6*amp*np.clip(-cv,0,1))[:,None],.003,1); p.rough=np.clip(p.rough+.10*g_+.08*q-.06*hi,.35,.95)
    return P
def body():
    P=[]; g=torso_sd(V); p=g.mesh('body','chest',FUR,1,1,rough=.85); z=FL-p.v[:,2]/K; f=sst(700,722,z)*sst(655,628,SX-p.v[:,0]/K); cv=np.clip(p.curv(3)*3,-1,1); p.col=lerp(p.col,lerp(FUR,SKIN,.6),(f*.8)[:,None])*(1+.3*noise(p.v/K*[.3,1,1],.5,4))[:,None]*(1-.5*f*np.clip(-cv,0,1)+.3*f*np.clip(cv,0,1))[:,None]; P.append(p)
    for s in(1,-1):
        for y0,y1,x1,r in((132,137,616,14),(148,164,602,15),(163,190,607,15),(176,208,626,13.5)): P.append(claw(pc(x1+1,s*y1,733),nrm(A(1,s*(y1-150)*.006,-.05)),A(0,0,-.95),29,7.8,'toes'+'LR'[s<0]))
    for p in P:
        r_=FL-p.v[:,2]/K; y_=p.v[:,1]/K; k_=lerp(1.,.80,sst(672,712,r_)); m_=np.abs(y_); p.v[:,1]=np.sign(y_)*np.where(r_>672,156+(m_-156)*k_,m_)*K
    for L in(True,False):
        n='LR'[not L]; p=arm_sd(L,V).mesh('arm','fore'+n,FUR,1,1,rough=.85); P.append(p); g,T=hand(L,V*.6); p=g.mesh('hand','hand'+n,SKIN,1,1,rough=.7); cv=np.clip(p.curv(3)*4,-1,1); x_=p.v/K; p.col=np.clip(p.col*(.88+.28*noise(x_,.07,4)+.18*noise(x_,.35,5)+.45*np.clip(cv,0,1)-.5*np.clip(-cv,0,1))[:,None],.004,1); hp=[p]+[claw(b,d,bd,l,r,'claw'+n) for b,d,bd,l,r in T]; o_=(C_H if L else J['handR'])*K; k_=.92 if L else .87
        for h_ in hp: h_.v=o_+(h_.v-o_)*k_
        P+=hp
    P.append(tail_core()); return patina(P,('hand',),.8,'#8a6c5a',40)
def hwarp(v):
    P=v/K; x,y,z=P.T; f=np.clip(x-(SX-588),0,None); y=y*lerp(1.,.87,sst(585,540,SX-x))*(1+.13*np.exp(-((SX-x-560)/22)**2-((FL-z-205)/15)**2))*lerp(1.,.88,sst(226,268,FL-z)*sst(640,600,SX-x))*lerp(1.,.93,sst(660,610,SX-x)*sst(176,190,FL-z)); return np.stack([x+f*.18,y,z+f*.01],-1)*K
def head():
    P=[head_col(head_sd(V*.45).mesh('head','head',SKIN,1,1,rough=.8))]+bits()
    for p in P: p.raw=p.v.copy(); p.v=hwarp(p.v)
    import malen; malen.paint(P[0])
    return P
def fur():
    import pelz; return pelz.all_()
GROUPS=dict(body=body,head=head,scarf=lambda:scarf()+cape(),belts=belts,skirt=skirt,pad=pad,bracers=bracers,hammer=hammer,fur=fur)
_g=dict(GROUPS); GROUPS.update(belts=lambda:patina(_g['belts'](),('belt','strap','flap'),1.,'#7a563c',50),skirt=lambda:patina(_g['skirt'](),('flap',),1.1,'#7d5c42',60),bracers=lambda:patina(_g['bracers'](),('bracer','strap','wrap'),1.,'#83583a',70),hammer=lambda:patina(_g['hammer'](),('haft','band','cuff'),.8,'#7f6248',80))
def load(ks=None,force=()):
    P=[]; os.makedirs(CACHE,exist_ok=True)
    for k in ks or GROUPS:
        f=f'{CACHE}/{k}_{V}.pkl'
        if k in force or not os.path.exists(f): t=time.time(); p=GROUPS[k](); pickle.dump(p,open(f,'wb')); print(k,len(p),'parts',sum(len(x.v) for x in p),'points',round(time.time()-t,1),'s',flush=True)
        P+=pickle.load(open(f,'rb'))
    return P
if __name__=='__main__': load(sys.argv[1:] or [k for k in GROUPS if k!='fur'],sys.argv[1:] or GROUPS)
