"""Foot soldier "steel feathers", measured from bilder/v2/menschen-modellblatt-neu.jpg (front, side, back); shield and sword from menschen-modellblatt.jpg,
badge from stil/wappen/menschen-fluegel.png. Numbers are pixels of the common sheet picture ref_b2.png (890 = ground, 241/668/1080 = middle axes)."""
import numpy as np, ek, footbase as FB
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from ek import *
from footbase import px,K,XS0,grid,g_,steel,leather,cloth,studs,bdist,fine_curve,fist,ell,add,parts,IT,BLACK,LEA,WOOD,GREYC,trim as gtrim
FB.TY[:]=[125,138,150,165,180,200,230,260,290,320,345,365,385,410,430]; FB.TW[:]=[44,46,56,70,79,82,81,80,80,80,78,80,84,90,96]; FB.TF[:]=[40,44,52,58,64,71,76,77,77,76,75,76,78,82,84]; FB.TB[:]=[42,46,56,66,70,72,70,66,63,62,62,66,72,78,82]
torso=FB.torso
EL=px(640,150,305); WR=px(642,205,398); SH=px(645,108,195); FI=px(652,220,438); SWA=nrm(A(.62,-.20,-.76)); SPSI=np.radians(56)
STEEL2=.50; BLUE=GREYC*A(1.35,1.0,.62)*.62; CREAM=hexc('#b9ab90'); GAMB=hexc('#57524a'); BOOT=2.0; WF=None
def both(*p):
    for q in p: q.wf=getattr(q,'wf',None) or WF; add(q,q.mirror())
def merge(L):
    p=L[0]; o=np.cumsum([0]+[len(q.v) for q in L]); m=Part(np.concatenate([q.v for q in L]),np.concatenate([q.f+k for q,k in zip(L,o)]),A(.5,.5,.5),.5,0.,bone=p.bone,name=p.name)
    for k in ('col','rough','metal','team','glow'): setattr(m,k,np.concatenate([np.broadcast_to(getattr(q,k),(len(q.v),3) if k=='col' else (len(q.v),)) for q in L]).copy())
    m.mat=getattr(p,'mat','steel'); return m
def st(p,seed=0,tone=1.,dents=1.,worn=1.1,rough=.13):
    """used field steel: grey, blotched, brown film in quiet places, bright only on edges and scratches"""
    steel(p,seed,dents,tone*STEEL2,worn); c=fbm(p.v,13,4,seed+50); film=sst(-.05,.45,fbm(p.v,6,4,seed+51)); fine=noise(p.v,150,seed+52); p.col=p.col*(1+.45*c+.16*fine)[:,None].clip(.35); p.col=lerp(p.col,p.col*A(.80,.70,.58),(.65*film)[:,None]); p.rough=np.clip(p.rough+rough+.10*film+.07*c,.22,.95); p.metal=p.metal*(1-.18*film); return p
def iron(p,seed=0): return st(p,seed,.8)
# ---------------------------------------------------------------- badge (one wing)
_w=np.asarray(Image.open('/mnt/project-files/footmen/stil/wappen/menschen-fluegel-geschlossen.png'))[...,3]/255.; _r=np.nonzero(_w.max(1)>.5)[0]; _c=np.nonzero(_w.max(0)>.5)[0]; _w=gaussian_filter(_w[_r[0]-20:_r[-1]+20,_c[0]-20:_c[-1]+20],2.); WASP=_w.shape[1]/_w.shape[0]
def wing(x,y):
    """x right, y up, height 1, centred -> 0..1"""
    h,w=_w.shape; return map_coordinates(_w,[(.5-y)*h,x*h+w/2],order=1,mode='constant')
def worn(P,s=0,k=.5): return sst(k+.16,k-.04,fbm(P,26,4,60+s)*.6+.4*np.abs(noise(P,75,61+s)))
# ---------------------------------------------------------------- body cloth
def collar():
    t,v=grid(500,160,-np.pi,np.pi,wrap=True); c=np.cos(t); y=lerp(122,196+0*c,v); r=lerp(43,64,sst(.3,1,v)); P=px(668+r*1.02*c,r*np.sin(t),y); w=np.abs(np.sin(v*np.pi*3.2+.25*np.sin(t*3)))**.6
    p=sheet(P,5*K,(2.4*w+.5*np.sin(t*60)*w)*K,wu=True,c=px(668,0,160),bone='chest',name='collar'); cloth(p,GAMB,2,0.); p.mat='pad'; add(p)
    # round standing collar with a stitched rolled edge
    t,v=grid(700,150,-np.pi,np.pi,wrap=True); c=np.cos(t); y=lerp(139-5*c*0,174+4*c,v); r=lerp(53,66,v**1.5); P=px(667+r*1.0*c,r*.98*np.sin(t),y); e=np.minimum(v,1-v)*36; p=sheet(P,6*K,(2.6*sst(6,2.5,v*36)-1.0*g_(v*36-7.5,.8)+.9*np.abs(np.sin(t*26))*sst(9,13,v*36))*K,wu=True,c=px(667,0,160),bone='chest',name='collar'); cloth(p,GAMB*.82,6,0.); p.mat='pad'; add(p)
    u,v=grid(40,120,-1,1); add(leather(sheet(px(668+lerp(47,72,sst(.2,1,v)),u*5.5,lerp(140,192,v)),3*K,c=px(668,0,160),bone='chest',name='strap'),3,1.2)); add(studs(px(A(724.,740.),A(0.,0.),A(168.,186.)),[A(1,0,.2)]*2,2.6,'chest',4,iron))
def tunic():
    fr=lambda t:np.cos(t)>0; s_=lambda t:np.clip(np.abs(np.sin(t))/.72,0,1)
    top=lambda t:np.where(fr(t),181-45*s_(t)**3.0,166-30*s_(t)**1.6); t,v=grid(1100,760,-np.pi,np.pi,wrap=True); y=lerp(top(t),346,v)
    f=1.7*np.sin(t*21+1.5*np.sin(t*5)+y*.03)*sst(300,338,y)+5.5*g_(y-328,11)*(1+.35*np.sin(t*9+1))-3*sst(338,346,y)
    d=np.sin(t)*80; dr=2.6*np.sin((d*.55+(y-250)*.35*np.sign(d))*.16+1.3*np.sin(y*.03))*sst(210,300,y)+3.2*ridged(np.stack([t*1.1,y*.011+t*.45,0*t],-1).reshape(-1,3),1.6,3,4).reshape(t.shape)*sst(185,270,y)
    P=torso(t,y,4.+f+dr,0.); lu,lv=bdist(P,True); e=lv/K; hem=1.1*sst(4.5,3.,e)-.7*g_(e-5.6,.7); p=sheet(P,2.8*K,(hem)*K,wu=True,c=px(665,0,260),bone='chest',name='tunic'); cloth(p,BLUE,5); fade(p,.45,3)
    q=p.v; dd=q[:,1]/K; yy=890-q[:,2]/K; n=p.normals()[:,0]; H=108.; W_=np.where(n>0,wing(dd/H,(258-yy)/H)*(q[:,0]>px(690,0,0)[0]),0*dd); badge(p,W_)
    # back: pale border running down to a point between the shoulder plates, darker cloth inside, like on the sheet
    vv=(268-yy-np.abs(dd)*1.62)/1.90; bk=(q[:,0]<px(640,0,0)[0])*1.; bd=sst(-6.5,-5.,vv)*sst(6.5,5.,vv)*bk*sst(-.55,.0,fbm(q,30,4,31)+.35); p.col=lerp(p.col,CREAM*(.66+.4*fbm(q,34,3,32))[:,None],bd[:,None]); p.team=p.team*(1-bd); ins=sst(5,9,vv)*bk; p.col=p.col*(1-.30*ins)[:,None]; p.v=p.v+p.normals()*(.0016*sst(-7.5,-5.5,vv)*sst(7.5,5.5,vv)*bk*(n<0))[:,None]; add(p)
