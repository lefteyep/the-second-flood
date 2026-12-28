"""Kasernen der Menschen, Orcs und Untoten in Stufe 2, 3 und als Ruine, dazu Tuecher in Teamfarbe.
Aufruf ueber ecke.py (schreiben). Stufe 2 und 3 bauen auf Stufe 1 auf, die Ruine entsteht aus Stufe 1."""
import numpy as np
pi=np.pi
def netz(f,nu,nv):
    """Tuch als Gitter: f(u,v) -> Punkt, u 0..1 quer, v 0..1 laengs (0 = oben)"""
    u=np.linspace(0,1,nu); v=np.linspace(0,1,nv); P=np.array([f(a,b) for b in v for a in u],np.float32); i=np.arange(nv-1)[:,None]*nu+np.arange(nu-1); F=np.stack([i,i+nu,i+nu+1,i+1],-1).reshape(-1,4); U=np.array([[a,1-b] for b in v for a in u],np.float32); return P,F,U[F.ravel()]
fal=lambda u,v,a=.03:a*np.sin(u*19+v*3)*(.3+.7*v)
def bahn_menschen(s):
    W=3.55; zr=lambda y:6.0+1.35*np.clip((.5-y)/4.9,0,1.3)**1.9+.25*np.clip((y-2)/2.4,0,1)
    def f(u,v): w=.03+v*.99; y=.35+(u-.5)*2.1*s; x=w*W*1.22; z=zr(y)-(zr(y)-2.38)*w**.80; return [s*(x+.16+.10*v),y,z+.40-.10*v+fal(u,v,.04)]
    return netz(f,11,26)
def bahn_orcs(s):
    W,H=4.1,3.35; L=np.array([[0,H+.80],[1.6,H+.66],[W-.42,H+.48],[W-.24,H+.66],[W+.26,H+.66],[W+.62,H+.30],[W+.92,H-.7],[W+1.02,H-1.75]]); t=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(L,axis=0).T))]); t/=t[-1]
    return netz(lambda u,v:[s*np.interp(v,t,L[:,0]),-1.75+(u-.5)*2.0*s,np.interp(v,t,L[:,1])+fal(u,v,.045)],11,34)
def bahn_untote(s):
    D0,D1,H=-2.9,3.7,3.1; T=H+.35; yc=(D0+D1)/2; dh=(D1-D0)/2+.35; Z0=T+.2
    def f(u,v): t=1-v; o=dh*(1-t)+.10*t; z=Z0+2.9*(.35*t+.65*t**1.9); return [(u-.5)*1.75*s,yc-s*(o+.06+.10*v),z+.20+fal(u,v,.035)] if 0 else [-(u-.5)*1.75*s,yc-s*(o+.06+.10*v),z+.20+fal(u,v,.035)]
    return netz(f,11,24)
def tuch_haengend(seed=5):
    r=np.random.default_rng(seed); sa=1+r.uniform(-.07,.03,13)
    return netz(lambda u,v:[(u-.5)*(1-.05*v),-.035*np.sin(u*20+v*1.5)*(.35+.65*v)-.03*v,-v*(sa[int(round(u*12))] if v>.95 else 1)-(.10*(1-abs(u-.5)*2) if v>.95 else 0)],13,16)
def in_team(L):
    """Banner und Tuecher einer Kaserne haengen in Teamfarbe"""
    O=[]
    for n,M in L:
        if n in('Banner','Tuch'): M=M@np.diag([.9,1.,1.5,1.]) if n=='Banner' else M.copy(); n='Teamtuch'
        O.append((n,M))
    return O
def seiten(B,n): 
    for k in(0,1): B.L.append((f'{n}{k}',np.eye(4)))
