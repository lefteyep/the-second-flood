"""Halberdier (HU_Halberdier): kettle hat, blue scarf, quilted jacket, cross straps, feather shoulders and hips, long split skirt, steel vambraces, gloves, halberd. Built in the pose of the sheet hal.png (same scale as the crossbowman)."""
import numpy as np, ek, foot, footbase as FB, arm, rit
from ek import *
from arm import *
import arm
from arm import YS,parts
from rit import ste,quill,inv
DY=3.5
def setz():
    arm.WARM=True; arm.under=lambda p:None
    for a,v in ((arm.JY,[128,135,150,180,205,240,270,300,318,345]),(arm.JW,[30,42,58,71,74,74,70,65,64,68]),(arm.JF,[21,25,33,49,60,67,68,67,68,70]),(arm.JB,[32,46,62,72,73,70,63,57,54,54])): a[:]=v
    arm.FAN=5.; arm.ELs=P3(-22,131,306); arm.WRs=P3(20,159,424); arm.AC[:]=[(-17,60,190),(-19,88,218),(-22,110,248),(-23,125,278),(-21,134,306),(-8,144,345),(10,157,396)]; arm.STRAPY=()
# ---------------------------------------------------------------- head
hY=[13,14.5,18,24,32,42,54,64,72,80]; hW=[0,9,18,26,32,36,37.5,38,38.5,39]; hF=[2,12,22,31,39,46,51,53,54,55]; hB=[2,10,20,28,35,41,44,45,45.5,46]
def crown(t,y,o=0.):
    t,y=np.broadcast_arrays(np.asarray(t,float),np.asarray(y,float)); c,s=np.cos(t),np.sin(t); w=crv(y,hY,hW)+o; f=np.where(c>0,crv(y,hY,hF),crv(y,hY,hB))+o; r=(np.abs(c/np.maximum(f,.5))**2+np.abs(s/np.maximum(w,.3))**2)**-.5; return r*c,r*s
def hat():
    c=P3(3,0,75); root=lambda t:np.interp(np.abs(t),[0,1.57,np.pi],[52,64,71]); edge=lambda t:np.interp(np.abs(t),[0,.8,1.57,2.4,np.pi],[60,69,82,88,90])
    t,v=grid(1100,460,-np.pi,np.pi,wrap=True); y=lerp(13.2,root(t)+1,v**.9); f,d=crown(t,y); ro=1.6*g_(np.abs(t)*40,1.6)+1.6*g_(np.abs(np.abs(t)-np.pi)*40,1.6); h=.5*fbm(np.stack([f,d,y],-1).reshape(-1,3)*KS,34,3,9).reshape(t.shape); p=sheet(P3(f+2,d,y),3.2*KS,(ro*sst(.03,.15,v)+h)*KS,wu=True,c=c,bone='head',name='helm'); add(ste(p,10))
    t,v=grid(1100,320,-np.pi,np.pi,wrap=True); f0,d0=crown(t,root(t),3.4); f1,d1=59.5+0*t,59.+0*t; R=(np.abs(np.cos(t)/np.where(np.cos(t)>0,68,57))**2+np.abs(np.sin(t)/59.5)**2)**-.5; f1,d1=R*np.cos(t),R*np.sin(t); s=v**1.0; f=lerp(f0,f1,s); d=lerp(d0,d1,s); y=lerp(root(t),edge(t),s**.92); P=P3(f+2,d,y); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/KS; h=.4*fbm(P.reshape(-1,3),34,3,11).reshape(t.shape)
    p=sheet(P,3.*KS,(1.7*sst(4.4,2.8,e)-.8*g_(e-5.4,.8)+2.2*sst(.17,.12,v)+h)*KS,wu=True,c=P3(2,0,30),bone='head',name='helm'); add(ste(p,12))
    a=np.linspace(-np.pi,np.pi,17)[:-1]; f,d=crown(a,root(a)-3.,2.4); Q_=P3(f+2,d,root(a)-3.); add(studs(Q_,nrm((Q_-c)*[1,1,.3]),1.7,'head',13,iron))
