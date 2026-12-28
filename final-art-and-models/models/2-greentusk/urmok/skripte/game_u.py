"""Urmok: painted parts -> game mesh, textures, skeleton with 30 joints (SKELETT.md, as orc warrior), trial poses. python game_u.py"""
import sys,os,math,copy,numpy as np,kit,urmok as w
from ek import *; from sd import K; from kit import V,yaw,pitch,roll,keys,Biped,Rig,Pose
_c=lambda s:w.hq(s>0)(0,13,-60)
J=dict(hips=(-8,0,305),spine=(4,0,350),chest=(12,0,405),neck=(84,0,480),head=(146,0,508),jaw=(182,0,458),capeA=(-84,0,428),capeB=(-112,0,330),skirtF=(64,0,316),skirtB=(-70,0,320),belly=(74,0,352),thighL=(-8,62,300),shinL=(46,92,186),footL=(-52,102,62),toesL=(22,107,18))
for n,s in(('L',1),('R',-1)): J.update({'arm'+n:(36,s*112,496),'fore'+n:(-14,s*165,370),'hand'+n:(82,s*178,184),'claw'+n:_c(s)})
def rig():
    j={k:np.array(v,float)*K for k,v in J.items()}; mir=lambda p,s:p*[1,s,1]; hd={'L':w.hq(True)(4,-20,-52)*K,'R':w.hq(False)(4,-20,-52)*K}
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
    ch=st(362,408,z); hi=1-st(308,348,z); return {'chest':ch,'spine':np.clip(1-ch-hi,0,1),'hips':hi}
def legw(P,amount):
    o={}
    for n,m in(('L',P[:,1]>0),('R',P[:,1]<=0)):
        S={b+n:(H[b+n],H[c+n]) for b,c in(('thigh','shin'),('shin','foot'),('foot','toes'))}; S['toes'+n]=(H['toes'+n],H['toes'+n]+V(.15,0,-.01)); q=seg(P,S); z=sum(q.values())
        for b,x in q.items(): o[b]=amount*m*x/z
    return o
HEADX=lambda P:st(118,146,P[:,0]/K+.25*(P[:,2]/K-500))
def w_body(P):
    x=P[:,0]/K; z=P[:,2]/K; y=np.abs(P[:,1])/K; T=trunk(z); nk=st(64,104,x)*st(420,455,z)*(1-st(60,78,y)); hd=HEADX(P); leg=(1-st(262,318,z))*st(8,34,y); leg=np.maximum(leg,(z<250)*1.); o={k:v*(1-nk)*(1-leg) for k,v in T.items()}; o['neck']=nk*(1-hd)*(1-leg); o['head']=nk*hd*(1-leg); o.update(legw(P,leg)); return o
def w_arm(n):
    s=1 if n=='L' else -1; a,b,c=H['arm'+n],H['fore'+n],H['hand'+n]
    def f(P):
        u=(P-b)@((c-b)/np.linalg.norm(c-b)); v=(P-b)@((a-b)/np.linalg.norm(a-b)); e=st(-.075,.075,(u-v)*.5); h=st(-.035,.045,(P-c)@((c-b)/np.linalg.norm(c-b))); top=st(.27,.52,v)*.6; k=H['claw'+n]; dn=w.HR@V(0,0,-1.); cl=st(-.035,.035,(P-k)@dn); q=((P-c)@w.HR)/K; th=(q[:,0]>26)&(s*q[:,1]<8); cl=cl*np.where(th,.35,1.); return {'chest':top*(1-e),'arm'+n:(1-e)*(1-top),'fore'+n:e*(1-h),'hand'+n:h*(1-cl),'claw'+n:h*cl}
    return f
def arm_anteil(q): y=np.abs(q[:,1]); return st(74,128,y)*(1-st(520,600,q[:,2]))*float(os.environ.get('ARMT','.45'))
_TG=None
def w_mantel(P):
    global _TG
    if _TG is None: from scipy.spatial import cKDTree; z=np.load(os.environ.get('TUCHGEW','/root/w/um/tuchgew_u.npz')); _TG=(cKDTree(z['c']),z['W'])
    d,i=_TG[0].query(P,k=4,workers=4); w=1/(d+.003)**2; A_=(_TG[1][i]*w[...,None]).sum(1)/w.sum(1,keepdims=True); a=A_.sum(1); q=P/K; bk=st(20,120,-q[:,0])*(1-st(400,470,q[:,2]))*(1-a)*.6; return {'armL':A_[:,0],'armR':A_[:,1],'capeA':bk,'chest':1-a-bk}
def w_lage(P):
    z=P[:,2]/K; x=P[:,0]/K; c=1-st(385,455,z); b=1-st(255,345,z); f=st(-30,40,x)*c; o={'capeA':c*(1-b)*(1-f*.6),'capeB':c*b*(1-f*.6),'hips':c*f*.6}; o['chest']=1-c; return o
