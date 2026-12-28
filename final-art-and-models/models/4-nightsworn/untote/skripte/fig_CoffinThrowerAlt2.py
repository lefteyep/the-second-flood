"""UN_CoffinThrower, Sargschleuder: Torsionsschleuder auf einem Leichenwagen, Wurfarm aus einem Riesenknochen, brennender Steinsarg, zwei Grabwaechter an der Winde."""
from untot import *
import sdfkit,untot,fig_GraveGuardAlt as GG
H=4.2;FORMAT=(1300,1200)
fig=Fig('CoffinThrower');part=fig.part
FEIN=1.7      # Maschine ist gross: Gitterweiten hier anheben, damit DETAIL=1 bei etwa 9 Mio. Dreiecken bleibt
def sdf(name,mat,bone,lo,hi,h): return fig.sdf(name,mat,bone,lo,hi,h*FEIN)
MATS={
 'holz':dict(a='#4B3F38',b='#221C1A',rough=.76,metal=0,f=8,bump=2.2,bf=62,edge='#94836E',ew=.6,dirt='#0C0907',dw=.95),
 'feuer0':dict(emit='#CDDED9',es=2.7),'feuer1':dict(emit='#B4CCC6',es=1.7),'feuer2':dict(emit='#9DB9B4',es=1.0),'feuer3':dict(emit='#7F9E9B',es=.62),
 'borte':dict(a='#A8A79E',b='#6E6C68',rough=.55,metal=.55,f=30,bump=.5,bf=420,edge='#D8D3C2',ew=.5,dirt='#1A161B',dw=.8),
 'stein':dict(a='#7E7D7C',b='#4C4D51',rough=.86,metal=0,f=5,bump=2.6,bf=48,edge='#B9B6AE',ew=.75,dirt='#15151A',dw=.95),
 'seil':dict(a='#857659',b='#5A4D38',rough=.9,metal=0,f=9,bump=.8,bf=220,edge='#AB9C7C',ew=.4,dirt='#1C150D',dw=.95),
 'riese':dict(a='#C0B394',b='#7E6B4C',rough=.6,metal=0,f=6,bump=2.2,bf=60,edge='#E6DDC4',ew=.45,dirt='#2A2015',dw=.95,sss=.04),
}
# ---------- Grundmasse ----------
WR,WF,WY=.72,.57,.905                      # Radien, Spur
XR,XF=-.65,1.00                            # Achsen
PV=V(.40,0,1.42);AW=np.radians(46)         # Drehpunkt, Winkel des Arms ueber der Waagerechten
AD=V(-np.cos(AW),0,np.sin(AW));AN=V(np.sin(AW),0,np.cos(AW));AR=np.stack([V(0,1,0),AD,AN],-1).astype(F)   # lokal: x quer, y entlang, z Wurfseite
def arm(P): return (P-PV)@AR
def aw(x,y,z): return PV+AR@V(x,y,z)
WX,WZ=-1.64,1.18                           # Winde
# ---------- Hilfen ----------
def grain(q,ax,amp=.0022,f=16,seed=0):
    s=[1,1,1];s[ax]=.05;k=q*V(*s);n=fbm(k,f,3,seed);m=fbm(k,f*2.9,2,seed+4);c=np.maximum(F(.07)-np.abs(noise(k,f*1.3,seed+9)),0)*F(14)*sstep(.0,.35,noise(q,2.2,seed+11));return F(amp*1.1)*n+F(amp*1.0)*m+F(amp*2.0)*c
def hx(x,y): x,y=np.abs(x),np.abs(y);return np.maximum(x*F(.8660)+y*F(.5),y)
def beam(P,a,b,w,h,up=(0,0,1),ch=.012,seed=0,amp=.0022):
    a,b=V(*a),V(*b);L=np.linalg.norm(b-a);R=basis(b-a,up);q=(P-(a+b)/2)@R;w_=F(.004)*noise(q,5,seed);dx=np.abs(q[:,0])-F(w)+w_;dy=np.abs(q[:,1])-F(h)+w_;d=np.maximum(np.maximum(dx,dy),(dx+dy+F(ch))*F(.7071))
    return slab(d,q[:,2],L/2,.008)+grain(q,2,amp,18,seed)
def band(P,a,b,t,w,h,wd=.022,th=.006,up=(0,0,1)):
    """Eisenband um einen Balken"""
    a,b=V(*a),V(*b);R=basis(b-a,up);q=(P-lerp(a,b,F(t)))@R;d=np.maximum(np.abs(q[:,0])-F(w),np.abs(q[:,1])-F(h));r=slab(np.abs(d-F(th*.4))-F(th),q[:,2],wd,.003)
    m=np.abs(q);return U(r,ell(m,(w+th*1.3,0,0),(th*1.1,wd*.42,wd*.42)),ell(m,(0,h+th*1.3,0),(wd*.42,th*1.1,wd*.42)))+F(.001)*fbm(P,34,3)
def sweep(path,rad,m=10):
    path=np.asarray(path,F);n=len(path);rad=np.broadcast_to(np.asarray(rad,F),(n,)).copy();rad[0]=rad[-1]=1e-4
    T=norm(np.gradient(path,axis=0));u=norm(np.cross(T[0],(.31,.2,.93)));Us=[]
    for t in T: u=norm(u-t*(u@t));Us.append(u)
    Us=np.array(Us);Vs=np.cross(T,Us);a=np.arange(m)*2*np.pi/m;v=path[:,None]+rad[:,None,None]*(np.cos(a)[None,:,None]*Us[:,None]+np.sin(a)[None,:,None]*Vs[:,None])
    I=np.arange(n*m).reshape(n,m);A=I[:-1];B=np.roll(A,-1,1);D=I[1:];C=np.roll(D,-1,1);q=np.stack([A,B,C,D],-1).reshape(-1,4);return v.reshape(-1,3).astype(F),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype(np.int32)
def rope(pts,r,seed=0,turn=None):
    """Dreischlaegiges Seil"""
    p=resample(pts,r*.42*DETAIL**.5);n=len(p);T=norm(np.gradient(p,axis=0));u=norm(np.cross(T[0],(.31,.2,.93)));Us=[]
    for t in T: u=norm(u-t*(u@t));Us.append(u)
    Us=np.array(Us);Vs=np.cross(T,Us);s=np.r_[0,np.cumsum(ln(np.diff(p,axis=0)))];w=s/(r*(turn or 6.2))*2*np.pi;r1=r*(1+.05*noise(p,30,seed))
    return join([sweep(p+(np.cos(w+k*2.0944)*r1*.50)[:,None]*Us+(np.sin(w+k*2.0944)*r1*.50)[:,None]*Vs,r1*.56,max(6,int(11/DETAIL**.5))) for k in range(3)])
def coil(c,ax,R,L,n,r,seed=0,k0=0.):
    """Seilwickel um eine Achse"""
    c=V(*c);z=norm(V(*ax));x=norm(np.cross(z,(.0,.1,1) if abs(z[2])<.9 else (1,0,0)));y=np.cross(z,x);t=np.linspace(0,1,int(n*26));a=t*n*2*np.pi+k0
    return rope(c+z*((t-.5)*L)[:,None]+(np.cos(a)*R)[:,None]*x+(np.sin(a)*R)[:,None]*y,r,seed)

