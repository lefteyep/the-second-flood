"""python3 haut.py : fine strands painted straight into the finished 4096 textures wherever the coat grows (body, arms, tail, back of the head).
Method from modelle/duenenfang/skripte-aufrecht/fellfarbe.py: noise averaged along the hair direction drives colour, relief and roughness together. Runs after game_rauk.py, before fertig.sh; can be repeated (keeps *_roh.png)."""
import os,sys,shutil,numpy as np,rauk,pelz,fig2glb as f2
from sdr import *
from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0,'/mnt/project-files/footmen/modelle/duenenfang/skripte-aufrecht'); from fellfarbe import raster
OUT=os.environ.get('OUTD','/root/w/out3'); im={}
for k in 'CNO':
    a=f'{OUT}/T_Rauk_{k}.png'; r=a.replace('.png','_roh.png')
    if not os.path.exists(r) or os.path.getmtime(a)>os.path.getmtime(r)+60 and '--neu' in sys.argv: shutil.copy(a,r)
    im[k]=np.array(Image.open(r).convert('RGBA'))
S=im['C'].shape[0]; L,_=f2.read(f'{OUT}/Rauk.fig',0); P=(L['P']/100*[1,-1,1]/K).astype('f4'); F=L['F'].reshape(-1,3)      # px, like the sculpt
V_=[];LEN=[];DIR=[];HEAD=[]
for g in rauk.GROUPS:
    if g=='fur': continue
    for p in rauk.load([g]):
        v=p.v/K; n=p.normals(); l=np.zeros(len(v)); d=np.tile(A(0,0,-1.),(len(v),1)); h=np.zeros(len(v),bool)
        if g=='body' and p.name=='body': l=pelz.lbody(v,n); d=pelz.fbody(v,n)
        elif g=='body' and p.name=='arm': l_=p.bone=='foreL'; l=pelz.larm(l_)(v,n); d=pelz.farm(l_)(v,n)
        elif g=='body' and p.name=='tail': l[:]=20; d=np.tile(A(-.35,0,-1.),(len(v),1))
        elif p.name=='head': r=p.raw/K; l=pelz.lhead(r,n); d=pelz.fhead_(r,n); l=np.where(pelz.sn.back(r)[0]<700,0,l); h[:]=True
        V_.append(v);LEN.append(l);DIR.append(nrm(d-n*(d*n).sum(1,keepdims=True))); HEAD.append(h)
V_,LEN,DIR=[np.concatenate(a) for a in(V_,LEN,DIR)]; dd,j=cKDTree(V_).query(P,workers=-1); cov=np.clip((LEN[j]-3)/6,0,1)*(dd<3); D=DIR[j]
use=np.flatnonzero(cov[F].min(1)>0); px,t,B=raster(L['U'].reshape(-1,3,2)[use]*S,S); _,u=np.unique(px[::-1],return_index=True); u=len(px)-1-u; px,t,B=px[u],t[u],B[u]; tr=F[use[t]]
q=np.einsum('nk,nkj->nj',B,P[tr]).astype('f4'); fl=nrm(np.einsum('nk,nkj->nj',B,D[tr])).astype('f4'); c=(B*cov[tr]).sum(1); print('fur points',len(px),'of',S*S)
rg=np.random.default_rng(4); vol=rg.random((96,)*3).astype('f4'); vol2=rg.random((96,)*3).astype('f4')
def lic(cell,ln,n,v):      # cell and length in px of the sheet (1 px = 4.1 mm)
    s=np.linspace(-1,1,n); w=1-.6*np.abs(s); o=np.zeros(len(q),'f4')
    for a,b in zip(s,w): o+=b*map_coordinates(v,((q+fl*(a*ln))/cell).T,order=1,mode='grid-wrap').astype('f4')
    o-=o.mean(); return o/o.std()
with TP(4) as ex: fine,mid,cl=[x.result() for x in [ex.submit(lic,*a) for a in((.62,10.,21,vol),(1.45,11.5,15,vol2),(4.,12.,9,vol))]]
h=.85*fine+.42*mid+.35*cl; h/=h.std(); hh=np.clip(.5+h*.24,0,1)
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055)
C=im['C'].reshape(-1,4); b=lin(C[px,:3]/255.); C[px,:3]=np.clip(srgb(b*(1+c[:,None]*((.52+1.05*hh[:,None])*(1+(hh[:,None]-.5)*[.10,0,-.14])-1)))*255+.5,0,255)
H=np.zeros(S*S,'f4');M=H.copy(); H[px]=hh*c; M[px]=1; H=H.reshape(S,S);M=M.reshape(S,S); gx=np.zeros_like(H);gy=gx.copy(); gx[:,1:-1]=(H[:,2:]-H[:,:-2])*M[:,2:]*M[:,:-2]; gy[1:-1]=(H[2:]-H[:-2])*M[2:]*M[:-2]
N=im['N'].reshape(-1,4); n=N[px,:3]/255.*2-1; n[:,0]-=1.6*gx.ravel()[px]; n[:,1]-=1.6*gy.ravel()[px]; N[px,:3]=np.clip((nrm(n)*.5+.5)*255+.5,0,255)
O=im['O'].reshape(-1,4); O[px,0]=np.clip(O[px,0]*(1-c*.30*(1-hh)),0,255); O[px,1]=np.clip(O[px,1]*(1-c)+c*(208-hh*24),0,255)
# the muzzle a third darker and less pink: the game's low sun burns the sheet's own brightness out to white; the nose black
sn=pelz.sn; hd=np.concatenate(HEAD)[j]&(dd<3); U_,Y_,Z_=sn.back(P); use=np.flatnonzero((hd&(U_<730))[F].all(1)); px,t,B=raster(L['U'].reshape(-1,3,2)[use]*S,S); _,u=np.unique(px,return_index=True); px,t,B=px[u],t[u],B[u]; tr=F[use[t]]
a_,b_,c_=[(B*w[tr]).sum(1) for w in(U_,Y_,Z_)]; w=sst(728,690,a_)*sst(235,262,c_); nz=sn.nosemask(a_,b_,c_); eye=np.exp(-((np.hypot((a_-700)/1.2,np.hypot((np.abs(b_)-60)*.6,c_-283)))/15)**4); b=lin(C[px,:3]/255.); g=b.mean(1,keepdims=True); d=(g+(b-g)*.82)*.78; b=lerp(b,d,(w*(1-eye))[:,None]); b=lerp(b,b*.45,nz[:,None]); C[px,:3]=np.clip(srgb(b)*255+.5,0,255); print('muzzle points',len(px))
for k in 'CNO': Image.fromarray(im[k]).save(f'{OUT}/T_Rauk_{k}.png',compress_level=1)
print('painted')
