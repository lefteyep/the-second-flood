"""Weidenwidder (EL_RootRam) nach silentwing-a-7-weidenwidder.png: lebender Widder aus Weidenholz. Körper und Beine nach den Umrissen, Ranken als Wendeln, Blätter schuppenartig gesetzt"""
import krieger; from krieger import *; import krieger as K, blatt; from scipy.interpolate import PchipInterpolator as Pc
from hof import E, pitch, yaw, roll, rot, ease, keys, nrm
GR = 'grob' in ARG; SH = '/tmp/ab/bl/7.png'; X0, Y0, CF, CB, m = 480, 655, 1004, 1405, .0063
B = K.B = Blatt(SH, CF, X0, CB, Y0, m); K.m = m; T = K.T; T.clear(); W = lambda lat, fwd, y: B.welt(lat, fwd, y); S = lambda x, lat, y: B.welt(lat, X0-np.asarray(x, float), y)
SK = 1.9; K.relief = lambda C, art, mm: blatt.relief(C, art, mm/SK)*SK; K.FEIN = .062 if GR else .0165; K.TAL = .62; K.TUCH = (.85, .92, .88) if GR else (.80, .90, .85)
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
# ---------------------------------------------------------------- Gewichte nach der Lage
def kette(v, namen, kn):
    W_ = {}
    for i, b in enumerate(namen):
        w = np.ones_like(v)
        if i > 0: w = w*sm(v, kn[i-1][0], kn[i-1][1])
        if i < len(namen)-1: w = w*(1-sm(v, kn[i][0], kn[i][1]))
        W_[b] = W_.get(b, 0)+w
    return W_
def g_rumpf(P): return kette(-(X0-P[..., 0]/m), ['hips', 'spine', 'chest', 'neck1', 'neck2', 'head'], [(-570, -500), (-450, -370), (-300, -235), (-225, -170), (-160, -112)])
def g_v(P): return kette(Y0-P[..., 2]/m, ['bladeL', 'armL', 'foreL', 'pawL', 'toesFL'], [(350, 405), (462, 508), (572, 600), (612, 632)])
def g_h(P): return kette(Y0-P[..., 2]/m, ['thighL', 'shinL', 'hockL', 'toesHL'], [(370, 430), (448, 490), (596, 622)])
# ---------------------------------------------------------------- Körper
RQ = [(712, 292, 704, 336, 14), (697, 246, 693, 386, 62), (668, 220, 660, 414, 92), (630, 206, 618, 428, 104), (570, 200, 560, 434, 104), (510, 202, 500, 436, 104), (450, 190, 440, 442, 108), (390, 164, 378, 446, 116), (330, 142, 322, 442, 120), (280, 134, 272, 428, 112), (232, 138, 232, 402, 94), (188, 152, 198, 376, 74), (152, 176, 170, 352, 56), (122, 206, 146, 326, 40)]
RUMPF = Schlauch(RQ, 2.15); XM = np.array([(a[0]+a[2])/2 for a in RQ])
VQ = [(338, 290, 452, 290, 30, 80), (336, 330, 448, 330, 36, 85), (340, 370, 440, 370, 36, 88), (344, 410, 430, 412, 34, 89), (337, 450, 424, 450, 32, 87), (334, 482, 410, 484, 28, 85), (338, 512, 394, 512, 24, 86), (344, 542, 386, 542, 20, 88), (338, 572, 386, 572, 22, 89), (326, 598, 388, 600, 29, 90), (322, 622, 388, 624, 31, 90)]
HQ = [(570, 280, 694, 280, 34, 60), (572, 320, 696, 320, 36, 64), (584, 360, 700, 358, 39, 69), (598, 398, 712, 394, 39, 73), (614, 428, 726, 422, 35, 72), (640, 456, 734, 448, 31, 69), (660, 484, 732, 482, 27, 67), (669, 512, 722, 510, 23, 68), (672, 542, 713, 542, 20, 72), (667, 572, 713, 572, 22, 76), (655, 600, 721, 600, 29, 80), (651, 622, 718, 624, 31, 81)]
VBEIN, HBEIN = Schlauch(VQ, 2.1), Schlauch(HQ, 2.1)
KQ = [(74, 176, 122, 184, 22), (46, 206, 140, 214, 46), (30, 246, 150, 252, 59), (24, 290, 152, 296, 66), (29, 332, 148, 334, 56), (42, 366, 134, 368, 39), (54, 392, 122, 396, 29), (62, 414, 118, 420, 26), (68, 432, 117, 438, 24), (78, 446, 111, 448, 16), (92, 451, 98, 452, 3)]
KOPF = Schlauch(KQ, 2.25)
MRU = dict(s=[(300, 330), (345, 300), (400, 300), (455, 300), (500, 345), (545, 425), (590, 380), (640, 310), (690, 320), (700, 380), (640, 440), (560, 420), (500, 440), (420, 440), (340, 450), (285, 420)])
MV = dict(s=[(350, 330), (380, 300), (440, 300), (470, 340), (430, 400), (430, 440), (405, 485), (392, 520), (386, 560), (393, 600), (390, 640), (320, 640), (320, 600), (336, 570), (345, 535), (332, 490), (335, 455), (345, 410)], f=[(1060, 380), (1110, 370), (1135, 400), (1120, 450), (1120, 500), (1106, 540), (1120, 590), (1128, 640), (1060, 640), (1064, 590), (1070, 540), (1056, 490), (1052, 440)], b=[(1470, 330), (1515, 330), (1522, 400), (1500, 450), (1503, 490), (1488, 540), (1500, 590), (1505, 640), (1455, 640), (1460, 590), (1462, 540), (1445, 490), (1440, 430)])
MH = dict(s=[(590, 330), (640, 320), (690, 340), (700, 390), (725, 430), (734, 465), (724, 505), (712, 540), (714, 580), (724, 605), (716, 640), (650, 640), (655, 600), (668, 575), (672, 540), (664, 490), (640, 450), (600, 415)], b=MV['b'], f=MV['f'])
def rinde(nm, P, mk, g, tal=None, dicht=.8, spiegel=True, seite=None, ka=(372, 330, 398, 380)):
    t = Teil(nm, P, mk, 'rinde', g, aussen(P) if seite is None else seite, spiegel=spiegel, dicht=dicht, schaerfe=3, beid=True, kachel=ka); t.tal = tal; T.append(t); return t
