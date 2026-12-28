"""Silentwing-Weberin (EL_ThornWeaver) nach 5-wirkerin.png; nutzt Aufbau und Werkzeuge des Kriegers"""
import krieger; from krieger import *; import krieger as K; from gesicht import gesicht; from scipy.interpolate import PchipInterpolator as Pc
GR = 'grob' in ARG; SH = '/tmp/ab/bl/5-wirkerin.png'; Y0 = 895; B = K.B = Blatt(SH, 248, 620, 1001, Y0, .00215); m = K.m = B.m; T = K.T; T.clear(); W = lambda lat, fwd, y: B.welt(lat, fwd, y)
K.HAUT = (616, 446, 648, 462); K.HAARTON = (.57, .55, .525) if GR else (.77, .75, .73); K.SCHALE = .66 if GR else .92; K.HAARREL = .7; K.TUCH = (.70, .84, .76) if not GR else (.85, .92, .88); K.STREIF = True; K.GLATT = .65; K.TAL = .62; K.HANDF = np.array([.86, .89, .86]); K.FEIN *= .86 if GR else .92; HB = Blatt('/tmp/ab/bl/silentwing-a-koepfe-4.png', 0, 0, 0, 0, 1.)
# ---- Umrisse: halbe Breite, vorn, hinten
TW = [(165, 44), (172, 54), (180, 64), (200, 71), (230, 73), (250, 69), (280, 66), (300, 60), (320, 57), (345, 59), (360, 65), (380, 71), (400, 77), (420, 82), (440, 87), (500, 98), (560, 107), (620, 116), (660, 122), (700, 129), (740, 136), (780, 142), (824, 148)]
TV = [(165, -2), (172, 4), (185, 12), (200, 24), (215, 37), (230, 46), (245, 52), (260, 52), (300, 49), (330, 48), (345, 47), (360, 46), (400, 48), (500, 53), (640, 59), (824, 65)]
TH = [(165, -58), (180, -62), (200, -67), (240, -72), (300, -76), (320, -78), (340, -80), (380, -86), (420, -92), (460, -99), (500, -106), (540, -112), (600, -120), (640, -126), (700, -134), (760, -142), (824, -148)]
def rumpf(a, y, ab=0., n=2.25):
    c, s = np.cos(a), np.sin(a); e = 2/n; v, h, w = ip(y, TV)+ab, ip(y, TH)-ab, ip(y, TW)+ab; return W(w*np.sign(s)*np.abs(s)**e, (v+h)/2+(v-h)/2*np.sign(c)*np.abs(c)**e, y)
def winkel(lat, y, n=2.25): return np.arcsin(np.clip(np.asarray(lat)/ip(y, TW), 0, 1)**(n/2))
ZR = .058      # Gürtel sitzt tiefer als beim Hallenkörper
def g_rumpf(P): y = B.pix(P)[2]; a = sm(y, 190, 160); b = sm(y, 285, 250); c = sm(y, 340, 306); return {'neck': a*.6, 'chest': b*(1-a*.6), 'spine': (1-b)*c, 'hips': (1-b)*(1-c)}
def g_kragen(P): y = B.pix(P)[2]; a = sm(y, 205, 170); return {'neck': a*.55, 'chest': 1-a*.55}
def g_rock(P):      # Kleid hinten geschlossen: bis zum Saum halten beide Hälften in der Mitte zusammen
    lat, fwd, y = B.pix(P); v, h, w = ip(y, TV), ip(y, TH), ip(y, TW); a = np.arctan2(np.abs(lat)/w, (fwd-(v+h)/2)/((v-h)/2)); W_ = hof.gewicht(a, P[..., 2]+ZR, 1.); q = .5*np.clip((a-hof.PHI[2])/(np.pi-.03-hof.PHI[2]), 0, 1)
    for k in 'ru': su = W_[k+'BL']+W_[k+'BR']; W_[k+'BL'], W_[k+'BR'] = su*(1-q), su*q
    z = P[..., 2]+ZR; B_ = np.maximum(.30*(1-(2*q)**2), 1e-6); t = np.clip((.80+B_/2-z)/B_, 0, 1); t = t*t*(3-2*t)      # je Punkt nur 3 Gelenke: an der Mittelnaht knickt das Kleid genau in Höhe des unteren Gelenks, sonst klafft dort ein Loch
    for n in 'LR': su = W_['rB'+n]+W_['uB'+n]; W_['rB'+n], W_['uB'+n] = su*(1-t), su*t
    return W_
def g_bein(P): y = B.pix(P)[2]; k = sm(y, 575, 645); f = sm(y, 822, 852); return {'thighL': 1-k, 'shinL': k*(1-f), 'footL': k*f}
def g_arm(P): lat, _, y = B.pix(P); s = sm(y+(lat-75)*.35, 180, 220); k = sm(y, 304, 340); h = sm(y, 416, 434); return {'chest': 1-s, 'armL': s*(1-k), 'foreL': k*(1-h), 'handL': k*h}
def g_aermel(P): lat, _, y = B.pix(P); s = sm(y+(lat-75)*.35, 180, 220); k = sm(y, 285, 345); return {'chest': 1-s, 'armL': s*(1-k), 'aerL': s*k}
SAMT = (980, 400, 1030, 520); aussen = lambda P: 1 if (normal(P)*(P-P.mean(1, keepdims=True))).sum() > 0 else -1
def rohr(pfad, r, n=14, flach=1.):
    p = np.asarray(pfad, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t, [0.02, .03, 1.]) if abs(t[:, 2]).mean() < .8 else np.cross(t, [1., .02, .03]); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(t, u); a = np.linspace(-np.pi, np.pi, n); r = np.broadcast_to(np.asarray(r, float), len(p)); return p[:, None]+(u[:, None]*np.cos(a)[None, :, None]+v[:, None]*np.sin(a)[None, :, None]*flach)*r[:, None, None]
