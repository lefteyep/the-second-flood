from leute import *
import krieger as M
NAME='BH_MaskWarrior'; OUTD='/root/w/out_krieger'; SCALE=1.; MIRR=False
J=dict(hips=A(4,0,440),spine=A(4,0,505),chest=A(0,0,570),neck=A(-4,0,660),head=A(0,0,702),jaw=A(16,0,690),capeA=A(-84,0,640),capeB=A(-108,0,470),capeC=A(-120,0,340),capeS=A(-10,128,560),skirtF=A(70,0,470),skirtB=A(-48,0,470),arm=A(-6,112,602),fore=A(3,127,484),hand=A(27,128,408),thigh=A(6,46,420),shin=A(4,82,222),foot=A(-4,98,52),braid=A(50,38,672))
from bk import grip
J=M.strecke(None,J); WR=M.strecke(M.WR); R=rig(J,grip(WR*[1,-1,1],-1),grip(WR,1)); w=W(J)
def special(p):
    n=p.name.rstrip('0') if p.name[-1]=='0' else p.name; b=p.bone; s=b[-1] if isinstance(b,str) else ''
    if n in('cape','trimM','furC','collar'): return w.mantel
    if n in('lang','trimL'): return w.lang
    if n in('rock','tasche','schurz','trimR') : return w.rock
    if n in('zunge','quaste','spange') or (n in('kordel','perle','ringb','amber') and b in('skirtF',)): return w.zunge
    if n=='tunic' or n=='kragen': return w.torso
    if n in('sash',): return 'hips'
    if n=='hose': return w.hose(s)
    if n=='stiefel': return w.boot(s)
    if n=='aermel': return w.arm(s)
    if n=='hand': return w.hand(s)
    if n=='kopf': return w.kopf
    if n in('haarL','zopfH') : return w.haar
    if n in('zopfV','knochen','ringb','kordel','amber') and b=='head': return w.zopf
    return b
