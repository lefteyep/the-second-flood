"""Die Kaserne der Tideshell: Stufe 1, 2, 3. Masse in Metern, x rechts, y oben, z vorn (Tor)."""
import numpy as np
from werk import *
from tex import INSEL
BM, HM = 5., 5.
kreis = lambda a, R: np.stack([R*np.sin(a), 0*a, R*np.cos(a)], -1)       # Winkel 0 = vorn, pi/2 = rechts
M1, M2, M3 = A(-1.15, 0, 1.35), A(3.15, 0, -1.95), A(-1.55, 0, -3.35)   # Hafenturm, Austernturm, Leuchtturm
P1 = lin([0, .5, 1.6, 3.2, 5.0], [4.05, 3.80, 3.42, 3.06, 2.86]); P2 = lin([0, .5, 2., 4., 7.6], [2.95, 2.75, 2.48, 2.26, 2.12]); P3 = lin([0, 1., 3., 6., 9.6], [2.45, 2.12, 1.76, 1.45, 1.25])
def welle_r(a, y, ph): return .030*np.sin(3*a+ph+y*.7)+.022*np.sin(7*a+2*ph-y*1.3)+.012*np.sin(13*a+y*2.1)
def rund(m, c, R, y0, y1, r, ton=1., insel='mauer', seg=None, nu=17, versatz=0., oben=None, lo=0., ph=1., nv=None, innen=False, winkel=(0, 2*np.pi)):
    """runde Mauer; jede Kachel laeuft einmal um BM, Hoehe in der Kachel = Hoehe ueber lo"""
    um = (winkel[1]-winkel[0])*float(np.mean(R(np.array([y0, y1])))); n = seg or max(1, int(round(um/BM))); nv = nv or max(3, int((y1-y0)/.55)+2)
    for i in range(n):
        a0 = winkel[0]+(winkel[1]-winkel[0])*i/n; a1 = winkel[0]+(winkel[1]-winkel[0])*(i+1)/n
        def yy(u, v, a0=a0, a1=a1): t = y1 if oben is None else oben(a0+(a1-a0)*u); return y0+(t-y0)*v
        def f(u, v, a0=a0, a1=a1, yy=yy): a = a0+(a1-a0)*u; y = yy(u, v); return c+kreis(a+versatz, R(y)+welle_r(a, y, ph)*(0 if innen else 1))+y[..., None]*up
        m.fl(f, nu, nv, insel, lambda u, v, yy=yy: (u, 1-np.clip((yy(u, v)-lo)/HM, 0, 1)), innen=lambda u, v, a0=a0, a1=a1, yy=yy: c+yy(u, v)[..., None]*up if not innen else c+kreis(a0+(a1-a0)*u+versatz, 50.), ton=ton, minu=5)
