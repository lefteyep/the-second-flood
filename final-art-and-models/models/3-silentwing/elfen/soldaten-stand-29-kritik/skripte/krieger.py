"""Silentwing-Krieger (EL_BarkGuard) nach silentwing-a-1-krieger.png"""
import sys, os, math, json, struct, time, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/root/w/hof', '/root/w/eu', H]; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
import hof, hand, eule as E; from hof import kit, V, Rig; from blatt import *; from scipy.ndimage import gaussian_filter1d as g1
B = Blatt('/tmp/ab/bl/k1.png', 245.5, 592, 965, 752, .00286); m = B.m; T = []; HELL = 'dunkel' not in ARG; SILBER = (.0 if HELL else .17)+(.14 if 'grob' in ARG else 0); ip = lambda y, t: np.interp(y, [a for a, _ in t], [b for _, b in t]); FEIN = .0042 if 'grob' not in ARG else .0142
sm = lambda x, a, b: (lambda q: q*q*(3-2*q))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
def netzpunkte(P, fein=None):      # Gitter auf gleiche Dichte bringen
    f = fein or FEIN; lu = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).max(); lv = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).max(); return max(4, int(lv/f)), max(4, int(lu/f))
# ---- Umrisse (Bildpunkte: Höhe im Blatt, Abstand zur Mitte)
TW = [(144, 19), (150, 21), (162, 24), (168, 33), (173, 45), (180, 52), (200, 57), (230, 60), (258, 60), (270, 57), (285, 52), (298, 49), (308, 50), (318, 52), (340, 59), (360, 66), (380, 72), (400, 77), (420, 82), (440, 86), (460, 90), (480, 94), (500, 96), (560, 100), (600, 104), (680, 106)]
TV = [(144, 12), (160, 20), (172, 22), (180, 28), (190, 34), (200, 40), (210, 45), (220, 48), (240, 52), (280, 51), (300, 52), (318, 53), (330, 56), (360, 62), (400, 67), (440, 72), (480, 76), (520, 79), (560, 80), (680, 82)]
TH = [(144, -17), (165, -30), (180, -40), (200, -46), (220, -48), (240, -47), (260, -45), (285, -38), (300, -38), (318, -39), (330, -42), (360, -49), (400, -56), (440, -61), (480, -66), (520, -69), (560, -72), (600, -73), (680, -76)]
def rumpf(a, y, ab=0., n=2.25):
    c, s = np.cos(a), np.sin(a); e = 2/n; v, h, w = ip(y, TV)+ab, ip(y, TH)-ab, ip(y, TW)+ab; M = (v+h)/2; R = (v-h)/2; return B.welt(w*np.sign(s)*np.abs(s)**e, M+R*np.sign(c)*np.abs(c)**e, y)
def winkel(lat, y, n=2.25): return np.arcsin(np.clip(np.asarray(lat)/ip(y, TW), 0, 1)**(n/2))
# ---- Gewichte
def g_rumpf(P):
    z = P[..., 2]; y = 752-z/m; W = {}; a = sm(y, 172, 150); b = sm(y, 268, 238); c = sm(y, 312, 282); W['neck'] = a*.6; W['chest'] = b*(1-a*.6); W['spine'] = (1-b)*c; W['hips'] = (1-b)*(1-c); return W
def g_rock(P):
    lat, fwd, y = B.pix(P); z = P[..., 2]; v, h, w = ip(y, TV), ip(y, TH), ip(y, TW); a = np.arctan2(np.abs(lat)/w, (fwd-(v+h)/2)/((v-h)/2)); return hof.gewicht(a, z, 1.)
