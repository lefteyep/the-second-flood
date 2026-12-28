"""Die Kaserne der Duenenfaenge: Stufe 1, 2, 3. Masse in Metern, x rechts, y oben, z vorn (Tor)."""
import numpy as np
from netz import *
from tex import INSEL, ROWS
pi = np.pi; up = A(0, 1, 0); BM = INSEL['mauer'][4]; HM = BM*INSEL['mauer'][3]/INSEL['mauer'][2]; REIHE = np.r_[0, np.cumsum(ROWS)]*HM/sum(ROWS)
AN = .11                        # Anzug: die Waende stehen unten weiter aus
# ---------- einzelne Steine ----------
def block(m, c, X, h, r, ton=1., fase=.035, wack=.02, insel='stein', klein=False, bruch=0., boden=False):
    """behauener Stein mit verwackelten, manchmal abgeschlagenen Ecken; X = drei Achsen (Zeilen), h = halbe Masse"""
    c, X, h = np.array(c, float), np.array(X, float), np.array(h, float); fase = min(fase, .45*h.min()); E = {}; anfang = len(m.p)
    for a in (-1, 1):
        for b in (-1, 1):
            for d in (-1, 1):
                q = A(a, b, d)*h+r.normal(0, wack, 3)*np.minimum(1, h/.15)
                if b > 0 and r.random() < bruch: q[1] -= r.uniform(.2, .75)*h[1]; q[[0, 2]] *= r.uniform(.7, .95)
                E[a, b, d] = q
    iw, ih = INSEL[insel][4], INSEL[insel][4]*INSEL[insel][3]/INSEL[insel][2]; ein = {}
    for k, q in E.items():
        for a in range(3): v = q.copy(); o = [i for i in range(3) if i != a]; v[o] -= np.array(k)[o]*fase; ein[k, a] = c+v@X
    def viereck(p, aussen, uv, kl, tn): p = [np.asarray(q) for q in p]; m.fl(lambda u, v: ((1-u)*(1-v))[..., None]*p[0]+(u*(1-v))[..., None]*p[1]+(u*v)[..., None]*p[2]+((1-u)*v)[..., None]*p[3], 2, 2, insel, uv, aussen=aussen, ton=ton*tn, klein=kl)
    for a in range(3):
        b, d = [(1, 2), (0, 1), (0, 1)][a] if a else (2, 1); b, d = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[a]
        for s in (-1, 1):
            if a == 1 and s < 0 and not boden: continue
            k = lambda x, y: tuple(int(q) for q in np.where(np.arange(3) == a, s, np.where(np.arange(3) == b, x, y))); w, hh = min(.96, 2*h[b]/iw), min(.96, 2*h[d]/ih); ox, oy = r.uniform(.01, .99-w), r.uniform(.01, .99-hh)
            viereck([ein[k(-1, -1), a], ein[k(1, -1), a], ein[k(1, 1), a], ein[k(-1, 1), a]], X[a]*s, lambda u, v, ox=ox, oy=oy, w=w, hh=hh: (ox+u*w, oy+(1-v)*hh), klein, 1.)
    for a, b in ((0, 1), (1, 2), (0, 2)):
        d = 3-a-b
        for sa in (-1, 1):
            for sb in (-1, 1):
                if (a == 1 and sa < 0) or (b == 1 and sb < 0): continue
                def k(t): q = [0, 0, 0]; q[a], q[b], q[d] = sa, sb, t; return tuple(q)
                ox, oy = r.uniform(.01, .5), r.uniform(.01, .9); viereck([ein[k(-1), a], ein[k(1), a], ein[k(1), b], ein[k(-1), b]], X[a]*sa+X[b]*sb, lambda u, v, ox=ox, oy=oy: (ox+u*min(.45, 2*h[d]/iw), oy+v*.02), True, 1.10)
    for k in E:                             # Eckdreiecke schliessen den Stein
        if k[1] < 0 and not boden: continue
        p = [ein[k, a] for a in range(3)]; m.fl(lambda u, v, p=p: ((1-u)*(1-v))[..., None]*p[0]+(u*(1-v))[..., None]*p[1]+v[..., None]*p[2], 2, 2, insel, lambda u, v: (.3+.01*u, .3+.01*v), aussen=(np.array(k)@X), ton=ton*1.1, klein=True)
    for q in m.p[anfang:]: q['st'] = (0,)
    ox, oy = r.uniform(.05, .5, 2)            # aus der Ferne reicht der ganze Stein ohne Fasen
    for a in range(3):
        b, d = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[a]
        for t in (-1, 1):
            if a == 1 and t < 0 and not boden: continue
            k = lambda x, y: tuple(int(q) for q in np.where(np.arange(3) == a, t, np.where(np.arange(3) == b, x, y))); viereck([c+E[k(*q)]@X for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], X[a]*t, lambda u, v: (ox+u*min(.4, 2*h[b]/iw), oy+(1-v)*min(.4, 2*h[d]/ih)), klein, 1.02); m.p[-1]['st'] = (1, 2)
