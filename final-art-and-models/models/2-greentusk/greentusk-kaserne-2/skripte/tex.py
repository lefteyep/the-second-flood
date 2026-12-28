"""Bilder der Greentusk-Kaserne: ein gemeinsamer Atlas (2048) fuer alle Stufen und die Ruine. Alles als Hoehe in Metern gezeichnet, Farbe darauf.
python3 tex.py [Teile]  -> out/atlas.npz (doppelte Groesse) und out/atlas_*.png"""
import numpy as np, cv2, os, sys
from multiprocessing import Pool
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
MAT = '/mnt/project-files/footmen/bilder/v3/material/'
N = 2048; SS = 2
# Insel: x, y, Breite, Hoehe in Atlaspunkten (2048) und die Breite in Metern
INSEL = dict(mauer=(0, 0, 1024, 896, 4.6), platte1=(1024, 0, 512, 512, 1.8), platte2=(1536, 0, 512, 512, 1.8), amb=(1024, 512, 512, 256, 5.3), pfeiler=(1024, 768, 512, 256, 4.7), segel=(1536, 512, 512, 512, 4.2),
             stein=(0, 896, 640, 512, 3.0), bretter=(640, 896, 256, 384, 1.6), dorn=(896, 896, 128, 512, .30), banner=(1024, 1024, 320, 704, 1.1), horn=(1344, 1024, 704, 448, 3.0),
             erde=(0, 1408, 448, 448, 5.0), boden=(448, 1408, 448, 448, 4.2), leiste=(896, 1408, 128, 512, .30), wimpel=(0, 1856, 896, 192, 3.7), eisen=(1344, 1472, 256, 256, 1.0), holz=(1600, 1472, 256, 256, .60), glut=(1856, 1472, 192, 256, 1.0),
             kohle=(1024, 1728, 320, 320, 1.6), rest=(1344, 1728, 512, 192, 3.0), dunkel=(1856, 1728, 192, 192, 2.0), seil=(1344, 1920, 128, 128, .20), band=(1472, 1920, 576, 128, 2.4))
RAND = 8
hexs = lambda h: np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)/255
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def rausch(S, f, o=4, seed=0):
    r = np.random.default_rng(seed); out = np.zeros(S, np.float32); a = 1.; s = 0
    for k in range(o):
        g = r.normal(0, 1, (max(2, int(f[0]*2**k))+3, max(2, int(f[1]*2**k))+3)).astype(np.float32); out += a*cv2.resize(g, (S[1], S[0]), interpolation=cv2.INTER_CUBIC); s += a*a; a *= .55
    return out/np.sqrt(s)
_mat = {}
def malerei(name, S, mpp, kachel=2.2, seed=0, dreh=False):
    """Abweichung einer gemalten Platte von ihrer Mittelfarbe (Faktor um 1)"""
    if name not in _mat:
        a = cv2.imread(MAT+name+'.png')[..., ::-1].astype(np.float32)/255; _mat[name] = a/np.maximum(cv2.GaussianBlur(a, (0, 0), 260), .03)
    a = _mat[name]; r = np.random.default_rng(seed); 
    if dreh: a = np.rot90(a)
    k = kachel/2048/mpp; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); ox, oy = r.integers(0, a.shape[1]), r.integers(0, a.shape[0])
    return np.take(np.take(a, (np.arange(S[0])+oy) % a.shape[0], 0), (np.arange(S[1])+ox) % a.shape[1], 1)
def leisten(S, linien, mpp, hoch=.5, maske=None):
    """runde Leisten: Hoehe = halbe Breite * hoch; je Hoehenschritt erst alle breiten, dann die schmaleren"""
    H = np.zeros(S, np.float32); nst = 7
    for q in range(nst):
        c = q/nst; br = np.sqrt(1-c*c)
        for P, w0, w1 in linien:
            m = len(P)-1
            for i in range(m):
                w = w0+(w1-w0)*(i+.5)/m; px = w/mpp*br
                a, b = P[i]/mpp, P[i+1]/mpp; h = w*.5*hoch*(np.sqrt(1-br*br) if q else .18)+1e-5
                if px < .7: continue
                T = (int(a[0]*16), int(a[1]*16)), (int(b[0]*16), int(b[1]*16)); x0 = int(max(0, min(a[0], b[0])-px-2)); x1 = int(max(a[0], b[0])+px+3); y0 = int(max(0, min(a[1], b[1])-px-2)); y1 = int(max(a[1], b[1])+px+3)
                R = H[y0:y1, x0:x1]
                if not R.size: continue
                L = np.zeros(R.shape, np.uint8); cv2.line(L, (T[0][0]-x0*16, T[0][1]-y0*16), (T[1][0]-x0*16, T[1][1]-y0*16), 255, max(1, int(round(px))), cv2.LINE_AA, 4); np.maximum(R, h*(L/255.), out=R)
    H = cv2.GaussianBlur(H, (0, 0), .9)
    return H if maske is None else H*maske
class I:
    def __init__(s, name):
        x, y, w, h, m = INSEL[name]; s.S = (h*SS, w*SS); s.mpp = m/(w*SS); s.m = (m, m*h/w); s.name = name
        s.Y, s.X = np.mgrid[0:h*SS, 0:w*SS].astype(np.float32); s.X = (s.X+.5)*s.mpp; s.Y = (s.Y+.5)*s.mpp
        s.H = np.zeros(s.S, np.float32); s.C = np.ones(s.S+(3,), np.float32)*.5; s.T = np.zeros(s.S, np.float32); s.R = np.full(s.S, .7, np.float32); s.M = np.zeros(s.S, np.float32); s.G = np.zeros(s.S, np.float32)
    def misch(s, m, c): s.C += (np.asarray(c, np.float32)-s.C)*np.clip(m, 0, 1)[..., None]
    def fertig(s, fuge=.55, kante=.35, weit=.030):
        """Vertiefungen dunkler, Grate heller: gemalter Eindruck aus der Form"""
        b = cv2.GaussianBlur(s.H, (0, 0), max(1., weit/s.mpp)); d = (s.H-b); q = np.percentile(np.abs(d), 96)+1e-5; d = np.clip(d/q, -1.3, 1.3); f = cv2.GaussianBlur(s.H, (0, 0), 1.2*SS); e = s.H-f; qe = np.percentile(np.abs(e), 97)+1e-5; e = np.clip(e/qe, -1, 1)
        s.C *= np.where(d < 0, 1+fuge*.62*d, 1+kante*.22*d)[..., None]; s.C *= np.where(e < 0, 1+.30*e, 1+.10*e)[..., None]; s.C = np.clip(s.C, 0, 1); s.R = np.clip(s.R-.10*np.clip(d, 0, 1)+.15*np.clip(-d, 0, 1), .3, 1); return s

