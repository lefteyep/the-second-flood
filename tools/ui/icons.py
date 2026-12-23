import sys; sys.path.insert(0,'/root/fw/tools/ui')
from iconlib import *
OUT='/root/fw/game/assets/ui/icons'; R=random.Random(4)
SH='M50 10C62 17 74 19 86 18C88 52 76 78 50 93C24 78 12 52 14 18C26 19 38 17 50 10Z'
SH2='M50 19C60 24 70 26 78 26C79 52 70 72 50 84C30 72 21 52 22 26C30 26 40 24 50 19Z'
BLUE=('#3f6ab0','#0b1428'); RED=('#a8391c','#1d0805'); GOLD=('#a87a2c','#1d1207'); GREEN=('#4e7d3a','#0b1a0c'); ICE=('#3f8fc4','#081a2e'); VIO=('#6a4aa8','#140b26'); STEEL=('#5b6880','#10141d'); ASH=('#7a3a1a','#140a08')
RB=(.35,.6,1);RO=(1,.45,.15);RG=(1,.8,.4);RN=(.5,1,.5);RV=(.7,.45,1);RR=(1,.2,.12)
I={}
def icon(n,bg,rim,halo=.6): return lambda f:I.__setitem__(n,(f,bg,rim,halo))
def burst(cx,cy,m,n=11,r0=16,r1=44,w=2.2,z=-.2,seed=2,a0=0,a1=360,h=.02):
    q=random.Random(seed)
    for i in range(n):
        a=math.radians(a0+(a1-a0)*i/n+q.uniform(-7,7)); L=r1*q.uniform(.72,1.05); B([(cx+r0*math.cos(a),cy-r0*math.sin(a)),(cx+(r0+L)/2*math.cos(a),cy-(r0+L)/2*math.sin(a)),(cx+L*math.cos(a),cy-L*math.sin(a))],m,(w,w*.8,0),h,z)
def shield(at=(50,50),s=1,rot=0,z=0,face='#1f4394',emb=True,rimm=None):
    P(SH,rimm or steel(),z,.05,.05,rot,at,s); P(SH2,cloth(face),z+.07,.03,.03,rot,at,s)
    if emb: P('M50 24L57 46L74 38L62 56L56 60L50 78L44 60L38 56L26 38L43 46Z',gold(),z+.12,.03,.025,rot,at,s)
def sword(d,z=0,w=5,m=None,guard=11,curve=False):
    p=path(d,30); a,b=p[0],p[1]; t=(b-a)/np.linalg.norm(b-a); nr=np.array([-t[1],t[0]])
    B(d,m or steel(),(w,w,w*.92,w*.8,0),.07,z); g0,g1=a+nr*guard,a-nr*guard; T([tuple(g0),tuple(a-t*1.2),tuple(g1)],gold(),(2.6,3.2,2.6),z,n=9); e=a-t*17; T([tuple(a),tuple(e)],leather(),(2.4,2.6),z,n=6); Sph(tuple(e-t*1.5),3.8,gold(),z)
def axe(at=(50,50),rot=0,s=1,z=0,double=True):
    T('M50 96L50 6',wood(),(2.6,2.4),z,rot=rot,at=at,s=s)
    for mi in ((False,True) if double else (False,)):
        P('M53 20C62 22 70 14 80 6C92 22 92 44 80 60C71 50 62 45 53 46Z',iron(),z+.02,.03,.03,rot,at,s,mir=mi); P('M80 6C92 22 92 44 80 60C84 42 84 24 80 6Z',steel(),z+.05,.02,.015,rot,at,s,mir=mi)
    for yy in (18,48): T(f'M45 {yy}L55 {yy}',bronze(),(3.6,3.6),z,n=4,rot=rot,at=at,s=s)
def skull(m,at=(50,50),s=1,z=0,eye=None,tusk=True):
    P('M50 12C72 12 84 28 82 46C81 56 75 60 72 66L70 78L60 80L57 88L43 88L40 80L30 78L28 66C25 60 19 56 18 46C16 28 28 12 50 12Z M27 47C27 57 34 60 42 56C46 53 45 45 40 42C34 40 28 42 27 47Z M73 47C72 42 66 40 60 42C55 45 54 53 58 56C66 60 73 57 73 47Z M50 58L45 68L50 66L55 68Z',m,z,.16,.07,0,at,s)
    if eye:
        for x in (36,64): Sph((at[0]+(x-50)*s,at[1]+0*s),6*s,eye,z+.02,(1,.8,.5))
    if tusk:
        for mi in (False,True): T('M62 80C70 84 76 74 74 60',bone(),(4,3.4,0),z+.2,at=at,s=s,mir=mi)
