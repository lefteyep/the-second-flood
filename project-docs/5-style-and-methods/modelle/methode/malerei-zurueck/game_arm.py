"""python game_arm.py [fast] : crossbowman, sculpt -> game mesh, textures, skeleton (27 joints: the Footman's 24, then string, limbL, limbR)."""
import sys,os,numpy as np,game,egame,arm,foot; from kit import *; import kit
at=foot.FI*[1,-1,1]; W=lambda s,r,u:V(*(at+(arm.SWA*(s-arm.GRIP[0])+arm.RTV*r+arm.UPV*(u-arm.GRIP[1]))*arm.KB))
def rig():
    r0=game.rig(); B={n:(r0.parent[n] if hasattr(r0,'parent') and isinstance(r0.parent,dict) else None,r0.head[n]) for n in r0.names}; return B
def bones():
    keep=[]; R=game.Rig; game.Rig=lambda B:keep.append(B) or R(B)
    game.rig(); game.Rig=R; B=dict(keep[0]); L=arm.LSIGN; B['string']=('itemR',W(217,0,9)); B['limbL']=('itemR',W(352,18*L,-12)); B['limbR']=('itemR',W(352,-18*L,-12)); return R(B)
def special(p): return p.wfun if hasattr(p,'wfun') else p.bone
KEEP={'face':2.6,'eye':1.2,'hair':.35,'hood':1.3,'hand':1.8,'inner':.12,'neck':.4,'lace':.3,'nock':.4,'bolt':.5,'trouser':.7,'sole':.35,'boot':.85,'rivets':.8,'padstud':1.,'buckle':.8,'stock':.7,'string':.6,'jacket':.8,'seat':.12,'wrist':.4,'faden':1.2}
if __name__=='__main__':
    egame.NOCULL.update(('sleeve','cowl','sash','jacket','hood','seat','wrist','trouser','faden')); egame.DENSITY.update({'face':2.6,'eye':1.6,'hand':1.4,'hood':1.15,'cowl':1.1,'feather':1.1,'inner':.1,'sole':.35,'trouser':.8,'jacket':1.,'hair':.6,'neck':.6,'sleeve':.9,'prod':.9,'seat':.2,'wrist':.7}); r=bones(); print(r.names); C={}
    def make(q): return [p for p in arm.voll(q)]
    print({n:np.round(np.array(W(*k)),4).tolist() for n,k in dict(string_drawn=(217,0,9),string_relaxed=(285,0,-2),grip=(150,0,-26),butt=(0,0,-38),front_hand=(290,0,-42),stirrup=(428,0,-14),bolt_tip=(382,0,8.6),bolt_tail=(216,0,10.5)).items()},'direction',np.round(arm.SWA,4),'up',np.round(arm.UPV,4))
    egame.export('Crossbow',make,r,game.Moves(r),special,lambda p:KEEP.get(p.name,1.),tris=int(os.environ.get('TRIS','330000')),size=int(os.environ.get('SIZE','4096')),qh=float(os.environ.get('QH','.5')),ql=.3,fast='fast' in sys.argv,detail=lambda p:False,lods=(.2909,.10,.026),out=os.environ.get('OUTD','/root/w/ab1'),gain=1.0)