def wendel(form, u0, u1, th0, th1, r0, r1, nm, mk, g, ab=0., n=90, wob=0.):      # Ranke entlang der Oberfläche
    s = np.linspace(0, 1, n); u = u0+(u1-u0)*s; th = np.radians(th0+(th1-th0)*s+wob*np.sin(s*9+th0)); r = (r0+(r1-r0)*s)*(1+.10*np.sin(s*17+th0)); r = r*np.minimum(1, .25+6*np.minimum(s, 1-s)); p = form(u, th, ab); rinde(nm, rohr(p, r*m, 16), mk, g, dicht=.62)
def koerper():
    P = RUMPF.netz(130, 100, True); x, y = B.pix(P)[1], B.pix(P)[2]; x = X0-x; laub = np.clip(1.15-(y-230)/150, 0, 1); t = rinde('rumpf', P, MRU, g_rumpf, tal=.55+.45*laub, dicht=.55, ka=(420, 390, 470, 432))
    for i, (a, b, c, d, r) in enumerate(((3.0, 8.6, 128, 84, 15), (2.6, 8.8, 104, 122, 14), (3.4, 9.6, 150, 104, 15), (2.2, 7.8, 84, 142, 13), (4.4, 10.2, 170, 122, 13), (5.0, 8.8, 72, 112, 14), (6.6, 10.8, 118, 92, 13), (3.2, 6.6, 92, 66, 12), (4.0, 10., 140, 164, 12))): wendel(RUMPF, a, b, c, d, r, r*.8, f'ranke{i}', MRU, g_rumpf, ab=-4, wob=5)
    P = VBEIN.netz(120, 60); rinde('vbein', P, MV, g_v, tal=.35+0*P[..., 0]); P = HBEIN.netz(120, 60); rinde('hbein', P, MH, g_h, tal=.35+0*P[..., 0])
    for i, (a, b, c, d, r, q) in enumerate(((0, 9.9, 60, 330, 17, 9), (0, 9.9, 170, 420, 15, 9), (0, 9.8, 290, 20, 15, 9), (0, 9.9, 120, -150, 14, 8), (.5, 9.9, 10, -250, 13, 8), (3, 10, 210, 330, 11, 10), (4, 10, 30, 95, 10, 10), (5, 10, 300, 205, 9, 9))): wendel(VBEIN, a, b, c, d, r, q, f'vr{i}', MV, g_v, ab=.5, wob=9)
    for i, (a, b, c, d, r, q) in enumerate(((0, 10.9, 75, 340, 19, 9), (0, 10.9, 190, 440, 17, 9), (0, 10.8, 300, 40, 16, 9), (0, 10.9, 130, -130, 15, 8), (.5, 10.9, 20, -235, 14, 8), (4, 11, 215, 330, 11, 10), (5, 11, 40, 95, 10, 10), (6, 11, 300, 205, 9, 9))): wendel(HBEIN, a, b, c, d, r, q, f'hr{i}', MH, g_h, ab=.5, wob=9)
    # Hufe: zwei Klauen mit Blattrelief
    for nm, (xa, xb, l), kn in (('huf_v', (299, 384, 90), 'toesFL'), ('huf_h', (636, 713, 81), 'toesHL')):
        for sd in (1, -1):
            v = np.array([0, .10, .35, .65, .92, .97, 1, 1])[:, None]; a = np.linspace(-np.pi, np.pi, 56); c, s = np.cos(a), np.sin(a); y = 604+51*v; vorn = xa+26*(1-v)**1.3; hint = xb-2*(1-v); br = np.interp(v, [0, .3, .9, 1], [12.5, 16, 18.5, 18]); k = np.array([.55, .9, 1, 1, 1, .98, .9, .03])[:, None]; cc = np.sign(c)*np.abs(c)**.85; ss = np.sign(s)*np.abs(s)**.8; P = S((vorn+hint)/2-(hint-vorn)/2*cc*k, l+sd*18.2+br*ss*k*(1-.42*np.clip(cc, 0, 1)**2.2), y)
            hs = dict(huf_v=[(303, 650), (318, 618), (335, 605), (360, 612), (374, 632), (380, 650)], huf_h=[(640, 648), (655, 616), (668, 606), (690, 615), (703, 632), (708, 648)])[nm]; T.append(Teil(f'{nm}{sd}', P, dict(s=hs, f=[(1066, 645), (1070, 620), (1085, 606), (1104, 606), (1122, 622), (1127, 645)], b=[(1458, 645), (1464, 615), (1484, 606), (1505, 615), (1520, 645)]) if nm == 'huf_v' else dict(s=hs, f=[(1066, 645), (1070, 620), (1085, 606), (1104, 606), (1122, 622), (1127, 645)]), 'platte', fest(kn), aussen(P), dicht=.75, beid=True)); T[-1].deckel = .66