def bolt(d,m,w=4,z=0,h=.06):
    pts=[tuple(p) for p in parse(d)[0]]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        k=w*(1-i/(len(pts)+1)*.6); ax,ay=b[0]-a[0],b[1]-a[1]; l=math.hypot(ax,ay); B([(a[0]-ax/l*1.5,a[1]-ay/l*1.5),b],m,(k*.7,k,k*.8,k*.5),h,z,n=8)
def flame(cx,cy,s,z=0,k=1.):
    f=lambda sc,c,st,zz,c2:P('M50 92C24 92 18 70 30 54C34 62 38 62 40 58C36 40 46 26 56 8C56 26 72 36 76 56C78 60 80 56 80 50C90 72 76 92 50 92Z',glow(c,st,1,c2),zz,.02,.05,at=(cx,cy+(1-sc)*s*30),s=s*sc)
    f(1,'#d83a08',1.5*k,z,'#ff7a1c'); f(.72,'#ff8a1c',2.2*k,z+.09,'#ffc850'); f(.42,'#ffd870',3*k,z+.17,'#fff6d0')
def rocks(n,cx,cy,rx,ry,m,rmin=2,rmax=5,z=0,seed=1):
    q=random.Random(seed)
    for i in range(n): Ico((cx+q.uniform(-rx,rx),cy+q.uniform(-ry,ry)),q.uniform(rmin,rmax),m,z+q.uniform(0,.2),(1,q.uniform(.6,1),.8),rot=q.uniform(0,360))
# ---------------- Menschen
@icon('HE_Captain_Q',BLUE,RO)
def _(): burst(60,44,glow('#ff9a2a',2.2),14,20,58,3.2); burst(60,44,glow('#ffe0a0',2.6),9,16,44,1.8,-.12,5); shield((46,54),.86,-14)
@icon('HE_Captain_W',GOLD,RB)
def _():
    T('M12 34C16 66 44 78 70 56',bone(),(3,5,8.5,12),0); 
    for t,r in ((.22,5.2),(.55,8.6),(.86,11.4)): p=path('M12 34C16 66 44 78 70 56',50); q=p[int(t*49)]; g=p[int(t*49)+1]-p[int(t*49)-1]; T([tuple(q-g*.9),tuple(q+g*.9)],gold(),(r,r),0,n=4)
    T([(68,58),(74,52)],gold(),(12.6,15.5),0,n=4); T([(73.5,52.5),(74.6,51.4)],mat('#1a0f08',0,.9),(13,13),0.02,n=3); T('M11 35L8 27',gold(),(3.4,2.6),0,n=4)
    for i,r in enumerate((24,33,42)): swoosh(66,58,r,8,72,glow('#ffd060',2.4-.4*i),(0,2.6,0),.1)
@icon('HE_Captain_E',STEEL,RG)
def _():
    P('M28 14C36 22 42 24 50 24C58 24 64 22 72 14L86 24C84 34 80 40 80 48C80 66 74 80 50 92C26 80 20 66 20 48C20 40 16 34 14 24Z',steel(),0,.09,.08)
    P('M50 30L50 86',gold(),.1); T('M50 27L50 88',steel(),(2,2.6,1.4),.17,n=10); T('M29 16C36 26 44 29 50 29C56 29 64 26 71 16',gold(),(2.4,2.4),.17); T('M22 52C32 62 42 64 50 72C58 64 68 62 78 52',gold(),(1.8,2,1.8),.16)
    P('M50 32L54 42L64 42L56 49L59 59L50 53L41 59L44 49L36 42L46 42Z',gold(),.22,.03,.03); [Sph((x,y),2.3,gold(),.16) for x,y in ((24,28),(76,28),(27,62),(73,62))]
@icon('HE_Captain_R',GOLD,RB,.8)
def _():
    for i in range(5): B(f'M{6+i*3} {92-i*3}Q{30+i*7} {80-i*9} {50+i*4} {56-i*2}',glow('#ff8a1c' if i%2 else '#ffd060',2),(0,2.4,3,0),.02,-.2)
    wing(steel(),54,58,7,80,-50,40,24,5.2,0,m2=gold()); wing(steel(),54,58,7,80,-50,40,24,5.2,0,True,gold())
    P('M50 36C57 38 60 46 58 58C57 70 53 78 50 84C47 78 43 70 42 58C40 46 43 38 50 36Z',gold(),.2,.05,.06); P('M44 34C44 26 52 24 57 28L66 35L57 36C56 41 44 42 44 34Z',gold(),.28,.05,.04); Sph((54,31),1.5,glow('#bfe6ff',4),.4)
    P('M50 74L60 94L50 90L40 94Z',steel(),.14,.03,.03)
