"""python sexport.py tam|orv OUT : game mesh with head in ONE mesh, seven levels, one texture set. Env: TRIS SIZE QH QL"""
import sys,os,importlib,numpy as np,ek,kit,srig,skopf,segame
E=os.environ.get; K,OUT=sys.argv[1:3]; M=importlib.import_module(K); QL=float(E('QL','.22')); QH=float(E('QH','.36')); skopf.GAME=True
def make(q):
    skopf.LOW=q<=QL+1e-6; P=M.make(q)
    for p in P: p.v=np.nan_to_num(p.v); p.col=np.clip(np.nan_to_num(p.col),0,1.5)
    return P
def special(p):
    class S: pass
    s=S(); s.bone=p.bone; s.wfun=getattr(p,'wfun',None); N=srig.names(K)
    def f(V): W=srig.weights(s,K,V); return {b:W[:,i] for i,b in enumerate(N) if W[:,i].any()}
    return f
KEEP=dict(spark=8.,inner=.03,padfloor=.10,trouser=.12,seat=.05,skin=9.,eye=5.,lash=5.,locks=3.2,hand=2.6,feather=.95,emblem=2.5,clasp=2.5,buckle=2.2,rivets=2.,fransen=1.2,faden=1.4,coat=.85,hood=1.,collar=1.6,hammer=1.2,shaft=1.,cap=1.5,strap=.9,sole=.5,boot=.8,panel=.7,sleeve=.9,cape=.7)
DENS=dict(spark=1.,inner=.15,padfloor=.25,trouser=.3,seat=.15,skin=2.6,eye=2.6,lash=.6,locks=.8,hand=1.4,feather=1.05,emblem=2.,clasp=1.9,buckle=1.3,fransen=.5,faden=.4,coat=.85,hood=1.,collar=1.5,hammer=1.2,shaft=1.,cap=1.2,sole=.4,boot=.8,panel=1.05,wrist=1.,vambrace=1.1,cape=.8)
if __name__=='__main__':
    segame.DENSITY.update(DENS); r=srig.rig(K); segame.export(srig.CFG[K]['name'],make,r,srig.Rest(r),special,lambda p:KEEP.get(p.name,1.),tris=int(E('TRIS','340000')),size=int(E('SIZE','4096')),qh=QH,ql=QL,detail=lambda p:False,lods=(.46,.25,.13,.07,.035,.014),out=OUT,gain=1.)
