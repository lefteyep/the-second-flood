"""python rbau.py [nur]: Krabbenreiter: Gelenke, Bewegungen, Spielnetz. Alles in Spielmass (Blattmass * KR)."""
import sys,os,math,pickle,numpy as np
import kit,egame,rkrab as k
from scipy.spatial import cKDTree
from ek import *; from kit import Rig,Pose,yaw,pitch,roll,keys,V
KR=1/.87; D_=pickle.load(open('reiter_g.pkl','rb')); HD=D_['h']; GR=D_['gr']
MAP={'root':'hips','hips':'hips','jaw':'mhead','skirtF':'hips','skirtB':'hips'}
for n in 'LR': MAP.update({'thigh'+n:'hips','shin'+n:'hips','foot'+n:'hips','item'+n:'mhand'+n})
mp=lambda b:MAP.get(b,'m'+b)
def rig():
    B={'root':(None,(0,0,0)),'hips':('root',(0,0,.75)),'jaw':('hips',(1.10,0,.58))}
    for n,s in(('L',1),('R',-1)): B['eye'+n]=('hips',(1.14,s*.21,.68))
    for n,s in(('R',-1),('L',1)):
        E,W,R,kk=k.CL[n]; kk*=k.KLEIN if n=='L' else 1; T=W+R@A(.62*kk,0,0); B['arm'+n]=('hips',(.92,s*.50,.60)); B['wrist'+n]=('arm'+n,E); B['claw'+n]=('wrist'+n,W); B['pinch'+n]=('claw'+n,T+R@A(-.42*kk,0,.02*kk))
    for i in range(4):
        for n,s in(('L',1),('R',-1)): H,K,E,T,d=k.legpts(i,s); m=f'{i+1}{n}'; B['hip'+m]=('hips',H); B['knee'+m]=('hip'+m,K); B['foot'+m]=('knee'+m,E)
    P=dict(spine='hips',chest='mspine',neck='mchest',head='mneck',capeA='mchest',capeB='mcapeA',padL='mchest',padR='mchest',armL='mchest',armR='mchest',foreL='marmL',foreR='marmR',handL='mforeL',handR='mforeR')
    for b,pa in P.items(): B['m'+b]=(pa,HD[b])
    B['lance']=('mhandR',GR['R']); return Rig({b:(p,tuple(np.asarray(h,float)*KR)) for b,(p,h) in B.items()})
R=rig(); IX={n:i for i,n in enumerate(R.names)}
kit.CLIPS={}; f=0
for c,n in(('idle',64),('walk',19),('ready',48),('attack',36),('attack2',40),('hit1',16),('death',48),('awe',90),('panic',43),('brace',60),('swept',60),('swept2',70),('cheer',60)): kit.CLIPS[c]=(f,n); f+=n
kit.FRAMES=f; LOOP=('idle','walk','ready','awe','panic','brace','swept','swept2','cheer'); TIP={}
def rotabout(ax,deg):
    ax=nrm(np.asarray(ax,float)); a=math.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def align(a,b):
    a=nrm(a); b=nrm(b); v=np.cross(a,b); c=a@b; return np.eye(3) if np.linalg.norm(v)<1e-8 else rotabout(v,math.degrees(math.atan2(np.linalg.norm(v),c)))
