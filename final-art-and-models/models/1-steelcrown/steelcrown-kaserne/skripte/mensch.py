"""Die Kaserne der Steelcrown: Stufe 1, 2, 3 nach bilder/v2/menschen-kaserne.jpg (ohne Vogelkoepfe). Masse in Metern, x rechts, y oben, z vorn (Tor)."""
from bauteile import *
V, HI, LI, RE = A(0, 0, 1), A(0, 0, -1), A(-1, 0, 0), A(1, 0, 0)
def wand(m, p, q, n, y0, y1, r, oben=None, ton=1., an=0.):
    """gerade Mauer, beliebig hoch (Verband alle 4 m neu angesetzt)"""
    m.gruppe = 'mauer'; y = y0; st = r.uniform(0, BM)
    while y < y1-.02:
        e = min(y1, y+HM-.02); e = y1 if y1-e < .5 and y1-y < HM-.02 else e; wandstueck(m, p, q, n, y, e, r, st, ton, an if y1-y0 < HM else 0., oben=(lambda s, e=e: np.minimum(oben(s), e)) if oben is not None else None); y = e
def ecke(m, x, z, y0, y1, nx, nz, r, ton=1., a=.27, b=.16):
    """Eckquader, wechselnd lang; nx, nz = Vorzeichen der Aussenseiten"""
    m.gruppe = 'ecke'; y = y0; j = int(r.integers(0, 2))
    while y < y1-.05:
        h = min(r.uniform(.28, .42), y1-y); h = y1-y if y1-y-h < .14 else h; p, q = (a, b) if j % 2 else (b, a); p *= r.uniform(.85, 1.2); q *= r.uniform(.85, 1.2); block(m, (x-nx*(p-.025), y+h/2, z-nz*(q-.025)), np.eye(3), (p, h/2-.004, q), r, ton*r.uniform(.88, 1.12), .035, .012); y += h; j += 1
def strebe(m, x, z, n, y1, r, b=.27, t0=.62, t1=.22):
    """Strebepfeiler aus grossen Quadern, nach unten dicker, oben schraege Deckplatte"""
    m.gruppe = 'ecke'; n = A(*n); s = np.cross(up, n); y = 0.
    while y < y1-.05:
        h = min(r.uniform(.34, .50), y1-y); h = y1-y if y1-y-h < .16 else h; t = t0+(t1-t0)*(y+h/2)/y1; block(m, A(x, y+h/2, z)+n*(t/2), np.stack([s, up, n]), (b*r.uniform(.94, 1.06), h/2-.004, t/2), r, r.uniform(.88, 1.12), .035, .014); y += h
    k = nrm(n*.8+up*.6); block(m, A(x, y1+.03, z)+n*t1*.55, np.stack([s, k, np.cross(s, k)]), (b*1.12, .06, t1*.85), r, 1.12, .03, .01)
def fluegel(m, S, La, Lb, r, vorn=(.05, .07), masse=1., rueck=True, z0=1.):
    """angelegte Schwinge auf einer Dachflaeche: vier Reihen gleich gerichteter Federn, die vom ganzen First nach hinten unten liegen; vorn kurz (Schiefer bleibt sichtbar), hinten lang bis ueber die Traufe"""
    b0 = vorn[1]+.03; reihen = ((.24, .36, .96, .98, ('feder', 'feder2'), .075), (.10, .31, .55, .84, ('feder2', 'feder'), .145), (.0, .20, .27, .66, ('deck', 'deck2'), .215))
    for k, (a0, l0, l1, W, ins, h) in enumerate(reihen):
        W = W*(.8+.2*masse); n = max(5, round(Lb*(.96-b0)/(W*.74)))
        for i in range(n):
            t = (i+.5*(k % 2))/(n-.5); L = (l0+(l1-l0)*t**1.25)*r.uniform(.94, 1.06); b = b0+(.97-b0)*t; w = np.radians(62-10*t+r.normal(0, 1.5)); aa = a0+L*np.sin(w)*1.08; bb = b+L*La*np.cos(w)/Lb*(1-.35*t); aa = min(aa, 1.16)
            C, N = aufdach(S, a0+.012*r.normal(), b, aa, bb, .03); feder(m, C, N, r, W*(1.04-.08*t), L*La, ins[i % 2], (h-.03, h+.05+.016*(i % 2)), kruemm=(1.5 if k == 0 else .5)*t**1.6*masse if k < 2 else .05, nv=13 if k < 2 else 9, rueck=rueck and k < 2 and (bb > .9 or aa > .95), ton=1.12+.07*k)
def satteldach(m, cx, hw, zv, zh, first, trauf, r, fl=(True, True), masse=1., schwung=.22, vorn=(.05, .06), giebel=True, reihe=.40):
    """Dach mit First laengs z; gibt Dachhoehe Y(x) zurueck"""
    ue = 1.; Lb = zv-zh; La = np.hypot(hw, first-trauf)
    y = lambda t: first-(first-trauf)*(t+schwung*(t-t*t)*-1*0+schwung*t*(1-t))
    for q, f in ((-1, fl[0]), (1, fl[1])):
        def S(a, b, q=q): a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); return np.stack([cx+q*hw*a, y(a)-.05*np.sin(np.clip(b, 0, 1)*pi)*(1-.4*a), zv-Lb*b], -1)
        dachflaeche(m, S, La, Lb, r, reihe, rueck=True, ton=.62 if f else .8)
        if f: fluegel(m, S, La, Lb, r, vorn, masse)
        if giebel:
            m.gruppe = 'balken'
            for z in (zv-.03, zh+.03):
                P = [S(np.array(a), np.array(0. if z == zv-.03 else 1.)) for a in (0., .5, 1.02)]
                for i in range(2): balken(m, (P[i][0], P[i][1]-.07, z), (P[i+1][0], P[i+1][1]-.07, z), .05, .13, (0, 1, 0), r, 1.05)
    firstleiste(m, ((cx, first+.03, zv+.05), (cx, first+.03, zh-.05)), r); return lambda x: y(np.clip(np.abs(np.asarray(x)-cx)/hw, 0, 1.1))
