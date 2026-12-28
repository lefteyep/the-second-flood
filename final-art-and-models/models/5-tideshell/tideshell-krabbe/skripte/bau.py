"""python bau.py: Teile -> Spielnetz, Texturen, 43 Gelenke, erste Bewegungen (fig + Texturen in out/)"""
import sys,os,math,numpy as np,kit,egame,krabbe as k
from ek import *; from kit import Rig,Pose,yaw,pitch,roll,keys,V
def rig():
    B={'root':(None,(0,0,0)),'hips':('root',(0,0,1.5)),'jaw':('hips',(1.45,0,1.6))}
    for n,s in(('L',1),('R',-1)): B['eye'+n]=('hips',(1.42,s*.42,1.70))
    for n,s in(('R',-1),('L',1)):
        E,W,R,kk=k.CL[n]; T=W+R@A(.62*kk,0,0)
        B['arm'+n]=('hips',(1.22,s*.72,1.38)); B['wrist'+n]=('arm'+n,E); B['claw'+n]=('wrist'+n,W); B['pinch'+n]=('claw'+n,T+R@A(-.05*kk,0,.40*kk))
    for i in range(4):
        for n,s in(('L',1),('R',-1)): H,K,E,T,d=k.legpts(i,s); m=f'{i+1}{n}'; B['hip'+m]=('hips',H); B['knee'+m]=('hip'+m,K); B['foot'+m]=('knee'+m,E)
    z=k.Z0+.10; B['gun']=('hips',(-.12,0,z+.55)); B['bolt']=('gun',(0,0,z+.79)); B['flag']=('hips',(-1.02,0,2.45)); B['cloth']=('flag',(-1.02,0,4.15)); B['crewL']=('hips',(-.28,.80,2.35+k.HOCH)); B['crewR']=('hips',(-.28,-.80,2.35+k.HOCH)); return Rig(B)
