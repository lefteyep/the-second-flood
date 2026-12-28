"""Crossbowman "blue hood", measured from bilder/v3/menschen-armbrustschuetze-v2-modellblatt.png (front axis x=258, side axis x=621, back axis x=997, ground y=908).
All numbers are pixels of that sheet. Built where the sheet shows it; fit() moves arms and legs onto the Footman's joints afterwards, so that all movements fit."""
import numpy as np, ek, foot, footbase as FB
from ek import *
from foot import K,grid,g_,leather,cloth,studs,bdist,fist,merge,st,iron,px,BLUE,CREAM,EL,WR,SH,FI
from footbase import BLACK,LEA,WOOD
Z=.97; KS=K*Z; KB=.9*KS; parts=[]   # KB: the crossbow is 10 % smaller than on the sheet (Paulo)
def P3(f,d,y): return px(665+Z*np.asarray(f,float),Z*np.asarray(d,float),890-(908-np.asarray(y,float))*Z)   # f forward, d to the left, y sheet height
def add(*p): parts.extend(p)
def both(*p):
    for q in p:
        m=q.mirror()
        if hasattr(q,'wfun'): m.wfun=mirw(q.wfun)
        if hasattr(q,'nut'): m.nut=q.nut
        add(q,m)
def mirw(fn):
    sw=lambda k:k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in 'LR' and k[:4] in('arm'+k[-1],'fore','hand','thig','shin','foot','item') else k
    return lambda P:{sw(k):w for k,w in fn(P*[1,-1,1]).items()}
YS=lambda P:908-P[:,2]/KS     # sheet height of a point
cl=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
BRN=hexc('#4d3d31'); BR2=hexc('#463729'); SKIN=hexc('#a87659'); DIRT=hexc('#5b4938')
def sec(t,w,f,b,y,e=2.15,c0=0.,d0=0.):
    c,s=np.cos(t),np.sin(t); q=np.where(c>0,f,b); r=(np.abs(c/q)**e+np.abs(s/w)**e)**(-1/e); return P3(c0+r*c,d0+r*s,y)
rim=lambda e,a=4.5: 1.0*sst(a,a-1.2,e)-.8*g_(e-a-1.,.7)
def lea(p,seed,k=1.,col=BRN):
    """matt dark-brown leather or waxed cloth, worn lighter on ridges"""
    leather(p,seed,1.); l=p.col@A(.2126,.7152,.0722); p.col=np.asarray(col)*k*(l/np.median(l))[:,None].clip(.35,2.4); p.rough=np.clip(p.rough+.12,.5,.95); return p
def buckle(c,x,y,n,w,h,r,bone,seed,name='buckle'):
    """c centre in metres, x/y directions in the plane, n outwards; w,h in px"""
    q=np.array([[-1,-1],[1,-1],[1,1],[-1,1]],float); q=np.array([lerp(q[j],q[(j+1)%4],k/8) for j in range(4) for k in range(8)]); s=np.sign(q)*np.abs(q)**1.0; q=q*(1-.10*(np.abs(q).min(1)**4)[:,None]); C=c+(x*(q[:,:1]*w/2)+y*(q[:,1:]*h/2)+n*2.)*KS
    a=brass(st(tube(np.r_[C,C[:1]],r*KS,170,14,bone=bone,name=name),seed,1.25)); b=brass(st(tube(c+(x*np.linspace(-w/2,w*.45,6)[:,None]+n*3.)*KS,r*.62*KS,40,10,bone=bone,name=name),seed+1,1.25)); return a,b
def crump(a,y,seed,f=1.,amp=5.,sl=.0):
    """irregular creases of heavy cloth or leather: warped ridges running mostly around the limb, never evenly spaced"""
    y=np.asarray(y,float); a=np.broadcast_to(a,y.shape); q=np.stack([np.cos(a)*.8,np.sin(a)*.8,(y+sl*np.sin(a+.7)*20)*.030*f],-1).reshape(-1,3); w=np.stack([noise(q,1.3,seed+i) for i in range(3)],-1)*A(.35,.35,.22); r1=1-np.abs(noise(q+w,1.35,seed+5)); r2=1-np.abs(noise(q+w*1.3,2.7,seed+6)); m=sst(-.35,.45,noise(q,1.1,seed+9)); h=sst(.55,1.,r1)**1.4*(.45+.55*m)+.38*sst(.5,1.,r2)**1.3*m; return amp*(h-.32).reshape(y.shape)
BRASS=hexc('#7d6a4c')
def brass(p): l=p.col@A(.2126,.7152,.0722); p.col=BRASS*(l/np.median(l))[:,None].clip(.3,2.2); return p
# ---------------------------------------------------------------- jacket
JY=[150,165,185,205,230,260,300,330,347,365,400,440,470]; JW=[36,46,58,66,72,77,73,72,74,77,83,89,93]; JF=[26,32,40,50,60,68,72,72,74,75,77,79,81]; JB=[30,36,42,46,48,50,48,43,43,45,49,53,56]
def jac(t,y,o=0.): return sec(t,crv(y,JY,JW)+o,crv(y,JY,JF)+o,crv(y,JY,JB)+o,y,2.3)
WJ=lambda P:(lambda y,l:(lambda a,b,c:{'chest':1-a,'spine':a*(1-b),'hips':a*b*(1-c),'thighL':a*b*c*l,'thighR':a*b*c*(1-l)})(cl(268,325,y),cl(315,350,y),.62*cl(375,475,y)))(YS(P),np.clip(.5+P[:,1]/.16,0,1))
def quilt(s,y,w=21.,h=36.):
    a=s/w+y/h; b=s/w-y/h; q=lambda x:np.abs(np.sin(np.pi*x)); return (np.minimum(q(a),q(b)))
def jacket():
    u,v=grid(1200,860); y=lerp(158,468,v); gp=np.interp(y,[0,352,368,470],[.5,.6,2.2,9.]); W=crv(y,JY,JF); t0=gp/W; t=lerp(t0,2*np.pi-t0,u); s=np.where(t<np.pi,t,t-2*np.pi)*76
    hem=1.5*np.sin(t*7+1)*sst(400,468,y)+.8*np.sin(t*17)*sst(420,468,y); wr=crump(t,y,4,.7,3.4)
    P=jac(t,y,0.+hem+wr); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/KS; q=quilt(s,y); edge=sst(6.,10.,e); dsp=(1.5*q**.55-.6)*edge+(1-edge)*rim(e,4.2)+.25*np.sin(lu/KS*2.4)*g_(e-5.4,.7); back=g_(np.abs(t-np.pi)*50,1.4)*(y<338)
    p=sheet(P,5*KS,(dsp-1.6*back)*KS,c=P3(8,0,300),bone='chest',name='jacket'); lea(p,1,1.); n2=lambda a:np.r_[a.ravel(),0*a.ravel()+.6]; p.col=p.col*(.80+.26*n2(np.where(edge>.5,q**.5,.8)))[:,None]; p.wfun=WJ; p.mat='leather'; add(p)
    # collar and closing strap on the chest
    for d0,d1 in ((-22,22),):
        u,v=grid(260,50,-1,1); w=5.6*(1-.0*u); P=jac((u*22)/70.,293+v*5.5*sst(1.02,.86,np.abs(u))**.5,5.); p=sheet(P,3*KS,-.6*g_((1-np.abs(v))*5.5-1.5,.5)*KS,c=P3(8,0,293),bone='chest',name='strap'); lea(p,3,1.25); p.wfun=WJ; add(p); [add(b) for b in buckle(jac(A(.0),A(293.),7.)[0],A(0,1,0),A(0,0,1),A(1,0,0),13,12,1.5,'chest',5)]; add(studs(jac(A(-.26,.26),A(293.,293.),7.5),[A(1,0,0)]*2,1.6,'chest',6,iron))
    # dark inside of the coat and hips
    t,v=grid(300,160,-np.pi,np.pi,wrap=True); p=sheet(jac(t,lerp(300,455,v),-9),3*KS,wu=True,c=P3(8,0,400),bone='hips',name='inner'); cloth(p,hexc('#1a1512'),9,0.); p.mat='black'; p.wfun=WJ; add(p)
