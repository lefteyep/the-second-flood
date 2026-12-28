# Der Riesenwolf als Abstandsfeld: Oberschädel hinter der Nordkante, Schnauze über dem Feld, Hinterkopf in der Düne. Meter der Karte, y=0 ist der Boden.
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
P=[]; FL=[]; ZONE=0   # 0 Knochen, 2 Zahn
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

# ---- Schädel: a rechts, f nach vorn (Süden, 0 = Nasenspitze, -96 = Hinterhaupt), u hoch über der Zahnreihe. Die Schnauze ist angehoben
W0=math.radians(9); Z0,Y0=-63.,14.5
def H(a,f,u): return V(a,Y0+f*math.sin(W0)+u*math.cos(W0),Z0+f*math.cos(W0)-u*math.sin(W0))
def h(a,b,ra,rb,k=1.5,s=(1,1,1),art=0): add(H(*a),H(*b),ra,rb,k,s,art)
h((0,-6,5.4),(0,-40,8.6),5.0,8.2,3,(1.28,1,1))                                    # Schnauze
h((0,-3.5,8.3),(0,-40,15.2),2.2,4.4,3,(1.3,1,1))                                 # Nasenrücken
h((-3.6,-2.4,2.6),(3.6,-2.4,2.6),2.6,2.6,2)                                       # Zwischenkiefer
h((0,-44,13.5),(0,-56,16),8.6,9.4,4,(1.15,1,1)); h((0,-58,15.5),(0,-66,14.5),7.6,7.2,4)     # Stirn, Einschnürung dahinter
h((0,-73,12.5),(0,-88,11.5),11.2,10.4,4,(1.12,1,1)); h((0,-40,7),(0,-80,5),7,6.5,4)          # Hirnschädel, Unterseite
kette([H(0,-55,24.4),H(0,-66,23.4),H(0,-78,24.2),H(0,-90,24.0),H(0,-97,20.5)],[1.0,1.3,1.5,1.8,1.6],4.5,(.8,1.25,1))   # Scheitelkamm
for q in (-1,1):
    o,r=glatt([H(0,-96,21),H(q*7,-94,17),H(q*12,-90,10),H(q*13,-87,3)],[1.6,1.9,2.2,2.6]); kette(o,r,4.5)       # Hinterhauptskamm
    h((q*4.6,-9.5,4.4),(q*6.0,-20,8.6),3.3,2.4,2.4)                                  # Wurzel des Eckzahns
    h((q*7.4,-26,3.8),(q*10.6,-46,4.6),3.0,4.0,3)                                   # Oberkiefer
    h((q*7.2,-37,14.6),(q*13.6,-53,18.2),2.6,1.7,3.6); h((q*13.6,-53,18.2),(q*15.4,-56.5,15.8),1.4,.3,1.6)     # Stirnfortsatz über dem Auge
    h((q*8.8,-35,12.0),(q*13.4,-39.5,7.6),2.2,2.8,3.6)                                  # vorderer Augenrand
    o,r=glatt([H(q*10.8,-41,6.6),H(q*16.8,-49,6.4),H(q*22.4,-60,8.2),H(q*23.8,-70,10.0),H(q*20.5,-79,9.0),H(q*12,-84,7.6)],[3.0,2.7,2.5,2.4,2.6,2.6]); kette(o,r,1.6,(1,1.45,1))   # Jochbogen
    h((q*17.8,-52.4,8.4),(q*17.2,-54,12.0),1.6,.4,1.0)                                 # Dorn am Jochbogen
    h((q*11.6,-46.5,13.6),(q*6.5,-48,11.6),6.2,4.6,.8,(1,1,1),1); h((q*12.4,-45.5,14.6),(q*18,-43.5,18.6),5.6,5.6,.8,(1,1,1),1)   # Augenhöhle
    h((q*13.5,-64,13.5),(q*14.5,-74,14),4.6,3.8,1.6,(1,1,1),1)                          # Schläfengrube
    h((q*2.1,-.8,8.0),(q*2.3,-11,8.4),2.3,2.0,.7,(1,1.15,1),1); h((q*8.6,-31.5,7.6),(q*7,-34,8),1.0,.8,.6,(1,1,1),1)   # Nasenöffnung, Nervenloch
h((0,-1.8,11.5),(0,-15,13.0),1.0,1.9,2.8,(2.0,.6,1))                                   # Nasenbein ragt über die Öffnung
h((0,-8,-3.4),(0,-46,-4.0),4.2,7.6,1.5,(1,1,1),1)                                   # Gaumen
ZONE=2
def zahn(a,f,u,l,r,ruck=0.,k=.35,aus=0.):
    o,rr=glatt([H(a,f,u+l*.25),H(a+aus*l*.3,f+ruck*.1,u-l*.2),H(a+aus*l*.5,f-ruck*.35,u-l*.6),H(a+aus*l*.5,f-ruck,u-l)],[r*.9,r,r*.62,r*.08],9); kette(o,rr,k)
