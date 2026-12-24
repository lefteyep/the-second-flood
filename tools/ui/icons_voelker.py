# Symbole für Tideshell, Bronzehorn und Dunefang. Aufruf: python3 icons_voelker.py [Anfang des Namens ...]
# Ohne Räder, Strahlenkränze, Hände, Motten, Glocken, Fächermuscheln und ohne Wolfskopf als Abzeichen.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/ui/icons'); I.clear()
SEA=('#2a8f88','#05171b'); DEEP=('#1d5f78','#04121c'); WINE=('#8a3030','#170607'); AMB=('#a8701f','#1b0e05'); SAND=('#b58232','#1c1005'); RUST=('#8f4320','#170804')
RT=(.35,1,.85); RA=(1,.7,.25)
shell=lambda:mat('#d9d2c0',.05,.45,bump=.9,scale=9,col2='#8f8670'); weed=lambda:mat('#4f6a34',0,.7); rope=lambda:mat('#c9a566',0,.7,bump=.8,scale=14); fur=lambda:mat('#d8c9ab',0,.9,bump=1,scale=16,col2='#8b7655')
rust=lambda:mat('#8a5236',.55,.65,bump=1,scale=8,col2='#4a3a34'); wine=lambda:cloth('#8a1f28'); teal=lambda:cloth('#14746c'); tusk=lambda:mat('#e6d9b4',0,.4,bump=.3,col2='#a98d58')
def wave(at=(50,50),s=1,z=0,m=None,k=1.2):
    P('M4 82C16 80 20 66 24 52C30 28 50 12 72 18C88 23 94 38 88 50C84 58 74 58 72 51C70 45 75 41 79 43C76 34 62 34 55 44C46 58 58 74 96 82Z',m or mat('#1f9a96',.1,.12,bump=.25,scale=4,col2='#0d5a6c'),z,.07,.08,0,at,s,res=5)
    if s>.3: 
        T([(at[0]+(x-50)*s,at[1]+(y-50)*s) for x,y in path('M22 60C28 32 48 14 72 18C88 23 94 38 88 50C84 58 74 58 72 51',30)],glow('#d8fff4',k),(.4*s,2.6*s,3.2*s,2.4*s),z+.13)
        for x,y,r in ((66,10,2.2),(82,12,1.8),(95,30,1.8),(56,8,1.5)): Sph((at[0]+(x-50)*s,at[1]+(y-50)*s),r*s,glow('#e8fff8',1.6),z+.1)
def harpoon(a,b,z=0,r=2.2):
    a=np.array(a,float);b=np.array(b,float);t=(b-a)/np.linalg.norm(b-a);n=np.array([-t[1],t[0]]); T([tuple(a),tuple(b-t*14)],wood(),(r,r),z,n=6)
    for d in (.12,.3,.75): c=a+(b-t*14-a)*d; T([tuple(c-t*2),tuple(c+t*2)],gold(),(r*1.35,r*1.35),z,n=3)
    B([tuple(b-t*18),tuple(b-t*9),tuple(b)],steel(),(r*1.2,r*2.4,0),.09,z+.02,n=10)
    for q in (-1,1): B([tuple(b-t*7),tuple(b-t*13+n*q*5),tuple(b-t*20+n*q*8.5)],steel(),(r*.9,r*.9,0),.06,z+.02,n=10)
def anchor(at=(50,50),s=1,z=0,rot=0,m=None):
    m=m or iron(); k=dict(at=at,s=s,rot=rot)
    T('M50 22L50 86',m,(4,5),z,n=8,**k); T('M30 32L70 32',m,(3.4,3.4),z,n=5,**k); T('M14 62C20 84 36 90 50 90C64 90 80 84 86 62',m,(3,5.4,3),z,**k)
    for q in (False,True): P('M86 50L98 68L86 66L76 72Z',m,z,.05,.04,mir=q,**k)
    T(ring_pts(50,15,8,0,360),m,(2.8,2.8),z,**k)
