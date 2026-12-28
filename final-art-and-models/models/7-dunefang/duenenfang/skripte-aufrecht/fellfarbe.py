"""python3 fellfarbe.py Name data.npz : paints the fur coat straight into the finished textures.
Every texture point of a furry part gets its place on the body; noise is averaged along the hair direction there (long thin strands), giving colour, bump and roughness.
Also writes Name_N0.npy: softened normals for the hair locks, taken from the body below (glb.py uses it for level 0)."""
import sys,os,numpy as np,time,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates,gaussian_filter
AR_=lambda *a:__import__('numpy').array(a,float)
Image.MAX_IMAGE_PIXELS=None; OUT='/root/dune/out'; t0=time.time(); nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def log(*a): print(f'[{time.time()-t0:.0f}s]',*a,flush=True)
def raster(U,S,pad=1.2):
    """U (tri,3,2) in pixels -> pixel index, triangle, barycentric weights; a little over the edge"""
    lo=np.maximum(np.floor(U.min(1)-pad).astype(int),0); hi=np.minimum(np.ceil(U.max(1)+pad).astype(int),S-1); w=np.maximum(hi-lo+1,0); n=w[:,0]*w[:,1]; out=[]
    order=np.arange(len(U)); cs=np.cumsum(n); B=[0]+[int(np.searchsorted(cs,k)) for k in range(6000000,int(cs[-1]),6000000)]+[len(U)]
    for a,b in zip(B[:-1],B[1:]):
        t=np.repeat(order[a:b],n[a:b]); st=np.repeat(np.cumsum(n[a:b])-n[a:b],n[a:b]); k=np.arange(len(t))-st; x=lo[t,0]+k%w[t,0]; y=lo[t,1]+k//w[t,0]
        A,B_,C=U[t,0],U[t,1],U[t,2]; p=np.c_[x+.5,y+.5]; cr=lambda u,v:u[:,0]*v[:,1]-u[:,1]*v[:,0]; ar=cr(B_-A,C-A); ar=np.where(np.abs(ar)<1e-6,1e-6,ar); l1=cr(p-A,C-A)/ar; l2=cr(B_-A,p-A)/ar; l0=1-l1-l2
        e=np.sqrt(np.maximum.reduce([((B_-A)**2).sum(1),((C-A)**2).sum(1),((C-B_)**2).sum(1)])); tol=pad*e/np.maximum(np.abs(ar),.5); m=np.minimum(np.minimum(l0,l1),l2); ok=m>-np.minimum(tol,3); L=np.c_[l0,l1,l2][ok]; inn=m[ok]>=0; L=np.clip(L,0,1); L/=L.sum(1,keepdims=True); out.append((y[ok]*S+x[ok],t[ok],L.astype('f4'),inn))
    px,t,L,inn=[np.concatenate(z) for z in zip(*out)]; o=np.argsort(inn,kind='stable'); return px[o],t[o],L[o]       # inside points last: they win
def glatt(P,F,sel,n=14):
    """take the clods out of the coat: smooth the chosen triangles, open edges stay where they are"""
    from scipy.sparse import coo_matrix
    f=F[sel]; _,first,w=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True,return_inverse=True); w=w.ravel(); g=w[f]; m=len(first); e=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)).tocsr(); S=A+A.T; edge=np.zeros(m,bool); B=(A-A.T).tocoo(); k=np.abs(B.data)>.5; edge[B.row[k]]=1; other=np.zeros(m,bool); other[w[F[~sel]].ravel()]=1; fix=edge|other
    X=P[first].copy(); d=np.asarray(S.sum(1)).ravel(); mv=(d>0)&~fix
    for i in range(n):
        for l in(.6,-.53 if i%2 else 0.):      # shrink a little, grow back
            if l: Y=S@X; X[mv]+=l*(Y[mv]/d[mv,None]-X[mv])
    fn=np.cross(X[g[:,1]]-X[g[:,0]],X[g[:,2]]-X[g[:,0]]); N=np.zeros((m,3)); [np.add.at(N,g[:,i],fn) for i in range(3)]; Q=P.copy(); t=np.unique(f); Q[t]=X[w[t]]; return Q,nrm(N)[w]
