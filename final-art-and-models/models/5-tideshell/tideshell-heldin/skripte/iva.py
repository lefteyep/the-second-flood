"""Heroine of the Tideshell (harpoon, white shell), measured from bilder/v4/keel/krieger/entwuerfe/heldin-final-c.png (four views)
and heldin-harpune-final.png (harpoon). Numbers are pixels of that sheet: d = distance from the middle (+ = her left), f = forward of the
axis, y = height in the picture (900 = ground). Figure space: metres, Z up, faces +X, left = +Y."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.environ.get('YRSA', os.path.expanduser('~/w/yrsa'))]
import ek, yrsa
from ek import *
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
from PIL import Image, ImageDraw
K = .00217; GROUND = 900.; yrsa.K = K
g_ = yrsa.g_; grid = yrsa.grid; two = yrsa.two; push = yrsa.push; folds = yrsa.folds
parts = []
def add(*ps):
    for p in ps: parts.append(p)
def both(*ps):
    for p in ps: add(p, p.mirror())
def P3(f, d, y):
    f, d, y = np.broadcast_arrays(*[np.asarray(a, float) for a in (f, d, y)]); return np.stack([f*K, d*K, (GROUND-y)*K], -1)
def spl(b, m=4): i = np.linspace(0, len(b)-1, len(b)*m); a = np.arange(len(b)); return np.stack([np.interp(i, a, b[:, k]) for k in range(3)], 1)
def rim_d(P, use):
    """distance in pixels to the borders named in use: t,b = first/last v, l,r = first/last u"""
    B = [q for k, q in dict(t=P[:, 0], b=P[:, -1], l=P[0], r=P[-1]).items() if k in use]; B = np.concatenate([spl(b) for b in B])
    return cKDTree(B).query(P.reshape(-1, 3), workers=4)[0].reshape(P.shape[:2])/K

# ---------------------------------------------------------------- materials
PEARL = hexc('#cdbfba'); LILAC = hexc('#b4a8c0'); PEACH = hexc('#d8b295'); MINT = hexc('#b3c2bb'); BONE = hexc('#a58e75')
GOLD = hexc('#b98835'); GOLDL = hexc('#e6c479'); GOLDD = hexc('#4d3012'); DARKL = hexc('#2d2a29'); TEAL = hexc('#135d56'); ROPE = hexc('#a98549'); BRONZE = hexc('#8a6630'); BRONZED = hexc('#4a3520')
def shell(p, gold=None, seed=0, streak=None, tone=1.):
    """mother-of-pearl: matt, darker than paper, colour play only in soft patches; gold = 0..1 per point"""
    v = p.v; n1 = fbm(v, 7, 4, seed); n2 = fbm(v, 11, 4, seed+11); n3 = fbm(v, 26, 4, seed+23); s = np.zeros(len(v)) if streak is None else streak
    c = PEARL*tone*np.clip(1+.16*n1+.12*n3+.16*s, .5, 1.4)[:, None]
    c = lerp(c, LILAC*tone, (.55*sst(.0, .45, n2+.25*s))[:, None]); c = lerp(c, PEACH*tone, (.42*sst(.05, .5, -n2+.3*n3))[:, None]); c = lerp(c, MINT*tone, (.28*sst(.15, .5, fbm(v, 15, 3, seed+31)))[:, None])
    pit = sst(.42, .72, fbm(v, 85, 3, seed+5))*sst(.0, .4, fbm(v, 10, 3, seed+6)); c = lerp(c, BONE*.7, (.5*pit)[:, None]); push(p, .00030*n3-.0005*pit)
    # nacre: thin bands of blue, green and rose that wander over the plate, as on the inside of an oyster shell
    ph = 5.5*n1+7*n2+2.2*s+(v@A(9., 5., 14.)); film = .5+.5*np.cos(ph[:, None]*2.2+A(0, 2.1, 4.2)); film = film/(film@A(.3, .55, .15))[:, None]; na_ = sst(-.12, .35, fbm(v, 9, 3, seed+51)); c = c*lerp(1, film, (.20*na_)[:, None])
    k = p.curv(3); cav = np.clip(-k*4.5, 0, 1); ed = np.clip(k*4-.15, 0, 1); c = c*.76; c = lerp(c, BONE*A(.36, .31, .27), (.80*cav)[:, None])
    # dirt of the sea: brown green film in the low places and in soft runs; rubbed bright along the edges
    dirt = np.clip(sst(-.08, .32, fbm(v*A(1, 1, .45), 16, 4, seed+61))*(.45+.55*sst(.0, .5, fbm(v, 60, 3, seed+62)))+.5*cav, 0, 1)*(1-ed); c = lerp(c, hexc('#4f4636'), (.62*dirt)[:, None]); c = c*(1+.38*ed*(1-.4*pit))[:, None]
    p.col = c; p.rough = np.clip(.25+.10*n3-.05*na_+.34*pit+.34*dirt+.2*cav, .14, .9); p.metal[:] = 0; p.mat = 'shell'
    return p if gold is None else goldy(p, gold, seed)
def goldy(p, m=1., seed=0, base=GOLD):
    """old gold: dark in the grooves, bright where it rubs"""
    m = np.broadcast_to(np.asarray(m, float), (len(p.v),)); v = p.v; n = fbm(v, 34, 4, seed+41); b = fbm(v, 11, 3, seed+43); k = p.curv(2); e = np.clip(k*4.5-.1+.25*n, 0, 1); cav = np.clip(-k*5+.12*n, 0, 1)
    c = base*np.clip(1+.38*n+.28*b, .4, 1.7)[:, None]; c = lerp(c, GOLDL*base/GOLD*.95, (.55*e)[:, None]); c = lerp(c, GOLDD, (.85*cav)[:, None])
    p.col = lerp(p.col, c, m[:, None]); p.rough = lerp(p.rough, np.clip(.36+.16*n+.3*cav, .2, .85), m); p.metal = lerp(p.metal, .85-.4*cav, m); p.team = p.team*(1-m); return p
def dark(p, seed=0, k=1., f=.16): yrsa.leather(p, DARKL, seed, k, f); p.rough = np.clip(p.rough+.08, 0, .95); return p
def cloth(p, seed=0): return yrsa.cloth(p, TEAL, seed, 1., .10)

# ---------------------------------------------------------------- body surface: rings f = front, b = back, w = half width
TY = [180, 190, 198, 205, 212, 222, 235, 250, 265, 280, 295, 310, 325, 340, 355, 375, 400]
TW = [ 25,  27,  33,  45,  53,  59,  61,  61,  60,  57,  54,  51,  50,  53,  60,  69,  80]
TF = [ 16,  13,  14,  19,  26,  36,  46,  54,  57,  56,  55,  55,  55,  57,  58,  60,  62]
TB = [ 30,  32,  35,  39,  42,  45,  47,  47,  45,  41,  36,  31,  28,  28,  33,  42,  53]
SY = [375, 400, 435, 495, 575, 665, 758, 850]
SW = [ 66,  76,  88, 100, 115, 122, 124, 124]
SF = [ 56,  58,  62,  68,  74,  77,  76,  74]
SB = [ 40,  46,  54,  66,  76,  84,  87,  87]
def ring(T, e=2.25):
    Y, W, F_, B = T
    def f(t, y, o=0.):
        t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); w, a, b = crv(y, Y, W), crv(y, Y, F_), crv(y, Y, B); c0 = (a-b)/2; h = (a+b)/2; c, s = np.cos(t), np.sin(t); r = (np.abs(c/h)**e+np.abs(s/w)**e)**(-1/e); F0, D0 = r*c, r*s
        nx = np.sign(F0)*np.abs(F0/h)**(e-1)/h; ny = np.sign(D0)*np.abs(D0/w)**(e-1)/w; l = np.hypot(nx, ny)+1e-9; return P3(c0+F0+nx/l*o, D0+ny/l*o, y)
    return f
torso = ring((TY, TW, TF, TB)); skirt = ring((SY, SW, SF, SB), 2.1)
def ang(surf, d, y, back=False):
    """angle on the surface for distance d from the middle"""
    d, y = np.broadcast_arrays(np.asarray(d, float), np.asarray(y, float)); lo = np.zeros(d.shape); hi = np.full(d.shape, np.pi/2)
    for _ in range(22):
        m = (lo+hi)/2; up = surf(np.pi-m if back else m, y)[..., 1]/K < np.abs(d); lo = np.where(up, m, lo); hi = np.where(up, hi, m)
    m = (lo+hi)/2; return np.where(d < 0, -1, 1)*np.where(back, np.pi-m, m)
def on(surf, d, y, o=0., back=False): return surf(ang(surf, d, y, back), y, o)
def disc(outline, c, n=260):
    """square grid that fills the outline (right half given, mirrored at x = 0; star-shaped round c)"""
    O = np.asarray(outline, float); O = np.r_[O, (O*[-1, 1])[::-1]]; O = np.r_[O, O[:1]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; s_ = np.linspace(0, L[-1], 4000); O = np.stack([np.interp(s_, L, O[:, i]) for i in (0, 1)], 1); a = np.arctan2(O[:, 1]-c[1], O[:, 0]-c[0]); r = np.hypot(O[:, 0]-c[0], O[:, 1]-c[1]); i = np.argsort(a); a, r = a[i], r[i]
    m = int(n*ek.Q)+8; u, v = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, m), indexing='ij'); R = np.maximum(np.abs(u), np.abs(v)); su, sv = np.where(u == 0, 1e-9, u), np.where(v == 0, 1e-9, v); th = np.where(np.abs(u) >= np.abs(v), np.pi/4*v/su+np.where(u < 0, np.pi, 0), np.pi/2-np.pi/4*u/sv+np.where(v < 0, np.pi, 0)); th = np.where(R == 0, 0, th)
    th = (th+np.pi) % (2*np.pi)-np.pi; rr = np.interp(th, a, r, period=2*np.pi)*R; return c[0]+rr*np.cos(th), c[1]+rr*np.sin(th), R
def pdist(d, y, L):
    """distance to an open line in the plane"""
    L = np.asarray(L, float); D = np.full(np.shape(d), 1e3)
    for a, b in zip(L[:-1], L[1:]): u = b-a; k = np.clip(((d-a[0])*u[0]+(y-a[1])*u[1])/(u@u+1e-9), 0, 1); D = np.minimum(D, np.hypot(d-a[0]-k*u[0], y-a[1]-k*u[1]))
    return D
def inside(d, y, poly):
    """signed distance to a closed outline (positive inside), from a finely drawn picture"""
    P = np.asarray(poly, float); lo, hi = P.min(0)-14, P.max(0)+14; s = 10; im = Image.new('L', tuple(((hi-lo)*s).astype(int)+1)); ImageDraw.Draw(im).polygon([tuple(q) for q in (P-lo)*s], fill=1); m = np.asarray(im) > 0; S = (distance_transform_edt(m)-distance_transform_edt(~m))/s
    return map_coordinates(S.astype(np.float32), [(np.asarray(y)-lo[1])*s, (np.asarray(d)-lo[0])*s], order=1, mode='nearest')
def spl2(L, n=10): L = np.asarray(L, float); return spline(np.c_[L, np.zeros(len(L))], n*len(L))[:, :2]
def bead(x, w=2.2, h=1.7): return h*np.sqrt(np.clip(1-(x/w)**2, 0, 1))
def gm(x, w): return sst(w+.45, w-.35, np.abs(x))
def rimg(e, w=4., h=1.5):
    """gold border: relief and mask"""
    return h*np.sqrt(np.clip(1-((e-w/2)/(w/2))**2, 0, 1))-.8*g_(e-w-.7, .8), sst(w+.4, w-.3, e)
def mir(L): L = np.asarray(L, float); return np.r_[L, (L*[-1, 1])[::-1]]

# ---------------------------------------------------------------- torso
def body():
    """dark leather bodice with white shell parts, one closed form; shell and gold lie on it as relief"""
    t, v = grid(1500, 1150, -np.pi, np.pi, wrap=True); y = lerp(196., 352., v); P = torso(t, y); d = P[..., 1]/K; a = np.abs(d); front = np.cos(t) > 0
    yoke = mir(spl2([(0, 214), (12, 211), (24, 203), (34, 207), (29, 219), (38, 226), (51, 231), (50, 240), (56, 256), (59, 285), (50, 292), (20, 260), (0, 250)]))
    belly = mir([(0, 290), (34, 290), (31, 303), (34, 316), (39, 327), (24, 330), (9, 341), (0, 345)])
    bk = mir(np.r_[spl2([(0, 224), (14, 229), (26, 232), (39, 238), (27, 256), (11, 274), (4.5, 296), (4, 330)]), [(0, 330)]]); ntop = mir([(0, 190), (46, 190), (44, 205), (26, 206), (0, 209)])
    S = np.where(front, np.maximum(inside(d, y, yoke), inside(d, y, belly)), inside(d, y, ntop))
    r, m = rimg(S, 3.1, 1.6); white = sst(-.3, .3, S); D = 1.9*sst(-.6, 1., S)+r*(S > 0); gold = m*white
    for L, fr in (([(2, 304), (11, 311), (12, 323)], 1), ([(12, 323), (15, 315), (25, 310), (33, 318)], 1), ([(45, 298), (43, 312), (39, 327)], 1), ([(54, 300), (50, 313), (49, 327)], 1),
                  ([(39, 273), (33, 284), (20, 298), (15, 312), (14, 326)], 0), ([(30, 294), (22, 303), (28, 312), (33, 326)], 0), ([(47, 296), (38, 305), (34, 326)], 0), ([(46, 214), (39, 232), (24, 250), (9, 272), (4, 300), (3, 327)], 0), ([(50, 226), (42, 246), (28, 264), (15, 288), (9, 327)], 0)):
        q = pdist(a, y, spl2(L, 6)); k = front == bool(fr); D = D+k*bead(q, 1.25, 1.15); gold = np.maximum(gold, k*gm(q, 1.25))
    fan_ = np.abs(np.sin(np.arctan2(d, 352-y)*9))**.6*sst(302, 312, y)*sst(2.5, 6, S)*front; D = D+1.1*fan_
    p = sheet(P, 3.4*K, D*K, wu=True, c=P3(5, 0, 270), bone='chest', name='bodice'); w2 = two(white); a_ = dark(p.copy(), 5, 1.15); s = shell(p.copy(), None, 9, two(.8*(fan_-.5))); p.v = lerp(a_.v, s.v, w2[:, None])
    for k in ('col', 'rough', 'metal'): x, z = getattr(a_, k), getattr(s, k); setattr(p, k, lerp(x, z, w2[:, None] if x.ndim > 1 else w2))
    add(goldy(p, two(gold), 3))
def bust():
    """the big scallop on the chest: own thick plate, ribs fan out from the lower middle"""
    O = spl2([(0, 230), (14, 231.5), (30, 237), (44, 248), (52, 262), (53, 276), (47, 290), (38, 288.5), (25, 292), (13, 299), (0, 308.5)]); O[:, 0] = O[:, 0].clip(0); d, y, R = disc(O, (0, 272), 760); a = np.arctan2(d, 311-y); r = np.hypot(d, 311-y)
    cup = 9.5*g_(np.abs(d)-25, 19)*g_(y-265, 19)+3.2*(1-R**3); w = np.abs(np.cos(np.pi*a/1.62*4.5))**.62; rib = 2.7*(w-.75)*sst(8, 34, r)*sst(0, .10, 1-R)
    P = on(torso, d, y, 3.2+cup); e = rim_d(P, 'tblr'); h, m = rimg(e, 3.4, 1.7); p = sheet(P, 4.6*K, (rib*(1-m)+h+.25*np.sin(r*.62)*(1-m))*K, c=P3(-10, 0, 270), bone='chest', name='bust'); shell(p, None, 15, two(1.1*(w-.6)+.35*np.sin(r*.5))); p.col *= two(lerp(.62, 1.06, w)*(1-m)+m)[:, None]; add(goldy(p, two(m), 16))
def band(L, w=3.4, th=2.6, o=3., n=500, nu=26):
    """flat gold band lying on the chest along a line given in (d, y)"""
    C = spl2(L); s, u = grid(n, nu, 0, 1, -1, 1); i = np.linspace(0, 1, len(C)); D = np.interp(s, i, C[:, 0]); Y = np.interp(s, i, C[:, 1]); T = nrm(np.stack([np.gradient(D, axis=0), np.gradient(Y, axis=0)], -1)); P = on(torso, D-T[..., 1]*u*w, Y+T[..., 0]*u*w, o); x = np.abs(u)*w
    h = 1.1*np.sqrt(np.clip(1-u**2, 0, 1))+.7*g_(x-w*.72, .5)-.6*g_(x-w*.36, .45); return goldy(sheet(P, th*K, h*K, c=P3(0, 0, np.mean(Y)), bone='chest', name='trim'), 1., int(abs(D.sum())) % 50)
def gem(c, n, w, h, dep, seed, bone='chest', name='trim', rim=3., outline=None):
    """raised gold ornament: diamond with facets and a border"""
    c = np.asarray(c, float); n = nrm(A(*n)); r = nrm(np.cross(A(0, 0, 1), n)); u_ = np.cross(n, r); O = outline or [(0, -1), (.32, -.55), (1, -.08), (1.04, .06), (.35, .6), (0, 1)]; O = np.array([(a*w, b*h) for a, b in O], float); x, z, R = disc(O, (0, 0), 170); f = 1-(np.abs(x)/w+np.abs(z)/h)
    P = c+(r*x[..., None]+u_*z[..., None]+n*(dep*(1-R**4)*.5)[..., None])*K; e = rim_d(P, 'tblr'); hh, m = rimg(e, rim, 1.4); return goldy(sheet(P, 2.6*K, (hh+dep*.9*np.clip(f+.05, 0, 1)*sst(rim, rim+1, e))*K, c=c-n*.06, bone=bone, name=name), 1., seed)
def chest_trim():
    both(band([(6, 227), (18, 229), (34, 235.5), (48, 247), (56, 261), (57.5, 277), (53, 291)], 2.7, 2.6, 4.4)); both(band([(43, 232), (52, 243), (57.5, 258), (59.4, 274)], 2.4, 2.4, 3.6))
    c = on(torso, 0., 222., 6.); add(gem(c, (.86, 0, .5), 14, 8.5, 4.2, 71)); add(gem(c+A(.012, 0, .003), (.86, 0, .5), 5, 5.5, 4., 72, rim=1.2))
    t, v = grid(1200, 40, -np.pi, np.pi, wrap=True); y = 327-2.5*np.abs(np.sin(t))+2*sst(.5, .0, np.abs(t)); p = sheet(torso(t, y+(v-.5)*6, 3.6+1.6*np.sqrt(np.clip(1-(2*v-1)**2, 0, 1))), 2.4*K, wu=True, c=P3(10, 0, 327), bone='spine', name='trim'); add(goldy(p, 1., 77))
def collar():
    """standing collar, open in front in a V with rolled gold lips; dark panel at the sides"""
    for k in (1, -1):
        a, v = grid(620, 330, 0, 1); g0 = lerp(1.02, .10, v**.75); th = g0+(np.pi+.012-g0)*a; tm = np.minimum(th, np.pi); top = crv(tm, [0, .9, 1.4, 2.2, np.pi], [188, 183, 179, 177, 177]); bot = crv(tm, [0, .5, 1.1, 1.8, np.pi], [214, 210, 205, 200, 199]); y = lerp(top, bot, v)
        r = lerp(28.5, 32, v)+3.2*(1-v)**3+2.*(1-v)**6; P = P3(lerp(-7, -8, v)+(r*1.02+6*sst(.6, 1, v)*np.maximum(np.cos(th), 0))*np.cos(th), k*r*np.sin(th), y); e = rim_d(P, 'tl'); h, m = rimg(e, 3.2, 1.6); eb = rim_d(P, 'b'); dk = two(sst(1.25, 1.35, th)*sst(6., 7., e)*sst(3, 4, eb)); sid = th > 1.28; h2 = bead(e-6.2, .9, .8)*sid; m2 = gm(e-6.2, .9)*sid
        p = sheet(P, 3.*K, (h+h2)*K, c=P3(-7, 0, 200), bone='chest', name='collar'); shell(p, None, 31); q = dark(p.copy(), 32); p.col = lerp(p.col, q.col, dk[:, None]); p.rough = lerp(p.rough, q.rough, dk); add(goldy(p, two(np.maximum(m, m2)), 33))

# ---------------------------------------------------------------- hard shell slabs: thick, straight broken edges, grown in flakes, no gold
def flakes(X, Y, seed, w=11., h=21.):
    """overlapping growth flakes: every point belongs to the nearest seed, each flake is a small tilted facet. Returns height, tone, distance to the seam (px)"""
    rg = np.random.default_rng(seed); lo = A(X.min(), Y.min())-30; hi = A(X.max(), Y.max())+30; n = int(np.prod(hi-lo)/(w*h))+8; S = rg.uniform(lo, hi, (n, 2)); wx = 3.2*noise(np.stack([X*.07, Y*.045, 0*X+seed], -1), 1., 3); wy = 4.*noise(np.stack([X*.06, Y*.06, 0*X+seed+9], -1), 1., 4)
    q = np.stack([(X+wx)/w, (Y+wy)/h], -1).reshape(-1, 2); T = cKDTree(S/A(w, h)); d, i = T.query(q, k=2, workers=4); o = q-(S/A(w, h))[i[:, 0]]; tl = np.c_[rg.uniform(-.55, .55, n), rg.uniform(.35, 1.1, n)][i[:, 0]]; r = X.shape
    return ((o*tl).sum(1)+rg.uniform(-.35, .35, n)[i[:, 0]]).reshape(r), rg.uniform(-1, 1, n)[i[:, 0]].reshape(r), ((d[:, 1]-d[:, 0])*w*.6).reshape(r)
def slab(P, seed, cen, use='blr', th=8.5, bone='hips', name='plate', amp=1., tone=1., shade=None):
    """thick piece of shell. use = free edges that are broken; P must already carry the hem line"""
    X = np.cumsum(np.r_[np.zeros((1, P.shape[1])), np.linalg.norm(np.diff(P, axis=0), axis=-1)], 0)/K; Y = np.cumsum(np.c_[np.zeros((P.shape[0], 1)), np.linalg.norm(np.diff(P, axis=1), axis=-1)], 1)/K; h, tn, sm = flakes(X, Y, seed); e = rim_d(P, use); g = np.sin(Y*.55+2.*noise(np.stack([X*.05, Y*.03, 0*X+seed], -1), 1., 6)+.05*X)
    cr = noise(np.stack([X*.17, Y*.17, 0*X+seed], -1), 1., 8)+.55*noise(np.stack([X*.42, Y*.42, 0*X+seed], -1), 1., 9); bite = sst(1.5, -1.5, e-(3.0+3.0*cr)); fi = noise(np.stack([X*.42+.5*noise(np.stack([X*.03, Y*.03, 0*X+seed], -1), 1., 5), Y*.055, 0*X+seed], -1), 1., 7); fi2 = noise(np.stack([X*1.1, Y*.10, 0*X+seed], -1), 1., 17); vis = sst(-.45, .35, noise(np.stack([X*.05, Y*.05, 0*X+seed], -1), 1., 13)); D = ((.45+.45*vis)*h+.15*fi+.08*fi2+.06*g-.22*vis*np.exp(-(sm/.9)**2))*amp*(1-bite)-(2.4+.6*tn)*bite+.45*cr*bite
    p = sheet(P, th*K, D*K, c=cen, bone=bone, name=name, icol=PEARL*.42, edge=1.5*K); shell(p, None, seed, two(.40*tn*vis+.35*fi+.2*fi2), tone); c = p.col; bi, se = two(bite), two(np.exp(-(sm/.8)**2)*sst(-.1, .5, cr)*vis); c = lerp(c, hexc('#c3aa93')*np.clip(1+.25*two(cr), .6, 1.3)[:, None], (.72*bi)[:, None]); hue = two(tn); lum_ = (c@A(.3, .55, .15))[:, None]; c = c*(1+.17*two(np.sin(tn*9.)))[:, None]; c = lerp(c, lum_*A(1.10, .97, .84), (.55*sst(.1, .9, hue))[:, None]); c = lerp(c, lum_*A(.90, .98, 1.22), (.75*sst(-.1, -.9, hue))[:, None])
    q2 = two(np.exp(-(sm/1.5)**2)*sst(-.75, .35, noise(np.stack([X*.045, Y*.045, 0*X+seed], -1), 1., 23))*(1-bite)); c = lerp(c, hexc('#a8744f'), (.45*q2)[:, None]); warm = two(sst(16, 2, e)*(1-bite)); c = lerp(c, hexc('#cf9f7c'), (.26*warm)[:, None]); c = lerp(c, BONE*A(.80, .66, .55), (.30*se)[:, None]); n = len(c)//2
    if shade is not None: c = c*two(shade)[:, None]
    c[n:] *= .6; p.col = c; p.rough = np.clip(p.rough+.22*bi+.12*se, .25, .95); return p
def broken(q, seed, amp, n): return chip(q, seed, amp, n)
def studded(P, th, seed, bone, name, n, cen, wpx):
    """leather strap with bronze rivets; P[u across, v along]"""
    e = rim_d(P, 'lrtb'); p = sheet(P, th*K, (-.55*g_(e-1.8, .45)+.35*fbm(P, 60, 3, seed))*K, c=cen, bone=bone, name=name); yrsa.leather(p, hexc('#4a3024'), seed, 1.2); p.col = lerp(p.col, p.col*1.7, two(.35*sst(1.6, .3, e))[:, None]); N = gnormals(P); N = N*np.sign((N*(P-cen)).sum()); m = P.shape[0]//2; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[m], axis=0), axis=1))]; k = [int(np.searchsorted(L, x*L[-1])) for x in np.linspace(.10, 1-5*K/L[-1], n)]
    return p, goldy(yrsa.studs(np.array([P[m, j]+N[m, j]*(th*.5)*K for j in k]), np.array([N[m, j] for j in k]), wpx*.20, bone, seed), 1., seed, BRONZE*1.25)
def tongue_(u, v, L):
    """rounded lower end of a strap: v scaled so that the corners are cut"""
    return v*(1-.045*np.abs(u)**4)

# ---------------------------------------------------------------- shoulders: three thick slabs, leather strap with rivets at the root
def fan(a, F0, O, B, p1=.9, p2=.5):
    """curve round the shoulder: a = -pi/2 back .. 0 outside .. pi/2 front; points given as (d, y, f)"""
    c, s = np.cos(np.clip(a, -np.pi/2, np.pi/2)), np.sin(a); over = np.maximum(np.abs(a)-np.pi/2, 0); E = np.where(s > 0, F0[0], B[0]); Ye = np.where(s > 0, F0[1], B[1]); d = E+(O[0]-E)*np.abs(c)**p1-over*22; y = Ye+(O[1]-Ye)*np.abs(c)**p2-over*6; m, h = (F0[2]+B[2])/2, (F0[2]-B[2])/2; return P3(m+h*np.sign(s)*np.abs(s)**.95, d, y)
TIERS = [  # root front, outer, back | hem front, outer, back | bulge
    ((50, 226, 28), (62, 203, -20), (50, 226, -64), (58, 243, 33), (140, 254, -20), (58, 250, -76), 4.),
    ((58, 240, 24), (94, 224, -20), (58, 240, -62), (66, 274, 28), (147, 290, -21), (66, 283, -74), 2.5),
    ((62, 268, 16), (100, 258, -20), (62, 268, -56), (71, 304, 19), (143, 322, -22), (71, 313, -62), 2.)]
def chip(q, seed, amp, n=70):
    """broken edge: flat facets with sharp corners and a few deeper chips; q = 0..1 along the hem"""
    rg = np.random.default_rng(seed); x = np.sort(np.r_[0, rg.uniform(0, 1, n), 1]); y = rg.uniform(-.5, .5, n+2); d = rg.random(n+2) < .16; y[d] -= rg.uniform(.7, 1.6, d.sum()); return amp*np.interp(q, x, y)
def pad(p, row=0): p.wf = 'pad'; p.row = row; return p
def shoulder():
    cen = P3(-20, 55, 262)
    for k, (r0, r1, r2, h0, h1, h2, bul) in enumerate(TIERS):
        a, v = grid(900, 420, -1.56, 1.56); R = fan(a, r0, r1, r2, .7, .6); H = fan(a, h0, h1, h2, .36, .55); q = (a/1.56+1)/2; c = broken(q, 40+k, 1.5, 26); P = R+(H-R)*v[..., None]; ou = nrm(np.stack([np.sin(a)*.8, np.cos(a), .75+0*a], -1))
        P = P+ou*(bul*1.15*np.interp(v, [0, .25, .55, .70, 1], [0, .55, .95, .95, 0])*K)[..., None]+A(0, 0, 1)*(-c*sst(.86, 1, v)*K)[..., None]; both(pad(slab(P, 50+k, cen, 'blr', 8., 'armL', 'pauldron', 1., 1., lerp(.27, .96, sst(.08, .60, v))*lerp(1, .42, sst(.90, .985, v)) if k else lerp(.5, .96, sst(-.6, .3, v))*lerp(1, .42, sst(.91, .985, v))), k))
    # padded leather floor inside the shoulder plates, so that nobody looks into a hollow when the arm goes up
    a, v = grid(260, 60, -1.56, 1.56); H = fan(a, *TIERS[2][3:6], .36, .55); m0 = H.mean((0, 1))+A(0, 0, 26*K); P = m0+(H+A(0, 0, 22*K)-m0)*lerp(.18, .90, v)[..., None]+A(0, 0, 1)*(8*np.sin(np.pi*v)*K)[..., None]; q = sheet(P, 3*K, .8*np.sin(a*26)*K, c=m0+A(0, 0, -.2), bone='armL', name='padfloor'); yrsa.leather(q, DARKL*1.1, 77, 1.); both(pad(q, 2))
    s_, u = grid(620, 60, -1.75, 1.75); C = fan(s_, (49, 235, 33), (56, 198.5, -20), (49, 235, -70), .9, .7); T = nrm(np.gradient(C, axis=0)); out = nrm(np.stack([np.sin(s_)*.9, .35+0*s_, np.cos(s_)+.25], -1)); sd = nrm(np.cross(T, out)); P = C+sd*((u-.5)*12.5*K)[..., None]+out*(4*K)
    for q in studded(P.transpose(1, 0, 2), 3.6, 66, 'armL', 'strap', 11, cen, 9.): both(pad(q))
    for f, sg in ((36, 1), (-73, -1)):
        n = nrm(A(sg*.95, .35, .1)); c = P3(f, 51, 243); r, th = grid(90, 160, 0, 1, 0, 2*np.pi); x = nrm(np.cross(n, A(0, 0, 1))); z = np.cross(x, n); h = 2.+1.7*bead((r-.84)*9, 1.4, 1.)+1.3*np.sqrt(np.clip(1-(r/.36)**2, 0, 1)); both(pad(goldy(sheet(c+(x*(r*np.cos(th)*8.6)[..., None]+z*(r*np.sin(th)*8.6)[..., None]+n*h[..., None])*K, 2.2*K, c=c-n*.05, bone='armL', name='trim'), 1., 64)))

# ---------------------------------------------------------------- arms
SH = P3(-19, 58, 222); EL = P3(-14, 108, 352); WR = P3(3, 143, 440); FIN = P3(12, 150, 512)
SKIN = hexc('#9c6a4c')
def skin(p, seed=0, red=0.):
    """tanned skin; the last tone is matched to the head"""
    v = p.v; n = fbm(v, 16, 4, seed); m = fbm(v, 60, 4, seed+3); push(p, -.00016*sst(.35, .8, ridged(v, 330, 2, seed+5))); c = SKIN*np.clip(1+.16*n+.10*m, .6, 1.4)[:, None]; k = p.curv(4); cav = np.clip(-k*3, 0, 1)
    r = np.clip(np.broadcast_to(red, (len(v),))+.35*sst(.1, .5, fbm(v, 24, 3, seed+8)), 0, 1); c = lerp(c, SKIN*A(1.10, .88, .82), (.45*r)[:, None]); c = lerp(c, SKIN*A(.52, .40, .36), (.55*cav)[:, None]); mole = sst(.76, .86, noise(v, 95, seed+12)); p.col = lerp(c, SKIN*.42, (.55*mole)[:, None]); p.rough = np.clip(.47+.10*m-.05*n, .3, .7); p.metal[:] = 0; p.mat = 'skin'; return p
def arms():
    C = [P3(-19, 60, 215), P3(-19, 74, 255), P3(-19, 88, 295), P3(-17, 99, 328), EL, P3(-10, 119, 378), P3(-4, 132, 410), WR]
    def mus(t, a):
        G_ = lambda t0, w, a0, wa: np.exp(-((t-t0)/w)**2-((((a-a0+np.pi) % (2*np.pi))-np.pi)/wa)**2); return K*(2.2*G_(.34, .12, .2, .9)+2.*G_(.36, .13, 3.2, 1.)+1.3*G_(.52, .035, 3.4, .5)-1.*G_(.51, .03, .2, .7)+1.8*G_(.66, .10, 1.6, .9)+.9*G_(.05, .1, 1.6, 1.4))
    both(skin(tube(C, [r*K for r in (24, 24, 22.5, 21, 18.8, 18.6, 16.2, 13, 11.6)], 900, 220, flat=1.08, up=(1, 0, 0), bone='armL', name='armskin', disp=mus), 80))
    ax = nrm(WR-EL); f = nrm(A(1, 0, 0)-ax*ax[0]); sd = np.cross(f, ax); sd = sd if sd[1] > 0 else -sd; Lg = np.linalg.norm(WR-EL)/K; a, s = grid(900, 760, -np.pi, np.pi, wrap=True); u = np.cos(a)       # a = 0 on the outside of the arm
    top = lerp(12, -24, sst(-.25, 1., u)**1.1)+7*sst(-.4, -1, u)-3; end = Lg+4+3.5*sst(.4, 1, u); l = lerp(top, end, s); r = crv(l, [-30, -8, 8, 25, 45, 70, Lg, Lg+8], [30, 26.5, 24.6, 22.8, 20.8, 17.6, 15.2, 15.6]); flare = 3.4*sst(16, 0, l-top)**2+2.2*sst(9, 0, end-l)**2; X = a*21; c0 = EL+ax*(l*K)[..., None]+sd*(np.where(l < 0, l*.16, 0)*K)[..., None]
    P = c0+(sd*(u*(r+flare))[..., None]+f*(np.sin(a)*(r+flare)*1.06)[..., None])*K; e = rim_d(P, 'tb'); D, m = rimg(e, 3.4, 1.7); g = m.copy()
    for L, w in (([(-30, 6), (-14, 2), (8, 6), (24, 20), (27, 34), (16, 50), (6, 68), (2, 92)], 1.7), ([(0, -18), (2, -4), (8, 6)], 1.5), ([(-26, 92), (-16, 70), (-2, 54), (8, 72), (12, 92)], 1.5)): q = pdist(X, l, spl2(L, 5)); D = D+bead(q, w, 1.5)*(1-m); g = np.maximum(g, gm(q, w))
    ph = np.arctan2(X+2, 118-l)*11; w = np.abs(np.cos(ph+.3*np.sin(l*.05)))**.7; D = D+1.5*(w-.6)*(1-g)*sst(4, 14, l-top); p = sheet(P, 3.6*K, D*K, wu=True, c=lerp(EL, WR, .5), bone='foreL', name='vambrace'); shell(p, None, 90, two(w-.6)); p.col *= two(lerp(.76, 1.05, w)*(1-g)+g)[:, None]; both(goldy(p, two(g), 91))
def hand(side, curl):
    """bare hand from soft capsules: knuckles, tendons, creases, nails. curl 1 = closed round the shaft"""
    w = WR; ax = nrm(FIN-WR); back = nrm(A(0, 1, .0)-ax*ax[1]); fw = np.cross(back, ax); fw = fw if fw[0] > 0 else -fw; k_ = K*.92
    P = lambda l, t, h: w+(ax*l+fw*t+back*h)*k_; g = G(w-A(.075, .10, .19), w+A(.085, .10, .045), .0009); g.add(g.cap(P(-22, 0, 0), P(8, 0, 0), 11.8*K, 12.2*k_))
    for t, l in ((11, 33), (4, 35), (-4, 34), (-11, 31)): g.add(g.cap(P(4, t*.6, -.5), P(l, t, 1.), 8.0*k_, 6.2*k_), .012)
    g.add(g.ell(P(20, 9, -7), (10*k_, 8*k_, 13*k_)), .014); g.add(g.ell(P(22, -9, -6), (8*k_, 7*k_, 13*k_)), .012); JO = []; tips = []
    for i, (t, l0, seg, r) in enumerate(((12.2, 34, (20, 13, 9.5), 4.35), (4.1, 36, (22.5, 14.5, 10), 4.5), (-4.2, 35, (20.5, 13.5, 9.5), 4.25), (-11.6, 32, (16, 10, 8.5), 3.7))):
        q = P(l0, t, 1.2); an = 0.; base = np.radians([10+4*i, 20, 14]) if curl < .5 else np.radians([64, 92, 66]); spread = (t*.018)*(1-curl)
        for j, (sg, b) in enumerate(zip(seg, base)):
            an += b; dr = nrm(ax*np.cos(an)-back*np.sin(an)+fw*spread); up = nrm(back*np.cos(an)+ax*np.sin(an)); q2 = q+dr*sg*k_; g.add(g.cap(q, q2, r*k_*(1.05-.08*j), r*k_*(.95-.10*j)), .004 if j == 0 else .0022); g.add(g.ball(q+up*.6*k_)-r*(1.08-.07*j)*k_, .004); JO.append((q, dr, up, r, j)); q = q2
        tips.append((q, dr, up, r*.72))
    th = [P(8, 10, -3), P(22, 20, -8), P(36, 26, -11), P(48, 28, -14)] if curl < .5 else [P(8, 10, -5), P(23, 18, -15), P(37, 16, -26), P(46, 5, -31)]
    for j, r in enumerate((7.6, 5.6, 5.)): g.add(g.cap(th[j], th[j+1], r*k_, (5.8, 5.0, 3.9)[j]*k_), .010 if j == 0 else .003)
    d_ = nrm(th[3]-th[2]); o_ = fw*.75+back*.65; up = nrm(o_-d_*(o_@d_)); tips.append((th[3], d_, up, 4.2)); JO.append((th[2], d_, up, 5.2, 1)); p = g.mesh(bone='handL', name='hand'); p.smooth(3); v = p.v; D = 0*v[:, 0]; red = 0*D; dk = 0*D; nail = 0*D
    for q, dr, up, r, j in JO:
        x = v-q; l = x@dr/k_; h = x@up/k_; rad = np.linalg.norm(x-np.outer(x@dr, dr), axis=1)/k_; m = sst(r*1.9, r*1.25, rad); red += m*g_(l, 4.5)*(h > 0)*.8
        for o in ((-2.2, -.7, .8, 2.3) if j else ()): c = m*g_(l-o, .38)*sst(0, 1.5, h); D -= .22*c; dk += .5*c
        if j: c = m*g_(l, .6)*sst(0, -1.5, h); D -= .42*c; dk += .6*c
    for q, dr, up, r in tips:
        x = v-q; l = x@dr/k_; h = x@up/k_; s = x@np.cross(dr, up)/k_; m = sst(1.12, .92, np.sqrt((s/(r*.82))**2+((l+1.2)/(r*1.15))**2))*sst(.2, .8, h/r); nail = np.maximum(nail, m); D += .35*m-.45*np.exp(-((m-.5)/.22)**2)*(h > 0)
    l = (v-w)@ax/k_; t = (v-w)@fw/k_; b = (v-w)@back/k_
    for t0 in (11, 4, -4, -11): q = (l/34).clip(0, 1.05); D += .55*g_(t-t0*q, 1.3)*sst(6, 16, l)*sst(36, 28, l)*(b > 2)-.35*g_(t-(t0-3.6)*q, 1.4)*sst(8, 18, l)*sst(36, 28, l)*(b > 2)
    D += .32*g_(np.abs(t-(2+3*np.sin(l*.17)+.12*l)), .8)*sst(2, 9, l)*sst(32, 24, l)*(b > 3); push(p, D*k_); skin(p, 84, np.clip(red*.8, 0, 1)); p.col *= (1-.35*np.clip(dk, 0, 1))[:, None]; p.col = lerp(p.col, SKIN*A(1.30, 1.18, 1.16), (.75*nail)[:, None]); p.rough = lerp(p.rough, .28, nail); return p if side == 'L' else p.mirror()
def grip():
    """middle of the fist, direction of the shaft, side"""
    ax = nrm(FIN-WR); back = nrm(A(0, 1, 0)-ax*ax[1]); fw = np.cross(back, ax); fw = fw if fw[0] > 0 else -fw; c = WR+(ax*49-back*13.5)*K*.92; M = A(1, -1, 1); return c*M, (fw+ax*.05)*M, back*M

# ---------------------------------------------------------------- waist: wrapped sash, rope, buckle, tassels
def waist():
    t, v = grid(1500, 420, -np.pi, np.pi, wrap=True); y = lerp(328., 378., v); w = v*5.2+.55*np.sin(t+.6)*(1-v)+.35*np.sin(2*t+1)+.5*noise(np.stack([np.cos(t)*1.2, np.sin(t)*1.2, v*2.4], -1), 1., 5); f = 1-np.abs(np.sin(np.pi*w))**.55; y = lerp(y, 356+(y-356)*.42, g_(t, .32)); off = 4.5+3.2*np.sin(np.pi*np.clip(v*1.05, 0, 1))**.7-3.8*f+.25*np.sin(t*23+v*9)
    p = cloth(sheet(torso(t, y, off), 3*K, wu=True, c=P3(10, 0, 352), bone='spine', name='sashwrap'), 101); p.col *= two(lerp(.86, .28, f))[:, None]*A(.62, .74, .86); add(p)
def braid(C, r, bone, name='rope', up=(0, 0, 1), n=None, m=14, seed=0):
    """three-strand rope that follows a line; every strand has its own twisted fibres"""
    L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()/K; turns = L/(r*6.4); C = spline(C, max(int((n or L*2.2)*ek.Q), int(turns*9), 24)); _, X, Y = frames(C, up); t = np.linspace(0, 1, len(C)); out = []
    for k in range(3):
        a = 2*np.pi*(t*turns+k/3); Q_ = C+(X*np.cos(a)[:, None]+Y*np.sin(a)[:, None])*(r*.52*K); p = tube(Q_, r*.56*K, m=m, raw=True, up=up, bone=bone, name=name, disp=lambda s, b, k=k: r*K*.045*np.sin(b*5+s*turns*20+k)); f = np.sin(p.a*7+p.t*turns*28+k); c = ROPE*np.clip(1+.22*f+.30*fbm(p.v, 30, 4, seed+k), .4, 1.6)[:, None]; cen = np.linalg.norm(p.v-C[np.rint(p.t*(len(C)-1)).astype(int)], axis=1)/(r*K); p.col = c*lerp(.28, 1.12, sst(.45, 1.02, cen))[:, None]; p.rough[:] = .85; out.append(p)
    q = yrsa.join(out); q.name = name; q.mat = 'rope'; return q
def rope_belt():
    t = np.linspace(.27, 2*np.pi-.27, 60); add(braid(torso(t, 366+5*np.sin(np.minimum(t, 2*np.pi-t)*.9), 11.5), 6.2, 'hips', n=1500, seed=1))
    t = np.linspace(-.30, -2.9, 40); add(braid(skirt(t, 376+9*np.sin((t+.3)/(-2.6)*np.pi)**1.2, 14.), 5., 'hips', n=760, seed=5))
def tassel(top, L, bone, seed, r=5.):
    """knot, cap and a bundle of single cords"""
    rg = np.random.default_rng(seed); top = np.asarray(top, float); b, th = grid(150, 170, 0, 1, 0, 2*np.pi); R = np.interp(b, [0, .08, .22, .36, .44, .55, .70, .80, .9, 1], [2, 6, 8.2, 8, 5.6, 5.8, 7.8, 7.6, 6.6, 6.6])*r/5; p = Part((top+np.stack([R*np.cos(th), R*np.sin(th), -b*19], -1)*K).reshape(-1, 3), grid_f(*b.shape), ROPE, .7, bone=bone, name='tassel').orient(); push(p, .0011*(np.abs(np.sin(th*5+b*26))*sst(.5, .4, b)).ravel()+.0008*(np.abs(np.sin(b*70))*sst(.45, .5, b)).ravel()); p.col = ROPE*np.clip(1.05+.3*fbm(p.v, 40, 3, seed)+p.curv(3)*2.5, .3, 1.7)[:, None]; add(p); C = []
    for i in range(96):
        a = i*2.39996; q = np.sqrt((i+.5)/96); r0, r1 = q*6.2*r/5, q*13.5*r/5*rg.uniform(.92, 1.06); l = L*rg.uniform(.93, 1.05); u = np.linspace(0, 1, 7); wob = rg.uniform(-.6, .6, 2); rr = r0+(r1-r0)*u**.8; pts = top+np.stack([rr*np.cos(a)+wob[0]*np.sin(u*5), rr*np.sin(a)+wob[1]*np.sin(u*4), -17-l*u], -1)*K; c = tube(pts, 1.05*K, 60, 7, bone=bone, name='tassel'); c.col = hexc('#b7985f')*rg.uniform(.72, 1.2)*lerp(.45, 1., q**2)*(np.clip(.72+.45*c.t, 0, 1.1)*(1+.12*np.sin(c.a*2+c.t*60)))[:, None]; c.rough[:] = .85; C.append(c)
    q = yrsa.join(C); q.name = 'tassel'; q.mat = 'rope'; add(q)
def buckle():
    c = P3(77, 1, 366); n = nrm(A(1, 0, .10)); r = A(0, 1, 0); u = np.cross(n, r); O = spl2([(0, -24), (6, -21), (13, -18), (20, -13), (22.5, -6), (24.5, 2), (22, 9), (16, 16), (9, 18), (4, 22), (0, 24)]); O[:, 0] = O[:, 0].clip(0); x, z, R = disc(O, (0, 0), 420); P = c+(r*x[..., None]-u*z[..., None]+n*(4*(1-R**2)-.012*x**2)[..., None])*K
    e = rim_d(P, 'tblr'); add(goldy(sheet(P, 4*K, (bead(e-3.6, 3.4, 3.2)+.9*bead(e-8.2, 1.3, 1.1)*(1+.35*np.sin(np.arctan2(z, x)*34)))*K, c=c-n*.08, bone='hips', name='buckle'), 1., 111))
    O = spl2([(0, -11.5), (5, -10.5), (10, -8), (14, -4), (16, 1), (14, 6), (8.5, 9.5), (6, 13), (0, 14.5)]); O[:, 0] = O[:, 0].clip(0); x, z, R = disc(O, (0, 1), 420); a = np.arctan2(x, 15.5-z); w = np.abs(np.cos(a*6.2))**.6; P = c+(r*x[..., None]-u*z[..., None]+n*(5.5+7.5*(1-R**2.4))[..., None])*K; p = sheet(P, 2.6*K, 2.1*(w-.7)*sst(1., .82, R)*sst(1.5, 7, np.hypot(x, 15.5-z))*K, c=c-n*.08, bone='hips', name='buckle'); shell(p, None, 112, two(w-.5)); p.col *= two(lerp(.55, 1.08, w))[:, None]; add(p)
    for s in (1, -1):
        for j, o in enumerate((25.5, 31.5)): t = np.linspace(-1, 1, 12); add(goldy(tube(P3(74-.72*(o-24)-2.5*t**2, s*(o+0*t), 366+t*(11.5-j*1.5)), [2*K, 3.3*K, 3.7*K, 3.3*K, 2*K], 200, 34, flat=.9, up=(1, 0, 0), bone='hips', name='buckle'), 1., 114+j))
    add(gem(c+n*6*K+u*17.5*K, n, 4.5, 6, 2.5, 116, 'hips', 'buckle', 1.))
    for pts, L, sd in ((([70, -17, 372], [80, -20, 392], [82, -19, 415], [83, -20, 444]), 40, 3), (([72, -8, 384], [83, -6, 410], [84, 0, 450], [86, 1, 498]), 44, 4)):
        C = np.array([P3(*q) for q in pts]); add(braid(C, 4.7, 'skirtF', n=400, up=(1, 0, 0), seed=sd)); tassel(C[-1]+A(0, 0, .004), L, 'skirtF', sd)

# ---------------------------------------------------------------- skirt: rows of thick slabs that hang from straps, every row its own rigid group
HEM = [489, 583, 681, 752]; TOP = [376, 436, 528, 622]
def off_(k, y): return 1.5+.8*k+(13.5+.6*k)*np.clip((y-TOP[k])/(HEM[k]-TOP[k]), 0, 1.15)**1.15
def hemline(t, L): L = np.asarray(L, float); return np.interp(t, L[:, 0], L[:, 1])
def piece(k, s, t0, t1, L, seed, lift=0., y0=None, inner=None, n=16, bone='hips'):
    """slab between two angles; L = corners of the lower edge (angle, height); inner = distance of a straight upright front edge from the middle"""
    u, v = grid(int(300+380*(t1-t0)), 440); y0 = TOP[k] if y0 is None else y0; ta = t0+(t1-t0)*u; yb = hemline(ta, L); y = lerp(y0+0*yb, yb, v)+broken(u, seed, 1.5, n)*sst(.90, 1, v)
    if inner is not None: tl = ang(skirt, np.interp(y[0], [y0, yb[0, 0]], inner), y[0]); t = lerp(tl[None]+0*u, t1, u)+.006*broken(v, seed+5, 1., 24)*(1-u)**8
    else: t = ta+.012*broken(v, seed+5, 1., 24)*((1-u)**8-u**8)
    P = skirt(s*t, y, off_(k, y)+lift); m = P[len(P)//2, 0]; p = slab(P, seed, P3(0, 0, 600), 'blr', 8.5, bone, 'plate', 1., 1., lerp(.46, 1.05, sst(.12, .62, v))); p.wf = 'skirt'; p.row = k; p.side = s; add(p)
def plates():
    # front plates: her right (-1) and her left (+1), lower edge falls to the outside, then a cut corner
    piece(0, -1, .3, 1.62, [(.3, 455), (1.18, 487), (1.36, 490), (1.62, 473)], 301, 1., inner=(20, 27)); piece(0, 1, .3, 1.62, [(.3, 447), (1.15, 484), (1.38, 490), (1.62, 470)], 302, 1., inner=(24, 32))
    piece(1, -1, .25, 1.66, [(.25, 513), (1.16, 577), (1.34, 584), (1.66, 558)], 303, 1., inner=(20, 21)); piece(1, 1, .15, 1.66, [(.15, 566), (.30, 578), (.6, 560), (1.22, 580), (1.4, 583), (1.66, 556)], 304, 1., inner=(14, 10))
    piece(2, -1, .25, 1.68, [(.25, 598), (.36, 618), (1.12, 672), (1.32, 682), (1.68, 654)], 305, 1., inner=(20, 24)); piece(2, 1, .13, 1.68, [(.13, 647), (.4, 650), (1.0, 660), (1.33, 684), (1.68, 652)], 306, 1., inner=(14, 10))
    piece(3, -1, .5, 1.60, [(.5, 702), (.62, 712), (1.12, 744), (1.32, 753), (1.6, 726)], 307, 1., inner=(48, 59)); piece(3, 1, .6, 1.6, [(.6, 728), (1.0, 738), (1.36, 751), (1.6, 722)], 308, 1., inner=(52, 66))
    # back plates, half a row higher, lower edge falls to the back
    for s in (-1, 1):
        j = 10*(s > 0); piece(0, s, 1.48, 2.62, [(1.48, 446), (2.0, 470), (2.18, 474), (2.62, 455)], 310+j, 3.4); piece(1, s, 1.44, 2.66, [(1.44, 520), (2.02, 566), (2.2, 572), (2.66, 552)], 311+j, 3.4); piece(2, s, 1.42, 2.60, [(1.42, 600), (2.02, 655), (2.2, 662), (2.6, 640)], 312+j, 3.4); piece(3, s, 1.40, 2.56, [(1.4, 696), (2.0, 742), (2.24, 752), (2.56, 720)], 313+j, 3.4)
    # broad middle plates of the back, each one points to another side
    piece(0, 1, 2.52, 3.72, [(2.52, 418), (3.2, 420), (3.72, 424)], 330, 5.5, 374); piece(1, -1, 2.45, 3.62, [(2.45, 456), (3.05, 512), (3.2, 514), (3.62, 480)], 331, 6.5, 404)
    piece(2, -1, 2.35, 3.3, [(2.35, 575), (2.62, 583), (3.3, 548)], 332, 5.6, 470); piece(2, 1, 2.45, 3.78, [(2.45, 640), (3.08, 672), (3.2, 670), (3.78, 604)], 333, 5., 515); piece(3, -1, 2.50, 3.05, [(2.5, 722), (2.8, 706), (3.05, 694)], 334, 5., 620); piece(3, 1, 2.62, 3.36, [(2.62, 752), (3.02, 758), (3.36, 724)], 335, 4., 640)
    # splinters under the last row
    for s, t0, t1, L, q in ((-1, .78, 1.12, [(.78, 744), (.9, 775), (1.12, 758)], 341), (1, 1.72, 2.05, [(1.72, 746), (1.85, 777), (2.05, 757)], 342), (-1, 1.72, 2.05, [(1.72, 746), (1.88, 774), (2.05, 757)], 343), (1, .95, 1.2, [(.95, 750), (1.1, 768), (1.2, 756)], 344), (1, 2.3, 2.6, [(2.3, 757), (2.45, 775), (2.6, 746)], 345)): piece(3, s, t0, t1, L, q, -9., 640, n=7)
    # straps with rivets: (side, angle, from, to, row they lie on)
    for i, (s, t, a, b, k, lf) in enumerate(((-1, .80, 380, 493, 0, 1), (-1, 1.32, 380, 434, 0, 1), (1, 1.02, 380, 441, 0, 1), (-1, 1.20, 470, 521, 1, 1), (1, 1.30, 470, 517, 1, 1), (-1, 1.10, 562, 615, 2, 1), (1, 1.18, 560, 619, 2, 1), (-1, 1.05, 664, 706, 3, 1), (1, 1.62, 380, 478, 0, 3.4), (-1, 1.72, 380, 452, 0, 3.4), (1, 2.05, 455, 575, 1, 3.4), (1, 1.55, 545, 616, 2, 1),
            (-1, 2.05, 380, 418, 0, 3.4), (1, 2.35, 380, 418, 0, 3.4), (-1, 3.05, 378, 425, 0, 5.5), (-1, 2.72, 378, 434, 0, 5.5), (-1, 2.42, 440, 486, 1, 3.4), (-1, 1.95, 455, 512, 1, 3.4), (-1, 3.08, 496, 573, 2, 5.), (-1, 2.08, 560, 644, 2, 3.4), (1, 2.15, 556, 626, 2, 3.4), (1, 1.78, 556, 640, 2, 3.4))):
        w, v = grid(46, 420, -1, 1); y = lerp(a, b, tongue_(w, v, b-a)); rr = np.linalg.norm(skirt(s*(t+.01), 600.)-skirt(s*t, 600.))/K/.01; P = skirt(s*(t+w*5.9/rr), y, off_(k, y)+lf+7.6)
        for q in studded(P, 3.0, 350+i, 'hips', 'strap', max(3, int((b-a)/15)), P3(0, 0, 600), 9.): q.wf = 'skirt'; q.row = k; q.side = s; add(q)
    t, v = grid(900, 420, 0, 1); y = lerp(378., 700., v); o = ang(skirt, np.interp(y, [380, 500, 600, 700], [16, 14, 16, 62]), y); a = lerp(o, 2*np.pi-o, t); p = sheet(skirt(a, y, -7-2.*np.sin(a*17)*v), 2.4*K, c=P3(0, 0, 600), bone='hips', name='lining', icol=DARKL*.55); yrsa.cloth(p, DARKL*.8, 170, 0.); p.wf = 'skirt'; add(p)

# ---------------------------------------------------------------- the two falls of the sash, with gold embroidery
_vine = None
def vine():
    """one tile of the border: waved stem with curls and leaves, as signed distance (length 2.6 : height 1)"""
    global _vine
    if _vine is None:
        W, H = 1040, 400; im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); L = lambda q, w: d.line([(a*W, (1-b)*H) for a, b in q], fill=255, width=w, joint='curve'); x = np.linspace(-.1, 1.1, 400); L(np.c_[x, .5+.23*np.sin(2*np.pi*x)], 30)
        for o in (-1, 0, 1):
            for c, s, h in ((.25, -1, .36), (.75, 1, .64)):
                a = np.linspace(0, 4.6, 90); r = .30*np.exp(-a*.42); L(np.c_[c+o+.02+r*np.cos(a+2.6)*.36, h+s*r*np.sin(a+2.6)*.9], 24); z = np.linspace(0, 1, 30); q = np.c_[c+o+.10+.10*z, h+s*(.05+.34*z**.7)]; L(q, 20); e = q[-1]; d.ellipse([e[0]*W-30, (1-e[1])*H-22, e[0]*W+30, (1-e[1])*H+22], fill=255)
        m = np.asarray(im) > 127; _vine = ((distance_transform_edt(m)-distance_transform_edt(~m))/H).astype(np.float32)
    return _vine
def border(e, along, w=19.):
    """relief and gold mask of the embroidered border; e = distance from the edge, along = running length"""
    T = vine(); H, W = T.shape; z = (e-6)/(w-8); q = map_coordinates(T, [np.clip(1-z, 0, 1)*(H-1), (along/(w*2.3) % 1)*W-.5], order=1, mode='grid-wrap')*(w-8); m = sst(-.45, .35, q)*sst(.0, .08, z)*sst(1, .92, z); return .9*m+bead(e-1.6, 1.8, 1.)+.8*bead(e-w, 1.1, .9), np.maximum(m, np.maximum(sst(3.4, 2.8, e), gm(e-w, 1.0)))
def fall(YL, DL, DR, hem, off0, seed, folds_, bone, y0, edge, back=False):
    """hanging cloth on the skirt: left and right edge as distance from the middle over the height; hem = (u, height) corners"""
    u, v = grid(760, 1250); H = crv(u, *hem)+1.2*np.sin(u*7+seed); y = lerp(y0, H, v); ys = np.linspace(y0, 830, 90); yc = np.clip(ys, 376, 850); aL = ang(skirt, crv(ys, YL, DL), yc, back); aR = ang(skirt, crv(ys, YL, DR), yc, back)
    if back: aL, aR = [np.where(a < 0, a+2*np.pi, a) for a in (aL, aR)]
    t = lerp(np.interp(y, ys, aL), np.interp(y, ys, aR), u); f = 0; q = u+.05*np.sin(v*4+seed)+.10*(v-.5)*np.sin(u*3)
    for c, w, h in folds_: x = (q-c-.05*np.sin(v*3+c*9)*v)/w; f = f+h*np.exp(-(np.sqrt(x**2+.05))**1.4)*np.interp(v, [0, .06, .3, 1], [.45, .65, .85, 1.])
    f = f+.6*np.sin(q*40+3*v)*sst(.35, .0, v)+2.4*noise(np.stack([u*4, v*3.4, 0*u+seed], -1), 1., 3)*sst(.15, .6, v); off = off0+np.interp(v, [0, .08, .5, 1], [6, 13, 21, 20])+f+5*np.sin(np.pi*2*v+u*2)*sst(.55, 1., v)
    P = skirt(t, np.clip(y, 376, 850), off); e = rim_d(P, edge); al = np.cumsum(np.r_[np.zeros((1, P.shape[1])), np.linalg.norm(np.diff(P, axis=0), axis=-1)], 0)/K; av = np.cumsum(np.c_[np.zeros((P.shape[0], 1)), np.linalg.norm(np.diff(P, axis=1), axis=-1)], 1)/K; h, m = border(e, np.where(rim_d(P, 'b') < e+.5, al, av), 15.); vis = sst(.03, .08, v); h, m = h*vis, m*vis
    p = cloth(sheet(P, 4.2*K, 1.3*h*K, c=P3(0, 0, 600), bone=bone, name='sash'), seed); fr = two((f-f.min())/(np.ptp(f)+1e-6)); p.col *= lerp(.26, .92, np.clip(fr, 0, 1)**1.1)[:, None]*A(.62, .74, .86); p.col = lerp(p.col, p.col*1.6, (sst(.15, .5, fbm(p.v, 40, 4, seed+7))*.16)[:, None]); mm = two(m); mm[len(mm)//2:] = 0; goldy(p, mm*.92, seed+9, hexc('#b08a3e')); p.metal *= .55; p.wf = 'sash'; add(p)
FY = [376, 400, 480, 560, 640, 740, 820]
def sash():
    F_ = [(.03, .08, 7), (.20, .10, 14), (.36, .06, 7), (.52, .10, 15), (.70, .07, 10), (.90, .08, 9)]
    fall(FY, [-4, 0, 8, 16, 32, 54, 62], [44, 47, 58, 68, 78, 95, 97], ([0, .3, .62, .85, 1], [742, 778, 809, 795, 768]), 4.5, 181, F_, 'sash1', 377, 'rb')
    fall(FY, [37, 42, 56, 66, 76, 85, 87], [4, 6, 14, 22, 26, 26, 30], ([0, .12, .4, .7, 1], [806, 812, 790, 762, 742]), 7.5, 191, F_, 'sash2', 377, 'rb', True)

# ---------------------------------------------------------------- legs: trousers, sea boots with straps, shell greaves
LEG = dict(y=[380, 450, 560, 640, 700, 760, 820, 900], f=[8, 10, 16, 21, 17, 12, 10, 10], d=[34, 40, 45, 47, 47, 47, 47, 47], rf=[38, 40, 35, 28, 26, 24, 22, 22], rd=[34, 35, 31, 26, 24.5, 22, 20, 20])
def leg(t, y, o=0.): a, b, c, e = (crv(y, LEG['y'], LEG[k]) for k in ('f', 'd', 'rf', 'rd')); return P3(a+(c+o)*np.cos(t), b+(e+o)*np.sin(t), y)
def boot(BL):
    """soft worn sea boot: slouching shaft, plain rounded foot, flat stitched leather sole. f forward, d outward from the leg's middle"""
    from ek import smin
    g = G(P3(-34, 8, 910), P3(125, 90, 752), .0012); Xf, Dd, h = g.X/K, g.Y/K-47, g.Z/K; TO = .12; l = ((Xf-10)*np.cos(TO)+Dd*np.sin(TO)+10).astype('f'); s = (-(Xf-10)*np.sin(TO)+Dd*np.cos(TO)).astype('f'); y = 900-h; Y = [752, 768, 790, 820, 850, 875, 900]; T = lambda v: crv(y, Y, v).astype('f')
    dist = lambda f: f/np.maximum(np.sqrt(sum(q**2 for q in np.gradient(f, g.vox))), 3.)
    shaft = np.sqrt(((Xf-T([10.5, 10.5, 10, 9, 8, 7, 7]))/T([30, 30, 27.5, 26, 26.5, 27, 27]))**2+(Dd/T([27.5, 27.5, 24.5, 22.5, 22.5, 23, 23]))**2)-1; shaft = np.maximum(dist(np.broadcast_to(shaft, g.n).astype('f')), np.maximum((h-134)*K, (14-h)*K))
    LX = [-22, -19, -12, 2, 20, 40, 60, 78, 94, 106, 111.5]; w, H, m = [crv(l, LX, v).astype('f') for v in ([4, 14, 21, 23.5, 22.5, 22.5, 25.5, 28, 25.5, 16, 4], [36, 52, 62, 68, 68, 57, 43, 34, 28, 22, 15], [0, 0, 0, 0, 0, .5, 1.5, 2., 1.5, .5, 0])]; up = np.clip((h-7)/(H-7), 0, 4)
    ft = (np.abs((s-m)/w)**2.4+up**2.3)**(1/2.35)-1+np.maximum(-22-l, l-111.5).clip(0)*.9; ft = dist(np.broadcast_to(ft, g.n).astype('f')); g.d = np.maximum(smin(shaft.astype('f'), ft.astype('f'), .024), ((5-h)*K).astype('f')).astype('f')
    p = g.mesh(bone='shinL', name='boot'); p.smooth(3); v = p.v; Xf, Dd, h = v[:, 0]/K, v[:, 1]/K-47, v[:, 2]/K; t = np.arctan2(Dd, Xf-9); y = 900-h; fo = folds(t, y, 31, .15); A_ = np.interp(h, [14, 32, 50, 66, 84, 100, 120, 134], [.4, 1.4, 4.4, 6.4, 6.2, 5., 2.8, 1.2])*np.interp(Xf, [30, 60, 90, 112], [1, .75, .5, .3]); D = A_*(fo-.45); q = Xf-62-.02*Dd**2
    for c, a in ((-9, .8), (0, 1.1), (8, .7)): D += a*(.8*g_(q-c-2.6, 2.)-1.2*g_(q-c, .9))*sst(18, 28, h)
    sd = np.abs(Xf-lerp(7, 34, sst(66, 20, h)))*(np.abs(np.sin(t)) > .45); D += (.8*g_(sd, 1.2)-1.1*g_(sd-1.9, .5))*sst(22, 28, h); D -= .8*g_(h-11.5, .7); st = np.arange(0, 1); push(p, D*K); push(p, .0005*fbm(v, 60, 3, 3)-.0004*sst(.62, .85, ridged(v, 75, 3, 5))); yrsa.leather(p, BL, 112, .7); sh = np.clip(.38+1.1*fo, .35, 1.4); p.col *= lerp(1, sh, np.clip(A_/4, 0, 1)*.95)[:, None]
    k = p.curv(4); sc = np.clip(k*3+.35*fbm(p.v, 30, 4, 77), 0, 1)+.5*sst(.1, .5, fbm(p.v, 26, 4, 78))*sst(60, 20, h); p.col = lerp(p.col, hexc('#8a6c50'), (.42*np.clip(sc, 0, 1))[:, None]); both(p)
    lx = np.linspace(-24.5, 115, 400); hw = crv(lx, np.r_[-24.5, LX[1:-1], 115], [0, 15.5, 22.5, 25.5, 24.5, 24.5, 27.5, 30.5, 28, 19.5, 0]); mid = crv(lx, LX, [0, 0, 0, 0, 0, .5, 1.5, 2., 1.5, .5, 0]); O = np.r_[np.c_[lx, mid+hw], np.c_[lx, mid-hw][::-1][1:]]; c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; s, th = grid(1300, 150, 0, 1, 0, 1, wrap=True); q = np.stack([np.interp(s*c[-1], c, O[:, i]) for i in (0, 1)], -1); r = np.interp(th, [0, .34, .40, .44, .56, .60, .66, 1], [0, .95, .985, 1, 1, .985, .95, 0]); q = O.mean(0)+(q-O.mean(0))*r[..., None]; z = np.interp(th, [0, .40, .44, .56, .60, 1], [8, 8, 7, 1, 0, 0])+np.interp(q[..., 0], [70, 115], [0, 3.])
    e = (1-r)*24; z = z+(th < .5)*(1.1*np.clip(np.sin(s*c[-1]*1.15), -.3, 1)*g_(e-1.9, .8)); X = 10+(q[..., 0]-10)*np.cos(TO)-q[..., 1]*np.sin(TO); Y_ = 47+(q[..., 0]-10)*np.sin(TO)+q[..., 1]*np.cos(TO); p = Part(P3(X, Y_, 900-z).reshape(-1, 3), grid_f(*s.shape, True, False), (.5,)*3, .8, bone='footL', name='sole').orient(); push(p, .0006*fbm(p.v, 40, 3, 7)); yrsa.leather(p, hexc('#4a3728'), 116, .9); p.col = lerp(p.col, hexc('#b08e62'), (((th < .5)*np.clip(np.sin(s*c[-1]*1.15), 0, 1)*g_(e-1.9, .8)*.8).ravel())[:, None]); both(p)
