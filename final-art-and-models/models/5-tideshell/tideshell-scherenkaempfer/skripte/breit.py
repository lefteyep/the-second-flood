"""python breit.py OUTD : claw fighter, right shoulder plates with their spikes 28 % bigger, as on the painting. After falten.py, seconds."""
import sys,struct,numpy as np,fig2glb as f2,game_kralle as G
NAME='TI_ClawFighter'; f=f'{sys.argv[1]}/{NAME}.fig'; b=open(f,'rb').read(); L,_=f2.read(f,0); o=16; n0,k0=struct.unpack_from('<II',b,o); s0=o+8; nm=list(G.R.names); j=nm.index('padR'); h=np.array(G.R.head['padR']); S=np.array([1,-1,1.]); P=L['P']*S/100
w=(L['W']*(L['J']==j)).sum(1); c=h+[0,.05,-.04]; Q=P+w[:,None]*((P-c)*np.array([.24,.28,.30])+[0,-.012,.012]); print('moved',int((w>.01).sum()),P[w>.5].min(0).round(3),P[w>.5].max(0).round(3),'->',Q[w>.5].min(0).round(3),Q[w>.5].max(0).round(3))
open(f,'wb').write(b[:s0]+(Q*S*100).astype('<f4').tobytes()+b[s0+n0*12:]); f2.read(f,0)
