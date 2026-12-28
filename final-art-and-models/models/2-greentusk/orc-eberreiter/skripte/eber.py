"""Greentusk boar rider after bilder/v3/orcs-eberreiter-v4-modellblatt.png. u, v = pixels of the side view (faces left), y = pixels to the animal's left"""
from bau import *; import wolf as Wm, pickle; from blattwerk import *; from tuch import old_iron
RN = ['rhip', 'rspine', 'rchest', 'rhead', 'rjaw', 'rarmL', 'rforeL', 'rhandL', 'rarmR', 'rforeR', 'rhandR', 'spear', 'rcape']
NAMES = Wm.NAMES+RN; S = Sheet(.0042, 370, 845); K = S.k; KIND = 'eber'; HEAD = None; VOX = .0085; WID = .055; NB = 200000; COVER = ('plate', 'cloth', 'rein')
VIEW = dict(c=(0, 0, 1.75), w=5.75, h=(.75, 0, 1.95), hw=2.6, d=12)
BL = Blatt('/mnt/project-files/footmen/bilder/v3/orcs-eberreiter-v4-modellblatt.png', S, 892, 1342, (703, 1120, 1530))
_h, _s, _v = BL.H, BL.Sa, BL.V; b_ = BL.b
rot = ((_h < 16) | (_h > 345)) & (_s > .42) & (_v > .16); rot = b_(rot) > .55; green = (_h > 40) & (_h < 115) & (_s > .16) & (_v > .07); green = b_(green, 7) > .5
BL.klasse('tuch', rot); BL.klasse('haut', green & (BL.yy < 545), 1)
hell = (_h > 25) & (_h < 50) & (_s > .15) & (_v > .52); BL.klasse('horn', b_(hell) > .6)
_x, _y = BL.xx.astype(float), BL.yy.astype(float)
PS = [(70, 575), (84, 556), (101, 516), (143, 446), (182, 424), (243, 404), (288, 394), (399, 400), (425, 430), (440, 463), (410, 460), (393, 491), (371, 477), (313, 483), (318, 470), (300, 462), (277, 480), (254, 472), (232, 488), (205, 476), (185, 480), (199, 510), (172, 508), (149, 518), (121, 544), (98, 548)]
PF = [(893, 300), (935, 391), (955, 440), (985, 462), (977, 480), (949, 486), (954, 516), (936, 512), (921, 516), (922, 540), (912, 552), (893, 562), (874, 552), (864, 540), (865, 516), (850, 512), (832, 516), (837, 486), (809, 480), (801, 462), (831, 440), (851, 391)]
eis = (poly(PS, _x, _y) > 3) & (_x < 703) & (_y > 395) & (_s < .2) & ~((_x > 255) & (_x < 335) & (_y < 485)) | (poly(PF, _x, _y) > 3) & (_x > 703) & (_x < 1120) & (_y > 395) & (_s < .2); BL.klasse('eisen', eis, 0)
grau = (BL.V < .46) & ~rot & ~green & (_y > 395) & ~cv2.dilate(BL.k['eisen'].astype(np.uint8), np.ones((7, 7))).astype(bool) & (_y < 805); kett = b_((_s < .13) & (_v < .75), 5) > .75; kett = cv2.dilate(kett.astype(np.uint8), np.ones((5, 5))) > 0
BL.klasse('fell', grau & ~kett & (b_(_s) > .10) & ~((_x < 230) & (_y > 545) & (_y < 700)) & ~((_x > 700) & (_x < 1120) & (_y < 720) & (np.abs(_x-892) < 100)))
kopf = (((_x < 230) & (_y > 535)) | ((_x > 780) & (_x < 1005) & (_y > 520))) & (_y < 725) & ~kett & (_s > .14) & ~(b_(hell, 7) > .2); BL.klasse('kopf', kopf, 0); BL.klasse('huf', (_y > 806) & (_s > .1) & (_v > .1), 1)
MASS = dict(hips=(600, 470), spine=(480, 460), chest=(365, 465), neck1=(290, 485), neck2=(250, 510), head=(215, 540), nose=(45, 665), blade=(330, 440), arm=(322, 560), fore=(335, 655), paw=(292, 768), toesF=(286, 825), thigh=(605, 545), shin=(590, 655), hock=(650, 742), toesH=(630, 825), tail=(690, 505))
LATERAL = dict(wf=104*K, wh=100*K, swing=12, girth=.62, rump=.52, skull=.36, taillen=.9, limb=.2, neckr=.45, ear=.2)
def koerper():
    P = []
    def A(rows, j, k=16, flat=(1, 1, 1), op='+'): a = np.array(rows, float); P.append(Part(S(a[:, [0, 1, 3]]), a[:, 2]*K, j, flat, k*K, op)); return P[-1]
    A([(325, 540, 146, 0), (450, 540, 143, 0)], ['chest', 'spine'], 24, (1, .95, 1)); A([(450, 540, 143, 0), (560, 532, 134, 0), (592, 530, 114, 0)], ['spine', 'hips', 'hips'], 24, (1, 1., 1)); A([(330, 470, 90, 0), (400, 460, 84, 0)], 'chest', 40)
    A([(262, 550, 128, 0), (225, 562, 114, 0)], ['neck1', 'neck2'], 30, (1, .92, 1)); A([(188, 585, 86, 0), (165, 600, 76, 0)], 'head', 24, (1, 1.08, 1)); A([(120, 622, 57, 0), (88, 648, 42, 0), (64, 663, 33, 0)], 'head', 22, (1, 1.05, 1)); A([(108, 590, 42, 0), (74, 625, 32, 0)], 'head', 20)
    A([(190, 640, 54, 52), (150, 655, 44, 40)], 'head', 24); A([(170, 690, 42, 0), (110, 700, 30, 0), (78, 698, 22, 0)], 'jaw', 14, (1, 1.35, 1))
    A([(150, 542, 17, 80), (122, 555, 17, 64), (98, 572, 14, 34)], 'head', 7); A([(150, 592, 13, 76), (118, 600, 12, 60)], 'head', 10)      # heavy brows and the fold under the eye
    P.append(Part(S([(118, 574, 62), (126, 572, 70)]), np.array([9, 8])*K, 'head', (1.1, 1, .62), 4*K, '-')); A([(136, 565, 6, 74), (122, 563, 6.5, 71), (108, 570, 5.5, 60)], 'head', 3); A([(136, 583, 5, 74), (121, 585, 5.5, 69), (108, 580, 5, 60)], 'head', 3)
    A([(54, 673, 34, 0), (39, 674, 32, 0)], 'head', 8, (.70, 1.12, 1.0)); A([(33-17*np.sin(q), 676-31*np.sin(q), 9.5, 38*np.cos(q)) for q in np.linspace(-np.pi/2, np.pi/2, 9)], 'head', 7)
    P.append(Part(S([(16, 681, 15), (38, 670, 18)]), np.array([8, 6.5])*K, 'head', (1, .8, 1.25), 3*K, '-')); P.append(Part(S([(0, 638, 0), (14, 655, 0)]), np.array([5, 4])*K, 'head', (1, .5, 1), 4*K, '-'))
    for i, u in enumerate((62, 74, 87, 100)): P.append(Part(S([(u-14, 628-i*9, 0), (u-6, 637-i*9, 24), (u+4, 655-i*7, 40)]), np.array([3.4, 3.2, 2])*K, 'head', (1, 1, 1), 4*K, '-'))      # wrinkles of the bridge
    A([(100, 655, 27, 52), (122, 652, 32, 48)], 'head', 12)      # swelling at the tusk
    A([(330, 480, 68, 70), (325, 555, 78, 84), (330, 620, 62, 96)], ['bladeL', 'bladeL', 'armL'], 24); A([(328, 615, 62, 96), (318, 700, 45, 104)], ['armL', 'foreL'], 18); A([(318, 700, 45, 104), (296, 768, 35, 105)], 'foreL', 14); A([(296, 768, 35, 105), (290, 798, 33, 105)], 'pawL', 10)
    A([(590, 535, 96, 58), (598, 610, 78, 84), (596, 655, 58, 96)], ['hips', 'thighL', 'thighL'], 24); A([(596, 655, 58, 96), (644, 735, 38, 100)], 'shinL', 16); A([(644, 735, 38, 100), (636, 798, 33, 100)], 'hockL', 10)
    A([(682, 492, 20, 0), (704, 520, 18, 0), (708, 560, 15, 0), (706, 620, 13, 0), (705, 690, 11, 0), (702, 755, 5, 0)], ['tail1', 'tail1', 'tail2', 'tail2', 'tail2', 'tail2'], 8); return P
