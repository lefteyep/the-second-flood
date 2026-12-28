"""python3 kopfform.py Name game_module : hyena, not bear. Reshapes the finished figure (no new export): longer muzzle, narrow crown, eyes closer together, fuller jowls, jaw further open,
tall cupped ears high on the skull, narrower waist. Runs after gesicht.py, before zotteln.py (which grows the fur on the new shape). Writes Name_P0form.npy, Name_N0.npy; paints the ears."""
import os,sys,importlib,numpy as np,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates
from fellfarbe import raster,OUT,log,nrm
K,X0,ZB=.00304,755.,757.; A=lambda *a:np.array(a,float); st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); pt=lambda px,y,r:A(X0-px,y,ZB-r)
ART=dict(DunefangWarrior=dict(waist=.92,ear=1.02),TuskThrower=dict(waist=.82,ear=1.12),SaltCaller=dict(waist=.88,ear=1.08))
def form(q,jaw,o):
    """q in metres -> new place; jaw: weight of the jaw joint"""
    x,y,z=(q/K).T.copy(); px=X0-x; r=ZB-z; h=(1-st(690,735,px))*(1-st(52,68,np.abs(y)))*(1-st(186,212,r))*st(560,578,px)
    a=np.radians(9.)*np.asarray(jaw)*(h>0); dx,dr=px-668,r-166; px,r=668+dx*np.cos(a)+dr*np.sin(a),166+dr*np.cos(a)-dx*np.sin(a)      # the lower jaw opens further
    top=st(138,102,r); aug=np.exp(-((px-640)/20)**2-((r-126)/20)**2); muz=1-st(618,642,px); jow=np.exp(-((px-684)/24)**2-((r-172)/20)**2)
    s=1-.20*top*(1-aug)-.17*aug*(1-.5*muz)-.10*muz+.20*jow; y1=y*(1+(s-1)*h); r=r-h*6*np.exp(-(y1/12)**2)*st(120,104,r)*st(634,650,px); px=px-h*.40*np.maximum(0,650-px); r=r+h*.05*np.maximum(0,640-px)      # muzzle longer, sinking a little
    w=np.exp(-((r-382)/46)**2)*(1-st(96,116,np.abs(y))); y1=y1*(1-(1-o['waist'])*w); px=765+(px-765)*(1-(1-o['waist'])*.55*w)
    return np.stack([X0-px,y1,ZB-r],1)*K
def normal(q,n,jaw,o):
    e=.0006; J=np.stack([(form(q+e*d,jaw,o)-form(q-e*d,jaw,o))/(2*e) for d in np.eye(3)],2); return nrm(np.linalg.solve(np.swapaxes(J,1,2)+1e-6*np.eye(3),n[...,None])[...,0])
def ohr(s,o):
    """old and new frame of one ear: centre, up, forward, side"""
    up=nrm(A(-.10,s*.20,1)); fw=nrm(A(.80,s*.60,.05)); fw=nrm(fw-up*(fw@up)); c=pt(690,s*47,117); u2=nrm(A(-.20,s*.90,1)); f2_=nrm(A(1,s*.22,.10)); f2_=nrm(f2_-u2*(f2_@u2)); g=o['ear']; c2=pt(690,s*18,116)+u2*25*g
    return (c,up,fw,np.cross(up,fw)),(c2,u2,f2_,np.cross(u2,f2_)),g
def lade(name,mod):
    g=importlib.import_module(mod); L,_=f2.read(f'{OUT}/{name}.fig',0); F=L['F'].reshape(-1,3); P=np.load(f'{OUT}/{name}_P0roh.npy')/100*[1,-1,1]; names=list(g.R.names); jaw=(np.where(L['W']>0,L['J'].astype(int)==names.index('jaw'),0)*L['W']).sum(1)/np.maximum(L['W'].sum(1),1e-6)
    H=[p.v for p in g.teile()[1] if p.name=='ohr']; dd,k=cKDTree(np.concatenate([v[::2] for v in H])).query(P,distance_upper_bound=.02,workers=-1); nah=dd<.0035; key=np.unique(np.round(P*1e4).astype(int),axis=0,return_inverse=True)[1].ravel()
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    G=key[F]; e=np.r_[G[:,:2],G[:,1:]]; n=key.max()+1; m,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False); c=l[key]; an=np.bincount(c,nah,m)/np.maximum(np.bincount(c,minlength=m),1); ist=(an>.6)[c]; print('ear points',int(ist.sum()),'pieces',int((an>.6).sum()),'near but fused',int((nah&~ist).sum()))
    return g,L,F,P,jaw,ist
