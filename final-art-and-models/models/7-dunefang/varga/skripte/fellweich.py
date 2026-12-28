"""Soft coat, after the bake and without a new one:  python fellweich.py IN OUT   (aus/voll -> aus/vollw)
1. painted coat: strands along the hair direction, never finer than two texels of the game picture, instead of single baked hairs (they were finer than a texel and showed as noise)
2. locks: slim flat ribbons in place of the wide leaf shapes; their normals come from a smoothed field of the body normals, so the fur shades as one volume. Same room in the picture."""
import sys,os,time,numpy as np,numba as nb
import varga as VG,vpelz as VP,rigv as RV; from varga import *; from bau import raster,frame,key; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt
T0=time.time(); log=lambda *a:print('%5.0f s'%(time.time()-T0),*a,flush=True); a_,o_=sys.argv[1:3]
d=dict(np.load(a_+'.npz',allow_pickle=True)); C,O,NM=[np.load(f'{a_}_{e}.npy').astype('f4') for e in 'CON']; S=C.shape[0]; P,F,U,N,W=[d[k] for k in 'PFUNW']; info=d['info']; of=np.cumsum(np.r_[0,info]); nm=d['names']; part=d['part']
f0=F[:of[1]]; Um=U*S; idx=np.full((S,S),-1,'i4'); bar=np.zeros((S,S,2),'f4'); raster(Um[:f0.max()+1].astype(float),f0.astype(int),S,idx,bar)
B=[p for g in('body','head') for p in VG.load([g])]; K_=lambda p:key(p)
# ---------------------------------------------------------------- hair direction and length on the sculpt
def field(p):
    q=p.v/K; n=p.normals(); m=p.bone[-1]
    if p.name=='body': return VP.ftorso(q,n),VP.ltorso(q,n)
    if p.name=='leg': return VP.fleg(m)(q,n),VP.lleg(m)(q,n)
    if p.name=='arm': return VP.farm(m)(q,n),VP.larm(m)(q,n)
    if p.name=='tail': return VP.ftail(q,n),VP.ltail(q,n)
    if p.name=='head': return VG.r2v(p.raw+nrm(VP.hflow(p.raw,n))*.5)-VG.r2v(p.raw),VP.hlen(p.raw,n)
    if p.name=='ear': b,t,f,_=EARS[m]; return 0*q+nrm(t-b),np.where(n@nrm(f)>.45,0,2.6)
    return 0*q+nrm(J['claw'+m]-J['fore'+m]),np.full(len(q),.9)
ys,xs=np.nonzero(idx>=0); T=idx[ys,xs]; pt=part[T]; gu,gv=frame(P[:f0.max()+1].astype(float),f0,U[:f0.max()+1].astype(float))
names=[str(x) for x in nm]; seen={}; ALL=[]
allp=[p for g in VG.GROUPS for p in VG.load([g]) if p.name not in('rope','knot')]; assert [p.name for p in allp]==names
dens={}
for i,p in enumerate(allp):
    if p.name not in('body','leg','arm','tail','head','ear','hand'): continue
    t=np.flatnonzero(part[:of[1]]==i); a=P[f0[t]].astype(float); u=Um[f0[t]].astype(float); A3=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1).sum(); e=u[:,1]-u[:,0]; g=u[:,2]-u[:,0]; dens[i]=np.sqrt(np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0]).sum()/A3)
POS=np.zeros((S,S,3),'f4'); LN=np.zeros((S,S),'f4'); PX=np.zeros((S,S),'f4'); DIR=np.zeros((S,S,3),'f4'); NOR=np.zeros((S,S,3),'f4')
for i in dens:
    p=allp[i]; m=np.flatnonzero(pt==i); t=T[m]; b=bar[ys[m],xs[m]].astype(float); b=np.c_[b,1-b.sum(1)]; I=lambda A:np.einsum('ij,ijk->ik',b,A[f0[t]].astype(float)); pos=I(P); nn=nrm(I(N)); fl,L=field(p); fl=nrm(fl); e,j=cKDTree(p.v).query(pos,3,workers=4); g=fl[j].mean(1); g=nrm(g-nn*(g*nn).sum(1,keepdims=True)); yy,xx=ys[m],xs[m]; POS[yy,xx]=pos; DIR[yy,xx]=g; NOR[yy,xx]=nn; LN[yy,xx]=np.maximum(L[j].mean(1),0); PX[yy,xx]=1/dens[i]
