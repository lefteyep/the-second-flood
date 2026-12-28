# Kopf und Hals des Stahlfalken: glatter Grundkörper als Abstandsfeld (Schnabel, Brauen, Augenhöhlen), darauf einzeln gelegte Stahlfedern. -> neu/game/js/render/arena/falkenform.js
# Meter der Karte, y=0 ist der Boden. a rechts, f nach vorn (Süden, zur Kamera), u hoch; der Kopf ist angehoben und blickt auf das Feld.
import sys,json,base64,math,numpy as np; sys.path.insert(0,'/root/work/kiefer3d' if len(sys.argv)<2 else sys.argv[1])
import form as F0; from form import feld,packe,njit,prange,V
from skimage.measure import marching_cubes; import fast_simplification as fs, trimesh
W0=math.radians(27); Z0,Y0=-19.0,-5.2; S=1.12
def H(a,f,u): a,f,u=a*S,f*S,u*S; return np.array([a,Y0+f*math.sin(W0)+u*math.cos(W0),Z0+f*math.cos(W0)-u*math.sin(W0)])
F0.P=[]; F0.FL=[]; F0.ZONE=0
def h(a,b,ra,rb,k=1.2,s=(1,1,1),art=0): F0.add(H(*a),H(*b),ra*S,rb*S,k,s,art)
def zug(P,R,k,s=(1,1,1),n=6,art=0):
    o,r=F0.glatt([H(*p) for p in P],[q*S for q in R],n); F0.kette(o,r,k,s,art)
h((0,-15.5,.6),(0,-20.5,.2),7.2,8.0,3,(1.10,.92,1)); h((0,-9.5,1.0),(0,-15,1.4),4.3,6.6,2.5,(1.12,.92,1))   # Hirnschädel, Stirn
h((0,-22,-2),(0,-34,-7),8.6,11.5,4,(1.12,1,1)); h((0,-34,-7),(0,-46,-15),11.5,13.5,4,(1.15,1,1))                  # Hals
for q in (-1,1): h((q*4.2,-10.5,-3.0),(q*6.4,-19,-3.6),2.9,4.6,2.2)                                               # Backen
F0.ZONE=1                                                                                                         # Schnabel
zug([(0,-10.5,.8),(0,-6.5,1.5),(0,-2.8,.7),(0,-.3,-2.1),(0,.35,-5.0),(0,-.55,-7.4)],[3.9,3.45,2.75,1.95,1.05,.04],.5,(.80,1,1),8)
zug([(0,-10,-3.7),(0,-5.8,-4.1),(0,-2.9,-4.5)],[2.7,1.85,.55],.35,(.86,.8,1),5)
zug([(0,-9.5,3.9),(0,-5.4,4.75),(0,-2.0,3.0),(0,.95,-.6),(0,1.45,-4.2)],[.7,.62,.52,.40,.15],.55,(1,1,1),6)       # First
for q in (-1,1):
    zug([(q*3.6,-11.5,-2.2),(q*3.05,-6.6,-2.3),(q*2.05,-2.7,-2.75),(q*1.2,-1.0,-3.7)],[.40,.36,.30,.1],.25,(1,1,1),5)       # Schneide des Oberschnabels
    zug([(q*4.4,-11.5,-3.25),(q*3.3,-6.6,-3.35),(q*2.0,-2.6,-3.7)],[.42,.34,.24],.25,(1,1,1),5,1)                                  # Mundspalt
    h((q*2.6,-6.9,1.7),(q*2.9,-7.9,1.9),.62,.75,.3,(1,1,1),1)                                                       # Nasenloch
F0.ZONE=2                                                                                                         # Brauen: scharfe Kante, zornig nach innen gezogen
for q in (-1,1):
    zug([(q*1.9,-6.0,2.4),(q*4.3,-8.2,2.75),(q*6.9,-11.0,3.4),(q*8.4,-13.6,3.7),(q*9.0,-16.5,3.4)],[.7,1.2,1.25,.95,.2],.55,(1,.85,1),7)