# ---------------------------------------------------------------- belt, pouch, quiver, sashes
def belt():
    t,v=grid(1100,100,-np.pi,np.pi,wrap=True); w=10.; y=347+(v-.5)*2*w; P=jac(t,347+0*y,8.); P[...,2]=P3(0,0,y)[...,2]; e=np.minimum(v,1-v)*2*w; p=sheet(P,4*KS,(rim(e,2.2)*.7+.25*np.sin(t*300)*g_(e-3.2,1.))*KS,wu=True,c=P3(10,0,347),bone='hips',name='belt'); add(lea(p,20,1.25))
    [add(b) for b in buckle(jac(A(.05),A(347.),11.)[0],A(0,1,0),A(0,0,1),A(1,0,0),27,25,2.4,'hips',21)]; Q_=jac(A(-.42,.36,.80,np.pi),A(347.,347,347,347),11.5); add(studs(Q_,nrm((Q_-P3(10,0,347))*[1,1,0]),2.,'hips',22,iron))
    for a in (-.66,.60,2.55,-2.55):   # belt loops
        u,vv=grid(50,150,-1,1); yy=lerp(335,372 if a in(-.66,) else 361,vv); P=jac(a+u*.075,347+0*yy,12.+2*np.sin(vv*np.pi)); P[...,2]=P3(0,0,yy)[...,2]; add(lea(sheet(P,3*KS,rim((1-np.abs(u))*5.6,1.8)*.6*KS,c=P3(10,0,347),bone='hips',name='strap'),23,1.3))
    # slanting strap to the quiver
    s,v=grid(420,50,0,1,-1,1); t=lerp(-.02,-1.02,s); y=lerp(364,404,s**.9)+v*5.6; p=sheet(jac(t,y,7.),3*KS,rim((1-np.abs(v))*5.6,1.8)*.6*KS,c=P3(10,0,380),bone='hips',name='belt'); p.wfun=WJ; add(lea(p,24,1.25)); c=jac(A(-.93),A(398.),10.)[0]; n=nrm((c-P3(10,0,398))*[1,1,0]); th=np.linspace(0,2*np.pi,24); x=np.cross(A(0,0,1),n); r=st(tube(np.array([c+(x*np.cos(q)*7.5+A(0,0,1)*np.sin(q)*9)*KS for q in th]),1.6*KS,90,12,bone='hips',name='buckle'),25,1.1); r.wfun=WJ; add(r)
def pouch():
    o=jac(A(.80),A(385.),10.)[0]; n=nrm((o-P3(8,0,385))*[1,1,0]); n=nrm(n+A(.25,0,0)); s=np.cross(A(0,0,1),n); W=25.; D=11.; se=lambda a,w,d:(np.abs(np.cos(a)/w)**4+np.abs(np.sin(a)/d)**4)**(-1/4); W3=lambda x,z,y:np.stack(np.broadcast_arrays(*[o[i]+(s[i]*x+n[i]*z)*KS for i in(0,1)],P3(0,0,y)[...,2]),-1)
    u,a=grid(320,420,0,1,0,2*np.pi); y=lerp(356,412,u); k=crv(u,[0,.04,.5,.93,1],[.55,.95,1.04,.96,.5]); r=se(a,W,D)*k; p=Part(W3(r*np.cos(a),D+r*np.sin(a),y).reshape(-1,3),grid_f(*u.shape,False,False),LEA,.6,bone='hips',name='pouch').orient(); add(lea(p,30,1.15))
    u,v=grid(300,300,-1,1); yb=386+7*np.sqrt(np.clip(1-u**2,0,1)); y=lerp(353.5,yb,v); z=2*D+3.+1.6*np.sin(v*np.pi)-7*np.abs(u)**4-9*sst(.16,0,v); P=W3(u*(W+1.5),z,y); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/KS; add(lea(sheet(P,2.6*KS,(rim(e,2.6)+.3*np.sin(lu/KS*2.5)*g_(e-4.4,.6))*KS,c=o,bone='hips',name='pouch'),31,1.3))
    u,v=grid(40,140,-1,1); add(lea(sheet(W3(u*4.6,2*D+5.4+0*v,lerp(376,402,v)),2.2*KS,c=o,bone='hips',name='strap'),32,1.2)); [add(b) for b in buckle(W3(0.,2*D+6.,390.),s,A(0,0,1),n,10,12,1.3,'hips',33)]
    for y_,q in ((356,1),(412,-1)):
        uu,aa=grid(60,300,0.,1.,0,2*np.pi); r=se(aa,W,D)*.56*uu; add(lea(sheet(W3(r*np.cos(aa),D+r*np.sin(aa),0*r+y_),2*KS,c=W3(0.,D,385.),bone='hips',name='pouch'),34,1.))
def quiver():
    a0,a1=P3(2,-91,381),P3(-2,-101,526); ax=nrm(a1-a0); L=np.linalg.norm(a1-a0)/KS; f=nrm(A(1,0,0)-ax*ax[0]); s=np.cross(ax,f); at=lambda l,a,r,k=1.: a0+ax*(np.asarray(l)*KS)[...,None]+(f*(np.cos(a)*r*k)[...,None]+s*(np.sin(a)*r)[...,None])*KS; W0=lambda P:{'hips':.72+0*P[:,2],'thighR':.28+0*P[:,2]}
    R=lambda l:crv(np.clip(l,0,L),[0,8,L*.5,L-6,L],[17.,16.5,14.5,12.5,9.]); t,v=grid(420,620,-np.pi,np.pi,wrap=True); l=v*L; lace=np.exp(-(np.sin(t-.9)*14/1.6)**2)*(np.cos(t-.9)>0); d=.5*np.sin(l*.5+np.sin(t*2))-1.2*lace; p=sheet(at(l,t,R(l),.86),4*KS,d*KS,wu=True,c=lerp(a0,a1,.5),bone='hips',name='quiver'); lea(p,40,1.15); p.wfun=W0; add(p)
    t,v=grid(120,40,-np.pi,np.pi,0,1,wrap=True); p=sheet(at(0*v+L-1,t,9.5*v,.86),2*KS,wu=True,c=a0,bone='hips',name='quiver'); lea(p,41,1.); p.wfun=W0; add(p); p=sheet(at(0*v+6,t,15.5*v,.86),2*KS,wu=True,c=a1,bone='hips',name='inner'); cloth(p,BLACK,1,0.); p.wfun=W0; p.mat='black'; add(p)
    for l0,h in ((6,7),(39,7),):
        t,v=grid(420,60,-np.pi,np.pi,-1,1,wrap=True); p=sheet(at(l0+v*h,t,R(l0+v*h)+2.6,.86),2.6*KS,rim((1-np.abs(v))*h,2.)*.7*KS,wu=True,c=at(A(l0),A(0.),A(0.))[0],bone='hips',name='strap'); lea(p,42+l0,1.35); p.wfun=W0; add(p); Q_=at(A(l0,l0,l0)*1.,A(-.7,.3,1.6),R(A(l0,l0,l0)*1.)+5,.86); q=studs(Q_,nrm(Q_-(a0+ax*l0*KS)),1.8,'hips',43,iron); q.wfun=W0; add(q)
    L_=[]
    for i in range(16):   # laced seam
        l=52+i*4.9
        for q in (1,-1): L_.append(tube(at(A(l-2.4*q,l+2.4*q),A(.9-.15,.9+.15),R(A(l,l))+1.6,.86),.75*KS,10,7,bone='hips',name='lace'))
    q=merge(L_); q.col[:]=hexc('#8a7256'); q.rough[:]=.9; q.metal[:]=0; q.mat='pad'; q.wfun=W0; add(q)
    rg=np.random.default_rng(4); W_=[];N_=[];Fe=[]
    for i in range(6):   # bolts, feathers up
        c=a0+(f*rg.uniform(-7,7)+s*lerp(-10.5,10.5,i/5))*KS; d=nrm(-ax+f*rg.uniform(-.05,.05)+s*rg.uniform(-.05,.05)); H=rg.uniform(33,38); q=tube([c+ax*10*KS,c+d*H*KS],1.9*KS,60,14,bone='hips',name='bolt'); W_.append(q); N_.append(tube([c+d*(H-3)*KS,c+d*(H+4)*KS],[2.9*KS,3.3*KS],16,16,bone='hips',name='nock'))
        for a in range(3):
            an=a*2.094+i; o=f*np.cos(an)+s*np.sin(an); u,v=grid(26,90); w=6.2*np.sin(np.pi*np.clip(u*0+v,0,1)**.7)**.6; P=c+d*((4+v*(H-8))*KS)[...,None]+o*((1.4+u*w)*KS)[...,None]; q=sheet(P,1.1*KS,.25*np.sin((v*60+u*8)*1.6)*KS,bone='hips',name='bolt'); Fe.append(q)
    q=merge(W_); q.mat='wood'; q.col=WOOD*1.2*(1+.3*noise(q.v*[60,60,6],3.,1))[:,None]; q.rough[:]=.7; q.metal[:]=0; q.wfun=W0; add(q); q=merge(N_); lea(q,44,.8); q.wfun=W0; add(q); q=merge(Fe); q.mat='pad'; q.metal[:]=0; q.col=hexc('#a89c86')*(1+.3*noise(q.v,160,2))[:,None]; q.rough[:]=.9; q.wfun=W0; add(q)
