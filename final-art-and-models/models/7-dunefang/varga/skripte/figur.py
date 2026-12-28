"""fig_varga.json + mesh_varga.json for the movement engine, from the joints and the light mesh"""
import json,numpy as np,sys; from varga import *; import rigv as RV
N=sys.argv[1]; D='/root/v/anim/un'; H=np.array([RV.H[k] for k in RV.NAMES])*K; m=lambda p:[round(float(x)*K,4) for x in p]; u=lambda v:[round(float(x),4) for x in nrm(v)]
e=A(.80,-.60,0); e=nrm(e-SDIR*(e@SDIR)); PX=lambda *a:m(pc(*a))
F=dict(names=RV.NAMES+['belly'],heads=np.round(np.vstack([H,[H[RV.IX['spine']]]]),4).tolist(),nb=len(RV.NAMES),blade=u(SDIR),edge=u(e),face=u(RV.H['clawL']-RV.H['handL']),up=[1,0,0],heel=.1,digi=1,jaw=10,toe=30,beast=1,drape=1,width=.22,regrip=1,edges=1,scale=1.42,cp=[.9,-22],hp=-6,nk=-6,hz=.19,ends=dict(capeB=PX(902,0,346),skirtF=PX(745,0,360),skirtB=PX(835,0,345),tail2=PX(890,0,430)),gerade=[10,22],butt=m(SBOT),tip=m(SBOT+SDIR*SLEN),
 chains=[dict(joints=['net%d'%i for i in range(1,7)],parent='chest',tip=m(NETTIP),mass=.7,r=.05,rtip=.03,damp=.10,its=8,init=1,flat=2,kurve=9,avoid=[['hips','chest',.27],['chest','neck',.24],['armL','foreL',.10],['thighL','shinL',.17],['shinL','footL',.10],['thighR','shinR',.17]])])
json.dump(F,open(D+'/fig_varga.json','w'))
d=np.load(N+'.npz'); P=d['P']; W=d['W']; rg=np.random.default_rng(1); i=rg.choice(len(P),7000,replace=False); P=P[i]; W=W[i]; J=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,J,1); w/=w.sum(1,keepdims=True); G=np.c_[P[:,1],P[:,2],P[:,0]]; json.dump(dict(v=np.round(np.c_[G,J,w],5).tolist()),open(D+'/mesh_varga.json','w')); print(len(P),'points',len(H),'joints')
