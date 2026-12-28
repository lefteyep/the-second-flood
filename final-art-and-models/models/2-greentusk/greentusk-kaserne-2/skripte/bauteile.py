"""Bauteile fuer Mauern, Balken, Schieferdaecher und Stahlfedern. Masse in Metern, x rechts, y oben, z vorn (Tor)."""
import numpy as np
from netz import *
from tex import INSEL, ROWS
pi = np.pi; up = A(0, 1, 0); BM = INSEL['mauer'][4]; HM = BM*INSEL['mauer'][3]/INSEL['mauer'][2]; REIHE = np.r_[0, np.cumsum(ROWS)]*HM/sum(ROWS)
AN = .03                        # Anzug: die Waende stehen unten weiter aus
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
def paar(m, y, *mitten, d=.055): return [(c+s*d, y) for c in mitten for s in (-1, 1)]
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
    for d, au, tn in ((0., up, 1.), (.02, -up, .62)): m.fl(lambda u, v, d=d: F(u, v*z(u), d), nu, nv, insel, lambda u, v: (.004+.992*u, .50+.495*v*z(u)), aussen=au, ton=tn*ton, minu=11, minv=5)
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

# ---------- Holz ----------
def balken(m, p, q, w=.10, h=.10, oben=None, r=None, ton=1., klein=False, insel='holz', wack=.012):
    """Balken von p nach q mit gebrochenen Kanten; w, h = halbe Breite und Hoehe; Fasern laufen laengs"""
    r = r or np.random.default_rng(int(abs(np.sum(p)*977+np.sum(q)*331)*100) % (1 << 30)); p, q = A(*p), A(*q); d = q-p; L = np.linalg.norm(d); d = d/L; o = A(*(oben if oben is not None else (up if abs(d[1]) < .9 else A(0, 0, 1)))); s = nrm(np.cross(o, d)); o = np.cross(d, s); LH = INSEL[insel][4]*INSEL[insel][3]/INSEL[insel][2]; K = max(1, int(np.ceil(L/LH-.15))); f = min(.022, .3*min(w, h)); off = int(r.integers(0, 2)); tn = ton*r.uniform(.86, 1.12); W = r.normal(0, wack, (4, 2, 2)); bieg = r.normal(0, .012, 2)
    def ecke(i, t, fa, fb): sx, sy = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i]; e = W[i, 0]*(1-t)[..., None]+W[i, 1]*t[..., None]; b = 4*t*(1-t); return p+(t*L)[..., None]*d+(sx*(w-fa)+e[..., 0]+bieg[0]*b)[..., None]*s+(sy*(h-fb)+e[..., 1]+bieg[1]*b)[..., None]*o
    wo = lambda v: .002+.996*np.abs((v*K*(min(1., L/LH) if K == 1 else 1.)+off) % 2-1); aus = (-o, s, o, -s)
    for i in range(4):
        j = (i+1) % 4; hor = i % 2 == 0; br = min(.94, 2*(w if hor else h)/INSEL[insel][4]); ox = r.uniform(.02, .98-br); F = (f, 0.) if hor else (0., f)
        m.fl(lambda u, v, i=i, j=j, F=F: ecke(i, v, *F)*(1-u)[..., None]+ecke(j, v, *F)*u[..., None], 2, K+1, insel, lambda u, v, ox=ox, br=br: (ox+br*u, wo(v)), aussen=aus[i], ton=tn, klein=klein, minv=K+1)
        G = (0., f) if hor else (f, 0.); m.fl(lambda u, v, j=j, F=F, G=G: ecke(j, v, *F)*(1-u)[..., None]+ecke(j, v, *G)*u[..., None], 2, K+1, insel, lambda u, v, ox=ox: (ox+.03*u, wo(v)), aussen=aus[i]+aus[j], ton=tn*1.28, klein=True, minv=K+1, st=(0,))
    for t, n in ((0., -d), (1., d)): m.fl(lambda u, v, t=t: (ecke(0, 0*u+t, 0, 0)*(1-u)[..., None]+ecke(1, 0*u+t, 0, 0)*u[..., None])*(1-v)[..., None]+(ecke(3, 0*u+t, 0, 0)*(1-u)[..., None]+ecke(2, 0*u+t, 0, 0)*u[..., None])*v[..., None], 2, 2, insel, lambda u, v: (.3+.2*u, .3+.06*v), aussen=n, ton=tn*.8, klein=True)