def giebelfeld(m, cx, hw, z, n, y0, Y, r, laden=False, fenster=False):
    """Fachwerkgiebel: Lehm, Staender, Kopfstreben"""
    n = A(*n); m.gruppe = 'putz'; X = np.linspace(-hw, hw, 9)
    m.fl(lambda u, v: (lambda x: np.stack([cx+x, y0+(np.maximum(Y(cx+x)-.06, y0+.01)-y0)*v, 0*u+z], -1))((2*u-1)*hw), 9, 3, 'putz', lambda u, v: (.02+.96*u, 1-.95*v), aussen=n, minu=9); m.gruppe = 'balken'; d = n*.035; top = float(Y(cx))
    balken(m, A(cx-hw, y0+.03, z)+d, A(cx+hw, y0+.03, z)+d, .09, .12, up, r, 1.05); k = (top-y0); balken(m, A(cx, y0, z)+d, A(cx, top-.10, z)+d, .09, .10, n, r)
    ym = y0+k*.50; xm = hw*.47; balken(m, A(cx-xm, ym, z)+d, A(cx+xm, ym, z)+d, .07, .08, up, r)
    for q in (-1, 1): balken(m, A(cx+q*hw*.55, y0+.1, z)+d, A(cx+q*.09, y0+k*.42, z)+d, .055, .07, n, r); balken(m, A(cx+q*xm*.62, ym+.05, z)+d, A(cx+q*.08, top-.22, z)+d, .05, .06, n, r); balken(m, A(cx+q*hw*.60, y0, z)+d, A(cx+q*hw*.60, float(Y(cx+hw*.60))-.1, z)+d, .07, .08, n, r)
    if laden:
        w, h = .40, .74; o = A(cx, y0+.10+h/2, z)+n*.09; tafel(m, [o+A(-w, -h/2, 0), o+A(w, -h/2, 0), o+A(w, h/2, 0), o+A(-w, h/2, 0)], 'bretter', n)
        for q in (-1, 1): balken(m, o+A(q*w, -h/2-.05, 0), o+A(q*w, h/2+.05, 0), .05, .05, n, r)
        balken(m, o+A(-w-.06, h/2+.05, .02), o+A(w+.06, h/2+.05, .02), .06, .05, up, r)
    if fenster:
        w, h = .34, .62; o = A(cx, y0+.16+h/2, z)+n*.10; m.gruppe = 'fenster'; tafel(m, [o+A(-w, -h/2, 0), o+A(w, -h/2, 0), o+A(w, h/2, 0), o+A(-w, h/2, 0)], 'fenster', n, wo=(.02, .02, .96, .96)); m.gruppe = 'balken'
        for q in (-1, 0, 1): balken(m, o+A(q*w, -h/2-.05, .01), o+A(q*w, h/2+.05, .01), .045 if q else .025, .05, n, r, klein=q == 0)
        for q in (-1, 1): balken(m, o+A(-w-.07, q*(h/2+.03), .02), o+A(w+.07, q*(h/2+.03), .02), .06, .045, up, r)
def tor(m, x, z, w, h, r, y0=0.):
    """zweifluegeliges Brettertor mit Eisenbaendern, Balkenrahmen"""
    m.gruppe = 'tor'
    for q in (-1, 1):
        a, b = sorted((x+q*.015, x+q*w)); tafel(m, [(a, y0, z), (b, y0, z), (b, y0+h, z), (a, y0+h, z)], 'bretter', V, wo=(.01 if q < 0 else .4, .01, .58, .98))
        for y in (.22, .74): rohrstueck(m, (x+q*.10, y0+h*y, z+.02), (x+q*(w-.02), y0+h*y, z+.02), .045, 5, 'eisen', r)
        for y in (.22, .74):
            for k in (.25, .55, .85): m.rohr(lambda t, k=k, y=y: A(x+q*w*k, y0+h*y, z+.05)+np.asarray(t)[..., None]*V*.04, lambda v: .04*np.sqrt(np.clip(1-np.asarray(v)**2, .0004, 1)), 6, 2, 'eisen', ton=1.5, klein=True)
        m.gruppe = 'balken'; balken(m, (x+q*(w+.10), y0, z+.05), (x+q*(w+.10), y0+h+.1, z+.05), .11, .12, V, r); m.gruppe = 'tor'
    m.gruppe = 'balken'; balken(m, (x-w-.30, y0+h+.12, z+.07), (x+w+.30, y0+h+.12, z+.07), .13, .13, up, r, 1.05)
def vordach(m, x, z, w, y, tief, r, haengen=.34):
    """zerschlissenes Vordach in Teamfarbe auf zwei Pfosten"""
    zl = zausel(r, 61, .09, 8); hl, hr, vr, vl = A(x-w, y, z), A(x+w, y, z), A(x+w*1.04, y-.62, z+tief), A(x-w*1.04, y-.68, z+tief); segel(m, (hl, hr, vr, vl), haengen, r, zer=zl, nu=37, nv=13); m.gruppe = 'balken'
    for e, q in ((vl, -1), (vr, 1)): balken(m, (e[0]+q*.04, -.05, e[2]+.02), (e[0]+q*.04, e[1]+.14, e[2]+.02), .075, .075, V, r); balken(m, A(x+q*(w+.05), y+.05, z), e+A(q*.05, .06, .12), .05, .06, up, r)
def schwertstaender(m, x, z, dreh, r):
    c, s = np.cos(dreh), np.sin(dreh); m.M = (np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), A(x, 0, z)); m.gruppe = 'geraet'
    for q in (-1, 1): balken(m, (q*.75, 0, .25), (q*.70, .92, 0), .045, .045, V, r); balken(m, (q*.75, 0, -.25), (q*.70, .92, 0), .045, .045, V, r)
    balken(m, (-.85, .90, 0), (.85, .90, 0), .06, .05, up, r); balken(m, (-.80, .30, .12), (.80, .30, .12), .04, .04, up, r)
    for i in range(5):
        a = -.55+i*.275; m.fl(lambda u, v, a=a: np.stack([a+(2*u-1)*.045*(1-.9*np.clip((v-.8)/.2, 0, 1)), .98-.85*v, .06+.05*v+.012*(1-np.abs(2*u-1))], -1), 3, 5, 'leiste', lambda u, v: (.35+.3*u, .1+.5*v), aussen=V, ton=1.55); rohrstueck(m, (a-.10, .985, .06), (a+.10, .985, .06), .02, 5, 'bronze', r, 1.2, klein=True); rohrstueck(m, (a, .99, .06), (a, 1.18, .05), .022, 5, 'holz', r, .7, klein=True)
    m.M = None
