"""python feinschliff.py NAME OUTD painted.pkl [neu] : last painting pass straight on the finished textures, no new export (about 1 minute at 4096).
The three men get the look of their painted sheets: shell with taupe facets, ochre ridges and pimples, dark leather with rust veins, brown straps, charcoal mail, golden rope, stitched wool.
The same pattern goes into the normal map. 'neu' takes the textures as they are now as the starting point (after every export); otherwise it starts again from *_basis.png."""
import sys,os,shutil,pickle,time,numpy as np,numba as nb,fig2glb as f2,falten
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt,gaussian_filter
from maler_t import KIND,edges
from sd import noise,fbm,K
Image.MAX_IMAGE_PIXELS=None; NAME,OUT,PK=sys.argv[1:4]; t0=time.time(); kr='Claw' in NAME; F_=lambda k,x='':f'{OUT}/T_{NAME}_{k}{x}.png'
for k in 'CNO':
    if 'neu' in sys.argv or not os.path.exists(F_(k,'_basis')): shutil.copy(F_(k),F_(k,'_basis'))
C,N,O=[np.asarray(Image.open(F_(k,'_basis')).convert('RGBA')).copy() for k in 'CNO']; S=C.shape[0]
@nb.njit
def place(U,X,S):
    A=np.zeros((S,S,3),np.float32); H=np.full((S,S),-1,np.int32)
    for t in range(len(U)):
        x=U[t,:,0]*S-.5; y=U[t,:,1]*S-.5; d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(d)<1e-9: continue
        for j in range(max(0,int(np.floor(y.min()))),min(S-1,int(np.ceil(y.max())))+1):
            for i in range(max(0,int(np.floor(x.min()))),min(S-1,int(np.ceil(x.max())))+1):
                b=((i-x[0])*(y[2]-y[0])-(x[2]-x[0])*(j-y[0]))/d; c=((x[1]-x[0])*(j-y[0])-(i-x[0])*(y[1]-y[0]))/d; a=1-b-c
                if a>-.02 and b>-.02 and c>-.02: A[j,i]=a*X[t,0]+b*X[t,1]+c*X[t,2]; H[j,i]=t
    return A,H
def slow():
    gl=f'{OUT}/{NAME}_glatt.fig'; L,_=f2.read(gl if os.path.exists(gl) else f'{OUT}/{NAME}.fig',0); F=L['F'].reshape(-1,3); P=(L['P']*[1,-1,1]/100).astype(np.float64); U=L['U'].reshape(-1,3,2).astype(np.float64)
    A,H=place(U,P[F],S); I=np.flatnonzero(H.ravel()>=0); V=A.reshape(-1,3)[I]
    Q=pickle.load(open(PK,'rb')); KN=[]; v=[];kd=[];ed=[]
    for p in Q:
        k=KIND.get(p.name,p.name); k='strap' if p.name in('strap','strapq','loop','padstrap','belt') else 'fist' if p.name in('glove','boot','bracer') else 'claw' if p.name in('claw','finger') else 'blade' if p.name=='blade' else 'plank' if p.name=='shield' else 'plate' if p.name=='backplate' else k
        if k not in KN: KN.append(k)
        v.append(p.v.astype(np.float32)); kd.append(np.full(len(p.v),KN.index(k),np.uint8)); e=np.nan_to_num(edges(p,14)) if len(p.v)>400 and k not in('ring',) else np.zeros(len(p.v)); ed.append(e.astype(np.float32))
    v,kd,ed=[np.concatenate(x) for x in(v,kd,ed)]; del Q; T=cKDTree(v,balanced_tree=False,compact_nodes=False); d,j=T.query(V,1,workers=-1); kt,et=kd[j],ed[j]; del T,v,d,j
    return A,H,I,V,kt,et,KN
CA=f'{OUT}/ort.npz'      # place and material of every texel, kept until the figure is exported again
if os.path.exists(CA) and 'neu' not in sys.argv: z=np.load(CA,allow_pickle=False); A,H,I,V,kt,et=[z[k] for k in 'AHIVke']; KN=list(z['n'])
else: A,H,I,V,kt,et,KN=slow(); np.savez(CA,A=A,H=H,I=I,V=V,k=kt,e=et,n=np.array(KN))
print('texels',len(I),KN,round(time.time()-t0))
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055); G=lambda r,g,b:lin(np.array([r,g,b])/255.)
rg=np.random.default_rng(12); BX0,BX1=V.min(0)-.1,V.max(0)+.1
def cells(a):
    g=np.stack(np.meshgrid(*[np.arange(lo,hi,a) for lo,hi in zip(BX0,BX1)],indexing='ij'),-1).reshape(-1,3); g=g+rg.uniform(-.42,.42,g.shape)*a; return a,g,cKDTree(g),rg.normal(0,1,g.shape),rg.uniform(-1,1,len(g))
