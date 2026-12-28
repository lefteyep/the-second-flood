"""Archers for the platform of the giant ox: upper body of the finished mask warrior (coarse level), spear taken away, bow, arrow and quiver added. Written in ox units, one small 512 picture."""
import sys,pickle; sys.path.insert(0,'/root/w/wache/py'); sys.path.insert(0,'/root/w/ox'); import numpy as np, glbsicht as g; from base import *; from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
G=g.G('/root/w/wache/w.glb'); p=G.j['meshes'][2]['primitives'][0]; J=g.acc(G.j,G.b,p['attributes']['JOINTS_0']); W=g.acc(G.j,G.b,p['attributes']['WEIGHTS_0']).astype(float); P,N,U,F=G.mesh(2,'bind'); P=P.astype(float); N=np.nan_to_num(N.astype(float)); main=J[np.arange(len(J)),W.argmax(1)]
piv=np.linalg.inv(G.ib)[:,:3,3]@g.Z.T; ax=lambda v,a:(lambda k,K:np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K)(0,(lambda x:np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]))(np.array(v,float)/np.linalg.norm(v)))
def to(a,b): a,b=nrm(np.array(a,float)),nrm(np.array(b,float)); c=np.cross(a,b); return ax(c if np.linalg.norm(c)>1e-6 else [0,0,1],np.arccos(np.clip(a@b,-1,1)))
def M4(R,q): M=np.eye(4); M[:3,:3]=R; M[:3,3]=q-R@q; return M
def pose(aim,seed,turn=0.):
    """left arm holds the bow toward aim, right hand draws to the cheek"""
    A=np.tile(np.eye(4),(len(piv),1,1)); aim=nrm(np.array(aim,float)); s,e,h=piv[10],piv[11],piv[12]; R1=to(e-s,aim+[0,.10,-.10]); m1=M4(R1,s); e1=(m1@np.r_[e,1])[:3]; R2=to(R1@(h-e),aim); m2=M4(R2,e1)@m1; A[10]=m1; A[11]=A[12]=A[13]=m2; bow=(m2@np.r_[h,1])[:3]+aim*.09
    s,e,h=piv[17],piv[18],piv[19]; R1=to(e-s,[-.15,-1.,.10]); m1=M4(R1,s); e1=(m1@np.r_[e,1])[:3]; cheek=piv[4]+np.array([.20,-.10,.03]); R2=to(R1@(h-e),cheek-e1); m2=M4(R2,e1)@m1; A[17]=m1; A[18]=A[19]=A[20]=m2; hand=(m2@np.r_[h,1])[:3]
    B=np.einsum('nk,nkij->nij',W,A[J]); q=np.einsum('nij,nj->ni',B[:,:3,:3],P)+B[:,:3,3]; n=nrm(np.einsum('nij,nj->ni',B[:,:3,:3],N)); keep=~np.isin(main,[20,14,15,16,21,22,23,8,25,7])&(P[:,2]>.92); f=F[keep[F].all(1)]; V=[q]; NN=[n]; UU=[U.astype(float)*[1,.92]]; FF=[f]
    def add(c,r,sw,seg=6): v,f_=tube(c,r,seg); o=sum(len(x) for x in V); V.append(v); NN.append(normals(v,f_)); UU.append(np.tile([(sw+.5)/8,.96],(len(v),1))); FF.append(f_+o)
    t=np.linspace(-1,1,17); side=np.array([0,0,1.]); C=bow+side*(t*.66)[:,None]+aim*((-.30*np.abs(t)**1.7+.10*np.abs(t)**6))[:,None]; add(C,.021*(1-.55*np.abs(t)**2),0); add(np.array([C[0],hand,C[-1]]),np.full(3,.006),1,3); add(np.array([hand-aim*.06,(hand+bow)/2,bow+aim*.16]),np.full(3,.009),2,4); add(np.array([bow+aim*.14,bow+aim*.20,bow+aim*.26]),np.array([.024,.016,.002]),3,4)
    qv=np.array([-.24,-.12,1.18]); add(np.array([qv,qv+[-.03,-.05,.28],qv+[-.05,-.10,.56]]),np.array([.055,.065,.07]),0,8)
    for k in range(4): b=qv+[-.05+.03*np.cos(k*1.7),-.10+.03*np.sin(k*1.7),.52]; add(np.array([b,b+[-.02,-.02,.10],b+[-.03,-.03,.19]]),np.array([.012,.022,.018]),4,4)
    return np.concatenate(V),np.concatenate(NN),np.concatenate(UU),np.concatenate(FF)
S=.315; OUT=[]     # ox units: half of the real size
def place(a,at,face):
    v,n,u,f=a; c,s=np.cos(face),np.sin(face); R=np.array([[c,-s,0],[s,c,0],[0,0,1.]]); use=np.unique(f); m=np.full(len(v),-1); m[use]=np.arange(len(use)); w=((v[use]-[0,0,.92])*S)@R.T+at; return w,m[f],u[use],n[use]@R.T
Z0=1.672
A1=pose((1,.18,-.22),1); A2=pose((1,.30,-.08),2)
for a,at,fc in ((A1,(-.02,.527,Z0),np.pi/2-.35),(A2,(-.62,.527,Z0),np.pi/2+.25),(A1,(-.05,-.527,Z0),-np.pi/2+.30),(A2,(-.66,-.527,Z0),-np.pi/2-.2)): OUT.append(place(a,np.array(at),fc))
print('archer triangles',[len(o[1]) for o in OUT],'top',[round(float(o[0][:,2].max()),3) for o in OUT],'y',[(round(float(o[0][:,1].min()),2),round(float(o[0][:,1].max()),2)) for o in OUT])
rz=lambda A:np.dstack([np.asarray(Image.fromarray(A[...,i].astype(F_)).resize((512,471),Image.BOX)) for i in range(A.shape[2])]); F_=np.float32; c=rz(G.img(0)/255.); nn=rz(G.img(1)[...,:3]/255.); o=rz(G.img(2)[...,:3]/255.); sw=np.zeros((41,512,4)); sw[...,:3]=.4
for k,q in enumerate(((.36,.22,.12),(.72,.64,.50),(.45,.31,.18),(.42,.42,.44),(.78,.70,.58))): sw[:,k*64:(k+1)*64,:3]=q
C=np.vstack([c,sw]); NT=np.vstack([nrm(nn*2-1)*.5+.5,np.tile([.5,.5,1.],(41,512,1))]); O=np.vstack([o,np.tile([1.,.8,0.],(41,512,1))]); C[...,:3]=np.where(C[...,3:]<.5,np.clip(C[...,:3]*1.22,0,1),np.clip(C[...,:3]*1.05*np.array([1.20,.95,.82]),0,1)); O[...,0]=np.maximum(O[...,0],.88); pickle.dump(dict(m=OUT,C=C[...,:3],T=C[...,3],N=NT,O=O),open('/root/w/archer.pkl','wb'))