def g_bein(P): y = B.pix(P)[2]; k = sm(y, 545, 605); f = sm(y, 678, 706); return {'thighL': 1-k, 'shinL': k*(1-f), 'footL': k*f}
def g_arm(P): lat, _, y = B.pix(P); s = sm(y+(lat-60)*.35, 176, 212); k = sm(y, 290, 322); h = sm(y, 366, 386); return {'chest': 1-s, 'armL': s*(1-k), 'foreL': k*(1-h), 'handL': k*h}
fest = lambda b: lambda P: {b: np.ones(P.shape[:-1])}
WOLLE = (1000, 335, 1030, 430); WOLLEv = (300, 380, 312, 470)
# ---- Oberkörper mit Kragen
def bau():
    a = np.linspace(0, np.pi, 150); oben = np.interp(np.degrees(a), [0, 8, 20, 48, 75, 110, 180], [182, 172, 161, 151, 147, 146, 147]); v = np.linspace(0, 1, 170)[:, None]; y = oben+(304-oben)*v**1.0; P = rumpf(np.broadcast_to(a, y.shape), y)
    pl = sm(P[..., 0]*0+y, 196, 206)*sm(y, 303, 288)*(P[..., 1]/m < ip(y, [(180, 33), (300, 26)])); P = P+normal(P)*-1*0; mf = [(245, 184), (249, 172), (256, 161), (267, 151), (283, 171), (283, 186), (299, 206), (302, 235), (302, 262), (298, 284), (293, 299), (245, 299)]; mb = [(966, 262), (985, 238), (1007, 226), (1009, 196), (1018, 236), (1022, 250), (1016, 284), (1012, 299), (966, 299)]
    T.append(Teil('rumpf', P, dict(f=mf, b=mb), 'mix', g_rumpf, 1, kachel=WOLLE))
    BK, ANS = kopfblatt(); AK = ANS([(1182, 484), (1230, 545), (1256, 618), (1282, 545), (1338, 484), (1368, 560), (1405, 572), (1330, 632), (1256, 655), (1185, 632), (1108, 572), (1148, 555)], [(1642, 632), (1655, 520), (1680, 502), (1800, 466), (1790, 520), (1832, 560), (1700, 640)]); u_ = np.interp(np.degrees(a), [0, 9, 18, 32, 80, 180], [191, 185, 179, 173.5, 171, 168]); v = np.linspace(0, 1, 60)[:, None]; y = oben-.4+(u_-oben+.4)*v; P = rumpf(np.broadcast_to(a, y.shape), y, .55); T.append(Teil('kragen', P, AK, 'stoff', g_rumpf, 1, dicht=1.6, kopf=AK))
    # Hals
    y = np.linspace(112, 186, 30)[:, None]; a = np.linspace(0, np.pi, 40); P = B.welt(19.5*np.sin(a), ip(y, [(112, -4), (135, -1), (160, 1.5)])+ip(y, [(112, 13), (135, 17), (186, 15.5)])*np.cos(a), y); T.append(Teil('hals', P, dict(f=[(232, 142), (264, 142), (262, 152), (250, 168), (246, 178), (240, 168)], s=[(577, 148), (601, 130), (604, 141), (584, 152)]), 'haut', lambda P: (lambda q: {'head': q, 'neck': 1-q})(sm(B.pix(P)[2], 158, 136)), 1))
    # Gürtel
    y = np.linspace(298, 319, 18)[:, None]; a = np.linspace(0, np.pi, 130); P = rumpf(np.broadcast_to(a, (18, 130)), np.broadcast_to(y, (18, 130)), 1.3+1.2*np.sin(np.linspace(0, np.pi, 18))[:, None]); T.append(Teil('guertel', P, dict(f=[(246, 299), (293, 299), (297, 319), (246, 319)], b=[(966, 298), (1018, 300), (1020, 318), (966, 318)]), 'leder', g_rumpf, 1, kachel=(985, 301, 1012, 312)))
    ov = np.linspace(0, 1, 14)[:, None]; w = np.linspace(-np.pi, np.pi, 60); P = B.welt(-.5+14*ov*np.cos(w), 59.5-6*ov**3+0*w, 307+9*ov*np.sin(w)); T.append(Teil('schnalle', P, dict(f=[(231, 306), (237, 298), (246, 296), (254, 299), (259, 307), (253, 315), (245, 318), (236, 314)]), 'silber', fest('hips'), -1, spiegel=False, dicht=1.5))
    # Rock: vier Bahnen
    def bildsaum(a0, hk_, linie, vor):
        def f(u):
            y = np.full(len(u), 540.); g = math.radians(a0)
            for _ in range(12): A = g+(hk_(y)-g)*u; lat = ip(y, TW)*np.sin(np.clip(A, 0, np.pi))**(2/2.25); y = np.where(A > np.pi/2, np.interp(lat, *linie), np.interp(np.degrees(A), [a0, 90], [vor, linie[1][-1]]))
            return y
        return f
    BO = streifen(B, (987, 568), (1064, 503), -1.6, -2.5, 17.2, (27.5, 71.5))
    def bahn(name, a0, a1, saum, ab, masken, kachel, oben=314, falten=2.6, k=4.5, vs=None):
        u = np.linspace(0, 1, 120); v = np.linspace(0, 1, 150)[:, None]; y = oben+(saum(u)-oben)*v; A0, A1 = a0(y), a1(y); A = A0+(A1-A0)*u; ph = A*k*2+.55*np.sin(A*7+1.3)+.35*sm(y, 380, 560); fs = np.sin(ph); fs = np.where(fs > 0, fs**.8 if False else np.abs(fs)**.75, -np.abs(fs)**1.25); fm = sm(y, 325, 480)*np.clip(np.minimum(u, 1-u)*6, 0, 1); f = falten*fs*fm; tal = (.5-.5*fs)*fm; ab = ab+(.9-ab)*u if name == 'vorn' else ab; P = rumpf(A, y, ab+f); T.append(Teil(name, P, masken, 'stoff', g_rock, 1, kachel=kachel, zu='saum', versatz=vs and dict(s=vs), gain=dict(s=.2) if vs else {}, ero=.9, borte=dict(bild=BO, breite=16.5, kanten=('unten',) if name == 'vorn' else ('unten', 'rechts'), frei=1.25))); T[-1].tal = tal
        Q = rumpf(A, y, ab+f-1.6); T.append(Teil(name+'_f', Q, {}, 'futter', g_rock, -1, farbe=(.20, .25, .22), dicht=.12))
    grad = lambda q: lambda y: np.full_like(y, math.radians(q)); vk = lambda y: winkel(ip(y, [(314, 2.5), (330, 5), (380, 11), (440, 15), (500, 19), (560, 22)]), y); hk = lambda y: np.pi-winkel(ip(y, [(406, .0), (412, 3), (440, 8), (480, 13), (520, 18), (567, 22), (663, 21)]), y)
    bahn('vorn', vk, grad(93), lambda u: np.interp(u, [0, .10, .25, .45, .7, 1], [560, 549, 532, 514, 501, 494]), 3.4, dict(f=[(251, 316), (296, 316), (312, 360), (327, 420), (339, 480), (341, 497), (267, 560), (262, 480), (256, 380)], s=[(536, 325), (589, 330), (584, 355), (562, 374), (553, 400), (553, 452), (590, 468), (593, 478), (593, 494), (560, 502), (540, 516), (512, 554), (516, 480), (525, 400)]), WOLLE)
    bahn('hinten', grad(80), hk, bildsaum(80, hk, ([22, 99], [568, 503]), 511), 2.0, {}, WOLLE, vs=lambda px, yh: np.interp(px, [577, 668], [525, 587])-yh)
    bahn('unten', grad(56), hk, bildsaum(56, hk, ([21, 106], [662, 605]), 576), -2.5, {}, WOLLE, oben=400, vs=lambda px, yh: np.interp(px, [546, 617, 618.5, 667], [575, 609, 640, 673])-yh)
    # Schuppenbahn vorn
    y = np.linspace(316, 536, 120)[:, None]; u = np.linspace(-1, 1, 40); w = ip(y, [(316, 6), (340, 11), (380, 15), (420, 19), (460, 21), (505, 22), (520, 14), (536, 1.5)]); P = B.welt(w*u, ip(y, TV)-.5-1.5*u*u, y); T.append(Teil('schuppen', P, dict(f=[(237, 340), (254, 340), (258, 400), (261, 460), (262, 512), (247, 534), (240, 534), (228, 512), (230, 460), (234, 400)]), 'schuppen', lambda P: (lambda q: {'hips': 1-q, 'skirtF': q})(sm(B.pix(P)[2], 316, 350)), 1, spiegel=False, breit=.72))
    Q = B.welt(w*u*.96, ip(y, TV)-3.0-1.5*u*u, y); T.append(Teil('schuppen_f', Q, {}, 'leder', T[-1].gew, -1, spiegel=False, farbe=(.19, .235, .205), dicht=.2))
    # Bein und Stiefel: waagerechte Schnitte
    L0 = [(325, 3), (400, 10), (470, 19), (540, 29), (580, 31), (600, 33), (620, 37), (640, 45), (660, 53), (680, 57), (700, 57), (752, 58)]; L1 = [(325, 54), (400, 66), (470, 74), (540, 80), (580, 84), (600, 85), (640, 85), (680, 86), (690, 89), (700, 91), (712, 95), (720, 97), (730, 100), (740, 101), (752, 101)]
    F0 = [(325, -32), (400, -32), (540, -29), (600, -26), (620, -25), (640, -23), (660, -19), (680, -17), (690, -19), (700, -20), (710, -22), (720, -25), (730, -27), (752, -26)]; F1 = [(325, 38), (400, 36), (540, 32), (590, 31), (600, 29), (620, 25), (640, 21), (660, 19), (680, 18), (690, 19), (700, 23), (710, 30), (720, 39), (730, 54), (738, 74), (744, 86), (748, 90), (752, 89)]
    y = np.concatenate([np.linspace(330, 690, 130), np.linspace(692, 752, 60)])[:, None]; a = np.linspace(-np.pi, np.pi, 130)+.6; l0, l1, f0, f1 = (ip(y, q) for q in (L0, L1, F0, F1)); c, s = np.cos(a), np.sin(a); fuss = sm(y, 700, 738); e = 2/2.2; X = np.sign(c)*np.abs(c)**e; Y = np.sign(s)*np.abs(s)**e; fw = (f0+f1)/2+(f1-f0)/2*X; halb = (l1-l0)/2*(1-fuss*.30)*(1-fuss*.42*np.clip(X, 0, 1)**2); mitte = (l0+l1)/2*(1-fuss)+fuss*(76+.15*(fw+20)); P = B.welt(mitte+halb*Y, fw, y)
    T.append(Teil('bein', P, dict(f=[(276, 552), (310, 532), (312, 582), (330, 593), (331, 640), (331, 680), (340, 712), (353, 742), (353, 752), (303, 752), (302, 690), (300, 660), (283, 622), (276, 590)], s=[(563, 592), (600, 607), (619, 622), (615, 640), (609, 680), (619, 738), (618, 753), (500, 753), (501, 745), (553, 716), (572, 690), (573, 660)], b=[(1018, 652), (1052, 632), (1052, 690), (1058, 716), (1071, 742), (1070, 752), (1024, 752), (1023, 690)]), 'silber', g_bein, 1, kachel=(985, 301, 1012, 312), kbis=.37, kfest=True, beid=True))
    P = np.concatenate([P[-1:]*(1-q)+P[-1:].mean(1, keepdims=True)*q for q in (0, .3, 1)]); T.append(Teil('sohle', P, {}, 'leder', fest('footL'), 1, farbe=(.16, .13, .11), dicht=.2))
    # Arm
    A0 = [(176, 34), (200, 44), (225, 56), (240, 61), (260, 67), (280, 80), (300, 89), (320, 102), (326, 103), (340, 116), (360, 132), (376, 141), (380, 142)]; A1 = [(176, 58), (200, 71), (225, 88), (240, 101), (260, 111), (280, 119), (292, 126), (300, 130), (320, 141), (340, 151), (360, 160), (376, 166), (380, 167)]; R0 = [(176, -30), (200, -34), (240, -35), (260, -36), (280, -38), (300, -37), (320, -35), (340, -28), (360, -21), (376, -18), (380, -18)]; R1 = [(176, 8), (200, 10), (240, 9), (260, 8), (280, 2), (300, 1), (320, 3), (340, 5), (360, 9), (376, 13), (380, 13)]
    y = np.linspace(176, 380, 150)[:, None]; a = np.linspace(-np.pi, np.pi, 110)-np.pi/2; l0, l1, f0, f1 = (ip(y, q) for q in (A0, A1, R0, R1)); P = B.welt((l0+l1)/2+(l1-l0)/2*np.sin(a), (f0+f1)/2+(f1-f0)/2*np.cos(a), y-.18*((l1-l0)/2*np.sin(a)))
    mf = [(312, 240), (318, 236), (331, 250), (362, 277), (372, 290), (391, 330), (412, 378), (388, 376), (375, 350), (348, 326), (335, 300), (326, 285), (313, 262)]; T.append(Teil('arm', P, dict(f=mf, s=[(583, 240), (628, 268), (631, 295), (627, 320), (612, 380), (579, 375), (588, 320), (590, 295), (584, 262)], b=[(x+719, q) for x, q in mf]), 'arm', g_arm, 1, kachel=(322, 246, 348, 276), beid=True))
    P = np.concatenate([P[-1:]*(1-q)+P[-1:].mean(1, keepdims=True)*q+np.array([0, 0, .006*q]) for q in (0, .15, .6, 1)]); T.append(Teil('stulpe', P, {}, 'futter', fest('foreL'), 1, farbe=(.2, .17, .14), dicht=.2))
    # Schulterplatten
    R = [[(40, 22, 186), (55, 14, 186), (75, -6, 183), (97, -29, 189), (82, -42, 182), (62, -47, 181), (44, -46, 180)], [(49, 25, 197), (64, 15, 203), (88, -6, 204), (109, -31, 219), (92, -49, 203), (70, -55, 199), (48, -54, 194)], [(57, 24, 208), (72, 14, 219), (94, -4, 228), (114, -34, 246), (98, -51, 228), (76, -56, 215), (53, -55, 202)], [(66, 14, 221), (80, 6, 240), (98, -6, 257), (119, -36, 274), (103, -49, 256), (82, -53, 240), (61, -53, 221)]]
    I = [(41, 20, 183), (48, 10, 173), (57, -6, 166), (62, -18, 164), (58, -30, 167), (52, -38, 172), (45, -44, 179)]; from scipy.interpolate import CubicSpline; u = np.linspace(0, 1, 90); kn = [0, .16, .34, .5, .66, .84, 1]; Z = np.array([58, -15, 215.])
    from scipy.interpolate import PchipInterpolator as Pc; vor = Pc(kn, np.array(I, float))(u); tu = np.abs(u-.5)
    for k, r in enumerate(R):
        rim = Pc(kn, np.array(r, float))(u); inn = vor.copy(); v = np.linspace(0, 1, 34)[:, None, None]; d = inn-rim; aus = (inn+rim)/2-np.array([34, -15, 232.]); aus /= np.linalg.norm(aus, axis=-1, keepdims=True); Q = inn*(1-v)+rim*v+aus*(7.5-1.0*k)*np.sin(np.pi*np.clip(v*.92, 0, 1))+aus*1.2*v**6; Q = np.concatenate([Q, (Q[-1:]-aus*2.2), (Q[-4:-3]-aus*3.2), (Q[-12:-11]-aus*3.5)]); P = B.welt(Q[..., 0], Q[..., 1], Q[..., 2]); q = .30+.16*k
        T.append(Teil(f'platte{k}', P, dict(f=[(284, 186), (297, 167), (313, 169), (342, 190), (355, 221), (360, 247), (366, 275), (345, 258), (325, 241), (312, 219), (302, 204), (288, 192)], s=[(568, 196), (572, 182), (590, 168), (610, 160), (630, 165), (641, 180), (649, 197), (649, 218), (645, 245), (628, 268), (600, 250), (582, 235), (571, 212)], b=[(1009, 181), (1024, 167), (1034, 168), (1063, 188), (1075, 219), (1080, 247), (1084, 274), (1060, 256), (1043, 241), (1027, 220), (1018, 200), (1009, 190)]), 'silber', (lambda q: lambda P: (lambda s: {'chest': 1-s, 'armL': s})(q*sm(B.pix(P)[0], 40, 75)))(q), 1, zu='rim')); vor = inn*.0+rim+(-aus)*3.0+np.array([0, 0, -3.])*0+(inn-rim)*.16
    kopf()
