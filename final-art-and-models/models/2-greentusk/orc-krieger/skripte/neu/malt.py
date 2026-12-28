import orc_frozen,pickle,maler,time,glob,os
t=time.time(); P=[]
for k in orc_frozen.GROUPS: P+=pickle.load(open(f'cache_frozen/{k}.pkl','rb'))
import numpy as np
maler.paint(P)
for n in('haut','eisen','tuch','leder'):
    C=np.concatenate([p.col for p in P if maler.KIND.get(p.name)==n]); print(n,np.round(np.median(C,0),3),np.isnan(C).sum())
pickle.dump(P,open('/root/w/painted.pkl','wb'),4); print(round(time.time()-t))
