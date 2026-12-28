from leute import *
import kit; kit.RMAX=.42
import heldin as M, sitz
from tracht import grip
from kit import Rig
NAME='BH_Heroine'; OUTD='/root/w/out_heldin'; SCALE=1.054; MIRR=False
J=dict(hips=A(4,0,446),spine=A(6,0,512),chest=A(2,0,580),neck=A(-6,0,690),head=A(0,0,722),jaw=A(22,0,716),capeA=A(-80,0,632),capeB=A(-100,0,536),capeC=A(-150,0,446),capeS=A(-14,104,586),skirtF=A(80,0,484),skirtB=A(-54,0,474),arm=A(-4,89,640),fore=A(-1,117,530),hand=A(35,128,410),thigh=A(*M.HIP),shin=A(*M.KNEE),foot=A(*M.ANK),braid=A(20,40,730))
from reiter_spiel import OX
from sitz_spiel import *
R,GR,GL=reitrig(M,J); w=Sitzgewichte(J,M,GR,GL); special=w.special
KEEP=dict(kopf=3.,auge=2.5,braue=1,hand=1.6,haarkern=.3,collar=.6,lang=.9,zopfH=.7,klinge=1.8,dome=1.4,sohle=.7,stiefel=1.,aermel=.7,tunic=.9,unter=.5,schaft=1.2,kordel=.5,seil=.5,fahne=1.4,rock=.8,lappen=.8,panzer=1.2,sack=.6)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(kopf=2.6,auge=2.2,hand=1.3,haarkern=.3,collar=1.05,lang=1.3,klinge=1.1,trimL0=.9,trimR0=.9,furC0=1.05,furB0=1.05,sohle=.6,dome=1.1,unter=.5,fahne=.8,amber=1.1,sack=.7)
SMALL={'perle','ringb','kordel','amber','spross'}; DETAIL=('rivet',)
LODS=(44,15,5.); SHARES=dict(haarL=2.2,haarW=2.5,braue=1.4,furC=1.); WIDE=dict(haarL=.27,haarW=.27,braue=.54); ROWS=lambda n:dict(haarL={-1:12,0:6,1:5,2:4}[n],haarW={-1:16,0:12,1:6,2:4}[n])
LEVELS=[(1,.085,2.6,5),(2,.030,3.3,4),(3,.008,6.2,3)]; FULL=[(0,.46,.92,8)]
clips(OX)
class Moves(Reiter): sattel=Sattel('ox_ent.glb',35)
def prep(S):
    out=[]
    for p in S:
        if p.name=='kopf': p=p.copy(p.v); p.col=np.clip(p.col*1.45,0,.95)
        out.append(p)
    return out

GRAU=[('haarW','haarL'),(.040,.0195,.0100)]

OXDUNKEL=.62
