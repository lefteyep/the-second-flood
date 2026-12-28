"""python game_kanone_m.py : fire cannon with its two men -> game mesh, textures, 56 joints."""
import sys,os,numpy as np,game,egame,kanone_m,game_hal,game_kanone
def special(p): return p.wfun if hasattr(p,'wfun') else p.bone
K={**game_hal.KEEP,**game_kanone.KEEP,'stange':.8,'lunte':.8,'hood':1.,'hand':1.4,'cowl':.9,'wrist':.6}
D={'face':2.3,'eye':1.6,'glove':1.0,'helm':1.3,'feather':.85,'inner':.1,'sole':.35,'trouser':.5,'jacket':.85,'hair':.6,'neck':.4,'sleeve':.9,'seat':.2,'rohr':1.1,'balken':.75,'kufe':.75,'eisen':.75,'seil':.8,'stange':.7,'lunte':.7,'hand':1.2,'hood':1.,'cowl':1.,'wrist':.6}
if __name__=='__main__':
    egame.NOCULL.update(('sleeve','sash','jacket','seat','trouser','faden','glove','seil','hood','cowl','wrist')); egame.DENSITY.update(D); r=kanone_m.rig(); print(r.names)
    egame.export('Cannon',lambda q:list(kanone_m.voll(q)),r,kanone_m.Bew(r),special,lambda p:K.get(p.name,1.),tris=int(os.environ.get('TRIS','420000')),size=4096,qh=float(os.environ.get('QH','.45')),ql=.30,detail=lambda p:False,lods=(.25,.085,.024),out='/root/w/fk2',gain=1.0)