log('directions',{names[i]:round(v) for i,v in dens.items()})
@nb.njit(parallel=True,cache=True)
def ruhig(X,POS,PX,it):
    """soft mean over the surface; never across the border of a piece (neighbours must lie close together in space)"""
    H,W_,Q=X.shape
    for k in range(it):
        Y=X.copy()
        for y in nb.prange(1,H-1):
            for x in range(1,W_-1):
                r=PX[y,x]
                if r<=0: continue
                n=1.; s=Y[y,x].copy()
                for (dy,dx) in((0,1),(0,-1),(1,0),(-1,0)):
                    if PX[y+dy,x+dx]<=0: continue
                    e=0.
                    for c in range(3): e+=(POS[y,x,c]-POS[y+dy,x+dx,c])**2
                    if e<(4*r)**2: s+=Y[y+dy,x+dx]; n+=1
                X[y,x]=s/n
    return X
@nb.njit
def hs(i,j,k,s): 
    h=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/32767.5-1.
@nb.njit
def vn(x,y,z,s):
    i,j,k=int(np.floor(x)),int(np.floor(y)),int(np.floor(z)); u,v,w=x-i,y-j,z-k; u=u*u*(3-2*u); v=v*v*(3-2*v); w=w*w*(3-2*w); o=0.
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o+=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)*hs(i+a,j+b,k+c,s)
    return o
@nb.njit(parallel=True,cache=True)
def haar(P,T,w,L,s):
    """noise drawn out along the hair: w width, L length (m)"""
    o=np.zeros(len(P))
    for i in nb.prange(len(P)):
        n=9; a=0.
        for k in range(n): t=(k/(n-1)-.5)*L[i]; q=P[i]+T[i]*t; a+=(1-abs(k/(n-1)-.5)*1.5)*vn(q[0]/w[i],q[1]/w[i],q[2]/w[i],s)
        o[i]=a
    return o
fy,fx=np.nonzero(PX>0); fur=np.clip((LN[fy,fx]-.4)/1.4,0,1); pos=POS[fy,fx].astype(float); px=PX[fy,fx].astype(float); D_=DIR[fy,fx].astype(float); nn=NOR[fy,fx].astype(float); kopf=np.isin(part[idx[fy,fx]],[i for i in dens if names[i] in('head','ear')]).astype(float)
lum=np.array([.2126,.7152,.0722],'f4'); C3=np.log(np.maximum(C[...,:3],.003)); c1=ruhig(C3.copy(),POS,PX,14); c2=ruhig(c1.copy(),POS,PX,70); n1=ruhig(NM.copy(),POS,PX,24); log('calm')
arm=np.isin(part[idx[fy,fx]],[i for i in dens if names[i]=='arm']).astype(float); 
def raum(sel,vx,sg):
    """mean colour over the space around, so that no border between two pieces of the picture shows"""
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
    p=pos[sel]; lo=p.min(0)-4*sg; q=(p-lo)/vx; i=np.rint(q).astype(int); sh=i.max(0)+int(4*sg/vx)+2; fl=np.ravel_multi_index(i.T,sh); w=gf(np.bincount(fl,minlength=sh.prod()).reshape(sh).astype('f4'),sg/vx); X=C3[fy[sel],fx[sel]]; return np.stack([mc(gf(np.bincount(fl,X[:,k].astype(float),minlength=sh.prod()).reshape(sh).astype('f4'),sg/vx),q.T,order=1)/np.maximum(mc(w,q.T,order=1),1e-6) for k in range(3)],1)
ohr=np.isin(part[idx[fy,fx]],[i for i in dens if names[i]=='ear']); hd=(kopf>0)&~ohr; c2[fy[~ohr],fx[~ohr]]=raum(~ohr,.008,.020); c1[fy[hd],fx[hd]]=raum(hd,.004,.0055); log('colour field')
w1=np.maximum(px*(4.2-.5*kopf),.0036); w2=w1*3.1; ll=np.clip(LN[fy,fx]*K,.012,.12)*(1+1.6*arm); h=lambda q:.62*haar(q,D_,w1,np.maximum(w1*8,ll*.9),3)/1.6+.55*haar(q,D_,w2,np.maximum(w2*5,ll*1.5),5)/1.6
Sd=nrm(np.cross(nn,D_)); h0=h(pos); sd=h0.std(); h0/=sd; dh=(h(pos+Sd*w1[:,None]*.4)-h(pos-Sd*w1[:,None]*.4))/sd/.8; log('strands',round(float(sd),3))
STR=float(os.environ.get('STRAEHNE','.31')); REL=float(os.environ.get('RELIEF','.24')); f_=fur[:,None]
kk=np.maximum(.45*kopf,.18*arm); base=c1[fy,fx]*kk[:,None]+c2[fy,fx]*(1-kk)[:,None]; mu=np.zeros(len(fy)); pj=part[idx[fy,fx]]
for i in dens:
    if names[i]=='arm': m=np.flatnonzero(pj==i); cv=np.clip(allp[i].curv(9)*5,-1,1); mu[m]=cv[cKDTree(allp[i].v).query(pos[m],4,workers=4)[1]].mean(1)
