"""Silentwing-Klingenläufer (EL_BladeRunner) nach 4-klingenlaeufer.png; nutzt Aufbau und Werkzeuge des Kriegers"""
import krieger; from krieger import *; import krieger as K; from gesicht import gesicht; from scipy.interpolate import PchipInterpolator as Pc
GR = 'grob' in ARG; SH = '/tmp/ab/bl/4-klingenlaeufer.png'; B = K.B = Blatt(SH, 254.5, 630, 1009, 745, .0026); m = K.m = B.m; T = K.T; T.clear(); Y0 = 745; W = lambda lat, fwd, y: B.welt(lat, fwd, y)
K.HAUT = (393, 384, 402, 396); K.HAARTON = (.57, .55, .525) if GR else (.77, .75, .73); K.HAARREL = .7; K.FEIN *= .85 if GR else 1; HB = Blatt('/tmp/ab/bl/silentwing-a-koepfe-3.png', 0, 0, 0, 0, 1.); hp = lambda L: [(x+1086, y) for x, y in L]
TW = [(108, 24), (118, 25), (126, 26.5), (132, 32), (138, 42), (144, 48), (155, 55), (170, 60), (190, 61), (215, 61), (235, 60), (245, 57), (255, 53.5), (270, 51), (285, 50), (305, 54), (325, 60), (345, 67), (365, 71), (385, 75), (405, 77), (425, 78), (445, 80), (465, 82), (485, 84), (600, 92), (700, 96)]
TV = [(108, 4), (118, 7), (128, 13), (145, 20), (155, 28), (165, 35), (185, 41), (215, 46), (245, 47), (285, 46), (325, 49), (365, 50), (445, 51), (525, 52), (600, 54), (700, 54)]
TH = [(108, -40), (120, -42), (130, -45), (140, -49), (145, -51), (165, -57), (185, -60), (205, -57), (215, -54), (245, -46), (285, -40), (325, -53), (365, -62), (405, -66), (445, -69), (485, -74), (525, -79), (565, -84), (605, -88), (645, -91), (700, -94)]
def rumpf(a, y, ab=0., n=2.25):
    c, s = np.cos(a), np.sin(a); e = 2/n; v, h, w = ip(y, TV)+ab, ip(y, TH)-ab, ip(y, TW)+ab; return W(w*np.sign(s)*np.abs(s)**e, (v+h)/2+(v-h)/2*np.sign(c)*np.abs(c)**e, y)
def winkel(lat, y, n=2.25): return np.arcsin(np.clip(np.asarray(lat)/ip(y, TW), 0, 1)**(n/2))
def g_rumpf(P): y = B.pix(P)[2]; a = sm(y, 152, 126); b = sm(y, 252, 222); c = sm(y, 306, 274); return {'neck': a*.6, 'chest': b*(1-a*.6), 'spine': (1-b)*c, 'hips': (1-b)*(1-c)}
def g_rock(P): lat, fwd, y = B.pix(P); v, h, w = ip(y, TV), ip(y, TH), ip(y, TW); return hof.gewicht(np.arctan2(np.abs(lat)/w, (fwd-(v+h)/2)/((v-h)/2)), P[..., 2]+.14, 1.)
def g_bein(P): y = B.pix(P)[2]; k = sm(y, 510, 568); f = sm(y, 672, 700); return {'thighL': 1-k, 'shinL': k*(1-f), 'footL': k*f}
def g_arm(P): lat, _, y = B.pix(P); s = sm(y+(lat-60)*.35, 160, 198); k = sm(y, 262, 294); h = sm(y, 362, 380); return {'chest': 1-s, 'armL': s*(1-k), 'foreL': k*(1-h), 'handL': k*h}
SAMT = (1016, 330, 1052, 430); aussen = lambda P: 1 if (normal(P)*(P-P.mean(1, keepdims=True))).sum() > 0 else -1
def rohr(pfad, r, n=14, flach=1.):
    p = np.asarray(pfad, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t, [0.02, .03, 1.]) if abs(t[:, 2]).mean() < .8 else np.cross(t, [1., .02, .03]); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(t, u); a = np.linspace(-np.pi, np.pi, n); r = np.broadcast_to(np.asarray(r, float), len(p)); return p[:, None]+(u[:, None]*np.cos(a)[None, :, None]+v[:, None]*np.sin(a)[None, :, None]*flach)*r[:, None, None]
