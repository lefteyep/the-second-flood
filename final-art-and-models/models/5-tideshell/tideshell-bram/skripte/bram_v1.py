"""Bram Holdfast (Tideshell): Oberkörper, Helm, Bart und Anker nach 37-hero-bram-armour.png, Beine, Schurz und Rücken nach tideshell-bram-modellblatt-b.png, KORREKTUREN-3D.md. Aufruf: bram.py [schnell] [spiel] [ohneao]
Zahlen sind Bildpunkte des Blatts: lat = nach links von ihm, fwd = nach vorn, y = Höhe im Bild (Boden 856, Helmspitze 96 = 2,20 m)."""
import sys, os, math, copy; HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from tmann import *; import rigs_tide as rigs
SCHNELL = 'schnell' in sys.argv; B = Blatt('/root/w/b/tideshell-bram-modellblatt-b.png', 200, 560, 855, 856, .0029); B.rueck_echt = True; m = B.m; W = B.welt; RIG = rigs.bram(); G = Figur(B, 'Bram', rigs.namen(RIG), 4096 if not SCHNELL else 2048); H = Held(B, G); add = H.add
def kopie(**k): c = copy.copy(B); c.bild = B.bild.copy(); c.cache = {}; [setattr(c, a, v) for a, v in k.items()]; return c
BT = kopie(); BL = copy.copy(B); BL.cf = 168; BL.cache = {}      # BT: nur Tuch, Verdeckendes entfernt; BL: im Bild stehen die Beine weiter links als der Rumpf
wegmalen(BT, [[(748, 218), (778, 203), (806, 214), (960, 436), (955, 458), (925, 450), (850, 350)]], (888, 292, 948, 350)); wegmalen(BT, [[(196, 455), (372, 455), (372, 592), (205, 594), (188, 560), (196, 500)]], (150, 480, 195, 560))
TUCH = (888, 292, 948, 350); EIS = lambda s, st=.9, **k: dict(male_mit(eisentex(s, **k), st), rel=.12); teal = dict(team=1., farbe_=0)
# ---- Rumpf
TW = [(190, 38), (205, 70), (225, 86), (250, 92), (300, 92), (345, 90), (400, 88), (445, 86), (470, 86), (520, 88), (600, 90)]; TV = [(190, 14), (215, 36), (240, 54), (280, 70), (320, 77), (365, 79), (400, 77), (430, 71), (463, 66), (520, 62), (600, 60)]; TH = [(190, -34), (215, -52), (240, -64), (300, -72), (400, -66), (450, -58), (520, -58), (600, -60)]
def rumpf(a, y, ab=0., n=2.5): c, s = np.cos(a), np.sin(a); e = 2/n; v, h, w = ip(y, TV)+ab, ip(y, TH)-ab, ip(y, TW)+ab; return W(w*np.sign(s)*np.abs(s)**e, (v+h)/2+(v-h)/2*np.sign(c)*np.abs(c)**e, y)
def vorne(lat, y, ab=0., n=2.5): v, h, w = ip(y, TV)+ab, ip(y, TH)-ab, ip(y, TW)+ab; return (v+h)/2+(v-h)/2*np.clip(1-np.abs(lat/w)**n, 0, 1)**(1/n)
def g_rumpf(P): y = B.pix(P)[2]; b = sm(y, 385, 325); c = sm(y, 455, 405); return {'chest': b, 'spine': (1-b)*c, 'hips': (1-b)*(1-c)}
def nieten_auf(p, n, ix, r, gew, hoch=2.4):
    for i in ix: q = gew(p[i][None, None]); H.niete(p[i]+n[i]*hoch*m, n[i], r, {k: float(np.ravel(v)[0]) for k, v in q.items()})
def band(nm, p, n, br, gew, seed=1, dick=2.8, alle=None, r=1.9, zu=False):      # Eisenband mit Nieten
    t = H.riemen(nm, p, n, br, dick, gew, art='silber', kante=False, **EIS(seed, .7)); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()/m; k = max(2, int(round(L/(alle or 17)))); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; ix = [np.abs(s-s[-1]*(j+.5)/k).argmin() for j in range(k)]; nieten_auf(p, n, ix, r, gew, dick-.3); return t
def schale(nm, P, gew, seed, st=1.5, dick=3.2, seite=None, ref=None): return H.platte(nm, P, {}, gew, dick=dick, seite=seite, ref=ref, wulst=0., **dict(male_mit(schuppen(seed), st), rel=.10, dicht=1.25, ton=None) if False else dict(male_mit(schuppen(seed), st), rel=.10, dicht=1.25))
def koerper():
    a = np.linspace(-np.pi, np.pi, 200)+np.pi; y = np.linspace(190, 590, 150)[:, None]; add('rumpf', rumpf(np.broadcast_to(a, (150, 200)), y, -1.), {}, 'leder', g_rumpf, farbe=(.115, .10, .09), dicht=.35)
    a = np.linspace(-np.pi, np.pi, 300)+np.pi; v = np.linspace(236, 432, 130)[:, None]; H.kette('hemd', rumpf(np.broadcast_to(a, (130, 300)), v, .6), g_rumpf, ring=6.2, dicht=.9)
    a0 = 1.30; u = np.linspace(-a0, a0, 230)      # Vorderseite in drei Lagen wie im Bild: Brust, Bauch, Hüfte
    def zeile(y, ab): return rumpf(u, y+0*u, ab), un(normal(np.stack([rumpf(u, y-6+0*u, ab), rumpf(u, y+0*u, ab), rumpf(u, y+6+0*u, ab)]))[1])*sg_
    sg_ = 1; t = normal(np.stack([rumpf(u, 300+0*u), rumpf(u, 306+0*u)]))[0, 115, 0]; sg_ = 1 if t > 0 else -1
    for nm, y0, y1, ab, seed in (('brust', 226, 322, 5.2, 5), ('bauch', 318, 376, 4.4, 7), ('huefte', 372, 428, 5.0, 11)):
        v = np.linspace(0, 1, 110 if nm == 'brust' else 70)[:, None]; oben = y0+(26*np.exp(-(u/.62)**2) if nm == 'brust' else 0*u); schale(nm, rumpf(np.broadcast_to(u, (len(v), 230)), oben+(y1-oben)*v, ab), g_rumpf, seed, seite=sg_)
        if nm == 'brust': p = rumpf(u, oben+4, ab+.4); n = un(p-rumpf(u*.9, oben+14, ab-22)); band('band_hals', p, n, 9, g_rumpf, 3)
        for y in ((y1-4,) if nm != 'huefte' else (y1-5,)): p, n = zeile(y, ab+.6); band('band_'+nm, p, n, 10, g_rumpf, seed)
    for sd, g in (('L', 1), ('R', -1)): y = np.linspace(240, 428, 90); p = rumpf(g*a0*.985+0*y, y, 6.); n = un(p-W(0*y, 0*y, y)); band('kante'+sd, p, n, 12, g_rumpf, 13+g, alle=20)
    # Riss in der Brustplatte mit zwei Klammern
    q = np.array([(16, 254), (12, 262), (13, 269), (4, 279), (5, 285), (-6, 296), (-7, 303), (-19, 316)], float); p = W(q[:, 0], vorne(q[:, 0], q[:, 1], 5.4), q[:, 1]); n = np.array([1., 0, .05]); add('riss', rohr(np.stack([np.interp(np.linspace(0, 7, 80), np.arange(8), p[:, i]) for i in range(3)], -1), .9*m, 8), {}, 'leder', g_rumpf, ref=np.stack([np.interp(np.linspace(0, 7, 80), np.arange(8), p[:, i]) for i in range(3)], -1)[:, None], farbe=(.10, .07, .05), dicht=1.)
    for j, i in enumerate((2, 5)): w = np.linspace(-1, 1, 20)[:, None]; pk = p[i]+np.array([0, .9, -.42])*w*8*m+n*(3.*np.clip(1-w**8, 0, 1)-.4)*m; add(f'klammer{j}', rohr(pk, 1.9*m, 10), {}, 'silber', g_rumpf, ref=pk[:, None], farbe=(.27, .245, .23), dicht=1.); [H.niete(pk[k]-n*.6*m, n, 2.6, {'chest': 1.}) for k in (0, -1)]