# ---------- Raeder: Achse = y, Mitte 0 ----------
def wheel(R,ns,hw=.048):
    def wood(q):
        x,y,z=q.T;r=np.sqrt(x*x+z*z);a=np.arctan2(z,x);st=2*np.pi/ns;af=a-np.round(a/st)*F(st);u=r*np.cos(af);w=r*np.sin(af);yy=y-F(.030)*(1-r/F(R))
        rim=slab(np.abs(r-F(R-.062))-F(.045),y,hw,.012);nf=ns/2;am=(a/(2*np.pi/nf)+.25);j=np.abs(am-np.round(am))*F(2*np.pi/nf)*r;rim=np.maximum(rim,-(j-F(.0022)));gq=np.stack([a*F(R*.05),r,y],-1);rim=rim+F(.0036)*fbm(gq,30,3)
        cv=np.maximum(np.abs(r-F(R-.062))-F(.016),np.abs(np.abs(y)-F(hw))-F(.007));rim=np.maximum(rim,-cv)
        t=np.clip((u-.10)/(R-.20),0,1);sr=np.interp(t,[0,.08,.14,.17,.22,.50,.72,.78,.82,.86,.90,1],[.034,.034,.026,.036,.025,.030,.022,.034,.034,.022,.028,.032]).astype(F)
        sp=np.maximum(np.maximum(hx(w,yy*F(1.05))-sr,F(.08)-u),u-F(R-.08))*F(.85)+F(.0034)*fbm(np.stack([u*.06,w+np.round(a/st),yy],-1),34,3)
        hr=np.interp(y,[-.13,-.11,-.055,-.05,.05,.055,.13,.17],[.075,.085,.090,.118,.118,.095,.078,.070]).astype(F);hub=np.maximum(np.maximum(r-hr,y-F(.165)),-y-F(.125))*F(.8)+F(.0016)*fbm(np.stack([a*.09,r,y*.06],-1),30,3)
        return U(rim,sp,hub)
    def iron(q):
        x,y,z=q.T;r=np.sqrt(x*x+z*z);a=np.arctan2(z,x);ty=slab(np.abs(r-F(R-.0095))-F(.0095)-F(.0018)*noise(q,16,3),y,hw+.004,.004);st=2*np.pi/ns;af=(a/st+.5);af=(af-np.round(af))*F(st)
        nl=ell(np.stack([r*np.sin(af),y,r*np.cos(af)-F(R)],-1),(0,0,0),(.013,.013,.007));return U(ty,nl)+F(.0014)*fbm(q,40,3)
    def silver(q):
        x,y,z=q.T;r=np.sqrt(x*x+z*z);a=np.arctan2(z,x);nf=ns/2;am=(a/(2*np.pi/nf)+.25);am=(am-np.round(am))*F(2*np.pi/nf);u,w=r*np.cos(am),r*np.sin(am);ay=np.abs(y)
        cl=slab(np.maximum(np.abs(w)-F(.040)+F(.10)*np.abs(u-F(R-.062)),np.abs(u-F(R-.062))-F(.047)),ay-F(hw),.0065,.003);bt=ell(np.stack([np.abs(w)-F(.022),ay-F(hw+.006),np.abs(u-F(R-.062))-F(.022)],-1),(0,0,0),(.0075,.006,.0075))
        b=[slab(np.abs(r-F(rr))-F(.006),y-F(yc),.012,.003) for yc,rr in((-.092,.090),(-.056,.112),(.058,.110),(.108,.088),(.150,.077))]
        h=hx(x,z);cp=np.maximum(np.maximum(h-F(.072)+F(.55)*np.maximum(y-F(.185),0),y-F(.222)),F(.158)-y)*F(.85);cw=slab(crown2d(x,z+F(.004),.034),y-F(.222),.007,.002)
        k=af=a/F(np.pi/3);kf=(k-np.round(k))*F(np.pi/3);bo=ell(np.stack([r*np.cos(kf)-F(.058),y-F(.205),r*np.sin(kf)],-1),(0,0,0),(.009,.009,.009));return U(cl,bt,*b,cp,cw,bo)+F(.0009)*fbm(q,42,3,2)
    return wood,iron,silver
for nm,R,xc,ns in(('R',WR,XR,14),('F',WF,XF,12)):
    c=V(xc,WY,R)
    for (mt,h),fn in zip((('holz',.0036),('iron',.0040),('silver',.0028)),wheel(R,ns)):
        sdf(f'rad{nm}_{mt}',mt,'wheel'+nm,c+V(-R-.02,-.16,-R-.02),c+V(R+.02,.25,R+.02),h)(lambda P,fn=fn,c=c:fn(P-c))

# ---------- Fahrgestell ----------
LB=[((-1.80,.46,.855),(1.55,.46,.855))]
@sdf('gestell','holz','root',(-1.85,-.01,.40),(1.60,.80,1.02),.0050)
def _(P):
    d=beam(P,*LB[0],.052,.072,seed=1);d=U(d,beam(P,(XR,-.8,WR),(XR,.76,WR),.070,.070,seed=2),beam(P,(XF,-.8,WF),(XF,.76,WF),.062,.062,seed=3),beam(P,(XF,-.60,.735),(XF,.60,.735),.080,.045,seed=4))
    for x in(-1.74,-1.10,-.1,.45,1.49): d=np.minimum(d,beam(P,(x,-.52,.865),(x,.52,.865),.045,.060,seed=int(x*10)+30))
    x,y,z=P.T;k=(x+1.76)/F(.148);i=np.floor(k);fr=np.abs(k-np.round(k))*F(.148);off=F(.006)*noise(np.stack([i*3.3,i*0,i*0],-1).astype(F),1.,3)
    pl=np.maximum(np.maximum(np.abs(z-F(.945)-off)-F(.018),np.abs(y)-F(.63)-off*2),np.maximum(-x-F(1.76),x-F(1.52)));pl=np.maximum(pl,F(.004)-fr)*F(.95)+grain(P,1,.0022,16,8);return np.minimum(d,pl)
@sdf('gestelleisen','iron','root',(-1.85,-.01,.40),(1.60,.80,1.02),.0042)
def _(P):
    a,b=LB[0];d=U(*[band(P,a,b,t,.052,.072,.024,.007) for t in(.02,.20,.31,.38,.55,.76,.90,.985)]);d=U(d,band(P,(XR,-.8,WR),(XR,.8,WR),.92,.070,.070,.03,.008),band(P,(XF,-.8,WF),(XF,.8,WF),.92,.062,.062,.03,.008),band(P,(XR,-.8,WR),(XR,.8,WR),.66,.070,.070,.02,.008))
    d=U(d,cyl(P,(XR,.6,WR),(XR,1.10,WR),.034,.006),cyl(P,(XF,.6,WF),(XF,1.10,WF),.030,.006));q=P-V(XF,0,.683);r=ln(q[:,:2]);d=U(d,slab(np.abs(r-F(.24))-F(.03),q[:,2],.010,.003),slab(np.abs(r-F(.24))-F(.028),q[:,2]+F(.03),.010,.003))
    for s in(-1,1): d=U(d,tube(P,[(XR+s*.42,.46,.79),(XR+s*.10,.50,.68),(XR,.50,.64)],[.014,.016,.018],.01))
    return d+F(.0012)*fbm(P,34,3)
DB=((1.02,0,.56),(2.02,0,.43))
@sdf('deichsel','holz','root',(.95,-.42,.30),(2.12,.42,.68),.0045)
def _(P): return U(beam(P,*DB,.045,.040,seed=6),beam(P,(1.93,-.36,.445),(1.93,.36,.445),.030,.028,seed=7),beam(P,(1.05,.30,.57),(1.60,.03,.51),.026,.026,seed=8),beam(P,(1.05,-.30,.57),(1.60,-.03,.51),.026,.026,seed=9))
@sdf('deichseleisen','iron','root',(1.2,-.42,-.01),(2.30,.42,.68),.0036)
def _(P):
    d=U(*[band(P,*DB,t,.045,.040,.020,.006) for t in(.58,.80,.97)],*[band(P,(1.93,-.36,.445),(1.93,.36,.445),t,.030,.028,.018,.005) for t in(.05,.32,.68,.95)])
    q=(P-V(2.11,0,.40))@rot(90,0,0);d=U(d,torus(q,.055,.013),tube(P,[(1.78,0,.42),(1.80,0,.03)],[.016,.014]),slab(hx(P[:,0]-F(1.80),P[:,1])-F(.06),P[:,2]-F(.016),.014,.005));return d+F(.001)*fbm(P,40,3)

