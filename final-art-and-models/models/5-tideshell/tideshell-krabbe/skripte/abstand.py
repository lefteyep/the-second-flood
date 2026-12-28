"""kleinster Abstand der Riesenschere zu Mannschaft, Geschuetz, Auge ueber alle Bewegungen (Meter)"""
import pickle,numpy as np,bau
from scipy.spatial import cKDTree
P=pickle.load(open('teile_klein.pkl','rb')); M=bau.Moves(bau.R); ix=bau.R.names.index
def pts(A,bs): return np.concatenate([(p.v[::6]@A[ix(p.bone)][:3,:3].T+A[ix(p.bone)][:3,3]) for p in P if p.bone in bs])
for c in bau.kit.CLIPS:
    o=[]
    for t in np.linspace(0,1,13): A=M.frame(c,t).skin(); k=cKDTree(pts(A,('clawR','pinchR'))); o.append([k.query(pts(A,b))[0].min() for b in (('crewR','crewL'),('bolt','gun'),('eyeR',))])
    print(c,np.min(o,0).round(2))
