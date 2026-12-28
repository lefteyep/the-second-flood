# Shared body parts: hands, feet, muscles, orc head. Every function works on the bones of kit.biped (n = 'L' or 'R').
from kit import *
from kit import _tm
SIDES = {'L': 1, 'R': -1}

def hand(rig, n, mat, size=1.0, keep=.9, back=None):
    """A fist around a grip that runs along X through the point grip(rig, n)."""
    y = SIDES[n]; g = grip(rig, n, size); s = size; c = Clay(.0065 * max(1, s)); w = rig.head['hand' + n]
    c.limb(w + V(-.005, 0, .03), w + V(.0, 0, -.01), .036 * s, .038 * s, k=.03).ball(g + V(-.004, y * .036 * s, .016 * s), (.050 * s, .022 * s, .042 * s), k=.03)
    for i in range(4):
        x = g[0] + (-.036 + .025 * i) * s; r = (.0135, .0145, .014, .012)[i] * s; p = [V(x, g[1] + y * .034 * s, g[2] + .004 * s), V(x + .002, g[1] + y * .022 * s, g[2] - .030 * s), V(x + .003, g[1] - y * .012 * s, g[2] - .031 * s), V(x + .003, g[1] - y * .030 * s, g[2] - .010 * s)]
        for a, b in zip(p, p[1:]): c.limb(a, b, r, r * .94, k=.006)
    c.limb(g + V(.012 * s, y * .030 * s, .030 * s), g + V(.040 * s, -y * .004, .034 * s), .017 * s, .015 * s, k=.014).limb(g + V(.040 * s, -y * .004, .034 * s), g + V(.030 * s, -y * .030 * s, .018 * s), .015 * s, .013 * s, k=.006)
    c.mesh('hand' + n, mat, 'hand' + n, keep=keep)
    if back: Clay(.007).ball(g + V(-.006, y * .054 * s, .014 * s), (.046 * s, .014 * s, .040 * s)).mesh('handplate' + n, back, 'hand' + n, keep=.4)
def grip(rig, n, size=1.0): return rig.head['hand' + n] + V(.012, 0, -.058 * size)