def bau():
    BV = streifen_kurve(B, [(265, 350), (272, 380), (278, 400), (283, 430), (288, 460), (291, 490), (292.5, 520), (293, 550)], 25); BH = streifen_kurve(B, [(1081, 440), (1081.5, 465), (1080, 490), (1074, 512), (1067, 536), (1059, 565), (1051, 595), (1042, 622)], 23)
    a = np.linspace(-.01, np.pi+.012, 150); oben = np.interp(np.degrees(a), [0, 8, 20, 35, 55, 80, 180], [160, 157, 150, 143, 136, 131, 128]); v = np.linspace(0, 1, 180)[:, None]; y = oben+(322-oben)*v; P = rumpf(np.broadcast_to(a, y.shape), y)
    T.append(Teil('rumpf', P, dict(f=[(252, 157), (264, 158), (274, 150), (290, 146), (299, 152), (303, 175), (308, 215), (311, 240), (307, 270), (306, 300), (314, 325), (252, 325)], s=[(604, 158), (618, 158), (614, 172), (610, 187), (616, 205), (624, 225), (630, 245), (632, 275), (622, 300), (622, 322), (582, 322), (582, 250), (585, 200), (594, 170)], b=[(1009, 126), (1033, 130), (1047, 141), (1057, 150), (1061, 180), (1067, 215), (1066, 238), (1061, 255), (1058, 280), (1064, 322), (1009, 322)]), 'mix', g_rumpf, 1, kachel=SAMT))
    u_ = np.interp(np.degrees(a), [0, 5, 8, 19, 35, 58, 80, 120, 180], [157, 147, 140, 130, 125, 120, 116, 112, 109]); v = np.linspace(0, 1, 60)[:, None]; y = oben-.4+(u_-oben+.4)*v; P = rumpf(np.broadcast_to(a, y.shape), y, .9)
    kv, ks = hp([(284, 672), (288, 625), (308, 562), (343, 515), (366, 495), (371, 477), (381, 495), (389, 525), (437, 578), (375, 622)]), hp([(703, 670), (714, 620), (734, 560), (790, 508), (870, 480), (922, 478), (936, 520), (970, 594), (880, 597), (790, 628)]); hy = lambda y: 75+(y-16.5)*4.03
    T.append(Teil('kragen', P, dict(f=kv, s=ks, b=[(1009, 109), (1025, 110), (1034, 114), (1037, 128), (1009, 130)]), 'stoff', g_rumpf, -1, dicht=1.6, schaerfe=1.6, kopf=dict(f=(HB, lambda lat, fwd: 1361+lat*4.08, hy, kv), s=(HB, lambda lat, fwd: 1686+(41-fwd)*4.02, lambda y: hy(y)+8, ks)))); T.append(Teil('kragen_f', rumpf(np.broadcast_to(a, y.shape), y, -.9), {}, 'futter', g_rumpf, 1, farbe=(.16, .20, .175), dicht=.15))
    y = np.linspace(84, 168, 40)[:, None]; a_ = np.linspace(0, np.pi, 44); P = W(ip(y, [(84, 20), (108, 20.5), (125, 21), (168, 24)])*np.sin(a_), ip(y, [(84, -10), (108, -9), (130, -10), (168, -4)])+ip(y, [(84, 20), (108, 20.5), (125, 19), (150, 24), (168, 28)])*np.cos(a_), y); T.append(Teil('hals', P, dict(f=[(253, 113), (273, 110), (274, 117), (262, 128), (258, 140), (256, 155), (253, 155)], s=[(618, 112), (640, 95), (652, 105), (636, 113), (622, 122)]), 'haut', lambda P: (lambda q: {'head': q, 'neck': 1-q})(sm(B.pix(P)[2], 138, 114)), 1))
    # Mantel: vorn zugeschnitten, hinten zwei lange Zipfel
    offen = lambda y: ip(y, [(312, 1), (320, 3.5), (340, 8), (360, 12), (380, 17), (400, 22), (420, 26), (440, 30), (460, 33), (480, 35), (500, 37), (600, 38)]); saum_v = lambda g: np.interp(g, [0, 23.7, 31, 40, 49, 63, 90, 120], [598, 595, 566, 541, 519, 499, 500, 504]); rad = lambda t: lambda y: np.radians(ip(y, t))
    def bahn(name, a0, a1, ys, masken, borte, falten=2.2, k=4.5, ab=1.2):
        u = np.linspace(0, 1, 120); v = np.linspace(0, 1, 170)[:, None]; y = 316+(ys(u)-316)*v; A0, A1 = a0(y), a1(y); A = A0+(A1-A0)*u; ph = A*k*2+.55*np.sin(A*7+1.3)+.35*sm(y, 380, 560); fs = np.sin(ph); fs = np.where(fs > 0, np.abs(fs)**.75, -np.abs(fs)**1.25); fm = sm(y, 330, 460)*np.clip(np.minimum(u, 1-u)*6, 0, 1); f = falten*fs*fm
        ab = (ab-8*np.clip((np.degrees(A)-97)/14, 0, 1)*(name == 'vorn')-.5)*sm(y, 316, 352); T.append(Teil(name, rumpf(A, y, ab+f), masken, 'stoff', g_rock, 1, kachel=SAMT, zu='saum', ero=.9, borte=borte)); T[-1].tal = (.5-.5*fs)*fm; T.append(Teil(name+'_f', rumpf(A, y, ab+f-1.6), {}, 'futter', g_rock, -1, farbe=(.16, .20, .175), dicht=.12))
    vk = lambda y: winkel(offen(y), y); bahn('vorn', vk, rad([(316, 112), (600, 116)]), lambda u: (lambda g: saum_v(g))(np.degrees(vk(np.full_like(u, 560.))*(1-u)+np.radians(115)*u)), {}, dict(bild=BV, breite=25, kanten=('links', 'unten'), frei=1.2, bis=.60), ab=1.6)
    hk = lambda y: np.pi-winkel(ip(y, [(452, 0), (500, 8), (540, 11.5), (600, 14), (640, 16), (690, 19)]), y); bahn('hinten', rad([(316, 103), (440, 106), (480, 118), (520, 129), (560, 139.5), (600, 149), (640, 158), (690, 170)]), hk, lambda u: 690+0*u, {}, dict(bild=BH, breite=23, kanten=('links',), frei=1.2), ab=.2)
    # Schuppenbahn
    y = np.linspace(318, 570, 130)[:, None]; u = np.linspace(-1, 1, 44); w = np.where(y < 495, offen(y)+5, np.interp(y, [495, 520, 540, 560, 570], [41, 29, 20, 8, 1])); P = W(w*u, ip(y, TV)-1.4-3.*u*u*(w/40)**2, y); T.append(Teil('schuppen', P, dict(f=[(252, 334), (259, 334), (266, 370), (276, 410), (285, 460), (289, 495), (280, 525), (270, 548), (259, 568), (248, 552), (236, 530), (223, 495), (225, 460), (234, 410), (246, 365)]), 'schuppen', lambda P: (lambda q, k_: {'hips': 1-q, 'skirtF': q*(1-k_), 'bahnU': q*k_})(sm(B.pix(P)[2], 322, 360), sm(B.pix(P)[2], 425, 520)), 1, spiegel=False, breit=1.)); T.append(Teil('schuppen_f', P-[.007, 0, 0], {}, 'leder', T[-1].gew, -1, spiegel=False, farbe=(.19, .235, .205), dicht=.2))
    # Bein
    L0 = [(330, 4), (450, 18), (540, 37), (575, 43), (615, 44), (645, 53), (675, 60), (695, 61), (715, 62), (745, 66)]; L1 = [(330, 48), (450, 70), (500, 77), (540, 82), (575, 85), (645, 84), (675, 86), (695, 93), (715, 101), (735, 110), (745, 111)]
    F0 = [(330, -38), (450, -42), (540, -43), (580, -50), (600, -51), (620, -49), (640, -46), (690, -47), (705, -48), (725, -50), (745, -50)]; F1 = [(330, 38), (450, 28), (500, 20), (540, 13), (580, 4), (600, -2), (620, -7), (640, -9), (680, -10), (690, -7), (705, 12), (715, 31), (725, 44), (735, 51), (745, 50)]
    y = np.concatenate([np.linspace(330, 690, 130), np.linspace(692, 745, 60)])[:, None]; a = np.linspace(-np.pi, np.pi, 130)+.6; l0, l1, f0, f1 = (ip(y, q) for q in (L0, L1, F0, F1)); c, s = np.cos(a), np.sin(a); fu = sm(y, 695, 730); e = 2/2.2; X = np.sign(c)*np.abs(c)**e; Yy = np.sign(s)*np.abs(s)**e; fw = (f0+f1)/2+(f1-f0)/2*X; halb = (l1-l0)/2*(1-fu*.30)*(1-fu*.42*np.clip(X, 0, 1)**2); mi = (l0+l1)/2*(1-fu)+fu*(88+.20*fw); P = W(mi+halb*Yy, fw, y)
    T.append(Teil('bein', P, dict(f=[(297, 575), (308, 548), (320, 530), (334, 550), (339, 575), (338, 615), (337, 650), (340, 680), (349, 700), (362, 720), (370, 738), (368, 743), (318, 743), (314, 715), (312, 680), (306, 645), (297, 615)], s=[(612, 530), (622, 512), (655, 520), (678, 560), (682, 600), (678, 650), (680, 740), (581, 741), (583, 730), (610, 712), (640, 690), (641, 640), (628, 590)], b=[(1070, 530), (1082, 515), (1088, 550), (1094, 590), (1090, 640), (1088, 680), (1096, 710), (1110, 735), (1110, 742), (1066, 742), (1064, 700), (1064, 660), (1062, 610)]), 'silber', g_bein, 1, kachel=(246, 400, 268, 460), kbis=.36, beid=True))
    P = np.concatenate([P[-1:]*(1-q)+P[-1:].mean(1, keepdims=True)*q for q in (0, .3, 1)]); T.append(Teil('sohle', P, {}, 'leder', fest('footL'), 1, farbe=(.30, .25, .21), dicht=.2))
    # Arm
    A0 = [(165, 42), (200, 50), (232, 61), (262, 76), (285, 89), (305, 102), (325, 113), (345, 126), (365, 136), (376, 138)]; A1 = [(165, 60), (200, 78), (225, 93), (245, 103), (265, 117), (285, 131), (305, 142), (325, 146.5), (345, 151), (365, 159), (376, 163)]; R1 = [(165, 4), (200, 4), (220, 3), (250, -2), (270, -4), (285, 2), (300, 6), (320, 6), (340, 7), (360, 14), (376, 18)]; R0 = [(165, -34), (200, -42), (220, -42), (250, -39), (270, -36), (285, -32), (300, -30), (320, -27), (340, -20), (360, -12), (376, -11)]
    y = np.linspace(165, 376, 150)[:, None]; a = np.linspace(-np.pi, np.pi, 110)-np.pi/2; l0, l1, f0, f1 = (ip(y, q) for q in (A0, A1, R0, R1)); P = W((l0+l1)/2+(l1-l0)/2*np.sin(a), (f0+f1)/2+(f1-f0)/2*np.cos(a), y-.2*((l1-l0)/2*np.sin(a)))
    mf = [(318, 235), (330, 262), (350, 297), (366, 322), (381, 348), (391, 374), (416, 374), (410, 352), (400, 320), (386, 285), (370, 262), (357, 243)]; T.append(Teil('arm', P, dict(f=mf, s=[(628, 228), (672, 228), (669, 250), (664, 285), (660, 305), (652, 335), (641, 372), (612, 372), (620, 345), (624, 310), (628, 285), (634, 270)], b=[(x+754.5, q) for x, q in mf]), 'arm', g_arm, 1, kachel=(328, 236, 350, 262), beid=True, grenze=lambda la, yy: sm(yy+(la-111)*1.5, 320, 328)))
    P = np.concatenate([P[-1:]*(1-q)+P[-1:].mean(1, keepdims=True)*q+np.array([0, 0, .006*q]) for q in (0, .15, .6, 1)]); T.append(Teil('stulpe', P, {}, 'futter', fest('foreL'), 1, farbe=(.2, .17, .14), dicht=.2))
    # Schultern: drei Lagen
    R = [[(47, 15, 161), (60, 13, 163), (80, 1, 168), (104, -36, 182), (88, -57, 176), (66, -60, 169), (51, -56, 162)], [(50, 19, 186), (64, 16, 190), (86, 2, 195), (110, -36, 210), (94, -59, 203), (72, -62, 195), (54, -58, 188)], [(58, 15, 206), (70, 12, 214), (90, -2, 222), (112, -34, 238), (98, -54, 230), (78, -57, 220), (60, -54, 210)]]
    I = [(46, 11, 158), (47, 4, 148), (48, -6, 141), (49, -20, 138), (49, -34, 139), (48, -45, 145), (49, -52, 158)]; u = np.linspace(0, 1, 100); kn = [0, .16, .34, .5, .66, .84, 1]; vor = Pc(kn, np.array(I, float))(u)
    for k, r in enumerate(R):
        rim = Pc(kn, np.array(r, float))(u); inn = vor.copy(); v = np.linspace(0, 1, 36)[:, None, None]; aus = (inn+rim)/2-np.array([36, -20, 207.]); aus /= np.linalg.norm(aus, axis=-1, keepdims=True); Q = inn*(1-v)+rim*v+aus*(8-1.*k)*np.sin(np.pi*np.clip(v*.92, 0, 1))+aus*1.2*v**6; Q = np.concatenate([Q, Q[-1:]-aus*2.2, Q[-4:-3]-aus*3.2, Q[-12:-11]-aus*3.5]); q = .30+.16*k
        T.append(Teil(f'platte{k}', W(Q[..., 0], Q[..., 1], Q[..., 2]), dict(f=[(301, 141), (318, 146), (340, 158), (358, 180), (365, 209), (367, 238), (345, 224), (325, 212), (313, 200), (306, 180), (301, 160)], s=[(617, 162), (622, 148), (645, 135), (665, 137), (682, 158), (689, 182), (689, 211), (682, 239), (655, 224), (630, 215), (620, 200), (613, 180)], b=[(1060, 139), (1085, 150), (1105, 168), (1113, 182), (1119, 210), (1121, 238), (1100, 224), (1078, 212), (1070, 195), (1064, 170)]), 'silber', (lambda q: lambda P: (lambda s: {'chest': 1-s, 'armL': s})(q*sm(B.pix(P)[0], 44, 78)))(q), 1, zu='rim')); vor = rim-aus*3.0+(inn-rim)*.17
    kopf()