def rag(x,s,k=1.): return k*(3.2*np.sin(x*.23+s)+2.6*np.sin(x*.61+2*s)+2.2*np.sin(x*1.27+s*3)*(np.sin(x*.19+s)>-.2)+3.4*np.abs(np.sin(x*.37+s*1.7))**6)
def blue(p,seed,hemk=None):
    cloth(p,BLUE,seed); foot.fade(p,.35,seed%7)
    if hemk is not None: k=np.r_[hemk.ravel(),hemk.ravel()]*sst(-.45,.35,fbm(p.v,26,4,seed+3)); p.col=lerp(p.col,hexc('#7a593c'),k[:,None]); p.team=p.team*(1-k)
    return p
def borte(p,e,s,e0=4.6,b=3.6):
    """embroidered border: two cords with a herringbone between them, e = distance to the hem, s = way along the hem (sheet px); returns the relief"""
    z=np.clip((e-e0)/b,0,1); on=(e>e0)&(e<e0+b); h=np.where(on,np.abs(np.sin(np.pi*(s/3.4+np.abs(z-.5)*1.5)))**.7,0)*.7+.7*g_(e-e0+.7,.6)+.7*g_(e-e0-b-.7,.6); p._stick=h; return h
def fransen(p,H,D,ln,seed,wf,bone):
    """loose threads at the hem: H points on the hem, D direction"""
    rg=np.random.default_rng(seed); L=[]; n=len(H)
    for i in range(n):
        l=rg.uniform(.35,1.)**1.5*ln*KS; d=nrm(D[i]+rg.normal(size=3)*.28); b=rg.normal(size=3)*.18; L.append(tube(np.array([H[i]-d*2*KS,H[i]+d*l*.5+b*l*.3,H[i]+d*l+b*l]),lambda t:(1.05-.75*t)*KS,14,5,bone=bone,name='faden'))
    q=merge(L); q.col=hexc('#5a4634')*(1+.4*noise(q.v,90,seed))[:,None]; k=sst(-.2,.3,noise(q.v,25,seed+1)); q.col=lerp(q.col,BLUE*.9,k[:,None]); q.team=k*.9; q.rough[:]=.9; q.metal[:]=0; q.mat='cloth'; q.wfun=wf; add(q)
def sash():
    WS=lambda bone:lambda P:(lambda a,l:{'hips':1-a,bone:a*.5,'thighL':a*.5*l,'thighR':a*.5*(1-l)})(cl(360,430,YS(P)),np.clip(.5+P[:,1]/.10,0,1))
    u_,v=grid(300,900,-1,1); t=.92+u_*lerp(.27,.33,v); y=lerp(345,592+rag(u_*30+60,1.)-5*u_,v); yy=np.minimum(y,475); fo=(2.0*np.cos(u_*6.5+.8*np.sin(v*3))+.6*np.sin(u_*15+3*v))*sst(.05,.4,v); P=jac(t,yy,4.5+fo+2.*(1-u_**2)); b_=sst(475,600,y); P[...,2]=P3(0,0,y)[...,2]; P[...,0]-=b_*10*KS; lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/KS; eh=(lv[:,-1:]-lv)/KS; X=type('X',(),{})(); st_=borte(X,eh,lu/KS); p=sheet(P,3*KS,(rim(e,3.4)*.7+st_*.9)*KS,c=P3(0,0,470),bone='skirtF',name='sash'); blue(p,50,sst(560,592,y)); p.wfun=WS('skirtF'); add(p); p.stick=np.r_[st_.ravel(),0*st_.ravel()]; i=np.linspace(0,P.shape[0]-1,70).astype(int); fransen(p,P[i,-1],nrm(P[i,-1]-P[i,-12]),9.,55,WS('skirtF'),'skirtF')
    u,v=grid(420,900,-1,1); d=u*lerp(38,49,v); bot=598+rag(d,2.)+3*u; y=lerp(345,bot,v); b=np.interp(y,[345,400,470,540,600],[50,57,64,69,73]); fo=(3.8*np.cos(u*10+.8*np.sin(v*3))+1.3*np.sin(u*23+3*v))*sst(0,.35,v); P=P3(-(b+fo)+.0042*d**2,d,y); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/KS; eh=(lv[:,-1:]-lv)/KS; X=type('X',(),{})(); st_=borte(X,eh,lu/KS); p=sheet(P,3*KS,(rim(e,3.4)*.7+st_*.9)*KS,c=P3(0,0,470),bone='skirtB',name='sash'); blue(p,52,sst(560,598,y)); p.wfun=WS('skirtB'); add(p); p.stick=np.r_[st_.ravel(),0*st_.ravel()]; i=np.linspace(0,P.shape[0]-1,70).astype(int); fransen(p,P[i,-1],nrm(P[i,-1]-P[i,-12]),9.,56,WS('skirtB'),'skirtB')
# ---------------------------------------------------------------- shoulder cloth and hood
VW=[0,.2,.33,.46,.64,.82,1.,1.25]; CW=[56,69,85,100,116,129,143,156]; VF=[0,.18,.45,.71,1.,1.25]; CF=[47,61,70,78,89,96]; CB=[64,79,85,84,83,83]
def cow(t,v,o=0.):
    c=np.cos(t); top=np.where(c>0,128+30*c**2,128-6*c**2); hem=np.where(c>0,240+11*c**2,240+24*c**2); y=lerp(top,hem,v)
    ys=y-np.where(c>0,30*c**2,14*c**2)-6*np.sin(t*2+.5); env=sst(.62,.34,v)*sst(-.02,.06,v); ro=np.sin(2*np.pi*(ys-131)/23+.7*np.sin(3*t+1)+.4*np.sin(5*t)); ro=ro*(.72+.28*np.sin(4*t+ys*.05))+.30*np.sin(2*np.pi*(ys-131)/11.5+1.3*np.sin(4*t)+.8); lo=(3.6*np.sin(t*11+1.2*np.sin(t*3))+1.8*np.sin(t*19+2))*sst(.55,1.,v)
    o=o+4.4*ro*env+lo+crump(t,y,150,.8,3.2,1.); return sec(t,crv(v,VW,CW)+o,crv(v,VF,CF)+o,crv(v,VF,CB)+o,y,2.05),y
WC=lambda P:(lambda y,d:(lambda a,h:{'chest':(1-a)*(1-h),'armL':a*(1-h)*(P[:,1]>0),'armR':a*(1-h)*(P[:,1]<=0),'head':h})(.88*sst(66,112,d)*sst(150,215,y),.35*sst(150,125,y)))(YS(P),np.abs(P[:,1])/KS)
def cowl():
    t,v=grid(1500,620,-np.pi,np.pi,wrap=True); r=(rag(t*62,3.,.75)+2.5*np.sin(t*9))/112; vv=v*(1+r); P,y=cow(t,vv); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/KS; w=.5*np.sin(t*330+.5*np.sin(y))*0; S_=t*112; X=type('X',(),{})(); st_=borte(X,e,S_); p=sheet(P,3.6*KS,(rim(e,3.)*.6+st_*.9)*KS,wu=True,c=P3(0,0,215),bone='chest',name='cowl'); p.stick=np.r_[st_.ravel(),0*st_.ravel()]; blue(p,60,sst(.86,1.,v)*(sst(.93,.99,v)*.6+.4)); p.wfun=WC; add(p)
    i=np.linspace(0,P.shape[0]-1,int(420)).astype(int); fransen(p,P[i,-1],nrm(P[i,-1]-P[i,-12]),9.,61,WC,'chest')
HYY=[14,16,22,30,50,70,90,110,125,140,152]; HWW=[1,9,21,29,41,48,52,57,57,53,52]; HBB=[1,16,26,35,44,54,61,66,70,71,70]; FEY=[14,18,22,30,33,42,55,70,85,105,125,140,152]; FEE=[6,30,46,62,67,62,54,43,32,22,24,37,48]; OWY=[14,28,34,45,60,80,100,120,140,152,160]; OWW=[0,0,7,22,33,41,43,38,24,10,0]
def hoo(s,y,o=0.):
    """s 0..1 from the opening edge on the left round the back to the right edge"""
    w=crv(y,HYY,HWW)+o; b=crv(y,HYY,HBB)+o; fe=crv(y,FEY,FEE)+o*.3; we=np.minimum(crv(y,OWY,OWW)+o*.3,w*.985); f0=-6.; ph=np.arccos(np.clip(we/w,0,1)); q=np.abs(2*s-1); sg=np.where(s<.5,1,-1); th=(1-q)*1.; k=.42; a=np.where(q>k,(q-k)/(1-k)*1.,0); fr=q>k; phi=a*ph; fF=f0+(fe-f0)*np.sin(phi)/np.maximum(np.sin(ph),1e-3); dF=w*np.cos(phi); psi=np.pi/2*(1-q/k); fB=f0-b*np.sin(psi)*(1+0*w)+f0*0; dB=w*np.cos(psi); f=np.where(fr,fF,f0+(fB-f0)*(b+f0)/b); d=np.where(fr,dF,dB); return P3(f,sg*d,y)