def kurve(p, n): p = np.asarray(p, float); return Pc(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, n))
SILB = (.80, .775, .735)
def bau():
    BS = streifen(B, (283, 821), (378, 814), 0, 0, 23.5, (24, 92)); BV = streifen_kurve(B, [(273, 500), (275, 535), (276.5, 570), (278, 600), (279, 640), (280, 670)], 15.5); BA = streifen_kurve(B, [(118.5, 340), (118, 390), (117, 440), (115, 480), (113, 505)], 10.5, -1)
    a = np.linspace(-.01, np.pi+.012, 150); g = np.degrees(a); hals_u = np.interp(g, [0, 10, 25, 45, 70, 180], [203, 199, 192, 182, 175, 172]); v = np.linspace(0, 1, 180)[:, None]; y = hals_u+(350-hals_u)*v; P = rumpf(np.broadcast_to(a, y.shape), y)
    T.append(Teil('rumpf', P, dict(f=[(248, 206), (256, 203), (284, 198), (300, 206), (312, 235), (314, 262), (311, 290), (305, 332), (248, 336)], b=[(1001, 182), (1034, 184), (1052, 212), (1062, 250), (1058, 300), (1056, 350), (1001, 350)]), 'mix', g_rumpf, 1, kachel=SAMT, schaerfe=2))
    # innerer Kragen, silbergrau bestickt
    a = np.linspace(0, np.pi, 110); g = np.degrees(a); ob = np.interp(g, [0, 5, 14, 30, 48, 62, 80, 180], [203, 194, 180, 166, 155, 149, 147, 146]); un = np.interp(g, [0, 25, 60, 180], [208, 204, 196, 184]); v = np.linspace(0, 1, 50)[:, None]; y = ob+(un-ob)*v; bw_ = ip(y, [(146, 26), (165, 28.5), (180, 33), (196, 39), (208, 44)]); vo = ip(y, [(146, 1), (165, 8), (185, 18), (203, 27), (208, 31)]); hi = ip(y, [(146, -46), (180, -52), (208, -60)]); P = W(bw_*np.sin(a), (vo+hi)/2+(vo-hi)/2*np.cos(a), y)
    ky = lambda y: 480+(y-148)*3.05; kx = lambda lat, fwd: 290+lat*3.05; IM = [(296, 645), (300, 600), (318, 555), (345, 515), (366, 484), (374, 520), (384, 552), (392, 575), (380, 612), (345, 622), (318, 640)]; T.append(Teil('innenkragen', P, dict(f=IM), 'leder', g_kragen, 1, dicht=1.8, schaerfe=1.2, beid=True, kopf=dict(f=(HB, kx, ky, IM)), kachel=None)); K_ = P[0]; T.append(Teil('innenkragen_r', rohr(P[0]+[0, 0, .001], .0030 if not GR else .0042, 9), {}, 'silber', g_kragen, 1, farbe=SILB, dicht=.8)); T[-1].seite = aussen(T[-1].P)
    # Hals
    y = np.linspace(92, 212, 48)[:, None]; a_ = np.linspace(0, np.pi, 44); P = W(ip(y, [(92, 29), (112, 27), (128, 24), (138, 22), (155, 22.5), (180, 26), (212, 36)])*np.sin(a_), ip(y, [(92, -30), (112, -26), (140, -20), (180, -16), (212, -14)])+ip(y, [(92, 26), (112, 26), (135, 22), (155, 21), (170, 23), (190, 27), (212, 36)])*np.cos(a_), y); HM = [(292, 640), (290, 470), (330, 476), (357, 470), (357, 500), (330, 530), (305, 570)]; T.append(Teil('hals', P, dict(f=HM), 'haut', lambda P: (lambda q: {'head': q, 'neck': (1-q)*.7, 'chest': (1-q)*.3})(sm(B.pix(P)[2], 160, 132)), 1, schaerfe=1.2, kopf=dict(f=(HB, lambda lat, fwd: 290+lat*3.1, lambda y: 472+(y-139)*2.75, HM))))
    # großer Kragen: Fächer vom Halsansatz zum Rand
    R = np.array([(37, 14, 198), (35.5, 10, 180), (41, 4, 165), (53, -1, 150), (67, -9, 138), (73, -20, 133), (71, -38, 127), (56, -64, 121), (29, -80, 121), (0, -85, 122)], float); U = np.array([(37.5, 14.5, 201), (39, 12, 197), (43, 6, 191), (47, -3, 184), (49, -13, 179), (49.5, -24, 177), (46, -39, 176), (33, -55, 174), (16, -62, 173), (0, -63, 173)], float); kn = np.array([0, .10, .19, .30, .40, .48, .58, .73, .87, 1]); u = np.linspace(0, 1, 170); rim, uk = Pc(kn, R)(u), Pc(kn, U)(u); v = np.linspace(0, 1, 60)[:, None, None]; mid = np.stack([0*u, 0*u-28, 0*u], 1); inn = mid-(rim+uk)/2; inn[:, 2] = 0; inn /= np.linalg.norm(inn, axis=1, keepdims=True); Q = uk*(1-v)+rim*v+inn*5.5*np.sin(np.pi*v)*np.clip(np.linalg.norm(rim-uk, axis=1)/40, 0, 1)[None, :, None]; P = W(Q[..., 0], Q[..., 1], Q[..., 2])
    KS = [(700, 655), (712, 600), (722, 560), (745, 512), (790, 470), (860, 432), (930, 418), (1020, 430), (990, 490), (955, 560), (948, 600), (860, 594), (770, 606), (715, 640)]; KB = [(1001, 123), (1030, 123), (1064, 127), (1069, 135), (1058, 155), (1044, 171), (1001, 178)]; hin = normal(P); sg = 1 if (hin*W(-inn[:, 0], -inn[:, 1], Y0+0*inn[:, 0])[None]).sum() > 0 else -1
    T.append(Teil('kragen', P, dict(s=KS, b=KB), 'stoff', g_kragen, sg, dicht=1.7, schaerfe=1.6, beid=True, kopf=dict(s=(HB, lambda lat, fwd: 1026-(fwd+84)*3.3, lambda y: 418+(y-120.5)*3.35, KS)))); T.append(Teil('kragen_f', P-hin*sg*.004, {}, 'futter', g_kragen, -sg, farbe=(.115, .165, .135), dicht=.3)); P = rohr(W(rim[:, 0], rim[:, 1], rim[:, 2])-hin[-1]*sg*.002, .0042 if not GR else .0058, 11); T.append(Teil('kragen_r', P, {}, 'silber', g_kragen, aussen(P), farbe=SILB, dicht=.8))
    # Gürtel und Schnalle
    n = 20; a_ = np.linspace(0, math.radians(108), 120); y = np.linspace(0, 1, n)[:, None]; mitte = np.interp(np.degrees(a_), [0, 20, 60, 108], [345, 343, 337, 333]); y = mitte-10.5+21*y; P = rumpf(np.broadcast_to(a_, (n, 120)), y, 1.2+1.4*np.sin(np.linspace(0, np.pi, n))[:, None]); T.append(Teil('guertel', P, dict(f=[(262, 336), (302, 328), (306, 345), (262, 354)], s=[(572, 338), (600, 328), (628, 323), (628, 343), (600, 347), (572, 357)]), 'leder', g_rumpf, 1, kachel=(276, 336, 288, 346), dicht=1.3))
    ov = np.linspace(0, 1, 22)[:, None]; w = np.linspace(-np.pi, np.pi, 80); X = lambda q: np.sign(q)*np.abs(q)**1.7; P = W(18.5*ov*X(np.cos(w)), 53.5-4.5*ov**4+0*w, 345+13.5*ov*X(np.sin(w))); T.append(Teil('schnalle', P, dict(f=[(228, 345), (247, 331), (267, 345), (247, 360)]), 'silber', fest('hips'), aussen(P) if False else -1, spiegel=False, dicht=2.2))
    # Mantel
    offen = lambda y: ip(y, [(345, 11), (360, 14.5), (400, 19), (450, 22.5), (500, 25.5), (550, 28), (600, 30), (700, 33), (824, 35)]); schlitz = lambda y: np.full_like(y, np.pi+.012); vk = lambda y: winkel(offen(y), y); grad = lambda q: lambda y: np.full_like(y, math.radians(q))
    def bahn(name, a0, a1, masken, borte, ab, falten, k, ys):
        u = np.linspace(0, 1, 130); v = np.linspace(0, 1, 200)[:, None]; y = 345+(ys(u)-345)*v; A0, A1 = a0(y), a1(y); A = A0+(A1-A0)*u; A_ = A if name == 'vorn' else np.pi-np.sqrt((np.pi-A)**2+.012); ph = A_*k*2+.55*np.sin(A_*7+1.3)+.30*sm(y, 420, 700); fs = np.sin(ph); fs = np.where(fs > 0, np.abs(fs)**.75, -np.abs(fs)**1.25); fm = sm(y, 360, 640)*np.clip((np.minimum(u, 1-u) if name == 'vorn' else u)*6, 0, 1); fm = fm*np.clip((np.degrees(A)-48)/25, .12, 1); f = falten*fs*fm*(.6+.4*sm(y, 400, 800)); ab = ab*sm(y, 345, 380)
        T.append(Teil(name, rumpf(A, y, ab+f), masken, 'stoff', g_rock, 1, kachel=SAMT, zu='saum', ero=.9, borte=borte, schaerfe=2)); T[-1].tal = (.5-.5*fs)*fm; T.append(Teil(name+'_f', rumpf(A, y, ab+f-1.7), {}, 'futter', g_rock, -1, farbe=(.14, .185, .155), dicht=.12))
    MF = [(263, 352), (300, 352), (316, 400), (325, 440), (331, 490), (331, 600), (337, 640), (341, 700), (345, 790), (284, 796), (281, 700), (276, 560), (270, 450)]
    bahn('vorn', vk, grad(104), dict(f=MF), [dict(bild=BV, breite=13.5, kanten=('links',), frei=1.75), dict(bild=BS, breite=23.5, kanten=('unten',), frei=1.05)], 1.6, 7.5, 3.6, lambda u: 822-4*u); bahn('hinten', grad(97), schlitz, {}, [dict(bild=BS, breite=23.5, kanten=('unten',), frei=1.05)], 0., 11.0, 4.6, lambda u: 818+6*u)
    # Schuppenbahn, darunter das Silberblatt
    y = np.linspace(348, 646, 150)[:, None]; u = np.linspace(-1, 1, 48); w = ip(y, [(348, 14), (360, 16.5), (400, 20.5), (450, 23.5), (500, 26), (560, 28), (605, 27), (622, 21), (634, 11), (646, 1)]); gs = lambda P: (lambda q, k_: {'hips': 1-q, 'skirtF': q*(1-k_), 'bahnU': q*k_})(sm(B.pix(P)[2], 352, 400), sm(B.pix(P)[2], 545, 660)); T.append(Teil('schuppen', W(w*u, ip(y, TV)+2.5-4.*u*u*(w/28)**2, y), dict(f=[(247, 356), (260, 360), (266, 410), (269, 470), (272, 540), (274, 600), (268, 622), (247, 645), (227, 622), (221, 600), (224, 540), (227, 470), (231, 410), (236, 360)]), 'schuppen', gs, 1, spiegel=False, dicht=1.3)); T.append(Teil('schuppen_f', T[-1].P-[.007, 0, 0], {}, 'leder', gs, -1, spiegel=False, farbe=(.19, .235, .205), dicht=.2))
    y = np.linspace(585, 855, 130)[:, None]; w = ip(y, [(585, 21), (640, 24.5), (700, 25), (740, 24), (780, 21), (815, 17), (824, 17.5), (840, 9), (855, .6)]); T.append(Teil('blattbahn', W(w*u, ip(y, TV)-2-5.*u*u*(w/25)**2+2.2*np.exp(-(u*w/2.2)**2), y), dict(f=[(247, 640), (268, 632), (272, 680), (272, 740), (268, 790), (264, 822), (247, 853), (232, 822), (227, 790), (224, 740), (224, 680), (227, 632)]), 'silber', gs, 1, spiegel=False, dicht=1.2)); T.append(Teil('blattbahn_f', T[-1].P-[.006, 0, 0], {}, 'leder', gs, -1, spiegel=False, farbe=(.24, .24, .225), dicht=.2))
    # Bein und Stiefel
    L0 = [(355, 6), (500, 28), (650, 50), (800, 66), (822, 69), (840, 69), (860, 68), (875, 71), (895, 73)]; L1 = [(355, 32), (420, 46), (500, 63), (650, 86), (800, 100), (822, 101), (840, 102), (855, 107), (870, 113), (880, 117), (895, 119)]; F0 = [(355, -30), (420, -31), (500, -35), (600, -27), (650, -29), (700, -28), (800, -11), (820, -9), (835, -11), (850, -13), (866, -14), (895, -12)]; F1 = [(355, 17), (420, 23), (500, 29), (600, 32), (650, 36), (800, 42), (820, 46), (835, 53), (845, 62), (855, 73), (865, 88), (872, 101), (880, 113), (887, 119), (895, 118)]
    y = np.concatenate([np.linspace(358, 815, 140), np.linspace(818, 895, 64)])[:, None]; a = np.linspace(-np.pi, np.pi, 130)+.6; l0, l1, f0, f1 = (ip(y, q) for q in (L0, L1, F0, F1)); c, s = np.cos(a), np.sin(a); fu = sm(y, 832, 875); e = 2/2.2; X = np.sign(c)*np.abs(c)**e; Yy = np.sign(s)*np.abs(s)**e; fw = (f0+f1)/2+(f1-f0)/2*X; halb = (l1-l0)/2*(1-fu*.26)*(1-fu*.45*np.clip(X, 0, 1)**2); mi = (l0+l1)/2*(1-fu)+fu*(87+.17*(fw-20)); P = W(mi+halb*Yy, fw, y)
    T.append(Teil('bein', P, dict(f=[(319, 826), (349, 826), (353, 850), (366, 880), (369, 894), (320, 894), (318, 860)], s=[(576, 825), (627, 825), (631, 850), (631, 893), (600, 893), (585, 890), (502, 893), (504, 885), (548, 862), (568, 840)], b=[(1069, 826), (1102, 826), (1104, 860), (1116, 893), (1074, 893), (1070, 860)]), 'silber', g_bein, 1, kachel=(150, 830, 174, 856), kbis=.875, beid=True))
    P = np.concatenate([P[-1:]*(1-q)+P[-1:].mean(1, keepdims=True)*q for q in (0, .3, 1)]); T.append(Teil('sohle', P, {}, 'leder', fest('footL'), 1, farbe=(.30, .25, .21), dicht=.2))
    # Unterarm mit Schiene (Oberarm steckt im Ärmel)
    A0 = [(200, 66), (250, 78), (290, 89), (320, 98), (344, 110), (364, 123), (384, 136), (404, 147), (424, 159), (431, 163)]; A1 = [(200, 82), (250, 99), (290, 110), (320, 124), (344, 138), (364, 147), (384, 158), (404, 169), (424, 181), (431, 185)]; R0 = [(200, -38), (260, -39), (300, -44), (330, -50), (380, -47), (404, -42), (431, -34)]; R1 = [(200, -16), (260, -16), (300, -18), (330, -20), (380, -17), (404, -13), (431, -7)]
    y = np.linspace(200, 431, 140)[:, None]; a = np.linspace(-np.pi, np.pi, 100)-np.pi/2; l0, l1, f0, f1 = (ip(y, q) for q in (A0, A1, R0, R1)); P = W((l0+l1)/2+(l1-l0)/2*np.sin(a), (f0+f1)/2+(f1-f0)/2*np.cos(a), y-.2*((l1-l0)/2*np.sin(a)))
    T.append(Teil('arm', P, dict(f=[(x_, y_) for x_, y_ in ((374, 338), (384, 338), (394, 362), (406, 386), (418, 406), (430, 424), (409, 428), (398, 410), (385, 392), (375, 372))], s=[(645, 330), (661, 330), (668, 380), (665, 404), (653, 428), (628, 424), (632, 400), (637, 370)]), 'arm', g_arm, 1, kachel=(318, 266, 341, 300), kbis=.55, beid=True, grenze=lambda la, yy: sm(yy, 322, 328))); P = np.concatenate([P[-1:]*(1-q)+P[-1:].mean(1, keepdims=True)*q+np.array([0, 0, .006*q]) for q in (0, .15, .6, 1)]); T.append(Teil('stulpe', P, {}, 'futter', fest('foreL'), 1, farbe=(.2, .17, .14), dicht=.2))
    aermel(BA); schultern(); kopf()