@icon('HE_StormMage_Q',ICE,RB,.9)
def _():
    g=mat('#a8dcff',.1,.12,bump=.1,col2='#5aa8e8')
    for i in range(6):
        a=i*60; B('M50 50L50 7',g,(3,3.6,3.2,0),.1,.02,rot=a)
        for yy,l in ((30,13),(20,9)):
            for sx in (-1,1): B([(50,yy+3),(50+sx*l,yy-l*.72)],g,(2.6,2.2,0),.07,.02,n=8,rot=a)
    P('M50 38L60 44L60 56L50 62L40 56L40 44Z',glow('#8fd4ff',1.6),.06,.05,.04); Tor((50,50),29,1.5,glow('#6cc4ff',2),0)
@icon('HE_StormMage_W',BLUE,RB,1)
def _():
    m=glow('#4aa0ff',2.6,1,'#e8f6ff'); bolt('M8 16L30 30L24 44L52 48L46 62L74 66L68 78L94 88',m,5.2); bolt('M52 48L66 34L62 26L84 14',m,3.6); bolt('M24 44L14 60L20 68L10 86',m,3)
    for x,y,r in ((52,48,7),(84,14,5.5),(10,86,5),(92,87,6),(9,16,5)): Sph((x,y),r,glow('#7cc4ff',2.6,1,'#ffffff'),.05)
@icon('HE_StormMage_E',('#2f5fb8','#0a1030'),RB,.8)
def _():
    P('M50 8C60 28 76 42 76 62C76 80 64 92 50 92C36 92 24 80 24 62C24 42 40 28 50 8Z',mat('#2f7af0',.2,.1,bump=.05,col2='#184ab8'),0,.1,.2,res=8)
    B('M36 66C36 80 52 86 62 76C70 66 58 54 50 62C46 68 54 72 56 68',glow('#8fd0ff',2.4),(0,3,3.4,2.4,0),.05,.34,n=50); B('M38 52C40 42 46 36 50 28',glow('#ffffff',2),(0,2.4,0),.03,.33); swoosh(50,56,43,150,330,glow('#5aa8ff',1.8),(0,3,0),-.1); swoosh(50,56,43,-20,100,glow('#5aa8ff',1.4),(0,2.4,0),-.1)
@icon('HE_StormMage_R',('#4a62b8','#090c20'),RB,1)
def _():
    c=mat('#4c5878',0,.9,bump=.6,col2='#262e48')
    for x,y,r in ((22,20,15),(40,14,18),(60,13,19),(79,20,15),(50,25,15),(32,27,12),(69,27,12)): Sph((x,y),r,c,-.1,(1,.85,.7))
    m=glow('#5ab0ff',3.2,1,'#ffffff'); P('M56 24L34 56L48 56L38 88L70 48L55 48L66 24Z',m,.25,.02,.04); bolt('M26 30L20 44L27 50L18 66',m,2.6); bolt('M78 30L84 44L77 52L86 68',m,2.6)
    o=Tor((42,88),26,1.7,glow('#8fd0ff',2.6),0,tilt=(68,0)); o=Tor((42,88),15,1.3,glow('#d8f0ff',2.6),0,tilt=(68,0)); burst(40,87,glow('#bfe4ff',2.6),8,3,24,1.8,.1,7,10,190)
@icon('HE_WarPriest_Q',GREEN,RG,.9)
def _():
    m=glow('#ffd870',1.9,1,'#fffbe0'); P('M42 22L58 22L58 42L78 42L78 58L58 58L58 78L42 78L42 58L22 58L22 42L42 42Z',mat('#f2d68a',.7,.25,bump=.1),.1,.05,.06); P('M46 28L54 28L54 46L72 46L72 54L54 54L54 72L46 72L46 54L28 54L28 46L46 46Z',m,.24,.01,.02)
    for r,w in ((37,3.2),(45,2.4)): swoosh(50,50,r,20,160,glow('#8af07a',1.8),(0,w,0),-.1); swoosh(50,50,r,200,340,glow('#8af07a',1.8),(0,w,0),-.1)
    for x,y,r in ((20,24,2.4),(82,30,2),(76,80,2.6),(24,78,2)): Sph((x,y),r,glow('#c8ffb0',2.6),.1)
@icon('HE_WarPriest_W',('#8a6fc0','#150e26'),RG,1)
def _():
    burst(50,50,glow('#ffdf80',2.4,1,'#fffbe8'),16,24,56,4,-.1,3); Tor((50,50),25,3.4,gold(),0); Sph((50,50),19,glow('#ffe9a8',1.7,1,'#ffffff'),-.1,(1,1,.4))
    P('M50 34L54 46L66 50L54 54L50 66L46 54L34 50L46 46Z',gold(),.12,.03,.03)
    for a in range(0,360,90): Sph((50+25*math.cos(math.radians(a+45)),50+25*math.sin(math.radians(a+45))),3.6,gold(),.03)
