import sys; from hl import *; import cv2; from scipy.spatial.transform import Rotation as R
def toimg(name,P):
    q=np.load(name+'_fit.npz'); p=q['pose']; r=R.from_euler('yxz',p[:3]); v=np.stack([P[:,0],P[:,2],-P[:,1]],1); c=r.apply(v)+[p[3],p[4],0]; z=p[5]*10-c[:,2]; f=float(q['f']); return np.stack([q['size'][0]/2+f*c[:,0]/z,q['size'][1]/2-f*c[:,1]/z],1),z
def facing(name,P,N):
    q=np.load(name+'_fit.npz'); p=q['pose']; r=R.from_euler('yxz',p[:3]); eye=b(r.inv().apply(np.array([-p[3],-p[4],p[5]*10]))); V=eye-P; V/=np.linalg.norm(V,axis=-1,keepdims=True); return (N*V).sum(-1)
def run(name,res=2048):
    m=np.load(f'{name}_map0_{res}.npz'); ok=m['ok']; P=m['P'][ok].astype(float); N=m['N'][ok].astype(float); N/=np.linalg.norm(N,axis=1)[:,None]; xy,z=toimg(name,P); fc=facing(name,P,N)
    im=cv2.imread(name+'_ref.png').astype(np.float32)/255; H,W_=im.shape[:2]; 
    # depth buffer for hidden parts
    s=np.load(name+'_sub2.npz'); u,zz=toimg(name,s['v']); Z=np.full((H//4+2,W_//4+2),1e9); ii=np.clip((u/4).astype(int),0,[W_//4+1,H//4+1]); np.minimum.at(Z,(ii[:,1],ii[:,0]),zz); Z=cv2.erode(Z.astype(np.float32),np.ones((3,3)))
    jj=np.clip((xy/4).astype(int),0,[W_//4+1,H//4+1]); vis=(z<Z[jj[:,1],jj[:,0]]+.7)&(fc>.1)
    lin=im**2.2; S=cv2.remap(lin,xy[:,0].astype(np.float32).reshape(1,-1),xy[:,1].astype(np.float32).reshape(1,-1),cv2.INTER_CUBIC)[0] if len(xy)<32000 else np.concatenate([cv2.remap(lin,a[:,0].astype(np.float32).reshape(-1,1),a[:,1].astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR)[:,0] for a in np.array_split(xy,len(xy)//30000+1)])
    out=np.zeros((res,res,3),np.float32); out[ok]=S[:,::-1]; v=np.zeros((res,res),np.float32); v[ok]=vis*np.clip(fc*2.5-.3,0,1); np.savez(name+'_proj.npz',S=out,vis=v)
    cv2.imwrite('v.png',np.hstack([(np.clip(out,0,1)**.4545*255)[:,:,::-1].astype(np.uint8),cv2.cvtColor((v*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)])[::2,::2])
if __name__=='__main__': run(sys.argv[1])
