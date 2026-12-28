"""Die gefallene Kaserne der Greentusk: aufgeplatzter Buckel, verbogene Eisenrippen, umgestuerzter Schmiedeturm, Amboss im Dreck, Restglut."""
from orc import *
def H(L, *h): x = np.linspace(0, L, len(h)); return lambda s: np.interp(s, x, h)
def rippe(m, S, b, a0, a1, r, w=.11, knick=0.):
    """verbogene Eisenrippe des Buckels von a0 bis a1, das freie Ende haengt"""
    T = np.linspace(a0, a1, 7); ph = r.uniform(0, 6); P = [S(np.array(a), np.array(b))+A(.08*np.sin(3*i+ph), -knick*(i/6)**3, .10*np.sin(2*i+ph)+.35*knick*(i/6)**2) for i, a in enumerate(T)]; m.gruppe = 'strebe'; m.rohr(spl(P), lambda v: w*np.interp(v, [0, .8, 1], [1.15, .9, .45]), 6, 14, 'leiste', off=r.uniform(), ton=r.uniform(.7, 1.0), breit=.9)
def liegt(m, p, w, neig, r, b=1.9, h=1.4, insel=None, ton=1., woelb=.22):
    """herabgestuerzte Platte: p Mitte, w Richtung der Laenge, neig Neigung"""
    p = A(*p); d = A(np.cos(w)*np.cos(neig), np.sin(neig), np.sin(w)*np.cos(neig)); s = nrm(np.cross(up, d)); n = nrm(np.cross(d, s)); n = n if n[1] > 0 else -n
    F = lambda u, v: p+((np.asarray(u)-.5)*b)[..., None]*s+((np.asarray(v)-.5)*h)[..., None]*d+(woelb*(1-(2*np.asarray(u)-1)**2))[..., None]*n
    def N(u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return nrm(n+((2*u-1)*4*woelb/b)[..., None]*s)
    platte(m, F, N, r, insel or ('platte1', 'platte2')[int(r.integers(0, 2))], b, h, h=(.03, .06), ton=ton, tief=.26)
from schmiede import Rumpf, rumpf, mauerkranz, grundplatten, grosses_tuch, deckplatten, eisenband, klumpen, glutloch, kettenweg, zig, ZV
def bau():
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(77); R = rumpf(3); X = 4.15
    platz(m, -4.8, 4.8, -6.4, 5.0, 'erde', .0); platz(m, -3.7, 3.7, -5.4, 3.2, 'kohle', y=.05)
    # Grundmauern: links hinten steht noch ein Viertel mit Dach und Tuch, rechts und vorn liegt alles offen
    pa, pb = .13, .47; E_ = lambda p: R.wand(np.array(p), np.array(0.)); K_ = [E_(p) for p in np.r_[np.linspace(.004, .996, 19)]]
    ho = lambda p: np.interp(p, [0, .06, .12, .16, .46, .50, .55, .62, .70, .76, .82, .90, 1], [1.7, 1.1, 1.8, 2.2, 2.2, 1.7, 1.1, 1.9, .8, .5, 1.3, .6, 1.5])+.18*np.sin(p*90)
    for i in range(18):
        q0, q1 = K_[i], K_[i+1]; p0, p1 = .004+.992*i/18, .004+.992*(i+1)/18; z, dx, dz = R.achse(np.array((p0+p1)/2)); L = float(np.hypot(*(q1-q0)[[0, 2]])); bruchwand(m, tuple(q0[[0, 2]]), tuple(q1[[0, 2]]), nrm(A(float(dx), 0, float(dz))), H(L, *[float(ho(p0+(p1-p0)*k)) for k in (0, .35, .7, 1)]), r, .6)
    for q, h in ((-1, (2.0, 2.4, 1.3)), (1, (1.2, .7, .4))): bruchwand(m, (q*X, 3.6) if q < 0 else (1.95, 3.6), (-1.95, 3.6) if q < 0 else (X, 3.6), V, H(2.2, *h), r, .6)
    for p in (.05, .155, .25, .345, .44, .56, .66, .86): eisenband(m, R, p, r) if p < .45 else balken(m, E_(p)*1.03-up*.1, E_(p)*1.03+up*float(ho(p)*.9)+A(r.normal(0, .2), 0, r.normal(0, .2)), .25, .12, V, r, .9, insel='leiste', wack=.05)
    grundplatten(m, R, .5, pa, pb, .05); rand = lambda p: np.exp(-(np.abs(p-.5)/(R.bog/R.U*.42))**4); grosses_tuch(m, R, r, lambda p: .30+.28*rand(p)+.03*np.sin(p*70), pa=pa+.01, pb=pb-.015, riss=.02); deckplatten(m, R, r, .30, pb+.01, .22, .58, 3, 1.45, h=(.18, .42)); deckplatten(m, R, r, pa, .27, .05, .36, 2, 1.3, h=(.2, .42))
    fuss = lambda q, b: (lambda c: balken(m, (float(c[0]), -.1, float(c[2])), c+up*.1, .15, .15, A(q, 0, 0), r, .8, insel='leiste', wack=.03))(R(np.array(R.seite(q, ZV-.3-(ZV+2.9)*b)), np.array(1.)))
    S2 = lambda a, b: R(np.array(R.seite(-1 if a < 0 else 1, ZV-.3-(ZV+2.9)*float(b))), np.array(abs(float(a))))
    for b, a in ((.06, -.45), (.28, -.10)): rippe(m, S2, b, -1.0, a, r, .15, r.uniform(.2, .7)); fuss(-1, b)
    for b, a in ((.10, .55), (.44, .62), (.66, .28), (.92, .12)): rippe(m, S2, b, 1.0, a, r, .15, r.uniform(.1, .6)); fuss(1, b)
    # umgestuerzter Schmiedeturm: Stumpf hinten, der Rest liegt schraeg nach vorn rechts ueber der Mauer
    m.gruppe = 'schale'; KT = spl([A(.5, 2.5, -2.7), A(2.1, 2.35, -1.5), A(3.9, 1.75, -.2), A(5.4, .85, .8)]); RT = lambda b: (np.interp(b, [0, .3, .8, 1], [1.95, 1.75, 1.45, 1.15]), np.interp(b, [0, .3, .8, 1], [1.75, 1.55, 1.35, 1.1]))
    ax = nrm(A(4.9, -1.65, 3.5)); se = nrm(np.cross(up, ax)); ob = np.cross(ax, se)
    def ST(a, b): a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); r1, r2 = RT(b); return KT(b)+(r1*np.sin(a*pi))[..., None]*se+(r2*np.cos(a*pi))[..., None]*ob
    zack = lambda u: .05+.05*np.sin(u*17)+.04*np.sin(u*31+1)
    m.fl(lambda u, v: ST(-1+2*u, zack(u)+(1-zack(u))*v), 25, 9, 'mauer', lambda u, v: (.02+1.96*u, .98-.75*v), innen=lambda u, v: KT(v), ton=1.)
    m.fl(lambda u, v: ST(1-2*u, zack(1-u)+.55*v)*.93+KT(zack(1-u)+.55*v)*.07, 21, 5, 'dunkel', lambda u, v: (.05+.9*u, .05+.9*v), aussen=-ax, ton=.6)
    N_ = nahe(ST); TT = (.04, .30, .55, .78, 1.0)
    for i in range(2, 4):
        n = (6, 5, 6, 5)[i]; o = r.uniform()
        for j in range(n):
            if (i, j) in ((2, 4),): continue
            a0, a1 = -1+2*(j+o)/n-.03, -1+2*(j+1+o)/n+.03; bu, bo = TT[i]-.02, min(1, TT[i+1]+.05); F = lambda u, v, a0=a0, a1=a1, bu=bu, bo=bo: ST(a0+(a1-a0)*u, bo+(bu-bo)*v)
            def N(u, v, a0=a0, a1=a1, bu=bu, bo=bo): a = a0+(a1-a0)*u; b = np.clip(bo+(bu-bo)*v, .01, .99); n_ = N_(a, b); d = ST(a, b)-KT(b); return n_*np.where((n_*d).sum(-1) < 0, -1, 1)[..., None]
            if F(np.array(.5), np.array(.5))[1] < .1: continue
            platte(m, F, N, r, ('platte1', 'platte2')[j % 2], 1.6, 1.35, h=(.04, .22), tief=.28)
    dornen(m, [ST(np.array(r.normal(0, .06)), np.array(b_)) for b_ in np.linspace(.08, .80, 30)], r, lambda t: .75+.35*t, .22, tuple(ob*.75-ax*.6), .24)
    for a_, b_, g in ((.62, .22, .26), (.36, .36, .16), (-.55, .30, .2)): p = ST(np.array(a_), np.array(b_)); glutloch(m, p, nrm(p-KT(np.array(b_))), r, g)
    # Tor: ein Pfosten steht, der Sturz haengt, der Amboss liegt davor
    m.gruppe = 'tor'; balken(m, (-1.95, -.05, 4.0), (-1.88, 3.0, 3.95), .27, .26, V, r, 1., insel='leiste'); balken(m, (1.95, -.05, 4.0), (2.15, 1.2, 4.1), .27, .26, V, r, 1., insel='leiste'); balken(m, (-2.2, 3.1, 3.95), (1.9, 1.15, 4.35), .30, .26, up, r, .9, insel='leiste'); amboss(m, A(1.3, .95, 5.2), r, 1.12, .55, -.22)
    m.gruppe = 'pfeilereisen'
    for p, q, w in (((-4.9, .34, 5.6), (-2.2, .42, 6.2), .55), ((3.3, .3, 3.9), (3.5, 2.9, 2.9), .60)): balken(m, p, q, w, .42, up if p[0] < 0 else V, r, 1., insel='horn', wack=.04)
    # umgelegte Schornsteine
    schlotliegt = lambda p, q, R_: (setattr(m, 'gruppe', 'schlot'), m.rohr(spl([A(*p), (A(*p)+A(*q))/2+A(.1, .12, .1), A(*q)]), lambda v: R_*np.interp(v, [0, .9, .92, 1], [1.1, .92, 1.12, 1.16]), 11, 8, 'horn', ton=.8, breit=.45), m.rohr(lambda t: A(*q)-(A(*q)-A(*p))*.12*np.asarray(t)[..., None], lambda v: R_*(1.04-.98*np.asarray(v)**4), 11, 3, 'dunkel', ton=.9), m.p[-1].update(innen=None, aussen=nrm(A(*q)-A(*p))))
    schlotliegt((-5.3, .38, -4.6), (-5.5, .36, -1.2), .36); schlotliegt((1.2, .9, -4.6), (3.6, 2.5, -5.9), .36)
    # Platten, Ketten, das abgerissene Tuch mit dem Band ueber dem Schutt
    for p, w, ne, b, h in (((-1.6, 1.0, -.2), 1.0, .5, 2.0, 1.5), ((-.2, .75, 1.3), 2.4, .3, 2.1, 1.5), ((-2.4, .8, 1.9), 2.0, .55, 1.6, 1.3), ((-5.4, .30, 3.2), .8, .10, 1.9, 1.4), ((5.6, .28, -2.9), 1.9, .12, 1.8, 1.5), ((-1.0, .24, 6.0), 1.3, .08, 1.6, 1.2), ((.6, 1.1, -4.2), .9, .45, 1.9, 1.5)): liegt(m, p, w, ne, r, b, h, ton=r.uniform(.85, 1.1))
    kettenweg(m, R, r, -1, ((.9, .30), (.2, .52), (-.9, .74), (-2.0, .80), (-3.0, .55))); kette(m, (-5.2, .12, 5.0), (-1.9, .10, 5.3), r, 0., .56, .08); kette(m, (3.0, .12, 5.4), (5.6, .12, 2.9), r, 0., .56, .08)
    R2 = Rumpf(-1.4, 1.6, lambda z: 2.75+.1*np.sin(z*2), lambda z: .75+.28*np.sin(z*1.7), .42); grosses_tuch(m, R2, r, lambda p: .02+.10*np.abs(np.sin(p*31)), pa=.035, pb=.33, riss=.03, ab=.10, ende=1.0, bandv=.70)
    R3 = Rumpf(-1.0, 1.4, lambda z: 4.9+.1*np.sin(z*2), lambda z: .55+.2*np.sin(z*2.1), .30); grosses_tuch(m, R3, r, lambda p: .50+.08*np.sin(p*41), pa=.80, pb=.985, riss=.02, ab=.10, ende=1.0, bandv=.80)
    # Schutt, Schlacke, Glut
    m.gruppe = 'haufen'
    for x, z, R_ in ((-.9, -2.4, .62), (.7, .2, .42), (-1.9, .2, .34)): m.dreher((x, .02, z), [(R_, 0), (R_*.7, .20), (R_*.35, .34), (.02, .40)], 13, 'glut', 1.); brockenhaufen(m, x+.25, z-.2, R_*1.7, .22, r, 34, g=(.12, .30), ton=.55)
    for (cx, cz, n, w, g, hoch) in ((-2.0, -3.3, 22, 1.3, .50, .55), (1.8, -3.2, 26, 1.5, .55, .7), (0, .9, 30, 1.7, .46, .45), (-1.2, -1.2, 22, 1.4, .42, .35), (2.9, 1.0, 16, .8, .46, .5), (0, 3.6, 12, .9, .40, .25), (3.9, -1.6, 14, .8, .46, .35), (-4.3, 2.4, 12, .8, .42, .3)):
        for i in range(n): a, b = r.normal(0, 1, 2); q = np.exp(-(a*a+b*b)*.7); brocken(m, r, cx+a*w*.75, cz+b*w*.75, g*r.uniform(.5, 1.2), hoch*q, .9)
    for x, z, R_, h in ((5.0, -4.4, .9, .6), (-4.9, -5.3, .7, .45)): brockenhaufen(m, x, z, R_, h, r, 16)
    for x, z, g in ((5.7, 4.0, .40), (-5.9, 1.9, .38), (2.7, 5.6, .36), (-3.4, 5.9, .32), (0, -6.4, .40), (3.0, -6.3, .36), (-5.9, -3.2, .36)): brocken(m, r, x, z, g, -.03)
    erdsaum(m, [tuple(E_(p)[[0, 2]]) for p in np.linspace(.02, .98, 16)]+[(4.0, 4.8), (-4.0, 4.8)], r, 1.2, .14)
    return fertig(m), dict(nr=3)
if __name__ == '__main__': m, _ = bau(); d = m.spiel(); print([len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