def per(S, f, o=4, seed=0, x=True):
    """Rauschen, das links und rechts (und bei Bedarf oben und unten) nahtlos ist"""
    a = rausch((S[0], S[1]*2), (f[0], f[1]*2), o, seed); w = sm(0, 1, np.linspace(0, 1, S[1], dtype=np.float32)); b = a[:, :S[1]]*w+a[:, S[1]:]*(1-w); return b/np.sqrt(w*w+(1-w)*(1-w))
def nahtlos(m, name):
    """gemalte Platte, links und rechts nahtlos ueberblendet"""
    b = malerei(name, (m.S[0], int(m.S[1]*1.25)), m.mpp, 2.6, 5); n = m.S[1]; k = b.shape[1]-n; w = sm(0, 1, np.linspace(0, 1, k, dtype=np.float32))[None, :, None]; a = b[:, :n].copy(); a[:, :k] = b[:, :k]*w+b[:, n:n+k]*(1-w); return a
def steine(s, reihen, breiten, r, fuge=.011, rund=.05, hub=.012, period=True):
    """Quaderverband: Kennzahl je Stein, Abstand zum Rand; Raender leicht verwackelt, Ecken abgeschlagen"""
    m, h = s.m; wx = s.X+.0055*per(s.S, (22, 25), 3, 71); wy = s.Y+.005*per(s.S, (22, 25), 3, 72); D = np.zeros(s.S, np.float32); K = np.zeros(s.S, np.int32); H = np.zeros(s.S, np.float32); yo = 0.; k = 0; T = [0.]
    for i, hh in enumerate(reihen):
        b = []; 
        while sum(b) < m-.3: b.append(r.uniform(*breiten))
        b = np.array(b)*m/sum(b); x0 = np.r_[0, np.cumsum(b)]+r.uniform(0, .5); ry = (wy >= yo) & (wy < yo+hh); 
        for j in range(len(b)):
            k += 1; c = (x0[j]+x0[j+1])/2; dx = (wx-c+m/2) % m-m/2; q = ry & (np.abs(dx) <= b[j]/2)
            if not q.any(): continue
            a = b[j]/2-np.abs(dx[q]); e = np.minimum(wy[q]-yo, yo+hh-wy[q]); d = np.minimum(a, e); ecke = rund-np.hypot(np.maximum(rund-a, 0), np.maximum(rund-e, 0)); ab = r.uniform(0, .10) if r.random() < .30 else 0; sx, sy = r.choice([-1, 1], 2); schlag = (b[j]/2-sx*dx[q])+(hh/2-sy*(wy[q]-yo-hh/2))-ab*1.6; d = np.minimum(np.minimum(d, np.where(ecke < d, ecke, d)), schlag*.7); D[q] = d; K[q] = k; H[q] = hub*r.normal()+r.normal(0, .02)*dx[q]+r.normal(0, .02)*(wy[q]-yo-hh/2)
        yo += hh; T.append(yo)
    return D, K, H
def sandstein(s, seed, grund, kachel=2.6):
    ma = nahtlos(s, 'fels'); mb = malerei('ocker-erde', s.S, s.mpp, 3.2, seed); s.C[:] = grund; s.C *= (1+.42*(ma-1))*(1+.12*(mb-1)); s.C *= (1+.06*per(s.S, (5, 6), 4, seed+1))[..., None]
def risse(s, seed, n, lang=(.3, .9), w=.007):
    r = np.random.default_rng(seed); L = []; m, h = s.m
    for i in range(n):
        p = np.array([r.uniform(0, m), r.uniform(0, h)]); a = r.uniform(0, 6.3); l = r.uniform(*lang); P = [p]
        for k in range(12): a += r.normal(0, .55); P.append(P[-1]+l/12*np.array([np.cos(a), np.sin(a)]))
        L.append((np.array(P), w*r.uniform(.7, 1.5), w*.4))
    return leisten(s.S, L, s.mpp, 1.)


EISEN = hexs('4a494a'); RUSS = hexs('1d1b1a'); ROST = hexs('5d4030'); BASALT = hexs('49464a'); FUGE = hexs('1c1916'); GLUT = hexs('ff7a1e')
ROWS = [.38, .33, .42, .31, .39, .35, .43, .34, .40, .32, .36]
def basalt(s, seed, grund):
    ma = nahtlos(s, 'fels'); g = ma.mean(-1, keepdims=True); s.C[:] = grund; s.C *= 1+.60*(g-1); s.C *= (1+.09*per(s.S, (5, 6), 4, seed+1))[..., None]
