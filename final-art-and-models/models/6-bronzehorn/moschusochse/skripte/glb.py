"""python glb.py OUT.glb SIZE KIND(game|full) : low solids + game wool + textures -> skinned GLB, 36 flat joints b0..b35, team mask in the colour texture's alpha."""
import sys,os,io,json,struct,pickle,numpy as np,bpy; from base import *; import look,weights as wt,gear as ge,coat
from PIL import Image
sys.path.insert(0,'/root/w/mov')
TENT='tent' in os.environ.get('PKL',''); RAM='ram' in os.environ.get('PKL',''); SC=1.75 if RAM else 2.0 if TENT else 1.0; BARE='BARE' in os.environ; PRE=os.environ.get('PRE','/root/w/')
#        solids share, wool: patch -> (locks, points along, prongs, wider), cloth columns x rows
LEVELS=dict(
 full=dict(solid=1.0,cloth=(150,40),wool=dict(mane=(5200,12,2,1.4),crest=(420,12,2,1.4),skirt=(1900,9,2,1.5),body=(3700,7,2,1.6),legF=(620,6,2,1.5),legH=(420,6,2,1.5),face=(5200,5,1,1.35),ear=(60,5,1,1.3),fringe=(900,6,2,1.45),pelt=(1500,6,2,1.35))),
 near=dict(solid=.78,cloth=(76,14),flat=1,wool=dict(back=(2700,6,1,1.25),mane=(4700,8,1,.74),crest=(1000,8,1,.78),skirt=(700,6,1,1.4),body=(1050,5,1,1.5),legF=(230,5,1,1.35),legH=(170,5,1,1.35),face=(560,4,1,2.0),ear=(22,4,1,1.5),fringe=(720,5,1,1.3),pelt=(620,5,1,1.25))),
 mid=dict(solid=.30,cloth=(44,9),flat=1,wool=dict(back=(900,4,1,2.0),mane=(1700,6,1,1.25),crest=(200,6,1,1.3),skirt=(270,5,1,2.2),body=(560,4,1,2.2),legF=(90,4,1,2.0),legH=(64,4,1,2.0),face=(150,3,1,3.3),ear=(8,3,1,2.2),fringe=(260,4,1,1.7),pelt=(330,4,1,1.85))),
 far=dict(solid=.10,cloth=(18,5),flat=1,wool=dict(back=(200,3,1,3.6),mane=(420,5,1,2.4),crest=(40,5,1,2.4),skirt=(90,4,1,3.6),body=(150,3,1,3.8),legF=(24,3,1,3.6),legH=(18,3,1,3.6),fringe=(90,3,1,2.8),pelt=(90,3,1,3.0))))
TENTL=dict(
 full=dict(solid=1.0,wool=dict(skirt=(1900,9,2,1.5),mane=(5200,12,2,1.4),crest=(420,12,2,1.4),body=(3900,7,2,1.6),legF=(700,6,2,1.5),legH=(700,6,2,1.5),face=(4200,5,1,1.35),ear=(60,5,1,1.3),tail=(160,7,2,1.6),fringe=(3000,5,1,1.4))),
 near=dict(solid=1.0,flat=1,wool=dict(skirt=(700,6,1,1.4),mane=(4600,8,1,.76),crest=(700,8,1,.78),body=(1500,5,1,1.45),legF=(300,5,1,1.4),legH=(300,5,1,1.4),face=(500,4,1,2.0),ear=(22,4,1,1.5),tail=(70,6,1,1.9),fringe=(1500,5,1,1.7))),
 mid=dict(solid=.42,flat=1,wool=dict(skirt=(240,4,1,2.2),mane=(1700,6,1,1.25),crest=(200,6,1,1.3),body=(620,4,1,2.2),legF=(110,4,1,2.1),legH=(110,4,1,2.1),face=(130,3,1,3.4),ear=(8,3,1,2.2),tail=(28,4,1,2.8),fringe=(520,3,1,2.6))),
 far=dict(solid=.15,flat=1,wool=dict(skirt=(70,3,1,3.8),mane=(420,4,1,2.4),crest=(40,4,1,2.4),body=(190,3,1,3.8),legF=(28,3,1,3.6),legH=(28,3,1,3.6),tail=(9,3,1,4.6),fringe=(160,3,1,4.2))))
if RAM:
    for k_,n_ in dict(full=(4200,6,2,1.4),near=(1500,5,1,1.35),mid=(520,4,1,2.0),far=(150,3,1,3.4)).items(): TENTL[k_]['wool']['fringe']=n_
from scipy.ndimage import gaussian_filter1d,gaussian_filter
def anorm(v,f):
    p=v[f]; n=np.zeros_like(v); fn=nrm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    for i in range(3):
        a=nrm(p[:,(i+1)%3]-p[:,i]); b=nrm(p[:,(i+2)%3]-p[:,i]); w=np.arccos(np.clip((a*b).sum(1),-1,1))
        for k in range(3): n[:,k]+=np.bincount(f[:,i],fn[:,k]*w,len(v))
    return nrm(n)
