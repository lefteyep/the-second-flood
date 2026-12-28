"""Kaserne der Greentusk: kauernde Schmiede mit Buckel aus ueberlappenden Schlackenplatten, Dornenmaehne, Amboss ueber dem Tor. Masse in Metern, x rechts, y oben, z vorn (Tor)."""
import sys
from bauteile import *
V, HI, LI, RE = A(0, 0, 1), A(0, 0, -1), A(-1, 0, 0), A(1, 0, 0)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
# ---------- Schale, Platten, Dornen ----------
def nahe(S):
    e = 2e-3
    def N(a, b): v = nrm(np.cross(S(a+e, b)-S(a-e, b), S(a, b+e)-S(a, b-e))); return v
    return N
def buckel(cx, z0, z1, w, h, y0, runder=.80):
    """liegender Buckel: a = -1 linker Fuss, 0 First, 1 rechter Fuss; b = 0 vorn, 1 hinten; w(b) halbe Breite, h(b) Hoehe ueber y0(b)"""
    def S(a, b):
        a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); t = np.clip(a, -1.12, 1.12)*pi/2; b = np.asarray(b); s_, c_ = np.sin(t), np.cos(t)
        return np.stack([cx(b)+w(b)*np.sign(s_)*np.abs(s_)**runder, y0(b)+h(b)*np.sign(c_)*np.abs(c_)**.92, z0+(z1-z0)*b], -1)
    return S
def turmschale(K, R):
    """stehende, geneigte Schale: a = Winkel/pi (-1..1, 0 = vorn), b = 0 unten, 1 oben; K(b) Mitte, R(b) = (x, z)"""
    def S(a, b):
        a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); r_ = R(b); w = a*pi; k = K(b); s_, c_ = np.sin(w), np.cos(w); e = .78
        return k+np.stack([r_[0]*np.sign(s_)*np.abs(s_)**e, 0*b, r_[1]*np.sign(c_)*np.abs(c_)**e], -1)
    return S
def tropfkante(r, n=3, tief=.22):
    """Unterkante: ausgerissen, dazu erstarrte Schlackennasen"""
    c = r.uniform(.06, .94, n); t = tief*r.uniform(.45, 1.25, n); w = r.uniform(.022, .05, n); ph = r.uniform(0, 6, 3)
    return lambda u: .030*np.sin(u*9+ph[0])+.022*np.sin(u*23+ph[1])+np.max([a*np.exp(-np.abs((u-b)/q)**1.6) for a, b, q in zip(t, c, w)], 0)
def platte(m, F, N, r, insel, breite, hoehe, h=(.03, .12), ton=1., nu=19, nv=5, dick=.09, tief=.24, beule=.08, gruppe='platte', nasen=3):
    """eine Platte: F(u, v) Lage (v von oben nach unten, darf ueber 1 gehen), N(u, v) Normale"""
    m.gruppe = gruppe; k = tropfkante(r, nasen, tief/hoehe); ph = r.uniform(0, 6, 4); hoch = r.uniform(.7, 1.3); eck = r.uniform(-.09, .09, 2); tn = ton*r.uniform(.66, 1.32); w = min(.98, breite/INSEL[insel][4]); hh = min(.98, (hoehe+tief)/INSEL[insel][4]); ox = r.uniform(.01, .99-w) if insel != 'platte3' else (1-w)/2; dreh = r.random() < .5; kipp = r.normal(0, .12)
    V_ = lambda u, v: v*(1+k(u)+eck[0]*(1-u)+eck[1]*u)
    H = lambda u, v: h[0]+(h[1]-h[0])*hoch*np.minimum(v, 1.2)+beule*np.sin(u*4.3+ph[0])*np.sin(v*3.1+ph[1])+.02*np.sin(u*11+ph[2])*v+kipp*(u-.5)
    def f(u, v, d=0.): vv = V_(u, v); return F(u, vv)+N(u, vv)*(H(u, vv)-d)[..., None]
    uv = lambda u, v: (ox+w*(1-u if dreh else u), .992-hh*(1-np.asarray(v))); mi = N(np.array(.5), np.array(.5)); m.fl(f, nu, nv, insel, uv, aussen=mi, ton=tn, minu=7, minv=3)
    un = nrm(F(np.array(.5), np.array(1.))-F(np.array(.5), np.array(.8))); s_ = nrm(F(np.array(1.), np.array(.5))-F(np.array(0.), np.array(.5)))
    m.fl(lambda u, v: f(u, 0*v+1., dick*v), nu, 2, insel, lambda u, v: (uv(u, 0*v+1.)[0], .97+.02*v), aussen=un, ton=tn*.75, klein=True, minu=7)
    for q in (0., 1.): m.fl(lambda u, v, q=q: f(0*u+q, u, (dick+.02)*v), nv, 2, insel, lambda u, v: (.02+.02*v, uv(0*u, u)[1]), aussen=s_*(1 if q else -1), ton=tn*.8, klein=True)
