"""Silentwing-Hirschreiter (EL_StagRider) nach 6-hirschreiter-b.png: Hirsch, Reiter und Zeug als Gitter nach den Umrissen des Blatts"""
import krieger; from krieger import *; import krieger as K, blatt; from gesicht import gesicht; from scipy.interpolate import PchipInterpolator as Pc
GR = 'grob' in ARG; SH = '/tmp/ab/bl/6-sauber.png'
def saeubern():      # gemalte Zügel auf dem Hals entfernen, sie werden eigene Teile
    g = cv2.imread('/tmp/ab/bl/6-hirschreiter-b.png')[..., :3]; M_ = np.zeros(g.shape[:2], 'u1')
    for l in ([(98, 393), (112, 405), (128, 414), (145, 420), (165, 422), (188, 418), (210, 409), (232, 392), (244, 380)], [(714, 420), (703, 440), (697, 452), (690, 448)], [(764, 420), (775, 440), (781, 452), (788, 440), (787, 400)]): cv2.polylines(M_, [np.array(l)], False, 255, 10)
    cv2.imwrite(SH, cv2.inpaint(g, M_, 4, cv2.INPAINT_TELEA))
saeubern(); Y0 = 848; X0 = 320; B = K.B = Blatt(SH, 739, X0, 1078, Y0, .0038); m = K.m = B.m; T = K.T; T.clear()
W = lambda lat, fwd, y: B.welt(lat, fwd, y); S = lambda x, lat, y: B.welt(lat, X0-np.asarray(x, float), y)      # Bildpunkt der Seitenansicht + seitlicher Abstand
K.HAUT = (258, 357, 266, 364); K.HAARTON = (.57, .55, .525) if GR else (.84, .81, .77); K.SCHALE = .66 if GR else .92; K.HAARREL = .7; K.TUCH = (.85, .92, .88) if GR else (.80, .90, .85); K.STREIF = True; K.GLATT = .5; K.TAL = .5; K.HANDF = np.array([.9, .92, .9]); K.FEIN = .025 if GR else .0085; HB = Blatt('/tmp/ab/bl/silentwing-a-koepfe-4.png', 0, 0, 0, 0, 1.)
aussen = lambda P: 1 if (normal(P)*(P-P.mean(1, keepdims=True))).sum() > 0 else -1
def rohr(pfad, r, n=14, flach=1.):
    p = np.asarray(pfad, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t, [0.02, .03, 1.]) if abs(t[:, 2]).mean() < .8 else np.cross(t, [1., .02, .03]); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(t, u); a = np.linspace(-np.pi, np.pi, n); r = np.broadcast_to(np.asarray(r, float), len(p)); return p[:, None]+(u[:, None]*np.cos(a)[None, :, None]+v[:, None]*np.sin(a)[None, :, None]*flach)*r[:, None, None]
def kurve(p, n): p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)+1e-6)]; return Pc(s/s[-1], p)(np.linspace(0, 1, n))
class Schlauch:
    """Querschnitte: Oberkante und Unterkante in der Seitenansicht, halbe Breite, Mitte seitlich. u = Nummer des Querschnitts, th = Winkel (0 oben/vorn, 90 Grad außen, 180 unten)"""
    def __init__(s, q, n=2.2): s.q = np.array([(*a, 0)[:6] for a in q], float); s.f = Pc(np.arange(len(q)), s.q); s.n = n; s.k = len(q)-1
    def __call__(s, u, th, ab=0.):
        u, th = np.broadcast_arrays(np.asarray(u, float), np.asarray(th, float)); q = s.f(np.clip(u, 0, s.k)); e = 2/s.n; c, i = np.cos(th), np.sin(th); c = np.sign(c)*np.abs(c)**e; i = np.sign(i)*np.abs(i)**e; mx, my = (q[..., 0]+q[..., 2])/2, (q[..., 1]+q[..., 3])/2; dx, dy = (q[..., 0]-q[..., 2])/2, (q[..., 1]-q[..., 3])/2; l = np.maximum(np.hypot(dx, dy), 1e-6); f = 1+ab/l; return S(mx+dx*f*c, q[..., 5]+(q[..., 4]+ab)*i, my+dy*f*c)
    def netz(s, nu, na, halb=False, u0=0, u1=None, kappe=(True, True)):
        u = np.linspace(u0, s.k if u1 is None else u1, nu)[:, None]; th = np.linspace(0, np.pi, na) if halb else np.linspace(-np.pi, np.pi, na); return s(u, th)
def zeilen(namen, knoten):      # Gewichte nach Gitterzeile: Knochen an Zeilenanteilen, dazwischen weich
    kn = np.array(knoten, float)
    def g(P):
        v = np.linspace(0, 1, P.shape[0])[:, None]*np.ones(P.shape[1]); W_ = {}
        for i, b in enumerate(namen):
            w = np.ones_like(v)
            if i > 0: w = w*sm(v, kn[i-1], kn[i])
            if i < len(namen)-1: w = w*(1-sm(v, kn[i], kn[i+1]))
            W_[b] = W_.get(b, 0)+w
        return W_
    return g
