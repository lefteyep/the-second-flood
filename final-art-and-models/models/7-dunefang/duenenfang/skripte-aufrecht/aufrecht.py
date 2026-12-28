"""skeleton weights for the upright Dunefang: every point follows the nearest limb, distance measured in limb thicknesses"""
import json,numpy as np
from kit import V,Rig
M='/mnt/project-files/footmen/modelle/duenenfang/masse/gelenke.json'
PAR=dict(hips='root',spine='hips',chest='spine',head='neck',jaw='head',capeA='chest',capeB='capeA',skirtF='hips',skirtB='hips',neck='chest',tail1='hips',tail2='tail1',earL='head',earR='head',chain1='itemR',chain2='chain1')
for s in 'LR': PAR.update({'arm'+s:'chest','fore'+s:'arm'+s,'hand'+s:'fore'+s,'item'+s:'hand'+s,'thigh'+s:'hips','shin'+s:'thigh'+s,'foot'+s:'shin'+s,'toes'+s:'foot'+s,'claw'+s:'hand'+s})
def rig(fig):
    d=json.load(open(M))[fig]; g=d['gelenke']; o=d['reihenfolge']; P=dict(PAR,ball='chain2' if 'chain2' in g else 'itemR'); return Rig({b:(None if b=='root' else P[b],g[b]) for b in o}),d
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1))
class Gewichte:
    def __init__(s,R,size=1.):
        H=R.head; s.H=H; z=size; s.S=dict(hips=(H['hips']-V(0,0,.05),H['spine'],.20*z),spine=(H['spine'],H['chest'],.20*z),chest=(H['chest'],H['neck'],.23*z),neck=(H['neck'],H['head'],.16*z))
        for n in 'LR':
            u=lambda a,b:a+(b-a)
            s.S.update({'arm'+n:(H['arm'+n],H['fore'+n],.115*z),'fore'+n:(H['fore'+n],H['hand'+n],.09*z),'hand'+n:(H['hand'+n],H['claw'+n],.07*z),'thigh'+n:(H['thigh'+n],H['shin'+n],.14*z),'shin'+n:(H['shin'+n],H['foot'+n],.09*z),'foot'+n:(H['foot'+n],H['toes'+n],.07*z),'toes'+n:(H['toes'+n],H['toes'+n]+V(.12,0,0)*z,.07*z)})
    def seg(s,P,only,p=7):
        o={}
        for b in only: a,c,r=s.S[b]; d=c-a; t=np.clip((P-a)@d/max(d@d,1e-9),0,1); o[b]=1/(np.linalg.norm(P-a-t[:,None]*d,axis=1)/r+.12)**p
        n=sum(o.values()); return {k:v/n for k,v in o.items()}
    BODY=['hips','spine','chest','neck']+[a+n for a in('arm','fore','hand','thigh','shin','foot','toes') for n in 'LR']
    def top3(s,o):
        k=list(o); W=np.stack([o[b] for b in k],1); c=np.sort(W,1)[:,-3:-2] if W.shape[1]>3 else 0; W=np.where(W<c,0,W); W=np.where(W<.03,0,W); W/=W.sum(1,keepdims=True); return {b:W[:,i] for i,b in enumerate(k)}
    def koerper(s,P): return s.top3(s.seg(P,s.BODY))
    def nur(s,*b): return lambda P:s.top3(s.seg(P,b))
    def bein(s,n): return s.nur('thigh'+n,'shin'+n,'foot'+n,'toes'+n)
    def arm(s,n): return s.nur('arm'+n,'fore'+n,'hand'+n)