@icon('HE_WarPriest_E',GOLD,RG,.8)
def _():
    burst(50,40,glow('#ffe090',1.7),13,12,50,3,-.35,3,8,188); pg=mat('#efe2bd',0,.7,bump=.1,col2='#cbb383')
    P('M8 40L50 48L92 40L92 82L50 92L8 82Z',leather(),-.08,.06,.03)
    P('M50 50C40 38 24 36 12 40L12 76C24 72 40 74 50 86Z',pg,.06,.05,.03); P('M50 50C60 38 76 36 88 40L88 76C76 72 60 74 50 86Z',pg,.06,.05,.03)
    for i in range(4):
        for mi in (False,True): T(f'M18 {48+i*7}C27 {45+i*7} 36 {48+i*7} 44 {55+i*7}',mat('#7a5a2a',0,.8),(.9,.9),.14,n=8,mir=mi)
    P('M50 8L56 22L70 28L56 34L50 48L44 34L30 28L44 22Z',glow('#ffe9a8',2.4,1,'#ffffff'),.2,.02,.04); T('M50 49L50 90',gold(),(1.6,1.6),.14,n=5)
@icon('HE_WarPriest_R',('#b08a3a','#151225'),RG,1)
def _():
    shield((50,64),.5,0,0); 
    for x in (22,78): shield((x,70),.34,0,-.15,emb=False)
    Tor((50,84),43,2.4,glow('#ffd870',2.4),0,tilt=(72,0))
    for r in (44,): swoosh(50,80,r,0,180,glow('#fff0b0',2.6),(2.2,2.8,2.2),.25)
    for q in (.36,.72): B([(50+44*q*math.cos(math.radians(a)),80-44*math.sin(math.radians(a))) for a in np.linspace(0,180,40)],glow('#ffd870',1.7),(1,1.3,1),.02,.3); 
    T('M50 80L50 36',glow('#ffd870',1.5),(.8,.8),.3,n=4); B('M50 34L50 2',glow('#ffffff',2.6),(5,3,0),.03,-.1); swoosh(50,80,38,60,130,glow('#ffffff',1.2,.35),(0,5,0),.32)
# ---------------- Orcs
@icon('HE_Warlord_Q',ASH,RO,.9)
def _():
    for r,w,a in ((41,7,20),(33,4,40)): swoosh(50,50,r,a,a+150,glow('#ff7a1c',2,1,'#ffd060'),(0,w,w*.8,0),-.15); swoosh(50,50,r,a+180,a+330,glow('#ff7a1c',2,1,'#ffd060'),(0,w,w*.8,0),-.15)
    axe((50,50),42,.92)
@icon('HE_Warlord_W',RED,RO,.9)
def _():
    P('M50 6C76 6 92 26 92 50C92 74 76 95 50 95C24 95 8 74 8 50C8 26 24 6 50 6Z M50 26C30 26 22 40 24 54C27 74 38 84 50 84C62 84 73 74 76 54C78 40 70 26 50 26Z',hide(),0,.08,.1,res=5)
    Sph((50,58),30,mat('#3a0a08',0,.6),-.35,(1,1.05,.4)); P('M36 72C42 64 58 64 64 72C60 82 40 82 36 72Z',mat('#a83028',0,.35),-.1,.03,.05)
    for x in (34,42,50,58,66): B([(x,27),(x+(x-50)*.03,38)],bone(),(3.6,3,0),.08,.1,n=6)
    for mi in (False,True): T('M66 84C76 74 78 58 72 42',bone(),(7,6,0),.2,mir=mi)
    for x in (43,50,57): B([(x,84),(x,75)],bone(),(3.2,2.6,0),.08,.1,n=6)
    for r in (43,50): swoosh(50,54,r,20,55,glow('#ff5a20',2),(0,2.6,0),.3); swoosh(50,54,r,125,160,glow('#ff5a20',2),(0,2.6,0),.3)
@icon('HE_Warlord_E',GREEN,RO,.4)
def _():
    P('M50 8C64 14 78 14 88 20C90 50 82 76 50 94C18 76 10 50 12 20C22 14 36 14 50 8Z',hide(),0,.08,.09,res=5)
    q=random.Random(3)
    for r in range(6):
        for c in range(5-(r%2)-(1 if r>3 else 0)):
            n=5-(r%2)-(1 if r>3 else 0); x=50+(c-(n-1)/2)*14.5; y=24+r*11.5; P('M36 40C44 34 56 34 64 40C64 58 56 68 50 72C44 68 36 58 36 40Z',mat('#7d9742',0,.4,bump=.7,scale=9,col2='#4c6226'),.12-r*.0+r*.012,.03,.05,at=(x,y),s=.52,tilt=(-14,0))
    T('M96 8L62 40',wood(),(2,2),.42,n=6); B('M64 38L54 50',iron(),(4,5,0),.06,.42,n=6); [Ico((x,y),r_,steel(),.45,rot=x) for x,y,r_ in ((48,54,2.4),(56,56,1.8),(50,46,1.6))]
