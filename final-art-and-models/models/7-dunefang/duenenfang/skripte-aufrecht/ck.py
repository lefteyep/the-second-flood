import fig2glb as f2,numpy as np,sys; from PIL import Image; from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS=None
N,z=sys.argv[1:3]; L,_=f2.read(f'out/{N}.fig',0); P=L['P']/100*[1,-1,1]; F=L['F']; d=np.load(z); _,j=cKDTree(d['v']).query(P[F]); n=d['n'][j]; u=L['U']
for k in 'CON':
  for r in('_roh',''):
    a=np.asarray(Image.open(f'out/T_{N}_{k}{r}.png')); h,w=a.shape[:2]; x=np.clip((u[:,0]%1*w).astype(int),0,w-1)
    for nm,vv in(('v',u[:,1]%1),('1-v',1-u[:,1]%1)):
        y=np.clip((vv*h).astype(int),0,h-1); print(k+r,a.shape,nm,{int(q):np.round(a[y[n==q],x[n==q]].mean(0)).astype(int).tolist() for q in np.unique(n)})
