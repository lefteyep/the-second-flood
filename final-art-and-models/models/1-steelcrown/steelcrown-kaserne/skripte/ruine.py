"""Die gefallene Kaserne der Steelcrown: aufgerissene Mauern, Turmstumpf, gestuerzter Helm, Dachgerippe, verstreute Stahlfedern."""
from mensch import *
def H(L, *h): x = np.linspace(0, L, len(h)); return lambda s: np.interp(s, x, h)
def rundbruch(m, c, R, h, r, ton=.95):
    """aufgebrochene Bastion: h(w) Hoehe rundum"""
    st = lambda w: np.maximum(.25, h(w)+.16*np.sin(np.floor(w*R/.36)*2.4)+.09*np.sin(np.floor(w*R/.36)*5.1)); rundmauer(m, c, R, .0, 2.9, r, an=.055, oben=st, ton=ton); K = lambda q, y, w: np.stack([c[0]+q*np.sin(w), y, c[1]+q*np.cos(w)], -1); ri = R-.42
    for i in range(3):
        a, b = 2*pi*i/3, 2*pi*(i+1)/3; W = lambda u, a=a, b=b: a+(b-a)*u; m.gruppe = 'mauer'; m.fl(lambda u, v, W=W: K(ri+0*u, (st(W(u))-.14)*v, W(u)), 13, 3, 'mauer', lambda u, v: (.1+.6*u, 1-.6*v), aussen=-A(np.sin((a+b)/2), 0, np.cos((a+b)/2)), ton=ton*.7)
        m.fl(lambda u, v, W=W: K(R+(2.9-st(W(u)))*.055*(1-v)-(R-ri)*v, st(W(u))-.14*v, W(u)), 19, 3, 'rest', lambda u, v: (.02+.96*u, .3+.3*v), aussen=up, ton=ton)
    for i in range(15):
        w = 2*pi*(i+r.uniform(.2, .8))/15; X = np.stack([A(np.cos(w), 0, -np.sin(w)), up, A(np.sin(w), 0, np.cos(w))]); m.gruppe = 'bruch'; block(m, K(R-r.uniform(.12, .3), float(st(np.array(w)))+.08, np.array(w)), X, (r.uniform(.18, .27), r.uniform(.10, .16), r.uniform(.15, .22)), r, r.uniform(.95, 1.12), .035, .03, bruch=.3)
def lose_feder(m, p, w, neig, r, L=2.2, W=.7, roll=0., ton=1.):
    """liegende Stahlfeder"""
    p = A(*p); d = A(np.cos(w)*np.cos(neig), np.sin(neig), np.sin(w)*np.cos(neig)); s = nrm(np.cross(up, d)); n = nrm(np.cross(d, s)*np.cos(roll)+s*np.sin(roll)); n = n if n[1] > 0 else -n; feder(m, lambda t: p+(np.asarray(t)[..., None]-.5)*L*d, lambda t: np.broadcast_to(n, np.shape(t)+(3,)), r, W, L, ('feder', 'feder2')[int(r.integers(0, 2))], (.02, .04), kruemm=r.uniform(-.2, .45), nv=11, rueck=True, ton=ton)