def head():
    import kopf; L=[p for p in kopf.head(P3) if p.name!='hair']
    t,v=grid(260,160,-np.pi,np.pi,wrap=True); y=lerp(100,172,v); p=sheet(sec(t,crv(v,[0,.5,1],[29,29,40]),crv(v,[0,.4,1],[22,21,34]),crv(v,[0,1],[34,42]),y,2.,0-crv(v,[0,1],[4,2])),4*KS,wu=True,c=P3(0,0,140),bone='chest',name='neck'); arm.skin(p,5); p.wfun=lambda P:(lambda h:{'head':h,'chest':1-h})(sst(158,118,YS(P))); L.append(p)
    for q in L[:-1]: q.v=q.v+A(0,0,DY*KS)
    F_=[p for p in L if p.name=='face'][0]; y=YS(F_.v); f=(F_.v[:,0]-P3(0,0,0)[...,0])/KS; d=F_.v[:,1]/KS   # skull stays inside the hat, neck inside the scarf
    X_=[10,30,50,66,92,112,122,130,150]; w=np.interp(y,X_,[3,28,34,35,36,37,33,30,27]); b=np.interp(y,X_,[3,30,39,41,42,38,33,30,28]); fr=np.interp(y,X_,[3,33,46,90,90,90,90,40,22]); r=np.hypot(f/np.where(f>0,fr,b),d/w); k=np.where(r>1,1/np.maximum(r,1e-6),1.); F_.v[:,0]=P3(0,0,0)[...,0]+f*k*KS; F_.v[:,1]=d*k*KS; F_.v[:,2]=np.minimum(F_.v[:,2],P3(0,0,17)[...,2])
    y=YS(F_.v); f=F_.v[:,0]/KS; n=np.nan_to_num(F_.normals()); dd=np.abs(F_.v[:,1])/KS; m=np.flatnonzero((y>99)&(y<132)&(f>-2)&(n[:,0]>-.2)&((dd>13)|(y>111)|((y>98)&(y<101.5)))&(y-100>-(dd-13)*.4)); r3=np.random.default_rng(8); B_=[]
    for i in r3.choice(m,min(900,len(m)),replace=len(m)<900):
        a=F_.v[i]; d=nrm(n[i]*.55+A(.1,0,-.8)+r3.normal(size=3)*.16); ln=r3.uniform(1.2,2.7)*KS; B_.append(tube(np.array([a-d*.6*KS,a+d*ln*.5,a+d*ln-n[i]*.4*KS]),lambda t:(.24*(1-t)**.5+.05)*KS,6,5,bone='head',name='hair')); B_[-1].col[:]=lerp(hexc('#40342c'),hexc('#8a7d70'),r3.random()**1.4)
    b_=merge(B_); b_.rough[:]=.6; b_.metal[:]=0; b_.mat='hair'; b_.bart=1; L.append(b_)
    add(*L); rg=np.random.default_rng(5); H=[]
    for i in range(300):   # wavy hair below the brim: sides and nape
        s=rg.choice([-1,1]); a=s*(np.pi-abs(rg.normal(0,.95))); a=a if abs(a)>1.4 else s*rg.uniform(1.4,2.3); side=abs(a)<1.7; y0=rg.uniform(77,92); y1=(rg.uniform(108,124) if side else rg.uniform(107,126)); ph=rg.uniform(0,6.28); am=rg.uniform(2.,4.6); lay=rg.uniform(-1,4.5); o=[]
        for k in np.linspace(0,1,9):
            y=lerp(y0,y1,k); w=np.interp(y,[60,90,115,131],[37,36,33,31]); b=np.interp(y,[60,90,112,131],[45,46,42,41]); f=np.interp(y,[60,131],[46,40]); c,sn=np.cos(a+.05*np.sin(ph+k*7)),np.sin(a+.05*np.sin(ph+k*7)); r=(abs(c/(f if c>0 else b))**2+abs(sn/w)**2)**-.5-3+(lay+3)*min(1,k*2.5)+am*np.sin(ph+k*7.5)*k+3.5*k**3; o.append(P3(r*c,r*sn,y))
        H.append(tube(o,lambda t:(3.*(1-t)**.6*(.55+.45*np.sin(np.pi*np.clip(t*1.2,0,1)))+.25)*KS,44,8,bone='head',name='hair')); g=rg.random(); H[-1].col[:]=lerp(hexc('#2a1f18'),hexc('#6a5d52'),.55*g**3)
    h=merge(H); h.col=h.col*(1+.35*noise(h.v*[1,1,.12],900,6))[:,None]; h.rough[:]=.58; h.metal[:]=0; h.mat='hair'; add(h)