def ball(at,r,z=0,m=None,n=11,seed=2):
    m=m or rust(); q=random.Random(seed); Sph(at,r,m,z)
    for i in range(n):
        a=i/n*6.283+q.uniform(-.2,.2); B([(at[0]+r*.8*math.cos(a),at[1]+r*.8*math.sin(a)),(at[0]+r*1.55*math.cos(a),at[1]+r*1.55*math.sin(a))],m,(r*.24,r*.16,0),.05,z,n=5)
    for i in range(5):
        a=i/5*6.283+.4; Ico((at[0]+r*.45*math.cos(a),at[1]+r*.45*math.sin(a)),r*.2,iron(),z+r/50*.9)
def chain(d,z=0,n=9,r=3.2,m=None):
    p=path(d,n)
    for i in range(n):
        q=p[min(i+1,n-1)]-p[max(i-1,0)]; Tor(tuple(p[i]),r,r*.34,m or iron(),z+(.03 if i%2 else 0),rot=math.degrees(math.atan2(q[1],q[0])),tilt=(65 if i%2 else 15,0))
def baxe(at=(50,50),rot=0,s=1,z=0):
    k=dict(at=at,rot=rot,s=s); T('M42 98L42 4',wood(),(2.8,2.6),z,n=6,**k); P('M38 16L58 14C66 12 76 6 86 2C94 20 94 40 84 58C74 50 66 46 58 44L38 42Z',bronze(),z+.02,.05,.04,**k); P('M86 2C94 20 94 40 84 58C87 40 88 22 86 2Z',gold(),z+.09,.02,.015,**k)
    T('M54 22L66 20L66 32L58 32L58 27',gold(),(1.1,1.1),z+.11,n=14,**k)
    for y in (12,46,70,92): T(f'M37.5 {y}L46.5 {y}',gold(),(3.4,3.4),z,n=4,**k)
def ox(at=(50,50),s=1,z=0,eye=None):
    k=dict(at=at,s=s); q=random.Random(4)
    for i in range(15): x=20+i*4.3; B(f'M{50+(x-50)*.7} {24+abs(x-50)*.25}Q{x} {44} {50+(x-50)*1.0} {70-abs(x-50)*.6+q.uniform(-4,8)}',fur(),(4,5,0),.05,z-.12,**k)
    P('M34 24C40 18 60 18 66 24C70 40 66 56 62 72C60 86 40 86 38 72C34 56 30 40 34 24Z',mat('#4a372b',0,.85,bump=.9,scale=12,col2='#2a1f19'),z,.1,.09,res=4,**k); P('M40 70C44 66 56 66 60 70C62 82 56 88 50 88C44 88 38 82 40 70Z',mat('#8a7566',0,.6,bump=.5),z+.13,.04,.05,**k)
    P('M34 14C42 10 58 10 66 14L64 34C58 40 42 40 36 34Z',bronze(),z+.15,.03,.04,**k)
    for m in (False,True):
        T('M58 18C78 16 92 28 92 46C92 58 84 62 80 52',tusk(),(7.4,6.6,4.6,0),z+.12,mir=m,**k); Sph((at[0]+(-11 if m else 11)*s,at[1]-4*s),2.6*s,eye or glow('#ffb040',2.4),z+.2); Sph((at[0]+(-5 if m else 5)*s,at[1]+27*s),1.8*s,mat('#140c08',0,.9),z+.26)
def rect(at,s,z=0,rot=0,wv=True):
    k=dict(at=at,s=s,rot=rot); P('M26 8L74 8L78 14L78 86L72 94L28 94L22 86L22 14Z',dsteel(),z,.05,.05,**k); P('M30 15L70 15L70 86L30 86Z',shell(),z+.07,.03,.03,**k); P('M30 40L70 40L70 64L30 64Z',teal(),z+.12,.02,.01,**k); P('M50 44L57 52L50 61L43 52Z',steel(),z+.16,.05,.03,**k)
    for x in (26,74):
        for y in (14,38,66,88): Sph((at[0]+(x-50)*s,at[1]+(y-50)*s),2.2*s,steel(),z+.1)