WH=lambda P:(lambda h:{'head':h,'chest':1-h})(sst(156,128,YS(P)))
def hood():
    s,v=grid(1300,760); y=14.3+137*v**1.35; q=np.abs(2*s-1); bk=np.clip(1-q/.42,0,1); fo=(crump((s-.5)*5.,y*1.1+30*np.sin(q*4),140,.8,7.5,1.2)+2.2*np.sin((y*.05+q*7)))*sst(.98,.75,q)*sst(20,50,y)+5*g_(y-119,9)*sst(.75,.4,q); P=hoo(s,y,fo); lu,lv=bdist(P); e=np.minimum(lu,lu[-1:]-lu)/KS; e=np.where(y<33,20,e); seam=g_((s-.5)*230,1.3)
    p=sheet(P,3.4*KS,(rim(e,4.2)*.8-1.1*seam)*KS,c=P3(-8,0,95),bone='head',name='hood',icol=BLUE*.30); blue(p,64); n=s.size; p.col[n:]*=.35; p.wfun=WH; add(p)
    L=[]
    FO_=lambda s,y:(crump((s-.5)*5.,y*1.1+30*np.sin(np.abs(2*s-1)*4),140,.8,7.5,1.2)+2.2*np.sin((y*.05+np.abs(2*s-1)*7)))*sst(20,50,y)+5*g_(y-119,9)
    for q_ in (0,1):   # pale stitches along the edge and over the crown
        for i in range(26): yy=lerp(36,150,i/25); a=.014; L.append(tube(np.array([hoo(A(abs(q_-a*k)),A(yy+j),1.9+.9*(k==1.8))[0] for k,j in ((.6,-1.2),(1.8,0),(3.2,1.4))]),.85*KS,12,8,bone='head',name='lace'))
    for i in range(30): yy=14.3+128*((i+1)/31)**1.35; L.append(tube(np.array([hoo(A(.5+k*.007),A(yy+j),FO_(A(.5+k*.007),A(yy+j))+1.5-.5*abs(k))[0] for k,j in ((-1,-1.),(0,0),(1,1.))]),.8*KS,10,8,bone='head',name='lace'))
    q=merge(L); q.col[:]=hexc('#9c8a6d'); q.rough[:]=.9; q.metal[:]=0; q.mat='pad'; q.wfun=WH; add(q)
def blade(R,T,W,bulge,seed,tone,lift=0.,bone='armL',cen=None,spitz=0.):
    """steel feather of the sheet: broad blade, blunt curved point, one ridge, hammered face, pale worn rim"""
    R,T,c=px(*R),px(*T),px(*cen); mid=(R+T)/2; ax=nrm(T-R); N=nrm(mid-c); N=nrm(N-ax*(N@ax)); S=np.cross(ax,N); L=np.linalg.norm(T-R)/K; rg=np.random.default_rng(seed); u,v=grid(110,330,-1,1)
    w=W/2*crv(v,[0,.15,.45,.70,.83,.92,.97,1],lerp(A(.86,.95,1.,.95,.73,.42,.21,.02),A(.80,.93,1.,.84,.58,.31,.15,.02),spitz)); bend=rg.uniform(-1.5,1.5); q=R+ax*(L*v)[...,None]*K+S*(u*w+bend*np.sin(v*np.pi))[...,None]*K+N*(lift+bulge*np.sin(np.pi*np.clip(v,0,1)**.8)-.24*w*np.abs(u)**1.7)[...,None]*K
    e=np.minimum((1-np.abs(u))*w,(1-v)*L*.55)/1.; h=fbm(q.reshape(-1,3),26,3,seed).reshape(u.shape); d=2.3*np.exp(-np.abs(u*w)/1.4)*sst(1,.8,v)+.35*h+.5*sst(2.2,1.2,e)-.4*g_(e-2.8,.8); p=sheet(q,2.8*K,d*K,c=c,bone=bone,name='feather'); st(p,seed,tone*1.25,1.,.7,.20)
    z=np.r_[(1.+.16*h+.55*sst(1.8,.6,e)*sst(.2,.45,v)-.16*g_(e-3.,1.)+.55*np.exp(-np.abs(u*w-.6)/1.2)*sst(.35,.6,v)-.62*sst(.55,.12,v)).ravel(),0*u.ravel()+.55]; p.shade=z.clip(.15); return p
def feathers():
    V=[(.74,1.08,5,2.5,1.22,1.96),(.56,.92,6,4.5,1.13,2.04),(.38,.74,6,6.5,1.10,2.06),(.22,.53,6,8.5,1.13,2.02)]; L=[]; c=P3(-15,60,235)
    def S(t,v,o): return cow(A(t),A(v),0.)[0][0]+nrm(cow(A(t),A(v),0.)[0][0]-c)*o*KS
    for k,(a,b,n,o,t0,t1) in enumerate(V):
        for i in range(n):
            t=lerp(t0,t1,i/(n-1)); rg=np.random.default_rng(700+k*20+i); R=S(t,a,o-3); T=S(t*1.0+(t-1.55)*.10,b+rg.uniform(-.03,.03),o+2); inv=lambda q:(q[0]/K+668,q[1]/K,890-q[2]/K); q=blade(inv(R),inv(T),(29,28,26.5,24)[k]*rg.uniform(.95,1.06),3.5,700+k*20+i,.95+.05*k,0.,bone='armL',cen=inv(c)); q.row=k; g=(.76,.68,.57,.44)[k]; q.wfun=(lambda g:lambda P:{'chest':1-g+0*P[:,2],'armL':g+0*P[:,2]})(g); q.name='feather'; L.append(q)
    add(*L); u,v=grid(420,80,-1,1,-1,1); t=1.57+u*.62; vc=.17+.20*np.abs(u)**2.2; P=np.stack([cow(t,vc+v*.052,0.)[0]],0)[0]; P=P+nrm(P-c)*(16-2*np.abs(u)-15*sst(.62,.38,np.abs(u)))[...,None]*KS; add(p:=lea(sheet(P,3*KS,rim((1-np.abs(v))*8,2.2)*.8*KS,c=c,bone='chest',name='padstrap'),70,1.,hexc('#4e443b'))); p.wfun=(PW:=lambda P:{'chest':.7+0*P[:,2],'armL':.3+0*P[:,2]}); Q_=np.array([cow(A(1.57+x*.56),A(.41),0.)[0][0] for x in(-1,1)]); Q_=Q_+nrm(Q_-c)*17.5*KS; q=studs(Q_,nrm(Q_-c),3.2,'chest',71,iron); q.name='padstud'; q.wfun=PW; add(q)
# ---------------------------------------------------------------- arms (left; built at the sheet's place)
AC=[(-17,60,206),(-18,92,238),(-18,131,275),(-16,146,312),(-8,163,346),(4,181,380),(13,197,412)]
SHs,ELs,WRs=foot.SH.copy(),P3(-17,147,314),P3(13,198,414)
def arm():
    C=[P3(*c) for c in AC[:5]]; q=tube(C,lambda t:np.interp(t,[0,.1,.3,.55,.8,1],[22,29,33,30,26.5,22])*KS,760,260,up=(1,0,0),bone='armL',name='sleeve',disp=lambda t,a:crump(a,190+t*190,30,1.15,6.5,.5)*sst(.02,.2,t)*KS); lea(q,80,1.,BRN*1.05); q.wfun=WA; both(q)
    B='foreL'; ax=nrm(WRs-ELs); f=nrm(A(1,0,0)-ax*ax[0]); sd=np.cross(ax,f); sd=sd if sd[1]>0 else -sd; L=np.linalg.norm(WRs-ELs)/KS; q3=lambda a,s,r:ELs+ax*(s*KS)[...,None]+(f*(np.cos(a)*r*1.10)[...,None]+sd*(np.sin(a)*r)[...,None])*KS; rd=lambda s:crv(s,[-6,8,45,80,L,L+8],[27,26.5,24.5,20.5,17.,17.]); c=lerp(ELs,WRs,.5)
    a,s=grid(460,520,-np.pi,np.pi,4,L+1,wrap=True); P=q3(a,s,rd(s)); p=sheet(P,3.6*KS,(.7*np.sin(s*.3+np.sin(a*2))*sst(70,95,s)+rim(np.minimum(s-4,L+1-s),3.)*.7)*KS,wu=True,c=c,bone=B,name='vambrace'); both(lea(p,82,1.15))
    for i,(s0,h) in enumerate(((13,6.5),(47,6.),(74,6.),(L-3,6.5))):
        a,v=grid(420,60,-np.pi,np.pi,-1,1,wrap=True); p=sheet(q3(a,s0+v*h,rd(s0+v*h)+3.2),2.8*KS,rim((1-np.abs(v))*h,1.9)*.8*KS,wu=True,c=lerp(ELs,WRs,s0/L),bone=B,name='strap'); both(lea(p,84+i,1.35)); Q_=q3(A(.35,.9),A(s0,s0)*1.,rd(A(s0,s0)*1.)+5.4); both(studs(Q_,nrm(Q_-(ELs+ax*s0*KS)),1.7,B,88+i,iron))
