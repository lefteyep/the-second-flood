"""kit.armor: ready made pieces for a Body: pauldrons, arm and leg plates, gauntlets, boots, belts, helmets, shields, weapons.
Sizes that end in _h are in units of the body height, everything else in metres."""
import numpy as np
from .core import *
from .sdf import Field
from .part import Part
from .hard import *
from .hard import _resample, _polysd
from . import cloth

def side(S): return 1 if S == 'L' else -1
# ---------------------------------------------------------------- shoulders
def pauldron(b, S, mat, size=1., lames=3, trim=None, flare=.010, ridge=.006, collar=0., step=.0035, tilt=0., nu=12, nv=5, thick=.007, hang=.62, wide=1., bind=None, jag=0., seed=0, spikes=None, studs=None, lame_mat=None):
    """cap over the shoulder joint + overlapping lames down the upper arm.  collar = raised edge against the neck, jag = crooked orcish hems (m),
    spikes = [(azimuth deg, polar deg, length, radius, mat)...]"""
    H = b.H * size; a = b.p['arm'] ** .62; J = b.J['shoulder.' + S]; sx = side(S); L, d, fr, ou = b.limb('shoulder.' + S, 'elbow.' + S); pole = unit(A(.40 * sx, .03, .90)); g = np.random.default_rng(seed); ph = g.uniform(0, 6, 4)
    ex = unit(A(sx, 0, 0) - pole * (A(sx, 0, 0) @ pole)); ey = FRONT; F = np.stack([ex, ey, pole], 1)              # x' = down the arm, y' = front, z' = pole
    r = A(.076 * wide, .070 * wide, .056) * H * a; c = J - pole * .010 * H - ex * .006 * H + A(0, 0, .003)
    def shape(u, v):
        az = u * 2 * np.pi; k = flare * sstep(.72, 1., v) + ridge * np.exp(-((np.minimum(az, 2 * np.pi - az)) / .16) ** 2) * np.sin(np.pi * np.clip(v, 0, 1)) ** .6
        if step: k = k + step * (sstep(.50, .53, v) + sstep(.74, .77, v)) - step * .8 * v * 2
        if collar: k = k + collar * sstep(.55, 1, v) * np.exp(-((az - np.pi) / .75) ** 2)
        if jag: k = k + jag * v * (np.sin(3 * az + ph[0]) + .6 * np.sin(7 * az + ph[1]))
        return k
    span = lambda u: 80 + 14 * np.cos(u * 2 * np.pi)
    def Scap(u, v):
        az = u * 2 * np.pi; pb = np.radians(4 + (span(u) + (jag * 700 * np.sin(5 * az + ph[2]) if jag else 0) - 4) * v); q = np.stack([np.sin(pb) * np.cos(az), np.sin(pb) * np.sin(az), np.cos(pb)], -1); p = q * r + q * shape(u, v)[..., None]; return c + p @ F.T
    bd = bind or {'clav.' + S: .45, 'arm.' + S: .55}; cap = plate(Scap, bd, 'pauldron.' + S, nu=nu, nv=nv, closed=True, thick=thick, lip=.02, mat=mat, dens=1.25, out=lambda G: G - c)
    if trim: cap.trim(.0095 * size ** .5, .0028, trim)
    if step and not jag:
        for vv in (.515, .755): cap.line([Scap(np.array(u), np.array(vv - .012)) for u in np.linspace(0, 1, 60)], .0035, -.0012)
        cap.dots([Scap(np.array(u), np.array(.635)) for u in np.arange(.04, 1, .0834)], .0046, .003, trim)
    if studs: cap.studs(at=.018, pitch=.034, r=.0048, h=.003, mat=studs)
    ps = [cap]; Wb = Wrap(b.f, L(.0), L(1.), th=(-128, 128), front=ou, off=.0, relax=5)
    for i in range(lames):
        t0 = .22 + hang * i / max(lames, 1) * .62; t1 = t0 + hang * .62 / max(lames, 1) + .10; o0 = (.020 - .0035 * i) * a
        def Sl(u, v, i=i, t0=t0, t1=t1, o0=o0):
            w = 1 - .10 * i; j = jag * .8 * np.sin(u * 17 + ph[3] + i * 2) * v if jag else 0; arch = .10 * (1 - np.abs(2 * u - 1) ** 2) if not jag else .05; base = Wb(.5 + (u - .5) * w, t0 + (t1 - t0) * v * (1 - .22 * np.abs(2 * u - 1) ** 2) + j * 4 * 0, extra=(o0 + (.0075 * v if i < 9 else 0) + j)); return base
        q = plate(Sl, {'arm.' + S: min(.72 + .1 * i, 1), 'clav.' + S: max(.28 - .1 * i, 0)}, f'lame{i}.{S}', nu=8, nv=2, thick=thick * .75, lip=.008, mat=lame_mat or mat, dens=1.1)
        if trim: q.trim(.007, .0022, trim)
        ps.append(q)
    for k, s_ in enumerate(spikes or ()):
        az, pol, ln, rd, m = s_; u = (az % 360) / 360; v = pol / 80; p = Scap(np.array(u), np.array(v)); e = 1e-3; n = unit(p - (c - pole * r[2] * .3)); ps.append(spike(p, n, ln, rd, bd, f'spike{k}.{S}', mat=m, bend=.12, up=pole))
    return ps
