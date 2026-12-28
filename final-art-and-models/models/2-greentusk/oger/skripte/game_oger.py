"""Greentusk ogre. python game_oger.py: painted parts -> game mesh, textures, skeleton with 30 joints (SKELETT.md + neck, toes, claws, belly)"""
import sys,os,math,copy,pickle,numpy as np,egame,kit,oger as orc
from ek import *; from oger import X0,G0; from kit import V,yaw,pitch,roll,keys,Biped,Rig,Pose
SC=.9; K=orc.K*SC; qc=orc.qc
J=dict(hips=qc(800,0,585),spine=qc(792,0,520),chest=qc(790,0,425),neck=qc(716,0,388),head=qc(674,0,386),jaw=qc(655,0,406),belly=qc(700,0,535),thigh=qc(848,88,625),shin=qc(843,116,722),foot=qc(853,118,795),toes=qc(800,132,822))
for n,s in(('L',1),('R',-1)): J.update({'arm'+n:qc(830,s*150,378),'fore'+n:qc(818,s*206,512),'hand'+n:qc(756,s*230,648),'claw'+n:qc(738,s*240,702)})
def rig():
    j={k:v*K for k,v in J.items()}; mir=lambda p,s:p*[1,s,1]; hr,hl=orc.grip(False)*K,orc.grip(True)*K
    B={'root':(None,(0,0,0)),'hips':('root',j['hips']),'spine':('hips',j['spine']),'chest':('spine',j['chest']),'head':('neck',j['head']),'jaw':('head',j['jaw']),'capeA':('chest',qc(885,0,310)*K),'capeB':('capeA',qc(925,0,420)*K),'skirtF':('hips',qc(652,0,655)*K),'skirtB':('hips',qc(945,0,602)*K)}
    for n in 'LR':
        s=1 if n=='L' else -1; B['arm'+n]=('chest',j['arm'+n]); B['fore'+n]=('arm'+n,j['fore'+n]); B['hand'+n]=('fore'+n,j['hand'+n]); B['item'+n]=('hand'+n,hl if n=='L' else hr); B['thigh'+n]=('hips',mir(j['thigh'],s)); B['shin'+n]=('thigh'+n,mir(j['shin'],s)); B['foot'+n]=('shin'+n,mir(j['foot'],s))
    B['neck']=('chest',j['neck'])
    for n in 'LR': B['toes'+n]=('foot'+n,mir(j['toes'],1 if n=='L' else -1))
    for n in 'LR': B['claw'+n]=('hand'+n,j['claw'+n])
    B['belly']=('spine',j['belly']); return Rig(B)
R=rig(); H=R.head
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1))
co=lambda P:(X0-P[:,0]/K,np.abs(P[:,1])/K,G0-P[:,2]/K)
def seg(P,S,p=5,soft=.012):
    o={}
    for b,(a,c) in S.items(): d=c-a; t=np.clip((P-a)@d/max(d@d,1e-9),0,1); o[b]=1/(np.linalg.norm(P-a-t[:,None]*d,axis=1)+soft)**p
    return o
def neckw(P):
    p,a,r=co(P); p=p+.35*np.clip(a-60,0,99); h=1-st(676,712,p); c=st(724,790,p); n=np.clip(1-h-c,0,1); return {'head':h,'neck':n,'chest':c}
def bauch(P):
    """share of the belly joint: the front around the grate"""
    p,a,r=co(P); return (1-st(655,770,p))*st(478,525,r)*(1-st(645,690,r))
def trunk(P):
    p,a,r=co(P); ch=1-st(440,515,r); hi=st(555,625,r); sp=np.clip(1-ch-hi,0,1); b=bauch(P); nw=neckw(P); f=(1-st(425,460,r))*(1-st(60,110,a)); nn=.8*(nw['neck']+nw['head'])*f
    return {'chest':ch*(1-nn)*(1-b),'neck':ch*nn*(1-b),'spine':sp*(1-b),'hips':hi*(1-b),'belly':b}
def w_body(P):
    """upright trunk by height, belly in front, legs by the nearest leg bone"""
    p,a,r=co(P); y=P[:,1]; o=trunk(P); leg=st(590,665,r)*st(8,30,a); leg=leg*(1-(1-st(700,765,p))*(1-st(662,684,r))); leg=np.maximum(leg,(r>690)*1.); L=y>0
    o={k:v*(1-leg) for k,v in o.items()}
    for n,m in(('L',L),('R',~L)):
        S={b+n:(H[b+n],H[c+n]) for b,c in(('thigh','shin'),('shin','foot'),('foot','toes'))}; S['toes'+n]=(H['toes'+n],H['toes'+n]+V(.16,0,-.01)); w=seg(P,S,6); z=sum(w.values())
        for b,x in w.items(): o[b]=leg*m*x/z
    return o
