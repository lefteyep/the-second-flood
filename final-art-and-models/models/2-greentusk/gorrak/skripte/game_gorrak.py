"""Gorrak Boarskull. python game_gorrak.py: painted parts -> game mesh, textures, skeleton with 30 joints (SKELETT.md + neck, toes, claws, belly), trial movements"""
import sys,os,math,copy,numpy as np,egame,kit,gorrak as orc
from ek import *; from gorrak import qc,K,X0,G0; from kit import V,yaw,pitch,roll,keys,Biped,Rig,Pose
J=dict(hips=qc(780,0,565),spine=qc(772,0,505),chest=qc(755,0,415),neck=qc(668,0,330),head=qc(620,0,322),jaw=qc(602,0,374),belly=qc(715,0,520),thigh=qc(796,62,602),shin=qc(752,97,684),foot=qc(828,109,786),toes=qc(768,113,826))
for n,s in(('L',1),('R',-1)): J.update({'arm'+n:qc(756,s*140,338),'fore'+n:qc(735,s*192,503),'hand'+n:qc(692,s*198,652),'claw'+n:qc(690,s*204,708)})
def rig():
    j={k:v*K for k,v in J.items()}; mir=lambda p,s:p*[1,s,1]; hr,hl=orc.gripR()*K,orc.gripL()*K
    B={'root':(None,(0,0,0)),'hips':('root',j['hips']),'spine':('hips',j['spine']),'chest':('spine',j['chest']),'head':('neck',j['head']),'jaw':('head',j['jaw']),'capeA':('chest',qc(850,0,300)*K),'capeB':('capeA',qc(880,0,430)*K),'skirtF':('hips',qc(655,0,555)*K),'skirtB':('hips',qc(860,0,560)*K)}
    for n in 'LR':
        s=1 if n=='L' else -1; B['arm'+n]=('chest',j['arm'+n]); B['fore'+n]=('arm'+n,j['fore'+n]); B['hand'+n]=('fore'+n,j['hand'+n]); B['item'+n]=('hand'+n,hl if n=='L' else hr); B['thigh'+n]=('hips',mir(j['thigh'],s)); B['shin'+n]=('thigh'+n,mir(j['shin'],s)); B['foot'+n]=('shin'+n,mir(j['foot'],s))
    B['neck']=('chest',j['neck'])
    for n in 'LR': B['toes'+n]=('foot'+n,mir(j['toes'],1 if n=='L' else -1))
    for n in 'LR': B['claw'+n]=('hand'+n,j['claw'+n])
    B['belly']=('spine',j['belly']); return Rig(B)
R=rig()
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1))
def seg(P,S,p=5,soft=.012):
    o={}
    for b,(a,c) in S.items(): d=c-a; t=np.clip((P-a)@d/max(d@d,1e-9),0,1); o[b]=1/(np.linalg.norm(P-a-t[:,None]*d,axis=1)+soft)**p
    return o
H=R.head
def neckw(P):
    p=X0-P[:,0]/K; h=1-st(628,662,p); c=st(676,735,p); n=np.clip(1-h-c,0,1); return {'head':h,'neck':n,'chest':c}
def w_body(P):
    """upright trunk by height, belly in front, legs by the nearest leg bone"""
    p=X0-P[:,0]/K; r=G0-P[:,2]/K; y=P[:,1]
    ch=1-st(425,490,r); hi=st(535,600,r); sp=np.clip(1-ch-hi,0,1); be=.55*sp*(1-st(690,770,p)); nk=neckw(P); f=1-st(380,425,r); nn=(nk['neck']+nk['head'])*f
    o={'chest':ch*(1-nn),'spine':(sp-be)*(1-nn),'belly':be*(1-nn),'hips':hi*(1-nn),'neck':nn}
    leg=st(585,650,r)*st(.02,.09,np.abs(y)); leg=np.maximum(leg,(r>672)*1.); L=y>0
    for n,m in(('L',L),('R',~L)):
        S={b+n:(H[b+n],H[c+n]) for b,c in(('thigh','shin'),('shin','foot'),('foot','toes'))}; S['toes'+n]=(H['toes'+n],H['toes'+n]+V(.16,0,-.01)); w=seg(P,S,6); z=sum(w.values()); a=leg*m
        for b,x in w.items(): o[b]=a*x/z
    for k in('chest','spine','belly','hips','neck'): o[k]=o[k]*(1-leg)
    return o
