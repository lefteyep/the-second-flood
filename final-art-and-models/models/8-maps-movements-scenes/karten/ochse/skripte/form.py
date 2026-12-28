# Der wandernde Berg als Abstandsfeld in Metern: y = 0 ist der Bohlenboden, -z = Norden = Laufrichtung. Rundkegel und Rundkästen mit weichen Übergängen
import numpy as np, math
from numba import njit, prange
P=[]; Z=[0]   # Zone 0 Rumpf, 1 Mähne, 2 Kopf, 3 Bein, 4 Ohr
FL=[]; S=[(0,-1,0)]
V=lambda *a: np.array(a,float)
def add(a,b,ra,rb,k=6,s=(1,1,1),art=0): FL.append([*S[0],Z[0]]); P.append([*a,*b,ra,rb,k,*s,art])
def kasten(m,h,r,k): FL.append([*S[0],Z[0]]); P.append([*m,*h,r,0,k,1,1,1,2])
def glatt(pts,rs,n=5):
    p=[V(*q) for q in pts]; o=[];r=[]
    for i in range(len(p)-1):
        A,B,C,D=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(n):
            t=j/n; o.append(.5*(2*B+(C-A)*t+(2*A-5*B+4*C-D)*t*t+(3*B-A-3*C+D)*t**3)); r.append(rs[i]+(rs[i+1]-rs[i])*t)
    o.append(p[-1]); r.append(rs[-1]); return o,r
def kette(pts,rs,k,s=(1,1,1),art=0):
    for i in range(len(pts)-1): add(pts[i],pts[i+1],rs[i],rs[i+1],k,s,art)
# ---------- Rumpf: liegt genau unter dem Boden, Flanken wölben sich hinaus ----------
kasten((0,-32,4),(62,6,64),24,1); kasten((0,-42,6),(72,6,76),25,14)
add((0,-34,84),(0,-46,104),40,26,14,(1.5,1,1)); add((0,-60,112),(0,-84,116),10,5,6)       # Kruppe, Schweif
def huf(x,z):  # gespaltener Huf: zwei Zehen mit Spalt, vorn flach auslaufend, hinten Afterklauen
    Z[0]=3; x0=x; y=-120
    for w in (-1,1):
        add((x+w*6.9,y+4,z+1),(x+w*7.1,y+0,z-9),10.8,9.4,.8,(.8,.95,1.1)); add((x+w*5.5,y+8,z+13),(x+w*6,y+4,z+16),2.8,1.6,1.5)
for q in (-1,1):
    add((q*62,-34,-56),(q*66,-62,-60),34,28,14); add((q*58,-40,66),(q*64,-66,70),34,26,14)   # Schultern, Keulen
    Z[0]=3; add((q*62,-62,-62),(q*64,-98,-74),24,15,10); add((q*64,-98,-74),(q*64,-112,-70),16.5,12.5,4); huf(q*64,-72)
    add((q*60,-62,72),(q*62,-96,82),24,14,10); add((q*62,-96,82),(q*62,-112,76),15.5,12,4); huf(q*62,74); Z[0]=0
# ---------- Widerrist und Hals: buckelt hinter der Nordkante auf ----------
Z[0]=1; S[0]=(0,-.7,-.7); add((0,-42,-70),(0,-26,-110),34,33,14,(1.3,1,1)); S[0]=(0,-.9,-.4); add((0,-42,-106),(0,-52,-126),38,30,12,(1.15,1,1)); add((0,-60,-96),(0,-92,-112),30,12,12,(1.2,1,1))
n_rumpf=len(P)
# ---------- Kopf im eigenen Achsenkreuz: a seitlich, b hoch, c zur Schnauze ----------
HP=V(0,-26,-132); d=V(0,-.60,-.80); d/=np.linalg.norm(d); s=V(1,0,0); u=np.cross(d,s); u=u if u[1]>0 else -u
BR,KU=1.16,.74   # Kopf breiter und kürzer: Maße unten in a und c sind vor dem Stauchen
ks=lambda c: c if c<14 else 14+(c-14)*KU
H=lambda a,b,c: HP+s*a*BR+u*b+d*ks(c)
R=lambda a,b,c: HP+s*a+u*b+d*c   # wahre Maße
Z[0]=2; S[0]=tuple(d)
add(H(0,1,-6),H(0,3,16),24,21,8,(1.18,1,1)); add(H(0,1,14),H(0,-2,42),18.5,11.5,7,(1.08,1,1))       # Schädel, breiter Nasenrücken
add(H(0,-11,2),H(0,-13,40),16,9.5,7,(1.12,1,1)); add(R(0,-3,38),R(0,-6,46),11.6,11.2,5,(1.32,1,1))     # Kiefer, Maul
add(R(0,-14.5,38),R(0,-15.5,43),8.6,8.0,1.6,(1.45,1,1))                                              # Unterlippe
for q in (-1,1):
    add(H(q*15,9.5,17),H(q*17.0,7,30),7,3.5,6); add(H(q*17,-3,18),H(q*13,-6,36),8,5,7)            # Brauenbogen, Jochbein
    add(H(q*20.8,2.0,23.5),H(q*20.8,2.0,23.5),3.5,3.5,2.2,(1,1,1),1); add(H(q*19.4,5.6,17),H(q*18.6,4.0,29),3.6,2.6,1.6)   # Augenhöhle, Oberlid
    add(H(q*18.6,-1.8,21),H(q*18.0,-1.6,27),2.0,1.6,1.4)                                          # Unterlid
    add(R(q*8.4,-2.6,57),R(q*13.6,-.2,51),3.3,1.5,1.6,(1,1,1),1); add(R(q*8.4,1.2,50.2),R(q*12.6,1.2,46.2),2.6,2.0,4)    # Nüster, Nasenflügel
    Z[0]=4; o,r=glatt([H(q*22,-1,4),H(q*30,-5,1),H(q*37,-10,0),H(q*42,-15,1)],[4,6,5,1]); kette(o,r,2); Z[0]=2