def kanone(m, x, y, z, dreh, r, g=1., hebung=.28):
    """Bronzerohr auf Balkenschlitten, ohne Raeder"""
    c, s = np.cos(dreh), np.sin(dreh); m.M = (np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])*g, A(x, y, z)); m.gruppe = 'kanone'; d = A(0, np.sin(hebung), np.cos(hebung)); o = A(0, .52, -.10); prof = ([0, .03, .06, .10, .16, .17, .20, .21, .50, .51, .54, .55, .90, .91, .97, 1.], [.02, .07, .07, .19, .205, .235, .235, .20, .175, .20, .20, .165, .135, .175, .185, .155])
    m.rohr(lambda t: o+(np.asarray(t)[..., None]*1.75-.75)*d, lambda v: np.interp(v, *prof), 14, 26, 'bronze', ton=1.05); m.rohr(lambda t: o+d*(1.0-.22*np.asarray(t)[..., None]), lambda v: .152*(1-.55*np.asarray(v)), 12, 1, 'dunkel', ton=.8)
    rohrstueck(m, o+A(-.34, 0, 0), o+A(.34, 0, 0), .06, 8, 'bronze', r)
    for q in (-1, 1): balken(m, (q*.27, .10, -.75), (q*.27, .10, .62), .08, .10, up, r); balken(m, (q*.27, .20, -.45), (q*.27, .50, .02), .07, .12, up, r); balken(m, (q*.27, .20, .35), (q*.27, .48, -.04), .07, .10, up, r)
    for zz in (-.55, .42): balken(m, (-.36, .12, zz), (.36, .12, zz), .07, .06, up, r)
    m.M = None
def leiter(m, p, q, seit, r, n=8):
    p, q, s = A(*p), A(*q), A(*seit); m.gruppe = 'geraet'
    for k in (-1, 1): balken(m, p+s*k, q+s*k, .035, .045, np.cross(q-p, s), r)
    for i in range(n): c = p+(q-p)*(i+.7)/(n+.3); rohrstueck(m, c-s*1.15, c+s*1.15, .025, 5, 'holz', r, klein=True)
def kiste(m, x, z, r, g=.32, dreh=.3): c, s = np.cos(dreh), np.sin(dreh); m.gruppe = 'geraet'; X = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); block(m, (x, g*.8, z), X, (g, g*.8, g*.8), r, 1., .03, .01, insel='bretter')
def wimpel(m, p, r, l=3.4, h=.75, richt=A(.95, 0, .30), mast=1.4):
    """langer Schwalbenschwanz-Wimpel am Mast"""
    p = A(*p); m.gruppe = 'mast'; rohrstueck(m, p, p+up*mast, lambda v: .05-.02*v, 7, 'eisen', r, ringe=3); m.rohr(lambda t: p+up*mast+np.asarray(t)[..., None]*up*.34, lambda v: np.interp(v, [0, .2, .4, 1], [.03, .085, .06, .004]), 7, 5, 'bronze', ton=1.3); d = nrm(richt); q = np.cross(d, up); m.gruppe = 'tuch'; ph = r.uniform(0, 6); o = p+up*(mast-.06)
    def F(u, v, s=0.): w = u*(1-.30*(1-np.abs(2*v-1))**1.3*(u > .0)); y = -h*(.5+(v-.5)*(1-.45*w))-.30*w*w+.09*np.sin(w*7+ph)*w; quer = (.16*np.sin(w*9+v*1.2+ph)+.06*np.sin(w*20+v*3))*np.clip(w*2.5, 0, 1); return o+(w*l+.03)[..., None]*d+y[..., None]*up+(quer+s)[..., None]*q
    for s, au in ((.008, q), (-.008, -q)): m.fl(lambda u, v, s=s: F(u, v, s), 25, 9, 'wimpel', lambda u, v: (.004+.99*u, .01+.98*v), aussen=au, minu=9, minv=5)
def fahnentuch(m, x, z, y, r, l=3.1, b=1.0, n=V, aus=.12):
    """Banner an einer Stange, unten spitz"""
    m.gruppe = 'tuch'; n = A(*n); t = nrm(np.cross(up, n)); o = A(x, y, z)+n*aus; ph = r.uniform(0, 6); zz = zausel(r, 25, .05, 2); LB = INSEL['banner'][4]*INSEL['banner'][3]/INSEL['banner'][2]
    def f(u, v): w = v*zz(u)*(1-.16*np.abs(2*u-1)**1.2); q = (u-.5)*b*(1-.05*w); a_ = .05*np.sin(u*8+ph)*(.3+w)+.10*w*w*np.sin(ph+3*w)+.04*np.sin(w*8+ph)*w+.05; return o+q[..., None]*t-(l*w)[..., None]*up+a_[..., None]*n
    m.fl(f, 17, 15, 'banner', lambda u, v: (.01+.98*u, v*zz(u)*(1-.16*np.abs(2*u-1)**1.2)*min(.995, l/LB)), aussen=n, minu=7, minv=6); m.gruppe = 'mast'; rohrstueck(m, o-t*(b/2+.16)+up*.02, o+t*(b/2+.16)+up*.02, .04, 7, 'holz', r)
    for q in (-1, 1): m.rohr(lambda k, q=q: o+t*q*(b/2+.12)+up*.02+np.asarray(k)[..., None]*t*q*.16, lambda v: np.interp(v, [0, .3, 1], [.045, .075, .01]), 7, 3, 'bronze', ton=1.3, klein=True)
    for q in (-.35, .35): tau(m, o+t*b*q+up*.03, A(x, y+.42, z)+n*.03, r, 0, .016, False)
def schornstein(m, x, z, y0, y1, r, b=.36):
    m.gruppe = 'ecke'; y = y0
    while y < y1-.1:
        h = r.uniform(.24, .34)
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): block(m, (x+sx*b*.5, y+h/2, z+sz*b*.5), np.eye(3), (b*.5*r.uniform(.96, 1.08), h/2-.004, b*.5*r.uniform(.96, 1.08)), r, r.uniform(.85, 1.1), .03, .012)
        y += h
    for k in range(4): d = [(1, 0), (-1, 0), (0, 1), (0, -1)][k]; block(m, (x+d[0]*b*.88, y+.07, z+d[1]*b*.88), np.eye(3), (b*(.22 if d[0] else 1.1), .09, b*(.22 if d[1] else 1.1)), r, 1.1, .03, .01)
    m.gruppe = 'dach'; m.fl(lambda u, v: np.stack([x+(2*u-1)*b*.7, 0*u+y+.05, z+(2*v-1)*b*.7], -1), 2, 2, 'dunkel', lambda u, v: (.1+.8*u, .1+.8*v), aussen=up, ton=.7)
def platz(m, x0, x1, z0, z1, insel='boden', y=.03):
    m.gruppe = 'boden'; w, d = x1-x0, z1-z0; b = INSEL[insel][4]; nx, nz = max(1, int(np.ceil(w/b))), max(1, int(np.ceil(d/b)))
    for i in range(nx):
        for j in range(nz): a, c = x0+w*i/nx, z0+d*j/nz; m.fl(lambda u, v, a=a, c=c: np.stack([a+w/nx*u, 0*u+y, c+d/nz*v], -1), 2, 2, insel, lambda u, v: (.01+min(.98, w/nx/b)*u, .01+min(.98, d/nz/b)*v), aussen=up)