def limb_plate(b, a, e, bind, mat, v=(0., 1.), th=(-180, 180), front=None, off=.008, ridge=.0, flare=(0., 0.), nu=10, nv=4, thick=.006, trim=None, name='plate', point=0., relax=3, add=None, trimw=.008, dens=1., convex=False, **kw):
    """forged plate around a limb a->e (vambrace, greave, cuisse, bracer).  ridge = keel along the front, flare = widening at both ends, point = pointed upper border (m)"""
    P0, P1 = b.J[a], b.J[e]; q0, q1 = P0 + (P1 - P0) * v[0], P0 + (P1 - P0) * v[1]; full = th[1] - th[0] >= 359.5; ln = np.linalg.norm(q1 - q0)
    def ad(u, w): t = np.radians(th[0] + (th[1] - th[0]) * u); r = ridge * np.exp(-(t / .28) ** 2) + flare[0] * (1 - w) ** 4 + flare[1] * w ** 4; return r + (add(u, w) if add else 0)
    W = Wrap(b.f, q0, q1, th=th, front=front if front is not None else FRONT, off=off, add=ad, relax=relax, convex=convex); S = edgecurve(W, lo=lambda u: -point / ln * np.exp(-(np.radians(th[0] + (th[1] - th[0]) * u) / .5) ** 2)) if point else W
    p = plate(S, bind, name, nu=nu, nv=nv, closed=full, thick=thick, mat=mat, dens=dens, lip=.010, **kw); p.W = W
    if trim: p.trim(trimw, .0022, trim)
    return p
def cop(b, joint, S, mat, trim=None, r=.034, wing=.0, off=.004, name=None, front=None, squash=.62, bind=None, point=.010, dens=1., axis=None, nu=10):
    "knee or elbow guard: pointed dome, optional side wing.  r in units of H"
    H = b.H; J = b.J; k = joint + '.' + S; up, dn = {'knee': ('thigh.', 'ankle.'), 'elbow': ('shoulder.', 'wrist.')}[joint]; d = unit(J[dn + S] - J[up + S]); f = unit(np.asarray(front if front is not None else (FRONT if joint == 'knee' else Y), float)); f = unit(f - d * (f @ d)); o = np.cross(d, f); o = o * (side(S) if o[0] * side(S) > 0 else -side(S)) * 1.; o = o if o[0] * side(S) > 0 else -o
    rad = b.f.rays(J[k][None], f[None], 0., .3)[0]; c = J[k] + f * (rad * .15); a = b.p['leg' if joint == 'knee' else 'arm'] ** .85; R = np.stack([o, -d, f], 1); rr = A(r * .92, r * 1.10, 0) * H * a; rr[2] = max(rad * .85 + off * 2 + .008, rr[0] * squash)
    sh = lambda u, v: point * np.exp(-(v / .35) ** 2) + point * .5 * np.exp(-((np.abs(((u * 4) % 2) - 1)) / .22) ** 2) * np.sin(np.pi * v) + .004 * sstep(.8, 1, v) + (wing * np.exp(-((np.minimum(u, 1 - u)) / .07) ** 2) * v ** 2 if wing else 0); S_ = dome(c, R, rr, ((0, 360), (3, 88)), sh); bd = bind or ({'shin.' + S: .55, 'thigh.' + S: .45} if joint == 'knee' else {'fore.' + S: .5, 'arm.' + S: .5}); p = plate(S_, bd, name or f'{joint}cop.{S}', nu=nu, nv=4, closed=True, thick=.006, lip=.012, mat=mat, dens=dens, out=lambda G: G - c)
    if trim: p.trim(.0065, .002, trim)
    return p
def glove(b, S, mat, kind='grip', grow=.0035, tris=420, plate_mat=None, trim=None, cuff=None, r=None, h=.003, knuckles=True):
    "hand (glove or bare) closed around the handle; plate_mat adds a segmented steel back"
    J = b.J; W = J['wrist.' + S]; f = Field(W - .17 * b.p['hand'] ** .5 * b.H / 1.8, W + .17 * b.p['hand'] ** .5 * b.H / 1.8, h * b.H / 1.8); b.hand(f, S, kind, 1, r=r, grow=grow); c, d, p, g = b.hand_frame(S); u = b.H * b.p['hand']; pt = lambda x, y, z: c + d * x * u + p * y * u + g * z * u
    if plate_mat is not None:
        R = np.stack([d, p, g], 1); f.ell(pt(-.014, -.0225 - grow / u, .001), A(.0290, .0135, .0285) * u + grow * .5, R, k=.002, mat=2, mir=False); f.muscle([pt(-.036, -.012, .024), pt(-.036, -.032, .010), pt(-.036, -.032, -.010), pt(-.036, -.012, -.022)], np.full(4, .0048 * u) + grow * .4, k=.003, mat=2, mir=False)
        for i, z in enumerate((.0185, .0062, -.0062, -.0178)): f.ell(pt(.012, -.0305 - grow / u, z), A(.0085, .0050, .0062) * u + grow * .5, R, k=.001, mat=2, mir=False)
    m = f.mesh(); m.at['mat'] = np.where(m.at['mat'] == 2, plate_mat or mat, mat); b_ = 'hand.' + S; return Part('hand.' + S, m, b_, tris=tris, dens=1.0)
