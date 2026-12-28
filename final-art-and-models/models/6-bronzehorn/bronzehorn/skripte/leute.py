"""Joints, weights and movements that all Bronzehorn people share (24 fixed joints of SKELETT.md, then neck, capeC, capeL, capeR, braidL, braidR)"""
import math,numpy as np,kit
from kit import V,yaw,pitch,roll,keys,ease,Biped,Rig,Pose
from bk import K,A
LOOPS=dict(idle=60,idle2=60,walk=32,run=22,ready=48,ready2=48); ONCE=dict(attack=26,attack2=28,attack3=26,cast=30,hit1=14,hit2=14,hithard=22,block1=16,death=40,death2=40,victory=60)
o=0; kit.CLIPS.clear()
for n_,f_ in(*LOOPS.items(),*ONCE.items()): kit.CLIPS[n_]=(o,f_); o+=f_
kit.FRAMES=o
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def rig(J,hr,hl,um={}):
    """J: joint places in sheet pixels, right side mirrored; hr, hl: grip points"""
    B={'root':(None,(0,0,0)),'hips':('root',J['hips']*K),'spine':('hips',J['spine']*K),'chest':('spine',J['chest']*K),'head':('neck',J['head']*K),'jaw':('head',J['jaw']*K),'capeA':('chest',J['capeA']*K),'capeB':('capeA',J['capeB']*K),'skirtF':('hips',J['skirtF']*K),'skirtB':('hips',J['skirtB']*K)}; mir=lambda p,s:p*[1,s,1]*K
    for n,s in(('L',1),('R',-1)):
        for a,p in(('arm','chest'),('fore','arm'),('hand','fore')): B[a+n]=(p+n if p!='chest' else p,mir(J[a],s))
        B['item'+n]=('hand'+n,(hl if s>0 else hr)*K); B['thigh'+n]=('hips',mir(J['thigh'],s)); B['shin'+n]=('thigh'+n,mir(J['shin'],s)); B['foot'+n]=('shin'+n,mir(J['foot'],s))
    B['neck']=('chest',J['neck']*K); B['capeC']=('capeB',J['capeC']*K)
    for n,s in(('L',1),('R',-1)): B['cape'+n]=('chest',mir(J['capeS'],s))
    for n,s in(('L',1),('R',-1)): B['braid'+n]=('head',mir(J['braid'],s))
    B.update(um); return Rig(B)
class W:
    """weight functions; heights in sheet pixels taken from the joints J"""
    def __init__(s,J): s.J=J
    def torso(s,P):
        z=P[:,2]/K; J=s.J; h=1-st(J['hips'][2]+18,J['spine'][2]+28,z); c=st(J['spine'][2]+16,J['chest'][2]+30,z); return {'hips':h,'chest':c*(1-h),'spine':(1-c)*(1-h)}
    def mantel(s,P):
        z=P[:,2]/K; y=P[:,1]/K; J=s.J; sy=J['arm'][1]; x=P[:,0]/K; a=.72*st(sy*.72,sy*1.35,np.abs(y))*st(J['arm'][2]+45,J['arm'][2]-60,z)*(1-.75*st(-55,-95,x)); b=.65*st(-50,-90,x)*st(J['capeA'][2]-30,J['capeB'][2]-60,z); b=b*(1-a); return {'armL':a*(y>0),'armR':a*(y<=0),'capeA':b,'chest':1-a-b}
    def lang(s,P):
        z=P[:,2]/K; y=P[:,1]/K; J=s.J; a=st(J['capeA'][2]+20,J['capeA'][2]-120,z); b=st(J['capeB'][2]+30,J['capeB'][2]-90,z); c=st(J['capeC'][2]+40,J['capeC'][2]-90,z); q=.75*st(.5,.95,np.abs(y)/(J['arm'][1]*1.45))*a; r=1-q; return {'capeL':q*(y>0),'capeR':q*(y<=0),'capeC':r*c,'capeB':r*(b-c).clip(0),'capeA':r*(a-b).clip(0),'chest':r*(1-a)}
    def rock(s,P):
        z=P[:,2]/K; x=P[:,0]/K; y=P[:,1]/K; J=s.J; a=st(J['hips'][2]+20,J['shin'][2]+25,z); wb=getattr(s,'weich',35); l=st(-wb,wb,y); f=st(-25,45,x); t=getattr(s,'zug',.80)*a*(.80+.20*f);
        if getattr(s,'neu',0):      # at most three joints anywhere: thighs plus the front or back flap; the back follows the thighs less, or it is pulled wide
            t=getattr(s,'zug',.80)*a*(s.neu+(1-s.neu)*f); u=(1-t)*st(0,.35,a); return {'thighL':t*l,'thighR':t*(1-l),'skirtF':u*f,'skirtB':u*(1-f),'hips':1-t-u}
        u=a*.17; return {'thighL':t*l,'thighR':t*(1-l),'skirtF':u*f,'skirtB':u*(1-f),'hips':1-t-u}
    def zunge(s,P): z=P[:,2]/K; a=st(s.J['hips'][2]+40,s.J['hips'][2]-70,z); return {'hips':1-a,'skirtF':a}
    def hose(s,n):
        def f(P): z=P[:,2]/K; J=s.J; k=st(J['shin'][2]+45,J['shin'][2]-45,z); h=st(J['thigh'][2]-45,J['thigh'][2]+20,z); return {'hips':h,'thigh'+n:(1-h)*(1-k),'shin'+n:(1-h)*k}
        return f
    def boot(s,n):
        def f(P): z=P[:,2]/K; a=st(s.J['foot'][2]+30,s.J['foot'][2]-8,z); return {'shin'+n:1-a,'foot'+n:a}
        return f
    def arm(s,n):
        def f(P): z=P[:,2]/K; J=s.J; e=st(J['fore'][2]+38,J['fore'][2]-38,z); t=.7*st(J['arm'][2]-10,J['arm'][2]+45,z); return {'chest':t,'arm'+n:(1-t)*(1-e),'fore'+n:(1-t)*e}
        return f
    def hand(s,n):
        def f(P): z=P[:,2]/K; a=st(s.J['hand'][2]+14,s.J['hand'][2]-8,z); return {'fore'+n:1-a,'hand'+n:a}
        return f
    def kopf(s,P): z=P[:,2]/K; J=s.J; a=st(J['neck'][2]-8,J['head'][2]+6,z); c=st(J['neck'][2]+12,J['neck'][2]-22,z); return {'head':a,'chest':c*(1-a),'neck':(1-a)*(1-c)}
    def haar(s,P): z=P[:,2]/K; J=s.J; a=np.maximum(st(J['neck'][2]+30,J['chest'][2]+10,z)*.85,.97*st(-40,-78,P[:,0]/K)); m=s.mantel(P); r={k:a*v for k,v in m.items()}; r['head']=(1-a)*.7; r['neck']=(1-a)*.3; return r     # what lies on the collar moves with the collar
    def zopf(s,P): z=P[:,2]/K; y=P[:,1]; J=s.J; a=st(J['braid'][2]+15,J['braid'][2]-60,z); return {'head':1-a,'braidL':a*(y>0),'braidR':a*(y<=0)}
