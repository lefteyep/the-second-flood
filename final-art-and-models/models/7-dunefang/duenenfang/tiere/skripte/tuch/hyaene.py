from bau import *; import wolf as Wm, kopf
from wolf import NAMES, stud, strap_, GOLD, LEA, BRZ, IRON, DARKC
S = Sheet(.003, 340, 677); K = S.k; KIND = 'hyaene'; WID = .055; NB = 190000; FUR = dict(dark=.68, sun=1.2, vary=.12, jit=.28, curl=.5, tuft=dict(kids=9, under=.5, long=1.2, k=dict(dark=.5, spread=.2, wave=.09))); NH = 130000; HF_ = dict(dark=.85, jit=.14); FACE = dict(auge=.5, schnauze=.8, wmin=.6, lift=.6); COVER = ('cloth', 'strap', 'plate', 'muzzle', 'tusk')
VIEW = dict(c=(0, 0, .74), w=2.6, h=(.64, 0, .98), hw=1.0)
HEAD = dict(c=(142, 372), scale=1.14, pitch=21, hinge=(-6, 0, -32), open_=35, fc=.92, yc=1.04)
MASS = dict(hips=(585, 428), spine=(440, 392), chest=(300, 360), neck1=(240, 345), neck2=(195, 345), head=(155, 372), nose=(28, 420), blade=(290, 292), arm=(236, 455), fore=(318, 512), paw=(250, 612), toesF=(208, 660), thigh=(576, 440), shin=(528, 528), hock=(606, 592), toesH=(562, 660), tail=(612, 412))
LATERAL = dict(wf=100*K, wh=87*K, swing=20, girth=.36, rump=.24, skull=.15, taillen=.36, limb=.075, neckr=.28, ear=.2)
def body():
    P = []
    def A(rows, j, k=16, flat=(1, 1, 1)): a = np.array(rows, float); P.append(Part(S(a[:, [0, 1, 3]]), a[:, 2]*K, j, flat, k*K)); return P[-1]
    A([(250, 376, 117, 0), (315, 392, 124, 0), (400, 412, 110, 0)], ['chest', 'chest', 'spine'], 20, (1, .70, 1)); A([(400, 406, 98, 0), (480, 408, 74, 0), (550, 420, 60, 0), (598, 438, 44, 0)], ['spine', 'spine', 'hips', 'hips'], 20, (1, .90, 1))
    A([(262, 344, 100, 0), (208, 333, 78, 0), (165, 345, 58, 0)], ['chest', 'neck1', 'neck2'], 20, (1, .66, 1))
    A([(270, 276, 44, 32), (315, 274, 38, 36)], 'bladeL', 26)
    A([(300, 312, 50, 58), (262, 390, 61, 74), (236, 456, 48, 82)], ['bladeL', 'bladeL', 'armL'], 18); A([(345, 385, 44, 58), (338, 455, 45, 80), (320, 508, 40, 96)], ['bladeL', 'armL', 'armL'], 16)
    A([(236, 458, 45, 86), (282, 494, 46, 97), (314, 514, 40, 100)], ['armL', 'armL', 'foreL'], 14); A([(312, 512, 42, 100), (286, 556, 38, 100), (250, 612, 29, 100)], ['foreL'], 12) if 0 else A([(312, 512, 37, 100), (286, 556, 32, 100), (250, 612, 23, 100)], 'foreL', 12)
    A([(250, 612, 23, 100), (228, 640, 22, 100), (212, 654, 21, 100)], ['pawL', 'pawL', 'toesFL'], 9, (1, 1.12, 1))
    A([(572, 414, 60, 40), (558, 462, 54, 60), (534, 520, 35, 78)], ['hips', 'thighL', 'thighL'], 18, (1, .85, 1)); A([(608, 434, 44, 42), (598, 486, 37, 62), (568, 542, 27, 78)], ['hips', 'thighL', 'thighL'], 16)
    A([(530, 522, 32, 80), (566, 556, 24, 85), (602, 590, 17, 87)], 'shinL', 12); A([(608, 586, 16, 87), (590, 616, 19, 87), (574, 638, 20, 87)], 'hockL', 9)
    for x0, y0, j in ((212, 100, 'toesFL'), (566, 87, 'toesHL')):
        A([(x0+8, 654, 21.5, y0), (x0-14, 659, 17, y0)], j, 8, (1, 1.45, .9))
        for dy, fx in ((-34, 10), (-12, 0), (12, 0), (34, 10)): q = y0+dy; A([(x0-6+fx, 648, 15, y0+dy*.8), (x0-26+fx, 649, 13.5, q), (x0-41+fx, 662, 13, y0+dy*1.06)], j, 4.5)
    A([(608, 414, 24, 0), (632, 445, 19, 0), (644, 480, 15, 0), (650, 515, 8, 0)], ['tail1', 'tail1', 'tail2', 'tail2'], 14); return P