def schuppen(m, S, reihen, r, b0=0., b1=1., seiten=(-1, 1), loch=.16, breit=(1.3, 2.7), ton=1., La=None, Lb=None, frei=None, a0=1.02, a1=.03, h=(.05, .30)):
    """Plattenreihen vom Fuss zum First, die obere liegt ueber der unteren"""
    N_ = nahe(S); 
    for q in seiten:
        K = np.linspace(a0, a1, reihen+1); mi = S(np.array(q*.5), np.array(.5)); innen = (S(np.array(-.5), np.array(.5))+S(np.array(.5), np.array(.5)))/2; sg = 1. if (N_(np.array(q*.5), np.array(.5))*(mi-innen)).sum() > 0 else -1.
        for i in range(reihen):
            au, ao = K[i], K[i+1]; L = np.linalg.norm(S(np.array(q*(au+ao)/2), np.array(b1))-S(np.array(q*(au+ao)/2), np.array(b0))); hh = np.linalg.norm(S(np.array(q*au), np.array((b0+b1)/2))-S(np.array(q*ao), np.array((b0+b1)/2))); B = [r.uniform(*breit)]
            while sum(B) < L-.5: B.append(r.uniform(*breit))
            G = np.r_[0, np.cumsum(B)]/sum(B)*(b1-b0)+b0; G[1:-1] += r.normal(0, .012, len(G)-2)
            for j in range(len(B)):
                g0, g1 = G[j]-.025*(b1-b0), G[j+1]+.025*(b1-b0); g0, g1 = max(g0, b0-.01), min(g1, b1+.01)
                if frei is not None and frei(q*(au+ao)/2, (g0+g1)/2): continue
                ins = 'platte3' if r.random() < loch and 0 < i < reihen-1 or (loch > .9) else ('platte1', 'platte2')[int(r.integers(0, 2))]; d = au-ao; o = ao-.30*d+r.normal(0, .03)*d
                F = lambda u, v, g0=g0, g1=g1, o=o, au=au, q=q: S(q*(o+(au+.04-o)*v), g0+(g1-g0)*u); N = lambda u, v, g0=g0, g1=g1, o=o, au=au, q=q, sg=sg: N_(q*(o+(au+.04-o)*np.minimum(v, 1.)), np.clip(g0+(g1-g0)*u, .004, .996))*sg
                platte(m, F, N, r, ins, (g1-g0)/(b1-b0)*L, hh*1.3, h=(h[0]+.015*(j % 2), h[1]+.05*(j % 2)), ton=ton*(.94+.12*i/reihen))
def unterschale(m, S, ton=.55, a=(-1.02, 1.02), nu=17, nv=9):
    m.gruppe = 'schale'; N_ = nahe(S); mitte = S(np.array(0.), np.array(.5))-up*1.2; m.fl(lambda u, v: S(a[0]+(a[1]-a[0])*u, v), nu, nv, 'eisen', lambda u, v: (np.abs((u*4) % 2-1)*.96+.02, np.abs((v*4) % 2-1)*.96+.02), innen=mitte, ton=ton)
def dornen(m, P, r, lang, dick=.10, neig=(0, .55, -.8), streu=.28, seiten=6):
    """Maehne aus Eisendornen an den Punkten P, nach hinten gebogen"""
    m.gruppe = 'dorn'
    for i, p in enumerate(P):
        l = .92*lang(i/max(1, len(P)-1))*r.uniform(.65, 1.25); d = nrm(A(*neig)+r.normal(0, streu, 3)*A(1.9, .5, .6)); w = dick*r.uniform(.75, 1.25)*(.6+.4*l); b = nrm(A(d[0]*.5, -.10, -1.)); K = spl([p-d*.18, p+d*l*.45, p+d*l*.80+b*l*.12, p+d*l*.98+b*l*.34]); m.rohr(K, lambda v, w=w: w*np.interp(v, [0, .12, .5, 1], [1., 1.05, .55, .015]), seiten, 6, 'dorn', off=r.uniform(), ton=r.uniform(.8, 1.25), breit=.9)
def kette(m, p, q, r, durch=.5, l=.40, dick=.052, gruppe='kette', ton=1.):
    """haengende Kette aus einzelnen Gliedern, abwechselnd quer und hochkant"""
    m.gruppe = gruppe; p, q = A(*p), A(*q); C = lambda t: p+(q-p)*np.asarray(t)[..., None]-up*(durch*4*np.asarray(t)*(1-np.asarray(t)))[..., None]; T = np.linspace(0, 1, 200); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C(T), axis=0), axis=1))]; n = max(2, int(round(L[-1]/(l*.70))))
    for i in range(n):
        t = np.interp((i+.5)/n*L[-1], L, T); c = C(np.array(t)); d = nrm(C(np.array(min(1, t+.01)))-C(np.array(max(0, t-.01)))); s = nrm(np.cross(d, up if abs(d[1]) < .95 else V)); o = np.cross(s, d); w = (pi/2 if i % 2 else 0)+r.normal(0, .25); e = s*np.cos(w)+o*np.sin(w)
        def K(t, c=c, d=d, e=e): a = np.asarray(t)*2*pi; co, si = np.cos(a), np.sin(a); return c+(np.sign(co)*np.abs(co)**.75*l/2)[..., None]*d+(np.sign(si)*np.abs(si)**.9*l*.30)[..., None]*e
        m.rohr(K, lambda v: dick+0*v, 5, 9, 'eisen', ton=ton*r.uniform(.8, 1.2))
def spannkette(m, C, r, l=.44, dick=.058, ton=1.05):
    """echte Kette entlang der Kurve C(t), haelt das Tuch nieder und laeuft ueber Risse und Loecher ungebrochen weiter"""
    m.gruppe = 'kette'; T = np.linspace(0, 1, 160); P = C(T); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(3, int(round(L[-1]/(l*.70)))); ip = lambda t: np.stack([np.interp(t, T, P[:, i]) for i in range(3)], -1)
    for i in range(n):
        t = np.interp((i+.5)/n*L[-1], L, T); c = ip(np.array(t)); d = nrm(ip(np.array(min(1, t+.02)))-ip(np.array(max(0, t-.02)))); s = nrm(np.cross(d, up)); o = np.cross(s, d); w = (1.15 if i % 2 else .12)+r.normal(0, .12); e = s*np.cos(w)+o*np.sin(w)
        def K(t, c=c, d=d, e=e): a = np.asarray(t)*2*pi; co, si = np.cos(a), np.sin(a); return c+(np.sign(co)*np.abs(co)**.75*l/2)[..., None]*d+(np.sign(si)*np.abs(si)**.9*l*.30)[..., None]*e
        m.rohr(K, lambda v: dick+0*v, 5, 9, 'eisen', ton=ton*r.uniform(.85, 1.2))