def aermel(BA):      # offener Hängeärmel: Rinne, die nach außen offen ist
    ys = [222, 262, 310, 370, 440, 500, 545, 616]; S = [[(104, -28), (82, 0), (61, -28), (82, -55), (104, -31)], [(109, -26), (90, 3), (70, -27), (90, -57), (110, -32)], [(120, -13), (103, 6), (82, -21), (103, -59), (125, -46)], [(123, -1), (104, 9), (86, -22), (109, -63), (140, -55)], [(125, 7), (108, 11), (91, -25), (118, -69), (150, -63)], [(127, 11), (112, 9), (98, -29), (124, -74), (152, -70)], [(128, 6), (116, 1), (105, -33), (128, -76), (148, -75)], [(128, -26), (124, -36), (124, -48), (128, -60), (134, -64)]]
    S = np.array(S, float); u = np.linspace(0, 1, 150); q = Pc(np.linspace(0, 1, 5), S, axis=1)(u); saum = np.interp(u, [0, .14, .32, .5, .68, .86, 1], [512, 538, 578, 614, 590, 560, 542]); v = np.linspace(0, 1, 190)[:, None]; y = 222+(saum-222)*v; F = Pc(ys, q, axis=0); Q = np.stack([F(y[:, j])[:, j] for j in range(len(u))], 1); fm = sm(y, 330, 520)*np.clip(np.minimum(u, 1-u)*7, 0, 1); fs = np.sin(u*24+.6*np.sin(u*9)); P = W(Q[..., 0], Q[..., 1], y); n = normal(P); mi = P-W(np.interp(y, ys, S[:, [0, 4], 0].mean(1)), np.interp(y, ys, S[:, 2, 1]), y); sg = 1 if (n*mi).sum() > 0 else -1; P = P+n*sg*(1.7*m*fs*fm)[..., None]
    T.append(Teil('aermel', P, dict(f=[(314, 246), (322, 250), (334, 262), (345, 270), (356, 292), (360, 318), (348, 342), (337, 336), (326, 318), (318, 285)], b=[(1080, 268), (1096, 272), (1106, 296), (1106, 340), (1095, 348), (1086, 320), (1080, 290)]), 'mix', g_aermel, sg, kachel=SAMT, schaerfe=2.5, borte=dict(bild=BA, breite=10.5, kanten=('links', 'unten', 'rechts'), frei=1.0), dicht=1.1)); T[-1].tal = (.5-.5*fs)*fm; T.append(Teil('aermel_f', P-n*sg*.0035, {}, 'stoff', g_aermel, -sg, kachel=SAMT, borte=dict(bild=BA, breite=11, kanten=('links', 'unten', 'rechts'), frei=1.0), dicht=.6))