WA=lambda P:(lambda t:{'armL':1-t,'foreL':t})(sst(-.045,.055,(P-ELs)@nrm(WRs-SHs)))
# ---------------------------------------------------------------- legs
LY=[430,470,500,560,600,640,670,690]; LC=[-50,-55,-59,-56,-61,-66,-71,-74]; LW=[37,37,36.5,37,34.5,31,31,30]; LF0=[8,8,9,6,3,-3,-9,-12]; LD=[50,52,52,47,44,39,37,35]
KNs,ANs,HIs=P3(-3,66,642),P3(-15,91,848),P3(8,55,460)
WL=lambda P:(lambda k,h:{'hips':(1-k)*h,'thighL':(1-k)*(1-h),'shinL':k})(cl(610,672,YS(P)),cl(505,430,YS(P)))
def boo(p,seed,k=1.): foot.boot(p,seed,1.); return p
STRAPY=((710,1.),(757,.9))
def seat():
    """closes the trousers between the legs; only seen when he falls"""
    t,v=grid(300,220,-np.pi,np.pi,wrap=True); a=v*np.pi/2; y=408+(98)*np.sin(a); r=np.cos(a)**.42; p=sheet(sec(t,70*r+.5,50*r+.5,54*r+.5,y,2.1),3*KS,crump(t,y,97,1.,3.,.6)*r*KS,wu=True,c=P3(0,0,440),bone='hips',name='seat'); lea(p,99,.95,hexc('#43362b')); add(p)
def leg():
    t,v=grid(700,900,-np.pi,np.pi,wrap=True); y=lerp(432,694,v); kn=sst(585,640,y); w=(y-600)*.155+1.2*np.sin(t+.8)+.7*np.sin(t*2+y*.03); rd_=(1-np.abs(np.sin(w)))**1.4; n=noise(np.stack([np.cos(t)*1.2,np.sin(t)*1.2,y*.02],-1).reshape(-1,3),1.,91).reshape(t.shape); fo=crump(t,y,91,1.,3.+6.*kn,.6); P=sec(t,crv(y,LY,LW)+fo,crv(y,LY,LD)+fo,crv(y,LY,LD)+fo,y,2.05,crv(y,LY,LF0),-crv(y,LY,LC)); se=np.abs(np.sin((t-np.pi/2)/2)); p=sheet(P,3.4*KS,(-1.*g_(se*45,1.)+.5*g_(se*45-2.6,.8))*KS,wu=True,c=P3(0,62,560),bone='thighL',name='trouser'); lea(p,90,.95,hexc('#43362b')); p.wfun=WL; both(p)
    Y=[676,700,720,760,800,830,850,868]; cx=[-11,-13,-15,-17,-17,-15,-13,-10]; cd=[74,75,76,82,86,90,91,92]; hx=[38.5,38.5,37.5,32,28,28,29,31]; hd=[33.5,33.5,32.5,27.5,25,23.5,23,23]; t,v=grid(760,900,-np.pi,np.pi,wrap=True); y=lerp(676+3*np.cos(t),866,v); wr=crump(t,y,95,1.3,1.6+5.*sst(770,815,y)*sst(868,846,y),.5); se=np.abs(np.sin((t-np.pi/2)/2)); S_=lambda t,y,o:sec(t,crv(y,Y,hd)+o,crv(y,Y,hx)+o,crv(y,Y,hx)+o,y,2.05,crv(y,Y,cx),crv(y,Y,cd)); P=S_(t,y,wr); lu,lv=bdist(P,True); p=sheet(P,4*KS,(rim(lv/KS,3.)*.8-1.1*g_(se*42,1.)+.6*g_(se*42-2.8,.8))*KS,wu=True,c=P3(-15,80,770),bone='shinL',name='boot'); both(boo(p,92))
    for i,(y0,a1) in enumerate(STRAPY):
        t,v=grid(520,60,-np.pi,np.pi,-1,1,wrap=True); p=sheet(S_(t,y0+v*7+1.5*np.cos(t),3.4),3*KS,rim((1-np.abs(v))*7,2.)*.8*KS,wu=True,c=P3(-15,80,y0),bone='shinL',name='strap'); both(lea(p,94+i,1.3)); u,v=grid(220,50,-1,1,-1,1); t=1.0+u*.62; both(lea(sheet(S_(t,y0+v*6.4*np.sqrt(np.clip(1-np.clip((-u-.8)/.2,0,1)**2,0.02,1)),6.2),2.6*KS,rim((1-np.abs(v))*6.4,1.8)*.7*KS,c=P3(-15,80,y0),bone='shinL',name='strap'),96+i,1.45)); c=S_(A(1.45),A(y0*1.),A(9.))[0]; n=nrm((c-P3(-15,80,y0))*[1,1,0]); both(*buckle(c,np.cross(A(0,0,1),n),A(0,0,1),n,17,18,1.7,'shinL',98+i)); Q_=S_(A(.62,.95),A(y0,y0)*1.,8.4); both(studs(Q_,nrm((Q_-P3(-15,80,y0))*[1,1,0]),1.7,'shinL',100+i,iron))
    B='footL'; o=P3(-12,92,908); an=np.radians(FAN); fx=A(np.cos(an),np.sin(an),0); sx=A(-np.sin(an),np.cos(an),0); W=lambda l,s,h:o+(fx*np.asarray(l)[...,None]+sx*np.asarray(s)[...,None]+A(0,0,1)*np.asarray(h)[...,None])*KS
    LX=[-38,-33,-18,5,28,52,78,95,104,107]; HW=[.4,16,23,24,25,29,30,24,13,3]; HT=[30,52,62,64,54,40,34,29,20,11]; SS=[0,0,0,1,2,3,3,2,2,1]
    def surf(l,a,k=0.): w=crv(l,LX,HW)+k; h=crv(l,LX,HT)+k; return W(l,crv(l,LX,SS)+w*np.sign(np.cos(a))*np.abs(np.cos(a))**.8,10+(h-10)*np.sin(a)**.85)
    q,a=grid(620,360,0,1,0,np.pi); l=lerp(-38,107,q); cr=1.7*(1-np.abs(np.sin((l-30)*.13+.5*np.cos(a))))**1.5*sst(8,24,l)*sst(68,48,l); cap=1.6*sst(70,73,l+7*np.cos(a)**2)-.8*g_(l+7*np.cos(a)**2-69,1.2); hl=1.4*sst(-9,-12,l-8*np.sin(a)); p=sheet(surf(l,a),3*KS,(cr+cap+hl)*KS,c=W(20,0,5),bone=B,name='boot'); both(boo(p,110))
    u,v=grid(420,120,0,1,-1,1); l=lerp(-39,109,u); ll=np.clip(l,-37,106); w=crv(ll,LX,HW)+3.6; hh=0*u+9.5; P=W(l,crv(ll,LX,SS)+v*w,hh); p=sheet(P,5*KS,rim((1-np.abs(v))*w,2.5)*.5*KS,c=W(20,0,60),bone=B,name='sole'); boo(p,112); p.col=p.col*.8; both(p)
    for a,b,h in ((-39,2,10),(24,107,6)):   # heel block and front sole
        u,v=grid(200,80,0,1,0,1); th=u*2*np.pi; 
        cc=(a+b)/2; hl_=(b-a)/2; l=cc+hl_*np.sign(np.cos(th))*np.abs(np.cos(th))**.6; ww=(crv(np.clip(l,-34,103),LX,HW)+2.6)*np.sign(np.sin(th))*np.abs(np.sin(th))**.6; P=W(l,crv(np.clip(l,-37,106),LX,SS)+ww,.5+v*(h if h<9 else 9)); p=Part(P.reshape(-1,3),grid_f(*u.shape,False,False),LEA,.8,bone=B,name='sole').orient(); boo(p,113); p.col=p.col*.6; both(p)
