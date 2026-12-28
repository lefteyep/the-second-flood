"""Rune Guard (HU_RuneGuard): closed helmet, feather mantle, ankle-long blue coat with feathers along the hips, leather vambraces, rune plate on the back, rune hammer. Built in the pose of the sheet wa.png."""
import numpy as np, ek, foot, footbase as FB, arm, rit, hal
from ek import *
from arm import *
import arm
from arm import YS,parts
from rit import ste,quill,hel,IT
def setz():
    hal.setz(); arm.FAN=9.
    arm.JY[:]=[128,135,150,180,205,240,270,290,313,345]; arm.JW[:]=[36,48,62,73,77,79,78,76,72,73]; arm.JF[:]=[26,33,42,52,58,62,66,69,72,73]; arm.JB[:]=[36,50,66,76,79,79,75,71,67,67]
    arm.ELs=P3(-16,146,306); arm.WRs=P3(26,190,408); arm.AC[:]=[(-15,62,190),(-17,95,214),(-18,122,244),(-17,140,276),(-14,150,310),(6,166,348),(20,184,392)]
    rit.hY[:]=[12,13.5,16,19,25,32,40,52,62,74,84,100,107,118,130,150]; rit.hW[:]=[0,6,12,17.5,24,29.5,33.5,35.5,35.5,35.5,36,37,37,34.5,29,19]; rit.hF[:]=[3,12,19,26,34,41,46,51,55,58,59,57,55,52,47,38]; rit.hB[:]=[3,8,12,16,24,31,36,42,44,45,45,46,49,48,44,42]
def helm():
    B='head'; c=P3(5,0,75); bot=lambda t:IT(t,[0,.5,1.0,1.5,2.2,np.pi],[96,96,99,106,112,114]); t,v=grid(1000,560,-np.pi,np.pi,wrap=True); y=lerp(12.2,bot(t),v**.95); a=np.abs(t); fl=5*sst(99,114,y)*sst(1.2,2.,a); P=hel(t,y,fl); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/KS; q_=P.reshape(-1,3); dent=.5*fbm(q_,30,3,7).reshape(t.shape)
    p=sheet(P,3.4*KS,(2.*sst(2.4,1.4,np.abs(P[...,1])/KS)*(a>2)+(1.*sst(5,4,e)-.8*g_(e-6,.8))*(a>1.5)+dent)*KS,wu=True,c=c,bone=B,name='helm'); add(ste(p,10))
    top=lambda t:IT(t,[0,.25,.6,1.0,1.35,1.62],[42,46,56,66,64,70]); low=lambda t:IT(t,[0,.35,.7,1.05,1.4,1.62],[147,139,128,118,109,103]); t,v=grid(1200,860,-1.62,1.62); y=lerp(top(t),low(t),v); P=hel(t,y,2.8,4.5); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/KS; d=np.abs(P[...,1])/KS
    yu=72.-(d-2)*.05; h=7.6*sst(0,5,d)*sst(33,29,d); eye=sst(-.5,.5,y-yu)*sst(.5,-.5,y-yu-h)*(d>1.2)*(d<33); mid=sst(1.9,1.2,d)*sst(70,76,y)*sst(146,142,y); hole=np.maximum(eye,mid); er=1.2*np.exp(-(np.maximum(np.abs(y-yu-h/2)-h/2,0)/2.)**2)*(d<35)*(1-eye)+1.2*g_(d-3.4,1.1)*(y>74)*(1-mid); dent=.4*fbm(P.reshape(-1,3),34,3,8).reshape(t.shape)
    p=sheet(P,3.6*KS,(1.1*sst(4.6,3.6,e)-.8*g_(e-5.6,.8)+er*.8-2.4*hole+dent)*KS,c=c,bone=B,name='helm'); ste(p,12); E=np.r_[hole.ravel(),0*hole.ravel()]; p.col=lerp(p.col,BLACK,E[:,None]); p.metal=p.metal*(1-E); p.rough=lerp(p.rough,1.,E); p.schwarz=E; add(p)
    q=[(s*1.45,yy) for s in(1,-1) for yy in(72,96)]; Q_=np.array([hel(A(a_),A(float(b_)),4.8)[0] for a_,b_ in q]); add(studs(Q_,nrm((Q_-c)*[1,1,.2]),2.6,B,14,iron))
    g=ek.G((-.11,-.09,1.60),(.14,.09,1.88),.004); g.add(g.ell(P3(6,0,75),(.085,.062,.10))); q=g.mesh(bone=B,name='inner'); q.col[:]=BLACK; q.rough[:]=.95; q.mat='black'; add(q)
    t,v=grid(700,200,-np.pi,np.pi,wrap=True); y=lerp(100,140+5*np.cos(t),v); r=lerp(33,42,v**1.6); P=P3(-3+(r*1.05)*np.cos(t),r*np.sin(t),y); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/KS; p=sheet(P,3.4*KS,(rim(e,2.6)*.9-.6*g_(np.sin((y-116)*.28)*4,1.))*KS,wu=True,c=P3(-3,0,120),bone='chest',name='strap'); lea(p,15,1.); p.wfun=hal.WS_; add(p)