def kopf():
    hx = lambda lat, fwd: 1361+lat*4.08; hy = lambda y: 75+(y-16.5)*4.09; sx = lambda lat, fwd: 1686+(41-fwd)*4.0; pl = lambda t: (lambda y: np.interp(y, [a for a, _ in t], [b for _, b in t])); f_ = lambda q: dict(f=(HB, hx, hy, hp(q))); s_ = lambda q: dict(s=(HB, sx, hy, hp(q)))
    P, lm = gesicht(m, 41, (Y0-68.8)*m, .93, .03); ly = lambda i: Y0-lm[i][2]/m; lx = lambda i: lm[i][1]/m; ey = np.mean([ly(q) for q in (36, 39, 42, 45)]); br = np.mean([ly(19), ly(24)]); mu = np.mean([ly(62), ly(66)]); print('Auge %.1f Braue %.1f Nase %.1f Mund %.1f Kinn %.1f, Augen %.1f %.1f Mund %.1f' % (ey, br, ly(33), mu, ly(8), lx(42), lx(45), lx(54)))
    gy = pl([(ey-30, 170), (ey-8.5, 262), (ey, 290), (ly(33), 353), (mu, 393), (ly(8), 460), (ly(8)+15, 520)]); gx = pl([(-40, 1361-150), (-lx(45), 1361-73), (-lx(42), 1361-27), (0, 1361), (lx(42), 1361+27), (lx(45), 1361+73), (40, 1361+150)])
    fm = hp([(275, 258), (240, 234), (208, 226), (182, 245), (177, 290), (185, 335), (200, 380), (206, 425), (237, 453), (275, 464), (313, 453), (344, 425), (350, 380), (365, 335), (373, 290), (368, 245), (342, 226), (310, 234)]); T.append(Teil('gesicht', P, dict(f=fm, s=fm), 'haut', fest('head'), 1, spiegel=False, schaerfe=3, dicht=3., kopf=dict(f=(HB, lambda lat, fwd: gx(lat), gy, fm), s=(HB, sx, gy, hp([(690, 305), (728, 268), (738, 290), (732, 322), (708, 345), (702, 400), (696, 440), (668, 460), (662, 440), (682, 380)]))), gain=dict(s=.15)))
    # Helm
    a = np.linspace(0, np.pi, 170); g = np.degrees(a); yb = np.interp(g, [0, 10, 17, 25, 40, 52, 62, 69, 71.5, 73, 75, 91, 92.5, 96, 103, 113, 125, 135, 150, 165, 180], [60, 57, 54, 52, 50.5, 51, 54, 60, 72, 103, 105, 92.5, 80, 68, 62, 59, 64, 73, 84, 89, 93]); Wn = [(20.5, .5), (23, 6), (26, 12.5), (30, 19), (36, 24.5), (42, 28.3), (50, 31), (58, 32), (66, 32), (75, 29.5), (85, 28.5), (95, 27), (105, 21)]; Vn = [(20.5, -10), (22, 0), (24, 7), (27, 14), (31, 20), (36, 24.7), (41, 27.7), (46, 29.8), (52, 31.3), (60, 32), (80, 32), (105, 31)]; Hn = [(20.5, -13), (22, -20), (25, -27), (30, -34.5), (36, -41), (43, -46), (50, -48.5), (60, -49.5), (70, -48), (80, -45), (93, -41), (105, -38)]
    v = np.linspace(0, 1, 120)[:, None]**1.6; y = 20.5+(yb-20.5)*v; a = a-math.radians(15)*sm(y, 68, 84)*np.clip((math.radians(93)-a)/math.radians(20), 0, 1); c, s = np.cos(a), np.sin(a); vv, hh, ww = ip(y, Vn), ip(y, Hn), ip(y, Wn); P = W(ww*np.abs(s)**.95, (vv+hh)/2+(vv-hh)/2*np.sign(c)*np.abs(c)**.95, y); n = normal(P); P = np.concatenate([P, P[-1:]-n[-1:]*.004, P[-8:-7]-n[-8:-7]*.006])
    hf = [(275, 105), (320, 115), (360, 145), (393, 190), (404, 240), (396, 300), (390, 395), (353, 438), (356, 400), (366, 345), (385, 295), (380, 240), (350, 217), (310, 226), (275, 254)]; hs = [(630, 250), (650, 200), (700, 135), (760, 108), (810, 100), (870, 112), (925, 150), (955, 200), (963, 260), (955, 320), (942, 362), (900, 325), (880, 268), (820, 285), (797, 320), (792, 398), (700, 446), (710, 345), (742, 310), (750, 265), (722, 225), (680, 216)]
    T.append(Teil('helm', P, dict(f=hf, s=hs, b=[(1009, 22), (1025, 28), (1036, 42), (1040, 60), (1038, 76), (1026, 88), (1009, 99)]), 'silber', fest('head'), 1, dicht=1.9, zu='rim', schaerfe=2, kopf=dict(**f_(hf), **s_(hs))))
    # Kamm
    o = Pc(np.linspace(0, 1, 12), np.array([(599, 57), (600.5, 47), (605.5, 37), (613, 28.5), (622, 22), (632, 18), (643, 16.2), (655, 18), (666, 24), (675, 33.5), (681, 43), (684, 52)], float))(np.linspace(0, 1, 110)); q = np.linspace(0, 1, 110); t = np.gradient(o, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1); h_ = np.interp(q, [0, .15, .35, .55, .75, .9, 1], [1.2, 3, 5, 6, 6, 4, .4]); lat = np.interp(q, [0, .15, .35, .55, .75, .9, 1], [.35, .9, 2.0, 3.3, 3.6, 2.6, .2]); mi = o+n*h_[:, None]/2; al = np.linspace(-np.pi, np.pi, 26); X = mi[:, None]+n[:, None]*(h_/2)[:, None, None]*np.cos(al)[None, :, None]; P = W(lat[:, None]*np.sin(al), 630-X[..., 0], X[..., 1]); T.append(Teil('kamm', P, dict(s=[(1, 1)]*3), 'silber', fest('head'), aussen(P), spiegel=False, dicht=1.9, beid=True, kopf=s_([(632, 238), (648, 190), (690, 133), (750, 92), (810, 74), (865, 80), (920, 105), (950, 150), (967, 205), (945, 180), (903, 118), (860, 95), (800, 91), (740, 105), (690, 144), (648, 205)])))
    # Ohr
    OM = hp([(806, 365), (797, 335), (800, 300), (830, 275), (903, 262), (870, 320), (840, 350)]); u = np.linspace(-1, 1, 26); v = np.linspace(0, 1, 34)[:, None]; mx = 642+22*v; my = 75.5-14*v-2*np.sin(np.pi*v); hb = 11.5*(1-v)**.75*(1-.25*(1-v)**4); lat = 28.5+13*v**1.1-3.2*(1-u*u)*(1-v)**.5+0*u
    for sg, sei in ((0, 1), (-1.6, -1)): T.append(Teil('ohr'+str(sei), W(lat+sg, 630-(mx-.35*hb*u), my+hb*u), dict(s=OM), 'haut', fest('head'), sei, dicht=2.5 if sei > 0 else .8, kopf=dict(s=(HB, sx, hy, OM))))
    # kurzes Haar im Nacken: Schale und Büschel
    HM = hp([(855, 325), (890, 330), (940, 370), (948, 410), (930, 465), (905, 465), (870, 435), (856, 390)]); HK = (659, 82, 671, 104); a = np.linspace(math.radians(104), math.radians(256), 80); v = np.linspace(0, 1, 30)[:, None]; y = 66+34*v; P = W((26.5+1*np.sin(np.pi*v))*(1-.15*v**1.6)*np.sin(a), -9+(31+1.5*v*(1-v)*4*.5)*(1-.15*v**1.6)*np.cos(a), y); T.append(Teil('haar', P, dict(s=HM), 'haar', fest('head'), 1 if (normal(P)*(P-W(0, -9, y+0*a))).sum() > 0 else -1, spiegel=False, kachel=HK, dicht=1.3, beid=True, kopf=dict(s=(HB, sx, hy, HM)))); rng = np.random.default_rng(3)
    for j, w in enumerate(np.concatenate([np.linspace(103, 257, 26), np.linspace(106, 254, 21)])):
        w = math.radians(w+rng.uniform(-2, 2)); t = np.linspace(0, 1, 26); r0 = 1+.05*rng.uniform(-1, 1); l = rng.uniform(25, 35)*(1 if abs(w-np.pi) < 1.1 else .85); aus = rng.uniform(-1., 1.2) if j < 26 else rng.uniform(.8, 2.6); dr = rng.uniform(-.16, .16); R_ = r0+(aus*np.sin(t*1.9)+1.2)/32; eng = 1-.17*t**1.6; P = rohr(W(27*R_*eng*np.sin(w+dr*t), -9+33*R_*eng*np.cos(w+dr*t), 70+l*t), np.interp(t, [0, .3, .75, 1], [2.2, 3.4, 2.5, .25])*m, 11, .42); T.append(Teil(f'straehne{j}', P, {}, 'haar', fest('head'), aussen(P), spiegel=False, kachel=HK, dicht=1.1))
    K.mulden(W(0, -9, 75), .8)