# ---------------------------------------------------------------- crossbow: s forward from the butt, r to the side, u up (sheet pixels)
SWA=foot.SWA; UPV=nrm(A(.55,.70,.45)-SWA*(A(.55,.70,.45)@SWA)); RTV=np.cross(SWA,UPV); LSIGN=1. if RTV[1]>0 else -1.; GRIP=(150.,-26.)   # muzzle points like the Footman's blade
def bow(at=None,ax=SWA,up=UPV):
    at=FI*[1,-1,1] if at is None else at; rt=np.cross(ax,up); out=[]; W=lambda s,r,u:at+(ax*(np.asarray(s,float)-GRIP[0])[...,None]+rt*np.asarray(r,float)[...,None]+up*(np.asarray(u,float)-GRIP[1])[...,None])*KB
    T3=lambda pts:np.array([W(*p) for p in pts]); B='itemR'; ad=lambda p:(setattr(p,'xb',1),out.append(p))[0]
    wood=lambda p,seed:(lambda g:(setattr(p,'col',WOOD*1.05*(1+.55*g+.25*fbm(p.v,14,4,seed))[:,None].clip(.3)),setattr(p,'rough',np.clip(.62+.1*g,.4,.9)),setattr(p,'mat','wood'),p)[-1])(noise(np.stack([(p.v-at)@ax*7,(p.v-at)@rt*190,(p.v-at)@up*190],-1),1.,seed)*.6+.4*noise(np.stack([(p.v-at)@ax*16,(p.v-at)@rt*420,(p.v-at)@up*420],-1),1.,seed+1))
    def loft(s0,s1,top,bot,hw,name,seed,e=5.,fn=None,n=520,m=200,dsp=None):
        q,a=grid(n,m,0,1,0,2*np.pi); s=lerp(s0,s1,q); tp,bt,w=top(s),bot(s),hw(s); cs,sn=np.cos(a),np.sin(a); r=(np.abs(cs)**e+np.abs(sn)**e)**(-1/e); cap=np.minimum(sst(0,1.6,s-s0),sst(0,1.6,s1-s))**.5*.94+.06; D=0 if dsp is None else dsp(s,a); P=W(s,r*cs*(w+D)*cap,(tp+bt)/2+r*sn*((tp-bt)/2+D)*cap); V=np.r_[P.reshape(-1,3),[W(s0,0,(top(A(s0))+bot(A(s0)))[0]/2),W(s1,0,(top(A(s1))+bot(A(s1)))[0]/2)]]; nu,nv=q.shape; j=np.arange(nv-1); o=nu*nv; f=np.r_[grid_f(nu,nv),np.stack([0*j+o,j+1,j,j],-1),np.stack([0*j+o+1,(nu-1)*nv+j,(nu-1)*nv+j+1,(nu-1)*nv+j+1],-1)]; p=Part(V,f,(.5,)*3,.6,bone=B,name=name).orient(); return ad(fn(p,seed))
    I=lambda xs,ys:lambda s:crv(np.clip(s,xs[0],xs[-1]),xs,ys)
    loft(2,182,I([0,40,95,140,182],[-7,-5,-4,-2,-1]),I([0,40,95,125,140,182],[-68,-59,-50,-40,-37,-37]),I([0,60,182],[17,16,17]),'stock',1,4.,wood,dsp=lambda s,a:.5*np.sin(s*.21+2*np.sin(a)))
    loft(180,349,I([180,260,349],[-1,-3,-7]),I([180,300,349],[-36,-39,-33]),I([180,215,280,349],[17,21,23.5,23]),'stock',2,4.,wood)
    S_=lambda p,seed:iron(p,seed); S2=lambda p,seed:st(p,seed,.95)
    loft(-1,15,I([-1,15],[-6,-5]),I([-1,15],[-70,-65]),I([-1,15],[19,18.5]),'plate',3,5.,S2,n=120); loft(178,206,I([178,206],[1.5,1.5]),I([178,206],[-26,-26]),I([178,206],[19.5,21.5]),'plate',4,6.,S2,n=140)
    loft(212,372,I([212,372],[2.5,0]),I([212,372],[-6,-8]),I([212,372],[13,14]),'stock',5,6.,wood); loft(208,374,I([208,374],[5.5,3.5]),I([208,374],[-2,-3]),I([208,374],[4.6,5.2]),'plate',6,6.,S2)
    loft(188,240,I([188,240],[9,7]),I([188,240],[-4,-4]),I([188,214,240],[11,14,12]),'plate',7,6.,S_,n=160); loft(136,226,I([136,200,226],[5,12,14]),I([136,200,226],[-1,5,6]),I([136,226],[5.4,5.4]),'plate',8,6.,S2,n=240)
    for q in (1,-1): loft(326,374,I([326,374],[4,2]),I([326,350,374],[-30,-33,-26]),lambda s,q=q:0*s+4.,'plate',9+q,6.,S_,n=140); out[-1].v=out[-1].v+rt*q*27*KB
    loft(341,373,I([341,373],[0,-3]),I([341,373],[-31,-27]),I([341,373],[25,24]),'plate',12,6.,S_,n=120)
    for q in (1,-1):   # steel bow arms
        C=T3([(352,q*18,-12),(353,q*45,-12),(347,q*85,-12),(331,q*125,-12),(309,q*157,-12),(290,q*181,-12)]); p=tube(C,lambda t:np.interp(t,[0,.3,.7,1],[11.5,10.5,8.2,5.4])*KB,460,48,flat=.52,up=ax,bone=B,name='prod'); p.arm_=q; ad(st(p,20+q,.92,1.2)); b=tube(T3([(296,q*175,-12),(284,q*188,-12)]),lambda t:(3.5+4.8*np.sin(np.pi*np.clip(t*.86+.10,0,1)))*KB,40,24,bone=B,name='prod'); b.arm_=q; ad(st(b,24+q,.9))
        for k in range(3): th=np.linspace(0,2*np.pi,20); c=(294-3*k,q*(176+2.6*k),-12); ad(rope(tube(np.array([W(c[0]+7*np.cos(x)*.5,c[1]+q*3*np.cos(x),c[2]+8.5*np.sin(x)) for x in th]),1.7*KB,60,10,bone=B,name='string'),30+k))
        L=np.linalg.norm(np.subtract((290,178,-12),(218,10,8))); p=tube(T3([(291,q*177,-11),(254,q*93,-1),(218,q*10,8.5)]),2.6*KB,520,28,bone=B,name='string',disp=lambda t,a:.6*KB*np.sin(3*a+t*L*.85)); ad(rope(p,34)); ad(rope(tube(T3([(218,-11,8.5),(216,0,9.5),(218,11,8.5)]),2.8*KB,40,14,bone=B,name='string'),36)) if q>0 else None
    ad(S_(tube(T3([(372,-30,-14),(384,-32,-14),(420,-43,-14),(427,-37,-14),(429,0,-14),(427,37,-14),(420,43,-14),(384,32,-14),(372,30,-14)]),3.7*KB,340,22,bone=B,name='prod'),40)); ad(S_(tube(T3([(190,0,-36),(182,0,-46),(168,0,-55),(135,0,-55),(112,0,-61),(100,0,-74)]),lambda t:np.interp(t,[0,1],[4.6,3.2])*KB,200,20,bone=B,name='prod'),41)); ad(S_(tube(T3([(158,0,-35),(153,0,-42),(156,0,-49)]),2.4*KB,50,14,bone=B,name='prod'),42))
    W2=lambda P:(lambda r:{'string':1-np.minimum(np.abs(r),1),'limbL':np.clip(r*LSIGN,0,1),'limbR':np.clip(-r*LSIGN,0,1)})(((P-at)@rt)/KB/177.)
    for p in out:
        if p.name=='string': p.wfun=W2
        if p.name=='prod' and getattr(p,'arm_',0): p.bone='limbL' if p.arm_*LSIGN>0 else 'limbR'
    b=[ad(wood(tube(T3([(216,0,10.5),(352,0,8.8)]),2.6*KB,160,18,bone='itemL',name='bolt'),50)),ad(st(tube(T3([(349,0,8.8),(356,0,8.8),(362,0,8.8),(382,0,8.6)]),lambda t:np.interp(t,[0,.25,.45,1],[3.2,3.4,6.6,.4])*KB,90,8,flat=.7,up=ax,bone='itemL',name='bolt'),51,1.2))]
    for q in (1,-1): u,v=grid(26,120); w=6.4*np.sin(np.pi*v)**.55; f_=sheet(W(222+v*42-u*5,q*(2.4+u*w),10.5+0*u),1.2*KB,.25*np.sin((v*60+u*8)*1.6)*KB,bone='itemL',name='bolt'); f_.col[:]=hexc('#a89c86'); f_.rough[:]=.9; f_.mat='pad'; ad(f_)
    pts=[];ns=[]
    for q in (1,-1):
        for s,u,r in ((8,-22,19),(8,-52,19),(192,-12,20.6),(332,-6,31),(368,-6,31),(332,-24,31),(277,-10,24)): pts.append(W(s,q*r,u)); ns.append(rt*q)
    for s,r in ((200,8),(200,-8),(232,7),(232,-7),(6,-10),(6,10)): pts.append(W(s,r,9 if s>100 else -5.)); ns.append(up)
    ad(studs(pts,ns,2.1,B,44,iron)); return out