@icon('HE_Warlord_R',ASH,RO,1)
def _():
    P('M0 100L0 30L30 22L46 36L40 52L52 62L44 80L50 100Z',dstone(),0,.12,.05,tilt=(-10,8)); P('M100 100L100 26L72 16L52 32L58 50L64 60L58 78L66 100Z',dstone(),0,.12,.05,tilt=(-10,-8))
    P('M30 0L70 0L60 34L64 52L70 62L62 80L70 100L42 100L40 80L46 62L36 50L42 36Z',glow('#ff5a10',2.2,1,'#ffb040'),-.12,.01,.01); P('M46 0L56 0L50 36L54 52L60 62L54 80L58 100L50 100L48 80L53 62L46 52L48 34Z',glow('#ffd060',3.2),-.08,.01,.01)
    rocks(9,52,30,34,24,dstone(),3,7,.35,5); burst(52,46,glow('#ffb040',2.2),9,8,46,2.4,.12,4,30,160)
def saber(d,z=0,w=5,m=None): 
    p=path(d,30); a=p[0]; t=(p[1]-p[0])/np.linalg.norm(p[1]-p[0]); nr=np.array([-t[1],t[0]])
    B(d,m or steel(),((w*.7,w*.7),(w,w*.8),(w*1.2,w*.8),(w,w*.6),(0,0)),.06,z); T([tuple(a+nr*7),tuple(a),tuple(a-nr*7)],bronze(),(2.2,3,2.2),z,n=5); T([tuple(a),tuple(a-t*8),tuple(a-t*15+nr*2)],leather(),(2.6,2.8,3),z,n=8); Sph(tuple(a-t*16+nr*2),3.4,bronze(),z)
@icon('HE_BladeDancer_Q',RED,RR,.8)
def _():
    for r,w in ((46,9),(35,5)): swoosh(70,82,r+18,75,175,glow('#ff3a28',1.7,1,'#ffb090'),(0,w*.5,w,0),-.15)
    saber('M26 76C44 66 70 46 78 10',.1,6.5)
    for i in range(3): B(f'M{8+i*8} {30-i*7}L{40+i*8} {48-i*10}',glow('#ff8060',1.6),(0,1.4,0),.02,.1)
@icon('HE_BladeDancer_W',('#7a3a8a','#170a1e'),RV,.8)
def _():
    f='M50 10C68 10 78 24 76 44C75 62 64 80 50 92C36 80 25 62 24 44C22 24 32 10 50 10Z M32 46C38 42 44 44 46 50C40 54 34 52 32 46Z M68 46C62 42 56 44 54 50C60 54 66 52 68 46Z'
    P(f,glow('#c060ff',.9,.45,'#6a28a0'),-.25,.02,.03,at=(28,46),s=.8,rot=-10); P(f,glow('#c060ff',.9,.45,'#6a28a0'),-.25,.02,.03,at=(72,46),s=.8,rot=10)
    P(f,mat('#c8b890',.1,.45,col2='#8a7448'),0,.07,.08,res=5); T('M50 14L50 60',mat('#a8241c',0,.6),(2.6,2,.4),.17,n=8); 
    for mi in (False,True): T('M27 62C36 66 40 70 44 80',mat('#a8241c',0,.6),(2.4,1.4,.3),.12,n=8,mir=mi); Sph((39,48) if mi else (61,48),4.6,glow('#ff70ff',2.6),-.06,(1,.6,.5)); B('M30 40C36 35 42 38 47 44',mat('#6a5630',0,.6),(1,2,0),.05,.17,mir=mi)
    T('M40 72C46 75 54 75 60 72',mat('#5a1410',0,.6),(1.2,1.6,1.2),.13)
@icon('HE_BladeDancer_E',('#6a1410','#120404'),RR,.5)
def _():
    saber('M20 84C40 80 74 58 84 10',0,8.5); bl=mat('#b80c10',0,.08,bump=.05,col2='#7a0406')
    B('M36 78C54 70 76 50 83 20',bl,((0,0),(5.5,1),(6.5,2),(0,0)),.06,.035); 
    P('M50 10C58 30 70 42 70 60C70 76 60 84 50 84C40 84 30 76 30 60C30 42 42 30 50 10Z',bl,.2,.03,.14,at=(70,74),s=.42,res=6); Sph((40,90),3.4,bl,.15); Sph((58,64),2.2,bl,.2); Sph((67,72),1.4,glow('#ffffff',1.6),.42)
@icon('HE_BladeDancer_R',RED,RO,.9)
def _():
    Tor((50,50),17,1.4,glow('#ff5030',2.4),-.05); swoosh(50,50,45,0,340,glow('#ff3a20',1.2),(0,3,4,0),-.25)
    for i in range(8): B('M50 44C58 34 58 18 48 5',steel(),((2,2),(4.4,3),(4.6,3),(0,0)),.06,.02*i,rot=i*45); 
    Sph((50,50),8.5,bronze(),.15,(1,1,.6)); Sph((50,50),4.2,glow('#ff4020',2.6),.28)