KEEP=dict(maske=3.,niet=1,auge=2.,lid=1.5,hand=1.8,kopf=.35,haarkern=.6,collar=.5,kappe=.5,cape=1.,lang=.9,kordel=.55,zopfV=.8,zopfH=.7,klinge=2.6,zwinge=1.6,schaft=1.4,amber=1.3,schnalle=1.4,dome=1.3,sohle=.7,stiefel=1.2,band=1.,aermel=.6,tunic=.7,reif=.9)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(cape=1.5,lang=1.2,maske=2.4,auge=2.2,hand=1.3,schnalle=1.6,kopf=.5,haarkern=.4,collar=1.05,kappe=1.05,klinge=1.3,dome=1.1,amber=1.1,trimL0=.9,trimM0=.9,trimR0=.9,furA0=1.05,furB0=1.05,furC0=1.05,sohle=.7,lid=1.2,quaste0=.3)
SMALL={'spange','perle','ringb','knochen','amber','reif'}; DETAIL=('rivet','niet')
LODS=(50,16.5,5.6); SHARES=dict(haar=.75,haarL=2.0,bart=.7,trimM=.75,zopfV=.6,troddel=.8,quaste=.8,furH=1.7); WIDE=dict(haarL=.34,haar=.49,bart=.62,zopfV=.62,troddel=.62,quaste=.62); ROWS=lambda n:dict(haarL={-1:12,0:6,1:5,2:4}[n])
LEVELS=[(1,.055,2.6,5),(2,.034,3.1,4),(3,.0085,5.5,3)]; FULL=[(0,.50,.92,8)]
class Moves(Kampf):
    """spear: blade forward along the haft; right hand behind, left hand in front"""
    def speer(s,p,at,el,az,left=.30,bend=(-.5,-1,-.5)):
        C=yaw(az)@pitch(-el); d=C@V(1,0,0); at=V(*at); s.grab(p,'R',at,C,bend)
        if left is not None: s.grab(p,'L',at+d*left,C@V(1,0,0)[None].T*0+C if False else C,(-.3,1,-.7))
    def frei(s,p,at,C=None): s.grab(p,'L',at,pitch(-20)@yaw(-15) if C is None else C,(-.4,1,-.4))
    def waffe(s,p,k,t=0,w=0,v=0,f=0,**q):
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z:V(x,y,z)+hx*[1,1,.8]
        if k=='idle': s.speer(p,V(.26,-.40,1.0),88,0,None); s.frei(p,B(.10,.38,.86+.004*w))
        elif k=='ready': s.speer(p,B(-.02,-.27,1.10+.006*w+(.06 if v else 0)),(4 if v else 9)+1.5*w,14,.36)
        elif k=='walk': s.speer(p,B(.20,-.36,1.04+.01*w),74,-4,None); s.frei(p,B(.08+.13*w,.37,.90))
        elif k=='run': s.speer(p,B(.10-.06*w,-.36,1.03),14,8,None); s.frei(p,B(.14+.16*w,.34,1.0),pitch(-60))
        elif k=='death':
            if f<.35: s.speer(p,B(.16,-.42-.05*f,1.02*(1-f)+.10*f),70*(1-f)-4*f,-30*f,None)
            else:
                p.turn('armR',roll(-60*f),pitch(-20)); q=float(np.clip((f-.35)/.4,0,1)); h=p.world('handR')[1]; s.grab(p,'R',[h[0],h[1],h[2]*(1-q)+.07*q],yaw(-25*q)@pitch(-52*(1-q)-1),(-.3,-1,-.3))
            p.turn('armL',roll(46*f+10)); p.turn('foreL',pitch(-26))
        elif k=='victory': s.speer(p,B(.10,-.42,1.62+.08*w),86,0,None,(-.2,-1,-.2)); s.frei(p,B(.2,.42,1.42+.05*w),pitch(-90))
    def stoss(s,p,t,top):
        r=keys(t,(0,0),(.26,-1),(.44,1.),(.58,1.),(1,0)); r=float(r); f=max(r,0); z=max(-r,0); p.shift('hips',x=.20*f-.07*z,z=-.09-.05*f); p.turn('hips',yaw(-22-14*z+30*f)); p.turn('spine',pitch(7+13*f-4*z)); p.turn('chest',yaw(-14-18*z+34*f)); p.turn('neck',yaw(14)); p.turn('head',yaw(22+30*z-40*f),pitch(-7-8*f)); hx=p.world('hips')[1]-s.rig.head['hips']; b=lambda x,y,z_:V(x,y,z_)+hx*[1,1,.8]
        if top: s.speer(p,b(-.06-.14*z+.34*f,-.27+.05*f,1.20+.34*z+.12*(1-z)*(1-f)),-6-10*f+8*z,10,.30)
        else: s.speer(p,b(-.02-.16*z+.36*f,-.27+.06*f,1.08+.04*f),7-3*f,12-6*f,.32)
        s.tuch(p,5+16*f-6*z,8*f,6*f,2); p.turn('skirtF',pitch(-10-10*f)); s.zoepfe(p,-8+22*f); s.legs(p,(.24+.16*f,.05,.06*float(keys(t,(0,0),(.36,1),(.44,0),(1,0)))),(-.22,-.06,0),0,8+22*f)
    def attack(s,p,t): s.stoss(p,t,False)
    def attack2(s,p,t): s.stoss(p,t,True)
    def attack3(s,p,t):
        a=float(keys(t,(0,0),(.28,-1),(.46,1),(.62,1.),(1,0))); f=max(a,0); z=max(-a,0); p.shift('hips',x=.08*f,z=-.09-.02*abs(a)); p.turn('hips',yaw(-20-16*z+34*f)); p.turn('spine',pitch(8)); p.turn('chest',yaw(-12-26*z+40*f)); p.turn('head',yaw(24+34*z-56*f),pitch(-6)); hx=p.world('hips')[1]-s.rig.head['hips']; s.speer(p,V(.0+.06*f-.03*z,-.27+.10*f,1.10+.05*z)+hx*[1,1,.8],10*z+4,14-52*z+44*f,.26); s.tuch(p,8+4*f,6,4,4+8*f); s.zoepfe(p,6*f); s.legs(p,(.24,.05,0),(-.22,-.06,0),0,8)
    def cast(s,p,t):
        k=float(keys(t,(0,0),(.35,1),(.62,1),(1,0))); p.shift('hips',z=-.03-.02*k); p.turn('chest',pitch(-9*k)); p.turn('head',pitch(-12*k)); s.speer(p,V(.24,-.38,1.0+.34*k),88,0,None); s.frei(p,V(.14+.14*k,.38,.88+.55*k),pitch(-90*k)); s.tuch(p,4+8*k,6*k); s.legs(p,(.06,.05,0),(-.08,-.05,0))
    def block1(s,p,t):
        k=float(keys(t,(0,0),(.25,1),(.55,1),(1,0))); s.ready(p,0); hx=p.world('hips')[1]-s.rig.head['hips']; s.speer(p,V(.16*k-.02*(1-k),-.27+.05*k,1.10+.10*k)+hx,9+38*k,14+48*k,.34)

def prep(S):
    """trousers shrink under the coat, so that they stay inside while he walks"""
    out=[]
    for p in S:
        if p.name=='hose':
            z=p.v[:,2]/K; y=1 if p.bone[-1]=='L' else -1; zs,zt=J['shin'][2],J['thigh'][2]; k=np.clip((z-zs+17)/60,0,1); c=np.where((z>zs)[:,None],J['thigh']*[1,y,1]+(J['shin']-J['thigh'])*[1,y,1]*((zt-z)/(zt-zs))[:,None],J['shin']*[1,y,1])*K; v=p.v.copy(); v[:,:2]=c[:,:2]+(v[:,:2]-c[:,:2])*(1-.24*k[:,None]); p=p.copy(v)
        if p.name=='kopf': v=p.v.copy(); v[:,0]=v[:,0]*.84-.012*(v[:,0]>0); v[:,1]*=.92; p=p.copy(v)     # stays behind the mask, so that no skin is painted onto it
        out.append(p)
    return out
