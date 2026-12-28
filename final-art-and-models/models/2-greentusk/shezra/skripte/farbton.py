"""farbton.py OUTDIR Name painted.pkl : run after hell.py. Sets the colour of each material for the blue shade of the game: skin greener, iron and wood warmer (rust), hair nearly as it was, team cloth with a full mask. The material of every triangle comes from the painted parts (nearest point). Idempotent: keeps its input as T_Name_C1.png, delete that after a new hell.py run."""
import sys,os,shutil,pickle,numpy as np; from PIL import Image,ImageDraw,ImageFilter; from scipy.spatial import cKDTree
import fig2glb as f2; Image.MAX_IMAGE_PIXELS=None
o,n,pk=sys.argv[1:4]; f=f'{o}/T_{n}_C.png'; b=f'{o}/T_{n}_C1.png'; os.path.exists(b) or shutil.copy(f,b)
SKIN={'arm','head','body','bein','hand','fuss','ohr'}; HAIR={'mane','maehne','zopf','bart','haar','hair'}; IRON={'chain','axeblade','axehead','schiene','haft','rivet','kessel','band','tuskband','wrap','kugel','rand','iron'}
G=[(1,SKIN),(2,IRON),(3,HAIR),(5,{'kamm'})]; V=[];K=[]
ps=pickle.load(open(pk,'rb')); names=sorted({p.name for p in ps}); print('left alone:',[q for q in names if not any(q in s for _,s in G)])
for p in ps:
    k=next((i for i,s in G if p.name in s),0); st=2 if len(p.v)>4000 else 1; V.append(p.v[::st]); K.append(np.full(len(V[-1]),k,np.uint8))
t=cKDTree(np.concatenate(V).astype(np.float32),balanced_tree=False,compact_nodes=False); K=np.concatenate(K)
L=f2.read(f'{o}/{n}.fig',0)[0]; F=L['F'].reshape(-1,3); U=L['U'].reshape(-1,3,2); c=(L['P']/100)[F].mean(1); d,i=t.query(c,workers=4); k=np.where(d>.03,2,K[i]); W_=L['J'][np.arange(len(L['J'])),L['W'].argmax(1)]; k=np.where((W_[F]==20).all(1),4,k) if n=='Shezra' else k;      # joint 20 carries the glaive
print('distance mm median, 99%',np.percentile(d*1000,[50,99]).round(1),'triangles per material',np.bincount(k))
im=np.array(Image.open(b)); S=im.shape[0]; M=Image.new('L',(S,S)); D=ImageDraw.Draw(M); Q=(U*S).reshape(-1,6)
for j in np.flatnonzero(k): D.polygon(Q[j].tolist(),fill=int(k[j]))
E=np.asarray(M.filter(ImageFilter.MaxFilter(5))); M=np.asarray(M); M=np.where(M>0,M,E)
T={1:(.76,.80,.53),2:(1.10,.99,.80),3:(1.02,1,.95) if n=='Shezra' else (1.03,1,.93),4:(1.0,.96,.87),5:(1.02,.88,.70)}
HM=float(np.median(im[...,:3].mean(2)[(M==1)&(im[...,3]<30)])); print('skin median',HM)
for y in range(0,S,512):
    a=im[y:y+512]; m=M[y:y+512]; x=a[...,:3].astype(np.float32); al=a[...,3].astype(np.float32); free=np.clip((60-al)/40,0,1); lu=x.mean(2)
    for g,w in T.items():
        z=(m==g)*free
        if g==1: z=z*np.clip((.86-x[...,2]/np.maximum(x[...,1],1))/.12,0,1)    # not the white war paint
        if g==2: z=z*np.clip((70-(x[...,0]-x[...,2]))/30,0,1)                  # not the glow
        if g==1: x=x*(1+(np.clip(lu/np.float32(HM),.72,1.6)**.34-1)*z)[...,None]       # muscles catch the light, hollows stay deep
        if g==4: x=x*(1+(np.clip(lu/92,.35,1.8)**.62-1)*z)[...,None]            # bright edge, dark plate
        if g==5: lk=np.maximum(x.mean(2),1); x=x*(1+(np.where(lk>70,70+(lk-70)*.30,lk*1.12)/lk-1)*z)[...,None]     # weathered bone, no white edge
        if g==4: lk=np.maximum(x.mean(2),1); x=x*(1+(np.where(lk>120,120+(lk-120)*.45,lk)/lk-1)*z)[...,None]
        x=x*(1+(np.array(w,np.float32)-1)*z[...,None])
    a[...,:3]=np.clip(x,0,255); a[...,3]=np.where(al>90,np.maximum(al,235),al)
Image.fromarray(im).save(f,compress_level=1)

# skin: smoother where it is raised and light, so the sun draws the tendons
fo=f'{o}/T_{n}_O.png'; bo=f'{o}/T_{n}_O1.png'; os.path.exists(bo) or shutil.copy(fo,bo); R=np.array(Image.open(bo)); m=M if R.shape[0]==S else np.asarray(Image.fromarray(M).resize((R.shape[1],R.shape[0]),0)); c0=np.array(Image.open(b).resize((R.shape[1],R.shape[0]),2))[...,:3].mean(2).astype(np.float32); k=np.clip((c0/HM-.9)/.7,0,1)*(m==1); r=R[...,1].astype(np.float32); print('skin roughness',np.median(r[m==1]),'->',end=' '); r=r*(1-.10*(m==1)-.26*k); R[...,1]=np.clip(np.where(m==5,np.maximum(r,222),r),70,255); R[...,2]=np.where(m==5,R[...,2]*.15,R[...,2]); print(np.median(R[...,1][m==1]),'raised',np.median(R[...,1][k>.8]) if (k>.8).any() else ''); Image.fromarray(R).save(fo,compress_level=1)