def w_belt(P): t=trunk(P); return {k:v for k,v in {**t,'hips':t['hips']+t['chest']+t['neck'],'chest':0*t['chest'],'neck':0*t['neck']}.items()}
def w_arm(n):
    s=1 if n=='L' else -1
    def f(P):
        z=P[:,2]; q=lambda b,u,d:st(-(H[b+n][2]+u),-(H[b+n][2]-d),-z); e=q('fore',.14,.14); h=q('hand',.06,.06); top=st(H['arm'+n][2]-.04,H['arm'+n][2]+.22,z)*.6
        th=(P[:,0]>H['claw'+n][0]+.055)&(s*(P[:,1]-H['hand'+n][1])<.02); c=q('claw',.03,.04)*np.where(th,.25,1.)
        return {'chest':top,'arm'+n:(1-e)*(1-top),'fore'+n:e*(1-h),'hand'+n:h*(1-c),'claw'+n:h*c}
    return f
def armshare(P): p,a,r=co(P); return (.38+.47*st(330,450,r))*st(72,185,a)*(1-.75*st(880,950,p))
def w_cape(P):
    p,y,r=co(P); a=armshare(P); back=st(850,925,p); cb=back*st(390,490,r)*.7; ca=np.clip(back*st(300,390,r)*.8-cb*.9,0,1); L=P[:,1]>0; z=1-a; ca,cb=ca*z,cb*z; nk=.35*(1-st(690,760,p))*(1-st(80,130,y))*z
    return {'armL':a*L,'armR':a*~L,'capeA':ca,'capeB':cb,'neck':nk*(1-ca-cb),'chest':np.clip(1-a-ca-cb-nk*(1-ca-cb),0,1)}
def w_fell(P):
    n=neckw(P); a=armshare(P); L=P[:,1]>0; return {**{k:v*(1-a) for k,v in n.items()},'armL':a*L,'armR':a*~L}
def w_loin(front):
    def f(P):
        r=G0-P[:,2]/K; a=st(660,735,r) if front else st(605,690,r); l=np.clip(.5+P[:,1]/.24,0,1); top=trunk(P)['belly']*(1-a) if front else 0*r; return {'belly':top,'hips':1-a-top,'skirt'+'BF'[front]:a*.75,'thighL':a*.25*l,'thighR':a*.25*(1-l)}
    return f
def w_tail(P): r=G0-P[:,2]/K; t=.55*st(620,690,r); L=P[:,1]>0; return {'hips':1-t,'thighL':t*L,'thighR':t*~L}
def w_jaw(P): p,a,r=co(P); j=st(405,417,r+.10*(p-600))*(1-st(655,712,p)); n=neckw(P); return {'jaw':j,**{k:(1-j)*v for k,v in n.items()}}
def w_kette(P): r=G0-P[:,2]/K; b=st(430,510,r)*(1-st(700,790,X0-P[:,0]/K)); return {'chest':1-b,'belly':b}
def w_kette2(P): t=trunk(P); k=st(560,604,G0-P[:,2]/K)*.5; return {'belly':1-k*1.,'hips':k}
def w_kette3(P): r=G0-P[:,2]/K; c=1-st(460,515,r); h=st(530,586,r); return {'chest':c,'hips':h,'spine':np.clip(1-c-h,0,1)}
def special(p):
    n=p.name
    if n=='body': return w_body
    if n=='arm': return w_arm(p.bone[-1])
    if n=='cape': return w_cape
    if n in('sash','knot'): return w_belt
    if n=='tail': return w_tail
    if n in('loinF','loinB'): return w_loin(n=='loinF')
    if n=='head': return w_jaw
    if n=='chain': return dict(chest=w_kette,belly=w_kette2,spine=w_kette3)[p.bone]
    if n=='unterfell' or(n=='mane' and p.bone=='chest'): return w_fell
    return p.bone
KEEP=dict(body=1.,arm=1.2,head=2.8,cape=1.2,loinF=1.2,loinB=1.2,kamin=1.2,rost=1.6,glut=.3,chain=1.3,beschlag=1.,amboss=1.1,haft=.8,knauf=.8,mane=.38,claw=2.,tusk=2.4,tooth=1.5,eye=2.,band=2.,rivet=1.,stud=1.,unterfell=.6)
keep=lambda p:KEEP.get(p.name,1.)
class Moves(Biped):
    stride=.3; crouch=.05; width=.05
    def idle(s,p,t): pass
    ready=idle
    def stance(s,p,w): pass
    def strike(s,p,t,second): pass
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(24)),('armR',roll(-24)),('thighL',roll(6)),('thighR',roll(-6)),('skirtF',pitch(-24)),('skirtB',pitch(24)))]; p.shift('itemR',y=-.9,z=.3); return p
kit.TEAM='#9c2a26'; _P=None
def make(q):
    global _P
    if _P is None:
        _P=pickle.load(open('/root/o/gemalt.pkl','rb'))
        for p in _P: p.v=p.v*SC
    return [p.copy() for p in _P]
DENS=dict(body=1.,arm=1.15,head=2.4,cape=.95,loinF=.95,loinB=.95,mane=.2,unterfell=.35,chain=.6,kamin=.95,beschlag=.9,rost=1.4,glut=.4,amboss=.85,haft=.6,knauf=.7,eye=2.5,tusk=1.6,tooth=1.2,claw=1.1,rivet=.8,sash=.8,knot=.8,tail=.7)
if __name__=='__main__':
    egame.HARD=(); egame.DENSITY.update(DENS)
    egame.export('Oger',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','560000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,detail=lambda p:p.name in('stud',),lods=tuple(n/400. for n in(128,62,26,11)),out=os.environ.get('OUTD','/root/w/outo'),gain=1.0)
