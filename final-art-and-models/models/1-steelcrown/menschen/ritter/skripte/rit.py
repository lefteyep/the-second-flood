"""Knight of the Steelcrown (rider), measured from bilder/v3/menschen-ritter-modellblatt.png: front axis x=256, side axis x=621, back axis x=1002, ground y=908. The spurs of the sheet are left out: their rowels are rayed discs."""
import numpy as np, ek, foot, arm, footbase as FB
from ek import *
from arm import P3,KS,sec,YS,cl,crump,lea,buckle,add,both,parts,rim,cloth,studs,bdist,st,iron,g_,grid,BLUE,BLACK,merge,blue,rag,BRN,leather
Y0=[128,135,150,180,240,270,300,313,328,342]
def setz():
    arm.WARM=True
    arm.JY[:]=[128,135,150,180,205,240,270,290,313,328,342]; arm.JW[:]=[40,54,63,67,71,75,70,67,65,67,69]; arm.JF[:]=[30,38,47,62,73,78,78,77,74,74,76]; arm.JB[:]=[34,52,66,77,77,70,60,54,50,50,52]
    arm.ELs=P3(-14,149,288); arm.WRs=P3(24,193,392); arm.AC[:]=[(-15,62,190),(-17,98,214),(-18,128,248),(-15,146,280),(-8,158,310),(6,172,342),(20,188,378)]; arm.STRAPY=((718,1.),(776,.9))
    arm.LC[:]=[-50,-58,-64,-68,-72,-78,-79,-79]; arm.LW[:]=[36,37,36,36,34,31,31,30]
K=1.92/868
def ste(p,seed,t=1.): return st(p,seed,t)
# ---------------------------------------------------------------- helmet
hY=[12.5,14,16,19,25,32,40,52,62,74,84,100,107,118,130,136]; hW=[0,6,12,18,26,32,36,38.5,37,36.5,37,38,38,34,24,18]; hF=[3,14,21,28,36,43,48,54,60,67,67.5,60,58,56,54,53]; hB=[3,7,10,14,22,29,34,40,40,39.5,39.5,45,51,48,44,42]
def hel(t,y,o=0.,keel=2.5):
    t,y=np.broadcast_arrays(np.asarray(t,float),np.asarray(y,float)); c,s=np.cos(t),np.sin(t); w=crv(y,hY,hW)+o; f=np.where(c>0,crv(y,hY,hF),crv(y,hY,hB))+o; c0=2.; f=f-c0*np.sign(c); e=1.9; r=(np.abs(c/np.maximum(f,.5))**e+np.abs(s/np.maximum(w,.3))**e)**(-1/e); r=r+keel*np.exp(-np.abs(t)/.12); return P3(c0+r*c,r*s,y)
IT=lambda x,X,Y:np.interp(np.abs(x),X,Y)
def helmet():
    B='head'; c=P3(5,0,75); bot=lambda t:IT(t,[0,.5,1.0,1.5,2.2,np.pi],[96,96,97,101,104,107]); t,v=grid(1000,560,-np.pi,np.pi,wrap=True); y=lerp(12.7,bot(t),v**.95); a=np.abs(t); fl=5*sst(92,107,y)*sst(1.2,2.,a); P=hel(t,y,fl); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/KS; band_=2.6*sst(3.4,2.2,np.abs(P[...,1])/KS)*sst(58,48,y)*(1-.0*y)+1.3*sst(-1,1,y-IT(t,[0,1.4,1.7,np.pi],[300,300,53,54]))
    p=sheet(P,3.4*KS,(band_+(1.*sst(5,4,e)-.8*g_(e-6,.8))*(a>1.5))*KS,wu=True,c=c,bone=B,name='helm'); add(ste(p,10))
    # face plate with keel, point at the chin, one slit
    top=lambda t:IT(t,[0,.25,.6,1.0,1.35,1.62],[33,40,49,54,53,62]); low=lambda t:IT(t,[0,.35,.7,1.05,1.4,1.62],[135,129,121,114,107,102]); t,v=grid(1100,760,-1.62,1.62); y=lerp(top(t),low(t),v); P=hel(t,y,2.8,3.5); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/KS; d=np.abs(P[...,1])/KS
    yu=74.5-(d-2)*.27; h=8.5*sst(0,5,d)*sst(33.5,29,d); eye=sst(-.5,.5,y-yu+0)*sst(.5,-.5,y-yu-h)*(d>1.8)*(d<33); er=1.4*np.exp(-(np.maximum(np.abs(y-yu-h/2)-h/2,0)/2.2)**2)*(d<35)*(1-eye)
    p=sheet(P,3.6*KS,(1.1*sst(4.6,3.6,e)-.8*g_(e-5.6,.8)+er-7*eye)*KS,c=c,bone=B,name='helm'); ste(p,12); E=np.r_[eye.ravel(),0*eye.ravel()]; p.col=lerp(p.col,BLACK,E[:,None]); p.metal=p.metal*(1-E); p.rough=lerp(p.rough,1.,E); p.schwarz=E; add(p)
    q=[(s*x,yy) for s in (1,-1) for x,yy in ((1.50,59),(1.45,84),(1.38,101))]; Q_=np.array([hel(A(a_),A(float(b_)),4.8)[0] for a_,b_ in q]); add(studs(Q_,nrm((Q_-c)*[1,1,.2]),2.4,B,14,iron))
    g=arm.ek.G((-.13,-.11,1.60),(.16,.11,1.88),.004); g.add(g.ell(P3(8,0,75),(.10,.066,.10))); q=g.mesh(bone=B,name='inner'); q.col[:]=BLACK; q.rough[:]=.95; q.mat='black'; add(q)