def vor(X,c):
    a,g,T,D,R=c; d,j=T.query(X,3,workers=-1); return (d[:,1]-d[:,0])/a,(d[:,2]-d[:,0])/a,((X-g[j[:,0]])*D[j[:,0]]).sum(1)/a,R[j[:,0]]
c_sh,c_cl,c_le,c_tu=cells(.040),cells(.052),cells(.060),cells(.030)
mix=lambda a,b,w:a+(b-a)*np.clip(w,0,1)[:,None]; ex=lambda x,w:np.exp(-(x/w)**2)
col=lin(C.reshape(-1,4)[I,:3].astype(np.float32)/255); team=C.reshape(-1,4)[I,3].astype(np.float32)/255; orm=O.reshape(-1,4)[I,:3].astype(np.float32)/255; hh=np.zeros(len(I),np.float32); GAIN=float(os.environ.get('GAIN','.45'))
def clawside(kk,lq):
    """+.5 on the outer back of finger and jaw, -.5 on the biting side: across the nearest bone, in the plane of the claw"""
    d=np.full(len(lq),1e9); o=np.zeros(len(lq))
    for C_,sg in((kk.UP,1),(kk.LOW,-1)):
        for a,b in zip(C_[:-1],C_[1:]):
            A_,B_=np.array(a[:2],float),np.array(b[:2],float); e=B_-A_; L_=np.hypot(*e); w=lq[:,:2]-A_; t=np.clip((w@e)/L_**2,0,1); r=a[3]+(b[3]-a[3])*t; p=w-t[:,None]*e; dd=np.hypot(np.hypot(*p.T),lq[:,2])/np.maximum(r,3); f=dd<d; d[f]=dd[f]; o[f]=(sg*(p@np.array([-e[1],e[0]])/L_)/np.maximum(r,3))[f]
    return np.clip(o,-1,1)*.5
