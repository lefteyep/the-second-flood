"""Ruine der Nightsworn-Kaserne: zerlegt die fertige Stufe 2 in ihre einzelnen Steine und lässt sie einstürzen. Gleiche Bilder wie Stufe 2 (elfu2).
python3 src/ruine_untote.py <BarracksUndead2.glb> <bau_untote.json>"""
import sys,json,struct,base64,subprocess,cv2,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
GLB,BAU=sys.argv[1:3]; e64=lambda a:base64.b64encode(a.tobytes()).decode()
b=open(GLB,'rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); D=b[28+k:]
vw=lambda i:D[j['bufferViews'][i].get('byteOffset',0):][:j['bufferViews'][i]['byteLength']]; pr=j['meshes'][0]['primitives'][0]
def ac(i): a=j['accessors'][i]; return np.frombuffer(vw(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
p,n,uv,ix=[ac(i) for i in(pr['attributes']['POSITION'],pr['attributes']['NORMAL'],pr['attributes']['TEXCOORD_0'],pr['indices'])]; ix=ix.reshape(-1,3).astype(int); p=p*1.18
uv=np.stack([uv[:,0],1-uv[:,1]],1); uv=uv-np.floor(uv.min(0)+1e-4)
bild=lambda q:cv2.imdecode(np.frombuffer(vw(j['images'][j['textures'][q]['source']]['bufferView']),np.uint8),-1); m=j['materials'][0]
E=bild(m['emissiveTexture']['index']).max(-1); T=bild(m['extras']['teamMask']); T=T if T.ndim==2 else T[...,0]; C=bild(m['pbrMetallicRoughness']['baseColorTexture']['index']).mean(-1)
_,w=np.unique(np.round(p,4),axis=0,return_inverse=True); t=w.ravel()[ix]; N=t.max()+1
nc,l=connected_components(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(N,N)),False); K=l[t[:,0]]; O=np.argsort(K,kind='stable'); S=np.r_[0,np.cumsum(np.bincount(K,minlength=nc))]
r=np.random.default_rng(11)
def rausch(x,z): return .5*np.sin(x*1.7+z*.6+1)+.3*np.sin(x*3.9-z*3.1)+.2*np.sin(x*8.3+z*7.1)
def halde(x,z):                                                  # Schutt: Haufen im Schiff, Fächer nach rechts vorn, wo die Wand und der Turm brachen
    a=1.25*np.exp(-((x-.5)/1.9)**2-((z+.4)/2.6)**2); f=1.0*np.exp(-((x-4.3)/1.5)**2-((z-1.9)/1.6)**2); h=.55*np.exp(-((x+3.9)/1.5)**2-((z+4.6)/1.3)**2); return np.maximum(a+f+h+.22*rausch(x,z)*(a+f+h>.18)-.10,0)
def bruch(x,z):                                                  # so hoch steht die Mauer noch
    a=np.arctan2(z,x); h=2.95+.75*np.sin(a*2+2.4)+.45*np.sin(a*5+1)+.30*np.sin(a*13); h=h+1.5*np.exp(-((x+3)/1.6)**2-((z+3.6)/1.8)**2); return h-2.6*np.exp(-((x-3.6)/1.9)**2-((z-1.9)/2.1)**2)
def dreh(ax,w): a=np.asarray(ax,float); a/=np.linalg.norm(a); k=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(w)*k+(1-np.cos(w))*k@k
V=[];M=[];X=[];J=[];o=0; zahl=dict(steht=0,liegt=0,weg=0)
def leg(tri,P2,R):
    global o
    u,i=np.unique(tri,return_inverse=True); V.append(P2(p[u])); M.append(n[u]@R.T); X.append(uv[u]); J.append(i.reshape(-1,3)+o); o+=len(u)
probe=lambda B,q:B[(np.clip(1-q[:,1],0,.9999)*B.shape[0]).astype(int),(np.clip(q[:,0],0,.9999)*B.shape[1]).astype(int)].astype(float).mean()
hell_=lambda um:probe(C,um)
# Die Mauersteine der Kaserne sind nur Vorderseiten und sähen gefallen wie Scherben aus: lose Steine und Schindeln kommen als Vielfache der Bauteile Quader und Schiefer
STEHT=[]; LOSE={'Bruchstein0':[],'Bruchstein1':[],'Schiefer':[]}
def lose(teil,ort,R,gr): A=R@np.diag(gr); LOSE[teil].append(np.c_[A,ort-A[:,0]*.5].ravel())   # beide Teile gehen in x von 0 bis 1
def bruchstein(sd):                                              # gebrochener Quader, x 0 bis 1, y und z -.5 bis .5: 44 Dreiecke
    q=np.random.default_rng(sd); e={}; P_=[];U_=[]
    for t in np.ndindex(2,2,2):
        g=np.array(t)*2-1; w=.5*(1-q.random(3)*.10); k=.07*(.6+q.random()*(2.4 if q.random()<.3 else .8)); e[tuple(g)]=[g*w-np.where(np.arange(3)==a,0,g*k*np.array([.6,1.1,.9])) for a in range(3)]
    def d3(A,B,D,N):
        if np.cross(B-A,D-A)@N<0: B,D=D,B
        a=int(np.argmax(np.abs(N)+[0,.01,.02]))
        for v in(A,B,D): P_.append(v+[.5,0,0]); U_.append(np.array([v[(a+1)%3],v[(a+2)%3]])*.45+.5)
    def K(a,u,x,y,z): t=[0]*3; t[a]=x; t[(a+1)%3]=y; t[(a+2)%3]=z; return e[tuple(t)][u]
    for a in range(3):
        for x in(1,-1):
            N=np.zeros(3); N[a]=x; A=[K(a,a,x,*t) for t in((1,1),(1,-1),(-1,-1),(-1,1))]; d3(A[0],A[1],A[2],N); d3(A[0],A[2],A[3],N)
            for y in(1,-1): m_=(a+1)%3; N2=N.copy(); N2[m_]=y; A=[K(a,a,x,y,1),K(a,a,x,y,-1),K(a,m_,x,y,-1),K(a,m_,x,y,1)]; d3(A[0],A[1],A[2],N2); d3(A[0],A[2],A[3],N2)
    for t,v in e.items(): d3(*v,np.array(t,float))
    P_,U_=np.array(P_),np.array(U_); F_=np.cross(P_[1::3]-P_[::3],P_[2::3]-P_[::3]); F_/=np.linalg.norm(F_,axis=1,keepdims=True)+1e-9
    return {'g':'quader','fest':1.05,'p':e64(np.round(P_/1.05*32767).astype('<i2')),'n':e64(np.round(np.repeat(F_,3,0)*127).astype(np.int8)),'uv':e64(np.round(U_*65535).astype('<u2')),'i':e64(np.arange(len(P_)).astype('<u2'))}
def offen(q):                                                    # Anteil der Kanten ohne Nachbarfläche
    t_=t[O[S[q]:S[q+1]]]; a=np.sort(np.concatenate([t_[:,[0,1]],t_[:,[1,2]],t_[:,[2,0]]]),1); _,c=np.unique(a,axis=0,return_counts=True); return (c==1).mean()
def neigung(x,z): e=.15; nx=(halde(x+e,z)-halde(x-e,z))/(2*e); nz=(halde(x,z+e)-halde(x,z-e))/(2*e); return dreh([nz,0,-nx],min(np.arctan(np.hypot(nx,nz)),.75)) if abs(nx)+abs(nz)>.02 else np.eye(3)
for q in range(nc):
    tri=ix[O[S[q]:S[q+1]]]; 
    if not len(tri): continue
    Q=p[tri].reshape(-1,3); lo,hi=Q.min(0),Q.max(0); c=(lo+hi)/2; g=hi-lo; um=uv[tri].mean(1); innen=abs(c[0])<3.5 and -4.4<c[2]<4.7; x,y,z=c
    if len(tri)<=60 and np.linalg.norm(p[tri]-p[np.roll(tri,1,1)],axis=2).max()>2 and probe(T,um)<120 and hell_(um)<55: zahl['weg']+=1; continue     # Mauerkern (große glatte Flächen)
    if probe(E,um)>50: zahl['weg']+=1; continue                  # Kerzen und Fensterlicht sind aus
    if probe(T,um)>120:                                          # Tücher: das Dachtuch sinkt auf den Schutt, eines hängt noch, der Rest ist fort
        if len(tri)>900:
            def sinkt(P,c=c): s=P.copy(); s[:,0]=c[0]+(P[:,0]-c[0])*.92; s[:,2]=P[:,2]+1.0; s[:,1]=halde(s[:,0],s[:,2])+.34+.10*np.sin(P[:,0]*3.1+P[:,2]*1.9)+.05*(P[:,1]-c[1]); return s
            leg(tri,sinkt,np.eye(3)); zahl['liegt']+=1
        elif x<-2 : leg(tri,lambda P:P,np.eye(3)); zahl['steht']+=1
        else: zahl['weg']+=1
        continue
    gang=x<-4.5 or z<-5.2 or (x>4.5 and z<-.8)                    # Kolonnade: links und hinten links steht sie, rechts ist sie umgefallen
    if gang:
        steht=(x<-4.4 and z<.9) or (z<-5.2 and x<-1.9) or (y<.6) or (g[1]>2.5 and g[0]<.9 and g[2]<.9 and r.random()<.35)
        if y>3.35 and not ((x<-4.4 and z<-1.5) or (z<-5.2 and x<-3.4)): steht=False
    elif x>3.7 and -.8<z<2.4: steht=y<1.15+.5*np.sin(x*5+z*3)     # Turm bis auf den Stumpf fort
    elif innen or abs(x)<4.6: steht=c[1]+.25*g[1]<bruch(x,z) and not (y>3.4 and abs(x)<2.6 and z<4)
    else: steht=y<.7
    of=offen(q); klein=max(g)<.95; dunkel=hell_(um)<62
    if steht and innen and y>3.0 and z<4.2: steht=False                # Traufe und Dach
    if steht and klein and of>.06 and .55<y<3.4 and not dunkel and np.sort(g)[1]>.16:
        fn=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]]).sum(0); fn[1]=0; L_=np.linalg.norm(fn)
        if L_>1e-4:
            fn/=L_; tg=np.array([fn[2],0,-fn[0]]); R=np.stack([tg,[0,1,0],fn],1); a=(Q-c)@tg; tief=.50; STEHT.append((c[1],c+fn*(((Q-c)@fn).max()-tief/2),R@dreh(r.normal(size=3),r.normal(0,.02+.05*(y>2))),np.array([np.ptp(a)+.03,g[1]+.03,tief]))); zahl['steht']+=1; continue
    if steht:
        R=np.eye(3); d=np.zeros(3)
        if y>1.2 and max(g)<1.4: R=dreh(r.normal(size=3),r.normal(0,.035)); d=r.normal(0,.012,3)
        leg(tri,lambda P,c=c,R=R,d=d:(P-c)@R.T+c+d,R); zahl['steht']+=1; continue
    if of>.10 and not klein and np.sort(g)[0]<.6 and max(g)<2.2: klein=True
    gs=np.sort(g); schiefer=klein and gs[0]<.17 and hell_(um)<82
    if gs[1]<.10 or (gs[1]<.22 and gs[2]>1.3) or (of>.10 and not klein) or r.random()<(.62 if schiefer else .60 if klein else 0) or (not klein and gs[0]<.12): zahl['weg']+=1; continue
    if gang: s=np.sign(x) if abs(x)>4.5 else 0; zx,zz=(x+s*r.uniform(-.9,.5),z+r.uniform(-.5,.5)) if s else (x+r.uniform(-.5,.5),z+r.uniform(-.4,.9))
    elif x>3.7: zx,zz=x+r.normal(-.1,1.0),z+1.4+r.normal(0,1.3)
    elif r.random()<.72: zx,zz=x*.62+r.normal(.2,.9),z*.72+r.normal(-.2,1.0)
    else: a=r.uniform(-.7,1.3); zx,zz=2.6+np.cos(a)*r.uniform(.3,3.3),1.0+np.sin(a)*r.uniform(.3,3.6)
    zx=np.clip(zx,-6.0,6.5); zz=np.clip(zz,-6.4,6.0)
    if klein:
        R=neigung(zx,zz)@dreh([0,1,0],r.uniform(0,6.28))
        if schiefer: lose('Schiefer',np.array([zx,halde(zx,zz)+r.uniform(.03,.10),zz]),R@dreh(r.normal(size=3),r.normal(0,.16)),np.array((.62,.05,.40))*r.uniform(.8,1.15))
        else: gr=np.array((r.uniform(.42,.80),r.uniform(.26,.38),r.uniform(.30,.50)))*r.choice([1,.8,.55],p=[.5,.3,.2]); lose(f'Bruchstein{r.integers(2)}',np.array([zx,halde(zx,zz)+gr[1]*r.uniform(0,.45),zz]),R@dreh(r.normal(size=3),r.normal(0,.28)),gr)
        zahl['liegt']+=1; continue
    flach=int(np.argmin(g)); R=np.eye(3)                          # liegt auf seiner flachsten Seite
    if flach!=1: R=dreh([0,0,1] if flach==0 else [1,0,0],np.pi/2*r.choice([-1,1]))
    R=dreh([0,1,0],r.uniform(-.5,.5) if gang else r.uniform(0,6.28))@R; e=.12; nx=(halde(zx+e,zz)-halde(zx-e,zz))/(2*e); nz=(halde(zx,zz+e)-halde(zx,zz-e))/(2*e)
    if abs(nx)+abs(nz)>.02: R=dreh([nz,0,-nx],min(np.arctan(np.hypot(nx,nz)),.75))@R
    R=dreh(r.normal(size=3),r.normal(0,.10))@R
    q_=(Q-c)@R.T; h=halde(zx,zz)-np.quantile(q_[:,1],.10)-.02+(r.uniform(.02,.07) if klein else 0); ort=np.array([zx,h,zz]); leg(tri,lambda P,c=c,R=R,ort=ort:(P-c)@R.T+ort,R); zahl['liegt']+=1