def boot(b, S, mat, sole=None, top=.115, cuff=.012, tris=420, pointy=.3, plates=None, plate_mat=None, bulk=1., bind=None, name='boot', h=.0045, shaft=1.):
    "leather boot with welt, heel and ankle creases; plates=n makes an articulated sabaton.  top = shaft height in units of H"
    H = b.H; J = b.J; sx = side(S); an = J['ankle.' + S]; t = unit(J['toe.' + S] - an * [1, 1, 0] - A(0, 0, J['toe.' + S][2])); t = unit(A(.22 * sx, -1, 0)); o = np.cross(t, Z); o = o * np.sign(o[0] * sx); a = b.p['foot'] * bulk; F = Field(an - A(.2, .32, an[2] + .02) * a ** .5, an + A(.2, .2, .30) * a ** .5, h * H / 1.8); g = lambda x, y, z: A(an[0], an[1], 0) + (t * x + o * y) * H * a + A(0, 0, z * H * a); k = dict(mat=1); R = np.stack([o, t, Z], 1)
    kn = J['knee.' + S]; up = an + unit(kn - an) * top * H; rs = b.p['leg'] ** .7 * shaft; F.cone(an, up, .0215 * H * rs, .0265 * H * rs, k=.02, **k); F.muscle([g(-.006, 0, .045), g(.03, .001, .038), g(.075, .002, .0245), g(.104, .000, .0195)], [.0230 * H * a, .0225 * H * a, .0215 * H * a, .0170 * H * a], flat=.86, up=Z, k=.02, **k); F.ell(g(-.015, 0, .021), A(.0200, .0205, .0225) * H * a, R, k=.03, **k); F.ell(g(.104 + .010 * pointy, 0, .016), A(.021, .026, .0165) * H * a, R, k=.03, **k)
    F.displace(lambda P: -.0022 * np.clip(np.sin((P - an) @ unit(Z + t * .55) / (.0125 * H)) , -1, 1) * sstep(.05 * H, .015 * H, np.abs((P - an)[..., 2] - .012 * H)))
    if cuff: F.torus(up, unit(kn - an), .0275 * H * rs, cuff * .62, k=.006, **k)
    wx = lambda x: np.interp(x, [-.043, -.040, -.030, -.012, .020, .055, .085, .108, .122, .130 + .012 * pointy, .134 + .012 * pointy], [-.004, .008, .0175, .0220, .0200, .0245, .0265, .0225, .0155, .006, -.004]) * H * a
    def foot(z0, z1, grow, r): return lambda P: np.hypot(np.maximum((np.abs((P - g(0, .002, 0)) @ o) - wx(((P - g(0, 0, 0)) @ t) / (H * a)) - grow) * .85 + r, 0), np.maximum(np.abs(P[..., 2] - (z0 + z1) * .5 * H) - (z1 - z0) * .5 * H + r, 0)) - r
    lo_, hi_ = g(-.06, -.05, 0) - A(.12, .12, 0), g(.16, .05, .03) + A(.12, .12, 0); F.op(foot(-.02, .030, .0, .012), lo_, hi_, k=.03, mat=1); F.op(foot(-.02, .0105, .0032, .002), lo_, hi_, k=.0015, mat=2); F.cut(A(0, 0, .0005), -Z, k=.002)
    if plates:
        for i in range(plates): x = .020 + i * .088 / plates; F.muscle([g(x, -.030, .012), g(x + .004, -.016, .042 - .15 * x), g(x + .006, .0, .047 - .19 * x), g(x + .004, .016, .042 - .15 * x), g(x, .030, .012)], [.0095 * H * a * 1.1] * 5, flat=1, k=.001, mat=3)
    m = F.mesh(); q = m.at['mat']; m.at['mat'] = np.select([q == 2, q == 3], [sole or mat, plate_mat or mat], mat); fz = J['ball.' + S]
    def w(V): x = sstep(-.012, .018, (V - fz) @ t); s_ = sstep(.012 * H, .055 * H, V[:, 2] - an[2]) ; return {'toe.' + S: x * (1 - s_), 'foot.' + S: (1 - x) * (1 - s_), 'shin.' + S: s_}
    return Part(f'{name}.{S}', m, bind or w, tris=tris, dens=.9)
def belt(b, mat, z=.575, w=.040, thick=.009, name='belt', off=.012, buckle_mat=None, bind=None, nu=18, tilt=0., lip=.006, studs=None, sag=0., bw=1.):
    "waist belt on the outermost layer (b.f).  z in units of H, w in metres"
    H = b.H; c = b.T(0, 0, z); Wp = Wrap(b.f, c + A(0, 0, w / 2), c - A(0, 0, w / 2), off=off, relax=5, first=False, rmax=.30 * H / 1.8 * max(b.p['wa'], b.p['hip']), add=lambda u, v: .002 * (1 - (2 * v - 1) ** 2)); S = (lambda u, v: Wp(u, v) - A(0, 0, 1) * ((sag * (np.cos((u - .5) * 2 * np.pi) + 0) + tilt * np.sin((u - .5) * 2 * np.pi)))[..., None]); p = plate(S, bind or {'hips': .55, 'spine': .45}, name, nu=nu, nv=1, closed=True, thick=thick, mat=mat, lip=lip); p.trim(.0022, -.0011, at=.005, line=False); p.S = S; out = [p]
    if studs: p.dots(np.array([S(np.array(u), np.array(.5)) for u in np.arange(.02, 1, .045) if abs(u - .5) > .07]) , .0055, .004, studs)
    if buckle_mat: q = S(np.array(.5), np.array(.5)); out.append(buckle(q + FRONT * .003, X, FRONT, bind or {'hips': .55, 'spine': .45}, w=w * 1.35 * bw, h=w * 1.45 * bw, r=.0052 * bw, mat=buckle_mat))
    return out
def breastplate(b, mat, trim=None, z=(.835, .60), off=.016, keel=.012, th=(-180, 180), nu=18, nv=7, waist=.010, thick=.007, bind=None, neck=.050, arm=.055, name='cuirass', closed=True, add=None):
    "cuirass around the torso with arm holes and a keel.  The upper border dips at the neck and under the arms"
    H = b.H; a, e = b.T(0, .004, z[0]), b.T(0, .004, z[1]); f = b.f
    def ad(u, v): t = np.radians(th[0] + (th[1] - th[0]) * u); return keel * np.exp(-(t / .22) ** 2) * np.sin(np.pi * np.clip(v * .95 + .05, 0, 1)) ** .7 + waist * v ** 5 + (add(u, v) if add else 0)
    W = Wrap(f, a, e, th=th, off=off, add=ad, relax=4, rmax=.32)
    k = b.p['sh'] * H * 1.0; W.r = np.minimum(W.r, k * .80 + .02)
    lo = lambda u: (lambda t: .02 + .30 * np.exp(-((np.abs(np.abs(t) - np.pi / 2)) / .55) ** 4) + .05 * np.exp(-(t / .4) ** 2))(np.radians(th[0] + (th[1] - th[0]) * u)); p = plate(edgecurve(W, lo=lo), bind or (lambda V: {'chest': sstep(b.T(0, 0, .60)[2], b.T(0, 0, .69)[2], V[:, 2]), 'spine': 1 - sstep(b.T(0, 0, .60)[2], b.T(0, 0, .69)[2], V[:, 2])}), name, nu=nu, nv=nv, closed=closed, thick=thick, mat=mat, lip=.012); p.W = W
    if trim: p.trim(.009, .0025, trim)
    return p
