"""Die gefallene Kaserne der Tideshell: drei gebrochene Turmstuempfe, der umgestuerzte Leuchtturm, das Austerndach am Boden, zerrissenes Tuch."""
from tide import *
def drehe(achse, w):
    a = nrm(A(*achse)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(w)*K+(1-np.cos(w))*K@K
def brocken(m, r, x, z, g, y=0., ton=1.):
    R = drehe((r.normal(), .4, r.normal()), r.uniform(-.5, .5))@drehe((0, 1, 0), r.uniform(0, 3)); m.gruppe = 'schutt'
    block(m, (x, y+g*.30, z), R.T, (g*r.uniform(.42, .70), g*r.uniform(.26, .40), g*r.uniform(.32, .52)), r, ton*r.uniform(.85, 1.08), .035, .03, bruch=.35, boden=True)
def stumpf(m, c, R, H, r, dick=.62, ph=1., versatz=0., boden=.35, ohne=None, seg=None):
    """Turmstumpf: aussen Mauer, innen rau, oben Bruchkante mit Steinen; H(Winkel) = Hoehe"""
    p = r.uniform(0, 6, 3); oben = lambda a: np.maximum(.3, H(a+versatz)+.17*np.sin(np.floor(a*6)*2.4+p[1])+.10*np.sin(np.floor(a*9)*5.1+p[2])+.03*np.sin(a*41)); ym = 6.
    n = seg or max(3, int(round(2*pi*float(R(1.))/BM))); m.gruppe = 'mauer'; rund(m, c, R, 0, ym, r, seg=n, nu=25, ph=ph, versatz=versatz, oben=oben, nv=7)
    Ri = lambda y: R(y)-dick; m.gruppe = 'mauer'; hi = lambda a: oben(a)-.14-.10*np.sin(a*7+p[0]); rund(m, c, Ri, 0, ym, r, .62, seg=n, nu=25, innen=True, versatz=versatz, oben=hi, nv=4, insel='rest'); m.gruppe = 'bruch'
    for i in range(n):
        a0, a1 = 2*pi*i/n, 2*pi*(i+1)/n
        def f(u, v, a0=a0, a1=a1): a = a0+(a1-a0)*u; ya, yi = oben(a), hi(a); y = ya+(yi-ya)*v+.05*np.sin(a*23+v*5)*v*(1-v)*4; return c+kreis(a+versatz, (R(ya)+welle_r(a, ya, ph))*(1-v)+Ri(yi)*v)+y[..., None]*up
        m.fl(f, 25, 4, 'rest', lambda u, v: (.02+.96*u, .25+.4*v), aussen=up, ton=1.08, minu=9)
    k = int(2*pi*float(R(2.))/.62)
    for i in range(k):
        a = 2*pi*(i+r.uniform(-.3, .3))/k; h = float(oben(np.array(a))); t, q = achsen(a+versatz)
        if r.random() < .72: block(m, c+q*(float(R(h))-dick*r.uniform(.25, .7))+up*(h+.05), np.stack([t, up, q])@drehe((0, 1, 0), r.normal(0, .15)), (r.uniform(.17, .30), r.uniform(.10, .19), r.uniform(.2, .3)), r, r.uniform(.95, 1.12), .035, .03, bruch=.3)
    m.gruppe = 'dach'; R0 = float(Ri(0.))+.1; m.fl(lambda u, v: c+np.stack([(2*u-1)*R0*np.sqrt(1-.5*(2*v-1)**2), boden+.12*np.sin(u*7+v*4), (2*v-1)*R0*np.sqrt(1-.5*(2*u-1)**2)], -1), 7, 7, 'boden', lambda u, v: (.01+.98*u, .01+.98*v), aussen=up, ton=.75)
    return oben
def ringstueck(m, c, R, a0, a1, r):
    m.gruppe = 'ring'; b, d = .26, .08; profil(m, c, [(R-.05, -b/2), (R+d*1.25, -b*.4), (R+d*.85, 0), (R+d*1.25, b*.4), (R-.05, b/2)], 'bronze', max(1, int((a1-a0)*R/1.25)), r, .9, winkel=(a0, a1))
def leg(m, von, ziel, M): m.M = (M, A(*ziel)-M@A(*von))
def bau():
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(177); m.gruppe = 'sockel'
    def ufer(u, v): a = 2*pi*u; R = 6.1*(1+.030*np.sin(3*a+1)+.022*np.sin(7*a)+.020*np.sin(15*a)+.016*np.sin(23*a+2)); y = .16*np.clip((1-v)*5, 0, 1)**.7-.10*v**6; return np.stack([R*v*np.sin(a), y, R*v*np.cos(a)], -1)
    for i in range(4): m.fl(lambda u, v, i=i: ufer((i+u)/4, v), 25, 8, 'boden', lambda u, v, i=i: (.5+.47*v*np.sin(pi/2*(i+u)), .5+.47*v*np.cos(pi/2*(i+u))), aussen=up, ton=.9, minu=5, minv=3)
    h = lambda *w: (lambda a, w=np.array(w+(w[0],), float): np.interp(np.mod(a, 2*pi), np.linspace(0, 2*pi, len(w)), w))
    stumpf(m, M1, P1, h(.9, 1.7, 1.5, 2.2, 3.3, 3.9, 3.1, 1.6), r, .95, 1.); stumpf(m, M2, P2, h(1.2, 1.7, 3.0, 4.1, 3.7, 2.1, 1.2, .9), r, .55, 2.2, .4); stumpf(m, M3, P3, h(2.6, 1.6, 2.2, 3.6, 4.7, 5.1, 4.4, 3.3), r, .5, 3.1, .2)
    for c, P, a, y in ((M1, P1, -1.5, 1.7), (M1, P1, 3.1, 2.0), (M2, P2, 2.4, 2.4), (M3, P3, -2.4, 3.4), (M3, P3, 3.0, 2.4)): fenster(m, c, P, a, y, r)
    for c, P, n in ((M1, P1, 60), (M2, P2, 50), (M3, P3, 24)): pocken(m, c, P, r, n, .55); tangbuschel(m, c, P, r, n//6, .8)
    # umgestuerzter Schaft des Leuchtturms, quer nach vorn rechts
    M = drehe((0, 1, 0), .95)@drehe((1, 0, 0), 1.50); leg(m, (0, 7.2, 0), (1.5, 1.35, .1), M); m.gruppe = 'mauer'; z = r.uniform(0, 6); q = lambda a: 8.9+.30*np.sin(np.floor(a*5)*2.4+z)+.15*np.sin(a*9); u0 = lambda a: 5.9+.30*np.sin(np.floor(a*5)*3.1+z)
    for i in range(2):
        g = lambda u, v, i=i: pi*(i+u); yy = lambda a, v: u0(a)+(q(a)-u0(a))*v
        m.fl(lambda u, v, g=g: (lambda a, y: kreis(a, P3(y)+welle_r(a, y, 3.1))+y[..., None]*up)(g(u, v), yy(g(u, v), v)), 21, 8, 'mauer', lambda u, v, g=g: (u, 1-np.clip((yy(g(u, v), v)-5.2)/HM, 0, 1)), innen=lambda u, v: 0*u[..., None]*up+(6+3*v)[..., None]*up, minu=7); m.fl(lambda u, v, g=g: (lambda a, y: kreis(a, P3(y)-.34)+y[..., None]*up)(g(u, v), yy(g(u, v), v)), 21, 4, 'rest', lambda u, v: (.02+.96*u, .02+.96*v), innen=lambda u, v, g=g: kreis(g(u, v), 50.), ton=.45, minu=7)
        for e in (0, 1): m.fl(lambda u, v, g=g, e=e: (lambda a, y: kreis(a, P3(y)+welle_r(a, y, 3.1)-.34*v)+y[..., None]*up)(g(u, v), yy(g(u, v), 0*v+e)), 21, 3, 'rest', lambda u, v: (.02+.96*u, .3+.3*v), aussen=up*(2*e-1), ton=1.1, minu=7)
    m.gruppe = 'ring'
    for i in range(8): a = 2*pi*(i+.5)/8; t, n = achsen(a); m.fl(lambda u, v, t=t, n=n, a=a: (lambda y: n*(P3(y)+.075*np.sin(u*pi)**.6)[..., None]+t*((u-.5)*.17)[..., None]+y[..., None]*up)(6.3+2.1*v), 5, 4, 'bronze', lambda u, v: (.02+.96*v, .02+.96*u), aussen=n, ton=.9, minu=3, minv=2)
    # Laternendach schraeg am Boden, Austerndach ueber dem mittleren Stumpf eingestuerzt
    leg(m, (0, 0, 0), (4.55, .30, 2.35), drehe((.5, 0, -.8), .42)); austerndach(m, A(0, 0, 0), 1.50, 0, 1.15, r, [(6, .0, 1.20, 1.72)]); kappe(m, up*.56, .98, .56, r); spitze(m, up*1.04, .80, .11)
    leg(m, (0, 0, 0), M2+A(.1, 1.05, -.1), drehe((.9, 0, .5), .50)); 
    for i in (0, 1, 2, 4): a = 2*pi*i/6; t, o = achsen(a); austernplatte(m, o*1.1+up*.7, nrm(o-up*.5), nrm(o*.5+up), 2.7, 2.0, r, .9)
    m.M = None
    for x, z, w, s in ((-4.6, 4.0, .4, .8), (.9, 5.1, 2.1, .9), (4.9, -.9, 1.2, .8)): austernplatte(m, (x, .22, z), nrm(A(np.sin(w), .02, np.cos(w))), up, 1.9*s, 1.7*s, r, .9, .26)
    # Torpfeiler, geborstener Bogen
    for x, H in ((-1.35, 2.3), (1.35, 1.3)):
        for j in range(int(H/.42)): block(m, A(M1[0]+x+r.normal(0, .03), .22+.42*j, M1[2]+4.1), drehe((0, 1, 0), r.normal(0, .06)), (.36, .205, .42), r, r.uniform(.92, 1.1), .035, .02, bruch=.12 if j < int(H/.42)-1 else .35)
    m.gruppe = 'ring'; leg(m, (0, 0, 0), (M1[0]+.9, .24, M1[2]+3.75), drehe((0, 1, 0), .5)); ringstueck(m, A(0, 0, 0), 1.0, -.9, .8, r); leg(m, (0, 0, 0), (2.0, .22, 2.2), drehe((1, 0, .4), .08)); ringstueck(m, A(0, 0, 0), 2.6, -.6, .5, r); m.M = None
    # gebrochener Mast mit Fahne, Segel ueber dem Schutt
    leg(m, (0, 0, 0), M1+A(.9, .5, .3), drehe((-.35, 0, -1.), -1.02)); flagge(m, (0, 0, 0), 4.2, r, (-.95, 0, .34), 1.8, 1.25, .85); m.M = None
    zz = zausel(r, 61, .22, 9); segel(m, (M1+A(-2.4, 2.7, -1.), M1+A(1.3, 1.9, -1.6), M1+A(1.5, .75, 1.9), M1+A(-2., .9, 2.0)), .35, r, .8, 25, 11, zer=lambda u: zz(u)*(.80+.16*np.sin(u*11+1)), insel='tuch')
    for cx, cz, n, w, g, hoch in ((M1[0], M1[2], 30, 1.5, .52, .75), (M2[0], M2[2], 22, 1.1, .48, .7), (M3[0], M3[2], 14, .8, .42, .7), (.6, 3.9, 18, 1.0, .42, .35), (1.4, -3.4, 16, 1., .42, .35), (4.3, .9, 14, .9, .42, .3), (-4.0, -1.6, 12, .8, .40, .3)):
        for i in range(n): a, b = r.normal(0, 1, 2); q_ = np.exp(-(a*a+b*b)*.7); brocken(m, r, cx+a*w*.7, cz+b*w*.7, g*r.uniform(.5, 1.15), .1+hoch*q_)
    felsen(m, r, [(-5.5, 2.5, .55, .6), (-5.4, 1.3, .8, .75), (2.7, 4.2, .6, .5), (-5.2, -1.2, .6, .5), (5.6, -3.8, .65, .6), (4.4, -4.9, .55, .45), (-4.1, -3.9, .7, .6), (.7, -5.0, .6, .5)])
    return fertig(m), dict(nr=3)
if __name__ == '__main__': m, _ = bau(); d = m.spiel(); print([len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
