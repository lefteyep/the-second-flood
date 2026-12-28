"""Foot soldier, measured from the model sheet 12-modellblatt.jpg (front, side, back). All numbers are pixels of that sheet:
d = distance from the middle axis, xs = position in the side view, y = height in the picture (890 = ground)."""
import numpy as np, ek
from ek import *
K=1.92/868; XS0=668.
def px(xs,d,y): xs,d,y=np.broadcast_arrays(np.asarray(xs,float),np.asarray(d,float),np.asarray(y,float)); return np.stack([(xs-XS0)*K,d*K,(890-y)*K],-1)
STEEL=hexc('#929498'); GOLD=hexc('#d39d4c'); LEA=hexc('#4a2c1d'); DARK=hexc('#2b2623'); BLACK=hexc('#0b0a0a'); GREYC=hexc('#8c8c8c'); WOOD=hexc('#4a3423'); PAD=hexc('#3a2a20')
parts=[]
def add(*p):
    for q in p: parts.append(q)
WF=None
def both(*p):
    for q in p: q.wf=WF; add(q,q.mirror())
def grid(nu,nv,u0=0.,u1=1.,v0=0.,v1=1.,wrap=False): return np.meshgrid(np.linspace(u0,u1,int(nu*ek.Q)+6,endpoint=not wrap),np.linspace(v0,v1,int(nv*ek.Q)+6),indexing='ij')
g_=lambda x,w: np.exp(-(x/w)**2)
# ---------------------------------------------------------------- materials (mat = class, used later for the paint transfer)
def steel(p,seed=0,dents=1.,tone=1.,worn=1.):
    n=p.normals(); s=p.v; h=noise(s,38,seed)*.0005+noise(s,85,seed+2)*.00022; sp=noise(s,60,seed+4); pit=sst(.62,.85,sp)*sst(.0,.4,noise(s,13,seed+5)); scr=np.zeros(len(s)); rg=np.random.default_rng(seed+11)
    for k in range(5): a=nrm(rg.normal(size=3)); b=nrm(np.cross(a,rg.normal(size=3))); scr=np.maximum(scr,sst(.955,.99,1-np.abs(noise(np.stack([s@a*55,s@b*2.2,0*s[:,0]+k*3.3],-1),1.,seed+k)))*sst(.1,.5,noise(s,9,seed+20+k)))
    p.v=s+n*((h*dents)-.0005*pit*dents-.00025*scr)[:,None]; b=1+.16*fbm(s,8,4,seed+7)+.08*noise(s,30,seed+8)
    p.col=STEEL*tone*b[:,None]; rust=sst(.42,.72,fbm(s,15,4,seed+30))*worn; p.col=lerp(p.col,hexc('#33231a'),np.clip(.6*rust+.5*pit,0,.85)[:,None]); p.col=lerp(p.col,STEEL*1.5,(.45*scr)[:,None].clip(0,1)); p.rough=np.clip(.33+.12*fbm(s,22,4,seed+9)+.35*rust+.3*pit-.08*scr,.15,.9); p.metal=1-.55*np.clip(rust+pit,0,1)
    p.mat='steel'; return p.wear(hexc('#d9dde2'),.75,4.5,.24,.6)
def gold(p,seed=0,k=1.):
    n=p.normals(); p.v=p.v+n*(noise(p.v,90,seed)*.0003)[:,None]; p.col=GOLD*k*(1+.22*fbm(p.v,22,4,seed))[:,None]; p.rough=np.clip(.36+.12*fbm(p.v,40,3,seed),.2,.8); p.metal[:]=.75; p.mat='gold'; return p.wear(hexc('#f0cf8c'),.7,4,.25,.7)
def leather(p,seed=0,k=1.,mat='leather'):
    n=p.normals(); g=ridged(p.v,120,3,seed); p.v=p.v-n*(.0004*sst(.6,.9,g))[:,None]; p.col=LEA*k*(1+.45*fbm(p.v,16,4,seed)-.3*sst(.65,.95,g))[:,None].clip(.2); p.rough=.60+.14*fbm(p.v,40,3,seed); p.metal[:]=0; p.mat=mat; return p.wear(hexc('#8f6240'),.55,5)
def cloth(p,col=GREYC,seed=0,team=1.,f=1400):
    t=np.sin(p.v[:,2]*f)*np.sin((p.v[:,1]+p.v[:,0])*f); p.col=np.broadcast_to(col,p.col.shape)*(1+.10*t+.20*fbm(p.v,12,4,seed))[:,None]; p.rough=.88+.06*fbm(p.v,30,3,seed); p.metal[:]=0; p.team=np.broadcast_to(team,p.team.shape).copy(); p.mat='cloth'; return p
def trim(L,r=2.6,bone='chest',seed=0,flat=1.,closed=False,**k):
    L=np.asarray(L); L=np.r_[L,L[:1]] if closed else L; n=max(24,int(np.linalg.norm(np.diff(L,axis=0),axis=1).sum()/.0022)); return gold(tube(L,r*1.3*K,n,14,flat=flat,bone=bone,name='trim',**k),seed)
def studs(pts,nrms,r=3.,bone='chest',seed=0,m=steel):
    out=[]
    nu,nv=max(10,int(20*ek.Q)),max(5,int(9*ek.Q)); u,v=np.meshgrid(np.linspace(0,2*np.pi,nu,endpoint=False),np.linspace(0,1,nv),indexing='ij'); ph=v*1.75; V=[];Fq=[]; r=r*K
    for i,(c,n) in enumerate(zip(pts,nrms)):
        n=nrm(np.asarray(n,float)); x=nrm(np.cross(n,A(.3,.2,.9))); y=np.cross(n,x); V.append((c+(x*(np.sin(ph)*np.cos(u))[...,None]+y*(np.sin(ph)*np.sin(u))[...,None])*r+n*(np.cos(ph)*r*.8)[...,None]).reshape(-1,3)); Fq.append(grid_f(nu,nv,True,o=i*nu*nv,flip=True))
    p=Part(np.concatenate(V),np.concatenate(Fq),STEEL,.4,1.,bone=bone,name='rivets')
    if (p.normals()[0]@nrm(np.asarray(nrms[0],float)))<0: p.f=p.f[:,::-1]
    return m(p,seed)
def band(P,w,c,flip=False): pass
def bdist(P,wu=False):
    lu=np.r_[np.zeros((1,P.shape[1])),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=-1),0)]; lv=np.c_[np.zeros((P.shape[0],1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=-1),1)]; return lu,lv
def engrave(a,b,s=1.):
    """Etched leaf scrolls; a,b in pixels -> depth 0..1"""
    a=np.asarray(a)/s; b=np.asarray(b)/s; a,b=a+1.6*np.sin(b*.21+a*.05),b+1.6*np.sin(a*.17+1.3); r=0
    for k,(cx,cy) in enumerate(((0,0),(7.5,6.5))):
        x=(a+cx)%15-7.5; y=(b+cy)%13-6.5; q=np.hypot(x,y); t=np.arctan2(y,x)*(1 if k else -1); sp=np.abs(((q/2.6-t/(2*np.pi))%1)-.5)*2; r=np.maximum(r,sst(.45,.75,sp)*sst(6.8,5.2,q)*1.)
    return r