F0.ZONE=0
for q in (-1,1): h((q*7.6,-11.0,.9),(q*8.6,-12.4,1.0),2.75,2.4,.6,(1,.82,1.1),1)                                  # Augenhöhle
KOPF,FL=packe(F0.P,F0.FL)
AUGE=[H(q*6.0,-11.6,.75) for q in (-1,1)]; AR=1.95*S
@njit(parallel=True,fastmath=True)
def gitter(A,N,o,s,nx,ny,nz):
    G=np.zeros((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): G[i,j,k]=feld(o[0]+i*s,o[1]+j*s,o[2]+k*s,A,0,N)
    return G
@njit(parallel=True,fastmath=True)
def eig(v,A,N,Z,e):
    n=len(v); no=np.zeros((n,3)); zo=np.zeros((n,3))
    for i in prange(n):
        x,y,z=v[i]; a=feld(x+e,y,z,A,0,N)-feld(x-e,y,z,A,0,N);b=feld(x,y+e,z,A,0,N)-feld(x,y-e,z,A,0,N);c=feld(x,y,z+e,A,0,N)-feld(x,y,z-e,A,0,N);l=math.sqrt(a*a+b*b+c*c)+1e-9; no[i]=np.array((a/l,b/l,c/l))
        for q in range(N):
            if A[q,12]>.5: continue
            zo[i,int(Z[q])]+=math.exp(-max(feld(x,y,z,A[q:q+1],0,1),-1.)*5.)
    return no,zo
@njit(parallel=True,fastmath=True)
def schatten(v,no,A,N,S):
    ao=np.ones(len(v))
    for i in prange(len(v)):
        for s in S: ao[i]*=min(1.,max(.22,.22+.78*feld(v[i,0]+no[i,0]*s,v[i,1]+no[i,1]*s,v[i,2]+no[i,2]*s,A,0,N)/s))
    return ao
N=len(KOPF); s=.20; lo=V(-17,-34,-68); hi=V(17,4,-15); q=[int((b-a)/s)+1 for a,b in zip(lo,hi)]
v,f,_,_=marching_cubes(np.pad(gitter(KOPF,N,lo,s,*q),1,constant_values=1.),0.); v=(v-1)*s+lo; f=f[:,::-1]
m=trimesh.Trimesh(*fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=26000,agg=4),process=True); v=np.array(m.vertices,float); f=np.array(m.faces)
if m.volume<0: f=f[:,::-1]
no,zo=eig(v,KOPF,N,FL[:,3],.09); zo/=zo.sum(1)[:,None]+1e-9; ao=schatten(v,no,KOPF,N,np.array([.5,1.4,3.5]))
T=[(v,no,f,np.c_[ao,np.where(zo[:,1]>.5,.5,.25 if 0 else 0.),np.zeros(len(v)),np.full(len(v),.5)])]
for c in AUGE:   # Augen
    k=trimesh.creation.icosphere(3,AR); p=np.array(k.vertices); T.append((p+c,p/AR,np.array(k.faces),np.c_[np.ones(len(p)),np.ones(len(p)),np.zeros(len(p)),np.full(len(p),.5)]))
# ---- Federn: Reihen um die Achse, von vorn nach hinten, jede auf die Fläche gesetzt, Spitze nach hinten und etwas abgehoben
def strahl(o,d):
    t=0.
    for _ in range(90):
        p=o+d*t; e=feld(p[0],p[1],p[2],KOPF,0,N)
        if e<.01: return p
        t+=max(e*.8,.01)
        if t>40: return None
def nrm(p,e=.4):
    g=np.array([feld(*(p+e*d),KOPF,0,N)-feld(*(p-e*d),KOPF,0,N) for d in np.eye(3)]); return g/np.linalg.norm(g)