def spreadpick(P,n,rg):
    """evenly spread choice of n points"""
    if n>=len(P): return np.arange(len(P))
    i=rg.permutation(len(P))[:min(len(P),n*9)]; Q=P[i]; r=np.linalg.norm(np.ptp(Q,0))/2; lo,hi=0,r; best=None
    for _ in range(13):
        m=(lo+hi)/2; t=cKDTree(Q); free=np.ones(len(Q),bool); keep=[]
        nb=t.query_ball_point(Q,m)
        for k in range(len(Q)):
            if free[k]: keep.append(k); free[nb[k]]=False
        if len(keep)>=n: lo=m; best=keep
        else: hi=m
    return i[np.asarray(best if best is not None else np.arange(n))[:int(n*1.03)]]
CLUMP=dict(mane=(.090,.34,.016),crest=(.090,.30,.010),body=(.13,.72,.014),skirt=(.13,.72,.012))
def clump(n,G,N,W,col,rg):
    """neighbouring locks run together into long strands: pale in the middle, brown and lower where two strands meet"""
    sp,pull,up=CLUMP[n]; k=G.shape[1]; o=rg.permutation(len(G)); ld=[]; T0=nrm(G[:,k//2]-G[:,0]); on=np.ones(len(G),bool); t=cKDTree(G[:,0])
    q=lambda a,b:(lambda d,al:np.sqrt(np.maximum((d**2).sum(-1)-al**2,0)+(al*.42)**2))(G[a,0]-G[b,0],((G[a,0]-G[b,0])*T0[b]).sum(-1))
    for a in o:
        if on[a]: ld.append(a); nb=np.array(t.query_ball_point(G[a,0],sp*2.4)); on[nb[q(nb,a)<sp]]=False
    ld=np.array(ld); c=min(14,len(ld)); _,j=cKDTree(G[ld,0]).query(G[:,0],k=c); d=np.stack([q(np.arange(len(G)),ld[j[:,m]]) for m in range(c)],1); s=np.argsort(d,1); d=np.take_along_axis(d,s,1); j=np.take_along_axis(j,s,1); e=d[:,0]/np.maximum(d[:,1],1e-6); L=ld[j[:,0]]; tt=np.linspace(0,1,k)[None,:,None]; w=pull*tt**.9*(d[:,0]<sp*1.6)[:,None,None]*(1-.85*np.clip((N[:,2]-.55)/.30,0,1))[:,None,None]     # on the crown strands stay put, else the back shows
    lead=G[L]+(G[:,:1]-G[L][:,:1])*(.30-.12*tt); G=G*(1-w)+lead*w; G=G+N[:,None]*(up*(1.-1.7*e))[:,None,None]*np.sin(np.pi*np.clip(tt*.95+.05,0,1))**.7
    x=np.clip(np.interp(e+rg.normal(0,.09,len(e)),[0,.35,.62,.85,1],[0,1.3,3.0,5.0,6.2])+.95*rg.normal(0,1,len(e)),0,6); base=np.where(np.asarray(col)>=7,7,0); return G,W*(1.12-.25*e),(base+np.round(x)).astype(int)
def locks(g,spec,rg,flat=0):
    n,K,pr,wide=spec; i=spreadpick(g['G'][:,0],n,rg); G=g['G'][i]; Nn=g['N'][i]; W=np.asarray(g['w'])[i]*wide; col=np.asarray(g['col'])[i]
    if g['n'] in ('fringe','pelt'): col=np.where(col<7,np.round(col*.62),col).astype(int)
    if g['n'] in CLUMP and K>=4: G,W,col=clump(g['n'],G,Nn,W,col,rg)
    k0=G.shape[1]; t=np.linspace(0,1,K); tt=t*(k0-1); a=np.minimum(tt.astype(int),k0-2); fr=(tt-a)[None,:,None]; G=G[:,a]*(1-fr)+G[:,a+1]*fr
    if flat: G=gaussian_filter1d(G,.45,axis=1,mode='nearest')
    if g['n'] in ('mane','crest','back'):    # soft curl, neighbours in step; then never under the skin shell
        s=nrm(np.cross(np.gradient(G,axis=1),Nn[:,None])+1e-6); le=np.linalg.norm(np.diff(G,axis=1),axis=-1).sum(1); P0=G[:,0]; ph=3.2*noise(P0,5.,71)+.35*rg.normal(0,1,len(G)); G=G+s*(np.minimum(.010,le*.04)[:,None]*np.sin(ph[:,None]+2*np.pi*le[:,None]/.23*t[None])*np.clip(t*3,0,1)[None])[...,None]
        tg=np.interp(t,[0,.25,1],[-.012,.034,.046])[None]*(1+.45*noise(P0,9.,33))[:,None]
        G=gaussian_filter1d(G,.75,axis=1,mode='nearest')
        for _ in range(3): pq=G.reshape(-1,3); d_=np.maximum(tg-VT.at(pq).reshape(tg.shape[0],K),0); G=G+VT.grad(pq).reshape(len(G),K,3)*d_[...,None]
    T=nrm(np.gradient(G,axis=1)); s=nrm(np.cross(T,Nn[:,None])+1e-6); up=np.cross(s,T); up*=np.sign((up*Nn[:,None]).sum(-1,keepdims=True)+1e-9); s=np.cross(T,up); V=[];Fc=[];UV=[];NO=[];R=[]; off=0; prof=np.interp(t,[0,.2,.45,.7,.88,1],[.75,1,.86,.56,.28,0])
    for j in range(pr):
        c=(j-(pr-1)/2)*.62; L=1-(.28*rg.random(len(i)) if pr>1 else 0*rg.random(len(i))); g2=G[:,:1]+(G-G[:,:1])*np.asarray(L)[:,None,None] if pr>1 else G; hw=W[:,None]*.5*prof[None]*(1/pr**.6); ce=g2+s*(c*W*1.)[:,None,None]*(.5+.6*t)[None,:,None]+up*(W*rg.uniform(-.08,.16,len(i)))[:,None,None]*t[None,:,None]
        ring=np.stack([ce[:,:-1]-s[:,:-1]*hw[:,:-1,None],ce[:,:-1]+up[:,:-1]*hw[:,:-1,None]*.42,ce[:,:-1]+s[:,:-1]*hw[:,:-1,None]],2).reshape(len(i),-1,3); v=np.concatenate([ring,ce[:,-1:]],1); m=v.shape[1]
        nb=nrm(Nn+T[:,0]*.19); own=np.stack([up[:,:-1]*.8-s[:,:-1]*.75,up[:,:-1],up[:,:-1]*.8+s[:,:-1]*.75],2).reshape(len(i),-1,3); own=np.concatenate([own,up[:,-1:]],1); no=nrm(nb[:,None]*(.50 if g['n'] in CLUMP else .62)+nrm(own)*(.66 if g['n'] in CLUMP else .50))
        u0=(col+.5)/16; hu=(.46/16)*np.clip(prof[:-1],.3,1); U=np.stack([u0[:,None]-hu,np.repeat(u0[:,None],K-1,1),u0[:,None]+hu],2).reshape(len(i),-1); U=np.c_[U,u0]; vv=np.r_[np.repeat(t[:-1],3),1.]; uv=np.dstack([U*.25,np.tile((1-(.004+.99*vv))*.371+.377,(len(i),1))])
        if flat:   # two points across; the ridge lives in the normals
            keep=np.r_[np.arange(m)[:-1][np.arange(m-1)%3!=1],m-1]; v,uv,no=v[:,keep],uv[:,keep],no[:,keep]; m=len(keep)
        f=[]
        if flat:
            for q in range(K-2): p=q*2; f+=[[p,p+1,p+3],[p,p+3,p+2]]
            p=(K-2)*2; f+=[[p,p+1,p+2]]
        else:
          for q in range(K-2):
            for x in (0,1): p=q*3+x; f+=[[p,p+1,p+4],[p,p+4,p+3]]
          p=(K-2)*3; f+=[[p,p+1,p+3],[p+1,p+2,p+3]]
        f=np.array(f); f=(np.arange(len(i))[:,None,None]*m+f[None]).reshape(-1,3)+off; V.append(v.reshape(-1,3)); UV.append(uv.reshape(-1,2)); NO.append(no.reshape(-1,3)); Fc.append(f); R.append(np.repeat(np.arange(len(i)),m)); off+=len(i)*m
    v,f,uv,no,r=map(np.concatenate,(V,Fc,UV,NO,R)); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); bad=(c*no[f].sum(1)).sum(1)<0; f[bad]=f[bad][:,::-1]; 
    if g['n'] in ('mane','crest','back'): return v,f,uv,no,wt.weigh(v,g['b'])      # point by point, so the wool follows the coat when the neck moves
    w=wt.weigh(G[:,0],g['b']); return v,f,uv,no,w[r]
def clothmesh(cl,cols,rows):
    R,S,P,hem=cl['G'],cl['S'],cl['P'],cl['hemS'][:,0]; n=len(P); i=np.unique(np.round(np.linspace(1,n-2,cols)).astype(int)); pm=P.max(); hem=np.array([hem[max(0,a-3):a+4].mean() for a in i]); t=np.linspace(0,1,rows)**.9; V=[];U=[]
    for a,h in zip(i,hem):
        s=t*h; V.append(np.stack([np.interp(s,S,R[a,:,k]) for k in range(3)],1)); U.append(np.c_[(P[a]+pm)/(2*pm)*.5875*np.ones(rows),1-s/(ge.SMAX-.004)*.25])
    v=np.concatenate(V); u=np.concatenate(U); a,b=np.meshgrid(np.arange(len(i)-1),np.arange(rows-1),indexing='ij'); q=(a*rows+b).ravel(); f=np.r_[np.c_[q,q+1,q+rows+1],np.c_[q,q+rows+1,q+rows]]; no=anorm(v,f); 
    if (no*(v-[-.35,0,1.])).sum()<0: f=f[:,::-1]; no=-no
    no=nrm(no-np.array([0,0,.30])*(1-np.abs(no[:,2:])**2)); return v,f,u,no,wt.weigh(v,'cloth')
def onblanket(V,W,nm):
    """what lies on the ram ox's cloth moves with the cloth, not with the trunk below it; the hanging ambers sit a little further out"""
    t=np.clip((V[:,2]-.80)/.25,0,1)*(V[:,0]<.1); t=(t*t*(3-2*t))[:,None] if nm=='strap' else (V[:,:1]<.1)*1.; V=V.copy()
    if nm in ('amber','cap','hook'): V[:,1]+=np.sign(V[:,1])*.03*(V[:,0]<.1)
    return V,W*(1-t)+wt.weigh(V,'cloth')*t
FLOOR=dict(cape=260,plate=40,tip=30,plank=12,rail=120,beam=16,post=6,lash=20,wall=90,roof=260,dome=60,pole=12,banner=36,hem=8,tassel=8,pennant=20,chestrope=50,buckle=12,wrap=60,gem=16,eye=60,brow=160,horn=170,hoof=22,amber=16,cap=12,hook=8,stud=4,ring=10,rope=24,ear=16,saddle=60,cantle=16,strap=40)
def solids(L,share):
    out=[]; v,f,uv=L['v'],L['f'],L['uv']
    for k,(nm,b,mir) in enumerate(L['meta']):
        if share<.2 and nm in ('hook','stud','ring','lid','lash','hem'): continue
        m=L['part']==k; F_=f[m]; U=uv[m]; use=np.unique(F_); mp=np.full(len(v),-1); mp[use]=np.arange(len(use)); F_=mp[F_]; V=v[use]; s=share; 
        if nm in ('shell','wcoat','bcoat'): s=share*(.8 if share<.9 else 1)
        if nm in ('horn','brow','eye') and share<.9: s=min(1,share*1.25)
        if nm=='rope' and share<.9: s=share*.7
        want=max(int(len(F_)*s),min(FLOOR.get(nm,30),len(F_)))
        if want<len(F_)*.97:
            look.clear(); me=look.me_('d',V,F_); l=me.uv_layers.new(name='u'); l.uv.foreach_set('vector',U.reshape(-1,2).astype('f').ravel()); o=look.ob(me); d=o.modifiers.new('d','DECIMATE'); d.ratio=want/len(F_); d.use_collapse_triangulate=True; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); n=len(e.loop_triangles); lt=np.empty(n*3,'i'); e.loop_triangles.foreach_get('loops',lt); lv=np.empty(len(e.loops),'i'); e.loops.foreach_get('vertex_index',lv); uu=np.empty(len(e.loops)*2,'f'); e.uv_layers[0].uv.foreach_get('vector',uu); V=np.empty(len(e.vertices)*3,'f'); e.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); F_=lv[lt].reshape(-1,3); U=uu.reshape(-1,2)[lt].reshape(-1,3,2)
        if nm in ('wcoat','bcoat'): V=V-anorm(V,F_)*.012
        if nm=='beam': m_=(V[:,0]>.05)&(np.abs(V[:,1])>.57); V=V.copy(); V[m_,1]=np.sign(V[m_,1])*.57     # front floor beam came through the small banner
        no=anorm(V,F_); no=nrm(no-[0,0,.34]) if nm=='banner' else no; W=wt.weigh(V,'sattel' if nm in ('saddle','cantle') else b); V,W=onblanket(V,W,nm) if RAM and b=='torso' and nm in ('strap','buckle','amber','cap','hook','stud','ring') else (V,W); fl=F_.ravel(); key=np.c_[fl,np.round(U.reshape(-1,2)*16384)].astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); q=fl[first]; a=(V[q],inv.ravel().reshape(-1,3),U.reshape(-1,2)[first],no[q],W[q]); out.append(a)
        if mir: B2=b[:-1]+'R' if b[-1]=='L' else b; out.append((a[0]*[1,-1,1],a[1][:,::-1],a[2],a[3]*[1,-1,1],wt.weigh(a[0]*[1,-1,1],B2)))
    return out