RA = [[(605, 196.5), (614, 196.3), (640, 192.4), (664, 195.2), (680, 203.5)], [(609, 212), (617, 220.5), (640, 223.6), (664, 228.6), (683, 242.5)], [(613, 224), (618, 238), (639, 251.5), (662, 263.5), (681, 278)]]; IN = [[(606, 195.5), (622, 188), (645, 178), (662, 181), (676, 195)], [(610, 206), (623, 200), (645, 198.5), (664, 204), (683, 222)], [(614, 223), (627, 226), (645, 231), (663, 241), (680, 258)]]
def blattbild(k, nu, nv):      # gemaltes Blatt der Seitenansicht über die ganze Platte gelegt, hinten gespiegelt
    u = np.linspace(0, 1, nu); x = np.where(u < .66, u/.66, 1-(u-.66)*1.6)*4; f = lambda L: Pc(range(5), np.array(L, float))(x); v = np.clip(np.arange(nv)/41, 0, 1)[:, None]; r_, i_ = f(RA[k]), f(IN[k]); q = i_*(1-v[..., None])+r_*v[..., None]; return [(596, 160), (695, 160), (695, 292), (596, 292)], lambda P: (q[..., 0], q[..., 1])
def schultern():
    R = [[(36, 18, 200), (58, 17, 200), (83, 6, 197), (103, -20, 201), (115, -54, 212), (80, -66, 204), (33, -61, 199)], [(52, 13, 205), (62, 15, 216), (84, 5, 224), (105, -22, 235), (118, -60, 248), (90, -69, 229), (54, -64, 206)], [(57, 8, 214), (65, 10, 237), (85, 1, 254), (105, -22, 265), (118, -58, 283), (93, -68, 263), (60, -63, 222)]]
    I = [(34, 14, 189), (43, 6, 179), (50, -8, 174), (53, -26, 171), (51, -42, 173), (43, -55, 179), (32, -60, 187)]; u = np.linspace(0, 1, 120); kn = [0, .16, .34, .5, .66, .84, 1]; vor = Pc(kn, np.array(I, float))(u)
    for k, r in enumerate(R):
        rim = Pc(kn, np.array(r, float))(u); inn = vor.copy(); v = np.linspace(0, 1, 42)[:, None, None]; aus = (inn+rim)/2-np.array([42, -26, 236.]); aus /= np.linalg.norm(aus, axis=-1, keepdims=True); Q = inn*(1-v)+rim*v+aus*(5., 7., 6.)[k]*np.sin(np.pi*np.clip(v*.92, 0, 1))+aus*1.4*v**6; Q = np.concatenate([Q, Q[-1:]-aus*2.4, Q[-4:-3]-aus*3.4, Q[-14:-13]-aus*3.7]); q = .26+.17*k
        T.append(Teil(f'platte{k}', W(Q[..., 0], Q[..., 1], Q[..., 2]), dict(f=[(286, 198), (303, 179), (323, 184), (343, 196), (358, 212), (364, 247), (364, 281), (348, 266), (330, 254), (316, 238), (308, 212)], s=[(602, 199), (620, 184), (645, 172), (667, 178), (681, 196), (687, 214), (686, 248), (682, 283), (662, 266), (636, 252), (616, 236), (609, 212)], b=[(967, 197), (952, 185), (930, 187), (905, 199), (884, 211), (877, 247), (878, 286), (905, 265), (932, 250), (945, 225), (950, 202)]), 'silber', (lambda q: lambda P: (lambda s: {'chest': 1-s, 'armL': s})(q*sm(B.pix(P)[0], 48, 84)))(q), 1, zu='rim', dicht=1.2, rueck=-1, ero=1.9)); T[-1].eigen = blattbild(k, len(u), Q.shape[0]); T[-1].ton = (.60, .72, .80)[k] if GR else 1; vor = rim-aus*3.4+(inn-rim)*.18