def drops(L,c='#b80c10',z=.1):
    for x,y,s in L: P('M50 10C58 30 70 42 70 60C70 76 60 84 50 84C40 84 30 76 30 60C30 42 42 30 50 10Z',mat(c,0,.08,bump=.05,col2='#7a0406'),z,.03,.14,at=(x,y),s=s,res=6)
def hammer(at,s,rot=0,z=0):
    k=dict(at=at,s=s,rot=rot); T('M50 100L50 30',wood(),(3.4,3.4),z,n=6,**k); P('M18 12L36 8L64 11L82 9L86 26L80 46L60 43L36 47L16 42L14 26Z',rust(),z+.04,.22,.05,res=1,**k); P('M38 6L60 6L60 48L38 48Z',dstone(),z+.08,.22,.03,res=1,**k)
    for x in (36,62): T(f'M{x} 5L{x} 49',iron(),(3,3),z+.34,n=5,**k)
def snow(L):
    for x,y,r in L:
        for a in range(0,180,60): c,s=r*math.cos(math.radians(a)),r*math.sin(math.radians(a)); T([(x-c,y-s),(x+c,y+s)],glow('#d8efff',1.8),(r*.13,r*.13),.4,n=3)
def eyes(x,y,s,c='#ffb020',z=0):
    for m in (-1,1): P('M20 40C40 34 66 42 80 62C58 68 34 62 20 40Z' if m<0 else 'M80 40C60 34 34 42 20 62C42 68 66 62 80 40Z',glow(c,2.6,1,'#fff0a0'),z,.01,.02,at=(x+m*17*s,y),s=s*.42); Sph((x+m*16*s,y+1*s),2.6*s,mat('#0a0503',0,.9),z+.05,(.6,1.3,.5))
def fang(x,y,l,w,up=False,z=.1): B([(x,y),(x+l*.06,y+(-l if up else l)*.6),(x,y+(-l if up else l))],tusk(),(w,w*.8,0),.08,z,n=9)
def tent(at=(50,50),s=1,z=0):
    k=dict(at=at,s=s); P('M50 14C62 30 82 44 92 50L88 60L12 60L8 50C18 44 38 30 50 14Z',wine(),z+.06,.12,.05,res=3,**k); P('M16 58L84 58L80 90L20 90Z',hide_(),z,.12,.03,**k); P('M42 90L44 64L56 64L58 90Z',glow('#ffb040',1.8,1,'#ffe0a0'),z+.17,.01,.01,**k)
    T('M10 56L20 50L28 57L38 50L50 57L62 50L72 57L80 50L90 56',mat('#eadfc4',0,.8),(1.6,1.6),z+.23,**k); 
    for m in (False,True): T('M60 88C74 88 78 72 70 62',tusk(),(4,3.4,0),z+.24,mir=m,**k)
    T('M50 16L50 2',wood(),(1.6,1.6),z,n=4,**k); P('M50 2L72 8L64 12L70 18L50 16Z',wine(),z,.01,.01,**k)
hide_=lambda:mat('#7a5a3e',0,.8,bump=.7,scale=10)
# ---------------- Tideshell
@icon('HE_Iva_Q',SEA,RT,.7)
def _(): T('M8 62C18 40 34 54 26 70C18 86 6 72 20 60C38 46 50 74 40 86C34 94 26 88 32 80',rope(),(2.4,2.4),-.12,n=70); harpoon((22,82),(90,10),.1,2.6)
@icon('HE_Iva_W',SEA,RT,.8)
def _():
    for r,w in ((44,9),(33,5)): swoosh(42,60,r,-15,150,glow('#28c8b4',1.7,1,'#e0fff6'),(0,w*.5,w,0),-.15)
    harpoon((14,70),(94,44),.1,2.6)
