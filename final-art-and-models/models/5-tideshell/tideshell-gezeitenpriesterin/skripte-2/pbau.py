"""python pbau.py [nur] : Gezeitenpriesterin: Gelenke, Bewegungen, Spielnetz (Meter, Z oben, Blick +X)"""
import sys,os,math,pickle,numpy as np
import kit,egame,prist as Z
from scipy.spatial import cKDTree
from ek import *; from kit import Rig,Pose,yaw,pitch,roll,keys,V
KS,GY,P3=Z.KS,Z.GY,Z.P3
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    _s=Z.QQ; Z.parts.clear(); Z.haende(); GRIFF=Z.at_y(338); WR=P3(*Z.ARM['R'][-1]); WL=P3(*Z.ARM['L'][-1]); Z.parts.clear()
SX_=Z.SAX; C_=P3(97,-133,80)
HU=1.
SKF=[('FL',45),('FR',-45),('BL',135),('BR',-135)]
def rig():
    B={'root':(None,(0,0,0)),'hips':('root',P3(0,0,425)),'spine':('hips',P3(-4,0,385)),'chest':('spine',P3(-6,0,335)),'neck':('chest',P3(8,0,266)),'head':('neck',P3(12,0,228)),'slab':('chest',P3(-70,0,330)),'hairL':('chest',P3(26,44,250)),'hairR':('chest',P3(26,-44,250)),'hairB':('chest',P3(-48,0,250))}
    for n,s in(('L',1),('R',-1)):
        B['pad'+n]=('chest',P3(-3,s*56,276)); B['arm'+n]=('chest',P3(-4,s*60,290)); W=WL if n=='L' else WR; el=P3(14,s*106,377) if n=='L' else P3(2,-110,392)
        B['fore'+n]=('arm'+n,el); B['hand'+n]=('fore'+n,W); B['slv'+n]=('fore'+n,P3(36,133,440) if n=='L' else lerp(el,W,.55))
        B['thigh'+n]=('hips',P3(0,s*36,440)); B['shin'+n]=('thigh'+n,P3(14,s*50,645)); B['foot'+n]=('shin'+n,P3(4,s*62,852))
    B['staff']=('handR',GRIFF); B['wasser']=('staff',Z.STAB[1]*0+P3(118,-145,92)*0+np.array([.29042,-.31738,1.89196]))
    for n,a in SKF: c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); B['skA'+n]=('hips',P3(60*c,72*s,440)); B['skB'+n]=('skA'+n,P3(78*c,100*s,640))
    return Rig({b:(p,tuple(np.asarray(h,float))) for b,(p,h) in B.items()})
R=rig(); IX={n:i for i,n in enumerate(R.names)}; H0=R.head
kit.CLIPS={}; f=0
for c,n in(('idle',64),('walk',26),('ready',48),('attack',30),('attack2',34),('cast',40),('hit1',14),('death',44),('awe',90),('panic',22),('brace',60),('swept',60),('swept2',70),('cheer',60)): kit.CLIPS[c]=(f,n); f+=n
kit.FRAMES=f; LOOP=('idle','walk','ready','awe','panic','brace','swept','swept2','cheer')
S_,DU=.62,.60; SP,DP=.82,.52; LS=float(np.linalg.norm(GRIFF-Z.STAB[0]))
I3=np.eye(3)
def gang(u,S,duty,h):
    u%=1
    if u<duty: return S*(.5-u/duty),0.
    v=(u-duty)/(1-duty); return S*(-.5+v*v*(3-2*v)),h*math.sin(math.pi*v)
