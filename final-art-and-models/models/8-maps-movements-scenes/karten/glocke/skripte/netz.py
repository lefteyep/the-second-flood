# Der erste König als Dreiecksnetz mit Verschattung und Zonen -> koenigform.js
import sys,json,base64; sys.path.insert(0,'/root/work/glocke3d')
from form import *; from skimage.measure import marching_cubes; import fast_simplification as fs, trimesh
n=len(A)
@njit(parallel=True,fastmath=True)
def gitter(A,N,o,s,nx,ny,nz):
    G=np.zeros((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): G[i,j,k]=feld(o[0]+i*s,o[1]+j*s,o[2]+k*s,A,0,N)
    return G
s=.26; o=V(-48,-31,-49); e=V(48,3,50); q=[int((b-a)/s)+1 for a,b in zip(o,e)]; G=gitter(A,n,o,s,*q); v,f,_,_=marching_cubes(G,0.); v=v*s+o; f=f[:,::-1]; del G; print(len(A),'Teile',len(KERZEN),'Kerzen')
kopf=(np.abs(v[:,0])<17)&(v[:,2]<-15)
def teil(maske,ziel):
    g=maske[f].all(1) if ziel>0 else None; F=f[g]; u,i=np.unique(F,return_inverse=True); return fs.simplify(v[u].astype(np.float32),i.reshape(-1,3).astype(np.int32),target_count=ziel,agg=5)
m=trimesh.Trimesh(*fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=int(sys.argv[1]) if len(sys.argv)>1 else 125000,agg=4),process=True)
v=np.array(m.vertices,float); f=np.array(m.faces)
if m.volume<0: f=f[:,::-1]
@njit(parallel=True,fastmath=True)
def eig(v,A,N,FL):
    n=len(v); no=np.zeros((n,3)); zo=np.zeros((n,5)); ao=np.ones(n); e=.12
    for i in prange(n):
        x,y,z=v[i]
        a=feld(x+e,y,z,A,0,N)-feld(x-e,y,z,A,0,N);b=feld(x,y+e,z,A,0,N)-feld(x,y-e,z,A,0,N);c=feld(x,y,z+e,A,0,N)-feld(x,y,z-e,A,0,N);l=math.sqrt(a*a+b*b+c*c)+1e-9; no[i]=np.array((a/l,b/l,c/l))
        for q in range(N):
            if A[q,12]>.5: continue
            zo[i,int(FL[q,3])]+=math.exp(-max(feld(x,y,z,A[q:q+1],0,1),-1.)*4.)
        for s in (.8,2.,5.): ao[i]*=min(1.,max(.25,.25+.75*feld(x+no[i,0]*s,y+no[i,1]*s,z+no[i,2]*s,A,0,N)/s))
    return no,zo,ao
no,zo,ao=eig(v,A,n,FL); zo/=zo.sum(1)[:,None]+1e-9
p=v-E; a,b,c=np.abs(p@X),p@U,p@N; st=lambda x,y,t: np.clip((t-x)/(y-x),0,1)**2*(3-2*np.clip((t-x)/(y-x),0,1))
hoehle=st(1.25,.7,np.sqrt(((a-7)/4.6)**2+((b+.6)/3.8)**2))*st(5.0,2.6,c)*(1-zo[:,4])   # Augenhöhlen: hier brennt das Licht
K_=np.array([[k[0],k[1]+k[3]+.4,k[2]] for k in KERZEN]); glut=np.zeros(len(v))
for i in range(0,len(v),4000):
    d=K_[None]-v[i:i+4000,None]; l=np.linalg.norm(d,axis=2); nl=np.einsum('ijk,ik->ij',d,no[i:i+4000])/l; glut[i:i+4000]=(np.clip(nl*.75+.25,0,1)/(1+(l/1.5)**2.4)).sum(1)
b8=lambda x: np.clip(np.round(x*255),0,255).astype(np.uint8); s8=lambda x: np.clip(np.round(x*127),-127,127).astype(np.int8)
assert len(v)<65536; lo,hi=v.min(0),v.max(0); P16=np.round((v-lo)/(hi-lo)*65535).astype(np.uint16)
teile=[P16.tobytes(),f.astype(np.uint16).tobytes(),s8(no).tobytes(),np.c_[b8(ao),b8(zo[:,1]),b8(zo[:,2]*.55+zo[:,4]),b8(hoehle)].tobytes(),np.c_[b8(1-np.exp(-glut*.9)),b8(zo[:,3])].tobytes()]
roh=b''.join(teile); meta=dict(n=len(v),i=int(f.size),lo=[float(x) for x in lo],hi=[float(x) for x in hi],kerzen=[[round(float(x),2) for x in k] for k in KERZEN])
open('koenigform.js','w').write('// Der erste König, erzeugt von skripte/form.py und netz.py. Nicht von Hand ändern.\n// Reihenfolge: Platz u16x3, Dreiecke u16, Normale i8x3, (Verschattung, Eisen, Zahn .55 bis Wachs 1, Augenhöhle) u8x4, (Kerzenschein, Mantel) u8x2\nexport const META = '+json.dumps(meta)+';\nexport const DATEN = "'+base64.b64encode(roh).decode()+'";\n')
print(len(v),f.shape,len(roh))