for i in dens:
    if names[i]=='head':      # snarl: folds on muzzle and brow
        m=np.flatnonzero(pj==i); p_=allp[i]; j=cKDTree(p_.v).query(pos[m],4,workers=4)[1]; rw=p_.raw[j].mean(1); x_=680-rw[:,0]; r_=754-rw[:,2]; g=np.clip((596-x_)/14,0,1)*np.clip((x_-519)/8,0,1)*np.clip((248-r_)/8,0,1); cv=np.clip(p_.curv(4)*6,-1,1); mu[m]=cv[j].mean(1)*g*np.where(cv[j].mean(1)<0,.72,.55)
print('muscle',round(float(mu[arm>0].std()),3),flush=True)
base=base+(np.where(mu>0,.40,np.where(arm>0,.62,1.0))*mu)[:,None]; col=np.exp(base+(STR*(1-.12*arm)*np.clip(h0,-2.2,2.2))[:,None]*np.array([.94,1.,1.06])); C[fy,fx,:3]=C[fy,fx,:3]*(1-f_)+col*f_
t=idx[fy,fx]; gx,gy=gu[t],-gv[t]; gx=gx-nn*(gx*nn).sum(1,keepdims=True); gy=gy-nn*(gy*nn).sum(1,keepdims=True); l=np.maximum(np.linalg.norm(gx,axis=1),np.linalg.norm(gy,axis=1))[:,None]+1e-12; gx/=l; gy/=l
hn=nn-Sd*(np.clip(dh,-1.6,1.6)*REL*(1+.6*arm))[:,None]; a11=(gx*gx).sum(1); a12=(gx*gy).sum(1); a22=(gy*gy).sum(1); r1=(hn*gx).sum(1); r2=(hn*gy).sum(1); de=np.maximum(a11*a22-a12*a12,1e-4); sx=(r1*a22-r2*a12)/de; sy=(r2*a11-r1*a12)/de
m1=n1[fy,fx]; q=np.stack([m1[:,0]*.9+sx,m1[:,1]*.9+sy,m1[:,2]],1); q/=np.linalg.norm(q,axis=1,keepdims=True); q=NM[fy,fx]*(1-f_)+q*f_; NM[fy,fx]=q/np.linalg.norm(q,axis=1,keepdims=True); O[fy,fx,1]=O[fy,fx,1]*(1-fur)+.92*fur
mh=int(S*.865)+(5 if S>=4096 else 3); iy,ix=distance_transform_edt(idx[:mh,:mh]<0,return_distances=False,return_indices=True); g=PX[:mh,:mh][iy,ix]>0
for X in(C,O,NM): y=X[:mh,:mh]; y[g]=y[iy,ix][g]
log('coat painted')
# ---------------------------------------------------------------- locks
LK=float(os.environ.get('LOCKS','1')); by={}
for i,p in enumerate(allp): by.setdefault(key(p),i)
kd={}
def glatt(k,R,N_,r=.055):
    """normal of the coat around a root: mean of the body normals within about r metres, a little of the way from the middle of the part"""
    p=allp[by[k]]
    if k not in kd: s=max(1,len(p.v)//60000); kd[k]=(cKDTree(p.v[::s]),p.normals()[::s],p.v.mean(0))
    t,n_,_=kd[k]; e,j=t.query(R,96,distance_upper_bound=r*1.7,workers=4); g=np.where(np.isfinite(e),np.exp(-(np.minimum(e,1)/(r*.7))**2),0); return nrm((n_[np.minimum(j,len(n_)-1)]*g[...,None]).sum(1)+N_*.05)
def schmal(k,l,rows,rund=.16,wid=1.,seed=0):
    """lock with three points a row -> flat ribbon with two, last row one point.  Returns points, faces, normals, colours along it, roots"""
    n=int(l.lock.max()+1); R=len(l.v)//n//3; G=l.v.reshape(n,R,3,3); mid=G.mean(2); X=G[:,:,2]-G[:,:,0]; w=np.linalg.norm(X,axis=2,keepdims=True); X=X/np.maximum(w,1e-9); w=w*np.interp(np.linspace(0,1,R),[0,.3,.75,1],[.9,1,.8,0])[None,:,None]*wid; tn=nrm(np.gradient(mid,axis=1)); nr=nrm(l.nn.reshape(n,R,3,3)[:,:,1]); rg=np.random.default_rng(seed); a=rg.normal(0,.35,(n,1,1)); Y=np.cross(tn,X); X=X*np.cos(a)+Y*np.sin(a)
    V=np.stack([mid-X*w/2,mid+X*w/2],2); V[:,-1]=mid[:,-1:]; fn=glatt(k,mid.reshape(-1,3),nr.reshape(-1,3)).reshape(n,R,3); nn_=np.stack([nrm(fn-X*rund),nrm(fn+X*rund)],2); id_=np.arange(n*R*2).reshape(n,R,2); f=[]
    for r in range(R-1):
        a_,b_,c_,d_=id_[:,r,0],id_[:,r,1],id_[:,r+1,1],id_[:,r+1,0]; f.append(np.stack([a_,b_,c_],1))
        if r<R-2: f.append(np.stack([a_,c_,d_],1))
    f=np.concatenate(f); v=V.reshape(-1,3); q=nn_.reshape(-1,3); bad=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*q[f[:,0]]).sum(1)<0; f[bad]=f[bad][:,::-1]; return v,f,q,l.col.reshape(n,R,3,3)[:,:,1],l.root.reshape(n,R*3,3)[:,0],n,R