def guertel():
    a = np.linspace(-np.pi, np.pi, 280)+np.pi; v = np.linspace(-1, 1, 34)[:, None]; P = rumpf(np.broadcast_to(a, (34, 280)), 446+17*v, 4.+1.8*(1-v**8)); P = np.concatenate([rumpf(a, 429+0*a, 0.)[None], P, rumpf(a, 463+0*a, 0.)[None]]); gg = lambda P: {'hips': np.full(P.shape[:-1], .75), 'spine': np.full(P.shape[:-1], .25)}
    add('guertel', P, {}, 'leder', gg, male=lambda h, w, mt: ledertex(51)(h, w, mt), dicht=1.2, rel=1.7)
    for y in (432.5, 459.5): p = rumpf(a, y+0*a, 5.6); n = un(p-W(0*a, 0*a, y)); H.riemen(f'guertelnaht{y:.0f}', p, n, 4.5, 1.6, gg, farbe=LEDER*.95)
    c = W(27, vorne(27, 446., 9.5), 446); H.schnalle('schnalle', c, (0, 1, 0), (0, 0, 1), 21, 21, 3.3, gg, farbe=(.33, .30, .28)); [H.niete(W(x, vorne(x, 446., 5.8), 446), (1, 0, 0), 1.3, {'hips': 1.}) for x in (36, 44, 60, -40, -52)]
    th = np.linspace(-np.pi, np.pi, 60); r = np.linspace(0, 1, 26)[:, None]; nq = un(np.array([[.88, .47, 0]]))[0]; tq = np.array([-.47, .88, 0]); c = W(70, vorne(70, 446., 5.), 446)
    for nm, R, d, f, art in (('perlrand', 10., 3.6, (.36, .27, .19), 'silber'), ('perle', 7.6, 7.4, (.88, .855, .82), 'haut')): P = c+(R*np.sin(r*np.pi/2)*np.cos(th))[..., None]*tq*m+(R*np.sin(r*np.pi/2)*np.sin(th))[..., None]*np.array([0, 0, 1.])*m+(d*np.cos(r*np.pi/2)+.8)[..., None]*nq*m; add(nm, P, {}, art, gg, ref=c-nq*.05, farbe=f, dicht=1.4)
def zacken(u, n, h, seed): r = np.random.default_rng(seed); k = max(4, int(n)); a = np.interp(u, np.linspace(0, 1, 2*k+1), np.where(np.arange(2*k+1) % 2, 1, -.6)*r.uniform(.35, 1.15, 2*k+1)); b = np.interp(u, np.linspace(0, 1, 6*k+1), np.where(np.arange(6*k+1) % 2, 1, -1)*r.uniform(.1, 1, 6*k+1)); return h*(.62*a+.42*b)
def huefte():
    # Schurz vorn und hinten
    for nm, w0, w1, y1, poly, an in (('schurzF', 50, 60, [(0, 654), (.2, 660), (.45, 667), (.7, 662), (1, 655)], [(150, 470), (252, 470), (258, 640), (258, 660), (150, 660), (143, 640)], 'f'), ('schurzB', 44, 56, [(0, 640), (.25, 646), (.5, 655), (.75, 645), (1, 638)], [(822, 464), (896, 464), (912, 640), (900, 645), (850, 655), (806, 640)], 'b')):
        u = np.linspace(-1, 1, 200); v = np.linspace(0, 1, 170)[:, None]; hem = np.interp((u+1)/2, *zip(*y1))+zacken((u+1)/2, 15, 6, 11 if an == 'f' else 5); y = 455+(hem-455)*v; wi = w0+(w1-w0)*v; lat = u*wi; tief = (vorne(np.clip(lat, -70, 70), np.minimum(y, 560), 3.) if an == 'f' else ip(np.minimum(y, 560), TH)-3+.0035*lat**2)+(1 if an == 'f' else -1)*(3+7*v); fa = np.sin(u*2*np.pi*2.7+.6*np.sin(y/60)); tief = tief+(1 if an == 'f' else -1)*fa*ip(y, [(455, .3), (500, 1.5), (660, 4.)]); P = W(lat, tief, y); s_ = 1 if (normal(P)[..., 0].mean() > 0) == (an == 'f') else -1; ob, un_ = ('skirtF', 'uF') if an == 'f' else ('skirtB', 'uB')
        gs = lambda P, ob=ob, un_=un_: (lambda y: (lambda q, k: {'hips': 1-q, ob: q*(1-k), un_: q*k})(sm(y, 462, 505), sm(y, 540, 610)))(B.pix(P)[2]); t = add(nm, P, {an: poly}, 'tuch', gs, seite=s_, team=tuchteam, quelle=BT, dw=1.5, rel=1.7, dicht=1.15); H.futter(t, 1.6, (.05, .115, .115), team=.8)
    # Muscheltaschen an den Hüften
    for sd, g in (('L', 1), ('R', -1)):
        gs = lambda P, sd=sd: {'rS'+sd: np.ones(P.shape[:-1])}; a = np.linspace(np.radians(33), np.radians(151), 150); v = np.linspace(0, 1, 120)[:, None]; hem = 583+3*np.sin(a*2.2); y = 456+(hem-456)*v
        def tasche(a, y, ab=0.): k = (y-456)/127; br = 88+40*np.clip(k, 0, 1.1)**.85+ab; vo, hi = 66-6*k+ab, -58-3*k-ab; c, s = np.cos(a), np.sin(a); e = 2/2.5; return W(g*br*np.sign(s)*np.abs(s)**e, (vo+hi)/2+(vo-hi)/2*np.sign(c)*np.abs(c)**e, y)
        P = tasche(np.broadcast_to(a, y.shape), y, 3.); s_ = 1 if (normal(P)*(P-W(0, 0, 520))).sum() > 0 else -1; schale('tasche'+sd, P, gs, 21+g, seite=s_); nn = lambda p, y: un(p-W(0*y, 0*y, y+8))
        p = tasche(a, hem-6, 3.6); band('taschenrand'+sd, p, nn(p, hem-6), 13, gs, 31+g, alle=22, r=2.4)
        for j, k in enumerate((2, -3)): yy = np.linspace(462, 578, 70); p = tasche(a[k]+0*yy, yy, 3.8); band(f'taschenkante{j}{sd}', p, nn(p, yy), 13, gs, 34+j+g, alle=24, r=2.)
        for x, y_, r in ((.80, 548, 6.5), (.86, 561, 4.4), (.74, 563, 3.6)) if sd == 'L' else ((.35, 520, 6.), (.42, 534, 4.2)): i = int(x*149); q = tasche(a[i:i+2], np.array([y_, y_]), 3.4)[0]; H.pocke(q, nn(q[None], np.array([y_]))[0], r, {'rS'+sd: 1.})
