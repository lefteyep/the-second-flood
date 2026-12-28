"""python schlank.py OUTD painted.pkl : slims the finished harpoon shooter to the widths of the painting and spreads the five spare harpoons. Works on NAME.fig right after falten.py, seconds, no new export.
Every joint group is scaled across its own bone, arms and weapon move DY inwards (game_harp.py moves the joints by the same amount), harpoons and weapon keep their thickness."""
import sys,struct,pickle,numpy as np,fig2glb as f2,game_harp as G
from scipy.spatial import cKDTree
from tide import K,FLOOR
NAME='TI_Harpooner'; OUT,PK=sys.argv[1:3]; f=f'{OUT}/{NAME}.fig'; b=open(f,'rb').read(); L,_=f2.read(f,0); o=16; n0,k0=struct.unpack_from('<II',b,o); end=o+8+4*(n0*9+k0*3+k0*6+k0*9)
S=np.array([1,-1,1.]); P=L['P']*S/100; N=L['N'].reshape(-1,3)*S; F=L['F']; J=L['J'].astype(int); W=L['W'].astype(float); nm=list(G.R.names); new=np.array([G.R.head[n] for n in nm]); H=new.copy()
for n,s in G.SHIFT.items(): H[nm.index(n),1]-=s*G.DY
#          joint: (across bone / x, y), z ; bones scale round about their own line
BODY={'root':(1,1),'hips':(.80,.93),'spine':(.82,.93),'chest':(.84,.93),'neck':(.84,.95),'head':(.84,.84),'jaw':(.84,.84),'capeA':(.84,.93),'capeB':(.84,.93),'skirtF':(.80,1.),'skirtB':(.80,1.)}
LIMB={'arm':('fore',.76),'fore':('hand',.80),'hand':('item',.90),'thigh':('shin',.80),'shin':('foot',.76)}
def maps(j):
    n=nm[j]; h=H[j]; sh=np.array([0,G.SHIFT.get(n,0)*G.DY,0.])
    if n in BODY: x,y=BODY[n]; A=np.diag([x,y,.96 if n in('head','jaw') else 1.]); c=np.array([.0 if n not in('head','jaw') else .02,0,h[2] if n!='head' else 1.60])
    elif n[:-1]=='pad': A=np.diag([.82,.80,1.]); c=h; sh=sh+[0,0,.010]
    elif n[:-1]=='foot': A=np.diag([.84,.76,1.]); c=h
    elif n[:-1] in LIMB: q,s=LIMB[n[:-1]]; a=H[nm.index(q+n[-1])]-h; a/=np.linalg.norm(a); A=np.eye(3)*s+(1-s)*np.outer(a,a); c=h
    else: A=np.eye(3); c=h
    return A,c-A@c+sh
M=[maps(j) for j in range(len(nm))]; A=np.array([m[0] for m in M]); T=np.array([m[1] for m in M]); w=W/np.maximum(W.sum(1,keepdims=True),1e-9)
# loaded harpoon (itemL) lies on the bow in the rest pose and goes with it
T[nm.index('itemL')]=T[nm.index('itemR')]
AA=np.einsum('vk,vkij->vij',w,A[J]); TT=np.einsum('vk,vki->vi',w,T[J]); Q=np.einsum('vij,vj->vi',AA,P)+TT
# mail, sleeve and coat under the shoulder plates go down, otherwise they come through the smaller plates
_Z=pickle.load(open(PK,'rb')); _V=np.concatenate([p.v[::2] for p in _Z]); _s=np.repeat([p.name in('mail','sleeve','jerkin','hood','trousers') for p in _Z],[len(p.v[::2]) for p in _Z]); z_=(P[:,2]>1.40)&(np.abs(P[:,1])>.09)&(P[:,2]<1.70); I_=np.flatnonzero(z_); u_=_s[cKDTree(_V).query(P[I_],workers=-1)[1]]; I_=I_[u_]; t_=np.clip((P[I_,2]-1.42)/.10,0,1)*np.clip((np.abs(P[I_,1])-.09)/.05,0,1); Q[I_,2]-=.040*t_; print('under the plates',len(I_))
# spare harpoons: five in a neat falling row, tips apart
Z=pickle.load(open(PK,'rb')); QC=np.array([-97,43,FLOOR-418])*K; QT=np.array([-101,63,FLOOR-60])*K; ax=(QT-QC)/np.linalg.norm(QT-QC); u=np.cross([1,0,0],ax); u/=np.linalg.norm(u); v=np.cross(ax,u)
hf=[i for i,p in enumerate(Z) if p.name=='haft' and p.bone=='chest']; assert len(hf)==5,len(hf); lab=np.zeros(sum(len(p.v) for p in Z),int); o=0; st={}
for i,p in enumerate(Z): st[i]=o; o+=len(p.v)
for k,i in enumerate(hf):
    for q in(i-2,i-1,i,i+1): assert Z[q].name in('blade','collar2','haft') and Z[q].bone=='chest'; lab[st[q]:st[q]+len(Z[q].v)]=k+1
