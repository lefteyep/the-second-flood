from leute import *
import kit; kit.RMAX=.26
import axttraeger as M
from tracht import grip
NAME='BH_Axeman'; OUTD='/root/w/out_axt'; SCALE=1.; MIRR=False
J=dict(hips=A(4,0,452),spine=A(6,0,515),chest=A(2,0,585),neck=A(-8,0,688),head=A(-6,0,730),jaw=A(16,0,722),capeA=A(-92,0,650),capeB=A(-112,0,560),capeC=A(-120,0,500),capeS=A(-14,126,600),skirtF=A(92,0,470),skirtB=A(-66,0,470),arm=A(-6,112,648),fore=A(-4,147,520),hand=A(30,150,404),thigh=A(4,50,430),shin=A(4,92,220),foot=A(-4,108,54),braid=A(30,16,700))
WR=M.WR; R=rig(J,grip(WR*[1,-1,1],-1,1.02),grip(WR,1,1.02)); w=W(J); w.neu=.2; w_=w; w.weich=85; w.zug=.72
def special(p):
    n=p.name.rstrip('0') if p.name[-1]=='0' else p.name; b=p.bone; s=b[-1] if isinstance(b,str) else ''
    if n in('collar','furC','geschirr'): return w.mantel
    if n=='rock': return w.rock
    if b=='skirtF': return w.zunge
    if n=='tunic' or (n=='haut' and b=='chest'): return w.torso
    if n=='hose': return w.hose(s)
    if n=='stiefel': return w.boot(s)
    if n=='haut': return w.arm(s)
    if n=='hand': return w.hand(s)
    if n=='kopf': return w.kopf
    if n in('haarL','zopfH') or (n=='ringb' and p.v[:,0].mean()<-.15): return w.haar
    if n in('zopfV','ringb') and b=='head': return w.zopf
    return b
def nach(P,names,j,w):
    """the lower plates of the armour bend with spine and hips, or a dark gap opens over the belt"""
    c,sp,h=[list(names).index(b) for b in('chest','spine','hips')]; z=P[:,2]/K; k=(np.isin(j,[c,sp,h])*w).sum(1)>.98; k&=(z>498)&(z<655)&(P[:,0]/K>-125)
    H_=1-st(528,600,z); C_=st(560,655,z); j=j.copy(); w=w.copy(); j[k]=[c,sp,h]; w[k]=np.stack([C_*(1-H_),(1-C_)*(1-H_),H_],1)[k]; return np.where(w>0,j,0),w
KEEP=dict(geschirr=1.2,kopf=3.2,auge=2.5,braue=1,hand=1.8,haarkern=1.,collar=.5,zopfV=.9,zopfH=1.,klinge=2.4,ochse=2.6,sohle=.7,stiefel=1.2,haut=1.6,tunic=.4,rock=1.1,schaft=1.2,kordel=.6,panzer=1.3,zwinge=1.4,schiene=1.3,greave=1.1,gurt=.9,sash=1.)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(kopf=2.6,auge=2.2,hand=1.3,haarkern=.7,collar=1.15,klinge=1.3,ochse=1.6,furC0=1.1,furB0=1.1,sohle=.6,tunic=.5,panzer=1.2,rock=1.2)
SMALL={'perle','ringb','kordel','amber'}; DETAIL=('rivet',)
LODS=(56,18,5.8); SHARES=dict(furB=1.7,haarL=2.2,bart=1.7,braue=1.4,zopfV=.9,quaste=.9)
LEVELS=[(1,.055,2.7,5),(2,.040,3.1,4),(3,.0095,5.3,3)]; FULL=[(0,.40,1.,8)]
WIDE=dict(haarL=.5); ROWS=lambda n:dict(haarL={-1:12,0:6,1:5,2:4}[n])
HOSE=(212,430,80,48)
def prep(S):
    out=[]
    for p in S:
        if p.name=='kopf': p=p.copy(p.v); p.col=np.clip(p.col*1.30,0,.95)
        if p.name=='hose': z=p.v[:,2]/K; y=1 if p.bone[-1]=='L' else -1; zs,zt=J['shin'][2],J['thigh'][2]; k=np.clip((z-zs+37)/50,0,1); c=np.where((z>zs)[:,None],J['thigh']*[1,y,1]+(J['shin']-J['thigh'])*[1,y,1]*((zt-z)/(zt-zs))[:,None],J['shin']*[1,y,1])*K; v=p.v.copy(); v[:,:2]=c[:,:2]+(v[:,:2]-c[:,:2])*(1-.34*k[:,None]); p=p.copy(v)
        out.append(p)
    return out