body = koerper
def claw_list():
    """cloven hooves: two toes and two dew claws a foot"""
    o = []
    for u0, y0, j in ((286, 105, 'toesFL'), (628, 100, 'toesHL')):
        for g in (-1, 1):
            c = S([(u0-6, 826, y0+g*17)])[0]; a = np.linspace(0, 2*np.pi, 72, endpoint=False); z = np.linspace(0, 1, 44); A, Z = np.meshgrid(a, z, indexing='ij'); lx = 34-13*Z**1.4; ly = 17.5-3.5*Z; q = 1+.16*np.cos(A)*(1-Z)+.05*np.cos(3*A); x = np.cos(A)*lx*q-11*(1-Z)*0+6*Z*0; y = np.sin(A)*ly*(1-.28*np.clip(np.cos(A), 0, 1)**2*(1-.5*Z)); h = Z*36+0*A; cap = np.clip((Z-.86)/.14, 0, 1); x, y = x*(1-.35*cap), y*(1-.35*cap); P = np.stack([c[0]+x*K-10*Z*K, c[1]+y*K+g*(-4*(1-Z)*0)*K, h*K], -1); ring_ = noise3(P*[.2, .2, 1], .018, 3+g); f = grid_faces(72, 44); f2 = np.stack([np.arange(44)*0, np.arange(44)*0, np.arange(44)*0], 1)
            v = P.reshape(-1, 3); w = np.concatenate([np.stack([np.arange(43)+71*44, np.arange(43), np.arange(1, 44)], 1), np.stack([np.arange(43)+71*44, np.arange(1, 44), np.arange(1, 44)+71*44], 1)]); bot = np.arange(72)*44; cb = len(v); v = np.r_[v, [v[bot].mean(0)]]; f = np.concatenate([f, w, np.stack([np.roll(bot, -1), bot, np.full(72, cb)], 1)]); v, f = orient(v, f); n = vnorm(v, f); v = v+n*(np.r_[ring_.ravel()*.0022, 0]+.002*fbm(v, .05, 3, 5))[:, None]; v[:, 2] = np.maximum(v[:, 2], 0); v[:, :2] -= (v[:, :2]-v[-1, :2])*(.10*np.clip(1-v[:, 2]/(9*K), 0, 1)**2)[:, None]; col = np.array([.19, .145, .115])*(1+.9*fbm(v*[.5, .5, 2.2], .035, 4, 8)+.35*np.r_[ring_.ravel(), 0])[:, None]*(.75+.5*np.clip(v[:, 2:3]/(30*K), 0, 1)); o.append(M(v, f, np.clip(col, .03, 1), .42, kind='claw').rigid(NAMES.index(j)))
            p = S([(u0+(26 if u0 < 400 else 30), 797, y0+g*15)])[0]; u, w = np.meshgrid(np.linspace(0, np.pi, 20), np.linspace(0, 2*np.pi, 28, endpoint=False), indexing='ij'); v = p+np.stack([np.cos(w)*np.sin(u)*10-np.cos(u)*3, np.sin(w)*np.sin(u)*8, np.cos(u)*13], -1).reshape(-1, 3)*K; o.append(M(*orient(v, grid_faces(20, 28, True)), np.array([.27, .20, .16])*(1+.4*fbm(v, .04, 3, 2)[:, None]), .45, kind='claw').rigid(NAMES.index('pawL' if u0 < 400 else 'hockL')))
    return o+[q.mirror(NAMES) for q in o]
