"""kit.quad: four-legged animals (horse, boar, mammoth): joints, sculpture, rig, gaits, and riders.
q = Quad('horse', W=1.62)            W = height at the withers in metres
q = Quad('horse', W, rider=b)        placed under the rider's seat; call q.mount(c) after the rider's Character exists.
Bones carry the prefix m_ : m_hips m_spine m_chest m_neck m_neck2 m_head, front legs m_farm m_ffore m_fcan m_fhoof .L/.R, rear legs m_thigh m_shin m_rcan m_rhoof .L/.R, chain mtail (and mtrunk).
q.P(x, y, z) = point in units of W (y < 0 is the front)."""
import numpy as np
from .core import *
from .sdf import Field
from .part import Part
from . import anim
from .anim import _ik, _arc, _chains, _settle, _basis, Clip, q_from, Solver, track

KINDS = {
 'horse': dict(hips=(0, .30, .86), spine=(0, .06, .86), chest=(0, -.20, .84), neck=(0, -.36, .88), neck2=(0, -.50, 1.05), head=(0, -.615, 1.21), muzzle=(0, -.86, .97), farm=(.085, -.33, .70), ffore=(.105, -.27, .53), fcan=(.10, -.29, .30), fhoof=(.10, -.29, .085), ftoe=(.10, -.35, .0), thigh=(.085, .30, .80), shin=(.115, .20, .54), rcan=(.10, .40, .36), rhoof=(.10, .355, .085), rtoe=(.10, .30, .0),
               tail=[(0, .47, .90), (0, .56, .82), (0, .60, .66), (0, .61, .50), (0, .60, .34)], seat=(0, -.05, .985), girth=.185, limb=.055),
 'boar': dict(hips=(0, .40, .68), spine=(0, .10, .72), chest=(0, -.22, .72), neck=(0, -.44, .70), neck2=(0, -.52, .68), head=(0, -.60, .66), muzzle=(0, -1.08, .42), farm=(.15, -.34, .54), ffore=(.18, -.28, .36), fcan=(.175, -.32, .19), fhoof=(.175, -.32, .065), ftoe=(.175, -.38, .0), thigh=(.14, .42, .60), shin=(.17, .34, .38), rcan=(.16, .49, .23), rhoof=(.16, .46, .065), rtoe=(.16, .40, .0),
              tail=[(0, .64, .74), (0, .72, .68), (0, .74, .56)], seat=(0, .02, 1.0), girth=.27, limb=.07),
 'mammoth': dict(hips=(0, .36, .70), spine=(0, .08, .74), chest=(0, -.20, .74), neck=(0, -.38, .78), neck2=(0, -.46, .82), head=(0, -.53, .84), muzzle=(0, -.78, .60), farm=(.17, -.27, .58), ffore=(.195, -.23, .36), fcan=(.19, -.25, .17), fhoof=(.19, -.25, .055), ftoe=(.19, -.32, .0), thigh=(.15, .36, .58), shin=(.175, .30, .34), rcan=(.17, .36, .16), rhoof=(.17, .355, .055), rtoe=(.17, .30, .0),
                 tail=[(0, .56, .74), (0, .63, .62), (0, .65, .46)], trunk=[(0, -.755, .70), (0, -.835, .56), (0, -.865, .40), (0, -.87, .25), (0, -.90, .13)], seat=(0, .06, 1.03), girth=.29, limb=.095),
}
AXIAL = ['m_hips', 'm_spine', 'm_chest', 'm_neck', 'm_neck2', 'm_head']
LEGS = {'F': ('m_farm.', 'm_ffore.', 'm_fcan.', 'm_fhoof.'), 'R': ('m_thigh.', 'm_shin.', 'm_rcan.', 'm_rhoof.')}