def rock():
    t,v=grid(1300,900,-np.pi,np.pi,wrap=True); y=lerp(130,332,v); seam=np.abs(t)*66; fo=crump(t,y,21,.7,2.6,.8)*sst(150,190,y)+1.5*np.sin(t*23+1.5*np.sin(t*5))*sst(280,318,y)+5*g_(y-306,11)*(1+.35*np.sin(t*9+1)); P=arm.jac(t,y,fo); p=sheet(P,3*KS,(1.4*sst(5.5,4.,seam)-.9*g_(seam-1.,.8)-.6*g_(seam-6.6,.7)+.4*np.sin(y*2.4)*g_(seam-4.,.7))*KS,wu=True,c=P3(8,0,240),bone='chest',name='tunic'); blue(p,5); p.wfun=rit.WT; add(p)
VV=[0,.2,.4,.65,.87,1.,1.15]
def man(t,v,o=0.):
    a=np.abs(t); bot=np.interp(a,[0,.35,.8,1.57,2.4,2.9,np.pi],[178,205,236,272,238,215,205]); k=(crv(v,VV,[133,145,162,200,245,272,302])-133)/139; y=128+(bot-128)*k+5*np.cos(t)*(1-v); W=crv(v,VV,[38,70,102,134,152,159,163]); F=crv(v,VV,[34,45,54,62,66,67,67]); B=crv(v,VV,[42,55,63,69,71,72,72]); return sec(t,W+o,F+o,B+o,y,2.35)
def mantel():
    c0=P3(-6,0,230); R=[(.80,1.08,12),(.66,.96,13),(.52,.84,13),(.38,.71,12),(.24,.58,11),(.11,.44,10),(.03,.34,9)]
    for k,(a,b,n) in enumerate(R):
        t0=np.interp(a,[0,1],[.44,.42]); t1=np.pi-np.interp(a,[0,1],[.40,.34])
        for i in range(n):
            t=lerp(t0,t1,(i+.5*(k%2))/(n-.5)); rg=np.random.default_rng(2700+k*30+i); t+=rg.uniform(-.02,.02); o=2.+1.5*k; Rr=man(A(t),A(a),o-3)[0]; T=man(A(t+(t-1.57)*.05),A(b+.05*(a<.75)+rg.uniform(-.03,.03)),o+3)[0]; d=man(A(t+.05),A((a+b)/2))[0]-man(A(t-.05),A((a+b)/2))[0]; ax=nrm(T-Rr); nn=nrm(np.cross(d,ax)); mid=(Rr+T)/2; nn=nn if nn@(mid-c0+A(0,0,.25))>0 else -nn; L=np.linalg.norm(T-Rr)/KS; q=quill(Rr,T,lerp(19,24,a)*rg.uniform(.94,1.08),mid-nn*.25,2700+k*30+i,3.4,bone='chest'); q.name='feather'; q.row=k%4; dd=abs(mid[1])/KS; g=float(.46*sst(70,150,dd)); q.wfun=(lambda g:lambda P:{'chest':1-g+0*P[:,2],'armL':g+0*P[:,2]})(g); m=q.mirror(); m.row=q.row; m.wfun=arm.mirw(q.wfun); m.name='feather'; add(q,m)
    t,v=grid(900,120,-np.pi,np.pi,wrap=True); p=sheet(man(t,lerp(-.02,.16,v),13.),3*KS,.0*v,wu=True,c=P3(-3,0,170),bone='chest',name='tunic'); blue(p,17); p.v=p.v-A(0,0,0); add(p) if 0 else None