inv=lambda q:(q[0]/K+668,q[1]/K,890-q[2]/K)
def quill(R,T,W,c,seed,bulge=3.,tone=1.,bone='chest'): q=arm.blade(inv(R),inv(T),W*1.06,bulge,seed,tone,0.,bone=bone,cen=inv(c),spitz=.6); q.name='feather'; return q
def gorget():
    def S(t,w,o): c_=np.cos(t); y=lerp(100,lerp(140,160,cl(0,1,c_))-4*cl(0,-1,c_),w); r=lerp(37,54,w**1.2); return P3(2+(r*1.02+o)*c_,(r*.93+o)*np.sin(t),y)
    for k,(a,b,n,W,o) in enumerate(((.50,1.,22,18,2.),(.24,.76,20,17,5.),(0,.50,18,16,8.))):
        for i in range(n): t=2*np.pi*(i+.5*(k%2))/n; rg=np.random.default_rng(900+40*k+i); t+=rg.uniform(-.03,.03); T=S(t*1.,b+rg.uniform(-.03,.03),o+2); c=P3(2,0,150); q=quill(S(t,a,o-2),T,W,c,900+40*k+i,2.); q.wfun=lambda P:(lambda h:{'head':h,'chest':1-h})(.45*sst(140,105,YS(P))); add(q)
    t,v=grid(300,120,-np.pi,np.pi,wrap=True); p=sheet(P3(2+lerp(34,54,v)*np.cos(t),lerp(33,50,v)*np.sin(t),lerp(96,150,v)),3*KS,wu=True,c=P3(0,0,140),bone='chest',name='inner'); cloth(p,hexc('#1a1614'),4,0.); p.mat='black'; p.wfun=lambda P:(lambda h:{'head':h,'chest':1-h})(.45*sst(140,105,YS(P))); add(p)
WT=lambda P:(lambda y:(lambda a,b:{'chest':1-a,'spine':a*(1-b),'hips':a*b})(cl(260,312,y),cl(300,332,y)))(YS(P))
def tunic():
    t,v=grid(1200,820,-np.pi,np.pi,wrap=True); y=lerp(128,334,v); fo=crump(t,y,21,.7,3.,.8)*sst(150,190,y)+1.6*np.sin(t*21+1.5*np.sin(t*5))*sst(285,318,y)+6*g_(y-303,12)*(1+.35*np.sin(t*9+1)); P=arm.jac(t,y,fo); p=sheet(P,3*KS,0*y,wu=True,c=P3(8,0,240),bone='chest',name='tunic'); blue(p,5); p.wfun=WT; add(p)
def belt():
    y0=329.; t,v=grid(1100,110,-np.pi,np.pi,wrap=True); w=12.; P=arm.jac(t,y0+0*t,7.); P[...,2]=P3(0,0,y0+(v-.5)*2*w)[...,2]; e=np.minimum(v,1-v)*2*w; p=sheet(P,4*KS,rim(e,2.4)*.8*KS,wu=True,c=P3(8,0,y0),bone='hips',name='belt'); add(lea(p,20,1.25)); [add(b) for b in buckle(arm.jac(A(.0),A(y0),12.)[0],A(0,1,0),A(0,0,1),A(1,0,0),30,30,2.7,'hips',21)]
    tt=A(-.72,-.5,-.32,.32,.5,.8,1.8,2.6,-1.8,-2.6); Q_=arm.jac(tt,0*tt+y0,9.8); add(studs(Q_,nrm((Q_-P3(8,0,y0))*[1,1,0]),2.,'hips',22,iron))