add(R(18,-13.6,46),R(0,-12.6,55),1.0,1.0,1.4,(1,1,1),1); add(R(-18,-13.6,46),R(0,-12.6,55),1.0,1.0,1.4,(1,1,1),1); add(R(0,-5,58),R(0,-11,56.5),.9,.6,1,(1,1,1),1)   # Maulspalte, Rinne
AUGE=[H(q*18.0,2.0,23.6) for q in (-1,1)]
Z[0]=1; S[0]=(0,-.98,.1)                                                                          # Bart und Wangenmähne
add(H(0,-20,8),H(0,-38,20)-V(0,12,0),20,8,8,(1.2,1,1))
for q in (-1,1): add(H(q*19,-8,-2),H(q*17,-30,4)-V(0,6,0),11,6,6)                               # Wangenmähne
add(H(0,18,2),H(0,15,20),10,5,6,(1.7,1,1)); add(R(0,-21,34),R(0,-26,34)-V(0,9,0),8,3,5,(1.2,1,1))   # Stirnschopf, Kinnbart
n_kopf=len(P)
# Hörner: Platte auf der Stirn, seitlich hinab, dann weit hinaus und hoch
HORN=[glatt([H(q*3,20.5,4),H(q*16,22,1),H(q*31,14,1),H(q*42,-3,7),H(q*55,-14,18),H(q*71,-10,27),H(q*80,8,30),H(q*79,27,25)],[9.5,11.5,10.8,9.4,8.2,6.4,4.0,.5],7) for q in (-1,1)]
A=np.array(P,float); FL=np.array(FL,float)
MI=np.array([[*(q[:3]+q[3:6])/2,np.linalg.norm(q[3:6]-q[:3])/2+max(q[6],q[7])*max(q[9:12])] if q[12]<1.5 else [*q[:3],np.linalg.norm(q[3:6])+q[6]] for q in A]); A=np.hstack([A,MI])
@njit(fastmath=True)
def feld(x,y,z,A,i0,i1):
    D=1e9
    for i in range(i0,i1):
        q=A[i]; k=q[8]; minus=q[12]>.5 and q[12]<1.5
        if math.sqrt((x-q[13])**2+(y-q[14])**2+(z-q[15])**2)-q[16]>(k-D if minus else D+k): continue
        if q[12]>1.5:
            a,b,c=abs(x-q[0])-q[3],abs(y-q[1])-q[4],abs(z-q[2])-q[5]
            e=math.sqrt(max(a,0.)**2+max(b,0.)**2+max(c,0.)**2)+min(max(a,max(b,c)),0.)-q[6]
        else:
            sx,sy,sz=q[9],q[10],q[11]; px,py,pz=(x-q[0])/sx,(y-q[1])/sy,(z-q[2])/sz; bx,by,bz=(q[3]-q[0])/sx,(q[4]-q[1])/sy,(q[5]-q[2])/sz
            bb=bx*bx+by*by+bz*bz; t=0. if bb<1e-9 else min(1.,max(0.,(px*bx+py*by+pz*bz)/bb)); e=(math.sqrt((px-bx*t)**2+(py-by*t)**2+(pz-bz*t)**2)-(q[6]+(q[7]-q[6])*t))*min(sx,min(sy,sz))
        if minus: e=-e; h=max(k-abs(D-e),0.)/k; D=max(D,e)+h*h*k*.25
        else: h=max(k-abs(D-e),0.)/k; D=min(D,e)-h*h*k*.25
    return D
