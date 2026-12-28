"""Die gefallene Kaserne: gebrochene Mauern, umgestuerzte und abgebrochene Stosszaehne, zerrissenes Segel, gebrochener Mast."""
from duene import *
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
    s = r.uniform(.1, .3)
    while s < L-.15:                               # Steine, die auf der Bruchkante sitzen
        h = float(stufe(np.array(s))); X = np.stack([t, up, n]); w = r.uniform(.20, .32); hh = r.uniform(.10, .17); m.gruppe = 'bruch'; block(m, P+s*t-n*r.uniform(.05, dick*.7)+up*(h+hh*.45)+n*((ymax-h)*an*.6), drehe((0, 1, 0), r.normal(0, .16)).T@X if 0 else X, (w, hh, r.uniform(.20, .30)), r, r.uniform(.92, 1.12), .035, .03, bruch=.3); s += w*2*r.uniform(1.0, 1.9)
    for u, y in scharten:
        if y+.45 < float(stufe(np.array(u*L))): scharte(m, P+t*L*u+n*((ymax-y)*an+.004)+up*y, t, n, r)
def teilzahn(m, K, R, r, a, b, ton=1., baender=(), sockel=False, bruch=(False, True)):
    """Stueck eines Stosszahns von a bis b, Bruchenden gezackt und hohl"""
    m.gruppe = 'zahn'; ph = r.uniform(0, 6); Q = lambda v: K(a+(b-a)*np.asarray(v)); RR = lambda v: R*ZR(a+(b-a)*np.asarray(v)); T = np.linspace(0, 1, 97); D = nrm(np.gradient(Q(T), axis=0)); e = nrm(np.cross(D[0], A(.31, .2, .93))); EE = []
    for d in D: e = nrm(e-d*(e@d)); EE.append(e)
    EE = np.array(EE); B = np.cross(D, EE); ip = lambda W, t: np.stack([np.interp(t, T, W[:, i]) for i in range(3)], -1); L = np.linalg.norm(np.diff(Q(T), axis=0), axis=1).sum(); zack = lambda u: .16+.13*np.sin(u*2*pi*2+ph)+.10*np.abs(((u*7+ph) % 1)*2-1)+.06*np.sin(u*2*pi*5+ph*2)
    def f(u, v, innen=False):
        lo = zack(u)/L*R*2 if bruch[0] else 0*u; hi = 1-zack(u)/L*R*2 if bruch[1] else 0*u+1; w = lo+(hi-lo)*v; rr = RR(w)*(.52 if innen else 1.); g = 2*pi*u; return Q(w)+(ip(EE, w)*np.cos(g)[..., None]+ip(B, w)*np.sin(g)[..., None])*rr[..., None]
    uv = lambda u, v: (u, (1-(a+(b-a)*v))*.998+.001); m.fl(f, 29, max(6, int(22*(b-a))+3), 'zahn', uv, innen=lambda u, v: Q(v), ton=ton, minu=8)
    for j, an_ in enumerate(bruch):
        if an_:
            tief = .26*R/L*2
            def g(u, v, j=j): c = v*tief*2.2; p = f(u, c if j == 0 else 1-c); q = f(u, c if j == 0 else 1-c, True); k = np.clip(v*4, 0, 1)[..., None]; return p*(1-k)+q*k
            m.fl(g, 29, 5, 'zahn', lambda u, v: (u, .30+.10*v), aussen=(D[0]*-1 if j == 0 else D[-1]), ton=.86, minu=8)
            c = .5*tief if j == 0 else 1-.5*tief; c = np.clip(c+(tief*1.4 if j == 0 else -tief*1.4), 0, 1); m.rohr(lambda t, c=c: Q(np.array(c))+np.asarray(t)[..., None]*D[0 if j == 0 else -1]*.004, lambda v, c=c: float(RR(np.array(c)))*.56*(1-np.asarray(v)*.98), 14, 1, 'dunkel')
    if sockel: q = .115*5.2/6; m.gruppe = 'sockel'; m.rohr(lambda v: K(np.asarray(v)*q*1.05), lambda v: R*1.02+.075-.02*np.asarray(v), 20, 5, 'leder', ton=.95); ring(m, K, R, q, q+.054, r, .075)
    for c in baender: ring(m, K, R, c, c+.05, r, .05, ton=.8)
