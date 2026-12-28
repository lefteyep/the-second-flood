"""Kaserne der Greentusk nach dem Gemaelde bilder/v6/orc-kaserne/ergebnis/orc-kaserne.png: geduckte Schmiede unter einem einzigen schweren Tuch mit gewebtem Kettenband.
Masse in Metern, x rechts, y oben, z vorn (Tor). Platten, Dornen, Ketten, Amboss, Schornsteine kommen aus orc.py."""
from orc import *
ZV = 3.45                                 # Vorderkante des Dachs
class Rumpf:
    """gewoelbtes Dach, hinten halbrund geschlossen. p laeuft rundum (0 vorn links, 1 vorn rechts), v vom First (0) ueber die Traufe (1) hinaus"""
    def __init__(s, zh, d, w, h, y0):
        s.zh, s.d, s.w, s.h, s.y0 = zh, d, w, h, y0; s.L = ZV-zh; T = np.linspace(0, pi/2, 60); wb = w(zh); b = np.stack([wb*np.sin(T), d*np.cos(T)], -1); s.B = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]; s.T = T; s.bog = 2*s.B[-1]; s.U = 2*s.L+s.bog
    def achse(s, p):
        """z der Achse, Richtung nach aussen (x, z)"""
        t = np.asarray(p, float)*s.U; li, re = t < s.L, t > s.L+s.bog; z = np.where(li, ZV-t, np.where(re, ZV-(s.U-t), s.zh)); m = np.clip(t-s.L-s.bog/2, -s.bog/2, s.bog/2); th = np.sign(m)*np.interp(np.abs(m), s.B, s.T); w = s.w(z)
        return z, np.where(li, -w, np.where(re, w, s.w(s.zh)*np.sin(th))), np.where(li | re, 0, -s.d*np.cos(th))
    def __call__(s, p, v):
        p, v = np.broadcast_arrays(np.asarray(p, float), np.asarray(v, float)); z, dx, dz = s.achse(p); t = v*pi/2; si, co = np.sin(t), np.cos(t); si = np.sign(si)*np.abs(si)**.98; y = s.y0+s.h(z)*np.sign(co)*np.abs(co)**1.16
        return np.stack([dx*si, y, z+dz*si], -1)
    def N(s, p, v):
        e = 3e-3; p, v = np.broadcast_arrays(np.asarray(p, float), np.asarray(v, float)); p = np.clip(p, e, 1-e); v = np.clip(v, .03, 1.3); n = nrm(np.cross(s(p+e, v)-s(p-e, v), s(p, v+e)-s(p, v-e))); z, dx, dz = s.achse(p); a = np.stack([dx, 1.5+0*dx, dz], -1); return n*np.where((n*a).sum(-1) < 0, -1, 1)[..., None]
    def seite(s, q, z): """p auf der linken (-1) oder rechten (1) Langseite bei Tiefe z"""; t = (ZV-z)/s.U; return t if q < 0 else 1-t
    def wand(s, p, y, an=.22):
        """Punkt auf der schraegen Mauer in Hoehe y"""
        z, dx, dz = s.achse(p); l = np.hypot(dx, dz); k = 1-(.10-an*(s.y0-y))/l; return np.stack([dx*k, y+0*dx, z+dz*k], -1)
def mauerkranz(m, R, r, yo=None):
    m.gruppe = 'mauer'; n = int(np.ceil(R.U/BM)); y0 = R.y0+.12; ton = 1.
    for i in range(n):
        a, b = i*BM/R.U, min(1., (i+1)*BM/R.U); f = lambda u, v, a=a, b=b: R.wand(a+(b-a)*u, y0*v*(1 if yo is None else yo(a+(b-a)*u))); m.fl(f, 15, 4, 'mauer', lambda u, v, a=a, b=b: ((b-a)*R.U/BM*u, 1-.02-y0*v/HM*.97), innen=lambda u, v: np.stack([0*u, 1+0*u, np.clip(f(u, v)[..., 2], R.zh, ZV)], -1), ton=ton)
def eisenband(m, R, p, r, w=.25):
    """genietetes Eisenband ueber der Mauer, unten ein breiter Schuh"""
    m.gruppe = 'strebe'; a, b = R.wand(np.array(p), .05), R.wand(np.array(p), R.y0-.05); z, dx, dz = R.achse(np.array(p)); n = nrm(A(float(dx), 0, float(dz))); a, b = a+n*.07, b+n*.07
    balken(m, a, b, w, .10, n, r, .95, insel='leiste', wack=.02); balken(m, a+n*.07-up*.05, a+(b-a)*.26+n*.07, w*1.25, .14, n, r, .9, insel='leiste', wack=.03); balken(m, a+(b-a)*.52+n*.05, a+(b-a)*.72+n*.05, w*1.15, .11, n, r, 1., insel='leiste', wack=.02)
def schlackesaum(m, R, r, n, luecke=()):
    """Kohle und Schlacke am Mauerfuss"""
    m.gruppe = 'haufen'; k = int(np.ceil(R.U/4.4)); ph = r.uniform(0, 6, 3); br = lambda p: .75+.22*np.sin(p*37+ph[0])+.14*np.sin(p*71+ph[1]); ho = lambda p: .48+.13*np.sin(p*29+ph[2])+.07*np.sin(p*83)
    def P(p, v): q = R.wand(p, 0*p); z, dx, dz = R.achse(p); a = nrm(np.stack([dx, 0*dx, dz], -1)); return q+a*(-.18+(br(p)+.18)*v)[..., None]+up*(ho(p)*(1-v)**.9+.05*np.sin(v*9+p*150)*(1-v)-.03)[..., None]
    for i in range(k): a, b = i/k, (i+1)/k; m.fl(lambda u, v, a=a, b=b: P(a+(b-a)*u, v), 15, 5, 'kohle', lambda u, v, i=i: (.01+.98*np.abs((u*2.6+i*.37) % 2-1), .01+.55*v), aussen=up, ton=.85, minu=7, minv=3)
    for i in range(n):
        p, v = r.uniform(.004, .996), r.uniform(.02, .95); c = P(np.array(p), np.array(v)); s = r.uniform(.10, .23)*(1.1-.4*v); m.gruppe = 'haufen'; klumpen(m, c+up*s*.25, s, r, r.uniform(.45, .95))