# ---- Beine
BI = [(470, 4), (560, 14), (600, 24), (640, 32), (670, 40), (700, 50), (740, 57), (770, 66), (800, 71), (838, 71), (856, 71)]; BA = [(470, 88), (560, 104), (600, 112), (625, 120), (660, 119), (690, 119), (740, 114), (775, 118), (800, 124), (815, 144), (830, 157), (856, 159)]
BV = [(470, 56), (590, 50), (620, 48), (660, 36), (690, 30), (740, 20), (780, 18), (800, 27), (812, 50), (826, 70), (838, 77), (856, 78)]; BH = [(470, -52), (590, -46), (640, -50), (700, -56), (760, -54), (800, -52), (856, -54)]
def bein(sg, a, y, ab=0.):
    i, o, v, h = (ip(y, q) for q in (BI, BA, BV, BH)); X, Y = np.cos(a), np.sin(a); e = 2/2.25; X = np.sign(X)*np.abs(X)**e; Y = np.sign(Y)*np.abs(Y)**e; fu = sm(y, 800, 822); fw = (v+h)/2+((v-h)/2+ab)*X; vorn = np.clip((fw+10)/80, 0, 1.1)*fu; mi = (i+o)/2*(1-fu)+fu*(93+28*vorn); hb = ((o-i)/2)*(1-fu)+fu*(25+8*np.sin(np.clip(vorn*1.25, 0, 1)*np.pi)**1.); falt = (3.4*np.sin(y/8.+1.5*np.sin(a)+.5*np.sin(a*3))*np.exp(-((y-650)/34)**2)+1.4*np.sin(y/6+a)*np.exp(-((y-796)/9)**2))
    return W(sg*(mi+(hb+ab+falt)*Y), fw+falt*X, y)
def beine():
    n = 150; a = np.linspace(-np.pi, np.pi, n)+np.pi; sp = lambda L: [(1710-x, y) for x, y in L]
    for sd, sg in (('L', 1), ('R', -1)):
        gb = lambda P, sd=sd: (lambda y: (lambda k, f: {'thigh'+sd: 1-k, 'shin'+sd: k*(1-f), 'foot'+sd: k*f})(sm(y, 650, 700), sm(y, 794, 816)))(B.pix(P)[2]); bk = lambda L: L if sg > 0 else sp(L)
        y = np.linspace(470, 698, 170)[:, None]; add('hose'+sd, bein(sg, np.broadcast_to(a, (170, n)), y), dict(f=[(262, 592), (290, 592), (294, 650), (260, 664), (236, 676), (262, 640)] if sg > 0 else [(62, 592), (120, 592), (118, 662), (100, 652), (52, 646), (54, 620)], s=[(514, 592), (600, 592), (608, 660), (612, 676), (596, 662), (560, 650), (518, 652)], b=bk([(748, 592), (802, 592), (806, 650), (826, 662), (812, 688), (746, 684), (738, 640)])), 'tuch', gb, beid=True, quelle=BL, dicht=.95, rel=1.8, kachel=ledertex(4, np.array([.155, .14, .125])))
        y = np.linspace(694, 844, 160)[:, None]; add('stiefel'+sd, bein(sg, np.broadcast_to(a, (160, n)), y), dict(f=[(244, 838), (252, 808), (285, 798), (312, 808), (328, 828), (328, 838)] if sg > 0 else [(8, 838), (12, 826), (32, 810), (62, 800), (84, 812), (92, 838)], s=[(592, 712), (613, 712), (610, 780), (612, 836), (488, 836), (492, 822), (528, 802), (572, 798)], b=bk([(742, 718), (802, 718), (794, 768), (786, 800), (782, 836), (732, 836), (738, 802)])), 'leder', gb, quelle=BL, beid=True, dicht=1.2, rel=2.2, kachel=ledertex(49))
        v = np.array([839, 840, 842, 848, 853, 855, 856]); ab = np.array([1, 3.4, 4., 4.2, 4., 3.2, 1]); R = bein(sg, np.broadcast_to(a, (7, n)), v[:, None]*1., ab[:, None]); R = np.concatenate([R, R[-1:]*.4+R[-1:].mean(1, keepdims=True)*.6, R[-1:]*.02+R[-1:].mean(1, keepdims=True)*.98]); add('sohle'+sd, R, dict(f=[(262, 843), (328, 843), (328, 853), (262, 853)] if sg > 0 else [(8, 843), (72, 843), (72, 853), (8, 853)], s=[(486, 843), (612, 843), (612, 853), (486, 853)], b=bk([(735, 843), (782, 843), (782, 854), (735, 854)])), 'leder', fest('foot'+sd), quelle=BL, beid=True, rel=1.5, dicht=1.1, kachel=ledertex(13), ref=R[:7].mean((0, 1)))
        for j, (y0, br, dy) in enumerate(((806, 18, 9), (827, 5, 8))): aw = np.linspace(-1.7, 1.7, 100); yy = y0+dy*np.abs(aw/1.7)**2-1; p = bein(sg, aw, yy, .8); q = bein(sg, aw*.95, yy+14, -14.); nn = un(p-q); H.riemen(f'spann{j}{sd}', p, nn, br, 2.8, gb, farbe=np.array([.225, .19, .17])); nieten_auf(p, nn, (12, 30, 70, 88), 2.2 if j == 0 else 1.4, gb)
        # Muschelschiene mit Eisenkante
        u = np.linspace(-1, 1, 120); v = np.linspace(0, 1, 130)[:, None]; mi, hb = .66, np.interp(v, [0, .12, .5, .9, 1], [1.20, 1.22, 1.08, 1.0, .94]); ob = 657+7*(u-.1)**2-5*np.exp(-((u+.2)/.25)**2); un_ = 791+3*u**2-6*np.exp(-(u/.35)**2); y = ob+(un_-ob)*v; fn = lambda uu, yy, ab: bein(sg, mi+uu*np.interp((yy-657)/134, [0, .12, .5, .9, 1], [1.20, 1.22, 1.08, 1.0, .94]), yy, ab+3.5*np.exp(-np.clip((yy-652)/134, 0, 1)/.10)); P = fn(np.broadcast_to(u, y.shape), y, 7.); gs = fest('shin'+sd); s_ = 1 if (normal(P)*(P-W(sg*82, -20, 725))).sum() > 0 else -1; schale('schiene'+sd, P, gs, 41+sg, seite=s_); mit = lambda yy: W(sg*np.interp(yy, [650, 800], [78, 92]), -12+0*yy, yy)
        for nm, uu, yy in (('o', u, ob+5), ('u', u, un_-5), ('i', -.97+0*u, np.linspace(661, 788, 120)), ('a', .97+0*u, np.linspace(664, 790, 120))): p = fn(uu, yy, 7.8); band(f'schienenrand_{nm}{sd}', p, un(p-mit(yy)), 9, gs, 51+sg, alle=24, r=1.8)
        for x, y_, r in ((.35, 690, 6.), (.52, 703, 4.), (-.25, 765, 4.6)) if sg > 0 else ((.1, 742, 5.8), (.3, 752, 4.)): q = fn(np.array([x]), np.array([float(y_)]), 7.4)[0]; H.pocke(q, un((q-mit(np.array([float(y_)]))[0])[None])[0], r, {'shin'+sd: 1.})
        for j, y0 in enumerate((692, 772)): aw = np.linspace(1.62, 2*np.pi-.30, 120); yy = y0+2.5*np.sin(aw-1.5); p = bein(sg, aw, yy, .6); q = un(p-mit(yy)); q[:, 2] *= .2; q = un(q); H.riemen(f'beinriemen{j}{sd}', p, q, 15, 2.6, gs, farbe=np.array([.215, .175, .15]), loecher=5); [H.schnalle(f'beinschnalle{j}{i}{sd}', p[i]+q[i]*3.2*m, p[i+3]-p[i-3], (0, 0, 1), 7.4, 9.4, 1.35, gs) for i in (24, 58)]; nieten_auf(p, q, (8, 40, 76, 100), 1.6, gs)