class Quad:
    def __init__(s, kind='horse', W=1.62, rider=None, bulk=1., **over):
        s.kind, s.W, s.bulk = kind, W, bulk; s.rider = rider is not None; s.k = k = dict(KINDS[kind]); k.update(over); s.at = np.zeros(3); st = np.array(k['seat'])
        if rider is not None: s.at = A(0, rider.J['hips'][1] + .01 - st[1] * W, .478 * rider.H - st[2] * W)      # seat meets the rider's crotch; Character.lift undoes this at export
        s.J = {}
        for n, v in k.items():
            if isinstance(v, tuple) and n != 'seat':
                if v[0] == 0: s.J[n] = s.P(*v)
                else: s.J[n + '.L'] = s.P(*v); s.J[n + '.R'] = s.P(-v[0], v[1], v[2])
        s.f = None
    def P(s, x, y, z): return s.at + A(x, y, z) * s.W
    # ------------------------------------------------------------------ sculpture
    def sculpt(s, h=None, skin=1, hoof=2, eye=250, mouth=252, tusk=251, shaggy=1.):
        "Field of the animal.  mat ids like the humanoid head: 250 eye, 251 tusk, 252 mouth (use c.alias)"
        W = s.W; h = h or .0052 * W; f = s.f = Field(s.P(-.62 if s.kind == 'mammoth' else -.45, -1.32, -.02), s.P(.62 if s.kind == 'mammoth' else .45, .72, 1.52), h); f.mir = True; getattr(s, '_' + s.kind)(f, skin, hoof, eye, mouth, tusk)
        if s.kind != 'horse' and shaggy: s._shag(f, shaggy)
        f.cut(s.P(0, 0, .0005), -Z, k=.002); return f
    def _t(s, f, m):
        P, W, B = s.P, s.W, s.bulk; M = lambda pts, r, k=.03, mir=None, **kw: f.muscle([P(*p) for p in pts], np.asarray(r, float) * W * (B if kw.pop('b', 1) else 1), k=k * W, **{'mat': m, 'n': 30, **({} if mir is None else {'mir': mir}), **kw}); Ee = lambda c, r, R=None, k=.03, mir=None, **kw: f.ell(P(*c), np.asarray(r, float) * W, R, k=k * W, **{'mat': m, **({} if mir is None else {'mir': mir}), **kw}); return M, Ee
    def _legs(s, f, m, hoof, r):
        "r = radii table front: elbow, knee, cannon, fetlock; rear: stifle, hock, cannon, fetlock"
        M, Ee = s._t(f, m); k = s.k
        for (a, b, c, t), q in (((k['ffore'], k['fcan'], k['fhoof'], k['ftoe']), r[0]), ((k['shin'], k['rcan'], k['rhoof'], k['rtoe']), r[1])):
            a, b, c, t = map(np.array, (a, b, c, t)); M([a, a * .55 + b * .45 + A(.004, -.006 if q is r[0] else .012, 0), b], [q[0], q[0] * .82, q[1]], k=.02); Ee(b, (q[1] * 1.08, q[1] * 1.18, q[1] * 1.25), k=.012); M([b, (b + c) / 2, c], [q[1] * .86, q[2], q[2] * 1.02], k=.014); Ee(c, (q[3], q[3] * 1.12, q[3] * .95), k=.012)
            if s.kind == 'horse':
                y = t - c; M([c, c + y * .55 + A(0, 0, .01)], [q[3] * .86, q[3] * .92], k=.01); top = c + y * .52 + A(0, 0, -.004); f.cone(s.P(*top), s.P(top[0], t[1] + .012, .012), q[3] * 1.06 * s.W, q[3] * 1.62 * s.W, k=.002 * s.W, mat=hoof)
            elif s.kind == 'boar':
                for x in (-.4, .4): f.muscle([s.P(c[0] + x * q[3], c[1] - .012, .055), s.P(c[0] + x * q[3] * 1.25, t[1] + .012, .024), s.P(c[0] + x * q[3] * 1.1, t[1] - .024, .006)], np.array([.75, .62, .30]) * q[3] * s.W, k=.003 * s.W, mat=hoof)
                Ee(c + A(0, .035, -.012), (.016, .016, .014), k=.004, mat=hoof)
            else:
                M([c, c * [1, 1, 0] + A(0, -.006, .03)], [q[3], q[3] * 1.14], k=.02)
                for an in (-52, -20, 12, 44): d = rot(Z, an) @ FRONT; e = c * [1, 1, 0] + d * q[3] * 1.06; f.ell(s.P(e[0], e[1], .026), np.array([.021, .016, .027]) * s.W, rot(Z, an), k=.004 * s.W, mat=hoof)
    def _horse(s, f, m, hoof, eye, mouth, tusk):
        M, Ee = s._t(f, m); P, W = s.P, s.W; C = dict(mir=False)
        M([(0, -.30, .72), (0, -.08, .70), (0, .16, .715), (0, .34, .75)], [.165, .190, .180, .150], k=.05, **C); M([(0, -.24, .90), (0, .0, .86), (0, .24, .885), (0, .42, .86)], [.085, .095, .11, .075], k=.08, **C)      # barrel, back
        Ee((0, -.385, .67), (.115, .085, .12), k=.05, **C); Ee((.058, -.415, .665), (.060, .055, .078), k=.022)                                               # breast
        M([(.050, -.19, .925), (.100, -.27, .79), (.105, -.36, .66)], [.050, .088, .070], k=.028); M([(.10, -.33, .69), (.118, -.265, .60), (.108, -.275, .50)], [.062, .068, .046], k=.022)     # shoulder blade, upper arm
        M([(.07, .20, .90), (.105, .33, .80), (.115, .40, .68), (.112, .37, .56)], [.075, .112, .098, .055], k=.03); M([(.085, .26, .82), (.128, .22, .66), (.118, .205, .55)], [.075, .085, .058], k=.025); M([(.112, .37, .62), (.110, .32, .50), (.10, .385, .39)], [.075, .064, .034], k=.03)       # quarters, thigh, gaskin
        s._legs(f, m, hoof, ((.052, .034, .0235, .031), (.050, .036, .0255, .032)))
        M([(0, -.22, .90), (0, -.38, 1.00), (0, -.50, 1.135), (0, -.585, 1.245)], [.085, .090, .078, .060], k=.06, flat=.62, up=X, **C); M([(0, -.33, .76), (0, -.45, .92), (0, -.55, 1.075), (0, -.615, 1.165)], [.130, .100, .078, .062], k=.06, flat=.70, up=X, **C); M([(.045, -.38, .74), (.050, -.47, .93), (.040, -.575, 1.12)], [.045, .036, .024], k=.03)
        # head
        M([(0, -.615, 1.235), (0, -.70, 1.150), (0, -.80, 1.035), (0, -.865, .965)], [.068, .066, .050, .047], k=.02, flat=.82, up=X, **C); Ee((.030, -.650, 1.145), (.036, .070, .078), rot(X, 40), k=.022); Ee((0, -.865, .955), (.043, .050, .048), k=.02, **C); M([(.0, -.70, 1.085), (0, -.79, .975), (0, -.845, .925)], [.040, .030, .026], k=.03, flat=.8, up=X, **C)
        Ee((.052, -.700, 1.180), (.018, .026, .018), rot(X, 42), k=.012); f.ball(P(.0535, -.704, 1.176), .0135 * W, k=.001, mat=eye); Ee((.030, -.900, .975), (.010, .016, .012), k=.006, mode='sub', mat=mouth); M([(.048, -.72, 1.13), (.040, -.80, 1.05), (.036, -.85, 1.0)], [.006, .009, .004], k=.012, b=0); M([(.040, -.80, .945), (.028, -.872, .925), (0, -.898, .925)], [.004, .005, .005], k=.006, mode='sub', mat=mouth, b=0)
        f.muscle([P(.036, -.600, 1.285), P(.046, -.605, 1.335), P(.040, -.622, 1.392)], np.array([.021, .023, .004]) * W, flat=.55, up=unit(A(.5, -.8, 0)), k=.010 * W, mat=m); f.muscle([P(.044, -.622, 1.31), P(.048, -.622, 1.345)], np.array([.010, .008]) * W, flat=.6, up=unit(A(.5, -.8, 0)), k=.006 * W, mode='sub', mat=mouth)
    def _boar(s, f, m, hoof, eye, mouth, tusk):
        M, Ee = s._t(f, m); P, W = s.P, s.W; C = dict(mir=False)
        M([(0, -.36, .60), (0, -.10, .57), (0, .20, .56), (0, .44, .56)], [.245, .275, .262, .21], k=.06, **C); M([(0, -.40, .78), (0, -.18, .85), (0, .10, .80), (0, .44, .68)], [.15, .165, .15, .13], k=.10, **C)
        M([(.10, -.18, .84), (.17, -.28, .66), (.175, -.31, .46)], [.10, .135, .085], k=.04); M([(.09, .30, .70), (.165, .42, .58), (.170, .38, .40)], [.12, .155, .085], k=.04); M([(.165, .44, .46), (.165, .47, .30)], [.085, .05], k=.03)
        s._legs(f, m, hoof, ((.075, .052, .043, .050), (.070, .050, .042, .050)))
        M([(0, -.38, .72), (0, -.56, .68), (0, -.72, .62)], [.225, .215, .180], k=.06, **C); M([(0, -.62, .70), (0, -.80, .575), (0, -.96, .475), (0, -1.06, .425)], [.150, .115, .088, .078], k=.05, **C); Ee((.105, -.68, .555), (.085, .12, .105), k=.05); M([(0, -.70, .50), (0, -.86, .40), (0, -.99, .355)], [.12, .080, .058], k=.05, **C)      # skull, snout, cheeks, jaw
        f.cyl(P(0, -1.085, .420), P(0, -1.120, .408), .082 * W, k=.012 * W, mat=mouth, mir=False) if False else Ee((0, -1.100, .418), (.080, .026, .070), rot(X, 14), k=.010, **C); Ee((.030, -1.128, .420), (.014, .020, .020), k=.006, mode='sub', mat=mouth)
        M([(.030, -.80, .70), (.095, -.775, .665), (.140, -.70, .625)], [.030, .042, .028], k=.025); f.ball(P(.100, -.792, .620), .0225 * W, k=.001, mat=eye); M([(.060, -.835, .625), (.105, -.825, .600), (.135, -.785, .600)], [.008, .012, .008], k=.012)
        M([(.100, -.76, .435), (.085, -.93, .395), (.050, -1.045, .378), (0, -1.06, .376)], [.006, .010, .009, .009], k=.008, mode='sub', mat=mouth, b=0)
        f.muscle([P(.070, -.955, .372), P(.150, -1.02, .400), P(.195, -1.03, .500), P(.170, -1.005, .615)], np.array([.036, .036, .025, .004]) * W, k=.006 * W, mat=tusk); f.muscle([P(.060, -1.00, .435), P(.115, -1.055, .455), P(.125, -1.07, .515)], np.array([.022, .020, .003]) * W, k=.005 * W, mat=tusk)
        for i in range(4): f.cone(P(.088 - .014 * i, -.90 - .038 * i, .385), P(.090 - .014 * i, -.905 - .038 * i, .420), .010 * W, .002 * W, k=.001 * W, mat=tusk)
        f.muscle([P(.120, -.58, .80), P(.185, -.575, .875), P(.225, -.60, .965)], np.array([.050, .062, .006]) * W, flat=.40, up=unit(A(.55, -.8, 0)), k=.02 * W, mat=m); f.muscle([P(.150, -.605, .83), P(.195, -.605, .89)], np.array([.024, .022]) * W, flat=.5, up=unit(A(.55, -.8, 0)), k=.012 * W, mode='sub')
    def _mammoth(s, f, m, hoof, eye, mouth, tusk):
        M, Ee = s._t(f, m); P, W = s.P, s.W; C = dict(mir=False)
        M([(0, -.30, .64), (0, -.04, .60), (0, .22, .60), (0, .40, .60)], [.265, .300, .285, .23], k=.07, **C); M([(0, -.32, .84), (0, -.14, .865), (0, .10, .80), (0, .40, .70)], [.15, .175, .17, .14], k=.10, **C)
        M([(.12, -.16, .82), (.185, -.23, .62), (.190, -.24, .42)], [.12, .150, .110], k=.05); M([(.12, .28, .70), (.18, .35, .54), (.175, .32, .38)], [.13, .160, .105], k=.05); s._legs(f, m, hoof, ((.098, .086, .080, .090), (.094, .084, .080, .088)))
        M([(0, -.34, .78), (0, -.48, .82)], [.23, .21], k=.06, **C); Ee((0, -.565, .87), (.165, .165, .205), k=.06, **C); Ee((0, -.55, 1.02), (.115, .115, .100), k=.07, **C); M([(0, -.66, .84), (0, -.745, .72), (0, -.80, .60)], [.125, .105, .088], k=.05, **C)
        M([(0, -.76, .70), (0, -.835, .56), (0, -.865, .40), (0, -.87, .25), (0, -.90, .13), (0, -.945, .085)], [.092, .078, .062, .050, .042, .036], k=.03, **C)
        for i in range(15): t = i / 14; q = catmull([A(0, -.76, .70), A(0, -.835, .56), A(0, -.865, .40), A(0, -.87, .25), A(0, -.90, .13)], 15)[i]; f.torus(P(*q), unit(A(0, -.2 + .1 * t, -1)), (.089 - .045 * t) * W, .0035 * W, k=.010 * W, mat=m, mir=False)
        M([(0, -.62, .66), (0, -.72, .54)], [.10, .055], k=.05, **C); Ee((.125, -.655, .845), (.045, .06, .05), k=.04, mode='sub', mat=None); f.ball(P(.128, -.672, .835), .017 * W, k=.001, mat=eye); M([(.08, -.735, .885), (.135, -.700, .880), (.155, -.62, .860)], [.022, .028, .020], k=.03); M([(.10, -.715, .815), (.142, -.67, .812)], [.012, .012], k=.012)
        f.muscle([P(.085, -.70, .665), P(.150, -.80, .54), P(.225, -.955, .430), P(.265, -1.120, .440), P(.225, -1.225, .560), P(.150, -1.250, .680)], np.array([.050, .048, .044, .037, .026, .004]) * W, k=.012 * W, mat=tusk); f.torus(P(.105, -.735, .625), unit(A(.40, -.62, -.70)), .050 * W, .012 * W, k=.02 * W, mat=m)
        f.muscle([P(.165, -.50, .93), P(.265, -.47, .90), P(.315, -.44, .78), P(.285, -.445, .66)], np.array([.060, .105, .095, .030]) * W, flat=.20, up=unit(A(.45, -.9, .1)), k=.025 * W, mat=m)
    def _shag(s, f, k):
        "hair clumps that run back and down; longer at the belly"
        W = s.W; big = s.kind == 'mammoth'; head = s.J['neck2'][1]
        def d(P):
            q = (P - s.at) / W; z = q[..., 2]; body = sstep(.05, .16, z) * (1 - .80 * sstep(-.60, -.72, q[..., 1])) * (1 - .9 * sstep(.20, .25, np.abs(q[..., 0])) * (q[..., 1] < -.40) * (z > .6) * big); wx = noise(q, .16, 3) * .030; wz = noise(q, .13, 5) * .030; a = q[..., 1] * .9 + np.abs(q[..., 0]) * .8 + wx; v = -z + q[..., 1] * .35 + wz; h = 0       # locks: every one rises toward its tip and drops there, neighbours are staggered
            for o, (w, L) in enumerate(((.048, .17), (.036, .125)) if big else ((.040, .13), (.030, .095))):
                c = a / w + o * .5; i = np.floor(c); u = (c - i) * 2 - 1; t = v / L + (np.sin(i * 12.99 + o * 7) * 43758.5453) % 1; t = t - np.floor(t); tip = 1 - .22 * (1 - u * u); lk = np.clip(t / .78, 0, 1) ** .8 * (1 - np.abs(u) ** 2.2 * .75) * sstep(1.0, .86, t + .20 * u * u); h = np.maximum(h, lk * (1 - .25 * o))
            return ((h - .35) * (.021 if big else .015) - noise(q, .09, 9) * .006) * W * k * body
        f.displace(d)
    def weights_src(s): return None
    # ------------------------------------------------------------------ tufts: silhouette fur
    def tufts(s, mat, rows=None, L=None, w=None, seed=0, tris=None):
        "separate pointed fur strands along the spine, neck and belly (boar, mammoth) or mane, forelock, tail (horse)"
        from .hard import bar; from .core import catmull; g = np.random.default_rng(seed); W = s.W; out = []; K = s.kind
        def row(name, pts, dirs, L, w, n, bind, jitter=.15, flat=2.0, curl=.25, k=2):
            C = catmull([s.P(*p) for p in pts], 60); D = unit(catmull(np.array(dirs, float), 60)); H = []; Lo = []
            for i in range(n):
                j = int((i + .5) / n * 59)
                if s.rider and name in ('mane', 'crest') and abs(C[j][1] - s.P(*s.k['seat'])[1]) < .17 * W and K != 'horse': continue
                d = unit(D[j] + g.normal(size=3) * jitter); q = L * W * g.uniform(.75, 1.2); p = C[j]; up = X if abs(C[j][0]) < .02 else unit(A(C[j][0], 0, 0)); t = bar([p - d * q * .18, p + d * q * .25, p + d * q * .65 - Z * q * curl * .3, p + d * q - Z * q * curl], np.array([.8, 1., .62, .04]) * w * W * .30, 'x', 'x', n=4, k=k + 1, flat=flat, up=up, hi_n=10, mat=mat, cap=False); H.append(t.hi); Lo.append(t.lo)
            for i, m in enumerate(Lo): m.UV = m.UV + [i * 1., 0]; m.chart = np.full(len(m.F), i)
            out.append(Part(name, join(H), bind, lo=join(Lo), dens=.7, keep='all'))
        sk = 'skin:m_'
        if K == 'boar':
            row('mane', [(0, -.66, .86), (0, -.40, .95), (0, -.12, 1.02), (0, .20, .94), (0, .50, .80)], [(0, .5, 1), (0, .6, 1), (0, .8, .9), (0, 1, .6), (0, 1, .3)], .21, .062, 26, sk, curl=.12); [row(f'belly{i}', [(x, -.40, .40), (x * 1.25, -.05, .34), (x * 1.1, .34, .38)], [(x, .3, -1)] * 3, .19, .066, 15, sk) for i, x in enumerate((.15, -.15))]; [row(f'flank{i}', [(x * .8, -.50, .80), (x, -.30, .72), (x * 1.02, .05, .70), (x, .40, .66)], [(x * 1.2, .8, -.9)] * 4, .17, .085, 16, sk, jitter=.12) for i, x in enumerate((.235, -.235))]; [row(f'low{i}', [(x * .95, -.36, .58), (x * 1.05, .0, .54), (x, .42, .52)], [(x * 1., .6, -1)] * 3, .17, .085, 14, sk, jitter=.12) for i, x in enumerate((.262, -.262))]; row('chin', [(.10, -.66, .42), (0, -.74, .36), (-.10, -.66, .42)], [(0, .2, -1)] * 3, .17, .055, 9, 'm_head')
            row('tailtuft', [s.k['tail'][-1], tuple(np.array(s.k['tail'][-1]) + [0, .01, -.04])], [(0, .2, -1)] * 2, .12, .05, 3, lambda V: {'mtail2': np.ones(len(V))})
        elif K == 'mammoth':
            [row(f'belly{i}', [(x, -.44, .42), (x * 1.3, -.10, .34), (x * 1.25, .20, .34), (x, .48, .40)], [(x * .4, .15, -1)] * 4, .24, .085, 20, sk) for i, x in enumerate((.20, -.20))]; row('crest', [(0, -.62, 1.10), (0, -.48, 1.09), (0, -.30, 1.02), (0, -.05, 1.03)], [(0, .5, 1), (0, .9, .8), (0, 1, .5), (0, 1, .25)], .17, .10, 16, sk, curl=.25); [row(f'flank{i}', [(x, -.34, .60), (x * 1.12, 0, .56), (x, .36, .56)], [(x * .8, .25, -1)] * 3, .21, .09, 16, sk) for i, x in enumerate((.262, -.262))]
            [row(f'skirt{S}{i}', [(k[0] + .085 * np.sin(a), k[1] - .085 * np.cos(a), .20) for a in np.linspace(0, 5.6, 5)], [(np.sin(a) * .3, -np.cos(a) * .3, -1) for a in np.linspace(0, 5.6, 5)], .145, .085, 9, bn + S, jitter=.12) for S, sx in (('L', 1), ('R', -1)) for i, (k, bn) in enumerate(((np.array(s.k['fcan']) * [sx, 1, 1], 'm_fcan.'), (np.array(s.k['rcan']) * [sx, 1, 1], 'm_rcan.')))]
        else:
            row('mane', [(0, -.62, 1.31), (0, -.54, 1.245), (0, -.42, 1.115), (0, -.26, .985)], [(.8, .45, -.25), (.9, .4, -.5), (.9, .35, -.7), (.9, .3, -.8)], .20, .085, 20, sk, jitter=.14, curl=.55); row('forelock', [(0, -.635, 1.315), (0, -.65, 1.30)], [(.1, -1, -.6), (-.15, -1, -.7)], .13, .045, 3, 'm_head', curl=.5)
            T = [s.P(*p) for p in s.k['tail']]; from .hard import bar as B; R = lambda V: s._rig.chain_weights(V, 'mtail', .02); out.append(B(T, np.array([.024, .046, .052, .040, .006]) * W, R, 'tail', n=7, k=6, flat=.75, up=X, mat=mat))
        return out
    # ------------------------------------------------------------------ rig
    def bones(s, r, parent=None):
        "adds the animal's bones to Rig r"
        J, W, k = s.J, s.W, s.k; s._rig = r; l = k['limb']; g = k['girth']; ax = ['hips', 'spine', 'chest', 'neck', 'neck2', 'head', 'muzzle']; rad = [g, g, g, g * .62, g * .52, g * .50]
        for i, n in enumerate(ax[:-1]): r.add('m_' + n, None if i == 0 else 'm_' + ax[i - 1], J[n], J[ax[i + 1]], rad[i] * W)
        for S in 'LR':
            for nm, pa, ks in (('F', 'm_chest', ('farm', 'ffore', 'fcan', 'fhoof', 'ftoe')), ('R', 'm_hips', ('thigh', 'shin', 'rcan', 'rhoof', 'rtoe'))):
                for i in range(4): r.add(f'm_{ks[i]}.{S}', pa if i == 0 else f'm_{ks[i-1]}.{S}', J[f'{ks[i]}.{S}'], J[f'{ks[i+1]}.{S}'], [l * 1.7, l * 1.0, l * .75, l * .8][i] * W)
        r.chain('mtail', 'm_hips', [s.P(*p) for p in k['tail']], stiff=.45 if s.kind == 'horse' else .6, radius=.02 * W, collide=False)
        if 'trunk' in k: r.chain('mtrunk', 'm_head', [s.P(*p) for p in k['trunk']], stiff=.72, radius=.04 * W, collide=False)
        return r
    def mount(s, c):
        "joins animal and rider: bones, common root, lift at export.  Call before parts of the animal are added"
        c.quad = s; c.lift = -s.at; c.Hz = float(max((c.body.J['crown'][2] if c.body is not None else 0) - s.at[2], s.P(0, 0, 1.2)[2] - s.at[2])); s.bones(c.rig)
        if 'hips' in c.rig.parent: c.rig.parent['hips'] = 'm_spine'; c.rig.sort()
        return s
    def part(s, c, skin_mats, tris=4000, h=None, dens=.8, name='beast', shaggy=1., head_dens=1.35, **kw):
        "sculpts and adds the body.  skin_mats = dict(skin=, hoof=, eye=, mouth=, tusk=) material ids"
        m_ = skin_mats; f = s.sculpt(h=(h or .0052 * s.W) * (1.5 if c.draft else 1), skin=m_['skin'], hoof=m_['hoof'], eye=m_['eye'], mouth=m_['mouth'], tusk=m_.get('tusk', m_['skin']), shaggy=shaggy); m = f.mesh(); s.pattern(m); p = Part(name, m, 'skin:m_', tris=tris, dens=dens, group=1); p.src = m; p.keep = 'cull'; y0 = s.J['neck2'][1]; p.zones = [(lambda q: q[:, 1] < y0, head_dens)]; p.weight = lambda V: 1 + (.9 if s.kind == 'horse' else 1.6) * (V[:, 1] < y0) + .9 * (V[:, 2] < s.at[2] + .40 * s.W); c.add(p); return p
    def pattern(s, m):
        "coordinates for hair: v along the hair (down and back), u around"
        q = (m.V - s.at); n = m.N; m.set(uv=np.stack([q[:, 0] * .4 + q[:, 1] * np.abs(n[:, 0]) + q[:, 0] * np.abs(n[:, 2]), q[:, 2] + q[:, 1] * .4], 1)); return m
    # ------------------------------------------------------------------ pose
    def pose(s, r, ch, f, W, P):
        "fills W (rotations) and P (positions) for the animal bones"
        k = s.W; E = lambda n: euler(*ch[n][f]) if n in ch else np.eye(3); h = ch['hips'][f] if 'hips' in ch else np.zeros(3); W['m_hips'] = E('hipr'); P['m_hips'] = r.pos['m_hips'] + A(h[0], -h[1], h[2]) * k; pv = s.P(0, .0, .72)
        # turn around the middle of the body, not around the pelvis
        P['m_hips'] = P['m_hips'] + (r.pos['m_hips'] - pv) @ (W['m_hips'].T - np.eye(3)); 
        def put(n, R): p = r.parent[n]; W[n] = R; P[n] = P[p] + W[p] @ (r.pos[n] - r.pos[p])
        for n in AXIAL[1:]: put(n, W[r.parent[n]] @ E(n[2:]))
        free = ch['free'][f][0] if 'free' in ch else 0.
        for S in 'LR':
            for g in 'FR':
                a, b, c, d = (x + S for x in LEGS[g]); o = ch[g + S][f]; put(a, W[r.parent[a]]); root = P[a]; ground = r.pos[d] + A(0, -o[0], o[1]) * k; B = W[r.parent[a]]; att = root + B @ (r.pos[d] - r.pos[a] + A(0, -o[0], o[1]) * k); tgt = ground * (1 - free) + att * free; Rf = B if free > .5 else np.eye(3)
                Rc = Rf @ rot(X, o[2]); kn = tgt - Rc @ (r.pos[d] - r.pos[c]); pole = (B @ Y) if g == 'F' else (B @ -Y); Ra, Rb = _ik(r.pos[a], r.pos[b], r.pos[c], root, kn, pole, Y if g == 'F' else -Y); W[a] = Ra; put(b, Rb); put(c, _arc(Rb @ (r.pos[d] - r.pos[c]), tgt - P0c) @ Rb if False else _aim(Rb, r.pos[d] - r.pos[c], tgt - (P[b] + Rb @ (r.pos[c] - r.pos[b])))); put(d, Rf @ rot(X, o[3]))
        return W, P
