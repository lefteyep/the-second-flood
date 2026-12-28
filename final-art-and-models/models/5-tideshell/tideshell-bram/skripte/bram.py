"""Bram Holdfast (Tideshell): Oberkörper, Helm, Bart und Anker nach 37-hero-bram-armour.png, Beine, Schurz und Rücken nach tideshell-bram-modellblatt-b.png, KORREKTUREN-3D.md. Aufruf: bram.py [schnell] [spiel] [ohneao]
Zahlen sind Bildpunkte des Blatts: lat = nach links von ihm, fwd = nach vorn, y = Höhe im Bild (Boden 856, Helmspitze 96 = 2,20 m)."""
import sys, os, math, copy; HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from tmann import *; from scipy.ndimage import gaussian_filter1d as g1; import rigs_tide as rigs
SCHNELL = 'schnell' in sys.argv; B = Blatt('/root/w/b/tideshell-bram-modellblatt-b.png', 200, 560, 855, 856, .0029); B.rueck_echt = True; m = B.m; W = B.welt; RIG = rigs.bram(); G = Figur(B, 'Bram', rigs.namen(RIG), 4096 if not SCHNELL else 2048); H = Held(B, G); add = H.add
def kopie(**k): c = copy.copy(B); c.bild = B.bild.copy(); c.cache = {}; [setattr(c, a, v) for a, v in k.items()]; return c
BT = kopie(); BL = copy.copy(B); BL.cf = 168; BL.cache = {}      # BT: nur Tuch, Verdeckendes entfernt; BL: im Bild stehen die Beine weiter links als der Rumpf
wegmalen(BT, [[(748, 218), (778, 203), (806, 214), (960, 436), (955, 458), (925, 450), (850, 350)]], (826, 505, 884, 590)); wegmalen(BT, [[(196, 455), (372, 455), (372, 592), (205, 594), (188, 560), (196, 500)]], (150, 480, 195, 560))
TUCH = (826, 505, 884, 590); EIS = lambda s, st=.9, **k: dict(male_mit(eisentex(s, **k), st), rel=.12); teal = dict(team=1., farbe_=0)
# ---- Rumpf
TW = [(190, 38), (205, 70), (225, 86), (250, 92), (300, 92), (345, 90), (400, 88), (445, 86), (470, 86), (520, 88), (600, 90)]; TV = [(190, 14), (215, 36), (240, 54), (280, 70), (320, 77), (365, 79), (400, 77), (430, 71), (463, 66), (520, 62), (600, 60)]; TH = [(190, -34), (215, -52), (240, -64), (300, -72), (400, -66), (450, -58), (520, -58), (600, -60)]
def rumpf(a, y, ab=0., n=2.5): c, s = np.cos(a), np.sin(a); e = 2/n; v, h, w = ip(y, TV)+ab, ip(y, TH)-ab, ip(y, TW)+ab; return W(w*np.sign(s)*np.abs(s)**e, (v+h)/2+(v-h)/2*np.sign(c)*np.abs(c)**e, y)
def vorne(lat, y, ab=0., n=2.5): v, h, w = ip(y, TV)+ab, ip(y, TH)-ab, ip(y, TW)+ab; return (v+h)/2+(v-h)/2*np.clip(1-np.abs(lat/w)**n, 0, 1)**(1/n)
def g_rumpf(P): y = B.pix(P)[2]; b = sm(y, 385, 325); c = sm(y, 455, 405); return {'chest': b, 'spine': (1-b)*c, 'hips': (1-b)*(1-c)}
def nieten_auf(p, n, ix, r, gew, hoch=2.4):
    for i in ix: q = gew(p[i][None, None]); H.niete(p[i]+n[i]*hoch*m, n[i], r, {k: float(np.ravel(v)[0]) for k, v in q.items()})
def band(nm, p, n, br, gew, seed=1, dick=2.8, alle=None, r=2.7, zu=False):      # Eisenband mit Nieten
    t = H.riemen(nm, p, n, br, dick, gew, art='silber', kante=False, **EIS(seed, .45)); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()/m; k = max(2, int(round(L/(alle or 17)))); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; ix = [np.abs(s-s[-1]*(j+.5)/k).argmin() for j in range(k)]; nieten_auf(p, n, ix, r, gew, dick-.3); return t
def schale(nm, P, gew, seed, st=.62, dick=3.2, seite=None, ref=None, kratz=()): return H.platte(nm, P, {}, gew, dick=dick, seite=seite, ref=ref, wulst=0., **dict(male_mit(schuppen(seed, kratz=kratz), st), rel=.10, dicht=1.5))
def g_unter(P):      # Futterrock unter dem Schurz geht mit den Schurzbahnen mit
    lat, fw, y = B.pix(P); W_ = g_rumpf(P); q = sm(y, 462, 505); k = sm(y, 540, 610); v, h = sm(fw, 12, 36), sm(fw, -8, -32); s_ = q*(v+h); return {**{a: b*(1-s_) for a, b in W_.items()}, 'skirtF': q*v*(1-k), 'uF': q*v*k, 'skirtB': q*h*(1-k), 'uB': q*h*k}
def koerper():
    a = np.linspace(-np.pi, np.pi, 200)+np.pi; y = np.linspace(190, 582, 150)[:, None]; add('rumpf', rumpf(np.broadcast_to(a, (150, 200)), y, -1.-3.*sm(y, 462, 480)), {}, 'leder', g_unter, farbe=(.115, .10, .09), dicht=.35)
    a = np.linspace(-np.pi, np.pi, 300)+np.pi; v = np.linspace(236, 432, 130)[:, None]; H.kette('hemd', rumpf(np.broadcast_to(a, (130, 300)), v, .6), g_rumpf, ring=6.2, dicht=.9)
    a0 = 1.30; u = np.linspace(-a0, a0, 230)      # Vorderseite in drei Lagen wie im Bild: Brust, Bauch, Hüfte
    def zeile(y, ab): return rumpf(u, y+0*u, ab), un(normal(np.stack([rumpf(u, y-6+0*u, ab), rumpf(u, y+0*u, ab), rumpf(u, y+6+0*u, ab)]))[1])*sg_
    sg_ = 1; t = normal(np.stack([rumpf(u, 300+0*u), rumpf(u, 306+0*u)]))[0, 115, 0]; sg_ = 1 if t > 0 else -1
    for nm, y0, y1, ab, seed in (('brust', 226, 322, 5.2, 5), ('bauch', 318, 376, 4.4, 7), ('huefte', 372, 428, 5.0, 11)):
        v = np.linspace(0, 1, 110 if nm == 'brust' else 70)[:, None]; oben = y0+(26*np.exp(-(u/.62)**2) if nm == 'brust' else 0*u); schale(nm, rumpf(np.broadcast_to(u, (len(v), 230)), oben+(y1-oben)*v, ab), g_rumpf, seed, seite=sg_, kratz=((.60, .72, .70, .36, .004),) if nm == 'bauch' else ((.62, .30, .55, .62, .0035),) if nm == 'huefte' else ((.80, .55, .74, .78, .003),))
        if nm == 'brust': p = rumpf(u, oben+4, ab+.4); n = un(p-rumpf(u*.9, oben+14, ab-22)); band('band_hals', p, n, 9, g_rumpf, 3)
        for y in ((y1-4,) if nm != 'huefte' else (y1-5,)): p, n = zeile(y, ab+.6); band('band_'+nm, p, n, 10, g_rumpf, seed)
    for sd, g in (('L', 1), ('R', -1)): y = np.linspace(240, 428, 90); p = rumpf(g*a0*.985+0*y, y, 6.); n = un(p-W(0*y, 0*y, y)); band('kante'+sd, p, n, 12, g_rumpf, 13+g, alle=20)
    # Riss in der Brustplatte mit zwei Klammern
    q = np.array([(16, 254), (12, 262), (13, 269), (4, 279), (5, 285), (-6, 296), (-7, 303), (-19, 316)], float); p = W(q[:, 0], vorne(q[:, 0], q[:, 1], 5.4), q[:, 1]); n = np.array([1., 0, .05]); ri = np.random.default_rng(21); kk = np.linspace(0, 7, 150); lw = np.interp(kk, np.arange(0, 7.1, .35), ri.normal(0, .9, 21))
    for nm_, br, ab_, fa in (('rissrand', 3.4, 5.45, (.50, .40, .30)), ('riss', 2.0, 5.75, (.035, .024, .018))):
        w_ = br*np.clip(np.sin(np.pi*np.linspace(.02, .98, 150))*2.2, .15, 1)*np.interp(kk, np.arange(0, 7.1, .5), np.random.default_rng(4).uniform(.6, 1.25, 15)); xq = np.interp(kk, np.arange(8), q[:, 0])+lw; yq = np.interp(kk, np.arange(8), q[:, 1]); qq = np.linspace(-1, 1, 7); X_ = xq[:, None]+w_[:, None]*qq; Y_ = yq[:, None]+.35*w_[:, None]*qq; Pr = W(X_, vorne(X_, Y_, ab_), Y_); add(nm_, Pr, {}, 'leder', g_rumpf, seite=1 if normal(Pr)[..., 0].mean() > 0 else -1, farbe=fa, dicht=1.)
    for j, i in enumerate((2, 5)): w = np.linspace(-1, 1, 20)[:, None]; pk = p[i]+np.array([0, .9, -.42])*w*12*m+n*(3.8*np.clip(1-w**8, 0, 1)-.2)*m; add(f'klammer{j}', rohr(pk, 3.1*m, 12), {}, 'silber', g_rumpf, ref=pk[:, None], farbe=(.12, .105, .10), dicht=1.); [H.niete(pk[k]+n*.4*m, n, 4.2, {'chest': 1.}) for k in (0, -1)]