def tafel(m, ecken, insel, aussen, ton=1., nu=2, nv=2, wo=None, klein=False):
    """ebene Flaeche aus vier Ecken (unten links, unten rechts, oben rechts, oben links)"""
    E = [A(*e) for e in ecken]; b0 = INSEL[insel][4]; h0 = b0*INSEL[insel][3]/INSEL[insel][2]; w = min(.97, np.linalg.norm(E[1]-E[0])/b0); h = min(.97, max(np.linalg.norm(E[3]-E[0]), np.linalg.norm(E[2]-E[1]))/h0); r = np.random.default_rng(int(abs(E[0].sum()*131+E[2].sum()*57)*100) % (1 << 30)); ox, oy = (r.uniform(.01, .99-w), r.uniform(.01, .99-h)) if wo is None else wo[:2]; w, h = (w, h) if wo is None else wo[2:]
    m.fl(lambda u, v: ((1-u)*(1-v))[..., None]*E[0]+(u*(1-v))[..., None]*E[1]+(u*v)[..., None]*E[2]+((1-u)*v)[..., None]*E[3], nu, nv, insel, lambda u, v: (ox+w*u, oy+h*(1-v)), aussen=aussen, ton=ton, klein=klein)
def fachwerk(m, p, q, n, y0, y1, r, felder=4, fenster=(), oben=None, streben=True, w=.095, mitte=True):
    """Balkenwand mit Lehmfeldern. p, q = (x, z); oben(s) = Oberkante, fenster = Felder mit Bleiglas"""
    P, Q = A(p[0], 0, p[1]), A(q[0], 0, q[1]); L = np.linalg.norm(Q-P); t = (Q-P)/L; n = A(*n); S = np.linspace(0, L, felder+1); S[1:-1] += r.normal(0, .05, felder-1); ob = (lambda s: y1) if oben is None else (lambda s: float(oben(np.array(float(s))))); at = lambda s, y, d=0.: P+t*s+up*y+n*d
    for i in range(felder):
        a, b = S[i], S[i+1]; ya, yb = ob(a), ob(b); m.gruppe = 'putz'; tafel(m, [at(a, y0), at(b, y0), at(b, yb), at(a, ya)], 'putz', n, r.uniform(.88, 1.08)); m.gruppe = 'balken'; ym = y0+(min(ya, yb)-y0)*.47
        if i in fenster:
            hw = min(.36, (b-a)/2-.16); c = (a+b)/2; yu, yo = ym-.02, min(ya, yb)-.16; m.gruppe = 'fenster'; tafel(m, [at(c-hw, yu, .02), at(c+hw, yu, .02), at(c+hw, yo, .02), at(c-hw, yo, .02)], 'fenster', n, wo=(.02, .02, .96, .96)); m.gruppe = 'balken'
            for s_ in (-1, 1): balken(m, at(c+s_*(hw+.04), yu-.06, .04), at(c+s_*(hw+.04), yo+.05, .04), .045, .06, n, r, klein=True)
            balken(m, at(c-hw-.12, yu-.05, .06), at(c+hw+.12, yu-.05, .06), .08, .045, up, r, 1.1); balken(m, at(c, yu, .04), at(c, yo, .04), .025, .035, n, r, klein=True)
        elif streben and b-a > .5:
            k = (i+int(streben)) % 2; u0, u1 = (a+.06, b-.06) if k else (b-.06, a+.06); hh = min(ya, yb)-.1; balken(m, at(u0, y0+.1, .02), at(u1, hh if not mitte else ym+.55*(hh-ym), .02), w*.72, .05, n, r, .95)
        if mitte: balken(m, at(a, ym, .025), at(b, ym, .025), .055, w*.75, up, r)
    for s in S: balken(m, at(s, y0-.02, .03), at(s, ob(s)+.02, .03), w, .075, n, r)
    balken(m, at(-.08, y0+.02, .05), at(L+.08, y0+.02, .05), .09, w*1.15, up, r, 1.05)
    if oben is None: balken(m, at(-.10, y1-.05, .05), at(L+.10, y1-.05, .05), .09, w, up, r, 1.05)