R=np.random.default_rng(3); n_f=0; fw=H(0,1,0)-H(0,0,0); fw/=np.linalg.norm(fw)
def feder(p,g,zur,L,B,heb,drall=0.):
    global n_f
    seit=np.cross(g,zur); seit/=np.linalg.norm(seit); zur=zur+seit*drall; zur/=np.linalg.norm(zur); nl,nq=7,4; P=[];D=[]
    for i in range(nl+1):
        t=i/nl; w=B*.5*(min(1,.70+1.0*t) if t<.36 else max(0.,1-((t-.36)/.64)**1.75)); ho=.10+heb*t+.10*L*(t-t*t)*.55
        for j in range(nq+1):
            x=j/nq*2-1; P.append(p+zur*L*t+seit*w*x+g*(ho*1.0+.22*B*(1-abs(x)**1.1)*(1-.6*t))); D.append((1.,0.,t,(x+1)/2))
    P=np.array(P); I=[]
    for i in range(nl):
        for j in range(nq): k=i*(nq+1)+j; I+=[(k,k+1,k+nq+1),(k+1,k+nq+2,k+nq+1)]
    I=np.array(I); k=trimesh.Trimesh(P,I,process=False); vn=np.array(k.vertex_normals)
    if (vn@g).mean()<0: I=I[:,::-1]; vn=-vn
    D=np.array(D); D[:,0]=np.clip(.30+1.05*D[:,2],0,1); T.append((P,vn,I,D)); n_f+=1
reihe=0; ff=-7.6
while ff>-44:
    k=min(1.,(-ff-9)/26); L=3.3+10.4*k; B=1.45+3.2*k; um=2*math.pi*(5+6.5*k); n=int(um/(B*.74)); mitte=H(0,ff,.6-max(0,-ff-20)*.40)
    for i in range(n):
        w=2*math.pi*(i+.5*(reihe%2)+R.uniform(-.08,.08))/n; d=(H(math.cos(w),0,math.sin(w))-H(0,0,0)); d/=np.linalg.norm(d)
        if d[1]<-.86: continue
        p=strahl(mitte+d*30,-d)
        if p is None or any(np.linalg.norm(p-c)<AR*(2.3 if p[2]>c[2]+.4 and p[1]<c[1]+1.4 else 1.62 if p[1]<c[1]+1.5 else 1.0) for c in AUGE): continue
        g=nrm(p); z=-fw-g*np.dot(-fw,g); z/=np.linalg.norm(z); e=np.array([z_ for z_ in eig(p[None],KOPF,N,FL[:,3],.09)[1][0]]); e/=e.sum()+1e-9
        if e[1]>.30 or (e[2]>.5 and ff>-7.4): continue
        feder(p,g,z,L*R.uniform(.88,1.12)*1,B*R.uniform(.92,1.08),.09*L*R.uniform(.7,1.3)+(.22*L if abs(d[0])>.8 and k>.4 else 0),R.uniform(-.10,.10)); 
    ff-=(1.15+3.2*k); reihe+=1
P=np.vstack([t[0] for t in T]); NO=np.vstack([t[1] for t in T]); D=np.vstack([t[3] for t in T]); o=0; I=[]
for t in T: I.append(t[2]+o); o+=len(t[0])
I=np.vstack(I); assert len(P)<65536,len(P)
print('Federn',n_f,'Punkte',len(P),'Dreiecke',len(I),'von',P.min(0).round(1),'bis',P.max(0).round(1),'Augen',[c.round(1).tolist() for c in AUGE])
if __name__=='__main__':
    a,b=P.min(0),P.max(0); P16=np.round((P-a)/(b-a)*65535).astype(np.uint16); b8=lambda x: np.clip(np.round(x*255),0,255).astype(np.uint8); s8=lambda x: np.clip(np.round(x*127),-127,127).astype(np.int8)
    t=P16.tobytes()+I.astype(np.uint16).tobytes()+s8(NO).tobytes()+b8(D).tobytes(); META=dict(n=len(P),i=int(I.size),lo=[round(float(x),4) for x in a],hi=[round(float(x),4) for x in b],augen=[[round(float(x),2) for x in c] for c in AUGE])
    open('neu/game/js/render/arena/falkenform.js','w').write('// Kopf und Hals des Stahlfalken, erzeugt von skripte/form.py. Nicht von Hand ändern.\n// Platz u16x3, Dreiecke u16, Normale i8x3, (Verschattung, 0 Feder .5 Schnabel 1 Auge, längs, quer) u8x4\nexport const META = '+json.dumps(META)+';\nexport const DATEN = "'+base64.b64encode(t).decode()+'";\n')
    np.savez('/tmp/falke.npz',P=P,I=I,N=NO,D=D)