def mauer():
    """grob gebrochene Basaltbloecke, schief gestapelt, tiefe schwarze Fugen, unten Schlacke, oben Russ"""
    s = I('mauer'); r = np.random.default_rng(303); m, h = s.m; s.X += .022*per(s.S, (7, 8), 3, 371); s.Y += .018*per(s.S, (7, 8), 3, 372); R = np.array(ROWS)*h/sum(ROWS); D, K, Hs = steine(s, R, (.36, .82), r, rund=.05, hub=.026)
    basalt(s, 305, BASALT); t = np.random.default_rng(308).normal(0, 1, K.max()+2); s.C *= (1+.16*t[K])[..., None]; s.C *= 1+.03*np.random.default_rng(309).normal(0, 1, K.max()+2)[K][..., None]*np.array([1, .2, -1], np.float32)
    fl = per(s.S, (11, 13), 5, 321); fe = per(s.S, (80, 90), 3, 322); stufe = cv2.GaussianBlur(np.floor(per(s.S, (7, 9), 3, 323)*1.8)/1.8, (0, 0), 3.); g = np.sqrt(np.clip(D/.06, 0, 1)); f = sm(.004, .02, D); ri = risse(s, 324, 34, (.3, 1.1), .009)
    s.H = .055*g+Hs*f+fl*.006+stufe*.011*f+fe*.0012-ri*1.8; s.misch(sm(.3, 1.5, per(s.S, (5, 6), 5, 325))*.55, hexs('332e2a')); s.misch(sm(.7, 1.7, stufe+.4*fl)*.30, hexs('837a70')); s.misch(sm(.002, .006, ri)*.6, FUGE); s.misch((1-sm(.002, .026, D))*.9, FUGE)
    s.misch(np.exp(-((D-.035)/.014)**2)*.28, hexs('8d8478')); s.misch(sm(.4, 1.5, per(s.S, (12, 8), 5, 327))*.35, hexs('5c3d2a')); s.misch(sm(.4, 1.5, per(s.S, (3, 14), 4, 328)-1.2*s.Y/h+.4)*.55, RUSS); s.R[:] = .9; return s.fertig(.65, .55)
def stein():
    s = I('stein'); ma = malerei('fels', s.S, s.mpp, 2.2, 318); g = ma.mean(-1, keepdims=True); fl = rausch(s.S, (8, 9), 4, 340); stufe = cv2.GaussianBlur(np.floor(rausch(s.S, (7, 8), 3, 341)*1.8)/1.8, (0, 0), 3.); fe = rausch(s.S, (110, 130), 3, 342); ri = risse(s, 344, 30, (.2, .7), .008)
    s.C[:] = hexs('5c5750'); s.C *= 1+.6*(g-1); s.C *= (1+.08*fl+.01*fe)[..., None]; s.misch(sm(.4, 1.7, rausch(s.S, (6, 7), 5, 319))*.5, hexs('37322d')); s.misch(sm(.7, 1.7, stufe+.4*fl)*.35, hexs('8a8176')); s.misch(sm(.6, 1.8, rausch(s.S, (9, 8), 5, 320))*.30, hexs('63422c')); s.misch(sm(.002, .006, ri)*.6, FUGE)
    s.H = cv2.GaussianBlur(fl*.005+stufe*.008, (0, 0), 2.)-ri*1.5+fe*.0007; s.R[:] = .9; return s.fertig(.45, .45)
def boden():
    s = I('boden'); r = np.random.default_rng(333); h = s.m[1]; s.X += .05*per(s.S, (7, 7), 3, 331); R = np.array([.62, .5, .7, .55, .66, .52, .65]); R = R*h/R.sum(); D, K, Hs = steine(s, R, (.45, 1.0), r, rund=.08, hub=.018); basalt(s, 334, hexs('4d4843')); t = np.random.default_rng(335).normal(0, 1, K.max()+2); s.C *= (1+.13*t[K])[..., None]; g = np.sqrt(np.clip(D/.07, 0, 1)); s.H = .032*g+Hs*sm(.004, .02, D)+per(s.S, (12, 12), 5, 336)*.004; s.misch((1-sm(.003, .025, D))*.8, FUGE); s.misch(sm(.2, 1.4, per(s.S, (4, 5), 5, 338))*.5, hexs('2b2622')); s.R[:] = .93; return s.fertig(.6, .45)
def erde():
    """Asche und Schlacke am Mauerfuss"""
    s = I('erde'); f = per(s.S, (7, 9), 5, 351); st = sm(1.0, 1.6, per(s.S, (40, 46), 3, 353)); mb = malerei('ocker-erde', s.S, s.mpp, 3., 354); s.C[:] = hexs('4c4038'); s.C *= (1+.14*f)[..., None]; s.C *= 1+.5*(mb.mean(-1, keepdims=True)-1); s.misch(st*.7, hexs('6b635b')); s.misch(sm(.3, 1.3, per(s.S, (9, 10), 5, 355))*.6, hexs('27221f')); s.misch(sm(.9, 1.8, per(s.S, (8, 9), 5, 356))*.4, hexs('6d452c')); s.H = f*.014+st*.022; s.R[:] = .97; return s.fertig(.45, .4)
def zellen(s, seed, d, wack=.35):
    """Hammerfelder: je Bildpunkt Kennzahl, Abstand zur Feldgrenze und Lage zum Feldmittelpunkt"""
    r = np.random.default_rng(seed); m, h = s.m; gy, gx = np.mgrid[-d:h+d:d, -d:m+d:d]; gx = gx+d*.5*(np.arange(gx.shape[0]) % 2)[:, None]; P = np.stack([gx.ravel(), gy.ravel()], -1); P += r.normal(0, wack*d, P.shape)
    x = s.X+.16*d*rausch(s.S, (h/d*1.5, m/d*1.5), 3, seed+1); y = s.Y+.16*d*rausch(s.S, (h/d*1.5, m/d*1.5), 3, seed+2); a, k = cKDTree(P).query(np.stack([x.ravel(), y.ravel()], -1), 2)
    k0, k1 = P[k[:, 0]], P[k[:, 1]]; grenze = (a[:, 1]**2-a[:, 0]**2)/(2*np.linalg.norm(k0-k1, axis=1)+1e-6)
    f = lambda q: q.reshape(s.S).astype(np.float32)
    return f(k[:, 0]).astype(int), f(grenze), f(x.ravel()-k0[:, 0]), f(y.ravel()-k0[:, 1]), len(P)
