"""HE_Captain: Yrsa Falkenhall, knight captain.  Winged open helmet, engraved full plate with gold borders, long tabard and cape in team colour, longsword.
Own parts here: head paint, helmet, wings, scrollwork, collar, tassets, sword, clips."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial import cKDTree
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, emblem as em, hard, moves, mats as M
from kit.main import kit_main

# ================================================================ ornaments
def ribbon(C, W):
    "ribbon as a chain of quads (spirals may touch themselves)"
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); Q = np.c_[-T[:, 1], T[:, 0]] * np.asarray(W)[:, None]; a, b = C + Q, C - Q; return [[tuple(a[i]), tuple(a[i + 1]), tuple(b[i + 1]), tuple(b[i])] for i in range(len(C) - 1)]
def disc(x, y, r): return [(x + r * np.cos(t), y + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 20)[:-1]]
def volute(x, y, a, L, curl, w=.03, p=1.7, ball=1.3):
    "stem that starts straight and rolls up into a spiral with a drop at the end"
    t = np.linspace(0, 1, 40); g = np.radians(a + curl * t ** p); d = np.stack([np.cos(g), np.sin(g)], 1) * L / 39; C = np.r_[[[x, y]], [x, y] + np.cumsum(d[:-1], 0)]; return ribbon(C, w * (1 - .62 * t)) + [disc(*C[-1], w * ball)], C
def leaf(C, i, side, L, w): t = C[min(i + 1, len(C) - 1)] - C[i]; a = np.degrees(np.arctan2(t[1], t[0])); return em.feather(C[i][0], C[i][1], a + 38 * side, L, w, 22 * side)
def lozenge(x, y, w, h): return [(x, y + h), (x + w, y), (x, y - h), (x - w, y)]
def both(P): return P + [em.mir(p) for p in P]
def orn_tab():
    "tall mirrored vine for the foot of the tabard"
    P = []; v, C = volute(.07, -.96, 48, 1.55, 520, .036, 2.6); P += v + [leaf(C, 7, -1, .19, .045), leaf(C, 13, 1, .15, .04), leaf(C, 18, -1, .15, .036)]
    v, C = volute(.50, -.44, 118, 1.70, -560, .036, 2.5); P += v + [leaf(C, 5, 1, .18, .045), leaf(C, 10, -1, .16, .040), leaf(C, 15, 1, .15, .036), leaf(C, 20, -1, .12, .03)]
    v, C = volute(.30, .22, 74, 1.30, 540, .030, 2.4); P += v + [leaf(C, 6, -1, .15, .036), leaf(C, 12, 1, .13, .03), leaf(C, 17, -1, .11, .026)]
    return em.Emblem(both(P) + [lozenge(0, -.50, .075, .19), lozenge(0, -.14, .045, .11), em.feather(0, .04, 90, .60, .045), disc(0, -.76, .035)])
def orn_scroll():
    "acanthus S-scroll for pauldrons, helmet and hip plates"
    P = []; v, C = volute(.0, .0, 28, 2.35, 600, .062, 2.1); P += v + [leaf(C, 6, -1, .30, .075), leaf(C, 10, 1, .20, .06), leaf(C, 14, -1, .26, .065), leaf(C, 19, -1, .20, .055)]
    v, C = volute(.16, .02, -38, 1.45, -560, .044, 2.0); P += v + [leaf(C, 7, 1, .20, .05), leaf(C, 13, 1, .16, .042)]
    return em.Emblem(P + [[(-x, -y) for x, y in q] for q in P] + [lozenge(0, 0, .10, .17)])
def orn_crest():
    "mirrored crest: lozenge with two rising scrolls (breastplate, knees, belt)"
    P = []; v, C = volute(.06, -.66, 30, 2.05, 560, .056, 2.4); P += v + [leaf(C, 7, -1, .26, .07), leaf(C, 12, 1, .17, .05), leaf(C, 17, -1, .20, .05)]
    v, C = volute(.13, .22, 66, 1.35, -560, .044, 2.0); P += v + [leaf(C, 6, 1, .20, .05)]
    return em.Emblem(both(P) + [lozenge(0, -.30, .09, .26), em.feather(0, .22, 90, .66, .07), lozenge(0, -.80, .07, .18)])
def orn_band():
    "running vine, three waves"
    P = []; x = np.linspace(-1.02, 1.02, 160); P += ribbon(np.c_[x, .17 * np.sin(x * 3 * np.pi)], np.full(160, .028))
    for i in range(6):
        s = 1 if i % 2 == 0 else -1; x0 = -5 / 6 + i / 3; v, D = volute(x0 - .13, -.10 * s * (1 if i % 2 == 0 else 1) * (-1) ** (i + 1) * s, 40 * s, .80, -600 * s, .024, 1.6); P += v + [em.feather(x0 + .05, .17 * s * -(-1) ** i * s, 60 * s, .15, .035, 20 * s)]
    return em.Emblem(P)
def orn_star(): return em.Emblem([[((1 if i % 2 == 0 else .34) * .95 * np.sin(i * np.pi / 8), (1 if i % 2 == 0 else .34) * .95 * np.cos(i * np.pi / 8)) for i in range(16)]])

def frame_at(S, u, v, out, e=.02):
    "centre, right, up, normal of a surface point (v runs downward)"
    g = lambda a, b: np.asarray(S(np.array(a, float), np.array(b, float))); c = g(u, v); y = unit(g(u, v - e) - g(u, v + e)); du = g(u + e, v) - g(u - e, v); n = unit(np.cross(du, y)); n = n * (1 if n @ np.asarray(out, float) > 0 else -1); return c, np.cross(y, n), y, n
def spot(p, d, up=Z):
    "outermost point of a finished part in direction d"
    h = p.hi; k = h.at.get('under', np.zeros(len(h.V))) < .5; V = h.V[k]; c = V.mean(0); d = unit(d); q = V - c; j = np.argmax((q @ d) - 1.2 * np.linalg.norm(q - np.outer(q @ d, d), axis=1)); n = d; y = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); return V[j], np.cross(y, n), y, n

# ================================================================ plate steel
def plate_steel(c, col='#8A919C', rough=.30, metal=.90, light='#E3E8F0', sheen=1.):
    "polished, hand-kept plate: brushed, darkened recesses, bright worn edges, few honest scratches; no blotches"
    P = c.P; mx = M.mix; C = M.C; b = fbm(P, .20, 2); m = fbm(P, .045, 3, off=4); br = noise(P * [1, 1, .10], .0042, 5); base = np.broadcast_to(C(col), P.shape); t = c.t - .5 if np.ptp(c.t) > .2 else -.4 * c.N[:, 2]
    o = M.val(base, 1 + .05 * b + .030 * m + .022 * br - .30 * sheen * t); o = mx(o, C(col) * A(.60, .64, .74), sstep(.1, 1.5, -b) * .22); cav = np.clip(-c.curv * 1.2, 0, 1) + .5 * np.clip(-c.big, 0, 1); o = mx(o, C('#22242B'), np.clip(cav * .72 + (1 - c.ao) * .62, 0, .86))
    grime = sstep(.55, 1., 1 - c.ao + .20 * m) * .5; o = mx(o, C('#3A3029'), grime); e = sstep(.25, .85, c.curv + .20 * m * (c.curv > .1)); o = mx(o, C(light), e * .70); s = M.scratches(P, 3, .22); o = mx(o, C(light), s * .28)
    return dict(col=o, rough=np.clip(rough + .035 * b + .03 * m + .02 * br + .20 * (cav > .3) - .08 * e + .2 * grime, .16, .9), metal=np.clip(metal - .35 * np.clip(cav, 0, 1) - .3 * grime, 0, 1), h=.00012 * br + .00025 * noise(P, .06, 3) - .0003 * s)
# ================================================================ painted face
def face_paint(b):
    o = b.h(0, 0, 0); u = b.hs
    def fn(c, col='#C2967B'):
        r = M.skin(c, col=col, crease=.62, rough=.50, blush='#B0604E', dark='#6B3F33', light=1.10); q = (c.P - o) / u; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; o_ = r['col']; f = sstep(-.18, -.26, y); n1 = noise(c.P, .0045, 3); n2 = noise(c.P * [1, 1, .4], .0030, 6); mx = M.mix; C = M.C
        spot_ = lambda px, pz, rx, rz: np.exp(-((x - px) / rx) ** 2 - ((z - pz) / rz) ** 2) * f
        o_ = mx(o_, C('#B5654F'), np.clip(.26 * spot_(.165, .335, .07, .06) + .22 * spot_(0, .36, .035, .05), 0, .4))       # weathered cheeks and nose
        o_ = mx(o_, C('#7A4A3A'), np.clip(.40 * spot_(.215, .27, .05, .11) + .30 * spot_(.12, .555, .075, .030) + .22 * spot_(.05, .50, .022, .05), 0, .5))      # contour: hollow cheek, lid fold, root of the nose
        o_ = mx(o_, C('#E3BFA2'), np.clip(.35 * spot_(.165, .425, .05, .030) + .30 * spot_(0, .43, .012, .08) + .18 * spot_(0, .08, .05, .035), 0, .5))
        k = sstep(.500, .518, z) * sstep(.565, .535, z) * sstep(.045, .075, x) * sstep(.205, .175, x) * f; o_ = mx(o_, C('#8A5846'), .52 * k); k = sstep(.470, .462, z) * sstep(.425, .450, z) * sstep(.05, .08, x) * sstep(.19, .16, x) * f; o_ = mx(o_, C('#9A6450'), .38 * k)      # lids
        o_ = mx(o_, C('#8A5646'), np.clip(.30 * spot_(.030, .322, .014, .008) + .16 * spot_(0, .275, .010, .035) + .5 * spot_(.020, .318, .009, .006), 0, .7))
        # brows
        t = np.clip((x - .036) / .160, 0, 1); zb = .556 + .038 * np.sin(t * 2.2) - .004 * t; wb = (.0140 - .0085 * t ** 1.3) * (1 + .10 * n1); e = np.abs(z - zb) / wb; k = sstep(1.15, .55, e) * sstep(.030, .044, x) * sstep(.200, .182, x) * f; o_ = mx(o_, C('#5A3B28'), k * (.76 + .10 * n2).clip(0, 1))
        # eye line, upper and lower
        ze = np.interp(x, [.050, .070, .095, .130, .160, .185], [.481, .497, .508, .509, .501, .488]); k = np.exp(-((z - ze) / .0075) ** 2) * sstep(.045, .062, x) * sstep(.200, .184, x) * f; o_ = mx(o_, C('#2A1914'), .86 * k)
        zl = np.interp(x, [.050, .090, .135, .185], [.473, .463, .463, .481]); k = np.exp(-((z - zl) / .0055) ** 2) * sstep(.050, .075, x) * sstep(.198, .180, x) * f; o_ = mx(o_, C('#5A3228'), .55 * k)
        # lips: muted, closed, firm
        t = np.clip(x / .082, 0, 1); up = .2045 + .0310 * (1 - t ** 2.0) ** .9 * (1 - .22 * np.exp(-(x / .011) ** 2)); lo = .2045 - .034 * (1 - t ** 2.4) ** .7; k = sstep(-.004, .004, np.minimum(up - z, z - lo)) * (x < .082) * f; o_ = mx(o_, mx(np.broadcast_to(C('#863F3C'), o_.shape), C('#A65650'), sstep(.205, .180, z)), .72 * k)
        zm = .2045 - .006 * t ** 2; k = np.exp(-((z - zm) / .0052) ** 2) * sstep(.092, .078, x) * f; o_ = mx(o_, C('#3A1A17'), .85 * k); o_ = mx(o_, C('#7A4A3A'), .28 * spot_(0, .150, .04, .012))
        # thin scar over the left cheek bone
        a, d = A(.185, .375), A(.115, .262); w = np.stack([q[:, 0], z], 1) - a; s = np.clip(w @ (d - a) / ((d - a) @ (d - a)), 0, 1); ds = np.linalg.norm(w - s[:, None] * (d - a), axis=1) + .002 * n1; k = np.exp(-(ds / .0045) ** 2) * f * (s > 0) * (s < 1); o_ = mx(o_, C('#D9A892'), .55 * k); r['h'] = r['h'] - .0005 * k + .00022 * n1
        r['col'] = o_; r['rough'] = np.clip(r['rough'] + .05 * n1 - .06 * spot_(0, .40, .03, .12), .3, 1); return r
    return fn

# ================================================================ helmet
def helmet(b, steel, gold, dark, scroll, band, h=.0032):
    H = ar.Helm(b, h=h, room=(.60, .74, .74)); f = H.f; u = H.u
    H.ell((0, .035, .655), (.395, .470, .455), mat=1); H.mus([(0, .035, .62), (0, .05, .30), (0, .065, .02)], [.400, .404, .412], k=.06, mat=1); H.ell((0, -.09, .33), (.352, .375, .42), k=.10, mat=1)
    H.mus([(.37, .20, .10), (.24, .47, -.02), (0, .575, -.06), (-.24, .47, -.02), (-.37, .20, .10)], [.030, .040, .046, .040, .030], k=.16, mat=1)
    H.mus([(0, -.40, .82), (0, -.24, 1.02), (0, .06, 1.135), (0, .36, 1.00), (0, .525, .66)], [.012, .022, .028, .024, .012], k=.05, mat=1)
    H.cut((0, -.30, -.02), unit(A(0, .30, -1)), k=.004); outer = f.copy()
    # opening: arched brow with a point above the nose, straight cheek plates
    R = [(0, .625), (.055, .655), (.120, .668), (.185, .645), (.225, .590), (.236, .480), (.222, .330), (.196, .190), (.182, .05), (.180, -.30)]; ho = em.Emblem([[(x, z - .3) for x, z in hard.smooth_poly(R + [(-x, z) for x, z in R[::-1][:-1]], 5, (0, 9, 10))]]); o = b.h(0, 0, 0)
    sd = lambda P: ho((P[..., 0] - o[0]) / u, (P[..., 2] - o[2]) / u - .3); front = lambda P: P[..., 1] - o[1] + .02 * u; lo, hi = f.lo, f.lo + (f.n - 1) * f.h
    f.op(lambda P: np.maximum(-sd(P) * u, front(P)), lo, hi, k=.002, mode='sub', mat=None, mir=False)
    rim = lambda P: np.maximum(np.maximum(np.abs(sd(P) + .022) * u - .021 * u, outer.at(P) - .020 * u), front(P) - .0 * u); f.op(rim, lo, hi, k=.0015, mat=2, mir=False)
    f.op(lambda P: np.maximum(outer.at(P) - .017 * u, np.abs((P - H.p(0, -.30, .012)) @ unit(A(0, .30, -1)) * 1.) - .019 * u), lo, hi, k=.0015, mat=2, mir=False) if False else None
    # inner room for the head
    f.ell(H.p(0, .03, .62), A(.345, .415, .40) * u, k=.004, mode='sub', mir=False, mat=3); f.op(lambda P: np.maximum(np.linalg.norm((P - H.p(0, .02, 0)) / u * A(1 / .322, 1 / .39, 0), axis=-1) * .322 * u - .322 * u, np.abs(P[..., 2] - H.p(0, 0, .2)[2]) - .42 * u), lo, hi, k=.004, mode='sub', mat=3, mir=False)
    H.mus([(0, -.440, .70), (0, -.40, .855), (0, -.24, 1.050), (0, .06, 1.165), (0, .36, 1.030), (0, .545, .67)], [.030, .021, .024, .026, .024, .012], k=.004, mat=2)      # gilded comb
    for sx in (1, -1): H.mus([(sx * .385, .05, .575), (sx * .445, .05, .575)], [.098, .086], k=.004, mat=2)
    p = H.part({0: steel, 1: steel, 2: gold, 3: dark}, tris=3100, dens=1.5, it=2); p.weight = lambda V: 1 + .9 * (np.abs(sd(V)) < .05) * (V[:, 1] < o[1] - .05 * u)
    p.dots(np.array([b.h(sx * .452, .05 + .058 * np.cos(t), .575 + .058 * np.sin(t)) for sx in (1, -1) for t in np.arange(6) * np.pi / 3]), .0032, .002, steel)
    for sx in (1, -1):
        n = unit(A(sx * .80, -.60, .18)); y = unit(Z - n * n[2]); p.emblem(scroll, b.h(sx * .25, -.33, .850), np.cross(y, n) * sx, y, .120 * u, h=.0011, mat=gold, n=n, depth=.9, wear=.05)
        n = unit(A(sx, .22, -.05)); y = unit(Z - n * n[2]); p.emblem(band, b.h(sx * .38, .16, .20), y, np.cross(n, y), .19 * u, h=.0010, mat=gold, n=n, depth=.9, wear=.05)
    ring = lambda z, a0, a1, r=.7: np.array([(lambda d: b.h(0, .03, z) + d * outer.rays(b.h(0, .03, z)[None], d[None], 0, .3)[0])(unit(A(np.sin(t), -np.cos(t), 0))) for t in np.linspace(a0, a1, 60)])
    p.line(ring(.725, .44, 2 * np.pi - .44), .0075, .0016, gold); p.line(ring(-.005, 1.0, 2 * np.pi - 1.0), .012, .0018, gold); p.line(ring(.10, .75, 2 * np.pi - .75), .0022, -.0010); return p
def wing(b, gold, bronze, steel, sx):
    "raised falcon wing: curved leading edge and two rows of feathers"
    u = b.hs; root = b.h(sx * .455, .05, .575); out = []; tilt = np.radians(14); e1 = unit(A(sx * .16, 1, 0)); e2 = unit(A(sx * np.sin(tilt), .05, np.cos(tilt))); n = unit(np.cross(e1, e2)); n = n * (1 if n[0] * sx > 0 else -1); W = lambda x, y, o=0.: root + (e1 * x * .92 + e2 * y * .80 + n * o) * u
    arm = catmull(A([.01, -.02, 0], [-.075, .20, 0], [-.055, .47, 0], [.075, .74, 0], [.27, .985, 0]), 60)[:, :2]
    out.append(hard.bar([W(*arm[i]) for i in (0, 14, 30, 45, 59)], A(.050, .062, .056, .040, .008) * u, 'head', f'wingarm{sx}', n=6, k=6, flat=1.15, up=n, mat=gold, hi_n=20))
    # (place on the arm, direction deg from back(0) to up(90), length, half width)
    big = [(.97, 66, .20, .034), (.86, 58, .33, .046), (.74, 48, .42, .050), (.61, 38, .45, .052), (.48, 27, .43, .052), (.35, 15, .38, .050), (.22, 2, .31, .047), (.10, -12, .23, .042)]
    for i, (t, a, L, w) in enumerate([(t, a, L * 1.18, w) for t, a, L, w in big]):
        p0 = arm[int(t * 59)]; a0 = np.radians(a); d = A(np.cos(a0), np.sin(a0)); pu = np.cross(n, e1 * d[0] + e2 * d[1]); bend = A(-d[1], d[0]) * .07 * L / .4; q = [W(*(p0 + d * L * s + bend * s * s), .010 - .010 * i * .0 + .012 * (i % 2)) for s in (0, .4, .8, 1.)]; p = hard.bar(q, A(.75, 1, .86, .10) * w * 1.12 * u, 'head', f'feather{sx}{i}', n=4, k=3, flat=.24, up=pu, mat=bronze if i % 2 else gold, hi_n=16); C = catmull(np.array(q), 24); p.line(C + n * .002, .0032, .0010)
        for j in range(3, 21, 2): s_ = np.cross(n, unit(C[min(j + 1, 23)] - C[j - 1])); [p.line([C[j], C[max(j - 2, 0)] * 0 + C[min(j + 2, 23)] + s_ * k * w * u * 1.1], .0016, -.0007) for k in (1, -1)]
        out.append(p)
    for i, (t, a, L, w) in enumerate([(.84, 62, .19, .040), (.66, 48, .22, .044), (.47, 34, .22, .044), (.28, 18, .19, .042)]):
        p0 = arm[int(t * 59)]; a0 = np.radians(a); d = A(np.cos(a0), np.sin(a0)); pu = np.cross(n, e1 * d[0] + e2 * d[1]); q = [W(*(p0 + d * L * s), .042) for s in (0, .5, .85, 1.)]; out.append(hard.bar(q, A(.8, 1, .8, .10) * w * u, 'head', f'covert{sx}{i}', n=4, k=2, flat=.30, up=pu, mat=gold, hi_n=14))
    return out

# ================================================================ sword
def longsword(b, steel, gold, grip, gem, S='R'):
    k_ = b.H / 1.8; g0 = .058 * k_ * b.p['hand']; k = dict(bind='prop.' + S, held=True); L = 1.00 * k_; w = .041 * k_; L2 = .245 * k_
    bl = hard.blade(L, [w * 1.0, w * .97, w * .90, w * .80, w * .72], name='blade', thick=.017 * k_, mat=steel, tip=.17 * k_, n=9, dens=1.35, fuller=.30, **k)
    zz = np.linspace(.0, .40 * L, 30)
    for s in (1, -1):
        bl.line(np.c_[zz * 0, zz * 0 + s * .008, zz], .011 * k_, .0012, gold, taper=False); [bl.line([(-.0075 * k_, s * .009, z), (.0075 * k_, s * .009, z + .013 * k_ * (1 if i % 2 else -1))], .0032, .0010, gold) for i, z in enumerate(np.linspace(.43, .62, 6) * L)]
        for e in (1, -1): bl.line(np.c_[e * w * np.linspace(.60, .44, 20), np.full(20, s * .006), np.linspace(.02, .84, 20) * L], .0022, -.0008)
    bl.xf(t=(0, 0, g0 + .022 * k_)); P = [bl]
    # grip for two hands, wire bound, ring in the middle
    gr = hard.bar([(0, 0, -L2), (0, 0, -L2 * .45), (0, 0, 0), (0, 0, g0)], A(.0135, .0168, .0172, .0155) * k_, name='grip', n=8, k=4, mat=grip, flat=1.12, up=Y, **k)
    for i in range(20): z0 = -L2 + (L2 + g0) * i / 20; gr.line([(np.cos(t) * .021 * k_, np.sin(t) * .019 * k_, z0 + t / 6.283 * (L2 + g0) / 20) for t in np.linspace(0, 6.283, 14)], .0026, .0010 if i % 2 else -.0014, gold if i % 5 == 0 else None)
    P.append(gr); P.append(am.lathe([(.016 * k_, -.008), (.0225 * k_, -.004), (.0225 * k_, .004), (.016 * k_, .008)], name='gripring', n=10, c=(0, 0, -.088 * k_), mat=gold, **k))
    # guard: swept quillons with drop ends, two hooks along the blade, lozenge boss
    q = lambda *a: np.array(a) * k_
    for s in (1, -1):
        P.append(hard.bar([q(0, 0, g0 / k_ + .008), q(.052 * s, 0, g0 / k_ + .016), q(.108 * s, 0, g0 / k_ + .004), q(.150 * s, 0, g0 / k_ + .020)], A(.0165, .0125, .0098, .0130) * k_, name=f'quillon{s}', n=7, k=5, flat=1.0, up=Y, mat=gold, **k)); P.append(am.lathe([(.002, -.020 * k_), (.0135 * k_, -.010 * k_), (.0175 * k_, .002 * k_), (.0105 * k_, .013 * k_), (.001, .019 * k_)], name=f'knob{s}', n=8, c=q(.157 * s, 0, g0 / k_ + .022), axis=unit(A(s, 0, .3)), mat=gold, **k))
        P.append(hard.bar([q(.074 * s, 0, g0 / k_ + .012), q(.066 * s, 0, g0 / k_ + .046), q(.040 * s, 0, g0 / k_ + .074), q(.050 * s, 0, g0 / k_ + .112)], A(.0095, .0085, .0075, .0010) * k_, name=f'hook{s}', n=6, k=5, flat=.9, up=Y, mat=gold, **k))
    warp = lambda q_: np.c_[q_[:, 0], -q_[:, 2], q_[:, 1] + g0 + .018 * k_]; P.append(hard.slab(np.array([(0, .098), (.017, .046), (.036, .010), (.020, -.020), (0, -.040), (-.020, -.020), (-.036, .010), (-.017, .046)]) * k_, name='boss', thick=.050 * k_, bevel=.030 * k_, edge=.004, warp=warp, mat=gold, lo_step=.06, lo_inner=.1, **k))
    for s in (1, -1): P.append(am.crystal(A(0, s * .022 * k_, g0 + .026 * k_), Z, .019 * k_, .011 * k_, gem, name=f'gem{s}', bind='prop.' + S)); P[-1].held = True
    P.append(am.lathe([(.013 * k_, .010 * k_), (.021 * k_, .002 * k_), (.031 * k_, -.018 * k_), (.024 * k_, -.036 * k_), (.010 * k_, -.045 * k_), (.007 * k_, -.054 * k_)][::-1], name='pommel', n=10, c=(0, 0, -L2), mat=gold, **k))
    return ar.in_hand(b, S, P)

# ================================================================ shoulders and feet
def spaulder(b, S, steel, gold):
    "domed cap with a raised guard against the neck and three broad pointed lames that step down the arm"
    H = b.H; sx = ar.side(S); L, d, fr, ou = b.limb('shoulder.' + S, 'elbow.' + S); pole = unit(A(.52 * sx, .02, .84)); ex = unit(A(sx, 0, 0) - pole * pole[0] * sx); ex = unit(ex); ey = FRONT; F = np.stack([ex, ey, pole], 1); c0 = b.J['shoulder.' + S] - pole * .006 * H - ex * .004 * H; out = []
    r = A(.066, .066, .058) * H
    def cap(q, v):
        az = q * 2 * np.pi; e = (1 + np.cos(az)) / 2; pb = np.radians(4 + (70 + 12 * e - 4) * v); D = np.stack([np.sin(pb) * np.cos(az), np.sin(pb) * np.sin(az), np.cos(pb)], -1); near = np.exp(-((az - np.pi) / .80) ** 2)
        k = .012 * sstep(.70, 1, v) * (1 - near) + .034 * sstep(.62, 1, v) ** 1.3 * near + .007 * np.exp(-(np.minimum(az, 2 * np.pi - az) / .13) ** 2) * np.sin(np.pi * v) ** .6 + .0035 * sstep(.44, .47, v); p = D * r + D * k[..., None]; p[..., 2] = p[..., 2] + .024 * near * sstep(.6, 1, v); return c0 + p @ F.T
    q = hard.plate(cap, {'clav.' + S: .5, 'arm.' + S: .5}, 'pauldron.' + S, nu=16, nv=6, closed=True, thick=.008, lip=.020, mat=steel, dens=1.25, out=lambda G: G - c0); q.trim(.010, .0030, gold); q.trim(.0018, -.0010, at=.016, line=False); q.line([cap(np.array(a), np.array(.43)) for a in np.linspace(0, 1, 70)], .0035, .0012, gold); out.append(q)
    for i in range(3):
        ci = c0 + d * (.026 + .031 * i) * H + ex * (.004 - .003 * i) * H; ri = r * (1.02 - .055 * i); a1 = np.radians(122 - 12 * i)
        def lame(q, v, ci=ci, ri=ri, a1=a1):
            az = (2 * q - 1) * a1; pt = np.exp(-(np.abs(az) / .42) ** 1.5); pb = np.radians(44 + (40 + 11 * pt - 6 * (az / a1) ** 2) * v); D = np.stack([np.sin(pb) * np.cos(az), np.sin(pb) * np.sin(az), np.cos(pb)], -1); k = -.004 + .013 * v ** 2.2 + .005 * np.exp(-(az / .12) ** 2) * v; return ci + (D * ri + D * k[..., None]) @ F.T
        q = hard.plate(lame, {'arm.' + S: .70 + .1 * i, 'clav.' + S: .30 - .1 * i}, f'lame{i}.{S}', nu=12, nv=2, thick=.006, lip=.010, mat=steel, dens=1.15, out=lambda G, ci=ci: G - ci); q.trim(.0085, .0026, gold); out.append(q)
    return out
def cop2(*a, **k):
    "kit cop with a full inner side: it stands off the joint and is seen from behind"
    q = ar.plate; ar.plate = lambda *x, **y: q(*x, double=True, **y)
    try: return ar.cop(*a, **k)
    finally: ar.plate = q
def sabaton(b, S, p, gold):
    "engraves the lames of the foot armour into the boot"
    H = b.H; an = b.J['ankle.' + S]; sx = ar.side(S); t = unit(A(.22 * sx, -1, 0)); o = np.cross(t, Z); a = H * b.p['foot']; V = p.hi.V; q_ = V - [an[0], an[1], 0]; x_ = q_ @ t / a; k = sstep(.070, .150, x_); w_ = q_ @ o; p.hi.V = V - np.outer(w_ * k * .42, o) - Z * (V[:, 2] * k * .34)[:, None]; p.hi._N = None; T = cKDTree(p.hi.V)
    for i, x in enumerate((.018, .038, .057, .075, .093)):
        P = np.array([[an[0], an[1], 0] + t * (x - .012 * np.sin(q)) * a + o * .034 * np.cos(q) * a + Z * (.012 + .040 * np.sin(q)) * a for q in np.linspace(.0, np.pi, 40)]); P = p.hi.V[T.query(P)[1]]; p.line(P, .0040, -.0022, soft=.4); P2 = P + t * -.0045; p.line(P2, .0035, .0014, gold if i in (0, 4) else None)

# ================================================================ weights
def skirt_w(r, V, H):
    t = .92 * sstep(.560 * H, .47 * H, V[:, 2]); s = sstep(-.09, .09, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}
def drape(r, n, H, mid=.45, side=.84):
    "long cloth in front of the legs: the borders follow thigh and shin, the middle half follows and half swings; smooth across, so that no pocket opens below the belt"
    def w(V):
        k = 1 - (mid + (side - mid) * sstep(.02, .15, np.abs(V[:, 0]))) * sstep(.56 * H, .43 * H, V[:, 2]); d = {q: v * k for q, v in r.chain_weights(V, n, root_len=.05).items()}; low = .45 * sstep(.32 * H, .18 * H, V[:, 2]); l = sstep(-.11, .11, V[:, 0])
        for S, m in (('L', l), ('R', 1 - l)): d['thigh.' + S] = (1 - k) * m * (1 - low); d['shin.' + S] = (1 - k) * m * low
        return d
    return w

# ================================================================ figure
def make(draft=False):
    b = Body(1.90, 'female', sh=.122, arm=1.02, leg=1.12, wa=.64, ch=.98, hip=1.04, hd=1.08, nk=.92, hand=1.18, foot=1.02, legsp=2.5, face=dict(jaw=.85, brow=.50, scowl=.25, nose=.70, cheek=1.10, chin=.90, eye=1., lips=.80, soft=1., width=1.16))
    c = Character('HE_Captain', b, draft=draft, tex=2048); r = c.rig; H = b.H; J = b.J; k_ = H / 1.8
    steel = c.mat(plate_steel); steel2 = c.mat(plate_steel, col='#666D78', rough=.36); leg = c.mat(plate_steel, col='#B4BAC4', sheen=.4, metal=.72, rough=.34); gold = c.mat('gold', col='#B4873C', rough=.33, dirt=.9, wear=.55, dent=.2, scr=.3, light=(.95, .80, .50)); bronze = c.mat('gold', col='#94682E', rough=.40, dirt=1., wear=.5, light=(.90, .72, .42)); mail = c.mat('mail', col='#5E636B', size=.0165, dark='#2B2D33', rust=0); suit = c.mat('leather', col='#34323A', light='#5F5C64'); lea = c.mat('leather', col='#3B2A20'); team = c.mat('cloth', team=1, wear=.35, dirt=.38); dark = c.mat('leather', col='#1C1A1C'); thread = c.mat('gold', col='#B88F45', rough=.55, metal=.45, wear=.3, scr=0, dent=0, light=(.92, .78, .48)); blade = c.mat(plate_steel, col='#B2B9C3', rough=.22, sheen=.2); gem = c.mat('crystal', col='#3E7FD0', glow=.35)
    skin = c.mat(face_paint(b)); eye = c.mat('eye', iris='#6F93AE', white='#C9C0B4', centers=[b.h(s * .113, -.316, .487) for s in (1, -1)], size=.66); c.alias = {250: eye, 251: skin, 252: skin}
    scroll, crest, band, tabo, star, fal = orn_scroll(), orn_crest(), orn_band(), orn_tab(), orn_star(), em.falcon()
    # ---- body below the armour
    f = b.sculpt(h=.0065, head=False, hands=None, skin=1, neck=False); m = f.mesh(); m.at['mat'] = np.where((m.V[:, 2] > .50 * H) & (np.abs(m.V[:, 0]) < J['shoulder.L'][0] * .9), mail, suit); b.limb_uv(m); c.add(Part('body', m, 'skin', tris=1300, dens=1.25, keep='cull'))
    # ---- head
    g = Field(b.h(-.55, -.62, -.52), b.h(.55, .60, 1.08), .0032 if draft else .0024); g.mir = True; b._head(g, skin); b._neck(g, skin); u = b.hs
    g.ell(b.h(0, -.436, .340), A(.034, .032, .020) * u, k=.016 * u, mat=skin, mir=False); g.ell(b.h(.034, -.402, .338), A(.017, .030, .020) * u, k=.012 * u, mat=skin)      # tip and wings of the nose
    g.ell(b.h(0, -.285, .215), A(.150, .095, .105) * u, k=.06 * u, mat=skin, mir=False)                                                      # broader jaws behind the lips
    g.muscle([b.h(.050, -.364, .488), b.h(.088, -.390, .512), b.h(.132, -.386, .515), b.h(.185, -.328, .494)], A(.006, .0125, .0130, .008) * u, k=.006 * u, mat=skin); g.muscle([b.h(.053, -.362, .468), b.h(.092, -.384, .4585), b.h(.132, -.379, .458), b.h(.180, -.328, .478)], A(.006, .0110, .0110, .007) * u, k=.006 * u, mat=skin); hm = g.mesh(); hm.set(uv=np.c_[hm.V[:, 0], hm.V[:, 2]])
    p = Part('head', hm, lambda V: (lambda k: {'head': k, 'neck': (1 - k) * .7, 'chest': (1 - k) * .3})(sstep(b.h(0, 0, -.22)[2], b.h(0, 0, .02)[2], V[:, 2])), tris=2500, dens=1.0, keep='cull')
    p.weight = lambda V: 1 + 2.2 * (V[:, 1] < b.h(0, -.26, 0)[1]) * (V[:, 2] > b.h(0, 0, .0)[2]); p.crop(lambda q: (q[:, 2] > b.h(0, 0, .80)[2]) | (q[:, 1] > b.h(0, .14, 0)[1]) & (q[:, 2] > b.h(0, 0, .30)[2])); p.zones = [(lambda q: q[:, 1] < b.h(0, -.12, 0)[1], 2.9)]; c.add(p)
    c.add(helmet(b, steel, gold, dark, scroll, band)); [c.add(wing(b, gold, bronze, steel, s)) for s in (1, -1)]
    # ---- simulated bones
    r.chain('tabF', 'hips', [(0, -.125, .565 * H), (0, -.165, .46 * H), (0, -.185, .345 * H), (0, -.195, .225 * H), (0, -.195, .12 * H)], stiff=.32)
    r.chain('cape', 'chest', [b.T(0, .080, .805), b.T(0, .125, .66), A(0, .27, .47 * H), A(0, .33, .28 * H), A(0, .37, .09 * H)], stiff=.36, collide=False)
    # ---- skirt below the hip plates
    tw_ = drape(r, 'tabF', H)
    def sk(V):      # behind the tabard the skirt moves exactly like the tabard, so it never comes through
        g = sstep(.19, .13, np.abs(V[:, 0])) * sstep(.02, -.05, V[:, 1]); d = {q: v * (1 - g) for q, v in skirt_w(r, V, H).items()}
        for q, v in tw_(V).items(): d[q] = d.get(q, 0) + v * g
        return d
    c.add(cl.ring_skirt(b, sk, .575, .405, off=(.010, .034), n_folds=11, depth=.011, mat=team, nu=22, nv=4, name='skirt', dens=.8)).trim(.012, .0016, gold)
    # ---- cuirass: globose breastplate, lower plate with a pointed top, two waist lames
    W = {'relax': 6}; chest_w = lambda V: (lambda k: {'chest': k, 'spine': 1 - k})(sstep(b.T(0, 0, .61)[2], b.T(0, 0, .70)[2], V[:, 2]))
    br = c.add(ar.breastplate(b, steel, trim=gold, z=(.838, .615), off=.019, keel=.010, waist=.0, nu=22, nv=9, thick=.008, add=lambda q, v: .008 * np.sin(np.pi * np.clip(v, 0, 1)) ** 2 * np.exp(-((q - .5) / .16) ** 2) - .026 * sstep(.45, 1., v)))
    br.emblem(crest, b.T(0, -.11, .738), X, Z, .062 * k_, h=.0014, mat=gold, n=FRONT, depth=2., wear=.05)
    for s in (1, -1): br.emblem(scroll, b.T(s * .060, -.10, .752), X * s, Z, .056 * k_, h=.0011, mat=gold, n=unit(A(s * .45, -1, .15)), depth=1.6, wear=.05)
    ax, bx = b.T(0, .004, .712), b.T(0, .004, .585); Wp = hard.Wrap(b.f, ax, bx, off=.030, relax=4, add=lambda q, v: .009 * np.exp(-((q - .5) / .045) ** 2) + .020 * v ** 4 - .034 * sstep(.0, .72, v)); top = lambda q: .34 - .34 * np.exp(-(np.abs(q - .5) / .075) ** 1.4) + .10 * np.cos((q - .5) * 4 * np.pi) * .5
    pl = c.add(hard.plate(hard.edgecurve(Wp, lo=top), chest_w, 'plackart', nu=24, nv=4, closed=True, thick=.007, mat=steel)); pl.trim(.009, .0026, gold); pl.trim(.0018, -.0010, at=.0145, line=False); pl.emblem(crest, b.T(0, -.11, .632), X, Z, .044 * k_, h=.0013, mat=gold, n=FRONT, depth=3., wear=.05)
    hipw = {'hips': .6, 'spine': .4}
    for i, (z0, z1, o) in ((1, (.582, .550, .018)),): Wf = hard.Wrap(b.f, b.T(0, .004, z0), b.T(0, .004, z1), off=o, relax=6, first=False, rmax=.30, add=lambda q, v: .007 * v); q = c.add(hard.plate(Wf, hipw, f'fauld{i}', nu=20, nv=1, closed=True, thick=.005, mat=steel2)); q.trim(.006, .002, gold)
    # ---- belt with round clasps
    bl = c.add(ar.belt(b, lea, z=.565, w=.050, off=.026, tilt=.0))[0]; bl.trim(.0045, .0014, gold, at=.002)
    for a in np.radians([-150, -112, -74, -38, 38, 74, 112, 150]):
        q0 = np.asarray(bl.S(np.array(.5 + a / (2 * np.pi)), np.array(.5))); d = unit((q0 - b.T(0, .004, .565)) * [1, 1, 0]); front = abs(abs(np.degrees(a)) - 38) < 1; R0 = (.034 if front else .021) * k_
        q = am.lathe([(R0, -.004), (R0, .006), (R0 * .82, .0095), (R0 * .74, .007), (R0 * .30, .0105), (.001, .0135)], hipw, 'clasp', n=12 if front else 8, axis=d, c=q0, mat=gold); y = unit(Z); q.emblem(star, q0 + d * .008, np.cross(y, d), y, R0 * .70, h=.0010, mat=steel, n=d, depth=1., wear=.05); c.add(q)
    bc = c.add(hard.slab(hard.smooth_poly(np.array([(0, .040), (.036, .024), (.044, 0), (.036, -.024), (0, -.048), (-.036, -.024), (-.044, 0), (-.036, .024)]) * k_, 3, (0, 4)), hipw, name='buckle', thick=.016, bevel=.008, edge=.003, mat=gold, lo_step=.03, lo_inner=.05, warp=lambda q: np.c_[q[:, 0], bl.S(np.array(.5), np.array(.5))[1] - .003 - q[:, 2] + 2.2 * q[:, 0] ** 2, q[:, 1] + .565 * H])); bc.emblem(fal, A(0, bc.hi.V[:, 1].min(), .566 * H), X, Z, .034 * k_, h=.0014, mat=blade, n=FRONT, depth=2., wear=.05)
    # ---- tabard
    D = lambda t: unit(A(np.sin(t), -np.cos(t), 0)); tt = np.linspace(-.72, .72, 9); tops = [b.f.rays(A([0, 0, .57 * H]), D(t)[None], 0, .4, first=False)[0] * D(t) + A(0, 0, .568 * H) + D(t) * .034 for t in tt]; tops = [q * [1, 1, 1] + A(0, -.012 * (1 - abs(t)), 0) for q, t in zip(tops, tt)]
    tb = c.add(cl.panel(tops, [unit(D(t) * .13 - Z) for t in tt], drape(r, 'tabF', H), L=.365 * H, name='tabard', nu=10, nv=10, n_folds=2.2, depth=.010, flare=.10, point=.20, mat=team, out=[unit(D(t) + FRONT) for t in tt], seed=5, bulge=.012, thick=.006, dens=1.25)); tb.trim(.016, .0022, thread); tb.trim(.0030, .0012, thread, at=.0235, line=False)
    cc, x, y, n = frame_at(tb.S, .5, .75, FRONT); tb.emblem(tabo, cc, X, y, .150 * k_, h=.0014, mat=thread, n=FRONT, depth=2., wear=.2); cc, x, y, n = frame_at(tb.S, .5, .33, FRONT); tb.emblem(fal, cc, X, y, .088 * k_, h=.0016, mat=thread, n=FRONT, depth=2., wear=.2)
    # ---- cape
    xs = np.linspace(-1, 1, 11); ctop = [b.T(x * .118, .106 - .046 * abs(x) ** 2.4, .838 + .004 * (1 - abs(x))) for x in xs]
    cp = c.add(cl.panel(ctop, unit(A(0, .23, -1)), lambda V: r.chain_weights(V, 'cape', .06), L=.735 * H, name='cape', nu=16, nv=15, n_folds=4.5, depth=.026, flare=.55, seed=2, out=Y, mat=team, thick=.010, start=-.1, dens=.95)); cp.trim(.020, .0022, thread)
    ct = catmull(np.array(ctop), 65)
    def mantle(q, v):
        q, v = np.broadcast_arrays(np.asarray(q, float), np.asarray(v, float)); a = np.radians(180 - 82 * (2 * q - 1)); R0 = .060 * H; p0 = np.stack([np.sin(a) * R0 * 1.05, -np.cos(a) * R0 * .95 + .010 * H, np.full(a.shape, .866 * H)], -1); p1 = np.stack([np.interp(q, np.linspace(0, 1, 65), ct[:, i]) for i in range(3)], -1) * [1.04, 1, 1] + A(0, .036, -.040); return p0 + (p1 - p0) * v[..., None] + (Z * .024 + Y * .018) * (np.sin(np.pi * v) * (1 + .25 * np.sin(q * 25 + 2)))[..., None] + Z * (.004 * np.sin(q * 38) * v)[..., None]
    c.add(hard.plate(mantle, {'chest': .85, 'neck': .15}, 'mantle', nu=12, nv=3, thick=.007, mat=team, out=unit(A(0, 1, 1.2)))).trim(.007, .0018, thread)
    cc, x, y, n = frame_at(cp.S, .5, .40, Y); cp.emblem(fal, cc, x, y, .172 * k_, h=.0018, mat=thread, n=n, depth=.5, wear=.2)
    for q in (.13, .315, .5, .685, .87): cc, x, y, n = frame_at(cp.S, q, .90, Y, .05); cp.emblem(band, cc, x, y, .118 * k_, h=.0014, mat=thread, n=n, depth=2., wear=.2)
    # ---- collar: steel gorget and a standing cloth collar, open at the throat
    def neck(z0, z1, r0, r1, op, dip=.0):
        def S(q, v): t = np.radians(op) + (2 * np.pi - 2 * np.radians(op)) * q; R_ = (r0 + (r1 - r0) * v ** 1.4) * H; fr = np.clip(np.cos(t), 0, 1); z = (z0 + (z1 - z0) * v) * H - dip * H * v * fr ** 2 + .006 * H * (1 - v) * (1 - fr); return np.stack([np.sin(t) * R_ * (1 + .10 * v), -np.cos(t) * R_ * .92 + .010 * H, z], -1)
        return S
    q = c.add(hard.plate(neck(.878, .838, .062, .052, 24), {'chest': .6, 'neck': .4}, 'collar', nu=16, nv=3, thick=.007, double=True, mat=team, out=lambda G: (G - b.T(0, .01, .85)) * [1, 1, 0])); q.trim(.008, .002, thread)
    Wg = hard.Wrap(b.f, b.T(0, .006, .860), b.T(0, .006, .778), off=lambda q, v: .030 + .008 * v, relax=6, rmax=.20, first=True); Wg.r = np.minimum(Wg.r, .072 * H); gd = lambda q: .34 + .66 * np.exp(-(np.abs(q - .5) / .11) ** 1.5); go = c.add(hard.plate(hard.edgecurve(Wg, hi=gd), {'chest': .9, 'neck': .1}, 'gorget', nu=20, nv=4, closed=True, thick=.006, mat=steel)); go.trim(.008, .0024, gold)
    # ---- arms
    for S in 'LR':
        sx = ar.side(S); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        ps = c.add(spaulder(b, S, steel, gold)); cap = ps[0]
        for dd, s_ in ((A(sx * .45, -.80, .62), .082), (A(sx * .45, .80, .62), .082)): cc, x, y, n = spot(cap, dd, A(-sx * .6, 0, 1)); cap.emblem(scroll, cc, x, y, s_ * k_, h=.0013, mat=gold, n=n, depth=1., wear=.05)
        for i in (1, 2): cc, x, y, n = spot(ps[i], A(sx * .7, -.75, .1)); ps[i].emblem(band, cc, x, y, .075 * k_, h=.0010, mat=gold, n=n, depth=1., wear=.05)
        rc = b.T(sx * .083, -.080, .806); rn = unit(A(sx * .30, -1, .25)); R0 = .039 * k_; q = am.lathe([(R0 * .9, -.010), (R0, .000), (R0, .006), (R0 * .84, .011), (R0 * .74, .008), (R0 * .32, .011), (R0 * .22, .017), (.001, .019)], {'chest': .55, 'clav.' + S: .45}, 'rondel.' + S, n=14, axis=rn, c=rc, mat=gold); y = unit(Z - rn * rn[2]); q.emblem(star, rc + rn * .01, np.cross(y, rn), y, R0 * .70, h=.001, mat=steel, n=rn, depth=1., wear=.05); c.add(q)
        c.add(ar.limb_plate(b, 'shoulder.' + S, 'elbow.' + S, 'arm.' + S, steel2, v=(.40, .90), off=.008, nu=9, nv=2, trim=gold, trimw=.006, name='rerebrace.' + S))
        cb = c.add(cop2(b, 'elbow', S, steel, gold, wing=0, off=.001, r=.030, point=.012, nu=12))
        va = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.22, .80), off=.010, ridge=.006, flare=(.005, .0), front=ou, trim=gold, nu=11, nv=3, point=.02, name='vambrace.' + S)); cc, x, y, n = frame_at(va.W, .5, .42, ou); va.emblem(scroll, cc, x, y, .046 * k_, h=.0010, mat=gold, n=n, depth=1., wear=.05)
        cu = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.70, 1.04), off=.013, flare=(.012, .004), front=ou, trim=gold, nu=11, nv=2, name='cuff.' + S)); cu.trim(.004, .0016, gold, at=.022)
        c.add(ar.glove(b, S, steel2, plate_mat=steel, tris=560, h=.0024))
        # ---- legs
        bo = c.add(ar.boot(b, S, leg, dark, top=.07, tris=620, cuff=0, pointy=.35, h=.0036)); sabaton(b, S, bo, gold)
        kn = c.add(cop2(b, 'knee', S, leg, gold, wing=.018, r=.040, point=.020, squash=.72, nu=12))
        gr = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, leg, v=(.10, .96), off=.009, ridge=.012, flare=(.010, .010), trim=gold, point=.045, nu=11, nv=5, name='greave.' + S)); gr.trim(.0030, .0013, gold, at=.020); cc, x, y, n = frame_at(gr.W, .5, .30, FRONT); gr.emblem(crest, cc, x, y, .046 * k_, h=.0010, mat=gold, n=n, depth=1.5, wear=.05)
        cs = c.add(ar.limb_plate(b, 'thigh.' + S, 'knee.' + S, 'thigh.' + S, leg, v=(.26, .93), th=(-165, 165), off=.012, ridge=.009, flare=(.006, .010), trim=gold, point=.050, nu=12, nv=4, name='cuisse.' + S)); cs.trim(.0030, .0013, gold, at=.020); cc, x, y, n = frame_at(cs.W, .5, .64, FRONT); cs.emblem(crest, cc, x, y, .058 * k_, h=.0011, mat=gold, n=n, depth=1.5, wear=.05)
        # ---- hip plates: one broad shield shaped plate over a narrow one
        cx = J['hips'][1]; tw = lambda V, S=S: (lambda t: {'hips': 1 - t, 'thigh.' + S: t})(.78 * sstep(.555 * H, .45 * H, V[:, 2]))
        for i, (z0, z1, th, o0, o1) in ((1, (.556, .405, (22, 122), .030, .066)),):
            Wt = hard.Wrap(b.f, A(0, cx, z0 * H), A(0, cx + .001, z1 * H), th=th if sx > 0 else (-th[1], -th[0]), off=0, relax=7, first=False, rmax=.34); Wt.r = np.maximum.accumulate(Wt.r, 1)
            St = hard.edgecurve(lambda q, v, W=Wt, o0=o0, o1=o1: W(q, v, extra=o0 + (o1 - o0) * v + .010 * np.exp(-((q - .5) / .09) ** 2)), hi=(lambda q: 1 - .10 * np.abs(2 * q - 1) ** 2) if i == 0 else (lambda q: 1 - .52 * np.abs(2 * q - 1) ** 2.6))
            q = c.add(hard.plate(St, tw, f'tasset{i}.{S}', nu=9, nv=1 if i == 0 else 4, thick=.007, lip=.010, mat=steel)); q.trim(.009, .0026, gold); q.trim(.0018, -.0010, at=.015, line=False)
            if i: cc, x, y, n = frame_at(St, .5, .52, A(sx, -.3, 0)); q.emblem(scroll, cc, x * sx, y, .070 * k_, h=.0012, mat=gold, n=n, depth=1.2, wear=.05)
    c.add(longsword(b, blade, gold, lea, gem))
    # ---- nothing pokes through
    c.tuck('body', ['cuirass', 'plackart', 'fauld*', 'gorget', 'cuisse*', 'greave*', 'vambrace*', 'rerebrace*', 'skirt'], .010, .05); c.tuck('boot*', 'greave*', .004); c.tuck('tabard', ['belt'], .003); c.tuck('fauld*', ['belt', 'plackart'], .004); c.tuck(['cuirass', 'gorget'], ['cape', 'mantle'], .006, .05); c.tuck('cape', 'mantle', .007, .06); c.tuck('skirt', 'tabard', .014, .05)
    return c, b

# ================================================================ clips
P_ = moves.put
moves.STANCE['captain'] = dict(moves.STANCE['twohand'], hips=(0, -.02, -.055), hipr=(3, 0, -24), spine=(2, 0, 3), chest=(2, 0, 6), footL=(.05, .19, 0), footR=(.09, -.20, 0), kneeL=(.22, 1), handR=(.02, .40, -.40), wdR=(.30, .22, .95), grip2=(-.27,), elR=(.9, -.4, -.5), elL=(.8, -.1, -.8), head=(-2, 0, 10))
moves.RUNPOSE['captain'] = (((.12, .34, -.46), (.02, .07, .04), (.40, .10, .92), (.05, .05, .03)), None)
def attack(st, D):
    "two-handed cut from the right shoulder to the low left: weight back, hold, step through, blade pulls the body round"
    return {0: st, .14 * D: P_(st, hips=(-.02, -.05, -.07), hipr=(1, 0, -34), spine=(-3, 0, -5), chest=(-5, 0, -8), handR=(.16, .24, .10), wdR=(.36, -.10, .93), elR=(.95, .0, .0), elL=(.7, .4, 0), head=(-1, 0, 20)),
      .24 * D: P_(st, hips=(-.03, -.10, -.08), hipr=(-6, -2, -46), spine=(-8, 0, -9), chest=(-12, 0, -15), handR=(.24, .06, .38), wdR=(.42, -.70, .58), elR=(.95, .05, .25), elL=(.6, .5, .2), footL=(.05, .20, .03), head=(0, 0, 32)),
      .31 * D: P_(st, hips=(-.03, -.09, -.06), hipr=(-8, -2, -50), spine=(-10, 0, -10), chest=(-15, 0, -18), handR=(.24, .00, .44), wdR=(.44, -.80, .42), elR=(.95, .1, .3), elL=(.6, .5, .3), footL=(.05, .30, .05), head=(2, 0, 36)),
      .40 * D: P_(st, hips=(.02, .16, -.16), hipr=(16, 0, 4), spine=(12, 0, 6), chest=(14, 0, 10), handR=(-.06, .84, -.10), wdR=(.04, .82, .62), elR=(.9, 0, -.2), elL=(.9, 0, -.4), footL=(.06, .40, 0), head=(-15, 0, -6)),
      .49 * D: P_(st, hips=(.05, .19, -.23), hipr=(22, 0, 26), spine=(15, 0, 9), chest=(17, 0, 18), handR=(-.34, .58, -.52), wdR=(-.74, .30, -.38), elR=(.9, .1, 0), elL=(.9, -.3, .1), footL=(.06, .40, 0), fpR=(16, 24), head=(-18, 0, -24)),
      .57 * D: P_(st, hips=(.05, .18, -.22), hipr=(21, 0, 30), spine=(14, 0, 10), chest=(16, 0, 20), handR=(-.40, .48, -.54), wdR=(-.86, .02, -.26), elR=(.9, .1, 0), elL=(.9, -.4, .1), footL=(.06, .40, 0), fpR=(18, 24), head=(-18, 0, -28)),
      .76 * D: P_(st, hips=(.02, .07, -.13), hipr=(11, 0, 2), spine=(7, 0, 4), chest=(8, 0, 8), handR=(-.12, .52, -.46), wdR=(-.30, .50, .60), footL=(.055, .27, .02), head=(-8, 0, 0)), D: st}
def rally(st, D):
    "commanding raise: short dip, sword up in one hand, the left arm sweeps out to the ranks"
    up = dict(hips=(0, .03, -.01), hipr=(-4, 0, -12), spine=(-6, 0, 2), chest=(-11, 0, 6), handR=(.22, .20, .84), wdR=(.06, .14, 1), elR=(.9, 0, .3), handL=(.48, .78, .08), wdL=(-.2, .3, .9), elL=(.7, -.3, -.6), second=(0,), head=(-10, 0, 0))
    return {0: st, .20 * D: P_(st, hips=(0, -.04, -.12), hipr=(9, 0, -26), chest=(12, 0, -6), handR=(.10, .34, -.52), wdR=(.30, .40, .80), handL=(.05, .42, -.45), second=(.3,), head=(8, 0, 10)), .40 * D: P_(st, **up), .50 * D: P_(st, **{**up, 'handR': (.21, .19, .88), 'chest': (-13, 0, 8)}), .72 * D: P_(st, **{**up, 'handL': (.36, .88, .14), 'hips': (0, .03, -.02)}), D: st}
def rise(st, D):
    "falcon storm: gathers low, both hands drive the sword to the sky, then the blade falls to point at the enemy"
    sky = dict(hips=(0, .05, .015), hipr=(-7, 0, -4), spine=(-9, 0, 0), chest=(-15, 0, 0), handR=(-.02, .24, .86), wdR=(.02, .04, 1), elR=(.95, .1, .2), elL=(.9, .1, .1), footL=(.08, .24, 0), footR=(.11, -.20, 0), head=(-20, 0, 0))
    return {0: st, .16 * D: P_(st, hips=(-.02, -.07, -.18), hipr=(16, 0, -36), spine=(10, 0, -6), chest=(12, 0, -10), handR=(.18, .28, -.62), wdR=(.62, -.35, -.30), elR=(.9, -.5, -.1), head=(4, 0, 26)), .24 * D: P_(st, hips=(-.02, -.08, -.21), hipr=(19, 0, -40), spine=(12, 0, -7), chest=(14, 0, -12), handR=(.20, .22, -.64), wdR=(.64, -.48, -.34), elR=(.9, -.5, -.1), head=(6, 0, 30)),
      .40 * D: P_(st, **sky), .47 * D: P_(st, **{**sky, 'handR': (-.02, .22, .90), 'chest': (-18, 0, 0), 'hips': (0, .05, .03)}), .64 * D: P_(st, **{**sky, 'chest': (-14, 0, 2)}), .78 * D: P_(st, hips=(.01, .15, -.14), hipr=(9, 0, -6), spine=(6, 0, 4), chest=(7, 0, 8), handR=(-.04, .80, .06), wdR=(-.02, 1, .50), elR=(.9, 0, -.3), elL=(.9, 0, -.4), footL=(.07, .36, 0), head=(-12, 0, -2)), .88 * D: P_(st, hips=(.01, .13, -.13), hipr=(8, 0, -8), spine=(5, 0, 4), chest=(6, 0, 8), handR=(-.04, .76, .03), wdR=(-.02, 1, .54), footL=(.07, .34, 0), head=(-10, 0, 0)), D: st}
def fall(n, ch):
    "dying: the sword drops flat beside her instead of standing in the air"
    if n == 'death': i = np.arange(len(ch['wdR'])) / 30; k = sstep(.50, .86, i)[:, None]; ch['wdR'] = ch['wdR'] * (1 - k) + A(.92, -.10, .38) * k; ch['handR'] = ch['handR'] * (1 - k) + A(.90, .02, -.12) * k
    return ch
moves.ATTACK['captain'] = attack; moves.CAST['rally'] = rally; moves.CAST['rise'] = rise
def clips(c): return moves.make(c, 'captain', walk=4.8, attack=1.0, cast='rally', ult='rise', cast_s=1.1, ult_s=1.6, custom=fall)
if __name__ == '__main__': kit_main(make, clips)