def legs():
    t, v = grid(620, 760, -np.pi, np.pi, wrap=True); y = lerp(385., 775., v); w = 3.4*(folds(t, y, 12, .11)-.4)*np.interp(y, [385, 560, 600, 650, 700], [.3, .3, 1.1, 1., .4]); both(yrsa.leather(sheet(leg(t, y, w), 2.4*K, wu=True, c=P3(12, 45, 560), bone='thighL', name='trousers'), hexc('#2a2624'), 110, .8))
    BL = hexc('#3a2b23'); boot(BL); T = np.linspace(-np.pi, np.pi, 181); bo = [p for p in parts if p.name == 'boot' and p.v[:, 1].mean() > 0][0]
    def girth(y, o=0.):
        """outline of the boot shaft at a height, as distance over the angle round the ankle"""
        q = bo.v/K; m = np.abs(GROUND-q[:, 2]-y) < 2.; c = A((q[m, 0].max()+q[m, 0].min())/2, (q[m, 1].max()+q[m, 1].min())/2); a = np.arctan2(q[m, 1]-c[1], q[m, 0]-c[0]); r = np.hypot(q[m, 1]-c[1], q[m, 0]-c[0]); R = np.array([np.max(r[np.abs((a-x+np.pi) % (2*np.pi)-np.pi) < .12], initial=0) for x in T]); return c, gaussian_filter(R, 4, mode='wrap')+o
    def strap(y, hw, seed, slope=0.):
        c, R = girth(y); t, u = grid(700, 90, -np.pi, np.pi, wrap=True); r = np.interp(t, T, R)+2.2; yy = y+(2*u-1)*hw+slope*np.cos(t); P = P3(c[0]+r*np.cos(t), c[1]+r*np.sin(t), yy); e = np.minimum(u, 1-u)*2*hw; p = sheet(P, 3.4*K, (-.7*g_(e-2., .5)+.4*fbm(P, 60, 3, seed))*K, wu=True, c=P3(c[0], c[1], y), bone='shinL', name='strap'); both(yrsa.leather(p, BL, seed, 1.15))
        ta = 1.05; pt = lambda dt, dy, o: P3(c[0]+(np.interp(ta+dt, T, R)+o)*np.cos(ta+dt), c[1]+(np.interp(ta+dt, T, R)+o)*np.sin(ta+dt), y+dy+slope*np.cos(ta+dt)); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; L = []
        for j in range(4):
            for z in np.linspace(.1, .9, 6): x = lerp(A(*q[j]), A(*q[(j+1) % 4]), z); L.append(pt(x[0]*.36, x[1]*(hw+2.2), 6.2))
        both(goldy(tube(np.array(L+[L[0]]), 1.5*K, 220, 18, bone='shinL', name='rivets'), 1., seed, GOLD*.8)); both(goldy(tube(np.array([pt(x, 0, 6.8) for x in np.linspace(-.34, .3, 5)]), 1.1*K, 50, 12, bone='shinL', name='rivets'), 1., seed, GOLD*.8))
        S = [(pt(x, 0, 4.6), nrm(pt(x, 0, 9)-pt(x, 0, 0))) for x in (-1.5, -1., .75, 1.1)]; r_ = yrsa.studs(np.array([x[0] for x in S]), np.array([x[1] for x in S]), 1.5, 'shinL', seed); both(goldy(r_, 1., seed))
    strap(792, 6.2, 141); strap(817, 6.2, 142); c, R = girth(768); t, u = grid(700, 170, -np.pi, np.pi, wrap=True); r = np.interp(t, T, R)+1.8+5.*sst(.5, 0, u)**1.5; y = lerp(763+2.5*np.sin(2*t+1), 783, u); P = P3(c[0]+r*np.cos(t), c[1]+r*np.sin(t), y); both(yrsa.leather(sheet(P, 4.2*K, (1.3*(folds(t, y, 9, .2)-.4)+.8*sst(3, 2, u*24))*K, wu=True, c=P3(c[0], c[1], 765), bone='shinL', name='boot'), BL, 143, .95))
    a, v = grid(820, 1000, -1, 1); aa = np.abs(a); y = lerp(651+15*aa**1.4, 768-4*aa, v); t = a*np.interp(y, [650, 690, 740, 770], [1.75, 1.95, 1.85, 1.75]); X = t*np.interp(y, [650, 690, 770], [25, 25, 20]); shp = np.interp(y, [650, 664, 686, 702, 726, 770], [7, 9.5, 10.5, 9.0, 8.0, 5.5]); P = leg(t, y, shp+3.4*np.exp(-(X/9)**2)*sst(690, 740, y)); e = rim_d(P, 'tblr'); D, m = rimg(e, 3.3, 1.7); g = m.copy(); AX = np.abs(X)
    for L, w in (([(0, 664), (9, 671), (17, 686), (24, 702), (30, 709)], 1.7), ([(30, 702), (20, 708), (10, 720), (3, 736), (2, 768)], 1.7)): q = pdist(AX, y, spl2(L, 6)); D = D+bead(q, w, 1.7)*(1-m); g = np.maximum(g, gm(q, w))
    kn = sst(704, 688, y+.25*AX); w = np.where(y < 722, np.abs(np.cos(np.arctan2(X, 748-y)*13))**.65, np.abs(np.cos(X*.26))**.7); D = D+1.9*(w-.6)*lerp(.55, 1, kn)*(1-g); p = sheet(P, 4.4*K, D*K, c=P3(-5, 47, 710), bone='shinL', name='greave'); shell(p, None, 121, two(w-.6)); p.col *= two(lerp(.70, 1.06, w)*(1-g)+g)[:, None]; both(goldy(p, two(g), 122))
    gb = G(P3(-60, -80, 490), P3(65, 80, 345), .005); gb.add(gb.ell(P3(8, 0, 405), (42*K, 60*K, 46*K))); add(dark(gb.mesh(bone='hips', name='under'), 123))