@icon('HE_Iva_E',DEEP,RT,.4)
def _():
    P('M22 20C34 28 66 28 78 20L88 34C86 60 78 82 50 94C22 82 14 60 12 34Z',dsteel(),-.1,.06,.05)
    for i in range(4): P(f'M{12+i*5} {28+i*15}C{30} {22+i*15} {70} {22+i*15} {88-i*5} {28+i*15}L{85-i*6} {44+i*15}C{66} {54+i*14} {34} {54+i*14} {15+i*6} {44+i*15}Z',shell(),.18-.05*i,.05,.05)
    for m in (False,True):
        for i in range(3): Sph(((20+i*5) if m else (80-i*5),36+i*15),2.4,gold(),.3-.05*i)
@icon('HE_Iva_R',DEEP,RT,1)
def _(): wave((50,48),1.02,0,k=2); P('M0 78C14 70 26 82 40 76C56 70 70 84 100 74L100 100L0 100Z',mat('#1a7f8a',.1,.12,bump=.3,col2='#0a3f55'),.15,.03,.05); T('M2 80C14 72 26 84 40 78C56 72 70 86 98 76',glow('#d8fff4',1.5),(1.4,2,1.4),.24)
@icon('HE_Anchor_Q',SEA,RT,.7)
def _():
    anchor((52,44),.82,.05,14)
    for i in range(3): B(f'M{20+i*24} {2}L{18+i*24} {26+i*4}',glow('#80ffe8',1.4),(0,1.8,0),.02,-.2)
    rocks(9,50,90,40,8,dstone(),3,7,.0,4)
@icon('HE_Anchor_W',SEA,RG,.6)
def _():
    rect((50,50),.8,-.1)
    for y in (30,72): T(f'M6 {y+4}C28 {y-6} 70 {y+10} 95 {y-2}',rope(),(4.4,4.4),.16,n=30)
    T('M40 22C30 36 66 60 58 82',rope(),(4,4),.22,n=30); Sph((49,52),9,rope(),.22,(1,1,.7)); T('M42 46C50 58 58 54 57 46',rope(),(3,3),.36)
@icon('HE_Anchor_E',DEEP,RT,.6)
def _(): P(SH,dsteel(),0,.05,.05); P(SH2,mat('#0f5560',.2,.4),.07,.03,.03); wave((50,52),.54,.13,shell(),1.4)
@icon('HE_Anchor_R',DEEP,RT,1)
def _():
    for a,w in ((0,7),(180,7)): B([(50+(6+r*.42)*math.cos(math.radians(a+r*4.6)),52+(6+r*.42)*.8*math.sin(math.radians(a+r*4.6))) for r in range(0,100,2)],glow('#2ac0c4',1.5,1,'#d8fffa'),(1,w*.5,w,0),.04,-.15,n=60)
    anchor((50,50),.62,.1)
@icon('up_RacialTideshell',SEA,RT,.4)
def _():
    P('M50 8C72 10 88 30 90 56C80 74 66 84 50 92C34 84 20 74 10 56C12 30 28 10 50 8Z',shell(),0,.08,.12,res=5)
    for i in range(3): T(f'M{16+i*8} {58-i*13}C{34} {70-i*16} {66} {70-i*16} {84-i*8} {58-i*13}',mat('#6f674f',0,.8),(1,2,1),.2,n=24)
    for x,y,l in ((22,30,13),(50,16,15),(78,30,13),(34,48,10),(66,48,10),(50,66,10)): Sph((x,y),l*.42,shell(),.2,(1,1,1.5)); B([(x,y+2),(x,y-l*.8)],tusk(),(l*.24,l*.16,0),.08,.3,n=5)