sY=[331,345,400,480,560,640,720,800]
def sk(t,y,o=0.): return sec(t,crv(y,sY,[69,71,85,99,111,121,130,137])+o,crv(y,sY,[70,71,75,79,83,86,89,91])+o,crv(y,sY,[66,67,76,87,96,104,111,117])+o,y,2.1)
WK=lambda bone:lambda P:(lambda a,l,s:{'hips':(1-a),bone:a*(1-s),'thighL':a*s*l,'thighR':a*s*(1-l)} if bone else {'hips':1-a,'skirtF':a*.5*f_(P),'skirtB':a*.5*(1-f_(P)),'thighL':a*.5*l,'thighR':a*.5*(1-l)})(cl(345,440,YS(P)),np.clip(.5+P[:,1]/.10,0,1),.45*cl(.02,.16,np.abs(P[:,1])))
f_=lambda P:np.clip(.5+P[:,0]/.12,0,1)
def mantelrock():
    t,v=grid(700,500,-np.pi,np.pi,wrap=True); y=lerp(336,770,v); p=sheet(sk(t,y,-9+2*np.sin(t*9)*v),3*KS,wu=True,c=P3(0,0,540),bone='hips',name='inner'); cloth(p,hexc('#15161c'),9,0.); p.mat='black'; p.wfun=WK(None); add(p)
    for back in(0,1):
        for s in(1,-1):
            u,v=grid(640,1300); bot=787+rag(u*105+back*40+s*9,2.+s,1.2)-5*np.abs(np.sin(u*9+s))**6; y=lerp(329,bot,v); gap=.012+.19*sst(365,790,y) if not back else -.02+0*y; t1=np.interp(y,[331,450,620,790],[.78,.92,1.02,1.08] if not back else [.84,.92,.98,1.02]); t=lerp(gap,t1,u) if not back else np.pi-lerp(gap,t1,u); fo=(4.6*np.cos(u*14+1.0*np.sin(v*2.3)+back+s*.6)+1.6*np.sin(u*29+3*v+s))*sst(.01,.35,v)*lerp(.5,1.3,v); P=sk(s*t,y,7.5+fo+(1.5 if s>0 else 0)*back); lu,lv=bdist(P); e=lu/KS
            p=sheet(P,3*KS,(.8*sst(4.2,3.,e)-.6*g_(e-5.,.7)+.3*np.sin(lv/KS*2.6)*g_(e-3.6,.6))*KS,c=P3(0,0,540),bone='skirtB' if back else 'skirtF',name='sash'); blue(p,10+back*2+s,sst(bot-50,bot-8,y)); p.wfun=WK('skirtB' if back else 'skirtF'); add(p); i=np.linspace(0,P.shape[0]-1,60).astype(int); fransen(p,P[i,-1],nrm(P[i,-1]-P[i,-14]),6.,75+s+3*back,p.wfun,p.bone)
    for r in range(17):
        y0=334+r*22.6; n=7; a0,a1=np.interp(y0,[340,620],[.66,.88]),np.interp(y0,[340,620],[2.42,2.24])
        for i in range(n):
            x=(i+.5*(r%2))/(n-.5); t=lerp(a0,a1,x); rg=np.random.default_rng(3300+r*20+i); t+=rg.uniform(-.02,.02); ln=rg.uniform(72,84); o=-1+6*sst(0,.2,x)*sst(1,.8,x)+rg.uniform(0,1.5); y1=min(y0+8+ln,786+rg.uniform(-6,6)); Rr=sk(t,y0+8,o-3.); T=sk(t+(t-1.5)*.03,y1,o+3.); tn=sk(t+.05,y0+40)-sk(t-.05,y0+40); nn=nrm(np.cross(tn,A(0,0,1))); nn=nn if nn[1]>0 else -nn; q=quill(Rr,T,23*rg.uniform(.92,1.08),(Rr+T)/2-nn*.2,3300+r*20+i,2.6,bone='hips'); q.row=r%4; q.wfun=WK(None); q.name='feather'; m=q.mirror(); m.row=q.row; m.wfun=arm.mirw(q.wfun); m.name='feather'; add(q,m)