# ---------- Seitenwand: liegender Sarg, lokal u=x, v=z, n=y ----------
YW,TW=.645,.034
WO=[(-1.42,.955),(1.42,.955),(1.42,1.40),(.40,1.88),(-1.42,1.60)]
PA=[(-1.31,1.12),(-1.31,1.42),(.40,1.685),(1.28,1.30),(1.28,1.10),(.40,1.035)]
def wall(P): return P[:,0],P[:,2],P[:,1]-F(YW),poly(P[:,0],P[:,2],WO),poly(P[:,0],P[:,2],PA)
def top(x): return np.interp(x,[-1.42,.40,1.42],[1.60,1.88,1.40]).astype(F)
WAS=V(.40,0,1.42)
@sdf('wand','holz','root',(-1.46,.56,.94),(1.46,.72,1.92),.0034)
def _(P):
    x,z,n,do,dp=wall(P);b=slab(do,n,TW,.006);g=grain(P,0,.0026,15,4)
    rec=np.maximum(dp+F(.004),-(n-F(.014)));b=smax(b,-rec,.004)                                 # vertieftes Feld
    m=slab(np.abs(dp+F(.050))-F(.012),n-F(.014),.009,.004);m2=slab(np.abs(dp+F(.085))-F(.0035),n-F(.014),.006,.002);b=U(b,m,m2)
    # Fries aus kleinen Sargnischen unter der Oberkante
    k=x/F(.078);i=np.round(k);u=x-i*F(.078);v=top(i*F(.078))-F(.079)-z;ni=poly(u,-v,coffin(.056,.088,.62,.52,.32));ok=(dp>.012);nn=np.where(ok&(do<-.018),np.maximum(ni,-(n-F(.022))),F(1));b=smax(b,-nn,.003)
    st=np.where(ok&(do<-.02),slab(poly(u,-v,coffin(.026,.052,.62,.52,.32)),n-F(.022),.007,.003),F(1));b=np.minimum(b,st)
    # Strahlen im Feld, gehen von der Krone aus
    a=np.arctan2(z-F(1.34),x+F(.165));fl=np.abs((a/F(.13))-np.round(a/F(.13)))*F(.13)*np.sqrt((x+F(.165))**2+(z-F(1.34))**2);cut=np.where((dp<-.095),np.maximum(F(.0045)-fl*0-F(.0045)+fl-F(.0035),-(n-F(.007))),F(1));b=np.maximum(b,-cut)
    pk=np.maximum(np.abs(z-F(1.03))-F(.0022),-(np.abs(n)-F(TW-.006)));b=np.maximum(b,-np.where(dp>.01,pk,1));return b+g
@sdf('wandsilber','silver','root',(-1.47,.56,.94),(1.47,.76,1.93),.0030)
def _(P):
    x,z,n,do,dp=wall(P);w=F(.0025)*np.maximum(noise(P,22,4),0);rim=np.maximum(slab(np.abs(do+F(.009)+w)-F(.015),n,TW+.007,.003),F(.98)-z);inn=slab(np.abs(dp-F(.004))-F(.0100)+w,n-F(TW),.009,.003)
    cr=slab(crown2d(x+F(.165),z-F(1.40),.120),n-F(.020),.015,.005);bar=U(slab(poly(x+F(.165),z-F(1.235),coffin(.10,.13,.62,.52,.3)),n-F(.020),.013,.005),slab(np.abs(poly(x-F(.90),z-F(1.275),coffin(.17,.31,.62,.52,.3)))-F(.0075),n-F(.020),.010,.003),slab(crown2d(x-F(.90),z-F(1.29),.050),n-F(.020),.011,.004))
    rv=None;xx=np.round(x/F(.13))*F(.13);rv=ell(np.stack([x-xx,z-top(xx)+F(.017),n-F(TW+.004)],-1),(0,0,0),(.0085,.0085,.007));rv=np.where((np.abs(x)<1.40),rv,F(1))
    pc=[slab(poly(x-F(xc),z-F(zc),coffin(.15,.24,.62,.52,.3)),n-F(TW),.008,.004) for xc,zc in((-1.355,1.03),(1.355,1.08))];pk=[slab(crown2d(x-F(xc),z-F(zc),.036),n-F(TW+.009),.006,.002) for xc,zc in((-1.355,1.03),(1.355,1.08))]
    q=P-V(.40,YW+TW,1.42);r=np.sqrt(q[:,0]**2+q[:,2]**2);h=hx(q[:,0],q[:,2]);ws=slab(np.maximum(h-F(.225),F(.125)-r),q[:,1]-F(.008),.014,.006);w2=slab(np.maximum(r-F(.185),F(.128)-r),q[:,1]-F(.026),.016,.006)
    a=np.arctan2(q[:,2],q[:,0]);k=a/F(np.pi/6);kf=(k-np.round(k))*F(np.pi/6);bo=slab(hx(r*np.cos(kf)-F(.158),r*np.sin(kf))-F(.0125),q[:,1]-F(.046),.009,.003);k=a/F(np.pi/3)+F(.5);kf=(k-np.round(k))*F(np.pi/3);b2=ell(np.stack([r*np.cos(kf)-F(.222),q[:,1]-F(.022),r*np.sin(kf)],-1),(0,0,0),(.013,.010,.013))
    return U(rim,inn,cr,bar,rv,*pc,*pk,ws,w2,bo,b2)+F(.0011)*fbm(P,34,3,5)
@sdf('spannbolzen','iron','root',(.15,.64,1.17),(.65,.80,1.67),.0030)
def _(P): q=(P-V(.40,.728,1.42))@rot(0,28,0);d=np.maximum(np.maximum(np.abs(q[:,0])-F(.160),np.abs(q[:,2])-F(.020)),np.abs(q[:,1])-F(.030));dx=np.abs(q[:,0])-F(.16);return U(smax(d,(np.abs(q[:,2])+np.abs(q[:,1])-F(.043))*F(.7),.004),slab(np.maximum(np.abs(q[:,2])-F(.032),np.abs(q[:,1])-F(.036)),dx,.010,.004))+F(.0013)*fbm(P,34,3)
# Torsionsbuendel: Seile quer durch beide Waende, um den Arm verdreht
@part('buendel','seil','root')
def _():
    out=[];n=26
    for k in range(n):
        ring=k%2;a0=k*2*np.pi/n;R0=.112 if ring else .080;y=np.linspace(-.735,.735,46);tw=np.sign(y)*np.minimum(np.abs(y)/.62,1)**.8*2.0;s=np.abs(y)/.735;R=R0*(1.0+.35*(1-s)**3-.12*np.sin(np.pi*np.minimum(s,1)));sg=1 if k<n/2 else -1
        a=a0+tw;x=np.cos(a)*R;z=np.sin(a)*R;w=(1-np.clip(s/.35,0,1))**1.5;z2=np.where(np.sin(a0)>0,1,-1)*(.0)+z;out.append(rope(np.stack([.40+x,y,1.42+z2],-1),.0185,k))
    for s in(-1,1):
        for j in range(7):   # Schlingen ueber dem Spannbolzen
            t=np.linspace(-1,1,24);o=(j-3)*.034;c,sn=np.cos(np.radians(28)),np.sin(np.radians(28));d1=V(c,0,-sn)*(1);d2=V(sn,0,c);p=V(.40,s*.70,1.42)+d1*o*1.9*.5+ (t*.088)[:,None]*d2+((1-t**4)*.075*s)[:,None]*V(0,1,0);out.append(rope(p,.0175,j))
    return join(out)

# ---------- Saeulen, Joch, Streben ----------
def col(P,x,y,z0,z1,r,seed=0):
    q=P-V(x,y,0);X,Y,z=q.T;rr=np.sqrt(X*X+Y*Y);a=np.arctan2(Y,X);h=hx(X,Y);t=(z-F(z0))/F(z1-z0);zm=(z0+z1)/2
    sh=(rr-F(r)*(F(1.04)-F(.20)*t)-F(r*.17)*np.abs(np.cos(a*2+z*F(17)))+F(r*.10))*F(.70);sh=np.maximum(np.maximum(sh,F(z0+.05)-z),z-F(z1-.05))
    d=U(sh,slab(h-F(r*1.42),z-F(z0+.075),.075,.010),slab(h-F(r*1.50),z-F(z1-.045),.045,.010))
    for zc,k,w in((z0+.172,1.36,.022),(z0+.215,1.18,.014),(z1-.125,1.32,.020),(z1-.165,1.10,.012),(zm,1.38,.026),(zm-.045,1.16,.014),(zm+.045,1.16,.014)): d=smin(d,(np.sqrt(np.maximum(rr-F(r*k-w),0)**2+(z-F(zc))**2)-F(w)),.004)
    c=slab(poly(X,z-F(z0+.078),coffin(r*1.0,.105,.62,.52,.3)),np.abs(Y)-F(r*1.42),.006,.0);return np.maximum(d,-c)+grain(P,2,.0016,20,seed)
UX,UY,ZJ=.70,.525,2.44
JA,JB=(UX,-.80,ZJ),(UX,.80,ZJ)
@sdf('joch','holz','root',(.50,-.005,.93),(1.42,.86,2.60),.0038)
def _(P):
    d=U(col(P,UX,UY,.955,2.37,.078,2),beam(P,JA,JB,.074,.082,seed=11,ch=.018),beam(P,(UX+.03,UY,2.12),(1.36,UY,1.02),.040,.055,up=(0,1,0),seed=12),beam(P,(UX,UY-.03,2.02),(UX,.18,2.40),.032,.040,up=(1,0,0),seed=13))
    x,y,z=P.T;k=y/F(.085);u=y-np.round(k)*F(.085);ni=np.maximum(poly(u,z-F(ZJ),coffin(.056,.105,.62,.52,.3)),-(np.abs(x-F(UX))-F(.064)));ni=np.where((np.abs(y)>.26)&(np.abs(y)<.70),ni,1.);return np.maximum(d,-ni)
