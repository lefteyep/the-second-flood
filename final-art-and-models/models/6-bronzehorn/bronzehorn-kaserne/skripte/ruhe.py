"""resting ox for the barracks: riding ox laid on its belly with a light head pose, reduced wool"""
import sys,json,pickle; sys.path.insert(0,'/root/w/ox'); sys.argv=['x']; import numpy as np
import glb,weights as wt,gear as ge; from base import *; from scipy.spatial.transform import Rotation as Ro
O=pickle.load(open('/root/w/ox.pkl','rb')); ge.SEAT[:]=O['seat']; L=pickle.load(open('/root/w/low.pkl','rb')); O['wool']=[g for g in O['wool']]
glb.LEVELS['rest']=dict(solid=.17,cloth=(22,6),flat=1,wool=dict(mane=(560,6,1,2.7),crest=(60,6,1,2.7),body=(300,4,1,3.2),legF=(24,3,1,3.6),legH=(18,3,1,3.6),face=(60,3,1,4.5),fringe=(110,3,1,2.6),pelt=(130,3,1,2.6)))
v,f,u,n,W=glb.level(O,L,'rest',np.random.default_rng(5)); H=glb.joints(); I=wt.NAMES; print(I)
J=json.load(open('/root/w/mov/out/ox36.json')); D=np.fromfile('/root/w/mov/out/ox36.bin','<f4').reshape(-1,36,3,4).astype(float); c={c['name']:c for c in J['clips']}
V=v[:,[1,2,0]]
def pose(fr): M=D[fr]; q=np.einsum('nj,jab->nab',W,M); return np.einsum('nab,nb->na',q[...,:3],V)+q[...,3]
R={}
for nm in ('death','death2'):
    p=pose(c[nm]['start']+c[nm]['frames']-1); R[nm]=p; print(nm,p.min(0).round(2),p.max(0).round(2))
pickle.dump((R,V,f,u,W,H,D[0:1]),open('/root/w/bau/ruhe0.pkl','wb')); print(len(f),len(v))