def klumpen(m, c, s, r, ton, insel='stein'):
    """rundlicher Brocken aus einer kleinen verbeulten Kugel"""
    Q = np.linalg.qr(r.normal(size=(3, 3)))[0]*A(s, s*r.uniform(.65, .9), s*r.uniform(.75, 1.)); ph = r.uniform(0, 6, 2); o = r.uniform(.05, .6, 2); c = A(*c)
    def f(u, v): a = 2*pi*u; t = pi*v; k = 1+.13*np.sin(2*a+ph[0])*np.sin(t)+.10*np.sin(3*t+ph[1]); return c+np.stack([k*np.sin(t)*np.cos(a), k*np.cos(t), k*np.sin(t)*np.sin(a)], -1)@Q
    m.fl(f, 7, 5, insel, lambda u, v: (o[0]+.10*np.abs(2*u-1), o[1]+.12*v), innen=c, ton=ton, klein=s < .16, minu=5, minv=3)
def zig(v): return .5*np.sin(v*19+1)+.35*np.sin(v*43)+.2*np.sin(v*71+2)
def grundplatten(m, R, ton=.6, pa=0., pb=1., riss=0.):
    """Eisenhaut unter Tuch und Platten"""
    m.gruppe = 'schale'; n = max(2, round(6*(pb-pa)))
    for i in range(n): a, b = pa+(pb-pa)*i/n, pa+(pb-pa)*(i+1)/n; m.fl(lambda u, v, a=a, b=b: R(a+(b-a)*u+riss*zig(v)*(np.exp(-(a+(b-a)*u-pa)/.03)+np.exp(-(pb-a-(b-a)*u)/.03)), .004+1.03*v), 9, 9, 'eisen', lambda u, v: (np.abs((u*4) % 2-1)*.96+.02, np.abs((v*4) % 2-1)*.96+.02), aussen=None, innen=lambda u, v, a=a, b=b: (lambda q: np.stack([0*u, R.y0-.4+0*u, np.clip(q[..., 2], R.zh, ZV)], -1))(R(a+(b-a)*u, .004+1.03*v)), ton=ton)
def grosses_tuch(m, R, r, oben, ab=.13, ende=1.09, ton=1.08, pa=0., pb=1., bandv=.64, unten=None, riss=0.):
    """ein einziges schweres Tuch rund um das Dach; oben(p) = Oberkante (Anteil), am Saum lange Fransen, darueber das gewebte Band ohne Unterbrechung"""
    ph = r.uniform(0, 6, 5); Lp = R.U*(pb-pa); n = max(1, int(round(Lp/4.0))); H_ = np.linalg.norm(np.diff(R(np.full(60, .3), np.linspace(0, 1, 60)), axis=0), axis=1).sum()
    x = np.linspace(0, 1, int(Lp/.085)); fr = 1-.050*np.abs(r.normal(0, .6, len(x))); fr[1::2] -= .035
    for c in r.uniform(.01, .99, int(Lp*.9)): fr += r.uniform(.02, .075)*np.exp(-((x-c)*Lp/.09)**2)
    fran = lambda p: ende*np.interp((p-pa)/(pb-pa), x, fr)*(1 if unten is None else unten(p))
    def F(p, w, d=0.):
        """w = 0 Oberkante .. 1 Fransen"""
        o = oben(p); v = o+(fran(p)-o)*w; p = np.clip(p+riss*zig(v)*(np.exp(-(p-pa)/.02)+np.exp(-(pb-p)/.02)), .0005, .9995); falte = 1.4*(.055*np.sin(p*R.U*4.1+ph[0]+1.6*v)+.035*np.sin(p*R.U*7.3+ph[1]-2*v))*(.15+v)+.07*np.sin(p*R.U*1.3+ph[2]+3*v)*v+.03*np.sin(v*17+p*R.U*2.2+ph[3]); vv = np.minimum(v, 1.02); ueber = np.maximum(v-1.02, 0)
        P = R(p, vv); z, dx, dz = R.achse(p); a = nrm(np.stack([dx, 0*dx, dz], -1)); return P+R.N(p, vv)*(ab+falte*.8-d)[..., None]-up*(ueber*H_*1.0)[..., None]+a*(ueber*.35)[..., None]
    for i in range(n):
        a, b = pa+(pb-pa)*i/n, pa+(pb-pa)*(i+1)/n; g = i % 2
        for d, s_, tn in ((0., 1, 1.), (.035, -1, .55)):
            m.gruppe = 'tuch'; m.fl(lambda u, v, a=a, b=b, d=d: F(a+(b-a)*u, v, d), 37 if s_ > 0 else 19, 14 if s_ > 0 else 5, 'segel', lambda u, v, g=g: (.004+.992*(1-u if g else u), .004+.992*v), innen=(lambda u, v, a=a, b=b: (lambda q: np.stack([0*u, 0*u+1.0, np.clip(q[..., 2], R.zh, ZV)], -1))(F(a+(b-a)*u, v))) if s_ > 0 else (lambda u, v, a=a, b=b: (lambda q: q*A(3, 2, 1)+A(0, 0, 1)*(q[..., 2:]-np.clip(q[..., 2:], R.zh, ZV))*3)(F(a+(b-a)*u, v))), ton=ton*tn, minu=13, minv=5)
    nb = max(1, int(round(Lp/4.6))); hb = .56/H_                        # halbe Hoehe des Bandes
    for i in range(nb):
        a, b = pa+(pb-pa)*i/nb, pa+(pb-pa)*(i+1)/nb
        def G(u, v, a=a, b=b): p = a+(b-a)*u; o = oben(p); bv = bandv+(.15*np.exp(-(np.abs(p-.5)/(R.bog/R.U*.50))**4) if pb-pa > .6 else 0); w = (bv-hb+2*hb*v-o)/(fran(p)-o); q = F(p, w); return q+R.N(p, np.full_like(p, bandv)+bv-bandv)*(.030)
        m.gruppe = 'tuch'; m.fl(G, 25, 4, 'band', lambda u, v: (u, .02+.96*v), innen=lambda u, v, G=G: (lambda q: np.stack([0*u, 0*u+1.0, np.clip(q[..., 2], R.zh, ZV)], -1))(G(u, v)), ton=ton, minu=13, minv=3)
    return F