# ---------- Stufe 1: Fachwerkhalle ----------
def stufe1(m, r):
    hw, zv, zh = 2.75, 2.0, -4.0; Y = satteldach(m, 0, hw+.55, zv+.55, zh-.35, 6.15, 2.80, r, masse=1.12)
    for p, q, n in (((-hw, zh), (-hw, zv), LI), ((hw, zv), (hw, zh), RE), ((hw, zh), (-hw, zh), HI)): wand(m, p, q, n, 0, 1.05, r, an=.05)
    for a, b in ((-hw, -1.25), (1.25, hw)): wand(m, (a, zv), (b, zv), V, 0, 1.05, r, an=.05)
    for x in (-1, 1):
        for z, s in ((zv, 1), (zh, -1)): ecke(m, x*hw, z, 0, 1.05, x, s, r)
    fachwerk(m, (-hw, zh), (-hw, zv), LI, 1.05, 3.0, r, 5, (1, 3)); fachwerk(m, (hw, zv), (hw, zh), RE, 1.05, 3.0, r, 5, (1, 3)); fachwerk(m, (hw, zh), (-hw, zh), HI, 1.05, 3.0, r, 5, (2,))
    fachwerk(m, (-hw, zv), (-1.25, zv), V, 1.05, 3.0, r, 1, ()); fachwerk(m, (1.25, zv), (hw, zv), V, 1.05, 3.0, r, 1, ()); m.gruppe = 'putz'; tafel(m, [(-1.3, 2.4, zv), (1.3, 2.4, zv), (1.3, 3.0, zv), (-1.3, 3.0, zv)], 'putz', V); tor(m, 0, zv+.02, 1.12, 2.35, r)
    giebelfeld(m, 0, hw, zv+.05, V, 3.0, Y, r, fenster=True); giebelfeld(m, 0, hw, zh-.05, HI, 3.0, Y, r)
    vordach(m, 0, zv+.22, 1.75, 3.12, 1.75, r); platz(m, -1.6, 1.6, 2.0, 4.3)
    schornstein(m, 1.5, -2.6, 4.0, 6.55, r, .33); wimpel(m, (0, 6.1, zv+.35), r, 2.5, .62, mast=1.1)
    for x, z in ((-3.35, 1.1), (-3.75, .45), (3.45, -.9)): fass(m, x, z, r)
    fass(m, 3.5, -1.75, r, liegend=.5); schwertstaender(m, 3.7, 2.7, -.5, r); kiste(m, -3.5, -1.2, r, .36); kiste(m, -3.35, -1.95, r, .28, .8); m.gruppe = 'geraet'
    balken(m, (-3.6, 0, 3.1), (-3.6, 1.55, 3.1), .13, .13, V, r); balken(m, (-3.6, 1.35, 3.1), (-3.6, 1.05, 3.65), .05, .05, up, r); block(m, (-3.6, .08, 3.2), np.eye(3), (.5, .09, .55), r, 1., .03, .01)
    platz(m, -3.1, 3.1, -4.4, 2.4, 'erde', .0); platz(m, -2.0, 2.0, 2.4, 4.3, 'erde', .0); erdsaum(m, [(-3.0, 2.3), (-3.0, -4.3), (3.0, -4.3), (3.0, 2.3), (1.9, 2.5), (1.9, 4.2), (-1.9, 4.2), (-1.9, 2.5)], r)
