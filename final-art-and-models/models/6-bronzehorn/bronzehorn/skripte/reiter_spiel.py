from leute import *
import kit; kit.RMAX=.42
import reiter as M, sitz
from tracht import grip
from kit import Rig
NAME='BH_Rider'; OUTD='/root/w/out_reiter'; SCALE=1.; MIRR=False
J=dict(hips=A(4,0,446),spine=A(6,0,515),chest=A(2,0,585),neck=A(-10,0,684),head=A(-8,0,720),jaw=A(16,0,714),capeA=A(-84,0,640),capeB=A(-104,0,540),capeC=A(-150,0,450),capeS=A(-14,112,590),skirtF=A(86,0,490),skirtB=A(-58,0,480),arm=A(-6,102,639),fore=A(-2,129,530),hand=A(34,138,414),thigh=A(*M.HIP),shin=A(*M.KNEE),foot=A(*M.ANK),braid=A(16,48,730))

J=M.hoch(None,J)
import kit
OX=dict(walk=37,trot=21,run=18,run2=18,idle=121,idle2=151,idle3=121,ready=61,ready2=91,ready3=97,attack=36,attack2=38,attack3=38,attack4=46,cast=50,victory=121,victory2=121,hit1=13,hit2=13,hithard=28,block1=15,block2=15,death=58,death2=54,awe=91,panic=61,brace=61,swept=61,swept2=71)
from sitz_spiel import *
R,GR,GL=reitrig(M,J); w=Sitzgewichte(J,M,GR,GL); special=w.special
KEEP=dict(kopf=3.,auge=2.5,braue=1,hand=1.6,haarkern=.3,collar=.6,lang=.9,zopfV=.8,zopfH=.7,klinge=1.8,dome=1.4,sohle=.7,stiefel=1.,aermel=.7,tunic=.6,unter=.5,schaft=1.2,kordel=.5,zuegel=.4,fahne=1.4,kappe=1.,band0=.4,rock=.8,lappen=.8)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(kopf=2.6,auge=2.2,hand=1.3,haarkern=.3,collar=1.05,klinge=1.1,trimL0=.9,trimR0=.9,furC0=1.05,sohle=.6,dome=1.1,unter=.5,fahne=.8,amber=1.1)
SMALL={'perle','ringb','kordel','spange','amber','knopf'}; DETAIL=('rivet',)
LODS=(42,14,4.6); SHARES=dict(haarL=2.7,bart=2.6,braue=1.4,zopfV=.9,quaste=.9,furK=1.1); WIDE=dict(haarL=.27,bart=.54,braue=.54,zopfV=.54,quaste=.54); ROWS=lambda n:dict(haarL={-1:12,0:6,1:5,2:4}[n])
LEVELS=[(1,.085,2.6,5),(2,.030,3.3,4),(3,.008,6.2,3)]; FULL=[(0,.46,.92,8)]
clips(OX)
class Moves(Reiter): sattel=Sattel('ox_ent.glb',35)