def badge(p,m,s=0):
    m=np.clip(m,0,1)*worn(p.v,s); dirt=.72+.45*fbm(p.v,18,4,70+s)+.15*noise(p.v,90,71+s); p.col=lerp(p.col,CREAM*dirt[:,None],m[:,None]); p.team=p.team*(1-m); p.matg=np.maximum(getattr(p,'matg',0),(m>.4)*1.)
def fade(p,k=.5,seed=0):   # sun-bleached, dirty cloth: darker and lighter clouds, rusty specks
    c=fbm(p.v,7,4,80+seed); sp=sst(.60,.78,noise(p.v,55,81+seed)*.6+.4*noise(p.v,120,82+seed))*sst(-.1,.4,noise(p.v,9,83+seed)); p.col=p.col*(1+k*c)[:,None].clip(.4); p.col=lerp(p.col,hexc('#5a4534'),(.75*sp)[:,None]); p.team=p.team*(1-.75*sp)
SKY=[340,365,458,530,604,640]
def skirt(t,y,o=0.):
    c,s=np.cos(t),np.sin(t); w=crv(y,SKY,[78,84,110,123,135,137])+o; f=np.where(c>0,crv(y,SKY,[76,77,83,88,93,94]),crv(y,SKY,[60,63,72,78,82,83]))+o; e=2.2; r=(np.abs(c/f)**e+np.abs(s/w)**e)**(-1/e); return px(665+r*c,r*s,y)
def skirt_d(d,y,o=0.,back=False):
    t=np.arcsin(np.clip(d/(crv(y,SKY,[78,84,110,123,135,137])+o),-.97,.97)); return skirt(np.pi-t if back else t,y,o)
import os
MANTLE=os.environ.get('MANTEL','0')=='1'   # more blue seen from above: wider back panel and a short shoulder cloth (not on the model sheet)
def mantle():
    if not MANTLE: return
    a,v=grid(760,620,-1.,1.); hem=455+16*np.cos(a*1.6)+8*np.sin(a*9+1)+4*np.sin(a*31)+3*np.sin(a*67+2); y=lerp(148,hem,v); wd=crv(v,[0,.12,.3,.6,1],[1.85,1.75,1.45,1.28,1.32]); t=np.pi+a*wd; c,s_=np.cos(t),np.sin(t)
    f=(10*np.sin(a*12+1.4*np.sin(v*2.4)+.5)+3.4*np.sin(a*25+2*v))*sst(.12,.75,v)+2.5*np.sin(v*11+2*np.cos(a*4))*sst(.4,.1,v); top=px(666+61*c,61*s_,144+0*y); low=torso(t,np.clip(y,168,300),11+f+46*v**1.25); k=sst(0.,.24,v); P=lerp(top,low,k[...,None]); P[...,2]=(890-lerp(144+(y-148)*.75,y,k))*K
    lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/K; p=sheet(P,2.8*K,(.9*sst(4.6,3.2,e)-.6*g_(e-5.6,.7))*K,c=px(666,0,260),bone='capeA',name='mantle'); cloth(p,BLUE,61); fade(p,.40,8); w=np.r_[v.ravel(),v.ravel()]; k=sst(.0,.25,fbm(p.v,13,4,62)*.6+(w-.95)*2.2)*sst(.8,.97,w); p.col=lerp(p.col,CREAM*.7,k[:,None]); p.team=p.team*(1-k); q=p.v; dd=q[:,1]/K; yy=890-q[:,2]/K; badge(p,wing(-dd/118.,(285-yy)/118.)*(q[:,0]<px(630,0,0)[0])); add(p)
def panels():
    for back in (0,1):
        for s in (1,-1):
            u,v=grid(360,760); rag=(5*np.sin(u*23+s*2+back)+4*np.sin(u*57+back*2)+3*np.sin(u*111+s))*.8 if back else 1.6*np.sin(u*9+s)+.7*np.sin(u*41+s); bot=(626 if back else 578)+rag+6*u; y=lerp(352,bot,v); slit=(np.interp(y,[451,626],[.8,7]) if back else np.interp(y,[384,580],[.8,17])); out=np.interp(y,[352,580,632],([76,114,121] if MANTLE else [73,87,91]) if back else [76,112,115]); d=s*lerp(slit,out,u)
            f=(4.6*np.cos(u*8.5+1.1*np.sin(v*2.3)+back+s*.6)*(.55+.45*np.sin(v*2.2+u*2))+1.3*np.sin(u*17+3*v+s))*sst(.03,.5,v)+.7*np.sin(u*38+3*np.sin(u*5))*sst(.12,.0,v); P=skirt_d(d,y,14+f+(4*v if back else 2*v),bool(back)); lu,lv=bdist(P); e=(np.minimum(lu,lu[-1:]-lu) if back else np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv))/K; hem=.9*sst(4.6,3.2,e)-.6*g_(e-5.6,.7)+.5*np.sin(lv/K*2.2)*g_(e-5.6,.8); p=sheet(P,2.6*K,hem*K,c=px(665,0,480),bone='skirtB' if back else 'skirtF',name='tabard'); cloth(p,BLUE,10+back*2+s); fade(p,.45,back+s)
            yy=890-p.v[:,2]/K; bt=(626 if back else 578); a=p.v@A(1,3,0); st_=fbm(np.stack([p.v[:,0]*3,p.v[:,1]*3,p.v[:,2]*.7],-1),13,4,20+back); k=sst(.02,.22,st_*.55+(yy-bt+(17 if back else 5))/(75. if back else 45.)); k=k*sst(bt-(75 if back else 38),bt-20,yy)*(1. if back else 0.); p.col=lerp(p.col,CREAM*(.62+.4*fbm(p.v,30,3,5))[:,None],k[:,None]); p.team=p.team*(1-k); p.matg=(k>.4)*1.; E_=np.r_[(sst(3.4,2.4,lu/K)).ravel()]; E_=np.r_[E_,E_]*(1-back)*.8; p.col=lerp(p.col,CREAM*.55,E_[:,None]); p.team=p.team*(1-E_); add(p)
            if not back:
                i_=lambda U,V_:tuple(int(round(x)) for x in (U*(P.shape[0]-1),V_*(P.shape[1]-1))); Q_=np.array([P[i_(*x)] for x in ((.10,.955),(.38,.957),(.66,.957),(.93,.955),(.93,.80),(.10,.80))]); N_=nrm((Q_-px(665,0,0))*[1,1,0]); add(studs(Q_+N_*2.2*K,N_,2.5,'skirtF',140+s,iron))
    t,v=grid(500,300,-np.pi,np.pi,wrap=True); p=sheet(skirt(t,lerp(350,592,v),-7-15*sst(.05,.4,v)+2*np.sin(t*14)*v),3*K,wu=True,c=px(665,0,480),bone='hips',name='inner'); cloth(p,hexc('#1a1715'),9,0.); p.mat='black'; p.wf='skirt'; add(p)