def claw_list():
    o = []
    for x0, y0, j in ((212, 100, 'toesFL'), (566, 87, 'toesHL')):
        for dy, fx in ((-34, 10), (-12, 0), (12, 0), (34, 10)):
            y = y0+dy*1.06; C = curve(S([(x0-46+fx, 656, y), (x0-54+fx, 658, y), (x0-61+fx, 667, y), (x0-62+fx, 675, y)]), 16); t = np.linspace(0, 1, 16); r = 8.2*K*np.maximum(1-t**1.7, .04); v, f = tube(C, np.stack([r*.72, r], 1), 14); c = np.array([.10, .075, .06])*(1+1.6*np.repeat(t, 14)[:, None]**2); o.append(M(v, f, np.r_[c, [[.1, .08, .06], [.3, .24, .18]]], .3, kind='claw').rigid(NAMES.index(j)))
    return o+[q.mirror(NAMES) for q in o]
F1, F2, D1, D2, TN = (.92, .68, .46), (.97, .76, .55), (.36, .27, .22), (.23, .175, .15), (.88, .64, .43)
G = [r[:8]+tuple(c) for *r_, c in [] for r in [r_]]
for u, v, y, du, dv, dy, L, lf, c in [(140, 312, 0, 1, -.35, 0, 14, .35, F1), (95, 352, 8, 1, -.4, .1, 6, .1, TN), (55, 385, 0, 1, -.4, 0, 4, .1, (.24, .17, .13)), (90, 410, 28, 1, .1, .2, 5, .12, (.27, .19, .14)), (120, 420, 45, 1, .3, .3, 12, .2, F2), (165, 400, 52, 1, .3, .3, 20, .28, F1), (110, 480, 20, .8, .5, 0, 9, .15, (.26, .18, .13)), (170, 450, 40, .7, .9, .1, 22, .25, D1),
  (175, 285, 0, .9, -.75, 0, 40, .75, (.72, .45, .24)), (185, 272, 0, .9, -.7, 0, 42, .8, D2), (205, 258, 0, .9, -.7, 0, 54, .9, D2), (225, 262, 20, .95, -.6, .2, 60, .9, D1), (250, 235, 0, 1, -.6, 0, 80, 1.1, D2), (310, 240, 0, 1, -.4, 0, 76, 1., D2), (290, 262, 26, 1, -.3, .3, 60, .8, D2), (350, 268, 24, 1, -.15, .2, 58, .75, D2), (380, 262, 0, 1, -.2, 0, 72, .95, D2), (450, 294, 0, 1, -.05, 0, 62, .85, D2), (520, 335, 0, 1, .15, 0, 34, .5, D1), (585, 375, 0, 1, .5, 0, 26, .35, D1),
  (200, 285, 40, 1, -.1, .35, 26, .32, F1), (250, 280, 60, 1, .05, .3, 24, .28, F1), (330, 300, 75, 1, .15, .15, 18, .22, F1), (430, 330, 75, 1, .2, .1, 17, .2, F1), (230, 350, 90, .9, .5, .1, 22, .24, F1), (260, 420, 135, .6, 1, 0, 19, .2, F1), (330, 450, 125, .7, 1, 0, 22, .24, F1), (420, 420, 100, 1, .5, 0, 19, .2, F1), (430, 505, 50, .9, .4, 0, 18, .25, (.45, .30, .20)), (330, 512, 0, .8, .7, 0, 28, .25, (.40, .27, .18)), (180, 470, 0, .5, 1, 0, 32, .28, (.42, .28, .19)),
  (560, 420, 95, .7, 1, 0, 19, .2, F1), (620, 470, 60, .5, 1, 0, 22, .24, F1), (530, 520, 118, .5, 1, 0, 19, .2, F1), (585, 570, 105, .6, 1, 0, 15, .2, F2), (612, 595, 90, .3, 1, 0, 12, .18, F2), (585, 630, 105, 0, 1, 0, 9, .15, F2), (545, 655, 95, -.8, .5, 0, 7, .12, F2),
  (300, 545, 130, .5, 1, 0, 19, .2, F1), (330, 540, 95, .7, 1, 0, 25, .28, F1), (265, 590, 125, .3, 1, 0, 13, .16, F2), (240, 625, 120, 0, 1, 0, 9, .14, F2), (195, 655, 105, -.8, .5, 0, 7, .12, F2), (270, 560, 68, .4, 1, 0, 15, .17, TN), (555, 545, 50, .5, 1, 0, 17, .2, TN), (612, 405, 0, .7, .8, 0, 30, .3, D1), (640, 455, 10, .35, 1, 0, 44, .3, D2), (650, 510, 5, .2, 1, 0, 44, .22, D2)]: G.append((u, v, y, du, dv, dy, L, lf, *c))