# ---- Schwerter, Hände, Knochen
NEIG, SCHAFT, KIPP = 34, .0118, 150; HAND = W(150, 3, 377); B0 = rot_ = hof.pitch(KIPP); G5 = -hand.griff(NEIG, SCHAFT, 0)[5]; GRIFF = HAND+B0@G5; K.HAND, K.GRIFF = HAND, GRIFF; SK = .00112
def rig():
    r = hof.rig(); H = {b: (r.parent[b], r.head[b]) for b in r.names}; S = lambda b, p: H.__setitem__(b, (H[b][0], V(*p)))
    S('hips', W(0, -4, 340)); S('spine', W(0, -4, 292)); S('chest', W(0, -4, 240)); S('neck', W(0, -12, 150)); S('head', W(0, -10, 116)); S('jaw', W(0, 8, 98)); S('capeA', W(0, -42, 110)); S('capeB', W(0, -50, 160)); S('skirtF', W(0, 47, 322)); S('skirtB', W(0, -48, 322))
    for n, y in (('L', 1), ('R', -1)):
        for b, q in (('arm', W(62, -18, 178)), ('fore', W(110, -17, 280)), ('thigh', W(30, -3, 355)), ('shin', W(63, -17, 545)), ('foot', W(77, -30, 690))): S(b+n, q*[1, y, 1])
        S('hand'+n, HAND*[1, y, 1]); S('item'+n, GRIFF*[1, y, 1])
        H['bahnU'] = ('skirtF', W(0, 48, 465))
        for k in 'FSB':      # Mantelknochen sitzen tiefer als beim Hallenkörper
            for b in 'ru': p = H[b+k+n]; H[b+k+n] = (p[0], p[1]-V(0, 0, .14))
    return Rig(H)
