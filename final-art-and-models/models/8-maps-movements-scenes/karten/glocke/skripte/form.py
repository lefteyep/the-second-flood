# Der erste König als Abstandsfeld: liegt im Grab unter dem Deckel, Kopf nach Norden (-z), Blick nach oben zur Kamera. Meter der Karte, y=0 ist der Deckel.
import numpy as np, math
from numba import njit, prange
@njit(fastmath=True)
def feld(x,y,z,A,i0,i1):
    D=1e9
    for i in range(i0,i1):
        q=A[i]
        if math.sqrt((x-q[13])**2+(y-q[14])**2+(z-q[15])**2)-q[16]>(D+q[8] if q[12]<.5 else q[8]-D): continue
        sx,sy,sz=q[9],q[10],q[11]
        px,py,pz=(x-q[0])/sx,(y-q[1])/sy,(z-q[2])/sz; bx,by,bz=(q[3]-q[0])/sx,(q[4]-q[1])/sy,(q[5]-q[2])/sz
        bb=bx*bx+by*by+bz*bz; t=0. if bb<1e-9 else min(1.,max(0.,(px*bx+py*by+pz*bz)/bb))
        e=math.sqrt((px-bx*t)**2+(py-by*t)**2+(pz-bz*t)**2)-(q[6]+(q[7]-q[6])*t); e*=min(sx,min(sy,sz)); k=q[8]
        if q[12]<.5: h=max(k-abs(D-e),0.)/k; D=min(D,e)-h*h*k*.25
        else: e=-e; h=max(k-abs(D-e),0.)/k; D=max(D,e)+h*h*k*.25
    return D
P=[]; FL=[]; ZONE=0   # 0 Knochen, 1 Krone, 2 Zahn, 3 Schulterplatte
def V(*a): return np.array(a,float)
def add(a,b,ra,rb,k=1.5,s=(1,1,1),art=0): FL.append([*(np.array(b,float)-np.array(a,float)),ZONE]); P.append([*a,*b,ra,rb,k,*s,art])
def kette(p,r,k,s=(1,1,1),art=0):
    for i in range(len(p)-1): add(p[i],p[i+1],r[i],r[i+1],k,s,art)
def glatt(pts,rs,n=5):
    p=[V(*q) for q in pts]; o=[];r=[]
    for i in range(len(p)-1):
        A,B,C,D=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(n):
            t=j/n; o.append(.5*(2*B+(C-A)*t+(2*A-5*B+4*C-D)*t*t+(3*B-A-3*C+D)*t**3)); r.append(rs[i]+(rs[i+1]-rs[i])*t)
    o.append(p[-1]); r.append(rs[-1]); return o,r
# ---- Schädel: a rechts, b zum Scheitel, c aus dem Gesicht heraus
E=V(0,-14.2,-32); X=V(1,0,0); U=V(0,.342,-.94); N=V(0,.94,.342)
H=lambda a,b,c: E+X*a+U*b+N*c
add(H(-3.5,5.5,-10),H(3.5,5.5,-10),12.6,12.6,4); add(H(0,4.5,-3.2),H(0,9,-5),10.6,11.2,4)            # Schädeldach, Stirn
add(H(0,-3,-6),H(0,-11,-5),9.5,6.4,4,(1.08,1,1))                                          # Mittelgesicht, Oberkiefer
add(H(0,1,1.8),H(0,-3.4,4.3),1.9,1.2,2.2)                                            # Nasenbein
for q in (-1,1):
    add(H(q*1.4,1.5,4.2),H(q*8.2,5.0,4.4),2.0,2.5,1.4); add(H(q*8.2,5.0,4.4),H(q*13.2,4.2,-2.4),2.5,1.9,1.6)     # Brauenbogen, innen tief: finsterer Blick
    add(H(q*4.6,-7.6,1.6),H(q*10.8,-5.6,1.2),2.2,2.4,3.4); add(H(q*10.8,-5.6,1.2),H(q*13.9,-3,-9),2.4,1.4,1.8)   # Jochbein, Jochbogen
    add(H(q*13,3,-3),H(q*12,-4,0),1.6,1.8,1.4)                                          # äußerer Augenrand
    add(H(q*12.6,-6,-9),H(q*11.2,-17,-6),2.6,2.7,2); add(H(q*11.2,-17,-6),H(q*4,-23,1.2),2.9,3.0,2.5)       # Unterkiefer
    add(H(q*7,-12,-1),H(q*8.6,-7,-1),2.4,2.2,2)
