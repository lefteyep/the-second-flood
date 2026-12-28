import sys,json,numpy as np
sys.path.insert(0,'/root/anim'); from meshinfo import load
j,acc=load('yrsa-roh.glb'); a=j['meshes'][0]['primitives'][0]['attributes']; P=acc(a['POSITION']); J=acc(a['JOINTS_0']); W=acc(a['WEIGHTS_0']); ib=acc(j['skins'][0]['inverseBindMatrices'])
dom=J[np.arange(len(J)),W.argmax(1)]; rng=np.random.default_rng(1); K=P[:,[2,0,1]]; keep=set()
for b in range(32):
    s=np.flatnonzero(dom==b)
    if not len(s): continue
    D=rng.normal(size=(60,3)); keep|=set(s[(P[s]@D.T).argmax(0)].tolist()); keep|=set(rng.choice(s,min(len(s),260),False).tolist())
k=sorted(keep); json.dump(dict(v=np.concatenate([P[k],J[k],W[k]],1).tolist(),ib=ib.ravel().tolist()),open('mesh.json','w')); print(len(k))
G=[[0,1,0],[0,0,1],[1,0,0]]
s=K[dom==20]; c=s.mean(0); u,_,vt=np.linalg.svd(s-c,full_matrices=False); ax=vt[0]*np.sign(vt[0][0]); print('sword axis',ax,'second',vt[1],'third',vt[2]); H=-ib.reshape(-1,4,4)[:,3,:3][:,[2,0,1]]; t=(s-H[20])@ax; print('along from itemR',t.min(),t.max(),'itemR',H[20],'off axis',(H[20]-c)-((H[20]-c)@ax)*ax)
for lo in np.arange(-.3,.3,.04):
    q=s[(t>=lo)&(t<lo+.04)]
    if len(q): d=q-H[20]; print(round(lo,2),len(q),'w2',np.ptp(d@vt[1]).round(3),'w3',np.ptp(d@vt[2]).round(3))
for b in range(32): 
    q=K[dom==b]; print(b,(dom==b).sum(),q.min(0).round(2) if len(q) else '',q.max(0).round(2) if len(q) else '')