# ---------- Dach ----------
def dachflaeche(m, S, La, Lb, r, reihe=.40, ton=1., a0=0., a1=1., dick=.035, rueck=None, insel='schindel'):
    """S(a, b): a vom First zur Traufe, b von vorn nach hinten. Reihen als echte Stufen, die untere Kante jeder Platte steht etwas ab"""
    m.gruppe = 'dach'; n = max(3, int(round((a1-a0)*La/reihe))); K = np.linspace(a0, a1, n+1); BB = INSEL[insel][4]; e = 1e-3
    def nm(a, b): v = np.cross(S(a+e, b)-S(a-e, b), S(a, b+e)-S(a, b-e)); v = nrm(v); return v*np.where(v[..., 1:2] < 0, -1, 1)
    for i in range(n):
        st = r.uniform(0, BB); b = 0.; ph = r.uniform(0, 6, 3); zeile = int(r.integers(0, 8)); tn = ton*r.uniform(.90, 1.08)
        while b < 1-1e-4:
            u0 = (st+b*Lb) % BB; b2 = min(1., b+(BB-u0)/Lb); sp = lambda B: .020*np.sin(B*Lb*9.3+ph[0])+.018*np.sin(B*Lb*21+ph[1])
            def f(u, v, b=b, b2=b2, i=i): B = b+(b2-b)*u; aa = K[i]+(K[i+1]-K[i])*v*1.12+(sp(B)*v)/La; return S(aa, B)+nm(aa, B)*(.012+dick*v+.010*np.sin(B*Lb*13+ph[2])*v)[..., None]
            g = lambda u, v, f=f: f(u, 0*v+1.)-nm(0*u+K[i+1], b+(b2-b)*u)*((dick+.01)*v)[..., None]
            nu = max(2, int((b2-b)*Lb/.42)+1); wo = lambda u, v, b=b, b2=b2, u0=u0, z=zeile: ((u0+(b2-b)*Lb*u)/BB, (z+.04+.92*v)/8); m.fl(f, nu, 2, insel, wo, aussen=nm(np.array(.5), np.array(.5)), ton=tn); d_ = S(np.array(1.), np.array(.5))-S(np.array(.9), np.array(.5)); m.fl(g, nu, 2, insel, lambda u, v, wo=wo: (wo(u, v)[0], (zeile+.9)/8+0*u), aussen=d_, ton=tn*.8, klein=True); b = b2
    if rueck: m.gruppe = 'dachunter'; m.fl(lambda u, v: S(a0+(a1-a0)*v, u)-nm(a0+(a1-a0)*v, u)*.05, 7, 5, 'bretter', lambda u, v: (.02+.96*v, .02+.96*u), aussen=-nm(np.array(.5), np.array(.5)), ton=.6)