WS_=lambda P:(lambda h:{'head':h,'chest':1-h})(.40*sst(150,118,YS(P)))
def scarf():
    t,v=grid(1000,620,-np.pi,np.pi,wrap=True); c=np.cos(t); top=np.where(c>0,117+18*c**2,117-3*c**2); bot=np.where(c>0,152+15*c**6,152-8*c**2); y=lerp(top,bot,v); W=crv(v,[0,.12,.45,.8,1],[36,40,46,50,51]); F=crv(v,[0,.12,.45,.8,1],[29,34,41,50,54]); B=crv(v,[0,.12,.45,.8,1],[38,44,53,59,60])
    x=(v*3.1+.75*np.sin(t+.6)+.22*np.sin(3*t)); fo=np.abs(np.sin(np.pi*x))**.75*6.-2.6; fi=.7*np.sin(2*np.pi*x*2.2+4*np.sin(t*2)+1); o=(fo+fi)*sst(0,.05,v)*sst(1.0,.93,v)+crump(t,y,61,1.3,1.8,1.); P=sec(t,W+o,F+o,B+o,y,2.05); p=sheet(P,3*KS,0*y,wu=True,c=P3(0,0,140),bone='chest',name='sash'); blue(p,61); p.wfun=WS_; p.kein=1; add(p)
    # knot and two tails
    g=arm.ek.G(P3(36,-20,184),P3(76,20,142),.0022); g.add(g.ell(P3(53,0,164),(11*KS,14*KS,12*KS))); q=g.mesh(bone='chest',name='sash'); n=np.nan_to_num(q.normals()); r=(q.v-P3(53,0,164))/KS; q.v=q.v+n*((1.8*np.sin(r[:,1]*.75+r[:,2]*.35)+.8*np.sin(r[:,1]*1.6-r[:,2]*.4))*KS)[:,None]; add(blue(q,63))
    for s,x0,yb,sd in ((1,4,226,3),(-1,-4,214,8)):
        u,v=grid(260,560,-1,1); y=lerp(163,yb+rag(u*22+sd*7,sd*1.,.8),v); d=x0+s*5*v+u*lerp(7,14.5,v**.7); b_=np.interp(y,[160,180,205,240],[54,60,66,70])+(2 if s>0 else 0); fo=(2.8*np.cos(u*6+sd)+1.1*np.sin(u*13+3*v))*sst(0,.3,v); P=P3(b_+fo-.02*d**2,d,y); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/KS; q=sheet(P,2.6*KS,rim(e,2.6)*.5*KS,c=P3(0,0,200),bone='chest',name='sash'); add(blue(q,64+sd)); i=np.linspace(0,P.shape[0]-1,34).astype(int); fransen(q,P[i,-1],nrm(P[i,-1]-P[i,-12]),9.,66+sd,lambda P:{'chest':1+0*P[:,2]},'chest')
# ---------------------------------------------------------------- jacket, straps, belt
def jacke():
    t,v=grid(1300,860,-np.pi,np.pi,wrap=True); y=lerp(130,352,v); s=t*78; wr=crump(t,y,4,.7,2.6); q=quilt(s,y,25.,33.); seam=g_(np.abs(t)*70,1.2)*(y>180); P=arm.jac(t,y,wr); p=sheet(P,4*KS,(2.1*q**.5-.8-1.8*seam)*KS,wu=True,c=P3(8,0,240),bone='chest',name='jacket'); lea(p,1,1.); p.col=p.col*(.72+.36*np.r_[(q**.5).ravel(),0*q.ravel()+.6])[:,None]; p.nut=np.r_[q.ravel(),0*q.ravel()+.6]; p.wfun=rit.WT; p.mat='leather'; add(p)
def on(d,y,back,o):
    """point of the jacket at width d and height y"""
    T=np.linspace(0,np.pi/2,240); d,y=np.broadcast_arrays(np.asarray(d,float),np.asarray(y,float)); sh=d.shape; out=[]
    for a,b in zip(d.ravel(),y.ravel()): D=arm.jac(T,0*T+b,0.)[...,1]/KS; tt=np.interp(abs(a),D,T)*np.sign(a or 1); out.append(np.pi-tt if back else tt)
    return arm.jac(np.array(out).reshape(sh),y,o)
def straps():
    for back in(0,1):
        yc,x0,y0,x1,y1=(236,60,146,-66,330) if not back else (226,63,146,-64,330)
        for i,s in enumerate((1,-1)):
            k=np.linspace(0,1,60); d=s*lerp(x0,x1,k); y=lerp(y0,y1,k); M=on(d,y,back,4.5+2.4*i*g_(k-.5,.10)); T=nrm(np.gradient(M,axis=0)); C=P3(0,0,240)*A(1,1,0)+M*A(0,0,1); N_=nrm((M-C)*[1,1,0]); S=nrm(np.cross(T,N_)); kk=np.linspace(0,59,520); I=lambda X:np.stack([np.interp(kk,np.arange(60),X[:,j]) for j in range(3)],-1); M,S,T,N_=I(M),nrm(I(S)),nrm(I(T)),nrm(I(N_)); v=np.linspace(-1,1,60); P=M[:,None]+S[:,None]*(v[None,:,None]*7.6*KS)-N_[:,None]*(1.2*v[None,:,None]**2*KS); e=(1-np.abs(v))*7.6+0*P[...,0]; ss=np.linspace(0,1,520)[:,None]*230; p=sheet(P,2.8*KS,(rim(e,2.2)*.75+.3*np.sin(ss*2.6)*g_(e-3.,.7))*KS,c=P3(0,0,240),bone='chest',name='strap'); lea(p,24+i+4*back,1.3); p.wfun=rit.WT; add(p)
            j=[60,150,360,450]; q=studs(M[j]+N_[j]*3.2*KS,N_[j],1.7,'chest',30+i,iron); q.wfun=rit.WT; add(q)
            if not back or s>0:
                j=440 if not back else 262; B_=buckle(M[j]+N_[j]*4.*KS,S[j],T[j],N_[j],15,13,1.7,'chest',36+i) if not back else (studs(M[j:j+1]+N_[j:j+1]*4*KS,N_[j:j+1],3.2,'chest',38,iron),)
                for b in B_: b.wfun=rit.WT; add(b)