# ---------------------------------------------------------------- torso (cuirass)
TY=[140,150,165,180,200,230,260,290,310,330,350,365,380,400,430]
TW=[ 44, 50, 66, 80, 92, 99,103,103, 99, 90, 82, 80, 81, 86, 90]
TF=[ 40, 48, 58, 68, 78, 93,100,102,101, 97, 91, 88, 88, 90, 88]
TB=[ 50, 62, 78, 90, 98,102,100, 94, 87, 76, 66, 64, 70, 78, 82]
def torso(t,y,o=0.,keel=1.):
    """t = angle, 0 front, pi/2 left; y = sheet height; o = offset in px"""
    t,y=np.broadcast_arrays(np.asarray(t,float),np.asarray(y,float)); c,s=np.cos(t),np.sin(t); w=crv(y,TY,TW)+o; f=np.where(c>0,crv(y,TY,TF),crv(y,TY,TB))+o; e=2.25; r=(np.abs(c/f)**e+np.abs(s/w)**e)**(-1/e); r=r+keel*4.5*g_(np.abs(t),.13)*sst(150,210,y)
    return px(665+r*c,r*s,y)
def tang(d,y,o=0.):  # angle on the front for a distance d
    return np.arcsin(np.clip(np.abs(d)/(crv(y,TY,TW)+o),0,.999))
def shell(top,bot,o,bone,seed,th=4.,n=900,m=260,extra=None,tone=1.,name='cuirass'):
    t,v=grid(n,m,-np.pi,np.pi,wrap=True); y=lerp(top(t),bot(t),v); P=torso(t,y,o); lu,lv=bdist(P,True); L=lv[:,-1:]; e=(L-lv)/K; dsp=1.3*sst(7,5,e)-1.0*g_(e-7.5,1.1); dsp=dsp if extra is None else dsp+extra(t,y)
    p=sheet(P,th*K,dsp*K,wu=True,c=px(665,0,280),bone=bone,name=name); add(steel(p,seed,tone=tone)); return P
def chev(c,s,w=0): return lambda t: np.where(np.cos(t)>0,c+s*np.minimum(np.abs(np.sin(t)),.99)**1.05,c+s*.96)
def cuirass():
    ab=lambda t:np.abs(np.sin(t)); fr=lambda t:np.cos(t)>0
    shell(lambda t:300+0*t,lambda t:372+0*t,0,'spine',1,tone=.80)
    f3=lambda t:np.where(fr(t),297+42*ab(t)**1.15,339-6*ab(t)); f2=lambda t:np.where(fr(t),270+48*ab(t)**1.1,318-0*t); shell(lambda t:250+0*t,f3,3.2,'chest',2,tone=.84); shell(lambda t:225+0*t,f2,6.5,'chest',3,tone=.90)
    def f1(t):
        a=ab(t); return np.where(fr(t),np.interp(a,[0,.62,.82,1],[250,267,243,235]),np.interp(a,[0,.45,.68,.85,1],[222,232,252,238,235]))
    shell(lambda t:np.where(fr(t),197-34*ab(t)**1.6,158+8*ab(t)),f1,10.5,'chest',4,th=5.,m=420,extra=lambda t,y:1.4*g_(np.abs(t),.05))
    # straps on the back with buckles
    for s in (1,-1):
        y=np.linspace(160,325,60); dd=s*np.linspace(82,-82,60); t=np.pi-np.sign(dd)*np.arcsin(np.clip(np.abs(dd)/(crv(y,TY,TW)+13),0,.97)); C=torso(t,y,14.5-6*sst(235,300,y)+(2.5 if s>0 else 0)*g_(dd,30)); wd=9.*K; T=nrm(np.gradient(C,axis=0)); N=nrm(C-px(665,0,0)*[1,1,0]-C*[0,0,1]); B=np.cross(T,N); u,v=grid(60,320,-1,1); F_=fine_curve(C,u.shape[1]); Bf=fine_curve(B,u.shape[1]); Nf=fine_curve(N,u.shape[1]); P=F_[None]+Bf[None]*(u*wd)[...,None]; ed=(1-np.abs(u))*9
        p=sheet(P,3.2*K,(-.7*g_(ed-2.2,.5))*K,c=px(665,0,250),bone='chest',name='strap'); add(leather(p,5+s,1.25))
        i=int(.72*60); c=C[i]+N[i]*3*K; q=[c+T[i]*a*K+B[i]*b*K for a,b in ((9,11.5),(9,-11.5),(-9,-11.5),(-9,11.5))]; q=np.array([lerp(q[j],q[(j+1)%4],k/8) for j in range(4) for k in range(8)]); add(steel(tube(np.r_[q,q[:1]],1.7*K,180,12,raw=False,bone='chest',name='buckle'),6)); add(steel(tube([c+T[i]*9*K+N[i]*K,c-T[i]*9*K+N[i]*2*K],1.3*K,30,10,bone='chest',name='buckle'),7))
    # gorget
    t,v=grid(700,170,-np.pi,np.pi,wrap=True); c=np.cos(t); y=lerp(132+8*c,181+15*c,v); r=lerp(48,61,v**1.5); P=px(664+r*(1.02+.40*(c>0)*v**2)*c,r*(1+.10*v)*np.sin(t),y); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/K; p=sheet(P,4*K,(1.6*sst(6,4,e)-1.*g_(e-7,1)-1.1*g_(e-24,1.2)+1.2*sst(24,20,e)*0)*K,wu=True,c=px(664,0,160),bone='chest',name='cuirass'); add(steel(p,8,tone=.62))
    a=np.array([-2.55,-.65,.65,2.55]); i=[int((x+np.pi)/(2*np.pi)*P.shape[0]) for x in a]; j=int(.62*P.shape[1]); q=P[i,j]; add(studs(q,nrm((q-px(664,0,0))*[1,1,0]),3.2,'chest',9))
def fine_curve(C,n):
    from scipy.interpolate import CubicSpline
    return CubicSpline(np.linspace(0,1,len(C)),C)(np.linspace(0,1,n))
# ---------------------------------------------------------------- helmet
HY=[21,22.5,26,32,40,50,60,80,100,118,135,150,170]
HW=[ 0,  9, 17, 26,34, 41,46,50, 51, 54, 58, 57, 52]
HF=[ 0, 17, 28, 39,50, 59,64,67, 68, 68, 67, 65, 60]
HB=[ 0, 17, 30, 44,54, 61,63,64, 68, 81, 86, 86, 86]
def helm(t,y,o=0.,keel=5.5):
    t,y=np.broadcast_arrays(np.asarray(t,float),np.asarray(y,float)); c,s=np.cos(t),np.sin(t); w=crv(y,HY,HW)+o; f=np.where(c>0,crv(y,HY,HF),crv(y,HY,HB))+o; e=2.1; r=(np.abs(c/np.maximum(f,.01))**e+np.abs(s/np.maximum(w,.01))**e)**(-1/e); a=np.abs(t); r=r+keel*np.exp(-a/.22)*sst(25,60,y); return px(672+r*c,r*s,y)