# ---- Umhang und gewickelter Kragen
def umhang():
    nv, nu = 200, 320; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv)[:, None]; w_ = u*np.radians(104); hem = np.interp(u, [-1, -.82, -.62, -.4, -.2, 0, .2, .4, .6, .8, 1], [492, 462, 420, 440, 418, 440, 418, 436, 424, 468, 500])+zacken(u, 24, 8, 5); y = 196+(hem-196)*v; br = ip(y, [(196, 70), (212, 94), (235, 108), (280, 114), (400, 118), (500, 122)]); hi = ip(y, [(196, -42), (212, -58), (235, -74), (280, -84), (400, -92), (500, -96)]); vo = ip(y, [(196, 6), (300, -14), (500, -20)]); c = np.cos(w_); lat = br*np.sign(w_)*np.abs(np.sin(w_))**.86; fw = np.where(c > 0, vo+(hi-vo)*np.abs(c)**.7, vo+26*np.abs(c)); P0 = W(lat, fw, y); n = normal(P0); s_ = 1 if n[60:, 150:170, 0].mean() < 0 else -1; ph = u*2*np.pi*6.1+.6*np.sin(y/60); P = P0+n*s_*((2.6*np.sin(ph)+1.0*np.sin(ph*2.3))*ip(y, [(196, .1), (240, .4), (440, 1.5)])*m)[..., None]
    def gc(P): lat, fwd, y = B.pix(P); a, b, c_ = sm(y, 235, 300), sm(y, 310, 385), sm(y, 395, 450); return {'chest': 1-a, 'capeA': a*(1-b), 'capeB': a*b*(1-c_), 'capeC': a*b*c_}
    t = add('umhang', P, dict(b=[(778, 240), (850, 290), (900, 288), (945, 250), (960, 300), (964, 380), (930, 398), (900, 428), (850, 404), (815, 440), (795, 414), (756, 396), (760, 300)]), 'tuch', gc, seite=s_, team=tuchteam, quelle=BT, dw=1.5, rel=1.6, dicht=1.15, kachel=TUCH); H.futter(t, 1.6, (.05, .115, .115), team=.8)
    # Kragen: fünf gewickelte Wülste, vorn tief
    a = np.linspace(-np.pi, np.pi, 260)+np.pi; gk = fest('chest'); c = np.cos(a); s = np.sin(a)
    for j, (rx, vo, hi, yv, ys, yh, r) in enumerate(((41, 40, -40, 196, 178, 172, 9), (55, 50, -48, 207, 180, 177, 10), (70, 60, -56, 218, 187, 184, 10.5), (86, 67, -63, 229, 196, 195, 10.5), (101, 71, -69, 239, 208, 209, 9.5))):
        q = np.clip(c, 0, 1)**1.6; h = np.clip(-c, 0, 1)**1.4; y = ys+(yv-ys)*q+(yh-ys)*h+1.6*np.sin(a*3+j*2); fw = np.where(c > 0, vo, -hi)*np.sign(c)*np.abs(c)**.85*1.; p = W(rx*np.sign(s)*np.abs(s)**.92, fw, y); th = np.linspace(-np.pi, np.pi, 34); P = rohr(p, (r*(1+.10*np.sin(a*5+j)))*m, 34, None, (0, 0, 1)); d = P-p[:, None]; wul = 1+.13*np.sin(th*3+a[:, None]*(4 if j % 2 else -4)+j)+.05*np.sin(th*7+a[:, None]*9); P = p[:, None]+d*wul[..., None]; add(f'kragen{j}', P, {}, 'tuch', gk, ref=p[:, None], team=tuchteam, rel=1.5, dicht=1.05, quelle=BT, kachel=TUCH)
    P = np.stack([W(rx*np.sign(s)*np.abs(s)**.92, np.where(c > 0, vo, -hi)*np.sign(c)*np.abs(c)**.85, ys+(yv-ys)*np.clip(c, 0, 1)**1.6+(yh-ys)*np.clip(-c, 0, 1)**1.4) for rx, vo, hi, yv, ys, yh in ((36, 34, -36, 196, 182, 178), (60, 50, -50, 214, 190, 188), (84, 62, -62, 230, 204, 202), (102, 66, -70, 244, 222, 224))]); add('kragenfuell', P, {}, 'tuch', gk, seite=1 if normal(P)[..., 2].mean() > 0 else -1, farbe=(.04, .16, .15), team=1., dicht=.4)
    # ausgerissener Zipfel über der rechten Brust
    u = np.linspace(0, 1, 110); v = np.linspace(0, 1, 60)[:, None]; hem = np.interp(u, [0, .25, .5, .8, 1], [246, 262, 268, 258, 244])+zacken(u, 6, 6, 3); y = 226+(hem-226)*v; lat = -52+44*u; P = W(lat, vorne(lat, np.maximum(y, 240), 11.)+2.*np.sin(u*14), y); t = add('zipfel', P, {}, 'tuch', gk, seite=1 if normal(P)[..., 0].mean() > 0 else -1, team=tuchteam, rel=1.5, quelle=BT, kachel=TUCH); H.futter(t, 1.4, (.05, .115, .115), team=.8)
