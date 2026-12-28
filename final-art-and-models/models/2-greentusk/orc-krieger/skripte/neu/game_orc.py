"""python game_orc.py [fast]: sculpt parts -> game mesh, textures, skeleton with 30 joints, trial movements"""
import sys,os,math,copy,numpy as np,egame,kit,orc
from ek import *; from orc import J,K; from kit import V,yaw,pitch,roll,keys,Biped,Rig,Pose
def rig():
    j={k:v*K for k,v in J.items()}; mir=lambda p,s:p*[1,s,1]
    hr,hl=orc.gripR()*K,orc.gripL()*K
    B={'root':(None,(0,0,0)),'hips':('root',j['hips']),'spine':('hips',j['spine']),'chest':('spine',j['chest']),'head':('neck',j['head']),'jaw':('head',j['jaw']),'capeA':('chest',orc.pc(800,0,215)*K),'capeB':('capeA',orc.pc(868,0,345)*K),'skirtF':('hips',orc.pc(690,0,540)*K),'skirtB':('hips',orc.pc(845,0,515)*K)}
    for n in 'LR':
        s=1 if n=='L' else -1; B['arm'+n]=('chest',j['arm'+n]); B['fore'+n]=('arm'+n,j['fore'+n]); B['hand'+n]=('fore'+n,j['hand'+n]); B['item'+n]=('hand'+n,hl if n=='L' else hr); B['thigh'+n]=('hips',mir(j['thigh'],s)); B['shin'+n]=('thigh'+n,mir(j['shin'],s)); B['foot'+n]=('shin'+n,mir(j['foot'],s))
    B['neck']=('chest',j['neck'])
    for n in 'LR': B['toes'+n]=('foot'+n,mir(j['toes'],1 if n=='L' else -1))
    for n in 'LR': B['claw'+n]=('hand'+n,j['claw'+n])
    B['belly']=('spine',j['belly']); return Rig(B)
R=rig()
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1))
def seg(P,S,p=5,soft=.012):
    o={}
    for b,(a,c) in S.items(): d=c-a; t=np.clip((P-a)@d/max(d@d,1e-9),0,1); o[b]=1/(np.linalg.norm(P-a-t[:,None]*d,axis=1)+soft)**p
    return o
H=R.head; mid=lambda *b:sum(H[x] for x in b)/len(b)
def neckw(P): 
    p=745-P[:,0]/K; h=1-st(556,600,p); c=st(618,690,p); n=np.clip(1-h-c,0,1); return {'head':h,'neck':n,'chest':c}
def w_body(P):
    z=P[:,2]/K; p=745-P[:,0]/K; r=805-z; up=1-st(492,560,r); leg={}
    tor={'chest':1-st(405,462,r),'hips':st(488,530,r)}; tor['spine']=np.clip(1-tor['chest']-tor['hips'],0,1); b=.55*tor['spine']*(1-st(640,700,p)); tor['spine']=tor['spine']-b; tor['belly']=b
    nk=neckw(P); f=(1-st(420,440,r)); f=f*(p<700); nn=(nk['neck']+nk['head'])*f; tor={k:v*(1-nn) for k,v in tor.items()}; tor['neck']=nn
    y=P[:,1]; o={k:v*up for k,v in tor.items()}
    side=st(-.05,.05,y); ankle=st(712,748,r); knee=st(612,668,r); toe=st(748,728,p)*(r>745); toe=(1-st(722,752,p))*(r>745)
    hipb=(1-st(505,590,r)); lw=1-up
    for n,s in(('L',side),('R',1-side)):
        a=lw*s; o['hips']=o['hips']+a*hipb; q=a*(1-hipb); o['thigh'+n]=q*(1-knee); o['shin'+n]=q*knee*(1-ankle); o['foot'+n]=q*knee*ankle*(1-toe); o['toes'+n]=q*knee*ankle*toe
    return o