# ---------------------------------------------------------------- harpoon, measured on heldin-kampf-final-b.png (28 = point, 908 = foot, fist at 345)
HL = 2.10
def harpoon(at, a, side, bone='itemR'):
    """measured on heldin-harpune-final.png: x = 31 point .. 1645 foot, half widths in pixels of that picture; the fist closes at x = 680"""
    a = nrm(A(*a)); f = nrm(A(*side)-a*(A(*side)@a)); e = np.cross(a, f); S = HL/1614; z_ = lambda x: (680-np.asarray(x, float))*S; W = lambda z, s, h: at+a*np.asarray(z, float)[..., None]+e*np.asarray(s, float)[..., None]+f*np.asarray(h, float)[..., None]; mm = .001
    z, th = grid(2600, 90, float(z_(1600)), float(z_(320)), 0, 2*np.pi); R = np.interp(z, z_([1600, 420, 380, 320]), [19.5, 19, 18, 13]); p = Part(W(z, R*mm*np.cos(th), R*mm*np.sin(th)).reshape(-1, 3), grid_f(*z.shape), BRONZED, .5, .75, bone=bone, name='shaft').orient(); n = fbm(p.v, 24, 5, 4); push(p, .0006*n-.0009*sst(.35, .7, fbm(p.v, 55, 3, 3))); p.col = lerp(BRONZED*.9, BRONZE, sst(-.05, .45, n+.25*fbm(p.v, 80, 3, 5))[:, None]*.8)*np.clip(1+.4*n, .4, 1.7)[:, None]; p.metal[:] = .75; p.rough = np.clip(.45+.2*n, .28, .85); add(p.wear(GOLDL*.8, .35, 3., .35, .5, 40))
    def lathe(zs, rs, seed):
        t, th = grid(26*len(zs), 110, 0, 1, 0, 2*np.pi); i = np.linspace(0, 1, len(zs)); r = np.interp(t, i, rs)*mm; q = Part(W(np.interp(t, i, zs), r*np.cos(th), r*np.sin(th)).reshape(-1, 3), grid_f(*t.shape), BRONZE, .4, .9, bone=bone, name='ring').orient(); goldy(q, 1., 210+seed, GOLD*.80); pt = sst(.25, .5, fbm(q.v, 45, 4, 9))*np.clip(-q.curv(3)*3+.35, 0, 1); q.col = lerp(q.col, hexc('#4d6f62'), (.5*pt)[:, None]); add(q)
    for i, (x, h, r) in enumerate(((365, 38, 27), (447, 20, 23), (597, 21, 23), (750, 29, 25.5), (1010, 29, 24), (1167, 29, 24), (1480, 25, 23.5), (1614, 44, 27))):
        lathe(np.array([-1, -1, -.82, -.62, -.52, .52, .62, .82, 1, 1])*h/2*S+float(z_(x)), np.array([12, r, r+1.8, r+1.4, r-1.4, r-1.4, r+1.4, r+1.8, r, 12]), i)
        if h > 24: k = np.arange(4)*np.pi/2+.3; add(goldy(yrsa.studs(np.array([W(z_(x), (r-1.4)*mm*np.cos(b), (r-1.4)*mm*np.sin(b)) for b in k]), np.array([e*np.cos(b)+f*np.sin(b) for b in k]), 1.7, bone, i), 1., i))
    lathe(z_(np.array([1636, 1641, 1646, 1647])), [24, 22, 13, 0], 20)
    O = np.array([(0, 0), (9, 40), (20, 90), (33, 150), (42, 200), (47, 234), (44, 233), (33, 206), (23, 185), (15, 172), (11, 176), (10, 230), (11, 296), (0, 300)], float)*S; x, y, R_ = disc(O, (0, 150*S), 420); ed = 1-R_
    for s in (1, -1):
        h = np.minimum(.017*np.clip(1-np.abs(x)/(.005+.24*np.clip(y, .0, 1)), 0, 1)**.85*sst(0, .06, y)+.002, .0010+.034*ed); q = Part(W(z_(31)-y, x, s*h).reshape(-1, 3), grid_f(*x.shape), BRONZE, .4, .9, bone=bone, name='point')
        if (q.normals()@f).mean()*s < 0: q.f = q.f[:, ::-1]
        nn = fbm(q.v, 40, 4, 6); push(q, .0005*nn); goldy(q, 1., 230, GOLD*.92); q.col = lerp(q.col, GOLDL*.9, (.55*sst(.10, .02, ed).ravel()*sst(-.2, .3, nn))[:, None]); add(q)
    for s in (1, -1): add(goldy(tube(W(z_([338, 326, 312, 294, 268]), s*A(9, 21, 32, 36, 31)*S, A(0, 0, 0, 0, 0.)), [r*mm for r in (8.5, 10, 8.4, 5.8, .5)], 260, 36, flat=.6, up=f, bone=bone, name='ring'), 1., 240+s, GOLD*.85))
    # rope: loose helix, three half turns seen from the side, both ends tied behind a ring
    Y = np.linspace(415, 1480, 110); ph = np.interp(Y, [415, 540, 740, 950, 1160, 1330, 1480], np.arange(7)*np.pi); wd = np.interp(Y, [415, 470, 540, 740, 950, 1160, 1330, 1420, 1480], [30, 36, 54, 54, 53, 54, 52, 38, 28])*mm; add(braid(W(z_(Y), -wd*np.cos(ph), wd*np.sin(ph)*np.clip(.030/wd, .55, 1.)), 4.8, bone, n=1500, up=tuple(f), seed=34))
    for yc, sd in ((420, 30), (1474, 40)):
        for i in range(2): t = np.linspace(0, 2*np.pi*1.05, 24); add(braid(W(z_(yc)+.0125*(i-.5)+t*.0016, .0245*np.cos(t), .0245*np.sin(t)), 3., bone, n=170, m=10, up=tuple(a), seed=sd+i))