FUR = dict(grav=.4, sun=1.45, dark=.45, curl=.45, jit=.34, vary=.2, tuft=dict(kids=10, under=.45, long=1.15, umax=.13, wmax=.0095, k=dict(dark=.40, sun=1.6, spread=.16, clump=.88, wave=.08, vary=.22)))
D_, M_, L_ = (.215, .185, .165), (.28, .24, .215), (.34, .285, .25); FC = (.42, .335, .29)
G = [(u, v, y, du, dv, dy, L, lf, *c) for u, v, y, du, dv, dy, L, lf, c in [
  (60, 640, 0, .9, -.5, 0, 3, .05, FC), (60, 690, 25, .5, .9, 0, 5, .2, FC), (110, 585, 20, .8, -.5, .2, 5, .12, FC), (110, 600, 58, .8, .2, .3, 5, .12, FC), (150, 560, 75, .9, .1, .3, 8, .15, FC), (150, 620, 82, .8, .6, .1, 15, .22, M_), (190, 580, 95, .9, .5, .1, 20, .25, M_), (120, 720, 15, .35, 1, 0, 46, .22, D_), (170, 725, 30, .4, 1, 0, 46, .22, D_), (90, 705, 0, .3, 1, 0, 34, .2, D_), (220, 680, 60, .5, 1, 0, 36, .22, D_),
  (180, 470, 60, 1, -.1, .2, 18, .3, D_), (220, 440, 0, 1, -.35, 0, 34, .55, D_), (330, 385, 0, 1, -.1, 0, 40, .55, D_), (450, 385, 0, 1, .05, 0, 34, .45, D_), (600, 410, 0, 1, .5, 0, 34, .42, D_), (680, 490, 0, .5, 1, 0, 32, .35, D_),
  (260, 560, 115, .9, .6, 0, 28, .25, M_), (320, 520, 138, .8, .7, 0, 28, .2, M_), (320, 610, 158, .4, 1, 0, 26, .2, L_), (330, 680, 150, .3, 1, 0, 26, .22, M_), (310, 740, 142, .1, 1, 0, 20, .24, L_), (295, 790, 138, 0, 1, 0, 17, .28, M_), (300, 760, 70, 0, 1, 0, 17, .24, D_), (270, 700, 105, .1, 1, 0, 24, .24, M_),
  (420, 560, 140, .8, .6, 0, 28, .2, M_), (430, 670, 90, .7, .8, 0, 34, .22, D_), (400, 695, 0, .8, .6, 0, 34, .22, D_), (520, 670, 80, .6, .8, 0, 34, .22, D_), (560, 520, 135, .8, .7, 0, 26, .2, M_), (610, 600, 155, .5, .9, 0, 26, .2, L_), (660, 600, 90, .4, 1, 0, 28, .24, M_), (650, 700, 135, .1, 1, 0, 24, .22, M_), (640, 750, 135, 0, 1, 0, 20, .24, L_), (636, 792, 132, 0, 1, 0, 17, .28, M_), (640, 750, 66, 0, 1, 0, 18, .24, D_),
  (704, 520, 4, .2, 1, 0, 30, .3, D_), (706, 600, 3, 0, 1, 0, 60, .22, D_), (706, 640, 3, 0, 1, 0, 62, .2, D_), (704, 700, 3, 0, 1, 0, 60, .2, D_), (702, 750, 3, 0, 1, 0, 50, .2, D_)]]
