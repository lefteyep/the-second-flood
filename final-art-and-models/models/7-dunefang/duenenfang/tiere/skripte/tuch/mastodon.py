from bau import *; import wolf as Wm
from wolf import stud, plate, GOLD, LEA, BRZ, IRON, DARKC
NAMES = Wm.NAMES+['trunk1', 'trunk2', 'trunk3']; S = Sheet(.0072, 500, 615); K = S.k; KIND = 'mastodon'; HEAD = None; VOX = .013; WID = .06; NB = 210000; COVER = ('cloth', 'plate', 'horn')
VIEW = dict(c=(.75, 0, 1.52), w=6.2, h=(1.55, 0, 1.75), hw=3.0, d=20)
MASS = dict(hips=(690, 350), spine=(560, 325), chest=(450, 315), neck1=(405, 305), neck2=(375, 312), head=(350, 325), nose=(285, 400), blade=(452, 262), arm=(436, 372), fore=(460, 455), paw=(438, 540), toesF=(430, 597), thigh=(690, 375), shin=(672, 475), hock=(706, 548), toesH=(692, 597), tail=(752, 330))
LATERAL = dict(wf=66*K, wh=64*K, swing=10, girth=.86, rump=.7, skull=.42, taillen=.9, limb=.3, neckr=.65, ear=.3)
def body():
    P = []
    def A(rows, j, k=16, flat=(1, 1, 1)): a = np.array(rows, float); P.append(Part(S(a[:, [0, 1, 3]]), a[:, 2]*K, j, flat, k*K)); return P[-1]
    A([(432, 344, 122, 0), (510, 354, 123, 0), (570, 364, 115, 0)], ['chest', 'chest', 'spine'], 24, (1, .92, 1)); A([(570, 360, 107, 0), (640, 370, 100, 0), (700, 385, 82, 0), (735, 395, 60, 0)], ['spine', 'spine', 'hips', 'hips'], 24, (1, .98, 1))
    A([(420, 262, 46, 0), (470, 255, 40, 0)], 'chest', 34); A([(420, 320, 88, 0), (380, 312, 76, 0)], ['neck1', 'neck2'], 26)
    A([(352, 318, 62, 0), (322, 330, 56, 0)], 'head', 22, (1, 1, 1)); A([(345, 268, 34, 12), (318, 282, 32, 16)], 'head', 22); A([(300, 372, 38, 0), (312, 408, 34, 0)], 'head', 16, (1, 1.15, 1)); A([(322, 352, 24, 44), (345, 372, 28, 46)], 'head', 14); A([(336, 408, 38, 42), (316, 430, 28, 45)], 'head', 12); A([(334, 440, 26, 0), (312, 462, 13, 0)], 'jaw', 10, (1, 1.2, 1)); A([(306, 340, 9, 30), (318, 338, 11, 46), (336, 344, 9, 55)], 'head', 8)
    t = np.array([(292, 378, 32), (272, 425, 28), (263, 468, 25), (266, 508, 22.5), (284, 540, 20), (312, 556, 17.5), (338, 548, 15), (350, 527, 13), (342, 509, 11), (328, 507, 9.5), (322, 517, 8.5)], float); c = curve(t, 96); a = np.linspace(0, 1, 96); c[:, 2] *= 1+.17*np.cos(np.arange(96)*2*np.pi/5)*np.clip(a*8, 0, 1); A(np.c_[c[:, :2], c[:, 2], 0*a], ['head' if q < .07 else 'trunk1' if q < .36 else 'trunk2' if q < .66 else 'trunk3' for q in a], 5, (1, 1.08, 1))
    e = Part(S([(302, 361, 53), (316, 358, 60)]), np.array([5, 5])*K, 'head', (1.2, 1, .8), 3*K, '-'); P.append(e)
    A([(350, 298, 13, 76), (374, 288, 24, 100), (396, 304, 28, 116), (397, 332, 21, 120), (388, 358, 9, 116)], 'earL', 7, (1, .40, 1))
    A([(452, 268, 56, 54), (446, 330, 78, 62), (438, 375, 68, 68)], ['bladeL', 'bladeL', 'armL'], 22); A([(438, 372, 62, 66), (458, 452, 49, 68)], ['armL', 'foreL'], 18); A([(458, 450, 49, 68), (440, 538, 40, 67)], 'foreL', 14); A([(440, 538, 40, 67), (434, 575, 41, 66)], 'pawL', 10); A([(434, 574, 43, 66), (430, 592, 44, 66)], 'toesFL', 8, (1, 1, .55)); [A([(u0+30*np.cos(q), 597, 18, y0+30*np.sin(q)) for q in np.linspace(0, 2*np.pi, 13)], j, 9) for u0, y0, j in ((431, 66, 'toesFL'), (693, 64, 'toesHL'))]
    A([(700, 368, 76, 46), (690, 420, 68, 58), (674, 472, 54, 64)], ['hips', 'thighL', 'thighL'], 20); A([(674, 472, 53, 64), (704, 546, 40, 64)], 'shinL', 14); A([(704, 546, 40, 64), (696, 575, 41, 64)], 'hockL', 10); A([(696, 574, 42, 64), (692, 592, 43, 64)], 'toesHL', 8, (1, 1, .55))
    A([(750, 335, 16, 0), (776, 372, 13, 0), (788, 430, 11, 0), (788, 480, 9, 0)], ['tail1', 'tail1', 'tail2', 'tail2'], 8); return P
