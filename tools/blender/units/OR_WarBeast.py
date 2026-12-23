"""OR_WarBeast: shaggy siege mammoth, iron face, ram cone on the trunk, war platform with an orc drummer.
Own helpers in this file: Beast (sculpture, rig with a posable trunk), pelt / tuft (fur made of overlapping locks, evaluated per texel),
locks (cheap fur geometry), box, fuse, chain links, clips."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial import cKDTree
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, quad, moves as mv
from kit.anim import track
from kit.mats import C as hexc, mix, val
from kit.main import kit_main

W = 2.6; FLOOR = 1.105          # withers height, height of the platform floor in units of W
quad.KINDS['warbeast'] = dict(hips=(0, .34, .66), spine=(0, .08, .70), chest=(0, -.18, .72), neck=(0, -.34, .80), neck2=(0, -.42, .84), head=(0, -.50, .86), muzzle=(0, -.80, .62),
    farm=(.22, -.22, .56), ffore=(.265, -.18, .35), fcan=(.265, -.20, .165), fhoof=(.265, -.20, .055), ftoe=(.265, -.32, 0), thigh=(.20, .33, .54), shin=(.245, .27, .335), rcan=(.24, .34, .16), rhoof=(.24, .335, .055), rtoe=(.24, .23, 0),
    tail=[(0, .575, .72), (0, .66, .60), (0, .675, .44)], seat=(0, .13, FLOOR + .478 * 1.8 / W), girth=.36, limb=.115)
quad.GAITS['siege'] = dict(ph=dict(RL=0, RR=.5, FL=.22, FR=.72), duty=.64, lift=.095, T=1.13, amp=.60)
TRUNK = [(0, -.76, .70), (0, -.845, .575), (0, -.885, .475), (0, -.93, .04)]

# ====================================================================== the animal
class Beast(quad.Quad):
    def sculpt(s, h=None, skin=1, hoof=2, eye=250, mouth=252, bare=1):
        f = s.f = Field(s.P(-.50, -1.06, -.02), s.P(.50, .74, 1.24), h or .0048 * s.W); f.mir = True; M, Ee = s._t(f, skin); C = dict(mir=False); B, Eb = s._t(f, bare); wd = s.W
        M([(0, -.32, .66), (0, -.04, .63), (0, .24, .63), (0, .41, .62)], [.335, .385, .375, .285], k=.07, flat=.86, up=Z, **C); M([(0, -.36, .86), (0, -.16, .865), (0, .10, .81), (0, .36, .74)], [.165, .180, .155, .13], k=.12, **C)        # barrel, hump
        Ee((0, -.37, .60), (.26, .15, .22), k=.08, **C); M([(.14, -.18, .86), (.255, -.20, .62), (.27, -.19, .38)], [.15, .185, .140], k=.05); M([(.15, .28, .76), (.235, .33, .53), (.245, .29, .34)], [.15, .190, .135], k=.05)
        for a, b, r in (((.267, -.185, .37), (.265, -.20, .06), .128), ((.243, .29, .36), (.24, .325, .06), .122)):
            M([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), b], [r * 1.04, r * .94, r * 1.08], k=.03); f.cyl(s.P(b[0], b[1], .0), s.P(b[0], b[1], .055), r * 1.16 * wd, r * 1.08 * wd, r=.02 * wd, k=.03 * wd, mat=skin)
        M([(0, -.27, .82), (0, -.45, .85)], [.29, .255], k=.07, **C)
        # head: broad skull, scowling brow ridge, deep eyes, cheeks, fleshy tusk sockets, trunk
        Ee((0, -.545, .875), (.228, .200, .230), k=.06, **C); Ee((0, -.505, 1.02), (.165, .150, .115), k=.08, **C); M([(0, -.62, .87), (0, -.725, .75), (0, -.775, .65)], [.185, .150, .125], k=.05, **C); Ee((.150, -.62, .735), (.095, .125, .125), k=.05)
        Ee((.142, -.742, .842), (.052, .040, .034), rot(Y, 18), k=.03, mode='sub'); M([(.035, -.768, .866), (.110, -.744, .882), (.180, -.690, .895), (.215, -.60, .885)], [.022, .029, .026, .016], k=.030); M([(.085, -.775, .800), (.140, -.750, .795), (.195, -.690, .815)], [.014, .017, .012], k=.018)
        f.ball(s.P(.140, -.726, .842), .0250 * wd, k=.001, mat=eye); M([(.100, -.748, .858), (.142, -.748, .866), (.180, -.722, .862)], [.008, .012, .008], k=.008)
        M([(0, -.58, .64), (0, -.69, .555), (0, -.74, .53)], [.130, .080, .05], k=.05, **C)
        M([(.095, -.69, .775), (.140, -.755, .690), (.165, -.795, .625)], [.075, .088, .078], k=.035); f.torus(s.P(.168, -.800, .618), unit(A(.30, -.55, -.75)), .070 * wd, .014 * wd, k=.02 * wd, mat=bare)
        T = [(0, -.74, .72), (0, -.80, .64), (0, -.850, .56), (0, -.885, .46)]; B(T, [.120, .108, .092, .082], k=.04, **C); Q = catmull(A(*T), 13)
        for i in range(3, 13): f.torus(s.P(*Q[i]), unit(A(0, -.45, -1)), (.112 - .0026 * i) * wd, .0045 * wd, k=.010 * wd, mat=bare, mir=False)
        f.muscle([s.P(.16, -.49, .985), s.P(.275, -.48, 1.00), s.P(.355, -.465, .955), s.P(.390, -.455, .875)], np.array([.060, .080, .062, .010]) * wd, k=.025 * wd, flat=.26, up=unit(A(.35, -.9, .35)), mat=skin); f.muscle([s.P(.24, -.515, .985), s.P(.335, -.500, .935)], np.array([.045, .028]) * wd, k=.02 * wd, flat=.35, up=unit(A(.35, -.9, .35)), mode='sub', mat=bare)
        f.displace(lambda p: (noise(p, .16, 3) * .014 + noise(p, .07, 9) * .008) * sstep(.10, .3, p[..., 2] - s.at[2])); f.cut(s.P(0, 0, .0005), -Z, k=.002); return f
    def bones(s, r, parent=None):
        super().bones(r); p = 'm_head'
        for i in range(3): n = f'm_trunk{i+1}'; r.add(n, p, s.P(*TRUNK[i]), s.P(*TRUNK[i + 1]), [.10, .085, .0][i] * s.W); p = n
        return r
    def pose(s, r, ch, f, W_, P):
        super().pose(r, ch, f, W_, P); pa = 'm_head'; h = W_[pa]; Yw = rot(Z, np.degrees(np.arctan2(h[1, 0], h[0, 0])))      # trunk1..3: absolute angles, 0 = hangs, -90 = points forward
        for i in range(3): n = f'm_trunk{i+1}'; W_[n] = Yw @ euler(*ch[n[2:]][f]) if n[2:] in ch else W_[pa]; P[n] = P[pa] + W_[pa] @ (r.pos[n] - r.pos[pa]); pa = n
        return W_, P

# ====================================================================== fur
def flow(q, P, N):
    "direction of the hair on the surface: down, back, parted along the spine; on the face down and outward"
    p = (P - q.at) / W; sx = np.sign(P[:, 0]) * sstep(.0, .06, np.abs(p[:, 0])); up = np.clip(N[:, 2], 0, 1); face = sstep(-.52, -.62, p[:, 1])
    v = np.stack([sx * (.25 + .9 * up), .42 + .5 * up, -np.ones(len(P))], 1) * (1 - face)[:, None] + np.stack([p[:, 0] * 3.2, np.full(len(P), .05), -np.ones(len(P))], 1) * face[:, None]
    v[:, 0] += .28 * noise(P, .30, 31); v[:, 1] += .30 * noise(P, .26, 37); v = v - N * (v * N).sum(1, keepdims=True); return unit(v)
def scatter(V, N, rad, seed=0):
    "Poisson like choice of points with a minimum distance rad (array)"
    g = np.random.default_rng(seed); o = g.permutation(len(V)); T = cKDTree(V); alive = np.ones(len(V), bool); out = []
    for i in o:
        if alive[i]: out.append(i); alive[T.query_ball_point(V[i], rad[i])] = False
    return np.array(out)
PAL = dict(col='#4A3B2E', light='#8E7A62', dark='#17100C')
def pelt(c, seeds=None, bare='#5A463A', q=None, **k):
    """long matted fur: thousands of locks lie on each other like shingles; every texel looks up the lock that is on top.  seeds = (P, D, N, L, w, tone)"""
    S, D, Nn, L, w, tone = seeds; T = cKDTree(S + D * L[:, None] * .5); n = len(c.P); H = np.zeros(n); s_ = np.zeros(n); a_ = np.zeros(n); id_ = np.zeros(n, int) - 1
    for o in range(0, n, 200000):
        P = c.P[o:o + 200000].astype(float); d, j = T.query(P, k=18, workers=-1); r = P[:, None] - S[j]; along = (r * D[j]).sum(-1) / L[j]; B = np.cross(Nn[j], D[j]); ac = (r * B).sum(-1) + .018 * np.sin(along * 4 + j * 1.7) * along; x = np.clip(along, 0, 1); wd = w[j] * np.where(x < .35, .70 + .30 * np.sin(x / .35 * np.pi / 2), np.sqrt(np.clip(1 - (np.clip(x - .35, 0, 1) / .65) ** 1.7, 0, 1))); a = ac / np.maximum(wd, 1e-4); ok = (along > 0) & (along < 1) & (np.abs(a) < 1) & ((Nn[j] * c.N[o:o + 200000][:, None]).sum(-1) > .1)
        sc = np.where(ok, along + .22 * np.sin(j * 12.9898) + .10 * np.sqrt(np.clip(1 - a * a, 0, 1)), -9); b = sc.argmax(1); i = np.arange(len(P)); m = ok[i, b]; id_[o:o + 200000] = np.where(m, j[i, b], -1); s_[o:o + 200000] = np.where(m, x[i, b], 0); a_[o:o + 200000] = np.where(m, a[i, b], 0)
    m = id_ >= 0; t = np.where(m, tone[id_], 0); ww = np.where(m, w[id_], .05); LL = np.where(m, L[id_], .2); fan = a_ * ww * (1 + .4 * s_); st = noise(np.c_[fan / .0085, s_ * LL / .16, id_ * 1.37], 1., 3); fi = noise(np.c_[fan / .0036, s_ * LL / .11, id_ * 2.11], 1., 5); big = fbm(c.P, .7, 2, off=4); bow = np.sqrt(np.clip(1 - a_ ** 2, 0, 1))
    b0 = np.broadcast_to(hexc(PAL['col']), c.P.shape); o = val(b0, 1 + .16 * t + .10 * big + .20 * st + .09 * fi); o = mix(o, hexc(PAL['light']), np.clip(sstep(.45, 1.02, s_ + .16 * st) * .52 + .10 * t + .12 * np.clip(c.N[:, 2], 0, 1), 0, .8)); dk = (1 - sstep(.0, .42, s_)) * .62 + (1 - bow) ** 1.5 * .50 + (1 - c.ao) * .55; o = mix(o, hexc(PAL['dark']), np.clip(dk, 0, .88)); o[~m] = hexc(PAL['dark'])
    return dict(col=o, rough=np.clip(.78 - .10 * bow * s_ + .05 * st, 0, 1), metal=np.zeros(n), h=np.where(m, .010 * s_ * bow ** .6 + .0022 * st * bow + .0005 * fi, 0) * np.clip(LL / .25, .4, 1))
def tuftmat(c):
    "hair locks as geometry: same palette, strands converge at the tip"
    t = c.t; u = c.uv[:, 0]; st = noise(np.c_[u / .0085, c.uv[:, 1] / .16, u * 0 + 2], 1., 3); fi = noise(np.c_[u / .0036, c.uv[:, 1] / .11, u * 0], 1., 5); b0 = np.broadcast_to(hexc(PAL['col']), c.P.shape); x = np.abs(c.along)
    o = val(b0, 1 + .22 * st + .10 * fi); o = mix(o, hexc(PAL['light']), sstep(.45, 1.02, t + .16 * st) * .55); o = mix(o, hexc(PAL['dark']), np.clip((1 - sstep(.02, .50, t)) * .62 + sstep(-.6, -1.6, st) * .25, 0, .85))
    return dict(col=o, rough=np.full(len(t), .74) + .05 * st, metal=np.zeros(len(t)), h=.0040 * st + .0014 * fi)
def locks(spec, mat, name='locks', bind='skin:m_', dens=.7, variants=8, seed=1, lift_=.045):
    """fur geometry: spec = [(root, direction, outward normal, length, half width)].  A clump with three uneven tips, 7 triangles; all clumps share a few texture islands.
    The high poly borrows the normal of the coat below, so that clumps melt into the fur instead of looking like leaves"""
    g = np.random.default_rng(seed); H, Lo, HN = [], [], []; F0 = np.array([(0, 1, 3), (0, 3, 2), (1, 4, 3), (1, 5, 4), (2, 3, 6), (3, 4, 7), (4, 5, 8)]); shp = []
    for _ in range(variants): e = g.uniform(-.08, .08, 8); shp.append(np.array([(-.42, 0), (.42, 0), (-1, .44 + e[0]), (-.36 + e[1], .52), (.30 + e[2], .50), (1, .42 + e[3]), (-.98 + e[4] * 2, .84 + e[5]), (e[6] * 2, 1.0), (.80 + e[7] * 2, .78 + e[5])]))
    sub = [(i / 5, j / 5) for i in range(6) for j in range(6 - i)]; ix = {q: n for n, q in enumerate(sub)}; SF = []
    for i in range(5):
        for j in range(5 - i):
            a, b, c_, d = (i / 5, j / 5), ((i + 1) / 5, j / 5), (i / 5, (j + 1) / 5), ((i + 1) / 5, (j + 1) / 5); SF.append((ix[a], ix[b], ix[c_]))
            if d in ix: SF.append((ix[b], ix[d], ix[c_]))
    sub = np.array(sub); SF = np.array(SF); B = np.c_[1 - sub.sum(1), sub]
    for i, (p, d, n, L, w) in enumerate(spec):
        v = i % variants; q = shp[v]; d = unit(d); b = unit(np.cross(n, d)); n = np.cross(d, b); x, y = q[:, 0], q[:, 1]; lift = np.interp(y, [0, .25, .5, 1], [-.055, .01, lift_, .030]) + .32 * w * (1 - x * x) * (y > .1) * (y < .7) + .03 * (y > .7)
        V = p + np.outer(x * w * (1 - .25 * (y > .7)), b) + np.outer(y * L, d) + np.outer(lift, n); F = F0 if np.cross(V[1] - V[0], V[3] - V[0]) @ n > 0 else F0[:, ::-1]; uv = np.c_[x * .085 + v * .4, y * .42]; m = Mesh(V, F); m.UV = uv[F]; m.chart = np.zeros(7, int); Lo.append(m)
        h = Mesh(np.concatenate([B @ V[f] for f in F]), np.concatenate([SF + k * len(B) for k in range(7)]), uv=np.concatenate([B @ (uv - [v * .4, 0])[f] for f in F]) + [v * .37, 0], t=np.concatenate([B @ y[f] for f in F]), along=np.concatenate([B @ x[f] for f in F])); H.append(h); HN.append(unit(n + np.outer(h.at['along'] * .55, b) + .12 * d))
    hi = join(H); hi.set(mat=mat); hi._N = np.concatenate(HN); return Part(name, hi, bind, lo=join(Lo), dens=dens, group=1, keep='all')

# ====================================================================== small builders
def fuse(ps, name, bind=None, **k):
    "several parts -> one (identical texture coordinates share texels)"
    ps = [q for p in ps for q in (p if isinstance(p, (list, tuple)) else [p])]; a = ps[0]; q = Part(name, join([p.hi for p in ps]), bind or a.bind, lo=join([p.lo for p in ps]), dens=k.pop('dens', a.dens), held=a.held, **k); q.stamps = [s for p in ps for s in p.stamps]; return q
def box(c, half, mat, bind='m_spine', name='box', R=None, r=.014, step=.035, crook=.012, seed=0, share=0, **k):
    "crooked hewn beam or iron fitting: 12 triangles, rounded worn edges in the bake.  Grain along the longest side"
    h = np.asarray(half, float); R = np.eye(3) if R is None else np.asarray(R); L = int(np.argmax(h)); a, b = (L + 1) % 3, (L + 2) % 3; g = np.random.default_rng(seed); J = g.uniform(-1, 1, (2, 2, 2, 3)) * crook; c = np.asarray(c, float); off = g.uniform(0, 9, 2)
    def put(q):
        x = np.clip(q / h * .5 + .5, 0, 1); d = 0
        for i in (0, 1):
            for j in (0, 1):
                for l in (0, 1): d = d + J[i, j, l] * ((x[:, 0] if i else 1 - x[:, 0]) * (x[:, 1] if j else 1 - x[:, 1]) * (x[:, 2] if l else 1 - x[:, 2]))[:, None]
        return (q + d) @ R.T + c
    cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; per = np.r_[0, np.cumsum([2 * h[a], 2 * h[b], 2 * h[a], 2 * h[b]])]; quads = []
    def pt(i, z): v = np.zeros(3); v[a] = cs[i % 4][0] * h[a]; v[b] = cs[i % 4][1] * h[b]; v[L] = z * h[L]; return v
    for i in range(4): quads.append(([pt(i, -1), pt(i + 1, -1), pt(i + 1, 1), pt(i, 1)], [(per[i], 0), (per[i + 1], 0), (per[i + 1], 2 * h[L]), (per[i], 2 * h[L])]))
    ca = [(cs[i][0] * h[a], cs[i][1] * h[b]) for i in range(4)]; quads.append(([pt(i, 1) for i in range(4)], [(x + h[a], y + 2 * h[L] + h[b] + .05) for x, y in ca])); quads.append(([pt(i, -1) for i in (0, 3, 2, 1)], [(ca[i][1] + h[b] + 2 * h[a] + .05, ca[i][0] + 2 * h[L] + h[a] + .05) for i in (0, 3, 2, 1)]))
    V, F, UV, Hs = [], [], [], []
    for i, (p, uv) in enumerate(quads):
        n = len(V) * 1; V += p; F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]; UV += [[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]]; p = np.array(p); uv = np.array(uv); m0 = max(int(np.linalg.norm(p[1] - p[0]) / step), 5); m1 = max(int(np.linalg.norm(p[3] - p[0]) / step), 5); w = lambda m, l: np.unique(np.r_[0, r / l * .35, r / l * .7, r / l, np.linspace(0, 1, m + 1)[1:-1], 1 - r / l, 1 - r / l * .7, 1 - r / l * .35, 1].clip(0, 1)); x = w(m0, np.linalg.norm(p[1] - p[0])); y = w(m1, np.linalg.norm(p[3] - p[0])); X_, Y_ = np.meshgrid(x, y, indexing='ij'); bl = lambda e: (e[0] * ((1 - X_) * (1 - Y_))[..., None] + e[1] * (X_ * (1 - Y_))[..., None] + e[2] * (X_ * Y_)[..., None] + e[3] * ((1 - X_) * Y_)[..., None]).reshape(-1, len(e[0])); q = bl(p); co = np.clip(q, -(h - r), h - r); q = co + r * unit(q - co) * (np.abs(q - co).max(1, keepdims=True) > 1e-9); Hs.append(Mesh(q, grid_faces(len(x), len(y)), uv=bl(uv) + off))
    H_ = join(Hs); _, ix, inv = np.unique(np.round(H_.V / 1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); hi = Mesh(H_.V[ix], inv.ravel()[H_.F], uv=H_.at['uv'][ix]); hi.V = put(hi.V); hi.V = hi.V + hi.N * (noise(hi.V, .09, 3) * .0022)[:, None]; hi.set(mat=mat); lo = Mesh(put(np.array(V)), np.array(F)); lo.UV = np.array(UV, float); lo.chart = np.zeros(len(F), int); return Part(name, hi, bind, lo=lo, dens=k.pop('dens', .7), group=1, **k)
def link(c, d, n, L, r, mat, bind, w=.62):
    "one chain link, long side d, opening faces n"
    d = unit(d); n = unit(n - d * (np.asarray(n) @ d)); b = np.cross(n, d); t = np.linspace(0, 2 * np.pi, 25); return hard.bar(np.asarray(c) + np.outer(np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8, d) * L * .5 + np.outer(np.sin(t), b) * L * .5 * w, [r], bind, 'link', n=3, k=6, hi_n=14, up=n, mat=mat, cap=False)
def chain(P, mat, bind, L=.19, r=.023, side=X):
    P = np.asarray(P, float); l = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(int(round(l / (L * .74))), 2); C_ = catmull(P, n + 1); out = []
    for i in range(n): d = C_[i + 1] - C_[i]; q = unit(np.cross(d, side)); out.append(link((C_[i] + C_[i + 1]) / 2, d, q if i % 2 else np.cross(unit(d), q), L, r, mat, bind))
    return out
def beast_emblem():
    "painted war sign: horned beast skull over crossed tusks"
    hd = [(-.16, .56), (0, .50), (.16, .56), (.36, .44), (.44, .16), (.30, -.02), (.22, -.16), (.17, -.52), (.08, -.66), (0, -.60), (-.08, -.66), (-.17, -.52), (-.22, -.16), (-.30, -.02), (-.44, .16), (-.36, .44)]; horn = emblem.taper([(.30, .40), (.56, .46), (.78, .66), (.82, .98)], [.13, .12, .085, .004]); tusk = emblem.taper([(.20, -.34), (.46, -.42), (.68, -.66), (.70, -.98)], [.05, .095, .075, .004])
    eye = [(.10, .16), (.20, .26), (.33, .22), (.32, .08), (.20, .03)]; nose = [(.02, -.26), (.10, -.36), (.09, -.50), (.03, -.46)]; crack = [(-.03, .52), (.03, .36), (-.02, .24), (.05, .36), (.01, .52)]; m = emblem.mir; return emblem.Emblem([hd, horn, m(horn), tusk, m(tusk)], [eye, m(eye), nose, m(nose), crack], rough=.007)

# ====================================================================== the unit
def make(draft=False):
    b = Body(1.80, 'orc', legsp=3.4); c = Character('OR_WarBeast', b, draft=draft, tex=2048, gradient=(.84, 1.06)); r = c.rig; Hb = b.H; g = np.random.default_rng(4); st_ = .012 if not draft else .02
    # ---- materials: drummer (human scale) and beast (sz = coarser detail)
    skin = c.mat('orcskin'); eye = c.mat('eye', iris='#E08A2A', white='#C9BC94', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.56); tooth = c.mat('bone', col='#DDD0AE'); mouth = c.mat('plain', col='#2A1212'); c.alias = {250: eye, 251: tooth, 252: mouth}
    iron = c.mat('iron', col='#5C5E62', sz=2.4, rust=.07, wear=1.15, hammered=1.1, light=(.70, .70, .70), metal=.62); dark_iron = c.mat('iron', col='#43464A', sz=2.2, rust=.10, light=(.60, .60, .60), metal=.60); bright = c.mat('iron', col='#8C9096', sz=2., rough=.36, rust=.04, light=(.92, .92, .91), metal=.70); ramm = c.mat('iron', col='#6E7074', sz=2.6, rust=.08, wear=1.4, hammered=1., light=(.78, .78, .77), metal=.66)
    lea = c.mat('leather', col='#4A3223', sz=2.); dlea = c.mat('leather', col='#2F2119', sz=1.6); team = c.mat('cloth', team=1, wear=1.1, dirt=.8, weave=1.4); wood = c.mat('wood', col='#6E4E34', ring=.016, light='#9A7B55'); wood2 = c.mat('wood', col='#573D29', ring=.014, light='#84684A'); bone = c.mat('bone', col='#CDBE97', sz=1.6); ivory = c.mat('bone', col='#D8CBA4', sz=2.6, root='t', dark='#4A3420'); dark = c.mat('plain', col='#150E0B'); paint = c.mat('bone', col='#D2C6A6', crack=.3, rough=.85); rope = c.mat('leather', col='#A88A60', light='#D2BA8C', sz=1.4); hidec = c.mat('leather', col='#C2AC84', light='#E0CFA8', rough=.7, sz=2.2); hair = c.mat('hair', col='#211A17'); nail = c.mat('horn', col='#5A4A38', tip='#A08A66', sz=2.)
    beye = c.mat('eye', iris='#8E3A16', white='#2A1812', centers=None, size=.70); bare = c.mat('skin', col='#54443A', blush='#6A4A3E', dark='#1E1512', light=1.25, rough=.68, sz=2.4, wart=1.)
    E = beast_emblem()
    # ================================================= beast
    q = Beast('warbeast', W, rider=b).mount(c); P = q.P; S_ = []; pelt_m = c.mat(pelt, seeds=S_); tuft_m = c.mat(tuftmat); c.Hz = 4.7; G1 = dict(group=1)
    c.mats[beye][1]['centers'] = [P(.140 * s, -.726, .842) for s in (1, -1)]; f = q.sculpt(h=(.0048 if not draft else .0085) * W, skin=pelt_m, bare=bare, eye=beye); m = f.mesh(); m.at['mat'][(np.abs(m.V[:, 1] - P(0, -.86, 0)[1]) < .12 * W) & (m.at['mat'] == pelt_m) & (np.abs(m.V[:, 0]) < .085 * W) & (m.V[:, 2] < P(0, 0, .60)[2])] = bare
    def coat_w(V, memo={}):
        from kit.char import decimate
        if 't' not in memo: use = [n_ for n_ in r.names if r.rad[n_] > 0 and n_.startswith('m_') and not any(n_ in k_['bones'] for k_ in r.chains.values())]; q_ = decimate(m, 24000); memo['w'] = r.skin(q_, .035 * W, use); memo['t'] = cKDTree(q_.V)
        dd, jj = memo['t'].query(V, k=4); ww = 1 / (dd + 1e-3) ** 2; ww /= ww.sum(1, keepdims=True); d = {k_: (v_[jj] * ww).sum(1) for k_, v_ in memo['w'].items()}; v = loc(V); tr = sum(d.get(f'm_trunk{i}', 0) for i in (1, 2, 3)); hd = sstep(-.40, -.49, v[:, 1]) * sstep(.52, .62, v[:, 2]) * (1 - np.clip(tr, 0, 1)); d = {k_: v_ if k_.startswith('m_trunk') else v_ * (1 - hd) for k_, v_ in d.items()}; d['m_head'] = d['m_head'] + hd; return d
    loc = lambda V: (V - q.at) / W
    p = Part('beast', m, coat_w, tris=3990, dens=.88, keep='cull', **G1); p.src = m; hy = P(0, -.44, 0)[1]; p.zones = [(lambda v: v[:, 1] < hy, 1.5)]; p.weight = lambda V: 1 + 1.3 * (V[:, 1] < P(0, -.52, 0)[1]) + .35 * (V[:, 2] < P(0, 0, .36)[2]); c.add(p)
    # locks of the painted fur
    loc = lambda V: (V - q.at) / W; pv = loc(m.V); short = np.maximum(sstep(-.56, -.66, pv[:, 1]), sstep(.26, .32, np.abs(pv[:, 0])) * (pv[:, 1] < -.42) * (pv[:, 2] > .85)); LL = .34 - .20 * short + .05 * sstep(.6, .3, pv[:, 2]); ix = scatter(m.V, m.N, LL * (.24 if not draft else .34), 3); SP, SN = m.V[ix], m.N[ix]; D = flow(q, SP, SN); k = len(ix); L_ = LL[ix] * g.uniform(.75, 1.3, k); S_ += [SP - D * L_[:, None] * .3, D, SN, L_, L_ * g.uniform(.17, .25, k), g.normal(size=k).clip(-1.6, 1.6)]
    # nails
    ns = []
    for fx, fy, rr in ((.265, -.20, .146), (.24, .325, .139)):
        for sx in (1, -1):
            for an, sc in ((-58, .85), (-20, 1.05), (18, 1.08), (54, .9)):
                d = rot(Z, an * -sx) @ FRONT; e = P(fx * sx, fy, 0) + d * rr * W * .90; ns.append(hard.bar([e + A(0, 0, .175 * sc) - d * .05, e + d * .055 + A(0, 0, .135 * sc), e + d * .125 + A(0, 0, .065), e + d * .165 + A(0, 0, .012)], np.array([.066, .094, .082, .022]) * sc, lambda V: {}, 'nail', n=4, k=2, flat=1.25, up=Z, mat=nail, hi_n=16))
    def foot_w(V): v = loc(V); fr = v[:, 1] < .05; l = v[:, 0] > 0; return {f'm_{n}.{S}': ((fr if n == 'fhoof' else ~fr) & (l if S == 'L' else ~l)).astype(float) for n in ('fhoof', 'rhoof') for S in 'LR'}
    c.add(fuse(ns, 'nails', foot_w, dens=.55, keep='all', **G1))
    # tusks with iron bands
    for sx, S in ((1, 'L'), (-1, 'R')):
        T = [(.135, -.735, .705), (.180, -.815, .600), (.265, -.930, .485), (.365, -1.045, .450), (.430, -1.120, .530), (.420, -1.150, .660)]; T = np.array([P(x * sx, y, z) for x, y, z in T]); R_ = np.array([.056, .060, .057, .048, .034, .004]) * W; t = c.add(hard.bar(T, R_, 'm_head', 'tusk.' + S, n=8, k=8, mat=ivory, dens=.62, hi_n=32, up=X, **G1)); Cc = catmull(T, 60)
        t.line(Cc[6:50] + A(0, -.09, .05), .012, -.004, taper=True, tint=(.6, .5, .4))
        i = 21; tr = .0585 * W; d = unit(Cc[i + 2] - Cc[i - 2]); bd = c.add(am.lathe([(tr * 1.02, -.075), (tr * 1.10, -.070), (tr * 1.10, .060), (tr * 1.0, .066)], 'm_head', 'band.' + S, n=9, axis=d, c=Cc[i], mat=iron, dens=.7, cap=False, **G1)); bd.dots(hard.rivet_ring(Cc[i], d, tr * 1.10, 8), .020, .012, bright)
    # ---- iron face
    Wp = lambda a, e, th, front, off, n=(60, 44), **k: hard.Wrap(f, P(*a), P(*e), th=th, front=front, off=off, relax=2.2, n=n, rmax=1.5, first=True, **k)
    hd = lambda t: np.interp(np.abs(2 * t - 1), [0, .22, .50, .78, 1], [.92, .78, .69, .72, .56]); fo = Wp((0, -.40, 1.12), (0, -.62, .76), (-86, 86), A(0, -.853, .521), .040, add=lambda u, v: .030 * np.exp(-((u - .5) / .035) ** 2)); lo = lambda t: .10 + .14 * np.abs(2 * t - 1) ** 1.5
    us = np.array([0, .11, .25, .39, .5, .61, .75, .89, 1]); bp = c.add(hard.plate(hard.edgecurve(fo, lo, hd), 'm_head', 'brow', us=us, nv=4, nu=8, thick=.030, bevel=.012, lip=.035, step=st_, mat=iron, dens=.85, **G1)); bp.trim(.034, .009, dark_iron); bp.studs(.085, .155, .021, .017, bright)
    cen = hard.plate(lambda u, v: fo(.5 + (u - .5) * (.30 - .06 * v), np.interp(np.abs(2 * u - 1), [0, 1], [.34, .42]) * (1 - v) + v * np.interp(np.abs(2 * u - 1), [0, 1], [.955, .70]), extra=.034), 'm_head', 'crest', nu=4, nv=3, thick=.028, bevel=.012, lip=.03, step=st_, mat=iron, dens=.9, **G1); cen.trim(.030, .008, bright); cen.studs(.062, .16, .019, .016, bright); c.add(cen)
    na = Wp((0, -.585, .875), (0, -.695, .60), (-84, 84), A(0, -.928, .372), .036, add=lambda u, v: .034 * np.exp(-((u - .5) / .05) ** 2)); nlo = lambda t: np.interp(np.abs(2 * t - 1), [0, .25, .55, 1], [.10, .34, .58, .66]); nhi = lambda t: np.interp(np.abs(2 * t - 1), [0, .35, .7, 1], [.90, .80, .92, 1.0])
    np_ = c.add(hard.plate(hard.edgecurve(na, nlo, nhi), 'm_head', 'nose', us=us, nv=3, nu=8, thick=.030, bevel=.012, lip=.035, step=st_, mat=iron, dens=.95, **G1)); np_.trim(.030, .009, dark_iron); np_.studs(.075, .14, .020, .017, bright)
    sp = []
    for u, v, L in ((.5, .20, .17), (.5, .36, .15), (.28, .30, .13), (.72, .30, .13), (.16, .46, .11), (.84, .46, .11)): u_, v_ = np.array([u]), np.array([v]); e = fo(u_, v_)[0]; nn = unit(fo(u_, v_, extra=.1)[0] - e); sp.append(hard.spike(e - nn * .01, nn, L, .038, 'm_head', mat=bright, n=5, k=1))
    # cheek plates behind the eyes
    for sx, S in ((1, 'L'), (-1, 'R')):
        ck = Wp((0, -.50, 1.0), (0, -.53, .56), (58 * sx, 104 * sx) if sx > 0 else (-104, -58), FRONT, .050, n=(30, 40)); pl = c.add(hard.plate(hard.edgecurve(ck, lambda t: .32 + .10 * np.abs(2 * t - 1), lambda t: np.interp(t, [0, .25, .5, .75, 1], [.70, .82, .74, .88, .66])), {'m_head': .8, 'm_neck2': .2}, 'cheek.' + S, us=[0, .25, .5, .75, 1], nv=2, nu=4, thick=.026, bevel=.010, lip=.03, step=st_, mat=iron, dens=.7, **G1)); pl.trim(.028, .008, dark_iron); pl.studs(.065, .13, .018, .014, bright)
    # ---- ram cone on the trunk
    ax = unit(P(*TRUNK[3]) - P(*TRUNK[2])); top = P(*TRUNK[2]); rm = c.add(am.lathe(np.array([(.080, -.035), (.104, -.030), (.118, .000), (.146, .036), (.1535, .072), (.166, .076), (.166, .110), (.1535, .114), (.144, .178), (.152, .182), (.148, .214), (.134, .218), (.112, .286), (.119, .289), (.111, .320), (.096, .324), (.052, .392), (.004, .460)]) * W, 'm_trunk3', 'ram', n=12, axis=ax, c=top, mat=ramm, dens=.95, **G1))
    for z, rr, n in ((.093, .167, 14), (.198, .151, 13), (.305, .116, 10)): rm.dots(hard.rivet_ring(top + ax * z * W, ax, rr * W, n), .026, .020, bright)
    Fr = frame(ax, X)
    for i in range(6):
        t = i * np.pi / 3 + .5; e = Fr[:, 0] * np.cos(t) + Fr[:, 1] * np.sin(t)
        for z0, z1, r0, r1 in ((.116, .176, .1535, .1445), (.220, .284, .1335, .1125), (.036, .070, .146, .1535)): rm.line([top + ax * z0 * W + e * r0 * W, top + ax * z1 * W + e * r1 * W], .010, -.005)
    for i in range(5): t = g.uniform(0, 6.3); z = g.uniform(.13, .40); a_ = [top + ax * (z + .012 * j) * W + (Fr[:, 0] * np.cos(t + .10 * j) + Fr[:, 1] * np.sin(t + .10 * j)) * np.interp(z + .012 * j, [.114, .178, .218, .286, .324, .392], [.1535, .144, .134, .112, .096, .052]) * W for j in range(5)]; rm.line(a_, .014, -.006, taper=True, tint=(1.35, 1.35, 1.35))
    ring = lambda ce, n, R0, rr, bd: am.torus(ce, n, R0, rr, bd, mat=dark_iron, n=10, k=4)
    fy = lambda x, z: (lambda o: o + FRONT * f.rays(o[None], FRONT[None], 0, 2.6, n=200)[0])(P(x, -.30, z))
    chw = lambda V: (lambda t: {'m_head': 1 - t, 'm_trunk3': t})(sstep(P(0, 0, .63)[2], P(0, 0, .50)[2], V[:, 2])); ch = []; hub = fy(0, .575) + A(0, -.075, 0); ch.append(ring(hub, A(0, -1, .35), .062, .021, chw))
    for sx in (1, -1):
        a0 = fy(.088 * sx, .655) + A(0, -.045, 0); ch.append(ring(a0, A(.3 * sx, -1, .2), .072, .022, chw)); mid = (a0 + hub) / 2 + A(0, -.05, -.035); ch += chain([a0 + A(-.05 * sx, -.02, -.05), mid, hub + A(.05 * sx, -.02, .03)], bright, chw, side=Z); e = top + ax * .055 * W + unit(A(.86 * sx, -.62, 0)) * .150 * W; ch += chain([hub + A(.04 * sx, 0, -.05), (hub + e) / 2 + A(.04 * sx, -.07, 0), e], bright, chw); 
    e = top + ax * .012 * W + FRONT * .135 * W; ch += chain([hub + A(0, 0, -.06), e], bright, chw); c.add(fuse(ch, 'chains', chw, dens=.6, keep='all', **G1)); c.add(fuse(sp, 'spikes', 'm_head', dens=.6, **G1))
    # ================================================= harness: war blanket, girths, sash, flank armour
    bw = lambda V: (lambda y: {'m_chest': sstep(-.10, -.26, y), 'm_spine': (1 - sstep(-.10, -.26, y)) * (1 - sstep(.18, .40, y)), 'm_hips': sstep(.18, .40, y)})(loc(V)[:, 1])
    under = lambda G: np.concatenate([G[..., :2], np.minimum(G[..., 2:], P(0, 0, FLOOR)[2] - .085)], -1)    # nothing may come up through the platform
    BW = hard.Wrap(f, P(0, -.25, .70), P(0, .60, .70), th=(-124, 124), front=Z, off=.045, relax=2.5, n=(96, 50), rmax=1.6, first=True); hem, hv = cl.torn(4, .16, 7); hv = np.unique(np.r_[hv, 1.]); reach = lambda v: hem(v) * np.interp(v, [0, .5, .8, 1], [.98, 1., .90, .56]); rh, hu_ = cl.torn(5, .17, 23); hu_ = np.unique(np.r_[hu_, .5])
    def blanket(u, v): x = (u - .5) * 2; e = np.abs(x); return under(BW(.5 + .5 * x * reach(v), v * (1 - (1 - rh(u)) * sstep(.3, 1, v)), extra=(.022 * np.sin(v * 26 + 2 * x) + .012 * np.sin(v * 47 + 5 * x)) * sstep(.35, 1, e) + .05 * sstep(.6, 1, e) ** 2))
    bl = c.add(hard.plate(blanket, bw, 'blanket', us=np.unique(np.r_[hu_, np.linspace(0, 1, 7)[1:-1]])[::1], vs=hv, thick=.018, bevel=.006, lip=.02, step=.018, mat=team, dens=.62, **G1)); bl.trim(.050, .006, dlea, at=.035)
    for sx in (1, -1):
        t = np.radians(47 * sx); y = .425; e = BW(np.array([.5 + .5 * 40 * sx / 118]), np.array([.755]))[0]; n = unit(A(np.sin(np.radians(40 * sx)), .35, np.cos(np.radians(40)))); up = unit(A(-sx * .55, -.75, .3)); up = unit(up - n * (up @ n)); bl.emblem(E, e, np.cross(up, n), up, .27, .003, paint, n=n, depth=.30, wear=.2)
    GW = lambda y, w: hard.Wrap(f, P(0, y - w, .64), P(0, y + w, .64), front=Z, off=.075, relax=3, n=(72, 8), rmax=1.6, first=True)
    s_ = c.add(hard.plate((lambda gw: lambda u, v: under(gw(u, v)))(GW(.055, .036)), bw, 'girth', nu=15, nv=1, closed=True, thick=.022, bevel=.008, lip=.01, step=.02, mat=lea, dens=.45, **G1)); s_.trim(.010, -.004, at=.014, line=False); s_.studs(.093, .24, .026, .015, bright)
    SW = hard.Wrap(f, P(0, -.16, .665), P(0, -.16, .575), th=(-112, 112), front=FRONT, off=.055, relax=3, n=(80, 16), rmax=1.6, first=True); sa = c.add(hard.plate(lambda u, v: SW(u, v + 0 * u, extra=.020 * np.sin(v * 15 + 3 * np.sin(u * 9))) + A(0, 0, -1) * (.10 * np.sin(np.pi * u))[..., None], {'m_chest': 1.}, 'sash', nu=11, nv=2, thick=.020, bevel=.008, lip=.015, step=.016, mat=team, dens=.6, **G1)); sa.trim(.022, .005, dlea, at=.0)
    FW = {sx: hard.Wrap(f, P(0, -.345, .70), P(0, .30, .70), th=(30, 116) if sx > 0 else (-116, -30), front=Z, off=.09, relax=3, n=(50, 50), rmax=1.7, first=True) for sx in (1, -1)}; sk = []
    for sx, S in ((1, 'L'), (-1, 'R')):
        fw = FW[sx]; th = lambda d, sx=sx: (d - 30) / 86 if sx > 0 else 1 - (d - 30) / 86; ps = []
        for row, (d0, d1, ex) in enumerate(((41, 74, .055), (67, 99, .0))):
            for col, (v0, v1) in enumerate(((.0, .37), (.31, .69), (.63, 1.))):
                e_ = ex + .026 * (2 - col) * (1 if row else .8); pt = 9 if row else 6
                def SF(u, v, fw=fw, d0=d0, d1=d1, v0=v0, v1=v1, e_=e_, pt=pt, row=row, col=col): d = d0 + (d1 - (5 if col == 2 else 0) + pt * (1 - np.abs(2 * v - 1)) - pt * .5 - d0) * u; return fw(th(d), v0 + (v1 - v0) * v, extra=e_ + .05 * u ** 2 + .035 * np.exp(-((v - .5) / .10) ** 2))
                pl = hard.plate(SF, bw, 'fl', nu=2, vs=[0, .25, .5, .75, 1] if row else [0, .5, 1], thick=.028, bevel=.012, lip=.03, step=st_, mat=iron if (row + col) % 2 else dark_iron, dens=.62, out=lambda G, sx=sx: G - P(0, 0, .7) * A(0, 1, 1) - G * A(0, 1, 0), **G1); pl.trim(.034, .009, dark_iron if (row + col) % 2 else iron); pl.studs(.075, .16, .020, .016, bright); ps.append(pl)
                for uu, vv, L in (((.80, .5, .27), (.62, .17, .20), (.62, .83, .20)) if row else ((.72, .5, .19),)):
                    u_, v_ = np.array([uu]), np.array([vv]); e = SF(u_, v_)[0]; n = unit(e - SF(u_, v_, e_=e_ - .2)[0]); n = unit(n + A(0, -.12, .12)); sk.append(hard.spike(e - n * .02, n, L, .066 if row else .050, bw, mat=bright, n=4, k=1, bend=0.))
        for i, pl in enumerate(ps): pl.name = f'flank{i}.{S}'; c.add(pl)
    c.add(fuse(sk, 'flankspikes', bw, dens=.5, **G1))
    # ================================================= platform (metres from the middle of the floor)
    O = P(0, 0, FLOOR); F_ = lambda x, y, z: O + A(x, y, z); bx = lambda c_, h_, m_, **k: box(F_(*c_), h_, m_, **k); fl = []; w_ = [wood, wood2]
    for i, y in enumerate(np.linspace(-.76, .66, 7)): fl.append(bx((g.uniform(-.03, .03), y, -.035 + g.uniform(-.008, .008)), (.80 + g.uniform(-.03, .05), .112, .034), w_[i % 2], seed=i))
    c.add(fuse(fl, 'floor', 'm_spine', **G1)); wl = []
    for i, (z, h) in enumerate(((.085, .085), (.265, .080), (.435, .078))): wl.append(bx((g.uniform(-.03, .03), -.885 + .012 * i, z), (.80 - .02 * i + g.uniform(0, .05), .050, h), w_[(i + 1) % 2], seed=20 + i))
    for sx in (1, -1):
        for i, (z, y0, y1) in enumerate(((.09, -.82, .70), (.27, -.84, .60))): wl.append(bx((.80 * sx + .01 * i * sx, (y0 + y1) / 2, z), (.045, (y1 - y0) / 2, .078), w_[i % 2], seed=30 + i + 5 * sx))
        for y in (-.80, .62): wl.append(bx((.80 * sx, y, .16 if y > 0 else .22), (.070, .070, .30 if y > 0 else .40), wood2, seed=int(50 + 9 * y + sx)))
        for y in (-.62, .48):    # struts that carry the load on the flanks
            a, e = F_(.70 * sx, y, -.06), F_(1.02 * sx, y + .03, -.66); d = unit(e - a); wl.append(box((a + e) / 2, (.055, .055, .36), wood, R=frame(d, Y), seed=int(70 + 9 * y + sx)))
        wl.append(bx((.44 * sx, -.02, -.125), (.075, .86, .060), wood2, seed=80 + sx))
    wl.append(bx((0, .735, .075), (.80, .045, .075), wood, seed=90)); c.add(fuse(wl, 'walls', 'm_spine', **G1))
    pole = c.add(hard.bar([F_(-1.24, -.93, .60), F_(-1.10, -.935, .585), F_(-.5, -.95, .575), F_(0, -.95, .58), F_(.5, -.95, .575), F_(1.10, -.935, .595), F_(1.24, -.93, .615)], [.006, .052, .064, .068, .064, .052, .006], 'm_spine', 'pole', n=6, k=5, mat=wood, dens=.7, **G1)); fit = []; lash = []
    for sx in (1, -1):
        fit += [bx((.50 * sx, -.945, .27), (.060, .018, .265), dark_iron, seed=3, crook=.004, r=.008).dots([F_(.50 * sx, -.965, z) for z in (.07, .20, .33, .46)], .020, .015, bright), bx((.845 * sx, -.83, .30), (.018, .10, .075), dark_iron, seed=5, crook=.004, r=.008).dots([F_(.866 * sx, y, .30) for y in (-.88, -.78)], .018, .013, bright)]
        for x in (.30, .665, 1.065): lash.append(hard.bar([F_((x - .035) * sx, -.947, .578), F_((x + .035) * sx, -.945, .578)], [.076], 'm_spine', 'lash', n=5, k=1, mat=dlea))
        for y in (-.80, .62): lash.append(hard.bar([F_(.805 * sx, y, .20), F_(.805 * sx, y, .29)], [.112], 'm_spine', 'lash', n=5, k=1, mat=rope))
    c.add(fuse(fit, 'fittings', 'm_spine', **G1)); lp = c.add(fuse(lash, 'lashings', 'm_spine', dens=.6, **G1))
    roll = c.add(hard.bar([F_(-.72, .56, -.19), F_(0, .56, -.17), F_(.72, .56, -.19)], [.10, .12, .10], 'm_spine', 'roll', n=7, k=2, mat=hidec, dens=.4, **G1))
    # corner posts: huge bones in iron sockets at the front, raked tusks at the back
    for sx, S in ((1, 'L'), (-1, 'R')):
        a = F_(.70 * sx, -.80, .50); d = unit(A(.20 * sx, -.10, 1)); kb = am.lathe([(.082, 0), (.072, .10), (.066, .26), (.074, .38), (.100, .45), (.112, .50), (.100, .555), (.050, .585), (.002, .580)], 'm_spine', 'post', n=7, axis=d, c=a, mat=bone, dens=.85, **G1); so = am.lathe([(.115, -.06), (.125, -.05), (.118, .05), (.108, .065), (.080, .068)], 'm_spine', 'socket', n=7, axis=d, c=a, mat=iron, dens=.7, **G1); so.dots(hard.rivet_ring(a + d * .0, d, .122, 7), .016, .012, bright); wr = am.lathe([(.070, .20), (.084, .205), (.082, .285), (.070, .29)], 'm_spine', 'postwrap', n=7, axis=d, c=a, mat=dlea, dens=.6, **G1); [wr.line(hard.rivet_ring(a + d * z, d, .083, 24), .010, -.004) for z in (.225, .245, .265)]; c.add(fuse([kb, so, wr], 'post.' + S, 'm_spine', **G1))
        a = F_(.80 * sx, .64, .36); c.add(hard.bar([a, a + A(.10 * sx, .05, .22), a + A(.12 * sx, .02, .46), a + A(.03 * sx, -.07, .70)], [.070, .062, .044, .004], 'm_spine', 'horn.' + S, n=6, k=4, mat=ivory, dens=.8, **G1))
    # trophies
    def sockets(p, ce, n, up, size, holes):
        n = unit(n); up = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); Rm = np.stack([np.cross(up, n), up, n], 1); p.hi.at['mat'][:] = bone
        for h, rr in holes: p.region(lambda V, h=A(*h), rr=A(*rr): sstep(1.10, .93, np.linalg.norm((np.abs((V - ce) @ Rm * A(1, 0, 0)) + (V - ce) @ Rm * A(0, 1, 1) - h * size) / (rr * size), axis=1)), tint=(.10, .075, .06))
        return c.add(p)
    BH = [((.20, .16, .38), (.125, .115, .18)), ((.06, -.62, .52), (.045, .11, .09))]; OH = [((.17, .06, .46), (.145, .135, .21))]
    sk_ = lambda ce, n, up, size, holes, **k: sockets(ar.skull(ce, n, up, size, 'm_spine', bone, dark, **k, **G1), ce, n, up, size, holes)
    sk_(F_(0, -1.01, .36), A(0, -1, .05), Z, .35, BH, kind='beast', tris=370)
    for sx, S in ((1, 'L'), (-1, 'R')): sk_(F_(.305 * sx, -.965, .30), A(.12 * sx, -1, .05), unit(A(.12 * sx, 0, 1)), .125, OH, kind='orc', tris=140, name='skull.' + S)
    bn = []
    for sx in (1, -1):
        a, e = F_(.24 * sx, -.965, .02), F_(.42 * sx, -.965, .13); d = unit(e - a); bn.append(hard.bar([a - d * .04, a, a + d * .05, e - d * .05, e, e + d * .04], [.022, .048, .024, .024, .046, .020], 'm_spine', 'bone', n=5, k=5, mat=bone, hi_n=14))
    c.add(fuse(bn, 'bones', 'm_spine', dens=.7, **G1))
    # banners
    for sx, S in ((1, 'L'), (-1, 'R')):
        x = .865 * sx; top_ = F_(x, -.985, .53); nm = 'ban' + S; r.chain(nm, 'm_spine', [top_, top_ + A(0, -.02, -.50), top_ + A(0, -.03, -1.05)], stiff=.42, radius=.03, collide=False); hem_, hu = cl.torn(5, .30, 11 + sx); hu = np.unique(np.r_[hu, .5]); hu = hu[np.r_[True, np.diff(hu) > .04]]
        bb = c.add(cl.panel([top_ + A(t * .235, 0, .008 * np.cos(t * 6)) for t in np.linspace(-1, 1, 7)], -Z, lambda V, nm=nm: r.chain_weights(V, nm, root_len=.06), L=1.12, name='banner.' + S, nv=3, us=hu, hem=hem_, n_folds=2.2, depth=.024, flare=.04, mat=team, out=FRONT, seed=3 + sx, thick=.010, dens=.62, gather=.008, **G1)); bb.emblem(E, top_ + A(0, 0, -.42), X, Z, .195, .003, paint, n=FRONT, depth=.2, wear=.2); bb.trim(.020, .003, dlea, at=.0)
    # drum: hide over a stave barrel, lashed with rope, bone pegs
    dc = F_(0, -.33, .10); dax = unit(A(0, .10, 1)); Fr = frame(dax, X); rd = lambda t, rr, z: dc + dax * z + (Fr[:, 0] * np.cos(t) + Fr[:, 1] * np.sin(t)) * rr
    rs = lambda z: np.interp(z, [.10, .14, .34, .52, .66], [.36, .405, .44, .445, .44]); dr = c.add(am.lathe([(.36, .10), (.405, .14), (.440, .34), (.445, .52), (.440, .66)], 'm_spine', 'drum', n=14, axis=dax, c=dc, mat=wood2, dens=1.05, **G1)); [dr.line([rd(t, rs(z), z) for z in np.linspace(.11, .60, 9)], .012, -.006) for t in np.arange(18) * 2 * np.pi / 18]; dr.line([rd(t, rs(.20) + .001, .20) for t in np.linspace(0, 2 * np.pi, 90)], .040, .010, dark_iron)
    zz = []
    for i in range(28):
        for x in np.arange(8) / 8: h0, h1 = (.61, .22) if i % 2 else (.22, .61); z = h0 + (h1 - h0) * x; zz.append(rd((i + x) * np.pi / 14, rs(z) + .001, z))
    dr.line(zz + zz[:1], .036, .014, rope, soft=.15)
    dh = c.add(am.lathe([(.452, .60), (.470, .63), (.470, .755), (.455, .785), (.425, .795), (.250, .790), (.003, .786)], 'm_spine', 'drumhead', n=14, axis=dax, c=dc, mat=hidec, dens=.62, **G1)); dh.region(lambda V: .55 * sstep(.26, .10, np.linalg.norm(V - rd(0, 0, .79), axis=1) + .05 * noise(V, .08, 3)) , tint=(.74, .66, .58)); dh.line([rd(t, .472, .69) for t in np.linspace(0, 2 * np.pi, 80)], .020, .008, rope); dh.dots([rd(t, .470, .735) for t in np.arange(20) * 2 * np.pi / 20], .015, .010, bone)
    lg = [box(rd(t, .33, .05), (.045, .045, .10), wood2, R=frame(unit(dax + .25 * (rd(t, 1, 0) - rd(t, 0, 0))), X), seed=int(9 * t)) for t in (.8, 2.35, 3.95, 5.5)]; c.add(fuse(lg, 'drumlegs', 'm_spine', **G1))
    r.add('m_dummy', 'm_spine', dc, None, 0) if False else None
    c.tuck('beast', ['brow', 'crest', 'nose', 'cheek*', 'flank0*', 'flank3*', 'sash', 'blanket'], .02, .13)
    # ================================================= tail
    tl = [P(*x) for x in q.k['tail']]; c.add(hard.bar(tl, np.array([.045, .034, .022]) * W, lambda V: r.chain_weights(V, 'mtail', root_len=.05), 'tail', n=6, k=4, mat=tuft_m, dens=.5, **G1))
    # ================================================= fur geometry
    hid = np.concatenate([pp.hi.V[::7] for pp in c.parts if pp.group == 1 and pp.name.split('.')[0].rstrip('012345') in ('brow', 'crest', 'nose', 'cheek', 'blanket', 'flank', 'floor', 'walls', 'sash', 'girth', 'roll')]); Tk = cKDTree(hid); v = loc(m.V); N = m.N; ax_ = np.abs(v[:, 0]); y, z = v[:, 1], v[:, 2]; far = Tk.query(m.V)[0]
    leg = (z > .10) & (z < .42); bel = (z >= .28) & (z < .50); rmp = (y > .40) & (z > .4); sho = (z >= .42) & (z < 1.02) & (y < -.10) & (y > -.52); headf = (y < -.42) & (z > .66); ok = (far > .075) & (z > .10) & (N[:, 2] > -.75) & ~((y < -.70) & (ax_ < .19)) & ~((y < -.66) & (z > .74)) & ~((ax_ > .27) & (y < -.43) & (z > .80))
    dn = np.where(headf, .150, np.where(leg, .185, np.where(bel, .165, np.where(sho, .20, np.where(rmp, .22, .24)))))[ok]; Vv, Nn = m.V[ok], N[ok]; dn = dn * (1.35 if draft else 1.32); ii = scatter(Vv, Nn, dn, 5); Dv = flow(q, Vv[ii], Nn[ii]); vv = loc(Vv[ii]); o = np.argsort(np.abs(vv[:, 2] - .62) + (vv[:, 0] < 0) * 2 + np.abs(vv[:, 1]) * .3); spec = []
    for j in o: zz_ = vv[j, 2]; hf = vv[j, 1] < -.42 and zz_ > .66; L = (.30 if hf else .34 if zz_ < .30 else .44) * g.uniform(.8, 1.25); L = min(L, (zz_ - .025) * W * .95); w = L * g.uniform(.24, .32); spec.append((Vv[ii][j] - Dv[j] * L * .22 - Nn[ii][j] * .05, unit(Dv[j] + g.normal(size=3) * .10), Nn[ii][j], L, w))
    # mane between head and platform, brow fringe, tail brush, ear tips
    for i in range(16): t = (i + .5) / 16; x = g.uniform(-.11, .11); yy = -.60 + .24 * t; o0 = P(x, yy, .80); h_ = f.rays(o0[None], Z[None], 0, 1.3, n=160)[0]; spec.append((o0 + Z * (h_ - .06), unit(A(x * 7, .85, .30)), unit(A(x * 3, -.35, 1)), g.uniform(.28, .42), .085))
    for sx in (1, -1):
        for e, d in (((.375, -.462, .90), (.5, .1, -1)), ((.345, -.47, .93), (.3, .1, -1)), ((.30, -.475, .94), (.1, .0, -1)), ((.385, -.46, .915), (1, .1, -.6))): spec.append((P(e[0] * sx, e[1], e[2]), unit(A(d[0] * sx, d[1], d[2])), unit(A(.35 * sx, -.9, .35)), .24, .055))
    c.add(locks(spec, tuft_m, bind=coat_w, dens=.8))
    tb = [(tl[-1] + A(.03 * np.cos(a), .03 * np.sin(a), .10), unit(A(.16 * np.cos(a), .16 * np.sin(a), -1)), A(np.cos(a), np.sin(a), 0), .46, .075) for a in np.arange(5) * 2 * np.pi / 5]; c.add(locks(tb, tuft_m, 'tailbrush', lambda V: {'mtail2': np.ones(len(V))}, dens=.6, variants=1))
    # ================================================= drummer
    drummer(c, b, r, draft, dict(skin=skin, iron=c.mat('iron'), lea=c.mat('leather', col='#4A3223'), dlea=c.mat('leather', col='#33241B'), team=c.mat('cloth', team=1, wear=1., dirt=0.), bone=c.mat('bone'), dark=dark, hair=hair, wood=wood, bright=bright))
    c.meta['muzzle'] = [0, -1.05 * W, .55 * W]; c.webp_q = dict(base=51, normal=23, orm=17); return c, b

def drummer(c, b, r, draft, M):
    H, J = b.H, b.J; f = b.sculpt(h=.0055 if not draft else .009, hands='grip', skin=M['skin']); m = f.multires([(b.h(-.75, -.72, -.12), b.h(.75, .55, 1.08), .0028 if not draft else .0045)]); p = Part('orc', m, 'skin', tris=2020, dens=.85, keep='cull'); p.src = f.mesh(); hz = b.h(0, 0, -.02)[2]; p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 1.9)]; p.weight = lambda V: 1 + 1.2 * sstep(hz - .02, hz + .03, V[:, 2]) - .4 * (V[:, 2] < .45 * H); c.add(p)
    c.add(ar.hair_cap(b, M['hair'], front=.88, sides=.60, back=.28, tris=110))
    hb = hard.Wrap(b.f, b.h(0, .02, .63), b.h(0, .02, .75), off=.024, relax=2, n=(48, 8), rmax=.3, first=True); h_ = c.add(hard.plate(lambda u, v: hb(u, v, extra=.003 * np.sin(v * 12 + 3 * np.sin(u * 12))), 'head', 'headband', nu=10, nv=1, closed=True, thick=.006, mat=M['team'])); kn = b.h(0, .02, .69) + Y * (np.linalg.norm(hb(np.array([0.]), np.array([.5]))[0] - b.h(0, .02, .69)) + .004)
    r.chain('band', 'head', [kn, kn + A(.01, .05, -.10), kn + A(.015, .06, -.24)], stiff=.35, radius=.01, collide=False); c.add(cl.panel([kn + A(-.030, 0, .01), kn + A(0, .006, .012), kn + A(.030, 0, .01)], unit(A(.04, .25, -1)), lambda V: r.chain_weights(V, 'band', root_len=.02), L=.26, name='bandtail', nu=2, nv=3, n_folds=1, depth=.006, flare=.2, mat=M['team'], out=Y, thick=.004))
    for S in 'LR': c.add(ar.pauldron(b, S, M['lea'], size=1.18, wide=1.06, lames=0, seed=9 if S == 'L' else 4, step=.0045, studs=M['bright'], jag=.002, nu=8, nv=4, spikes=[(172, 45, .09, .017, M['bone'])], trim=None))
    T = b.T; pt = lambda x, y, z: T(x, y, z); s1 = c.add(hard.strap([pt(-.092, .0, .862), pt(-.080, -.066, .815), pt(-.02, -.085, .735), pt(.045, -.080, .665), pt(.092, -.010, .60), pt(.060, .065, .65), pt(-.0, .080, .725), pt(-.066, .068, .81)], 'skin', f, w=.060, thick=.008, name='strapA', mat=M['dlea'], closed=True, n=13)); s1.dots(np.array([s1.curve[k] + s1.normals[k] * .0085 for k in range(8, 34, 4)]), .008, .005, M['bright'])
    c.add(am.necklace(b, M['dlea'], M['bone'])) if draft or True else None
    c.add(ar.belt(b, M['lea'], z=.565, w=.075, off=.014, thick=.011, studs=M['bright'], bind='hips', buckle_mat=M['iron'], nu=14))
    for y, n, sd in ((-1, 'tabF', 5), (1, 'tabB', 8)):
        r.chain(n, 'hips', [(0, .150 * y, .545 * H), (0, .19 * y, .44 * H), (0, .205 * y, .33 * H)], stiff=.36); hem, us = cl.torn(3, .28, sd); us = np.unique(np.r_[us, .5]); us = us[np.r_[True, np.diff(us) > .05]]; ds = [unit(A(np.sin(t), y * np.cos(t), 0)) for t in np.linspace(-1.15, 1.15, 9)]; tp = [b.f.rays(np.array([[0, 0, .54 * H]]), d[None], 0, .30)[0] * d + A(0, 0, .548 * H) + d * .018 for d in ds]
        c.add(cl.panel(tp, unit(A(0, y * .13, -1)), lambda V, n=n: r.chain_weights(V, n, root_len=.05), L=.25 * H, name=n, nv=2, us=us, hem=hem, n_folds=3, depth=.018, flare=.10, mat=M['team'], out=ds, seed=sd, bulge=.018, dens=.9, gather=.006))
    for S in 'LR':
        c.add(cl.wraps(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, turns=6, mat=M['dlea'], off=.006, v0=.25, v1=1.02, name='wrap.' + S, nu=8, nv=3)); L_, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); br = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, M['lea'], v=(.34, .92), th=(-115, 115), front=ou, off=.015, flare=(.006, .004), nu=6, nv=2, name='bracer.' + S, thick=.007)); br.studs(at=.014, pitch=.036, r=.0065, h=.005, mat=M['bright']); br.trim(.007, .002, M['dlea'])
        c.add(ar.boot(b, S, M['lea'], M['dlea'], top=.14, tris=150, bulk=1.05, shaft=1.1, cuff=.01))
        # mallets: bone head bound to a wooden handle
        ha = ar.haft(.13, .40, .0165, M['wood'], 'prop.' + S, wrap_mat=M['dlea'], n=5, k=2); z0 = .37; hd = am.lathe([(.020, z0 - .015), (.060, z0 - .010), (.070, z0 + .012), (.066, z0 + .040), (.050, z0 + .065), (.048, z0 + .115), (.066, z0 + .140), (.074, z0 + .168), (.064, z0 + .188), (.002, z0 + .184)], 'prop.' + S, 'mallet', n=7, mat=M['bone'], held=True, dens=1.0); hd.line([(np.cos(t) * .053, np.sin(t) * .053, z0 + .092) for t in np.linspace(0, 6.29, 30)], .030, .004, M['dlea']); c.add(ar.in_hand(b, S, ha + [hd]))
    c.tuck('orc', ['wrap*', 'strapA', 'headband'], .004); c.tuck('orc', ['pauldron*', 'lame*']); c.tuck('boot*', 'tab*', .004); c.tuck('wrap*', 'bracer*', .004); c.tuck(['tabF', 'tabB'], ['belt'], .003); c.tuck('orc', ['tabF', 'tabB'], .006)

# ====================================================================== clips
UP, HIT = {}, {}
for S, k in (('R', 1), ('L', 1)):
    UP[S] = {'hand' + S: (.34, .42, .30), 'wd' + S: (.05, .10, 1), 'el' + S: (.95, -.2, -.35)}; HIT[S] = {'hand' + S: (.10, .74, -.34), 'wd' + S: (-.28, .90, -.18), 'el' + S: (.95, -.2, -.3)}
REST = {**{k: v for k, v in mv.STANCE['unarmed'].items()}, 'hips': (0, -.02, -.06), 'hipr': (2, 0, -5), 'spine': (4, 0, 2), 'chest': (4, 0, 3), 'head': (-4, 0, 2), 'footL': (.10, .10, 0), 'footR': (.12, -.12, 0), 'fpL': (0, 10), 'fpR': (0, 26), 'kneeL': (.35, 1), 'kneeR': (.6, 1), **UP['R'], 'handL': (.20, .60, -.02), 'wdL': (-.15, .60, .75), 'elL': (.95, -.2, -.35)}
def beat(D, seq, loud=1.):
    "looping drum pattern: seq = [(fraction, 'R'|'L'|'B')], sorted.  Every stroke: raised hand, strike, rebound; the torso follows"
    keys = {}; mid = {S: {k: tuple(np.array(UP[S][k]) * .45 + np.array(HIT[S][k]) * .55) for k in UP[S]} for S in 'RL'}
    def at(t): return keys.setdefault(round((t % 1.) * D, 4), {})
    for i, (t, w) in enumerate(seq):
        for S in ('RL' if w == 'B' else w):
            mine = [x for x, q in seq if q in (S, 'B')]; j = mine.index(t); prev = mine[j - 1] - (1 if j == 0 else 0); gap = t - prev; at(t).update(HIT[S]); at(t - min(.13 / D * 1.3, gap * .4)).update(UP[S]); at(t + min(.10 / D, gap * .25)).update(mid[S])
        yw = {'R': 9, 'L': -7, 'B': 0}[w]; at(t).update(chest=(10 * loud, 0, 3 + yw * loud), spine=(6, 0, 2 + yw * .4), head=(3 * loud, 0, 2 - yw), hips=(0, -.01, -.10)); at(t - .13 / D * 1.2).update(chest=(-3 * loud, 0, 3 - yw * .6 * loud), spine=(2, 0, 2), head=(-7, 0, 2), hips=(0, -.02, -.045))
    b0 = {k: v for k, v in REST.items() if k not in ('chest', 'spine', 'head', 'hips', 'handR', 'handL', 'wdR', 'wdL')}; first = keys.setdefault(0., {}); first.update(b0); return track(keys, D, loop=True, lag=dict(head=.04))
def trunk(keys, D, loop=False):
    z = dict(trunk1=(0, 0, 0), trunk2=(0, 0, 0), trunk3=(0, 0, 0)); keys = dict(keys); keys[0] = {**z, **keys.get(0, {})}; o = track(keys, D, loop=loop); return {k: o[k] for k in z}
def T3(a, b): return dict(trunk1=(a, 0, 0), trunk2=((a + b) / 2, 0, 0), trunk3=(b, 0, 0))
def clips(c):
    q = c.quad; s = lambda a, b_, **k: quad.solve(c, a, b_, **k); cl_ = {}
    D = 2.4; a = quad._tr({0: {}, D * .5: dict(hips=(.008, .004, -.012), hipr=(.8, 1.1, 0), chest=(-1.0, 0, 1.5), neck=(5, 0, 4), neck2=(2, 0, 2), head=(5, 3, -3))}, D, loop=True, lag=dict(head=.16, neck2=.08)); t = np.arange(len(a['hips'])) / (len(a['hips']) - 1) * 2 * np.pi
    a.update(trunk({0: {}}, D, True)); a['trunk1'] = np.stack([-4 + 3.5 * np.cos(t - 1.0), 3.0 * np.cos(t - .4), 0 * t], 1); a['trunk2'] = np.stack([-5 + 4.5 * np.cos(t - 1.4), 4.0 * np.cos(t - .8), 0 * t], 1); a['trunk3'] = np.stack([-5 + 5 * np.cos(t - 1.8), 5.0 * np.cos(t - 1.2), 0 * t], 1); cl_['idle'] = s(a, beat(D, [(.25, 'R'), (.50, 'L'), (.75, 'R'), (1., 'L')], .8), loop=True)
    a, T, sp = quad.gait(q, 1.95, 'siege'); n = len(a['hips']); w = 2 * np.pi * np.arange(n) / (n - 1); a['hips'] = a['hips'] * 1.35; a['hipr'] = a['hipr'] * A(1.3, 1.35, 1.0); a['neck'] = a['neck'] * A(1.4, 1, 1.2); z = 0 * w
    a['trunk1'] = np.stack([-3 + 5 * np.cos(2 * w - 2.9), 5 * np.cos(w - 1.9), z], 1); a['trunk2'] = np.stack([-5 + 6 * np.cos(2 * w - 3.3), 7 * np.cos(w - 2.3), z], 1); a['trunk3'] = np.stack([-6 + 8 * np.cos(2 * w - 3.8), 9 * np.cos(w - 2.7), z], 1)
    for l in ('FL', 'FR', 'RL', 'RR'): a[l][:, 3] *= .45
    rd = beat(T, [(.0, 'R'), (.50, 'L')], 1.); rd['hipr'] = rd['hipr'] - a['hipr'] * .6 - a['spine'] * .5 * A(1, 1, .5); cl_['walk'] = s(a, rd, loop=True, speed=sp, wind=sp * .35)
    D = 1.6; z6 = {k: (0, 0, 0) for k in ('hips', 'hipr', 'chest', 'neck', 'neck2', 'head')}
    a = quad._tr({.20 * D: dict(hips=(0, -.075, .0), hipr=(-7, 0, 0), chest=(-6, 0, 0), neck=(-11, 0, 0), neck2=(-7, 0, 0), head=(-9, 0, 0), FL=(.05, .13, 35, 25), FR=(0, 0, 0, 0)), .29 * D: dict(hips=(0, -.090, .005), hipr=(-9, 0, 0), chest=(-7, 0, 0), neck=(-13, 0, 0), head=(-11, 0, 0), FL=(.09, .14, 30, 20)),
        .40 * D: dict(hips=(0, .15, -.055), hipr=(5, 0, 0), chest=(4, 0, 0), neck=(9, 0, 0), neck2=(5, 0, 0), head=(3, 0, 0), FL=(.24, 0, -8, 0), RL=(.0, .01, 14, 8), RR=(0, .005, 10, 5)), .47 * D: dict(hips=(0, .165, -.060), hipr=(6, 0, 0), neck=(11, 0, 0), head=(5, 0, 0)), .64 * D: dict(hips=(0, .10, -.03), hipr=(2, 0, 0), chest=(1, 0, 0), neck=(3, 0, 0), neck2=(0, 0, 0), head=(-4, 0, 0), FL=(.24, 0, 0, 0)), .82 * D: dict(hips=(0, .03, -.015), FL=(.10, .06, 20, 10), RL=(0, 0, 0, 0), RR=(0, 0, 0, 0)), D: z6 | dict(FL=(0, 0, 0, 0), RL=(0, 0, 0, 0), RR=(0, 0, 0, 0))}, D)
    a.update(trunk({.20 * D: T3(8, 22), .30 * D: T3(10, 30), .40 * D: T3(-55, -84), .47 * D: T3(-60, -96), .64 * D: T3(-22, -34), .78 * D: T3(2, 12), .90 * D: T3(-3, -8), D: T3(0, 0)}, D))
    R0 = mv.put(REST); big = {**UP['R'], **UP['L'], 'handR': (.36, .22, .62), 'handL': (.36, .22, .60)}; ra = track({0: R0, .20 * D: mv.put(R0, **{**big, 'hips': (0, -.06, -.04), 'hipr': (6, 0, 0), 'spine': (-4, 0, 0), 'chest': (-12, 0, 0), 'head': (-14, 0, 0)}), .30 * D: mv.put(R0, **{**big, 'hips': (0, -.07, -.04), 'hipr': (7, 0, 0), 'spine': (-5, 0, 0), 'chest': (-14, 0, 0), 'head': (-16, 0, 0)}), .40 * D: mv.put(R0, **{**HIT['R'], **HIT['L'], 'hips': (0, .0, -.13), 'hipr': (2, 0, 0), 'spine': (8, 0, 0), 'chest': (12, 0, 0), 'head': (4, 0, 0)}), .52 * D: mv.put(R0, handR=(.24, .60, -.02), handL=(.24, .60, -.04), wdR=(-.1, .5, .8), wdL=(-.1, .5, .8), chest=(5, 0, 0)), .66 * D: mv.put(R0, **HIT['L'], chest=(9, 0, -4)), .80 * D: mv.put(R0, chest=(2, 0, 0)), D: R0}, D, lag=dict(head=.05)); cl_['attack'] = s(a, ra)
    D = 2.2; fold = dict(FL=(-.20, .05, 78, 60), FR=(-.17, .05, 74, 60)); a = quad._tr({.14 * D: dict(hips=(0, -.03, .01), hipr=(-6, 0, 0), chest=(-4, 0, 0), neck=(-14, 0, 5), neck2=(-6, 0, 0), head=(-14, 0, 0), FL=(.03, .06, 30, 30)), .34 * D: dict(hips=(.01, .03, -.13), hipr=(12, 3, 2), chest=(5, 0, 0), neck=(-4, 0, 0), neck2=(-2, 0, 0), head=(-8, 0, 0), FL=(-.12, .04, 55, 45), FR=(-.10, .03, 45, 40)), .50 * D: dict(hips=(.02, .05, -.215), hipr=(12, 6, 4), chest=(4, 0, 0), neck=(-2, 0, -4), neck2=(-2, 0, 0), head=(-6, 0, 0), RL=(.02, 0, 10, 0), RR=(.02, 0, 10, 0), **fold), .64 * D: dict(hips=(.03, .06, -.30), hipr=(3, 11, 6), chest=(3, 2, -3), neck=(3, -4, -8), neck2=(1, -4, 0), head=(1, -2, 0), RL=(.06, .0, 20, 0), RR=(.04, .0, 20, 0)), .72 * D: dict(hips=(.03, .06, -.285), hipr=(3, 8, 6), neck=(-3, -4, -8), head=(-4, -2, 0)), .84 * D: dict(hips=(.03, .06, -.30), hipr=(3, 11, 6), neck=(4, -4, -8), head=(1, -2, 0)), D: dict(hipr=(3, 11, 6))}, D)
    a.update(trunk({.14 * D: T3(-30, -58), .34 * D: T3(-35, -62), .50 * D: T3(-50, -84), .64 * D: T3(-60, -92), .74 * D: T3(-58, -87), D: T3(-60, -91)}, D))
    rd = track({0: R0, .14 * D: mv.put(R0, chest=(-12, 0, 0), head=(-14, 0, 0), handR=(.5, .1, .35), handL=(.5, .1, .25)), .34 * D: mv.put(R0, hips=(0, .06, -.12), spine=(10, 0, 0), chest=(16, 0, 6), head=(8, 0, 0), handR=(.55, .5, .05), handL=(.45, .6, -.15), wdR=(.4, .6, .6), wdL=(.4, .7, .3)), .56 * D: mv.put(R0, hips=(-.05, -.10, -.34), hipr=(-8, -6, -8), spine=(14, -6, 0), chest=(14, -8, 4), head=(14, -6, 0), handR=(.70, .2, -.30), handL=(.60, .30, -.45), wdR=(.5, .6, .1), wdL=(.5, .6, .1), footL=(.14, .22, 0), footR=(.18, .06, 0)), .74 * D: mv.put(R0, hips=(-.10, -.34, -.80), hipr=(-22, -12, -14), spine=(16, -8, 0), chest=(18, -10, 6), head=(26, -14, 0), handR=(.62, .12, -.62), handL=(.45, .28, -.70), wdR=(.7, .6, -.2), wdL=(.4, .8, -.2), footL=(.18, .34, .02), footR=(.24, .20, .02), fpL=(-30, 24), fpR=(-24, 40), kneeL=(.4, 1), kneeR=(.9, 1), look=(0,)), D: mv.put(R0, hips=(-.10, -.34, -.81), hipr=(-20, -14, -14), spine=(18, -9, 0), chest=(20, -12, 6), head=(32, -16, 0), handR=(.60, .12, -.66), handL=(.45, .28, -.72), wdR=(.7, .6, -.2), wdL=(.4, .8, -.2), footL=(.18, .34, .02), footR=(.24, .20, .02), fpL=(-30, 24), fpR=(-24, 40), kneeL=(.4, 1), kneeR=(.9, 1), look=(0,))}, D); cl_['death'] = s(a, rd, settle=True); return cl_
if __name__ == '__main__': kit_main(make, clips, team='#A3262B')
