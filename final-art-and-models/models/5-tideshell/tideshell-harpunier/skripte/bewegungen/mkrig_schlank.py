"""skeleton, sample points and weapon points of the slim harpoon shooter, sample points straight from the finished .fig"""
import sys,json,numpy as np; sys.path.insert(0,'/root/w/t'); import os; os.chdir('/root/w/t')
import game_harp as g,fig2glb as f2
R=g.R; np.savez('/root/w/mvh/rig.npz',names=R.names[:27],parent=[R.parent[n] or '' for n in R.names[:27]],head=np.array([R.head[n] for n in R.names[:27]]),SWA=np.array([1.,0,0]),SF=np.array([[0,0,-1.],[0,1,0],[1,0,0]]))
L,_=f2.read('/root/w/outh/TI_Harpooner.fig',0); P=L['P']*[1,-1,1]/100; J=np.c_[L['J'],0*L['J'][:,:1]].astype(int); W=np.c_[L['W'],0*L['W'][:,:1]]; d=J[np.arange(len(P)),W.argmax(1)]; rg=np.random.default_rng(1); I=[]
for j in range(30):
    s=np.flatnonzero(d==j)
    if len(s): I+=list(rg.choice(s,min(len(s),900),False))+[s[f(P[s,k])] for k in range(3) for f in(np.argmin,np.argmax)]
I=np.array(I); j=np.where(J[I]>=27,20,J[I]); json.dump({'v':np.round(np.c_[P[I][:,1],P[I][:,2],P[I][:,0],j,W[I]],5).tolist()},open('/root/w/mvh/mesh.json','w')); print(len(I))
m={k:(g.wpt(*v)+[0,g.DY,0]).tolist() for k,v in dict(string=(168,0,26.5),limbL=(306,15,8),limbR=(306,-15,8),butt=(30,0,-5),front=(352,0,0),stirrup=(394,0,8),tail=(178,0,30),tip=(606,0,30)).items()}
json.dump(m,open('/root/w/mvh/x/measured.json','w'))