# ---------- Stahlfedern ----------
def feder(m, C, N, r, W, L, insel='feder', h=(.02, .06), kruemm=0., nv=11, rueck=False, ton=1., rolle=None, kerben=True, spitz=1.9, wurzel=.6):
    """eine Feder: C(t) Mittellinie von der Wurzel zur Spitze, N(t) Flaechennormale; W Breite. Kiel erhoeht, Seiten fallen ab"""
    rolle = r.normal(0, .05) if rolle is None else rolle; ker = [(r.uniform(.35, .88), r.uniform(.10, .30), r.choice([-1, 1])) for _ in range(2)] if kerben else []; e = 2e-3; tn = ton*r.uniform(.84, 1.16); LH = INSEL[insel][4]*INSEL[insel][3]/INSEL[insel][2]; k = min(.99, L/LH); w0 = min(1., W/INSEL[insel][4]); schief = r.normal(0, .06)
    def br(t, x):
        w = np.minimum(1., wurzel+t*2.4*(1-wurzel)/.55)*(1-np.clip((t-.52)/.48, 0, 1)**spitz)
        for t0, tief, sg in ker: w = w*(1-tief*(x*sg > 0)*np.clip(1-np.abs(t-t0)/.07, 0, 1)*np.abs(x))
        return np.maximum(w, .012)
    def f(u, v, d=0.):
        t = v; T = nrm(C(np.minimum(t+e, 1.))-C(np.maximum(t-e, 0.))); n = N(t); s = nrm(np.cross(n, T)); x = 2*u-1; w = br(t, x)*W/2; q = C(t)+s*((x+schief*t*t)*w)[..., None]; return q+n*(h[0]+(h[1]-h[0])*t+kruemm*np.clip(t-.35, 0, 1)**2+W*.13*(1-np.abs(x)**1.35)*np.minimum(1, br(t, x)*1.3)+rolle*x*w-d)[..., None]
    uv = lambda u, v: (.5+(u-.5)*w0*(.12+.88*br(v, 2*u-1)), .005+k*(1-v)*.99); m.gruppe = 'feder'; mid = N(np.array(.5)); m.fl(f, 5, nv, insel, uv, aussen=mid, ton=tn, minu=3, minv=5)
    if rueck: m.fl(lambda u, v: f(u, v, .018), 3, nv, insel, uv, aussen=-mid, ton=tn*.62, minu=3, minv=5)
def aufdach(S, a0, b0, a1, b1, bogen=0.):
    """Mittellinie und Normale einer Feder auf der Dachflaeche S"""
    e = 1e-3; ab = lambda t: (a0+(a1-a0)*t, b0+(b1-b0)*t+bogen*t*t); C = lambda t: S(*ab(np.asarray(t, float)))
    def N(t): a, b = ab(np.asarray(t, float)); a = np.minimum(a, 1.); b = np.minimum(b, 1.); v = nrm(np.cross(S(a+e, b)-S(a-e, b), S(a, b+e)-S(a, b-e))); return v*np.where(v[..., 1:2] < 0, -1, 1)
    return C, N
def firstleiste(m, P, r, w=.23, h=.10, ton=1.05):
    m.gruppe = 'first'; P = [np.asarray(p, float)+up*.07 for p in P]; balken(m, P[0], P[1], w, h, up, r, ton, insel='leiste', wack=.012)
# ---------- Rundes ----------
def rundmauer(m, c, r1, y0, y1, r, a0=0., a1=2*pi, an=.06, ton=1., oben=None):
    """runde Mauer; Halbmesser oben r1"""
    m.gruppe = 'mauer'; U = r1*(a1-a0); a = 0.; st = r.uniform(0, BM); yo = 0. if y1-y0 > 3 else REIHE[int(r.integers(0, 3))]; yo = min(yo, max(0, HM-(y1-y0)-.01))
    while a < U-1e-3:
        u0 = (st+a) % BM; b = min(U, a+BM-u0)
        def f(u, v, a=a, b=b): w = a0+(a+(b-a)*u)/r1; top = y1 if oben is None else np.minimum(y1, oben(w)); y = y0+(top-y0)*v; q = r1+(y1-y)*an; return np.stack([c[0]+q*np.sin(w), y, c[1]+q*np.cos(w)], -1)
        m.fl(f, max(3, int((b-a)/(.40 if oben is None else .16))+1), 2+int((y1-y0)/1.1), 'mauer', lambda u, v, u0=u0, a=a, b=b, f=f: ((u0+(b-a)*u)/BM, 1-(yo+f(u, v)[..., 1]-y0)/HM), innen=lambda u, v: np.stack([c[0]+0*u, y0+(y1-y0)*v, c[1]+0*u], -1), ton=ton); a = b
def kranz(m, c, rad, y, n, h, r, a0=0., a1=2*pi, ton=1., luecken=(), auswahl=None):
    """Ring aus einzelnen Quadern; h = halbe Masse (laengs aus der Teilung, Hoehe, Tiefe)"""
    for i in range(n):
        w = a0+(a1-a0)*(i+.5)/n
        if i in luecken: continue
        X = np.stack([A(np.cos(w), 0, -np.sin(w)), up, A(np.sin(w), 0, np.cos(w))]); block(m, (c[0]+rad*np.sin(w), y+r.normal(0, .008), c[1]+rad*np.cos(w)), X, ((a1-a0)/n*rad/2*1.02-.005, h[0], h[1]), r, ton*r.uniform(.90, 1.10), .035, .012, bruch=.06)