ZUNDER = hexs('363234'); BLANK = hexs('76706b'); KANTE = hexs('c6b8aa'); FRISCH = hexs('8a5230')
def eisengrund(s, seed, rost=.55, farbe=EISEN, feld=.15, stark=1.):
    """altes Schmiedeeisen: flache Hammerfelder mit Graten, abgeplatzter Zunder, Rost an den Bruchkanten, Narben, Schrammen"""
    m, h = s.m; F = lambda q: (h*q+2, m*q+2); r = np.random.default_rng(seed); ma = malerei('schlacke-eisen', s.S, s.mpp, 1.5, seed+3); D = rausch(s.S, F(3.5), 5, seed); fe = rausch(s.S, F(60), 2, seed+2); s.C[:] = farbe
    K, g, dx, dy, n = zellen(s, seed+11, feld); nx, ny = r.normal(0, .055*stark, n), r.normal(0, .055*stark, n); tn = r.normal(0, 1, n)                     # jedes Feld kippt etwas anders
    grat = np.exp(-(g/.0055)**2); s.H = nx[K]*dx+ny[K]*dy+(dx*dx+dy*dy)*.16*stark+D*.005+fe*.0004
    s.C *= (1+.13*tn[K]+.10*D)[..., None]*(1+.34*(ma.mean(-1, keepdims=True)-1)); s.C *= (1-np.clip((nx[K]*dx+ny[K]*dy)/(.05*feld), -1, 1)*-.10)[..., None]
    st = rausch(s.S, (h*9+2, m*55+2), 3, seed+13); st2 = rausch(s.S, (h*55+2, m*9+2), 3, seed+14); w = (tn[K] > 0); s.C *= (1+.11*np.where(w, st, st2))[..., None]     # Schlagspuren, je Feld anders gerichtet
    s.misch(grat*sm(-.4, 1.0, rausch(s.S, F(7), 3, seed+15))*.42, BLANK)
    # Zunder: dunkle Haut, die in Schollen abgeplatzt ist
    z = rausch(s.S, F(4.2), 6, seed+16)+.35*tn[K]; auf = sm(-.28, -.20, z); s.H += auf*.0042; s.misch(auf*.52, ZUNDER); rand = np.exp(-((z+.24)/.085)**2); s.misch(rand*.40, hexs('8f8074'))
    # Rost: breite braune Hoefe, frisch orange nur an Bruchkanten und in Narben
    q = rausch(s.S, F(3.0), 5, seed+4); ro = sm(.35, 1.7, q+.4*(1-auf)); s.misch(ro*rost*.80, ROST); fr = rand*sm(.0, 1.0, q+.6*rausch(s.S, F(14), 3, seed+5)); s.misch(fr*rost*1.15, FRISCH)
    na = sm(1.15, 1.7, rausch(s.S, F(22), 2, seed+6)+.45*q); s.H -= na*.0035; s.misch(na*.60, hexs('2a1a12')); s.misch(sm(1.75, 2.2, rausch(s.S, F(17), 3, seed+7)+.3*q)*rost*.8, FRISCH)
    for i in range(int(9*m*h)+3):                 # Schrammen und Kerben
        x, y, a, l = r.uniform(0, m), r.uniform(0, h), r.normal(.7, .5)*r.choice([-1, 1]), r.uniform(.05, .20); X, Y = s.X-x, s.Y-y; k = np.exp(-((X*np.sin(a)+Y*np.cos(a))/max(.0045, s.mpp*.9))**2)*sm(l, l*.5, np.abs(X*np.cos(a)-Y*np.sin(a))); s.H -= k*.005; s.misch(k*.45, hexs('8d837b'))
    s.M[:] = np.clip(.58-.26*auf-.42*ro*rost-.3*na, .05, 1); s.R[:] = np.clip(.46+.17*auf+.30*ro*rost+.05*fe+.12*na-.05*grat, .3, 1); return D
def abrieb(s, d, seed, breit=.030, stark=.9):
    """blank gestossene, ausgebrochene Kante: d = Abstand zur Kante"""
    F = lambda q: (s.m[1]*q+2, s.m[0]*q+2); w = breit*np.clip(.62+.45*rausch(s.S, F(6), 4, seed), .10, 1.6); au = sm(1.05, 1.6, rausch(s.S, F(5), 3, seed+1))*sm(.10, .02, d)
    k = sm(w, w*.45, d); s.H -= k*.004+au*.012; s.misch(au*.75, hexs('54301d')); s.misch(np.exp(-((d-w*1.25)/(breit*.35))**2)*.50, hexs('2b211c')); s.misch(k*stark, KANTE); s.misch(k*sm(.6, 1.5, rausch(s.S, F(12), 3, seed+2))*.6, FRISCH); s.M += (.62-s.M)*k*.8; s.R += (.42-s.R)*k*.8
def rostrisse(s, seed, n, lang, w, quer=()):
    """tiefe Risse, eine Lippe blank, Rost laeuft heraus"""
    ri = risse(s, seed, n, lang, w)
    if len(quer):
        r = np.random.default_rng(seed+5); yy = np.linspace(-.02, s.m[1]+.02, 19); ri = np.maximum(ri, leisten(s.S, [(np.stack([x+np.cumsum(r.normal(0, .035, 19)), yy], -1), w*2.2, w*1.5) for x in quer], s.mpp, 1.))
    t = sm(.0015, .006, ri); hof = cv2.GaussianBlur(t, (0, 0), .020/s.mpp); s.misch(np.clip(hof*1.5, 0, 1)*sm(-.6, .9, rausch(s.S, (s.m[1]*8+2, s.m[0]*8+2), 3, seed+1))*.55, FRISCH*.85)
    v = max(1, int(round(.011/s.mpp))); s.misch(np.clip(np.roll(t, (v, v), (0, 1))-t, 0, 1)*.55, KANTE); s.H -= ri*2.4; s.misch(t*.93, hexs('120d0b')); s.R += (.95-s.R)*t; s.M *= 1-t
def nieten(s, P, R=.036, aus=.024, lang=1.):
    r = np.random.default_rng(int(1e4*abs(P[0][0]+P[0][1]))+len(P)) if P else None
    for x, y in P:
        q = R*r.uniform(.88, 1.14); X, Y = s.X-x, (s.Y-y)/lang; w = np.arctan2(Y, X); d = np.hypot(X, Y)*(1+.02*np.sin(w*3+r.uniform(0, 6))); n = np.sqrt(np.clip(1-(d/q)**2, 0, 1)); k = sm(q*1.02, q*.94, d)
        s.misch(np.exp(-((d-q*1.15)/(q*.26))**2)*.85, hexs('17110e')); s.misch(np.exp(-((d-q*1.55)/(q*.35))**2)*sm(-.3, 1., np.sin(w*2+x*50))*.55, FRISCH)
        s.misch(np.exp(-(X/(q*.6))**2)*sm(0, .03, Y-q*.8)*sm(.34, .05, Y)*.50, hexs('6b3719'))             # Rostfahne
        s.H = s.H*(1-k*.8)+n*aus; s.misch(k*.85, hexs('524b47')); s.misch(k*sm(.3, 1.0, n-.55*(X+Y)/q)*.70, hexs('a89c91')); s.misch(k*sm(.2, .9, (X+Y)/q)*.45, hexs('2a211d')); s.M += (.6-s.M)*k; s.R += (.42-s.R)*k