def neu():
    B=VP.parts(); G=VP.grow; n=lambda q:int(q*LK); L=[]; lang=lambda f,a,mi:(lambda P_,N_:np.where(f(P_,N_)>mi,f(P_,N_)*a,0)); kw=dict(var=(.84,1.18),root=.42,tip=1.12)
    L.append(('body',G(B['torso'],n(8600),VP.ftorso,lang(VP.ltorso,1.8,8.),.62,.16,'chest','fell',21,'torso',rows=5,clump=6,**kw)))
    for m in 'LR': L.append(('leg'+m,G(B['leg'+m],n(4300),VP.fleg(m),lang(VP.lleg(m),1.6,8.2),.75,.15,'shin'+m,'fell',22,'leg'+m,rows=4,clump=6,**kw))); L.append(('arm'+m,G(B['arm'+m],n(2600),VP.farm(m),lang(VP.larm(m),1.7,4.6),.66,.15,'fore'+m,'fell',23,'arm'+m,rows=4,clump=6,**kw)))
    
    for m in 'LR': L.append(('arm'+m,G(B['arm'+m],n(5200),VP.farm(m),lambda P_,N_:np.full(len(P_),2.7),.30,.10,'fore'+m,'fell',33,'arm'+m,rows=3,clump=5,**kw)))      # short crisp fur on the lean arms
    L.append(('tail',G(B['tail'],n(1500),VP.ftail,VP.ltail,1.1,.26,'tail1','fell',24,'torso',rows=5,spread=.12,**kw))); L.append(('head',VP.headfur(n(14500),.70,.17,'fell',25,rows=5,scale=1.7,minl=7.,clump=4)))
    for e in VP.earfur(n(500),.36,'fell',26): L.append((e.bone,e))
    return [(a,p) for a,p in L if len(p.v)]
_h=VP.hlen; VP.hlen=lambda P_,N_:_h(P_,N_)*(1-.42*sst(248,272,754-P_[:,2]))      # shorter below the jaw, seen when she howls
ck=None; VV=[];FF=[];NN=[];WW=[];CC=[];LI=[];n0=0
for s,(k,l) in enumerate(neu()):
    v,f,q,c,r0,n,R=schmal(k,l,0,seed=s); p=allp[by[k]]; rw=p.raw[cKDTree(p.v).query(r0)[1]] if k=='head' else None; w=RV.of(p,r0/K,rw)
    if False: c=c/np.maximum(c[:,1:3].mean(1,keepdims=True)@lum[:,None],1e-4)*(np.clip(c[:,1:3].mean(1,keepdims=True)@lum[:,None],.01,.42)*np.array([.36,.74,.98,1.1,1.16])[None,:,None])
    # colour: that of the coat around the root, darker at the root, a little lighter at the tip, small differences from lock to lock
    if ck is None: g=np.flatnonzero(fur>.6)[::4]; ck=(cKDTree(pos[g]),np.exp(c2[fy[g],fx[g]])*np.exp((.35-.25*arm[g])[:,None]*(c1[fy[g],fx[g]]-c2[fy[g],fx[g]])))
    j=ck[0].query(r0,6,workers=4)[1]; b=ck[1][j].mean(1); rg=np.random.default_rng(90+s); g=np.interp(np.linspace(0,1,R),[0,.3,.7,1],[.78,.92,1.02,1.06] if k[:3]=='arm' else [.46,.80,1.02,1.08]); c=b[:,None]*g[None,:,None]*(rg.uniform(.90,1.10,n) if k[:3]=='arm' else rg.uniform(.80,1.24,n))[:,None,None]*(.84 if k=='head' else 1.)
    VV.append(v);FF.append(f+n0);NN.append(q);WW.append(np.repeat(w,R*2,0)); t_=np.linspace(0,R-1,26); i0=np.minimum(t_.astype(int),R-2); g=(t_-i0)[None,:,None]; CC.append(c[:,i0]*(1-g)+c[:,i0+1]*g); LI.append(np.full(n,R)); n0+=len(v)
