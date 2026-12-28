"""Die Halle des Abendhofs: Stufe 1, 2, 3 und Ruine. Masse in Metern, x rechts, y oben, z vorn."""
import numpy as np
from netz import *
from tex import halb, INSEL
pi = np.pi
ST = {1: dict(neck=8.7, trauf=4.35, kr=.55), 2: dict(neck=10.0, trauf=4.45, kr=.72), 3: dict(neck=11.2, trauf=4.55, kr=.92)}
SEITEN = {'vorn': (A(1, 0, 0), A(0, 0, 1)), 'hinten': (A(-1, 0, 0), A(0, 0, -1)), 'links': (A(0, 0, 1), A(-1, 0, 0)), 'rechts': (A(0, 0, -1), A(1, 0, 0))}
FUSS = .56                       # Oberkante Sockel
_T = lin([-.12, 0, .2, .4, .6, .8, .92, 1.], [2.94, 2.90, 2.58, 1.94, 1.18, .60, .40, .29])
W0 = 2.72; BAUCH = .26           # Wand: Abstand der Ecken, Woelbung nach aussen
up = A(0, 1, 0)
HOCH, H0 = .135, 4.55       # Waende, Tor und Fenster 13,5 % hoeher; alles darueber rueckt mit hoch (Paulo)
def heben(P): y = P[..., 1]; P[..., 1] = y+HOCH*np.clip(y-FUSS, 0, H0-FUSS); return P
LANG, VORN, RUECK = 1.26, 1.9, .2       # der Bau ist laenger als breit: hinter z = VORN wird gestreckt
def dehnen(P): P = np.array(P, float); z = P[..., 2]; P[..., 2] = np.where(z < VORN, VORN-(VORN-z)*LANG, z)+RUECK; return heben(P)
def schieben(P): return heben(np.asarray(P, float)+A(0, 0, VORN*(1-LANG)+RUECK))
def liegen(P): P = np.array(P, float); z = P[..., 2]; P[..., 2] = np.where(z < VORN, VORN-(VORN-z)*LANG, z)+RUECK; return P       # Ruine: nichts gestreckt
wand_r = lambda x: W0+BAUCH*(1-(x/2.6)**2)
def q2y(s, q): return s['trauf']+(s['neck']-s['trauf'])*q
def ort(seite, x, y, r):
    t, n = SEITEN[seite]; x, y, r = np.broadcast_arrays(x, y, r); return x[..., None]*t+r[..., None]*n+y[..., None]*up
# ---------- Dach ----------
LAGE = {4: dict(insel='blattA', w=.98, qo=.97, qu=.66, raus=.34), 3: dict(insel='blattA', w=1.50, qo=.82, qu=.42, raus=.44), 2: dict(insel='blattB', w=2.10, qo=.60, qu=.185, raus=.56), 1: dict(insel='blattC', w=2.55, qo=.38, qu=-.055, raus=.86)}
# je Seite: Reihe, Breite im Verhaeltnis, Mitte (Anteil der halben Seite), Tiefe. Lange Seiten tragen Paare, von oben entstehen keine Speichen
def reihen(st, seite):
    if seite == 'vorn': return [(3, 1., 0, 0), (2, 1.02, 0, .02)] if st == 1 else [(4, 1., 0, 0), (3, 1., 0, 0), (2, 1.02, 0, .02)]
    if seite == 'hinten': return ([] if st == 1 else [(4, 1., 0, 0)])+[(3, 1., 0, 0), (2, 1., 0, 0)]
    q = 1 if seite == 'links' else -1; g = [(3, .95, -.10*q, 0)] if st == 1 else [(4, 1., 0, 0), (3, .76, -.40*q, .02), (3, .76, .38*q, -.03)]
    return g+[(2, .66, -.47*q, .0), (2, .66, .46*q, -.035), (1, .60, -.53*q, -.02), (1, .60, .50*q, .015)]
def blattform(s, lage, seite, r, dw=1., kipp=0., tief=0., mitte=0., frei=False):
    L = LAGE[lage]; w = L['w']*dw; qo, qu = L['qo']+(.13 if lage == 3 and s.get('nr') == 1 else 0), L['qu']+tief; k = .115 if lage < 3 else .17; k = k*(1.6 if mitte else 1.)
    def f(u, v, luft=0.):
        a = (u*2-1); x = a*w*halb(v); q = qo+(qu-qo)*v; R = _T(q)+.16+L['raus']*v**2.2-.10*(1-v)
        y = q2y(s, q)-.10*np.abs(a)**2*halb(v)*(w/2)-.05*np.sin(v*pi)*0; R = R-k*x*x*(1-.25*v)+.05*np.cos(a*pi)*np.sin(v*pi)+.13*v**7*(1-a*a)+luft; xx = x+kipp*(v-.5)+mitte*_T(np.clip(q, 0, 1)); gr = _T(np.clip(q, 0, 1))+.02+.55*np.clip((.30-q)/.30, 0, 1); xx = xx if frei else np.clip(xx, -gr, gr); R = R+.05*np.sign(mitte)*(1-v*.5)
        return ort(seite, xx, y, R)
    return f
