"""quick contact sheet without Blender: rays on the light mesh.  python blitz.py NAME OUT.jpg yaw el clip:f,f ...  env H ZC W HP BANK"""
import os,sys,json,numpy as np,cv2,time
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
E=os.environ.get; N,out,yaw,el=sys.argv[1:5]; yaw,el=np.radians(float(yaw)),np.radians(float(el)); bk=E('BANK','/root/v/anim/un/out/alle.json'); B=json.load(open(bk)); D=np.fromfile(bk[:-4]+'bin','<f4').reshape(-1,B['joints'],3,4); G=np.array([[0,1,0],[0,0,1],[1,0,0.]])
d=np.load(N+'.npz'); P,F,U,W=d['P'].astype('f8'),d['F'],d['U'],d['W']; C=np.load(N+'_C.npy',mmap_mode='r')[::2,::2].astype('f4'); O=np.load(N+'_O.npy',mmap_mode='r')[::2,::2,0].astype('f4'); S=len(C); t=C[...,3:]; C=C[...,:3]*(1-t)+t*np.array([.44,.20,.028])*C[...,:3].mean(-1,keepdims=True)/.27; C=C*(.4+.6*O[...,None])
hh,zc,w,h=float(E('H','3.4')),float(E('ZC','1.1')),int(E('W','340')),int(E('HP','380')); f=np.array([-np.cos(yaw)*np.cos(el),-np.sin(yaw)*np.cos(el),-np.sin(el)]); r=np.array([-np.sin(yaw),np.cos(yaw),0]); u=np.cross(r,f); sun=np.array(r*-.55+u*.75-f*.6); sun/=np.linalg.norm(sun)
yy,xx=np.mgrid[0:h,0:w]; a=hh/h; base=r*((xx.ravel()-w/2)*a)[:,None]-u*((yy.ravel()-h/2)*a)[:,None]-f*8; rows=[]
for arg in sys.argv[5:]:
    c,fr=arg.split(':'); c=[x for x in B['clips'] if x['name']==c][0]; R=[]
    for q in fr.split(','):
        q=min(int(q),c['frames']-1); M=D[c['start']+q].astype('f8'); A=np.einsum('ba,jbc,cd->jad',G,M[:,:,:3],G); T=M[:,:,3]@G; Q=np.zeros_like(P)
        for j in np.flatnonzero(W.max(0)>0): m=W[:,j]>0; Q[m]+=W[m,j,None]*(P[m]@A[j].T+T[j])
        cx=T[1]+A[1]@d['P'].mean(0)*0; tx=Q[W[:,1]>.5].mean(0) if (W[:,1]>.5).any() else Q.mean(0); org=base+np.array([tx[0],tx[1],zc]); V=Q[F]; V=np.concatenate([V,np.array([[[-9,-9,0],[9,-9,0],[9,9,0]],[[-9,-9,0],[9,9,0],[-9,9,0.]]])]).astype('f4'); sc=rs.EmbreeScene(); TriangleMesh(sc,V); dr=np.repeat(f[None],len(org),0).astype('f4'); H=sc.run(org.astype('f4'),dr,output=1); p=H['primID']; ok=p>=0; g=ok&(p>=len(F)); b=ok&~g; im=np.full((len(org),3),.05)
        nn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; n=nn[p]; n=np.where((n@f)[:,None]>0,-n,n); X=org+f*H['tfar'][:,None]; sh=sc.run((X+n*.006).astype('f4'),np.repeat(sun[None],len(X),0).astype('f4'),query='OCCLUDED'); li=np.where(sh>=0,0,1) if sh.min()<0 else np.where(sh==0,0,1); alb=np.full((len(org),3),.22); uv=U[F[p[b]]]; k1,k2=H['u'][b],H['v'][b]; uvp=uv[:,0]*(1-k1-k2)[:,None]+uv[:,1]*k1[:,None]+uv[:,2]*k2[:,None]; ij=np.clip((uvp*S).astype(int),0,S-1); alb[b]=C[ij[:,1],ij[:,0]]
        L=(np.maximum(0,n@sun)*li)[:,None]*2.6*np.array([1,.95,.85])+(.55+.45*n[:,2:3])*np.array([.8,.9,1.1]); im[ok]=(alb*L)[ok]; im=np.clip(im,0,1)**(1/2.2)*255; im=im.reshape(h,w,3)[...,::-1].astype('u1').copy(); cv2.putText(im,f"{c['name']} {q}",(6,16),0,.45,(255,255,255),1); R.append(im)
    rows.append(np.hstack(R))
w=max(x.shape[1] for x in rows); cv2.imwrite(out,np.vstack([cv2.copyMakeBorder(x,0,0,0,w-x.shape[1],cv2.BORDER_CONSTANT) for x in rows]),[1,88])
