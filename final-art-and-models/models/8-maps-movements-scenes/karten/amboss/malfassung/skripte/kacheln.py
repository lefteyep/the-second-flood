"""Zwei kachelbare Flaechen der Amboss-Karte. python3 kacheln.py <zielordner>
platte_c/_n: 8 x 8 m geschmiedete, genietete Eisenplatten (R,G Normale nach OpenGL, B Rauheit); schlacke: R Krustenhoehe, G weicher Glutschein, B gemalte Zeichnung"""
import numpy as np,cv2,sys
from scipy.spatial import cKDTree
import flaechen as f
Z=sys.argv[1]; R=np.random.default_rng(8); ss=f.ss; misch=f.misch
def blur(a,s): k=int(s*3)+2; return cv2.GaussianBlur(np.pad(a,((k,k),(k,k))+((0,0),)*(a.ndim-2),'wrap'),(0,0),s)[k:-k,k:-k]
def normal(h,px): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*px/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*px/2; l=np.sqrt(gx*gx+gy*gy+1); return -gx/l,gy/l   # Bild nach unten = v nach unten, darum +gy
def zellen(n,px,warp=0,seed=0,streu=1.):
    r=np.random.default_rng(seed); a=int(n*n/px**2); P=r.random((a,2))*n; W=np.concatenate([P+[i*n,j*n] for i in(-1,0,1) for j in(-1,0,1)]); y,x=np.mgrid[0:n:2,0:n:2].astype(np.float32)
    if warp: y=y+(f.rausch(n,6,6,.55)[::2,::2]-.5)*warp; x=x+(f.rausch(n,6,6,.55)[::2,::2]-.5)*warp
    d,i=cKDTree(W).query(np.stack([y.ravel(),x.ravel()],1),2,workers=4); up=lambda q,m:cv2.resize(q.reshape(y.shape).astype(np.float32),(n,n),interpolation=m); return up((d[:,1]-d[:,0])/px,cv2.INTER_LINEAR),up(r.random(a)[i[:,0]%a],cv2.INTER_NEAREST)
def platten(n,warp,seed):
    r=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n].astype(np.float32); x=x+(f.rausch(n,5,4)-.5)*warp; y=(y+(f.rausch(n,5,4)-.5)*warp)%n; h=np.array([1.25,.8,1.45,1.0,1.3,.9,1.3]); ys=np.r_[0,np.cumsum(h/h.sum()*n)]; D=np.zeros((n,n),np.float32); I=np.zeros((n,n),np.int32); k=0
    for a,b in zip(ys[:-1],ys[1:]):
        w=r.uniform(1.5,3.4,4 if b-a>300 else 3); xs=np.r_[0,np.cumsum(w/w.sum()*n)]; o=r.uniform(0,n); X=(x+o)%n; j=np.clip(np.searchsorted(xs,X)-1,0,len(w)-1); s=(y>=a)&(y<b); d=np.minimum(np.minimum(X-xs[j],xs[j+1]-X),np.minimum(y-a,b-y)); D[s]=d[s]; I[s]=(k+j)[s]; k+=len(w)
    return D,I,k
def dreimal(o,p,q,w,dick):
    n=o.shape[0]
    for i in(-n,0,n):
        for j in(-n,0,n): cv2.line(o,(int((p[0]+i)*8),int((p[1]+j)*8)),(int((q[0]+i)*8),int((q[1]+j)*8)),int(w),dick,cv2.LINE_AA,3)
n=2048; px=n/8.; D,I,k=platten(n,px*.12,4); e=f.rausch(n,24,4); g=D+(e-.5)*px*.07; r=np.random.default_rng(9)
fase=ss(0,px*.075,g); fu=1-ss(px*.010,px*.040,g); lage=r.normal(0,.020,k).astype(np.float32)[I]; z1,_=zellen(n,px*.62,0,1); z2,_=zellen(n,px*.20,0,2); z1=np.clip(z1*1.3,0,1); z2=np.clip(z2*1.3,0,1); gro=f.rausch(n,3,6); fein=f.rausch(n,64,4)
m=((D>px*.17)&(D<px*.23)); y,x=np.nonzero(m); P=np.stack([x,y],1); r.shuffle(P); G=np.zeros((n,n),np.uint8); ni=np.zeros((n,n),np.float32); hof=ni.copy()
for p in P[:80000]:
    if G[p[1],p[0]]: continue
    cv2.circle(G,(int(p[0]),int(p[1])),int(px*.50),1,-1)
    if r.random()<.10: continue                                      # fehlender Niet
    cv2.circle(ni,(int(p[0]),int(p[1])),int(px*.060),1,-1,cv2.LINE_AA); cv2.circle(hof,(int(p[0]),int(p[1])),int(px*.10),1,-1,cv2.LINE_AA)