class Moves:
    stride=S_
    def __init__(s,rig): s.rig=rig
    def legs(s,p,off=None,free=None):
        fx={}
        for n,sg in(('L',1),('R',-1)):
            o=(off or {}).get(n,(0,0,0)); fp=(off or {}).get(n+'p',0)
            t=H0['foot'+n]+np.array(o,float)[:3]+V(0,0,math.sin(math.radians(abs(fp)))*(.15 if fp>0 else .10)); p.reach('thigh'+n,'shin'+n,'foot'+n,t,V(1,.15*sg,.1),pitch(fp)); fx[n]=o[0]
        return fx
    def rock(s,p,fL=0,fR=0,out=0,swing=0,side=0,out2=None):
        """Rockbahnen: folgen den Fuessen (Meter), out = Aufweiten (Grad), swing = nach hinten wehen; heben die Neigung der Huefte auf"""
        Rh,_=p.world('hips'); s.skirt=1
        for n,a in SKF:
            ff=fL if n[1]=='L' else fR; c,q=math.cos(math.radians(a)),math.sin(math.radians(a)); k=max(ff,0) if n[0]=='F' else max(-ff,0); A_=(56*k if n[0]=='F' else -56*k)+swing*(.35 if n[0]=='F' else 1.); o=out
            ax=np.array([-q,c,0]); b=A_*c*0
            p.R['skA'+n]=rot(ax,-0+(-o))@pitch(-A_*.8)@roll(side); p.R['skB'+n]=rot(ax,-(o if out2 is None else out2))@pitch(-A_*.35)
    def huelle(s,p):
        """Rock weicht den Beinen aus: jede Bahn wird mindestens so weit gehoben wie Oberschenkel und Knie, unten faellt sie wieder"""
        Rh,_=p.world('hips'); f={}
        for n in 'LR':
            k=Rh.T@(p.world('shin'+n)[1]-p.world('thigh'+n)[1]); k0=H0['shin'+n]-H0['thigh'+n]; f[n]=k,k0
        for n,a in SKF:
            c,q=math.cos(math.radians(a)),math.sin(math.radians(a)); u=np.array([c,q,0]); g=0.
            for m,w in((n[1],1.),('LR'[n[1]=='L'],.62)):
                k,k0=f[m]; u1=np.array([1. if n[0]=='F' else -1.,0,0]); d=lambda x:math.degrees(math.atan2(x@u1,max(-x[2],1e-3))); g=max(g,w*(d(k)-d(k0))+HU)
                if m==n[1]: e=np.array([0,1. if m=='L' else -1.,0]); d2=lambda x:math.degrees(math.atan2(x@e,max(-x[2],1e-3))); seite=max(d2(k)-d2(k0),0)
            if g<=HU and seite<1: continue
            v=p.R['skA'+n]@np.array([0,0,-1.]); sx=1. if n[0]=='F' else -1.; ist=math.degrees(math.atan2(v[0]*sx,-v[2])); mehr=min(max(g*.95-ist,0),60)*(1-s.liegen)
            if mehr>0: p.R['skA'+n]=pitch(-sx*mehr)@p.R['skA'+n]; p.R['skB'+n]=pitch(sx*mehr*.85)@p.R['skB'+n]
            sy=1. if n[1]=='L' else -1.; ist=math.degrees(math.atan2(v[1]*sy,-v[2])); m2=min(max(seite*.8-ist,0),40)*(1-s.liegen)
            if m2>0: p.R['skA'+n]=roll(sy*m2)@p.R['skA'+n]
    def koerper(s,p,lean=0,twist=0,side=0,head=(0,0,0),hair=0):
        p.turn('spine',pitch(lean*.5),yaw(twist*.45),roll(side*.5)); p.turn('chest',pitch(lean*.5),yaw(twist*.55),roll(side*.5)); p.turn('neck',pitch(-lean*.3+head[0]*.4),yaw(-twist*.4+head[1]*.4),roll(head[2]*.4)); p.turn('head',pitch(-lean*.3+head[0]*.6),yaw(-twist*.4+head[1]*.6),roll(head[2]*.6))
        for b in('hairL','hairR'): p.turn(b,pitch(-lean*.5+hair))
        p.turn('hairB',pitch(hair*.4))
    def rechts(s,p,hand=(0,0,0),Rs=I3,body=0.,bend=(-.5,-.8,-.25)):
        """Hand am Stab. body 0: Ziel steht in der Welt (Stab auf dem Boden), 1: Ziel haengt am Brustkorb"""
        g=GRIFF+np.array(hand,float); gb=p.point('chest',tuple(g)); Rc,_=p.world('chest'); g=lerp(g,gb,body); t=g+Rs@(H0['handR']-GRIFF); p.reach('armR','foreR','handR',t,(Rc if body>.5 else I3)@V(*bend),Rs); s.slv(p,'R')
    def links(s,p,hand=(0,0,0),Rl=I3,body=1.,bend=(-.55,.8,-.3)):
        g=H0['handL']+np.array(hand,float); Rc,_=p.world('chest'); g=lerp(g,p.point('chest',tuple(g)),body); p.reach('armL','foreL','handL',g,(Rc if body>.5 else I3)@V(*bend),Rl if body<.5 else Rc@Rl); s.slv(p,'L')
    def slv(s,p,n):
        Rf,_=p.world('fore'+n); d=Rf@nrm(H0['hand'+n]-H0['fore'+n]); a=math.degrees(math.atan2(d[1],d[0])); d0=nrm(H0['hand'+n]-H0['fore'+n]); a0=math.degrees(math.atan2(d0[1],d0[0])); da=(a-a0+180)%360-180; W=yaw(da*.8)@pitch(s.sw); q=s.haeng; W=blend(Rf,W,q); W=blend(W,roll(82 if n=='L' else -82)@yaw(da),s.liegen) if s.liegen else W; p.R['slv'+n]=Rf.T@W
        k=.35; Ra=p.R['arm'+n]; p.R['pad'+n]=blend(I3,Ra,k)
    def frame(s,c,t):
        p=Pose(s.rig); ph=2*math.pi*t; w=math.sin(ph); w2=math.sin(ph+1.1); s.sw=0; s.haeng=.92; s.skirt=0; s.liegen=0
        sh=lambda x=0,y=0,z=0:p.shift('hips',x=x,y=y,z=z); p.turn('wasser',yaw(7*w),pitch(6*math.sin(ph*2+1)*.6),roll(5*w2)); p.shift('wasser',z=.004*math.sin(2*ph))
        if c=='idle': sh(z=-.012+.006*w,y=.006*w2); s.koerper(p,lean=1.2*w,twist=1.5*w2,head=(1.5*w2,12*math.sin(ph)*abs(math.sin(ph/2)),0),hair=1.2*w2); s.legs(p); s.sw=2*w2; s.rock(p,swing=1.5*w2,side=.8*w); s.rechts(p); s.links(p,(0,.01*w,.012*w2),pitch(3*w))
        elif c=='ready': sh(x=-.03,z=-.05+.008*w); s.koerper(p,lean=8+1.2*w,twist=-6,head=(-2,4,0),hair=1.5*w2); o={'L':(.13,.02,0),'R':(-.13,-.02,0)}; s.legs(p,o); s.sw=2*w2; s.rock(p,.13,-.13,out=2,swing=1.5*w2); s.rechts(p,(.05,0,.01)); s.links(p,(.10+.01*w,.02,.20+.015*w2),pitch(-38+4*w))
        elif c in('walk','panic'):
            pn=c=='panic'; S,D,h=(.98,.46,.17) if pn else (S_,DU,.085); oL,oR=gang(t,S,D,h),gang(t+.5,S,D,h); b=math.cos(2*ph+(.6 if pn else .2)); sh(z=(-.075 if pn else -.035)-.018*b,y=.018*math.cos(ph)*1); pt=lambda u:float(keys(u%1,(0,-14),(.12,0),(D-.12,0),(D,26),(D+.18,30),(.92,-14),(1,-14)))
            p.turn('hips',yaw(-5*math.cos(ph)*1),roll(1.5*math.cos(ph))); lk=keys(t,(0,0),(1,0)); s.koerper(p,lean=(17 if pn else 5)+1.5*b,twist=8*math.cos(ph),side=-1.2*math.cos(ph),head=(-4 if pn else 0,(16*math.sin(ph) if pn else 0),0),hair=(9 if pn else 3)+3*math.sin(2*ph))
            s.legs(p,{'L':(oL[0],0,oL[1]),'R':(oR[0],0,oR[1]),'Lp':pt(t)*(1.2 if pn else .8),'Rp':pt(t+.5)*(1.2 if pn else .8)}); s.sw=(16 if pn else 6)+5*math.sin(ph); s.rock(p,oL[0]*1.05,oR[0]*1.05,out=3 if pn else 1.5,swing=(13 if pn else 5)+3*math.sin(2*ph),side=2*math.sin(ph))
            if pn: s.rechts(p,(-.06+.05*w,.03,.16+.03*b),roll(9)@pitch(16+5*w),body=1,bend=(-.7,-.7,-.2)); s.links(p,(-.10+.17*math.cos(ph+math.pi),-.02,.20+.05*w),pitch(-30))
            else: x,z=gang(t+.25,SP,DP,.10); hx=.24*x; a=math.degrees(math.asin((x-hx)/LS)); s.rechts(p,(hx+.02,.0,z+.035-LS*(1-math.cos(math.radians(a)))),pitch(-a)); s.links(p,(.10*math.cos(ph+math.pi)-.04,-.05,-.01+.012*b),pitch(9*math.cos(ph)+6))
        elif c=='attack':      # Stab hebt an, Muschel stoesst vor, linke Hand schiebt die Welle
            a=float(keys(t,(0,0),(.30,-1),(.46,1),(.62,.8),(1,0))); r=max(a,0); z=max(-a,0); sh(x=.10*r-.06*z,z=-.04*abs(a)); o={'L':(.20*r,.02*r,0),'R':(-.10*abs(a),0,0)}; p.turn('hips',yaw(-8*z+10*r)); s.koerper(p,lean=15*r-7*z,twist=20*r-14*z,head=(-4*r,-4*r,0),hair=-9*a); s.legs(p,o); s.sw=-14*a; s.rock(p,.20*r,-.10*abs(a),out=2*r,swing=-6*a)
            s.rechts(p,(.13*r-.12*z,.02*r,.12*z+.20*r),pitch(48*r-20*z)@roll(4*r)); s.links(p,(.24*r-.14*z,-.10*r,.44*r+.18*z),pitch(-85*r-30*z),bend=(-.4,.8,-.5))
        elif c=='attack2':     # Stab schwingt quer: flache Woge von rechts
            a=float(keys(t,(0,0),(.32,-1),(.50,1),(.66,.85),(1,0))); r=max(a,0); z=max(-a,0); sh(x=.06*r-.03*z,z=-.05*abs(a)); p.turn('hips',yaw(14*a)); s.koerper(p,lean=10*r,twist=30*a,head=(0,-16*a,0),hair=-5*a); s.legs(p,{'L':(-.06*r+.08*z,.03,0),'R':(.12*r-.12*z,-.02,0)}); s.sw=0; s.rock(p,-.06*r+.08*z,.12*r-.12*z,out=2*abs(a),side=7*a)
            s.rechts(p,(.12*r-.10*z,.16*r-.10*z,.17*abs(a)),yaw(42*r-24*z)@pitch(52*r+8*z)@roll(10*z)); s.links(p,(-.12*r+.12*z,.10*r-.10*z,.10*r+.22*z),pitch(-25*abs(a)))
        elif c=='cast':        # beide Arme hoch, Wasser steigt aus der linken Hand
            a=float(keys(t,(0,0),(.40,1),(.72,1),(1,0))); q=float(keys(t,(0,0),(.35,0),(.50,1),(.70,.8),(1,0))); sh(z=.012*a-.02*q,x=.02*q); s.koerper(p,lean=-8*a+5*q,twist=-5*a,head=(-9*a+4*q,6*a,0),hair=6*a+4*q); s.legs(p); s.sw=9*q*math.sin(9*t); s.rock(p,out=1.5*a+2*q,swing=3*math.sin(3*ph)*a)
            s.rechts(p,(.05*a,.0,.17*a-.10*q),pitch(-7*a+9*q)); s.links(p,(.19*a,.15*a,.50*a+.05*q),pitch(-112*a),bend=(-.35,.8,-.55)); p.turn('wasser',yaw(14*a)); p.shift('wasser',z=.02*a)
        elif c=='hit1': a=float(keys(t,(0,0),(.25,1),(1,0))); sh(x=-.06*a,z=-.03*a); s.koerper(p,lean=-12*a,twist=12*a,side=4*a,head=(12*a,-8*a,6*a),hair=8*a); s.legs(p,{'R':(-.10*a,0,0)}); s.sw=8*a; s.rock(p,0,-.10*a,swing=-5*a); s.rechts(p,(-.02*a,0,.0),pitch(-3*a)); s.links(p,(-.04*a,.06*a,.22*a),pitch(-30*a))
        elif c=='death':       # auf die Knie, dann vornueber; der Stab faellt neben sie
            k=float(keys(t,(0,0),(.10,.05),(.42,1),(1,1))); g=float(keys(t,(0,0),(.46,0),(.80,1),(.86,.97),(.92,1),(1,1))); zk=-.47; zf=.30-H0['hips'][2]; sh(x=.05*k+.42*g,z=lerp(zk*k,zf,g)+.10*math.sin(math.pi*g)); p.turn('hips',pitch(6*k*(1-g)+86*g)); s.koerper(p,lean=16*k*(1-g)+2*g,twist=-5*k*(1-g),head=(16*k*(1-g)-10*g,14*g,0),hair=-10*k*(1-g))
            Rh,_=p.world('hips'); kn={n:(p.point('foot'+n,H0['foot'+n])) for n in 'LR'}
            for n,sg in(('L',1),('R',-1)):
                kneel=np.array([H0['foot'+n][0]-.34,sg*.17,.22]); flat=p.point('hips',tuple(H0['foot'+n]+V(0,0,.03))); flat[2]=max(flat[2],.16); st=H0['foot'+n]; tg=lerp(lerp(st,kneel,k),flat,g); p.reach('thigh'+n,'shin'+n,'foot'+n,tg,V(1,.1*sg,-.35 if g>.3 else .1),pitch(72*k*(1-g)+80*g))
            s.liegen=g; aw=lerp(34*k,91.,g); s.rock(p,out=43*k*(1-g)+3*g,out2=30*k*(1-g)-2*g); [(p.turn('skA'+n,pitch(-13*g),yaw(0)),p.turn('skB'+n,pitch(-7*g))) for n in('BL','BR')]
            y1=.10*g; s.rechts(p,(lerp(.10*k,1.02,g),-.16*g,-LS*(1-math.cos(math.radians(aw)))+.105*g),yaw(-7*g)@pitch(aw)@roll(4*k*(1-g)),bend=(-.4,-.9,.1)); s.links(p,(lerp(.06*k,1.02,g),lerp(.05*k,.05,g),lerp(-.50*k,.075-H0['handL'][2],g)),pitch(-20*k*(1-g)-15*g),body=0,bend=(-.3,.95,.15))
        elif c=='awe': sh(x=-.05-.012*w,z=-.02+.006*w2); o={'R':(-.16,-.03,0),'L':(.03,.01,0)}; s.koerper(p,lean=-9-1.3*w,twist=6,head=(-13-1.5*w2,5*w,0),hair=5+2*w); s.legs(p,o); s.sw=3*w; s.rock(p,.03,-.16,out=1,swing=2*w); s.rechts(p,(.0,0,.02),pitch(-2)); s.links(p,(.17+.01*w,-.02,.44+.02*w2),pitch(-82+4*w),bend=(-.35,.8,-.5))
        elif c=='brace':       # kauert hinter dem Stab, stemmt ihn in den Boden
            z=.5*math.sin(11*ph)+.4*math.sin(17*ph+1); sh(x=-.10,z=-.26+.006*w+.002*z); p.turn('hips',pitch(10)); s.koerper(p,lean=26+.8*z,twist=-14,head=(10,8+z,0),hair=9+4*z); s.legs(p,{'L':(.20,.03,0),'R':(-.24,-.03,0),'Rp':18}); s.sw=16+5*z; s.rock(p,.20,-.24,out=5+2*w,out2=11+2*w2,swing=4+4*z); s.rechts(p,(.12,.10,.004),pitch(-5+.3*z)@roll(5)); s.links(p,(.13,-.44,.0),pitch(-15)@roll(40),body=0,bend=(-.5,.8,-.2))
        elif c in('swept','swept2'):
            b2=c=='swept2'; p.turn('hips',yaw((-22 if b2 else 16)*math.sin(ph+.6*b2)),(roll if b2 else pitch)(360*t+9*math.sin(ph)),(pitch if b2 else roll)(18*math.sin(ph+.8))); s.haeng=.25; s.sw=0
            s.koerper(p,lean=14*math.sin(ph+.4)+5,twist=16*w,side=14*math.sin(ph+1),head=(14*math.sin(ph-.7),12*w,8*w2),hair=24*math.sin(ph-.8))
            for n,sg,q in(('L',1,0),('R',-1,2.6)): p.turn('thigh'+n,pitch(-16+22*math.sin(ph+q)),roll(sg*7)); p.turn('shin'+n,pitch(34+22*math.sin(ph+q-.9))); p.turn('foot'+n,pitch(26))
            p.turn('armL',roll(38+26*math.sin(ph+1)),pitch(-20+30*math.sin(ph+2.2))); p.turn('foreL',pitch(-18+20*math.sin(ph+1.2))); p.turn('handL',pitch(16*math.sin(ph))); p.turn('armR',roll(-26-14*math.sin(ph+2)),pitch(-14+18*math.sin(ph+.6))); p.turn('foreR',pitch(10*math.sin(ph-.2)))
            for n in 'LR': p.turn('slv'+n,pitch(26*math.sin(ph-.9+(n=='R'))),roll((1 if n=='L' else -1)*(14+12*math.sin(ph))))
            for i,(n,a) in enumerate(SKF): cc,q=math.cos(math.radians(a)),math.sin(math.radians(a)); ax=np.array([-q,cc,0]); p.turn('skA'+n,rot(ax,-(9+13*math.sin(ph+i*1.6)))); p.turn('skB'+n,rot(ax,-(12+20*math.sin(ph+i*1.6-1))))
        elif c=='cheer':
            u=.5-.5*math.cos(ph); b=math.sin(4*ph)*u; sh(z=.010*u+.010*b-.01); s.koerper(p,lean=-6*u,twist=-6*u,head=(-8*u,0,0),hair=3*b); s.legs(p); s.sw=5*b; s.rock(p,out=2*u,swing=3*b); s.rechts(p,(.06*u,-.02*u,(.34+.035*math.sin(4*ph))*u),pitch(4*u)@roll(-6*u)); s.links(p,(-.02*u,.03*u,(.74+.02*b)*u),pitch(-140*u),bend=(-.35,.85,-.4))
        if s.skirt: s.huelle(p)
        return p
    def spread(s):
        p=Pose(s.rig); p.shift('slab',x=-1.2); p.shift('staff',y=-.9); p.shift('wasser',y=-.5)
        for n,sg in(('L',1),('R',-1)): p.shift('pad'+n,y=sg*.6,z=.7); p.shift('foot'+n,y=sg*.5); p.shift('hand'+n,x=.35)
        return p