# ---------- Stufe 2: Doppelgiebel auf Steingeschoss, Wachturm, Schmiede ----------
def stufe2(m, r):
    x0, x1, zv, zh = -4.0, 3.0, 2.3, -3.7; gx = -.5; h = 2.75
    for p, q, n in (((x0, zh), (x0, zv), LI), ((x1, zv), (x1, zh), RE), ((x1, zh), (x0, zh), HI), ((x0, zv), (gx-1.45, zv), V), ((gx+1.45, zv), (x1, zv), V)): wand(m, p, q, n, 0, h, r, an=.035)
    for x, s in ((x0, -1), (x1, 1)):
        for z, t in ((zv, 1), (zh, -1)): ecke(m, x, z, 0, h, s, t, r)
    for q in (-1, 1): ecke(m, gx+q*1.42, zv+.02, 0, h, -q, 1, r)
    m.gruppe = 'mauer'; tafel(m, [(gx-1.45, 2.42, zv-.02), (gx+1.45, 2.42, zv-.02), (gx+1.45, h, zv-.02), (gx-1.45, h, zv-.02)], 'putz', V, .7); tor(m, gx, zv+.0, 1.05, 2.35, r)
    scharte(m, A(x0-.06, 1.6, -.6), A(0, 0, 1), LI, r); scharte(m, A(x0-.06, 1.6, -2.3), A(0, 0, 1), LI, r); scharte(m, A(-3.0, 1.6, zv+.05), A(1, 0, 0), V, r); scharte(m, A(2.1, 1.6, zv+.05), A(1, 0, 0), V, r); scharte(m, A(-1.6, 1.6, zh-.05), A(-1, 0, 0), HI, r)
    o = .16; y1 = 4.55                                     # vorkragendes Fachwerkgeschoss
    fachwerk(m, (x0-o, zh-o), (x0-o, zv+o), LI, h, y1, r, 5, (1, 3)); fachwerk(m, (x1+o, zv+o), (x1+o, zh-o), RE, h, y1, r, 5, (1, 3)); fachwerk(m, (x1+o, zh-o), (x0-o, zh-o), HI, h, y1, r, 6, (1, 4)); fachwerk(m, (x0-o, zv+o), (x1+o, zv+o), V, h, y1, r, 7, (1, 5)); m.gruppe = 'balken'
    for x in np.linspace(x0, x1, 9): balken(m, (x, h-.06, zv-.3), (x, h-.06, zv+o+.14), .08, .09, up, r)
    for c, f in ((-2.25, (True, True)), (1.25, (True, True))): Y = satteldach(m, c, 2.08, zv+o+.5, zh-o-.3, 7.35, y1-.10, r, f, .92); giebelfeld(m, c, 1.70, zv+o+.05, V, y1, Y, r, laden=c > 0, fenster=c < 0); giebelfeld(m, c, 1.70, zh-o-.05, HI, y1, Y, r)
    vordach(m, gx, zv+.25, 2.0, 3.0, 1.75, r); platz(m, gx-1.7, gx+1.7, zv, 4.6)
    # Wachturm hinten rechts
    tx, tz, b = 3.95, -3.55, 1.10; hy = 8.0
    for k, (p, q, n) in enumerate((((-b, b), (b, b), V), ((b, b), (b, -b), RE), ((b, -b), (-b, -b), HI), ((-b, -b), (-b, b), LI))): wand(m, (tx+p[0], tz+p[1]), (tx+q[0], tz+q[1]), n, 0, hy, r); t = nrm(A(q[0]-p[0], 0, q[1]-p[1])); [scharte(m, A(tx, y, tz)+n*(b+.005), t, n, r) for y in (4.2, 6.6)]
    for sx in (-1, 1):
        for sz in (-1, 1): ecke(m, tx+sx*b, tz+sz*b, 0, hy, sx, sz, r)
    m.gruppe = 'ecke'
    for n, t in ((V, RE), (HI, LI), (RE, HI), (LI, V)):
        for i in range(4): block(m, A(tx, hy+.10, tz)+n*(b+.03)+t*(-b+.33+(i-.1)*.66), np.stack([np.cross(up, n), up, n]), (.32, .13, .20), r, r.uniform(1., 1.15), .03, .01)
    turmlaube(m, tx, tz, b+.02, hy+.2, 1.35, r)
    # Schmiede rechts vorn
    fx0, fx1, fz0, fz1 = 3.0, 5.65, -1.7, 1.75; fY = lambda x: 3.05-(np.asarray(x)-3.0)*.0
    wand(m, (fx1, fz1-.2), (fx1, fz0), RE, 0, 1.9, r, an=.03); wand(m, (fx1, fz0), (fx0, fz0), HI, 0, 1.9, r); wand(m, (4.95, fz1), (fx1, fz1), V, 0, .85, r); ecke(m, fx1, fz0, 0, 1.9, 1, -1, r); m.gruppe = 'glut'; tafel(m, [(3.05, .75, -.9), (4.9, .75, -.9), (4.9, .85, .3), (3.05, .85, .3)], 'glut', up); tafel(m, [(3.05, .02, -1.6), (5.6, .02, -1.6), (5.6, 2.2, -1.6), (3.05, 2.2, -1.6)], 'mauer', V, .45); tafel(m, [(3.05, .8, -.9), (4.9, .8, -.9), (4.9, 1.9, -.95), (3.05, 1.9, -.95)], 'glut', V, .8); wand(m, (3.05, .32), (4.9, .32), V, 0, .85, r, ton=.75); platz(m, 3.0, 5.6, -1.6, 1.8, y=.04); m.gruppe = 'balken'
    for x in (3.25, 5.55): balken(m, (x, 0, fz1), (x, 2.2, fz1), .11, .11, V, r)
    cx = 4.4; Y = satteldach(m, cx, 1.65, fz1+.35, fz0-.25, 3.75, 2.05, r, (False, False)); balken(m, (3.0, 2.2, fz1+.02), (5.8, 2.2, fz1+.02), .10, .12, up, r); balken(m, (cx, 2.2, fz1+.02), (cx, 3.55, fz1+.02), .08, .08, V, r)
    for q in (-1, 1): balken(m, (cx+q*.95, 2.3, fz1+.02), (cx+q*.08, 3.0, fz1+.02), .05, .07, V, r)
    schornstein(m, 5.0, -.7, 2.4, 4.9, r, .34); m.gruppe = 'geraet'                                    # Amboss, Stahlstangen, Faesser
    rohrstueck(m, (3.95, 0, 1.15), (3.95, .5, 1.15), .22, 10, 'holz', r); block(m, (3.95, .62, 1.15), np.eye(3), (.30, .09, .10), r, 1.3, .02, .004, insel='eisen'); block(m, (3.95, .53, 1.15), np.eye(3), (.14, .06, .09), r, 1.2, .02, .004, insel='eisen')
    for i in range(7): rohrstueck(m, (4.6+i*.085, .03, 2.75), (4.75+i*.085, 1.05, 2.05), .035, 5, 'eisen', r, 1.4)
    for x, z in ((5.95, 1.35), (6.0, .65), (5.9, -.1)): fass(m, x, z, r, .78, .27)
    for x, z in ((-4.5, 1.2), (-4.55, -1.9)): fass(m, x, z, r)
    kiste(m, -4.55, -.4, r, .36); schwertstaender(m, 3.0, 3.35, -.15, r); wimpel(m, (tx, 11.1, tz), r, 3.0, .72, mast=1.2)
    platz(m, -4.3, 3.1, -4.3, 2.7, 'erde', .0); platz(m, 2.8, 6.0, -4.9, 2.6, 'erde', .0); platz(m, -2.5, 1.5, 2.7, 4.6, 'erde', .0); erdsaum(m, [(-4.2, 2.6), (-4.2, -4.0), (2.6, -4.2), (2.8, -4.8), (5.2, -4.8), (5.2, -2.2), (5.9, -1.9), (5.9, 1.9), (3.0, 2.6), (1.4, 2.8), (1.4, 4.5), (-2.4, 4.5), (-2.4, 2.8)], r, .75)
def turmlaube(m, x, z, b, y, h, r):
    """offene Wachstube aus Balken mit Schieferdach"""
    m.gruppe = 'balken'
    for sx in (-1, 1):
        for sz in (-1, 1): balken(m, (x+sx*(b-.1), y, z+sz*(b-.1)), (x+sx*(b-.1), y+h, z+sz*(b-.1)), .12, .12, V, r)
    for n, t in ((V, RE), (HI, LI), (RE, HI), (LI, V)):
        o = A(x, y, z)+n*(b-.08); balken(m, o-t*b+up*(h-.05), o+t*b+up*(h-.05), .09, .11, up, r, 1.05); balken(m, o-t*b+up*.50, o+t*b+up*.50, .06, .06, up, r); balken(m, o+up*.0, o+up*h, .08, .08, n, r)
        for q in (-1, 1): balken(m, o+t*q*(b-.12)+up*(h*.55), o+t*q*(b*.45)+up*(h-.12), .05, .05, n, r)
    m.gruppe = 'dach'; tafel(m, [(x-b, y+.02, z+b), (x+b, y+.02, z+b), (x+b, y+.02, z-b), (x-b, y+.02, z-b)], 'bretter', up, .7); Y = satteldach(m, x, b+.42, z+b+.35, z-b-.35, y+h+1.55, y+h-.12, r, (False, False), reihe=.36); giebelfeld(m, x, b, z+b-.02, V, y+h, Y, r); giebelfeld(m, x, b, z-b+.02, HI, y+h, Y, r)