def guertel():
    a = np.linspace(-np.pi, np.pi, 280)+np.pi; v = np.linspace(-1, 1, 34)[:, None]; P = rumpf(np.broadcast_to(a, (34, 280)), 446+17*v, 4.+1.8*(1-v**8)); P = np.concatenate([rumpf(a, 429+0*a, 0.)[None], P, rumpf(a, 463+0*a, 0.)[None]]); gg = lambda P: {'hips': np.full(P.shape[:-1], .75), 'spine': np.full(P.shape[:-1], .25)}
    add('guertel', P, {}, 'leder', gg, male=lambda h, w, mt: ledertex(51)(h, w, mt), dicht=1.2, rel=1.7)
    for y in (432.5, 459.5): p = rumpf(a, y+0*a, 5.6); n = un(p-W(0*a, 0*a, y)); H.riemen(f'guertelnaht{y:.0f}', p, n, 4.5, 1.6, gg, farbe=LEDER*.95)
    c = W(27, vorne(27, 446., 9.5), 446); H.schnalle('schnalle', c, (0, 1, 0), (0, 0, 1), 21, 21, 3.3, gg, farbe=(.33, .30, .28)); [H.niete(W(x, vorne(x, 446., 5.8), 446), (1, 0, 0), 1.3, {'hips': 1.}) for x in (36, 44, 60, -40, -52)]
    th = np.linspace(-np.pi, np.pi, 60); r = np.linspace(0, 1, 26)[:, None]; nq = un(np.array([[.88, .47, 0]]))[0]; tq = np.array([-.47, .88, 0]); c = W(70, vorne(70, 446., 5.), 446)
    for nm, R, d, f, art in (('perlrand', 10., 3.6, (.36, .27, .19), 'silber'), ('perle', 7.6, 7.4, (.76, .73, .69), 'haut')): P = c+(R*np.sin(r*np.pi/2)*np.cos(th))[..., None]*tq*m+(R*np.sin(r*np.pi/2)*np.sin(th))[..., None]*np.array([0, 0, 1.])*m+(d*np.cos(r*np.pi/2)+.8)[..., None]*nq*m; add(nm, P, {}, art, gg, ref=c-nq*.05, farbe=f, dicht=1.4)
def zacken(u, n, h, seed): r = np.random.default_rng(seed); k = max(4, int(n)); a = np.interp(u, np.linspace(0, 1, 2*k+1), np.where(np.arange(2*k+1) % 2, 1, -.6)*r.uniform(.35, 1.15, 2*k+1)); b = np.interp(u, np.linspace(0, 1, 6*k+1), np.where(np.arange(6*k+1) % 2, 1, -1)*r.uniform(.1, 1, 6*k+1)); return h*(.62*a+.42*b)
def huefte():
    # Schurz vorn und hinten
    for nm, w0, w1, y1, poly, an in (('schurzF', 49, 54, [(0, 644), (.2, 649), (.45, 655), (.7, 651), (1, 645)], [(150, 470), (252, 470), (258, 640), (258, 660), (150, 660), (143, 640)], 'f'), ('schurzB', 38, 50, [(0, 630), (.25, 636), (.5, 644), (.75, 636), (1, 630)], [(822, 464), (896, 464), (912, 640), (900, 645), (850, 655), (806, 640)], 'b')):
        u = np.linspace(-1, 1, 200); v = np.linspace(0, 1, 170)[:, None]; hem = np.interp((u+1)/2, *zip(*y1))+zacken((u+1)/2, 15, 6, 11 if an == 'f' else 5); y = (458 if an == 'f' else 462)+(hem-(458 if an == 'f' else 462))*v; wi = w0+(w1-w0)*v; lat = u*wi; tief = (vorne(np.clip(lat, -70, 70), np.minimum(y, 560), 3.) if an == 'f' else ip(np.minimum(y, 560), TH)-3+.0035*lat**2)+(1 if an == 'f' else -1)*(3+7*v); fa = np.sin(u*2*np.pi*2.7+.6*np.sin(y/60)); tief = tief+(1 if an == 'f' else -1)*fa*ip(y, [(455, .2), (500, 1.8), (660, 4.6)]); P = W(lat, tief, y); s_ = 1 if (normal(P)[..., 0].mean() > 0) == (an == 'f') else -1; ob, un_ = ('skirtF', 'uF') if an == 'f' else ('skirtB', 'uB')
        gs = lambda P, ob=ob, un_=un_: (lambda y: (lambda q, k: {'hips': 1-q, ob: q*(1-k), un_: q*k})(sm(y, 462, 505), sm(y, 540, 610)))(B.pix(P)[2]); t = add(nm, P, {}, 'tuch', gs, seite=s_, team=tuchteam, rel=1.7, dicht=1.15, **stoff(*mass(P), 31+len(an+nm)+(an == 'f'), 330, tal=np.clip(fa*ip(y, [(455, .35), (520, .8), (660, 1.)]), -1, 1))); H.futter(t, 1.6, (.05, .17, .155), team=1.)
    # Muscheltaschen an den Hüften
    for sd, g in (('L', 1), ('R', -1)):
        gs = lambda P, sd=sd: {'rS'+sd: np.ones(P.shape[:-1])}; a = np.linspace(np.radians(33), np.radians(151), 150); v = np.linspace(0, 1, 120)[:, None]; hem = 583+3*np.sin(a*2.2); y = 456+(hem-456)*v
        def tasche(a, y, ab=0.): k = (y-456)/127; br = 88+40*np.clip(k, 0, 1.1)**.85+ab; vo, hi = 66-6*k+ab, -58-3*k-ab; c, s = np.cos(a), np.sin(a); e = 2/2.5; return W(g*br*np.sign(s)*np.abs(s)**e, (vo+hi)/2+(vo-hi)/2*np.sign(c)*np.abs(c)**e, y)
        P = tasche(np.broadcast_to(a, y.shape), y, 3.); s_ = 1 if (normal(P)*(P-W(0, 0, 520))).sum() > 0 else -1; schale('tasche'+sd, P, gs, 21+g, seite=s_, kratz=((.30, .35, .50, .60, .0045),)); nn = lambda p, y: un(p-W(0*y, 0*y, y+8))
        Nt = normal(P)*s_; [H.pocke(P[int(119*b), int(149*a_)], Nt[int(119*b), int(149*a_)], r_, {'rS'+sd: 1.}, .8) for a_, b, r_ in POCKH]
        p = tasche(a, hem-6, 3.6); band('taschenrand'+sd, p, nn(p, hem-6), 13, gs, 31+g, alle=22, r=3.2)
        for j, k in enumerate((2, -3)): yy = np.linspace(462, 578, 70); p = tasche(a[k]+0*yy, yy, 3.8); band(f'taschenkante{j}{sd}', p, nn(p, yy), 13, gs, 34+j+g, alle=24, r=2.7)