def w_arm(n):
    s=1 if n=='L' else -1
    def f(P):
        z=P[:,2]; e=st(H['fore'+n][2]+.09,H['fore'+n][2]-.09,-z*-1) if False else st(-(H['fore'+n][2]+.13),-(H['fore'+n][2]-.13),-z); h=st(-(H['hand'+n][2]+.05),-(H['hand'+n][2]-.05),-z); top=st(H['arm'+n][2]-.05,H['arm'+n][2]+.20,z)*.6
        kx=H['claw'+n]; th=(P[:,0]-H['hand'+n][0]> .115)&(s*(P[:,1]-H['hand'+n][1])<.0); c=st(-(kx[2]+.02),-(kx[2]-.035),-z)*np.where(th,.25,1.)
        return {'chest':top,'arm'+n:(1-e)*(1-top),'fore'+n:e*(1-h),'hand'+n:h*(1-c),'claw'+n:h*c}
    return f
ARM_=.42      # share of the arm in what lies on the shoulder: shawl and iron pieces move together
def w_cape(P):
    y=np.abs(P[:,1])/K; p=X0-P[:,0]/K; r=G0-P[:,2]/K; a=(ARM_+.25*st(330,430,r))*st(92,150,y)*(1-st(820,880,p)); back=st(790,860,p); cb=back*st(390,480,r)*.8; ca=np.clip(back*st(280,380,r)*.9-cb*.9,0,1); a=a*(1-.6*back); L=P[:,1]>0; nk=.5*(1-st(640,690,p))*(1-st(380,430,r))*(1-a); z=np.clip(1-a,0,1); ca,cb=ca*z,cb*z
    return {'armL':a*L,'armR':a*~L,'capeA':ca,'capeB':cb,'neck':nk*(1-ca-cb),'chest':np.clip(1-a-ca-cb-nk*(1-ca-cb),0,1)}
def w_lang(P):
    p=X0-P[:,0]/K; r=G0-P[:,2]/K; ch=1-st(330,430,r); cb=st(430,560,r); ca=np.clip(1-ch-cb,0,1); side=(1-st(800,880,p)); t=.45*cb*side*st(540,640,r); L=P[:,1]>0; h=.30*cb*side*(1-st(540,640,r)); cb=cb-t-h
    return {'chest':ch,'capeA':ca,'capeB':cb,'hips':h,'thighL':t*L,'thighR':t*~L}
def w_loin(P): r=G0-P[:,2]/K; a=st(560,640,r); l=np.clip(.5+P[:,1]/.20,0,1); return {'hips':1-a,'skirtF':a*.7,'thighL':a*.3*l,'thighR':a*.3*(1-l)}
def w_jaw(P): r=G0-P[:,2]/K; p=X0-P[:,0]/K; j=st(371+0*r,384,r)*(1-st(585,640,p)); n=neckw(P); return {'jaw':j,'head':(1-j)*n['head'],'neck':(1-j)*n['neck'],'chest':(1-j)*n['chest']}
def w_kette(P): r=G0-P[:,2]/K; b=st(415,490,r); return {'chest':1-b,'belly':b}
def w_mane(P):
    n=neckw(P); p=X0-P[:,0]/K; r=G0-P[:,2]/K; ca=.6*st(860,930,p)*st(200,330,r); return {**{k:v*(1-ca) for k,v in n.items()},'capeA':ca}
def special(p):
    if p.name=='body': return w_body
    if p.name=='arm': return w_arm(p.bone[-1])
    if p.name=='cape': return w_cape
    if p.name=='capelang': return w_lang
    if p.name=='loinF': return w_loin
    if p.name=='head': return w_jaw
    if p.name=='anvil': return lambda P,b=p.bone:{b:np.full(len(P),ARM_),'chest':np.full(len(P),1-ARM_)}
    if p.name=='chain' and p.bone=='chest' and not getattr(p,'oben',0) and p.v[:,2].min()<(G0-430)*K: return w_kette
    if p.name=='mane' and p.bone=='chest': return w_mane
    return p.bone
