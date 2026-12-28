"""python game.py [fast] : sculpt -> game mesh, textures, skeleton, movements (.fig for Unreal)."""
from ek import *
import sys,os,egame,numpy as np,foot,paint
from kit import *; import kit
from foot import EL,WR,SH,FI,SWA,px
import ek
kit.TEAM='#2c55b0'
m=lambda p:V(p[0],-p[1],p[2])
def rig():
    B={'root':(None,(0,0,0)),'hips':('root',px(660,0,420)),'spine':('hips',px(664,0,365)),'chest':('spine',px(662,0,300)),'head':('chest',px(662,0,160)),'jaw':('head',px(680,0,150)),'capeA':('chest',px(590,0,200)),'capeB':('capeA',px(575,0,350)),'skirtF':('hips',px(750,0,395)),'skirtB':('hips',px(598,0,395))}
    for n,q in (('L',lambda p:V(*p)),('R',m)):
        B['arm'+n]=('chest',q(SH)); B['fore'+n]=('arm'+n,q(EL)); B['hand'+n]=('fore'+n,q(WR)); B['item'+n]=('hand'+n,q(FI)); B['thigh'+n]=('hips',q(px(664,60,440))); B['shin'+n]=('thigh'+n,q(px(655,88,630))); B['foot'+n]=('shin'+n,q(px(640,119,846)))
    return Rig(B)
st=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
YS=lambda P:890-P[:,2]/foot.K
def special(p):
    n=p.bone[-1]; wf=getattr(p,'wf',None)
    if wf=='pad' and hasattr(p,'row'): a=(.50,.32,.17,.07)[p.row]; return lambda P:{'chest':0*P[:,2]+1-a,'arm'+n:0*P[:,2]+a}
    if wf=='pad':   # shoulders belong to the chest: they lie over both shoulders like a collar and only follow a raised arm a little
        lo,hi={'feather':(.30,.66),'plate':(.10,.26)}.get(p.name,(.10,.26)); return lambda P:(lambda a:{'chest':1-a,'arm'+n:a})(lo+(hi-lo)*st(1.68,1.36,P[:,2]))
    if wf=='ball': return 'arm'+n
    if wf=='padarm': return lambda P:(lambda a:{'chest':1-a,'arm'+n:a})(.70+.28*st(1.66,1.50,P[:,2]))
    if wf=='gusset': return lambda P:(lambda a:{'chest':1-a,'arm'+n:a})(st(.15,.235,np.abs(P[:,1])))
    if wf=='tas': return lambda P:(lambda a:{'hips':1-a,'thigh'+n:a})(.8*st(395,480,YS(P)))
    if p.name=='suit': return ['hips','thighL','thighR','shinL','shinR']
    if p.name=='sleeve': return ['arm'+n,'fore'+n]
    if p.name=='wrap': return ['thigh'+n,'shin'+n]
    if wf=='skirt': return lambda P:(lambda a,l:{'hips':1-a,'thighL':a*l,'thighR':a*(1-l)})(.72*st(400,600,YS(P)),np.clip(.5+P[:,1]/.18,0,1))
    if p.name=='mantle': return lambda P:(lambda a:{'chest':1-a,'capeA':a})(st(175,300,YS(P)))
    if p.name=='tunic': return lambda P:(lambda a,b:{'chest':1-a,'spine':a*(1-b),'hips':a*b})(st(275,322,YS(P)),st(306,338,YS(P)))
    if p.name=='tabard' or (p.name=='rivets' and p.bone in('skirtF','skirtB')): return lambda P:(lambda a,l:{'hips':1-a,p.bone:a*.45,'thighL':a*.55*l,'thighR':a*.55*(1-l)})(st(396,440,YS(P)),np.clip(.5+P[:,1]/.16,0,1))
    if p.name=='cuirass' and p.bone=='spine': return lambda P:(lambda a:{'chest':1-a,'spine':a})(st(305,350,YS(P)))
    return p.bone