def zang(n,d): B=k.CL[n][2]; return rotabout(np.cross(B[:,2],B[:,0]),d)
S_=.90; DU=.58
class Moves:
    stride=S_*KR
    def __init__(s,rig): s.rig=rig
    def legs(s,p,off=lambda i,n:(0,0,0)):
        for i in range(4):
            for n,sg in(('L',1),('R',-1)):
                m=f'{i+1}{n}'; H0,K0,E0,T0,d=[np.asarray(q)*(KR if j<4 else 1) for j,q in enumerate(k.legpts(i,sg))]; tip=T0+np.array(off(i,n))*KR; _,H=p.world('hip'+m); a=np.linalg.norm(K0-H0); b=np.linalg.norm(E0-K0); L=np.linalg.norm(T0-E0); mx=(a+b)*.992; E=E0+(tip-T0)*.55
                for _ in range(30):
                    v=E-H; l=np.linalg.norm(v); E=H+v*min(1,mx/l); w=E-tip; E=tip+w*L/np.linalg.norm(w)
                v=E-H; E=H+v*min(1,mx/np.linalg.norm(v)); p.reach('hip'+m,'knee'+m,'foot'+m,E,V(0,0,1)+d*.25,align(T0-E0,tip-E))
    def man(s,p,lean=0,twist=0,side=0,head=(0,0),cape=0,lance=(0,0,0),aim=(0,0),rein=(0,0,0)):
        """Reiter: Rumpf, Kopf, Umhang; rechte Hand fuehrt die Lanze (Versatz in m, aim = hoch/seitlich Grad), linke haelt die Zuegel"""
        lean=lean*.45 if lean>0 else lean*1.5      # the seat already leans about 35 degrees
        p.turn('mspine',pitch(lean*.45),yaw(twist*.4),roll(side*.5)); p.turn('mchest',pitch(lean*.55),yaw(twist*.6),roll(side*.5)); p.turn('mneck',pitch(-lean*.3+head[0]*.4),yaw(-twist*.4+head[1]*.4)); p.turn('mhead',pitch(-lean*.4+head[0]*.6),yaw(-twist*.5+head[1]*.6)); p.turn('mcapeA',pitch(-lean*.5+cape)); p.turn('mcapeB',pitch(cape*.8))
        Rh,_=p.world('hips'); W=lambda b,o:p.point('hips',R.head[b]+np.array(o)*KR); X=Rh@yaw(aim[1])@pitch(-aim[0])
        p.reach('marmR','mforeR','mhandR',W('mhandR',lance),Rh@V(-.9,-.75,-.15),X); p.reach('marmL','mforeL','mhandL',W('mhandL',rein),Rh@V(-.1,.95,-.5),Rh)
    def frame(s,c,t):
        p=Pose(s.rig); ph=2*math.pi*t; w=math.sin(ph); w2=math.sin(ph+1.1); U=KR; sh=lambda x=0,y=0,z=0:p.shift('hips',x=x*U,y=y*U,z=z*U)
        def claws(aR=0,yR=0,cR=0,pR=0,aL=0,yL=0,cL=0,pL=0): p.turn('armR',pitch(aR),yaw(yR)); p.turn('clawR',zang('R',cR)); p.turn('pinchR',zang('R',pR)); p.turn('armL',pitch(aL),yaw(yL)); p.turn('clawL',zang('L',cL)); p.turn('pinchL',zang('L',pL))
        def face(a=1.): p.turn('eyeL',roll(5*w2*a),pitch(5*w*a)); p.turn('eyeR',roll(6*w*a),pitch(-5*w2*a)); p.turn('jaw',pitch(3*math.sin(3*ph)))
        def gait(cyc,S,duty,h):
            def off(i,n):
                u=(cyc*t+.5*((i+(n=='R'))%2)+.05*i)%1
                if u<duty: return (S*(.5-u/duty),0,0)
                v=(u-duty)/(1-duty); return (S*(-.5+v*v*(3-2*v)),0,h*math.sin(math.pi*v))
            return off
        if c=='idle': sh(z=-.02+.014*w); p.turn('hips',roll(.7*w2)); face(); claws(-2*w,0,-2*w2,-3+4*w,-4*w2,0,0,-5+8*math.sin(2*ph)); s.legs(p); s.man(p,lean=1.5*w,head=(1.5*w2,14*math.sin(ph)*abs(math.sin(ph/2))),cape=1.5*w2,aim=(2+1.2*w,0),lance=(0,0,.008*w))
        elif c=='ready': sh(z=.03+.014*w); p.turn('hips',pitch(-3)); face(1.3); claws(-4-2*w,-5,-4,-12+4*w,-8+3*w2,4,0,-10+8*w); s.legs(p); s.man(p,lean=9+1.5*w,cape=2*w2,aim=(4+1.*w,0),lance=(-.05,.0,.02+.01*w))
        elif c=='walk':
            b=math.sin(2*ph); sh(z=-.03+.022*b); p.turn('hips',roll(1.8*w),pitch(1.3*math.cos(2*ph))); face(.7); claws(-2+3*b,-3,0,-3+3*w,-4*b,0,0,-4+4*w2); s.legs(p,gait(1,S_,DU,.24)); s.man(p,lean=10+2*b,side=-1.6*w,head=(-1.5*b,0),cape=9+4*math.sin(2*ph-1),aim=(4+1.2*b,0),lance=(0,0,.02+.012*b),rein=(0,0,.012*b))
        elif c=='attack':      # Lanzenstoss: Hand zurueck, Vorstoss mit Sprung aus den Beinen
            a=float(keys(t,(0,0),(.28,-1),(.42,1),(.58,.85),(1,0))); r_=max(a,0); z_=max(-a,0)
            sh(x=.20*r_-.10*z_,z=-.05*z_+.02*r_); p.turn('hips',pitch(3*r_-3*z_)); face(.4); claws(4*a,-12*abs(a),0,-6*z_,-5*r_,10*r_,0,0); s.legs(p); s.man(p,lean=17*r_-6*z_,twist=20*r_-24*z_,head=(0,0),cape=-10*a,aim=(-3*r_+3*z_,0),lance=(.17*r_-.19*z_,-.03*z_,.05*z_-.02*r_))
        elif c=='attack2':     # grosse Schere: ausholen, vorschnellen, zudruecken
            a=float(keys(t,(0,0),(.32,-1),(.46,1),(.70,.85),(1,0))); g=float(keys(t,(0,0),(.32,-20),(.44,-18),(.54,17),(.74,15),(1,0))); r_=max(a,0); z_=max(-a,0)
            sh(x=.20*r_-.12*z_,z=.03*z_-.04*r_); p.turn('hips',yaw(9*a),pitch(3*a)); face(.4); claws(-9*z_+3.5*r_,-22*z_+12*r_,-4*z_+4*r_,g,-7*a,0,0,-4); s.legs(p); s.man(p,lean=-6*a,side=-3*a,head=(0,-8*r_),cape=6*a,aim=(9*abs(a),6*r_),lance=(-.04*abs(a),0,.06*abs(a)))
        elif c=='hit1': a=float(keys(t,(0,0),(.25,1),(1,0))); sh(x=-.09*a,z=-.05*a); p.turn('hips',pitch(-3*a),roll(3*a)); claws(-5*a,0,0,5*a,-7*a,0,0,6*a); p.turn('eyeL',pitch(-28*a)); p.turn('eyeR',pitch(-32*a)); s.legs(p); s.man(p,lean=-13*a,twist=-9*a,head=(10*a,0),cape=9*a,aim=(8*a,-5*a),lance=(-.05*a,0,.02*a))
        elif c=='death':
            a=float(keys(t,(0,0),(.18,-.16),(.55,1),(.62,.95),(.70,1),(1,1))); g=float(keys(t,(0,0),(.35,0),(.78,1),(1,1))); q=max(a,0)
            sh(z=-.27*a); p.turn('hips',roll(-6*a),pitch(3*a)); claws(.5*a,10*q,2*g,10*g,-3*a,6*q,0,14*g); p.turn('eyeL',pitch(24*g)); p.turn('eyeR',pitch(18*g))
            s.legs(p,lambda i,n:tuple(np.asarray(k.legpts(i,1 if n=='L' else -1)[4])*(.05+.05*((i*2+(n=='R'))%3))*q)); s.man(p,lean=46*g,twist=10*g,side=20*g,head=(34*g,12*g),cape=-14*g,aim=(-7*g,26*g),lance=(.06*g,-.02*g,-.06*g),rein=(.03*g,0,-.12*g))
        elif c=='awe': sh(x=-.06-.03*w,z=.07+.015*w2); p.turn('hips',pitch(-7-1.2*w),roll(1.*w2)); p.turn('eyeL',pitch(-24+4*w)); p.turn('eyeR',pitch(-28-4*w2)); p.turn('jaw',pitch(8+4*math.sin(3*ph))); claws(-7-2*w,-7,-5,-13+5*w,-12+4*w2,6,0,-12+6*w); s.legs(p); s.man(p,lean=-9-2*w,head=(-13-2*w2,6*w),cape=7+4*w,aim=(13+2*w,0),lance=(-.05,0,.05),rein=(-.05,0,.03))
        elif c=='panic':
            b=math.sin(6*ph); lk=float(keys(t,(0,0),(.3,0),(.45,1),(.65,1),(.8,0),(1,0))); sh(z=-.05+.026*b); p.turn('hips',roll(2.4*math.sin(3*ph)),pitch(2+1.6*math.cos(6*ph))); claws(-6+4*b,-4,0,4*b,-7-5*b,0,0,8*b); p.turn('eyeL',pitch(18+5*b)); p.turn('eyeR',pitch(16-5*b)); s.legs(p,gait(3,1.15,.52,.27)); s.man(p,lean=24+3*b,twist=16*lk,head=(-4,58*lk),cape=22+6*b,aim=(2*b+9,0),lance=(-.03,0,.03+.02*b),rein=(.03,0,.02*b))
        elif c=='brace':
            z=.5*math.sin(11*ph)+.4*math.sin(17*ph+1); sh(z=-.19+.008*w+.003*z); p.turn('hips',pitch(2+.25*z),roll(.25*z)); claws(-3+.4*z,16,4,14,2-.5*z,-12,0,14); p.turn('eyeL',pitch(48+z)); p.turn('eyeR',pitch(44-z)); s.legs(p,lambda i,n:tuple(np.asarray(k.legpts(i,1 if n=='L' else -1)[4])*.05)); s.man(p,lean=36+.8*z,head=(18,0),cape=16+3*z,aim=(3+.4*z,0),lance=(.04,0,-.02),rein=(.04,0,-.03))
        elif c in('swept','swept2'):
            b2=c=='swept2'; p.turn('hips',yaw((-20 if b2 else 14)*math.sin(ph+.6*b2)),(pitch if b2 else roll)(360*t+9*math.sin(ph)),(roll if b2 else pitch)(18*math.sin(ph+.8)))
            for i in range(4):
                for n,sg in(('L',1),('R',-1)): d=k.legpts(i,sg)[4]; ax=np.cross([0,0,1.],d); q=i*1.7+(n=='R')*2.4; m=f'{i+1}{n}'; p.turn('hip'+m,rotabout(ax,-10+15*math.sin(ph+q)+6*math.sin(2*ph+q*1.3)),yaw(10*math.sin(2*ph+q))); p.turn('knee'+m,rotabout(ax,24+16*math.sin(ph+q-.9))); p.turn('foot'+m,rotabout(ax,14+14*math.sin(ph+q-1.6)))
            claws(10*math.sin(ph+.5),12*math.sin(ph),6*math.sin(ph-.6),-8+10*math.sin(2*ph),16*math.sin(ph+2),10*math.sin(2*ph),0,12*math.sin(2*ph+1)); p.turn('eyeL',pitch(24*math.sin(ph))); p.turn('eyeR',pitch(24*math.sin(ph+1))); p.turn('jaw',pitch(8+6*math.sin(2*ph)))
            s.man(p,lean=16*math.sin(ph+.4)+6,twist=20*math.sin(ph),side=20*math.sin(ph+1),head=(16*math.sin(ph-.7),14*w),cape=26*math.sin(ph-.8),aim=(17+7*math.sin(ph+.4),-8+7*math.sin(ph+1.5)),lance=(-.02,-.08,.06+.04*math.sin(ph)),rein=(.03,.05*w,.04))
        elif c=='cheer':
            u=.5-.5*math.cos(ph); b=math.sin(4*ph)*u; sh(z=.05*u+.012*b); p.turn('hips',pitch(-5*u)); face(); claws(-9*u,-6*u,-4*u,(-9+11*math.sin(4*ph))*u,-14*u,0,0,(-6+12*math.sin(4*ph+1))*u); s.legs(p); s.man(p,lean=-5*u,twist=-8*u,head=(-9*u,0),cape=5*b,aim=(40*u,-10*u),lance=(.04*u,-.16*u,(.30+.03*math.sin(4*ph))*u))
        return p
    def spread(s):
        p=Pose(s.rig)
        for n,sg in(('L',1),('R',-1)): p.shift('arm'+n,x=.9,y=sg*.9); p.turn('pinch'+n,zang(n,-14)); p.shift('eye'+n,z=.3); p.shift('mfore'+n,x=.0,y=sg*.0)
        p.shift('mspine',z=1.6); p.shift('lance',y=-.9,z=.4); p.shift('jaw',x=.5); return p
