"""HU_Knight: heavy knight with winged helmet, lance and pennon on an armoured war horse.  Own horse sculpture, shell plates cut out of the sculpted field, own clips."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.quad import Quad
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, quad, mats
from kit.hard import Wrap, plate, bar, _polysd
from kit.main import kit_main

# ====================================================================== horse
class WarHorse(Quad):
    """heavy war horse with an arched neck.  hp(x, t, f) = point on the head: t along the face from the poll (0) to the lips (.40), f = forward of the axis; all in units of W"""
    HO, HA, HB = A(0, -.585, 1.300), unit(A(0, -.56, -.83)), unit(A(0, -.83, .56))
    def __init__(s, W, rider):
        super().__init__('horse', W, rider=rider, hips=(0, .30, .84), spine=(0, .06, .84), chest=(0, -.18, .82), neck=(0, -.32, .87), neck2=(0, -.44, 1.045), head=(0, -.545, 1.235), muzzle=(0, -.81, .97),
            farm=(.105, -.38, .70), ffore=(.118, -.255, .565), fcan=(.108, -.285, .315), fhoof=(.108, -.285, .108), ftoe=(.108, -.352, 0), thigh=(.090, .30, .80), shin=(.128, .205, .59), rcan=(.108, .425, .385), rhoof=(.108, .402, .108), rtoe=(.108, .338, 0),
            tail=[(0, .505, .905), (0, .585, .83), (0, .620, .68), (0, .630, .50), (0, .625, .32)], seat=(0, -.05, .985), girth=.19, limb=.058)
    def hq(s, x, t, f): return A(x, 0, 0) + s.HO + s.HA * t + s.HB * f
    def hp(s, x, t, f): return s.P(*s.hq(x, t, f))
    def hl(s, P): "space -> head coordinates (x, t, f) in units of W"; q = (P - s.at) / s.W - s.HO; return q[..., 0], q @ s.HA, q @ s.HB
    def _horse(s, f, m, hoof, eye, mouth, tusk):
        M, Ee = s._t(f, m); C = dict(mir=False); h = s.hq
        # trunk
        M([(0, -.30, .70), (0, -.10, .695), (0, .14, .715), (0, .33, .765)], [.182, .204, .196, .165], k=.05, flat=.90, up=X, **C); M([(0, -.20, .895), (0, .0, .855), (0, .22, .872), (0, .40, .855)], [.085, .098, .116, .088], k=.09, **C)
        Ee((0, -.365, .700), (.125, .080, .125), k=.05, **C); Ee((.066, -.410, .700), (.060, .044, .082), k=.014); M([(0, -.44, .77), (0, -.435, .62)], [.010, .008], k=.02, mode='sub', **C)
        # shoulder, upper arm
        M([(.062, -.17, .935), (.128, -.29, .790), (.122, -.385, .690)], [.050, .074, .064], k=.028); M([(.130, -.20, .76), (.138, -.225, .660), (.130, -.250, .575)], [.070, .072, .050], k=.024)
        # quarters
        M([(.075, .19, .895), (.115, .33, .825), (.122, .425, .705), (.118, .395, .575)], [.085, .125, .100, .062], k=.030); M([(.095, .24, .80), (.138, .205, .660), (.130, .205, .575)], [.085, .076, .050], k=.024); M([(.122, .27, .600), (.115, .335, .49), (.108, .410, .405)], [.076, .058, .031], k=.028)
        s.legs(f, M, Ee, m, hoof)
        # neck: big arched wedge, throat, two muscle strands, crest
        M([(0, -.29, .835), (0, -.415, 1.015), (0, -.490, 1.165), (0, -.560, 1.262)], [.172, .130, .098, .066], k=.06, flat=.62, up=X, **C); M([(0, -.12, .945), (0, -.27, 1.035), (0, -.395, 1.150), (0, -.500, 1.262), (0, -.560, 1.300)], [.030, .040, .040, .036, .026], k=.05, flat=.8, up=X, **C)
        M([(.060, -.37, .76), (.066, -.44, .92), (.052, -.52, 1.10)], [.050, .036, .022], k=.022); M([(.085, -.24, .92), (.076, -.36, 1.06), (.050, -.49, 1.22)], [.045, .034, .018], k=.026)
        # head
        Ee(h(0, .045, .000), (.060, .070, .056), s.HR, k=.03, **C); M([h(0, .04, .004), h(0, .14, .006), h(0, .24, -.012), h(0, .335, -.020)], [.056, .058, .041, .038], k=.02, flat=.92, up=X, **C); M([h(0, .11, .050), h(0, .20, .030), h(0, .30, .012)], [.018, .015, .014], k=.03, **C)
        Ee(h(.034, .125, -.072), (.026, .072, .064), s.HR, k=.016); M([h(.030, .150, -.108), h(.021, .25, -.078), h(.012, .345, -.066)], [.020, .017, .015], k=.024); M([h(0, .20, -.050), h(0, .33, -.045)], [.038, .030], k=.03, **C)
        Ee(h(0, .350, -.020), (.043, .044, .046), s.HR, k=.022, **C); Ee(h(0, .384, -.026), (.031, .022, .032), s.HR, k=.016, **C); Ee(h(0, .358, -.070), (.022, .027, .016), s.HR, k=.012, **C)
        Ee(h(.031, .340, .010), (.017, .030, .019), s.HR, k=.010); Ee(h(.043, .346, .010), (.010, .017, .0085), s.HR @ rot(X, 24), k=.006, mode='sub', mat=mouth)
        M([h(.046, .160, -.018), h(.034, .255, -.030)], [.0085, .0060], k=.022, b=0); M([h(.038, .325, -.052), h(.027, .368, -.056), h(0, .394, -.052)], [.0022, .0030, .0028], k=.008, mode='sub', mat=mouth, b=0)
        M([h(.038, .088, .034), h(.052, .120, .034), h(.053, .160, .020)], [.012, .0125, .009], k=.022, b=0); f.ball(s.hp(.0490, .134, .014), .0175 * s.W, k=.0008, mat=eye); M([h(.050, .108, .010), h(.0600, .134, -.004), h(.053, .162, .008)], [.006, .0060, .005], k=.007, b=0)
        # ears, cupped to the front
        up = unit(A(.45, -.85, .1)); W = s.W; M([h(.034, .010, .010), h(.047, -.045, .034), h(.049, -.080, .052), h(.040, -.128, .070)], [.019, .0255, .021, .0025], k=.010, flat=.62, up=up); f.muscle([s.P(*(h(.041, -.012, .038) + up * .008)), s.P(*(h(.049, -.060, .056) + up * .008)), s.P(*(h(.044, -.095, .068) + up * .004))], np.array([.009, .0145, .004]) * W, flat=.7, up=up, k=.004 * W, mode='sub', mat=mouth)
    HR = np.stack([X, unit(A(0, -.56, -.83)), unit(A(0, -.83, .56))], 1)
    def legs(s, f, M, Ee, m, hoof):
        W = s.W
        def low(y, z0, r, yt):        # cannon, tendon, fetlock, pastern, hoof
            x = .108; M([(x, y, z0), (x, y - .002, .13)], [.0255 * r, .0240 * r], k=.012); M([(x, y + .029 * r, z0 + .01), (x, y + .0275 * r, .13)], [.0130 * r, .0125 * r], k=.0055); Ee((x, y + .002, .110), (.0315 * r, .0345 * r, .031), k=.012); Ee((x, y + .032 * r, .100), (.020, .018, .022), k=.014)
            M([(x, y - .004, .100), (x, yt + .030, .054)], [.0275 * r, .0315 * r], k=.010); Ee((x, y + .020, .068), (.022, .020, .026), k=.016); f.torus(s.P(x, yt + .028, .053), unit(A(0, .30, 1)), .0325 * r * W, .0065 * W, k=.006 * W, mat=m)
            c0, c1 = s.P(x, yt + .029, .050), s.P(x, yt + .004, -.004); f.cone(c0, c1, .0365 * r * W, .0530 * r * W, k=.0015 * W, mat=hoof); M([(x + .020, yt + .062, .040), (x + .026, yt + .058, .006)], [.017, .021], k=.008, mat=hoof)
        M([(.120, -.262, .575), (.116, -.270, .46), (.108, -.285, .340)], [.072, .058, .0375], k=.02); M([(.122, -.300, .54), (.112, -.312, .42), (.108, -.306, .345)], [.026, .021, .012], k=.012); Ee((.108, -.290, .316), (.0390, .0395, .046), k=.012); Ee((.108, -.246, .328), (.015, .013, .020), k=.010); low(-.290, .29, 1.10, -.352)
        Ee((.108, .420, .388), (.0360, .0420, .052), k=.012); M([(.110, .385, .54), (.108, .440, .465), (.108, .4655, .420)], [.022, .0165, .0175], k=.010); M([(.108, .462, .420), (.108, .444, .345)], [.0165, .0125], k=.010); low(.418, .355, 1.13, .338)

def solid(f, s):
    "true distances everywhere, without the stairs of the distance transform"
    g = f.solid(); g.D = ndimage.gaussian_filter(g.D, s); return g
def shell(f, mask, off, thick, name, bind, mat, tris, box, dens=1., it=3, h=.0042, **kw):
    """forged plate of any outline, cut out of the space around a sculpted field: off = distance (number or fn(P)), mask(P) = metres inside the outline (+).  Holes are real.  Knows its edge distance (trim, studs)"""
    lo, hi = np.asarray(box[0], float), np.asarray(box[1], float); g = Field(lo, hi, h); ax = [np.arange(g.n[k]) * g.h + g.lo[k] for k in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); D = f.at(P); o = off(P) if callable(off) else off; e = np.asarray(mask(P), float); d = np.abs(D - o - thick / 2) - thick / 2; r = thick * .35
    a, b = d + r, -e + r; g.D = (np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - r).astype(np.float32); m = g.mesh(it=it, mats=False); D = f.at(m.V); o = off(m.V) if callable(off) else off; ed = np.maximum(mask(m.V), 0.); un = (D < o + thick * .30).astype(float); m.set(edge=ed, under=un, mat=mat); m.at['edge'] = np.where(un > .5, 0., m.at['edge'])
    p = Part(name, m, bind, tris=tris, dens=dens, group=1, keep='cull', **kw); q = m.copy(); q.F = q.F[un[q.F].min(1) < .5]; p.src = q; return p
def face_cloth(c, inner, outer, mat, d=.075):
    "cloth pressed under a plate is so thin that the bake may see its lining: there the lining takes the colour of the face"
    T = cKDTree(np.concatenate([p.hi.V for p in c.pick(outer)]))
    for p in c.pick(inner): p.hi.at['mat'] = np.where(T.query(p.hi.V, distance_upper_bound=d)[0] < d, mat, p.hi.at['mat'])
def edge_dots(p, at, pitch, r, h, mat, ok=None):
    "rivets along the outline of a shell"
    m = p.hi; k = np.flatnonzero((np.abs(m.at['edge'] - at) < .0022) & (m.at['under'] < .5)); V = m.V[k]; V = V[ok(V)] if ok is not None else V; out = []
    while len(V): out.append(V[0]); V = V[np.linalg.norm(V - V[0], axis=1) > pitch * .93] if False else V[np.linalg.norm(V[:, None] - np.array(out[-1:])[None], axis=-1).min(1) > pitch]
    if out: p.dots(np.array(out), r, h, mat)
    return p

def hem2(n=2, slit=.24, curve=.060, w=.048):
    "scalloped hem: n round lobes, pointed slits between them, corners hang down.  -> (fn, us for the low poly)"
    j = np.arange(1, n) / n
    def f(u): u = np.asarray(u, float); x = (u * n) % 1.; r = 1 - curve * np.abs(2 * x - 1) ** 2.2; r = r + .055 * np.exp(-np.minimum(u, 1 - u) / .03); return r - (slit * np.exp(-np.abs(u[..., None] - j) / w)).sum(-1)
    us = np.unique(np.round(np.r_[[(i + q) / n for i in range(n) for q in (0, .10, .36, .64, .90)], 1.], 4)); return f, us
def true_edge(p, S, n=500):
    "exact distance to the (curved) border of a plate, for trims along scallops"
    t = np.linspace(0, 1, n); B = np.r_[S(t, 0 * t), S(t, 0 * t + 1), S(0 * t, t), S(0 * t + 1, t)]; k = p.hi.at['edge'] > 0; d = cKDTree(B).query(p.hi.V)[0]; e = p.hi.at['edge'].astype(float); e = np.where(k & (p.hi.at['under'] < .5), d, e); p.hi.at['edge'] = np.where(p.hi.at['under'] > .5, 1., e); return p
class Drape:
    """cloth hung over an animal: S(u, v), u = azimuth th0..th1 around a vertical axis (0 = front), v from the height ztop(u) down to zbot(u).  Lies on the body above the widest point and falls straight below it"""
    def __init__(s, f, c, th, ztop, zbot, off, flare=.06, zmin=.0, fold=(5, .012, 1), rmax=1.05):
        s.th = np.radians(th); s.c = c; s.zt, s.zb = ztop, zbot; n, k = 60, 70; U = np.linspace(0, 1, n); V = np.linspace(0, 1, k); s.R = np.zeros((n, k)); a = s.th[0] + (s.th[1] - s.th[0]) * U
        for i in range(n):
            z = ztop(U[i]) + (zbot(U[i]) - ztop(U[i])) * V; d = A(np.sin(a[i]), -np.cos(a[i]), 0); r = f.rays(np.c_[np.full(k, c[0]), np.full(k, c[1]), z], np.tile(d, (k, 1)), 0, rmax, n=150, first=False); r[z < zmin] = 0; s.R[i] = np.maximum.accumulate(r)
        s.R = ndimage.gaussian_filter(s.R, (3, 2), mode='nearest'); s.off, s.fl, s.fo = off, flare, fold
    def __call__(s, u, v, extra=0.):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = s.th[0] + (s.th[1] - s.th[0]) * u; r = ndimage.map_coordinates(s.R, [np.clip(u, 0, 1).ravel() * 59, np.clip(v, 0, 1).ravel() * 69], order=1, mode='nearest').reshape(u.shape) + s.off + s.fl * v ** 1.3 + cl.folds(u, v, *s.fo, .12) + extra; z = s.zt(u) + (s.zb(u) - s.zt(u)) * v
        return np.stack([s.c[0] + np.sin(a) * r, s.c[1] - np.cos(a) * r, z], -1)
def scroll():
    "embroidered corner ornament: two spirals and leaves"
    def sp(x, y, r, a0, tr, d): t = np.linspace(0, 1, 26); a = np.radians(a0) + d * t * tr * 2 * np.pi; q = r * (1 - .82 * t); return [(x + np.cos(b) * k, y + np.sin(b) * k) for b, k in zip(a, q)]
    T = emblem.taper; P = [T(sp(-.42, -.28, .36, -90, 1.25, 1), [.075, .055, .03], 60), T(sp(.40, -.34, .27, -90, 1.2, -1), [.065, .05, .028], 60), T([(-.95, -.66), (-.42, -.64), (.05, -.60), (.42, -.61), (.90, -.70)], [.02, .06, .075, .06, .02]), T([(-.05, -.50), (-.02, -.05), (.16, .30), (.05, .72)], [.05, .06, .05, .006])]
    P += [emblem.feather(-.02, .02, a, .40, .075, 10) for a in (150, 40)] + [emblem.feather(.12, .30, a, .32, .06, -8) for a in (140, 25)]; return emblem.Emblem(P)
def sunstar(): 
    P = [[(r * np.sin(i * np.pi / 8), r * np.cos(i * np.pi / 8)) for i in range(16) for r in [(1. if i % 4 == 0 else .62 if i % 2 == 0 else .24)]]]; return emblem.Emblem(P)
def lining(c): r = mats.cloth(c, team=1, wear=.2); r['col'] = r['col'] * .34; return r
def thread(c, col='#A8A9A6'):
    "metal thread embroidery: satin stitches, dull sheen"
    P = c.P; st = np.sin((P[:, 2] + .35 * P[:, 0] + .35 * P[:, 1]) * 2 * np.pi / .0052); m = fbm(P, .03, 3, off=9); o = np.tile(mats.C(col), (len(P), 1)) * (1 + .13 * st + .12 * m + .05 * fbm(P, .12, 2))[:, None]; o = mats.mix(o, mats.C(col) * .38, np.clip(.8 * np.clip(-c.curv, 0, 1) + .55 * (1 - c.ao) + .30 * sstep(.5, 1.7, m), 0, .8)); return dict(col=o, rough=.50 + .08 * m, metal=np.full(len(P), .55), h=.0007 * st)
def horse_coat(c):
    "short dark coat: hair that follows the body, veins, dry light on the muscles, dust on the legs, bare dark muzzle"
    r = mats.hide(c, col='#40352E', light='#84705F', dark='#120E0C', points='#1D1714', leg=.50, rough=.60); P = c.P; o = r['col']; a, v = c.uv[:, 0], c.uv[:, 1]; wv = noise(P, .06, 5) * .5; h1 = noise(np.c_[a / .0042 + wv * 2, v / .034, 0 * a], 1.); h2 = noise(np.c_[a / .010 + wv, v / .075, 0 * a + 4], 1.); g = .6 * h1 + .6 * h2; o = o * (1 + .10 * g)[:, None]
    q = P + .012 * np.stack([noise(P, .06, 41), noise(P, .06, 47), noise(P, .06, 53)], 1); ve = np.exp(-(noise(q * [1, 1, .45], .055, 15) / .06) ** 2) * sstep(.2, 1., noise(P, .17, 17)); o = o * (1 + .10 * ve)[:, None]; sh = np.clip(c.big * 1.2 + .25 * c.N[:, 2], 0, 1) * (.7 + .3 * h2); o = mats.mix(o, mats.C('#927C69'), sh * .28); cr = np.clip(-c.big * 1.1 - .5 * c.curv, 0, 1); o = mats.mix(o, mats.C('#0E0A08'), cr * .50)
    d = sstep(.52, .10, c.z + .05 * h2) * (.35 + .25 * fbm(P, .05, 3, off=3)); o = mats.mix(o, mats.C('#6A5A4B'), np.clip(d, 0, .6) * .55); return dict(col=np.clip(o, 0, 1), rough=np.clip(r['rough'] + .10 * g - .10 * sh, .35, 1), metal=r['metal'], h=r['h'] + .0003 * h1 + .0005 * h2 + .0014 * ve)
def horse_eye(c):
    d = c.N; g = sstep(.93, .97, d @ unit(A(-.35, -.75, .55))) + sstep(.93, .97, d @ unit(A(.35, -.75, .55))); o = np.tile(A(.055, .032, .020), (len(d), 1)) + .05 * sstep(-.2, .8, d[:, 2])[:, None] * A(1, .6, .35) + np.clip(g, 0, 1)[:, None] * .75; return dict(col=o, rough=np.full(len(d), .10), metal=np.zeros(len(d)), h=np.zeros(len(d)))

# ====================================================================== figure
def make(draft=False):
    b = Body(1.80, 'human', legsp=5.2, sh=.144, arm=1.40, leg=1.38, wa=1.10, ch=1.24, hd=1.14, hand=1.30, foot=1.18, nk=1.3); c = Character('HU_Knight', b, draft=draft, tex=2048, gradient=(.88, 1.08)); c.webp_q = dict(base=50, normal=26, orm=18); H = b.H; r = c.rig; J = b.J
    # ---- materials
    steel = c.mat('steel', col='#878E99', dirt=.8, scr=.6); fine = c.mat('steel', col='#A9B0BA', rough=.28, dent=.4); hsteel = c.mat('steel', col='#737983', rough=.38, dirt=.9, wear=1.1, scr=.6); gold = c.mat('gold', col='#B98C42', rough=.34); mail = c.mat('mail'); lea = c.mat('leather', col='#4E3526'); dlea = c.mat('leather', col='#2E231C'); red = c.mat('leather', col='#5E2A20', light='#8E5A44')
    team = c.mat('cloth', team=1, weave=.6, light=1.12); inner = c.mat(lining); dark = c.mat('plain', col='#08080A'); wood = c.mat('wood', col='#4A3626', light='#80654A'); silver = c.mat(thread, col='#A8A9A6'); brocade = c.mat(thread, col='#9C7C46')
    coat = c.mat(horse_coat); hoof = c.mat('horn', col='#3A322C', tip='#5C5046'); hair = c.mat('hair', col='#191513', light='#4C423B'); eye = c.mat(horse_eye); mouth = c.mat('skin', col='#33211E', dark='#120B0A', blush='#4A2A26')
    fal = emblem.falcon(); scr = scroll(); sun = sunstar(); hz = b.h(0, 0, -.02)[2]
    # ---- rider: mail below the plates
    f = b.sculpt(h=.007, head=False, hands=None); m = f.mesh(); m.set(mat=mail); b.limb_uv(m); c.add(Part('body', m, 'skin', tris=420, dens=.55, keep='cull'))
    # ---- horse
    q = WarHorse(1.66, b).mount(c); W = q.W; P = q.P; k = 1.5 if draft else 1
    F = q.sculpt(h=.0085 * k, skin=coat, hoof=hoof, eye=250, mouth=252); c.alias = {250: eye, 252: mouth}; src = F.mesh(); hb = (P(-.15, -.93, .895), P(.15, -.575, 1.48)); hi = F.multires([(hb[0], hb[1], .0040 * k)]); q.pattern(hi); q.pattern(src)
    p = Part('beast', hi, 'skin:m_', tris=3420, dens=.80, group=1, keep='cull'); p.src = src; hd = lambda V: q.hl(V)[1] > -.02
    p.zones = [(lambda V: (V[:, 1] < P(0, -.575, 0)[1]) & (V[:, 2] > P(0, 0, .895)[2]), 1.7)]; p.weight = lambda V: 1 + 2.6 * ((V[:, 1] < P(0, -.575, 0)[1]) & (V[:, 2] > P(0, 0, .895)[2])) + .9 * (V[:, 2] < P(0, 0, .42)[2]) - .55 * ((V[:, 2] > P(0, 0, .60)[2]) & (V[:, 1] > P(0, -.12, 0)[1])); c.add(p)
    fh = solid(F.refine(hb[0] - .06, hb[1] + A(.06, .10, .02), .0038 * k), 1.6); Fs = solid(F, 1.3); g_ = dict(group=1)
    tail(c, q, r, hair)
    # ---- secondary bones: caparison (4 corners), cape
    for n, x, y in (('capF', .215, -.33), ('capR', .235, .36)):
        for S, sx in (('L', 1), ('R', -1)): r.chain(n + S, 'm_chest' if n == 'capF' else 'm_hips', [P(sx * x, y, .74), P(sx * (x + .015), y, .57), P(sx * (x + .03), y, .40)], stiff=.50, damp=.30, gravity=1.4, collide=False)
    armour(c, q, r, F, Fs, fh, draft, locals()); rider(c, b, r, q, locals())
    return c, b

def tail(c, q, r, hair):
    "a full tail of long locks instead of one tube"
    W = q.W; T = np.array([q.P(*p) for p in q.k['tail']]); R = lambda V: r.chain_weights(V, 'mtail', .02); g = np.random.default_rng(5); out = [bar(T, np.array([.026, .044, .046, .034, .004]) * W, R, 'tail', n=6, k=6, flat=.8, up=X, mat=hair, group=1)]
    for i in range(6): a = i / 6 * 2 * np.pi; o = A(np.cos(a), np.sin(a) * .8, 0) * W; L = g.uniform(.86, 1.10); Q = T.copy(); Q[:, 2] = T[0, 2] + (T[:, 2] - T[0, 2]) * L; w = np.array([.010, .030, .042, .048, .030])[:, None]; Q = Q + o * w + g.normal(size=(5, 3)) * W * .006; out.append(bar(Q, np.array([.012, .020, .022, .016, .0015]) * W, R, f'tail{i}', n=4, k=5, flat=1.9, up=A(np.cos(a), np.sin(a), 0), mat=hair, hi_n=12, group=1, keep='all'))
    c.add(*out)

def armour(c, q, r, F, Fs, fh, draft, e):
    "everything the horse wears"
    sadl = c.mat('leather', col='#33211A', light='#7A5238')
    P, W = q.P, q.W; team, inner, gold, hsteel, fine, silver, lea, dlea, brocade, dark, red, fal, scr, sun = (e[k] for k in 'team inner gold hsteel fine silver lea dlea brocade dark red fal scr sun'.split()); tri = lambda n: n
    y_ = lambda V: (V[:, 1] - q.at[1]) / W; z_ = lambda V: (V[:, 2] - q.at[2]) / W
    # ---- chanfron: face plate with open eyes, keel, flared above the nostrils
    side = np.array([(-.012, .12), (-.012, .030), (.030, -.004), (.066, -.030), (.100, -.062), (.150, -.070), (.188, -.046), (.225, -.014), (.285, -.012), (.312, .012), (.318, .12)]); eyeh = np.array([(.098, .010), (.122, .040), (.158, .032), (.170, .004), (.138, -.022)])
    def mk(V):
        x, t, f_ = q.hl(np.asarray(V, float)); Q = np.stack([t, f_], -1).reshape(-1, 2); ok = (np.abs(Q[:, 0] - .15) < .24); e1 = np.full(len(Q), -.2); e2 = np.full(len(Q), -.2); e1[ok] = _sd(side, Q[ok]); e2[ok] = _sd(eyeh, Q[ok]); e2 = np.where(np.abs(x).ravel() > .022, e2, -.2); tip = .335 - 1.3 * np.abs(x).ravel() ** 1.5 * 3 - Q[:, 0]; return (np.minimum(np.minimum(e1, -e2), tip * 1.) * W).reshape(x.shape)
    def of(V): x, t, f_ = q.hl(np.asarray(V, float)); return .012 + .0085 * np.exp(-(x / .011) ** 2) * sstep(.33, .28, t) + .006 * sstep(.275, .325, t) + .005 * bump(t, .20, .012) * (np.abs(x) < .06)
    ch = c.add(shell(fh, mk, of, .0065, 'chanfron', 'm_head', hsteel, 560, (q.P(-.12, -.93, .92), q.P(.12, -.52, 1.42)), dens=1.75)); ch.trim(.0105, .0024, gold)
    edge_dots(ch, .027, .046, .0052, .0036, gold); drop = lambda V: (lambda x, t, f_: (np.abs(x) < .030 * np.sqrt(np.clip(np.sin(np.pi * np.clip((t - .010) / .175, 0, 1)), 0, 1)) * (1.25 - (t - .01) / .175 * .95)) & (t > .010) & (t < .185) & (f_ > .02))(*q.hl(V)).astype(float); ch.region(drop, gold, .0022); ch.emblem(sun, q.hp(0, .066, .07), X, -q.HA, .024 * W, h=.0025, mat=fine, n=q.HB, depth=.2)
    for sx in (1, -1): ch.line([q.hp(sx * x, t, f_) for x, t, f_ in ((.030, .315, .03), (.034, .24, .03), (.030, .20, .035), (.036, .185, .04))], .004, -.0014)
    # ---- bridle: cheek ring, bit, curb, throat strap
    for sx in (1, -1): c.add(am.torus(q.hp(sx * .043, .338, -.050), A(1, .25 * sx, 0), .021, .0042, 'm_head', 'bitring', mat=fine, n=7, k=3, group=1))
    c.add(strap_on(fh, [q.hp(x, t, f_) for x, t, f_ in ((.052, .290, .000), (.040, .285, -.050), (0, .275, -.095), (-.040, .285, -.050), (-.052, .290, .000))], 'm_head', dlea, .026, 'noseband', n=9))
    # ---- crinet: overlapping lames over the crest
    ax = catmull([P(0, -.562, 1.262), P(0, -.470, 1.130), P(0, -.375, 1.000), P(0, -.245, .870)], 60); N = 7; bw = lambda V: neckw(q, V)
    for i in range(N):
        u0, u1 = i / N, min((i + 1.42) / N, 1.); a, b_ = ax[int(u0 * 59)], ax[int(u1 * 59)]; up = unit(np.cross(X, b_ - a)); up = up * np.sign(up[2]); th = np.interp(i, [0, N - 1], [104, 92]); wr = Wrap(Fs, a, b_, th=(-th, th), front=up, off=.013, relax=4, rmax=.60, first=True, n=(48, 12)); wr.add = lambda u, v, i=i: .012 * (1 - v) + .010 * np.exp(-((u - .5) / .035) ** 2) + .010 * np.abs(2 * u - 1) ** 6
        S = hard.edgecurve(wr, hi=lambda u: 1 - .20 * np.abs(2 * u - 1) ** 2); q_ = c.add(plate(S, bw, f'crinet{i}', nu=8, nv=1, thick=.0055, lip=.012, mat=hsteel, dens=.95, group=1)); q_.trim(.0085, .0022, gold); q_.dots([S(np.array(u), np.array(.70)) for u in (.06, .15, .26, .38, .62, .74, .85, .94)], .0052, .0034, gold); q_.line([S(np.array(u), np.array(.42)) for u in np.linspace(.08, .92, 40)], .0045, -.0015)
    # ---- caparison: four great panels, point in the middle of the breast
    zt = lambda u: P(0, 0, 1)[2] * 0 + q.at[2] + W * (.672 + .225 * sstep(.05, .75, u)); hf, us = hem2(2); cF = P(0, -.20, 0); cR = P(0, .20, 0)
    for S, sx in (('L', 1), ('R', -1)):
        zb = lambda u: q.at[2] + W * (.700 - (.700 - .330) * hf(u)); D = Drape(Fs, cF, (sx * 18, sx * 114), zt, zb, .017, .045, q.at[2] + .52 * W, (2.4, .015, 2 + (sx > 0))); capa(c, r, q, D, 'capF' + S, us, 'm_chest', (('m_farm.' + S, .22), ('m_ffore.' + S, .30)), team, inner, brocade, silver, gold, fal, scr, sx, (.52, .50), -.33)
        zt2 = lambda u: q.at[2] + W * (.925 - .10 * sstep(.45, 1., u)); hr, us2 = hem2(2); zb2 = lambda u: q.at[2] + W * (.86 - (.86 - .385) * hr(u))
        D = Drape(Fs, cR, (sx * 72, sx * 163), zt2, zb2, .016, .050, q.at[2] + .60 * W, (2.4, .015, 5 + (sx > 0))); capa(c, r, q, D, 'capR' + S, us2, 'm_hips', (('m_thigh.' + S, .42), ('m_shin.' + S, .16)), team, inner, brocade, silver, gold, fal, scr, sx, (.42, .60), .36)
    D = Drape(Fs, cF, (-15, 15), lambda u: q.at[2] + W * (.70 + 0 * u), lambda u: q.at[2] + W * (.50 + .11 * np.abs(2 * u - 1)), .010, .010, q.at[2] + .60 * W, (1., .004, 1)); t_ = c.add(plate(D, 'm_chest', 'pendant', nu=4, nv=3, thick=.005, mat=team, double=True, out=lambda G: G - cF * [1, 1, 0] - G * [0, 0, 1], group=1)); true_edge(t_, D); t_.trim(.011, .0016, brocade)
    # ---- peytral: broad steel collar, V at the breast, bosses
    def band(V): p_ = (np.asarray(V) - q.at) / W; x, y, z = np.abs(p_[..., 0]), p_[..., 1], p_[..., 2]; k_ = sstep(-.16, -.44, y); zc = .985 - .275 * sstep(-.10, -.40, y) + .055 - .24 * x * 0; zc = np.interp(y, [-.50, -.42, -.34, -.26, -.18, -.10], [.700, .730, .775, .845, .925, 1.03]) + .56 * np.minimum(x, .055) - .045 + .01 * k_; w = np.interp(y, [-.45, -.30, -.1], [.040, .033, .026]); return np.where((y < -.04) & (z < 1.06), (w - np.abs(z - zc) * .86), -.1) * W
    pe = c.add(shell(Fs, band, lambda V: .034 + .006 * np.exp(-((np.asarray(V)[..., 0]) / .02) ** 2), .0075, 'peytral', lambda V: {'m_chest': np.ones(len(V))}, hsteel, 440, (P(-.30, -.56, .60), P(.30, -.03, 1.06)), dens=1.15)); pe.trim(.012, .0026, gold); edge_dots(pe, .045, .070, .0072, .0046, gold)
    for sx in (1, -1): kk = on_part(pe, [P(sx * .095, -.44, .715)], FRONT)[0]; pe.emblem(scr, kk, unit(A(1, -.35 * sx, .40 * sx)), Z, .038, h=.0020, mat=gold, n=unit(A(sx * .35, -1, 0)), depth=.10, wear=.2)
    pts = pe.hi.V[pe.hi.at['under'] < .5]
    pn, pe_ = pe.hi.N[pe.hi.at['under'] < .5], pe.hi.at['edge'][pe.hi.at['under'] < .5]
    for sx in (1, -1): kk = (np.abs(y_(pts) + .385) < .008) & (pts[:, 0] * sx > 0) & (pe_ > .045); d = unit(pn[kk].mean(0)); cc = pts[kk].mean(0) + d * .004; bs = c.add(am.lathe([(.064, -.012), (.064, .004), (.054, .012), (.046, .010), (.030, .022), (.001, .027)], 'm_chest', 'boss', n=9, axis=d, c=cc, mat=gold, group=1, dens=1.2)); bs.emblem(sun, cc + d * .02, unit(np.cross(Z, d)), Z, .044, h=.004, n=d, depth=.1, mat=fine)
    # ---- crupper: steel lames over the croup, gold rims
    for i in range(4):
        y0 = .180 + .072 * i; a, b_ = P(0, y0, .74), P(0, y0 + .118, .735); th = (76, 80, 82, 72)[i]; fe = 6; hu = np.linspace(0, 1, 11); wr = Wrap(Fs, a, b_, th=(-th, th), front=Z, off=.026 + .002 * i, relax=4, rmax=.6, first=True, n=(60, 12)); wr.add = lambda u, v, i=i: .013 * v * 0 + .012 * (1 - v) * -1 + .012 + .009 * np.exp(-((u - .5) / .03) ** 2)
        S = hard.edgecurve(wr, hi=lambda u: 1 - .16 * np.abs(np.sin(u * 9 * np.pi)) ** 2 * 0 - .10 * np.abs(2 * u - 1) ** 2); q_ = c.add(plate(S, lambda V: {'m_hips': np.ones(len(V))}, f'crup{i}', nu=10, nv=1, thick=.0055, lip=.012, mat=hsteel, dens=.90, group=1)); q_.trim(.010, .0024, gold); q_.dots([S(np.array(u), np.array(.62)) for u in np.linspace(.05, .95, 12)], .0055, .0036, gold)
        if i in (1, 2): cc = S(np.array(.5), np.array(.52)); q_.emblem(sun if i == 1 else scr, cc + Z * .004, X, Y, (.042, .040)[i - 1], h=.0024, mat=gold, n=Z, depth=.08, wear=.2); [q_.emblem(scr, S(np.array(.5 + sg * .24), np.array(.52)), unit(A(1, 0, -.75 * sg)), Y, .040, h=.0020, mat=gold, n=unit(A(sg * .75, 0, 1)), depth=.08, wear=.2) for sg in (1, -1)]
    # ---- saddle cloth, saddle with high pommel and cantle, girth
    pb = np.array([(-.165, 1.2), (-.165, .74), (-.120, .665), (.180, .665), (.215, .74), (.215, 1.2)])
    mb = lambda V: (lambda p_: np.where(p_[..., 2] > .6, _sd(pb, p_[..., 1:].reshape(-1, 2)).reshape(p_.shape[:-1]), -.1) * W)((np.asarray(V) - q.at) / W); bl = c.add(shell(Fs, mb, .006, .0075, 'blanket', lambda V: {'m_spine': np.ones(len(V))}, team, 200, (P(-.30, -.20, .60), P(.30, .25, 1.04)), dens=.8)); bl.trim(.016, .0016, brocade)
    ps = np.array([(-.115, 1.2), (-.105, .90), (-.085, .77), (-.040, .70), (.030, .70), (.065, .77), (.110, .90), (.150, 1.2)]); ms = lambda V: (lambda p_: np.where(p_[..., 2] > .55, _sd(ps, p_[..., 1:].reshape(-1, 2)).reshape(p_.shape[:-1]), -.1) * W)((np.asarray(V) - q.at) / W); sa = c.add(shell(Fs, ms, lambda V: .016 + .020 * sstep(.86, .95, (np.asarray(V)[..., 2] - q.at[2]) / W), .010, 'saddle', lambda V: {'m_spine': np.ones(len(V))}, sadl, 200, (P(-.30, -.16, .66), P(.30, .20, 1.08)), dens=.7)); sa.trim(.004, -.0014, None, at=.012, line=False)
    for nm, y, zz, hgt, wd, ln in (('pommel', -.128, .965, .115, .105, -.25), ('cantle', .132, .945, .118, .145, .25)):
        S = lambda u, v: (lambda a: np.stack([np.sin(a) * wd * W * (1 - .10 * v), (y + ln * hgt * v * 1. + (.055 if nm == 'cantle' else -.02) * -(1 - np.cos(a))) * W, q.at[2] + W * (zz - (1 - np.cos(a)) * .125 + hgt * v * (.55 + .45 * np.cos(a)))], -1))((np.asarray(u) - .5) * np.radians(200)); q_ = c.add(plate(S, 'm_spine', nm, nu=7, nv=1, thick=.016, bevel=.005, mat=sadl, double=True, dens=.8, out=lambda G: 0 * G + (Y if nm == 'cantle' else -Y), group=1, keep='all')); q_.trim(.015, .003, gold); q_.studs(at=.030, pitch=.034, r=.005, h=.003, mat=gold); q_.emblem(sun, S(np.array(.5), np.array(.55)), X, Z, .042, h=.003, mat=gold, n=Y if nm == 'cantle' else -Y, depth=.1)
    c.add(strap_on(F, [P(x, -.075, z) for x, z in ((.172, .73), (.150, .58), (0, .475), (-.150, .58), (-.172, .73))], 'm_spine', dlea, .060, 'girth', n=8, off=.006))
    # ---- reins: bit to pommel, stretched between head and saddle
    for sx in (1, -1):
        Q = catmull([q.hp(sx * .046, .345, -.055), P(sx * .135, -.62, .985), P(sx * .150, -.42, 1.005), P(sx * .085, -.17, 1.045), P(sx * .02, -.13, 1.075)], 24); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; L /= L[-1]; T = cKDTree(Q)
        def rw(V, T=T, L=L): x = L[T.query(V)[1]]; n_ = {'m_head': np.interp(x, [0, .12, .45], [1, .85, 0]), 'm_neck2': np.interp(x, [.05, .40, .62], [0, .75, 0]), 'm_neck': np.interp(x, [.35, .62, .85], [0, .7, 0]), 'm_chest': np.interp(x, [.6, .85, 1], [0, 1, 1])}; return n_
        c.add(bar(Q, [.016], rw, 'rein', n=4, k=10, flat=.28, up=A(1, 0, 0), mat=dlea, hi_n=12, group=1, keep='all'))
    c.tuck('beast', ['blanket', 'crinet*', 'peytral'], .004, .035); c.tuck('capF*', 'peytral', .006, .05); c.tuck('capR*', 'crup*', .006, .05); c.tuck('beast', ['capF*', 'capR*', 'pendant'], .017, .05); face_cloth(c, 'capF*', 'peytral', team); face_cloth(c, 'capR*', 'crup*', team); c.tuck('blanket', 'saddle', .004)

def _sd(P, Q):
    "signed distance (+ inside), in blocks"
    return np.concatenate([_polysd(P, Q[i:i + 200000]) for i in range(0, len(Q), 200000)]) if len(Q) else np.zeros(0)
def neckw(q, V):
    "crinet lames follow the neck bones"
    a = q.J['neck'], q.J['neck2'], q.J['head']; y = V[:, 1]; k = np.interp(y, [a[2][1], (a[1][1] + a[2][1]) / 2, (a[0][1] + a[1][1]) / 2, a[0][1] + .10 * q.W, a[0][1] + .20 * q.W], [3., 2.2, 1.35, .35, 0.]); ns = ('m_chest', 'm_neck', 'm_neck2', 'm_head'); return {n: np.clip(1 - np.abs(k - i), 0, 1) for i, n in enumerate(ns)}
def strap_on(f, pts, bind, mat, w, name, n=8, off=.005): return hard.strap(pts, bind, field=f, w=w, thick=.006, off=off, name=name, mat=mat, n=n, group=1, keep='all')
def capa(c, r, q, D, nm, us, root, legs, team, inner, brocade, silver, gold, fal, scr, sx, ec, y):
    "one panel of the caparison with embroidery; upper part sits on the body, the hem follows leg and wind"
    def bw(V):
        z = (V[:, 2] - q.at[2]) / q.W; t = sstep(.74, .46, z); w = {n: k * t for n, k in legs}; ch = r.chain_weights(V, nm, .10); s = 1 - sum(k for _, k in legs) * t
        for n, v in ch.items(): w[n] = w.get(n, 0) + v * s
        return w
    p = c.add(plate(D, bw, nm, nu=len(us) - 1, nv=4, vs=[0, .30, .60, .85, 1], us=us, thick=.006, bevel=.0025, lip=.006, mat=team, double=True, dens=1.12, out=lambda G: (G - D.c) * [1, 1, 0], group=1, keep='all')); p.hi.at['mat'] = np.where(p.hi.at['under'] > .5, inner, team); true_edge(p, D); p.trim(.021, .0026, brocade); p.trim(.0030, .0016, silver, at=.029, line=False)
    e = 1e-3; at = lambda u, v: D(np.array(u), np.array(v)); C = at(ec[0], ec[1]); n = unit(np.cross(at(ec[0] + .05, ec[1]) - at(ec[0] - .05, ec[1]), at(ec[0], ec[1] - .05) - at(ec[0], ec[1] + .05))); n = n * np.sign(n @ (C - D.c)) ; xr = unit(np.cross(Z, n)); yr = np.cross(n, xr); p.emblem(fal, C, xr, yr, .160, h=.0030, mat=silver, n=n, depth=.22, wear=.45)
    t = np.linspace(.04, .96, 26); 
    for u, k in ((.14, 1), (.86, -1)): C2 = at(u, .835); a = at(u + .03, .855) - at(u - .03, .855); n2 = unit(np.cross(a, -Z)); n2 = n2 * np.sign(n2 @ (C2 - D.c)); xr2 = unit(np.cross(Z, n2)); p.emblem(scr, C2, xr2 * (1 if (xr2 @ a) * k > 0 else -1), np.cross(n2, xr2), .070, h=.0020, mat=brocade, n=n2, depth=.12, wear=.3)
    B = edge_ring(p, .044, .040); len(B) and p.dots(B, .0052, .0030, gold)
def edge_ring(p, at, pitch):
    m = p.hi; V = m.V[(np.abs(m.at['edge'] - at) < .003) & (m.at['under'] < .5)]; out = []
    while len(V): out.append(V[0]); V = V[np.linalg.norm(V - V[0], axis=1) > pitch]
    return np.array(out)

def helm(b, steel, gold, dark):
    "closed helmet: ridged skull, gilded brow with peak, pointed visor with slits, neck lames"
    h = ar.Helm(b, h=.0031, room=(.62, .86, .66)); f, u = h.f, h.u; h.ell((0, .03, .62), (.415, .485, .50), mat=1); h.ell((0, .09, .34), (.405, .455, .40), k=.08, mat=1); h.mus([(0, -.40, .86), (0, -.10, 1.125), (0, .28, 1.06), (0, .52, .70)], [.020, .040, .038, .018], k=.035, mat=1); h.mus([(.36, .16, .15), (.24, .48, .08), (0, .62, .04), (-.24, .48, .08), (-.36, .16, .15)], [.03, .045, .055, .045, .03], k=.14, mat=1); h.cut((0, 0, .02), unit(A(0, .10, -1)))
    f2 = f.like(); v = ar.Helm.__new__(ar.Helm); v.b, v.u, v.f = b, u, f2; v.ell((0, -.03, .38), (.435, .475, .42), mat=1); v.ell((0, -.18, .36), (.360, .380, .42), k=.10, mat=1); v.mus([(0, -.50, .60), (0, -.645, .42), (0, -.600, .18), (0, -.44, .02)], [.020, .024, .022, .015], k=.42, mat=1); v.cut((0, .0, .5), unit(A(0, 1, .10))); v.cut((0, 0, .580), unit(A(0, .20, 1))); v.cut((0, 0, .0), unit(A(0, .42, -1)))
    v.mus([(.420, -.06, .550), (.30, -.42, .565), (0, -.650, .600), (-.30, -.42, .565), (-.420, -.06, .550)], [.018, .026, .032, .026, .018], k=.012, mat=2); f.merge(f2)
    # eye slit: a real gap, slanting down to the middle; brow over it
    for sx in (1, -1): f.muscle([h.p(sx * .080, -.62, .668), h.p(sx * .20, -.53, .698), h.p(sx * .355, -.30, .730)], np.array([.044, .062, .036]) * u, flat=1., k=.004 * u, mode='sub', mat=3, mir=False)
    h.mus([(.425, -.04, .77), (.32, -.36, .835), (.13, -.53, .800), (0, -.61, .745), (-.13, -.53, .800), (-.32, -.36, .835), (-.425, -.04, .77)], [.020, .032, .040, .046, .040, .032, .020], k=.014, mat=2); h.mus([(0, -.625, .62), (0, -.555, .84), (0, -.34, 1.03), (0, -.12, 1.155)], [.034, .052, .034, .012], k=.012, mat=2)
    for sx in (1, -1): h.mus([(sx * .410, -.02, .60), (sx * .475, -.02, .60)], [.070, .055], k=.004, mat=2)
    p = h.part({1: steel, 2: gold, 3: dark}, tris=780, dens=1.75); z = lambda x, zz: (lambda o: h.p(x, 0, zz) + FRONT * f.rays(h.p(x, 0, zz)[None], FRONT[None], 0, .4)[0])(0)
    for sx in (1, -1):
        for i in range(5): x = sx * (.050 + .058 * i); p.line([z(x, .53 - .012 * i), z(x * .93, .20 + .035 * i)], .0070, -.0045, dark)
        p.line([z(sx * x, zz) for x, zz in ((.02, .115), (.13, .150), (.27, .235), (.36, .33))], .004, .0016, gold)
    R = am._ring(h, .30, .0); R = R[R[:, 1] > h.p(0, .10, 0)[1]]; p.line(R, .004, -.0016); R = am._ring(h, .14, .0); R = R[R[:, 1] > h.p(0, .06, 0)[1]]; p.dots(R[::4], .0046, .003, gold); return p
def wing(b, sx, gold):
    "golden falcon wing at the temple: arm, long primaries, two rows of coverts"
    u = b.hs; o = b.h(sx * .455, .0, .62); up = unit(A(sx * .34, .42, .84)); bk = unit(A(sx * .30, .95, .05)); n = unit(np.cross(up, bk)); n = n * np.sign(n[0] * sx); q = lambda x, y, z=0.: o + (bk * x + up * y + n * z) * u; out = []
    arm = catmull(A([0, 0, 0], [.03, .13, 0], [.08, .26, 0], [.15, .38, 0]), 30)
    for i in range(7):       # primaries: the top one leads, every lower one is shorter
        a = arm[int((.06 + .94 * i / 6) * 29)]; g = np.radians(np.interp(i, [0, 6], [2, 50])); L = np.interp(i, [0, 2, 6], [.40, .66, 1.02]); d = A(np.cos(g), np.sin(g)); m_ = A(-d[1], d[0]); P_ = [q(*(a[:2] + d * L * s + m_ * .10 * L * s * s), .006 * (i % 2) + .10 * s * s) for s in (0, .35, .78, 1.)]; out.append(bar(P_, np.array([.017, .0215, .0190, .002]) * u, 'head', f'wing{i}{sx}', n=4, k=3, flat=3.0, up=n, mat=gold, hi_n=16, keep='all', dens=1.1)); out[-1].line([x + n * .017 * u for x in P_], .004, .0018)
        if i > 0: L *= .50; out.append(bar([q(*(a[:2] + d * L * s + m_ * .05 * L * s * s), .034) for s in (0, .5, 1.)], np.array([.016, .0195, .003]) * u, 'head', f'covert{i}{sx}', n=4, k=2, flat=3.0, up=n, mat=gold, hi_n=14, keep='all'))
    out.append(bar([q(*p) for p in arm[[0, 8, 16, 23, 29]]], np.array([.046, .044, .040, .036, .022]) * u, 'head', f'wingarm{sx}', n=5, k=4, flat=1.2, up=n, mat=gold)); out.append(am.lathe([(.095 * u, -.03 * u), (.095 * u, .02 * u), (.070 * u, .045 * u), (.030 * u, .070 * u), (.001, .075 * u)], 'head', 'wingboss', n=8, c=o - A(sx * .02 * u, 0, 0), axis=A(sx, 0, 0), mat=gold)); return out

def rider(c, b, r, q, e):
    H, J = b.H, b.J; steel, fine, gold, mail, lea, dlea, red, team, inner, dark, wood, silver, brocade, f, fal, sun, scr = (e[k] for k in 'steel fine gold mail lea dlea red team inner dark wood silver brocade f fal sun scr'.split()); sd = lambda S: 1 if S == 'L' else -1
    r.chain('cape', 'chest', [b.T(0, .115, .800), b.T(0, .225, .650), b.T(0, .325, .515), b.T(0, .410, .400)], stiff=.42, damp=.2, radius=.05)
    cu = c.add(ar.breastplate(b, steel, trim=gold, keel=.020, nu=18, nv=6, waist=.0, add=lambda u, v: .012 * bump(v, .34, .34) - .012 * bump(v, .82, .26))); cu.emblem(sun, b.T(0, -.10, .715), X, Z, .062, h=.0035, mat=gold, n=FRONT); T = lambda x, z: b.T(x, -.12, z)
    fr = lambda pts: on_part(cu, [b.T(x, 0, z) for x, z in pts], FRONT)
    for sx in (1, -1):
        L = lambda *q_: catmull(A(*[(sx * x, z, 0) for x, z in q_]), 40)[:, :2]; cu.line(fr(L((.004, .632), (.040, .655), (.080, .700), (.105, .745))), .0075, .0026, gold); cu.line(fr(L((.004, .622), (.044, .644), (.088, .690), (.112, .735))), .0035, -.0018); cu.line(fr(L((.010, .650), (.046, .690), (.066, .765))), .0035, -.0018); cu.dots(fr([(sx * x, z) for x, z in ((.020, .612), (.045, .612), (.070, .615), (.094, .622), (.030, .665), (.052, .690), (.070, .730))]), .0052, .0034, gold)
        o_ = fr([(sx * .062, .650)])[0]; cu.emblem(scr, o_, X, Z, .040, h=.0018, mat=gold, n=unit(A(sx * .45, -1, 0)), depth=.08, wear=.2)
    c.add(ar.belt(b, lea, z=.578, w=.046, off=.027, buckle_mat=gold, nu=14)); c.add(ar.belt(b, dlea, z=.560, w=.026, off=.033, tilt=.022, name='belt2', thick=.007, nu=12))
    c.add(ar.tassets(b, lambda S: {'hips': .55, 'thigh.' + S: .45}, steel, z=(.548, .440), th=(12, 128), trim=gold, off=(.022, .052), rows=3))
    for S in 'LR':
        sx = sd(S); ps = c.add(ar.pauldron(b, S, steel, size=1.12, lames=3, trim=gold, flare=.012, collar=.034, wide=1.04, hang=.86)); js = J['shoulder.' + S]
        def flute(P_, js=js, sx=sx): d = P_ - (js + A(-sx * .02, 0, -.02)); a = np.arctan2(d[:, 1], d[:, 2] * .9 + .02 * 0 + np.abs(d[:, 0]) * .5); return (.5 + .5 * np.cos(a * 15)) ** 1.5 * sstep(.035, .060, np.linalg.norm(d, axis=1))
        ps[0].region(lambda P_, fl=flute: fl(P_) * .49, None, .0075)
        po = unit(A(.40 * sx, .03, .90)); c.add(am.lathe([(.017, -.006), (.017, .003), (.009, .009), (.001, .013)], {'clav.' + S: .45, 'arm.' + S: .55}, 'finial', n=7, c=js + po * (.056 * 1.12 * b.p['arm'] ** .62 - .0112) * H + A(0, 0, .001) - unit(A(sx, 0, 0) - po * (sx * po[0])) * .0067 * H, axis=po, mat=gold))
        n_ = unit(A(sx * .85, -.35, .45)); oc = on_part(ps[0], [js + A(sx * .02, -.01, .01)], n_)[0]; ps[0].emblem(scr, oc, unit(np.cross(Z, n_)), unit(np.cross(n_, np.cross(Z, n_))), .046, h=.0024, mat=gold, n=n_, depth=.10, wear=.2)
        c.add(am.lathe([(.030, -.008), (.030, .004), (.020, .010), (.001, .014)], {'chest': .6, 'clav.' + S: .4}, 'rondel', n=9, c=b.T(sx * .098, -.098, .772) + A(0, -.012, 0), axis=A(sx * .35, -1, .15), mat=gold))
        c.add(ar.cop(b, 'elbow', S, steel, gold, wing=.016, r=.037, nu=8)); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); va = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.22, 1.0), off=.011, ridge=.006, flare=(.008, .012), front=ou, trim=gold, nu=9, nv=3, name='vambrace.' + S))
        c.add(ar.glove(b, S, dlea, plate_mat=steel, tris=235)); c.add(ar.boot(b, S, steel, dlea, top=.080, tris=240, cuff=0, pointy=.9)); bt = c.parts[-1]; an = J['ankle.' + S]; td = unit(A(.22 * sx, -1, 0)); lam = lambda P_, an=an, td=td: ((lambda x: (x / .024) % 1. * sstep(.004, .02, x) * sstep(.20, .19, x))((P_ - an) @ td + .55 * (P_[:, 2] - an[2] * .5)) * sstep(.016, .024, P_[:, 2])); bt.region(lambda P_, l=lam: l(P_) * .49, None, .0075); bt.region(lambda P_, l=lam: ((l(P_) > .0) & (l(P_) < .13)).astype(float) * .49, None, 0., (.35, .35, .38)); c.add(ar.cop(b, 'knee', S, fine, gold, wing=.018, r=.041, nu=8))
        gr = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, steel, v=(.12, .95), off=.009, ridge=.011, flare=(.010, .008), trim=gold, point=.024, nu=9, nv=3, name='greave.' + S)); c.add(ar.limb_plate(b, 'thigh.' + S, 'knee.' + S, 'thigh.' + S, steel, v=(.26, .93), th=(-150, 150), off=.012, ridge=.006, flare=(.004, .008), nu=9, nv=3, trim=gold, name='cuisse.' + S))
        c.add(*stirrup(b, S, gold, dlea, q))
    # cowl, short cape
    c.add(cl.cowl(b, {'chest': .8, 'neck': .2}, mat=team, r=(.056, .116), z=(.880, .778), nu=14, nv=5, depth=.021, rolls=4, dens=1.1, off=.024, field=f)).trim(.010, .0016, brocade)
    hc, us = hem2(3, slit=.10, curve=.03); cp = c.add(cl.panel([b.T(x * .118, .092 - .03 * abs(x) ** 2, .800 + .010 * (1 - abs(x))) for x in np.linspace(-1, 1, 9)], unit(A(0, .60, -1)), lambda V: r.chain_weights(V, 'cape', .05), L=.455 * H, name='cape', nu=len(us) - 1, us=us, nv=5, n_folds=3.5, depth=.022, flare=.62, hem=hc, seed=2, out=unit(A(0, 1, .4)), mat=team, field=b.f, off=.022, thick=.007, start=-.1, dens=1.0)); cp.hi.at['mat'] = np.where(cp.hi.at['under'] > .5, inner, team); true_edge(cp, cp.S); cp.trim(.017, .0024, brocade); cp.trim(.003, .0014, silver, at=.024, line=False); C = cp.S(np.array(.5), np.array(.55)); cp.emblem(fal, C, -X, unit(A(0, -.60, 1)), .150, h=.0028, mat=silver, n=unit(A(0, 1, .60)), depth=.2, wear=.45); c.tuck('cape', 'cowl', .015, .06); face_cloth(c, 'cape', 'cowl', team)
    # head
    c.add(helm(b, steel, gold, dark)); [c.add(*wing(b, sx, gold)) for sx in (1, -1)]
    # pouches, dagger, bed roll behind the saddle
    for x, y, m_ in ((-.150, .055, red), (.155, .050, lea)): c.add(pouch(b.T(x * .92, y, .545), unit(A(x, y * .9, 0)), .105, m_, gold))
    lance(c, b, r, e)
    c.tuck('body', ['cuirass', 'greave*', 'cuisse*', 'vambrace*']); c.tuck('body', ['cowl', 'pauldron*'], .014, .05); c.tuck('boot*', 'greave*'); c.tuck('cuirass', 'cowl', .012, .05)
def on_part(p, pts, d):
    "points moved along d onto the outer surface of a part"
    m = p.hi; k = np.flatnonzero((m.N @ d > .15) & (m.at['under'] < .5 if 'under' in m.at else True)); V = m.V[k]; F = np.eye(3) - np.outer(d, d); pts = np.asarray(pts, float); j = cKDTree(V @ F).query(pts @ F)[1]; h = V[j] @ d; return pts @ F + h[:, None] * d
def pouch(p, n, s, mat, metal):
    f = Field(p - s * 1.3, p + s * 1.3, .004); o = np.cross(Z, n); R = np.stack([o, Z, n], 1); f.box(p + n * s * .35, A(.46, .50, .28) * s, R, r=.16 * s); f.ell(p + n * s * .5 - Z * .1 * s, A(.42, .40, .26) * s, R, k=.05 * s); f.box(p + n * s * .47 + Z * .20 * s, A(.50, .33, .30) * s, R, r=.10 * s, k=.004); m = f.mesh(mats=False); q = Part('pouch', m, {'hips': .8, 'spine': .2}, tris=110, mat=mat); q.dots([p + n * s * .79 - Z * .0 * s], .013, .006, metal); return q
def stirrup(b, S, mat, strap_, q):
    an = b.J['ankle.' + S]; t = b.J['ball.' + S]; c = (an * .25 + t * .75) * [1, 1, 0]; H = b.H; w, h = .062, .150; o = unit(A(1, 0, 0)); Q = [c + o * x + Z * z for x, z in ((-w, -.010), (-w * 1.02, .05), (-w * .55, .125), (0, h), (w * .55, .125), (w * 1.02, .05), (w, -.010))]; bd = 'foot.' + S
    return [bar(Q, np.array([.0095, .0085, .0085, .0095, .0085, .0085, .0095]), bd, 'stirrup', n=5, k=6, flat=1.6, up=o, mat=mat), hard.slab(np.array([(-w, -.030), (w, -.030), (w, .030), (-w, .030)]), bd, 'tread', thick=.012, bevel=.004, edge=.003, warp=lambda v: np.c_[v[:, 0], v[:, 1], v[:, 2] - .012] + c, mat=mat, lo_step=.2, lo_inner=1., simp=.001)]
def lance(c, b, r, e):
    "war lance: fluted steel shaft, gilded vamplate, four pointed star head, falcon pennon"
    steel, fine, gold, lea, dlea, team, silver, brocade, fal, scr, sun = (e[k] for k in 'steel fine gold lea dlea team silver brocade fal scr sun'.split()); H = b.H; k = dict(bind='prop.R', held=True); L0, L1 = .40, 2.02; ps = [bar([(0, 0, -L0), (0, 0, -.13), (0, 0, .15), (0, 0, .9), (0, 0, L1)], np.array([.021, .0205, .0265, .0235, .0165]), name='haft', n=8, k=5, mat=steel, dens=1.0, **k), bar([(0, 0, -.115), (0, 0, .105)], [.0215], name='grip', n=7, k=1, mat=dlea, **k)]
    ps[1].stamps += [dict(k='line', P=np.array([(np.cos(t) * .022, np.sin(t) * .022, z + t / 6.283 * .022) for t in np.linspace(0, 6.3, 14)]), w=.004, h=-.0018, mat=None, tint=None, soft=.5, taper=False) for z in np.arange(-.11, .09, .022)]
    ps[0].region(lambda P: np.zeros(len(P)), None, 0) if False else None
    for z in (.42, 1.02, 1.60): ps.append(am.lathe([(.022, -.030), (.031, -.014), (.031, .014), (.021, .030)], 'prop.R', 'lring', n=6, c=(0, 0, z), mat=gold, held=True))
    ps.append(am.lathe([(.030, .235), (.040, .205), (.062, .165), (.098, .125), (.104, .118), (.094, .122), (.024, .130)], 'prop.R', 'vamplate', n=11, mat=fine, held=True)); ps[-1].line([(np.cos(t) * .100, np.sin(t) * .100, .122) for t in np.linspace(0, 6.3, 60)], .012, .003, gold); [ps[-1].line([(np.cos(t) * .036, np.sin(t) * .036, .205), (np.cos(t) * .092, np.sin(t) * .092, .130)], .006, -.002) for t in np.arange(12) * np.pi / 6]
    ps.append(am.lathe([(.001, -L0 - .125), (.016, -L0 - .100), (.050, -L0 - .050), (.052, -L0 - .040), (.024, -L0 - .005), (.030, -L0 + .015), (.022, -L0 + .035)], 'prop.R', 'counter', n=8, mat=gold, held=True))
    # head: long leaf blade, two swept lugs, side blades across
    zh = L1; ps.append(am.lathe([(.018, zh - .10), (.030, zh - .07), (.026, zh - .03), (.036, zh), (.026, zh + .035), (.012, zh + .06)], 'prop.R', 'socket', n=8, mat=fine, held=True)); ps[-1].line([(np.cos(t) * .034, np.sin(t) * .034, zh) for t in np.linspace(0, 6.3, 40)], .016, .002, gold)
    bl = [(.014, -.02), (.030, .05), (.046, .13), (.040, .22), (.022, .33), (0, .46)]; ol = bl + [(-x, y) for x, y in bl[-2::-1]]; lug = [(.0, -.018), (.05, -.022), (.105, -.010), (.158, .038), (.112, .030), (.070, .022), (.055, .058), (.0, .040)]
    for i in range(2): Rz = rot(Z, 90 * i); w_ = ar.warp_y(zh + .02); ps.append(hard.slab(hard.smooth_poly(np.array(ol) * ((1, 1) if i == 0 else (.62, .80)), 3, (0, 5, 10)), name=f'point{i}', thick=.024, bevel=.030, edge=.0008, warp=w_, mat=fine, lo_step=.10, lo_inner=1., simp=.002, dens=1.3, **k).xf(Rz)); [ps.append(hard.slab(hard.smooth_poly(np.array(lug) * (sx, 1), 3, (0, 3, 5, 6, 7) if sx > 0 else (0, 3, 5, 6, 7)), name=f'lug{i}{sx}', thick=.020, bevel=.014, edge=.001, warp=w_, mat=fine if i else gold, lo_step=.05, lo_inner=1., simp=.002, dens=1.2, **k).xf(Rz)) for sx in ((1, -1) if i == 0 else ())]
    # pennon
    zt, hF, LF = 1.86, .40, .80; top = A(0, 0, zt); out = unit(A(-.76, 0, -.65)); n = np.cross(out, -Z)
    def S(u, v): x = u * LF * (1 - .36 * (1 - np.abs(2 * v - 1) ** .8) * sstep(.55, 1, u)); y = hF * (v + (.5 - v) * .26 * u ** 1.5) + .05 * u * u; return top + out * (x + .016)[..., None] - Z * y[..., None] + n * (.030 * np.sin(u * 8.5 + v * 1.4) * u ** .7 + .010 * np.sin(u * 17 + v * 3) * u)[..., None]
    pen = lambda V: r.chain_weights(V, 'pen', .05); fl = plate(S, pen, 'pennon', nu=8, nv=4, thick=.005, bevel=.002, lip=.003, mat=team, double=True, out=n, held=True, dens=1.25); true_edge(fl, S); fl.hi.at['edge'] = np.where(fl.hi.at['under'] > .5, cKDTree(np.r_[[S(t, 0 * t + v) for t in [np.linspace(0, 1, 300)] for v in (0, 1)][0], S(np.linspace(0, 1, 300), np.ones(300)), S(np.ones(200), np.linspace(0, 1, 200)), S(np.zeros(200), np.linspace(0, 1, 200))]).query(fl.hi.V)[0], fl.hi.at['edge']); fl.trim(.015, .0022, brocade); fl.trim(.0028, .0014, silver, at=.021, line=False)
    for sg in (1, -1): fl.emblem(fal, S(np.array(.27), np.array(.5)), out * sg if sg > 0 else -out, unit(Z - out * out[2]), .118, h=.0024, mat=silver, n=n * sg * np.sign(np.cross(out, Z) @ n), depth=.08, wear=.3); fl.emblem(scr, S(np.array(.60), np.array(.5)), unit(Z - out * out[2]), out, .060, h=.0018, mat=brocade, n=n * sg, depth=.10, wear=.2)
    mk = Part('mk', Mesh(np.array([top, top + out * LF * .28, top + out * LF * .55, top + out * LF * .82]) - Z * hF * .5, np.array([[0, 1, 2]])), 'prop.R', held=True); ps += [fl, mk]; res = ar.in_hand(b, 'R', ps, 0., roll=0.); M_ = res.pop(); r.chain('pen', 'prop.R', list(M_.hi.V), stiff=.14, damp=.18, gravity=1.2, radius=.02, collide=False); c.add(*res)

# ====================================================================== clips
ST = dict(handR=(.34, .34, -.46), wdR=(-.05, .24, .96), elR=(.9, -.5, -.5), handL=(-.02, .50, -.50), wdL=(-.55, .55, .45), elL=(.8, -.3, -.6), footL=(.20, .13, .22), footR=(.20, .13, .22), fpL=(-10, 14), fpR=(-10, 14), kneeL=(.75, 1), kneeR=(.75, 1), hipr=(3, 0, 0), spine=(3, 0, 0), chest=(1, 0, -4), head=(-2, 0, 6))
def aim(st, d, Rm=None):
    "weapon direction in chest space for a direction d in the world (x left, -y front, z up); Rm = rotation of the horse's back"
    C_ = (np.eye(3) if Rm is None else Rm) @ euler(*st['hipr']) @ euler(*st['spine']) @ euler(*st['chest']) @ np.diag([-1., -1., 1.]); return {**st, 'wdR': tuple(C_.T @ unit(np.asarray(d, float)))}
def on_floor(c, k):
    "the thrown rider lies on the ground, not in it: moves his hips up in the frame of the horse's back"
    from kit.anim import skin
    sel = np.array([getattr(p, 'group', 0) != 1 and not p.held and p.name != 'cape' for p in c.parts])[c.part_v]; ix = {n: i for i, n in enumerate(c.rig.names)}; R, P = k.world; T = k.T['hips']; up = np.array([max(c.quad.at[2] + .01 - skin(c, k, f)[sel][:, 2].min(), 0) for f in range(len(T))]); up = np.maximum(up, ndimage.gaussian_filter1d(up, 1.2)); hs = [i for n, i in ix.items() if not n.startswith(('m_', 'mtail', 'capF', 'capR'))]
    for f in range(len(T)): T[f] = T[f] + R[f, ix['m_spine']].T @ A(0, 0, up[f]); P[f, hs] += A(0, 0, up[f])
def clips(c):
    from kit import moves as mv
    from kit.anim import track
    q = c.quad; HH = dict(FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), RL=(0, 0, 0, 0), RR=(0, 0, 0, 0)); full = {}
    couch = dict(handR=(.24, -.04, -.40), wdR=(-.13, .985, -.02), elR=(.8, -.9, .1))
    def trk(keys, d): return track({t: ({x: y for x, y in aim(k, k['aim'][0], euler(*k['aim'][1:])).items() if x != 'aim'} if 'aim' in k else k) for t, k in keys.items()}, d)
    def ed(n, a, b):
        if n == 'idle': return quad._tr({0: {}, .55: dict(hips=(.010, .004, -.006), hipr=(.5, 1., 0), chest=(-.6, 0, 1), neck=(3, 0, 3), neck2=(3, 0, 3), head=(4, 0, -2)), 1.05: dict(hips=(.012, .0, -.010), neck=(-3, 0, 5), neck2=(-4, 0, 4), head=(-9, 0, 2), FL=(.02, .05, 34, 30)), 1.30: dict(head=(5, 0, 1), neck2=(1, 0, 3), FL=(.05, .015, 10, 0)), 1.55: dict(hips=(.004, .002, -.004), neck=(1, 0, 1), neck2=(1, 0, 1), head=(1, 0, 0), FL=(0, 0, 0, 0))}, 2.4, loop=True, lag=dict(head=.10, neck2=.05)), track({0: ST, .8: mv.add(ST, chest=(-2, 0, 2), head=(1, 0, -8), handR=(.01, .01, .02), handL=(0, .01, .015)), 1.5: mv.add(ST, chest=(-1, 0, 0), head=(2, 0, 4))}, 2.4, loop=True)
        if n == 'walk':
            N = len(a['hips']); w = 2 * np.pi * np.arange(N) / (N - 1); z = 0 * w; S = lambda *k: np.stack(k, 1)
            a['hips'] = S(z, .026 * np.cos(w + .2), .046 * np.cos(w - 4.6) - .012); a['hipr'] = S(8.5 * np.cos(w - 2.2), z, 1.5 * np.cos(w)); a['spine'] = S(-9 * np.cos(w - .6), z, z); a['chest'] = S(-4 * np.cos(w - .6), z, z); a['neck'] = S(-9 * np.cos(w - 2.7) + 15, z, z); a['neck2'] = S(-5 * np.cos(w - 3.0) + 7, z, z); a['head'] = S(8 * np.cos(w - 3.4) - 9, z, z)
            s = {**ST, 'handR': (.30, .28, -.50), 'wdR': (-.06, .62, .78), 'hipr': (6, 0, 0), 'spine': (6, 0, 0), 'chest': (4, 0, -4), 'head': (-8, 0, 4)}; b = track({0: s}, (N - 1) / 30); b['hips'] = b['hips'] + np.outer(np.cos(w - 3.6), (0, .020, .050)) + A(0, 0, .035)
            for k, ph, am_ in (('hipr', 3.2, (-6, 0, 0)), ('spine', 2.6, (6, 0, 0)), ('chest', 2.2, (5, 0, 1.5)), ('head', 1.7, (-5, 0, 0)), ('handR', 2.8, (0, .02, .045)), ('handL', 3.0, (0, .04, .035)), ('wdR', 1.9, (0, .07, -.05))): b[k] = b[k] + np.outer(np.cos(w - ph), am_)
            return a, b
        if n == 'attack':       # gathers on the haunches, springs forward, lance strikes at 40 %, slides through, steps back
            a = quad._tr({.16: dict(hips=(0, -.10, -.045), hipr=(-10, 0, 0), chest=(-5, 0, 0), neck=(-12, 0, 0), neck2=(-6, 0, 0), head=(14, 0, 0), FL=(.02, .15, 66, 70), FR=(.03, .02, 16, 10)), .27: dict(hips=(0, -.05, .020), hipr=(-15, 0, 0), chest=(-6, 0, 0), neck=(-6, 0, 0), head=(10, 0, 0), FL=(.20, .27, 50, 60), FR=(.16, .19, 62, 70), RL=(0, 0, 6, 6), RR=(0, 0, 6, 6)),
                .40: dict(hips=(0, .22, -.030), hipr=(4, 0, 0), chest=(3, 0, 0), neck=(15, 0, 0), neck2=(8, 0, 0), head=(-8, 0, 0), FL=(.42, 0, -14, 0), FR=(.24, .02, -4, 0), RL=(.02, .02, 20, 30), RR=(-.03, .01, 26, 34)), .52: dict(hips=(0, .24, -.045), hipr=(5, 0, 0), neck=(10, 0, 0), neck2=(4, 0, 0), head=(2, 0, 0), RL=(.17, 0, 0, 0), RR=(.10, .05, 20, 20), FL=(.40, 0, 2, 0), FR=(.24, 0, 4, 0)), .72: dict(hips=(0, .13, -.015), hipr=(-2, 0, 0), chest=(0, 0, 0), neck=(-3, 0, 0), neck2=(-2, 0, 0), head=(5, 0, 0), FL=(.22, .07, 26, 30), FR=(.22, 0, 8, 0), RL=(.12, 0, 0, 0), RR=(.10, 0, 0, 0)),
                1.: dict(hips=(0, 0, 0), hipr=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0), **HH)}, 1.)
            b = trk({0: ST, .15: {**ST, **couch, 'hipr': (-3, 0, -8), 'chest': (-5, 0, -12), 'handR': (.30, -.16, -.40), 'aim': ((.02, -1, .22), -10)}, .27: {**ST, **couch, 'hips': (0, -.02, .05), 'hipr': (6, 0, -10), 'spine': (4, 0, -4), 'chest': (2, 0, -16), 'handR': (.32, -.30, -.38), 'aim': ((.02, -1, .02), -15), 'head': (-4, 0, 14)},
                .40: {**ST, **couch, 'hips': (0, .06, .05), 'hipr': (14, 0, 8), 'spine': (8, 0, 6), 'chest': (8, 0, 14), 'handR': (.14, .60, -.30), 'aim': ((.03, -1, -.20), 4), 'elR': (.8, -.3, -.4), 'head': (-16, 0, -12)}, .52: {**ST, **couch, 'hips': (0, .04, .01), 'hipr': (12, 0, 7), 'spine': (8, 0, 5), 'chest': (9, 0, 13), 'handR': (.14, .54, -.32), 'aim': ((.04, -1, -.22), 5), 'elR': (.8, -.3, -.4), 'head': (-14, 0, -10)}, .74: {**ST, 'handR': (.30, .24, -.44), 'wdR': (-.08, .72, .66)}, 1.: ST}, 1.); return a, b
        # death: forehand gives way, the horse goes down on its knees and rolls on its left side; the rider is thrown over the shoulder and comes to rest beside the neck
        lo = -.72 + .205; a = quad._tr({.16: dict(hips=(0, -.03, .0), hipr=(-9, 0, 0), chest=(-4, 0, 0), neck=(-20, 0, 8), neck2=(-8, 0, 0), head=(-16, 0, 0), FL=(.10, .12, 50, 50), FR=(.05, .05, 30, 30)), .42: dict(hips=(.02, .07, -.13), hipr=(15, 5, 0), chest=(5, 0, 0), neck=(12, 0, -4), neck2=(6, 0, 0), head=(10, 0, 0), FL=(-.14, .03, 74, 70), FR=(-.06, .02, 70, 60), RL=(.04, 0, 0, 0), free=(0,)), .66: dict(hips=(.08, .09, -.33), hipr=(10, 34, 3), chest=(3, 4, 0), neck=(4, 8, -8), head=(4, 0, 0), RL=(.10, 0, 10, 0), RR=(.06, .03, 20, 10), free=(.35,)), .90: dict(hips=(.16, .08, lo * .97), hipr=(3, 84, 6), chest=(0, 2, 0), neck=(10, 12, -6), neck2=(4, 6, 0), head=(2, 8, 0), FL=(.02, .12, 54, 40), FR=(.10, .06, 34, 26), RL=(-.02, .10, 24, 24), RR=(-.10, .05, 14, 12), free=(1,)), 1.02: dict(hips=(.16, .08, lo + .012), hipr=(2, 80, 6), neck=(3, 4, -6), FL=(.02, .02, 44, 26), FR=(.10, .04, 26, 20)), 1.18: dict(hips=(.16, .08, lo), hipr=(2, 86, 6), neck=(7, 9, -6)), 1.45: dict(neck=(7, 9, -6), head=(4, 8, 0))}, 1.45)
        b = trk({0: ST, .18: mv.put(ST, hipr=(-6, 0, 0), chest=(-18, 0, 8), head=(-16, 0, 0), handR=(.55, .15, .15), wdR=(.25, .35, .9), handL=(.5, .4, .1)), .44: mv.put(ST, hips=(.05, .16, .12), hipr=(20, 6, 0), spine=(14, 0, 0), chest=(16, 0, 10), head=(14, 0, 0), handR=(.60, .40, .10), aim=((.25, -1, .05), 15, 5), handL=(.5, .7, -.1), footL=(.24, .02, .20), footR=(.24, -.10, .26)), .70: mv.put(ST, hips=(.10, .40, .34), hipr=(26, 4, 34), spine=(8, 0, 6), chest=(4, 0, 10), head=(4, 10, 0), handR=(.55, .60, .25), handL=(.40, .60, .45), footL=(.18, .05, .30), footR=(.10, -.10, .34), fpL=(20, 10), fpR=(25, 10), aim=((.35, -1, -.12), 8, 40)),
            .94: mv.put(ST, hips=(.02, .46, .52), hipr=(8, -4, 62), spine=(2, 0, 8), chest=(-4, 4, 10), head=(-8, 6, 20), handR=(.62, .30, .55), handL=(.45, .35, .75), elL=(.8, .2, .4), footL=(.10, .10, .42), footR=(-.22, -.05, .50), fpL=(30, 10), fpR=(30, 10), aim=((.45, -1, -.10), 2, 86)), 1.06: dict(head=(-14, 6, 20), chest=(-7, 4, 10)), 1.22: dict(head=(-4, 8, 24), chest=(-1, 4, 10)), 1.45: {}}, 1.45); return a, b
    cl_ = quad.make(c, 'lance', walk=7., custom=ed, idle_s=2.4, death_s=1.45); on_floor(c, cl_['death']); return cl_
if __name__ == '__main__': kit_main(make, clips)