def tassets(b, bind_fn, mat, n=4, z=(.545, .43), th=(20, 150), trim=None, off=(.02, .05), rows=3, thick=.006, jag=0, name='tasset'):
    "hanging hip plates of overlapping rows on both sides"
    out = []; H = b.H; c = b.J['hips']; 
    for S in 'LR':
        sx = side(S); W = Wrap(b.f, A(0, c[1], z[0] * H), A(0, c[1] + .001, z[1] * H), th=(th[0], th[1]) if sx > 0 else (-th[1], -th[0]), off=0, relax=6, first=False, rmax=.33 * H / 1.8); W.r = np.maximum.accumulate(W.r, 1)
        for i in range(rows): v0, v1 = i / rows, (i + 1.18) / rows; q = plate(lambda u, v, v0=v0, v1=v1: W(u, v0 + (v1 - v0) * v, extra=off[0] + (off[1] - off[0]) * (v0 + (v1 - v0) * v) + .005 * v), bind_fn(S) if callable(bind_fn) else bind_fn, f'{name}{i}.{S}', nu=6, nv=1, thick=thick, lip=.008, mat=mat); trim and q.trim(.0065, .002, trim); out.append(q)
    return out

# ---------------------------------------------------------------- helmets (SDF, head units: x, y, z like Body.h)
class Helm:
    "small workshop for helmets: h = Helm(b, grow); sculpt h.f with the helpers in head units; h.part(...)"
    def __init__(s, b, h=.0034, room=(.62, .72, .62)): s.b = b; s.u = b.hs; c = b.h(0, 0, .5); s.f = Field(c - np.array(room) * s.u, c + np.array(room) * s.u + A(0, 0, .25 * s.u), h * b.H / 1.8)
    def p(s, x, y, z): return s.b.h(x, y, z)
    def ell(s, c, r, R=None, k=.0, **kw): s.f.ell(s.p(*c), np.array(r) * s.u, R, k=k * s.u, **{'mir': False, **kw}); return s
    def mus(s, P, r, k=.02, **kw): s.f.muscle([s.p(*c) for c in P], [a * s.u for a in r], k=k * s.u, **{'mir': False, **kw}); return s
    def box(s, c, h, R=None, r=.01, k=0., **kw): s.f.box(s.p(*c), np.array(h) * s.u, R, r=r * s.u, k=k * s.u, **{'mir': False, **kw}); return s
    def cut(s, c, n, k=.004, **kw): s.f.cut(s.p(*c), n, k=k * s.u, **kw); return s
    def part(s, mats, name='helm', tris=700, bind='head', dens=1.5, it=2, **kw):
        m = s.f.mesh(it=it); q = m.at['mat']; m.at['mat'] = np.array([mats.get(i, list(mats.values())[0]) for i in range(int(q.max()) + 1)])[q]; m.set(edge=1.); return Part(name, m, bind, tris=tris, dens=dens, **kw)
def helm_sallet(b, steel, trim, dark, brow=1., visor=True, tail=1., grow=1.):
    "human foot soldier: pointed skull with keel, hinged visor with eye slit and breaths, short neck guard"
    h = Helm(b); g = grow; f = h.f
    # skull + neck guard as one shell
    h.ell((0, .03, .60), (.405 * g, .475 * g, .50 * g), mat=1); h.mus([(0, -.36, .84), (0, -.10, 1.075 * g), (0, .25, 1.02 * g), (0, .47, .68)], [.018, .030, .030, .016], k=.05, mat=1)
    h.ell((0, .10, .36), (.415 * g, .46 * g, .42), k=.10, mat=1); h.mus([(.36, .16, .22), (.24, .47, .13), (0, .60, .09), (-.24, .47, .13), (-.36, .16, .22)], [.03, .042 * tail, .05 * tail, .042 * tail, .03], k=.16, mat=1)
    f.op(lambda P: -((P - h.p(0, 0, .10).astype(np.float32)) @ unit(A(0, .12, 1)).astype(np.float32)), f.lo, f.lo + f.n * f.h, k=.002, mode='int', mir=False)
    if visor:
        f2 = f.like(); v = Helm.__new__(Helm); v.b, v.u, v.f = b, h.u, f2
        v.ell((0, -.02, .46), (.445 * g, .50 * g, .43), mat=2); v.mus([(0, -.50, .66), (0, -.60, .45), (0, -.50, .10)], [.03, .055, .03], k=.14, mat=2); v.mus([(.40, -.12, .60), (.24, -.44, .605), (0, -.575, .615), (-.24, -.44, .605), (-.40, -.12, .60)], [.02, .026, .03, .026, .02], k=.035, mat=2)
        v.cut((0, .02, .5), Y); v.cut((0, 0, .70), unit(A(0, .18, 1))); v.cut((0, 0, .045), unit(A(0, .25, -1)))
        f.merge(f2)
    for sx in (1, -1): h.mus([(sx * .405, .0, .60), (sx * .475, .0, .60)], [.062, .050], k=.004, mat=3)
    p = h.part({0: steel, 1: steel, 2: steel, 3: trim or steel, 4: dark}, tris=760); u = h.u
    if visor:
        c0 = h.p(0, 0, .535); p.region(lambda P: ((np.abs(P[:, 2] - c0[2] - .10 * np.abs(P[:, 0] - c0[0])) < .026 * u) & (P[:, 1] < c0[1] - .12 * u) & (np.abs(P[:, 0] - c0[0]) > .020 * u)).astype(float), dark, h=-.004)
        q = np.array([h.p(sx * (.10 + .075 * i), -.62, .33 - .075 * j + .02 * i) for sx in (1, -1) for i in range(4) for j in range(3) if not (i == 3 and j == 2)]); d = f.rays(q * [1, 0, 1] + [0, h.p(0, 0, 0)[1], 0], np.tile(FRONT, (len(q), 1)), 0, .3); q[:, 1] = h.p(0, 0, 0)[1] - d; p.dots(q, .0052, -.003, dark)
        ring = lambda z, k: np.array([h.p(0, .0, z) + f.rays(h.p(0, .0, z)[None], unit(A(np.sin(t), -np.cos(t), k * np.cos(t)))[None], 0, .4)[0] * unit(A(np.sin(t), -np.cos(t), k * np.cos(t))) for t in np.linspace(-np.pi, np.pi, 70)])
        p.line(ring(.655, .05), .011, .0025, trim); p.dots(ring(.735, .05)[4::6], .0045, .003, trim)
    return p