@sdf('jocheisen','iron','root',(.50,-.005,.93),(1.44,.90,2.62),.0034)
def _(P):
    d=U(band(P,JA,JB,.973,.074,.082,.026,.008),band(P,JA,JB,.665,.074,.082,.018,.008),band(P,(UX+.03,UY,2.12),(1.36,UY,1.02),.93,.040,.055,.026,.007,(0,1,0)),band(P,(UX+.03,UY,2.12),(1.36,UY,1.02),.09,.040,.055,.024,.007,(0,1,0)))
    for s in(-1,1): d=U(d,slab(np.maximum(np.abs(P[:,1]-F(UY))-F(.030),np.abs(P[:,2]-F(2.40))-F(.15)),P[:,0]-F(UX+s*.090),.007,.003))
    return U(d,cyl(P,(UX-.11,UY,2.30),(UX+.11,UY,2.30),.014,.003),cyl(P,(UX-.115,UY,2.46),(UX+.115,UY,2.46),.014,.003))+F(.0012)*fbm(P,34,3)
@part('polster','seil','root')
def _(): return join([coil((UX,s*.135,ZJ),(0,1,0),.118,.20,6.5,.0175,3+s) for s in(-1,1)]+[coil((UX,0,ZJ),(0,1,0),.115,.05,1.6,.0175,9)])
CR,CO=basis((1,0,-.10)),V(UX+.150,0,ZJ+.03);CV=coffin(.40,.60,.60,.52,.28)
@sdf('wappen','iron','root',(.70,-.24,2.10),(.95,.24,2.82),.0028)
def _(P): return plate((P-CO)@CR,CV,.016,0,.026,.034,.004,.004,4)[0]
@sdf('wappensilber','silver','root',(.70,-.24,2.10),(.97,.24,2.82),.0022)
def _(P):
    q=(P-CO)@CR;u,y,n=q.T;n=n-F(.034)*(1-np.minimum(np.abs(u)/.20,1));c=U(plate(q,CV,.016,0,.026,.034,.004,.004,4)[1],slab(crown2d(u,y-F(.045),.095),n-F(.010),.010,.004),slab(lid2d(u,y,.285,.46,.0055),n-F(.010),.007,.0025),slab(poly(u,y+F(.115),coffin(.060,.110,.62,.52,.3)),n-F(.010),.009,.004))
    return U(c,rivets(np.stack([u,y,n],-1),walk(CV,.085,.013),.0095,0,.013))+F(.0009)*fbm(P,40,3)
RC=((-1.45,.645,.955,2.12,.060),(1.34,.60,.955,1.86,.052))
@sdf('ecksaeulen','holz','root',(-1.56,.50,.93),(1.45,.76,2.14),.0036)
def _(P): return U(*[col(P,*c,seed=i+5) for i,c in enumerate(RC)])
@sdf('saeulensilber','silver','root',(-1.62,.36,.93),(1.50,.80,2.40),.0030)
def _(P):
    d=None
    for x,y,z0,z1,r in RC+((UX,UY,.955,2.37,.078),):
        q=P-V(x,y,0);rr=ln(q[:,:2]);z=q[:,2];h=hx(q[:,0],q[:,1]);b=U(slab(np.abs(h-F(r*1.42))-F(.006),z-F(z0+.142),.010,.003),*[slab(np.abs(rr-F(r*k))-F(.007),z-F(zc),.009,.003) for zc,k in(((z0+z1)/2,1.40),(z1-.125,1.36),(z0+.172,1.40))])
        if r<.07:   # Kerzenschale mit sechs Zinnen
            zc=z1+.035;ho=h-F(.105)-F(.5)*(z-F(zc));s=slab(np.abs(ho)-F(.005),z-F(zc),.035,.002);b=U(b,s,slab(ho,z-F(z1+.006),.007,.002),cyl(q,(0,0,z1-.01),(0,0,z1+.01),.05))
        d=b if d is None else np.minimum(d,b)
    return d+F(.0009)*fbm(P,40,3)

# ---------- Wurfarm: Riesenknochen ----------
@sdf('armknochen','riese','throwarm',(-2.05,-.27,1.05),(.75,.27,3.85),.0042)
def _(P):
    q=arm(P);x,y,z=q.T;m=q.copy();m[:,0]=np.abs(x)
    b=F(.030)*np.sin((y-F(.2))*F(1.05));p=q-np.stack([0*y,0*y,-b],-1);t=y;r=np.interp(t,[-.35,-.1,.25,.7,1.4,2.1,2.6,2.9],[.135,.115,.100,.092,.090,.097,.115,.120]).astype(F)
    d=np.maximum(np.sqrt((p[:,0]*F(.96))**2+(p[:,2]*F(1.05))**2)-r,np.maximum(-y-F(.30),y-F(2.95)))*F(.9)
    d=smin(d,smin(ell(m,(.082,-.33,-.015),(.085,.115,.125)),ell(q,(0,-.27,.02),(.12,.12,.10)),.05),.07);d=smax(d,-ell(q,(0,-.47,-.05),(.028,.15,.16)),.04)       # Gelenkrollen unten
    d=smin(d,cap(q,(0,2.75,-.02),(.10,3.00,.045),.080,.075),.06);d=smin(d,sph(q,(.125,3.055,.060),.125),.035);d=smin(d,ell(q,(-.125,2.93,-.03),(.085,.150,.095)),.07);d=smin(d,ell(q,(.10,2.60,-.07),(.045,.085,.05)),.05)
    s=np.stack([x,y*.07,z],-1);d=d+F(.0050)*fbm(s,20,4,3)+F(.0035)*np.maximum(fbm(q,34,3,5)-F(.15),0);c=np.abs(x-F(.02)-F(.05)*noise(np.stack([y,y*0,y*0],-1),6.,3))+np.where((y>.45)&(y<1.25)&(z>0),0,1)
    c2=np.abs(z-F(.03)*noise(np.stack([y,y*0,y*0],-1),8.,6)-F(.03))+np.where((y>.30)&(y<2.0),0,1);return d+F(.011)*np.exp(-(c/F(.0050))**2)+F(.008)*np.exp(-(c2/F(.0042))**2)+F(.010)*np.maximum(noise(q,40,8)-F(.50),0)+F(.0022)*fbm(s,58,3,12)
def abone_r(y): return float(np.interp(y,[-.1,.25,.7,1.4,2.1,2.6],[.115,.100,.092,.090,.097,.115]))
@sdf('armbaender','iron','throwarm',(-2.05,-.27,1.40),(.35,.27,3.70),.0034)
def _(P):
    q=arm(P);x,y,z=q.T;zz=z+F(.030)*np.sin((y-F(.2))*F(1.05));rr=np.sqrt((x*F(.96))**2+(zz*F(1.05))**2);d=None
    for yc,w in((.36,.030),(.98,.034),(1.30,.030),(1.78,.030),(2.30,.034)):
        R=abone_r(yc)+.010;e=slab(np.abs(rr-F(R))-F(.008),y-F(yc),w,.004);e=U(e,slab(np.maximum(np.abs(x)-F(.022),np.abs(np.abs(zz)-F(R+.012))-F(.026)),y-F(yc),w*.95,.004)) if yc<1.2 else e
        s=np.abs(x);e=U(e,cyl(np.stack([s,y,zz],-1),(R-.01,yc,0),(R+.022,yc,0),.013,.003));d=e if d is None else np.minimum(d,e)
    for k,yc in enumerate((.56,.68,.80)):   # Silberklammern ueber dem Riss
        d=np.minimum(d,smax(slab(np.maximum(np.abs(y-F(yc)-F(.15)*x)-F(.0075),np.abs(x)-F(.045)),zz-F(.093),.012,.003),-(zz-F(.06)),.01))
    return d+F(.0012)*fbm(P,34,3)
@part('armwickel','seil','throwarm')
def _():
    f=lambda y,L,n,r,s:coil(aw(0,y,-.03*np.sin((y-.2)*1.05)),AD,abone_r(y)+r*.9,L,n,r,s);return join([f(1.13,.18,6,.0150,1),f(.215,.11,3.5,.0150,2),f(2.42,.10,3.5,.0145,3)])