def amboss(m, c, r, gr=1., dreh=0., kipp=0., gruppe='amboss'):
    """grosser Amboss quer: links das Horn, rechts der Absatz, unten Taille und Fuss"""
    m.gruppe = gruppe; ca, sa = np.cos(dreh), np.sin(dreh); ck, sk = np.cos(kipp), np.sin(kipp); X = A(ca*ck, sk, -sa*ck); Z = A(sa, 0, ca); Y = np.cross(Z, X); c = A(*c)
    def koerper(prof, nx=21, nw=17, ton=1.):
        x, ho, hu, t, eck = np.array(prof).T; g = lambda a: (lambda q: np.interp(q, np.linspace(0, 1, len(x)), a)); fx, fo, fu, ft, fe = [g(a) for a in (x, ho, hu, t, eck)]
        def f(u, v):
            w = 2*pi*u; co, si = np.cos(w), np.sin(w); e = fe(v); y = np.sign(si)*np.abs(si)**e; z = np.sign(co)*np.abs(co)**e; yy = np.where(y > 0, y*fo(v), y*fu(v)); wob = .025*np.sin(fx(v)*5+w*2)+.018*np.sin(fx(v)*11-w*3); return c+gr*((fx(v))[..., None]*X+(yy+wob)[..., None]*Y+(z*ft(v)+wob)[..., None]*Z)
        m.fl(f, nw, nx, 'horn', lambda u, v: (.02+.96*(fx(v)-x[0])/(x[-1]-x[0]), np.abs(((u-.125) % 1)*2-1)*.96+.02), innen=lambda u, v: c+gr*fx(v)[..., None]*X, ton=ton*1.45, minu=9, minv=8)
        for q, s_ in ((0., -1), (1., 1)): m.fl(lambda u, v, q=q: f(u, 0*v+q)*(1-v)[..., None]+(c+gr*fx(np.array(q))*X)*v[..., None], nw, 2, 'horn', lambda u, v: (.5+.2*(1-v)*np.cos(2*pi*u), .5+.3*(1-v)*np.sin(2*pi*u)), aussen=X*s_, ton=ton*.8, klein=True)
    koerper([(-2.95, .40, -.36, .03, 1.), (-2.60, .42, -.20, .13, 1.), (-2.05, .42, .06, .27, 1.), (-1.40, .41, .26, .40, .9), (-.98, .39, .36, .50, .7), (-.95, .50, .40, .60, .35), (.2, .50, .42, .62, .30), (1.2, .49, .38, .62, .30), (1.80, .48, .14, .58, .30), (1.86, .40, .08, .50, .4)], 27)
    m.fl(lambda u, v: (lambda w, b: c+gr*((np.sign(np.cos(w))*np.abs(np.cos(w))**.5*np.interp(b, [0, .35, .7, 1], [.70, .42, .62, .95]))[..., None]*X+(.05-.95*b)[..., None]*Y+(np.sign(np.sin(w))*np.abs(np.sin(w))**.5*np.interp(b, [0, .35, .7, 1], [.44, .30, .40, .60]))[..., None]*Z))(2*pi*u, v), 17, 7, 'horn', lambda u, v: (.1+.5*np.abs(u*2-1), .1+.6*v), innen=lambda u, v: c+gr*(.05-.95*v)[..., None]*Y, ton=1.05, minu=9)
    return X, Y, Z
def schlot(m, x, z, y0, y1, r, R=.36, neig=(0, 0), ringe=3):
    """krummer Schornstein aus Eisen mit Baendern, oben offen und verrusst"""
    m.gruppe = 'schlot'; k = r.normal(0, .16, 4); K = spl([A(x, y0, z), A(x+neig[0]*.35+k[0], y0+(y1-y0)*.38, z+neig[1]*.35+k[1]), A(x+neig[0]*.7+k[2], y0+(y1-y0)*.72, z+neig[1]*.7+k[3]), A(x+neig[0], y1, z+neig[1])]); Rv = lambda v: R*np.interp(v, [0, .5, .93, .94, 1], [1.18, .98, .90, 1.10, 1.16])
    m.rohr(K, Rv, 11, 10, 'horn', off=r.uniform(), ton=.82, breit=.45); t = nrm(K(np.array(1.))-K(np.array(.95)))
    m.rohr(lambda q: K(np.array(1.))-t*(np.asarray(q)*.5)[..., None], lambda v: R*(1.02-.98*np.asarray(v)**4), 11, 3, 'dunkel', ton=.9); m.p[-1]['innen'] = None; m.p[-1]['aussen'] = t
    m.rohr(lambda a: K(np.array(1.))-t*(.10*np.asarray(a))[..., None], lambda v: Rv(np.array(1.))+.075+0*v, 11, 1, 'leiste', ton=1.1, klein=True, breit=.9)
    for i in range(ringe): q = (i+.7)/(ringe+.6); m.rohr(lambda a, q=q: K(np.clip(q+(np.asarray(a)-.5)*.055, 0, 1)), lambda v, q=q: Rv(np.array(q))+.05+0*v, 11, 1, 'leiste', ton=.9, klein=True, breit=.9)
def felsblock(m, x, z, y0, y1, b0, b1, r, n=V, t0=None, stufen=3, ton=1., schief=.10, gruppe='pfeiler'):
    """Pfeiler aus wenigen riesigen Basaltbloecken, nach oben schmaler; b = (halbe Breite, halbe Tiefe)"""
    m.gruppe = gruppe; n = A(*n); t = nrm(np.cross(up, n)); H = np.r_[0, np.cumsum(r.uniform(.8, 1.25, stufen))]; H = y0+(y1-y0)*H/H[-1]
    for i in range(stufen):
        q = (i+.5)/stufen; b = [b0[k]+(b1[k]-b0[k])*q for k in (0, 1)]; w = r.normal(0, schief); T = t*np.cos(w)+n*np.sin(w); Nn = np.cross(T, up); X = np.stack([T, up, Nn]); block(m, A(x, (H[i]+H[i+1])/2, z)-n*(b0[1]-b[1])*.8+r.normal(0, .035, 3)*A(1, 0, 1), X, (b[0]*r.uniform(.93, 1.07), (H[i+1]-H[i])/2+.03, b[1]*r.uniform(.93, 1.07)), r, ton*r.uniform(.82, 1.12), .10, .075, bruch=.18)