def kopfblatt():
    BK = Blatt('/tmp/ab/bl/koepfe.png', 0, 0, 0, 0, 1.); KD = 1.086; pl = lambda t: (lambda y: np.interp(y, [a for a, _ in t], [b*KD for _, b in t])); poly = lambda L: [(x*KD, y*KD) for x, y in L]
    vy, sy = pl([(0, -20), (20, 20), (59, 152), (88.5, 272), (140, 445), (146, 470), (180, 600)]), pl([(17, 22), (22, 42), (59, 167), (98, 308), (117, 370), (140, 452), (146, 467), (180, 600)]); vx = lambda lat, fwd: (1256+lat*3.92)*KD; sx = lambda lat, fwd: (1584+(43-fwd)*3.70)*KD
    ANS = lambda f, s: dict(f=(BK, vx, vy, poly(f)), s=(BK, sx, sy, poly(s)))
    kopfblatt.pl, kopfblatt.poly, kopfblatt.sx, kopfblatt.sy, kopfblatt.KD = pl, poly, sx, sy, KD; kopfblatt.vy = vy; return BK, ANS
def kopf():
    BK, ANS = kopfblatt(); pl, poly, sx, sy, KD = kopfblatt.pl, kopfblatt.poly, kopfblatt.sx, kopfblatt.sy, kopfblatt.KD
    # Gesicht: ICT-Kopf (MIT), sternförmig abgetastet
    V0, F0 = [], []
    for l in open('/tmp/ict/FaceXModel/generic_neutral_mesh.obj'):
        if l[:2] == 'v ': V0.append([float(q) for q in l.split()[1:4]])
        elif l[:2] == 'f ': f = [int(q.split('/')[0])-1 for q in l.split()[1:]]; F0 += [(f[0], f[i], f[i+1]) for i in range(1, len(f)-1)]
    V0 = np.array(V0); F0 = np.array(F0); F0 = F0[(F0 < 14062).all(1)]; N = 14062      # Gesicht, Kopf, Hals, Augenhöhle ohne Einzelteile; Augäpfel folgen unten
    AUGE = [V0[21451:23021], V0[23021:24591]]; auge = np.mean([q.mean(0) for q in AUGE], 0); z = (V0-auge); sk = .01*1.0; X = np.stack([z[:, 2]*sk, z[:, 0]*sk, z[:, 1]*sk], -1); nase = X[:9409, 0].max(); X[:, 0] += 43*m-nase; X[:, 2] += (752-100.5)*m; X[:, 1] *= .93
    M = np.array([0.012, 0, (752-108)*m]); h, w = (220, 260); ph = np.linspace(math.radians(18), math.radians(150), h); th = np.linspace(-math.radians(118), math.radians(118), w); tief = np.zeros((h, w), 'f4')
    def tiefe(X, F):      # Zentralprojektion mit Tiefenspeicher
        d = X-M; r = np.linalg.norm(d, axis=1); pt = np.arccos(np.clip(d[:, 2]/r, -1, 1)); tt = np.arctan2(d[:, 1], d[:, 0]); u = (tt-th[0])/(th[-1]-th[0])*(w-1); v = (pt-ph[0])/(ph[-1]-ph[0])*(h-1)
        for f in F:
            a, b, c = [(u[i], v[i]) for i in f]; x0, x1 = int(max(0, math.floor(min(a[0], b[0], c[0])))), int(min(w-1, math.ceil(max(a[0], b[0], c[0])))); y0, y1 = int(max(0, math.floor(min(a[1], b[1], c[1])))), int(min(h-1, math.ceil(max(a[1], b[1], c[1]))))
            if x1 < x0 or y1 < y0 or x1-x0 > w/2: continue
            de = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(de) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1)); l1 = ((b[1]-c[1])*(gx-c[0])+(c[0]-b[0])*(gy-c[1]))/de; l2 = ((c[1]-a[1])*(gx-c[0])+(a[0]-c[0])*(gy-c[1]))/de; l3 = 1-l1-l2; o = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6); q = l1*r[f[0]]+l2*r[f[1]]+l3*r[f[2]]; t = tief[y0:y1+1, x0:x1+1]; t[o] = np.maximum(t[o], q[o])
    tiefe(X, F0)
    tief = np.where(ph[:, None] > math.radians(100), np.minimum(tief, np.interp(np.abs(np.degrees(th)), [0, 40, 60, 118], [.12, .10, .066, .050])/np.sin(ph[:, None])), tief)
    leer = tief == 0; i = distance_transform_edt(leer, return_indices=True)[1]; R = tief[i[0], i[1]]; ausw = np.zeros((h, w), 'f4')
    for A in AUGE:      # Augäpfel als Kugeln
        q = (A-auge)*sk; c = np.array([q[:, 2].mean()+43*m-nase, q[:, 0].mean()*.93, q[:, 1].mean()+(752-100.5)*m]); rk = .0122; D = np.stack([np.sin(ph)[:, None]*np.cos(th), np.sin(ph)[:, None]*np.sin(th), np.cos(ph)[:, None]*np.ones(w)], -1); o = M-c; b = (D@o); di = b*b-(o@o-rk*rk); t = np.where(di > 0, -b+np.sqrt(np.maximum(di, 0)), 0); sel = (di > 0) & (t > R); R = np.where(sel, t, R)
    D = np.stack([np.sin(ph)[:, None]*np.cos(th), np.sin(ph)[:, None]*np.sin(th), np.cos(ph)[:, None]*np.ones(w)], -1); P = M+D*R[..., None]
    # Merkmale im Netz -> Kopfblatt
    zl = lambda i: X[i]; vorne = X[:9409]; ax = (752*m-X[:, 2])/m; au = 100.5; mitte = np.abs(vorne[:, 1]) < .004; pr = vorne[mitte]; o = np.argsort(-pr[:, 2]); pr = pr[o]; nz = 752-pr[pr[:, 0].argmax(), 2]/m; LM = json.load(open('/tmp/ict/FaceXModel/vertex_indices.json')); lm = LM.get('idx_to_landmark_verts') or [v for k_, v in LM.items() if 'landmark' in k_.lower() and len(v) >= 60][0]; ly = lambda i: 752-X[lm[i], 2]/m; lx = lambda i: X[lm[i], 1]/m; print('Merkmale', {q: (round(float(lx(q)), 1), round(float(ly(q)), 1), round(float(X[lm[q], 0]/m), 1)) for q in (8, 19, 24, 27, 30, 33, 36, 39, 42, 45, 48, 54, 62, 57)})
    ey = np.mean([ly(q) for q in (36, 39, 42, 45)]); gy_ = pl([(ey-30, 200), (np.mean([ly(19), ly(24)]), 293), (ey, 312), (ly(33), 366), (np.mean([ly(62), ly(66)]), 394), (ly(8), 458), (ly(8)+20, 530)]); ea, ei, mu = abs(lx(36)), abs(lx(39)), abs(lx(48)); q_ = pl([(-45, -160), (-ea, -58), (-ei, -24), (0, 0), (ei, 24), (ea, 58), (45, 160)]); gx_ = lambda lat, fwd: 1256.5*KD+q_(lat)
    nf = X[lm[30], 0]/m; hy_ = pl([(ey-30, 215), (np.mean([ly(19), ly(24)]), 296), (ey, 318), (ly(33), 378), (np.mean([ly(62), ly(66)]), 402), (ly(8), 460), (ly(8)+20, 530)]); hx_ = lambda lat, fwd: (1584+(nf-fwd)*3.7)*KD
    fm = [(246, 90), (261, 87), (268, 95), (267, 107), (261, 122), (261, 136), (256, 141), (246, 142), (236, 141), (231, 136), (231, 122), (225, 107), (224, 95), (231, 87)]; T.append(Teil('gesicht', P, dict(f=fm, s=fm), 'haut', fest('head'), 1, spiegel=False, schaerfe=3, dicht=2.6, kopf=dict(f=(BK, gx_, gy_, poly([(1187, 285), (1200, 268), (1240, 268), (1256, 278), (1275, 268), (1312, 268), (1326, 285), (1330, 340), (1318, 390), (1314, 430), (1290, 452), (1256, 460), (1222, 452), (1200, 430), (1196, 390), (1184, 340)])), s=(BK, hx_, hy_, poly([(1662, 300), (1688, 300), (1699, 322), (1688, 352), (1670, 400), (1658, 452), (1640, 456), (1632, 440), (1645, 380)]))), gain=dict(s=.6)))
    # Helm
    a = np.linspace(0, np.pi, 160); g = np.degrees(a); yb = np.interp(g, [0, 10, 25, 45, 58, 67, 71, 72.5, 75, 89, 92, 100, 116, 126, 150, 180], [90, 87, 85, 86, 89, 95, 105, 139, 140, 129, 105, 98, 98, 105, 109, 116]); W = [(59, 2), (61, 9), (65, 15), (70, 20.5), (76, 24.5), (84, 28), (92, 29.5), (100, 29.5), (110, 28.5), (125, 26), (140, 23)]; Vn = [(59, 2), (61, 10), (65, 18), (70, 24), (76, 29), (84, 34), (92, 37), (100, 38), (115, 37), (140, 34)]; Hn = [(59, -4), (61, -14), (65, -22), (70, -29), (76, -34), (84, -38), (92, -40.5), (100, -40.5), (116, -37), (140, -30)]
    v = np.linspace(0, 1, 110)[:, None]**1.6; y = 59+(yb-59)*v; a = a-math.radians(15)*sm(y, 103, 140)*np.clip((math.radians(93)-a)/math.radians(20), 0, 1); c, s = np.cos(a), np.sin(a); vv, hh, ww = ip(y, Vn), ip(y, Hn), ip(y, W); P = B.welt(ww*np.abs(s)**.95, (vv+hh)/2+(vv-hh)/2*np.sign(c)*np.abs(c)**.95, y); n = normal(P); P = np.concatenate([P, P[-1:]-n[-1:]*.004, P[-8:-7]-n[-8:-7]*.006])
    T.append(Teil('helm', P, dict(f=[(246, 59), (262, 64), (275, 85), (275, 100), (270, 118), (268, 130), (262, 137), (262, 122), (268, 105), (268, 92), (262, 86), (247, 89)], s=[(555, 96), (562, 78), (580, 63), (597, 59), (615, 66), (630, 85), (633, 97), (629, 114), (612, 104), (600, 98), (595, 105), (593, 128), (573, 140), (575, 118), (584, 104), (580, 94), (570, 91)], b=[(966, 59), (985, 66), (993, 82), (993, 102), (966, 117)]), 'silber', fest('head'), 1, dicht=1.9, zu='rim', kopf=ANS([(1256, 155), (1300, 165), (1345, 210), (1366, 270), (1364, 330), (1340, 390), (1318, 440), (1312, 425), (1318, 390), (1342, 335), (1340, 290), (1318, 262), (1290, 258), (1256, 270), (1222, 258), (1194, 262), (1172, 290), (1170, 335), (1194, 390), (1200, 440), (1172, 390), (1146, 330), (1142, 270), (1165, 210), (1212, 165)], [(1608, 288), (1625, 235), (1665, 200), (1740, 172), (1800, 168), (1850, 200), (1884, 265), (1884, 305), (1872, 358), (1830, 330), (1790, 306), (1755, 325), (1742, 360), (1735, 408), (1668, 450), (1676, 385), (1706, 345), (1700, 298), (1670, 274)])))
    # Helmblatt, Ohr
    from scipy.interpolate import PchipInterpolator as Pc
    k = Pc([0, .2, .4, .6, .8, 1], np.array([(569, 72, 2.5), (572, 52, 6), (582, 37, 7), (597, 26, 6.5), (616, 20.5, 4), (637, 23, .4)]))(np.linspace(0, 1, 70)); t = np.gradient(k[:, :2], axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); q = np.stack([-t[:, 1], t[:, 0]], 1); u = np.linspace(-1, 1, 18); pos = k[:, None, :2]+q[:, None]*u[:, None]*k[:, None, 2:]; dick = (2.6*np.clip(k[:, 2]/6, 0, 1))[:, None]*(.62*np.clip(1-np.abs(u), 0, 1)**.9+.38*np.exp(-(u/.16)**2))
    T.append(Teil('blatt', B.welt(dick, 592-pos[..., 0], pos[..., 1]), dict(s=[(567, 66), (567, 55), (573, 40), (585, 28), (600, 20), (616, 17), (638, 22), (622, 23), (604, 30), (592, 42), (582, 55), (571, 68)]), 'silber', fest('head'), -1, dicht=1.9, kopf=dict(s=(BK, sx, sy, poly([(1650, 205), (1645, 160), (1680, 90), (1730, 45), (1800, 15), (1930, 20), (1930, 60), (1860, 55), (1815, 75), (1765, 120), (1705, 175), (1674, 205)])))))
    u = np.linspace(-1, 1, 24); v = np.linspace(0, 1, 30)[:, None]; mx = 598+20*v; my = 110-12*v-2*np.sin(np.pi*v); hb = 11.5*(1-v)**.75*(1-.25*(1-v)**4); schr = .35; lat = 26.5+12*v**1.1-3.2*(1-u*u)*(1-v)**.5+0*u; 
    for sg, sei in ((0, 1), (-1.6, -1)): T.append(Teil('ohr'+str(sei), B.welt(lat+sg, 592-(mx+schr*hb*u*-1), my+hb*u), dict(s=[(594, 118), (594, 108), (600, 99), (617, 98), (609, 113), (598, 121)]), 'haut', fest('head'), sei, dicht=2 if sei > 0 else .8, kopf=dict(s=(BK, sx, sy, poly([(1748, 380), (1752, 340), (1775, 316), (1828, 308), (1808, 350), (1785, 378), (1760, 388)])))))
    # Haar: geschlossene Schale hinter Kopf und Nacken, mit Strähnen am Saum
    rng = np.random.default_rng(5); zk = g1(rng.uniform(-1, 1, 150), 2.2)*18; t = np.linspace(0, 1, 300); aussen = t <= .5; u = np.where(aussen, -1+4*t, 3-4*t); zack = np.interp(u, np.linspace(-1, 1, 150), zk); saum = 262-46*np.abs(u)**2.0+zack*(1-.4*np.abs(u)); v = np.linspace(0, 1, 130)[:, None]; y = 98+(saum-98)*v
    w = ip(y, [(98, 26), (115, 28), (130, 32), (150, 40), (162, 46), (180, 45), (215, 42), (240, 36), (262, 28)]); hin = ip(y, [(98, -34), (112, -37), (130, -47), (150, -54), (170, -63), (190, -70), (210, -74), (230, -74), (250, -71), (262, -64)]); vorn = ip(y, [(98, -5), (120, -3), (150, -7), (165, -14), (180, -38), (215, -50), (262, -56)]); lat = w*np.sign(u)*np.abs(u)**.9; fw = hin+(vorn-hin)*np.abs(u)**3.2
    di = np.sqrt(np.clip(1-np.abs(u)**6, 0, 1))*ip(y, [(98, 5), (150, 9), (220, 8), (262, 1)])*np.where(aussen, 0, 1); st = 1.6*np.sin(u*34+2.2*np.sin(y/13+u*5))*np.clip((y-105)/40, 0, 1)*(1-np.abs(u)**6); P = B.welt(lat*(1-di*.006), np.where(aussen, fw-st, (fw+di)*(1-(qh := sm(np.abs(u), .4, .62)))+np.maximum(fw+di, vorn-3)*qh+.5*st), y)
    gh = lambda P: (lambda y: (lambda a, b: {'head': 1-a, 'capeA': a*(1-b), 'capeB': a*b})(sm(y, 128, 175), sm(y, 195, 235)))(B.pix(P)[2])
    T.append(Teil('haar', P, dict(b=[(938, 124), (966, 121), (991, 113), (996, 140), (1007, 166), (1005, 200), (1001, 225), (982, 250), (966, 252), (950, 252), (930, 225), (926, 200), (925, 166), (936, 140)], s=[(612, 118), (628, 116), (638, 135), (648, 160), (659, 190), (661, 225), (653, 250), (647, 240), (650, 205), (640, 180), (627, 160), (612, 143)], s2=1), 'haar', gh, -1, spiegel=False, dicht=.85, kachel=(948, 160, 984, 222), gain=dict(s=.5, s2=.35), kopf=dict(s2=(BK, sx, sy, poly([(1797, 385), (1868, 372), (1900, 445), (1940, 560), (1945, 610), (1890, 590), (1802, 530), (1794, 440)])), f2=(BK, lambda lat, fwd: (1256+np.abs(lat)*3.92)*KD, kopfblatt.vy, poly([(1352, 395), (1372, 380), (1398, 440), (1430, 560), (1428, 585), (1390, 560), (1357, 480), (1348, 440)])))))