RI = {'v': (A(1, 0, 0), A(0, 0, 1)), 'h': (A(-1, 0, 0), A(0, 0, -1)), 'l': (A(0, 0, 1), A(-1, 0, 0)), 'r': (A(0, 0, -1), A(1, 0, 0))}
def wandstueck(m, p, q, n, y0, y1, r, start, ton=1., an=AN, oben=None, nv=2, zieh=(0, 0)):
    """gemauerte Flaeche von p nach q (x, z an der Oberkante), nach unten ausgestellt; Verband laeuft ueber Stuecke weiter"""
    p, q = A(p[0], 0, p[1]), A(q[0], 0, q[1]); L = np.linalg.norm(q-p); t = (q-p)/L; a = 0.; yo = REIHE[int(r.integers(0, 3))] if y1-y0 < 3.2 else 0.; yo = min(yo, max(0, HM-(y1-y0)-.01))
    while a < L-1e-3:
        u0 = (start+a) % BM; b = min(L, a+BM-u0)
        def f(u, v, a=a, b=b):
            s = a+(b-a)*u; top = y1 if oben is None else np.minimum(y1, oben(s)); y = y0+(top-y0)*v; tief = (y1-y)*an; e = np.where(s < 1e-6, -zieh[0], 0)+np.where(s > L-1e-6, zieh[1], 0); return p+s[..., None]*t+(tief*e)[..., None]*t+tief[..., None]*n+y[..., None]*up
        m.fl(f, 2+int((b-a)/1.1) if oben is None else max(3, int((b-a)/.16)), max(nv, 2+int((y1-y0)/1.1)), 'mauer', lambda u, v, u0=u0, a=a, b=b, f=f: ((u0+(b-a)*u)/BM, 1-(yo+(f(u, v)[..., 1]-y0))/HM), aussen=n, ton=ton); a = b
def scharte(m, o, t, n, r, b=.13, h=.62):
    """Schiessscharte: dunkle Tiefe, seitlich und oben ein Stein"""
    m.gruppe = 'scharte'; o = np.asarray(o, float); m.fl(lambda u, v: o+((u-.5)*b*1.25)[..., None]*t+((v-.5)*h)[..., None]*up+n*.012, 2, 2, 'dunkel', lambda u, v: (.2+.1*u, .1+.4*(1-v)), aussen=n, ton=.8)
    X = np.stack([t, up, n])
    for s in (-1, 1): block(m, o+t*s*(b/2+.045)+n*.012, X, (.045, h/2+.02, .045), r, 1.02, .015, .006, klein=True)
    block(m, o+up*(h/2+.05), X, (b/2+.11, .055, .06), r, 1.1, .02, .008, klein=True); block(m, o-up*(h/2+.04), X, (b/2+.10, .04, .055), r, .98, .015, .006, klein=True)
def frei(m, p, selbst):
    """steckt der Punkt in einem anderen, hoeheren Turm?"""
    return not any(t is not selbst and t[0]+.03 < p[0] < t[1]-.03 and t[2]+.03 < p[2] < t[3]-.03 and t[4] < p[1] < t[5]-.05 for t in m.tuerme)
def spaeter(m, tue): m.jobs.append((m.gruppe, tue))
def fertig(m):
    for g, tue in m.jobs: m.gruppe = g; tue()
    return m
