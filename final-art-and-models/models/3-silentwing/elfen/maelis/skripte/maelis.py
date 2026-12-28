"""Maelis, queen of the Silentwing, measured from bilder/v5/elfen/blaetter/ergebnis/silentwing-a-2-koenigin.png (four views).
Numbers are pixels of that sheet: d = distance from the middle (+ = her left), f = forward of the axis, y = height in the picture
(768 = ground). Figure space: metres, Z up, faces +X, left = +Y. All ornaments are strokes laid on the surface (strokes())."""
import os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ.setdefault('YRSA', HERE)
import ek, yrsa, iva
from ek import *
from scipy.spatial import cKDTree
K = .002735; GROUND = 768.; iva_K = .00217
g_ = lambda x, w: np.exp(-(x/w)**2)
parts = []
def add(*ps):
    for p in ps: parts.append(p)
def P3(f, d, y):
    f, d, y = np.broadcast_arrays(*[np.asarray(a, float) for a in (f, d, y)]); return np.stack([f*K, d*K, (GROUND-y)*K], -1)
def pix(v): return v[..., 0]/K, v[..., 1]/K, GROUND-v[..., 2]/K
def grid(nu, nv, u0=0., u1=1., v0=0., v1=1., wrap=False):
    return np.meshgrid(np.linspace(u0, u1, int(nu*ek.Q)+8, endpoint=not wrap), np.linspace(v0, v1, int(nv*ek.Q)+8), indexing='ij')
def arcs(P):
    lu = np.r_[np.zeros((1, P.shape[1])), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]/K
    lv = np.c_[np.zeros((P.shape[0], 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)]/K; return lu, lv
def edges(P, wu=False, sides='uv'):
    lu, lv = arcs(P); e = np.full(P.shape[:2], 1e3)
    if 'v' in sides: e = np.minimum(e, np.minimum(lv, lv[:, -1:]-lv))
    if 'u' in sides and not wu: e = np.minimum(e, np.minimum(lu, lu[-1:]-lu))
    return e
def two(a, inner=None): a = np.ravel(a); return np.r_[a, a if inner is None else np.full(len(a), float(inner))]
def push(p, h): p.v = p.v+p.normals()*np.asarray(h)[:, None]*K; return p
def spl2(L, n=14): L = np.asarray(L, float); return spline(np.c_[L, np.zeros(len(L))], n*len(L))[:, :2]
def strokes(X, S):
    """X: (...,2) positions in pixels; S: list of (curve (n,2), half widths (n) or number). Returns the height of a round bead 0..1 for every place (0 outside)."""
    if not S: return np.zeros(X.shape[:-1])
    C = []; W = []
    for c, w in S:
        c = np.asarray(c, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = max(4, int(L[-1]/.35)); q = np.linspace(0, L[-1], n)
        C.append(np.stack([np.interp(q, L, c[:, k]) for k in (0, 1)], 1)); W.append(np.interp(q, L, np.broadcast_to(w, len(c))))
    C = np.concatenate(C); W = np.concatenate(W); s = X.shape[:-1]; Y = X.reshape(-1, 2); d, i = cKDTree(C).query(Y, k=5, distance_upper_bound=W.max()+.4, workers=-1); ok = np.isfinite(d); w = np.where(ok, W[np.minimum(i, len(W)-1)], 1e-3)
    r = np.where(ok, 1-(d/np.maximum(w, 1e-3))**2, 0).clip(0, 1); return np.sqrt(r.max(1)).reshape(s)
def taper(n, w0, w1): return np.linspace(w0, w1, n)
def leaf(a, dr, L, w, bend=0.):
    t = np.linspace(0, 1, 12); a = np.asarray(a, float); dr = np.asarray(dr, float)/np.linalg.norm(dr); q = np.array([-dr[1], dr[0]]); return a+dr*(t*L)[:, None]+q*(bend*t*t*L)[:, None], .25+w*np.sin(np.pi*np.clip(t*.94+.03, 0, 1))**.8*(1-.25*t)
def willow(stem, step=6.2, L=11., w=1.5, seed=0, side=0, ang=30.):
    """hanging willow twig: stem with pairs of slim leaves that point down along it"""
    rg = np.random.default_rng(seed); c = spl2(stem); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; S = [(c, taper(len(c), .85, .45))]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); k = 0
    for s in np.arange(step*.6, l[-1]-1, step*.62):
        i = int(np.searchsorted(l, s)); sg = 1 if k % 2 else -1; k += 1; a = math.radians(sg*(ang+rg.uniform(-6, 6))); t = T[i]; dr = np.array([t[0]*math.cos(a)-t[1]*math.sin(a), t[0]*math.sin(a)+t[1]*math.cos(a)]); f = .62+.38*math.sin(math.pi*min(1, s/l[-1]*1.05)); S.append(leaf(c[i], dr, L*f*rg.uniform(.85, 1.15), w*f, -sg*.18))
    S.append(leaf(c[-1]-T[-1]*2, T[-1], L*.8, w)); return S
def vine(length, h, per=15., seed=0):
    """scrolling vine for a border strip: x along, y across (0..h)"""
    x = np.arange(-per, length+per, .5); m = h/2; A_ = h*.30; S = [(np.stack([x, m+A_*np.sin(2*np.pi*x/per)], 1), .85)]; rg = np.random.default_rng(seed)
    for k in range(int((length+per)/per*2)+1):
        xc = (k+.25)*per/2; sg = 1 if k % 2 == 0 else -1; t = np.linspace(0, 1, 16); r = h*.26*(1-.62*t); a = -sg*np.pi*.5+sg*np.pi*(1.65*t)
        S.append((np.stack([xc+per*.06+r*np.cos(a)*1.25, m-sg*h*.06+r*np.sin(a)], 1), taper(16, .8, .55))); S.append(leaf((xc-per*.10, m+sg*A_*.75), (1, -sg*1.1), h*.42, 1.2, .3*sg)); S.append(leaf((xc+per*.16, m+sg*A_*.5), (1, sg*.7), h*.30, .75))
    return S
# ------------------------------------------------------------------ surfaces
SILVER = hexc('#a8a9aa'); PALE = hexc('#b2b2b0'); GOLD = hexc('#b0b0ad'); GRIME = hexc('#56504a'); GREEN = hexc('#33423a'); DGREEN = hexc('#141f1a'); THREAD = hexc('#8b8a83'); LEA = hexc('#2e2a29'); HAIR = hexc('#b4aba0'); SCALE_ = hexc('#a19e9b'); WOOD = hexc('#a89b8a'); SKIN = hexc('#c9a796')
def silver(p, seed=0, tone=1., gold=None, line=None):
    """old moon silver: soft clouds, fine scratches; gold = 0..1 mask of the pale gold ridges, line = 0..1 dark in the grooves"""
    s = p.v; big = fbm(s, 11, 4, seed); mid = fbm(s, 38, 4, seed+3); fine = fbm(s*A(1, 1, .35), 160, 2, seed+4); push(p, .10*mid+.05*fbm(s, 70, 3, seed+7)); t = yrsa.paint(p, 'stahl', .30, seed)**.45
    p.col = SILVER*tone*np.clip(1+.26*big+.20*mid+.08*fine, .4, 1.6)[:, None]*t; film = sst(.05, .55, fbm(s, 9, 4, seed+9)+.35*mid); p.col = lerp(p.col, p.col*A(.84, .82, .79), (.55*film)[:, None])
    p.rough = np.clip(.40+.10*mid+.14*film, .28, .8); p.metal[:] = .55; p.team[:] = 0; p.mat = 'silver'
    if line is not None: p.col = lerp(p.col, GRIME, (.55*np.clip(line, 0, 1))[:, None]); p.rough = np.clip(p.rough+.2*line, 0, .9)
    cv = p.curv(3); cv = cv/(np.percentile(np.abs(cv), 90)+1e-9); deep = sst(.10, 1.1, -cv); p.col = p.col*lerp(.90, .74, sst(-.25, .5, big+.5*mid))[:, None]; p.col = lerp(p.col, p.col*A(.35, .345, .34), (.80*deep)[:, None]); p.rough = np.clip(p.rough+.16*deep, 0, .9)
    p.wear(PALE, .50, 3.4, .32, .60, 45)
    if gold is not None: g = np.clip(gold, 0, 1)[:, None]; p.col = lerp(p.col, GOLD*tone*np.clip(1+.25*mid, .6, 1.4)[:, None]*(1+.25*np.clip(p.curv(2)*2, -1, 1))[:, None], g*.92); p.rough = lerp(p.rough, .36, g[:, 0]); p.metal = lerp(p.metal, .6, g[:, 0])
    return p
def velvet(p, seed=0, thread=None, dark=1., team=1., fold=None):
    s = p.v; nap = fbm(s*A(1, 1, .5), 120, 3, seed)*.5+.5*fbm(s, 14, 4, seed+2); her = np.abs(((s[:, 1]*95) % 2)-1)*.5; her = np.sin((s[:, 2]*150+her*9)*2*np.pi*.5)
    crush = sst(-.35, .45, fbm(s*A(1, 1, .45), 30, 4, seed+5)); pile = fbm(s*A(1, 1, .22), 190, 3, seed+8); push(p, .16*fbm(s, 220, 2, seed)+.05*her+.16*pile+.55*(crush-.5)); fo = np.zeros(len(s)) if fold is None else np.clip(fold, -1, 1); p.col = GREEN*dark*np.clip((.78+.10*crush+.22*nap+.10*her+.42*pile)*(1+.70*fo), .16, 2.6)[:, None]; cv = p.curv(3); cv = cv/(np.percentile(np.abs(cv), 92)+1e-9); worn = sst(.35, 1.2, cv+.55*fbm(s, 26, 3, seed+11))*.55; p.col = p.col*np.clip(1-.38*sst(.2, 1.2, -cv)+.16*fbm(s, 5, 3, seed+12), .3, 1.4)[:, None]; p.col = lerp(p.col, hexc('#5b625c')*(.8+.35*pile)[:, None], worn[:, None]); p.rough = np.full(len(s), .90); p.metal[:] = 0; p.team = np.full(len(s), float(team))*(1-.35*worn); p.mat = 'velvet'
    if thread is not None:
        g = np.clip(thread, 0, 1); q = sst(.12, .45, g); tw = .5+.5*np.sin((s[:, 0]+s[:, 1])*1900+s[:, 2]*2600); p.col = lerp(p.col, THREAD*(.80+.30*g*(.6+.4*tw))[:, None]*np.clip(1+.3*fbm(s, 60, 3, 4), .5, 1.4)[:, None], q[:, None]); p.team = p.team*(1-q); p.rough = lerp(p.rough, .58, q); p.metal = .35*q
    return p
def leather(p, seed=0, k=1.): yrsa.leather(p, LEA, seed, k); return p
def rim(e, w=2.6, h=1.3): return h*np.sqrt(np.clip(1-((e-w/2)/(w/2))**2, 0, 1))-.45*g_(e-w-.7, .7)
def rimmask(e, w=2.6): return sst(w+.15, w-.35, e)
# scales, one lying over the next like roof tiles; U, V in scale units
def scales(U, V, seed=0):
    H = np.zeros(U.shape); ID = np.zeros(U.shape); r0 = np.floor(V)
    for k in (0, 1, 2):
        r = r0-k; b = (V-r); cx = np.round(U-.5*(r % 2))+.5*(r % 2); a = np.abs(U-cx); w = .56*np.sqrt(np.clip(1-np.clip((b-.75)/1.02, 0, 1)**2.2, 0, 1)); inn = sst(0, .07, w-a); j = np.sin(cx*12.99+r*78.2+seed)*.5; h = inn*(.35+.30*b+(.30-.9*a*a)*.8+.10*np.exp(-(a/.06)**2)+.06*j); ID = np.where(h > H, j, ID); H = np.maximum(H, h)
    return H, ID
def scaled(p, H, ID, seed=0, tone=1.):
    n = len(p.v); H = H if len(H) == n else np.r_[H, 0*H]; ID = ID if len(ID) == n else np.r_[ID, 0*ID]; q = sst(.25, .75, H); s = p.v; p.col = lerp(GRIME*.55, SCALE_*tone*(1+.30*ID[:]+.20*fbm(s, 40, 3, seed))[:, None], q[:, None]); p.rough = .44+.2*(1-q); p.metal[:] = .55; p.team[:] = 0; p.mat = 'scale'; p.wear(PALE, .35, 3., .35, .4, 60); return p
# ------------------------------------------------------------------ torso
TY = [150, 165, 178, 190, 205, 220, 235, 250, 265, 280, 295, 310, 325, 340, 360, 385]
TW = [ 24,  27,  34,  44,  46,  46,  44.5, 40, 35, 31.5, 32,  37,  46,  51,  56,  62]
TF = [ 20,  23,  29,  37,  44,  49,  50,  46,  40,  36,  35,  37,  40,  43,  46,  49]
TB = [ 24,  27,  33,  39,  42,  42,  40,  36,  31,  27,  27,  30,  34,  38,  42,  45]
def torso(t, y, o=0.):
    t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); c, s = np.cos(t), np.sin(t); f = np.where(c > 0, crv(y, TY, TF), crv(y, TY, TB))+o; w = crv(y, TY, TW)+o; e = 2.25; r = (np.abs(c/f)**e+np.abs(s/w)**e)**(-1/e); return P3(r*c, r*s, y)
