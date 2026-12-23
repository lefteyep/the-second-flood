"""kit.arms: more weapons, helmets, ornaments and machine parts.  Same rules as kit.armor: sizes in metres for a 1.8 m figure, scaled with the body.
Weapons are built along +Z (grip centre at 0, cutting edge +X) and put into the hand with armor.in_hand."""
import numpy as np
from .core import *
from .sdf import Field
from .part import Part
from .hard import *
from .hard import _resample
from . import armor as ar, cloth as cl
from .armor import in_hand, haft, notch, warp_y, Helm, side, AXES

def _k(b, S, bind): return dict(bind=bind or 'prop.' + S, held=True), b.H / 1.8
def lathe(prof, bind, name='lathe', n=12, axis=Z, c=(0, 0, 0), mat=1, hi_n=48, dens=1., held=False, cap=True, **kw):
    "turned body: prof = [(radius, height along axis)...] from bottom to top (barrels, hubs, drums, cups, columns)"
    pr = np.asarray(prof, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; R = frame(axis, X if abs(unit(axis)[0]) < .9 else Y)
    def build(pr, n, m_):
        a = np.arange(n) / n * 2 * np.pi; V = np.stack([np.outer(np.cos(a), pr[:, 0]), np.outer(np.sin(a), pr[:, 0]), np.tile(pr[:, 1], (n, 1))], -1).reshape(-1, 3); k = len(pr); F = grid_faces(n, k, True); return V, F, k
    d = np.linspace(0, L[-1], max(int(L[-1] / .006), len(pr) * 3)); hp = np.stack([np.interp(d, L, pr[:, i]) for i in (0, 1)], 1); V, F, k = build(hp, hi_n, 0); vol = lambda V, F: np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum(); 
    if vol(V, F) < 0: F = F[:, ::-1].copy()
    a = np.repeat(np.arange(hi_n), k) / hi_n; w = 2 * np.pi * pr[:, 0].max(); hi = Mesh(V, F, uv=np.stack([a * w, np.tile(d, hi_n)], 1), t=np.tile(d / L[-1], hi_n), mat=np.full(len(V), mat)); V2, F2, k2 = build(pr, n, 0)
    if vol(V2, F2) < 0: F2 = F2[:, ::-1].copy()
    lo = Mesh(V2, F2); uv = np.stack([np.repeat(np.arange(n), k2) / n * w, np.tile(L, n)], 1)[F2]; x = uv[..., 0]; wr = (x.max(1) - x.min(1)) > w * .5; x[wr] = np.where(x[wr] < w * .5, x[wr] + w, x[wr]); lo.UV = uv; lo.chart = np.zeros(len(F2), int); ok = lo.area() > 1e-10; lo.F = lo.F[ok]; lo.UV = lo.UV[ok]; lo.chart = lo.chart[ok]; return Part(name, hi, bind, lo=lo, dens=dens, held=held, **kw).xf(R, np.asarray(c, float))
def torus(c, axis, R, r, bind, name='ring', mat=1, n=14, k=5, **kw):
    a = np.linspace(0, 2 * np.pi, 25); F = frame(axis, X if abs(unit(axis)[0]) < .9 else Y); return bar(np.asarray(c, float) + R * (np.cos(a)[:, None] * F[:, 0] + np.sin(a)[:, None] * F[:, 1]), [r], bind, name, n=k, k=n, up=axis, mat=mat, cap=False, **kw)

# ================================================================== weapons
def spearhead(z, L, w, k, mat, name='spearhead', thick=.018, barbs=0.):
    P = [(0, L), (w * .55, L * .55), (w, L * .26), (w * .42, L * .05), (w * .34, -L * .06), (-w * .34, -L * .06), (-w * .42, L * .05), (-w, L * .26), (-w * .55, L * .55)]
    if barbs: P[2:4] = [(w * 1.0, L * .22), (w * 1.25, L * .02 - barbs), (w * .42, L * .10)]; P[-3:-1] = [(-w * .42, L * .10), (-w * 1.25, L * .02 - barbs), (-w * 1.0, L * .22)]
    return slab(P, name=name, thick=thick, bevel=w * .8, edge=.0006, warp=warp_y(z), mat=mat, lo_step=L, lo_inner=1., simp=.0008, dens=1.3, **k)
def spear(b, S, steel, wood_, wrap_=None, L=(.80, 1.10), head=.32, w=.054, r=.0145, trim=None, barbs=0., butt=True, tilt=0., bind=None, pennon=None, extra=()):
    "spear / lance.  pennon=(cloth material, length, chain name or bind) hangs a swallow-tailed flag below the head"
    k, H = _k(b, S, bind); ps = haft(L[0] * H, L[1] * H, r * H, wood_, k['bind'], wrap_mat=wrap_); ps.append(spearhead(L[1] * H, head * H, w * H, k, steel, barbs=barbs * H)); ps.append(bar([(0, 0, L[1] * H - .07 * H), (0, 0, L[1] * H - .01), (0, 0, L[1] * H + .05 * H)], np.array([1.35, 1.75, .9]) * r * H, name='socket', n=6, k=2, mat=trim or steel, **k))
    if butt: ps.append(bar([(0, 0, -L[0] * H - .07 * H), (0, 0, -L[0] * H), (0, 0, -L[0] * H + .06 * H)], np.array([.15, 1.4, 1.35]) * r * H, name='butt', n=6, k=2, mat=trim or steel, **k))
    if pennon: ps.append(flag((0, 0, L[1] * H - .10 * H), X, pennon[1] * H, .20 * H, pennon[2] if len(pennon) > 2 else k['bind'], pennon[0], held=True))
    return in_hand(b, S, ps + list(extra), tilt)
def flag(top, out, L, h, bind, mat, name='flag', tail=.35, nu=6, nv=2, down=-Z, depth=.02, seed=0, held=False, **kw):
    "swallow-tailed banner: attached along a vertical line at `top` (upper corner), flies along `out`"
    out = unit(out); n = unit(np.cross(out, down)); top = np.asarray(top, float)
    def S(u, v): x = u * L * (1 - tail * (1 - np.abs(2 * v - 1)) * sstep(.45, 1, u)); y = h * v * (1 - .18 * u) + .06 * L * u * u; return top + out * x[..., None] + np.asarray(down) * y[..., None] + n * (depth * np.sin(u * 9 + seed + v) * u ** .7)[..., None]
    return plate(S, bind, name, nu=nu, nv=nv * 2, thick=.004, bevel=.0015, lip=.003, mat=mat, double=True, out=n, held=held, **kw)
def halberd(b, S, steel, wood_, wrap_=None, trim=None, L=(.62, 1.28), size=1.35, r=.0150, tilt=0., bind=None, blade_out=None, glow_mat=None, spike=True, top=True, runes=None):
    "halberd: axe blade, back spike, thrusting point.  blade_out = own outline (see armor.AXES); runes = Emblem stamped with glow_mat on the blade"
    k, H = _k(b, S, bind); s = size * H; zh = L[1] * H - .06 * s; ps = haft(L[0] * H, L[1] * H, r * H, wood_, k['bind'], wrap_mat=wrap_); P, sh = blade_out or ([(-.024, .070), (.040, .062), (.110, .100), (.150, .150), (.172, .06), (.176, -.02), (.160, -.10), (.128, -.150), (.105, -.088), (.040, -.062), (-.024, -.070)], (0, 3, 7, 10)); P = smooth_poly(np.array(P) * s, 5, sh)
    hd = slab(P, name='axehead', prof=lambda d: .0010 + (.020 * s - .001) * np.clip(d / (.07 * s), 0, 1) ** .75, bevel=.026 * s, warp=lambda q: np.c_[q[:, 0], -q[:, 2] * (1 - .5 * np.clip(q[:, 0] / (.18 * s), 0, 1)), q[:, 1] + zh], mat=steel, lo_step=.055 * s, lo_inner=.09 * s, simp=.004, dens=1.35, **k); ps.append(hd)
    if runes: hd.emblem(runes, (.10 * s, 0, zh - .02 * s), Z, X, .075 * s, h=-.0012, mat=glow_mat, n=Y, depth=.1)
    if spike: ps.append(slab(smooth_poly(np.array([(.01, .040), (-.05, .030), (-.135, -.020), (-.055, -.022), (.01, -.040)]) * s, 4, (0, 2, 4)), name='beak', thick=.026 * s, bevel=.022 * s, edge=.002, warp=warp_y(zh), mat=steel, lo_step=.06 * s, lo_inner=1., simp=.003, **k))
    if top: ps.append(spearhead(L[1] * H - .01, .30 * s, .026 * s, k, steel, thick=.022 * s))
    for z in (zh + .075 * s, zh - .078 * s): ps.append(lathe([(r * H * 1.25, -.016 * s), (r * H * 1.9, -.006 * s), (r * H * 1.9, .006 * s), (r * H * 1.25, .016 * s)], k['bind'], 'collar', n=8, c=(0, 0, z), mat=trim or steel, held=True))
    ps.append(bar([(0, 0, -L[0] * H - .06 * H), (0, 0, -L[0] * H + .01), (0, 0, -L[0] * H + .07 * H)], np.array([.2, 1.45, 1.3]) * r * H, name='butt', n=6, k=2, mat=trim or steel, **k)); return in_hand(b, S, ps, tilt)
GLAIVE = ([(-.020, -.09), (.030, -.10), (.075, -.06), (.110, .06), (.120, .20), (.092, .36), (.030, .52), (.045, .36), (.036, .24), (-.006, .12), (-.022, .02)], (0, 6, 1))      # curved rune blade
def staff(b, S, wood_, trim, gem=None, wrap_=None, L=(.70, .92), r=.0155, head='claw', size=1.35, tilt=0., bind=None, knots=.004):
    "mage staff.  head: claw (prongs around a crystal) | ring (gem in a ring, priest) | skull (use armor.skull on top) | crook"
    k, H = _k(b, S, bind); s = size * H; ps = haft(L[0] * H, L[1] * H, r * H, wood_, k['bind'], wrap_mat=wrap_, knots=knots); zt = L[1] * H; ps.append(lathe([(r * H * 1.1, -.03 * s), (r * H * 1.8, -.015 * s), (r * H * 1.5, .0), (r * H * 2.1, .02 * s), (r * H * 1.3, .035 * s)], k['bind'], 'collar', n=8, c=(0, 0, zt), mat=trim, held=True)); ps.append(lathe([(r * H * .4, -.035 * s), (r * H * 1.45, -.01 * s), (r * H * 1.35, .05 * s)], k['bind'], 'ferrule', n=7, c=(0, 0, -L[0] * H), mat=trim, held=True))
    if head == 'claw':
        for a in np.arange(4) * np.pi / 2 + .4: d = A(np.cos(a), np.sin(a), 0); ps.append(bar([d * .012 * s + Z * (zt + .01 * s), d * .070 * s + Z * (zt + .06 * s), d * .078 * s + Z * (zt + .14 * s), d * .028 * s + Z * (zt + .215 * s)], np.array([.013, .013, .010, .001]) * s, name='claw', n=5, k=3, mat=trim, **k))
        if gem: ps.append(crystal((0, 0, zt + .105 * s), Z, .085 * s, .036 * s, gem, **k))
    elif head == 'ring':
        ps.append(torus((0, 0, zt + .125 * s), Y, .092 * s, .0125 * s, mat=trim, **k)); [ps.append(spike(A(np.cos(a), 0, np.sin(a)) * .100 * s + Z * (zt + .125 * s), A(np.cos(a), 0, np.sin(a)), .055 * s, .012 * s, name='ray', mat=trim, n=5, k=1, held=True, bind=k['bind'])) for a in np.radians((10, 50, 90, 130, 170))]
        if gem: ps.append(crystal((0, 0, zt + .125 * s), Y, .040 * s, .044 * s, gem, n=8, **k))
    elif head == 'crook': t = np.linspace(-.4, 4.2, 9); ps.append(bar([(0, 0, zt)] + [(-.075 * s + np.cos(x) * .078 * s * (1 - .12 * x), 0, zt + .12 * s + np.sin(x) * .085 * s * (1 - .10 * x)) for x in t], np.linspace(1.1, .5, 10) * r * H * 1.1, name='crook', n=6, k=9, mat=wood_, **k)); gem and ps.append(crystal((-.07 * s, 0, zt + .125 * s), Z, .045 * s, .024 * s, gem, **k))
    return in_hand(b, S, ps, tilt)
def crystal(c, axis, L, r, mat, bind='head', name='crystal', n=6, **kw):
    "faceted double-ended crystal (use a glowing material)"
    R = frame(axis, X if abs(unit(axis)[0]) < .9 else Y); a = np.arange(n) / n * 2 * np.pi; g = np.random.default_rng(n); ring = lambda z, q: np.c_[np.cos(a) * r * q, np.sin(a) * r * q, np.full(n, z * L)]; V = np.r_[[[0, 0, -L]], ring(-.35, .86), ring(.45, 1.), [[r * .1, 0, L]]]; F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [f for i in range(n) for f in ((1 + i, 1 + (i + 1) % n, 1 + n + i), (1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i))] + [(1 + n + i, 1 + n + (i + 1) % n, 2 * n + 1) for i in range(n)]; V = np.asarray(V, float); F = np.array(F); f = V[F].reshape(-1, 3); m = Mesh(f @ R.T + c, np.arange(len(f)).reshape(-1, 3)); 
    if np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() < 0: m.F = m.F[:, ::-1].copy()
    hi = Mesh(m.V.copy(), m.F.copy()); 
    for _ in range(3): q = hi.V[hi.F]; mid = [(q[:, i] + q[:, (i + 1) % 3]) / 2 for i in range(3)]; T = np.stack([np.stack(t, 1) for t in ((q[:, 0], mid[0], mid[2]), (mid[0], q[:, 1], mid[1]), (mid[2], mid[1], q[:, 2]), (mid[0], mid[1], mid[2]))]).reshape(-1, 3); hi = Mesh(T, np.arange(len(T)).reshape(-1, 3))
    hi.set(mat=mat); return Part(name, hi, bind, lo=Mesh(m.V, m.F), dens=1.1, keep='all', **kw)
def club(b, S, wood_, iron, L=(.22, .95), size=1., spikes=14, tilt=0., bind=None, bands=2, wrap_=None):
    "ogre club: knotty trunk with iron bands and spikes"
    k, H = _k(b, S, bind); s = size * H; g = np.random.default_rng(3); z = np.linspace(-L[0], L[1], 8) * H; rr = np.array([.030, .024, .026, .036, .056, .078, .088, .062]) * s; P = np.c_[.012 * s * np.sin(z * 5), .010 * s * np.cos(z * 4), z]; ps = [bar(P, rr, name='club', n=9, k=8, mat=wood_, dens=1.1, **k)]
    if wrap_: ps.append(bar(P[:3], rr[:3] * 1.10, name='clubwrap', n=8, k=2, mat=wrap_, **k))
    for i in range(bands): zz = L[1] * H * (.62 + .24 * i); r = np.interp(zz, z, rr); ps.append(lathe([(r * 1.0, -.032 * s), (r * 1.13, -.026 * s), (r * 1.15, .026 * s), (r * 1.02, .032 * s)], k['bind'], 'band', n=9, c=(0, 0, zz), mat=iron, held=True))
    for i in range(spikes): a = i * 2.4; zz = L[1] * H * (.55 + .42 * (i + .5) / spikes); r = np.interp(zz, z, rr); d = A(np.cos(a), np.sin(a), .25); ps.append(spike(A(np.cos(a) * r, np.sin(a) * r, zz), d, .068 * s, .0165 * s, name='spike', mat=iron, n=5, k=1, held=True, bind=k['bind']))
    return in_hand(b, S, ps, tilt)
def hammer(b, S, steel, wood_, trim=None, wrap_=None, L=(.25, .62), size=1.2, tilt=0., bind=None, spike_=True):
    "war hammer with a fluted head"
    k, H = _k(b, S, bind); s = size * H; ps = haft(L[0] * H, L[1] * H, .0165 * H, wood_, k['bind'], wrap_mat=wrap_); zh = L[1] * H - .035 * s; ps.append(slab(np.array([(-.035, -.040), (.030, -.036), (.045, -.055), (.115, -.062), (.115, .062), (.045, .055), (.030, .036), (-.035, .040)]) * s, name='hammerhead', thick=.10 * s, bevel=.014 * s, edge=.036 * s, warp=warp_y(zh), mat=steel, lo_step=.2, lo_inner=1., simp=.001, dens=1.3, **k)); ps[-1].trim(.010 * s, .003, trim or steel)
    if spike_: ps.append(bar([(-.02 * s, 0, zh), (-.09 * s, 0, zh + .004), (-.17 * s, 0, zh - .03 * s)], np.array([.030, .021, .001]) * s, name='beak', n=5, k=2, mat=steel, **k))
    ps.append(lathe([(.012 * s, .0), (.024 * s, .012 * s), (.014 * s, .05 * s), (.0015, .085 * s)], k['bind'], 'top', n=7, c=(0, 0, L[1] * H), mat=trim or steel, held=True)); return in_hand(b, S, ps, tilt)
def mace(b, S, steel, wood_, trim=None, wrap_=None, L=(.16, .46), size=1.2, flanges=6, tilt=0., bind=None):
    k, H = _k(b, S, bind); s = size * H; ps = haft(L[0] * H, L[1] * H, .0145 * H, wood_, k['bind'], wrap_mat=wrap_); zh = L[1] * H; ps.append(lathe([(.016 * s, -.07 * s), (.030 * s, -.05 * s), (.034 * s, 0), (.028 * s, .05 * s), (.006 * s, .085 * s)], k['bind'], 'macecore', n=8, c=(0, 0, zh), mat=trim or steel, held=True))
    for i in range(flanges): a = i / flanges * 2 * np.pi; R = rot(Z, np.degrees(a)); ps.append(slab(smooth_poly(np.array([(.01, .070), (.050, .046), (.078, .005), (.052, -.040), (.01, -.062)]) * s, 3, (0, 2, 4)), name='flange', thick=.013 * s, bevel=.014 * s, edge=.0025, warp=warp_y(0), mat=steel, lo_step=.05 * s, lo_inner=1., simp=.003, **k).xf(R, (0, 0, zh)))
    return in_hand(b, S, ps, tilt)
def curved_sword(b, S, steel, guard, grip, L=.78, w=.026, curve=.16, tilt=0., pommel=None):
    "slender single-curved blade (blade dancer, elves)"
    return ar.sword(b, S, steel, guard, grip, L=L, w=w, curve=curve, tilt=tilt, pommel=pommel, prof=[w * b.H / 1.8 * x for x in (.80, .92, 1.0, .95, .62)], fuller=.25)
def crossbow(b, S, wood_, steel, string, trim=None, L=.74, span=.72, tilt=0., bind=None, bolt=None):
    "stock along +Z (points at the enemy), steel or wooden bow across X, bolt laid in.  Hold it with class 'crossbow'"
    k, H = _k(b, S, bind); L *= H; q = span * H / 2; zf = L * .72; yk = .035 * H
    st = np.array([(-.30 * L, -.050 * H), (-.29 * L, .030 * H), (-.12 * L, .022 * H), (.0, .040 * H), (zf, .046 * H), (zf + .01 * H, .008 * H), (.18 * L, .002 * H), (.06 * L, -.010 * H), (-.10 * L, -.018 * H)]); ps = [slab(st, name='stock', thick=.050 * H, bevel=.012 * H, edge=.012 * H, warp=lambda v: np.c_[v[:, 2], -v[:, 1] if False else v[:, 1] * -1., v[:, 0]] * [-1, 1, 1], mat=wood_, lo_step=.12 * H, lo_inner=1., simp=.003, dens=1.2, **k)]
    zz = lambda x: zf - .012 * H - .30 * q * (np.abs(x) / q) ** 1.9; X_ = np.linspace(-1, 1, 11) * q; ps.append(bar([(x, -yk, zz(x)) for x in X_], np.interp(np.abs(X_) / q, [0, .8, 1], [.0165, .0105, .0075]) * H, name='bow', n=5, k=10, flat=1.5, up=Z, mat=steel, dens=1.2, **k)); nut = .12 * L
    for sx in (1, -1): ps.append(bar([(sx * q * .985, -yk, zz(q)), (sx * .006, -yk - .008 * H, nut)], [.0028 * H], name='string', n=3, k=1, mat=string, **k)); ps.append(torus((sx * q * .97, -yk, zz(q)), X, .010 * H, .004 * H, mat=trim or steel, n=6, k=3, **k))
    ps.append(bar([(0, -.010 * H, zf), (0, -.005 * H, zf + .055 * H), (0, .012 * H, zf + .085 * H)], np.array([.022, .010, .008]) * H, name='stirrup', n=5, k=2, mat=trim or steel, **k)); ps.append(bar([(0, .012 * H, -.02 * L), (0, .050 * H, -.06 * L), (0, .058 * H, -.16 * L)], np.array([.006, .0055, .004]) * H, name='lever', n=4, k=2, mat=steel, **k))
    for z in (.30 * L, .62 * L): ps.append(slab(np.array([(-.030, -.030), (.030, -.030), (.030, .026), (-.030, .026)]) * H, name='band', thick=.022 * H, bevel=.004, edge=.007, mat=trim or steel, lo_step=.2, lo_inner=1., warp=lambda v, z=z: np.c_[v[:, 0], v[:, 1] - .022 * H, v[:, 2] + z], **k))
    if bolt: ps.append(bar([(0, -.050 * H, nut), (0, -.048 * H, zf + .06 * H)], [.0055 * H], name='bolt', n=4, k=1, mat=bolt, **k)); ps.append(spike((0, -.048 * H, zf + .055 * H), Z, .045 * H, .010 * H, name='boltpoint', n=4, k=1, mat=steel, held=True, bind=k['bind']))
    return in_hand(b, S, ps, tilt)
def bow(b, S, wood_, string, trim=None, L=1.45, bend=.20, tilt=0., bind=None, recurve=.07):
    "recurve bow: limbs along Z, belly toward -X?  the string lies toward the archer (local -X)"
    k, H = _k(b, S, bind); h = L * H / 2; t = np.linspace(-1, 1, 15); x = -bend * H * np.abs(t) ** 1.8 + recurve * H * sstep(.72, 1, np.abs(t)) ; P = np.c_[x, 0 * t, t * h]; ps = [bar(P, np.interp(np.abs(t), [0, .12, .2, .85, 1], [.018, .017, .0145, .0095, .005]) * H, name='bow', n=6, k=14, flat=1.35, up=Y, mat=wood_, dens=1.2, **k)]; ps.append(bar([P[6], P[7], P[8]], [.0205 * H], name='bowgrip', n=7, k=1, mat=trim or wood_, **k))
    for i in (1, 13): ps.append(lathe([(.010 * H, -.02 * H), (.0135 * H, 0), (.010 * H, .02 * H)], k['bind'], 'bowring', n=6, c=P[i], axis=P[min(i + 1, 14)] - P[i - 1], mat=trim or wood_, held=True))
    ps.append(bar([P[0] + A(.004, 0, 0), P[-1] + A(.004, 0, 0)], [.0024 * H], name='string', n=3, k=1, mat=string, **k)); return in_hand(b, S, ps, tilt)
def quiver(b, mat, trim, shaft, fletch, at=None, d=None, bind='chest', n=6, L=.46, r=.052):
    "quiver with arrows; default on the back over the right shoulder"
    H = b.H / 1.8; a = np.asarray(at if at is not None else b.T(-.040, .072, .665), float); d = unit(d if d is not None else (-.32, .10, 1)); ps = [lathe([(.001, 0), (r * .72 * H, .004), (r * .82 * H, .06 * H), (r * H, L * H), (r * .86 * H, L * H), (r * .8 * H, L * H - .03)], bind, 'quiver', n=9, c=a, axis=d, mat=mat)]; ps[0].line([a + d * L * H * .93 + (frame(d, X)[:, 0] * np.cos(t) + frame(d, X)[:, 1] * np.sin(t)) * r * H for t in np.linspace(0, 6.3, 30)], .018 * H, .0025, trim); g = np.random.default_rng(4); F = frame(d, X)
    for i in range(n): o = F[:, 0] * g.uniform(-.6, .6) * r * H + F[:, 1] * g.uniform(-.6, .6) * r * H; q = a + d * L * H * .9 + o; e = q + d * g.uniform(.11, .16) * H; ps.append(bar([q, e], [.0042 * H], bind, f'arrow{i}', n=3, k=1, mat=shaft, keep='all')); ps.append(bar([e - d * .075 * H, e - d * .04 * H, e], np.array([.004, .016, .013]) * H, bind, f'fletch{i}', n=3, k=2, mat=fletch, keep='all'))
    return ps

# ================================================================== helmets (SDF, head units; see armor.Helm)
def _ring(h, z, tilt=.05, n=70, a0=-np.pi, a1=np.pi): return np.array([h.p(0, .0, z) + h.f.rays(h.p(0, .0, z)[None], unit(A(np.sin(t), -np.cos(t), tilt * np.cos(t)))[None], 0, .4)[0] * unit(A(np.sin(t), -np.cos(t), tilt * np.cos(t))) for t in np.linspace(a0, a1, n)])
def helm_kettle(b, steel, trim=None, brim=.20, point=.05, liner=None):
    "kettle hat: skull with keel and wide sloping brim (gunners, crossbowmen)"
    h = Helm(b, room=(.75, .82, .62)); h.ell((0, .03, .70), (.385, .455, .40 + point), mat=1); h.mus([(0, -.38, .84), (0, -.05, 1.075 + point), (0, .42, .84)], [.014, .022, .014], k=.05, mat=1); c = h.p(0, .03, .70).astype(np.float32); u = h.u
    def br(P): q = (P - c) / u; r = np.hypot(q[..., 0] / .385, q[..., 1] / .455); return (np.maximum(np.maximum(np.abs(q[..., 2] + .10 * (r - 1) / brim * .75) - .016, (r - 1 - brim * 2.2) * .4), (1 - r) * .4 - .06)) * u
    h.f.op(br, h.f.lo, h.f.lo + h.f.n * h.f.h, k=.03 * u, mat=1, mir=False); h.f.cut(h.p(0, 0, .52), -Z, k=.004) if False else None; h.f.op(lambda P: -(((P - h.p(0, .03, .50).astype(np.float32))) @ Z.astype(np.float32)), h.f.lo, h.f.lo + h.f.n * h.f.h, k=.002, mode='int', mir=False); p = h.part({1: steel, 2: trim or steel}, tris=460); p.line(_ring(h, .80, .0), .012, .0028, trim or steel); p.dots(_ring(h, .775, 0)[3::6], .0050, .0035, trim or steel); return p
def helm_open(b, steel, trim, cheeks=True, brow=1., ridge=True, back=1.):
    "open helmet: face free, brow band, cheek plates, neck guard (halberdier, captain).  Add plume() or wings()"
    h = Helm(b); h.ell((0, .04, .63), (.405, .475, .47), mat=1); ridge and h.mus([(0, -.40, .80), (0, -.10, 1.115), (0, .28, 1.03), (0, .50, .66)], [.02, .034, .032, .016], k=.04, mat=1); h.ell((0, .14, .40), (.41, .43, .40), k=.08, mat=1); h.mus([(.34, .22, .20), (.22, .50, .11), (0, .60, .07), (-.22, .50, .11), (-.34, .22, .20)], np.array([.03, .042, .05, .042, .03]) * back, k=.15, mat=1)
    f = h.f; u = h.u; f.ell(h.p(0, -.40, .36), np.array([.300 if cheeks else .40, .36, .345]) * u, k=.012 * u, mode='sub', mir=False, mat=None); h.cut((0, 0, .12), unit(A(0, .10, -1)))
    h.mus([(.395, -.08, .64), (.27, -.37, .665), (0, -.475, .70), (-.27, -.37, .665), (-.395, -.08, .64)], np.array([.022, .032, .042, .032, .022]) * brow, k=.02, mat=2)
    if cheeks: f.muscle([h.p(.375, -.10, .56), h.p(.335, -.24, .36), h.p(.215, -.335, .17)], np.array([.050, .085, .030]) * u, flat=.32, up=unit(A(.85, -.5, 0)), k=.02 * u, mat=1, mir=True)
    p = h.part({1: steel, 2: trim}, tris=640); p.dots(_ring(h, .77, .06)[4::6], .0045, .003, trim); return p
def helm_great(b, steel, trim, dark, slit=True, crown=True, tris=700):
    "tall closed knight's helmet with pointed face plate and gilded cross (rune guard, knight, captain).  Add wings() or plume()"
    h = Helm(b); f = h.f; u = h.u; h.ell((0, .02, .60), (.42, .485, .52), mat=1); h.ell((0, .06, .32), (.40, .45, .40), k=.10, mat=1); h.ell((0, -.17, .36), (.37, .41, .40), k=.08, mat=1); h.mus([(0, -.44, .88), (0, -.60, .55), (0, -.585, .30), (0, -.46, .06)], [.02, .052, .058, .03], k=.16, mat=1); h.mus([(0, -.45, .87), (0, -.10, 1.13), (0, .30, 1.05), (0, .51, .68)], [.018, .032, .032, .016], k=.04, mat=1); h.mus([(.34, .20, .18), (.22, .47, .10), (0, .57, .07), (-.22, .47, .10), (-.34, .20, .18)], [.03, .04, .046, .04, .03], k=.14, mat=1); h.cut((0, 0, .04), unit(A(0, .18, -1)))
    h.mus([(.42, -.05, .60), (.29, -.40, .625), (0, -.62, .655), (-.29, -.40, .625), (-.42, -.05, .60)], [.018, .028, .034, .028, .018], k=.02, mat=2); h.mus([(0, -.625, .64), (0, -.665, .42), (0, -.555, .10)], [.024, .026, .014], k=.02, mat=2); f.muscle([h.p(.40, -.04, .50), h.p(.27, -.40, .46), h.p(.05, -.61, .43)], np.array([.012, .016, .018]) * u, k=.014 * u, mat=2, mir=True)
    p = h.part({1: steel, 2: trim}, tris=tris); c0 = h.p(0, 0, .535); p.region(lambda P: ((np.abs(P[:, 2] - c0[2] - .12 * (np.abs(P[:, 0] - c0[0])) + .010 * u) < .030 * u) & (P[:, 1] < c0[1] - .15 * u) & (np.abs(P[:, 0] - c0[0]) > .034 * u) & (np.abs(P[:, 0] - c0[0]) < .30 * u)).astype(float), dark, h=-.004)
    q = np.array([h.p(sx * (.09 + .062 * i), -.62, .36 - .07 * j + .012 * i) for sx in (1, -1) for i in range(4) for j in range(4 - i // 2)]); d = f.rays(q * [1, 0, 1] + [0, h.p(0, 0, 0)[1], 0], np.tile(FRONT, (len(q), 1)), 0, .3); q[:, 1] = h.p(0, 0, 0)[1] - d; p.dots(q, .0045, -.003, dark); p.dots(_ring(h, .74, .06)[4::6], .0045, .003, trim); return p
def helm_iron(b, iron, trim=None, nose=True, spikes=None, cheeks=True, liner=None, lift=0.):
    "orc iron cap: riveted bands, nose guard, cheek plates; spikes = material for a comb of spikes"
    h = Helm(b); f = h.f; u = h.u; o = b.race in ('orc', 'ogre', 'orcfemale'); h.ell((0, .03, .66 + lift), (.375 if o else .395, .455, .415), mat=1); h.ell((0, -.24, .69), (.25, .18, .13), k=.08, mat=1); h.cut((0, 0, .60 + lift), unit(A(0, .10, -1))); h.mus([(0, -.44, .66), (0, -.40, .90), (0, 0, 1.08 + lift), (0, .38, .92), (0, .48, .64)], [.030, .032, .034, .032, .028], k=.008, mat=2); f.muscle([h.p(.385, .03, .62), h.p(.33, .03, .88), h.p(.03, .03, 1.075 + lift)], np.array([.028, .030, .028]) * u, k=.008 * u, mat=2, mir=True)
    h.mus([(.385, .0, .615), (.27, -.36, .625), (0, -.475, .640), (-.27, -.36, .625), (-.385, 0, .615)], [.030, .034, .038, .034, .030], k=.01, mat=2); h.mus([(.385, .0, .615), (.27, .37, .60), (0, .475, .59), (-.27, .37, .60), (-.385, 0, .615)], [.030, .030, .030, .030, .030], k=.01, mat=2)
    if nose: h.mus([(0, -.475, .63), (0, -.515, .50), (0, -.545, .37)], [.034, .034, .028], k=.01, mat=2)
    if cheeks: f.muscle([h.p(.365, -.10, .58), h.p(.330, -.21, .40), h.p(.27, -.27, .24)], np.array([.055, .085, .035]) * u, flat=.32, up=unit(A(.85, -.5, 0)), k=.012 * u, mat=1, mir=True)
    p = h.part({1: iron, 2: trim or iron}, tris=560); P = np.r_[_ring(h, .625, .02)[::5], [h.p(0, y, 0) * [1, 1, 0] + A(0, 0, 0) for y in ()]] if False else _ring(h, .625, .02)[::5]; p.dots(P, .0062, .0042, trim or iron); out = [p]
    if spikes: out += [spike(h.p(0, y, z), unit(A(0, y * 1.2, 1)), l * u, .040 * u, 'head', 'helmspike', mat=spikes, bend=.1, n=5) for y, z, l in ((-.24, 1.0, .20), (.02, 1.08, .30), (.26, 1.0, .20))]
    return out
def helm_skull(b, bone, dark, horns=None, tris=620):
    "beast skull worn as a helmet: upper jaw over the brow, optional horns"
    h = Helm(b, room=(.66, .86, .66)); f = h.f; u = h.u; h.ell((0, .06, .74), (.385, .45, .38), mat=1); h.mus([(0, -.20, .92), (0, -.50, .83), (0, -.76, .70)], [.25, .17, .10], k=.10, mat=1); h.cut((0, 0, .58), unit(A(0, -.10, -1))); f.ell(h.p(.185, -.40, .88), np.array([.095, .11, .085]) * u, k=.03 * u, mode='sub', mat=2, mir=True); f.ell(h.p(.045, -.80, .78), np.array([.030, .07, .035]) * u, k=.02 * u, mode='sub', mat=2, mir=True); f.muscle([h.p(.08, -.36, 1.0), h.p(.22, -.40, 1.0), h.p(.33, -.26, .92)], np.array([.03, .05, .03]) * u, k=.04 * u, mat=1, mir=True)
    for i in range(5): f.cone(h.p(.085 + .035 * i, -.74 + .085 * i, .62), h.p(.085 + .036 * i, -.75 + .085 * i, .62 - (.16 if i == 0 else .09)), .030 * u, .004 * u, k=.008 * u, mat=1, mir=True)
    p = h.part({1: bone, 2: dark}, tris=tris); out = [p]
    if horns: out += [bar([h.p(sx * .28, .0, .92), h.p(sx * .50, .02, 1.02), h.p(sx * .66, -.04, 1.22), h.p(sx * .62, -.14, 1.46)], np.array([.085, .075, .05, .004]) * u, 'head', 'horn', n=7, k=5, mat=horns) for sx in (1, -1)]
    return out
def hood(b, mat, trim=None, open_=.30, depth=.012, peak=.10, tris=520, bind=None, down=.78, liner=None):
    "cloth hood around head and shoulders; open_ = half width of the face opening in head units"
    f = Field(b.h(-.95, -.85, -.75), b.h(.95, .95, 1.35), .0046 * b.H / 1.8); u = b.hs; p = b.h; mu = lambda P, r, k=.1, **kw: f.muscle([p(*q) for q in P], np.array(r) * u, k=k * u, **{'mat': 1, 'mir': False, **kw})
    f.ell(p(0, .04, .62), np.array([.42, .49, .50]) * u, mat=1); mu([(0, -.30, .98), (0, .10, 1.10 + peak * .5), (0, .46, .98 + peak), (0, .66, .74 + peak)], [.10, .13, .12, .03], k=.2); f.ell(p(0, .12, .25), np.array([.42, .44, .42]) * u, k=.12 * u, mat=1); mu([(.35, .02, -.12), (0, -.24, -.16), (-.35, .02, -.12), (0, .34, -.05), (.35, .02, -.12)], [.17, .17, .17, .17, .17], k=.2)
    c = p(0, 0, 0).astype(np.float32); f.op(lambda P: np.sqrt((((P - p(0, -.62, .47).astype(np.float32)) / np.float32(u) / np.array([open_, .55, .43], np.float32)) ** 2).sum(-1)) * u * .3 - u * .3, f.lo, f.lo + f.n * f.h, k=.02 * u, mode='sub', mat=2, mir=False); f.ell(p(0, -.02, .50), np.array([.355, .43, .46]) * u, k=.01 * u, mode='sub', mat=2, mir=False)
    f.displace(lambda P: -depth * np.sin(((P[..., 2] - c[2]) / u * 13 + 2.4 * np.abs(P[..., 0] - c[0]) / u * 3 + noise(P, .10, 2) * 1.5)) * sstep(.55, -.1, (P[..., 2] - c[2]) / u) * .8 - .005 * noise(P, .05, 5)); f.op(lambda P: -((P - p(0, 0, -.42).astype(np.float32)) @ Z.astype(np.float32)), f.lo, f.lo + f.n * f.h, k=.004, mode='int', mir=False)
    m = f.mesh(); q = (m.V - p(0, 0, 0)) / u; m.at['mat'] = np.where(m.at['mat'] == 2, liner or mat, mat); m.set(edge=1.); zc = lambda V: sstep(-.30, .12, (V[:, 2] - p(0, 0, 0)[2]) / u); P = Part('hood', m, bind or (lambda V: {'head': zc(V), 'chest': (1 - zc(V)) * .8, 'neck': (1 - zc(V)) * .2}), tris=tris, dens=1.25)
    if trim: a = np.linspace(0, 2 * np.pi, 60); L = [p(np.sin(t) * open_ * 1.05, -.46 + .12 * abs(np.sin(t)), .47 - np.cos(t) * .44) for t in a]; d, i = __import__('scipy.spatial', fromlist=['x']).cKDTree(m.V).query(L); P.line(m.V[i], .016, .002, trim)
    return P
def wings(b, mat, z=.60, L=.62, spread=18, n=5, y=.02, x=.42, tris=None):
    "pair of feathered metal wings at the temples"
    u = b.hs; out = []
    for sx in (1, -1):
        for i in range(n): a = np.radians(28 + i * 15); l = L * (1 - .13 * i); d = A(sx * np.sin(np.radians(spread)) * .7, np.cos(a) * .95, np.sin(a) * 1.0); d = unit(d); p0 = b.h(sx * (x + .010 * i), y + .02 * i, z + .02 * i); w = .070 * u; q = lambda t, o=0: p0 + d * t * l * u + A(0, .10, -.02) * u * t * t * l; out.append(bar([p0, q(.35), q(.75), q(1.)], np.array([.7, 1.0, .8, .06]) * w, 'head', f'wing{i}', n=4, k=3, flat=.32, up=A(sx, 0, 0), mat=mat, hi_n=14, keep='all'))
        out.append(lathe([(.001, .05 * u), (.055 * u, .045 * u), (.075 * u, .01 * u), (.080 * u, -.03 * u)], 'head', 'wingboss', n=8, c=b.h(sx * (x - .02), y, z), axis=A(sx, 0, 0), mat=mat))
    return out
def plume(b, mat, chain=None, rig=None, L=.95, base=(0, .10, 1.06), w=.13, up=.30, socket=None):
    "horse hair plume that falls back; with rig it gets simulated bones 'plume'"
    u = b.hs; P = [b.h(base[0], base[1], base[2] - .03), b.h(base[0], base[1] - .02, base[2] + up * .75), b.h(base[0], base[1] + .22, base[2] + up), b.h(base[0], base[1] + .46, base[2] + up * .55), b.h(base[0], base[1] + .58, base[2] - L * .45), b.h(base[0], base[1] + .56, base[2] - L * .85)]; bind = 'head'
    if rig is not None: rig.chain('plume', 'head', [P[1], P[3], P[4], P[5]], stiff=.6, radius=.02, collide=False); bind = lambda V: rig.chain_weights(V, 'plume', .02)
    out = [bar(P, np.array([.35, .80, 1.1, 1.15, .85, .08]) * w * u, bind, 'plume', n=7, k=9, flat=.62, up=X, mat=mat, dens=1.1)]
    for i, (dx, s) in enumerate(((.5, .92), (-.5, .86))): Q = [p + A(dx * w * u * (.2 + .5 * k / 5), .01 * k * u, -.02 * u * k * (1 + .3 * i)) for k, p in enumerate(P)]; out.append(bar(Q, np.array([.25, .6, .8, .8, .55, .05]) * w * u * s, bind, f'plume{i}', n=5, k=7, flat=.6, up=X, mat=mat))
    if socket: out.append(lathe([(.045 * u, -.05 * u), (.055 * u, 0), (.035 * u, .05 * u), (.045 * u, .10 * u)], 'head', 'plumesocket', n=8, c=b.h(*base), mat=socket))
    return out
def goggles(b, frame_, glass, strap_):
    out = [strap([b.h(np.sin(a) * .335, -np.cos(a) * .40 + .02, .515) for a in np.linspace(-np.pi, np.pi, 13)[:-1]], 'head', None, w=.022, thick=.004, mat=strap_, closed=True, name='gogglestrap')]
    for sx in (1, -1): c = b.h(sx * .120, -.42, .50); ax = unit(A(sx * .30, -1, 0)); u = b.hs; out.append(lathe([(.088 * u, -.05 * u), (.094 * u, .035 * u), (.070 * u, .045 * u), (.066 * u, .022 * u), (.001, .026 * u)], 'head', 'goggle', n=10, c=c, axis=ax, mat=frame_)); out[-1].region(lambda P, c=c, ax=ax: (np.linalg.norm(P - c - ((P - c) @ ax)[:, None] * ax, axis=1) < .064 * u).astype(float), glass)
    return out

# ================================================================== ornaments
def necklace(b, cord, tooth, n=7, z=.80, drop=.045, size=.055, field=None, bind='chest', big=None):
    "cord with teeth / claws lying on the chest"
    H = b.H / 1.8; T = b.T; f = b.f; cz = z; P = []; w = .060 * b.p['nk'] ** .5
    for a in np.linspace(-1.25, 1.25, 9): x = np.sin(a) * w; d = f.rays(T(x, .0, cz - drop * np.cos(a) + .035)[None], FRONT[None], 0, .4)[0]; P.append(T(x, .0, cz - drop * np.cos(a) + .035) + FRONT * (d + .006))
    out = [bar(P, [.0042 * H], bind, 'cord', n=4, k=9, mat=cord)]; C = catmull(P, 60)
    for i in range(n): t = (i + .5) / n; p = C[int(t * 59)]; s = size * H * (1.25 - .9 * abs(t - .5)) * (1.35 if big and i == n // 2 else 1); x = (t - .5) * .5; out.append(bar([p, p + A(x * .3, -.10, -.55) * s, p + A(x * .5, -.02, -1.1) * s], np.array([.17, .15, .012]) * s, bind, f'tooth{i}', n=5, k=2, mat=tooth, keep='all'))
    return out
def bones_row(b, bone, n=7, z=.545, span=100, L=.09, bind='hips', off=.03, y=-1):
    "small bones dangling from the belt"
    out = []; g = np.random.default_rng(2); H = b.H / 1.8
    for i in range(n): t = np.radians(np.linspace(-span / 2, span / 2, n)[i]); d = unit(A(np.sin(t), y * np.cos(t), 0)); q = b.f.rays(A(0, 0, z * b.H)[None], d[None], 0, .45, first=False)[0]; p = d * (q + off) + A(0, 0, z * b.H); l = L * H * g.uniform(.8, 1.2); e = p + A(g.uniform(-.2, .2), 0, -1) * l; out.append(bar([p, p * .75 + e * .25, p * .25 + e * .75, e], np.array([.0135, .0075, .0075, .0145]) * H, bind, f'bone{i}', n=5, k=3, mat=bone, keep='all'))
    return out
def pouch(b, mat, at=(.095, .0, .53), out=None, size=(.075, .085, .04), bind='hips', trim=None, name='pouch'):
    "leather bag on the belt; at in body units (pushed out of the surface)"
    H = b.H / 1.8; o = unit(out if out is not None else A(at[0], at[1], 0)); p = np.asarray(at, float) * b.H; q = b.f.rays((p * [0, 0, 1])[None], o[None], 0, .45, first=False)[0]; c = o * (q + size[2] * .55 * H) + p * [0, 0, 1]; R = np.stack([np.cross(Z, o), Z, o], 1); s = np.array(size) * H / 2; f = Field(-s * 1.6, s * 1.6, .0035); f.box((0, 0, 0), s, r=.35 * s.min(), k=0); f.ell((0, -s[1] * .35, 0), s * [1.08, .75, 1.25], k=.01); f.box((0, s[1] * .45, s[2] * .35), s * [1.05, .62, .85], r=.3 * s.min(), k=.002); m = f.mesh(mats=False).xf(R, c); P = Part(name, m, bind, tris=110, mat=mat); trim and P.dots(c + R @ A(0, s[1] * .02, s[2] * 1.3), .009 * H, .004, trim); return P
def bandolier(b, mat, studs=None, pouch_mat=None, S=1, w=.065, bind='skin', z=(.862, .60)):
    "broad strap over one shoulder (S=1 left) with rivets or cartridges"
    T = b.T; P = [T(S * .085, 0, z[0]), T(S * .068, -.066, .81), T(0, -.08, .72), T(-S * .055, -.075, .655), T(-S * .092, -.0, z[1]), T(-S * .055, .068, .655), T(0, .08, .725), T(S * .066, .066, .81)]; s = strap(P, bind, b.f, w=w, thick=.009, mat=mat, closed=True, n=20, name='bandolier'); out = [s]
    if studs: [s.dots(s.curve[2:30:3] + s.normals[2:30:3] * .009 + np.cross(np.gradient(s.curve, axis=0), s.normals)[2:30:3] / np.linalg.norm(np.gradient(s.curve, axis=0)[2:30:3], axis=1, keepdims=True) * o * w, .0055, .004, studs) for o in (-.33, .33)]
    return out
def chain_links(P, mat, bind, r=.018, t=.0045, name='chain'):
    "chain of rings along points (about 40 triangles per link)"
    L = np.linalg.norm(np.diff(catmull(P, 40), axis=0), axis=1).sum(); n = max(int(L / (r * 1.55)), 2); C = catmull(P, n + 1); hi = []; lo = []
    for i in range(n): d = unit(C[i + 1] - C[i]); s = unit(np.cross(d, Y if abs(d[1]) < .9 else X)); s = s if i % 2 else unit(np.cross(d, s)); a = np.linspace(0, 2 * np.pi, 13); c = (C[i] + C[i + 1]) / 2; q = bar([c + d * np.cos(x) * r * 1.15 + s * np.sin(x) * r * .72 for x in a], [t], bind, 'l', n=3, k=6, cap=False, hi_n=8, up=np.cross(d, s)); hi.append(q.hi); lo.append(q.lo)
    for k, m in enumerate(lo): m.UV = m.UV + [k * 1., 0]
    h = join(hi); h.set(mat=mat); return Part(name, h, bind, lo=join(lo), dens=.7, keep='all')

# ================================================================== machines
def wheel(c, axis, R, wood_, iron, bind, w=.07, spokes=8, name='wheel', n=18):
    "spoked wheel with iron tyre and hub (cannon, siege engines); bind it to its own bone and turn that in the walk clip"
    ax = unit(axis); F = frame(ax, Z if abs(ax[2]) < .9 else X); out = [lathe([(R * .84, -w / 2), (R * .955, -w / 2), (R * .955, w / 2), (R * .84, w / 2), (R * .84, -w / 2)], bind, name + '_rim', n=n, c=c, axis=ax, mat=wood_), lathe([(R * .955, -w * .56), (R, -w * .52), (R, w * .52), (R * .955, w * .56)], bind, name + '_tyre', n=n, c=c, axis=ax, mat=iron), lathe([(.001, -w * 1.15), (R * .11, -w * 1.1), (R * .13, -w * .5), (R * .185, -w * .35), (R * .185, w * .35), (R * .13, w * .5), (R * .11, w * 1.1), (.001, w * 1.15)], bind, name + '_hub', n=10, c=c, axis=ax, mat=iron)]
    out[1].dots(np.array([c + ax * o * w * .2 + (F[:, 0] * np.cos(a) + F[:, 1] * np.sin(a)) * R for a in np.arange(12) / 12 * 2 * np.pi for o in (-1, 1)]), .010, .006, iron)
    for i in range(spokes): a = (i + .5) / spokes * 2 * np.pi; d = F[:, 0] * np.cos(a) + F[:, 1] * np.sin(a); out.append(bar([c + d * R * .14, c + d * R * .5, c + d * R * .87], np.array([.055, .042, .050]) * R, bind, f'{name}_spoke', n=5, k=2, mat=wood_))
    return out
def cannon_barrel(c, d, L, r, metal, trim, dark, bind, name='barrel', n=14):
    "gun barrel along d (muzzle at c + d L)"
    d = unit(d); p = lathe([(.001, -.30 * r), (.35 * r, -.34 * r), (.35 * r, -.12 * r), (1.05 * r, .0), (1.18 * r, .10 * r), (1.12 * r, .30 * r), (1.0 * r, .36 * r), (.93 * r, .45 * L), (1.02 * r, .47 * L), (1.02 * r, .52 * L), (.86 * r, .54 * L), (.76 * r, .88 * L), (.98 * r, .95 * L), (1.0 * r, L), (.60 * r, L), (.55 * r, .93 * L), (.55 * r, .72 * L), (.001, .72 * L)], bind, name, n=n, c=c, axis=d, mat=metal); p.region(lambda P: (((P - c) @ d > L * .70) & (np.linalg.norm(P - c - ((P - c) @ d)[:, None] * d, axis=1) < .58 * r)).astype(float), dark); return p
