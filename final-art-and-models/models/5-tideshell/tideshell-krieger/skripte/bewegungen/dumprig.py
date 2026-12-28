import sys,os; sys.path[:0]=['/root/st','/root/st/ref']; sys.argv=['x']
import numpy as np, game, foot
r=game.rig(); np.savez('/root/anim/rig.npz',names=r.names,parent=[r.parent[n] or '' for n in r.names],head=np.array([r.head[n] for n in r.names]),SWA=game.SWA,AX=game.AX,SF=game.SF,FI=foot.FI)
for n in r.names: print(n,r.parent[n],r.head[n].round(3))
print('SWA',game.SWA,'SF',game.SF.round(2)); 