def rope(p,seed): p.col=hexc('#8d7a5c')*(1+.4*noise(p.v,260,seed))[:,None]; p.rough[:]=.92; p.metal[:]=0; p.mat='pad'; return p
# ---------------------------------------------------------------- hands, neck, head
def skin(p,seed=0): p.col=SKIN*(1+.16*fbm(p.v,30,4,seed)+.10*noise(p.v,140,seed+1))[:,None]*A(1,.97,.95); p.rough=.55+.1*fbm(p.v,40,3,seed); p.metal[:]=0; p.mat='skin'; return p
def head():
    import kopf; add(*kopf.head(P3))
    t,v=grid(260,160,-np.pi,np.pi,wrap=True); y=lerp(104,172,v); p=sheet(sec(t,crv(v,[0,.5,1],[29,29,40]),crv(v,[0,.4,1],[22,21,34]),crv(v,[0,1],[34,42]),y,2.,0-crv(v,[0,1],[4,2])),4*KS,wu=True,c=P3(0,0,140),bone='chest',name='neck'); skin(p,5); p.wfun=lambda P:(lambda h:{'head':h,'chest':1-h})(sst(158,118,YS(P))); add(p)
def haut(p,c,a,w,back,k,seed):
    """living skin for a closed fist: knuckles, tendons, veins, joint creases, grime (same axes as footbase.fist)"""
    a=nrm(A(*a)); w=nrm(A(*w)-a*(A(*w)@a)); y=np.cross(a,w); y=y if y@A(*back)>0 else -y; q=(p.v-A(*c))/k; X=np.stack([q@a,q@w,q@y],-1); N_=np.nan_to_num(p.normals()); h=np.zeros(len(q)); red=h.copy(); dark=h.copy(); top=sst(.012,.022,X[:,2]); wob=.0016*noise(q,45,seed)
    Z=(.033,.011,-.011,-.032); SC=(1.,1.05,1.,.88)
    for z,sc in zip(Z,SC):
        t=np.clip((X[:,1]+.018)/.075,0,1); line=lerp(z,z*.45,t); h+=.0014*g_(X[:,0]-line-wob,.0020)*top*sst(-.018,-.004,X[:,1])*sst(.066,.040,X[:,1])   # tendon
        d0=np.linalg.norm(X-A(z,-.020,.034*sc),axis=1); d1=np.linalg.norm(X-A(z,-.044*sc,.012),axis=1); h+=.0013*g_(d0-.012,.006)+.0009*g_(d1-.012,.005); red+=g_(d0-.012,.007)+.8*g_(d1-.012,.006)
        cr=np.abs(np.sin((X[:,1]+X[:,2]*.6)*1500+2*noise(q,150,seed+3)))**.5; kn=g_(d0-.012,.005)+g_(d1-.012,.005); h-=.0005*(1-cr)*kn*2; dark+=.5*(1-cr)*kn
    for z in (.022,0.,-.022): dark+=.75*g_(X[:,0]-z,.0022)*sst(-.004,-.022,X[:,1])   # between the fingers
    for i,(z0,z1) in enumerate(((.024,.004),(-.002,.010),(-.022,-.004))):   # veins
        t=np.clip((X[:,1]+.008)/.07,0,1); line=lerp(z0,z1,t)+.0032*np.sin(t*7+i*2.1)+.0010*np.sin(t*17+i); v_=g_(X[:,0]-line,.0014)*top*sst(-.010,.006,X[:,1])*sst(.072,.050,X[:,1]); h+=.0013*v_; dark+=.30*v_; red-=.35*v_
    pore=noise(q,420,seed+5); h+=.00012*pore; p.v=p.v+N_*(h*k)[:,None]
    red=np.clip(red,0,1)[:,None]; g=sst(.0,.55,fbm(q,28,4,seed+7))*.42+.22*sst(.2,.6,noise(q,130,seed+8)); dark=np.clip(dark,0,.8)
    p.col=p.col*A(1.04,1.,.92)*(1+.13*fbm(q,55,3,seed+9)+.05*pore)[:,None]*(1-red*A(.05,.27,.27)); p.col=p.col*(1-.62*dark)[:,None]; p.col=lerp(p.col,p.col*A(.45,.41,.36),np.clip(g+.25*(X[:,2]<0),0,.7)[:,None]); p.rough=np.clip(.55+.18*g-.06*red[:,0],.4,.8); return p
def hands(): 
    for s,b in ((1,'handL'),(-1,'handR')):
        Q0=ek.Q; ek.Q=max(Q0,.9); F_=(FI*[1,s,1],SWA if s<0 else (.85,-.45,.1),(WR-FI)*[1,s,1],(0,s,0)); p=fist(*F_,b,130+s,.98); ek.Q=Q0; p=skin(p,130+s); p.col=p.col*A(1.32,1.22,1.12); haut(p,*F_,.98,130+s); add(p)
        m=A(1,s,1); w0,f0=WR*m,FI*m; ax=nrm(w0-EL*m); t,v=grid(160,120,-np.pi,np.pi,wrap=True); a0=w0-ax*.075; mid=w0+(f0-w0)*.25; C=lerp(0,1,v)[...,None]; X=(1-C)**2*a0+2*C*(1-C)*w0+C**2*mid; e1=nrm(np.cross(ax,A(0,0,1))+A(1e-6,0,0)); e2=np.cross(ax,e1); r=crv(v,[0,.5,1],[.027,.0265,.029]); q=sheet(X+(e1*np.cos(t)[...,None]*.86+e2*np.sin(t)[...,None])*r[...,None],.002,wu=True,c=w0,bone=b,name='wrist'); skin(q,140+s); q.wfun=(lambda s,w0,ax:lambda P:(lambda h:{'hand'+s:h,'fore'+s:1-h})(sst(-.03,.02,(P-w0)@ax)))(b[-1],w0,ax); add(q)
# ---------------------------------------------------------------- onto the Footman's joints
def seg(v,a,b,a2,b2,k=1.):
    """moves a bone from a-b to a2-b2, keeps thickness"""
    d=b-a; L=np.linalg.norm(d); d=d/L; e=b2-a2; L2=np.linalg.norm(e); e=e/L2; t=(v-a)@d; off=(v-a)-t[:,None]*d; ax=np.cross(d,e); s=np.linalg.norm(ax); c=d@e
    if s>1e-6: ax=ax/s; off=off*c+np.cross(ax,off)*s+ax*(off@ax)[:,None]*(1-c)
    return a2+np.outer(t*L2/L,e)+off*k
def under(p):
    """the sleeve stays under the shoulder cloth"""
    y=YS(p.v); v=np.clip((y-128)/112,0,1); f=p.v[:,0]/KS+3/.97; d=p.v[:,1]/KS; W=crv(v,VW,CW)-9; F=np.where(f>0,crv(v,VF,CF),crv(v,VF,CB))-9; r=(np.abs(f/F)**2.05+np.abs(d/W)**2.05)**(1/2.05); k=np.where(r>1,1/r,1.); k=lerp(1.,k,sst(252,238,y)); p.v=np.column_stack([(f*k-3/.97)*KS,d*k*KS,p.v[:,2]])
def fit(P):
    HI2,KN2,AN2=px(664,60,440),px(655,88,630),px(640,119,846)
    for p in P:
        b=p.bone; n=p.name
        if b[-1] not in 'LR' or b[:4]=='item' or getattr(p,'xb',0): continue
        s=1. if b[-1]=='L' else -1.; m=A(1,s,1); v=p.v*m
        if n=='sleeve': w=WA(v)['foreL'][:,None]; p.v=((1-w)*seg(v,SHs,ELs,SH,EL)+w*seg(v,ELs,WRs,EL,WR))*m; under(p)
        elif b[:4]=='fore': p.v=seg(v,ELs,WRs,EL,WR)*m
        elif n=='trouser' or b[:4]=='shin': w=sst(600,680,YS(v))[:,None]; a=v.copy(); h=sst(440,520,YS(v))[:,None]; sh=lambda A_,A2,B_,B2:v+(lambda q:(A2-A_)*(1-q)+(B2-B_)*q)(np.clip((A_[2]-v[:,2])/(A_[2]-B_[2]),0,1)[:,None]); up=sh(HIs,HIs+(HI2-HIs)*[1,1,0],KNs,KNs+(KN2-KNs)*[1,1,0]); lo=sh(KNs,KNs+(KN2-KNs)*[1,1,0],ANs,ANs+(AN2-ANs)*[1,1,0]); p.v=((1-w)*up+w*lo)*m
        elif b[:4]=='foot': p.v=(v+(AN2-ANs)*[1,1,0])*m
    return P
