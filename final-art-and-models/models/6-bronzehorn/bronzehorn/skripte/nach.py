"""python3 nach.py FIGURE in.glb out.glb : small mending on a finished figure (chief, mask, axe, archer, caller), no new bake. Parts are found by joint, place and colour."""
import io as io_
import sys,json,struct,io,numpy as np,cv2,glbsicht as g
from PIL import Image
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
from scipy.ndimage import distance_transform_edt
fig,fi,fo=sys.argv[1:4]; G=g.G(fi); j=G.j; names=[x['name'] for x in j['images']]; im=G.img(names.index('base')).copy(); H,W=im.shape[:2]
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055)
C=lin(im[...,:3]/255.).astype(np.float32); A=im[...,3].astype(np.float32)/255; p=j['meshes'][0]['primitives'][0]; at=p['attributes']; P,N,U,F=G.mesh(0); J=g.acc(j,G.b,at['JOINTS_0']); jn=[n['extras']['joint'] for n in j['nodes'] if 'joint' in n.get('extras',{})]
q=np.unique(np.round(P,5),axis=0,return_inverse=True)[1].ravel(); n,l=cc(coo_matrix((np.ones(len(F)*2),(np.r_[q[F[:,0]],q[F[:,1]]],np.r_[q[F[:,1]],q[F[:,2]]])),(q.max()+1,)*2),directed=False); L=l[q]; FL=L[F[:,0]]; cnt=np.bincount(FL,minlength=n); X=(U*[W,H])
vc=C[np.clip(X[:,1].astype(int),0,H-1),np.clip(X[:,0].astype(int),0,W-1)]; va=A[np.clip(X[:,1].astype(int),0,H-1),np.clip(X[:,0].astype(int),0,W-1)]
b0=lambda k:jn[np.bincount(J[L==k][:,0],minlength=len(jn)).argmax()]
big=[k for k in np.flatnonzero(cnt>=120)]; info={k:(b0(k),P[L==k].min(0),P[L==k].max(0),vc[L==k].mean(0),va[L==k].mean(),cnt[k]) for k in big}
def tex(sel):
    m=np.zeros((H,W),np.uint8); t=X[F[sel]]; cv2.fillPoly(m,list(np.round(t*16-8).astype(np.int32)),1,shift=4) if 0 else [cv2.fillConvexPoly(m,np.round(a*16-8).astype(np.int32),1,shift=4) for a in t]; return cv2.dilate(m,np.ones((3,3)))>0
parts=lambda f:[k for k in big if f(*info[k])]; T=lambda ks:tex(np.isin(FL,ks)); soft=lambda m,s=1.2:cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
def mul(m,f,s=1.2): global C; w=soft(m,s); C=C*(1-w+w*np.array(f,np.float32))
def muster(f):
    """cream pattern on team cloth: warmer, and its mask fully off so no team colour bleeds in"""
    global A; ks=parts(lambda b,lo,hi,c,a,n:a>.1 and n>150); m=T(ks)&(A<.45)&(C[...,0]>.12)&(C[...,2]>.05); mul(m,f,.8); A=np.where(m&(A<.35),0,A); print('pattern parts',len(ks),'texels',int(m.sum()))
R=None
if fig=='chief':
    muster([.86,.70,.54])
    for k in parts(lambda b,lo,hi,c,a,n:b=='head' and n>800 and lo[2]>2.3 and abs(lo[1]+hi[1])>.4):
        s=np.flatnonzero(FL==k); z=P[F[s]].mean(1); y=np.abs(z[:,1]); lo,hi=z[:,2].min(),z[:,2].max(); t=np.clip((z[:,2]-lo)/(hi-lo),0,1); print('horn',k,lo.round(2),hi.round(2))
        w=np.zeros((H,W),np.float32); o=np.argsort(t)
        for i in o: cv2.fillConvexPoly(w,np.round(X[F[s[i]]]*16-8).astype(np.int32),float(t[i])+1,shift=4)
        m=w>0; v=cv2.GaussianBlur(w,(0,0),3)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),3),1e-3)-1; m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0; d=np.clip((v-.30)/.45,0,1); f=np.array([.78,.68,.54])*(1-d[...,None])+np.array([.20,.13,.085])*d[...,None]; C=np.where(m[...,None],C*f,C)
    # axe turned about its haft, so the camera sees the blade
    s=np.isin(L,[k for k in range(n) if 1]); it=jn.index('itemR'); v=(J[:,0]==it)&(P[:,0]>.80); sh=(J[:,0]==it)&(P[:,0]<.5); ax=P[sh][:,1:].min(0)/2+P[sh][:,1:].max(0)/2; w=float(sys.argv[4]) if len(sys.argv)>4 else 38.; w=np.radians(w); r=np.array([[np.cos(w),-np.sin(w)],[np.sin(w),np.cos(w)]]); print('axis',ax,'points',v.sum()); R=(v,ax,r)
