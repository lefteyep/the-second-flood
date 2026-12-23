"""OR_Ogre: two-headed ogre.  The figure's right head is grim (iron helmet, beard), its left head roars (band helmet, big tusks, braid).
python tools/blender/units/OR_Ogre.py [--noanim|--final]      --body = naked sculpture only (fast check of anatomy)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.sdf import Field
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, hard, moves, mats as M
from kit.anim import track, Solver
from kit.main import kit_main
import kit.char as kchar

# the kit's unwrap can fold a chart over itself (its packer check only compares different charts): two places then share texels.  Folded faces get charts of their own.
_unwrap0 = kchar.unwrap
def _folds(T):
    "pairs of triangles (n, 3, 2) that overlap in uv (separating axes, slightly shrunk so that neighbours do not count)"
    T = T.mean(1, keepdims=True) + (T - T.mean(1, keepdims=True)) * .94; lo, hi = T.min(1), T.max(1); n = len(T)
    i, j = np.nonzero(np.triu(((lo[:, None] < hi[None]) & (hi[:, None] > lo[None])).all(-1), 1)); ok = np.ones(len(i), bool); E = np.roll(T, -1, 1) - T; ax = np.stack([-E[..., 1], E[..., 0]], -1)
    for s_ in (i, j):
        for k in range(3): a = ax[s_, k]; p, q = np.einsum('ijk,ik->ij', T[i], a), np.einsum('ijk,ik->ij', T[j], a); ok &= (p.min(1) < q.max(1)) & (q.min(1) < p.max(1))
    return i[ok], j[ok]
def _unwrap(m, smin=.02, zone=None, zdens=None, depth=0):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    r = _unwrap0(m, smin, zone, zdens); F, n = r.F, len(r.F); G = np.unique(np.round(r.V / 1e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()[F]; dz = np.ones(n) if zdens is None else np.asarray(zdens, float)[zone]
    uv = np.unique(np.c_[G.ravel(), np.round(r.UV.reshape(-1, 2) / 1e-6)].astype(np.int64), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3)
    def comps(ids, sel): e = np.sort(np.concatenate([ids[:, [0, 1]], ids[:, [1, 2]], ids[:, [2, 0]]]), 1); fi = np.tile(np.arange(n), 3); o = np.lexsort((e[:, 1], e[:, 0])); same = (e[o][1:] == e[o][:-1]).all(1); a, b = fi[o][:-1][same], fi[o][1:][same]; k = sel[a] & sel[b]; return connected_components(coo_matrix((np.ones(k.sum()), (a[k], b[k])), (n, n)), False)[1]
    lab = comps(uv, np.ones(n, bool)); area = r.area(); T_ = r.UV; bad = .5 * np.abs((T_[:, 1, 0] - T_[:, 0, 0]) * (T_[:, 2, 1] - T_[:, 0, 1]) - (T_[:, 1, 1] - T_[:, 0, 1]) * (T_[:, 2, 0] - T_[:, 0, 0])) < .04 * area * dz ** 2 * (depth < 4)      # collapsed faces have no texels at all
    for l in np.unique(lab):
        f = np.flatnonzero((lab == l) & ~bad); i, j = _folds(r.UV[f])
        while len(i): d = np.bincount(np.r_[i, j], minlength=len(f)) / (area[f] + area[f].mean() * .2); q = d.argmax(); bad[f[q]] = True; k = (i != q) & (j != q); i, j = i[k], j[k]
    if bad.any():
        kchar.log(f'unwrap: {bad.sum()} of {n} faces were folded or collapsed, new charts'); g = comps(G, bad); off = r.UV.max() + 5
        for l in np.unique(g[bad]):
            f = np.flatnonzero((g == l) & bad); u, ix = np.unique(F[f], return_inverse=True)
            if len(f) > 3 and depth < 3: q = _unwrap(Mesh(r.V[u], ix.reshape(-1, 3)), smin, depth=depth + 1).UV; 
            else:       # single triangles, laid flat one by one
                a = r.V[F[f]]; e1, e2 = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; L1 = np.linalg.norm(e1, axis=1) + 1e-9; x = (e1 * e2).sum(1) / L1; y = np.sqrt(np.maximum((e2 * e2).sum(1) - x * x, 1e-12)); q = np.zeros((len(f), 3, 2)); q[:, 1, 0] = L1; q[:, 2, 0] = x; q[:, 2, 1] = y; q[..., 0] += np.arange(len(f))[:, None] * 2.
            r.UV[f] = q * dz[f][:, None, None] + [off, 0]; off = r.UV.max() + 5
    return r
kchar.unwrap = _unwrap

HT = 2.9; DROP = .075          # body height unit; the whole trunk sits DROP * H lower than on a human: short heavy legs
GRIP = .056                    # radius of the club handle (m)

# ====================================================================== body
class HeadField(Field):
    "writes into another Field; every prim that is not marked central is repeated on the other side of THIS head (needed for tilted twin heads)"
    def __init__(s, f, c, R): s.__dict__ = f.__dict__.copy(); s._f = f; s._c = np.asarray(c, float); s._R = R @ np.diag([-1., 1., 1.]) @ R.T
    def op(s, fn, a, b, k=.01, mode='add', mat=None, mir=None):
        Field.op(s, fn, a, b, k, mode, mat, False)
        if mir is None:
            R, c = s._R, s._c; a, b = np.asarray(a, float), np.asarray(b, float); q = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[l][2]] for i in (0, 1) for j in (0, 1) for l in (0, 1)]); q = (q - c) @ R.T + c; Rf, cf = R.astype(np.float32), c.astype(np.float32)
            Field.op(s, lambda P: fn((P - cf) @ Rf + cf), q.min(0), q.max(0), k, mode, mat, False)      # R is a reflection: symmetric, its own inverse
        return s

class Ogre(Body):
    def __init__(s):
        super().__init__(HT, 'ogre', sh=.196, ch=1.86, wa=2.22, hip=1.72, arm=2.22, leg=2.16, hd=1.30, hand=2.0, foot=1.95, nk=1.75, legsp=3.9, belly=1., hu=15, al=1.06, aa=40, twin=dict(dx=.150, roll=9, yaw=11, scale=.98))
        for S in 'LR': s.J['thigh.' + S][2] -= DROP * HT; s.J['knee.' + S][2] -= .042 * HT; s.J['knee.' + S][1] -= .012 * HT
        (a, R0, c0, k0), (b, R1, c1, k1) = s.twin          # 0 = its left head: turned outward, thrown forward; 1 = its right head: chin down, looks ahead
        s.twin = [(a, R0 @ rot(Z, 7) @ rot(X, -5), c0 + A(0, -.030, .015), k0), (b, R1 @ rot(Z, 6) @ rot(X, 6), c1 + A(0, -.045, -.035), k1 * .99)]
    def _bend_table(s): super()._bend_table(); s._bzz = s._bzz - DROP
    def _torso(s, f, m, mu):
        T, H = s.T, s.H; TR = s.TR
        f.ell(T(0, .004, .715), (.158 * H, .108 * H, .112 * H), TR(.72), k=.05, mir=False, mat=m)            # barrel chest
        f.ell(T(0, -.022, .610), (.166 * H, .124 * H, .088 * H), TR(.61), k=.06, mir=False, mat=m)            # gut
        super()._torso(f, m, mu); kk = .034
        # heavy slabs of the chest with a sharp lower fold, rolls under them, love handles
        f.ell(T(.074, -.090, .760), (.080 * H, .038 * H, .052 * H), TR(.76) @ rot(Y, 14), k=kk, mat=m)
        f.muscle([T(.010, -.122, .742), T(.040, -.130, .716), T(.085, -.124, .706), T(.118, -.103, .714), T(.135, -.090, .726)], [.004, .010, .013, .010, .004], k=.040, mode='sub')
        for x, z, w, t in ((.044, .688, .050, .021), (.046, .648, .052, .021)): f.ell(T(x, -.116, z), (w * H, .024 * H, t * H), TR(.68) @ rot(Y, -8), k=.032, mat=m)       # two rows of belly slabs, split in the middle
        f.muscle([T(0, -.150, .775), T(0, -.150, .72), T(0, -.150, .64)], [.004, .009, .006], k=.045, mir=False, mode='sub')
        f.muscle([T(.105, -.085, .700), T(.125, -.060, .668)], [.030, .034], k=.05, mat=m)
        f.muscle([T(.135, -.02, .66), T(.150, .03, .64), T(.115, .075, .635)], [.030, .048, .026], k=.06, mat=m)
        f.muscle([T(.045, .100, .845), T(.105, .080, .835), T(.170, .030, .826)], [.10, .105, .060], k=.07, mat=m)      # hump of the trapezius: the club rests here
    def _foot_bare(s, f, m):
        H, J = s.H, s.J; a = s.p['foot']; an = J['ankle.L']; t = unit(A(.22, -1, 0)); o = np.cross(t, Z); o = o * np.sign(o[0]); g = lambda al, out, z: A(an[0], an[1], 0) + (t * al + o * out) * H * a + A(0, 0, z * H * a); k = dict(mat=m)
        f.cone(an + A(0, 0, .02 * H), g(.046, .001, .022), .0265 * H * a, .0200 * H * a, k=.05, flat=.95, up=Z, **k); f.ell(g(-.012, 0, .015), A(.022, .023, .019) * H * a, k=.06, **k); f.ell(g(.042, .001, .015), A(.0385, .045, .0185) * H * a, frame(Z, o), k=.04, **k)
        for x, l, r in ((-.0275, .083, .0150), (-.0085, .092, .0138), (.0105, .087, .0128), (.0275, .074, .0118)):
            f.muscle([g(.050, x * .82, .017), g(l - .018, x, .0215), g(l, x * 1.06, .0125)], [r * H * a * .9, r * H * a * 1.02, r * H * a * .82], k=.010, **k)
            f.muscle([g(l - .006, x * 1.05, .0185), g(l + .010, x * 1.10, .0165), g(l + .030, x * 1.13, .0030)], [r * H * a * .78, r * H * a * .72, .005], k=.003, mat=253)
        f.cut(A(0, 0, .002), -Z, k=.004)
    def hand(s, f, S, kind='grip', m=1, r=None, grow=0.): return super().hand(f, S, kind, m, r=r or (GRIP - .004 if kind == 'grip' else .040), grow=grow)
    def _head(s, f, m, **k):
        roar, sx = s._sx > 0, s._sx; s._sx = 1; s._roar = 1. if roar else 0.; s._o = s.J['crown']; super()._head(HeadField(f, s.J['crown'], s.Rhead), m, **k); s._sx = sx
    def _warrior(s, f, m, q, r, ell, mus, eye, lip, teeth, mouth, Md, orc, j, b, n, e, J5, so):
        "ogre face: low skull, brow like a shelf, flat broken nose, huge jaw.  s._roar = 1: jaw dropped, lips drawn back"
        g = s._roar; d = -.175 * g; h, u = s.h, s.hs                       # d = how far chin and lower lip go down
        ell((0, .03, .625), (.300, .375, .330), k=.05, **Md); ell((0, -.13, .42), (.285, .255, .33), k=.12, **Md); ell((0, .02, .30), (.27, .24, .22), k=.1, **Md)
        mus([(.275, .02, .37), (.262, -.09, .150 + d * .55), (.115, -.360 + .05 * g, .055 + d)], [.066, .088, .080], k=.07)                 # jaw
        ell((0, -.390 + .05 * g, .058 + d), (.135, .070, .078), k=.05, **Md); mus([(0, -.455 + .05 * g, .085 + d), (0, -.462 + .05 * g, .015 + d)], [.008, .004], k=.02, mode='sub', mat=None, **Md)
        ell((.245, -.11, .27 + d * .3), (.070, .125, .125), rot(X, -18), k=.05)                                                                 # chewing muscle
        ell((.200, -.262, .400 + .012 * g), (.088, .076, .052), rot(Y, 18), k=.06); mus([(.19, -.26, .410), (.285, -.11, .43), (.31, .02, .44)], [.034, .028, .02], k=.06)       # cheek bones
        ell((0, -.335, .275), (.165, .098, .080), k=.06, **Md); ell((0, -.300, .435), (.170, .125, .150), k=.08, **Md)
        ell((.122, -.440, .488), (.090, .082, .056), rot(Y, -10), k=.045, mode='sub', mat=None); ell((.27, -.27, .56), (.045, .10, .07), k=.05, mode='sub', mat=None)
        sc = .058; mus([(0, -.400, .560 - sc * .8), (.078, -.424, .575 - sc * .6), (.170, -.375, .604 + sc * .2), (.262, -.225, .585)], [.044, .056, .050, .032], k=.050); ell((0, -.27, .655), (.215, .115, .10), k=.10, **Md)
        mus([(.018, -.462, .620), (.014, -.470, .540)], [.007, .012], k=.012, mode='sub', mat=None)
        for z in (.665, .715): mus([(0, -.392, z), (.09, -.378, z + .010), (.17, -.330, z - .012)], [.006, .007, .003], k=.018, mode='sub', mat=None)      # forehead wrinkles
        f.ball(h(.116, -.330, .487), .064 * u, k=.001, mat=eye)
        mus([(.046, -.392, .470 - .010), (.085, -.414, .512 - sc * .28), (.128, -.412, .522), (.184, -.356, .496 + sc * .2)], [.012, .020, .021, .014], k=.012)
        mus([(.050, -.384, .466 + .008 * g), (.090, -.400, .448 + .010 * g), (.134, -.396, .446 + .010 * g), (.182, -.352, .474)], [.010, .0145, .0145, .010], k=.016); mus([(.055, -.40, .418), (.115, -.392, .398), (.180, -.33, .425)], [.004, .007, .004], k=.014, mode='sub', mat=None)
        # nose: wide, flat, crooked bridge
        mus([(0, -.392, .540), (.006, -.440, .455), (0, -.475, .375 + .012 * g)], [.040, .046, .056], k=.045, **Md); ell((0, -.487, .350 + .014 * g), (.066, .046, .042), k=.022, **Md); ell((.070, -.440, .336 + .016 * g), (.045, .050, .036), rot(Z, 20), k=.020); ell((.040, -.478, .312 + .014 * g), (.022, .024, .014), rot(Z, 18), k=.006, mode='sub', mat=None)
        for z in (.505, .475): mus([(0, -.455, z), (.045, -.432, z - .012)], [.006, .003], k=.012, mode='sub', mat=None)
        mus([(.100, -.432, .350), (.165, -.385, .275), (.190, -.335, .150 + d * .4)], [.007, .013, .006], k=.030, mode='sub', mat=None)
        if g:       # ---- roaring: a real cavity with teeth and tongue
            mus([(.165, -.330, .195), (.092, -.418, .268), (0, -.438, .272)], [.020, .027, .029], k=.020, mat=m); mus([(.165, -.330, .170), (.150, -.375, .085), (.080, -.410, .052 + d * .42), (0, -.422, .046 + d * .42)], [.018, .024, .030, .032], k=.022, mat=m)
            ell((0, -.400, .128), (.138, .185, .102), k=.016, mode='sub', mat=mouth, **Md); ell((0, -.345, .072), (.080, .110, .030), rot(X, -12), k=.012, mat=254, **Md)
            for x, z, l, w in ((.024, .214, .040, .0205), (.066, .210, .046, .0205), (.104, .192, .070, .0200)): y = -.405 + 1.9 * x * x; mus([(x, y, z + .02), (x, y - .006, z), (x * 1.02, y - .004, z - l)], [w, w, w * .35], k=.002, mat=teeth)
            for x, z, l in ((.022, .058, .032), (.060, .062, .036), (.094, .074, .034)): y = -.388 + 1.7 * x * x; mus([(x, y, z - .03), (x, y - .006, z - .005), (x, y, z + l)], [.0195, .0190, .008], k=.002, mat=teeth)
        else:       # ---- grim: pressed lips, corners pulled down
            mus([(.150, -.350, .172), (.070, -.430, .216), (0, -.446, .214)], [.012, .024, .024], k=.016); mus([(.150, -.350, .160), (.070, -.436, .164), (0, -.456, .158)], [.012, .027, .029], k=.016)
            mus([(.165, -.362, .150), (.075, -.462, .192), (0, -.484, .189)], [.004, .0065, .0070], k=.007, mode='sub', mat=mouth); mus([(.165, -.362, .150), (.180, -.345, .095)], [.007, .003], k=.02, mode='sub', mat=None)
            ell((.108, -.400, .165), (.044, .040, .042), k=.025)

# ====================================================================== materials
def ogreskin(c, col='#737A54', blotch='#5A4A48', foot='#46382B', **k):
    "pale olive hide: purple-brown blotches with speckled borders, stretch folds, scaly brown feet"
    r = M.orcskin(c, col=col, **{**dict(blush='#8A7355', dark='#2B2A20', light=1.17, wart=.9, vein=.7, marks=.9), **k}); P = c.P; H = c.H; o = r['col']
    n = fbm(P, .105, 4, .62, off=31) + .35 * noise(P, .016, 3); up = .30 + .70 * sstep(.44 * H, .60 * H, c.z); b = sstep(.38, .72, n) * up; ring = np.exp(-((n - .40) / .14) ** 2) * up
    o = M.mix(o, M.C(blotch), b * .80); o = M.val(o, 1 - .10 * ring); o = M.mix(o, M.C('#8D8C68'), sstep(.9, 1.9, fbm(P, .07, 3, off=52)) * .35 * (1 - b))
    cr = np.abs(noise(P * [1, 1, 1.7], .021, 41)); f = np.exp(-(cr / .085) ** 2) * sstep(-.2, .9, noise(P, .10, 44)); o = M.val(o, 1 - .20 * f)                       # leathery creases
    r['h'] = r['h'] - .0011 * f + .0007 * noise(P, .0085, 5) - .0006 * b
    ft = sstep(.092 * H, .045 * H, c.z + .035 * noise(P, .05, 8)); o = M.mix(o, M.C(foot) * (1 + .12 * noise(P, .02, 4))[:, None], ft * .85); sc = np.abs(noise(P, .024, 12)); r['h'] = r['h'] + .0022 * ft * sstep(.05, .5, sc); o = M.val(o, 1 - .35 * ft * sstep(.22, .02, sc))
    r['col'] = o; r['rough'] = np.clip(r['rough'] + .10 * b + .18 * ft - .04, 0, 1); return r
def mane(c, col='#2A1610', light='#7C4A30', **k):
    "coarse greased strands"
    r = M.hair(c, col=col, light=light, size=.0075, **k); a = noise(np.c_[c.uv[:, 0] / .009 + noise(c.P, .05, 6) * .8, c.uv[:, 1] / .16, c.t * 0], 1., 21); r['col'] = M.val(M.mix(r['col'], M.C(light), sstep(.5, 1.6, a) * .55), 1 - .45 * sstep(-.2, -1.3, a)); r['h'] = r['h'] + .0035 * a; return r
def bark(c, col='#54402F', light='#8A6D4F', dark='#1E1610', worn=.35):
    "deeply furrowed trunk; the handle end is polished by the hand"
    u, v = c.uv[:, 0], c.uv[:, 1]; w = noise(np.c_[u / .10, v / .35, u * 0], 1., 3); q = np.c_[u / .034 + .9 * w, v / .26, u * 0 + 2]; a = noise(q, 1.); b = noise(q * [2.3, 2.1, 1], 1., 9); fine = noise(np.c_[u / .006, v / .09, u * 0], 1., 5); smooth_ = sstep(.62, .40, v) * .85
    ridge = 1 - np.exp(-(a / .32) ** 2); r2 = 1 - np.exp(-(b / .30) ** 2); hgt = (.65 * ridge + .35 * r2) * (1 - smooth_) + smooth_ * .8; o = M.mix(np.broadcast_to(M.C(dark), c.P.shape), M.val(np.broadcast_to(M.C(col), c.P.shape), 1 + .10 * fine + .10 * fbm(c.P, .2, 2)), sstep(.10, .72, hgt))
    o = M.mix(o, M.C(light), np.clip(sstep(.80, 1., hgt) * sstep(.1, 1.3, fine + b * .5) * .45 + sstep(.25, .9, c.curv) * worn, 0, .8)); o = M.mix(o, M.C('#5E5F3C'), sstep(.7, 1.6, fbm(c.P, .13, 3, off=9)) * .28 * (1 - smooth_)); o = M.val(o, 1 - .5 * (1 - c.ao))      # moss, contact shade
    return dict(col=o, rough=np.clip(.86 - .22 * smooth_ + .05 * fine, 0, 1), metal=np.zeros(len(u)), h=.0085 * hgt * (1 - smooth_ * .7) + .0008 * fine)

def bumps(c, col='#6B4530', gap='#1D120C', light='#A97E58', size=.062):
    "hide of big round scales with dark gaps (loin plate)"
    p = c.uv / size + .5 * np.stack([noise(c.P, .09, 3), noise(c.P, .09, 9)], 1) * .16; q = p * [1, 1 / .866]; best = np.full(len(p), 9.); sec = best.copy(); idn = np.zeros(len(p)); r0 = np.floor(q[:, 1])
    for dr in (-1, 0, 1, 2):
        r = r0 + dr; x0 = np.floor(p[:, 0] - .5 * (r % 2))
        for dx in (0, 1): cx = x0 + dx + .5 * (r % 2); d = np.hypot(p[:, 0] - cx, p[:, 1] - r * .866); k = d < best; sec = np.where(k, best, np.minimum(sec, d)); idn = np.where(k, np.sin(cx * 12.9 + r * 78.2), idn); best = np.where(k, d, best)
    e = sec - best; dome = np.sqrt(np.clip(1 - (best / .60) ** 2, 0, 1)) * sstep(.04, .22, e); b = fbm(c.P, .02, 3); o = M.mix(np.broadcast_to(M.C(gap), c.P.shape), M.val(np.broadcast_to(M.C(col), c.P.shape), 1 + .14 * idn + .07 * b), sstep(.05, .22, e)); o = M.mix(o, M.C(light), sstep(.74, .98, dome + .06 * b) * .55); o = M.val(o, 1 - .5 * (1 - c.ao))
    return dict(col=o, rough=np.clip(.50 + .3 * (1 - dome), 0, 1), metal=np.zeros(len(p)), h=.0120 * dome + .0004 * b)

# ====================================================================== the figure
def make(draft=False):
    b = Ogre(); c = Character('OR_Ogre', b, draft=draft, tex=2048, gradient=(.84, 1.06)); H = b.H; r = c.rig; J = b.J; T = b.T; zd = DROP; sz = 1.5
    skin = c.mat(ogreskin, sz=1.5); eye = c.mat('eye', iris='#D9952B', white='#C2B48E', centers=[b.head_point(i, s * .116, -.330, .487) for i in (0, 1) for s in (1, -1)], size=.50); tusk = c.mat('bone', col='#D5C8A4', sz=sz); mouth = c.mat('plain', col='#4A1C1A', rough=.45); claw = c.mat('horn', col='#8D744F', tip='#D8C69A', sz=sz); tongue = c.mat('skin', col='#8E3F3A', dark='#3A1212', rough=.35)
    c.alias = {250: eye, 251: tusk, 252: mouth, 253: claw, 254: tongue}
    iron = c.mat('iron', col='#4C4E53', sz=sz); bright = c.mat('iron', col='#63666B', rough=.42, hammered=.4, rust=.15, light=(.86, .87, .88), sz=sz); lea = c.mat('leather', col='#4B3224', sz=sz); dlea = c.mat('leather', col='#30221A', sz=sz); plateM = c.mat('iron', col='#6E7177', rough=.42, rust=.30, dirt=.5, sz=sz); thread = c.mat('leather', col='#7A5528', light='#B08A50', sz=sz); team = c.mat('cloth', team=1, wear=1.2, weave=.6, dirt=.5, sz=sz); bone = c.mat('bone', sz=sz, col='#CDBF9A'); dark = c.mat('plain', col='#17100C')
    shinM = c.mat('iron', col='#8B8F95', rough=.40, rust=.28, dirt=.3, grad=.2, light=(.90, .91, .92), sz=sz); shorts = c.mat('cloth', col='#35312E', weave=.9, dirt=.7, sz=sz); scales = c.mat(bumps, sz=sz); bronze = c.mat('bronze', col='#7E6238', sz=sz); trunk = c.mat(bark, sz=sz); hair = c.mat(mane, sz=sz); fur = c.mat(mane, col='#46311F', light='#96744E', sz=sz)
    # ------------------------------------------------------------ sculpture
    f = b.sculpt(h=.0085 if not draft else .014, hands=('fist', 'grip'), feet='bare', skin=skin); F = b.f; hs = b.hs
    bx = []
    for i, sx in ((0, 1), (1, -1)): q = np.array([b.head_point(i, x, y, z) for x in (-.56, .56) for y in (-.64, .46) for z in (-.24 if i == 0 else -.10, 1.05)]); lo, hi = q.min(0), q.max(0); lo[0], hi[0] = (max(lo[0], 0), hi[0]) if sx > 0 else (lo[0], min(hi[0], 0)); bx.append((lo, hi, .0042 if not draft else .0065))
    m = f.multires(bx)
    v = m.V; hipz = T(0, 0, .60)[2]; inn = np.zeros(len(v), bool)
    for S in 'LR': a, e = J['thigh.' + S], J['knee.' + S]; t = (v - a) @ (e - a) / ((e - a) @ (e - a)); inn |= (t > -.6) & (t < .52) & (np.linalg.norm(v - a - t[:, None] * (e - a), axis=1) < .13 * H)
    m.at['mat'] = np.where((inn | ((v[:, 2] < T(0, 0, .585)[2]) & (np.abs(v[:, 0]) < .20 * H) & (v[:, 2] > .40 * H))) & (v[:, 2] < hipz) & ~b.hand_mask(v) & (np.abs(v[:, 0]) < .21 * H), shorts, m.at['mat'])
    hz = min(b.head_point(i, 0, 0, -.05)[2] for i in (0, 1)); ish = lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .155 * H); p = Part('body', m, 'skin', tris=6390, dens=1.0, keep='cull'); p.src = f.mesh(); face = np.array([b.head_point(i, 0, -.30, .32) for i in (0, 1)])
    p.zones = [(ish, 1.7)]; p.weight = lambda V: 1 + .9 * ish(V) + 0.6 * sstep(.62 * H, .68 * H, V[:, 2]) + 2.6 * np.exp(-(np.min([np.linalg.norm(V - q, axis=1) for q in face], 0) / (.36 * hs)) ** 4) + 1.0 * (V[:, 2] < .06 * H) + .8 * b.hand_mask(V); c.add(p)
    if '--body' in sys.argv: return c, b
    for S in 'LR':
        w0 = J['wrist.' + S]; hd, hp_, hg = b.hand_frame(S)[1:]; uh = H * b.p['hand']; p.region(lambda P, w0=w0, hd=hd, uh=uh: (lambda t_: sstep(-.02, -.01, t_) * sstep(.043 * uh, .041 * uh, t_ + .006 * noise(P, .05, 2)) * (np.linalg.norm(P - w0, axis=1) < .075 * uh))((P - w0) @ hd), dlea, h=.004)
        for k_ in range(5): t_ = (.004 + .0085 * k_) * uh; ang = np.linspace(0, 6.283, 60); o_ = w0 + hd * t_; dr_ = np.cos(ang)[:, None] * hp_ + np.sin(ang)[:, None] * hg + hd * .12 * np.sin(ang)[:, None]; p.line(o_ + unit(dr_) * F.rays(np.tile(o_, (60, 1)), unit(dr_), 0, .22, first=True)[:, None], .009, -.0045)
    for a_, e_ in (((.09, -.115, .775), (.045, -.125, .742)), ((.105, -.112, .765), (.062, -.124, .730)), ((-.13, -.10, .765), (-.095, -.12, .725))): L = [np.asarray(T(*(np.array(a_) * (1 - t) + np.array(e_) * t))) for t in np.linspace(0, 1, 8)]; L = [q - F.grad(q[None], .02)[0] * F.at(q[None], .1)[0] for q in L]; p.line(L, .016, -.0030, tint=(1.14, .84, .76), taper=True)      # claw scars

    # ------------------------------------------------------------ chains for hanging cloth
    sf = lambda az, z, out=0.: (lambda d, o: o + d * (F.rays(o[None], d[None], 0, .75, first=False)[0] + out))(unit(A(np.sin(az), -np.cos(az), 0)), A(0, T(0, 0, z)[1], T(0, 0, z)[2]))
    zb = .572; zl = T(0, 0, zb)[2]; yf, yb = sf(0, zb)[1] - .07, sf(np.pi, zb)[1] + .06
    r.chain('tabF', 'hips', [(0, yf, zl), (0, yf - .05, zl - .27), (0, yf - .07, zl - .55), (0, yf - .07, zl - .84)], stiff=.34, radius=.05); r.chain('tabB', 'hips', [(0, yb, zl), (0, yb + .06, zl - .27), (0, yb + .08, zl - .55), (0, yb + .08, zl - .86)], stiff=.34, radius=.05); tab = lambda n: (lambda V: r.chain_weights(V, n, root_len=.10))
    # ------------------------------------------------------------ team cloth: front, back
    for y, n, sd, wd, L_ in ((-1, 'tabF', 5, .60, .80), (1, 'tabB', 8, .74, .84)):
        hem, us = cl.torn(5, .26, sd); us = np.unique(np.r_[us, .5]); az = np.linspace(-wd, wd, 9); az = az if y < 0 else np.pi - az; tp = [sf(a, zb, .030) for a in az]; ds = [unit(A(np.sin(a), -np.cos(a), 0)) for a in az]
        q = c.add(cl.panel(tp, unit(A(0, y * .10, -1)), tab(n), L=L_, name=n, nv=5, us=us, hem=hem, n_folds=4, depth=.034, flare=.12, mat=team, out=ds, seed=sd, bulge=.03, gather=.010, thick=.012, dens=1.05)); q.trim(.026, .0040, thread)
    # ------------------------------------------------------------ scale loin plate
    az = np.linspace(-.34, .34, 7); tp = [sf(a, zb, .085) for a in az]; lp = c.add(cl.panel(tp, unit(A(0, -.10, -1)), tab('tabF'), L=.44, name='loin', nu=6, nv=4, n_folds=.5, depth=.006, flare=-.10, point=.42, mat=scales, out=FRONT, bulge=.035, thick=.026, dens=1.15)); lp.trim(.036, .0070, bronze); lp.studs(at=.018, pitch=.075, r=.0085, h=.005, mat=bright)
    # ------------------------------------------------------------ girdle: high leather corset, two studded straps, vertical tabs
    bb = {'spine': .55, 'hips': .45}
    def band(z0, z1, off, mat, name, nu=24, nv=1, thick=.014, th=(-180, 180), lo=None, add=None, bind=bb, **k): W = hard.Wrap(F, T(0, 0, z0), T(0, 0, z1), th=th, off=off, relax=5, first=False, rmax=.75, add=add, n=(96, 24), convex=name != 'girdle'); full = th[1] - th[0] > 359; q = hard.plate(hard.edgecurve(W, lo=lo) if lo else W, bind, name, nu=nu, nv=nv, closed=full, thick=thick, mat=mat, lip=.012, **k); q.S = W; return c.add(q)
    g = band(.684, .545, .020, lea, 'girdle', nu=25, nv=3, lo=lambda u: .10 - .10 * np.exp(-((u - .5) / .085) ** 6) - .05 * np.exp(-(np.minimum(u, 1 - u) / .12) ** 6), add=lambda u, v: .010 * np.exp(-((u - .5) / .09) ** 6) + .004 * np.sin(u * 60) * np.sin(v * 3)); g.trim(.020, .0050, thread, at=.006)
    for u in np.r_[np.arange(.03, .40, .045), np.arange(.62, 1., .045)]: g.line([g.S(np.array(u), np.array(v_)) for v_ in np.linspace(.12, .95, 12)], .007, -.0040)       # seams of the leather staves
    for z, w, nm in ((.640, .088, 'strapU'), (.588, .098, 'strapL')):
        zz = w / H / 2; q = band(z + zz, z - zz, .044 if nm == 'strapU' else .050, dlea, nm, thick=.018, add=lambda u, v: .006 * (1 - (2 * v - 1) ** 2)); q.trim(.004, -.0020, at=.012, line=False); q.dots(np.array([q.S(np.array(u), np.array(.5)) for u in np.arange(.018, 1, .036) if abs(u - .5) > .05]), .0185, .0120, bright)
    for a in (-27, 27, -62, 62, 180): q = band(.664, .553, .072, lea, f'tab{a}', nu=1, nv=3, th=(a - 5.5, a + 5.5), thick=.010); q.trim(.004, -.0020, at=.009, line=False); q.dots(np.array([q.S(np.array(.5), np.array(v_)) for v_ in (.08, .52)]), .011, .008, bright)
    # ring buckle
    q0 = sf(0, .592, .075); nb = unit(A(0, -1, -.05)); c.add(am.torus(q0 + nb * .012, nb, .098, .0165, bb, mat=bright, n=14, k=5)); bk = c.add(am.lathe([(.001, .030), (.045, .026), (.090, .006), (.092, -.02)], bb, 'buckle', n=12, axis=nb, c=q0, mat=lea)); bk.dots(hard.rivet_ring(q0 + nb * .022, nb, .055, 6), .0085, .006, bronze); c.add(hard.bar([q0 + nb * .040 - X * .085, q0 + nb * .055, q0 + nb * .035 + X * .100], [.010, .013, .009], bb, 'tongue', n=5, k=3, mat=bright))
    # two beast skulls
    for sx in (1, -1):
        a = sx * .47; n_ = unit(A(np.sin(a), -np.cos(a), -.06)); o_ = sf(a, .580, .070) - Z * .02; k_ = .194; up_ = Z + X * sx * .05; up_ = unit(up_ - n_ * (up_ @ n_)); R_ = np.stack([np.cross(up_, n_), up_, n_], 1); sk = c.add(ar.skull(o_, n_, up_, k_, {'hips': .6, 'spine': .4}, bone, bone, kind='beast', tris=320, name=f'skull{sx}'))
        def holes(P, R_=R_, o_=o_, k_=k_):
            q = (P - o_) @ R_ / k_; q = np.c_[np.abs(q[:, 0]), q[:, 1:]]; w = .06 * noise(P, .012, 3); e = lambda ce, r_: np.sqrt((((q - ce) / r_) ** 2).sum(1)) + w; return np.maximum(sstep(1.06, .94, e((.205, .155, .42), (.115, .098, .24))), sstep(1.08, .92, e((.055, -.60, .52), (.032, .135, .20)))) * (q[:, 2] > .05)
        sk.region(holes, dark, h=-.006); L2 = lambda x, y, z: o_ + R_ @ A(x, y, z) * k_; V_ = sk.hi.V; sn = lambda P_: V_[np.argmin(np.linalg.norm(V_ - P_, axis=1))]
        for l_ in ([(0, .55, .38), (.03, .42, .42), (-.02, .30, .46), (.03, .16, .47)], [(.14, .44, .36), (.10, .33, .42), (.16, .27, .42)], [(-.10, -.25, .55), (-.05, -.33, .56), (-.12, -.42, .55)]): sk.line([sn(L2(*x)) for x in l_], .007, -.003, tint=(.45, .38, .32), taper=True)
    # ------------------------------------------------------------ shorts with leather hems, overlapping leather flaps
    for S in 'LR':
        sx = ar.side(S); hw = lambda V, S=S: (lambda k: {'hips': 1 - k, 'thigh.' + S: k})(sstep(J['hips'][2] - .02 * H, J['hips'][2] - .13 * H, V[:, 2]) * .92); q = c.add(ar.limb_plate(b, 'thigh.' + S, 'knee.' + S, hw, shorts, v=(.02, .66), off=.022, flare=(0, .030), nu=14, nv=4, name='shorts.' + S, thick=.014, relax=4, convex=True, add=lambda u, v: .016 * np.sin(u * 2 * np.pi * 7 + 1.4 * np.sin(v * 4)) * (.35 + .65 * v))); q.trim(.052, .0100, lea); q.trim(.005, -.0025, thread, at=.044, line=False)
        for i, (t0, t1) in enumerate(((104, 142), (68, 112), (38, 78))):
            th = (t0, t1) if sx > 0 else (-t1, -t0); W = hard.Wrap(F, T(0, 0, .568), T(0, 0, .568) - Z * (.29 - .02 * i), th=th, off=.0, relax=6, first=False, rmax=.75); W.r = np.maximum.accumulate(W.r, 1)
            q = c.add(hard.plate(lambda u, v, W=W, i=i: W(u, v * (1 - .16 * np.abs(2 * u - 1) ** 2.5), extra=.032 + .012 * i + .045 * v), {'hips': .55, 'thigh.' + S: .45}, f'flap{i}.{S}', nu=4, nv=2, thick=.013, mat=lea if i % 2 else dlea, out=A(sx, 0, 0))); q.trim(.0045, -.0022, at=.014, line=False); q.studs(at=.032, pitch=.062, r=.0085, h=.0055, mat=bright)
    # ------------------------------------------------------------ sash over the left shoulder (team), iron clasp, knot at the right hip
    s1 = hard.strap([T(.118, .0, .862), T(.108, -.100, .800), T(.045, -.120, .735), T(-.050, -.125, .672), T(-.140, -.060, .625), T(-.150, .050, .625), T(-.060, .125, .680), T(.050, .125, .770), T(.105, .080, .845)], 'skin', f, w=.2, off=.012, closed=True, n=30); C0, N0 = s1.curve, s1.normals; C0 = np.r_[C0[:-1]]; K = len(C0); from scipy import ndimage as nd; Tn = unit(np.roll(C0, -1, 0) - np.roll(C0, 1, 0)); N0 = unit(nd.gaussian_filter1d(N0[:K], 2, axis=0, mode='wrap')); Bn = unit(np.cross(Tn, N0)); up = np.exp(-(np.minimum(np.arange(K), K - np.arange(K)) / 9.) ** 2)
    def sash(u, v):
        x = (u % 1.) * K; i = np.floor(x).astype(int) % K; t = (x - np.floor(x))[..., None]; L = lambda M_: M_[i] * (1 - t) + M_[(i + 1) % K] * t; w = (.205 + .10 * L(up[:, None])[..., 0]); fo = .015 * np.sin(v * 19 + 1.6 * np.sin(u * 13) + u * 4) + .008 * np.sin(v * 37 + 5 * np.sin(u * 9)); q = L(C0) + L(Bn) * ((v - .5) * w)[..., None]
        for _ in range(5): dd = f.at(q, .2); gr = f.grad(q, .014); q = q + np.where((dd < .012)[..., None], gr * (.012 - dd)[..., None], 0)
        return q + L(N0) * (.016 + .024 * np.exp(-((((u + .5) % 1.) - .47) / .16) ** 2) + fo * np.sin(np.pi * np.clip(v, .06, .94)) ** .5)[..., None]
    q = c.add(hard.plate(sash, 'skin', 'sash', nu=27, nv=3, closed=True, thick=.012, bevel=.005, lip=.02, mat=team, step=.0085, out=lambda G: G - C0.mean(0), dens=1.05)); q.trim(.024, .0040, thread)
    kq = int(.045 * K) % K; i = int(np.argmin(np.linalg.norm(C0 - T(.075, -.12, .770), axis=1))); cn = C0[i] + N0[i] * .050; nn = N0[i]; cl_ = c.add(am.lathe([(.001, .034), (.030, .032), (.046, .018), (.080, .014), (.092, .004), (.092, -.020)], {'chest': 1.}, 'clasp', n=11, axis=nn, c=cn, mat=iron)); cl_.dots(hard.rivet_ring(cn + nn * .012, nn, .066, 8), .0080, .006, bright)
    for k_ in (-1, 1): c.add(hard.bar([cn + nn * .022 + Bn[i] * k_ * .02, cn + nn * .050 + Bn[i] * k_ * .070 + Tn[i] * .02, cn + nn * .045 + Bn[i] * k_ * .118 - Tn[i] * .035], [.020, .017, .002], {'chest': 1.}, 'claspTusk', n=6, k=3, mat=bone))
    # ------------------------------------------------------------ arms: team bands, bracers
    for S in 'LR':
        sx = ar.side(S); c.add(cl.wraps(b, 'shoulder.' + S, 'elbow.' + S, 'arm.' + S, turns=3, mat=team, off=.010, amp=.016, v0=.50, v1=.76, name='armband.' + S, nu=11, nv=3, tilt=.5)); L, d, fr, ou = b.limb('shoulder.' + S, 'elbow.' + S); kn = L(.63); kn = kn + ou * (F.rays(kn[None], ou[None], 0, .4, first=True)[0] + .03)
        r.chain('band' + S, 'arm.' + S, [kn, kn + ou * .05 - Z * .13, kn + ou * .05 - Z * .38], stiff=.25, radius=.03, collide=False); bw = lambda V, S=S: r.chain_weights(V, 'band' + S, .04); c.add(hard.bar([kn - Y * .05 + Z * .02, kn + ou * .02, kn + Y * .05 - Z * .01], [.022, .045, .024], 'arm.' + S, 'knot.' + S, n=7, k=3, mat=team))
        for k_, (dy, ln) in enumerate(((-.055, .34), (.060, .42))): c.add(cl.panel([kn + A(0, dy - .055, 0) + ou * .02, kn + A(0, dy, .01) + ou * .03, kn + A(0, dy + .055, 0) + ou * .02], unit(ou * .22 - Z + Y * dy * 4), bw, L=ln, name=f'bandtail{k_}.' + S, nu=3, nv=4, n_folds=1.2, depth=.012, flare=.35, mat=team, out=ou, seed=k_ + 3, thick=.008, hem=lambda u: 1 - .22 * np.abs(2 * u - 1)))
        und = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, dlea, v=(.22, 1.0), off=.012, nu=11, nv=2, name='underbracer.' + S, thick=.012, flare=(.018, .010))); und.trim(.012, .004, fur)
        if S == 'R': rows = ((.30, .50, .030), (.56, .76, .028), (.80, .96, .026))
        else: rows = ((.26, .54, .046), (.48, .76, .036), (.70, .98, .028))
        for k_, (v0, v1, off) in enumerate(rows):
            q = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, plateM, v=(v0, v1), th=(-180, 180) if S == 'R' else (-128, 128), front=ou, off=off, flare=(.010, .012), nu=11, nv=1 if S == 'R' else 2, name=f'bracer{k_}.' + S, thick=.014)); q.trim(.012, .0035, bright)
            if S == 'R': q.dots(np.array([q.W(np.array(u), np.array(.5)) for u in np.arange(.04, 1, .083)]), .0120, .0085, bright)
            else: q.studs(at=.030, pitch=.072, r=.0100, h=.007, mat=bright)
            sp = ((.5,), (.36, .64), (.5,))[k_] if S == 'L' else ((.5,), (), (.5,))[k_]
            for u in sp: o = q.W(np.array(u), np.array(.45)); e1 = q.W(np.array(u), np.array(.55)); ax = unit(J['wrist.' + S] - J['elbow.' + S]); w_ = o - J['elbow.' + S]; nr = unit(w_ - ax * (w_ @ ax)); c.add(hard.spike(o, nr, .115, .030, 'fore.' + S, f'bspike{k_}.' + S, mat=bright, n=5, k=1, bend=.05))
        # -------------------------------------------------------- greaves: fur collar, forged shin plate with pointed knee, side spikes
        kn_, an = J['knee.' + S], J['ankle.' + S]; t = unit(A(.22 * sx, -1, 0)); at = lambda v_: kn_ + (an - kn_) * v_
        def shell(v0, v1, th, off, add, mat_, name, nu, nv, thick, lo=None, **k):      # around the shin only: the radius stops growing where the foot begins
            W = hard.Wrap(F, at(v0), at(v1), th=th, front=t, off=off, relax=3, convex=True, rmax=.40, n=(72, 40), add=add); q = int(np.clip((.44 - v0) / (v1 - v0) * 40, 1, 39)); W.r[:, q:] = np.minimum(W.r[:, q:], W.r[:, q:q + 1] * np.linspace(1, .90, 41 - q)); p_ = hard.plate(hard.edgecurve(W, lo=lo) if lo else W, 'shin.' + S, name, nu=nu, nv=nv, closed=th[1] - th[0] > 359, thick=thick, mat=mat_, lip=.012, **k); p_.W = W; return c.add(p_)
        ax = unit(an - kn_); e1 = unit(t - ax * (t @ ax)); shell(.12, .80, (-180, 180), .016, lambda u, v: .020 * v ** 4, dlea, 'shinpad.' + S, 10, 2, .014)
        hem, us = cl.torn(9, .55, 7 + (S == 'R')); shell(.06, .33, (-180, 180), .030, lambda u, v: .034 * np.sin(np.pi * np.clip(v * .9 + .08, 0, 1)) ** .7 + .012 * np.sin(u * 2 * np.pi * 9), fur, 'shinfur.' + S, 18, 2, .018, us=us)
        gr = shell(.27, .80, (-124, 124), .040, lambda u, v: .030 * np.exp(-((u - .5) / .055) ** 2) + .055 * (1 - v) ** 3 + .050 * v ** 4, shinM, 'greave.' + S, 12, 4, .016, lo=lambda u: -.32 * np.exp(-((u - .5) / .13) ** 2) + .04 * np.cos((u - .5) * 4 * np.pi)); gr.trim(.022, .0060, bright); gr.studs(at=.046, pitch=.088, r=.0125, h=.009, mat=bright)
        gr.line([gr.W(np.array(u), np.array(.50 + .10 * np.cos((u - .5) * 6))) for u in np.linspace(.02, .98, 40)], .010, -.0045)
        for u, v_, l_ in ((.5, .16, .150), (.18, .36, .11), (.82, .36, .11)): o = gr.W(np.array(u), np.array(v_)); w_ = o - kn_; c.add(hard.spike(o, unit(unit(w_ - ax * (w_ @ ax)) + Z * .25), l_, .034, 'shin.' + S, f'gspike{u}.' + S, mat=bright, n=5, k=1))
    # ------------------------------------------------------------ head 1 (right): iron helmet, beard.  head 0 (left): band helmet, tusks, braid
    hi_ = am.helm_iron(b, iron, trim=bright, nose=False, cheeks=True); hv_ = hi_[0].hi.V; sn = lambda P_: hv_[np.argmin(np.linalg.norm(hv_ - P_, axis=1))]
    hi_[0].dots([sn(b.h(0, .03 - .50 * np.cos(a), .62 + .50 * np.sin(a))) for a in np.linspace(.35, 2.8, 9)] + [sn(b.h(sx * .42 * np.cos(a), .03, .62 + .50 * np.sin(a))) for sx in (1, -1) for a in (.35, .75, 1.12)], .0125, .009, iron)
    for ph in (.25, .75, 1.25, 1.75): hi_[0].line([sn(b.h(.40 * np.cos(ph * np.pi) * np.cos(e_), .03 + .47 * np.sin(ph * np.pi) * np.cos(e_), .64 + .46 * np.sin(e_))) for e_ in np.linspace(.15, 1.25, 30)], .011, -.004)
    hi_.append(hard.spike(b.h(0, -.02, 1.07), Z, .20 * hs, .050 * hs, 'head', 'crest', mat=bright, n=6, k=2)); c.add(b.to_head(1, hi_, [q for q in ar.beard(b, hair, L=.50, w=.135, n=7, seed=4) if 'beardm' not in q.name and 'beard2' not in q.name]))
    u_ = hs; h = ar.Helm(b, room=(.62, .72, .66)); hf = h.f; h.ell((0, .03, .625), (.345, .425, .385), mat=1); h.ell((0, -.27, .655), (.250, .155, .13), k=.08, mat=1); hf.op(lambda P: np.abs(((P - h.p(0, 0, .660).astype(np.float32)) @ unit(A(0, .10, 1)).astype(np.float32))) - .070 * u_ - .055 * u_ * np.exp(-((P[..., 0] - h.p(0, 0, 0)[0]) / (.11 * u_)) ** 2) * (P[..., 1] < h.p(0, 0, 0)[1]), hf.lo, hf.lo + hf.n * hf.h, k=.006, mode='int', mir=False)       # brow band, taller in front
    hf.muscle([h.p(0, -.385, .74), h.p(0, -.27, .93), h.p(0, .03, 1.022), h.p(0, .33, .92), h.p(0, .45, .70)], np.array([.055, .060, .060, .060, .055]) * u_, flat=.30, up=unit(A(0, 0, 1)), k=.010 * u_, mat=2, mir=False); hf.muscle([h.p(.355, -.02, .62), h.p(.352, -.10, .46), h.p(.318, -.18, .30)], np.array([.052, .066, .030]) * u_, flat=.32, up=unit(A(.9, -.4, 0)), k=.012 * u_, mat=1, mir=True)
    bd = h.part({1: iron, 2: bright}, name='bandhelm', tris=500); ring = am._ring(h, .665, .02); bd.dots(ring[::5], .0135, .0095, bright); bd.line(am._ring(h, .715, .02), .007, -.003); bd.line(am._ring(h, .612, .02), .007, -.003)
    hornz = [hard.spike(h.p(0, y, z), unit(A(0, y * 1.1, 1)), l * u_, .042 * u_, 'head', 'crest', mat=bright, n=5, k=1) for y, z, l in ((-.24, .955, .17), (.04, 1.035, .22), (.30, .945, .17))]
    gt = [hard.bar([b.h(sx * .100, -.405, .150), b.h(sx * .128, -.468, .195), b.h(sx * .150, -.480, .270), b.h(sx * .140, -.455, .350)], np.array([.036, .036, .026, .004]) * u_, 'head', 'tuskS', n=6, k=4, mat=tusk) for sx in (1, -1)]; c.add(b.to_head(1, gt))
    tk = [hard.bar([b.h(sx * .150, -.375, .010), b.h(sx * .225, -.500, -.005), b.h(sx * .340, -.550, .060), b.h(sx * .420, -.520, .180), b.h(sx * .425, -.480, .265)], np.array([.058, .060, .050, .030, .004]) * u_, 'head', 'tusk', n=8, k=6, mat=tusk, dens=1.2) for sx in (1, -1)]
    [t_.line([b.h(s_ * .150, -.375, .010) + (b.h(s_ * .225, -.500, -.005) - b.h(s_ * .150, -.375, .010)) * .75 + (np.cos(a) * Z + np.sin(a) * Y) * .060 * u_ for a in np.linspace(0, 6.28, 20)], .020, .004, bronze) for t_, s_ in zip(tk, (1, -1))]
    er = [am.torus(b.h(.50, .125, .515), unit(A(.5, 1, 0)), .062 * u_, .011 * u_, 'head', name='earring', mat=bronze, n=10, k=5)]; c.add(b.to_head(0, [bd] + hornz + tk + er)); er2 = [am.torus(b.h(-.50, .125, .50), unit(A(-.5, 1, 0)), .060 * u_, .011 * u_, 'head', name='earring', mat=bronze, n=10, k=5)]; c.add(b.to_head(1, er2))
    hp = lambda x, y, z: b.head_point(0, x, y, z); P = [hp(.16, .40, .62), hp(.34, .50, .50), hp(.44, .50, .22), hp(.47, .42, -.10), hp(.47, .36, -.34)]; r.chain('braid', 'head', [P[0], P[1], P[2], P[3], P[4]], stiff=.40, radius=.03, collide=False); c.add(ar.braid(P, np.array([.060, .082, .078, .064, .046]) * u_, lambda V: r.chain_weights(V, 'braid', .03), hair, bronze, tris=290)); hc = ar.hair_cap(b, hair, front=1.3, sides=.90, back=.36, thick=.022, tris=170); c.add(b.to_head(0, hc))
    # ------------------------------------------------------------ club: a young tree
    kw = dict(bind='prop.R', held=True); z = np.array([-.50, -.22, .10, .45, .85, 1.25, 1.55, 1.80, 1.95]); rr = np.array([GRIP + .004, GRIP - .003, GRIP + .002, .086, .122, .160, .196, .206, .158]); C = np.c_[.030 * np.sin(z * 2.6), .022 * np.cos(z * 3.1) - .022, z]; cb = hard.bar(C, rr, name='club', n=11, k=10, hi_n=120, mat=trunk, dens=1.0, **kw); hv = cb.hi; V0 = hv.V.copy(); zf = sstep(.25, .75, V0[:, 2]); hv.V = V0 + hv.N * ((.020 * fbm(V0 * [1, 1, .45], .13, 3, off=5) - .010) * zf)[:, None]; hv._N = None; ra = lambda zz: np.interp(zz, z, rr); cx = lambda zz: A(np.interp(zz, z, C[:, 0]), np.interp(zz, z, C[:, 1]), zz); W = [cb]
    W.append(am.lathe([(.002, -.575), (.060, -.570), (.082, -.548), (.080, -.480), (.066, -.462), (.060, -.455)], 'prop.R', 'cap', n=11, c=cx(-.50) * [1, 1, 0], mat=bright, held=True)); wr = hard.bar([cx(t_) for t_ in np.linspace(-.40, .12, 6)], [GRIP + .004] * 2, name='gripwrap', n=9, k=3, mat=dlea, **kw); [wr.line([cx(zz + t_ / 6.283 * .05) + A(np.cos(t_), np.sin(t_), 0) * (GRIP + .004) for t_ in np.linspace(0, 6.283, 18)], .008, -.004) for zz in np.arange(-.39, .08, .05)]; W.append(wr)
    for zz, w_, n_ in ((.60, .034, 0), (1.24, .052, 10), (1.80, .044, 10)): q_ = ra(zz); L_ = am.lathe([(q_ * .98, -w_ * 1.15), (q_ + .017, -w_), (q_ + .022, 0), (q_ + .017, w_), (q_ * .98, w_ * 1.15)], 'prop.R', f'clubband{zz}', n=12, c=cx(zz) * [1, 1, 0] + Z * zz, mat=iron if n_ else dlea, held=True); (L_.dots(hard.rivet_ring(cx(zz), Z, q_ + .021, n_), .0125, .009, bright) if n_ else L_.line([cx(zz) + A(np.cos(t_), np.sin(t_), 0) * (q_ + .021) for t_ in np.linspace(0, 6.3, 40)], .008, -.004)); W.append(L_)
    for i in range(15): a = i * 2.39996; zz = 1.36 + .36 * ((i * .382) % 1.) + (.0 if i % 3 else .0); zz = 1.36 + .35 * (i / 14.); d = unit(A(np.cos(a), np.sin(a), .12)); W.append(hard.spike(cx(zz) + d * ra(zz) * .93, d, .165 * (1 + .12 * np.sin(i * 5)), .043, 'prop.R', 'cspike', mat=bright, n=5, k=1, held=True))
    for a in (.4, 2.5, 4.6): d = unit(A(np.cos(a) * .55, np.sin(a) * .55, 1)); W.append(hard.spike(cx(1.90) + d * .10, d, .15, .040, 'prop.R', 'cspike', mat=bright, n=5, k=1, held=True))
    W.append(hard.bar([cx(.86) + A(-.09, 0, -.04), cx(.92) + A(-.165, .02, .02), cx(.98) + A(-.215, .03, .09)], [.052, .040, .022], name='stub', n=6, k=2, mat=trunk, **kw)); W.append(hard.bar([cx(1.02) + A(.06, .10, -.03), cx(1.06) + A(.085, .150, .02), cx(1.09) + A(.10, .175, .06)], [.045, .034, .018], name='stub2', n=6, k=2, mat=trunk, **kw)); c.add(ar.in_hand(b, 'R', W))
    # ------------------------------------------------------------ layers
    c.tuck('body', ['girdle', 'underbracer*', 'shinpad*', 'shorts*', 'greave*'], .006); c.tuck('body', ['sash'], .012, .05); c.tuck('body', ['armband*'], .006); c.tuck('girdle', ['strapU', 'strapL'], .004); c.tuck('underbracer*', 'bracer*', .005); c.tuck('shinpad*', 'greave*', .006); c.tuck('sash', 'girdle', .005, .06); c.tuck(['tabF', 'tabB', 'flap*'], ['strapL', 'girdle'], .006); c.tuck('shorts*', 'flap*', .006, .05); c.tuck('tabF', 'loin', .008, .06)
    c.webp_q = dict(base=60, normal=31, orm=30); return c, b

# ====================================================================== motion
CARRY = dict(handR=(.33, .36, .125), wdR=(-.52, -.77, .37), elR=(.75, -.05, -1.))        # club rests on the right shoulder
moves.STANCE['ogre'] = dict(hips=(.02, -.01, -.07), hipr=(5, 1, -10), spine=(3, -1, 3), chest=(4, 0, 4), footL=(.04, .16, 0), footR=(.05, -.14, 0), fpL=(0, 10), fpR=(0, 24), kneeR=(.45, 1), kneeL=(.30, 1), handL=(.36, .20, -.72), wdL=(-.25, .90, -.20), elL=(.9, -.7, -.3), head=(-3, 0, 6), second=(0,), grip2=(-.31,), **CARRY)
moves.RUNPOSE['ogre'] = moves.RUNPOSE['twohand']
def attack(st, D):
    P = moves.put; two = dict(second=(1.,), elL=(.8, .2, -.2))
    return {0: st, .055 * D: P(st, hips=(0, -.02, -.12), hipr=(9, 0, -15), chest=(6, 0, 0), handR=(.33, .42, .24), wdR=(-.48, -.70, .52), handL=(.10, .45, -.30)),
      .11 * D: P(st, hips=(-.03, -.03, -.16), hipr=(13, -2, -20), spine=(7, 0, -4), chest=(9, 0, -8), handR=(.32, .50, .30), wdR=(-.30, -.52, .80), handL=(-.10, .55, -.05), wdL=(-.2, .2, .9), elL=(.8, 0, -.5), second=(.35,), head=(-8, 0, 16)),
      .22 * D: P(st, hips=(-.02, -.08, -.02), hipr=(-6, 0, -22), spine=(-8, 0, -5), chest=(-11, 0, -8), handR=(-.06, .42, .66), wdR=(-.05, -.34, .94), elR=(.95, .2, .1), footL=(.05, .20, .13), fpL=(-12, 8), kneeL=(.35, 1), head=(0, 0, 16), **two),
      .32 * D: P(st, hips=(-.02, -.11, .015), hipr=(-11, 0, -20), spine=(-12, 0, -4), chest=(-17, 0, -6), handR=(-.12, .20, .80), wdR=(.02, -.80, .60), elR=(.95, .2, .3), footL=(.05, .30, .20), fpL=(-16, 8), kneeL=(.35, 1), head=(6, 0, 14), **two),
      .40 * D: P(st, hips=(.02, .17, -.27), hipr=(23, 0, 0), spine=(15, 0, 2), chest=(16, 0, 3), handR=(-.14, .82, -.10), wdR=(.06, .78, .63), elR=(.9, 0, -.3), footL=(.06, .50, 0), fpL=(0, 8), kneeL=(.30, 1), head=(-22, 0, 0), **two),
      .46 * D: P(st, hips=(.02, .18, -.33), hipr=(26, 0, 1), spine=(16, 0, 2), chest=(17, 0, 3), handR=(-.14, .82, -.15), wdR=(.06, .67, .74), elR=(.9, 0, -.2), footL=(.06, .50, 0), fpL=(0, 8), kneeL=(.40, 1), head=(-30, 0, 0), **two),
      .52 * D: P(st, hips=(.02, .17, -.30), hipr=(25, 0, 1), spine=(16, 0, 2), chest=(17, 0, 3), handR=(-.14, .82, -.14), wdR=(.06, .72, .70), elR=(.9, 0, -.2), footL=(.06, .50, 0), fpL=(0, 8), kneeL=(.40, 1), head=(-24, 0, 0), **two),
      .64 * D: P(st, hips=(.02, .15, -.30), hipr=(24, 0, 0), spine=(15, 0, 2), chest=(17, 0, 3), handR=(-.12, .82, -.14), wdR=(.06, .74, .68), elR=(.9, 0, -.2), footL=(.06, .50, 0), fpL=(0, 8), kneeL=(.40, 1), head=(-24, 0, 4), **two),
      .80 * D: P(st, hips=(.0, .04, -.14), hipr=(8, 0, -8), spine=(4, 0, 0), chest=(3, 0, 0), handR=(.12, .55, .16), wdR=(-.30, -.10, .95), elR=(.9, 0, -.6), footL=(.05, .30, .06), fpL=(-5, 9), second=(.6,), elL=(.8, 0, -.4), head=(-6, 0, 6)),
      .92 * D: P(st, hips=(.01, -.02, -.10), hipr=(6, 1, -12), handR=(.34, .42, .27), wdR=(-.44, -.62, .64), second=(0,), handL=(.25, .35, -.55), head=(-3, 0, 6)), D: st}
moves.ATTACK['ogre'] = attack
def gait(c, speed, dur, st_=.44, lift=.20, fps=30):
    "own stride: long planted steps without a flight phase, the weight drops onto every step"
    from scipy.interpolate import PchipInterpolator as PC
    J = c.body.J; leg = np.linalg.norm(J['thigh.L'] - J['knee.L']) + np.linalg.norm(J['knee.L'] - J['ankle.L']); dur = round(dur * fps) / fps; A2 = min(speed * dur * st_, 1.20 * leg); sp = A2 / (dur * st_); n = int(round(dur * fps)) + 1; ph = np.arange(n) / (n - 1); r = c.rig; ch = track({0: {}}, dur, fps); bl = r.pos['toe.L'] - r.pos['foot.L']; bz, by = bl[2], -bl[1]
    def ank(p): q = np.interp(p, [0, .14 * st_, .62 * st_, st_], [-15, 0, 0, 36]); t = np.interp(p, [.62 * st_, st_], [0, 30]); a = np.radians(q); ball = A2 * (.5 - p / st_) + .03 * leg; return np.array([ball + by - (by * np.cos(a) + bz * np.sin(a)), bz - (-by * np.sin(a) + bz * np.cos(a)) + np.interp(p, [.62 * st_, st_], [0, .030]), q, t])
    def foot(p):
        p = p % 1.
        if p <= st_: return ank(p)
        q = (p - st_) / (1 - st_); e0, e1 = ank(st_), ank(0.); K = [0, .22, .5, .78, 1]; L = lift * leg; return np.array([float(PC(K, v)(q)) for v in ([e0[0], e0[0] + .05 * leg, -.02 * leg, e1[0] + .02 * leg, e1[0]], [e0[1], L * .85, L, L * .80, e1[1]], [e0[2], 48, 18, -20, e1[2]], [e0[3], 10, 0, 0, 0])])
    for S, o in (('R', 0.), ('L', .5)): f = np.array([foot(p + o) for p in ph]); ch['foot' + S] = np.stack([np.full(n, .015), f[:, 0] / leg, f[:, 1] / leg], 1); ch['fp' + S] = np.stack([f[:, 2], np.full(n, 6.)], 1); ch['toe' + S] = f[:, 3:4]; ch['knee' + S] = np.tile([.22, 1.], (n, 1))
    w = 2 * np.pi * ph; cs = lambda k, d=0.: np.cos(k * w - d); hit = lambda d: sum(np.exp(-(((ph - q - d + .5) % 1.) - .5) ** 2 / .0036) for q in (0., .5))      # sharp dip right after each heel strike
    mid = np.pi * st_; ch['hips'] = np.stack([-.075 * cs(1, mid), .02 * cs(2, mid), -.115 + .028 * cs(2, 2 * mid + .3) - .030 * hit(.07)], 1); ch['hipr'] = np.stack([5 + 2.5 * hit(.08), 6.5 * cs(1, mid), 10 * cs(1)], 1); ch['spine'] = np.stack([5 + 0 * w, -3.5 * cs(1, mid + .2), -6 * cs(1, .15)], 1); ch['chest'] = np.stack([5 + 4. * hit(.11), -4.5 * cs(1, mid + .35), -10 * cs(1, .30)], 1)
    ch['head'] = np.stack([-4 + 6. * hit(.15), 3 * cs(1, mid + .8), 3 * cs(1, .6)], 1); ch['bone:head2'] = np.stack([-2 + 6. * hit(.18), 3 * cs(1, mid + 1.1), -3 + 3 * cs(1, .9)], 1); return ch, dur, sp, hit
def clips(c):
    st = moves.STANCE['ogre']; S = Solver(c)
    def ed(n, ch):
        h = ch['head'].copy(); k = len(h); t = np.arange(k) / max(k - 1, 1); w = 2 * np.pi * t
        if n == 'idle': ch['head'] = h + np.stack([1.5 * np.sin(w * 2), 2. * np.sin(w), 9 * np.sin(w)], 1); h = h + np.stack([1.2 * np.cos(w), 0 * w, -7 + 5 * np.sin(w + 2.2)], 1)
        elif n == 'attack': b_ = np.exp(-((t - .36) / .10) ** 2)[:, None]; ch['head'] = h + b_ * [-12, 4, 0]; h = h + b_ * [8, -3, 0] + np.sin(w)[:, None] * [0, 0, -4]
        ch['bone:head2'] = h; return ch
    out = moves.make(c, 'ogre', walk=2.0, attack=1.3, idle_s=2.8, heavy=.9, custom=ed); ch, d, sp, hit = gait(c, 3.5, 1.0); n = len(ch['hips']); w = 2 * np.pi * np.arange(n) / (n - 1); b_ = hit(.12)
    ch['handR'] = np.asarray(st['handR']) + b_[:, None] * [.01, 0, .030] + np.sin(w)[:, None] * [0, .02, 0]; ch['wdR'] = np.asarray(st['wdR']) + b_[:, None] * [0, 0, .06] + np.cos(w)[:, None] * [.02, 0, .01]; ch['elR'] = np.tile(np.asarray(st['elR'], float), (n, 1)); s_ = np.cos(w)
    ch['handL'] = np.stack([.40 + .03 * s_, .16 + .40 * s_, -.70 + .12 * np.abs(s_)], 1); ch['wdL'] = np.stack([-.25 + 0 * w, .85 + 0 * w, .05 + .55 * s_], 1); ch['elL'] = np.tile([.9, -.8, -.3], (n, 1)); out['walk'] = S.solve(ch, loop=True, speed=sp, wind=sp * .30)
    P = moves.put; g = dict(look=(0,), second=(0,)); D = 1.5
    k = {0: st, .12: moves.add(P(st, second=(0,)), hips=(0, -.05, -.02), chest=(-14, 4, -10), spine=(-8, 0, -4), head=(-16, 0, 6), handR=(.10, -.05, .15), handL=(.2, .15, .35)),
         .45: P(st, hips=(.03, -.20, -.30), hipr=(-20, 6, -12), spine=(-6, 2, 0), chest=(2, 6, 4), head=(14, 0, 8), handR=(.55, .30, .10), wdR=(.75, -.10, .70), elR=(.6, -.7, -.4), handL=(.70, .25, .15), footL=(.08, .28, .05), footR=(.14, .02, 0), fpL=(-16, 10), kneeL=(.5, 1), kneeR=(.7, 1), **g),
         .82: P(st, hips=(.04, -.46, -.72), hipr=(-70, 8, -10), spine=(2, 0, 0), chest=(6, 0, 0), head=(14, 0, 0), handR=(.90, .10, .22), wdR=(.93, .10, .30), elR=(.5, -.8, -.2), handL=(.86, .05, .10), footL=(.14, .34, .20), footR=(.20, .20, .02), fpL=(-55, 16), fpR=(-24, 26), kneeL=(.6, 1), kneeR=(1., 1), **g),
         .94: dict(hips=(.04, -.49, -.74), hipr=(-88, 7, -10), chest=(-2, 0, 0), head=(-8, 0, 12), handR=(.86, -.22, .16), wdR=(.97, -.04, .20), elR=(.3, .3, -1.), handL=(.90, .02, -.10), elL=(.3, .3, -1.), footL=(.16, .42, .14), fpL=(-70, 22)), 1.06: dict(hips=(.04, -.49, -.70), hipr=(-85, 6, -10), chest=(3, 0, 0), head=(4, 0, 14)),
         1.24: dict(hips=(.04, -.50, -.74), hipr=(-89, 2, -10), chest=(-2, 0, 0), head=(-8, 0, 20), handR=(.74, -.50, .14), wdR=(.96, .02, .22), elR=(.3, .3, -1.), handL=(.88, -.12, -.20), elL=(.3, .3, -1.), footL=(.18, .44, .03), footR=(.22, .34, .03), fpL=(-80, 28), fpR=(-74, 36)), D: {}}
    ch = track(k, D); ch['bone:head2'] = ch['head'] * [1, 1, -1.2]; out['death'] = S.solve(ch, settle=True); return out
if __name__ == '__main__': kit_main(make, clips if '--body' not in sys.argv else None, team='#A3262B')