def scales():
    N=18; h=80.; ROW=[(377,-3),(432,0),(488,1.5),(544,3),(601,4)]
    for k,(yt,o) in enumerate(ROW):
        L=[]; SHD=[]
        for i in range(N):
            t0=2*np.pi*(i+.5*(k%2))/N; t0=(t0+np.pi)%(2*np.pi)-np.pi; d0=abs(np.sin(t0))*110; lim=(44 if np.cos(t0)>0 else 38)
            if k<4 and d0<lim: continue
            o_=o-6.*(abs(np.sin(t0))*135<np.interp(yt,[352,632],[80,122]))
            rg=np.random.default_rng(k*50+i); jt=rg.uniform(-3,3); hw=np.pi/N*1.02; u,v=grid(34,100,-1,1); y=lerp(yt-h,yt+jt-20*np.abs(u)**1.0*v**3,v); P=skirt(t0+u*hw+rg.uniform(-.012,.012)*v,y,o_+lerp(-3.5,5.5,v)+3.0*(1-np.abs(u)**1.3)-1.5); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/K; q=sheet(P,2.8*K,(-.9*g_(e-3.2,.8)+1.1*np.exp(-np.abs(u)*9))*K,c=px(665,0,480),bone='hips',name='scale'); st(q,200+k*50+i,rg.uniform(.62,.80),.6,.8,.2); sh=np.r_[(.62*sst(.52,.18,v)).ravel(),0*v.ravel()+.4]; q.col=q.col*(1-sh)[:,None]; SHD.append(1-sh); L.append(q)
        if L: q=merge(L); q.shade=np.concatenate(SHD); q.wf='skirt'; add(q)
# ---------------------------------------------------------------- helmet
HY=[22,23.5,27,33,45,55,66,80,100,112,125,140,158]
HW=[0, 9,16,23,31,35,37.5,38.5,39,40,41.5,40,34]; HF=[0,12,21,29,40,48,53,55,54,52,50,48,46]; HB=[0,18,30,39,44,46,48,49,51,54,57,58,58]
HC=690.
def helm(t,y,o=0.,keel=3.):
    t,y=np.broadcast_arrays(np.asarray(t,float),np.asarray(y,float)); c,s=np.cos(t),np.sin(t); w=crv(y,HY,HW)+o; f=np.where(c>0,crv(y,HY,HF),crv(y,HY,HB))+o; e=2.15; r=(np.abs(c/np.maximum(f,.01))**e+np.abs(s/np.maximum(w,.01))**e)**(-1/e); r=r+keel*np.exp(-np.abs(t)/.20)*sst(25,60,y); return px(HC+r*c,r*s,y)