# Schale fuer den Sarg: Eisenwanne in Sargform
Y0=2.02;SV=coffin(.70,1.46,.64,.55,.28);TV=coffin(.78,1.54,.64,.55,.28)
def cq(P): q=arm(P);return q-V(0,Y0,.0)
ZB=.150
@sdf('schale','iron','throwarm',(-2.10,-.42,2.00),(.30,.42,3.95),.0036)
def _(P):
    q=cq(P);x,y,z=q.T;d2=poly(x,y,TV);fl=slab(d2,z-F(ZB-.012),.012,.004);n=np.maximum(d2+F(.028),0*d2-1);cut=poly(np.abs(x),y-F(.02),coffin(.0,.0)) if 0 else None
    # Wand mit Ausschnitten, dazu Klauen
    ph=np.where(np.abs(y)<.70,np.cos(y*F(2*np.pi/.36)),F(1));hh=F(.055)+F(.055)*sstep(.1,.75,ph);w=np.maximum(np.maximum(np.abs(d2+F(.009))-F(.009),z-F(ZB)-hh),F(ZB-.02)-z)*F(.8)
    st=[slab(np.maximum(np.abs(y-F(yy))-F(.030),np.abs(x)-F(.33)),z-F(ZB-.034),.012,.004) for yy in(-.52,0.,.46)];bk=[box(P*0+np.stack([np.abs(x),y,z],-1),(.075,yy,ZB-.075),(.022,.032,.055),.006) for yy in(-.72+.0,-.24,.28)]
    rv=ell(np.stack([np.abs(x),y,z],-1),(.27,0,ZB-.05),(.012,.012,.010));return U(fl,w,*st,*bk,rv)+F(.0014)*fbm(P,28,3)
@sdf('schalenrand','silver','throwarm',(-2.10,-.42,2.00),(.30,.42,3.95),.0032)
def _(P):
    q=cq(P);x,y,z=q.T;d2=poly(x,y,TV);ph=np.where(np.abs(y)<.70,np.cos(y*F(2*np.pi/.36)),F(1));hh=F(.055)+F(.055)*sstep(.1,.75,ph)
    r=(np.sqrt(np.maximum(np.abs(d2+F(.009))-F(.006),0)**2+(z-F(ZB)-hh)**2)-F(.0085))*F(.75);b=slab(np.abs(z-F(ZB+.012))-F(.007),d2,.006,.002);return U(r,b)+F(.0008)*fbm(P,40,3)

# ---------- Steinsarg ----------
LT=rot(0,0,2.6)
def crackl(x,y,q): return np.abs(y-F(.10)-F(.55)*x+F(.05)*noise(np.stack([x*1.,x*0,x*0],-1),9.,4)+F(.018)*noise(np.stack([x,x*0,x*0],-1),34.,5))
@sdf('sarg','stein','load',(-1.95,-.42,2.00),(.55,.42,4.05),.0038)
def _(P):
    q=cq(P);x,y,z=q.T;d2=poly(x,y,SV)+F(.05)*np.maximum(F(ZB+.36)-z,0);chip=F(.010)*np.maximum(fbm(q,15,3,4)-F(.12),0)*2
    b=slab(d2+chip,z-F(ZB+.182),.180,.010)
    # Seitenfelder in Sargform, umlaufend
    k=y/F(.205);u=y-np.round(k)*F(.205);ni=np.maximum(poly(u,z-F(ZB+.20),coffin(.140,.225,.64,.54,.3)),-(d2+F(.016)));ni=np.where(np.abs(y)<.66,ni,1.);b=smax(b,-ni,.004);b=np.maximum(b,-np.maximum(poly(x,y,SV)+F(.075),F(ZB+.16)-z))
    l=(q-V(.022,.012,0))@LT;lx,ly,lz=l.T;dl=poly(lx,ly,coffin(.735,1.50,.64,.55,.28))+chip;zt=F(ZB+.395);rf=F(.075)*(1-np.clip(-dl/F(.33),0,1));lid=np.maximum(slab(dl,lz-zt-F(.045),.055,.010),lz-(zt+F(.10))+rf)
    lid=np.minimum(lid,np.maximum(slab(np.abs(dl+F(.034))-F(.026),lz-zt-F(.045),.066,.008),lz-(zt+F(.058))));up=lz-(zt+F(.10))+rf
    lid=np.maximum(lid,-np.maximum(np.abs(poly(lx,ly,coffin(.50,1.24,.64,.55,.28)))-F(.007),-(up+F(.012))));lid=U(lid,slab(poly(lx,ly+F(.30),coffin(.20,.36,.64,.55,.3)),up,.014,.005))
    c=crackl(lx,ly,l);w=F(.0075)+F(.006)*noise(q,14,8);lid=np.maximum(lid,-np.maximum(c*F(.8)-w,-(dl+F(.0))-F(9)))
    d=np.minimum(b,lid);return d+F(.0040)*fbm(q,18,5,2,.62)+F(.0075)*np.maximum(noise(q,42,6)-F(.35),0)+F(.0060)*np.maximum(noise(q,90,7)-F(.45),0)+F(.0016)*np.abs(np.sin((x*F(.6)+y+z*F(.4))*F(210)+noise(q,9,3)*3))*sstep(.0,.4,noise(q,6,12))
@sdf('sargsilber','silver','load',(-1.95,-.42,2.00),(.55,.42,4.05),.0030)
def _(P):
    l=(cq(P)-V(.022,.012,0))@LT;lx,ly,lz=l.T;dl=poly(lx,ly,coffin(.735,1.50,.64,.55,.28));up=lz-F(ZB+.495)+F(.075)*(1-np.clip(-dl/F(.33),0,1));w=F(.002)*noise(P,24,3)
    d=U(slab(crown2d(lx,ly-F(.27),.165)+w,up-F(.006),.017,.006),slab(crown2d(lx,ly+F(.27),.052),up-F(.018),.008,.003),slab(np.abs(poly(lx,ly+F(.30),coffin(.21,.37,.64,.55,.3)))-F(.006),up-F(.010),.009,.003))
    e=[slab(poly((np.abs(lx)-F(x)),ly-F(y),[(-.05,-.045),(.05,-.045),(.05,.045),(-.05,.045)]),np.maximum(np.abs(dl+F(.02))-F(.026),np.abs(lz-F(ZB+.44))-F(.068)),.0,.0) for x,y in((.36,.33),)]
    return np.maximum(U(d,*e),F(.009)-crackl(lx,ly,l))+F(.0010)*fbm(P,36,3)
@sdf('sargbaender','iron','load',(-1.95,-.42,2.00),(.55,.42,4.05),.0032)
def _(P):
    q=cq(P);x,y,z=q.T;d2=poly(x,y,SV)+F(.05)*np.maximum(F(ZB+.36)-z,0);d=None
    for yy in(-.48,):
        e=np.maximum(np.abs(np.maximum(d2-F(.024),z-F(ZB+.485)+F(.10)*np.abs(x)))-F(.006),np.maximum(np.abs(y-F(yy))-F(.028),F(ZB)-z));d=e if d is None else np.minimum(d,e)
    rg=[torus((np.stack([np.abs(x),y,z],-1)-V(.352,yy,ZB+.16))@rot(0,90,0),.040,.0085) for yy in(.33,-.03)];return U(d,*rg)*F(.85)+F(.0012)*fbm(P,34,3)
@sdf('glut','feuer1','load',(-1.95,-.40,2.05),(.55,.40,3.95),.0060)
def _(P):
    q=cq(P);x,y,z=q.T;return slab(poly(x,y,SV)+F(.032)+F(.012)*noise(q,16,3),z-F(ZB+.385),.030,.0)
def fl_list():
    r=np.random.default_rng(12);L=[]
    for i,(x,y) in enumerate(walk(SV,.075,.0)):
        g=np.clip((y+.75)/1.35,0,1)
        if y<-.05 or r.random()<.16: continue
        h=(.10+.31*g)*r.uniform(.6,1.2)*(1.25 if i%3==1 else .75);L.append((aw(x*.90,Y0+y*.97,ZB+.372),aw(x*1.035,Y0+y*1.01,ZB+.385),h,.007+.052*h,r.uniform(0,6.28)))
    for x in(-.24,-.17,.20,.26): o=aw(x,Y0+.10+.55*x,ZB+.40);L.append((o,o+AN*.07,r.uniform(.12,.26),.014,r.uniform(0,6.28)))
    return L
