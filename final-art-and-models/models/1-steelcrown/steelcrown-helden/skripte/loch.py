"""python3 loch.py k : open edges (holes) of the baked mesh, by joint and height"""
import sys,struct,numpy as np,srig
from collections import Counter
k=sys.argv[1]; N=srig.CFG[k]['name']; b=open(f'ex_{k}/{N}.fig','rb').read(); o=16; NM=srig.names(k)
for l in range(2):
    n,t=struct.unpack_from('<II',b,o); o+=8; d={}
    for key,c,ty,w in (('P',n*3,'<f4',3),('J',n*3,'<f4',3),('W',n*3,'<f4',3),('F',t*3,'<i4',3),('U',t*6,'<f4',2),('N',t*9,'<f4',3)): d[key]=np.frombuffer(b,ty,c,o).reshape(-1,w); o+=c*4
    P,F=d['P'],d['F']; _,q=np.unique(P.round(3),axis=0,return_inverse=True); q=q.ravel(); f=q[F]; e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); ev=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); u,i,c=np.unique(e,axis=0,return_index=True,return_counts=True); op=ev[i[c==1]]; j=d['J'][op[:,0],d['W'][op[:,0]].argmax(1)].astype(int)
    print('lod',l,'faces',t,'open edges',len(op),Counter(NM[x] for x in j).most_common(9)); m=j==NM.index('itemR'); p=P[op[m,0]]; print(np.histogram(p[:,2],12) if m.any() else '')