def do(k,s):
    X=V[s].astype(float); c=col[s]; y=np.maximum(c.mean(1),1e-4); m=MED[k]; r=np.clip(y/m,.15,3.); e=et[s]; up,dn=np.clip(e,0,1),np.clip(-e,0,1); ao=orm[s,0]; tm=team[s]; ro=orm[s,1].copy(); q=X/K; h=0*y; n=lambda f,sd:noise(q,f,sd)
    if k in('schale','claw','plate','horn','pocken'):
        big=k=='claw'; w=np.stack([n(.05,61),n(.05,62),n(.05,63)],1)*.012; a,b,ti,rn=vor((X+w)*[1,1,.86],c_cl if big else c_sh); br=np.clip(.80+1.5*n(.035,64),0,1)
        if k in('horn','pocken'): br=br*0
        ri=ex(a,.10)*br; no=ex(b,.17)*np.clip(.55+1.2*n(.05,65),0,1)*(k not in('horn','pocken')); sh_=ex(a-.25,.10)*br
        z=mix(np.tile(G(192,174,158),(len(y),1)),np.tile(G(184,176,171),(len(y),1)),.5+1.6*n(.016,66)+.35*rn); z=z*(1+.20*np.clip(ti*1.1,-1,1)+.10*rn+.10*n(.22,67)*2)[:,None]
        z=mix(z,G(120,92,66),.42*sh_); z=mix(z,G(214,174,130),.80*ri); z=mix(z,G(222,184,138),.95*no); z=z*np.clip(r**.55,.45,1.5)[:,None]
        if k=='pocken': z=np.tile(G(222,202,174),(len(y),1))*np.clip(r**1.1,.12,1.5)[:,None]
        if k=='horn': z=mix(np.tile(G(200,158,108),(len(y),1)),G(226,196,150),.4+n(.05,68)*2)*np.clip(r**.8,.4,1.5)[:,None]
        z=mix(z,G(214,178,132),.65*up**1.2); z=mix(z,G(96,68,44),.62*dn**1.1); z=z*np.clip(.35+.65*ao,.3,1)[:,None]; z=mix(z,G(176,124,78),.26*np.clip((fbm(q,.05,3,69)-.14)*4,0,1)*(1-ao*.4))
        if big:
            import kralle as kk; sg=np.sign(np.where(X[:,1]>0,1,-1)); u=np.empty(len(X)); side=np.empty(len(X))
            for Ls,sel in(('L',X[:,1]>0),('R',X[:,1]<=0)):
                if sel.any(): lq=kk.loc_(Ls)(q[sel]); u[sel]=lq[:,0]; side[sel]=clawside(kk,lq)
            # claw as on the sheet: taupe at the wrist, honey in the middle, bright gold at the tip; belly and inside dark amber, back light
            t=np.clip((u+30+22*n(.05,78))/270,0,1); base=mix(np.tile(G(172,150,130),(len(y),1)),G(212,171,122),np.clip(t*2.1-.25,0,1)); base=mix(base,G(240,212,166),np.clip(t*2.2-1.15,0,1))
            y_=z.mean(1); f_=np.clip(y_/np.median(y_),.42,1.6)**(1-.45*t); z=base*f_[:,None]
            fa=np.clip(.45+1.1*rn+1.6*n(.03,80),0,1)*(1-t)**.7; z=mix(z,G(186,174,164)*np.clip(f_,.5,1.4)[:,None],.72*fa)      # taupe facets, fewer towards the tip
            z=mix(z,G(240,216,178),.55*no+.40*ri*(1-.5*t)); z=mix(z,G(158,104,58),.45*sh_)
            vv=np.clip(.5+1.1*side,0,1); z=z*((.66+.62*vv)*(.90+.30*t))[:,None]; z=mix(z,G(150,98,54),.22*(1-vv)*(1-.5*t)); z=mix(z,G(200,122,64),.22*np.clip((fbm(q,.03,3,79)-.12)*4,0,1)*t**.5); h=h-0
        g=z.mean(1,keepdims=True); z=g+(z-g)*1.12; new=z*GAIN*(1.06 if big else 1.); h=.0011*ri+.0019*no-.0005*sh_+.0011*np.clip(ti,-1,1)*(1 if k!='pocken' else 0); ro=np.clip(.70-.10*up+.12*dn-.08*(ri+no),.5,.95)
        if k=='plate': new=mix(new,c*1.15,tm)
        return new,tm,ro,h
    if k in('leder','fist','strap'):
        a,b,ti,rn=vor(X+np.stack([n(.04,71),n(.04,72),n(.04,73)],1)*.02,c_le); cr=ex(a,.036)*np.clip(1.6*n(.03,74)+.55,0,1)*(k!='strap'); base=dict(leder=G(70,61,54),fist=G(78,69,62),strap=G(104,70,49))[k]; z=np.tile(base,(len(y),1))*np.clip(r**.9,.25,2.2)[:,None]*(1+.22*n(.03,75)*2)[:,None]
        z=mix(z,G(140,122,106),.55*up**1.5); z=mix(z,G(140,90,54),.85*cr); z=mix(z,G(118,74,46),.22*np.clip((fbm(q,.045,3,76)-.12)*4,0,1)); z=z*np.clip(.3+.7*ao,.25,1)[:,None]*(1-.45*dn)[:,None]; return z*.62,tm,np.clip(.66-.12*up+.15*dn,.45,.95),-.0005*cr
    if k=='wolle': z=np.tile(G(50,46,41),(len(y),1))*np.clip(r**1.1,.2,2.4)[:,None]*(1+.35*up-.5*dn)[:,None]*np.clip(.3+.7*ao,.25,1)[:,None]; return z*.72,tm,ro,h
    if k=='ring': z=np.tile(G(82,80,78),(len(y),1))*np.clip(r**1.5,.12,3.2)[:,None]*np.clip(ao,.2,1)[:,None]; return z*.50,tm,np.clip(ro-.08,.4,1),h
    if k=='seil': z=np.tile(G(166,130,88),(len(y),1))*np.clip(r**1.25,.12,1.9)[:,None]*(1+.3*up-.5*dn)[:,None]*np.clip(.3+.7*ao,.25,1)[:,None]; return z*.60,tm,ro,h
    if k=='holz': z=np.tile(G(112,82,54),(len(y),1))*np.clip(r**1.25,.15,2.4)[:,None]*(1+.5*up-.5*dn)[:,None]*np.clip(.3+.7*ao,.25,1)[:,None]; return z*.62,tm,np.clip(ro-.1,.4,1),h
    if k in('eisen','blade','plank'): z=c*(1+(.9 if k=='blade' else .45)*up**1.5-.4*dn)[:,None]; z=z*np.clip(.4+.6*ao,.3,1)[:,None]; return z*(1-tm)[:,None]+c*tm[:,None],tm,np.clip(ro-.10*up,.35,1),h
    if k=='tuch':
        a,b,ti,rn=vor(X+np.stack([n(.05,81),n(.05,82),n(.05,83)],1)*.010,c_tu); st=ex(a,.035)*np.clip(2.6*n(.045,84)-.10,0,1); r=np.where(r>1,r**.3,r**.8); tf=np.clip((tm-.07)/.10,0,1);
        if kr: cp=np.clip((X[:,1]-.16)/.05,0,1)*np.clip((X[:,2]-1.12)/.04,0,1); ao=np.maximum(ao,.8*cp); r=np.maximum(r,.95*cp); dn=dn*(1-cp)
        tm=np.maximum(tm,tf*.95); g=np.clip(r,.2,1.5)*(1+.28*up-.45*dn)*np.clip(.25+.75*ao,.2,1); z=(m*1.95*g)[:,None]*np.ones(3); w=.62*st*(tm>.12); _,va,ri_=falten.fold(X,NAME); g2=(1-.62*va)*(1+.22*ri_); z=z*g2[:,None]; z=mix(z,G(170,142,92)*.55,w); return z,np.where(tm>.12,np.maximum(tm,.0)*(1-.8*w),tm),ro,.0005*st
    if k=='haar': return c*np.clip(r**.25,.6,1.5)[:,None]*1.15,tm,np.clip(ro-.1,.4,1),h
    return c,tm,ro,h