def claw_list():
    o = []
    for x0, y0, j in ((430, 66, 'toesFL'), (692, 64, 'toesHL')):
        for a in (-68, -23, 23, 68):
            q = np.radians(a); c = S([(x0-50*np.cos(q), 602, y0+50*np.sin(q))])[0]; n = np.array([np.cos(q), np.sin(q), .25]); n /= np.linalg.norm(n); X = np.array([-np.sin(q), np.cos(q), 0]); Z = np.cross(n, X); u, w = np.meshgrid(np.linspace(0, np.pi, 18), np.linspace(0, 2*np.pi, 28, endpoint=False), indexing='ij'); v = c+(np.cos(u)[..., None]*n*7+np.sin(u)[..., None]*(np.cos(w)[..., None]*X*13+np.sin(w)[..., None]*Z*11)).reshape(-1, 3)*K; v[:, 2] = np.maximum(v[:, 2], 0); col = np.array([.62, .48, .33])*(1+.4*fbm(v, .08, 3, 2)[:, None]); o.append(M(*orient(v, grid_faces(18, 28, True)), col, .5, kind='claw').rigid(NAMES.index(j)))
    return o+[q.mirror(NAMES) for q in o]
FUR = dict(grav=.5, sun=1.45, dark=.42, curl=.55, jit=.34, vary=.22, tuft=dict(kids=11, under=.40, long=1.75, umax=.16, wmax=.013, k=dict(dark=.35, sun=1.55, spread=.15, clump=.9, wave=.10, vary=.24, grav=.55)))
W1, W2, W3, WE = (.41, .315, .26), (.33, .25, .205), (.49, .385, .325), (.62, .51, .44)
EAR = [(376, 285, 100, .8, -.1, .3, 20, .35, WE), (404, 312, 106, .6, .8, .2, 22, .3, WE), (390, 350, 102, .2, 1, 0, 24, .3, WE), (384, 315, 108, .5, .7, .1, 8, .1, W2)]
G = [(u, v, y, du, dv, dy, L, lf, *c) for u, v, y, du, dv, dy, L, lf, c in [(300, 295, 0, .9, -.6, 0, 24, .3, W1), (345, 235, 0, 1, -.3, 0, 38, .5, W1), (400, 222, 0, 1, .0, 0, 40, .45, W1), (330, 300, 50, 1, .3, .2, 22, .25, W3), (300, 350, 45, .8, .5, .2, 9, .15, W2), (325, 400, 62, .7, .9, .2, 24, .25, W1), (345, 440, 50, .4, 1, 0, 40, .25, W2), (320, 460, 10, .3, 1, 0, 34, .2, W2), (285, 390, 0, 0, 1, 0, 7, .1, W2), (268, 440, 22, 0, 1, 0, 4, .1, W2), (280, 535, 16, .5, 1, 0, 3, .1, W2), (335, 545, 10, 1, 0, 0, 3, .1, W2),
  (395, 320, 86, .4, 1, 0, 20, .3, W3), (380, 380, 80, .5, 1, 0, 42, .28, W1), (400, 440, 30, .4, 1, 0, 44, .22, W2), (440, 280, 95, .5, 1, 0, 30, .22, W1), (445, 370, 125, .4, 1, 0, 36, .2, W1), (460, 450, 115, .3, 1, 0, 36, .22, W1), (440, 520, 108, .15, 1, 0, 30, .24, W3), (432, 572, 108, 0, 1, 0, 20, .3, W3), (395, 540, 66, 0, 1, 0, 24, .22, W3), (480, 540, 66, .2, 1, 0, 28, .3, W1),
  (550, 400, 105, .4, 1, 0, 36, .2, W1), (560, 460, 50, .3, 1, 0, 52, .22, W2), (560, 240, 0, 1, .1, 0, 28, .25, W1), (680, 285, 0, 1, .4, 0, 28, .25, W1), (680, 420, 122, .3, 1, 0, 34, .2, W1), (745, 420, 60, .3, 1, 0, 34, .24, W1), (675, 490, 115, .2, 1, 0, 34, .22, W1), (700, 545, 105, .1, 1, 0, 28, .24, W3), (692, 572, 104, 0, 1, 0, 20, .3, W3), (735, 545, 64, .2, 1, 0, 26, .3, W1), (778, 380, 5, .1, 1, 0, 10, .15, W1), (788, 480, 4, 0, 1, 0, 40, .25, W2)]+EAR]
