"""python3 reiter_warm.py in.glb nara_vor_dem_sattel.glb out.glb
Ox rider: horns, brow plate, head and coat take the painted colours of Nara's ox (same ox, same places in the picture); the
wool of the ox keeps its shape and colour (curled like Nara's it became a pale ball from the play camera); hat, collar and wool hems get a warmer, darker cream. No bake, same triangles, joints and movements."""
import sys,json,struct,io,numpy as np,glbsicht as g
from PIL import Image,ImageDraw,ImageFilter
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
src,nara,out=sys.argv[1:4]
A=g.G(src); B=g.G(nara); j=A.j; TW,TH=3584,2048
def img(G,k): i=G.j['bufferViews'][G.j['images'][k]['bufferView']]; o=i.get('byteOffset',0); return np.asarray(Image.open(io.BytesIO(bytes(G.b[o:o+i['byteLength']])))).copy()
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
# ---- which picture places belong to both oxen
Ua=A.mesh(0)[2]*[TW,TH]; Fa=A.mesh(0)[3]; Ub=B.mesh(0)[2]*[TW,TH]; kt=cKDTree(Ub[Ub[:,0]<2048]); shared=kt.query(Ua)[0]<1.2
own=Image.new('L',(2048,TH)); d=ImageDraw.Draw(own)
for t in Fa[(Ua[Fa][:,:,0]<2048).all(1)&~shared[Fa].all(1)]: d.polygon([tuple(p) for p in Ua[t]],fill=255)
own=np.asarray(own.filter(ImageFilter.MaxFilter(5)))>0; take=~own; take[:512]=False; take[:,:508]=False; print('taken from Nara',take.mean().round(3))
# ---- horns and brow plate, found as loose parts by where they sit on the head
P=A.mesh(0)[0]; _,pid=np.unique(np.round(P,4),axis=0,return_inverse=True); pid=pid.ravel(); E=pid[Fa]; n,c=cc(coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,2]])),(pid.max()+1,)*2),directed=False); c=c[pid]
def part(lo,hi):
    im=Image.new('L',(2048,TH)); d=ImageDraw.Draw(im); q=0
    for i in np.unique(c[(Ua[:,0]<2048)&(P>lo).all(1)&(P<hi).all(1)]):
        k=c==i
        if k.sum()>1500 and (P[k].min(0)>lo).all() and (P[k].max(0)<hi).all():
            q+=1
            for t in Fa[k[Fa[:,0]]]: d.polygon([tuple(p) for p in Ua[t]],fill=255)
    print('parts',q); return np.asarray(im.filter(ImageFilter.MaxFilter(5)))>0
HORN=part([.9,.03,.9],[1.46,.7,1.6])|part([.9,-.7,.9],[1.46,-.03,1.6]); PLATTE=part([1.0,-.33,1.2],[1.35,.33,1.66])
tex={}
for k in range(4):
    a=img(A,k); b=img(B,k); s=a.shape[1]/TW; assert a.shape[:2]==b.shape[:2],(k,a.shape,b.shape); m=take if s==1 else take[::2,::2]; h=m.shape[1]
    same=np.abs(a[:,:h].astype(int)-b[:,:h]).max(); print('picture',k,a.shape,'max difference in the ox part',same)
    if k==0:
        c=lin(a[:,:h,:3]/255.); e=lin(b[:,:h,:3]/255.); lum=e.mean(2); w=np.where(lum<.06,.55,1.)[...,None]   # dark coat: halfway, so the ox keeps its brown
        x=c*(1-w)+e*w; x[HORN]*=[1.26,1.07,.86]; x[PLATTE]*=[1.55,1.14,.68]; x=srgb(x); a[:,:h,:3]=np.where(m[...,None],np.round(np.clip(x,0,1)*255),a[:,:h,:3])
        r=a[:,2048:,:3]/255.; al=a[:,2048:,3] if a.shape[2]==4 else np.zeros(r.shape[:2]); l=lin(r); mx,mn=r.max(2),r.min(2); sat=(mx-mn)/np.maximum(mx,1e-3)
        q=np.clip((mx-.42)/.16,0,1)*np.clip((.47-sat)/.07,0,1)*(r[...,0]>=r[...,2]+.02)*(al<60); q=np.asarray(Image.fromarray((q*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)))/255.; print('pale wool of the rider',(q>.5).mean().round(3))
        a[:,2048:,:3]=np.round(np.clip(srgb(l*(1-q[...,None])+q[...,None]*l*np.array(WOLLE:=[.68,.61,.50])),0,1)*255)
    else:
        a[:,:h][m]=b[:,:h][m]
        if k==2: z=PLATTE; print('plate rough, metal',a[:,:h][z].mean(0)); a[:,:h,2][z]=a[:,:h,2][z]*.6
    tex[k]=a
new={}
for k,qu in ((0,95),(1,95),(2,95),(3,92)): f=io.BytesIO(); Image.fromarray(tex[k]).save(f,'WEBP',quality=qu,method=5,exact=True); new[j['images'][k]['bufferView']]=f.getvalue()
ch=[]; o=0
for i,v in enumerate(j['bufferViews']):
    b=new.get(i); a0=v.get('byteOffset',0); b=bytes(A.b[a0:a0+v['byteLength']]) if b is None else bytes(b); v['byteOffset']=o; v['byteLength']=len(b); b+=b'\0'*(-len(b)%4); ch.append(b); o+=len(b)
j['buffers'][0]['byteLength']=o; J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(out,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+o)+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',o,b'BIN\0')+b''.join(ch)); print('ok',o/1e6)