def belt():
    y0=339.; t,v=grid(1100,110,-np.pi,np.pi,wrap=True); w=11.; P=arm.jac(t,y0+0*t,7.5); P[...,2]=P3(0,0,y0+(v-.5)*2*w)[...,2]; e=np.minimum(v,1-v)*2*w; p=sheet(P,4*KS,rim(e,2.4)*.8*KS,wu=True,c=P3(8,0,y0),bone='hips',name='belt'); add(lea(p,20,1.25)); [add(b) for b in buckle(arm.jac(A(.0),A(y0),12.)[0],A(0,1,0),A(0,0,1),A(1,0,0),29,29,2.7,'hips',21)]
    tt=A(-1.2,-.72,-.5,-.32,.32,.5,1.8,2.3,2.8,-1.8,-2.3,-2.8); Q_=arm.jac(tt,0*tt+y0,10.3); add(studs(Q_,nrm((Q_-P3(8,0,y0))*[1,1,0]),1.9,'hips',22,iron)); n=len(parts); arm.pouch()
    for p in parts[n:]: p.v=p.v+A(-3*KS,2*KS,9*KS)
# ---------------------------------------------------------------- skirt: quilted, blue panels, feathers on the hips
sY=[334,345,400,460,520,580,650,735]
def sk(t,y,o=0.): return sec(t,crv(y,sY,[65,67,82,95,104,111,117,121])+o,crv(y,sY,[68,70,74,78,81,84,87,90])+o,crv(y,sY,[52,54,62,70,78,85,91,97])+o,y,2.15)
WSK=rit.WSK
def skirt():
    t,v=grid(1100,1000,-np.pi,np.pi,wrap=True); y=lerp(338,682+2*np.sin(t*5),v); q=quilt(t*92,y,30.,40.); P=sk(t,y,-6+2.*np.sin(t*9+1)*v+crump(t,y,44,.8,2.4)); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/KS; k=e>8; p=sheet(P,4*KS,np.where(k,2.1*q**.5-.8,1.2)*KS,wu=True,c=P3(0,0,500),bone='hips',name='jacket'); lea(p,31,.95); p.col=p.col*(.70+.36*np.r_[(q**.5).ravel(),0*q.ravel()+.1])[:,None]; p.nut=np.r_[np.where(k,q,.7).ravel(),0*q.ravel()+.1]; p.wfun=WSK(None); add(p)
    for back in(0,1):
        for s in(1,-1):
            u,v=grid(620,1200); inn=lerp(734,712,u**.6)+0*v; bot=inn+rag(u*105+back*40+s*9,2.+s,1.25)-6*np.abs(np.sin(u*9+s))**6; y=lerp(337,bot,v); gap=.015+.19*sst(360,735,y) if not back else .012+.14*sst(420,735,y); t1=np.interp(y,[337,420,560,735],[.56,.68,.82,1.02] if not back else [.66,.77,.90,1.06]); t=lerp(gap,t1,u) if not back else np.pi-lerp(gap,t1,u); fo=(4.2*np.cos(u*12.5+1.0*np.sin(v*2.3)+back+s*.6)+1.6*np.sin(u*27+3*v+s))*sst(.01,.35,v)*lerp(.55,1.15,v); P=sk(s*t,y,7.5+fo*.9+2*back); lu,lv=bdist(P); e=np.minimum(lu,lu[-1:]-lu)/KS
            p=sheet(P,3*KS,(.8*sst(4.2,3.,e)-.6*g_(e-5.,.7)+.3*np.sin(lv/KS*2.6)*g_(e-3.6,.6))*KS,c=P3(0,0,480),bone='skirtB' if back else 'skirtF',name='sash'); blue(p,10+back*2+s,sst(bot-46,bot-6,y)); p.wfun=WSK('skirtB' if back else 'skirtF'); add(p); i=np.linspace(0,P.shape[0]-1,60).astype(int); fransen(p,P[i,-1],nrm(P[i,-1]-P[i,-14]),6.,75+s+3*back,p.wfun,p.bone)
    c=P3(-5,0,470); 
    for r in range(9):
        y0=346+r*21.5; n=8; a0,a1=np.interp(y0,[346,520],[.50,.80]),np.interp(y0,[346,520],[2.55,2.32])
        for i in range(n):
            t=lerp(a0,a1,(i+.5*(r%2))/(n-.5)); rg=np.random.default_rng(1300+r*20+i); t+=rg.uniform(-.02,.02); ln=rg.uniform(60,70); ed=sst(0,.22,(t-a0)/(a1-a0))*sst(1,.78,(t-a0)/(a1-a0)); o=-1+5*ed+rg.uniform(0,1.5); R=sk(t,y0+10,o-3.); T=sk(t+(t-1.5)*.04,min(y0+10+ln,598),o+2.5); tn=sk(t+.05,y0+40)-sk(t-.05,y0+40); nn=nrm(np.cross(tn,A(0,0,1))); nn=nn if nn[1]>0 else -nn; cc=(R+T)/2-nn*.2; q=quill(R,T,19.5*rg.uniform(.92,1.08),cc,1300+r*20+i,2.4,bone='hips'); q.row=r%4; q.wfun=WSK(None); q.name='feather'; m=q.mirror(); m.row=q.row; m.wfun=arm.mirw(q.wfun); m.name='feather'; add(q,m)