CC=np.concatenate(CC); LI=np.concatenate(LI); nl=len(CC); log('locks',nl,'triangles',sum(map(len,FF)))
# strips in the picture: shared by locks of nearly the same colour
f=S/4096; lw,lh=max(int(round(9*f)),4),max(int(round(26*f)),12); gx_,gy_=lw+2,lh+2; mainh=int(S*.865); pad=5 if S>=4096 else 3; cr_=(S-mainh-pad)//gx_; rr_=(mainh+pad)//gy_; cols=S//gx_; ymax=int(np.floor(Um[F[of[1]:of[2]]].reshape(-1,2)[:,1].max()))+2; y0=mainh+pad; slots=cr_*rr_+((ymax-y0)//gy_)*cols
grp=[np.arange(nl)]; feat=np.log(np.maximum(CC[:,[2,13,23]].reshape(nl,-1),1e-3))
while len(grp)*2<=slots:
    o=[]
    for g in grp:
        if len(g)<2: o.append(g); continue
        x=feat[g]; j=x.var(0).argmax(); s=g[np.argsort(x[:,j])]; o+= [s[:len(s)//2],s[len(s)//2:]]
    grp=o
slot=np.zeros(nl,int); rg=np.random.default_rng(4); xx=np.linspace(-1,1,lw)
px_=lambda c0:(np.where(c0<cr_*rr_,mainh+pad+(c0%cr_)*gx_,((c0-cr_*rr_)%cols)*gx_)+1,np.where(c0<cr_*rr_,(c0//cr_)*gy_,y0+((c0-cr_*rr_)//cols)*gy_)+1)
for c0,g in enumerate(grp):
    slot[g]=c0; X,Y=[int(q) for q in px_(np.array(c0))]; line=CC[g].mean(0); s1=np.convolve(rg.normal(size=lw+2),[.25,.5,.25],'valid')*1.5; sh=np.clip(1+.30*s1,.5,1.6)*(1-.14*np.abs(xx)); tile=line[:,None]*sh[None,:,None]; pd=lambda a:np.pad(a,((1,1),(1,1),(0,0)),'edge'); sl=np.s_[Y-1:Y+lh+1,X-1:X+lw+1]; C[sl][...,:3]=pd(tile); C[sl][...,3]=0; NM[sl]=[0,0,1]; O[sl]=[.96,.92,0]
u=[]
o=0
for v,c in zip(VV,[None]*len(VV)):
    R=LI[o]; n=len(v)//(2*R); X,Y=px_(slot[o:o+n]); q=np.zeros((n,R,2,2)); q[...,0]=X[:,None,None]+np.array([.5,lw-.5]); q[:,-1,:,0]=X[:,None]+lw/2; q[...,1]=Y[:,None,None]+(.5+np.linspace(0,lh-1,R))[None,:,None]; u.append(q.reshape(-1,2)); o+=n
v,ff,q,w,u=[np.concatenate(x) for x in(VV,FF,NN,WW,u)]
i0=f0.max()+1; i1=F[of[2]:].min(); sh=len(v)-(i1-i0); P=np.concatenate([P[:i0],v,P[i1:]]); N=np.concatenate([N[:i0],q,N[i1:]]); U=np.concatenate([U[:i0],u/S,U[i1:]]); W=np.concatenate([W[:i0],w.astype('f4'),W[i1:]]); F=np.concatenate([F[:of[1]],ff+i0,F[of[2]:]+sh]); part=np.concatenate([part[:of[1]],np.full(len(ff),-1),part[of[2]:]]); info=info.copy(); info[1]=len(ff)
np.savez(o_+'.npz',**{**d,**dict(P=P,F=F,U=U,N=N,W=W,part=part,info=info)}); [np.save(f'{o_}_{e}.npy',X.astype('f2')) for e,X in zip('CON',(C,O,NM))]; log('done',len(F),'triangles, strips',len(grp),'of',slots)
