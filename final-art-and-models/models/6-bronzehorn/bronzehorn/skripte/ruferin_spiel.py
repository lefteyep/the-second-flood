from leute import *
import kit; kit.RMAX=.42
import ruferin as M
from tracht import grip
NAME='BH_AmberCaller'; OUTD='/root/w/out_ruf'; SCALE=1.; MIRR=False
J=dict(hips=A(0,0,455),spine=A(2,0,520),chest=A(0,0,590),neck=A(-6,0,706),head=A(-6,0,752),jaw=A(14,0,752),capeA=A(-70,0,660),capeB=A(-82,0,560),capeC=A(-88,0,480),capeS=A(-10,104,610),skirtF=A(84,0,500),skirtB=A(-70,0,480),arm=A(-4,98,652),fore=A(-1,132,536),hand=A(22,148,446),thigh=A(2,38,440),shin=A(5,48,236),foot=A(0,55,54),braid=A(4,48,762))
WR=M.WR; R=rig(J,grip(WR*[1,-1,1],-1,.80),grip(WR,1,.80)); w=W(J); w.weich=70; w.zug=.72
def mantel(P):
    """long coat: chest above the hips, below them half with the legs, so that the hem does not fly"""
    r=w.rock(P); x=P[:,0]/K; f=.62+.30*st(-20,70,x); q={'skirtF':r['skirtF'],'skirtB':r['skirtB']+(1-f)*.6*(r['thighL']+r['thighR']),'thighL':f*r['thighL'],'thighR':f*r['thighR']}; h=1-sum(q.values())
    for k,v in w.torso(P).items(): q[k]=q.get(k,0)+v*h
    return q
def special(p):
    n=p.name.rstrip('0') if p.name[-1]=='0' else p.name; b=p.bone; s=b[-1] if isinstance(b,str) else ''
    if n in('collar','furC'): return w.mantel
    if n in('mantel','trimR'): return mantel
    if b=='skirtF': return w.zunge
    if n=='tunic': return w.torso
    if n=='hose': return w.hose(s)
    if n=='stiefel': return w.boot(s)
    if n in('aermelW','furA','armel'): return w.arm(s)
    if n=='hand': return w.hand(s)
    if n=='kopf': return w.kopf
    if n=='haarL': return w.haar
    if n in('zopfV','amber') and b=='head' and p.v[:,2].max()<.0+780*K: return w.zopf
    if n=='ringb' and b=='head' and p.v[:,2].max()<690*K: return w.zopf
    return b
