"""Predator head (wolf, hyena) in its own frame: f forward, y left, z up, in sheet pixels; the jaw is modelled open and closed again for the rest pose."""
from bau import *
class HeadFrame:
    def __init__(s, sheet, c, pitch, hinge, open_, scale=1., fc=1., yc=1., mz=1., x0=38.):
        """fc shortens everything in front of the skull centre, yc widens the head"""
        s.w = np.array([fc, yc]); s.mz, s.x0 = mz, x0
        s.s, s.c, s.p, s.h, s.o, s.k = sheet, np.array(c, float), np.radians(pitch), np.array(hinge, float), np.radians(open_), scale
    def loc(s, p, jaw=False):
        p = np.atleast_2d(np.array(p, float)).copy()
        if jaw: d = p-s.h; ca, sa = np.cos(s.o), np.sin(s.o); p = s.h+np.stack([d[:, 0]*ca+d[:, 2]*sa, d[:, 1], -d[:, 0]*sa+d[:, 2]*ca], 1)
        p[:, 0] = np.where(p[:, 0] > s.x0, s.x0+(p[:, 0]-s.x0)*s.mz, p[:, 0]); p[:, 0] = np.where(p[:, 0] > 0, p[:, 0]*s.w[0], p[:, 0]); p[:, 1] *= s.w[1]; return p*s.k
    def __call__(s, p, jaw=False):
        p = s.loc(p, jaw); ca, sa = np.cos(s.p), np.sin(s.p); f, z = p[:, 0]*ca+p[:, 2]*sa, -p[:, 0]*sa+p[:, 2]*ca; return s.s(np.stack([s.c[0]-f, s.c[1]-z, p[:, 1]], 1))
    def inv(s, P):
        q = s.s.px(P); f, z = s.c[0]-q[..., 0], s.c[1]-q[..., 1]; ca, sa = np.cos(s.p), np.sin(s.p); x = (f*ca-z*sa)/s.k; x = np.where(x > 0, x/s.w[0], x); x = np.where(x > s.x0, s.x0+(x-s.x0)/s.mz, x); return np.stack([x, q[..., 2]/s.k/s.w[1], (f*sa+z*ca)/s.k], -1)
    def close(s, P, frac=.82):
        """turn points of the open jaw back"""
        h = s.s.k; H = s(s.h[None])[0]; a = s.o*frac; d = P-H; ca, sa = np.cos(a), np.sin(a); return H+np.stack([d[:, 0]*ca-d[:, 2]*sa, d[:, 1], d[:, 0]*sa+d[:, 2]*ca], 1)