def _aim(R, v0, v1): return _arc(R @ v0, v1) @ R

# ---------------------------------------------------------------------- gaits and clips of the animals
GAITS = {   # phase offsets RL RR FL FR, duty, lift, cycle time for W = 1.6
 'walk': dict(ph=dict(RL=0, RR=.5, FL=.25, FR=.75), duty=.62, lift=.10, T=1.15, amp=.62), 'trot': dict(ph=dict(RL=0, RR=.5, FL=.5, FR=0), duty=.42, lift=.15, T=.68, amp=.60), 'gallop': dict(ph=dict(RL=0, RR=.13, FL=.40, FR=.55), duty=.27, lift=.24, T=.62, amp=.72), 'heavy': dict(ph=dict(RL=0, RR=.5, FL=.22, FR=.72), duty=.64, lift=.085, T=1.5, amp=.44)}
def gait(q, speed, kind=None, fps=30):
    "-> channels, seconds, real speed; hooves planted without sliding"
    from scipy.interpolate import PchipInterpolator as PC
    kind = kind or {'horse': 'gallop', 'boar': 'trot', 'mammoth': 'heavy'}[q.kind]; G = GAITS[kind]; T = round(G['T'] * (q.W / 1.6) ** .5 * fps) / fps; du = G['duty']; Am = speed * T * du / q.W
    if Am > G['amp']: T2 = max(round(G['amp'] * q.W / (speed * du) * fps) / fps, .5 * T); T = round(T2 * fps) / fps; Am = min(speed * T * du / q.W, G['amp'])
    speed = Am * q.W / (T * du); n = int(round(T * fps)) + 1; t = np.arange(n) / (n - 1); ch = {}; lift = G['lift']; fr = q.kind == 'horse'
    for L, ph in G['ph'].items():
        F = L[0] == 'F'; c0, c1 = (-10, 26) if F else (-16, 24); e = [0, .3, .6, .85, 1]; p = (t - ph) % 1.; o = np.zeros((n, 4)); st = p < du - 1e-9; x = p / du; o[:, 0] = np.where(st, Am * (.5 - x), 0); o[:, 2] = np.where(st, c0 + (c1 - c0) * x, 0); o[:, 3] = np.where(st, np.interp(x, [0, .15, .75, 1], [-8, 0, 0, 34]), 0); y = np.clip((p - du) / (1 - du), 0, 1); s_ = ~st
        o[s_, 0] = PC(e, [-Am / 2, -Am * .42, Am * .10, Am * .56, Am / 2])(y[s_]); o[s_, 1] = PC(e, [.0, lift * .85, lift, lift * .35, 0])(y[s_]); o[s_, 2] = PC(e, [c1, 82 if F else 58, 60 if F else 30, 2, c0])(y[s_]); o[s_, 3] = PC(e, [34, 100 if F else 70, 50, -6, -8])(y[s_]); ch[L] = o
        # push-off: the heel lifts around the toe
        a = np.radians(np.clip(o[:, 3], 0, 90)) * st; o[:, 1] += np.sin(a) * .045
    w = 2 * np.pi * t; z = np.zeros(n); S = lambda *c: np.stack(c, 1)
    if kind == 'gallop': ch['hips'] = S(z, z + .02 * np.cos(w), .035 * np.cos(w - 4.6) - .02); ch['hipr'] = S(6.5 * np.cos(w - 2.2), z, z); ch['spine'] = S(-7 * np.cos(w - .6), z, z); ch['chest'] = S(-3 * np.cos(w - .6), z, z); ch['neck'] = S(-6 * np.cos(w - 2.7) + 8, z, z); ch['neck2'] = S(-4 * np.cos(w - 3.0) + 4, z, z); ch['head'] = S(5 * np.cos(w - 3.4) - 4, z, z)
    elif kind == 'trot': ch['hips'] = S(z, z, .022 * np.cos(2 * w - 1.0) - .025); ch['hipr'] = S(1.6 * np.cos(2 * w), 2.5 * np.cos(w), 3 * np.cos(w)); ch['spine'] = S(z, -1.5 * np.cos(w), -5 * np.cos(w)); ch['chest'] = S(z, z, -3 * np.cos(w)); ch['neck'] = S(3 * np.cos(2 * w - .9), z, 3 * np.cos(w)); ch['neck2'] = S(2 * np.cos(2 * w - 1.2), z, z); ch['head'] = S(3 * np.cos(2 * w - 1.6), z, 2 * np.cos(w - .4))
    else: ch['hips'] = S(.014 * np.cos(w - .9), z, .012 * np.cos(2 * w - .8) - .018); ch['hipr'] = S(1.4 * np.cos(2 * w + .8), 2.6 * np.cos(w - .9), 3.5 * np.cos(w)); ch['spine'] = S(z, -2 * np.cos(w - .9), -4 * np.cos(w)); ch['chest'] = S(z, -1.5 * np.cos(w - 2.4), -3 * np.cos(w - 1.2)); ch['neck'] = S(4 * np.cos(2 * w - 1.6), z, 3 * np.cos(w - 1.2)); ch['neck2'] = S(2 * np.cos(2 * w - 2), z, z); ch['head'] = S(-3 * np.cos(2 * w - 2.2) + 2, z, 2 * np.cos(w - 1.6))
    return ch, T, speed