KEEP={'gusset':.8,'helm':2.2,'hand':1.8,'beak':3.,'shield':.8,'blade':1.2,'guard':1.5,'inner':.12,'suit':.35,'tabard':1.2,'tunic':1.2,'feather':1.35,'scale':1.2,'sole':.4,'rivets':2.2,'boot':.9,'sleeve':1.,'vambrace':.35,'wrap':.8,'collar':.8,'pouch':1.}
keep=lambda p:KEEP.get(p.name,1.)
GAIN={'tunic':1.7,'mantle':1.7,'tabard':1.7,'shield':1.35,'feather':1.75,'scale':1.65,'plate':1.32,'sleeve':1.35,'collar':1.3,'boot':1.25,'cuff':1.25,'blade':1.3,'helm':.95}   # tuned in the browser scene at game size
LUM=np.array([.2126,.7152,.0722]); EARTH=hexc('#5b4938'); DUST=hexc('#8a7861'); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
CLOTH=('tunic','mantle','tabard')
def handmade(p):
    """last pass: material you could touch. Cloth: crumpled, coarse uneven weave, faded ridges, dust, mud at the hem. Steel: warmer, duller, brushed along its length, dirt in the hollows."""
    q=p.v; z=q[:,2]; lat=np.arctan2(q[:,1],q[:,0]-foot.px(665,0,0)[0])*.2; sd=sum(map(ord,p.name))
    if p.name in CLOTH or p.name=='sleeve':
        big=p.name!='sleeve'; r1=ridged(np.stack([lat*5+z*1.6,z*3.0-lat*2.2,q[:,0]*0+sd],-1),2.2,3,sd); r2=ridged(np.stack([lat*6-z*2.,z*5+lat*3,0*z+sd],-1),4.6,3,sd+1); h=.0042*(r1-.5)+.0020*(r2-.5) if big else .0014*(r2-.5)
        n=q-np.stack([0*z+foot.px(665,0,0)[0] if big else q[:,0]*0+foot.px(645,0,0)[0],0*z if big else np.sign(q[:,1])*foot.px(0,115,0)[1],z],-1); n=n/np.maximum(np.linalg.norm(n,axis=1),1e-4)[:,None]; fr=ss(0.,.05,np.abs(z-z.max())); p.v=q+n*(h*(.35+.65*fr))[:,None]
        a=noise(np.stack([lat*30,z*520,0*z],-1),1.,sd+2); b=noise(np.stack([lat*520,z*30,0*z],-1),1.,sd+3); wv=.5*(a+b); slub=noise(np.stack([lat*14,z*300,0*z+3],-1),1.,sd+4)
        c=fbm(q,5,4,sd+5); c2=fbm(q,17,4,sd+6); p.col=p.col*(1+.30*wv+.12*ss(.45,.8,slub)+.26*c+.14*c2+.55*(r1-.5)+.25*(r2-.5))[:,None].clip(.35)
        sp=ss(.52,.72,noise(q,95,sd+7)*.55+.55*noise(q,210,sd+8))*ss(-.35,.35,noise(q,7,sd+9)); wash=ss(.05,.55,fbm(q,9,5,sd+10)); hem=ss(.30,0.,z-z.min()+.10*fbm(q,14,4,sd+11)) if p.name!='tunic' else 0*z
        k=np.clip(.65*sp+.15*wash+.36*hem,0,.85); p.col=p.col*(1-k)[:,None]+np.where((sp>.4)[:,None],DUST,EARTH)*k[:,None]; p.team=p.team*(1-.97*k); p.rough=np.clip(p.rough*0+.93,0,1)
    elif p.mat=='steel' or p.name in ('feather','scale','plate','helm','blade','guard'):
        s=noise(np.stack([lat*330,z*9,q[:,0]*40],-1),1.,sd+2); s2=noise(np.stack([lat*120,z*5,q[:,0]*20],-1),1.,sd+3); c=fbm(q,16,5,sd+4); gr=ss(.05,.60,fbm(q,11,5,sd+5)+.25*s2); pit=ss(.5,.75,noise(q,170,sd+6))*ss(-.2,.4,noise(q,15,sd+7))
        k=.0 if p.name=='blade' else 1.; p.col=p.col*A3*(1+(.20*s+.16*s2+.20*c)*(.5+.5*k))[:,None].clip(.4); w=np.clip(.42*gr+.5*pit,0,.7)*k; w=w*(p.metal>.4); p.col=p.col*(1-w)[:,None]+hexc('#3d3025')*w[:,None]; p.rough=np.clip(p.rough+.07+.16*w+.05*s,.24,.95); p.metal=p.metal*(1-.45*w)
