"""Shezra: painted parts -> game mesh, textures, skeleton with 30 joints (SKELETT.md, as orc warrior), trial poses. python game_shezra.py"""
import sys,os,math,copy,numpy as np,kit,shezra as w
from ek import *; from sd import K; from kit import V,yaw,pitch,roll,keys,Biped,Rig,Pose
J=dict(hips=(-4,0,335),spine=(-3,0,388),chest=(-4,0,440),neck=(-12,0,520),head=(4,0,584),jaw=(14,0,573),capeA=(-42,0,572),capeB=(-86,0,478),skirtF=(30,0,356),skirtB=(-34,0,356),belly=(16,0,385),thighL=(-6,34,318),shinL=(38,47,190),footL=(-42,50,88),toesL=(10,54,17))
for n,s in(('L',1),('R',-1)): J.update({'arm'+n:(-9,s*63,494),'fore'+n:(-15,s*97,390),'hand'+n:(7,s*113,284),'claw'+n:(10,s*120,243)})
def rig():
    j={k:np.array(v,float)*K for k,v in J.items()}; mir=lambda p,s:p*[1,s,1]; hd={'L':w.gripL()*K,'R':w.gripR()*K}
    B={'root':(None,(0,0,0)),'hips':('root',j['hips']),'spine':('hips',j['spine']),'chest':('spine',j['chest']),'head':('neck',j['head']),'jaw':('head',j['jaw']),'capeA':('chest',j['capeA']),'capeB':('capeA',j['capeB']),'skirtF':('hips',j['skirtF']),'skirtB':('hips',j['skirtB'])}
    for n in 'LR':
        s=1 if n=='L' else -1; B['arm'+n]=('chest',j['arm'+n]); B['fore'+n]=('arm'+n,j['fore'+n]); B['hand'+n]=('fore'+n,j['hand'+n]); B['item'+n]=('hand'+n,hd[n])
        for a,b in(('thigh','hips'),('shin','thigh'),('foot','shin')): B[a+n]=(b if b=='hips' else b+n,mir(j[a+'L'],s))
    B['neck']=('chest',j['neck'])
    for n in 'LR': B['toes'+n]=('foot'+n,mir(j['toesL'],1 if n=='L' else -1))
    for n in 'LR': B['claw'+n]=('hand'+n,j['claw'+n])
    B['belly']=('spine',j['belly']); return Rig(B)
R=rig(); H=R.head
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def seg(P,S,p=6,soft=.010):
    o={}
    for b,(a,c) in S.items(): d=c-a; t=np.clip((P-a)@d/max(d@d,1e-9),0,1); o[b]=1/(np.linalg.norm(P-a-t[:,None]*d,axis=1)+soft)**p
    return o
def trunk(z):
    ch=st(405,445,z); hi=1-st(345,385,z); return {'chest':ch*(1-0),'spine':np.clip(1-ch-hi,0,1),'hips':hi}
def legw(P,amount):
    o={}
    for n,m in(('L',P[:,1]>0),('R',P[:,1]<=0)):
        S={b+n:(H[b+n],H[c+n]) for b,c in(('thigh','shin'),('shin','foot'),('foot','toes'))}; S['toes'+n]=(H['toes'+n],H['toes'+n]+V(.12,0,-.01)); q=seg(P,S); z=sum(q.values())
        for b,x in q.items(): o[b]=amount*m*x/z
    return o
def w_body(P):
    z=P[:,2]/K; y=np.abs(P[:,1])/K; T=trunk(z); nk=st(498,535,z)*(y<40); leg=(1-st(278,335,z))*st(4,22,y); leg=np.maximum(leg,(z<268)*1.); o={k:v*(1-nk)*(1-leg) for k,v in T.items()}; hd=st(562,590,z); o['neck']=nk*(1-hd); o['head']=nk*hd; o.update(legw(P,leg)); return o
