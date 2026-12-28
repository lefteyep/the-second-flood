"""python game_harp.py : harpoon shooter -> game mesh, textures, skeleton with 30 joints (24 neck, 25 padL, 26 padR, 27 string, 28 limbL, 29 limbR). Same body and weights as the soldier, 14 px narrower."""
import sys,os,pickle,numpy as np,egame,kit,harpun,game_tide as G
from tide import A,K,FLOOR,nrm
from kit import Rig,Pose,roll,pitch
_B0=G.R; WP=harpun.HFT(-1); D0=harpun.D0; U0=nrm(harpun.U0-D0*(harpun.U0@D0)); S0=np.cross(U0,D0)
def wpt(x,y=0.,z=0.): return (WP+D0*(x-harpun.GR)+S0*y+U0*z)*K        # point of the harpoon bow (px from the butt, left, up) in the rest pose
def rig():
    B={}
    for n in _B0.names: B[n]=(_B0.parent[n],tuple(harpun.warp(np.array(_B0.head[n]))))
    for n,s in(('L',1),('R',-1)): B['pad'+n]=('chest',tuple(harpun.warp(np.array(_B0.head['pad'+n]))))
    B['itemR']=('handR',tuple(WP*K)); B['itemL']=('handL',tuple(harpun.HFT(1)*K)); B['string']=('itemR',tuple(wpt(168,0,26.5)))
    for n,s in(('L',1),('R',-1)): B['limb'+n]=('itemR',tuple(wpt(306,s*15,8)))
    if os.environ.get('SCHLANK','1')!='0':      # slim body (schlank.py): both arm chains and the weapon sit DY closer to the middle. For a new export from the sculpt set SCHLANK=0
        for n,(p,h) in B.items():
            if n in SHIFT: B[n]=(p,(h[0],h[1]+SHIFT[n]*DY,h[2]))
    return Rig(B)
DY=.040; SHIFT={**{n+'L':-1 for n in('arm','fore','hand','pad','item')},**{n+'R':1 for n in('arm','fore','hand','pad','item')},'string':1,'limbL':1,'limbR':1}
R=rig()
def uw(f):
    def g(P): Q=np.array(P,float); Q=harpun.unw(Q/K)*K; return f(Q)
    return g
def w_string(P):      # the ends hang on the limbs, the middle on the string joint
    x=((P/K-WP)@D0)+harpun.GR; y=(P/K-WP)@S0; t=np.clip((x-168)/66,0,1); L=y>0; return {'string':1-t,'limbL':t*L,'limbR':t*~L}
def special(p):
    b=str(p.bone)
    if b=='string': return w_string
    if p.name=='strapq': return b
    if b.startswith('tas'): return uw(lambda P,n=b[-1]:(lambda t:{'hips':1-t,'thigh'+n:t})(.10+.80*G.st(474,572,G.row(P))))      # he kneels and lunges deeper than the soldier: the plate goes with the thigh
    f=G.special(p); return uw(f) if callable(f) else f
KEEP=dict(G.KEEP); KEEP.update(helm=1.7,knob=1.6,visor=2.4,face=2.2,eye=1.6,lid=1.6,beard=.75,brow=1.,backplate=1.,stockw=1.2,deck=1.2,limb=1.7,haft=.7,blade=1.5,bracer=1.,strapq=1.2,scarf=1.5,pad=1.2,lame=1.1,boss=1.2,shieldrim=1.1)
keep=lambda p:KEEP.get(p.name,1.)
class Moves(G.Moves):
    def frame(s,clip,t): return Pose(s.rig)
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(30)),('armR',roll(-30)),('padL',roll(10)),('padR',roll(-10)),('thighL',roll(7)),('thighR',roll(-7)),('skirtF',pitch(-26)),('skirtB',pitch(26)))]; p.shift('itemR',y=-.9,z=.3); p.shift('itemL',y=.9,z=1.2); return p
PK='/root/w/painted_h.pkl'; _P=None
def make(q):
    global _P
    if _P is None: _P=pickle.load(open(PK,'rb')) if os.path.exists(PK) else harpun.load()
    P,_P=_P,None; return G.tide.upright(P)
if __name__=='__main__':
    egame.DENSITY.update(dict(helm=1.9,visor=1.8,knob=1.4,barn=1.2,face=2.6,eye=2.6,lid=2.6,brow=2.,beard=1.6,scarf=1.25,chest=1.15,pad=1.25,lame=1.15,backplate=1.1,blade=1.1,hood=.4,jerkin=.4,boot=.7,sole=.5,trousers=.7,mail=1.,haft=.6,rope=.7,sleeve=.7,stockw=1.1,deck=1.,limb=1.3))
    T=int(os.environ.get('TRIS','400000')); egame.export('TI_Harpooner',make,R,Moves(R),special,keep,tris=T,size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,detail=lambda p:p.name in('rivet','ring'),lods=tuple(n/(T/1e3) for n in(96,32,8)),out=os.environ.get('OUTD','/root/w/outh'),gain=1.0)
