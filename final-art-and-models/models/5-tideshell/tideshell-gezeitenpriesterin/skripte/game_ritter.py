"""python game_ritter.py : knight on his war horse, sculpt -> game mesh, textures, one skeleton of 57 joints (0-23 rider, 24-56 horse)."""
import sys,os,numpy as np,game,egame,ritter
def special(p): return p.wfun if hasattr(p,'wfun') else p.bone
KEEP={'inner':.12,'feather':.75,'mane':.55,'tail':.5,'coat':1.,'kopf':1.6,'auge':1.2,'helm':1.5,'hand':1.2,'tunic':.8,'mail':.6,'decke':.7,'sash':.8,'sattel':.7,'fahne':.7,'trouser':.5,'sole':.35,'hoof':.7,'schaft':.8,'rivets':.6,'strap':.8}
if __name__=='__main__':
    egame.NOCULL.update(('sleeve','tunic','sash','mail','trouser','coat','decke','fahne','mane','tail','ohr','hand','strap')); egame.DENSITY.update({'helm':1.5,'kopf':1.4,'auge':1.6,'feather':.9,'inner':.1,'sole':.3,'trouser':.6,'coat':.8,'mane':.7,'tail':.6,'mail':.8,'decke':.9,'hoof':.7,'fahne':.9}); r=ritter.rig(); print(len(r.names))
    egame.export('Knight',lambda q:list(ritter.voll(q)),r,game.Moves(r),special,lambda p:KEEP.get(p.name,1.),tris=int(os.environ.get('TRIS','420000')),size=4096,qh=float(os.environ.get('QH','.3')),ql=.2,detail=lambda p:False,lods=(.2286,.08,.02),out=os.environ.get('OUTD','/root/w/rb1'),gain=1.0)