add(H(-4,-23,1.2),H(4,-23,1.2),3.0,3.0,2.5); add(H(-4,-19.5,.6),H(4,-19.5,.6),2.2,2.2,2)
for q in (-1,1):
    add(H(q*4.9,-1.2,4.6),H(q*9.2,.2,4.0),2.3,3.0,1.0,(1,1,1),1); add(H(q*7.4,-.9,3),H(q*6.4,-.6,-4),3.6,2.6,1.0,(1.1,.9,1),1)     # Augenhöhle, nach außen steigend
    add(H(q*2.6,1.9,5.6),H(q*9.4,5.2,5.0),1.5,1.7,.8)                     # Brauenwulst wirft Schatten in die Höhle
    add(H(q*.5,-4.6,5.0),H(q*1.7,-8.4,3.2),.9,1.6,.5,(1,1,1),1); add(H(q*.8,-6.5,3),H(q*.8,-6.5,-2),1.6,1.2,.5,(1,1,1),1)        # Nasenöffnung
    add(H(q*12.2,.5,-4.5),H(q*12.6,-3,-6),1.6,1.8,1.6,(1,1,1),1)         # Schläfengrube
add(H(-9,-15.4,2),H(9,-15.4,2),1.0,1.0,.8,(1,1,1),1)                    # Mundspalte
ZONE=2
for i in range(-5,6):
    w=i/5.4*1.15; a,c=7.6*math.sin(w),-5.6+8.2*math.cos(w); g=1.0-.05*abs(i)
    add(H(a*.96,-11.8,c-.2),H(a,-14.6,c+.3),.86*g,.62*g,.18)
    if i not in (2,): add(H(a*.94,-18.6,c-.3),H(a*.96,-16.2,c),.8*g,.55*g,.18)
# Riss in der Stirn
ZONE=0
def haft0(ab):
    Q=np.array(P,float); mi=np.array([[*(q[:3]+q[3:6])/2,np.linalg.norm(q[3:6]-q[:3])/2+max(q[6],q[7])*max(q[9:12])] for q in Q]); Q=np.hstack([Q,mi]); c=14.
    while feld(*H(ab[0],ab[1],c),Q,0,len(Q))>0: c-=.05
    return H(ab[0],ab[1],c+.12)
r_=[haft0(q) for q in [(-2.4,8.6),(-1.2,6.9),(-2.6,5.4),(-1.0,3.9),(-1.9,2.6)]]
kette(r_,[.2,.42,.5,.42,.2],.15,art=1)
# ---- Krone: Reif über der Stirn, neun Zacken, nach innen geneigt
ZONE=1; n=30; ring=[H(15.4*math.sin(t),7.2+1.6*math.cos(t),-7.6+15.4*math.cos(t)) for t in np.linspace(0,2*math.pi,n+1)]
for b0,r0,ra in ((6.5,15.5,.95),(7.6,15.2,.62),(8.6,15.2,.62),(9.6,15.2,.62),(10.6,15.6,.9)): kette([H(r0*math.sin(t),b0+1.6*math.cos(t),-7.6+(r0-.1)*math.cos(t)) for t in np.linspace(0,2*math.pi,n+1)],[ra]*(n+1),.25)
for i in range(9):   # Zacken mit Bauch und Spitze, seitlich weit ausgestellt, vorn kürzer (dort steht die Nordbrücke)
    t=2*math.pi*i/9; s,c=math.sin(t),math.cos(t); L=(12.5 if i%2==0 else 8.5)*(1-.42*max(0,c)**2); h0=9.4+1.6*c; aus=.42+.25*abs(s)
    q=lambda h,w=0: H((15+aus*h)*s,h0+h,-7.6+(14.8+aus*h*.7)*c)
    add(q(-.5),q(L*.36),1.75,.72,.45); add(q(L*.36),q(L*.52),.72,1.15,.3); add(q(L*.52),q(L),1.1,.1,.25)
    add(q(L*.40),q(L*.44),1.0,1.0,.12); g=H(16.3*s,8.4+1.6*c,-7.6+16.2*c); add(g,g,1.15,1.15,.12)          # Knauf und Beschlag
    t+=math.pi/9; s,c=math.sin(t),math.cos(t); h0=9.4+1.6*c; aus=.42+.25*abs(s); add(q(-.5),q(3.2),1.5,.5,.6); add(q(3.2),q(4.8),.5,.1,.15)