# ---- Hand, Glefe, Schild (eigene Lage: Ruhelage der Waffenknochen)
HAND = V(-3*m, 154*m, (752-380)*m); NEIG, SCHAFT = 18, .0145; GRIFF = HAND-hand.griff(NEIG, SCHAFT, 0)[5]
def rig():
    r = hof.rig(); W = lambda lat, fwd, y: B.welt(lat, fwd, y); H = {b: (r.parent[b], r.head[b]) for b in r.names}; S = lambda b, p: H.__setitem__(b, (H[b][0], V(*p)))
    S('hips', W(0, 2, 335)); S('spine', W(0, 4, 300)); S('chest', W(0, 0, 255)); S('neck', W(0, -3, 172)); S('head', W(0, -2, 142)); S('jaw', W(0, 12, 128)); S('capeA', W(0, -42, 140)); S('capeB', W(0, -66, 200)); S('skirtF', W(0, 52, 318)); S('skirtB', W(0, -38, 318))
    for n, y in (('L', 1), ('R', -1)): 
        for b, q in (('arm', W(62, -13, 190)), ('fore', W(111, -17, 306)), ('thigh', W(32, 1, 350)), ('shin', W(60, 4, 575)), ('foot', W(73, -4, 692))): S(b+n, q*[1, y, 1])
        S('hand'+n, HAND*[1, y, 1]); S('item'+n, GRIFF*[1, y, 1])
    return Rig(H)