IT=lambda a,xs,ys:np.interp(np.abs(a),xs,ys)
def helmet():
    B='head'
    p=G((-.13,-.11,1.60),(.13,.11,1.84),.004); c=px(672,0,105); p.add(p.ell(c,(.115,.095,.13))); q=p.mesh(bone=B,name='inner'); q.col[:]=BLACK; q.rough[:]=.95; q.mat='black'; add(q)
    bot=lambda t:IT(t,[0,1.02,1.12,1.45,1.9,2.6,np.pi],[95,96,112,128,131,122,117]); t,v=grid(900,420,-np.pi,np.pi,wrap=True); y=lerp(21.2,bot(t),v**.92); P=helm(t,y); ridge=2.6*g_(np.sin(t)*crv(y,HY,HW),3.2)*sst(22,30,y)*sst(62,54,y); lineb=lambda t:IT(t,[0,.45,1.05,np.pi/2,2.3,np.pi],[57,66,80,86,74,57]); pl=1.6*sst(1.2,-1.2,lineb(t)-y)*1.
    line2=lambda t:IT(t,[0,1.8,2.5,np.pi],[300,113,103,92]); pl=pl+1.5*sst(1.,-1.,line2(t)-y); p=sheet(P,4*K,(ridge+pl)*K,wu=True,c=c,bone=B,name='helm'); add(steel(p,10,.8,1.08))
    T=np.linspace(-np.pi,np.pi,200); add(trim(helm(T,lineb(T),2.4),2.5,B,1,1.3),trim(helm(np.linspace(np.pi/2+.35,1.5*np.pi-.35,120),line2(np.minimum(np.linspace(np.pi/2+.35,1.5*np.pi-.35,120),2*np.pi-np.linspace(np.pi/2+.35,1.5*np.pi-.35,120))),3.2),2.2,B,2,1.3))
    T=np.r_[np.linspace(1.12,np.pi,90),np.linspace(np.pi,2*np.pi-1.12,90)[1:]]; tt=np.where(T>np.pi,2*np.pi-T,T); add(trim(helm(T,bot(tt),1.),2.7,B,3)); add(trim(helm(np.linspace(-1.02,1.02,60),95.5,1.),1.7,B,4)); add(trim(helm(0.,np.linspace(57,97,30),2.6),2.9,B,5,1.))
    # visor: keeled plate with breathing holes
    top=lambda t:IT(t,[0,.9,1.25],[107,100,97]); low=lambda t:IT(t,[0,.35,.75,1.1,1.42],[168,160,148,138,133]); t,v=grid(620,330,-1.42,1.42); y=lerp(top(t),low(t),v); f=lambda t,y,o=0.:helm(t,y,3.6+o,10.); P=f(t,y); hole=0
    for a in (.24,.40,.56):
        for yy in (121,133,145): hole=np.maximum(hole,sst(2.3,1.5,np.hypot((np.abs(t)-a)*60/1.,(y-yy)/1.9)))
    p=sheet(P,4*K,(-2.6*hole)*K,c=c,bone=B,name='helm'); steel(p,12,.8,.80); h2=np.r_[hole.ravel(),0*hole.ravel()]; p.col=lerp(p.col,BLACK,h2[:,None]); p.metal=p.metal*(1-h2); add(p)
    T=np.linspace(-1.42,1.42,120); add(trim(f(T,low(T),1),2.9,B,6),trim(f(T,top(T),1),2.4,B,7),trim(f(0.,np.linspace(107,168,40),1.5),3.,B,8)); add(*[trim(f(s*1.42,np.linspace(97,133,20),1),2.3,B,9) for s in (1,-1)])
    # pivots and the lozenge at the back
    for s in (1,-1):
        c1=helm(s*np.pi/2,88.,3); a=np.linspace(0,2*np.pi,60); add(trim(c1+np.stack([14*np.cos(a),0*a+s*1.5,14*np.sin(a)],-1)*K,2.7,B,11)); r=np.linspace(0,1.4,18); u,v=grid(60,30,0,2*np.pi,.02,1.45,wrap=True); P=c1+np.stack([12*np.sin(v)*np.cos(u),s*(9*np.cos(v)-1),12*np.sin(v)*np.sin(u)],-1)*K; p=sheet(P,2*K,wu=True,c=c1-A(0,s*.02,0),bone=B,name='boss'); add(steel(p,14))
    lz=lambda k:np.array([helm(np.pi+x/62.,y,4.) for x,y in ((0,72-20*k),(16*k,72),(0,72+20*k),(-16*k,72))]); q=lz(1.); q=np.array([lerp(q[j],q[(j+1)%4],k/10) for j in range(4) for k in range(10)]); add(trim(q,2.2,B,13,closed=True)); u,v=grid(110,110,-1,1,-1,1); x=(u+v)/2*15; yy=72+(u-v)/2*19; P=helm(np.pi+x/62.,yy,2.2); p=sheet(P,2.5*K,1.0*engrave(x,yy-72,.72)*K,c=c,bone=B,name='boss'); add(gold(p,15,.85))
# ---------------------------------------------------------------- shoulder
DC=(667.,85.,245.); DR=(74.,96.,97.)
def dome(a,y,o=0.):
    a,y=np.broadcast_arrays(a,y); h=np.clip((DC[2]-y)/(DR[2]+o),0,1); R=np.sqrt(np.clip(1-h**2,0,1)); return px(DC[0]+(DR[0]+o)*np.sin(a)*R,DC[1]+(DR[1]+o)*np.cos(a)*R,y)
def pauldron():
    global WF; WF='pad'
    B='armL'; rad=np.radians; bot=lambda a:IT(np.degrees(a),[0,30,56,72,94],[236,240,256,243,238]); c=px(667,60,250)
    a,v=grid(760,460,-rad(94),rad(94)); y=lerp(150.,bot(a),v**.85); y=np.where(v<=0,150.,y); P=dome(a,y); ad=np.degrees(np.abs(a)); s=ad; q=(y-238); r=np.hypot((94-ad)*1.05,(y-236)); fan=sst(57,54,r)*sst(8,11,94-ad)*sst(5,9,bot(a)-y); th_=np.arctan2(236-y,(94-ad)*1.05); eng=engrave(r*1.0,th_*42,.95)
    # gold palmette on the outside
    X=np.degrees(a)*1.55; Y=y-186; rr=np.hypot(X,Y); an=np.arctan2(X,-Y); pet=np.abs(np.cos(an*2.5))**.6*32; pal=sst(1.5,-1.5,rr-pet*sst(0,10,rr)-2)*(rr<34); vein=g_(np.sin(an*2.5)*rr*.35,1.2)
    edge=g_(bot(a)-y-9.5,1.2); dsp=fan*(1.5*eng-.9)+pal*(2.0-1.0*vein)-1.*edge; p=sheet(P,4.5*K,dsp*K,c=c,bone=B,name='plate'); steel(p,20,1,1.05); m=np.r_[pal.ravel(),0*pal.ravel()]; fa=np.r_[(fan*(1-eng)).ravel(),0*fan.ravel()]; p.col=lerp(p.col,p.col*.32,(fa*.9)[:,None]); p.col=lerp(p.col,GOLD*(1.15-.4*np.r_[vein.ravel(),0*vein.ravel()])[:,None],m[:,None]); p.matg=m; both(p)
    T=np.linspace(-rad(94),rad(94),260); both(trim(dome(T,bot(T),1.5),3.7,B,21))
    # raised collar against blows to the neck
    a,v=grid(420,90,-rad(95),rad(95)); g=lambda a:23*np.clip(np.cos(a*.80),0,1)**1.0*sst(rad(100),rad(62),np.abs(a))+2; f=lambda a,v:px(667+(73+g(a)*v)*np.sin(a),92-9*v**1.4+3*np.abs(np.sin(a)),245-(96+g(a)*v)*np.cos(a)); P=f(a,v); p=sheet(P,4*K,c=px(667,140,250),bone=B,name='plate'); both(steel(p,23,tone=.7)); T=np.linspace(-rad(95),rad(95),160); both(trim(f(T,1.),3.7,B,24,1.2)); 
    WF=None
    # lames on the upper arm
    for k,(y0,y1,w,dp,am,dd) in enumerate(((236,263,88,50,82,8),(258,284,86,45,78,7),(280,306,83,39,74,4))):
        a,v=grid(420,120,-rad(am),rad(am)); e=IT(np.degrees(a),[0,35,60,am],[0,3,14,2]); y=lerp(y0,y1+e,v); P=px(671+dp*np.sin(a),92+w*np.cos(a)*(1-.0*v)+2.5*v,y); lu,lv=bdist(P); p=sheet(P,3.6*K,1.2*sst(9,6,(lv[:,-1:]-lv)/K)*K,c=px(671,110,y0+10),bone=B,name='plate'); both(steel(p,25+k)); both(trim(P[:,-1]+nrm((P[:,-1]-px(671,100,0))*[1,1,0])*1.5*K,2.9,B,28+k))