if fig=='mask':
    muster([.82,.67,.52]); k=max(parts(lambda b,lo,hi,c,a,n:b=='head' and hi[0]>.28 and lo[2]>1.55 and n>1000),key=lambda k:cnt[k]); m=T([k]); red=m&(C[...,0]>2.6*C[...,1])&(C[...,0]>.05); print('mask texels',m.sum(),'red',red.sum())
    mul(m&~red,[.66,.56,.42]); mul(red,[1.0,.35,.35],1.0)
    # eye holes: every face of the mask and head close to the two holes gets dark
    c=P[F].mean(1); fs=np.isin(FL,parts(lambda b,lo,hi,c,a,n:b=='head' and lo[2]>1.5 and hi[0]>.1 and n>40)+[k]); K=c[FL==k]; ez=1.84
    s=fs&(np.abs(np.abs(c[:,1])-.05)<.028)&(np.abs(c[:,2]-ez)<.022)&(FL!=k); print('eye faces',s.sum()); mul(tex(s),[.22,.18,.16],1.)
    # holes (eyes, nostrils) stay black: no gloss, no sky light, no team colour
    hs=fs&(((np.abs(np.abs(c[:,1])-.05)<.030)&(np.abs(c[:,2]-ez)<.030))|((np.abs(np.abs(c[:,1])-.025)<.022)&(c[:,2]>1.64)&(c[:,2]<1.72)&(c[:,0]>.15))); iorm=names.index('orm'); O=G.img(iorm)[...,:3].copy(); hm=tex(hs)&(C@np.array([.3,.59,.11],np.float32)<.022); 
    lum=C@np.array([.3,.59,.11],np.float32); fl=lum[np.clip((X[F].mean(1)[:,1]).astype(int),0,H-1),np.clip((X[F].mean(1)[:,0]).astype(int),0,W-1)]; ins=np.zeros(len(F),bool)
    for y0,z0,ry,rz in ((-.025,1.68,.022,.045),(.025,1.68,.022,.045),(-.05,ez,.028,.03),(.05,ez,.028,.03)):
        bx=fs&(np.abs(c[:,1]-y0)<ry)&(np.abs(c[:,2]-z0)<rz)&(c[:,0]>.12); d=bx&(fl<.012)&(c[:,0]>c[bx,0].max()-.05); cy,cz=np.median(c[d,1]),np.median(c[d,2]); r=np.hypot(c[:,1]-cy,c[:,2]-cz); near_=fs&(r<.022); rim=fs&(r>.014)&(r<.028)&(N[F].mean(1)[:,0]>.3); fr=np.percentile(c[rim,0],60) if rim.any() else 9
        a_=near_&(c[:,0]<fr-.010); ins|=a_; print('hole',np.round([cy,cz,fr],3),d.sum(),a_.sum())
    fnz=N[F].mean(1)[:,2]; mk=FL==k; fl_=mk&(c[:,2]<c[mk,2].min()+.055)&(np.abs(c[:,1])<.045)&(fnz<-.45); print('floor of the snout',fl_.sum()); ins|=fl_; ff=np.unique(F[fl_]); C[tex(fl_)]*=.12
    hm|=tex(ins); hm=cv2.dilate(hm.astype(np.uint8),np.ones((3,3)))>0; C[hm]=C[hm]*.15; A[hm]=0; hh=cv2.resize(hm.astype(np.uint8),(O.shape[1],O.shape[0]),interpolation=cv2.INTER_NEAREST)>0; O[hh]=(0,255,0); inm=names.index('normal'); NM=G.img(inm)[...,:3].copy(); hh=cv2.resize(cv2.dilate(hm.astype(np.uint8),np.ones((3,3))),(NM.shape[1],NM.shape[0]),interpolation=cv2.INTER_NEAREST)>0; NM[hh]=(128,128,255); hv=np.unique(F[ins]); print('hole texels',hm.sum())
    ce=np.stack([np.bincount(L,P[:,a],n)/np.maximum(np.bincount(L,minlength=n),1) for a in range(3)],1); bn=J[:,0]==jn.index('head'); al=np.flatnonzero(cnt>0); br=np.bincount(L,vc@[.3,.59,.11],n)/np.maximum(np.bincount(L,minlength=n),1); fx=np.array([P[FL_v==q_].min(0) if 0 else 0 for q_ in [0]]) if 0 else 0; near=[q_ for q_ in al if q_!=k and cnt[q_]<60 and ce[q_][0]>.15 and abs(ce[q_][1])<.075 and 1.6<ce[q_][2]<1.90 and bn[np.argmax(L==q_)]]; from scipy.spatial import cKDTree; kt=cKDTree(P[L==k]); near=[q_ for q_ in near if kt.query(P[L==q_])[0].max()<.02]; print('small parts on the mask',len(near)); v=np.isin(L,[k]+near); R=('mask',v)
    h=(np.bincount(L,vc@[.3,.59,.11],n)/np.maximum(np.bincount(L,minlength=n),1)); hb=np.isin(FL,[k for k in range(n) if h[k]<.07 and cnt[k]<260 and k in set(FL)])&(c[:,0]<.06)&(c[:,2]>1.35)&(c[:,2]<2.05); print('hair faces',hb.sum()); mh=tex(hb)&(A<.3)&(C@np.array([.3,.59,.11],np.float32)<.16); mul(mh,[.34,.36,.42])