# ---- Helm, Hals, Bart
HW = [(96, .6), (97.5, 5), (101, 12), (106, 19), (112, 25), (119, 30), (126, 33), (134, 34), (150, 33.6), (166, 32.4), (184, 30)]
def helm(a, y, ab=0.): w = ip(y, HW)+ab; c, s = np.cos(a), np.sin(a); e = 2/2.1; kiel = 4.2*np.exp(-(np.abs(a)/.16)**1.2)*np.clip((y-100)/30, 0, 1); return W(w*np.sign(s)*np.abs(s)**e, 3+np.where(c > 0, 1.17, 1.13)*w*np.sign(c)*np.abs(c)**e+kiel, y)
def kopf():
    gh = fest('head'); a = np.linspace(-np.pi, np.pi, 240); mitte = lambda y: W(0*y, 3+0*y, y); kante = lambda a: 163+20*np.exp(-(np.abs(a)/.50)**1.7)-5*np.clip((np.abs(a)-1.7)/1.2, 0, 1)
    v = np.linspace(0, 1, 120)[:, None]; y = 96+(kante(a)-1-96)*v**.9; P = helm(np.broadcast_to(a, y.shape), y); add('helm', P, {}, 'silber', gh, ref=mitte(y), dicht=1.3, **EIS(61, .8)); add('helm_i', P*1-.012*un(P-mitte(y)), {}, 'futter', gh, seite=-1 if (normal(P)*(P-mitte(y))).sum() > 0 else 1, farbe=(.05, .045, .04), dicht=.15)
    # Gesichtsplatte bis zum Kinn, Sehschlitz als echte Vertiefung
    b = np.linspace(-1.78, 1.78, 260); y0 = 127.; ys = np.unique(np.r_[np.linspace(0, .06, 6), np.linspace(.06, .14, 10), np.linspace(.14, .30, 24), np.linspace(.30, 1, 70)])[:, None]; y = y0+(kante(b)+1.5-y0)*ys; hoehe = y0+(y-y0)*1.; sl = sm(np.minimum(hoehe-131.2, 137.4-hoehe), -.5, .5)*sm(1.02-np.abs(b), -.03, .03); P = helm(np.broadcast_to(b, y.shape), y, 2.6); P = P-un(P-mitte(y))*(sl*7.*m)[..., None]; sl_ = sl.astype('f4'); ei = EIS(63, .8); mal = ei.pop('male')
    def male(h, w, mt): c = mal(h, w, mt); s = cv2.remap(sl_, *[q.astype('f4') for q in np.meshgrid(np.linspace(0, sl_.shape[1]-1, w), np.linspace(0, sl_.shape[0]-1, h))], cv2.INTER_LINEAR)[..., None]; return c*(1-.97*np.clip(s*1.6, 0, 1))
    H.platte('visier', P, {}, gh, dick=2.4, ref=mitte(y), art='silber', wulst=.9, breite=.006, male=male, dicht=1.6, ton=1., **ei)
    p = helm(a, 126.5+0*a, 3.2); n = un(p-mitte(126.5+0*a)); n[:, 2] = .15; band('helmband', p, un(n), 10.5, gh, 65, dick=2.6, alle=15, r=2.3)
    for j, (s_, y1) in enumerate(((0., 124), (np.pi, 124))): k = np.linspace(0, 1, 60); y = 96.4+(y1-96.4)*k**1.25; p = helm(s_+0*k, y, 1.); p[:, 1] = 0; n = np.stack([np.gradient(p[:, 2])*0+np.sign(math.cos(s_))*np.clip(k*1.3, 0, 1), 0*k, np.clip(1.1-k, .05, 1)], -1); H.riemen(f'helmgrat{j}', p, un(n), 5.2, 4., gh, art='silber', kante=False, **EIS(67, .5))
    for sd in (1, -1):
        for y in (143, 156): q = helm(np.array([sd*1.66]), np.array([float(y)]), 4.6)[0]; H.niete(q, un((q-W(0, 3, y))[None])[0], 2., {'head': 1.})
    # Kettenhaube am Hals
    y = np.linspace(158, 212, 70)[:, None]; r = ip(y, [(158, 29), (180, 30), (195, 34), (212, 42)]); P = W(r*np.sin(a), 2+r*1.05*np.cos(a), y); H.kette('halskette', P, lambda P: (lambda q: {'head': (1-q)*.5, 'neck': .5+0*q-.5*np.clip(q*2-1, 0, 1), 'chest': np.clip(q-.0, 0, 1)*.5+.5*np.clip(q*2-1, 0, 1)*.5})(sm(B.pix(P)[2], 170, 206)), ring=5.0)
    # schmaler, einmal gebundener Bart
    rg = np.random.default_rng(9); gb = lambda P: (lambda q: {'jaw': 1-q, 'beard': q})(sm(B.pix(P)[2], 192, 212)); ax = CubicSpline([176, 190, 206, 222, 240, 262], [(0, 38), (0, 57), (0, 73), (.5, 84), (1., 87), (1.5, 88)])
    for j in range(150):
        w = rg.uniform(-np.pi, np.pi); q = math.sqrt(rg.uniform(0.05, 1)); ye = rg.uniform(236, 256) if q > .6 else rg.uniform(250, 264); y = np.linspace(175, ye, 46); R = np.interp(y, [175, 184, 198, 206, 214, 228, 244, 264], [11, 11.5, 8.5, 4.4, 8.2, 10.5, 8, 2.]); c = ax(y); wx, wy = np.cos(w), np.sin(w); wl = 1.5*np.sin(y/6.5+rg.uniform(0, 6))*np.clip(np.abs(y-206)/14, 0, 1); H.straehne(W(c[:, 0]+R*q*wx+wl, c[:, 1]+R*q*wy*.75+wl*.4, y), np.array([1.7, 1.9, 1.6, 1.9, 1.7, 1.2, .2])*rg.uniform(.8, 1.2), rg.uniform(.25, .95), gb, weg=(9, .02, .010)[j % 3])
    c = ax(206); t = np.linspace(0, 2*np.pi*3, 90); H.seil('bartband', W(c[0]+6.4*np.cos(t), c[1]+5.2*np.sin(t), 203+6*t/t[-1]), 1.7, fest('beard'), n=12, hell=.8)