MID = P3(0, 0, 245)
def leafveins(top, bot, N, reach, W, up=.9, w=.95):
    """pairs of curved veins that leave a middle rib and sweep upwards and out: reach(k) = how far out"""
    S = []
    for k in range(N):
        y0 = lerp(bot, top, (k+.3)/N); d1, y1 = reach(k/(N-1));
        for sg in (1, -1): c = spl2([(0, y0), (sg*d1*.22, y0-(y0-y1)*.42), (sg*d1*.62, y0-(y0-y1)*.80), (sg*d1, y1)]); S.append((c, taper(len(c), w, w*.55)))
    return S
def cuirass():
    for back in (0, 1):
        q, v = grid(820, 820, -1, 1); a = np.abs(q); top = np.interp(a, [0, .12, .35, .6, .8, 1], [203, 196, 189, 185.5, 184, 184]) if not back else np.interp(a, [0, .4, 1], [184, 183, 184])
        bot = crv(a, [0, .10, .25, .42, .62, .85, 1], [303, 297, 287, 281.5, 283, 288, 290]) if not back else crv(a, [0, .3, 1], [298, 288, 290])
        y = lerp(top, bot, v); T = np.interp(y, [184, 196, 212, 228, 242, 254, 290], [.95, .92, .98, 1.12, 1.36, 1.60, 1.60]); t = q*T; P = torso(np.pi-t if back else t, y); d = P[..., 1]/K; X = np.stack([d, y], -1)
        bust = 0 if back else 7.5*g_(np.abs(d)-20, 14)*g_(y-229, 17)-3.*g_(d, 7)*g_(y-226, 20); e = edges(P); S = [(np.array([(0, 203), (0, 303)]), np.array([1.7, 1.2]))]
        if back: S += leafveins(214, 296, 6, lambda f: (lerp(26, 37, min(1, f*1.6)), lerp(270, 193, f**.85)), None, w=.95)
        else:
            L_ = [([(0, 214), (12.6, 201), (22, 192), (30, 186)], 1.25), ([(0, 221), (12, 208), (23, 199), (36, 194)], .9), ([(1, 240), (5, 231), (14, 217), (24, 210), (38, 206)], .9), ([(1, 278), (6, 264), (15, 245), (24, 232), (34, 224), (44, 221)], 1.), ([(1, 291), (9, 279), (19, 264), (30, 253), (42, 247)], .95), ([(15, 245), (20, 246), (26, 241), (29, 234)], .6), ([(1, 254), (6, 246), (8, 238), (13, 233)], .6), ([(36, 212), (24, 222), (18.5, 234), (19, 248), (27, 259), (37, 264)], .8), ([(19, 264), (23, 268), (30, 268), (36, 272)], .65), ([(9, 279), (15, 281), (23, 276), (30, 277)], .65), ([(6, 264), (12, 262), (17, 256)], .5)]
            for sg in (1, -1):
                for c, w in L_: c = spl2([(sg*d_, y_) for d_, y_ in c]); S.append((c, taper(len(c), w*1.1, w*.6)))
        ve = strokes(X, S); H = bust+rim(e, 3., 1.5)+1.35*ve*(e > 2.4); near = np.clip(strokes(X, [(c, np.asarray(w)+1.6) for c, w in S])-ve, 0, 1); H = H-.35*near*(e > 3)
        p = sheet(P, 3.0*K, H*K, c=MID, bone='chest', name='cuirass'); add(silver(p, 10+back, 1., two(np.maximum(rimmask(e, 3.), sst(.25, .6, ve)), 0), two(near*.8, 0)))
def belly():
    t, v = grid(900, 420, -np.pi, np.pi, wrap=True); y = lerp(262., 345., v); P = torso(t, y, -1.6); lu, lv = arcs(P); H, I = scales(t/(2*np.pi)*34, lv/5.0, 1); add(scaled(sheet(P, 2*K, 1.5*H*K, wu=True, c=MID, bone=['spine', 'hips'], name='mail'), np.ravel(H), np.ravel(I)*1., 3)); parts[-1].wf = 'torso'
    t, v = grid(500, 300, -np.pi, np.pi, wrap=True); P = torso(t, lerp(200., 268., v), -3.); H, I = scales(t/(2*np.pi)*46, arcs(P)[1]/4.2, 2); add(scaled(sheet(P, 2*K, 1.0*H*K, wu=True, c=MID, bone='chest', name='mail'), np.ravel(H), np.ravel(I), 4, .75)); parts[-1].wf = 'torso'
def collar():
    # yoke: green strip between two pale ribs that runs from the shoulders into a V on the breastbone
    q, v = grid(900, 170, -np.pi, np.pi, wrap=True); a = np.abs(q); lo = crv(a, [0, .15, .45, .9, 1.4, 2.2, np.pi], [207, 201, 193, 187, 184, 184, 185]); hi = crv(a, [0, .15, .45, .9, 1.4, 2.2, np.pi], [195, 189, 180, 173, 170, 169, 169]); y = lerp(hi, lo, v); P = torso(q, y, lerp(2.6, 2.2, v)); lu, lv = arcs(P); e = edges(P, True); w = lv[:, -1:]; L = lu[-1].max()
    ve = strokes(np.stack([lu, lv/w*11], -1), vine(L, 11., 21., 3)); ve = ve*(e > 2.4); m = rimmask(e, 2.6); p = sheet(P, 2.6*K, (rim(e, 2.6, 1.3)+.7*ve)*K, wu=True, c=MID, bone='chest', name='yoke'); velvet(p, 21, two(ve*.9, 0), .9); metal_rim(p, two(m, 0)); add(p)
    for k in (1, -1):      # standing collar, open in a narrow V
        s, v = grid(620, 420, 0, 1); g0 = lerp(.40, .05, v**.8); th = g0+(np.pi+.01-g0)*s; top = crv(np.minimum(th, np.pi), [0, .4, .8, 1.3, 2., np.pi], [150, 151, 153, 155, 155, 153]); foot = crv(np.minimum(th, np.pi), [0, .4, .9, 1.5, 2.2, np.pi], [197, 184, 175, 171, 170, 170]); y = lerp(top, foot, v); r = lerp(24.6, 27.5, v**1.3)+2.5*(1-v)**3; f0 = lerp(-1., 2.5*(np.cos(th) > 0)*np.cos(th), v)
        P = P3(f0+r*np.cos(th)*1.02, k*r*np.sin(th), y); lu, lv = arcs(P); e = edges(P); e = np.where((s > .5), edges(P, sides='v'), e); X = np.stack([lu, lv], -1); S = willow([(9, 40), (11, 26), (18, 14), (27, 8)], 6, 7.5, 1.05, 5)+willow([(24, 34), (32, 22), (43, 12), (56, 8)], 6, 7.5, 1.05, 6)+willow([(46, 26), (56, 18), (70, 11), (84, 8)], 6, 7, 1., 7)
        ve = strokes(X, S)*(e > 2.8); m = rimmask(e, 2.4); p = sheet(P, 2.6*K, (rim(e, 2.4, 1.2)*(v < .97)+.8*ve)*K, c=P3(0, 0, 160), bone='neck', name='collar'); velvet(p, 23, two(ve, 0), 1.); metal_rim(p, two(m, 0)); p.wf = 'collar'; add(p)
    t, v = grid(300, 160, -np.pi, np.pi, wrap=True); r = lerp(22.2, 25., v); add(velvet(sheet(P3(r*np.cos(t)-lerp(1, -1, v), r*np.sin(t), lerp(crv(np.abs(t), [0, .3, .7, np.pi], [182, 170, 156, 155]), 192., v)), 1.6*K, wu=True, c=P3(0, 0, 160), bone='neck', name='under'), 24, None, .55, 0.)); parts[-1].wf = 'collar'
def metal_rim(p, m):
    m = np.clip(m, 0, 1); s = p.v; p.col = lerp(p.col, PALE*.92*np.clip(1+.25*fbm(s, 40, 3, 5), .6, 1.4)[:, None], m[:, None]); p.metal = lerp(p.metal, .65, m); p.rough = lerp(p.rough, .42, m); p.team = p.team*(1-m); return p