_T={}
def special(p):
    b=str(p.bone)
    if hasattr(p,'key'):
        def f(P):
            v0,W=_T[p.key]; i=np.arange(len(P)) if len(P)==len(v0) and np.allclose(P[::997],v0[::997],atol=1e-6) else cKDTree(v0).query(P,workers=-1)[1]; return {n:W[i,j] for n,j in IX.items() if W[:,j].any()}
        return f
    if b=='rein':
        g=GR['L']*KR
        def f(P): t=np.clip((np.linalg.norm(P-g,axis=1)-.10)/(.80*KR),0,1); return {'mhandL':1-t,'hips':t}
        return f
    return b
def parts():
    C=pickle.load(open('teile_k.pkl','rb')); o=[]; E=D_['E']
    for p in C+E: p.v=p.v*KR; o.append(p)
    import rider; g,eg,_=(None,None,None); names=list(HD)
    for n_,p in enumerate(D_['P']):
        W=np.zeros((len(p.v),len(R.names)),'f')
        for j,b in enumerate(names): W[:,IX[mp(b)]]+=p.W[:,j]
        del p.W; p.v=p.v*KR; p.key=n_; _T[n_]=(p.v,W); o.append(p)
    return o
def ground():
    M=Moves(R)
    for c,(a,n) in kit.CLIPS.items():
        z=[]; sl=[]
        for i in range(n):
            p=M.frame(c,i/(n-1)); z+=[p.point(f'foot{j+1}{m}',np.asarray(k.legpts(j,s_)[3])*KR)[2] for j in range(4) for m,s_ in(('L',1),('R',-1))]
        l=np.abs(M.frame(c,0).skin()-M.frame(c,1.).skin()).max(); print(c,'Spitzen z',round(min(z),3),round(max(z),3),'Schleife' if c in LOOP else '',round(float(l),4))
    # Rutschen der Standbeine beim Laufen
    n=40; e=[]
    for j in range(4):
        for m,s_ in(('L',1),('R',-1)):
            for i in range(n):
                t=i/n; u=(t+.5*((j+(m=='R'))%2)+.05*j)%1
                if u<DU: q=M.frame('walk',t).point(f'foot{j+1}{m}',np.asarray(k.legpts(j,s_)[3])*KR); e.append(np.linalg.norm(q-(np.asarray(k.legpts(j,s_)[3])*KR+[S_*(.5-u/DU)*KR,0,0])))
    print('Gelenke',len(R.names),'Standfehler Laufen max/mittel m',round(max(e),3),round(np.mean(e),3),'Tempo m/s',round(S_*KR/(DU*18/30),2))