sY=[334,342,400,460,520,580,645]
def sk(t,y,o=0.): return sec(t,crv(y,sY,[66,70,81,93,105,113,120])+o,crv(y,sY,[74,77,81,85,91,95,98])+o,crv(y,sY,[50,54,63,72,77,82,87])+o,y,2.2)
WSK=lambda bone:lambda P:(lambda a,l:{'hips':1-a,bone:a*.3,'thighL':a*.7*l,'thighR':a*.7*(1-l)} if bone else {'hips':1-a,'thighL':a*l,'thighR':a*(1-l)})(cl(345,430,YS(P)),np.clip(.5+P[:,1]/.08,0,1))
def skirt():
    for back in (0,1):
        for s in (1,-1):
            u,v=grid(420,900); bot=(lerp(642,588,sst(0,.8,u)) if not back else lerp(645,612,u))+rag(u*110+back*40+s*9,2.+s); y=lerp(336,bot,v); t0=.03+.07*sst(400,560,y); t=lerp(t0,1.16,u) if not back else np.pi-lerp(t0*.8,1.24,u); fo=(4.6*np.cos(u*11+1.1*np.sin(v*2.3)+back+s*.6)+1.7*np.sin(u*24+3*v+s))*sst(.02,.4,v); P=sk(s*t,y,4+fo+(3 if back else 0)); lu,lv=bdist(P); e=np.minimum(lu,lu[-1:]-lu)/KS; p=sheet(P,3*KS,(.9*sst(4.6,3.2,e)-.6*g_(e-5.6,.7))*KS,c=P3(0,0,480),bone='skirtB' if back else 'skirtF',name='sash'); blue(p,10+back*2+s,sst(bot-34,bot-4,y)); p.wfun=WSK('skirtB' if back else 'skirtF'); add(p)
    t,v=grid(600,360,-np.pi,np.pi,wrap=True); y=lerp(336,578,v); P=sk(t,y,-7+1.5*np.sin(t*11)*v); lu,lv=bdist(P,True); a=np.round(0)  # mail: rows of small rings
    s_=t*95; r=y/3.6; x=s_/4.6+.5*(np.floor(r)%2); ring=np.hypot((x%1-.5)*4.6,(r%1-.5)*3.6); rl=np.exp(-((ring-1.6)/.62)**2); p=sheet(P,3*KS,(1.3*rl)*KS,wu=True,c=P3(0,0,480),bone='hips',name='mail'); ste(p,31,.55); p.col=p.col*(.30+1.1*np.r_[rl.ravel(),0*rl.ravel()])[:,None]; p.wfun=WSK(None); add(p)
    for s in (1,-1):
        for k,(ya,yb,o) in enumerate(((452,520,5.),(396,470,7.5),(338,414,10.))):
            t,v=grid(300,240,.86,2.02); y=lerp(ya,yb+3*np.cos((t-1.44)*5),v); P=sk(s*(t+.02*k),y,o+4.5*(1-((t-1.44)/.6)**2)+2*v); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/KS; p=sheet(P,3.4*KS,(1.*sst(4.6,3.6,e)-.8*g_(e-5.6,.8))*KS,c=P3(0,0,430),bone='hips',name='plate'); ste(p,40+k); p.wfun=WSK(None); add(p); Q_=np.array([sk(A(s*x),A(yy),o+6)[0] for x,yy in ((.98,ya+9.),(1.9,ya+9.),(.98,yb-9.),(1.9,yb-9.))]); q=studs(Q_,nrm((Q_-P3(0,0,430))*[1,1,0]),2.1,'hips',44+k,iron); q.wfun=WSK(None); add(q)
def sur(t,w,o=0.):
    D=crv(w,[0,.2,.4,.6,.8,1.],[76,108,133,146,153,161]); Y=crv(w,[0,.2,.4,.6,.8,1.],[136,149,178,208,238,266]); R=crv(w,[0,.2,.4,.6,.8,1.],[50,60,65,64,57,44]); q=1-np.cos(t); return P3(-17+(R+o)*np.sin(t),D+o*np.cos(t)*.9-30*q,Y-o*np.cos(t)*.4+40*q*(1-.45*w))