for q in (-1,1):
    for i,(a,f,l,r) in enumerate([(1.4,-1.5,2.9,.60),(3.5,-2.0,3.6 if q>0 else 1.6,.72),(5.7,-3.9,5.4,.98)]):
        if (q,i)!=(-1,0): zahn(q*a,f,.2,l,r,1.5,.4)
    zahn(q*7.0,-9.6,1.4,13.2,2.35,3.4,.5,q*.12)
    for a,f,l,r in [(7.3,-17.5,2.4,1.1),(7.9,-22,3.8,1.6),(8.6,-27.5,4.4,1.8)]: zahn(q*a,f,1.,l,r,.5)
    zahn(q*10.0,-34,1.2,6.4,2.5,.6); zahn(q*10.8,-38.6,1.2,4.6,2.2,0); zahn(q*10.2,-44,1.0,3.6,2.6,0)
ZONE=0
SCHAEDEL=(P,FL)
def packe(P,FL):
    A=np.array(P,float); mi=np.array([[*(q[:3]+q[3:6])/2,np.linalg.norm(q[3:6]-q[:3])/2+max(q[6],q[7])*max(q[9:12])] for q in A]); return np.hstack([A,mi]),np.array(FL,float)
# ---- Zähne im Feld: Fuß bei y=0, Meter. Backenzahn quer zum Kiefer schmal (x), längs breit (z); Kragen aus Knochen am Fuß
def form(bau):
    global P,FL,ZONE
    P,FL,ZONE=[],[],2; bau(); return packe(P,FL)
def kragen(r,h,n=7,sx=1.):
    global ZONE
    ZONE=0; R=np.random.default_rng(int(r*100))
    for i in range(n):
        t=2*math.pi*(i+R.uniform(-.2,.2))/n; add((r*sx*math.cos(t),-.7,r*math.sin(t)),(r*sx*.78*math.cos(t),h*R.uniform(.3,.8),r*.78*math.sin(t)),.62,.30,.9)
    add((0,-1.4,0),(0,-.7,0),r*.95,r*.8,.6,(sx,1,1)); ZONE=2
def backenzahn():
    kragen(1.95,.8,9,.85); o,r=glatt([(.05,-.8,0),(.05,.9,-.1),(0,2.6,-.35),(-.1,4.5,-.75)],[1.95,1.72,.95,.04],6); kette(o,r,.12,(.68,1,1))
    o,r=glatt([(0,-.6,.9),(0,1.2,1.1),(-.05,2.9,1.5)],[1.2,.95,.04],6); kette(o,r,.12,(.66,1,1)); o,r=glatt([(0,-.6,-1.1),(0,.8,-1.5),(0,1.9,-2.0)],[.9,.7,.04],6); kette(o,r,.12,(.7,1,1))
def mahlzahn():
    kragen(1.9,.7,9,.85); o,r=glatt([(0,-.8,0),(0,.8,0),(.05,2.1,-.2),(.05,3.4,-.45)],[1.85,1.6,.85,.04],6); kette(o,r,.12,(.72,1,1))
    o,r=glatt([(0,-.6,.9),(0,.9,1.2),(0,1.9,1.5)],[1.0,.75,.04],6); kette(o,r,.12,(.7,1,1))
def eckzahn():
    kragen(2.15,1.0,9); o,r=glatt([(0,-1,0),(0,1.4,.12),(0,3.6,.1),(0,5.6,-.45),(0,7.1,-1.5)],[1.8,1.75,1.36,.84,.02],8); kette(o,r,.12)
def fang():   # lang und schmal: Fuß im Sand nach außen geneigt, Schaft bauchig nach außen, Spitze scharf nach innen (-z) gehakt; Längsgrate und Bruchkerben
    o,r=glatt([(0,-7.5,-.9),(0,-2,-.1),(0,1.2,.38),(0,3.6,.52),(0,5.6,.18),(0,7.2,-.75),(0,8.3,-2.35)],[1.05,1.05,.98,.80,.56,.31,.015],9); kette(o,r,.08,(.86,1,1))
    kette([V(0,-1,-.75),V(0,2.4,-.42),V(0,5.2,-.52),V(0,7.2,-1.12)],[.34,.30,.18,.06],.16)                           # Schneide an der Innenseite
    R=np.random.default_rng(5)
    for w,y0,y1 in ((.9,-.5,4.6),(2.3,-.8,3.4),(3.9,-.6,5.2),(5.3,-.9,2.8)):                                     # Rillen
        kette([V(1.06*math.sin(w)*(1-.085*y),y,.1+.42*math.sin(min(1,(y+2)/5)*1.6)+1.06*math.cos(w)*(1-.085*y)) for y in np.linspace(y0,y1,5)],[.02,.13,.15,.12,.02],.14,(1,1,1),1)

FORMEN=dict(schaedel=packe(*SCHAEDEL),backenzahn=form(backenzahn),mahlzahn=form(mahlzahn),eckzahn=form(eckzahn),fang=form(fang)); A,FL=FORMEN['schaedel']
if 0: A=np.array(P,float); FL=np.array(FL,float)
