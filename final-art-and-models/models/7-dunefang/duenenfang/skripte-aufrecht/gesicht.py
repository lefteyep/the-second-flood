"""python3 gesicht.py Name data.npz game_module : the face, painted into the finished textures after alter.py:
snarl folds across the muzzle, dark rims round bright amber eyes, wet gums, ivory teeth, shiny nose."""
import sys,importlib,numpy as np,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates
from fellfarbe import raster,OUT,log,nrm
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def augenbild(name,px,im,S):
    """one painted eye in a free corner of the texture; zotteln.py lays it on two small domes in front of the lids"""
    from scipy.ndimage import uniform_filter
    k=max(64,S//34); voll=np.zeros(S*S,'f4'); voll[px]=1; voll=voll.reshape(S,S); voll[:4]=voll[-4:]=1; voll[:,:4]=voll[:,-4:]=1; m=uniform_filter(voll,k+17); m[:k]=m[-k:]=1; m[:,:k]=m[:,-k:]=1; i=int(np.argmin(m)); cy,cx=divmod(i,S)
    while m[cy,cx]>1e-4 and k>40:
        k=int(k*.85); m=uniform_filter(voll,k+9); m[:k]=m[-k:]=1; m[:,:k]=m[:,-k:]=1; i=int(np.argmin(m)); cy,cx=divmod(i,S)
    if m[cy,cx]>1e-4: raise SystemExit('no free corner for the eye '+str(m[cy,cx]))
    a=np.arange(k)-(k-1)/2; X,Y=np.meshgrid(a/(k/2),-a/(k/2)); r=np.hypot(X,Y); w=np.arctan2(Y,X); rg=np.random.default_rng(4); st_=sum(rg.uniform(.3,1)*np.sin(w*f_+rg.uniform(0,6)) for f_ in(9,17,23,31))/2.2; ir=np.array([1.,.56,.06])*(.62+.42*np.clip((r-.2)/.35,0,1)+.13*st_)[...,None]; ir=ir+np.array([.0,.22,.05])*np.exp(-((r-.34)/.10)**2)[...,None]
    c=np.where((r<.24)[...,None],.012,ir); c=c*(1-.92*np.clip((r-.60)/.12,0,1))[...,None]
    lid=np.minimum((.33-.50*X)-Y,Y+.56-.10*X)/.10       # x=+1 is the outer corner: the upper lid drops towards the nose, an angry look
    c=np.where((lid<0)[...,None],np.array([.035,.022,.018]),c*np.clip(.25+lid[...,None],.25,1)); ys,xs=slice(cy-k//2,cy-k//2+k),slice(cx-k//2,cx-k//2+k)
    q=im['C'].copy(); q[ys,xs,:3]=np.clip(c**(1/2.2) if False else c,0,1)*255
    if q.shape[2]>3: q[ys,xs,3]=int(np.median(q.reshape(-1,q.shape[2])[px,3]))
    im['C'][...]=q; o_=im['O']; gl=(r<.66)&(r>.24)&(lid>0); o_[ys,xs,0]=255; o_[ys,xs,1]=36; o_[ys,xs,2]=0
    if o_.shape[2]>3: o_[ys,xs,3]=np.where(gl,120,0)
    im['N'][ys,xs,:3]=[128,128,255]; np.save(f'/root/dune/cache/augenbild_{name}.npy',[cx/S,cy/S,k/S*.94]); log('eye painted at',cx,cy,'size',k)
def mahnebild(name,U,im,S):
    """painted strands for the warrior's mane in a free corner: nearly black brown at the root, umber along the lock, a little ochre at the tip (row 0 = root)"""
    from scipy.ndimage import uniform_filter,gaussian_filter1d
    voll=np.zeros(S*S,'f4'); voll[raster(U.reshape(-1,3,2)*S,S)[0]]=1; voll=voll.reshape(S,S); cx,cy,kk=np.load(f'/root/dune/cache/augenbild_{name}.npy'); a=int(kk*S/2)+8; voll[int(cy*S)-a:int(cy*S)+a,int(cx*S)-a:int(cx*S)+a]=1; k=240
    while 1:
        m=uniform_filter(voll,k+13); m[:k]=m[-k:]=1; m[:,:k]=m[:,-k:]=1; i=int(np.argmin(m)); cy,cx=divmod(i,S)
        if m[cy,cx]<1e-4: break
        k=int(k*.9)
        if k<50: raise SystemExit('no free corner for the mane')
    rg=np.random.default_rng(12); t=np.linspace(0,1,k)[:,None]; w=sum(gaussian_filter1d(rg.normal(size=k),s,mode='wrap')*np.sqrt(s) for s in(.8,2.,5.)); w=w/w.std(); t2=np.clip(t+.09*w[None],0,1); farb=np.array([[.050,.034,.026],[.095,.061,.041],[.165,.105,.064],[.25,.175,.105],[.38,.275,.165]])
    c=np.stack([np.interp(t2,[0,.22,.48,.74,.92],farb[:,j]) for j in range(3)],2)*(1+.20*w[None]+.08*rg.normal(size=(k,k)))[...,None]; ys,xs=slice(cy-k//2,cy-k//2+k),slice(cx-k//2,cx-k//2+k); im['C'][ys,xs,:3]=np.clip(c**(1/1.12),0,1)*255; im['C'][ys,xs,3]=int(np.median(im['C'][int(np.load(f'/root/dune/cache/augenbild_{name}.npy')[1]*S),int(np.load(f'/root/dune/cache/augenbild_{name}.npy')[0]*S),3]))
    im['O'][ys,xs,0]=np.clip(120+135*t,0,255); im['O'][ys,xs,1]=175; im['O'][ys,xs,2]=0; im['O'][ys,xs,3]=0; im['N'][ys,xs,:3]=[128,128,255]; np.save(f'/root/dune/cache/mahnebild_{name}.npy',[cx/S,cy/S,k/S*.90]); log('mane painted at',cx,cy,'size',k)
def kristall(q):
    """which salt crystal a point belongs to: number, height along it 0..1, distance from its axis in radii, angle round it"""
    import pickle,os
    os.environ['FIG']='salz'; import salz
    R,Dn,Ln,Ra=pickle.load(open('/root/dune/cache/salz_salt.pkl','rb'))[0].kr; K=salz.K; R,Ln,Ra=R*K,Ln*K,Ra*K; s=np.linspace(0,1,14); ax=(R[:,None]+Dn[:,None]*(Ln[:,None]*s)[...,None]).reshape(-1,3); k0=cKDTree(ax/1.).query(q,8,workers=-1)[1]//14
    r=q[:,None]-R[k0]; h=(r*Dn[k0]).sum(2); v=r-Dn[k0]*h[...,None]; t=h/Ln[k0]; W=np.interp(t,[0,.1,.62,1],[.8,1,.93,.1]); rad=np.linalg.norm(v,axis=2)/(Ra[k0]*W); b=np.argmin(np.abs(rad-.95)+np.maximum(0,t-1.1)*9+np.maximum(0,-.1-t)*9,1); i=np.arange(len(q)); k=k0[i,b]; X=nrm(np.cross(Dn[k],np.array([.2,.9,.1]))); Y=np.cross(Dn[k],X); v=v[i,b]
    return k,t[i,b],rad[i,b],np.arctan2((v*Y).sum(1),(v*X).sum(1)),Dn[k],Ln[k]
def salzbild(g,L,P,F,im,S):
    """salt crystals that read from the game camera: dark rose at the root, pale at the tip, every second facet darker, glassy"""
    v=[p.v for p in g.teile()[1] if p.name=='salz'][0]; dd,_=cKDTree(v[::5]).query(P[F].mean(1),workers=-1); use=np.flatnonzero(dd<.008); px,t_,B=raster(L['U'].reshape(-1,3,2)[use]*S,S); q=np.einsum('nk,nkj->nj',B,P[F[use[t_]]]); k,t,r,w,_,_=kristall(q); on=(r<1.6)&(t>-.25)&(t<1.25); C=im['C'].reshape(-1,4); O=im['O'].reshape(-1,4); alt=C[px,:3]/255.; lum=alt.mean(1); on&=(alt.max(1)-alt.min(1)<.42)&(C[px,3]<140); px,k,t,w,lum=[a[on] for a in(px,k,t,w,lum)]
    z=np.random.default_rng(4).random((400,2)); fac=((w*3/np.pi+z[k,0]*2)%2<1); c=np.stack([np.interp(t,[0,.25,.6,1.],[a,b_,c_,d_]) for a,b_,c_,d_ in((.20,.50,.74,.95),(.10,.29,.55,.88),(.075,.235,.475,.82))],1)*np.where(fac,1.06,.70)[:,None]*(.80+.32*z[k,1])[:,None]*np.clip(lum/np.median(lum),.7,1.25)[:,None]
    C[px,:3]=np.clip(c,0,.97)*255; O[px,1]=np.where(fac,46,66); log('salt pixels',len(px))
def schneide(g,L,P,F,im,S):
    """the cutting edge of the old sabre: ground bright again and again, nicked, rust above it"""
    K=[p.v for p in g.teile()[1] if p.name=='klinge'][0]; c0=K.mean(0); w,E=np.linalg.eigh(np.cov((K-c0).T)); a,b=E[:,2],E[:,1]; s=(K-c0)@a; r=(K-c0)@b; bins=np.linspace(s.min(),s.max(),41); i=np.digitize(s,bins).clip(1,40)-1; lo=np.array([r[i==k].min() if (i==k).any() else np.nan for k in range(40)]); hi=np.array([r[i==k].max() if (i==k).any() else np.nan for k in range(40)]); mid=(lo+hi)/2; ok=np.isfinite(mid); ce=(bins[1:]+bins[:-1])/2; bow=np.polyfit(ce[ok],mid[ok],2)[0]; sgn=-np.sign(bow); kante=hi if sgn>0 else lo      # the outer curve cuts
    dd,_=cKDTree(K).query(P[F].mean(1)); use=np.flatnonzero(dd<.006); px,t,B=raster(L['U'].reshape(-1,3,2)[use]*S,S); q=np.einsum('nk,nkj->nj',B,P[F[use[t]]]); s=(q-c0)@a; r=(q-c0)@b; e=np.interp(s,ce[ok],kante[ok]); d_=np.abs(e-r); v=np.random.default_rng(6).random((48,)*3); v=(v-.5)/v.std(); no=lambda z:map_coordinates(v,(q/z).T,order=1,mode='grid-wrap'); m=np.clip(1-(d_-.010-.004*no(.03))/.006,0,1)*np.clip(1-.35*(no(.012)>1.),0,1); C=im['C'].reshape(-1,4); O=im['O'].reshape(-1,4); hell=np.array([172,164,152])*(1+.10*no(.006))[:,None]; C[px,:3]=np.clip(C[px,:3]*(1.25*(1-m))[:,None]+hell*m[:,None],0,255); O[px,1]=np.clip(O[px,1]*(1-m)+92*m,0,255); log('edge of the sabre',int((m>.5).sum()),'outer side',sgn)
def main(name,data,mod):
    g=importlib.import_module(mod); Hd={n:np.array(g.R.head[n],float) for n in g.R.names}; L,_=f2.read(f'{OUT}/{name}.fig',0); d=np.load(data); P=np.load(f'{OUT}/{name}_P0.npy')/100*[1,-1,1]; F=L['F'].reshape(-1,3); _,j=cKDTree(d['v'][::2]).query(P,workers=-1); T=np.median(d['n'][::2][j][F],axis=1)
    im={k:np.array(Image.open(f'{OUT}/T_{name}_{k}.png').convert('RGBA')) for k in 'CON'}; S=im['C'].shape[0]; hx=Hd['head']; m=P[F].mean(1); near=(np.linalg.norm((m-hx)*[.7,1,1],axis=1)<.36)&(m[:,0]>hx[0]-.10); use=np.flatnonzero(near); px,t,B=raster(L['U'].reshape(-1,3,2)[use]*S,S); _,u=np.unique(px[::-1],return_index=True); u=len(px)-1-u; px,t,B=px[u],t[u],B[u]; tr=use[t]; q=np.einsum('nk,nkj->nj',B,P[F[tr]]); kind=T[tr]
    C=im['C'].reshape(-1,4); O=im['O'].reshape(-1,4); c=C[px,:3]/255.; al=C[px,3]/255.; lum=c.mean(1); bunt=c.max(1)-c.min(1); x,y,z=q.T; fig=kind==2
    cf=f'/root/dune/cache/augen_{name}.npy'
    import os
    if not os.path.exists(cf): Q=[p.v for p in g.teile()[1] if p.name=='auge']; np.save(cf,np.array([[*((v.max(0)+v.min(0))/2),np.ptp(v,0).max()/2] for v in Q]))
    AU=np.load(cf); AU=AU[np.argsort(-AU[:,1])][:2] if len(AU)==2 else AU; E=AU[:,:3]; iris=np.zeros(len(q),bool); pup=iris.copy()
    for k_ in AU:
        r_=q-k_[:3]; l_=np.linalg.norm(r_,axis=1); on=np.abs(l_/k_[3]-1)<.055; bt=on&(bunt>.22)&(c[:,2]<.4*c[:,0]); dr=nrm(r_[bt].mean(0)) if bt.sum()>20 else nrm(np.array([.86,.5*np.sign(k_[1]),0])); co=(r_@dr)/np.maximum(l_,1e-9); iris|=on&(co>.35); pup|=on&(co>.965)
    e=E.mean(0); ew=np.abs(E[:,1]).mean(); nx=x[fig].max() if name!='SkullHyena' else x.max(); nz=np.median(z[fig&(x>nx-.02)]) if name!='SkullHyena' else e[2]-.08; log('eyes',np.round(E,3).tolist(),'nose',round(nx,3),round(nz,3),'iris points',int(iris.sum()))
    ln=nx-e[0]; uu=(x-e[0])/ln; vv=(z-(e[2]+(nz-e[2])*uu))/ln; v=np.random.default_rng(3).random((64,)*3); v=(v-.5)/v.std(); no=lambda s:map_coordinates(v,(q/s).T,order=1,mode='grid-wrap'); out=c.copy(); H=np.zeros(len(px))
    if name!='SkullHyena':
        ph=uu*4.6+1.5*np.abs(y)/ln-1.1*vv+.10*no(.03); tri=np.abs(ph-np.round(ph)); cr=np.exp(-(tri/.13)**2); mk=st(.02,.18,uu)*st(.84,.62,uu)*st(-.42,-.22,vv)*st(.004,.018,np.abs(y))*fig; mk=mk*(.6 if name=='SaltCaller' else 1.); f=(1+.30*mk*(1-cr)-.62*mk*cr); H=-cr*mk
        mi=np.exp(-(np.abs(y)/.0045)**2)*st(-.25,-.02,uu)*st(.55,.25,uu)*fig; f=f*(1-.45*mi); H-=mi*.8
        hell=dict(DunefangWarrior=1.30,TuskThrower=1.22,SaltCaller=1.18,BladeWolf=1.12)[name]; gb=st(-.02,.30,uu)*fig; seite=st(.10,.5,np.abs(y)/ew)*st(.9,.6,uu); out=out*f[:,None]*(1+(hell-1)*gb+.22*gb*seite)[:,None]
        de=np.min([np.linalg.norm((q-k)*[.75,1,1.25],axis=1) for k in E],0); ring=np.exp(-(np.maximum(de-.017,0)/.010)**2)*fig; out=out*(1-.68*ring)[:,None]
        # hyena mask: nearly black muzzle running up between and round the eyes, dark line over the brow; the salt caller keeps his pale paint and gets only a dark nose, lips and eye rims
        nn_=no(.012); de2=np.min([np.linalg.norm((q-k)*[.7,1,1.1],axis=1) for k in E],0); br=np.abs(y)/ew
        if name=='SaltCaller': mk2=np.clip(1.0*st(.80,.98,uu+.05*nn_)+.85*st(.036,.016,de2+.003*nn_)+.75*st(-.62,-.86,vv+.05*nn_)*st(-.2,.3,uu),0,1)*fig; ziel=np.array([.115,.098,.088])
        else: mk2=np.clip(st(-.06,.22,uu+.07*nn_)+.9*st(.050,.022,de2+.004*nn_)+.65*st(.30,.05,br+.05*nn_)*st(-1.7,-.5,uu)*(vv>-.1),0,1)*fig; ziel=np.array([.205,.172,.150])
        g_=out.mean(1,keepdims=True); kal=.45*fig[:,None]; out=out*(1-kal)+kal*g_*np.array([1.26,.97,.72]); out=out*(1-.92*mk2[:,None])+.92*mk2[:,None]*ziel*np.clip(g_/np.median(g_[fig]),.45,1.7)
        nas=fig&(uu>.93)&(lum<.22); O[px[nas],1]=52
    out[iris]=np.clip(np.array([1.,.60,.07])*(.80+.35*no(.004)[iris][:,None]*.5+.2),0,1); out[pup]=[.03,.015,.01]; O[px[iris],1]=28; O[px[iris],0]=255
    rot=(kind==0)&(al<.35)&(c[:,0]>2.0*c[:,1])&(c[:,0]>.12)&(np.abs(y)<.09)&(x>hx[0]+.02)&(z<e[2]-.02); rot&=~iris; out[rot]=np.clip(c[rot]*1.35+[.03,0,.005],0,1); O[px[rot],1]=38
    zahn=(kind==0)&(al<.35)&(lum>.34)&(bunt<.34)&(np.abs(y)<.085)&(x>e[0]-.02)&(z<e[2]-.03); zahn&=~iris; out[zahn]=np.clip(c[zahn]*np.array([1.25,1.22,1.12]),0,.97); O[px[zahn],1]=62; O[px[zahn],0]=np.maximum(O[px[zahn],0],150)
    C[px,:3]=np.clip(out*255+.5,0,255)
    h=np.zeros(S*S,'f4'); M=np.zeros(S*S,'f4'); h[px]=H; M[px]=1; h=h.reshape(S,S); M=M.reshape(S,S); gx=np.zeros_like(h); gy=gx.copy(); gx[:,2:-2]=(h[:,4:]-h[:,:-4])*M[:,4:]*M[:,:-4]; gy[2:-2]=(h[4:]-h[:-4])*M[4:]*M[:-4]; n=im['N'].reshape(-1,4)[px,:3]/255.*2-1; n[:,0]-=3.2*gx.ravel()[px]; n[:,1]-=3.2*gy.ravel()[px]; im['N'].reshape(-1,4)[px,:3]=np.clip((nrm(n)*.5+.5)*255+.5,0,255)
    augenbild(name,raster(L['U'].reshape(-1,3,2)*S,S)[0],im,S)
    if name=='DunefangWarrior': mahnebild(name,L['U'],im,S)
    if name=='SkullHyena': salzbild(g,L,np.load(f'{OUT}/{name}_P0roh.npy')/100*[1,-1,1],F,im,S)
    if name=='BladeWolf': schneide(g,L,P,F,im,S)
    [Image.fromarray(im[k]).save(f'{OUT}/T_{name}_{k}.png',compress_level=1) for k in 'CON']; log('face: gums',int(rot.sum()),'teeth',int(zahn.sum()))
if __name__=='__main__': main(*sys.argv[1:4])