# ---- Halswirbel, Schlüsselbeine, Schultern, Brustkorb (gleichlaufend, nicht strahlenförmig)
ZONE=0; RIPPEN=[]; R4=np.random.default_rng(21)
for q in (-1,1):
    o,r=glatt([(q*3,-12,-11),(q*13,-9.5,-15),(q*24,-10.5,-21),(q*34,-15,-25)],[2.0,1.7,1.9,2.6]); kette(o,r,.15)
    o,r=glatt([(q*37,-19,-24),(q*41,-23,-10),(q*41.5,-25,10),(q*39,-26,24)],[4.4,2.7,2.7,3.6]); kette(o,r,.2)      # Oberarm an der Wand
    # Zehn schmale Rippen je Seite in ungleichen Abständen. Sie tauchen weit vor dem Deckelrand in die Tiefe, manche sind gebrochen: so liest es sich nie als Finger
    # z0, Kammhöhe, Dicke, Bruch (Anteil des Bogens, 0 = heil), Lücke. Jede Rippe schwingt in einem weichen Bogen nach außen und nach Süden, ohne Knick
    for i,(z0,yy,d,br,lu) in enumerate([(-19.5,-8.4,.95,0,0),(-15.6,-7.6,1.10,0,0),(-12.6,-8.3,.80,(.52 if q>0 else 0),.13),(-8.4,-7.0,1.18,0,0),(-5.2,-7.9,.80,(0 if q>0 else .44),.17),(-1.0,-6.8,1.15,0,0),(1.9,-7.8,.78,(.60 if q>0 else 0),.12),(6.4,-6.9,1.12,0,0),(9.0,-8.0,.82,(.40 if q>0 else .55),.2),(14.0,-7.0,1.15,0,0),(19.5,-9.0,.95,(0 if q>0 else .5),.16)]):
        j=R4.normal(0,.4,3); b=min(39.5,math.sqrt(41.5**2-(z0+10)**2)); o,r=glatt([(q*b*.22,-17.5,z0-5),(q*b*.42,-12.6,z0-3.6+j[0]),(q*b*.62,yy-1.9,z0-1.4+j[0]),(q*b*.80,yy,z0+1.9+j[1]),(q*b*.94,yy-2.3,z0+6+j[1]),(q*b,yy-7.5,z0+9.6+j[2]),(q*b*.97,yy-13.5,z0+12),(q*b*.84,yy-19,z0+12.5)],[d*.3,d*.8,d*.95,d*1.05,d*1.1,d*1.05,d*.85,d*.5],6)
        if i==9: KETTE=o
        n_=len(o); teile=[(0,n_)] if not br else [(0,int(n_*br)+1),(int(n_*(br+lu)),n_)]
        for t,(u0,u1) in enumerate(teile):
            oo,rr=o[u0:u1],list(r[u0:u1])
            if br:   # Bruch: das Ende läuft schräg in einen Splitter aus
                e=-1 if t==0 else 0; nn=-2 if t==0 else 1; ri=(oo[e]-oo[nn]); ri/=np.linalg.norm(ri); p0=oo[e]
                add(p0,p0+ri*2.4+V(0,-.5,.5),rr[e]*.8,.08,.12,(1,1,1.2)); add(p0+V(0,-.3,-.5),p0+ri*1.2+V(0,-.7,-.8),rr[e]*.6,.08,.12)
            kette(oo,rr,.12,(1,1.1,1.25)); RIPPEN.append(oo)
add((0,-15.5,-10),(0,-15,7),4,2.6,2,(1.5,.7,1)); add((0,-15,7),(0,-17,15),2.6,.3,2,(1.3,.7,1))
for i in range(9): z=16+i*3.6; add((0,-27,z),(0,-25.6,z),2.4,1.7,.8); add((-4.2,-26,z+.3),(4.2,-26,z+.3),.8,.8,.8)
ZONE=3; R3=np.random.default_rng(8)   # Königsmantel über den Schultern: Falten laufen vom Hals zur Grabwand, unten ausgefranst
for q in (-1,1):
    n=13
    for i in range(n):   # Falten entspringen eng am Hals und fächern zur Wand hin auf, darunter eine glatte Bahn
        f=i/(n-1); w=R3.normal(0,1,4); g=R3.choice([.55,.85,1.25],p=[.3,.4,.3]); l=R3.uniform(.7,1.15); bk=1.5*math.sin(f*math.pi)
        o,r=glatt([(q*(23+2*f),-11.4+bk*.4,-31+f*7.5),(q*(29.5+w[0]*.25),-9.6+bk,-32+f*13+w[0]*.35),(q*(35.5+w[1]*.3),-10.9+bk,-33+f*19+w[1]*.6),(q*40.2,-15.5+bk*.6,-33.5+f*23.5+w[2]*.8),(q*(41.4),-17-9*l,-33+f*25+w[3])],[g*.7,g,g*1.05,g*.95,g*.35],5); kette(o,r,.32)
    for i in range(8):
        f=i/7; o,r=glatt([(q*24,-13,-30.5+f*6.5),(q*30,-11.6+f*(1-f)*4,-31.5+f*12),(q*36,-13+f*(1-f)*4,-32.5+f*18),(q*40.5,-18,-33+f*23)],[1.3,1.7,1.9,1.5],3); kette(o,r,1.2)