def kopf():
    KS = [(60, 330), (80, 330), (130, 290), (150, 310), (140, 350), (122, 380), (112, 440), (95, 449), (72, 436), (62, 410), (55, 380)]; KF = [(948, 300), (960, 330), (965, 360), (980, 400), (984, 430), (1004, 448), (1024, 430), (1028, 400), (1043, 360), (1050, 330), (1062, 300), (1040, 340), (1004, 384), (968, 340)]
    P = KOPF.netz(110, 90, True); P = np.concatenate([P[:1].mean(1, keepdims=True)*[1, 0, 1]+(P[:1]-P[:1].mean(1, keepdims=True)*[1, 0, 1])*q_+[0, 0, .05*(1-q_)] for q_ in (.03, .45, .8)]+[P, P[-1:]*.05+P[-1:].mean(1, keepdims=True)*[.95, 0, .95]]); rinde('kopf', P, dict(s=KS, f=KF), fest('head'), dicht=1.5, ka=(100, 345, 125, 380))
    # Stirnschild
    uu = np.linspace(.15, 5.9, 90); hw = np.interp(uu, [.15, .6, 1, 1.6, 2.2, 3, 3.6, 4.3, 5.1, 5.6, 5.9], [2, 24, 38, 51, 56, 54, 47, 35, 18, 8, .6]); q = KOPF.f(uu); A = np.arcsin(np.clip(hw/(q[:, 4]+5), 0, .999)**(2.25/2)); w = np.linspace(-1, 1, 70); P = KOPF(uu[:, None], A[:, None]*w, 5+3.5*(1-w*w)); n = normal(P); sg = 1 if n[..., 0].mean() > 0 else -1; n = n*sg; P2 = np.concatenate([P[:, :1]-n[:, :1]*.035, P, P[:, -1:]-n[:, -1:]*.035], 1)
    sf = [(1004, 174), (1035, 198), (1058, 235), (1056, 280), (1040, 330), (1020, 362), (1004, 382), (988, 362), (968, 330), (952, 280), (950, 235), (973, 198)]; T.append(Teil('schild', P2, dict(f=sf, s=[(76, 188), (92, 215), (94, 250), (84, 290), (66, 325), (54, 350), (48, 382), (36, 345), (24, 300), (24, 260), (40, 215)]), 'platte', fest('head'), sg, spiegel=False, dicht=1.5, schaerfe=3, beid=True)); T[-1].ton = 1
    rand(np.concatenate([P[0], P[1:, -1], P[::-1, 0][1:]]), 'schildrand', 'head', 2.6, False)
    # Augen: weißes Leuchten unter der Schildkante
    r = 6.; th = np.linspace(.02, np.pi-.02, 20)[:, None]; ph = np.linspace(-np.pi, np.pi, 28); E_ = KOPF(4.42, math.radians(61)); c0 = np.array([X0-E_[0]/m, E_[1]/m-3.2, 655-E_[2]/m]); P = S(c0[0]+r*1.6*np.sin(th)*np.cos(ph), c0[1]+r*np.cos(th)*1.15, c0[2]-.35*r*1.6*np.sin(th)*np.cos(ph)+r*.72*np.sin(th)*np.sin(ph)); t = Teil('auge', P, {}, 'auge', fest('head'), aussen(P), farbe=(.93, .97, 1.), dicht=1.); t.leuchten = .85; T.append(t)
    for sg in (1, -1): a_ = np.linspace(0, 1, 30); rinde(f'lid{sg}', rohr(KOPF(4.42-sg*.20*np.sin(np.pi*a_)-.30*(a_-.5), np.radians(42+38*a_), .5), (1.2+(4.2 if sg > 0 else 2.6)*np.sin(np.pi*a_))*m, 10), dict(s=KS), fest('head'), dicht=.8, ka=(100, 345, 125, 380))