SPOTS = []; HF = None
def color(q, c, uv):
    """dark spots on flanks and legs, none on face and paws; spot centres lie on the coat itself"""
    from scipy.spatial import cKDTree
    P = np.stack([q[:, 0], q[:, 1], np.abs(q[:, 2])], 1); r = np.random.default_rng(4)
    if not SPOTS:
        keep = []
        for x in P[r.choice(len(P), 6000)]:
            if 165 < x[0] < 655 and all(np.linalg.norm(x-y) > np.interp(x[1], [450, 640], [33, 22]) for y in keep): keep.append(x)
        SPOTS.append(np.array(keep))
    if uv is not None: root = np.repeat(P.reshape(-1, 15, 3)[:, 4], 15, 0); P = .75*root+.25*P      # whole tufts take the colour of their root: frayed spots
    s = SPOTS[0]; w = P+np.stack([noise3(P, 20, k) for k in (1, 2, 3)], 1)*6+np.stack([noise3(P, 4.5, k) for k in (6, 7, 8)], 1)*6.5; d, i = cKDTree(s).query(w); R = np.random.default_rng(5).uniform(11.5, 16.5, len(s))[i]*np.interp(q[:, 1], [540, 650], [1, .6]); m = np.clip((R+1.5-d)/6, 0, 1)*.95*np.clip((q[:, 0]-165)/40, 0, 1)*np.clip((672-q[:, 1])/20, 0, 1); lum = c.mean(1, keepdims=True); m = m[:, None]; st = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1); u, v = q[:, 0], q[:, 1]; n = noise3(q, 14, 9)*.25; f = np.maximum(st(105, 55, u+n*60)*.42, st(600, 655, v+n*60)*.42); f = np.maximum(f, .10*st(215, 150, u+n*60)*st(400, 340, v)*st(300, 345, v)); c = c*(1-m)+np.array([.15, .10, .075])*m*(.5+lum); c = c*(1-f[:, None]*np.array([.80, .88, .92])); global HF
    if HF is None: HF = kopf.HeadFrame(S, **HEAD)
    h = HF.inv(S(q)); x, y, z = h[:, 0], np.abs(h[:, 1]), h[:, 2]; ohr = st(46, 56, z)*st(24, 34, y)*st(40, 25, np.abs(x)); rr = np.hypot((y-59)/34, (z-76)/36); rand = ohr*st(.80, 1.0, rr)*st(-14, -2, x); innen = ohr*st(.72, .55, rr)*st(-2, 5, x); c = c*(1-.85*rand[:, None])+np.array([.86, .66, .48])*.85*rand[:, None]; c = c*(1-.7*innen[:, None])+np.array([.46, .31, .23])*.7*innen[:, None]; lid = np.exp(-(((x-46)/10)**2+((z-6)/5)**2))*st(14, 22, y)*st(42, 36, y); c = c*(1+.35*lid[:, None]); braue = np.exp(-(((z-25)/5)**2+((x-44)/12)**2))*st(6, 14, y)*st(40, 32, y); return c*(1-.55*braue[:, None])