def make(q=.5, only=None, hands='game', weapon=True):
    """hands: 'game' = right fist on the harpoon, 'sheet' = both hanging open"""
    ek.Q = q; parts.clear(); yrsa.parts.clear(); S = dict(body=body, bust=bust, trim=chest_trim, collar=collar, shoulder=shoulder, arms=arms, waist=waist, rope=rope_belt, buckle=buckle, plates=plates, sash=sash, legs=legs)
    for k, f in S.items():
        if only is None or k in only: f()
    if only is None or 'hand' in only: add(hand('L', 0.), hand('R', 1. if hands == 'game' else 0.))
    if weapon and (only is None or 'harpoon' in only): harpoon(*grip())
    for p in parts:                       # to the outline of the sheet: slimmer skirt, shallower behind, shoulders a little narrower
        wf = getattr(p, 'wf', None)
        if wf in ('skirt', 'sash') or p.name in ('under', 'tassel'):
            t = sst(385, 560, GROUND-p.v[:, 2]/K); b = sst(450, 740, GROUND-p.v[:, 2]/K); x = p.v[:, 0]; fl = sst(575, 770, GROUND-p.v[:, 2]/K); p.v[:, 0] = np.where(x > 0, x*(1-.07*t+.08*fl), x*(1-.05*t-.15*b+.10*fl)); p.v[:, 1] *= 1-.045*t+.115*fl      # fl: the two lower rows swing out like a bell
        elif wf == 'pad': p.v[:, 1] *= 1-.05*sst(70*K, 150*K, np.abs(p.v[:, 1]))
        elif p.name == 'armskin': yy = GROUND-p.v[:, 2]/K; t = sst(300, 235, yy); c = np.sign(p.v[:, 1].mean())*50*K; p.v[:, 1] = lerp(p.v[:, 1], c+(p.v[:, 1]-c)*.72, t); p.v[:, 0] = lerp(p.v[:, 0], -19*K+(p.v[:, 0]+19*K)*.72, t); p.v[:, 2] -= 11*K*t
        elif p.name in ('boot', 'sole') or (p.name in ('strap', 'rivets') and str(p.bone).startswith('shin')): c = np.sign(p.v[:, 1].mean())*LEG['d'][-1]*K; p.v[:, 1] = c+(p.v[:, 1]-c)*.94
    return list(parts)