HP = [((96, 266), 40, 38), ((114, 232), 66, 39), ((148, 208), 90, 36.5), ((190, 203), 113, 33.5), ((232, 214), 138, 31.5), ((262, 242), 160, 29), ((275, 280), 176, 25.5), ((270, 318), 183, 21.5), ((250, 350), 181, 17), ((219, 375), 170, 12.5), ((184, 395), 154, 8.2), ((158, 415), 141, 4.6), ((143, 433), 131, .5)]
def horn():
    h = np.array([(x, l, y, r) for (x, y), l, r in HP], float); k = kurve(h[:, :3], 150); s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h[:, :3], axis=0), axis=1))]; r = Pc(s0/s0[-1], h[:, 3])(np.linspace(0, 1, 150)); P = rohr(S(k[:, 0], k[:, 1], k[:, 2]), r*m, 48); c = P.mean(1, keepdims=True)
    ms = [(100, 290), (96, 215), (130, 185), (190, 172), (245, 185), (285, 225), (299, 275), (292, 330), (262, 367), (215, 390), (170, 412), (143, 433), (170, 392), (215, 358), (243, 335), (252, 300), (244, 265), (215, 243), (180, 240), (140, 262)]; mf = [(1040, 260), (1050, 205), (1085, 170), (1120, 172), (1155, 200), (1185, 245), (1197, 300), (1190, 350), (1165, 380), (1133, 407), (1160, 365), (1172, 330), (1168, 280), (1140, 240), (1105, 238), (1072, 262)]
    T.append(Teil('horn', P, dict(s=ms, f=mf, b=[(1480, 115), (1530, 130), (1560, 185), (1566, 230), (1550, 270), (1530, 285), (1545, 230), (1530, 180), (1490, 135)]), 'platte', fest('head'), aussen(P), dicht=1.0, schaerfe=2.5, beid=True))
    # Malerei um das Horn gewickelt statt seitlich durchprojiziert: oben und unten keine Schlieren
    mi = c[:, 0]; ta = np.gradient(mi, axis=0); ta /= np.linalg.norm(ta, axis=1, keepdims=True); q = np.stack([X0-mi[:, 0]/m, Y0-mi[:, 2]/m], 1); t2 = np.gradient(q, axis=0); t2 /= np.linalg.norm(t2, axis=1, keepdims=True); n2 = np.stack([-t2[:, 1], t2[:, 0]], 1); n3 = np.stack([-n2[:, 0], 0*n2[:, 0], -n2[:, 1]], 1); n3 -= ta*(n3*ta).sum(1, keepdims=True); n3 /= np.linalg.norm(n3, axis=1, keepdims=True)
    o = P-c; w_ = 2/np.pi*np.arcsin(np.clip((o*n3[:, None]).sum(-1)/np.maximum(np.linalg.norm(o, axis=-1), 1e-9), -1, 1)); i_ = np.arange(150); i_ = np.where(i_ < 34, 68-i_, i_); PX = q[i_][:, None]+n2[i_][:, None]*(w_*r[i_][:, None]*.90)[..., None]; T[-1].eigen = (ms, lambda P_: (PX[..., 0], PX[..., 1]))
    v = np.linspace(-np.pi, np.pi, 48)
    for j, a in enumerate((-.9, .9, 2.6)): i = int((a+np.pi)/(2*np.pi)*47); rand(P[:-4, i], f'hornrippe{j}', 'head', 2.0, farbe=(.76, .73, .69))
# ---------------------------------------------------------------- Decke
def flanke(x, y):      # seitlicher Abstand der Rumpfoberfläche an Bildpunkt x, y (obere Hälfte bis zur breitesten Stelle)
    q = RUMPF.f(np.interp(x, XM[::-1], np.arange(len(RQ))[::-1])); cy, dy, w = (q[..., 1]+q[..., 3])/2, (q[..., 3]-q[..., 1])/2, q[..., 4]; return w, cy, dy
def ruecken(c):      # am Rückgrat schlichter Samt statt gestauchter Stickerei
    h, w = c.shape[:2]; k = np.clip(1.25-np.linspace(0, 1, h)/.10, 0, 1)[:, None, None]; g = np.median(c.reshape(-1, 3)[c.reshape(-1, 3).mean(1) < .30], 0); q = np.clip((.40-c.mean(-1, keepdims=True))/.08, 0, 1)*.8; c = c*(1-q)+g*q; return c*(1-k)+g*(.92+.16*cv2.GaussianBlur(np.random.default_rng(3).normal(size=(h, w)).astype('f4'), (0, 0), 6)[..., None]*3)*k