def basaltwand(m, p, q, n, y0, y1, r, oben=None, an=.20, ton=1., zieh=(1., 1.), kopf=True):
    m.gruppe = 'mauer'; wandstueck(m, p, q, n, y0, y1, r, r.uniform(0, BM), ton, an=an, oben=oben, zieh=zieh)
    if kopf:                       # unregelmaessige Deckbloecke
        P, Q = A(p[0], 0, p[1]), A(q[0], 0, q[1]); L = np.linalg.norm(Q-P); t = (Q-P)/L; a = 0.; m.gruppe = 'deckstein'
        while a < L-.2:
            b = min(L, a+r.uniform(.6, 1.3)); b = L if L-b < .4 else b; w = r.normal(0, .05); T = t*np.cos(w)+up*np.sin(w); yy = y1 if oben is None else float(oben(np.array((a+b)/2))); block(m, P+t*(a+b)/2+up*(yy+r.uniform(-.04, .08))-A(*n)*.16, np.stack([T, np.cross(A(*n), T), A(*n)]), ((b-a)/2+.02, r.uniform(.16, .27), r.uniform(.30, .38)), r, ton*r.uniform(.8, 1.1), .06, .05, bruch=.2); a = b
def brockenhaufen(m, x, z, R, hoch, r, n=22, insel='stein', g=(.10, .28), ton=.8):
    m.gruppe = 'haufen'; m.dreher((x, -.02, z), [(R, 0), (R*.72, hoch*.42), (R*.38, hoch*.82), (.02, hoch)], 11, 'kohle', .85)
    for i in range(n):
        q = R*np.sqrt(r.uniform(0, 1.15)); w = r.uniform(0, 2*pi); y = max(0, hoch*(1-q/R)*.95); s = r.uniform(*g)*(1.15-.4*q/R); Q = np.linalg.qr(r.normal(size=(3, 3)))[0]; block(m, A(x+q*np.sin(w), y, z+q*np.cos(w)), Q, (s, s*r.uniform(.5, .9), s*r.uniform(.6, 1.)), r, ton*r.uniform(.6, 1.05), .04, .05, insel=insel, boden=True, klein=s < .16)
def satteltuch(m, S, b0, b1, a1, r, ab=.30, ton=1.12, nu=45, nv=21, insel='segel', seiten=(-1, 1)):
    """grosses rotes Tuch quer ueber den Buckel, unten zerfetzt, von einer echten Kette niedergehalten"""
    N_ = nahe(S); m.gruppe = 'tuch'; ph = r.uniform(0, 6, 4)
    for q in seiten:
        zz = zausel(r, 61, .20, 5); ka = zausel(r, 41, .10, 3); kb = zausel(r, 41, .10, 3); C0 = r.uniform(.08, .92, 3); G0 = r.uniform(.15, .36, 3); zy = zz; zz = lambda u, zy=zy, C0=C0, G0=G0: np.clip(zy(u)-sum(g*np.exp(-((u-c)/.028)**2) for c, g in zip(C0, G0)), .3, 1); L = np.linalg.norm(S(np.array(0.), np.array(b1))-S(np.array(0.), np.array(b0))); br = min(.995, L/INSEL[insel][4])
        def F(u, v, d=0., q=q, zz=zz, ka=ka, kb=kb):
            w = v*zz(u); u = .5+(u-.5)*np.where(u < .5, ka(w), kb(w)); a = q*a1*(w*(1+.05*np.sin(u*7+ph[0]))); b = b0+(b1-b0)*(u+.035*np.sin(w*5+ph[1])*(u-.5)*2); bb = np.clip(b, .004, .996); n = N_(np.where(np.abs(a) < 1e-3, q*1e-3, a), bb); n = n*np.where(n[..., 1:2] < 0, -1, 1); fa = .060*np.sin(u*25+ph[2]+3*w)*(.3+w)+.12*np.sin(u*11+ph[3]-2*w)*(.25+w)+.07*np.sin(w*13+u*5)+.03*np.sin(u*17-w*19+ph[0]); return S(a, b)+n*(ab+fa-d)[..., None]
        for d, s_, tn in ((0., 1, 1.), (.03, -1, .55)): m.fl(lambda u, v, d=d, F=F: F(u, v, d), nu, nv, insel, lambda u, v, zz=zz: (.003+br*u, .004+.99*v*zz(u)), aussen=(q*.6*A(1, 0, 0)+up*.8)*s_, ton=ton*tn, minu=11, minv=6)
        def C(t, q=q): t = np.asarray(t); b = np.clip(b0-.035+(b1-b0+.07)*t, .004, .996); a = q*a1*(.60+.035*np.sin(t*5+ph[1])); n = N_(a, b); n = n*np.where(n[..., 1:2] < 0, -1, 1); return S(a, b)+n*(ab*np.clip(np.minimum(t, 1-t)/.10, 0, 1)**.6+.17)[..., None]
        spannkette(m, C, np.random.default_rng(int(b0*1000)+(q > 0)))
def fahne(m, x, y, z, r, L=3.4, H=.8, dreh=.25, ton=1.1, mast=2.2):
    """Kriegsfahne an einem Eisendorn"""
    m.gruppe = 'mast'; m.rohr(lambda t: A(x, y, z)+np.asarray(t)[..., None]*up*(mast+.7), lambda v: np.interp(v, [0, .78, .80, .84, .88, 1], [.075, .055, .10, .10, .05, .008]), 7, 9, 'dorn', breit=.9); m.gruppe = 'tuch'; zz = zausel(r, 61, .16, 8); D = A(np.cos(dreh), 0, -np.sin(dreh)); Q = A(np.sin(dreh), 0, np.cos(dreh)); ph = r.uniform(0, 6)
    def f(u, v): t = u; q = v*zz(u)*(1-.25*t); return A(x, y+mast, z)+D*((t*L*.94)[..., None])-up*(q*H+.55*t*t+.10*np.sin(t*9+ph)*t)[..., None]+Q*(.24*np.sin(t*8+ph)*t**.7+.08*np.sin(t*17+q*3)*t)[..., None]
    for s_ in (1, -1): m.fl(lambda u, v, s_=s_: f(u, v)+Q*.012*s_, 25, 7, 'wimpel', lambda u, v: (.004+.99*u, v*zz(u)*.99), aussen=Q*s_+up*.0, ton=ton, minu=11, minv=4)