def arme():
    C=[P3(*c) for c in arm.AC[:6]]; q=tube(C,lambda t:np.interp(t,[0,.1,.35,.6,.8,1],[21,27,30,29,27,21])*KS,800,300,up=(1,0,0),bone='armL',name='sleeve',disp=lambda t,a:crump(a,190+t*170,30,1.05,6.5,.5)*sst(.02,.2,t)*KS); blue(q,80); q.wfun=arm.WA; both(q)
    E,W_=arm.ELs,arm.WRs; B='foreL'; ax=nrm(W_-E); f=nrm(A(1,0,0)-ax*ax[0]); sd=np.cross(ax,f); sd=sd if sd[1]>0 else -sd; L=np.linalg.norm(W_-E)/KS; q3=lambda a,s,r:E+ax*(s*KS)[...,None]+(f*(np.cos(a)*r*1.10)[...,None]+sd*(np.sin(a)*r)[...,None])*KS; rd=lambda s:crv(s,[6,20,50,80,L,L+8],[31,30.5,27,21.5,19,20.5]); c=lerp(E,W_,.5)
    a,s=grid(620,560,-np.pi,np.pi,0,1,wrap=True); s=lerp(10+6*np.cos(a-1.4),L-1,s); P=q3(a,s,rd(s)); lu,lv=bdist(P,True); e=np.minimum(lv,lv[:,-1:]-lv)/KS; p=sheet(P,3.6*KS,(rim(e,3.)*.9-.7*g_(e-5.4,.8)+.9*np.sin(s*.34+np.sin(a*2)*1.2)*sst(72,95,s))*KS,wu=True,c=c,bone=B,name='vambrace'); both(lea(p,82,1.1))
    for i,(s0,h) in enumerate(((30,6.8),(68,6.4),(92,5.))):
        a,v=grid(460,60,-np.pi,np.pi,-1,1,wrap=True); p=sheet(q3(a,s0+v*h,rd(s0+v*h)+3.4),2.8*KS,rim((1-np.abs(v))*h,1.9)*.8*KS,wu=True,c=lerp(E,W_,s0/L),bone=B,name='strap'); both(lea(p,84+i,1.3))
        if i<2: a0=1.15; o=q3(A(a0),A(s0*1.),rd(A(s0*1.))+6.6)[0]; n=nrm(np.cross(ax,np.cross(o-(E+ax*s0*KS),ax))); x=np.cross(ax,n); both(*buckle(o,x,ax,n,18,17,1.9,B,88+i)); Q_=q3(A(a0-.65,a0-.95,a0+.8),A(s0,s0,s0)*1.,rd(A(s0,s0,s0)*1.)+5.6); both(studs(Q_,nrm(Q_-(E+ax*s0*KS)),1.6,B,90+i,iron))
def stein(p,seed): p.col=hexc('#8b8178')*(1+.30*fbm(p.v,30,4,seed)+.22*noise(p.v,190,seed+1)-.35*sst(.25,.55,noise(p.v,120,seed+2)))[:,None]; p.rough[:]=.72; p.metal[:]=.35; p.mat='stein'; return p
RUNES=((-1,1),(-.5,.5),(-1,1))
def box(half,ch,vox,M,bone,name,wob=.5):
    """chamfered block; half sizes and chamfer in metres; M maps local (x,y,z) to the world"""
    Q0=ek.Q; ek.Q=max(Q0,1.1); g=ek.G(-np.asarray(half)-.006,np.asarray(half)+.006,vox); X,Y,Z=np.abs(g.X),np.abs(g.Y),np.abs(g.Z); d=np.maximum(np.maximum(X-half[0],Y-half[1]),Z-half[2]); r=2**-.5; d=np.maximum(d,(X-half[0]+Y-half[1]+ch)*r); d=np.maximum(d,(X-half[0]+Z-half[2]+ch)*r); d=np.maximum(d,(Y-half[1]+Z-half[2]+ch)*r); g.add(d.astype(np.float32),0); p=g.mesh(bone=bone,name=name); ek.Q=Q0; p.loc=p.v.copy(); p.v=p.v+np.nan_to_num(p.normals())*(wob*.001*(fbm(p.v,45,3,3)-.6*sst(.3,.6,noise(p.v,110,4))))[:,None]; p.v=M(p.v); return p