def _tr(keys, dur, loop=False, lag=None):
    base = dict(hips=(0, 0, 0), hipr=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0), FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), RL=(0, 0, 0, 0), RR=(0, 0, 0, 0), free=(0,)); keys = dict(keys); keys[0] = {**base, **keys.get(0, {})}; o = track(keys, dur, loop=loop, lag=lag); return {k: o[k] for k in base}
def idle(q, dur=2.0): return _tr({0: {}, dur * .5: dict(hips=(.006, .004, -.008), hipr=(.6, .8, 0), chest=(-.8, 0, 1), neck=(4, 0, 3), neck2=(2, 0, 2), head=(5, 0, -2))}, dur, loop=True, lag=dict(head=.12, neck2=.06))
def attack(q, dur=1.0, kind=None):
    k = kind or {'horse': 'lunge', 'boar': 'gore', 'mammoth': 'stomp'}[q.kind]; D = dur
    if k == 'lunge': return _tr({.22 * D: dict(hips=(0, -.06, -.03), hipr=(-7, 0, 0), chest=(-3, 0, 0), neck=(-8, 0, 0), head=(10, 0, 0), FL=(.10, .12, 60, 60), FR=(0, 0, 0, 0)), .40 * D: dict(hips=(0, .12, -.03), hipr=(4, 0, 0), chest=(2, 0, 0), neck=(12, 0, 0), head=(-4, 0, 0), FL=(.24, 0, -14, 0), RL=(.04, 0, 10, 10), RR=(-.02, 0, 14, 18)), .62 * D: dict(hips=(0, .09, -.025), neck=(8, 0, 0)), D: dict(hips=(0, 0, 0), hipr=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), FL=(0, 0, 0, 0), RL=(0, 0, 0, 0), RR=(0, 0, 0, 0))}, D)
    if k == 'gore': return _tr({.24 * D: dict(hips=(0, -.07, -.05), hipr=(3, 0, 4), chest=(6, 0, 4), neck=(16, 0, 8), neck2=(10, 0, 6), head=(16, 0, 8)), .32 * D: dict(hips=(0, -.05, -.05), neck=(18, 0, 9)), .42 * D: dict(hips=(0, .13, -.01), hipr=(-5, 0, -4), chest=(-7, 0, -6), neck=(-16, 0, -10), neck2=(-10, 0, -8), head=(-22, 10, -12), FL=(.12, 0, -8, 0), FR=(.05, .04, 20, 10)), .56 * D: dict(hips=(0, .10, -.02), neck=(-12, 0, -9), head=(-18, 8, -10), FR=(.05, 0, 0, 0)), D: {n: (0, 0, 0) for n in ('hips', 'hipr', 'chest', 'neck', 'neck2', 'head')} | dict(FL=(0, 0, 0, 0), FR=(0, 0, 0, 0))}, D)
    return _tr({.26 * D: dict(hips=(0, -.05, .02), hipr=(-11, 0, 0), chest=(-5, 0, 0), neck=(-8, 0, 0), neck2=(-6, 0, 0), head=(-12, 0, 0), FL=(.10, .20, 40, 20), FR=(.07, .17, 48, 25)), .34 * D: dict(hips=(0, -.03, .03), hipr=(-13, 0, 0), head=(-14, 0, 0)), .42 * D: dict(hips=(0, .07, -.05), hipr=(5, 0, 0), chest=(4, 0, 0), neck=(10, 0, 0), neck2=(5, 0, 0), head=(10, 0, 0), FL=(.09, 0, -4, 0), FR=(.07, 0, -4, 0)), .60 * D: dict(hips=(0, .05, -.03), hipr=(3, 0, 0), neck=(6, 0, 0), head=(2, 0, 0)), D: {n: (0, 0, 0) for n in ('hips', 'hipr', 'chest', 'neck', 'neck2', 'head')} | dict(FL=(0, 0, 0, 0), FR=(0, 0, 0, 0))}, D)