# ---------------------------------------------------------------- shoulders and arms
def sur(t,w,o=0.):
    X=[0,.2,.4,.6,.8,1.]; D=crv(w,X,[66,92,112,126,137,143]); Y=crv(w,X,[148,157,178,207,240,270]); R=crv(w,X,[44,51,55,54,48,38]); q=1-np.cos(t); return P3(-15+(R*.9+o)*np.sin(t),D+o*np.cos(t)*.9-26*q,Y-o*np.cos(t)*.4+34*q*(1-.45*w))
def pauldron():
    c=P3(-19,80,225)
    for k,(a,b,n,s_,o) in enumerate(((.60,1.,5,.95,1.),(.46,.86,6,1.06,2.8),(.32,.72,6,1.12,4.6),(.18,.57,7,1.14,6.4),(.05,.42,7,1.14,8.),(-.05,.26,6,1.10,9.4))):
        for i in range(n):
            t=lerp(-s_,s_,i/(n-1))+(.08 if k%2 else -.05); rg=np.random.default_rng(700+k*20+i); q=quill(sur(t,a,o-3),sur(t*1.06,b+rg.uniform(-.03,.03),o+2),22.5*rg.uniform(.94,1.08),c,700+k*20+i,3.,bone='armL'); q.row=k%4; g=(.52,.44,.36,.28,.20,.14)[k]; q.wfun=(lambda g:lambda P:{'chest':1-g+0*P[:,2],'armL':g+0*P[:,2]})(g); m=q.mirror(); m.row=q.row; m.wfun=arm.mirw(q.wfun); m.name='feather'; q.name='feather'; add(q,m)
def arms():
    C=[P3(*c) for c in arm.AC]; N_=[]; dsp=lambda t,a:(N_.append(np.where(t<.55,quilt(a*27,t*235,25.,33.),.7)) or 0)+(crump(a,190+t*200,30,1.1,4.5,.5)*sst(.02,.2,t)+(3.0*quilt(a*27,t*235,25.,33.)**.5-1.2)*sst(.62,.45,t))*KS; q=tube(C,lambda t:np.interp(t,[0,.1,.3,.55,.72,.85,1],[20,27,30,28.5,27,23,16])*KS,900,360,up=(1,0,0),bone='armL',name='sleeve',disp=dsp); lea(q,80,1.,BRN*.95); print('sleeve grid',[x.shape for x in N_],len(q.v)); q.nut=np.resize(N_[0].ravel(),len(q.v)); q.wfun=arm.WA; both(q)
    E,W_=arm.ELs,arm.WRs; B='foreL'; ax=nrm(W_-E); f=nrm(A(1,0,0)-ax*ax[0]); sd=np.cross(ax,f); sd=sd if sd[1]>0 else -sd; L=np.linalg.norm(W_-E)/KS; q3=lambda a,s,r:E+ax*(s*KS)[...,None]+(f*(np.cos(a)*r*1.12)[...,None]+sd*(np.sin(a)*r)[...,None])*KS; rd=lambda s:crv(s,[14,26,60,L-14,L,L+8],[27,27,25,19.5,19.5,22]); c=lerp(E,W_,.5)
    a,s=grid(620,520,-np.pi,np.pi,0,1,wrap=True); s=lerp(24+5*np.cos(a-1.2),L+3,s); P=q3(a,s,rd(s)); lu,lv=bdist(P,True); e=np.minimum(lv,lv[:,-1:]-lv)/KS; p=sheet(P,3.4*KS,(1.5*sst(5.,3.6,e)-.8*g_(e-6.,.8)+1.1*g_(s-(L-11),1.6)-.6*g_(s-(L-15),1.)+1.3*g_(np.sin((a-1.35)/2)*50,1.6)+.4*fbm(P.reshape(-1,3),36,3,82).reshape(a.shape))*KS,wu=True,c=c,bone=B,name='vambrace'); both(ste(p,82))
    Q_=q3(A(.45,.45,2.2,2.2,-1.2,-1.2),A(42.,L-7,42,L-7,42,L-7),A(29.,22.5,29,22.5,29,22.5)); both(studs(Q_,nrm(np.cross(ax,np.cross(Q_-E,ax))),2.,B,83,iron))