def haengetuch(m, x, z, y, r, l=2.2, b=.9, n=V, ton=1.1):
    m.gruppe = 'tuch'; n = A(*n); t = nrm(np.cross(up, n)); o = A(x, y, z); zz = zausel(r, 41, .14, 5); ph = r.uniform(0, 6)
    def f(u, v): w = v*zz(u); return o+((u-.5)*b*(1-.08*w))[..., None]*t-(l*w)[..., None]*up+(.10+.05*np.sin(u*9+ph)*(.3+w)+.10*w*w*np.sin(ph+3*w)+l*w*.12)[..., None]*n
    LB = INSEL['banner'][4]*704/320; m.fl(f, 17, 13, 'banner', lambda u, v: (.01+.98*u, 1-(1-v*zz(u))*min(.99, l/LB)-.003), aussen=n, ton=ton, minu=7, minv=6); m.gruppe = 'mast'; m.rohr(lambda q: o+(np.asarray(q)[..., None]-.5)*t*(b+.35)+n*.10+up*.03, lambda v: .055+0*v, 6, 2, 'dorn', breit=.9)
sm_ = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a), 0, 1))
def bogenflaeche(m, S, b, n, y0, ton=.9, insel='mauer', oy=0., maul=None):
    """Stirnwand unter dem Buckel"""
    m.gruppe = 'stirn'; k = lambda a: S(a, 0*np.asarray(a)+b); c = k(np.array(0.)); Y0 = (lambda p: y0+0*p[..., 0]) if maul is None else (lambda p: np.minimum(maul[1]*sm_(maul[0]+.55, maul[0]+.25, np.abs(p[..., 0]-c[0])), p[..., 1]-.05)); m.fl(lambda u, v: (lambda p: np.stack([p[..., 0], Y0(p)+(p[..., 1]-Y0(p))*v, p[..., 2]+0*v], -1))(k(-1+2*u)), 17 if maul is None else 33, 5, insel, lambda u, v: (.5+(k(-1+2*u)[..., 0]-c[0])/BM*.98, 1-.02-np.clip((Y0(k(-1+2*u))+(k(-1+2*u)[..., 1]-Y0(k(-1+2*u)))*v-oy)/HM, 0, 1)*.96), aussen=n, ton=ton)
def tor(m, r, z=4.0, b=1.80, h=3.10, gr=1.):
    """breites Maul der Schmiede: schraege Basaltpfosten, Eisensturz, Amboss darauf; dahinter ein tiefer dunkler Raum mit zwei Glutbetten"""
    for q in (-1, 1): felsblock(m, q*(b+.62), z-.15, 0, h+.15, (.74, .95), (.54, .72), r, V, stufen=3, ton=1.05)
    zi, za = z-3.2, z-.75; m.gruppe = 'tor'                                   # Innenraum
    tafel(m, [(-b-.35, 0, zi), (b+.35, 0, zi), (b+.35, h+.2, zi), (-b-.35, h+.2, zi)], 'dunkel', V, .9)
    for q in (-1, 1):
        x = q*(b+.28); W = [(x, 0, z-.95), (x, 0, zi), (x, h, zi), (x, h, z-.95)]; tafel(m, W, 'dunkel', A(-q, 0, 0), 1.2)
        P = lambda s, y, q=q: A(q*(b+.12-.10*s), y, z-.55-s); tafel(m, [P(0, .03), P(1.5, .03), P(1.5, h-.05), P(0, h-.05)], 'bretter', A(-q, 0, .1), .95, 3, 4, wo=(.01, .01, .98, .97))
    m.fl(lambda u, v: np.stack([(b+.35)*(2*u-1), .05+0*u, zi+(za+.5-zi)*v], -1), 7, 5, 'kohle', lambda u, v: (.02+.96*u, .02+.9*v), aussen=up, ton=.16)
    for q in (-1, 1):                                                         # Glutbetten links und rechts, in der Mitte bleibt der Weg frei
        m.fl(lambda u, v, q=q: (lambda w: np.stack([q*(b+.25-(1.15-.10*v+.20*np.sin(v*11+q))*u), .06+.42*(1-u)**1.2*(.75+.25*np.sin(v*9+u*4+q))+.06*np.sin(v*23+u*9), zi+.15+(2.75)*v], -1))(0), 9, 13, 'glut', lambda u, v: (.03+.94*u, .02+.96*np.abs((v*2) % 2-1)), aussen=up, ton=1., minu=5, minv=7)
        for i in range(34): s = r.uniform(.08, .18); u, v = r.uniform(0, 1)**.8, r.uniform(0, 1); block(m, A(q*(b+.22-1.05*u), .08+.42*(1-u), zi+.2+2.75*v), np.linalg.qr(r.normal(size=(3, 3)))[0], (s, s*.7, s*.8), r, r.uniform(.35, .6), .04, .05, insel='stein', boden=True)
    m.fl(lambda u, v: np.stack([(b+.1)*(2*u-1), .25+(1.05+.22*np.sin(u*13)+.12*np.sin(u*29+1))*(1-v), zi+.10+.35*v], -1), 16, 5, 'glut', lambda u, v: (.03+.94*np.abs((u*3) % 2-1), .05+.9*v), aussen=V, ton=1., minu=7, minv=3)    # hinten die Esse
    m.fl(lambda u, v: np.stack([(b+.1)*(2*u-1), .04+.34*(1-v)**1.1*(.8+.2*np.sin(u*17+v*5))+.03*np.sin(u*31+v*13), zi+.4+(1.30+.22*np.sin(u*9+1)+.12*np.sin(u*21))*v], -1), 22, 7, 'glut', lambda u, v: (.02+.96*np.abs((u*3+.0) % 2-1), .02+.96*v), aussen=up, ton=1., minu=10, minv=4)    # Glutfeld tief im Maul
    for i in range(34): s = r.uniform(.07, .17); v = r.uniform(.15, 1.1); block(m, A(r.uniform(-b, b), .06+.28*max(0, 1-v), zi+.4+1.35*v), np.linalg.qr(r.normal(size=(3, 3)))[0], (s, s*.7, s*.8), r, r.uniform(.3, .55), .04, .05, insel='stein', boden=True)
    for q in (-1, 1):                                                         # ausgelaufene Glut an den Pfosten
        c = A(q*(b-.12), .05, z+.05); m.fl(lambda u, v, c=c, q=q: c+np.stack([-(.20+.07*np.sin(v*8+q))*(2*u-1), .05*np.sin(u*pi)+.01, -.5+(.95+.2*q)*v*(.72+.28*np.sin(u*pi))], -1), 7, 7, 'glut', lambda u, v: (.1+.6*u, .02+.96*v), aussen=up, ton=.9); brockenhaufen(m, q*(b-.02), z+.55, .42, .10, r, 9, g=(.06, .13), ton=.5) if False else None
        for i in range(9): s = r.uniform(.05, .12); block(m, c+A(r.uniform(-.38, .38), .03, r.uniform(-.4, 1.0)), np.linalg.qr(r.normal(size=(3, 3)))[0], (s, s*.7, s*.8), r, r.uniform(.4, .7), .04, .05, insel='stein', boden=True)
    balken(m, (-b-1.30, h+.36, z-.12), (b+1.30, h+.30, z-.12), .40, .30, up, r, .85, insel='leiste', wack=.03)
    amboss(m, (.25, h+1.72, z-.22), r, 1.08*gr, 0., .035)
