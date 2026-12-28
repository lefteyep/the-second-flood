import sys,struct,numpy as np;from PIL import Image
Image.MAX_IMAGE_PIXELS=None
D,N,j=sys.argv[1],sys.argv[2],20
b=open(f'{D}/{N}.fig','rb').read();o=16;n,k=struct.unpack_from('<II',b,o);o+=8;d={}
for key,c,t,w in(('P',n*3,'<f4',3),('J',n*3,'<f4',3),('W',n*3,'<f4',3),('F',k*3,'<i4',3),('U',k*6,'<f4',2)): d[key]=np.frombuffer(b,t,c,o).reshape(-1,w);o+=c*4
F=d['F'];g=(d['J'][F[:,0],0]==j);C=np.asarray(Image.open(f'{D}/T_{N}_C.png').convert('RGB'));S=C.shape[0];U=d['U'].reshape(-1,3,2)[g].mean(1);c=C[np.clip((U[:,1]*S).astype(int),0,S-1),np.clip((U[:,0]*S).astype(int),0,S-1)].astype(float).mean(1);P=d['P'][F[g]].mean(1);print('faces',g.sum(),'bright',(c>150).sum(),np.percentile(c,[5,50,95,99]))
print(P[c>150][:8].round(0)); print('tri size cm, long edges',np.sort(np.linalg.norm(np.diff(d['P'][F[g]],axis=1),axis=2).max(1))[-5:].round(1))