def helmet():
    B='head'; c=px(HC,0,95)
    g=G((-.13,-.11,1.58),(.16,.11,1.84),.004); g.add(g.ell(c,(.098,.070,.12))); q=g.mesh(bone=B,name='inner'); q.col[:]=BLACK; q.rough[:]=.95; q.mat='black'; add(q)
    bot=lambda t:IT(t,[0,.9,1.25,1.62,2.0,np.pi],[86,86,104,127,122,119]); t,v=grid(1000,560,-np.pi,np.pi,wrap=True); y=lerp(22.2,bot(t),v**.92); a=np.abs(t); fl=13*sst(103,121,y)**1.3*sst(1.35,2.0,a); P=helm(t,y,fl); d=np.abs(P[...,1])/K; front=np.cos(t)>0
    yu=78.5-.50*(d-8); w=np.clip((d-7)/27,0,1); yl=yu+9.5*np.sin(np.pi*w**.8)**.8; eye=sst(-.6,.6,y-yu)*sst(.6,-.6,y-yl)*front*(d>7)*(d<34); brow=3.8*np.exp(-((y-yu+3.2)/3.4)**2)*front*sst(3,9,d)*sst(42,33,d); band_=1.6*sst(1.,-1.,a-1.95)*0+1.3*sst(-1,1,y-IT(t,[0,1.5,1.9,2.4,np.pi],[300,300,72,62,60])); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/K; rim=(1.1*sst(4.5,3.5,e)-.8*g_(e-5.5,.8))*(a>1.6)
    p=sheet(P,3.6*K,(brow-5.0*eye+band_+rim)*K,wu=True,c=c,bone=B,name='helm'); st(p,10,.92,.9); E=np.r_[eye.ravel(),0*eye.ravel()]; p.col=lerp(p.col,BLACK,E[:,None]); p.metal=p.metal*(1-E); p.rough=lerp(p.rough,1.,E); p.eye=E; ir=np.hypot((d-20),(y-(yu+yl)/2-.5)*1.15); am=sst(5.6,5.,ir)*eye; pu=sst(2.1,1.6,ir); am_=np.r_[am.ravel(),0*am.ravel()]; p.col=lerp(p.col,hexc('#e08a1c')*1.3,am_[:,None]); pp=np.r_[pu.ravel(),0*pu.ravel()]; p.col=lerp(p.col,BLACK,(pp*am_)[:,None]); p.rough=lerp(p.rough,.25,am_); p.glow=.25*am_*(1-pp); sock=np.r_[(sst(3.5,0,np.abs(y-(yu+yl)/2)-6)*(1-eye)*front*(d>5)*(d<36)).ravel(),0*eye.ravel()]; p.col=p.col*(1-.45*sock)[:,None]; add(p)
    # comb over the crown, ending in a point at the back
    pr=np.array([(737,52,1),(724,39,4),(704,27,6),(682,20.5,7.5),(662,23,9),(645,31,11),(629,43,6)]); th=np.linspace(0,1,7); s,v=grid(420,60,0,1,0,1); X=np.interp(s,th,pr[:,0]); from scipy.interpolate import CubicSpline as CS; C=[CS(th,pr[:,k])(s) for k in range(3)]; hh=C[2]*1.
    for sg in (1,-1): P=px(C[0]+4*(1-v)*sst(.6,1,s),sg*(1.3+6.*(1-v)**1.8),C[1]+(1-v)*(hh+3)); p=sheet(P,1.8*K,flip=False,c=px(690,0,60),bone=B,name='helm'); add(st(p,11,.95))
    # visor
    top=lambda t:IT(t,[0,.25,.55,.95,1.35,1.72],[84,85,82,74,80,103]); low=lambda t:IT(t,[0,.4,.8,1.25,1.72],[157,150,143,136,127]); t,v=grid(760,460,-1.72,1.72); y=lerp(top(t),low(t),v); P=helm(t,y,2.6,9.); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/K; p=sheet(P,3.6*K,(1.*sst(5,4,e)-.8*g_(e-6,.8))*K,c=c,bone=B,name='helm'); add(st(p,12,.95,.9))
    q=[(s*x,yy) for s in (1,-1) for x,yy in ((1.62,103),(1.64,121),(1.25,131),(1.32,86))]; Q_=np.array([helm(A(a_),A(float(b_)),4.4,9)[0] for a_,b_ in q]); add(studs(Q_,nrm((Q_-c)*[1,1,.2]),2.3,B,14,iron)); q=[(s*x,yy) for s in (1,-1) for x,yy in ((.45,50),(.9,47),(1.4,46),(1.9,46),(2.4,48),(2.9,50),(2.2,113),(2.8,111))]; Q_=np.array([helm(A(a_),A(float(b_)),2.+(7 if b_>100 else 0),3)[0] for a_,b_ in q]); add(studs(Q_,nrm((Q_-c)*[1,1,1]),1.9,B,15,iron))
    if os.environ.get('SCHNABEL','1')=='0': return   # the golden beak is a removable part
    # beak
    C_=np.array([(738,0,81),(748,0,84),(756,0,88),(762,0,94),(764.5,0,101),(763,0,107)],float); s,a=grid(260,120,0,1,0,2*np.pi,wrap=False); s=s; tt=np.linspace(0,1,6); X=CS(tt,C_[:,0])(s); Y=CS(tt,C_[:,2])(s); w=crv(s,[0,.2,.5,.8,1],[15,13,8,3.6,.4]); h=crv(s,[0,.2,.5,.8,1],[8,7.5,6.5,3.8,.4]); ca,sa=np.cos(a),np.sin(a); P=px(X+h*.55*sa*(sa>0),w*np.sign(ca)*np.abs(ca)**1.25,Y-h*.72*sa+3*np.abs(ca)*(1-s)); p=Part(P.reshape(-1,3),grid_f(*s.shape,False,False),hexc('#7d6a50'),.5,.15,bone=B,name='beak').orient(); nn_=p.normals(); p.f=p.f if ((p.v-px(745,0,92))*nn_).sum()>0 else p.f[:,::-1]; kk=fbm(p.v,20,4,3); p.col=p.col*(1+.35*kk-.0)[:,None]; gr=ridged(p.v*[1,3,1],70,3,4); p.col=p.col*(1-.35*sst(.6,.95,gr))[:,None]; mo=np.r_[(g_(Y-h*.72*sa-(Y+h*.30),1.1)*(sa<0)).ravel()]; p.col=p.col*(1-.6*mo)[:,None]; p.v=p.v-p.normals()*(.0008*mo)[:,None]; p.mat='beak'; add(p)
# ---------------------------------------------------------------- steel feathers
def feather(R,T,W,bulge,seed,tone,lift=0.,bone='armL',cen=(645,72,235)):
    R,T,c=px(*R),px(*T),px(*cen); mid=(R+T)/2; ax=nrm(T-R); N=nrm(mid-c); N=nrm(N-ax*(N@ax)); S=np.cross(ax,N); L=np.linalg.norm(T-R)/K; rg=np.random.default_rng(seed); u,v=grid(90,330,-1,1); n1=rg.uniform(.45,.85); w=W/2*crv(v,[0,.12,.40,.70,.88,1],[.88,.98,1.,.86,.50,.015])*(1-.10*g_(v-n1,.012)*(u*rg.choice([1,-1])>0)); bend=rg.uniform(-2.5,2.5); q=R+ax*(L*v-7*np.abs(u)**1.5*v)[...,None]*K+S*(u*w+bend*np.sin(v*np.pi))[...,None]*K+N*(lift+bulge*np.sin(np.pi*np.clip(v,0,1)**.8)-.30*w*np.abs(u)**1.8)[...,None]*K
    lu,lv=bdist(q); e=np.minimum(lu,lu[-1:]-lu)/K; barb=np.sin((v*L-np.abs(u)*w*.9)*1.15)*sst(.10,.25,np.abs(u))*sst(1.,.8,np.abs(u)); d=2.0*np.exp(-np.abs(u*w)/1.5)*sst(1,.85,v)+.08*barb-.9*g_(e-2.4,.8); p=sheet(q,2.8*K,d*K,c=c,bone=bone,name='feather'); st(p,seed,tone*1.25,1.,.7,.20); g=np.r_[(np.clip(-barb,0,1)*.10+.62*sst(.5,.0,v)+.55*sst(.80,1.,np.abs(u))*sst(1.,.8,v)).ravel(),0*u.ravel()+.5]; p.col=p.col*(1-g)[:,None].clip(.2); p.shade=(1-g).clip(.12)*(1+.7*np.r_[(sst(.72,.93,v)*np.ones_like(u)).ravel(),0*v.ravel()]); return p
