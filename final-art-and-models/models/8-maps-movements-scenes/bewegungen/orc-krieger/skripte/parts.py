import sys,json,numpy as np
from omotion import *
B=json.load(open(D+'/out/orc.json'));dat=np.fromfile(D+'/out/orc.bin','<f4').reshape(-1,NB,3,4);m=np.array(MESH['v']);v,J,W=m[:,:3],m[:,3:7].astype(int),m[:,7:];dom=J[np.arange(len(m)),W.argmax(1)]
for a in sys.argv[1:]:
    n,f=a.split(':');c=[c for c in B['clips'] if c['name']==n][0];M=dat[c['start']+int(float(f)*(c['frames']-1))];z=sum(W[:,k]*(np.einsum('vj,vj->v',M[J[:,k],1,:3],v)+M[J[:,k],1,3]) for k in range(4));print(a,' '.join(f'{NAMES[b]}{z[dom==b].min():+.2f}' for b in range(NB) if (dom==b).any()))