KEEP=dict(body=1.0,arm=1.25,head=2.8,schaedel=1.8,cape=1.1,capelang=1.,loinF=1.2,anvil=1.1,ofentuer=1.1,glut=.5,chain=1.3,schiene=1.,axeblade=1.1,axehead=1.1,haft=.8,knauf=.8,mane=.55,claw=2.,tusk=2.2,tooth=1.5,eye=2.,band=2.,wrap=1.1,rivet=1.,stud=1.,zunge=.8)
keep=lambda p:KEEP.get(p.name,1.)
class Moves(Biped):
    """trial poses after the fighting-pose sheet; the real movements come from the animation thread"""
    stride=.34; crouch=.07; width=.05
    def hold(s,p,n,at,k,bend): p.reach('arm'+n,'fore'+n,'hand'+n,V(*at),V(*bend),k)
    def arms(s,p,w=0,R_=(.42,-.62,1.60),L_=(.66,.34,1.03),rp=-128,ry=6):
        C,T=p.world('chest'); f=lambda a:T+C@(V(*a)-s.rig.head['chest'])
        s.hold(p,'R',f((R_[0],R_[1],R_[2]+w)),C@yaw(ry)@pitch(rp),C@V(-.2,-1,-.5)); s.hold(p,'L',f((L_[0],L_[1],L_[2]+w)),C@yaw(18)@pitch(-88),C@V(-.3,1,-.8))
    def base(s,p,t,a=1.):
        w=math.sin(2*math.pi*t); p.shift('hips',z=-.13-.008*w); p.turn('hips',yaw(-8)); p.turn('chest',pitch(4+1.2*w),yaw(-6)); p.turn('neck',pitch(-4)); p.turn('head',yaw(12),pitch(-3-w)); p.turn('capeA',pitch(3+2*w)); s.legs(p,(.20,.06,0),(-.17,-.06,0),0,6)
    def idle(s,p,t): s.base(p,t); s.arms(p,.008*math.sin(2*math.pi*t),(.40,-.56,.98),(.60,.40,.98),-38,0)
    def ready(s,p,t): s.base(p,t); s.arms(p,.008*math.sin(2*math.pi*t))
    def stance(s,p,w): s.arms(p,.008*w,(.40,-.56,1.02),(.62,.36,1.0),-45,0)
    def strike(s,p,t,second): 
        at=keys(t,(0,(.42,-.62,1.60)),(.28,(.05,-.60,1.92)),(.45,(.78,-.25,.80)),(.62,(.74,-.15,.62)),(1,(.42,-.62,1.60))); s.arms(p,0,tuple(at),(.62,.40,1.0),float(keys(t,(0,-128),(.28,-165),(.45,5),(.62,28),(1,-128))),6)
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(26)),('armR',roll(-26)),('thighL',roll(6)),('thighR',roll(-6)),('skirtF',pitch(-24)),('skirtB',pitch(24)))]; p.shift('itemL',y=.9,z=.6); p.shift('itemR',y=-.9,z=.3); return p
kit.TEAM='#9c2a26'
_P=None
def make(q):
    global _P
    if _P is None:
        _P=__import__('pickle').load(open('/root/w/painted_g.pkl','rb'))
    return [p.copy() for p in _P]
if __name__=='__main__':
    egame.HARD=(); egame.DENSITY.update(dict(schaedel=1.8,ofentuer=1.2,glut=.4,schiene=.95,axeblade=1.,axehead=.9,haft=.7,knauf=.8,wrap=.8,body=.8,arm=1.05,head=2.3,cape=.95,capelang=.85,loinF=1.,mane=.24,chain=.65,anvil=1.05,eye=2.5,tusk=1.6,tooth=1.2,claw=1.1,rivet=.8))
    egame.export('Gorrak',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','450000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,detail=lambda p:p.name in('stud',),lods=tuple(n/395. for n in(154,96,64,48,30,20,12,8)),out=os.environ.get('OUTD','/root/w/outg'),gain=1.0)
