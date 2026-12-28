"""python3 zotteln.py Name data.npz game_module : long layered fur on the finished figure, no new export.
Slender solid locks (after modelle/rauk/skripte/pelz.py) grow on neck, shoulders, arms, thighs and calves; each takes its colour from the painted coat right below it,
dark at the root and light at the tip, so spots run on. Writes Name_ZOTT_4096.npz (many, full model) and Name_ZOTT_2048.npz (fewer, wider, for the battle levels); glb.py adds them."""
import sys,os,importlib,numpy as np,fig2glb as f2; from PIL import Image; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from fellfarbe import OUT,log,nrm
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); A=lambda *a:np.array(a,float)
LANG=dict(chest=.095,neck=.12,spine=.075,hips=.075,arm=.10,fore=.085,thigh=.085,shin=.080,foot=.045,tail=.13,hand=0.,claw=0.,toes=0.,head=.07)
FIG=dict(SkullHyena=dict(l=.60,mane=0,kopf=1.08),DunefangWarrior=dict(l=.42,mane=1,kopf=1.06),BladeWolf=dict(l=.74,mane=2,lm=.6,kopf=1.16),TuskThrower=dict(l=.42,mane=0,kopf=1.05),SaltCaller=dict(l=.62,mane=0,kopf=1.08))
AUGE=dict(DunefangWarrior=(1.08,.42),TuskThrower=(1.08,.42),SaltCaller=(1.12,.42),BladeWolf=(1.18,.40),SkullHyena=(1.15,.35))      # size and how far forward, in eye radii
def augen(name,o,mitte):
    fo=f'/root/dune/cache/augenform_{name}.npy'; E=np.load(fo if os.path.exists(fo) else f'/root/dune/cache/augen_{name}.npy'); cx,cy,k=np.load(f'/root/dune/cache/augenbild_{name}.npy'); V,N,U,F=[],[],[],[]; g,vor=AUGE[name]
    for c in E:
        s=np.sign(c[1]); sk=o.get('kopf',1.); r=c[3]*g*sk; m=mitte+(c[:3]-mitte)*sk; d=nrm(A(.86,s*.50,.06)); a=nrm(np.cross(A(0,0,1),d))*s; b=np.cross(d,a)*s; b=b*np.sign(b[2]); a=a*np.sign(a[1]*s)      # a points to the outer corner
        n0=sum(len(v) for v in V); v=[d]; u=[(0,0)]
        for t in(.28,.56,.84,1.12):
            for f in np.arange(16)*np.pi/8: v.append(d*np.cos(t)+(a*np.cos(f)+b*np.sin(f))*np.sin(t)); u.append((np.cos(f)*np.sin(t)/np.sin(1.12),np.sin(f)*np.sin(t)/np.sin(1.12)))
        v=np.array(v); u=np.array(u); fa=[(0,1+i,1+(i+1)%16) for i in range(16)]
        for q in range(3): fa+=[t for i in range(16) for t in((1+q*16+i,17+q*16+i,17+q*16+(i+1)%16),(1+q*16+i,17+q*16+(i+1)%16,1+q*16+(i+1)%16))]
        fa=np.array(fa); fn=np.cross(v[fa[:,1]]-v[fa[:,0]],v[fa[:,2]]-v[fa[:,0]]); fl=(fn*v[fa].mean(1)).sum(1)<0; fa[fl]=fa[fl][:,::-1]
        V.append(m+d*r/g*vor+v*r); N.append(v); U.append(np.c_[cx+u[:,0]*k/2,cy-u[:,1]*k/2]); F.append(fa+n0)
    return [np.concatenate(q) for q in(V,N,U,F)]