# ---------------- Bronzehorn
@icon('HE_Tarek_Q',WINE,RA,.8)
def _():
    for r,w in ((45,10),(33,5)): swoosh(46,58,r,-10,165,glow('#ff8a28',1.6,1,'#ffe2a8'),(0,w*.4,w,0),-.15)
    baxe((44,54),48,.86,.05)
@icon('HE_Tarek_W',AMB,RA,.8)
def _():
    T('M10 26C8 66 40 86 70 58',tusk(),(2.4,5,9,13),0)
    for t,r in ((.3,6.6),(.62,10),(.9,13)): p=path('M10 26C8 66 40 86 70 58',50); q=p[int(t*49)]; g=p[int(t*49)+1]-p[int(t*49)-1]; T([tuple(q-g*.9),tuple(q+g*.9)],bronze(),(r,r),0,n=4)
    T([(68,60),(75,53)],bronze(),(13.4,16.5),0,n=4); T([(74.6,53.4),(75.8,52.2)],mat('#1a0f08',0,.9),(14,14),.02,n=3)
    for i,r in enumerate((25,34,43)): swoosh(66,58,r,8,72,glow('#ffb040',2.2-.4*i),(0,2.6,0),.1)
@icon('HE_Tarek_E',('#5a7390','#0c121c'),RB,.6)
def _():
    q=random.Random(7); P('M24 14C36 22 64 22 76 14C90 30 92 62 86 92L14 92C8 62 10 30 24 14Z',wine(),-.1,.05,.05)
    for r in range(4):
        n=9-(r%2)
        for i in range(n): x=50+(i-(n-1)/2)*(8.4-r*.2); y=16+r*13; B(f'M{x} {y}Q{x+q.uniform(-4,4)} {y+12} {x+q.uniform(-5,5)+(x-50)*.12} {y+25}',fur(),(3.6,5.2,0),.06,.16-.05*r)
    Sph((50,20),6.4,bronze(),.3,(1,1,.6)); snow([(18,70,9),(80,24,8),(74,80,10),(26,34,6)])
@icon('HE_Tarek_R',AMB,RA,.9)
def _():
    P('M0 100L4 52L20 40L34 46L46 62L42 78L48 100Z',dstone(),0,.12,.05,tilt=(-8,8)); P('M100 100L98 50L82 38L66 44L54 60L58 78L52 100Z',dstone(),0,.12,.05,tilt=(-8,-8))
    P('M40 56L60 56L54 80L60 100L40 100L46 80Z',glow('#ff9a20',2.6,1,'#fff0b0'),-.1,.01,.01); baxe((62,40),128,.74,.22); rocks(8,50,56,30,12,dstone(),2,5,.35,3)
def lance(a,b,z=0,fl=True):
    a=np.array(a,float);b=np.array(b,float);t=(b-a)/np.linalg.norm(b-a);n=np.array([-t[1],t[0]]); T([tuple(a),tuple(b-t*16)],wood(),(2.6,2.2),z,n=6); B([tuple(b-t*22),tuple(b-t*13),tuple(b)],bronze(),(2,5.4,0),.1,z+.02,n=12); T([tuple(b-t*24),tuple(b-t*20)],gold(),(3.4,3.4),z,n=3)
    if fl: c=b-t*27; P([[tuple(c),tuple(c-t*22),tuple(c-t*34+n*18),tuple(c-t*24+n*15),tuple(c-t*22+n*24),tuple(c-t*8+n*14)]],wine(),z-.02,.02,.02); T([tuple(c-t*4+n*5),tuple(c-t*10+n*12),tuple(c-t*15+n*6),tuple(c-t*22+n*13)],mat('#eadfc4',0,.8),(1.2,1.2),z+.04,n=20)
@icon('HE_Nara_Q',WINE,RA,.7)
def _():
    lance((4,40),(97,64),.1)
    for i in range(4): B(f'M{2} {64+i*8}L{52-i*6} {74+i*7}',glow('#ffb860',1.5),(0,1.8,0),.02,-.1)
