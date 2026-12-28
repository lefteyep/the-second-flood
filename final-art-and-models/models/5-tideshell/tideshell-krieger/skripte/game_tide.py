"""python game_tide.py : sculpted and painted parts -> game mesh, textures, skeleton with 27 joints (24 neck, 25 padL, 26 padR). Bind pose = pose of the sculpt."""
import sys,os,pickle,numpy as np,egame,kit,tide
from tide import pt,A,K,FLOOR,HAFT,armpts
from kit import Rig,Pose,roll,pitch
def rig():
    j=lambda *a:pt(*a)*K; B={'root':(None,(0,0,0)),'hips':('root',j(507,0,475)),'spine':('hips',j(507,0,430)),'chest':('spine',j(509,0,372)),'head':('neck',j(500,0,228)),'jaw':('head',j(474,0,226)),'capeA':('chest',j(562,0,285)),'capeB':('capeA',j(578,0,340)),'skirtF':('hips',j(428,0,474)),'skirtB':('hips',j(580,0,474))}
    for n,s in(('L',1),('R',-1)): B['arm'+n]=('chest',j(520,s*96,290)); B['fore'+n]=('arm'+n,j(512,s*147,403)); B['hand'+n]=('fore'+n,j(482,s*162,490)); B['item'+n]=('hand'+n,HAFT(s)*K); B['thigh'+n]=('hips',j(506,s*50,492)); B['shin'+n]=('thigh'+n,j(505,s*79,662)); B['foot'+n]=('shin'+n,j(518,s*96,800))
    B['neck']=('chest',j(508,0,262))
    for n,s in(('L',1),('R',-1)): B['pad'+n]=('chest',j(518,s*84,268))
    return Rig(B)
R=rig(); st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1)); row=lambda P:FLOOR-P[:,2]/K; side=lambda P:505-P[:,0]/K
def w_arm(n):
    def f(P): r=row(P); e=st(386,418,r); h=st(480,499,r); t=(1-st(262,318,r))*.6; return {'chest':t*.4,'pad'+n:t*.6,'arm'+n:(1-e)*(1-t),'fore'+n:e*(1-h),'hand'+n:h}
    return f
def w_leg(n):
    def f(P): r=row(P); h=1-st(476,548,r); k=st(638,684,r); a=st(782,816,r); return {'hips':h,'thigh'+n:(1-h)*(1-k),'shin'+n:k*(1-a),'foot'+n:k*a}
    return f
def w_torso(P): r=row(P); u=1-st(392,425,r); l=st(438,470,r); return {'chest':u,'spine':np.clip(1-u-l,0,1),'hips':l}
def w_neck(P): r=row(P); h=1-st(214,236,r); c=st(240,272,r); return {'head':h,'neck':np.clip(1-h-c,0,1),'chest':c}
def w_scarf(P): r=row(P); y=np.abs(P[:,1])/K; n=.55*(1-st(215,262,r))*(1-st(60,100,y)); a=.35*st(80,125,y); L=P[:,1]>0; return {'neck':n,'padL':a*L,'padR':a*~L,'chest':1-n-a}
def w_cape(P):
    r=row(P); y=np.abs(P[:,1])/K; L=P[:,1]>0; a=.62*st(78,138,y)*st(236,290,r); b=st(300,385,r)*(1-a)*.75; c=st(250,310,r)*(1-a)-b; c=np.clip(c,0,1); return {'padL':a*L,'padR':a*~L,'capeA':c,'capeB':b,'chest':np.clip(1-a-b-c,0,1)}
def w_loin(b):
    def f(P): r=row(P); a=st(474,520,r); l=np.clip(.5+P[:,1]/.16,0,1); t=.30 if b=='skirtF' else .15; return {'hips':1-a,b:a*(1-t),'thighL':a*t*l,'thighR':a*t*(1-l)}
    return f
def w_tas(n): return lambda P:(lambda t:{'hips':1-t,'thigh'+n:t})(.12+.40*st(480,600,row(P)))
def special(p):
    b=str(p.bone); n=b[-1]
    if b.startswith('tas'): return w_tas(n)
    if p.name in('mail','sleeve','glove','ring'): return w_arm(n)
    if p.name in('trousers','boot'): return w_leg(n)
    if p.name in('jerkin','girdle'): return w_torso
    if p.name=='hood': return w_neck
    if p.name=='scarf': return w_scarf
    if p.name=='cape': return w_cape
    if p.name in('loinF','loinB'): return w_loin(b)
    if p.name=='lame': return lambda P:{b:.65+0*P[:,0],'arm'+n:.35+0*P[:,0]}
    return b
KEEP=dict(helm=1.7,spike=2.2,barn=1.6,visor=2.2,hood=.5,scarf=1.3,cape=1.0,chest=.9,pad=1.2,lame=1.,jerkin=.35,mail=.9,sleeve=.7,vambrace=1.,glove=1.5,handplate=1.3,trousers=.7,boot=.8,sole=.7,greave=1.,tasset=.9,frame=1.,loinF=1.1,loinB=1.,shield=.75,shieldrim=.9,boss=1.2,bossspike=1.5,blade=1.5,haft=.8,rope=.75,belt=.8,buckle=1.8,girdle=.7,grip=1.)
keep=lambda p:KEEP.get(p.name,1.)
class Moves:
    """only the bind pose; the movements are put in later"""
    stride=0
    def __init__(s,rig): s.rig=rig
    def frame(s,clip,t): return Pose(s.rig)
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(30)),('armR',roll(-30)),('padL',roll(10)),('padR',roll(-10)),('thighL',roll(7)),('thighR',roll(-7)),('skirtF',pitch(-26)),('skirtB',pitch(26)),('capeA',pitch(16)))]; p.shift('itemL',y=.9,z=.6); p.shift('itemR',y=-.9,z=.3); return p
kit.TEAM='#0f7f68'
_P=None
def make(q):
    global _P
    if _P is None: _P=pickle.load(open('/root/w/painted.pkl','rb')) if os.path.exists('/root/w/painted.pkl') else tide.load()
    P,_P=_P,None; return tide.upright(P)
SLIM=True
if __name__=='__main__':
    egame.DENSITY.update(dict(helm=1.9,visor=1.8,spike=1.4,barn=1.2,scarf=1.25,cape=1.,chest=1.15,pad=1.25,lame=1.,shield=1.,blade=1.1,hood=.4,jerkin=.4,boot=.7,sole=.5,trousers=.7,mail=1.,haft=.7,rope=.7,sleeve=.7))
    egame.export(os.environ.get('NAME','TI_Soldier'),make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','400000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,detail=lambda p:p.name in('rivet','ring'),lods=tuple(n/(int(os.environ.get('TRIS','400000'))/1e3) for n in(96,32,8)),out=os.environ.get('OUTD','/root/w/out'),gain=1.0)
