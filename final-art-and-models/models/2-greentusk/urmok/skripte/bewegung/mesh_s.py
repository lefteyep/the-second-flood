"""mesh_s.py RIGMODULE painted.pkl out.json : test body for the movement engine straight from the painted parts (no export needed)"""
import sys,json,importlib,pickle,numpy as np; g=importlib.import_module(sys.argv[1]); import egame,fig2glb as f2
P=pickle.load(open(sys.argv[2],'rb')); C=f2.C; r=np.random.default_rng(1); S=np.array([1,-1,1.]); V=[]; F=[]; n0=0; prev=[]
tot=sum(len(p.v) for p in P)
for p in P:
    k=max(12,int(26000*len(p.v)/tot)); i=np.unique(np.r_[r.integers(0,len(p.v),k),p.v.argmin(0),p.v.argmax(0)]); q=p.copy(p.v[i]); W=egame.weights(p,g.R,g.special)[i]; o=np.argsort(-W,1)[:,:3]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); o=np.where(w>0,o,0)
    V.append(np.c_[(p.v[i]*S*[1,-1,1])@np.array([[0,0,1],[1,0,0],[0,1,0.]]).T if 0 else p.v[i][:,[1,2,0]],o,0*w[:,:1],w,0*w[:,:1]])
V=np.vstack(V); H=np.array([g.R.head[b] for b in g.R.names])[:,[1,2,0]]; il=g.R.names.index('itemL')
V=np.vstack([V,np.r_[H[g.R.names.index('foreL')],il,0,0,0,1,0,0,0],np.r_[H[g.R.names.index('foreR')],g.R.names.index('itemR'),0,0,0,1,0,0,0]]); I=np.tile(np.eye(4),(len(H),1,1)); I[:,3,:3]=-H
json.dump(dict(v=V.tolist(),ib=I.ravel().tolist()),open(sys.argv[3],'w')); print(len(V),V[:,:3].min(0),V[:,:3].max(0),g.R.names)