def platte():
    H=(338-122)/2*KS; W=26.5*KS; D=8*KS; o=P3(-81,0,230); p=box((D,W,H),.006,.0022,lambda q:o+q*A(1,1,1),'chest','platte'); stein(p,40); q=p.loc; y=230-q[:,2]/KS; d=q[:,1]/KS; rune=0*y
    for yc,n in((167,3),(230,2),(294,3)):
        for x in(np.arange(n)-(n-1)/2)*7.2: rune=np.maximum(rune,sst(1.05,.6,np.abs(d-x))*sst(19.,17.5,np.abs(y-yc)))
    rune=rune*(q[:,0]<-.004); p.v=p.v+A(1,0,0)*(rune*.0022)[:,None]; p.rune=rune; e=np.minimum(W-np.abs(q[:,1]),H-np.abs(q[:,2]))/KS; p.v=p.v+A(1,0,0)*(.0012*g_(e-6.5,.9)*(q[:,0]<-.004))[:,None]; add(p)
    for s in(1,-1):
        for yy in(144,318): c=box((11*KS,6.5*KS,6*KS),.004,.0016,lambda q:P3(-74,s*30,yy)+q,'chest','klammer',.2); ste(c,50); add(c); Q_=(P3(-86,s*30.5,yy))[None]; add(studs(Q_,A(-1,0,0)[None],2.,'chest',51,iron))
LS=.905/422*1.05; EDGE=hal.EDGE
def hammer():
    from PIL import Image; from scipy.ndimage import map_coordinates; import gemalt
    im=gemalt.lin(np.asarray(Image.open('/root/w/hammer.png').convert('RGB')).astype(np.float32)/255); o=FI*[1,-1,1]; a=nrm(SWA); e=nrm(EDGE-a*(EDGE@a)); n=np.cross(a,e); B='itemR'; s0=-.20   # butt
    at=lambda s,x,h:o+a*np.asarray(s)[...,None]+e*np.asarray(x)[...,None]+n*np.asarray(h)[...,None]; sh=lambda y:(965-np.asarray(y,float))*.836*LS+s0   # sheet row (2000 px wide) -> way along the hammer
    out=[]; hs=(sh(460)-sh(598))/2; hc=(sh(460)+sh(598))/2; h=box((hs,50*.836*LS,34*.836*LS),.017,.0018,lambda q:at(hc+q[:,0],q[:,1],q[:,2]),B,'platte'); stein(h,60); q=h.loc; r=0*q[:,0]
    for x in(-1,0,1): r=np.maximum(r,sst(.0021,.0013,np.abs(q[:,1]-x*.0245*.9))*sst(.052 if x==0 else .046,.049 if x==0 else .043,np.abs(q[:,0])))
    r=r*(np.abs(q[:,2])>.034*.836*LS/.00225*.0225*0+.045*LS/.00225*0+34*.836*LS*.8); h.v=h.v-n*(np.sign(q[:,2])*r*.0022)[:,None]; h.rune=r; out.append(h)
    def rod(y0,y1,R,k,m,name,dsp=None): q=tube(np.stack([at(sh(y),0.,0.) for y in np.linspace(y0,y1,8)]),lambda t:np.interp(lerp(y0,y1,t),*R)*.836*LS,k,m,up=n,bone=B,name=name,disp=dsp); return q
    def paint(p,y0,y1,k=1.): r=p.v-o; y=np.clip(965-(r@a-s0)/(.836*LS),y0,y1); x=1678+np.clip((r@e)/(.836*LS),-20,20); X_,Y_=x*.836-1350,y*.836-375; p.col=np.stack([map_coordinates(im[...,i],[Y_,X_],order=1,mode='nearest') for i in range(3)],-1)*k; return p
    w=lambda t,b:(1.5*np.abs(np.sin(b*.5+t*np.pi*9))**.4+1.2*np.abs(np.sin(b*.5-t*np.pi*5.5+1))**.35-1.6)*LS*.836*1.4
    g=rod(626,922,([626,922],[25.5,25.5]),700,60,'griff',w); paint(g,632,914); g.mat='leather'; g.rough[:]=.6; g.metal[:]=0; out.append(g)
    for y0,y1,R in((596,632,([596,598,601,628,632],[25,28,29.5,29.5,27])),(916,966,([916,918,922,956,966],[27,29,30,30,23]))): k=rod(y0,y1,R,130,44,'huelse'); paint(k,y0+4,y1-6); out.append(k)
    u,t=grid(20,60,0,1,0,2*np.pi); c=sheet(at(0*u+s0,23*.836*LS*u*np.cos(t),23*.836*LS*u*np.sin(t)),.001,c=at(0.,0.,0.),bone=B,name='huelse'); out.append(paint(c,930,950))
    for p in out:
        if p.name=='huelse': p.metal=np.full(len(p.v),.75); p.rough=np.full(len(p.v),.5); p.mat='steel'
    return out
