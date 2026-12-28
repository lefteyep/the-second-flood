import numpy as np,json
from motion import *
import clips as c
sel=c._dom==I('itemR'); v=c._V[sel]; v=v[:,[2,0,1]] # kit axes x fwd,y left,z up
p=v-v.mean(0); w,U=np.linalg.eigh(p.T@p); print('sword n',len(v),'axes',U.T.round(3),np.sqrt(w/len(v)).round(3)); print('SWA',g['SWA'],'FORE',FORE)
B=np.asarray(BL_REST); print('normal in blade frame',(B.T@U[:,0]).round(3), 'wide',(B.T@U[:,1]).round(3),'long',(B.T@U[:,2]).round(3))
s=c._V[c._dom==I('itemL')][:,[2,0,1]]; print('shield',s.min(0),s.max(0))