def packe():
    global A,FL_
    A=np.array(P,float); FL_=np.array(FL,float)
    MI=np.array([[*(q[:3]+q[3:6])/2,np.linalg.norm(q[3:6]-q[:3])/2+max(q[6],q[7])*max(q[9:12])] for q in A]); A=np.hstack([A,MI])
packe()
# ---- Wachs: läuft von Krone und Rippen, folgt der Oberfläche (Zone 4). KERZEN = Standplätze für die Kerzen im Spiel
def grad(p,A):
    f=lambda q: feld(q[0],q[1],q[2],A,0,len(A)); e=.15; g=np.array([f(p+V(e,0,0))-f(p-V(e,0,0)),f(p+V(0,e,0))-f(p-V(0,e,0)),f(p+V(0,0,e))-f(p-V(0,0,e))]); return f(p),g/(np.linalg.norm(g)+1e-9)
def haften(p,A,h):
    for _ in range(6): d,g=grad(p,A); p=p-g*(d-h)
    return p
ZONE=4; R_=np.random.default_rng(5); FEST=A.copy(); KERZEN=[]
def faden(p,richt,l,r,frei=0,k=.7):
    p=haften(p,FEST,.1*r); n=max(2,int(l/.8)); alt=p; rr=r
    for i in range(n):
        d,g=grad(alt,FEST); t=richt-g*(richt@g); t/=np.linalg.norm(t)+1e-9; neu=alt+(t+V(*R_.normal(0,.10,3)))*.8; neu=haften(neu,FEST,.1*r) if i>=frei else neu
        r2=r*(1-.5*(i+1)/n); add(alt,neu,rr,r2,k); alt,rr=neu,r2
    add(alt,alt,r*.85,r*.85,min(k,.5))
fall=-U*.86-N*.5
for q in (-1,1):   # Wachsbahnen links und rechts über Stirn und Schläfen, die Mitte der Stirn bleibt frei
    for t,l in zip((.44,.57,.86,.98,1.05,1.22,1.36,1.46),((2.2,5.5,1.6,8.5,3.0,5,2,6.5) if q>0 else (4.6,1.5,7.0,2.4,4.2,1.8,7.5,3))):   # einzelne schmale Tropfbahnen, nie in Reihe gleich lang (sonst liest es sich wie Finger)
        t=q*(t+R_.normal(0,.03)); faden(H(16.3*math.sin(t),6.0+1.6*math.cos(t),-7.6+16.0*math.cos(t)),fall,l,R_.uniform(.36,.52),k=.22)
    for t in (.55,.9,1.2):
        t*=q; p=H(15.6*math.sin(t),10.6+1.6*math.cos(t),-7.6+15.8*math.cos(t)); p=haften(p,FEST,.2); add(p,p,1.0,1.0,.7); KERZEN.append([*(p+V(0,1.2,0)),1.6])
for o in RIPPEN:
    L=[p for p in o if abs(p[0])>25.5 and p[1]>-12]; x=R_.uniform(0,3)
    if len(L)<2 or R_.random()<.35: continue
    for a,b in zip(L[:-1],L[1:]):
        l=np.linalg.norm(b-a)
        while x<l:
            p=a+(b-a)*x/l; x+=R_.choice([1.3,1.9,3.2,6.5],p=[.3,.25,.2,.25])
            while feld(p[0],p[1],p[2],FEST,0,len(FEST))<0: p=p+V(0,.12,0)
            p=p+V(0,0,R_.normal(0,.35)); add(p-V(0,.25,0),p-V(0,.25,0),.55,.55,.6,(1.1,.6,1.1)); KERZEN.append([*(p+V(0,.35,0)),R_.uniform(.7,1.7)])
            if R_.random()<.55: faden(p,V(0,-.5,1),R_.uniform(1.0,3.4),R_.uniform(.30,.44),k=.3)
        x-=l
packe(); FL=FL_
if __name__=='__main__': print([tuple(np.round(x,1)) for x in KETTE[14:28:3]])
