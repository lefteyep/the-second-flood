# Riesenschädel und Zähne als Dreiecksnetze mit Verschattung -> kieferform.js
import sys,json,base64; sys.path.insert(0,'/root/work/kiefer3d')
import form as F0; from form import *; from skimage.measure import marching_cubes; import fast_simplification as fs, trimesh
@njit(parallel=True,fastmath=True)
def gitter(A,N,o,s,nx,ny,nz):
    G=np.zeros((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): G[i,j,k]=feld(o[0]+i*s,o[1]+j*s,o[2]+k*s,A,0,N)
    return G
@njit(parallel=True,fastmath=True)
def eig(v,A,N,FL,e,S):
    n=len(v); no=np.zeros((n,3)); zo=np.zeros((n,5)); ao=np.ones(n)
    for i in prange(n):
        x,y,z=v[i]
        a=feld(x+e,y,z,A,0,N)-feld(x-e,y,z,A,0,N);b=feld(x,y+e,z,A,0,N)-feld(x,y-e,z,A,0,N);c=feld(x,y,z+e,A,0,N)-feld(x,y,z-e,A,0,N);l=math.sqrt(a*a+b*b+c*c)+1e-9; no[i]=np.array((a/l,b/l,c/l))
        for q in range(N):
            if A[q,12]>.5: continue
            zo[i,int(FL[q,3])]+=math.exp(-max(feld(x,y,z,A[q:q+1],0,1),-1.)*4./max(e*8.,.3))
        for s in S: ao[i]*=min(1.,max(.25,.25+.75*min(feld(x+no[i,0]*s,y+no[i,1]*s,z+no[i,2]*s,A,0,N),max(y+no[i,1]*s,s*.35))/s))
    return no,zo,ao
b8=lambda x: np.clip(np.round(x*255),0,255).astype(np.uint8); s8=lambda x: np.clip(np.round(x*127),-127,127).astype(np.int8); st=lambda x,y,t: np.clip((t-x)/(y-x),0,1)**2*(3-2*np.clip((t-x)/(y-x),0,1))
META={}; roh=b''
for name,s,ziel,lo,hi in [('schaedel',.34,62000,(-31,-3,-168),(31,44,-55)),('backenzahn',.07,2600,(-3,-1.2,-3),(3,4.2,3)),('mahlzahn',.07,2600,(-3,-1.2,-3),(3,3.2,3)),('eckzahn',.08,2400,(-3.2,-1.2,-3.4),(3.2,7.6,3.2)),('fang',.06,2200,(-1.5,-3.,-2.8),(1.5,8.6,2.))]:
    A,FL=F0.FORMEN[name]; o=V(*lo); q=[int((b-a)/s)+1 for a,b in zip(o,hi)]; G=gitter(A,len(A),o,s,*q); v,f,_,_=marching_cubes(np.pad(G,1,constant_values=1.),0.); v=(v-1)*s+o; f=f[:,::-1]
    m=trimesh.Trimesh(*fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=ziel,agg=4),process=True); v=np.array(m.vertices,float); f=np.array(m.faces)
    if m.volume<0: f=f[:,::-1]
    no,zo,ao=eig(v,A,len(A),FL,s*.45,(np.array([.8,2.,5.]) if name=='schaedel' else np.array([.25,.6,1.4]))); zo/=zo.sum(1)[:,None]+1e-9; hoehle=np.zeros(len(v))
    if name=='schaedel':
        for q in (-1,1): hoehle=np.maximum(hoehle,st(8.5,4.5,np.linalg.norm(v-H(q*9.5,-47,12.6),axis=1)))
        f=f[v[f][:,:,1].max(1)>-1.5]; u,i=np.unique(f,return_inverse=True); v,no,zo,ao,hoehle=v[u],no[u],zo[u],ao[u],hoehle[u]; f=i.reshape(-1,3)
    assert len(v)<65536; a,b=v.min(0),v.max(0); P16=np.round((v-a)/(b-a)*65535).astype(np.uint16)
    t=P16.tobytes()+f.astype(np.uint16).tobytes()+s8(no).tobytes()+np.c_[b8(ao),b8(zo[:,2]),b8(hoehle),b8(ao*0)].tobytes(); t+=b'\0'*(-len(t)%4)
    META[name]=dict(n=len(v),i=int(f.size),ab=len(roh),lo=[round(float(x),4) for x in a],hi=[round(float(x),4) for x in b]); roh+=t; print(name,len(v),len(f),len(t))
META['augen']=[[round(float(x),2) for x in H(q*9.5,-47,12.6)] for q in (-1,1)]
open('neu/game/js/render/arena/kieferform.js','w').write('// Schädel des Riesenwolfs und Zähne, erzeugt von skripte/form.py und netz.py. Nicht von Hand ändern.\n// Je Form ab Byte ab: Platz u16x3, Dreiecke u16, Normale i8x3, (Verschattung, Zahn, Augenhöhle, frei) u8x4\nexport const META = '+json.dumps(META)+';\nexport const DATEN = "'+base64.b64encode(roh).decode()+'";\n')