# ------------------------------------------------------------------ shoulders: leaves of silver, each one a petal wrapped round the arm
def petal(mid, W, drop, sg, seed, bone, tone=1., arm=.5, xc=-9., gold=1., nv=5, th=2.7, tipup=0., yaw=0., sink=0.):
    """mid: (d, y) line of the ridge from the neck to the tip; W: half widths front/back along it (pixels); drop: how far the borders hang below the ridge"""
    M = np.asarray(mid, float); c = spl2(M, 40); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([T[:, 1], -T[:, 0]], 1); N = N*np.sign((N[len(N)//2]@[.6, -.8]))
    u, v = grid(330, 420, -1, 1); s = v**1.05; f = lambda A_: np.interp(s*l[-1], l, A_); prof = crv(s, [0, .10, .32, .58, .80, .93, 1], [.60, .86, 1., .84, .48, .21, .0]).clip(0)
    Wf = W[0]*prof; Wb = W[1]*prof; w = np.where(u > 0, Wf, Wb); an = u*.95; k = 1/math.sin(.95); x = w*np.sin(an)*k; h = -(1-np.cos(an))/(1-math.cos(.95))*drop*prof**1.1
    back = -s*tipback(seed); d = f(c[:, 0])+f(N[:, 0])*h; y = f(c[:, 1])+f(N[:, 1])*h-tipup*sst(.75, 1., s)*4; xx = xc+x+back; dd = d-46; ca, sa = math.cos(yaw), math.sin(yaw); xx, dd = (xx+6)*ca+dd*sa-6, dd*ca-(xx+6)*sa; y = y+sink*(1-.5*s); P = P3(xx, sg*(dd+46), y); lu, lv = arcs(P); e = edges(P); L = l[-1]; X = np.stack([u*W[0]*1.15*prof.clip(.12), s*L], -1)
    S = [(np.array([(0, 2), (0, L*.97)]), np.array([1.35, .6]))]
    for j in range(nv):
        a = L*(.02+.60*j/nv); k = .35+.16*(j % 3)
        for q in (1, -1): b_ = a+(.05*L if q > 0 else 0); cc = spl2([(0, b_), (q*W[0]*k*.45, b_+L*.10), (q*W[0]*k*.95, b_+L*.24), (q*W[0]*k*1.1, min(b_+L*.42, L*.97))]); S.append((cc, taper(len(cc), .85, .35)))
    ve = strokes(X, S)*sst(1.6, 3., e); near = np.clip(strokes(X, [(q, np.asarray(ww)+1.5) for q, ww in S])*sst(1.6, 3., e)-ve, 0, 1)
    p = sheet(P, th*K, (rim(e, 2.9, 1.5)+1.1*ve-.3*near)*K, c=P3(xc, sg*45, 262), bone=['chest', 'arm'+('L' if sg > 0 else 'R')], name='petal'); silver(p, seed, tone, two(np.maximum(rimmask(e, 2.9), sst(.25, .6, ve)*.85)*gold, 0), two(near*.7, 0)); p.arm = arm; p.wf = 'petal'; return p
def tipback(seed): return 5+3*math.sin(seed*2.3)
def shoulders():
    # her right: five long leaves that stand out like a folded wing; her left: closer, smaller plates
    R = [([(40, 205), (62, 208), (87, 226), (107, 252), (122, 284)], (30, 27), 17, .97), ([(38, 198), (62, 197), (90, 209), (108, 229), (121, 258)], (33, 30), 17, .60), ([(37, 192), (60, 188), (88, 195), (107, 211), (119, 235)], (34, 31), 16, .80), ([(36, 186), (58, 180), (82, 181), (101, 190), (115, 205)], (32, 30), 15, .55), ([(33, 182), (48, 175), (62, 171), (76, 170), (90, 172)], (19, 20), 12, .25)]
    if NEU:        # stand 6: the leaves lie along the slope of the shoulder as painted, the tips no longer stand out
        T_ = {0: [(40, 203), (63, 203), (89, 220), (110, 248), (123, 281)], 2: [(37, 191), (60, 188), (85, 201), (103, 224), (113, 252)], 3: [(36, 184), (57, 179), (81, 186), (99, 203), (110, 227)], 4: [(33, 179), (48, 172), (64, 172), (79, 178), (92, 191)]}
        R = [(T_.get(i, m), *r) for i, (m, *r) in enumerate(R)]
    L = R
    for sg, Q_ in ((-1, R), (1, L)):
        for i, (m, W, dr, arm) in enumerate(Q_):
            t = 1.-.03*(len(Q_)-1-i); c_ = np.asarray(m, float)
            if i == 1: continue
            c_ = c_[0]+(c_-c_[0])*A(.80, .84)
            if i == 4: add(petal(c_, W, dr, sg, 40+i, None, t, arm, nv=4)); continue
            for j, (yw, sk, k_) in enumerate(((.60, 5., .93), (-.60, 5., .93), (0., 0., 1.))):      # three broad flat leaves lie close round the shoulder in every layer
                q_ = c_.copy(); q_[1:] = c_[0]+(c_[1:]-c_[0])*k_; add(petal(q_, (W[0]*.72, W[1]*.72), dr*.85, sg, 40+i*7, None, t*(.97+.02*j), arm, nv=5, th=1.9, yaw=yw+(.10 if i % 2 else -.04), sink=sk-1.*j))
# ------------------------------------------------------------------ arms
SH = A(-3., 48., 202.); EL = A(-9., 103., 300.); WR_ = A(-2., 150., 382.); FI = A(1., 160., 434.)       # f, d, y of the left arm
def m3(q): return P3(*q)
def armframe(a, b): d = nrm(m3(b)-m3(a)); out = nrm(A(0, 1, .55)-d*(A(0, 1, .55)@d)); fr = np.cross(out, d); fr = fr if fr[0] > 0 else -fr; return d, out, fr
def limb(a, b, ang, l, rf, rs, ext=0.):
    """ang 0 = outside, pi/2 = front; l 0..1 from a to b"""
    d, o, fr = armframe(a, b); c = m3(a)+(m3(b)-m3(a))*l[..., None]; return c+(o*(np.cos(ang)*rs*K)[..., None]+fr*(np.sin(ang)*rf*K)[..., None])
def arm(sg):
    n = 'L' if sg > 0 else 'R'; fl = lambda P: P*[1, sg, 1]
    for a_, b_, ra, c0, dens in ((SH, EL, [17., 16., 14.2, 13., 12.8], .5, 420), (EL, WR_, [12.8, 12.6, 11.6, 10.4, 9.6], .5, 420)):
        a, v = grid(420, dens, -np.pi, np.pi, wrap=True); l = lerp(-.02, 1.02, v); r = crv(l, [-.02, .15, .5, .85, 1.02], ra); Lg = np.linalg.norm(m3(b_)-m3(a_))/K; fold = .8*np.sin(l*Lg*.40+1.7*np.cos(a))+.4*np.sin(l*Lg*.7+2*np.sin(a)); P = fl(limb(a_, b_, a, l, r, r)); p = sheet(P, 1.6*K, fold*K, wu=True, c=m3(lerp(a_, b_, .5))*[1, sg, 1], bone=['arm'+n, 'fore'+n], name='sleeve'); velvet(p, 9, None, .8); p.wf = 'arm'; add(p)
    FL = np.linalg.norm(m3(WR_)-m3(EL))/K; a, v = grid(460, 200, -np.pi, np.pi, wrap=True); l = lerp(.76-.03*np.exp(-(a/.6)**2), 1.03, v); r = crv(l, [.7, .85, .97, 1.05], [14., 12.6, 11.4, 12.6]); P = fl(limb(EL, WR_, a, l, r, r)); e = edges(P, True); X = np.stack([a*12, l*FL], -1); S = []
    for k in range(9): x0 = (k-4)*2*np.pi*12/9; S += [leaf((x0-3, FL*.97), (.35, -1), 15, 1.6, .25), leaf((x0+3, FL*.84), (-.35, -1), 9, 1.1, .25)]
    ve = strokes(X, S)*(e > 2.6); p = sheet(P, 2.4*K, (rim(e, 2.6, 1.5)+.9*ve)*K, wu=True, c=m3(lerp(EL, WR_, .9))*[1, sg, 1], bone='fore'+n, name='cuff'); add(silver(p, 62, 1.02, two(np.maximum(rimmask(e, 2.6), ve*.9), 0)))
def loop(K_, q):
    """closed curve through the given points, q 0..1"""
    A_ = np.asarray(K_, float); n = len(A_); x = q*n; i = np.floor(x).astype(int); t = (x-i)[..., None]; g = lambda j: A_[(i+j) % n]; p0, p1, p2, p3 = g(-1), g(0), g(1), g(2); return .5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
MOUTH = [(-3, 146, 352), (12, 138, 372), (22, 123, 418), (25, 107, 466), (18, 98, 510), (2, 108, 562), (-26, 127, 612), (-38, 149, 580), (-39, 162, 508), (-33, 164, 440), (-20, 156, 384)]      # hem of the wide sleeve (f, d, y): front edge cut back, the tip hangs behind
ROOT_ = [(-6, 55, 183), (9, 57, 190), (17, 58, 206), (18, 58, 226), (14, 58, 246), (4, 60, 262), (-10, 62, 268), (-22, 64, 258), (-29, 64, 238), (-28, 62, 214), (-20, 58, 192)]
def widesleeve(sg):
    n = 'L' if sg > 0 else 'R'; q, v = grid(1500, 900, 0, 1); A0, A1 = loop(ROOT_, q), loop(MOUTH, q); low = np.sin(np.pi*q)**2; t = v[..., None]; w = lerp(v, v**1.35, low)[..., None]; X = A0*(1-w)+A1*w; el = np.sin(np.pi*np.clip(v, 0, 1)); X[..., 0] += -5*el*(1-low); X[..., 2] += 13*el*low
    X[..., 2] += -6*el*(1-low)*.6; P = P3(X[..., 0], X[..., 1], X[..., 2]); N = gnormals(P); c = P.mean((0, 1)); N = N*np.sign((N*(P-c)).sum())
    # hanging folds: long ones from the shoulder to the hem, curved ones that sag between shoulder and wrist
    y = X[..., 2]; h = np.clip((y-(200+165*v))/170, 0, 1); F1 = 7.*np.sin(q*2*np.pi*6.5+1.0*np.sin(v*4)+.8*np.sin(q*17))*sst(.12, .8, v)*sst(.02, .25, low)+3.0*np.sin(q*2*np.pi*12+2+v*2)*sst(.5, 1., v)*sst(.05, .3, low); z = y+26*np.cos((v-.55)*3.); z = z+9*fbm(P*A(1, 1, .5), 5, 3, 77); F2 = (1.7*(1-np.abs(np.sin(z*.045+.5*np.sin(q*7+1))))**3+.3*(1-np.abs(np.sin(z*.085+1.1*np.sin(q*5)+v*2)))**4-.7)*sst(.08, .3, v)*sst(1., .80, v)*sst(.0, .12, low); F3 = (1.5*np.sin(q*2*np.pi*21+2.*np.sin(v*6)+3*np.sin(q*9))*sst(.2, .6, v)+.8*(1-np.abs(np.sin(z*.07+2.6*np.sin(q*4+1)+v*2)))**2*sst(.95, .5, v)*sst(.10, .3, v))*sst(.02, .2, low); F2 = F2+F3; P = P+N*((F1+F2)*K)[..., None]; P = P*[1, sg, 1]
    tw = lambda lu, lv, U, V: strokes(np.stack([lu, V], -1), willow([(18+0*lu[-1].max(), 17), (120, 18), (230, 17), (lu[:, -1].max()*.47, 18)], 10., 14., 1.5, 91, ang=40)+willow([(lu[:, -1].max()-18, 17), (lu[:, -1].max()*.75, 18), (lu[:, -1].max()*.56, 18)], 10., 14., 1.5, 92, ang=40))
    p = bordered(P, ('v1',), 9., 110+sg, tw, 1., 'fore'+n, 'wide', 2.2, P3(-8, sg*125, 420), None, 14., fold=(F1+F2)/8.); p.wf = 'wide'; p.sg = sg; add(p)
STD = 35.
def frontf(d, y):
    d, y = np.broadcast_arrays(np.abs(np.asarray(d, float)), np.asarray(y, float)); e = 2.3; ft = crv(y, TY, TF)*(1-np.clip(d/crv(y, TY, TW), 0, .97)**2.25)**(1/2.25); fs = crv(np.maximum(y, 300), SK_Y, SK_F)*(1-np.clip(d/crv(np.maximum(y, 300), SK_Y, SK_W), 0, .97)**2.35)**(1/2.35); u = sst(292, 330, y); return lerp(ft, fs, u)
def stole():
    for sg in (1, -1):
        u, v = grid(260, 1500, -1, 1); y = lerp(182., 558., v); hw = lerp(11.5, 15.5, v); dc = np.interp(y, [182, 230, 300, 360, 558], [33, 37, 32, 32, 36]); d = dc+u*hw; f0 = frontf(np.minimum(d, 42+0*d), y); fmin = frontf(np.maximum(dc-hw*.8, 5), y); lift = 5.+9.5*np.exp(-((y-322)/30)**2)+4*sst(200, 240, y)*sst(300, 262, y); f = lerp(f0, fmin, .62)+lift+1.0*np.sin(y*.045+sg)+.8*u*np.sin(y*.03); f = np.maximum(f, np.interp(y, [330, 420, 558], [55, 62, 71])*sst(330, 420, y)); P = P3(f, sg*d, y)
        lu, lv = arcs(P); W = lu[-1].mean(); e = edges(P); tw = willow([(W/2, 8), (W/2+1.5, 90), (W/2-1.5, 180), (W/2+1, 270), (W/2, lv.max()-12)], 9.5, 13.5, 1.6, 131+sg, ang=38); ve = strokes(np.stack([lu, lv], -1), tw)*(e > 3.4); m = rimmask(e, 2.2); wv = np.sin(lu*2.6)*np.sin(lv*2.6); p = sheet(P, 2.4*K, (rim(e, 2.4, 1.2)+1.35*ve+.10*wv)*K, c=P3(0, 0, 370), bone='chest', name='stole'); n = len(p.v)//2; s_ = p.v; g = two(np.maximum(m, ve), 0); base = hexc('#8f8a82'); p.col = lerp(base*np.clip(1+.22*fbm(s_, 30, 4, 7)+.10*two(wv, 0), .5, 1.5)[:, None], PALE*1.02*np.clip(1+.2*fbm(s_, 60, 3, 3), .6, 1.4)[:, None], (g*.92)[:, None]); near = np.clip(two(strokes(np.stack([lu, lv], -1), [(c, np.asarray(w)+1.6) for c, w in tw])-ve, 0), 0, 1); p.col *= (1-.42*near)[:, None]; p.col[n:] *= .5; p.rough = lerp(.72, .42, g); p.metal = .25+.35*g; p.team[:] = 0; p.mat = 'silver'; p.wf = 'stole'; add(p)
def hands(curl=(0., 0.)):
    iva.K = iva_K; iva.WR = m3(WR_)+nrm(m3(WR_)-m3(EL))*.012; iva.FIN = m3(FI)
    for i, s in enumerate('LR'):
        p = iva.hand('L', curl[i]); p.v = iva.WR+(p.v-iva.WR)*1.04; f = .75; lum = p.col.mean(1, keepdims=True)/iva.SKIN.mean(); p.col = np.clip(SKIN*lerp(1., lum, .7)*(p.col/p.col.mean(1, keepdims=True)/(iva.SKIN/iva.SKIN.mean()))**.8, 0, 1); p.team[:] = 0; p.metal[:] = 0; p.name = 'hand'; p.mat = 'skin'; add(p if s == 'L' else p.mirror())
# ------------------------------------------------------------------ coat
SK_Y = [300, 312, 325, 345, 365, 390, 430, 480, 540, 600, 660, 712]
SK_W = [ 33.5, 40, 49, 57,  64,  71,  80,  87,  93,  98, 102, 105]
SK_F = [ 38, 42, 46, 51,  55,  58,  61,  63,  64,  64,  64,  64]
SK_B = [ 30, 34, 37, 41,  45,  48,  52,  55,  58,  60,  62,  63]
def skirt(t, y, o=0.):
    t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); c, s = np.cos(t), np.sin(t); f = np.where(c > 0, crv(y, SK_Y, SK_F), crv(y, SK_Y, SK_B))+o; w = crv(y, SK_Y, SK_W)+o; e = 2.35; r = (np.abs(c/f)**e+np.abs(s/w)**e)**(-1/e); return P3(r*c, r*s, y)
_a = np.linspace(0, np.pi/2, 400)
def ang(d, y):
    """angle on the front of the skirt for a distance d from the middle at height y"""
    d, y = np.broadcast_arrays(np.asarray(d, float), np.asarray(y, float)); ys = np.linspace(300, 712, 42); T = np.array([pix(skirt(_a, q))[1] for q in ys]); i = np.clip((y-300)/(412)*41, 0, 40.999); k = i.astype(int); f = i-k; a = np.empty(d.shape); D = np.abs(d)
    for j in np.unique(k): m = k == j; lo = np.interp(D[m], T[j], _a); hi = np.interp(D[m], T[j+1], _a); a[m] = lerp(lo, hi, f[m])
    return np.sign(d)*a
def bordered(P, sides, bw, seed, twigs=(), dark=1., bone='hips', name='coat', th=2.2, c=None, relief=None, per=15., hem=None, fold=None):
    """cloth panel with an embroidered border: sides = which edges (u0 u1 v0 v1) carry it; twigs = strokes in (pixels from u0, pixels from v0)"""
    lu, lv = arcs(P); E = dict(u0=lu, u1=lu[-1:]-lu, v0=lv, v1=lv[:, -1:]-lv); T = np.zeros(lu.shape); H = np.zeros(lu.shape); hem = hem or bw; dm = np.full(lu.shape, 1e3); al = np.zeros(lu.shape); wid = np.full(lu.shape, bw, float)
    for k in sides:                         # nearest bordered edge wins, so that corners are mitred
        w = hem if k == 'v1' else bw; e = E[k]/w; m = e < dm; dm = np.where(m, e, dm); al = np.where(m, lv if k[0] == 'u' else lu, al); wid = np.where(m, w, wid)
    e = dm*wid; inside = dm < 1; bw = bw*.88; hem = hem*.88; vh = 10.; S = [(c_, np.asarray(w_)*.80) for c_, w_ in vine(max(lu.max(), lv.max())+4, vh, per, seed)]; r = 1.5; ve = strokes(np.stack([al, (e-r)/(wid-2*r)*vh], -1), S)*sst(r, r+.6, e)*sst(wid-r, wid-r-.6, e); line = np.maximum(np.sqrt(np.clip(1-((e-r*.5)/(r*.5))**2, 0, 1)), np.sqrt(np.clip(1-((e-wid+r*.5)/(r*.5))**2, 0, 1)))*(dm < 1.02); b = np.where(inside, np.maximum(ve, line), 0)
    tw = twigs(lu, lv, E['u1'], E['v1'])*(dm > 1.05) if callable(twigs) else strokes(np.stack([lu, lv], -1), list(twigs))*(dm > 1.05) if len(twigs) else 0*lu; g = np.maximum(b, tw); H = .50*b+.70*tw+.18*inside+(0 if relief is None else relief); p = sheet(P, th*K, H*K, c=c if c is not None else P3(0, 0, np.nan_to_num(500.)), bone=bone, name=name); velvet(p, seed, two(g, 0), dark, 1., None if fold is None else two(fold, 0))
    n = len(p.v)//2; p.col[:n] *= (1-.45*(inside & (g < .2)).ravel())[:, None]; p.col[n:] *= .42; return p
CEN = P3(0, 0, 520)
def coat():
    # two front panels, long to the ankles
    for sg in (1, -1):
        u, v = grid(760, 1500, 0, 1); y = lerp(318., 708., v); di = np.interp(y, [318, 345, 500, 600, 708], [13, 16, 27, 31.5, 36]); do = np.interp(y, [318, 345, 430, 500, 600, 708], [44, 52, 74, 86, 95, 102.5]); y = y+np.interp(u, [0, .5, 1], [1.5, 0, -4.])*sst(500, 708, y); wav = 1.7*(2.0*np.sin(u*7.5+.6+sg*.5)+1.2*np.sin(u*13+y*.012))*sst(380, 700, y); P = skirt(ang(sg*lerp(di, do, u), y), y, 3.4+wav+2.5*u*(1-u)*4*sst(400, 700, y)); lu, lv = arcs(P); W = lu[-1].mean()
        tw = willow([(17+0*W, 8), (24, 70), (34, 140), (38, 215), (45, 300), (44, 352)], 10.6, 17.5, 1.45, 31+sg, ang=36)+willow([(22, 52), (15+12, 110), (22+6, 165), (24, 225)][0:4], 10.6, 15., 1.3, 33+sg, ang=36)
        p = bordered(P, ('u0', 'u1', 'v1'), 13.5, 70+sg, tw, 1., 'hips', 'coat', 2.4, CEN, None, 19., hem=20.); p.wf = 'coat'; add(p)
    # sides and back under the cape
    for sg in (1, -1):
        u, v = grid(900, 900, 0, 1); y = lerp(322., 706., v); a0 = ang(np.interp(y, [322, 500, 706], [38, 76, 90]), y); a1 = np.interp(y, [322, 420, 706], [np.pi, np.pi-.02, np.pi-.32]); a = lerp(a0, a1, u); f = 1.4*(2.6*np.sin(a*15+.4)+1.6*np.sin(a*27+1.7))*sst(330, 640, y)*np.interp(u, [0, .04, .95, 1], [.2, 1, 1, .4]); P = skirt(sg*a, y, 0.+f); p = bordered(P, ('v1', 'u1'), 9., 74+sg, willow([(34, 40), (38, 150), (43, 260), (46, 350)], 9, 14, 1.2, 41, ang=36), .92, 'hips', 'coat', 2., CEN, None, 19., 18.); p.wf = 'coat'; add(p)
    # short overskirt: starts under the belt and falls away to the sides in a long slanting border
    for sg in (1, -1):
        u, v = grid(900, 460, 0, 1); a = lerp(.12, np.pi, u); d = np.sin(a); hem = crv(a, [.12, .32, .62, .95, 1.25, 1.7, 2.4, np.pi], [338, 352, 382, 411, 430, 436, 424, 418]); y = lerp(309., hem, v); f = 1.5*(1.4*np.sin(a*11+.3)+.9*np.sin(a*21))*sst(330, 430, y)*sst(0, .1, u); P = skirt(sg*a, y, lerp(3., 8., v)+f); lu, lv = arcs(P)
        tw = willow([(64, 14), (72, 40), (83, 62), (92, 84)], 8, 12.5, 1.1, 51+sg)+willow([(120, 10), (124, 40), (128, 82)], 8, 12.5, 1.1, 53+sg); p = bordered(P, ('u0', 'v1'), 12.5, 77+sg, tw, 1.03, 'hips', 'overskirt', 2.4, P3(0, 0, 370), None, 12.); p.wf = 'coat'; add(p)
    # lining: dark, closes the view from below and between the panels
    q, v = grid(500, 420, 0, 1); y = lerp(330., 694., v); a_ = ang(np.interp(y, [330, 500, 694], [30, 62, 80]), y); t = lerp(a_, 2*np.pi-a_, q); P = skirt(t, y, -6-1.5*np.cos(t*18)*sst(400, 690, y)); p = velvet(sheet(P, 1.6*K, wu=False, c=CEN, bone='hips', name='lining'), 79, None, .45, .6); p.wf = 'coat'; add(p)
def scaleskirt():
    """hanging strip of real, separate scales in the middle"""
    rows = 39; V = []; F_ = []; I = []; o = 0; na, nb = max(7, int(20*ek.Q)), max(8, int(24*ek.Q)); a, b = np.meshgrid(np.linspace(-1, 1, na), np.linspace(0, 1, nb), indexing='ij'); rg = np.random.default_rng(4)
    for r in range(rows):
        y0 = 322+r*5.7; w = np.interp(y0, [318, 345, 500, 560], [17, 20, 32, 36]); n = int(round(w*2/8.6)); xs = (np.arange(n+1)-n/2+(.5 if r % 2 else 0))*8.6
        for x in xs:
            if abs(x) > w: continue
            if y0 > 513+np.interp(abs(x), [0, 6, 20, 30], [0, 8, 24, 30]): continue
            hw = 5.1*np.sqrt(np.clip(1-np.clip((b-.36)/.64, 0, 1)**2.0, 0, 1))+.05; L = 13.2+rg.uniform(-.5, .5); d = x+a*hw+rg.uniform(-.25, .25); y = y0+b*L; off = -2.2+4.0*b+1.5*(1-a*a)*np.sin(np.pi*np.clip(b*1.1, 0, 1))**.6+rg.uniform(-.2, .2)+.35*np.exp(-(a/.12)**2)*(b > .1); tilt = rg.uniform(-.25, .25)*a; P = skirt(ang(d, np.clip(y, 300, 712)), y, off+tilt-1.); q = sheet(P, 1.3*K, None, c=CEN); V.append(q.v); F_.append(q.f+o); o += len(q.v); n_ = len(q.v)//2; sh = (.30+.75*sst(.22, .72, b)).ravel()*rg.uniform(.86, 1.1); I.append(np.r_[sh, sh*.4])
    p = Part(np.concatenate(V), np.concatenate(F_), (.5,)*3, bone='hips', name='scales'); sh = np.concatenate(I); p.col = SCALE_*1.2*(sh*(1+.18*fbm(p.v, 60, 3, 3)))[:, None]; p.rough[:] = .40; p.metal[:] = .72; p.mat = 'scale'; p.wear(PALE, .4, 2.5, .32, .3, 60); p.wf = 'strip'; add(p)
    u, v = grid(160, 420, -1, 1); y = lerp(318., 545., v); w = np.interp(y, [318, 345, 500, 560], [18, 22, 33, 34]); add(velvet(sheet(skirt(ang(u*w, y), y, -4.6), 1.4*K, c=CEN, bone='hips', name='lining'), 81, None, .4, 0.)); parts[-1].wf = 'strip'
# ------------------------------------------------------------------ belts
def belt():
    for j, (y0, tilt, hw, o, nm) in enumerate(((313., -10., 6.2, 5.2, 82), (327., 20., 7.6, 8.8, 83))):
        t, v = grid(1500, 150, -np.pi, np.pi, wrap=True); yc = y0+tilt*np.sin(t)+(-12 if j else -4)*(1-np.cos(t))/2; y = yc+hw*(2*v-1); P = skirt(t, np.maximum(y, 300), o)*[1, 1, 0]+P3(0, 0, y)*[0, 0, 1]; e = edges(P, True); lu, lv = arcs(P); X = np.stack([lu, lv], -1); L = lu.max(); ve = strokes(X, vine(L, 2*hw, 17, 9))*sst(2.6, 3.4, e)*0
        p = sheet(P, 3.2*K, (.9*rim(e, 1.7, .9)+.7*ve)*K, wu=True, c=P3(0, 0, y0), bone='hips', name='belt'); leather(p, nm, 1.25); m = np.maximum(rimmask(e, 1.7), sst(.25, .6, ve)); metal_rim(p, two(m*.95, 0)); add(p)
        if j:
            f = lambda d, dy, h: (lambda tt: skirt(tt, np.maximum(y0+tilt*np.sin(tt), 300), o+h)*[1, 1, 0]+P3(0, 0, y0+tilt*np.sin(tt)+dy)*[0, 0, 1])(np.asarray(d, float)/47.)
            q = np.linspace(0, 2*np.pi, 90); add(silver(tube(f(-3+12.5*np.cos(q), 11.5*np.sin(q)*np.abs(np.sin(q))**.25, 3.4), 1.9*K, 260, 20, bone='hips', name='buckle'), 84, 1.1, np.full(1, 1.))) if False else None
            c = np.stack([10.5*np.sign(np.cos(q))*np.abs(np.cos(q))**.62-2, 10.*np.sign(np.sin(q))*np.abs(np.sin(q))**.62], 1); p = tube(f(c[:, 0], c[:, 1], 4.), 1.5*K, 260, 18, bone='hips', name='buckle'); add(silver(p, 84, 1.1, np.full(len(p.v), .9)))
            c = np.array([(33, -7.5), (40, -8.5), (45, -7), (45.5, 0), (45, 7), (40, 8.5), (33, 7.5)]); p = tube(f(c[:, 0], c[:, 1], 3.6), 1.4*K, 120, 16, bone='hips', name='buckle'); add(silver(p, 86, 1.1, np.full(len(p.v), .9)))
            C = f(A(14, 20.5, 27, 52, 58), 0*A(1, 1, 1, 1, 1), 2.); add(yrsa.studs(C, nrm(C*[1, 1, 0]), 1.1*K/yrsa.K, 'hips', 87))
# ------------------------------------------------------------------ legs
LEGC = dict(y=[325, 400, 480, 545, 580, 610, 650, 690, 715, 735], d=[31, 28, 25, 24.5, 26.5, 30, 38, 47, 52, 54.5], f=[2, 4, 6, 6, 5, 1, -3, -6, -7, -7], rf=[34, 31, 26, 21.5, 20, 20.5, 19, 14.5, 13, 13.5], rd=[31, 28, 23.5, 19, 17.5, 18, 17, 13.2, 12, 12])
def leg(t, y, o=0.): a, b, c, e = (crv(y, LEGC['y'], LEGC[k]) for k in ('f', 'd', 'rf', 'rd')); return P3(a+(c+o)*np.cos(t), b+(e+o)*np.sin(t), y)
FT = dict(s=[0, .10, .22, .36, .5, .64, .78, .90, .97, 1.], f=[-29.5, -26, -16, -2, 12, 27, 41, 52, 59, 62], top=[752, 739, 729, 727, 735, 744.5, 751, 756.5, 760, 762.5], hw=[4, 10.5, 13.2, 14., 14.6, 15.8, 14.6, 9.5, 4.5, .6])
def legs():
    t, v = grid(620, 1500, -np.pi, np.pi, wrap=True); y = lerp(335., 728., v); P = leg(t, y); X = np.stack([t*17, y], -1); S = [(np.array([(0, 420), (0, 600), (0, 722)]), np.array([1.5, 1.4, 1.1]))]
    for k in range(11):
        y0 = 718-k*28.
        for q in (1, -1): cc = spl2([(0, y0), (q*5, y0-17), (q*13, y0-33), (q*24, y0-43), (q*36, y0-46), (q*48, y0-41)]); S.append((cc, taper(len(cc), 1.15, .75)))
    for q in (1, -1): S.append((np.array([(q*np.pi*17, 400), (q*np.pi*17, 722)]), 1.1))
    ve = strokes(X, S); near = np.clip(strokes(X, [(c, np.asarray(w)+1.7) for c, w in S])-ve, 0, 1); knee = 2.2*g_(t, .75)*g_(y-566, 20); cuff = 1.5*sst(676, 677.5, y+9*np.cos(t))-1.0*g_(y+9*np.cos(t)-675.5, .8)
    p = sheet(P, 2.6*K, (1.2*ve-.4*near+knee+cuff+.9*np.exp(-(t/.18)**2))*K, wu=True, c=P3(0, 40, 560), bone=['thighL', 'shinL', 'footL'], name='greave'); silver(p, 90, 1., two(sst(.2, .6, ve)*.85, 0), two(near*.7, 0)); p.wf = 'leg'; add(p, p.mirror()); parts[-1].wf = 'leg'
    # shoe: sections along the foot, pointed toe
    s, a = grid(760, 460, 0, 1, -np.pi, np.pi); s2 = s**.92; fo = crv(s2, FT['s'], FT['f']); top = crv(s2, FT['s'], FT['top']); hw = crv(s2, FT['s'], FT['hw']); so = 763.8+0*s-1.8*sst(.75, 1., s2)-3.6*g_(s2-.33, .12); c_, s_ = np.cos(a), np.sin(a); h = so-top; yy = np.where(c_ > 0, so-h*.38-h*.62*np.abs(c_)**.85, so-h*.38+h*.38*np.abs(c_)**.45); dd = hw*np.sign(s_)*np.abs(s_)**.8; toe = 5.5*s2; P = P3(fo, 54.5+toe+dd, yy)
    lu, lv = arcs(P); X = np.stack([s2*100, a*18], -1); S = []
    for x0 in (34, 47, 60, 73): S.append((spl2([(x0-11, -36), (x0-4, -20), (x0+4, -8), (x0+8, 0), (x0+4, 8), (x0-4, 20), (x0-11, 36)]), 1.15))
    S += [(np.array([(30, 0), (98, 0)]), np.array([1.1, .7])), (spl2([(14, -44), (18, -26), (30, -14)]), .9), (spl2([(14, 44), (18, 26), (30, 14)]), .9)]; ve = strokes(X, S); near = np.clip(strokes(X, [(c, np.asarray(w)+1.6) for c, w in S])-ve, 0, 1); step = sum(1.1*sst(x0-1, x0+.4, s2*100-8+.0085*(a*18)**2)-0 for x0 in (34, 47, 60, 73))
    p = sheet(P, 2.4*K, (1.1*ve-.35*near-.55*step+1.8)*K, c=P3(8, 57, 752), bone='footL', name='shoe'); silver(p, 92, 1., two(sst(.2, .6, ve)*.8, 0), two(near*.7, 0)); add(p, p.mirror())
    rg_ = P[0] if P.shape[0] == lu.shape[0] and np.ptp(P[0, :, 0]) < np.ptp(P[:, 0, 0]) else P[:, 0]; ce = rg_.mean(0); th_ = np.linspace(0, np.pi/2, 40)[:, None, None]; H_ = ce+(rg_-ce)[None]*np.cos(th_)*1.012+A(-6.5*K, 0, 0)*np.sin(th_)+A(2.*K, 0, 0); q_ = sheet(H_.transpose(1, 0, 2), 2.4*K, c=ce+A(30*K, 0, 0), bone='footL', name='shoe'); silver(q_, 96, 1.); add(q_, q_.mirror())      # rounded heel closes the back
    u, v = grid(300, 60, -np.pi, np.pi, wrap=True); q = np.linspace(0, 1, 200); fo = crv(q, FT['s'], FT['f']); hw = crv(q, FT['s'], FT['hw']); al = (1-np.cos(np.abs(u)))/2; fx = np.interp(al, q, fo); w = np.interp(al, q, hw)*1.03+.6; C_ = P3(fx-1+3.*(al-.5), 54.5+5.5*al+np.sign(u)*w, lerp(762.4, 766.8, v)); add(leather(sheet(C_, 2.4*K, wu=True, c=P3(8, 57, 764), bone='footL', name='sole'), 93, 1.6)); add(parts[-1].mirror())
    u, v = grid(300, 12, -1, 1); V_ = [];  P = lerp(P3(np.interp(al, q, fo)*0+8, 57+0*al, 766.6+0*al)[:, :1], C_[:, -1:], np.linspace(0, 1, 8)[None, :, None]); add(leather(sheet(P, 1.*K, wu=True, bone='footL', name='sole'), 94, 1.)); add(parts[-1].mirror())
    t, v = grid(160, 40, -np.pi, np.pi, wrap=True); P = P3(-17+11.5*np.cos(t)*lerp(1.05, .92, v), 54.5+11*np.sin(t)*lerp(1.05, .92, v), lerp(757., 768., v)); add(leather(sheet(P, 2*K, wu=True, c=P3(-17, 54.5, 762), bone='footL', name='sole'), 95, 1.5)); add(parts[-1].mirror())
# ------------------------------------------------------------------ cape
CY = [172, 180, 192, 205, 222, 250, 300, 360, 430, 520, 620, 704]
CE = np.array([(-14, 30), (-14, 37), (-15, 46), (-17, 53), (-19, 60), (-21, 66), (-23, 73), (-24, 80), (-24, 88), (-23, 95), (-22, 101), (-21, 105)], float)     # front border (f, d)
CS = np.array([(-22, 31), (-23, 39), (-26, 49), (-29, 57), (-32, 66), (-35, 76), (-38, 87), (-41, 97), (-43, 108), (-45, 120), (-46, 131), (-47, 139)], float)       # side
CC = np.array([(-31, 24), (-34, 31), (-39, 38), (-44, 44), (-49, 51), (-56, 59), (-65, 68), (-74, 77), (-83, 86), (-92, 95), (-101, 104), (-108, 110)], float)       # corner at the back
CB = np.array([-36, -41, -46, -50, -55, -62, -71, -81, -92, -103, -113, -121], float)
def capeline(s, y):
    """s 0..1 from the front border to the middle of the back; returns f, d"""
    f = lambda T: crv(y, CY, T); E = [f(CE[:, k]) for k in (0, 1)]; S = [f(CS[:, k]) for k in (0, 1)]; C = [f(CC[:, k]) for k in (0, 1)]; b = f(CB); kn = [(E[0], E[1]), (S[0], S[1]), (C[0], C[1]), (b-1., C[1]*.48), (b, 0*b), (b-1., -C[1]*.48)]; q = np.clip(s, 0, 1)*4; i = np.minimum(q.astype(int), 3); t = q-i; O = []
    for k in (0, 1):
        A_ = np.stack([p[k] for p in kn]+[]); pm = np.concatenate([2*A_[:1]-A_[1:2], A_]); g = lambda j: np.take_along_axis(pm, (i+j)[None], 0)[0]; p0, p1, p2, p3 = g(0), g(1), g(2), g(3); O.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return O
def cape():
    q, v = grid(2300, 1500, -1, 1); y = lerp(174., 704., v**1.02); s = 1-np.abs(q); f, d = capeline(s, y); d = d*np.sign(q)*1.; d = np.where(q == 0, 0, d); P0 = P3(f, d, y); lu, lv = arcs(P0)
    x = q*9.; grow = sst(190, 520, y); F1 = np.zeros(q.shape)
    rg = np.random.default_rng(12); cs = -.93+np.cumsum(rg.choice([.055, .075, .10, .14, .175], 24, p=[.25, .25, .2, .18, .12])); cs = cs[cs < .93]
    for c in cs:            # soft tubes of cloth, some running the whole length, some starting lower
        a2 = rg.choice([3., 5.5, 9., 14.])*rg.uniform(.85, 1.15); w = rg.uniform(.018, .028)*(a2/6)**.45; start = rg.choice([190, 230, 300, 400, 480]); c2 = c+rg.uniform(-.030, .030)*np.sin(y*.009+c*20); z = (q-c2)/(w*lerp(.75, 1.15, grow)); F1 = F1+a2*(np.exp(-z*z)-.42*np.exp(-((z-1.7)/.62)**2)-.30*np.exp(-((z+1.7)/.7)**2))*lerp(.25, 1., sst(start, start+190, y))
    F1 = F1*sst(-.02, .06, 1-np.abs(q)); y2 = y+(1.5*np.sin(q*21)+1.2*np.sin(q*9+1))*sst(600, 704, y); N = gnormals(P0); N = N*np.sign((N*(P0-P3(0, 0, 450))).sum()); P = P0+N*(F1*K)[..., None]; P[..., 2] = (GROUND-y2)*K; lu, lv = arcs(P); mid = lu-(lu[-1:])/2; e = np.minimum(lu, lu[-1:]-lu); eb = lv[:, -1:]-lv
    # borders: front edge, hem, and a second stripe on the back like on the sheet
    vh = 10.; S = [(c_, np.asarray(w_)*.80) for c_, w_ in vine(700, vh, 19, 5)]; r = 1.5; T = np.zeros(q.shape); band = np.zeros(q.shape)
    st = np.interp(y, [190, 250, 430, 704], [30, 38, 62, 98]);
    def strip(e_, w, al, ok):
        nonlocal T, band
        i_ = (e_ > 0) & (e_ < w) & ok; ve = strokes(np.stack([al, (e_-r)/(w-2*r)*vh], -1), S)*sst(r, r+.6, e_)*sst(w-r, w-r-.6, e_); ln = np.maximum(np.sqrt(np.clip(1-((e_-r*.5)/(r*.5))**2, 0, 1)), np.sqrt(np.clip(1-((e_-w+r*.5)/(r*.5))**2, 0, 1))); T = np.where(i_, np.maximum(ve, ln), T); band = np.maximum(band, i_)
    strip(e-st, 13.5, lv, eb > 16); strip(e, 12.5, lv, np.ones(q.shape, bool)); strip(eb, 20., lu, (e > 12.5) | (eb < e*20/12.5))
    tw = np.zeros(q.shape); se = [willow([(17+x0, 30), (20+x0, 180), (30+x0, 330), (38+x0, 500)], 9, 14.5, 1.2, 61+i, ang=36) for i, (k, x0) in enumerate(((0, 8),))]; tw = strokes(np.stack([e, lv], -1), sum(se, []))*(band < .5)
    g = np.maximum(T, tw); p = sheet(P, 2.6*K, (.50*T+.70*tw+.18*band)*K, c=P3(0, 0, 450), bone='chest', name='cape'); velvet(p, 100, two(g, 0), 1., 1., two(F1/8., 0)); n = len(p.v)//2; p.col[:n] *= (1-.45*((band > .5) & (g < .2)).ravel())[:, None]; p.col[n:] *= .45; p.wf = 'cape'; add(p)
# ------------------------------------------------------------------ hair
def hairpaint(p, seed, tone=1.):
    s = p.v; a = getattr(p, 'a', 0*s[:, 0]); t = getattr(p, 't', 0*s[:, 0]); w = p.rmax/K if getattr(p, 'rmax', 0) else 3.; tw = 1.1*np.sin(t*7+seed); st = np.abs(np.sin(a*2.5+tw+seed))+.7*np.abs(np.sin(a*4.5+seed*2.1-tw))+.45*np.abs(np.sin(a*8+seed+t*9)); st = st/1.35-1.; g = np.clip(-st, 0, 1)
    push(p, .30*st*np.minimum(w/2.4, 2.)); p.col = HAIR*tone*np.clip(1.00+.26*st-.55*g*g+.10*fbm(s, 50, 3, seed), .25, 1.7)[:, None]*lerp(A(.98, 1, 1.02), A(1.02, .99, .94), (.5+.5*np.sin(seed*3.7))); p.rough[:] = .52; p.metal[:] = 0; p.team[:] = 0; p.mat = 'hair'; return p
def merge(L):
    o = np.cumsum([0]+[len(q.v) for q in L]); p = L[0].copy(np.concatenate([q.v for q in L])); p.f = np.concatenate([q.f+k for q, k in zip(L, o)])
    for k in ('col', 'rough', 'metal', 'team', 'glow'): setattr(p, k, np.concatenate([getattr(q, k) for q in L]))
    return p
def _flyaway(C, X, Y, W, sg):
    """single hairs that have come loose from the braid"""
    if ek.Q <= .3: return []
    rg = np.random.default_rng(400+sg); o = []
    for j in range(70):
        i0 = rg.integers(30, len(C)-190); m_ = rg.integers(70, 180); i = np.linspace(i0, i0+m_, 9).astype(int); a = rg.uniform(0, 2*np.pi)+np.linspace(0, rg.uniform(-1.2, 1.2), 9); h = 1+rg.uniform(.12, .42)*np.sin(np.linspace(0, np.pi*rg.uniform(.6, 1.), 9)); R = W[i]*K*h; c = C[i]+X[i]*(R*1.02*np.cos(a))[:, None]+Y[i]*(R*.80*np.sin(a))[:, None]; o.append(hairpaint(tube(c, [.22*K, .36*K, .32*K, .08*K], 70, 8, name='hair'), j, rg.uniform(1., 1.2)))
    return o
BR = np.array([(-17, 27, 102), (-10, 30, 112), (-4, 32, 122), (2, 35, 140), (13, 38, 160), (30, 39, 182), (47, 39, 205), (57, 39, 230), (54, 40, 256), (48, 41, 281)], float)   # braid on the breast (f, d, y)
def braids():
    for sg in (1, -1):
        C = spline(m3(BR.T).reshape(-1, 3)*[1, sg, 1], 900); T, X, Y = frames(C, (1, 0, 0)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]/K; per = 40.; W = np.interp(l/l[-1], [0, .06, .17, .6, .93, 1], [1.8, 5.2, 8., 7.2, 5.4, 3.]); q = []
        for k in range(3):
            ph = 2*np.pi*(l/per+k/3); c = C+X*(W*.56*np.sin(ph)*K)[:, None]+Y*(W*.36*np.sin(2*ph)*K)[:, None]; r = W*.60*K; p = tube(c, lambda t, r=r: np.interp(t, np.linspace(0, 1, len(r)), r), 900, 240, flat=.80, raw=False, up=(1, 0, 0), name='hair'); q.append(hairpaint(p, 7*k+1+sg, 1.04)); d = np.linalg.norm(p.v-C[cKDTree(C).query(p.v)[1]], axis=1)/K; q[-1].col *= np.clip(.42+.60*sst(2., 7.5, d), .3, 1.05)[:, None]
        [_strands(q_) for q_ in q]; q += _flyaway(C, X, Y, W, sg); p = merge(q); p.wf = 'braid'; p.sg = sg; p.name = 'braid'; add(p); e = C[-1]
        for j in range(3): z = np.linspace(0, 2*np.pi, 40); c = e+nrm(T[-1])*(j-1)*2.4*K+X[-1]*(np.cos(z)*4.3*K)[:, None]+Y[-1]*(np.sin(z)*5.0*K)[:, None]; p = tube(c, 1.35*K, 70, 12, bone='chest', name='ring'); silver(p, 110+j, 1.1, np.full(len(p.v), .9)); p.wf = 'braid'; p.sg = sg; add(p)
        rg = np.random.default_rng(20+sg); q = []
        for j in range(48):
            a0 = rg.uniform(0, 2*np.pi); R = 7.5*rg.uniform(.15, 1)**.6; L = rg.uniform(105, 152)*(1-.16*(R/7.5)); s = np.linspace(0, 1, 13); ph = rg.uniform(-.5, .5)+j*.35; amp = 3.4*sst(0, .3, s); z = 281+s*L; f = np.interp(z, [281, 320, 360, 440], [49, 58, 66, 71])+R*np.cos(a0)*np.interp(s, [0, .15, .55, 1], [.45, .8, 1.15, .6])+amp*.7*np.cos(s*L/5.8+ph); d = np.interp(z, [281, 330, 380, 440], [41, 43, 45, 47])+R*1.25*np.sin(a0)*np.interp(s, [0, .15, .55, 1], [.45, .8, 1.25, .5])+amp*np.sin(s*L/5.8+ph); wd = rg.uniform(.9, 1.9)
            c = P3(f, sg*d, z); p = tube(c, [wd*.8*K, wd*1.1*K, wd*1.1*K, wd*.8*K, wd*.12*K], 190, 24, flat=1.35, up=(1, 0, 0), name='hair'); q.append(hairpaint(p, j, rg.uniform(.82, 1.15)))
        p = merge(q); p.wf = 'tail'; p.sg = sg; p.name = 'hairloose'; add(p)
def backhair():
    """long waves that fall from the back of the head to below the hips and end in a point"""
    rg = np.random.default_rng(31); q = []
    HF = lambda y: np.interp(y, [88, 110, 135, 165, 200, 250, 300, 360, 430], [-30, -36, -42, -50, -58, -70, -79, -88, -98]); HW = lambda y: np.interp(y, [88, 110, 135, 165, 200, 250, 300, 340, 380, 415, 440], [20, 31, 38, 45, 52, 55, 52, 43, 32, 19, 9])
    n = 135
    for j in range(n):
        lay = j % 3; b = ((j//3)+.5)/(n//3)*2-1+rg.uniform(-.03, .03); end = lerp(436, 292, abs(b)**1.6)-rg.choice([rg.uniform(0, 26), rg.uniform(30, 105)])-(8*lay); y0 = 93+3*abs(b)+4*lay; s = np.linspace(0, 1, 26); y = lerp(y0, end, s); w = HW(y)-1.5*lay; side = np.abs(b)**2.6; f = HF(y)+(lay-1)*4.2+side*np.interp(y, [90, 140, 200, 300, 430], [26, 33, 26, 18, 8]); wl = 8.6+.5*np.sin(b*7+lay); ph = rg.uniform(-.55, .55)+1.5*np.sin(b*3.1+.6)+lay*1.3; amp = np.interp(y, [90, 130, 180, 430], [.3, 2.4, 5., 6.2])*rg.uniform(.75, 1.15); d = b*w+amp*np.sin(y/wl+ph); f = f-amp*.75*np.cos(y/wl+ph); wd = rg.uniform(3.0, 5.6)
        p = tube(P3(f, d, y), [wd*.3*K, wd*.8*K, wd*1.0*K, wd*1.05*K, wd*1.03*K, wd*.95*K, wd*.80*K, wd*.62*K, wd*.42*K, wd*.24*K, wd*.04*K], 300, 44, flat=.50, up=(0, 1, 0), name='hair'); q.append(hairpaint(p, j, (1.02, .80, .58)[2-lay] if False else (.92+.10*(2-lay) if lay < 2 else .62)*rg.uniform(.85, 1.14)))
    for j in range(110):              # single fine hairs over the locks
        b = rg.uniform(-1, 1); end = lerp(438, 270, abs(b)**1.5)-rg.uniform(0, 60); s = np.linspace(0, 1, 26); y = lerp(100+9*abs(b), end, s); f = HF(y)-3.8+np.abs(b)**2.6*np.interp(y, [90, 140, 200, 300, 430], [26, 33, 26, 18, 8]); wl = 8.8+.6*rg.random(); ph = 1.5*np.sin(b*3.1+.6)+rg.uniform(-.8, .8); amp = np.interp(y, [90, 130, 180, 430], [.4, 2., 4., 5.4]); d = b*(HW(y)+2)+amp*np.sin(y/wl+ph); f = f-amp*.6*np.cos(y/wl+ph); p = tube(P3(f, d, y), [.3*K, .62*K, .6*K, .1*K], 260, 6, name='hair', up=(0, 1, 0)); q.append(hairpaint(p, j, rg.uniform(1., 1.25)))
    for sg in (1, -1):                # loose waves that hang beside the face, behind the braids
        for j in range(9):
            s = np.linspace(0, 1, 20); y = lerp(112+2*j, rg.uniform(190, 250), s); ph = rg.uniform(0, 6); d = np.interp(y, [105, 135, 165, 200, 250], [30, 36, 42, 47, 50])+rg.uniform(-3, 3)+2.4*np.sin(y/7.5+ph)*sst(110, 160, y); f = np.interp(y, [105, 135, 165, 200, 250], [-8, -11, -17, -30, -42])-j*1.6+1.8*np.cos(y/7.5+ph); wd = rg.uniform(1.6, 3.2); p = tube(P3(f, sg*d, y), [wd*.7*K, wd*K, wd*K, wd*.7*K, wd*.08*K], 200, 12, flat=.8, up=(0, 1, 0), name='hair'); q.append(hairpaint(p, j+90, rg.uniform(.78, 1.05)))
    [_strands(q_) for q_ in q]; p = merge(q); p.wf = 'hair'; p.name = 'hairloose'; add(p)
# ------------------------------------------------------------------ crown and stand-in head
OFF = A(-.027, 0, .086)
_kopf = np.load(os.path.join(HERE, 'kopf.npz')); _to = lambda v: np.stack([-v[:, 1], v[:, 0], v[:, 2]], 1)
KH = _to(_kopf['haut']); KC = A(.022, 0, 0)
def _skull(a, z):
    """radius of the bare skull round KC at angle a and height z (their space)"""
    P = KH[(np.abs(KH[:, 1]) < .086) & (KH[:, 2] > 1.70)]; an = np.arctan2(P[:, 1], P[:, 0]-KC[0]); R = np.hypot(P[:, 0]-KC[0], P[:, 1]); d, i = cKDTree(np.stack([np.cos(an)*.1, np.sin(an)*.1, P[:, 2]], 1)).query(np.stack([np.cos(a)*.1, np.sin(a)*.1, z], -1), k=6); w = 1/(d+1e-4); return (R[i]*w).sum(-1)/w.sum(-1)
_an = np.linspace(-np.pi, np.pi, 181); _bz = crv(np.abs(_an), [0, .10, .22, .5, 1., 1.5, 2.2, np.pi], [1.792, 1.799, 1.804, 1.804, 1.797, 1.786, 1.773, 1.765]); _br = _skull(_an, _bz)
_br = np.convolve(np.pad(_br[:-1], 8, 'wrap'), np.ones(9)/9, 'same')[8:-8]; _br = np.r_[_br, _br[:1]]
def bandline(a, out=.0115):
    a = np.asarray(a, float); r = np.interp(a, _an, _br)+out; return np.stack([KC[0]+r*np.cos(a), r*np.sin(a), np.interp(a, _an, _bz)], -1)+OFF
def crown():
    z = np.linspace(-np.pi, np.pi, 500, endpoint=True); C = bandline(z)
    for k in range(3): ph = z*9+k*2*np.pi/3; c = C+nrm((C-KC-OFF)*[1, 1, 0])*(.9*np.sin(2*ph)*K)[:, None]+A(0, 0, 1)*(2.3*np.sin(ph)*K)[:, None]; p = tube(c, 1.45*K, 900, 16, name='crown', bone='head'); add(silver(p, 120+k, 1.12, np.full(len(p.v), .45)))
    lf = lambda c0, dr, n, L, w: _leaf3(c0, dr, n, L, w)
    for a, H, lean, out, nl in ((0., 50, 21, 0., 6), (.78, 38, 16, 3., 4), (-.78, 38, 16, 3., 4), (1.5, 31, 13, 4., 4), (-1.5, 31, 13, 4., 4)):
        b = bandline(np.array([a]))[0]; s = np.linspace(0, 1, 7); sg = np.sign(a); c = b+np.stack([-lean*s**1.2, sg*out*s**1.1+1.2*np.sin(s*5)*(.5 if not sg else sg*.6), H*s], 1)*K; p = tube(c, [2.0*K, 1.6*K, 1.3*K, 1.0*K, .6*K], 120, 14, name='crown', bone='head'); add(silver(p, 125, 1.12, np.full(len(p.v), .35))); C2 = spline(c, 60); T = nrm(np.gradient(C2, axis=0)); sd = nrm(np.cross(T[30], A(math.cos(a), math.sin(a), 0)))
        for j in range(nl):
            i = int(lerp(20, 54, j/(nl-1))); q = 1 if j % 2 else -1; dr = nrm(T[i]*1.0+sd*q*.85); add(lf(C2[i], dr, A(math.cos(a), math.sin(a), 0), (13-3.5*j/(nl-1))*K*(H/50)**.5*1.12, 3.1*K))
        add(lf(C2[-1]-T[-1]*2*K, T[-1], A(math.cos(a), math.sin(a), 0), 15.5*K*(H/50)**.5, 3.3*K))
        add(silver(tube(np.array([b-A(0, 0, 2.5*K), b, b+A(-.3*K, 0, 5*K)]), [2.3*K, 2.9*K, 1.9*K], 40, 16, name='crown', bone='head'), 126, 1.12, None))
    # small drop on the forehead
    b = bandline(np.array([0.]))[0]; add(_leaf3(b+A(1.6*K, 0, 2*K), A(-.1, 0, -1), A(1, 0, 0), 9*K, 2.6*K))
def _leaf3(c0, dr, n, L, w):
    u, v = grid(26, 60, -1, 1); sd = nrm(np.cross(n, dr)); n = nrm(np.cross(dr, sd)); W = w*np.sin(np.pi*np.clip(v*.97+.02, 0, 1))**.75*(1-.2*v)+.05*K; P = c0+dr*(v*L)[..., None]+sd*(u*W)[..., None]+n*((.9*(np.abs(u)*-1+1)*W*.5+.10*L*v*v))[..., None]; e = edges(P); p = sheet(P, 1.2*K, (.35*np.exp(-(u/.16)**2)+rim(e, .8, .3))*K, bone='head', name='crown'); return silver(p, 127, 1.14, two(np.maximum(rimmask(e, .8), np.exp(-(u/.16)**2))*.6))
def stem():
    """slim neck under the head"""
    t, v = grid(300, 160, -np.pi, np.pi, wrap=True); z = lerp(1.672, 1.545, v); r = crv(v, [0, .3, 1], [.044, .050, .060]); c = crv(v, [0, 1], [-.021, -.012]); p = sheet(np.stack([c+r*np.cos(t)*1.03, r*np.sin(t), z], -1), .003, None, wu=True, c=A(-.015, 0, 1.6), bone='neck', name='head'); p.col[:] = SKIN; p.rough[:] = .5; p.mat = 'skin'; p.wf = 'neck'; add(p)
def dummyhead():
    """stand-in until the finished head arrives: bare shape with a plain hair cap"""
    f = _kopf['dreiecke']; f = f[(KH[f][:, :, 2] > 1.605).all(1)]; p = Part(KH+OFF, np.c_[f, f[:, 2]], SKIN, bone='head', name='head'); p.rough[:] = .5; p.mat = 'skin'; add(p); e = _kopf['augen_dreiecke']; q = Part(_to(_kopf['augen'])+OFF, np.c_[e, e[:, 2]], hexc('#b9b7ae'), bone='head', name='head'); q.rough[:] = .2; q.mat = 'eye'; add(q)
    a, v = grid(700, 330, -np.pi, np.pi, wrap=True); lo = crv(np.abs(a), [0, .35, .8, 1.25, 1.6, 2.1, np.pi], [1.800, 1.792, 1.770, 1.735, 1.725, 1.705, 1.695]); z = lerp(1.8425, lo, v**1.6); R = _skull(a, z)*np.sqrt(np.clip((1.8440-z)/.0035, 0, 1).clip(0, 1)); R = R+lerp(.004, .011, sst(0, .4, v)); st = .0011*(np.sin(a*60+6*v)+.6*np.sin(a*97+3*v)); P = np.stack([KC[0]+(R+st)*np.cos(a), (R+st)*np.sin(a), z+.008*sst(1.80, 1.843, z)], -1)+OFF
    q = sheet(P, .004, None, wu=True, c=A(0, 0, 1.80), bone='head', name='hair'); q.a = np.r_[a.ravel(), a.ravel()]*8; hairpaint(q, 3); add(q)
def _tex(P, F, UV, img, n):
    """n times halved mesh with one colour per point, read from the painted head texture"""
    P = np.asarray(P, float); F = np.asarray(F); UV = np.asarray(UV, float)
    for _ in range(n):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); e, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); m = len(F); o = len(P); P = np.concatenate([P, P[e].mean(1)]); a, b, c = o+inv[:m], o+inv[m:2*m], o+inv[2*m:]; ua, ub, uc = (UV[:, 0]+UV[:, 1])/2, (UV[:, 1]+UV[:, 2])/2, (UV[:, 2]+UV[:, 0])/2
        F = np.concatenate([np.stack(q, 1) for q in ((F[:, 0], a, c), (a, F[:, 1], b), (c, b, F[:, 2]), (a, b, c))]); UV = np.concatenate([np.stack(q, 1) for q in ((UV[:, 0], ua, uc), (ua, UV[:, 1], ub), (uc, ub, UV[:, 2]), (ua, ub, uc))])
    H, W = img.shape[:2]; x = np.clip(UV[..., 0]*W-.5, 0, W-1.001).ravel(); y = np.clip((1-UV[..., 1])*H-.5, 0, H-1.001).ravel(); i, j = x.astype(int), y.astype(int); fx, fy = (x-i)[:, None], (y-j)[:, None]; C = (img[j, i]*(1-fx)+img[j, i+1]*fx)*(1-fy)+(img[j+1, i]*(1-fx)+img[j+1, i+1]*fx)*fy; C = C/255.; C = np.where(C <= .04045, C/12.92, ((C+.055)/1.055)**2.4)
    k = F.ravel(); w = np.bincount(k, minlength=len(P)); return P, F, np.stack([np.bincount(k, C[:, q], len(P)) for q in range(3)], 1)/np.maximum(w, 1)[:, None]
def queenhead(lash=False):
    """the finished head of the faces thread: shape and painted skin, moved onto the longer neck"""
    from PIL import Image
    z = np.load(os.path.join(HERE, 'kopf2', 'maelis_voll.npz')); img = np.asarray(Image.open(os.path.join(HERE, 'kopf2', 'T_MaelisKopf_C.png')).convert('RGB')).astype(np.float32); t = lambda v: np.stack([v[:, 2], v[:, 0], v[:, 1]], 1); n = 1 if ek.Q > .3 else 0
    P = t(z['P']); ok = (P[z['F']][:, :, 2] > 1.556).all(1); g = sst(1.625, 1.572, P[:, 2])*sst(.045, .02, P[:, 0]); P[:, 0] += .014*g; P[:, 1] *= 1-.04*g; v, f, c = _tex(P, z['F'][ok], z['UV'][ok], img, n+(1 if ek.Q > .3 else 0)); c = np.clip(c*A(1.17, 1.22, 1.26), 0, 1); p = Part(v+OFF, np.c_[f, f[:, 2]], c, bone='head', name='head'); hairy = sst(.42, .30, (c[:, 0]-c[:, 2])/(c.sum(1)/3+1e-6))*sst(1.735, 1.775, v[:, 2]+.35*np.clip(-v[:, 0], 0, 1)); p.col = lerp(p.col, HAIR*.75, .8*hairy[:, None]); p.rough[:] = .48; p.mat = 'skin'; add(p)
    v, f, c = _tex(t(z['eP']), z['eF'], z['eUV'], img, n*3); q = Part(v+OFF, np.c_[f, f[:, 2]], c, bone='head', name='head'); q.rough[:] = .12; q.mat = 'eye'; add(q)
    if lash: q = Part(t(z['lP'])+OFF, np.c_[z['lF'], z['lF'][:, 2]], (.012, .009, .007), bone='head', name='head'); q.rough[:] = .7; q.mat = 'hair'; add(q)
HC = A(.012, 0, 1.765)
def _onskull(D, h):
    """points in direction D from the middle of the head, h above the skin (ears left out)"""
    if not hasattr(_onskull, 't'):
        P = KH[(np.abs(KH[:, 1]) < .080) & (KH[:, 2] > 1.665)]; R = np.linalg.norm(P-HC, axis=1); _onskull.t = cKDTree((P-HC)/R[:, None]); _onskull.r = R
    D = nrm(D); d, i = _onskull.t.query(D, k=12); w = 1/(d+.02)**2; return HC+D*((_onskull.r[i]*w).sum(-1)/w.sum(-1)+h)[:, None]
def _strands(p):
    """many fine hairs drawn along a lock: a narrow light and dark pattern across it that changes slowly along its length"""
    a = getattr(p, 'a', None)
    if a is None or p.rmax/K < .8: return
    t = p.t; w = p.rmax/K; k = p.v[0, 0]*977 % 6.28; n1, n2 = max(3, round(w*2.4)), max(5, round(w*3.7)); f = np.sin(n1*a+k+1.6*np.sin(t*9+k))+.8*np.sin(n2*a+2*k+1.9*np.sin(t*13)); g = np.clip(f/1.8, -1, 1); push(p, .10*min(w/2.5, 2.2)*g); p.col = np.clip(p.col*(1+.26*g-.42*np.clip(-g, 0, 1))[:, None], 0, 1)
def headhair():
    """hair combed back from the temples and from a middle parting, a twisted strand on each side, loose hairs at the edge"""
    rg = np.random.default_rng(77); q = []; dz = lambda a, z, r=.085: nrm(A(r*math.cos(a), r*math.sin(a), z-1.765)); u = np.linspace(0, 1, 26)
    def lock(ds, h0, h1, wd, seed, tone, sg, wave=.0, n=240, m=64, flat=.34):
        D = spline(np.array(ds)*[1, sg, 1], 26); D = nrm(D); h = h0+(h1-h0)*sst(0, .30, u)-.004*sst(.85, 1, u); D = nrm(D+wave*np.sin(u*9+seed)[:, None]*nrm(np.cross(D, np.gradient(D, axis=0)))); c = _onskull(D, h); c = c+OFF
        p = tube(c, [wd*.25*K, wd*.8*K, wd*K, wd*K, wd*.95*K, wd*.6*K, wd*.15*K], n, m, flat=flat, up=tuple(nrm(D[13])), name='hair'); q.append(hairpaint(p, seed, tone))
    HL = lambda a: np.interp(a, [0, .35, .7, .95, 1.15, 1.35, 1.5], [1.817, 1.812, 1.803, 1.791, 1.777, 1.767, 1.766])   # hairline
    for sg in (1, -1):
        for lay in (0, 1, 2):
            for j in range(40):         # from the temple back above the ear
                w = (j+.5)/40; a0 = lerp(.12, 1.48, w)+rg.uniform(-.03, .03); z0 = HL(a0)+.004*lay+rg.uniform(-.002, .002); am = lerp(1.25, 1.95, w); zm = lerp(1.836, 1.779, w**.8); a1 = lerp(2.75, 2.35, w)+rg.uniform(-.1, .3); z1 = lerp(1.772, 1.742, w)+rg.uniform(-.006, .006)
                lock([dz(a0, z0), dz(am, zm, .075), dz(a1, z1), dz(lerp(a1, np.pi, .35), z1-.040)], -.0012, rg.uniform(.0030, .0042)+.0012*lay, rg.uniform(1.3, 3.6), j+100*lay, (.55, .90, 1.05)[lay]*rg.uniform(.88, 1.12), sg, .012)
            for j in range(16):         # below the band, over the root of the ear
                w = (j+.5)/16; a0 = lerp(.93, 1.38, w)+rg.uniform(-.03, .03); z0 = lerp(1.788, 1.746, w)+rg.uniform(-.003, .003); lock([dz(a0, z0), dz(1.60, lerp(1.786, 1.744, w), .078), dz(2.15, lerp(1.774, 1.732, w)), dz(2.7, lerp(1.748, 1.712, w))], -.0010, rg.uniform(.0028, .0040)+.0010*lay, rg.uniform(1.2, 3.0), j+70+100*lay, (.55, .90, 1.05)[lay]*rg.uniform(.88, 1.12), sg, .012)
            for j in range(50):         # from the parting outwards and back
                w = (j+.5)/50; x = lerp(1.55, -1.0, w**.85); s0 = nrm(A(x, .035, 1.)); a1 = lerp(2.2, 3.17, w)+rg.uniform(-.08, .08); z1 = lerp(1.768, 1.750, w)+rg.uniform(-.006, .006); mid = nrm(s0*.62+dz(a1, z1)*.5+A(0, .22*(1-w), 0))
                lock([s0, mid, dz(a1, z1), dz(a1+.05, z1-.040)], -.0005, rg.uniform(.0036, .0050)+.0012*lay, rg.uniform(1.5, 3.8), j+40+100*lay, (.55, .90, 1.05)[lay]*rg.uniform(.88, 1.12), sg, .012)
        for j in range(200 if ek.Q > .3 else 0):            # single fine hairs, some start a little in front of the edge
            a0 = rg.uniform(.10, 1.50); z0 = HL(a0)-rg.uniform(-.004, .0045); w = a0/1.5; lock([dz(a0, z0), dz(lerp(1.25, 1.95, w), lerp(1.838, 1.780, w), .075), dz(rg.uniform(2.3, 2.8), rg.uniform(1.745, 1.775))], .0002, .0075, rg.uniform(.28, .5), j+300, rg.uniform(1., 1.25), sg, .03, 110, 6, 1.)
        D = nrm(spline(np.array([dz(.98, 1.792), dz(1.35, 1.793), dz(1.8, 1.789), dz(2.35, 1.778), dz(2.95, 1.768), dz(np.pi, 1.765)])*[1, sg, 1], 200)); s = np.linspace(0, 1, 200); c = _onskull(D, .0085*sst(0, .12, s)+.001)+OFF; T, X, Y = frames(c, (0, 0, 1)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        for k in range(3):              # the braided strand
            ph = 2*np.pi*(L/.030+k/3); r = .0034*sst(-.05, .15, s); side = np.abs((X*nrm(c-HC-OFF)).sum(1).mean()) > .7; A1, A2 = (Y, X) if side else (X, Y); cc = c+A1*(1.25*r*np.sin(ph))[:, None]+A2*(.55*r*np.sin(2*ph))[:, None]; q.append(hairpaint(tube(cc, [1.4*K, 2.6*K, 2.9*K, 2.9*K, 2.7*K], 600, 64, name='hair'), 500+k, 1.06))
        for j in range(5):              # soft wavy strands before the ear
            a0 = 1.02+.055*j; z0 = 1.783-.003*j; end = rg.uniform(1.655, 1.690); z = np.linspace(z0, end, 22); s = np.linspace(0, 1, 22); c = np.stack([_onskull(nrm(np.stack([np.cos(a0+.10*s)*.085, np.sin(a0+.10*s)*.085*np.ones(22), np.maximum(z, 1.700)-1.765], -1)), np.full(22, .0045))[:, 0], sg*np.maximum.accumulate(np.r_[_onskull(nrm(np.stack([np.cos(a0+.10*s)*.085, np.sin(a0+.10*s)*.085, np.maximum(z, 1.700)-1.765], -1)), np.full(22, .0045))[:, 1]])*np.ones(22), z], -1); am = .0030*sst(.1, .5, s); c = c+np.stack([am*np.sin(s*13+j), sg*am*.7*np.cos(s*13+j), 0*s], -1); wd = rg.uniform(.9, 1.9); q.append(hairpaint(tube(c+OFF, [wd*.4*K, wd*K, wd*K, wd*.8*K, wd*.1*K], 260, 14, flat=.8, up=(0, 1, 0), name='hair'), 600+j, rg.uniform(.95, 1.1)))
    for q_ in q: _strands(q_)
    p = merge(q); p.name = 'hair'; p.bone = 'head'; add(p)
# ------------------------------------------------------------------ staff of living white willow
def oval(C, E1, E2, w, h, m=40, **k):
    """closed tube along C with half widths w along E1 and h along E2"""
    m = max(8, int(m*ek.Q)+6); a = np.linspace(0, 2*np.pi, m, endpoint=False); n = len(C); V = C[:, None]+E1[:, None]*(np.asarray(w)[:, None]*np.cos(a))[..., None]+E2[:, None]*(np.asarray(h)[:, None]*np.sin(a))[..., None]; p = Part(V.reshape(-1, 3), grid_f(n, m, False, True, True), (.5,)*3, **k).orient(); p.t = np.repeat(np.linspace(0, 1, n), m); p.a = np.tile(a, n); p.rmax = float(np.max(w)); return p
NEU = False
SG, SB, SL = 440., 612., 865.        # pixels from the foot: grip, begin of the bud, end
def wood(p, seed, s_):
    a = p.a; gr = np.sin(a*7+1.6*np.sin(s_*.05+seed)+fbm(p.v, 14, 3, seed)*3); fi = np.sin(a*17+s_*.03+fbm(p.v, 20, 3, seed+1)*5); push(p, .22*gr+.10*fi); p.col = hexc('#aba398')*np.clip(1+.17*gr+.10*fi+.20*fbm(p.v, 24, 4, seed+2), .4, 1.5)[:, None]; p.rough[:] = .55; p.metal[:] = .06; p.team[:] = 0; p.mat = 'wood'; p.wear(PALE*1.1, .5, 3., .45, .7, 40); p.wf = 'staff'; return p
def staff(at, up, side, bone='itemR'):
    """at = middle of the grip"""
    up = nrm(np.asarray(up, float)); sd = nrm(np.asarray(side, float)-up*(np.asarray(side, float)@up)); fr = np.cross(up, sd); X = lambda s, a, b: at+up*((np.asarray(s, float)-SG)*K)[..., None]+sd*(np.asarray(a, float)*K)[..., None]+fr*(np.asarray(b, float)*K)[..., None]
    n = max(80, int(1100*ek.Q)); s = np.linspace(0, SB+8, n); th = 2*np.pi*(s/235.)+.5*np.sin(s*.016); wob = np.stack([1.3*np.sin(s*.019), 1.1*np.sin(s*.026+1)], 1)*sst(0, 60, np.abs(s-SG))[:, None]; tap = np.interp(s, [0, 25, 200, SG, SB-60, SB+8], [.30, .55, .85, 1., 1.05, .5])
    for k in range(3):
        a = th+k*2*np.pi/3; R_ = 2.9*tap; r_ = np.array([4.3, 3.9, 3.5])[k]*tap; add(wood(oval(X(s, wob[:, 0]+R_*np.cos(a), wob[:, 1]+R_*np.sin(a)), np.broadcast_to(sd, (n, 3)), np.broadcast_to(fr, (n, 3)), r_*K, r_*K, 44, bone=bone, name='staff'), 150+k, np.repeat(s, max(8, int(44*ek.Q)+6))))
    prof = lambda q: 27.5*crv(q, [-.35, -.2, -.05, .08, .22, .36, .55, .75, .95, 1.27], [.09, .10, .20, .52, .88, 1., .90, .66, .40, .10])
    B_ = ((.90, 13., 1.5, 0), (1.30, 14., 0., 1), (.78, 12., 2., 0), (1.08, 13., 1., -.6), (.84, 12.5, 2., 0), (.98, 13., 1.5, 0))
    for k, (q1, wmax, tip, curl) in enumerate(B_):          # living branches that close like a bud, with narrow gaps between them; the ends stay free
        m_ = max(60, int(760*ek.Q)); u = np.linspace(0, 1, m_); q = -.33+u*(q1+.33); s = SB+q*200; a = 2*np.pi*(k/6)+.4+2.7*np.clip(q, -.33, 1.0)+.30*np.sin(q*4+k*1.7); ro = prof(q)*(1+.05*np.sin(q*7+k*2))+tip*sst(.75, 1., u)**1.5*2; cu = sst(.70, 1., u)*curl; ox = cu*(9*np.sin(u*9.2-5.2)); oy = -7*cu
        er = nrm(X(s, np.cos(a), np.sin(a))-X(s, 0*a, 0*a)); C = X(s, ro*np.cos(a)+ox, ro*np.sin(a)+oy); T = nrm(np.gradient(C, axis=0)); et = nrm(np.cross(T, er)); er2 = np.cross(et, T)
        w = crv(u, [0, .15, .30, .50, .70, .86, .95, 1.], [4., 5., wmax*.62, wmax, wmax*.74, wmax*.44, wmax*.22, .4]); h = np.minimum(w*.8, crv(u, [0, .2, .5, .8, 1.], [4., 5., 7.8, 5.6, .4])); th_ = 1-(.40 if NEU else 0)*sst(.12, .34, u); w = w*th_; h = h*(1-(1-th_)*.7); p = oval(C, et, er2, w*K, h*K, 110, bone=bone, name='staff'); m2 = len(p.a)//m_; sr = np.repeat(s, m2); x = np.cos(p.a)*np.repeat(w, m2); gr = np.abs(np.sin(x*.62+.8*np.sin(sr*.04+k)+1.5*fbm(p.v, 9, 3, k)))**.6; push(p, (.95*(gr-.6))*np.repeat(np.clip(w/9, 0, 1), m2)); wood(p, 160+k, sr); p.col *= (.62+.45*gr)[:, None]; out = np.sum(p.normals()*np.repeat(er2, m2, 0), 1); inn = sst(.25, .9, -out)*np.repeat((np.exp(-((q-.32)/.27)**2)), m2); p.col = lerp(p.col, A(.95, .52, .22), (.70*inn)[:, None]); p.glow = .34*inn; add(p)
    for k in range(3):                 # thin tendrils that climb from the shaft over the bud
        m_ = max(50, int(500*ek.Q)); u = np.linspace(0, 1, m_); q = -.75+u*(1.25+.12*k); s = SB+q*200; a = 2*np.pi*k/3+1.1+(3.3+.5*k)*q; ro = lerp(3., np.maximum(prof(q)+6., 8.2), sst(0, .18, u))-2.2*sst(.85, 1, u); C = X(s, ro*np.cos(a), ro*np.sin(a)); r_ = np.interp(u, [0, .12, .6, 1], [.4, 1.7, 1.4, .2])*K; p = oval(C, np.broadcast_to(sd, (m_, 3)), np.broadcast_to(fr, (m_, 3)), r_, r_, 18, bone=bone, name='staff'); add(wood(p, 170+k, np.repeat(s, len(p.a)//m_)))
    for k in range(9):                # slim flames of warm light in the gaps, no ball
        m_ = max(20, int(120*ek.Q)); u = np.linspace(0, 1, m_); q0 = (.18, .36, .28, .50, .12, .40, .24, .46, .32)[k]; s = SB+200*(q0-.12+u*.34); q = (s-SB)/200.; a = 2*np.pi*((k+.5)/9)+.4+2.7*q+.30*np.sin(q*4+k*1.7); ro = prof(q)*(.16+.10*(k % 3)); C = X(s, ro*np.cos(a), ro*np.sin(a)); T = nrm(np.gradient(C, axis=0)); er = nrm(X(s, np.cos(a), np.sin(a))-X(s, 0*a, 0*a)); et = nrm(np.cross(T, er)); w = (4.6 if NEU else 2.5)*np.sin(np.pi*u)**1.6+.10; p = oval(C, et, np.cross(et, T), w*K, w*.9*K, 26, bone=bone, name='light'); e_ = np.sin(np.pi*np.clip(p.t, 0, 1))**1.5; p.col = lerp(A(.80, .36, .12), A(1., .84, .58), e_[:, None]); p.glow = .25+.75*e_; p.rough[:] = .6; p.metal[:] = 0; p.team[:] = 0; p.mat = 'light'; p.wf = 'staff'; add(p)
def gripframe():
    """middle and direction of the shaft in the closed right hand (build pose); the bud points to the thumb"""
    w = m3(WR_)+nrm(m3(WR_)-m3(EL))*.012; ax = nrm(m3(FI)-w); back = nrm(A(0, 1, 0)-ax*ax[1]); fw = np.cross(back, ax); fw = fw if fw[0] > 0 else -fw; k_ = iva_K*.92*1.04; c = w+(ax*47-back*13)*k_; return c*[1, -1, 1], fw*[1, -1, 1]
# ------------------------------------------------------------------
def make(q=.5, only=None, hands_='game', head=True, weapon=False):
    ek.Q = q; parts.clear(); steps = dict(cuirass=cuirass, belly=belly, collar=collar, shoulders=shoulders, arms=lambda: (arm(1), arm(-1), widesleeve(1), widesleeve(-1)), stole=stole, hand=lambda: hands((0., 1.) if hands_ == 'game' else (0., 0.)), coat=coat, scales=scaleskirt, belt=belt, legs=legs, cape=cape, braids=braids, backhair=backhair, crown=crown, stem=stem)
    if head: steps['head'] = lambda: (queenhead(hands_ == 'sheet'), headhair())
    if weapon: steps['staff'] = lambda: staff(*(gripframe() if weapon is True else weapon), (0, 1, 0))
    for k, f in steps.items():
        if only is None or k in only: f()
    return list(parts)