R=rig()
kit.CLIPS={}; f=0
for c,n in(('idle',64),('walk',25),('ready',48),('attack',45),('attack2',42),('hit1',16),('death',48),('awe',90),('panic',49),('brace',60),('swept',60),('swept2',70)): kit.CLIPS[c]=(f,n); f+=n
kit.FRAMES=f; LOOP=('idle','walk','ready','awe','panic','brace','swept','swept2')
def zang(n,d): B=k.CL[n][2]; return rotabout(np.cross(B[:,2],B[:,0]),d)      # Drehung in der Ebene der Schere, plus = zu
HU=dict(np.load('huelle.npz')) if os.path.exists('huelle.npz') else {}      # Huellpunkte der Scheren (huelle.py, nach krabbe.py)
class Moves:
    stride=1.25
    def __init__(s,rig): s.rig=rig
    def legs(s,p,off=lambda i,n:(0,0,0),lift=None):
        for i in range(4):
            for n,sg in(('L',1),('R',-1)):
                m=f'{i+1}{n}'; E=s.rig.head['foot'+m]; d=k.dirv(k.LEGS[i]*sg); o=V(*off(i,n)); p.reach('hip'+m,'knee'+m,'foot'+m,E+o,V(0,0,1)+d*.3,np.eye(3) if lift is None else lift(i,n,d))
    def frame(s,c,t):      # Scheren nie im Boden: Arm so weit anheben, dass der tiefste Punkt 3 cm darueber bleibt
        p=s.frame_(c,t)
        if c in('swept','swept2'): return p
        for n in 'RL':
            lo=lambda A:min((HU[b]@A[s.rig.names.index(b)][:3,:3].T+A[s.rig.names.index(b)][:3,3])[:,2].min() for b in('claw'+n,'pinch'+n))
            for _ in range(8):
                z=lo(p.skin())
                if z>=.028: break
                p.turn('arm'+n,pitch(-max((.032-z)*20,.15)))
        return p
    def frame_(s,c,t):
        p=Pose(s.rig); w=math.sin(2*math.pi*t); w2=math.sin(2*math.pi*t+1.1)
        def breathe(a=1.): p.shift('hips',z=-.05+.025*w*a); p.turn('hips',roll(.8*w2*a)); p.turn('eyeL',roll(5*w2*a),pitch(4*w*a)); p.turn('eyeR',roll(6*w*a),pitch(-5*w2*a)); p.turn('jaw',pitch(3*math.sin(6*math.pi*t))); p.turn('flag',pitch(.8*w)); p.turn('cloth',pitch(4*w2)); p.turn('crewL',pitch(1.4*w)); p.turn('crewR',pitch(1.4*w2))
        if c=='idle': breathe(); p.turn('armR',pitch(-2.5*w)); p.turn('clawR',zang('R',-2*w2)); p.turn('pinchR',zang('R',4+4*w)); p.turn('armL',pitch(-4*w2)); p.turn('pinchL',zang('L',5+7*math.sin(4*math.pi*t))); s.legs(p)
        elif c=='ready': breathe(1.3); p.shift('hips',z=.10); p.turn('hips',pitch(-4)); p.turn('armR',pitch(-6-2*w),yaw(-7)); p.turn('clawR',zang('R',-5)); p.turn('pinchR',zang('R',-3+4*w)); p.turn('armL',pitch(-14+4*w2)); p.turn('pinchL',zang('L',-2+8*w)); s.legs(p)
        elif c=='walk':
            b=math.sin(4*math.pi*t); p.shift('hips',z=-.04+.035*b); p.turn('hips',roll(1.6*w),pitch(1.2*math.cos(4*math.pi*t))); p.turn('armR',pitch(-2+3*b),yaw(-4)); p.turn('armL',pitch(-4*b)); p.turn('pinchR',zang('R',3*w)); p.turn('cloth',pitch(9+4*b)); p.turn('flag',pitch(-1.5*b)); p.turn('crewL',roll(-1.5*w)); p.turn('crewR',roll(-1.5*w)); p.turn('eyeL',pitch(-6*b)); p.turn('eyeR',pitch(-5*b))
            S=s.stride; duty=.6
            def off(i,n):
                u=(t+.5*((i+(n=='R'))%2)+.06*i)%1
                if u<duty: return (S*(.5-u/duty),0,0)
                v=(u-duty)/(1-duty); return (S*(-.5+v*v*(3-2*v)),0,.42*math.sin(math.pi*v))
            s.legs(p,off)
        elif c=='attack':      # Harpunenschuss: ducken, Rueckstoss, nachladen
            d=float(keys(t,(0,0),(.22,1),(.30,1),(.36,-1.3),(.55,-.3),(1,0))); b_=float(keys(t,(0,0),(.22,-.30),(.30,-.30),(.34,1.05),(.55,1.05),(.9,0),(1,0)))
            p.shift('hips',x=.12*d,z=-.12*max(d,0)-.05*abs(min(d,0))); p.turn('hips',pitch(3.5*d)); p.turn('gun',pitch(3*d)); p.shift('gun',x=.10*min(d,0)); p.shift('bolt',x=b_); p.turn('crewL',pitch(7*d)); p.turn('crewR',pitch(6*d)); p.turn('cloth',pitch(-14*d)); p.turn('armR',pitch(8*d)); p.turn('armL',pitch(9*d)); s.legs(p)
        elif c=='attack2':     # Riesenschere: ausholen, zuschlagen, zudruecken
            a=float(keys(t,(0,0),(.32,-1),(.46,1),(.70,.85),(1,0))); g=float(keys(t,(0,0),(.32,-9),(.46,-7),(.56,38),(.74,35),(1,0)))
            p.shift('hips',x=.35*max(a,0)-.18*max(-a,0),z=.06*-min(a,0)-.10*max(a,0)); p.turn('hips',yaw(10*a if a>0 else 9*a),pitch(5*a)); p.turn('armR',pitch(10*a if a<0 else 12*a),yaw(-24*max(-a,0)+12*max(a,0))); p.turn('clawR',zang('R',6*a if a<0 else 14*a)); p.turn('pinchR',zang('R',g)); p.turn('armL',pitch(-10*a)); p.turn('cloth',pitch(-12*a)); p.turn('crewL',pitch(-6*a)); p.turn('crewR',pitch(-6*a)); s.legs(p)
        elif c=='hit1': a=float(keys(t,(0,0),(.25,1),(1,0))); p.shift('hips',x=-.14*a,z=-.10*a); p.turn('hips',pitch(-4*a),roll(3*a)); p.turn('armR',pitch(-7*a)); p.turn('eyeL',pitch(-28*a)); p.turn('eyeR',pitch(-32*a)); p.turn('crewL',pitch(-9*a)); p.turn('crewR',pitch(-8*a)); s.legs(p)
        elif c=='death':
            a=float(keys(t,(0,0),(.18,-.16),(.55,1),(.62,.95),(.70,1),(1,1))); f_=float(keys(t,(0,0),(.35,0),(.75,1),(1,1)))
            p.shift('hips',z=-.70*a); p.turn('hips',roll(-7*a),pitch(4*a)); p.turn('armR',pitch(17*a)); p.turn('clawR',zang('R',8*f_)); p.turn('pinchR',zang('R',20*f_)); p.turn('armL',pitch(22*a)); p.turn('eyeL',pitch(60*f_)); p.turn('eyeR',pitch(48*f_)); p.turn('flag',pitch(-16*f_)); p.turn('crewL',pitch(26*f_)); p.turn('crewR',pitch(38*f_)); p.turn('gun',pitch(7*f_))
            s.legs(p,lambda i,n:tuple(k.dirv(k.LEGS[i]*(1 if n=='L' else -1))*(.40+.12*((i*2+(n=='R'))%3))*max(a,0)+V(0,0,-.12*max(a,0))),lambda i,n,d:rotabout(np.cross([0,0,1.],d),-(26+6*i)*max(a,0)))
        elif c=='awe':         # Flut: hebt sich hoch, Augen und Schere zur Welle, weicht einen Hauch zurueck
            p.shift('hips',x=-.10-.05*w,z=.24+.03*w2); p.turn('hips',pitch(-9-1.5*w),roll(1.2*w2)); p.turn('eyeL',pitch(-26+4*w)); p.turn('eyeR',pitch(-30-4*w2)); p.turn('jaw',pitch(9+4*math.sin(6*math.pi*t))); p.turn('armR',pitch(-12-3*w),yaw(-8)); p.turn('clawR',zang('R',-6)); p.turn('pinchR',zang('R',-4+5*w)); p.turn('armL',pitch(-20+5*w2)); p.turn('pinchL',zang('L',-3+6*w)); p.turn('gun',pitch(-5)); p.turn('crewL',pitch(-15-3*w),yaw(5*w2)); p.turn('crewR',pitch(-17+3*w2),yaw(-6*w)); p.turn('cloth',pitch(10+6*w)); s.legs(p)
        elif c=='panic':       # Flut: rennt, drei schnelle Schrittfolgen, Mannschaft duckt sich und schaut zurueck
            b=math.sin(12*math.pi*t); S=1.5; duty=.55; lk=float(keys(t,(0,0),(.3,0),(.45,1),(.65,1),(.8,0),(1,0))); p.shift('hips',z=-.16+.05*b); p.turn('hips',roll(2.6*math.sin(6*math.pi*t)),pitch(3+1.6*math.cos(12*math.pi*t))); p.turn('armR',pitch(-9+4*b),yaw(-5)); p.turn('pinchR',zang('R',5*b)); p.turn('armL',pitch(-10-6*b)); p.turn('pinchL',zang('L',8*b)); p.turn('eyeL',pitch(18+5*b)); p.turn('eyeR',pitch(16-5*b)); p.turn('gun',pitch(1.5*b)); p.turn('crewL',pitch(16+3*b),yaw(55*lk)); p.turn('crewR',pitch(20-3*b)); p.turn('cloth',pitch(26+7*b)); p.turn('flag',pitch(2*b))
            def off(i,n):
                u=(3*t+.5*((i+(n=='R'))%2)+.06*i)%1
                if u<duty: return (S*(.5-u/duty),0,0)
                v=(u-duty)/(1-duty); return (S*(-.5+v*v*(3-2*v)),0,.46*math.sin(math.pi*v))
            s.legs(p,off)
        elif c=='brace':       # Flut: flach auf den Boden, Riesenschere vors Gesicht, zittert
            z=.5*math.sin(22*math.pi*t)+.4*math.sin(34*math.pi*t+1); p.shift('hips',z=-.42+.012*w+.004*z); p.turn('hips',pitch(3+.25*z),roll(.25*z)); p.turn('armR',pitch(10+.5*z),yaw(5)); p.turn('clawR',zang('R',12)); p.turn('pinchR',zang('R',14)); p.turn('armL',pitch(6-.6*z),yaw(-12)); p.turn('pinchL',zang('L',14)); p.turn('eyeL',pitch(50+z)); p.turn('eyeR',pitch(46-z)); p.turn('gun',pitch(4)); p.turn('crewL',pitch(27+.8*z)); p.turn('crewR',pitch(29-.8*z)); p.turn('cloth',pitch(18+3*z))
            s.legs(p,lambda i,n:tuple(k.dirv(k.LEGS[i]*(1 if n=='L' else -1))*.28))
        elif c in('swept','swept2'):   # Flut: treibt und ueberschlaegt sich, Beine halb eingezogen und lose
            b2=c=='swept2'; ph=2*math.pi*t
            p.turn('hips',yaw(14*math.sin(ph)) if not b2 else yaw(-20*math.sin(ph+.6)),roll(360*t+10*math.sin(ph)) if not b2 else pitch(360*t+9*math.sin(ph)),pitch(16*math.sin(ph+.8)) if not b2 else roll(24*math.sin(ph)))
            for i in range(4):
                for n,sg in(('L',1),('R',-1)):
                    d=k.dirv(k.LEGS[i]*sg); ax=np.cross([0,0,1.],d); q=i*1.7+(n=='R')*2.4; m=f'{i+1}{n}'; f2=math.sin(ph+q); g=math.sin(2*ph+q*1.3)
                    p.turn('hip'+m,rotabout(ax,-16+15*f2+6*g),yaw(10*g)); p.turn('knee'+m,rotabout(ax,26+16*math.sin(ph+q-.9))); p.turn('foot'+m,rotabout(ax,16+14*math.sin(ph+q-1.6)))
            p.turn('armR',pitch(16*math.sin(ph+.5)),yaw(14*math.sin(ph))); p.turn('clawR',zang('R',10*math.sin(ph-.6))); p.turn('pinchR',zang('R',-8+12*math.sin(2*ph))); p.turn('armL',pitch(22*math.sin(ph+2)),yaw(12*math.sin(2*ph))); p.turn('pinchL',zang('L',14*math.sin(2*ph+1))); p.turn('eyeL',pitch(24*math.sin(ph))); p.turn('eyeR',pitch(24*math.sin(ph+1))); p.turn('jaw',pitch(8+6*math.sin(2*ph))); p.turn('gun',pitch(5*math.sin(ph))); p.turn('flag',pitch(6*math.sin(ph))); p.turn('cloth',pitch(34*math.sin(ph-.8))); p.turn('crewL',pitch(26*math.sin(ph+.4)),roll(18*math.sin(ph))); p.turn('crewR',pitch(-24*math.sin(ph+1.2)),roll(-16*math.sin(ph+.3)))
        return p
    def spread(s):
        p=Pose(s.rig)
        for n,sg in(('L',1),('R',-1)): p.shift('arm'+n,x=.7,y=sg*.7); p.turn('pinch'+n,zang(n,-12)); p.shift('crew'+n,y=sg*.5,z=1.); p.shift('eye'+n,z=.3)
        p.shift('gun',z=1.4); p.shift('flag',x=-1.,z=.6); return p
