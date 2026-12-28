"""skeleton and sample points of the claw fighter for the movement engine: rig.npz, mesh.json"""
import sys,json,numpy as np; sys.path.insert(0,'/root/w/t'); import os; os.chdir('/root/w/t')
import game_kralle as g,egame,kralle
R=g.R; np.savez('/root/w/mvk/rig.npz',names=R.names,parent=[R.parent[n] or '' for n in R.names],head=np.array([R.head[n] for n in R.names]),CR=kralle.fr('R'),CL=kralle.fr('L'))
o=[];rg=np.random.default_rng(1)
for p in kralle.load():
    if p.name in('ring','rivet','cape'): continue
    n=min(len(p.v),260 if p.name not in('claw','finger','sole') else 600); i=rg.choice(len(p.v),n,False); q=p.copy(p.v); q.v=p.v[i]
    ext=[int(f(p.v[:,k])) for k in range(3) for f in(np.argmin,np.argmax)]; q.v=np.concatenate([q.v,p.v[ext]]); W=egame.weights(q,R,g.special); J=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,J,1); w/=w.sum(1,keepdims=True); o.append(np.c_[q.v[:,1],q.v[:,2],q.v[:,0],J,w])
o=np.concatenate(o); json.dump({'v':np.round(o,5).tolist()},open('/root/w/mvk/mesh.json','w')); print(o.shape)