# ---- Beine
BI = [(470, 4), (560, 14), (600, 24), (640, 32), (670, 40), (700, 50), (740, 57), (770, 66), (800, 71), (838, 71), (856, 71)]; BA = [(470, 88), (560, 104), (600, 112), (625, 120), (660, 119), (690, 119), (740, 114), (775, 118), (800, 124), (815, 144), (830, 157), (856, 159)]
BV = [(470, 56), (590, 50), (620, 48), (660, 36), (690, 30), (740, 20), (780, 18), (798, 25), (804, 39), (809, 53), (814, 64), (820, 73), (827, 79), (834, 82), (856, 82)]; BH = [(470, -52), (590, -46), (640, -50), (700, -56), (760, -54), (800, -52), (856, -54)]
def bein(sg, a, y, ab=0.):
    i, o, v, h = (ip(y, q) for q in (BI, BA, BV, BH)); X, Y = np.cos(a), np.sin(a); e = 2/2.25; X = np.sign(X)*np.abs(X)**e; Y = np.sign(Y)*np.abs(Y)**e; fu = sm(y, 800, 822); fw = (v+h)/2+((v-h)/2+ab)*X; vorn = np.clip((fw+10)/80, 0, 1.1)*fu; mi = (i+o)/2*(1-fu)+fu*(93+28*vorn); hb = ((o-i)/2)*(1-fu)+fu*(25+8*np.sin(np.clip(vorn*1.25, 0, 1)*np.pi)**1.); falt = (3.4*np.sin(y/8.+1.5*np.sin(a)+.5*np.sin(a*3))*np.exp(-((y-650)/34)**2)+2.*np.sin(y/5.2+1.3*np.sin(a))*np.exp(-((y-795)/9)**2))
    return W(sg*(mi+(hb+ab+falt)*Y), fw+falt*X, y)
def kante(nm, p, r, gew, farbe=(.56, .40, .285)):      # schmaler blanker Wulst auf einer Lederkante
    g = np.random.default_rng(len(nm)); add(nm, rohr(p, np.full(len(p), r*m), 10), {}, 'leder', gew, ref=p[:, None], dicht=.9, male=lambda h, w, mt: np.clip(np.array(farbe)*(1+.35*rausch(h, w, g, (50, .8), (14, .6)))[..., None], .05, .7))
def beine():
    n = 150; a = np.linspace(-np.pi, np.pi, n)+np.pi; sp = lambda L: [(1710-x, y) for x, y in L]
    for sd, sg in (('L', 1), ('R', -1)):
        gb = lambda P, sd=sd: (lambda y: (lambda k, f: {'thigh'+sd: 1-k, 'shin'+sd: k*(1-f), 'foot'+sd: k*f})(sm(y, 650, 700), sm(y, 794, 816)))(B.pix(P)[2]); bk = lambda L: L if sg > 0 else sp(L)
        y = np.linspace(470, 698, 170)[:, None]; add('hose'+sd, bein(sg, np.broadcast_to(a, (170, n)), y), dict(**({} if sg > 0 else dict(f=[(62, 592), (120, 592), (118, 662), (100, 652), (52, 646), (54, 620)])), s=[(514, 592), (600, 592), (608, 660), (612, 676), (596, 662), (560, 650), (518, 652)], b=bk([(748, 592), (802, 592), (806, 650), (826, 662), (812, 688), (746, 684), (738, 640)])), 'tuch', gb, beid=True, quelle=BL, dicht=.95, rel=1.8, kachel=ledertex(4, np.array([.155, .14, .125])), ton=ohne_tuch)
        y = np.linspace(694, 844, 160)[:, None]; add('stiefel'+sd, bein(sg, np.broadcast_to(a, (160, n)), y), {}, 'leder', gb, quelle=BL, dicht=1.3, rel=.25, **male_mit(eisentex(49, (.165, .145, .128), .75), .7))
        # Sohle mit Absatz, Vorder- und Fersenkappe mit blank gescheuerten Kanten
        v = np.array([838, 839, 841, 847, 853, 855, 856]); ab = np.array([1, 4.4, 5.4, 5.6, 5.4, 4.4, 1]); a_ = np.broadcast_to(a, (7, n)); steg = np.exp(-((B.pix(bein(sg, a, 856.+0*a))[1]+14)/11)**4); R = bein(sg, a_, v[:, None]*1., ab[:, None]); R = W(*B.pix(R)[:2], 839+(v[:, None]-839)*(1-.62*steg)); R = np.concatenate([R, R[-1:]*.4+R[-1:].mean(1, keepdims=True)*.6, R[-1:]*.02+R[-1:].mean(1, keepdims=True)*.98]); add('sohle'+sd, R, {}, 'leder', fest('foot'+sd), beid=True, dicht=1.3, ref=R[:7].mean((0, 1)), **male_mit(eisentex(13+sg, (.20, .172, .15), 1.0), .9)); kante('sohlenrand'+sd, bein(sg, a, 840.5+0*a, 5.2), 1.2, gb)
        for nm, mi_, hw, oben, ho in (('kappe', 0., 1.30, 809., 2.5), ('ferse', np.pi, 1.22, 799., 2.2)):
            aw = np.linspace(-1, 1, 130); yo = oben+(838-oben)*np.abs(aw)**ho*.97; vv = np.linspace(0, 1, 60)[:, None]; P = bein(sg, mi_+aw*hw, yo+(839-yo)*vv, 2.2+1.6*np.sin(np.pi*np.clip(vv, 0, 1))**.7*(1-np.abs(aw)**4)); H.platte(nm+sd, P, {}, gb, dick=2.2, ref=W(sg*96, 10, 850), wulst=0., innen=False, **dict(male_mit(eisentex(61+sg+len(nm), (.315, .29, .27), .9), 1.), rel=.12, art='silber', dicht=1.4)); kante(nm+'rand'+sd, bein(sg, mi_+aw*hw, yo, 2.6), 1.5, gb)
        for j, (y0, br, dy) in enumerate(((797, 14, 15), (806, 6.5, 17))): aw = np.linspace(-1.5, 1.5, 120); yy = y0+dy*np.abs(aw/1.5)**2; ab_ = 2.2-.6*j; p = bein(sg, aw, yy, ab_); nn = un(np.cross(bein(sg, aw+.02, yy, ab_)-bein(sg, aw-.02, yy, ab_), bein(sg, aw, yy+1, ab_)-bein(sg, aw, yy-1, ab_))); nn *= 1 if nn[60, 0] > 0 else -1; H.riemen(f'spann{j}{sd}', p, nn, br, 3., gb, farbe=np.array([.235, .205, .18])); nieten_auf(p, nn, (14, 34, 60, 86, 106) if j == 0 else (24, 96), 1.9 if j == 0 else 1.3, gb)
        yy = np.linspace(702, 800, 80); kante('naht'+sd, bein(sg, np.pi+.10*np.sin((yy-702)/30), yy, .5), .9, gb, (.27, .19, .14))
        # Muschelschiene mit Eisenkante
        u = np.linspace(-1, 1, 120); v = np.linspace(0, 1, 130)[:, None]; mi, hb = .66, np.interp(v, [0, .12, .5, .9, 1], [1.20, 1.22, 1.08, 1.0, .94]); ob = 657+7*(u-.1)**2-5*np.exp(-((u+.2)/.25)**2); un_ = 791+3*u**2-6*np.exp(-(u/.35)**2); y = ob+(un_-ob)*v; fn = lambda uu, yy, ab: bein(sg, mi+uu*np.interp((yy-657)/134, [0, .12, .5, .9, 1], [1.20, 1.22, 1.08, 1.0, .94]), yy, ab+3.5*np.exp(-np.clip((yy-652)/134, 0, 1)/.10)); P = fn(np.broadcast_to(u, y.shape), y, 7.); gs = fest('shin'+sd); s_ = 1 if (normal(P)*(P-W(sg*82, -20, 725))).sum() > 0 else -1; schale('schiene'+sd, P, gs, 41+sg, seite=s_, kratz=((.33, .38, .62, .60, .004), (.62, .18, .45, .29, .003))); mit = lambda yy: W(sg*np.interp(yy, [650, 800], [78, 92]), -12+0*yy, yy)
        for nm, uu, yy in (('o', u, ob+5), ('u', u, un_-5), ('i', -.97+0*u, np.linspace(661, 788, 120)), ('a', .97+0*u, np.linspace(664, 790, 120))): p = fn(uu, yy, 7.8); band(f'schienenrand_{nm}{sd}', p, un(p-mit(yy)), 9, gs, 51+sg, alle=24, r=2.5)
        for j, y0 in enumerate((692, 772)): aw = np.linspace(1.62, 2*np.pi-.30, 120); yy = y0+2.5*np.sin(aw-1.5); p = bein(sg, aw, yy, .6); q = un(p-mit(yy)); q[:, 2] *= .2; q = un(q); H.riemen(f'beinriemen{j}{sd}', p, q, 15, 2.6, gs, farbe=np.array([.215, .175, .15]), loecher=5); [H.schnalle(f'beinschnalle{j}{i}{sd}', p[i]+q[i]*3.2*m, p[i+3]-p[i-3], (0, 0, 1), 7.4, 9.4, 1.35, gs) for i in (24, 58)]; nieten_auf(p, q, (8, 40, 76, 100), 1.6, gs)