def kurz(q):
    e = np.linalg.norm((q-[305, 362, 0])*[1, 1, 0]+np.c_[0*q[:, :2], np.abs(q[:, 2])-52], axis=1); return (1-.9*np.clip((588-q[:, 1])/-8, 0, 1))*np.clip((e-5)/18, .15, 1)*(1-.8*np.clip((np.interp(q[:, 0], [255, 300, 365], [394, 352, 346])-q[:, 1])/10, 0, 1)*np.clip((362-q[:, 0])/8, 0, 1)*np.clip((q[:, 1]-286)/8, 0, 1))*np.interp(q[:, 1], [555, 588], [1, .26])
def dens(q): t = (q[:, 0] < 300)*(q[:, 1] > 400)*(np.abs(q[:, 2]) < 34)+(q[:, 0] < 350)*(q[:, 1] > 490)*(np.abs(q[:, 2]) < 30); f = np.clip((q[:, 1]-582)/8, 0, 1)*.93; return np.where(t > 0, 0., 1)*(1-f)
def color(q, c, uv):
    n = noise3(q, 34, 5)*.5+.5; w = np.clip(n-.45, 0, 1)[:, None]*.6; L = c.mean(1, keepdims=True)/.24; c = c*(1-w)+np.array([.36, .25, .17])*L*w; m = np.clip((q[:, 1]-530)/60, 0, 1)[:, None]*.35; c = c*(1-m)+np.array([.42, .32, .23])*L*m
    if uv is None: tr = (np.clip((375-q[:, 0])/10, 0, 1)*np.clip((q[:, 1]-385)/20, 0, 1)*np.clip((44-np.abs(q[:, 2]))/6, 0, 1))[:, None]; c = c*(1-tr)+np.array([.285, .215, .172])*(1+.5*fbm(q, 14, 4, 4)[:, None])*tr
    return np.clip(c, 0, 1)