def legs():
    arm.leg(); Y=[676,700,720,760]; cx=[-11,-13,-15,-17]; cd=[74,75,76,82]; hx=[38.5,38.5,37.5,32]; hd=[33.5,33.5,32.5,27.5]
    t,v=grid(700,300,-np.pi,np.pi,wrap=True); y=lerp(690,747+2.5*np.sin(t*2+1),v); o=4.2+2.2*np.sin(np.pi*v)+crump(t,y,97,1.2,2.2,.5); P=sec(t,crv(y,Y,hd)+o,crv(y,Y,hx)+o,crv(y,Y,hx)+o,y,2.05,crv(y,Y,cx),crv(y,Y,cd)); lu,lv=bdist(P,True); e=np.minimum(lv,lv[:,-1:]-lv)/KS; se=np.abs(np.sin((t-np.pi/2)/2)); p=sheet(P,3.6*KS,(rim(e,2.8)*.8+.3*np.sin(t*220)*g_(e-4.2,.7)-1.*g_(se*42,1.))*KS,wu=True,c=P3(-15,80,720),bone='shinL',name='boot'); both(arm.boo(p,93))
SKINQ=dict(hat=hat,head=head,scarf=scarf,jacke=jacke,straps=straps,belt=belt,skirt=skirt,pauldron=pauldron,arms=arms,seat=arm.seat,legs=legs)
def make(q=1.,only=None):
    setz(); ek.Q=q; parts.clear()
    for k,f in SKINQ.items():
        if only is None or k in only: f()
    P=list(parts); parts.clear(); return P
def masks(raw,fg,bl,box):
    from scipy.ndimage import binary_closing,binary_dilation; sk=binary_closing(bl&fg,iterations=7)&fg; sk=np.where(np.arange(941)[:,None]<632,bl&fg,sk)&~box(0,2000,0,118)
    h=box(553,614,420,512)|box(70,128,420,515)|box(392,446,420,515)|box(800,856,428,512)|box(1132,1186,428,512); return {'blue':sk,'rest':fg&~bl&~h,'alles':fg}
def cfg():
    import blau; blau.CFG.clear(); blau.CFG.update(sheet='/root/w/hal.png',front=258.,side=617.9,back=998.,art='hal',rel={'sleeve':.6,'vambrace':.3,'helm':.4,'boot':.6,'trouser':.7,'sash':.7,'jacket':.8,'face':.6},masks=masks,klass=lambda p:'blue' if p.name=='sash' else 'rest',bl=(.02,.14),skip=('hair',),sym=('helm','feather','sleeve','vambrace','trouser','boot','sole','strap','belt','sash','jacket','rivets')); blau.BLUEP=('sash',); return blau
def hands():
    for s,b in((1,'handL'),(-1,'handR')):
        Q0=ek.Q; ek.Q=max(Q0,.6); p=FB.fist(FI*[1,s,1],SWA if s<0 else (.85,-.45,.1),(WR-FI)*[1,s,1],(0,s,0),b,130+s,1.05); ek.Q=Q0; p.col=lerp(p.col,hexc('#3a2a1f')*(p.col@A(.21,.72,.07)/np.median(p.col@A(.21,.72,.07)))[:,None],.8); p.name='glove'; add(p)
        m=A(1,s,1); w0,f0=WR*m,FI*m; ax=nrm(w0-EL*m); t,v=grid(160,120,-np.pi,np.pi,wrap=True); a0=w0-ax*.06; mid=w0+(f0-w0)*.25; C=lerp(0,1,v)[...,None]; X=(1-C)**2*a0+2*C*(1-C)*w0+C**2*mid; e1=nrm(np.cross(ax,A(0,0,1))+A(1e-6,0,0)); e2=np.cross(ax,e1); r=crv(v,[0,.5,1],[.030,.029,.031]); q=sheet(X+(e1*np.cos(t)[...,None]*.88+e2*np.sin(t)[...,None])*r[...,None],.002,.0012*np.sin(v*30+np.sin(t*2)),wu=True,c=w0,bone=b,name='glove'); lea(q,140+s,1.,hexc('#3a2a1f')); q.wfun=(lambda s,w0,ax:lambda P:(lambda h:{'hand'+s:h,'fore'+s:1-h})(sst(-.03,.02,(P-w0)@ax)))(b[-1],w0,ax); add(q)