# ---------------------------------------------------------------- shields.  Local: x right, y up, z = front; returned at the hand
def shield_place(b, S='L', out=None, up=None, at=None, push=None):
    "frame (R, t) of a shield strapped to the forearm: columns x, y, z(front)"
    push = .045 + .05 * max(b.p['arm'] - 1.1, 0) if push is None else push; J = b.J; e, w = J['elbow.' + S], J['wrist.' + S]; n = unit(np.asarray(out if out is not None else (side(S) * .92, -.38, .10), float)); fd = unit(w - e); n = unit(n - fd * (n @ fd)); u = np.asarray(up if up is not None else Z, float); u = unit(u - n * (u @ n)); c = e + (w - e) * .62 if at is None else np.asarray(at, float); r = b.f.rays(c[None], n[None], 0, .4, first=True)[0]; return np.stack([np.cross(u, n), u, n], 1), c + n * (r + push)
def shield_kite(b, S, face, rim, wood_, strap_, emblem=None, emblem_mat=None, h=.86, w=.50, bulge=.075, bind=None, boss=None, name='shield', esize=.46, line=None, dens=1.15, **place):
    H = b.H / 1.8; h *= H; w *= H; P = smooth_poly([(0, h * .47), (w * .30, h * .455), (w * .5, h * .40), (w * .497, h * .16), (w * .42, -h * .12), (w * .25, -h * .37), (0, -h * .53), (-w * .25, -h * .37), (-w * .42, -h * .12), (-w * .497, h * .16), (-w * .5, h * .40), (-w * .30, h * .455)], 5, (2, 6, 10)); warp = lambda q: np.c_[q[:, 0], q[:, 1], q[:, 2] - bulge * H * ((q[:, 0] / (w * .5)) ** 2) * 1.0 - .035 * H * (q[:, 1] / (h * .5)) ** 2 + .012 * H * np.exp(-(q[:, 0] / (.03 * H)) ** 2)]
    p = slab(P, bind or 'fore.' + S, name, thick=.022 * H, bevel=.010, edge=.0065, warp=warp, mat=face, back=wood_, share=False, lo_step=.085 * H, lo_inner=.12 * H, dens=dens, held=True); R, t = shield_place(b, S, **place); z = np.stack
    p.trim(.024 * H, .0035, rim); m = p.hi; front = m.at['side'] < .5
    if emblem is not None: p.emblem(emblem, (0, h * .035, 0), X, Y, esize * w * 1.02, h=.0028, mat=emblem_mat, n=Z, depth=.3)
    B = _resample(P, .052 * H); n = np.roll(B, -1, 0) - np.roll(B, 1, 0); n = unit(np.c_[-n[:, 1], n[:, 0]]); B = B + n * .0125 * H * (1 if _polysd(P, B + n * .01).mean() > 0 else -1); q = warp(np.c_[B, np.full(len(B), .011 * H)]); p.dots(q, .0052 * H, .0035, line or rim); p.xf(R, t); out = [p]
    a = [(-.02, .13 * h, 0), (.0, .13 * h, .0)]; bar_ = lambda y: slab(smooth_poly([(-w * .30, -.017), (w * .30, -.017), (w * .30, .017), (-w * .30, .017)], 2, (0, 1, 2, 3)), bind or 'fore.' + S, f'grip{y:.2f}', thick=.008, bevel=.003, edge=.003, mat=strap_, held=True, lo_step=.12, lo_inner=1, warp=lambda q: np.c_[q[:, 0], q[:, 1] + y, q[:, 2] - .030 * H - .02 * np.cos(q[:, 0] / w * 4)]).xf(R, t)
    return out + [bar_(.10 * h), bar_(-.07 * h)]
def shield_round(b, S, wood_, iron, strap_, emblem=None, emblem_mat=None, r=.33, bulge=.055, bind=None, boss=True, name='shield', esize=.68, planks=.075, seed=3, crook=.012, spikes=0, dens=1.15, **place):
    "heavy round plank shield with iron rim, rivets, optional boss; slightly crooked"
    H = b.H / 1.8; r *= H; g = np.random.default_rng(seed); k = g.normal(size=5); a = np.linspace(0, 2 * np.pi, 28, endpoint=False); rr = r * (1 + crook * (k[0] * np.sin(2 * a + k[1]) + .7 * np.sin(5 * a + k[2]) + .5 * np.sin(9 * a + k[3]))); P = smooth_poly(np.c_[rr * np.cos(a), rr * np.sin(a)], 3); warp = lambda q: np.c_[q[:, 0], q[:, 1], q[:, 2] - bulge * H * (q[:, 0] ** 2 + q[:, 1] ** 2) / r ** 2]
    p = slab(P, bind or 'fore.' + S, name, thick=.028 * H, bevel=.008, edge=.011, warp=warp, mat=wood_, share=False, lo_step=.125 * H, lo_inner=.17 * H, dens=dens, held=True); p.trim(.036 * H, .006, iron); B = _resample(P, .085 * H); B = B * (1 - .018 * H / r); p.dots(warp(np.c_[B, np.full(len(B), .0165 * H)]), .0085 * H, .006, iron)
    if emblem is not None: p.emblem(emblem, (0, 0, 0), X, Y, esize * r, h=.0006, mat=emblem_mat, n=Z, depth=.3, wear=.55)
    R, t = shield_place(b, S, **place); p.xf(R, t); out = [p]
    if boss: S_ = dome((0, 0, .008), np.eye(3), (.062 * H, .062 * H, .048 * H), ((0, 360), (4, 92)), lambda u, v: .010 * sstep(.82, 1, v)); q = plate(S_, bind or 'fore.' + S, name + '_boss', nu=10, nv=3, closed=True, thick=.005, mat=iron, held=True, out=Z); q.xf(R, t); out.append(q)
    out.append(slab(smooth_poly([(-r * .6, -.02), (r * .6, -.02), (r * .6, .02), (-r * .6, .02)], 2, (0, 1, 2, 3)), bind or 'fore.' + S, 'grip', thick=.010, bevel=.003, edge=.003, mat=strap_, held=True, lo_step=.16, lo_inner=1, warp=lambda q: np.c_[q[:, 0], q[:, 1], q[:, 2] - .036 * H - .02 * np.cos(q[:, 0] / r * 2)]).xf(R, t)); return out
