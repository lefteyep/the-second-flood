"""Formen der Amboss-Karte: Amboss, Hammer, Stiel, Kettenglied, Sterneisen, Bordkante. Jedes Teil ist ein Gitter (Reihen x Umfang),
dadurch sind Dellen, Kantenabrieb und Normalen einfache Rechnungen auf Nachbarn. Aufruf: python3 netze.py <ziel.json>"""
import numpy as np,json,base64,sys
R=np.random.default_rng(12)
LAT=R.random((40,40,40)).astype(np.float32)
def noise(p):
    q=np.floor(p).astype(int); f=p-q; f=f*f*(3-2*f); o=0
    for i in(0,1):
        for j in(0,1):
            for k in(0,1): o=o+LAT[(q[...,0]+i)%40,(q[...,1]+j)%40,(q[...,2]+k)%40]*np.where(i,f[...,0],1-f[...,0])*np.where(j,f[...,1],1-f[...,1])*np.where(k,f[...,2],1-f[...,2])
    return o*2-1
fbm=lambda p,o=4:sum(noise(p*2**i+i*7.3)*.5**i for i in range(o))/1.6
def dellen(p,groesse,seed):
    """Schlagdellen: Zellen mit hohlem Grund, 0 am Grat, -1 in der Mitte"""
    q=p/groesse; c=np.floor(q).astype(int); b1=np.full(q.shape[:-1],9.); b2=b1.copy()
    for i in(-1,0,1):
        for j in(-1,0,1):
            for k in(-1,0,1):
                z=c+[i,j,k]; h=lambda s:LAT[(z[...,0]*3+s)%40,(z[...,1]*5+s*7+seed)%40,(z[...,2]*7+s*3)%40]; d=np.sqrt((z[...,0]+h(1)-q[...,0])**2+(z[...,1]+h(2)-q[...,1])**2+(z[...,2]+h(3)-q[...,2])**2); n=d<b1; b2=np.where(n,b1,np.minimum(b2,d)); b1=np.where(n,d,b1)
    return -np.clip((b2-b1)*1.5,0,1)**.7