# ---- Umhang und gewickelter Kragen
GOLD = np.array([.60, .50, .27])
def stoff(Lh, Lw, seed, dichte=260, saum=None, risse=(), hell=.98, tal=None):
    """Gewebe mit hellen gezogenen Fäden, zum Saum hin dichter; risse = (u, v, halbe Breite, halbe Höhe) als Anteile der Fläche"""
    k = tuchkachel(BT, TUCH, Lh, Lw, hell)
    def male(h, w, mt):
        r = np.random.default_rng(seed); c = k(h, w, mt)*np.exp(.17*rausch(h, w, r, (5, .7), (18, .6))+.13*flaechenrausch(h, w, mt, r, (.03, .8), (.012, .5)))[..., None]; c = c if tal is None else c*np.interp(cv2.resize(tal.astype('f4'), (w, h), interpolation=cv2.INTER_LINEAR), [-1, -.4, .5, 1], [.50, .74, 1.02, 1.16])[..., None]; M = np.zeros((h, w), 'f4'); nn = int(dichte*Lh*Lw/.5*.6)
        for i in range(nn):
            v = r.random() if i % 40 == 0 else 1-r.random()**2.2*.20; x, y = r.random()*w, v*h; an = r.normal(0, .8)+np.pi/2*(r.random() < .5); l = r.uniform(.004, .017)/mt; t = np.linspace(-1, 1, 7); b = r.normal(0, .35)
            cv2.polylines(M, [np.int32(np.stack([x+l*(t*np.cos(an)-b*t*t*np.sin(an)), y+l*(t*np.sin(an)+b*t*t*np.cos(an))], -1)*8)], False, float(r.uniform(.45, 1)), max(1, int(round(.0011/mt))), cv2.LINE_AA, 3)
        yy, xx = np.mgrid[0:h, 0:w]; vv, uu = yy/(h-1), xx/(w-1); ra = np.clip(1-(1-vv)*Lh/.013, 0, 1)*np.clip(.55+.8*rausch(h, w, r, (90, .8)), 0, 1)
        for u0, v0, a, b in risse: d = np.sqrt(((uu-u0)/a)**2+((vv-v0)/b)**2); ra = np.maximum(ra, np.exp(-((d-1.08)/.16)**2)*.9)
        q = np.clip(np.maximum(M, ra*.85), 0, 1)[..., None]; return np.clip(c*(1-q)+GOLD*q, .02, .9)
    def mehr(h, w, c):      # grobe Wolle: Köper, Knötchen, Zugfalten
        r = np.random.default_rng(seed+7); mt = Lh/h; X = np.arange(w)[None]*Lw/w; Y_ = np.arange(h)[:, None]*Lh/h; return (.00035*np.sin(2*np.pi*(X+Y_)/.009)+.00045*np.clip(flaechenrausch(h, w, mt, r, (.007, 1.)), -.5, 2)+.0011*flaechenrausch(h, w, mt, r, (.022, .7), (.05, .8))).astype('f4')
    return dict(male=male, mehr=mehr)
def falten(ph, sch=1.35): q = .5+.5*np.sin(ph); return 2*q**sch-1      # runde Rücken, schmale Täler
def umhang():
    BR = [(196, 66), (212, 82), (235, 91), (280, 97), (400, 107), (500, 119), (600, 131)]; HI = [(196, -42), (212, -58), (235, -74), (280, -84), (400, -92), (500, -96), (600, -99)]; VO = [(196, 6), (300, -14), (500, -20)]
    global UB, UH, UV; UB, UH, UV = BR, HI, VO
    def mantel(w_, y, ab=0.): c = np.cos(w_); br, hi, vo = ip(y, BR)+ab, ip(y, HI)-ab, ip(y, VO); return W(br*np.sign(w_)*np.abs(np.sin(w_))**.86, np.where(c > 0, vo+(hi-vo)*np.abs(c)**.7, vo+26*np.abs(c)), y)
    def gc(P): lat, fwd, y = B.pix(P); a, b, c_ = sm(y, 235, 300), sm(y, 310, 385), sm(y, 395, 450); return {'chest': 1-a, 'capeA': a*(1-b), 'capeB': a*b*(1-c_), 'capeC': a*b*c_}
    def legen(nm, w_, y, f, ab, risse, dichte, seed):
        P0 = mantel(w_, y, ab); n = normal(P0); q = n*(P0-W(0*y, -20+0*y, y)); s_ = 1 if q[len(q)//2:].sum() > 0 else -1; P = P0+n*s_*(f*m)[..., None]; Lh, Lw = mass(P); t = add(nm, P, {}, 'tuch', gc, seite=s_, team=tuchteam, rel=1.7, dicht=1.2, **stoff(Lh, Lw, seed, dichte, risse=risse, tal=np.clip(f/max(np.abs(f).max(), 1e-6)*1.15, -1, 1))); t.risse = risse; H.futter(t, 1.8, (.05, .17, .155), team=1.); G.T[-1].risse = risse
    nv, nu = 220, 460; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv)[:, None]; w_ = u*np.radians(104)
    hem = np.interp(u, [-1, -.86, -.74, -.60, -.45, -.33, -.2, -.05, .08, .2, .34, .46, .6, .74, .87, 1], [430, 452, 424, 446, 418, 438, 412, 436, 414, 452, 420, 440, 414, 438, 420, 446])+zacken(u, 34, 9, 5)+zacken(u, 100, 7, 8); y = 196+(hem-196)*v
    legen('umhang', np.broadcast_to(w_, y.shape), y, (5.0*falten(u*2*np.pi*5.6+.5*np.sin(y/70)+.8*np.sin(u*4))+.9*np.sin(u*47+y/40))*ip(y, [(196, .05), (240, .25), (320, .8), (440, 1.35)]), 0., ((.80, .69, .010, .055), (.765, .83, .007, .03), (.13, .80, .008, .035), (.27, .885, .007, .04), (.44, .90, .009, .035)), 420, 5)
    # lange Bahnen an beiden Seiten, unter der zerrissenen Lage
    for sd, g in (('L', 1), ('R', -1)):
        nu = 200; u = np.linspace(0, 1, nu); v = np.linspace(0, 1, 230)[:, None]; w_ = g*np.radians(47+55*u); hem = np.interp(u, [0, .15, .32, .5, .68, .85, 1], [520, 552, 538, 572, 556, 578, 560])+zacken(u, 9, 9, 15+g)+zacken(u, 30, 6, 18+g); y = 300+(hem-300)*v
        legen('bahn'+sd, np.broadcast_to(w_, y.shape), y, 3.6*falten(u*2*np.pi*3.2+.5*np.sin(y/60+g))*ip(y, [(300, .2), (430, .8), (580, 1.4)]), -5., ((.42, .80, .022, .035), (.72, .88, .016, .03)), 300, 25+g)
    # überhängende Kragenfalten im Rücken, laufen in der Mitte spitz zu
    u = np.linspace(-1, 1, 260); v = np.linspace(0, 1, 120)[:, None]; hem = 299-84*np.abs(u)**1.25+3*np.exp(-(u/.05)**2)+1.6*zacken(u, 20, 1.2, 3); y0 = 186+4*np.abs(u); y = y0+(hem-y0)*v; w_ = u*np.radians(82)*np.ones_like(y); f = 3.+(2.9+1.3*np.sin(u*4+v*5))*falten(2*np.pi*(1.9*v+.34*u+.20*np.sin(u*4.2+1)+.07*np.sin(u*9+v*5))-1.2, 1.4)*np.clip(v*4, 0, 1)*(1-.45*np.abs(u))-4.5*np.clip((v-.94)/.06, 0, 1)**2; P0 = mantel(w_, np.maximum(y, 196), 2.); P0 = W(*B.pix(P0)[:2], y); n = normal(P0); s_ = 1 if n[60:, 120:140, 0].mean() < 0 else -1; P = P0+n*s_*(f*m)[..., None]; Lh, Lw = mass(P); t = add('ueberwurf', P, {}, 'tuch', fest('chest'), seite=s_, team=tuchteam, rel=1.6, dicht=1.2, **stoff(Lh, Lw, 77, 300, tal=np.clip((f-2.4)/3.4, -1, 1))); H.futter(t, 1.6, (.05, .17, .155), team=1.)
    # Kragen: ein loses Tuch um Hals und Schultern; die Falten laufen schräg, vereinen sich und enden am Saum, statt Ringe zu bilden
    a = np.linspace(-np.pi, np.pi, 420)+np.pi; v = np.linspace(0, 1, 170)[:, None]; gk = fest('chest'); c, s = np.cos(a), np.sin(a); pr = lambda i: np.interp(v, [0, .32, .68, 1], [q[i] for q in ((36, 33, -35, 193, 176, 170), (57, 50, -49, 212, 182, 178), (79, 62, -60, 230, 197, 196), (92, 68, -69, 252, 220, 226))])
    rx, vo, hi, yv, ys, yh = [pr(i) for i in range(6)]; q = np.clip(c, 0, 1)**1.6; h = np.clip(-c, 0, 1)**1.4; hem = (zacken(np.linspace(0, 1, 420), 26, 3.5, 41)*np.minimum(1, np.minimum(np.arange(420), np.arange(420)[::-1])/20)+3*np.sin(a*2+1))*v**6
    y = ys+(yv-ys)*q+(yh-ys)*h+2.5*np.sin(a*3+.8)*v+hem; P0 = W(rx*np.sign(s)*np.abs(s)**.92, np.where(c > 0, vo, -hi)*np.sign(c)*np.abs(c)**.85, y)
    ph = 2*np.pi*(2.7*v+.42*np.sin(a+.7)+.20*np.sin(2*a+1.9)+.09*np.sin(3*a+.4)*v+.05*np.sin(5*a+v*6)); st = (5.4+2.6*np.sin(2*a+4*v+.5)+1.5*np.sin(3*a-5*v))*np.clip(v/.10, 0, 1)*np.clip((1-v)/.10, .15, 1); f = 5+st*falten(ph, 1.5)+1.5*np.sin(2*np.pi*(4.9*v+.55*np.sin(a-1.1)+.3*np.sin(3*a)))*np.clip(v*5, 0, 1)*np.clip((1-v)*6, 0, 1)
    n = normal(P0); s_ = 1 if (n*(P0-W(0*y, 0*y, y+30))).sum() > 0 else -1; P = P0+n*s_*(f*m)[..., None]; P[:, -1] = P[:, 0]; Lh, Lw = mass(P); t = add('kragen', P, {}, 'tuch', gk, seite=s_, team=tuchteam, rel=1.7, dicht=1.2, **stoff(Lh, Lw, 91, 260, tal=np.clip((f-5)/7, -1, 1))); H.futter(t, 1.8, (.04, .16, .15), team=1.)
    # ausgerissener Zipfel über der rechten Brust
    u = np.linspace(0, 1, 110); v = np.linspace(0, 1, 60)[:, None]; hem = np.interp(u, [0, .25, .5, .8, 1], [246, 262, 268, 258, 244])+zacken(u, 6, 6, 3); y = 226+(hem-226)*v; lat = -52+44*u; P = W(lat, vorne(lat, np.maximum(y, 240), 11.)+2.*np.sin(u*14), y); t = add('zipfel', P, {}, 'tuch', gk, seite=1 if normal(P)[..., 0].mean() > 0 else -1, team=tuchteam, rel=1.5, quelle=BT, kachel=tuchkachel(BT, TUCH, .11, .13)); H.futter(t, 1.4, (.05, .17, .155), team=1.)