KEEP=dict(claw=2.2,tooth=1.5,leg=1.7,joint=.35,carapace=1.1,plate2=1.1,blanket=.9,body=.45,strap=.7,seat=1.,mouth=1.6,eye=1.5,stalk=1.,spike=1.4,feeler=1.,
 helm=2.6,visor=2.4,hood=.5,scarf=1.8,mantel=1.5,chest=1.3,chestrim=1.3,pad=1.9,lame=1.4,jerkin=.3,mail=1.1,sleeve=.7,vambrace=1.4,glove=1.8,handplate=1.6,trousers=.8,boot=1.,sole=.6,greave=1.4,tasset=1.1,schurzV=.9,schurzH=.7,blade=2.6,haft=1.4,rope=.9,buckle=1.6)
def bauteile():
    '''feine Teile, Reiter auf etwa 5 Mio. Flaechen gebracht (Gewichte wandern mit)'''
    import red
    P=parts()
    for p in P:
        if hasattr(p,'key'):
            p.name={'cape':'mantel','loinF':'schurzV','loinB':'schurzH'}.get(p.name,p.name)
            v0,W=_T[p.key]
            if len(p.f)>12000:
                v,f=red.reduce(p.v,p.f,max(12000,int(len(p.f)*.45))); i=cKDTree(v0).query(v,workers=-1)[1]
                for a in('col','rough','metal','team','glow'): setattr(p,a,getattr(p,a)[i])
                p.v=v; p.f=f; _T[p.key]=(v,W[i])
    print('Flaechen',sum(len(p.f) for p in P),flush=True); return P