def death(q, dur=1.2):
    lo = -.72 + q.k['girth'] * 1.02; return _tr({.20: dict(hips=(0, -.02, -.04), hipr=(-4, 0, 0), neck=(-14, 0, 6), head=(-14, 0, 0), FL=(.06, .05, 40, 30)), .52: dict(hips=(.04, .05, -.24), hipr=(14, 16, 0), chest=(4, 0, 0), neck=(8, 0, -6), head=(6, 0, 0), FL=(-.10, .02, 60, 60), FR=(.05, 0, 30, 20), RL=(0, 0, 0, 0), free=(0,)), .84: dict(hips=(.14, .05, lo * .96), hipr=(4, 82, 6), neck=(10, 10, -8), neck2=(6, 6, 0), head=(4, 8, 0), FL=(.04, .10, 50, 30), FR=(.10, .05, 30, 20), RL=(-.02, .08, 22, 20), RR=(-.10, .04, 14, 10), free=(1,)), .96: dict(hips=(.14, .05, lo), hipr=(2, 87, 6), neck=(6, 4, -8), FL=(.02, .03, 40, 20)), dur: dict(hipr=(2, 86, 6), neck=(7, 7, -8))}, dur)

# seat of a rider in the frame of the standing bind pose: feet lifted into the stirrups
SEAT = dict(hips=(0, 0, .0), footL=(.30, .16, .34), footR=(.30, .16, .34), fpL=(-8, 12), fpR=(-8, 12), kneeL=(.75, 1), kneeR=(.75, 1))
def solve(c, qch, rch, fps=30, loop=False, speed=0., wind=0., settle=False):
    "animal channels + rider channels (or None) -> Clip"
    q, r = c.quad, c.rig; n = len(next(iter(qch.values()))); S = Solver(c) if c.body is not None else None; fr = []
    for f in range(n):
        W, P = {}, {}; q.pose(r, qch, f, W, P)
        if rch is not None:
            w, p = S.pose(rch, f); R0 = W['m_spine']; o = r.pos['m_spine']
            for b in w: W[b] = R0 @ w[b]; P[b] = R0 @ (p[b] - o) + P['m_spine']
        fr.append((W, P))
    if S is None: S = Solver.__new__(Solver); S.c, S.r, S.b = c, r, None
    if settle: _low(c, fr)
    _chains(S, fr, fps, loop, wind); nb = len(r.names); Q = np.zeros((n, nb, 4)); root = 'm_hips'; T = {}
    for i, b in enumerate(r.names): pa = r.parent[b]; Q[:, i] = q_from(np.array([(W[pa].T @ W[b]) if pa else W[b] for W, _ in fr]))
    T[root] = np.array([P[root] - r.pos[root] for _, P in fr])
    if rch is not None: T['hips'] = np.array([W['m_spine'].T @ (P['hips'] - P['m_spine']) - (r.pos['hips'] - r.pos['m_spine']) for W, P in fr])
    if loop:
        Q[-1] = Q[0] * np.sign((Q[-1] * Q[0]).sum(-1, keepdims=True) + 1e-12)
        for k in T: T[k][-1] = T[k][0]
    return Clip(Q, T, fps, speed, (np.array([[W[b] for b in r.names] for W, _ in fr]), np.array([[P[b] for b in r.names] for _, P in fr])))