def turm(m, x0, x1, z0, z1, y0, y1, r, seiten='vhlr', scharten=None, zinnen=True, ton=1., dach=True, bruest=.40, zb=.36, an=AN, ecken=True, weg=0., krone=None):
    """rechteckiger Turm: ausgestellte Waende, Eckquader, helle Bruestung aus einzelnen Platten, Zinnen, begehbares Dach"""
    K = {'v': ((x0, z1), (x1, z1)), 'h': ((x1, z0), (x0, z0)), 'l': ((x0, z0), (x0, z1)), 'r': ((x1, z1), (x1, z0))}; krone = seiten if krone is None else krone; nach = {'v': 'lr', 'h': 'rl', 'l': 'hv', 'r': 'vh'}; H = y1-y0; yb = y1-bruest if zinnen else y1; st = r.uniform(0, BM); zh = .235; ich = (x0, x1, z0, z1, y0, y1); m.tuerme.append(ich); r = np.random.default_rng(int(r.integers(1 << 30)))
    def setze(c, *a, **k): spaeter(m, lambda: frei(m, c, ich) and block(m, c, *a, **k))
    for k in 'vrhl':
        p, q = K[k]; t, n = RI[k]; t = A(q[0]-p[0], 0, q[1]-p[1]); L = np.linalg.norm(t); t = t/L
        m.gruppe = 'mauer'
        if k in seiten: wandstueck(m, p, q, n, y0, yb+.03, r, st, ton, an, zieh=(1 if nach[k][0] in seiten else 0, 1 if nach[k][1] in seiten else 0))
        st += L
        X = np.stack([t, up, n]); P = A(p[0], 0, p[1])
        if k in krone and zinnen:                 # Bruestung und Zinnen
            m.gruppe = 'bruestung'; g = max(1, int(round(L/.80))); e = np.linspace(-.07, L+.07, g+1); e[1:-1] += r.normal(0, .06, g-1)
            for i in range(g): setze(P+t*(e[i]+e[i+1])/2+n*-.115+up*(yb+bruest/2+r.normal(0, .010)), X, ((e[i+1]-e[i])/2-.004, bruest/2, .185+r.normal(0, .008)), r, r.uniform(.94, 1.10), .035, .012)
            g = max(2, int(round((L+zb*.7)/(zb*1.75)))); c = np.linspace(zb/2-.06, L-zb/2+.06, g)
            for i, s in enumerate(c):
                if r.random() < weg: continue
                hh = zh*r.uniform(.78, 1.12); setze(P+t*(s+(0 if i in (0, g-1) else r.normal(0, .02)))-n*.115+up*(y1+hh/2-.01), X, (zb/2*r.uniform(.90, 1.06), hh/2, .165), r, r.uniform(.96, 1.16), .035, .018, bruch=.10)
        if ecken and k in seiten and nach[k][1] in seiten:         # Eckquader: wechselnd lang, mit echtem Umriss
            m.gruppe = 'ecke'; y = y0+.02; j = int(r.integers(0, 2)); Q = A(q[0], 0, q[1]); n2 = RI[nach[k][1]][1]
            while y < yb-.12:
                hh = min(r.uniform(.30, .44), yb-y); hh = yb-y if yb-y-hh < .15 else hh; a, b = (.30, .17) if j % 2 else (.17, .30); a *= r.uniform(.85, 1.2); b *= r.uniform(.85, 1.2); y_ = y+hh/2; tf = (yb-y_)*an; o = Q+n*(tf+.022)+n2*(tf+.022)
                setze(o-n2*a-n*b+up*y_, np.stack([n2, up, n]), (a, hh/2-.004, b), r, ton*r.uniform(.90, 1.10), .035, .012); y += hh; j += 1
    if dach:
        m.gruppe = 'dach'; w, d, b0 = x1-x0, z1-z0, INSEL['boden'][4]; ox, oz = r.uniform(0, max(.001, 1-w/b0)), r.uniform(0, max(.001, 1-d/b0)); yd = yb-.02 if zinnen else y1
        m.fl(lambda u, v: np.stack([x0+w*u, 0*u+yd, z0+d*v], -1), 2, 2, 'boden', lambda u, v: (ox+u*min(.99, w/b0), oz+v*min(.99, d/b0)), aussen=up, ton=ton*.98)
    for k, L_ in (scharten or {}).items():
        p, q = K[k]; t, n = RI[k]; t = A(q[0]-p[0], 0, q[1]-p[1]); L = np.linalg.norm(t); t = t/L
        for s, y in L_: o = A(p[0], y, p[1])+t*L*s+n*((yb-y)*an+.004); spaeter(m, lambda o=o, t=t, n=n: frei(m, o, ich) and scharte(m, o, t, n, r))
def paar(m, y, *mitten, d=.055): return [(c+s*d, y) for c in mitten for s in (-1, 1)]
# ---------- Stosszaehne ----------
ZR = lin([0, .10, .30, .50, .68, .82, .93, 1.], [1., 1.02, .97, .82, .62, .40, .19, .02])
def zahnkurve(fuss, spitze, bauch, h):
    """Fuss am Boden, Bauch nach aussen, Spitze neigt sich zum Bau"""
    f, s = A(*fuss), A(*spitze); d = s-f; aus = -nrm(A(d[0], 0, d[2])); return spl([f-up*.25, f+up*h*.17+aus*bauch*.45, f+up*h*.38+aus*bauch*.70, f+up*h*.62+d*A(1, 0, 1)*.10, f+up*h*.82+d*A(1, 0, 1)*.40, f+up*h*.945+d*A(1, 0, 1)*.74, s])
def ring(m, K, R, a, b, r, breit=.045, naegel=11, insel='bronze', ton=1.):
    """genietetes Bronzeband mit zwei dicken Raendern"""
    m.gruppe = 'ring'; T = lambda v: a+(b-a)*np.asarray(v); m.rohr(lambda v: K(T(v)), lambda v: R*ZR(T(v))+breit, 20, 2, insel, ton=ton)
    for c in (a, b): m.rohr(lambda v, c=c: K(c+(np.asarray(v)-.5)*(b-a)*.17), lambda v, c=c: R*ZR(c)+breit*(.15+1.55*np.sin(np.clip(v, 0, 1)*pi)**.45), 20, 4, insel, ton=1.22*ton)
    k0 = K(T(.5)); d = nrm(K(T(.55))-K(T(.45))); e = nrm(np.cross(d, A(.31, .2, .93))); f = np.cross(d, e); ph = r.uniform(0, 1)
    for i in range(naegel):
        w = 2*pi*(i+ph+r.normal(0, .05))/naegel; o = nrm(e*np.cos(w)+f*np.sin(w)); p = k0+o*(R*ZR(T(.5))+breit-.01); m.rohr(lambda v, p=p, o=o: p+np.asarray(v)[..., None]*o*.058, lambda v: .062*np.sqrt(np.clip(1-np.asarray(v)**2, .0004, 1)), 6, 3, 'bronze', ton=1.55, klein=True)
