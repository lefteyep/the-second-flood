"""Berserker. python game_bers.py [fast]: painted parts -> game mesh, textures, skeleton with 30 joints (same names and order as the warrior), trial poses"""
import sys,os,math,copy,numpy as np,egame,kit,bers as orc
from ek import *; from bers import qc,K,X0,G0; from kit import V,yaw,pitch,roll,keys,Biped,Rig,Pose
J=dict(hips=qc(838,0,492),spine=qc(826,0,420),chest=qc(775,0,335),neck=qc(648,0,285),head=qc(585,0,302),jaw=qc(583,0,340),belly=qc(765,0,430),thigh=qc(846,62,520),shin=qc(792,90,628),foot=qc(840,100,745),toes=qc(772,106,785))
for n,s in(('L',1),('R',-1)): J.update({'arm'+n:qc(742,s*122,305),'fore'+n:qc(748,s*178,478),'hand'+n:qc(652,s*205,618),'claw'+n:qc(650,s*214,672)})
def rig():
    j={k:v*K for k,v in J.items()}; mir=lambda p,s:p*[1,s,1]; hr,hl=orc.gripR()*K,orc.gripL()*K
    B={'root':(None,(0,0,0)),'hips':('root',j['hips']),'spine':('hips',j['spine']),'chest':('spine',j['chest']),'head':('neck',j['head']),'jaw':('head',j['jaw']),'capeA':('chest',qc(800,0,250)*K),'capeB':('capeA',qc(870,0,330)*K),'skirtF':('hips',qc(735,0,505)*K),'skirtB':('hips',qc(895,0,498)*K)}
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
    p=X0-P[:,0]/K; h=1-st(585,625,p); c=st(635,700,p); n=np.clip(1-h-c,0,1); return {'head':h,'neck':n,'chest':c}
def w_body(P):
    """trunk by height along the bent spine, legs by the nearest leg bone"""
    p=X0-P[:,0]/K; r=G0-P[:,2]/K; y=P[:,1]; t=(r-330)*.80+(p-650)*.60      # runs from the chest to the hips
    ch=1-st(95,165,t); hi=st(205,262,t); sp=np.clip(1-ch-hi,0,1); be=.5*sp*(1-st(720,790,p)); nk=neckw(P); f=(1-st(330,400,r))*(p<700); nn=(nk['neck']+nk['head'])*f
    o={'chest':ch*(1-nn),'spine':(sp-be)*(1-nn),'belly':be*(1-nn),'hips':hi*(1-nn),'neck':nn}
    leg=st(515,585,r)*st(.03,.09,np.abs(y)); leg=np.maximum(leg,(r>640)*1.); L=y>0
    for n,m in(('L',L),('R',~L)):
        S={b+n:(H[b+n],H[c+n]) for b,c in(('thigh','shin'),('shin','foot'),('foot','toes'))}; S['toes'+n]=(H['toes'+n],H['toes'+n]+V(.10,0,-.01)); w=seg(P,S,6); z=sum(w.values()); a=leg*m
        for b,x in w.items(): o[b]=a*x/z
    for k in('chest','spine','belly','hips','neck'): o[k]=o[k]*(1-leg)
    return o
def w_arm(n):
    s=1 if n=='L' else -1
    def f(P):
        z=P[:,2]; e=st(H['fore'+n][2]+.09,H['fore'+n][2]-.09,-z*-1) if False else st(-(H['fore'+n][2]+.10),-(H['fore'+n][2]-.10),-z); h=st(-(H['hand'+n][2]+.05),-(H['hand'+n][2]-.05),-z); top=st(H['arm'+n][2]-.04,H['arm'+n][2]+.17,z)*.6
        kx=H['claw'+n]; th=(P[:,0]-H['hand'+n][0]>.075)&(P[:,2]>H['claw'+n][2]-.12)&(s*(P[:,1]-H['hand'+n][1])<.0); c=st(-(kx[2]+.02),-(kx[2]-.035),-z)*np.where(th,.25,1.)
        return {'chest':top,'arm'+n:(1-e)*(1-top),'fore'+n:e*(1-h),'hand'+n:h*(1-c),'claw'+n:h*c}
    return f