@icon('HE_Nara_W',AMB,RA,1)
def _():
    P('M6 96L54 34L62 42Z',glow('#ff9a30',1.7,1,'#fff0c0'),-.15,.01,.02); lance((14,92),(90,8),.1,False)
    for q in (-1,1): B(f'M{60+q*7} {26+q*7}Q{62+q*18} {40+q*12} {40+q*20} {62+q*16}',glow('#ffd080',1.9),(0,3.4,0),.03,-.05)
@icon('HE_Nara_E',AMB,RA,.6)
def _(): ox((50,50),.98)
@icon('HE_Nara_R',WINE,RA,.9)
def _():
    f=mat('#5a4636',0,.6,bump=.6,scale=10,col2='#2c2019')
    for m in (False,True): P('M52 40C66 38 76 42 80 50C86 60 88 68 86 76C76 82 62 80 53 74Z',f,.1,.16,.07,res=4,mir=m)
    q=random.Random(3)
    for r in range(3):
        for i in range(8): x=50+(i-3.5)*(6.4+r*.9); y=-4+r*13; B(f'M{x} {y}Q{x+q.uniform(-3,3)} {y+14} {x+q.uniform(-4,4)} {y+30}',fur(),(4,6,0),.08,.4-.06*r)
    for r in (34,44): swoosh(50,62,r,198,342,glow('#ffb040',2,1,'#fff0b0'),(0,3.4,0),-.1)
    rocks(12,50,88,42,7,dstone(),2,6,.1,6)
@icon('up_RacialBronzehorn',AMB,RA,.5)
def _():
    q=random.Random(5); P('M20 40L80 40L76 84L50 96L24 84Z',wine(),-.05,.06,.04); T('M27 80L38 72L50 82L62 72L73 80',mat('#eadfc4',0,.8),(1.8,1.8),.1,n=30)
    for r in range(3):
        for i in range(9-r): x=50+(i-(8-r)/2)*(9.4-r*.6); y=16+abs(x-50)*.18+r*11; B(f'M{x} {y}Q{x+(x-50)*.12+q.uniform(-3,3)} {y+12} {x+(x-50)*.2+q.uniform(-4,4)} {y+25}',fur(),(4,6.2,0),.07,.2-.05*r)
    for m in (False,True): T('M54 34C72 36 90 28 88 6',tusk(),(5.6,5,0),.34,mir=m)
    P('M50 24L60 37L50 52L40 37Z',glow('#ffa628',1.5,1,'#ffe0a0'),.36,.05,.05)
# ---------------- Dunefang
@icon('HE_Rauk_Q',SAND,RA,1)
def _(): eyes(50,34,1.25,z=.1); eyes(24,62,.8,'#ff9018'); eyes(76,64,.8,'#ff9018'); eyes(50,82,.62,'#e87010'); swoosh(50,40,44,35,145,glow('#ffd070',1.4),(0,2.4,0),-.2); swoosh(50,40,36,45,135,glow('#ffd070',1.4),(0,2,0),-.2)
@icon('HE_Rauk_W',RUST,RA,.7)
def _():
    for i in range(3): B(f'M4 {34+i*20}L{44} {40+i*13}',glow('#ff9a40',1.5,1,'#ffe0a0'),(0,4,1),.02,-.2)
    for i in range(3): P('M20 46C24 20 52 8 78 18C92 26 96 40 92 52C70 44 42 44 20 60Z',(rust,iron,rust)[i](),.24-.1*i,.05,.06,at=(50-i*2,46+i*17),s=1-.04*i)
    for x,y in ((40,28),(58,20),(76,22)): B(f'M{x} {y}Q{x+12} {y-10} {x+22} {y-22}',tusk(),(4.6,3.8,0),.1,.36)