KEEP=dict(kopf=3.4,auge=2.5,braue=1,hand=1.8,haarkern=.8,collar=.5,zopfV=1.,mantel=1.1,ochse=2.,sohle=.6,stiefel=1.,tunic=.8,schaft=1.4,horn=1.5,kordel=.6,seil=.8,zwinge=1.4,schiene=1.,reif=1.6,tasche=1.1,gurt=1.,aermelW=1.1,armel=.4,schurz=.6,amber=1.2)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(kopf=2.6,auge=2.2,hand=1.3,haarkern=.6,collar=1.05,reif=1.5,furC0=1.05,furB0=1.05,trimR0=.9,furA0=1.05,sohle=.6,amber=1.2,mantel=1.1,horn=1.1)
SMALL={'perle','kordel'}; DETAIL=('rivet',)
GRAU=[('haarL','zopfV','braue'),(.47,.45,.43)]
LODS=(58,18,5.8); SHARES=dict(haarL=2.4,braue=1.4,zopfV=.9,quaste=.9)
LEVELS=[(1,.055,2.7,5),(2,.036,3.1,4),(3,.0088,5.5,3)]; FULL=[(0,.42,.95,8)]
WIDE=dict(haarL=.55); ROWS=lambda n:dict(haarL={-1:12,0:6,1:5,2:4}[n])
HOSE=(236,440,48,40)
class Moves(Kampf):
    """staff upright in the right hand, the left hand calls"""
    stride=.30; lift=.09; bounce=.018; crouch=.03
    def stab(s,p,at,el,az=0,left=None,bend=(-.5,-1,-.5)):
        C=yaw(az)@pitch(-el); d=C@V(1,0,0); at=V(*at); s.grab(p,'R',at,C,bend)
        if left is not None: s.grab(p,'L',at+d*left,C,(-.3,1,-.7))
    def ruf(s,p,at,C=None): s.grab(p,'L',at,pitch(-20)@yaw(-15) if C is None else C,(-.4,1,-.4))
    def waffe(s,p,k,t=0,w=0,v=0,f=0,**q):
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z:V(x,y,z)+hx*[1,1,.8]
        if k=='idle': s.stab(p,V(.24,-.38,1.06),88); s.ruf(p,B(.12,.38,.98+.006*w))
        elif k=='ready': s.stab(p,B(.26,-.32,1.12+.006*w),72+2*w,-6); s.ruf(p,B(.34+.02*w,.28,1.24+.015*w+(.06 if v else 0)),pitch(-70))
        elif k=='walk': s.stab(p,B(.22,-.36,1.08+.012*w),84,-4); s.ruf(p,B(.08+.11*w,.37,.96))
        elif k=='run': s.stab(p,B(.20-.04*w,-.34,1.08),58,6); s.ruf(p,B(.14+.14*w,.34,1.02),pitch(-60))
        elif k=='death':
            if f<.35: s.stab(p,B(.16,-.40-.05*f,1.06*(1-f)+.10*f),76*(1-f)-4*f,-30*f)
            else:
                p.turn('armR',roll(-60*f),pitch(-20)); q=float(np.clip((f-.35)/.4,0,1)); h=p.world('handR')[1]; s.grab(p,'R',[h[0],h[1],h[2]*(1-q)+.07*q],yaw(-25*q)@pitch(-52*(1-q)-1),(-.3,-1,-.3))
            p.turn('armL',roll(46*f+10)); p.turn('foreL',pitch(-26))
        elif k=='victory': s.stab(p,B(.12,-.40,1.56+.06*w),88,0,None,(-.2,-1,-.2)); s.ruf(p,B(.2,.42,1.50+.05*w),pitch(-90))
    def wurf(s,p,t,art):
        """the staff goes up, then points its amber at the enemy; the left hand pushes along"""
        r=float(keys(t,(0,0),(.34,-1),(.52,1.),(.68,1.),(1,0))); f=max(r,0); z=max(-r,0); p.shift('hips',x=.10*f-.05*z,z=-.05-.03*f); p.turn('hips',yaw(-14-10*z+22*f)); p.turn('spine',pitch(3+9*f-7*z)); p.turn('chest',yaw(-8-14*z+24*f),pitch(-6*z+4*f)); p.turn('head',yaw(16+16*z-34*f),pitch(-4-8*f-6*z)); hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z_:V(x,y,z_)+hx*[1,1,.8]
        if art==0: s.stab(p,B(.22-.08*z+.18*f,-.32+.08*f,1.14+.32*z+.10*f),74+16*z-52*f,4*f); s.ruf(p,B(.30-.10*z+.22*f,.28+.06*z-.04*f,1.22+.10*z+.10*f),pitch(-70-10*f))
        elif art==1: s.stab(p,B(.24+.10*f,-.30-.10*z+.16*f,1.14+.10*z),66+8*z-26*f,-46*z+40*f); s.ruf(p,B(.22+.24*f,.34-.02*f,1.16+.20*f),pitch(-80))
        else: s.stab(p,B(.26,-.32+.06*f,1.14+.46*z-.10*f),84,0); s.ruf(p,B(.24+.18*f,.32+.06*z,1.18+.36*z),pitch(-85))
        s.tuch(p,4+6*f-4*z,5*f,4*f,2); p.turn('skirtF',pitch(-6-6*f)); s.zoepfe(p,-5+14*f-8*z); s.legs(p,(.16+.08*f,.05,.04*float(keys(t,(0,0),(.40,1),(.50,0),(1,0)))),(-.16,-.05,0),0,6+12*f)
    def attack(s,p,t): s.wurf(p,t,0)
    def attack2(s,p,t): s.wurf(p,t,1)
    def attack3(s,p,t): s.wurf(p,t,2)
    def cast(s,p,t):
        k=float(keys(t,(0,0),(.35,1),(.66,1),(1,0))); p.shift('hips',z=-.03-.02*k); p.turn('chest',pitch(-12*k)); p.turn('head',pitch(-16*k)); s.stab(p,V(.24,-.38-.04*k,1.06+.50*k),88); s.ruf(p,V(.14+.16*k,.38+.08*k,.98+.62*k),pitch(-90*k)); s.tuch(p,4+8*k,6*k); s.zoepfe(p,-8*k); s.legs(p,(.06,.05,0),(-.08,-.05,0))
    def block1(s,p,t):
        k=float(keys(t,(0,0),(.25,1),(.55,1),(1,0))); s.ready(p,0); hx=p.world('hips')[1]-s.rig.head['hips']; s.stab(p,V(.26+.10*k,-.32+.12*k,1.12+.10*k)+hx,72-14*k,-6+50*k,.34)
def prep(S):
    out=[]
    for p in S:
        if p.name=='kopf': p=p.copy(p.v); p.col=np.clip(p.col*1.30,0,.95)
        if p.name=='zopfV': p=p.copy(p.v); p.col=p.col*.66
        if p.name=='hose': z=p.v[:,2]/K; y=1 if p.bone[-1]=='L' else -1; zs,zt=J['shin'][2],J['thigh'][2]; k=np.clip((z-zs+30)/50,0,1); c=np.where((z>zs)[:,None],J['thigh']*[1,y,1]+(J['shin']-J['thigh'])*[1,y,1]*((zt-z)/(zt-zs))[:,None],J['shin']*[1,y,1])*K; v=p.v.copy(); v[:,:2]=c[:,:2]+(v[:,:2]-c[:,:2])*(1-.26*k[:,None]); p=p.copy(v)
        out.append(p)
    return out
AERMEL=True