# ---------------------------------------------------------------- weapons.  Built along +Z with the grip centre at the origin, edge toward +X, then placed in the hand
def in_hand(b, S, parts, tilt=0., roll=0., flip=False, slide=0.):
    "puts weapon parts (built along +Z, cutting edge +X) into the closed hand; tilt degrees raises the tip, roll turns the edge"
    c, d, p, g = b.hand_frame(S); z = g if not flip else -g; F = np.stack([d, np.cross(z, d), z], 1); R = F @ rot(Y, -tilt) @ rot(Z, roll); return [q.xf(R, c + z * slide) if q is not None else q for q in parts]
def sword(b, S, steel, guard, grip, L=.74, w=.030, tilt=0., pommel=None, curve=0., prof=None, dens=1.4, fuller=.34):
    H = b.H / 1.8; k = dict(bind='prop.' + S, held=True); L *= H; w *= H; g0 = .062 * H * b.p['hand']; bl = blade(L, prof or [w, w * .93, w * .84, w * .72], name='blade', thick=.013 * H, mat=steel, tip=.13 * H, n=7, curve=curve, dens=dens, fuller=fuller, **k).xf(t=(0, 0, g0)); gr = bar([(0, 0, -g0), (0, 0, 0), (0, 0, g0)], np.array([.0145, .0165, .0150]) * H, name='grip', n=6, k=1, mat=grip, flat=1.2, up=Y, **k); [gr.line([(np.cos(t) * .02 * H, np.sin(t) * .018 * H, -g0 + (t / 6.283 + i) * g0 * 2 / 9) for t in np.linspace(0, 6.283, 14)], .003, -.0014) for i in range(9)]
    gd = bar([(-.092 * H, 0, g0 + .012 * H), (-.045 * H, 0, g0 - .002), (0, 0, g0 - .004), (.045 * H, 0, g0 - .002), (.092 * H, 0, g0 + .012 * H)], np.array([.0125, .0085, .0125, .0085, .0125]) * H, name='guard', n=6, k=4, mat=guard, flat=1.0, up=Y, **k); pm = bar([(0, 0, -g0 - .030 * H), (0, 0, -g0 - .014 * H), (0, 0, -g0 + .002)], np.array([.012, .022, .012]) * H, name='pommel', n=7, k=2, mat=pommel or guard, flat=1.0, up=Y, **k); return in_hand(b, S, [bl, gr, gd, pm], tilt)
def haft(L0, L1, r, mat, bind, name='haft', bend=0., n=7, k=4, wrap_mat=None, wrap=(-.07, .07), knots=0., **kw):
    "wooden shaft from -L0 to L1 with an optional leather wrapping at the grip"
    z = np.linspace(-L0, L1, 7); g = np.random.default_rng(5); P = np.c_[bend * np.sin((z + L0) / (L0 + L1) * np.pi) + knots * g.normal(size=7), knots * g.normal(size=7), z]; rr = r * (1 + 4 * knots * g.normal(size=7)); h = bar(P, rr, bind, name, n=n, k=k, mat=mat, held=True, **kw); out = [h]
    if wrap_mat: 
        C = catmull(P, 60); m = (C[:, 2] > wrap[0]) & (C[:, 2] < wrap[1]); q = C[m][::max(1, m.sum() // 6)]; w = bar(q, np.full(len(q), r * 1.18), bind, name + '_wrap', n=n, k=2, mat=wrap_mat, held=True, cap=True); [w.line([(np.interp(zz, C[:, 2], C[:, 0]) + np.cos(t) * r * 1.2, np.interp(zz, C[:, 2], C[:, 1]) + np.sin(t) * r * 1.2, zz + (t / 6.283) * .014) for t in np.linspace(0, 6.283, 14)], .0035, -.0016) for zz in np.arange(wrap[0] + .006, wrap[1] - .012, .014)]; out.append(w)
    return out
AXES = {  # outlines: x = cutting side, y = along the haft (0 = middle of the head), metres for a 1.8 m figure
 'bearded': ([(-.028, .042), (.045, .046), (.120, .088), (.176, .110), (.206, .060), (.214, -.010), (.196, -.090), (.150, -.176), (.118, -.150), (.098, -.092), (.055, -.052), (-.028, -.042)], (0, 3, 7, 11)),
 'broad': ([(-.03, .05), (.05, .052), (.12, .10), (.17, .165), (.215, .09), (.225, 0), (.215, -.09), (.17, -.165), (.12, -.10), (.05, -.052), (-.03, -.05)], (0, 3, 7, 10)),
 'throwing': ([(-.022, .030), (.04, .030), (.09, .062), (.128, .075), (.142, .01), (.130, -.060), (.10, -.105), (.075, -.050), (.04, -.030), (-.022, -.030)], (0, 3, 6, 9)),
}
def notch(P, spots, r=.012):
    "chips the outline: spots = [(index fraction 0..1, depth)]"
    P = _resample(P, .006); n = len(P); T = np.roll(P, -2, 0) - np.roll(P, 2, 0); N = unit(np.c_[-T[:, 1], T[:, 0]]); N = N * (1 if _polysd(P, P + N * .003).mean() > 0 else -1)
    for f, d in spots: i = np.arange(n) - f * n; i = np.minimum(np.abs(i), n - np.abs(i)) * .006; P = P + N * (d * np.clip(1 - i / r, 0, 1))[:, None]
    return P
def axe(b, S, steel, wood_, wrap_=None, kind='bearded', L=(.17, .40), size=1., r=.0165, tilt=0., spots=((.34, .012), (.44, .02), (.52, .010)), double=False, back='hammer', bind=None, roll=0., slide=0., band=None, spike_mat=None, bend=.012, dens=1.3):
    H = b.H / 1.8; bd = bind or 'prop.' + S; P, sharp = AXES[kind] if isinstance(kind, str) else kind; P = smooth_poly(np.array(P) * size * H, 5, sharp); P = notch(P, spots, .014 * size) if spots else P; zh = L[1] * H - .055 * size * H; prof = lambda d: .0012 + (.024 * size * H - .0012) * np.clip(d / (.085 * size * H), 0, 1) ** .72
    # thickness also grows toward the socket
    warp = lambda q: np.c_[q[:, 0], -q[:, 2] * (1 - .55 * np.clip(q[:, 0] / (.2 * size * H), 0, 1)), q[:, 1] + zh]; parts = haft(L[0] * H, L[1] * H, r * H, wood_, bd, bend=0., wrap_mat=wrap_); hd = slab(P, bd, 'axehead', prof=prof, bevel=.028 * size * H, warp=warp, mat=steel, held=True, lo_step=.055 * size * H, lo_inner=.09 * size * H, dens=dens, simp=.004); parts.append(hd)
    x0 = .16 * size * H; hd.line([(x0 * .55, y_, zh + z_) for y_ in (0,) for z_ in np.linspace(-.05, .06, 12) * size * H], .004, -.0015)
    if back == 'hammer': parts.append(slab(smooth_poly(np.array([(-.075, .030), (-.02, .036), (.02, .040), (.02, -.040), (-.02, -.036), (-.075, -.030)]) * size * H, 2, range(6)), bd, 'poll', thick=.046 * size * H, bevel=.006, edge=.017 * size * H, warp=warp_y(zh), mat=steel, held=True, lo_step=.2, lo_inner=1))
    elif back == 'spike': parts.append(bar([(-.0 * H, 0, zh), (-.06 * size * H, 0, zh + .004), (-.14 * size * H, 0, zh - .03 * size * H)], np.array([.024, .017, .001]) * size * H, bd, 'backspike', n=5, k=2, mat=spike_mat or steel, held=True))
    if double: q = slab(P * [-1, 1], bd, 'axehead2', prof=prof, bevel=.028 * size * H, warp=lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1] + zh], mat=steel, held=True, lo_step=.055 * size * H, lo_inner=.09 * size * H, dens=dens, simp=.004); parts.append(q)
    if spike_mat: parts.append(bar([(0, 0, L[1] * H - .02), (0, 0, L[1] * H + .03 * H), (0, 0, L[1] * H + .085 * size * H)], np.array([.021, .017, .001]) * H, bd, 'topspike', n=6, k=2, mat=spike_mat, held=True))
    return in_hand(b, S, parts, tilt, roll, slide=slide)