class Moves(Kampf):
    """two-handed axe: right hand low on the haft, left hand higher; blade edge forward and down"""
    stride=.34; crouch=.05; bounce=.024
    def axt(s,p,at,el,az,rolle=0.,left=.42,bend=(-.5,-1,-.4)):
        """haft from the right hand towards the blade: el up, az to his left; rolle turns the edge"""
        C=yaw(az)@pitch(-el)@roll(rolle); d=C@V(1,0,0); at=V(*at); s.grab(p,'R',at,C,bend)
        if left is not None: s.grab(p,'L',at+d*left,C,(-.3,1,-.6))
    def frei(s,p,at,C=None): s.grab(p,'L',at,pitch(-20)@yaw(-15) if C is None else C,(-.4,1,-.4))
    def waffe(s,p,k,t=0,w=0,v=0,f=0,**q):
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z:V(x,y,z)+hx*[1,1,.8]
        if k=='idle': s.axt(p,V(.27,-.44,.98),90,0,0,None); s.frei(p,B(.12,.40,.90+.004*w))
        elif k=='ready': s.axt(p,B(.14,-.22,.95+.006*w+(.03 if v else 0)),46+2*w,16,0,.40)
        elif k=='walk': s.axt(p,B(.16,-.42,1.02+.01*w),118,-8,0,None); s.frei(p,B(.08+.13*w,.40,.93))
        elif k=='run': s.axt(p,B(.12,-.26,1.00+.01*w),44,34,0,.36)
        elif k=='death':
            if f<.35: s.axt(p,B(.16,-.44-.05*f,1.02),80*(1-f),-30*f,0,None)
            else:
                p.turn('armR',roll(-60*f),pitch(-20)); q=float(np.clip((f-.35)/.4,0,1)); h=p.world('handR')[1]; C=yaw(-25*q)@pitch(-52*(1-q)-2)@roll(80*q); s.grab(p,'R',[h[0],h[1],h[2]*(1-q)+.09*q],C,(-.3,-1,-.3))
            p.turn('armL',roll(46*f+10)); p.turn('foreL',pitch(-26))
        elif k=='victory': s.axt(p,B(.10,-.46,1.60+.08*w),86,0,0,None,(-.2,-1,-.2)); s.frei(p,B(.2,.46,1.45+.05*w),pitch(-90))
    def hieb(s,p,t,side):
        a=float(keys(t,(0,0),(.32,-1),(.50,1),(.66,1.),(1,0))); f=max(a,0); z=max(-a,0); p.shift('hips',x=.14*f-.06*z,z=-.09-.06*f+.03*z); p.turn('hips',yaw(-20-(16 if side else 6)*z+(30 if side else 14)*f)); p.turn('spine',pitch(7+20*f-10*z)); p.turn('chest',yaw(-12-(22 if side else 4)*z+(36 if side else 14)*f),pitch(-6*z+8*f)); p.turn('head',yaw(24+(26 if side else 6)*z-(40 if side else 14)*f),pitch(-6-16*f+8*z)); hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z_:V(x,y,z_)+hx*[1,1,.8]
        if side: s.axt(p,B(.14-.08*z+.12*f,-.22-.10*z+.14*f,1.02+.16*z-.02*f),46+6*z-40*f,16-86*z+50*f,-60*f-30*z,.34)
        else: s.axt(p,B(.14-.12*z+.20*f,-.20+.06*z+.06*f,.95+.52*z+.06*f),46+76*z-62*f,16-8*f,0,.34)
        s.tuch(p,5+10*f-6*z,7*f,6*f,3); p.turn('skirtF',pitch(-10-12*f)); s.zoepfe(p,-8+26*f-10*z); s.legs(p,(.24+.12*f,.05,.06*float(keys(t,(0,0),(.38,1),(.48,0),(1,0)))),(-.22,-.06,0),0,8+18*f)
    def attack(s,p,t): s.hieb(p,t,False)
    def attack2(s,p,t): s.hieb(p,t,True)
    def attack3(s,p,t): s.hieb(p,t,False)
    def cast(s,p,t):
        k=float(keys(t,(0,0),(.35,1),(.62,1),(1,0))); p.shift('hips',z=-.03-.02*k); p.turn('chest',pitch(-11*k)); p.turn('head',pitch(-16*k)); s.axt(p,V(.24,-.42,1.0+.55*k),88,0,0,None); s.frei(p,V(.14+.10*k,.42+.08*k,.90+.50*k),pitch(-90*k)); s.tuch(p,4+10*k,6*k); s.legs(p,(.06,.05,0),(-.08,-.05,0))
    def block1(s,p,t):
        k=float(keys(t,(0,0),(.25,1),(.55,1),(1,0))); s.ready(p,0); hx=p.world('hips')[1]-s.rig.head['hips']; s.axt(p,V(.14+.12*k,-.22,.95+.10*k)+hx,46-6*k,16+44*k,0,.42)

WTON=np.array([.50,.48,.44]); GRUND=.58; SCHMUTZ=.8