@icon('HE_Shaman_Q',ASH,RO,.8)
def _():
    P('M36 34L64 34L68 96L32 96Z',wood(),0,.16,.05,res=1); 
    for y in (52,76):
        for x in (43,57): Sph((x,y),4,glow('#ff8a1c',2.4),.2,(1,.75,.5))
        T(f'M38 {y+10}L44 {y+7}L50 {y+11}L56 {y+7}L62 {y+10}',mat('#2a1408',0,.9),(1.8,1.8),.2,n=14)
    for mi in (False,True): T('M64 62C80 62 88 52 86 36',bone(),(5,4,0),.0,mir=mi)
    P('M28 34L72 34L68 44L32 44Z',bronze(),.02,.22,.03); flame(50,20,.52,.1); 
@icon('HE_Shaman_W',('#8a1c18','#160404'),RR,.8)
def _():
    P('M50 90C20 68 10 50 14 32C18 16 38 14 50 30C62 14 82 16 86 32C90 50 80 68 50 90Z',mat('#a81818',0,.22,bump=.5,col2='#5a0808'),0,.08,.16,res=6)
    for i in range(4): B(f'M{16+i*17} {12+i*2}C{26+i*17} {36} {24+i*17} {60} {12+i*17} {88-i*3}',glow('#ff5a28',2.2,1,'#ffe0a0'),(0,3.4,3,0),.05,.42)
@icon('HE_Shaman_E',('#3a8a7a','#061814'),RN,1)
def _():
    m=mat('#7ae0c0',0,.4,bump=.2,col2='#2a8a78'); 
    for i,(x,h) in enumerate(((22,60),(36,84),(50,92),(64,86),(78,62))): B(f'M{x} 40C{x-10} {h-28} {x+10} {h-14} {x-2} {h+6}',glow('#40d8a8',1.1,.7),(6,7,4,0),.03,-.2)
    skull(m,(50,42),.78,.0,glow('#c8ffe8',3.2),True); swoosh(50,48,45,30,150,glow('#60f0c0',1.4),(0,2.6,0),-.2)
@icon('HE_Shaman_R',ASH,RO,1)
def _():
    for i in range(7):
        y=92-i*13; r=8+i*5.6; o=Tor((50+3*math.sin(i*1.7),y),r,3.6,glow(['#ff5a10','#ff8a20','#d83a08'][i%3],1.7,1,'#ffd070'),0,tilt=(66,(-1)**i*7))
    rocks(10,50,40,42,36,dstone(),2,4.6,.4,8); flame(50,88,.3,.3)
# ---------------- Aufrüstungen, Gegenstände, Zeichen
@icon('up_Tier',BLUE,RG,.6)
def _():
    P('M30 96L30 40L24 36L24 18L32 18L32 26L40 26L40 18L48 18L48 26L52 26L52 18L60 18L60 26L68 26L68 18L76 18L76 36L70 40L70 96Z',stone(),0,.16,.04,res=1); P('M42 96L42 72C42 62 58 62 58 72L58 96Z',mat('#2a1a0e',0,.8),.18,.02,.02); T('M42 96L42 72C42 62 58 62 58 72L58 96',gold(),(1.6,1.6),.22)
    for x in (41,59): P('M46 40L54 40L54 60L46 60Z',glow('#ffc860',2),.18,.01,.01,at=(x,49),s=.5)
    T('M50 26L50 2',wood(),(1.2,1.2),0,n=4); P('M50 3L74 8L66 13L74 19L50 17Z',cloth('#2a5cc0'),.02,.01,.02); burst(50,34,glow('#ffd070',1.1),11,20,62,2.4,-.5,3,0,180)
@icon('up_Weapon',STEEL,RO,.4)
def _(): sword('M28 74L88 12',.0,5.6); sword('M72 74L12 12',.16,5.6)
@icon('up_Armor',STEEL,RB,.4)
def _():
    P('M26 16C34 26 42 28 50 28C58 28 66 26 74 16L84 22C82 34 78 40 78 50C78 66 72 80 50 92C28 80 22 66 22 50C22 40 18 34 16 22Z',dsteel(),0,.08,.09,res=4)
    for mi in (False,True):
        for i in range(3): P('M62 20C76 10 92 16 97 32C90 40 78 42 70 38Z',steel(),.14+.05*(2-i),.03,.04,at=(50-i*.5,50+i*9),mir=mi,s=1-.03*i)
        T('M69 38C78 42 90 40 97 32',gold(),(1.4,1.4),.33,mir=mi)
    T('M50 30L50 90',steel(),(3,3.6,1.4),.12,n=8); T('M27 64C36 70 44 72 50 78C56 72 64 70 73 64',steel(),(2.2,2.6,2.2),.12); T('M27 18C36 29 44 32 50 32C56 32 64 29 73 18',gold(),(2.2,2.2),.17); P('M50 40L56 50L50 60L44 50Z',glow('#5aa8ff',1.6),.18,.02,.03)