# ================================================================ Hirsch
RQ = [(534, 480, 534, 492, 6), (531, 460, 529, 535, 34), (521, 446, 512, 572, 62), (495, 430, 480, 594, 77), (460, 414, 442, 594, 80), (420, 408, 408, 600, 78), (370, 406, 366, 608, 78), (320, 407, 320, 614, 79), (275, 406, 272, 616, 77), (248, 401, 228, 616, 73), (228, 392, 188, 604, 68), (210, 379, 156, 574, 61), (192, 362, 135, 527, 53), (176, 333, 115, 485, 45), (162, 314, 103, 445, 39), (148, 298, 100, 412, 34), (137, 288, 101, 386, 30), (126, 283, 106, 372, 27)]
RUMPF = Schlauch(RQ, 2.25)
g_rumpf_ = zeilen(['hips', 'spine', 'chest', 'chest', 'neck1', 'neck2', 'head'], np.array([3, 6, 9, 10.6, 12.6, 14.8, 17])/17)
KQ = [(128, 285, 112, 372, 24), (118, 285, 104, 380, 28), (100, 290, 96, 384, 31), (88, 293, 84, 383, 32.5), (74, 302, 72, 382, 30), (58, 324, 58, 384, 24.5), (43, 344, 47, 388, 19.5), (32, 357, 38, 388, 17), (26, 365, 32, 384, 14.5), (24, 371, 27, 378, 9)]
KOPF = Schlauch(KQ, 2.3)
VK = 43      # die Vorderansicht zeigt den Kopf um so viel tiefer als die Seitenansicht
fx = lambda lat, fwd: 739+lat; fy = lambda y: np.asarray(y)+VK
VQ = [(188, 548, 262, 556, 27, 46), (194, 578, 256, 588, 27, 43), (201, 606, 250, 616, 24, 38), (207, 636, 245, 648, 19.5, 33.5), (210, 680, 240, 684, 15, 31), (210, 706, 239, 710, 15.5, 30.5), (215, 728, 237, 734, 13.5, 30.5), (217, 756, 236, 758, 11, 30.5), (217, 784, 236, 786, 11, 30.5), (213, 804, 238, 808, 13, 30.5), (207, 820, 233, 824, 12.5, 30.5), (202, 830, 231, 832, 13, 30.5)]
HQ = [(440, 480, 508, 484, 20, 40), (430, 532, 516, 538, 26, 44), (432, 585, 520, 588, 30, 46), (450, 619, 524, 622, 27, 44), (480, 646, 533, 640, 21, 41), (506, 672, 546, 662, 17, 40), (519, 701, 546, 694, 15.5, 40), (525, 724, 545, 722, 13, 40), (527, 756, 546, 756, 11, 40), (528, 784, 548, 784, 11, 40), (523, 808, 551, 811, 13, 40), (516, 824, 543, 826, 12.5, 40), (512, 832, 542, 834, 13, 40)]
VBEIN, HBEIN = Schlauch(VQ, 2.1), Schlauch(HQ, 2.1)
FELLK = (122, 436, 160, 486)
def hirsch():
    mh = [(146, 300), (160, 314), (175, 334), (190, 362), (207, 379), (230, 396), (236, 420), (212, 440), (180, 458), (152, 488), (138, 518), (124, 494), (109, 467), (102, 437), (101, 412), (106, 385), (118, 362), (124, 330)]
    P = RUMPF.netz(150, 90, True); T.append(Teil('rumpf', P, dict(s=mh, f=[(739, 440), (700, 440), (690, 470), (700, 500), (739, 528), (775, 500), (790, 470), (780, 440)]), 'fell', g_rumpf_, aussen(P), kachel=FELLK, dicht=.62, schaerfe=3, beid=True))
    # Kopf: Seite aus der Seitenansicht, Stirn und Nase von vorn (dort hängt der Kopf tiefer)
    ks = [(112, 300), (120, 330), (112, 362), (100, 380), (84, 379), (62, 382), (44, 388), (30, 384), (24, 372), (30, 360), (44, 345), (60, 325), (80, 316), (95, 314), (104, 305)]; kf = [(712, 345), (705, 366), (707, 390), (716, 410), (721, 428), (730, 437), (748, 437), (757, 428), (762, 410), (771, 390), (773, 366), (766, 345), (739, 340)]
    P = KOPF.netz(110, 90, True); P = np.concatenate([P, P[-1:]*.1+P[-1:].mean(1, keepdims=True)*[.9, 0, .9]]); T.append(Teil('hkopf', P, dict(s=ks, f=kf), 'fell', fest('head'), aussen(P), kachel=(100, 340, 108, 372), dicht=2.0, schaerfe=2.5, beid=True, kopf=dict(f=(B, fx, fy, kf))))
    # Augen
    th = np.linspace(.02, np.pi-.02, 18)[:, None]; ph = np.linspace(-np.pi, np.pi, 26); r = 5.0; P = S(88+r*1.25*np.sin(th)*np.cos(ph), 28.4+r*np.cos(th)*.9, 327+r*.82*np.sin(th)*np.sin(ph)); t = Teil('auge', P, dict(s=[(82, 322), (94, 322), (95, 331), (83, 332)]), 'auge', fest('head'), aussen(P), dicht=1.8, beid=True); T.append(t)
    P = rohr(S(88+7.0*np.cos(ph), 30.2-1.4*np.abs(np.cos(ph))**2, 327+4.9*np.sin(ph)), 1.5*m, 10); T.append(Teil('lid', P, {}, 'leder', fest('head'), aussen(P), farbe=(.20, .165, .145), dicht=1.2))
    # Ohren: Blatt mit Höhlung
    v = np.linspace(0, 1, 44)[:, None]; u = np.linspace(-1, 1, 30); b = 16*np.sin(np.pi*np.clip(v*.86+.14, 0, 1))**.75*(1-.25*v); O_ = lambda ab: S(121+16*v+(-3+9*u)*.0+b*u*.45, 24+40*v**.95+ab+5.5*(1-u*u)*np.sin(np.pi*v)**.6*-1, 308-38*v+b*u*.80)
    for i, (ab, sg) in enumerate(((0, 1), (-1.6, -1))):
        P = O_(ab); n = normal(P); s_ = 1 if (n[..., 0].mean() > 0) == (i == 0) else -1; T.append(Teil('hohr'+str(i), P, dict(f=[(777, 345), (793, 325), (804, 317), (802, 332), (793, 347), (778, 356)]), 'fell', fest('ear'+'L'), s_, dicht=1.3, beid=True, kachel=(150, 315, 162, 330) if i else None))
        if i == 0: pr = np.sin(np.pi*np.clip(v*.86+.14, 0, 1))**.75*(1-.25*v)*9.5; ox, oy = 775+30*v+pr*u*.72, 346-32*v+pr*u*.68; T[-1].eigen = ([(772, 342), (782, 328), (797, 316), (806, 312), (805, 325), (797, 340), (784, 351), (774, 354)], lambda P, ox=ox, oy=oy: (ox, oy))
    # Beine und Hufe
    P = VBEIN.netz(150, 56); T.append(Teil('vbein', P, dict(s=[(200, 575), (250, 552), (249, 612), (243, 650), (238, 690), (237, 735), (235, 782), (238, 811), (229, 828), (206, 827), (214, 805), (218, 782), (217, 729), (212, 708), (211, 688), (208, 635), (202, 605)], f=[(755, 640), (785, 640), (782, 690), (783, 730), (779, 770), (781, 805), (783, 828), (759, 828), (759, 800), (760, 760), (756, 720), (757, 690)]), 'fell', zeilen(['chest', 'blade'+'L', 'armL', 'armL', 'foreL', 'foreL', 'pawL', 'toesFL'], np.array([0, .8, 3.0, 4.0, 6.0, 8.2, 9.6, 11])/11), aussen(P), kachel=(214, 640, 236, 676), dicht=1.15, beid=True, schaerfe=3))
    P = HBEIN.netz(160, 60); T.append(Teil('hbein', P, dict(s=[(428, 592), (460, 566), (508, 604), (520, 622), (530, 645), (543, 666), (543, 694), (543, 723), (546, 782), (549, 811), (540, 829), (514, 829), (524, 805), (529, 782), (527, 723), (520, 702), (508, 673), (482, 646), (452, 620)], b=[(1104, 600), (1136, 620), (1131, 660), (1128, 690), (1130, 740), (1132, 800), (1133, 828), (1110, 828), (1110, 800), (1111, 740), (1106, 690), (1100, 650)]), 'fell', zeilen(['hips', 'thighL', 'thighL', 'shinL', 'shinL', 'hockL', 'hockL', 'toesHL'], np.array([0, 1.2, 2.2, 3.4, 4.6, 5.9, 10.6, 12])/12), aussen(P), kachel=(470, 600, 500, 640), dicht=1.1, beid=True, schaerfe=3))
    for nm, (x0, x1, l, yk), kn in (('huf_v', (201, 231, 30.5, 827), 'toesFL'), ('huf_h', (511, 542, 40, 828), 'toesHL')):
        for sd in (1, -1):      # zwei Klauen
            v = np.array([0, .12, .5, .85, .97, 1, 1])[:, None]; a = np.linspace(-np.pi, np.pi, 40); c, s = np.cos(a), np.sin(a); y = yk+(848-yk)*v; xv, xh = x0+1.5-6.5*v, x1-1-1.5*v; br = np.array([5.6, 6.4, 7.0, 7.3, 7.0, 6.2, .3])[:, None]; sp = np.sign(c)*np.abs(c)**.8; lat = l+sd*6.4+br*np.sign(s)*np.abs(s)**.8*(1-.35*np.clip(-c, 0, 1)**2*0-.45*np.clip(-sp, 0, 1)**3); k = np.array([1, 1, 1, 1, .97, .9, .05])[:, None]; P = S((xv+xh)/2+(xh-xv)/2*sp*k, lat, y); P = gross(P, 40, 40).astype(float); T.append(Teil(f'{nm}{sd}', P, dict(s=[(202, 832), (228, 832), (227, 844), (197, 844)] if nm == 'huf_v' else [(513, 833), (540, 834), (539, 844), (508, 844)]), 'leder', fest(kn), aussen(P), dicht=.9, beid=True))
        for sd in (1, -1): p = kurve(S(np.array([x1+3, x1+8, x1+8.5]), l+sd*6, np.array([yk-24, yk-17, yk-9])), 12); P = rohr(p, np.interp(np.linspace(0, 1, 12), [0, .4, .85, 1], [2.0, 3.0, 2.4, .3])*m, 10); T.append(Teil(f'{nm}a{sd}', P, {}, 'leder', fest('pawL' if 'v' in nm[-1] else 'hockL'), aussen(P), farbe=(.24, .22, .21), dicht=.6))
    SQ = [(520, 446, 524, 486, 15), (538, 460, 530, 498, 18), (551, 484, 532, 520, 18), (560, 526, 531, 560, 18), (564, 568, 536, 590, 15), (563, 602, 546, 612, 9), (560, 628, 557, 630, 1.2)]; P = Schlauch(SQ, 2).netz(80, 40); T.append(Teil('schweif', P, dict(s=[(532, 468), (545, 470), (556, 500), (562, 540), (563, 580), (558, 610), (546, 585), (536, 555), (532, 510)]), 'fell', zeilen(['hips', 'tail1', 'tail2', 'tail2'], [0, .2, .65, 1]), aussen(P), spiegel=False, dicht=.9, beid=True, kachel=(542, 490, 558, 560)))
GEWEIH = dict(st=([(17, 107, 288), (20, 109, 272), (30, 118, 257), (46, 133, 249), (66, 152, 242), (96, 180, 234), (113, 202, 219), (123, 215, 194), (127, 225, 166), (124, 222, 143), (114, 215, 130), (96, 203, 121)], [9, 8.2, 7.6, 7.2, 6.8, 6.6, 6.6, 6.4, 5.2, 3.9, 2.6, .3]),
    brow=([(20, 108, 274), (25, 90, 274), (32, 67, 271), (40, 47, 263), (45, 39, 250), (47, 40, 238)], [6.6, 5.0, 4.4, 3.8, 2.7, .3]), bez=([(26, 114, 264), (38, 96, 260), (52, 72, 243), (62, 60, 228), (67, 57, 212)], [6.6, 5.2, 4.4, 3.0, .3]), trez=([(38, 126, 253), (50, 111, 243), (64, 95, 224), (74, 88, 204)], [6.2, 4.6, 3.4, .3]),
    kr=([(68, 153, 242), (80, 152, 229), (90, 150, 214), (96, 145, 200), (99, 140, 185)], [6.6, 5.6, 5.0, 3.0, .3]), kr2=([(89, 150, 216), (88, 138, 207), (88, 122, 195), (90, 107, 181)], [4.8, 4.0, 3.0, .3]), top=([(123, 216, 191), (116, 207, 171), (100, 192, 153), (80, 176, 144)], [6.2, 4.8, 3.4, .3]), hin=([(121, 212, 202), (131, 226, 201), (138, 233, 194), (143, 236, 185)], [5.0, 3.8, 2.6, .3]), sp=([(98, 182, 234), (110, 196, 232), (120, 207, 228)], [4.8, 2.8, .3]))