def build(H, S, kind):
    k = S.k*H.k; w = kind == 'wolf'; P = []; J = []
    def U(pts, r, kk=5, flat=(1, 1, 1), op='+', j='head'): P.append(Part(H(pts), np.array(r, float)*k, j, flat, kk*k, op)); return P[-1]
    def L(pts, r, kk=5, flat=(1, 1, 1), j='jaw'): P.append(Part(H(pts, True), np.array(r, float)*k, j, flat, kk*k)); return P[-1]
    if w:
        U([(-6, 0, 2), (8, 0, 5)], [38, 34], 6); U([(24, 0, 3), (46, 0, -2), (74, 0, -6), (98, 0, -8)], [31, 23, 18.5, 14], 8, (1, 1.18, 1)); U([(40, 11, -9), (72, 8.5, -12), (96, 6, -13)], [15, 12.5, 9.5], 7, (1, 1.2, 1))
        U([(55, 5, 5.5), (46, 14.5, 12.9), (31, 28, 23.5), (8, 37, 26)], [6.6, 7.4, 8, 6], 3.2); U([(42, 19, -8), (18, 35, -8), (-10, 43, -10)], [11, 16, 19], 10); U([(-12, 30, -24), (6, 37, -20)], [20, 17], 10)
        U([(6, 33, -23), (22, 31, -26), (36, 27, -23), (62, 22, -25), (86, 17, -24), (103, 6, -21)], [4.2, 3.0, 3.0, 2.9, 3.0, 2.8], 4); lips = [P[-1]]; eye = (41.5, 18.8, 8.5); er = 11.2
        for i, f in enumerate((50, 59, 68, 77)): U([(f+4, 2, 23.5-i*2.6), (f, 12, 18.5-i*2.4), (f-7, 21, 7.5-i*2.6), (f-11, 24, -3-i*2.4)], [3.2, 4.2, 4.0, 2.2], 3.0)
        U([(74, 14, -9), (92, 11, -12)], [7.5, 7], 6)
        U([(108, 0, -2), (121, 0, -3)], [9.2, 8.4], 3, (1, 1.22, .92))
        L([(0, 27, -28), (28, 22, -35), (58, 14, -36), (84, 5, -34)], [14, 12.5, 11.5, 10], 8, (1, 1.2, 1)); L([(20, 0, -42), (60, 0, -42), (86, 0, -37)], [11, 11, 10], 10, (1, 1.5, .8)); L([(-4, 29, -24), (12, 27, -29)], [9, 7], 9)
    else:
        U([(-8, 0, 4), (12, 0, 6)], [47, 43], 6); U([(30, 0, 2), (56, 0, 0), (86, 0, -6), (104, 0, -8)], [35, 28, 25, 21], 10); U([(48, 13, -10), (80, 12, -15), (104, 9, -17)], [19, 16, 13], 8)
        U([(52, 9, 14.5), (45, 22, 22.5), (28, 39, 28.5), (6, 48, 24)], [9, 9, 10, 8], 4); U([(42, 26, -6), (16, 42, -8), (-14, 50, -8)], [15, 19, 21], 9); U([(-12, 34, -28), (6, 42, -26)], [21, 18], 9)
        U([(6, 39, -28), (24, 35, -31), (42, 29, -28), (70, 25, -29), (96, 18, -28), (110, 7, -25)], [7, 5, 5, 5, 5, 4.4], 4); lips = [P[-1]]; eye = (42, 27.5, 12); er = 11.5
        U([(108, 0, -3), (119, 0, -5)], [15, 13.5], 3, (1, 1.12, .92))
        L([(0, 36, -34), (30, 32, -42), (64, 23, -44), (94, 8, -42)], [13, 11, 11, 11], 8); L([(20, 0, -50), (64, 0, -50), (96, 0, -45)], [11, 11, 11], 10, (1, 1.7, .8)); L([(-4, 39, -30), (12, 37, -36)], [12, 9], 9)
    a = (((2, 37, -26), (30, 33, -29), (60, 25, -29), (84, 15, -27.5), (94, 5, -27)), 2.6) if w else (((2, 44, -33), (32, 41, -35), (66, 31.5, -36), (94, 17, -34), (104, 6, -33)), 4.6); L(list(a[0]), a[1], 4); lips.append(P[-1])
    if not w:
        for i, f in enumerate((62, 73, 84)): U([(f+4, 3, 26-i*2.4), (f, 17, 20.5-i*2.6), (f-8, 28, 6-i*2.6)], [2.6, 3.6, 2.6], 3.6)
    # soft corner of the mouth: skin from cheek to jaw
    for (f0, y0, zu, zl), q in zip(((-2, 31, -24, -31), (8, 30, -24, -32), (17, 28, -24, -34), (24, 26.5, -24.5, -35)) if w else ((-2, 41, -31, -40), (10, 40, -31, -41), (21, 38, -31, -43), (30, 36, -31, -45)), (6.5, 6, 5, 4)):
        a, b = H([(f0, y0, zu)])[0], H([(f0, y0-1, zl)], True)[0]; P.append(Part([a, (a+b)/2+H([(-.8*(q < 5)*4, -1, 0)])[0]-H([(0, 0, 0)])[0], b], np.array([1, .85, 1])*q*k*(1 if w else 1.3), ['head', 'head', 'jaw'], (1, .8, 1), 6*k))
    # eye opening, nostrils
    e = np.array(eye, float); q = er/8.4; P.append(Part(H([e+np.array([9, -1.5, -2.5])*q, e+np.array([5, 5, .2])*q, e+np.array([-4, 9, 3.4])*q]), np.array([2.4, 5.2, 2.6] if w else [2.2, 4.4, 2.4])*k*q, 'head', (1, 1, .8), 1.6*k, '-'))
    n = (130, 5, -4) if w else (123, 8, -4); P.append(Part(H([n, (n[0]-9, n[1]+1, n[2]+2)]), np.array([3.4, 2.4])*k*(1 if w else 1.3), 'head', (1, 1, 1), 1.5*k, '-')); P.append(Part(H([(n[0]-1, n[1]+4, n[2]-2), (n[0]-7, n[1]+8, n[2]+1)]), np.array([2.0, 1.4])*k*(1 if w else 1.3), 'head', (1, 1, 1), 1.5*k, '-'))
    # ears
    if w: E1 = Part(H([(-10, 30, 24), (-11, 37, 52), (-12, 41, 78), (-14, 43, 108)]), np.array([25, 23, 14, 1])*k, 'earL', (1, .8, 1), 5*k); E2 = Part(H([(9, 37, 40), (7, 42, 58), (1, 44, 76), (-6, 44, 98)]), np.array([13, 15, 9, 1])*k, 'earL', (1, 1, 1), 2*k, '-')
    else: E1 = Part(H([(-8, 40, 30), (-10, 55, 62), (-11, 60, 82)]), np.array([25, 34, 34])*k, 'earL', (.66, .96, 1), 7*k); E2 = Part(H([(13, 58, 60), (12, 63, 80)]), np.array([23, 25])*k, 'earL', (.9, .95, 1), 2*k, '-')
    P += [E1, E2]
    # ---- hard pieces
    X = []; ivc = np.array([.80, .68, .47]); base = np.array([.50, .30, .15])
    def tooth(p, d, ln, r, jaw, bend=.25, fl=1.):
        p = np.array(p, float); d = nrm(np.array(d, float)); t = np.linspace(0, 1, 9)[:, None]; b = np.array([-1., 0, 0])*bend*ln; C = H(p+d*ln*t+b*t*t, jaw); rr = r*k*np.maximum((1-t[:, 0]**1.6), .03); v, f = tube(C, np.stack([rr*fl, rr], 1), 12); a = np.r_[np.repeat(t[:, 0], 12), 0, 1]; m = np.clip(a*2.2, 0, 1)[:, None]; X.append((M(v, f, base*(1-m)+ivc*m, .28, kind='tooth'), jaw))
    q = dict(uc=(90, 11.5, -19), lc=(83, 9.5, -31), cl=25, cr=5., inc=(100, 0, -19), ili=(90, 0, -29), iw=7.5) if w else dict(uc=(99, 17, -23), lc=(92, 14, -36), cl=28, cr=7, inc=(112, 0, -24), ili=(99, 0, -36), iw=11.5)
    for s in (1, -1):
        g = np.array([1, s, 1]); tooth(q['uc']*g, (.12, .10*s, -1), q['cl'], q['cr'], False); tooth(q['lc']*g, (.22, .18*s, 1), q['cl']*.92, q['cr']*.95, True, .3)
        for i, x in enumerate((.17, .5, .83)): y = q['iw']*x*s; tooth(np.array(q['inc'])+[-abs(x)*6, y, 0], (.15, 0, -1), q['cl']*(.30+.08*i), q['cr']*.55, False, .1); tooth(np.array(q['ili'])+[-abs(x)*5, y*.9, 0], (.2, 0, 1), q['cl']*(.28+.06*i), q['cr']*.5, True, .1)
        A, B = np.array(q['uc'], float), np.array((40, 19, -23) if w else (46, 28, -30), float); A2, B2 = np.array(q['lc'], float), np.array((36, 19, -30) if w else (40, 28, -36), float)
        for i, x in enumerate((.24, .42, .62, .84)): z = (.36, .42, .58, .5)[i]; tooth((A+(B-A)*x)*g, (0, 0, -1), q['cl']*z, q['cr']*.95, False, .12, .7); tooth((A2+(B2-A2)*x)*g, (0, 0, 1), q['cl']*z*.9, q['cr']*.9, True, .12, .7)
    # gums, palate, tongue, throat
    red = np.array([.46, .13, .11]); dk = np.array([.14, .035, .035]); wid = 1. if w else 1.45; fx = 0 if w else 8
    def flesh(pts, r, jaw, col, seg=26, n=40, shape=None, rough=.28): C = curve(H(pts, jaw), n); rr = np.array([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), np.array(r)[:, i]) for i in (0, 1)]).T*k; v, f = tube(C, rr, seg, shape); X.append((M(v, f, col, rough, kind='flesh'), jaw)); return X[-1][0]
    z = 0 if w else -7; flesh([(4, 0, -20+z), (40, 0, -17+z), (80+fx, 0, -17+z), (97+fx, 0, -18+z)], [(20*wid, 4), (17*wid, 4), (11.5*wid, 3.5), (5*wid, 3)], False, red*.75, shape=lambda a, t: 1+.03*np.sin(t*70))
    flesh([(0, 0, -33+z*1.2), (40, 0, -34+z*1.2), (74+fx, 0, -33+z*1.2), (90+fx, 0, -31+z*1.2)], [(20*wid, 3), (17*wid, 3), (10*wid, 3), (5*wid, 3)], True, red*.7)
    t = flesh([(2, 0, -26+z*1.2), (30, 0, -23+z*1.2), (58, 0, -22+z*1.2), (76+fx, 0, -25+z*1.2)], [(13*wid, 7), (13*wid, 6), (11.5*wid, 5), (5*wid, 2.5)], True, np.array([.62, .20, .18]), shape=lambda a, t: 1-.22*np.exp(-((a-np.pi/2)/.22)**2)); t.kind = 'tongue'
    th = H([(8, 0, -26+z)])[0]; u, vv = np.meshgrid(np.linspace(0, np.pi, 24), np.linspace(0, 2*np.pi, 32, endpoint=False), indexing='ij'); G = np.stack([np.cos(u)*12, np.sin(u)*np.cos(vv)*24*wid, np.sin(u)*np.sin(vv)*17*wid], -1).reshape(-1, 3)*k; X.append((M(*orient(th+G, grid_faces(24, 32, True)), dk, .4, kind='flesh'), False))
    # eyeballs
    ec = H([e])[0]; er *= k; u, vv = np.meshgrid(np.linspace(0, np.pi, 40), np.linspace(0, 2*np.pi, 48, endpoint=False), indexing='ij'); look = nrm((H([e+[10, 5.2 if w else 5.5, -1.0]])-ec)[0]); s1 = nrm(np.cross([0, 0, 1.], look)); s2 = np.cross(look, s1); G = (np.cos(u)[..., None]*look+np.sin(u)[..., None]*(np.cos(vv)[..., None]*s1+np.sin(vv)[..., None]*s2)).reshape(-1, 3); a = u.ravel(); iris = np.array([1., .66, .08])*(1+.25*np.sin(vv.ravel()*23)*.5)[:, None]; iris = iris*np.interp(a, [.2, .42, .56], [1.15, .85, .35])[:, None]; c = np.where((a < .20)[:, None], .012, np.where((a < .56)[:, None], iris, np.array([.34, .22, .12]))); Ey = M(*orient(ec+G*er*(1+.05*np.exp(-(a/.4)**2))[:, None], grid_faces(40, 48, True)), c, .06, kind='eye'); X.append((Ey, False)); X.append((M(Ey.v*[1, -1, 1], Ey.f[:, ::-1], Ey.c, .06, kind='eye'), False))
    return P, X, dict(eye=e, wolf=w, earin=E2, lips=lips)