# ---- Arme
def achse(t): return np.array([-45., 98, 488])+(np.array([-142., 112, 28])-np.array([-45., 98, 488]))*np.asarray(t, float)[..., None]
def bei(y): return achse(np.array((488-y)/460.))
HR_, HL_ = bei(274.), bei(345.)
ARM = dict(L=dict(S=(106, -10, 246), E=(103, 40, 362), H=(-34, 95, 346)), R=dict(S=(-106, -10, 246), E=(-156, 12, 360), H=(-117, 82, 294)))
def roehre(pts, r, n=90, k=90, quer=(1, 0, 0)): p = W(*bezier(pts, k).T); return rohr(p, np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(r)), r)*m, n, None, quer), p
def arme():
    for sd, sg in (('L', 1), ('R', -1)):
        S, E, K_ = (np.array(ARM[sd][k], float) for k in 'SEH'); ri = un((W(*K_)-W(*S))[None])[0]; ga = lambda P, E=E, ri=ri, sd=sd: (lambda q: {'arm'+sd: 1-q, 'fore'+sd: q})(sm((P-W(*E))@ri, -.055, .055)); gf = fest('fore'+sd)
        P, p = roehre([S+[0, 0, -16], S+(E-S)*.45+[sg*3, -4, 0], E+[sg*2, -10, 4], E+(K_-E)*.18+[0, -5, 4], E+(K_-E)*.42], [36, 38, 36, 34, 28], 130, 110); fa = 1+.045*np.sin(np.arange(110)/110*34)*np.clip((np.arange(110)-40)/30, 0, 1); P = p[:, None]+(P-p[:, None])*fa[:, None, None]; H.kette('kettenarm'+sd, P, ga, ring=5.8)
        # Armschiene: vier übereinandergreifende Eisenreifen, oben breite Stulpe
        k = np.linspace(0, 1, 200); ce = W(*(E+(K_-E)*np.interp(k, [0, 1], [.04, 1.0])[:, None]).T); st = np.array([0, .20, .24, .50, .54, .80, .84, 1.0]); r = np.interp(k, [0, .16, .5, 1], [37, 35.5, 29.5, 22.5])+1.7*(1-((k*3.9) % 1))-.4; P = rohr(ce, r*m, 120, None, (0, 0, 1)); add('armschiene'+sd, P, {}, 'silber', gf, ref=ce[:, None], dicht=1.35, **EIS(71+sg, .9)); add('armschiene_i'+sd, ce[:, None]+(P-ce[:, None])*.93, {}, 'futter', gf, seite=1 if (normal(P)*(P-ce[:, None])).sum() < 0 else -1, farbe=(.05, .045, .04), dicht=.15)
        ax = un((ce[-1]-ce[0])[None])[0]; q1 = un(np.cross(ax, [0, 0, 1.])[None])[0]; q2 = np.cross(ax, q1); th = np.linspace(-np.pi, np.pi, 130); q = np.cos(th)[:, None]*q1+np.sin(th)[:, None]*q2
        for j, (t0, br) in enumerate(((.05, 13), (.92, 11))): i = int(t0*199); band(f'armband{j}{sd}', ce[i]+q*(r[i]+.6)*m, q, br, gf, 75+j+sg, alle=23, r=2.4)
        for t0 in (.36, .62): i = int(t0*199); [H.niete(ce[i]+q[g]*(r[i]+.2)*m, q[g], 2., {'fore'+sd: 1.}) for g in range(4, 126, 21)]
        faust(sd, sg, HL_ if sd == 'L' else HR_, K_)
def faust(sd, sg, mitte, K_):
    """Panzerhand um den Schaft: vier geschuppte Finger, Daumen, Handrücken"""
    c = W(*mitte); Z = un((W(*bei(200.))-W(*bei(300.)))[None])[0]; d = W(*K_)-c; X = un((d-Z*(d@Z))[None])[0]; Y = np.cross(Z, X); Y = Y if Y[0] > 0 else -Y; gh = fest('hand'+sd); rs = 14.2; rf = 6.9; R = rs+rf-.6
    for i in range(4):
        z = (1.5-i)*13.2; w = np.radians(np.linspace(8, 232-6*abs(i-1.2), 90)); p = c+(np.cos(w)[:, None]*X+np.sin(w)[:, None]*Y)*(R+1.2*np.exp(-((w-np.radians(48))/.35)**2))[:, None]*m+Z*z*m; k = np.linspace(0, 1, 90); r = rf*(1+.13*(1-((k*7.5) % 1))-.05)*np.interp(k, [0, .85, 1], [1.03, .93, .55]); add(f'finger{i}{sd}', rohr(p, r*m, 30, None, tuple(Z)), {}, 'silber', gh, ref=p[:, None], dicht=1.2, **EIS(81+i+4*(sg > 0), .6)); H.niete(p[17]+(p[17]-c-Z*z*m)/np.linalg.norm(p[17]-c-Z*z*m)*(rf+.2)*m, un((p[17]-c-Z*z*m)[None])[0], 2.7, {'hand'+sd: 1.})
    w = np.radians(np.linspace(-6, -118, 60)); k = np.linspace(0, 1, 60); p = c+(np.cos(w)[:, None]*X+np.sin(w)[:, None]*Y)*(R+1.)*m+Z*((14+10*np.sin(k*np.pi*.8))*m)[:, None]; add('daumen'+sd, rohr(p, 7.4*(1+.12*(1-((k*4) % 1)))*np.interp(k, [0, .85, 1], [1.1, .95, .55])*m, 28, None, tuple(Z)), {}, 'silber', gh, ref=p[:, None], dicht=1.1, **EIS(91, .6))
    k = np.linspace(0, 1, 80); A = W(*K_)-un(d[None])[0]*0*m; E_ = c+X*(rs+5)*m+Y*(8.5*m); p = A+(E_-A)*k[:, None]+Y*(3.*np.sin(np.pi*k)*m)[:, None]; hz = np.interp(k, [0, .25, .7, 1], [21, 23, 26.5, 26])*(1-.65*np.clip((k-.93)/.07, 0, 1)**2); hy = np.interp(k, [0, .3, .8, 1], [19, 15.5, 12.5, 9])*(1-.65*np.clip((k-.93)/.07, 0, 1)**2); th = np.linspace(-np.pi, np.pi, 90); e = 2/2.7; cs, sn = np.cos(th), np.sin(th); cs, sn = np.sign(cs)*np.abs(cs)**e, np.sign(sn)*np.abs(sn)**e; P = p[:, None]+(hz[:, None]*cs*m)[..., None]*Z+(hy[:, None]*sn*m)[..., None]*Y; add('handruecken'+sd, P, {}, 'silber', gh, ref=p[:, None], dicht=1.25, **EIS(93+sg, .8))
    for k_, z in ((.42, 15), (.42, -15), (.78, 20), (.78, 0), (.78, -20)): i = int(k_*79); H.niete(p[i]+Z*z*m+Y*hy[i]*(1-abs(z/hz[i])**2.7)**(1/2.7)*m, Y, 2.5, {'hand'+sd: 1.})
