"""fast look at the sculpt with its colours (rays, no Blender): python schau.py OUT.jpg yaw el height cx cy cz w h groups [cachedir]"""
import sys,os,pickle,numpy as np,cv2; os.environ.setdefault('V','.95')
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
out,yaw,el,hh,cx,cy,cz,w,h,gr=sys.argv[1:11]; cd=sys.argv[11] if len(sys.argv)>11 else '/root/v/cache'; yaw,el=np.radians(float(yaw)),np.radians(float(el)); hh=float(hh); w,h=int(w),int(h)
Vs=[];Fs=[];Cs=[];n=0
for g in gr.split(','):
    for p in pickle.load(open(f'{cd}/{g}_0.95.pkl','rb')):
        f=p.f if p.f.shape[1]==3 else np.r_[p.f[:,:3],p.f[:,[0,2,3]]]; Vs.append(p.v); Fs.append(f+n); t=0 if p.team is None else np.asarray(p.team,float).reshape(-1,1); c=np.broadcast_to(p.col,p.v.shape); Cs.append(c*(1-t)+t*np.array([.44,.20,.028])*c.mean(1,keepdims=True)/.27); n+=len(p.v)
V=np.concatenate(Vs); F=np.concatenate(Fs); C=np.concatenate(Cs)
f=np.array([-np.cos(yaw)*np.cos(el),-np.sin(yaw)*np.cos(el),-np.sin(el)]); r=np.array([-np.sin(yaw),np.cos(yaw),0]); u=np.cross(r,f); S=2; W,H=w*S,h*S; yy,xx=np.mgrid[:H,:W]; a=hh/H; org=np.array([float(cx),float(cy),float(cz)])+r*((xx.ravel()-W/2)*a)[:,None]-u*((yy.ravel()-H/2)*a)[:,None]-f*6
sc=rs.EmbreeScene(); T=V[F].astype('f4'); TriangleMesh(sc,T); q=sc.run(org.astype('f4'),np.repeat(f[None],len(org),0).astype('f4'),output=1); p=q['primID']; ok=p>=0; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); vn=np.stack([np.bincount(F.ravel(),np.repeat(n[:,i],3),len(V)) for i in range(3)],1); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
b=np.stack([1-q['u']-q['v'],q['u'],q['v']],1)[ok]; tr=F[p[ok]]; N=np.einsum('ij,ijk->ik',b,vn[tr]); N*=np.where((N@f)>0,-1,1)[:,None]; c=np.einsum('ij,ijk->ik',b,C[tr]); sun=np.array(r*-.55+u*.75-f*.6); sun/=np.linalg.norm(sun); X=org[ok]+f*q['tfar'][ok][:,None]; sh=sc.run((X+N*.006).astype('f4'),np.repeat(sun[None],len(X),0).astype('f4'),query='OCCLUDED'); li=np.where(sh>=0,0,1) if sh.min()<0 else np.where(sh==0,0,1)
im=np.full((len(org),3),.12); im[ok]=c*((np.maximum(0,N@sun)*li)[:,None]*2.4*np.array([1,.95,.85])+(.5+.4*N[:,2:3])*np.array([.8,.9,1.1])); im=(np.clip(im,0,1)**(1/2.2)*255).reshape(H,W,3)[...,::-1].astype('u1'); cv2.imwrite(out,cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA),[1,92])
