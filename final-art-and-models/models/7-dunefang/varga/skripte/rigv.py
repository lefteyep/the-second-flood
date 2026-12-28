"""Varga's joints and which joint moves which point (sheet pose = bind pose; all in sheet pixels, metres = px*K)."""
import numpy as np
from varga import J,A,K,nrm,NT,pc,GL,NETTIP
from sdr import lerp
def st(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
NAMES=['root','hips','spine','chest','head','jaw','capeA','capeB','skirtF','skirtB','armL','foreL','handL','itemL','thighL','shinL','footL','armR','foreR','handR','itemR','thighR','shinR','footR','neck','toesL','toesR','clawL','clawR','tail1','tail2','earL','earR','net1','net2','net3','net4','net5','net6']
PAR=dict(root=None,hips='root',spine='hips',chest='spine',neck='chest',head='neck',jaw='head',earL='head',earR='head',capeA='chest',capeB='capeA',skirtF='hips',skirtB='hips',tail1='hips',tail2='tail1',net1='chest',net2='net1',net3='net2',net4='net3',net5='net4',net6='net5')
for n in 'LR': PAR.update({'arm'+n:'chest','fore'+n:'arm'+n,'hand'+n:'fore'+n,'item'+n:'hand'+n,'claw'+n:'hand'+n,'thigh'+n:'hips','shin'+n:'thigh'+n,'foot'+n:'shin'+n,'toes'+n:'foot'+n})
H={k:np.asarray(v,float) for k,v in J.items()}; H['root']=np.zeros(3); H['itemL']=np.asarray(GL,float); from varga import GR; H['itemR']=np.asarray(GR,float)
IX={n:i for i,n in enumerate(NAMES)}
def seg(P,S,p=7,soft=3.):
    o={}
    for b,(a,c) in S.items(): d=c-a; t=np.clip((P-a)@d/max(d@d,1e-9),0,1); o[b]=1/(np.linalg.norm(P-a-t[:,None]*d,axis=1)+soft)**p
    s=sum(o.values()); return {k:v/s for k,v in o.items()}
def mul(o,k): return {a:b*k for a,b in o.items()}
def add(*D):
    o={}
    for d in D:
        for k,v in d.items(): o[k]=o.get(k,0)+v
    return o
TR=['hips','spine','chest','neck','head']; _T=np.array([H[k] for k in TR])
def w_tor(P):
    """trunk: place along hips-spine-chest-neck-head"""
    Q=np.vstack([_T[0]+(_T[0]-_T[1])*1.5,_T,_T[-1]+(_T[-1]-_T[-2])*1.]); best=np.full(len(P),1e9); s=np.zeros(len(P))
    for i in range(len(Q)-1): d=Q[i+1]-Q[i]; t=np.clip((P-Q[i])@d/(d@d),0,1); e=np.linalg.norm((P-Q[i]-t[:,None]*d)*[1,.6,1],axis=1); m=e<best; best=np.where(m,e,best); s=np.where(m,i-1+t,s)
    o={}; up=[st(i-.42,i+.42,s) for i in range(1,5)]; o['hips']=1-up[0]
    for i in range(1,5): o[TR[i]]=up[i-1]*(1-(up[i] if i<4 else 0))
    t=sum(o.values()); return {k:v/t for k,v in o.items()}
def w_leg(n):
    h,k,a,b=(H[x+n] for x in('thigh','shin','foot','toes')); d=nrm((b-a)*A(1,1,0))
    def f(P):
        g=seg(P,{'thigh'+n:(h,k),'shin'+n:(k,a),'foot'+n:(a,lerp(a,b,.86)),'toes'+n:(b+d*4,b+d*34)},7,3.); top=.85*st(-14,22,(P-h)@nrm(h-k)); return add(mul(g,1-top),{'hips':top})
    return f
def w_arm(n):
    a,e,w=(H[x+n] for x in('arm','fore','hand'))
    def f(P): g=seg(P,{'arm'+n:(a,e),'fore'+n:(e,w+(w-e)*.2)},7,3.); top=.70*st(-10,20,(P-a)@nrm(a-e)); return add(mul(g,1-top),{'chest':top})
    return f
def w_hand(n):
    w,c,i=H['hand'+n],H['claw'+n],H['item'+n]; u=nrm(i-w)
    def f(P): k=st(-3,4,(P-i)@u); return {'hand'+n:1-k,'claw'+n:k}
    return f
def w_body(P):
    """trunk skin: shares with upper arms and thighs where they grow out"""
    o=w_tor(P); low=np.clip(1.5*o['hips'],0,1)      # thighs never pull at the chest
    for n in 'LR':
        a,e=H['arm'+n],H['fore'+n]; k=.55*st(10,-6,np.linalg.norm(P-a,axis=1)-14)*st(-16,8,(P-a)@nrm(e-a)); o=add(mul(o,1-k),{'arm'+n:k})
        h,q=H['thigh'+n],H['shin'+n]; k=.5*st(-6,24,(P-h)@nrm(q-h))*st(4,18,np.abs(P[:,1])); k=k*low*((P[:,1]>0)==(n=='L')); o=add(mul(o,1-k),{'thigh'+n:k})
    return o
def w_tail(P): r=443-P[:,2]; h=1-st(248,272,r); b=st(300,360,r); return {'hips':h,'tail1':(1-h)*(1-b),'tail2':(1-h)*b}
def w_scarf(P):
    x,y,z=P.T; sx=790-x; o=w_tor(P); nk=.55*(o['neck']+o['head']); hd=0; sh=.40*st(30,62,np.abs(y))*(1-nk); return {'chest':1-nk-sh,'neck':nk,'armL':sh*(y>0),'armR':sh*(y<=0)}
def w_cape(P):
    r=443-P[:,2]; sx=790-P[:,0]; s=st(775,835,sx); b=st(150,235,r); c=1-s; return {'chest':c,'capeA':s*(1-b),'capeB':s*b}
def w_skirt(P):
    r=443-P[:,2]; y=P[:,1]; sx=790-P[:,0]; a=st(246,292,r); a=np.maximum(a,st(26,52,np.linalg.norm((P-H['hips'])*[1,1,0],axis=1))*.9); f=1-st(762,806,sx); l=st(-10,10,y); sd=.72*st(8,30,np.abs(y)); return {'hips':1-a,'skirtF':a*(1-sd)*f,'skirtB':a*(1-sd)*(1-f),'thighL':a*sd*l,'thighR':a*sd*(1-l)}
def w_net(P):
    """along the net from shoulder to tail end"""
    C=[pc(716,54,130)]+[H['net%d'%i] for i in range(1,7)]+[np.asarray(NETTIP,float)]; C=np.array(C); s=np.zeros(len(P)); best=np.full(len(P),1e9)
    for i in range(7): d=C[i+1]-C[i]; t=np.clip((P-C[i])@d/(d@d),0,1); e=np.linalg.norm((P-C[i]-t[:,None]*d)*[1,.3,.6],axis=1); m=e<best; best=np.where(m,e,best); s=np.where(m,i+t,s)
    o={'chest':1-st(.45,1.15,s)}; u=[st(.45,1.15,s)]+[st(i-.45,i+.45,s) for i in range(2,7)]
    for i in range(6): o['net%d'%(i+1)]=u[i]*(1-(u[i+1] if i<5 else 0))
    t=sum(o.values()); return {k:v/t for k,v in o.items()}
def w_head(raw):      # raw = Rauk's head pixels
    x,y,z=raw.T; p=680-x; r=754-z; j=st(-2.5,3,r-lerp(259,243,(p-522)/55))*(1-st(577,606,p)); return j
def of(p,P,raw=None):
    """joint shares (n, joints) for the points P of part p"""
    n,b=p.name,p.bone; one=None; M=P.mean(0)[None]
    if n=='body': o=w_body(P)
    elif n=='leg': o=w_leg(b[-1])(P)
    elif n=='arm': o=w_arm(b[-1])(P)
    elif n=='hand': o=w_hand(b[-1])(P)
    elif n=='tail': o=w_tail(P)
    elif n=='head': j=w_head(raw); t=w_tor(P); k=st(655,690,790-P[:,0]); o=add({'jaw':j,'head':(1-j)*(1-k)},mul(t,(1-j)*k))
    elif n in('scarf','scarfend'): o=w_scarf(P)
    elif n=='cape': o=w_cape(P)
    elif n=='rag': o=w_skirt(P)
    elif n in('strap','bracer'): o=(w_leg if 'shin' in b else w_arm)(b[-1])(P)
    elif n=='tusk' or (n=='wrap' and b=='skirtF'): o=w_skirt(M); one=1
    elif n in('plate',) or(n=='wrap' and b=='armR'): o={'armR':np.full(1,.6),'chest':np.full(1,.4)}; one=1
    elif b=='net': o=w_net(P) if n in('rope','net') else w_net(M); one=n in('hook','lump','knot')
    else: o={b:np.ones(len(P))}
    W=np.zeros((len(P),len(NAMES)))
    for k,v in o.items(): W[:,IX[k]]+=v if not one else float(np.ravel(v)[0])
    return W/W.sum(1,keepdims=True)