# ---------- Stufe 3: Schwingenhalle ----------
ZV, ZH = 1.75, -4.75
def schwingendach(q, first=7.0):
    """grosse Schwinge: vorn faellt das Dach steil, hinten laeuft es flach aus und hebt sich in die Federspitzen"""
    def S(a, b):
        a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); k = sm(0., 1., b); F = first-4.55*a+.55*a*a; B = first-2.05*a+.25*a*a+1.6*np.clip(a-.72, 0, 1)**1.5*1.3; return np.stack([q*(5.55*a), F+(B-F)*k, ZV-(ZV-ZH)*b], -1)
    return S
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def grosse_schwinge(m, S, r):
    La, Lb = 7.0, ZV-ZH
    reihen = ((.50, .62, 11, 1.02, ('feder', 'feder2'), .06, 1.5), (.30, .45, 12, .86, ('feder2', 'feder'), .13, .5), (.155, .33, 14, .70, ('deck', 'deck2'), .19, .15), (.05, .23, 15, .60, ('deck2', 'deck'), .245, .05), (-.01, .14, 16, .54, ('deck', 'deck2'), .29, 0.))
    for k, (a0, l, n, W, ins, h, kr) in enumerate(reihen):
        for i in range(n):
            t = (i+.5*(k % 2))/(n-.5); b0 = .015+.90*t; L = l*(.86+.46*t**1.5 if k == 0 else .92+.22*t)*r.uniform(.95, 1.06); b1 = b0+(.03+.10*t)*(1+.6*(k == 0)); C, N = aufdach(S, a0+.02*r.normal(0, .5), b0, a0+L, b1); C0 = C; feder(m, C0, N, r, W*(1.05-.12*t), L*La, ins[i % 2], (h-.03, h+.05+.014*(i % 2)), kruemm=kr*t**1.5, nv=13 if k < 2 else 9, rueck=k == 0 or (k == 1 and t > .75), ton=.84+.05*k)
def helm(m, x, z, y0, y1, R, r, reihen=8):
    """achteckiger Turmhelm aus Stahlfedern, unten ausgestellt, Spitzen als Zacken"""
    rad = lambda y: R*np.interp((y-y0)/(y1-y0), [0, .10, .35, .7, .9, 1], [1.12, .90, .585, .285, .11, .03]); m.gruppe = 'dach'; m.dreher((x, 0, z), [(rad(y)*.96, y) for y in np.linspace(y0+.12, y1, 9)], 8, 'schindel', .7, drehung=pi/8)
    m.gruppe = 'dachunter'; m.fl(lambda u, v: np.stack([x+R*1.05*v*np.sin(2*pi*u), y0+.12+0*u, z+R*1.05*v*np.cos(2*pi*u)], -1), 17, 2, 'bretter', lambda u, v: (.1+.8*u, .1+.8*v), aussen=-up, ton=.5, minu=9); H = y1-y0
    okt = lambda w: np.cos(pi/8)/np.cos((w+pi/8) % (pi/4)-pi/8)*1.04        # achteckiger Umriss, Kanten bei pi/8
    for k in range(reihen):
        ya = y0+H*((k+1)/(reihen+.15))*.93; L = H/reihen*(2.1-.06*k); yu = ya-L*.92; n = 16 if k < 5 else 8
        for i in range(n):
            w = 2*pi*(i+.5*(k % 2) if n == 16 else i)/n+r.normal(0, .015); e = A(np.sin(w), 0, np.cos(w))*okt(w); lang = (.34 if (i % 2 == 0) else -.02) if k == 0 else r.uniform(-.05, .08); y2 = yu-lang
            C = lambda t, e=e, y2=y2: A(x, 0, z)+(np.where(ya+(y2-ya)*t < y0, rad(y0)+(y0-(ya+(y2-ya)*t))*.18, rad(ya+(y2-ya)*t))+.03+.05*t)[..., None]*e+(ya+(y2-ya)*np.asarray(t))[..., None]*up; nn = nrm(e+up*.38); N = lambda t, nn=nn: np.broadcast_to(nn, np.shape(t)+(3,)); feder(m, lambda t, C=C: C(np.asarray(t, float)), N, r, 2*pi*rad(max(y2, y0))/n*1.6, L, ('feder', 'feder2', 'deck')[(i+k) % 3], (0., .035), nv=9, rueck=k == 0, kerben=k < 4, wurzel=max(.2, .75-.08*k), ton=.86+.03*k)
    m.gruppe = 'first'; T = np.linspace(0, .97, 6); Yk = y0+.05+(y1-y0)*T
    for i in range(8):
        w = pi/8+i*pi/4; e = A(np.sin(w), 0, np.cos(w)); m.rohr(spl([A(x, y, z)+e*(rad(y)*1.05+.07) for y in Yk]), lambda v: .055-.02*np.asarray(v), 5, 7, 'leiste', ton=1.05)
    m.gruppe = 'mast'; m.rohr(lambda t: A(x, y1-1.3, z)+np.asarray(t)[..., None]*up*3.2, lambda v: np.interp(v, [0, .20, .33, .45, .64, .655, .70, .72, 1], [.64, .58, .47, .28, .10, .15, .15, .075, .012]), 14, 16, 'leiste', ton=.95)
def achteck(m, x, z, R, y0, y1, r, scharten=()):
    k = [A(x+R*np.sin(w), 0, z+R*np.cos(w)) for w in pi/8+np.arange(8)*pi/4]
    for i in range(8):
        a, b = k[i-1], k[i]; n = nrm((a+b)/2-A(x, 0, z)); wand(m, (a[0], a[2]), (b[0], b[2]), n, y0, y1, r); t = nrm(b-a)
        for j, y in scharten:
            if j == i: scharte(m, (a+b)/2+up*y+n*.005, t, n, r, .16, .95)
        m.gruppe = 'ecke'; e = nrm(b-A(x, 0, z)); y = y0; s = np.cross(up, e); jj = i
        while y < y1-.05:
            h = min(r.uniform(.30, .44), y1-y); h = y1-y if y1-y-h < .15 else h; br = .20 if jj % 2 else .29; block(m, b+e*-.115+up*(y+h/2), np.stack([s, up, e]), (br*r.uniform(.9, 1.1), h/2-.004, .15), r, r.uniform(.88, 1.12), .035, .012); y += h; jj += 1