@icon('up_RacialHuman',BLUE,RG,.5)
def _(): shield((24,48),.62,-9,-.2,emb=False); shield((76,48),.62,9,-.2,emb=False); shield((50,53),.88,0,0)
@icon('up_RacialOrc',('#a81c10','#160403'),RR,.9)
def _(): 
    for i,x in enumerate((20,36,64,80)): flame(x,40-(i in(1,2))*10,.5,-.4,.7)
    skull(bone(),(50,52),.86,0,glow('#ff3010',3.4,1,'#ffd060'),False)
    for mi in (False,True): T('M64 78C80 78 88 58 82 38',bone(),(6,5,0),.1,mir=mi); T('M66 24C82 20 90 10 88 0',iron(),(6,4,0),0,mir=mi)
@icon('up_Racial',GOLD,RB,.6)
def _():
    T('M50 96L50 6',wood(),(2.4,2.4),-.02,n=5); T('M16 16L84 16',wood(),(2.4,2.4),0,n=5); Sph((50,6),4,gold()); P('M20 18L80 18L80 74L65 66L50 82L35 66L20 74Z',cloth('#6a2028'),0,.03,.03); P('M50 26L56 42L72 44L60 54L64 70L50 61L36 70L40 54L28 44L44 42Z',gold(),.08,.03,.03)
@icon('up_HeroItem',GOLD,RG,.6)
def _():
    P('M10 50L90 50L86 90L14 90Z',wood(),0,.2,.03,res=1); P('M8 50C8 24 24 14 50 14C76 14 92 24 92 50Z',wood(),-.05,.2,.04,tilt=(-18,0),res=1); P('M16 50C18 40 30 36 50 36C70 36 82 40 84 50Z',glow('#ffc040',2.2,1,'#fff0b0'),.17,.01,.01)
    for x in (24,76): T(f'M{x} 52L{x+(1 if x<50 else -1)} 90',gold(),(3.6,3.6),.22,n=4)
    T('M10 52L90 52',gold(),(3,3),.24,n=4); T('M14 89L86 89',gold(),(2.6,2.6),.2,n=4); P('M40 46L60 46L60 64L50 70L40 64Z',gold(),.3,.03,.03); Sph((50,56),3,mat('#1a0f08'),.36,(1,1,.5))
@icon('up_Hero',BLUE,RG,.6)
def _():
    P('M50 14C70 14 80 30 80 50L80 74L64 92L62 62L54 54L54 40L46 40L46 54L38 62L36 92L20 74L20 50C20 30 30 14 50 14Z',steel(),0,.12,.09,res=5); Sph((50,56),25,mat('#07080c',0,.9),-.2,(1,1.2,.4)); T('M50 12L50 40',gold(),(3,3),.22,n=6)
    wing(gold(),77,48,5,98,30,32,18,3.8,.12,curl=12,arm=(6,14)); wing(gold(),77,48,5,98,30,32,18,3.8,.12,True,curl=12,arm=(6,14)); T('M20 52C24 40 36 38 46 41',gold(),(1.8,1.8),.22); T('M80 52C76 40 64 38 54 41',gold(),(1.8,1.8),.22)
@icon('gold',GOLD,RG,.6)
def _():
    for x,y,z in ((36,70,0),(66,72,.05),(50,44,.2)):
        o=Tor((x,y),23,3.4,gold(),z); Sph((x,y),23,mat('#d89a34',1,.35),z-.03,(1,1,.16)); P('M50 34L56 46L68 50L56 54L50 66L44 54L32 50L44 46Z',gold(),z+.09,.02,.02,at=(x,y),s=.62)
@icon('item_1',RED,RG,.6)
def _(): sword('M24 78L84 14',0,8,guard=15); B('M28 74L78 20',glow('#ff7a20',2.2),(1.2,1.6,0),.03,.075)
@icon('item_2',GREEN,RG,.7)
def _(): o=Tor((50,60),27,5.4,gold(),0,tilt=(20,14)); P('M36 26L64 26L72 38L50 58L28 38Z',mat('#28b860',.1,.06,bump=.02,col2='#107038'),.25,.05,.09,res=1); T('M27 38L50 58L73 38',gold(),(2.6,2.6),.26,n=12); P('M42 30L58 30L62 38L50 38Z',glow('#c0ffd8',1.2),.42,.005,.005)
@icon('item_3',STEEL,RO,.4)
def _():
    P('M34 8L66 10L66 52C76 60 92 62 94 76L94 84L30 84L30 60Z',leather(),0,.14,.09,res=5); T('M30 87L94 87',dsteel(),(3.4,3.4),.02,n=5); P('M38 14L62 15L61 48L50 56L37 48Z',steel(),.22,.03,.04); P('M64 60C78 62 88 66 91 76L70 78Z',steel(),.2,.03,.04)
    for y in (26,40): T(f'M32 {y}L68 {y+1}',gold(),(2.2,2.2),.27,n=5)
    wing(steel(),68,44,5,60,0,30,18,4,.1,True,curl=12,arm=(4,14))