# ---------------------------------------------------------------- arm
EL=px(655,168,340); WR=px(711,190,472); SH=px(668,112,205); FI=px(717,183,508)
def sleeve_part():
    q=tube([px(668,106,195),px(668,122,240),px(666,137,288),px(657,160,330),px(660,168,352),px(672,174,380)],[36*K,37*K,35*K,33*K,34*K,30*K],520,190,up=(1,0,0),bone='armL',name='sleeve',disp=lambda t,a:(2.0*np.abs(np.sin(t*np.pi*13+.35*np.sin(a*2)))**.55-1.6*g_(np.sin(t*np.pi*13+.35*np.sin(a*2)),.14)+.5*np.sin(a*5+t*9))*K); leather(q,30,.80,'pad'); both(q)
    for k,(t0,w) in enumerate(((.60,8),(.93,7))):
        c=spline([px(668,106,195),px(668,122,240),px(666,137,288),px(657,160,330),px(660,168,352),px(672,174,380)],100); i=int(t0*99); T=nrm(c[i+1 if i<99 else 99]-c[i-1]); q=tube([c[i]-T*w*K,c[i]-T*w*.6*K,c[i]+T*w*.6*K,c[i]+T*w*K],[36*K,38*K,38*K,36*K],40,150,up=(1,0,0),bone='armL',name='strap'); both(leather(q,33+k,1.15))
def couter():
    B='foreL'; c=EL+A(0,0,-4*K); a,v=grid(330,300,-1.85,1.55); y=lerp(-34+6*np.cos(a*1.0)-0*v,44-4*np.abs(a),v); h=np.clip(np.abs(y)/52,0,1); R=np.sqrt(1-h**2); keel=5*np.exp(-np.abs(a+.55)/.35); rr=lambda a:1+0*a; P=c+np.stack([(43+keel)*R*np.sin(a),(43+keel)*R*np.cos(a),-y],-1)*K; crease=2.4*np.exp(-np.abs(y-8)/6); p=sheet(P,4*K,crease*K,c=c,bone=B,name='plate'); both(steel(p,36,tone=1.05)); E_=np.r_[P[:,0],P[-1,1:],P[::-1,-1][1:],P[0,::-1][1:]]; both(trim(E_[::4],2.6,B,37,closed=False))
def vambrace():
    B='foreL'; ax=nrm(WR-EL); f=nrm(np.cross(A(0,1,0),ax)); f=f if f[0]>0 else -f; sd=np.cross(ax,f); sd=sd if sd[1]>0 else -sd
    q=lambda a,s,r:EL[...]+ax*(s*K)[...,None]+(f*(np.sin(a)*r[0])[...,None]+sd*(np.cos(a)*r[1])[...,None])*K
    rad_=lambda s:(crv(s,[0,30,80,140,160],[34,37,36,28,27]),crv(s,[0,30,80,140,160],[37,40,37,30,29]))
    L=np.linalg.norm(WR-EL)/K; a,s=grid(420,360,-np.pi,np.pi,16,L+8,wrap=True); P=q(a,s,rad_(s)); p=sheet(P,3.4*K,(-1.2*g_(np.sin(a+.4),.03)+.8*sst(8,5,L+8-s))*K,wu=True,c=lerp(EL,WR,.5),bone=B,name='vambrace'); both(steel(p,40,tone=.42))
    # engraved guard with golden edge on the outside
    up=lambda a:IT(a+.0,[0,.35,1.0],[18,34,74]); lo=lambda a:IT(a,[0,.5,1.0],[L+4,L-1,L-26]); a,v=grid(330,420,-1.,1.); s=lerp(up(a),lo(a),v); r=rad_(s); o=6.5; aa=a*1.18+.16; P=q(aa,s,(r[0]+o,r[1]+o+2)); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/K; m=sst(7,9.5,e)*sst(-.02,.05,a+.62-.0*v); en=engrave(aa*42,s,.95); p=sheet(P,4*K,(m*(1.4*en-.9)-1.*g_(e-7,1))*K,c=lerp(EL,WR,.5),bone=B,name='plate'); steel(p,42,1,1.0); k=np.r_[(m*(1-en)).ravel(),0*m.ravel()]; p.col=lerp(p.col,p.col*.32,(k*.9)[:,None]); both(p); E_=np.r_[P[:,0],P[-1,1:],P[::-1,-1][1:],P[0,::-1][1:]]; both(trim(E_[::4],3.,B,43,closed=False))
    a,s=grid(300,90,-1.25,1.45,L-2,L+26); r=rad_(s); fl=(s-L)/28*4; P=q(a,s,(r[0]+3.5+fl,r[1]+4+fl)); p=sheet(P,3.6*K,c=lerp(EL,WR,1.05),bone='handL',name='plate'); both(steel(p,44)); E_=np.r_[P[0,:],P[:,-1],P[-1,::-1]]; both(trim(E_[::4],2.6,'handL',45))
    for i,t in enumerate((.42,.66)):
        a=np.linspace(np.pi-1.75,np.pi+1.75,60); s=0*a+t*L+8; r=rad_(s); C=q(a,s,(r[0]+1.5,r[1]+1.5)); both(leather(tube(C,5.5*K,150,16,flat=.36,up=ax,bone=B,name='strap'),46+i,1.1))
def fist(c,a,w,back,bone,seed=0,k=1.0):
    """Gauntlet closed round a handle. c centre, a along the handle to the thumb side, w towards the wrist, back = direction of the back of the hand."""
    a=nrm(A(*a)); w=nrm(A(*w)-a*(A(*w)@a)); y=np.cross(a,w); y=y if y@A(*back)>0 else -y; c=A(*c); g=G(c-.095,c+.095,.0014); s=k; pt=lambda A_,W,Y:c+(a*A_+w*W+y*Y)*s
    for i,z in enumerate((.033,.011,-.011,-.032)):
        sc=(1.,1.05,1.0,.88)[i]; r=(.0128,.0132,.0128,.0115)[i]*s; q=[pt(z*1.0,-.020,.034*sc),pt(z,-.044*sc,.012),pt(z,-.034*sc,-.022),pt(z,-.006,-.030),pt(z,.012,-.024)]
        for j in range(4): g.add(g.cap(q[j],q[j+1],r*(1.04-.06*j),r*(.98-.06*j)),.003)
        g.add(g.cap(pt(z*.8,.058,.022),q[0],.0165*s,.0145*s),.012); g.add(g.ball(q[0]+y*.002)-.0155*s,.004); g.add(g.ball(q[1])-.0138*s,.002)
    g.add(g.cap(pt(0,.075,.004),pt(0,.035,.016),.027*s,.026*s),.02); g.add(g.cap(pt(.030,.055,.004),pt(.047,.022,-.018),.0165*s,.0150*s),.012); g.add(g.cap(pt(.047,.022,-.018),pt(.040,-.012,-.036),.0148*s,.0125*s),.005)
    p=g.mesh(bone=bone,name='hand'); p.smooth(1); leather(p,seed,.42,'glove'); p.col=p.col*A(.62,.80,1.05); return p