def make(q=1.,only=None,fitted=True,weapon=True):
    ek.Q=q; parts.clear(); F_=dict(jacket=jacket,belt=belt,pouch=pouch,quiver=quiver,sash=sash,cowl=cowl,hood=hood,feathers=feathers,arm=arm,seat=seat,leg=leg,head=head)
    for k,f in F_.items():
        if only is None or k in only: f()
    if only: return list(parts)
    P=list(parts)
    for p in P:   # head and hair stay under the hood
        if p.name in('face','hair') and p.bone=='head':
            f=(p.v[:,0]-P3(0,0,0)[...,0])/KS; d=p.v[:,1]/KS; y=YS(p.v); b=np.maximum(crv(np.clip(y,14,152),HYY,HBB)-7,1); w=np.maximum(crv(np.clip(y,14,152),HYY,HWW)-6,1); r=np.sqrt((np.minimum(f+6,0)/b)**2+(d/w)**2); k=np.where((f<8)&(y<140),np.minimum(1,1/np.maximum(r,1e-3)),1); k=1-(1-k)*sst(8,-4,f); p.v[:,0]=P3(0,0,0)[...,0]+np.where(f<-6,-6+(f+6)*k,f)*KS; p.v[:,1]=d*k*KS
    for p in P:   # thighs close towards the crotch
        if p.name=='trouser' and p.bone[:-1]=='thigh':
            d=1. if p.bone[-1]=='L' else -1.; y=YS(p.v); x=p.v[:,1]*d/KS; c_=np.interp(y,[440,600],[34,52]); p.v[:,1]-=d*KS*13*sst(0,24,c_-x)*sst(600,500,y)
    for p in P:   # the sheet's legs stand 2 px further out, the boots are narrower
        if p.bone[:-1] in('thigh','shin','foot'):
            d=1. if p.bone[-1]=='L' else -1.; y=YS(p.v); k=sst(470,640,y); cen=np.interp(y,[600,700,868,910],[-0,82,92,92])*KS*d; w=.05*sst(640,700,y); p.v[:,1]=p.v[:,1]+(2.2*KS*d)*k-(p.v[:,1]-cen)*w
    if fitted: fit(P); parts.clear(); hands(); P+=list(parts); P+=bow() if weapon else []
    return P
def voll(q=1.,weapon=True,blatt=False):
    """the whole way: build where the sheet shows it, paint from the sheet, move onto the joints, add bare hands and the crossbow"""
    import blau,os; NUR=os.environ.get("NUR"); P=make(q,NUR.split(",") if NUR else None,False,False); blau.project(P); blau.relief(P); (0 if blatt else fit(P)); parts.clear(); hands(); H=list(parts); f=[p for p in P if p.name=='face'][0]; l=np.median(f.col[f._w>.5],0)
    for p in H: p.col=p.col/np.median(p.col,0)*l*A(.92,.93,.92); p.team=p.team*0
    if blatt:
        weapon=False
        for p in H: m=A(1,1 if p.bone[-1]=='L' else -1,1); p.v=seg(p.v*m,EL,WR,ELs,WRs)*m
    B=bow() if weapon else []; blau.bogen(B) if B else 0; P=P+H+B; fertig(P)
    for p in P:
        if p.name=='sleeve': p.wfun=(lambda s:lambda q:(lambda t:{'arm'+s:1-t,'fore'+s:t})(sst(-.045,.055,(q*[1,1 if s=='L' else -1,1]-EL)@nrm(WR-SH))))(p.bone[-1])
    return P
FAN=14.
WARM=False   # knight: worn hems turn brown
def fertig(P):
    import gemalt; sk=[(p,p.rough+0,p.col.copy()) for p in P if p.mat in('skin','eye','hair')]
    for p in P:
        if p.name=='feather':
            l=np.maximum(p.col@A(.2126,.7152,.0722),1e-4); m=np.median(l); t=.125*(.9+.05*getattr(p,'row',0)); sh=np.clip(getattr(p,'shade',np.ones(len(l))),.2,1.9); p.col=hexc('#a0948a')/(hexc('#a0948a')@A(.2126,.7152,.0722))*A(1.05,1.,.93)*(t*np.exp(.28*np.clip(np.log(l/m),-1.2,1.))*sh)[:,None]; p.mat='steel'; p.metal=np.full(len(l),.8)
        if p.name in('prod','plate'): p.mat='steel'
    gemalt.finish(P)
    for p in P:
        if p.name=='feather': p.metal=np.full(len(p.v),.75); p.rough=np.clip(p.rough-.12,.36,.9)
        if p.name in('trouser','boot'): print(p.name,p.bone,'rough %.2f..%.2f metal %.2f brightest %.2f'%(p.rough.min(),p.rough.max(),p.metal.max(),p.col.max()))
    for p in P:   # small bare steel (studs, gloves, rings) keeps the calm grey-brown of the painted plates
        if p.name!='feather' and p.metal.max()>.4 and p.mat not in('skin','eye','hair'):
            l=np.maximum(p.col@A(.2126,.7152,.0722),1e-4); m=np.median(l[p.metal>.4]); g=hexc('#a0948a')
            if m>.13: k=(p.metal>.4)[:,None]; p.col=np.where(k,g/(g@A(.2126,.7152,.0722))*(.10*np.clip(l/m,.12,4.)**.6)[:,None],p.col)
    OIL=('boot','belt','strap','vambrace','pouch','quiver','padstrap','sattel','polster'); MATT=('jacket','sleeve','trouser','seat')
    for p in P:
        l=np.maximum(p.col@A(.2126,.7152,.0722),1e-4); m=np.median(l)
        if p.name in OIL and p.metal.max()<.3:   # oiled leather: warm, reddish, some shine, pale worn edges
            n=l/m; p.col=np.clip(p.col*(n**(.05 if p.name in('vambrace','quiver') else .16)*.92)[:,None]*A(1.16,.97,.80),0,1); p.rough=np.clip(.41+.10*np.clip(1-n,-.6,.6)+.05*noise(p.v,40,7),.33,.56)
        elif p.name in MATT:
            if WARM: q_=np.minimum(l,1.7*m); p.col=(p.col*.5+.5*A(1.25,.97,.78)*l[:,None])*(q_/l)[:,None]; l=q_
            p.col=np.clip(p.col*((l/m)**.22*.74)[:,None]*A(1.05,.99,.90),0,1); p.rough=np.clip(.81+.05*noise(p.v,60,8),.74,.88)
        elif p.name in('hood','cowl','sash','faden','tunic','decke','fahne'):   # dark weathered wool; the team colour covers it to 74 %, the rest stays dusty grey
            t=np.clip(p.team,0,1)[:,None]; u_=p.team>.6; g=np.median(l[u_]) if u_.sum()>50 else m; n=np.clip(l/g,.15,5); st_=getattr(p,'stick',None); dust=sst(.05,.5,fbm(p.v,9,4,91))*.55+.45*sst(.0,.5,noise(p.v,55,92))
            p.col=np.where((p.name in('tunic','decke') or p.name=='sash' and WARM)&(t<.8),l[:,None]*A(1.5,.95,.62),p.col); cl=(.050*n**1.05)[:,None]*(A(.90,1.,1.14)); cl=lerp(cl,A(.075,.064,.050),(.22*dust*sst(1.5,.5,n))[:,None]); fl=(sst(.42,.62,noise(p.v,190,95))*sst(-.1,.4,fbm(p.v,14,3,96)))[:,None]*(.38 if p.name in('sash','cowl') else .2); cl=lerp(cl,A(.17,.10,.052),fl); p.col=cl*t+p.col*.85*(1-t); p.team=p.team*.86*(1-fl[:,0]*.9)
            if st_ is not None and len(st_)==len(l): k=np.clip(st_,0,1)*.62*sst(-.5,.1,fbm(p.v,22,3,93)); p.col=lerp(p.col,hexc('#5b4a34')*.62,k[:,None]); p.team=p.team*(1-k)
            p.rough=np.clip(.86+.05*noise(p.v,50,94),.8,.95)
        elif p.name=='face': p.col=np.clip(p.col*1.06,0,1)
        elif p.name in('bolt','nock'): p.col=np.clip(p.col*1.5,0,1)
    for p,r,c in sk: p.rough=r; p.col=c