for i,p in enumerate(Z):
    if p.name=='rope' and p.bone=='chest':
        r=p.v-QC; d=np.linalg.norm(r-np.outer(r@ax,ax),axis=1)
        if d.max()<.15: lab[st[i]:st[i]+len(p.v)]=9
V=np.concatenate([p.v for p in Z]); al=nm.index('chest'); ch=np.flatnonzero((J[np.arange(len(P)),W.argmax(1)]==al)); lb=np.zeros(len(P),int); d,ix=cKDTree(V).query(P[ch],workers=-1); lb[ch]=np.where(d<.012,lab[ix],0)
# whole loose pieces go together: the majority of a piece decides
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
_,wd=np.unique(np.round(P,5),axis=0,return_inverse=True); wd=wd.ravel(); g=wd[F.reshape(-1,3)]; e=np.r_[g[:,:2],g[:,1:]]; nc,cc=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(wd.max()+1,)*2),False); cc=cc[wd]
cnt=np.zeros((nc,10)); np.add.at(cnt,(cc,lb),1); lb=np.where(cnt[:,0]>.6*cnt.sum(1),0,cnt[:,1:].argmax(1)+1)[cc]
c0=QC*[.84,.93,1]+np.array([.004,.016,0]); R_=np.eye(3)
WANT=[(23,2,24,0),(11,-5,4,-8),(0,5,-17,6),(-11,-5,-37,-4),(-22,3,-57,9)]; HAVE=[(14,7,18,20),(7,-7,-46,110),(-1,8,-4,-35),(-8,-7,-66,-80),(-15,5,-24,65)]; ORDER=[0,3,1,4,2]
for t,h,k in zip(WANT,HAVE,ORDER):
    m=lb==k+1; a=ax+u*h[0]*.0022+v*h[1]*.0016; a/=np.linalg.norm(a); a2=ax+u*t[0]*.0026+v*t[1]*.0016; a2/=np.linalg.norm(a2); p0=QC+(u*h[0]+v*h[1])*K; r=P[m]-p0; s=r@a; g=np.radians(t[3]-h[3])
    def turn(x):      # own axis, then into the new direction
        s=x@a; q=x-np.outer(s,a); q=q*np.cos(g)+np.cross(a,q)*np.sin(g); q-=np.outer(q@a2,a2); return np.outer(s,a2)+q
    print('harpoon',k,int(m.sum()),end=' '); Q[m]=turn(r)+c0+(u*t[0]+v*t[1])*K+a2*(t[2]-h[2])*K; AA[m]=np.eye(3); c=np.flatnonzero(m[F]); N[c]=turn(N[c])
m=lb==9; r=P[m]-QC; s=r@ax; x,y=r@u,r@v; Q[m]=c0+np.outer(s,ax)+np.outer(x*1.13,u)+np.outer(y*.86,v); AA[m]=np.eye(3); print('ropes',int(m.sum()))
c=F.ravel(); B=np.linalg.inv(AA).transpose(0,2,1); N=np.einsum('vij,vj->vi',B[c],N); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
a=lambda x,t:np.ascontiguousarray(x,t).tobytes(); open(f,'wb').write(b[:16]+struct.pack('<II',len(Q),len(F)//3)+a(Q*S*100,'<f4')+a(L['J'],'<f4')+a(L['W'],'<f4')+a(F,'<i4')+a(L['U'],'<f4')+a(N*S,'<f4')+b[end:]); f2.read(f,0)
print('width',np.ptp(P[:,1]).round(3),'->',np.ptp(Q[:,1]).round(3))