def bau():
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(177); L = lambda *hs: (lambda s, h=np.array(hs, float): None)
    H = lambda laenge, *hs: lin(np.linspace(0, laenge, len(hs)), hs); V, HI, LI, RE = [RI[k][1] for k in 'vhlr']
    m.fl(lambda u, v: np.stack([(u*2-1)*5.3, .01+0*u, -5.6+10.9*v], -1), 2, 2, 'sand', lambda u, v: (.02+.96*u, .02+.96*v), aussen=up, ton=.8); m.fl(lambda u, v: np.stack([(u*2-1)*4.3, .04+0*u, -4.6+9.4*v], -1), 5, 5, 'boden', lambda u, v: (.02+.96*u, .02+.96*v), aussen=up, ton=.75)
    # Umfassung
    bruchwand(m, (-4.35, 3.85), (-1.5, 3.85), V, H(2.85, 1.9, 1.1, 1.7), r); bruchwand(m, (1.5, 3.85), (4.35, 3.85), V, H(2.85, 1.2, .7, .9), r)
    bruchwand(m, (4.35, -4.7), (-4.35, -4.7), HI, H(8.7, 2.1, 1.5, 2.7, 3.3, 2.3, 1.2, 2.2), r, scharten=[(.44, 1.9), (.50, 1.9), (.56, 1.9)])
    bruchwand(m, (-4.35, -4.7), (-4.35, 3.85), LI, H(8.55, 2.5, 1.5, 2.2, 2.4, 1.1, 1.6), r, scharten=[(.44, 1.45)]); bruchwand(m, (4.35, 3.85), (4.35, -4.7), RE, H(8.55, .8, .6, 1.2, .9, 1.3, 2.3), r)
    # Eckbastionen, verschieden hoch
    for x0, x1, z0, z1, h in ((-4.65, -2.75, 2.5, 4.2, (2.5, 1.7, 1.3, 2.2)), (2.75, 4.65, 2.5, 4.2, (1.3, .9, .7, 1.1)), (-4.75, -3.0, -5.15, -3.55, (2.4, 3.2, 2.9, 2.6)), (3.0, 4.75, -5.15, -3.55, (1.6, 2.3, 2.6, 1.8))):
        w, d = x1-x0, z1-z0; bruchwand(m, (x0, z1), (x1, z1), V, H(w, h[0], h[1]), r, .4, scharten=[(.42, 1.5), (.56, 1.5)]); bruchwand(m, (x1, z1), (x1, z0), RE, H(d, h[1], h[2]), r, .4); bruchwand(m, (x1, z0), (x0, z0), HI, H(w, h[2], h[3]), r, .4, scharten=[(.44, 1.6), (.58, 1.6)]); bruchwand(m, (x0, z0), (x0, z1), LI, H(d, h[3], h[0]), r, .4)
    # Torbau: linker Pfeiler steht mit Bogenansatz, rechter gebrochen
    bruchwand(m, (-2.2, 5.05), (-1.10, 5.05), V, H(1.1, 3.5, 3.0), r, 1.2); bruchwand(m, (-1.10, 5.05), (-1.10, 3.7), RE, H(1.35, 3.0, 2.4), r, .5); bruchwand(m, (-2.2, 3.6), (-2.2, 5.05), LI, H(1.45, 2.6, 3.5), r, .4)
    bruchwand(m, (1.10, 5.05), (2.2, 5.05), V, H(1.1, 1.5, 1.1), r, 1.2); bruchwand(m, (2.2, 5.05), (2.2, 3.6), RE, H(1.45, 1.1, 1.4), r, .4); bruchwand(m, (1.10, 3.7), (1.10, 5.05), LI, H(1.35, 1.1, 1.5), r, .5)
    m.gruppe = 'bogen'                             # Keilsteine: links haengen noch fuenf, rechts liegen sie davor
    for i in range(9):
        y = .26*i+.25; x = -TG-.12
        if y > TK: x += .5*((y-TK)/1.2)**1.4
        if y < 2.75: block(m, (x, y, 5.20), drehe((0, 0, 1), 0 if y < TK else -.3).T, (.14, .128, .16), r, r.uniform(1., 1.12), .03, .01, boden=True)
    for x, z, w in ((.2, 5.75, .4), (.75, 5.55, 1.2), (-.35, 6.0, 2.1), (1.0, 6.05, .1)): block(m, (x, .14, z), drehe((0, 1, 0), w).T, (.16, .13, .17), r, 1.05, .03, .015, boden=True)
    # Bergfried: hoher, aufgerissener Stumpf
    for (p, q, n, h, sc) in (((-1.6, -1.0), (1.6, -1.0), V, (3.0, 1.9, 1.0), [(.2, 2.0)]), ((1.6, -1.0), (1.6, -3.7), RE, (1.0, 1.8, 2.9), []), ((1.6, -3.7), (-1.6, -3.7), HI, (2.9, 3.6, 4.1), [(.7, 3.0)]), ((-1.6, -3.7), (-1.6, -1.0), LI, (4.1, 3.7, 3.0), [(.3, 2.6), (.45, 2.6)])): l = np.hypot(p[0]-q[0], p[1]-q[1]); bruchwand(m, p, q, n, H(l, *h), r, .5, scharten=sc)
    m.gruppe = 'dach'; m.fl(lambda u, v: np.stack([-1.5+3.*u, 1.1+.35*np.sin(u*5+v*3)-.8*u*v, -3.6+2.5*v], -1), 7, 7, 'boden', lambda u, v: (.2+.6*u, .2+.5*v), aussen=up, ton=.7)
    # Zaehne: zwei Stuempfe, einer steht gebrochen, zwei liegen
    Kv = zahnkurve(*ZAEHNE['vorn'][:3], ZAEHNE['vorn'][1][1]); Kh = zahnkurve(*ZAEHNE['hinten'][:3], ZAEHNE['hinten'][1][1]); Km = zahnkurve(*ZAEHNE['mitte'][:3], ZAEHNE['mitte'][1][1]); sp = np.diag([-1., 1, 1])
    teilzahn(m, Kv, .71, r, 0., .30, sockel=True); m.M = (sp, A(0, 0, 0)); teilzahn(m, Kv, .71, r, 0., .66, sockel=True); teilzahn(m, Kh, .82, r, 0., .44, sockel=True); m.M = None
    teilzahn(m, Km, .77, r, 0., .22, sockel=True); teilzahn(m, Kh, .82, r, 0., .24, sockel=True)
    def lege(K, R, a, b, mitte, richtung, dreh, bd=(), br=(True, False)):
        """Zahnstueck hinlegen: Sehne in Richtung, Bogen flach"""
        p, q = K(np.array(a)), K(np.array(b)); d = nrm(q-p); c = K(np.array((a+b)/2)); s = nrm((c-(p+q)/2)-d*((c-(p+q)/2)@d)); X0 = np.stack([d, s, np.cross(d, s)]); z = nrm(A(*richtung)); y = nrm(np.cross(up, z)); y = nrm(y*np.cos(dreh)+np.cross(z, y)*np.sin(dreh)); X1 = np.stack([z, y, np.cross(z, y)]); M = X1.T@X0; m.M = (M, A(*mitte)-M@((p+q)/2)); teilzahn(m, K, R, r, a, b, baender=bd, bruch=br); m.M = None
    lege(Kh, .82, .30, 1., (1.6, 1.35, 1.35), (.93, -.10, .36), .25, (.52,)); lege(Kv, .71, .36, 1., (4.2, .48, 5.35), (-.95, -.05, .30), .1); lege(Km, .77, .30, 1., (-3.6, 1.55, .2), (.35, .16, -.92), .4, (.46,))
    # Segel, zerrissen ueber Schutt und Zahn
    zz = zausel(r, 61, .22, 9); segel(m, (A(-2.6, 1.75, .3), A(.6, 2.15, .2), A(.9, .55, 3.2), A(-2.2, .45, 2.9)), .30, r, ton=.82, zer=lambda u: zz(u)*(.80+.16*np.sin(u*11+1)))
    banner(m, -1.70, 2.75, 5.10, r, l=1.7, b=.72, ton=.85, an=.02)
    # gebrochener Mast mit Fahne
    m.gruppe = 'mast'; q0, q1 = A(-.1, 3.05, -2.2), A(2.9, 1.45, .35); m.rohr(lambda t: q0+np.asarray(t)[..., None]*(q1-q0), lambda v: .085-.02*v, 9, 5, 'holz'); d = nrm(q1-q0); m.rohr(lambda t: q1+np.asarray(t)[..., None]*d*.42, lambda v: np.interp(v, [0, .15, .35, 1], [.06, .115, .10, .006]), 9, 6, 'bronze', ton=1.3)
    s2 = nrm(A(.45, 0, -.95)); m.gruppe = 'tuch'; zf = zausel(r, 41, .30, 6)
    def F(u, v, d_=0.): w = v*zf(u); p = q1-d*(.15+1.75*u)[..., None]+s2*(w*2.3)[..., None]; fall = np.minimum(1.35, 1.9*w**1.3); return p-up*(fall*(.75+.1*np.sin(u*6)))[..., None]+up*(.09*np.sin(w*9+u*3)*w+d_)[..., None]
    for d_, au, tn in ((0., up, .9), (-.02, -up, .6)): m.fl(lambda u, v, d_=d_: F(u, v, d_), 17, 17, 'flagge', lambda u, v: (.01+.97*v*zf(u), .01+.98*u), aussen=au, ton=tn, minu=6, minv=6)
    # Schutt: Haufen an den Mauern, grosse Stuecke davor
    for (cx, cz, n, w, g, hoch) in ((0, -.3, 26, 1.7, .50, .55), (3.2, .6, 20, 1.2, .46, .35), (-3.1, 2.0, 14, .9, .40, .3), (.6, 4.4, 16, .9, .38, .25), (2.2, -3.4, 14, 1., .45, .4), (-2.7, -3.0, 14, .9, .42, .35)):
        for i in range(n): a, b = r.normal(0, 1, 2); q = np.exp(-(a*a+b*b)*.7); brocken(m, r, cx+a*w*.75, cz+b*w*.75, g*r.uniform(.5, 1.15), hoch*q)
    for x, z, g in ((5.3, 1.7, .42), (5.45, -1.6, .34), (-5.35, .4, .42), (-5.3, 3.0, .32), (3.5, -5.65, .4), (-1.4, -5.6, .36), (.6, -5.7, .3), (-3.2, 5.0, .34), (2.7, 6.1, .30), (-1.6, 5.9, .26), (5.2, 3.6, .38)): brocken(m, r, x, z, g, -.03)
    sandsaum(m, [(-2.4, 5.35), (-2.35, 4.6), (-4.95, 4.45), (-5.05, 1.2), (-5.0, -2.4), (-5.05, -5.35), (5.05, -5.35), (5.0, -2.4), (5.05, 1.2), (4.95, 4.45), (2.35, 4.6), (2.4, 5.35), (1.1, 5.25), (-1.1, 5.25)], r, .95, .42)
    return fertig(m), dict(nr=3)
if __name__ == '__main__': m, _ = bau(); d = m.spiel(); print([len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
