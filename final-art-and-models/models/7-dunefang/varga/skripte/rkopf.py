"""Wolf head volume, taken from Rauk (modelle/rauk/skripte/rauk.py) without his ears; works in his sheet pixels."""
from sdr import *
from rauk import FUR,SKIN,CLAW,skin,hexc
# ---------------------------------------------------------------- head
H=lambda px,y,row:pc(px,y,row)
def head_sd(vox,fine=True):
    g=S3(H(690,-85,320),H(495,85,105),vox,m=8)
    g.ell(H(596,0,196),(42,37,36),1); g.cap(H(612,0,205),H(668,0,215),46,56,20)
    g.cap(H(570,0,206),H(531,0,223.5),20.5,15.,12,1.16); g.ell(H(527,0,230),(12,12.5,13),6)          # muzzle
    for s in(1,-1):
        g.ell(H(566,s*15,193),(16,14,10),6,rot('x',s*-20)); g.cap(H(548,s*7,208),H(573,s*29,192.),8.2,9.8,5)     # angry brow
        g.ell(H(589,s*27,217),(27,14,21),12); g.ell(H(549,s*11,231),(21,8.5,10),6); g.ell(H(531,s*6.2,238),(9,7,8),4)          # cheek, whisker pads
        g.ell(H(555.5,s*20.5,207.8),(12,9.5,7),2,rot('z',s*-28),op='-')
        g.cap(H(546.5,s*12,219.),H(565,s*29,215.),2.7,3.0,2); g.cap(H(543,s*8,203),H(557,s*30,191.5),7.0,6.2,6); g.cap(H(551,s*17,221),H(569,s*31,221),3.2,4.5,4)          # lower lid
        g.cap(H(541,s*13,226),H(566,s*24,229),2.6,3,3)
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
    def snarl(P):
        P=np.asarray(P)
        x,y,z=P.T; p_=SX-x; r_=FL-z; ay=np.abs(y); u=(r_-214-.62*(p_-532)+3*noise(P,.07,33))/5.6; m=sst(528,538,p_)*sst(557,545,p_-.30*ay)*sst(240,233,r_)*sst(206,215,r_)*sst(2,6,ay); w1=np.abs(np.sin(u*np.pi))**1.1
        f=np.exp(-((ay-3.2-.10*(p_-548))/2.4)**2)*sst(541,552,p_)*sst(585,565,p_)*sst(222,212,r_); ch=(r_-222-.55*(p_-560)+3*noise(P,.06,35))/7.; c=(np.abs(np.sin(ch*np.pi))**1.3-.5)*sst(556,564,p_)*sst(592,578,p_)*sst(212,220,r_)*sst(246,236,r_)*(ay>12)
        br=(np.abs(np.sin((p_-528+.35*ay+2.5*noise(P,.09,37))/6.8*np.pi))**.9-.62)*sst(526,533,p_)*sst(553,544,p_)*sst(15,8,ay)*sst(226,216,r_)      # folds across the bridge
        st_=(np.abs(np.sin((r_+.50*ay+3*noise(P,.05,39))/6.4*np.pi))**1.1-.6)*sst(203,195,r_)*sst(166,178,r_)*sst(34,22,ay)*sst(2,7,ay)*sst(612,592,p_)      # furrows over the brows; folds driven by the depth made hard terraces there
        return 1.35*st_+2.1*m*(w1-.55)-2.6*f+.45*c+1.8*br
    if fine: g.band(snarl,8)
    if fine: g.band(lambda P:.35*skin(P,1.)*np.clip(1-(580-(SX-P[:,0]))*0,0,1)*sst(75,110,P[:,0])+.6*fhead(P)*(1-sst(80,112,P[:,0])),6)
    return g
def fhead(P): w=P+np.stack([noise(P,.04,1),noise(P,.04,2),noise(P,.04,3)],-1)*6; return 1.2*noise(w*[.25,1,.8],.22,5)+.7*noise(w*[.2,1,1],.5,8)
def mask_(P):      # a wolf's markings: lighter cheeks, muzzle sides and spots above the eyes, dark bridge and forehead
    x,y,z=P.T; p_=SX-x; r=FL-z; ay=np.abs(y); a=sst(212,232,r)*sst(640,600,p_)*sst(5,14,ay); b=np.exp(-(((p_-553)/12)**2+((ay-14)/8)**2+((r-196)/6)**2)); return np.clip(a+.8*b,0,1)