HK = (712, 196, 800, 232)      # Haarprobe im Kopfblatt
def g_haar(P): return {'head': np.ones(P.shape[:-1])}
def kopf():
    pl = lambda t: (lambda y: np.interp(y, [a for a, _ in t], [b for _, b in t])); P, lm = gesicht(m, 39, (Y0-91)*m, .92, .05); ly = lambda i: Y0-lm[i][2]/m; lx = lambda i: lm[i][1]/m; q_ = 1-.17*sm(B.pix(P)[2], 70, 57); P[..., 1] *= q_; P[..., 0] = (P[..., 0]+20*m)*q_-20*m; P[..., 2] -= .010*sm(B.pix(P)[2], 62, 48); ey = np.mean([ly(q) for q in (36, 39, 42, 45)]); br = np.mean([ly(19), ly(24)]); mu = np.mean([ly(62), ly(66)]); print('Auge %.1f Braue %.1f Nase %.1f Mund %.1f Kinn %.1f, Augen %.1f %.1f Mund %.1f' % (ey, br, ly(33), mu, ly(8), lx(42), lx(45), lx(54)))
    gy = pl([(ey-40, 175), (br, 284), (ey, 310), (ly(33), 374), (mu, 409), (ly(8), 473), (ly(8)+20, 540)]); hy = pl([(ey-40, 178), (br, 286), (ey, 311), (ly(33), 374), (mu, 411), (ly(8), 470), (ly(8)+20, 536)]); gx = pl([(-45, 290-160), (-lx(45), 222), (-lx(42), 268), (0, 292), (lx(42), 318), (lx(45), 362), (45, 290+160)]); hx = lambda lat, fwd: 620+(39-fwd)*3.3
    fm = [(216, 240), (244, 208), (292, 203), (340, 208), (367, 240), (376, 300), (376, 360), (372, 410), (350, 452), (315, 470), (270, 470), (232, 452), (210, 410), (206, 360), (207, 300)]; T.append(Teil('gesicht', P, dict(f=fm, s=fm), 'haut', fest('head'), 1, spiegel=False, schaerfe=3, dicht=3., kopf=dict(f=(HB, lambda lat, fwd: gx(lat), gy, fm), s=(HB, hx, hy, [(738, 300), (757, 335), (780, 390), (775, 440), (735, 466), (712, 440), (716, 380), (726, 330)])), gain=dict(s=.8)))
    # Haar: glatt nach hinten, Schale und Strähnen
    Wn = [(41.5, 2), (44.5, 14), (50, 24), (58, 31), (70, 35.5), (85, 37.5), (100, 35.5), (112, 29), (124, 22)]; Vn = [(41.5, -14), (44.5, 1), (50, 12.5), (59, 21.5), (70, 26), (85, 27.5), (124, 20)]; Hn = [(41.5, -30), (44.5, -42), (50, -51), (59, -59), (70, -66), (85, -68.5), (100, -64), (112, -55), (124, -46)]
    a = np.linspace(0, np.pi, 170); yb = np.interp(np.degrees(a), [0, 12, 24, 40, 54, 66, 76, 83, 89, 97, 106, 120, 180], [60, 59.5, 61, 67, 77, 88, 96, 95, 89, 92, 113, 123, 126]); hf = [(292, 158), (340, 164), (378, 196), (400, 250), (404, 305), (386, 300), (376, 250), (350, 210), (292, 199)]; hs = [(700, 206), (722, 180), (775, 158), (850, 158), (920, 192), (960, 250), (968, 300), (945, 330), (925, 360), (915, 414), (880, 408), (862, 350), (880, 304), (800, 306), (780, 330), (755, 290), (732, 245), (710, 212)]; yk = lambda y: 310+(y-91)*3.36
    v = np.linspace(0, 1, 120)[:, None]**1.6; y = 41.5+(yb-41.5)*v; c, s = np.cos(a), np.sin(a); vv, hh, ww = ip(y, Vn), ip(y, Hn), ip(y, Wn); st = .9*np.sin(a*26+2*np.sin(y/11))*sm(y, 50, 70); P = W((ww+st)*np.abs(s)**.95, (vv+hh)/2+((vv-hh)/2+st)*np.sign(c)*np.abs(c)**.95, y); n = normal(P); P = np.concatenate([P[:1]*.02+P[:1].mean(1, keepdims=True)*[.98, 0, .98], P, P[-1:]-n[-1:]*.002, P[-8:-7]-n[-8:-7]*.006])
    T.append(Teil('haar', P, dict(f=hf, s=hs, b=[(1001, 44), (1020, 50), (1034, 68), (1037, 92), (1030, 118), (1001, 122)]), 'haar', fest('head'), 1, dicht=1.6, schaerfe=2, gain=dict(b=.6), kopf=dict(f=(HB, lambda lat, fwd: 292+lat*3.12, yk, hf), s=(HB, hx, yk, hs))))
    def auf(a, y, ab): c, s = np.cos(a), np.sin(a); vv, hh, ww = ip(y, Vn), ip(y, Hn), ip(y, Wn); return W((ww+ab)*np.sign(s)*np.abs(s)**.95, (vv+hh)/2+((vv-hh)/2+ab)*np.sign(c)*np.abs(c)**.95, y)
    KH = Blatt('/tmp/ab/bl/silentwing-a-koepfe-4.png', 0, 0, 0, 0, 1.); HAAR = (1012, 60, 1026, 100)
    for sg in (1, -1):
        for j in range(17):
            q = j/16; a0, y0 = (lambda A_: (A_, np.interp(A_, np.degrees(a), yb)-1.6))(np.interp(q, [0, .4, .75, 1], [5, 36, 66, 100])) if j % 3 else (np.interp(q, [0, 1], [12, 120]), np.interp(q, [0, 1], [52, 47.5])); y1 = np.interp(y0, [47, 60, 95], [92, 99, 114]); rr = 3.3
            t = np.linspace(0, 1, 90); aa = np.radians(a0+(172-a0)*t**1.08); yy = y0+(y1-y0)*t**1.35; ab = -.9+1.3*np.sin(np.pi*t)**.7+.35*np.sin(t*8+j*2); P = rohr(auf(sg*aa, yy, ab), np.interp(t, [0, .12, .8, 1], [.35, 1, 1, .6])*rr*m, 12, .42); T.append(Teil(f'straehne{j}{sg}', P, {}, 'haar', fest('head'), aussen(P), spiegel=False, kachel=HAAR, dicht=.9))
        for j, L in enumerate(np.arange(1.7, 27, 3.6)):      # über den Scheitel nach hinten gekämmt
            t = np.linspace(0, 1, 90); yg = np.linspace(41.5, 112, 400); fo = ip(59.5, Vn)-.35*L-.2*L*L/12; fw = fo+(-58-fo)*t; la = L*(1-.65*t**3)+.8*np.sin(t*9+j*2)*t; iy = ((la[:, None]/ip(yg, Wn))**2+((fw[:, None]-(ip(yg, Vn)+ip(yg, Hn))/2)/((ip(yg, Vn)-ip(yg, Hn))/2))**2 <= 1).argmax(1); yy = g1(yg[iy], 2); P = rohr(W(sg*la, fw, yy+.3-.7*np.sin(np.pi*t)), np.interp(t, [0, .12, .85, 1], [.4, 1, 1, .6])*3.2*m, 12, 1.); q = P-P.mean(1, keepdims=True); P = P-q*[0, 0, .5]; T.append(Teil(f'straehneo{j}{sg}', P, {}, 'haar', fest('head'), aussen(P), spiegel=False, kachel=HAAR, dicht=.9))
        for j, (x, l, f0) in enumerate(((31, 30, -9),)): t = np.linspace(0, 1, 50); P = rohr(W(sg*(x-6*t+2*np.sin(t*8+j)*t), f0-10*t+2*np.sin(t*7), 92+l*t), np.interp(t, [0, .2, 1], [1.4, 2.0, .3])*m, 7); T.append(Teil(f'str{j}{sg}', P, {}, 'haar', fest('head'), aussen(P), spiegel=False, kachel=HAAR, dicht=1.))
    # geflochtener Knoten: drei Stränge im Kreis, Mitte als Knopf
    t = np.linspace(-np.pi, np.pi, 260); mx, my, mz = 0, -71, 106
    for k in range(3): ph = t*4+k*2*np.pi/3; r_ = 11.2+3.4*np.sin(ph); p = W(mx+r_*np.sin(t), my-2.2*np.sin(2*ph)-1.5, mz-r_*.94*np.cos(t)); P = rohr(p, 4.5*m, 14, .9); T.append(Teil(f'zopf{k}', P, {}, 'haar', fest('head'), aussen(P), spiegel=False, kachel=HAAR, dicht=1.))
    for i, (r_, fw_) in enumerate(((6.8, -75.5), (12, -66))): th = np.linspace(0, np.pi, 24)[:, None]; ph = np.linspace(-np.pi, np.pi, 34); P = W(r_*np.sin(th)*np.cos(ph), fw_-r_*.75*np.cos(th), mz-r_*np.sin(th)*np.sin(ph)); T.append(Teil(f'zopfm{i}', P, {}, 'haar', fest('head'), 1 if (normal(P)*(P-P.mean((0, 1)))).sum() > 0 else -1, spiegel=False, kachel=HAAR, dicht=.9))
    # Ohr
    OM = [(790, 390), (789, 335), (800, 312), (830, 304), (877, 302), (856, 350), (830, 384)]; u = np.linspace(-1, 1, 26); v = np.linspace(0, 1, 34)[:, None]; ox = 634+25*v; oy = 105-15*v-2*np.sin(np.pi*v); hb = 12.5*(1-v)**.75*(1-.25*(1-v)**4); lat = 33+14*v**1.1-3.4*(1-u*u)*(1-v)**.5+0*u
    for sg, sei in ((0, 1), (-1.8, -1)): T.append(Teil('ohr'+str(sei), W(lat+sg, 620-(ox-.35*hb*u), oy+hb*u), dict(s=OM), 'haut', fest('head'), sei, dicht=2.5 if sei > 0 else .8, kopf=dict(s=(HB, hx, pl([(85, 294), (117, 396)]), OM))))
    K.mulden(W(0, -20, 88), .9)