def _low(c, fr):
    "keeps the animal on the floor while it falls"
    from .anim import _skin; g = c.quad.at[2]; sel = np.array([getattr(p, 'group', 0) == 1 and not p.held for p in c.parts])[c.part_v]; V, J, Ww = c.lo.V[sel][::3], c.WJ[sel][::3], c.WW[sel][::3]; low = np.array([_skin(c.rig, W, P, V, J, Ww)[:, 2].min() for W, P in fr]) - g; low = np.minimum(low, 0)
    for (W, P), l in zip(fr, low):
        for k in P: P[k] = P[k] + A(0, 0, -l)
def make(c, cls=None, walk=6.0, gait_kind=None, attack_s=1.0, stance=None, idle_s=2.0, rider_attack=None, custom=None, death_s=1.3):
    """clips of an animal, with rider if the Character has a body.  cls = weapon class of the rider ('lance','sword_shield','axe_shield','throw','drum',...)"""
    from . import moves as mv; q = c.quad; ed = custom or (lambda n, a, b: (a, b)); cl = {}; R = c.body is not None; st = None
    if R:
        up = {k: v for k, v in mv.STANCE['unarmed' if cls in ('lance', 'drum', None) else cls].items() if k not in ('hips', 'hipr', 'footL', 'footR', 'fpL', 'fpR', 'kneeL', 'kneeR')}; st = {**up, **SEAT, 'hipr': (3, 0, 0), 'spine': (3, 0, 0), 'chest': (2, 0, 0), 'head': (-3, 0, 0), **LANCE.get(cls, {}), **(stance or {})}
    def rider(keys, d, loop=False): return track(keys, d, loop=loop, lag=dict(head=.05)) if R else None
    a, b = ed('idle', idle(q, idle_s), rider({0: st, idle_s * .5: mv.add(st, chest=(-2, 0, 1), head=(1.5, 0, -2), handR=(.01, .01, .02), handL=(.0, .01, .015))}, idle_s, True) if R else None); cl['idle'] = solve(c, a, b, loop=True)
    g, T, sp = gait(q, walk, gait_kind); n = len(g['hips']); w = 2 * np.pi * np.arange(n) / (n - 1); rch = None
    if R:
        rch = track({0: st}, T); gal = (gait_kind or q.kind) in ('horse', 'gallop'); m = 1 if gal else 2; a_ = 1. if gal else .6; rch['hips'] = rch['hips'] + np.outer(np.cos(m * w - 3.6), (0, .015, .040)) * a_ + A(0, 0, .03 * a_); lean = 10 if gal else 5; rch['hipr'] = rch['hipr'] + np.outer(np.cos(m * w - 3.2), (-5, 0, 0)) * a_ + A(lean * .5, 0, 0); rch['spine'] = rch['spine'] + np.outer(np.cos(m * w - 2.6), (5, 0, 0)) * a_ + A(lean * .5, 0, 0); rch['chest'] = rch['chest'] + np.outer(np.cos(m * w - 2.2), (3.5, 0, 0)) * a_; rch['head'] = rch['head'] + np.outer(np.cos(m * w - 1.8), (-3, 0, 0)) * a_ - A(lean * .6, 0, 0)
        for S in 'LR': rch['hand' + S] = rch['hand' + S] + np.outer(np.cos(m * w - 3.0), (0, .015, .03)) * a_
    a, b = ed('walk', g, rch); cl['walk'] = solve(c, a, b, loop=True, speed=sp, wind=sp * .4)
    D = attack_s; ra = None
    if R: ra = rider((RIDER[cls] if cls in RIDER else lambda s_, d: {t: {k: v for k, v in x.items() if k not in ('hips', 'footL', 'footR', 'fpL', 'fpR', 'kneeL', 'kneeR')} | dict(hipr=tuple(np.array(x.get('hipr', st['hipr'])) * (.4, .4, .5))) for t, x in mv.ATTACK[cls](s_, d).items()})(st, D), D)
    a, b = ed('attack', attack(q, D, rider_attack), ra); cl['attack'] = solve(c, a, b)
    a, b = ed('death', death(q, death_s), rider({0: st, .25: mv.put(st, chest=(-16, 0, 0), head=(-14, 0, 0), handR=(.5, .1, .2), handL=(.5, .1, 0), second=(0,)), .55: mv.put(st, spine=(10, -10, 0), chest=(14, -14, 0), head=(18, -10, 0), handR=(.6, .3, -.1), handL=(.6, .1, -.3), second=(0,)), .9: mv.put(st, hips=(0, .1, .06), spine=(8, 6, 10), chest=(8, 8, 12), head=(10, 18, 0), handR=(.35, .75, .1), handL=(.75, .3, .1), wdR=(.2, .3, .9), second=(0,)), death_s: {}}, death_s) if R else None); cl['death'] = solve(c, a, b, settle=True); return cl