def kurz(q): e = np.linalg.norm((q-[122, 573, 0])*[1, 1, 0]+np.c_[0*q[:, :2], np.abs(q[:, 2])-66], axis=1); return np.clip((e-9)/26, .16, 1)*np.interp(q[:, 1], [790, 806], [1, .45])
NARBEN = [((284, 527), (322, 490)), ((280, 607), (360, 541)), ((300, 650), (348, 612)), ((308, 660), (345, 640)), ((302, 720), (352, 700)), ((612, 688), (642, 702))]
def narbe(q):
    s = np.zeros(len(q))
    for a, b in NARBEN: a, b = np.array(a, float), np.array(b, float); d = b-a; t = np.clip(((q[:, :2]-a)@d)/(d@d), 0, 1); e = np.linalg.norm(q[:, :2]-a-t[:, None]*d, axis=1); s = np.maximum(s, np.clip(1.35-e/(9.5*np.sqrt(np.clip(t*(1-t)*4, .05, 1))), 0, 1)*(q[:, 2] > 40))
    return s
def dens(q):
    n = (q[:, 0] < 60)*(q[:, 1] > 625)*(q[:, 1] < 706); g = np.clip((q[:, 0]-55)/45, .15, 1)*np.where(q[:, 1] > 690, 2, 1); g = np.where(q[:, 0] < 175, np.maximum(np.minimum(g, 1), np.clip((q[:, 1]-680)/15, 0, 1)), 1); return np.where(n > 0, 0., g)*(1-np.clip(1.3*narbe(q), 0, 1))*(1-np.clip((q[:, 1]-800)/6, 0, 1))
def color(q, c, uv):
    """fur: painted tones on every tuft, own light and dark along the hair stays; skin: straight from the sheet"""
    P = S(np.c_[q[:, 0], q[:, 2], q[:, 1]]) if 0 else np.stack([(S.u0-q[:, 0])*K, q[:, 2]*K, (S.v0-q[:, 1])*K], 1); rng = np.random.default_rng(3); ctr = np.array([370, 560, 0]); N = q-ctr; N = nrm(np.stack([-N[:, 0]/330, N[:, 2]/150, -N[:, 1]/190], 1)); kp = np.clip((210-q[:, 0])/50, 0, 1)*np.clip((712-q[:, 1])/14, 0, 1)
    if uv is None:
        a, _ = BL.farbe('fell', P, N, glatt=1.2); a = a*1.15; k_, _ = BL.farbe('kopf', P, N, p=2., glatt=.7); s = narbe(q)[:, None]; c = a*.8*(1-kp[:, None])+k_*kp[:, None]; return np.clip(c*(1-s)+np.array([.50, .33, .275])*s*(1+.25*fbm(P, .02, 3, 2)[:, None]), 0, 1)
    r = np.arange(0, len(q), 15)+1; a, _ = BL.farbe('fell', P[r], N[r], glatt=1.6, jit=3, rng=rng); k_, _ = BL.farbe('kopf', P[r], N[r], p=2., glatt=1.5, jit=1.5, rng=rng); w = kp[r][:, None]; a = a*(1-w)+k_*w; a = a*np.clip(a.mean(1, keepdims=True)/.20, .6, 1.5)**.25; C = c.reshape(-1, 15, 3); st = C.mean(-1)/np.maximum(C.mean((1, 2)), 1e-4)[:, None]; return np.clip(a[:, None]*st[..., None]*1.42, 0, 1).reshape(-1, 3)
