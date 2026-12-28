"""python banktent.py : movements of the giant ox. From the ox engine: slower, twice the size, the fortress rides stiffly on 'sattel', banners and streamers swing behind it."""
import json,numpy as np,sys; from scipy.spatial.transform import Rotation as Ro,Slerp; from scipy.ndimage import gaussian_filter1d as gf
sys.path.insert(0,'/root/w/ox'); import weights as wt; from tmotion import Beast,NAMES; from beast import C
K=1.75; J=json.load(open('out/tentox.json')); D=np.fromfile('out/tentox.bin','<f4').reshape(-1,35,3,4).astype(float); FPS=J['fps']; CX,FL=-.36,1.67
H=np.r_[np.array([Beast('tentox').h(n) for n in NAMES]),[[CX,0,FL]]]; I=wt.NAMES.index; H[I('flapL')]=(CX-.10,.685,FL-.035); H[I('flapR')]=(CX-.10,-.685,FL-.035); H[I('sailB')]=(CX-.90,0,FL-.035); H[I('sailA')]=(CX,0,2.9)
g=lambda p:np.asarray(p)[[1,2,0]]     # to the game's axes: y up, z forward, x left
W=wt.torso(np.array([[CX+.50,0,1.4],[CX,0,1.4],[CX-.50,0,1.4]])).mean(0)[:35]
TAKE=dict(walk=('walk',1.5),run=('trot',1.42),idle=('idle',1.4),idle2=('idle2',1.3),idle3=('victory2',1.3),ready=('ready',1.4),ready2=('ready2',1.25),ready3=('ready3',1.3),attack=('attack',1.15),attack2=('attack2',1.3),attack3=('attack3',1.15),cast=('cast',1.3),victory=('victory',1.3),hit1=('hit1',1.3),hit2=('hit2',1.3),hithard=('hithard',1.25),block1=('hit1',1.2),block2=('hit2',1.2),death=('death2',1.5),awe=('awe',1.2),panic=('trot',1.2),brace=('brace',1.2),swept=('swept',1.2))
src={c['name']:c for c in J['clips']}; out=[]; clips=[]; at=0
for name,(q,s) in TAKE.items():
    c=src[q]; M=D[c['start']:c['start']+c['frames']]; n=c['frames']; m=int(round((n-1)*s))+1; t=np.linspace(0,n-1,m); loop=c['loop']; R=np.empty((m,36,3,4))
    for j in range(35):
        h=g(H[j]); R[:,j,:,:3]=Slerp(np.arange(n),Ro.from_matrix(M[:,j,:,:3]))(t).as_matrix(); w=M[:,j,:,:3]@h+M[:,j,:,3]; w=np.stack([np.interp(t,np.arange(n),w[:,k]) for k in range(3)],1); R[:,j,:,3]=w-R[:,j,:,:3]@h
    B=np.einsum('j,fjab->fab',W,R[:,:35]); u,_,v=np.linalg.svd(B[...,:3]); r=u@v; e=Ro.from_matrix(r).as_rotvec()*(.75 if not name.startswith(('death','swept')) else 1.); p=g((CX,0,1.35)); w=B[...,:3]@p+B[...,3]
    if loop: x=np.concatenate([e[:-1]]*3); e=gf(x,2.,axis=0)[m-1:2*m-2]; e=np.r_[e,e[:1]]
    r=Ro.from_rotvec(e).as_matrix(); S=np.concatenate([r,(w-r@p)[...,None]],-1); R[:,35]=S
    # swing of the hanging cloth: follows the sideways and forward acceleration, a little late
    k=g(H[35]); top=S[...,:3]@g((CX,0,2.6))+S[...,3]; T=np.concatenate([top[:-1]]*3) if loop else top; a=gf(np.gradient(np.gradient(T,axis=0),axis=0)*FPS**2,3.,axis=0); a=a[m-1:2*m-1] if loop else a; a=np.clip(a[:m],-6,6); ph=2*np.pi*np.arange(m)/(m-1); wob=.035*np.sin(2*ph)+.02*np.sin(3*ph+1); wob=wob if loop else wob*0
    def hang(j,axis,ang): p=g(H[I(j)]); q=Ro.from_rotvec(np.outer(ang,axis)).as_matrix(); L=np.concatenate([q,(p-q@p)[...,None]],-1); R[:,I(j)]=np.concatenate([S[...,:3]@L[...,:3],(S[...,:3]@L[...,3:]+S[...,3:])],-1)
    roll=Ro.from_matrix(r).as_rotvec()[:,2]; sp=c.get('speed',0)
    hang('flapL',[0,0,1.],np.clip(-roll*.9-a[:,0]*.03+wob+.03,-.0,.5)); hang('flapR',[0,0,1.],-np.clip(roll*.9+a[:,0]*.03-wob+.03,0,.5)); hang('sailB',[1.,0,0],np.clip(.03+.02*sp+a[:,2]*.03+wob,0,.5)); hang('sailA',[0,1.,0],.16*np.sin(2*ph)*(loop*1.)+.07*np.sin(5*ph+1)*(loop*1.)+np.clip(a[:,0]*.04,-.3,.3))
    R[...,3]*=K; out.append(R.astype('<f4')); q_=dict(name=name,start=at,frames=m,loop=loop); at+=m
    if 'speed' in c: q_['speed']=round(c['speed']*K/s,4)
    if 'hit' in c: q_['hit']=c['hit']
    if 'land' in c: q_['land']=round(c['land']*s,3)
    clips.append(q_)
np.concatenate(out).tofile('out/ramox36.bin'); json.dump(dict(fps=FPS,joints=36,names=wt.NAMES,clips=clips,rest=H.tolist(),scale=K),open('out/ramox36.json','w'),indent=1); print([(c['name'],c['frames'],c.get('speed')) for c in clips])
