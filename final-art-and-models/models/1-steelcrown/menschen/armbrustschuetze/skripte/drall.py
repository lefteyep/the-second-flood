"""python drall.py <bank.json> <out.json> <joints: footman|ritter> [share of the twist the upper arm keeps, .15] [forearm .5]
Takes the excessive turning of the upper arms about their own axis out of a movement bank. Shoulder, elbow, wrist and hand stay exactly where they are."""
import sys,json,shutil,numpy as np
src,dst,kind=sys.argv[1:4]; ka=float(sys.argv[4]) if len(sys.argv)>4 else .15; kf=float(sys.argv[5]) if len(sys.argv)>5 else .5
if kind=='ritter': import ritter; H=ritter.N
else: import game; H=game.rig().head
H={k:np.array([v[1],v[2],v[0]],float) for k,v in H.items()}; J=json.load(open(src)); n=J['names']; D=np.fromfile(src.replace('.json','.bin'),'<f4').reshape(-1,len(n),3,4).astype(float)
def swing(a,b):
    """smallest turn that takes direction a to every b[i]"""
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b,axis=1,keepdims=True); v=np.cross(a,b); c=b@a; K=np.zeros((len(b),3,3)); K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-v[:,2],v[:,1],v[:,2],-v[:,0],-v[:,1],v[:,0]; return np.eye(3)+K+K@K/(1+np.maximum(c,-.985))[:,None,None]
def axrot(ax,w):
    ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(w)[:,None,None]*K+(1-np.cos(w))[:,None,None]*(K@K)
def split(R,d): S=swing(d,np.einsum('nij,j->ni',R,d)); Q=S.transpose(0,2,1)@R; ax=d/np.linalg.norm(d); w=np.arctan2((np.stack([Q[:,2,1]-Q[:,1,2],Q[:,0,2]-Q[:,2,0],Q[:,1,0]-Q[:,0,1]],1)@ax)/2,(np.trace(Q,axis1=1,axis2=2)-1)/2); return S,w
def put(j,R,p): D[:,j,:,3]=np.einsum('nij,j->ni',D[:,j,:,:3],p)+D[:,j,:,3]-np.einsum('nij,j->ni',R,p); D[:,j,:,:3]=R
for s in 'LR':
    c,a,f,h=[n.index(x) for x in('chest','arm'+s,'fore'+s,'hand'+s)]; d=H['fore'+s]-H['arm'+s]; e=H['hand'+s]-H['fore'+s]; Rc=D[:,c,:,:3].copy(); S,w=split(Rc.transpose(0,2,1)@D[:,a,:,:3],d); print('arm'+s,'twist before: median %.0f, most %.0f degrees'%(np.degrees(np.median(abs(w))),np.degrees(abs(w).max()))); Ra=Rc@S@axrot(d,w*ka); put(a,Ra,H['arm'+s])
    # forearm: between the upper arm and the hand
    S,w=split(Ra.transpose(0,2,1)@D[:,f,:,:3],e)
    for cl in J['clips']: i=slice(cl['start'],cl['start']+cl['frames']); w[i]=np.unwrap(w[i]); w[i]-=2*np.pi*np.round(np.median(w[i])/(2*np.pi))
    print('fore'+s,'twist %.0f, most %.0f'%(np.degrees(np.median(abs(w))),np.degrees(abs(w).max()))); put(f,Ra@S@axrot(e,w*kf),H['fore'+s])
D.astype('<f4').tofile(dst.replace('.json','.bin')); json.dump(J,open(dst,'w')) if src!=dst else None