def rot(ax,deg):
    ax=nrm(np.asarray(ax,float)); a=math.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
from scipy.spatial.transform import Rotation as _R
def blend(A_,B_,q): return A_@_R.from_rotvec(_R.from_matrix(A_.T@B_).as_rotvec()*q).as_matrix()
# ---- Gewichte nach Ort
yy=lambda P:GY-P[:,2]/KS
def w_rock(P):
    y=yy(P); a=np.arctan2(P[:,1]/72,P[:,0]/60); k=sst(418,500,y); b=sst(585,700,y); o={'hips':1-k}; g={n:np.clip(np.cos(a-math.radians(d)),0,1)**2 for n,d in SKF}
    for n,_ in SKF: o['skA'+n]=k*(1-b)*g[n]; o['skB'+n]=k*b*g[n]
    return o
def w_rumpf(P): y=yy(P); a=sst(345,322,y); c=sst(372,398,y); return {'chest':a,'hips':c,'spine':1-a-c}
def w_kragen(P): y=yy(P); a=sst(262,244,y); h=sst(236,214,y); return {'chest':1-a,'neck':a*(1-h),'head':a*h}
def w_haar(P):
    y=yy(P); k=sst(214,262,y); b=sst(6,-22,P[:,0]/KS); l=sst(-14,14,P[:,1]/KS); return {'head':1-k,'hairB':k*b,'hairL':k*(1-b)*l,'hairR':k*(1-b)*(1-l)}
