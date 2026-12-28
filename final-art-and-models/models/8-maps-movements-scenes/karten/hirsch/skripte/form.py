# Körper des liegenden Hirschs als Abstandsfeld: Rundkegel mit weichen Übergängen. x = Rumpf (Brust +), y = hoch, z = zur Kamera
import numpy as np, math
from numba import njit, prange
P=[]; FL=[]; Z=[-1,0]  # Z: Strichrichtung (1 = a nach b), Zone 0 Rumpf 1 Hals 2 Kopf 3 Lauf 4 Ohr 5 Geweih
# a(3) b(3) ra rb k skala(3) art(0 plus,1 minus)
def V(*a): return np.array(a,float)
def add(a,b,ra,rb,k=6,s=(1,1,1),art=0): FL.append([*(np.array(b,float)-np.array(a,float))*Z[0],Z[1]]); P.append([*a,*b,ra,rb,k,*s,art])
def kette(pts,rs,k,s=(1,1,1),art=0):
    for i in range(len(pts)-1): add(pts[i],pts[i+1],rs[i],rs[i+1],k,s,art)
def glatt(pts,rs,n=5):
    p=[V(*q) for q in pts]; o=[];r=[]
    for i in range(len(p)-1):
        A,B,C,D=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(n):
            t=j/n; o.append(.5*(2*B+(C-A)*t+(2*A-5*B+4*C-D)*t*t+(3*B-A-3*C+D)*t**3)); r.append(rs[i]+(rs[i+1]-rs[i])*t)
    o.append(p[-1]); r.append(rs[-1]); return o,r
# Rumpf z etwas schmaler
add((-47,20,0),(-20,21,0),19,18,10,(1,1,1.12)); add((-20,21,0),(16,23,0),18,20.5,12,(1,1,1.12)); add((14,24,0),(30,24,1),20,16,10,(1,1,1.1))
add((-52,30,0),(-34,31,0),9,8,9); add((8,37,0),(22,39,0),6,8,9); add((-60,22,0),(-66,17,0),7,4,6)
Z=[1,0]; add((-66,29,0),(-74,20,3),3.6,2.2,3)   # Wedel
Z=[-1,1]
# Hals mit Mähne
h,r=glatt([(25,28,0),(35,42,3),(42,57,6),(46,71,9),(45,83,11)],[18,14.6,10.8,8.6,7.6]); kette(h,r,7)
add((36,25,2),(43,45,8),11,8,8)        # Brustmähne vorn
Z=[-1,2]
# Kopf im eigenen Achsenkreuz
HP=V(45,86,14); d=V(.34,-.40,.85); d/=np.linalg.norm(d); s=np.cross(d,V(0,1,0)); s/=np.linalg.norm(s); u=np.cross(s,d)
H=lambda a,b,c: HP+s*a+u*b+d*c
add(H(0,1,-1),H(0,1.6,9),7.4,6.2,5); add(H(0,-3.4,1),H(0,-4.2,11),6.2,4.6,4)     # Schädel, Kiefer
add(H(0,.6,8),H(0,-1.8,25.5),5.7,3.3,4); add(H(0,-4.6,10),H(0,-4.4,24.5),4.1,2.6,3)   # Nasenrücken, Unterkiefer
add(H(0,-1.9,26.6),H(0,-3.1,28.6),3.6,3.0,2)
for q in (-1,1):
    add(H(q*4.2,3.9,6.2),H(q*5.0,3.0,10),2.2,1.6,1.6)           # Brauenbogen
    add(H(q*4.6,-1.0,8),H(q*3.4,-2.2,15),2.5,1.6,2.5)           # Jochbein
    add(H(q*6.8,1.6,9.2),H(q*6.8,1.6,9.2),2.0,2.0,1.0,(1,1,1),1)  # Augenhöhle
    add(H(q*6.1,3.3,7.2),H(q*5.6,2.7,11.2),1.0,.75,.7)             # Oberlid
    add(H(q*2.1,-1.9,30.6),H(q*2.9,-1.3,29.2),.9,.6,.5,(1,1,1),1)  # Nüstern
    Z=[1,4]
    # Ohr: flaches Blatt, seitlich und etwas nach hinten oben, vorn hohl
    o,r=glatt([H(q*5.5,4.5,-2),H(q*11,6.6,-4),H(q*17.5,8.2,-5),H(q*23,8.6,-6)],[2.4,3.9,3.2,.6],5); kette(o,r,1.6)
    o,r=glatt([H(q*8.5,6.6,1.2),H(q*13,8.0,.2),H(q*18.5,9.2,-2.0)],[1.6,2.9,1.2],5); kette(o,r,1.0,art=1); Z=[-1,2]