def muscles(rig, mat='orc', bulk=1.0, belly=0.0, h=.0095, keep=1.4, warts=.0012):
    """Strong bare body from neck to ankles in one piece, for orcs and ogres."""
    H = rig.head; b = bulk; c = Clay(h); ch, sp, hp = H['chest'], H['spine'], H['hips']; sh = H['armL'][1]; up = H['armL'][2]; nk = H['head']; X = V(1, 0, 0)
    c.ball(ch + V(.0, 0, .06), (.165 * b, sh * .86, .20 * b), k=.05).ball(sp + V(.01, 0, .02), (.14 * b + belly, .175 * b + belly * .8, .17 * b + belly * .5), k=.06).ball(hp + V(0, 0, .0), (.135 * b, .175 * b, .13 * b), k=.05)
    c.limb(ch + V(.0, 0, .16), nk + V(-.02, 0, .02), .125 * b, .092 * b, k=.05)
    c.limb(nk + V(-.07, 0, -.03), V(H['armL'][0] - .02, sh * .82, up + .045), .070 * b, .068 * b, k=.05, mirror=True)
    c.ball(V(ch[0] + .115 * b, sh * .42, up - .045), (.068 * b, sh * .43, .092 * b), roll(8), k=.012, mirror=True).limb(V(ch[0] + .185 * b, 0, up + .02), V(ch[0] + .165 * b, 0, up - .40), .006, .005, k=.020, cut=True).limb(V(ch[0] - .175 * b, 0, up + .05), V(sp[0] - .150 * b, 0, sp[2] - .05), .010, .010, k=.035, cut=True)
    c.ball(V(ch[0] - .05, sh * .60, up - .20), (.095 * b, .085 * b, .17 * b), k=.05, mirror=True).ball(V(ch[0] - .095 * b, sh * .45, up - .04), (.060 * b, .11 * b, .12 * b), k=.016, mirror=True)
    if belly < .04:
        for i in range(3): c.ball(V(sp[0] + (.122 + .006 * i) * b, .043 * b, up - .215 - i * .078), (.034, .041 * b, .036), k=.006, mirror=True)
        c.ball(V(sp[0] + .045, .135 * b, sp[2] + .03), (.075, .05 * b, .12), k=.03, mirror=True)
    for n, y in SIDES.items():
        a, e, w = H['arm' + n], H['fore' + n], H['hand' + n]; t, k_, f = H['thigh' + n], H['shin' + n], H['foot' + n]; m = (a + e) / 2
        c.ball(a + V(.005, y * .022, .0), (.100 * b, .094 * b, .122 * b), k=.014).limb(a, e, .078 * b, .056 * b, k=.03).ball(m + V(.034 * b, 0, -.005), (.058 * b, .056 * b, .092), k=.010).ball(m + V(-.036 * b, y * .012, .01), (.056 * b, .058 * b, .105), k=.012)
        c.limb(e, w, .062 * b, .043 * b, k=.03).ball(e * .72 + w * .28 + V(.018, y * .018, 0), (.060 * b, .060 * b, .090), k=.013).ball(e * .75 + w * .25 + V(-.012, -y * .014, 0), (.054 * b, .052 * b, .088), k=.013)
        c.limb(t + V(0, 0, .02), k_, .122 * b, .078 * b, k=.05).ball((t + k_) / 2 + V(.045, y * .035, .02), (.080 * b, .068 * b, .15), k=.013).ball(t * .3 + k_ * .7 + V(.045, -y * .035, .0), (.054 * b, .052 * b, .08), k=.012).ball(k_ + V(.045, 0, .0), (.045 * b, .05 * b, .055), k=.018)
        c.limb(k_, f, .070 * b, .050 * b, k=.03).ball(k_ * .68 + f * .32 + V(-.038, 0, 0), (.062 * b, .064 * b, .11), k=.03)
    bones = ['hips', 'spine', 'chest'] + [q + n for n in 'LR' for q in ('arm', 'fore', 'thigh', 'shin')]
    def w(P):
        W = np.zeros((len(P), len(bones)))
        for i, q in enumerate(bones):
            a, z = rig.head[q], rig.tail(q)
            if q in ('chest', 'spine', 'hips'): a, z = a - V(0, sh * .5, 0), z + V(0, sh * .5, 0)
            if q == 'chest': z = V(rig.head['head'][0], 0, up)
            D = P - a; d = z - a; t = np.clip(D @ d / (d @ d), 0, 1); r_ = np.linalg.norm(D - t[:, None] * d, axis=1)
            if q in ('chest', 'spine', 'hips'): c0 = rig.head[q]; c1 = V(rig.head['head'][0], 0, up) if q == 'chest' else rig.tail(q) if q == 'spine' else c0 + V(0, 0, -.05); dd = c1 - c0; t = np.clip((P - c0) @ dd / (dd @ dd), 0, 1); near = c0 + t[:, None] * dd; e = P - near; e[:, 1] = np.sign(e[:, 1]) * np.maximum(np.abs(e[:, 1]) - sh * .45, 0); r_ = np.linalg.norm(e, axis=1)
            if q[-1] in 'LR' and len(q) > 3 and q not in ('chest',): r_ = np.where(P[:, 1] * (1 if q[-1] == 'L' else -1) < 0, 9, r_)
            W[:, i] = 1 / (r_ + .015) ** 5
            lim = {'fore': .115, 'arm': .165}.get(q[:-1])   # the flank must not follow an arm that hangs beside it
            if lim: W[:, i] *= np.clip((lim * b - r_) / .025, 0, 1)
        return {q: W[:, i] for i, q in enumerate(bones)}
    return c.mesh('body', mat, w, wobble=warts, freq=22, keep=keep)

def bare_foot(rig, n, mat='orc', size=1.0, claws='bone'):
    f = rig.head['foot' + n]; y = SIDES[n]; s = size; c = Clay(.010)
    c.limb(f + V(0, 0, .02), f + V(-.03 * s, 0, -.035), .055 * s, .052 * s, k=.03).limb(f + V(-.02 * s, 0, -.03), f + V(.12 * s, y * .012, -.058), .056 * s, .042 * s, k=.04)
    toes = [(f + V(.155 * s, y * (-.045 + .031 * i) * s, -.066), (.040, .027, .024, .022)[i] * s if i else .028 * s) for i in range(4)]
    for p, r in toes: c.limb(p - V(.05 * s, 0, -.012), p + V(.018 * s, 0, 0), min(r, .028 * s), .021 * s, k=.012)
    c.brick(f + V(.05, 0, -.090 - .045), (.7, .5, .09), k=.008, cut=True).mesh('foot' + n, mat, 'foot' + n, keep=.8)
    for i, (p, r) in enumerate(toes): tube(f'claw{n}{i}', [p + V(.020 * s, 0, .010), p + V(.040 * s, 0, .006), p + V(.054 * s, 0, -.012)], [.014 * s, .011 * s, .003], claws, 'foot' + n, n=6, keep=.5)