def ofen(m, x, z, r, gr=1., n=V):
    """Schmelzofen an der Seite: Basaltkuppel mit gluehendem Maul, Schlackenzunge davor"""
    m.gruppe = 'ofen'; n = A(*n); t = nrm(np.cross(up, n)); o = A(x, 0, z); R = 1.25*gr
    m.dreher((x, 0, z), [(R*1.12, 0), (R*1.05, R*.55), (R*.86, R*1.15), (R*.52, R*1.62), (R*.30, R*1.80), (R*.30, R*2.05)], 14, 'mauer', .95); B, H = .62*gr, 1.05*gr; e = R*1.14
    arc = lambda u: np.stack([-np.cos(u*pi)*B, .10+np.sin(u*pi)**.7*H], -1); m.fl(lambda u, v: (lambda a: o+(a[..., 0]*v)[..., None]*t+(.10+(a[..., 1]-.10)*v)[..., None]*up+(e+0*v)[..., None]*n)(arc(u)), 13, 4, 'glut', lambda u, v: (.5+.46*v*np.cos(u*pi), .95-.85*v*np.sin(u*pi)), aussen=n, ton=1.1)
    for i in range(7): w = pi*(i+.5)/7; p = o-t*np.cos(w)*(B+.17)+up*(.10+np.sin(w)**.7*(H+.15))+n*(e-.02); d = nrm(-t*np.cos(w)+up*np.sin(w)); X = np.stack([np.cross(d, n), d, n]); block(m, p, X, (.21*gr, .19*gr, .22), r, r.uniform(.85, 1.1), .04, .03, boden=True)
    m.fl(lambda u, v: o+((u-.5)*(1.0+.9*v)*gr*(1+.18*np.sin(v*7+u*3)))[..., None]*t+(.09*(1-v)*np.sin(u*pi)+.05)[..., None]*up+(e+v*1.35*gr*(.75+.25*np.sin(u*pi)))[..., None]*n, 11, 7, 'kohle', lambda u, v: (.02+.7*u, .02+.9*v), aussen=up, ton=.8); m.fl(lambda u, v: o+((u-.5)*(.42+.12*np.sin(v*9)))[..., None]*t+(.115+.05*(1-v))[..., None]*up+(e+v*1.05*gr)[..., None]*n, 5, 6, 'glut', lambda u, v: (.1+.5*u, .05+.9*v), aussen=up, ton=1.); balken(m, o+up*(R*.82)-t*R*.95+n*.55, o+up*(R*.80)+t*R*.95+n*.55, .06, .11, up, r, 1., insel='leiste') if False else None
def platz(m, x0, x1, z0, z1, insel='boden', y=.02): m.gruppe = 'boden'; b = INSEL[insel][4]; m.fl(lambda u, v: np.stack([x0+(x1-x0)*u, y+0*u, z0+(z1-z0)*v], -1), 5, 5, insel, lambda u, v: (.02+.96*np.abs(((x1-x0)*u/b) % 2-1), .02+.96*np.abs(((z1-z0)*v/b) % 2-1)), aussen=up)
# ---------- Stufen ----------
def halle(m, r, nr):
    """vorderer, niedriger Buckel ueber geneigten Basaltwaenden"""
    hin = -3.4 if nr == 1 else -1.4; z0, z1 = 3.1, hin; w = lambda b: 3.55+.35*np.sin(np.clip(b, 0, 1)*pi)-.25*b*(nr == 1); h = lambda b: np.interp(b, [0, .15, .42, .75, 1], [2.05, 2.55, 3.05, 2.65, 1.75] if nr == 1 else [2.05, 2.55, 3.0, 3.05, 2.9]); S = buckel(lambda b: .06*np.sin(b*4), z0, z1, w, h, lambda b: 1.75+0*b)
    unterschale(m, S); bogenflaeche(m, S, .02, V, 0., maul=(1.80, 3.12)); (bogenflaeche(m, S, .98, HI, 0.) if nr == 1 else None); X = 3.62; zv = z0-.05
    for q in (-1, 1):
        p, k = ((q*X, z1), (q*X, zv)) if q < 0 else ((q*X, zv), (q*X, z1)); basaltwand(m, p, k, A(q, 0, 0), 0, 1.75, r)
        for z in ((1.9, -.1, -2.2) if nr == 1 else (1.9, -.1)): felsblock(m, q*(X+.42), z, 0, 1.75+r.uniform(.1, .5), (.46, .62), (.34, .36), r, A(q, 0, 0), stufen=2, ton=.95)
        basaltwand(m, *(((-X, zv), (-2.05, zv)) if q < 0 else ((2.05, zv), (X, zv))), V, 0, 1.95, r); felsblock(m, q*(X-.05), zv+.10, 0, 2.55, (.70, .70), (.46, .46), r, V, stufen=3)
    if nr == 1: basaltwand(m, (X, z1), (-X, z1), HI, 0, 1.6, r); [felsblock(m, q*X, z1-.05, 0, 2.2, (.68, .68), (.46, .46), r, HI, stufen=3) for q in (-1, 1)]
    schuppen(m, S, 4, r, 0., 1., loch=.16); a, b = (.30, .80) if nr == 1 else (.26, .84); satteltuch(m, S, a, b, .80, r, .46); B = np.linspace(.24, .97 if nr == 1 else .86, 46 if nr == 1 else 40); dornen(m, [S(np.array(r.normal(0, .06)), np.array(b_))+up*.22 for b_ in B], r, lambda t: .95+.70*np.sin(t*pi)**.8, .25, (0, .80, -.62))
    tor(m, r, z0+.95); platz(m, -1.7, 1.7, 3.6, 5.2)
    return S