def platte(name='platte1', seed=400, loch=False):
    s = I(name); m, h = s.m; r = np.random.default_rng(seed); eisengrund(s, seed, .42, feld=.24, stark=1.2); e = np.minimum(np.minimum(s.X, m-s.X), s.Y)
    q = h-s.Y+.012*rausch(s.S, (3, 16), 3, seed+20)                          # Abstand zur freien Unterkante
    s.misch(sm(.85, .10, s.Y/h)*.45, hexs('1c1716'))                          # oben, unter der naechsten Platte: Russ
    rostrisse(s, seed+9, 6, (.3, .9), .014)
    P = [(x_+r.normal(0, .02), h-.25+r.normal(0, .015)) for x_ in np.linspace(.14, m-.14, 5)]+[(x_+r.normal(0, .015), y+r.normal(0, .03)) for x_ in (.12, m-.12) for y in np.arange(.45, h-.45, .42)]; nieten(s, [p for p in P if r.random() < .88], .054, .036)
    s.H += np.exp(-((q-.05)/.045)**2)*.022; s.misch(np.exp(-((q-.115)/.035)**2)*.45, hexs('231a16')); abrieb(s, q, seed+30, .060, .92); abrieb(s, e, seed+34, .030, .70)
    return s.fertig(.50, .50, .03)
def platte1(): return platte('platte1', 400)
def platte2(): return platte('platte2', 440)
def horn():
    """Gusseisen fuer Schlote und Stock: gehaemmert, tiefe Kerben und Risse"""
    s = I('horn'); eisengrund(s, 520, .55, hexs('4c4a4b'), .19, 1.1); rostrisse(s, 522, 9, (.4, 1.3), .013); return s.fertig(.55, .6, .03)
def amb():
    """Ambossbahn (obere Haelfte, blank geschlagen) und Wange (untere Haelfte): Kanten an allen Laengsseiten"""
    s = I('amb'); m, h = s.m; eisengrund(s, 620, .34, hexs('454243'), .42, .75); mi = h/2; o = s.Y < mi; bahn = sm(.0, .10, mi-s.Y)
    s.C *= (1+.26*bahn)[..., None]; s.M += (.60-s.M)*bahn*.6; s.R += (.44-s.R)*bahn*.55; r = np.random.default_rng(621)
    for i in range(70):                        # Hammerschlaege auf der Bahn
        x, y, q = r.uniform(.3, m-.3), r.uniform(.12, mi-.12), r.uniform(.035, .085); d = np.hypot(s.X-x, s.Y-y); s.H -= np.clip(1-(d/q)**2, 0, 1)*.004; s.misch(np.exp(-((d-q)/.014)**2)*bahn*.16, KANTE)
    rostrisse(s, 622, 5, (.5, 1.2), .024, (1.75, 3.05, 4.0)); d = np.minimum(np.minimum(s.Y, h-s.Y), np.abs(s.Y-mi)); abrieb(s, d, 630, .125, 1.); return s.fertig(.50, .5, .05)
def pfeiler():
    """Eisenkeile neben dem Tor: vier Laengskanten, blank gestossen"""
    s = I('pfeiler'); m, h = s.m; eisengrund(s, 640, .40, hexs('565253'), .36, .75); rostrisse(s, 642, 9, (.5, 1.4), .022); d = np.minimum(np.minimum(s.Y, h-s.Y), np.abs(s.Y-h/2)); abrieb(s, d, 650, .100, .85); abrieb(s, m-s.X, 654, .06, .7); s.misch(sm(.8, .0, m-s.X)*.35, hexs('5a3420')); return s.fertig(.50, .5, .05)
def dorn():
    s = I('dorn'); m, h = s.m; f = rausch(s.S, (4, 16), 4, 540); f2 = rausch(s.S, (30, 6), 4, 541); s.C[:] = hexs('383435'); s.C *= (1+.18*f+.12*f2)[..., None]; ro = sm(.3, 1.5, rausch(s.S, (14, 4), 5, 542)); s.misch(ro*.55, hexs('5c3720')); s.misch(sm(.9, 1.8, f)*.45, BLANK); z = rausch(s.S, (26, 7), 5, 543); s.H = f*.003+f2*.0015+sm(-.1, 0, z)*.002; s.misch(np.exp(-((z+.05)/.10)**2)*.35, hexs('8a7a6c')); s.M[:] = .5-.35*ro; s.R[:] = .5+.3*ro; return s.fertig(.6, .6, .02)
def leiste():
    s = I('leiste'); m, h = s.m; eisengrund(s, 560, .7, feld=.075, stark=.8); s.C *= 1.12; e = np.minimum(s.X, m-s.X); nieten(s, [(m/2+.012*(-1)**i, y) for i, y in enumerate(np.arange(.21, h, .40))], .056, .032, 1.4); abrieb(s, e, 562, .022, .95); return s.fertig(.5, .5, .02)
def eisen(): s = I('eisen'); eisengrund(s, 580, .6, hexs('434243')); return s.fertig(.6, .7, .02)
def holz():
    s = I('holz'); m, h = s.m; ma = malerei('holz', s.S, s.mpp, 1.3, 591, True); f = rausch(s.S, (3, 34), 4, 592); s.C[:] = hexs('3d2d22'); s.C *= 1+.5*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.15*f)[..., None]; ri = sm(1.1, 1.6, rausch(s.S, (3, 24), 3, 594)); s.H = f*.0025-ri*.008; s.misch(ri*.8, hexs('120c08')); s.misch(sm(.3, 1.5, rausch(s.S, (4, 5), 4, 596))*.6, hexs('1c1613')); s.R[:] = .9; return s.fertig(.65, .45)