def deckplatten(m, R, r, p0, p1, v0, v1, reihen, breite=1.5, ton=1., h=(.16, .34), loch=0., nasen=4, tief=.42):
    """ueberlappende Eisenplatten auf dem Rumpf, von der Traufe zum First; lange erstarrte Tropfen am unteren Rand"""
    K = np.linspace(v1, v0, reihen+1)
    for i in range(reihen):
        vu, vo = K[i], K[i+1]; vm = (vu+vo)/2; B = np.linalg.norm(np.diff(R(np.linspace(p0, p1, 60), np.full(60, vm)), axis=0), axis=1).sum(); n = max(1, int(round(B/breite))); G = np.linspace(p0, p1, n+1); G[1:-1] += r.normal(0, .14, n-1)*(p1-p0)/n; hh = np.linalg.norm(R(np.array((p0+p1)/2), np.array(vu))-R(np.array((p0+p1)/2), np.array(vo)))
        for j in range(n):
            ue = .10*(p1-p0)/n; a, b = G[j]-ue, G[j+1]+ue; o = max(-.10 if v0 <= .021 else .005, vo-.30*(vu-vo)); F = lambda u, v, a=a, b=b, o=o, vu=vu: R(np.clip(a+(b-a)*u, .001, .999), o+(vu+.03-o)*v); N = lambda u, v, a=a, b=b, o=o, vu=vu: R.N(np.clip(a+(b-a)*u, .001, .999), o+(vu+.03-o)*np.minimum(v, 1.)); br = np.linalg.norm(F(np.array(1.), np.array(.7))-F(np.array(0.), np.array(.7)))
            platte(m, F, N, r, 'platte3' if r.random() < loch else ('platte1', 'platte2')[int(r.integers(0, 2))], br, hh*1.3, h=(h[0], h[1]+.05*(j % 2)), ton=ton*(.92+.14*i/reihen), tief=tief, nasen=nasen, beule=.10)
def esse(m, R, q, z, r, B=.86, H=1.55):
    """gluehendes Schmelzmaul in der Seitenwand: genieteter Eisenbogen, davor ausgelaufene Glut zwischen Kohlen"""
    p = np.array(R.seite(q, z)); n = A(q, 0, 0); o = R.wand(p, np.array(0.))*A(1, 0, 1); t = nrm(np.cross(up, n)); m.gruppe = 'ofen'; x0 = .16; arc = lambda a, b_, h_: np.stack([-np.cos(a)*b_, .20+np.sin(a)**.85*h_], -1)
    m.fl(lambda u, v: (lambda a: o+(a[..., 0]*v)[..., None]*t+(.2+(a[..., 1]-.2)*v)[..., None]*up+(x0+.02-.16*a[..., 1]*v)[..., None]*n)(arc(u*pi, B, H-.25)), 15, 4, 'glut', lambda u, v: (.5+.26*v*np.cos(u*pi), .75-.5*v*np.sin(u*pi)), aussen=n, ton=1.25)
    for i in range(7):
        a0, a1 = pi*i/7, pi*(i+1)/7; am = (a0+a1)/2; c = arc(np.array(am), B+.17, H-.10); d = nrm(-t*np.cos(am)+up*np.sin(am)*1.1); X = np.stack([nrm(np.cross(d, n)), d, n]); block(m, o+t*c[0]+up*c[1]+n*(x0+.02-.16*c[1]), X, (.31, .19, .20), r, r.uniform(.9, 1.15), .04, .02, insel='horn', boden=True)
    m.fl(lambda u, v: o+((u-.5)*(1.6+1.0*v)*(1+.12*np.sin(v*7+u*3)))[..., None]*t+(.40*(1-v)**1.2*(.6+.4*np.sin(u*pi))+.03*np.sin(u*19+v*11)+.04)[..., None]*up+(.12+v*1.35*(.7+.3*np.sin(u*pi)))[..., None]*n, 13, 8, 'glut', lambda u, v: (.03+.94*np.abs((u*2) % 2-1), .03+.94*v), aussen=up, ton=.95, minu=7, minv=4)
    for i in range(38): u, v = r.uniform(-.5, .5), r.uniform(0, 1.08)**.8; s = r.uniform(.07, .17); klumpen(m, o+t*u*(1.9+1.0*v)+n*(.2+1.35*v)+up*(.34*max(0, 1-v)+.07), s, r, r.uniform(.35, .75))