def w_arm(n):
    s=1 if n=='L' else -1
    def f(P):
        z=P[:,2]/K; e=1-st(368,412,z); h=1-st(276,300,z); top=st(478,535,z)*.55; k=H['claw'+n]; th=(P[:,0]-H['hand'+n][0]>.045)&(s*(P[:,1]-H['hand'+n][1])<.0); c=(1-st(234,252,z))*np.where(th,.25,1.); return {'chest':top,'arm'+n:(1-e)*(1-top),'fore'+n:e*(1-h),'hand'+n:h*(1-c),'claw'+n:h*c}
    return f
def w_tuch0(P):
    y=np.abs(P[:,1])/K; z=P[:,2]/K; a=st(40,80,y)*(.45+.45*(1-st(455,505,z))); L=P[:,1]>0; nk=.35*st(505,530,z)*(1-a); return {'armL':a*L,'armR':a*~L,'neck':nk,'chest':1-a-nk}
_TG=None
def w_tuch(P):
    global _TG
    f=os.environ.get('TUCHGEW','/root/w/sh/tuchgew.npz')
    if _TG is None: from scipy.spatial import cKDTree; z=np.load(f); _TG=(cKDTree(z['c']),z['W'])
    d,i=_TG[0].query(P,k=4,workers=4); w=1/(d+.002)**2; W=(_TG[1][i]*w[...,None]).sum(1)/w.sum(1,keepdims=True); return dict(zip(('armL','armR','neck','chest'),W.T))
def w_streif(P):
    z=P[:,2]/K; T=trunk(z); b=(1-st(230,350,z)); o={k:v*(1-b*.85) for k,v in T.items()}; o['skirtB']=b*.85; return o
def w_rock(P):
    z=P[:,2]/K; a=np.arctan2(P[:,1],P[:,0]); t=1-st(275,360,z); f=st(-.05,.75,np.cos(a)); b=st(-.05,.75,-np.cos(a)); sd=np.clip(1-f-b,0,1); L=st(-.25,.25,np.sin(a)); th=t*(sd*.80+f*.35+b*.25); o={'skirtF':t*f*.65,'skirtB':t*b*.75,'thighL':th*L,'thighR':th*(1-L)}; o['hips']=np.clip(1-sum(o.values()),0,1); return o
def w_kopf(P):
    q=(P/K-w.EYE)/w.HSC; r=352-q[:,2]; p=450-q[:,0]; j=st(397.5,402.5,r)*(1-st(462,486,p)); z=P[:,2]/K; hd=st(538,562,z); return {'jaw':j*hd,'head':(1-j)*hd,'neck':1-hd}
def w_mane(P):
    z=P[:,2]/K; x=P[:,0]/K; hd=st(560,610,z-.25*(x+40)); cb=1-st(440,540,z); return {'head':hd*(1-cb),'capeA':(1-hd)*(1-cb),'capeB':cb}
def w_vorn(P): z=P[:,2]/K; hd=st(545,580,z); nk=st(515,545,z)*(1-hd); T=trunk(z); return {'head':hd,'neck':nk,**{k:v*(1-hd-nk) for k,v in T.items() if k!='hips'},'hips':0*z}
def special(p):
    n=p.name
    if n=='body': return w_body
    if n=='arm': return w_arm(p.bone[-1])
    if n=='tuch': return w_tuch
    if n=='streifen': return w_streif
    if n=='rock': return w_rock
    if n=='head': return w_kopf
    if n=='maehne' or (n in('mane','ring') and p.v[:,0].mean()<0) or (n=='mane' and p.bone in('head','capeA')): return w_mane
    if n in('zopf','brust') or (n in('chain','mane') and p.bone=='chest'): return w_vorn
    if n=='sash': return lambda P:trunk(P[:,2]/K)
    return p.bone