def ring(ecken,n,fase):
    """geschlossenes Vieleck -> n Punkte, Ecken gerundet"""
    P=np.array(ecken,float); Q=[]
    for i in range(len(P)):
        a,b,c=P[i-1],P[i],P[(i+1)%len(P)]; la,lc=np.linalg.norm(a-b),np.linalg.norm(c-b); f=min(fase,la*.45,lc*.45)
        for t in np.linspace(0,1,5): Q.append((1-t)**2*(b+(a-b)/la*f)+2*t*(1-t)*b+t*t*(b+(c-b)/lc*f))
    Q=np.array(Q+[Q[0]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; t=np.arange(n)/n*s[-1]; return np.stack([np.interp(t,s,Q[:,k]) for k in range(Q.shape[1])],1)
def reihen(liste,schritt):
    """zwischen Ringen (gleiche Punktzahl) dichter machen, Knicke leicht runden"""
    out=[]
    for a,b in zip(liste[:-1],liste[1:]):
        k=max(1,int(np.ceil(np.linalg.norm(b-a,axis=1).max()/schritt))); ts=np.arange(k)/k; out+=[a+(b-a)*t for t in ts]
    return out+[liste[-1]]
def deckel(r,k,tief=0.):
    m=r.mean(0); return [m+(r-m)*t for t in np.linspace(.02,1,k,endpoint=False)]
class Teil:
    def __init__(s,G,um=False): s.G=np.array(G); s.um=um; s.A=np.zeros(s.G.shape[:2]); s.D=np.zeros(s.G.shape[:2])
    def normal(s):
        G=s.G; du=np.roll(G,-1,1)-np.roll(G,1,1); dv=np.empty_like(G); dv[1:-1]=G[2:]-G[:-2]; dv[0]=G[1]-G[0]; dv[-1]=G[-1]-G[-2]; n=np.cross(dv,du)*(-1 if s.um else 1); return n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-9)
    def weich(s,k=1):
        for _ in range(k): v=s.G.copy(); m=(np.roll(v,1,1)+np.roll(v,-1,1)); w=v*0; w[1:-1]=v[2:]+v[:-2]; s.G[1:-1]=(v[1:-1]*2+(m+w)[1:-1]*.5)/4
        return s
    def druck(s,h): s.G=s.G+s.normal()*h[...,None]; s.D+=h; return s
    def abrieb(s,skala=1.):
        n=s.normal(); k=0
        for q in(1,2):
            v=s.G; m=np.roll(v,q,1)+np.roll(v,-q,1); o=np.concatenate([v[q:],np.repeat(v[-1:],q,0)])+np.concatenate([np.repeat(v[:1],q,0),v[:-q]]); l=np.linalg.norm(np.roll(v,-q,1)-np.roll(v,q,1),axis=-1)+.05; k=k+((v*4-m-o)*n).sum(-1)/l*1.5; w=np.linalg.norm(np.roll(v,-1,1)-np.roll(v,1,1),axis=-1)
        return np.clip(k*skala,-1,1)*np.clip((w/np.median(w)-.35)*2.5,0,1)
    def fertig(s,skala=1.,kappen=(0,0),ebene=(0,2),kachel=8.):
        """-> Punkte, Normalen, Abrieb, Flaechen, Bildlage. kappen = Reihen vorn/hinten, die flach statt rundum bemalt werden (sonst laufen Strahlen zur Mitte)"""
        n=s.normal(); a=s.abrieb(skala); C=np.stack([np.clip(a,0,1),np.clip(-a,0,1),np.clip(.5+s.D*2.5,0,1)],-1); G=s.G; r,c=G.shape[:2]; zu=lambda q:np.concatenate([q,q[:,:1]],1); G,n,C=map(zu,(G,n,C))
        um=np.linalg.norm(np.diff(G,axis=1),axis=-1).sum(1); k=max(1,round(np.quantile(um,.7)/kachel)); u=np.linspace(0,k,c+1)[None].repeat(r,0); v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=-1).mean(1))][:,None].repeat(c+1,1)/kachel
        U=np.stack([u,v],-1); E=G[...,list(ebene)]/kachel; w=c+1; i=np.arange(r-1)[:,None]*w+np.arange(c); F=np.stack([i,i+1,i+w,i+1,i+w+1,i+w],-1); F=F if s.um else F[...,[0,2,1,3,5,4]]; m=np.zeros(r-1,bool); m[:kappen[0]]=1
        if kappen[1]: m[-kappen[1]:]=1
        P=np.concatenate([G.reshape(-1,3)]*2); N=np.concatenate([n.reshape(-1,3)]*2); C=np.concatenate([C.reshape(-1,3)]*2); U=np.concatenate([U.reshape(-1,2),E.reshape(-1,2)]); F=(F+(m*len(P)//2)[:,None,None]).reshape(-1,3)
        ar=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1); F=F[ar>1e-6]; b,F=np.unique(F,return_inverse=True); return P[b],N[b],C[b],F.reshape(-1,3),U[b]
def pruef(T):
    P,n,C,F=T[:4]; g=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); return float(((g*n[F[:,0]]).sum(1)>0).mean())
acht=lambda hx,hz,f,y:[(hx,y,hz-f),(hx-f,y,hz),(-hx+f,y,hz),(-hx,y,hz-f),(-hx,y,-hz+f),(-hx+f,y,-hz),(hx-f,y,-hz),(hx,y,-hz+f)]
def schmied(T,gross,tief,seed,kerb=.0):
    p=T.G; T.druck(dellen(p,gross,seed)*tief+fbm(p*.35+seed)*tief*.9+fbm(p*1.6+seed,3)*tief*.22)
    if kerb: k=np.abs(fbm(p*np.array([.22,.10,.22])+seed*3.1,3)); T.druck(-kerb*np.clip(1-k/.045,0,1))
    return T
B=16.5; O={}
# Amboss: Kante der Bahn, eingezogene Taille, ausladender Fuss
hx=[(B,B,1.3,-.03),(B+.35,B+.35,1.5,-.45),(B+.30,B+.30,1.6,-3.3),(B-.2,B-.4,2.2,-4.1),(B-3.2,B-4.2,3.2,-4.9),(10.6,8.8,3.2,-6.2),(8.8,6.8,2.8,-8.0),(8.6,6.6,2.6,-9.4),(9.8,7.8,2.6,-10.8),(13.6,10.6,2.6,-12.2),(16.,13,2.4,-13.4)]
T=Teil(reihen([ring(acht(*q),300,.55) for q in hx],.42)).weich(1); O['koerper']=schmied(T,2.4,.045,3,.04).fertig(2.2)
def quer(x,hz,o,u,rund,n=88):
    a=np.arange(n)/n*2*np.pi; c,s=np.cos(a),np.sin(a); e=.45+.55*rund; z=np.sign(c)*np.abs(c)**e*hz; y=np.sign(s)*np.abs(s)**(np.where(s>0,.28,e)); m=(o*.42+u*.58); y=np.where(y>0,m+(o-m)*y,m+(m-u)*y); return np.stack([np.full(n,x),y,z],1)