def turm_menschen(B,x,y,h,g=1.55):
    """Steinturm mit Federhelm und Teambanner"""
    r=B.r; q=[(-g/2,-g/2),(g/2,-g/2),(g/2,g/2),(-g/2,g/2)]
    for i in range(4): a,b=np.array(q[i]),np.array(q[(i+1)%4]); B.mauer(a+[x,y],b+[x,y],h,.42,lage=.34,lang=.66,loch=[(g/2,.18,h-1.55,h-.75)])
    for z,d in((h*.45,.16),(h,.30)):
        for i in range(4): a,b=np.array(q[i])*(1+d),np.array(q[(i+1)%4])*(1+d); B.balken((a[0]+x,a[1]+y,z),(b[0]+x,b[1]+y,z),.30,.26)
    for a,b in q: B.balken((x+a*1.15,y+b*1.15,h),(x+a*1.15,y+b*1.15,h+.95),.20)
    B.balken((x-g*.75,y,h+.10),(x+g*.75,y,h+.10),g*1.45,.14)
    for k,(R,z,n,l) in enumerate(((g*.98,h+.80,13,1.5),(g*.70,h+1.35,11,1.5),(g*.38,h+1.95,8,1.45))):
        for i in range(n): a=(i+.5*(k%2))/n*2*pi; e=np.array([np.cos(a),np.sin(a),0]); B.feder([x,y,z]+e*R*.42+[0,0,.55],e*.78+[0,0,-.62],e*.6+[0,0,.8],l,.80)
    for i in range(5): a=i/5*2*pi; e=np.array([np.cos(a),np.sin(a),0]); B.feder([x,y,h+2.2]+e*.05,e*.16+[0,0,1],e,1.25,.42)
def tuch(B,x,y,z,b,l,rz=0.): c,s=np.cos(rz),np.sin(rz); M=np.eye(4); M[:3,0]=[c*b,s*b,0]; M[:3,1]=[-s*b,c*b,0]; M[:3,2]=[0,0,l]; M[:3,3]=[x,y,z]; B.L.append(('Teamtuch',M))
def menschen(st,B,halle):
    B.L=in_team(halle); seiten(B,'BahnM')
    if st>=2: turm_menschen(B,-3.75,3.55,6.4); tuch(B,-4.72,3.55,6.2,1.05,2.7,-pi/2)
    if st>=3:
        turm_menschen(B,3.75,3.55,7.6,1.7); tuch(B,4.80,3.55,7.3,1.15,3.2,pi/2)
        for s in(-1,1):   # Vorbau: Wehrmauer mit Zinnen und Stahlfedern
            B.mauer((s*2.0,-5.15),(s*4.6,-5.15),1.55,.5); B.mauer((s*4.6,-5.15),(s*4.6,-3.0),1.55,.5)
            for x in(2.2,3.0,3.8,4.6): B.stein((s*x,-5.15,1.80),(.46,.56,.5))
            for y in(-4.3,-3.5): B.stein((s*4.6,y,1.80),(.56,.46,.5))
            B.sockel(s*1.95,-5.15,.85,2.3)
            for i in range(5): a=-.9+i*.45; B.feder((s*1.95,-5.15,2.3),(np.sin(a)*.8,-.25,1),(0,-1,.3),1.7,.5)
    return B.L
def esse_turm(B,x,y,h,g=1.5):
    """Schornsteinturm mit Lochtafeln und Glut oben"""
    for i in range(4):
        a=i*pi/2; e=np.array([np.cos(a),np.sin(a),0]); B.tafel([x,y,.2]+e*g*.5,(0,0,1),e,h*.5,g*.96,.16); B.tafel([x,y,.2+h*.5]+e*g*.46,(0,0,1),e,h*.5,g*.88,.16,'Lochtafel')
        c=np.array([np.cos(a+pi/4),np.sin(a+pi/4),0]); B.balken([x,y,0]+c*(g*.95),[x,y,h+.6]+c*(g*.62),.52,.52,n='Strebe',up=(-c[1],c[0],0))
    for z,d in((h*.52,1.10),(h+.15,1.18)): 
        for i in range(4): a=i*pi/2; e=np.array([np.cos(a),np.sin(a),0]); t=np.array([-e[1],e[0],0]); B.balken([x,y,z]+e*g*.5*d-t*g*.56,[x,y,z]+e*g*.5*d+t*g*.56,.30,.34,n='Eisenbalken')
    B.tafel((x-g*.43,y,h+.12),(1,0,0),(0,0,1),g*.86,g*.86,.06,'Glut')
    for i in range(4): a=i*pi/2; e=np.array([np.cos(a),np.sin(a),0]); B.balken([x,y,h+.3]+e*g*.55,[x,y,h+1.35]+e*g*.95,.26,.26,n='Strebe',up=(-e[1],e[0],0))