def zahn(m, fuss, spitze, bauch, R, r, baender=(), sockel=True, ton=1.):
    h = spitze[1]; K = zahnkurve(fuss, spitze, bauch, h); m.gruppe = 'zahn'; ph = r.uniform(0, 6)
    def RR(v): return R*ZR(v)*(1+.012*np.sin(v*23+ph))
    m.rohr(K, RR, 22, 34, 'zahn', ton=ton)
    if sockel: m.gruppe = 'sockel'; e = .115*5.2/h; m.rohr(K, lambda v: 0*v, 3, 1, 'leder') if 0 else None; m.rohr(lambda v: K(.0+np.asarray(v)*e*1.05), lambda v: R*1.02+.075-.02*np.asarray(v), 20, 5, 'leder', ton=.95); ring(m, K, R, e*1.0, e*1.0+.062*5.2/h, r, .075)
    for a in baender: ring(m, K, R, a, a+.058*5.2/h, r, .05)
    return K
# ---------- Tuch ----------
def zausel(r, n=60, tief=.14, streifen=5):
    """ausgerissene Kante: wenige lange Fetzen, dazwischen kurze Zacken (Anteil der Laenge, der bleibt)"""
    x = np.linspace(0, 1, n); y = 1-tief*np.abs(r.normal(0, .55, n)); y[1::2] -= tief*.35
    for c in r.uniform(.03, .97, streifen): y -= tief*r.uniform(.7, 1.6)*np.exp(-((x-c)/.012)**2)
    return lambda u: np.interp(u, x, np.clip(y, .3, 1))
def segel(m, E, haenge, r, ton=1., nu=41, nv=13, zer=None, insel='segel'):
    """haengendes Tuch zwischen vier Punkten: hinten links, hinten rechts, vorn rechts, vorn links; Kanten schwingen ein, Mitte haengt durch"""
    m.gruppe = 'tuch'; hl, hr, vr, vl = [A(*e) for e in E]; z = zer or zausel(r, 61, .10, 7); ph = r.uniform(0, 6)
    def F(u, v, tief=0.):
        b = 4*u*(1-u); c = 4*v*(1-v); h_ = hl+(hr-hl)*u[..., None]+A(0, -haenge*.62, .34)*b[..., None]; w_ = vl+(vr-vl)*u[..., None]+A(0, -haenge*.70, -.62)*b[..., None]; P = h_+(w_-h_)*v[..., None]; q = nrm(hr-hl); P = P+q*((1-2*u)*c*.42)[..., None]-up*(haenge*.42*c*(.25+.75*b)+tief)[..., None]
        falte = .050*np.sin(u*31+ph+2*v)*(.35+.65*c)*(1-.5*b)+.075*np.sin(u*13+v*4+ph)*c; strahl = .06*np.sin(np.arctan2(v+.02, u+.02)*16)*np.exp(-3*np.hypot(u, v))+.06*np.sin(np.arctan2(v+.02, 1.02-u)*16)*np.exp(-3*np.hypot(1-u, v)); return P+up*(falte+strahl)[..., None]
    for d, au, tn in ((0., up, 1.), (.02, -up, .62)): m.fl(lambda u, v, d=d: F(u, v*z(u), d), nu, nv, insel, lambda u, v: (.004+.992*u, v*z(u)*.995), aussen=au, ton=tn*ton, minu=11, minv=5)
    m.gruppe = 'seil'; m.rohr(lambda t: F(np.asarray(t), 0*np.asarray(t), .01), lambda v: .034+0*v, 5, 20, 'seil', off=.2, ton=1.1); return F
def tau(m, p, q, r, durch=.05, w=.030, knoten=True):
    p, q = A(*p), A(*q); m.gruppe = 'seil'; m.rohr(spl([p, (p+q)/2-up*durch, q]), lambda v: w+0*v, 5, 5, 'seil')
    if knoten: m.rohr(lambda t: p+(np.asarray(t)[..., None]-.5)*nrm(q-p)*.22, lambda v: .085*np.sin(np.clip(v, 0, 1)*pi)**.5+.01, 7, 5, 'seil')
def pfahl(m, x, z, y0, y1, r, w=.085, neig=(0, 0)):
    m.gruppe = 'pfahl'; K = lambda t: A(x, y0, z)+np.asarray(t)[..., None]*A(neig[0], y1-y0, neig[1]); m.rohr(K, lambda v: w*(1-.18*v), 8, 4, 'holz')
    m.rohr(lambda t: K(1.)-up*.02+np.asarray(t)[..., None]*up*.16, lambda v: w*.9*np.sqrt(np.clip(1-np.asarray(v), .002, 1)), 8, 3, 'holz', ton=.9, klein=True)
