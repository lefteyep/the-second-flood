"""Bauten der vier Ecken aus Einzelteilen (Federn, Balken, Mauersteine). Vorn = -y (im Spiel +z), Masse in Metern.
teile() ergibt die Netze, bauten() die Aufstellung je Bauwerk: Name -> Liste (Teil, 4x4-Matrix). Aufruf: ecke.py texturen"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2; from nz import *
pi=np.pi; un=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def feder(seed=0,n=11,m=5):
    """Stahlfeder, liegt auf x von 0 (Kiel) bis 1 (Spitze), Breite 1, Woelbung nach +z"""
    t=np.linspace(0,1,n); u=np.linspace(-1,1,m); w=np.interp(t,[0,.06,.25,.6,.82,.94,1.],[.16,.34,.48,.47,.31,.13,.01]); T,Uu=np.meshgrid(t,u,indexing='ij'); W=w[:,None]
    z=.10*np.sin(T*pi*.5)*0-.16*T**2+.05*(1-Uu**2)*(W/.5)+.012*np.maximum(0,1-np.abs(Uu)*4)*(1-T); y=Uu*W+.05*np.sin(T*2.2+seed)
    P=np.stack([T,y,z],-1).reshape(-1,3).astype(np.float32); i=np.arange(n-1)[:,None]*m+np.arange(m-1); F=np.stack([i,i+m,i+m+1,i+1],-1).reshape(-1,4); uv=np.stack([.5+Uu*W*.98,T*.985+.0075],-1).reshape(-1,2)
    return P,F,uv[F.ravel()].astype(np.float32)
def balken(fase=.12):
    """Balken: x 0..1 lang, Querschnitt 1 x 1 um die Achse, gefaste Kanten; UV u rundum, v in Laengen (wird nach Groesse gestreckt)"""
    a=.5; b=.5-fase; ring=np.array([[-b,-a],[b,-a],[a,-b],[a,b],[b,a],[-b,a],[-a,b],[-a,-b]]); k=8; xs=np.array([0,.012,.5,.988,1.]); sc=np.array([.9,1,1.0,1,.9]); r=np.random.default_rng(3); P=[]
    for x,s in zip(xs,sc): P.append(np.concatenate([np.full((k,1),x),ring*s+r.normal(0,.008,(k,2))],1))
    P=np.concatenate(P); F=[];U=[]; per=np.array([0,.2,.25,.45,.5,.7,.75,.95,1.])
    for i in range(len(xs)-1):
        for j in range(k): F.append([i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j]); U+=[[per[j],xs[i]],[per[j+1],xs[i]],[per[j+1],xs[i+1]],[per[j],xs[i+1]]]
    for o,rv in((0,1),((len(xs)-1)*k,0)):
        for q in((0,1,2,7),(7,2,3,6),(6,3,4,5)): 
            f=[o+v for v in q]; f=f[::-1] if rv else f; F.append(f); U+=[[.5+P[v][1]*.3,.04+(P[v][2]+.5)*.03] for v in f]
    return P.astype(np.float32),np.array(F),np.array(U,np.float32)
def korn(seed,n=15):
    """Buschel aus Halmen mit gruenen Aehren, echte Form statt Bildkarte"""
    r=np.random.default_rng(seed); P=[];F=[];U=[];k=0
    for i in range(n):
        x,y=r.uniform(-.27,.27,2); a=r.uniform(0,pi); h=r.uniform(.72,1.0); b=r.normal(0,.10,2)+[.05,0]; d=np.array([np.cos(a),np.sin(a),0]); Q=[]
        for t,w in((0,.016),(.45,.018),(.70,.010),(.74,.021),(.88,.023),(1.,.004)): c=np.array([x+b[0]*t*t,y+b[1]*t*t,h*t]); Q+=[c-d*w,c+d*w]; U+=[]
        P+=Q; v=[0,.45,.70,.74,.88,1.]
        for j in range(5): F.append([k+2*j,k+2*j+1,k+2*j+3,k+2*j+2]); U+=[[0,v[j]],[1,v[j]],[1,v[j+1]],[0,v[j+1]]]
        k+=12
    return np.array(P,np.float32),np.array(F),np.array(U,np.float32)
def teile(): return {'Korn0':(*korn(1),'korn'),'Korn1':(*korn(2),'korn'),'Feder0':(*feder(0),'feder'),'Feder1':(*feder(2.5),'feder'),'Balken':(*balken(),'balken'),'Eisenband':(*balken(.05),'eisen'),'Dunkel':(*balken(.02),'dunkel'),**teamteile('BahnM',__import__('stufen').bahn_menschen)}
un_=lambda v:v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)
def tafel():
    """Platte: x 0..1, y -.5..5, Dicke 1 in z, UV 0..1 auf der Vorderseite"""
    b=.03; P=np.array([[0,-.5,-.5],[1,-.5,-.5],[1,.5,-.5],[0,.5,-.5],[0,-.5,.2],[1,-.5,.2],[1,.5,.2],[0,.5,.2],[b,-.5+b,.5],[1-b,-.5+b,.5],[1-b,.5-b,.5],[b,.5-b,.5]],np.float32); F=np.array([[8,9,10,11],[4,5,9,8],[5,6,10,9],[6,7,11,10],[7,4,8,11],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[3,2,1,0]]); u=np.stack([P[:,1]+.5,P[:,0]],1); U=u[F.ravel()]; return P,F,U.astype(np.float32)
def strebe():
    """Pfeiler, der sich nach oben verjuengt: x 0 (Fuss) .. 1 (Kopf)"""
    P,F,U=balken(.06); P=P.copy(); P[:,1:]*=(1-.42*P[:,:1]); return P,F,U
def teile_orcs(): return {'Platte':(*tafel(),'platte'),'Lochtafel':(*tafel(),'loch'),'Glut':(*tafel(),'glut'),'Strebe':(*strebe(),'strebe'),'Eisenbalken':(*balken(.08),'strebe'),'Balken':(*balken(),'balken'),'Eisenband':(*balken(.05),'eisen'),'Dunkel':(*balken(.02),'dunkel'),**teamteile('BahnO',__import__('stufen').bahn_orcs)}
def dreh(R,Zz,n=20,wob=None):
    """Drehkoerper aus Radien und Hoehen, z nach oben; wob(winkel,zeile)->(dr,dz)"""
    a=np.arange(n+1)/n*2*pi; P=[];U=[]; v=np.concatenate([[0],np.cumsum(np.hypot(np.diff(R),np.diff(Zz)))]); v=v/v[-1]
    for i,(r,z) in enumerate(zip(R,Zz)): dr,dz=wob(a,i) if wob else (0,0); q=r+dr; P.append(np.stack([np.cos(a)*q,np.sin(a)*q,z+dz+a*0],1)); U.append(np.stack([a/(2*pi),a*0+v[i]],1))
    P=np.concatenate(P); U=np.concatenate(U); i=np.arange(len(R)-1)[:,None]*(n+1)+np.arange(n); F=np.stack([i,i+1,i+n+2,i+n+1],-1).reshape(-1,4); return P.astype(np.float32),F,U[F.ravel()].astype(np.float32)
def kerze(ringe=0,n=20,seed=0):
    """Kerze, Radius 1, Hoehe 1, oben ausgehoehlt; ringe = eingeritzte Stunden"""
    r=np.random.default_rng(seed); z=[0.]; R=[1.04]
    for k in range(ringe): h=.12+.74*k/max(1,ringe-1); z+=[h-.007,h-.004,h+.004,h+.007]; R+=[1.,.93,.93,1.]
    z+=[.94,.985,1.,.985,.955,.95]; R+=[1.,1.03,.95,.84,.6,.01]; ph=r.uniform(0,6,3); m=len(R)
    return dreh(np.array(R),np.array(z),n,lambda a,i:(.02*np.sin(3*a+ph[0]),(.018*np.sin(2*a+ph[1])+.010*np.sin(5*a+ph[2]))*(i>=m-5)))
def vorhang(seed,r0,r1,l0,l1,n=132,zapf=17):
    """Wachs, das ueber eine Stufe laeuft: innen r0, Kante r1, haengt unterschiedlich tief (l0..l1)"""
    r=np.random.default_rng(seed); a=np.arange(n+1)/n*2*pi; w=sum(r.uniform(.4,1)*np.sin(k*a+r.uniform(0,6)) for k in(2,3,5)); w=(w-w.min())/np.ptp(w); f=np.zeros(n+1)
    for k in range(zapf): c=r.uniform(0,2*pi); b=r.uniform(.05,.11); d=np.abs((a-c+pi)%(2*pi)-pi); f=np.maximum(f,np.sqrt(np.clip(1-(d/b)**2,0,1))*r.uniform(.45,1))
    L=l0+(l1-l0)*(w*.45+f*.55)*np.clip(w*1.6,.15,1); rows=[]
    r1=np.where(w*.6+f>.42,r1,r0+(r1-r0)*(.25+.55*w)); L=np.where(w*.6+f>.42,L,.10); r1=np.convolve(np.r_[r1[-3:],r1,r1[:3]],np.ones(3)/3,'same')[3:-3]; r1[-1]=r1[0]; L[-1]=L[0]
    for t in(0,.35,.7,.92): rows.append((r0+(r1-r0)*t+a*0,.10+.02*np.sin(5*a+t*4)-t*.02+f*.03))
    rows.append((r1+.06+f*.03,.05+a*0))
    for t in(.12,.35,.6,.82,.95): rows.append((r1+.075+f*(.05+.05*t),-L*t))
    rows.append((r1+.05+f*.04,-L)); rows.append((r1-.03+a*0,-L*.98)); m=len(rows); P=np.concatenate([np.stack([np.cos(a)*q,np.sin(a)*q,z],1) for q,z in rows]); U=np.concatenate([np.stack([a/(2*pi),a*0+.05+.3*i/m],1) for i in range(m)]); i=np.arange(m-1)[:,None]*(n+1)+np.arange(n); F=np.stack([i,i+n+1,i+n+2,i+1],-1).reshape(-1,4); return P.astype(np.float32),F,U[F.ravel()].astype(np.float32)
def flamme(): z=np.array([0,.06,.18,.34,.52,.72,.9,1.]); return dreh(np.array([.02,.55,.92,1.,.78,.42,.14,.0])*.5+1e-4,z,10)
def spitze(): return dreh(np.array([.5,.5,.36,.36,.52,.52,.20,.02])*1.35,np.array([0,.12,.16,.36,.40,.46,.72,1.]),4)
def grab():
    """Grabstein in Sargform, steht auf z=0, Hoehe 1, vorn -y"""
    q=np.array([[-.23,0],[.23,0],[.34,.68],[.17,1.],[-.17,1.],[-.34,.68]]); c=q.mean(0); i=c+(q-c)*.80; P=np.array([[x,.1,z] for x,z in q]+[[x,-.08,z] for x,z in q]+[[x,-.1,z] for x,z in c+(q-c)*.93]+[[x,-.1,z] for x,z in i]+[[x,-.07,z] for x,z in c+(q-c)*.76],float); F=[]
    for k in range(4):
        for j in range(6): F.append([k*6+j,k*6+(j+1)%6,k*6+6+(j+1)%6,k*6+6+j])
    F+=[[24,25,26,29],[29,26,27,28]]; F=np.array(F); U=np.stack([P[:,0]*.5+.5,P[:,2]*.6],1); return P.astype(np.float32),F,U[F.ravel()].astype(np.float32)
def tuch(seed=5,n=14,m=16):
    """Tuch: haengt von z=0 bis -1, Breite 1, Falten, ausgefranster Saum, vorn -y"""
    r=np.random.default_rng(seed); x=np.linspace(-.5,.5,m); t=np.linspace(0,1,n); sa=1+r.uniform(-.09,.03,m); P=np.array([[u*(1-.06*q),-.035*np.sin(u*21+q*1.5)*(.35+.65*q)-.03*q,-q*(1 if k<n-1 else 1)*(1 if q<.9 else sa[i])] for k,q in enumerate(t) for i,u in enumerate(x)]); i=np.arange(n-1)[:,None]*m+np.arange(m-1); F=np.stack([i,i+m,i+m+1,i+1],-1).reshape(-1,4); U=np.array([[u+.5,1-q] for q in t for u in x]); return P.astype(np.float32),F,U[F.ravel()].astype(np.float32)
def teile_untote(): return {'KerzeGross':(*kerze(9,40,1),'wachs'),'Kerze0':(*kerze(0,12,2),'wachs'),'Kerze1':(*kerze(0,12,3),'wachs'),'Vorhang0':(*vorhang(1,1.35,2.35,.25,1.5),'wachs'),'Vorhang1':(*vorhang(2,2.2,3.45,.12,1.25),'wachs'),'Vorhang2':(*vorhang(4,.10,.62,.10,.85,72,9),'wachs'),'Kerzenflamme':(*flamme(),'flamme_still'),'Schiefer':(*tafel(),'schiefer'),'Quader':(*balken(.07),'quader'),'Spitze':(*spitze(),'quader'),'Grab':(*grab(),'quader'),'Tuch':(*tuch(),'tuch'),'Zweig':(*feder(0,5,3),'zypresse'),'Balken':(*balken(),'balken'),'Eisenband':(*balken(.05),'eisen'),'Dunkel':(*balken(.02),'dunkel'),**teamteile('BahnU',__import__('stufen').bahn_untote)}
class Bau:
    def __init__(s,seed): s.L=[]; s.r=np.random.default_rng(seed)
    def m(s,n,p,x,z,sc):
        x=un(x); y=un(np.cross(z,x)); z=np.cross(x,y); M=np.eye(4); M[:3,0]=x*sc[0]; M[:3,1]=y*sc[1]; M[:3,2]=z*sc[2]; M[:3,3]=p; s.L.append((n,M))
    def balken(s,a,b,d,e=None,n='Balken',up=(0,0,1)):
        a,b=np.array(a,float),np.array(b,float); v=b-a; up=np.array(up,float)
        if abs(un(v)@un(up))>.95: up=np.array([0,1.,0]) if abs(un(v)[1])<.9 else np.array([1.,0,0])
        s.m(n,a,v,up,(np.linalg.norm(v),d,e or d))
    def feder(s,p,x,z,l,w): j=s.r.normal; s.m(f'Feder{s.r.integers(2)}',np.array(p,float)+j(0,.012,3),un(x)+j(0,.035,3),un(z)+j(0,.05,3),(l*(1+j(0,.05)),w*(1+j(0,.05)),l*.5))
    def stein(s,p,g,rz=0,rx=0,ry=0):
        """Mauerstein auf Groesse g gebracht (Teil hat 1,36 x 0,62 x 0,50)"""
        c,n=np.cos(rz),np.sin(rz); R=np.array([[c,-n,0],[n,c,0],[0,0,1]]); 
        if rx or ry: a,b,u,v=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry); R=R@np.array([[u,0,v],[0,1,0],[-v,0,u]])@np.array([[1,0,0],[0,a,-b],[0,b,a]])
        M=np.eye(4); M[:3,:3]=R*(np.array(g)/np.array([1.36,.62,.50])); M[:3,3]=p; s.L.append((f'Mauer{s.r.integers(3)}',M))
    def mauer(s,a,b,h,d=.5,z0=0.,loch=(),lage=.36,lang=.72):
        """Mauer von a nach b (Grundriss) aus einzelnen Steinen. loch=(Mitte,halbe Breite,z unten,z oben) mit Rundbogen"""
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; rz=np.arctan2(e[1],e[0]); nl=round(h/lage); lg=h/nl; j=s.r.normal
        for q in range(nl):
            z=z0+(q+.5)*lg; t=-(q%2)*lang/2
            while t<L-.02:
                g=lang*s.r.uniform(.8,1.2); t0,t1=max(t,0),min(t+g,L); t+=g
                if t1-t0<.12: continue
                mm=(t0+t1)/2
                if any(abs(mm-c)<w+(t1-t0)*.3 and zu-.1<z<zo+.05 for c,w,zu,zo in loch): continue
                p=a+e*mm; s.stein((p[0],p[1],z),((t1-t0)*.985,d*s.r.uniform(.95,1.08),lg*.98),rz+j(0,.008))
        for c,w,zu,zo in loch:
            p=a+e*c; s.m('Dunkel',(p[0]-e[0]*w*1.15,p[1]-e[1]*w*1.15,(zu+zo)/2),(e[0],e[1],0),(0,0,1),(2.3*w,d*.35,zo-zu+.2))
            for k in range(5): th=pi*(k+.5)/5; q=p+e*np.cos(th)*(w+.10); s.stein((q[0],q[1],zo-.12+np.sin(th)*(w*.8)),(.24,d*1.12,.30),rz,0,pi/2-th)
    def sockel(s,x,y,g=.85,h=1.0,rz=0.):
        for q,(k,hh) in enumerate(((1.12,.36),(1.0,.34),(.88,.32))):
            z=sum((.36,.34,.32)[:q])*h/1.02+hh*h/1.02/2; s.stein((x,y,z),(g*k,g*k,hh*h),rz+s.r.normal(0,.03)+(pi/2 if q%2 else 0))
    def tafel(s,p,hoch,vorn,h,b,d=.12,n='Platte'):
        """Platte mit Mitte unten p, Hoehenrichtung hoch, Normale vorn"""
        s.m(n,p,hoch,vorn,(h,b,d))
    def setz(s,n,p,g,rz=0.):
        """Teil aufrecht hinstellen, Groesse g=(x,y,z)"""
        s.m(n,p,(np.cos(rz),np.sin(rz),0),(0,0,1),g)
    def kerze(s,x,y,z,h,r=.13): s.setz(f'Kerze{s.r.integers(2)}',(x,y,z),(r,r,h),s.r.uniform(0,6)); s.setz('Kerzenflamme',(x,y,z+h*.95+.03),(.17,.17,.42))
    def band(s,p,v,d,b=.16):
        p=np.array(p,float); v=un(v); s.balken(p-v*b/2,p+v*b/2,d,n='Eisenband')
def horst(H=11.):
    """Falkenhorst der Menschen: Holzgeruest auf Steinsockeln, Nest aus langen Stahlfedern"""
    B=Bau(4); r=B.r; u,o=1.75,.78; E=[(-1,-1),(1,-1),(1,1),(-1,1)]; P=lambda c,z:np.array([c[0]*(u+(o-u)*z/H),c[1]*(u+(o-u)*z/H),z])
    for c in E:
        B.sockel(c[0]*u*1.0,c[1]*u*1.0,1.25,1.5); B.balken(P(c,.9),P(c,H+.2),.46); v=P(c,H)-P(c,0)
        for z in(1.75,4.6,7.6,10.3): B.band(P(c,z),v,.53,.20)
    for z in(2.2,4.6,7.6,10.3):
        for i in range(4): a,b=P(E[i],z),P(E[(i+1)%4],z); d=un(b-a)*.35; B.balken(a-d,b+d,.26,.30)
    for z0,z1 in((2.3,4.5),(4.7,7.5),(7.7,10.2)):
        for i in range(4): B.balken(P(E[i],z0),P(E[(i+1)%4],z1),.17,.2); B.balken(P(E[(i+1)%4],z0)*[1.02,1.02,1],P(E[i],z1)*[1.02,1.02,1],.17,.2)
    B.balken((-3.3,-.95,9.2),(3.3,-.95,9.2),.24); 
    for x in(-2.5,2.5): B.balken((x*.36,-.95,7.9),(x*.92,-.95,9.1),.17); B.L.append(('Banner',np.array([[1.35,0,0,x],[0,1.35,0,-1.12],[0,0,1.45,9.1],[0,0,0,1.]])))
    for i in range(8): a=i/8*2*pi; B.balken((.75*np.cos(a),.75*np.sin(a),H-.9),(2.5*np.cos(a),2.5*np.sin(a),H+.95),.2)
    B.balken((-1.4,0,H+.1),(1.4,0,H+.1),2.6,.3)
    # Nest: Kraenze aus Federn, tangential geflochten, die aeusseren stehen ab
    for q,(R,z,n,l,ab,st) in enumerate(((1.5,H+.25,15,1.9,.30,.10),(2.1,H+.55,20,2.1,.30,.22),(2.65,H+.95,24,2.3,.34,.30),(3.05,H+1.35,28,2.4,.38,.34),(3.25,H+1.75,30,2.4,.42,.36),(3.2,H+2.05,30,2.2,.36,.30))):
        for i in range(n):
            a=(i+.5*(q%2))/n*2*pi+r.normal(0,.03); e=np.array([np.cos(a),np.sin(a),0]); t=np.array([-e[1],e[0],0]); x=t+e*(ab+r.normal(0,.06))+np.array([0,0,st+r.normal(0,.06)]); nrm=e*.9+np.array([0,0,-.35 if q<4 else .35]); B.feder(e*R*[1,1,0]-t*l*.35+[0,0,z],x,nrm,l,.72)
    for q,(R,z) in enumerate(((2.75,H+1.95),(2.3,H+1.5),(1.75,H+1.1),(1.0,H+.85))):
        n=int(R*8)
        for i in range(n): a=(i+.5*(q%2))/n*2*pi; e=np.array([np.cos(a),np.sin(a),0]); t=np.array([e[1],-e[0],0]); B.feder(e*R+t*-.7+[0,0,z],t+e*.05+[0,0,.05],-e*.7+[0,0,.8],1.7,.7)
    return B.L
def halle():
    """Kaserne Stufe 1: Steinsockel, Fachwerk, Tor in der Giebelseite, Dach aus Stahlfedern mit hochgezogener Spitze"""
    B=Bau(9); r=B.r; W,D0,D1,HW=3.55,-3.9,4.1,2.2; F=lambda y:np.clip((D0-y)/1.2+.0,0,1); zr=lambda y:6.0+1.35*np.clip((.5-y)/4.9,0,1.3)**1.9+.25*np.clip((y-2)/2.4,0,1)
    def dach(y,w):  # w 0 First .. 1 Traufe
        ue=1.22; return np.array([w*W*ue,y,zr(y)-(zr(y)-6.0+3.62)*(w**.80)])
    B.mauer((-W,D0),(-W,D1),HW,loch=[(1.6+k*1.5,.22,.75,1.55) for k in range(4)]); B.mauer((W,D1),(W,D0),HW,loch=[(1.6+k*1.5,.22,.75,1.55) for k in range(4)]); B.mauer((W,D1),(-W,D1),HW+.1); B.mauer((-W,D0),(-1.45,D0),HW-.7); B.mauer((1.45,D0),(W,D0),HW-.7)
    for x in(-W-.1,-1.55,1.55,W+.1): B.sockel(x,D0-.18,.88,1.25)
    for x in(-W-.12,W+.12):
        for y in(-1.2,1.5,D1): B.sockel(x,y,.8,1.1)
        for y in(D0-.18,-1.2,1.5,D1): B.balken((x,y,.95),(x,y,HW+.35),.36)
        B.balken((x,D0-.7,HW+.3),(x,D1+.5,HW+.3),.34)
    # Giebel vorn: Pfosten, Riegel, Streben, Bogen
    y=D0-.18
    for x in(-1.55,1.55): B.balken((x,y,1.1),(x,y,4.15),.42)
    for x in(-W-.1,W+.1): B.balken((x,y,1.1),(x,y,HW+.5),.40)
    B.balken((-W-.5,y-.05,2.75),(W+.5,y-.05,2.75),.36,.40); B.balken((-2.3,y-.05,4.05),(2.3,y-.05,4.05),.30,.34); B.balken((0,y,2.8),(0,y,6.7),.34)
    for s in(-1,1): B.balken((s*1.5,y,2.9),(s*.15,y,4.0),.2); B.balken((s*2.9,y,2.8),(s*1.6,y,3.9),.2); B.balken((s*1.4,y,4.1),(s*.1,y,5.4),.2)
    for x in np.arange(-3.3,3.4,.30):   # Bretterschalung im Giebel
        t=HW+.45+max(0,(zr(D0)-HW-.9)*(1-(abs(x)/(W*1.1))**.80)); 
        if t>2.95: B.balken((x,D0+.10,2.6),(x,D0+.10,t),.29,.08,up=(0,1,0))
        if abs(x)>1.4: B.balken((x,D0+.05,1.4),(x,D0+.05,2.75),.29,.08,up=(0,1,0))
    for k in range(9): th=pi*(k)/9; th2=pi*(k+1)/9; B.balken((1.4*np.cos(th),y-.1,1.75+.85*np.sin(th)),(1.4*np.cos(th2),y-.1,1.75+.85*np.sin(th2)),.26,.22,up=(0,1,0))
    for x in np.arange(-1.2,1.21,.267): B.balken((x,D0-.02,.04),(x,D0-.02,1.75+.8*np.sqrt(max(0,1-(x/1.42)**2))),.255,.14,up=(0,1,0))
    for z in(.55,1.75): 
        for s in(-1,1): B.balken((s*1.3,D0-.12,z),(s*.12,D0-.12,z),.13,.05,n='Eisenband',up=(0,1,0))
    B.balken((0,D0-.12,.05),(0,D0-.12,2.55),.09,.06,n='Eisenband',up=(0,1,0))
    for x in(-1.55,1.55): B.band((x,y,2.75),(1,0,0),.50,.5); B.band((x,y,1.35),(0,0,1),.49,.14)
    B.band((0,y-.04,4.05),(1,0,0),.42,.5)
    for s in(-1,1): B.balken((s*1.75,y-.35,2.55),(s*3.75,y-.35,2.55),.13); B.L.append(('Banner',np.array([[1.0,0,0,s*2.65],[0,1.,0,y-.42],[0,0,1.0,2.52],[0,0,0,1.]])))
    # Dachhaut unter den Federn und Ortgang
    ys=np.linspace(D0-1.0,D1+.75,9); wt=np.linspace(0,1,6)
    for s in(-1,1):
        for w0,w1 in zip(wt[:-1],wt[1:]):
            for y0,y1 in zip(ys[:-1],ys[1:]):
                a=dach((y0+y1)/2,w0)*[s,1,1]; b=dach((y0+y1)/2,w1)*[s,1,1]; v=b-a; n=un(np.cross(v,[0,1,0])); n=n*np.sign(n[2]); B.m('Dunkel',a-n*.13,v,n,(np.linalg.norm(v)*1.05,(y1-y0)*1.05,.08))
        for yy in(D0-.95,D1+.7):
            for w0,w1 in zip(wt[:-1],wt[1:]): B.balken(dach(yy,w0)*[s,1,1]-[0,0,.2],dach(yy,w1)*[s,1,1]-[0,0,.2],.2,.3)
        Rn=7
        for q in range(Rn):       # von der Traufe zum First, jede Reihe deckt die darunter
            w=.80-q*.128; n=10 if q else 11
            for i in range(n+1):
                y0=D0-1.05+(i+.5*(q%2))/n*(D1+.4-D0+1.05); w_=max(w,.0); p=dach(y0,w_); p2=dach(y0+.12,min(w_+.12,1.05)); v=un(p2-p)*[s,1,1]; v=un(v+np.array([0,.50+r.normal(0,.05),0])); dn=un(np.cross(dach(y0,w_+.1)-p,[0,1,0])); dn=dn*np.sign(dn[2])*[s,1,1]
                l=2.35 if q else 2.75; B.feder(p*[s,1,1]+dn*(.05+.012*q),v+dn*.03,dn+np.array([0,-.16,0]),l*r.uniform(.96,1.18),1.12)
        for i in range(7):        # Schwungfedern an der hinteren Traufe
            y0=D1-1.8+i*.42; p=dach(y0,.86)*[s,1,1]; B.feder(p+[0,0,.1],[s*.55,.9,-.32],[s*.35,0,.9],2.6+.12*i,1.0)
    for i in range(15):           # First: Federn von vorn nach hinten, vorn die Spitze
        y0=D0-1.35+i*.62; z=zr(y0)+.10; dz=(zr(y0+.6)-zr(y0))/.6
        for s in(-1,1): B.feder((s*.10,y0,z),[s*.10,1,dz],[s*.75,0,.7],1.9,1.05)
    y0=D0-1.3; B.feder((0,D0-.2,zr(D0-.2)+.1),[0,-1,.62],[0,.5,.85],2.0,.5); B.feder((.1,D0-.4,zr(D0-.4)),[.05,-1,.42],[.4,.3,.8],1.7,.5); B.feder((-.1,D0-.4,zr(D0-.4)),[-.05,-1,.42],[-.4,.3,.8],1.7,.5)
    return B.L
def schmiede():
    """Wahrzeichen der Orcs: runde Schmiede, sechzehn Schlote, glutrote Boegen, Plattendach"""
    B=Bau(21); r=B.r; N=16; R=5.2
    for i in range(N):
        a=i/N*2*pi; e=np.array([np.cos(a),np.sin(a),0]); t=np.array([-e[1],e[0],0]); a2=a+pi/N; f=np.array([np.cos(a2),np.sin(a2),0]); g=np.array([-f[1],f[0],0])
        H=9.4+r.uniform(-.25,.35); B.balken(e*(R+.75),e*(R+.02)+[0,0,4.3],1.15,1.0,n='Strebe'); B.balken(e*(R-.1)+[0,0,3.6],e*(R-.1)+[0,0,H],.72,n='Eisenbalken')
        for z in(5.4,7.2,H-.12): B.balken(e*(R-.1)+[0,0,z-.12],e*(R-.1)+[0,0,z+.12],.9,n='Eisenband')
        B.tafel(e*(R-.1)+[0,0,H+.02],e,(0,0,1),.5,.5,.06,'Glut'); B.L[-1][1][:3,3]-=e*.25
        B.tafel(f*R*.985,(0,0,1),f,3.7,2.1,.25); B.tafel(f*(R*.985+.10),(0,0,1),f,1.9,1.05,.12,'Glut')
        for k in range(5): th=pi*(k+.5)/5; B.stein(f*(R+.13)+g*np.cos(th)*.66+[0,0,1.55+.62*np.sin(th)],(.40,.5,.34),a2+pi/2,0,pi/2-th)
        for sd in(-1,1): B.stein(f*(R+.13)+g*sd*.68+[0,0,.75],(.32,.5,1.5),a2+pi/2)
        for q,(r0,r1,z0,z1) in enumerate(((5.35,3.7,3.75,4.75),(3.8,2.0,4.68,5.4),(2.1,.2,5.34,5.7))):
            p=f*r0+[0,0,z0]; v=f*(r1-r0)+[0,0,z1-z0]; n=un(np.cross(g,v)); n=n*np.sign(n[2]); B.tafel(p,v,n,np.linalg.norm(v)*1.03,2*pi*(r0*.72+r1*.28)/N*1.05,.16)
    for i in range(24): a=i/24*2*pi; B.stein((6.25*np.cos(a),6.25*np.sin(a),.12),(1.62,.8,.34),a+pi/2)
    return B.L
def esse():
    """Kaserne der Orcs, Stufe 1: genietete Eisenplatten, Lochtafeln mit Glut, Amboss ueber dem Tor"""
    B=Bau(22); r=B.r; W,D0,D1,H=4.1,-3.7,3.9,3.35
    def wand(a,b,nn,loch):
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([e[1],-e[0],0.]); k=round(L/2.05); w=L/k; E=np.array([e[0],e[1],0.])
        B.mauer(a,b,1.0,.55)
        for i in range(k):
            p=np.array([*(a+e*(i+.5)*w),1.0]); 
            if i in loch: B.tafel(p+n*.12,(0,0,1),n,H-1.25,w*.97,.18,'Lochtafel')
            else: B.tafel(p+n*.12,(0,0,1),n,H-1.25,w*.97,.18)
        for i in range(k+1): 
            if (i in(0,)) : continue
            if i==k: continue
            q=np.array([*(a+e*i*w),0.]); B.balken(q+n*1.05,q+n*.22+[0,0,H+.55],.92,.80,n='Strebe',up=E)
        B.balken(np.array([*a,H-.05])+n*.1,np.array([*b,H-.05])+n*.1,.42,.36,n='Eisenbalken')
    wand((-W,D0),(-W,D1),0,()) if 0 else None
    wand((-W,D1),(-W,D0),0,(0,1,2,3)); wand((W,D0),(W,D1),0,(0,1,2,3)); wand((W,D1),(-W,D1),0,(1,2)); 
    for sx in(-1,1):
        for y in(D0,D1): c=np.array([sx*W,y,0]); o=un([sx,np.sign(y),0]); B.balken(c+o*1.15,c+o*.18+[0,0,H+.95],1.15,1.1,n='Strebe',up=(0,0,1) if 0 else (o[1],-o[0],0))
        B.mauer((sx*1.35 if sx<0 else 1.35,D0) if 0 else ((-W,D0) if sx<0 else (1.35,D0)),(-1.35,D0) if sx<0 else (W,D0),1.0,.55); B.tafel((sx*2.72,D0-.12,1.0),(0,0,1),(0,-1,0),H-1.25,2.7,.18,'Lochtafel')
        B.balken((sx*1.62,D0-1.15,0),(sx*1.55,D0-.2,H+.75),.95,.85,n='Strebe',up=(1,0,0)); B.balken((sx*2.0,D0-.75,2.75),(sx*3.6,D0-.75,2.75),.13,n='Eisenband'); B.L.append(('Banner',np.array([[1.05,0,0,sx*2.8],[0,1.,0,D0-.85],[0,0,1.05,2.72],[0,0,0,1.]])))
    B.balken((-W,D0,H-.05),(W,D0,H-.05),.46,.4,n='Eisenbalken'); B.balken((-1.6,D0-.3,2.75),(1.6,D0-.3,2.75),.7,.55,n='Eisenbalken')
    for x in np.arange(-1.12,1.2,.28): B.balken((x,D0-.05,.03),(x,D0-.05,2.5),.27,.14,up=(0,1,0))
    for z in(.6,1.9): B.balken((-1.25,D0-.16,z),(1.25,D0-.16,z),.16,.06,n='Eisenband',up=(0,1,0))
    B.balken((0,D0-.16,0),(0,D0-.16,2.5),.10,.07,n='Eisenband',up=(0,1,0))
    # Amboss ueber dem Tor: Fuss, Taille, Bahn, Horn
    y=D0-.25; B.balken((-.75,y,3.2),(.75,y,3.2),.8,.36,n='Eisenbalken'); B.balken((-.42,y,3.55),(.42,y,3.55),.5,.5,n='Eisenbalken'); B.balken((-.95,y,4.02),(1.0,y,4.02),.86,.52,n='Eisenbalken'); B.balken((-.9,y,4.05),(-2.05,y,4.24),.7,.40,n='Strebe'); B.balken((.95,y,4.1),(1.6,y,4.16),.62,.32,n='Strebe')
    # Plattendach mit flacher Neigung, Rand aus Zinnenbalken
    nx,ny=5,4
    for i in range(nx):
        for k in range(ny):
            x0=-W+(i+.5)*2*W/nx; y0=D0+(k)*(D1-D0)/ny; z=H+.12+.42*(1-abs(x0)/W); B.tafel((x0,y0,z),(0,1,.0),(np.sign(x0)*.1,0,1) if abs(x0)>.1 else (0,0,1),(D1-D0)/ny*1.0,2*W/nx*1.01,.16+r.uniform(0,.03))
    for x in(-W,W): B.balken((x,D0,H+.34),(x,D1,H+.34),.46,.4,n='Eisenbalken')
    for yy in(D0,D1): B.balken((-W,yy,H+.34),(W,yy,H+.34),.46,.4,n='Eisenbalken')
    for x,yy in((-1.9,2.3),(1.9,1.4)):
        B.balken((x,yy,H+.2),(x,yy,H+1.0),1.5,n='Eisenbalken'); B.balken((x,yy,H+.9),(x,yy,H+2.1),1.12,n='Eisenbalken'); B.balken((x,yy,H+1.95),(x,yy,H+2.25),1.4,n='Eisenbalken'); B.tafel((x-.42,yy,H+2.27),(1,0,0),(0,0,1),.84,.84,.05,'Glut')
    return B.L
def stundenkerze():
    """Wahrzeichen der Untoten: grosse Kerze mit eingeritzten Stunden auf drei achteckigen Stufen, Wachs laeuft herab"""
    B=Bau(31); r=B.r
    for R,z0,h in((4.7,0,1.25),(3.4,1.25,1.25),(2.3,2.5,1.5)):
        P=[np.array([np.cos(pi/8+k*pi/4),np.sin(pi/8+k*pi/4)])*R for k in range(8)]
        for k in range(8): a,b=P[k],P[(k+1)%8]; B.mauer(a,b,h-.22,.55,z0=z0,lage=.34,lang=.8)
        for k in range(8): a,b=P[k]*1.03,P[(k+1)%8]*1.03; B.balken((*a,z0+h-.11),(*b,z0+h-.11),.95,.24,n='Quader'); B.balken((*(a*.80),z0+h-.115),(*(b*.80),z0+h-.115),1.15,.23,n='Quader')
        for k in range(4): B.balken((*(P[k]*.7),z0+h-.13),(*(P[k+4]*.7),z0+h-.13),R*.6,.22,n='Quader')
    B.setz('Vorhang0',(0,0,4.0),(1,1,1)); B.setz('Vorhang1',(0,0,2.52),(1,1,1),.8); B.setz('KerzeGross',(0,0,3.95),(1.5,1.5,8.9)); B.setz('Dunkel',(-.05,0,12.6),(.1,.1,.75)); B.setz('Kerzenflamme',(0,0,12.75),(.85,.85,1.9))
    for k in range(9): a=r.uniform(0,2*pi); R=r.choice([2.85,4.0]); B.kerze(R*np.cos(a),R*np.sin(a),2.5 if R<3 else 1.25,r.uniform(.5,1.0),.17)
    return B.L
def gruft():
    """Kaserne der Untoten, Stufe 1: Mausoleum mit Sargportal, geschwungenem Schieferdach, Kerzen und Tuechern"""
    B=Bau(32); r=B.r; W,D0,D1,H=3.9,-2.9,3.7,3.1
    B.balken((-W-.35,(D0+D1)/2,.2),(W+.35,(D0+D1)/2,.2),D1-D0+.9,.4,n='Quader')
    B.mauer((-W,D0),(-1.35,D0),H,.55,z0=.35,lage=.42,lang=.95); B.mauer((1.35,D0),(W,D0),H,.55,z0=.35,lage=.42,lang=.95); B.mauer((W,D0),(W,D1),H,.55,z0=.35,lage=.42,lang=.95); B.mauer((W,D1),(-W,D1),H,.55,z0=.35,lage=.42,lang=.95); B.mauer((-W,D1),(-W,D0),H,.55,z0=.35,lage=.42,lang=.95)
    T=H+.35
    for a,b in(((-W-.3,D0-.12),(W+.3,D0-.12)),((-W-.3,D1+.12),(W+.3,D1+.12)),((-W-.12,D0),(-W-.12,D1)),((W+.12,D0),(W+.12,D1))): B.balken((*a,T+.1),(*b,T+.1),.7,.3,n='Quader'); B.balken((*a,T-.16),(*b,T-.16),.5,.2,n='Quader')
    # Pfeiler und schmale Fenster mit Kerzenschein
    for sx in(-1,1):
        for y in(D0,.4,D1): B.balken((sx*(W+.12),y,.3),(sx*(W+.12),y,T-.1),.62,n='Quader')
        for y in(-1.25,2.05): B.balken((sx*(W+.24),y,1.1),(sx*(W+.24),y,2.75),.62,.12,n='Dunkel',up=(1,0,0)); B.kerze(sx*(W+.40),y,1.12,.55,.12); B.balken((sx*(W+.38),y-.5,1.04),(sx*(W+.38),y+.5,1.04),.34,.16,n='Quader')
        B.setz('Spitze',(sx*(W+.12),D0-.1,T+.2),(.62,.62,1.5),pi/4); B.setz('Spitze',(sx*(W+.12),D1+.1,T+.2),(.62,.62,1.5),pi/4)
        B.setz('Tuch',(sx*2.75,D0-.42,T-.25),(.95,1.2,2.5)); B.balken((sx*2.1,D0-.42,T-.24),(sx*3.4,D0-.42,T-.24),.08,n='Eisenband')
        # Sockel neben der Treppe mit Kerzen und Wachs
        B.balken((sx*2.0,D0-.2,.5),(sx*2.0,D0-1.95,.5),.95,1.0,n='Quader'); B.setz('Vorhang2',(sx*2.0,D0-1.45,1.0),(.82,.82,.95),r.uniform(0,6))
        for dx,dy,h in((-.18,-1.6,.85),(.2,-1.3,.55),(-.05,-1.1,1.15),(.22,-.75,.45)): B.kerze(sx*2.0+dx,D0+dy,1.02,h,.14)
    # Sargportal
    q=[(-.95,.35),(-1.5,2.75),(-.8,4.15),(.8,4.15),(1.5,2.75),(.95,.35)]
    for a,b in zip(q[:-1],q[1:]): B.balken((a[0],D0-.55,a[1]),(b[0],D0-.55,b[1]),.42,1.5,n='Quader',up=(0,-1,0) if 0 else un((-(b[1]-a[1]),0,b[0]-a[0]))); B.balken((a[0]*1.09,D0-1.32,a[1]*1.02),(b[0]*1.09,D0-1.32,b[1]*1.02),.62,.2,n='Quader',up=un((-(b[1]-a[1]),0,b[0]-a[0])))
    B.balken((0,D0-.1,.4),(0,D0-.1,4.0),2.5,.1,n='Dunkel',up=(0,1,0)); 
    for x,h in((-.55,.7),(-.3,1.1),(.42,.9)): B.kerze(x,D0-.45,.42,h,.12)
    for k in range(4): B.balken((-1.5,D0-1.0-.32*k,.36-.09*k-.06),(1.5,D0-1.0-.32*k,.36-.09*k-.06),.9,.18,n='Quader')
    # Walmdach, unten flach auslaufend
    n=7; yc=(D0+D1)/2; dh=(D1-D0)/2+.35; wh=W+.4; Z0=T+.2; hz=2.9; g=[]
    for k in range(n+1): t=k/n; g.append((wh*(1-t)+1.7*t,dh*(1-t)+.10*t,Z0+hz*(.35*t+.65*t**1.9)))
    for k in range(n):
        (w0,d0,z0),(w1,d1,z1)=g[k],g[k+1]
        for ax,sg in((0,-1),(0,1),(1,-1),(1,1)):
            m0,m1=(w0,w1) if ax==0 else (d0,d1); o0,o1=(d0,d1) if ax==0 else (w0,w1); c=max(1,round(2*m0/.92))
            for i in range(c):
                f=(i+.5)/c*2-1; j=.012*r.normal(); A=np.array([f*m0,yc+sg*o0,z0+j]) if ax==0 else np.array([sg*o0,yc+f*m0,z0+j]); C=np.array([f*m1,yc+sg*o1,z1+j]) if ax==0 else np.array([sg*o1,yc+f*m1,z1+j]); v=C-A; e=np.array([1.,0,0]) if ax==0 else np.array([0,1.,0]); nn=np.cross(e,v); nn=nn*np.sign(nn[2]+1e-9); nn=un(nn)+un(v)*.05; B.tafel(A,v,nn,np.linalg.norm(v)*1.12,(m0+m1)/c*1.0,.09,'Schiefer')
        for sx in(-1,1):
            for sy in(-1,1): B.balken((sx*w0,yc+sy*d0,z0+.05),(sx*w1,yc+sy*d1,z1+.05),.30,.24,n='Quader')
    B.balken((-1.75,yc,g[-1][2]+.06),(1.75,yc,g[-1][2]+.06),.42,.34,n='Quader')
    for x in(-1.7,1.7): B.setz('Spitze',(x,yc,g[-1][2]+.1),(.6,.6,1.35),pi/4)
    return B.L
def grabfeld(seed):
    """Kleinteile neben den Wegen, hoechstens 1,5 m: Sargsteine, Kerzen, Wachs"""
    B=Bau(seed); r=B.r
    for k in range(4): x=(k-1.5)*1.75+r.normal(0,.08); y=r.normal(0,.1); B.stein((x,y,.12),(1.05,.62,.26),r.normal(0,.05)); B.L.append(('Grab',np.array([[1.15,0,0,x],[0,1.2,0,y],[0,0,1.15,.22],[0,0,0,1.]]))); 
    for k in(0,2): x=(k-1.5)*1.75; B.setz('Vorhang2',(x+.75,-.35,.10),(.45,.45,.12),k); B.kerze(x+.70,-.38,.1,.55,.10); B.kerze(x+.90,-.25,.1,.32,.10)
    return B.L
def zypresse(seed):
    B=Bau(seed); r=B.r; h=6.6+r.uniform(0,1.6); B.balken((0,0,-.3),(0,0,1.4),.34)
    for k in range(620):
        t=(k+.5)/620; t=t**.85; a=k*2.39996; R=1.02*np.sin(pi*min(1,(t*.93+.07))**.62)**.8*(1-t*.35)+.02; e=np.array([np.cos(a),np.sin(a),0]); B.m('Zweig',e*R*.72+[0,0,.55+t*(h-1.1)],un(e*.42+[0,0,1]+r.normal(0,.13,3)),un(e-[0,0,.35]+r.normal(0,.2,3)),(r.uniform(.75,1.15),r.uniform(.30,.44),.6))
    return B.L
def mit_stufen(volk,f,basis,te):
    import stufen as St; G=grundteile(te); d={f'halle{n}':f(n,Bau(80+n),basis()) for n in(1,2,3)}; d['ruine']=St.ruine(d['halle1'],G,{'menschen':7,'orcs':8,'untote':9}[volk]); return d
def grundteile(te):
    """Umrisse aller Teile, auch der Mauersteine aus daten.json (1,36 x 0,62 x 0,50)"""
    G=dict(te); st=np.array([[-.68,-.31,-.25],[.68,.31,.25]]); G.update({f'Mauer{i}':(st,) for i in range(3)}); G['Banner']=(np.array([[-.5,-.05,-1.8],[.5,.05,0.]]),); return G
def teamteile(b,f): import stufen as St; return {'Teamtuch':(*St.tuch_haengend(),'team'),f'{b}0':(*f(1),'team'),f'{b}1':(*f(-1),'team')}
def bauten_untote(): import stufen as St; return {'kerze':stundenkerze(),**mit_stufen('untote',St.untote,gruft,teile_untote()),'graeber0':grabfeld(41),'graeber1':grabfeld(42),'zypresse0':zypresse(51),'zypresse1':zypresse(52)}
def texturen_untote(W):
    n=512; S=(n,n); y,x=np.mgrid[0:n,0:n]/n; n1=fbm(S,(4,4),5,61); n2=fbm(S,(40,9),4,62); C=pal3(np.clip(.5+n1*.45+n2*.35,0,1),['#4d525c','#646a75','#7c838f','#9aa1ac']); e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); C=C*(1-.55*sm(.02,.0,e))[...,None]; C=C+(hexc('b4bac4')-C)*(sm(.05,.02,e)*sm(.0,.02,e)*.4)[...,None]; H=(n2*.5+n1*.4+sm(0,.05,e)*.8).astype(np.float32); gx=cv2.Sobel(H,cv2.CV_32F,1,0)*1.2; gy=cv2.Sobel(H,cv2.CV_32F,0,1)*1.2; N=np.stack([-gx,gy,np.ones_like(H)],-1); N=N/np.linalg.norm(N,axis=-1,keepdims=True)*.5+.5
    Z=np.load('/root/w/out/malspur.npy').astype(np.float32); z=cv2.resize(Z[:260,300:560],(n,n),interpolation=2); C=C*np.exp(z*1.1); C=C+(C.mean((0,1))-C)*.25
    m=1024; z2=cv2.resize(Z[600:1000,200:600],(m,m),interpolation=2); g=fbm((m,m),(3,3),4,71)[...,None]; K=pal3(np.clip(.5+g[...,0]*.35,0,1),['#686a70','#7a7c81','#8b8c8f','#9b9a98'])*np.exp(z2*1.4); h2=z2.mean(-1); gx=cv2.Sobel(h2,cv2.CV_32F,1,0)*1.1; gy=cv2.Sobel(h2,cv2.CV_32F,0,1)*1.1; N2=np.stack([-gx,gy,np.ones_like(h2)],-1); N2=N2/np.linalg.norm(N2,axis=-1,keepdims=True)*.5+.5
    for a,b in(('quader_c',K),('quader_n',N2),('schiefer_c',C),('schiefer_n',N)): cv2.imwrite(W+a+'.webp',(np.clip(b,0,1)*255).astype(np.uint8)[...,::-1],[64,86])
def bauten_orcs(): import stufen as St; return {'schmiede':schmiede(),**mit_stufen('orcs',St.orcs,esse,teile_orcs())}
def bauten(): import stufen as St; return {'horst':horst(),**mit_stufen('menschen',St.menschen,halle,teile())}
def texturen(W):
    sv=lambda n,x,q=86:cv2.imwrite(W+n+'.webp',(np.clip(x,0,1)*255).astype(np.uint8)[...,::-1],[64,q])
    def nrm(H,k): gx=cv2.Sobel(H.astype(np.float32),cv2.CV_32F,1,0)*k; gy=cv2.Sobel(H.astype(np.float32),cv2.CV_32F,0,1)*k; N=np.stack([-gx,gy,np.ones_like(H)],-1); return N/np.linalg.norm(N,axis=-1,keepdims=True)*.5+.5
    # Feder: v von Kiel (unten) zur Spitze (oben)
    h,w=1024,512; S=(h,w); v=np.linspace(1,0,h)[:,None]*np.ones((1,w)); u=(np.linspace(0,1,w)[None,:]*np.ones((h,1))-.5)*2; a=np.abs(u); rand=np.interp(v,[0,.06,.25,.6,.82,.94,1.],[.16,.34,.48,.47,.31,.13,.01])*2*.98
    n1=fbm(S,(12,6),5,2); n2=fbm(S,(50,24),4,3); ph=(v*26-a*5.2+n1*.10); ba=np.abs((ph%1)-.5)*2; ri=np.floor(ph); rr=np.random.default_rng(3).random(200)[(ri.astype(int)+20)%200]; fe=np.abs(((v*150-a*30)%1)-.5)*2
    H=.35*np.minimum(ba*2.2,1)+.05*fe+.5*np.clip(1-a/.055,0,1)**.5+n2*.10-1.0*np.clip((a-rand+.05)/.05,0,1)*.4
    C=pal3(np.clip(.42+n1*.35+n2*.2+(rr-.5)*.35,0,1),['#3d4045','#575b61','#73777c','#8d9194']); C=C*(.76+.24*np.clip(ba*2.4,0,1))[...,None]; C=C*(1+.06*(fe-.5))[...,None]; C=C*np.clip(.30+.95*v,0,1.12)[...,None]
    k=np.clip(1-a/.05,0,1); C=C+(hexc('b5b9ba')-C)*(k*.40)[...,None]; ed=sm(.09,.02,rand-a)*(.55+.45*n2.clip(-1,1)); C=C+(hexc('ccd3d6')-C)*np.clip(ed*.6,0,.7)[...,None]
    ro=sm(.25,.65,n1+n2*.4)*.35; C=C+(hexc('5a4636')-C)*ro[...,None]; re=sm(.1,.6,fbm(S,(9,5),4,8)+(v-.6)*.7)*.35; C=C+(hexc('c9d2d6')-C)*re[...,None]
    sv('feder_c',C); sv('feder_n',nrm(H,1.1))
    # Holz: v laengs, u rundum in vier Seiten
    h,w=1024,512; S=(h,w); la=fbm(S,(3,34),5,11); fi=fbm(S,(9,120),4,12); n1=fbm(S,(8,8),4,13); us=(np.arange(w)/w*4)%1; kante=np.minimum(us,1-us)[None,:]*np.ones((h,1)); ri=sm(.42,.62,fbm(S,(4,46),3,14))
    C=pal3(np.clip(.45+la*.45+fi*.25+n1*.15,0,1),['#33241a','#4d3727','#694d36','#866749']); C=C*(1-.55*ri)[...,None]; C=C+(hexc('9c8467')-C)*(sm(.07,.0,kante)*(.45+.4*n1))[...,None].clip(0,.6); C=C+(hexc('b3b8b4')-C)*(sm(.2,.7,n1+fi*.4)*.22)[...,None]
    H=la*.5+fi*.35-ri*.8; sv('balken_c',C); sv('balken_n',nrm(H,1.1))
def texturen_orcs(W):
    sv=lambda n,x,q=86:cv2.imwrite(W+n+'.webp',(np.clip(x,0,1)*255).astype(np.uint8)[...,::-1],[64,q])
    def nrm(H,k): gx=cv2.Sobel(H.astype(np.float32),cv2.CV_32F,1,0)*k; gy=cv2.Sobel(H.astype(np.float32),cv2.CV_32F,0,1)*k; N=np.stack([-gx,gy,np.ones_like(H)],-1); return N/np.linalg.norm(N,axis=-1,keepdims=True)*.5+.5
    def eisen(S,sd): 
        n1=fbm(S,(5,5),5,sd); n2=fbm(S,(30,30),4,sd+1); C=pal3(np.clip(.42+n1*.5+n2*.25,0,1),['#25211f','#3a3431','#514944','#6a605a']); ro=sm(.05,.6,n1*.6+n2*.5+.1)*.5; return C+(hexc('6e4a33')-C)*ro[...,None],n1,n2
    def niet(S,pts,r): y,x=np.mgrid[0:S[0],0:S[1]]; H=np.zeros(S); 
    def nieten(H,C,pts,r):
        for px,py in pts:
            x0,x1,y0,y1=max(0,int(px-2*r)),min(H.shape[1],int(px+2*r)+1),max(0,int(py-2*r)),min(H.shape[0],int(py+2*r)+1); yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.hypot(xx-px,yy-py)/r; k=np.sqrt(np.clip(1-d*d,0,1)); H[y0:y1,x0:x1]=np.maximum(H[y0:y1,x0:x1],k*1.6); C[y0:y1,x0:x1]*=(1-.5*np.clip(1-np.abs(d-1.15)/.35,0,1))[...,None]; C[y0:y1,x0:x1]+=((hexc('8f857c')-C[y0:y1,x0:x1])*(k*.55)[...,None])
    # Tafel mit Rahmen und Nieten
    n=768; S=(n,n); C,n1,n2=eisen(S,31); y,x=np.mgrid[0:n,0:n]/n; e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); H=n2*.12+.5*sm(.135,.12,e); C=C*(1-.45*sm(.02,.0,np.abs(e-.13)))[...,None]*(1-.6*sm(.012,.0,e))[...,None]; C=C+(hexc('8d8278')-C)*(sm(.016,.0,np.abs(e-.018))*.35*(1+n2))[...,None].clip(0,.5)
    q=[.065,.21,.355,.5,.645,.79,.935]; nieten(H,C,[(a*n,b*n) for a in q for b in(.065,.935)]+[(b*n,a*n) for a in q[1:-1] for b in(.065,.935)],n*.021); sv('platte_c',C); sv('platte_n',nrm(H,1.6))
    # Lochtafel: runde Sternloecher, dahinter Glut
    C,n1,n2=eisen(S,41); H=n2*.12+.5*sm(.085,.07,e); r=np.random.default_rng(6); L=np.zeros(S); P=[]
    while len(P)<120:
        p=r.uniform(.12,.88,2)
        if all(np.hypot(*(p-o[:2]))>.055 for o in P): P.append((*p,r.choice([.0085,.011,.015,.020],p=[.35,.35,.2,.1])))
    for px,py,ra in P: d=np.hypot(x-px,y-py); L=np.maximum(L,sm(ra+.003,ra-.002,d)); C*=(1-.5*sm(ra*1.9,ra,d))[...,None]
    H-=L*1.5; g=(.75+.25*n1)*(1.1-.35*y); E=np.stack([L*g,L*g*.42,L*g*.08],-1); C=C*(1-L[...,None]); C=C+(hexc('7a3a18')-C)*(cv2.GaussianBlur(L.astype(np.float32),(0,0),9)*.55*(1-L))[...,None]; q=[.04,.2,.36,.52,.68,.84,.96]; nieten(H,C,[(a*n,b*n) for a in q for b in(.04,.96)]+[(b*n,a*n) for a in q[1:-1] for b in(.04,.96)],n*.014); sv('loch_c',C); sv('loch_n',nrm(H,1.4)); sv('loch_e',E)
    # Pfeiler: vier Seiten nebeneinander, Nietenreihen an den Kanten
    h,w=1024,512; S=(h,w); C,n1,n2=eisen(S,51); u=(np.arange(w)/w*4)%1; e=np.minimum(u,1-u)[None,:]*np.ones((h,1)); v=np.linspace(1,0,h)[:,None]; ab=np.minimum(np.abs(v-.0),np.abs(v-1)); ab=np.minimum(ab,np.abs(v-.36)); H=n2*.12+.4*sm(.16,.13,e)+.5*sm(.035,.03,ab); C=C*(1-.4*sm(.03,.0,np.abs(e-.15)))[...,None]*(1-.45*sm(.006,.0,np.abs(ab-.034)))[...,None]; C=C+(hexc('948a80')-C)*(sm(.05,.0,e)*(.35+.3*n1))[...,None].clip(0,.5)
    nieten(H,C,[(w*(k/4+o),h*z) for k in range(4) for o in(.03,.22) for z in np.linspace(.05,.95,13)],w*.0125); sv('strebe_c',C); sv('strebe_n',nrm(H,1.5))
def pal3(t,cols):
    t=np.clip(t,0,.9999)*(len(cols)-1); i=t.astype(int); f=(t-i)[...,None]; C=np.stack([hexc(c) for c in cols]); return C[i]*(1-f)+C[np.minimum(i+1,len(cols)-1)]*f
def schreiben(volk,TE,BA):
    import json,base64; from geo import vn
    T=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]); Ti=T.T; Z=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1); b=lambda a:base64.b64encode(a.tobytes()).decode(); J={'teile':{},'bauten':{}}
    for n,(p,f,uv,g) in TE.items():
        weich=n.startswith(('Team','Bahn','Birke','Stumpf','Laubk','Blatt','Feder','Korn','Kerze','Vorhang','Tuch','Zweig')); P=p[f].reshape(-1,3); N=vn(p,f)[f].reshape(-1,3) if weich else np.repeat(un_(np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]])),4,0); i=np.arange(len(P)).reshape(-1,4); I=np.concatenate([i[:,[0,1,2]],i[:,[0,2,3]]]).ravel()
        J['teile'][n]={'g':g,'p':b(Z(P).astype(np.float32)),'n':b(Z(N).astype(np.float32)),'uv':b(uv.astype(np.float32)),'i':b(I.astype(np.uint16))}
    for k,L in BA.items():
        O={}
        for n,M in L: O.setdefault(n,[]).append((T@M@Ti)[:3].astype(np.float32).ravel())
        J['bauten'][k]={n:b(np.array(v,np.float32)) for n,v in O.items()}
    f=f'/root/w/site/a/bau_{volk}.json'; json.dump(J,open(f,'w')); print(volk,os.path.getsize(f)//1000,'kB',{k:len(v) for k,v in BA.items()})
if __name__=='__main__':
    if 'texturen' in sys.argv: texturen('/root/w/site/a/'); texturen_orcs('/root/w/site/a/'); texturen_untote('/root/w/site/a/')
    import stufen; stufen.tuchmuster('/root/w/site/a/')
    schreiben('menschen',teile(),bauten()); schreiben('orcs',teile_orcs(),bauten_orcs()); schreiben('untote',teile_untote(),bauten_untote())