def waffen():
    xs = np.arange(398, 1274); Mk = ~B.leer[776:838, 398:1274]; yy = np.arange(776, 838); ob = np.array([yy[Mk[:, i]].min() if Mk[:, i].any() else np.nan for i in range(len(xs))]); un = np.array([yy[Mk[:, i]].max() if Mk[:, i].any() else np.nan for i in range(len(xs))]); ok = np.isfinite(ob); ob, un = (np.where(xs < 625, g1(q, 1.5), g1(q, 16)) for q in (np.interp(xs, xs[ok], ob[ok]), np.interp(xs, xs[ok], un[ok]))); x = np.concatenate([np.linspace(398.5, 620, 190), np.linspace(622, 1273, 190)]); c = np.interp(x, xs, (ob+un)/2); h = np.interp(x, xs, (un-ob+1)/2)*np.interp(x, [600, 700, 1230, 1273], [1, 1.22, 1.22, .7])*np.interp(x, [440, 560, 600], [1, 1, 1.5 if GR else 1])
    di = np.interp(x, [398, 436, 440, 562, 575, 592, 604, 640, 1200, 1273], [.85, .85, 1, 1, .7, .55, .40, .26, .20, .15]); a = np.linspace(-np.pi, np.pi, 28); co, si = np.cos(a), np.sin(a); kl = sm(x, 596, 625)[:, None]; pr = np.sign(si)*((1-kl)*np.abs(si)+kl*np.clip(1-np.abs(co), 0, 1)**.8); bo = 74*np.clip((x-600)/673, 0, 1)**2; L = np.stack([(c-806-bo)[:, None]*SK*-1+h[:, None]*co*SK, h[:, None]*di[:, None]*pr*SK, (x[:, None]-502)*SK+0*a], -1); P = L@B0.T+GRIFF
    t = Teil('schwert', P, {}, 'silber', None, aussen(P), dicht=1.5); py = c[:, None]-np.interp(x, xs, (un-ob+1)/2)[:, None]*co*.90; t.eigen = ([(394, 772), (1278, 772), (1278, 840), (394, 840)], lambda P: (np.broadcast_to(x[:, None], py.shape), py)); t.bone = 'itemL'; T.append(t)