def blatt(m, s, lage, seite, r, dw=1., tief=0., M=None, ton=1., mitte=0., frei=False):
    L = LAGE[lage]; f = blattform(s, lage, seite, r, dw, r.normal(0, .05), tief, mitte, frei); iw = INSEL[L['insel']]; hm = iw[4]*iw[3]/iw[2]; Lm = hm-.12; Wm = iw[4]/2-.07; sp = r.random() < .5
    uv = lambda u, v: (.5+(1-2*sp)*(u*2-1)*halb(v)*Wm/iw[4], (.06+v*Lm)/hm); t, n = SEITEN[seite]; m.gruppe = 'blatt'
    m.fl(f, 17, 23, L['insel'], uv, aussen=n+up*.6, ton=ton, relief=1.25, minu=5, minv=8)
    for sg in (0, 1):                       # Saum: runde Leiste am Rand
        K = lambda t_, sg=sg: f(np.full_like(t_, sg), .16+.84*np.asarray(t_)**.8, .0); m.rohr(K, lambda v: .046+.020*np.sin(np.clip(v, 0, 1)*pi)**.5*(1-.3*v), 5, 20, 'kappe', off=r.random(), ton=1.02*ton)
def huelle(m, s, seite):
    """graues Blech unter den Blaettern"""
    m.gruppe = 'huelle'; eng = lambda v: 1-.75*np.clip((v-.87)/.13, 0, 1)**1.3; f = lambda u, v: ort(seite, (u*2-1)*(_T(v*.92-.03)*eng(v)-.04), q2y(s, v*.92-.03), (_T(v*.92-.03)-.10)*eng(v)+.12*(1-(u*2-1)**2)*(1-v)); t, n = SEITEN[seite]
    m.fl(f, 5, 11, 'feld', lambda u, v: (.02+.96*u, 1-v), aussen=n+up*.4, ton=.85)
def bough(m, s, seite, r):
    """Aeste zwischen den Staemmen: tragen die Blaetter und zeigen sich in den Luecken"""
    m.gruppe = 'ast'
    for sg in (-1, 1):
        for q0, q1, w in ((.02, .30, .095),):
            P = [ort(seite, sg*(_T(q0)-.02), q2y(s, q0), _T(q0)-.02), ort(seite, sg*_T(q0)*.72, q2y(s, q0+(q1-q0)*.42), _T(q0+.1)+.12), ort(seite, sg*_T(q0)*.36, q2y(s, q0+(q1-q0)*.78), _T(q1)+.12), ort(seite, sg*.02, q2y(s, q1), _T(q1)+.02)]; K = spl(P); m.rohr(K, lambda v, w=w: w*(1-.45*v), 5, 9, off=r.random(), ton=.92)
# ---------- Staemme ----------
def stamm_mitte(s, cx, cz, ende=1.):
    q = np.r_[np.linspace(0, 1, 11)]; T = [(3.02, FUSS+.25), (2.90, 1.3), (2.86, 2.3), (2.94, 3.3)]; P = [(a*cx, y, a*cz) for a, y in T]+[(_T(k)*cx, q2y(s, k), _T(k)*cz) for k in q]+[(.27*cx, s['neck']+.30, .27*cz), (.36*cx, s['neck']+.62, .36*cz)]
    P = np.array(P); d = np.clip((P[:, 1]-q2y(s, .55))/(q2y(s, 1)-q2y(s, .55)), 0, 1)**1.3*.14; c, z = np.cos(d), np.sin(d); P[:, 0], P[:, 2] = P[:, 0]*c-P[:, 2]*z, P[:, 0]*z+P[:, 2]*c      # oben umeinander gelegt
    y = P[:, 1]; w = np.clip((q2y(s, .25)-y)/(q2y(s, .25)-FUSS), 0, 1); a = 2.6*w; tz = A(-cz, 0, cx)/2**.5; P += (tz*(.13*np.sin(a*2.2)*w**.5*(1-w)**.4)[:, None]); return spl(P)       # unten leicht geschwungen, nicht wie ein Pfosten
def stamm(m, s, cx, cz, r, bis=1., krone=True, n=5):
    m.gruppe = 'stamm'; K = stamm_mitte(s, cx, cz); ph = r.uniform(0, 6); aus = nrm(A(cx, 0, cz)); R = lin([0, .06, .2, .45, .7, 1], [.42, .300, .205, .150, .100, .045])
    T = np.linspace(0, 1, 200); Q = K(T); D = nrm(np.gradient(Q, axis=0)); e = nrm(np.cross(D, np.cross(aus, up))); b = np.cross(D, e); ip = lambda X, t: np.stack([np.interp(t, T, X[:, i]) for i in range(3)], -1); enden = []
    for k in range(n):
        a = ph+2*pi*k/n; g = r.uniform(2.3, 3.0)*(1 if cx*cz > 0 else -1); w = r.uniform(.080, .135)*(1.3 if k == 0 else 1.)
        bk = bis if bis == 1. else bis*r.uniform(.72, 1.18)
        def SK(t, a=a, g=g, bk=bk): t = np.asarray(t)*bk; q = R(t)*(1.06+.16*np.sin(t*8+a*2)*(1-t)); w_ = a+g*2.2*(1-(1-np.clip(t, 0, 1))**2.4)+.10*np.sin(t*7+a); return ip(Q, t)+(ip(e, t)*np.cos(w_)[..., None]+ip(b, t)*np.sin(w_)[..., None])*q[..., None]
        rad = lambda v, w=w: w*np.interp(v*bis, [0, .1, .5, .85, 1], [1.45, 1.20, .90, .50, .08 if bis == 1. else .7])*(1. if bis == 1. else np.clip((1.-v)/.22, .02, 1)**.6); m.rohr(SK, rad, 7, max(6, int(30*bis)), off=r.random(), ton=r.uniform(.93, 1.06)); enden.append(SK(np.array([1.]))[0])
    if n > 4: m.rohr(lambda t: ip(Q, np.asarray(t)*bis), lambda v: .22*np.interp(v*bis, [0, .45, .8, 1], [1., .86, .50, .1])*(1. if bis == 1. else np.clip((1.-v)/.25, .02, 1)), 5, max(4, int(12*bis)), off=.3, ton=.6)      # Kern, damit nichts durchscheint
    for k in range(11):                      # Wurzeln: dicke Straenge, die am Stamm herablaufen, sich teilen und in feine Auslaeufer enden
        a = 2*pi*k/11+r.uniform(-.2, .2)+ph; d = A(np.cos(a), 0, np.sin(a)); l = r.uniform(.46, .74); c = K(0.)*A(1, 0, 1); q = A(-d[2], 0, d[0])*r.choice([-1, 1])*r.uniform(.08, .20); hoch = r.uniform(1.5, 2.5)
        o_ = c*(2.87/3.02); P = [o_+d*.12-q*1.6+up*hoch, o_+d*.22-q*.9+up*(hoch*.62+.25), c+d*.33+up*(FUSS+.46), c+d*.45+q*.6+up*(FUSS+.23), c+d*(l*.90)+q*1.5+up*(FUSS+.165), c+d*(l+.10)+q*2.8+up*(FUSS+.125)]; dk = r.uniform(.085, .135); m.rohr(spl(P), lambda v, dk=dk: dk*np.clip(v*2.6, .06, 1)**.8*(1-v**1.6)**.8+.014, 6, 14, off=r.random(), ton=r.uniform(.90, 1.06))
    return enden