def dens(q): return 1+2.2*np.clip((np.interp(q[:, 0], [150, 250, 400, 600], [330, 285, 305, 390])-q[:, 1])/12, 0, 1)*np.clip((60-np.abs(q[:, 2]))/15, 0, 1)
def kurz(q): return np.interp(q[:, 1], [570, 640], [1, .6])*(1-.28*np.clip((235-q[:, 0])/30, 0, 1)*np.clip((q[:, 1]-350)/25, 0, 1))      # short fur round the cheek plates
def hem(u): return np.interp(u, [180, 200, 235, 270, 315, 360, 395, 420, 437, 455, 480, 520, 560, 600, 625, 645], [500, 520, 480, 452, 428, 432, 455, 490, 520, 492, 455, 428, 418, 424, 452, 470])
def dress(F, H):
    from tuch import cloth, leather, old_iron, poly_sdf, boss, HIDE
    o = []; cl = []; n = lambda U, H: noise3(np.stack([U/70, H*1.5, 0*U], -1), .5, 41)
    def folds(U, H): h = np.abs(H); f_ = (U-335)/(.42+h*.75); p = f_*.026+.7*n(U, H); a = ridge(p)**2; b = ridge(p*2.1+.9*n(U*1.4, H*1.4)+h)**2.2; w = np.clip((h-.25)/.8, .12, 1); return np.clip(.72*a+.28*b, 0, 1.05), w*(17*a+4*b)
    cl.append((cloth(F, S, np.linspace(185, 652, 700), np.linspace(-2.1, 2.1, 760), lambda u: np.interp(u, [185, 260, 400, 560, 648], [400, 392, 410, 440, 460]), 9, folds, hem, lambda v, U: np.interp(v, [240, 262, 340, 420, 520], [345, 325, 268, 232, 188]), 636, gap=lambda u: np.interp(u, [250, 420, 480, 530], [.28, .28, .14, 0]), dip=11, ulim=600, drop=.3, tear=.8, strip=48, lang=20, ab=26), 'cloth', None))
    from tuch import gurt, beschlag; m, (P, N, A_, w_) = gurt(cl[-1][0].grid, 512, 9.5, (-170, 170), seed=5, hoch=1.8, dick=3.6, n=400, m=19); cl.append((m, 'gurt', None))
    for g in (1, -1): k = int(np.argmin(np.abs(A_[:, 0]-g*66))); cl.append((beschlag(P[k, 9], N[k, 9], P[k+3, 9]-P[k-3, 9], 13, 13, K, 31+g), 'schnalle', None))
    FC = Field([*body()], .008); w = [(322, 330, 118), (350, 304, 100), (392, 290, 70), (425, 290, 34), (434, 290, 0)]; w = w+[(a, b, -y) for a, b, y in w[-2::-1]]; m, P, N, T, X = leather(FC, S, w, 15, 21, 320, 29, sm=9, thick=10); o.append((m, 'strap', None))
    for sg, i in ((1, 0), (-1, -1)):
        b = S.px(P[i, 12]); y = abs(b[2]); Q = S([(b[0]+7, b[1]-5, sg*(y+4)), (b[0]-20, b[1]+20, sg*(y+30)), (b[0]-54, b[1]+66, sg*(y+50)), (b[0]-92, b[1]+130, sg*(y+38))]); o.append((ivory(Q, 23*K, 120, 44, seed=5+sg), 'tusk', None)); C = curve(Q, 60)
        v, f = tube(C[:12], np.interp(np.linspace(0, 1, 12), [0, .1, .85, 1], [26.5, 28.5, 27.5, 25.5])*K, 44, shape=lambda a, t: 1+.05*np.exp(-((t-.12)/.07)**2)+.05*np.exp(-((t-.86)/.07)**2)); o.append((M(v, f, HIDE*(1.05+.6*fbm(v, .03, 4, 3)[:, None]), .6), 'tusk', None))
    # muzzle: dark, dented iron cheek plates, jaw straps of iron, thin leather over the nose
    HP, _, _ = kopf.build(H, S, 'hyaene'); FA = Field(HP, .004); FU = Field([p for p in HP if 'jaw' not in p.j], .003); FJ = Field([p for p in HP if set(p.j) == {'jaw'}], .003)
    pol = [(170, 376), (108, 413), (108, 464), (94, 486), (104, 500), (188, 462), (203, 408), (184, 390)]; U, V = np.meshgrid(np.linspace(88, 208, 260), np.linspace(370, 505, 280), indexing='ij')
    for g in (1, -1):
        O = S(np.stack([U, V, 0*U], -1)); D = np.zeros(O.shape); D[..., 1] = g; t = cast(FA, O[::4, ::4], D[::4, ::4], .5, K*3.5*np.ones(U[::4, ::4].shape), 60); t = np.maximum(t, 52*K); t = gaussian_filter(t, 5, mode='nearest'); import cv2; t = cv2.resize(t, (U.shape[1], U.shape[0]), interpolation=cv2.INTER_CUBIC)
        q = np.stack([U, V, 0*U+g*50], -1)*K; ed = poly_sdf(U, V, pol)+1.0*noise3(q, 8*K, 3); fr = np.clip((U*0+1), 0, 1); rim = np.clip(1.5-np.abs(ed-5)/4, 0, 1)**.5; dent = fbm(q, 24*K, 3, 5); t = t+K*(3.4*rim+3.2*dent*(1-rim)); P = O+D*t[..., None]; c, ro, me = old_iron(q, K, 4+g, rim); hl = np.clip(1-np.abs(ed-2)/1.6, 0, 1)[..., None]*.45; c = c*(1-hl)+np.array([.50, .43, .37])*hl; v, f, c, u, inn = sheet_mesh(P, ed > 0, 8*K, c); o.append((M(v, f, c, ro.ravel()[u], me.ravel()[u], kind='metal'), 'muzzle', None))
        at = lambda a, b: (P[np.abs(U[:, 0]-a).argmin(), np.abs(V[0]-b).argmin()], nrm(np.array([.25, g*1., 0])))
        for a, b, r in ((156, 432, 13), (112, 484, 8), (191, 411, 8.5)): o.append((boss(*at(a, b), r*K, K, 7), 'muzzlestud', None))
        for a, b in ((162, 386), (146, 395), (130, 405), (115, 417), (114, 436), (114, 455), (122, 486), (142, 477), (162, 468), (181, 459), (192, 437)): p, n_ = at(a, b); o.append((stud(p, n_, 3.1*K, np.array([.42, .27, .15])), 'muzzlestud', None))
    def bar(Fi, pts, hw, nm, jaw=False, n=90, riv=8, thick=7, off=3.5, hide=False):
        prof = lambda s: K*(1.8*np.clip(1-np.abs(np.abs(s)-.84)/.14, 0, 1)); Q = H(np.array(pts, float), jaw); P, N, T, X = strip(Fi, Q, hw*K, off*K, 0, n, 15, prof=prof); e = np.clip((np.abs(np.linspace(-1, 1, 15))-.7)/.2, 0, 1)[None]*np.ones((n, 1)); c, ro, me = old_iron(P, K, 6, e*.5) if not hide else (HIDE*(1.1+.6*fbm(P, .03, 4, 7)[..., None]), 0*e+.62, 0*e); v_, f, c, u, inn = sheet_mesh(P, np.ones(P.shape[:2], bool), thick*K, np.clip(c, 0, 1)); o.append((M(v_, f, c, ro.ravel()[u], me.ravel()[u], kind='skin' if hide else 'metal'), nm, None))
        for i in np.linspace(5, n-6, riv).astype(int) if riv else []: o.append((stud(P[i, 7]+N[i]*1.5*K, N[i], 2.8*K, np.array([.42, .27, .15])), nm+'stud', None))
    bar(FU, [(30, -52, -10), (48, -42, 4), (60, -26, 20), (64, 0, 27), (60, 26, 20), (48, 42, 4), (30, 52, -10)], 3.6, 'muzzle', riv=0, hide=True, thick=4, off=2)
    for g in (1, -1): bar(FJ, [(-2, 52*g, -42), (30, 46*g, -48), (62, 34*g, -51), (92, 20*g, -50)], 9, 'muzzlejaw', True, riv=5)
    return o, cl
def bind(m, n, px, T, J, W):
    I = NAMES.index
    if n.startswith('muzzlejaw'): m.rigid(I('jaw'))
    elif n.startswith('muzzle'): m.rigid(I('head'))
    elif n == 'cloth':
        t = np.clip((px[:, 0]-430)/130, 0, 1); d = np.clip((px[:, 1]-330)/130, 0, 1)*.8; s = np.where(px[:, 2] > 0, I('flapL'), I('flapR')); a = np.where(px[:, 0] < 400, I('sailA'), I('sailA')); D = np.zeros((len(px), len(NAMES))); k = np.arange(len(px)); D[k, a] = (1-t)*(1-d); D[k, I('sailB')] = t*(1-d); D[k, s] = d; m.J, m.W = top3(D)
    else: _, j = T.query(np.repeat(m.v.mean(0)[None], len(m.v), 0) if n in ('stud', 'tusk') else m.v, k=1); m.J, m.W = J[j].copy(), W[j].copy()
