"""hell.py OUTDIR Name [rings.npy] : lifts the team cloth to the brightness of the orc warrior (sRGB median about 125) and, with ring places (x,y,z,radius), paints ear rings as worn bronze. Works on T_Name_C.png, keeps the first state as T_Name_C0.png"""
import sys,os,shutil,numpy as np; from PIL import Image,ImageDraw,ImageFilter; Image.MAX_IMAGE_PIXELS=None
o,n=sys.argv[1:3]; f=f'{o}/T_{n}_C.png'; b=f'{o}/T_{n}_C0.png'; os.path.exists(b) or shutil.copy(f,b)
a=np.array(Image.open(b)); m=a[...,3]>128; med=np.median(a[...,:3][a[...,3]>200].mean(1)); g=float(os.environ.get("HELL","125"))/med; print('median',med,'gain',round(g,2))
c=a[...,:3].astype(np.float32); w=np.clip((a[...,3:].astype(np.float32)-70)/110,0,1); c=c*(1+(g-1)*w); a[...,:3]=np.clip(255*(1-np.exp(-c/255*1.0))*0+np.minimum(c,235),0,255); a[...,3]=np.where(a[...,3]>70,np.clip(a[...,3].astype(int)*1.15+10,0,255),a[...,3])
if len(sys.argv)>3:
    import fig2glb as f2; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    L=f2.read(f'{o}/{n}.fig',0)[0]; P=L['P']/(100 if np.abs(L['P']).max()>10 else 1); F=L['F'].reshape(-1,3); U=L['U'].reshape(-1,3,2); _,u=np.unique(np.round(P,4),axis=0,return_inverse=True); G=u.ravel()[F]; e=np.r_[G[:,:2],G[:,1:]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(G.max()+1,)*2),False); c=l[G[:,0]]
    im=Image.new('L',a.shape[1::-1]); d=ImageDraw.Draw(im); S=a.shape[0]; T=0
    for r in np.load(sys.argv[3]):
        x=np.linalg.norm(P-r[:3],axis=1); near=np.abs(x-r[3])<.009; ok=np.bincount(c,near[F].all(1),k)/np.maximum(np.bincount(c,minlength=k),1)>.95; t=np.flatnonzero(ok[c]); T+=len(t); print(r.round(3),'triangles',len(t))
        for q in U[t]: d.polygon([(v[0]*S,v[1]*S) for v in q],fill=255)
    M=np.asarray(im.filter(ImageFilter.MaxFilter(5)))>0; y=a[...,:3][M].mean(1,keepdims=True); y=y/max(np.median(y),1); a[...,:3][M]=np.clip(np.array([158,118,72])*np.clip(y,.55,1.25),0,255); a[...,3][M]=0
Image.fromarray(a).save(f,compress_level=1)