def rotabout(ax,deg):
    ax=nrm(np.asarray(ax,float)); a=math.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def ground():
    """Pruefung: wie tief stecken Beinspitzen im Boden, passt jede Schleife"""
    M=Moves(R)
    for c,(a,n) in kit.CLIPS.items():
        z=[]; 
        for i in range(n):
            p=M.frame(c,i/(n-1))
            for j in range(4):
                for m,s_ in(('L',1),('R',-1)): z.append(p.point(f'foot{j+1}{m}',k.legpts(j,s_)[3])[2])
        l=np.abs(M.frame(c,0).skin()-M.frame(c,1.).skin()).max(); print(c,'Spitzen z',round(min(z),3),round(max(z),3),'Schleife' if c in LOOP else '',round(float(l),4))
KEEP=dict(saddle=.8,body=.6,carapace=.9,claw=1.5,leg=1.1,eye=2,stalk=1.4,blade=1.6,weed=.9,barnacle=.7,spike=1.2,tooth=1.5,rope=.9,sattelholz=1.,sattelband=.8,sattelleder=.9,plate=1.6,mask=2.,glove=1.5,leder=.9,rim=.8,buckle=.6,cape=1.2,banner=1.,joint=.4,beam=.7,rail=.8,shaft=1.)
if __name__=='__main__':
    ground()
    if 'nur' in sys.argv: sys.exit()
    import pickle; P=pickle.load(open('teile.pkl','rb')); kit.SCALE=1.8; kit.TEAM='#1c7f7b'
    egame.DENSITY.update(dict(claw=1.25,carapace=.9,saddle=1.,body=.6,leg=.95,weed=.45,barnacle=.7,rope=.6,joint=.4,beam=.7,sattelholz=.95,sattelband=.7,sattelleder=.9,plate=1.3,mask=1.5,cape=1.,banner=1.1,eye=1.2,spike=.7,tooth=.8,blade=1.2))
    fast='fast' in sys.argv; egame.export('Krabbe',lambda q:[p.copy() for p in P],R,Moves(R),lambda p:p.bone,lambda p:KEEP.get(p.name,1.),tris=int(os.environ.get('TRIS','380000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,fast=fast,detail=lambda p:p.name in('barnacle','rivet'),lods=(.40,.13,.04),out='/root/k/out',gain=1.)
