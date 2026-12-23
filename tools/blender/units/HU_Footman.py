"""HU_Footman: heavy foot soldier of the kingdom (reference 03-armee-menschen.jpg, first from the left).
This file also holds the shared look of the human infantry; other units may import from it:
  falcon_up() filigree() knot()  heraldry   |  Lay, lay_on  stamps on curved cloth in metres along the hem
  dyed, painted  materials                  |  gorget, greaves, robust arm pieces"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial import cKDTree
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, mats, moves
from kit.main import kit_main

# ---------------------------------------------------------------- ornaments (own heraldry of the kingdom)
def falcon_up():
    "falcon rising: steep wings with separate pinions, head turned, fan tail.  Fills x -.72..., y -1..1"
    P = []; arm = catmull(A([.10, .16, 0], [.20, .42, 0], [.32, .66, 0], [.40, .86, 0]), 40)[:, :2]
    for t, a, L, w in ((1., 74, .20, .058), (.90, 50, .32, .068), (.76, 28, .40, .074), (.61, 7, .43, .074), (.46, -13, .42, .071), (.30, -32, .38, .066), (.14, -50, .32, .058)):
        x, y = arm[int(t * 39)]; P.append(emblem.feather(x + .015, y - .06, a, L, w, -16, tip=.62))
    P.append(emblem.taper([(.06, .10), (.17, .38), (.30, .64), (.40, .88)], [.10, .105, .085, .035]))
    B = [emblem.taper([(0, .50), (0, .24), (0, -.10), (0, -.36)], [.090, .150, .140, .070])]
    T = [emblem.feather(x * .5, -.33, a, L, .066, 0) for x, a, L in ((-.15, -122, .42), (-.07, -106, .56), (0, -90, .64), (.07, -74, .56), (.15, -58, .42))]
    leg = []
    for s in (1, -1):
        leg.append(emblem.taper([(.07 * s, -.20), (.18 * s, -.30), (.27 * s, -.42)], [.062, .052, .032]))
        for a in (-155, -115, -70, -25): r = np.radians(a); leg.append(emblem.taper([(.27 * s, -.42), (.27 * s + .07 * np.cos(r), -.42 + .07 * np.sin(r)), (.27 * s + .12 * np.cos(r - .3), -.42 + .12 * np.sin(r - .3))], [.034, .028, .006]))
    head = [emblem.taper([(0, .44), (-.012, .58), (-.03, .68)], [.10, .088, .085]), [(-.085, .75), (-.02, .77), (.035, .72), (.04, .65), (-.03, .61), (-.10, .63), (-.125, .655), (-.17, .61), (-.18, .56), (-.215, .62), (-.205, .69), (-.15, .74)]]
    H = [[(-.075, .69), (-.055, .707), (-.035, .693), (-.055, .68)]]
    for r, y in enumerate((.28, .15, .02)):
        for i in range(-1, 2): x = (i + .5 * (r % 2)) * .10; H.append([(x - .042, y + .035), (x, y - .005), (x + .042, y + .035), (x, y - .032)])
    return emblem.Emblem(P + [emblem.mir(p) for p in P] + B + T + leg + head, H)
def spiral(c, r, a0, turns, w, n=26):
    "tapering scroll that rolls in toward c (degrees, + = counter clockwise)"
    t = np.linspace(0, 1, 9); a = np.radians(a0 + 360 * turns * t); q = r * (1 - .80 * t); return emblem.taper([(c[0] + x * np.cos(k), c[1] + x * np.sin(k)) for x, k in zip(q, a)], [w, w * 1.05, w * .9, w * .75, w * 1.5], n)
def filigree():
    "corner ornament: right angle at (-1,-1), scrolls climbing both sides"
    P = [emblem.taper([(-.92, -.92), (-.55, -.60), (-.38, -.22), (-.58, .02)], [.09, .11, .10, .09]), spiral((-.62, -.20), .22, 60, .8, .085),
         emblem.taper([(-.92, -.92), (-.40, -.84), (.02, -.58), (.22, -.70)], [.09, .10, .10, .08]), spiral((.06, -.74), .17, 20, -.8, .08),
         emblem.taper([(-.92, -.70), (-.94, -.10), (-.86, .28), (-.70, .52), (-.80, .70)], [.06, .085, .085, .08, .06]), emblem.taper([(.10, -.94), (.42, -.92), (.62, -.78), (.80, -.86)], [.06, .085, .08, .05]),
         emblem.feather(-.40, -.44, 46, .50, .115, 0), emblem.feather(-.84, .62, 78, .38, .08, -12), emblem.feather(-.42, -.02, 80, .30, .075, -30), emblem.feather(.20, -.52, 32, .32, .075, 20)]
    return emblem.Emblem(P)
def knot():
    "one tile of an interlaced band, x -1..1 repeats, y -1..1"
    P = []; H = []; x = np.linspace(-1.12, 1.12, 90); y = .52 * np.sin(x * np.pi); w = .15
    def rib(s, x0, x1, g):
        k = (x >= x0) & (x <= x1); q = np.c_[x[k], s * y[k]]; d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; return [tuple(p) for p in np.r_[q + n * (w + g), (q - n * (w + g))[::-1]]]
    E = emblem.Emblem([rib(1, -1.2, 1.2, 0)]); e = emblem.Emblem([rib(-1, -1.2, 1.2, 0)]); yy, xx = np.mgrid[0:E.n, 0:E.n]; X_ = (xx + .5) / E.n * 2 * E.box - E.box; over = np.cos(X_ * np.pi) > 0          # alternate over / under at the crossings
    a, b_ = E.sd, e.sd; gap = .07; E.sd = np.where(over, np.maximum(a, np.minimum(b_, -(a + gap))), np.maximum(b_, np.minimum(a, -(b_ + gap)))); Y_ = E.box - (yy + .5) / E.n * 2 * E.box; E.sd = np.maximum(E.sd, .13 - np.hypot(np.abs(X_) - .5, Y_)); return E
class Lay:
    "flat coordinates on a cloth or plate surface S(u,v): x = metres along the hem from u=0, y = metres above the hem (v=1), d = metres below the outer face"
    def __init__(s, S, n=(150, 110), square=False):
        u, v = np.meshgrid(np.linspace(0, 1, n[0]), np.linspace(0, 1, n[1]), indexing='ij'); s.P = np.asarray(S(u, v), float); du, dv = np.gradient(s.P, axis=0), np.gradient(s.P, axis=1); lu = np.linalg.norm(du, axis=-1); lv = np.linalg.norm(dv, axis=-1); s.x = np.cumsum(lu, 0) - lu[:1]; s.y = lv.sum(1, keepdims=True) - np.cumsum(lv, 1); s.x = s.x[:, -1:] * np.ones((1, n[1])) if square else s.x; s.w = s.x[-1]; s.wd = np.broadcast_to(s.w, s.x.shape)
        s.tu, s.tv = unit(du), unit(dv); n_ = unit(np.cross(du, dv)); s.n = n_; s.sg = 1; s.t = cKDTree(s.P.reshape(-1, 3)); s._c = None
    def flip(s, out): s.sg = np.sign((s.n * out).sum()) or 1; return s
    def __call__(s, P):
        if s._c is not None and s._c[0] is P: return s._c[1]
        _, i = s.t.query(P); f = lambda a: a.reshape(-1, *a.shape[2:])[i]; d = P - f(s.P); r = f(s.x) + (d * f(s.tu)).sum(1), f(s.y) - (d * f(s.tv)).sum(1), -(d * f(s.n)).sum(1) * s.sg, f(s.wd); s._c = (P, r); return r
def lay_on(p, L, E, xy, mat, h=.0014, inner=.0025):
    "stamps emblem E on part p.  xy(x, y, w) -> emblem coordinates; also draws the dark sewn outline"
    def sd(P): x, y, d, w = L(P); a, b = xy(x, y, w); return np.where(d < inner, E(a, b), -1.)
    p.region(lambda P: sstep(-.075, -.03, sd(P)) * (1 - sstep(-.03, .0, sd(P))), None, 0, (.62, .62, .64)); p.region(lambda P: sstep(-.02, .035, sd(P)), mat, h); return p
# ---------------------------------------------------------------- materials
def dyed(c, deep=.80, team=.95, weave=0., **k):
    "heavy wool in the team colour: a little grey left in it, darker folds, sun-bleached ridges, coarse weave"
    r = mats.cloth(c, team=1, weave=weave, wear=.8, dirt=.8, **k); P = c.P; b = fbm(P, .22, 3, off=12); r['col'] = mats.val(r['col'], deep * (1 + .07 * b + .30 * np.clip(c.big, -1, 1) + .12 * np.clip(c.curv, -1, 1))); r['team'] = r['team'] * team; return r
def painted(c, deep=.50, team=.96):
    "old paint on a shield: brush marks, scratches down to the wood, chips along the edge"
    P = c.P; n = len(P); b = fbm(P, .13, 3, off=2); m = fbm(P, .03, 3, off=5); f = noise(P * [1, 1, .25], .012, 9); s = np.maximum(mats.scratches(P, 3, .55, .16, .0014), mats.scratches(P, 8, .35, .08)); chip = sstep(1.75, 2.0, fbm(P, .022, 3, off=17) + .5 * b + .9 * sstep(.05, .028, c.edge))
    o = np.repeat((deep * (1 + .13 * b + .06 * m + .05 * f))[:, None], 3, 1) * (.55 + .45 * c.ao)[:, None]; w = np.clip(np.maximum(s * .75, chip), 0, 1); o = mats.mix(o, mats.val(np.broadcast_to(mats.C('#8D7B62'), P.shape), 1 + .2 * m), w)
    return dict(col=o, rough=np.clip(.52 + .10 * m + .2 * w, 0, 1), metal=np.zeros(n), h=-.0010 * chip - .0006 * s + .00025 * f, team=team * (1 - w))
# ---------------------------------------------------------------- pieces
def gorget(b, field, mat, off=.034, r=(.068, .098), z=(.868, .822), dip=.044, back=.012, name='gorget', nu=16, nv=3, **kw):
    "standing collar plate that ends in a point on the breast.  r, z, dip in units of H.  Returns part and surface"
    H = b.H; O = b.T(0, .004, .775); w = lambda t: np.exp(-(t / .62) ** 2)
    def base(u, v):
        t = (u - .5) * 2 * np.pi; tr = np.arctan2(np.sin(t), np.cos(t)); R = (r[0] + (r[1] - r[0]) * v ** 1.15) * H; zz = z[0] + (z[1] - z[0]) * v + back * (1 - np.cos(t)) * .5 * (1 - v) - dip * w(tr) * v ** 1.3; q = b.T(0, .004, .84); q = np.stack([np.sin(t) * R * (1 + .16 * v), q[1] - np.cos(t) * R * .98, zz * H], -1); return q
    U, V = np.meshgrid(np.linspace(0, 1, 73), np.linspace(0, 1, 17), indexing='ij'); p = base(U, V) - O; r0 = np.linalg.norm(p, axis=-1); need = np.maximum(field.rays(np.broadcast_to(O, (p.size // 3, 3)), (p / r0[..., None]).reshape(-1, 3), 0, .40, 160, first=True).reshape(r0.shape) + off, r0); ex = np.clip(need - r0, 0, .05 * H)
    for _ in range(4): ex = np.maximum(ndimage.gaussian_filter(ex, (2, 1.2), mode=('wrap', 'nearest')), ex * .98)
    ex = ndimage.gaussian_filter(ex, (1.5, 1), mode=('wrap', 'nearest')); ex[-1] = ex[0]
    def S(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); q = base(u, v); d = unit(q - O); t = (u - .5) * 2 * np.pi; k = ndimage.map_coordinates(ex, [np.ravel(u) * 72, np.ravel(v) * 16], order=1, mode='nearest').reshape(np.shape(u)) + .012 * np.exp(-(t / .16) ** 2) * np.clip(v * 1.4, 0, 1); return q + d * k[..., None]
    g = hard.plate(S, {'chest': .75, 'neck': .25}, name, nu=nu, nv=nv, closed=True, thick=.007, lip=.016, mat=mat, step=.004, out=lambda G: G - O, dens=1.35, **kw); return g, S
def mantle_w(V):
    "cloth on the shoulders follows the arms a little"
    k = sstep(.10, .26, np.abs(V[:, 0])); L = V[:, 0] > 0; return {'chest': .85 * (1 - k) + .22 * k, 'neck': .15 * (1 - k), 'clav.L': .43 * k * L, 'arm.L': .35 * k * L, 'clav.R': .43 * k * ~L, 'arm.R': .35 * k * ~L}
def engrave(p, W, th, v0=.14, v1=.90, w=.0028, mat=None):
    "double etched border line along the front of a limb plate"
    for s in (-1, 1):
        for g in (0, .035): p.line([W(np.array(.5 + s * (th + g) * (1 - .25 * v)), np.array(v)) for v in np.linspace(v0, v1, 24)], w, -.0012 if g else .0012, mat if not g else None)
    return p
def leg_armour(c, b, S, steel, gold, trim=None, thigh=True):
    "greave with keel, etched borders, rivets and hinge straps; knee with fan and lames; cuisse"
    trim = trim or gold; f = 'knee.' + S; a = 'ankle.' + S; g = ar.limb_plate(b, f, a, 'shin.' + S, steel, v=(.13, .97), off=.009, ridge=.013, flare=(.012, .020), add=lambda u, v: .010 * np.sin(np.pi * np.clip(v / .62, 0, 1)) ** 1.5 * np.abs(np.sin((u - .5) * np.pi)) - .004 * np.sin(np.pi * np.clip((v - .5) / .5, 0, 1)), trim=trim, point=.026, nu=12, nv=5, name='greave.' + S, trimw=.0075); engrave(g, g.W, .13, w=.0042, mat=trim); [g.line([g.W(np.array(u), np.array(v + .05 * np.cos((u - .5) * 6.283))) for u in np.linspace(.2, .8, 30)], .005, -.0022) for v in (.80, .86)]
    g.dots([g.W(np.array(.5 + s * .24), np.array(v)) for s in (1, -1) for v in (.16, .34, .52, .70, .86)], .0052, .0035, trim); c.add(g)
    for i, (v0, v1) in enumerate(((-.04, .15),)):      # lames under the knee
        c.add(ar.limb_plate(b, f, a, 'shin.' + S, steel, v=(v0, v1), th=(-112, 112), off=.017 - .004 * i, ridge=.010, nu=8, nv=1, name=f'kneelame{i}.{S}', thick=.005, trim=trim, trimw=.004))
    k = ar.cop(b, 'knee', S, steel, trim, wing=.016, r=.0375, nu=12, point=.012); c.add(k)
    if thigh: q = ar.limb_plate(b, 'thigh.' + S, f, 'thigh.' + S, steel, v=(.34, .92), th=(-150, 150), off=.010, ridge=.005, flare=(.004, .008), nu=9, nv=3, name='cuisse.' + S, trim=trim, trimw=.006); c.add(q)
def boot_detail(p, b, S, strap, metal):
    "instep creases, sewn toe cap and a buckled strap, all as relief"
    H = b.H; an = b.J['ankle.' + S]; a = b.p['foot']; t = b.toe if S == 'R' else b.toe * A(1, 1, 1); t = unit(A(.22 * ar.side(S), -1, 0)); o = np.cross(t, Z); q = lambda P: ((P[:, 0] - an[0]) * t[0] + (P[:, 1] - an[1]) * t[1]) / (H * a)
    p.region(lambda P: sum(np.exp(-((q(P) - x - .10 * (P[:, 2] / H - .03)) / .0024) ** 2) for x in (.052, .063, .074)) * (P[:, 2] > .014 * H), None, -.0045, (.42, .40, .38)); p.region(lambda P: np.exp(-((q(P) - .088 + 6 * ((P[:, :2] - an[:2]) @ o[:2] / H) ** 2) / .0020) ** 2) * (P[:, 2] > .011 * H), None, -.003, (.45, .42, .40))
    p.region(lambda P: sstep(.0125, .0115, P[:, 2] / H), None, .0, (.35, .33, .32)); p.region(lambda P: ((np.abs(q(P) - .034 + .9 * (P[:, 2] / H - .040)) < .0085) & (P[:, 2] > .012 * H)).astype(float), strap, .0030); return p
def sallet(b, steel, trim, dark):
    "round skull with comb and riveted band, broad sight, faceted face plate with breathing slots, flared neck guard"
    h = ar.Helm(b, h=.0031); f = h.f; u = h.u
    h.ell((0, .03, .62), (.410, .480, .50), mat=1); h.mus([(0, -.44, .74), (0, -.33, .96), (0, -.04, 1.105), (0, .30, 1.02), (0, .50, .66)], [.018, .026, .030, .028, .016], k=.035, mat=1)
    h.ell((0, .12, .38), (.410, .45, .42), k=.10, mat=1); h.mus([(.37, .10, .20), (.31, .42, .09), (0, .66, .02), (-.31, .42, .09), (-.37, .10, .20)], [.030, .045, .055, .045, .030], k=.17, mat=1)
    f.op(lambda P: -((P - h.p(0, 0, .06).astype(np.float32)) @ unit(A(0, .16, 1)).astype(np.float32)), f.lo, f.lo + f.n * f.h, k=.002, mode='int', mir=False)
    h.mus([(.425, .02, .655), (.31, -.36, .665), (0, -.500, .675), (-.31, -.36, .665), (-.425, .02, .655)], [.024, .032, .036, .032, .024], k=.012, mat=2)       # brow band over the sight
    f2 = f.like(); v = ar.Helm.__new__(ar.Helm); v.b, v.u, v.f = b, u, f2; v.ell((0, .0, .40), (.460, .62, .56), mat=2)
    for s in (1, -1): v.cut((0, -.585, .40), unit(A(.66 * s, -.75, .10)), k=.012); v.cut((s * .415, 0, .4), A(s, 0, 0), k=.03)
    v.cut((0, .02, .5), Y); v.cut((0, 0, .565), Z); v.cut((0, 0, .03), unit(A(0, .30, -1)))
    v.mus([(.43, -.06, .545), (.30, -.34, .545), (0, -.590, .545), (-.30, -.34, .545), (-.43, -.06, .545)], [.020, .022, .026, .022, .020], k=.008, mat=2)
    f.merge(f2)
    for s in (1, -1): h.mus([(s * .40, .03, .60), (s * .450, .03, .60)], [.070, .062], k=.004, mat=3)
    p = h.part({0: steel, 1: steel, 2: steel, 3: trim}, tris=980, dens=1.6); c0 = h.p(0, 0, .605)
    p.region(lambda P: ((np.abs(P[:, 2] - c0[2]) < .036 * u) & (P[:, 1] < c0[1] - .05 * u)).astype(float), dark, h=-.004)
    def slots(P):
        x = np.abs(P[:, 0] - c0[0]) / u; z = (P[:, 2] - h.p(0, 0, 0)[2]) / u; k = np.zeros(len(P))
        for zc, xs in ((.42, (.085, .150, .215, .280)), (.27, (.085, .150, .215))):
            for q in xs: k = np.maximum(k, ((np.abs(x - q) < .017) & (np.abs(z - zc + .10 * q) < .052)))
        return k * (P[:, 1] < c0[1] - .1 * u)
    p.region(slots, dark, h=-.004); ring = lambda z, k: am._ring(h, z, k); p.line(ring(.80, .06), .013, .0024, steel); p.line(ring(.765, .06), .004, .0016, trim); p.dots(ring(.80, .06)[3::6], .0052, .0035, trim)
    p.dots([h.p(s * x, y, z) for s in (1, -1) for x, y, z in ((.41, -.10, .50), (.40, -.12, .16), (.33, -.29, .13))], .006, .003, trim); return p

def coat_panels(c, b, r, team, trim, fil, band, L=.245, gap=.055, open_=.36, mat_fil=None, names=('tabF', 'tabB'), skirt=None, corner=.150):
    "split skirt of the surcoat: two front panels that open like an A over the mail, one broad back panel; corner ornaments and hem band"
    H = b.H; out = []; D = lambda t, y: unit(A(np.sin(t), y * np.cos(t), 0)); N = 11
    ray = lambda t, y: b.f.rays(np.array([[0, 0, .57 * H]]), D(t, y)[None], 0, .4, first=False)[0] * D(t, y) + A(0, 0, .572 * H) + D(t, y) * .024
    for y, n, spans in ((-1, names[0], ((-1.52, -gap), (gap, 1.52))), (1, names[1], ((-1.62, 1.62),))):
        for i, (t0, t1) in enumerate(spans):
            ts = np.linspace(t0, t1, N); wide = y > 0; sx = 0 if wide else np.sign(t0 + t1); dn = [unit(D(t, y) * .27 - Z + X * sx * open_ * (1 - .75 * min(abs(t) / 1.5, 1))) for t in ts]
            inner = (lambda u: 1 - u) if sx < 0 else (lambda u: u); hem = None if wide else (lambda u, g=inner: 1.05 - .11 * g(u))
            q = cl.panel([ray(t, y) for t in ts], dn, coat(r, n, H), L=L * H, name=f'{n}{i}', nu=12 if wide else 8, nv=5, n_folds=4.2 if wide else 2.1, depth=.013, flare=.05, hem=hem, mat=team, out=[D(t, y) for t in ts], seed=3 + y + i, bulge=.014, dens=1.15)
            q.trim(.0125, .0022, trim); q.trim(.0032, .0012, trim, at=.0185, line=False); lay = Lay(q.S).flip(A(0, y, 0) if wide else A(sx * .5, y, 0)); s = corner / 2
            if wide: ca = lambda x, h_, w: (np.minimum(x, w - x) / s - 1.40, h_ / s - 1.40)
            elif sx > 0: ca = lambda x, h_, w: (x / s - 1.40, h_ / s - 1.40)
            else: ca = lambda x, h_, w: ((w - x) / s - 1.40, h_ / s - 1.40)
            lay_on(q, lay, fil, ca, mat_fil or trim); bs = .019
            def cb(x, h_, w, ca=ca): x_ = (ca(x, h_, w)[0] + 1.40) * s; k = x_ > corner * 1.16; e = (w - x if sx > 0 else x) if not wide else 1.; return ((x_ / (bs * 1.25) + 1) % 2 - 1), np.where(k & (e > .02), (h_ - .026 - bs) / bs, 9.)
            lay_on(q, lay, band, cb, mat_fil or trim); q.line(q.S(np.linspace(.03, .97, 40), np.full(40, 1 - .072 / (L * H))), .0028, .0011, trim) if wide else None; out.append(q)
    return out
def coat(r, n, H):
    "cloth over the legs: middle follows the simulated chain, the sides follow the thighs"
    def w(V):
        k = sstep(.10, .03, np.abs(V[:, 0])); a = r.chain_weights(V, n, root_len=.05); d = {q: v * k for q, v in a.items()}
        for q, v in skirt_w(r, V, H).items(): d[q] = d.get(q, 0) + v * (1 - k)
        return d
    return w
def skirt_w(r, V, H):
    "skirt weights: hips at the belt, thighs toward the hem, soft change in the middle"
    t = .92 * sstep(.560 * H, .47 * H, V[:, 2]); s = sstep(-.09, .09, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}

def make(draft=False):
    b = Body(1.80, 'human', legsp=3.2, sh=.142, arm=1.38, leg=1.38, wa=1.06, ch=1.22, hd=1.10, hand=1.25, foot=1.18, nk=1.3); c = Character('HU_Footman', b, draft=draft); r = c.rig; H = b.H; J = b.J
    # ---- materials
    steel = c.mat('steel', col='#787D84', rough=.36, wear=1.15, dent=1.2, dirt=.8, light=(.86, .88, .90)); dsteel = c.mat('steel', col='#6E737A', rough=.42, wear=1.1, dent=1.3, dirt=.9, light=(.74, .75, .77)); gold = c.mat('gold', col='#A98A55', light=(.93, .82, .60), rough=.38, dirt=.8); silver = c.mat('steel', col='#8F8670', rough=.42, metal=.80, dent=.4, light=(.88, .84, .74), dirt=.9); lsteel = c.mat('steel', col='#8B9096', rough=.42, metal=.70, wear=1.15, dent=1.2, dirt=.75, light=(.88, .89, .90)); braid = c.mat('steel', col='#A8996F', rough=.52, metal=.42, dent=0, scr=.2, light=(.93, .88, .76), dirt=.7)
    mail = c.mat('mail', col='#8B8E93', size=.0165, rust=.25); lea = c.mat('leather', col='#5A3B26'); dlea = c.mat('leather', col='#36281F'); boots = c.mat('leather', col='#4C3323', wear=1.2); sole = c.mat('leather', col='#231A14'); trouser = c.mat('cloth', col='#4B443D'); team = c.mat(dyed); tcol = c.mat(dyed, deep=.68); paint = c.mat(painted); dark = c.mat('plain', col='#0B0B0D'); wood = c.mat('wood', plank=.07); blade = c.mat('steel', col='#A2A8B0', rough=.27, dent=.2, wear=1.2)
    fal, fil, kno = falcon_up(), filigree(), knot()
    c.webp_q = dict(base=72, normal=62, orm=54)
    # ---- under layer: mail shirt and trousers
    f = b.sculpt(h=.006, head=False, hands=None, skin=1); f.displace(lambda P: .006 * sstep(.45 * H, .50 * H, P[..., 2]))
    m = f.mesh(); m.at['mat'] = np.where(m.V[:, 2] > .47 * H, mail, trouser); b.limb_uv(m); c.add(Part('body', m, 'skin', tris=1250, dens=.70, keep='cull'))
    r.chain('tabF', 'hips', [(0, -.115, .565 * H), (0, -.150, .46 * H), (0, -.165, .345 * H)], stiff=.30); r.chain('tabB', 'hips', [(0, .125, .565 * H), (0, .150, .46 * H), (0, .165, .345 * H)], stiff=.30)
    # ---- mail skirt with leather hem, surcoat on the chest
    sk = c.add(cl.ring_skirt(b, lambda V: skirt_w(r, V, H), .56, .392, off=(.010, .036), n_folds=9, depth=.007, mat=mail, nu=20, nv=4, name='mailskirt', dens=1.0)); sk.trim(.010, .002, dlea)
    top = c.add(ar.breastplate(b, team, z=(.822, .565), off=.013, keel=.004, waist=.004, thick=.005, nu=20, nv=8, name='surcoat', add=lambda u, v: cl.folds(u, v, 8, .0165 * (.25 + .75 * sstep(.45, .9, v)), 6, .1) * (1 - .55 * np.exp(-((u - .5) / .09) ** 2)) + .010 * np.sin(np.pi * np.clip((v - .55) / .45, 0, 1)) + .003 * np.sin(u * 23 + v * 7)))
    top.trim(.010, .0022, braid); top.emblem(fal, b.T(0, -.10, .668), X, Z, .122, h=.0028, mat=silver, n=FRONT, wear=.25); top.emblem(fal, b.T(0, .10, .668), -X, Z, .125, h=.0028, mat=silver, n=Y, wear=.25)
    c.add(coat_panels(c, b, r, team, braid, fil, kno))
    # ---- belts, pouches, hanging strap
    c.add(ar.belt(b, lea, z=.580, w=.052, off=.026, buckle_mat=gold, bw=1.12, studs=gold)); b2 = ar.belt(b, lea, z=.553, w=.030, off=.036, tilt=-.036, name='belt2', thick=.008); c.add(b2)
    c.add(am.pouch(b, lea, at=(-.098, -.020, .505), out=A(-1, -.42, 0), size=(.085, .125, .055), trim=gold)); c.add(am.pouch(b, dlea, at=(.070, .080, .520), out=A(.45, 1, 0), size=(.10, .085, .050), trim=gold, name='pouch2'))
    # ---- mantle and gorget
    co = c.add(cl.cowl(b, mantle_w, mat=team, r=(.060, .130), z=(.872, .770), nu=24, nv=8, depth=.024, rolls=3, dens=1.15, off=.022, field=f)); co.trim(.011, .0020, braid)
    g, Sg = gorget(b, f, tcol); c.add(g); g.trim(.011, .0032, gold); lg = Lay(Sg, square=True).flip(A(0, 0, 1)); g.line([Sg(np.array(.5), np.array(v)) for v in np.linspace(0, 1, 20)], .013, .0032, gold)
    lay_on(g, lg, kno, lambda x, y, w: (((x / .030 + 1) % 2 - 1), np.where(np.abs(x - w / 2) > .014, (y - .5 * .10 - .002) / .024, 9.)), silver, h=.002)
    # ---- arms: mail sleeve, riveted shoulder lames, padded leather, vambrace with raised guard
    for S in 'LR':
        ps = ar.pauldron(b, S, steel, size=1.10, lames=3, trim=gold, flare=.010, collar=.010, hang=.70, lame_mat=dsteel, nu=12, nv=4); c.add(ps)
        for q in ps[1:]: q.studs(at=.013, pitch=.030, r=.0046, h=.003, mat=gold)
        c.add(cl.wraps(b, 'shoulder.' + S, 'elbow.' + S, 'arm.' + S, turns=3, name='pad.' + S, mat=dlea, off=.012, amp=.007, v0=.70, v1=.97, nu=10, seed=2))
        c.add(ar.cop(b, 'elbow', S, steel, gold, wing=.012, r=.033)); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        va = ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.20, 1.0), off=.010, ridge=.005, flare=(.006, .010), front=ou, trim=gold, nu=10, nv=4, name='vambrace.' + S); c.add(va)
        gd = ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, dlea, v=(.10, .98), th=(-78, 78), off=.021, ridge=.008, flare=(.016, .006), front=ou, trim=gold, nu=8, nv=4, point=.030, name='guard.' + S, trimw=.0085); engrave(gd, gd.W, .20, .16, .88, mat=gold); c.add(gd)
        c.add(ar.glove(b, S, dlea, plate_mat=steel, tris=350)); c.add(ar.boot(b, S, boots, sole, top=.075, tris=400, cuff=0, pointy=.45, bulk=1.04)); boot_detail(c.parts[-1], b, S, dlea, gold); leg_armour(c, b, S, lsteel, gold)
    c.add(sallet(b, steel, gold, dark))
    # ---- shield and sword
    sh = ar.shield_kite(b, 'L', paint, silver, wood, lea, fal, silver, esize=.66, h=.88, w=.54, bulge=.085, line=gold, up=unit(FRONT + Z * .22), push=.100); s0 = sh[0]; s0.stamps[0].update(w=.031, h=.0045); s0.stamps[1].update(h=.0048, wear=.45); s0.trim(.0055, .0022, gold, at=.038); c.add(sh)
    c.add(ar.sword(b, 'R', blade, gold, dlea, L=.80, w=.034))
    c.tuck('body', ['surcoat', 'mailskirt', 'greave*', 'cuisse*', 'vambrace*', 'pad*']); c.tuck('body', ['cowl', 'pauldron*'], .014, .05); c.tuck('boot*', 'greave*'); c.tuck(['mailskirt', 'body'], ['tabF*', 'tabB*']); c.tuck(['tabF*', 'tabB*', 'surcoat', 'mailskirt'], ['belt', 'belt2'], .004); c.tuck('cowl', 'gorget', .005, .04); c.tuck('surcoat', 'cowl', .014, .07); c.tuck('cowl', 'pauldron*', .006, .05); c.tuck('vambrace*', 'guard*', .004); c.tuck('greave*', 'kneelame*', .002, .02)
    return c, b
def clips(c): return moves.make(c, 'sword_shield', walk=4.0)
if __name__ == '__main__':
    kit_main(make, clips, team='#2C5FC4')