def pauldron():
    c=P3(-17,95,235)
    for k,(a,b,n,s_,o) in enumerate(((.54,.95,5,.98,2.),(.39,.79,6,1.08,4.),(.25,.62,6,1.12,6.),(.10,.45,6,1.12,8.),(-.02,.27,6,1.08,10.))):
        for i in range(n):
            t=lerp(-s_,s_,i/(n-1))+(.08 if k%2 else -.05); rg=np.random.default_rng(700+k*20+i); q=quill(sur(t,a,o-3),sur(t*1.06,b+rg.uniform(-.03,.03),o+2),30*rg.uniform(.94,1.08),c,700+k*20+i,4.,bone='armL'); q.row=k; g=(.52,.42,.32,.24,.16)[k]; q.wfun=(lambda g:lambda P:{'chest':1-g+0*P[:,2],'armL':g+0*P[:,2]})(g); m=q.mirror(); m.row=k; m.wfun=arm.mirw(q.wfun); m.name='feather'; add(q,m)
    t,v=grid(420,100,-1.25,1.25,-1,1); w=.02+v*.06; P=sur(t,w,14.5); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),np.minimum(lv,lv[:,-1:]-lv))/KS; p=sheet(P,3.4*KS,(1.*sst(4.,3.,e)-.7*g_(e-5,.8))*KS,c=c,bone='chest',name='plate'); both(ste(p,60)); Q_=np.array([sur(A(x),A(.02),17.5)[0] for x in(-1.1,1.1)]); both(studs(Q_,nrm(Q_-c),2.8,'chest',61,iron))
def arms():
    C=[P3(*c) for c in arm.AC[:6]]; q=tube(C,lambda t:np.interp(t,[0,.1,.35,.6,.8,1],[22,30,33,29,25,21])*KS,700,240,up=(1,0,0),bone='armL',name='sleeve',disp=lambda t,a:crump(a,190+t*170,30,1.15,6.5,.5)*sst(.02,.2,t)*KS); lea(q,80,1.,BRN*.9); q.wfun=arm.WA; both(q)
    EL_,WR_=arm.ELs,arm.WRs; B='foreL'; ax=nrm(WR_-EL_); f=nrm(A(1,0,0)-ax*ax[0]); sd=np.cross(ax,f); sd=sd if sd[1]>0 else -sd; L=np.linalg.norm(WR_-EL_)/KS; q3=lambda a,s,r:EL_+ax*(s*KS)[...,None]+(f*(np.cos(a)*r*1.10)[...,None]+sd*(np.sin(a)*r)[...,None])*KS; rd=lambda s:crv(s,[20,32,60,L-14,L,L+8],[30,31,29,21.5,21,23]); c=lerp(EL_,WR_,.5)
    a,s=grid(620,520,-np.pi,np.pi,0,1,wrap=True); s=lerp(28+7*np.cos(a-1.2),L+4,s); P=q3(a,s,rd(s)); lu,lv=bdist(P,True); e=np.minimum(lv,lv[:,-1:]-lv)/KS; r2=1.1*g_(s-(L-9),1.6)-.6*g_(s-(L-13),1.); p=sheet(P,3.4*KS,(1.3*sst(4.6,3.4,e)-.8*g_(e-5.6,.8)+r2+1.2*g_(np.sin((a-1.35)/2)*50,1.6))*KS,wu=True,c=c,bone=B,name='vambrace'); both(ste(p,82))
    Q_=q3(A(.5,.5,2.2,2.2),A(44.,L-14,44,L-14),A(33.,24.5,33,24.5)); both(studs(Q_,nrm(np.cross(ax,np.cross(Q_-EL_,ax))),2.1,B,83,iron))
    # elbow: round cop outside, small round plate in front
    for (dr,R,ha,sq,o) in ((nrm(A(-.35,1,.10)),31,1.12,1.,0),(nrm(A(1.,-.10,.15)),30,.66,1.,0)):
        x=nrm(np.cross(A(0,0,1),dr)); z=np.cross(dr,x); r,a=grid(150,300,.0,1.,0,2*np.pi); th=r*ha; P=EL_+A(0,0,1)*KS+((dr*np.cos(th)[...,None]*1.02+(x*np.cos(a)[...,None]+z*np.sin(a)[...,None])*np.sin(th)[...,None])*R)*KS; e=(1-r)*ha*R; p=sheet(P,3.4*KS,(1.2*sst(4.4,3.2,e)-.8*g_(e-5.4,.8))*KS,c=EL_,bone=B,name='plate'); p.wfun=lambda P:{'armL':.5+0*P[:,2],'foreL':.5+0*P[:,2]}; both(ste(p,86))
    for k,(s0,w,o) in enumerate(((L+4,9,3.),(L+16,8,4.5))):
        a,v=grid(420,70,-np.pi,np.pi,-1,1,wrap=True); p=sheet(q3(a,s0+v*w,rd(0*v+L)+o+2*v),3*KS,rim((1-np.abs(v))*w,2.4)*.8*KS,wu=True,c=WR_,bone='handL',name='plate'); both(ste(p,88+k))