def fire(P):
    """Abstand und Hoehenanteil der naechsten Flamme"""
    Q=P+np.stack([noise(P,8,1),noise(P,8,2),0*P[:,2]],-1)*F(.014);d=None;tt=None
    for o,m,h,r,a in FL:
        c=V(np.cos(a),np.sin(a),0)*h*.12;w=V(-.13,0,0)*h;pts=[o,m,m+V(0,0,h*.30)+c,m+V(0,0,h*.55)-c*.6+w*.5,m+V(0,0,h*.80)+c*.7+w,m+V(0,0,h)+w*2.1];e=tube(Q,pts,[r*.35,r*.60,r,r*.62,r*.24,.0012],r*.8)
        t=(P[:,2]-F(m[2]))/F(h)
        if d is None: d,tt=e,t
        else: tt=np.where(e<d,t,tt);d=smin(d,e,.014)
    return d,tt+F(.10)*noise(P,26,5)
FL=fl_list()
for i_,(a_,b_) in enumerate(((-9,.16),(.16,.40),(.40,.68),(.68,9))):
    sdf(f'sargfeuer{i_}',f'feuer{i_}','load',(-1.90,-.50,2.10),(.45,.50,4.35),.0036)(lambda P,a_=a_,b_=b_:(lambda d,t:np.maximum(d,np.maximum(F(a_)-t,t-F(b_))*F(.12)))(*fire(P)))

# ---------- Winde hinten, Zugseil ----------
CKA,CKB=(-.170,.215),(-.205,-.170)      # Kurbelgriff links/rechts (dx, dz zur Achse)
@sdf('windenholz','holz','winch',(-1.80,-.50,1.03),(-1.48,.50,1.33),.0034)
def _(P):
    y=P[:,1];q=P-V(WX,0,WZ);r=hx(q[:,0],q[:,2]);R=np.interp(np.abs(y),[0,.30,.32,.36,.40,.46],[.082,.082,.120,.120,.095,.095]).astype(F);return np.maximum(r-R,np.abs(y)-F(.455))*F(.85)+grain(P,1,.002,18,3)
@sdf('windenbock','holz','root',(-1.86,.45,.80),(-1.50,.62,1.42),.0036)
def _(P):
    x,y,z=P.T;d=slab(poly(x-F(WX),z-F(1.10),[(-.155,-.17),(-.085,.215),(-.04,.255),(.04,.255),(.085,.215),(.125,-.17)]),y-F(.535),.042,.010);return np.maximum(d,-slab(np.abs(poly(x-F(WX),z-F(1.11),coffin(.13,.30,.6,.5,.3)))-F(.004),y-F(.577),.006))+grain(P,2,.002,18,7)
@sdf('windeneisen','iron','winch',(-1.95,-1.16,.90),(-1.40,1.16,1.50),.0032)
def _(P):
    x,y,z=P.T;q=P-V(WX,0,WZ);r=np.sqrt(q[:,0]**2+q[:,2]**2);d=cyl(P,(WX,-.71,WZ),(WX,.71,WZ),.026,.004)
    for s,(a,b) in((1,CKA),(-1,CKB)):
        h=(WX+a,s*.665,WZ+b);d=U(d,slab(np.maximum(np.abs((q[:,0]*F(b)-q[:,2]*F(a))/F(np.hypot(a,b)))-F(.022),np.abs((q[:,0]*F(a)+q[:,2]*F(b))/F(np.hypot(a,b))-F(np.hypot(a,b)/2))-F(np.hypot(a,b)/2+.028)),y-F(s*.665),.014,.005),cyl(P,h,(h[0],s*1.145,h[2]),.0150,.003),cyl(P,(h[0],s*1.13,h[2]),(h[0],s*1.15,h[2]),.024,.005),cyl(P,(WX,s*.63,WZ),(WX,s*.70,WZ),.046,.006))
    a=np.arctan2(q[:,2],q[:,0]);k=a/F(2*np.pi/14);k=k-np.floor(k);d=U(d,slab(np.maximum(r-F(.118)-F(.030)*k,-(r-F(.05)))*F(.8),y-F(.425),.012,.003));d=U(d,tube(P,[(WX+.03,.425,WZ+.265),(WX+.135,.425,WZ+.085)],[.017,.011]),cyl(P,(WX+.03,.40,WZ+.265),(WX+.03,.56,WZ+.265),.014,.002));return d+F(.0011)*fbm(P,38,3)
@sdf('windenlager','silver','root',(-1.86,.56,.95),(-1.42,.62,1.42),.0028)
def _(P):
    x,y,z=P.T;r=np.sqrt((x-F(WX))**2+(z-F(WZ))**2);h=hx(x-F(WX),z-F(WZ));n=y-F(.578);return U(slab(np.maximum(h-F(.072),F(.030)-r),n,.012,.004),slab(np.abs(poly(x-F(WX),z-F(1.10),[(-.155,-.17),(-.085,.215),(-.04,.255),(.04,.255),(.085,.215),(.125,-.17)]))-F(.010),n,.007,.003),slab(crown2d(x-F(WX),z-F(1.02),.040),n,.009,.003))+F(.0008)*fbm(P,40,3)
RPT=aw(0,2.42,-.155)
@part('zugseil','seil','winch')
def _(): return join([rope([RPT+V(0,s*.03,0),(WX-.095,s*.055,WZ+.055)],.0235,s+2) for s in(-1,1)]+[coil((WX,0,WZ),(0,1,0),.110,.50,10.5,.0235,5),coil((WX,.05,WZ),(0,1,0),.148,.24,5,.0225,6)])
@sdf('zughaken','iron','throwarm',RPT-V(.16,.10,.12),RPT+V(.18,.10,.18),.0026)
def _(P): c=aw(0,2.42,-.135);return U(torus((P-c)@AR@rot(0,90,0),.050,.014),cyl(P,RPT+V(-.01,-.075,-.01),RPT+V(-.01,.075,-.01),.020,.004))+F(.001)*fbm(P,40,3)

# ---------- Zweiter Sarg unter dem Bahrtuch, Kerzen, Ketten ----------
BX,BZ=1.135,1.30                      # quer liegender Reservesarg
BVS=coffin(.58,1.02,.64,.55,.30)
def spare(P,g=0.): return slab(poly(P[:,0]-F(BX),P[:,1],BVS)-F(g),P[:,2]-F(BZ-.09),.20+g,.02)
@sdf('reservesarg','stein','root',(.80,-.56,.95),(1.48,.56,1.46),.0045)
def _(P):
    x,y,z=P.T;d=spare(P);t=slab(poly(x-F(BX),y,coffin(.64,1.08,.64,.55,.30))+F(.035),z-F(BZ+.085),.030,.012);return np.minimum(d,t)+F(.004)*fbm(P,18,4,3)
BK=[(-1.45,.645,2.135),(1.34,.60,1.875)]
CDL=[]
for i,(x,y,z) in enumerate(BK): CDL+=[(x+.005,y+.012,z,.030,.150-.02*i),(x-.050,y-.030,z,.023,.085),(x+.045,y-.045,z,.021,.060),(x-.035,y+.052,z,.019,.045)]
JC=[(UX+.005,yy,ZJ+.080,r,h) for yy,r,h in((.30,.026,.10),(.365,.031,.17),(.435,.024,.075),(.72,.026,.09),(.665,.021,.05))]
WC=[(xx,YW,float(top(xx))-.004,r,h) for xx,r,h in((-.95,.022,.075),(-.895,.026,.12),(-.835,.020,.05),(-.10,.024,.09),(-.045,.020,.055))]
CDL+=JC+WC
@sdf('kerzen','wax','root',(-1.60,.22,1.30),(1.48,.80,2.72),.0026)
def _(P): return candles(P,CDL,5)
@part('kerzenR','wax','root')
def _(): return mirror(mesh(lambda P:candles(P,[(x,y,z,r,h*(.62+.6*((i*37)%10)/10)) for i,(x,y,z,r,h) in enumerate(CDL)],8),(-1.60,.22,1.30),(1.48,.80,2.74),.0026*DETAIL))
def cdr(): return [(x,-y,z,r,h*(.62+.6*((i*37)%10)/10)) for i,(x,y,z,r,h) in enumerate(CDL)]
def few(C): return [c for i,c in enumerate(C) if i%7 not in(3,6)]
def flm(P):
    return flames(P,few(CDL)+few(cdr()))