def waffen():
    leer = B.leer; y = np.arange(10, 763); x = np.arange(1600, 1700); W_ = ~leer[10:763, 1600:1700]; cx = np.array([x[r].mean() if r.any() else 1656 for r in W_]); hb = np.array([(x[r].max()-x[r].min()+1)/2 if r.any() else .5 for r in W_]); cx = g1(cx, 12); hb = np.where(y > 178, g1(hb, 9), g1(hb, 1.2)); s = .00286; o = GRIFF
    ys = np.linspace(10, 761, 420); hw = np.maximum(np.interp(ys, y, hb)-np.interp(ys, [150, 185], [.9, .2]), .3); c = np.interp(ys, y, cx); a = np.linspace(-np.pi, np.pi, 26); fl = np.interp(ys, [10, 150, 172, 180], [.22, .30, 1, 1])[:, None]; z = (1085-10)*0+(420-ys)*s+.0
    P = np.stack([hw[:, None]*np.cos(a)*fl*s, hw[:, None]*np.sin(a)*s, z[:, None]+0*a], -1)+o; pol = [(1630, 4), (1680, 4), (1680, 768), (1630, 768)]
    t = Teil('glefe', P, {}, 'holz', None, 1, dicht=1.1); t.eigen = (pol, lambda P: (np.interp(ys, ys, c)[:, None]+(P[..., 1]-GRIFF[1])/s*np.interp(ys, [165, 185], [1, .72])[:, None], 420-(P[..., 2]-GRIFF[2])/s)); t.bone = 'itemR'; t.o = o; T.append(t)
    Sy = np.arange(180, 676); X = np.arange(1735, 1925); M_ = ~leer[180:676, 1735:1925]; hw = g1(np.array([(X[r].max()-X[r].min()+1)/2 if r.any() else .5 for r in M_]), 1.5); q = .00286*.80; v = np.linspace(180.5, 674.5, 230); w = np.interp(v, Sy, hw)[:, None]; u = np.sin(np.linspace(-np.pi/2, np.pi/2, 100)); o = HAND
    for d, sei in ((0, 1), (.016, -1)):
        P = np.stack([u*w*q, .115-d*(1-np.abs(u)**8)*np.clip(np.minimum(v-180.5, 674.5-v)/12, 0, 1)[:, None]-.05*(u*w/90)**2+.02*(1-((v[:, None]-400)/275)**2)+(-.004*np.abs(u)**10 if d == 0 else 0*u), (380-v[:, None])*q+0*u], -1)+o; t = Teil('schild'+str(sei), P, {}, 'holz', None, -sei, spiegel=False, dicht=1.2 if sei > 0 else .35); t.eigen = ([(1728, 172), (1930, 172), (1930, 682), (1728, 682)], (lambda sg: lambda P: (1831+sg*(P[..., 0]-o[0])/q*-1, 380-(P[..., 2]-o[2])/q))(1)); t.bone = 'itemL'; T.append(t)