def orc_head(rig, mat='orc', size=1.0, tusks=.042, ears=True, mouth=False, eye='eye', keep=2.6):
    """Heavy brow, broad flat nose, strong under jaw with tusks. Centre of the skull lies above the bone 'head'."""
    s = size; o = rig.head['head'] + V(.035, 0, .125) * s; P = lambda x, y, z: o + V(x, y, z) * s; c = Clay(.0065 * s)
    W_ = lambda *a: V(*a) * s
    c.ball(P(-.022, 0, .035), W_(.108, .088, .104), k=.03).brick(P(.042, 0, -.030), W_(.125, .130, .150), rnd=.040 * s, k=.03).brick(P(.050, 0, -.100), W_(.135, .158, .068), rnd=.028 * s, k=.022)   # skull, face, jaw
    c.ball(P(.112, 0, -.114), W_(.024, .044, .024), k=.02).limb(P(-.03, .080, -.045), P(.030, .076, -.098), .022 * s, .022 * s, k=.025, mirror=True)
    c.limb(P(.120, .012, .020), P(.084, .072, .046), .0175 * s, .013 * s, k=.012, mirror=True).ball(P(.112, 0, .034), W_(.018, .026, .016), k=.014)                                                  # angry brow
    c.ball(P(.118, .038, .001), W_(.026, .021, .0125), k=.010, cut=True, mirror=True).limb(P(.098, .058, -.022), P(.040, .082, -.004), .016 * s, .015 * s, k=.016, mirror=True)                       # sockets, cheek bones
    c.limb(P(.119, .018, .0135), P(.101, .058, .0205), .0085 * s, .007 * s, k=.004, mirror=True).limb(P(.113, .022, -.012), P(.099, .054, -.008), .006 * s, .005 * s, k=.004, mirror=True)  # lids
    c.limb(P(.108, 0, .014), P(.126, 0, -.018), .011 * s, .015 * s, k=.010).ball(P(.128, 0, -.026), W_(.018, .021, .014), k=.008).ball(P(.119, .021, -.029), W_(.015, .013, .012), k=.007, mirror=True)  # nose
    c.ball(P(.139, .0105, -.036), W_(.009, .0065, .006), k=.004, cut=True, mirror=True).ball(P(.104, 0, -.056), W_(.026, .056, .019), k=.012)
    c.limb(P(.128, .028, -.036), P(.108, .060, -.074), .0035 * s, .003 * s, k=.007, cut=True, mirror=True)                                                                                             # folds beside the nose
    c.brick(P(.128, 0, -.073), W_(.075, .112, .034 if mouth else .0062), rnd=.003 * s, k=.005, cut=True).limb(P(.121, .0, -.087), P(.108, .044, -.084), .012 * s, .010 * s, k=.008, mirror=True)
    for z, x in ((.060, .112), (.074, .100)): c.limb(P(x, .008, z), P(x - .018, .046, z + .006), .0028 * s, .002 * s, k=.007, cut=True, mirror=True)                                               # frown lines
    if ears: c.limb(P(-.012, .078, .010), P(-.052, .172, .062), .027 * s, .003 * s, k=.012, mirror=True).limb(P(.008, .092, .012), P(-.032, .150, .050), .014 * s, .003 * s, k=.008, cut=True, mirror=True)
    c.mesh('head', mat, 'head', wobble=.0008, freq=40, keep=keep)
    for y in (1, -1):
        rivets(f'eye{y}', [P(.095, y * .037, .002)], .0125 * s, eye, 'head', keep=.6); rivets(f'pupil{y}', [P(.1045, y * .0365, .002)], .0058 * s, 'black', 'head', detail=True)
        if tusks: tube(f'tusk{y}', [P(.100, y * .040, -.092), P(.121, y * .045, -.076), P(.126, y * .049, -.076 + tusks * .55), P(.119, y * .052, -.076 + tusks)], np.array([.0105, .010, .0075, .0015]) * s, 'bone', 'head', n=7, keep=1)
    return o

def around(a, b, ra, rb, squash=1.0, bulge=0.0, start=0.0):
    """Surface fn(u, v) round a limb from a (v = 0, upper end) to b. u = 0.5 looks forward (+X)."""
    a, b = V(*a), V(*b); up = (a - b) / np.linalg.norm(a - b); s = V(1, 0, 0) - up[0] * up; s /= np.linalg.norm(s); t = np.cross(up, s)
    def fn(u, v): q = (u - .5) * 2 * math.pi + start; r = ra + (rb - ra) * v + bulge * math.sin(math.pi * v); return a + (b - a) * v + r * (math.cos(q) * s + squash * math.sin(q) * t)
    return fn
def rim(fn, v, n=24, u0=0, u1=1, off=0): return [fn(u, v) for u in np.linspace(u0, u1, n)]
def oval(rx, ry, z, x=0, n=26, tilt=0): return [V(x + rx * math.cos(a), ry * math.sin(a), z + tilt * math.cos(a)) for a in np.linspace(0, 2 * math.pi, n)]
def buckle(name, at, size, mat, bone, R=None, d=.012, **kw):
    w, h = size; p = [V(0, y, z) for y, z in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2))]
    tube(name, _tm(p, at, R), d, mat, bone, n=6, **kw)
