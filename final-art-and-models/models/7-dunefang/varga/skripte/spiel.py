"""light model -> raw game file.  python spiel.py NAME OUT.glb [SIZE]   colours for the game sun: team cloth pure grey with a full mask, tan fur calmer, metal dull and rough"""
import sys,io,json,struct,numpy as np,cv2; from PIL import Image; from concurrent.futures import ThreadPoolExecutor; import rigv as RV; from varga import K
N,out=sys.argv[1:3]; SZ=int(sys.argv[3]) if len(sys.argv)>3 else 2048; voll=SZ>2048; C_=np.array([[0,1,0],[0,0,1],[1,0,0.]])
srgb=lambda x:np.clip(np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055),0,1); st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
z=lambda a:cv2.resize(a.astype('f4'),(SZ,SZ),interpolation=cv2.INTER_AREA) if a.shape[0]!=SZ else a.astype('f4')
C,O,M=[z(np.load(f'{N}_{e}.npy')) for e in 'CON']; l=C[...,:3]; m=C[...,3]; me=O[...,2]; Y=l@np.array([.2126,.7152,.0722],'f4'); k=st(.35,.85,m); med=np.median(Y[k>.9]); print('cloth median',med)
CL=.265; grau=CL*np.clip(Y/med,.12,4)**.75      # 140/255 in the picture
sat=.86; f=Y[...,None]+(l-Y[...,None])*sat; pale=st(.30,.62,Y)[...,None]; HELL=.29; f=f*(1-.45*pale)*HELL*np.clip(Y/.10,.02,9)[...,None]**.22                       # fur, bone, eye
mt=st(.3,.7,me)[...,None]; f=f*(1-mt)+l*mt*.42; o=O.copy(); o[...,1]=np.where(me>.3,np.maximum(o[...,1],.62),np.maximum(o[...,1],.55)); o[...,2]=me*.7; o[...,0]=np.clip(.36+.64*o[...,0],0,1)
c=f*(1-k[...,None])+grau[...,None]*k[...,None]; o[...,1]=o[...,1]*(1-k)+np.maximum(o[...,1],.85)*k; n=M/np.maximum(np.linalg.norm(M,axis=-1,keepdims=True),1e-6)*.5+.5
print('fur srgb median',np.round(np.median(srgb(f[(k<.1)&(me<.2)&(Y>.02)]),axis=0)*255),'cloth',np.median(srgb(grau[k>.9]))*255)
# eyes keep their full colour and glow a little: small extra picture, same layout
q0=np.load(N+'.npz',allow_pickle=True); eg=np.isin(q0['part'],[i for i,x in enumerate(q0['names']) if str(x)=='eye']); ZE=4; EM=np.zeros((SZ,SZ),'u1'); cv2.fillPoly(EM,list(np.rint(q0['U'][q0['F'][eg]]*SZ*16).astype('i4')),255,shift=4) if eg.any() else 0; ea=cv2.GaussianBlur(cv2.dilate(EM,np.ones((3,3),'u1')).astype('f4')/255,(0,0),.7)[...,None]; print('eye triangles',eg.sum(),'texels',int((EM>0).sum()))
c=c*(1-ea)+l*.62*ea; o[...,1]=o[...,1]*(1-ea[...,0])+.22*ea[...,0]; o[...,0]=o[...,0]*(1-ea[...,0])+.9*ea[...,0]; k=k*(1-ea[...,0]); gl=st(.05,.30,l.max(-1))*st(.10,.30,(l.max(-1)-l.min(-1))/np.maximum(l.max(-1),1e-3)); em=cv2.resize((l*gl[...,None]*ea*float(__import__('os').environ.get('GLUT','.13'))).astype('f4'),(512,512),interpolation=cv2.INTER_AREA)
# the glow also falls on lids and cheek, so the eyes can be read from the play camera above
from bau import raster; hf=np.isin(q0['part'],[i for i,x in enumerate(q0['names']) if str(x)=='head']); ef=q0['F'][eg]; fh=q0['F'][hf].astype(int); ix=np.full((512,512),-1,'i4'); ba=np.zeros((512,512,2),'f4'); raster(q0['U'].astype(float)*512,fh,512,ix,ba); yy,xx=np.nonzero(ix>=0); b_=ba[yy,xx].astype(float); b_=np.c_[b_,1-b_.sum(1)]; po=np.einsum('ij,ijk->ik',b_,q0['P'][fh[ix[yy,xx]]].astype(float)); ec=q0['P'][ef].mean(1)
for sg,co in((1,(.10,.42,.75)),(-1,(.95,.42,.04))): m_=ec[:,1]*sg>0; c_=ec[m_].mean(0); r_=np.linalg.norm((po-c_)*[1,1,1],axis=1); em[yy,xx]+=(np.exp(-(np.maximum(r_-.020,0)/.013)**2)*float(__import__('os').environ.get('SCHEIN','.075')))[:,None]*np.array(co)*(em[yy,xx].max(1)<.004)[:,None]
d=np.load(N+'.npz',allow_pickle=True); P,F,U,W,NN=[d[q].astype(float) if q!='F' else d[q] for q in 'PFUWN']
H=np.array([RV.H[q] for q in RV.NAMES])*K@C_.T; nb=len(H); g=dict(asset=dict(version='2.0',generator='spiel.py'),scene=0,bufferViews=[],accessors=[],meshes=[],images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987)]); b=bytearray()
def view(x,t=None):
    while len(b)%4: b.append(0)
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(x),**({'target':t} if t else {}))); b.extend(x); return len(g['bufferViews'])-1
def acc(x,ty,co,t=None,mm=0,no=0): a=dict(bufferView=view(x.tobytes(),t),componentType=co,count=len(x),type=ty); a.update(dict(min=x.min(0).tolist(),max=x.max(0).tolist()) if mm else {}); a.update(dict(normalized=True) if no else {}); g['accessors'].append(a); return len(g['accessors'])-1
# points that share everything are joined
J=np.argsort(-W,1)[:,:3]; w=np.take_along_axis(W,J,1); w/=w.sum(1,keepdims=True); w8=np.rint(w*255).astype(int); w8[:,0]+=255-w8.sum(1); J=np.where(w8>0,J,0); zz=np.zeros((len(P),1),'u1')
at=dict(POSITION=acc((P@C_.T).astype('<f4'),'VEC3',5126,34962,1),NORMAL=acc((NN@C_.T).astype('<f4'),'VEC3',5126,34962),TEXCOORD_0=acc(np.clip(U,0,1).astype('<f4'),'VEC2',5126,34962),JOINTS_0=acc(np.c_[J.astype('u1'),zz],'VEC4',5121,34962),WEIGHTS_0=acc(np.c_[w8.astype('u1'),zz],'VEC4',5121,34962,no=1))
g['meshes'].append(dict(name='LOD0',extras=dict(fehlerMm=0,dreiecke=len(F)),primitives=[dict(attributes=at,indices=acc(F.astype('<u4').ravel(),'SCALAR',5125,34963),material=0)]))
u8=lambda x:np.rint(np.clip(x,0,1)*255).astype('u1')
def web(a): f=io.BytesIO(); Image.fromarray(a[0]).save(f,'WEBP',quality=a[1],exact=True,alpha_quality=100,method=4); return f.getvalue()
with ThreadPoolExecutor(3) as ex: B=list(ex.map(web,((u8(np.dstack([srgb(c),k])),93),(u8(o),88),(u8(n),93),(u8(srgb(em)),92))))
for x,nm in zip(B,('base','orm','normal','emissive')): g['images'].append(dict(name=nm,bufferView=view(x),mimeType='image/webp')); g['textures'].append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(g['images'])-1))))
g['materials']=[dict(name='HE_Varga',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=1)),occlusionTexture=dict(index=1),normalTexture=dict(index=2),emissiveTexture=dict(index=3),emissiveFactor=[1,1,1])]
I=np.tile(np.eye(4),(nb,1,1)); I[:,:3,3]=-H; ib=acc(I.transpose(0,2,1).reshape(nb,16).astype('<f4'),'MAT4',5126)
g['nodes']=[dict(name=f'b{i}',translation=H[i].tolist()) for i in range(nb)]+[dict(name='LOD0',mesh=0,skin=0),dict(name='HE_Varga',children=list(range(nb+1)))]; g['skins']=[dict(joints=list(range(nb)),inverseBindMatrices=ib)]; g['scenes']=[dict(nodes=[nb+1])]; g['extensionsUsed']=g['extensionsRequired']=['EXT_texture_webp']
while len(b)%4: b.append(0)
g['buffers']=[dict(byteLength=len(b))]; j=json.dumps(g,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(b),0x4E4942)+b); print(out,len(b)//1000,'kB',len(P),len(F))
