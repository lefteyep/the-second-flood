"""Sculpt + fur -> light mesh, one texture set (own ray bake), weights.  python bau.py SIZE MAINTRIS OUT   writes OUT.npz (P F U N W ...) and OUT_{C,O,N}.npy
high parts and fine fur are looked up by rays from the light surface; ropes, knots and fur locks get small shared or own patches"""
import sys,os,time,pickle; import numpy as np,cv2,xatlas,fast_simplification as fs,numba as nb,trimesh
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
from varga import *
import varga as VG,vpelz as VP,rigv as RV
from scipy.spatial import cKDTree
T0=time.time(); log=lambda *a:print('%5.0f s'%(time.time()-T0),*a,flush=True)
KEEPT=dict(head=5.,ear=2.2,hand=2.4,claw=1.4,eye=3.,tooth=2.,tongue=1.5,blade=2.4,shaft=1.3,scarf=.75,cape=.95,rag=.75,plate=1.4,hook=2.,lump=1.2,strap=1.,bracer=.3,tusk=2.,body=.7,leg=1.1,arm=2.6,tail=.9,belt=.9,wrap=1.,knot=1.)      # triangles per area
DENS=dict(arm=2.5,leg=1.25,head=1.8,ear=1.3,hand=1.5,eye=3.4,tooth=1.5,blade=1.35,scarf=.85,cape=1.,rag=.8,bracer=.5,body=.95,tail=.8,shaft=.9,hook=.8,lump=.8,plate=1.1,tongue=1.,wrap=.8,strap=.8)        # texture per length
FURRY={'body','leg','arm','tail','head','ear','hand'}
def tri(f): return f if f.shape[1]==3 else np.r_[f[:,:3],f[f[:,2]!=f[:,3]][:,[0,2,3]]]
def weld(v,f):
    _,i,j=np.unique(np.round(v,6),axis=0,return_index=True,return_inverse=True); f=j.ravel()[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; return v[i],f,i
def area(v,f): return np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2
def vnorm(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); o=np.stack([np.bincount(f.ravel(),np.repeat(n[:,i],3),len(v)) for i in range(3)],1); return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
def hi():
    """high parts; ropes and knots apart"""
    P=[]
    for g in VG.GROUPS:
        for p in VG.load([g]):
            if p.name in('rope','knot'): continue
            p.g=g; P.append(p)
    return P
def key(p): return ('ear'+p.bone[-1]) if p.name=='ear' else p.name+p.bone[-1] if p.name in('leg','arm','hand') else p.name
def low(a):
    """light mesh of one part + its unfolding"""
    v,f,raw,want,dens,nm=a; v,f,ix=weld(v.astype('f8'),f); 
    if len(f)>want*1.1: v2,f2=fs.simplify(v.astype('f4'),f.astype('i4'),target_count=int(want),agg=3 if nm in('head','hand','ear') else 5)
    else: v2,f2=v,f
    v2=np.asarray(v2,float); f2=np.asarray(f2,int); f2=f2[area(v2,f2)>1e-9]; used=np.unique(f2); m=np.full(len(v2),-1); m[used]=np.arange(len(used)); v2=v2[used]; f2=m[f2]
    d,j=cKDTree(v).query(v2,k=3); w=1/(d+1e-6); r2=None if raw is None else (raw[ix][j]*w[...,None]).sum(1)/w.sum(1)[:,None]
    at=xatlas.Atlas(); at.add_mesh((v2*dens).astype('f4'),f2.astype('u4')); co=xatlas.ChartOptions(); co.max_iterations=2 if len(f2)<9000 else 1; co.max_cost=3.2; co.normal_deviation_weight=1.4; po=xatlas.PackOptions(); po.create_image=False; at.generate(co,po); vm,fi,uv=at[0]; return v2,f2,r2,vm.astype(int),fi.astype(int),uv.astype('f8')*np.array([at.width,at.height])/max(at.texels_per_unit,1e-9)
@nb.njit(cache=True)
def raster(U,F,S,idx,bar):
    for t in range(len(F)):
        a,b,c=U[F[t,0]],U[F[t,1]],U[F[t,2]]; x0=max(int(min(a[0],b[0],c[0])-1.5),0); x1=min(int(max(a[0],b[0],c[0])+1.5),S-1); y0=max(int(min(a[1],b[1],c[1])-1.5),0); y1=min(int(max(a[1],b[1],c[1])+1.5),S-1); d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-12: continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px=x+.5; py=y+.5; u=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/d; v=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/d; w=1-u-v; m=min(u,v,w)
                if m>-1e-6: idx[y,x]=t; bar[y,x,0]=u; bar[y,x,1]=v
                elif idx[y,x]==-1:
                    # just outside: keep the nearest for the border
                    ab=max(abs(a[0]-b[0]),abs(a[1]-b[1]),abs(c[0]-b[0]),abs(c[1]-b[1]),abs(a[0]-c[0]),abs(a[1]-c[1]))
                    if m*ab>-1.2: idx[y,x]=t; bar[y,x,0]=min(max(u,0),1); bar[y,x,1]=min(max(v,0),1-min(max(u,0),1))
def frame(P,F,U):
    """per triangle grad u, grad v (metres -> uv), the frame three.js uses for the normal map"""
    e1=P[F[:,1]]-P[F[:,0]]; e2=P[F[:,2]]-P[F[:,0]]; n=np.cross(e1,e2); a2=np.maximum((n*n).sum(1),1e-20)[:,None]; c1=np.cross(e2,n)/a2; c2=np.cross(n,e1)/a2; d1=U[F[:,1]]-U[F[:,0]]; d2=U[F[:,2]]-U[F[:,0]]; return c1*d1[:,:1]+c2*d2[:,:1],c1*d1[:,1:]+c2*d2[:,1:]
# ---------------------------------------------------------------- fur locks as geometry
def straehnen(k=1.):
    B=VP.parts(); G=VP.grow; n=lambda q:int(q*k); g=1/np.sqrt(k); P=[]; long=lambda f,a,mi:(lambda P_,N:np.where(f(P_,N)>mi,f(P_,N)*a,0))
    P.append(('body',G(B['torso'],n(5200),VP.ftorso,long(VP.ltorso,1.25,8.),1.55*g,.26,'chest','fell',21,'torso',rows=4,clump=5)))
    for m in 'LR': P.append(('leg'+m,G(B['leg'+m],n(3400),VP.fleg(m),long(VP.lleg(m),1.25,8.2),1.45*g,.24,'shin'+m,'fell',22,'leg'+m,rows=4,clump=5))); P.append(('arm'+m,G(B['arm'+m],n(2000),VP.farm(m),long(VP.larm(m),1.35,4.6),1.3*g,.24,'fore'+m,'fell',23,'arm'+m,rows=4,clump=5)))
    P.append(('tail',G(B['tail'],n(900),VP.ftail,VP.ltail,2.1*g,.30,'tail1','fell',24,'torso',rows=5,spread=.14))); P.append(('head',VP.headfur(n(5200),1.65*g,.30,'fell',25,rows=4,scale=1.12,minl=7.5,clump=5)))
    for e in VP.earfur(n(330),1.0*g,'fell',26): P.append((e.bone,e))
    return [(a,p) for a,p in P if len(p.v)]
def patches(L,rows):
    """lock points -> grid (locks, rows, 3)"""
    return L.v.reshape(-1,rows,3,3)
def rope_tex(S,k,rng,shade):
    """one rope strip: k px round, S px long; twisted three-strand cord: height, colour"""
    y,x=np.mgrid[0:S,0:k].astype('f4'); a=x/k*2*np.pi; ph=1.5*a+y/S*2*np.pi*7*1.0; h=np.abs(np.sin(ph)); s=(ph/np.pi)%1; fib=np.zeros((S,k),'f4')
    z=rng.normal(size=(S,k)).astype('f4'); z=np.roll(z,0); f1=cv2.GaussianBlur(np.tile(z,(1,3)),(0,0),1.,sigmaY=2.2)[:,k:2*k]; f1/=f1.std(); lo=cv2.GaussianBlur(np.tile(rng.normal(size=(S,k)).astype('f4'),(3,3)),(0,0),k*.35)[S:2*S,k:2*k]; lo/=lo.std(); fray=np.clip(f1-1.1,0,1)
    c=ROPE[None,None]*(shade*(.30+1.0*h**.7)*(1+.22*f1+.20*lo+.6*fray))[...,None]; c=c*lerp(np.ones(3),A(1.18,.93,.72),np.clip(lo*.5,0,1)[...,None]); return h+.10*f1,np.clip(c,.004,1)
def main(SIZE,MT,OUT,locks=1.,ringL=9.):
    P=hi(); ent=[]; tot=0
    for p in P: p.t3=tri(p.f); p.ar=area(p.v,p.t3).sum(); tot+=p.ar*KEEPT.get(p.name,1.)
    log('high',len(P),'parts',sum(len(p.t3) for p in P),'tris')
    jobs=[(p.v,p.t3,getattr(p,'raw',None),max(12,MT*p.ar*KEEPT.get(p.name,1.)/tot),DENS.get(p.name,1.),p.name) for p in P]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(low,jobs,chunksize=1))
    log('light',sum(len(r[1]) for r in R),'tris, charts unfolded')
    # pack: every part's islands as they are, all at one scale
    at=xatlas.Atlas(); OFF=[]
    for r in R: at.add_uv_mesh(r[5].astype('f4'),r[4].astype('u4'))
    # hidden pieces (inside of cloth, skin under the scarf) get less room in the picture
    from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
    av=np.concatenate([r[0] for r in R]); of_=np.cumsum([0]+[len(r[0]) for r in R]); af=np.concatenate([r[1]+o for r,o in zip(R,of_)]); an=vnorm(av,af); ri=RI(trimesh.Trimesh(av,af,process=False,validate=False)); rg=np.random.default_rng(1); op=np.zeros(len(av))
    for s in range(14): d=rg.normal(size=av.shape); d/=np.linalg.norm(d,axis=1,keepdims=True); d=an+d*.97; op+=ri.intersects_first(av+an*.008,d/np.linalg.norm(d,axis=1,keepdims=True))<0
    op/=14; cr=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]; UVS=[]
    for r,o in zip(R,of_): vm,fi,uv=r[3],r[4],r[5]; n=len(vm); _,l=CC(coo_matrix((np.ones(len(fi)*2),(np.r_[fi[:,0],fi[:,1]],np.r_[fi[:,1],fi[:,2]])),(n,n)),False); q=np.bincount(l,op[o+vm])/np.maximum(np.bincount(l),1); k=np.clip(.28+3.2*q,.34,1.)[l][:,None]; UVS.append(uv*k)
    S0=SIZE; pad=5 if SIZE>=4096 else 3; mainh=int(S0*.865); a=sum(np.abs(cr(u[r[4][:,1]]-u[r[4][:,0]],u[r[4][:,2]]-u[r[4][:,0]])).sum()/2 for r,u in zip(R,UVS)); tpu=np.sqrt(mainh*mainh*.66/a)
    for _ in range(9):
        at=xatlas.Atlas(); [at.add_uv_mesh((u*tpu).astype('f4'),r[4].astype('u4')) for r,u in zip(R,UVS)]; po=xatlas.PackOptions(); po.padding=pad; po.resolution=mainh; po.texels_per_unit=1.; po.bilinear=True; po.rotate_charts=True; po.bruteForce=False; at.generate(pack_options=po); h=max((at[i][2][:,1].max()*at.height for i in range(len(R)))); log('pack',at.width,at.height,'used',round(h),'atlases',at.atlas_count)
        if at.atlas_count==1 and at.width<=mainh+1 and h<=mainh: break
        tpu*=.955
    MP=[];MF=[];MU=[];MW=[];PT=[];NRM=[];n0=0; HI=[]
    for i,(p,r) in enumerate(zip(P,R)):
        vm,fi,uv=at[i]; o=r[3][vm.astype(int)]; v=r[0][o]; uvp=uv*[at.width,at.height]; N=vnorm(r[0],r[1])[o]; MP.append(v); MF.append(fi.astype(int)+n0); MU.append(uvp); NRM.append(N); MW.append(RV.of(p,v/K,None if r[2] is None else r[2][o])); PT.append(np.full(len(fi),i)); n0+=len(v)
    Pm,Fm,Um,Nm,Wm=[np.concatenate(q) for q in(MP,MF,MU,NRM,MW)]; PT=np.concatenate(PT); log('texel per metre',round(tpu*1.))
    idx=np.full((SIZE,SIZE),-1,'i4'); bar=np.zeros((SIZE,SIZE,2),'f4'); raster(Um,Fm,SIZE,idx,bar); ys,xs=np.nonzero(idx>=0); T=idx[ys,xs]; b=bar[ys,xs].astype('f8'); b=np.c_[b,1-b.sum(1)]; log('texels',len(T),'share',round(len(T)/mainh/mainh,2),'charts',sum(a.chart_count for a in [at]))
    C=np.zeros((SIZE,SIZE,4),'f4'); O=np.zeros((SIZE,SIZE,3),'f4'); NM=np.zeros((SIZE,SIZE,3),'f4'); NM[...,2]=1; O[...,0]=1; O[...,1]=.8
    # high side per key: sculpt + its fine fur
    D=pickle.load(open(f'{VG.CACHE}/fell_{VG.V}.pkl','rb')); fur={}
    ks=['body','legL','armL','legR','armR','tail','head']+['earL','earR']+['handR','handL']; fur=dict(zip(ks,D)); 
    gu,gv=frame(Pm,Fm,Um)
    def inter(a,t,b): return a[Fm[t,0]]*b[:,:1]+a[Fm[t,1]]*b[:,1:2]+a[Fm[t,2]]*b[:,2:]
    seen={}
    for i,p in enumerate(P):
        k=key(p); m=np.flatnonzero(PT[T]==i)
        if not len(m): continue
        hv,hf=[p.v],[p.t3]; hn=[p.normals()]; src=[p]; col=[np.broadcast_to(p.col,(len(p.v),3))]; ch=[np.stack([np.broadcast_to(np.asarray(x,float).reshape(-1) if np.ndim(x) else x,(len(p.v),)) for x in(p.rough,p.metal,0. if p.team is None else p.team)],1)]
        if k in fur and p.name in FURRY: q=fur[k]; hv.append(q.v); hf.append(tri(q.f)+len(p.v)); hn.append(q.nn); gm=np.median(q.col.mean(1)); col.append(np.clip(q.col*.74*np.clip(q.col.mean(1,keepdims=True)/gm,.2,2.6)**.55,.003,1)); ch.append(np.tile([.86,0.,0.],(len(q.v),1)))
        hv,hf,hn,col,ch=[np.concatenate(x) for x in(hv,hf,hn,col,ch)]; fu=k in fur and p.name in FURRY; do=(.040 if p.name in('head','tail') else .026 if p.name!='hand' else .010) if fu else (.004 if p.name in('rag','cape','strap','bracer') else .008); di=.03
        mesh=trimesh.Trimesh(hv,hf,process=False,validate=False); from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; ri=RI(mesh); 
        for q in range(0,len(m),2000000):
            mm=m[q:q+2000000]; t=T[mm]; bb=b[mm]; pos=inter(Pm,t,bb); nn=inter(Nm,t,bb); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); org=pos+nn*do; h=ri.intersects_first(org,-nn); ok=h>=0
            tt=hf[np.maximum(h,0)]; a0,a1,a2=hv[tt[:,0]],hv[tt[:,1]],hv[tt[:,2]]; e1=a1-a0; e2=a2-a0; pv=np.cross(-nn,e2); det=(e1*pv).sum(1); det=np.where(np.abs(det)<1e-14,1e-14,det); tv=org-a0; u=(tv*pv).sum(1)/det; qv=np.cross(tv,e1); vv=(-nn*qv).sum(1)/det; dist=(e2*qv).sum(1)/det; ok&=dist<do+di
            ba=np.clip(np.stack([1-u-vv,u,vv],1),0,1)
            if (~ok).any(): kd=cKDTree(p.v[::2]); j=kd.query(pos[~ok])[1]*2; tt[~ok]=j[:,None]; ba[~ok]=[1,0,0]
            ba/=ba.sum(1,keepdims=True); g=lambda a:np.einsum('ij,ijk->ik',ba,a[tt]); c=g(col); s=g(ch); hnn=g(hn); hnn/=np.maximum(np.linalg.norm(hnn,axis=1,keepdims=True),1e-9); flip=(hnn*nn).sum(1); hnn=np.where((flip<.12)[:,None],nrm(hnn+nn*(.12-flip)[:,None]*1.05),hnn)
            gx,gy=gu[t],-gv[t]; gx=gx-nn*(gx*nn).sum(1,keepdims=True); gy=gy-nn*(gy*nn).sum(1,keepdims=True); l=np.maximum(np.linalg.norm(gx,axis=1),np.linalg.norm(gy,axis=1))[:,None]+1e-12; gx/=l; gy/=l
            # solve hnn = x*gx + y*gy + z*nn
            a11=(gx*gx).sum(1); a12=(gx*gy).sum(1); a22=(gy*gy).sum(1); r1=(hnn*gx).sum(1); r2=(hnn*gy).sum(1); de=np.maximum(a11*a22-a12*a12,1e-4); x=(r1*a22-r2*a12)/de; y=(r2*a11-r1*a12)/de; z=(hnn*nn).sum(1); nt=np.stack([x,y,z],1); nt/=np.linalg.norm(nt,axis=1,keepdims=True)
            yy,xx=ys[mm],xs[mm]; C[yy,xx,:3]=c; C[yy,xx,3]=s[:,2]; O[yy,xx,1]=s[:,0]; O[yy,xx,2]=s[:,1]; NM[yy,xx]=nt; seen[k]=seen.get(k,0)+ok.mean()
        del mesh,ri
    log('baked')
    # soft shadow at a quarter of the size, from the light figure without net; limited reach and never black (movement!)
    q=4; I=np.zeros((SIZE//q,SIZE//q),'f4')-1; si=idx[q//2::q,q//2::q]; yy,xx=np.nonzero(si>=0); t=si[yy,xx]; bb=bar[q//2::q,q//2::q][yy,xx].astype('f8'); bb=np.c_[bb,1-bb.sum(1)]; pos=inter(Pm,t,bb); nn=inter(Nm,t,bb); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    occ=~np.isin(PT,[i for i,p in enumerate(P) if p.name in('hook','lump','blade','shaft')]); from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; ri=RI(trimesh.Trimesh(Pm,Fm[occ],process=False,validate=False)); rg=np.random.default_rng(1); ac=np.zeros(len(pos)); nr=20
    for s in range(nr): d=rg.normal(size=pos.shape); d/=np.linalg.norm(d,axis=1,keepdims=True); d=nn+d*.98; d/=np.linalg.norm(d,axis=1,keepdims=True); hh=ri.intersects_first(pos+nn*.006,d); ok=hh>=0; c0=Pm[Fm[occ][np.maximum(hh,0)]].mean(1); ac+=np.where(ok,np.clip(1-np.linalg.norm(c0-pos,axis=1)/.45,0,1),0)
    a=1-ac/nr; I[yy,xx]=a; w=(I>=0).astype('f4'); I=np.maximum(I,0); I=cv2.GaussianBlur(I*w,(0,0),1.6)/np.maximum(cv2.GaussianBlur(w,(0,0),1.6),1e-3); AO=np.clip(cv2.resize(I,(SIZE,SIZE),interpolation=cv2.INTER_LINEAR)*1.12,.38,1); O[...,0]=np.where(idx>=0,AO,1); log('shadow')
    # ---------------- second block: locks, ropes, knots
    y0=mainh+pad; f=SIZE/4096; PP=[Pm];FF=[Fm];UU=[Um];NN=[Nm];WW=[Wm]; n0=len(Pm); info=[len(Fm)]; filled=idx>=0
    L=straehnen(locks); kd={}; lw,lh=max(int(round(9*f)),4),max(int(round(26*f)),12); gx_=lw+2; gy_=lh+2; cr_=(SIZE-mainh-pad)//gx_; rr_=(mainh+pad)//gy_; cols=SIZE//gx_; ci=0; rg=np.random.default_rng(2)
    byk={}; 
    for i,p in enumerate(P): byk.setdefault(key(p),i)
    for k,l in L:
        n=int(l.lock.max()+1); rows=len(l.v)//n//3; G=l.v.reshape(n,rows,3,3); GN=l.nn.reshape(n,rows,3,3); cc=l.col.reshape(n,rows,3,3); p=P[byk[k]]; R0=l.root.reshape(n,rows*3,3)[:,0]
        rw=None
        if k=='head': rw=p.raw[cKDTree(p.v).query(R0)[1]]
        w=RV.of(p,R0/K,rw)      # the whole lock goes with its root
        # ribbon with a raised middle line: 3 points per row, last row one point
        V_=G.copy(); V_[:,-1]=V_[:,-1,1:2]; idp=np.arange(n*rows*3).reshape(n,rows,3); fl=[]
        for r in range(rows-1):
            for q in(0,1):
                a,b_,c,d=idp[:,r,q],idp[:,r,q+1],idp[:,r+1,q+1],idp[:,r+1,q]
                if r<rows-2: fl+=[np.stack([a,b_,c],1),np.stack([a,c,d],1)]
                else: fl.append(np.stack([a,b_,c],1))
        fl=np.concatenate(fl); v=V_.reshape(-1,3); nq=GN.reshape(-1,3); fn=np.cross(v[fl[:,1]]-v[fl[:,0]],v[fl[:,2]]-v[fl[:,0]]); bad=(fn*nq[fl[:,0]]).sum(1)<0; fl[bad]=fl[bad][:,::-1]
        c0=ci+np.arange(n); ci+=n; rt=c0<cr_*rr_; c1=c0-cr_*rr_; px=np.where(rt,mainh+pad+(c0%max(cr_,1))*gx_,(c1%cols)*gx_)+1; py=np.where(rt,(c0//max(cr_,1))*gy_,y0+(c1//cols)*gy_)+1; u=np.zeros((n,rows,3,2)); u[...,0]=(px[:,None,None]+np.array([.5,lw/2,lw-.5])[None,None]); u[...,1]=py[:,None,None]+(.5+np.linspace(0,lh-1,rows))[None,:,None]
        tt=np.linspace(0,rows-1,lh); r0=np.minimum(tt.astype(int),rows-2); fr=(tt-r0)[None,:,None]; mid=cc[:,:,1]; line=mid[:,r0]*(1-fr)+mid[:,r0+1]*fr; xx=np.linspace(-1,1,lw)
        st_=rg.normal(size=(n,1,lw))*.75+rg.normal(size=(n,lh,lw))*.18; shade=np.clip(1+.38*st_,.35,2.)*(1-.22*np.abs(xx)[None,None]); tile=line[:,:,None]*shade[...,None]; nx=np.gradient(st_,axis=2)*-.35+xx[None,None]*.35; nt=np.stack([nx,0*nx,np.sqrt(np.clip(1-nx**2,.2,1))],-1); nt/=np.linalg.norm(nt,axis=-1,keepdims=True)
        for e in range(n):
            X,Y=px[e],py[e]
            if Y+lh>=SIZE: raise SystemExit('no room for locks')
            C[Y-1:Y+lh+1,X-1:X+lw+1,:3]=np.pad(tile[e],((1,1),(1,1),(0,0)),'edge'); NM[Y-1:Y+lh+1,X-1:X+lw+1]=np.pad(nt[e],((1,1),(1,1),(0,0)),'edge'); O[Y-1:Y+lh+1,X-1:X+lw+1]=[.95,.86,0]; filled[Y-1:Y+lh+1,X-1:X+lw+1]=True
        PP.append(v); FF.append(fl+n0); UU.append(u.reshape(-1,2)); NN.append(nq); WW.append(np.repeat(w,rows*3,0)); n0+=len(v)
    info.append(sum(len(x) for x in FF)-info[0]); y1=y0+((max(ci-cr_*rr_,0)+cols-1)//cols)*gy_+2; log('locks',ci,'rows end at',y1)
    # ropes: shared strips
    R_,Kn,_=ropes(); B_,KB=bundle(); k_=max(int(48*f),16); S_=int(250*f); nst=24; sh=[.45,.62,.8,1.,1.15,1.35]; X=1; strips=[]; y1=int(y1)
    if y1+S_+2>SIZE: S_=SIZE-y1-3; log('rope strips cut to',S_)
    rg=np.random.default_rng(7)
    for i in range(nst):
        h,c=rope_tex(S_,k_,rg,sh[i%6]); g=np.pad(h,((1,1),(1,1)),'wrap'); gx=(g[1:-1,2:]-g[1:-1,:-2])*.9; gy=(g[2:,1:-1]-g[:-2,1:-1])*.9; nt=np.stack([-gx,gy,np.ones_like(gx)],-1); nt/=np.linalg.norm(nt,axis=-1,keepdims=True); w=k_+4; C[y1:y1+S_,X:X+w,:3]=np.pad(c,((0,0),(2,2),(0,0)),'wrap'); NM[y1:y1+S_,X:X+w]=np.pad(nt,((0,0),(2,2),(0,0)),'wrap'); O[y1:y1+S_,X:X+w]=np.stack([np.clip(.45+.6*np.pad(h,((0,0),(2,2)),'wrap'),0,1),np.full((S_,w),.92),np.zeros((S_,w))],-1); filled[y1:y1+S_,X:X+w]=True; strips.append(X+2); X+=w+2
    from sv import spline as spl
    rt0=sum(len(x) for x in FF); M=5; LS=66.      # px of rope length per strip
    v_l=[];f_l=[];u_l=[];n_l=[];w_l=[]
    nR=len(R_)
    for i,(c,r,br,kd_) in enumerate(R_+B_):
        c=np.asarray(c,float); L_=np.linalg.norm(np.diff(c,axis=0),axis=1).sum()
        if kd_ in('end','front') or i>=nR: rl=ringL*.75
        else: rl=ringL*(1.35 if kd_=='inner' else 1.)
        n=max(3,int(round(L_/rl))+1); s=np.linspace(0,1,n); ct=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]/L_; c2=np.stack([np.interp(s,ct,c[:,q]) for q in range(3)],1); Tn=nrm(np.gradient(c2,axis=0)); up=A(.13,.21,.97); a1=nrm(np.cross(Tn,up)+1e-6); a2=np.cross(Tn,a1); an=np.linspace(0,2*np.pi,M+1); ring=a1[:,None]*np.cos(an)[None,:,None]+a2[:,None]*np.sin(an)[None,:,None]; rad=r*1.12*np.where((s==1)&(kd_ in('end','bund','front')),.35,1.); V_=c2[:,None]+ring*np.broadcast_to(rad,(n,))[:,None,None]
        tone=br*(.5+.85*((i*5)%7)/7); si=int(np.argmin(np.abs(np.array(sh)-tone)))+6*(i%4); y=s*L_/LS*S_; off=rg.uniform(0,S_*.6); w1=RV.of(type('p',(),dict(name='rope',bone='net' if i<nR else 'itemL')),c2)
        # split where the strip ends
        j=0
        while j<n-1:
            st0=off if j==0 else 0.; e=j+1
            while e+1<n and st0+y[e+1]-y[j]<=S_-1: e+=1
            m=e-j+1; vv=V_[j:e+1].reshape(-1,3); uy=np.minimum(st0+y[j:e+1]-y[j],S_-1.)+y1+.5; uu=np.stack([np.tile(strips[si]+an/(2*np.pi)*k_,(m,1)),np.tile(uy[:,None],(1,M+1))],-1).reshape(-1,2); o=sum(len(x) for x in v_l); g=np.arange(m*(M+1)).reshape(m,M+1); a_,b_,c_,d_=g[:-1,:-1].ravel(),g[:-1,1:].ravel(),g[1:,1:].ravel(),g[1:,:-1].ravel(); f_l.append(np.r_[np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1)]+o); v_l.append(vv); u_l.append(uu); n_l.append(ring[j:e+1].reshape(-1,3)); w_l.append(np.repeat(w1[j:e+1],M+1,0)); j=e
    v,ff,u,nn,w=[np.concatenate(x) for x in(v_l,f_l,u_l,n_l,w_l)]; fn=np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]]); bad=(fn*nn[ff[:,0]]).sum(1)<0; ff[bad]=ff[bad][:,::-1]; PP.append(v*K); FF.append(ff+n0); UU.append(u); NN.append(nn); WW.append(w); n0+=len(v); info.append(len(ff)); log('ropes',len(ff))
    # knots: 8 patches looked up on real knots
    KH=[p for p in VG.load(['net']) if p.name=='knot']; kw,kh=int(96*f),int(56*f); X0=X+4; tex=[]
    for i in range(8):
        q=KH[(i*17)*3:(i*17)*3+3]; c=Kn[i*17][0]; hv=np.concatenate([x.v for x in q])/K-c; nq=np.concatenate([x.normals() for x in q]); cq=np.concatenate([np.broadcast_to(x.col,(len(x.v),3)) for x in q]); o=np.cumsum([0]+[len(x.v) for x in q]); hf=np.concatenate([tri(x.f)+a for x,a in zip(q,o)]); ri=RI(trimesh.Trimesh(hv,hf,process=False,validate=False)); la=(np.arange(kh)+.5)/kh*np.pi; lo=(np.arange(kw)+.5)/kw*2*np.pi; La,Lo=np.meshgrid(la,lo,indexing='ij'); d=np.stack([np.sin(La)*np.cos(Lo),np.sin(La)*np.sin(Lo),np.cos(La)],-1); hh=ri.intersects_first((d*12).reshape(-1,3),-d.reshape(-1,3)); ok=hh>=0; t=hf[np.maximum(hh,0)]; cc=np.where(ok[:,None],cq[t].mean(1),ROPE*.25); nh=np.where(ok[:,None],nrm(nq[t].mean(1)),d.reshape(-1,3)); e1=np.stack([-np.sin(Lo),np.cos(Lo),0*Lo],-1).reshape(-1,3); e2=np.stack([-np.cos(La)*np.cos(Lo),-np.cos(La)*np.sin(Lo),np.sin(La)],-1).reshape(-1,3); nt=np.stack([(nh*e1).sum(1),(nh*e2).sum(1),np.clip((nh*d.reshape(-1,3)).sum(1),.15,1)],1); nt/=np.linalg.norm(nt,axis=1,keepdims=True)
        X=X0+(i%4)*(kw+6); Y=y1+(i//4)*(kh+4)+1; sl=np.s_[Y:Y+kh,X:X+kw+2]; pd=lambda a:np.concatenate([a,a[:,:2]],1); C[sl][...,:3]=pd(cc.reshape(kh,kw,3)); NM[sl]=pd(nt.reshape(kh,kw,3)); O[sl]=[.9,.92,0]; filled[sl]=True; tex.append((X,Y))
    v_l=[];f_l=[];u_l=[];n_l=[];w_l=[]; o=0
    ng=5; la=np.array([.12,.5,.88])*np.pi; lo=np.linspace(0,2*np.pi,ng+1); D3=np.stack([np.sin(la)[:,None]*np.cos(lo)[None],np.sin(la)[:,None]*np.sin(lo)[None],np.cos(la)[:,None]*np.ones(ng+1)[None]],-1); g=np.arange(3*(ng+1)).reshape(3,ng+1); a_,b_,c_,d_=g[:-1,:-1].ravel(),g[:-1,1:].ravel(),g[1:,1:].ravel(),g[1:,:-1].ravel(); kf=np.r_[np.stack([a_,d_,c_],1),np.stack([a_,c_,b_],1),np.stack([g[0,0]*np.ones(ng-2,int),g[0,1:ng-1],g[0,2:ng]],1),np.stack([g[2,0]*np.ones(ng-2,int),g[2,2:ng],g[2,1:ng-1]],1)]
    for i,(c,r) in enumerate(Kn+KB):
        X,Y=tex[i%8]; v_l.append((c+D3*r*1.12).reshape(-1,3)); u_l.append(np.stack([X+.5+np.tile(lo/(2*np.pi)*kw,(3,1)),Y+np.tile((la/np.pi*kh)[:,None],(1,ng+1))],-1).reshape(-1,2)); n_l.append(D3.reshape(-1,3)); f_l.append(kf+o); o+=3*(ng+1); w_l.append(np.repeat(RV.of(type('p',(),dict(name='knot',bone='net' if i<len(Kn) else 'itemL')),np.asarray(c)[None]),3*(ng+1),0))
    v,ff,u,nn,w=[np.concatenate(x) for x in(v_l,f_l,u_l,n_l,w_l)]; PP.append(v*K); FF.append(ff+n0); UU.append(u); NN.append(nn); WW.append(w); info.append(len(ff))
    P_,F_,U_,N_,W_=[np.concatenate(x) for x in(PP,FF,UU,NN,WW)]
    # fill the gaps between the pieces
    from scipy.ndimage import distance_transform_edt
    if SIZE>4096: raise SystemExit
    iy,ix=distance_transform_edt(~filled,return_distances=False,return_indices=True); C,O,NM=C[iy,ix],O[iy,ix],NM[iy,ix]
    np.savez(OUT+'.npz',P=P_,F=F_,U=U_/SIZE,N=N_,W=W_.astype('f4'),part=np.r_[PT,np.full(len(F_)-len(PT),-1)],names=np.array([p.name for p in P]),info=info); np.save(OUT+'_C.npy',C.astype('f2')); np.save(OUT+'_O.npy',O.astype('f2')); np.save(OUT+'_N.npy',NM.astype('f2')); log('done tris main/locks/ropes/knots',info,'=',len(F_),'points',len(P_)); print({k:round(v,2) for k,v in seen.items()})
if __name__=='__main__': main(int(sys.argv[1]),float(sys.argv[2]),sys.argv[3],float(os.environ.get('LOCKS','1')),float(os.environ.get('RING','9')))