def level(O,L,name,rg):
    q=(TENTL if TENT else LEVELS)[name]; A=solids(L,q['solid']); s=sum(len(a[1]) for a in A); c=0; w=0
    if not TENT and not BARE: A.append(clothmesh(O['cloth'],*q['cloth'])); c=len(A[-1][1])
    for g in O['wool']:
        if g['n'] in q['wool'] and not (BARE and g['n'] in ('pelt','fringe')):      # BARE: without blanket, its fur strip and hem
            sp=q['wool'][g['n']]
            if g['n'] in ('pelt','fringe'): tot=sum(len(h['G']) for h in O['wool'] if h['n']==g['n']); sp=(max(4,int(sp[0]*len(g['G'])/tot)),*sp[1:])
            r=locks(g,sp,rg,q.get('flat',0)); w+=len(r[1]); A.append(r)
    if TENT and not RAM and name!='far':     # the archers stand in the platform's own corner of the picture
        for v,f,u,no in pickle.load(open('/root/w/archer.pkl','rb'))['m']: A.append((v,f,np.c_[u[:,0]*.25,1-u[:,1]*.25],no,wt.weigh(v,'sattel')))
    o=0; F_=[]
    for a in A: F_.append(a[1]+o); o+=len(a[0])
    print(name,'solids',s,'cloth',c,'wool',w,'all',s+c+w,'points',o,flush=True); return [np.concatenate([a[i] for a in A]) if i!=1 else np.concatenate(F_) for i in range(5)]