if fig=='axe':
    muster([1.02,.99,.80]); mul(T(parts(lambda b,lo,hi,c,a,n:b in('armL','armR','handL','handR') and c[0]>1.7*c[2] and n>500)),[.66,.56,.49])
if fig=='archer': muster([1.0,.98,.78])
if fig=='caller': muster([.88,.80,.60])
im[...,:3]=np.round(srgb(np.clip(C,0,1))*255); im[...,3]=np.round(A*255)
P0=g.acc(j,G.b,at['POSITION']).copy(); N0=g.acc(j,G.b,at['NORMAL']).copy(); new={}
if fig=='mask': N0[hv]=np.array([0,-.55,.835],'f'); N0[ff]=np.array([0,1,0],'f')  # walls of the holes face the viewer: no rim light
# game axes here: (x,y,z) figure = (z,x,y) file
if R is not None:
    if R[0] is not None and isinstance(R[0],str):
        v=R[1]; t=np.clip((1.90-P[v][:,2])/.29,0,1); P0[v,1]-=(t*.055).astype('f'); P0[v,2]+=(.012+t*.045).astype('f')
    else:
        v,ax,r=R; y=P0[v,0]-ax[0]; z=P0[v,1]-ax[1]; P0[v,0],P0[v,1]=ax[0]+r[0,0]*y+r[0,1]*z,ax[1]+r[1,0]*y+r[1,1]*z; a,b=N0[v,0].copy(),N0[v,1].copy(); N0[v,0]=r[0,0]*a+r[0,1]*b; N0[v,1]=r[1,0]*a+r[1,1]*b
    for k,z in(('POSITION',P0),('NORMAL',N0)): a=j['accessors'][at[k]]; new[a['bufferView']]=z.astype('<f4').tobytes(); assert not a.get('byteOffset'); a.pop('min',None),a.pop('max',None); k=='POSITION' and a.update(min=[float(x) for x in z.min(0)],max=[float(x) for x in z.max(0)])
B=io.BytesIO(); Image.fromarray(im).save(B,'WEBP',quality=94,method=4,exact=True); new[j['images'][names.index('base')]['bufferView']]=B.getvalue(); bb=bytearray()
if fig=='mask': B2=io_.BytesIO(); Image.fromarray(O).save(B2,'WEBP',quality=94,method=4); new[j['images'][iorm]['bufferView']]=B2.getvalue(); B3=io_.BytesIO(); Image.fromarray(NM).save(B3,'WEBP',quality=94,method=4); new[j['images'][inm]['bufferView']]=B3.getvalue()
for i,v in enumerate(j['bufferViews']):
    raw=new.get(i) or bytes(G.b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
    while len(bb)%4: bb.append(0)
    v['byteOffset']=len(bb); v['byteLength']=len(raw); bb.extend(raw)
while len(bb)%4: bb.append(0)
j['buffers']=[{'byteLength':len(bb)}]; S=json.dumps(j,separators=(',',':')).encode(); S+=b' '*(-len(S)%4); open(fo,'wb').write(struct.pack('<III',0x46546C67,2,28+len(S)+len(bb))+struct.pack('<II',len(S),0x4E4F534A)+S+struct.pack('<II',len(bb),0x004E4942)+bytes(bb)); print(fo)