def banner(m, x, oben, z, r, b=.80, l=3.1, ton=1., n=A(0, 0, 1), an=AN):
    m.gruppe = 'tuch'; t = nrm(np.cross(up, n)); ph = r.uniform(0, 6); zz = zausel(r, 25, .16, 3); o = A(x, oben, z); LB = INSEL['banner'][4]*INSEL['banner'][3]/INSEL['banner'][2]
    def f(u, v, d=0.): w = v*zz(u); q = (u-.5)*b*(1-.10*w+.03*np.sin(w*9+ph)); aus = .10+l*w*an+.05*np.sin(u*9+ph)*(.3+w)+.11*w*w*np.sin(ph+3*w)+.05*np.sin(w*8+ph)*w-d; return o+q[..., None]*t-(l*w)[..., None]*up+aus[..., None]*n
    m.fl(f, 25, 15, 'banner', lambda u, v: (.02+.96*u, v*zz(u)*min(.995, l/LB)), aussen=n, ton=ton, minu=7, minv=6); m.gruppe = 'pfahl'; m.rohr(lambda q: o+(np.asarray(q)[..., None]-.5)*t*(b+.26)+n*.10+up*.02, lambda v: .042+0*v, 6, 2, 'holz')
    for s in (-.36, .36): m.gruppe = 'seil'; m.rohr(lambda q, s=s: o+t*b*s+n*(.10+.075*np.cos(np.asarray(q)*2*pi))[..., None]+up*(.02+.075*np.sin(np.asarray(q)*2*pi))[..., None], lambda v: .020+0*v, 5, 8, 'seil', klein=True)
def fahne(m, x, z, y0, y1, r, l=3.3, h=1.75, ton=1., richt=A(.93, 0, .37)):
    """Mast mit Bronzespitze, zerrissene Fahne mit gekreuzten Stosszaehnen"""
    m.gruppe = 'mast'; m.rohr(lambda t: A(x, y0, z)+np.asarray(t)[..., None]*up*(y1-y0), lambda v: .085-.02*v, 9, 5, 'holz', ton=1.05); d = nrm(richt); q = np.cross(d, up)
    for y in (y1-.18, y1-h-.32, (y0+y1-h)/2): m.rohr(lambda t, y=y: A(x, y, z)+(np.asarray(t)[..., None]-.5)*up*.13, lambda v: .115-.05*np.abs(2*v-1)**4, 9, 4, 'bronze', ton=1.2)
    m.rohr(lambda t: A(x, y1, z)+np.asarray(t)[..., None]*up*.42, lambda v: np.interp(v, [0, .15, .35, 1], [.06, .115, .10, .006]), 9, 6, 'bronze', ton=1.45); m.gruppe = 'tuch'; ph = 1.1; KV = lin([0, .10, .19, .27, .36, .45, .55, .63, .73, .82, .90, 1.], [.60, .84, .66, .97, .70, .62, .90, .67, 1.0, .72, .58, .70])
    ob = y1-.25
    def F(u, v, s=0.): w = u*KV(v)*(1-.03*np.abs(np.sin(v*71))*u**4); eng = 1-.46*np.clip(w-.42, 0, 1)**1.1; fr = np.sin(v*2*pi*4.5)*.045*np.clip((w-.45)/.5, 0, 1); y = ob-h*(.5+(v-.5)*eng+fr)-.42*w*w+.10*np.sin(w*7+ph)*w+.10*np.sin(pi*v)*(1-w)*0; quer = (.20*np.sin(w*8.5+v*1.4+ph)+.07*np.sin(w*19+v*3))*np.clip(w*2.2, 0, 1)*(.6+.6*w)+s; return A(x, 0, z)+(w*l+.07)[..., None]*d+y[..., None]*up+quer[..., None]*q
    for s, au in ((.008, q), (-.008, -q)): m.fl(lambda u, v, s=s: F(u, v, s), 27, 41, 'flagge', lambda u, v: (.004+.99*u*KV(v), .01+.98*v), aussen=au, ton=ton, minu=8, minv=14)
    for v0 in (.02, .98): tau(m, A(x, ob-h*v0, z), F(np.array(.02), np.array(v0)), r, 0, .028)