# ---------------------------------------------------------------- hips, belt, cloth
def pelvis():
    g=G(px(585,-125,690),px(745,125,370),.0045); S=lambda p,s:p*[1,s,1]
    g.add(g.ell(px(665,0,420),(76*K,80*K,60*K)))
    for s in (1,-1): g.add(g.cap(S(px(664,48,460),s),S(px(664,84,620),s),46*K,36*K),.05); g.add(g.cap(S(px(664,84,620),s),S(px(655,88,690),s),36*K,34*K),.03)
    p=g.mesh(name='suit'); q=p.v; k=(np.abs(np.sin((q[:,2]+q[:,1])*np.pi/.034))*np.abs(np.sin((q[:,2]-q[:,1])*np.pi/.034)))**.35; p.v=q+p.normals()*(.004*k)[:,None]; cloth(p,PAD*.8,3,0.); p.col*=(.5+.6*k)[:,None]; p.mat='pad'; add(p)
def belt():
    def ring(y0,h,o,seed,bone,k,tilt=lambda t:0*t,rng=(-np.pi,np.pi),wrap=True,name='belt'):
        t,v=grid(900 if wrap else 420,90,*rng,wrap=wrap); y=y0+tilt(t)+(v-.5)*h; P=torso(t,y,o,0); e=np.minimum(v,1-v)*h; p=sheet(P,3.6*K,(-.8*g_(e-2.6,.55)+.25*np.sin(t*330)*g_(e-2.6,1.))*K,wu=wrap,c=px(665,0,y0),bone=bone,name=name); add(leather(p,seed,k)); return P
    ring(376,27,7,50,'hips',1.25); t=np.linspace(-np.pi,np.pi,30)[:-1]; add(studs(torso(t,376,11.,0),nrm(torso(t,376,1.,0)*[1,1,0]),2.6,'hips',51))
    ring(405,17,10,52,'hips',1.15,lambda t:22*np.sin(np.abs(t)-.35)*(np.abs(t)<np.pi/2)-8*np.cos(t)*0,(-1.65,1.65),False)
    u,v=grid(60,220,-1,1); L=px(757,lerp(26,60,v)+u*8.5*(1),lerp(390,472,v)+u*4+9*v*(np.abs(u)*-1+1)); L[...,0]+=(2*np.sin(v*5))*K; p=sheet(L,3.4*K,-.8*g_((1-np.abs(u))*8.5-2.4,.55)*K,c=px(700,40,430),bone='hips',name='belt'); add(leather(p,53,1.3))
    def buckle(t0,y0,w,h,seed,m):
        q=np.array([[-w,-h],[w,-h],[w,h],[-w,h]],float); q=np.array([lerp(q[j],q[(j+1)%4],k/8) for j in range(4) for k in range(8)]); C=torso(t0+q[:,0]/88,y0+q[:,1],14.,0); add(m(tube(np.r_[C,C[:1]],2.3*K,160,12,bone='hips',name='buckle'),seed)); add(m(tube(torso(t0+np.linspace(-w,w+2,6)/88,y0,15.,0),1.6*K,40,10,bone='hips',name='buckle'),seed+1))
    buckle(-.47,378,11,15,54,steel); buckle(.36,380,9,14,56,gold); add(studs(torso(A(-.11),A(377.),13,0),[A(1,-.1,0)],4.,'hips',58))
    # cloth roll under the belt
    t,v=grid(800,60,-np.pi,np.pi,wrap=True); P=torso(t,lerp(352,408,v),2.5+3*np.sin(v*np.pi)+.8*np.sin(t*23+3*np.sin(t*3))); add(cloth(sheet(P,3*K,wu=True,c=px(665,0,380),bone='hips',name='cloth'),seed=4)); 
    t,v=grid(700,60,np.pi-1.75,np.pi+1.75); P=torso(t,lerp(386,404,v),8+2*v,0); add(steel(sheet(P,4*K,1.2*sst(.6,.8,v)*K,c=px(665,0,390),bone='hips',name='cuirass'),59,tone=.8)); add(trim(P[::8,-1],2.2,'hips',60))
def tabards():
    import cloth as cl
    for back in (0,1):
        n,m=46,96; u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(0,1,m),indexing='ij'); L=IT(u,[0,1],[1,.885]); y=394+262*v*L; w=55+1.5*v
        fold=(5.0*np.cos(u*5.2+.6*np.sin(v*3)*(1 if back else -1))+2.2*np.sin(u*9.5+1.5*v+back))*sst(0,.35,v)*(1-.25*v); vf=2.6*np.sin((v*7.5+np.abs(u)*2.4)*np.pi)*np.exp(-((v-.28)/.26)**2)*(1-np.abs(u)**2)
        xs=(752+crv(v,[0,.1,.4,1],[0,4,6,4])-6*np.abs(u)**2+fold*.75+vf) if not back else (586-crv(v,[0,.1,.3,.6,1],[0,7,17,21,22])+8*np.abs(u)**2-fold*.75-vf)
        P=px(xs,u*w,y); P=cl.fine(P,int(300*ek.Q)+8,int(640*ek.Q)+8); u,v=np.meshgrid(np.linspace(-1,1,P.shape[0]),np.linspace(0,1,P.shape[1]),indexing='ij'); lu,lv=bdist(P); e=np.minimum(np.minimum((1-np.abs(u))*55,(1-v)*250*IT(u,[0,1],[.88,.88])),200); low=sst(.80,.86,v*1.); wd=np.where((1-v)*250*.88<(1-np.abs(u))*55,13.,7.); b=sst(3.2,4.2,e)*sst(4.2+wd,3.2+wd,e); st=g_(e-1.7,.5)
        p=sheet(P,2.6*K,(1.5*b-.5*st+.18*np.sin(e*2.4)*b)*K,c=px(665,0,500),bone='skirtB' if back else 'skirtF',name='tabard'); cloth(p,seed=7+back); bb=np.r_[b.ravel(),b.ravel()]; thr=np.r_[(np.sin(lu/K*2.6)*.5+.5).ravel()]*1.; thr=np.r_[thr,thr]; p.col=lerp(p.col,GOLD*(.72+.45*thr*.6)[:,None],bb[:,None]); p.team=p.team*(1-bb); p.metal=.55*bb; p.rough=lerp(p.rough,.5,bb); p.matg=bb; add(p)