# ------------------------------------------------------------------ Texturblatt
def packen(L, breit):
    x = y = hoch = 0; pos = {}
    for n, h, w in sorted(L, key=lambda q: -q[1]):
        if x+w+6 > breit: x = 0; y += hoch+6; hoch = 0
        pos[n] = (x+3, y+3); x += w+6; hoch = max(hoch, h)
    return pos, y+hoch+6
def machen(out='aus', name='Krieger', N=4096):
    t0 = time.time(); bau(); waffen(); rng = np.random.default_rng(1); groesse = {}; D = 2300.
    def mass(t): P = t.P; return np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).max(), np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).max()
    while True:
        L = [(t.name, *[max(8, int(q*D*t.dicht)) for q in mass(t)]) for t in T]; pos, h = packen(L+[('faust', 60, 60)], N)
        if h <= N and all(w <= N-6 for _, _, w in L): break
        D *= .97
    globals()['LAGE'] = (pos, {n: (h_, w_) for n, h_, w_ in L})
    cv2.imwrite('/tmp/ab/pos.png', np.zeros((2, 2))); json.dump({n: [*pos[n], h_, w_] for n, h_, w_ in L}, open(out+'/lage.json', 'w')); print('Dichte %.0f Texel je Meter' % D); C = np.zeros((N, N, 4), 'f4'); O = np.zeros((N, N, 4), 'f4'); O[..., 0] = 1; O[..., 1] = .7; Nm = np.zeros((N, N, 3), 'f4'); Nm[..., 2] = 1; PP, FF, UU, WW, NN = [], [], [], [], []; n0 = 0; r = rig(); names = r.names
    def dazu(P, F, uv, W, Nv, spiegel):
        nonlocal n0
        for sg in ((1, -1) if spiegel else (1,)):
            w = np.zeros((len(P), len(names)))
            for b, q in W.items(): b = b if sg > 0 else (b[:-1]+{'L': 'R', 'R': 'L'}[b[-1]] if b[-1] in 'LR' and b not in ('L',) else b); w[:, names.index(b)] += np.broadcast_to(q, len(P))
            PP.append(P*[1, sg, 1]); NN.append(Nv*[1, sg, 1]); FF.append((F if sg > 0 else F[:, ::-1])+n0); UU.append(uv); WW.append(w); n0 += len(P)
    for (nm, h, w), t in zip(L, T):
        mt = mass(t)[0]/h; x, y = pos[nm]
        if hasattr(t, 'bild'): c = t.bild(h, w)
        elif hasattr(t, 'eigen'): pol, fn = t.eigen; Pg = gross(t.P, h, w); s_ = fn(t.P); px, py = (gross(np.broadcast_to(q, t.P.shape[:2]).astype('f4'), h, w) for q in s_); c = B.lies(pol, px, py)[0]
        else: c = farben(B, t, h, w)
        if hasattr(t, 'nach'): c = t.nach(c)
        if hasattr(t, 'deckel'): c = c*np.minimum(1, t.deckel/np.maximum(c.mean(-1, keepdims=True), 1e-3))
        art = t.art; L_ = c.mean(-1)
        if art == 'mix':      # Brustplatte Silber, Rest Stoff
            hs = relief(c, 'silber', mt); hc = relief(c, 'stoff', mt); q = gauss((gauss(L_, .006/mt) > .33).astype('f4'), .003/mt); ho = hs*q+hc*(1-q)+q*.0035; a, b = rauh(c, 'silber', rng), rauh(c, 'stoff', rng); ro, me, te = [i*q+j*(1-q) for i, j in zip(a, b)]
        elif art == 'arm': yy = gross(B.pix(t.P)[2][..., None], h, w).reshape(h, w); la = gross(B.pix(t.P)[0][..., None], h, w).reshape(h, w); q = t.grenze(la, yy) if t.grenze else sm(yy+(130-la)*.55, 306, 312); ho = relief(c, 'silber', mt)*q+relief(c, 'schuppen', mt)*(1-q)+q*.0025; a, b = rauh(c, 'silber', rng), rauh(c, 'schuppen', rng); ro, me, te = [i*q+j*(1-q) for i, j in zip(a, b)]
        else: ho = relief(c, {'holz': 'silber'}.get(art, art), mt); ho = ho*(HAARREL if art == 'haar' else np.interp(np.linspace(0, 1, h), [.45, .60], [.7, .12])[:, None] if nm == 'schwert' else 1); ro, me, te = rauh(c, art, rng); me = me*0+.12 if art == 'holz' else me
        fein = gauss(rng.normal(size=(h, w)).astype('f4'), .8); hf = ho+fein*(.00010 if art in ('stoff', 'mix') else .00005); gy, gx = np.gradient(hf, mt); nn = np.stack([-gx, -gy, np.ones_like(gx)], -1)*[1, 1, 1]; nn[..., :2] *= 1.0; nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
        if getattr(t, 'tal', None) is not None: c = c*(1.08-TAL*gross(t.tal, h, w)**1.3)[..., None]
        if art == 'haar':      # gleichmäßig silberweiß, Strähnen bleiben; innere Lage aschbraun
            L2 = c.mean(-1); gm = gauss(L2, .03/mt); st_ = np.clip(L2/np.maximum(gm, .05), .45, 1.4); c = np.array(HAARTON)*(np.clip(gm/.55, .8, 1.08)**.5*np.clip(st_**HAARKRAFT, .30, 1.22))[..., None]; tp = np.linspace(0, 1, h)[:, None, None]*(1 if nm[:4] in ('zopf', 'quas', 'stra', 'str0', 'str1') or nm == 'haar' else .4); c = c*(1+tp*(np.array([1.0, .975, .915])-1)); c = c*(SCHALE if nm == 'haar' else 1)*(1-.35*np.sin(np.pi*np.linspace(0, 1, w))[None, :, None]**0*(np.abs(np.linspace(-1, 1, w))[None, :, None]**3 if nm.startswith('straehne') else 0))      # zu den Spitzen hin warmes Hellblond
            if not HELL: ka = np.clip((np.linspace(0, 1, w)-.5)/.012, 0, 1)*np.clip((1-np.linspace(0, 1, w))/.012, 0, 1); ka = (ka[None]*(.62+.38*np.clip(gauss(rng.normal(size=(h, w)).astype('f4'), (.05/mt, .0035/mt))*np.sqrt(.05*.0035)/mt*3.2+.5, 0, 1)))[..., None]; c = c*(1-ka)+c*np.array([.60, .50, .41])*ka
        if art == 'haar' and nm[:4] in ('stra', 'zopf', 'str0', 'str1', 'str2') and STREIF: q_ = gauss(rng.normal(size=(1, w)).astype('f4'), (0, .0011/mt))[0]; q_ /= q_.std()+1e-6; c = np.array(HAARTON)*(1+.20*np.clip(q_, -1.8, 1.6))[None, :, None]*(1-.38*np.abs(np.linspace(-1, 1, w))[None, :, None]**3)*np.ones((h, 1, 1)); ho = np.broadcast_to(q_[None]*.0003, (h, w)).astype('f4')
        if nm == 'gesicht' and GLATT: b_ = gauss(c, (.0035/mt, .0035/mt, 0)); d_ = c-b_; c = b_+d_*np.clip(np.abs(d_).mean(-1, keepdims=True)/.07, 1-GLATT, 1)
        if art == 'haut': c = np.clip(c*HAUTTON*np.clip(L_/max(np.median(L_), .1), .4, 1.1)[..., None]**.35, 0, 1)
        if art == 'holz': yy_ = np.linspace(0, 1, h)[:, None]; ho = ho*.45*(np.where(yy_ < .21, 1, .12) if nm == 'glefe' else 1)
        if art in ('stoff', 'mix'): q_ = np.clip((L_-.20)/.08, 0, 1)[..., None]; mi = np.median(c[q_[..., 0] < .2], 0) if (q_[..., 0] < .2).any() else 0; c = c*q_+(mi+(c-mi)*.55)*(1-q_)*np.array(TUCH)
        g_ = {'silber': 1, 'schuppen': 1, 'holz': 1}.get(art, (me/.45 if art != 'stoff' else me/.12*.4) if art in ('mix', 'arm', 'stoff') else 0); g_ = np.clip(g_, 0, 1)*np.ones_like(L_); c = c*(1-SILBER*g_)[..., None]*(1 if HELL else 1+g_[..., None]*(np.array([.965, .985, 1.005])-1))
        c = c*getattr(t, 'ton', 1)      # einzelne Teile dunkler, wenn sie in der Spielsonne ausbrennen
        mu = gross(t.mulde, h, w)[..., None] if getattr(t, 'mulde', None) is not None else 0; c = c*(1-.62*mu)      # Strähnen: Flanken dunkler, damit Zöpfe lesbar bleiben
        occ = np.clip(1+(ho-gauss(ho, .010/mt))*(170 if art in ('silber', 'schuppen', 'mix', 'arm', 'holz') else 130), .42, 1); c = c*(1-(.25 if HELL else .55)*(1-occ)*g_)[..., None]; C[y-3:y+h+3, x-3:x+w+3] = np.pad(np.dstack([c*(1+.05*fein[..., None]), te]), ((3, 3), (3, 3), (0, 0)), 'edge'); occ = occ*(1-.55*(mu[..., 0] if np.ndim(mu) else 0)); O[y-3:y+h+3, x-3:x+w+3, 3] = getattr(t, 'leuchten', 0); O[y-3:y+h+3, x-3:x+w+3, :3] = np.pad(np.dstack([occ, ro, me]), ((3, 3), (3, 3), (0, 0)), 'edge'); Nm[y-3:y+h+3, x-3:x+w+3] = np.pad(nn, ((3, 3), (3, 3), (0, 0)), 'edge')
        a, b = netzpunkte(t.P, FEIN*(2.2 if t.art == 'futter' or t.farbe is not None else .55 if nm in ('gesicht', 'schnalle', 'blatt', 'ohr1') and FEIN > .01 else 1)); P = gross(t.P, a, b).astype(float); n = normal(P)*t.seite; hh = cv2.resize(ho.astype('f4'), (b, a), interpolation=cv2.INTER_AREA); rand = np.ones((a, b))
        P = P+n*hh[..., None]; F = E.gitter(a, b); q = P.reshape(-1, 3)[F]; F = F if (np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])*n.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]; gu, gv = np.meshgrid(np.linspace(0, 1, b), np.linspace(0, 1, a)); uv = np.stack([(x+.5+gu*(w-1))/N, (y+.5+gv*(h-1))/N], -1).reshape(-1, 2); q = P.reshape(-1, 3); g = t.gew(P) if t.gew else {t.bone: np.ones(P.shape[:2])}
        if nm == 'glefe': q = q*[1, -1, 1]; dazu(q, F[:, ::-1], uv, {'itemR': np.ones(len(q))}, n.reshape(-1, 3)*[1, -1, 1], False)
        elif not getattr(t, 'nurbild', 0): dazu(q, F, uv, {k: v.ravel() for k, v in g.items()}, n.reshape(-1, 3), t.spiegel)
    haende(dazu, pos['faust'], C, O, N)
    P, F, U, W, Nn = (np.concatenate(q) for q in (PP, FF, UU, WW, NN)); print(len(F), 'Dreiecke', len(P), 'Punkte', len(names), 'Knochen, %.0f s' % (time.time()-t0)); wb = lambda f, a: cv2.imwrite(f, (np.clip(a, 0, 1)*255+.5).astype('u1'))
    wb(f'{out}/T_{name}_C.png', C[..., [2, 1, 0, 3]]); wb(f'{out}/T_{name}_O.png', O[..., [2, 1, 0, 3]]); q = np.dstack([Nm*.5+.5, np.ones((N, N))]); wb(f'{out}/T_{name}_N.png', q[..., [2, 1, 0, 3]]); return r, P, F, U, W, Nn
