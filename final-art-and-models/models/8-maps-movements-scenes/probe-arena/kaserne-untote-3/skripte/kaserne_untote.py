# Kasernen der Untoten aus modelle/untote/BarracksUndead1..3 (vorher fig2glb.py ... 0 2048) in bau_untote.json einsetzen; Farbe 2048, Normale und x 1024
import platten,subprocess,json,struct,base64,os,sys,cv2,numpy as np
W='/root/w/site/a/'; G='/root/w/undead/fig/web/'
e=lambda a:base64.b64encode(a.tobytes()).decode(); EINS=e(np.eye(4,dtype=np.float32)[:3])
def lade(n):
    b=open(f'{G}BarracksUndead{n}.glb','rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); D=b[28+k:]
    vw=lambda i:D[j['bufferViews'][i].get('byteOffset',0):][:j['bufferViews'][i]['byteLength']]; pr=j['meshes'][0]['primitives'][0]
    def ac(i): a=j['accessors'][i]; return np.frombuffer(vw(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
    p,nn,uv,ix=[ac(i) for i in(pr['attributes']['POSITION'],pr['attributes']['NORMAL'],pr['attributes']['TEXCOORD_0'],pr['indices'])]
    uv=np.stack([uv[:,0],1-uv[:,1]],1); uv=uv-np.floor(uv.min(0)+1e-4); p=p*1.18; print(n,len(p),len(ix)//3,p.min(0),p.max(0),uv.min(0),uv.max(0))
    json.dump({'p':e(p.astype('<f4')),'n':e(nn.astype('<f4')),'uv':e(uv.astype('<f4')),'i':e(ix.astype('<u4').ravel())},open('/tmp/ein.json','w')); subprocess.run(['node','/root/w/src/weniger.mjs','/tmp/ein.json','/tmp/aus.json','34000' if n<3 else '46000'],check=True)
    q=np.array(json.load(open('/tmp/aus.json'))); u,i=np.unique(q,return_inverse=True); return j,vw,p[u],nn[u],uv[u],i.reshape(-1,3)
def pack(g_,p,nn,uv,ix):
    assert len(p)<65536,len(p); g=float(np.abs(p).max()); return {'g':g_,'fest':g,'p':e(np.round(p/g*32767).astype('<i2')),'n':e(np.round(nn*127).astype(np.int8)),'uv':e(np.round(np.clip(uv,0,1)*65535).astype('<u2')),'i':e(ix.astype('<u2').ravel())}
def farben(n,j,vw):
    bild=lambda i:cv2.imdecode(np.frombuffer(vw(j['images'][i]['bufferView']),np.uint8),-1); m=j['materials'][0]; q=m['pbrMetallicRoughness']; tx=lambda t:bild(j['textures'][t]['source'])
    C=tx(q['baseColorTexture']['index']).astype(np.float32); O=tx(q['metallicRoughnessTexture']['index']).astype(np.float32); N=tx(m['normalTexture']['index']); E=tx(m['emissiveTexture']['index']); t=tx(m['extras']['teamMask'])
    C*=(.62+.38*cv2.resize(O,C.shape[:2][::-1])[...,2:]/255)*1.32; s=(1024,1024); K=lambda a:cv2.resize(a,s,interpolation=cv2.INTER_AREA).astype(np.float32); O=K(O); E=K(E).max(-1); t=K(t if t.ndim==2 else t[...,0])
    X=np.stack([np.where(E>24,128+E*.498,t*.45*.72),O[...,0]*.25,np.maximum(O[...,1],195)],-1)
    for a,k,w in((C,'c',86),(K(N),'n',88),(X,'x',88)): cv2.imwrite(W+f'elfu{n}_{k}.webp',np.clip(a,0,255).astype(np.uint8),[64,w])
def ruine(g_,P,N,U,I):
    C=P[I].mean(1); w=np.arctan2(C[:,2],C[:,0]); h=1.5+.6*np.sin(w*2+1)+.4*np.sin(w*5)+.3*np.sin(w*11); L=[(I[C[:,1]<h],np.eye(3),np.zeros(3))]
    for sx,win,kipp,ort in((1,.5,1.15,(3.0,.25,1.2)),(-1,-.9,-1.0,(-2.8,.2,-1.6))):
        m=(C[:,1]>3.0)&(C[:,0]*sx>.35)&(C[:,2]*sx>-.2); c=C[m].mean(0); a,b=np.cos(win),np.sin(win); k,l=np.cos(kipp*.62),np.sin(kipp*.62); R=np.array([[a,0,b],[0,1,0],[-b,0,a]])@np.array([[k,-l,0],[l,k,0],[0,0,1]]); q=(P[I[m]].reshape(-1,3)-c)@R.T; L.append((I[m],R,np.array(ort)-R@c+[0,-np.quantile(q[:,1],.12),0]))
    V=[];M=[];X=[];J=[];o=0
    for t,R,d in L: u,i=np.unique(t,return_inverse=True); V.append(P[u]@R.T+d); M.append(N[u]@R.T); X.append(U[u]); J.append(i.reshape(-1,3)+o); o+=len(u)
    return pack(g_,*map(np.concatenate,(V,M,X,J)))
f=W+'bau_untote.json'; J=json.load(open(f))
for n in map(int,sys.argv[1:] or '123'):                  # Stufen; Ruine danach mit ruine_untote.py
    if not os.path.exists(f'{G}BarracksUndead{n}.glb'): continue
    j,vw,p,nn,uv,ix=lade(n); J['teile'][f'KaserneU{n}']=pack(f'elfu{n}',p,nn,uv,ix); J['bauten'][f'halle{n}']={f'KaserneU{n}':EINS}; farben(n,j,vw)
# Ruine: src/ruine_untote.py
json.dump(J,open(f,'w')); print(os.path.getsize(f)//1000,'kB')
