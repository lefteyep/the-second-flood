# Grundfarbe je Volk und Aufbau je Symbol. Kästen (box) sind Punkte im Quellblatt, gr/pos als Anteil des Symbols, win in Grad.
GRUND=dict(stahl=(30,50,92),gold=(92,66,24),blitz=(24,58,110),rot=(96,24,14),glut=(104,44,12),asche=(66,46,36),lila=(66,34,88),grau=(60,60,68),meer=(10,84,82),bernstein=(112,58,16),duene=(96,68,26),neutral=(56,54,58),gruen=(20,74,44))
B=(120,185,255);G=(255,196,80);O=(255,120,30);RO=(255,50,24);M=(110,235,225);L=(190,120,255);S=(225,232,240)
H={k:(420*(k%3)-0,418*(k//3),420*(k%3)+414,418*(k//3)+418) for k in range(9)}   # hiebe.png, funken.png: 3x3
BL={0:(40,60,430,1440),1:(450,60,900,1440),2:(900,60,1340,1440)}
def hieb(k,f,**a):return dict(fx='hiebe',box=H[k],farbe=f,**a)
def funke(k,f,**a):return dict(fx='funken',box=H[k],farbe=f,**a)
AXT=dict(q='gorrak',box=(1488,8,1671,440));ORCAXT=dict(q='orc',box=(1425,85,1640,440));SCHWERT=dict(q='yrsa',box=(1185,70,1305,860));SPITZE=dict(q='yrsa',box=(1185,70,1305,480))
HAMMER=dict(q='tamrin',box=(1300,225,1480,620));RHAMMER=dict(q='raukb',box=(1330,430,1774,810));KUGEL=dict(q='hekka',box=(5,332,122,502));ANKER=dict(q='bram',box=(1395,195,1672,770))
HARP=dict(q='harp',box=(10,255,560,400));TAXT=dict(q='tarek',box=(1395,60,1600,420));TSCHILD=dict(q='crab',box=(1350,240,1585,730))

WAPPEN=dict(q='wappenh',art='alpha');SPEER=dict(q='nara',box=(730,20,860,260));OCHSE=dict(q='zelt',box=(1395,500,1640,790));OCHSE2=dict(q='zelt',box=(715,385,985,660))
def rock(k,**a):return dict(q='erdspalter',art='magenta',box=(512*(k%4),512*(k//4),512*(k%4)+512,512*(k//4)+512),**a)
def stein(k,**a):return dict(q='steine',art='magenta',box=(320*(k%4),320*(k//4),320*(k%4)+320,320*(k//4)+320),**a)
def feder(k,**a):return dict(q='federn',art='magenta',box=(480*(k%4),480*(k//4),480*(k%4)+480,480*(k//4)+480),**a)
def staub(k,**a):return dict(fx='staub',box=(576*(k%4),576*(k//4),576*(k%4)+576,576*(k//4)+576),**a)
def ring(f,**a):return dict(fx='wirbel',box=(0,0,960,960),farbe=f,**a)
def spalt(k,**a):return dict(q='krater',box=(627*(k%2),627*(k//2),627*(k%2)+627,627*(k//2)+627),**a)
R={
# ---- Steelcrown
'HE_Captain_Q':('stahl',[hieb(4,B,gr=1.15,pos=(.56,.52),win=-20,st=.8),dict(WAPPEN,gr=.86,pos=(.45,.5),win=-14,schein=B),funke(8,G,gr=.62,pos=(.8,.36),win=150,st=.95)]),
'HE_Captain_W':('stahl',[dict(q='ritter',box=(1290,8,1655,330),gr=1.25,pos=(.66,.52),win=6,schein=B,hell=1.75,kon=.9)]),
'HE_Captain_E':('stahl',[dict(q='yrsa',box=(95,125,405,460),gr=1.18,pos=(.5,.52),schein=B)]),
'HE_StormMage_W':('blitz',[dict(fx='blitz',box=BL[1],gr=1.6,pos=(.36,.62),win=-38),dict(fx='blitz',box=BL[2],gr=1.25,pos=(.72,.4),win=34,st=.9)]),
'HE_StormMage_R':('blitz',[ring(B,gr=1.25,pos=(.5,.02),st=.9),dict(fx='blitz',box=BL[1],gr=1.02,pos=(.5,.56)),dict(fx='blitz',box=BL[0],gr=.85,pos=(.2,.54),st=.85),dict(fx='blitz',box=BL[2],gr=.85,pos=(.8,.54),st=.85)]),
'HE_StormMage_E':('blitz',[dict(q='orvell',box=(1340,0,1435,260),art='grau',gr=1.12,pos=(.46,.6),win=-24,schein=B),funke(4,B,gr=.55,pos=(.58,.34),st=.9)]),
'HE_WarPriest_Q':('gold',[dict(fx='fluegel',gr=1.08,pos=(.52,.5),st=1.2)]),
'HE_WarPriest_W':('gold',[dict(HAMMER,gr=1.1,pos=(.5,.5),win=40,schein=G),funke(4,G,gr=.9,pos=(.2,.36),st=.95)]),
'HE_WarPriest_R':('gold',[ring(G,gr=1.12,st=.95),dict(q='yrsa',box=(1420,20,1575,205),gr=.62,pos=(.5,.5),schein=G)]),
# ---- Greentusk
'HE_Warlord_Q':('glut',[hieb(3,O,gr=1.15,pos=(.5,.5)),dict(AXT,gr=1.0,pos=(.56,.5),win=-32,schein=O)]),
'HE_Warlord_W':('glut',[dict(q='gorrakk',box=(20,10,560,890),art='grau',gr=1.55,pos=(.52,.4),schein=O)]),
'HE_Warlord_E':('glut',[dict(q='orc',box=(5,100,330,420),gr=1.5,pos=(.66,.6),schein=O),funke(6,O,gr=.55,pos=(.3,.2),st=.9)]),
'HE_Warlord_R':('glut',[funke(4,O,gr=1.2,pos=(.5,.62),st=.7),rock(1,gr=.95,pos=(.18,.58),sp=1),rock(3,gr=.95,pos=(.84,.58)),rock(2,gr=1.05,pos=(.5,.52)),rock(4,gr=1.15,pos=(.5,.8))]),
'HE_BladeDancer_Q':('rot',[hieb(1,RO,gr=1.15,pos=(.5,.55),st=.95),dict(q='shezra',box=(1385,30,1500,840),gr=1.3,pos=(.52,.62),win=-38,schein=RO)]),
'HE_BladeDancer_W':('rot',[dict(fx='hiebe',box=H[2],farbe=RO,gr=.9,pos=(.78,.45),st=.8),dict(fx='hiebe',box=H[2],farbe=RO,gr=.9,pos=(.22,.45),sp=1,st=.8),dict(q='shezra',box=(110,195,315,430),gr=1.05,pos=(.5,.53),schein=RO)]),
'HE_BladeDancer_E':('rot',[dict(q='shezra',box=(1500,75,1650,480),gr=1.2,pos=(.5,.55),win=24,schein=RO),hieb(8,RO,gr=.8,pos=(.4,.6),st=.85)]),
'HE_BladeDancer_R':('rot',[hieb(0,RO,gr=.85,pos=(.3,.3)),hieb(4,RO,gr=.85,pos=(.7,.72)),hieb(6,RO,gr=1.05,pos=(.5,.5)),hieb(5,RO,gr=1.05,pos=(.5,.5)),hieb(8,RO,gr=.7,pos=(.76,.3),win=80)]),
'HE_Shaman_Q':('glut',[dict(q='urmok',box=(1445,95,1650,480),gr=1.12,pos=(.5,.62),schein=O),funke(1,O,gr=.75,pos=(.5,.24),st=.9),staub(3,gr=.6,pos=(.5,.1),st=.35)]),
'HE_Shaman_E':('asche',[dict(fx='adler',box=(40,20,900,940),gr=1.08,pos=(.5,.5),st=1.25,farbe=(170,150,255))]),
'HE_Shaman_R':('glut',[dict(q='urmok',box=(1080,120,1400,370),gr=1.25,pos=(.5,.78),schein=O),funke(4,O,gr=.95,pos=(.5,.36),st=.8),funke(1,O,gr=.6,pos=(.24,.26),st=.8),funke(7,O,gr=.6,pos=(.78,.24),st=.8),staub(3,gr=.9,pos=(.5,.14),st=.4)]),
# ---- Nightsworn
'HE_GraveKing_Q':('lila',[funke(4,L,gr=1.1,pos=(.5,.75),st=.75),dict(q='untote',art='magenta',box=(1640,30,1950,500),gr=.98,pos=(.52,.46),win=16,schein=L),stein(2,gr=.3,pos=(.17,.68),farbe=(120,110,130)),stein(7,gr=.32,pos=(.8,.82),farbe=(120,110,130))]),
'HE_GraveKing_E':('lila',[dict(q='untote',art='magenta',box=(590,40,950,500),gr=.95,pos=(.5,.56),schein=(255,190,110)),dict(fx='geist',box=(1100,60,2000,560),gr=.01,pos=(-1,-1))]),
'HE_GraveKing_R':('lila',[dict(fx='geist',box=(80,140,960,880),gr=1.1,pos=(.5,.52),st=1.35)]),
'HE_Gaoler_Q':('lila',[hieb(5,L,gr=1.1,pos=(.5,.5),st=.6),dict(q='untote',art='magenta',box=(1180,520,1360,1000),gr=1.18,pos=(.5,.48),win=-38,schein=L)]),
'HE_Gaoler_W':('lila',[dict(q='untote',art='magenta',box=(1690,520,1890,1000),gr=1.12,pos=(.48,.46),win=22,schein=L)]),
'HE_Gaoler_E':('lila',[dict(q='henker',box=(10,45,190,262),gr=1.12,pos=(.5,.5),schein=(120,190,70)),funke(7,(140,230,80),gr=.5,pos=(.25,.5),st=.7)]),
'HE_Gaoler_R':('lila',[dict(q='untote',art='magenta',box=(1160,40,1410,500),gr=.98,pos=(.5,.44),win=-8,schein=L),stein(1,gr=.42,pos=(.22,.86),farbe=(110,95,110)),stein(8,gr=.45,pos=(.76,.88),farbe=(110,95,110)),stein(14,gr=.3,pos=(.48,.92),farbe=(110,95,110))]),
'HE_Mourner_Q':('lila',[dict(fx='geist',box=(1300,60,1840,620),gr=1.12,pos=(.5,.52),st=1.35)]),
'HE_Mourner_W':('lila',[dict(q='selka',box=(1330,85,1500,290),gr=.8,pos=(.5,.44),schein=L,hell=.85),staub(3,gr=1.2,pos=(.3,.72),farbe=(170,140,215),st=.75),staub(4,gr=1.1,pos=(.78,.68),farbe=(170,140,215),st=.7),staub(3,gr=1.0,pos=(.6,.88),farbe=(150,125,200),st=.7)]),
'HE_Mourner_E':('lila',[dict(q='selka',box=(1145,520,1262,750),gr=1.0,pos=(.5,.52),win=14,schein=L)]),
# ---- Tideshell
'HE_Iva_Q':('meer',[dict(HARP,gr=1.3,pos=(.56,.44),win=-45,sp=1,schein=M),funke(6,M,gr=.5,pos=(.74,.2),win=135,st=.8)]),
'HE_Iva_W':('meer',[hieb(4,M,gr=1.2,pos=(.5,.5)),dict(q='harp',box=(310,590,1270,725),gr=1.15,pos=(.5,.46),win=-28,sp=1,schein=M)]),
'HE_Iva_E':('meer',[dict(q='volkt',box=(420,470,800,850),art='bild',gr=1.0,hell=1.0)]),
'HE_Iva_R':('meer',[dict(q='volkt',box=(940,760,1240,1060),art='bild',gr=1.0,kon=.9,hell=.95,sp=1),hieb(4,M,gr=1.1,pos=(.5,.62),st=.75),dict(HARP,gr=1.3,pos=(.42,.56),win=-215,schein=M)]),
'HE_Anchor_Q':('meer',[hieb(0,M,gr=1.0,pos=(.6,.42),st=.75),dict(ANKER,gr=1.08,pos=(.48,.52),win=26,schein=M)]),
'HE_Anchor_W':('meer',[dict(q='bram',box=(700,190,1010,470),gr=1.2,pos=(.5,.5),schein=M)]),
'HE_Anchor_E':('meer',[dict(q='bram',box=(1050,190,1390,520),gr=1.15,pos=(.5,.53),schein=M)]),
'HE_Anchor_R':('meer',[ring(M,gr=1.2),dict(ANKER,gr=.82,pos=(.5,.52),schein=M)]),
# ---- Bronzehorn
'HE_Tarek_Q':('bernstein',[hieb(3,O,gr=1.15,pos=(.48,.5),st=.9),dict(TAXT,gr=1.08,pos=(.55,.54),win=-24,schein=G)]),
'HE_Tarek_W':('bernstein',[funke(4,O,gr=1.2,pos=(.5,.7),st=.5),dict(OCHSE2,gr=1.05,pos=(.5,.52),schein=O)]),
'HE_Tarek_E':('bernstein',[dict(q='tarek',box=(1045,95,1400,480),gr=1.2,pos=(.5,.55),schein=G)]),
'HE_Tarek_R':('bernstein',[spalt(1,gr=1.35,pos=(.5,.72),farbe=(150,110,80)),funke(4,O,gr=1.0,pos=(.5,.74),st=.9),dict(TAXT,gr=1.0,pos=(.5,.38),win=180,sp=1,schein=O)]),
'HE_Nara_Q':('bernstein',[dict(q='bschl',box=(330,400,1050,860),art='bild',gr=1.62,pos=(.47,.5))]),
'HE_Nara_W':('bernstein',[funke(6,G,gr=.95,pos=(.5,.5),st=.6,sp=0),dict(q='tarek',box=(1595,75,1645,420),gr=1.3,pos=(.42,.6),win=-45,schein=G),funke(4,G,gr=.6,pos=(.8,.2),st=.9)]),
'HE_Nara_E':('bernstein',[dict(q='nara',box=(690,430,1000,830),gr=1.15,pos=(.5,.58),schein=G)]),
'HE_Nara_R':('bernstein',[spalt(2,gr=1.35,pos=(.5,.8),farbe=(150,110,80)),dict(q='zelt',box=(150,500,440,868),gr=1.45,pos=(.52,.22),schein=O),staub(3,gr=.8,pos=(.12,.84),st=.5),staub(3,gr=.8,pos=(.88,.84),st=.5,sp=1),funke(4,O,gr=.75,pos=(.42,.86),st=.85)]),
# ---- Dunefang
'HE_Rauk_Q':('duene',[dict(q='raukfrei',art='alpha',box=(460,115,720,330),gr=1.3,pos=(.56,.56),schein=G)]),
'HE_Rauk_W':('duene',[dict(q='raukfrei',art='alpha',box=(545,185,790,400),gr=1.25,pos=(.5,.52),schein=G,sp=1),funke(8,G,gr=.7,pos=(.8,.4),win=150,st=.8)]),
'HE_Rauk_E':('rot',[dict(q='rauk',art='bild',box=(560,60,800,300),gr=1.0,kon=.7,hell=.95)]),
'HE_Rauk_R':('duene',[spalt(0,gr=1.4,pos=(.5,.8),farbe=(160,130,90)),funke(4,G,gr=1.0,pos=(.55,.86),st=.85),dict(q='raukfrei',art='alpha',box=(1335,530,1640,805),gr=1.12,pos=(.54,.46),schein=O)]),
'HE_Hekka_Q':('duene',[hieb(7,G,gr=.95,pos=(.36,.62),win=-30,st=.7),dict(KUGEL,gr=1.1,pos=(.56,.46),win=32,schein=O)]),
'HE_Hekka_W':('duene',[hieb(3,O,gr=1.15,pos=(.5,.5),st=.95),dict(KUGEL,gr=.85,pos=(.58,.5),win=-40,schein=O)]),
'HE_Hekka_E':('duene',[dict(q='hekka',box=(110,150,320,400),gr=1.15,pos=(.5,.54),schein=G)]),
'HE_Hekka_R':('duene',[ring((230,170,90),gr=1.25,st=.9),spalt(0,gr=.95,pos=(.5,.7),farbe=(160,130,90)),dict(KUGEL,gr=.85,pos=(.5,.42),schein=O)]),
# ---- Volksbefehle
'cmd_flut':('meer',[dict(q='volkt',box=(930,770,1250,1090),art='bild',gr=1.0,kon=.9,hell=1.25)]),
'cmd_wall':('meer',[dict(TSCHILD,gr=.88,pos=(.2,.5),hell=.7),dict(TSCHILD,gr=.88,pos=(.8,.5),hell=.7),dict(TSCHILD,gr=1.02,pos=(.5,.53),schein=M)]),
'cmd_lager':('bernstein',[dict(q='bkas',box=(20,395,400,790),gr=1.1,pos=(.52,.5),schein=G)]),
'cmd_stampede':('bernstein',[staub(3,gr=1.0,pos=(.2,.75),st=.55),dict(q='zelt',box=(10,350,400,860),gr=1.35,pos=(.62,.56),schein=O),staub(2,gr=.9,pos=(.5,.88),st=.5)]),
'cmd_beute':('duene',[dict(q='mast',box=(800,160,1125,640),gr=1.12,pos=(.5,.52),schein=G)]),
# ---- Gegenstände
'item_1':('stahl',[dict(SPITZE,gr=1.45,pos=(.6,.4),win=135,schein=B),funke(4,B,gr=.45,pos=(.72,.27),st=.7)]),
'item_3':('blitz',[dict(fx='blitz',box=BL[2],gr=1.1,pos=(.28,.45),st=.7),dict(q='yrsa',box=(505,630,690,925),gr=.98,pos=(.52,.53),schein=B),funke(4,B,gr=.45,pos=(.3,.8),st=.8)]),
'item_5':('blitz',[dict(fx='blitz',box=BL[1],gr=1.4,pos=(.5,.4),win=30,st=.85),dict(q='rune',box=(1345,375,1450,810),gr=1.1,pos=(.5,.52),win=35,schein=B)]),
'item_6':('gold',[dict(fx='silentwing-licht',box=(180,700,820,1150),farbe=(255,205,110),gr=1.05,pos=(.5,.5),st=1.3)]),
# ---- Kaserne
'up_Weapon':('neutral',[dict(SPITZE,gr=1.45,pos=(.36,.4),win=-135,schein=S),dict(q='orc',box=(1425,85,1640,430),gr=1.05,pos=(.55,.52),win=-34,sp=1,schein=S)]),
'up_Armor':('neutral',[dict(q='yrsa',box=(730,120,1110,410),gr=1.4,pos=(.5,.56),schein=S)]),
'up_Hero':('gold',[dict(q='ritter',box=(185,5,325,150),gr=1.12,pos=(.5,.56),schein=G)]),
'up_Tier':('neutral',[dict(q='hkas',box=(1500,20,2680,1230),art='bild',gr=1.0,kon=.8,hell=1.05)]),
'up_RacialHuman':('stahl',[dict(q='bschl',box=(1200,440,1640,860),art='bild',gr=1.0)]),
'up_RacialOrc':('rot',[dict(fx='adler',box=(1000,20,1880,940),gr=1.08,st=1.25,farbe=(255,80,40))]),
'up_RacialTideshell':('meer',[dict(TSCHILD,gr=1.05,pos=(.5,.5),win=8,schein=M)]),
'up_RacialBronzehorn':('bernstein',[dict(q='zelt',box=(40,360,360,700),gr=1.15,pos=(.5,.52),schein=G)]),
'up_RacialDunefang':('duene',[dict(q='hyaene',box=(0,230,260,570),gr=1.2,pos=(.53,.52),schein=G)]),
'item_4':('blitz',[dict(q='KAUF_Gegenstand',art='alpha',box=(14,8,146,156),gr=.98,pos=(.5,.5),schein=B)]),
'up_HeroItem':('neutral',[dict(q='KAUF_Gegenstand',art='alpha',box=(14,8,146,156),gr=.98,pos=(.5,.5),schein=G)]),
'up_TierHuman':('neutral',[dict(q='hkas',box=(1500,20,2680,1230),art='bild',gr=1.0,kon=.8,hell=1.05)]),
'up_TierOrc':('rot',[dict(q='okas',box=(1095,0,1640,490),gr=1.1,pos=(.5,.53),schein=O)]),
'up_TierElf':('gruen',[dict(q='ekas',box=(645,20,1095,865),gr=1.12,pos=(.5,.56),schein=(200,225,215))]),
'up_TierUndead':('lila',[dict(q='nkas',box=(10,140,820,990),gr=1.08,pos=(.5,.5),schein=L,hell=1.15)]),
'up_TierBronzehorn':('bernstein',[dict(q='bkas',box=(870,30,1645,840),gr=1.1,pos=(.5,.53),schein=G)]),
'up_TierTideshell':('meer',[dict(q='tkas',box=(880,15,1310,445),art='bild',gr=1.0,kon=.6)]),
'up_TierDunefang':('duene',[dict(q='dkas',box=(1090,5,1530,435),gr=1.1,pos=(.5,.52),schein=G)]),
'emblem_Bronzehorn':(None,[dict(q='zelt',box=(1392,540,1644,765),gr=.98,oval=1)]),
'emblem_Tideshell':(None,[dict(TSCHILD,gr=.98)]),
'emblem_Dunefang':(None,[dict(KUGEL,gr=.98)]),
'emblem_Orc':(None,[dict(q='wappeno',art='alpha',gr=1.0,kon=0)]),
}
R['up_Armor']=('neutral',[dict(q='yrsa',box=(730,120,1110,410),gr=1.2,pos=(.5,.5),schein=S)])