xs=[(15.4,6.6,-1.5,-6.1,.1),(18.5,6.4,-1.5,-5.9,.2),(22,5.5,-1.45,-5.2,.5),(26,3.95,-1.25,-4.1,.8),(29.5,2.25,-.95,-2.9,1),(32,.95,-.62,-1.75,1),(33,.35,-.45,-1.0,1)]
G=reihen([quer(-x,h,o,u,r) for x,h,o,u,r in xs],.40); G=G+deckel(G[-1],3)[::-1]; T=Teil(G,True); O['horn']=schmied(T,2.2,.04,9,.04).fertig(2.2)
xs=[(15.4,6.7,-1.5,-6.2,.06),(19,6.7,-1.5,-5.6,.06),(24.7,6.7,-1.5,-4.6,.06),(25.3,6.5,-1.75,-4.4,.06),(25.5,6.0,-2.3,-4.1,.06)]
G=reihen([quer(x,h,o,u,r,110) for x,h,o,u,r in xs],.40); G=G+deckel(G[-1],12)[::-1]; T=Teil(G); O['ende']=schmied(T,2.2,.04,5,.04).fertig(2.2,(0,12),(2,1))
# Hammerkopf: breite Bahn unten, abgesetzter Hals, Auge mit Kragen, oben schmale Finne. y=0 ist die Bahn
K=12.4; hs=[(K-.6,K-.6,7.0,.04),(K-.10,K-.10,7.2,.45),(K,K,7.2,.8),(K,K,7.2,3.0),(K-.35,K-.35,7.1,3.4),(K-1.3,K-1.3,6.7,3.9),(K-1.5,K-1.5,6.6,6.6),(K-2.4,K-2.8,6.0,8.2),(7.4,5.9,2.0,8.75),(7.2,5.7,1.9,9.0),(6.9,5.5,1.8,10.3),(6.3,4.9,1.7,10.7)]
G=[ring(acht(*q),320,.45) for q in hs]; G=deckel(G[0],16)+reihen(G,.36)+deckel(G[-1],10)[::-1]; T=Teil(G); T=schmied(T,3.0,.06,21,.05); T.G[...,1]=np.maximum(T.G[...,1],.03); O['hammer']=T.fertig(2.6,(16,10))
# Stiel: Holz mit tiefen Laengsfurchen, drei Eisenbaender als eigenes Teil
n=72; a=np.arange(n)/n*2*np.pi; zs=np.linspace(-6,86,150); G=np.array([np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.75*(2.75+.25*np.sin(z*.06)),np.sign(np.sin(a))*np.abs(np.sin(a))**.75*(2.25+.2*np.sin(z*.05+1)),np.full(n,z)],1) for z in zs]); T=Teil(G,True)
p=T.G*np.array([2.2,2.2,.10]); f=np.abs(fbm(p+4,4)); T.druck(-.20*np.clip(1-f/.10,0,1)+.10*fbm(T.G*np.array([.8,.8,.05]),3)); O['stiel']=T.fertig(3.)
G=[]; 
def band(z0,z1,d): return [np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.7*(2.95+q),np.sign(np.sin(a))*np.abs(np.sin(a))**.7*(2.45+q),np.full(n,z)],1) for z,q in((z0,-.3),(z0+.05,d*.7),(z0+.2,d),((z0+z1)/2-.3,d),((z0+z1)/2+.3,d),(z1-.2,d),(z1-.05,d*.7),(z1,-.3))]
B_=[schmied(Teil(reihen(band(*q),.4),True),.9,.05,31+i).fertig(2.) for i,q in enumerate([(11.5,14.5,.22),(17,18.6,.18),(40,42.5,.22)])]
def zusammen(L):
    P,N,C,F,U=[],[],[],[],[]; o=0
    for p,n_,c,f,u in L: P.append(p);N.append(n_);C.append(c);F.append(f+o);U.append(u);o+=len(p)
    return tuple(np.concatenate(x) for x in(P,N,C,F,U))
