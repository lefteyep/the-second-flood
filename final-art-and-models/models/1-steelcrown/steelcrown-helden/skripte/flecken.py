"""python3 flecken.py : more brown dirt on Tamrin's wool coat, painted straight onto the finished colour sheet (after texflick.py tam, before bau.sh tam; run again any time, it starts from *.sauber2).
Blotches of 3 to 9 cm in space, so they run across texture seams; denser towards the hem, only on wool below the belt (few above it)."""
import struct,numpy as np,cv2,importlib,ek,os,shutil
from PIL import Image; from scipy.spatial import cKDTree
D='/root/w/ex_tam'; f=f'{D}/T_HE_WarPriest_C.png'; assert os.path.exists(f+'.sauber2'),'run nach_tam.py first'
b=open(f'{D}/HE_WarPriest.fig','rb').read(); n,q=struct.unpack_from('<II',b,16); o=24; d={}
for key,c,t,w in(('P',n*3,'<f4',3),('J',n*3,'<f4',3),('W',n*3,'<f4',3),('F',q*3,'<i4',3),('U',q*6,'<f4',2),('N',q*9,'<f4',3)): d[key]=np.frombuffer(b,t,c,o).reshape(-1,w); o+=c*4
I=np.array(Image.open(f+'.sauber2').convert('RGBA')); S=I.shape[0]
Q=[p for p in importlib.import_module('tam').make(.3,['coat'],False) if p.name=='coat'][0]; T=cKDTree(Q.v)
p=d['P'][d['F']]*[1,-1,1]*.01; u=d['U'].reshape(-1,3,2); c=p.mean(1); R=(c[:,2]<1.60)&(T.query(c)[0]<.012); pos=np.zeros((S,S,3),np.float32); hit=np.zeros((S,S),np.uint8)
for t in np.flatnonzero(R):
    z=u[t]*S-.5; x0,y0=np.floor(z.min(0)-2).astype(int).clip(0); x1,y1=np.ceil(z.max(0)+3).astype(int).clip(0,S); A=np.array([z[1]-z[0],z[2]-z[0]]).T
    if abs(np.linalg.det(A))<1e-6: continue
    X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); w=np.einsum('ij,...j->...i',np.linalg.inv(A),np.stack([X-z[0,0],Y-z[0,1]],-1)); w=np.concatenate([1-w.sum(-1,keepdims=True),w],-1); ok=(w>-.15).all(-1); pos[Y[ok],X[ok]]=w[ok]@p[t]; hit[Y[ok],X[ok]]=1
ys,xs=np.nonzero(hit); V=pos[ys,xs].astype(float); lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); sr=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055); L=lin(I[ys,xs,:3]/255.)
wool=(I[ys,xs,3]<90)&(L[:,0]/np.maximum(L[:,2],1e-4)<3.4)&(L@[.2126,.7152,.0722]>.05); sst=ek.sst if hasattr(ek,'sst') else (lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)))
import dreck; w=dreck.dirt(V)*wool
tint=dreck.TINT; N=L*(1-w[:,None])+L*tint*w[:,None]; I[ys,xs,:3]=np.rint(sr(N).clip(0,1)*255); print('coat texels',len(ys),'wool',wool.mean().round(2),'dirty',(w>.2).mean().round(2)); Image.fromarray(I).save(f,compress_level=1)