# ---- Stab, Hände, Knochen
NEIG, SCHAFT = 14, .0135 if not GR else .0155; HAND = W(174, -20, 428); GRIFF = HAND-hand.griff(NEIG, SCHAFT, 0)[5]; K.HAND, K.GRIFF = HAND, GRIFF; YG = 393; UNT, OBE = -(896-YG)*m, (YG-24)*m; GS = GRIFF*[1, -1, 1]
def rig():
    r = hof.rig(); H = {b: (r.parent[b], r.head[b]) for b in r.names}; S = lambda b, p: H.__setitem__(b, (H[b][0], V(*p)))
    S('hips', W(0, -12, 352)); S('spine', W(0, -12, 312)); S('chest', W(0, -12, 262)); S('neck', W(0, -27, 170)); S('head', W(0, -24, 140)); S('jaw', W(0, 2, 124)); S('capeA', W(0, -60, 130)); S('capeB', W(0, -64, 180)); S('skirtF', W(0, 46, 352)); S('skirtB', W(0, -70, 352))
    for n, y in (('L', 1), ('R', -1)):
        for b, q in (('arm', W(62, -28, 196)), ('fore', W(109, -34, 322)), ('thigh', W(32, -6, 375)), ('shin', W(66, 2, 610)), ('foot', W(86, 20, 838))): S(b+n, q*[1, y, 1])
        S('hand'+n, HAND*[1, y, 1]); S('item'+n, GRIFF*[1, y, 1])
        for k in 'FSB':
            for b in 'ru': p = H[b+k+n]; H[b+k+n] = (p[0], p[1]-V(0, 0, ZR))
    for n, y in (('L', 1), ('R', -1)): H['aer'+n] = ('fore'+n, W(109, -34, 322)*[1, y, 1])
    H['bahnU'] = ('skirtF', W(0, 55, 600)); return Rig(H)
def waffen():
    sw = lambda x, y, d=0.: GS+np.stack(np.broadcast_arrays(np.asarray(d, float)*m, (np.asarray(x, float)-1232)*m, (YG-np.asarray(y, float))*m), -1); dk = 1.25 if GR else 1.
    ys = np.concatenate([np.linspace(158, 862, 300), np.linspace(864, 897, 50)]); h = np.interp(ys, [158, 180, 863, 865, 868, 872, 875, 877, 890, 896, 897], [4.6, 6.2, 6.2, 7.2, 6.4, 6.4, 7.2, 6.0, 4.8, 4.4, 1.]); a = np.linspace(-np.pi, np.pi, 26); P = sw(1232+h[:, None]*dk*np.cos(a), ys[:, None], h[:, None]*dk*np.sin(a)); t = Teil('stab', P, {}, 'holz', None, aussen(P), spiegel=False, dicht=1.3); px_ = 1232+.86*h[:, None]*(1-2*np.abs(a)/np.pi); py_ = np.broadcast_to(ys[:, None], px_.shape); t.eigen = ([(1222, 150), (1243, 150), (1243, 899), (1222, 899)], lambda P: (px_, py_)); t.bone = 'itemR'; T.append(t)
    Z = dict(a=([(1229, 172), (1225, 145), (1217, 122), (1211, 105), (1212, 90), (1215, 76), (1222, 58), (1228, 42), (1229, 24)], [2.6, 2.6, 2.6, 2.4, 2.3, 2.0, 1.7, 1.9, .3], [2, 4, 5, 4, 2, 1, 0, 0, 0]), b=([(1212, 90), (1214.5, 76), (1213.5, 66), (1211, 59)], [1.6, 1.5, 1.1, .3], [2, 5, 8, 10]), c=([(1231, 175), (1233, 142), (1230, 122), (1222, 107), (1216, 92), (1219, 79), (1226, 69)], [2.8, 2.6, 2.2, 1.8, 1.5, 1.1, .3], [-3, -8, -12, -14, -13, -10, -7]), d=([(1233, 172), (1238, 145), (1245, 130), (1251, 112), (1252, 98), (1248, 82), (1247, 72), (1251, 59)], [2.7, 2.7, 2.6, 2.4, 2.2, 1.8, 1.4, .3], [-2, -4, -5, -4, -2, 0, 1, 2]), e=([(1248, 82), (1240, 65), (1233, 55), (1235, 48)], [1.6, 1.5, 1.2, .3], [0, 3, 3, 1]), f=([(1232, 150), (1231, 126), (1236, 112), (1242, 98), (1246, 84), (1244, 74)], [2.4, 2.0, 1.8, 1.6, 1.3, .3], [6, 11, 14, 14, 11, 8]), g=([(1241, 100), (1235, 88), (1229, 80)], [1.3, 1.1, .3], [14, 11, 8]), h=([(1243, 134), (1250, 121), (1254, 110)], [1.6, 1.3, .3], [-4, -8, -11]), i=([(1229, 168), (1222, 149), (1218, 138)], [1.7, 1.4, .3], [4, 7, 9]))
    for n, (p, r_, d) in Z.items(): p = kurve(np.c_[p, d], 40); r_ = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(r_)), r_); P = rohr(sw(p[:, 0], p[:, 1], p[:, 2]), r_*m*(1.45 if GR else 1.1), 10); t = Teil('zweig_'+n, P, {}, 'holz', fest('itemR'), aussen(P), spiegel=False, kachel=(1228, 500, 1236, 560), dicht=1.); T.append(t)
    al = np.linspace(-np.pi, np.pi, 24); v = np.linspace(0, 1, 26); r_ = 9.6*np.sin(np.pi*v**.86)**.85*(1.15 if GR else 1); P = sw(1231+r_[:, None]*np.cos(al), (84+27*v)[:, None], r_[:, None]*np.sin(al)*.9); t = Teil('kristall', P, {}, 'kristall', fest('itemR'), aussen(P), spiegel=False, farbe=(.80, .87, .92) if not GR else (.66, .75, .82), dicht=1.); t.leuchten = .7 if GR else .35; T.append(t)