def hem(u): return np.interp(u, [400, 470, 520, 545, 580, 620, 650, 690, 730, 760, 790], [230, 285, 325, 352, 375, 395, 405, 440, 465, 490, 500])
def rust(v, base=IRON, s=.12, sd=1): from_ = __import__('tuch'); return from_.old_iron(v, K, abs(sd), .35)
def band(C, r, i0, i1, seg=56, sd=1):
    n = 16; c = np.stack([np.interp(np.linspace(i0, i1, n), np.arange(len(C)), C[:, k]) for k in range(3)], 1); rr = np.interp(np.linspace(i0, i1, n), np.arange(len(r)), r); p = np.linspace(-1, 1, n); rr = rr*1.10+K*(2.2+2.4*np.clip((np.abs(p)-.62)/.12, 0, 1)*np.clip((1.06-np.abs(p))/.12, 0, 1)); v, f = tube(c, rr, seg); col, ro, me = rust(v, sd=sd); col = col*.6+.4*np.array([.34, .20, .13])*(1+.6*fbm(v, .06, 3, 3)[:, None]); o = [M(v, f, col, ro, me, kind='metal')]; ax = nrm(c[-1]-c[0]); m = c[n//2]; a = nrm(np.cross(ax, [0, .3, 1])); b = np.cross(ax, a)
    for q in np.linspace(0, 2*np.pi, 10, endpoint=False): d = np.cos(q)*a+np.sin(q)*b; s_ = stud(m+d*rr[n//2], d, 3.6*K, np.array([.42, .24, .15])); o.append(s_)
    return o
def dress(F, H):
    o = []; cl = []
    for g in (1, -1):
        T = [(326, 418, 40), (296, 466, 62), (248, 503, 96), (185, 519, 128), (118, 503, 150), (62, 452, 160), (32, 375, 154), (36, 295, 130), (68, 238, 94), (104, 206, 52)]; Q = S([(a, b, g*y) for a, b, y in T]); m = ivory(Q, 31*K, 220, 72, seed=9+g, power=.62); cr = np.clip(1-np.abs(noise3(m.v*[1, 1, 1], .10, 41+g))/.035, 0, 1)*np.clip(noise3(m.v, .3, 43)+.5, 0, 1)+np.clip(1-np.abs(noise3(m.v, .045, 45+g))/.04, 0, 1)*np.clip(noise3(m.v, .2, 47), 0, 1); cr = np.clip(cr, 0, 1)*.6; m.c = m.c*(1-cr[:, None])+np.array([.27, .18, .11])*cr[:, None]; m.v = m.v-vnorm(m.v, m.f)*(cr*.004)[:, None]; o.append((m, 'tusk', None)); C = curve(Q, 220); t = np.linspace(0, 1, 220); r = 31*K*np.maximum((1-t**1.9)**.62, .02)
        for i, (a, b) in enumerate(((23, 38), (69, 84), (107, 122))): o += [(x, 'band', None) for x in band(C, r, a, b, sd=i+g)]
        c = S([(311, 361, g*48)])[0]; e = Wm_eye(c, 7.4*K, g); o.append((e, 'eye', None))
        # bundle of short tusks on the shoulder, bound with dark red cord
        for i, (p, r0) in enumerate((([(520, 256, 100), (486, 262, 120), (452, 290, 134), (432, 338, 132)], 19), ([(546, 306, 116), (512, 304, 132), (482, 328, 142), (468, 380, 138)], 20))):
            Q = S([(a, b, g*y) for a, b, y in p]); o.append((ivory(Q, r0*K, 120, 48, seed=20+i), 'horn', None))
        for i, (a, b, rr) in enumerate((((508, 236, 104), (494, 290, 130), 24), ((486, 240, 106), (476, 300, 134), 24), ((532, 284, 116), (512, 336, 136), 24), ((468, 248, 112), (524, 330, 138), 27), ((516, 248, 108), (486, 326, 140), 27))):
            for k in range(4):
                t = np.linspace(0, 1, 60)[:, None]; A_, B_ = np.array(a, float), np.array(b, float); q = A_+(B_-A_)*t+np.array([-5., -1, 0])*(k-1.5)+np.stack([np.sin(t[:, 0]*9+k*2)*1.6, 0*t[:, 0], np.sin(t[:, 0]*np.pi)*rr+3], 1); q[:, 2] *= g
                v, f = tube(S(q), 3.6*K*np.ones(60), 14, shape=lambda a, t: 1+.12*np.sin(a*3+t*70)); o.append((M(v, f, np.array([.26, .085, .07])*(1+.6*fbm(v, .05, 3, k)[:, None]), .8), 'horn', None))
    from tuch import cloth, old_iron
    n = lambda U, H: noise3(np.stack([U/60, np.abs(H)*1.6, 0*U+np.sign(H)], -1), .5, 41)
    # few soft folds that sag from the ridge down the flanks, no ribs across the back
    def folds(U, H):
        h = np.abs(H); p = (U-400)*.016-1.1*h+.9*n(U, H); a = ridge(p)**2; b = ridge(p*2.3+1.1*n(U*1.4, H*1.4))**2.2; c = ridge(H*3.2+n(U, H))**2*np.clip((h-1.0)/.5, 0, 1); q = np.clip((h-.25)/.7, 0, 1)
        g = np.interp(U, [392, 448, 505, 602, 700, 770, 850], [.3, 1, 0, 1, 0, 1, .4])**1.; bau = .5-.5*np.cos(np.pi*np.clip(g, 0, 1)); sack = .5+.5*np.cos(2*np.pi*(h*1.15+.012*np.abs(U-602)*.5+.5*n(U, H)))      # pinned under the straps, puffed between them, sagging crescents
        return np.clip(.40+(.30*a+.20*b)*q+.15*c+.22*bau*sack, 0, 1.05), (12*a+4*b)*(.25+.75*q)*(.35+.65*bau)+5*c+bau*(9+9*sack)-3
    cl.append((cloth(F, S, np.linspace(392, 940, 860), np.linspace(-2.25, 2.25, 820), lambda u: np.interp(u, [396, 500, 700, 790], [360, 365, 385, 400]), 11, folds, hem, lambda v, U: np.interp(v, [198, 225, 290, 350], [396, 408, 486, 552]), 925  , dip=9, tear=.9, drop=1.05, ulim=738, strip=105, lang=34, schraeg=.45, ab=40, dick=1.2, ende=790, mitte=115), 'cloth', None))
    from tuch import gurt, beschlag; g_ = cl[-1][0].grid; best = []
    for i, u0 in enumerate((505, 700)):
        e_ = (248, 290)[i]; m, q = gurt(g_, u0, 11.5, (-e_, e_), seed=3+i); cl.append((m, 'gurt', None)); best.append(q)
    for g in (1, -1): m, q = gurt(g_, g*88, 8.5, (503, 702), False, hoch=1.6, n=220, m=17, seed=7+g); cl.append((m, 'gurt', None))
    for i, (P, N, A_, w) in enumerate(best):
        for g in (1, -1): k = int(np.argmin(np.abs(A_[:, 0]-g*88))); c = len(w)//2; cl.append((beschlag(P[k, c], N[k, c], P[k+3, c]-P[k-3, c], 17, 15, K, 11+i*2+g), 'schnalle', None))
    # brow plate: old dark iron over the forehead, dented and riveted
    a = np.linspace(-1.55, 1.55, 380); s_ = np.linspace(0, 1, 170); A_, T_ = np.meshgrid(a, s_, indexing='ij'); q = np.abs(A_)/1.55; top = 272+52*q**2.2; bot = np.where(q < .42, 402-58*(q/.42)**.85, 344-4*(q-.42)/.58); V_ = top+(bot-top)*T_; O = S(np.stack([0*V_+342, V_, 0*V_], -1)); D = np.stack([np.cos(A_), np.sin(A_)*1., 0*A_], -1)
    t = cast(F, O, D, 1.3, K*9*np.ones(A_.shape), 60); t = gaussian_filter(t, (9, 9), mode='nearest'); R = t/K; ed = np.minimum(np.minimum(T_, 1-T_)*(bot-top), (1.55-np.abs(A_))*R); rim = np.clip(1.4-np.abs(ed-3.5)/3.2, 0, 1)**.6; P = O+D*t[..., None]; dent = fbm(P, .22, 3, 31); chip = np.clip(np.abs(noise3(P, .16, 33))*-9+1, 0, 1); chev = np.maximum.reduce([np.clip(1.5-np.abs((T_-x)*(bot-top)-0)/3.4, 0, 1)**.7*(q < .80) for x in (.80,)]); rel = chev*(1-rim)*.8; shard = np.floor(3*noise3(P, .20, 77)+3*noise3(P, .085, 78))/3; shard = gaussian_filter(shard, 1.2); t = t+K*(5.5*rim+5*dent*(1-rim)+3.2*shard*(1-rim)*(1-rel)-3.0*chip*(1-rim)*(1-rel)+3.2*rel); P = O+D*t[..., None]
    col, ro, me = old_iron(P, K, 4, rim*.9); hl = np.clip(chip, 0, 1)[..., None]*.35; col = col*(1-hl)*(1+.8*dent[..., None]); br = np.clip(.75*rim+.25*rel, 0, .8)[..., None]; col = col*(1-br)+np.array([.31, .195, .135])*(1+.5*dent[..., None])*br; mm0 = (ro-.45)/.4; keep = ed > .8*noise3(P, .06, 38)+.6; v, f, c, u, inn = sheet_mesh(P, keep, 7*K, np.clip(col, 0, 1)); mm = mm0.ravel()[u]; o.append((M(v, f, c, .56+.32*mm, .85-.7*mm, kind='metal'), 'plate', None))
    N_ = nrm(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); N_ = N_*np.sign((N_*D).sum(-1, keepdims=True))
    for k in range(17): i = int(10+k*(379-20)/16); o.append((stud(P[i, 6 if 170*3.6/(bot-top)[i, 0] > 6 else 5], N_[i, 6], 3.3*K, np.array([.30, .17, .11])), 'platestud', None)); j = 169-int(170*4/(bot-top)[i, 0]); o.append((stud(P[i, j], N_[i, j], 3.3*K, np.array([.30, .17, .11])), 'platestud', None))
    return o, cl
def Wm_eye(c, r, g):
    look = nrm(np.array([.62, .75*g, -.10])); a = nrm(np.cross([0, 0, 1.], look)); b = np.cross(look, a); u, w = np.meshgrid(np.linspace(0, np.pi, 36), np.linspace(0, 2*np.pi, 40, endpoint=False), indexing='ij'); v = c+(np.cos(u)[..., None]*look+np.sin(u)[..., None]*(np.cos(w)[..., None]*a+np.sin(w)[..., None]*b)).reshape(-1, 3)*r; q = u.ravel()[:, None]; col = np.where(q < .24, .012, np.where(q < .62, np.array([.85, .42, .05]), np.array([.10, .06, .04]))); return M(*orient(v, grid_faces(36, 40, True)), col, .06, kind='eye')
def bind(m, n, px, T, J, W):
    I = NAMES.index
    if n in ('tusk', 'band', 'eye', 'plate', 'platestud'): m.rigid(I('head'))
    elif n == 'horn': m.rigid(I('bladeL' if px[:, 2].mean() > 0 else 'bladeR'))
    else: t = np.clip((px[:, 0]-540)/120, 0, 1); d = np.clip((px[:, 1]-290)/130, 0, 1)*.8; s = np.where(px[:, 2] > 0, I('flapL'), I('flapR')); D = np.zeros((len(px), len(NAMES))); k = np.arange(len(px)); D[k, I('sailA')] = (1-t)*(1-d); D[k, I('sailB')] = t*(1-d); D[k, s] += d; m.J, m.W = top3(D)