def w_robe(P):
    z=P[:,2]/K; a=np.arctan2(P[:,1],P[:,0]); t=1-st(225,330,z); f=st(.0,.8,np.cos(a)); b=st(-.05,.75,-np.cos(a)); sd=np.clip(1-f-b,0,1); L=st(-.25,.25,np.sin(a)); th=t*(sd*.72+f*.42+b*.22); o={'skirtF':t*f*.58,'skirtB':t*b*.78,'thighL':th*L,'thighR':th*(1-L)}; r=1-sum(o.values()); T=trunk(z)
    for k,v in T.items(): o[k]=v*np.clip(r,0,1)
    return o
def w_kopf(P):
    q=P/K; r=865-q[:,2]; p=770-q[:,0]; lip=np.interp(p,[500,512,530,546,590],[411,411,415,421,418]); j=st(-3.5,3.5,r-lip)*(1-st(575,612,p)); hd=st(118,150,q[:,0]+.25*(q[:,2]-500)); return {'jaw':j*hd,'head':(1-j)*hd,'neck':1-hd}
def w_mane(P):
    z=P[:,2]/K; hd=st(400,500,z); lo=1-st(270,400,z); return {'head':hd,'neck':(1-hd)*(1-.55*lo),'belly':(1-hd)*lo*.55}
def w_kette(P):      # necklace and loops: over the shoulder with the chest, in front with the belly
    z=P[:,2]/K; x=P[:,0]/K; b=(1-st(340,440,z))*st(20,70,x); return {'belly':b,'chest':1-b}
def w_hinten(P): z=P[:,2]/K; a=1-st(400,460,z); return {'capeA':a,'chest':1-a}
def w_schulter(P):      # necklace: on the shoulders it goes with the mantle, below with chest and belly
    a=w_mantel(P); b=w_kette(P); k=st(395,470,P[:,2]/K); o={n:v*k for n,v in a.items()}
    for n,v in b.items(): o[n]=o.get(n,0)+v*(1-k)
    return o
def special(p):
    n=p.name; x=p.v[:,0].mean()/K
    if hasattr(p,'anhang'): w0=w_mantel(np.asarray(p.anhang)[None]); return lambda P:{k:np.repeat(np.asarray(v,float),len(P)) for k,v in w0.items()}
    if n=='chain' and p.bone=='chest' and x>0 and p.v[:,2].min()/K<360: return w_schulter
    if n=='body': return w_body
    if n=='arm': return w_arm(p.bone[-1])
    if n=='mantel': return w_mantel
    if n=='lage': return w_lage
    if n=='robe': return w_robe
    if n=='head': return w_kopf
    if n in('mane','maehne') and p.bone=='head': return w_mane
    if n=='chain' and p.bone=='chest': return w_kette if x>0 or p.v[:,2].mean()/K>520 else w_hinten
    if p.bone=='capeB': return 'capeA'
    return p.bone
KEEP=dict(body=1.0,arm=1.3,head=3.0,mantel=1.0,robe=.95,lage=.95,kessel=.9,kohle=.55,glut=.4,chain=1.0,mane=1.1,maehne=.7,claw=1.8,tusk=2.2,tooth=1.4,eye=6.,band=1.4,rivet=.7,zunge=.7,glocke=.9,knochen=.9,stein=.8,schnur=.5,binde=.9,fetzen=.6)
keep=lambda p:KEEP.get(p.name,1.)
class Moves(Biped):
    """only for the export frame; the real movements come from their own bank"""
    crouch=.02; stride=.30
    def idle(s,p,t): pass
    ready=walk=cast=death=idle
    def attack(s,p,t,second=False): pass
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(38)),('armR',roll(-38)),('thighL',roll(8)),('thighR',roll(-8)),('skirtF',pitch(-26)),('skirtB',pitch(24)),('capeA',pitch(14)),('capeB',pitch(12)),('neck',pitch(-14)))]; return p
kit.TEAM='#9c2a26'; _P=None
def make(q):
    global _P
    if _P is None: _P=__import__('pickle').load(open(os.environ.get('PKL','/root/w/painted_u.pkl'),'rb'))
    return [p.copy() for p in _P]
if __name__=='__main__':
    import egame; egame.HARD=(); egame.DENSITY.update(dict(kessel=.8,kohle=.8,glut=.25,body=.8,arm=1.05,head=2.6,mantel=.85,robe=.75,lage=.8,mane=.32,maehne=.45,chain=.6,eye=26.,tusk=1.6,tooth=1.2,claw=1.1,rivet=.7,glocke=.9,knochen=.9,stein=.7,schnur=.5,binde=.95,fetzen=.6,band=1.2))
    egame.export('Urmok',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','450000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,detail=lambda p:False,lods=tuple(n/395. for n in(150,96,64,48,30,20,12,8)),out=os.environ.get('OUTD','/root/w/outu'),gain=1.0)
