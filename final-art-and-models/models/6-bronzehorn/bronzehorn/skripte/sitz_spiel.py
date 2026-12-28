"""Joints, weights and movements shared by both riders. root = the ox joint `sattel`; clips have the names and lengths of the ox clips"""
from leute import *
from tracht import grip
import json,struct,sitz
def clips(tab):
    kit.CLIPS.clear(); o=0
    for n,f in tab.items(): kit.CLIPS[n]=(o,f); o+=f
    kit.FRAMES=o
def reitrig(M,J):
    hr,hl=grip(M.WR*[1,-1,1],-1,.98),grip(M.WR,1,.98); B=rig(J,hr,hl); D={b:(B.parent[b],tuple(B.head[b])) for b in B.names}; g=np.array(hr)
    D['flagA']=('itemR',tuple((g+[M.FL[0],0,8])*K)); D['flagB']=('flagA',tuple((g+[M.FL[0]-8,0,M.FL[1]*.36])*K)); D['flagC']=('flagB',tuple((g+[M.FL[0]-30,0,M.FL[1]*.66])*K)); return Rig(D),np.array(hr),np.array(hl)
class Sattel:
    """turns of the saddle joint in every ox clip, model axes (X forward, Y left, Z up)"""
    def __init__(s,f,joint):
        import glbsicht as g; s.j,s.b=g.read(f); s.R={}; Z=np.eye(3)[[2,0,1]]
        for a in s.j['animations']:
            for c in a['channels']:
                if c['target']['node']==joint and c['target']['path']=='rotation': q=g.acc(s.j,s.b,a['samplers'][c['sampler']]['output']).astype(float); r=g.rot(q); s.R[a['name']]=np.einsum('ij,njk,lk->nil',Z,r,Z)
    def an(s,clip,t):
        r=s.R[clip]; x=t*(len(r)-1); i=int(min(x,len(r)-2)); m=r[i]*(1-x+i)+r[i+1]*(x-i); u,_,v=np.linalg.svd(m); return u@v
def teil(R,k):
    """k-th part of a turn"""
    a=math.acos(max(-1,min(1,(np.trace(R)-1)/2))); 
    if a<1e-5: return np.eye(3)
    x=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*math.sin(a)); X=np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]); b=a*k; return np.eye(3)+math.sin(b)*X+(1-math.cos(b))*X@X
class Sitzgewichte(W):
    def __init__(s,J,M,gr,gl): s.J=J; s.M=M; s.gr=gr; s.gl=gl; s.T=M.tier()
    def bein(s,n): y=1 if n=='L' else -1; f=lambda q:np.array([q[0],y*q[1],q[2]],float); return f(s.M.HIP),f(s.M.KNEE),f(s.M.ANK)
    def lang(s,P):
        q=P/K; z=q[:,2]; J=s.J; h=z-s.T.z(q); r=np.maximum(st(60,14,h),st(240,170,z)) if getattr(s.M,'TIEF',0) else st(60,14,h); a=st(J['capeA'][2]+25,J['capeA'][2]-60,z); b=st(J['capeB'][2]+30,J['capeB'][2]-50,z); c=st(J['capeC'][2]+35,J['capeC'][2]-40,z); u=1-r; return {'root':r,'capeC':u*c,'capeB':u*(b-c).clip(0),'capeA':u*(a-b).clip(0),'chest':u*(1-a)}
    def rock(s,n):
        def f(P): h,k,a=s.bein(n); T=(k-h)/np.linalg.norm(k-h); t=((P/K-h)@T)/np.linalg.norm(k-h); q=st(-.12,.34,t); return {'thigh'+n:q,'hips':1-q}
        return f
    def hose(s,n):
        def f(P): h,k,a=s.bein(n); q=P/K; T=(k-h)/np.linalg.norm(k-h); U=(a-k)/np.linalg.norm(a-k); B=(T+U)/np.linalg.norm(T+U); e=st(-34,34,(q-k)@B); t=((q-h)@T)/np.linalg.norm(k-h); i=st(.02,.30,t); return {'hips':(1-i)*(1-e),'thigh'+n:i*(1-e),'shin'+n:e}
        return f
    def boot(s,n):
        def f(P): h,k,a=s.bein(n); U=(a-k)/np.linalg.norm(a-k); e=st(-30,4,(P/K-a)@U); return {'shin'+n:1-e,'foot'+n:e}
        return f
    def zuegel(s,P): e=st(70,8,np.linalg.norm(P/K-s.gl,axis=1)); return {'handL':e,'root':1-e}
    def fahne(s,P): z=P[:,2]/K-s.gr[2]; L=s.M.FL[1]; a=st(8,L*.14,z); b=st(L*.24,L*.48,z); c=st(L*.54,L*.78,z); return {'itemR':1-a,'flagA':(a-b).clip(0),'flagB':(b-c).clip(0),'flagC':c}
    def special(s,p):
        n=p.name.rstrip('0') if p.name[-1]=='0' else p.name; b=p.bone; e=b[-1] if isinstance(b,str) else ''
        if n in('collar','furC'): return s.mantel
        if n in('lang','trimL'): return s.lang
        if n in('rock','trimR','lappen'): return s.rock(e)
        if n in('tunic','kragen'): return s.torso
        if n=='hose': return s.hose(e)
        if n in('stiefel','furB'): return s.boot(e)
        if n=='aermel': return s.arm(e)
        if n=='hand': return s.hand(e)
        if n=='kopf': return s.kopf
        if n=='zuegel': return s.zuegel
        if n=='fahne': return s.fahne
        if b=='head' and (n in('haarL','haarW','zopfH') or (n in('ringb','amber','perle') and p.v[:,0].mean()<-.15)): return s.haar
        if b=='head' and (n=='zopfV' or (n in('ringb','amber') and p.v[:,0].mean()>.02 and p.v[:,2].mean()<s.J['head'][2]*K)): return s.zopf
        return b