@icon('HE_Rauk_E',('#6a1712','#140403'),RR,.6)
def _():
    for i in range(3): B(f'M{22+i*20} {4}C{34+i*20} {24} {32+i*20} {44} {18+i*20} {66}',mat('#d01818',0,.2,bump=.2,col2='#6a0606'),(0,5.4,4.4,0),.08,.05)
    drops([(20,82,.32),(46,86,.42),(74,80,.3),(88,62,.2)])
@icon('HE_Rauk_R',RUST,RA,1)
def _():
    P('M0 100L0 68L22 60L40 66L46 78L40 100Z',dstone(),0,.12,.05,tilt=(-10,6)); P('M100 100L100 64L78 58L62 66L54 78L60 100Z',dstone(),0,.12,.05,tilt=(-10,-6)); P('M34 62L66 62L56 80L60 100L40 100L46 80Z',glow('#ff8a18',2.6,1,'#fff0a0'),-.08,.01,.01)
    hammer((56,34),.72,152,.2); rocks(11,50,60,40,12,dstone(),2,6,.3,9)
@icon('HE_Hekka_Q',RUST,RA,.8)
def _():
    B('M4 96C20 70 40 50 62 38',glow('#ff8a30',1.5,1,'#ffe0a0'),(0,6,12,8),.02,-.2); chain('M6 92C20 82 34 74 46 56',.05,8,4.4); ball((66,34),16,.1)
@icon('HE_Hekka_W',SAND,RA,.8)
def _():
    swoosh(50,52,42,-30,230,glow('#ff9a30',1.5,1,'#fff0b0'),(0,4,9,3),-.2); chain('M50 54L76 72',.05,6,4.4); ball((80,76),12,.12); T('M50 54L26 30',wood(),(4,4),.05,n=5); T('M50 54L46 50',iron(),(5.4,5.4),.05,n=3)
@icon('HE_Hekka_E',('#6a1712','#140403'),RR,.5)
def _():
    ball((52,40),20,.05,n=13)
    drops([(34,80,.3),(54,86,.4),(74,76,.26)]); T('M36 52C42 60 60 62 68 52',mat('#a80c0c',0,.1,col2='#6a0404'),(2,4,2),.38)
@icon('HE_Hekka_R',RUST,RA,1)
def _():
    for a in (90,210,330): 
        swoosh(50,50,34,a-95,a-8,glow('#ff8020',1.7,1,'#fff0b0'),(0,4,9,4),-.15); x,y=50+34*math.cos(math.radians(a)),50-34*math.sin(math.radians(a)); ball((x,y),9.4,.08,seed=a)
@icon('up_RacialDunefang',('#7a2414','#140504'),RR,.6)
def _():
    P('M50 8C78 10 92 28 88 50C84 74 70 92 50 94C30 92 16 74 12 50C8 28 22 10 50 8Z',mat('#5a4030',0,.85,bump=.9,scale=12,col2='#33241a'),-.06,.08,.1,res=5); Sph((50,52),33,mat('#4a0a08',0,.5),-.05,(1,1.05,.5)); P('M36 78C40 60 60 60 64 78C60 90 40 90 36 78Z',mat('#a83a30',0,.35),.22,.03,.05)
    for x,l,w in ((26,26,5.6),(38,15,4),(50,12,3.6),(62,15,4),(74,26,5.6)): fang(x,22+abs(x-50)*.12,l,w,False,.3)
    for x,l,w in ((32,22,5),(42,11,3.4),(50,10,3.2),(58,11,3.4),(68,22,5)): fang(x,86-abs(x-50)*.2,l,w,True,.32)
# ---------------- Sonderbefehle
@icon('cmd_lager',WINE,RA,.7)
def _(): tent((50,52),.94)
@icon('cmd_stampede',AMB,RA,.8)
def _():
    for i in range(4): B(f'M{14+i*24} 2L{14+i*24} {24+i%2*8}',glow('#ffb040',1.4),(0,2.4,0),.02,-.5)
    ox((26,40),.5,-.25); ox((74,40),.5,-.25); ox((50,56),.74,.05); rocks(9,50,95,42,5,hide_(),3,6,0,2)
