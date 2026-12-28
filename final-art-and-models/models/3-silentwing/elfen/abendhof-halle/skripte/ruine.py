"""Der gefallene Bau: Sockel mit Luecken, gebrochene Waende, gesplitterte Staemme, Blaetter und Krone am Boden."""
from halle import *
def drehe(achse, w):
    a = nrm(A(*achse)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(w)*K+(1-np.cos(w))*K@K
def von_nach(n, z):
    n, z = nrm(n), nrm(A(*z)); a = np.cross(n, z); l = np.linalg.norm(a); return np.eye(3) if l < 1e-6 else drehe(a, np.arctan2(l, n@z))
def blatt_am_boden(m, s, r, lage, ziel, normale, gier, ton=.95):
    """ein Dachblatt, das heruntergefallen ist: Mitte auf ziel, Oberseite zeigt nach normale"""
    f = blattform(s, lage, 'vorn', r, frei=True); q = np.array(.5); e = .02; c = f(q, q); n = np.cross(f(q+e, q)-f(q-e, q), f(q, q+e)-f(q, q-e)); n = n if n@A(0, .6, 1) > 0 else -n
    R = drehe((0, 1, 0), gier)@von_nach(n, (0, 1, 0)); R = von_nach(A(0, 1, 0), normale)@R; m.M = (R, A(*ziel)-R@c); blatt(m, s, lage, 'vorn', r, ton=ton, frei=True); m.M = None
def ast_am_boden(m, P, w, r, n=3):
    """gebrochener Stamm aus mehreren Straengen, an beiden Enden gesplittert"""
    m.gruppe = 'stamm'; K = spl(P); d = nrm(K(1.)-K(0.)); e = nrm(np.cross(d, up)); b = np.cross(e, d)
    for k in range(n):
        a0, a1 = r.uniform(0, .12), r.uniform(.86, 1.); ph = 2*pi*k/n+r.uniform(-.3, .3)
        def S(t, a0=a0, a1=a1, ph=ph): t = a0+(a1-a0)*np.asarray(t); h = ph+2.6*t; return K(t)+(np.cos(h)[..., None]*e+np.sin(h)[..., None]*b)*w*.62
        m.rohr(S, lambda v: w*.72*(np.clip(v/.10, .05, 1)*np.clip((1-v)/.16, .03, 1))**.6, 7, 9, off=r.random(), ton=r.uniform(.88, 1.02))
def brocken(m, r, x, z, g, y=0., ton=1.):
    R = drehe((r.normal(), .4, r.normal()), r.uniform(-.5, .5))@drehe((0, 1, 0), r.uniform(0, 3)); m.gruppe = 'schutt'; m.quader((x, y+g*.32, z), R.T, (g*r.uniform(.45, .75), g*r.uniform(.28, .42), g*r.uniform(.35, .55)), rng=r, fase=.03, ton=ton*r.uniform(.85, 1.03))
def bau():
    s = dict(ST[3], nr=3); m = Netz(); m.D = liegen; r = np.random.default_rng(77); sockel(m, s, r, weg=lambda r: r.random() < .13)
    # Waende: hinten am hoechsten, vorn fast weg
    hoch = {'hinten': ([-2.56, -1.5, -.6, .3, 1.2, 2.56], [2.7, 1.75, 1.05, .85, 1.0, 1.95]), 'links': ([-2.56, -1.6, -.5, .6, 1.6, 2.56], [2.35, 1.35, .95, .80, .95, 1.5]), 'rechts': ([-2.56, -1.6, -.5, .6, 1.6, 2.56], [1.15, .80, .85, 1.05, 1.6, 2.45])}
    for se, (hx, hy) in hoch.items():
        n = 4 if se == 'hinten' else 5; e = np.linspace(-2.56, 2.56, n+1); g = lin(hx, hy); ph = r.uniform(0, 6); kante = lambda x, g=g, ph=ph: g(x)+.05*np.sin(x*5+ph)+.03*np.sin(x*13+ph*2)
        for i in range(n): joch(m, se, e[i], e[i+1], 9., r, bruch=kante, ton=.9)
        for i, x in enumerate(e):
            if kante(x) > 1.0: pfeiler(m, s, se, x, r, voll=False, bis=float(np.clip(kante(x)+r.uniform(.25, 1.15), 1.55, 3.45)))
    for sg, h in ((-1, 1.25), (1, .85)): joch(m, 'vorn', *sorted((sg*1.62, sg*2.62)), 9., r, bruch=lambda x, h=h, sg=sg: h+.25*(np.abs(x)-2.1)+.09*np.sin(x*11), ton=.9); m.gruppe = 'front'; m.quader((sg*1.48, FUSS+.32, 3.02), np.eye(3), (.17, .32, .15), rng=r)
    # Tor: ein Fluegel haengt schief, der andere liegt auf der Treppe
    K = A(-TG, FUSS, ZT); R = drehe((0, 1, 0), -.75)@drehe((1, 0, .25), -.62); hebe = .62; m.M = None; torfluegel(m, -1, (R@np.diag([1, hebe, 1]), K-R@np.diag([1, hebe, 1])@K+A(0, .02, -.2)), ton=.9)
    c = A(.6, FUSS+1.7, ZT); R = drehe((0, 1, 0), .42)@drehe((1, 0, 0), -pi/2+.13); torfluegel(m, 1, (R, A(1.15, .50, 4.0)-R@c), ton=.92)
    # Staemme, gesplittert
    for (cx, cz, h) in ((-1, -1, 4.0), (1, -1, 3.1), (-1, 1, 3.3), (1, 1, 2.0)):
        T = np.linspace(0, 1, 200); y = stamm_mitte(s, cx, cz)(T)[:, 1]; stamm(m, s, cx, cz, r, bis=float(T[np.argmax(y > h)]))
    # Tuerme: ein Stumpf, einer mit liegender Spitze
    for sg, sz, k in ((-1, 1, 2.2), (1, 1, .35), (-1, -1, .5), (1, -1, 3.0)):
        o = (sg*XT, 0, sz*ZTU); m.gruppe = 'turm'; m.dreher(o, [(.86, -.06), (.86, .20), (.80, .26), (.66, .27), (.66, .46), (.60, .52), (.01, .53)], 8, 'stein', eckig=True, drehung=pi/8, ton=.92); m.dreher(o, [(.51, .2), (.51, FUSS+.42), (.44, FUSS+.52), (.44, FUSS+.72), (.345, FUSS+.80)], 8, 'stein', eckig=True, drehung=pi/8)
        h = .75*k; m.dreher(o, [(.34, FUSS+.8), (.34, FUSS+.8+h)], 8, 'turm', eckig=True, drehung=pi/8, ton=.9); m.dreher(o, [(.34, FUSS+.8+h), (.20, FUSS+.8+h+.16), (.02, FUSS+.8+h-.05)], 8, 'stein', eckig=True, drehung=pi/8, ton=.8)
    for x, z, w, k in ((2.9, 4.75, .35, 1.25), (4.75, -1.9, -1.45, 1.1)):          # zwei Turmspitzen liegen am Boden
        R = drehe((0, 1, 0), w)@drehe((0, 0, 1), -pi/2+.06); m.M = (R, A(x, .36, z)); m.gruppe = 'turm'; m.dreher((0, 0, 0), [(q*k, y*1.25) for q, y in ((.30, -.05), (.36, .10), (.30, .22), (.20, .62), (.115, 1.0), (.075, 1.2), (.13, 1.26), (.075, 1.32), (.055, 1.6), (.004, 2.15))], 8, 'spitz', eckig=True, ton=1.05); m.M = None
    # Dachblaetter
    for l, z, n, g in ((2, (-.55, 1.52, -1.25), (.10, 1, .38), 2.75), (1, (2.55, 1.35, -.35), (.78, 1, .05), 1.75), (2, (-2.75, 1.05, .75), (-.85, 1, .12), -1.35), (3, (.55, .92, .95), (-.12, 1, .22), .55), (3, (-3.1, .40, 3.0), (-.10, 1, .16), -.5), (2, (.9, 1.25, -2.75), (.12, 1, -.62), 3.3), (3, (3.15, .75, 2.0), (.75, 1, .25), 1.2), (3, (-3.05, .85, -1.9), (-.80, 1, -.1), -1.9), (4, (-1.2, .85, 1.7), (.1, 1, .3), .3)): blatt_am_boden(m, s, r, l, z, n, g)
    # Kronenhals quer ueber den Mauern, Aeste im Schutt
    ast_am_boden(m, [A(-1.9, 1.05, 1.5), A(-.9, 1.55, .55), A(.35, 1.95, -.65), A(1.5, 2.15, -1.7)], .25, r, 4); ast_am_boden(m, [A(2.9, .70, 2.2), A(2.5, .95, 1.0), A(1.7, 1.15, .1)], .17, r); ast_am_boden(m, [A(-3.4, .25, -1.2), A(-3.5, .32, -2.3), A(-3.0, .50, -3.2)], .16, r); ast_am_boden(m, [A(-.6, .78, 2.4), A(.5, .95, 1.95), A(1.6, .85, 1.7)], .13, r)
    m.gruppe = 'krone'
    for a, l, w in ((-.42, 1.25, .055), (.12, 1.9, .07)):          # Kronenzweige liegen am Kopfende
        d = nrm(A(np.cos(a)*.9, .22, np.sin(a)*.8-.45)); p = A(1.35, 2.13, -1.55); P = [p, p+d*l*.35+up*.18, p+d*l*.7+up*.05, p+d*l-up*.12]; m.rohr(spl(P), lambda v, w=w: w*(1-.7*v)+.01, 5, 7, off=r.random()); knospe(m, P[-1], d, .30, .30)
    # zerrissenes Tuch ueber den Stufen, Bannerrest
    R = drehe((0, 1, 0), -.20)@drehe((1, 0, 0), .16); c = A(-.4, 4.9, 3.9); m.M = (R@np.diag([1, .36, 1]), A(-1.15, .84, 4.25)-R@np.diag([1, .36, 1])@c); tuchdach(m, s, r, M=m.M, zer=lambda u: .74+.17*np.sin(u*17+1)+.09*np.sin(u*41), ton=.85); m.M = None
    banner(m, 'hinten', 1.95, 2.02, r, b=.62, l=1.75, raus=.30, ton=.85)
    R = drehe((0, 1, 0), pi+.25)@drehe((1, 0, 0), .10); m.M = (R@np.diag([1.1, .34, 1]), A(-.7, .95, -3.55)-R@np.diag([1.1, .34, 1])@c); tuchdach(m, s, r, M=m.M, zer=lambda u: .80+.13*np.sin(u*15+2)+.07*np.sin(u*37), ton=.9); m.M = None      # Tuch der Rueckseite, abgestuerzt
    # Schutt
    for x, z, g in ((.2, -.4, .55), (-1.5, .2, .42), (1.3, .7, .38), (-.3, 1.9, .34), (1.9, -1.9, .5), (-1.7, -1.8, .45), (.9, -2.0, .4), (2.1, 1.8, .36), (-2.0, 2.2, .4)): brocken(m, r, x, z, g, FUSS)
    for x, z, g in ((4.1, 1.2, .42), (4.0, -.6, .30), (-4.15, .2, .40), (-4.0, 2.4, .28), (3.6, 4.2, .34), (.2, 5.2, .26), (-3.0, 4.6, .36), (4.2, -2.4, .36), (-1.6, -4.1, .34), (1.4, -4.2, .28), (2.9, 4.9, .22)): brocken(m, r, x, z, g, -.03)
    return m, s