def w_arm(n):
    s=1 if n=='L' else -1
    def f(P):
        z=P[:,2]; e=st(H['fore'+n][2]+.09,H['fore'+n][2]-.09,-z*-1) if False else st(-(H['fore'+n][2]+.10),-(H['fore'+n][2]-.10),-z); h=st(-(H['hand'+n][2]+.05),-(H['hand'+n][2]-.05),-z); top=st(H['arm'+n][2]-.02,H['arm'+n][2]+.16,z)*.6
        kx=H['claw'+n]; th=(P[:,0]-H['hand'+n][0]>.095)&(s*(P[:,1]-H['hand'+n][1])<.0); c=st(-(kx[2]+.02),-(kx[2]-.035),-z)*np.where(th,.25,1.)
        return {'chest':top,'arm'+n:(1-e)*(1-top),'fore'+n:e*(1-h),'hand'+n:h*(1-c),'claw'+n:h*c}
    return f
def w_cape(P):
    y=np.abs(P[:,1])/K; p=745-P[:,0]/K; r=805-P[:,2]/K; a=.72*st(92,165,y)*st(250,350,r); back=st(770,850,p)*(1-a/.72*.8); cb=back*st(330,430,r)*.8; ca=back*st(200,300,r)*.9-cb*.9; ca=np.clip(ca,0,1); L=P[:,1]>0; nk=.6*(1-st(585,640,p))*(1-st(330,390,r))*(1-a)
    return {'armL':a*L,'armR':a*~L,'capeA':ca,'capeB':cb,'neck':nk,'chest':np.clip(1-a-ca-cb-nk,0,1)}
def w_loin(b):
    def f(P): r=805-P[:,2]/K; a=st(530,590,r); l=np.clip(.5+P[:,1]/.18,0,1); return {'hips':1-a,b:a*.5,'thighL':a*.5*l,'thighR':a*.5*(1-l)}
    return f
def w_jaw(P): r=805-P[:,2]/K; p=745-P[:,0]/K; j=st(374+0*r,384,r)*(1-st(520,556,p)); n=neckw(P); return {'jaw':j,'head':(1-j)*n['head'],'neck':(1-j)*n['neck'],'chest':(1-j)*n['chest']}
def special(p):
    if getattr(p,'fertig',False) and p.name=='head': import neukopf3; return neukopf3.gewicht
    if p.name=='body': return w_body
    if p.name in('arm','fur'): return w_arm(p.bone[-1])
    if p.name=='cape': return w_cape
    if p.name=='gurt': return w_body
    if p.name.startswith('lame') or hasattr(p,'lame'): q=(.12,.45,.8)[getattr(p,'lame',None) if hasattr(p,'lame') else int(p.name[-1])]; return lambda P,q=q:{'armL':np.full(len(P),q),'chest':np.full(len(P),1-q)}
    if p.name in('loinF','loinB'): return w_loin(p.bone)
    if p.name in('head','beard'): return w_jaw
    if p.name in('mane','unterfell') and p.bone=='chest': return lambda P:(lambda n,c:{k:n.get(k,0)*(1-c.get('capeA',0)-c.get('capeB',0))+(c.get(k,0) if k in('capeA','capeB') else 0) for k in('head','neck','chest','capeA','capeB')})(neckw(P),{**w_cape(P)})
    if p.name in('knot','tail'): return lambda P:(lambda a:{'chest':1-a,'belly':a})(.30+.35*st(445,520,805-P[:,2]/K))
    return p.bone
