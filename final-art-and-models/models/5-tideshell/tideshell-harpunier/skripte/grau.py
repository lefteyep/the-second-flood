"""python grau.py QUELLE AUS : points of the critique of 24 December, straight on the finished textures and mesh of the harpoon shooter, no new export (about 1 minute).
QUELLE = folder with TI_Harpooner.fig, TI_Harpooner_glatt.fig, blatt.npz and the 4096 textures (state before), AUS = folder for the new ones.
Shell: calm grey instead of yellow-brown, highlights held down, dark gaps between plates, many small barnacles (colour and normal map). Nose guard and harpoon tips: worn bright steel, tips broader."""
import sys,struct,time,numpy as np,numba as nb,fig2glb as f2,os
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from sd import fbm,K
Image.MAX_IMAGE_PIXELS=None; NAME='TI_Harpooner'; SRC,OUT=sys.argv[1:3]; t0=time.time(); os.makedirs(OUT,exist_ok=True)
C,N,O=[np.asarray(Image.open(f'{SRC}/T_{NAME}_{k}.png').convert('RGBA')).copy() for k in 'CNO']; S=C.shape[0]
@nb.njit
def place(U,X,S):      # the same as in feinschliff.py, so that the texels come in the order of blatt.npz
    A=np.zeros((S,S,3),np.float32); H=np.full((S,S),-1,np.int32)
    for t in range(len(U)):
        x=U[t,:,0]*S-.5; y=U[t,:,1]*S-.5; d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(d)<1e-9: continue
        for j in range(max(0,int(np.floor(y.min()))),min(S-1,int(np.ceil(y.max())))+1):
            for i in range(max(0,int(np.floor(x.min()))),min(S-1,int(np.ceil(x.max())))+1):
                b=((i-x[0])*(y[2]-y[0])-(x[2]-x[0])*(j-y[0]))/d; c=((x[1]-x[0])*(j-y[0])-(i-x[0])*(y[1]-y[0]))/d; a=1-b-c
                if a>-.02 and b>-.02 and c>-.02: A[j,i]=a*X[t,0]+b*X[t,1]+c*X[t,2]; H[j,i]=t
    return A,H
def lay(f):
    L,_=f2.read(f,0); P=(L['P']*[1,-1,1]/100).astype(np.float64); return L,*place(L['U'].reshape(-1,3,2).astype(np.float64),P[L['F'].reshape(-1,3)],S)
_,_,Hg=lay(f'{SRC}/{NAME}_glatt.fig'); L,A,H=lay(f'{SRC}/{NAME}.fig'); z=np.load(f'{SRC}/blatt.npz'); Ig=np.flatnonzero(Hg.ravel()>=0); assert len(Ig)==len(z['pid']),(len(Ig),len(z['pid']))
nm=z['names']; pg=np.full(S*S,-1,np.int32); pg[Ig]=z['pid']; I=np.flatnonzero((H.ravel()>=0)&(pg>=0)); pid=pg[I]; part=nm[pid]; V=A.reshape(-1,3)[I].astype(np.float64); print('texels',len(I),sorted(set(nm)),round(time.time()-t0))
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055); G=lambda *c:lin(np.array(c)/255.); lu=lambda a:a@np.array([.3,.55,.15]); mix=lambda a,b,w:a+(b-a)*np.clip(w,0,1)[:,None]
col=lin(C.reshape(-1,4)[I,:3]/255.); team=C.reshape(-1,4)[I,3]/255.; orm=O.reshape(-1,4)[I,:3]/255.; hh=np.zeros(len(I),np.float32)
sh=np.isin(part,['helm','pad','lame','chest','tasset','greave','vambrace','backplate','chestrim','barn','boss'])&(team<.3); s=np.flatnonzero(sh); X=V[s]; q=X/K
# gaps: close to the edge of another plate, and deep in the baked shade
gap=np.zeros(len(s)); pp=pid[s]; big=~np.isin(part[s],['barn','boss']); sub=np.flatnonzero(big)[::7]
T=cKDTree(X[sub]); d,j=T.query(X,24,distance_upper_bound=.016,workers=-1); ot=np.r_[pp[sub],-9][j]; d=np.where((ot!=pp[:,None])&(ot>=0),d,1.).min(1); gap=np.clip(1-d/.013,0,1)*big; del T
ao=orm[s,0]; c=col[s]; l=np.maximum(lu(c),1e-4); m=np.median(l[ao>.6]); r=l/m; r=np.where(r>1,r**.62,r**1.12); L_=m*float(os.environ.get('HELL','.72'))*r
gr=mix(np.tile(G(194,181,166),(len(s),1)),G(176,172,167)[None],.5+1.5*fbm(q,.02,2,41)); gr=mix(gr,G(188,172,148)[None],.45*np.clip(.3+3*fbm(q,.05,2,43),0,1)); gr=gr/lu(gr)[:,None]; c=mix(gr*L_[:,None],c*(L_/l)[:,None],np.full(len(s),.34))
c*=(1-.72*gap**.8)[:,None]*(np.clip((ao+.12)/.85,.12,1)**1.1)[:,None]
# small barnacles in patches
rg=np.random.default_rng(5); k=np.flatnonzero(big&(ao>.55)&(gap<.05)); k=k[rg.integers(0,len(k),9000)]; f=fbm(q[k],.018,2,47); k=k[f>rg.uniform(-.12,.30,len(k))]; keep=[]; T=cKDTree(X[k]); no=np.zeros(len(k),bool)
for a in range(len(k)):
    if no[a]: continue
    keep.append(a); no[T.query_ball_point(X[k[a]],.0125)]=True
