"""python game_kralle.py : claw fighter -> game mesh, textures, skeleton with the soldier's 27 joints (names and order the same).
handR palm of the great claw, itemR its movable finger; handL and itemL the small claw. The mail skirt has no joint of its own, it follows hips and thighs."""
import sys,os,pickle,numpy as np,egame,kit,kralle,game_tide as G
from tide import A,K,FLOOR,nrm
from kit import Rig,Pose,roll,pitch
_B0=G.R; st=G.st; row=G.row
def rig():
    B={n:(_B0.parent[n],tuple(_B0.head[n])) for n in _B0.names}
    for n in 'LR':
        s=1 if n=='L' else -1; B['hand'+n]=('fore'+n,tuple(kralle.WR[n]*K)); B['item'+n]=('hand'+n,tuple(kralle.wld(n,kralle.PIV)*K))
    return Rig(B)
R=rig()
def w_skirt(P):      # wide mail bell: top on the hips, the lower half goes with the nearer thigh
    a=st(476,560,row(P))*.78; l=np.clip(.5+P[:,1]/.20,0,1); l=l*l*(3-2*l); return {'hips':1-a,'thighL':a*l,'thighR':a*(1-l)}
def w_cape(P):       # lies over the left shoulder and the back, hangs down to the hips
    r=row(P); L=P[:,1]>0; y=np.abs(P[:,1])/K; back=np.clip(.5-(P[:,0]/K+4)/60,0,1); a=.55*st(76,140,y)*L*(1-st(330,420,r)*.5); c=st(250,315,r)*back*(1-a); b=st(310,400,r)*back*(1-a)*.75; return {'padL':a,'capeA':np.clip(c-b,0,1),'capeB':b,'chest':np.clip(1-a-np.maximum(c,b),0,1)}
def special(p):
    b=str(p.bone)
    if b=='skirt': return w_skirt
    if p.name=='cape': return w_cape
    if p.name in('claw','finger','tooth') or b[:4] in('hand','item'): return b
    return G.special(p)
KEEP=dict(G.KEEP); KEEP.update(claw=1.8,finger=1.8,tooth=1.7,helm=1.7,spike=2.,barn=1.5,visor=2.3,band=1.3,cuff=1.,bracer=1.,pad=1.2,lame=1.1,mail=.9,strap=1.,cape=1.1)
keep=lambda p:KEEP.get(p.name,1.)
class Moves(G.Moves):
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(34)),('armR',roll(-40)),('padL',roll(10)),('padR',roll(-10)),('thighL',roll(8)),('thighR',roll(-8)),('skirtF',pitch(-28)),('skirtB',pitch(28)),('capeA',pitch(18)))]; p.shift('itemR',y=-.6,x=.8); p.shift('itemL',y=.4,x=.5); return p
PK='/root/w/painted_k.pkl'; _P=None
def make(q):
    global _P
    if _P is None: _P=pickle.load(open(PK,'rb')) if os.path.exists(PK) else kralle.load()
    P,_P=_P,None; return G.tide.upright(P)
if __name__=='__main__':
    egame.DENSITY.update(dict(claw=1.7,finger=1.7,tooth=1.2,helm=1.9,visor=1.8,spike=1.3,barn=1.2,band=1.1,cuff=.9,scarf=1.25,cape=1.,chest=1.15,pad=1.25,lame=1.,hood=.4,jerkin=.4,boot=.7,sole=.5,trousers=.7,mail=1.,sleeve=.7))
    T_=int(os.environ.get('TRIS','400000')); egame.export('TI_ClawFighter',make,R,Moves(R),special,keep,tris=T_,size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,detail=lambda p:p.name in('rivet','ring'),lods=tuple(n/(T_/1e3) for n in(96,32,8)),out=os.environ.get('OUTD','/root/w/outk'),gain=1.0)