def knospe(m, p, d, l, w=.30, ton=1.05, insel='silber', klein=False):
    d = nrm(np.asarray(d, float)); K = lambda t: np.asarray(p)+np.asarray(t)[..., None]*d*l; m.rohr(K, lambda v: l*w*.5*np.sin(np.clip(v, 0, 1)**.72*pi)**.9*1.0+.004, 6, 6, insel, breit=.9, ton=ton, klein=klein)
def krone(m, s, r):
    """die Krone der Koenigin: wenige klare Zweige, ungleich lang und ungleich verteilt"""
    m.gruppe = 'krone'; k = s['kr']; y0 = s['neck']-.35; voll = k > .9
    m.rohr(lambda t: up*(y0-1.55+np.asarray(t)[..., None]*1.95), lambda v: np.interp(v, [0, .35, .68, .85, 1], [.62, .50, .43, .30, .05]), 9, 7, off=.4, ton=.70)      # geschlossener Hals
    m.dreher((0, 0, 0), [(.62, q2y(s, .84)), (.54, q2y(s, .90)), (.24, q2y(s, .985))], 12, 'rinde', ton=.62)      # schliesst das Dach unter der Krone
    d = lambda b: A(np.cos(b), 0, np.sin(b)); n = {1: 5, 2: 7, 3: 9}[s['nr']]; H = {1: 1.25, 2: 1.70, 3: 2.10}[s['nr']]; B = {1: .62, 2: .84, 3: 1.04}[s['nr']]
    # Kelch: jeder Zweig loest sich aus einem der vier Staemme, schwingt nach aussen und steht oben fast aufrecht; Winkel, Hoehe und Weite ungleich
    Z = [(None, 1.12, 0)]+[(2*pi*(k+.5*(k % 2)*.35)/(n-1)+.42+r.uniform(-.10, .10), r.uniform(.72, .98), r.uniform(.84, 1.12)) for k in range(n-1)]
    for i, (a, h, w) in enumerate(Z):
        if a is None: P = [A(.03, y0-.35, 0), A(-.03, y0+.3, .04), A(.06, y0+H*.45, -.03), A(-.05, y0+H*.8, .03), A(.02, y0+.35+H*h, 0)]; a = .9
        else: st_ = np.round((a-pi/4-.14)/(pi/2))*(pi/2)+pi/4+.14; m_ = st_+.45*(a-st_); P = [d(st_)*.36+up*(y0-.30), d(m_)*.31+up*(y0+.12), d(a-.10)*(B*w*.52)+up*(y0+.30+H*h*.16), d(a)*(B*w*.88)+up*(y0+.33+H*h*.42), d(a+.10)*(B*w*1.02)+up*(y0+.35+H*h*.72), d(a+.16)*(B*w*1.10)+up*(y0+.35+H*h)]
        K = spl(P); dk = .058 if i else .066; m.rohr(K, lambda v, q=dk: q*(1-.74*v)+.010, 6, 16, off=r.random(), ton=1.24); knospe(m, K(1.)-up*.05, K(1.)-K(.95), .46*(.7+.3*k)*(1. if i else 1.15), .36, ton=1.15)
        for t, sg in ((.50, -1), (.66, 1), (.82, -1))[:3 if n > 6 else 2]:
            q = K(t); v_ = nrm(K(t+.02)-K(t)); nn = nrm(np.cross(v_, d(a))); l = r.uniform(.26, .40)*(.6+.4*k); P2 = [q, q+nn*sg*l*.34+up*l*.38, q+nn*sg*l*.42+up*l*1.0]; K2 = spl(P2); m.rohr(K2, lambda v: .021*(1-.5*v)+.005, 5, 5, off=r.random(), ton=1.24, klein=True); knospe(m, K2(1.)-up*.02, up+nn*sg*.12, .30*(.7+.3*k), .38, ton=1.15, klein=True)