FL=[((700,70,186),(703,74,226)),((692,90,184),(690,112,264)),((672,108,176),(671,156,285)),((646,116,170),(643,183,291)),((622,111,174),(615,176,308)),((604,95,184),(594,150,320)),((595,74,186),(590,104,300)),((600,56,180),(603,60,254))]
FU=[((697,80,180),(697,92,236)),((683,101,174),(682,136,250)),((660,114,167),(657,168,246)),((634,115,166),(628,170,266)),((612,104,172),(604,160,284)),((598,85,180),(592,126,290)),((597,66,178),(594,82,268))]
def shoulder():
    global WF; WF='pad'
    for i,(a,b) in enumerate(FL[::1]): both(feather(a,b,50 if i not in (0,7) else 36,7,300+i,.74+.10*(i%2)))
    for i,(a,b) in enumerate([FU[k] for k in (0,1,2,4,5)]): both(feather(a,b,54 if i not in (0,) else 40,11,320+i,1.0+.10*(i%2),5.))
    def sur(f,w,o=0.): d=lerp(37,119,w); yt=crv(w,[0,.35,.7,1],[137,145,157,177]); return px(646+(55+o)*np.sin(f)*(1-.06*w),d+o*.5*w+7*w*(1-np.cos(f)),yt-o*np.cos(f)+(57-6*w)*(1-np.cos(f)))
    for k,(w0,w1,o) in enumerate(((.0,.50,4.),(.44,1.,6.5))):
        f,w=grid(620,260,-1.50,1.50); w=lerp(w0,w1,w); P=sur(f,w,o); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),np.minimum(lv,lv[:,-1:]-lv))/K; p=sheet(P,3.6*K,(1.1*sst(5.5,4.5,e)-.9*g_(e-6.6,.9))*K,c=px(646,75,240),bone='armL',name='plate'); both(st(p,340+k,.98+.06*k)); Q_=np.array([sur(A(f_),A(w_),o+3.4)[0] for f_ in (-1.38,-.9,.9,1.38) for w_ in (w0+.07,w1-.07)]); both(studs(Q_,nrm(Q_-px(646,75,200)),2.3,'armL',345+k,iron))
    WF=None
# ---------------------------------------------------------------- arms
def folds(t,a):
    """creases of a pushed-up sleeve: sharp ridges that run askew and fade in and out"""
    w=t*np.pi*12+1.3*np.sin(a+.6+t*3)+.7*np.sin(a*2+1+t*7); n=noise(np.stack([np.cos(a)*1.3,np.sin(a)*1.3,t*5],-1).reshape(-1,3),1.,77).reshape(t.shape); k=sst(-.5,.4,n)
    rid=lambda x:(1-np.abs(np.sin(x)))**1.6; return 6.*rid(w*.8)*k*sst(.16,.45,t)+3.6*rid(w*.45+a*1.2)*(1-.6*k)+1.8*n-1.5
def arm():
    C=[px(645,100,178),px(644,116,225),px(642,133,270),px(640,151,308),px(641,172,342),px(642,188,370)]
    q=tube(C,lambda t:np.interp(t,[0,.06,.2,.4,.6,.8,1],[20*K,30*K,35*K,34*K,33*K,28*K,25*K]),700,220,up=(1,0,0),bone='armL',name='sleeve',disp=lambda t,a:folds(t,a)*K); cloth(q,GAMB*1.05,30,0.); q.mat='pad'; both(q)
    # quilted shoulder under the plates: a tube that stays with the chest and a round joint that turns with the arm, so no gap opens in any pose
    q=tube([px(652,36,186),px(650,62,188),px(647,84,192),px(645,100,196)],[35*K,37*K,36*K,30*K],300,220,up=(1,0,0),bone='armL',name='gusset',disp=lambda t,a:(2.0*np.abs(np.sin(t*np.pi*6))**.6-1.1)*K); cloth(q,GAMB*1.0,31,0.); q.mat='pad'; q.wf='gusset'; both(q)
    t,v=grid(420,300,-np.pi,np.pi,wrap=True); h=np.pi*(.004+.992*v); r=33*K+1.4*K*np.abs(np.sin(h*7))**.6; cb=px(645,106,194); P=cb+np.stack([r*np.sin(h)*np.cos(t),r*np.cos(h),r*np.sin(h)*np.sin(t)],-1); q=sheet(P,3*K,wu=True,c=cb,bone='armL',name='gusset'); cloth(q,hexc('#8d867a'),33,0.); q.mat='pad'; q.wf='ball'; both(q)
    B='foreL'; ax=nrm(WR-EL); f=nrm(np.cross(A(0,1,0),ax)); f=f if f[0]>0 else -f; sd=np.cross(ax,f); sd=sd if sd[1]>0 else -sd; L=np.linalg.norm(WR-EL)/K; q=lambda a,s,r:EL+ax*(s*K)[...,None]+(f*(np.sin(a)*r)[...,None]+sd*(np.cos(a)*r)[...,None])*K; rd=lambda s:crv(s,[0,25,60,L,L+20],[30,29,26,20,20])
    a,s=grid(300,260,-np.pi,np.pi,10,L+6,wrap=True); p=sheet(q(a,s,rd(s)-2),3*K,(1.0*np.sin(s*.35+np.sin(a*2)))*K,wu=True,c=lerp(EL,WR,.5),bone=B,name='vambrace'); leather(p,40,.95); both(p)
    lo=lambda a:L+1; up=lambda a:IT(a,[0,1.0,1.75],[3,20,30]); a,v=grid(420,420,-1.75,1.75); s=lerp(up(a),L+1,v); P=q(a,s,rd(s)+4); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/K; p=sheet(P,3.6*K,(1.0*sst(4.6,3.6,e)-.8*g_(e-5.6,.8)+1.6*np.exp(-np.abs(a)/.05))*K,c=lerp(EL,WR,.5),bone=B,name='plate'); both(st(p,42,.92)); Q_=np.array([q(A(a_),A(s_),A(rd(s_)+7.2))[0] for a_ in (-1.6,1.6) for s_ in (36.,L*.6,L-6)]); both(studs(Q_,nrm(Q_-lerp(EL,WR,.5)),2.,B,43,iron))
    for s0 in (34,L-10): a=np.linspace(0,2*np.pi,90); C2=q(a,0*a+s0,rd(0*a+s0)+6.5*(np.cos(a)>-.2)+2.); u,aa=grid(40,240,-1,1,0,2*np.pi); both(leather(sheet(q(aa,s0+u*6,rd(s0+0*u)+3.4+4.4*(np.cos(aa)>-.2)),2.6*K,-.6*g_((1-np.abs(u))*6-1.6,.5)*K,c=lerp(EL,WR,s0/L),bone=B,name='strap'),46,.85))
    a,s=grid(300,110,-2.0,2.0,L-3,L+24); fl=(s-L)/26*5; P=q(a,s,rd(s)+5+fl); lu,lv=bdist(P); e=(lv[:,-1:]-lv)/K; both(st(sheet(P,3.2*K,(1.*sst(4,3,e)-.7*g_(e-5,.8))*K,c=lerp(EL,WR,1.05),bone='handL',name='plate'),44,.85))