class Kampf(Biped):
    """body carriage, walk, run, hits and deaths; the figure adds how it holds its weapon"""
    stride=.36; lift=.12; bounce=.028; crouch=.045; width=.02; cape0=2
    def off(s,n): return s.rig.head['item'+n]-s.rig.head['hand'+n]
    def grab(s,p,n,at,C,bend):
        """closes hand n around the point at; C turns the haft axis (+X) into the wanted direction"""
        p.reach('arm'+n,'fore'+n,'hand'+n,V(*at)-C@s.off(n),V(*bend),C)
    def tuch(s,p,a,b=0,c=0,side=0):
        p.turn('capeA',pitch(a)); p.turn('capeB',pitch(b)); p.turn('capeC',pitch(c)); p.turn('capeL',roll(side)); p.turn('capeR',roll(-side))
        for n in 'LR': p.turn('capeL' if n=='L' else 'capeR',pitch(a*.8+b*.4))
    def zoepfe(s,p,a): [p.turn('braid'+n,pitch(a)) for n in 'LR']
    def waffe(s,p,k,**q): raise NotImplementedError
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(34)),('armR',roll(-34)),('thighL',roll(7)),('thighR',roll(-7)),('skirtF',pitch(-22)),('skirtB',pitch(22)),('capeA',pitch(14)),('capeB',pitch(10)),('braidL',pitch(-14)),('braidR',pitch(-14)),('capeL',roll(12)),('capeR',roll(-12)))]; p.shift('itemL',y=.9,z=.6); p.shift('itemR',y=-.9,z=.3); return p
    def idle(s,p,t,v=0):
        w=math.sin(2*math.pi*t); c=math.cos(2*math.pi*t); p.shift('hips',z=-.022-.006*w,y=.012*c if v else 0); p.turn('hips',yaw(-6)); p.turn('spine',pitch(1)); p.turn('chest',pitch(1.5*w),yaw(3+(3*w if v else 0))); p.turn('neck',pitch(-1*w)); p.turn('head',yaw((26*math.sin(2*math.pi*t)*abs(w)**.5) if v else 4*c),pitch(2-w)); s.tuch(p,1.5+1.5*w,2*math.sin(2*math.pi*t-1),2*math.sin(2*math.pi*t-1.8),1+w); s.zoepfe(p,2*w); s.waffe(p,'idle',t=t,w=w); s.legs(p,(.06,.035,0),(-.08,-.03,0),0,0)
    def idle2(s,p,t): s.idle(p,t,1)
    def ready(s,p,t,v=0):
        w=math.sin(4*math.pi*t); c=math.cos(2*math.pi*t); p.shift('hips',z=-.085-.010*w-(.02 if v else 0),x=.02*c*(1+v)); p.turn('hips',yaw(-20)); p.turn('spine',pitch(7),yaw(-6)); p.turn('chest',yaw(-12),pitch(2+1.2*w)); p.turn('neck',yaw(12)); p.turn('head',yaw(24),pitch(-6)); s.tuch(p,5+2*w,4,3,2); p.turn('skirtF',pitch(-10)); s.zoepfe(p,-8+2*w); s.waffe(p,'ready',t=t,w=w,v=v); s.legs(p,(.24,.05,0),(-.22,-.06,0),0,8)
    def ready2(s,p,t): s.ready(p,t,1)
    def gang(s,p,t,S,run):
        a=2*math.pi*t; g=.42 if run else .55; lift=.20 if run else s.lift
        def foot(ph):
            x=ph%1
            if x<g: q=x/g; return V(S*(1-2*q),0,0),24*max(0,q-.65)/.35-14*max(0,.15-q)/.15
            q=(x-g)/(1-g); return V(S*(2*ease(q)-1),0,lift*math.sin(math.pi*q)),(55 if run else 32)*math.sin(math.pi*min(1,q*1.3))-14*ease(q)
        (fl,tl),(fr,tr)=foot(t),foot(t+.5); k=1.7 if run else 1.; p.shift('hips',z=-.05-(.05 if run else 0)-s.bounce*k*math.cos(2*a),y=.016*math.sin(a)); p.turn('hips',yaw(-7*k*math.cos(a)),roll(2.5*math.sin(a))); p.turn('spine',pitch(16 if run else 5)); p.turn('chest',yaw(11*k*math.cos(a)),pitch(2)); p.turn('neck',pitch(-6 if run else -2)); p.turn('head',yaw(-4*k*math.cos(a)),pitch(-10 if run else -4)); s.waffe(p,'run' if run else 'walk',t=t,w=math.cos(a)); s.tuch(p,(22 if run else 8)+4*math.cos(2*a),(10 if run else 5)+6*math.sin(2*a),6+8*math.sin(2*a-1),3+2*math.sin(2*a)); p.turn('skirtF',pitch(-(20 if run else 11)*abs(math.cos(a))-5)); p.turn('skirtB',pitch((22 if run else 13)*abs(math.cos(a))+5)); s.zoepfe(p,(14 if run else 6)+6*math.sin(2*a)); s.legs(p,fl,fr,tl,tr)
    def walk(s,p,t): s.gang(p,t,s.stride,False)
    def run(s,p,t): s.gang(p,t,s.stride*1.45,True)
    def hit(s,p,t,sd,k):
        q=float(keys(t,(0,0),(.22,1),(1,0))); s.ready(p,0); p.shift('hips',x=-.08*q*k,z=-.03*q*k); p.turn('chest',pitch(-14*q*k),yaw(sd*22*q*k)); p.turn('head',pitch(-12*q*k),yaw(sd*14*q)); s.tuch(p,-9*q*k,-6*q*k); s.zoepfe(p,-18*q*k)
    def hit1(s,p,t): s.hit(p,t,1,1)
    def hit2(s,p,t): s.hit(p,t,-1,1)
    def hithard(s,p,t): s.hit(p,t,1,1.9)
    def death(s,p,t,front=False):
        k=float(keys(t,(0,0),(.22,1),(1,1))); f=ease(min(1,max(0,(t-.12)/.55)))**1.5; hz=s.rig.head['hips'][2]; d=1 if front else -1; p.shift('hips',x=d*(.08*k+.42*f),z=-.14*k*(1-f)-(hz-(.20 if front else .17))*f); p.turn('hips',pitch(d*84*f),yaw(10*f)); p.turn('spine',pitch(d*(10*k*(1-f)+3*f))); p.turn('chest',pitch((-14 if not front else 16)*k*(1-f)+d*4*f)); p.turn('head',pitch(-16*k*(1-f)+(8 if front else 2)*f),yaw(28*f)); s.waffe(p,'death',t=t,w=0,f=f)
        for n,y in(('L',1),('R',-1)): p.turn('thigh'+n,pitch(-24*k*(1-f)-d*(-6)*f*(1 if y>0 else 2)),roll(y*9*f)); p.turn('shin'+n,pitch(44*k*(1-f)+(16 if y>0 else 5)*f)); p.turn('foot'+n,pitch(-20*k*(1-f)+(30 if front else 12)*f))
        s.tuch(p,(-16*k*(1-f)) if not front else 8*f,4*f*d,0,14*f); p.turn('skirtF',pitch(-6*f)); s.zoepfe(p,(20*f) if not front else 6*f)
    def death2(s,p,t): s.death(p,t,True)
    def victory(s,p,t): w=math.sin(4*math.pi*t); k=1; p.shift('hips',z=-.03+.018*w); p.turn('chest',pitch(-8+2*w)); p.turn('head',pitch(-12)); s.tuch(p,2+2*w,2); s.waffe(p,'victory',t=t,w=w); s.legs(p,(.06,.06,0),(-.06,-.06,0))