AXE=[(95,558),(130,612),(175,672),(205,700),(262,712),(262,798),(232,797),(208,812),(192,835),(190,865),(197,888),(178,915),(165,965),(155,1010),(128,950),(100,860),(85,760),(80,680),(85,610)]
SPIT=[(284,68),(262,150),(240,235),(222,350),(214,470),(211,580),(240,605),(255,640),(258,700),(314,700),(316,640),(336,617),(330,500),(318,370),(305,230),(293,130)]
HOOK=[(310,712),(350,705),(385,685),(425,670),(452,685),(467,720),(467,760),(455,830),(445,790),(432,750),(410,732),(385,735),(370,755),(366,783),(345,768),(310,785)]
LS=.0025; EDGE=A(-.447,.705,-.550)
def halberd():
    """axe, spike and hook as sharpened plates from the outline of the sheet, socket with rings, wooden shaft, butt cap; all in itemR"""
    from PIL import Image,ImageDraw; from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates,binary_erosion; from skimage.measure import marching_cubes; import gemalt
    im=gemalt.lin(np.asarray(Image.open('/root/w/halberd.jpg').convert('RGB')).astype(np.float32)/255); o=FI*[1,-1,1]; a=nrm(SWA); e=nrm(EDGE-a*(EDGE@a)); n=np.cross(a,e); X=lambda x,y,h:o+a*((1.35-(np.asarray(y)-18)*LS))[...,None]+e*((1351.75-np.asarray(x))*LS)[...,None]+n*(np.asarray(h)*LS)[...,None]; out=[]; full=np.zeros(im.shape[:2],bool); sc=3
    def paint(p,x,y,mk,k=1.): d,ix=distance_transform_edt(~binary_erosion(mk,iterations=1),return_indices=True); q=im[ix[0],ix[1]]; p.col=np.stack([map_coordinates(q[...,i],[y,x],order=1,mode='nearest') for i in range(3)],-1)*k; return p
    for poly,Tm,sl in((SPIT,6.2,.45),(AXE,1.9,.34),(HOOK,1.8,.45)):
        q=np.array(poly)/4.; x0,y0=q.min(0)-3; x1,y1=q.max(0)+3; W,H=int((x1-x0)*sc),int((y1-y0)*sc); I=Image.new('L',(W*4,H*4)); ImageDraw.Draw(I).polygon([tuple(v) for v in (q-[x0,y0])*sc*4],fill=255); m=np.asarray(I.resize((W,H),Image.BOX)).astype(float)/255; d=distance_transform_edt(m>.5)-distance_transform_edt(m<=.5); d=gaussian_filter(d,1.6)/sc; T=np.where(d>0,np.minimum(d*sl+.18,Tm),d); 
        if poly is SPIT: xx=np.arange(W)/sc+x0+1280; yy=(np.arange(H)/sc+y0)[:,None]; T=np.where(d>0,T-1.0*np.exp(-((np.abs(xx-1351.6)-2.6)/.8)**2)*(yy>50)*np.clip(d/4,0,1)+1.2*np.exp(-((xx-1351.6)/1.5)**2)*np.clip(d/4,0,1),T)
        nz=int(Tm*2*sc+12); hz=(np.arange(nz)-nz/2)/sc; V=np.abs(hz)[None,None]-T[...,None]; V=np.pad(V,1,constant_values=9.); v,f,_,_=marching_cubes(V.astype(np.float32),0.); v=v-1; yi=v[:,0]/sc+y0; xi=v[:,1]/sc+x0+1280; p=ek.Part(X(xi,yi,(v[:,2]-nz/2)/sc),f,(.5,)*3,bone='itemR',name='axt').orient(); p.smooth(1); mk=full.copy(); J=Image.new('L',(im.shape[1],im.shape[0])); ImageDraw.Draw(J).polygon([(u+1280,w) for u,w in q],fill=1); mk=np.asarray(J)>0; paint(p,xi,yi,mk); p.v=p.v+np.nan_to_num(p.normals())*(.0005*fbm(p.v,40,3,5))[:,None]; out.append(p)
    rod=lambda ys,rs,k,m,**kw:tube(np.stack([X(A(1351.75),A(y),A(0.))[0] for y in np.linspace(*ys,8)]),lambda t:np.interp(lerp(ys[0],ys[1],t),*rs)*LS,k,m,up=n,bone='itemR',**kw)
    bx=lambda y0,y1,w=6:(lambda b:(b.__setitem__((slice(y0,y1),slice(1352-w,1352+w)),True),b)[1])(full.copy())
    def uv(p): r=(p.v-o); return 1351.75-r@e/LS,18+(1.35-r@a)/LS
    s=rod((285,858),([285,858],[7.5,7.5]),900,28,name='schaft',disp=lambda t,b:(.30*np.sin(b*9+t*14)+.22*np.sin(b*17-t*30))*LS); paint(s,*uv(s),bx(292,850)); s.mat='wood'; s.rough[:]=.66; s.metal[:]=0
    rg=lambda y,h,H:(lambda q:np.exp(-((q-y)/h)**2)*H); R_=lambda q:7.9+rg(229,2.,2.4)(q)+rg(246,2.4,2.7)(q)+rg(286,2.6,1.4)(q); ys=np.linspace(173,290,400); k=rod((173,290),(ys,R_(ys)),420,40,name='huelse'); paint(k,*uv(k),bx(176,288)); b=rod((853,878),([853,855,856,874,878],[7.4,8.6,9.,8.8,6.5]),90,36,name='huelse'); paint(b,*uv(b),bx(858,874)); caps=[]
    for y,sg in((877.5,1),(173.5,-1)): u,t=grid(20,60,0,1,0,2*np.pi); P=X(1351.75+7.6*u*np.cos(t),y+0*u,7.6*u*np.sin(t)); c=sheet(P,.001,c=X(A(1351.75),A(500.),A(0.))[0],bone='itemR',name='huelse'); caps.append(paint(c,*uv(c),bx(858,874)))
    Q_=X(A(1351.75,1351.75,1351.75),A(211.,276.,862.),A(8.,8.,8.8)); r=studs(Q_,np.array([n]*3),1.6,'itemR',9,iron); out+=[k,b,r,*caps]
    for p in out:
        if p is not r: p.metal=np.full(len(p.v),.75); p.rough=np.full(len(p.v),.5); p.mat='steel'
    return [s]+out
