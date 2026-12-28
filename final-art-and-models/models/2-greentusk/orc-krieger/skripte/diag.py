import sys,numpy as np,pickle,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS=None
for D in sys.argv[1:]:
    f2.OUT=D; L,A=f2.read(D+'/OrcWarrior.fig',0); P=L['P']/100; print(D,P.min(0).round(2),P.max(0).round(2)); F=L['F'].reshape(-1,3); U=L['U'].reshape(-1,3,2); im=np.asarray(Image.open(D+'/T_OrcWarrior_N.png').convert('RGB')).astype(np.float32); s=im.shape[0]
    c=U.mean(1); r=P[F].mean(1)*[1,-1,1]; lo=np.empty(len(F))
    x=(c[:,0]*s).astype(int).clip(2,s-3); 
    for nm,y in(('1-v',((1-c[:,1])*s).astype(int).clip(2,s-3)),('v',(c[:,1]*s).astype(int).clip(2,s-3))):
        v=np.stack([im[y+a,x+b] for a in(-2,0,2) for b in(-2,0,2)]).std(0).sum(1); flat=v<1.2; box=(r[:,0]>.55)&(np.abs(r[:,1])<.3)&(r[:,2]>1.15)&(r[:,2]<1.75); print(nm,'flat triangles',flat.mean().round(3),'on the head',flat[box].mean().round(3),box.sum())