def vorderwand(m, R, r, h=3.0, b=1.72):
    """Stirnmauer mit breitem Tor, Eisenrahmen und dem grossen Amboss darueber"""
    S = lambda a, b_: R(np.where(np.asarray(a) < 0, .0005, .9995), np.abs(a)); m.gruppe = 'stirn'; z = ZV+.02; X = R.w(ZV)
    def f(u, v): a = -1+2*u; q = S(a, 0); y0 = np.where(np.abs(q[..., 0]) < b, h, 0.); yo = np.maximum(q[..., 1]-.03, y0+.01); y = y0+(yo-y0)*v; return np.stack([q[..., 0]*(1+.10*np.clip((R.y0-y)/R.y0, 0, 1)*(np.abs(q[..., 0]) > b)), y, z+.20*np.clip((R.y0+.6-y), 0, 3)], -1)
    m.fl(f, 41, 5, 'mauer', lambda u, v: (.5+(f(u, v)[..., 0])/BM*.49*.98*2/2, 1-.02-np.clip(f(u, v)[..., 1]/HM, 0, 1)*.95), aussen=V, ton=.95)
    m.gruppe = 'strebe'; m.rohr(lambda t: S(-.985+1.97*np.asarray(t), 0)+A(0, .06, .10), lambda v: .15+.02*np.sin(v*40), 6, 25, 'leiste', ton=.8, breit=.9)      # Eisenrand des Dachs
    for q in (-1, 1):                         # Mauerstuecke stehen neben dem Tor vor, Ecken mit Eisenschuh
        P0 = lambda y, x: A(q*x, y, z+.20*(R.y0+.6-y)); wandstueck(m, *(((-X-.05, z+.35), (-b-.45, z+.35)) if q < 0 else ((b+.45, z+.35), (X+.05, z+.35))), V, 0, R.y0+.25, r, r.uniform(0, BM), 1., an=.20, zieh=(1., 0) if q < 0 else (0, 1.))
        m.gruppe = 'deckstein'; tafel(m, [(q*(b+.45), R.y0+.25, z+.35), (q*(X+.05), R.y0+.25, z+.35), (q*(X+.05), R.y0+.30, z-.2), (q*(b+.45), R.y0+.30, z-.2)], 'stein', up, .9)
        m.gruppe = 'strebe'; e0, e1 = A(q*(X+.36), .02, z+.66), A(q*(X-.02), R.y0+.42, z+.34); nn = nrm(A(q*.8, .3, 1.)); balken(m, e0, e1, .29, .19, nn, r, .95, insel='leiste', wack=.03); balken(m, e0+nn*.04-up*.04, e0+(e1-e0)*.24+nn*.04, .36, .23, nn, r, .9, insel='leiste', wack=.03)
    zt = z+.55; m.gruppe = 'tor'; zi = zt-3.6
    tafel(m, [(-b-.35, 0, zi), (b+.35, 0, zi), (b+.35, h+.2, zi), (-b-.35, h+.2, zi)], 'dunkel', V, .9)
    for q in (-1, 1):
        x = q*(b+.10); tafel(m, [(x, 0, zt), (x, 0, zi), (x, h, zi), (x, h, zt)], 'dunkel', A(-q, 0, 0), 1.3)
        balken(m, (q*(b+.20), -.02, zt+.10), (q*(b+.14), h+.05, zt-.02), .27, .26, V, r, 1., insel='leiste', wack=.02); balken(m, (q*(b+.21), -.02, zt+.16), (q*(b+.20), .62, zt+.14), .36, .33, V, r, .95, insel='leiste', wack=.03)
    m.fl(lambda u, v: np.stack([(b+.3)*(2*u-1), .05+0*u, zi+(3.7)*v], -1), 7, 5, 'kohle', lambda u, v: (.02+.96*u, .02+.9*v), aussen=up, ton=.22)
    m.fl(lambda u, v: np.stack([(b+.05)*(2*u-1), .04+(.62+.10*np.sin(u*17+1))*(1-v)**1.5+.03*np.sin(u*31+v*13), zi+.1+(2.75+.25*np.sin(u*9+1)+.14*np.sin(u*21))*v], -1), 22, 9, 'glut', lambda u, v: (.02+.96*np.abs((u*3) % 2-1), .02+.96*v), aussen=up+V*.4, ton=1., minu=10, minv=4)
    for i in range(30): s = r.uniform(.07, .17); v = r.uniform(.2, 1.1); klumpen(m, A(r.uniform(-b, b), .08+.36*max(0, 1-v)**1.5, zi+.2+2.7*v), s, r, r.uniform(.3, .55))
    balken(m, (-b-.62, h+.28, zt+.02), (b+.62, h+.26, zt+.02), .30, .27, up, r, .95, insel='leiste', wack=.02)
    grosser_amboss(m, (.05, h+1.92, zt-.02), r, 1.06)
