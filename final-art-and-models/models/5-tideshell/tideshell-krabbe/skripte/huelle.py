"""nach krabbe.py: aeusserste Punkte der Scheren in Ruhelage -> huelle.npz, damit bau.py sie ueber dem Boden halten kann"""
import pickle,numpy as np
from scipy.spatial import ConvexHull
P=pickle.load(open('teile.pkl','rb')); o={}
for b in('clawR','pinchR','clawL','pinchL'): v=np.concatenate([p.v for p in P if p.bone==b and p.name!='weed']); o[b]=v[ConvexHull(v[::3]).vertices*3]
np.savez('huelle.npz',**o); print({b:len(v) for b,v in o.items()})