def hinterbuckel(m, r, nr):
    z0, z1 = -.55, -5.6; w = lambda b: 4.0+.30*np.sin(np.clip(b, 0, 1)*pi); h = lambda b: np.interp(b, [0, .2, .5, .8, 1], [3.6, 4.35, 4.6, 4.0, 2.8]); S = buckel(lambda b: -.10*np.sin(b*3), z0, z1, w, h, lambda b: 2.35+0*b); unterschale(m, S); bogenflaeche(m, S, .02, V, 2.9, ton=.8, oy=2.9); bogenflaeche(m, S, .98, HI, 0.); X = 4.05
    for q in (-1, 1):
        p, k = ((q*X, z1), (q*X, z0)) if q < 0 else ((q*X, z0), (q*X, z1)); basaltwand(m, p, k, A(q, 0, 0), 0, 2.35, r, an=.16)
        for z in (-1.0, -3.0, -5.0): felsblock(m, q*(X+.42), z, 0, 2.5+r.uniform(0, .5), (.52, .68), (.38, .40), r, A(q, 0, 0), stufen=3, ton=.95)
    basaltwand(m, (X, z1), (-X, z1), HI, 0, 2.2, r, an=.16); [felsblock(m, q*X, z1-.05, 0, 3.0, (.75, .75), (.5, .5), r, HI, stufen=3) for q in (-1, 1)]; [felsblock(m, x, z1-.25, 0, 2.6, (.5, .6), (.38, .36), r, HI, stufen=3) for x in (-1.4, 1.4)]
    schuppen(m, S, 5, r, 0., 1., loch=.18); return S
def bau(st):
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(100+0*st); S1 = halle(m, r, 1 if st == 1 else 2)
    saum = [(-3.9, 3.6), (-3.9, -3.7), (3.9, -3.7), (3.9, 3.6), (2.6, 4.9), (-2.6, 4.9)] if st == 1 else [(-3.9, 3.6), (-3.9, -.6), (-4.5, -.9), (-4.5, -5.9), (4.5, -5.9), (4.5, -.9), (3.9, -.6), (3.9, 3.6), (2.6, 4.9), (-2.6, 4.9)]
    if st == 1:
        schlot(m, 2.0, -2.2, 3.2, 6.3, r, .40, (.45, -.25)); brockenhaufen(m, 4.9, 2.5, .95, .75, r); brockenhaufen(m, -4.9, -1.2, .8, .5, r, 15); kette(m, S1(np.array(-.95), np.array(.10))+A(-.15, .3, .1), (-1.9, 3.2, 4.3), r, .35)
    else:
        S2 = hinterbuckel(m, r, st); B = np.linspace(.03, .97, 52); ofen(m, 5.05, 1.35, r, .95); brockenhaufen(m, -5.0, 1.2, 1.0, .8, r); brockenhaufen(m, 5.7, -1.2, .8, .6, r, 15)
        if st == 2: dornen(m, [S2(np.array(r.normal(0, .055)), np.array(b_))+up*.22 for b_ in B], r, lambda t: 1.1+.95*np.sin(t*pi)**.8, .30); satteltuch(m, S2, .30, .74, .74, r, .46)
        schlot(m, 2.35, -3.9, 5.2, 9.0, r, .42, (.55, -.35)); schlot(m, -2.5, -4.3, 5.0, 8.3, r, .38, (-.5, -.3))
        if st == 2:
            for b_ in (.16, .88): kette(m, S2(np.array(-.98), np.array(b_))+A(-.25, .35, 0), S2(np.array(-.05), np.array(b_))+up*.30, r, -.9); kette(m, S2(np.array(.05), np.array(b_))+up*.30, S2(np.array(.98), np.array(b_))+A(.25, .35, 0), r, -.9)
        haengetuch(m, -2.75, 3.35, 2.45, r, 1.75, .95); haengetuch(m, 2.75, 3.35, 2.45, r, 1.75, .95)
        if st == 3: turm(m, r, S2)
    erdsaum(m, saum, r, 1.0, .14); return fertig(m), dict(nr=st)