def haende(dazu, xy, C, O, N):
    K.hautfeld(C, O, xy[0], xy[1]); g = list(hand.griff(NEIG, SCHAFT, 0 if GR else 2)); g[0] = g[0]@B0.T; g[4] = g[4]@B0.T; K.hand_dazu(dazu, xy, N, g, GRIFF)
K.bau, K.waffen, K.rig, K.haende = bau, waffen, rig, haende
from hof import E, pitch, yaw, roll, rot, ease, keys, nrm, _teil
def zwischen(A, B_, k): return A@_teil(A.T@B_, k)
def rahmen(d, e): d = nrm(d); e = np.asarray(e, float); e = nrm(e-d*(e@d)); return np.stack([e, np.cross(d, e), d], 1)      # d = Klinge, e = Knöchel voran
class Klinge(hof.Hof):
    stride = .30; width = -.05
    def halt(s, p, n, G, R, bend=None):      # Schwerthand: Griffmitte G, Lage R
        y = 1 if n == 'L' else -1; o = B0@G5*[1, y, 1]; Q = R@B0.T; p.reach('arm'+n, 'fore'+n, 'hand'+n, V(*G)-Q@o, V(*(bend if bend is not None else (-.7, y*.8, -.5))), Q)
    def rock(s, p, *a, **k):      # Schuppenbahn knickt über dem Knie ab, statt steif vorzustehen
        hof.Hof.rock(s, p, *a, **k); _hg = _teil(p.world('hips')[0].T, .75); p.R['skirtF'] = _hg@_teil(_hg.T@p.R['skirtF'], .55); X = (p.world('hips')[0].T@p.world('skirtF')[0])@V(0, 0, -1.); p.R['bahnU'] = pitch(.3*max(0., math.degrees(math.atan2(X[0], max(-X[2], .02)))))
    def lage(s, p, n, q, rel=True):      # q = (Ort, Klinge, Knöchel); links angegeben, rechts gespiegelt
        y = V(1, 1 if n == 'L' else -1, 1); _, C = p.world('chest'); G = V(*q[0])*y+(V(C[0], 0, C[2]) if rel else 0); return G, rahmen(V(*q[1])*y, V(*q[2])*y)
    def folge(s, p, n, t, *k):      # k = (Zeit, Ort, Klinge, Knöchel)
        ts = [q[0] for q in k]; L = [s.lage(p, n, q[1:]) for q in k]; i = min(max(int(np.searchsorted(ts, t, 'right'))-1, 0), len(k)-2); u = np.clip((t-ts[i])/(ts[i+1]-ts[i]), 0, 1); G = Pc(ts, np.stack([g for g, _ in L]))(np.clip(t, ts[0], ts[-1])); s.halt(p, n, G, zwischen(L[i][1], L[i+1][1], u*u*(3-2*u)*.6+.4*u))
    def sohlen(s, p, k=0.):      # kein Fuß unter dem Boden; k = 1 liegend
        for n, y in (('L', 1), ('R', -1)):
            R, A = p.world('foot'+n); t = min(p.point('foot'+n, W(88+.2*f, f, 745)*[1, y, 1])[2] for f in (-50, 0, 50))
            if t < 0: p.reach('thigh'+n, 'shin'+n, 'foot'+n, A+V(0, 0, -t), V(1-.9*k, y*(.25+.5*k), -.25-.6*k), R)
    def ruhe(s, p, w=0., bob=0.):
        for n in 'LR': s.halt(p, n, *s.lage(p, n, ((.17, .385, .915+bob+.004*w), (.72, .30, -.62), (.45, .05, -.9)), False))
    def walk(s, p, t):
        hof.Hof.walk(s, p, t); a = 2*math.pi*t; c = math.cos(a)
        for n, k in (('L', -c), ('R', c)): s.halt(p, n, *s.lage(p, n, ((.16+.13*k, .375, .925+.012*k), (.74+.04*k, .30, -.60+.22*k), (.45+.35*k, .05, -.9)), False))
        s.rock(p, 9+2*math.sin(2*a), t*2)
    def lauf(s, p, t, S=.60, D=.36, hub=.22):
        hof.Hof.lauf(s, p, t, S, D, hub); a = 2*math.pi*t; c = math.cos(a)
        for n, k in (('L', -c), ('R', c)): s.halt(p, n, *s.lage(p, n, ((.10+.22*k, .35, -.33+.09*k), (.62, .62, -.30+.35*k), (.60+.3*k, -.10, -.75))), (-1, .5 if n == 'L' else -.5, -.3))
        s.rock(p, 24+5*math.sin(2*a), t*2)
    LB, RB = ((.37, .10, -.20), (.70, -.42, .60), (.70, -.1, -.6)), ((.02, .34, .02), (.42, -.22, .88), (.80, -.2, -.35))      # Kampfhaltung: links vorn als Deckung, rechts zurückgezogen
    def ready(s, p, t):
        hof.Hof.ready(s, p, t); w = math.sin(4*math.pi*t); a, b = s.LB, s.RB; s.halt(p, 'L', *s.lage(p, 'L', ((a[0][0], a[0][1], a[0][2]+.010*w), a[1], a[2]))); s.halt(p, 'R', *s.lage(p, 'R', ((b[0][0], b[0][1], b[0][2]+.012*w), b[1], b[2])))
    def attack(s, p, t, second=False):
        E.Eule.attack(s, p, t, False); p.move['itemR'] = V(0, 0, 0); k = lambda *q: float(keys(t, *q)); L, R = s.LB, s.RB
        if not second:      # rechts von oben schräg herab, gleich darauf links quer
            p.turn('chest', yaw(k((0, 0), (.28, -8), (.42, 10), (.60, -14), (.80, -4), (1, 0))))
            s.folge(p, 'R', t, (0, *R), (.26, (-.12, .34, .22), (-.45, .10, .9), (.75, -.1, .35)), (.40, (.50, .08, .02), (.93, -.10, .22), (.35, -.2, -.9)), (.50, (.36, -.16, -.26), (.55, -.70, -.45), (.60, -.35, -.65)), (.68, (.16, .20, -.30), (.75, -.15, -.30), (.5, -.1, -.85)), (1, *R))
            s.folge(p, 'L', t, (0, *L), (.26, (.34, .12, -.14), (.60, -.55, .60), (.7, -.1, -.6)), (.42, (.10, .38, -.02), (.10, .55, .82), (.85, .1, -.3)), (.58, (.50, .12, -.04), (.95, -.05, .10), (.35, -.55, -.75)), (.70, (.36, -.12, -.16), (.62, -.76, -.05), (.65, -.45, -.6)), (1, *L))
        else:      # beide Klingen über Kreuz
            p.turn('chest', yaw(k((0, 0), (.28, 14), (.45, -8), (.70, -4), (1, 0))), pitch(k((0, 0), (.28, -8), (.45, 8), (.7, 4), (1, 0)))); hoch = ((-.06, .30, .30), (-.50, .30, .82), (.80, -.1, .30)); vorn = ((.50, .12, .02), (.90, -.22, .28), (.35, -.2, -.9))
            s.folge(p, 'R', t, (0, *R), (.27, *hoch), (.40, *vorn), (.52, (.36, -.10, -.32), (.50, -.72, -.48), (.6, -.3, -.7)), (.72, (.18, .26, -.26), (.70, .10, -.2), (.5, -.1, -.85)), (1, *R)); s.folge(p, 'L', t, (0, *L), (.27, *hoch), (.40, (.47, .12, -.05), (.92, -.20, .18), (.35, -.2, -.9)), (.52, (.31, -.08, -.38), (.45, -.75, -.48), (.6, -.3, -.7)), (.72, (.26, .24, -.28), (.72, .05, -.1), (.5, -.1, -.85)), (1, *L))
        s.sohlen(p); s.rock(p, 10*k((0, 0), (.3, -.3), (.5, 1), (1, 0)), t)
    def cast(s, p, t):
        hof.Hof.cast(s, p, t); u = float(keys(t, (0, 0), (.42, 1), (.70, 1), (1, 0)))
        for n in 'LR': a, A = s.lage(p, n, ((.17, .385, .915), (.72, .30, -.62), (.45, .05, -.9)), False); b, B_ = s.lage(p, n, ((.26, .16, .30), (.10, -.42, .90), (.90, -.1, .1))); s.halt(p, n, a*(1-u)+b*u+V(.12, 0, 0)*math.sin(math.pi*u), zwischen(A, B_, u))
    def death(s, p, t):
        hof.Hof.death(s, p, t); k1 = ease(t/.40); k2 = ease((t-.30)/.45)
        for n, y in (('L', 1), ('R', -1)):
            G0, R0 = s.lage(p, n, ((.17, .385, .915), (.72, .30, -.62), (.45, .05, -.9)), False); A = p.world('arm'+n)[1]; G1 = V(A[0]+.18+(.10 if y > 0 else 0), A[1]+y*.34, A[2]-.42); G1[2] = max(G1[2], .30); R1 = rahmen(V(.75, y*.45, -.18), V(.55, y*.2, -.8)); G2 = V(A[0]+(.36 if y > 0 else .16), A[1]+y*.38, .055); R2 = rahmen(V(.55 if y > 0 else .15, y*.8, .0), V(.6, y*.15, -.55)); G = (G0*(1-k1)+G1*k1)*(1-k2)+G2*k2; R = zwischen(zwischen(R0, R1, k1), R2, k2); tief = min((G+R@V(h, 0, z))[2] for z in (-.11, .86) for h in (-.015, .015)); G[2] += max(0, .03-tief); s.halt(p, n, G, R, (-.6, y, .3+.6*k2))
        s.sohlen(p, k2)
        S0 = p.R['skirtF'].copy()
        for w in sorted(range(-175, 176, 5), key=abs):      # kleinste Drehung, bei der die vordere Bahn frei liegt
            p.R['skirtF'] = S0@pitch(w)
            if min(p.point('skirtF', W(0, 50, q))[2] for q in (360, 450, 520, 568)) > min(.02, p.world('skirtF')[1][2]-.02): break
        else: p.R['skirtF'] = S0
        for n, y in (('L', 1), ('R', -1)):      # Mantel bleibt über dem Boden
            for k, ws, ys in (('F', (.45, .8, 1.2), (440, 500, 590)), ('S', (1.2, 1.6, 2.0), (440, 500)), ('B', (2.5, 2.75, 2.95), (500, 600, 688))):
                for b in 'ru':
                    b += k+n; pts = [rumpf(np.array(w), np.array(float(q)), 1.)*[1, y, 1] for w in ws for q in (ys if b[0] == 'u' else ys[:1])]
                    for _ in range(50):
                        if min(p.point(b, x)[2] for x in pts) > .025: break
                        T = p.world(b)[1]; e = p.point(b, pts[-1])-T; h = V(e[0], e[1], 0); h = h if np.linalg.norm(h) > .05 else V(-1, 0, 0); Wp = p.world(s.rig.parent[b])[0]; p.R[b] = Wp.T@rot(np.cross(V(0, 0, -1), nrm(h)), 3)@Wp@p.R[b]
if GR: K.SILBER = .14
if __name__ == '__main__': K.fertig('BladeRunner' if GR else 'Klinge', H+('/BladeRunner' if GR else '/aus_kl'), Klinge, 1.80)
