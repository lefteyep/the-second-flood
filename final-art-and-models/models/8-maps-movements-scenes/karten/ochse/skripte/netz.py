# Schreibt ochsenform.js: Rumpf und Kopf als Netze mit Strichrichtung, Verschattung, Flecken; Stirnplatte, Hörner als Linien
import sys,json,base64; from form import *; from skimage.measure import marching_cubes; import fast_simplification as fs, trimesh
@njit(parallel=True,fastmath=True)
def gitter(A,i0,i1,o,s,nx,ny,nz):
    G=np.zeros((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): G[i,j,k]=feld(o[0]+i*s,o[1]+j*s,o[2]+k*s,A,i0,i1)
    return G
def haut(i0,i1,o,e,s,ziel):
    o=V(*o); n=[int((b-a)/s)+1 for a,b in zip(o,e)]; G=gitter(A,i0,i1,o,s,*n); v,f,_,_=marching_cubes(G,0.); v=v*s+o; f=f[:,::-1]
    v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=ziel,agg=5); m=trimesh.Trimesh(v,f,process=True); m=max(m.split(only_watertight=False),key=lambda q:len(q.faces))
    v=np.array(m.vertices,float); f=np.array(m.faces); f=f[:,::-1] if m.volume<0 else f; return v,f,m.edges_unique
@njit(parallel=True,fastmath=True)
def eig(v,A,i0,i1,FL):
    n=len(v); M=len(A); no=np.zeros((n,3)); fl=np.zeros((n,3)); zo=np.zeros((n,5)); ao=np.ones(n); e=.4
    for i in prange(n):
        x,y,z=v[i]; a=feld(x+e,y,z,A,i0,i1)-feld(x-e,y,z,A,i0,i1);b=feld(x,y+e,z,A,i0,i1)-feld(x,y-e,z,A,i0,i1);c=feld(x,y,z+e,A,i0,i1)-feld(x,y,z-e,A,i0,i1);l=math.sqrt(a*a+b*b+c*c)+1e-9; no[i]=np.array((a/l,b/l,c/l))
        for q in range(i0,i1):
            if A[q,12]>.5 and A[q,12]<1.5: continue
            w=math.exp(-max(feld(x,y,z,A[q:q+1],0,1),-6.)/5.)
            for k in range(3): fl[i,k]+=w*FL[q,k]
            zo[i,int(FL[q,3])]+=w
        for s in (3.,8.,18.): ao[i]*=min(1.,max(.3,.3+.7*feld(x+no[i,0]*s,y+no[i,1]*s,z+no[i,2]*s,A,0,M)/s))
    return no,fl,zo,ao
b8=lambda x: np.clip(np.round(x*255),0,255).astype(np.uint8); s8=lambda x: np.clip(np.round(x*127),-127,127).astype(np.int8)
st=lambda x,y,t: np.clip((t-x)/(y-x),0,1)**2*(3-2*np.clip((t-x)/(y-x),0,1))
META={}; roh=b''
def fertig(name,v,f,E,i0,i1,flecken):
    global roh
    no,fl,zo,ao=eig(v,A,i0,i1,FL); zo/=zo.sum(1)[:,None]+1e-9
    if name=='rumpf': fl+=no*np.array([1,0,1])*.4+np.c_[np.zeros(len(v)),-.5*np.ones(len(v)),np.zeros(len(v))]
    for _ in range(12):
        fl-=no*(fl*no).sum(1)[:,None]; fl/=np.linalg.norm(fl,axis=1)[:,None]+1e-9; g=fl.copy(); np.add.at(g,E[:,0],fl[E[:,1]]); np.add.at(g,E[:,1],fl[E[:,0]]); fl=g
    fl-=no*(fl*no).sum(1)[:,None]; fl/=np.linalg.norm(fl,axis=1)[:,None]+1e-9
    dunkel,hell,behang=flecken(v,no,zo); assert len(v)<65536
    lo,hi=v.min(0),v.max(0); t=[np.round((v-lo)/(hi-lo)*65535).astype(np.uint16),f.astype(np.uint16),s8(no),s8(fl),np.c_[b8(ao),b8(dunkel),b8(hell),b8(behang)]]
    META[name]=dict(n=len(v),i=f.size,lo=[float(x) for x in lo],hi=[float(x) for x in hi]); roh+=b''.join(x.tobytes() for x in t); print(name,len(v),len(f))
def rumpf(v,no,zo):
    huf=st(-113,-117,v[:,1])*zo[:,3]; behang=st(-4,-20,v[:,1])*np.maximum(st(-86,-70,v[:,1])*(1-zo[:,3]),zo[:,3]*.8*st(-111,-104,v[:,1])); return huf,zo[:,1]*.55,np.maximum(behang,zo[:,1])
def kopf(v,no,zo):
    a,b,c=(v-HP)@s/BR,(v-HP)@u,(v-HP)@d; c=np.where(c<14,c,14+(c-14)/KU); aa=abs(a); ab=lambda p,r0,r1: st(r1,r0,np.sqrt(((np.c_[aa,b,c]-p)**2).sum(1))); vorn=st(48,54,c+b*.15)*0+st(48.5,53,(v-HP)@d+b*.10)
    dunkel=np.maximum.reduce([vorn*.95,ab([20,2,23.5],3.4,6.5),st(1.8,.5,abs(b+13.2-.0*c))*st(38,46,(v-HP)@d)*.9]); hell=np.maximum.reduce([st(34,42,c)*st(52,47,c)*.55,ab([20,2,23.5],7,12)*.35,zo[:,4]*.4])
    return dunkel,np.clip(hell-dunkel,0,1),np.clip(zo[:,1]*1.2+st(18,2,c)*.4+st(46,30,c)*.34*(1-dunkel),0,1)
v,f,E=haut(0,n_rumpf,(-112,-146,-172),(112,20,135),1.3,46000); drin=(v[:,2]>-94)&(v[:,1]>-3.2); v[drin,1]=-3.2; fertig('rumpf',v,f,E,0,n_rumpf,rumpf)
v,f,E=haut(n_rumpf,n_kopf,(-60,-125,-205),(60,20,-95),.8,44000); fertig('kopf',v,f,E,n_rumpf,n_kopf,kopf)
# Stirnplatte: Gitter, von vorn auf den Kopf gelegt
NA,NC=29,33; pl=[]
for j in range(NC):
    for i in range(NA):
        a=(i/(NA-1)*2-1)*17.5; c=3+j/(NC-1)*33; b=40.
        for _ in range(90):
            q=H(a,b,c); D=feld(*q,A,n_rumpf,n_kopf)-1.3
            if D<.03: break
            b-=D*.8
        pl.append([float(round(x,2)) for x in H(a,b,c)])
META['platte']=dict(na=NA,nc=NC,p=pl); META['kopf'].update(achse=[[float(round(x,4)) for x in w] for w in (HP,s,u,d)]); META['augen']=[[float(round(x,2)) for x in q] for q in AUGE]
META['horn']=[[[[float(round(x,2)) for x in p] for p in o],[float(round(x,2)) for x in r]] for o,r in HORN]
META['bart']=[]
open('ochsenform.js','w').write('// Körper des wandernden Bergs, erzeugt von skripte/form.py und netz.py. Nicht von Hand ändern.\n// Je Netz: Platz u16x3, Dreiecke u16, Normale i8x3, Strichrichtung i8x3, (Verschattung, dunkel, hell, Behang) u8x4\nexport const META = '+json.dumps(META,separators=(',',':'))+';\nexport const DATEN = "'+base64.b64encode(roh).decode()+'";\n')