# ---------------------------------------------------------------- belt and pouches
def belt():
    def ring(y0,h,o,seed,k,rng=(-np.pi,np.pi),wrap=True,yf=None,sur=torso,bone='hips'):
        t,v=grid(1000 if wrap else 520,90,*rng,wrap=wrap); y=(y0 if yf is None else yf(t))+(v-.5)*h; P=sur(t,y,o); e=np.minimum(v,1-v)*h; p=sheet(P,3.6*K,(-.8*g_(e-2.6,.55)+.25*np.sin(t*330)*g_(e-2.6,1.))*K,wu=wrap,c=px(665,0,y0),bone=bone,name='belt'); add(leather(p,seed,k))
    ring(347,21,9,50,1.1,sur=lambda t,y,o:torso(t,347+0*y,o,0)*[1,1,0]+px(668,0,y)*[0,0,1]); yf=lambda t:lerp(398,362,sst(-1.35,.55,t)); ring(380,14,21,52,1.2,(-1.45,.60),False,yf,skirt)
    u,v=grid(60,220,-1,1); P=skirt_d(-33-3*v+u*6.5,lerp(362,414,v),24+2*np.sin(v*4)); add(leather(sheet(P,3*K,-.7*g_((1-np.abs(u))*6.5-2.,.5)*K,c=px(665,0,390),bone='skirtF',name='belt'),53,1.25))
    q=np.array([[-11,-14],[11,-14],[11,14],[-11,14]],float); q=np.array([lerp(q[j],q[(j+1)%4],k/8) for j in range(4) for k in range(8)]); C=lambda x,y,o:torso((x-5)/86.,0*x+347,o,0)*[1,1,0]+px(668,0,y)*[0,0,1]; add(st(tube(np.r_[(c:=C(q[:,0],347+q[:,1],15.)),c[:1]],2.4*K,180,14,bone='hips',name='buckle'),54,1.3)); add(st(tube(C(np.linspace(-11,12,6),0*np.linspace(0,1,6)+347.,16.5),1.6*K,40,10,bone='hips',name='buckle'),55,1.3))
    # pouches on the left hip
    for i,(d,yt,yb,w) in enumerate(((60,340,385,17),(85,342,407,13.5))):
        o=skirt_d(A(float(d)),A(370.),16.)[0]; n=nrm((skirt_d(A(float(d)),A(370.),20.)[0]-o)*[1,1,0]); s=A(-n[1],n[0],0); u,a=grid(240,300,0,1,0,2*np.pi); 
        a_=a; y=lerp(yt,yb,u); r=(np.abs(np.cos(a)/w)**5+np.abs(np.sin(a)/11)**5)**(-1/5)*crv(u,[0,.06,.5,.94,1],[.80,.97,1.05,.98,.80]); base=A(o[0],o[1],0); P=base+s*(r*np.cos(a))[...,None]*K+n*(r*np.sin(a))[...,None]*K+px(XS0,0,y)*[0,0,1]; flp=sst(.52,.50,u+.07*np.cos(a)**2)*(np.sin(a)>-.3); p=Part((P+0).reshape(-1,3),grid_f(*u.shape,False,False),LEA,.6,0.,bone='hips',name='pouch').orient(); p.v=p.v+p.normals()*((2.2*flp-.9*g_(u+.07*np.cos(a)**2-.52,.02)).ravel()*K)[:,None]; add(leather(p,57+i,1.55))
        for y_,k in ((yt,1),(yb,-1)): uu,aa=grid(60,300,0.,1.,0,2*np.pi); r=(np.abs(np.cos(aa)/w)**5+np.abs(np.sin(aa)/11)**5)**(-1/5)*.80*uu; add(leather(sheet(base+s*(r*np.cos(aa))[...,None]*K+n*(r*np.sin(aa))[...,None]*K+px(XS0,0,0*r+y_)*[0,0,1],2*K,c=base+px(XS0,0,(yt+yb)/2)*[0,0,1],bone='hips',name='pouch'),59+i,1.3))
        add(studs([base+n*14.5*K+px(XS0,0,lerp(yt,yb,.40))*[0,0,1]],[n],3.,'hips',61+i,iron))
# ---------------------------------------------------------------- legs
def boot(p,seed,k=1.6):
    leather(p,seed,k); p.col=lerp(p.col,p.col.mean(1,keepdims=True)*A(1.16,.99,.80),.75); m=sst(-.02,.30,fbm(p.v,11,4,seed+3)+.35*noise(p.v,42,seed+4)); p.col=p.col*lerp(1.10,.30,m)[:,None]; y=p.v[:,2]; mud=sst(.30,.03,y)*sst(-.35,.35,fbm(p.v,14,4,seed+6)); p.col=lerp(p.col,hexc('#4f4031'),(.5*mud)[:,None]); p.rough=np.clip(p.rough+.2*mud,0,1); return p