def turm(m, r, S2):
    """geneigter Schmiedeturm, waechst aus dem hinteren Buckel nach vorn oben"""
    K = spl([A(0, 4.6, -3.7), A(.05, 7.0, -3.55), A(.10, 9.2, -3.05), A(.10, 11.8, -1.95)]); RX = lambda b: np.interp(b, [0, .25, .6, .9, 1], [2.45, 1.95, 1.58, 1.18, .62]); RZ = lambda b: np.interp(b, [0, .25, .6, .9, 1], [2.0, 1.65, 1.36, 1.02, .55]); S = turmschale(K, lambda b: (RX(b), RZ(b)))
    m.gruppe = 'schale'; m.fl(lambda u, v: S(-1+2*u, v), 21, 9, 'eisen', lambda u, v: (np.abs((u*4) % 2-1)*.96+.02, np.abs((v*4) % 2-1)*.96+.02), innen=lambda u, v: K(v), ton=.5); N_ = nahe(S); reihen = 6; T = np.linspace(-.02, .99, reihen+1)
    for i in range(reihen):
        n = (6, 6, 5, 5, 5, 4)[i]; o = r.uniform(0, 1)
        for j in range(n):
            a0, a1 = -1+2*(j+o)/n-.03, -1+2*(j+1+o)/n+.03; b_u, b_o = max(T[i], -.02), min(1.0, T[i+1]+.05); wo = lambda a: (a+1) % 2-1
            F = lambda u, v, a0=a0, a1=a1, b_u=b_u, b_o=b_o: S(a0+(a1-a0)*u, b_o+(b_u-b_o)*v)
            def N(u, v, a0=a0, a1=a1, b_u=b_u, b_o=b_o): a = a0+(a1-a0)*u; b = np.clip(b_o+(b_u-b_o)*v, .01, .99); n_ = N_(a, b); d = S(a, b)-K(b); return n_*np.where((n_*d).sum(-1) < 0, -1, 1)[..., None]
            vorn = abs(wo((a0+a1)/2)) < .32; platte(m, F, N, r, 'platte3' if (vorn and i in (1, 3, 4)) or r.random() < .10 else ('platte1', 'platte2')[int(r.integers(0, 2))], np.linalg.norm(F(np.array(1.), np.array(.5))-F(np.array(0.), np.array(.5))), 1.35, h=(.05, .28+.06*(j % 2)), tief=.30)
    k1 = K(np.array(1.)); ax = nrm(k1-K(np.array(.96))); e1 = nrm(np.cross(ax, V)); e1 = e1 if e1[0] > 0 else -e1; e2 = nrm(np.cross(e1, ax)); m.gruppe = 'platte'
    m.fl(lambda u, v: k1+(RX(1.)*1.22*v*np.cos(2*pi*u))[..., None]*e1+(RZ(1.)*1.22*v*np.sin(2*pi*u))[..., None]*e2+(.05+.42*(1-v**2)-.60*np.maximum(0, (v-.7)/.3))[..., None]*ax, 15, 7, 'platte1', lambda u, v: (.5+.48*v*np.cos(2*pi*u), .5+.48*v*np.sin(2*pi*u)), aussen=ax, ton=.9)
    dornen(m, [S(np.array(1+r.normal(0, .06)), np.array(b_)) for b_ in np.linspace(.02, 1., 40)], r, lambda t: 1.2+1.1*t, .30, (0, .62, -.75), .20); dornen(m, [k1+A(r.normal(0, .17), .02, .12-.55*t) for t in np.linspace(0, 1, 15)], r, lambda t: 1.5+1.1*t, .27, (0, .62, -.78), .10)
    kopf = k1+up*.4; fahne(m, kopf[0]+.35, kopf[1]-.2, kopf[2]+.3, r, 3.6, 1.25, .2, mast=2.3)
    N2 = nahe(S); hx, hz = S(np.array(0.), np.array(.86)), S(np.array(0.), np.array(.30)); haengetuch(m, float(hx[0]), float(hx[2])+.18, float(hx[1])-.1, r, 3.6, 1.5, V, 1.12)
    schlot(m, 1.9, -5.0, 5.4, 10.6, r, .40, (.9, -.6), 4); schlot(m, -1.75, -5.1, 5.4, 9.8, r, .36, (-.8, -.6), 4); satteltuch(m, S2, .30, .74, .74, r, .46)
    for q in (-1, 1):             # zwei maechtige Vorderpfeiler neben dem Tor: Basalt, darueber Schulterplatten und Dornen
        c = A(q*4.75, 0, 3.35); felsblock(m, c[0], c[2], 0, 3.7, (1.02, 1.05), (.72, .75), r, V, stufen=4, ton=1.0, schief=.13); felsblock(m, q*4.85, 4.45, 0, 1.35, (.72, .55), (.55, .42), r, V, stufen=2)
        for p0, p1, w in ((A(q*2.9, 4.2, .4), A(q*4.7, 4.0, 3.1), .34), (A(q*3.3, 3.3, 1.2), A(q*4.7, 2.7, 3.0), .22)): m.gruppe = 'strebe'; balken(m, p0, p1, w, w*1.1, up, r, .9, insel='leiste', wack=.03)
        SK = buckel(lambda b, q=q: q*(4.75-.12*b), 4.55, 2.15, lambda b: 1.12+.14*np.sin(np.clip(b, 0, 1)*pi), lambda b: 1.0+.55*np.sin(np.clip(b, 0, 1)*pi)**.7, lambda b: 3.15+0*b); unterschale(m, SK, nu=11, nv=5); bogenflaeche(m, SK, .02, V, 3.0, insel='eisen', ton=.5); schuppen(m, SK, 2, r, 0., 1., loch=0., breit=(1.2, 1.9), a0=1.10, a1=.0, h=(.05, .22)); dornen(m, [SK(np.array(r.normal(0, .12)), np.array(b_))+up*.18 for b_ in np.linspace(.15, .9, 9)], r, lambda t: .8+.75*t, .25, (q*.42, .62, -.62), .07)
        kette(m, S(np.array(q*.32), np.array(.62)), SK(np.array(-q*.45), np.array(.5))+up*.25, r, .7, .52, .068)
        for y in (1.05, 2.35): m.gruppe = 'strebe'; [balken(m, c+A(-q*.0-1.02*(1-y*.09), y, 1.0-y*.08), c+A(1.02*(1-y*.09), y+r.normal(0, .06), 1.0-y*.08), .13, .05, V, r, .9, insel='leiste', wack=.02)]
if __name__ == '__main__':
    for st in (1, 2, 3): m, _ = bau(st); d = m.spiel(); print(st, [len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