# Steine ohne Halt darunter fallen auf den Schutt
halt=[]; fallen=0
for y,ort,R,gr in sorted(STEHT,key=lambda a:a[0]):
    if y<1.0 or any(.12<y-h[1]<.62 and abs((ort-h)@R[:,0])<(gr[0]+b_)/2-.10 and abs((ort-h)@R[:,2])<.4 for h,b_ in halt): halt.append((ort,gr[0])); lose(f'Bruchstein{r.integers(2)}',ort,R,gr)
    else: fallen+=1; x_,z_=ort[0]*.7,ort[2]*.75; lose(f'Bruchstein{r.integers(2)}',np.array([x_,halde(x_,z_)+.12,z_]),neigung(x_,z_)@dreh([0,1,0],r.uniform(0,6.28))@dreh(r.normal(size=3),r.normal(0,.3)),gr*np.array([1,1,.75]))
print('stehen',len(halt),'ohne Halt',fallen)
# Schuttkern: dunkler Mörtel unter den Steinen
u=uv[ix].mean(1); hell=C[(np.clip(1-u[:,1],0,.9999)*C.shape[0]).astype(int),(np.clip(u[:,0],0,.9999)*C.shape[1]).astype(int)]; A=np.linalg.norm(np.cross(uv[ix[:,1]]-uv[ix[:,0]],uv[ix[:,2]]-uv[ix[:,0]]),axis=1) if 0 else abs(np.cross(np.c_[uv[ix[:,1]]-uv[ix[:,0]],np.zeros(len(ix))],np.c_[uv[ix[:,2]]-uv[ix[:,0]],np.zeros(len(ix))])[:,2]); kand=np.where((hell>38)&(hell<60))[0]; f=ix[kand[np.argmax(A[kand])]]
G=np.arange(-6.6,6.61,.33); xx,zz=np.meshgrid(G,G); hh=halde(xx,zz)-.06+.05*r.normal(size=xx.shape); s=len(G); q=np.arange((s-1)*s).reshape(s-1,s)[:,:-1]; Z=np.concatenate([np.stack([q,q+s,q+1],-1),np.stack([q+1,q+s,q+s+1],-1)]).reshape(-1,3); Pg=np.stack([xx,hh,zz],-1).reshape(-1,3); Z=Z[Pg[Z][...,1].max(1)>.02]
W=r.dirichlet([2,2,2],len(Pg)); Nn=np.zeros_like(Pg); fn=np.cross(Pg[Z[:,1]]-Pg[Z[:,0]],Pg[Z[:,2]]-Pg[Z[:,0]]); [np.add.at(Nn,Z[:,i],fn) for i in range(3)]; Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9
V.append(Pg);M.append(Nn);X.append(W@uv[f]);J.append(Z+o)
P,Nn,U,I=[np.concatenate(a) for a in(V,M,X,J)]; print(zahl,'Dreiecke',len(I),P.min(0).round(1),P.max(0).round(1))
json.dump({'p':e64(P.astype('<f4')),'n':e64(Nn.astype('<f4')),'uv':e64(U.astype('<f4')),'i':e64(I.astype('<u4').ravel())},open('/tmp/ein.json','w')); subprocess.run(['node','/root/w/src/weniger.mjs','/tmp/ein.json','/tmp/aus.json','20000'],check=True)
q=np.array(json.load(open('/tmp/aus.json'))); u,i=np.unique(q,return_inverse=True); P,Nn,U,I=P[u],Nn[u],U[u],i.reshape(-1,3); print('fertig',len(P),len(I)); assert len(P)<65536
g=float(abs(P).max()); d=json.load(open(BAU)); d['teile']['KaserneUR']={'g':'elfu2','fest':g,'p':e64(np.round(P/g*32767).astype('<i2')),'n':e64(np.round(np.clip(Nn,-1,1)*127).astype(np.int8)),'uv':e64(np.round(np.clip(U,0,1)*65535).astype('<u2')),'i':e64(I.astype('<u2').ravel())}; d['teile']['Bruchstein0']=bruchstein(3); d['teile']['Bruchstein1']=bruchstein(8); d['bauten']['ruine']={'KaserneUR':e64(np.eye(4,dtype=np.float32)[:3]),**{k:e64(np.array(v,'<f4')) for k,v in LOSE.items()}}; print({k:len(v) for k,v in LOSE.items()}); json.dump(d,open(BAU,'w'))