def nach(P):
    """last colour step: patina on the steel, darker quilting lines, calmer leather"""
    for p in P:
        l=np.maximum(p.col@A(.2126,.7152,.0722),1e-4); m=np.median(l)
        pat=lambda:(1+.30*fbm(p.v,55,4,31)+.22*noise(p.v,260,32))*(1-.55*sst(.22,.5,fbm(p.v,38,4,33)))
        if p.name=='helm' or p.name=='vambrace' and np.median(p.metal)>.3: p.col=(pat()[:,None])*hexc('#a0948a')/(hexc('#a0948a')@A(.2126,.7152,.0722))*A(1.01,1.,.99)*((.15 if p.name=='helm' else .115)*np.clip(l/m,.2,3.)**.95)[:,None]; p.metal=np.full(len(l),.62); p.rough=np.clip(.46-.10*np.clip(l/m-1,-1,1),.36,.62)
        elif hasattr(p,'nut') and len(p.nut)==len(l): p.col=p.col*(.30+.86*np.clip(p.nut,0,1)**.45)[:,None]*A(1.05,.97,.89)
        elif p.name=='sash': p.col=p.col*1.3
        elif p.name=='feather': p.col=p.col*A(.98,.98,1.)*(np.clip(getattr(p,'shade',1.),.2,1.5)**.6*pat())[:,None]
        elif p.name in('boot','sole','belt','strap','pouch'): p.col=p.col*A(.84,.92,1.0)*.95
def voll(q=1.,weapon=True,blatt=False):
    import os; NUR=os.environ.get('NUR'); P=make(q,NUR.split(',') if NUR else None); b=cfg(); b.project(P); b.relief(P); parts.clear()
    if not blatt: fit(P)
    hands(); H=list(parts); parts.clear()
    if blatt:
        for p in H: m=A(1,1 if p.bone[-1]=='L' else -1,1); p.v=seg(p.v*m,EL,WR,arm.ELs,arm.WRs)*m
    B=halberd() if weapon and not blatt else []; P=P+H+B; arm.fertig(P)
    nach(P)
    for p in P:
        if p.name=='sleeve': p.wfun=(lambda s:lambda q:(lambda t:{'arm'+s:1-t,'fore'+s:t})(sst(-.045,.055,(q*[1,1 if s=='L' else -1,1]-EL)@nrm(WR-SH))))(p.bone[-1])
    return P