# ---------- Waende ----------
def joch(m, seite, x0, x1, oben, r, y0=FUSS, bruch=None, ton=1., nv=7):
    """Wandfeld mit Fenster; bruch(x) = Hoehe der Bruchkante"""
    m.gruppe = 'wand'; H = 4.93; t, n = SEITEN[seite]
    top = lambda x: np.minimum(oben, bruch(x)) if bruch else np.full_like(x, oben)
    X = lambda u: x0+(x1-x0)*u; f = lambda u, v: ort(seite, X(u), y0+(top(X(u))-y0)*v, wand_r(X(u))-.10)
    m.fl(f, 9 if bruch else 3, nv, 'wand', lambda u, v: (u, 1-(top(X(u))-y0)*v/H), aussen=n, ton=ton)
    if bruch:
        g = lambda u, v: ort(seite, X(u), top(X(u)), wand_r(X(u))-.10-.17*v); m.fl(g, 9, 2, 'stein', lambda u, v: (.1+.25*u, .2+.08*v), aussen=up, ton=ton*1.05); h = lambda u, v: ort(seite, X(u), y0+(top(X(u))-y0)*v, wand_r(X(u))-.27); m.fl(h, 9, 3, 'stein', lambda u, v: (.4+.25*u, .9-.6*v), aussen=-n, ton=ton*.7)
def pfeiler(m, s, seite, x, r, voll=True, bis=None, breite=.62, arme=(-1, 1)):
    """Buendelpfeiler, der oben in Aeste auslaeuft"""
    m.gruppe = 'pfeiler'; R = wand_r(x); t, n = SEITEN[seite]; X3 = np.stack([t, up, n]); y1 = 3.10 if voll else bis
    if voll or bis > 3.5: m.quader(ort(seite, x, FUSS+.30, R+.02), X3, (.15, .30, .15), rng=r, fase=.025)
    if voll or bis > 3.5: m.quader(ort(seite, x, FUSS+.66, R-.0), X3, (.115, .07, .12), rng=r, fase=.02, klein=True); m.gruppe = 'pfeiler'
    fu = FUSS+.6 if voll or bis > 3.5 else FUSS; K = spl([ort(seite, x, fu, R-.01), ort(seite, x, 2.2 if voll else (fu+y1)/2, R+.01), ort(seite, x, y1, R+.0)]); m.rohr(K, lambda v: (.092-.012*v)*(1. if voll or bis > 3.5 else np.clip((1.-v)/.2, .03, 1)), 6, 6, off=r.random(), ton=.98)
    if not voll: return
    for dx in arme:
        K = spl([ort(seite, x+.02*dx, y1-.55, R+.01), ort(seite, x+dx*breite*.20, y1+.22, R+.03), ort(seite, x+dx*breite*.68, y1+.74, wand_r(x+dx*breite*.6)+.04), ort(seite, x+dx*breite*1.32, s['trauf']+.0, wand_r(x+dx*breite*1.3)-.02)]); m.rohr(K, lambda v: .066*(1-.35*v), 5, 9, off=r.random(), ton=1.05)
        K = spl([ort(seite, x+dx*breite*.16, y1+.12, R+.02), ort(seite, x+dx*breite*.30, y1+.70, R+.05), ort(seite, x+dx*breite*.62, s['trauf']+.02, wand_r(x+dx*breite*.6)+.0)]); m.rohr(K, lambda v: .044*(1-.35*v), 5, 6, off=r.random(), ton=1.05, klein=True)
    K = spl([ort(seite, x, y1-.4, R+.0), ort(seite, x, y1+.5, R+.06), ort(seite, x, s['trauf']+.04, R+.02)]); m.rohr(K, lambda v: .070*(1-.3*v), 5, 6, off=r.random(), ton=1.)
def langwand(m, s, seite, r, n=None):
    n = n or (4 if seite == 'hinten' else 5)
    a = 2.56; e = np.linspace(-a, a, n+1)
    for i in range(n): joch(m, seite, e[i], e[i+1], s['trauf']+.40, r)
    for i, x in enumerate(e): pfeiler(m, s, seite, x, r, breite=a/n, arme=(-1, 1) if 0 < i < n else ((1,) if i == 0 else (-1,)))
    m.gruppe = 'sims'; t, nn = SEITEN[seite]
    for y, h, w in ((FUSS+.06, .06, .10),):
        for i in range(n): m.quader(ort(seite, (e[i]+e[i+1])/2, y, wand_r((e[i]+e[i+1])/2)-.02), np.stack([t, up, nn]), ((e[1]-e[0])/2+.01, h, w), rng=r, fase=.02)