KEEP=dict(body=1.0,arm=1.3,head=3.0,tuch=1.1,brust=1.1,rock=1.05,streifen=1.,sash=1.1,kamm=1.2,axeblade=1.1,axehead=1.,haft=.9,wrap=1.1,schiene=1.,chain=1.1,ring=.8,mane=1.5,maehne=.9,zopf=1.2,claw=1.8,tusk=2.2,tooth=1.4,eye=2.,band=1.4,rivet=.8,zunge=.7)
keep=lambda p:KEEP.get(p.name,1.)
def haft(d,fwd):
    """hand turn that puts the haft along d with the knuckles towards fwd"""
    x=V(*d); x=x/np.linalg.norm(x); z=-V(*fwd); z=z-(z@x)*x; z/=np.linalg.norm(z); return np.stack([x,np.cross(z,x),z],1)
class Moves(Biped):
    """trial poses; the real movements come from their own bank"""
    crouch=.02; stride=.30
    def two(s,p,at,d,gap=.33,kn=((.75,.65,0),(.6,-.8,0)),eR=(-.6,-1,-.5),eL=(-.5,1,-.6)):
        """at: lower (right) hand on the haft, d: towards the blade"""
        d=V(*d)/np.linalg.norm(d); r=s.rig
        for n,q,k,e in(('R',V(*at),kn[0],eR),('L',V(*at)+d*gap,kn[1],eL)): W=haft(d,k); p.reach('arm'+n,'fore'+n,'hand'+n,q-W@(r.head['item'+n]-r.head['hand'+n]),V(*e),W)
    def bild(s,p,t):      # the bearing of the menu painting
        p.shift('hips',z=-.03); p.turn('hips',yaw(-4)); p.turn('chest',yaw(-4),pitch(3)); p.turn('neck',yaw(-16),pitch(3)); p.turn('head',yaw(-28),pitch(8)); p.turn('capeA',yaw(10)); s.legs(p,(.05,.02,0),(-.05,-.02,0)); s.two(p,(.27,.08,1.00),(.03,.16,.98),.34,kn=((.6,.8,0),(.5,-.85,0))); p.turn('itemR',roll(-42))
    def idle(s,p,t): s.bild(p,t)
    def ready(s,p,t): p.shift('hips',z=-.10); p.turn('chest',pitch(8)); p.turn('head',pitch(-6)); s.legs(p,(.16,.05,0),(-.16,-.05,0),0,8); s.two(p,(.30,-.22,1.02),(.55,.62,.45),.40)
    def walk(s,p,t): s.ready(p,t)
    def attack(s,p,t,second=False): s.ready(p,t)
    def cast(s,p,t): s.ready(p,t)
    def death(s,p,t): s.ready(p,t)
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(34)),('armR',roll(-34)),('thighL',roll(8)),('thighR',roll(-8)),('skirtF',pitch(-30)),('skirtB',pitch(24)),('capeA',pitch(24)),('neck',pitch(-10)))]; p.shift('itemL',y=.9,z=.6); p.shift('itemR',y=-.9,z=.3); return p
kit.TEAM='#9c2a26'; _P=None
def make(q):
    global _P
    if _P is None: _P=__import__('pickle').load(open(os.environ.get('PKL','/root/w/painted_s.pkl'),'rb'))
    return [p.copy() for p in _P]
if __name__=='__main__':
    import egame; egame.HARD=(); egame.DENSITY.update(dict(kamm=1.,schiene=1.,axeblade=1.05,axehead=.9,haft=.8,wrap=.8,body=.85,arm=1.1,head=2.6,tuch=1.,brust=1.,rock=.9,streifen=.75,sash=.8,mane=.35,maehne=.5,zopf=.8,chain=.65,eye=2.5,tusk=1.6,tooth=1.2,claw=1.1,rivet=.7,ring=.6))
    egame.export('Shezra',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','450000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,detail=lambda p:False,lods=tuple(n/395. for n in(150,96,64,48,30,20,12,8)),out=os.environ.get('OUTD','/root/w/outs'),gain=1.0)