def bau():
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(91); hx, zv, zh = 4.85, 1.35, -4.35; platz(m, -5.4, 5.4, -4.8, 5.2, 'erde', .0); platz(m, -4.7, 4.7, zh+.1, 3.9, y=.03)
    bruchwand(m, (-hx, zh), (-hx, zv), LI, H(5.7, 2.9, 3.4, 2.1, 1.2, 1.9, 2.4), r); bruchwand(m, (hx, zv), (hx, zh), RE, H(5.7, .9, .6, 1.4, 1.0, 2.3, 3.3), r); bruchwand(m, (hx, zh), (-hx, zh), HI, H(9.7, 3.3, 3.8, 2.4, 1.3, 1.7, 3.0, 3.6, 2.9), r, scharten=[(.12, 1.9), (.83, 1.9)])
    bruchwand(m, (-hx, zv), (-1.3, zv), V, H(3.55, 2.4, 2.9, 1.7, 2.2), r, scharten=[(.35, 1.45)]); bruchwand(m, (1.3, zv), (hx, zv), V, H(3.55, 1.5, .8, 1.1, .9), r)
    for x, z, n, h in ((-hx, .75, LI, 2.0), (-hx, -3.75, LI, 2.6), (hx, -3.75, RE, 2.2), (hx, -.75, RE, .9), (-3.75, zv, V, 1.9)): strebe(m, x, z, n, h, r)
    # Turmstumpf
    k = [A(1.42*np.sin(w), 0, 1.45+1.42*np.cos(w)) for w in pi/8+np.arange(8)*pi/4]; h = [4.3, 3.1, 1.9, 1.5, 2.2, 3.7, 4.9, 5.2]
    for i in range(8): a, b = k[i-1], k[i]; n = nrm((a+b)/2-A(0, 0, 1.45)); bruchwand(m, (a[0], a[2]), (b[0], b[2]), n, H(1.09, h[i-1], (h[i-1]+h[i])/2+.1, h[i]), r, .34)
    # Torhaus und Wehrgang
    for q, hh in ((-1, (2.9, 3.2)), (1, (1.6, 1.1))): bruchwand(m, *(((-1.42, 4.5), (-.92, 4.5)) if q < 0 else ((.92, 4.5), (1.42, 4.5))), V, H(.5, *hh), r, .5); bruchwand(m, *(((-1.42, 2.9), (-1.42, 4.5)) if q < 0 else ((1.42, 4.5), (1.42, 2.9))), A(q, 0, 0), H(1.6, *(hh[::-1] if q > 0 else (2.0, 3.0))), r, .45)
    bruchwand(m, (-3.62, 4.1), (-1.42, 4.1), V, H(2.2, 1.7, 2.0, 1.2), r, .5); bruchwand(m, (1.42, 4.1), (3.62, 4.1), V, H(2.2, .5, .9, 1.5), r, .5)
    rundbruch(m, (-4.75, 3.95), 1.32, lambda w: 1.9+.8*np.cos(w-3.9)+.3*np.sin(3*w), r); rundbruch(m, (4.75, 3.95), 1.32, lambda w: 1.35+.75*np.cos(w-2.4)+.25*np.sin(2*w+1), r)
    kanone(m, 3.55, .02, 5.75, 2.1, r, 1.05, .05); m.gruppe = 'tor'
    M0 = m.M; m.M = (drehe((1, 0, 0), 1.25)@drehe((0, 0, 1), .16), A(.35, .28, 5.0))                            # Fallgatter liegt davor
    for x in np.linspace(-.8, .8, 6): balken(m, (x, 0, 0), (x, 1.9, 0), .042, .045, V, r, 1.3, insel='eisen')
    for y in (.3, .75, 1.2, 1.65): balken(m, (-.85, y, .04), (.85, y, .04), .036, .036, up, r, 1.2, insel='eisen')
    m.M = M0
    # gestuerzter Helm: liegt schraeg ueber der rechten Halle
    d = nrm(A(.86, -.20, -.46)); u2 = nrm(np.cross(np.cross(d, up), d)); s2 = np.cross(d, u2); Mh = np.stack([s2, d, u2], 1); Mh = Mh if np.linalg.det(Mh) > 0 else np.stack([-s2, d, u2], 1); m.M = (Mh, A(1.15, 2.05, .2)-Mh@A(0, 8.95, 0)); helm(m, 0, 0, 8.95, 12.9, 1.75, r); m.M = None
    # Dachgerippe
    m.gruppe = 'balken'
    for p, q, w in (((-4.7, 2.6, -.4), (-.5, 5.0, -1.2), .13), ((-4.75, 2.9, -2.0), (-1.2, 4.9, -2.3), .13), ((-4.6, 3.1, -3.6), (-.9, 5.3, -3.4), .13), ((-1.6, 4.75, .2), (-1.3, 5.1, -4.2), .14), ((-3.6, .4, -1.0), (-1.0, 2.0, 1.0), .12), ((.4, .3, -3.9), (2.6, 2.3, -2.4), .12), ((3.4, .3, 2.0), (4.9, 1.9, -.8), .12), ((-2.8, .3, 2.6), (-.8, .9, 3.6), .10), ((1.4, .25, 2.6), (3.6, .5, 3.4), .12), ((-.6, .2, 5.6), (1.6, .35, 6.0), .10), ((-5.9, .1, -2.4), (-5.1, 1.6, -1.0), .10)): balken(m, p, q, w, w*1.15, None, r, .85)
    # Reste der linken Schwinge haengen am Gerippe
    P0, P1 = A(-1.45, 5.15, 0), A(-4.75, 3.05, 0)
    def S(a, b): a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); q = P0+(P1-P0)*a[..., None]; return np.stack([q[..., 0], q[..., 1]-.25*np.sin(a*pi)-.35*b*(1-a), -.7-3.4*b], -1)
    dachflaeche(m, S, 3.9, 3.4, r, .42, ton=.85, a0=.30, a1=.98, rueck=True)
    for a0, L, n, W, hh in ((.45, .75, 5, .95, .07), (.18, .52, 5, .80, .13)):
        for i in range(n):
            b0 = .06+.88*(i+.5)/n+r.normal(0, .02); C, N = aufdach(S, a0, b0, a0+L*r.uniform(.85, 1.1), b0+r.normal(.04, .05)); feder(m, C, N, r, W, L*3.9, ('feder', 'feder2')[i % 2], (hh-.02, hh+.05+.02*(i % 2)), kruemm=r.uniform(0, .5), nv=11, rueck=True, ton=.85)
    for p, w, ne, L in (((-2.9, 1.15, -1.9), .6, .45, 2.6), ((-1.6, 1.0, -.6), 2.2, .3, 2.4), ((-.4, 1.0, -2.7), 1.2, .35, 2.6), ((-2.6, .9, .4), -.5, .3, 2.2), ((1.0, .95, -3.2), 2.6, .3, 2.3), ((3.6, .8, -2.9), .4, .5, 2.4), ((-5.9, .14, .9), 1.9, .03, 2.3), ((5.95, .14, -1.7), 1.3, .05, 2.3), ((-2.3, .16, 5.45), .2, .04, 2.2), ((2.3, .5, 3.0), 2.7, .25, 2.0), ((-.2, .75, 3.1), 1.0, .4, 1.9), ((.9, .13, 6.35), 2.9, .02, 1.7), ((-3.3, .8, 2.7), 1.4, .3, 2.0), ((3.9, .5, .4), 2.2, .3, 2.2)): lose_feder(m, p, w, ne, r, L, r.uniform(.68, .92), r.normal(0, .25), r.uniform(.8, 1.05))
    fahnentuch(m, -1.82, 1.62, 3.6, r, 2.3, 1.0); zz = zausel(r, 61, .25, 9); segel(m, (A(-1.25, 1.35, 4.55), A(1.2, .95, 4.6), A(1.5, .16, 6.0), A(-1.0, .2, 5.85)), .10, r, ton=.9, zer=lambda u: zz(u)*(.78+.18*np.sin(u*9+1)))
    for (cx, cz, n, w, g, hoch) in ((-2.4, -1.4, 30, 1.6, .46, .55), (1.6, -1.8, 34, 1.7, .50, .75), (0, 1.5, 16, .8, .42, .9), (3.6, .2, 16, .9, .42, .4), (0, 3.4, 16, .8, .36, .3), (3.0, 3.1, 14, .9, .40, .3), (-2.7, 2.8, 12, .8, .36, .25), (4.7, 3.9, 14, .7, .38, .5), (-4.7, 3.9, 10, .5, .36, .6)):
        for i in range(n): a, b = r.normal(0, 1, 2); q = np.exp(-(a*a+b*b)*.7); brocken(m, r, cx+a*w*.75, cz+b*w*.75, g*r.uniform(.5, 1.15), hoch*q)
    for x, z, g in ((5.6, .6, .36), (5.5, -3.0, .34), (-5.5, -.4, .36), (6.3, 3.0, .32), (2.6, -5.0, .36), (-1.6, -5.0, .32), (2.4, 5.4, .34), (-3.2, 5.3, .30), (5.4, 5.7, .34), (-6.3, 5.0, .28)): brocken(m, r, x, z, g, -.03)
    fass(m, -3.9, 5.75, r, liegend=.7); erdsaum(m, [(-6.0, 4.6), (-6.0, 3.0), (-5.3, 2.2), (-5.3, -4.7), (5.3, -4.7), (5.3, 2.2), (6.0, 3.0), (6.0, 4.6), (4.75, 5.3), (3.6, 4.7), (1.7, 4.9), (1.6, 5.2), (-1.6, 5.2), (-1.7, 4.9), (-3.6, 4.7), (-4.75, 5.3)], r, .95, .16)
    return fertig(m), dict(nr=3)
if __name__ == '__main__': m, _ = bau(); d = m.spiel(); print([len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
