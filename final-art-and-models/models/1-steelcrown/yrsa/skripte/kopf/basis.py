"""shared: read v4 head, split skin/eyes, preview beside the sheet"""
import json,struct,sys,math,os,subprocess,numpy as np
from PIL import Image
G='/mnt/project-files/footmen/modelle/probe-gesicht/spiel/'; K=.00209; HY,HZ=1.698,.0075
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def rd(f): d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; return json.loads(d[20:20+n]),d[28+n:]
def arr(j,d,i): a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]; return np.frombuffer(d,CT[a['componentType']],a['count']*NC[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
_O=None
def old(l):
    """v4 level l -> dict(skin=(P,N,UV,J,W,F), eyes=...) in head metres, y up, z front"""
    global _O
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    if _O is None: _O=np.asarray(Image.open(G+'T_YrsaKopf_O_2048.png').convert('RGB'))[...,1].astype(int)
    j,d=rd(G+f'YR_Kopf_lod{l}.glb'); p=j['meshes'][0]['primitives'][0]; A=[arr(j,d,p['attributes'][k]) for k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]; F=arr(j,d,p['indices']).reshape(-1,3).astype(int)
    uv=A[2][F].mean(1); r=_O[(uv[:,1]*2047).astype(int),(uv[:,0]*2047).astype(int)]; P=A[0]; q=np.unique(np.round(P,5),axis=0,return_inverse=True)[1].ravel(); n=q.max()+1; f=q[F]; c=cc(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)),False)[1][f[:,0]]; R={}
    for u in np.unique(c):
        s=c==u; m=np.median(r[s]); k='eyes' if m<100 else 'skin' if m<180 else None
        if k: R.setdefault(k,[]).append(F[s])
    out={}
    for k,v in R.items(): v=np.concatenate(v); u,i=np.unique(v,return_inverse=True); out[k]=[a[u].copy() for a in A]+[i.reshape(-1,3)]
    return out
def vnorm(P,F):
    q,i=np.unique(np.round(P,6),axis=0,return_inverse=True); i=i.ravel(); f=i[F]; n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); o=np.zeros((len(q),3)); [np.add.at(o,f[:,k],n) for k in range(3)]; return unit(o)[i]
def lm(png):
    r=subprocess.run(['/home/claude/mp/bin/python','/home/claude/y/k5/lm1.py',png],capture_output=True,text=True); return np.load(png+'.npy')