def main(name,data):
    L,_=f2.read(f'{OUT}/{name}.fig',0); d=np.load(data); P=L['P']/100*[1,-1,1]; F=L['F'].reshape(-1,3); im={k:np.array(Image.open(f'{OUT}/T_{name}_{k}_roh.png').convert('RGBA')) for k in 'CON'}; S=im['C'].shape[0]
    _,j=cKDTree(d['v']).query(P,workers=-1); lab=d['n'][j]; T=np.median(lab[F],axis=1).astype(int); P,NS=glatt(P,F,T==1,int(os.environ.get('GLATT','40'))); use=np.flatnonzero(T>0); U=L['U'].reshape(-1,3,2)[use]*S; px,t,B=raster(U,S); _,u=np.unique(px[::-1],return_index=True); u=len(px)-1-u; px,t,B=px[u],t[u],B[u]; tr=use[t]; kind=T[tr]; q=np.einsum('nk,nkj->nj',B,P[F[tr]]).astype('f4'); log('fur points',len(px),'of',S*S,np.bincount(kind))
    hair=cKDTree(d['a']); lt=cKDTree(d['lv']); lock=kind>=4
    # hair direction at the mesh points, spread to the texture points
    dist,j=hair.query(P,8,workers=-1); w=np.exp(-(dist/.012)**2)+1e-9; D=nrm((d['d'][j]*w[...,None]).sum(1)); _,jl=lt.query(P,workers=-1); DL=d['ld'][jl]; fl=np.zeros((len(px),3),'f4')
    D_=nrm(np.einsum('nk,nkj->nj',B,D[F[tr]])); DL_=nrm(np.einsum('nk,nkj->nj',B,DL[F[tr]])); fl=np.where(lock[:,None],DL_,D_).astype('f4'); log('directions')
    vol=np.random.default_rng(4).random((96,)*3).astype('f4'); vol2=np.random.default_rng(5).random((96,)*3).astype('f4')
    def lic(cell,ln,n,v,off=0):
        s=np.linspace(-1,1,n); w=1-.6*np.abs(s); o=np.zeros(len(q),'f4')
        for a,b in zip(s,w): o+=b*map_coordinates(v,((q+fl*(a*ln+off))/cell).T,order=1,mode='grid-wrap').astype('f4')
        o/=w.sum(); o-=o.mean(); return o/o.std()
    from concurrent.futures import ThreadPoolExecutor as TP
    with TP(4) as ex: f=[ex.submit(lic,*a) for a in((.0025,.042,23,vol),(.0058,.046,15,vol2),(.016,.050,9,vol))]; fine,mid,clump=[x.result() for x in f]
    log('strands'); h=.85*fine+.42*mid+.35*clump; h/=h.std(); hh=np.clip(.5+h*.24,0,1)
    # colour from the hairs that grow there; long strands carry their colour over the edge of a spot
    qq=q-fl*((.010+.012*np.clip(mid*.5+fine*.4,-1,1))[:,None]).astype('f4'); dd,j=hair.query(qq,2,workers=-1); hc=d['c'][j]; w=1/(dd+.002); c=(hc*w[...,None]).sum(1)/w.sum(1,keepdims=True); own=lambda k:np.isin(kind,k)
    srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055); lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); C=im['C'].reshape(-1,4); base=lin(C[px,:3]/255.)
    cover=(np.clip((.034-dist[:,0])/.010,0,1)*np.where(lab==2,np.clip((.016-dist[:,0])/.006,0,1),1))[F[tr]]; cover=(cover*B).sum(1); cover=np.where(own([2]),cover,1.); mane=own([4,7]); c=np.where(mane[:,None],base*np.array([.92,.80,.95]),c)
    warm=np.array([1.06,1.,.90]); sh=(np.where(kind==1,.22,np.where(mane,.66,.36))+np.where(kind==1,1.4,np.where(mane,.55,1.02))*hh)[:,None]*(1+(hh[:,None]-.5)*.35*(warm-1)*4); c=c*sh*float(sys.argv[3] if len(sys.argv)>3 else 1.12)*np.array(dict(SkullHyena=(1.10,.95,.84),BladeWolf=(1.12,1.02,.92),SaltCaller=(1.05,.98,.86),TuskThrower=(1.12,1.02,.95),DunefangWarrior=(1.22,1.08,.95)).get(name,(1.,1.,1.)))
    l_=c.mean(1,keepdims=True); sat=1. if name=='BladeWolf' else np.where(mane,.90,.76)[:,None]; c=(l_+(c-l_)*sat)*(1.10 if name=='BladeWolf' else np.where(mane,1.16,1.24)[:,None])      # the paintings show greyish tan; the warm game sun adds the orange by itself
    c=np.where(own([4])[:,None]&(name=='DunefangWarrior'),c*.30,c)      # what is left of the short crest is the dark ground under the mane
    if name in('DunefangWarrior','TuskThrower','SaltCaller'):      # greyer coat with clear dark spots that keep their edge at battle distance; darker towards the feet
        from fell import worley,noise; b_=own([1]); p_=(qq[b_]/.00304).astype(float); tief=757.-p_[:,2]; sp=worley(p_*[1,1,.80]+3.5*np.stack([noise(p_,.08,k) for k in(1,2,3)],-1),36,11,.93); k_=np.clip(-sp*14+.75+.35*np.clip(clump[b_],-1.5,1.5)*.5,0,1)*np.interp(tief,[150,200,230,640,690],[0,.75,1,1,.3])*np.where(np.abs(p_[:,1])<14,.5,1.); x_=c[b_]; m_=x_.mean(1,keepdims=True); hellg=np.array(dict(SaltCaller=(1.15,.96,.76),TuskThrower=(1.36,.99,.64),DunefangWarrior=(1.36,.97,.62))[name]); ziel_=m_*hellg; med=np.median(m_); ziel_=ziel_*np.clip(med/np.maximum(m_,.3*med),.6,1.6)**.55      # the old weak spots go
        x_=x_*.30+ziel_*.70; x_=x_*(1.06-.88*k_)[:,None]*np.interp(tief,[540,700],[1.,.62])[:,None]; c=c.copy(); c[b_]=x_; log('spots',round(float((k_>.5).mean()),3))
    C[px,:3]=np.clip(srgb(base*(1-cover[:,None])+c*cover[:,None])*255+.5,0,255); log('colour',c.mean(0))
    # bump from the strand height in texture space
    H=np.zeros(S*S,'f4'); M=np.zeros(S*S,'f4'); H[px]=hh*cover; M[px]=1; H=H.reshape(S,S); M=M.reshape(S,S); gx=np.zeros_like(H); gy=gx.copy(); gx[:,1:-1]=(H[:,2:]-H[:,:-2])*(M[:,2:]*M[:,:-2]); gy[1:-1]=(H[2:]-H[:-2])*(M[2:]*M[:-2]); N=im['N'].reshape(-1,4); A_=N[:,2]<158; N[A_,:3]=(128,128,255); n=N[px,:3]/255.*2-1; b=np.where(kind==1,2.2,1.7)*cover; keep=np.where(own([1,2,3]),.7,.35); n[:,:2]=n[:,:2]*keep[:,None]; n[:,0]-=b*gx.ravel()[px]; n[:,1]-=b*gy.ravel()[px]; n=nrm(n); N[px,:3]=np.clip((n*.5+.5)*255+.5,0,255)
    O=im['O'].reshape(-1,4); ao=O[px,0]/255.; O[px,0]=np.clip(ao*(1-cover*(.38*(1-hh)))*255,0,255); O[px,1]=np.where(cover>.4,np.where(mane,226,205)-hh*(28-14*mane),O[px,1]).astype('u1')
    for k in 'CON': Image.fromarray(im[k]).save(f'{OUT}/T_{name}_{k}.png',compress_level=1)
    # small lock pieces that grew on the ears go (glb.py leaves these triangles out)
    if 'ohr' in d.files:
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        _,w0=np.unique(np.round(P*1e4).astype(int),axis=0,return_inverse=True); g=w0.ravel()[F]; e=np.r_[g[:,:2],g[:,1:]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(g.max()+1,)*2),False); cc=l[g[:,0]]; nt=np.bincount(cc,minlength=k); ce=np.stack([np.bincount(cc,P[F].mean(1)[:,i],k) for i in range(3)],1)/np.maximum(nt,1)[:,None]; dd,_=cKDTree(d['ohr']).query(ce); weg=(nt>=20)&(nt<=60)&(dd<.016); ok=~weg[cc]; ce=P[F].mean(1); from json import load as jl_
        G_=jl_(open('/mnt/project-files/footmen/modelle/duenenfang/masse/gelenke.json'))[dict(DunefangWarrior='hyaene-krieger',SkullHyena='salzhyaene',TuskThrower='stosszahnwerfer',SaltCaller='salzrufer',BladeWolf='klingenwolf')[name]]['gelenke']
        for s_ in('R' if name=='SkullHyena' else 'LR'):      # the end of the bare forearm under the wrapping would stick out when the hand turns
            a_,b_=np.array(G_['fore'+s_]),np.array(G_['hand'+s_]); u_=(ce-a_)@(b_-a_)/((b_-a_)@(b_-a_)); arm=(T==1)&(u_>.55)&(np.linalg.norm(ce-a_-np.clip(u_,0,1.3)[:,None]*(b_-a_),axis=1)<.12); ok&=~arm; log('forearm end',s_,int(arm.sum()))
        if name=='SkullHyena': far_=(nt<130)&(np.bincount(cc,(P[F].mean(1)[:,0]<-.45),k)==nt)&(nt>0)&(np.bincount(cc,T==7,k)==0); ok&=~far_[cc]      # scraps that hang free behind the cape
        # small cracks in the coat: zip the open loop shut, colour from one good point of its edge
        gt=np.flatnonzero((T==1)&ok); q_=g[gt]; ed=np.r_[q_[:,[0,1]],q_[:,[1,2]],q_[:,[2,0]]]; co=np.r_[gt*3,gt*3+1,gt*3+2]; rev={(b,a) for a,b in ed}; nxt={}; seen=set()
        for (a_,b_),c_ in zip(ed,co):
            if (a_,b_) not in rev: nxt.setdefault(int(a_),[]).append((int(b_),int(c_)))
        nf=[];nu_=[];nn_=[]; cnt=0; Fr=F.reshape(-1); hell=im['C'][...,:3].mean(2)
        for st in list(nxt):
            if st in seen or len(nxt[st])!=1: continue
            lp=[];v=st
            while v in nxt and len(nxt[v])==1 and v not in seen and len(lp)<90: seen.add(v); w_,c_=nxt[v][0]; lp.append(c_); v=w_
            if v!=st or len(lp)<3: continue
            X=P[Fr[lp]]
            if np.ptp(X,0).max()>.24: continue
            D_2=((X[:,None]-X[None])**2).sum(-1); i0,i1=np.unravel_index(D_2.argmax(),D_2.shape); lp=lp[i0:]+lp[:i0]; m_=len(lp); i,j_=1,m_-1; uv=L['U'][lp]; h_=hell[np.clip((uv[:,1]*S).astype(int),0,S-1),np.clip((uv[:,0]*S).astype(int),0,S-1)]; u1=uv[np.argsort(h_)[int(m_*.7)]]; last=0; tr_=[]
            while i<=j_:
                if i==j_: tr_.append((last,i,last_b) if len(tr_) else (0,i,0)); break
                if not tr_: tr_.append((0,i,j_)); last,last_b=i,j_; i+=1; j_-=1; continue
                tr_.append((last,i,last_b)); last=i; i+=1
                if i<=j_: tr_.append((last,j_,last_b)); last_b=j_; j_-=1
            for t_ in tr_:
                f_=[Fr[lp[x]] for x in t_][::-1]; nf+=f_; nu_+=[u1]*3; nn_+=[NS[x] for x in f_]
            cnt+=1
        np.savez(f'{OUT}/{name}_PLUS.npz',F=np.array(nf,int),U=np.array(nu_).reshape(-1,2),N=np.array(nn_).reshape(-1,3)*[1,-1,1]); log('cracks closed',cnt,'triangles',len(nf)//3)
        np.save(f'{OUT}/{name}_WEG.npy',ok); log('pieces on the ears',int(weg.sum()))
    # normals of the locks: mostly the body below
    N0=(L['N']*[1,-1,1]).copy(); bk=np.repeat(T==1,3); N0[bk]=NS[L['F'].reshape(-1)[bk]]; np.save(f'{OUT}/{name}_P0.npy',P*[1,-1,1]*100); np.save(f'{OUT}/{name}_P0roh.npy',P*[1,-1,1]*100); ck=np.repeat(T>=4,3); vi=L['F'].reshape(-1)[ck]; body=d['ln'][jl][vi]; tk=np.repeat(T,3)[ck][:,None]; dl=d['ld'][jl][vi]; body=np.where(tk==4,nrm(dl+AR_(0,0,.25)),np.where(tk==6,nrm(body+.7*dl),body)); s=np.sign((body*N0[ck]).sum(1,keepdims=True)); mk=np.repeat(np.isin(T,[4,7]),3)[ck][:,None]; N0[ck]=nrm(N0[ck]*np.where(tk==4,.38,np.where(mk,.6,.45))+body*np.where(tk==4,.8,.55)); np.save(f'{OUT}/{name}_N0.npy',N0*[1,-1,1]); np.save(f'{OUT}/{name}_NL.npy',ck); log('done')
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