@part('docht','under','root')
def _(): return join([sweep([(x,y,z+h-.008),(x,y,z+h),(x+.002,y,z+h+.014),(x+.003,y,z+h+.016)],.0024,6) for x,y,z,r,h in CDL+cdr()])
@part('flammen','flame','root')
def _():
    out=[]
    for i,(x,y,z,r,h) in enumerate(few(CDL)+few(cdr())): c=V(x,y,z+h+.004+r*1.35);k=r*2.3;out.append(mesh(lambda P:flames(P,[(x,y,z,r,h)]),c-V(r,r,k),c+V(r,r,k),.0016*min(DETAIL,1.6)))
    return join(out)
@part('ketten','iron','root')
def _():
    o=[]
    for s in(-1,1): o+=[chain(sag((.95,s*.735,1.63),(.40,s*.80,1.24),.0),.050,.0065,1)] if 0 else [chain(sag((UX+.02,s*.80,2.32),(-1.38,s*.72,1.98),.36,60),.060,.0080,3+s),chain(sag((1.52,s*.46,.80),(1.90,s*.33,.42),.10),.050,.0070,5+s)]
    return join(o)

# ---------- Bremskeile ----------
@sdf('keile','holz','root',(-1.75,.80,-.005),(1.0,1.02,.26),.0042)
def _(P):
    x,y,z=P.T;d=None
    for x0,s in((XR-.66,-1),(XR+.66,1)):
        e=slab(poly((x-F(x0))*F(s),z,[(-.12,0),(.16,0),(.16,.045),(-.06,.19),(-.12,.16)]),y-F(WY),.075,.010);d=e if d is None else np.minimum(d,e)
    return d+grain(P,0,.0022,16,3)

# ---------- Tuecher ----------
def pall():
    def fn(P):
        d=U(slab(poly(P[:,0]-F(BX),P[:,1],coffin(.64,1.08,.64,.55,.30))-F(.018),P[:,2]-F(BZ-.10),.250,.05),box(P,(.80,0,.90),(.78,.66,.075)));return U(d,*[cap(P,(1.34,s*.60,.9),(1.34,s*.60,1.85),.10) for s in(-1,1)],*[cap(P,(UX+.03,s*UY,2.12),(1.36,s*UY,1.02),.075) for s in(-1,1)])
    u,t=g2(64,92);y=(u-.5)*1.00;s=t*1.42;x=.82+np.minimum(s,.80);z=1.475-np.maximum(s-.80,0)*.98+.010*np.sin(y*22+t*3)*(.3+t);x=x+.02*np.sin(y*17)*np.maximum(s-.8,0);X=np.stack([x,y,z],-1).astype(F)
    return drape(X,((t<.012)).astype(F),baked(fn,(.0,-.9,.3),(2.0,.9,2.2),.014),seed=51,wind=(-1.,.4,0),steps=220)