def fass(m, x, z, r, h=.86, R=.30, y=0., liegend=None):
    K = (lambda t: A(x, y, z)+np.asarray(t)[..., None]*up*h) if liegend is None else (lambda t: A(x, y+R, z)+(np.asarray(t)[..., None]-.5)*A(np.cos(liegend), 0, np.sin(liegend))*h); m.gruppe = 'geraet'
    m.rohr(K, lambda v: R*(.80+.20*np.sin(np.clip(v, 0, 1)*pi)**.8), 14, 6, 'holz', ton=1.05)
    m.rohr(lambda t: K(1.)-up*.03*(liegend is None)+np.asarray(t)[..., None]*up*.004, lambda v: R*.78*(1-.98*np.asarray(v)), 14, 1, 'holz', ton=.8, klein=True)
    for q in (.14, .32, .68, .86): m.rohr(lambda t, q=q: K(q+(np.asarray(t)-.5)*.075), lambda v, q=q: R*(.80+.20*np.sin(q*pi)**.8)+.014+0*v, 14, 1, 'eisen', klein=True)
def rohrstueck(m, p, q, R, seiten, insel, r, ton=1., ringe=2, klein=False): p, q = A(*p), A(*q); m.rohr(lambda t: p+np.asarray(t)[..., None]*(q-p), R if callable(R) else (lambda v: R+0*v), seiten, ringe, insel, ton=ton, klein=klein)
def erdsaum(m, P, r, breit=.9, hoch=.12, steine=46):
    """festgetretener Boden und Kies rund um den Bau"""
    m.gruppe = 'erde'; P = np.array(P+[P[0]], float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = l[-1]; ph = r.uniform(0, 6, 6); pos = lambda s: np.stack([np.interp(s, l, P[:, 0]), np.interp(s, l, P[:, 1])], -1); mitte = P[:-1].mean(0); n_ = max(4, int(round(L/4.6)))
    welle = lambda s: .5*np.sin(2*pi*7*s/L+ph[0])+.35*np.sin(2*pi*17*s/L+ph[1])+.25*np.sin(2*pi*31*s/L+ph[2])
    for i in range(n_):
        def f(u, v, i=i): s = (i+u)/n_*L; p = pos(s); d = nrm((pos((s+.5) % L)+pos((s-.5) % L))/2-mitte); b = breit*(1+.45*welle(s)); q = p+d*((v*1.45-.45)*b)[..., None]; y = hoch*(1+.5*np.sin(2*pi*5*s/L+ph[3]))*(1-v)**1.5-.05*v; return np.stack([q[..., 0], y, q[..., 1]], -1)
        m.fl(f, 21, 5, 'erde', lambda u, v: (.01+.98*u, .01+.3*v+.33*(i % 3)), aussen=up, minu=9, minv=3)
    for k in range(steine): s = r.uniform(0, L); p = pos(s); d = nrm(p-mitte); g = r.uniform(.05, .17); q = p+d*r.uniform(.05, breit*.9); w = r.uniform(0, 3); X = np.stack([A(np.cos(w), .1, np.sin(w)), A(-.1, 1, .05), A(-np.sin(w), 0, np.cos(w))]); block(m, (q[0], g*.45, q[1]), X, (g, g*.6, g*.75), r, r.uniform(.8, 1.1), .06, .03, klein=True)
# ---------- Truemmer ----------
def drehe(achse, w):
    a = nrm(A(*achse)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(w)*K+(1-np.cos(w))*K@K
def brocken(m, r, x, z, g, y=0., ton=1., flach=1.):
    R = drehe((r.normal(), .4, r.normal()), r.uniform(-.45, .45))@drehe((0, 1, 0), r.uniform(0, 3)); m.gruppe = 'schutt'
    block(m, (x, y+g*.30, z), R.T, (g*r.uniform(.42, .70), g*r.uniform(.26, .40)*flach, g*r.uniform(.32, .52)), r, ton*r.uniform(.85, 1.08), .035, .03, bruch=.35, boden=True)
def bruchwand(m, p, q, n, H, r, dick=.62, y0=0., ton=.92, scharten=()):
    """Mauer mit Dicke und zackiger Bruchkante: aussen Quader, innen rau, oben Steine, die noch haften; H(s) = Hoehe"""
    P, Q = A(p[0], 0, p[1]), A(q[0], 0, q[1]); L = np.linalg.norm(Q-P); t = (Q-P)/L; ph = r.uniform(0, 6, 3)
    def stufe(s): s = np.asarray(s, float); g = np.floor(s/.36+.4*np.sin(ph[0])); return np.maximum(.25, H(s)+.17*np.sin(g*2.4+ph[1])+.10*np.sin(g*5.1+ph[2])+.03*np.sin(s*19+ph[0]))
    ymax = 3.9; m.gruppe = 'mauer'; an = AN; wandstueck(m, p, q, n, y0, ymax, r, r.uniform(0, BM-L) if L < BM else 0., ton, an, oben=stufe, zieh=(1, 1))
    aus = lambda s, y: ((ymax-y)*an)[..., None]*n; hi = lambda s: stufe(s)-.16-.10*np.sin(s*7+ph[1])
    teile = [(a, min(L, a+BM)) for a in np.arange(0, L-1e-3, BM)]      # gleiche Teilung wie die Aussenseite, sonst klaffen Luecken
    for a, b in teile:
        nu = max(3, int((b-a)/.16)); f = lambda u, v, a=a, b=b: (lambda s: P+s[..., None]*t-n*dick+(y0+(hi(s)-y0)*v)[..., None]*up)(a+(b-a)*u); m.fl(f, nu, 3, 'rest', lambda u, v: (.02+.96*u, .02+.96*v), aussen=-n, ton=ton*.72)
        g = lambda u, v, a=a, b=b: (lambda s, y: P+s[..., None]*t+aus(s, y)*(1-v)[..., None]-n*(dick*v)[..., None]+(y-.04*v*(1-v)*np.sin(s*17+ph[2]))[..., None]*up)(a+(b-a)*u, stufe(a+(b-a)*u)*(1-v)+hi(a+(b-a)*u)*v); m.fl(g, nu, 4, 'rest', lambda u, v: (.02+.96*u, .3+.35*v), aussen=up, ton=ton*1.02)
    for e, s in ((-t, 0.), (t, L)):
        f = lambda u, v, e=e, s=s: (lambda y: P+s*t+e*((ymax-y)*an-.014)[..., None]+(n*((ymax-y)*an)[..., None])*(1-u)[..., None]-n*(dick*u)[..., None]+y[..., None]*up)(y0+(np.minimum(stufe(u*0+s), hi(u*0+s)+.02)-y0)*v); m.fl(f, 3, 3, 'mauer', lambda u, v: (.2+.12*u, 1-(y0+(stufe(np.array(s))-y0)*v)/HM), aussen=e, ton=ton*.9)
    s = r.uniform(.1, 1.1)
    while s < L-.15:                               # Steine, die auf der Bruchkante sitzen
        h = float(stufe(np.array(s))); dr = r.normal(0, .55); t_ = t*np.cos(dr)+n*np.sin(dr); X = np.stack([t_, nrm(up+t*r.normal(0, .22)), np.cross(t_, up)]); w = r.uniform(.12, .34); hh = r.uniform(.07, .15); m.gruppe = 'bruch'; block(m, P+s*t-n*r.uniform(.05, dick*.7)+up*(h+hh*.2)+n*((ymax-h)*an*.6), drehe((0, 1, 0), r.normal(0, .16)).T@X if 0 else X, (w, hh, r.uniform(.20, .30)), r, r.uniform(.60, .85), .05, .06, bruch=.3); s += w*2*r.uniform(1.0, 5.)
    for u, y in scharten:
        if y+.45 < float(stufe(np.array(u*L))): scharte(m, P+t*L*u+n*((ymax-y)*an+.004)+up*y, t, n, r)