# ---------- Tor ----------
TG, TK, TS = 1.04, 2.15, 3.48              # halbe Weite, Kaempfer, Scheitel
bog = lambda x, g=TG, k=TK, t=TS: k+(t-k)*np.sqrt(np.clip(1-np.clip(np.abs(x)/g, 0, 1)**1.6, 0, 1))*(1-.10*np.clip(np.abs(x)/g, 0, 1))
def torwand(m, z, b, y1, r, tiefe=1.36, ton=1.):
    m.gruppe = 'mauer'; n = A(0, 0, 1); st = 1.3
    for s in (-1, 1): wandstueck(m, *([(-b, z), (-TG, z)] if s < 0 else [(TG, z), (b, z)]), n, 0, y1, r, st if s < 0 else st+b+TG, ton, 0.)
    m.fl(lambda u, v: (lambda x: np.stack([x, bog(x)+(y1-bog(x))*v, z+0*x], -1))((u*2-1)*TG), 17, 2, 'mauer', lambda u, v: ((st+b-TG+2*TG*u)/BM % 1.0001, 1-(bog((u*2-1)*TG)+(y1-bog((u*2-1)*TG))*v)/HM), aussen=n, ton=ton)
    P = lambda t: (lambda t: np.stack([np.where(t < .3, -TG, np.where(t > .7, TG, TG*np.sin((np.clip(t, .3, .7)-.5)/.4*pi*1.))), np.where(t < .3, TK*t/.3, np.where(t > .7, TK*(1-t)/.3, bog(TG*np.sin((np.clip(t, .3, .7)-.5)/.4*pi)))), 0*t], -1))(np.asarray(t, float))
    m.gruppe = 'torgang'; m.fl(lambda u, v: P(u)+A(0, 0, 1)*(z-v*tiefe)[..., None], 25, 3, 'mauer', lambda u, v: (.05+.36*v, .02+.95*np.abs(u*2-1)), aussen=A(0, -1, 0), ton=.45)
    m.fl(lambda u, v: (lambda x: np.stack([x, bog(x)*v, z-tiefe+0*x], -1))((u*2-1)*TG), 9, 3, 'dunkel', lambda u, v: (.1+.8*u, 1-.9*v), aussen=n, ton=.55); m.fl(lambda u, v: np.stack([(u*2-1)*TG, .03+0*u, z+.3-v*(tiefe+.3)], -1), 2, 3, 'boden', lambda u, v: (.1+.4*u, .1+.4*v), aussen=up, ton=.6)
    m.gruppe = 'bogen'                      # Gewaende: zwei Reihen Keilsteine
    for g, dz, br, hub in ((.13, .10, .13, 1.), (.31, .035, .085, 1.)):
        N = 21; T = np.r_[np.linspace(0, .3, 6)[:-1], np.linspace(.3, .7, N-10), np.linspace(.7, 1, 6)[1:]]; Q = []
        for t in T: p = P(t); e = 1e-3; d = nrm(P(min(1, t+e))-P(max(0, t-e))); a = A(-d[1], d[0], 0); a = a if a@(p-A(0, 1.3, 0)) > 0 else -a; a = nrm(A(np.sign(p[0]), 0, 0)) if t < .29 or t > .71 else (A(0, 1, 0) if abs(t-.5) < .01 else a); Q.append(p+a*g)
        for i in range(len(Q)-1): c = (Q[i]+Q[i+1])/2; d = Q[i+1]-Q[i]; l = np.linalg.norm(d); d /= l; a = A(-d[1], d[0], 0); a = a if a@(c-A(0, 1.2, 0)) > 0 else -a; block(m, c+A(0, 0, z+dz), np.stack([d, a, n]), (l/2+.012, br, .13), r, r.uniform(1., 1.14), .028, .006, boden=True)
    for s in (-1, 1): block(m, (s*(TG+.20), TK-.02, z+.09), np.eye(3), (.27, .075, .19), r, 1.12, .03, .008, boden=True)
# ---------- Sand am Mauerfuss ----------
def sandsaum(m, P, r, breit=.95, hoch=.34):
    """unregelmaessiger Sandkeil rund um den Bau; P = Eckenzug (x, z)"""
    m.gruppe = 'sand'; P = np.array(P+[P[0]], float)*1.02; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = l[-1]; ph = r.uniform(0, 6, 6); pos = lambda s: np.stack([np.interp(s, l, P[:, 0]), np.interp(s, l, P[:, 1])], -1); mitte = P[:-1].mean(0); n_ = max(4, int(L/5.2))
    welle = lambda s: .5*np.sin(2*pi*7*s/L+ph[0])+.35*np.sin(2*pi*17*s/L+ph[1])+.25*np.sin(2*pi*31*s/L+ph[2])
    for i in range(n_):
        def f(u, v, i=i): s = (i+u)/n_*L; p = pos(s); d = nrm((pos((s+.5) % L)+pos((s-.5) % L))/2-mitte); d = nrm(d*np.maximum(.2, np.abs(d))); b = breit*(1+.42*welle(s)); h = hoch*(1+.55*np.sin(2*pi*5*s/L+ph[3])+.3*np.sin(2*pi*13*s/L+ph[4])); q = p+d*((v*1.18-.18)*b)[..., None]; y = np.maximum(h*.1, h)*(1-v)**1.6-.06*v+.03*np.sin(s*5+v*7)*v*(1-v)*4; return np.stack([q[..., 0], y, q[..., 1]], -1)
        m.fl(f, 25, 6, 'sand', lambda u, v: (.01+.98*u, .01+.3*v+.33*(i % 3)), aussen=up, ton=1., minu=9, minv=3)
    for k in range(34):                    # heruntergefallene Brocken
        s = r.uniform(0, L); p = pos(s); d = nrm(p-mitte); g = r.uniform(.05, .16); q = p+d*r.uniform(.15, breit*.9); w = r.uniform(0, 3); X = np.stack([A(np.cos(w), .1, np.sin(w)), A(-.1, 1, .05), A(-np.sin(w), 0, np.cos(w))]); block(m, (q[0], g*.5, q[1]), X, (g, g*.6, g*.75), r, r.uniform(.8, 1.05), .03, .02, klein=True)