MED={k:max(float(np.median(col[kt==i].mean(1))),1e-3) for i,k in enumerate(KN) if (kt==i).any()}
for i,k in enumerate(KN):
    s=np.flatnonzero(kt==i)
    for a in range(0,len(s),1500000): b=s[a:a+1500000]; col[b],team[b],orm[b,1],hh[b]=do(k,b)
from tide import FLOOR as FL_
BL=f'{OUT}/blatt.npz'; flat=np.zeros(len(I),np.float32)
if os.path.exists(BL) and not os.environ.get('OHNEBLATT'):      # painted sheets laid on by blatt.py: their colour and drawing, in the brightness that holds in the game sun; unseen places keep the drawn pattern in the painted hue
    z=np.load(BL); pc,ph,pw,pid,nm,clo=[z[k] for k in('c','h','w','pid','names','clo')]; pw=pw.astype(np.float32)*~clo; lu=lambda a:a@np.array([.3,.55,.15],np.float32); part=nm[pid]
    SAT={'schale':1.12,'horn':1.1,'holz':1.05,'leder':1.05,'strap':1.1,'seil':1.1}; HELL={'schale':1.05,'eisen':1.6,'platte':1.25,'plate':1.25,'leder':1.3,'strap':1.25,'mail':1.25,'holz':1.15}
    if kr: HELL.update(schale=1.12,claw=1.16,horn=1.25,eisen=1.35,leder=1.15,strap=1.15); SAT.update(schale=1.08,claw=.98,horn=1.15)
    for i,k in enumerate(KN):
        if k in('haar','auge'): continue
        m=kt==i; q=m&(pw>.6)&(orm[:,0]>.5)
        if q.sum()<2000: continue
        if k=='tuch':      # own folds stay, only the knitted drawing comes from the sheet
            sc=m; col[sc]*=np.exp(.75*np.clip(ph[sc],-.9,.7)*pw[sc])[:,None]; hh[sc]+=.0007*np.clip(ph[sc],-1,1)*pw[sc]; continue
        m=m&~((k=='plate')&(team>.3)); a=pc[m]; g=lu(a)[:,None]; md=np.median(lu(pc[q])); f=np.median(lu(col[q]))/md*HELL.get(k,1.); a=np.maximum(g+(a-g)*SAT.get(k,1.),0); a=a*f*np.clip(g/md,.05,4)**(.28 if k in('schale','claw') else .10)
        mp=np.clip(a[pw[m]>.6].mean(0),1e-4,None); b=col[m]; t=mp/lu(mp)/np.maximum(b[orm[m,0]>.5].mean(0)/lu(b[orm[m,0]>.5].mean(0)),1e-3); w=pw[m][:,None]
        col[m]=b*(1+(t-1)*.8)*(1-w)+a*w; hh[m]=hh[m]*(1-w[:,0])+w[:,0]*np.clip(ph[m],-1,.8)*(.0013 if k in('schale','horn') else .0007)
    m=kt==(KN.index('haar') if 'haar' in KN else -1); col[m]*=np.array([.62,.58,.55])      # beard as dark as painted
    m=kt==KN.index('tuch'); col[m]*=1+(.0 if kr else .42)*np.clip(team[m],0,1)[:,None]      # team cloth lifted for the game sun
    # spare harpoons were baked as a tight bundle: lift the black contact shadows, they stand apart now
    q0=np.array([-97,43,0])*K; q0[2]=1.92-418*K if FL_ is None else (FL_-418)*K; q1=np.array([-101*K,63*K,q0[2]+358*K]); a_=(q1-q0)/np.linalg.norm(q1-q0); r_=V-q0; d_=np.linalg.norm(r_-np.outer(r_@a_,a_),axis=1); near=(d_<.088)&(part!='x')
    for i,k in enumerate(KN):
        if kr: break
        m=near&(kt==i)
        if k in('schale','tuch','fist','pocken') or m.sum()<500: continue
        l=lu(col[m]); md=np.median(lu(col[(kt==i)&(orm[:,0]>.5)])); col[m]=np.where((l<.65*md)[:,None],np.maximum(col[m],1e-4)*(.65*md*(l/(.65*md)+1e-3)**.35/np.maximum(l,1e-4))[:,None],col[m]); orm[m,0]=np.maximum(orm[m,0],.6)
    if clo.any():      # closed barnacles: plain shell with an ochre tip
        i=KN.index('schale'); r0=np.median(col[(kt==i)&(pw>.6)],0); c_=V[clo]; col[clo]=r0*np.array([1.03,1.0,.93])*np.clip(1+.55*fbm(c_/K,.12,3,91)+.45*fbm(c_/K,.45,3,92)-.18*np.clip(-et[clo],0,1),.55,1.5)[:,None]*np.clip(.45+.55*orm[clo,0],.4,1)[:,None]; hh[clo]=0; flat[clo]=1; orm[clo,1]=.8
    print('sheets laid on',round(time.time()-t0))