def cape():
    """Blue of the game view (02): scarf round the neck and a short, worn cape. Not on the model sheet."""
    import cloth as cl
    n,m=64,72; u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(0,1,m),indexing='ij'); hem=1+.05*np.sin(u*7+1)+.035*np.sin(u*17)-.07*np.abs(u)**2
    y=157+305*v*hem; w=crv(v,[0,.12,.32,.5,1],[58,76,88,112,134]); f=(9*np.cos(u*9.5+.7*np.sin(v*2.6))+4*np.sin(u*17+2.2*v+1))*sst(.05,.6,v)
    x=crv(v,[0,.05,.12,.25,.5,1],[582,560,543,533,531,518])+20*np.abs(u)**2.4*(1-.35*v)-f; P=cl.fine(px(x,u*w+f*.25*np.sin(u*9.5),y),int(420*ek.Q)+8,int(520*ek.Q)+8)
    lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/K; b=sst(2.5,3.3,e)*sst(8.2,7.4,e); p=sheet(P,3.0*K,(1.0*b+.16*np.sin(e*2.4)*b)*K,c=px(665,0,330),bone='capeA',name='cape'); cloth(p,seed=31); vv=np.broadcast_to(np.linspace(0,1,P.shape[1]),P.shape[:2]).ravel(); p.col=p.col*(1-.45*np.r_[vv,vv]**3*(.6+.8*fbm(p.v,14,4,5)+.4))[:,None].clip(.35); bb=np.r_[b.ravel(),b.ravel()]; p.col=lerp(p.col,GOLD*.62,bb[:,None]); p.team=p.team*(1-bb); p.metal=.4*bb; p.rough=lerp(p.rough,.55,bb); p.matg=bb; add(p)
    # scarf: three loose rolls round the neck
    for k,(r,yy,t0) in enumerate(((76,158,13),(86,169,12),(69,150,10))):
        a=np.linspace(0,2*np.pi,72,endpoint=False); q=px(655+(r+4)*np.cos(a)*np.where(np.cos(a)>0,1.02,1.0),(r+10)*np.sin(a),yy+9*np.cos(a)*(np.cos(a)>0)+2.5*np.sin(3*a+k*2)); q=np.concatenate([q,q[:1]])
        p=tube(q,np.full(len(q),t0*K),int(700*ek.Q),int(120*ek.Q),cap=False,bone='chest',name='scarf',disp=lambda t,an,k=k:(1.5*np.sin(an*4+t*np.pi*14+k)+1.1*np.sin(an*7-t*np.pi*22)+.8*np.sin(t*np.pi*46+an*2))*K); cloth(p,seed=33+k); add(p)
def tassets():
    global WF; WF='tas'
    rad=np.radians
    for k in range(4):
        y0=399+33*k; y1=y0+37; o=(3-k)*1.6; a,v=grid(460,130,0,1); y=lerp(y0,y1,v); q=(y-400)/133.; W=lerp(94,119,q)+o; t=lerp(lerp(.66,.84,q),np.pi-lerp(.60,.86,q),a); P=px(657+(80+o)*np.cos(t)*np.where(np.cos(t)>0,1.38,.90),W*np.sin(t)**.85,y); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/K; p=sheet(P,4*K,(1.1*sst(5.5,4,e)-.9*g_(e-6.3,.9))*K,c=px(657,20,y0),bone='thighL',name='plate'); both(steel(p,62+k,tone=.95)); j=int(.75*P.shape[1]); i=[int(x*P.shape[0]) for x in (.06,.14,.5,.86,.94)]; Q_=P[i,j]; both(studs(Q_,nrm((Q_-px(657,0,0))*[1,1,0]),2.4,'thighL',66))
    WF=None
# ---------------------------------------------------------------- legs
def ell(t,c,h,y,e=2.1,keel=0.,kt=0.,kw=.16):
    """closed section: c=(xs,d), h=(half depth, half width)"""
    cs,sn=np.cos(t),np.sin(t); r=(np.abs(cs/h[0])**e+np.abs(sn/h[1])**e)**(-1/e); a=np.abs((t-kt+np.pi)%(2*np.pi)-np.pi); r=r+keel*np.exp(-a/kw); return px(c[0]+r*cs,c[1]+r*sn,y)
GY=[660,690,720,750,780,800,820,850]; GD0=[50,46,48,60,72,77,78,79]; GD1=[133,130,128,126,123,124,132,140]; GX0=[588,586,583,590,598,602,597,590]; GX1=[688,700,693,682,676,676,682,690]
def leg():
    # cuisse
    t,v=grid(560,260,-np.pi,np.pi,wrap=True); bot=lambda t:np.interp(np.abs(t),[0,.8,1.4,2.2,np.pi],[592,604,604,585,590]); y=lerp(470,bot(t),v); P=ell(t,(667,84),(crv(y,[470,515,545,610],[44,54,66,60]),crv(y,[470,515,545,610],[24,31,40,39])),y,2.3,4,.15); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/K; p=sheet(P,4*K,(1.*sst(6,4,e)-.8*g_(e-7,1)-1.2*g_(np.sin(t-1.95),.015))*K,wu=True,c=px(667,84,540),bone='thighL',name='cuisse'); both(steel(p,70,tone=.78))
    # wrapped leather round the knee
    q=tube([px(655,85,568),px(654,86,610),px(650,87,640),px(645,88,676)],[43*K,44*K,42*K,43*K],320,200,up=(1,0,0),flat=1.12,bone='shinL',name='wrap',disp=lambda t,a:(2.6*np.abs(np.sin(t*np.pi*6))**.5-2.)*K); q.mat='leather'; both(leather(q,71,1.05))
    # small lame, knee plate with keel, boss
    t,v=grid(300,70,-1.25,1.45); y=lerp(566+10*np.abs(t-.1)**1.2,600+12*np.abs(t-.1)**1.2,v); P=ell(t,(672,88),(66,42),y,2.1,5,.15); both(steel(sheet(P,3.6*K,c=px(660,88,590),bone='thighL',name='plate'),72)); both(trim(P[::3,0],2.2,'thighL',73))
    t,v=grid(420,360,-1.30,1.50); tp=593+17*np.abs(t-.12)**1.1; bt=689-24*np.abs(t-.12)**1.0; y=lerp(tp,bt,v); pk=np.exp(-np.abs(y-637)/34.)*1.; R=crv(y,[585,612,637,662,692],[62,70,76,62,45]); wd=crv(y,[585,612,637,662,692],[42,43,44,43,41]); P=ell(t,(667+0*y,90+.03*(y-637)*0),(R,wd),y,1.9,5,.15,.22); lu,lv=bdist(P); e=np.minimum(lv,lv[:,-1:]-lv)/K; p=sheet(P,4.5*K,(2.4*np.exp(-np.abs(y-637)/4.)-.9*g_(e-6.5,1))*K,c=px(650,88,637),bone='shinL',name='plate'); both(steel(p,74,tone=1.0)); both(trim(P[::3,0],3.2,'shinL',75),trim(P[::3,-1],3.0,'shinL',76))
    c=px(676,133,632); a=np.linspace(0,2*np.pi,80); both(trim(c+np.stack([20*np.cos(a),0*a+.5,20*np.sin(a)],-1)*K,4.2,'shinL',77)); u,v=grid(120,60,0,2*np.pi,.02,1.5,wrap=True); P=c+np.stack([18*np.sin(v)*np.cos(u),13*np.cos(v)-2,18*np.sin(v)*np.sin(u)],-1)*K; both(steel(sheet(P,2*K,wu=True,c=c-A(0,.03,0),bone='shinL',name='boss'),78))
    # greave
    t,v=grid(620,560,-np.pi,np.pi,wrap=True); tp=np.interp(np.abs(t),[0,.9,np.pi/2,2.2,np.pi],[684,672,681,664,668]); bt=np.interp(np.abs(t),[0,.5,1.2,np.pi/2,2.1,np.pi],[809,818,842,850,836,827]); y=lerp(tp,bt,v); d0,d1,x0,x1=[crv(y,GY,q) for q in (GD0,GD1,GX0,GX1)]; f=lambda t,y,o=0.:(lambda d0,d1,x0,x1:ell(t,((x0+x1)/2,(d0+d1)/2),((x1-x0)/2+o,(d1-d0)/2+o),y,2.05,5,.12,.14))(*[crv(y,GY,q) for q in (GD0,GD1,GX0,GX1)]); P=f(t,y); seam=np.minimum(np.abs(np.sin(t/2-np.pi/4)),np.abs(np.sin(t/2+np.pi/4))); cuff=sst(701,698,y)*sst(1.1,1.35,np.abs(t)); p=sheet(P,4.2*K,(2.0*cuff-1.5*g_(seam,.012)*sst(700,712,y))*K,wu=True,c=px(645,90,750),bone='shinL',name='greave'); both(steel(p,80,tone=.84)); T=np.linspace(-np.pi,np.pi,160)[:-1]; both(trim(f(T,np.interp(np.abs(T),[0,.5,1.2,np.pi/2,2.1,np.pi],[809,818,842,850,836,827]),1.),3.1,'shinL',81,closed=True),trim(f(T,np.interp(np.abs(T),[0,.9,np.pi/2,2.2,np.pi],[684,672,681,664,668]),.5),2.1,'shinL',82,closed=True))