def joints():
    if TENT: J=json.load(open('/root/w/mov/out/tentox36.json')); return np.array(J['rest'])
    from masse import SPECIES; from tmotion import Beast; b=Beast('ox'); from tmotion import NAMES
    assert list(NAMES)==wt.NAMES[:35],NAMES; H=np.array([b.h(n) for n in NAMES]); return np.r_[H,ge.SEAT[None]]
WLEV=.152 if RAM else .172; WCOL=(1.42,1.24,1.06,.86,.64,.44,.30)
def gamelight(T):
    """the game's sun is about twice as strong as the studio: cream wool, horn and cloth bands are painted darker so that strands stay visible"""
    C=T['C'].copy(); S=C.shape[0]; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); sr=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055); a=slice(S-int(S*.75),S); cr=C[a,:int(S*7/64)]; L=lin(cr); Y=L.mean(-1,keepdims=True); nr,nc=Y.shape[:2]; tt=((np.arange(nr)+.5)/nr)[:,None,None]; k_=((np.arange(nc)+.5)/nc*7).astype(int)[None,:,None]; lev=np.array(WCOL)[k_]*(.30+.70*st(.03,.42,tt))*(.92+.22*st(.6,1.,tt)); hue=np.clip(lev,.12,1.)**.22; rs_=np.random.default_rng(9); sx=(np.arange(nc)+.5)/nc*7*5.6; ph=.22*np.sin(tt[...,0]*7+np.floor(sx/5.6)[None]*2.1)+.10*np.sin(tt[...,0]*19+sx[None]*.6); q0=sx[None]+ph*1.6; hs=rs_.random(64); i0=np.floor(q0).astype(int); f0=q0-i0; streak=((.36+.90*np.sqrt(np.clip(1-(2*f0-1)**2,0,1)))*(.68+.62*hs[i0%64]))[...,None]; fine=(Y/np.maximum(gaussian_filter1d(Y,S/256,axis=1),1e-5)); L=np.concatenate([1.48*lev,.895*lev*hue,.42*lev*hue**2.2],-1)*WLEV*np.clip(fine,.35,1.7)**1.5*streak; C[a,:int(S*7/64)]=sr(np.clip(L,0,1))
    dk=C[a,int(S*7/64):S//4]; C[a,int(S*7/64):S//4]=sr(np.clip(lin(dk)*[1.25,1.0,.72],0,1)); r=C[a,S//4:]; L=lin(r); Y=L.mean(-1,keepdims=True); cw_=(st(.14,.30,Y)*(1-st(.05,.3,T['T'][a,S//4:]))[...,None]*(1-st(.1,.4,T['O'][a,S//4:,2]))[...,None]*(L[...,:1]<L[...,2:]*2.6)); L=L*(1-.58*st(.13,.42,Y)); L=L*(1-.75*cw_)+L.mean(-1,keepdims=True)*np.array([1.36,.97,.66])*.54*.75*cw_; C[a,S//4:]=sr(L); r=C[:S//4,S//4*TENT:]; L=lin(r); Y=L.mean(-1,keepdims=True); C[:S//4,S//4*TENT:]=sr(L*(1-.55*st(.12,.40,Y)*(1. if TENT else (np.arange(S)[None,:,None]>=S*.5875)))); O_=T['O'].copy(); O_[...,0]=.34+.66*O_[...,0]; q_=O_[a,:int(S*7/64),0]; O_[a,:int(S*7/64),0]=np.clip(np.array([1,1,.97,.88,.70,.52,.42])[k_[...,0]]*(.45+.55*st(.02,.36,tt[...,0])),0,1); return dict(C=C.astype(F),O=O_,N=T['N'],T=T['T'])
def crownpaint(T,L):
    """the baked skin under the parting is dark where the locks part: painted wool-coloured"""
    from PIL import ImageDraw
    S=T['C'].shape[0]; k=[i for i,m in enumerate(L['meta']) if m[0]=='shell']; c=L['v'][L['f']].mean(1); hk=[i for i,m in enumerate(L['meta']) if m[0]=='headskin']; top=((c[:,0]>.25)&(np.abs(c[:,1])<.36)&(c[:,2]>1.42)&np.isin(L['part'],k))|((c[:,0]<1.06)&(c[:,2]>1.52)&np.isin(L['part'],hk)) if TENT else (np.abs(c[:,0]-.55)<.44)&(np.abs(c[:,1])<.32)&(c[:,2]>1.52)&np.isin(L['part'],k); im=Image.new('L',(S,S)); d=ImageDraw.Draw(im)
    for q in L['uv'][top]: d.polygon([(float(a*S),float((1-b)*S)) for a,b in q],fill=255,outline=255)
    m=gaussian_filter(np.asarray(im,float)/255,S/700)[...,None]; C=T['C'].copy(); sel=m[...,0]>.5; print('crown',int(top.sum()),int(sel.sum()))
    if sel.any(): Y=C.mean(-1); hi=np.median(C[sel&(Y>=np.percentile(Y[sel],60))],0); lift=np.maximum(C,hi*(.82+.25*(Y/np.maximum(gaussian_filter(Y,S/200),1e-3)-.6))[...,None]); C=C*(1-m)+lift*m; O=T['O'].copy(); O[...,0]=np.maximum(O[...,0],m[...,0]*.85); T=dict(T,C=C.astype(F),O=O)
    ek=[i for i,m_ in enumerate(L['meta']) if m_[0]=='eye']; im=Image.new('L',(S,S)); d=ImageDraw.Draw(im)
    for q in L['uv'][np.isin(L['part'],ek)]: d.polygon([(float(a*S),float((1-b)*S)) for a,b in q],fill=255,outline=255)
    m=np.asarray(im)>0; C=T['C'].copy(); C[m]=np.clip(C[m]*1.75,0,1); O=T['O'].copy(); O[...,0][m]=1; T=dict(T,C=C,O=O)     # eyes stay readable in the shade of the brow
    N=T['N'].copy(); N[N[...,2]<.52]=(.5,.5,1); return dict(T,N=N)
def tone(T,L):
    """after the light step: darker browner face and legs, banners in clear red"""
    from PIL import ImageDraw
    S=T['C'].shape[0]; C=T['C'].copy(); lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); sr=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055)
    def mask(names):
        im=Image.new('L',(S,S)); d=ImageDraw.Draw(im); [d.polygon([(float(a*S),float((1-b)*S)) for a,b in q],fill=255,outline=255) for q in L['uv'][np.isin(L['part'],[i for i,m in enumerate(L['meta']) if m[0] in names])]]; return np.asarray(im)>0
    for n,k in ((('headskin','legshell','ear'),(.95,.72,.52)),(('banner',),(1.35,1.25,1.15))): m=mask(n)&(T['T']<.5); C[m]=sr(np.clip(lin(C[m])*k,0,1))
    m=mask(('banner',))&(T['T']>.5); C[m]=sr(np.clip(lin(C[m])*BAN,0,1)); O=T['O'].copy(); m=mask(('banner',)); O[m,0]=np.maximum(O[m,0],.86)
    m=mask(('shell','skin'))&(T['T']<.5); l=lin(C[m]); Y=l.mean(-1,keepdims=True); k=np.clip((Y-.06)/.08,0,1); C[m]=sr(l*(1-k)+k*np.array([.135,.082,.040])); O[m,0]=np.minimum(O[m,0],.55)      # skin between strands: warm brown
    if TENT:      # greyish green cream of fringes, bands and rims becomes warm fleece
        l=lin(C[...,:3]); mx=l.max(-1); mn=l.min(-1); m=(T['T']<.5)&(mx>.10)&((mx-mn)/np.maximum(mx,1e-6)<.36)&(l[...,1]>.84*l[...,0]); m&=~mask(('buckle','dome','horn','headskin','legshell','ear','brow')); Y=l[m].mean(-1,keepdims=True); C[m]=sr(np.clip(Y*np.array([1.50,.98,.56])*1.10,0,1))
    if RAM:      # old dark bronze: polished it burns out to pale yellow in the evening sun
        m=mask(('brow','plate','wrap','tip','buckle','stud','cap','hook')); l=lin(C[m]); Y=l.mean(-1,keepdims=True); med=np.median(Y); C[m]=sr(np.clip(med*(Y/med)**1.35*np.array([1.70,.90,.32])*BRO,0,1)); O[m,1]=np.clip(O[m,1]+.22,.70,.92); O[m,2]=np.minimum(O[m,2],.50); m=mask(('brow','wrap','tip')); C[m]=sr(np.clip(lin(C[m])*np.array([1.75,1.60,1.25]),0,1))      # the face is mostly in its own shade
        m=mask(('horn',)); C[m]=sr(lin(C[m])*[.80,.74,.66])
    return dict(T,C=C,O=O)