@icon('cmd_flut',DEEP,RT,1)
def _():
    wave((44,52),.86,0,k=1.6)
    for y0,y1,c in ((40,8,'#a8fff0'),(60,92,'#ffd890')): d=-1 if y1<y0 else 1; T(f'M90 {y0}L90 {y1-d*8}',glow(c,2.2),(2.6,2.6),.3,n=3); P(f'M80 {y1-d*12}L100 {y1-d*12}L90 {y1}Z',glow(c,2.2),.3,.02,.02)
@icon('cmd_wall',SEA,RT,.5)
def _(): rect((22,50),.62,-.12,-4); rect((78,50),.62,-.12,4); rect((50,52),.8,.1)
@icon('cmd_beute',('#7a2414','#140504'),RR,1)
def _():
    P('M12 50C28 28 72 28 88 50C72 72 28 72 12 50Z',glow('#ffa020',1.7,1,'#ffe890'),0,.02,.05); Sph((50,50),12,mat('#120604',0,.6),.05,(.55,1.35,.5))
    for x,y,dx,dy in ((20,8,14,20),(80,8,-14,20),(20,92,14,-20),(80,92,-14,-20)): B([(x,y),(x+dx*.5-dy*.1,y+dy*.6),(x+dx,y+dy*1.1)],tusk(),(6,5,0),.1,.15,n=10)
def e_t(): wave((50,50),1.0,0,shell(),.9); T('M10 90C24 82 36 96 50 90C64 84 76 98 90 90',gold(),(2.4,3,2.4),.05)
def e_b():
    for m in (False,True): T('M54 44C80 38 98 20 84 4',tusk(),(10,9,6,0),.05,n=40,mir=m); p=path('M54 44C80 38 98 20 84 4',40); T([tuple(p[14]),tuple(p[17])],bronze(),(10.4,10),.05,n=4,mir=m)
    P('M34 34L66 34L70 52L58 88L50 96L42 88L30 52Z',bronze(),.08,.08,.06,res=3); T('M38 44L50 54L62 44',gold(),(2.2,2.2),.26,n=12); T('M41 58L50 67L59 58',gold(),(2,2),.26,n=12); P('M50 72L55 79L50 88L45 79Z',glow('#ffa628',1.3,1,'#ffe0a0'),.24,.03,.03)
def e_d():
    for m in (False,True):
        z=.24 if m else 0; D='M80 96C66 70 34 40 22 4'; T(D,tusk(),(9.4,9,6.6,0),z,n=44,mir=m); p=path(D,60)
        for t in (.05,.2): k=int(t*59); q=p[k]; g=p[k+1]-p[max(0,k-1)]; T([tuple(q-g*1.6),tuple(q+g*1.6)],rust(),(10.8,10.6),z,n=4,mir=m)
    for i in range(3): T(f'M{37+i*2} {56+i*6}L{63-i*2} {58+i*6}',mat('#c98a22',0,.8,bump=.5),(3.4,3.6,3.4),.5,n=6)
EMB={'emblem_Tideshell':(e_t,RT),'emblem_Bronzehorn':(e_b,RA),'emblem_Dunefang':(e_d,RA)}
if __name__=='__main__':
    sel=sys.argv[1:]; pick=lambda n: not sel or any(n.startswith(s) for s in sel)
    for i,(n,(f,bg,rim,halo)) in enumerate(I.items()):
        if pick(n):
            try: setup(rim); f(); finish(n,*bg,OUT,i+1,halo)
            except Exception: import traceback; traceback.print_exc(); print('FEHLER',n)
    for n,(f,rim) in EMB.items():
        if pick(n): setup(rim); f(); finish(n,'#000000','#000000',OUT,1,.5,True,256)