def mulden(mitte, stark=1.):      # wie weit eine Strähnenflanke vom Kopf wegzeigt: innen und seitlich dunkel
    for t in T:
        if t.art == 'haar' and (t.name.startswith(('straehne', 'zopf')) and not t.name.startswith('zopfm')):
            n = normal(t.P)*t.seite; d = t.P-(mitte if not t.name.startswith('zopf') else t.P.mean((0, 1))-(t.P.mean((0, 1))-mitte)*.35); d /= np.linalg.norm(d, axis=-1, keepdims=True); t.mulde = stark*np.clip((.86-(n*d).sum(-1))/.75, 0, 1)**.9
def hautfeld(C, O, x, y):      # Farbfeld der Hände: links Falte, rechts Knöchel; unten die Nägel
    hc = np.median(B.roh[HAUT[1]:HAUT[3], HAUT[0]:HAUT[2]].reshape(-1, 3), 0)*min(1, HAUTTON)*HANDF; u = np.linspace(0, 1, 60)[None, :, None]; dk, hl = hc*[.52, .40, .36], np.clip(hc*[1.12, 1.0, .97], 0, 1); f = np.where(u < .5, dk+(hc-dk)*np.clip(u*2, 0, 1)**.7, hc+(hl-hc)*np.clip(u*2-1, 0, 1)); q = np.broadcast_to(f, (60, 60, 3)).copy(); q[34:] = np.clip(q[34:]*.55+np.clip(hc*[1.12, 1.08, 1.05], 0, 1)*.45, 0, 1); C[y:y+60, x:x+60, :3] = q; O[y:y+60, x:x+60, 1] = .55; O[y+34:y+60, x:x+60, 1] = .35
