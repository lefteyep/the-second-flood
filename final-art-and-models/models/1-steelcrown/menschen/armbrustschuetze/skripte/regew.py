"""python regew.py <in.fig> <out.fig> : new weights for a finished game mesh without a new bake; every point asks the nearest point of the sculpt which part it belongs to and that part's wfun."""
import sys,struct,numpy as np,arm,game_arm
from scipy.spatial import cKDTree
src,dst=sys.argv[1:3]; P=arm.make(.3); 
for p in P:
    if p.name=='sleeve': s=p.bone[-1]; p.wfun=(lambda s:lambda q:(lambda t:{'arm'+s:1-t,'fore'+s:t})(sst_(-.045,.055,(q*[1,1 if s=='L' else -1,1]-arm.EL)@arm.nrm(arm.WR-arm.SH))))(s)
from ek import sst as sst_
ALL=np.concatenate([p.v for p in P]); id_=np.repeat(np.arange(len(P)),[len(p.v) for p in P]); T=cKDTree(ALL); names=game_arm.bones().names; b=bytearray(open(src,'rb').read()); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; NEU=set((sys.argv[3] if len(sys.argv)>3 else 'cowl,feather,padstrap,padstud').split(','))
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o); o+=8; V=np.frombuffer(bytes(b[o:o+n*12]),'<f4').reshape(-1,3)/100*[1,-1,1]; jo=o+n*12; wo=jo+n*12; J=np.frombuffer(bytes(b[jo:wo]),'<f4').reshape(-1,3).copy(); W=np.frombuffer(bytes(b[wo:wo+n*12]),'<f4').reshape(-1,3).copy(); part=id_[T.query(V)[1]]; c=0
    for i in np.unique(part):
        p=P[i]
        if p.name not in NEU: continue
        q=np.flatnonzero(part==i); D=p.wfun(V[q]) if hasattr(p,'wfun') else {p.bone:np.ones(len(q))}; F=np.zeros((len(q),nb))
        for a,w in D.items(): F[:,names.index(a)]=w
        top=np.argsort(-F,1)[:,:3]; w=np.take_along_axis(F,top,1); J[q]=top; W[q]=w/w.sum(1,keepdims=True); c+=len(q)
    b[jo:wo]=J.astype('<f4').tobytes(); b[wo:wo+n*12]=W.astype('<f4').tobytes(); o=wo+n*12+k*12+k*24+k*36; print('level',l,'points',n,'new',c)
assert o+nf*nb*48==len(b); open(dst,'wb').write(b)