def head_col(p):
    P=p.v/K; x,y,z=P.T; px_=SX-x; r=FL-z; f=sst(585,545,px_)*sst(200,214,r); sk_=(1+.45*noise(P*[.22,1,1],.55,4)+.40*noise(P*[.18,1,1],1.1,8)+.25*noise(P,.12,6)).clip(.2); c=lerp(FUR*.95,hexc('#4a392e')*sk_[:,None],(f*.95)[:,None]); mk=mask_(P); c=lerp(c,hexc('#80664f')*sk_[:,None],(mk*.75)[:,None]); br=sst(9,4,np.abs(y))*sst(520,528,px_)*sst(600,570,px_)*sst(236,226,r); c=c*(1-.45*br)[:,None]; cs=np.clip(-p.curv(3)*4,0,1)*sst(524,532,px_)*sst(582,566,px_)*sst(246,238,r)*sst(196,206,r); c=c*(1-.8*cs)[:,None]; nose=np.exp(-(((px_-511)/13)**2+(y/15.5)**2+((r-226.5)/13)**2)**4); c=lerp(c,hexc('#17130f'),nose[:,None]); rough=lerp(.8,.5,nose)
    q=(px_-522)/(577-522); zm=lerp(259,243,q); hh=lerp(17,5,np.clip(1-np.clip(1-q,0,1)**.8,0,1)); g_=(np.abs(r-zm)<hh+3)&(np.abs(y)<lerp(10,18.5,np.clip(q,0,1)))&(px_>527)&(px_<592); n=p.normals(); m=np.clip(g_*((n[:,1]*np.sign(y)<.35)*1.),0,1); p.inner=np.clip(m*1.,0,1); c=lerp(c,hexc('#5a1f1c'),(m*.9)[:,None]); rough=lerp(rough,.3,m)
    from scipy.spatial import cKDTree; LP=spline(np.array([H(549,14,233.5),H(562,20.5,233),H(573,25,239),H(575,24.5,248),H(569,20,260),H(559,12.5,271),H(549,9,275),H(544,0,278)]),60); lip=np.clip(1.6-cKDTree(LP).query(np.c_[x,np.abs(y),z])[0]/3.6,0,1); c=lerp(c,CLAW*.6,(lip*.75)[:,None]); s=np.sign(y); ear=(r<176)&(n[:,0]>.15); c=lerp(c,hexc('#3a2c23')*(1+.5*noise(P*[1,1,.2],.6,14))[:,None].clip(.2),(ear*.8*(np.abs(y)>18))[:,None]); e_=np.exp(-((np.hypot((px_-556)/1.5,np.hypot(np.abs(y)-20,(r-207.5)*1.2))/11)**2)**1.5); c=c*(1-.88*e_)[:,None]; cv=np.clip(p.curv(2)*3,-1,1); c=c*(1+.5*np.clip(cv,0,1)-.65*np.clip(-cv,0,1))[:,None]; p.col=np.clip(c,.002,1); p.rough=rough; return p
def bits():
    P=[]
    for s in(1,-1):
        c=H(558.2,s*19.0,208.2); n=90; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3)@rot('z',s*17).T@rot('y',3).T
        p=Part((c+D*8.2)*K,grid_f(n,2*n,False,True),hexc('#e08a14'),rough=.12,bone='head',name='eye').orient(); q=aa.ravel(); p.winkel=q; p.dreh=bb.ravel(); iris=np.clip(1-q/.52,0,1); p.col=np.where((q<.52)[:,None],hexc('#f09a12')*(.55+.9*iris)[:,None],hexc('#7a3d0c')*np.clip(1.25-q*.9,.15,1)[:,None]); p.col[q<.17]=.003; p.glow=np.where((q>.17)&(q<.52),1.,0.); P.append(p)
        def tooth(b,t,r,bone,bow=0): b,t=A(*b),A(*t); P.append(tube(np.array([b,lerp(b,t,.5)+A(bow,0,0),t])*K,lambda q,r=r:K*r*np.sqrt(np.clip(1-q**1.7,.006,1)),n=18,m=12,col=hexc('#a58a5c')*lerp(.55,1.2,0) if False else hexc('#b8935f'),rough=.4,bone=bone,name='tooth')); q_=P[-1]; w_=q_.v/K; q_.col=np.clip(lerp(hexc('#4f3017')*np.ones((len(w_),3)),q_.col*(1+.35*noise(w_*[1,1,.4],.5,int(abs(b[0]*7))))[:,None],np.clip(q_.t*2.6-.25,0,1)[:,None]),.003,1)
        tooth(H(538.5,s*10.2,237),H(541,s*11.4,253),3.6,'head',2.4); tooth(H(547,s*7.0,279),H(543,s*8.6,268.5),2.9,'jaw',1.6)
        for i,(x,y,r,h) in enumerate(((524,1.6,243,4.2),(525,4.5,242.5,5),(527.2,6.9,242,6))): tooth(H(x,s*y,r-2),H(x-.6,s*y,r+h),1.7,'head')
        for x,y,r,h in((547,13.0,237,4.5+s*.8),(554,15.0,236,8.-s),(562.5,17.6,236,5.5+s*1.1)): tooth(H(x,s*y,r-3),H(x+1.5,s*y,r+h),3.,'head')
        for x,y,r,h in((544.5,1.7,276,3.4+s*.5),(545.2,4.4,276,4.4-s*.6),(557,10.2,275.5,4.6+s*.7),(565.5,14.0,270.5,6.6-s*.8)): tooth(H(x,s*y,r+3),H(x-1.2,s*y,r-h),2.5 if x>550 else 1.9,'jaw')
    t=tube(np.array([H(596,0,250),H(582,0,254),H(566,0,264),H(553,0,266),H(547,0,262)])*K,lambda q:K*np.interp(q,[0,.3,.8,1],[7,9,7,2]),n=60,m=28,flat=1.35,col=hexc('#6e2a29'),rough=.42,bone='jaw',name='tongue',up=(0,0,1)); v=t.v/K; t.v[:,2]-=K*2.2*np.exp(-(v[:,1]/2.2)**2); P.append(t); return P