def bretter():
    """Torblatt: verkohlte Bohlen mit breiten Eisenbaendern"""
    s = I('bretter'); m, h = s.m; r = np.random.default_rng(597); x = np.r_[0, np.cumsum(r.uniform(.7, 1.3, 5))]; x = x/x[-1]*m; f = rausch(s.S, (3, 50), 4, 598); ma = malerei('holz', s.S, s.mpp, 1.5, 599, True); s.C[:] = hexs('443127'); s.C *= 1+.5*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.15*f)[..., None]; s.H = f*.003; sp = np.zeros(s.S, np.float32)
    for i in range(5): q = (s.X >= x[i]) & (s.X < x[i+1]); s.C[q] *= r.uniform(.78, 1.16); s.H[q] += r.uniform(-.01, .01); sp = np.maximum(sp, np.exp(-((s.X-x[i])/.012)**2))
    s.H -= sp*.02; s.misch(sp*.9, hexs('0d0805')); E = I('bretter'); eisengrund(E, 600, .7); w = np.zeros(s.S, np.float32)
    for y in (.42, 1.25, 2.02): w = np.maximum(w, sm(.135, .125, np.abs(s.Y-y+.015*np.sin(s.X*5+y))))
    for k in 'CHMR': a, b = getattr(s, k), getattr(E, k); setattr(s, k, a*(1-(w[..., None] if a.ndim == 3 else w))+(b+(.03 if k == 'H' else 0))*(w[..., None] if a.ndim == 3 else w))
    nieten(s, [(a, y) for y in (.42, 1.25, 2.02) for a in np.linspace(.12, m-.12, 5)], .04, .026); s.misch(sm(.6, 1., s.Y/h)*.45, hexs('1d1713')); return s.fertig(.6, .45)
def kohle():
    s = I('kohle'); r = np.random.default_rng(611); H = np.full(s.S, -.1, np.float32); C = np.zeros(s.S, np.float32)
    for i in range(420): x, y, R = r.uniform(-.05, 1.65), r.uniform(-.05, 1.65), r.uniform(.04, .10); d = np.maximum(np.abs((s.X-x)*np.cos(i)+(s.Y-y)*np.sin(i)), np.abs((s.Y-y)*np.cos(i)-(s.X-x)*np.sin(i))*1.2); z = np.where(d < R, .5*(R-d)+r.uniform(0, .05), -1); w = z > H; H[w] = z[w]; C[w] = r.uniform(.6, 1.5)
    s.H = H*.6; s.C[:] = hexs('322e2c'); s.C *= np.maximum(C, .4)[..., None]; s.misch(sm(.8, 1.6, rausch(s.S, (9, 9), 4, 612))*.4, hexs('6b4029')); s.R[:] = .85; return s.fertig(.7, .6, .03)
def glut():
    """glimmende Kohlen: dunkle Brocken, in den Ritzen helle Glut"""
    s = I('glut'); r = np.random.default_rng(195); m, h = s.m; n = 150; p = np.stack([r.uniform(-.1, m+.1, n), r.uniform(-.1, h+.1, n)], -1).astype(np.float32); wo = .035*rausch(s.S, (7, 7), 3, 196); d1 = np.full(s.S, 9., np.float32); d2 = d1.copy(); w = np.zeros(s.S, np.float32); k = r.uniform(0, 1, n)
    for i in range(n): d = np.hypot(s.X-p[i, 0]+wo, s.Y-p[i, 1]-wo); neu = d < d1; d2 = np.where(neu, d1, np.minimum(d2, d)); w = np.where(neu, k[i], w); d1 = np.where(neu, d, d1)
    g = np.sqrt(m*h/n); e = (d2-d1)/g; ri = np.exp(-(e/.22)**2); f = np.clip(.5+.35*rausch(s.S, (5, 4), 4, 197), 0, 1); hell = np.clip(ri*(.55+.7*f)+.45*f*w, 0, 1); s.C[:] = hexs('24100a'); s.misch(sm(.10, .55, hell), hexs('b0350c')); s.misch(sm(.5, .95, hell), hexs('ff9a3c')); s.G = .06+.85*sm(.12, .95, hell); s.H = np.clip(e, 0, .5)*.04; s.R[:] = 1; return s.fertig(.1, .1)
def tuchgrund(s, seed, falten=1.):
    """grobe, verrusste Wolle: tiefe Falten entlang des Falls, Russ, alte Flecken, ausgeblichene Grate"""
    ma = malerei('wolltuch-grau', s.S, s.mpp, 1.4, seed); f = rausch(s.S, (5, 6), 5, seed); g = rausch(s.S, (14, 16), 4, seed+1); s.C[:] = .50; s.C *= 1+.60*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.10*f+.05*g)[..., None]
    k = rausch(s.S, (3, 9), 3, seed+3); fa = 1-np.abs(np.clip(k, -1.6, 1.6)); fb = 1-np.abs(np.clip(rausch(s.S, (4, 17), 3, seed+4), -1.6, 1.6)); s.H = f*.006*falten+g*.0014+fa*.012*falten+fb*.004*falten; s.C *= (1+.16*np.clip(fa, -1, 1)+.08*np.clip(fb, -1, 1))[..., None]
    s.T[:] = 1; s.R[:] = .95; q = sm(.3, 1.6, rausch(s.S, (7, 9), 5, seed+2)); s.C *= (1-.38*q)[..., None]; ru = sm(.95, 2.1, rausch(s.S, (4, 5), 6, seed+5)); s.misch(ru*.75, hexs('1b1412')); s.T *= 1-.55*ru
    lauf = sm(.9, 1.9, rausch(s.S, (2, 30), 4, seed+6)); s.C *= (1-.35*lauf)[..., None]
