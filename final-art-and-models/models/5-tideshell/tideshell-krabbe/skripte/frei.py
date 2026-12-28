import pickle,numpy as np,bau
from scipy.spatial import cKDTree
P=pickle.load(open('teile_klein.pkl','rb')); M=bau.Moves(bau.R); ix=bau.R.names.index
f=lambda A,bs,nm=None:np.concatenate([p.v[::4]@A[ix(p.bone)][:3,:3].T+A[ix(p.bone)][:3,3] for p in P if p.bone in bs and p.name!='weed' and (nm is None or p.name.startswith(nm))])
for c in bau.kit.CLIPS:
    o=[]
    for t in np.linspace(0,1,17):
        A=M.frame(c,t).skin(); r=cKDTree(f(A,('clawR','pinchR'))); l=cKDTree(f(A,('clawL','pinchL')))
        q=lambda t_,b,nm=None:t_.query(f(A,b,nm))[0].min(); o.append([q(r,('bolt','gun')),q(l,('bolt','gun')),q(r,('eyeR','eyeL')),q(l,('eyeL',)),q(r,('hips',),'sattel'),q(r,('crewR',)),q(cKDTree(f(A,('clawR',),'claw')),('pinchR',),'tooth'),q(l,('hips',),'saddle')])
    print(c,'R-Harpune L-Harpune R-Auge L-Auge R-Sattel R-Mann Zahn-R L-Decke',np.min(o,0).round(2))