def geweih():
    for n, (p, r) in GEWEIH.items():
        p = np.array(p, float); k = 110 if n == 'st' else 44; t_ = np.linspace(0, 1, k); q3 = kurve(p, k); q = S(q3[:, 1], q3[:, 0], q3[:, 2]); r_ = Pc(np.linspace(0, 1, len(r)), r)(t_)*(1.14 if GR else 1.04)
        if n == 'st': r_ = r_*(1+.26*np.exp(-((t_-.03)/.016)**2))
        a = np.linspace(-np.pi, np.pi, 26); P = rohr(q, r_*m, 26); C_ = P.mean(1, keepdims=True); st_ = t_[:, None]*len(p); ri = 1+(.045*np.sin(a*5+st_*.9)+.03*np.sin(a*9-st_*1.3))*np.clip(r_/6, 0, 1)[:, None]; P = C_+(P-C_)*ri[..., None]; tt = Teil('geweih_'+n, P, {}, 'horn', fest('head'), aussen(P), dicht=1.3)
        g2 = np.gradient(q3[:, 1:], axis=0); g2 /= np.linalg.norm(g2, axis=1, keepdims=True); no = np.stack([-g2[:, 1], g2[:, 0]], 1); px_ = q3[:, 1:2]+no[:, :1]*r_[:, None]*.62*np.sin(a); py_ = q3[:, 2:3]+no[:, 1:]*r_[:, None]*.62*np.sin(a); rnd = np.r_[q3[:, 1:]+no*(r_*.8+.6)[:, None], (q3[:, 1:]-no*(r_*.8+.6)[:, None])[::-1]]; 
        if n != 'st': tt.quelle = 1
        tt.eigen = ([tuple(z) for z in rnd], lambda P, px_=px_, py_=py_: (px_, py_)); T.append(tt)
    st, tp = [t for t in T if t.name == 'geweih_st'][0], [t for t in T if t.name == 'geweih_top'][0]
    for t, v in ((st, .40+.60*np.linspace(0, 1, 110)), *((t, np.linspace(.42, 1, 44)) for t in T if t.name.startswith('geweih_') and t.name != 'geweih_st')):      # nur unverdeckte Stellen des Gemäldes
        q = st if t is st else tp; pol, fn = q.eigen0 if hasattr(q, 'eigen0') else q.eigen; X_, Y_ = fn(None); q.eigen0 = (pol, fn); k = v*(len(X_)-1); i0 = np.clip(k.astype(int), 0, len(X_)-2); f_ = (k-i0)[:, None]; Xn, Yn = X_[i0]*(1-f_)+X_[i0+1]*f_, Y_[i0]*(1-f_)+Y_[i0+1]*f_; t.eigen = (pol, lambda P, Xn=Xn, Yn=Yn: (Xn, Yn))
# ================================================================ Zeug des Hirschs
def platten():
    # Brustplatte: waagerechte Schnitte um die Brust
    BR = dict(s=[(147, 501), (168, 477), (200, 452), (234, 434), (246, 466), (245, 527), (224, 532), (200, 543), (182, 562), (175, 580), (172, 612), (158, 582), (146, 545)], f=[(739, 536), (765, 505), (790, 462), (803, 480), (807, 526), (790, 556), (765, 596), (739, 624), (712, 596), (688, 556), (671, 526), (675, 480), (690, 462), (714, 505)])
    ph = np.linspace(0, math.radians(99), 90); v = np.linspace(0, 1, 70)[:, None]; g = np.degrees(ph); yo = np.interp(g, [0, 15, 30, 50, 70, 90, 99], [531, 520, 506, 482, 458, 436, 431]); yu = np.interp(g, [0, 8, 20, 35, 50, 65, 80, 99], [620, 611, 594, 574, 554, 541, 534, 529]); y = yo+(yu-yo)*v; xf = np.interp(y, [430, 440, 467, 485, 500, 520, 550, 575, 604, 625], [100, 101, 107, 115, 122, 131, 142, 154, 170, 180]); xc = 238.; b_ = np.interp(y, [430, 480, 540, 620], [70, 74, 75, 70])
    def Q(ab): c, s = np.cos(ph)*np.ones_like(y), np.sin(ph)*np.ones_like(y); return S(xc-(xc-xf+ab)*np.sign(c)*np.abs(c)**.9, (b_+ab)*np.abs(s)**.9, y)
    P = Q(5+1.5*np.sin(np.pi*v)); n = normal(P); sg = 1 if (n[..., 0]).mean() > 0 else -1; n = n*sg; P = np.concatenate([P[:1]-n[:1]*.014, P[:1]-n[:1]*.002, P, P[-1:]-n[-1:]*.002, P[-1:]-n[-1:]*.014]); T.append(Teil('brustplatte', P, BR, 'platte', fest('chest'), sg, dicht=1.15, schaerfe=2, beid=True))
    rand(np.concatenate([P[2, :], P[2:-2, -1][1:], P[-3, ::-1][1:]]), 'brustrand', 'chest', 2.6)
    # Kruppenplatte: liegt auf dem Rumpfschlauch
    uu = np.linspace(.62, 4.9, 80); xu = np.array([B.pix(RUMPF(q, math.radians(95))[None, None])[1][0, 0] for q in uu]); xu = X0-xu; yl = np.interp(xu, [400, 417, 440, 460, 490, 504, 511, 518, 526, 534], [541, 544, 550, 559, 578, 589, 588, 545, 512, 498]); th = np.linspace(0, math.pi, 400); au = []
    for q, yy in zip(uu, yl): z = B.pix(RUMPF(q, th)[None])[2][0]; au.append(th[np.argmin(np.where(th > .5, np.abs(z-yy), 9e9))])
    au = g1(np.array(au), 2); v = np.linspace(0, 1, 70); P = RUMPF(uu[:, None], au[:, None]*v, 4.5); la, fw, yy = B.pix(P); la = np.maximum(la, np.interp(yy, [495, 540, 600], [0, 79, 85])*np.interp(X0-fw, [415, 450, 500, 512, 520], [.95, 1, 1, .92, 0])); la = g1(g1(la, 2, axis=0), 2, axis=1); la[:, 0] = 0; P = S(X0-fw, la, yy); n = normal(P); sg = aussen(P); n = n*sg; P = np.concatenate([P[:1]-n[:1]*.014, P, P[-1:]-n[-1:]*.014]); P = np.concatenate([P, P[:, -1:]-np.concatenate([n[:1], n, n[-1:]])[:, -1:]*.014], 1)
    T.append(Teil('kruppe', P, dict(s=[(480, 453), (517, 451), (526, 470), (524, 500), (517, 560), (512, 594), (490, 575), (460, 555), (420, 541), (440, 500), (460, 470)], b=[(1078, 437), (1105, 440), (1130, 455), (1150, 490), (1160, 540), (1160, 590), (1148, 590), (1138, 545), (1110, 510), (1078, 498)]), 'platte', fest('hips'), sg, dicht=1.1, schaerfe=2, beid=True))
    rand(np.concatenate([P[1, :-1], P[1:-1, -2][1:]]), 'kruppenrand', 'hips', 2.6)
    # Stirnplatte
    uu = np.linspace(1.15, 6.35, 60); A = np.radians(np.interp(uu, [1.15, 1.6, 2.2, 3, 3.8, 4.6, 5.4, 6.0, 6.35], [38, 62, 72, 70, 62, 50, 34, 18, 3])); w = np.linspace(-1, 1, 60); P = KOPF(uu[:, None], A[:, None]*w, 2.2); sg = 1 if normal(P)[..., 2].mean() > 0 else -1; n = normal(P)*sg; P2 = np.concatenate([P[:, :1]-n[:, :1]*.008, P, P[:, -1:]-n[:, -1:]*.008], 1); sf = [(713, 340), (739, 336), (765, 340), (764, 360), (752, 375), (745, 388), (739, 389), (733, 388), (726, 375), (714, 360)]
    T.append(Teil('stirnplatte', P2, dict(f=sf, s=[(42, 344), (60, 322), (80, 296), (95, 293), (102, 303), (95, 313), (80, 316), (62, 326), (46, 341)]), 'platte', fest('head'), sg, spiegel=False, dicht=2.2, schaerfe=2, beid=True, kopf=dict(f=(B, fx, fy, sf)), gain=dict(s=.35)))
    rand(np.concatenate([P[0], P[1:, -1], P[::-1, 0][1:]]), 'stirnrand', 'head', 1.5, False)