def kriegsfahne(m, p, r, mast=4.1):
    """zerfetztes Kriegsbanner: am Mast noch ganz, nach aussen drei ungleich lange Fetzen"""
    m.gruppe = 'mast'; m.rohr(lambda t: p+np.asarray(t)[..., None]*up*(mast+.5), lambda v: np.interp(v, [0, .80, .82, .87, .90, 1], [.085, .065, .12, .12, .06, .01]), 7, 9, 'leiste', breit=.9); m.gruppe = 'tuch'; D = A(np.cos(.15), 0, -np.sin(.15)); Q = A(np.sin(.15), 0, np.cos(.15)); o = p+up*mast
    for k, (y0, y1, L, fall, ph) in enumerate(((0., .62, 4.9, .55, 0.), (.50, 1.12, 3.5, .95, .5), (1.0, 1.75, 4.3, 1.5, .9))):
        xs = np.linspace(0, 1, 41); z0, z1 = [np.abs(r.normal(0, .07, 41))*np.linspace(.3, 1.6, 41) for _ in (0, 1)]; z0[:3] = z1[:3] = 0
        def f(u, v, y0=y0, y1=y1, L=L, fall=fall, ph=ph, z0=z0, z1=z1): b = (y1-y0)*(1-.72*u**1.5); q = y0+(y1-y0)*.5*u**1.5*.8+np.interp(u, xs, z0)*(1-v)+v*(b-np.interp(u, xs, z1)*.6); return o+D*((u*L*.95)[..., None])-up*(q+fall*u**1.6+.10*np.sin(u*8+ph)*u)[..., None]+Q*(.30*np.sin(u*6.5+ph)*u**.7+.07*np.sin(u*15+q*3)*u)[..., None]
        for s_ in (1, -1): m.fl(lambda u, v, f=f, s_=s_: f(u, v)+Q*.012*s_, 25, 4, 'wimpel', lambda u, v, y0=y0, y1=y1, L=L: (.004+.99*u*L/4.9, .02+.5*(y0+(y1-y0)*v)), aussen=Q*s_, ton=1.15, minu=13, minv=3)
def grosser_amboss(m, c, r, gr=1.):
    """zerschlagener Amboss: breite flache Bahn, zwei Hoerner, dicker Stock bis auf den Sturz"""
    m.gruppe = 'amboss'; c = A(*c); pr = np.array([(-2.75, .40, -.12, .10, .8), (-2.2, .46, .08, .28, .7), (-1.55, .50, .30, .50, .5), (-1.25, .54, .52, .66, .30), (0, .52, .58, .70, .26), (1.25, .54, .50, .68, .30), (1.6, .50, .30, .56, .35), (2.2, .47, .14, .44, .4), (2.55, .42, .04, .34, .45)]).T; vs = np.linspace(0, 1, pr.shape[1]); g = [lambda q, a=a: np.interp(q, vs, a) for a in pr]
    def f(u, v): w = 2*pi*u; e = g[4](v); y = np.sign(np.sin(w))*np.abs(np.sin(w))**e; z = np.sign(np.cos(w))*np.abs(np.cos(w))**e; yy = np.where(y > 0, y*g[1](v), y*g[2](v)); x = g[0](v); wob = .03*np.sin(x*5+w*2)+.02*np.sin(x*11-w*3)-.05*np.exp(-((x-.35+.2*np.sin(w))/.05)**2); return c+gr*np.stack([x+0*w, yy+wob, z*g[3](v)+wob], -1)
    L = lambda v: .015+.97*(g[0](v)+2.75)/5.3
    for k, (y0, y1, aus_) in enumerate(((.497, .003, up), (.997, .503, A(0, 0, -1)), (.997, .503, -up), (.503, .997, A(0, 0, 1)))):       # Bahn, Rueckseite, Unterseite, Vorderwange: harte Laengskanten wie geschmiedet
        m.fl(lambda u, v, k=k: f(.125+.25*(k+u), v), 7, 23, 'amb', lambda u, v, y0=y0, y1=y1: (L(v), y0+(y1-y0)*u), aussen=aus_, ton=.90 if k == 0 else 1.15, minu=4, minv=10)
    for q, s_ in ((0., -1), (1., 1)): m.fl(lambda u, v, q=q: f(u, 0*v+q)*(1-v)[..., None]+(c+gr*g[0](np.array(q))*A(1, 0, 0))*v[..., None], 21, 2, 'horn', lambda u, v: (.5+.2*(1-v)*np.cos(2*pi*u), .5+.3*(1-v)*np.sin(2*pi*u)), aussen=A(s_, 0, 0), ton=.9, klein=True)
    pw = lambda a, e: np.sign(a)*np.abs(a)**e
    m.fl(lambda u, v: (lambda w, b: c+gr*np.stack([pw(np.cos(w), .35)*np.interp(b, [0, .3, .65, 1], [1.30, 1.0, 1.02, 1.35]), -.25-1.20*b, pw(np.sin(w), .35)*np.interp(b, [0, .3, .65, 1], [.60, .44, .46, .62])], -1))(2*pi*u, v), 21, 7, 'horn', lambda u, v: (.1+.6*np.abs(u*2-1), .08+.8*v), innen=lambda u, v: c+gr*(-.25-1.2*v)[..., None]*up, ton=1.1, minu=11)
def vorderpfeiler(m, r, q, z=4.35, hoch=4.05):
    """schwerer Eisenkeil neben dem Tor, lehnt sich mit gerader Kante an den Amboss; keine Beine. Fuss bleibt bei 5,5 m + halbe Soldatenbreite um die Mitte, sonst laufen Soldaten hindurch"""
    m.gruppe = 'pfeilereisen'; u0, o0 = A(q*3.03, -.42, z+.02), A(q*2.52, hoch+.1, z-.62); d = nrm(o0-u0); s = A(1, 0, 0); s = nrm(s-d*(s@d)); n = np.cross(s, d); n = n if n[2] > 0 else -n; E = lambda t, i: (u0+(o0-u0)*t)+[(-1, -1), (1, -1), (1, 1), (-1, 1)][i][0]*s*(.64-.24*t)+[(-1, -1), (1, -1), (1, 1), (-1, 1)][i][1]*n*(.52-.18*t)
    ph = r.uniform(0, 6); au = (-n, s, n, -s)
    for i in range(4):
        j = (i+1) % 4; m.fl(lambda u, v, i=i, j=j: (lambda P: P+au[i]*(.05*np.sin(u*3.1)*np.sin(v*9+ph)*np.sin(u*pi))[..., None])(np.stack([(1-u)*(E(0, i)[k]*(1-v)+E(1, i)[k]*v)+u*(E(0, j)[k]*(1-v)+E(1, j)[k]*v) for k in range(3)], -1)), 5, 9, 'pfeiler', lambda u, v, i=i: (.015+.97*v, (.0 if i % 2 else .5)+.003+.494*u), aussen=au[i], ton=1.5)
    m.fl(lambda u, v: ((1-u)*(1-v))[..., None]*E(1, 0)+(u*(1-v))[..., None]*E(1, 1)+(u*v)[..., None]*E(1, 2)+((1-u)*v)[..., None]*E(1, 3), 2, 2, 'horn', lambda u, v: (.2+.3*u, .2+.3*v), aussen=d, ton=1.3)
    for t in (.17, .70):
        for i in range(4): j = (i+1) % 4; k = au[i]*.05; balken(m, E(t, i)+k-(E(t, j)-E(t, i))*.04, E(t+.015, j)+k+(E(t, j)-E(t, i))*.04, .20, .07, au[i], r, .95, insel='leiste', wack=.015)