print('painted',round(time.time()-t0)); M=np.zeros(S*S,np.float32); M[I]=hh; M=M.reshape(S,S); ok=H>=0
def grad(ax):
    a0,a1=np.roll(A,1,ax),np.roll(A,-1,ax); d=np.linalg.norm(a1-a0,axis=-1); g=np.roll(M,-1,ax)-np.roll(M,1,ax); good=ok&np.roll(ok,1,ax)&np.roll(ok,-1,ax)&(d<.006)&(d>1e-6); return np.where(good,g/np.maximum(d,2e-4),0)
gx,gy=np.clip(grad(1),-.9,.9),np.clip(grad(0),-.9,.9); n=N[...,:3].astype(np.float32)/127.5-1; FL=np.zeros(S*S,np.float32); FL[I]=flat; FL=FL.reshape(S,S)[...,None]; n=n*(1-FL)+np.array([0,0,1.],np.float32)*FL; n[...,0]-=gx*n[...,2]; n[...,1]-=gy*n[...,2]; n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6)
c=C.reshape(-1,4); o=O.reshape(-1,4); c[I,:3]=np.rint(np.clip(srgb(np.clip(col,0,1)),0,1)*255); o[I,0]=np.maximum(o[I,0],np.rint(np.clip(orm[:,0],0,1)*255)); c[I,3]=np.rint(np.clip(team,0,1)*255); o[I,1]=np.rint(np.clip(orm[:,1],0,1)*255); N[...,:3]=np.where(ok[...,None],np.rint((n+1)*127.5),N[...,:3]); e=distance_transform_edt(~ok,return_distances=False,return_indices=True)
for k,a in(('C',C),('O',O),('N',N)): Image.fromarray(a[e[0],e[1]]).save(F_(k),compress_level=1)
print('written',round(time.time()-t0))