def orcs(st,B,esse):
    B.L=in_team(esse); seiten(B,'BahnO')
    if st>=2:
        esse_turm(B,-3.5,3.3,6.6)
        for s in(-1,1):
            for y in(-2.4,-.4,1.5): B.balken((s*4.0,y,3.7),(s*5.0,y,5.1),.34,.34,n='Strebe',up=(0,1,0))
    if st>=3:
        esse_turm(B,3.5,3.3,8.0,1.75)
        for i in range(5): x=(i-2)*.95; B.balken((x,-3.9,4.4),(x*1.35,-4.5-.12*abs(2-i),6.2-.32*abs(i-2)),.36,.36,n='Strebe',up=(1,0,0))
        for s in(-1,1): B.mauer((s*2.3,-5.3),(s*4.7,-5.3),1.1,.55); [B.balken((s*x,-5.3,.9),(s*x,-5.75,2.7),.38,.38,n='Strebe',up=(1,0,0)) for x in(2.5,3.2,3.9,4.6)]
        B.balken((-1.5,1.6,3.9),(1.5,1.6,3.9),2.2,1.0,n='Eisenbalken'); B.tafel((-1.1,1.6,4.42),(1,0,0),(0,0,1),2.2,1.5,.06,'Glut')
    return B.L
def spitzturm(B,x,y,h,g=1.25):
    """Schlanker Grabturm mit Schieferhelm und Kerze im Fenster"""
    q=[(-g/2,-g/2),(g/2,-g/2),(g/2,g/2),(-g/2,g/2)]
    for i in range(4): a,b=np.array(q[i])+[x,y],np.array(q[(i+1)%4])+[x,y]; B.mauer(a,b,h,.36,lage=.40,lang=.8)
    for z in(h*.5,h):
        for i in range(4): a,b=np.array(q[i])*1.28,np.array(q[(i+1)%4])*1.28; B.balken((a[0]+x,a[1]+y,z),(b[0]+x,b[1]+y,z),.42,.24,n='Quader')
    for i in range(4):
        a=i*pi/2; e=np.array([np.cos(a),np.sin(a),0]); t=np.array([-e[1],e[0],0]); B.balken([x,y,h-1.55]+e*(g/2+.16),[x,y,h-.35]+e*(g/2+.16),.42,.12,n='Dunkel',up=e); p=[x,y,h-1.5]+e*(g/2+.30); B.kerze(*p,.5,.11); B.balken(p-t*.32-[0,0,.05],p+t*.32-[0,0,.05],.30,.14,n='Quader')
        for w0,z0,w1,z1 in((g*.80,h+.12,g*.40,h+1.0),(g*.42,h+.95,.04,h+2.9)): p=np.array([x,y,z0])+e*w0; v=e*(w1-w0)+[0,0,z1-z0]; n=un(np.cross(t,v)); n=n*np.sign(n@(e+[0,0,.3])); B.tafel(p,v,n,np.linalg.norm(v)*1.04,2*w0*1.02,.10,'Schiefer')
    for a,b in q: B.setz('Spitze',(x+a*1.3,y+b*1.3,h+.1),(.36,.36,.95),pi/4)
    B.setz('Spitze',(x,y,h+2.7),(.34,.34,1.1),pi/4)