def rand(p, name, kn, r, sp=True, farbe=(.80, .775, .735)):      # runder Silberrand
    P = rohr(kurve(p, max(60, len(p)//2)), r*m*(1.25 if GR else 1), 12); T.append(Teil(name, P, {}, 'silber', fest(kn) if isinstance(kn, str) else kn, aussen(P), spiegel=sp, farbe=farbe, dicht=.7))
def riemen(p, name, kn, b, farbe=(.21, .175, .155), sp=True, d=.32): P = rohr(kurve(p, 60), b*m, 12, d); T.append(Teil(name, P, {}, 'leder', fest(kn) if isinstance(kn, str) else kn, aussen(P), spiegel=sp, farbe=farbe, dicht=.8))
def ring(c, r, name, kn, d=1.3): a = np.linspace(-np.pi, np.pi, 34); P = rohr(S(c[0]+r*np.cos(a), c[1]+0*a, c[2]+r*np.sin(a)), d*m, 10); T.append(Teil(name, P, {}, 'silber', fest(kn), aussen(P), farbe=(.78, .755, .72), dicht=.8))
def kopfan(pts, ab):      # Punkte der Seitenansicht auf die Kopfseite legen
    u = np.linspace(0, KOPF.k, 240)[:, None]; th = np.linspace(.02, np.pi-.02, 200); G = KOPF(u, th, ab); la, fw, y = B.pix(G); x = X0-fw; return np.array([G[np.unravel_index(np.argmin((x-a)**2+(y-b)**2), x.shape)] for a, b in pts])
def zaum():
    a = np.linspace(-np.pi, np.pi, 80); P = KOPF(5.55-.75*np.cos(a)*.5, a, 1.6); riemen(np.array(P), 'nasenriemen', 'head', 3.0, sp=False)
    riemen(kopfan([(70, 371), (88, 352), (108, 331)], 1.4), 'backe1', 'head', 2.4); riemen(kopfan([(109, 330), (107, 312), (106, 296)], 1.4), 'backe2', 'head', 2.4); riemen(kopfan([(109, 331), (106, 350), (99, 378)], 1.4), 'kehle', 'head', 2.0); riemen(kopfan([(110, 329), (117, 322), (124, 318)], 1.4), 'backe3', 'head', 2.0)
    for i, q in enumerate(((70, 371), (109, 330))): c = B.pix(kopfan([q], 2.6)[None]); ring((X0-c[1][0, 0], c[0][0, 0], c[2][0, 0]), 4.8, f'zring{i}', 'head')
    c = B.pix(kopfan([(70, 371)], 3)[None])[0][0, 0]
    for sg in (1, -1):      # Zügel vom Ring zur linken Hand
        p = np.array([(72, c*sg, 373), (84, sg*(c+4), 384), (104, sg*39, 402), (132, sg*48, 416), (168, sg*(52), 420), (205, sg*56, 408), (236, sg*52+(0 if sg > 0 else 16), 388), (252, 45 if sg > 0 else -8, 374), (262, 43 if sg > 0 else 34, 364), (268, 42, 368), (270, 41, 380)], float)
        riemen(S(p[:, 0], p[:, 1], p[:, 2]), f'zuegel{sg}', lambda P: (lambda v: {'head': 1-sm(v, .02, .38), 'neck1': sm(v, .02, .38)*(1-sm(v, .5, .86)), 'rhandL': sm(v, .5, .86)})(np.linspace(0, 1, P.shape[0])[:, None]*np.ones(P.shape[1])), 2.3, sp=False, d=.5)
def sattel():
    xs = lambda x: np.interp(x, [228, 248, 275, 320, 370], [10, 9, 8, 7, 6])      # Querschnitt zu x
    def lage(x0, x1, yu, ab, name, farbe, art, n=(60, 80), masken={}, hoch=None, dicht=.8):
        x = np.linspace(x0, x1, n[0]); u = xs(x); th = np.linspace(0, np.pi, 400); end = []
        for q, yy in zip(u, np.interp(x, *yu)): z = B.pix(RUMPF(q, th)[None])[2][0]; end.append(th[np.argmin(np.where(th > .5, np.abs(z-yy), 9e9))])
        end = np.array(end); v = np.linspace(0, 1, n[1]); P = RUMPF(u[:, None], end[:, None]*v, ab)
        if hoch is not None: P[..., 2] += np.interp(x, *hoch)[:, None]*m*np.clip(np.cos(end[:, None]*v), 0, 1)**1.5
        n_ = normal(P); sg = aussen(P); n_ = n_*sg; P = np.concatenate([P[:1]-n_[:1]*.010, P, P[-1:]-n_[-1:]*.010]); P = np.concatenate([P, P[:, -1:]-np.concatenate([n_[:1], n_, n_[-1:]])[:, -1:]*.010], 1); T.append(Teil(name, P, masken, art, fest('sattel'), sg, farbe=farbe, dicht=dicht, beid=True)); return P
    P = lage(250, 338, ([250, 262, 300, 338], [500, 545, 552, 552]), 3.2, 'decke', (.10, .085, .075), 'leder')
    lage(246, 334, ([246, 256, 275, 300, 334], [455, 500, 520, 505, 480]), 8, 'sattel', None, 'leder', masken=dict(s=[(250, 392), (263, 385), (284, 392), (275, 415), (264, 440), (268, 470), (262, 475), (252, 450), (247, 425)]), hoch=([246, 254, 264, 280, 300, 318, 334], [4, 16, 17, 6, 5, 14, 24]), dicht=1.2)
    for i, x in enumerate((262, 312)): u = xs(x); a = np.linspace(-np.pi, np.pi, 90); riemen(RUMPF(u, a, 3.0), f'gurt{i}', 'sattel', 5.5, sp=False, d=.22)
    riemen(S(np.array([236, 228, 218, 205]), np.array([79, 80, 80, 78]), np.array([428, 432, 438, 447])), 'brustriemen', 'chest', 2.4, farbe=(.7, .68, .64)); ring((234, 81, 429), 7.2, 'sring', 'chest', 1.7)
# ================================================================ Reiter
BQ = [(322, 362, 345, 412, 20, 38), (300, 381, 336, 420, 22, 50), (284, 396, 326, 430, 22, 66), (272, 418, 314, 446, 20, 80), (266, 441, 305, 455, 18, 88), (271, 465, 309, 468, 17, 91), (281, 497, 314, 494, 17, 94), (289, 538, 313, 536, 14, 95), (292, 556, 312, 556, 13, 95), (292, 568, 314, 568, 12.5, 95)]
def g_brust(P): y = B.pix(P)[2]; a = sm(y, 375, 330); return {'brust': a, 'sattel': 1-a}
def reiter():
    # Bein und Schuh (am Sattel fest)
    P = Schlauch(BQ, 2.1).netz(120, 60); T.append(Teil('bein', P, dict(s=[(288, 394), (308, 382), (330, 380), (330, 418), (306, 444), (305, 452), (311, 480), (312, 515), (309, 556), (294, 556), (290, 540), (282, 499), (273, 468), (268, 442), (274, 422)], f=[(790, 392), (815, 405), (832, 430), (835, 470), (836, 510), (845, 555), (826, 556), (818, 510), (806, 470), (800, 440), (786, 420)]), 'schuppen', fest('sattel'), aussen(P), kachel=(298, 398, 320, 420), dicht=1.3, beid=True, schaerfe=3))
    q = [(317, 566, 317, 597, 6, 95), (311, 560, 312, 599, 12, 95), (300, 558, 301, 598, 13, 95), (288, 564, 288, 597, 13.5, 95.5), (274, 576, 274, 597, 13.5, 96), (260, 583, 261, 596, 11, 96.5), (252, 587, 252, 594, 6.5, 97), (249, 589.5, 249, 591.5, 1.5, 97)]; P = Schlauch(q, 2.5).netz(60, 50); T.append(Teil('schuh', P, dict(s=[(253, 588), (270, 578), (288, 562), (308, 558), (314, 568), (315, 595), (285, 596), (262, 594)], f=[(822, 565), (846, 562), (852, 590), (836, 597), (820, 590)]), 'silber', fest('sattel'), aussen(P), dicht=1.3, beid=True, schaerfe=2))
    # Steigbügel
    a = np.linspace(math.radians(-58), math.radians(238), 50); P = rohr(S(283+0*a, 96+17*np.cos(a), 582-22*np.sin(a)), 1.9*m, 10); T.append(Teil('buegel', P, {}, 'silber', fest('sattel'), aussen(P), farbe=(.74, .72, .69), dicht=.8)); P = rohr(S(283+0*np.linspace(0, 1, 12), np.linspace(80, 112, 12), 600+0*np.linspace(0, 1, 12)), 6*m, 14, .3); T.append(Teil('buegelplatte', P, {}, 'silber', fest('sattel'), aussen(P), farbe=(.74, .72, .69), dicht=.8)); riemen(S(np.array([284, 282, 279, 279]), np.array([96, 99, 96, 88]), np.array([560, 520, 470, 440])), 'buegelriemen', 'sattel', 3.2)
    # Oberkörper mit Überwurf
    y = np.linspace(221, 384, 110)[:, None]; a = np.linspace(0, np.pi, 90); tv = np.interp(y, [205, 214, 228, 250, 272, 320, 360, 384], [326, 320, 316, 312, 309, 302, 297, 295]); th = np.interp(y, [205, 214, 228, 250, 300, 384], [357, 363, 372, 376, 376, 362]); w = np.interp(y, [221, 223, 226, 232, 250, 275, 300, 340, 384], [17, 24, 34, 47, 58, 62, 64, 70, 80]); c, s = np.cos(a), np.sin(a); fa = 1.7*np.sin(a*13+1.2*np.sin(y/40))*sm(y, 250, 384)*np.abs(np.sin(a))**.5; P = S((tv+th)/2-(th-tv)/2*np.sign(c)*np.abs(c)**.88-fa*c, (w+fa)*np.abs(s)**.88, y); t = Teil('ueberwurf', P, dict(f=[(712, 229), (766, 229), (768, 285), (752, 298), (726, 298), (710, 285)]), 'stoff', g_brust, aussen(P), kachel=(728, 240, 752, 300), dicht=.9, schaerfe=2); T.append(t)
    rand(P[-1], 'ueberwurfrand', g_brust, 1.3, farbe=(.72, .72, .68))
    # Kragen
    y = np.linspace(0, 1, 26)[:, None]; a = np.linspace(0, np.pi, 70); yo = np.interp(np.degrees(a), [0, 30, 90, 180], [213, 204, 198, 196]); y = 228+(yo-228)*y; P = S(341-(14.5+.6*np.cos(a))*np.cos(a)*1.12, 15.5*np.sin(a), y); T.append(Teil('kragen', P, dict(s=[(330, 222), (331, 210), (350, 200), (352, 212), (342, 220)], f=[(739, 219), (742, 217), (753, 205), (754, 214), (748, 222)]), 'silber', fest('brust'), aussen(P), dicht=1.6)); rand(P[-1], 'kragenrand', 'brust', .9)
    # Arme
    rng = [('L', 1, [(338, 238, 362, 268, 12, 47), (332, 290, 354, 306, 12, 60), (324, 318, 340, 346, 12, 65), (304, 332, 313, 356, 10.5, 63), (285, 343, 290, 364, 9.5, 57), (273, 350, 277, 368, 8.2, 53)], [(300, 333), (325, 321), (334, 342), (308, 356), (279, 366), (273, 352)], [(780, 330), (806, 322), (806, 345), (797, 358), (786, 352)]), ('R', -1, [(338, 238, 362, 268, 12, -47), (332, 280, 354, 296, 12, -62), (318, 300, 332, 324, 11.5, -72), (304, 293, 308, 318, 10, -77), (294, 288, 296, 309, 9.2, -80), (287, 285, 287, 301, 8.0, -78)], [(290, 290), (304, 296), (304, 318), (291, 306), (280, 302)], None)]
    for n, sg, q, ms, mf in rng: P = Schlauch(q, 2.1).netz(80, 46); T.append(Teil('arm'+n, P, dict(s=ms), 'silber', zeilen(['brust', 'rarm'+n, 'rarm'+n, 'rfore'+n, 'rfore'+n, 'rhand'+n], [.02, .14, .3, .5, .93, 1.]), aussen(P), spiegel=False, dicht=1.2, beid=True, kachel=(276, 350, 300, 360)))
RA = [[(326, 252), (337, 257), (352, 266), (366, 273), (376, 275)], [(329, 262), (338, 272), (350, 280), (362, 288), (371, 294)]]; IN = [[(328, 240), (338, 231), (351, 227), (366, 233), (377, 249)], [(329, 260), (338, 268), (351, 275), (364, 281), (374, 284)]]
def schultern():
    R = [[(36, -6, 241), (52, -3, 249), (64, -13, 257), (72, -33, 262), (72, -55, 275), (52, -62, 262), (30, -60, 238)], [(42, -6, 252), (57, -3, 262), (70, -14, 273), (77, -35, 281), (76, -53, 296), (57, -63, 281), (34, -62, 250)]]; I = [(30, -9, 230), (37, -13, 221), (43, -26, 217), (45, -36, 216), (42, -48, 219), (36, -56, 225), (28, -58, 231)]; u = np.linspace(0, 1, 110); kn = [0, .16, .34, .5, .66, .84, 1]; vor = Pc(kn, np.array(I, float))(u)
    for k, r in enumerate(R):
        rim = Pc(kn, np.array(r, float))(u); inn = vor.copy(); v = np.linspace(0, 1, 40)[:, None, None]; aus = (inn+rim)/2-np.array([40, -32, 262.]); aus /= np.linalg.norm(aus, axis=-1, keepdims=True); Q = inn*(1-v)+rim*v+aus*(1.5+2.5*v)+aus*(7., 7.)[k]*np.sin(np.pi*np.clip(v*.92, 0, 1)); Q = np.concatenate([Q, Q[-1:]-aus*2.2, Q[-10:-9]-aus*3.0]); P = W(Q[..., 0], Q[..., 1], Q[..., 2]); sg = 1 if (normal(P)*(P-W(38, -32, 262))).sum() > 0 else -1
        t = Teil(f'schulter{k}', P, {}, 'platte', fest('brust'), sg, dicht=1.4); x = np.where(u < .66, u/.66, 1-(u-.66)*1.6)*4; f = lambda L: Pc(range(5), np.array(L, float))(x); vv = np.clip(np.arange(Q.shape[0])/39, 0, 1)[:, None]; r_, i_ = f(RA[k]), f(IN[k]); q = i_*(1-vv[..., None])+r_*vv[..., None]; t.eigen = ([(322, 222), (384, 222), (384, 300), (322, 300)], lambda P, q=q: (q[..., 0], q[..., 1])); t.ton = .72 if GR else 1; T.append(t); rand(P[39], f'schulterrand{k}', 'brust', 1.2); vor = rim-aus*3.2+(inn-rim)*.18
UMK = dict(w=[0, .14, .3, .45, .62, .8, 1.], v=[0, .16, .36, .60, .80, 1.])
UMP = np.array([[(352, 0, 207), (351, 8, 207), (349, 14, 208), (346, 19, 210), (342, 25, 213), (337, 31, 216), (331, 36, 220)],
    [(374, 0, 236), (373, 16, 236), (371, 34, 235), (366, 50, 235), (356, 62, 238), (343, 59, 242), (328, 59, 248)],
    [(390, 0, 300), (389, 20, 298), (387, 44, 297), (380, 62, 297), (366, 75, 299), (348, 79, 302), (324, 80, 306)],
    [(424, 0, 380), (420, 22, 382), (412, 48, 386), (404, 70, 391), (390, 88, 395), (364, 97, 396), (338, 98, 396)],
    [(478, 0, 416), (468, 26, 418), (450, 54, 427), (434, 78, 443), (412, 98, 462), (376, 110, 480), (337, 111, 484)],
    [(523, 0, 440), (509, 34, 438), (476, 66, 449), (444, 90, 492), (414, 106, 544), (380, 117, 577), (333, 122, 586)]], float)
def g_umhang(P):
    nz, ns = P.shape[:2]; v = np.linspace(0, 1, nz)[:, None]*np.ones(ns); w = np.ones(nz)[:, None]*np.linspace(0, 1, ns); a = sm(v, .22, .55); b = np.maximum(sm(v, .55, .86), sm(X0-B.pix(P)[1], 398, 440)); a = np.maximum(a, sm(X0-B.pix(P)[1], 398, 440)); q = sm(w, .28, .5); return {'brust': 1-a, 'sattel': a*(1-b), 'hips': a*b*(1-q), 'umSL': a*b*q}
def frei(Q, ab):      # über Rumpf und Kruppenplatte anheben
    x, l, y = Q[..., 0], Q[..., 1], Q[..., 2]; q = RUMPF.f(np.interp(x, [ (a[0]+a[2])/2 for a in RQ][::-1], np.arange(len(RQ))[::-1])); cy, dy, w = (q[..., 1]+q[..., 3])/2, (q[..., 3]-q[..., 1])/2+ab, q[..., 4]+ab; k = (np.abs(l/w)**2.25+np.abs((y-cy)/dy)**2.25)**(1/2.25); f = np.where((x > 395), np.maximum(1/np.maximum(k, 1e-3), 1), 1); f = g1(g1(f, 3, axis=0), 3, axis=1); f = 1+(f-1)*sm(x, 395, 430); return np.stack([x, l*f, cy+(y-cy)*f], -1)
def umhang():
    v = np.linspace(0, 1, 170); w = np.linspace(0, 1, 170); Q = Pc(UMK['w'], Pc(UMK['v'], UMP, axis=0)(v), axis=1)(w); fa_ = 0; Q = frei(Q, 16); fa = (3.4*np.sin(w*21+1.3*np.sin(v*5))+1.8*np.sin(w*43+v*6))*(sm(v, .08, .5)[:, None])*(1-sm(w, .93, 1.))*np.clip(w/.12, 0, 1)*(1-.55*sm(v, .62, 1.)[:, None]*(1-sm(w, .3, .5))); P = S(Q[..., 0], Q[..., 1], Q[..., 2]); n = normal(P); sg = 1 if n[..., 1].mean() > 0 else -1; P = P+n*sg*(fa*m)[..., None]; P[:, 0, 1] = 0
    st = streifen_kurve(B, [(350, 584), (372, 579), (394, 564), (408, 550)], 7.5); t = Teil('umhang', P, dict(s=[(343, 330), (350, 300), (362, 290), (372, 290), (378, 320), (390, 350), (412, 385), (455, 415), (490, 430), (480, 440), (450, 465), (425, 510), (400, 545), (370, 568), (346, 574), (343, 470)]), 'stoff', g_umhang, sg, kachel=(365, 460, 395, 540), dicht=.85, schaerfe=2, borte=dict(bild=st, breite=6.5, kanten=['unten', 'rechts'], frei=1.4)); t.tal = np.clip(-fa/4.5, 0, 1); T.append(t)
    P2 = P-n*sg*.006; T.append(Teil('umhangfutter', P2, {}, 'futter', g_umhang, -sg, farbe=(.10, .13, .115), dicht=.25))
    K0 = np.concatenate([P[:, -1], P[-1, ::-1][1:]]); P3 = rohr(kurve(K0, 200), .0036*(1.6 if GR else 1), 8); T.append(Teil('umhangsaum', P3, {}, 'futter', lambda Q_: {k: np.repeat(np.interp(np.linspace(0, 1, Q_.shape[0]), np.linspace(0, 1, len(z)), z)[:, None], Q_.shape[1], 1) for k, z in ((k, kante(q)) for k, q in g_umhang(P).items())}, aussen(P3), farbe=(.62, .62, .58), dicht=.6))
def kante(q): return np.concatenate([q[:, -1], q[-1, ::-1][1:]])
MH = .0008; KX = (321+12)*1.      # Kopfblatt: Meter je Bildpunkt
def kopf():
    hs_ = 2172/2000; hp = lambda L: [(x*hs_, y*hs_) for x, y in L]; EZ = (Y0-182)*m; NX = (X0-310)*m; HS = lambda X, lat, Y: np.stack(np.broadcast_arrays(NX-(np.asarray(X, float)-1583)*MH, np.asarray(lat, float)*MH, EZ-(np.asarray(Y, float)-290)*MH), -1)
    un = lambda f: f; hx = lambda lat, fwd: (1255+lat*m/MH)*hs_; hy = lambda y: (290+((y-182)*m)/MH)*hs_; sx = lambda lat, fwd: (1583+(NX-fwd*m)/MH)*hs_
    P, lm = gesicht(m, NX/m, EZ, .93, .02); ly = lambda i: Y0-lm[i][2]/m; lx = lambda i: lm[i][1]/m; ey = np.mean([ly(q) for q in (36, 39, 42, 45)]); br = np.mean([ly(19), ly(24)]); mu = np.mean([ly(62), ly(66)]); pl = lambda t: (lambda y: np.interp(y, [a for a, _ in t], [b*hs_ for _, b in t]))
    gy = pl([(ey-20, 150), (br, 270), (ey, 290), (ly(33), 342), (mu, 376), (ly(8), 435), (ly(8)+10, 490)]); gx = (lambda t: lambda lat: np.interp(lat, [a for a, _ in t], [b*hs_ for _, b in t]))([(-30, 1255-125), (-lx(45), 1255-57), (-lx(42), 1255-21), (0, 1255), (lx(42), 1255+21), (lx(45), 1255+57), (30, 1255+125)])
    fm = hp([(1190, 262), (1210, 252), (1240, 262), (1256, 272), (1272, 262), (1300, 250), (1322, 262), (1332, 300), (1326, 350), (1322, 395), (1300, 425), (1256, 438), (1210, 425), (1192, 395), (1183, 350), (1180, 300)]); T.append(Teil('gesicht', P, dict(f=fm, s=fm), 'haut', fest('kopf'), 1, spiegel=False, schaerfe=3, dicht=2.8, kopf=dict(f=(HB, lambda lat, fwd: gx(lat), gy, fm), s=(HB, sx, gy, hp([(1612, 270), (1650, 250), (1690, 280), (1670, 330), (1662, 395), (1670, 415), (1640, 432), (1612, 420), (1606, 390), (1592, 345), (1606, 300)]))), gain=dict(s=.15)))
    # Helm: Kuppel mit Nackenschutz und Wangenplatten
    a = np.linspace(0, np.pi, 170); g = np.degrees(a); yb = np.interp(g, [0, 12, 24, 38, 50, 58, 64, 67, 70, 88, 91, 95, 104, 116, 130, 150, 180], [262, 256, 245, 238, 240, 250, 290, 345, 402, 380, 340, 300, 278, 282, 318, 352, 368])
    Wn = [(133, 2), (140, 26), (152, 48), (170, 70), (195, 90), (220, 100), (245, 104), (290, 102), (340, 95), (410, 88)]; Vn = [(133, 1742), (140, 1705), (152, 1678), (170, 1652), (195, 1628), (220, 1612), (245, 1603), (290, 1604), (410, 1612)]; Hn = [(133, 1750), (140, 1785), (152, 1812), (170, 1833), (195, 1851), (220, 1861), (250, 1867), (290, 1868), (330, 1864), (370, 1862), (410, 1850)]
    v = np.linspace(0, 1, 120)[:, None]**1.6; y = 133+(yb-133)*v; c, s = np.cos(a), np.sin(a); vv, hh, ww = ip(y, Vn), ip(y, Hn), ip(y, Wn); X = (vv+hh)/2-(hh-vv)/2*np.sign(c)*np.abs(c)**.95; P = HS(X, ww*np.abs(s)**.95, y); n = normal(P); sg = aussen(P); n = n*sg; P = np.concatenate([P, P[-1:]-n[-1:]*.004, P[-8:-7]-n[-8:-7]*.006])
    hf = hp([(1256, 135), (1300, 145), (1340, 185), (1356, 235), (1355, 290), (1346, 350), (1326, 400), (1324, 350), (1334, 300), (1322, 245), (1290, 240), (1256, 266)]); hs = hp([(1604, 262), (1625, 215), (1665, 160), (1730, 134), (1790, 140), (1840, 185), (1866, 245), (1868, 300), (1866, 370), (1830, 345), (1795, 300), (1790, 272), (1750, 285), (1733, 330), (1728, 385), (1672, 409), (1668, 350), (1697, 310), (1690, 262), (1660, 238), (1630, 245)])
    T.append(Teil('helm', P, dict(f=hf, s=hs, b=[(1080, 146), (1092, 152), (1098, 168), (1096, 182), (1080, 190)]), 'silber', fest('kopf'), sg, dicht=1.9, zu='rim', schaerfe=2, kopf=dict(f=(HB, hx, hy, hf), s=(HB, sx, hy, hs)))); T[-1].ton = .88 if GR else 1
    rand(P[119, :], 'helmrand', 'kopf', .75); rand(HS(np.linspace(1603, 1872, 90)*0+Pc([0, .25, .5, .75, 1], [1601, 1640, 1735, 1835, 1872])(np.linspace(0, 1, 90)), 0*np.linspace(0, 1, 90), Pc([0, .25, .5, .75, 1], [262, 180, 129, 178, 300])(np.linspace(0, 1, 90))), 'helmgrat', 'kopf', 1.2, False)
    # Kamm: Feder nach hinten geschwungen
    q = np.linspace(0, 1, 90); o = Pc([0, .3, .6, .85, 1], np.array([(1668, 152), (1690, 100), (1740, 58), (1810, 41), (1860, 43)], float))(q); un_ = Pc([0, .3, .6, .85, 1], np.array([(1778, 134), (1782, 104), (1797, 76), (1828, 54), (1861, 44)], float))(q); al = np.linspace(-np.pi, np.pi, 30); mi = (o+un_)/2; ha = (o-un_)/2; la = np.interp(q, [0, .5, 1], [7, 5, .6]); P = HS(mi[:, :1]+ha[:, :1]*np.cos(al), la[:, None]*np.sin(al)*np.abs(np.sin(al))**.3, mi[:, 1:]+ha[:, 1:]*np.cos(al)); ks = hp([(1672, 150), (1692, 104), (1740, 64), (1808, 46), (1850, 45), (1826, 58), (1800, 78), (1784, 104), (1776, 134), (1720, 134)]); T.append(Teil('kamm', P, dict(s=[(1, 1)]*3), 'silber', fest('kopf'), aussen(P), spiegel=False, dicht=1.8, beid=True, kopf=dict(s=(HB, sx, hy, ks))))
    # Ohr
    OM = hp([(1742, 350), (1738, 320), (1745, 295), (1770, 282), (1803, 278), (1790, 315), (1770, 345)]); u = np.linspace(-1, 1, 26); v = np.linspace(0, 1, 34)[:, None]; mx = 1744+58*v; my = 330-50*v-7*np.sin(np.pi*v); hb = 34*(1-v)**.75*(1-.25*(1-v)**4); lat = 92+44*v**1.1-10*(1-u*u)*(1-v)**.5+0*u
    for sd, sei in ((0, 1), (-5, -1)): T.append(Teil('ohr'+str(sei), HS(mx-.35*hb*u, lat+sd, my+hb*u), dict(s=OM), 'haut', fest('kopf'), sei, dicht=2.4 if sei > 0 else .8, kopf=dict(s=(HB, sx, hy, OM))))
    # Hals
    y = np.linspace(0, 1, 30)[:, None]; al = np.linspace(-np.pi, np.pi, 60); P = HS(1735+18*y-(62+6*y)*np.cos(al), (68-6*np.sin(np.pi*y))*np.sin(al), 385+110*y); T.append(Teil('hals', P, {}, 'haut', lambda P: (lambda v: {'kopf': 1-v, 'brust': v})(np.linspace(0, 1, P.shape[0])[:, None]*np.ones(P.shape[1])), aussen(P), spiegel=False, kachel=tuple(q for q in (342, 206, 346, 210)), dicht=1.2))
    haar(HS)
def g_haar(P): v = np.linspace(0, 1, P.shape[0])[:, None]*np.ones(P.shape[1]); a, b = sm(v, .06, .3), sm(v, .42, .8); return {'kopf': 1-a, 'haarA': a*(1-b), 'haarB': a*b}
def haar(HS):      # lange, leicht gewellte Strähnen über den Rücken
    HK = (1070, 200, 1086, 300); rn = np.random.default_rng(5); N_ = 96 if not GR else 26
    lin = lambda t, f, tief: S(Pc([0, .12, .3, .6, 1], [348, 358, 373, 388, 402])(t)+tief, f, Pc([0, .12, .3, .6, 1], [176, 196, 232, 290, 350])(t))
    t = np.linspace(0, 1, 60)[:, None]; w = np.linspace(-1, 1, 40); br = np.interp(t, [0, .1, .22, .45, .7, 1], [16, 24, 30, 30, 25, 14]); P = lin(t, br*w, -2.0+3.5*np.sqrt(np.clip(1-w*w, 0, 1))); T.append(Teil('haar', P, dict(b=[(1060, 200), (1096, 200), (1104, 250), (1100, 310), (1086, 345), (1070, 345), (1056, 310), (1052, 250)]), 'haar', g_haar, 1 if normal(P)[..., 0].mean() < 0 else -1, spiegel=False, kachel=HK, dicht=1.1))
    for j in range(N_):
        f = np.linspace(-1, 1, N_)[j]; t = np.linspace(0, 1, 60); l = rn.uniform(.84, 1.06)*(1-.12*abs(f)); br = np.interp(t, [0, .1, .22, .45, .7, 1], [16, 26, 33, 32, 28, 20]); fw = br*(f+.10*np.sin(t*rn.uniform(6, 11)+rn.uniform(0, 6))*t+rn.uniform(-.05, .05)); ti = 1.5+3.8*np.sqrt(max(0, 1-f*f))+rn.uniform(-1.2, 3.0)*np.sin(np.pi*t)+1.6*np.sin(t*9+j)*t; tt = np.clip(t*l, 0, 1.06); q = lin(np.clip(tt, 0, 1), fw, ti); P = rohr(q, np.interp(t, [0, .1, .7, 1], [1.2, 1.75, 1.4, .2])*m*(2.0 if GR else 1), 10, .5); T.append(Teil(f'straehne{j}', P, {}, 'haar', g_haar, aussen(P), spiegel=False, kachel=HK, dicht=.8))
# ================================================================ Lanze, Hände, Knochen
NEIG, SCHAFT = 6, .0125; LX, LL, LY = 272, -78.5, 286; GRIFF = S(LX, LL, LY); K.GRIFF = GRIFF
def waffen():
    L_ = lambda y, x=0., d=0.: S(LX+np.asarray(x, float), LL+np.asarray(d, float), y); a = np.linspace(-np.pi, np.pi, 26); dk = 1.2 if GR else 1
    ys = np.linspace(130, 440, 200); r = np.interp(ys, [130, 133, 135, 137, 160, 162, 164, 166, 425, 428, 438, 440], [3.2, 4.4, 4.4, 3.6, 3.6, 4.2, 4.2, 3.3, 3.3, 4.0, 2.6, .4])*dk; P = L_(ys[:, None], r[:, None]*np.cos(a), r[:, None]*np.sin(a)); t = Teil('schaft', P, {}, 'holz', None, aussen(P), spiegel=False, dicht=1.1); px_ = LX+.8*r[:, None]*np.cos(a); yy = np.where(ys < 262, ys, 175+((ys-262) % 90)); t.eigen = ([(268.6, 130), (275.6, 130), (275.2, 262), (268.8, 262)], lambda P: (px_*1., np.broadcast_to(yy[:, None], px_.shape))); t.bone = 'lanze'; T.append(t)
    ys = np.linspace(22, 134, 130); h = np.interp(ys, [22, 30, 45, 62, 75, 90, 105, 118, 126, 134], [.4, 3.6, 7.2, 9.6, 10.2, 9.4, 7.2, 4.6, 3.6, 3.4])*(1.25 if GR else 1); d = np.interp(ys, [22, 60, 110, 125, 134], [.4, 1.6, 2.2, 3.0, 3.4]); s = np.sin(a); c = np.cos(a); k = sm(ys, 112, 126)[:, None]; pr = np.sign(s)*((1-k)*np.clip(1-np.abs(c), 0, 1)**.8+k*np.abs(s)); P = L_(ys[:, None], h[:, None]*c, d[:, None]*pr); t = Teil('spitze', P, {}, 'silber', None, aussen(P), spiegel=False, dicht=1.4); mx = LX+.3; pq = mx+np.interp(ys, [22, 30, 45, 62, 75, 90, 105, 118, 126, 134], [.4, 3.6, 7.2, 9.6, 10.2, 9.4, 7.2, 4.6, 3.6, 3.4])[:, None]*c*.9; t.eigen = ([(272, 22), (279, 45), (282, 70), (281, 92), (276, 118), (276, 134), (268, 134), (268, 118), (263, 92), (262, 70), (266, 45)], lambda P: (pq, np.broadcast_to(ys[:, None], pq.shape))); t.bone = 'lanze'; T.append(t)
_h = {}
def haltung():      # Lage der Hände: rechts Faust um den Schaft, links Faust mit Zügel
    if not _h:
        st = 0 if GR else 2; g = list(hand.griff(NEIG, SCHAFT, st)); _h['g'] = g; _h['hand5'] = g[5]
    return _h
def lage(d, u): d = nrm(np.asarray(d, float)); u = np.asarray(u, float); u = nrm(u-d*(u@d)); return np.stack([u, np.cross(u, d), -d], 1)
def haende(dazu, xy, C, O, N):
    K.hautfeld(C, O, xy[0], xy[1]); g = list(haltung()['g']); Rr = yaw(6); g0 = g[0]*[1, -1, 1]; K.hand_dazu(dazu, xy, N, (g0@Rr.T, g[1][:, ::-1], g[2], g[3], (g[4]*[1, -1, 1])@Rr.T), GRIFF, 'rhandR', False)
    P, F, t, na, G, n = hand.hand(((58, 74, 40), (62, 78, 44), (66, 80, 44), (68, 80, 44)), (34, 12, 24, 30), stufen=0 if GR else 2); R = lage((.92, -.22, -.36), (.25, -.55, .8)); K.hand_dazu(dazu, xy, N, ((P-G['wrist'])@R.T, F, t, na, n@R.T), S(274, 52, 359), 'rhandL', False); fell_locken(dazu, N)
KN = {}      # Drehpunkte
from hof import E, pitch, yaw, roll, rot, ease, keys, nrm, _teil
NA = 'root hips spine chest head jaw armL foreL pawL bladeL thighL shinL hockL armR foreR pawR bladeR thighR shinR hockR neck1 neck2 toesFL toesFR toesHL toesHR tail1 tail2 earL earR'.split()
def rig():
    import masse_h; H = masse_h.drehpunkte(); r = {}
    PAR = dict(hips='root', spine='hips', chest='spine', neck1='chest', neck2='neck1', head='neck2', jaw='head', earL='head', earR='head', tail1='hips', tail2='tail1')
    for s in 'LR': PAR.update({'blade'+s: 'chest', 'arm'+s: 'blade'+s, 'fore'+s: 'arm'+s, 'paw'+s: 'fore'+s, 'toesF'+s: 'paw'+s, 'thigh'+s: 'hips', 'shin'+s: 'thigh'+s, 'hock'+s: 'shin'+s, 'toesH'+s: 'hock'+s})
    for n in NA: r[n] = (PAR.get(n), H[n])
    HR = GRIFF+yaw(6)@(haltung()['hand5']*[1, -1, 1])
    for n, p, q in (('sattel', 'spine', S(305, 0, 402)), ('brust', 'sattel', S(330, 0, 362)), ('kopf', 'brust', S(342, 0, 206)), ('rarmL', 'brust', S(350, 47, 252)), ('rforeL', 'rarmL', S(332, 65, 332)), ('rhandL', 'rforeL', S(274, 52, 359)), ('rarmR', 'brust', S(350, -47, 252)), ('rforeR', 'rarmR', S(325, -72, 312)), ('rhandR', 'rforeR', HR), ('lanze', 'rhandR', GRIFF), ('haarA', 'kopf', S(356, 0, 192)), ('haarB', 'haarA', S(385, 0, 275)), ('umSL', 'sattel', S(372, 92, 400)), ('umSR', 'sattel', S(372, -92, 400))): r[n] = (p, q)
    return Rig(r)
# ---- Fellbüschel: Farbe von der Stelle, an der sie wachsen
def fell_locken(dazu, N):
    pos, LA = K.LAGE; rn = np.random.default_rng(7); D_ = dict(rumpf=(620 if GR else 15000), schweif=(150 if GR else 2600), vbein=(90 if GR else 2200), hbein=(120 if GR else 2800))
    for t in T:
        if t.name not in D_: continue
        x, y = pos[t.name]; h, w = LA[t.name]; P = t.P; n = normal(P)*t.seite; a, b = P.shape[:2]; du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); fl = np.linalg.norm(np.cross(du, dv), axis=-1); X = X0-P[..., 0]/m; Y = Y0-P[..., 2]/m; dicht = np.ones_like(fl)
        if t.name == 'rumpf': dicht = np.where((X > 245) & (Y < 560), .02, 1)*np.where((X > 400) & (Y < 585), .02, 1)*np.where((X > 150) & (X < 245) & (Y > 440) & (Y < 540), .15, 1)*np.where(X < 118, .6, 1.)
        if t.name[1:] == 'bein': dicht = np.interp(Y, [548, 600, 660, 700, 760, 800, 830], [.8, 1, .8, .35, .3, 1., .2])*np.where((X > 420) & (Y < 580), .05, 1)*np.where((X < 260) & (Y < 580), .1, 1)
        if t.name == 'schweif': dicht = np.where(Y > 596, 0, 1.)
        W_ = t.gew(P); q = (fl*dicht).ravel(); idx = rn.choice(len(q), D_[t.name], p=q/q.sum()); i, j = np.unravel_index(idx, fl.shape); R0 = P[i, j]; n0 = n[i, j]
        if t.name == 'rumpf': d = np.stack([-np.interp(X[i, j], [100, 170, 250, 530], [.25, .45, 1, 1]), .12*0*X[i, j], -np.interp(X[i, j], [100, 170, 250, 530], [1, .8, .45, .5])], 1); L = np.interp(X[i, j], [100, 125, 200, 260, 400, 530], [.055, .115, .125, .07, .07, .06])*np.interp(Y[i, j], [290, 420, 560, 615], [.75, 1, 1.1, 1.0])
        elif t.name == 'schweif': d = np.stack([-.12+0*i, 0*i, -1+0*i], 1); L = np.interp(Y[i, j], [450, 520, 625], [.07, .13, .10])
        else: d = np.stack([-.32+0*i, 0*i, -1+0*i], 1); L = np.interp(Y[i, j], [548, 640, 700, 780, 806, 830], [.055, .045, .026, .022, .035, .02])
        d = d+rn.normal(0, .11, d.shape); d = d-n0*(d*n0).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True); L = L*rn.uniform(.65, 1.25, len(L)); hb = np.where(t.name == 'schweif', .0045, .0038)*(3.6 if GR else 1)*rn.uniform(.7, 1.25, len(L))*np.clip(L/.06, .5, 1.3); qr = np.cross(n0, d); k = 4 if GR else 7; s = np.linspace(0, 1, k); a_ = np.array([0, 2.1, 4.2]); Q = []
        for e, z in enumerate(s): r_ = hb*(np.interp(z, [0, .3, .7, 1], [.75, 1, .7, .04])); heb = L*(.20*z-.10*z*z*2)*rn.uniform(.6, 1.5, len(L))*0+L*(.24*z-.17*z*z); c = R0-n0*.002+d*(L*z)[:, None]+n0*heb[:, None]; Q.append(np.stack([c+qr*(np.cos(v)*r_)[:, None]+n0*(np.sin(v)*r_*.45)[:, None] for v in a_], 1))
        Q = np.stack(Q, 1); M_ = len(Q); V_ = Q.reshape(-1, 3); f = []
        for e in range(k-1):
            for v in range(3): o0, o1 = e*3+v, e*3+(v+1) % 3; f += [(o0, o1, o1+3), (o0, o1+3, o0+3)]
        f = np.array(f); F = (f[None]+np.arange(M_)[:, None, None]*k*3).reshape(-1, 3); G = (np.repeat(np.repeat(R0[:, None, None], k, 1), 3, 2)); C_ = Q.mean(2, keepdims=True); own = Q-C_; own /= np.maximum(np.linalg.norm(own, axis=-1, keepdims=True), 1e-9); nn = n0[:, None, None]*.9+own*.22; nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
        g_ = np.cross(V_[F[:, 1]]-V_[F[:, 0]], V_[F[:, 2]]-V_[F[:, 0]]); F = F if (g_*own.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]
        # Texturweg entlang der Strähne
        su, sv = du[i, j], dv[i, j]; mu, mv_ = np.maximum((su**2).sum(1), 1e-10), np.maximum((sv**2).sum(1), 1e-10); st_u, st_v = (d*su).sum(1)/mu, (d*sv).sum(1)/mv_; gj = np.clip(j[:, None]+st_u[:, None]*L[:, None]*s*.3, 1, b-2)/(b-1); gi = np.clip(i[:, None]+st_v[:, None]*L[:, None]*s*.3, 1, a*.93)/(a-1); uv = np.stack([(x+.5+gj*(w-1))/N, (y+.5+gi*(h-1))/N], -1); uv = np.repeat(uv[:, :, None], 3, 2).reshape(-1, 2)
        dazu(V_, F, uv, {kn: np.repeat(np.broadcast_to(z, fl.shape)[i, j], k*3) for kn, z in W_.items()}, nn.reshape(-1, 3), t.spiegel)
if "nurbew" in ARG: pass
def bau():
    hirsch(); geweih()
    for t in T:      # Spielsonne brennt helles Fell, Horn und Birkenplatten weiß: dort dunkler
        if t.art == 'fell': t.ton = ({'rumpf': .80, 'schweif': .80}.get(t.name, .72)*np.array([1.02, 1, .96]) if GR else 1.18 if t.name in ('rumpf', 'schweif') else .96)
        elif t.name.startswith('geweih_'): t.ton = (np.array([.66, .62, .56]) if t.name == 'geweih_st' else np.array([.50, .47, .425])) if GR else 1 if t.name == 'geweih_st' else .84
        elif t.art == 'platte': t.ton = np.array([.42, .397, .36])*(.80 if t.name == 'stirnplatte' else 1) if GR else 1
    platten(); zaum(); sattel(); reiter(); schultern(); umhang(); kopf()
K.bau, K.waffen, K.rig, K.haende = bau, waffen, rig, haende
def fertig(NM, out):
    import reitbewegung; os.makedirs(out, exist_ok=True); r, P, F, U, W_, Nn = K.machen(out, NM, 4096); J, w = E.oben(W_); clips, L, sp, g = reitbewegung.alle(r, (P, J, w)); M = np.concatenate([c for _, c in clips]); s = 0; CL = {}
    for n, c in clips: CL[n] = (s, len(c)); s += len(c)
    json.dump(CL, open(out+'/clips.json', 'w')); json.dump(CL, open(H+f'/clips_{NM}.json', 'w'))
    with open(out+f'/{NM}.fig', 'wb') as f:
        f.write(struct.pack('<4sIII', b'FIG1', 1, len(r.names), len(M))); f.write(struct.pack('<II', len(P), len(F)))
        for a, ty in ((P*(100, -100, 100), 'f4'), (J, 'f4'), (w, 'f4'), (F, 'i4'), (U[F], 'f4'), (Nn[F]*(1, -1, 1), 'f4'), (E.fig(M), 'f4')): f.write(np.asarray(a).astype('<'+ty).tobytes())
    np.savez(H+f'/lauf_{NM}.npz', A=E.fig(L).astype('f4'), sec=len(L)/30, speed=sp); open(out+f'/{NM}.txt', 'w').write(f'{NM},{g:.3f},{P[:, 2].max():.2f}'); np.savez(out+'/netz.npz', P=P, F=F, J=J, w=w, U=U, N=Nn, M=M, L=L, CL=json.dumps(CL)); print('Gehen %.2f, Laufen %.2f' % (g, sp), len(r.names), 'Knochen')
if __name__ == '__main__': fertig('StagRider' if GR else 'Hirsch', H+('/StagRider' if GR else '/aus_hi'))