def fetzen(s, seed, n, g):
    """Brandloecher und Risse: verkohlter Rand, lose Faeden, darunter dunkles Eisen"""
    r = np.random.default_rng(seed); m, h = s.m; wob = rausch(s.S, (22, 22), 4, seed+1); d = np.full(s.S, 9., np.float32)
    for i in range(n):
        cx, cy = r.uniform(.06, .94)*m, r.uniform(.04, .66)*h; a = r.uniform(*g); b = a*r.uniform(.22, .75); t = r.normal(1.57, .5); X, Y = s.X-cx, s.Y-cy; X, Y = X*np.cos(t)+Y*np.sin(t), Y*np.cos(t)-X*np.sin(t); d = np.minimum(d, (np.sqrt((X/a)**2+(Y/b)**2)-1)*b)
    d = d+.016*wob; w = sm(.006, -.006, d); rand = sm(.075, 0, d)*(1-w); s.misch(rand*.80, hexs('17100d')); s.T *= 1-.75*rand; s.H += np.exp(-((d-.012)/.010)**2)*.008; ei = hexs('2b2a2b')*(1+.25*rausch(s.S, (16, 16), 4, seed+2))[..., None]; s.C += (ei-s.C)*w[..., None]; s.T *= 1-w; s.H -= w*.03
    fad = w*sm(.86, .97, np.sin(s.X*150+2*wob))*sm(-.05, -.0, d); s.misch(fad*.8, hexs('4a1a15'))
def flicken(s, seed, n, g):
    r = np.random.default_rng(seed); m, h = s.m
    for i in range(n):
        cx, cy, a, b, t = r.uniform(.12, .88)*m, r.uniform(.1, .6)*h, r.uniform(*g), r.uniform(*g), r.normal(0, .25); X, Y = s.X-cx, s.Y-cy; X, Y = X*np.cos(t)+Y*np.sin(t), Y*np.cos(t)-X*np.sin(t); e = np.minimum(a-np.abs(X), b-np.abs(Y))+.010*np.sin(X*31+i)+.010*np.sin(Y*27); w = sm(-.004, .004, e); s.C *= (1-w*r.uniform(.25, .45))[..., None]; s.H += w*.008; q = np.where(a-np.abs(X) < b-np.abs(Y), Y, X); st = np.exp(-(e/.022)**2)*sm(.35, .75, np.sin(q*70)); s.misch(st*.8, hexs('6d5c48')); s.T *= 1-.8*st; s.H += st*.006
DUNKELTUCH = hexs('1e1513')
def kettenband(s, a, y0, hoch, quer=False):
    """durchlaufendes Band aus ineinander gehaengten Kettengliedern, dunkel aufgenaeht; y0 = Mitte, laeuft entlang der Breite (quer: Hoehe)"""
    X, Y = (s.Y, s.X) if quer else (s.X, s.Y); L = X.max(); n = max(2, int(round(L/a))); a = L/n; y = Y-y0; band = sm(hoch/2+.012, hoch/2, np.abs(y)); s.C += (hexs('41211a')*(1.+.10*rausch(s.S, (30, 30), 3, 77))[..., None]-s.C)*band[..., None]; s.T *= 1-band; s.H += band*.004
    for q in (-1, 1): st = sm(.013, .008, np.abs(np.abs(y)-hoch/2+.02)); s.misch(st*.6, DUNKELTUCH)
    G = np.zeros(s.S, np.float32); w = hoch*.075
    for k in range(-1, n+1):
        x = X-(k+.5)*a; la, lb = a*.40, hoch*.27; d = np.hypot(np.maximum(np.abs(x)-(la-lb), 0), y)-lb; o = 1-np.abs(d)/w; G = np.maximum(G, np.sqrt(np.clip(o, 0, 1))*.85)
        x = X-(k+1)*a; d = np.hypot(np.maximum(np.abs(x)-a*.27, 0), y); o = 1-d/(w*1.25); G = np.where(o > 0, np.sqrt(np.clip(o, 0, 1)), G)
    s.H += G*.014; s.misch(sm(.05, .5, G)*.9, hexs('8b7c6a')); s.C *= (1-.35*sm(.9, .4, G)*(G > .02))[..., None]
def loecher(s, seed, n, g=(.03, .08), eng=.45):
    r = np.random.default_rng(seed); m, h = s.m; w = np.zeros(s.S, np.float32)
    for i in range(n): cx, cy, a, b, t = r.uniform(.05, .95)*m, r.uniform(.05, .72)*h, r.uniform(*g), r.uniform(*g)*eng, r.normal(1.5, .4); X, Y = s.X-cx, s.Y-cy; w = np.maximum(w, sm(1.25, .8, np.hypot((X*np.cos(t)+Y*np.sin(t))/a, (Y*np.cos(t)-X*np.sin(t))/b)))
    s.misch(w*.85, hexs('140d0b')); s.T *= 1-w*.9; s.H -= w*.006
def wolle(s, seed):
    """schwere, ungekaemmte Wolle aus einem Stueck: Fasern und weiche Falten entlang des Falls, keine Loecher"""
    q = 1/s.m[1]; ma = malerei('wolltuch-grau', s.S, s.mpp, 1.4, seed); L = lambda fy, fx, o, k: rausch(s.S, (max(2, fy*s.m[1]), max(2, fx*s.m[0])), o, k); wx = s.X
    fa = L(.5, 2.6, 3, seed); zo = L(2.2, 13, 3, seed+1); fi = L(7, 60, 2, seed+2); s.C[:] = .50; s.C *= 1+.35*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.045*fa+.035*zo+.04*fi)[..., None]
    gr = 1-np.abs(np.clip(L(1.5, 9, 2, seed+3), -1.4, 1.4)); s.H = fa*.007+zo*.0024+gr*.0030+fi*.0008; s.C *= (1+.05*np.clip(gr, -1, 1))[..., None]; s.C *= (1-.22*sm(.8, 2.2, L(.9, 1.3, 5, seed+4)))[..., None]; s.T[:] = 1; s.R[:] = .96
