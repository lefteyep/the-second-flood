"""kit.body: parameterised humanoid: joints + anatomical sculpture (torso, limbs, head, hands, feet).
b = Body(height=1.8, race='human', ...);  f = b.sculpt();  b.J['elbow.L'] ...  All lengths scale with height."""
import numpy as np
from .core import *
from .sdf import Field

RACES = {
 # sh shoulder half width, ch chest depth/width factor, wa waist factor, arm/leg thickness, al/ll length factors, hu hunch deg, nf neck forward, hd head size, nk neck thickness, hip width
 'human': dict(sh=.128, ch=1.08, wa=1.0, arm=1.12, leg=1.08, al=1.0, hu=4, nf=0, hd=1.04, nk=1.1, hip=1.0, hand=1.12, foot=1.05, belly=0, legsp=1.0, aa=36),
 'female': dict(sh=.112, ch=.92, wa=.84, arm=.84, leg=1.02, al=.98, hu=0, nf=0, hd=1.10, nk=.80, hip=1.05, hand=.95, foot=.95, belly=0, legsp=.9, aa=34),
 'dwarfish': dict(sh=.150, ch=1.25, wa=1.25, arm=1.4, leg=1.3, al=.95, hu=4, nf=0, hd=1.3, nk=1.4, hip=1.2, hand=1.4, foot=1.3, belly=.5, legsp=1.15, aa=38),
 'orc': dict(sh=.172, ch=1.50, wa=1.50, arm=1.84, leg=1.62, al=1.06, hu=17, nf=.036, hd=1.40, nk=1.9, hip=1.32, hand=1.62, foot=1.45, belly=0, legsp=3.0, aa=36),
 'orcfemale': dict(sh=.118, ch=.98, wa=.86, arm=.92, leg=1.05, al=1.0, hu=4, nf=0, hd=1.02, nk=.88, hip=1.05, hand=1.05, foot=1.0, belly=0, legsp=1.0, aa=34),
 'elf': dict(sh=.112, ch=.90, wa=.84, arm=.84, leg=.90, al=1.04, hu=0, nf=0, hd=.98, nk=.82, hip=.92, hand=1.0, foot=.98, belly=0, legsp=.9, aa=34),
 'ogre': dict(sh=.185, ch=1.70, wa=1.75, arm=2.0, leg=1.8, al=1.08, hu=16, nf=.02, hd=1.0, nk=1.8, hip=1.45, hand=1.8, foot=1.7, belly=1., legsp=1.7, aa=38),
 'undead': dict(sh=.118, ch=.92, wa=.72, arm=.66, leg=.72, al=1.06, hu=12, nf=.02, hd=1.05, nk=.7, hip=.9, hand=1.15, foot=1.05, belly=0, legsp=1.0, aa=34),
}

