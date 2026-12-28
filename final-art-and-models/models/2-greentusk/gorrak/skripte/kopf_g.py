"""kopfhoch.py OUT.json grad vor hoch : copy of the orc movements with the head raised and pushed forward (all clips, less in deaths). The original bank stays as it is."""
import sys,json,shutil,numpy as np, fig2glb as f2, game_gorrak as g
S='/root/gb/orc/out/orc'; out=sys.argv[1]; deg,vor,hoch=map(float,sys.argv[2:5])
J=json.load(open(S+'.json')); D=np.fromfile(S+'.bin','<f4').reshape(-1,J['joints'],3,4).astype(float); N=J['names']; C=f2.C; ix=N.index
assert N==list(g.R.names); H=np.array([g.R.head[b] for b in N])*[1,-1,1]@C.T; lat=C@np.array([0,-1.,0]); fw=C@np.array([1.,0,0]); up=C@np.array([0,0,1.]); print('fwd',fw,'up',up,'lat',lat)
def rot(ax,a):      # about axes per frame
    ax=ax/np.linalg.norm(ax,axis=-1,keepdims=True); K=np.zeros((len(ax),3,3)); x,y,z=ax.T; K[:,0,1]=-z;K[:,0,2]=y;K[:,1,0]=z;K[:,1,2]=-x;K[:,2,0]=-y;K[:,2,1]=x; a=a[:,None,None]; return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
amt=np.ones(len(D))
for c in J['clips']:
    s=slice(c['start'],c['start']+c['frames']); n=c['frames']; u=np.linspace(0,1,n)
    if c['name'].startswith('death'): amt[s]=1-np.clip(u/.35,0,1)*.9
    elif c['name']=='attack5': amt[s]=1-.5*np.sin(np.pi*u)**2
    elif c['name'] in('run','run2'): amt[s]=.8
    elif c['name']=='ult': amt[s]=1-.35*np.sin(np.pi*u)**2
    elif c['name']=='castw': amt[s]=1-.5*np.sin(np.pi*u)
    elif c['name']=='awe': amt[s]=.35
    elif c['name'].startswith('swept'): amt[s]=.4
ch=D[:,ix('chest')]; Rc=ch[:,:,:3]; Nk=np.einsum('fij,j->fi',D[:,ix('neck'),:,:3],H[ix('neck')])+D[:,ix('neck'),:,3]; L=Rc@lat; T=Rc@(fw*vor+up*hoch); sg=1.
v=np.cross(lat,fw)@up; sg=1. if v>0 else -1.      # nose goes up
for b,k in(('neck',.55),('head',1.),('jaw',1.)):
    R=rot(L,sg*np.radians(deg)*k*amt); M=D[:,ix(b)]; p=M[:,:,3]-Nk; D[:,ix(b),:,3]=np.einsum('fij,fj->fi',R,p)+Nk+T*(k*amt)[:,None]; D[:,ix(b),:,:3]=R@M[:,:,:3]
D.astype('<f4').tofile(out.replace('.json','.bin')); json.dump(J,open(out,'w'))