KEEP=dict(gurt=1.,lame0=1.1,lame1=1.1,lame2=1.1,ring=1.,body=1.0,arm=1.25,head=2.8,cape=1.15,loinF=1.3,loinB=1.1,tail=1.3,anvil=.9,plate=1.4,chain=1.5,shield=.8,axeblade=1.2,axehead=1.4,haft=.8,strip=1.,mane=3.,unterfell=2.,beard=3.,fur=3.,claw=2.,tusk=7.,tooth=3.,eye=3.,band=6.,knot=1.4,sash=1.,wrap=1.2,rivet=1.,stud=1.)
keep=lambda p:KEEP.get(p.name,1.)
class Moves(Biped):
    """trial poses after the fighting-pose sheet; the real movements come from the animation thread"""
    stride=.34; crouch=.07; width=.05
    def hold(s,p,n,at,k,bend): p.reach('arm'+n,'fore'+n,'hand'+n,V(*at),V(*bend),k)
    def arms(s,p,w=0,R_=(.42,-.62,1.60),L_=(.66,.34,1.03),rp=-128,ry=6):
        C,T=p.world('chest'); f=lambda a:T+C@(V(*a)-s.rig.head['chest'])
        s.hold(p,'R',f((R_[0],R_[1],R_[2]+w)),C@yaw(ry)@pitch(rp),C@V(-.2,-1,-.5)); s.hold(p,'L',f((L_[0],L_[1],L_[2]+w)),C@yaw(18)@pitch(-88),C@V(-.3,1,-.8))
    def base(s,p,t,a=1.):
        w=math.sin(2*math.pi*t); p.shift('hips',z=-.13-.008*w); p.turn('hips',yaw(-8)); p.turn('chest',pitch(4+1.2*w),yaw(-6)); p.turn('neck',pitch(-4)); p.turn('head',yaw(12),pitch(-3-w)); p.turn('capeA',pitch(3+2*w)); s.legs(p,(.20,.06,0),(-.17,-.06,0),0,6)
    def idle(s,p,t): s.base(p,t); s.arms(p,.008*math.sin(2*math.pi*t),(.40,-.56,.98),(.60,.40,.98),-38,0)
    def ready(s,p,t): s.base(p,t); s.arms(p,.008*math.sin(2*math.pi*t))
    def stance(s,p,w): s.arms(p,.008*w,(.40,-.56,1.02),(.62,.36,1.0),-45,0)
    def strike(s,p,t,second): 
        at=keys(t,(0,(.42,-.62,1.60)),(.28,(.05,-.60,1.92)),(.45,(.78,-.25,.80)),(.62,(.74,-.15,.62)),(1,(.42,-.62,1.60))); s.arms(p,0,tuple(at),(.62,.40,1.0),float(keys(t,(0,-128),(.28,-165),(.45,5),(.62,28),(1,-128))),6)
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(26)),('armR',roll(-26)),('thighL',roll(6)),('thighR',roll(-6)),('skirtF',pitch(-24)),('skirtB',pitch(24)))]; p.shift('itemL',y=.9,z=.6); p.shift('itemR',y=-.9,z=.3); return p
kit.TEAM='#9c2a26'
_P=None
def make(q):
    global _P
    if _P is None:
        _P=orc.load() if not os.path.exists('/root/w/painted.pkl') else __import__('pickle').load(open('/root/w/painted.pkl','rb'))
        try:
            if not os.path.exists('/root/w/painted.pkl'): import maler; maler.paint(_P)
        except ImportError: pass
        import feinschliff; feinschliff.fix(_P)
    return [p.copy() for p in _P]
if __name__=='__main__':
    fast='fast' in sys.argv; egame.DENSITY.update(dict(body=.95,arm=1.1,head=2.3,cape=1.15,lame0=1.,lame1=1.,lame2=1.,loinF=1.,loinB=1.,mane=.17,beard=.17,unterfell=.3,fur=.2,chain=.7,anvil=.9,shield=.9,plate=1.,eye=2.5,tusk=1.6,tooth=1.2,claw=1.1))
    egame.export('OrcWarrior',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','400000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,fast=fast,detail=lambda p:p.name in('rivet','stud'),lods=tuple(n/375. for n in(96,64,48,30,20,12,8)),out=os.environ.get('OUTD','/root/w/out'),gain=1.0)