@icon('item_4',VIO,RG,.9)
def _(): T('M14 6C20 44 40 52 50 54C60 52 80 44 86 6',gold(),(1.8,2,1.8),0,n=40); P('M50 42L70 54L74 74L50 96L26 74L30 54Z',gold(),.05,.06,.06); P('M50 52L62 60L65 73L50 87L35 73L38 60Z',mat('#8a40e8',.1,.05,bump=.02,col2='#4a18a0'),.17,.03,.07,res=1); Sph((50,68),4,glow('#e0b0ff',2.6),.28); [Sph((x,y),3,gold(),.1) for x,y in ((28,52),(72,52))]
@icon('item_5',BLUE,RO,.5)
def _():
    T('M50 96L50 30',wood(),(3,3),0,n=6); P('M22 14L78 14L82 22L82 44L78 50L22 50L18 44L18 22Z',steel(),.04,.24,.06,res=2); [T(f'M{x} 12L{x} 52',gold(),(3,3),.3,n=5) for x in (32,68)]; P('M50 20L55 29L64 32L55 35L50 44L45 35L36 32L45 29Z',glow('#6ab8ff',2.4),.35,.01,.02); Sph((50,96),4.4,gold(),0)
@icon('item_6',GOLD,RR,.7)
def _():
    P('M12 34L30 54L38 22L50 50L62 22L70 54L88 34L80 78L20 78Z',gold(),0,.08,.06); T('M18 80L82 80',gold(),(5.4,5.4),.05,n=5); 
    for x,y in ((12,32),(38,20),(62,20),(88,32)): Sph((x,y),4.2,gold(),.03)
    for x,c in ((30,'#c02028'),(50,'#2a60e0'),(70,'#c02028')): Sph((x,80),4.6,mat(c,.1,.06,bump=.02),.14,(1,1,.6)); 
    Sph((50,60),5,mat('#c02028',.1,.06,bump=.02),.12)
@icon('passiv',STEEL,RG)
def _(): Tor((50,50),30,5,gold(),0)
def emblem_h():
    wing(steel(),55,57,8,76,-62,36,25,4.8,0); wing(steel(),55,57,8,76,-62,36,25,4.8,0,True)
    for i in range(5): B([(50,66),(50+(i-2)*6,80),(50+(i-2)*9,96-abs(i-2)*3)],steel(),(2,4,0),.06,.03)
    P('M50 34C58 38 61 48 59 58C58 68 54 74 50 80C46 74 42 68 41 58C39 48 42 38 50 34Z',steel(),.16,.05,.07,res=4); P('M43 32C42 21 52 18 58 23L70 32L59 32C57 40 45 42 43 32Z',steel(),.26,.06,.05); B('M58 24L71 33L59 31',gold(),(2.6,2.4,0),.05,.38,n=10); Sph((54,27),1.7,mat('#0a0a0c'),.4)
def emblem_o():
    D='M86 88C62 82 22 62 15 6'
    for mi in (False,True):
        zz=.26 if mi else 0; T(D,bone(),(10,9.6,7.4,0),zz,n=44,mir=mi)
        for t in (.03,.12): p=path(D,60); k=int(t*59)+1; q=p[k]; g=p[k+1]-p[k-1]; T([tuple(q-g*.7),tuple(q+g*.7)],iron(),(11.4,11.4),zz,n=4,mir=mi)
    for i in range(4): T(f'M{38+i*2.2} {60+i*6}L{62-i*2.2} {62+i*6}',leather(),(3,3.2,3),.52,n=6)
    P('M50 58L57 70L50 86L43 70Z',iron(),.66,.03,.03)
EMB={'emblem_Human':(emblem_h,RB),'emblem_Orc':(emblem_o,RO)}
if __name__=='__main__':
    sel=[a for a in sys.argv[1:] if not a.startswith('-')]
    try: import icons_extra; icons_extra.add(I,EMB,icon)
    except ImportError: pass
    for i,(n,(f,bg,rim,halo)) in enumerate(I.items()):
        if sel and not any(n.startswith(s) for s in sel): continue
        try: setup(rim); f(); finish(n,*bg,OUT,i+1,halo)
        except Exception as e: import traceback; traceback.print_exc(); print('FEHLER',n)
    for n,(f,rim) in EMB.items():
        if sel and not any(n.startswith(s) for s in sel): continue
        setup(rim); f(); finish(n,'#000000','#000000',OUT,1,.5,True,256)