# ---- Schultern
def schultern():
    for sd, sg in (('L', 1), ('R', -1)):
        gp = lambda P, sd=sd: {'chest': np.full(P.shape[:-1], .40), 'arm'+sd: np.full(P.shape[:-1], .60)}
        # Bogen über der Schulter; Unterkante läuft außen spitz zu wie im Bild
        X = np.linspace(-1, 1, 180); v = np.linspace(0, 1, 120)[:, None]
        def pl(X, v, ab=0.): s = np.maximum(np.clip(1-np.abs(X)**2.5, 0, 1)**.5, .34); ga = np.radians(-16+v*108); unten = 290+7*np.cos(X*np.pi*.5)-6*np.abs(X); y = unten-s*(84+ab)*np.cos(ga)*1.02+2; lat = 92+(.58+.42*s)*(53+ab)*np.sin(ga)*(1+.05*np.exp(-((v-1)/.10)**2))-8*np.abs(X)**2.2; return W(sg*lat, -8+(60+ab)*X, y)
        P = pl(np.broadcast_to(X, (120, 180)), v); c = W(sg*84, -8, 292); s_ = 1 if (normal(P)*(P-c)).sum() > 0 else -1; schale('schulter'+sd, P, gp, 101+sg, st=1.7, dick=3.6, seite=s_); N_ = normal(P)*s_
        for nm, p, n in (('u', P[-5], N_[-5]), ('o', P[4], N_[4]), ('v', P[3:-3, -6], N_[3:-3, -6]), ('h', P[3:-3, 5], N_[3:-3, 5])): band(f'schulterband_{nm}{sd}', p, n, 11, gp, 105+sg, dick=3.2, alle=19, r=2.4)
        for x, y_, r in ((118, 40, 6.5), (92, 62, 4.6), (100, 74, 3.8)) if sd == 'L' else ((70, 60, 6.),): H.pocke(P[y_, x], N_[y_, x], r, {k: float(q[0, 0]) for k, q in gp(P[:1, :1]).items()})
        q = np.linspace(0, 1, 40)[:, None]; X2 = np.linspace(-1, 1, 130); s = np.maximum(np.clip(1-np.abs(X2)**3, 0, 1)**.5, .5); y = 286+(26-3*np.abs(X2)+3*np.cos(X2*3))*q; P2 = W(sg*(92+(50+5*q)*s), -8+50*X2, y); s2 = 1 if (normal(P2)*(P2-W(sg*80, -8, 300))).sum() > 0 else -1; g2 = fest('arm'+sd); schale('schulter2'+sd, P2, g2, 109+sg, seite=s2); band('schulter2rand'+sd, P2[-5], normal(P2)[-5]*s2, 8, g2, 111+sg, alle=20)
# ---- Seile und Anker
def seile():
    gs = lambda P: (lambda y: (lambda b, c: {'chest': b, 'spine': (1-b)*c, 'hips': (1-b)*(1-c)})(sm(y, 385, 325), sm(y, 455, 405)))(B.pix(P)[2]); hin = lambda lat, y: ip(y, [(196, -42), (212, -58), (235, -74), (280, -84), (400, -92), (500, -96)])*np.clip(1-np.abs(lat/126)**2.6, .05, 1)**.5
    for j in range(3):
        d = (j-1)*11.; V = [(84+d*.7, 226-abs(d)*.0), (62+d*.8, 252), (36+d*.8, 290), (10+d*.8, 330), (-24+d*.7, 372), (-60+d*.6, 412), (-84+d*.3, 438+d*.5)]; vo = [(x, vorne(x, y, 14.), y) for x, y in V]; R = [(-90, -48, 452-d*.6), (-66-d*.4, hin(-66, 430.)-9, 428-d*.8), (-30-d*.5, hin(-30, 380.)-10, 378-d*.8), (8-d*.6, hin(8, 325.)-10, 324-d*.8), (46-d*.6, hin(46, 268.)-13, 268-d*.8), (74-d*.4+4, -66, 226-d*.6)]
        H.seil(f'seil{j}', W(*bezier([(90+d*.75, 44, 212)]+vo+[(-101, 14, 452+d*.4), (-101, -20, 455-d*.2)]+R+[(90+d*.65, -40, 202), (94+d*.75, 0, 196.), (92+d*.75, 28, 202)], 460).T), 6., gs, zu=(0, 0))