def w_cape(P):
    y=np.abs(P[:,1])/K; p=X0-P[:,0]/K; r=G0-P[:,2]/K; a=st(92,140,y)*(1-.75*st(H['armL'][2]-.04,H['armL'][2]+.17,P[:,2]))*(1-st(800,850,p)); back=st(800,860,p); cb=back*st(330,430,r)*.45; ca=back*st(260,350,r)*.45*(1-cb/.45); L=P[:,1]>0; nk=.5*(1-st(615,670,p))*(1-a); t=w_body(P); k=np.clip(1-a-ca-cb-nk,0,1); o={'armL':a*L,'armR':a*~L,'capeA':ca,'capeB':cb,'neck':nk}
    for b in('chest','spine','hips'): o[b]=k*t[b]
    m=k*(t['belly']+t['neck']); o['chest']=o['chest']+m; return o
def w_loin(b):
    def f(P): r=G0-P[:,2]/K; a=st(505,570,r); l=np.clip(.5+P[:,1]/.18,0,1); k=.25 if b=='skirtF' else .1; return {'hips':1-a,b:a*(1-k),'thighL':a*k*l,'thighR':a*k*(1-l)}
    return f
def starr(p):
    c=p.v.mean(0,keepdims=True); w=w_body(c); return lambda P:{k:np.full(len(P),x[0]) for k,x in w.items()}
KOPF=__import__('pickle').load(open('bers/kopfgewicht.pkl','rb')); from scipy.spatial import cKDTree; KT=cKDTree(KOPF[0])
def w_kopf(P): i=KT.query(P,workers=4)[1]; return {k:v[i] for k,v in KOPF[1].items()}
def special(p):
    if p.name=='body': return w_body
    if p.name=='arm': return w_arm(p.bone[-1])
    if p.name=='cape': return w_cape
    if p.name in('loinF','loinB'): return w_loin(p.bone)
    if p.name=='head': return w_kopf
    if p.name in('platte','rivet'): return starr(p)
    if p.name=='glut': return w_body
    if p.name=='mane' and p.bone=='chest': return lambda P:(lambda n:{k:n[k] for k in('head','neck','chest')})(neckw(P))
    if p.name=='knot': return lambda P:{'neck':np.full(len(P),.5),'chest':np.full(len(P),.5)}
    return p.bone
KEEP=dict(body=1.0,arm=1.25,head=2.6,cape=1.15,loinF=1.2,loinB=1.2,platte=1.3,glut=.5,schelle=1.,chain=1.5,klinge=1.1,schaft=.9,mane=2.2,beard=3.,claw=2.,tusk=2.2,tooth=1.5,zunge=1.2,eye=2.,knot=1.,binde=.9,sash=.9,wrap=1.2,rivet=1.)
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
    if _P is None: _P=__import__('pickle').load(open('bers/gemalt.pkl','rb'))
    return [p.copy() for p in _P]
if __name__=='__main__':
    fast='fast' in sys.argv; egame.DENSITY.update(dict(wrap=.8,body=.85,arm=1.1,head=2.3,cape=1.,loinF=1.,loinB=1.,mane=.35,beard=.35,chain=.7,platte=1.1,schelle=1.,klinge=1.2,schaft=.9,glut=.4,eye=2.5,tusk=1.6,tooth=1.2,zunge=1.,claw=1.1,binde=.8,sash=.8))
    egame.export('OrcBerserker',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','460000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,fast=fast,detail=lambda p:p.name in('rivet',),lods=tuple(n/375. for n in(96,64,48,30,20,12,8)),out=os.environ.get('OUTD','/root/w/out'),gain=1.0)