def profil(m, c, pr, insel, seg, r, ton=1., nu=9, phase=0., winkel=(0, 2*np.pi), aussen=True):
    """Ring aus einem Querschnitt (r, y)"""
    pr = np.array(pr, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; l /= l[-1]; mi = pr.mean(0)
    for i in range(seg):
        a0, a1 = [winkel[0]+(winkel[1]-winkel[0])*(i+k)/seg+phase for k in (0, 1)]
        f = lambda u, v, a0=a0, a1=a1: c+kreis(a0+(a1-a0)*u, np.interp(v, l, pr[:, 0]))+np.interp(v, l, pr[:, 1])[..., None]*up
        m.fl(f, nu, len(pr), insel, lambda u, v: (.01+.98*u, .02+.96*(1-v)), innen=lambda u, v, a0=a0, a1=a1: c+kreis(a0+(a1-a0)*u, mi[0]-.02)+mi[1]*up, ton=ton, minu=3, minv=2)
def goldring(m, c, R, y, r, b=.24, d=.07, ton=1.): m.gruppe = 'ring'; profil(m, c, [(R-.05, y-b/2-.02), (R+d, y-b/2), (R+d*1.25, y-b*.3), (R+d*.85, y-b*.2), (R+d*.85, y+b*.2), (R+d*1.25, y+b*.3), (R+d, y+b/2), (R-.06, y+b/2+.03)], 'bronze', max(5, int(round(2*pi*R/1.25))), r, ton)
def kugel(m, p, g, ton=1.4, insel='bronze', n=7, st=(0, 1, 2)): m.rohr(lambda t: A(*p)+(np.asarray(t)[..., None]*2-1)*up*g, lambda v: g*np.sqrt(np.clip(1-(2*np.asarray(v)-1)**2, .0004, 1)), n+2, n, insel, ton=ton, st=st)
def spitze(m, p, h, g, ton=1.35):
    """Dachspitze: gedrehter goldener Knauf"""
    m.gruppe = 'ring'; m.rohr(lambda t: A(*p)+np.asarray(t)[..., None]*up*h, lambda v: g*np.interp(v, [0, .06, .10, .18, .26, .33, .42, .52, .60, .68, .80, 1], [1.5, 1.5, .8, .55, 1.0, 1.15, .9, .40, .55, .42, .22, .02]), 12, 22, 'bronze', ton=ton)
def achsen(a): n = A(np.sin(a), 0, np.cos(a)); t = A(np.cos(a), 0, -np.sin(a)); return t, n
def fenster(m, c, R, a, y, r, b=.34, h=.82, tief=.05, innen=False):
    """Bogenfenster: dunkle Tiefe, Rahmen aus hellen Steinen"""
    t, n = achsen(a); e = 1e-2; s = (R(y+e)-R(y-e))/(2*e) if callable(R) else 0.; R0 = R(y) if callable(R) else R; o = c+n*R0+up*y; hoch = nrm(up+n*s); n = nrm(np.cross(t, hoch)); n = n if n@achsen(a)[1] > 0 else -n
    if innen: n = -n
    m.gruppe = 'scharte'; T = np.linspace(0, 1, 11); bo = lambda x: h/2-b*.5+np.sqrt(np.clip(1-x*x, 0, 1))*b*.5
    m.fl(lambda u, v: o+((u-.5)*b)[..., None]*t+(-h/2+(bo(2*u-1)+h/2)*v)[..., None]*hoch+n*tief*1.1, 9, 3, 'dunkel', lambda u, v: (.1+.8*u, .1+.6*(1-v)), aussen=n, ton=.9, minu=5)
    X = np.stack([t, hoch, n]); w = .075
    for k in (-1, 1):
        for j in range(1): block(m, o+t*k*(b/2+w*.8)+hoch*(-h/2+(h-b*.5)*.5)+n*tief, X, (w, (h-b*.5)/2-.004, .085), r, r.uniform(.95, 1.12), .02, .006)
    for j in range(4): q = pi*(j+.5)/4; d = np.cos(q)*t+np.sin(q)*hoch; block(m, o+hoch*(h/2-b*.5)+d*(b/2+w*.8)+n*tief, np.stack([np.cross(d, n), d, n]), (.092, w, .09), r, r.uniform(1., 1.14), .02, .006, boden=True)
    block(m, o-hoch*(h/2+.05)+n*(tief+.03), X, (b/2+.15, .05, .11), r, 1.08, .02, .006, boden=True)
def krone(m, c, R, y, r, n=26, zinnen=10, dick=.42, winkel=(0, 2*np.pi), hof=.95):
    """Bruestung: zwei Lagen heller Platten rundum, Zinnen mit goldener Kappe"""
    m.gruppe = 'bruestung'; w = winkel[1]-winkel[0]
    for lage, (h, yy) in enumerate(((.34, y+.17), (.30, y+.49))):
        e = winkel[0]+w*(np.arange(n+1)+.5*lage*(w > 6))/n
        for i in range(n):
            a = (e[i]+e[i+1])/2+r.normal(0, .008); t, q = achsen(a); block(m, c+q*(R-dick/2+.03+r.normal(0, .008))+up*yy, np.stack([t, up, q]), (R*(e[i+1]-e[i])/2-.006, h/2-.004, dick/2+.03*lage), r, r.uniform(.92, 1.10), .035, .012)
    for i in range(zinnen):
        a = winkel[0]+w*(i+.5)/zinnen; t, q = achsen(a); p = c+q*(R-dick/2+.03); X = np.stack([t, up, q]); block(m, p+up*(y+.82), X, (.24, .22, dick/2+.06), r, r.uniform(1., 1.12), .04, .012); block(m, p+up*(y+1.07), X, (.285, .045, dick/2+.11), r, 1.25, .02, .004, insel='bronze'); block(m, p+up*(y+1.15), X, (.19, .05, dick/2-.01), r, 1.4, .035, .004, insel='bronze')
def austernplatte(m, p, aus, hoch, b, l, r, ton=1., woelb=.22, nu=19, nv=9, dicke=.09, minu=5, minv=4):
    """eine Austernschale: Schloss bei p, waechst in Richtung aus (Laenge l), Breite b; Rand wellig, Lagen als Stufen"""
    p, z = A(*p), nrm(A(*aus)); q = nrm(np.cross(A(*hoch), z)); n = np.cross(z, q); ph = r.uniform(0, 6, 6); sch = r.normal(0, .10)
    def F(u, v, d=0.):
        a = (u-.5)*2; br = b/2*np.sin(np.clip(.14+.80*v**.62, 0, 1)*pi*.60)**.8; rand = 1.03+.05*np.sin(a*3.1+ph[0])+.045*np.abs(np.sin(a*5.6+ph[1]))+.02*np.sin(a*13+ph[2])-.55*(1-np.sqrt(1-.97*a*a)); w = v*rand; k = (v**1.25*3.2)%1
        h = woelb*b*(1-a*a)*(.35+.9*v-.55*v*v)-.16*l*v*v+(.022*k**2+.035*np.sin(a*5+ph[3]+v*3)*v+.055*np.sin(a*11.2+2*ph[1])*v**5+.05*np.clip((v-.86)/.10, 0, 1))-d
        return p+(a*br*(1+.03*np.sin(v*9+ph[5]))+sch*l*v*v)[..., None]*q+(w*l)[..., None]*z+h[..., None]*n
    m.gruppe = 'auster'; m.fl(F, nu, nv, 'auster', lambda u, v: (.02+.96*u, .01+.98*v), aussen=n, ton=ton, minu=minu, minv=minv); m.fl(lambda u, v: F(u, v, dicke), nu, nv, 'auster', lambda u, v: (.02+.96*u, .01+.98*v), aussen=-n, ton=ton*.5, minu=minu, minv=3)
    m.fl(lambda u, v: F(u, 0*v+1, dicke*v), nu, 2, 'auster', lambda u, v: (.02+.96*u, .97+.02*v), aussen=z, ton=ton*1.12, minu=minu)
def austerndach(m, c, R, y, H, r, reihen):
    """Dach aus ueberlappenden Austernschalen, unterste Reihe zuerst: (Zahl, Lage 0..1, Laenge, Breite)"""
    m.gruppe = 'dach'; m.rohr(lambda t: c+up*(y+np.asarray(t)[..., None]*H*.97), lambda v: np.interp(v, [0, .3, .7, 1], [R*.80, R*.52, R*.22, .03]), 14, 6, 'dunkel', ton=1.)
    for n, q, l, b in reihen:
        ph = r.uniform(0, 6)
        for i in range(n):
            a = ph+2*pi*(i+r.normal(0, .10))/n; t, o = achsen(a); rr = R*(1-q)*.92; steil = r.uniform(.40, .58)+.10*(1-q); aus = nrm(o*1.-up*steil); austernplatte(m, c+o*rr*.52+up*(y+H*(.34+.86*q)+r.normal(0, .03)+.13*(i % 2)), aus, nrm(o*steil+up), b*r.uniform(.88, 1.15), l*r.uniform(.88, 1.14), r, r.uniform(.82, 1.12))
def kappe(m, c, R, H, r):
    ph = r.uniform(0, 6, 3); m.gruppe = 'auster'; K = lambda u: 1+.05*np.sin(2*pi*u*3+ph[0])+.07*np.abs(np.sin(pi*u*11+ph[1]))
    for d, sg in ((0., 1), (.05, -1)): m.fl(lambda u, v, d=d: c+kreis(2*pi*u, R*v*K(u))+(H*(1-v**.8)+.04*np.sin(2*pi*u*11+2*ph[1])*v**4-d)[..., None]*up, 45, 7 if sg > 0 else 2, 'auster', lambda u, v: (.02+.96*np.abs(2*u-1), .12+.87*v), aussen=up*sg, ton=1.05 if sg > 0 else .5, minu=9, minv=3)
def pocken(m, c, R, r, n, ymax=1.2, frei=None):
    """Seepocken in Nestern am Mauerfuss"""
    m.gruppe = 'pocke'; i = 0
    while i < n:
        a = r.uniform(0, 2*pi); y0 = abs(r.normal(0, ymax*.5))+.12
        for k in range(int(r.integers(3, 8))):
            b = a+r.normal(0, .075); y = max(.06, y0+r.normal(0, .15)); i += 1
            if frei is not None and not frei(b, y): continue
            t, o = achsen(b); g = r.uniform(.055, .135); p = c+o*(R(y)+.0)+up*y; d = nrm(o+up*.18); ll = r.uniform(.75, 1.1)
            m.rohr(lambda q, p=p, d=d, g=g, ll=ll: p-d*.03+np.interp(q, [0, .667, 1], [0, 1, .55])[..., None]*d*g*ll, lambda v, g=g: g*np.interp(v, [0, .333, .667, 1], [1.05, .82, .50, .02]), 6, 3, 'pocke', ton=r.uniform(.85, 1.15), klein=True)
def tangbuschel(m, c, R, r, n, ymax=1.0, frei=None):
    m.gruppe = 'tang'
    for i in range(n):
        a = r.uniform(0, 2*pi); y0 = r.uniform(.35, ymax)
        for k in range(6):
            b = a+r.normal(0, .06); y = y0+r.normal(0, .10)
            if frei is not None and not frei(b, y): continue
            t, o = achsen(b); l = r.uniform(.55, 1.05); w = r.uniform(.045, .085); sc = r.normal(0, .22); ph = r.uniform(0, 6); p = c+o*(R(y)+.03)+up*y
            def f(u, v, p=p, t=t, o=o, l=l, w=w, sc=sc, ph=ph): q = l*v; h = np.maximum(-q*.93, -p[1]+.03+.02*np.sin(v*9)); aus = .10*np.sin(v*pi*.8)+.10*v+np.maximum(0, q*.93-p[1])*.8+.14*v; return p+(((u-.5)*w*(1-.75*v**2))+sc*v*v*.5+.03*np.sin(v*8+ph))[..., None]*t+aus[..., None]*o+h[..., None]*up
            m.fl(f, 2, 6, 'tang', lambda u, v, ph=ph: (np.clip(ph/7+.1*u, 0, 1), .05+.9*v), aussen=nrm(o+up*.3), ton=r.uniform(.8, 1.2), klein=False, minv=3); m.p[-1]['zwei'] = 1
def stab(m, p, q, w, insel='bronze', ton=1.2, n=7, nv=2, w1=None, st=(0, 1, 2)): p, q = A(*p), A(*q); m.rohr(lambda t: p+np.asarray(t)[..., None]*(q-p), lambda v: w+((w1 or w)-w)*np.asarray(v), n, nv, insel, ton=ton, st=st)
def flagge(m, fuss, y1, r, richt, b=1.75, h=1.22, ton=1., ph=1.):
    """goldener Mast, oben ein Querholz, daran haengt das Tuch mit der Welle"""
    f = A(*fuss); d = nrm(A(*richt)); q = np.cross(d, up); m.gruppe = 'mast'; stab(m, f, f+up*y1, .062, n=9, nv=4, w1=.050); kugel(m, f+up*(y1+.07), .115); 
    for y in (.05, y1-h-.32): m.rohr(lambda t, y=y: f+up*(y+np.asarray(t)[..., None]*.16), lambda v: .105-.03*np.abs(2*v-1)**3, 9, 4, 'bronze', ton=1.3)
    o0, o1 = f+up*(y1-.12), f+up*(y1-.34)+d*(b+.18); stab(m, o0, o1, .036); kugel(m, o1+d*.05, .085); stab(m, o1, o1-up*(h+.12), .026); kugel(m, o1-up*(h+.18), .07); m.gruppe = 'tuch'
    def F(u, v, s=0.): w = .06+u*b; return f+d*w[..., None]+(up*(y1-.17-.22*w/(b+.18)-h*v*(1+.05*np.sin(u*pi))-.05*np.sin(u*pi)*(1-v))[..., None])+q*(.13*np.sin(u*6.5+v*1.6+ph)*np.sin(np.clip(u, 0, 1)*pi)**.6+.05*np.sin(u*13+v*3)*v+s)[..., None]
    for s, au in ((.010, q), (-.010, -q)): m.fl(lambda u, v, s=s: F(u, v, s), 21, 13, 'flagge', lambda u, v, au=au: (.005+.99*(u if d@np.cross(up, au) > 0 else 1-u), .005+.99*v), aussen=au, ton=ton, minu=8, minv=5)
    m.gruppe = 'seil'
    for u in np.linspace(.08, .95, 5): p = F(np.array(u), np.array(0.)); m.rohr(lambda t, p=p: p+up*.02+.055*(np.cos(np.asarray(t)*2*pi)[..., None]*up+np.sin(np.asarray(t)*2*pi)[..., None]*q), lambda v: .014+0*v, 5, 8, 'bronze', klein=True)
def felsen(m, r, L):
    """nasser Uferfels rund um den Bau"""
    m.gruppe = 'fels'
    for x, z, g, h in L:
        w = r.uniform(0, 3); X = np.stack([A(np.cos(w), r.normal(0, .1), np.sin(w)), A(r.normal(0, .12), 1, r.normal(0, .12)), A(-np.sin(w), 0, np.cos(w))]); ph = r.uniform(0, 6, 5); c = A(x, -.12, z)
        def f(u, v, ph=ph, g=g, h=h, c=c, w=w): a = 2*pi*u; k = np.cos(v*pi/2); eck = 1/np.maximum(np.abs(np.cos(a*2.5+ph[0]))**.6, .72)*.86; rr = g*np.clip(k, 0, 1)**.55*eck*(1+.13*np.sin(3*a+ph[1])+.07*np.sin(7*a+ph[2])+.05*np.sin(5*v+4*a+ph[3])); y = h*np.sin(v*pi/2)**.9*(1+.16*np.sin(2*a+ph[4])*k); return c+np.stack([rr*np.cos(a+w), y, rr*np.sin(a+w)*.82], -1)
        m.fl(f, 13, 7, 'fels', lambda u, v: (.02+.96*np.abs(2*u-1), .98-.80*v*min(1, h)), innen=lambda u, v, c=c: c+0*u[..., None], ton=r.uniform(.85, 1.15), minu=6, minv=3)
def tor(m, r, st):
    """Torhaus: goldener Bogen vor dunklem Gang, Fallgitter halb oben, Krabbenpanzer darueber"""
    c = M1; z0, z1 = c[2]+3.25, c[2]+4.45; g, hk = .98, 1.55; x = c[0]; n = A(0, 0, 1); sch = hk+g*1.05; bg = lambda q: hk+(sch-hk)*np.sqrt(np.clip(1-q*q, 0, 1)); B = 1.62; ob = 3.12; ex = A(1, 0, 0)
    m.gruppe = 'mauer'; hw = lambda y: B+.16*(1-y/ob)**1.5
    for s in (-1, 1):
        m.fl(lambda u, v, s=s: (lambda y: np.stack([x+s*(g+(hw(y)-g)*u), y, z1+.14*(1-y/ob)**1.5], -1))(ob*v), 3, 5, 'mauer', lambda u, v, s=s: (.35+.14*u*s, 1-ob*v/HM), aussen=n); m.fl(lambda u, v, s=s: (lambda y: np.stack([x+s*hw(y), y, z0-.6+(z1-z0+.6+.14*(1-y/ob)**1.5)*u], -1))(ob*v), 4, 5, 'mauer', lambda u, v: (.55+.36*u, 1-ob*v/HM), aussen=ex*s)
        m.fl(lambda u, v, s=s: np.stack([x+s*g+0*u, hk*v, z1-(z1-z0+.35)*u], -1), 3, 3, 'mauer', lambda u, v: (.1+.3*u, 1-hk*v/HM), aussen=-ex*s, ton=.62)
    m.fl(lambda u, v: (lambda q: np.stack([x+q*g, bg(q)+(ob-bg(q))*v, z1+.14*(1-(bg(q)+(ob-bg(q))*v)/ob)**1.5], -1))(2*u-1), 15, 3, 'mauer', lambda u, v: (.25+.4*u, 1-(bg(2*u-1)+(ob-bg(2*u-1))*v)/HM), aussen=n)
    m.fl(lambda u, v: np.stack([x-g*np.cos(pi*u), hk+(sch-hk)*np.sin(pi*u), z1-(z1-z0+.35)*v], -1), 13, 3, 'mauer', lambda u, v: (.2+.5*u, .4+.25*v), aussen=-up, ton=.5); m.fl(lambda u, v: (lambda q: np.stack([x+q*g, bg(q)*v, z0-.33+0*q], -1))(2*u-1), 9, 3, 'dunkel', lambda u, v: (.1+.8*u, 1-.9*v), aussen=n, ton=.8)
    m.fl(lambda u, v: np.stack([x+(2*u-1)*g, .05+.0*u, z1+.35-(z1-z0+.7)*v], -1), 3, 4, 'boden', lambda u, v: (.1+.4*u, .1+.4*v), aussen=up, ton=.95); m.gruppe = 'dach'; m.fl(lambda u, v: np.stack([x+(2*u-1)*(B+.02), ob+.0*u+.30*(1-v)**2, z0-.75+(z1-z0+.80)*v], -1), 3, 4, 'boden', lambda u, v: (.1+.7*u, .5+.4*v), aussen=up)
    m.gruppe = 'bogen'                                                # goldenes Gewaende, zwei Staebe und Beschlag
    T = np.linspace(0, 1, 60); q = np.where(T < .3, -1, np.where(T > .7, 1, 0)); PX = np.where(T < .3, -1., np.where(T > .7, 1., -np.cos((np.clip(T, .3, .7)-.3)/.4*pi))); PY = np.where(T < .3, hk*T/.3, np.where(T > .7, hk*(1-T)/.3, hk+(sch-hk)*np.sin((np.clip(T, .3, .7)-.3)/.4*pi))); K = lambda t, a: np.stack([x+np.interp(t, T, PX)*(g+a), np.interp(t, T, PY)+a*np.interp(t, T, np.sin(np.pi*np.clip((T-.3)/.4, 0, 1))), 0*np.asarray(t)+z1], -1)
    for i in range(8): t0, t1 = i/8, (i+1)/8; m.fl(lambda u, v, t0=t0, t1=t1: K(t0+(t1-t0)*u, -.02+.34*v)+n*(.10+.05*np.sin(v*pi))[..., None], 7, 5, 'bronze', lambda u, v: (.01+.98*u, .03+.94*v), aussen=n, ton=1.05, minu=4, minv=2)
    for a in (0., .33): m.rohr(lambda t, a=a: K(t, a)+n*.10, lambda v: .055+0*v, 7, 30, 'bronze', ton=1.3)
    for s in (-1, 1): block(m, (x+s*(g+.17), .24, z1+.13), np.eye(3), (.24, .25, .17), r, 1.15, .04, .006, insel='bronze'); block(m, (x+s*(g+.17), hk+.02, z1+.12), np.eye(3), (.235, .085, .15), r, 1.35, .03, .006, insel='bronze', boden=True)
    m.gruppe = 'gitter'
    for i in range(6): xx = x+g*(-1+(2*i+1)/6)*.98; yb = 1.42+.0*i; stab(m, (xx, yb, z1-.35), (xx, bg((xx-x)/g)-.01, z1-.35), .036, ton=.9, n=6); m.rohr(lambda t, xx=xx: A(xx, yb, z1-.35)-np.asarray(t)[..., None]*up*.20, lambda v: .055*(1-np.asarray(v)*.96), 6, 2, 'bronze', ton=1.)
    for y in (1.62, 2.0): stab(m, (x-g*.96 if y < 1.7 else x-g*.86, y, z1-.33), (x+g*.96 if y < 1.7 else x+g*.86, y, z1-.33), .034, ton=1.)
    panzer(m, A(x, ob+.10, z1-.02), r)
def panzer(m, c, r):
    """gestachelter Krabbenpanzer als Torwaechter: breiter Schild, Stirnrand mit Stacheln, zwei lange Seitenstacheln"""
    m.gruppe = 'panzer'; W, H, T = 1.45, 1.12, .50; ph = 1.3; kipp = lambda P: P
    um = lambda a: (1+.10*np.cos(2*a)+.05*np.cos(4*a+.3)-.10*np.clip(-np.sin(a), 0, 1)**2)
    def f(u, v): a = 2*pi*u; k = np.sin(v*pi/2)**.8; x = W*np.cos(a)*um(a)*k; y = H*np.sin(a)*um(a)*k; z = T*np.cos(v*pi/2)**.75-.16*y+.07*np.sin(x*4.2)*np.cos(y*3.1+.4)*np.cos(v*pi/2)+.10*np.exp(-(((np.abs(x)-.50)/.24)**2+((y-.15)/.30)**2)); return c+np.stack([x, y+.55-.0*z, z-.25*y*0], -1)
    m.fl(f, 29, 11, 'panzer', lambda u, v: (.5+.47*np.cos(2*pi*u)*v, .5-.47*np.sin(2*pi*u)*v), innen=lambda u, v: c+up*.55-A(0, 0, .3)+0*u[..., None], minu=10, minv=4)
    m.rohr(lambda t: c+np.stack([W*np.cos(2*pi*t)*um(2*pi*t), H*np.sin(2*pi*t)*um(2*pi*t)+.55, .03-.16*H*np.sin(2*np.pi*t)*um(2*np.pi*t)], -1), lambda v: .085+.025*np.sin(v*2*pi*19), 7, 44, 'panzer', ton=1.1)
    for a, l, w in ((8, 1.0, .17), (-13, .50, .11), (27, .50, .115), (44, .36, .09), (60, .30, .08), (76, .24, .07), (-32, .32, .085)):
        for s in (-1, 1):
            q = np.radians(a); p = c+A(s*W*np.cos(q)*um(q)*.95, H*np.sin(q)*um(q)*.95+.55, .05-.16*H*np.sin(q)*.95); d = nrm(A(s*np.cos(q), np.sin(q)*.9+.12, .10)); e = p+d*l; b = p+d*l*.55+up*(-.06 if a < 20 else .02)*l+A(0, 0, .10)*l; m.rohr(spl([p-d*.08, b, e+up*.10*l]), lambda v, w=w: w*(1-np.asarray(v)**1.5*.97), 8, 6, 'panzer', ton=1.5)
def vordach(m, r):
    c = M1; z = c[2]+4.52; x = c[0]; m.gruppe = 'tuch'; W = 1.55; y0, y1 = 3.04, 2.42; a = A(x-W, y0, z); 
    def F(u, v, d=0.): q = (2*u-1); bo = .115*np.abs(np.sin(u*pi*6))**.7; y = y0-(y0-y1)*np.minimum(v/.72, 1)**1.15-np.clip((v-.72)/.28, 0, 1)*(.22+bo)-.10*(1-q*q)*np.sin(np.minimum(v/.72, 1)*pi)-.05*(1-q*q); zz = z+1.12*np.minimum(v/.72, 1)+.03*np.sin(u*17+v*4)*v+.05*np.clip((v-.72)/.28, 0, 1); return np.stack([x+q*W*(1+.03*v), y-d, zz-d*.4], -1)
    for d, au, tn in ((0., A(0, 1, .7), 1.), (.02, A(0, -1, -.7), .6)): m.fl(lambda u, v, d=d: F(u, v, d), 37, 13, 'segel', lambda u, v: (.05+.90*u, .12+.86*v), aussen=au, ton=tn, minu=13, minv=5)
    m.gruppe = 'mast'; stab(m, (x-W-.12, y0+.02, z-.02), (x+W+.12, y0+.02, z-.02), .05); 
    for s in (-1, 1): kugel(m, (x+s*(W+.18), y0+.02, z-.02), .115); p = F(np.array(.5+.5*s), np.array(.72)); stab(m, p+A(s*.03, .02, 0), (x+s*(W+.03), 1.60, z-.02), .034); kugel(m, p+A(s*.05, .02, .04), .085)
    stab(m, F(np.array(0.), np.array(.72))+up*.02, F(np.array(1.), np.array(.72))+up*.02, .035)
def hafenturm(m, st, r):
    c = M1; Y = 5.0; weg = lambda a, y: not (abs((a+pi) % (2*pi)-pi) < .50 and y < 3.6); m.gruppe = 'mauer'; rund(m, c, P1, 0, Y, r, ph=1.); m.gruppe = 'mauer'; Ri = 2.44
    goldring(m, c, float(P1(Y))-.02, Y-.03, r, .30, .10); krone(m, c, float(P1(Y))+.10, Y+.10, r, 26, 10, .46)
    m.gruppe = 'mauer'; rund(m, c, lambda y: Ri+0*np.asarray(y), Y-1.05, Y+.70, r, .90, innen=True, lo=1.5-Y+2.3, ph=0); m.gruppe = 'dach'; m.fl(lambda u, v: c+np.stack([(2*u-1)*Ri*np.sqrt(1-.5*(2*v-1)**2), 0*u+Y-1., (2*v-1)*Ri*np.sqrt(1-.5*(2*u-1)**2)], -1), 13, 13, 'boden', lambda u, v: (.01+.98*u, .01+.98*v), aussen=up, minu=7, minv=7)
    for i in range(10): a = 2*pi*i/10; fenster(m, c, Ri-.0, a, Y-.42, r, .36, .72, .02, innen=True)
    for a, y in ((-1.02, 3.55), (1.0, 3.5), (1.55, 1.75), (-1.5, 1.7), (2.35, 3.4), (-2.3, 3.5), (3.1, 2.0)): fenster(m, c, P1, a, y, r)
    tor(m, r, st); pocken(m, c, P1, r, 100, 1.0, weg); tangbuschel(m, c, P1, r, 15, .95, weg)
    flagge(m, c+A(.95, Y-1., .15), 4.75, r, (-.95, 0, .34), 1.95, 1.35)
    m.gruppe = 'mast'; L = [c+A(np.sin(a)*2.62, Y+1.12, np.cos(a)*2.62) for a in (2.02, -2.02)]; E = [c+A(np.sin(a)*2.62, Y+.85, np.cos(a)*2.62) for a in (1.40, -1.40)]                                  # Sturmsegel
    for p in L: stab(m, p-up*.4, p+up*.95, .055); kugel(m, p+up*1.0, .095)
    segel(m, (L[1]+up*.85, L[0]+up*.85, E[0]+up*.18, E[1]+up*.18), .42, r, 1., 31, 11, zer=lambda u: 1-.0*u, insel='tuch')
def austernturm(m, r):
    c = M2; Y = 7.6; weg = lambda a, y: True; m.gruppe = 'mauer'; rund(m, c, P2, 0, 4.0, r, ph=2.2, versatz=.4); m.gruppe = 'mauer'; rund(m, c, P2, 4.0, Y, r, ph=2.2, versatz=1.3, lo=2.6)
    goldring(m, c, float(P2(4.))-.01, 4.0, r, .24, .07); goldring(m, c, float(P2(Y))-.02, Y-.62, r, .28, .10); krone(m, c, float(P2(Y))+.12, Y-.46, r, 20, 0, .4)
    for i in range(9): fenster(m, c, float(P2(Y))-.10, 2*pi*(i+.5)/9, Y+.42, r, .34, .66, .06)
    m.gruppe = 'mauer'; rund(m, c, lambda y: float(P2(Y))-.10+0*np.asarray(y), Y-.1, Y+1.0, r, .8, lo=5.4)
    for a, y in ((-.25, 6.05), (1.15, 5.9), (.95, 2.6), (2.0, 2.4), (2.6, 6.), (1.95, 5.2), (-1.7, 6.0), (2.9, 3.)): fenster(m, c, P2, a, y, r)
    austerndach(m, c, 2.62, Y+.62, 1.95, r, [(6, .0, 2.15, 2.95), (5, .36, 2.0, 2.75)]); kappe(m, c+up*(Y+2.10), 1.30, .72, r); spitze(m, c+up*(Y+2.72), .95, .135)
    pocken(m, c, P2, r, 80, 1.0); tangbuschel(m, c, P2, r, 14, .95); a = .47; t, n = achsen(a); p = c+n*(2.20)+up*6.55; banner(m, p[0], p[1], p[2], r, .92, 3.35, 1., n, .035)
def leuchtturm(m, r):
    c = M3; Y = 9.6; m.gruppe = 'mauer'; rund(m, c, P3, 0, 4.6, r, ph=3.1, versatz=.2); m.gruppe = 'mauer'; rund(m, c, P3, 4.6, Y, r, ph=3.1, versatz=1., lo=4.6-1.3+.0, seg=2, nu=21); goldring(m, c, float(P3(4.6)), 4.6, r, .20, .06)
    m.gruppe = 'ring'
    for i in range(8):                                                 # Goldrippen am Schaft
        a = 2*pi*(i+.5)/8; t, n = achsen(a)
        for q in range(4): y0, y1 = 1.4+q*2.05, 1.4+(q+1)*2.05; m.fl(lambda u, v, y0=y0, y1=y1, t=t, n=n, a=a: (lambda y: c+n*(P3(y)+welle_r(a-1., y, 3.1)*0+.075*np.sin(u*pi)**.6+.0)[..., None]+t*((u-.5)*.17)[..., None]+y[..., None]*up)(y0+(y1-y0)*v), 5, 4, 'bronze', lambda u, v: (.02+.96*v, .02+.96*u), aussen=n, ton=1.1, minu=3, minv=2)
    for a, y in ((.0, 7.7), (.0, 5.9), (-.80, 6.8), (1.55, 7.2), (2.4, 5.6), (3.1, 7.6), (-1.6, 5.2), (-2.4, 3.4)): fenster(m, c, P3, a, y, r, .30, .74)
    m.gruppe = 'ring'; profil(m, c, [(1.2, Y-.75), (1.45, Y-.35), (1.92, Y-.10), (1.98, Y), (1.98, Y+.10), (1.90, Y+.14), (1.0, Y+.14)], 'bronze', 9, r, 1.); m.gruppe = 'ring'
    for i in range(14): a = 2*pi*i/14; t, n = achsen(a); p = c+n*1.86+up*(Y+.12); stab(m, p, p+up*.72, .040, n=6); kugel(m, p+up*.76, .072, n=5)
    for y, w in ((Y+.48, .026), (Y+.78, .042)): m.rohr(lambda t, y=y: c+kreis(2*pi*np.asarray(t), 1.86)+up*y, lambda v, w=w: w+0*v, 6, 42, 'bronze', ton=1.25)
    m.gruppe = 'mauer'; rund(m, c, lambda y: 1.10+0*np.asarray(y), Y+.1, Y+1.05, r, lo=Y-1.9, seg=1, nu=25); 
    for i in range(6): fenster(m, c, 1.08, 2*pi*(i+.5)/6, Y+.55, r, .28, .60, .03)
    goldring(m, c, 1.12, Y+1.10, r, .20, .10); m.gruppe = 'laterne'
    m.fl(lambda u, v: c+kreis(2*pi*u, .98+0*u)+(Y+1.18+1.12*v)[..., None]*up, 25, 3, 'glut', lambda u, v: (2*np.abs(u-.5)*.98+.01, .02+.96*(1-v)), innen=lambda u, v: c+(Y+1.2+v)[..., None]*up, ton=1.2, minu=9)
    for i in range(16): a = 2*pi*i/16; t, n = achsen(a); p = c+n*1.0+up*(Y+1.18); stab(m, p, p+up*1.14, .030, n=5)
    for y in (Y+1.55, Y+1.93): m.rohr(lambda t, y=y: c+kreis(2*pi*np.asarray(t), 1.0)+up*y, lambda v: .026+0*v, 5, 32, 'bronze', ton=1.2)
    goldring(m, c, 1.05, Y+2.36, r, .18, .12); austerndach(m, c, 1.50, Y+2.36, 1.15, r, [(6, .0, 1.20, 1.72)]); kappe(m, c+up*(Y+2.92), .98, .56, r); spitze(m, c+up*(Y+3.40), .80, .11)
    pocken(m, c, P3, r, 40, .9); tangbuschel(m, c, P3, r, 8, .9)
    for s in (-1, 1): t, n = achsen(s*1.25); p = c+n*1.98+up*(Y-1.05); m.gruppe = 'mast'; stab(m, c+n*1.2+up*(Y-.9), p, .05); flagge(m, p, 3.05, r, n*A(1, 0, 1)+A(0, 0, .15), 1.45, 1.15, ph=s)
def zwischenmauer(m, r):
    """Mauerstueck mit Bruestung, das Hafenturm und Austernturm verbindet"""
    c = A(1.55, 0, .05); R = lin([0, .5, 1.6, 4.35], [2.35, 2.12, 1.80, 1.50]); Y = 4.35; w = (.15, 2.5); m.gruppe = 'mauer'; rund(m, c, R, 0, Y, r, seg=1, winkel=w, ph=4.); goldring(m, c, 1.50, Y-.02, r, .22, .07); krone(m, c, 1.60, Y+.08, r, 9, 3, .36, (.0, 2.7)); m.gruppe = 'dach'; m.fl(lambda u, v: c+np.stack([(2*u-1)*1.4, 0*u+Y-.1, (2*v-1)*1.4], -1), 3, 3, 'boden', lambda u, v: (.1+.6*u, .1+.6*v), aussen=up); fenster(m, c, R, 1.05, 2.9, r); fenster(m, c, R, 1.75, 1.6, r); pocken(m, c, R, r, 24, .8, lambda a, y: .1 < a < 2.5); tangbuschel(m, c, R, r, 5, .9, lambda a, y: .1 < a < 2.5)
def grossaustern(m, r):
    for s in (-1, 1):
        t = nrm(A(s*.34, 0, 1)); p = A(M1[0]+s*2.50, .10, M1[2]+3.62); austernplatte(m, p, nrm(up+t*-.13), t, 2.15, 2.75, r, 1.05, .20, 23, 19, .09, 9, 7); m.gruppe = 'ring'; m.rohr(lambda q: p-up*.16+up*.5*np.asarray(q)[..., None], lambda v: .46-.05*np.abs(2*np.asarray(v)-1)**4, 14, 5, 'bronze', ton=1.1); m.gruppe = 'pocke'
        for k in range(9): a = r.uniform(-1.2, 1.2); b = p+A(s*.12, 0, 0)+A(np.sin(a)*.62, r.uniform(.1, .5), np.cos(a)*.42); g = r.uniform(.07, .14); m.rohr(lambda q, b=b, g=g: b+np.interp(q, [0, .7, .85, 1], [0, 1, .9, .55])[..., None]*nrm(t+up*.3)*g, lambda v, g=g: g*np.interp(v, [0, .3, .7, .85, 1], [1.05, .85, .52, .36, .02]), 7, 5, 'pocke', klein=True)
def geschuetz(m, r):
    """Harpunengeschuetz im Hof"""
    c = M1+A(-.35, 4., .75); m.gruppe = 'geschuetz'; d = nrm(A(-.25, .16, 1.)); q = nrm(np.cross(up, d)); h = np.cross(d, q); o = c+up*.95
    for a in (0, 2.1, 4.2): stab(m, o-up*.1, c+A(np.sin(a+.6)*.55, 0, np.cos(a+.6)*.55), .075, 'holz', 1.1, 7, 2, .06)
    block(m, o+d*.05, np.stack([q, h, d]), (.12, .10, .95), r, 1.1, .03, .01, insel='holz', boden=True); block(m, o+d*.72+h*.04, np.stack([q, h, d]), (.20, .13, .10), r, 1.1, .03, .01, insel='bronze', boden=True)
    for s in (-1, 1): m.rohr(spl([o+d*.72+q*s*.12, o+d*.82+q*s*.55, o+d*.50+q*s*1.02]), lambda v: .072-.045*np.asarray(v), 8, 8, 'holz', ton=1.2); m.gruppe = 'seil'; stab(m, o+d*.50+q*s*1.0+h*.03, o-d*.45+h*.12, .016, 'seil', 1.2, 5); m.gruppe = 'geschuetz'
    stab(m, o-d*.55+h*.15, o+d*1.25+h*.15, .030, 'holz', 1.3, 6); m.rohr(lambda t: o+d*1.22+h*.15+np.asarray(t)[..., None]*d*.36, lambda v: .085*(1-np.asarray(v)*.97), 6, 3, 'bronze', ton=1.5)
def bau(st):
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(2024); m.gruppe = 'sockel'
    def ufer(u, v): a = 2*pi*u; R = 6.1*(1+.030*np.sin(3*a+1)+.022*np.sin(7*a)+.020*np.sin(15*a)+.016*np.sin(23*a+2)); y = .16*np.clip((1-v)*5, 0, 1)**.7-.10*v**6; return np.stack([R*v*np.sin(a), y, R*v*np.cos(a)], -1)
    for i in range(4): m.fl(lambda u, v, i=i: ufer((i+u)/4, v), 25, 8, 'boden', lambda u, v, i=i: (.5+.47*v*np.sin(pi/2*(i+u)), .5+.47*v*np.cos(pi/2*(i+u))), aussen=up, ton=.9, minu=5, minv=3)
    hafenturm(m, st, r); r = np.random.default_rng(77)
    L = [(-5.5, 2.5, .55, .6), (-5.4, 1.3, .8, .75), (-4.9, 3.9, .6, .5), (-3.9, 5.0, .45, .35), (2.7, 4.2, .75, .7), (3.6, 3.4, .5, .45), (1.7, 5.3, .42, .35), (-5.2, -1.2, .6, .5)]
    if st == 1: L += [(-1.4, -3.7, 1.1, .7), (-2.9, -4.1, .7, .5), (5.0, -.7, .6, .45)]
    else: L += [(5.7, .2, .55, .5), (5.6, -3.8, .65, .6), (4.4, -4.9, .55, .45)]
    if st < 3 and st > 1: L += [(-1.4, -3.7, 1.1, .7), (-2.9, -4.1, .7, .5)]
    if st == 3: L += [(-4.1, -3.9, .7, .6), (-3.3, -5.2, .55, .45), (.7, -5.0, .6, .5)]
    felsen(m, r, L)
    if st == 1:                                                        # Fundament des naechsten Turms, Steine und Balken liegen bereit
        q = np.random.default_rng(55); m.gruppe = 'mauer'; zack = lambda a: .75+.32*np.sin(3*a+.6)+.13*np.sin(np.floor(a*4)*2.4); rund(m, M2, P2, 0, 1.3, q, seg=4, nu=25, ph=2.2, versatz=.4, oben=zack); rund(m, M2, lambda y: 2.05+0*np.asarray(y), 0, 1.3, q, .7, seg=3, nu=25, innen=True, oben=zack, ph=2.2, versatz=.4)
        for i in range(22): a = 2*pi*i/22; t, n = achsen(a+.4); block(m, M2+n*2.36+up*(float(zack(np.array(a)))+.02), np.stack([t, up, n]), (.32, q.uniform(.10, .19), .30), q, q.uniform(.9, 1.1), .04, .03, bruch=.2)
        for x, y, z, w in ((5.2, .22, 1.2, .3), (4.6, .22, 1.7, 1.1), (4.95, .60, 1.45, .7), (3.9, .22, 1.35, .1)): block(m, (x, y, z), np.stack([A(np.cos(w), 0, np.sin(w)), up, A(-np.sin(w), 0, np.cos(w))]), (.34, .19, .24), q, 1.1, .04, .02)
        for k in range(4): stab(m, (.9+.26*k, .20+.0*k, -4.9), (1.6+.25*k, .22, -2.7), .12, 'holz', 1., 8, 3)
        pocken(m, M2, P2, q, 40, .5)
    if st > 1: austernturm(m, np.random.default_rng(31)); vordach(m, np.random.default_rng(32))
    if st > 2: leuchtturm(m, np.random.default_rng(33)); zwischenmauer(m, np.random.default_rng(34)); grossaustern(m, np.random.default_rng(35)); geschuetz(m, np.random.default_rng(36))
    return fertig(m), dict(nr=st)
if __name__ == '__main__':
    for st in (1, 2, 3): m, _ = bau(st); d = m.spiel(); print(st, [len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