def glutloch(m, p, n, r, R):
    """ausgebranntes Loch: unregelmaessiger Eisenrand, dahinter Glut"""
    m.gruppe = 'loch'; n = nrm(n); t = nrm(np.cross(up, n)); b = np.cross(n, t); ph = r.uniform(0, 6); el = r.uniform(.75, 1.2); K = lambda a: 1+.12*np.sin(2*a+ph)+.07*np.sin(3*a+ph*2); C = lambda a, k: p+(np.cos(a)*K(a)*R*k*el)[..., None]*t+(np.sin(a)*K(a)*R*k)[..., None]*b
    m.fl(lambda u, v: C(2*pi*u, v)+n*.035, 11, 2, 'glut', lambda u, v: (.5+.3*v*np.cos(2*pi*u), .5+.3*v*np.sin(2*pi*u)), aussen=n, ton=1.1); m.rohr(lambda q: C(2*pi*np.asarray(q), 1.08)+n*.04, lambda v: .055+.015*np.sin(v*2*pi*2+ph), 5, 11, 'horn', ton=1.05)
def turm4(m, R, r):
    """hoher, nach vorn geneigter Schmiedeturm aus Basalt, oben Plattenkappe, hinten die laengste Maehne"""
    K = spl([A(0, 3.4, -3.75), A(.15, 6.4, -3.75), A(.45, 9.4, -3.05), A(.80, 12.0, -1.6)]); bx = lambda b: np.interp(b, [0, .35, .7, .86, 1], [2.60, 2.05, 1.62, 1.42, .72]); bz = lambda b: np.interp(b, [0, .35, .7, .86, 1], [1.95, 1.75, 1.50, 1.34, .68])
    def S(a, b):
        a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); w = a*pi; s_, c_ = np.sin(w), np.cos(w); e = .52; k = K(b); return k+np.stack([bx(b)*np.sign(s_)*np.abs(s_)**e, 0*b, bz(b)*np.sign(c_)*np.abs(c_)**e], -1)
    m.gruppe = 'turm'; H_ = 8.6
    for i in range(4):
        for l in range(2): m.fl(lambda u, v, i=i, l=l: S(-1+(i+u)/2+.25, (l+v)/2), 11, 6, 'mauer', lambda u, v, i=i, l=l: (.02+.60*u+.17*(i % 3), .985-.93*v), innen=lambda u, v, l=l: K((l+v)/2), ton=1.)
    N_ = nahe(S); AN_ = lambda a, b: (lambda n, d: n*(1 if n@d > 0 else -1))(N_(np.array(a), np.array(b)), S(np.array(a), np.array(b))-K(np.array(b)))
    for a in (-.75, -.25, .25, .75):          # Eckbaender
        m.gruppe = 'strebe'; P = [S(np.array(a), np.array(t)) for t in np.linspace(.05, .80, 4)]
        for i in range(3): n = nrm(P[i]-K(np.array(.05+.25*i)))*A(1, 0, 1); balken(m, P[i]+n*.02, P[i+1]+n*.02, .22, .12, n, r, .95, insel='leiste', wack=.02)
    for a, b, g in ((.13, .44, .25), (.05, .57, .13), (.38, .57, .15), (.57, .45, .25), (.63, .56, .10), (-.41, .53, .24), (-.61, .45, .15), (-.35, .42, .12)): glutloch(m, S(np.array(a), np.array(b)), AN_(a, b), r, g*1.25)
    T = (.72, .84, .94, 1.0)                  # Plattenkappe in drei Reihen, tropft weit herab
    for i in range(2):
        n = (7, 6)[i]; o = r.uniform()
        for j in range(n):
            a0, a1 = -1+2*(j+o)/n-.05, -1+2*(j+1+o)/n+.05; bu, bo = T[i]+(.045*r.normal() if i == 0 else 0), min(1., T[i+1]+.05); am = ((a0+a1)/2+1) % 2-1; bu -= .10*(abs(am) > .6)*(i == 0); F = lambda u, v, a0=a0, a1=a1, bu=bu, bo=bo: S(a0+(a1-a0)*u, bo+(bu-bo)*v)
            def N(u, v, a0=a0, a1=a1, bu=bu, bo=bo): a = a0+(a1-a0)*u; b = np.clip(bo+(bu-bo)*v, .01, .99); n_ = N_(a, b); d = S(a, b)-K(b); return n_*np.where((n_*d).sum(-1) < 0, -1, 1)[..., None]
            platte(m, F, N, r, ('platte1', 'platte2')[int(r.integers(0, 2))], np.linalg.norm(F(np.array(1.), np.array(.5))-F(np.array(0.), np.array(.5))), 1.7, h=(.06, .34+.07*(j % 2)) if i == 0 else (-.08, -.02), tief=.55 if i == 0 else .2, nasen=5)
    k1 = K(np.array(1.)); ax = nrm(k1-K(np.array(.96))); e1 = nrm(np.cross(ax, V)); e1 = e1 if e1[0] > 0 else -e1; e2 = nrm(np.cross(e1, ax)); m.gruppe = 'platte'
    spitze = k1+ax*1.65-V*.55+A(.30, 0, 0)                          # krummer Hut aus fuenf langen, uebereinander geschlagenen Platten
    for i, w0 in enumerate((.3, 1.75, 2.9, 4.1, 5.3)):
        br_ = 1.55+.12*(i % 2)
        def F(u, v, w0=w0, i=i): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); w = w0+(u-.5)*1.75; q = v*(1+.05*np.sin(i*2.)); return spitze*(1-q)[..., None]+(k1-ax*(.95+.12*(i % 3)))*q[..., None]+((1.98*np.cos(w))[..., None]*e1+(1.88*np.sin(w))[..., None]*e2)*(q**.80)[..., None]+ax*(.03*i)
        def NN_(u, v, F=F): e = 1e-3; u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); v = np.clip(v, .05, 1); n = nrm(np.cross(F(u+e, v)-F(u-e, v), F(u, v+e)-F(u, v-e))); d = F(u, v)-k1; return n*np.where((n*d).sum(-1) < 0, -1, 1)[..., None]
        platte(m, F, NN_, r, ('platte1', 'platte2')[i % 2], br_, 2.2, h=(.05, .20), tief=.45, nasen=4)
    for i, b_ in enumerate((.05, .16, .29, .42, .55)):                      # Plattenbahn am Ruecken herab
        for q in ((-1.5, .5, -.5, 1.5) if i % 2 == 0 else (-1, 1, 0)):              # schmale Platten, versetzt wie Schuppen
            am = 1+.185*q+.02*r.normal(); hw = .118+.012*r.normal(); a0, a1 = am-hw, am+hw; F = lambda u, v, a0=a0, a1=a1, b_=b_: S(a0+(a1-a0)*u, np.maximum(b_+.25-.25*v, .001))
            def N(u, v, a0=a0, a1=a1, b_=b_): a = a0+(a1-a0)*u; b = np.clip(b_+.25-.25*v, .01, .99); n_ = N_(a, b); d = S(a, b)-K(b); return n_*np.where((n_*d).sum(-1) < 0, -1, 1)[..., None]
            platte(m, F, N, r, ('platte1', 'platte2')[i % 2], 1.75, 2.1, h=(.08+.03*i+.05*(abs(q) < 1), .34+.04*i+.09*(abs(q) < 1)), tief=.55, nasen=3)
    for q in (-1, 1):                                                  # Maehne in zwei Reihen, zur Seite und nach hinten
        dornen(m, [S(np.array(1+q*r.uniform(.13, .29)), np.array(b_)) for b_ in r.permutation(np.linspace(.14, .97, 17))], r, lambda t: 1.5+.75*np.sin(t*pi)+.3*t, .25, (-q*.42, .55, -.72), .24)
    dornen(m, [S(np.array(1+.05*r.normal()), np.array(b_)) for b_ in np.linspace(.72, 1., 8)], r, lambda t: 1.9+0*t, .27, (0, .62, -.78), .10)
    dornen(m, [k1+A(r.normal(0, .22), .55-.5*t, -.7-.7*t) for t in np.linspace(0, 1, 11)], r, lambda t: 1.35+.6*t, .30, (0, .60, -.80), .14)
    schlot(m, float(k1[0])+.62, float(k1[2])-.55, float(k1[1])-.3, float(k1[1])+3.1, r, .50, (.35, -.10), 3)
    kf = K(np.array(.52)); schlot(m, float(kf[0])-1.95, float(kf[2])-.15, float(kf[1])-1.0, float(kf[1])+2.1, r, .36, (-.25, .15), 3); balken(m, kf+A(-1.2, .35, -.1), kf+A(-2.2, .30, -.1), .10, .34, up, r, 1., insel='leiste'); balken(m, kf+A(-1.2, 1.25, 0.), kf+A(-2.2, 1.2, 0.), .10, .34, up, r, 1., insel='leiste')
    kriegsfahne(m, A(float(k1[0])-.35, float(k1[1])+.2, float(k1[2])-1.0), r); return S, K