# ---- Helm, Hals, Bart
HW = [(96, .6), (97.5, 5), (101, 12), (106, 19), (112, 25), (119, 30), (126, 33), (134, 34), (150, 33.6), (166, 32.4), (184, 30)]
def helm(a, y, ab=0.): w = ip(y, HW)+ab; c, s = np.cos(a), np.sin(a); e = 2/2.1; kiel = 4.2*np.exp(-(np.abs(a)/.16)**1.2)*np.clip((y-100)/30, 0, 1); return W(w*np.sign(s)*np.abs(s)**e, 3+np.where(c > 0, 1.17, 1.13)*w*np.sign(c)*np.abs(c)**e+kiel, y)
def kopf():
    gh = fest('head'); a = np.linspace(-np.pi, np.pi, 240); mitte = lambda y: W(0*y, 3+0*y, y); kante = lambda a: 163+20*np.exp(-(np.abs(a)/.50)**1.7)-5*np.clip((np.abs(a)-1.7)/1.2, 0, 1)
    v = np.linspace(0, 1, 120)[:, None]; y = 96+(kante(a)-1-96)*v**.9; P = helm(np.broadcast_to(a, y.shape), y); add('helm', P, {}, 'silber', gh, ref=mitte(y), dicht=1.3, **EIS(61, .8)); add('helm_i', P*1-.012*un(P-mitte(y)), {}, 'futter', gh, seite=-1 if (normal(P)*(P-mitte(y))).sum() > 0 else 1, farbe=(.05, .045, .04), dicht=.15)
    # Gesichtsplatte bis zum Kinn, Sehschlitz als echte Vertiefung
    b = np.linspace(-1.78, 1.78, 260); y0 = 127.; ys = np.unique(np.r_[np.linspace(0, .06, 6), np.linspace(.06, .14, 10), np.linspace(.14, .30, 24), np.linspace(.30, 1, 70)])[:, None]; y = y0+(kante(b)+1.5-y0)*ys; hoehe = y0+(y-y0)*1.; sl = sm(np.minimum(hoehe-131.6, 138.8-hoehe), -.5, .5)*sm(1.02-np.abs(b), -.03, .03); P = helm(np.broadcast_to(b, y.shape), y, 2.6); P = P-un(P-mitte(y))*(sl*7.*m)[..., None]; sl_ = sl.astype('f4'); ei = EIS(63, .8); mal = ei.pop('male')
    def male(h, w, mt): c = mal(h, w, mt); s = cv2.remap(sl_, *[q.astype('f4') for q in np.meshgrid(np.linspace(0, sl_.shape[1]-1, w), np.linspace(0, sl_.shape[0]-1, h))], cv2.INTER_LINEAR)[..., None]; return c*(1-.97*np.clip(s*1.6, 0, 1))
    H.platte('visier', P, {}, gh, dick=2.4, ref=mitte(y), art='silber', wulst=.9, breite=.006, male=male, dicht=1.6, ton=1., **ei)
    p = helm(a, 126.5+0*a, 3.2); n = un(p-mitte(126.5+0*a)); n[:, 2] = .15; band('helmband', p, un(n), 10.5, gh, 65, dick=2.6, alle=15, r=2.6)
    k = np.linspace(0, 1, 70); y = 96.2+27.8*k**1.7; vo, hi = [helm(q+0*k, y, .8) for q in (0., np.pi)]; p = np.concatenate([vo[::-1], hi[1:]]); p[:, 1] = 0; p = g1(p, 1.5, axis=0, mode='nearest'); n = un(p-W(0, 3, 128)); H.riemen('helmgrat', p, n, 5.2, 4., gh, art='silber', kante=False, **EIS(67, .5))
    b = np.linspace(-.99, .99, 120); y = np.linspace(132.2, 138.2, 6)[:, None]; P = helm(np.broadcast_to(b, (6, 120)), y, 1.2); add('schlitz', P, {}, 'futter', gh, seite=1 if normal(P)[..., 0].mean() > 0 else -1, farbe=(.012, .011, .010), dicht=.5)
    for sd in (1, -1):
        for y in (143, 156): q = helm(np.array([sd*1.66]), np.array([float(y)]), 3.6)[0]; H.niete(q, un((q-W(0, 3, y))[None])[0], 2., {'head': 1.})
    # Kettenhaube am Hals
    y = np.linspace(158, 212, 70)[:, None]; r = ip(y, [(158, 29), (180, 30), (195, 34), (212, 42)]); P = W(r*np.sin(a), 2+r*1.05*np.cos(a), y); H.kette('halskette', P, lambda P: (lambda q: {'head': (1-q)*.5, 'neck': .5+0*q-.5*np.clip(q*2-1, 0, 1), 'chest': np.clip(q-.0, 0, 1)*.5+.5*np.clip(q*2-1, 0, 1)*.5})(sm(B.pix(P)[2], 170, 206)), ring=5.0)
    # schmaler, einmal gebundener Bart
    rg = np.random.default_rng(9); gb = lambda P: (lambda q: {'jaw': 1-q, 'beard': q})(sm(B.pix(P)[2], 192, 212)); ax = CubicSpline([176, 190, 206, 222, 240, 262], [(0, 38), (0, 57), (0, 73), (.5, 84), (1., 87), (1.5, 88)])
    for j in range(150):
        w = rg.uniform(-np.pi, np.pi); q = math.sqrt(rg.uniform(0.05, 1)); ye = rg.uniform(236, 256) if q > .6 else rg.uniform(250, 264); y = np.linspace(175, ye, 46); R = np.interp(y, [175, 184, 198, 206, 214, 228, 244, 264], [11, 11.5, 8.5, 4.4, 8.2, 10.5, 8, 2.]); c = ax(y); wx, wy = np.cos(w), np.sin(w); wl = 1.5*np.sin(y/6.5+rg.uniform(0, 6))*np.clip(np.abs(y-206)/14, 0, 1); H.straehne(W(c[:, 0]+R*q*wx+wl, c[:, 1]+R*q*wy*.75+wl*.4, y), np.array([1.7, 1.9, 1.6, 1.9, 1.7, 1.2, .2])*rg.uniform(.8, 1.2), rg.uniform(.25, .95), gb, weg=(9, .02, .010)[j % 3])
    c = ax(206); t = np.linspace(0, 2*np.pi*3, 90); H.seil('bartband', W(c[0]+6.4*np.cos(t), c[1]+5.2*np.sin(t), 203+6*t/t[-1]), 1.7, fest('beard'), n=12, hell=.8)