def knees():
    Y=[590,600,625,650,668,690,720,760,800,820,868]; cx=[-3,-3,-2,-6,-9,-11,-15,-17,-17,-15,-10]; cd=[77,78,80,81,82,83,83,85,88,90,92]; hf=[46,52,59,54,47,44,42,37,33,33,36]; hd=[34,36,37,37,36.5,36.5,36,32,28,27,27]
    S=lambda t,y,o:sec(t,crv(y,Y,hd)+o,crv(y,Y,hf)+o,crv(y,Y,hf)+o,y,1.95,crv(y,Y,cx),crv(y,Y,cd)); kl=lambda t:2.4*np.exp(-np.abs(t)/.07)
    def pl(ytop,ybot,o,T,bone,seed,wf=None,n=420,m=360,b=0.):
        t,v=grid(n,m,-T,T); y=lerp(ytop(np.abs(t)),ybot(np.abs(t)),v); P=S(t,y,o+kl(t)+b*np.sin(np.pi*v)*np.cos(t*.9)); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/KS; p=sheet(P,3.4*KS,(1.2*sst(4.4,3.4,e)-.8*g_(e-5.4,.8))*KS,c=P3(-10,82,ytop(0)+20),bone=bone,name='plate'); ste(p,seed); 
        if wf: p.wfun=wf
        both(p); Q_=np.array([S(A(x*(T-.16)),A(yy),o+3.4)[0] for x in(1,-1) for yy in(ytop(T-.16)+7.,ybot(T-.16)-7.)]); q=studs(Q_,nrm((Q_-P3(-10,82,640))*[1,1,0]),2.,bone,seed+30,iron)
        if wf: q.wfun=wf
        both(q)
    W=arm.WL; I=lambda X,Y_:lambda a:np.interp(a,X,Y_)
    pl(I([0,1.5],[812,801]),I([0,1.5],[809,819]),7.,1.45,'shinL',97) if 0 else None
    pl(I([0,1.35],[690,672]),I([0,1.35],[803,806]),3.,1.5,'shinL',90); pl(I([0,1.35],[797,799]),I([0,1.35],[808,822]),6.,1.36,'shinL',91); pl(I([0,1.4],[684,655]),I([0,1.4],[722,690]),6.5,1.45,'shinL',92); pl(I([0,1.4],[640,628]),I([0,1.4],[694,668]),5.,1.45,'shinL',93,lambda P:{'thighL':.35+0*P[:,2],'shinL':.65+0*P[:,2]}); pl(I([0,1.45],[596,602]),I([0,.7,1.45],[660,652,636]),7.5,1.52,'shinL',94,lambda P:{'thighL':.5+0*P[:,2],'shinL':.5+0*P[:,2]},b=4.); pl(I([0,1.45],[580,590]),I([0,1.45],[606,614]),5.5,1.45,'thighL',95)
    t,v=grid(260,160,1.75,2*np.pi-1.75); y=lerp(650,684,v)-0*t; P=S(t,y,6.); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/KS; both(ste(sheet(P,3.4*KS,rim(e,3.6)*KS,c=P3(-10,82,665),bone='shinL',name='plate'),96))
def legs(): arm.leg()
SHSW=[]
def masks(raw,fg,bl,box):
    hand=box(552,612,398,496); return {'blue':fg&bl,'rest':fg&~bl&~hand,'alles':fg}
def cfg():
    import blau; blau.CFG.clear(); blau.CFG.update(sheet='/root/w/rt.png',front=256.,side=621.-3/.97,back=1002.,art='knight',rel={'sleeve':.15,'vambrace':.3,'plate':.6,'boot':.6,'trouser':.7,'tunic':.7},masks=masks,klass=lambda p:'blue' if p.name in('tunic','sash') else 'rest',sym=('helm','feather','sleeve','vambrace','trouser','boot','sole','strap','buckle','belt','tunic','sash','plate','mail','rivets')); blau.BLUEP=('tunic','sash'); return blau
def make(q=1.,only=None,fitted=True,weapon=True):
    setz(); ek.Q=q; parts.clear(); F_=dict(helmet=helmet,gorget=gorget,tunic=tunic,belt=belt,skirt=skirt,pauldron=pauldron,arms=arms,legs=legs,knees=knees)
    for k,f in F_.items():
        if only is None or k in only: f()
    P=list(parts); parts.clear(); return P
def voll(q=1.,weapon=True):
    P=make(q); blau=cfg(); blau.project(P); blau.relief(P); arm.fertig(P); return P