def anker():
    f = fest('itemR'); Zv = un((W(*achse(1.))-W(*achse(0.)))[None])[0]; U = np.array([0, 1., 0]); U = un((U-Zv*(U@Zv))[None])[0]; N_ = np.cross(U, Zv); N_ = N_ if N_[0] > 0 else -N_; T = W(*achse(1.)); ort = lambda u, v, n=0.: T+U*(np.asarray(u, float)*m)[..., None]-Zv*(np.asarray(v, float)*m)[..., None]+N_*(np.asarray(n, float)*m)[..., None]
    k = np.linspace(0, 1, 200); v = 62+k*400; p = ort(0*v, v); add('schaft', rohr(p, np.interp(k, [0, .12, 1], [17.5, 15.2, 13.2])*(1+.012*np.sin(k*47))*m, 70, None, tuple(U)), {}, 'silber', f, ref=p[:, None], dicht=1.2, **EIS(121, .8, rost=1.2))
    # Arme: rautenförmiger Querschnitt; innen (zum Kopf) Widerhaken, außen abgebrochen
    def arm(nm, weg, br, di, endu=None, zu=True):
        s = np.linspace(0, 1, 150); q = CubicSpline(np.linspace(0, 1, len(weg)), np.array(weg, float))(s); tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); nr = np.stack([-tg[:, 1], tg[:, 0]], -1); b = np.interp(s, np.linspace(0, 1, len(br)), br); d = np.interp(s, np.linspace(0, 1, len(di)), di); th = np.linspace(-np.pi, np.pi, 70); e = 2/1.62; C, S_ = np.sign(np.cos(th))*np.abs(np.cos(th))**e, np.sign(np.sin(th))*np.abs(np.sin(th))**e; uv = q[:, None]+nr[:, None]*(b[:, None]*C)[..., None]
        if endu is not None: uv = uv+tg[:, None]*(np.clip((s[:, None]-.80)/.2, 0, 1)**2*endu(C, S_))[..., None]
        P = ort(uv[..., 0], uv[..., 1], d[:, None]*S_)
        if zu: P = np.concatenate([P, P[-1:]*.45+P[-1:].mean(1, keepdims=True)*.55, P[-1:]*.02+P[-1:].mean(1, keepdims=True)*.98])
        c = ort(q[:, 0], q[:, 1]); c = np.concatenate([c, c[-1:], c[-1:]]) if zu else c; add(nm, P, {}, 'silber', f, ref=c[:, None], dicht=1.3, **EIS(123, .9, rost=1.3)); return q
    for sg, nm in ((1, 'I'), (-1, 'A')):
        weg = [(-sg*4, 44), (sg*26, 47), (sg*56, 58), (sg*82, 80), (sg*98, 110), (sg*103, 140)]; r = np.random.default_rng(5); za = r.uniform(-5, 6, 12)
        arm('anker'+nm, weg, [30, 30, 25, 21, 17.5, 15.5 if sg < 0 else 13], [15, 16, 15, 13.5, 12.5, 11.5], endu=(lambda C, S_: np.interp((np.arctan2(S_, C)+np.pi)/(2*np.pi)*11, np.arange(12), np.r_[za[:11], za[0]])*1.) if sg < 0 else None)
        if sg > 0:      # Pfeilspitze mit zwei Widerhaken
            um = [(103, 134), (122, 128), (112, 152), (104, 176), (99, 196), (93, 172), (86, 148), (80, 132), (103, 134)]; s = np.linspace(0, 1, 160); L_ = np.array(um, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L_, axis=0), axis=1))]; u_ = np.stack([np.interp(s*l[-1], l, L_[:, i]) for i in (0, 1)], -1); q = np.linspace(0, 1, 30)[:, None]
            grat = np.stack([np.interp(u_[:, 1], [128, 196], [102, 99]), np.clip(u_[:, 1], 136, 194)], -1)
            for s_ in (1, -1): P = ort(*(u_[None]*(1-q[..., None])+grat[None]*q[..., None]).transpose(2, 0, 1), s_*np.interp(q, [0, .1, 1], [0, 1.6, 9.5])*np.interp(u_[:, 1], [128, 140, 196], [1, 1, .15])); add(f'spitze{s_}', P, {}, 'silber', f, seite=1 if (normal(P)@N_).mean()*s_ > 0 else -1, dicht=1.4, **EIS(127, .6, ton=(.27, .25, .235)))
    s = np.linspace(0, 1, 90); th = np.linspace(-np.pi, np.pi, 80); e = 2/1.5; C, S_ = np.sign(np.cos(th))*np.abs(np.cos(th))**e, np.sign(np.sin(th))*np.abs(np.sin(th))**e; v = s*98; b = np.interp(v, [0, 6, 20, 34, 52, 70, 98], [.3, 4, 14, 27, 34, 26, 16]); d = np.interp(v, [0, 6, 20, 50, 98], [.3, 4, 11, 18, 16]); P = ort(b[:, None]*C, v[:, None], d[:, None]*S_); add('krone', P, {}, 'silber', f, ref=ort(0*v, v)[:, None], dicht=1.3, **EIS(125, .9, rost=1.3))
    for u, v, r in ((-52, 60, 6.5), (-62, 70, 4.4)): H.pocke(ort(u, v, 13.5), N_, r, {'itemR': 1.})
    # Stock aus Holz mit zwei Eisenschellen
    x = np.linspace(-1, 1, 160); th = np.linspace(-np.pi, np.pi, 120); e = 2/6.; C, S_ = np.sign(np.cos(th))*np.abs(np.cos(th))**e, np.sign(np.sin(th))*np.abs(np.sin(th))**e; r = np.clip((1-np.abs(x))/.035, 0, 1); ru = .62+.38*np.sqrt(np.clip(1-(1-r)**2, 0, 1)); v0 = 460.; P = ort(106*x[:, None]+0*C, v0+21*ru[:, None]*C*(1+.02*np.sin(x*9))[:, None], 18*ru[:, None]*S_); mi = ort(106*x, v0+0*x); P = np.concatenate([mi[:1, None]+(P[:1]-mi[:1, None])*.02, P, mi[-1:, None]+(P[-1:]-mi[-1:, None])*.02]); hol = holztex(5)
    def quer(h, w, mt): c, z = hol(w, h, mt); return np.transpose(c, (1, 0, 2)), z.T
    P = P.transpose(1, 0, 2); add('stock', P, {}, 'holz', f, ref=np.concatenate([mi[:1], mi, mi[-1:]])[None], dicht=1.2, **dict(male_mit(lambda h, w, mt: hol(h, w, mt) if False else (lambda a: (a[0].transpose(1, 0, 2), a[1].T))(hol(w, h, mt)), 1.1), rel=.25))
    for sg in (-1, 1):
        t = np.linspace(-np.pi, np.pi, 120); C, S_ = [np.sign(q)*np.abs(q)**e for q in (np.cos(t), np.sin(t))]; p = ort(sg*62+0*t, v0+21.8*C, 18.8*S_); H.riemen(f'schelle{sg}', p, un(p-ort(np.array(sg*62.), np.array(v0)))*1., 19, 3.2, f, art='silber', kante=False, **EIS(131+sg, .8)); [H.niete(ort(np.array(sg*62.), np.array(v0), s_*21.8), N_*s_, 5., {'itemR': 1.}) for s_ in (1, -1)]
    # Tauwicklungen und loses Ende
    def wickel(nm, v0, v1, n, r, R): t = np.linspace(0, 2*np.pi*n, 60*n); v = np.interp(t, [0, t[-1]], [v0, v1]); R_ = R+.9*np.sin(t*.5+1); H.seil(nm, ort(R_*np.cos(t), v+3.*np.sin(t+.6), R_*np.sin(t)), r, f, zu=(1, 1))
    wickel('wicklung_o', 168, 206, 4, 6.4, 20.5); wickel('wicklung_o2', 178, 199, 1, 6.2, 30.); wickel('wicklung_u', 374, 434, 5, 6.6, 19.6); wickel('wicklung_u2', 396, 418, 1, 6.2, 29.)
    H.seil('ende', ort(*np.array(bezier([(18, 418, 14), (30, 436, 22), (33, 470, 26), (30, 520, 25), (34, 560, 22), (30, 590, 21)], 80)).T), 6.2, f)
for fn in (koerper, guertel, huefte, beine, umhang, kopf, arme, schultern, seile, anker): fn()
H.streuteile(); H.haare((.17, .125, .09), (.56, .45, .345))
G.ohne_ao = tuple(t.name for t in G.T if t.name.startswith(('schaft', 'anker', 'spitze', 'krone', 'stock', 'schelle', 'wickl', 'ende'))); G.ao_min = lambda n: .42 if n.startswith(('ketten', 'seil', 'hals')) else .22
if __name__ == '__main__' and 'maße' not in sys.argv:
    G.lage(); G.malen('ohneao' not in sys.argv); G.schreiben(HIER+'/aus', {'schnell': .009} if SCHNELL else {'voll': .0042})
    if 'spiel' in sys.argv: import paket; paket.bauen(G, HIER+'/aus', RIG, 'HE_Anchor', (165000, 92000, 49000, 27000, 14500))
if 'maße' in sys.argv:
    for t in G.T:
        a, b = t.P.reshape(-1, 3).min(0), t.P.reshape(-1, 3).max(0)
        if (b-a).max() > 1.7 or b[2] > 2.7 or not np.isfinite(t.P).all(): print('!!', t.name, a.round(2), b.round(2))