TEILE=dict(helm=helm,rock=rock,mantel=mantel,belt=rit.belt,skirt=mantelrock,arme=arme,platte=platte,seat=arm.seat,legs=arm.leg)
def make(q=1.,only=None):
    setz(); ek.Q=q; parts.clear()
    for k,f in TEILE.items():
        if only is None or k in only: f()
    P=list(parts); parts.clear(); return P
BL=('sash','tunic','sleeve')
def masks(raw,fg,bl,box):
    from scipy.ndimage import binary_closing; sk=binary_closing(bl&fg,iterations=7)&fg; sk=np.where(np.arange(941)[:,None]<690,bl&fg,sk); h=box(553,626,405,500)|box(35,96,405,500)|box(420,475,405,500)|box(805,860,405,500)|box(1185,1245,405,500); return {'blue':sk,'rest':fg&~bl&~h,'alles':fg}
def cfg():
    import blau; blau.CFG.clear(); blau.CFG.update(sheet='/root/w/wa.png',front=258.3,side=618.6,back=1024.2,art='wache',rel={'sleeve':.5,'vambrace':.3,'boot':.6,'trouser':.7,'sash':.7,'tunic':.7},masks=masks,klass=lambda p:'blue' if p.name in BL else 'rest',bl=(.02,.14),skip=('platte','klammer','inner'),sym=('helm','feather','sleeve','vambrace','trouser','boot','sole','strap','belt','sash','tunic','rivets','buckle')); blau.BLUEP=BL; return blau
def voll(q=1.,weapon=True,blatt=False):
    import os; NUR=os.environ.get('NUR'); P=make(q,NUR.split(',') if NUR else None); b=cfg(); b.project(P); b.relief(P); parts.clear()
    if not blatt: fit(P)
    hal.hands(); H=list(parts); parts.clear()
    if blatt:
        for p in H: m=A(1,1 if p.bone[-1]=='L' else -1,1); p.v=seg(p.v*m,EL,WR,arm.ELs,arm.WRs)*m
    for p in P:
        if p.name=='sleeve': p.name='tunic'; p.wfun=(lambda s:lambda q:(lambda t:{'arm'+s:1-t,'fore'+s:t})(sst(-.045,.055,(q*[1,1 if s=='L' else -1,1]-EL)@nrm(WR-SH))))(p.bone[-1]) if not blatt else p.wfun
    P=P+H+(hammer() if weapon and not blatt else []); arm.fertig(P); hal.nach(P)
    for p in P:
        if p.name=='feather': p.col=p.col*A(.88,.84,.82)
        if p.name=='helm': p.col=p.col*.74
        if hasattr(p,'rune'): p.col=lerp(p.col*.40*(1+.5*fbm(p.v,60,3,5)-.5*sst(.3,.6,noise(p.v,150,6)))[:,None],A(.34,.36,.37),p.rune[:,None]); p.metal=p.metal*(1-p.rune); p.rough=lerp(p.rough,.5,p.rune)
        if hasattr(p,'schwarz') and len(p.schwarz)==len(p.col): p.col=p.col*(1-.97*p.schwarz)[:,None]; p.metal=p.metal*(1-p.schwarz)
    return P
