"""python bank36.py ox : adds joint 35 'sattel' (the seat, carried by the back) to a movement bank"""
import sys,json,numpy as np; sys.path.insert(0,'/root/w/ox'); import weights as wt,pickle
n=sys.argv[1]; J=json.load(open(f'out/{n}.json')); D=np.fromfile(f'out/{n}.bin','<f4').reshape(-1,J['joints'],3,4); assert J['joints']==35 and list(J['names'])==wt.NAMES[:35]
seat=np.array(json.loads(sys.argv[2])) if len(sys.argv)>2 else np.array([-.13,0,1.685]); w=wt.torso(seat[None])[0,:35]; g=seat[[1,2,0]]; M=np.einsum('j,fjab->fab',w,D); u,s,v=np.linalg.svd(M[...,:3]); R=u@v; p=np.einsum('fab,b->fa',M[...,:3],g)+M[...,3]; S=np.concatenate([R,(p-R@g)[...,None]],-1)[:,None]
np.concatenate([D,S],1).astype('<f4').tofile(f'out/{n}36.bin'); J['joints']=36; J['names']=list(J['names'])+['sattel']; J['seat']=seat.tolist(); json.dump(J,open(f'out/{n}36.json','w'),indent=1); print('ok',{wt.NAMES[i]:round(float(x),2) for i,x in enumerate(w) if x>0},'seat height',p[:,1].min(),p[:,1].max())