A3=np.array([1.05,1.0,.93])
def mantle_wide(P):
    """after the paint is on: spread the shoulder layers like a broad collar, so that they stay on top when the arms go forward (battle picture)"""
    for p in P:
        if getattr(p,'wf',None)!='pad': continue
        s=1. if p.bone[-1]=='L' else -1.; v=p.v*[1,s,1]; c=foot.px(645,78,196); d=v-c; f=p.name=='feather'; w=np.clip((1.70-v[:,2])/.30,0,1)*1.
        a=np.radians((20. if f else 7.)*(.35+.65*w)); y=d[:,1]*np.cos(a)-d[:,2]*np.sin(a); z=d[:,1]*np.sin(a)+d[:,2]*np.cos(a); d=np.column_stack([d[:,0]*(1.20 if f else 1.14),y*(1.12 if f else 1.08),z*(1.05 if f else 1.06)]); p.v=(c+d+[0,.004,.010 if f else .016])*[1,s,1]
def make(q):
    P=foot.make(q,None,True)
    if q>.31: paint.transfer(P)
    foot.parts.clear(); foot.shield(); foot.sword(FI*[1,-1,1],SWA,(.55,.70,.45)); P=P+list(foot.parts)
    for p in P:
        if p.name in ('feather','scale') and hasattr(p,'shade'):   # calm plates with dark gaps, so that single feathers can be told apart at game size
            l=np.log(np.maximum(p.col@np.array([.2126,.7152,.0722]),1e-4)); m=np.median(l); e=np.exp(m+np.clip(.40*(l-m),-.40,.30)-l); p.col=p.col*e[:,None]*(p.shade**1.1)[:,None]
        handmade(p)
        p.col=p.col*GAIN.get(p.name,1.)
    D=os.environ.get('GEMALT','')
    if D and q>.31: import gemalt; keep_={id(p):p.col.copy() for p in P if p.name in('suit','gusset')}; gemalt.project(P,D); [setattr(p,'col',keep_[id(p)]) for p in P if id(p) in keep_]; gemalt.finish(P)
    if os.environ.get('RUNDE','3')=='3': import gestalt; P=gestalt.fertig(P,'log' in sys.argv)
    else: mantle_wide(P)
    return P
