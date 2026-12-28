# Körper als Dreiecksnetz mit Strichrichtung, Zone, Verschattung und Kopfflecken -> hirschform.js
import sys,json,base64; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from form import *; from skimage.measure import marching_cubes; import fast_simplification as fs, trimesh
N=n_koerper
@njit(parallel=True,fastmath=True)
def gitter(A,N,o,s,nx,ny,nz):
    G=np.zeros((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): G[i,j,k]=feld(o[0]+i*s,o[1]+j*s,o[2]+k*s,A,0,N)
    return G
def haut(o,e,s):
    o=V(*o); n=[int((b-a)/s)+1 for a,b in zip(o,e)]; G=gitter(A,N,o,s,*n); v,f,_,_=marching_cubes(G,0.); return v*s+o,f[:,::-1]
v,f=haut((-82,-3,-34),(94,112,52),.5); print(len(v),len(f))
v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=44000,agg=5)
m=trimesh.Trimesh(v,f,process=True); m=max(m.split(only_watertight=False),key=lambda q:len(q.faces)); v=np.array(m.vertices,float); f=np.array(m.faces)
if m.volume<0: f=f[:,::-1]
@njit(parallel=True,fastmath=True)
def eig(v,A,N,FL):
    n=len(v); no=np.zeros((n,3)); fl=np.zeros((n,3)); zo=np.zeros((n,6)); ao=np.ones(n); e=.25
    for i in prange(n):
        x,y,z=v[i]
        a=feld(x+e,y,z,A,0,N)-feld(x-e,y,z,A,0,N);b=feld(x,y+e,z,A,0,N)-feld(x,y-e,z,A,0,N);c=feld(x,y,z+e,A,0,N)-feld(x,y,z-e,A,0,N);l=math.sqrt(a*a+b*b+c*c)+1e-9; no[i]=np.array((a/l,b/l,c/l))
        for q in range(N):
            if A[q,12]>.5: continue
            d=feld(x,y,z,A[q:q+1],0,1); w=math.exp(-max(d,-2.)/2.2); L=math.sqrt(FL[q,0]**2+FL[q,1]**2+FL[q,2]**2)+1e-9
            for k in range(3): fl[i,k]+=w*FL[q,k]/L
            zo[i,int(FL[q,3])]+=w
        for s in (2.,5.,11.): ao[i]*=min(1.,max(.3,.3+.7*min(feld(x+no[i,0]*s,y+no[i,1]*s,z+no[i,2]*s,A,0,N),y+no[i,1]*s+1.5)/s))
    return no,fl,zo,ao
no,fl,zo,ao=eig(v,A,N,FL); zo/=zo.sum(1)[:,None]+1e-9
fl[:,1]-=.35*np.linalg.norm(fl,axis=1)*(1-zo[:,2]-zo[:,4]); 
nb=[[] for _ in v]
E=m.edges_unique
for _ in range(14): # Strich glätten
    fl-=no*(fl*no).sum(1)[:,None]; fl/=np.linalg.norm(fl,axis=1)[:,None]+1e-9; g=fl.copy(); np.add.at(g,E[:,0],fl[E[:,1]]); np.add.at(g,E[:,1],fl[E[:,0]]); fl=g
fl-=no*(fl*no).sum(1)[:,None]; fl/=np.linalg.norm(fl,axis=1)[:,None]+1e-9
# Flecken im Achsenkreuz des Kopfs
from form import s as sK
a,b,c=(v-HP)@sK,(v-HP)@u,(v-HP)@d; aa=abs(a); st=lambda x,y,t: np.clip((t-x)/(y-x),0,1)**2*(3-2*np.clip((t-x)/(y-x),0,1)); K=np.clip(zo[:,2]*1.6,0,1)
ab=lambda p,r0,r1: st(r1,r0,np.sqrt(((np.c_[aa,b,c]-p)**2).sum(1)))
dunkel=np.maximum.reduce([st(27.3,29.2,c+b*.25)*K, ab([6.6,1.6,9.2],1.9,3.6)*K, ab([5.6,-1.2,12.6],.5,2.4)*K*.7, st(.8,.3,abs(b+4.7))*st(20,26,c)*K*.9])   # Nasenspiegel, Augenrand, Tränengrube, Maulspalte
ohr=zo[:,4]*st(-.1,.7,no@d); hoof=st(5.4,3.4,v[:,1])*zo[:,3]*((abs(v[:,0]+17)<7)&(v[:,2]>20)|(v[:,0]>79)|((abs(v[:,0]-25)<6)&(v[:,2]>17.5)))
dunkel=np.maximum(dunkel,hoof*.95)
hell=np.maximum.reduce([st(22,25.5,c)*st(28.3,26.6,c+b*.25)*K*.8, st(-4.,-7,b)*K*.5, ohr*.9, ab([6.6,1.6,9.2],3.,6)*K*.5, zo[:,0]*st(-60,-66,v[:,0])*.7])
hell=np.clip(hell-dunkel,0,1); b8=lambda x: np.clip(np.round(x*255),0,255).astype(np.uint8)
stamm=np.clip(zo[:,1]*1.15,0,1)
f=f.astype(np.uint16) if len(v)<65536 else 1/0
lo,hi=v.min(0),v.max(0); P16=np.round((v-lo)/(hi-lo)*65535).astype(np.uint16); s8=lambda x: np.clip(np.round(x*127),-127,127).astype(np.int8)
teile=[P16.tobytes(),f.tobytes(),s8(no).tobytes(),s8(fl).tobytes(),np.c_[b8(ao),b8(dunkel),b8(hell),b8(stamm)].tobytes(),b8(K).tobytes()]
roh=b''.join(teile); geweih=[[q,[[round(float(x),2) for x in p] for p in o[::1]],[round(float(x),2) for x in r]] for q,o,r in GEW]
meta=dict(n=len(v),i=f.size,lo=[float(x) for x in lo],hi=[float(x) for x in hi],kopf=[[round(float(x),4) for x in w] for w in (HP,sK,u,d)],geweih=geweih)
open('hirschform.js','w').write('// Körper des liegenden Hirschs, erzeugt von skripte/form.py und netz.py. Nicht von Hand ändern.\n// Reihenfolge: Platz u16x3, Dreiecke u16, Normale i8x3, Strichrichtung i8x3, (Verschattung, dunkel, hell, Mähne) u8x4, Kopf u8\nexport const META = '+json.dumps(meta,separators=(',',':'))+';\nexport const DATEN = "'+base64.b64encode(roh).decode()+'";\n')
print(len(v),f.shape,len(roh)); 