def un(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def untote(st,B,gruft):
    B.L=in_team(gruft); seiten(B,'BahnU')
    if st>=2: spitzturm(B,-4.0,4.0,6.0)
    if st>=3:
        spitzturm(B,4.0,4.0,7.4,1.4); B.setz('Vorhang0',(0,.4,6.55),(.62,.62,.62)); B.setz('KerzeGross',(0,.4,6.3),(.72,.72,2.6)); B.setz('Kerzenflamme',(0,.4,8.95),(.55,.55,1.25))
        for s in(-1,1):
            B.mauer((s*2.8,-5.2),(s*4.7,-5.2),.95,.45); B.setz('Spitze',(s*2.75,-5.2,.9),(.5,.5,1.2),pi/4); B.setz('Spitze',(s*4.75,-5.2,.9),(.5,.5,1.2),pi/4)
            for x in(3.3,3.75,4.2): B.kerze(s*x,-5.2,.95,B.r.uniform(.45,.95),.13)
    return B.L
def ruine(L,GEO,seed):
    """Aus Stufe 1: unten bleibt stehen, was unter einer unregelmaessigen Bruchkante liegt, der Rest liegt als Schutt darin und davor"""
    r=np.random.default_rng(seed); ph=r.uniform(0,6,5); O=[]; h=lambda x,y:1.55+.75*np.sin(x*.9+ph[0])+.6*np.sin(y*1.1+ph[1])+.45*np.sin((x-y)*2.1+ph[2])
    for n,M in L:
        if n.startswith('Bahn') or n in('Kerzenflamme','Dunkel'): continue
        P=GEO[n][0]; E=np.array([[*P.min(0)],[*P.max(0)]]); Q=np.array([[E[a,0],E[b,1],E[c,2]] for a in(0,1) for b in(0,1) for c in(0,1)]); W=Q@M[:3,:3].T+M[:3,3]; c=W.mean(0); oben=W[:,2].max(); g=np.linalg.norm(M[:3,:3]*np.ptp(P,axis=0),axis=0)
        if oben<h(c[0],c[1])+.25: K=M.copy(); K[:3,3]+=r.normal(0,.015,3); O.append((n,K)); continue
        if r.random()>(.34 if n.startswith(('Feder','Schiefer')) else .42): continue
        a=r.uniform(0,2*pi); d=4.6*r.random()**.7; x,y=np.cos(a)*d,np.sin(a)*d*.95; lang=int(np.argmax(g)); kurz=int(np.argmin(g)); A=np.zeros((3,3)); b=r.uniform(0,2*pi); t=r.normal(0,.16); l=un([np.cos(b),np.sin(b),t]); k=un(np.array([0,0,1.])+r.normal(0,.22,3)); k=un(k-l*(k@l)); m=3-lang-kurz; A[:,lang]=l; A[:,kurz]=k; A[:,m]=np.cross(k,l)
        if np.linalg.det(A)<0: A[:,m]*=-1
        K=np.eye(4); K[:3,:3]=A*np.linalg.norm(M[:3,:3],axis=0); mi=K[:3,:3]@P.mean(0); K[:3,3]=np.array([x,y,.12+g[kurz]*.5+.95*np.exp(-(d/2.6)**2)*r.random()+abs(t)*g[lang]*.35])-mi; O.append((n,K))
    return O
def tuchmuster(W):
    """Tuch aus der gemalten Wollplatte: R Helligkeit, G Messingborte und Sonnenuhr, B Fransen (Loecher)"""
    import cv2
    w,h=512,1024; a=cv2.cvtColor(cv2.imread('/mnt/project-files/footmen/bilder/v3/material/wolltuch-grau.png'),cv2.COLOR_BGR2GRAY); a=cv2.GaussianBlur(cv2.resize(a[:2048,:1024],(w,h),interpolation=3),(0,0),1.6).astype(np.float32); a=np.clip(.72*a/cv2.GaussianBlur(a,(0,0),90)+.0,0,1); a=np.clip((a-.72)*1.5+.72,0,1)
    G=np.zeros((h,w),np.float32); li=lambda p,q,d:cv2.line(G,p,q,1.,d,cv2.LINE_AA)
    for x in(34,w-34): li((x,0),(x,h),13)
    for y in(34,h-34): li((34,y),(w-34,y),13)
    import scene; Z=np.zeros_like(G); scene.nadelzeichen(Z,(w//2,int(h*.40)),1.7,1.); G=np.maximum(G,Z[::-1])  # auf den Daechern steht das Bild kopf
    r=np.random.default_rng(3); n=cv2.resize(r.random((90,45)).astype(np.float32),(w,h),interpolation=2); G=G*np.clip(.55+n*.7,0,1); cv2.imwrite(W+'team_x.webp',(np.dstack([a*0,G,a])*255).astype(np.uint8),[64,90])
