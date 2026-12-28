"""Skeleton of the Steelcrown heroes (names agreed with the movement thread), weights (at most 3 per point), rest pose for baking, test poses, fig_<name>.json."""
import sys,json,importlib,numpy as np,kit
from kit import Rig,Pose,Biped,pitch,roll,yaw
from foot import EL,WR,SH,FI
from ek import sst,A,crv
ORDER='root hips spine chest head jaw capeA capeB skirtF skirtB armL foreL handL itemL thighL shinL footL armR foreR handR itemR thighR shinR footR neck padL padR rFL uFL rSL uSL rBL uBL rFR uFR rSR uSR rBR uBR'.split()
CAPE='capeSL capeTL capeSR capeTR'.split()
CFG=dict(tam=dict(file='tam',name='HE_WarPriest',cape=False),orv=dict(file='orv',name='HE_StormMage',cape=True))
def heads(k):
    M=importlib.import_module(CFG[k]['file']); mir=A(1,-1,1); H={'root':(None,(0,0,0)),'hips':('root',(-.018,0,1.040)),'spine':('hips',(-.009,0,1.161)),'chest':('spine',(-.013,0,1.305)),'head':('neck',(-.013,0,1.640)),'jaw':('head',(.03,0,1.72)),'capeA':('chest',(-.173,0,1.526)),'capeB':('capeA',(-.26,0,.95)),'skirtF':('hips',(.181,0,1.095)),'skirtB':('hips',(-.15,0,1.095)),'neck':('chest',(-.016,0,1.560))}
    for n,s in(('L',A(1,1,1)),('R',mir)):
        for b,p,q in(('arm','chest',SH),('fore','arm',EL),('hand','fore',WR),('item','hand',FI),('thigh','hips',A(-.009,.133,.995)),('shin','thigh',A(-.029,.195,.575)),('foot','shin',A(-.062,.263,.097)),('pad','chest',A(-.045,.185,1.605))): H[b+n]=(p if p in('chest','hips') else p+n,np.asarray(q)*s)
        for c,t in zip('FSB',M.KN):
            H['r'+c+n]=('hips',M.body(A(t),A(113.))[0]*s); H['u'+c+n]=('r'+c+n,M.body(A(t),A(71.9))[0]*s)
        if CFG[k]['cape']:
            for b,(p,q) in M.CAPEJ.items(): H[b+n]=(p if p=='chest' else p+n,A(*q)*s)
    if CFG[k]['cape']: H['capeA']=('chest',A(*M.CAPEM['capeA'])); H['capeB']=('capeA',A(*M.CAPEM['capeB']))
    return H
def names(k): return ORDER+(CAPE if CFG[k]['cape'] else [])
def rig(k):
    H=heads(k); r=Rig({b:H[b] for b in names(k)}); assert r.names==names(k); return r
def table(p,V):
    f=getattr(p,'wfun',None)
    if f is not None: return f(V)
    return {p.bone:np.ones(len(V))}
def weights(p,k,V=None):
    N=names(k); V=p.v if V is None else V; W=np.zeros((len(V),len(N)))
    for b,w in table(p,V).items(): W[:,N.index(b)]+=np.clip(w,0,None)
    np.put_along_axis(W,np.argsort(-W,1)[:,3:],0,1); return W/np.maximum(W.sum(1,keepdims=True),1e-9)
class Rest(Biped):
    stride=.34
    def frame(s,clip,t): return Pose(s.rig)
    def spread(s):
        p=Pose(s.rig)
        for n,k in(('L',1),('R',-1)): p.turn('arm'+n,roll(16*k)); p.turn('pad'+n,roll(8*k))
        p.shift('itemR',y=-.5); return p
def skirts(p):
    """stand-in for the cloth engine: the coat joints follow the thighs"""
    for n in 'LR':
        for c,k in(('F',.75),('S',.35),('B',.55)):
            R=p.R['thigh'+n]; from_=__import__('scipy.spatial.transform',fromlist=['Rotation']).Rotation; v=from_.from_matrix(R).as_rotvec(); fwd=v[1]<0; k_=k*(1 if (fwd and c=='F') or (not fwd and c=='B') else .25); p.R['r'+c+n]=from_.from_rotvec(v*k_).as_matrix()
        p.R['pad'+n]=__import__('scipy.spatial.transform',fromlist=['Rotation']).Rotation.from_rotvec(.6*__import__('scipy.spatial.transform',fromlist=['Rotation']).Rotation.from_matrix(p.R['arm'+n]).as_rotvec()).as_matrix()
    return p
def P_guard(p):   # both hands on the shaft before the chest, as in the painting
    p.turn('armR',pitch(-24),roll(16)); p.turn('foreR',pitch(-78),yaw(38)); p.turn('armL',pitch(-20),roll(-16)); p.turn('foreL',pitch(-70),yaw(-42)); return p
def P_step(p):
    p.turn('thighL',pitch(-34)); p.turn('shinL',pitch(26)); p.turn('thighR',pitch(22)); p.turn('shinR',pitch(28)); p.turn('chest',yaw(10)); p.turn('armL',pitch(24)); p.turn('armR',pitch(-22)); return p
def P_raise(p):
    p.turn('armR',roll(-88),yaw(20)); p.turn('foreR',roll(-30)); p.turn('armL',roll(60),yaw(-30)); p.turn('chest',pitch(8)); return p
POSES=dict(guard=P_guard,step=P_step,raise_=P_raise)
def posed(P,k,name):
    r=rig(k); a=np.asarray(skirts(POSES[name](Pose(r))).skin())[:,:3]
    for q in P: T=np.einsum('nb,bij->nij',weights(q,k),a); q.v=np.einsum('nij,nj->ni',T[...,:3],q.v)+T[...,3]
    return P
def fig(k,out):
    M=importlib.import_module(CFG[k]['file']); r=rig(k); N=r.names; hem=.27; rd=lambda v:[round(float(x),4) for x in v]; tips={}
    for n,s in(('L',1),('R',-1)):
        for c,t in zip('FSB',M.KN): tips['u'+c+n]=rd(M.body(A(t),A(hem*100))[0]*A(1,s,1))
        if CFG[k]['cape']: tips['capeT'+n]=rd(A(*M.CAPETIP['side'])*A(1,s,1))
    if CFG[k]['cape']: tips['capeB']=rd(M.CAPETIP['mid'])
    d=dict(weapon=M.weapon_info(),names=N,nb=len(N),parent=[-1 if r.parent[b] is None else N.index(r.parent[b]) for b in N],heads=[rd(r.head[b]) for b in N],tips=tips); json.dump(d,open(out,'w'),indent=0); print(out,len(N),tips)
if __name__=='__main__': fig(sys.argv[1],sys.argv[2])