O['band']=zusammen(B_)
# Kettenglied: 3,3 m lang, ungleich dick geschmiedet
m,n=54,14; t=np.arange(m+1)/m*2*np.pi; b=np.arange(n)/n*2*np.pi; ct,st=np.cos(t),np.sin(t); M_=np.stack([np.sign(ct)*np.abs(ct)**.9*.95+np.sign(ct)*.32*(np.abs(ct)>.02),st*.82,0*t],1); tn=np.gradient(M_,axis=0); tn[0]=tn[-1]=[0,1,0]; tn/=np.linalg.norm(tn,axis=1,keepdims=True); q=np.cross(tn,[0,0,1]); dick=.36*(1+.08*np.sin(t*3+1)); G=M_[:,None]+(np.cos(b)[None,:,None]*q[:,None]+np.sin(b)[None,:,None]*np.array([0,0,1.]))*dick[:,None,None]; T=Teil(G,True); T.druck(dellen(T.G,.5,7)*.035); T.G[-1]=T.G[0]; O['glied']=T.fertig(.45,kachel=3.)
# Sterneisen: Brocken Himmelseisen mit groben Mulden
b_=2.35; hs=[(b_+.35,b_+.35,.7,-.05),(b_+.25,b_+.2,.8,.35),(b_-.05,b_,.9,.85),(b_-.6,b_-.45,.9,1.25),(b_-1.2,b_-1.0,.7,1.45)]; G=[ring(acht(*q),120,.5) for q in hs]; G=reihen(G,.10)+deckel(G[-1],10)[::-1]; T=Teil(G); T.weich(2); p=T.G; T.druck(dellen(p,1.25,44)*.12+fbm(p*.7+2)*.34+fbm(p*2.2,4)*.13); T.G[...,1]=np.maximum(T.G[...,1],-.1); O['stern']=T.fertig(1.3,(0,10),kachel=4.)
# Bordkante (4 Stueck je Seite des Kampfplatzes) und Sockel der Mulden
def quader(lx,ly,lz,seed,s=.2,d=.05): 
    hs=[(lx,lz,.12,0),(lx,lz,.12,ly*.75),(lx-.10,lz-.10,.12,ly)]; G=[ring(acht(*q),int(4*(lx+lz)/s),.08) for q in hs]; G=reihen(G,s)+deckel(G[-1],3)[::-1]; T=Teil(G); return schmied(T,.7,d,seed).fertig(.9,(0,3))
L=[]; z=-8.7
while z<8.5:
    l=min(8.7-z,R.uniform(1.6,3.1)); p,n_,c,f,u_=quader(.46+R.uniform(-.04,.05),.52+R.uniform(-.06,.10),l/2-.05,int(z*10)+200,.26); p=p+[R.uniform(-.05,.05),0,z+l/2]; u_=u_+R.random(2); L.append((p,n_,c,f,u_)); z+=l
O['bord']=zusammen(L); O['sockel']=quader(1.75,1.42,1.75,300,.24,.07)
# ---------- Teile der Greentusk: Wehrgang, Turm, Hauer, Schmiedefestung ----------
def block(x0,x1,y0,y1,z0,z1,seed,s=.45,d=.035,schraeg=0.,fase=.10):
    lx,lz=(x1-x0)/2,(z1-z0)/2; hs=[(lx+schraeg,lz+schraeg,fase,y0),(lx,lz,fase,y1-.07),(lx-.09,lz-.09,fase,y1)]; G=[ring(acht(*q),max(16,int(4*(lx+lz)/s)),.06) for q in hs]; k=2; G=reihen(G,max(s,(y1-y0)/6))+deckel(G[-1],k)[::-1]; T=schmied(Teil(G),.9,d,seed); p,n_,c,f,u=T.fertig(.9,(0,k)); return p+[(x0+x1)/2,0,(z0+z1)/2],n_,c,f,u+np.array([seed*.37%1,seed*.61%1])
L=[]; x=18.3; k=0                    # eine Bruestung (laengs x, Mitte z=0), 8 Stueck
while x<46.2:
    l=min(46.4-x,R.uniform(1.5,2.3)); L.append(block(x,x+l-.05,-.05,.92+R.uniform(-.05,.05),-.46,.46+R.uniform(-.05,.05),400+k,.5))
    if k%2==0: L.append(block(x+.12,x+l-.2,.9,1.62+R.uniform(-.08,.08),-.42,.42,500+k,.5))
    x+=l; k+=1