def warp_y(z): return lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1] + z]
# ---------------------------------------------------------------- bones, skulls, hair
def skull(c, n, up, size, bind, bone, dark, kind='human', tris=170, name='skull', **kw):
    "small skull ornament facing n.  kind human|orc (tusks)|beast (long snout, horns)"
    n = unit(n); up = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); R = np.stack([np.cross(up, n) * 1., up, n], 1); f = Field([-.9] * 3, [.9, 1.0, 1.1], .032); f.mir = True; k = dict(mat=1); M_ = dict(mir=False)
    if kind == 'beast':
        f.ell((0, .30, .10), (.36, .34, .30), k=.1, **k, **M_); f.muscle([(0, .20, .25), (0, -.25, .42), (0, -.72, .36)], [.27, .20, .15], k=.12, **k, **M_); f.ell((.20, .16, .38), (.11, .10, .16), mode='sub', k=.04, mat=2); f.ell((.06, -.62, .52), (.04, .10, .08), mode='sub', k=.02, mat=2); f.muscle([(.26, .42, .12), (.62, .60, .15), (.80, .92, .30)], [.10, .075, .01], k=.03, **k); f.muscle([(.13, -.55, .32), (.24, -.80, .42), (.22, -.98, .62)], [.055, .045, .01], k=.02, **k)
    else:
        f.ell((0, .26, .02), (.44, .46, .46), k=.1, **k, **M_); f.ell((0, -.18, .16), (.30, .26, .28), k=.12, **k, **M_); f.ell((.17, .06, .46), (.135, .125, .20), rot(Z, -12), mode='sub', k=.04, mat=2); f.muscle([(.02, .24, .47), (.18, .24, .46), (.34, .14, .30)], [.05, .06, .04], k=.05, **k); f.ell((.27, -.08, .30), (.11, .07, .12), k=.05, **k); f.muscle([(0, -.02, .5), (0.03, -.13, .46)], [.05, .06], mode='sub', k=.02, mat=2)
        for i in range(4): f.ell((.045 + .075 * i, -.36 + .02 * i, .36 - .05 * i), (.036, .085, .045), k=.012, **k)
        if kind == 'orc': f.muscle([(.22, -.34, .30), (.32, -.40, .46), (.33, -.12, .56)], [.075, .06, .01], k=.03, **k)
    m = f.mesh(it=2).xf(scale=size, R=R, t=np.asarray(c, float)); m.at['mat'] = np.where(m.at['mat'] == 2, dark, bone); return Part(name, m, bind, tris=tris, dens=1.35, **kw)
