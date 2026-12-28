"""meshjson.py OUTD level out.json : light level of the figure as input for the movement engine"""
import sys,json,numpy as np,fig2glb as f2,game_gorrak as g
f2.OUT=sys.argv[1]; L,A=f2.read(f2.OUT+'/Gorrak.fig',int(sys.argv[2])); C=f2.C; P=L['P']@C.T/100; J=L['J'].astype(int); W=L['W'].astype(float); print(P.min(0),P.max(0),J.shape,W[:3])
if J.shape[1]==3: J=np.c_[J,0*J[:,:1]]; W=np.c_[W,0*W[:,:1]]
J=np.where(W>0,J,0); W=W/W.sum(1,keepdims=True); Hg=(np.array([g.R.head[b] for b in g.R.names])*[1,-1,1])@C.T; I=np.tile(np.eye(4),(len(Hg),1,1)); I[:,3,:3]=-Hg
il=g.R.names.index('itemL'); V=np.vstack([np.c_[P,J,W],np.r_[Hg[g.R.names.index('foreL')],il,0,0,0,1,0,0,0]])      # one hidden point on the empty shield joint, the engine asks for it
json.dump(dict(v=V.tolist(),ib=I.ravel().tolist()),open(sys.argv[3],'w')); print(len(P))
