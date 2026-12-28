import sys,struct,numpy as np;from PIL import Image
Image.MAX_IMAGE_PIXELS=None
D,N,j=sys.argv[1],sys.argv[2],int(sys.argv[3]); lv=int(sys.argv[4])
b=open(f'{D}/{N}.fig','rb').read();o=16
for l in range(lv+1):
    n,k=struct.unpack_from('<II',b,o);o+=8;d={}
    for key,c,t,w in (('P',n*3,'<f4',3),('J',n*3,'<f4',3),('W',n*3,'<f4',3),('F',k*3,'<i4',3),('U',k*6,'<f4',2),('N',k*9,'<f4',3)): d[key]=np.frombuffer(b,t,c,o).reshape(-1,w);o+=c*4
F=d['F'];J=d['J'];W=d['W'];w=np.where(J==j,W,0).sum(1)/W.sum(1);g=w[F].mean(1)>.5;C=np.asarray(Image.open(f'{D}/T_{N}_C.png').convert('RGB'));S=C.shape[0];U=d['U'].reshape(-1,3,2)[g];P=d['P'][F[g]]
r=np.random.default_rng(0).dirichlet((1,1,1),30);u=np.einsum('sk,fkc->fsc',r,U);p=np.einsum('sk,fkc->fsc',r,P);c=C[np.clip((u[...,1]*S).astype(int),0,S-1),np.clip((u[...,0]*S).astype(int),0,S-1)].astype(float).mean(-1)
b=c>float(sys.argv[5]);print('lod',lv,'faces',g.sum(),'mixed weights',((w>0.02)&(w<.98)).sum(),'bright faces',b.any(1).sum(),'uv size',np.abs(U-U.mean(1,keepdims=True)).max((1,2)).min()*S);i=np.where(b.sum(1)>4)[0][:12];print(np.c_[p[i].mean(1).round(1),(U[i].mean(1)*S).round(0),np.linalg.norm(P[i,0]-P[i,1],axis=1).round(1)])
