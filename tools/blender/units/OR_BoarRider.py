"""OR_BoarRider: roaring orc with tusk shoulder pieces and a barbed spear on an armoured grey war boar.
WarBoar = own sculpture of the animal (open mouth with a jaw bone, clawed feet), fur painted and combed along one flow field, fur locks as geometry."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.quad import Quad
from kit.hard import Wrap, plate, bar, slab, strap
from kit.anim import track
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, quad, moves, mats
from kit.main import kit_main

# ================================================================ fur: one flow field for relief, paint and locks (q in units of the withers height)
def flow(q):
    x, y, z = q[..., 0], q[..., 1], q[..., 2]; sx = np.tanh(x / .04); hd = sstep(-.52, -.74, y); lg = sstep(.42, .28, z) * (1 - hd); jaw = hd * sstep(.60, .48, z)
    b = np.stack([sx * .30, .70 + 0 * y, -.80 + 0 * y], -1); h = np.stack([sx * .35, 1. + 0 * y, .10 + 0 * y], -1); l = np.stack([0 * x, .18 + 0 * y, -1. + 0 * y], -1); j = np.stack([sx * .25, .75 + 0 * y, -.65 + 0 * y], -1)
    d = b + (h - b) * hd[..., None]; d = d + (l - d) * lg[..., None]; d = d + (j - d) * jaw[..., None]; return unit(d)
def comb(P, D, scale, L, n=7, off=0):
    "noise smeared along the direction D: strands"
    s = 0
    for t in np.linspace(-.5, .5, n): s = s + noise(P + D * (t * L), scale, off)
    return s / n ** .5 / .62
def shag(q, W):
    D = flow(q); P = q * W; x, y, z = q[..., 0], q[..., 1], q[..., 2]; face = sstep(-.66, -.84, y); k = sstep(.10, .18, z) * (1 - .85 * face) * (1 - sstep(.165, .205, np.abs(x)) * (y < -.52) * (z > .79))
    a = comb(P, D, .034, .15, 6, 3); b = comb(P, D, .017, .09, 5, 11); return W * k * (.0066 * a - .0030 * np.abs(a) + .0046 * b)
def furcoat(at, W):
    def f(c, col='#5F5E56', light='#A09D90', dark='#1F1B18', warm='#4A392C'):
        P = c.P.astype(float); q = (P - at) / W; D = flow(q); dn = (D * c.N).sum(1, keepdims=True); D = D - c.N * dn; rd = q * A(1, 0, 1) - A(0, 0, .60); rd = unit(rd + A(0, 0, 1e-4)); rd = rd - c.N * (rd * c.N).sum(1, keepdims=True); D = unit(D + rd * sstep(.55, .9, np.abs(dn)) * 1.2); w = np.stack([noise(P, .05, 40 + i) for i in range(3)], 1); D = unit(D + .20 * w)
        a = comb(P, D, .0105, .12, 9, 1); b = comb(P, D, .019, .17, 8, 5); g = comb(P, D, .034, .18, 6, 9); fc = sstep(-.64, -.82, q[:, 1]); s = np.clip(.66 * a + .52 * b + (.12 - .06 * fc) * g, -2.2, 2.2) * (1 - .38 * fc); big = fbm(P, .22, 3, off=4)
        o = val_(np.broadcast_to(mats.C(col), P.shape), 1 + .10 * big + .14 * s); m = np.clip(.42 * sstep(.52, .16, q[:, 2]) + .35 * sstep(.4, 1.6, big) + .35 * sstep(-.80, -1.02, q[:, 1]), 0, .8); o = mats.mix(o, val_(np.broadcast_to(mats.C(warm), P.shape), 1 + .2 * s), m)
        tip = np.clip(c.t, 0, 1); hi = sstep(.35, 1.9, s + .45 * np.clip(c.big, -1, 1) * (1 - .5 * fc) + .5 * np.clip(c.N[:, 2], 0, 1) + .7 * tip); o = mats.mix(o, mats.C(light), hi * .46 * (1 - .45 * m))
        cr = np.clip(sstep(.1, 1.7, -s) * .62 + np.clip(-c.big, 0, 1) * .26 + np.clip(-c.curv, 0, 1) * .30 + (1 - c.ao) * .42 + .62 * sstep(.38, .0, c.t) * (c.t > 1e-6), 0, .88); o = mats.mix(o, mats.C(dark), cr); ns = sstep(-1.085, -1.115, q[:, 1]) * sstep(.13, .10, np.hypot(q[:, 0], q[:, 2] - .565)); o = mats.mix(o, val_(np.broadcast_to(mats.C('#4C322C'), P.shape), 1 + .08 * noise(P, .012, 2) - .5 * (1 - c.ao)), ns)      # bare skin where the muzzle meets the nose disc
        return dict(col=o, rough=np.clip(.80 - .08 * hi + .1 * cr - .4 * ns, 0, 1), metal=np.zeros(len(P)), h=(.0010 * a + .0018 * b + .0020 * g) * (1 - ns))
    return f
val_ = mats.val
def beasteye(c, centers=None, fwd=None):
    "small burning eye with a slit pupil"
    P = c.P.astype(float); E = np.asarray(centers); D = np.stack([np.linalg.norm(P - e, axis=1) for e in E]); k = D.argmin(0); d = unit(P - E[k]); F = np.asarray(fwd)[k]; a = np.arccos(np.clip((d * F).sum(1), -1, 1)); up = unit(Z - F * F[:, 2:3]); sd = np.cross(F, up); u = (d * sd).sum(1); v = (d * up).sum(1)
    o = np.broadcast_to(mats.C('#2A0D08'), P.shape).copy(); ir = sstep(.95, .75, a); o = mats.mix(o, mats.C('#E8761C'), ir); o = mats.mix(o, mats.C('#FFC04A'), ir * sstep(.6, .25, a)); pu = sstep(.15, .09, np.hypot(u, v * .30)); o = mats.mix(o, mats.C('#0A0503'), pu)
    return dict(col=o, rough=np.full(len(P), .2), metal=np.zeros(len(P)), h=np.zeros(len(P)), emis=val_(o, ir * (1 - pu) * 1.0))
def wetskin(c, col='#4C322C', dark='#1A0E0C', light='#7E5A4E'):
    P = c.P; m = fbm(P, .03, 3); f = noise(P, .008, 2); cr = np.clip(-c.curv - .4 * c.big, 0, 1); o = val_(np.broadcast_to(mats.C(col), P.shape), 1 + .10 * m + .06 * f); o = mats.mix(o, mats.C(dark), np.clip(cr * .8 + (1 - c.ao) * .6, 0, .92)); o = mats.mix(o, mats.C(light), sstep(.15, .9, c.curv + .5 * c.big) * .5)
    return dict(col=o, rough=np.clip(.38 + .10 * m, .2, 1), metal=np.zeros(len(P)), h=.0008 * f + .0010 * m)

# ================================================================ the boar
class WarBoar(Quad):
    def __init__(s, W, rider):
        super().__init__('boar', W, rider=rider, neck=(0, -.42, .76), neck2=(0, -.54, .75), head=(0, -.62, .73), muzzle=(0, -1.08, .56), farm=(.17, -.34, .56), ffore=(.205, -.29, .37), fcan=(.205, -.33, .20), fhoof=(.205, -.33, .070), ftoe=(.205, -.41, .0), thigh=(.15, .42, .60), shin=(.19, .34, .40), rcan=(.185, .48, .235), rhoof=(.185, .45, .070), rtoe=(.185, .38, .0), tail=[(0, .64, .78), (0, .72, .80), (0, .78, .72), (0, .80, .60)], seat=(0, .03, 1.0), girth=.29, limb=.085)
    def bones(s, r, parent=None):
        super().bones(r, parent); r.add('m_jaw', 'm_head', s.P(0, -.70, .53), s.P(0, -1.00, .35), .085 * s.W); return r
    def pose(s, r, ch, f, W, P):
        super().pose(r, ch, f, W, P); a = ch['jaw'][f][0] if 'jaw' in ch else 0.; W['m_jaw'] = W['m_head'] @ rot(X, a); P['m_jaw'] = P['m_head'] + W['m_head'] @ (r.pos['m_jaw'] - r.pos['m_head']); return W, P
    def _shag(s, f, k): f.displace(lambda P: shag((P - s.at) / s.W, s.W) * k)
    def _legs(s, f, m, claw, r):
        M, Ee = s._t(f, m); k = s.k; W = s.W
        for n, (a, b, c, t) in enumerate(((k['ffore'], k['fcan'], k['fhoof'], k['ftoe']), (k['shin'], k['rcan'], k['rhoof'], k['rtoe']))):
            a, b, c, t = map(np.array, (a, b, c, t)); q = r[n]; M([a, (a + b) / 2 + A(.004, -.004 if n == 0 else .012, 0), b], [q[0], q[0] * .88, q[1]], k=.025); M([b, (b + c) / 2, c], [q[1], q[2], q[2] * 1.05], k=.02); Ee(c + A(0, -.018, -.012), (q[3], q[3] * 1.18, q[3] * .85), k=.018)
            for x, l in ((-1, .82), (0, 1.), (1, .82)):      # three heavy claws
                o = x * q[3] * .74; f.muscle([s.P(c[0] + o * .8, c[1] - .050, .060), s.P(c[0] + o * 1.10, c[1] - .050 - .050 * l, .046), s.P(c[0] + o * 1.22, c[1] - .055 - .088 * l, .008)], np.array([.036, .033, .010]) * W, k=.005 * W, mat=claw)
            for x in (-1, 1): f.muscle([s.P(c[0] + x * q[3] * .75, c[1] + .045, .060), s.P(c[0] + x * q[3] * .95, c[1] + .080, .015)], np.array([.018, .006]) * W, k=.004 * W, mat=claw)
    def _boar(s, f, m, hoof, eye, mouth, tusk):
        M, Ee = s._t(f, m); P, W = s.P, s.W; C = dict(mir=False); wet = s.wet
        M([(0, -.36, .62), (0, -.10, .59), (0, .20, .58), (0, .43, .60)], [.265, .290, .285, .235], k=.06, **C); M([(0, -.44, .84), (0, -.26, .885), (0, .06, .80), (0, .42, .74)], [.17, .185, .17, .16], k=.10, **C)       # barrel, hump, back
        M([(.10, -.20, .86), (.19, -.29, .68), (.205, -.31, .48)], [.12, .150, .105], k=.05); M([(.09, .30, .74), (.18, .42, .60), (.19, .38, .42)], [.14, .165, .105], k=.05); M([(.18, .44, .48), (.185, .47, .30)], [.10, .065], k=.03)
        s._legs(f, m, hoof, ((.098, .080, .070, .074), (.092, .076, .066, .072)))
        M([(0, -.36, .76), (0, -.52, .75), (0, -.66, .72)], [.250, .232, .195], k=.07, **C)
        Ee((0, -.68, .745), (.192, .165, .150), k=.05, **C); M([(0, -.70, .745), (0, -.86, .660), (0, -1.00, .588), (0, -1.075, .560)], [.158, .122, .100, .094], k=.04, **C)              # skull, snout
        Ee((.145, -.70, .610), (.098, .135, .130), k=.05); M([(.055, -.92, .625), (.070, -1.02, .555), (.060, -1.09, .515)], [.050, .046, .034], k=.03)                    # cheeks, lifted lips
        M([(0, -.64, .50), (0, -.82, .392), (0, -.96, .335), (0, -1.035, .330)], [.125, .088, .068, .054], k=.045, **C); M([(.08, -.70, .49), (.080, -.86, .400), (.050, -1.00, .345)], [.070, .052, .042], k=.035)        # lower jaw
        f.muscle([P(0, -.80, .500), P(0, -.95, .438), P(0, -1.16, .418)], np.array([.085, .112, .125]) * W, flat=.44, up=Z, k=.012 * W, mode='sub', mat=mouth, mir=False); f.muscle([P(0, -.80, .445), P(0, -.92, .395), P(0, -1.02, .385)], np.array([.045, .042, .026]) * W, flat=.5, up=Z, k=.01 * W, mat=wet, mir=False)       # mouth, tongue
        M([(.092, -.86, .468), (.100, -.96, .470), (.074, -1.06, .468), (0, -1.09, .470)], [.012, .016, .015, .013], k=.012, mat=wet); M([(.092, -.84, .432), (.088, -.94, .392), (.056, -1.03, .372), (0, -1.065, .368)], [.012, .015, .014, .013], k=.012, mat=wet)    # lips
        Ee((0, -1.125, .565), (.094, .034, .078), rot(X, 14), k=.014, mat=wet, **C); f.torus(P(0, -1.148, .570), unit(A(0, -1, .22)), .066 * W, .013 * W, k=.012 * W, mat=wet, mir=False); Ee((.036, -1.160, .574), (.017, .034, .026), rot(Y, 18), k=.006, mode='sub', mat=mouth)      # nose disc
        for i in range(4): M([(.095, -1.02 + .045 * i, .600 + .016 * i), (.050, -1.045 + .045 * i, .668 + .020 * i), (0, -1.03 + .045 * i, .685 + .022 * i)], [.004, .008, .008], k=.012, mode='sub', mat=None)          # wrinkles of the snarl
        Ee((.120, -.848, .712), (.050, .060, .040), rot(Y, 18), k=.022, mode='sub', mat=None); s.eyec = [P(sx * .110, -.826, .712) for sx in (1, -1)]; f.ball(P(.110, -.826, .712), .0330 * W, k=.001, mat=eye)
        M([(.030, -.885, .772), (.095, -.872, .760), (.160, -.780, .782)], [.028, .030, .030], k=.018); M([(.066, -.872, .686), (.118, -.866, .670), (.160, -.800, .688)], [.010, .013, .012], k=.012)                        # angry brow, lower lid
        U = unit(A(.45, -.85, .1)); f.muscle([P(.110, -.590, .82), P(.210, -.595, .890), P(.285, -.625, .945), P(.345, -.665, .985)], np.array([.060, .076, .050, .004]) * W, flat=.40, up=U, k=.02 * W, mat=m); f.muscle([P(.165, -.640, .858), P(.235, -.655, .902), P(.315, -.670, .945)], np.array([.024, .042, .016]) * W, flat=.5, up=U, k=.012 * W, mode='sub', mat=wet)
        s.eyef = [unit(A(sx * .60, -.78, .10)) for sx in (1, -1)]

def locks(q, mat, spots, name, bind, seed=0, dens=.60, share=1):
    """fur locks: closed three sided wedges that leave the coat at their root and rise at the tip.  spots = [(point, direction, length, width, lift)]"""
    g = np.random.default_rng(seed); H, Lo, Nh = [], [], []
    for i, (p, d, n, L, w, lift) in enumerate(spots):
        s_ = unit(np.cross(d, n)); bend = g.normal() * .16; c = lambda t: p - n * .010 + d * L * t + n * L * lift * t ** 1.35 + s_ * L * bend * t * t - Z * L * .10 * t * t * (lift > .2)
        def ring(t, m):
            wt = w * (1 - .15 * t) * (1 - t ** 2.2) ** .8 * (.72 + .5 * min(t * 3, 1)) if t < 1 else 0; x = np.linspace(-1, 1, m); return c(t) + s_ * (x * wt)[:, None] + n * ((1 - np.abs(x) ** 1.6) * wt * .55)[:, None], x * w
        T = np.linspace(0, 1, 7); m = 7; R = [ring(t, m) for t in T]; V = np.concatenate([r[0] for r in R]); uv = np.concatenate([np.c_[r[1], np.full(m, t * L)] for r, t in zip(R, T)]); h = Mesh(V, grid_faces(7, m), uv=uv, t=np.repeat(T, m)); 
        if (h.N * n).sum() < 0: h.flip()
        H.append(h); Nh.append(np.broadcast_to(n, h.V.shape))
        a, b = ring(0., 3)[0], ring(.50, 3)[0]; t = c(1.)[None]; V = np.r_[a, b, t]; F = np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [3, 4, 6], [4, 5, 6], [5, 3, 6]]); l = Mesh(V, F)
        fn = np.cross(V[1] - V[0], V[4] - V[0])
        if fn @ n < 0: l.F = l.F[:, ::-1].copy()
        j = i // share; L0, w0 = spots[j * share][3:5]; X_ = np.array([-w0, 0, w0, -w0, 0, w0, 0]); Y_ = np.array([0, 0, 0, .5, .5, .5, 1.]) * L0; UV = np.stack([X_, Y_], 1)[l.F].copy()      # the underside and `share` neighbours use the same texels
        k = 8; l.UV = UV + A((j % k) * .115, (j // k) * .30); l.chart = np.full(7, i); Lo.append(l)
    h = join(H); nn = np.concatenate(Nh); h._N = unit(h.N * .55 + nn * .6); h.set(mat=mat); p = Part(name, h, bind, lo=join(Lo), dens=dens, keep='all', group=1); p.soft = np.repeat([e[2] for e in spots], 7, 0) * .9; return p
def tufts(G, spots, name, mat, W, seed=0, dens=.62, share=2):
    "patches of fur with three tips that follow the coat (one sided).  spots = [(point, direction, normal, length, half width)]"
    g = np.random.default_rng(seed); n = len(spots); p, d, nr, L, w = (np.array([e[i] for e in spots], float) for i in range(5)); s_ = np.cross(d, nr); X_ = np.array([-1, -.36, .36, 1, -1, -.38, .38, 1, -.70, .02, .68]); T = np.array([0, 0, 0, 0, .50, .46, .46, .50, .82, 1., .80]); jit = g.uniform(-1, 1, (n, 11)); Tj = T + (T > .6) * jit * .13; Xj = X_ + (T > .6) * np.roll(jit, 3, 1) * .14
    V = p[:, None] + d[:, None] * (L[:, None] * Tj)[..., None] + s_[:, None] * (w[:, None] * Xj * np.where(T == 0, .78, 1.))[..., None]; ht = (np.interp(T, [0, .48, 1.], [-.014, .013, .017]) + (T > .6) * np.abs(np.roll(jit, 5, 1)) * .016) * W
    for _ in range(4): N = G.grad(V, .03); dd = np.clip(G.at(V, .05) - ht, -.03, .03); V = V - N * dd[..., None]
    N = unit(G.grad(V, .04)); kp = (np.abs(G.at(V, .05) - ht).max(1) < .032) & ((N * nr[:, None]).sum(-1).min(1) > .0); V, N, L, w, n = V[kp], N[kp], L[kp], w[kp], int(kp.sum()); F0 = np.array([[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [4, 5, 8], [5, 6, 9], [6, 7, 10]]); a = V[:, F0]; 
    if (np.cross(a[:, :, 1] - a[:, :, 0], a[:, :, 2] - a[:, :, 0]) * N[:, F0].mean(2)).sum() < 0: F0 = F0[:, ::-1]
    j = np.arange(n) // share; UV = np.stack([X_ * w[j * share][:, None] + (j % 8 * .20)[:, None], T * L[j * share][:, None] + (j // 8 * .30)[:, None]], -1); F = (F0[None] + 11 * np.arange(n)[:, None, None]).reshape(-1, 3); lo = Mesh(V.reshape(-1, 3), F); lo.UV = UV.reshape(-1, 2)[F]; lo.chart = np.repeat(np.arange(n), 9)
    A_ = np.c_[V.reshape(-1, 3), N.reshape(-1, 3), np.repeat(np.linspace(0, 1, n), 11) * 0 + np.tile(T, n)]; Q = A_[F]      # high poly: the same patch subdivided, soft normals of the body
    for _ in range(3): ab, bc, ca = (Q[:, 0] + Q[:, 1]) / 2, (Q[:, 1] + Q[:, 2]) / 2, (Q[:, 2] + Q[:, 0]) / 2; Q = np.concatenate([np.stack(t, 1) for t in ((Q[:, 0], ab, ca), (ab, Q[:, 1], bc), (ca, bc, Q[:, 2]), (ab, bc, ca))])
    q = Q.reshape(-1, 7); hi = Mesh(q[:, :3], np.arange(len(q)).reshape(-1, 3), t=q[:, 6]); hi._N = unit(q[:, 3:6]); hi.set(mat=mat); r = Part(name, hi, 'skin:m_', lo=lo, dens=dens, keep='all', group=1); r.soft = N.reshape(-1, 3); return r
class Fig(Character):
    "soft shading normals for fur parts (Part.soft = normals per low poly vertex)"
    def layout(s):
        super().layout(); o = 0
        for p in s.parts:
            nf = len(p.lo.F)
            if hasattr(p, 'soft'): s.CN[o:o + nf] = unit(s.CN[o:o + nf] * .25 + p.soft[p.lo.F])
            o += nf
def cones(items, bind, name, mat, n=5, group=0, hi_n=14, **kw):
    "many spikes in one part: [(base, direction, length, radius, bend vector)]"
    H, Lo = [], []
    for i, (b, d, L, r, bd) in enumerate(items):
        d = unit(d); bd = np.asarray(bd, float); t = bar([b - d * r * .5, b + d * L * .12, b + d * L * .55 + bd * L * .3, b + d * L + bd * L], [r * 1.25, r * .95, r * .52, r * .05], 'x', 'x', n=n, k=2 if L > .10 else 1, hi_n=hi_n, cap=False, up=X if abs(d[0]) < .8 else Y); H.append(t.hi); l = t.lo; l.UV = l.UV + A((i % 7) * .12, (i // 7) * .28); l.chart = np.full(len(l.F), i); Lo.append(l)
    h = join(H); h.set(mat=mat); return Part(name, h, bind, lo=join(Lo), keep='all', group=group, **kw)
def normal(S, u, v, out):
    e = .004; f = lambda a, b: S(np.array(float(a)), np.array(float(b))); n = unit(np.cross(f(u + e, v) - f(u - e, v), f(u, v + e) - f(u, v - e))); return f(u, v), n * np.sign(n @ out(f(u, v))) if n @ out(f(u, v)) != 0 else n

def make(draft=False):
    b = Body(1.72, 'orc', legsp=6.5, sh=.168, arm=1.80, hd=1.26, tusk=0, foot=1.35, face=dict(scowl=1.15, brow=1.35, nose=1.3, jaw=1.5, eye=1.15)); c = Fig('OR_BoarRider', b, draft=draft, tex=1536, gradient=(.92, 1.06)); r = c.rig; H = b.H; J = b.J
    skin = c.mat('orcskin'); eye = c.mat('eye', iris='#E08A2A', white='#8E7A48', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.78, glow=1.1); tooth = c.mat('bone', col='#D8C9A2'); mouth = c.mat('plain', col='#2B0F0F'); tongue = c.mat(wetskin, col='#8A3F3A'); c.alias = {250: eye, 251: tooth, 252: mouth}
    iron = c.mat('iron', col='#4D5057', rust=.45, wear=1.25); bright = c.mat('iron', col='#7C7F84', rough=.38, hammered=.4, rust=.2, light=(.88, .89, .90)); lea = c.mat('leather', col='#4A3223'); dlea = c.mat('leather', col='#2E211A'); team = c.mat('cloth', team=1, wear=1.); bone = c.mat('bone', col='#CDBE98', root=1); plain_bone = c.mat('bone', col='#CDBE98', crack=.6); thread = c.mat('bone', col='#C4B48C', crack=0, rough=.85); wood = c.mat('wood', col='#54381F', axis=None); hair = c.mat('hair', col='#1C1613'); paint = c.mat('bone', col='#BDB596', crack=.2, rough=.85); steelc = c.mat('steel', col='#A3A7AC', rough=.5, metal=.6, rust=.2, dent=1.6, hammered=.5)
    W = 1.46
    # ================================================================ rider: body with a roaring mouth
    f = b.sculpt(h=.0055, hands='grip', feet='bare', skin=skin); u = b.hs; h = b.h; Mu = lambda P, rr, k=.02, **kw: f.muscle([h(*p) for p in P], np.array(rr) * u, k=k * u, **{'mat': skin, **kw}); El = lambda p, rr, k=.03, **kw: f.ell(h(*p), np.array(rr) * u, k=k * u, **{'mat': skin, **kw})
    El((0, -.350, -.030), (.135, .105, .090), k=.07, mir=False); Mu([(.215, -.03, .14), (.170, -.20, .02), (.085, -.355, -.035)], [.070, .070, .062], k=.07)                      # jaw dropped
    El((0, -.455, .150), (.128, .150, .088), k=.030, mode='sub', mat=252, mir=False); El((0, -.390, .085), (.075, .100, .028), k=.012, mat=tongue, mir=False)
    Mu([(.140, -.375, .150), (.105, -.440, .238), (.050, -.490, .262), (0, -.500, .256)], [.018, .021, .021, .019], k=.016); Mu([(.140, -.375, .140), (.112, -.430, .062), (.055, -.478, .036), (0, -.488, .032)], [.018, .022, .025, .024], k=.016)     # lips drawn back
    for i, x in enumerate((.018, .052, .084)): f.muscle([h(x, -.444 + .10 * x, .250), h(x, -.452 + .10 * x, .188 + .008 * i)], np.array([.018, .010]) * u, k=.002, mat=251); f.muscle([h(x * .9, -.432 + .10 * x, .050), h(x * .9, -.442 + .10 * x, .104)], np.array([.017, .010]) * u, k=.002, mat=251)
    f.muscle([h(.102, -.415, .060), h(.122, -.478, .130), h(.138, -.492, .215), h(.140, -.468, .310)], np.array([.030, .031, .023, .004]) * u, k=.003, mat=251)
    Mu([(.075, -.455, .335), (.135, -.395, .270), (.175, -.330, .160)], [.012, .018, .012], k=.03); Mu([(.060, -.440, .375), (.110, -.410, .315), (.150, -.355, .230)], [.005, .008, .005], k=.012, mode='sub', mat=None)      # snarl folds
    Mu([(.40, .095, .53), (.50, .150, .60), (.575, .185, .665)], [.034, .030, .020], k=.02)      # stronger ear tips
    lo, hi = h(-.75, -.72, -.22), h(.75, .55, 1.08); m = f.multires([(lo, hi, .0026 if not draft else .0032)]); hz = h(0, 0, -.12)[2]
    p = Part('body', m, 'skin', tris=3270, dens=.92, keep='cull'); p.src = f.mesh(); p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 2.2)]; p.weight = lambda V: 1 + 1.6 * sstep(hz - .03, hz + .02, V[:, 2]) + 2.5 * (V[:, 2] > hz) * (np.abs(V[:, 0]) > .30 * b.hs) + .5 * (np.abs(V[:, 0]) > .20 * H) + 3.0 * (np.linalg.norm(V - h(0, -.45, .15), axis=1) < .20 * u) + .9 * (np.abs(V[:, 0]) > abs(J['wrist.L'][0])); c.add(p)
    def war(V):       # war paint: claw strokes dragged over brow and cheeks
        e = (V - h(0, 0, 0)) / u; x, y, z = e.T; r_ = .55 * noise(V * A(1, 1, .25), .010, 3) + .45 * noise(V, .006, 9); m_ = 0
        for x0, z0, z1, w_, sl in ((.0, .60, .90, .026, 0), (.075, .63, .87, .022, .10), (-.075, .63, .85, .022, -.10), (.170, .17, .345, .024, -.12), (.235, .15, .37, .024, -.10), (-.170, .18, .345, .024, .12), (-.235, .14, .37, .024, .10), (.0, .02, .075, .030, 0)): t = (z - z0) / (z1 - z0); m_ = np.maximum(m_, sstep(1.15, .75, np.abs(x - x0 - sl * (z - z1)) / (w_ * (.45 + .75 * np.clip(t, 0, 1)))) * sstep(-.04, .08, t) * sstep(1.04, .92, t))
        return m_ * (y < -.05) * sstep(1.5, .7, r_)
    p.region(war, mat=paint)
    T = b.T; p.line([T(.03, -.115, .795), T(.075, -.11, .765), T(.115, -.09, .725)], .009, -.0025, tint=(1.10, .72, .62), taper=True); p.line([T(-.10, -.10, .70), T(-.05, -.11, .665)], .008, -.0022, tint=(1.10, .72, .62), taper=True); p.line([T(-.095, .06, .80), T(-.05, .10, .73), T(-.03, .10, .67)], .010, -.0025, tint=(1.10, .72, .62), taper=True)
    c.add(ar.hair_cap(b, hair, front=.84, sides=.62, back=.30, thick=.014, spikyness=.02, tris=170))
    # ---- shoulder pieces: iron, spikes on the back, two great tusks each
    for S, sx in (('R', -1), ('L', 1)):
        P = c.add(ar.pauldron(b, S, iron, size=.96, lames=1, collar=.030, jag=.003, seed=4 if S == 'R' else 9, studs=bright, lame_mat=iron, hang=.50, nu=10, nv=3)); cap = c.pick('pauldron.' + S)[0]; cap.trim(.010, .0025, bright); pl_ = unit(A(.40 * sx, .03, .90)); top = cap.hi.V[(cap.hi.V @ pl_).argmax()]; cap.dots([top], .024, .009, bright); cap.dots([top + unit(np.cross(pl_, A(np.cos(t), np.sin(t), .1))) * .046 for t in np.linspace(0, 6.283, 7)[:-1]], .0055, .004, bright); bd = cap.bind; sh = J['shoulder.' + S]; [q.studs(at=.012, pitch=.03, r=.0045, h=.003, mat=bright) for q in c.pick('lame*.' + S)]
        o = A(sx, 0, 0); F_ = lambda x, y, z: sh + (o * x + Y * y + Z * z) * H
        for k, (t0, L) in enumerate((((.010, -.080, .010), 1.), ((.045, .050, .040), .80))):
            q0 = F_(*t0); yy = -.030 if k == 0 else .045; pts = [q0, q0 + (o * .065 + Y * yy - Z * .018) * H * L, q0 + (o * .118 + Y * yy * 1.6 + Z * .030) * H * L, q0 + (o * .128 + Y * yy * 1.7 + Z * .100) * H * L, q0 + (o * .100 + Y * yy * 1.4 + Z * .165) * H * L]
            c.add(bar(pts, np.array([.0205, .0205, .0165, .0105, .0012]) * H * L ** .5, bd, f'stusk{k}{S}', n=8, k=6, mat=bone, dens=1.1)); d0 = unit(pts[1] - pts[0]); c.add(bar([pts[0] - d0 * .012, pts[0] + d0 * .020 * H, pts[0] + d0 * .036 * H], np.array([.026, .0255, .0235]) * H * L ** .5, bd, f'cuff{k}{S}', n=8, k=2, mat=bright))
        sp = []
        for x, y, z, L in ((.075, .015, .050, .075), (.088, -.030, .020, .062), (.085, .055, .010, .070), (.030, .035, .072, .060)): d = unit(A(sx * x, y, z) + A(sx * .02, 0, .01)); sp.append((F_(x, y, z) - d * .012, d, L, .0135, (0, .1, .1)))
        c.add(cones(sp, bd, 'shspikes' + S, bright))
    # ---- straps, necklace, belt
    s1 = c.add(strap([T(-.092, .0, .862), T(-.080, -.066, .815), T(-.02, -.085, .735), T(.045, -.080, .665), T(.092, -.010, .60), T(.060, .065, .65), T(-.0, .080, .725), T(-.066, .068, .81)], 'skin', f, w=.044, thick=.007, name='strapA', mat=lea, closed=True, n=15)); s1.dots(np.array([s1.curve[k] + s1.normals[k] * .008 for k in range(2, 62, 3)]), .0055, .003, bright)
    s2 = c.add(strap([T(.092, .010, .862), T(.066, .072, .80), T(0, .085, .715), T(-.060, .065, .65), T(-.095, .0, .605)], 'skin', f, w=.036, thick=.005, name='strapB', mat=dlea, n=7))
    c.add(am.necklace(b, dlea, plain_bone, n=7, z=.815, drop=.052, size=.066, big=True)); c.add(ar.belt(b, lea, z=.572, w=.074, off=.012, thick=.011, name='belt', buckle_mat=bright, studs=bright, bind={'hips': .75, 'spine': .25})); c.add(ar.belt(b, iron, z=.598, w=.020, off=.016, thick=.010, name='belt2', bind={'hips': .55, 'spine': .45}, nu=12))
    # ---- torn loincloth over both thighs
    hem, us = cl.torn(7, .42, 5); sk = c.add(cl.ring_skirt(b, lambda V: {'hips': 1 - .94 * sstep(.560 * H, .47 * H, V[:, 2]), 'thigh.L': .94 * sstep(.560 * H, .47 * H, V[:, 2]) * sstep(-.07, .07, V[:, 0]), 'thigh.R': .94 * sstep(.560 * H, .47 * H, V[:, 2]) * sstep(.07, -.07, V[:, 0])}, .560, .385, off=(.012, .040), mat=team, nu=15, nv=3, n_folds=9, depth=.010, hem=hem, us=us, name='loin', seed=5)); sk.trim(.010, .0016, thread, at=.012)
    c.add(am.bones_row(b, plain_bone, n=5, span=120, L=.085, off=.040))
    # ---- arms and legs
    c.add(cl.wraps(b, 'elbow.R', 'wrist.R', 'fore.R', turns=6, mat=lea, off=.006, v0=.42, v1=1.02, name='wrapR', nu=8, nv=3)); c.add(cl.wraps(b, 'elbow.L', 'wrist.L', 'fore.L', turns=6, mat=lea, off=.004, v0=.72, v1=1.04, name='wrapL', nu=8, nv=2))
    fL, d_, fr, ou = b.limb('elbow.L', 'wrist.L'); br = c.add(ar.limb_plate(b, 'elbow.L', 'wrist.L', 'fore.L', iron, v=(.05, .88), th=(-140, 140), front=ou, off=.014, flare=(.016, .006), nu=8, nv=2, name='bracerL', thick=.008, ridge=.006)); br.trim(.012, .0028, bright); br.studs(at=.020, pitch=.036, r=.0055, h=.004, mat=bright)
    c.add(cones([(fL(t, .014 * a_, .037) - ou * .004, unit(ou + fr * .35 * a_), .050, .0115, (0, 0, 0)) for t, a_ in ((.22, -.8), (.22, .8), (.44, 0), (.64, -.8), (.64, .8))], 'fore.L', 'brspikes', bright))
    fR, dR, frR, ouR = b.limb('shoulder.R', 'elbow.R')
    for S in 'LR':
        g = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, iron, v=(.14, .98), th=(-125, 125), off=.012, ridge=.010, flare=(.010, .010), nu=7, nv=2, name='greave.' + S, thick=.008)); g.trim(.011, .0026, bright); g.studs(at=.020, pitch=.038, r=.0055, h=.004, mat=bright); k_ = c.add(ar.cop(b, 'knee', S, iron, bright, r=.045, nu=8)); [k_.dots([k_.hi.V[(k_.hi.V @ FRONT).argmax()]], .016, .006, bright)]
        fk, dk, kr, ko = b.limb('knee.' + S, 'ankle.' + S); c.add(cones([(fk(.0, .058, 0), unit(kr + Z * .2), .058, .014, (0, 0, .1))], 'shin.' + S, 'kspike' + S, bright))
    # ================================================================ spear with streamers
    c0, dd, pp, gg = b.hand_frame('R'); zt = 1.02 * H
    for n_, z_, sd in (('strA', zt - .035 * H, 3), ('strB', zt - .075 * H, 8)):
        a0 = c0 + gg * z_; ln = (.46 if n_ == 'strA' else .36) * H; pts = [a0 + A(0, .0, 0), a0 + A(0, .01, -.30 * ln), a0 + A(0, .02, -.65 * ln), a0 + A(0, .02, -ln)]; r.chain(n_, 'prop.R', pts, stiff=.10, damp=.10, radius=.02, collide=False)
        hm, u2 = cl.torn(2, .30, sd); w_ = .034 * H; c.add(cl.panel([a0 + gg * w_ * .8, a0, a0 - gg * w_ * .8], -Z, (lambda n: lambda V: r.chain_weights(V, n, .02))(n_), L=ln, name=n_, nv=5, us=u2, hem=hm, n_folds=1.2, depth=.010, flare=.10, mat=team, out=X, seed=sd, thick=.004, held=True, dens=.9))
    k = dict(bind='prop.R', held=True); hd = [(0, .40), (.026, .27), (.047, .13), (.050, .085), (.030, .060), (.040, .040), (.088, .070), (.098, .040), (.090, -.045), (.062, -.082), (.060, -.030), (.030, -.004), (.020, -.050)]; hd = [(x * H * 1.06, y * H * 1.06) for x, y in hd]; hd = hd + [(-x, y) for x, y in hd[::-1][:-1]]
    sp = [bar([(.004, 0, -.50 * H), (-.004, .003, -.2 * H), (.003, 0, .15 * H), (-.004, 0, .55 * H), (0, 0, zt)], np.array([.0165, .0155, .0160, .0150, .0160]) * H, 'prop.R', 'haft', n=8, k=5, mat=wood, held=True), slab(hd, name='spearhead', thick=.026, bevel=.034 * H, edge=.0008, warp=lambda q: np.c_[q[:, 0], q[:, 2], q[:, 1] + zt], mat=steelc, lo_step=.6, lo_inner=1., simp=.0012, dens=1.35, step=.0045, **k),
          bar([(0, 0, zt - .070 * H), (0, 0, zt - .01), (0, 0, zt + .075 * H)], np.array([.021, .025, .015]) * H, name='socket', n=8, k=2, mat=bright, **k), bar([(0, 0, -.57 * H), (0, 0, -.50 * H), (0, 0, -.44 * H)], np.array([.003, .021, .020]) * H, name='butt', n=7, k=2, mat=bright, **k), bar([(0, 0, -.055 * H), (0, 0, .055 * H)], [.0195 * H], name='gripw', n=8, k=1, mat=dlea, **k)]
    for z_, w_, mt in ((zt - .10 * H, .032, team), (zt - .22 * H, .018, team), (.46 * H, .020, lea), (.24 * H, .016, team)): q = bar([(0, 0, z_ - w_ * H), (0, 0, z_), (0, 0, z_ + w_ * H)], np.array([.0185, .0215, .0185]) * H, name='bind', n=8, k=1, mat=mt, **k); [q.line([(np.cos(t) * .021 * H, np.sin(t) * .021 * H, zz + (t / 6.283) * .010) for t in np.linspace(0, 6.283, 12)], .0035, -.0018) for zz in np.arange(z_ - w_ * H, z_ + w_ * H, .011)]; sp.append(q)
    sp[1].line([(0, y_, zt + .05 * H) for y_ in (0,)] + [(0, 0, zt + .36 * H)], .010, .0030, soft=.9)
    for x_, z0, z1 in ((.022, .10, .22), (-.020, .13, .20)): sp[1].line([(x_ * H, -.02, zt + z0 * H), (x_ * H * .4, -.02, zt + z1 * H)], .0045, -.0016)
    c.add(ar.in_hand(b, 'R', sp))
    # ================================================================ the boar
    q = WarBoar(W, b).mount(c); P = q.P; at = q.at; coat = c.mat(furcoat(at, W)); q.wet = c.mat(wetskin); claw = c.mat('horn', col='#3A2F28', tip='#8A7A62'); bmouth = c.mat('plain', col='#1C0A0A'); cent = [P(s_ * .110, -.826, .712) for s_ in (1, -1)]; beye = c.mat(beasteye, centers=cent, fwd=[unit(A(s_ * .60, -.78, .10)) for s_ in (1, -1)])
    bp = q.part(c, dict(skin=coat, hoof=claw, eye=beye, mouth=bmouth, tusk=tooth), tris=3480, dens=.62, h=.0046 * W, head_dens=1.75); bp.hi.at.pop('uv', None); G = q.f; ctr = lambda V: (V - at) / W
    # ---- tusks and teeth
    for sx in (1, -1):
        t = lambda *a: P(a[0] * sx, a[1], a[2]); n_ = 'LR'[sx < 0]
        c.add(bar([t(.075, -.930, .385), t(.150, -1.030, .385), t(.222, -1.085, .455), t(.252, -1.080, .570), t(.232, -1.045, .690), t(.190, -1.010, .775)], np.array([.036, .044, .042, .033, .020, .002]) * W, 'm_jaw', 'tusk' + n_, n=9, k=8, mat=bone, group=1, dens=1.0, hi_n=36)); c.add(bar([t(.120, -.995, .380), t(.150, -1.030, .386), t(.176, -1.055, .404)], np.array([.047, .050, .048]) * W, 'm_jaw', 'tband' + n_, n=9, k=2, mat=bright, group=1))
        c.add(bar([t(.070, -.985, .490), t(.120, -1.065, .488), t(.146, -1.100, .545), t(.140, -1.095, .630)], np.array([.022, .025, .018, .002]) * W, 'm_head', 'tuskb' + n_, n=8, k=5, mat=bone, group=1))
    up = []; dn = []
    for x, y, z, L in ((.022, -1.092, .478, .042), (.050, -1.075, .478, .055), (.074, -1.035, .476, .040), (.088, -.985, .474, .046), (.092, -.935, .474, .036), (.090, -.885, .476, .040)): up += [(P(x * s_, y, z), A(s_ * .1, -.12, -1), L * W, .0125 * W, (0, 0, 0)) for s_ in (1, -1)]
    for x, y, z, L in ((.018, -1.062, .368, .046), (.044, -1.045, .370, .040), (.066, -1.005, .376, .050), (.082, -.950, .388, .038), (.088, -.900, .408, .042)): dn += [(P(x * s_, y, z), A(s_ * .1, -.10, 1), L * W, .0125 * W, (0, 0, 0)) for s_ in (1, -1)]
    c.add(cones(up, 'm_head', 'teethU', tooth, n=4, group=1, hi_n=10)); c.add(cones(dn, 'm_jaw', 'teethD', tooth, n=4, group=1, hi_n=10))
    # ---- face plates: crown, brow, nose, riveted and spiked
    hw = Wrap(G, P(0, -.60, .800), P(0, -1.08, .585), th=(-90, 90), front=Z, off=0., relax=2.5, n=(72, 60), rmax=.42); keel = lambda t: .012 * np.exp(-(t / 9.) ** 2)
    def hplate(name, th, lo, hi, off, nu, nv, sp):
        def S(u, v): t = (2 * u - 1) * th; s_ = np.abs(2 * u - 1); v0, v1 = lo(s_), hi(s_); return hw((t + 90) / 180, v0 + (v1 - v0) * v, extra=off + keel(t) + .006 * sstep(.75, 1, v))
        o = lambda X_: X_ - P(0, 0, 0) * [1, 0, 1] - A(0, 0, .62 * W) - A(0, 1, 0) * (X_[..., 1:2]); pl = c.add(plate(S, 'm_head', name, nu=nu, nv=nv, thick=.013, bevel=.005, lip=.014, mat=iron, out=o, group=1, dens=1.35, step=.005)); pl.trim(.016, .0030, bright); pl.studs(at=.026, pitch=.050, r=.0085, h=.0060, mat=bright)
        it = []
        for x, v, L in sp: p_, n_ = normal(S, (x + 1) / 2, v, o); it.append((p_, unit(n_ + A(0, .25, .15)), L, .021 if L > .08 else .016, (0, .12, 0)))
        c.add(cones(it, 'm_head', name + 'Sp', bright, n=6, group=1)); return pl
    a1 = hplate('crown', 56, lambda s_: -.02 + .05 * s_, lambda s_: .24 + .11 * s_ ** 1.2, .020, 10, 3, ((0, .45, .150), (-.55, .55, .095), (.55, .55, .095)))
    a2 = hplate('brow', 60, lambda s_: .20 + .09 * s_, lambda s_: .56 - .10 * s_ + .06 * np.abs(np.abs(s_ - .45) / .45) - .05, .012, 12, 3, ((0, .42, .120), (-.55, .50, .080), (.55, .50, .080)))
    a3 = hplate('nose', 66, lambda s_: .60 + .13 * s_, lambda s_: .955 + 0 * s_ - .06 * s_, .010, 8, 3, ((0, .32, .085), (-.42, .60, .070), (.42, .60, .070)))
    a1.emblem(emblem.tusks(), P(0, -.70, .93), X, unit(A(0, .9, .45)), .001, mat=thread) if False else None
    for pl, vs in ((a2, (.36,)),):
        for sx in (1, -1): pl.line([hw(np.array((t + 90) / 180), np.array(v), extra=.026) for t, v in zip(np.linspace(8 * sx, 46 * sx, 14), np.linspace(.50, .30, 14))], .005, -.0022)
    halt = lambda n, v0, v1, off: c.add(plate(lambda u, v: hh(u, v0 + (v1 - v0) * v, extra=off), 'm_head', n, nu=16, nv=1, closed=True, thick=.008, lip=.006, mat=lea, group=1, dens=.8, out=lambda X_: X_ - (P(0, 0, .70) * [1, 0, 1] + X_ * [0, 1, 0])))
    # ---- everything on the back is a piece of one wrapped surface: y along the spine, angle t from the top, beyond 88 degrees it hangs straight down
    Y0, Y1, TH, AX = -.52, .60, 112., .70; bw = Wrap(G, P(0, Y0, AX), P(0, Y1, AX), th=(-TH, TH), front=Z, off=0., relax=3, n=(110, 60), rmax=.62)
    def surf(y, t, e=0.):
        y, t, e = np.broadcast_arrays(np.asarray(y, float), np.asarray(t, float), np.asarray(e, float)); a = np.clip(np.abs(t), 0, 88.); s_ = np.sign(t); d = (np.abs(t) - a) * np.pi / 180 * .36 * W; p_ = bw((s_ * a + TH) / (2 * TH), (y - Y0) / (Y1 - Y0), extra=e); return p_ + np.stack([s_ * d * .06, 0 * d, -d], -1)
    outb = lambda X_: (X_ - at - A(0, 0, AX * W)) * [1, 0, 1]
    def bb(k=0.): 
        def w(V): y = ctr(V)[:, 1]; a = sstep(-.34, -.12, y); h_ = sstep(.18, .40, y); return {'m_chest': 1 - a, 'm_spine': a * (1 - h_), 'm_hips': a * h_}
        return w
    kw = dict(group=1, mat=team)
    # saddle blanket: from the shoulders over the rump, torn hem, embroidered border, tribe sign
    hm, _ = cl.torn(9, .20, 7); BT = 152.
    def Sb(u, v):      # u along the body, v across from right to left
        t = 2 * v - 1; y = -.235 + .80 * u; hemk = np.where(t > 0, hm(u), hm(1 - u)); tt = t * BT * (1 - (1 - hemk) * sstep(.45, 1, np.abs(t))) * (1 - .30 * sstep(.62, 1, u)); return surf(y, tt, .016 + cl.folds(u * .9 + .03 * np.sign(t), np.abs(t), 6, .017, 3, start=.40) + .010 * sstep(.5, 1, np.abs(t)))
    bl = c.add(plate(Sb, bb(), 'blanket', nu=13, nv=12, thick=.008, bevel=.003, lip=.010, double=False, out=outb, step=.008, dens=.80, **kw)); bl.trim(.022, .0030, thread, at=.030); bl.trim(.012, .0035, dlea, at=.0)
    zz = lambda a_, sg: [Sb(np.array(u_), np.array(.5 + sg * (.5 - .062 - .020 * (i % 2)))) for i, u_ in enumerate(np.linspace(.06, .94, 45))]
    for sg in (1, -1): bl.line(zz(0, sg), .007, .0020, mat=thread)
    for sx in (1, -1): bl.emblem(emblem.tusks(), surf(.42, sx * 62), A(0, sx, 0), unit(A(-sx * .4, 0, 1)), .150, h=.003, mat=thread, n=unit(A(sx, .1, .55)), depth=.8)
    # iron crescent in front of the rider, spiked haunch plates, belly girth, breast collar
    def strip(name, yc, wd, th0, th1, off, nu, nv, m_, bind, trims=True, st=None, rise=0., **k2):
        def S(u, v): t = th0 + (th1 - th0) * u; return surf(yc(t) + wd(t) * (v - .5), t, off + rise * np.sin(np.pi * v))
        pl = plate(S, bind, name, nu=nu, nv=nv, out=outb, group=1, mat=m_, **{**dict(thick=.012, bevel=.004, lip=.012, step=.006), **k2}); c.add(pl)
        if trims: pl.trim(.015, .0030, bright)
        if st: pl.studs(at=.030, pitch=st, r=.0088, h=.0065, mat=bright)
        pl.S = S; return pl
    cr = strip('crescent', lambda t: -.225 + .16 * np.abs(t / 100.) ** 1.6 - .06, lambda t: .115 - .03 * np.abs(t / 105.), -112, 112, .034, 17, 1, iron, bb(), st=.062, rise=.012)
    cr2 = strip('crescent2', lambda t: -.150 + .17 * np.abs(t / 100.) ** 1.6 - .06, lambda t: .085 - .02 * np.abs(t / 105.), -104, 104, .026, 10, 1, dlea, bb(), st=None, rise=.006)
    it = []
    for t in (-88, -66, -44, 44, 66, 88): p_, n_ = normal(cr.S, (t + 112) / 224, .5, lambda X_: outb(X_)); it.append((p_, unit(n_ + A(0, -.2, .1)), .080, .018, (0, 0, .05)))
    c.add(cones(it, bb(), 'crspikes', bright, n=6, group=1))
    for sx in (1, -1):
        n_ = 'LR'[sx < 0]; it = []
        for j, (y0, y1, t0, t1, off) in enumerate(((.44, .60, 26, 88, .024), (.29, .485, 22, 96, .034), (.15, .335, 30, 104, .044))):
            def S(u, v, y0=y0, y1=y1, t0=t0, t1=t1, off=off): x = 2 * u - 1; return surf(y0 + (y1 - y0) * u + .03 * v, sx * (t0 + 6 * np.abs(x) + (t1 - t0 + 10 * (1 - np.abs(x)) - 6 * np.abs(x)) * v), off + .010 * (1 - x * x) + .012 * sstep(.7, 1, v))
            pl = c.add(plate(S, bb(), f'haunch{j}{n_}', nu=4, nv=4, thick=.012, bevel=.004, lip=.012, step=.006, mat=iron, out=outb, group=1, dens=.95)); pl.trim(.015, .0030, bright); pl.studs(at=.027, pitch=.060, r=.0085, h=.0062, mat=bright)
            for v in ((.30, .72) if j < 2 else (.25, .60)): p_, nn = normal(S, .5, v, outb); it.append((p_, unit(nn + A(0, .25, .15)), .085, .019, (0, .1, 0)))
        c.add(cones(it, bb(), 'hspikes' + n_, bright, n=6, group=1))
        # leather flap under the foot with an iron frame, tags of bone and leather below it
        fl = lambda u, v: surf(-.085 + .165 * u, sx * (74 + 62 * v), .040 + .010 * np.sin(np.pi * u)); pl = c.add(plate(fl, bb(), 'flap' + n_, nu=3, nv=5, thick=.010, mat=lea, out=outb, group=1, lip=.012)); pl.trim(.016, .003, dlea); pl.studs(at=.026, pitch=.045, r=.0055, h=.004, mat=bright)
        for j, (y, l) in enumerate(((-.075, .11), (-.030, .15), (.018, .12), (.064, .155), (.14, .12), (.20, .15), (.26, .11))): p0 = surf(y, sx * (134 if y < .08 else 116), .036); c.add(bar([p0 + Z * .02, p0 - Z * l * .5 * W * .62 + A(sx * .012, 0, 0), p0 - Z * l * W * .62], np.array([.008, .015, .003]) * W * .62, bb(), f'tag{j}{n_}', n=4, k=1, cap=False, mat=plain_bone if j % 2 else lea, group=1, keep='all', dens=.7))
    ring = lambda name, a_, b_, off, m_, bind, nu=18, fr=Z: (lambda w_: c.add(plate(lambda u, v: w_(u, v, extra=off + .006 * np.sin(np.pi * v)), bind, name, nu=nu, nv=1, closed=True, thick=.010, lip=.008, mat=m_, group=1, out=lambda X_: X_ - (a_ + b_) / 2, dens=.75)))(Wrap(G, a_, b_, off=0., relax=2.5, front=fr, n=(72, 12), rmax=.62))
    gi = ring('girth', P(0, -.085, .60), P(0, -.020, .60), .012, lea, bb(), 12); gi.trim(.010, .002, dlea)
    co = ring('collar', P(0, -.500, .775), P(0, -.425, .755), .016, lea, {'m_neck': .7, 'm_chest': .3}, 15); co.trim(.012, .003, dlea); co.studs(at=.027, pitch=.055, r=.011, h=.008, mat=bright)
    # saddle and bedroll
    sd = strip('saddle', lambda t: .015 + 0 * t, lambda t: .30 - .10 * np.abs(t / 42.) ** 2, -42, 42, .030, 6, 3, dlea, 'm_spine', trims=False); sd.trim(.014, .003, lea)
    p1 = P(-.185, .235, 1.) * [1, 1, 0] + Z * (surf(.235, 0)[2] + .062 * W) if False else None; zr = float(surf(.225, 0.)[2]); rl = c.add(bar([A(sx_ * W, at[1] + .235 * W, zr + z_) for sx_, z_ in ((-.200, .035), (-.10, .055), (0, .060), (.10, .055), (.200, .035))], np.array([.050, .056, .058, .056, .050]) * W, 'm_spine', 'roll', n=9, k=5, mat=c.mat('hide', col='#5A4632', light='#9A8260', points=None, shag=.8), group=1))
    for x_ in (-.12, .12): c.add(bar([A((x_ - .017) * W, at[1] + .235 * W, zr + .051), A((x_ + .017) * W, at[1] + .235 * W, zr + .051)], [.062 * W], 'm_spine', 'rollstrap', n=9, k=1, mat=dlea, group=1, cap=False))
    # ---- leg guards: two hinged plates in front, one behind
    def guard(name, a_, b_, bind, off, lo=None, sp=((-.45, .5), (.45, .5), (0, .35))):
        w_ = Wrap(G, P(*a_), P(*b_), th=(-138, 138), off=0., relax=2.5, n=(60, 24), rmax=.24); S = lambda u, v: w_(u, (0 if lo is None else -lo * (1 - np.abs(2 * u - 1)) ** 1.5) + (1 + (0 if lo is None else lo * (1 - np.abs(2 * u - 1)) ** 1.5)) * v, extra=off + .014 * np.abs(2 * v - 1) ** 3 + .010 * np.exp(-((2 * u - 1) / .12) ** 2)); ax = (P(*a_) + P(*b_)) / 2; o = lambda X_: (X_ - ax) * [1, 1, 0]
        pl = plate(S, bind + '.L', name + '.L', nu=7, nv=2, thick=.011, bevel=.004, lip=.012, step=.0055, mat=iron, out=o, group=1); pl.trim(.013, .0030, bright); pl.studs(at=.023, pitch=.044, r=.0070, h=.0055, mat=bright); c.add(pl); c.add(pl.mirrored()); it = []
        for x, v in sp: p_, n_ = normal(S, (x + 1) / 2, v, o); it.append((p_, n_ + A(0, 0, .15), .088, .0215, (0, 0, .05)))
        s_ = cones(it, bind + '.L', name + 'Sp.L', bright, n=5, group=1); c.add(s_); c.add(s_.mirrored())
    guard('fgu', (.205, -.300, .330), (.205, -.325, .205), 'm_ffore', .016, lo=.30); guard('fgl', (.205, -.330, .205), (.205, -.330, .085), 'm_fcan', .014, sp=((-.45, .5), (.45, .5))); guard('rgl', (.186, .475, .235), (.186, .455, .090), 'm_rcan', .014, lo=.2)
    # ---- fur locks over the coat: sampled on the surface, kept away from armour
    g = np.random.default_rng(4); bm = bp.hi; tri = bm.V[bm.F]; ar_ = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); N_ = 9000; ix = g.choice(len(ar_), N_, p=ar_ / ar_.sum()); pts = tri[ix].mean(1); nr = G.grad(pts, .045); q_ = ctr(pts); from scipy.spatial import cKDTree
    hard_ = np.concatenate([p_.hi.V for p_ in c.parts if p_.group == 1 and p_.name != 'beast' and not p_.name.startswith(('tag', 'tusk', 'teeth', 'tband'))]); dh = cKDTree(hard_[::3]).query(pts + nr * .012)[0]; matid = bm.at['mat'][bm.F[ix, 0]]
    x, y, z = q_.T; t_ = np.degrees(np.arctan2(np.abs(x), z - AX)); face = y < -.80; ok = (matid == coat) & (z > .10) & ~(face & (z > .42)) & ~((np.abs(x) > .17) & (y < -.55) & (z > .82))
    under = (y > -.235) & (y < .545) & (t_ < 96); ok &= ~under & (dh > .012); D = flow(q_); D = unit(D - nr * (D * nr).sum(1, keepdims=True) + g.normal(size=D.shape) * .09); Ln = np.where(z < .36, .125, .165) * np.where((z < .46) & (np.abs(y) < .32), 1.25, 1.) * np.where(y < -.66, .78, 1.) * W * g.uniform(.85, 1.15, len(z)); wd_ = np.where(z < .36, .040, .052) * np.where(y < -.66, .8, 1.) * W * g.uniform(.9, 1.15, len(z)); KT = cKDTree(hard_[::3])
    for a_ in (.55, 1.): e_ = pts + D * (Ln * a_)[:, None]; e_ = e_ - G.grad(e_, .03) * np.clip(G.at(e_, .05), -.04, .04)[:, None]; ok &= KT.query(e_)[0] > .020
    spac = np.where(z < .36, .076, .090) * np.where(y < -.66, .8, 1.) * W; sel = []
    for i in np.flatnonzero(ok):
        if sel and (np.linalg.norm(pts[sel] - pts[i], axis=1) < spac[i]).any(): continue
        sel.append(i)
    sp_ = sorted([(pts[i], unit(D[i] - nr[i] * (D[i] @ nr[i])), nr[i], Ln[i], wd_[i]) for i in sel], key=lambda e: e[0][2]); print('tufts', len(sp_)); nl = -(-len(sp_) // 4); nl += nl % 2; [c.add(tufts(G, sp_[i * nl:(i + 1) * nl], f'tufts{i}', coat, W, seed=i)) for i in range(4)]
    # beard, crest between the ears and the shoulders, tail tuft
    ex = [(P(x_, y_, z_), unit(A(x_ * 2, .25, -1)), unit(A(x_, -1, -.3)), .105 * W * k_, .022 * W, .12) for x_, y_, z_, k_ in ((0, -.97, .272, 1.), (.035, -.94, .285, .9), (-.035, -.94, .285, .9), (.06, -.88, .305, .9), (-.06, -.88, .305, .9), (0, -.89, .295, 1.1), (.03, -.83, .31, 1), (-.03, -.83, .31, 1))]; c.add(locks(q, coat, ex, 'beard', 'm_jaw', 20))
    cr_ = [(P(g.normal() * .022, y_, float((surf(y_, 0.)[2] - at[2]) / W) if y_ > Y0 else .95), unit(A(g.normal() * .22, .90, .55)), unit(A(g.normal() * .3, -.7, .7)), .17 * W * g.uniform(.75, 1.2), .021 * W, .10) for y_ in np.linspace(-.53, -.32, 20)]; c.add(locks(q, coat, cr_, 'mane', 'skin:m_', 21))
    te = q.k['tail'][-1]; tl = q.J if False else P(*te); r2 = lambda V: r.chain_weights(V, 'mtail', .02); c.add(bar([P(*p_) for p_ in q.k['tail']], np.array([.040, .028, .022, .018]) * W, r2, 'tail', n=6, k=4, mat=coat, group=1)); c.add(locks(q, coat, [(tl + A(np.sin(a_), np.cos(a_), .3) * .015, unit(A(np.sin(a_) * .35, .35 + np.cos(a_) * .3, -1)), unit(A(np.sin(a_), np.cos(a_), 0)), .17 * W * k_, .030 * W, .08) for a_, k_ in ((0, 1), (1.3, .8), (2.6, 1.1), (3.9, .85), (5.2, .95))], 'tailtuft', r2, 22))
    # ---- nothing pokes through
    c.tuck('body', ['wrap*', 'strap*', 'greave*', 'bracer*'], .004); c.tuck('body', ['pauldron*', 'lame*']); c.tuck('wrapL', 'bracerL', .004); c.tuck('loin', ['belt', 'belt2'], .003); c.tuck('body', ['loin'], .006); c.tuck('body', ['belt'], .004); c.tuck('strapB', 'strapA', .003)
    c.tuck('beast', ['blanket', 'crescent*', 'saddle', 'collar', 'girth', 'crown', 'brow', 'nose', 'fgu*', 'fgl*', 'rgl*'], .010, .06); c.tuck('blanket', ['crescent', 'crescent2', 'haunch*', 'flap*', 'saddle'], .006)
    c.webp_q = dict(base=62, normal=44, orm=42); return c, b

# ================================================================ clips
def guard_pose():
    up = {k: v for k, v in moves.STANCE['unarmed'].items() if k not in ('hips', 'hipr', 'footL', 'footR', 'fpL', 'fpR', 'kneeL', 'kneeR')}
    return {**up, **quad.SEAT, 'hips': (0, 0, .05), 'footL': (.12, .22, .36), 'footR': (.12, .20, .36), 'kneeL': (.9, 1), 'kneeR': (.9, 1), 'fpL': (-6, 16), 'fpR': (-6, 18), 'hipr': (2, 0, -5), 'spine': (4, 0, -3), 'chest': (5, 0, -3), 'head': (-6, 0, 6), 'handR': (.44, .30, -.40), 'wdR': (.30, .26, .92), 'elR': (.9, -.5, -.5), 'handL': (-.05, .52, -.66), 'wdL': (-.5, .8, .25), 'elL': (.9, -.3, -.5)}
def clips(c):
    st = guard_pose(); put, add = moves.put, moves.add
    def jaw(a, keys, d, loop=False): n = len(a['hips']); t = np.linspace(0, d, n); ks = sorted(keys); a['jaw'] = np.interp(t, ks, [keys[k] for k in ks])[:, None]
    def ed(name, a, r):
        n = len(a['hips']); w = 2 * np.pi * np.arange(n) / (n - 1); S = lambda *x: np.stack(np.broadcast_arrays(*x, np.zeros(n))[:-1], 1)
        if name == 'idle': jaw(a, {0: -9, .5: -7, 1.0: -2, 1.5: -7, 2.: -9}, 2.); a['hips'] = a['hips'] + S(0 * w, 0 * w, .004 * np.cos(w)); a['spine'] = a['spine'] + S(1.0 * np.cos(w), 0 * w, 0 * w)
        if name == 'walk':        # heavy gallop: rocking body, head pumping against it, tusks forward
            a['hips'] = a['hips'] * [1, 1, 1.45]; a['hipr'] = a['hipr'] * .95 + S(0 * w, 2.0 * np.cos(w - .7), 0 * w); a['neck'] = a['neck'] + S(-5 + 4 * np.cos(w - 2.2), 0 * w, 0 * w); a['head'] = a['head'] + S(-6 + 4 * np.cos(w - 2.9), 3 * np.cos(w - 1.), 0 * w); a['jaw'] = (1 + 5 * np.cos(w - 2.4))[:, None]
            r['hips'] = r['hips'] * [1, 1, 1.2]; r['spine'] = r['spine'] + A(6, 0, 0); r['chest'] = r['chest'] + A(4, 0, 0); r['head'] = r['head'] - A(8, 0, 0); r['wdR'] = np.broadcast_to(A(.22, .62, .72), (n, 3)) + S(0 * w, .05 * np.cos(w - 2.6), .06 * np.cos(w - 2.6))
        if name == 'attack':
            z3 = (0, 0, 0); z4 = (0, 0, 0, 0)
            K = {.13: dict(hips=(0, -.05, -.05), hipr=(3, 0, -3), chest=(4, 0, -3), neck=(8, 0, -6), neck2=(5, 0, -4), head=(9, 0, -6)), .26: dict(hips=(0, -.10, -.085), hipr=(4, 0, -5), spine=(2, 0, -4), chest=(5, 0, -5), neck=(11, 0, -9), neck2=(6, 0, -6), head=(12, 6, -9), FR=(.06, .10, 55, 50)), .31: dict(hips=(0, -.105, -.088), head=(13, 7, -10), FR=(.02, .02, 30, 30), FL=z4),
                 .40: dict(hips=(0, .175, .005), hipr=(-6, 0, 4), spine=(-3, 0, 3), chest=(-5, 0, 5), neck=(-11, 0, 9), neck2=(-7, 0, 8), head=(-13, -12, 10), FR=(.24, .02, -12, 0), FL=(.10, .10, 45, 25), RL=(-.02, 0, 14, 22), RR=(.03, 0, 10, 14)), .48: dict(hips=(0, .20, .0), hipr=(-7, 0, 5), neck=(-14, 0, 11), head=(-18, -16, 13), FL=(.17, .05, 20, 10)),
                 .62: dict(hips=(0, .15, -.045), hipr=(2, 0, 2), spine=z3, chest=(2, 0, 2), neck=(2, 0, 5), neck2=(0, 0, 3), head=(-3, -4, 6), FL=(.20, 0, -8, 0), FR=(.20, 0, -4, 0)), .80: dict(hips=(0, .05, -.02), FL=(.08, .05, 25, 15), FR=(.10, 0, 6, 0), RL=z4, RR=z4), .90: dict(FL=z4, FR=(.05, .05, 25, 15)), 1.0: {**{k: z3 for k in ('hips', 'hipr', 'spine', 'chest', 'neck', 'neck2', 'head')}, 'FL': z4, 'FR': z4}}
            a = quad._tr(K, 1.0); jaw(a, {0: -9, .13: -6, .28: -14, .36: 4, .42: 15, .52: 12, .70: -4, 1.: -9}, 1.); el = (.8, -.9, .1)
            r = track({0: st, .16: put(st, hipr=(-3, 0, -8), spine=(-2, 0, -6), chest=(-6, 0, -12), handR=(.36, -.10, -.22), wdR=(-.12, .95, .20), elR=el, head=(-2, 0, 14)), .27: put(st, hipr=(-6, 0, -12), spine=(-4, 0, -8), chest=(-8, 0, -18), handR=(.36, -.34, -.12), wdR=(-.26, .95, .08), elR=el, head=(-2, 0, 24)), .31: put(st, hipr=(-6, 0, -12), spine=(-4, 0, -8), chest=(-8, 0, -20), handR=(.36, -.38, -.10), wdR=(-.26, .95, .08), elR=el, head=(-2, 0, 26)),
                       .40: put(st, hipr=(12, 0, 8), spine=(10, 0, 8), chest=(10, 0, 16), handR=(.34, .88, -.22), wdR=(.44, .90, .24), elR=(.8, -.3, -.5), head=(-20, 0, -14), hips=(0, .05, .10)), .50: put(st, hipr=(14, 0, 8), spine=(12, 0, 9), chest=(12, 0, 18), handR=(.34, .90, -.24), wdR=(.46, .89, .26), elR=(.8, -.3, -.5), head=(-22, 0, -16), hips=(0, .06, .10)), .68: put(st, hipr=(6, 0, 2), spine=(6, 0, 3), chest=(8, 0, 5), handR=(.32, .42, -.36), wdR=(.10, .85, .50), head=(-10, 0, 0)), 1.0: st}, 1.0, lag=dict(head=.03))
        if name == 'death': jaw(a, {0: -9, .2: 14, .5: 8, .9: 2, 1.3: 5}, 1.3)
        return a, r
    return quad.make(c, 'lance', walk=6.2, gait_kind='gallop', stance=st, custom=ed, death_s=1.3)
def trial():
    "coarse sculpture, 1024 px, exported to game/dev/_t and shown in three.js (the numpy previews need too much memory for a rider)"
    import subprocess; root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); c, b = make(True); c.draft = False; c.tex = 1536; c.team = '#A3262B'; c.build(None, ss=1, spp=12); c.clips = clips(c); os.makedirs(root + '/game/dev/_t', exist_ok=True); c.export(root + '/game/dev/_t'); nm = c.rig.names; ip = nm.index('prop.R'); gg = b.hand_frame('R')[3]
    for k_ in ('idle', 'walk', 'attack'):
        Wm, Pm = c.clips[k_].world; [print(k_, i, 'spear', np.round(Wm[i, ip] @ gg, 2), 'tip z', round(float(Pm[i, ip][2] + (Wm[i, ip] @ gg)[2] * 1.4 * b.H + c.lift[2]), 2)) for i in range(0, len(Wm), 3)]
    if '--nosheet' in sys.argv: return
    subprocess.run(['node', root + '/tools/blender/kit/sheet.mjs', '../../dev/_t/' + c.name, '1'])
if __name__ == '__main__': trial() if '--trial' in sys.argv else kit_main(make, clips, team='#A3262B')