def maehne(m, R, r, z0, z1, n, lang, dick=.24):
    """eine Reihe langer schwarzer Dornen auf dem First, nach hinten gestrichen"""
    Z = np.linspace(z0, z1, n); P = [R(np.array(R.seite((-1)**k, z)), np.array(.012+.022*r.random()))+up*.05 for k, z in enumerate(Z)]
    for q in (0, 1): dornen(m, P[q::2], r, lang, dick, ((.5, -.45)[q], 1.0, -.50), .16)
def kettenweg(m, R, r, q, wege, ab=.36, l=.62, dick=.085):
    """schwere Kette, die dem Dach folgt: Punkte (z, v)"""
    W = np.array(wege, float); T = np.r_[0, np.cumsum(np.hypot(*(np.diff(W, axis=0)*A(1, 3.5)).T))]; T /= T[-1]; f = [PchipInterpolator(T, W[:, i]) for i in (0, 1)]
    def C(t): t = np.asarray(t, float); z, v = f[0](t), f[1](t); p = np.where(z > R.zh, R.seite(q, z), R.seite(q, z)); return R(p, v)+R.N(p, v)*ab
    spannkette(m, C, r, l, dick, 1.15)
    for t in (0., 1.):                        # Haken, an denen die Kette haengt
        c = C(np.array(t)); p = R.seite(q, float(f[0](t))); n = R.N(np.array(p), np.array(float(f[1](t)))); m.gruppe = 'kette'; balken(m, c-n*.55, c+n*.22, .17, .17, nrm(np.cross(n, up)+1e-6), r, .9, insel='leiste', wack=.02); block(m, c+n*.22, np.stack([nrm(np.cross(n, up)), n, np.cross(nrm(np.cross(n, up)), n)]), (.20, .07, .20), r, 1., .04, .02, insel='horn', boden=True)