k=k[keep]; R=rg.uniform(.0042,.0078,len(k)); T=cKDTree(X[k]); d,j=T.query(X,1,distance_upper_bound=.012,workers=-1); ok=np.isfinite(d)&big; j=np.where(ok,j,0); x=np.where(ok,d/R[j],9.); print('small barnacles',len(k))
c=mix(c,c*.45,np.exp(-((x-1.12)/.16)**2)); ring=np.exp(-((x-.62)/.30)**2)*(x<1.1); c=mix(c,gr*(m*1.45),.9*ring); c=mix(c,c*.25,np.clip((.30-x)/.12,0,1)); hh[s]+=(.0022*np.where(x<1.1,np.exp(-((x-.55)/.30)**2),0)).astype(np.float32)
col[s]=c; orm[s,1]=np.clip(np.maximum(orm[s,1],.80),0,1); orm[s,0]=orm[s,0]*(1-.45*gap)
# steel: nose guard, visor, harpoon tips
def steel(m_,med,tint,ro,me,top):
    s=np.flatnonzero(m_); c=col[s]; l=np.maximum(lu(c),1e-5); m=np.median(l); r=np.clip(l/m,.12,3)**.75; w=fbm(V[s]/K,.05,3,51); t=tint/lu(tint); col[s]=np.minimum(t*(med*r*(1+.35*w))[:,None],top); col[s]=mix(col[s],G(104,74,52)*.55,.35*np.clip((w-.16)*5,0,1)); orm[s,1]=np.clip(ro-.12*(r-1),.34,.8); orm[s,2]=me; orm[s,0]=np.maximum(orm[s,0],.72); print(int(m_.sum()),'median',m.round(4),'->',np.median(lu(col[s])).round(4))
nose=(part=='visor')&(np.abs(V[:,1])<9.5*K*.84); steel(nose,.15,G(196,198,200),.54,.70,.40); steel((part=='visor')&~nose,.060,G(170,168,166),.58,.70,.3); steel(part=='blade',.13,G(196,199,202),.55,.68,.34)
# paint back, normal map with the barnacles
M=np.zeros(S*S,np.float32); M[I]=hh; M=M.reshape(S,S); ok=H>=0
def grad(ax): a0,a1=np.roll(A,1,ax),np.roll(A,-1,ax); d=np.linalg.norm(a1-a0,axis=-1); g=np.roll(M,-1,ax)-np.roll(M,1,ax); good=ok&np.roll(ok,1,ax)&np.roll(ok,-1,ax)&(d<.006)&(d>1e-6); return np.where(good,g/np.maximum(d,2e-4),0)
gx,gy=np.clip(grad(1),-.9,.9),np.clip(grad(0),-.9,.9); n=N[...,:3].astype(np.float32)/127.5-1; n[...,0]-=gx*n[...,2]; n[...,1]-=gy*n[...,2]; n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6); ch=(gx!=0)|(gy!=0); N[ch,:3]=np.rint((n[ch]+1)*127.5)
C.reshape(-1,4)[I,:3]=np.rint(np.clip(srgb(np.clip(col,0,1)),0,1)*255); O.reshape(-1,4)[I,:3]=np.rint(np.clip(orm,0,1)*255); e=distance_transform_edt(~ok,return_distances=False,return_indices=True)
for k_,a in(('C',C),('O',O),('N',N)): Image.fromarray(a[e[0],e[1]]).save(f'{OUT}/T_{NAME}_{k_}.png',compress_level=1)
# broader tips: every blade across its flat side, thickness and length stay
f=f'{SRC}/{NAME}.fig'; b=open(f,'rb').read(); Q=L['P'].astype(np.float64).copy(); F=L['F'].reshape(-1,3); cnt=np.zeros((len(F),2)); bl=np.full(S*S,-1); bl[I]=np.where(part=='blade',pid,-1); tr=H.ravel()[I]; np.add.at(cnt,(tr,(part=='blade').astype(int)),1); own=np.full(len(F),-1); ib=part=='blade'; own[tr[ib]]=pid[ib]; own[cnt[:,1]<=cnt[:,0]]=-1; BR=float(os.environ.get('BREIT','1.35'))
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
_,wd=np.unique(np.round(Q,3),axis=0,return_inverse=True); wd=wd.ravel(); g=wd[F]; e=np.r_[g[:,:2],g[:,1:]]; nc,cc=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(wd.max()+1,)*2),False); cf=cc[g[:,0]]; al=np.bincount(cf,minlength=nc); mb=np.bincount(cf,own>=0,nc)
for k in np.flatnonzero((mb>.7*al)&(al>60)):
    v=np.unique(F[cf==k]); p=Q[v]; o=p.mean(0); w,B=np.linalg.eigh(np.cov((p-o).T)); u=B[:,1]; Q[v]=p+np.outer((p-o)@u,u)*(BR-1); print('tip',al[k],'cm',np.sqrt(w[::-1]).round(1),end='; ')
print(); assert b[16:24]==struct.pack('<II',len(Q),len(F)); open(f'{OUT}/{NAME}.fig','wb').write(b[:24]+Q.astype('<f4').tobytes()+b[24+len(Q)*12:]); print('written',round(time.time()-t0))