def main(name,data,mod):
    g=importlib.import_module(mod); names=list(g.R.names); Hd={n:np.array(g.R.head[n],float) for n in names}; o=FIG[name]
    if max(np.abs(v).max() for v in Hd.values())>20: Hd={k:v/100 for k,v in Hd.items()}
    L,_=f2.read(f'{OUT}/{name}.fig',0); d=np.load(data); P=np.load(f'{OUT}/{name}_P0roh.npy')/100*[1,-1,1]; F=L['F'].reshape(-1,3); ok=np.load(f'{OUT}/{name}_WEG.npy') if os.path.exists(f'{OUT}/{name}_WEG.npy') else np.ones(len(F),bool); N=(L['N']*[1,-1,1]).reshape(-1,3,3); U=L['U'].reshape(-1,3,2)
    pf=f'{OUT}/{name}_P0form.npy'; Pf=np.load(pf)/100*[1,-1,1] if os.path.exists(pf) and os.path.getmtime(pf)>os.path.getmtime(f'{OUT}/{name}_P0roh.npy') else None      # new head shape (kopfform.py)
    _,j=cKDTree(d['v'][::2]).query(P,workers=-1); T=np.median(d['n'][::2][j][F],axis=1).astype(int); C=np.asarray(Image.open(f'{OUT}/T_{name}_C.png').convert('RGB')); S=C.shape[0]; J=L['J'].astype(int); W=L['W']
    if Pf is not None: P=Pf; N=(np.load(f'{OUT}/{name}_N0.npy')*[1,-1,1]).reshape(-1,3,3)
    kopfw=(np.where(W>0,np.isin(J,[names.index(n) for n in names if n in('head','jaw','earL','earR')]),0)*W).sum(1); mitte=Hd['head']+A(-.05,0,-.05); P=P+(P-mitte)*((o.get('kopf',1.)-1)*kopfw)[:,None]; np.save(f'{OUT}/{name}_P0.npy',P*[1,-1,1]*100)      # head a little bigger than sculpted
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); ar=np.linalg.norm(fn,axis=1)/2; mn=nrm(N.sum(1))
    # texture pieces, and many points of the coat with their colour
    key=np.c_[F.reshape(-1),np.round(L['U']*8192)].astype(np.int64); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel().reshape(-1,3); e=np.r_[w[:,:2],w[:,1:]]; _,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(w.max()+1,)*2),False); ch=lab[w[:,0]]
    rg=np.random.default_rng(5)
    def punkte(sel,n):
        t=np.flatnonzero(sel&ok&(ar>0)); t=t[np.searchsorted(np.cumsum(ar[t])/ar[t].sum(),rg.random(n)).clip(0,len(t)-1)]; u=rg.random((n,2)); u=np.where(u.sum(1,keepdims=True)>1,1-u,u); b=np.c_[1-u.sum(1),u]*.94+.02; q=np.einsum('nk,nkj->nj',b,P[F[t]]); uv=np.einsum('nk,nkj->nj',b,U[t]); return t,b,q,uv
    def hell(uv): p=(uv*S).astype(int).clip(0,S-1); return C[p[:,1],p[:,0]].mean(1)
    tb,_,qb,ub=punkte(np.isin(T,[1,2]),1500000); hb=hell(ub); baum=cKDTree(qb)
    gold=None
    if o['mane']==1: tg,_,qg,ug=punkte(T==4,300000); gold=(tg,qg,ug,hell(ug),cKDTree(qg))
    zeug=cKDTree(P[F[(T==0)&ok]].mean(1)); hair=cKDTree(d['a'])
    lang=np.array([next((v for k,v in LANG.items() if n.startswith(k)),0.) for n in names]); arm=np.array([n[:3] in('arm','for') for n in names]); hals=np.array([n in('neck',) for n in names]); kopf=np.array([n in('head','jaw') for n in names]); schw=np.array([n.startswith('tail') for n in names])
    hx=Hd['head']; nase=qb[np.isin(tb,np.flatnonzero(T==2)),0].max()
    for size,n,br,rows,cols in((4096,30000,.0046,6,2),(2048,9500,.0084,5,2)):
        t,b,R,uv=punkte(np.isin(T,[1,2,3]),n*3); k3=lambda M:np.einsum('nk,nkj->nj',b,M); Nn=nrm(np.einsum('nk,nkj->nj',b,N[t])); vi=F[t][np.arange(len(t)),b.argmax(1)]; jj,ww=J[vi],W[vi]; an=lambda m:(np.where(ww>0,m[jj],0)*ww).sum(1)
        le=an(lang)*o['l']; am=an(arm*1.); ha=an(hals*1.); ko=an(kopf*1.); sw=an(schw*1.); x,y,z=R.T
        _,hi=hair.query(R,6,workers=-1); D=nrm(d['d'][hi].sum(1))
        # head: bare face, longer from the cheeks back
        tief=(x-hx[0])/(nase-hx[0]); kl=np.interp(tief,[-.6,-.15,.10,.30],[.15,.105,.055,0.])*(1.35 if o['mane']==2 else .8 if o['mane']==0 else 1.); ohr=T[t]==2; ob=z>max(Hd['earL'][2],Hd['earR'][2])-.015 if 'earL' in Hd else z>9; kl=np.where(ob&(tief>-.25),0,kl); kk=ko>.45; le=np.where(kk,kl,le)
        mw=np.zeros(len(R)) 
        if o['mane']: mw=np.clip(ha*1.4+np.where(kk,st(.12,-.18,tief),0)+an((np.array(names)=='chest')*1.)*st(Hd['neck'][2]-.16,Hd['neck'][2]-.02,z),0,1); le=np.where(mw>0,le+(.215*o.get('lm',1.) if o["mane"]==1 else .17*o.get("lm",1.))*mw*(1-.35*st(.0,-.6,Nn[:,2])),le)
        s=np.sign(y); D=nrm(D+A(0,0,-.40)*(1-kk)[:,None]*(1-.6*mw)[:,None]+mw[:,None]*np.stack([-.9+0*x,.45*Nn[:,1],-.25-.45*np.abs(Nn[:,1])],1)*1.2)
        D=nrm(D+rg.normal(0,.16,D.shape)); D=D-Nn*(D*Nn).sum(1,keepdims=True); gut=np.linalg.norm(D,axis=1)>.2; D=nrm(D); le=le*rg.uniform(.65,1.25,len(le))
        frei=np.ones(len(R),bool)
        for h in(.004,.014,.030): dd,_=zeug.query(R+Nn*h); frei&=dd>.013
        m=gut&frei&(le>.018); idx=np.flatnonzero(m); wahl=rg.random(len(idx))<np.clip(.35+le[idx]*7,0,1); idx=idx[wahl][:n]
        R,Nn,D,le,mw,tt,jj,ww,uv,am=[q[idx] for q in(R,Nn,D,le,mw,t,jj,ww,uv,am)]; n_=len(R)
        for h in(.55,.95): dd,_=zeug.query(R+D*(le*h)[:,None]+Nn*(le*.14)[:,None]); le=np.where(dd<.010,le*.62,le)
        # the lock itself: leaves the body, bends down along it, neighbours run together at the tip
        q=np.linspace(0,1,rows)[None,:,None]; Sx=np.cross(Nn,D); l=le[:,None,None]; mg=(mw>.18)&(o['mane']==1); lift=(np.where(mg,rg.uniform(.10,.30,n_),rg.uniform(.10,.30,n_)+.10*mw))[:,None,None]; Z=R[:,None]-Nn[:,None]*.004+D[:,None]*l*q+Nn[:,None]*l*lift*(1.7*q-1.15*q*q)+Sx[:,None]*l*(rg.normal(0,.16,(n_,1,1))*q*q+rg.normal(0,.035,(n_,1,1))*np.sin(q*6+rg.uniform(0,6,(n_,1,1))))+A(0,0,-1)*l*q*q*np.where(mg,.42,.14)[:,None,None]
        ci=rg.choice(n_,n_//7,False); dd,k=cKDTree(R[ci]).query(R); k=ci[k]; pull=(np.clip(1-dd/(le*.8+.01),0,1)*(rg.random(n_)<np.where(mg,1.,.85)))[:,None,None]; Z=Z+(Z[k]+(R-R[k])[:,None]*(1-.75*q)-Z)*pull*.8*q**1.2
        dd,k=baum.query(Z.reshape(-1,3),workers=-1); nb=mn[tb[k]]; h=((Z.reshape(-1,3)-qb[k])*nb).sum(1); Z=(Z.reshape(-1,3)+nb*(np.where(dd<.04,np.clip(.005+(.004+np.repeat(np.where(mg,.055,0),rows))*np.repeat(rg.random(n_),rows)-h,0,.075),0)*np.tile(np.linspace(0,1,rows)>0,n_))[:,None]).reshape(n_,rows,3)
        pr=np.interp(q[0,:,0],[0,.2,.45,.75,1],[.62,1.,.92,.55,.04]); wd=(br*np.where(mg,1.55,1.)*rg.uniform(.7,1.3,n_)*np.interp(le,[.03,.08,.2],[.65,1.,1.45]))[:,None]*pr[None]; Ta=nrm(np.gradient(Z,axis=1)); X=nrm(np.cross(Nn[:,None]+0*Ta,Ta)); Yv=np.cross(Ta,X); c_=np.linspace(-1,1,cols); V_=np.stack([Z+X*(wd*a)[...,None]+Yv*(wd*(.42*(1-abs(a))))[...,None] for a in c_],2); NN=np.stack([nrm(Nn[:,None]+X*a*.42+0*X+.18*A(0,0,1)) for a in c_],2)
        # colour: points of the same texture piece close to the lock; dark ones at the root, light ones at the tip
        def farbe(tr,tq,uu,hh,rt,ziel):
            K=26; _,k=tr.query(rt,K,workers=-1); own=ch[tq[k]]==ch[tq[k[:,:1]]]; hk=np.where(own,hh[k],np.nan); r=np.argsort(np.where(own,hk,1e9),axis=1); m_=own.sum(1); out=[]
            for f in ziel: i=np.clip((f*(m_-1)).astype(int),0,None); out.append(uu[k[np.arange(len(k)),r[np.arange(len(k)),i]]])
            return np.stack(out,1)
        _,kn=baum.query(R,40,workers=-1); ort=np.median(hb[kn],1); fleck=(ort<np.median(ort)*.80)&(name!='BladeWolf'); print('locks on dark spots',round(float(fleck.mean()),3)); ziel=[np.clip(np.where(fleck,v*.42,v+.08*(name!='BladeWolf'))+rg.normal(0,.10,n_),0,1) for v in np.interp(np.linspace(0,1,rows*cols//cols),[0,.3,.7,1],[.22,.55,.78,.92])]; uvv=np.repeat(farbe(baum,tb,ub,hb,R,ziel)[:,:,None],cols,2)
        if o['mane']==1:      # the mane has its own painted strands: dark root, ochre only at the tip
            cx,cy,k_=np.load(f'/root/dune/cache/mahnebild_{name}.npy'); br_=.16; u0=rg.uniform(-.5+br_/2,.5-br_/2,n_); V0=np.linspace(-.5,.5,rows)[None]*np.ones((n_,1)); mu=np.stack([np.stack([cx+(u0[:,None]+a*br_/2*np.ones(rows)[None])*k_,cy+V0*k_],2) for a in np.linspace(-1,1,cols)],2); uvv=uvv.copy(); uvv[mg]=mu[mg]; print('mane locks',int(mg.sum()))
        a=np.arange(rows-1)[:,None]*cols+np.arange(cols-1)[None]; a=a.ravel(); f=np.r_[np.c_[a,a+cols,a+1],np.c_[a+1,a+cols,a+cols+1]]; fa=(f[None]+(np.arange(n_)*rows*cols)[:,None,None]).reshape(-1,3); V_=V_.reshape(-1,3); NN=NN.reshape(-1,3); fnn=np.cross(V_[fa[:,1]]-V_[fa[:,0]],V_[fa[:,2]]-V_[fa[:,0]]); fl=(fnn*NN[fa].sum(1)).sum(1)<0; fa[fl]=fa[fl][:,::-1]
        aV,aN,aU,aF=augen(name,o,mitte); nv=len(V_); nj=np.zeros((len(aV),J.shape[1]),J.dtype); nj[:,0]=names.index('head'); nw=np.zeros((len(aV),W.shape[1]),W.dtype); nw[:,0]=W.sum(1).max()
        np.savez(f'{OUT}/{name}_ZOTT_{size}.npz',P=(np.r_[V_,aV]*[1,-1,1]*100).astype('f4'),N=(np.r_[NN,aN]*[1,-1,1]).astype('f4'),U=np.r_[uvv.reshape(-1,2),aU].astype('f4'),J=np.r_[np.repeat(jj,rows*cols,0),nj],W=np.r_[np.repeat(ww,rows*cols,0),nw],F=np.r_[fa,aF+nv]); log('locks',size,n_,'triangles',len(fa),'mean length',round(float(le.mean()),3))
    if o['mane']==1:      # the crest falls back and widens towards the shoulders instead of standing like a brush
        P0=P*[1,-1,1]*100; v=np.unique(F[T==4]); X=P[v]; dd,k=baum.query(X,workers=-1); kurz=np.minimum(1,.035/np.maximum(dd,1e-6)*(1+.25*dd/.1)); vorn=755-qb[k][:,0]/.00304; kurz=kurz*np.interp(vorn,[676,705,750,810],[.16,.30,.55,1.])*np.random.default_rng(4).uniform(.8,1.1,4096)[(np.round(qb[k]/.02).astype(int)@np.array([73856093,19349663,83492791]))%4096]; X=qb[k]+(X-qb[k])*kurz[:,None]; h=np.clip(dd*kurz,0,.4); f=h**2/.09; X=X+np.stack([-.85*f,np.sign(X[:,1])*.18*f*(np.abs(X[:,1])>.004)+X[:,1]*1.2*np.clip(h/.2,0,1),-.75*f],1); P0[v]=X*[1,-1,1]*100; np.save(f'{OUT}/{name}_P0.npy',P0); log('crest laid back',len(v),'height',float(np.percentile(h,95)))
    if name=='SkullHyena':      # longer salt crystals, no thicker
        from gesicht import kristall
        q=np.load(f'{OUT}/{name}_P0roh.npy')/100*[1,-1,1]; s_=[p.v for p in g.teile()[1] if p.name=='salz'][0]; dd,_=cKDTree(s_[::5]).query(q,workers=-1); v=np.flatnonzero(dd<.004); v=v[~np.isin(v,np.unique(F[np.isin(T,[1,2,3])]))]; k,t_,r_,_,D_,L_=kristall(q[v]); m=(r_<1.5)&(t_>.05)&(t_<1.2); P1=P.copy(); P1[v[m]]+=D_[m]*(np.clip(t_[m],0,1)*L_[m]*.42)[:,None]; np.save(f'{OUT}/{name}_P0.npy',P1*[1,-1,1]*100); log('crystals drawn out',int(m.sum()))
if __name__=='__main__': main(*sys.argv[1:4])