_T={}
def w_aermel(p,n):
    v0=p.v.copy(); U=np.asarray(p.U); low=np.asarray(p.low); a,e,h=H0['arm'+n],H0['fore'+n],H0['hand'+n]
    d=nrm(nrm(h-e)+nrm(e-a)); hang=v0*1.; hang[:,2]+=low*170*KS; f=sst(-.07,.07,(hang-e)@d); w0=sst(.0,.13,U); s=sst(.14,.62,low)*f; s2=sst(.14,.62,low)*(1-f)*.0; W=np.stack([(1-w0),w0*(1-f),w0*f*(1-s),w0*f*s],1); T=cKDTree(v0[::3]); W3=W[::3]
    def fn(P): q=W3[T.query(P,workers=-1)[1]]; return {'chest':q[:,0],'arm'+n:q[:,1],'fore'+n:q[:,2],'slv'+n:q[:,3]}
    return fn
MAP=dict(water='wasser')
def special(p):
    b,n=str(p.bone),p.name
    if n=='aermel': return p.wf
    if b in('skirtF','skirtB') or n=='rock': return w_rock
    if n=='robe': return w_rumpf
    if n=='kragen': return w_kragen
    if b=='hairback': return lambda P:(lambda k,t:{'head':t,'slab':(1-t)*(1-k),'hairB':(1-t)*k})(sst(240,330,yy(P)),sst(-38,-24,P[:,0]/KS)*sst(200,180,yy(P)))
    if n in('haar','muschel'): return w_haar
    if n=='bein':
        q=b[-1]
        def f(P): y=yy(P); a=sst(625,665,y); c=sst(835,865,y); return {'thigh'+q:1-a,'shin'+q:a*(1-c),'foot'+q:c}
        return f
    if n=='stiefel':
        q=b[-1]
        def f(P): y=yy(P); c=sst(835,868,y); return {'shin'+q:1-c,'foot'+q:c}
        return f
    if b.startswith('leg'): return 'thigh'+b[-1]
    if b=='hair': return w_haar
    return b
