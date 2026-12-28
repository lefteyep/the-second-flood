"""Kaserne der Nightsworn mit neuen Oberflaechen. Die Form kommt unveraendert aus quelle/haus_untot.py (Lage jedes Steins, jeder Schindel);
hier werden nur die Bauteile neu gebaut (wenige Dreiecke, eigene Lage im Atlas) und die Tuecher neu gehaengt. Quelle: x vorn, y quer, z hoch; Spiel: x rechts, y oben, z vorn, 1,18-fach."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quelle'))
import haus_untot as Q
from bauteile import *
import bauteile
from tex import SPALTEN, ZEILEN
F32 = np.float32; ZQ = 1.18*A(A(0, 1, 0), A(0, 0, 1), A(1, 0, 0))          # Quelle -> Spiel
sarg = Q.coffin
# ================= Aufzeichnen statt rechnen =================
class Liste:
    def __init__(s, L): s.L = L
    def __mul__(s, v): D = np.diag(np.asarray(v, float)); return Liste([dict(r, M=D@r['M'], t=D@r['t']) for r in s.L])
def ding(art, **k): return Liste([dict(art=art, M=np.eye(3), t=np.zeros(3), **k)]), None
def paar(m): return m if isinstance(m[0], Liste) else ding('roh', v=np.asarray(m[0], float), f=np.asarray(m[1]))
def place(m, o, R=None, s=1.):
    R = np.eye(3) if R is None else np.asarray(R, float); o = np.asarray(o, float); return Liste([dict(r, M=R@r['M']*s, t=R@r['t']*s+o) for r in paar(m)[0].L]), None
def join(ms): return Liste([r for m in ms for r in paar(m)[0].L]), None
def mirror(m): D = np.diag([1., -1, 1]); return Liste([dict(r, M=D@r['M'], t=D@r['t']) for r in paar(m)[0].L]), None
class Bib(dict):
    def __missing__(s, n): return ding('stueck', name=n, mass=(None,)*3, flip=0)
Q.LIB = Bib(); Q.lib = lambda: Q.LIB; Q.place = place; Q.join = join; Q.mirror = mirror
Q.st = lambda n, size=None, mg=.05, flip=0: ding('stueck', name=n, mass=tuple(size or (None,)*3), flip=flip)
Q.mesh = lambda fn, lo, hi, h, slack=0.: ding('form', lo=np.asarray(lo, float), hi=np.asarray(hi, float))
Q.rohr = lambda pts, rad, h=.012, k=0.: ding('rohr', pts=np.asarray(pts, float), rad=rad)
Q.chain = lambda pts, L=.022, w=.0032, seed=0: ding('kette', pts=np.asarray(pts, float), l=L, w=w)
Q.baked = lambda fn, lo, hi, h=.01: (fn, lo, hi)
Q.tuch = lambda X, pin, col, k=5, seed=0, rand=None, zeichen=(), steps=170, **kw: (ding('tuch', X=np.asarray(X, float), pin=pin, col=col, seed=seed), None)
class Sammler:
    def __init__(s): s.jobs = []
    def part(s, name, mat, bone, **k):
        def d(fn): s.jobs.append((name, mat, fn)); return fn
        return d
    def sdf(s, name, mat, bone, lo, hi, h, slack=0.):
        def d(fn): s.jobs.append((name, mat, lambda: ding('sdf', lo=np.asarray(lo, float), hi=np.asarray(hi, float)))); return fn
        return d
def plan(S):
    g = Sammler(); Q.bau(g, S); out = []
    for name, mat, fn in g.jobs:
        r = fn(); r = r[0] if name.startswith('tuch') else r
        out += [dict(q, teil=name, mat=mat) for q in paar(r)[0].L]
    return out
# ================= Bauteile, lokal wie in der Quelle =================
def rand4(r, n=8): return r.uniform(0, 1, n)
def prisma(m, E, z0, z1, r, insel, fase=.03, ton=1., hinten=False, seiten=None, fern=True, wack=.012, vorn=None):
    """Stein mit beliebigem Viereck als Grundriss (E: 4 Punkte x, y gegen den Uhrzeiger), Tiefe z0..z1, vorne gebrochene Kanten"""
    E = np.array(E, float)+r.normal(0, wack, (4, 2)); c = E.mean(0); L = np.minimum(np.linalg.norm(E-np.roll(E, 1, 0), axis=1).min(), 9); f = min(fase, .3*L, .45*(z1-z0)); I_ = E+(c-E)*(f*1.5/np.maximum(np.linalg.norm(c-E, axis=1), 1e-6))[:, None]; dz = r.normal(0, wack*.8, 4)
    b0 = INSEL[insel][4]/1.18; h0 = b0*INSEL[insel][3]/INSEL[insel][2]; mi, ma = E.min(0), E.max(0); w, h = min(.96, (ma[0]-mi[0])/b0), min(.96, (ma[1]-mi[1])/h0); ox, oy = r.uniform(.01, .99-w), r.uniform(.01, .99-h); k = (w/(ma[0]-mi[0]), h/(ma[1]-mi[1])); lage = lambda P: (ox+(P[..., 0]-mi[0])*k[0], oy+(ma[1]-P[..., 1])*k[1])
    def vier(p, aussen, uv, **kw):
        p = [np.asarray(q, float) for q in p]; g = lambda u, v: ((1-u)*(1-v))[..., None]*p[0]+(u*(1-v))[..., None]*p[1]+(u*v)[..., None]*p[2]+((1-u)*v)[..., None]*p[3]; m.fl(g, 2, 2, insel, (lambda u, v: lage(g(u, v))) if uv is None else uv, aussen=aussen, **kw)
    P3 = lambda q, z: np.r_[q, z]; vz = A(0, 0, 1); vier([P3(I_[i], z1+dz[i]) for i in range(4)], vz, None, ton=ton, st=(0,)); vier([P3(E[i]*.985+c*.015, z1-.2*f) for i in range(4)], vz, None, ton=ton, st=(1, 2) if fern else (1,))
    for i in range(4):
        j = (i+1) % 4; t = E[j]-E[i]; n = A(t[1], -t[0], 0); n = n/max(1e-9, np.linalg.norm(n)); vier([P3(E[i], z1-f), P3(E[j], z1-f), P3(I_[j], z1+dz[j]), P3(I_[i], z1+dz[i])], n+vz, None, ton=ton*1.12, st=(0,))
        if seiten is None or seiten[i]:
            l = min(.9, np.linalg.norm(t)/b0); q = r.uniform(.01, .99-l); q2 = r.uniform(.01, .8); d = min(.19, (z1-z0)/h0); vier([P3(E[i], z0), P3(E[j], z0), P3(E[j], z1-f), P3(E[i], z1-f)], n, lambda u, v, q=q, q2=q2, l=l, d=d: (q+l*u, q2+d*v), ton=ton*.86, st=(0, 1) if fern else (0,))
    if hinten: vier([P3(E[i], z0) for i in range(4)], -vz, None, ton=ton*.8, st=(0, 1))
def profil(m, P, L, r, insel, ton=1., enden=True, x0=None, klein=False):
    """Profil (z, y) laengs x gezogen"""
    P = np.array(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; b0 = INSEL[insel][4]/1.18; h0 = b0*INSEL[insel][3]/INSEL[insel][2]; w, h = min(.96, L/b0), min(.96, l[-1]/h0); ox, oy = r.uniform(.01, .99-w), r.uniform(.01, .99-h); mi = P.mean(0); kipp = r.normal(0, .006, 2)
    for i in range(len(P)-1):
        a, b = P[i], P[i+1]; n = A(0, b[0]-a[0], -(b[1]-a[1])); n = n if n[1]*((a+b)[1]/2-mi[1])+n[2]*((a+b)[0]/2-mi[0]) > 0 else -n
        m.fl(lambda u, v, a=a, b=b: np.stack([(u-.5)*L, a[1]+(b[1]-a[1])*v+kipp[0]*(2*u-1), a[0]+(b[0]-a[0])*v+kipp[1]*(2*u-1)], -1), 2, 2, insel, lambda u, v, i=i: (ox+w*u, oy+h*(l[i]+(l[i+1]-l[i])*v)/l[-1]), aussen=n, ton=ton*(1.08 if n[1] > 0 else .92), klein=klein)
    if enden:
        for s in (-1, 1): m.fl(lambda u, v, s=s: np.stack([0*u+s*L/2, (lambda t: P[0, 1]+(P[-1, 1]-P[0, 1])*t)(v)*(1-u)+np.interp(v, l/l[-1], P[:, 1])*u, (P[0, 0]+(P[-1, 0]-P[0, 0])*v)*(1-u)+np.interp(v, l/l[-1], P[:, 0])*u], -1), 2, len(P), insel, lambda u, v: (.3+.08*u, .3+.1*v), aussen=A(s, 0, 0), ton=ton*.8, klein=True, st=(0,))
def sargkoerper(m, W, ys, z0, z1, r, insel, fase=.02, ton=1., lage=None, hinten=False, woelb=0.):
    """flacher Koerper mit Umriss +-W(y) zwischen den Hoehen ys; lage(x, y) -> uv"""
    ys = np.array(ys, float); n = len(ys); yv = lambda v: np.interp(v, np.linspace(0, 1, n), ys); b0 = INSEL[insel][4]/1.18; h0 = b0*INSEL[insel][3]/INSEL[insel][2]; ox, oy = r.uniform(.02, .3, 2); lage = lage or (lambda x, y: (np.clip(ox+(x+.5)/b0*.9, .01, .99), np.clip(oy+(ys[-1]-y)/h0*.9, .01, .99))); yi = lambda v: (lambda y: np.clip(y, ys[0]+fase, ys[-1]-fase))(yv(v)); K = lambda t: np.clip(2*np.asarray(t)-1, 0, 1)
    m.fl(lambda u, v: np.stack([(2*u-1)*(W(yv(v))-fase), yi(v), z1+woelb*(1-(2*u-1)**2)], -1), 3 if woelb else 2, n, insel, lambda u, v: lage((2*u-1)*(W(yv(v))-fase), yi(v)), aussen=A(0, 0, 1), ton=ton, minv=n)
    if hinten: m.fl(lambda u, v: np.stack([(2*u-1)*W(yv(v)), yv(v), z0+0*u], -1), 2, n, insel, lambda u, v: lage((2*u-1)*W(yv(v)), yv(v)), aussen=A(0, 0, -1), ton=ton*.8, minv=n)
    for s in (-1, 1):
        m.fl(lambda u, v, s=s: np.stack([s*(W(yv(v))-fase*K(u)), yv(v)+(yi(v)-yv(v))*K(u), np.interp(u, [0, .5, 1], [z0, z1-fase, z1])], -1), 3, n, insel, lambda u, v: (.4+.08*u, np.clip(.05+(ys[-1]-yv(v))/h0*.9, .01, .99)), aussen=A(s, 0, .2), ton=ton*.95, minu=3, minv=n)
        y, w = (ys[0], W(ys[0])) if s < 0 else (ys[-1], W(ys[-1])); m.fl(lambda u, v, s=s, y=y, w=w: np.stack([(2*u-1)*(w-fase*K(v)), y-s*fase*K(v), np.interp(v, [0, .5, 1], [z0, z1-fase, z1])], -1), 2, 3, insel, lambda u, v: (.2+.3*u, .4+.05*v), aussen=A(0, s, .2), ton=ton, minv=3)
def keilring(m, w, h, top, bot, sh, breit, z0, z1, r, insel='werk', fug=.36, ton=1., unten=True, fase=.025, innen=True):
    """Rahmen aus Keilsteinen um eine Sargoeffnung"""
    a = np.array(sarg(w, h, top, bot, sh)); n = 6; c = a.mean(0); cr = sum(a[i-1][0]*a[i][1]-a[i][0]*a[i-1][1] for i in range(n)); a = a if cr > 0 else a[::-1]; b = Q.einzug(a, -breit)
    for i in range(n):
        p, q, P, O = a[i], a[(i+1) % n], b[i], b[(i+1) % n]
        if not unten and max(p[1], q[1]) < -h/2+.01: continue
        k = max(1, int(round(np.linalg.norm(q-p)/fug)))
        for j in range(k):
            t0, t1 = j/k+.012, (j+1)/k-.012; v = r.uniform(-.012, .02); prisma(m, [P+(O-P)*t0, P+(O-P)*t1, q*t1+p*(1-t1), q*t0+p*(1-t0)], z0, z1+v+(.02 if j % 2 else 0), r, insel, fase, ton*r.uniform(.82, 1.14))
def lochwand(m, hw, y0, y1, O, dick, r, insel='mauer', ton=1., ruecken=True):
    """Wandscheibe mit Sargoeffnung O(y) = halbe Breite zwischen ya und yb"""
    W, ya, yb, ys = O; oben = np.array([yb, y1]); b0 = INSEL[insel][4]/1.18; h0 = b0*INSEL[insel][3]/INSEL[insel][2]; ox = r.uniform(.02, max(.03, .97-2*hw/b0)); kv = min(1., .985*h0/(y1-y0))/h0; lage = lambda P: (np.clip(ox+(P[..., 0]+hw)/b0, .003, .997), .995-(P[..., 1]-y0)*kv); n = len(ys); yv = lambda v: np.interp(v, np.linspace(0, 1, n), ys)
    for s, z in ((1, dick), (-1, -dick)):
        if s < 0 and not ruecken: continue
        for q in (-1, 1): g = lambda u, v, q=q, z=z: np.stack([q*(W(yv(v))*(1-u)+hw*u), yv(v), z+0*u], -1); m.fl(g, 2, n, insel, lambda u, v, g=g: lage(g(u, v)), aussen=A(0, 0, s), ton=ton, minv=n)
        g = lambda u, v, z=z: np.stack([(2*u-1)*hw, yb+(y1-yb)*v, z+0*u], -1); m.fl(g, 2, 2, insel, lambda u, v, g=g: lage(g(u, v)), aussen=A(0, 0, s), ton=ton)
    for q in (-1, 1): m.fl(lambda u, v, q=q: np.stack([q*W(yv(v)), yv(v), (2*u-1)*dick], -1), 2, n, 'werk', lambda u, v: (.1+.15*u, .05+.9*v), aussen=A(-q, 0, 0), ton=ton*.8, minv=n)
    m.fl(lambda u, v: np.stack([(2*u-1)*hw, y1+0*u, (2*v-1)*dick], -1), 2, 2, 'werk', lambda u, v: (.1+.5*u, .1+.12*v), aussen=A(0, 1, 0), ton=ton)
KRONEN = [(0, 1.06, .165), (1, .68, .11), (2, 1.06, .165), (3, .68, .11), (4, .62, .165), (5, .30, .11), (6, 1.06, .165), (7, .68, .11)]
def krone(m, r, ton=1.):
    """geborstener Eisenreif mit Lanzettzacken, y nach oben (Ursprung wie in der Quelle)"""
    y = -.35; R = lambda h: .60+.13*np.maximum(h, 0); ry = lambda a, h, d=0.: np.stack([(R(h)+d)*np.sin(a), h+y, (R(h)+d)*np.cos(a)], -1)
    PR = [(-.075, .075), (-.035, .075), (-.035, .035), (.15, .035), (.15, .068), (.21, .068), (.21, -.04), (-.075, -.04)]; P = np.array(PR); k = len(P)
    m.fl(lambda u, v: ry(2*pi*u, np.interp(v, np.linspace(0, 1, k), P[:, 0]), np.interp(v, np.linspace(0, 1, k), P[:, 1])), 17, k, 'eisen', lambda u, v: (.02+.96*v, np.abs((u*6) % 2-1)*.96+.02), innen=lambda u, v: ry(2*pi*u, .06+0*v), ton=ton, minu=9, minv=5)
    for i, h, w in KRONEN:
        a = i*pi/4; hs = np.array([.12, h*.5, h]); g = lambda u, v, s, a=a, hs=hs, w=w, h=h: (lambda y_: ry(a+(2*u-1)*np.interp(y_, hs, [w*.72, w, .004])/.66, y_+(.12*(2*u-1)*(i in (4, 5))*(v > .9)), s*(.012+.045*(1-np.abs(2*u-1)))))(np.interp(v, [0, .5, 1], hs))
        for s in (1, -1): m.fl(lambda u, v, g=g, s=s: g(u, v, s), 3, 3, 'eisen', lambda u, v: (.1+.8*u, .1+.6*v), aussen=A(s*np.sin(a), .0, s*np.cos(a)), ton=ton*(1.1 if s > 0 else .7), minu=3, minv=3)
def kerzengruppe(m, was, k, r):
    for x, y, z, a, h in Q.KC[k]:
        if was == 'kw':
            q = steht(m, (x, y, 0), [(a*1.9, 0), (a*1.02, a*.8), (a*.98, h), (a*.55, h-a*.25)], 6, 'wachs', r.uniform(.8, 1.1), klein=h < .04); q['uv'] = lambda u, v: (.05+.4*np.abs(2*u-1), .95-.8*v)
        elif was == 'kf' and h > .03:
            c = A(x, y, z+h+.004); m.fl(lambda u, v, c=c, a=a: c+np.stack([a*.60*np.interp(v, [0, .35, .7, 1], [.3, 1, .5, .03])*np.cos(2*pi*u), a*.60*np.interp(v, [0, .35, .7, 1], [.3, 1, .5, .03])*np.sin(2*pi*u), a*4.2*v], -1), 5, 3, 'flamme', lambda u, v: (.1+.8*u, 1-(.05+.9*v)), innen=lambda u, v, c=c, a=a: c+np.stack([0*u, 0*u, a*4*v], -1), ton=1., minu=4, minv=3)
def wachslauf(m, r):
    """zaeher Wachs ueber einer Kante: breite Zungen, wenige lange Laeufe; Ursprung an der Kante"""
    c = np.sort(r.uniform(-.42, .42, 6)); l = r.uniform(.10, .26, 6)*np.where(r.random(6) < .34, 1.9, 1.); b = r.uniform(.035, .06, 6); ph = r.uniform(0, 6); L = lambda x: (.055+.02*np.sin(x*9+ph)+np.max([q*np.exp(-np.abs((x-a)/w)**2.4) for a, q, w in zip(c, l, b)], 0))*np.clip((.50-np.abs(x))/.08, .05, 1); dick = lambda x: .020+.030*np.max([np.exp(-((x-a)/w)**2) for a, w in zip(c, b)], 0)
    PV = np.array([0, .25, .42, .55, .75, .93, 1.])
    def f(u, v): x = (2*u-1)*.50; t = np.interp(v, PV, [-.24, -.05, -.005, 0, .5, .93, 1.]); d = dick(x); auf = v < .5; y = np.where(auf, np.interp(v, [0, .25, .42], [-.02, .022, .012]), -np.maximum(t, 0)*L(x)); z = np.where(auf, t*1., d*np.interp(v, [.42, .55, .75, .93, 1], [.6, 1, .9, 1.35, .05])+.004); return np.stack([x, y, z], -1)
    m.fl(f, 21, 7, 'wachs', lambda u, v: (.02+.96*u, .02+.7*v), aussen=A(0, .5, 1), ton=1., minu=9, minv=5)
def stueck(m, n, g, r, ton=1.):
    """ein Bauteil der Bibliothek; g = Mass (Breite, Hoehe, Tiefe) oder None"""
    a = n.split('_')[0]
    if a[0] == 'q' and a[1:].isdigit(): w, h = g[0], g[1]; t = r.uniform(.74, 1.20); prisma(m, [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], .02, .15, r, 'stein', .032, ton*t, wack=.010, seiten=(1, 1, 1, 1))
    elif a == 'v': w, h, d = [x if x is not None else y for x, y in zip(g, (.62, .36, .52))]; block(m, (0, 0, 0), np.eye(3), (w/2, h/2, d/2), r, ton*r.uniform(.80, 1.18), .034, .016, m.stoff)
    elif a in ('s', 'm'):
        w = g[0]/2; z = int(r.integers(0, SPALTEN*ZEILEN)); cx, cy = (z % SPALTEN+.5)/SPALTEN, (z//SPALTEN+.5)/ZEILEN; ins = 'schiefer' if a == 's' else 'blei'; kn = r.normal(0, .010, 2); vv = np.array([.31, -.149, -.31])
        def f(u, v, dz=.020): y = np.interp(v, [0, .5, 1], vv); q = np.interp(v, [0, .5, 1], [1, 1, .55]); x = (2*u-1)*w*q; return np.stack([x, y, dz+kn[0]*(2*u-1)+kn[1]*v+(.020 if a == 'm' else .008)*(1-np.abs(2*u-1))], -1)
        m.fl(f, 3 if a == 'm' else 2, 3, ins, lambda u, v: (cx+(2*u-1)*np.interp(v, [0, .5, 1], [1, 1, .55])*.455/SPALTEN, cy+np.interp(v, [0, .5, 1], [-.46, .22, .46])/ZEILEN), aussen=A(0, 0, 1), ton=ton*r.uniform(.72, 1.25), minv=2)
        def rn(u, v): t = np.interp(u, [0, 1/3, 2/3, 1], [0, 1, 2, 3]); x = np.interp(t, [0, 1, 2, 3], [-w, -w*.55, w*.55, w]); y = np.interp(t, [0, 1, 2, 3], [-.149, -.31, -.31, -.149]); return np.stack([x, y, .022-.045*v], -1)
        m.fl(rn, 4, 2, ins, lambda u, v: (cx+(2*u-1)*.3/SPALTEN, cy+.44/ZEILEN+0*v), aussen=A(0, -1, 0), ton=ton*.7, klein=True, minu=4, st=(0, 1))
    elif a == 'g': L = g[0] or .8; k = (g[1] or .38)/.38; profil(m, [(-.25, -.19*k), (.10, -.19*k), (.13, -.09*k), (.20, -.04*k), (.22, .04*k), (.32, .07*k), (.33, .17*k), (.31, .195*k), (-.25, .20*k)], L, r, 'werk', ton*r.uniform(.80, 1.15))
    elif a == 'gr': L = g[0] or .5; profil(m, [(-.17, -.12), (-.10, .035), (-.05, .15), (.05, .15), (.10, .035), (.17, -.12)], L, r, 'grat', ton*r.uniform(.75, 1.15))
    elif a == 'sch': profil(m, [(-.30, .34), (-.22, .34), (.24, -.10), (.30, -.13), (.30, -.20)], g[0] or .62, r, 'werk', ton*r.uniform(.8, 1.1))
    elif a == 'fiale': q = steht(m, (0, 0, 0), [(.20, 0), (.20, .08), (.14, .11), (.175, .33), (.21, .38), (.21, .42), (.125, .44), (.10, .60), (.125, .63), (.085, .67), (.075, .80), (.10, .83), (.065, .87), (.055, 1.0), (.075, 1.03), (.045, 1.07), (.022, 1.30), (.035, 1.40), (.004, 1.52)], 6, 'werk', ton*r.uniform(.75, 1.05)); q['minv'] = 8
    elif a == 'fr': keilring(m, .66, 1.55, .62, .55, .30, .17, -.13, .15, r, 'werk', .36, ton)
    elif a == 'fb': block(m, (0, 0, .09), np.eye(3), (.55, .085, .23), r, ton*.95, .03, .012, 'werk')
    elif a == 'fg':
        for p, q, w in (((0, -.77), (0, .77), .020), ((-.32, .28), (.32, .28), .018), ((-.24, -.30), (.24, -.30), .016)): balken(m, (*p, .02), (*q, .02), w, .022, (0, 0, 1), r, 1., True, 'eisen', .003)
    elif a in ('kw', 'kd', 'kf'): kerzengruppe(m, a, int(n[-1]), r)
    elif a == 'lauf': wachslauf(m, r)
    elif a == 'grab': W = lambda y: np.interp(y, [-.75, .75-.36, .75], [.36*.72, .36, .36*.62]); sargkoerper(m, W, [-.75, .39, .75], -.085, .085, r, 'grab', .025, ton*r.uniform(.8, 1.1), lambda x, y: (.5+x*1.18/1.75, .5-y*1.18/1.75), True)
    elif a == 'krone': krone(m, r, ton)
    elif a == 'lanze': m.fl(lambda u, v: (lambda y, w: np.stack([w*np.sin(2*pi*u), y, .32*w*np.cos(2*pi*u)+0*v], -1))(np.interp(v, [0, .3, .6, 1], [-.05, .16, .42, .78]), np.interp(v, [0, .3, .6, 1], [.05, .045, .125, .003])), 5, 4, 'eisen', lambda u, v: (.1+.8*np.abs(2*u-1), .1+.7*v), innen=lambda u, v: np.stack([0*u, np.interp(v, [0, .3, .6, 1], [-.05, .16, .42, .78]), 0*u], -1), ton=ton, minu=5, minv=4); balken(m, (-.17, .10, 0), (.17, .10, 0), .022, .022, None, r, 1., True, 'eisen', .002)
    elif a == 'glocke': q = steht(m, (0, 0, 0), [(.02, .66), (.12, .62), (.20, .55), (.245, .40), (.27, .22), (.33, .08), (.42, 0), (.40, -.035), (.33, .02), (.24, .16), (.02, .5)], 13, 'rost', .75); q['uv'] = lambda u, v: (.02+.96*np.abs(2*u-1), .02+.96*v)
    elif a == 'sarg':
        C = lambda k: (lambda y: np.interp(y, [-1.025*k, 1.025*k-2.05*.28*k, 1.025*k], [.40*.55*k, .40*k, .40*.62*k]))
        for k, z0, z1, t in ((.95, -.27, .13, .9), (1., .12, .20, 1.05), (.80, .20, .27, 1.)): sargkoerper(m, C(k), [-1.025*k, 1.025*k-2.05*.28*k, 1.025*k], z0, z1, r, 'grab' if k < .9 else 'stein', .025, ton*t, (lambda x, y: (.5+x*1.18/1.75*1.2, .5-y*1.18/1.75*.95)) if k < .9 else None, z0 < 0)
    elif a == 'jo':
        O = (lambda y: np.interp(y-1.17, [-1.21, 1.21-2.42*.27, 1.21], [.44*.66, .44, .44*.60]), 0, 2.38, [0., 1.17+1.21-2.42*.27, 2.38]); lochwand(m, .66, 0, 2.9, O, .17, r, 'mauer', ton)
        for s in (1, -1): merke = m.M; m.M = (m.M[0]@np.diag([1., 1, s]), m.M[1]); m.M = (m.M[0], m.M[1]+m.M[0]@A(0, 1.17, 0)); keilring(m, .88, 2.42, .60, .66, .27, .115, .10, .215, r, 'werk', .42, ton, unten=False); m.M = merke
    elif a == 'glr':
        O = (lambda y: np.interp(y-.72, [-.71, .71-1.42*.30, .71], [.51*.66, .51, .51*.60]), .01, 1.43, [.01, .72+.71-1.42*.30, 1.43]); lochwand(m, .76, 0, 1.66, O, .14, r, 'mauer', ton)
        for s in (1, -1): merke = m.M; m.M = (m.M[0]@np.diag([1., 1, s]), m.M[1]+m.M[0]@A(0, .72, 0)); keilring(m, 1.02, 1.42, .60, .66, .30, .10, .08, .185, r, 'werk', .36, ton, unten=False); m.M = merke
    elif a == 'saeule':
        q = steht(m, (0, 0, 0), [(.33, 0), (.33, .26), (.25, .30), (.25, .39), (.20, .42), (.145, .47), (.165, 1.13), (.150, 1.15), (.167, 1.17), (.185, 2.1), (.155, 2.39), (.215, 2.41), (.215, 2.46), (.18, 2.52), (.26, 2.78), (.36, 2.80), (.36, 2.965)], 8, 'werk', ton*r.uniform(.8, 1.05), drehung=pi/8); q['minv'] = 9
    else: raise KeyError(n)
# ================= Rohe Flaechen, Rohre, Ketten =================
def roh(m, q, r, insel, ton):
    v, f = q['v'], q['f']
    if len(v) == 5 or len(v) > 5 or len(f) not in (2,):
        c = v.mean(0); n = np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])
        for t in f: P = v[t]; m.fl(lambda u, w, P=P: ((1-u)*(1-w))[..., None]*P[0]+(u*(1-w))[..., None]*P[1]+w[..., None]*P[2], 2, 2, insel, lambda u, w: (.1+.8*u, .1+.8*w), aussen=n, ton=ton)
    else: n = np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]]); m.fl(lambda u, w: ((1-u)*(1-w))[..., None]*v[0]+(u*(1-w))[..., None]*v[1]+(u*w)[..., None]*v[2]+((1-u)*w)[..., None]*v[3], 2, 2, insel, lambda u, w: (.05+.9*u, .05+.9*(1-w)), aussen=n, ton=ton)
def stab(m, q, r):
    P = q['pts']; rad = np.atleast_1d(np.asarray(q['rad'], float)); K = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)], -1); m.rohr(K, lambda v: 1.15*np.interp(v, np.linspace(0, 1, len(rad)), rad) if len(rad) > 1 else 1.15*rad[0]+0*v, 6, 3*(len(P)-1), 'eisen', ton=r.uniform(.75, 1.05), breit=.9)
def kette(m, q, r):
    P = Q.resample(q['pts'], q['l']*1.10); l = q['l']*1.45; d = q['w']*1.35
    for i in range(len(P)-1):
        a, b = P[i].astype(float), P[i+1].astype(float); t = nrm(b-a); s = nrm(np.cross(t, A(.13, .21, .97) if abs(t[2]) < .9 else A(1, .1, 0))); o = np.cross(t, s); w = (pi/2 if i % 2 else 0)+.6+r.normal(0, .25); e = s*np.cos(w)+o*np.sin(w); c = (a+b)/2
        def K(x, c=c, t=t, e=e): w = np.asarray(x)*2*pi; co, si = np.cos(w), np.sin(w); return c+(np.sign(co)*np.abs(co)**.75*l/2)[..., None]*t+(np.sign(si)*np.abs(si)**.9*l*.30)[..., None]*e
        m.rohr(K, lambda v: d+0*v, 4, 8, 'eisen', ton=r.uniform(.7, 1.1), klein=True, breit=.9)
# ================= Tuecher =================
def tuecher(m, q, r, fahne_=None):
    """schwerer nasser Stoff: gerechnet (haengt an der Stange, liegt auf dem Dach), dazu Falten, Schlitze, ausgerissener Saum"""
    from scipy.ndimage import map_coordinates, zoom
    X = q['X']; banner_ = q['col'] is None or not isinstance(q['col'], tuple); nu, nv = X.shape[:2]; sd = q['seed']; T = np.linspace(0, 1, nv)[None, :, None]; U = np.linspace(0, 1, nu)[:, None, None]
    lu = np.linalg.norm(np.diff(X[:, 0], axis=0), axis=1).sum(); lv = np.linalg.norm(np.diff(X[0], axis=0), axis=1).sum(); n0 = nrm(np.cross(X[-1, 0]-X[0, 0], X[0, -1]-X[0, 0])) if banner_ else None
    if banner_:           # oben gerafft: Falten laufen nach unten aus
        n0 = n0 if n0[0] > 0 else -n0; K = 3.; X = X+n0*(.055*np.sin(U*2*pi*K+sd)*(1-.15*T)+.02*np.sin(U*2*pi*7.3+sd*2)); Y = Q.drape(X.astype(F32), q['pin'], q['col'], steps=130, iters=10, wind=tuple(float(w) for w in n0*.7+A(0, .5, 0)*np.sin(sd)), bendk=.05, seed=sd, fric=.5).astype(float)
    else:
        fn, lo, hi = q['col']; col = QB_(fn, lo, hi, .06); X = X+A(0, 0, 1)*.10*np.abs(np.sin(U*2*pi*2.5+sd))+A(0, 0, .1); Y = Q.drape(X.astype(F32), q['pin']*0+(np.abs(np.linspace(0, 1, nv)[None]-.5) < .012), col, steps=150, iters=10, wind=(.1, 0, 0), bendk=.04, seed=sd, fric=.6).astype(float)
    def G(u, v): return np.stack([map_coordinates(Y[..., i], [u*(nu-1), v*(nv-1)], order=3, mode='nearest') for i in range(3)], -1)
    zz = zausel(r, 81, .10 if banner_ else .07, 6); c = r.uniform(.12, .88, 3); g = r.uniform(.14, .34, 3)*(1. if banner_ else .55); zz_ = lambda u: np.clip(zz(u)-sum(b*np.exp(-np.abs((u-a)/.026)**1.5) for a, b in zip(c, g))-.05*np.sin(u*5+sd), .35, 1); ka, kb = zausel(r, 41, .06, 3), zausel(r, 41, .06, 3); ph = r.uniform(0, 6, 3); insel = 'banner' if banner_ else 'segel'; bi = INSEL[insel]; LB = bi[4]*bi[3]/bi[2]/1.18
    def N(u, v): e = 4e-3; return nrm(np.cross(G(np.clip(u+e, 0, 1), v)-G(np.clip(u-e, 0, 1), v), G(u, np.clip(v+e, 0, 1))-G(u, np.clip(v-e, 0, 1))))
    haelfte = ((0., 1.),) if banner_ else ((.5, 0.), (.5, 1.))
    for h0, h1 in haelfte:
        L = abs(h1-h0)*lv
        def f(u, v, d=0., h0=h0, h1=h1):
            w = v*zz_(u); uu = .5+(u-.5)*np.where(u < .5, ka(w), kb(w)); vv = h0+(h1-h0)*w; n = N(uu, vv); n = n*np.where((n*(n0 if banner_ else A(0, 0, 1))).sum(-1, keepdims=True) < 0, -1, 1) if banner_ else n*np.where((n*(A(0, 0, .6)+A(0, 1, 0)*np.sign(G(uu, vv)[..., 1:2]))).sum(-1, keepdims=True) < 0, -1, 1)
            return G(uu, vv)+n*(.012*np.sin(u*37+ph[0]+3*w)*(.3+w)+.010*np.sin(w*21+u*6+ph[1])+(.03 if not banner_ else 0)-d)[..., None]
        lage = lambda u, v: (.01+.98*u, .004+.99*np.clip(v*zz_(u)*L/LB, 0, 1)*(1. if L < LB else LB/L))
        au = n0 if banner_ else A(0, .8*np.sign(h1-.5), .8)
        for d, s, t in ((0., 1, 1.), (.022, -1, .6)): m.fl(lambda u, v, d=d, f=f: f(u, v, d), 25 if banner_ else 25, 17 if banner_ else 19, insel, lage, aussen=au*s, ton=t*(1.05 if banner_ else .62), minu=9, minv=7, teil='tuch')
_kol = {}
def QB_(fn, lo, hi, h):
    from scipy.ndimage import map_coordinates
    lo = np.asarray(lo, F32); n = np.ceil((np.asarray(hi, F32)-lo)/h).astype(int)+1; g = np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3).astype(F32); v = np.concatenate([fn(c) for c in np.array_split(g, max(1, len(g)//60000))]).reshape(n); return lambda P: map_coordinates(v, ((P-lo)/h).T, order=1, mode='nearest').astype(F32)
# ================= Einzelformen (in der Quelle als Koerper gerechnet), Weltmasse der Quelle =================
def rahmen(m, X, Y, Z, o):          # lokale Achsen -> Quelle
    return np.stack([A(*X), A(*Y), A(*Z)], 1), A(*o)
STEH = np.stack([A(1, 0, 0), A(0, 0, 1), A(0, -1, 0)], 1)      # y nach oben -> z nach oben
def steht(m, o, *a, **k): lokal(m, STEH, o, lambda: m.dreher((0, 0, 0), *a, **k)); return m.p[-1]
def lokal(m, R, o, tue):
    alt = m.M; m.M = (alt[0]@R, alt[0]@np.asarray(o, float)+alt[1]); tue(); m.M = alt
FRONT = (A(A(0, 0, 1), A(1, 0, 0), A(0, 1, 0)))      # Spalten: quer, hoch, vorn
def vieleck(m, vs, z0, z1, insel, r, ton=1., deckel=True):
    vs = np.array(vs, float); c = vs.mean(0); n = len(vs); l = np.r_[0, np.cumsum([np.linalg.norm(vs[(i+1) % n]-vs[i]) for i in range(n)])]; b0 = INSEL[insel][4]/1.18; k = .95/max(np.ptp(vs, 0).max()/b0, .95)/b0; mi = vs.min(0)
    for i in range(n):
        a, b = vs[i], vs[(i+1) % n]; N_ = (a+b)/2-c
        m.fl(lambda u, v, a=a, b=b: np.stack([a[0]*(1-u)+b[0]*u, a[1]*(1-u)+b[1]*u, z0+(z1-z0)*v], -1), 2, 2, insel, lambda u, v, a=a, b=b: (.02+.9*u*min(1, np.linalg.norm(b-a)/b0), .1+.1*v), aussen=A(*N_, 0), ton=ton*.9)
        if deckel: m.fl(lambda u, v, a=a, b=b: np.stack([(a[0]*(1-u)+b[0]*u)*(1-v)+c[0]*v, (a[1]*(1-u)+b[1]*u)*(1-v)+c[1]*v, z1+0*u], -1), 2, 2, insel, lambda u, v, a=a, b=b: (.02+(((a[0]*(1-u)+b[0]*u)*(1-v)+c[0]*v)-mi[0])*k, .02+(((a[1]*(1-u)+b[1]*u)*(1-v)+c[1]*v)-mi[1])*k*INSEL[insel][2]/INSEL[insel][3]*.98), aussen=A(0, 0, 1), ton=ton)
def giebelkern(m, vs, xf, dep, loch, r):
    vs = np.array(vs); ys = sorted({v[1] for v in vs}); W = lambda y: np.interp(y, [vs[0][1], vs[2][1], vs[3][1]], [abs(vs[0][0]), abs(vs[2][0]), abs(vs[3][0])])-.03
    def tue():
        t = np.array([vs[0][1], vs[2][1], vs[3][1]-.04]); y = lambda v: np.interp(v, [0, .6, 1], t)
        for s, z, ins, tn in ((1, -.075, 'dunkel', 1.4), (-1, -dep+.03, 'mauer', 1.)):
            if loch and True:
                H = lambda q: np.where(q > 3.47, 0., np.interp(q-.5-2.95/2, [-2.95/2, 2.95/2-2.95*.3, 2.95/2], [.85*.55, .85, .85*.62])); t2 = np.array([vs[0][1], .5+2.95*.7, 3.45, 3.46, vs[2][1], vs[3][1]-.04]); y2 = lambda v: np.interp(v, np.linspace(0, 1, 6), t2); H2 = lambda v: np.interp(v, np.linspace(0, 1, 6), [.85*.55, .85, .85*.62, 0, 0, 0])
                for q in (-1, 1): m.fl(lambda u, v, q=q, z=z: np.stack([q*(H2(v)*(1-u)+W(y2(v))*u), y2(v), z+0*u], -1), 2, 6, ins, lambda u, v: (.05+.4*u, .95-.9*v), aussen=A(0, 0, s), ton=tn, minv=6)
            else: m.fl(lambda u, v, z=z: np.stack([(2*u-1)*W(y(v)), y(v), z+0*u], -1), 2, 4, ins, lambda u, v: (.5+(2*u-1)*W(y(v))/4., .95-.9*v), aussen=A(0, 0, s), ton=tn, minv=4)
        for q in (-1, 1): m.fl(lambda u, v, q=q: np.stack([q*W(y(v)), y(v), -.08-(dep-.10)*u], -1), 2, 4, 'mauer', lambda u, v: (.1+.15*u, .95-.9*v), aussen=A(q, 0, 0), ton=.9, minv=4)
        m.fl(lambda u, v: np.stack([(2*u-1)*W(t[-1]), t[-1]+0*u, -.08-(dep-.10)*v], -1), 2, 2, 'mauer', lambda u, v: (.1+.5*u, .1+.1*v), aussen=A(0, 1, 0), ton=.9)
    lokal(m, FRONT, (xf, 0, 0), tue)
def einzelform(m, q, S, r):
    n = q['teil']; XF, XG = Q.XF, Q.XG
    if n == 'deckel': vieleck(m, Q.einzug(Q.R1, .06), Q.RZ-.10, Q.RZ+.10, 'blei', r, .8)
    elif n == 'silberdeckel': vieleck(m, Q.einzug(Q.U1, .05), Q.UZ3-.09, Q.UZ3+.09, 'grat', r, .8)
    elif n == 'deckelkrone': [balken(m, (x, -1.3, Q.RZ+.12), (x, 1.3, Q.RZ+.12), .07, .03, up@FRONT.T if False else (0, 0, 1), r, 1., True, 'leiste') for x in (-1.6, -.2, 1.1)] if False else None
    elif n.startswith('giebelkern'): i = int(n[-1]); giebelkern(m, (Q.FA, Q.FB)[i], (XF, XG)[i], (.66, .62)[i], i == 0, r)
    elif n == 'portalrahmen': lokal(m, FRONT, (XF, 0, Q.DZ), lambda: keilring(m, Q.DW, Q.DH, .62, .55, .30, .34, -.30, .23, r, 'werk', .46, 1.05, unten=False, fase=.04))
    elif n == 'portalsilber': lokal(m, FRONT, (XF, 0, Q.DZ), lambda: keilring(m, Q.DW-.02, Q.DH-.02, .62, .55, .30, .055, -.30, .265, r, 'eisen', 1.4, 1.1, unten=False, fase=.012))
    elif n == 'wappenplatte':
        W = lambda y: np.interp(y, [-.59, .59-1.18*.32, .59], [.51*.52, .51, .51*.62]); m.gruppe = 'wappenplatte'; lokal(m, FRONT, (XF, 0, 4.55), lambda: prisma(m, [(-.74, -.80), (.74, -.80), (.74, .72), (-.74, .72)], -.10, .015, r, 'stein', .02, .95)); lokal(m, FRONT, (XF+.03, 0, 4.50), lambda: sargkoerper(m, W, [-.59, .59-1.18*.32, .59], -.08, .085, r, 'wappen', .03, 1.1, lambda x, y: (.5+x*1.18/1.3*.99, .5-y*1.18/1.34*.94)))
    elif n in ('tuerL', 'tuerR'):
        sd = 1 if n == 'tuerL' else -1; ang = 121 if sd > 0 else -132; TW, TH_ = 1.98, 3.12; R = Q.rot(0, 0, ang).astype(float)@FRONT; o = A(XF+.36, sd*TW/2, .53+TH_/2)-R@A(sd*TW/2, 0, 0); W = lambda y: np.interp(y, [-TH_/2, TH_/2-TH_*.3, TH_/2], [TW/2*.55, TW/2, TW/2*.62]); ys = np.array([-TH_/2, TH_/2-TH_*.3, TH_/2]); yv = lambda v: np.interp(v, [0, .5, 1], ys)
        def blatt():
            for s, z in ((1, .055), (-1, -.055)): m.fl(lambda u, v, s=s, z=z: np.stack([sd*W(yv(v))*u, yv(v), z+0*u], -1), 2, 3, 'tuer', lambda u, v: (.01+.98*u*W(yv(v))/(TW/2), .99-.98*(yv(v)+TH_/2)/TH_), aussen=A(0, 0, s), ton=1.05, minv=3)
            m.fl(lambda u, v: np.stack([sd*W(yv(v)), yv(v), (2*u-1)*.055], -1), 2, 3, 'eisen', lambda u, v: (.1+.3*u, .05+.9*v), aussen=A(sd, 0, 0), ton=.9, minv=3); m.fl(lambda u, v: np.stack([0*u, yv(v), (2*u-1)*.055], -1), 2, 3, 'eisen', lambda u, v: (.1+.3*u, .05+.9*v), aussen=A(-sd, 0, 0), ton=.9, minv=3); m.fl(lambda u, v: np.stack([sd*u*W(ys[-1]), 0*u+ys[-1], (2*v-1)*.055], -1), 2, 2, 'eisen', lambda u, v: (.1+.3*u, .1+.05*v), aussen=A(0, 1, 0), ton=1.)
            for y in (-.95, -.05, .62): balken(m, (sd*.03, y, .075), (sd*(W(y)-.01), y, .075), .062, .022, (0, 0, 1), r, 1.1, False, 'leiste', .004); balken(m, (sd*.03, y, -.075), (sd*(W(y)-.01), y, -.075), .062, .022, (0, 0, 1), r, 1.1, True, 'leiste', .004)
            m.rohr(lambda t: A(sd*.20, -.42, .10)+.10*(np.cos(2*pi*np.asarray(t))[..., None]*A(1, 0, 0)+np.sin(2*pi*np.asarray(t))[..., None]*A(0, 1, .1)), lambda v: .018+0*v, 5, 10, 'eisen', klein=True, breit=.9)
        lokal(m, R, o, blatt)
    elif n in ('stundenplatte', 'stundenkerze', 'stundenringe', 'stundendocht', 'stundenflamme'): stundenkerze(m, n, r)
    elif n.startswith('strebebogen'): bogen(m, q, r)
    elif n in ('siegel', 'tuerrandL', 'tuerrandR', 'wappenkrone', 'standarten', 'glockenjoch'): pass
    else: raise KeyError(n)
def stundenkerze(m, n, r):
    kx, ky, kz, kh = Q.TX, -Q.TY, 5.72+.10, 4.20; kr = .60; top = kz+kh; o = A(kx, ky, 0); rand = lambda a: top-.25+.16*np.sin(a+.6)+.07*np.sin(3*a); ring = lambda a, R, z: o+np.stack([R*np.cos(a), R*np.sin(a), z+0*a], -1)
    if n == 'stundenplatte': 
        for R, z0, z1 in ((Q.TH+.12, kz-.06, kz+.16), (.92, kz+.14, kz+.34)): k = [(R*x, R*y) for x, y in ((1, -.4), (1, .4), (.4, 1), (-.4, 1), (-1, .4), (-1, -.4), (-.4, -1), (.4, -1))]; vieleck(m, [(kx+x, ky+y) for x, y in k], z0, z1, 'werk', r, 1.)
    elif n == 'stundenkerze':
        rr = np.random.default_rng(77); L = [(rr.uniform(0, 2*pi), rr.uniform(.5, 2.6), rr.uniform(.07, .13)) for _ in range(17)]; R0_ = lambda z: kr*(1.06-.14*(z-kz)/kh)
        def f(u, v): a = 2*pi*u; t = np.interp(v, [0, .06, .14, 1], [0, .015, .08, 1]); zt = rand(a); z = kz+.32+(zt-kz-.32)*t; R = R0_(z)+.02*np.sin(3*a+z*2)+.32*np.exp(-(z-kz-.32)/.10)+.08*np.exp(-(z-kz-.32)/.45); R = R+np.max([.085*np.exp(-np.abs(((a-w+pi) % (2*pi)-pi)*.6/b)**2)*sm_(rand(np.array(w))-l-.12, rand(np.array(w))-l+.05, z) for w, l, b in L], 0); return ring(a, R, z)
        m.fl(f, 41, 19, 'wachs', lambda u, v: (.02+.96*np.abs((u*6) % 2-1), .98-.96*np.abs((v*2.6) % 2-1)), innen=lambda u, v: ring(0*u, 0, kz+kh*v), ton=.95, minu=13, minv=8)
        m.fl(lambda u, v: ring(2*pi*u, (R0_(top)+.03)*(1-v)+.02*v, rand(2*pi*u)+.02*np.sin(pi*v)-.30*sm_(.15, 1., v)), 25, 5, 'wachs', lambda u, v: (.02+.96*np.abs((u*4) % 2-1), .1+.3*v), aussen=A(0, 0, 1), ton=.9, minu=9)
    elif n == 'stundenringe':
        st = (kh-1.35)/11
        for k in range(12): z = kz+.75+k*st; g = k % 3 == 0; h = .075 if g else .040; R = kr*(1.06-.14*(z-kz)/kh)+(.115 if g else .10); P = np.array([(-h, -.10), (-h, .0), (-h*.7, .02), (h*.7, .02), (h, 0), (h, -.10)]); m.fl(lambda u, v, z=z, R=R, P=P: ring(2*pi*u, R+np.interp(v, np.linspace(0, 1, 6), P[:, 1])+.012*np.sin(6*pi*u+k), z+np.interp(v, np.linspace(0, 1, 6), P[:, 0])+.015*np.sin(2*pi*u+k*2)), 21, 6, 'eisen', lambda u, v: (.05+.9*v, .02+.96*np.abs((u*8) % 2-1)), innen=lambda u, v, z=z: ring(0*u, 0, z), ton=1.1 if g else .9, minu=11, minv=4)
    elif n == 'stundendocht': m.rohr(spl([(kx, ky, top-.45), (kx+.02, ky, top-.05), (kx+.07, ky+.03, top+.16)]), lambda v: .05-.015*v, 5, 3, 'dunkel')
    else: c = A(kx+.07, ky+.03, top+.10); m.fl(lambda u, v: c+np.stack([.17*np.interp(v, [0, .15, .35, .65, 1], [.3, .85, 1, .5, .02])*np.cos(2*pi*u)+.04*np.sin(v*5), .17*np.interp(v, [0, .15, .35, .65, 1], [.3, .85, 1, .5, .02])*np.sin(2*pi*u), 1.0*v], -1), 9, 8, 'flamme', lambda u, v: (.1+.8*u, .95-.9*v), innen=lambda u, v: c+A(0, 0, 1.)*v[..., None], minu=6, minv=5)
sm_ = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a), 0, 1))
def bogen(m, q, r):
    x = (q['lo'][0]+q['hi'][0])/2; so = Q.KY-.05; i = int(q['teil'][-1]); RM = Q.RM; yi = Q.cut([tuple(k) for k in RM[:, ::-1]], np.clip(x, RM[:, 0].min()+.05, 9)); si = abs(yi[1]); un = lambda t: np.stack([so-.12+(si-so+.12)*(1-np.cos(t*pi/2)), 3.15+2.10*np.sin(t*pi/2)], -1); ob = lambda t: np.stack([so+.05+(si-.03-so-.05)*sm2(t), np.interp(t, [0, .25, 1], [3.15, 4.22, 6.02])], -1)
    pt = lambda e, x_: np.stack([x+x_+0*e[..., 0], e[..., 0], e[..., 1]], -1)
    for s in (-1, 1): m.fl(lambda u, v, s=s: pt(un(u)*(1-v)[..., None]+ob(u)*v[..., None], s*.15), 9, 2, 'werk', lambda u, v: (.02+.9*u, .3+.2*v), aussen=A(s, 0, 0), ton=.9, minu=5)
    m.fl(lambda u, v: pt(un(u), (2*v-1)*.15), 9, 2, 'werk', lambda u, v: (.02+.9*u, .6+.1*v), aussen=A(0, 0, -1), ton=.75, minu=5); K = 7
    for k in range(K):
        a, b = ob(np.array(.25+.75*k/K)), ob(np.array(.25+.75*(k+1)/K)); d = b-a; l = np.linalg.norm(d); d = d/l; nn = A(-d[1], d[0]); nn = nn if nn[1] > 0 else -nn; X = np.stack([A(0, d[0], d[1]), A(0, nn[0], nn[1]), A(1, 0, 0)]); c = (a+b)/2; block(m, (x, c[0], c[1]), X, (l/2-.008, .09, .215), r, r.uniform(.85, 1.15), .025, .012, 'werk')
def sm2(t): return np.interp(t, [0, .25, 1], [0, .0, 1])
# ================= Bauen =================
STOFF = dict(quader='stein', werk='werk', moertel='dunkel', schindel='schiefer', dachsilber='blei', beschlag='eisen', eisen='eisen', deckel='grab')
def setze(m, q, r, S, Z=None):
    """eine aufgezeichnete Stelle bauen; Z = (R, t) zusaetzliche Bewegung im Spielraum (Ruine)"""
    D, t0 = (np.eye(3), np.zeros(3)) if Z is None else Z; m.M = (D@ZQ@q['M'], D@(ZQ@q['t'])+t0); m.gruppe = q['teil']; m.stoff = STOFF.get(q['mat'], 'stein'); a = q['art']; anfang = len(m.p)
    if a == 'stueck':
        g = q['mass']; 
        if q['name'][0] == 'v' and q['teil'] == 'treppe': m.stoff = 'werk'
        stueck(m, q['name'], g, r)
    elif a == 'roh':
        if q['mat'] == 'scheibe': W = lambda y: np.interp(y, [-Q.FH/2, Q.FH/2-Q.FH*.3, Q.FH/2], [Q.FW/2*.55, Q.FW/2, Q.FW/2*.62]); y = lambda v: np.interp(v, [0, .5, 1], [-Q.FH/2, Q.FH*.2, Q.FH/2]); m.fl(lambda u, v: np.stack([(2*u-1)*W(y(v)), y(v), .0*u], -1), 2, 3, 'fenster', lambda u, v: (.5+(2*u-1)*W(y(v))/.66*.985, .5-y(v)/1.55*.985), aussen=A(0, 0, 1), minv=3)
        else: roh(m, q, r, 'dunkel', 1.3)
    elif a == 'rohr': stab(m, q, r)
    elif a == 'kette': kette(m, q, r)
    elif a == 'tuch': m.gruppe = 'tuch'; tuecher(m, q, np.random.default_rng(q['seed']))
    else: einzelform(m, q, S, r)
    m.M = None; return m.p[anfang:]
def bau(S):
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(100+S)
    for q in plan(S): setze(m, q, r, S)
    return m, dict(nr=S)
if __name__ == '__main__':
    import time, collections; t = time.time(); m, _ = bau(int(sys.argv[1])); d = m.spiel(); print([len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2), round(time.time()-t, 1)); g = np.array([q['teil'] for q in m.p])[d['Q'][d['I'][0][:, 0]]]; print(collections.Counter(g).most_common(60))
