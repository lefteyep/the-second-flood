"""python game_kanone.py : fire cannon on runners, sculpt -> game mesh, textures, 8 joints."""
import sys,os,numpy as np,game,egame,kanone
def special(p): return p.wfun if hasattr(p,'wfun') else p.bone
KEEP={'rohr':1.3,'inner':.12,'feather':.8,'balken':.8,'kufe':.9,'eisen':.9,'seil':1.,'sash':1.,'rivets':.5,'faden':1.}
if __name__=='__main__':
    egame.NOCULL.update(('sash','faden','seil')); egame.DENSITY.update({'rohr':1.2,'feather':1.,'inner':.1,'balken':1.,'kufe':1.,'eisen':.9,'seil':1.}); r=kanone.rig(); print(r.names)
    egame.export('Cannon',lambda q:list(kanone.voll(q)),r,kanone.Bew(r),special,lambda p:KEEP.get(p.name,1.),tris=int(os.environ.get('TRIS','320000')),size=4096,qh=float(os.environ.get('QH','.8')),ql=.35,detail=lambda p:False,lods=(.3,.1,.03),out='/root/w/fk1',gain=1.0)