# ---- Arme
AO, AU = np.array([-166., 116, 38]), np.array([-52., 98, 486.])
def achse(t): return AU+(AO-AU)*np.asarray(t, float)[..., None]
def bei(y): return achse(np.array((486-y)/448.))
HR_, HL_ = bei(274.), bei(345.)
ARM = dict(L=dict(S=(106, -10, 246), E=(103, 40, 362), H=(-34, 95, 346)), R=dict(S=(-106, -10, 246), E=(-156, 12, 360), H=(-117, 82, 294)))
def roehre(pts, r, n=90, k=90, quer=(1, 0, 0)): p = W(*bezier(pts, k).T); return rohr(p, np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(r)), r)*m, n, None, quer), p
def arme():
    for sd, sg in (('L', 1), ('R', -1)):
        S, E, K_ = (np.array(ARM[sd][k], float) for k in 'SEH'); ri = un((W(*K_)-W(*S))[None])[0]; ga = lambda P, E=E, ri=ri, sd=sd: (lambda q: {'arm'+sd: 1-q, 'fore'+sd: q})(sm((P-W(*E))@ri, -.055, .055)); gf = fest('fore'+sd)
        P, p = roehre([S+[0, 0, -16], S+(E-S)*.45+[sg*3, -4, 0], E+[sg*2, -10, 4], E+(K_-E)*.18+[0, -5, 4], E+(K_-E)*.42], [12, 29, 34, 35, 33, 28], 130, 110); fa = 1+.045*np.sin(np.arange(110)/110*34)*np.clip((np.arange(110)-40)/30, 0, 1); P = p[:, None]+(P-p[:, None])*fa[:, None, None]; H.kette('kettenarm'+sd, P, ga, ring=5.8)
        # Armschiene: vier übereinandergreifende Eisenreifen, oben breite Stulpe
        k = np.linspace(0, 1, 200); ce = W(*(E+(K_-E)*np.interp(k, [0, 1], [.04, 1.0])[:, None]).T); st = np.array([0, .20, .24, .50, .54, .80, .84, 1.0]); r = np.interp(k, [0, .16, .5, 1], [38, 36.5, 30.5, 25.5])+1.7*(1-((k*3.9) % 1))-.4; P = rohr(ce, r*m, 120, None, (0, 0, 1)); add('armschiene'+sd, P, {}, 'silber', gf, ref=ce[:, None], dicht=1.35, **EIS(71+sg, .5)); add('armschiene_i'+sd, ce[:, None]+(P-ce[:, None])*.93, {}, 'futter', gf, seite=1 if (normal(P)*(P-ce[:, None])).sum() < 0 else -1, farbe=(.05, .045, .04), dicht=.15)
        ax = un((ce[-1]-ce[0])[None])[0]; q1 = un(np.cross(ax, [0, 0, 1.])[None])[0]; q2 = np.cross(ax, q1); th = np.linspace(-np.pi, np.pi, 130); q = np.cos(th)[:, None]*q1+np.sin(th)[:, None]*q2
        for j, (t0, br) in enumerate(((.05, 13), (.92, 11))): i = int(t0*199); band(f'armband{j}{sd}', ce[i]+q*(r[i]+.6)*m, q, br, gf, 75+j+sg, alle=23, r=3.2)
        for t0 in (.36, .62): i = int(t0*199); [H.niete(ce[i]+q[g]*(r[i]+.2)*m, q[g], 2., {'fore'+sd: 1.}) for g in range(4, 126, 21)]
        faust(sd, sg, HL_ if sd == 'L' else HR_, K_)
def faust(sd, sg, mitte, K_):
    """Panzerhand um den Schaft: vier geschuppte Finger, Daumen, Handrücken"""
    c = W(*mitte); Z = un((W(*bei(200.))-W(*bei(300.)))[None])[0]; d = W(*K_)-c; X = un((d-Z*(d@Z))[None])[0]; Y = np.cross(Z, X); Y = Y if Y[0] > 0 else -Y; gh = fest('hand'+sd); rs = 14.2; rf = 6.9; R = rs+rf-.6
    for i in range(4):
        z = (1.5-i)*13.2; w = np.radians(np.linspace(8, 232-6*abs(i-1.2), 90)); p = c+(np.cos(w)[:, None]*X+np.sin(w)[:, None]*Y)*(R+1.2*np.exp(-((w-np.radians(48))/.35)**2))[:, None]*m+Z*z*m; k = np.linspace(0, 1, 90); r = rf*(1.02+.30*(1-((k*4.4+.15) % 1))-.15)*np.interp(k, [0, .85, 1], [1.03, .93, .55]); add(f'finger{i}{sd}', rohr(p, r*m, 30, None, tuple(Z)), {}, 'silber', gh, ref=p[:, None], dicht=1.2, **EIS(81+i+4*(sg > 0), .3)); H.niete(p[17]+(p[17]-c-Z*z*m)/np.linalg.norm(p[17]-c-Z*z*m)*(rf+.2)*m, un((p[17]-c-Z*z*m)[None])[0], 3.1, {'hand'+sd: 1.})
        for q_ in (.17, .40, .62):      # aufgebogene Ränder der Fingerplatten
            j = int(q_*89); er = un((p[j]-c-Z*z*m)[None])[0]; ph = np.linspace(-np.pi, np.pi, 40); ri = p[j]+(np.cos(ph)[:, None]*er+np.sin(ph)[:, None]*Z)*(r[j]+.7)*m; add(f'fingerrand{i}{int(q_*100)}{sd}', rohr(ri, 1.15*m, 10, None, tuple(np.cross(er, Z))), {}, 'silber', gh, ref=ri[:, None], farbe=(.36, .325, .30), dicht=.8)
    w = np.radians(np.linspace(-6, -118, 60)); k = np.linspace(0, 1, 60); p = c+(np.cos(w)[:, None]*X+np.sin(w)[:, None]*Y)*(R+1.)*m+Z*((14+10*np.sin(k*np.pi*.8))*m)[:, None]; add('daumen'+sd, rohr(p, 7.4*(1+.12*(1-((k*4) % 1)))*np.interp(k, [0, .85, 1], [1.1, .95, .55])*m, 28, None, tuple(Z)), {}, 'silber', gh, ref=p[:, None], dicht=1.1, **EIS(91, .3))
    k = np.linspace(0, 1, 80); A = W(*K_)+un(d[None])[0]*12*m; E_ = c+X*(rs+5)*m+Y*(8.5*m); p = A+(E_-A)*k[:, None]+Y*(3.*np.sin(np.pi*k)*m)[:, None]; hz = np.interp(k, [0, .25, .7, 1], [21.5, 24, 28, 28])*(1-.65*np.clip((k-.93)/.07, 0, 1)**2); hy = np.interp(k, [0, .3, .8, 1], [20.5, 17.5, 14.5, 11])*(1-.65*np.clip((k-.93)/.07, 0, 1)**2); th = np.linspace(-np.pi, np.pi, 90); e = 2/2.7; cs, sn = np.cos(th), np.sin(th); cs, sn = np.sign(cs)*np.abs(cs)**e, np.sign(sn)*np.abs(sn)**e; P = p[:, None]+(hz[:, None]*cs*m)[..., None]*Z+(hy[:, None]*sn*m)[..., None]*Y; add('handruecken'+sd, P, {}, 'silber', gh, ref=p[:, None], dicht=1.25, **EIS(93+sg, .45))
    for k_, z in ((.42, 15), (.42, -15), (.78, 20), (.78, 0), (.78, -20)): i = int(k_*79); H.niete(p[i]+Z*z*m+Y*hy[i]*(1-abs(z/hz[i])**2.7)**(1/2.7)*m, Y, 3.4, {'hand'+sd: 1.})