if __name__=='__main__':
    ground()
    if 'nur' in sys.argv: sys.exit()
    kit.SCALE=1.8; kit.TEAM='#1c7f7b'; import yunfold; kit.unfold=yunfold.unfold; egame.unfold=yunfold.unfold
    egame.DENSITY.update(dict(claw=1.3,carapace=1.,plate2=.9,blanket=.9,seat=1.,body=.5,leg=1.,barnacle=.7,joint=.4,mouth=1.2,eye=1.2,stalk=1.,spike=.8,tooth=.9,feeler=.5,strap=.9,
     helm=2.4,visor=2.2,scarf=1.6,mantel=1.3,chest=1.5,chestrim=1.4,pad=1.7,lame=1.4,vambrace=1.4,greave=1.3,glove=1.3,handplate=1.4,hood=.5,jerkin=.4,boot=.9,sole=.4,trousers=.8,mail=1.2,blade=1.5,haft=.8,rope=.7,sleeve=.8,tasset=1.2,schurzV=1.,schurzH=.8))
    T=int(os.environ.get('TRIS','400000')); egame.export('Reiter',lambda q:bauteile(),R,Moves(R),special,lambda p:KEEP.get(p.name,1.),tris=T,size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,fast='fast' in sys.argv,detail=lambda p:p.name in('barnacle','rivet','ring','barn','buckle'),lods=(.40,.13,.04),out='/root/r/out',gain=1.)