def parts():
    P=pickle.load(open('gemalt.pkl','rb')); 
    for p in P:
        if p.name=='aermel': p.wf=w_aermel(p,str(p.bone)[-1])
        if str(p.bone).startswith('foot') and yy(p.v).min()>0: p.name='stiefel'
    return P
def ground():
    M=Moves(R)
    for c,(a,n) in kit.CLIPS.items():
        l=np.abs(M.frame(c,0).skin()-M.frame(c,1.).skin()).max(); e=[]
        for i in range(n):
            p=M.frame(c,i/(n-1)); q=p.point('staff',tuple(Z.STAB[0])); e.append((q[2],q[0]))
        print(c,'Stabfuss z %.3f..%.3f'%(min(x[0] for x in e),max(x[0] for x in e)),'Schleife %.4f'%l if c in LOOP else '')
KEEP=dict(gesicht=5.,auge=4.,iris=4.,hand=3.5,haut=1.2,haar=1.5,muschel=1.2,platte=1.7,kragen=1.3,schulter=1.6,fels=1.25,rock=.95,robe=.7,aermel=.85,gurt=1.2,seil=.8,tang=.42,franse=.4,stab=1.7,auster=1.8,wasser=1.6,stiefel=1.1,bein=.12,seepocke=.35,niete=.35,schnalle=1.1,band=1.1)
FARBE=dict(schulter=.58,auster=.56,platte=.66,fels=.76,haar=.62,muschel=.7,gesicht=.80,haut=.8,hand=.8,rock=1.35,aermel=1.35,robe=1.35,kragen=1.3,tang=1.5,seil=1.25,gurt=1.35,stab=1.15)    # Abgleich auf das Spiellicht
def bauteile():
    import red
    P=parts()
    for p in P:
        if p.name=='aermel': f0=p.wf
        if len(p.f)>12000:
            v0=p.v; v,f=red.reduce(p.v,p.f,max(12000,int(len(p.f)*(2 if p.f.shape[1]==4 else 1)*.42))); i=cKDTree(v0).query(v,workers=-1)[1]
            for a in('col','rough','metal','team','glow'): x=np.asarray(getattr(p,a)); setattr(p,a,x[i] if x.ndim and len(x)==len(v0) else x)
            p.v=v; p.f=f
    for p in P: p.col=np.clip(p.col*FARBE.get(p.name,1.),0,1)
    print('Flaechen',sum(len(p.f) for p in P),flush=True); return P
if __name__=='__main__':
    ground()
    if 'nur' in sys.argv: sys.exit()
    kit.SCALE=1.; kit.TEAM='#1c7f7b'; import yunfold; kit.unfold=yunfold.unfold; egame.unfold=yunfold.unfold
    egame.DENSITY.update(dict(gesicht=3.2,auge=3.,iris=3.,hand=1.8,haut=1.,haar=1.,muschel=1.,platte=1.5,kragen=1.1,schulter=1.2,fels=.95,rock=.75,robe=.55,aermel=.75,gurt=1.,seil=.7,tang=.45,franse=.4,stab=1.1,auster=1.3,wasser=1.3,stiefel=.8,bein=.15,seepocke=.5,niete=.5,schnalle=1.,band=1.))
    T=int(os.environ.get('TRIS','330000')); egame.export('Priester',lambda q:bauteile(),R,Moves(R),special,lambda p:KEEP.get(p.name,1.),tris=T,size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,fast='fast' in sys.argv,detail=lambda p:p.name in('seepocke','niete','franse','schnalle'),lods=(.40,.13,.04),out='/root/p/spiel_roh',gain=1.)