def hand_dazu(dazu, xy, N, erg, ort, knochen='handL', spiegel=True):
    P, F, ton, na, n = erg[:5]; x, y = xy; uv = np.stack([(x+4+ton*52)/N, (y+10+40*np.clip(na*1.6-.3, 0, 1))/N], -1); dazu(P+ort, F, uv, {knochen: np.ones(len(P))}, n, spiegel)
def haende(dazu, xy, C, O, N): hautfeld(C, O, xy[0], xy[1]); hand_dazu(dazu, xy, N, hand.griff(NEIG, SCHAFT, 2 if 'grob' not in ARG else 0), GRIFF)
HAARREL = 1.; TUCH = (1, 1, 1); STREIF = False; TAL = .36; HANDF = np.array([1., 1, 1]); GLATT = 0.; SCHALE = 1.; HAARKRAFT = 1.7 if 'grob' in ARG else 1.15; HAUTTON = .74 if 'grob' in ARG else 1.04; HAARTON = (.66, .625, .575) if 'grob' not in ARG else (.55, .525, .49); HAUT = (392, 388, 400, 405)
class Krieger(hof.Hof): width = -.075
def fertig(NM, out, Klasse, ruhehoehe=1.86):
    os.makedirs(out, exist_ok=True); r, P, F, U, W, Nn = machen(out, NM); J, w = E.oben(W); mv = Klasse(r); M, L = E.alle(mv); v = ruhehoehe*E.LAUF['S']/(E.LAUF['D']*E.LAUF['T']); g = 2*mv.stride/(.58*31/30)
    with open(out+f'/{NM}.fig', 'wb') as f:
        f.write(struct.pack('<4sIII', b'FIG1', 1, len(r.names), len(M))); f.write(struct.pack('<II', len(P), len(F)))
        for a, ty in ((P*(100, -100, 100), 'f4'), (J, 'f4'), (w, 'f4'), (F, 'i4'), (U[F], 'f4'), (Nn[F]*(1, -1, 1), 'f4'), (E.fig(M), 'f4')): f.write(np.asarray(a).astype('<'+ty).tobytes())
    np.savez(H+f'/lauf_{NM}.npz', A=E.fig(L).astype('f4'), sec=E.LAUF['T'], speed=v); open(out+f'/{NM}.txt', 'w').write(f'{NM},{g:.3f},{P[:, 2].max():.2f}'); np.savez(out+'/netz.npz', P=P, F=F, J=J, w=w, U=U, N=Nn, M=M, L=L); print('Gehen %.2f, Laufen %.2f' % (g, v))
if __name__ == '__main__': GR = 'grob' in ARG; fertig('BarkGuard' if GR else 'Krieger', H+('/BarkGuard' if GR else '/aus')+('' if HELL else '_dunkel'), Krieger)