def leg():
    g=G(px(585,-135,700),px(745,135,370),.0045); S=lambda p,s:p*[1,s,1]; g.add(g.ell(px(665,0,420),(70*K,76*K,60*K)))
    for s in (1,-1): g.add(g.cap(S(px(662,46,460),s),S(px(655,80,585),s),44*K,33*K),.05); g.add(g.cap(S(px(655,80,585),s),S(px(642,94,680),s),32*K,30*K),.03)
    p=g.mesh(name='suit'); q=p.v; w_=np.abs(np.sin(q[:,2]*75+2*np.sin(q[:,1]*30+q[:,0]*22)))**.7; p.v=q+p.normals()*(.004*w_)[:,None]; cloth(p,hexc('#4d463d'),3,0.); p.col*=(.6+.5*w_)[:,None]; p.mat='pad'; add(p)
    # knee: rounded plate with a ridge, straps
    t,v=grid(420,330,-1.75,1.75); y=lerp(597+7*np.abs(t)**1.3*.6,666-9*np.abs(t)**1.3*.6,v); r=np.sqrt(np.clip(1-((y-630)/62)**2,0,1)); P=ell(t,(655,87),(39*r,35*r),y,2.05); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/K; p=sheet(P,4*K,(1.3*sst(5.5,4.5,e)-1.*g_(e-6.6,.9)+1.6*np.exp(-np.abs(t)/.04))*K,c=px(640,87,630),bone='shinL',name='plate'); both(st(p,74,1.6)); Q_=np.array([ell(A(a),(655,87),(41,37),A(yy),2.05)[0] for a in (-1.55,1.55) for yy in (618.,645.)]); both(studs(Q_,nrm((Q_-px(655,87,0))*[1,1,0]),2.6,'shinL',76,iron)); a=np.linspace(1.6,2*np.pi-1.6,60); u,aa=grid(40,240,-1,1,1.6,2*np.pi-1.6); both(leather(sheet(ell(aa,(652,87),(38,33),628+u*7),2.6*K,-.6*g_((1-np.abs(u))*7-1.6,.5)*K,c=px(652,87,628),bone='shinL',name='strap'),77,.8))
    # folded cuff
    t,v=grid(620,300,-np.pi,np.pi,wrap=True); nt=np.abs((t-np.pi/2-.35+np.pi)%(2*np.pi)-np.pi); y=lerp(662+5*np.cos(t*2),724-3*np.cos(t)-13*np.exp(-nt/.10),v); q=crv(v,[0,.12,.5,1],[0,1,.99,1.07]); f=1.6*np.sin(t*7+3*v)+1.2*np.sin(t*13-4*v+1); P=ell(t,(638,99+1.5*v),(34+4.5*q+f*.5,33+4.5*q+f*.5),y,2.05); lu,lv=bdist(P,True); e=(lv[:,-1:]-lv)/K; p=sheet(P,4*K,(-.8*g_(e-3.4,.6)+.8*sst(.10,0,v)+.8*ridged(np.stack([t*.8,v*1.1+t*.5,0*t],-1).reshape(-1,3),2.4,3,9).reshape(t.shape))*K,wu=True,c=px(638,99,690),bone='shinL',name='cuff'); both(boot(p,80,1.5))
    t,v=grid(420,110,-np.pi,np.pi,wrap=True); q=sheet(ell(t,(640,95),(35,33),lerp(646,672,v),2.),3*K,(2*np.abs(np.sin(v*np.pi*2.6+.3*np.sin(t*3))))*K,wu=True,c=px(640,95,660),bone='shinL',name='wrap'); cloth(q,GAMB*.9,79,0.); q.mat='pad'; both(q)
    # shaft
    Y=[700,725,760,812,838,856,868]; t,v=grid(620,620,-np.pi,np.pi,wrap=True); y=lerp(704,866,v); cx=crv(y,Y,[637,637,635,633,634,637,640]); cd=crv(y,Y,[102,103,108,117,120,122,123]); hx=crv(y,Y,[34,33,31,28,29,32,34]); hd=crv(y,Y,[32,31,29,24,24,25,26]); wr=(2.6*np.abs(np.sin((y-770)*.13+.9*np.sin(t+.5)+.4*np.sin(t*2)))**.8)*sst(770,815,y)*sst(866,845,y)+.9*np.sin(t*5+y*.05); seam=np.minimum(np.abs(np.sin(t/2-np.pi/4)),np.abs(np.sin(t/2+np.pi/4))); P=ell(t,(cx,cd),(hx+wr,hd+wr),y,2.05); p=sheet(P,3.4*K,(-1.1*g_(seam,.013))*K,wu=True,c=px(636,112,790),bone='shinL',name='boot'); both(boot(p,82)); Q_=np.array([ell(A(2.0),(crv(A(yy),Y,[637,637,635,633,634,637,640])[0],crv(A(yy),Y,[102,103,108,117,120,122,123])[0]),(crv(A(yy),Y,[34,33,31,28,29,32,34])[0]+1.5,crv(A(yy),Y,[32,31,29,24,24,25,26])[0]+1.5),A(yy))[0] for yy in (735.,750.,765.,780.,795.)]); both(studs(Q_,nrm((Q_-px(636,108,0))*[1,1,0]),2.1,'shinL',83,iron))
    # foot
    B='footL'; o=px(636,123,890); an=np.radians(15); fx=A(np.cos(an),np.sin(an),0); sx=A(-np.sin(an),np.cos(an),0); W=lambda l,s,h:o+(fx*np.asarray(l)[...,None]+sx*np.asarray(s)[...,None]+A(0,0,1)*np.asarray(h)[...,None])*K
    LX=[-33,-28,-14,5,28,52,76,92,101,104]; HW=[.4,17,22,24,26,29,29,23,12,3]; HT=[26,48,58,60,50,38,31,25,18,10]; SS=[0,0,0,1,2,3,3,2,2,1]
    def surf(l,a,k=0.): w=crv(l,LX,HW)+k; h=crv(l,LX,HT)+k; return W(l,crv(l,LX,SS)+w*np.sign(np.cos(a))*np.abs(np.cos(a))**.8,8+(h-8)*np.sin(a)**.85)
    q,a=grid(520,320,0,1,0,np.pi); l=lerp(-33,104,q); cr=1.6*np.abs(np.sin((l-30)*.16+.5*np.cos(a)))**.7*sst(12,28,l)*sst(66,48,l); cap=1.4*sst(74,77,l+6*np.cos(a)**2); hl=1.2*sst(-6,-9,l-6*np.sin(a)); p=sheet(surf(l,a),3*K,(cr+cap+hl)*K,c=W(20,0,5),bone=B,name='boot'); both(boot(p,90,1.25))
    s0=np.linspace(.12,np.pi-.12,60); both(boot(tube(np.array([surf(A(8.+20*np.sin(x)**2),A(x),2.)[0] for x in s0]),5.*K,160,16,flat=.35,up=fx,bone=B,name='strap'),92,1.5))
    th=np.linspace(0,1,2); u,v=grid(340,60,0,1,-1,1); l=lerp(-33,106,u); w=crv(np.clip(l,-31,104),LX,HW)+3; P=W(l,crv(np.clip(l,-31,104),LX,SS)+v*w,0*u+8.+2.5*sst(80,106,l)); p=sheet(P,8*K,c=W(20,0,60),bone=B,name='sole'); boot(p,99,1.); p.col=p.col*.55; both(p)
# ---------------------------------------------------------------- shield and sword
SHW=64.; SC_=22.; _n=A(np.cos(SPSI),np.sin(SPSI),0); _t=A(-np.sin(SPSI),np.cos(SPSI),0); S0=FI+_n*44*K
def shield_at(q,y,o=0.):
    """q -1..1 across, y 259..688 (sheet height of the old sheet)"""
    f=crv(y,[259,300,380,460,540,610,660,684,690],[1.,1.,.99,.93,.76,.50,.25,.09,.03]); qq=q*f; z=A(0,0,1); return S0*[1,1,0]+z*((890-y-6)*K)[...,None]+(_t*(qq*SHW)[...,None]-_n*(SC_*np.abs(qq)**1.8)[...,None]+_n*(np.asarray(o)+1.8*g_(qq,.04))[...,None])*K
