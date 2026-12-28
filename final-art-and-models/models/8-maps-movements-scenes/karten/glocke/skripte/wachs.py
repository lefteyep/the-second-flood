# Drei Wachsvorhänge für Kanten (Kante bei y=0, Wand bei z=0, Wachs hängt vorn bei z>0) -> wachsform.js
import sys,json,base64; sys.path.insert(0,'/root/work/glocke3d')
import numpy as np, math
from form import feld,V; from numba import njit; from skimage.measure import marching_cubes; import fast_simplification as fs, trimesh
@njit
def gitter(A,o,s,nx,ny,nz):
    G=np.zeros((nx,ny,nz),np.float32)
    for i in range(nx):
        for j in range(ny):
            for k in range(nz): G[i,j,k]=feld(o[0]+i*s,o[1]+j*s,o[2]+k*s,A,0,len(A))
    return G
R=np.random.default_rng(12); aus=[]; roh=b''
for nr in range(3):
    P=[]; add=lambda a,b,ra,rb,k: P.append([*a,*b,ra,rb,k,1,1,1,0]); br=[1.7,1.25,2.1][nr]
    for x in np.arange(-br,br+.01,.36): t=max(0,1-(x/br)**2)**.5; add((x,.0,-.15-.55*t*R.uniform(.6,1.1)),(x,.03,.14),.10+.10*t,.2,.4)
    for i,x in enumerate(np.linspace(-br,br,int(br*6))):
        x+=R.normal(0,.05); m=1-abs(x)/br*.75; l=max(.35,(R.random()**1.6*3.4+.5)*m*(1.15 if nr==2 else 1)); r=R.uniform(.12,.21); z=.17+R.uniform(0,.12); x2=x+R.normal(0,.05)
        add((x,.05,.05),(x,-.15,z),.2,r*1.15,.25); add((x,-.15,z),(x2,-l,z*.8),r*1.15,r*.55,.22); add((x2,-l,z*.8),(x2,-l-.1,z*.8),r*.95,r*.6,.12)
    A=np.array(P,float); MI=np.array([[*(q[:3]+q[3:6])/2,np.linalg.norm(q[3:6]-q[:3])/2+max(q[6],q[7])] for q in A]); A=np.hstack([A,MI]); o=V(-3,-4.8,-1.3); s=.055; q=[int(a/s) for a in (6,5.4,2.2)]
    v,f,_,_=marching_cubes(gitter(A,o,s,*q),0.); v=v*s+o; m=trimesh.Trimesh(*fs.simplify(v.astype(np.float32),f[:,::-1].astype(np.int32),target_count=1500,agg=4),process=True); v=np.array(m.vertices); f=np.array(m.faces)
    if m.volume<0: f=f[:,::-1]
    no=np.zeros_like(v); e=.04
    for i,p in enumerate(v):
        for c in range(3): d=np.zeros(3); d[c]=e; no[i,c]=feld(*(p+d),A,0,len(A))-feld(*(p-d),A,0,len(A))
    no/=np.linalg.norm(no,axis=1)[:,None]+1e-9; aus.append([len(v),int(f.size)]); roh+=np.round(v*4000).astype(np.int16).tobytes()+f.astype(np.uint16).tobytes()+np.clip(np.round(no*127),-127,127).astype(np.int8).tobytes()+(b'\0' if len(v)%2 else b'')
open('wachsform.js','w').write('// Wachsvorhänge, erzeugt von skripte/wachs.py. Je Form: Platz i16x3 (/4000), Dreiecke u16, Normale i8x3\nexport const FORMEN = '+json.dumps(aus)+';\nexport const DATEN = "'+base64.b64encode(roh).decode()+'";\n'); print(aus,len(roh))