def hair_cap(b, mat, front=.74, sides=.50, back=.18, thick=.030, spikyness=.02, tris=220, seed=0, bind='head', name='hair'):
    "short hair following the skull; hairline heights in head units"
    u = b.hs; c = b.h(0, 0, .6); q = b.FACES.get({'ogre': 'orc'}.get(b.race, b.race), b.FACES['human'])['skull']; f = Field(c - .55 * u, c + .55 * u, .0036 * b.H / 1.8); t = thick; z0 = b.h(0, 0, 0)
    f.ell(b.h(0, .03, .645 - .02 * (b.race in ('orc', 'ogre'))), A(.312 * q + t, .385 + t, .350 * q + t) * u, mat=1); f.ell(b.h(0, -.27, .66), A(.20 + t, .115 + t, .10 + t) * u, k=.10 * u, mat=1); f.ell(b.h(0, .16, .40), A(.24 + t, .22 + t, .30) * u, k=.10 * u, mat=1)
    def line(P):
        d = (P - z0) / u; a = np.arctan2(np.abs(d[..., 0]), -(d[..., 1] - .03)); h = np.interp(a, [0, .5, 1.0, 1.35, 1.75, 2.2, 3.15], [front, front + .02, front - .05, sides, sides + .06, back + .1, back]); return (h - d[..., 2] + spikyness * noise(P, .012, seed)) * u * .8
    f.op(line, f.lo, f.lo + f.n * f.h, k=.012 * u, mode='int'); m = f.mesh(it=2); d = m.V - z0; m.set(uv=np.stack([np.arctan2(d[:, 0], -d[:, 1]) * .30 * u, -np.arctan2(d[:, 2] - .55 * u, np.hypot(d[:, 0], d[:, 1])) * .4 * u], 1), mat=mat); return Part(name, m, bind, tris=tris, dens=1.4)
def braid(P, r, bind, mat, tie=None, n=None, name='braid', tris=260, h=None):
    "plaited hair along a curve (three strand look); r = radius table"
    C = catmull(P, 60); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); rm = np.max(r); n = n or int(L / (rm * 1.05)); C = catmull(P, n + 1); R = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)); f = Field(C.min(0) - rm * 2.2, C.max(0) + rm * 2.2, h or max(rm * .14, .0022)); T = unit(np.gradient(C, axis=0)); s_ = unit(np.cross(T[0], Y if abs(T[0] @ Y) < .8 else X))
    for i in range(n):
        s_ = unit(s_ - T[i] * (s_ @ T[i])); q = np.cross(T[i], s_); sg = 1 if i % 2 else -1; a = unit(T[i] * .82 + s_ * sg * .75); f.ell(C[i] + s_ * sg * R[i] * .38, (R[i] * .60, R[i] * .62, R[i] * 1.15), frame(a, q), k=R[i] * .06, mat=1)
    if tie: f.torus(C[-2], T[-2], R[-2] * .85, R[-2] * .35, k=.001, mat=2); f.torus(C[-2] + T[-2] * R[-2] * .6, T[-2], R[-2] * .8, R[-2] * .3, k=.001, mat=2)
    f.muscle([C[-1], C[-1] + T[-1] * rm * 1.2, C[-1] + T[-1] * rm * 2.4], [R[-1] * .8, R[-1] * .95, R[-1] * .1], k=.002, mat=1); m = f.mesh(it=1); d = cKD(C, m.V); m.set(uv=np.stack([(m.V @ s_), d * L / n], 1)); m.at['mat'] = np.where(m.at['mat'] == 2, tie or mat, mat); return Part(name, m, bind, tris=tris, dens=1.2)
def cKD(C, V): from scipy.spatial import cKDTree; return cKDTree(C).query(V)[1].astype(float)
def lock(P, r, bind, mat, name='lock', flat=2.2, n=5, k=4, up=Y, **kw): "one strand of loose hair or a beard tuft"; return bar(P, r, bind, name, n=n, k=k, flat=flat, up=up, mat=mat, **kw)
def beard(b, mat, L=.42, w=.20, n=9, bind='head', seed=1, forked=False, name='beard'):
    "beard of tapering locks from the jaw line.  L length, w half width in head units"
    g = np.random.default_rng(seed); u = b.hs; out = []
    for row, (y, z, k, l) in enumerate(((-.30, .10, n, 1.), (-.37, .13, n - 2, .85), (-.40, .16, max(n - 4, 3), .62))):
        for i in range(k):
            x = -1 + 2 * i / (k - 1); X_ = x * w * (1.15 - .12 * row); yy = y + .20 * x * x; zz = z + .13 * x * x; ln = L * l * (1 - .45 * x * x) * g.uniform(.85, 1.1); tw = (.3 if not forked else -.35) * X_; P = [b.h(X_, yy, zz), b.h(X_ * .98, yy - .05, zz - ln * .35), b.h(X_ - tw * .7, yy - .03, zz - ln * .75), b.h(X_ - tw, yy + .02, zz - ln)]; out.append(lock(P, np.array([.050, .058, .040, .004]) * u, bind, mat, f'{name}{row}{i}', flat=1.5, n=5, k=3, up=FRONT))
    for sx in (1, -1): out.append(lock([b.h(.015 * sx, -.455, .262), b.h(.075 * sx, -.435, .245), b.h(.135 * sx, -.36, .17), b.h(.15 * sx, -.34, .06)], np.array([.022, .032, .026, .004]) * u, bind, mat, f'{name}m{sx}', flat=1.3, n=5, k=3, up=FRONT))
    return out
def fur_trim(P, N, L, mat, bind, w=.05, n=None, rows=2, name='fur', seed=0, droop=.5, down=-Z):
    "row of pointed fur tufts along points P with outward normals N"
    C = catmull(P, 80); Nn = unit(catmull(N, 80)); g = np.random.default_rng(seed); ln = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); n = n or max(4, int(ln / (w * .62))); H = []; Lo = []
    for r in range(rows):
        for i in range(n):
            j = int(np.clip((i + .5 * (r % 2) + g.uniform(-.2, .2)) / n * 79, 0, 79)); d = unit(Nn[j] * (1 - droop) + np.asarray(down) * droop * (1 + .3 * r) + g.normal(size=3) * .16); p = C[j] + np.asarray(down) * r * L * .22; q = L * g.uniform(.8, 1.2); t = bar([p - d * q * .15, p + d * q * .3, p + d * q * .7 + np.asarray(down) * q * .10, p + d * q + np.asarray(down) * q * .25], np.array([.30, .36, .22, .01]) * w, bind, 'x', n=4, k=2, flat=1.7, up=Nn[j], hi_n=10, mat=mat, cap=False); H.append(t.hi); Lo.append(t.lo)
    for k, m in enumerate(Lo): m.UV = m.UV + [k * 1., 0]
    return Part(name, join(H), bind, lo=join(Lo), dens=.8)
