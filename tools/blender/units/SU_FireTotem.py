"""SU_FireTotem: carved orc totem with an iron fire bowl.  Bones: post (sways) - head (the upper beast) - jaw, bowl; cloth, feathers and bone strings hang on simulated chains."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, hard, mats, multi
from kit.main import kit_main

HB = 1.02      # the head bone turns here
def bone_(p0, p1, r, bind, mat, side=X, tris=44, name='bone'):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = np.linalg.norm(d); f = Field([-r * 2.1, -r * 1.7, -r * 1.2], [r * 2.1, r * 1.7, L + r * 1.2], r * .18); f.muscle([(0, 0, 0), (r * .06, 0, L * .5), (0, 0, L)], [r * .80, r * .50, r * .78], k=.001)
    for z, q in ((0, 1.), (L, .88)):
        for s in (1, -1): f.ball((s * r * .62 * q, 0, z), r * .74 * q, k=r * .35)
    return Part(name, f.mesh(mats=False).xf(frame(d, side), p0), bind, tris=tris, mat=mat, keep='all')

def make(draft=False):
    c = Character('SU_FireTotem', None, height=2.2, draft=draft, gradient=(.84, 1.05)); r = c.rig
    def carved(q, **k):      # weathered wood: soot under the bowl, red ochre and white in the carving
        o = mats.FN['wood'](q, **k); P = q.P; z = P[:, 2]; W = P + .010 * np.stack([noise(P * [1, 1, .3], .09, 61), noise(P * [1, 1, .3], .09, 67), z * 0], 1); gr = noise(W * [1, 1, .045], .0052, 71) * .6 + noise(W * [1, 1, .06], .013, 77) * .7; o['col'] = o['col'] * (1 + .24 * np.clip(gr, -1.6, 1.2))[:, None]; o['h'] = o['h'] + .0011 * gr; so = sstep(1.55, 1.90, z + .05 * fbm(P, .05, 3)) * .72; o['col'] = o['col'] * (1 - so[:, None]) + np.array([.065, .055, .05]) * so[:, None]; ck = np.exp(-(noise(P * [1, 1, .10], .020, 9) / .055) ** 2) * sstep(.2, 1., noise(P * [1, 1, .4], .08, 19)); o['col'] = o['col'] * (1 - .60 * ck[:, None]); o['h'] = o['h'] - .0045 * ck; return o
    def painted(col):
        def fn(q, **k): o = carved(q, **k); w = np.clip(.80 - .55 * sstep(.5, 1.4, fbm(q.P, .022, 3, .6, 5)) - .6 * np.clip(q.curv, 0, 1), 0, 1)[:, None]; sh = (.62 + .38 * q.ao)[:, None]; o['col'] = o['col'] * (1 - w) + mats.C(col) * sh * w; return o
        return fn
    wk = dict(col='#57463A', axis=(0, 0, 1), light='#A08B70', ring=.012); wood = c.mat(carved, **wk); red = c.mat(painted('#6E2A1C'), **wk); white = c.mat(painted('#C4B898'), **wk); black = c.mat(painted('#1C1614'), **wk)
    raw = c.mat(carved, col='#A2835C', axis=(0, 0, 1), light='#CDB48A', ring=.012); iron = c.mat('iron', col='#5C5E63', rust=.42); bright = c.mat('iron', col='#74777C', rough=.4, rust=.2); bone = c.mat('bone', col='#CBBB92', crack=1.2); tusk = c.mat('bone', col='#D0BF95', root=1); horn = c.mat('horn', col='#3C332C'); lea = c.mat('leather', col='#3A281C'); team = c.mat('cloth', team=1, wear=1., dirt=.8); dark = c.mat('plain', col='#120C0A'); stone = c.mat('stone', col='#66625B')
    def ember(q, **k):
        o = mats.FN['stone'](q, col='#2A2320'); f = sstep(-.2, 1.1, fbm(q.P, .030, 3, .6, 3) + .9 * np.clip(-q.curv, 0, 1) + .35 * np.clip(q.N[:, 2], 0, 1))[:, None]; o['emis'] = f * np.array([1., .36, .07]) * 1.1 + f ** 4 * np.array([.4, .40, .2]); o['col'] = o['col'] * (1 - f) + np.array([.9, .35, .10]) * f; return o
    coal = c.mat(ember)
    def eyefn(q, **k): f = (.55 + .45 * q.ao)[:, None]; return dict(col=np.array([1., .55, .16]) * f, rough=np.full(len(q.P), .5), metal=np.zeros(len(q.P)), h=np.zeros(len(q.P)), emis=np.array([1., .47, .10]) * f * 1.25)
    glow = c.mat(eyefn)
    r.add('hips', None, (0, 0, 0), (0, 0, .5), .2); r.add('post', 'hips', (0, 0, .30), (0, 0, HB), .2); r.add('head', 'post', (0, 0, HB), (0, 0, 1.75), .2); r.add('jaw', 'head', (0, -.06, 1.235), (0, -.3, 1.2), .1); r.add('bowl', 'head', (0, 0, 1.80), (0, 0, 2.05), .2)
    # ------------------------------------------------ the post: one trunk, two carved faces.  mats: 1 wood 2 red 3 white 4 black 5 glow
    h = .0062 if not draft else .009; f = Field([-.36, -.44, -.03], [.36, .34, 1.88], h); f.mir = True; N_ = dict(mir=False); rad = lambda z: np.interp(z, [0, .15, .6, 1.0, 1.75], [.205, .178, .160, .165, .172]); fr = lambda z: -rad(z)
    f.muscle([(0, 0, -.05), (.012, .004, .5), (-.006, 0, 1.1), (0, 0, 1.80)], [.205, .163, .166, .170], k=.001, mat=1, **N_)
    # upper beast: heavy brow, snout, open mouth, cheeks
    f.ell((0, -.045, 1.50), (.205, .185, .20), k=.06, mat=1, **N_)
    f.muscle([(0, -.215, 1.530), (.085, -.225, 1.570), (.175, -.150, 1.660), (.215, -.045, 1.70)], [.032, .040, .032, .014], k=.030, mat=1); f.muscle([(.020, -.205, 1.625), (.085, -.190, 1.660), (.150, -.125, 1.725)], [.010, .016, .008], k=.010, mat=2)                              # brows
    f.ell((.090, -.215, 1.475), (.062, .060, .044), rot(Y, -20), k=.012, mode='sub', mat=4); f.ell((.088, -.188, 1.474), (.041, .027, .0205), rot(Y, -20), k=.002, mat=5)          # sockets, burning eyes
    f.muscle([(0, -.19, 1.56), (0, -.255, 1.47), (0, -.300, 1.395)], [.036, .050, .066], k=.030, mat=1, **N_); f.ell((.040, -.325, 1.392), (.034, .040, .028), k=.012, mat=1); f.ell((.036, -.352, 1.378), (.016, .022, .015), k=.006, mode='sub', mat=4)
    for i in range(3): f.muscle([(0, -.262 - .014 * i, 1.485 - .030 * i), (.050, -.235 - .014 * i, 1.478 - .030 * i)], [.0055, .004], k=.006, mode='sub', mat=4)
    f.muscle([(.030, -.300, 1.345), (.105, -.245, 1.340), (.165, -.140, 1.330)], [.042, .040, .034], k=.022, mat=1); f.ell((.158, -.110, 1.420), (.062, .080, .056), k=.030, mat=1)      # upper lip, cheek
    f.op(lambda P: np.maximum(np.abs(P[..., 2] - 1.262 + .10 * np.abs(P[..., 0])) - .056, np.maximum(np.abs(P[..., 0]) - .135, P[..., 1] + .085)), A(0, -.5, 1.17), A(.16, -.08, 1.34), k=.012, mode='sub', mat=4, mir=False)      # mouth
    for i, x in enumerate((.026, .070, .108)): f.cone((x, -.268 + .30 * x ** 1.2, 1.318), (x, -.272 + .30 * x ** 1.2, 1.278 + .004 * i), .017, .006, k=.002, mat=3)
    for i in range(4): f.muscle([(.150 + .012 * i, -.150 + .028 * i, 1.52 - .012 * i), (.205, -.075 + .030 * i, 1.40 - .02 * i), (.178, -.030 + .028 * i, 1.28)], [.004, .0085, .004], k=.006, mode='sub', mat=2 if i % 2 else 4)     # mane strokes
    # neck ring, lower face (grim ancestor), feet with claws
    for z, rr, m_ in ((1.115, .185, 1), (1.060, .180, 2), (.690, .180, 1), (.640, .178, 2)): f.torus((0, 0, z), Z, rr - .009, .016, k=.008, mat=m_, mir=False)
    f.muscle([(0, -.158, .925), (.060, -.158, .945), (.135, -.100, .985)], [.022, .028, .018], k=.014, mat=1); f.ell((.062, -.170, .890), (.040, .034, .026), rot(Y, -10), k=.010, mode='sub', mat=4); f.ell((.062, -.146, .889), (.020, .014, .010), k=.002, mat=3)
    f.muscle([(0, -.165, .92), (0, -.195, .86), (0, -.205, .825)], [.020, .026, .034], k=.012, mat=1, **N_); f.muscle([(0, -.170, .765), (.060, -.158, .770), (.105, -.125, .790)], [.024, .022, .012], k=.008, mode='sub', mat=4); [f.box((x, -.158 + x * x * 2.4, .768 + x * .1), (.011, .014, .016), r=.004, k=.001, mat=3) for x in (.014, .044, .074)]
    f.muscle([(.105, -.150, .90), (.138, -.108, .83), (.120, -.110, .745)], [.010, .018, .010], k=.012, mat=1)
    for i in range(12):      # zigzag belt
        a0, a1 = (i + .0) / 12 * 2 * np.pi, (i + .5) / 12 * 2 * np.pi; q = lambda a, z: (np.sin(a) * rad(z) * .985, -np.cos(a) * rad(z) * .985, z)
        for u, v, z0, z1 in ((a0, a1, .455, .555), (a1, a0 + 2 * np.pi / 12, .555, .455)): f.muscle([q(u, z0), q((u + v) / 2, (z0 + z1) / 2), q(v, z1)], [.0115, .0125, .0115], k=.004, mode='sub', mat=2, mir=False)
    for z in (.415, .600): f.torus((0, 0, z), Z, rad(z) + .002, .0085, k=.004, mode='sub', mat=4, mir=False)
    for a in (-50, 0, 50, 130, 180, -130): t = np.radians(a); d = A(np.sin(t), -np.cos(t), 0); f.muscle([d * .15 + Z * .36, d * .215 + Z * .20, d * .275 + Z * .035], [.030, .052, .036], k=.022, mat=1, mir=False)      # roots
    # chevrons and dots on the back
    [f.cone((0, .172, zz), (.095, .148, zz + .075), .0125, k=.004, mode='sub', mat=2) for zz in (1.33, 1.41, 1.49)]; [f.ball((x, .170 - x * x * 2.6, z), .013, k=.004, mode='sub', mat=3) for x in (0, .055, .105) for z in (1.255, 1.655)]
    f.cut(A(0, 0, .0), -Z, k=.004); chis = lambda P: .0050 * np.abs(noise(P * [1, 1, .55], .038, 5)).clip(0, 1.4) - .003; f.displace(chis)      # chisel facets
    # the post breaks at a jagged line when the totem dies: stump and trunk are two closed bodies
    ma = np.array([0, wood, red, white, black, glow, raw]); nz = lambda P, k, o: noise(P.reshape(-1, 3) * [1, 1, 0], k, o).reshape(P.shape[:-1]); zc = lambda P: .300 + .030 * nz(P, .040, 8) + .030 * np.abs(nz(P, .018, 12)); bx = (A(-.36, -.44, -.03), A(.36, .34, 1.88)); full = f.copy(); st = f.copy(); st.op(lambda P: (P[..., 2] - zc(P)) * .6, *bx, k=.001, mode='int', mat=6, mir=False); f.op(lambda P: (zc(P) - P[..., 2]) * .6, *bx, k=.001, mode='int', mat=6, mir=False); q = st.mesh(); outer = lambda m: m.at.__setitem__('mat', np.where((m.at['mat'] == 6) & (full.at(m.V, 0.) > -.009), 1, m.at['mat'])); outer(q); q.at['mat'] = ma[q.at['mat']]; c.add(Part('stump', q, 'hips', tris=395, keep='all'))
    m = f.mesh(); outer(m); m.at['mat'] = ma[m.at['mat']]; wt = lambda V: (lambda k: {'post': 1 - k, 'head': k})(sstep(HB - .10, HB + .12, V[:, 2])); p = Part('trunk', m, wt, tris=1870, keep='all'); p.weight = lambda V: 1 + 1.6 * ((V[:, 1] < -.10) & (V[:, 2] > 1.16) & (V[:, 2] < 1.72)) + .4 * ((V[:, 1] < -.10) & (V[:, 2] > .72) & (V[:, 2] < 1.0)); p.zones = [(lambda q: (q[:, 1] < -.05) & (q[:, 2] > 1.15) & (q[:, 2] < 1.74), 1.5)]; c.add(p)
    # lower jaw: own bone, snaps when the totem fires
    j = Field([-.24, -.40, 1.06], [.24, .06, 1.34], .0050 if not draft else .008); j.mir = True; j.muscle([(.150, -.04, 1.235), (.135, -.165, 1.195), (.050, -.272, 1.182), (0, -.284, 1.182)], [.034, .044, .046, .046], k=.012, mat=1); j.ell((0, -.17, 1.180), (.12, .11, .028), k=.02, mat=4, mir=False); j.ell((0, -.300, 1.160), (.052, .030, .040), k=.02, mat=2, mir=False)
    for x in (.022, .060): j.cone((x, -.285 + .30 * x, 1.215), (x, -.290 + .3 * x, 1.254), .0155, .005, k=.002, mat=3)
    j.displace(chis); m = j.mesh(); m.at['mat'] = ma[m.at['mat']]; c.add(Part('jaw', m, 'jaw', tris=270, keep='all', dens=1.2))
    for s in (1, -1):
        c.add(hard.bar([(s * .100, -.235, 1.195), (s * .150, -.320, 1.230), (s * .172, -.350, 1.330), (s * .150, -.330, 1.430)], [.030, .029, .021, .002], 'jaw', f'tusk{s}', n=7, k=5, mat=tusk, keep='all'))
        c.add(hard.bar([(s * .165, .0, 1.660), (s * .285, -.010, 1.690), (s * .375, -.050, 1.790), (s * .365, -.105, 1.915)], [.050, .043, .029, .002], 'head', f'horn{s}', n=8, k=5, mat=horn, keep='all')); q = c.add(am.torus((s * .215, -.002, 1.671), unit(A(s, 0, .22)), .046, .011, 'head', 'hornring', iron, n=8, k=3))
    # ------------------------------------------------ fire bowl on three iron claws
    c.add(am.lathe([(.165, 1.725), (.200, 1.742), (.204, 1.790), (.165, 1.812)], 'head', 'crown', n=12, mat=team)); R = c.parts[-1]; R.dots(hard.rivet_ring((0, 0, 1.771), Z, .205, 12), .012, .008, bright); [R.line([(np.sin(t) * .205, -np.cos(t) * .205, zz + .006 * np.sin(5 * t + zz * 99)) for t in np.linspace(0, 6.284, 90)], .006, -.003) for zz in (1.757, 1.783)]
    b_ = c.add(am.lathe([(.075, 1.815), (.170, 1.838), (.235, 1.895), (.262, 1.965), (.274, 1.970), (.274, 1.992), (.244, 1.992), (.205, 1.925), (.0, 1.905)], 'bowl', 'bowl', n=15, mat=iron, hi_n=72)); b_.dots(hard.rivet_ring((0, 0, 1.946), Z, .254, 16), .0095, .006, bright); [b_.line([(np.sin(a) * rr, -np.cos(a) * rr, z) for rr, z in ((.172, 1.839), (.236, 1.895), (.260, 1.955))], .010, .003, bright) for a in np.arange(8) / 8 * 2 * np.pi]
    c.add(am.lathe([(.115, 1.800), (.085, 1.822)], 'head', 'stem', n=10, mat=iron, cap=False))
    for i in range(4):
        t = np.radians(45 + 90 * i); d = A(np.sin(t), -np.cos(t), 0); c.add(hard.bar([d * .185 + Z * 1.775, d * .265 + Z * 1.850, d * .312 + Z * 1.970, d * .290 + Z * 2.085, d * .245 + Z * 2.165], [.017, .021, .018, .013, .0015], 'bowl', f'claw{i}', n=5, k=5, mat=iron, up=np.cross(Z, d), flat=.8))
    g = np.random.default_rng(6); F = Field([-.25, -.25, 1.89], [.25, .25, 2.08], .0062); F.ell((0, 0, 1.930), (.225, .225, .050), k=.001, mat=1)
    for i in range(17): a = i * 2.4; q = .205 * np.sqrt((i + .4) / 17); F.ell((q * np.cos(a), q * np.sin(a), 1.985 - .9 * q * q + g.uniform(-.008, .010)), A(g.uniform(.030, .048), g.uniform(.024, .036), g.uniform(.022, .032)), np.linalg.qr(g.normal(size=(3, 3)))[0], k=.003, mat=1)
    c.add(Part('coals', F.mesh(mats=False), 'bowl', tris=205, mat=coal, keep='all')); [c.add(hard.bar([(np.cos(a) * .19, np.sin(a) * .19, 1.955), (np.cos(a + 2.7) * .10, np.sin(a + 2.7) * .10, 2.055)], [.022, .018], 'bowl', 'log', n=6, k=1, mat=coal, keep='all')) for a in (.4, 2.5, 4.6)]
    # ------------------------------------------------ ropes, bones, feathers
    for z, k in ((1.022, 1),):
        n = 26; C = [(np.sin(t) * .176, -np.cos(t) * .176, z + .004 * np.sin(3 * t + k)) for t in np.linspace(0, 2 * np.pi, n)]; q = c.add(hard.bar(C, [.0165], 'post', f'rope{k}', n=5, k=15, cap=False, mat=lea)); 
    def feather(p, d, L, w, bind, nrm, mt, i):
        d = unit(d); y = unit(np.asarray(nrm, float) - d * (np.asarray(nrm, float) @ d)); x = np.cross(d, y); P = np.array([(-.006, 0), (-.010, .12), (-w * .75, .25), (-w, .52), (-w * .72, .82), (0, 1.), (w * .66, .84), (w * .5, .70), (w * .92, .62), (w * .8, .30), (.010, .12), (.006, 0)]) * [1, L]; q = hard.slab(hard.smooth_poly(P, 3, (5, 7, 8)), bind, f'feather{i}', thick=.006, bevel=.006, edge=.0008, mat=mt, lo_step=L * .30, lo_inner=1., step=.008, simp=.010, warp=lambda q: np.c_[q[:, 0], q[:, 1], q[:, 2] - 1.2 * w * (q[:, 0] / w) ** 2 * .3 - .16 * L * (q[:, 1] / L) ** 2], keep='all').xf(np.stack([x, d, y], 1), np.asarray(p, float)); q.line([np.asarray(p) + d * L * t - y * (.16 * L * t * t - .003) for t in np.linspace(0, .95, 12)], .005, .002, tint=(1.5, 1.4, 1.2)); return q
    qu = c.mat('hair', col='#2A211C', light='#6B594A', size=.004); qw = c.mat('hair', col='#8D8270', light='#C9BEA6', size=.004); sides = {}
    for s in (1, -1):      # bone and feather strings under the horns
        n = f'str{"L" if s > 0 else "R"}'; top = A(s * .285, -.012, 1.655); r.chain(n, 'head', [top, top - Z * .20, top - Z * .42], stiff=.24, damp=.45, radius=.015, collide=False); w = lambda V, n=n: r.chain_weights(V, n, root_len=.02); c.add(hard.bar([top + Z * .03, top - Z * .15, top - Z * .30], [.006], w, 'cord', n=4, k=4, mat=lea)); c.add(am.torus(top + Z * .035, X, .046, .007, 'head', 'loop', lea, n=8, k=3))
        c.add(bone_(top - Z * .055 - X * .062, top - Z * .055 + X * .062, .0165, w, bone, Y, 44)); c.add(bone_(top - Z * .125 - X * .045, top - Z * .125 + X * .045, .0140, w, bone, Y, 44)) if s > 0 else c.add(ar.skull(top - Z * .150 - Y * .012, A(s * .2, -1, 0), Z, .050, w, bone, dark, kind='beast', tris=190))
        for i, (a, L) in enumerate(((-26, .24), (4, .29), (30, .23))): c.add(feather(top - Z * .225 + A(0, -.006 * i, 0), A(np.sin(np.radians(a)), -.06, -np.cos(np.radians(a))), L, .036, w, A(0, -1, 0), qw if i == 1 else qu, f'{n}{i}'))
    c.add(ar.skull((0, -.232, 1.005), A(0, -1, .05), Z, .082, 'post', bone, dark, kind='orc', tris=200)); [c.add(bone_((s * .10, -.185, 1.045), (s * .215, -.175, .945), .019, 'post', bone, Y, 44)) for s in (1, -1)]
    for i, a in enumerate((-32, -11, 11, 32)): t = np.radians(a); c.add(feather((np.sin(t) * .17, .150, 1.700), A(np.sin(t) * .9, .36, np.cos(t)), .34 - .03 * abs(i - 1.5), .046, 'head', A(0, 1, .2), qw if i in (1, 2) else qu, f'fan{i}'))
    # ------------------------------------------------ team cloth: two torn banners and a knotted sash
    for n, a, L, wd, sd, z in (('clA', 50, .62, .60, 4, .985), ('clB', -54, .50, .52, 7, .985), ('clC', 180, .72, .85, 11, .985)):
        t0 = np.radians(a); d = A(np.sin(t0), -np.cos(t0), 0); r.chain(n, 'post', [d * .195 + Z * z, d * .225 + Z * (z - L * .45), d * .245 + Z * (z - L)], stiff=.11, radius=.01, collide=False); ts = np.linspace(t0 - wd, t0 + wd, 7); ds = [A(np.sin(t), -np.cos(t), 0) for t in ts]; hem, us = cl.torn(3, .42, sd, .4); q = c.add(cl.panel([k * .190 + Z * (z + .010) for k in ds], unit(d * .12 - Z), lambda V, n=n: r.chain_weights(V, n, root_len=.04), L=L, name=n, nv=4, us=us, hem=hem, n_folds=1.7, depth=.020, flare=-.18, mat=team, out=ds, seed=sd, bulge=.02))
    C = [(np.sin(t) * (.190 + .006 * np.sin(5 * t)), -np.cos(t) * (.190 + .006 * np.sin(5 * t)), .998 + .010 * np.sin(2 * t)) for t in np.linspace(0, 2 * np.pi, 30)]; q = c.add(hard.bar(C, [.031], 'post', 'sash', n=6, k=14, cap=False, mat=team, flat=.62, up=Z)); [q.line([(np.sin(t) * .222, -np.cos(t) * .222, .998 + o + .012 * np.sin(4 * t + o * 90)) for t in np.linspace(0, 2 * np.pi, 80)], .007, -.004) for o in (-.014, .004, .020)]
    # wedged stones
    for i, (a, s_) in enumerate(((18, .085), (78, .070), (150, .080), (-95, .085), (-28, .060), (-155, .070))):
        t = np.radians(a); ff = Field([-.13] * 3, [.13] * 3, .006); g = np.random.default_rng(i + 2); ff.ell((0, 0, 0), A(1.05, .85, .70) * s_, rot(Z, 40 * i), k=0)
        for _ in range(9): n = unit(g.normal(size=3)); ff.cut(n * s_ * g.uniform(.50, .72), n, k=.003)
        c.add(Part(f'stone{i}', ff.mesh(mats=False).xf(t=A(np.sin(t) * .290, -np.cos(t) * .290, s_ * .26)), 'hips', tris=34, mat=stone))
    def band(P): a = np.arctan2(P[:, 0], -P[:, 1]) * .22; v = (P[:, 2] - .70) / .030; t = np.abs(((a / .040) % 1) - .5) * 2; return ((np.abs(v - (t * 1.1 - .55)) < .22) | (np.abs(np.abs(v) - 1.0) < .12)) * (1 - .85 * sstep(.4, 1.2, fbm(P, .045, 3, .6, 33)))
    for q in c.pick(['clA', 'clB', 'clC']): q.region(band, h=.0006, tint=(.40, .38, .36)); q.region(lambda P: sstep(.62, .40, P[:, 2] + .04 * fbm(P, .06, 3)) * .9, tint=(.58, .53, .48))
    c.meta['muzzle'] = [0, -.05, 2.10]; c.webp_q = dict(base=80, normal=70, orm=58); return c, None

def clips(c):
    M = lambda k, d, **q: multi.merge(c, multi.machine(c, k, d, **q), []); idle = {0: {'post': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0), 'bowl': (0, 0, 0)}, .5: {'post': (1.0, 1.4, 1.5), 'head': (1.2, 1.2, 3.0), 'jaw': (3, 0, 0), 'bowl': (-1, 1, 0)}, 1.0: {'post': (0, 0, 0), 'head': (.5, 0, 0), 'jaw': (6, 0, 0), 'bowl': (0, 0, 0)}, 1.5: {'post': (.8, -1.4, -1.5), 'head': (1.0, -1.2, -3.0), 'jaw': (3, 0, 0), 'bowl': (-1, -1, 0)}}
    att = {0: {'post': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0), 'bowl': (0, 0, 0), 'hips@': (0, 0, 0)}, .15: {'post': (-3, 0, -4), 'head': (-5, 0, -4), 'jaw': (-4, 0, 0), 'bowl': (3, 0, 0), 'hips@': (0, 0, -.015)}, .30: {'post': (-6.5, 0, -6), 'head': (-10, 0, -6), 'jaw': (-5, 0, 0), 'bowl': (6, 0, 0), 'hips@': (0, 0, -.025)}, .40: {'post': (8, 0, 2), 'head': (13, 0, 2), 'jaw': (30, 0, 0), 'bowl': (-4, 0, 0), 'hips@': (0, .02, .035)}, .48: {'post': (5, 0, 2), 'head': (6, 0, 1), 'jaw': (26, 0, 0), 'bowl': (-9, 0, 0), 'hips@': (0, 0, 0)}, .60: {'post': (-2.5, 0, 0), 'head': (-4, 0, 0), 'jaw': (8, 0, 0), 'bowl': (5, 0, 0)}, .75: {'post': (1.2, 0, 0), 'head': (1.8, 0, 0), 'jaw': (3, 0, 0), 'bowl': (-2, 0, 0)}, 1.0: {'post': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0), 'bowl': (0, 0, 0), 'hips@': (0, 0, 0)}}
    die = {0: {'post': (0, 0, 0), 'post@': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0), 'bowl': (0, 0, 0), 'bowl@': (0, 0, 0)}, .14: {'post': (-4, 3, 0), 'head': (-7, 0, 6), 'jaw': (30, 0, 0)}, .36: {'post': (11, -7, 0), 'post@': (0, .01, .005), 'head': (6, -6, -4), 'bowl': (-6, 4, 0), 'bowl@': (0, 0, 0)},
           .70: {'post': (72, -20, -8), 'post@': (0, .12, -.06), 'head': (7, -4, 0), 'jaw': (12, 0, 0), 'bowl': (12, 0, 0), 'bowl@': (0, .02, .02)}, .80: {'post': (88, -24, -10), 'post@': (0, .20, -.05), 'head': (0, 0, -3), 'jaw': (2, 0, 0), 'bowl': (-10, 24, 0), 'bowl@': (.03, .03, .09)}, .92: {'post': (84, -26, -14), 'post@': (0, .24, 0), 'head': (0, 0, -4), 'bowl': (4, 48, 0), 'bowl@': (.05, .05, .14)}, 1.05: {'post': (90, -27, -15), 'post@': (0, .25, -.05), 'head': (0, 0, -4), 'jaw': (0, 0, 0), 'bowl': (0, 58, 0), 'bowl@': (.05, .05, .15)}, 1.2: {'post': (90, -27, -15), 'post@': (0, .25, -.05)}}
    from kit import anim; fall = np.array([p.name != 'stump' and not p.name.startswith(('stone', 'cl', 'str', 'cord', 'feather', 'bone')) for p in c.parts])[c.part_v]; bw = np.array([p.name in ('bowl', 'coals', 'log') or p.name.startswith('claw') for p in c.parts])[c.part_v]
    for _ in range(4):      # rest exactly on the ground: trunk and bowl are lifted or lowered to the floor after the impact
        cp = M(die, 1.2)
        for t in (.80, .92, 1.05, 1.2):
            z = anim.skin(c, cp, int(round(t * 30)))[:, 2]; die[t]['post@'] = tuple(np.array(die[t]['post@']) - A(0, 0, z[fall & ~bw].min() - (.03 if t == .92 else 0))); lz = z[bw].min(); die[t]['bowl@'] = tuple(np.array(die[t].get('bowl@', die[1.05]['bowl@'])) + A(0, min(lz, .0), 0))
    return {'idle': M(idle, 2., loop=True), 'walk': M(idle, 2., loop=True), 'attack': M(att, 1.), 'death': M(die, 1.2)}
if __name__ == '__main__': kit_main(make, clips, team='#A3262B')