from scipy.interpolate import PchipInterpolator
def rumpf(st):
    if st == 1: return Rumpf(-1.6, 2.6, lambda z: 4.10+.22*np.sin(np.clip((ZV-z)/6, 0, 1)*pi), lambda z: np.interp(z, [-1.8, -.4, 1.2, ZV], [3.0, 3.15, 2.85, 2.1]), 2.05)
    H4 = 4.2 if st == 3 else 4.75
    return Rumpf(-3.1, 3.0, lambda z: 4.15+.32*np.sin(np.clip((ZV-z)/7, 0, 1)*pi/2), lambda z: PchipInterpolator([-3.4, -2.6, -.9, .6, 2.0, ZV+.1], [H4, H4, 3.6, 3.2, 2.95, 2.1])(np.clip(z, -3.4, ZV+.1)), 2.15)
def bau(st):
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(410+st); R = rumpf(st); hi = .5; bogen = R.bog/R.U
    grundplatten(m, R); mauerkranz(m, R, r); vorderwand(m, R, np.random.default_rng(77)); platz(m, -1.8, 1.8, 3.6, 5.6)
    # Tuch: seitlich bis fast zum First, hinten nur ein breiter Saum, dort liegt Eisen frei
    rand = lambda p: np.exp(-(np.abs(p-hi)/(bogen*.44))**4); oben = lambda p: .045+.47*rand(p)+.012*np.sin(p*R.U*3); F = grosses_tuch(m, R, r, oben)
    deckplatten(m, R, r, hi-bogen*.47, hi+bogen*.47, .10, .55, 3 if st == 1 else 4, 1.45, h=(.18, .40))                          # Rueckseite: Platten in Reihen
    for q in (-1, 1): a, b = sorted((R.seite(q, ZV+.02), R.seite(q, 1.9 if st > 1 else 2.25))); deckplatten(m, R, r, a, b, -.03, .33 if st > 1 else .24, 2 if st > 1 else 1, 1.25, h=(.20, .42+.05*q), tief=.55)     # vorn auf dem First
    for q in (-1, 1): a, b = sorted((R.seite(q, 2.0), R.seite(q, -.6 if st == 1 else -2.4))); deckplatten(m, R, r, a, b, -.03, .095, 1, 1.0, h=(.12, .24))      # Eisen auf dem First
    n = 9 if st == 1 else 11
    for i in range(n):
        p = (i+.5)/n; z = float(R.achse(np.array(p))[0])
        if st > 1 and p > .5 and abs(float(R.wand(np.array(p), np.array(0.))[2])-(-.35)) < 1.25: p += .035 if float(R.wand(np.array(p), np.array(0.))[2]) < -.35 else .0; p = min(p, .97)
        eisenband(m, R, p, r)
    schlackesaum(m, R, r, 105 if st == 1 else 130)
    if st == 1:
        maehne(m, R, r, 2.35, -.3, 17, lambda t: .95+.55*np.sin(t*pi)**.8)
        for q in (-1, 1): a, b = sorted((R.seite(q, -.35), R.seite(q, -1.75))); deckplatten(m, R, r, a, b, -.03, .30, 2, 1.2, h=(.2, .38))
        schlot(m, .10, -1.35, 4.7, 7.5, r, .50, (.10, -.12), 3)
    else:
        esse(m, R, 1, -.35, r); maehne(m, R, r, 2.35, .25, 14, lambda t: .95+.5*np.sin(t*pi)**.8)
        schlot(m, .15, -.55, 5.2, 8.15, r, .46, (.12, .05), 3)
        for q, w in ((1, ((.9, .02), (.4, .30), (-.5, .72), (-1.7, .86), (-2.9, .60))), (-1, ((.9, .02), (.2, .36), (-.9, .74), (-2.0, .80), (-3.0, .52)))): kettenweg(m, R, r, q, w)
        if st == 2:
            for q in (-1, 1): a, b = sorted((R.seite(q, -1.6), R.seite(q, -3.1))); deckplatten(m, R, r, a, b, -.03, .34, 2, 1.4, h=(.2, .42), tief=.5)
            schlot(m, .05, -3.0, 6.6, 9.7, r, .54, (.10, -.10), 3)
        else:
            schlot(m, -1.35, .75, 4.7, 7.3, r, .40, (-.25, .1), 3); turm4(m, R, r); [vorderpfeiler(m, r, q) for q in (-1, 1)]
            for q, w in ((1, ((1.7, .03), (1.2, .30), (.2, .62), (-1.2, .70), (-2.1, .42))), (-1, ((1.6, .03), (1.0, .34), (0., .60), (-1.3, .66), (-2.1, .40)))): kettenweg(m, R, r, q, w, .42)
    saum = [tuple(R.wand(np.array(p), np.array(0.))[[0, 2]]) for p in np.linspace(.02, .98, 16)]+[(4.4, 4.8), (-4.4, 4.8)]
    erdsaum(m, saum, r, 1.1, .12); return fertig(m), dict(nr=st)
if __name__ == '__main__':
    from collections import Counter
    for st in map(int, sys.argv[1:] or (1, 2, 3)):
        m, _ = bau(st); d = m.spiel(); print(st, [len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2)); c = Counter()
        for q in m.p: c[q['teil']] += q['nu']*q['nv']
        print(dict(c))