def decke():
    i = np.linspace(0, 1, 110); xo = 414+208*i; xu = 456+204*i; bx, bu = 414+176*i, 456+180*i; yu = np.interp(i, [0, .46, 1], [286, 427, 322]); by = np.interp(i, [0, .48, 1], [286, 427, 301]); g = []
    a = np.linspace(0, 1, 90)
    for q in range(len(i)):      # jede Spalte läuft über den Rumpf hinab, gleich lange Schritte
        t = np.linspace(0, 1, 500); w, cy, dy = flanke(xo[q]+(xu[q]-xo[q])*t, 0*t); ob = 15-9*sm(xo[q]+(xu[q]-xo[q])*t, 540, 640); yo = cy-dy-ob; y = yo+(yu[q]-yo)*t; k = np.clip((cy-y)/(dy+ob), 0, 1); la = (w+15)*(1-k**2.15)**(1/2.15); la[0] = 0; la = np.maximum.accumulate(la)+4*np.clip((y-cy)/80, 0, 1); p = np.stack([xo[q]+(xu[q]-xo[q])*t, la, y], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; g.append(np.stack([np.interp(a, s/s[-1], p[:, j]) for j in range(3)], -1))
    Q = np.array(g).transpose(1, 0, 2); fa = 2.6*np.sin(i*23+.7)*sm(a, .25, 1)[:, None]; Q[..., 1] += fa*np.clip(np.minimum(i, 1-i)*9, 0, 1); P = S(Q[..., 0], Q[..., 1], Q[..., 2]); n = normal(P); sg = 1 if n[..., 1].mean() > 0 else -1
    yo_ = np.interp(bx, [414, 440, 480, 520, 560, 590], [166, 180, 193, 195, 190, 190]); py = yo_+(by-yo_)*a[:, None]; px = bx+(bu-bx)*a[:, None]
    t = Teil('decke', P, {}, 'stoff', g_decke, sg, dicht=1.0, tief=1); t.eigen = ([(420, 168), (450, 183), (500, 194), (560, 189), (592, 191), (612, 220), (625, 260), (636, 300), (590, 362), (541, 428), (500, 368), (456, 302), (458, 270), (440, 215)], lambda P_: (px, py)); t.nach = ruecken; T.append(t); T.append(Teil('deckefutter', P-(n*sg)*.022, {}, 'futter', g_decke, -sg, farbe=(.10, .13, .115), dicht=.2))
    rand(np.concatenate([P[:, 0], P[-1, 1:], P[::-1, -1][1:]]), 'deckesaum', g_dl, 2.2)
def g_decke(P):
    W_ = g_rumpf(P); y = Y0-P[..., 2]/m; k = sm(y, 300, 420)*.7; W_ = {a: b*(1-k) for a, b in W_.items()}; W_['flapL'] = k; return W_
def g_dl(P): return {a: np.repeat(b.mean(1, keepdims=True), P.shape[1], 1) for a, b in g_decke(P).items()}
# ---------------------------------------------------------------- Blätter
BL = [((344, 204), (378, 322), 17.5, 0), ((279, 140), (352, 196), 11.5, -3), ((636, 304), (710, 391), 13.5, 2), ((311, 166), (334, 262), 13, 0)]
prof = lambda t: np.sin(np.pi*np.clip(t, 0, 1)**.80)**.72*(1-.25*t)
def blattbild(i):
    """geschnitztes Blatt: Mittelrippe, Seitenadern, erhabener Rand, Holzfaser; Töne aus dem Gemälde"""
    def f(h, w):
        rn = np.random.default_rng(40+i); t = np.linspace(0, 1, h)[:, None]; u = np.linspace(-1, 1, w)[None]; a = np.abs(u); br = np.maximum(prof(np.clip(t, .03, .995)), .04); lin = lambda x, b: np.exp(-(x/b)**2); mi = .03*np.sin(3.1*t+i)
        z = np.full((h, w), .655)-.10*(a-.15)**2; rip = np.abs(u-mi)*br; H_ = .30*lin(rip, .045)-.26*lin(rip-.095, .035)
        for sd in (-1, 1):
            q = np.clip((u-mi)*sd, 0, 1); ph = t*7.2-(.95+.12*rn.normal())*q**.8*1.25+rn.uniform(0, 1); ab = (ph-np.round(ph)); nr = np.round(ph).astype(int)+9; st = rn.uniform(.55, 1.15, 40)[nr]; m_ = ((u-mi)*sd > 0)*np.clip((q*br-.07)/.08, 0, 1)*np.clip((.97-q)/.1, 0, 1); H_ = H_+m_*st*(.17*lin(ab, .10)-.26*lin(ab-.17, .085)-.10*lin(ab+.16, .08))
        H_ = H_-.24*lin((1-a)*br-.13, .045)+.20*np.clip(1-(1-a)*br/.085, 0, 1); fa = cv2.GaussianBlur(rn.normal(size=(h, w)).astype('f4'), (0, 0), sigmaX=max(.8, w/170), sigmaY=h/16); fa /= fa.std(); H_ = H_+.035*fa; gr = cv2.GaussianBlur(rn.normal(size=(h, w)).astype('f4'), (0, 0), w/7); gr /= gr.std()
        L_ = np.clip(z+H_*.62+.022*gr, .10, .86)[..., None]; k = np.clip((L_-.18)/.45, 0, 1); return (L_*(np.array([1.16, .97, .80])*(1-k)+np.array([1.045, 1.0, .945])*k)).astype('f4')
    return f
def vorlagen():
    t = np.linspace(0, 1, 60)[:, None]; w = np.linspace(-1, 1, 40)
    for i in range(5):
        P = np.stack([-.75*t*np.ones(40)-.35*i+1.2, .13*w*np.ones((60, 1)), .9+0*t*w], -1)*[1, 1, 1]; te = Teil(f'blatt{i}', P, {}, 'holz', fest('chest'), 1 if normal(P)[..., 2].mean() > 0 else -1, spiegel=False, dicht=1.5 if i < 4 else .5); te.bild = blattbild(i); te.nurbild = 1; te.tal = np.clip(1-t*1.7, 0, 1)**1.3*np.ones(40)*.85; te.ton = LT if i < 4 else LT*np.array([.92, 1.16, .50]); T.append(te)
LT = np.array([1., 1., 1.])
class Laub(list):
    def dazu(s, x, l, y, d, n, L, b, art, g): s.append((np.array([x, l, y], float), d, n, L, b, art, g))
def rumpfpunkt(x, th): u = np.clip(np.interp(x, XM[::-1], np.arange(len(RQ))[::-1]), .02, len(RQ)-1.05); P = RUMPF(u, th); e = .02; du = RUMPF(u+e, th)-P; dt = RUMPF(u, th+.01)-P; n = np.cross(du, dt); n /= np.linalg.norm(n); c = RUMPF(u, 0.)*.5+RUMPF(u, np.pi)*.5; n = n if (n*(P-c)).sum() > 0 else -n; return P, n
def laub():      # (Ansatz, Richtung, Normale, Länge, Breite, Vorlage)
    rn = np.random.default_rng(11); O = []
    def reihe(xs, ths, lf, bf, wf, jx=6, lw=1., dr=0.): 
        for r, x in enumerate(xs):
            for th in np.radians(ths(r, x)):
                th = abs(th+rn.normal(0, .035)); P, n = rumpfpunkt(x+rn.normal(0, jx), th); f = math.radians(wf(x, math.degrees(th))+rn.normal(0, 6)); d = V(-math.cos(f), .0, -math.sin(f)); out = V(0, math.sin(min(th, 1.5))*.25, 0); d = d+out; d = d-n*(d@n); d /= np.linalg.norm(d); O.append((P, d, n, lf(x, th)*m*rn.uniform(.88, 1.14), bf*m*rn.uniform(.88, 1.12), rn.integers(0, 4), lw*rn.uniform(.8, 1.25)*(1.1 if 345 < x < 500 else 1), dr*(.3 if 345 < x < 500 else 1)))
    # Mähne und Schultern: vom Decke-Rand nach vorn, vordere Reihen über den hinteren
    reihe(np.arange(398, 100, -23), lambda r, x: np.arange(6 if r % 2 else 15, np.interp(x, [110, 200, 260, 330, 390], [70, 74, 84, 90, 86]), np.interp(x, [120, 220, 390], [26, 19, 18])), lambda x, th: np.interp(x, [130, 200, 280, 390], [70, 98, 128, 150]), 19.5, lambda x, th: np.interp(th, [0, 25, 50, 80], [8, 34, 54, 72]), dr=.10, lw=.38)
    # Kruppe
    reihe(np.arange(706, 622, -17), lambda r, x: np.arange(5 if r % 2 else 14, 92, 17), lambda x, th: np.interp(x, [625, 700], [84, 100]), 18, lambda x, th: np.interp(th, [0, 25, 50, 90], [44, 50, 58, 68]), lw=.4, dr=.40)
    # Hängende Blätter vor der Schulter
    for x, y, l, L in ((318, 262, 112, 118), (352, 268, 120, 112), (408, 262, 116, 128), (300, 236, 108, 112), (378, 262, 121, 104), (430, 276, 113, 98), (640, 300, 104, 104), (664, 305, 96, 92), (616, 312, 106, 84)): O.append((S(x, l, y), nrm(V(-.16+rn.normal(0, .05), .03, -1)), V(0, 1, 0.), L*m*1.1, 20*m, rn.integers(0, 4), .5, 0.))
    # aufgestellter Kamm
    for x in np.arange(150, 372, 17): O.append((*[z*[1, 0, 1] for z in rumpfpunkt(x, .0)], 0, 0, 0, 0)) if False else None
    for j, x in enumerate(np.arange(132, 384, 16)):
        P, n = rumpfpunkt(x, .10); f = math.radians(np.interp(x, [132, 200, 300, 380], [-34, -22, -8, 4])); s = (-1)**j; d = nrm(V(-math.cos(f), .10*s, -math.sin(f))); nn = nrm(V(-d[2]*-1, .5*s, -d[0]) if False else np.cross(d, V(0, 1, 0))*-1+V(0, .55*s, 0)); nn = nn if nn[2] > 0 else -nn; O.append((P*[1, 0, 1]+V(0, .03*s, -.03), d, nrm(nn-d*(nn@d)), np.interp(x, [112, 260, 380], [70, 112, 100])*m, 17*m, rn.integers(0, 4), .35, .12))
    return O
def baerte():      # hängende Weidenzweige: Linien aus Punkten mit Gewicht
    rn = np.random.default_rng(4); Z = []
    for j in range(14 if GR else 20):      # an den Halsseiten zwischen den Blättern, von oben sichtbar
        x = rn.uniform(150, 330); th = math.radians(rn.uniform(38, 70)); P, n = rumpfpunkt(x, th); L = rn.uniform(.8, 1.2)*150*m; s = np.linspace(0, 1, 14)[:, None]; P2 = np.concatenate([rumpfpunkt(x+22*q_, th+(math.radians(112)-th)*q_)[0][None]+rumpfpunkt(x+22*q_, th+(math.radians(112)-th)*q_)[1][None]*.15 for q_ in s[:, 0]]); Z.append((P2+V(0, 0, 0), 'bartL', .16, 1.))
    for j in range(20 if GR else 32):      # Bart unter Kopf und Horn
        x = rn.uniform(138, 300); th = math.radians(rn.uniform(96, 150) if rn.random() < .6 else rn.uniform(60, 96)); P, n = rumpfpunkt(x, th); L = rn.uniform(.55, 1.05)*np.interp(x, [138, 220, 300], [70, 112, 100])*m; s = np.linspace(0, 1, 12)[:, None]; q = P+n*.02+np.array([0, 0, -1.])*L*s+n*[1, 1, 0]*(.16*np.sin(np.pi*s*.55))*np.interp(x, [138, 300], [.6, 1.])+V(rn.normal(0, .05), rn.normal(0, .03), 0)*s**2; Z.append((q, 'bartL', .15, 1.))
    for j in range(12 if GR else 24):      # Schweif
        l = rn.uniform(0, 26); L = rn.uniform(.75, 1.1)*165*m; s = np.linspace(0, 1, 16)[:, None]; q = S(700+0*s[:, 0], l*.6+0*s[:, 0], 250+rn.uniform(-8, 40)+0*s[:, 0])+np.concatenate([-(34*m)*np.sin(np.pi*np.clip(s*.62, 0, 1))-.03*s, (l*m*.55)*s, -L*s**1.15], 1); Z.append((q, 'tail', .16, 1.))
    return Z
def nadeln(Z):      # Blättchen an den Zweigen
    rn = np.random.default_rng(9); O = []
    for q, k, L, _ in Z:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; st = .10 if GR else .052
        for i, z in enumerate(np.arange(.02, s[-1], st)):
            p = np.array([np.interp(z, s, q[:, a]) for a in range(3)]); t = np.array([np.interp(min(z+.05, s[-1]), s, q[:, a])-np.interp(max(z-.05, 0), s, q[:, a]) for a in range(3)]); t = nrm(t); w = rn.uniform(0, 6.28); r = V(math.cos(w), math.sin(w), 0); d = nrm(t+r*.42); n = nrm(np.cross(d, V(-r[1], r[0], .2))); O.append((p, d, n, L*rn.uniform(.8, 1.5)*(1.25 if GR else 1), .0185*(1.7 if GR else 1), 4, .3, k, z/s[-1]))
    return O
def gitterblatt(liste, a, b):
    """alle Blätter auf einmal: Ober- und Unterseite, Mittelrippe erhaben, zur Spitze hin gebogen"""
    R0, d, n = (np.array([o[i] for o in liste]) for i in range(3)); L, br, li = (np.array([o[i] for o in liste], float)[:, None, None] for i in (3, 4, 6)); q = np.cross(n, d); t = np.linspace(0, 1, a)[None, :, None]; w = np.linspace(-1, 1, b)[None, None, :]; x = br*prof(np.clip(t, .03, 1))*w*np.where(t > .985, 0, 1); z = L*li*(.34*t-.24*t*t)+.016-br*.42*w*w*np.sin(np.pi*t); dick = .010*(1-w*w)+.0005
    dr = np.array([o[7] if not isinstance(o[7], str) else 0. for o in liste])[:, None, None]; f = lambda z_: R0[:, None, None]+V(0, 0, -1.)*(L*dr*t*t)[..., None]+d[:, None, None]*(L*t)[..., None]+q[:, None, None]*x[..., None]+n[:, None, None]*z_[..., None]
    oben = f(z+0*x); unten = f(z+0*x-dick); du = np.gradient(oben, axis=2); dt = np.gradient(oben, axis=1); no = np.cross(dt, du); no /= np.maximum(np.linalg.norm(no, axis=-1, keepdims=True), 1e-12); s = np.sign((no*n[:, None, None]).sum((1, 2, 3)))[:, None, None, None]; no = no*s; return oben, unten, no
def gruen(dazu, xy, C, O, N):
    pos, LA = K.LAGE
    def setze(liste, a, b, gf):
        ob, un, no = gitterblatt(liste, a, b); M_ = len(liste); f = E.gitter(a, b); g = np.cross(ob.reshape(M_, -1, 3)[0][f[:, 1]]-ob.reshape(M_, -1, 3)[0][f[:, 0]], ob.reshape(M_, -1, 3)[0][f[:, 2]]-ob.reshape(M_, -1, 3)[0][f[:, 0]]); f = f if (g*no.reshape(M_, -1, 3)[0][f[:, 0]]).sum() > 0 else f[:, ::-1]
        ar = np.array([int(o[5]) for o in liste]); x, y, w, h = (np.array([(pos[f'blatt{k}'][0], pos[f'blatt{k}'][1], LA[f'blatt{k}'][1], LA[f'blatt{k}'][0])[j] for k in ar], float)[:, None, None] for j in range(4)); gu, gv = np.meshgrid(np.linspace(.02, .98, b), np.linspace(0, 1, a)); uv = np.stack([(x+.5+gu*(w-1))/N, (y+.5+gv*(h-1))/N], -1); W_ = gf(ob, liste); F = (f[None]+np.arange(M_)[:, None, None]*a*b).reshape(-1, 3)
        for P_, n_, F_ in ((ob, no, F), (un, -no, F[:, ::-1])): dazu(P_.reshape(-1, 3), F_, uv.reshape(-1, 2), {k: np.broadcast_to(v, P_.shape[:3]).ravel() for k, v in W_.items()}, n_.reshape(-1, 3), True)
    def g1_(P, l): q = np.array([o[0] for o in l])[:, None, None]*.75+P[:, -1:, :1]*.25; return {k: v*np.ones(P.shape[1:3]) for k, v in g_rumpf(q).items()}
    def g2_(P, l):
        q = np.array([o[0] for o in l]); W_ = g_rumpf(q); fr = np.array([o[8] for o in l]); ba = np.array([o[7] == 'bartL' for o in l]); k = np.where(ba, sm(fr, .0, .5), 0); s = sm(fr, .30, .75); W_ = {a: np.where(ba, b*(1-k), 0) for a, b in W_.items()}; W_['bartL'] = k; W_['tail1'] = np.where(ba, 0, 1-s); W_['tail2'] = np.where(ba, 0, s); return {a: b[:, None, None]*np.ones(P.shape[1:3]) for a, b in W_.items()}
    setze(laub(), 8 if GR else 40, 5 if GR else 15, g1_); setze(nadeln(baerte()), 4 if GR else 9, 3 if GR else 5, g2_)
# ---------------------------------------------------------------- Knochen
NA = 'root hips spine chest head bladeL armL foreL pawL thighL shinL hockL bladeR armR foreR pawR thighR shinR hockR neck1 neck2 toesFL toesFR toesHL toesHR tail1 tail2 flapL flapR'.split()
def rig():
    import masse_h; from masse import PAR; H_ = masse_h.drehpunkte('ram'); r = {n: (PAR.get(n, 'root') if n != 'root' else None, H_[n]) for n in NA}; r['bartL'] = ('neck1', S(215, 60, 350)); r['bartR'] = ('neck1', S(215, -60, 350)); return Rig(r)
def rand(p, name, kn, r, sp=True, farbe=(.80, .775, .735)):
    P = rohr(kurve(p, max(60, len(p)//2)), r*m*(1.25 if GR else 1), 12); T.append(Teil(name, P, {}, 'silber', fest(kn) if isinstance(kn, str) else kn, aussen(P), spiegel=sp, farbe=farbe, dicht=.4))
def bau():
    koerper(); kopf(); horn(); decke(); vorlagen()
    if GR:      # Töne für die Spielsonne
        for t in T:
            f = {'platte': .66, 'rinde': .86, 'holz': .57, 'silber': .62, 'stoff': .80}.get(t.art, 1); t.ton = np.asarray(getattr(t, 'ton', 1))*f*(np.array([1.025, .985, .925]) if t.art == 'holz' else 1)
K.bau, K.waffen, K.rig, K.haende = bau, lambda: None, rig, gruen
def fertig(NM, out):
    import widderbewegung; os.makedirs(out, exist_ok=True); r, P, F, U, W_, Nn = K.machen(out, NM, 4096); J, w = E.oben(W_); clips, L, sp, g = widderbewegung.alle(r, (P, J, w)); M = np.concatenate([c for _, c in clips]); s = 0; CL = {}
    for n, c in clips: CL[n] = (s, len(c)); s += len(c)
    json.dump(CL, open(out+'/clips.json', 'w')); json.dump(CL, open(H+f'/clips_{NM}.json', 'w'))
    with open(out+f'/{NM}.fig', 'wb') as f:
        f.write(struct.pack('<4sIII', b'FIG1', 1, len(r.names), len(M))); f.write(struct.pack('<II', len(P), len(F)))
        for a, ty in ((P*(100, -100, 100), 'f4'), (J, 'f4'), (w, 'f4'), (F, 'i4'), (U[F], 'f4'), (Nn[F]*(1, -1, 1), 'f4'), (E.fig(M), 'f4')): f.write(np.asarray(a).astype('<'+ty).tobytes())
    np.savez(H+f'/lauf_{NM}.npz', A=E.fig(L).astype('f4'), sec=len(L)/30, speed=sp); open(out+f'/{NM}.txt', 'w').write(f'{NM},{g:.3f},{P[:, 2].max():.2f}'); np.savez(out+'/netz.npz', P=P, F=F, J=J, w=w, U=U, N=Nn, M=M, L=L, CL=json.dumps(CL)); print('Gehen %.2f, Laufen %.2f' % (g, sp), len(r.names), 'Knochen')
if __name__ == '__main__': fertig('RootRam' if GR else 'Widder', H+('/RootRam' if GR else '/aus_wi'))