AX=between(SWA,(1,0,0)); SF=yaw(-56)
import math
class Moves(Biped):
    """fighting like in the battle picture: wide stance, leaning in, shield in front of the body, wide swings. Three different ready poses."""
    stride=.40; crouch=.10; width=.035
    def hold(s,p,n,at,keep_,bend): p.reach('arm'+n,'fore'+n,'hand'+n,p.point('chest',at),p.world('chest')[0]@V(*bend),p.world('chest')[0]@keep_@(AX if n=='R' else SF))
    def rest(s,p,w): s.hold(p,'L',(.17,.40,1.02+.006*w),yaw(22),(-.6,1,-.2)); s.hold(p,'R',(.06,-.44,.97+.006*w),yaw(-16)@pitch(52),(-1,-.6,0))
    def stance(s,p,w): s.hold(p,'L',(.36,.24,1.17+.008*w),yaw(18),(-.3,1,-.7)); s.hold(p,'R',(.12,-.46,1.10+.008*w),yaw(20)@pitch(-36),(-1,-.8,-.3))
    def brace(s,p,t,low,hip,lean,turn,fx,bx,wy,L,R,cape=9):
        w=math.sin(4*math.pi*t); q=math.sin(2*math.pi*t); p.shift('hips',x=.02*q,y=.012*q,z=-low-.012*w); p.turn('hips',yaw(hip),pitch(lean*.25)); p.turn('spine',pitch(lean*.45)); p.turn('chest',yaw(turn+1.5*q),pitch(lean*.3+1.2*w)); p.turn('head',pitch(-lean*.75),yaw(-(hip+turn)*.85)); p.turn('capeA',pitch(cape+3*w)); p.turn('capeB',pitch(6+5*math.sin(4*math.pi*t-1)))
        s.hold(p,'L',(L[0],L[1],L[2]+.008*w),L[3],(-.3,1,-.7)); s.hold(p,'R',(R[0],R[1],R[2]+.010*w),R[3],R[4]); s.legs(p,(fx,wy,0),(bx,-wy,0),0,10)
    def ready(s,p,t): s.brace(p,t,.150,-14,24,-12,.24,-.27,.05,(.37,.22,1.17,yaw(22)),(.08,-.47,1.08,yaw(24)@pitch(-34),(-1,-.8,-.3)))
    def ready2(s,p,t): s.brace(p,t,.165,-20,20,-20,.28,-.30,.07,(.36,.24,1.10,yaw(36)),(-.02,-.42,1.60,yaw(26)@pitch(-118),(-.6,-1,.1)),12)
    def ready3(s,p,t): s.brace(p,t,.200,-8,32,-8,.30,-.24,.09,(.40,.14,1.27,yaw(16)),(.02,-.50,1.00,yaw(12)@pitch(-12),(-1,-.7,.1)),16)
    def walk(s,p,t):
        Biped.walk(s,p,t); p.turn('spine',pitch(7)); p.turn('head',pitch(-6))
    def attack(s,p,t,second=False):
        d=-1 if second else 1; K_=lambda *a:keys(t,*a); p.shift('hips',x=K_((0,0),(.28,-.09),(.45,.20),(.65,.18),(1,0)),z=-.150-K_((0,0),(.28,-.02),(.45,.08),(.62,.08),(1,0)))
        p.turn('hips',yaw(K_((0,-14),(.28,-14-14*d),(.45,-14+30*d),(.62,-14+28*d),(1,-14)))); p.turn('spine',pitch(K_((0,12),(.28,-4),(.45,28),(.62,26),(1,12)))); p.turn('chest',yaw(K_((0,-12),(.28,-12-36*d),(.45,-12+44*d),(.62,-12+38*d),(1,-12)))); p.turn('head',yaw(K_((0,22),(.28,22+38*d),(.45,22-52*d),(.62,22-46*d),(1,22))),pitch(-K_((0,14),(.28,4),(.45,20),(1,14))))
        p.turn('capeA',pitch(K_((0,9),(.3,0),(.55,24),(1,9)))); p.turn('capeB',pitch(K_((0,6),(.62,20),(1,6)))); s.strike(p,t,second)
        s.legs(p,(.24+K_((0,0),(.25,0),(.45,.16),(.8,.16),(1,0)),.05,K_((0,0),(.33,.08),(.45,0),(1,0))),(-.27,-.05,0),0,K_((0,10),(.45,34),(1,10)))
    def attack2(s,p,t): s.attack(p,t,True)
    def spell(s,p,t): s.hold(p,'R',keys(t,(0,(.12,-.46,1.10)),(.4,(.16,-.38,1.88)),(.7,(.18,-.38,1.90)),(1,(.12,-.46,1.10))),pitch(keys(t,(0,-36),(.4,-84),(.7,-84),(1,-36))),(-.4,-1,-.2))
    def strike(s,p,t,second):
        A_=(.08,-.47,1.08)
        if second: at=keys(t,(0,A_),(.28,(-.02,-.56,1.30)),(.45,(.58,-.16,1.22)),(.62,(.50,.04,1.18)),(1,A_)); R=yaw(keys(t,(0,24),(.28,-85),(.45,14),(.62,62),(1,24)))@pitch(keys(t,(0,-34),(.28,-14),(.45,4),(1,-34)))
        else: at=keys(t,(0,A_),(.28,(-.06,-.44,1.74)),(.45,(.56,-.18,1.16)),(.62,(.48,-.06,.96)),(1,A_)); R=yaw(keys(t,(0,24),(.45,8),(1,24)))@pitch(keys(t,(0,-34),(.28,-140),(.45,18),(.62,50),(1,-34)))
        s.hold(p,'R',at,R,(-.6,-1,.1)); s.hold(p,'L',keys(t,(0,(.37,.22,1.17)),(.4,(.16,.42,1.14)),(1,(.37,.22,1.17))),yaw(22),(-.3,1,-.7))
kit.CLIPS.update(ready2=(192,32),ready3=(224,32)); kit.FRAMES=256   # two more ready poses behind the known seven
if __name__=='__main__':
    fast='fast' in sys.argv; egame.DENSITY.update({'mantle':1.,'helm':1.5,'beak':1.5,'shield':1.,'plate':1.05,'feather':1.05,'scale':.8,'suit':.35,'inner':.1,'boot':.8,'sole':.35,'sleeve':.75,'wrap':.7,'tabard':1.05,'tunic':1.1,'collar':.7,'vambrace':.4}); r=rig(); Q=float(os.environ.get('QH','.6')); egame.export('Footman',make,r,Moves(r),special,keep,tris=int(os.environ.get('TRIS','320000')),size=int(os.environ.get('SIZE','4096')),qh=Q,ql=.3,fast=fast,detail=lambda p:False,lods=(.30,.10,.026),out=os.environ.get('OUTD','/root/w/out'),gain=1.0)