def foot():
    B='footL'; o=px(642,104,890); an=np.radians(14); fx=A(np.cos(an),np.sin(an),0); sx=A(-np.sin(an),np.cos(an),0); W=lambda l,s,h:o+(fx*np.asarray(l)[...,None]+sx*np.asarray(s)[...,None]+A(0,0,1)*np.asarray(h)[...,None])*K
    LX=[-50,-46,-30,0,30,60,85,105,117,120]; HW=[3,18,25,27,30,34,32,24,11,3]; HT=[30,46,56,62,56,46,35,25,17,9]; SH_=[0,0,-1,0,1,2,3,3,2,1]
    def surf(l,a,k=0.): w=crv(l,LX,HW)+k; h=crv(l,LX,HT)+k; e=.80; return W(l,crv(l,LX,SH_)+w*np.sign(np.cos(a))*np.abs(np.cos(a))**e,9+(h-9)*np.sin(a)**.85)
    q,a=grid(420,260,0,1,0,np.pi); l=lerp(-50,120,q); p=sheet(surf(l,a,-2.5),3*K,c=W(20,0,5),bone=B,name='boot'); both(steel(p,90,tone=.45))
    ed=[(120,88),(94,66),(72,44),(50,22),(28,2)]   # toe cap and lames, each over the next
    for k,(l1,l0) in enumerate(ed):
        q,a=grid(150,300,0,1,0,np.pi); bow=9*np.abs(np.cos(a))**1.5; l=lerp(l0-(6+bow if k<5 else 0),l1-(0 if k==0 else bow),q); l=np.minimum(l,120); P=surf(l,a,1.2+1.3*(4-k)*.6); lu,lv=bdist(P); p=sheet(P,3.4*K,(1.6*np.exp(-np.abs(a-np.pi/2)/.09)+1.0*sst(6,4,lu/K))*K,c=W(20,0,5),bone=B,name='plate'); both(steel(p,91+k,tone=1.0)); 
        if k in (1,3,4): both(trim(P[0,::4],1.9,B,96+k))
    q,a=grid(200,300,0,1,0,np.pi); l=lerp(-51,-4,q); P=surf(l,a,1.5); both(steel(sheet(P,3.4*K,c=W(0,0,5),bone=B,name='plate'),97,tone=.95))
    th=np.linspace(0,1,160); ol=np.r_[np.stack([lerp(-52,122,th),crv(lerp(-50,120,th),LX,HW)+3],1),np.stack([lerp(122,-52,th),-crv(lerp(120,-50,th),LX,HW)-3],1)]; u,v=grid(320,40,0,1,-1,1); l=lerp(-52,122,u); w=crv(np.clip(l,-50,120),LX,HW)+3; P=W(l,crv(np.clip(l,-50,120),LX,SH_)+v*w,0*u+5.5+3.0*sst(95,122,l)); p=sheet(P,9*K,c=W(20,0,-50),bone=B,name='sole'); both(leather(p,99,1.6))
# ---------------------------------------------------------------- shield, scabbard, sword
SPSI=np.radians(33); SW_,SC_=95.,56.; SX=lambda y:crv(y,[318,370,450,600,717,740],[790,806,809,797,780,777])-0.; SA=lambda y:(447-241)-(y-400)*.131; SF=lambda y:crv(y,[300,360,430,500,600,660,700,736],[1.,1.,.985,.93,.70,.44,.22,.012])
def shield_at(q,y,o=0.,full=None):
    f=SF(y) if full is None else full; qq=q*f; n=A(np.cos(SPSI),np.sin(SPSI),0); t=A(-np.sin(SPSI),np.cos(SPSI),0); C=px(SX(y),SA(y),y); return C+(t*(qq*SW_)[...,None]-n*(SC_*np.abs(qq)**1.75)[...,None]+n*(np.asarray(o)+3.5*g_(qq,.05))[...,None]*1.)*K
def eagle(x,y):
    """Eagle with spread wings, x right, y up, half height = 1 -> height field 0..1 and gap"""
    H=np.zeros(np.broadcast(x,y).shape)
    def cap(p,q,r0,r1,h=1.,b=0.):
        nonlocal H; p=A(*p);q=A(*q); d=q-p; t=np.clip(((x-p[0])*d[0]+(y-p[1])*d[1])/(d@d),0,1); bend=b*np.sin(np.pi*t); nx=A(-d[1],d[0])/np.linalg.norm(d); D=np.hypot(x-p[0]-t*d[0]-bend*nx[0],y-p[1]-t*d[1]-bend*nx[1]); r=r0+(r1-r0)*t; k=np.sqrt(np.clip(1-(D/r)**2,0,1))*h; H=np.maximum(H,k)
    for s in (1,-1):
        for i in range(9): # flight feathers
            f=i/8; root=lerp(A(.36,.42),A(.09,-.02),f**1.0); tip=lerp(A(.66,.82),A(.34,-.36),f)+A(.10*np.sin(np.pi*f),0); cap(root*[s,1],tip*[s,1],.052,.024,.72+.03*(i%2),-.03*s)
        for i in range(7): f=i/6; root=lerp(A(.34,.50),A(.07,.10),f); tip=lerp(A(.52,.52),A(.24,-.10),f)+A(.05*np.sin(np.pi*f),0); cap(root*[s,1],tip*[s,1],.048,.026,.88,-.02*s)
        cap((s*.05,.26),(s*.36,.50),.085,.060,1.,.06*s)
        cap((s*.05,-.22),(s*.20,-.46),.055,.032,.9); cap((s*.20,-.46),(s*.24,-.54),.05,.045,.9)
        for a in (-.6,0,.6): cap((s*.23,-.53),(s*.23+.11*np.sin(a+s*.3),-.53-.10*np.cos(a)),.026,.012,.85)
    for i,a in enumerate((-.42,-.21,0,.21,.42)): cap((a*.12,-.36),(np.sin(a)*.55,-.36-np.cos(a)*.52),.05,.055,.75+.05*(i%2))
    cap((0,.30),(0,-.30),.135,.075,1.); cap((0,.34),(-.02,.58),.085,.070,1.); cap((-.03,.62),(-.10,.625),.080,.055,1.); cap((-.13,.625),(-.215,.555),.042,.010,1.)
    return H