def main(name,mod):
    o=ART[name]; g,L,F,P,jaw,ist=lade(name,mod); fr=f'{OUT}/{name}_N0roh.npy'; n0=f'{OUT}/{name}_N0.npy'
    if not os.path.exists(fr) or os.path.getmtime(fr)<os.path.getmtime(f'{OUT}/{name}_P0roh.npy'): np.save(fr,np.load(n0))
    N=np.load(fr)*[1,-1,1]; Q=form(P,jaw,o); ce=F.reshape(-1); nah=np.linalg.norm(Q[ce]-P[ce],axis=1)>1e-5; M=N.copy(); M[nah]=normal(P[ce][nah],N[nah],jaw[ce][nah],o)
    for s in(1,-1):
        a,b,gr=ohr(s,o); m=ist&(P[:,1]*s>0); l=(P[m]/K-a[0]); u,f,q=l@a[1],l@a[2],l@a[3]; u=u*gr; q=q*gr*(1.0-.10*st(5,-25,u)); f=f*1.35*gr; Q[m]=(b[0]+u[:,None]*b[1]+f[:,None]*b[2]+q[:,None]*b[3])*K; c=m[ce]; M[c]=nrm(((N[c]@a[1])[:,None]*b[1]+(N[c]@a[2])[:,None]*b[2]/1.35+(N[c]@a[3])[:,None]*b[3]))
    np.save(f'{OUT}/{name}_P0form.npy',Q*[1,-1,1]*100); np.save(n0,M*[1,-1,1]); E=np.load(f'/root/dune/cache/augen_{name}.npy'); E2=E.copy(); E2[:,:3]=form(E[:,:3],np.zeros(len(E)),o); np.save(f'/root/dune/cache/augenform_{name}.npy',E2); log('shape: moved up to',round(float(np.linalg.norm(Q-P,axis=1).max()),3))
    # ears: nearly black hollow, brown fur towards a pale worn rim
    im=np.array(Image.open(f'{OUT}/T_{name}_C.png').convert('RGBA')); S=im.shape[0]; use=np.flatnonzero(ist[F].all(1)); px,t,B=raster(L['U'].reshape(-1,3,2)[use]*S,S); q=np.einsum('nk,nkj->nj',B,P[F[use[t]]]); nn=np.einsum('nk,nkj->nj',B,N.reshape(-1,3,3)[use[t]]); v=np.random.default_rng(3).random((64,)*3); v=(v-.5)/v.std(); s=np.sign(q[:,1]); out=np.zeros((len(q),3))
    for z in(1,-1):
        a=ohr(z,o)[0]; m=s==z; l=q[m]/K-a[0]; u,f,w=l@a[1],l@a[2],l@a[3]; rad=np.hypot(w/22,u/30); an=np.arctan2(w,u); vo=(nn[m]@a[2])>0; fein=map_coordinates(v,np.stack([an*26,rad*3.2,0*an]),order=1,mode='grid-wrap')+.6*map_coordinates(v,np.stack([an*60,rad*5,0*an+9]),order=1,mode='grid-wrap'); x=np.clip(rad+.028*fein,0,1.1)
        innen=np.stack([np.interp(x,[0,.40,.72,.90,1.],k) for k in((.022,.033,.12,.25,.40),(.015,.023,.080,.165,.27),(.012,.018,.056,.108,.17))],1); aussen=np.stack([np.interp(x,[0,.6,1.],k) for k in((.15,.11,.20),(.10,.073,.140),(.070,.050,.098))],1); out[m]=np.where(vo[:,None],innen,aussen)*(1+.09*fein)[:,None]
    if name=='SaltCaller': out*=[.80,.82,.86]
    if name=='DunefangWarrior':      # the forelock: dark and dull, so that face and ears lead
        d=np.load('/root/dune/cache/fell_hy.npz'); _,j=cKDTree(d['v'][::2]).query(P,workers=-1); T=np.median(d['n'][::2][j][F],axis=1).astype(int); vorn=X0-P[F].mean(1)[:,0]/K; u2=np.flatnonzero((T==4)&(vorn<735)); p2,t2,_=raster(L['U'].reshape(-1,3,2)[u2]*S,S); C=im.reshape(-1,4); c=(C[p2,:3]/255.)**2.2; w=(1-st(700,735,vorn[u2[t2]]))[:,None]; gr=c.mean(1,keepdims=True); c=c*(1-w)+w*(gr*.55*np.array([1.22,.97,.78])*.9+.1*c); C[p2,:3]=np.clip(c**(1/2.2)*255,0,255); log('forelock darkened',len(p2))
    if name=='SaltCaller':      # stray cloth colour on a few crystals
        v=np.concatenate([p.v[::3] for p in g.teile()[1] if p.name=='salz']); dd,_=cKDTree(v).query(P[F].mean(1),workers=-1); u2=np.flatnonzero(dd<.006); p2,_,_=raster(L['U'].reshape(-1,3,2)[u2]*S,S); C=im.reshape(-1,4); c=C[p2].astype(float); gut=(c[:,3]<60)&(c[:,:3].min(1)>90); w=p2[(c[:,3]>=60)&(c[:,2]<.75*c[:,0]) | (c[:,3]>=110)]; C[w,:3]=np.median(c[gut,:3],0); C[w,3]=0; log('crystals cleaned',len(w),'of',len(p2))
    im.reshape(-1,4)[px,:3]=np.clip(np.clip(out,.004,1)**(1/2.2)*255,0,255); Image.fromarray(im).save(f'{OUT}/T_{name}_C.png',compress_level=1)
if __name__=='__main__': main(*sys.argv[1:3])