class Body:
    def __init__(s, height=1.8, race='human', **over):
        s.H = height; s.race = race; s.p = p = dict(RACES[race]); p.update(over); s.muscle = over.get('muscle', 1.); H = height; J = s.J = {}; T = s.T
        s._bend_table()
        J['hips'] = T(0, .004, .535); J['spine'] = T(0, .004, .605); J['chest'] = T(0, .004, .70); J['neck'] = T(0, .012, .838); 
        hz = .872 + .004 * p['nk']; s.Rhead = np.eye(3); J['head'] = T(0, .012, .838) + (T(0, .012, .860) - T(0, .012, .838)) * 1.2 * np.array([1, 1, 1]) + A(0, -p['nf'] * H, .012 * H); s.hs = .1305 * H * p['hd']   # hs = head height chin..crown
        J['crown'] = J['head'] + A(0, 0, s.hs * .98)
        a = np.radians(p['aa']); U, Fo = .172 * H * p['al'], .150 * H * p['al']
        for S, sx in (('L', 1), ('R', -1)):
            J['clav.' + S] = T(.018 * sx, -.004, .812); sh = T(p['sh'] * sx, .006, .820); J['shoulder.' + S] = sh
            d = A(np.sin(a) * sx, .06, -np.cos(a)); d = unit(d); el = sh + d * U; J['elbow.' + S] = el
            d2 = unit(A(np.sin(a * .72) * sx, -.36, -np.cos(a * .72))); wr = el + d2 * Fo; J['wrist.' + S] = wr; J['hand.' + S] = wr + d2 * .052 * H * p['hand']; J['fingers.' + S] = wr + d2 * .10 * H * p['hand']
            l = p['legsp']; hx = .053 * p['hip']; J['thigh.' + S] = A(hx * sx * H, .002 * H, .522 * H); J['knee.' + S] = A((hx + .012 * l) * sx * H, -.012 * H, .286 * H); J['ankle.' + S] = A((hx + .020 * l) * sx * H, .014 * H, .046 * H)
            t = unit(A(.22 * sx, -1, 0)); s.toe = t; J['ball.' + S] = J['ankle.' + S] + t * .072 * H * p['foot'] + A(0, 0, -.036 * H); J['toe.' + S] = J['ball.' + S] + t * .035 * H * p['foot']
        s.f = None; tw = p.get('twin')
        if tw:      # two heads (ogre): twin = dict(dx=.. m at H 1.8, roll=, yaw=, scale=).  b.h() stays the frame of ONE central head; move finished head parts with b.to_head
            tw = {**dict(dx=.105, roll=13, yaw=13, scale=.94), **(tw if isinstance(tw, dict) else {})}; s.twin = []
            for sx in (1, -1): s.twin.append((sx, rot(Y, tw['roll'] * sx) @ rot(Z, tw['yaw'] * sx), J['head'] + A(tw['dx'] * H / 1.8 * sx, 0, 0), tw['scale']))
        else: s.twin = None
    def to_head(s, i, *parts):
        "twin heads: moves parts that were built around the central head (hair, helmet, eyes) to head i (0 = the figure's left, 1 = right)"
        out = []; sx, R, c, k = s.twin[i]
        for p in parts:
            for q in (p if isinstance(p, (list, tuple)) else [p]):
                q.xf(R * k, c - R @ s.J['head'] * k); q.bind = {'head': 'head2'}.get(q.bind, q.bind) if i and isinstance(q.bind, str) else q.bind; out.append(q)
        return out
    def head_point(s, i, x, y, z): sx, R, c, k = s.twin[i]; return c + R @ (s.h(x, y, z) - s.J['head']) * k
    # torso bending: positions are given for an upright figure in units of H
    def _bend_table(s):
        z = np.linspace(.4, 1.1, 141); th = np.radians(s.p['hu']) * sstep(.56, .80, z); dz = z[1] - z[0]; s._bz = z; s._th = th
        s._by = np.cumsum(-np.sin(th)) * dz; s._bzz = z[0] + np.cumsum(np.cos(th)) * dz; i = np.argmin(abs(z - .56)); s._by -= s._by[i]; s._bzz += z[i] - s._bzz[i]
        # counterbalance: the pelvis goes back a bit
    def T(s, x, y, z):
        th = np.interp(z, s._bz, s._th); c, t = np.cos(th), np.sin(th); return A(x, np.interp(z, s._bz, s._by) + y * c, np.interp(z, s._bz, s._bzz) + y * t) * s.H
    def TR(s, z): return rot(X, np.degrees(np.interp(z, s._bz, s._th)))
    def limb(s, a, b, fr=FRONT):
        "point on limb a->b: fn(t, front, out) in units of H;  out = away from the body for .L"
        pa, pb = s.J[a], s.J[b]; d = unit(pb - pa); f = unit(np.asarray(fr, float) - d * (np.asarray(fr, float) @ d)); o = np.cross(d, f); o = o * np.sign(o[0] if abs(o[0]) > .05 else 1) * (1 if a.endswith('L') else -1)
        return (lambda t, ff=0., oo=0.: pa + (pb - pa) * t + (f * ff + o * oo) * s.H), d, f, o

    # ------------------------------------------------------------------ sculpture
    def sculpt(s, h=.005, head=True, hands='grip', feet=None, skin=1, muscles=True, neck=True, lip=None):
        """returns the Field. skin = material id. hands: grip|fist|open|None (or (left,right)); feet: 'bare'|None (boots are separate)"""
        H = s.H; J = s.J; hi = np.array([max(abs(J['fingers.L'][0]) + .14 * H, .2), .22 * H, J['crown'][2] + .06 * H]); lo = np.array([-hi[0], -.24 * H - abs(J['crown'][1]) - .05, -.02]); hi[1] += .05
        f = Field(lo, hi, h); s.f = f; f.mir = True; s._torso(f, skin, muscles); s._arms(f, skin, muscles); s._legs(f, skin, muscles, feet)
        if neck: s._neck(f, skin)
        if head and s.twin:
            keep = J['crown'], s.Rhead, s.hs
            for sx, R, c, k in s.twin: s._sx = sx; J['crown'] = c + R @ (keep[0] - J['head']) * k; s.Rhead = R; s.hs = keep[2] * k; s._head(f, skin, mat_lip=lip)
            J['crown'], s.Rhead, s.hs = keep; s._sx = 1
        elif head: s._head(f, skin, mat_lip=lip)
        if hands:
            hh = hands if isinstance(hands, tuple) else (hands, hands)
            for S, k in zip('LR', hh):
                if k: s.hand(f, S, k, skin)
        if feet == 'bare': s._foot_bare(f, skin)
        return f
    def _torso(s, f, m, mu):
        T, H, p = s.T, s.H, s.p; c, w, q = p['ch'], p['wa'], s.muscle; TR = s.TR; sh = p['sh'] / .128
        k = dict(mat=m)
        f.ell(T(0, .004, .735), (.088 * H * sh**.6 * c**.4, .064 * H * c, .112 * H), TR(.73), k=.02, mir=False, **k)       # rib cage
        f.ell(T(0, .010, .800), (.088 * H * sh, .044 * H * c, .040 * H), TR(.80), k=.05 * H, mir=False, **k)             # shoulder girdle
        f.ell(T(0, .002, .610), (.072 * H * w, .053 * H * w, .085 * H), TR(.61), k=.05 * H, mir=False, **k)              # waist
        f.ell(T(0, .006, .525), (.082 * H * p['hip'], .058 * H * (.6 + .4 * w), .052 * H), k=.05 * H, mir=False, **k)    # pelvis
        if p['belly']: b = p['belly']; f.ell(T(0, -.026 * b, .605), (.088 * H * w * .8, .062 * H * (.4 * w + .6 * b), .085 * H), TR(.6), k=.04 * H, mir=False, **k)
        if not mu: return
        kk = .021 * H / 1.8
        female = s.race in ('female', 'orcfemale'); orc = s.race == 'orc' and p['belly'] < .5
        # back
        f.muscle([T(.010, .050 * c, .835), T(.055 * sh, .046 * c, .828), T(.105 * sh, .022, .826)], [.024 * H, .026 * H * q * c**.9, .020 * H * c**.5], k=kk * 2, **k)      # upper trapezius
        f.muscle([T(.016, .054 * c, .81), T(.022, .062 * c, .74), T(.010, .050 * c, .66)], [.020 * H, .022 * H, .010 * H], flat=.6, up=Y, k=kk * 1.5, **k)
        f.muscle([T(.105 * sh, .022, .775), T(.082 * sh**.8 * c**.3, .034 * c, .715), T(.050 * w, .036 * c, .63)], [.024 * H, .032 * H * q, .012 * H], flat=.75, up=Y, k=kk * 1.6, **k)   # latissimus
        if orc: s._orc_back(f, k, kk)
        else: f.ell(T(.060 * sh, .050 * c, .782), (.034 * H, .017 * H, .034 * H), TR(.78), k=kk, **k)                                         # shoulder blade
        f.muscle([T(.020 * w, .048 * w, .66), T(.022 * w, .050 * w, .60), T(.020, .046, .54)], [.014 * H, .018 * H, .012 * H], k=kk * 1.6, **k)  # erectors
        # chest
        if female:
            f.ell(T(.043, -.052 * c, .742), (.034 * H, .031 * H, .033 * H), TR(.74), k=.034, **k)
        elif not orc:
            f.ell(T(.046 * sh, -.043 * c, .760), (.050 * H * sh, .027 * H * q * c**.4, .036 * H * c**.3), TR(.76) @ rot(Y, 12), k=kk * .9, **k)     # pectoral
            f.muscle([T(.030 * sh, -.056 * c, .775), T(.078 * sh, -.044 * c, .782), T(.112 * sh, -.012, .795)], [.018 * H, .023 * H * q, .018 * H], k=kk * 1.2, **k)
        # side of the chest: closes the gap between ribs, lats and waist
        f.muscle([T(.066 * sh**.7 * c**.3, .004, .775), T((.064 * sh**.6 * c**.4 + .058 * w) / 2, .004, .69), T(.056 * w, .004, .61)], [.034 * H * c**.5, .038 * H * (c * w)**.25, .036 * H * w**.6], k=kk * 2.4, **k)
        # serratus + obliques
        for i in range(0 if female or c > 1.4 else 3): f.ell(T(.081 * sh**.5 * c**.4 - i * .002, -.022 * c, .722 - .022 * i), (.013 * H, .034 * H, .0095 * H), TR(.7) @ rot(X, 28), k=kk * 1.5, **k)
        f.muscle([T(.066 * w, -.012, .655), T(.066 * w, -.014, .60), T(.066 * w * p['hip']**.5, -.018, .556)], [.014 * H, .023 * H, .013 * H], k=kk * 1.2, **k)
        if p['belly'] < .5 and not orc:
            a = 1. if not female else .45
            for i, z in enumerate((.688, .656, .624, .578)):
                f.ell(T(.0185 * w, -(.050 + .004 * (i in (1, 2))) * (.5 * c + .5 * w), z), (.0185 * H * w, .0115 * H * a * q, (.0165 if i < 3 else .034) * H), TR(z), k=kk * (.62 if not female else 2.6), **k)
        if orc: s._orc_front(f, k, kk)
        if orc: f.muscle([s._skin_at(f, z, 0, -.002 * H) for z in (.800, .765, .730, .700)], np.array([.003, .0085, .0095, .004]) * H, mode='sub', k=.020 * H, mir=False)
        # collar bones, sternum groove
        f.muscle([T(.012, -.045 * c, .806), T(.050 * sh, -.044 * c, .812), T(.105 * sh, -.012, .826)], [.007 * H, .0065 * H, .006 * H], k=kk * (1.3 if not orc else 2.2), **k)
        f.muscle([T(0, -.074 * c, .79), T(0, -.077 * c, .75), T(0, -.066 * c, .70)], [.004 * H, .006 * H, .004 * H], mode='sub', k=kk * 1.2, mir=False)
        f.muscle([T(0, .074 * c, .80), T(0, .078 * c, .72), T(0, .062 * w, .62), T(0, .060 * w, .55)], [.006 * H, .008 * H, .007 * H, .004 * H], mode='sub', k=kk * 1.6, mir=False)
        # glutes
        f.ell(T(.040 * p['hip'], .040 * (.5 + .5 * p['hip']), .505), (.043 * H * p['hip'], .040 * H * p['hip'], .044 * H), k=kk * 1.4, **k)
    def _skin_at(s, f, z, ang, deep=0.):
        "point of the torso surface at height z (units of H), ang degrees from the front toward the figure's left, `deep` metres below the skin"
        o = s.T(0, .004, z); d = A(np.sin(np.radians(ang)), -np.cos(np.radians(ang)), 0); return o + d * (f.rays(o[None], d[None], 0, .4, first=True)[0] - deep)
    def _orc_front(s, f, k, kk):
        "barrel chest of an orc: heavy square pectorals with a shelf, thick abdominals, serratus fingers, obliques"
        T, H, p = s.T, s.H, s.p; q = s.muscle; TR = s.TR; at = lambda z, a, d=0.: s._skin_at(f, z, a, d * H)
        g = lambda P, r, kb: f.muscle(P, np.array(r) * H, mode='sub', k=kb * H)
        f.ell(at(.752, 34, .020), (.058 * H, .036 * H * q, .043 * H), TR(.76) @ rot(Z, 24) @ rot(Y, 10), k=.010 * H, **k)
        f.muscle([at(.790, 14, .013), at(.790, 36, .013), at(.792, 62, .016)], [.014 * H, .021 * H, .018 * H], k=.022 * H, **k)
        g([at(.712, 10, -.002), at(.706, 32, -.002), at(.728, 60, -.001)], [.003, .006, .002], .010); a = [(z, s.p['wa'] * x) for z, x in ((.692, .0205), (.657, .0212), (.622, .0205))]
        for i, (z, x) in enumerate(a):
            o = T(x, 0, z); r = f.rays(o[None], FRONT[None], 0, .4)[0]; f.ell(o + FRONT * (r - .0065 * H), (.0205 * H * p['wa'] ** .6, .0165 * H * q, .0185 * H), TR(z) @ rot(Y, -6 + 5 * i) @ rot(Z, 8), k=.0055 * H, **k)
        x = .0185 * p['wa']; P = []
        for z in (.592, .560, .530): o = T(x * (1 - (.592 - z) * 5), 0, z); P.append(o + FRONT * (f.rays(o[None], FRONT[None], 0, .4)[0] - .010 * H))
        f.muscle(P, np.array([.0200, .0185, .010]) * H, k=.008 * H, **k)
        for i in range(4): z = .722 - .023 * i; f.muscle([at(z + .010, 88, .004), at(z, 66, .0045), at(z - .012, 50, .007)], np.array([.0075, .0105, .0045]) * H, flat=.8, up=A(.8, -.6, 0), k=.007 * H, **k)
        f.muscle([at(.650, 60, .010), at(.605, 58, .008), at(.560, 74, .008)], np.array([.012, .024, .016]) * H, k=.016 * H, **k); g([at(.572, 72, -.001), at(.545, 46, -.001), at(.515, 24, -.001)], [.003, .005, .003], .012)
    def _orc_back(s, f, k, kk):
        T, H, p = s.T, s.H, s.p; at = lambda z, a, d=0.: s._skin_at(f, z, a, d * H); g = lambda P, r, kb: f.muscle(P, np.array(r) * H, mode='sub', k=kb * H)
        f.muscle([at(.800, 128, .012), at(.772, 146, .010), at(.752, 160, .008)], np.array([.014, .024, .010]) * H, k=.012 * H, **k); f.muscle([at(.775, 118, .010), at(.752, 130, .010), at(.735, 146, .008)], np.array([.012, .017, .008]) * H, k=.009 * H, **k)
        g([at(.752, 162, 0), at(.728, 148, -.001), at(.735, 126, -.001)], [.002, .0045, .002], .012)
    def _neck(s, f, m):
        J, H, p = s.J, s.H, s.p; n = p['nk']; a = s.T(0, .010, .80); b = J['head'] + A(0, .004 * H, .022 * H)
        if s.twin: _, R, c, k = s.twin[0]; e = c + R @ A(0, .004, .035) * H; f.cone(s.T(.020, .010, .80), e, .034 * H * n**.8, .030 * H * n**.6, k=.03, mat=m); f.muscle([s.T(.070 * p['sh'] / .128, .034, .826), s.T(.055 * n, .030, .848), e + R @ A(.018, .024, .0) * H], [.020 * H, .023 * H * n**.7, .013 * H], k=.03, mat=m); return
        f.cone(a, b, .034 * H * n**.8, (.031 if n > 1.2 else .0275) * H * n**(.6 if n > 1 else 1.), k=.02, mat=m, mir=False)
        f.muscle([s.T(.010, -.036 * p['ch'], .815), (s.T(.020, -.030, .826) + b * 1) / 2 + A(.018 * n**.6 * H, -.006 * H, 0), b + A(.027 * H * p['hd'] * min(n, 1.12) ** 1.5, .012 * H, .006 * H)], [.006 * H, .008 * H * n**1.2, .0045 * H * min(n, 1)], k=.022 if n > .9 else .034, mat=m)      # sternomastoid
        f.muscle([s.T(.060 * p['sh'] / .128, .034, .826), s.T((.030 if n >= 1 else .014) * n, .030, .848), b + A(.018 * H * min(n, 1), .026 * H, (.02 if n > 1 else -.004) * H)], [.020 * H * min(n, 1), .023 * H * n**(.7 if n > 1 else 1.6), .013 * H * min(n, 1) ** 1.5], k=.025, mat=m)
    def _arms(s, f, m, mu):
        H, p, q = s.H, s.p, s.muscle; a = p['arm']; k = dict(mat=m); kk = .019 * H / 1.8
        L, d, fr, ou = s.limb('shoulder.L', 'elbow.L'); F, d2, f2, o2 = s.limb('elbow.L', 'wrist.L')
        f.cone(L(0), L(1), .025 * H * a, .0195 * H * a, k=.02, **k); f.muscle([F(0), F(.3), F(1)], [.0195 * H * a, .0215 * H * a, .0140 * H * a**.8], flat=.92, up=o2, k=.012, **k)
        if not mu: f.ell(L(.08), np.array([.035, .035, .04]) * H * a, k=.03, **k); return
        f.muscle([L(-.12, .004, .004), L(.16, .003 * a, .012 * a), L(.56, 0, .012 * a)], [.020 * H * a, .0255 * H * a * q, .007 * H], k=kk * 1.3, **k)         # middle deltoid
        f.muscle([L(-.10, .016 * a, -.010 * a), L(.10, .021 * a, .001), L(.42, .010 * a, .009 * a)], [.015 * H * a, .0225 * H * a * q, .006 * H], k=kk * .7, **k)   # front
        f.muscle([L(-.10, -.016 * a, -.006 * a), L(.10, -.020 * a, .001), L(.42, -.008 * a, .010 * a)], [.015 * H * a, .0215 * H * a * q, .006 * H], k=kk * .7, **k)  # rear
        f.muscle([L(.18, .009 * a, -.005 * a), L(.60, .0135 * a, -.002 * a), L(.98, .006 * a, -.001)], [.010 * H * a, .0215 * H * a * q, .009 * H * a], k=kk * .7, **k)   # biceps
        f.muscle([L(.12, -.011 * a, -.004 * a), L(.45, -.013 * a, .003 * a), L(.94, -.010 * a, 0)], [.012 * H * a, .0215 * H * a * q, .010 * H * a], k=kk * .8, **k)        # triceps
        f.muscle([L(.62, .002, .012 * a), F(.16, .008 * a, .012 * a), F(.72, .003 * a, .004 * a)], [.008 * H * a, .0178 * H * a * q, .007 * H * a], k=kk * .8, **k)        # brachioradialis
        f.muscle([F(-.02, -.003 * a, -.010 * a), F(.24, .004 * a, -.011 * a), F(.80, .001, -.003 * a)], [.010 * H * a, .0175 * H * a * q, .007 * H * a], k=kk * .8, **k)    # flexors
        f.muscle([F(-.02, -.012 * a, .005 * a), F(.26, -.011 * a, .006 * a), F(.85, -.003 * a, .003 * a)], [.010 * H * a, .0155 * H * a * q, .007 * H * a], k=kk * .8, **k)   # extensors
        f.ball(L(1.0, -.013 * a, 0), .0105 * H * a, k=.012, **k)                                                                                       # elbow
    def _legs(s, f, m, mu, feet):
        H, p, q = s.H, s.p, s.muscle; a = p['leg']; k = dict(mat=m); kk = .021 * H / 1.8
        L, d, fr, ou = s.limb('thigh.L', 'knee.L'); F, d2, f2, o2 = s.limb('knee.L', 'ankle.L')
        f.cone(L(.02), L(1), .040 * H * a, .0255 * H * a, k=.02, **k); f.cone(F(0), F(1), .0245 * H * a, .0185 * H * a**.6, k=.02, **k)
        if not mu: f.muscle([F(.05, -.01), F(.3, -.012), F(.8)], [.02 * H * a, .028 * H * a, .015 * H * a], k=.02, **k); return
        f.muscle([L(-.02, .014 * a, .004), L(.45, .020 * a, .004), L(.95, .012 * a, 0)], [.020 * H * a, .0265 * H * a * q, .012 * H * a], k=kk, **k)           # rectus femoris
        f.muscle([L(.02, .002, .022 * a), L(.50, .007 * a, .021 * a), L(.93, .008 * a, .012 * a)], [.018 * H * a, .0245 * H * a * q, .011 * H * a], k=kk * .8, **k)    # vastus lateralis
        f.muscle([L(.35, .010 * a, -.014 * a), L(.74, .013 * a, -.014 * a), L(.98, .007 * a, -.012 * a)], [.012 * H * a, .0205 * H * a * q, .010 * H * a], k=kk * .8, **k)  # vastus medialis
        f.muscle([L(-.02, .0, -.020 * a), L(.30, -.002, -.020 * a), L(.70, -.004, -.012 * a)], [.022 * H * a, .0265 * H * a, .012 * H * a], k=kk * 2, **k)         # adductors
        f.muscle([L(.04, -.016 * a, .008 * a), L(.48, -.020 * a, .007 * a), L(1.02, -.012 * a, .013 * a)], [.020 * H * a, .0235 * H * a * q, .007 * H * a], k=kk, **k)   # hamstrings
        f.muscle([L(.06, -.014 * a, -.008 * a), L(.48, -.018 * a, -.010 * a), L(1.02, -.011 * a, -.012 * a)], [.018 * H * a, .0225 * H * a * q, .007 * H * a], k=kk, **k)
        f.ell(L(1.0, .018 * a, 0), np.array([.0175, .013, .021]) * H * a, k=.010, **k)                                                                        # knee cap
        f.muscle([F(-.01, -.010 * a, -.010 * a), F(.24, -.017 * a, -.011 * a), F(.62, -.009, -.003)], [.010 * H * a, .0225 * H * a * q, .008 * H * a], k=kk * .8, **k)  # calf
        f.muscle([F(-.01, -.010 * a, .010 * a), F(.21, -.016 * a, .010 * a), F(.56, -.009, .003)], [.010 * H * a, .0205 * H * a * q, .008 * H * a], k=kk * .8, **k)
        f.muscle([F(.02, .008 * a, .006 * a), F(.3, .007 * a, .008 * a), F(.9, .004, .001)], [.010 * H * a, .0165 * H * a, .008 * H * a], k=kk, **k)              # shin
        f.muscle([F(.5, -.012, 0), F(.85, -.016, 0), F(1.05, -.018, 0)], [.010 * H, .0075 * H, .010 * H], k=.012, **k)                                           # Achilles
    def _foot_bare(s, f, m):
        H, J = s.H, s.J; a = s.p['foot']; an = J['ankle.L']; t = unit(A(.22, -1, 0)); o = np.cross(t, Z) * 1.; o = o * np.sign(o[0]); g = lambda along, out, z: A(an[0], an[1], 0) + (t * along + o * out) * H * a + A(0, 0, z * H * a)
        k = dict(mat=m)
        f.cone(an, g(.052, .002, .022), .0215 * H * a, .017 * H * a, k=.03, flat=.95, up=Z, **k); f.ell(g(-.022, 0, .020), np.array([.019, .022, .022]) * H * a, k=.025, **k)
        f.ell(g(.045, .003, .014), np.array([.031, .046, .0165]) * H * a, frame(Z, o) , k=.02, **k)
        for i, (x, l, r) in enumerate(((-.022, .112, .0145), (-.0055, .113, .0105), (.007, .107, .0098), (.0175, .100, .0092), (.0265, .090, .0088))):
            f.muscle([g(.068 - i * .003, x * .9, .016), g(l - .016, x, .0165), g(l, x * 1.03, .0095)], [r * H * a, r * H * a * .92, r * H * a * .80], k=.004, **k)
        f.cut(A(0, 0, .002), -Z, k=.004)

    # ------------------------------------------------------------------ hands
    def hand_frame(s, S):
        "origin = centre of the gripped handle; columns: d along the forearm, p palm side (toward the body), g grip axis (forward = thumb side)"
        J = s.J; d = unit(J['wrist.' + S] - J['elbow.' + S]); sx = 1 if S == 'L' else -1; p = A(-sx, -.12, 0); p = unit(p - d * (p @ d)); g = np.cross(d, p); g = g * np.sign(g @ (FRONT + .3 * Z)); u = s.H * s.p['hand']
        return J['wrist.' + S] + d * .0560 * u + p * .0215 * u, d, p, g
    def hand(s, f, S, kind='grip', m=1, r=None, grow=0.):
        """four fingers and a thumb closed around a handle of radius r. grow = thickness of a glove"""
        c, d, p, g = s.hand_frame(S); u = s.H * s.p['hand']; r = r or .0088 * u; W = s.J['wrist.' + S]; e = grow; k = dict(mat=m, mir=False); G = 1
        pt = lambda a, b, z: c + d * a * u + p * b * u + g * z * u
        R = np.stack([d, p, g], 1)
        f.muscle([W - d * .012 * u, W + d * .012 * u, pt(-.022, -.018, .001)], [.0135 * u + e, .0140 * u + e, .017 * u + e], flat=.80, up=p, k=.014, **k)
        f.box(pt(-.016, -.0205, .001), np.array([.0245, .0098, .0225]) * u + e, R, r=.009 * u + e, k=.012, **k)                                   # back of the hand
        f.ell(pt(-.026, -.008, .017), np.array([.018, .0105, .0105]) * u + e, R, k=.010, **k)                                                       # ball of the thumb
        f.ell(pt(-.024, -.009, -.013), np.array([.018, .009, .010]) * u + e, R, k=.010, **k)
        fr = np.array([.0074, .0078, .0076, .0066]) * u; zz = np.array([.0185, .0062, -.0062, -.0178]) * 1.02; ln = [.97, 1.06, 1.0, .85]
        for i in range(4):
            q = r + fr[i] * .92; z = zz[i]; w = fr[i] + e; Q = q / u
            if kind in ('grip', 'fist'):
                if kind == 'fist': Q *= .72
                kn = pt(.010, -.0205, z); pp = [kn, pt(Q * .98 + .003 * ln[i], -Q * .55 - .004, z), pt(Q * .92, Q * .62, z * .97), pt(-Q * .10, Q * 1.08, z * .95), pt(-Q * .72, Q * .72, z * .93)]
                f.cone(pp[0], pp[1], w * 1.16, w * 1.10, k=.005, **k); f.cone(pp[1], pp[2], w * 1.08, w, k=.003, **k); f.cone(pp[2], pp[3], w, w * .92, k=.003, **k); f.cone(pp[3], pp[4], w * .92, w * .8, k=.003, **k)
                f.ball(pp[0] + (-p * .0035) * u, w * 1.12, k=.005, **k)
            else:
                sp = {'open': (0.10, .20, .16), 'relaxed': (.45, .55, .4)}[kind]; a = 0; P0 = pt(.008, -.0195, z); L = np.array([.026, .018, .014]) * u * ln[i]
                fan = g * (z * 6 * (1 if kind == 'open' else .3)); 
                for j in range(3): a += sp[j]; D = unit(d * np.cos(a) + p * np.sin(a) + fan); P1 = P0 + D * L[j]; f.cone(P0, P1, w * (1.12 - .09 * j), w * (1.03 - .09 * j), k=.004, **k); P0 = P1
        w = .0092 * u + e
        if kind in ('grip', 'fist'):
            Q = (r + .0085 * u) / u; t = [pt(-.030, -.008, .018), pt(-.012, .008, .0265), pt(Q * .35, Q * 1.05, .0225), pt(Q * .98, Q * .72, .0165)]
        else: t = [pt(-.030, -.010, .016), pt(-.014, .004, .030), pt(.002, .010, .037), pt(.014, .012, .041)]
        f.cone(t[0], t[1], w * 1.25, w * 1.1, k=.010, **k); f.cone(t[1], t[2], w * 1.05, w, k=.003, **k); f.cone(t[2], t[3], w, w * .82, k=.003, **k)
        return f
    # ------------------------------------------------------------------ head.  Units: head height; x left, y front negative, z 0 chin .. 1 crown
    _sx = 1
    def h(s, x, y, z): return s.J['crown'] + s.Rhead @ (A(x * s._sx, y, z - 1.) * s.hs)
    FACES = {
     'human': dict(jaw=1.0, brow=1.0, nose=1.0, cheek=1.0, sock=1.0, eye=1.0, lips=1.0, ear='round', chin=1.0, scowl=.6, skull=1.0),
     'female': dict(jaw=.52, brow=.40, nose=.66, cheek=.85, sock=.90, eye=1.16, lips=1.05, ear='round', chin=.60, scowl=.12, skull=.97, soft=1.),
     'elf': dict(jaw=.60, brow=.55, nose=.74, cheek=1.0, sock=.95, eye=1.12, lips=1.0, ear='long', chin=.68, scowl=.35, skull=.97, soft=.7),
     'orc': dict(jaw=1.45, brow=1.45, nose=1.35, cheek=1.15, sock=1.1, eye=.85, lips=1.2, ear='orc', chin=1.35, scowl=1.0, skull=.94),
     'orcfemale': dict(jaw=.66, brow=.55, nose=.80, cheek=.95, sock=.95, eye=1.12, lips=1.10, ear='orc', chin=.72, scowl=.40, skull=.97, soft=.8),
     'undead': dict(jaw=.85, brow=1.1, nose=.45, cheek=1.35, sock=1.5, eye=.9, lips=.3, ear='none', chin=.9, scowl=.5, skull=1.0),
    }
    def _head(s, f, m, mat_eye=250, mat_lip=None, mat_teeth=251, mat_mouth=252):
        """mat ids 250 eye, 251 teeth/tusk, 252 mouth/dark are translated by mats.py"""
        r = {'dwarfish': 'human', 'ogre': 'orc'}.get(s.race, s.race); q = dict(s.FACES.get(r, s.FACES['human'])); q.update(s.p.get('face', {})); h, u = s.h, s.hs; ell = lambda c, r, R=None, k=.02, **kw: f.ell(h(*c), np.array(r) * u, s.Rhead @ (np.eye(3) if R is None else np.diag([s._sx, 1, 1]) @ R @ np.diag([s._sx, 1, 1])), k=k * u, **{'mat': m, **kw}); mus = lambda P, r, k=.02, **kw: f.muscle([h(*c) for c in P], [a * u for a in r], k=k * u, **{'mat': m, **kw})
        orc = r == 'orc'; j, b, n, e = q['jaw'], q['brow'], q['nose'], q['eye']; J5 = j ** .5; so = q.get('soft', 0.); Md = dict(mir=bool(s.twin)); UP = lambda v: s.Rhead @ (unit(v) * A(s._sx, 1, 1))
        if so:      # women, elves: an own sculpture, not a softened warrior
            w = q.get('width', 1.); lm = mat_lip or m; sc = q['scowl'] * .03
            ell((0, .03, .645), (.298, .375, .345), k=.05, **Md); ell((0, -.13, .43), (.232 * w, .250, .345), k=.10, **Md); ell((0, -.185, .27), (.172 * w, .195, .200), k=.12, **Md); ell((0, -.322, .080), (.060 * w, .058, .058), k=.09, **Md)
            ell((.135 * w, -.248, .365), (.085, .082, .085 * q['cheek']), k=.09); ell((0, -.235, .70), (.20, .135, .15), k=.10, **Md); ell((.115, -.428, .492), (.070, .062, .043), k=.05, mode='sub', mat=None)
            mus([(.042, -.368, .560 - sc), (.108, -.380, .584), (.190, -.322, .584 + sc)], np.array([.013, .016, .011]) * (.7 + .6 * b), k=.045); ec = (.113, -.316, .487); er = .062; f.ball(h(*ec), er * u, k=.001, mat=mat_eye)
            mus([(.053, -.360, .481), (.088, -.383, .513), (.130, -.379, .522), (.180, -.326, .501 + sc)], [.006, .0115, .0125, .009], k=.010); mus([(.053, -.360, .472), (.092, -.379, .454), (.132, -.374, .452), (.178, -.328, .480)], [.006, .008, .008, .007], k=.012)
            mus([(0, -.368, .53), (0, -.402, .45), (0, -.440, .378)], np.array([.020, .021, .025]) * n ** .5, k=.04, **Md); ell((0, -.450, .358), (.028, .029, .025), k=.016, **Md); ell((.026, -.422, .345), (.017, .028, .017), k=.014)
            L = q['lips']; ell((0, -.318, .220), (.105, .075, .085), k=.07, **Md); mus([(.066, -.364, .211), (.032, -.399, .223), (0, -.404, .220)], [.004, .0120 * L, .0115 * L], k=.008, mat=lm); mus([(.064, -.362, .203), (.032, -.392, .186), (0, -.400, .183)], [.004, .0135 * L, .0150 * L], k=.008, mat=lm); mus([(.068, -.376, .207), (.034, -.413, .205), (0, -.421, .204)], [.0015, .0032, .0036], k=.004, mode='sub', mat=mat_mouth)
            if r == 'orcfemale': mus([(.068, -.372, .190), (.082, -.396, .220), (.090, -.388, .268)], [.012, .011, .002], k=.002, mat=mat_teeth)
        else: s._warrior(f, m, q, r, ell, mus, mat_eye, mat_lip, mat_teeth, mat_mouth, Md, orc, j, b, n, e, J5, so)
        # ears
        if q['ear'] == 'round':
            R = rot(Z, 22) @ rot(Y, 8); dx = .034 * so; ell((.312 - dx, .045, .435), (.022, .062, .098), R, k=.018); ell((.335 - dx, .035, .440), (.014, .036, .066), R, k=.012, mode='sub', mat=None); ell((.302 - dx, .02, .355), (.018, .03, .03), k=.015)
        elif q['ear'] in ('orc', 'long'):
            lg = 1.0 if q['ear'] == 'orc' else 1.25; o = 1.0 if q['ear'] == 'orc' else .55
            P = [(.285, .02, .43), (.36 + .05 * o, .075, .485), (.44 + .08 * o, .14 * lg, .575), (.475 + .13 * o * lg, .20 * lg, .69 + .02 * lg)]
            f.muscle([h(*c) for c in P], np.array([.055, .070, .044, .006]) * u, flat=.34, up=UP(A(.55, -.75, .1)), k=.02 * u, mat=m)
            P2 = [(.325, -.012, .435), (.40 + .05 * o, .045, .495), (.455 + .08 * o, .115 * lg, .58)]; f.muscle([h(*c) for c in P2], np.array([.026, .036, .012]) * u, flat=.45, up=UP(A(.55, -.75, .1)), k=.014 * u, mode='sub')
            if q['ear'] == 'orc' and s.race == 'orc': f.muscle([h(.345, -.028, .455), h(.435, .035, .530), h(.520, .115, .625)], np.array([.020, .030, .008]) * u, flat=.6, up=UP(A(.55, -.75, .1)), k=.012 * u, mode='sub'); f.ball(h(.525, .160, .565), .026 * u, k=.006 * u, mode='sub')
    # ------------------------------------------------------------------ helpers for clothes
    def _warrior(s, f, m, q, r, ell, mus, mat_eye, mat_lip, mat_teeth, mat_mouth, Md, orc, j, b, n, e, J5, so):
        h, u = s.h, s.hs
        ell((0, .03, .645 - .02 * orc), (.312 * q['skull'], .385, .350 * q['skull'] - .016 * orc), k=.05, **Md); ell((0, -.13, .42), (.245 * J5, .255, .36), k=.12, **Md)
        ell((0, -.05, .32), (.215 * J5, .22, .20), k=.1, **Md)
        yj = -.05 * orc                                                                                                   # under-bite: orc jaws sit further forward
        mus([(.232 * J5, .02, .36), (.215 * J5, -.06 + yj * .5, .155), (.085 * j**.7, -.335 + yj, .065)], [.052, .068 * J5, .060 * J5], k=.07)
        if so: ell((.120, -.17, .335), (.085, .165, .150), rot(Y, 14), k=.10); ell((.105, -.05, .20), (.055, .16, .06), rot(Y, 40) @ rot(X, -14), k=.08)      # full cheeks, soft jaw line
        ell((0, -.355 + yj, .068), (.085 * q['chin'], .062 * q['chin']**.5, .062 * q['chin']**.5), k=.05, **Md)
        ell((.205 * J5, -.10, .27), (.060 * J5, .12, .115), rot(X, -18), k=.05)                                                 # chewing muscle
        ell((.180 * q['cheek']**.5, -.262, .405), (.082, .070, .046 * q['cheek']), rot(Y, 18), k=.07); mus([(.18, -.24, .415), (.262, -.10, .43), (.295, .02, .44)], [.028 * q['cheek'] * (1 - .35 * so), .024 * (1 - .7 * so), .02 * (1 - .8 * so)], k=.07 + .05 * so)
        ell((0, -.330 + yj * .5, .235), (.140 * J5, .095 - .016 * so, .115), k=.06, **Md)                                                         # tooth bulge
        ell((0, -.300, .435), (.150 * J5, .125, .150), k=.08, **Md)                                                                  # middle of the face
        # eye sockets, brow
        ell((.120, -.440, .488), (.080 * q['sock'], .078, .055 * q['sock']), rot(Y, -8), k=.05, mode='sub', mat=None)
        ell((.255, -.27, .56), (.045, .10, .07), k=.05, mode='sub', mat=None)                                                     # temple
        sc = q['scowl'] * .045
        mus([(.0, -.375 - .018 * b + .02 * so, .570 - sc * .8 + .02 * so), (.075, -.385 - .020 * b + .018 * so, .575 - sc * .6 + .025 * so), (.165, -.335 - .018 * b + .01 * so, .600 + sc * .1 + .015 * so), (.250, -.215, .575)], np.array([.034 * b**.5, .042 * b**.6, .038 * b**.6, .026 * b**.5]) * (1 - .22 * so), k=.060 + .03 * so); ell((0, -.27 + .03 * orc, .66 - .02 * orc), (.20, .115, .10), k=.10, **Md)
        if q['scowl'] > .3: mus([(.017, -.415 - .022 * b, .615), (.013, -.425 - .02 * b, .555 - sc)], [.006, .010], k=.012, mode='sub', mat=None)
        # eyes
        ec = (.116, -.330, .487); er = .062 * (1 + (e - 1) * (.25 if so else 1)); ec = (ec[0], ec[1] + .010 * so, ec[2]); f.ball(h(*ec), er * u, k=.001, mat=mat_eye)
        mus([(.050, -.384, .480 - sc * .3 - .006 * orc), (.085, -.404, .516 - sc * .25 - .012 * orc), (.125, -.402, .524 - .009 * orc), (.178, -.352, .492 + sc * .2)], [.010, .0165, .0175, .013], k=.014)
        mus([(.050, -.384, .474), (.090, -.398, .452), (.130, -.394, .448), (.178, -.350, .478)], [.009, .0125, .0125, .010], k=.018)
        # nose
        w = n if not orc else 1.55
        if q['nose'] > .5:
            mus([(0, -.385, .545), (0, -.425 - .012 * n, .47), (0, -.462 - .022 * (n if not orc else .55), .375)], [.026 * w**.7, .030 * w**.8, .040 * w**.7], k=.045, **Md); ell((0, -.470 - .018 * (n if not orc else .55), .348), (.043 * w, .044, .038), k=.022, **Md)
            ell((.043 * w, -.432, .335), (.028 * w**.8, .048, .030), rot(Z, 18), k=.020); ell((.024 * w, -.462, .312), (.0125 * w, .021, .012), rot(Z, 18), k=.006, mode='sub', mat=None)
            mus([(.062 * w, -.425, .345), (.105 * J5, -.382, .285), (.118 * J5, -.345, .205)], np.array([.006, .010, .006]) * (1 - .8 * so) + .0005, k=.030, mode='sub', mat=None)                                        # laugh line
        else: ell((0, -.43, .37), (.036, .06, .065), k=.01, mode='sub', mat=mat_mouth, **Md)
        # mouth
        L = q['lips']; mw = .098 * (1 + .45 * orc) * (1 - .16 * so); yl = yj * .55
        mus([(mw, -.355 + yl, .205), (mw * .5, -.410 + yl, .222), (0, -.424 + yl, .222)], [.008, .0175 * L, .0170 * L], k=.014, mat=mat_lip or m)
        mus([(mw, -.352 + yl, .196), (mw * .5, -.402 + yl * 1.4, .176), (0, -.418 + yl * 1.5, .172)], [.008, .0195 * L, .0215 * L], k=.014, mat=mat_lip or m)
        mus([(mw * 1.08, -.372 + yl, .201 - .030 * orc), (mw * .5, -.436 + yl * 1.2, .199 - .003 * orc), (0, -.452 + yl * 1.2, .197 + .004 * orc)], np.array([.0016, .0040, .0046]) * (2. if orc else 1 - .25 * so), k=.006, mode='sub', mat=mat_mouth)
        if orc:       # lower lip pushed out by the tusks
            s._orc_face(f, m, mus, ell, Md)
            t = s.p.get('tusk', 1.)
            if t:
                f.ell(h(.104, -.392, .185), np.array([.044, .040, .042]) * u, k=.025 * u, mat=m); mus([(.104, -.405, .185), (.128, -.452, .222), (.150, -.462, .275), (.150, -.440, .280 + .085 * t)], [.028, .027, .020, .004], k=.004, mat=mat_teeth)
                mus([(.030, -.425, .198), (.032, -.442, .235)], [.011, .006], k=.002, mat=mat_teeth)
            mus([(.055, -.40, .43), (.10, -.375, .40), (.155, -.32, .375)], [.005, .007, .004], k=.016, mode='sub', mat=None); mus([(0, -.445, .50), (.04, -.43, .492)], [.007, .005], k=.012, mode='sub', mat=None)

    def _orc_face(s, f, m, mus, ell, Md):
        "age and temper: broad nostrils, forehead furrows, hollow cheeks, deep folds beside the mouth, cleft chin, strings of the neck"
        h, u = s.h, s.hs; d = s.Rhead @ FRONT; sub = dict(mode='sub', mat=None)
        def at(x, z, out=0., y0=-.02): o = h(x, y0, z); r = f.rays(o[None], d[None], 0, .75 * u, first=False)[0]; return (x, y0 - r / u - out, z)
        ell((.222, -.330, .285), (.055, .050, .090), rot(Y, 18), k=.09, **sub); mus([(.150, -.322, .405), (.215, -.268, .425), (.285, -.13, .452)], [.026, .034, .024], k=.070)       # hollow cheek under a hard cheekbone
        ell((.086, -.444, .340), (.032, .040, .028), rot(Z, 24), k=.045); ell((.052, -.488, .318), (.022, .030, .015), rot(Z, 20), k=.006, **sub); mus([(.118, -.415, .372), (.126, -.405, .335), (.108, -.420, .304)], [.004, .008, .004], k=.016, **sub)     # nostrils
        for i, z in enumerate((.660, .712)): mus([at(.012 + .02 * i, z - .012, .001), at(.080, z + .006, .0), at(.165 - .025 * i, z - .010, .003)], [.0010, .0042 - .001 * i, .0010], k=.036, **sub)
        mus([at(.118, .352, -.001), at(.148, .290, -.001), at(.170, .220, .003)], [.004, .0095, .001], k=.030, **sub); mus([at(.160, .170, .001), at(.176, .125, .001), at(.178, .080, .004)], [.002, .0080, .001], k=.030, **sub)
        mus([at(.0, .100, .004), at(0, .062, .004), at(0, .030, .006)], [.003, .010, .004], k=.030, **{**sub, **Md})
        for z, e in ((.500, .530), (.478, .470), (.455, .420)): mus([(.215, -.290, z), (.262, -.205, e)], [.0048, .001], k=.012, **sub)       # crow's feet
    def hand_mask(s, V, back=.015):
        "True where a point belongs to a hand (skin) and not to the sleeve; back = metres of bare wrist"
        k = np.zeros(len(V), bool)
        for S in 'LR': w = s.J['wrist.' + S]; d = unit(s.J['hand.' + S] - w); q = V - w; k |= (q @ d > -back) & (np.linalg.norm(q, axis=1) < .16 * s.H)
        return k
    def limb_uv(s, m):
        "gives a sculpted mesh pattern coordinates (metres around / along every limb) for chain mail, quilting, weave"
        J = s.J; seg = [(s.T(0, 0, .52), s.T(0, 0, .80), .10, .13)] + [(J[a + S], J[b + S], r, r) for S in ('.L', '.R') for a, b, r in (('shoulder', 'elbow', .036 * s.p['arm']), ('elbow', 'wrist', .028 * s.p['arm']), ('thigh', 'knee', .045 * s.p['leg']), ('knee', 'ankle', .032 * s.p['leg']))]
        best = np.full(len(m.V), 1e9); uv = np.zeros((len(m.V), 2))
        for a, b, r, ru in seg:
            d = unit(b - a); L = np.linalg.norm(b - a); t = (m.V - a) @ d; q = m.V - a - np.clip(t, 0, L)[:, None] * d; k = np.linalg.norm(q, axis=1) / (r * s.H); w = m.V - a - t[:, None] * d; f = unit(FRONT - d * (FRONT @ d)); o = np.cross(d, f); u = np.arctan2(w @ o, w @ f) * ru * s.H; i = k < best; best[i] = k[i]; uv[i] = np.stack([u, t], 1)[i]
        m.set(uv=uv); return m
