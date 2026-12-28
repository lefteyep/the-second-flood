import sys; sys.path.insert(0,'/root/w/ox'); import pickle,numpy as np; from scipy.spatial.transform import Rotation as Ro; import weights as wt
R,V,f,u,W,H,_=pickle.load(open('ruhe0.pkl','rb')); I=wt.NAMES.index; h=np.asarray(H)[:,[1,2,0]]
M=np.tile(np.eye(4)[:3],(36,1,1)).astype(float)
def tr(q,p,d): A=np.zeros((3,4)); A[:,:3]=q; A[:,3]=p-q@p+d; return A
mul=lambda A,B:np.c_[A[:,:3]@B[:,:3],A[:,:3]@B[:,3]+A[:,3]]
X=lambda a:Ro.from_euler('x',a,degrees=True).as_matrix(); Z=lambda a:Ro.from_euler('z',a,degrees=True).as_matrix()
drop=np.array([0,-.60,0]); base=tr(X(2),h[I('spine')],drop)
for j in range(36): M[j]=base
def chain(names,rots):
    P=base
    for n,r in zip(names,rots): P=mul(P,tr(r,h[I(n)],np.zeros(3))); M[I(n)]=P
    return P
for s,k in (('L',1),('R',-1)):
    P=chain(['arm'+s,'fore'+s,'paw'+s],[Z(6*k)@X(-62),X(128),X(-60)]); M[I('toesF'+s)]=P
    P=chain(['thigh'+s,'shin'+s,'hock'+s],[Z(10*k)@X(-58),X(98),X(-112)]); M[I('toesH'+s)]=P
P=mul(base,tr(X(-10),h[I('neck1')],np.zeros(3))); M[I('neck1')]=P; P=mul(P,tr(X(-8)@Ro.from_euler('y',10,degrees=True).as_matrix(),h[I('neck2')],np.zeros(3))); M[I('neck2')]=P; P=mul(P,tr(X(-6)@Ro.from_euler('y',12,degrees=True).as_matrix(),h[I('head')],np.zeros(3)))
for n in ('head','jaw','mouth','earL','earR'): M[I(n)]=P
q=np.einsum('nj,jab->nab',W,M); v=np.einsum('nab,nb->na',q[...,:3],V)+q[...,3]; print(v.min(0).round(2),v.max(0).round(2)); low=v[:,1]<.02; v[:,1]=np.where(v[:,1]<.03,.03-.02*np.tanh((.03-v[:,1])*4),v[:,1])
uu=u.copy(); uu[:,1]=1-uu[:,1]; pickle.dump((v,f,uu),open('ruhe.pkl','wb'))