@part('bahrtuch','cloth','root')
def _(): Z=finish(pall(),3,51);return sheet(Z,rag(*Z.shape[:2],51,side=.05,bot=.14,holes=.80),.0055)
@part('bahrborte','borte','root')
def _():
    Z=upgrid(pall(),max(4,round(9/DETAIL)));n=norm(np.cross(np.gradient(Z,axis=0),np.gradient(Z,axis=1)));n=n*np.sign(n[Z.shape[0]//2,Z.shape[1]//4,2]);U_,T=g2(*Z.shape[:2]);x=((U_-.5)*1.0).astype(F);y=(-T*1.42).astype(F)
    m=(crown2d(x,y+F(1.125),.140)<0)|(np.abs(poly(x,y+F(1.11),coffin(.42,.47,.62,.52,.3)))<.0085)|(np.abs(np.abs(x)-F(.455))<.011)&(T<.80)|(np.abs(np.abs(x)-F(.425))<.004)&(T<.80)
    m&=~(noise(np.stack([x,y,x*0],-1),26,7)>.72);return sheet(Z+n*F(.0065),m,.0045)
def curtain(s,seed):
    u,t=g2(44,92);y=s*(.275+u*.47);a=u*2*np.pi;z=ZJ-.055-.98*t;X=np.stack([UX+.088+.034*np.cos(a*4.5+seed)*(.45+.55*t)+.03*t+np.maximum(2.24-z,0)*.62,y,z],-1).astype(F)
    def fn(P): return U(cap(P,(UX,s*UY,.9),(UX,s*UY,2.4),.115),cap(P,(UX+.03,s*UY,2.12),(1.36,s*UY,1.02),.085),box(P,(UX,0,ZJ),(.082,.9,.09)))
    return cloth(X,((t<.012)&((np.arange(44)[:,None]%5==0)|(u>.97))).astype(F),baked(fn,(.3,-1.,1.),(1.4,1.,2.7),.014),3,seed,.0050,wind=(1.6,-.5*s,0),bot=.30,side=.10,holes=.56,steps=200)
@part('vorhangL','cloth','clothL')
def _(): return curtain(1,61)
@part('vorhangR','cloth','clothR')
def _(): return curtain(-1,62)
@sdf('vorhangstange','iron','root',(.70,-.80,2.34),(.88,.80,2.44),.0030)
def _(P):
    y=np.abs(P[:,1]);k=y/F(.0547);u=y-np.round(k)*F(.0547);rg=np.where((y>.26)&(y<.76),torus(np.stack([P[:,0]-F(UX+.09),P[:,2]-F(ZJ-.052),u],-1),.017,.0035),F(1));return U(*[cyl(P,(UX+.09,s*.255,ZJ-.050),(UX+.09,s*.77,ZJ-.050),.011,.003) for s in(-1,1)],rg)
def swag(s,seed):
    """Tuch ueber der Seitenwand, hinten"""
    u,t=g2(110,58);x=-1.31+u*.80;ed=top(x);v=t*(.80+.07*np.sin(u*9+seed))-.15;f=.5+.5*np.sin(u*2*np.pi*7.5+.9*np.sin(u*11)+seed);y=np.where(v<0,YW+v*.75,YW+.050+.050*f*np.minimum(np.maximum(v,0)*4,1));z=np.where(v<0,ed+.028,ed+.028-np.maximum(v,0));X=np.stack([x+.018*np.cos(u*2*np.pi*7.5)*np.maximum(v,0),s*y,z],-1).astype(F)
    def fn(P): Q=P*V(1,s,1);return U(slab(poly(Q[:,0],Q[:,2],WO)-F(.010),Q[:,1]-F(YW),TW+.022,.02),slab(np.sqrt((Q[:,0]-F(XR))**2+(Q[:,2]-F(WR))**2)-F(WR+.02),Q[:,1]-F(WY),.075,.02))
    return cloth(X,(t<.03).astype(F),baked(fn,(-1.6,-1.1,.5),(.0,1.1,2.1),.012),3,seed,.0050,bot=.22,side=.08,holes=.60,steps=200)
@part('seitentuchL','cloth','clothL')
def _(): return swag(1,71)
@part('seitentuchR','cloth','clothR')
def _(): return swag(-1,72)
# Siegel und Pergament
SG=[((UX+.02,.822,2.38),(0,1,0),.05),((UX+.02,-.822,2.38),(0,-1,0),.05),((-1.45,.735,1.80),(0,1,0),.045),((-1.45,-.735,1.80),(0,-1,0),.045),((1.34,.685,1.62),(.6,1,0),.042),((1.34,-.685,1.62),(.6,-1,0),.042)]
@part('siegel','seal','root')
def _(): return join([place(mesh(lambda q:seal(q,r,i),(-r*1.4,-r*1.4,-.012),(r*1.4,r*1.4,.016),.0020*DETAIL),o,basis(n)) for i,(o,n,r) in enumerate(SG)])
@part('pergament','parch','root')
def _(): return join([place(strip_paper(r*1.15,.30+.05*(i%3),i+k*3),V(*o)-norm(V(*n))*.004+V(0,0,-.01),basis(n,(.12 if k else -.12,0,1))) for i,(o,n,r) in enumerate(SG) for k in(0,1)])

# ---------- Bedienung: Grabwaechter an der Winde ----------
CG=3.4        # Vergroeberung gegen die Musterfigur
KEEP='schaedel hals helm helmrand rippen unterkleid schuppen schuppenrock guertel schnalle ketten siegel pergament hueftplatten hueftrand schulter schulterrand ruecken rueckenrand kragen kerzen docht flamme beinknochen beinschiene beinrand beinwickel fuss fussrand schurzV schurzH mantel'.split()
def coarse(fn):
    def g():
        k=sdfkit.DETAIL*CG;k=min(k,3.4);sdfkit.DETAIL=untot.DETAIL=GG.DETAIL=k;return fn()
    return g
for n,m,b,fn in GG.fig.jobs:
    if n in KEEP: fig.part('cr_'+n,m,b)(coarse(fn))
@part('cr_umhang','cloth','capeA')
@coarse
def _():
    u,t=g2(60,84);a=(u-.5)*2;w=.165+.12*t;X=np.stack([-.155-.10*t**.7+.026*np.cos(a*11+1.2*np.sin(a*5))*(.3+t)+.05*a*a*(1-t),a*w,1.520-1.04*t],-1).astype(F)
    return cloth(X,(t<.02).astype(F),GG.body_col(.024,True),6,17,wind=(-.5,.5,0),bot=.20,side=.10,holes=.56)
LEAN=np.radians(15)
def lean(p):
    """beugt den Oberkoerper vor"""
    w=sstep(.92,1.30,p[:,2])*LEAN;c,s=np.cos(w),np.sin(w);x=p[:,0];z=p[:,2]-1.0;return np.stack([x*c+z*s,p[:,1],1.0-x*s+z*c],-1).astype(F)
def leg_pose(v,a,foot):
    h=V(0,0,.965);R=rot(0,-a,0);an=V(-.015,0,.095)
    if foot: v=(v-an)@rot(0,a*.75,0).T+an
    return (v-h)@R.T+h
DROP=.030
def crew(v,n,b,right):
    if n in('beinknochen','beinschiene','beinrand','beinwickel','fuss','fussrand'): v=leg_pose(v,-15 if right else 17,n in('fuss','fussrand'))
    elif n=='schurzV': h=V(.14,0,1.06);w=sstep(1.05,.80,v[:,2])[:,None];v=v*(1-w)+((v-h)@rot(0,-15,0).T+h)*w
    elif n in('schurzH','umhang'): h=V(-.14,0,1.06);w=sstep(1.05,.75,v[:,2])[:,None];v=v*(1-w)+((v-h)@rot(0,7 if n=='schurzH' else -4,0).T+h)*w;v=lean(v)
    elif n in('hueftplatten','hueftrand'): pass
    else: v=lean(v)
    return v-V(0,0,DROP)
CX,CY=-2.23,.905
def ik(S,G,ax,pole,s=1.12):
    """Schulter, Griff, Griffachse -> Ellbogen, Handgelenk, Handlage"""
    S=V(*S);W=G-norm(G-S)*.09
    for _ in range(8):
        L1,L2=.292,.262;d=W-S;D=min(float(np.linalg.norm(d)),(L1+L2)*.985);n=norm(d);a=(L1*L1-L2*L2+D*D)/(2*D);p=V(*pole);p=norm(p-n*(p@n));E=S+n*a+p*np.sqrt(max(L1*L1-a*a,1e-4));R=hand_frame(W-E,ax,(.25,0,-1));W=G-R@V(.078*s,0,.026*s)
    return E,W,R
ARM={}
for key,(dx,dz) in(('A',CKA),('B',CKB)):
    for sd,yy in(('L',.105),('R',-.135)):
        S=lean(np.array([[0,.200 if sd=='L' else -.200,1.475]],F))[0]-V(0,0,DROP);G=V(WX+dx-CX,yy,WZ+dz);y1=1 if sd=='L' else -1;E,W,R=ik(S,G,(0,1,0),(-.45,y1*.9,-.55));ARM[key+sd]=(S,E,W,R)
for k,(S,E,W,R) in ARM.items():
    o0=V(CX,CY if k[0]=='A' else -CY,0);lo=np.minimum(np.minimum(S,E),W)-.10+o0;hi=np.maximum(np.maximum(S,E),W)+.10+o0;s=1 if k[1]=='L' else -1;out=norm(V(-.1,s*.7,.75));eo=norm(E-(S+W)/2);bn=f'crew{k[0]}_arm{k[1]}';T=lambda P,o0=o0:P-o0
    sdf('c_knochen'+k,'bone',bn,lo,hi,.0030)(lambda P,S=S,E=E,W=W,T=T:arm_bones(T(P),S,E,W))
    sdf('c_wickel'+k,'shroud',bn,lo,hi,.0030)(lambda P,S=S,E=E,W=W,T=T:wraps(T(P),S,E,W)+F(.001)*fbm(P,60,3))
    sdf('c_schiene'+k,'iron',bn,lo,hi,.0028)(lambda P,E=E,W=W,T=T,out=out,eo=eo:U(GG.brace(T(P),E,W,out,0),GG.cop(T(P),E,eo,0)))
    sdf('c_rand'+k,'silver',bn,lo,hi,.0024)(lambda P,E=E,W=W,T=T,out=out,eo=eo:U(GG.brace(T(P),E,W,out,1),GG.cop(T(P),E,eo,1)))
    sdf('c_hand'+k,'bone',bn,W+o0-.14,W+o0+.14,.0020)(lambda P,W=W,R=R,T=T:fist((T(P)-W)@R,1.12,.0150))

# ---------- Zusammenbau ----------
MIR=set('gestell gestelleisen wand wandsilber spannbolzen joch jocheisen ecksaeulen saeulensilber windenbock windenlager keile'.split())
def parts(only=None):
    r=fig.build(only=only);out=[]
    for n,m,b,g in r:
        if n.startswith('rad'): out+=[(n+'L',m,b+'L',g),(n+'R',m,b+'R',mirror(g))]
        elif n in MIR: out+=[(n,m,b,g),(n+'_R',m,b,mirror(g))]
        elif n.startswith('cr_'):
            k=n[3:];ms=[(g,False,'')]
            if b in('thighL','shinL','footL') or k in('hueftplatten','hueftrand') or b=='clav': ms.append((mirror(g),True,'_r'))
            for q,right,sx in ms:
                bb='leg'+('R' if right else 'L') if b in('thighL','shinL','footL') else 'head' if b in('head','neck') else ''
                v=crew(q[0],k,b,right);out.append(('A_'+k+sx,m,'crewA'+('_'+bb if bb else ''),(v+V(CX,CY,0),q[1])))
                w=(v*V(1,-1,1),q[1][:,::-1].copy());bb={'legL':'legR','legR':'legL'}.get(bb,bb);out.append(('B_'+k+sx,m,'crewB'+('_'+bb if bb else ''),(w[0]+V(CX,-CY,0),w[1])))
        else: out.append((n,m,b,g))
    return out
CLOSE={'ganz':dict(target=(-.15,0,1.95),span=5.7,az=-32,el=10),'ganzhinten':dict(target=(-.2,0,1.9),span=5.7,az=142,el=14),'crew':dict(target=(-1.9,.5,1.3),span=2.2,az=140,el=14),'crewB':dict(target=(-1.9,-.8,1.2),span=2.2,az=-70,el=10),'sargnah':dict(target=(-.75,0,3.0),span=1.9,az=-32,el=16),'wandnah':dict(target=(.0,-.7,1.2),span=1.9,az=-70,el=10),'mitte':dict(target=(.5,0,1.7),span=1.9,az=-35,el=20),'dach':dict(target=(0,0,1.4),span=5.2,az=-25,el=88)}
t_=lambda v:tuple(float(x) for x in v)
JOINTS={'root':(None,(0,0,0)),'wheelFL':('root',(XF,WY,WF)),'wheelFR':('root',(XF,-WY,WF)),'wheelRL':('root',(XR,WY,WR)),'wheelRR':('root',(XR,-WY,WR)),'throwarm':('root',t_(PV)),'load':('throwarm',t_(aw(0,Y0,ZB))),'winch':('root',(WX,0,WZ)),'clothL':('root',(UX,.5,ZJ-.05)),'clothR':('root',(UX,-.5,ZJ-.05))}
for k,s in(('A',1),('B',-1)):
    c='crew'+k;JOINTS.update({c:('root',(CX,s*CY,.95)),c+'_head':(c,t_(lean(np.array([[0,0,1.60]],F))[0]+V(CX,s*CY,-DROP))),c+'_legL':(c,(CX,s*CY+.095,.935)),c+'_legR':(c,(CX,s*CY-.095,.935))})
    for a in 'LR': JOINTS[c+'_arm'+a]=(c,t_(ARM[k+a][0]+V(CX,s*CY,0)))
