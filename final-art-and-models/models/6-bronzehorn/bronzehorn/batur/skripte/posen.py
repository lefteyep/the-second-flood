"""python posen.py mod out.jpg "clip:t:yaw:el/..." cols : quick look at poses, points instead of faces, before any bake (a second per pose)"""
import sys,importlib,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import grey_dilation
g=importlib.import_module(sys.argv[1]); import egame; from kit import Pose; from bk import *
rg=np.random.default_rng(1); X=[];C=[];N=[];Wq=[]; pal=dict(rock='#7c2326',rolle='#7c2326',aermelW='#8c2b2d',aermel='#7c2326')
nm=[]
for p in (g.prep(g.M.roh()) if hasattr(g,'prep') else g.M.roh()):
    if p.name=='rivet': continue
    w=egame.weights(p,g.R,g.special); nn=p.normals(); n=len(p.v); m=min(n,int(3000+n*.12) if n>9000 else n); i=rg.choice(n,m,replace=False); nm+=[p.name+'/'+str(p.bone)]*len(i); X.append(p.v[i]); N.append(nn[i]); c=np.clip(p.col[i]*1.0,0,1)**(1/2.2); c=np.where((p.team[i]>.5)[:,None],np.array([.52,.13,.14]),c); C.append(c); Wq.append(w[i].astype(np.float32))
X=np.concatenate(X);N=np.concatenate(N);C=np.concatenate(C);W=np.concatenate(Wq); mv=g.Moves(g.R); names=g.R.names; H=np.array([g.R.head[n] for n in names]); j=np.argsort(-W,1)[:,:3]; ww=np.take_along_axis(W,j,1); ww/=ww.sum(1,keepdims=True); S=460; im=[]; print(len(X))
for q in sys.argv[3].split('/'):
    c,t,y,e=q.split(':'); t,y,e=float(t),float(y),float(e); p=Pose(g.R); getattr(mv,c)(p,t); M=[p.world(n) for n in names]; Rm=np.array([a for a,b in M]); tt=np.array([b for a,b in M]); v=0; n=0
    for k in range(3): v=v+ww[:,k:k+1]*(np.einsum('nij,nj->ni',Rm[j[:,k]],X-H[j[:,k]])+tt[j[:,k]]); n=n+ww[:,k:k+1]*np.einsum('nij,nj->ni',Rm[j[:,k]],N)
    y_,e_=np.radians(y),np.radians(e); d=A(np.cos(y_)*np.cos(e_),np.sin(y_)*np.cos(e_),np.sin(e_)); r=nrm(np.cross(A(0,0,1),d)); u=np.cross(d,r); s=S/3.1; o=A(0,0,1.15); fl=np.linspace(-1.5,1.5,150); G0=np.stack(np.meshgrid(fl,fl),-1).reshape(-1,2); G0=np.c_[G0,0*G0[:,0]]; V_=np.r_[v,G0]; sh=.35+.65*np.clip(np.abs(n@nrm(d+A(.2,.5,.8))),0,1); K_=np.r_[C*sh[:,None],0*G0+.30]; px=((V_-o)@r*s+S/2).astype(int); py=(S/2-(V_-o)@u*s).astype(int); z=(V_-o)@d; I=np.full((S,S,3),.44); Z=np.full((S,S),-9.)
    od=np.argsort(z); 
    for a in(0,1):
        for b in(0,1):
            x2,y2=np.clip(px[od]+a,0,S-1),np.clip(py[od]+b,0,S-1); z2=z[od]-.004*(a+b); I2=np.zeros_like(I); Z2=np.full((S,S),-9.); I2[y2,x2]=K_[od]; Z2[y2,x2]=z2; m=Z2>Z; I[m]=I2[m]; Z[m]=Z2[m]
    low=v[:,2].min(); nn_=np.array(nm); uu,ii=np.unique(nn_,return_inverse=True); mn=np.full(len(uu),9.); np.minimum.at(mn,ii,v[:,2]); print(c,t,[(uu[q],round(float(mn[q]),2)) for q in np.argsort(mn)[:7] if mn[q]<-.05]); i=Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)); ImageDraw.Draw(i).text((6,4),f'{c} {t} {y:.0f}  lowest {low:.2f}',fill='white'); im.append(i)
n=int(sys.argv[4]); o=Image.new('RGB',(S*n,S*-(-len(im)//n))); [o.paste(i,(S*(k%n),S*(k//n))) for k,i in enumerate(im)]; o.save(sys.argv[2],quality=90)