# ---- Schultern
# Gruppen aus einer großen und vielen kleinen, nie zwei gleiche nebeneinander (sonst liest man Augen)
POCK = ((.20, .60, 8.5), (.27, .69, 5.5), (.18, .72, 4), (.33, .75, 6.8), (.40, .81, 4.2), (.26, .80, 3.6), (.47, .85, 3.2), (.13, .52, 3.6), (.72, .83, 7), (.79, .78, 4.6), (.65, .86, 4), (.84, .70, 3.4))
POCKH = ((.72, .70, 7.5), (.79, .62, 5), (.66, .78, 4.4), (.83, .53, 3.6), (.59, .82, 3.4), (.28, .80, 5.5), (.35, .83, 3.8))
def schultern():
    for sd, sg in (('L', 1), ('R', -1)):
        gp = lambda P, sd=sd: {'chest': np.full(P.shape[:-1], .52), 'arm'+sd: np.full(P.shape[:-1], .48)}
        # Bogen über der Schulter; Unterkante läuft außen spitz zu wie im Bild
        X = np.linspace(-1, 1, 180); v = np.linspace(0, 1, 120)[:, None]
        def pl(X, v, ab=0.): s = np.maximum(np.clip(1-np.abs(X)**2.5, 0, 1)**.5, .34); ga = np.radians(-16+v*108); unten = 290+7*np.cos(X*np.pi*.5)-6*np.abs(X); y = unten-s*(92+ab)*np.cos(ga)*1.02+2; lat = 95+(.58+.42*s)*(63+ab)*np.sin(ga)*(1+.05*np.exp(-((v-1)/.10)**2))-8*np.abs(X)**2.2; return W(sg*lat, -8+(64+ab)*X, y)
        P = pl(np.broadcast_to(X, (120, 180)), v); c = W(sg*84, -8, 292); s_ = 1 if (normal(P)*(P-c)).sum() > 0 else -1; schale('schulter'+sd, P, gp, 101+sg, dick=3.6, seite=s_, kratz=((.66, .42, .46, .72, .0045), (.74, .46, .64, .60, .003))); N_ = normal(P)*s_
        gq = {'chest': .52, 'arm'+sd: .48}; [H.pocke(P[int(119*b), int(179*a)], N_[int(119*b), int(179*a)], r_, gq, .8) for a, b, r_ in POCK]
        for nm, p, n in (('u', P[-5], N_[-5]), ('o', P[4], N_[4]), ('v', P[3:-3, -6], N_[3:-3, -6]), ('h', P[3:-3, 5], N_[3:-3, 5])): band(f'schulterband_{nm}{sd}', p, n, 11, gp, 105+sg, dick=3.2, alle=19, r=3.2)
        q = np.linspace(0, 1, 40)[:, None]; X2 = np.linspace(-1, 1, 130); s = np.maximum(np.clip(1-np.abs(X2)**3, 0, 1)**.5, .5); y = 276+(33-3*np.abs(X2)+3*np.cos(X2*3))*q; P2 = W(sg*(95+(54+4*q)*s), -8+50*X2, y); s2 = 1 if (normal(P2)*(P2-W(sg*80, -8, 300))).sum() > 0 else -1; g2 = fest('arm'+sd); schale('schulter2'+sd, P2, g2, 109+sg, seite=s2); band('schulter2rand'+sd, P2[-5], normal(P2)[-5]*s2, 8, g2, 111+sg, alle=20)
# ---- Seile und Anker
def seile():
    gs = lambda P: (lambda y: (lambda b, c: {'chest': b, 'spine': (1-b)*c, 'hips': (1-b)*(1-c)})(sm(y, 385, 325), sm(y, 455, 405)))(B.pix(P)[2])
    def g_seil(P):      # im Rücken geht das Seil mit dem Umhang mit, sonst verschwindet es darunter, sobald er sich bückt
        lat, fwd, y = B.pix(P); r = .92*sm(-fwd, 30, 74); q = gs(P); a, b, c_ = sm(y, 235, 300), sm(y, 310, 385), sm(y, 395, 450); return {'chest': (1-r)*q['chest']+r*(1-a), 'spine': (1-r)*q['spine'], 'hips': (1-r)*q['hips'], 'capeA': r*a*(1-b), 'capeB': r*a*b*(1-c_), 'capeC': r*a*b*c_}
    def hin(lat, y): q = np.clip(abs(lat)/ip(y, UB), 0, .985)**(1/.86); return ip(y, UV)+(ip(y, UH)-ip(y, UV))*(1-q*q)**.35      # Fläche des Umhangs
    for j in range(3):
        d = (j-1)*13.; V = [(60+d*.8, 246), (36+d*.8, 290), (10+d*.8, 330), (-24+d*.7, 368), (-60+d*.6, 403), (-84+d*.3, 424+d*.5)]; vo = [(x, vorne(x, y, 14.)+(12 if y < 250 else 0), y) for x, y in V]; R = [(x, hin(x, y)-ab, y) for x, y, ab in ((-88, 432-d*.6, 9), (-64-d*.4, 408-d*.8, 11), (-30-d*.5, 366-d*.8, 11.5), (8-d*.6, 318-d*.8, 11.5), (46-d*.6, 264-d*.8, 13), (74-d*.4, 224-d*.6, 14))]
        H.seil(f'seil{j}', W(*bezier([(88+d*.7, 50, 207), (78+d*.75, 68, 222)]+vo+[(-100, 12, 438+d*.4), (-101, -22, 440-d*.2)]+R+[(90+d*.7, -42, 197), (92+d*.8, -4, 189.5), (91+d*.75, 28, 193), (88+d*.7, 50, 207)], 460).T), 6., g_seil, zu=(0, 0))