add(H(5,-4.7,28.0),H(-5,-4.7,28.0),.35,.35,.5,(1,1,1),1)
Z=[1,3]
# Vorderläufe: nah untergeschlagen, fern nach vorn gelegt
add((27,24,13),(21,11,17),9,7,6); add((21,10,17),(49,7.5,16),6.2,4.4,3.5); add((49,7.5,16),(50,6.2,16.4),4.6,4.4,2); add((49,5.5,17.5),(27,3.4,21),3.1,2.7,1.6); add((27,3.4,21),(22,3,21),2.9,3.1,1)
add((30,22,-10),(33,10,-12),8,6,6); add((33,9,-11),(60,8,-6),5.6,4.0,3.5); add((60,8,-6),(62,7,-5),4.3,4.0,2); add((62,6,-5),(80,2.8,1),3.2,2.6,1.6); add((80,2.8,1),(86,2.3,3),2.9,3.0,1)
# Hinterlauf nah: Keule, Knie, Sprunggelenk
add((-46,22,10),(-34,16,16),15,12,6); add((-34,15,17),(-19,10,21),11,7.5,5); add((-19,9,21),(-49,6,25),6.6,3.8,3); add((-49,5.6,25),(-51,5,25),4,3.7,2); add((-49,4.2,26),(-20,3,29),3,2.6,1.6); add((-20,3,29),(-14,2.6,29.5),2.9,3.1,1)
n_koerper=len(P)
# Geweih: aufrechte Achsen, seitlich, hoch, vor
f=V(d[0],0,d[2]); f/=np.linalg.norm(f); up=V(0,1,0); fv=f*.98+up*(-.12)
G=lambda a,b,c: HP+s*a+up*(b)+fv*c
GEW=[]; Z=[1,5]
def ast(pts,rs):
    for q in (-1,1):
        o,r=glatt([G(q*a*(1.03 if q>0 else .98),b*(1. if q>0 else 1.03),c) for a,b,c in pts],rs,5); GEW.append((q,o,r)); kette(o,r,.25)
ast([(3.6,6.5,2),(9,15,-5),(21,23,-11),(36,33,-12),(46,49,-8),(47,67,-3),(41,84,1)],[3.5,3.2,3.0,2.8,2.4,1.8,.45])
ast([(5.5,10,-1),(9,14,8),(12,23,15),(12,33,17)],[2.0,1.7,1.2,.4])
ast([(16,20,-9),(22,28,0),(25,41,6),(23,52,8)],[1.9,1.6,1.2,.4])
ast([(32,30,-12),(35,42,-14),(33,57,-14),(27,70,-12)],[1.9,1.7,1.3,.4])
ast([(43,42,-10),(56,49,-8),(66,62,-4),(70,78,-2)],[1.9,1.7,1.2,.4])
ast([(47,60,-5),(57,72,-8),(61,88,-8)],[1.5,1.2,.4])
A=np.array(P,float)
FL=np.array(FL,float)
MI=np.array([[*(q[:3]+q[3:6])/2,np.linalg.norm(q[3:6]-q[:3])/2+max(q[6],q[7])*max(q[9:12])] for q in A])
A=np.hstack([A,MI])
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