ni=np.sqrt(np.clip(blur(ni,px*.017),0,1)); hof=blur(hof,px*.03)
kr=np.zeros((n,n),np.uint8)
for _ in range(210): p=r.random(2)*n; a=r.normal(.5,.4)+r.choice([0,1.57]); l=px*r.uniform(.25,1.5); dreimal(kr,p,p+l*np.array([np.cos(a),np.sin(a)]),r.integers(60,230),1)
ri=np.zeros((n,n),np.uint8)
for _ in range(9):
    p=r.random(2)*n; a=r.uniform(0,6.28)
    for i in range(int(r.uniform(8,20))): a+=r.normal(0,.5); q=p+r.uniform(8,24)*np.array([np.cos(a),np.sin(a)]); dreimal(ri,p,q,255,3 if i<8 else 2); p=q
kr=kr.astype(np.float32)/255; ri=blur(ri.astype(np.float32)/255,.8)
h=(fase-1)*.045+lage*fase-z1*.030-z2*.009+(fein-.5)*.006+(gro-.5)*.05+ni*.040-ri*.03-kr*.003
A=f.kachel_je(f.schl,I,k,.8,3); S=f.kachel_je(f.stahl,I,k,.6,4); hell=np.clip(r.normal(1,.17,k),.62,1.4).astype(np.float32)[I][...,None]; c=np.array([.235,.222,.215],np.float32)*(.35+.65*A)*(.5+.5*S)*hell
kante=h-blur(h,px*.05); mulde=np.clip(-(h-blur(h,px*.22)),0,1); blank=ss(.003,.017,kante)*(.45+.55*ss(.35,.6,gro+.25*(e-.5))); c=misch(c,c*1.5+np.array([.20,.185,.165]),blank*.8)
c*=(1-.65*ss(.004,.035,mulde))[...,None]; rost=np.clip(ss(.50,.68,gro*.6+f.rausch(n,9,5)*.4)*(.35+.65*ss(.2,.75,A[...,0]))+hof*.55*(1-ni)+ri*.6+ss(px*.16,px*.02,g)*.0+(1-ss(px*.03,px*.16,g))*.35*ss(.4,.6,gro),0,1); RO=np.array([.33,.125,.045],np.float32); c=misch(c,c*.35+RO*(.45+.75*fein[...,None]),rost*.72*(1-.7*blank)); c=misch(c,np.array([.030,.026,.024],np.float32),fu*.92); c=misch(c,np.array([.02,.017,.015],np.float32),ri*.7); c*=(1+kr*.8*(1-rost))[...,None]
nx,ny=normal(blur(h,2.),px); li=np.clip(nx*-.5+ny*.8,-.5,.6); c*=(1+li*.5)[...,None]; rau=.50-.20*blank+.34*rost+.10*(1-z1)-.08*S[...,0].clip(0,1.3)+fu*.3; nx,ny=normal(h,px)
w=lambda name,a,q:cv2.imwrite(f'{Z}/{name}.webp',(np.clip(a,0,1)[:,:,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q]); w('platte_c',c,88); w('platte_n',np.stack([nx*.62+.5,ny*.62+.5,rau],-1),90); print('platte %.3f'%c.mean())
# Schlacke, 1024 fuer 44 m: grosse Schollen mit ausgefransten Raendern, viele Spalten zugewachsen
n=1024; a,ia=zellen(n,n/6.2,75,31); b,ib=zellen(n,n/15,40,32); no=f.rausch(n,5,6,.6); fe=f.rausch(n,30,5,.6); zu=ss(.44,.60,no); sp=a+zu*.42+(fe-.5)*.13; sp2=b+.16+ss(.30,.52,no)*.6+(fe-.5)*.10
rand=ss(.015,.20,sp); rand2=ss(.0,.14,sp2); H=rand*(.55+.30*ia+.15*ib*rand2)*(.72+.28*rand2)+(fe-.5)*.16*rand+.10*rand*ss(.30,.05,sp); glut=np.clip(np.exp(-np.clip(sp,0,9)*13)*1.05+np.exp(-np.clip(sp2,0,9)*16)*.45,0,1); glut=np.clip(glut*.62+blur(glut,7)*.55+blur(glut,24)*.45,0,1)
t=cv2.resize(f.schl,(n,n),interpolation=cv2.INTER_AREA)@np.array([.3,.59,.11],np.float32); t=t/blur(t,60)*.5; w('schlacke',np.stack([np.clip(H,0,1),glut,np.clip(t,0,1)],-1),88)
cv2.imwrite('/tmp/k.jpg',np.hstack([cv2.imread(f'{Z}/platte_c.webp')[:1024,:1024],cv2.imread(f'{Z}/platte_n.webp')[:1024,:1024],np.repeat((np.clip(H,0,1)*255).astype(np.uint8)[...,None],3,2),np.repeat((glut*255).astype(np.uint8)[...,None],3,2)])[::2,::2])