def bastion(m, x, z, r, zug, R=1.32, h=2.75):
    """runde Kanonenbastion"""
    rundmauer(m, (x, z), R, .28, h-.30, r, an=.055); m.gruppe = 'ecke'; kranz(m, (x, z), R+.10, .16, 17, (.17, .16), r, ton=.95); kranz(m, (x, z), R-.02, h-.22, 16, (.085, .19), r, ton=1.05); kranz(m, (x, z), R-.05, h+.10, 14, (.23, .17), r, ton=1.05); luecke = zug
    for i in range(14):
        w = 2*pi*(i+.5)/14; dw = abs((w-luecke+pi) % (2*pi)-pi)
        if dw < .30: continue
        X = np.stack([A(np.cos(w), 0, -np.sin(w)), up, A(np.sin(w), 0, np.cos(w))]); block(m, (x+(R-.05)*np.sin(w), h+.40, z+(R-.05)*np.cos(w)), X, (2*pi/14*R/2*.98, .10, .19), r, r.uniform(1., 1.15), .035, .012)
    m.gruppe = 'dach'; m.fl(lambda u, v: np.stack([x+(R-.1)*v*np.sin(2*pi*u), h-.10+0*u, z+(R-.1)*v*np.cos(2*pi*u)], -1), 17, 2, 'boden', lambda u, v: (.35+.27*v*np.sin(2*pi*u), .35+.27*v*np.cos(2*pi*u)), aussen=up, minu=9); kanone(m, x-.12*np.sin(zug), h-.10, z-.12*np.cos(zug), zug, r, 1.05)
    scharte(m, A(x, 1.35, z)+A(np.sin(zug), 0, np.cos(zug))*(R+.075), A(np.cos(zug), 0, -np.sin(zug)), A(np.sin(zug), 0, np.cos(zug)), r)
def torhaus(m, r, zv=4.55, zh=1.9, b=1.42, g=.92, h=2.72):
    """Torhaus mit Fallgatter und steilem Dach; ein Tuch in Teamfarbe liegt darueber"""
    m.gruppe = 'ecke'
    for q in (-1, 1): y0 = 0.; wand(m, *(((-b, zv-.08), (-g, zv-.08)) if q < 0 else ((g, zv-.08), (b, zv-.08))), V, 0, 3.25, r); wand(m, *(((-b, zh), (-b, zv)) if q < 0 else ((b, zv), (b, zh))), A(q, 0, 0), 0, 3.25, r); ecke(m, q*b, zv, 0, 3.3, q, 1, r, a=.25, b=.20); ecke(m, q*g, zv, 0, h-.3, -q, 1, r, a=.17, b=.22); strebe(m, q*(b-.05), zv, V, 1.7, r, .24, .38, .16)
    bg = lambda x: h-.38+.38*np.sqrt(np.clip(1-(x/g)**2, 0, 1)); m.gruppe = 'mauer'; m.fl(lambda u, v: (lambda x: np.stack([x, bg(x)+(3.3-bg(x))*v, 0*x+zv-.07], -1))((2*u-1)*g), 13, 2, 'mauer', lambda u, v: (.1+.4*u, .5-.2*v), aussen=V)
    for i in range(9): w = pi*(i+.5)/9; e = A(-np.cos(w), np.sin(w)*.62, 0); c = A(-np.cos(w)*(g+.10), h-.40+np.sin(w)*.52, zv+.03); e = nrm(e); block(m, c, np.stack([np.cross(e, V), e, V]), (.155, .13, .13), r, r.uniform(1., 1.15), .03, .01)
    m.gruppe = 'tor'; m.fl(lambda u, v: (lambda x: np.stack([x, bg(x)*v, 0*x+zv-1.0], -1))((2*u-1)*g), 9, 2, 'dunkel', lambda u, v: (.1+.8*u, .1+.8*v), aussen=V, ton=.7)
    for q in (-1, 1): m.fl(lambda u, v, q=q: np.stack([0*u+q*g, h*.86*v, zv-.05-u], -1), 2, 2, 'mauer', lambda u, v: (.6+.2*u, .3+.5*v), aussen=A(-q, 0, 0), ton=.5)
    zg = zv-.30                                          # Fallgatter
    for x in np.linspace(-g+.10, g-.10, 7): balken(m, (x, .10, zg), (x, float(bg(x)), zg), .042, .045, V, r, 1.3, insel='eisen'); m.rohr(lambda t, x=x: A(x, .14, zg)-np.asarray(t)[..., None]*up*.14, lambda v: .045*(1-.95*np.asarray(v)), 5, 1, 'eisen', ton=1.4, klein=True)
    for y in np.arange(.40, 2.5, .36): x = g if y < h-.45 else g*.8; balken(m, (-x, y, zg+.035), (x, y, zg+.035), .036, .036, up, r, 1.2, insel='eisen')
    hw = b+.42; Y = satteldach(m, 0, hw, zv+.45, zh, 5.05, 3.05, r, (False, False), schwung=.10); giebelfeld(m, 0, b, zv+.10, V, 3.28, Y, r); m.gruppe = 'balken'
    for q in (-1, 1): balken(m, (q*b, 2.75, zv+.02), (q*b, 3.22, zv+.40), .08, .08, V, r)
    zz = zausel(r, 41, .06, 5); m.gruppe = 'tuch'                       # Satteltuch ueber dem First: von oben die groesste Teamflaeche
    def T(u, v, d=0.): s = (2*v-1)*(1.03*zz(u)); x = s*hw; ueb = np.clip(np.abs(s)-.97, 0, 1); return np.stack([x, Y(np.clip(x, -hw*.97, hw*.97))+.15+.022*np.sin(u*17+v*5)+.02*np.sin(v*23)-ueb*2.2-d, zv+.10-2.05*u+.05*np.sin(v*9)], -1)
    for d, au, tn in ((0., up, 1.), (.02, -up, .6)): m.fl(lambda u, v, d=d: T(u, v, d), 17, 25, 'segel', lambda u, v: (.01+.98*v, .50+.49*(1-u)), aussen=au, ton=tn, minu=6, minv=9)
def wehrgang(m, x0, x1, z, r, h=2.05):
    t = .52; wand(m, (x0, z), (x1, z), V, 0, h, r, an=.04); wand(m, (x1, z-t), (x0, z-t), HI, 0, h, r); m.gruppe = 'ecke'; n = int(round((x1-x0)/.62)); e = np.linspace(x0, x1, n+1)
    for i in range(n):
        c = (e[i]+e[i+1])/2; block(m, (c, h+.06, z-t/2), np.eye(3), ((e[1]-e[0])/2-.004, .08, t/2+.05), r, r.uniform(.95, 1.12), .03, .012)
        if i % 2 == 0: block(m, (c, h+.14+.20, z-.14), np.eye(3), (.30*r.uniform(.9, 1.05), .21, .17), r, r.uniform(1., 1.15), .035, .015, bruch=.12)