# ---------- Tor ----------
TG, TK, TS = 1.22, FUSS+2.35, FUSS+4.02
bog = lambda x, g=TG, k=TK, t=TS: k+(t-k)*np.sqrt(np.clip(1-np.clip(np.abs(x)/g, 0, 1)**1.75, 0, 1))*(1-.12*np.clip(np.abs(x)/g, 0, 1))
ZT = 2.46
def bogenrohr(m, g, k, t, z, rad, r, y0=FUSS, n=26, insel='rinde', ton=1., seiten=6, teil=(0, 1)):
    x = np.r_[np.full(8, g), g*np.sin(np.linspace(pi/2, 0, 22))]; y = np.r_[np.linspace(y0, k, 8, endpoint=False), bog(g*np.sin(np.linspace(pi/2, 0, 22)), g, k, t)]
    P = np.stack([x, y, np.full(30, z)], 1)
    for sg in (-1, 1): q = P*A(sg, 1, 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; K = lambda u, q=q, d=d: np.stack([np.interp(np.asarray(u)*d[-1], d, q[:, i]) for i in range(3)], -1); m.rohr(K, lambda v: rad+0*v, seiten, n//2, insel, off=r.random(), ton=ton)
def torfluegel(m, sg, M=None, ton=1.):
    m.gruppe = 'tor'; alt = m.M; m.M = M if M is not None else alt; H = INSEL['tor'][4]*INSEL['tor'][3]/INSEL['tor'][2]
    f = lambda u, v: np.stack([sg*(.015+u*(TG-.02)), FUSS+v*(bog(u*TG)-FUSS), np.full_like(u, ZT)], -1); m.fl(f, 9, 5, 'tor', lambda u, v: (u*TG/1.34, 1-v*(bog(u*TG)-FUSS)/H), aussen=A(0, 0, 1), relief=1.4, ton=ton)
    if M is not None: g = lambda u, v: f(u, v)-A(0, 0, .12); m.fl(g, 9, 5, 'tor', lambda u, v: (.3+.6*u*TG/1.34, 1-v*(bog(u*TG)-FUSS)/H), aussen=A(0, 0, -1), ton=ton*.8)
    m.M = alt
def front(m, s, r):
    st = s['nr']; m.gruppe = 'front'; torfluegel(m, -1); torfluegel(m, 1)
    m.gruppe = 'bogen'
    for g, z, w, tn in ((.04, 2.56, .060, .92), (.10, 2.76, .062, .96), (.19, 2.95, .080, 1.03), (.35, 3.10, .105, .98)): bogenrohr(m, TG+g, TK, TS+g*1.35, z, w, r, ton=tn, n=30)
    for sg in (-1, 1):                       # Laibung vom Torfluegel bis zum vorderen Bogen
        def lb(u, v, sg=sg): g = TG+.02+.17*v; x = np.where(u < .4, g, g*np.sin(pi/2*(1-(u-.4)/.6))); y = np.where(u < .4, FUSS+(TK-FUSS)*u/.4, bog(x, g, TK, TS+g-TG)); return np.stack([sg*x, y, ZT+(2.98-ZT)*v], -1)
        m.fl(lb, 17, 3, 'stein', lambda u, v: (.05+.30*v, 1-.95*u), innen=None, aussen=A(-sg, -.6, 0), ton=.88)
    m.fl(lambda u, v: np.stack([(u*2-1)*(TG+.2), 0*u+FUSS+.005, ZT+(3.2-ZT)*v], -1), 2, 2, 'stein', lambda u, v: (.1+.6*u, .3+.2*v), aussen=up, ton=.95)
    m.gruppe = 'laibung'                        # Flaeche zwischen Fluegel und Bogen
    for sg in (-1, 1):
        joch(m, 'vorn', *sorted((sg*1.62, sg*2.62)), s['trauf']+.25, r)
        pfeiler(m, s, 'vorn', sg*1.72, r, voll=False, bis=3.9)
        m.gruppe = 'front'; m.quader((sg*1.48, FUSS+.32, 3.02), np.eye(3), (.17, .32, .15), rng=r)
    # Giebel: Spitzbogen aus zwei Aesten, dahinter Blech mit Zweigen
    gb, gk, gt = 2.42, s['trauf']-.35, s['trauf']+1.18*(s['neck']-s['trauf'])/5.4; G = lambda x: gk+(gt-gk)*(1-(np.abs(x)/gb)**1.35)**.80; m.gruppe = 'giebel'
    f = lambda u, v: (lambda x: np.stack([x, bog(x, TG+.1, TK, TS+.15)*(np.abs(x) < TG+.1)+(np.abs(x) >= TG+.1)*(gk-.35)+v*np.maximum(.02, G(x)-(bog(x, TG+.1, TK, TS+.15)*(np.abs(x) < TG+.1)+(np.abs(x) >= TG+.1)*(gk-.35))), 2.94+.05*v+0*x], -1))((u*2-1)*gb)
    m.fl(f, 25, 4, 'feld', lambda u, v: (.02+.96*u, .98-.9*v), aussen=A(0, 0, 1), ton=.80)
    for sg in (-1, 1):
        x = lambda t: sg*gb*(1-np.asarray(t)); K = lambda t, x=x: np.stack([x(t)*(1.03+.15*(1-np.asarray(t))**7), G(x(t)*.999)+.02, 3.10+.10*np.asarray(t)], -1); m.rohr(K, lambda v: .115-.03*v, 6, 14, off=r.random(), ton=1.05)
        for x0, x1, h, w in ((1.60, 2.12, .99, .075), (1.55, 1.30, .99, .075), (1.30, .78, .99, .070), (.95, .30, .99, .065), (1.52, 1.72, .99, .06), (1.20, 1.62, .99, .05), (.70, 1.05, .99, .05), (.35, .62, .99, .045), (1.75, 1.50, .99, .045)):
            y0 = bog(min(x0, TG+.33), TG+.34, TK, TS+.45); y1 = G(x1)*h+(1-h)*y0; P = [A(sg*x0, y0-.25, 3.08), A(sg*(x0+.02), y0+(y1-y0)*.35, 3.10), A(sg*(x0*.35+x1*.65), y0+(y1-y0)*.75, 3.10), A(sg*x1, y1, 3.10)]; m.rohr(spl(P), lambda v, w=w: w*(1-.4*v), 5, 7, off=r.random(), ton=1.)
def tuchdach(m, s, r, M=None, zer=None, ton=1.):
    """grosses Tuch ueber dem Tor, von oben sichtbar"""
    m.gruppe = 'tuch'; k = {1: .60, 2: .66, 3: .72}[s['nr']]; alt = m.M; m.M = M if M is not None else alt; yo = FUSS+4.50
    def F(a, b, tief=0.): x = a*(1.38+.42*b+.20*b*b*np.abs(a)**3)*(.96+.04*k); return np.stack([x, yo-.60*np.abs(a)**1.25*(1-.25*b)-.20*np.clip((b-.80)/.20, 0, 1)**1.6-b*.62*k-.30*b*b*np.abs(a)**2.2-.10*np.sin(b*pi)*(1-.4*np.abs(a))+.05*np.sin(a*9)*b*(1-b)-tief, 3.02+b*1.66*k+.34*b*np.abs(a)**4-.12*b*(1-np.abs(a))**2], -1)
    for sg in (-1, 1):
        for d, au, tn in ((0., up, 1.), (.035, -up, .55)): m.fl(lambda u, v, sg=sg, d=d: F(sg*u, v if zer is None else v*zer(u), d), 13, 15, 'dach', lambda u, v: (u, v if zer is None else v*zer(u)), aussen=au+A(0, 0, .3)*np.sign(au[1]), ton=tn*ton)
        if zer is None:
            m.gruppe = 'saum'; m.rohr(lambda t, sg=sg: F(sg*np.asarray(t), np.ones_like(t), .015), lambda v: .040+0*v, 5, 12, 'kappe', off=r.random(), ton=ton); m.rohr(lambda t, sg=sg: F(np.full_like(t, sg), np.asarray(t), .015), lambda v: .036+0*v, 5, 10, 'kappe', off=r.random(), ton=ton); m.gruppe = 'tuch'
    if zer is None:
        m.gruppe = 'saum'; m.rohr(lambda t: F(np.zeros_like(t), np.asarray(t), -.01), lambda v: .038+0*v, 5, 10, 'kappe', ton=ton); e = F(np.array(0.), np.array(1.)); knospe(m, e+A(0, -.05, .02), A(0, -1, .25), .20, .4, klein=True)
        for sg in (-1, 1):
            e = F(np.array(sg*.97), np.array(.96), .05); P = [A(sg*1.62, 3.15, 3.12), A(sg*1.72, 3.75, 3.35), A(sg*1.82, e[1]-.32, 3.85), e]; m.gruppe = 'ast'; m.rohr(spl(P), lambda v: .068*(1-.5*v), 5, 9, off=r.random()); e2 = F(np.array(sg*1.), np.array(1.), 0.); knospe(m, e2-A(0, .02, 0), A(sg*.5, -.5, .6), .22, .34, klein=True)
    m.M = alt
def dachtuch(m, s, seite, b, qo=.33, spitze=0., ton=1.06, ab=1.):
    """gesticktes Tuch, das unter den Blaettern hervorkommt und frei ueber die Traufe haengt: Teamfarbe von hinten und von der Seite"""
    m.gruppe = 'tuch'; t, n = SEITEN[seite]; T0 = _T(0.); K = spl([(_T(qo)+.13, q2y(s, qo), 0), (_T(qo*.5)+.36, q2y(s, qo*.5)+.10, 0), (T0+.66, q2y(s, .02)+.06, 0), (T0+.98, q2y(s, 0)-.32, 0), (T0+1.10+spitze*.2, q2y(s, 0)-.62-spitze, 0)])
    def F(a, v, tief=0.): e = 1-.20*np.abs(a)**1.4*ab; p = K(np.clip(v*e, 0, 1)); w = b*(.90+.10*v+.05*v**3); f_ = np.sin(a*8.5+.6)*.045*v*v; return ort(seite, a*w, p[..., 1]-.10*a*a*v*b-tief*.8+.02*np.cos(a*8.5)*v, p[..., 0]-.05*a*a*b*b+f_-tief*.6)
    for sg in (-1, 1):
        for d, au, tn in ((0., up*.8+n, 1.), (.035, -up*.8-n, .55)): m.fl(lambda u, v, sg=sg, d=d: F(sg*u, v, d), 11, 13, 'dach', lambda u, v: (u, v), aussen=au, ton=tn*ton)
        m.gruppe = 'saum'; m.rohr(lambda q, sg=sg: F(sg*np.asarray(q), np.ones_like(q), .015), lambda v: .042+0*v, 5, 10, 'kappe', off=.3, ton=1.); m.rohr(lambda q, sg=sg: F(np.full_like(q, sg), np.asarray(q), .015), lambda v: .038+0*v, 5, 10, 'kappe', off=.7, ton=1.); m.gruppe = 'tuch'
        e = F(np.array(sg*.97), np.array(1.)); knospe(m, e+A(0, -.03, 0), A(0, -1, 0)+n*.2, .22, .36, klein=True)
    e = F(np.array(0.), np.array(1.)); knospe(m, e+A(0, -.03, 0), A(0, -1, 0)+n*.2, .30, .36, klein=True)
XT, ZTU = 4.75, 3.20                      # freistehende Tuerme: Abstand zur Mitte, Tiefe
def fluegel(m, s, sx, sz, r, spitze, schaft, ton=1.):
    """Turm neben der Halle in der Flucht der Vorder- oder Rueckseite, mit Bogenast und gesticktem Segel an die Halle gebunden"""
    m.gruppe = 'turm'; x, z = sx*XT, sz*ZTU; m.dreher((x, 0, z), [(.86, -.06), (.86, .20), (.80, .26), (.66, .27), (.66, .46), (.60, .52), (.01, .53)], 8, 'stein', eckig=True, drehung=pi/8, ton=r.uniform(.95, 1.04)); turm(m, x, z, r, spitze, schaft, ton, g=1.28)
    m.gruppe = 'ast'; o = A(sx, 1, sz); yo = min(schaft-.10, 4.55)
    K = spl([A(2.86, 3.55, 3.02)*o, A(3.10, 4.35, 3.12)*o, A(3.80, yo+.52, 3.17)*o, A(4.62, yo+.30, 3.20)*o]); m.rohr(K, lambda v: .105*(1-.35*v), 6, 12, off=r.random()); K2 = spl([A(4.66, 3.0, 3.22)*o, A(4.45, 3.85, 3.24)*o, A(3.95, yo+.42, 3.20)*o]); m.rohr(K2, lambda v: .062*(1-.3*v), 5, 7, off=r.random())
    m.gruppe = 'tuch'
    def F(a, v, tief=0.): u = (a+1)/2; q = np.interp(u, np.linspace(0, 1, 60), K(np.linspace(.24, 1, 60))[:, 1]); X = 3.06+(4.56-3.06)*u+.05*v*a; e = 1-.16*np.abs(a)**1.4; w = v*e; return np.stack([sx*X, q-.06-1.52*w-.10*np.sin(pi*w)-tief*.7, sz*(3.24+1.02*w+.10*np.sin(pi*w)+.05*np.sin(a*7)*w*w-tief*.6)], -1)
    for sg in (-1, 1):
        for d, au, tn in ((0., A(0, .8, sz), 1.), (.035, A(0, -.8, -sz), .62)): m.fl(lambda u, v, sg=sg, d=d: F(sg*u, v, d), 8, 10, 'dach', lambda u, v: (u, v), aussen=au, ton=tn*1.06)
        m.gruppe = 'saum'; m.rohr(lambda q, sg=sg: F(sg*np.asarray(q), np.ones_like(q), .015), lambda v: .036+0*v, 5, 7, 'kappe', off=.2); m.rohr(lambda q, sg=sg: F(np.full_like(q, sg), np.asarray(q), .015), lambda v: .032+0*v, 5, 8, 'kappe', off=.6); m.gruppe = 'tuch'
    e = F(np.array(0.), np.array(1.)); knospe(m, e+A(0, -.03, 0), A(0, -1, sz*.2), .24, .36, klein=True)
    banner(m, 'vorn' if sz > 0 else 'hinten', x*sz, schaft-.05, r, b=.60, l=min(3.3, schaft-1.25), aus=.38, raus=ZTU+.46-wand_r(x), stab=.42, ton=1.08)
def banner(m, seite, x, oben, r, b=.54, l=None, aus=.0, ton=1., raus=.42, stab=None):
    m.gruppe = 'tuch'; t, n = SEITEN[seite]; H = INSEL['banner'][4]*INSEL['banner'][3]/INSEL['banner'][2]; l = l or b/.62*H; R = wand_r(x)+raus; ph = r.uniform(0, 6); ende = lambda u: 1-(.115)*np.abs(u*2-1)*1.
    def f(u, v): w = v*ende(u); return ort(seite, x+(u-.5)*b*(1-.03*np.sin(w*pi)), oben-l*w, R+aus*w+.045*np.sin(u*7+ph)*w+.04*np.sin(w*5+ph)*w)
    m.fl(f, 7, 13, 'banner', lambda u, v: (.03+.94*u, .012+v*ende(u)*.975), aussen=n, ton=ton)
    m.gruppe = 'saum'; m.rohr(lambda q: ort(seite, x+(np.asarray(q)-.5)*(b+.22), np.full_like(q, oben+.03), np.full_like(q, R)), lambda v: .034+0*v, 5, 2, 'silber', breit=.5, klein=True)
    for sg in (-1, 1): knospe(m, ort(seite, x+sg*(b/2+.09), oben+.03, R), t*sg, .13, .5, klein=True)
    m.rohr(lambda q: ort(seite, np.full_like(q, x), np.full_like(q, oben+.03), R-np.asarray(q)*(stab or raus)), lambda v: .03+0*v, 4, 1, 'silber', breit=.5, klein=True)
def turm(m, x, z, r, spitze, schaft=4.75, ton=1., g=1.):
    m.gruppe = 'turm'; o = (x, 0, z); d = pi/8; dr = m.dreher; dreher = lambda o, p, *a, **k: dr(o, [(q*g, y) for q, y in p], *a, **k); dreher(o, [(.40, .2), (.40, FUSS+.42), (.345, FUSS+.52), (.345, FUSS+.72), (.27, FUSS+.80)], 8, 'stein', eckig=True, drehung=d)
    y0, y1 = FUSS+.80, schaft; h = (y1-y0)/3
    for i in range(3): dreher(o, [(.265, y0+i*h), (.265, y0+(i+1)*h-.05)], 8, 'turm', eckig=True, drehung=d, ton=ton); dreher(o, [(.30, y0+(i+1)*h-.05), (.30, y0+(i+1)*h)], 8, 'silber', eckig=True, drehung=d, ton=.92, klein=True)
    dreher(o, [(.27, y1), (.36, y1+.12), (.38, y1+.20), (.33, y1+.27)], 8, 'stein', eckig=True, drehung=d, ton=1.05); S = spitze-y1
    dreher(o, [(.35, y1+.24), (.27, y1+.36), (.165, y1+.24+S*.20), (.095, y1+.24+S*.38), (.055, y1+.24+S*.50)], 8, 'spitz', eckig=True, drehung=d, ton=1.18)
    dreher(o, [(.055, y1+.24+S*.50), (.105, y1+.24+S*.525), (.060, y1+.24+S*.55), (.040, y1+.24+S*.70), (.004, spitze)], 8, 'spitz', ton=1.2)
    for a in np.arange(4)*pi/2+pi/4: c = A(np.cos(a), 0, np.sin(a)); knospe(m, A(x, y1+.20, z)+c*.33*g, up+c*.12, .42*g, .30, ton=.95, klein=True)
# ---------- Sockel ----------
def reihe(m, p, q, y0, y1, tiefe, r, laenge=.95, ton=1., weg=None):
    """Steinreihe von p nach q (x, z), Steine nach innen"""
    p, q = A(*p), A(*q); l = np.linalg.norm(q-p); t = (q-p)/l; n = A(-t[1], t[0]); n = n if n@((p+q)/2) > 0 else -n; k = max(1, int(round(l/laenge))); e = np.linspace(0, l, k+1); e[1:-1] += r.normal(0, .07, k-1)
    X = np.stack([A(t[0], 0, t[1]), up, A(n[0], 0, n[1])])
    for i in range(k):
        if weg and weg(r): continue
        c = p+t*(e[i]+e[i+1])/2-n*tiefe/2; m.quader((c[0], (y0+y1)/2+r.normal(0, .004), c[1]), X, ((e[i+1]-e[i])/2-.006, (y1-y0)/2, tiefe/2+r.normal(0, .006)), rng=r, fase=.028, ton=r.uniform(.90, 1.08))
def achteck(a, c): return [(a-c, a), (a, a-c), (a, -a+c), (a-c, -a), (-a+c, -a), (-a, -a+c), (-a, a-c), (-a+c, a)]
def sockel(m, s, r, weg=None):
    st = s['nr']; m.gruppe = 'sockel'
    for a, c, y0, y1, t in ((3.92, .95, -.06, .28, .85), (3.62, .90, .26, FUSS, .95)):
        P = achteck(a, c)
        for i in range(8):
            p, q = P[i], P[(i+1) % 8]
            reihe(m, p, q, y0, y1, t, r, weg=weg)
    f = lambda u, v: np.stack([(u*2-1)*2.85, 0*u+FUSS-.02, (v*2-1)*2.85], -1); m.fl(f, 2, 2, 'stein', lambda u, v: (u, v), aussen=up, ton=.7)
    for cx in (-1, 1):
        for cz in (-1, 1): m.dreher((cx*3.0, 0, cz*3.0), [(.92, -.05), (.92, .40), (.86, .46), (.86, FUSS+.06), (.78, FUSS+.12), (.01, FUSS+.14)], 8, 'stein', eckig=True, drehung=pi/8, ton=r.uniform(.95, 1.05))
    n = {1: 2, 2: 3, 3: 3}[st]; b = {1: 1.9, 2: 2.25, 3: 2.45}[st]            # Treppe
    for i in range(n):
        y1 = FUSS*(1-i/n); y0 = y1-FUSS/n-.03; z1 = 3.72+(i+1)*.42; w = b+i*.24; zurueck = 1.2 if i == 0 else .62; reihe(m, (-w, z1), (w, z1), y0, y1, zurueck, r, 1.15, weg=weg)
def lampe(m, x, z, r, h=1.55, ton=1.):
    """schlanker Zweig mit blassem Licht"""
    m.gruppe = 'lampe'; m.quader((x, FUSS*.35, z), np.eye(3), (.20, .34, .20), rng=r); sg = np.sign(x); K = spl([A(x, .5, z), A(x+sg*.05, h*.6, z), A(x-sg*.02, h, z+.03), A(x-sg*.18, h+.22, z+.05)]); m.rohr(K, lambda v: .062*(1-.55*v), 6, 9, off=.2)
    e = K(1.); knospe(m, e+up*.02, A(0, -1, 0), .40, .62, insel='licht')
def bau(st):
    s = dict(ST[st], nr=st); m = Netz(); m.D = dehnen; r = np.random.default_rng(40+st); sockel(m, s, r)
    for se in ('hinten', 'links', 'rechts'): langwand(m, s, se, r)
    front(m, s, r); tuchdach(m, s, r)
    for se in SEITEN:
        huelle(m, s, se); bough(m, s, se, r)
        for l, dw, mi, tief in reihen(st, se): blatt(m, s, l, se, r, dw=dw, tief=tief, mitte=mi)
    for cx in (-1, 1):
        for cz in (-1, 1): stamm(m, s, cx, cz, r)
    m.D = schieben; krone(m, s, r); m.D = dehnen;
    dachtuch(m, s, 'hinten', 1.98, qo=.27, spitze=-.20, ab=1.25)
    if st > 1:
        for se in ('links', 'rechts'): dachtuch(m, s, se, 1.02, qo=.30, spitze=.18)
        for sg in (-1, 1): fluegel(m, s, sg, 1, r, {2: 8.2, 3: 10.2}[st], {2: 4.7, 3: 5.7}[st])
    if st > 2:
        for sg in (-1, 1): fluegel(m, s, sg, -1, r, 8.8, 5.0)
    return m, s