# ---------- Gesamtbau ----------
ZAEHNE = {'vorn': ((3.05, 0, 5.30), (1.35, 5.75, 4.45), .22, .71), 'mitte': ((5.45, 0, -.35), (3.05, 7.0, .25), .22, .77), 'hinten': ((4.95, 0, -4.35), (2.35, 8.9, -3.1), .22, .82)}
def zaehne(m, r, welche):
    K = {}
    for w in welche:
        f, s, b, R = ZAEHNE[w]
        for q in (-1, 1): K[w, q] = zahn(m, (f[0]*q, f[1], f[2]+(.12*q if w != 'vorn' else 0)), (s[0]*q, s[1]*(1+.02*q), s[2]), b, R, r, baender={'vorn': (), 'mitte': (.46,), 'hinten': (.52,)}[w])
    return K
def unterbau(m, st, r):
    """alle Stufen: Hof mit Wehrmauer, Torbau, Eckbastionen, Seitenbastionen"""
    for q in ((-4.35, -1.42), (1.42, 4.35)): m.gruppe = 'mauer'; wandstueck(m, (q[0], 3.85), (q[1], 3.85), A(0, 0, 1), 0, 2.38, r, .7+q[0]+5)
    m.fl(lambda u, v: np.stack([(u*2-1)*5.3, 0*u+.02, -5.6+10.9*v], -1), 5, 5, 'sand', lambda u, v: (.02+.96*u, .02+.96*v), aussen=up, ton=.8)
    turm(m, -4.35, 4.35, -4.75, 3.85, 0, 2.75, r, seiten='hlr', krone='vhlr', scharten={'l': paar(m, 1.6, .16, .82), 'r': paar(m, 1.6, .18, .84)})
    for s in (-1, 1):
        a, b = sorted((s*2.75, s*4.65)); turm(m, a, b, 2.45, 4.20, 0, 3.05, r, scharten={'v': paar(m, 1.75, .5 if s > 0 else .42, d=.10), 'r' if s > 0 else 'l': paar(m, 1.75, .5, d=.11)})      # vorn
        a, b = sorted((s*3.6, s*4.95)); turm(m, a, b, -2.15, 1.05, 0, 3.25, r, scharten={'r' if s > 0 else 'l': paar(m, 1.9, .22, .78, d=.055)})      # Seite
        a, b = sorted((s*3.0, s*4.75)); turm(m, a, b, -5.15, -3.55, 0, 3.55, r, scharten={'h': paar(m, 2.0, .5, d=.10)})      # hinten
    # Torbau
    zt = 4.75; torwand(m, zt, 1.42, 4.00, r); turm(m, -1.5, 1.5, 3.3, zt+.03, 2.2, 4.25, r, seiten='h', krone='vh', ton=1.)
    for s in (-1, 1): a, b = sorted((s*1.36, s*2.20)); turm(m, a, b, 3.4, zt+.38, 0, 4.60, r, zb=.27, scharten={'r' if s > 0 else 'l': [(.5, 2.2)]})
    sandsaum(m, [(-2.4, 5.35), (-2.35, 4.6), (-4.95, 4.45), (-5.05, 1.2), (-5.2, 1.1), (-5.2, -2.3), (-5.0, -2.4), (-5.05, -5.35), (5.05, -5.35), (5.0, -2.4), (5.2, -2.3), (5.2, 1.1), (5.05, 1.2), (4.95, 4.45), (2.35, 4.6), (2.4, 5.35), (1.1, 5.25), (-1.1, 5.25)], r)