def stufe3(m, r):
    hx, zv, zh = 4.85, 1.35, -4.35; SS_ = {q: schwingendach(q) for q in (-1, 1)}
    def dachy(x, z): return SS_[1](np.abs(np.asarray(x, float))/5.55, np.clip((ZV-np.asarray(z, float))/(ZV-ZH), 0, 1))[..., 1]-.06
    for q in (-1, 1):
        S = SS_[q]; dachflaeche(m, S, 7.0, ZV-ZH, r, .44, rueck=True); grosse_schwinge(m, S, r); p, k = ((q*hx, zh), (q*hx, zv)) if q < 0 else ((q*hx, zv), (q*hx, zh)); n = A(q, 0, 0); zs = (lambda s: zh+s) if q < 0 else (lambda s: zv-s); wand(m, p, k, n, 0, 5.6, r, oben=lambda s, zs=zs, q=q: dachy(hx+0*s, zs(s))-.2)
        for z in (.75, -.75, -2.25, -3.75): strebe(m, q*hx, z, n, float(dachy(hx, z))-.75, r)
        for z in (0., -1.5, -3.0): scharte(m, A(q*(hx+.005), 1.9, z), A(0, 0, -q), n, r)
        # Vorderwand: Stein, darueber Fachwerk bis unter die Schraege
        a, b = sorted((q*1.25, q*hx)); hs = 2.55; obs = lambda s, a=a: dachy(a+s, zv); wand(m, (a, zv), (b, zv), V, 0, hs, r, oben=lambda s, a=a: np.minimum(dachy(a+s, zv), hs)); xs = 4.45; a2, b2 = sorted((q*1.25, q*xs)); fachwerk(m, (a2, zv), (b2, zv), V, hs, 6., r, 4, (), oben=lambda s, a2=a2: np.maximum(dachy(a2+s, zv), hs+.05), mitte=False)
        for x in (1.75, 2.75, 3.75, 4.75): strebe(m, q*x, zv, V, min(2.55, float(dachy(x, zv))-.45), r, .22, .55, .2)
        for x in (2.25, 3.25, 4.25): scharte(m, A(q*x, 1.45, zv+.008), RE, V, r, .15, .75)
        m.gruppe = 'balken'; P = [S(np.array(t), np.array(0.)) for t in np.linspace(.2, 1.02, 5)]
        for i in range(4): balken(m, P[i]-up*.10, P[i+1]-up*.10, .06, .15, up, r, 1.05)
        for x in (1.6, 2.5, 3.4, 4.3): balken(m, (q*x, float(dachy(x, zv))-.24, zv-.2), (q*x, float(dachy(x, zv+.35))-.24, zv+.36), .08, .09, up, r)
        ecke(m, q*hx, zh, 0, float(dachy(hx, zh))-.25, q, -1, r); bastion(m, q*4.75, 3.95, r, q*.35); x0, x1 = sorted((q*1.42, q*3.62)); wehrgang(m, x0, x1, 4.10, r); fahnentuch(m, q*1.82, 1.95, 5.35, r, 3.1, 1.02)
        wand(m, *(((q*hx-.1, 1.2), (q*hx-.1, 3.0)) if q < 0 else ((q*hx+.1, 3.0), (q*hx+.1, 1.2))), n, 0, 2.0, r)
        for z in (1.6, 2.2, 2.8): m.gruppe = 'ecke'; block(m, (q*(hx+.0), 2.1, z), np.eye(3), (.24, .12, .29), r, 1.05, .03, .01)
    wand(m, (hx, zh), (-hx, zh), HI, 0, 6.8, r, oben=lambda s: dachy(hx-s, zh)); [strebe(m, x, zh, HI, 3.1, r) for x in (-3.4, -1.7, 0, 1.7, 3.4)]; [scharte(m, A(x, y, zh-.005), LI, HI, r) for x in (-2.55, -.85, .85, 2.55) for y in (1.9, 4.0 if abs(x) > 1 else 4.6)]
    firstleiste(m, ((0, 7.10, .6), (0, 7.10, ZH-.05)), r, .15, .10); platz(m, -hx, hx, zv, 3.9); platz(m, -1.3, 1.3, 3.5, 5.3)
    tz = 1.45; achteck(m, 0, tz, 1.42, 0, 8.05, r, ((0, 6.05), (2, 6.9), (6, 6.9), (4, 7.2))); m.gruppe = 'balken'                              # Turm
    for i in range(8):
        w = i*pi/4; e = A(np.sin(w), 0, np.cos(w)); t = A(np.cos(w), 0, -np.sin(w)); R = 1.55; l = R*np.tan(pi/8)+.05; o = A(0, 0, tz)+e*R
        for y in (8.08, 8.95): balken(m, o-t*l+up*y, o+t*l+up*y, .10, .11, up, r, 1.05)
        m.gruppe = 'putz'; oo = o-e*.05; tafel(m, [oo-t*l+up*8.05, oo+t*l+up*8.05, oo+t*l+up*9.0, oo-t*l+up*9.0], 'putz', e, .8); m.gruppe = 'balken'
        for q in (-1, 1): balken(m, o+t*q*l*.92+up*8.1, o+t*.02*q+up*8.92, .05, .05, e, r)
        w2 = w+pi/8; e2 = A(np.sin(w2), 0, np.cos(w2)); balken(m, A(0, 7.35, tz)+e2*1.45, A(0, 8.05, tz)+e2*1.72, .08, .09, up, r); balken(m, A(0, 8.0, tz)+e2*1.62, A(0, 9.05, tz)+e2*1.62, .09, .09, e2, r)
    helm(m, 0, tz, 8.95, 13.2, 1.95, r); torhaus(m, r); wimpel(m, (0, 13.6, tz), r, 3.6, .85, mast=1.0)
    leiter(m, (2.35, 0, 4.75), (2.35, 1.9, 4.18), (.22, 0, 0), r); fass(m, -2.3, 4.65, r); fass(m, -2.95, 4.62, r); fass(m, -2.65, 5.15, r, liegend=.3); kiste(m, 3.0, 4.72, r, .30, .1); kiste(m, 1.95, 5.1, r, .24, .7)
    platz(m, -6.1, 6.1, 2.2, 4.8, 'erde', .0); platz(m, -5.4, 5.4, -4.8, 2.2, 'erde', .0); platz(m, -1.7, 1.7, 4.7, 5.3, 'erde', .0); erdsaum(m, [(-6.0, 4.6), (-6.0, 3.0), (-5.3, 2.2), (-5.3, -4.7), (5.3, -4.7), (5.3, 2.2), (6.0, 3.0), (6.0, 4.6), (4.75, 5.3), (3.6, 4.5), (1.7, 4.7), (1.6, 5.2), (-1.6, 5.2), (-1.7, 4.7), (-3.6, 4.5), (-4.75, 5.3)], r, .8)
def bau(st):
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(70+st); [stufe1, stufe2, stufe3][st-1](m, r); return fertig(m), dict(nr=st)
if __name__ == '__main__':
    for st in (1, 2, 3): m, _ = bau(st); d = m.spiel(); print(st, [len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