def haende(dazu, xy, C, O, N):
    K.hautfeld(C, O, xy[0], xy[1]); st = 0 if GR else 2; g = list(hand.griff(NEIG, SCHAFT, st)); g[0] = g[0]*[1, -1, 1]; g[1] = g[1][:, ::-1]; g[4] = g[4]*[1, -1, 1]; K.hand_dazu(dazu, xy, N, g, GS, 'handR', False)
    P, F, t, na, G, n = hand.hand(((14, 34, 20), (18, 38, 24), (22, 42, 26), (28, 44, 26)), (30, 10, 14, 18), spreiz=(-1, 0, 1, 2), stufen=st); K.hand_dazu(dazu, xy, N, (P-G['wrist'], F, t, na, n), HAND, 'handL', False)
K.bau, K.waffen, K.rig, K.haende = bau, waffen, rig, haende
from hof import E, pitch, yaw, roll, rot, ease, keys, nrm, _teil
def zwischen(A, B_, k): return A@_teil(A.T@B_, k)
def lage(d, u): d = nrm(d); u = nrm(u-d*(u@d)); return np.stack([u, np.cross(u, d), -d], 1)      # Finger nach d, Daumen nach u
class Weberin(hof.Hof):
    stride = .24; width = -.05
    LI = ((.13, .335, 1.02), (.45, .10, -1), (.9, -.2, .3))      # linke Hand in Ruhe: Ort, Finger, Daumen
    def stab(s, p, ort, d, bend=(-.6, -1, -.5)): s.griff(p, ort, nrm(V(*d)), bend=bend)
    def linke(s, p, ort, d, u, bend=(-.6, 1, -.5)): p.reach('armL', 'foreL', 'handL', V(*ort), V(*bend), lage(V(*d), V(*u)))
    def aermel(s, p, k=.25, weh=0., t=0.):      # Ärmel hängen senkrecht, wie weit auch der Unterarm gehoben ist
        C = p.world('chest')[0]; Y = yaw(math.degrees(math.atan2(C[1, 0], C[0, 0])))
        for n, y in (('L', 1), ('R', -1)): F = p.world('fore'+n)[0]; p.R['aer'+n] = F.T@pitch(weh+1.5*math.sin(2*math.pi*t-y))@zwischen(Y, F, k)
    def rock(s, p, wehen=0., t=0.):      # Schuppenbahn knickt am Knie und hängt darunter senkrecht
        hof.Hof.rock(s, p, wehen, t); _hg = _teil(p.world('hips')[0].T, .75); p.R['skirtF'] = _hg@_teil(_hg.T@p.R['skirtF'], .55); R = p.world('skirtF')[0]; H_ = p.world('hips')[0]; Y = yaw(math.degrees(math.atan2(H_[1, 0], H_[0, 0]))); p.R['bahnU'] = R.T@pitch(.25*wehen+2*math.sin(2*math.pi*t))@zwischen(Y, R, .18)
    def zahm(s, p, grad):      # hintere Schöße: Neigung gegen die Senkrechte auf grad begrenzen
        for n in 'LR':
            for b in ('rB'+n, 'uB'+n):
                R = p.world(b)[0]; h = R@V(0, 0, -1); w = math.degrees(math.acos(np.clip(-h[2], -1, 1)))
                if w > grad: Q = p.world(s.rig.parent[b])[0]; p.R[b] = Q.T@rot(np.cross(h, V(0, 0, -1)), .85*(w-grad))@R
    def sohlen(s, p, k=0.):
        for n, y in (('L', 1), ('R', -1)):
            R, A = p.world('foot'+n); t = min(p.point('foot'+n, W(87, f, 895)*[1, y, 1])[2] for f in (-12, 50, 116))
            if t < 0: p.reach('thigh'+n, 'shin'+n, 'foot'+n, A+V(0, 0, -t), V(1-.9*k, y*(.25+.5*k), -.25-.6*k), R)
    def ruhe(s, p, w=0., bob=0.): s.stab(p, (.17, -.355, 1.085), (0, 0, 1)); q = s.LI; s.linke(p, V(*q[0])+V(0, 0, bob+.004*w), q[1], q[2])
    def idle(s, p, t): hof.Hof.idle(s, p, t); s.aermel(p, .2, 0, t)
    def walk(s, p, t):
        hof.Hof.walk(s, p, t); a = 2*math.pi*t; c = math.cos(a); s.stab(p, (.19+.07*c, -.35, 1.10+.025*(1-c)), (.06-.10*c, 0, 1)); s.linke(p, (.13-.10*c, .33, 1.0+.012*abs(c)), (.40-.25*c, .08, -1), (.9, -.2, .3)); s.rock(p, 9+2*math.sin(2*a), t*2); s.aermel(p, .3, 9+2*math.sin(2*a), t*2)
    def lauf(s, p, t, S=.52, D=.38, hub=.20):
        hof.Hof.lauf(s, p, t, S, D, hub); a = 2*math.pi*t; c = math.cos(a); _, C = p.world('chest'); s.stab(p, (C[0]+.07+.06*c, -.35, C[2]-.31+.02*c), (.80, .13, .52), (-1, -.7, -.3)); s.linke(p, (C[0]+.10-.18*c, .33, C[2]-.24-.05*c), (.8, -.1, -.45), (.5, -.3, .9), (-1, .6, -.5)); s.rock(p, 22+5*math.sin(2*a), t*2); s.zahm(p, 34); s.aermel(p, .12, 19+5*math.sin(2*a), t*2)
    ST, LH = ((.27, -.25, -.20), (.34, .22, 1)), ((.35, .20, -.13), (.72, -.1, .70), (-.4, -.75, .5))
    def ready(s, p, t):
        hof.Hof.ready(s, p, t); w = math.sin(4*math.pi*t); _, C = p.world('chest'); C = V(C[0], 0, C[2]); s.stab(p, C+V(*s.ST[0])+V(0, 0, .008*w), s.ST[1]); s.linke(p, C+V(*s.LH[0])+V(0, 0, .012*w), s.LH[1], s.LH[2]); s.sohlen(p); s.aermel(p, .2, 0, t*2)
    def folge(s, t, *k): ts = [q[0] for q in k]; return Pc(ts, np.array([np.concatenate(q[1:]) for q in k], float))(np.clip(t, 0, 1))
    def attack(s, p, t, second=False):
        E.Eule.attack(s, p, t, False); p.move['itemR'] = V(0, 0, 0); k = lambda *q: float(keys(t, *q)); _, C = p.world('chest'); C = V(C[0], 0, C[2]); a, b = s.ST, s.LH
        if not second: r = s.folge(t, (0, *a), (.24, (.02, -.34, .02), (-.42, .10, .95)), (.40, (.44, -.12, -.02), (.80, .12, .60)), (.55, (.42, -.12, -.06), (.76, .12, .64)), (1, *a)); l = s.folge(t, (0, *b), (.24, (.40, .16, -.05), (.8, -.1, .6), (-.3, -.8, .5)), (.42, (.02, .36, -.26), (.3, .5, -.7), (.7, -.3, .5)), (.60, (.05, .36, -.26), (.35, .45, -.7), (.7, -.3, .5)), (1, *b))
        else: r = s.folge(t, (0, *a), (.26, (.02, -.40, .10), (-.35, -.62, .72)), (.40, (.42, -.06, .00), (.86, .25, .48)), (.54, (.36, .02, -.10), (.55, .80, .42)), (1, *a)); l = s.folge(t, (0, *b), (.26, (.30, .22, -.05), (.7, -.2, .7), (-.3, -.8, .5)), (.42, (.10, .38, -.12), (.2, .9, .1), (.6, -.1, .8)), (.62, (.12, .38, -.14), (.25, .9, .05), (.6, -.1, .8)), (1, *b))
        s.stab(p, C+r[:3], r[3:]); s.linke(p, C+l[:3], l[3:6], l[6:]); s.sohlen(p); s.rock(p, 10*k((0, 0), (.3, -.3), (.5, 1), (1, 0)), t); s.aermel(p, .25, k((0, 0), (.28, 6), (.46, -16), (.7, 6), (1, 0)), t)
    def cast(s, p, t):      # Stab hoch, freie Hand öffnet sich nach oben
        hof.Hof.cast(s, p, t); u = float(keys(t, (0, 0), (.42, 1), (.70, 1), (1, 0))); q = s.LI; s.stab(p, V(.17, -.355, 1.085)*(1-u)+V(.24, -.33, 1.60)*u, V(0, 0, 1)*(1-u)+V(.10, .10, 1)*u, (-.6, -1, -.5)); s.linke(p, V(*q[0])*(1-u)+V(.27, .42, 1.56)*u+V(.10, .04, 0)*math.sin(math.pi*u), V(*q[1])*(1-u)+V(.35, .45, .85)*u+V(.6, .3, 0)*math.sin(math.pi*u), V(*q[2])*(1-u)+V(-.75, .55, .1)*u); s.aermel(p, .12, 0, t)
    def death(s, p, t):
        hof.Hof.death(s, p, t); k1 = ease(t/.40); k2 = ease((t-.30)/.45)
        S = p.world('armL')[1]; h = p.world('handL')[1]; z = V(S[0]+.30, S[1]+.36, .06); q = h*(1-k2)+z*k2; p.reach('armL', 'foreL', 'handL', q, V(-.6, 1, .5+.8*k2), zwischen(lage(V(.45, .1, -1), V(.9, -.2, .3)), lage(V(.8, .4, -.06), V(.35, -1, .1)), k2)); s.sohlen(p, k2)
        p.R['bahnU'] = _teil(p.R['bahnU'], 1-k2); p.R['skirtF'] = _teil(p.R['skirtF'], 1-k2)
        for n in 'LR':
            for k, w in (('F', 0), ('S', -4), ('B', -13)): p.R['r'+k+n] = zwischen(p.R['r'+k+n], pitch(w), k2); p.R['u'+k+n] = zwischen(p.R['u'+k+n], pitch(w*.4), k2)
        S0 = p.R['skirtF'].copy()
        for w in sorted(range(-175, 176, 5), key=abs):
            p.R['skirtF'] = S0@pitch(w)
            if min(p.point('skirtF' if q < 600 else 'bahnU', W(0, 60, q))[2] for q in (400, 520, 640, 760, 855)) > min(.02, p.world('skirtF')[1][2]-.02): break
        else: p.R['skirtF'] = S0
        for n, y in (('L', 1), ('R', -1)):
            for k, ws, ys in (('F', (.35, .8, 1.2), (480, 640, 822)), ('S', (1.2, 1.6, 2.0), (480, 640, 822)), ('B', (2.4, 2.7, 2.95), (480, 640, 822))):
                for b in 'ru':
                    b += k+n; pts = [rumpf(np.array(w), np.array(float(q)), 1.5)*[1, y, 1] for w in ws for q in (ys if b[0] == 'u' else ys[:1])]; s.heben(p, b, pts)
        z = p.point('itemR', GS+V(0, 0, (YG-897)*m))[2]; A = p.world('itemR')[0]@V(0, 0, 1)      # Stab rutscht durch die Hand, statt in den Boden zu dringen
        if z < .01 and A[2] > .15: p.move['itemR'] = p.move.get('itemR', V(0, 0, 0))+p.world('handR')[0].T@(A*(.01-z)/A[2])
        s.aermel(p, .2+.8*k2, 0, 0)
        for n, y in (('L', 1), ('R', -1)): s.heben(p, 'aer'+n, [W(la, fw, q)*[1, y, 1] for la, fw, q in ((124, -48, 614), (128, 6, 530), (148, -75, 545), (100, -28, 500), (124, 4, 420), (145, -62, 420))])
    def heben(s, p, b, pts, frei=.025):      # dreht einen Stoffknochen, bis nichts unter dem Boden liegt
        for _ in range(55):
            hz = [p.point(b, x) for x in pts]; i = int(np.argmin([q[2] for q in hz]))
            if hz[i][2] > frei: break
            C = p.world(b)[1]; e = hz[i]-C; h = V(e[0], e[1], 0); h = h if np.linalg.norm(h) > .05 else V(-1, 0, 0); Wp = p.world(s.rig.parent[b])[0]; p.R[b] = Wp.T@rot(np.cross(V(0, 0, -1), nrm(h)), 3)@Wp@p.R[b]
if GR: K.SILBER = .14
if __name__ == '__main__': K.fertig('ThornWeaver' if GR else 'Weberin', H+('/ThornWeaver' if GR else '/aus_wb'), Weberin, 1.80)