O['wehr']=zusammen(L)
O['turm']=zusammen([block(-1.05,1.05,-.6,.35,-1.05,1.05,600,.4),block(-.86,.86,.3,1.55,-.86,.86,601,.4),block(-1.0,1.0,1.5,1.93,-1.0,1.0,602,.4)])
def hauer(fuss,hoehe,aus,dreh,dick,seed):
    m=16; t=np.linspace(0,1,m); b=np.arange(12)/12*2*np.pi; M=np.stack([np.sin(t*1.9)*aus,t*hoehe,0*t],1); tn=np.gradient(M,axis=0); tn/=np.linalg.norm(tn,axis=1,keepdims=True); q=np.cross(tn,[0,0,1.]); r=dick*(1-t)**.75+.02; G=M[:,None]+(np.cos(b)[None,:,None]*q[:,None]+np.sin(b)[None,:,None]*np.array([0,0,1.]))*r[:,None,None]; c,s_=np.cos(dreh),np.sin(dreh); G=G@np.array([[c,0,-s_],[0,1,0],[s_,0,c]])+np.array(fuss); return schmied(Teil(G,True),.5,.02,seed).fertig(1.2)
O['hauer']=zusammen([hauer((0,1.85,-.45),1.7,.42,np.pi/2,.26,700),hauer((0,1.85,.45),1.7,.42,-np.pi/2,.26,701),block(-.45,.45,1.85,2.1,-.8,.8,702,.3)])
L=[block(-7,-3.1,-13,3.3,-3.2,3.0,800,.8,schraeg=.8),block(3.1,7,-13,3.3,-3.2,3.0,801,.8,schraeg=.8),block(-3.3,3.3,1.0,2.7,-3.0,2.3,802,.8),block(-3.3,3.3,-13,-5.2,-3.0,3.6,803,.8,schraeg=.6),block(-3.3,3.3,-5.4,1.2,-3.0,-1.2,804,.8)]
for i,(x,z,h,r) in enumerate([(-5.1,-1.3,8.6,1.05),(-1.0,-1.9,7.3,.95),(4.9,-1.4,9.6,1.15)]): L+=[block(x-r,x+r,2.4,h,z-r,z+r,820+i,.6,schraeg=.28),block(x-r-.25,x+r+.25,h-.2,h+.65,z-r-.25,z+r+.25,830+i,.6),block(x-r-.2,x+r+.2,h*.62,h*.62+.45,z-r-.2,z+r+.2,840+i,.6)]
for i,x in enumerate(np.r_[np.arange(-6.6,-3,1.25),np.arange(3.6,7.1,1.25)]): L.append(block(x-.42,x+.42,3.2,4.15,2.0,2.9,850+i,.45))
for i,x in enumerate(np.arange(-2.6,2.7,1.3)): L.append(block(x-.42,x+.42,2.6,3.4,1.4,2.2,870+i,.45))
for i,(x,w) in enumerate([(-7.3,.7),(-3.0,.45),(3.0,.45),(7.3,.7)]): L.append(block(x-w,x+w,-13,1.6,1.6,3.7,880+i,.7,schraeg=.45))
for i,y in enumerate((-9.5,-3.6,.6)): L+=[block(-7.25,-2.9,y,y+.6,-3.3,3.25,890+i,.6),block(2.9,7.25,y,y+.6,-3.3,3.25,895+i,.6)]
for i,x in enumerate((-2.1,-1.05,0,1.05,2.1)): L.append(block(x-.13,x+.13,-5.2,1.1,1.0,1.26,900+i,.3))
for i,y in enumerate((-3.6,-1.7,.1)): L.append(block(-3.2,3.2,y,y+.24,1.04,1.30,910+i,.4))
O['festung']=zusammen(L)
J={}; ges=0
for k,(P,N,C,F,V) in O.items():
    mi=P.min(0); sp=(P.max(0)-mi).max(); q=np.round((P-mi)/sp*65535).astype(np.uint16); e=lambda a:base64.b64encode(a.tobytes()).decode(); big=len(P)>65535
    J[k]=dict(o=[round(float(x),4) for x in mi],s=round(float(sp),5),p=e(q),n=e(np.round(np.clip(N,-1,1)*127).astype(np.int8)),c=e((np.clip(C,0,1)*255).astype(np.uint8)),u=e(V.astype(np.float32)),i=e(F.astype(np.uint32 if big else np.uint16)),w=int(big)); ges+=len(F); print(k,len(P),len(F),'aussen %.2f'%pruef((P,N,C,F)),np.round(P.min(0),1),np.round(P.max(0),1))
json.dump(J,open(sys.argv[1],'w')); print('Dreiecke',ges)