BRO=float(os.environ.get('BRO','.44'))
BAN=1.35; RCOL=(.29 if RAM else .40)*np.array([1.45,.86,.66])
def write(out,levels,T,size,q=90):
    cv=lambda a:a[:,[1,2,0]]*SC; H=cv(joints()); bin_=bytearray(); views=[]; acc=[]
    def view(raw,t=None):
        while len(bin_)%4: bin_.append(0)
        views.append({'buffer':0,'byteOffset':len(bin_),'byteLength':len(raw),**({'target':t} if t else {})}); bin_.extend(raw); return len(views)-1
    def ac(a,ty,co,t=None,mm=False): acc.append({'bufferView':view(a.tobytes(),t),'componentType':co,'count':len(a),'type':ty,**({'min':a.min(0).tolist(),'max':a.max(0).tolist()} if mm else {})}); return len(acc)-1
    ms=[]
    for n,(v,f,uv,no,W) in enumerate(levels):
        j,w=wt.top3(W); at={'POSITION':ac(cv(v).astype('<f4'),'VEC3',5126,34962,True),'NORMAL':ac(nrm(no)[:,[1,2,0]].astype('<f4'),'VEC3',5126,34962),'TEXCOORD_0':ac(np.c_[uv[:,0],1-uv[:,1]].astype('<f4'),'VEC2',5126,34962),'JOINTS_0':ac(np.c_[j,0*j[:,:1]].astype(np.uint8),'VEC4',5121,34962),'WEIGHTS_0':ac(np.c_[w,0*w[:,:1]].astype('<f4'),'VEC4',5126,34962)}; ms.append({'name':f'LOD{n}','primitives':[{'attributes':at,'indices':ac(f.astype('<u4').ravel(),'SCALAR',5125,34963),'material':0}]})
    images=[]; S=T['C'].shape[0]; rs=lambda a:np.dstack([np.asarray(Image.fromarray(a[...,k].astype(F)).resize((size,size),Image.BOX)) for k in range(a.shape[2])]) if S!=size else a; u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
    def img(a,nm,ql): b=io.BytesIO(); Image.fromarray(a).save(b,'WEBP',quality=ql,method=4,exact=True); images.append({'name':nm,'mimeType':'image/webp','bufferView':view(b.getvalue())})
    L_=pickle.load(open(PRE+'low.pkl','rb')); T=gamelight(T); lc=T['C']; lc=np.where(lc<=.04045,lc/12.92,((lc+.055)/1.055)**2.4)
    if 1: tt=T['T'].copy(); tt[tt>.5]=1.; T=dict(T,T=tt)
    if TENT: y_=lc@np.array([.3,.59,.11]); on=T['T']>.5; k_=st(.4,.8,T['T'])[...,None]; lc=lc*(1-k_)+np.clip(y_/np.median(y_[on]),.6,1.6)[...,None]*RCOL*k_
    T=dict(T,C=np.where(lc<=.0031308,lc*12.92,1.055*np.maximum(lc,1e-8)**(1/2.4)-.055)); T=tone(T,L_)
    if TENT and not RAM:
        AR=pickle.load(open('/root/w/archer.pkl','rb')); T={k:x.copy() for k,x in T.items()}; h_=S//4; z_=lambda a:np.dstack([np.asarray(Image.fromarray(a[...,i].astype(F)).resize((h_,h_),Image.BILINEAR)) for i in range(a.shape[2])])
        T['C'][:h_,:h_]=z_(AR['C']); T['O'][:h_,:h_]=z_(AR['O']); T['N'][:h_,:h_]=z_(AR['N']); T['T'][:h_,:h_]=z_(AR['T'][...,None]).reshape(h_,h_)
    q_=slice(S//4,S); n_=S//4; h_=S-S//4; hh=h_//2      # strips squeezed to half their length, the freed corner holds the wool coat of the hump
    T={k:x.copy() for k,x in T.items()}
    for k in ('C','O','N','T'): x=T[k][q_,:n_]; T[k][S//4:S//4+hh,:n_]=(x[0::2]+x[1::2])/2
    T=coat.paint(T,LL,OO,S)
    tm=rs(T['T'][...,None]); tm=tm if tm.ndim==3 else tm[...,None]; N=nrm(rs(T['N'])*2-1)*.5+.5
    img(u8(np.dstack([rs(T['C']),tm])),'base',q); img(u8(N),'normal',q); img(u8(rs(T['O'])),'orm',q-4)
    # the ambers glow: a small picture of their own, brighter towards the thin lower end and the rim, dark where something is enclosed
    from PIL import ImageDraw
    gs=1024 if TENT and not RAM else 512; im=Image.new('L',(gs*2,gs*2)); d=ImageDraw.Draw(im); L_=pickle.load(open(PRE+'low.pkl','rb')); k=[i for i,m in enumerate(L_['meta']) if m[0]=='amber']
    for q in L_['uv'][np.isin(L_['part'],k)]: d.polygon([(float(a*gs*2),float((1-b)*gs*2)) for a,b in q],fill=255,outline=255)
    a=np.asarray(im.resize((gs,gs),Image.BOX),float)/255; c0=np.asarray(Image.fromarray((np.clip(T['C'],0,1)*255).astype(np.uint8)).resize((gs,gs),Image.BOX),float)/255; li=np.where(c0<=.04045,c0/12.92,((c0+.055)/1.055)**2.4); from scipy.ndimage import distance_transform_edt as _dt; in_=a>.92; lum=li.max(-1); p5,p95=np.percentile(lum[in_],[6,94]); lum=.22+.93*np.clip((lum-p5)/(p95-p5),0,1); jj=_dt(~in_,return_distances=False,return_indices=True); lum=lum[jj[0],jj[1]]; a=(_dt(~(a>.05))<(1.1 if TENT else 2.5))*1.; e=np.dstack([a*np.clip(lum,0,1.15)**2.3*x for x in (.24,.082,.004)]); ie=Image.new('L',(gs,gs)); de=ImageDraw.Draw(ie); [de.polygon([(float(a_*gs),float((1-b_)*gs)) for a_,b_ in q],fill=255,outline=255) for q in L_['uv'][np.isin(L_['part'],[i for i,m in enumerate(L_['meta']) if m[0]=='eye'])]]; e=e+li*(np.asarray(ie)>0)[...,None]*.30; img(u8(np.where(e<=.0031308,e*12.92,1.055*np.maximum(e,1e-8)**(1/2.4)-.055)),'emissive',88)
    tex=[{'sampler':0,'extensions':{'EXT_texture_webp':{'source':i}}} for i in range(4)]; mat={'name':'BH_RamOx' if RAM else 'BH_TentOx' if TENT else 'BH_Ox','extras':{'baseColorAlpha':'teamMask'},'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'emissiveTexture':{'index':3},'emissiveFactor':[1,1,1],'normalTexture':{'index':1},'occlusionTexture':{'index':2}}
    nb=len(H); I=np.tile(np.eye(4),(nb,1,1)); I[:,:3,3]=-H; ibm=ac(I.transpose(0,2,1).reshape(nb,16).astype('<f4'),'MAT4',5126); nodes=[{'name':f'b{i}','extras':{'joint':wt.NAMES[i]},'translation':H[i].tolist()} for i in range(nb)]; mn=[{'name':m['name'],'mesh':i,'skin':0} for i,m in enumerate(ms)]
    js={'asset':{'version':'2.0','generator':'ox'},'scene':0,'scenes':[{'nodes':list(range(nb+len(mn)))}],'nodes':nodes+mn,'meshes':ms,'skins':[{'joints':list(range(nb)),'inverseBindMatrices':ibm}],'materials':[mat],'textures':tex,'samplers':[{'magFilter':9729,'minFilter':9987}],'images':images,'accessors':acc,'bufferViews':views,'extensionsUsed':['EXT_texture_webp'],'extensionsRequired':['EXT_texture_webp']}
    while len(bin_)%4: bin_.append(0)
    js['buffers']=[{'byteLength':len(bin_)}]; J=json.dumps(js,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x004E4942)+bytes(bin_)); print(out,round((28+len(J)+len(bin_))/1e6,1),'MB')
if __name__=='__main__':
    O=pickle.load(open(os.environ.get('PKL','/root/w/ox.pkl'),'rb')); ge.SEAT[:]=O['seat']; L=pickle.load(open(PRE+'low.pkl','rb')); T=crownpaint(dict(np.load(PRE+'tex.npz')),L)
    if not TENT:
        import game; w_,h_=int(T['C'].shape[0]*.5875),int(T['C'].shape[0]*.25); T={k:x.copy() for k,x in T.items()}; tm=game.paint(O,T['C'].shape[0],T['C'],T['O'],T['N']); T['T'][:h_,:w_]=tm[:h_,:w_]
    if RAM: import ram; T=ram.clothpaint(T,L,O['cloth'])
    elif TENT: import roofpaint; T=roofpaint.tentroofs(T,L)
    if TENT and not RAM: import tent; wt.PEN=np.array(O['pen'])
    import game as gm; VT=O['T']; L=coat.split(L,TENT)
    if BARE: L,O=coat.back(O,L,look,gm.deci,np.random.default_rng(8))
    LL,OO=L,O
    if 1: rg=np.random.default_rng(5); k=['full'] if sys.argv[3]=='full' else ['near','mid','far']; write(sys.argv[1],[level(O,L,n,rg) for n in k],T,int(sys.argv[2]))