def shield():
    B='itemL'; top=lambda q:259+38*np.abs(q)**1.05; q,v=grid(560,1250,-1,1); y=lerp(top(q),688,v); P=shield_at(q,y); f=crv(y,[259,300,380,460,540,610,660,684,690],[1.,1.,.99,.93,.76,.50,.25,.09,.03]); lat=(1-np.abs(q))*f*SHW*1.06*np.cos(np.arctan(np.interp(y,[259,460,540,610,688],[0,.15,.24,.36,.42]))); e=np.minimum(lat,(y-top(q))*.86); rim=sst(9.5,8.,e); chip=sst(.42,.70,fbm(P,22,4,5)); dsp=1.8*rim*np.clip(e/2.,0,1)**.4-.7*g_(e-10.5,1.)-.5*chip*rim; p=sheet(P,6*K,dsp*K,c=S0-_n*60*K,bone=B,name='shield'); cloth(p,GREYC,100); p.v=p.v+0; n2=lambda a:np.r_[a.ravel(),0*a.ravel()]; p.team=n2(1-rim); x_=q*f*SHW*1.03
    p.col=BLUE*1.1*(.92+.30*fbm(p.v,9,4,3)+.10*noise(p.v,60,8))[:,None]; p.rough=.55+.12*fbm(p.v,20,3,4); W_=wing((x_-2)/186.,(424-y)/186.); badge(p,n2(W_*(1-rim)),7); r=n2(rim); wood=sst(.38,.62,fbm(p.v,30,4,9)+.12); p.col=lerp(p.col,lerp(CREAM*(.86+.3*fbm(p.v,24,3,8))[:,None],hexc('#3f3126')[None],(.85*wood)[:,None]),r[:,None]); p.team=p.team*(1-r)
    sk=fbm(np.stack([x_.ravel()*.055,y.ravel()*.0085,0*x_.ravel()],-1),2.2,4,31).reshape(x_.shape); ls=n2(sst(.10,.17,sk*.75+(y-622)/170.)*(1-rim)); ls=np.maximum(ls,n2(sst(.46,.52,fbm(P,30,4,33))*(1-rim))); scr=sst(.93,.98,1-np.abs(noise(p.v@rot('x',38),30,9)))*sst(.1,.4,noise(p.v,8,4)); ls=np.clip(np.maximum(ls,n2(1-rim)*scr*.7),0,1); p.col=lerp(p.col,CREAM*(.75+.4*fbm(p.v,26,4,12))[:,None],ls[:,None]); p.team=p.team*(1-ls); p.rough=lerp(p.rough,.85,ls); p.metal[:]=0
    i0=len(p.v)//2; p.col[i0:]=WOOD*(.62+.55*ridged(p.v[i0:]*[3,3,.25],22,4,5))[:,None]; p.team[i0:]=0; p.rough[i0:]=.85; p.mat='shield'; add(p)
    Q_=[(s,yy) for s in (1,-1) for yy in (330.,400.,470.,540.,600.)]; pts=[]; 
    for s,yy in Q_: f_=crv(A(yy),[259,300,380,460,540,610,660,684,690],[1.,1.,.99,.93,.76,.50,.25,.09,.03])[0]; pts.append(shield_at(A(s*(1-17/(f_*SHW))),A(yy),1.)[0])
    add(studs(np.array(pts),np.repeat(_n[None],len(pts),0),2.6,B,102,iron))
    for yy in (398.,478.): L=np.array([shield_at(A(q_),A(yy),-8-(9*(1-(q_/.7)**2)))[0] for q_ in (-.75,-.4,0.,.4,.75)]); add(leather(tube(L,6*K,160,16,flat=.35,up=(0,0,1),bone=B,name='strap'),103,1.5))
    for s in (1,-1): L=np.array([shield_at(A(s*lerp(-.62,.62,k)),A(lerp(500.,590.,k)),-7)[0] for k in np.linspace(0,1,8)]); add(leather(tube(L,5*K,160,14,flat=.35,up=_n,bone=B,name='strap'),105,1.4))
def sword(c,a,flat):
    """a: direction of the blade, flat: normal of the blade's flat side"""
    B='itemR'; a=nrm(A(*a)); f=nrm(A(*flat)-a*(A(*flat)@a)); e=np.cross(a,f); W=lambda l,s,h:c+a*np.asarray(l)[...,None]+e*np.asarray(s)[...,None]+f*np.asarray(h)[...,None]
    l,t=grid(900,140,0,1,0,2*np.pi); x=lerp(.070,.90,l); w=.0300*crv(l,[0,.06,.85,.93,1],[1.0,1.,.90,.80,.02]); cs=np.cos(t); s=w*np.sign(cs)*np.abs(cs); h=.0095*(1-np.abs(cs))*np.sign(np.sin(t))*crv(l,[0,.8,1],[1,.85,.2])*(1-.6*g_(s,.006)*sst(.62,.50,l)); p=Part(W(x,s,h).reshape(-1,3),grid_f(*l.shape,False,False),A(.5,.5,.5),.3,1.,bone=B,name='blade').orient(); add(steel(p,120,.7,1.15,.9))
    z=np.linspace(-.080,.080,11); q=tube([W(.060+.016*(abs(k)/.08)**2.2,k,0.) for k in z],[.010,.0105,.0095,.009,.0105,.013,.0105,.009,.0095,.0105,.010],220,30,up=f,bone=B,name='guard'); add(st(q,121,1.15)); add(leather(tube([W(-.075,0.,0.),W(.052,0.,0.)],.0145,200,40,up=f,bone=B,name='grip',disp=lambda t,a:.0016*np.abs(np.sin(t*np.pi*11+a/2))**.6),122,1.8)); u,v=grid(90,60,0,2*np.pi,0,np.pi,wrap=True); r=.0225; P=W(-.092,0.,0.)+(a*np.cos(v)[...,None]+e*(np.sin(v)*np.cos(u))[...,None]+f*.7*(np.sin(v)*np.sin(u))[...,None])*r; add(st(sheet(P,.004,wu=True,c=W(-.092,0.,0.),bone=B,name='guard'),123,1.1))
GAME=False
def fit(P):
    """last correction after measuring the outline against the sheet (sil.py): back and skirt slimmer in depth, legs a little further forward and inward"""
    cx=px(665,0,0)[0]
    for p in P:
        if p.name in('helm','beak','inner','blade','guard','grip','shield') or str(p.bone).startswith(('hand','fore','item','head')): continue
        x,y,z=p.v[:,0].copy(),p.v[:,1].copy(),p.v[:,2]; up=sst(.60,.66,z); leg=1-up
        kb=1-(.09*sst(1.62,1.45,z))*up; kf=1-(.08*sst(1.12,.95,z))*up; X=x-cx; X=np.where(X<0,X*kb,X*kf)
        p.v=np.column_stack([cx+X+.021*leg,y*(1-.035*leg),z])
def make(q=1.,only=None,sheetpose=False):
    """sheetpose: only what the sheet shows (no shield, no sword)"""
    ek.Q=q; parts.clear(); L=[collar,tunic,mantle,panels,scales,helmet,shoulder,arm,belt,leg]+([] if sheetpose else [shield])
    for f in L:
        if only is None or f.__name__ in only: f()
    if only is None or 'fist' in only:
        for s,b in ((1,'handL'),(-1,'handR')): add(fist(FI*[1,s,1],SWA if s<0 else (.85,-.45,.1),(WR-FI)*[1,s,1],(0,s,0),b,130+s,1.10))
    if not sheetpose and (only is None or 'sword' in only): sword(FI*[1,-1,1],SWA,(.55,.70,.45))
    fit(parts); return list(parts)
