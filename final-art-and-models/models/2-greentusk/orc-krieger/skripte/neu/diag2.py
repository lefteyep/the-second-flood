import sys,numpy as np,pickle,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS=None; D=sys.argv[1]; f2.OUT=D; L,A=f2.read(D+'/OrcWarrior.fig',0); F=L['F'].reshape(-1,3); r=(L['P']/100*[1,-1,1])[F].mean(1); U=L['U'].reshape(-1,3,2).mean(1); im=np.asarray(Image.open(D+'/T_OrcWarrior_C.png').convert('RGB')).astype(int); s=im.shape[0]; X=(U[:,0]*s).astype(int); Y=(U[:,1]*s).astype(int)
import neukopf,feinschliff,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): P=feinschliff.fix(pickle.load(open('/root/w/painted.pkl','rb')))
T=[(p,cKDTree(p.v)) for p in P]
srgb=lambda x:(np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055)*255).astype(int)
cand=np.flatnonzero((r[:,0]>.6)&(np.abs(r[:,1])<.12)&(r[:,2]>1.3)&(r[:,2]<1.6)); rg=np.random.default_rng(1)
for i in rg.choice(cand,22,False):
    d=[t.query(r[i]) for _,t in T]; k=int(np.argmin([x[0] for x in d])); p=T[k][0]; h=p.col[d[k][1]]; print(r[i].round(3),p.name,round(d[k][0]*1000,1),'mm tex',im[Y[i],X[i]],'should',srgb(h))
