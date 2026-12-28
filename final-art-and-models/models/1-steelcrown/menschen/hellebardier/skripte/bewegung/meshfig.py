"""meshfig.py <in.fig> <mesh_X.json> : light level of the finished body as measuring mesh (glTF axes)"""
import sys,json,numpy as np; sys.path.insert(0,'/root/w/p2'); import figio
d=figio.read(sys.argv[1])['L'][3]; V=d['V'][:,[1,2,0]]; n=len(V); z=np.zeros((n,1)); import sys
A=np.concatenate([V,d['J'],z,d['W'],z],1); hd=json.load(open(sys.argv[3]))['heads']; dom=d['J'][np.arange(n),d['W'].argmax(1)].astype(int)
for k in range(24):
    if not (dom==k).any() or (dom==k).sum()<3: h=hd[k]; A=np.concatenate([A,[[h[1],h[2],h[0],k,0,0,0,1,0,0,0]]*3]); print('dummy',k)
json.dump(dict(v=np.round(A,5).tolist(),f=d['F'].tolist()),open(sys.argv[2],'w'))