def bau(st):
    s = dict(nr=st); m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(60+st); r0 = np.random.default_rng(7); unterbau(m, st, r0)
    banner(m, 1.78, 4.24, 5.17, r0, l=3.35)
    if st == 1:
        turm(m, .9, 2.3, -3.6, -2.4, 2.4, 3.75, r, zb=.26, bruest=.28, scharten={'v': [(.5, 2.95)]}); zaehne(m, r0, ['vorn']); return fertig(m), s
    if st == 2:
        turm(m, -3.55, 3.75, -4.45, -1.15, 2.4, 4.15, r, scharten={'v': paar(m, 3.2, .16, .52, .84, d=.03), 'h': paar(m, 3.2, .3, .7, d=.03), 'l': paar(m, 3.2, .5, d=.06), 'r': paar(m, 3.2, .5, d=.06)}); turm(m, 1.7, 3.3, -4.2, -2.6, 3.7, 5.35, r, zb=.27, scharten={'v': paar(m, 4.6, .5, d=.11), 'r': paar(m, 4.6, .5, d=.11), 'h': paar(m, 4.6, .5, d=.11)})
        K = zaehne(m, r0, ['vorn', 'hinten']); hl, hr = A(-4.15, 5.35, -.55), A(4.15, 5.55, -.55)
        for p in (hl, hr): pfahl(m, p[0], p[2], 2.4, p[1]+.12, r, .10)
        for p in (A(-2.75, 4.35, 3.25), A(2.9, 4.30, 3.05)): pfahl(m, p[0], p[2], 2.4, p[1]+.10, r, .08)
        segel(m, (hl+A(.16, 0, .05), hr+A(-.16, 0, .05), A(2.78, 4.28, 2.95), A(-2.63, 4.33, 3.15)), 1.05, r); return fertig(m), s
    K = zaehne(m, r0, ['vorn', 'mitte', 'hinten']); banner(m, -1.78, 4.24, 5.17, r0, l=3.15)
    turm(m, -3.65, 3.65, -4.55, -.65, 2.4, 4.35, r, scharten={'v': paar(m, 3.35, .12, .88, d=.03), 'h': paar(m, 3.35, .12, .88, d=.03), 'l': paar(m, 3.35, .3, .75, d=.05), 'r': paar(m, 3.35, .3, .75, d=.05)})
    for q in (-1, 1): a, b = sorted((q*.62, q*2.15)); turm(m, a, b, -2.2, .02, 2.4, 5.45, r, zb=.29, seiten='vlr', scharten={'v': paar(m, 4.55, .5, d=.11), 'l' if q < 0 else 'r': paar(m, 4.75, .55, d=.08)}); a, b = sorted((q*1.75, q*2.75)); turm(m, a, b, -3.4, -1.55, 3.9, 6.0, r, zb=.29, scharten={'v': [(.75 if q > 0 else .25, 5.2)], 'l' if q < 0 else 'r': paar(m, 5.2, .5, d=.09)})
    turm(m, -1.95, 1.95, -4.0, -1.2, 3.9, 6.45, r, zb=.30, scharten={'h': paar(m, 5.4, .16, .84, d=.03), 'l': [(.25, 5.6)], 'r': [(.75, 5.6)]}); turm(m, -.85, .85, -5.25, -3.6, 0, 5.55, r, zb=.29, scharten={'h': [(.3, 4.5), (.5, 4.5), (.7, 4.5)], 'l': [(.5, 4.5)], 'r': [(.5, 4.5)]})
    turm(m, -1.45, 1.45, -3.55, -1.55, 6.0, 7.95, r, zb=.28, scharten={'v': [(.10, 7.05), (.90, 7.05)], 'h': paar(m, 7.0, .3, .7, d=.05), 'l': paar(m, 7.0, .5, d=.09), 'r': paar(m, 7.0, .5, d=.09)}); turm(m, -.72, .72, -2.2, -.72, 4.2, 7.4, r, zb=.27, scharten={'v': paar(m, 6.25, .5, d=.10), 'l': [(.6, 6.4)], 'r': [(.4, 6.4)]})
    turm(m, -.98, .98, -3.35, -1.65, 7.5, 10.15, r, zb=.27, bruest=.46, scharten={k: [(.28, 8.9), (.5, 8.9), (.72, 8.9)] for k in 'vhlr'})
    fahne(m, -.25, -2.4, 9.6, 13.35, r, l=4.5, h=2.0)
    hl, hr = K['mitte', -1](np.array(.70)), K['mitte', 1](np.array(.70)); e = lambda q: A(q*.42, 0, .22); m.gruppe = 'seil'
    for p, q in ((hl, 1), (hr, -1)): kk = K['mitte', -q]; m.rohr(lambda t, kk=kk: kk(.685+.03*np.asarray(t)), lambda v: ZAEHNE['mitte'][3]*ZR(.70)+.035+.015*np.sin(v*25), 14, 5, 'seil'); tau(m, p+e(q)*.85, p+e(q)*1.25, r, 0, .035)
    vl, vr = A(-3.15, 4.42, 3.05), A(3.3, 4.36, 2.75)
    for p in (vl, vr): pfahl(m, p[0], p[2], 2.4, p[1]+.12, r, .09)
    segel(m, (hl+e(1)*1.25, hr+e(-1)*1.25, vr+A(-.1, -.05, -.08), vl+A(.1, -.05, -.08)), 1.25, r); return fertig(m), s
if __name__ == '__main__':
    for st in (1, 2, 3): m, _ = bau(st); d = m.spiel(); print(st, [len(i) for i in d['I']], len(d['P']), np.ptp(d['P'], 0).round(2))