def anker():
    f = fest('itemR'); Zv = un((W(*achse(1.))-W(*achse(0.)))[None])[0]; U = np.array([0, 1., 0]); U = un((U-Zv*(U@Zv))[None])[0]; N_ = np.cross(U, Zv); N_ = N_ if N_[0] > 0 else -N_; T = W(*achse(1.)); ort = lambda u, v, n=0.: T+U*(np.asarray(u, float)*m)[..., None]-Zv*(np.asarray(v, float)*m)[..., None]+N_*(np.asarray(n, float)*m)[..., None]
    k = np.linspace(0, 1, 200); v = 62+k*400; p = ort(0*v, v); add('schaft', rohr(p, np.interp(k, [0, .12, 1], [17.5, 15.2, 13.2])*(1+.012*np.sin(k*47))*m, 70, None, tuple(U)), {}, 'silber', f, ref=p[:, None], dicht=1.2, glanz=(.36, .62), **EIS(121, .8, rost=1.2))
    # Arme: rautenförmiger Querschnitt; innen (zum Kopf) Widerhaken, außen abgebrochen
    def arm(nm, weg, br, di, endu=None, zu=True):
        s = np.linspace(0, 1, 150); q = CubicSpline(np.linspace(0, 1, len(weg)), np.array(weg, float))(s); tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); nr = np.stack([-tg[:, 1], tg[:, 0]], -1); b = np.interp(s, np.linspace(0, 1, len(br)), br); d = np.interp(s, np.linspace(0, 1, len(di)), di); th = np.linspace(-np.pi, np.pi, 70); e = 2/1.62; C, S_ = np.sign(np.cos(th))*np.abs(np.cos(th))**e, np.sign(np.sin(th))*np.abs(np.sin(th))**e; uv = q[:, None]+nr[:, None]*(b[:, None]*C)[..., None]
        if endu is not None: uv = uv+tg[:, None]*(np.clip((s[:, None]-.80)/.2, 0, 1)**2*endu(C, S_))[..., None]
        P = ort(uv[..., 0], uv[..., 1], d[:, None]*S_)
        if zu: P = np.concatenate([P, P[-1:]*.45+P[-1:].mean(1, keepdims=True)*.55, P[-1:]*.02+P[-1:].mean(1, keepdims=True)*.98])
        c = ort(q[:, 0], q[:, 1]); c = np.concatenate([c, c[-1:], c[-1:]]) if zu else c; add(nm, P, {}, 'silber', f, ref=c[:, None], dicht=1.3, glanz=(.36, .62), **EIS(123, .9, rost=1.3)); return q
    for sg, nm in ((1, 'I'), (-1, 'A')):
        weg = [(-sg*4, 44), (sg*26, 47), (sg*54, 58), (sg*76, 80), (sg*88, 110), (sg*(90 if sg < 0 else 86), 140 if sg < 0 else 158)]; r = np.random.default_rng(5); za = r.uniform(-5, 6, 12)
        arm('anker'+nm, weg, [30, 30, 25, 21, 17.5, 15.5] if sg < 0 else [30, 30, 25, 21, 15, .8], [15, 16, 15, 13.5, 12.5, 11.5] if sg < 0 else [15, 16, 15, 13.5, 10, .8], endu=(lambda C, S_: np.interp((np.arctan2(S_, C)+np.pi)/(2*np.pi)*11, np.arange(12), np.r_[za[:11], za[0]])*1.) if sg < 0 else None)
        if sg > 0: arm('widerhaken', [(90, 140), (76, 131), (67, 121), (61, 109)], [7, 6.5, 3.6, .5], [5, 5., 3.2, .5])      # ein Widerhaken nach innen
    s = np.linspace(0, 1, 90); th = np.linspace(-np.pi, np.pi, 80); e = 2/1.5; C, S_ = np.sign(np.cos(th))*np.abs(np.cos(th))**e, np.sign(np.sin(th))*np.abs(np.sin(th))**e; v = s*98; b = CubicSpline([0, 8, 16, 25, 36, 52, 74, 98], [.4, 5, 11, 23, 42, 47, 30, 16])(v); d = np.interp(v, [0, 8, 20, 50, 98], [.4, 5, 11, 17.5, 16]); P = ort(b[:, None]*C, v[:, None], d[:, None]*S_); add('krone', P, {}, 'silber', f, ref=ort(0*v, v)[:, None], dicht=1.3, glanz=(.36, .62), **EIS(125, .9, rost=1.3))
    # Stock aus Holz mit zwei Eisenschellen
    x = np.linspace(-1, 1, 160); th = np.linspace(-np.pi, np.pi, 120); e = 2/6.; C, S_ = np.sign(np.cos(th))*np.abs(np.cos(th))**e, np.sign(np.sin(th))*np.abs(np.sin(th))**e; r = np.clip((1-np.abs(x))/.035, 0, 1); ru = .62+.38*np.sqrt(np.clip(1-(1-r)**2, 0, 1)); v0 = 460.; P = ort(106*x[:, None]+0*C, v0+21*ru[:, None]*C*(1+.02*np.sin(x*9))[:, None], 18*ru[:, None]*S_); mi = ort(106*x, v0+0*x); rg = np.linspace(1.005, .02, 8)[:, None, None]; [add(f'stirn{i}', mi[i]+(P[i][None]-mi[i])*rg, {}, 'holz', f, ref=mi[80], farbe=(.235, .175, .128), dicht=.8) for i in (0, -1)]; hol = holztex(5)
    def quer(h, w, mt): c, z = hol(w, h, mt); return np.transpose(c, (1, 0, 2)), z.T
    P = P.transpose(1, 0, 2); add('stock', P, {}, 'holz', f, ref=mi[None], dicht=1.2, **dict(male_mit(lambda h, w, mt: hol(h, w, mt) if False else (lambda a: (a[0].transpose(1, 0, 2), a[1].T))(hol(w, h, mt)), 1.1), rel=.25))
    for sg in (-1, 1):
        t = np.linspace(-np.pi, np.pi, 120); C, S_ = [np.sign(q)*np.abs(q)**e for q in (np.cos(t), np.sin(t))]; p = ort(sg*62+0*t, v0+21.8*C, 18.8*S_); H.riemen(f'schelle{sg}', p, un(p-ort(np.array(sg*62.), np.array(v0)))*1., 19, 3.2, f, art='silber', kante=False, **EIS(131+sg, .8)); [H.niete(ort(np.array(sg*62.), np.array(v0), s_*21.8), N_*s_, 5., {'itemR': 1.}) for s_ in (1, -1)]
    # Tauwicklungen und loses Ende
    def wickel(nm, v0, v1, n, r, R): t = np.linspace(0, 2*np.pi*n, 60*n); v = np.interp(t, [0, t[-1]], [v0, v1]); R_ = R+.9*np.sin(t*.5+1); H.seil(nm, ort(R_*np.cos(t), v+3.*np.sin(t+.6), R_*np.sin(t)), r, f, zu=(1, 1))
    wickel('wicklung_o', 168, 206, 4, 6.4, 20.5); wickel('wicklung_o2', 178, 199, 1, 6.2, 30.); wickel('wicklung_u', 374, 434, 5, 6.6, 19.6); wickel('wicklung_u2', 396, 418, 1, 6.2, 29.)
    H.seil('ende', ort(*np.array(bezier([(18, 418, 14), (30, 436, 22), (33, 470, 26), (30, 520, 25), (34, 560, 22), (30, 590, 21)], 80)).T), 6.2, f)
for fn in (koerper, guertel, huefte, beine, umhang, kopf, arme, schultern, seile, anker): fn()
H.pockton = .8; H.streuteile(); H.haare((.17, .125, .09), (.56, .45, .345))
G.ohne_ao = tuple(t.name for t in G.T if t.name.startswith(('schaft', 'anker', 'spitze', 'krone', 'stock', 'stirn', 'schelle', 'wickl', 'ende'))); G.ao_min = lambda n: .5 if n.startswith(('schlitz', 'finger')) else .42 if n.startswith(('ketten', 'seil', 'hals')) else .22
if __name__ == '__main__' and 'maße' not in sys.argv:
    G.lage(); G.malen('ohneao' not in sys.argv); G.schreiben(HIER+'/aus', {'schnell': .009} if SCHNELL else {'voll': .0042})
    if 'spiel' in sys.argv: import paket; G.schale = (.43, 1.2, 1.6); G.normal = 1.3; G.tuchk = .95; G.spiel = lambda t: (.78, 1) if t.name.startswith(('seil', 'trage', 'wickl', 'ende', 'knoten', 'quast')) else (.72, 1) if t.name.startswith(('schulterL', 'schulterR')) else None; paket.bauen(G, HIER+'/aus', RIG, 'HE_Anchor', (165000, 92000, 49000, 27000, 14500))
if 'maße' in sys.argv:
    for t in G.T:
        a, b = t.P.reshape(-1, 3).min(0), t.P.reshape(-1, 3).max(0)
        if (b-a).max() > 1.7 or b[2] > 2.7 or not np.isfinite(t.P).all(): print('!!', t.name, a.round(2), b.round(2))
