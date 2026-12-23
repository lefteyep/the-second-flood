"""OR_Berserker: bare-chested orc with white war paint, bone spikes, bone-hung torn skirt, two axes."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character, decimate
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, cloth as cl, hard, moves, mats
from kit.anim import track
from kit.main import kit_main
from scipy.spatial import cKDTree

AXE = ([(-.030, .046), (.040, .046), (.082, .082), (.112, .172), (.182, .118), (.222, .018), (.228, -.085), (.204, -.205), (.142, -.138), (.096, -.074), (.050, -.050), (-.030, -.046)], (0, 3, 7, 11))

def femur(p0, p1, r, bind, mat, side=X, tie=None, name='femur', tris=64, held=False):
    "long bone with two knuckles at both ends; tie = material of the leather lashing in the middle"
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = np.linalg.norm(d); f = Field([-r * 2.1, -r * 1.7, -r * 1.2], [r * 2.1, r * 1.7, L + r * 1.2], r * .17)
    f.muscle([(0, 0, 0), (r * .06, 0, L * .5), (0, 0, L)], [r * .80, r * .50, r * .78], k=.001)
    for z, q in ((0, 1.), (L, .88)):
        for s in (1, -1): f.ball((s * r * .62 * q, 0, z), r * .74 * q, k=r * .35)
    m = f.mesh(mats=False).xf(frame(d, side), p0); p = Part(name, m, bind, tris=tris, mat=mat, keep='all', dens=.9, held=held)
    if tie is not None:
        F = frame(d, side)
        for k in (.80, .90, 1.0): p.line([p0 + F @ A(np.cos(t) * r * .62, np.sin(t) * r * .62, L * .16 * k * 1.9) for t in np.linspace(0, 6.3, 12)], r * .30, r * .12, mat=tie)
    return p

class Paint:
    """white war paint put on by hand: tapered brush strokes over the sculpted body.  strokes = [(points on the skin, half width, start, end taper)]"""
    def __init__(s, b): s.b = b; s.st = []
    def add(s, P, w, seed=0, dry=1.): s.st.append((catmull(np.asarray(P, float), 13), w, seed, dry)); return s
    def __call__(s, P, N):
        P = np.asarray(P, float); m = np.zeros(len(P)); wob = np.stack([fbm(P, .034, 3, .6, o) for o in (51, 57, 63)], 1) * .0065; Q = P + wob; spl = fbm(P, .017, 3, .65, 71)
        for C, w, sd, dr in s.st:
            lo, hi = C.min(0) - w * 1.7, C.max(0) + w * 1.7; ix = np.flatnonzero(((Q > lo) & (Q < hi)).all(1))
            if not len(ix): continue
            q = Q[ix]; best = np.full(len(ix), 9.); T = np.zeros(len(ix)); lat = np.zeros(len(ix)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
            for i in range(len(C) - 1):
                e = C[i + 1] - C[i]; l = np.linalg.norm(e); t = np.clip((q - C[i]) @ e / l ** 2, 0, 1); d = q - C[i] - t[:, None] * e; r = np.linalg.norm(d, axis=1); k = r < best; best[k] = r[k]; T[k] = L[i] + t[k] * l; sd_ = np.cross(N[ix[k]], e / l); lat[k] = (d[k] * sd_).sum(1)
            u = T / L[-1]; sl = spl[ix]; br = noise(np.c_[lat / .0030 + .8 * sl, T / .060, u * 0 + sd * .37], 1., 3 + sd); b2 = noise(np.c_[lat / .0075 + .5 * sl, T / .085, u * 0 + sd * .37], 1., 9 + sd); ww = w * (np.sin(np.clip(u, .0, 1) * np.pi * .62 + .75) ** .8) * (1 + .20 * b2 + .16 * br) * (1 - .40 * sstep(.62, 1.0, u))
            f = sstep(.0035, -.0025, best - ww - .0035 * sl); dry = sstep(1.62 - 1.15 * u, 2.05 - 1.15 * u, br * .80 + .15 * sl + .55 * b2); f = f * (1 - .95 * dr * dry); f = f * sstep(1.0, .97, u + .10 * br + .08 * b2); m[ix] = np.maximum(m[ix], f)
        drop = sstep(1.55, 1.75, noise(P, .0095, 81)) * sstep(.1, .9, fbm(P, .06, 2, off=91)) * (P[:, 2] > s.b.T(0, 0, .74)[2]) * (P[:, 2] < s.b.h(0, 0, 0)[2]); m = np.maximum(m, drop * .9)
        return np.clip(m * (.90 + .16 * spl), 0, 1)

def make(draft=False):
    b = Body(2.04, 'orc', hd=1.22, sh=.196, hu=10, nf=.030, wa=1.40, ch=1.55, arm=1.98, leg=1.62, nk=2.05, hip=1.26, hand=1.60, foot=1.36, legsp=3.8, aa=35, muscle=1.06, face=dict(brow=1.6, jaw=1.5, scowl=1.25, nose=1.25))
    c = Character('OR_Berserker', b, draft=draft, gradient=(.86, 1.07)); r = c.rig; H = b.H; J = b.J; T = b.T; pm = Paint(b)
    def skinfn(q, **k):
        r_ = mats.FN['orcskin'](q, **k); m = pm(q.P, q.N); sh = np.clip(.80 + .20 * q.ao + .16 * np.clip(q.big, -1, 1) + .16 * np.clip(q.curv, -1, .5), .4, 1.1); pc = np.array([.80, .775, .705]) * sh[:, None]
        r_['col'] = r_['col'] * (1 - .90 * m[:, None]) + pc * .90 * m[:, None]; r_['rough'] = r_['rough'] * (1 - m) + .86 * m; r_['h'] = r_['h'] + .0007 * m; return r_
    skin = c.mat(skinfn); eye = c.mat('eye', iris='#F2A02E', white='#8E7440', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.78, glow=.55); tusk = c.mat('bone', col='#D3C49E'); mouth = c.mat('plain', col='#2A1212'); c.alias = {250: eye, 251: tusk, 252: mouth}
    iron = c.mat('iron', col='#63656A', rust=.24); bladem = c.mat('iron', col='#53565C', rough=.40, hammered=1.1, rust=.22, light=(.86, .87, .89), dent=2.); bright = c.mat('iron', col='#7E8187', rough=.36, hammered=.5, rust=.12, light=(.90, .91, .92)); lea = c.mat('leather', col='#48301F'); dlea = c.mat('leather', col='#2E2018'); boot = c.mat('leather', col='#3C2A1F', light='#86694F', wear=1.2); red = c.mat('leather', col='#5C3A26', light='#A07E5C')
    team = c.mat('cloth', team=1, wear=1., dirt=.9); bone = c.mat('bone', col='#CDBD95', crack=1.2); spk = c.mat('bone', col='#D2C197', root=1, crack=.8); hw = c.mat('wood', col='#5C4029', axis=(0, -1, 0)); hair = c.mat('hair', col='#1D1512', light='#5E4433', size=.0085); dark = c.mat('plain', col='#17100C')
    # ---- sculpture: heroic torso, muscles cut deeper than the kit does
    f = b.sculpt(h=.0055 if not draft else .008, hands='grip', skin=skin)
    def srf(x, z, off=0., y=-1): O = T(x, 0, z); d = A(0, y, 0); return O + d * (f.rays(O[None], d[None], 0, .45)[0] + off)
    def groove(P, rad, k=.018, y=-1, off=.45): f.muscle([srf(x, z, rad * off, y) for x, z in P], [rad * .35] + [rad] * (len(P) - 2) + [rad * .35] if len(P) > 2 else [rad, rad * .4], k=k, mode='sub')
    def swell(x, z, rx, rz, t, k=.03, y=-1, tilt=0): f.ell(srf(x, z, -t * .55, y), (rx * H, t, rz * H), rot(Y, tilt), k=k, mat=skin)
    swell(.060, .768, .054, .036, .024, k=.036, tilt=10); swell(.088, .788, .036, .026, .016, k=.040, tilt=18)                                                                      # pectorals
    groove([(.010, .728), (.045, .716), (.085, .722), (.118, .748)], .0125, .020); groove([(.0, .815), (.0, .77), (.0, .725)], .0085, .018); groove([(.126, .808), (.121, .780), (.122, .752)], .0068, .022)
    for z in (.690, .655, .620): swell(.0235, z, .021, .0140, .012, .014)
    groove([(0, .715), (0, .66), (0, .585)], .0075, .014)
    for z in (.673, .638, .603): groove([(.004, z), (.028, z + .001), (.050, z + .006)], .0036, .013)
    groove([(.054, .712), (.056, .66), (.052, .60)], .0095, .020)
    for i in range(3): groove([(.070, .700 - .026 * i), (.088, .710 - .026 * i), (.100, .722 - .026 * i)], .0070, .014)
    groove([(0, .83), (0, .76), (0, .66), (0, .60)], .011, .024, 1); groove([(.030, .752), (.062, .735), (.095, .752)], .010, .022, 1); groove([(.028, .80), (.040, .775), (.034, .745)], .009, .022, 1); swell(.070, .790, .038, .026, .022, y=1, tilt=-14); swell(.026, .665, .019, .050, .017, y=1)
    m = f.multires([(b.h(-.75, -.72, -.12), b.h(.75, .55, 1.08), .0026 if not draft else .004)]); p = Part('body', m, 'skin', tris=3780, dens=1.28, keep='cull'); base = f.mesh(); p.src = base; hz = b.h(0, 0, -.02)[2]; p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 1.55)]
    zt = T(0, 0, .70)[2]; p.weight = lambda V: 1 + 1.3 * sstep(hz - .03, hz + .02, V[:, 2]) * (np.abs(V[:, 0]) < .8 * b.hs) + .8 * (np.abs(V[:, 0]) > abs(J['wrist.L'][0])) + .9 * (V[:, 2] > zt); c.add(p)
    def fore(C):
        a, e = J['elbow.L'], J['wrist.L']; d = e - a; q = np.c_[np.abs(C[:, 0]), C[:, 1:]] - a; t = q @ d / (d @ d); return (t > .33) & (t < .90) & (np.linalg.norm(q - t[:, None] * d, axis=1) < .13)
    kz = J['knee.L'][2]; za, zb = T(0, 0, .556)[2], T(0, 0, .600)[2]; p.crop(lambda C: (C[:, 2] < kz + .17 * (J['thigh.L'][2] - kz)) & (np.abs(C[:, 0]) < abs(J['wrist.L'][0]) - .10) | fore(C) | ((C[:, 2] > za) & (C[:, 2] < zb) & (np.abs(C[:, 0]) < .135 * H)))      # legs in the greaves, waist under belt and sash
    # ---- paint strokes: runs over the shoulders, fingers drawn across the chest, back and face
    for S in 'LR':
        sx = ar.side(S); o = J['shoulder.' + S]; g = np.random.default_rng(3 if S == 'L' else 8)
        def sph(az, po): a, q = np.radians(az), np.radians(po); d = A(np.sin(q) * np.sin(a) * sx, -np.sin(q) * np.cos(a), np.cos(q)); return o + d * f.rays(o[None], d[None], 0, .32, first=True)[0]
        for i, (az, e) in enumerate(((-22, 62), (6, 92), (30, 72), (52, 104), (76, 84), (100, 108), (126, 80), (152, 96), (178, 66))): e = e + g.uniform(-10, 10); a = az + g.uniform(-6, 6); pm.add([sph(a, 8), sph(a, e * .5), sph(a + g.uniform(-7, 7), e)], .0290 + g.uniform(-.005, .006), i + 20 * (S == 'L'))
        pm.add([srf(.075 * sx, .838, 0, -1), sph(-90, 40), sph(-60, 6), sph(80, 45)], .040, 31, .25); pm.add([srf(.040 * sx, .834, 0, 1), srf(.085 * sx, .832, 0, 1), sph(180, 48), sph(150, 60)], .034, 32, .4)
        for i, (x0, z0, x1, z1) in enumerate(((.150, .822, .040, .802), (.142, .806, .024, .778), (.132, .790, .026, .757), (.120, .772, .040, .738))): j = g.uniform(-.006, .006, 4); pm.add([srf(x * sx, z) for x, z in ((x0 + j[0], z0), ((x0 + x1) / 2, (z0 + z1) / 2 + .008 + j[1]), (x1 + j[2], z1 + j[3]))], .0255 - .001 * i, 40 + i + 10 * (S == 'L'))
        for i, (x0, z0, x1, z1) in enumerate(((.030, .822, .150, .812), (.120, .806, .045, .745), (.090, .806, .028, .728), (.146, .800, .085, .728))): j = g.uniform(-.006, .006, 4); pm.add([srf(x * sx, z, 0, 1) for x, z in ((x0 + j[0], z0), ((x0 + x1) / 2, (z0 + z1) / 2 + j[1]), (x1 + j[2], z1 + j[3]))], .0250 - .001 * i, 60 + i + 10 * (S == 'L'))
        def hf(x, z): q = b.h(x * sx, -.75, z); return q + Y * face(q)
        def face(q): t = np.linspace(0, .30, 160); v = f.at(q + Y * t[:, None]); k = int(np.argmax(v < 0)); return t[k]
        pm.add([hf(.150, .640), hf(.115, .720), hf(.06, .800), hf(.02, .860)], .0135, 81, .35); pm.add([hf(.03, .64), hf(.045, .72), hf(.03, .82)], .0140, 82, .35); pm.add([hf(.215, .425), hf(.165, .375), hf(.125, .30)], .0105, 83 + (S == 'L'), .5); pm.add([hf(.250, .375), hf(.205, .315), hf(.175, .25)], .0070, 85 + (S == 'L'), .5)
    pm.add([hf(0, .62), hf(0, .52), hf(0, .42), hf(0, .365)], .0095, 90, .3)
    # skin weights at a point, for everything that sits on the skin
    dm = decimate(base, 9000); ws = r.skin(dm, .045 * H / 1.8); kd = cKDTree(dm.V)
    def at(q): j = kd.query(q)[1]; d = {k: float(v[j]) for k, v in ws.items()}; top = sorted(d.items(), key=lambda a: -a[1])[:3]; s = sum(v for _, v in top); return {k: v / s for k, v in top if v / s > .03}
    # scars
    def scar(P, y=-1, w=.007, st=True):
        C = catmull([srf(x, z, 0, y) for x, z in P], 14); C = np.array([srf(*[q[0] / H, P[0][1] + (P[-1][1] - P[0][1]) * i / 13], 0, y) for i, q in enumerate(C)]); p.line(C, w, .0016, tint=(1.22, 1.02, .92), taper=True)
        if st:
            for i in (3, 6, 9): d = unit(np.cross(C[i + 1] - C[i], A(0, y, 0))); p.line([C[i] - d * .010, C[i] + d * .010], .0028, -.0012)
    scar([(-.020, .700), (-.050, .672), (-.072, .640)]); scar([(.052, .720), (.030, .690), (.010, .672)], w=.006, st=False); scar([(-.070, .735), (-.030, .700), (.012, .672)], 1); p.line([b.h(.19, -.36, .66), b.h(.17, -.41, .56), b.h(.19, -.37, .40), b.h(.21, -.30, .33)], .006, -.0016, tint=(1.05, .72, .62), taper=True)
    # ---- bone spikes through the skin of the shoulders
    for S in 'LR':
        sx = ar.side(S); o = J['shoulder.' + S]
        for i, (q, d, L, rd) in enumerate((((.006, .004, .0), (.62, -.10, .80), .150, .0250), ((-.050, .004, .004), (.22, -.12, 1.), .115, .0205), ((-.004, .030, -.004), (.42, .62, .70), .115, .0205))):
            if S == 'L' and i == 2: L *= .50                      # one is broken
            d = unit(A(d[0] * sx, d[1], d[2])); O = o + A(q[0] * sx, q[1], q[2]) * H; k = f.rays(O[None], d[None], 0, .30, first=True)[0]; q = O + d * k; c.add(hard.bar([q - d * .022, q + d * .010, q + d * L * .55 + Z * L * .03, q + d * L + Z * L * .13], [rd * 1.10, rd, rd * .60, rd * (.05 if not (S == 'L' and i == 2) else .42)], at(q), f'spike{i}.{S}', n=7, k=3, mat=spk, keep='all'))
            p.region(lambda P, q=q, rd=rd: sstep(rd * 1.45, rd * 1.05, np.linalg.norm(P - q, axis=1)), h=.004, tint=(.78, .62, .52))
    # ---- hair: cropped, crest to the back; short beard
    c.add(ar.hair_cap(b, hair, front=.87, sides=.64, back=.24, thick=.026, spikyness=.030, tris=230)); g = np.random.default_rng(4)
    for i, t in enumerate(np.linspace(0, 1, 13)):      # crest: overlapping tufts, leaning back
        a = np.radians(-40 + 128 * t); ce = b.h(0, .02, .62); n_ = A(0, np.sin(a), np.cos(a)); k = (.385 - .02 * np.cos(a)) * b.hs; q = ce + n_ * k + X * g.uniform(-.012, .012); back = unit(A(g.uniform(-.30, .30), np.cos(a), -np.sin(a))); L = b.hs * (.27 + .13 * np.sin(t * 2.8)) * g.uniform(.85, 1.15); c.add(ar.lock([q - n_ * .02, q + n_ * L * .32 + back * L * .22, q + n_ * L * .42 + back * L * 1.05], np.array([.082, .070, .006]) * b.hs, 'head', hair, f'crest{i}', flat=1.0, n=5, k=2, up=X))
    # beard: stubble painted on the jaw, tufts from the jaw line
    def jaw(P):
        q = (P - J['crown']) / b.hs; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2] + 1; top = np.interp(x, [0, .07, .13, .20, .27, .34], [.115, .125, .17, .27, .46, .62]) + .020 * noise(P * [1, 1, .4], .006, 4); return sstep(.0, .03, top - z) * sstep(.10, .02, y) * sstep(-.16, -.10, z) * sstep(.50, .42, x)
    p.region(jaw, h=.0010, tint=(.36, .30, .34))
    for row, (n, z0, l) in enumerate(((9, .085, .20), (7, .035, .25), (5, -.005, .22))):
        for i in range(n):
            a = np.radians(np.linspace(-1, 1, n)[i] * (66 - 12 * row) + g.uniform(-3, 3)); d = A(np.sin(a), -np.cos(a), 0); O = b.h(0, -.12, z0 + .10 * (1 - np.cos(a))); k = f.rays(O[None], d[None], 0, .30, first=True)[0]; q = O + d * k; ln = l * b.hs * (.65 + .45 * np.cos(a)) * g.uniform(.85, 1.12); c.add(ar.lock([q - d * .016 + Z * .010, q + d * .006 - Z * ln * .45, q - d * .004 - Z * ln * 1.1 - X * np.sin(a) * ln * .35], np.array([.046, .034, .003]) * b.hs * (1.12 - .1 * row), 'head', hair, f'beard{row}{i}', flat=1.35, n=4, k=2, up=d))
    # ---- waist: iron rim with horns, team sash, broad belt, square buckle
    hb = {'hips': .7, 'spine': .3}; k0 = T(0, 0, .612); W = hard.Wrap(b.f, k0 + A(0, 0, .040), k0 - A(0, 0, .034), off=.020, relax=6, first=False, rmax=.34, add=lambda u, v: .016 * (1 - v) ** 2 + .003 * np.sin(v * np.pi))
    pk = lambda u: (lambda t: -.55 * np.exp(-((np.abs(t) - .62) / .085) ** 2) - .42 * np.exp(-((np.abs(np.abs(t) - 1.75)) / .11) ** 2) + .10 * (np.abs(t) < .5) - .25 * np.exp(-((np.abs(t) - 2.8) / .12) ** 2))((u - .5) * 2 * np.pi)
    us = np.unique(np.r_[np.linspace(0, 1, 17), [.5 + s * x / (2 * np.pi) for s in (1, -1) for x in (.50, .62, .74, 1.6, 1.75, 1.9)]]); q = c.add(hard.plate(hard.edgecurve(W, lo=pk), {'spine': .75, 'hips': .25}, 'rim', nu=16, nv=2, us=us, closed=True, thick=.011, lip=.012, mat=iron)); q.trim(.011, .0030, bright); q.dots([W(np.array(u), np.array(.62)) for u in np.arange(.02, 1, .048)], .0062, .0042, bright)
    sa = T(0, 0, .582); Ws = hard.Wrap(b.f, sa + A(0, 0, .040), sa - A(0, 0, .046), off=.021, relax=6, first=False, rmax=.34, add=lambda u, v: .0065 * np.abs(np.sin(v * 3 * np.pi + .9 * np.sin(u * 2 * np.pi * 2 + 1) + .5 * np.sin(u * 2 * np.pi * 5)))); c.add(hard.plate(Ws, hb, 'sash', nu=18, nv=3, closed=True, thick=.006, lip=.004, mat=team))
    bl = c.add(ar.belt(b, lea, z=.566, w=.064, off=.033, thick=.012, name='belt', bind={'hips': .85, 'spine': .15}, sag=.006, studs=bright, nu=18))[0]; q = bl.S(np.array(.5), np.array(.5)); c.add(hard.buckle(q + FRONT * .008, X, FRONT, {'hips': .85, 'spine': .15}, w=.158, h=.118, r=.0125, mat=bright, tris=150))
    # ---- skirt: torn ring, long middle strips on chains
    def skw(V): t = .72 * sstep(.545 * H, .40 * H, V[:, 2]); s = sstep(-.07, .07, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}
    kw = lambda q: (lambda d: {k: float(v[0]) for k, v in d.items() if v[0] > .02})(skw(np.asarray(q)[None]))
    for nm, y in (('tabF', -1), ('tabB', 1)): r.chain(nm, 'hips', [(0, y * .165, .545 * H), (0, y * .205, .43 * H), (0, y * .225, .28 * H)], stiff=.32)
    hem, uh = cl.torn(9, .46, 21, .45); c.add(cl.ring_skirt(b, skw, .560, .372, off=(.016, .052), name='skirt', nu=18, nv=3, n_folds=15, depth=.019, hem=hem, us=uh, mat=team, seed=3, dens=1.15)); sk = c.parts[-1]
    for y, n, sd in ((-1, 'tabF', 5), (1, 'tabB', 9)):
        hem, u2 = cl.torn(4, .42, sd, .4); ds = [unit(A(np.sin(t), y * np.cos(t), 0)) for t in np.linspace(-.86, .86, 9)]; tp = [b.f.rays(np.array([[0, 0, .545 * H]]), d[None], 0, .34)[0] * d + A(0, 0, .555 * H) + d * .036 for d in ds]
        t = c.add(cl.panel(tp, unit(A(0, y * .15, -1)), lambda V, n=n: r.chain_weights(V, n, root_len=.05), L=.285 * H, name=n, nv=4, us=u2, hem=hem, n_folds=2.6, depth=.019, flare=-.10, point=.10, mat=team, out=ds, seed=sd, bulge=.020, dens=1.15))
    def border(P):      # woven band of tusks above the torn hem
        a = np.arctan2(P[:, 0], -P[:, 1]) * .25; v = (P[:, 2] - .452 * H) / .040; t = np.abs(((a / .046) % 1) - .5) * 2; zz = (np.abs(v - (t * 1.1 - .55)) < .20) | (np.abs(np.abs(v) - .98) < .11); return zz * (1 - .85 * sstep(.4, 1.2, fbm(P, .045, 3, .6, 33)))
    def grime(P): return sstep(.45 * H, .30 * H, P[:, 2] + .035 * fbm(P, .06, 3)) * .9
    for q in c.pick(['skirt', 'tabF', 'tabB']): q.region(border, h=.0006, tint=(.40, .38, .36)); q.region(grime, tint=(.60, .55, .50))
    # ---- hanging bones, cord with a small skull
    for i, (a, L) in enumerate(((-100, .15), (-72, .17), (-46, .19), (-23, .165), (24, .175), (45, .185), (73, .165), (101, .15), (142, .15), (180, .17), (-142, .16))):
        t = np.radians(a); d = A(np.sin(t), -np.cos(t), 0); z0 = .546 * H; k = b.f.rays(A(0, 0, z0)[None], d[None], 0, .36)[0]; q0 = d * (k + .054) + A(0, 0, z0); q1 = d * (k + .078) + A(0, 0, z0 - L) + np.cross(Z, d) * .02 * np.sin(i * 2.4); rd = .0205; c.add(femur(q0, q1, rd, kw((q0 * .6 + q1 * .4)), bone, np.cross(Z, d), dlea, f'hang{i}', 48))
    k = b.f.rays(A(0, 0, .54 * H)[None], FRONT[None], 0, .36)[0]; yf = -k - .070; z0 = .535 * H; Cc = [(-.040, yf + .012, z0), (-.046, yf - .012, z0 - .08), (-.020, yf - .022, z0 - .150), (.020, yf - .022, z0 - .150), (.046, yf - .012, z0 - .08), (.040, yf + .012, z0)]
    c.add(hard.bar(Cc, [.0055], 'tabF1', 'cord', n=4, k=8, mat=dlea)); c.add(ar.skull((0, yf - .026, z0 - .085), A(0, -1, .06), Z, .050, 'tabF1', bone, dark, kind='beast', tris=190))
    for s in (1, -1): c.add(femur((s * .020, yf - .028, z0 - .150), (s * .026, yf - .034, z0 - .222), .0125, 'tabF1', bone, X, dlea, f'pend{s}', 40))
    # ---- arms: laced leather bracers with bones across, studs
    for S in 'LR':
        sx = ar.side(S); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); fo = 'fore.' + S
        br = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, fo, lea, v=(.20, .99), off=.009, flare=(.012, .006), nu=11, nv=4, name='bracer.' + S, thick=.009, add=lambda u, v: .0045 * (np.abs(((v * 4) % 1) - .5) < .33))); br.trim(.008, .0022, red)
        W = br.W
        for j, v in enumerate((.135, .385, .63, .875)):
            U = np.linspace(0, 1, 40); br.line([W(np.array(u), np.array(v - .088)) for u in U], .004, -.0018); br.line([W(np.array(u), np.array(v + .088)) for u in U], .004, -.0018)
            fu = .5 - sx * 0; e = unit(ou + fr * .35); R0 = L(.20 + .79 * v); k = b.f.rays(R0[None], e[None], 0, .2, first=True)[0]; tdir = unit(np.cross(d, e)); ctr = R0 + e * (k + .032); hl = .072 - .004 * j
            c.add(femur(ctr - tdir * hl, ctr + tdir * hl, .0185, fo, bone, d, None, f'lace{j}.{S}', 48)); br.dots([W(np.array(u), np.array(v)) for u in np.linspace(.05, .95, 9)], .0070, .0050, bone)
        # legs: knee leather, flared iron greave, heavy boot
        kn = c.add(ar.limb_plate(b, 'thigh.' + S, 'knee.' + S, {'thigh.' + S: .8, 'shin.' + S: .2}, red, v=(.74, 1.26), off=.013, flare=(.010, .0), nu=10, nv=3, name='knee.' + S, thick=.010, point=.022)); kn.trim(.009, .0026, dlea)
        cp = c.add(ar.cop(b, 'knee', S, lea, r=.041, name='kneecap.' + S, point=.012, nu=8)); q = cp.hi.V[cp.hi.at['t'] <= .02].mean(0); c.add(hard.bar([q + Y * .012, q - Y * .008, q - Y * .055 + Z * .012], [.024, .021, .001], 'shin.' + S, 'kneespike.' + S, n=6, k=2, mat=iron, keep='all'))
        gr = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, iron, v=(.17, .90), off=.018, ridge=.010, flare=(.022, .014), nu=11, nv=3, name='greave.' + S, thick=.010, point=.014, add=lambda u, v: .009 * sstep(.24, .19, v))); gr.trim(.010, .0030, bright)
        gr.line([gr.W(np.array(u), np.array(.235)) for u in np.linspace(0, 1, 50)], .005, -.0022); gr.dots([gr.W(np.array(u), np.array(v)) for u in np.linspace(.12, .88, 6) for v in (.11, .86)], .0068, .0045, bright)
        for u0 in (.30, .70): gr.line([gr.W(np.array(u0 + (.5 - u0) * .75 * np.sin(v_ * np.pi)), np.array(.30 + .52 * v_)) for v_ in np.linspace(0, 1, 40)], .0065, .0032, bright)
        gr.line([gr.W(np.array(.5), np.array(v_)) for v_ in np.linspace(.28, .88, 30)], .008, .0035, bright)
        bt = c.add(ar.boot(b, S, boot, dlea, top=.10, tris=380, bulk=1.06, shaft=1.05, cuff=0, pointy=.1)); t = unit(A(.22 * sx, -1, 0)); an = J['ankle.' + S]; a = b.p['foot'] * 1.06; c0 = A(an[0], an[1], 0); o = np.cross(t, Z)
        kb = cKDTree(bt.hi.V); G = lambda x, y, z: c0 + (t * x + o * y) * H * a + A(0, 0, z * H * a)
        def snap(P, off=0.): k = kb.query(np.asarray(P))[1]; return bt.hi.V[k] + bt.hi.N[k] * off
        for y0 in (-1, 1): bt.line(snap(catmull([G(.060, .030 * y0, .012), G(.068, .024 * y0, .032), G(.074, .004 * y0, .040)], 16)), .0065, -.0032)
        bt.line(snap([G(x, 0, z) for x, z in zip(np.linspace(.074, .135, 14), np.linspace(.045, .018, 14))]), .0065, -.0030); bt.dots(snap([G(.078 + .012 * i, s_ * .0065, .046 - .004 * i) for i in range(5) for s_ in (1, -1)]), .0048, .0026, dlea); bt.line(snap([G(x, y, .0135) for x, y in [(.135 * np.cos(w) if np.cos(w) > 0 else .045 * np.cos(w), .030 * np.sin(w)) for w in np.linspace(0, 2 * np.pi, 60)]]), .004, -.002)
        P = snap([G(.052 - .012 * abs(np.sin(w)), np.sin(w) * .040, .052 * np.cos(w) ** .6 + .010) for w in np.linspace(-1.35, 1.35, 13)]); q = c.add(hard.strap(P, 'foot.' + S, w=.036, thick=.010, off=0, name=f'bstrap.{S}', mat=dlea, n=7)); q.dots([q.curve[k] + q.normals[k] * .010 for k in (12, 20, 28, 36, 44, 52)], .0065, .005, bright); bt.dens = 1.2
    # upper arm band with fangs, one side only
    ab = c.add(ar.limb_plate(b, 'shoulder.R', 'elbow.R', 'arm.R', dlea, v=(.60, .73), off=.005, nu=11, nv=1, name='armband', thick=.007)); ab.trim(.004, -.001, None)
    for i, u in enumerate((.34, .44, .54, .64)): q = ab.W(np.array(u), np.array(.75)); L, d, fr, ou = b.limb('shoulder.R', 'elbow.R'); n_ = unit(q - L(.68)); c.add(hard.bar([q - d * .02 + n_ * .006, q + d * .02 + n_ * .010, q + d * .052 + n_ * .004], [.010, .0095, .0012], 'arm.R', f'fang{i}', n=5, k=2, mat=bone, keep='all'))
    # ---- two axes, not twins
    for S, sz, sp in (('R', 1.42, ((.30, .012), (.43, .024), (.47, .012), (.55, .016))), ('L', 1.32, ((.27, .016), (.36, .012), (.52, .022)))):
        ax = c.add(ar.axe(b, S, bladem, hw, dlea, kind=AXE, L=(.17, .43), size=sz, r=.0190, back='hammer', spots=sp, tilt=0.)); o, d, _, g_ = b.hand_frame(S); F = np.stack([d, np.cross(g_, d), g_], 1); h = H / 1.8; zh = .43 * h - .055 * sz * h; s = sz * h
        c.add(ar.in_hand(b, S, [hard.bar([(-.070 * s, 0, zh), (-.082 * s, 0, zh), (-.140 * s, 0, zh + .006)], np.array([.030, .034, .002]) * s, 'prop.' + S, 'pyramid', n=4, k=2, mat=iron, held=True), hard.bar([(0, 0, zh - .050 * s), (0, 0, zh - .078 * s)], [.0245 * h, .0235 * h], 'prop.' + S, 'collar', n=7, k=1, mat=iron, held=True)]))
        hd = next(q for q in ax if q.name == 'axehead')
        def loc(P, o=o, F=F, zh=zh, s=s): q = (P - o) @ F; return q[:, 0] / s, (q[:, 2] - zh) / s
        def edge_(P, loc=loc): x, z = loc(P); rr = np.hypot(x - .020, z + .025); return sstep(.176, .186, rr + .003 * noise(P, .03, 4))
        def cut(P, loc=loc):
            x, z = loc(P); rr = np.hypot(x - .020, z + .025); th = np.arctan2(z + .025, x - .02); zz = np.abs(((th / .20) % 1) - .5) * 2; band = np.abs(rr - (.150 + .012 * zz)) < .0026; ln = (np.abs(rr - .138) < .0022) | (np.abs(rr - .170) < .0018); sock = (np.abs(x - .055) < .0024) & (np.abs(z) < .05); return ((band | ln) & (np.abs(th) < 1.02) | sock).astype(float)
        hd.region(edge_, h=-.0008, tint=(1.75, 1.75, 1.72)); hd.region(cut, h=-.0016, tint=(.42, .40, .38))
    c.tuck('body', ['bracer*', 'greave*', 'knee*', 'armband'], .005); c.tuck('body', ['skirt', 'sash', 'rim'], .008); c.tuck('boot*', 'greave*', .005); c.tuck('knee.*', 'kneecap*', .004); c.tuck('knee.*', 'greave*', .004); c.tuck('skirt', ['tabF', 'tabB'], .006); c.tuck(['skirt', 'tabF', 'tabB'], 'hang*', .003, .045); c.tuck('boot*', 'bstrap*', .003); c.tuck(['skirt', 'tabF', 'tabB', 'sash'], 'belt', .004); c.tuck('sash', 'rim', .004)
    c.webp_q = dict(base=84, normal=72, orm=62); return c, b

ST = dict(hips=(0, .01, -.115), hipr=(10, 0, -10), spine=(7, 0, 3), chest=(6, 0, 5), footL=(.12, .19, 0), footR=(.12, -.17, 0), fpL=(0, 14), fpR=(0, 30), handL=(.34, .38, -.50), wdL=(.10, .78, .34), handR=(.36, .20, -.58), wdR=(.16, .86, .10), head=(-12, 0, 3))
def wild(st, D):
    "leap, right axe comes down at 40 %, the left one tears across right after it"
    P = moves.put; A_ = moves.add
    return {0: st, .13 * D: P(st, hips=(0, -.05, -.20), hipr=(16, 0, -22), spine=(8, 0, -6), chest=(8, 0, -10), handR=(.46, -.18, -.20), wdR=(.40, -.30, .60), elR=(.8, -.7, -.1), handL=(.10, .55, -.42), wdL=(-.4, .7, .4), head=(-14, 0, 16)),
        .28 * D: P(st, hips=(0, .02, .05), hipr=(-10, 4, -36), spine=(-12, 0, -8), chest=(-16, 4, -14), handR=(.40, -.14, .56), wdR=(.28, -.80, .55), elR=(.9, -.2, .5), handL=(.52, .20, .20), wdL=(.55, -.25, .80), elL=(.9, -.3, .2), footL=(.12, .24, .16), footR=(.12, -.20, .05), fpR=(38, 30), fpL=(-14, 12), toeR=(30,), kneeL=(.4, 1), head=(4, 0, 18)),
        .40 * D: P(st, hips=(0, .19, -.22), hipr=(22, 0, 8), spine=(16, 0, 8), chest=(17, 0, 14), handR=(-.06, .86, -.20), wdR=(-.22, .92, -.18), elR=(.9, 0, 0), handL=(.68, .02, .16), wdL=(.75, -.30, .60), elL=(.8, -.6, .2), footL=(.13, .44, 0), footR=(.13, -.14, 0), fpR=(18, 32), head=(-22, 0, -8)),
        .47 * D: P(st, hips=(0, .22, -.27), hipr=(26, 0, 12), spine=(18, 0, 8), chest=(20, 0, 16), handR=(-.30, .58, -.60), wdR=(-.62, .34, -.60), elR=(.9, .1, 0), handL=(.62, .24, .14), wdL=(.75, .20, .50), elL=(.8, -.4, .1), footL=(.13, .44, 0), footR=(.13, -.10, 0), fpR=(24, 32), head=(-24, 0, -10)),
        .58 * D: P(st, hips=(0, .23, -.24), hipr=(20, 0, -8), spine=(14, 0, -8), chest=(14, 0, -18), handR=(-.02, .30, -.66), wdR=(-.30, .60, -.40), elR=(.9, -.3, -.2), handL=(.02, .88, -.14), wdL=(-.45, .85, -.05), elL=(.9, 0, 0), footL=(.13, .44, 0), footR=(.13, -.10, 0), fpR=(24, 32), head=(-20, 0, 14)),
        .67 * D: P(st, hips=(0, .19, -.22), hipr=(18, 0, -18), spine=(12, 0, -9), chest=(13, 0, -20), handR=(.24, .10, -.62), wdR=(.10, .80, -.20), handL=(-.34, .60, -.44), wdL=(-.90, .20, -.30), elL=(.9, .1, .1), footL=(.13, .40, 0), footR=(.13, -.12, 0), head=(-18, 0, 24)),
        .82 * D: P(st, hips=(0, .08, -.17), hipr=(14, 0, -14), spine=(9, 0, -2), chest=(9, 0, -4), handL=(.10, .50, -.52), wdL=(-.30, .75, .10), footL=(.12, .28, .04), head=(-14, 0, 10)), D: st}
def custom(n, ch):
    k = len(ch['hips']); w = np.linspace(0, 2 * np.pi, k); s, s2, co = np.sin(w), np.sin(2 * w), np.cos(w); g = lambda *a: np.stack([np.broadcast_to(x, (k,)) for x in a], 1)
    if n == 'idle':       # restless: weight from foot to foot, left axe rolls in the hand, shoulders heave, head searches
        ch['hips'] = ch['hips'] + g(.030 * s, 0, -.012 * s2); ch['hipr'] = ch['hipr'] + g(0, 1.8 * s, 2.0 * s); ch['chest'] = ch['chest'] + g(1.6 * s2, -2.6 * s, -3 * s); ch['head'] = ch['head'] + g(0, 2 * s, 7 * np.sin(w + .6)); ch['wdL'] = ch['wdL'] + g(.16 * co - .16, 0, .30 * s); ch['wdR'] = ch['wdR'] + g(.05 * s, 0, .10 * s2); ch['clavR'] = ch['clavR'] + g(0, -2.5 * (1 - co), 0); ch['clavL'] = ch['clavL'] + g(0, -2.5 * (1 - co), 0)
    if n == 'walk': ch['handR'] = ch['handR'] + g(.10, .04 * s, .05); ch['handL'] = ch['handL'] + g(.10, -.04 * s, .05); ch['wdR'] = ch['wdR'] + g(.28, 0, .12); ch['wdL'] = ch['wdL'] + g(.28, 0, .12); ch['chest'] = ch['chest'] * [1, 1.3, 1.45]; ch['head'] = ch['head'] + g(-7, 0, 0)
    if n == 'death':      # the axes end up lying flat on the ground instead of cutting into it
        e = sstep(.45 * 1.2, .72 * 1.2, np.linspace(0, 1.2, k))[:, None]
        for q, v in (('wdR', (.45, .04, .9)), ('wdL', (.75, .04, .65))): ch[q] = ch[q] * (1 - e) + np.array(v) * e
        ch['prR'] = ch['prR'] + 80 * e; ch['prL'] = ch['prL'] - 80 * e
    if n == 'attack': return track(wild(custom.st, 1.0), 1.0)
    return ch
def clips(c): custom.st = {**moves.STANCE['dual'], **ST}; return moves.make(c, 'dual', walk=4.3, lean=17, heavy=.25, death='front', stance=ST, custom=custom, attack=1.0)
if __name__ == '__main__':
    kit_main(make, clips, team='#A3262B')