LANCE = {'lance': dict(handR=(.30, .22, -.42), wdR=(.05, .42, .90), elR=(.8, -.7, -.4), handL=(-.12, .42, -.48), wdL=(-.6, .6, .2), elL=(.6, -.4, -.7)), 'drum': dict(handR=(.10, .55, -.20), wdR=(-.25, .80, .35), handL=(.10, .55, -.05), wdL=(-.25, .75, .55), elR=(.9, -.4, -.3), elL=(.9, -.4, -.3))}
def _lance(st, D): p = {'handR': (.26, .02, -.40), 'wdR': (-.12, .98, -.02), 'elR': (.8, -.9, .1)}; return {0: st, .20 * D: {**st, **p, 'hipr': (-4, 0, -10), 'chest': (-5, 0, -10), 'handR': (.32, -.22, -.38)}, .30 * D: {**st, **p, 'hipr': (-5, 0, -12), 'chest': (-6, 0, -12), 'handR': (.33, -.28, -.38)}, .40 * D: {**st, **p, 'hipr': (12, 0, 6), 'spine': (8, 0, 4), 'chest': (10, 0, 12), 'handR': (.06, .80, -.28), 'wdR': (-.10, .93, .34), 'elR': (.8, -.2, -.5), 'head': (-14, 0, -8)}, .54 * D: {**st, **p, 'hipr': (12, 0, 6), 'spine': (8, 0, 4), 'chest': (10, 0, 13), 'handR': (.05, .80, -.30), 'wdR': (-.10, .94, .32), 'head': (-14, 0, -8)}, .76 * D: {**st, **p, 'handR': (.24, .25, -.40), 'wdR': (0, .8, .5)}, D: st}
def _drum(st, D): return {0: st, .22 * D: {**st, 'chest': (-6, 0, 0), 'handR': (.25, .35, .55), 'wdR': (.0, .1, 1), 'handL': (.25, .35, .50), 'wdL': (0, .1, 1), 'head': (-12, 0, 0)}, .40 * D: {**st, 'chest': (12, 0, 0), 'handR': (.05, .62, -.42), 'wdR': (-.2, .85, -.2), 'handL': (.05, .62, -.42), 'wdL': (-.2, .85, -.2), 'head': (4, 0, 0)}, .60 * D: {**st, 'chest': (2, 0, 0), 'handR': (.15, .5, .10), 'wdR': (0, .5, .8)}, .75 * D: {**st, 'handR': (.05, .6, -.35), 'wdR': (-.2, .85, -.1)}, D: st}
RIDER = {'lance': _lance, 'drum': _drum}
