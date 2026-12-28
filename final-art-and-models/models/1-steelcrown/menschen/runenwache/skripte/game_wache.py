"""python game_hal.py : rune guard, sculpt -> game mesh, textures, the Footman's 24 joints."""
import sys,os,numpy as np,game,egame,wache
def special(p): return p.wfun if hasattr(p,'wfun') else p.bone
KEEP={'platte':.8,'griff':.8,'tunic':.7,'klammer':.6,'vambrace':1.,'face':2.6,'eye':1.2,'hair':.45,'glove':1.4,'inner':.12,'neck':.3,'trouser':.4,'sole':.35,'boot':.8,'rivets':.6,'buckle':.8,'jacket':.7,'seat':.12,'faden':1.,'helm':1.5,'feather':.7,'schaft':.7,'huelse':1.2,'axt':1.6,'sash':1.}
if __name__=='__main__':
    egame.NOCULL.update(('tunic','sleeve','sash','jacket','seat','trouser','faden','glove')); egame.DENSITY.update({'platte':1.1,'griff':1.,'tunic':.8,'klammer':.7,'face':2.6,'eye':1.6,'glove':1.1,'helm':1.5,'feather':.95,'inner':.1,'sole':.35,'trouser':.5,'jacket':.85,'hair':.6,'neck':.4,'sleeve':.9,'seat':.2,'axt':1.6,'schaft':.7,'huelse':1.2}); r=game.rig(); print(r.names)
    egame.export('RuneGuard',lambda q:list(wache.voll(q)),r,game.Moves(r),special,lambda p:KEEP.get(p.name,1.),tris=int(os.environ.get('TRIS','360000')),size=4096,qh=float(os.environ.get('QH','.42')),ql=.28,detail=lambda p:False,lods=(.2667,.09,.024),out='/root/w/rw1',gain=1.0)