def segel(): s = I('segel'); wolle(s, 731); return s.fertig(.42, .40, .05)
def band():
    """gewebte Kette: zwei dicke Schnuere, die sich ohne Anfang und Ende umeinander legen"""
    s = I('band'); m, h = s.m; wolle(s, 741); P = m/3; x, y = s.X, s.Y-h/2; Z = np.full(s.S, -9., np.float32); W = .066; am = .150; H = np.zeros(s.S, np.float32); C = np.zeros(s.S, np.float32)
    for k in (0, 1):
        ph = 2*np.pi*x/P/1.0*.5*2/1.0; w = np.sin(ph/1.0+k*np.pi); st = am*np.pi*2/P*np.cos(ph+k*np.pi); d = (y-am*np.sign(w)*np.abs(w)**.72)/np.sqrt(1+(.62*st)**2); oben = np.cos(ph*.5*1.0+k*np.pi/1.0*1.0)            # an jeder Kreuzung liegt die andere Schnur oben
        z = .010*(np.sign(np.cos(ph))*(1 if k == 0 else -1)*np.sign(np.sin(ph*.5+.785*0)+1e-6)); on = np.abs(d) < W; ri = np.abs(np.sin((d/W+1)*np.pi*1.5)); zopf = .75+.25*np.sin(x*95+d*60*(1 if k else -1)); n = on & (z >= Z); Z[n] = z[n]; H[n] = (.012+.010*ri+z)[n]; C[n] = (ri*zopf)[n]
    on = Z > -5; s.C[on] = (hexs('0d0a09')*(1+1.2*C[..., None]))[on]; s.T[on] = 0; s.H += np.where(on, H, 0); rand = cv2.GaussianBlur(on.astype(np.float32), (0, 0), 5.)*(~on); s.C *= (1-.55*rand)[..., None]; return s.fertig(.45, .45, .03)
def banner(): s = I('banner'); m, h = s.m; wolle(s, 711); return s.fertig(.50, .45, .04)
def wimpel(): s = I('wimpel'); m, h = s.m; wolle(s, 721); return s.fertig(.50, .45, .04)
def dunkel(): s = I('dunkel'); s.C[:] = hexs('100d0b'); s.C *= (1+.15*rausch(s.S, (6, 6), 4, 97))[..., None]; s.R[:] = 1.; return s.fertig(.2, .2)
def seil(): s = I('seil'); m, h = s.m; w = np.sin((s.X/m*3+s.Y/h*6)*2*np.pi); s.C[:] = hexs('4a3a2c'); s.C *= (1+.22*w)[..., None]; s.H = w*.006; s.R[:] = .95; return s.fertig(.6, .4)
def rest(): s = I('rest'); ma = malerei('fels', s.S, s.mpp, 2.0, 141).mean(-1, keepdims=True); f = rausch(s.S, (6, 16), 5, 142); s.C[:] = hexs('5b554e'); s.C *= 1+.6*(ma-1); s.H = f*.014; s.R[:] = .95; return s.fertig(.7, .5)
AUFTRAG = [(n, ()) for n in INSEL]
KACHEL = ('mauer', 'band'); SAUM = 8        # rundum laufende Inseln: 8 Atlaspunkte Ueberlauf links und rechts, damit an der Naht nichts durchblutet
def baue(a):
    cv2.setNumThreads(1); s = globals()[a[0]](*a[1]); del s.X, s.Y
    if a[0] in ('platte1', 'platte2', 'amb', 'pfeiler', 'horn', 'leiste', 'dorn', 'eisen'): s.C *= np.array([1.0, .925, .85], np.float32)*(.80 if a[0] == 'dorn' else 1.12 if a[0][:4] == 'plat' else .99)      # altes, warmes Eisen wie im Gemaelde
    if a[0] == 'mauer': s.C *= np.array([.98, .90, .84], np.float32)
    if a[0] in KACHEL:
        g = SAUM*SS; w = s.S[1]-2*g
        for k in 'HCTRMG': b = cv2.resize(getattr(s, k), (w, s.S[0]), interpolation=cv2.INTER_AREA); setattr(s, k, np.concatenate([b[:, -g:], b, b[:, :g]], 1))
    return s
def atlas():
    nur = sys.argv[1:]; alt = np.load('out/atlas.npz') if nur else None
    B = {k: alt[k].astype(np.float32) for k in 'HCTRMG'} if nur else dict(H=np.zeros((N*SS, N*SS), np.float32), C=np.zeros((N*SS, N*SS, 3), np.float32), **{k: np.zeros((N*SS, N*SS), np.float32) for k in 'TRMG'}); NN = np.zeros((N*SS, N*SS, 3), np.float32); NN[..., 2] = 1
    if nur: NN = alt['NN'].astype(np.float32)
    with Pool(4) as p: L = list(p.imap_unordered(baue, [a for a in AUFTRAG if not nur or a[0] in nur]))
    for s in L:
        x, y, w, h, m = INSEL[s.name]; k = (slice(y*SS, (y+h)*SS), slice(x*SS, (x+w)*SS)); H = cv2.GaussianBlur(s.H, (0, 0), .8); gx = np.gradient(H, s.mpp, axis=1); gy = np.gradient(H, s.mpp, axis=0); n = np.stack([-gx, gy, np.ones_like(gx)], -1); NN[k] = n/np.linalg.norm(n, axis=-1, keepdims=True)
        for a in 'HCTRMG': B[a][k] = getattr(s, a)
    np.savez('out/atlas.npz', NN=NN.astype(np.float16), **{k: v.astype(np.float16) for k, v in B.items()}); speichern(B, NN)
def speichern(B, NN, name='out/atlas', gr=N):
    z = lambda a: cv2.resize(a.astype(np.float32), (gr, gr), interpolation=cv2.INTER_AREA); C, T, R, M, G, n = [z(B[k]) for k in 'CTRMG']+[z(NN)]; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    aus = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8); X = np.stack([np.where(G > .09, .502+G*.498, T*.45), M, R], -1)
    cv2.imwrite(name+'_c.png', aus(C)[..., ::-1]); cv2.imwrite(name+'_n.png', aus(n*.5+.5)[..., ::-1]); cv2.imwrite(name+'_x.png', aus(X)); cv2.imwrite(name+'_h.png', aus(z(B['H'])*8+.4))
if __name__ == '__main__': os.makedirs('out', exist_ok=True); atlas()