def shield():
    B='itemL'; ytop=lambda q:318+36*np.abs(q)**1.7; q,v=grid(620,1250,-1,1); y=lerp(ytop(q),736,v**1.0); P=shield_at(q,y); lu,lv=bdist(P); f=SF(y); wloc=f*SW_*1.22; lat=(1-np.abs(q))*wloc*np.cos(np.arctan(np.abs(np.gradient(SF(np.linspace(318,736,P.shape[1])),418/P.shape[1])*SW_*1.2))); e=np.minimum(lat,(y-ytop(q))*.95); rim=sst(14.5,12.5,e); x_=q*f*SW_*1.12; Y_=y; ex,ey=(x_+6)/112.,(496-Y_)/104.; H=eagle(ex*1.0,ey); em=sst(.02,.12,H); groove=g_(e-17,1.2); chip=sst(.55,.75,fbm(P,14,4,5))*(1-rim)*(1-em)
    dsp=3.2*rim*np.clip(e/2.,0,1)**.4-.9*groove+em*(1.2+3.6*H)-.7*chip; p=sheet(P,6*K,dsp*K,c=px(700,190,500),bone=B,name='shield'); steel(p,100,1.2,.95); w0=lambda a:np.r_[a.ravel(),0*a.ravel()]; fld=w0((1-rim)*(1-em)); gd=w0(np.maximum(rim,em)); n=len(p.v); gc=gold(p.copy(),101); p.col=lerp(p.col,gc.col*(.62+.5*w0(em*H)+.38*w0(rim))[:,None],gd[:,None]); p.rough=lerp(p.rough,gc.rough,gd); scr=sst(.90,.97,1-np.abs(noise(p.v@rot('x',35),26,9)))*sst(.05,.35,noise(p.v,8,4)); bare=np.clip(w0(chip)*.8,0,1); pc=GREYC*(.80+.35*fbm(p.v,9,4,3)+.12*noise(p.v,60,8))[:,None]; tm=fld*(1-bare); p.col=lerp(p.col,pc,tm[:,None]); p.team=tm; p.metal=lerp(p.metal,.25,tm); p.rough=lerp(p.rough,.55,tm); p.matg=gd; i0=len(p.v)//2; p.col[i0:]=WOOD*(.75+.5*ridged(p.v[i0:]*[3,3,.25],22,4,5))[:,None]; p.metal[i0:]=0; p.rough[i0:]=.8; p.team[i0:]=0; p.matg[i0:]=0; p.mat='shield'; add(p)
    Q_=[(s,yy) for s in (1,-1) for yy in (380,440,500,555,605,650,690)]; pts=np.array([shield_at(A(s*(1-7.5/(SF(A(float(yy)))[0]*SW_*1.22))),A(float(yy)),3.5)[0] for s,yy in Q_]+[shield_at(A(qq),A(318+36*abs(qq)**1.7+7.),3.5)[0] for qq in (-.7,-.35,0.,.35,.7)]); nn=A(np.cos(SPSI),np.sin(SPSI),0); add(studs(pts,np.repeat(nn[None],len(pts),0),3.4,B,102,lambda p,s:gold(p,s,1.1)))
    L=np.array([shield_at(A(0.*0+q_),A(yy),-7)[0] for q_,yy in ((-.55,470.),(-.3,470.),(0.,470.),(.3,470.),(.55,470.))])-nn*10*K; add(leather(tube(L,5*K,120,16,flat=2.2,up=(0,0,1),bone=B,name='strap'),103))
def scabbard():
    a=px(640,-94,408); b=px(628,-158,664); d=nrm(b-a); s=nrm(np.cross(d,A(1,0,0))); n=np.cross(d,s); L=np.linalg.norm(b-a); C=lambda t:a+d*(L*t); t=np.linspace(0,1,40); q=tube(C(t[:,None]) if False else a+d*(L*t)[:,None],np.interp(t,[0,.05,.9,.97,1],[12,11.5,9.5,7,1.5])*K,300,60,up=n,flat=1.0,bone='hips',name='scabbard',disp=None); 
    v=q.v-a; h=v@n; q.v=q.v-np.outer(h*.62,n); add(leather(q,110,.55))
    for z0,z1,r in ((0.,.07,13.2),(.30,.335,12.2),(.885,.99,10.)):
        t=np.linspace(z0,z1,12); q=tube(a+d*(L*t)[:,None],(np.interp(t,[0,.05,.9,.97,1],[12,11.5,9.5,7,1.5])+1.6)*K,40,60,up=n,bone='hips',name='trim'); h=(q.v-a)@n; q.v=q.v-np.outer(h*.60,n); add(gold(q,111))
def sword(c,a,flat):
    """a: direction of the blade, flat: normal of the blade's flat side"""
    B='itemR'; a=nrm(A(*a)); f=nrm(A(*flat)-a*(A(*flat)@a)); e=np.cross(a,f); W=lambda l,s,h:c+a*np.asarray(l)[...,None]+e*np.asarray(s)[...,None]+f*np.asarray(h)[...,None]
    l,t=grid(900,140,0,1,0,2*np.pi); x=lerp(.062,.90,l); w=.029*crv(l,[0,.06,.75,.93,1],[1.05,1.,.80,.52,.02]); cs=np.cos(t); s=w*np.sign(cs)*np.abs(cs); h=.0062*(1-np.abs(cs)**1.0)*np.sign(np.sin(t))*crv(l,[0,.8,1],[1,.8,.1])*(1-.55*g_(s,.0065)*sst(.72,.62,l)); V=W(x,s,h); p=Part(V.reshape(-1,3),grid_f(*l.shape,False,False),STEEL,.3,1.,bone=B,name='blade').orient(); add(steel(p,120,.5,1.35,.35))
    q=tube([W(.054+.020*abs(z/.105)**2,z,0.) for z in np.linspace(-.108,.108,9)],[.0135,.0105,.0095,.0105,.0135,.0105,.0095,.0105,.0135],180,30,up=f,bone=B,name='trim'); add(gold(q,121)); add(leather(tube([W(-.075,0.,0.),W(.050,0.,0.)],.0150,200,40,up=f,bone=B,name='grip',disp=lambda t,a:.0016*np.abs(np.sin(t*np.pi*11+a/2))**.6),122)); u,v=grid(90,60,0,2*np.pi,0,np.pi,wrap=True); r=.0245; P=W(-.094,0.,0.)+(a*np.cos(v)[...,None]+e*(np.sin(v)*np.cos(u))[...,None]+f*(np.sin(v)*np.sin(u))[...,None])*r; add(gold(sheet(P,.004,wu=True,c=W(-.094,0.,0.),bone=B,name='trim'),123))
SWA=nrm(A(.62,-.20,-.76))
GAME=False
def make(q=1.,only=None,sheetpose=False):
    ek.Q=q; parts.clear(); F=[pelvis,cuirass,helmet,pauldron,sleeve_part,couter,vambrace,belt,tabards,tassets,leg,foot,shield,scabbard]
    if not sheetpose or GAME: F.append(cape)
    for f in F:
        if only is None or f.__name__ in only: f()
    if only is None or 'fist' in only:
        for s,b in ((1,'handL'),(-1,'handR')): add(fist(FI*[1,s,1],SWA if s<0 else (.85,-.45,.1),(WR-FI)*[1,s,1],(0,s,0) ,b,130+s,1.18))
    if not sheetpose and (only is None or 'sword' in only): sword(FI*[1,-1,1],SWA,(0,1,0))
    return list(parts)
