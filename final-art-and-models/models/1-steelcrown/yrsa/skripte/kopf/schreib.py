from basis import *
def glb(f,parts):
    b=bytearray(); g=dict(asset=dict(version='2.0',generator='yrsa kopf5'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='YR_Kopf')],bufferViews=[],accessors=[],meshes=[])
    def put(x,ct,ty,mm=False,norm=False):
        while len(b)%4: b.append(0)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=x.nbytes)); b.extend(x.tobytes()); a=dict(bufferView=len(g['bufferViews'])-1,componentType=ct,count=len(x),type=ty)
        if mm: a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        if norm: a['normalized']=True
        g['accessors'].append(a); return len(g['accessors'])-1
    P=np.concatenate([x[1] for x in parts]).astype('<f4'); N=np.concatenate([x[2] for x in parts]).astype('<f4'); U=np.concatenate([x[3] for x in parts]).astype('<f4'); J=np.concatenate([x[5] for x in parts]).astype('u1'); W=np.concatenate([x[6] for x in parts]); q=np.rint(W*255).astype(int); q[np.arange(len(q)),q.argmax(1)]+=255-q.sum(1); J=np.where(q>0,J,0).astype('u1'); n=0;F=[]
    for x in parts: F.append(x[4]+n); n+=len(x[1])
    F=np.concatenate(F).astype('<u4').reshape(-1,1); at=dict(POSITION=put(P,5126,'VEC3',True),NORMAL=put(N,5126,'VEC3'),TEXCOORD_0=put(U,5126,'VEC2'),JOINTS_0=put(J,5121,'VEC4'),WEIGHTS_0=put(q.astype('u1'),5121,'VEC4',norm=True)); g['meshes']=[dict(primitives=[dict(attributes=at,indices=put(F,5125,'SCALAR'))])]
    while len(b)%4: b.append(0)
    g['buffers']=[dict(byteLength=len(b))]; s=json.dumps(g).encode(); s+=b' '*(-len(s)%4); open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(b))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(b),0x004E4942)+bytes(b))