class Reiter(Kampf):
    """the rider keeps the balance: the upper body takes back a part of every turn of the saddle"""
    halt=.55; ruhe=(.42,-.30,1.33); hand=(.34,.07,1.26); hochl=0.
    def lanze(s,p,at,el,az=0.,rolle=0.,bend=(-.3,-1,-.5)): s.grab(p,'R',at,yaw(az)@pitch(-el)@roll(rolle),bend)
    def links(s,p,at=None,C=None): s.grab(p,'L',s.hand if at is None else at,pitch(-72)@yaw(-18) if C is None else C,(-.4,1,-.5))
    def sitz(s,p,clip,t,vor=2.,atem=1.):
        S=s.sattel.an(clip,t); B=teil(S.T,s.halt/3); [p.turn(b,B) for b in('spine','chest','neck')]; w=math.sin(2*math.pi*t); p.turn('spine',pitch(vor)); p.turn('chest',pitch(vor*.5+atem*w)); p.turn('head',teil(S.T,.18)); return w
    def flagge(s,p,t,n=2,k=1.):
        """the pennant waves: every joint follows the one before"""
        for i,b in enumerate(('flagA','flagB','flagC')): a=2*math.pi*(n*t)-1.15*i; p.turn(b,roll(0),pitch(k*3*math.sin(a+.6)),np.eye(3)); p.turn(b,_rx(k*(9+5*i)*math.sin(a)))
    def rtuch(s,p,a,t,n=2,k=1.):
        q=2*math.pi*n*t; c=math.degrees(math.asin(max(-1,min(1,-p.world('chest')[0][2,0])))); a=a-.88*max(c-3,0); p.turn('capeA',pitch(a+k*1.5*math.sin(q))); a=max(a,-4) if a<0 else a; p.turn('capeB',pitch(a*.7+k*2*math.sin(q-.9))); p.turn('capeC',pitch(a*.4+k*2*math.sin(q-1.7)))
    def beine(s,p,t,k=1.,n=1):
        q=2*math.pi*n*t
        for b,y in(('L',1),('R',-1)): p.turn('shin'+b,pitch(k*2.2*math.sin(q+(0 if y>0 else .5)))); p.turn('foot'+b,pitch(k*2*math.sin(q-.6)))
    def spread(s): p=Pose(s.rig); return p
    def ruhig(s,p,clip,t,vor=2.,n=2,k=1.,az=0.,kopf=0.,beine=.5):
        w=s.sitz(p,clip,t,vor); p.turn('head',yaw(kopf)); x,y,z=s.ruhe; s.lanze(p,(x,y,z+.006*w),86+1.2*w,az); s.links(p); s.flagge(p,t,n,k); s.rtuch(p,0,t,n,k); s.beine(p,t,beine); s.zoepfe(p,2*w)
    def idle(s,p,t): s.ruhig(p,'idle',t,2,4)
    def idle2(s,p,t): s.ruhig(p,'idle2',t,2,5,1.,0,32*math.sin(2*math.pi*t)*abs(math.sin(2*math.pi*t))**.4)
    def idle3(s,p,t): s.ruhig(p,'idle3',t,4,4,1.,0,-14*math.sin(2*math.pi*t))
    def awe(s,p,t): s.ruhig(p,'awe',t,-5,3); p.turn('head',pitch(-14))
    def brace(s,p,t): s.ruhig(p,'brace',t,16,2,1.4); p.turn('head',pitch(-8))
    def victory(s,p,t): w=s.sitz(p,'victory',t,-4); h=.5-.5*math.cos(2*math.pi*min(1,t*1)) ; q=ease(min(1,min(t,1-t)*6)); s.lanze(p,(.26,-.34,1.33+.46*q+.05*q*math.sin(12*math.pi*t)),88,0); s.links(p); p.turn('head',pitch(-10*q)); s.flagge(p,t,6,1.3); s.rtuch(p,0,t,4); s.beine(p,t); s.zoepfe(p,3*w)
    def victory2(s,p,t): s.sitz(p,'victory2',t,-4); q=ease(min(1,min(t,1-t)*6)); s.lanze(p,(.30,-.36,1.33+.34*q),88-26*q+10*q*math.sin(8*math.pi*t),-10*q); s.links(p); s.flagge(p,t,6,1.3); s.rtuch(p,0,t,4); s.beine(p,t); s.zoepfe(p,2)
    def gang(s,p,clip,t,vor,el,n,k,zug):
        q=2*math.pi*t; s.sitz(p,clip,t,vor); p.shift('hips',z=.006*k*math.sin(2*q+.8)); p.turn('chest',pitch(k*2*math.sin(2*q-.7))); x,y,z=s.ruhe; s.lanze(p,(x-.04*(90-el)/90,y,z-.12*(86-el)/60+.008*k*math.sin(2*q-.5)),el+2*k*math.sin(2*q-1),4); s.links(p); p.turn('head',pitch(-vor*.7)); s.flagge(p,t,n,k); s.rtuch(p,zug,t,n,k); s.beine(p,t,k*1.4,1); s.zoepfe(p,zug*.8+4*k*math.sin(2*q-1))
    def walk(s,p,t): s.gang(p,'walk',t,3,84,2,1.,2)
    def trot(s,p,t): s.gang(p,'trot',t,8,70,1,1.4,5)
    def run(s,p,t): s.gang(p,'run',t,18,38,1,1.8,9)
    def run2(s,p,t): s.gang(p,'run2',t,20,30,1,1.8,9)
    def panic(s,p,t): s.gang(p,'panic',t,14,64,3,1.8,7)
    def bereit(s,p,clip,t,n):
        w=s.sitz(p,clip,t,8); p.turn('chest',yaw(-10)); p.turn('head',yaw(9),pitch(-7)); s.lanze(p,(.20,-.42,1.26+.008*w),26+2.5*w,10); s.links(p); s.flagge(p,t,n,1.1); s.rtuch(p,2,t,n); s.beine(p,t,.8); s.zoepfe(p,-5+2*w)
    def ready(s,p,t): s.bereit(p,'ready',t,2)
    def ready2(s,p,t): s.bereit(p,'ready2',t,3)
    def ready3(s,p,t): s.bereit(p,'ready3',t,3)
    def stich(s,p,clip,t,hoch=False,az=6.,zwei=False):
        a=float(keys(t,(0,0),(.22,-1),(.41,1),(.55,1),(1,0))); 
        if zwei: a=float(keys(t,(0,0),(.14,-1),(.28,1),(.38,-.8),(.52,1),(.64,1),(1,0)))
        f=max(a,0); z=max(-a,0); w=s.sitz(p,clip,t,8+18*f-8*z,0); p.turn('chest',yaw(-10-22*z+26*f)); p.turn('head',yaw(9+16*z-20*f),pitch(-7-8*f)); e=(70 if hoch else 20); s.lanze(p,(.20-.22*z+.36*f,-.42+.05*f-.05*z,1.26+(.34 if hoch else .06)*z+(.10 if hoch else -.02)*f),(26-4*z-46*f) if not hoch else 26+6*z-62*f,10*(1-f)+az*f,0,(-.4,-1,.2 if hoch and z>.2 else -.4)); s.links(p); s.flagge(p,t,2,1.6); s.rtuch(p,3+6*f-3*z,t,1); s.beine(p,t,1.5); s.zoepfe(p,-5+16*f-8*z)
    def attack(s,p,t): s.stich(p,'attack',t)
    def attack2(s,p,t): s.stich(p,'attack2',t,True,2.)
    def attack3(s,p,t): s.stich(p,'attack3',t,True,-14.)
    def attack4(s,p,t): s.stich(p,'attack4',t,False,4.,True)
    def cast(s,p,t):
        k=float(keys(t,(0,0),(.32,1),(.62,1),(1,0))); s.sitz(p,'cast',t,2-10*k,0); p.turn('head',pitch(-14*k)); x,y,z=s.ruhe; s.lanze(p,(x-.14*k,y-.05*k,z+.50*k),86+2*k,0); s.links(p,(s.hand[0]-.06*k,s.hand[1]+.28*k,s.hand[2]+.32*k)); s.flagge(p,t,4,1+k); s.rtuch(p,2+5*k,t,2,1.5); s.beine(p,t); s.zoepfe(p,-4*k)
    def stoss(s,p,clip,t,sd,k):
        q=float(keys(t,(0,0),(.25,1),(1,0))); s.sitz(p,clip,t,8-16*q*k,0); p.turn('chest',yaw(-10+sd*16*q*k)); p.turn('head',yaw(9+sd*10*q),pitch(-7-8*q*k)); s.lanze(p,(.20-.05*q,-.42,1.26+.03*q),26+16*q*k,10); s.links(p); s.flagge(p,t,1,1.5); s.rtuch(p,-3*q,t,1); s.zoepfe(p,-5-12*q*k)
    def hit1(s,p,t): s.stoss(p,'hit1',t,1,1)
    def hit2(s,p,t): s.stoss(p,'hit2',t,-1,1)
    def hithard(s,p,t): s.stoss(p,'hithard',t,1,1.7)
    def deck(s,p,clip,t): k=float(keys(t,(0,0),(.25,1),(.6,1),(1,0))); s.sitz(p,clip,t,8+4*k,0); p.turn('chest',yaw(-10)); p.turn('head',yaw(9)); s.lanze(p,(.20+.20*k,-.42+.12*k,1.26+.10*k),26-14*k,10+62*k); s.links(p); s.flagge(p,t,1); s.rtuch(p,2,t,1); s.zoepfe(p,-5)
    def block1(s,p,t): s.deck(p,'block1',t)
    def block2(s,p,t): s.deck(p,'block2',t)
    def fall(s,p,clip,t):
        """goes limp on the falling ox and sinks onto its neck"""
        k=ease(min(1,t/.55)); s.sitz(p,clip,t,8,0); p.turn('spine',pitch(26*k)); p.turn('chest',pitch(22*k),yaw(-14*k)); p.turn('neck',pitch(12*k)); p.turn('head',pitch(16*k),yaw(18*k)); h=p.world('chest')[1]-s.rig.head['chest']; s.lanze(p,V(.24+.10*k,-.42-.06*k,1.26-.26*k)+h*[.6,1,1],26-44*k,10-46*k); s.links(p,V(*s.hand)+V(.14*k,.10*k,-.05*k)+h*[.6,1,.6]*k); s.flagge(p,t,2,1-k); s.rtuch(p,2-3*k,t,1,1-k); s.zoepfe(p,-5+24*k); [p.turn('shin'+b,pitch(10*k)) for b in 'LR']
    def death(s,p,t): s.fall(p,'death',t)
    def death2(s,p,t): s.fall(p,'death2',t)
    def treiben(s,p,clip,t): q=2*math.pi*t; s.sitz(p,clip,t,10,0); s.lanze(p,(.24,-.44,1.40),60+14*math.sin(2*q),-20); s.links(p,(.16,.44,1.45+.08*math.sin(2*q+1)),pitch(-110)); s.flagge(p,t,2,2); s.rtuch(p,8,t,2,2); s.beine(p,t,4,2); s.zoepfe(p,10*math.sin(2*q))
    def swept(s,p,t): s.treiben(p,'swept',t)
    def swept2(s,p,t): s.treiben(p,'swept2',t)
def _rx(a): c,q=math.cos(math.radians(a)),math.sin(math.radians(a)); return np.array([[c,0,q],[0,1,0],[-q,0,c]]) if False else np.array([[1,0,0],[0,c,-q],[0,q,c]])