def paint(H, P, info, v, base):
    """skin colours by place: nose, lips, rims of the eyes and ears"""
    q = H.inv(v); q[:, 1] = np.abs(q[:, 1]); w = info['wolf']; k = H.s.k*H.k; c = base.copy(); r = np.full(len(v), .72); st = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)
    dk = np.array([.085, .072, .070] if w else [.055, .045, .042]); nz = np.linalg.norm((q-([117, 0, -3] if w else [116, 0, -4]))/([13/H.w[0]/H.mz, 13.5, 11] if w else [16/H.w[0], 19, 16]), axis=1); m = st(1.08, .92, nz); e = np.linalg.norm((q-info['eye']-[3, 4, .5])/([14, 14, 8.5] if w else [15, 15, 9]), axis=1); m2 = st(1.25, .8, e)*.92
    qj = v.copy(); import types; up = q[:, 2]; lipz = (-20 if w else -26); f = q[:, 0]; near = np.min([p.dist(np.c_[v[:, 0], np.abs(v[:, 1]), v[:, 2]]) for p in info['lips']], 0)/k; m3 = st(2.0, .3, near)*st(-6, 6, f)*.95
    ei = info['earin'].dist(np.c_[v[:, 0], np.abs(v[:, 1]), v[:, 2]])/k; m4 = st(3, 0, ei)*(.40 if w else .42); mm = 1-(1-m)*(1-m2)*(1-m3); fo = st(40, 52, q[:, 0])*st(92, 82, q[:, 0])*st(-6, 2, q[:, 2])*(.5+.5*np.cos((q[:, 0]+.55*q[:, 1])/9*2*np.pi))**2*.55 if w else 0*r; c = c*(1-fo[:, None]*np.array([.75, .85, .9])); c = c*(1-m4[:, None])+np.array([.20, .12, .09])*m4[:, None]; c = c*(1-mm[:, None])+dk*mm[:, None]; r = r*(1-mm)+.36*mm; r = np.where(m > .5, .46 if w else .30, r); return c, r, np.maximum(np.maximum(m, m3), m2), m4
