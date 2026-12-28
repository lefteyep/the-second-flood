"""Bilder der Duenenfang-Kaserne: ein gemeinsamer Atlas (2048) fuer alle Stufen und die Ruine. Alles als Hoehe in Metern gezeichnet, Farbe darauf.
python3 tex.py  -> out/atlas.npz (doppelte Groesse) und out/atlas_*.png"""
import numpy as np, cv2, os, sys
from multiprocessing import Pool
from scipy.interpolate import PchipInterpolator
MAT = '/mnt/project-files/footmen/bilder/v3/material/'
N = 2048; SS = 2
# Insel: x, y, Breite, Hoehe in Atlaspunkten (2048) und die Breite in Metern
INSEL = dict(mauer=(0, 0, 1024, 896, 5.0), zahn=(1024, 0, 384, 1152, 3.2), segel=(1408, 0, 640, 512, 7.2), flagge=(1408, 512, 448, 320, 3.1), banner=(1856, 512, 192, 896, .80),
             stein=(0, 896, 768, 640, 3.6), boden=(0, 1536, 512, 512, 4.6), sand=(512, 1536, 512, 512, 6.0), bronze=(768, 896, 256, 192, 3.4), leder=(768, 1088, 256, 192, 3.4), holz=(768, 1280, 128, 256, .5), seil=(896, 1280, 128, 256, .25),
             bogen=(1024, 1152, 384, 256, 1.5), dunkel=(1408, 832, 448, 576, 2.4), tuch=(1024, 1408, 512, 640, 3.0), rest=(1536, 1408, 512, 640, 3.0))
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

STEIN = hexs('a07048'); HELL = hexs('b08158'); DUNKEL = hexs('6d4c32'); BRAUN = hexs('4a2d1c')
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
        for k in range(12): a += r.normal(0, .45); P.append(P[-1]+l/12*np.array([np.cos(a), np.sin(a)]))
        L.append((np.array(P), w*r.uniform(.7, 1.5), w*.4))
    return leisten(s.S, L, s.mpp, 1.)
ROWS = [.42, .37, .45, .34, .43, .38, .46, .36, .40, .37, .395]          # Summe 4.375 = Hoehe der Insel
def mauer():
    """Bruchsteinmauer aus Sandstein: ungleiche Quader, dunkle Fugen, Flecken, Abplatzer; links und rechts nahtlos"""
    s = I('mauer'); r = np.random.default_rng(3); m, h = s.m; R = np.array(ROWS)*h/sum(ROWS); D, K, Hs = steine(s, R, (.42, .90), r, rund=.022)
    sandstein(s, 5, STEIN); t = np.random.default_rng(8).normal(0, 1, K.max()+2); t2 = np.random.default_rng(9).normal(0, 1, K.max()+2); s.C *= (1+.085*t[K])[..., None]; s.C *= 1+.035*t2[K][..., None]*np.array([1, 0, -1.3], np.float32)
    fl = per(s.S, (12, 14), 5, 21); fe = per(s.S, (90, 100), 3, 22); ab = sm(1.15, 1.5, per(s.S, (17, 19), 4, 23)); g = sm(.0, .020, D); ri = risse(s, 24, 34)
    s.H = .022*g+Hs*g+fl*.0035+fe*.0010-ab*.010-ri*2.2
    s.misch(sm(.55, 1.6, per(s.S, (5, 6), 5, 25))*.72, hexs('553d2c')); s.misch(sm(.6, 1.7, per(s.S, (7, 7), 5, 26))*.22, hexs('c39a6c')); s.misch(ab*.35, hexs('c79d6e')); s.misch(sm(.002, .006, ri)*.6, BRAUN); s.misch((1-sm(.001, .009, D))*.62, hexs('49311f'))
    s.misch(np.exp(-((D-.016)/.008)**2)*.26, hexs('cfa678')); s.R[:] = .92; return s.fertig(.60, .55)
def stein():
    """einzelne behauene Bloecke: Zinnen, Eckquader, Abdeckplatten; die Fugen sind echte Luecken"""
    s = I('stein'); ma = malerei('fels', s.S, s.mpp, 2.4, 18); mb = malerei('ocker-erde', s.S, s.mpp, 3., 29); fl = rausch(s.S, (9, 10), 4, 40); fe = rausch(s.S, (120, 140), 3, 41); ab = sm(1.1, 1.4, rausch(s.S, (20, 22), 4, 43)); ri = risse(s, 44, 36, (.15, .55), .006)
    s.C[:] = HELL; s.C *= (1+.42*(ma-1))*(1+.12*(mb-1)); s.C *= (1+.05*fl+.006*fe)[..., None]; s.misch(sm(.5, 1.8, rausch(s.S, (8, 9), 5, 19))*.42, hexs('7d5a3c')); s.misch(sm(.6, 1.8, rausch(s.S, (10, 9), 5, 20))*.30, hexs('d3ab7c')); s.misch(ab*.30, hexs('d9b486')); s.misch(sm(.002, .006, ri)*.55, BRAUN)
    s.H = cv2.GaussianBlur(fl*.0040-ab*.0050, (0, 0), 3.)-ri*1.4; s.R[:] = .92; return s.fertig(.22, .20)
def boden():
    """Pflaster auf Hof und Turmdaechern: unregelmaessige Platten, sandig, dunkler als die Mauern"""
    s = I('boden'); r = np.random.default_rng(33); h = s.m[1]; R = np.array([.62, .50, .70, .55, .66, .52, .60, .45]); R = R*h/R.sum(); D, K, Hs = steine(s, R, (.45, .95), r, rund=.03, hub=.010); sandstein(s, 34, hexs('8d6d50')); t = np.random.default_rng(35).normal(0, 1, K.max()+2); s.C *= (1+.10*t[K])[..., None]; g = sm(0, .035, D); fl = per(s.S, (13, 13), 5, 36); ri = risse(s, 37, 22); s.H = .022*g+Hs*g+fl*.003-ri*2.; s.misch(sm(.002, .006, ri)*.5, BRAUN); s.misch((1-sm(.002, .012, D))*.6, hexs('4b3525')); s.misch(sm(.3, 1.5, per(s.S, (4, 5), 5, 38))*.40, hexs('ad8a62')); s.R[:] = .95; return s.fertig(.55, .4)
def sand():
    """aufgewehter Sand am Mauerfuss: oben an der Mauer, unten draussen"""
    s = I('sand'); f = per(s.S, (7, 9), 5, 51); w = np.sin(s.Y*26+3.*per(s.S, (4, 5), 3, 52)); st = sm(1.5, 2.1, per(s.S, (40, 46), 3, 53)); s.C[:] = hexs('96704d'); s.C *= (1+.09*f+.012*w)[..., None]; mb = malerei('ocker-erde', s.S, s.mpp, 3., 54); s.C *= 1+.35*(mb-1); s.misch(st*.5, hexs('b58b60')); s.misch(sm(.2, 0, s.Y/s.m[1])*.45, hexs('4f3725')); s.H = f*.014+w*.0012+st*.010; s.R[:] = .97; return s.fertig(.30, .30)
def zahn():
    """Mammutstosszahn: warmes Elfenbein, netzartige Altersrisse, Laengsfasern, unten schmutzig; links und rechts nahtlos, unten = Fuss"""
    s = I('zahn'); S = s.S; m, h = s.m; r = np.random.default_rng(61); from scipy.spatial import cKDTree
    P = []; ny, nx = 21, 6
    for i in range(ny):
        for j in range(nx): P.append(((j+.5*(i % 2)+r.uniform(.12, .88))*m/nx % m, (i+r.uniform(.1, .9))*h/ny))
    P = np.array(P); Q = np.concatenate([P+[d*m, 0] for d in (-1, 0, 1)]); wx = s.X+.045*per(S, (26, 8), 3, 62); wy = s.Y+.06*per(S, (26, 8), 3, 63); k = 2; a, b = wx[::k, ::k], wy[::k, ::k]; d, i = cKDTree(Q*[1, .72]).query(np.stack([a.ravel(), b.ravel()*.72], 1), 2, workers=1); q0, q1 = Q[i[:, 0]]*[1, .72], Q[i[:, 1]]*[1, .72]; rand = ((d[:, 1]**2-d[:, 0]**2)/(2*np.linalg.norm(q0-q1, axis=1))).reshape(a.shape).astype(np.float32); rand = cv2.resize(rand, (S[1], S[0]), interpolation=cv2.INTER_LINEAR); z = cv2.resize((i[:, 0] % len(P)).reshape(a.shape).astype(np.float32), (S[1], S[0]), interpolation=cv2.INTER_NEAREST).astype(int)
    y = 1-s.Y/h; tief = sm(.92, .50, y)*(.25+.75*sm(-.9, .5, per(S, (9, 4), 4, 64))); riss = np.exp(-(rand/(.0052*(.55+.6*sm(-1, 1.2, per(S, (11, 8), 3, 60)))))**2)*tief*(.35+.65*sm(-.8, .7, per(S, (12, 7), 3, 59))); saum = np.exp(-(rand/.040)**2)*tief; fas = per(S, (7, 60), 4, 65); fl = per(S, (9, 5), 5, 66); t = np.random.default_rng(67).normal(0, 1, len(P)+1)
    s.C[:] = hexs('c9a67c'); s.C *= (1+.045*t[z]*tief+.050*fas+.06*fl)[..., None]; s.misch(sm(.4, 1.6, fl)*.45, hexs('a37a4e')); s.misch(sm(.4, 1.7, per(S, (12, 6), 5, 68))*.40, hexs('e3c9a1')); s.misch(saum*.24, hexs('9a7248')); s.misch(riss*.50, hexs('6b4a2f')); s.misch(sm(.46, .08, y)*sm(-1.2, .8, per(S, (14, 7), 5, 69))*.62, hexs('86633f')); s.misch(sm(.90, 1., y)*.5, hexs('a9834f'))
    s.H = -.020*riss-.006*saum+fas*.0012+t[z]*.0025*tief+fl*.004; s.R[:] = .62; s.R += .2*riss; return s.fertig(.55, .4)
def bronze():
    """gehaemmertes Band, waagerecht um den Zahn, zwei Reihen Naegel sitzen als echte Koerper darauf"""
    s = I('bronze'); m, h = s.m; r = np.random.default_rng(71); D = per(s.S, (12, 26), 4, 72); ma = malerei('stahl', s.S, s.mpp, 1.4, 73); s.C[:] = hexs('7f5c33'); s.C *= 1+.6*(ma-1); s.C *= (1+.10*D)[..., None]; s.misch(sm(.6, 1.7, per(s.S, (7, 16), 5, 74))*.45, hexs('46433a')); e = np.minimum(s.Y, h-s.Y)/h; s.H = D*.004+sm(.13, .07, e)*.018; s.misch(sm(.13, .09, e)*.55, hexs('b98c4d')); s.M[:] = .75; s.R[:] = .52; return s.fertig(.6, .6)
def leder():
    """dunkler Fuss des Zahns: Erde, altes Leder, Querrillen"""
    s = I('leder'); m, h = s.m; f = per(s.S, (9, 14), 5, 81); w = np.abs(np.sin(s.Y*np.pi/h*4+.5*per(s.S, (3, 5), 3, 82))); s.C[:] = hexs('5b4431'); ma = malerei('leder', s.S, s.mpp, 1.5, 83); s.C *= 1+.6*(ma-1); s.C *= (1+.12*f)[..., None]; s.H = f*.006+w**.6*.018; s.misch(sm(.5, 1.6, f)*.4, hexs('86664a')); s.R[:] = .9; return s.fertig(.8, .4)
def holz():
    s = I('holz'); ma = malerei('holz', s.S, s.mpp, 1.2, 91); s.C[:] = hexs('60452f'); s.C *= 1+.7*(ma-1); f = per(s.S, (4, 22), 4, 92); s.H = f*.0025; s.C *= (1+.12*f)[..., None]; s.R[:] = .85; return s.fertig(.7, .4)
def seil():
    s = I('seil'); m, h = s.m; w = np.sin((s.X/m*3+s.Y/h*9)*2*np.pi); s.C[:] = hexs('80623f'); s.C *= (1+.22*w)[..., None]; s.H = w*.006; s.R[:] = .95; return s.fertig(.6, .4)
def bogen():
    """Gewaende des Tores: laengs in y (Hoehe), Profil quer in x"""
    s = I('bogen'); m, h = s.m; ma = malerei('fels', s.S, s.mpp, 2.2, 95); s.C[:] = HELL*.98; s.C *= 1+.45*(ma-1); f = rausch(s.S, (14, 16), 4, 96); fu = np.zeros(s.S, np.float32)
    for x in np.linspace(0, m, 6)[1:-1]: fu = np.maximum(fu, np.exp(-((s.X-x-.006*rausch(s.S, (6, 3), 2, int(x*99)))/.008)**2))
    s.H = f*.003-fu*.014; s.misch(fu*.7, BRAUN); s.C *= (1+.06*f)[..., None]; s.R[:] = .92; return s.fertig(.6, .5)
def dunkel():
    """Tiefe von Tor und Schiessscharten: oben schwarz, unten ein wenig Sand"""
    s = I('dunkel'); s.C[:] = hexs('1c130d'); f = rausch(s.S, (6, 6), 4, 97); s.C *= (1+.15*f)[..., None]; s.misch(sm(.7, 1., s.Y/s.m[1])*.6, hexs('4d3725')); s.R[:] = 1.; s.H = f*.002; return s.fertig(.2, .2)
def tuchgrund(s, seed, falten=1.):
    """grobes, ausgeblichenes Tuch, Teamfarbe; Flecken und Wetter als Hell und Dunkel"""
    ma = malerei('wolltuch-grau', s.S, s.mpp, 1.6, seed); f = rausch(s.S, (5, 6), 5, seed); g = rausch(s.S, (14, 16), 4, seed+1); s.C[:] = .66; s.C *= 1+.32*(ma-1); s.C *= (1+.05*f+.03*g)[..., None]; s.H = f*.006*falten+g*.0015; s.T[:] = 1; s.R[:] = .95; q = sm(.9, 2., rausch(s.S, (9, 11), 5, seed+2)); s.C *= (1-.16*q)[..., None]
def band(P, w):
    """Umriss eines Bandes mit spitzen, nicht gerundeten Ecken"""
    d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1); m = np.concatenate([n[:1], n[:-1]+n[1:], n[-1:]]); m /= np.linalg.norm(m, axis=1, keepdims=True); nn = np.concatenate([n[:1], n]); m = m/np.maximum((m*nn).sum(1, keepdims=True), .35); return np.concatenate([P+m*w/2, (P-m*w/2)[::-1]])
def streifen(s, P, w):
    """aufgenaehtes dunkles Band entlang eines Linienzugs, scharfe Ecken, mit Stichen"""
    M = np.zeros(s.S, np.uint8); q = (P/s.mpp*16).astype(np.int32); cv2.fillPoly(M, [(band(P, w)/s.mpp*16).astype(np.int32).reshape(-1, 1, 2)], 255, cv2.LINE_AA, 4); a = cv2.GaussianBlur(M.astype(np.float32)/255, (0, 0), 1.2); ab = np.clip(a*1.15-.42*sm(1.0, 1.9, rausch(s.S, (24, 28), 4, 13)), 0, 1); s.C += (hexs('5a3318')*(.9+.12*rausch(s.S, (20, 20), 3, 14))[..., None]-s.C)*ab[..., None]; s.T *= 1-ab; s.H += a*.005
def zacken(x0, x1, y, hub, n, ph=0): x = np.linspace(x0, x1, n+1); return np.stack([x, y+hub*np.where((np.arange(n+1)+ph) % 2 == 0, -1, 1)*.5], 1)
def loecher(s, seed, n, g=(.03, .08)):
    """kleine geflickte Loecher und Schlitze als dunkle Flecken"""
    r = np.random.default_rng(seed); m, h = s.m; w = np.zeros(s.S, np.float32)
    for i in range(n): cx, cy, a, b, t = r.uniform(.05, .95)*m, r.uniform(.05, .95)*h, r.uniform(*g), r.uniform(*g)*.45, r.normal(0, .3); X, Y = s.X-cx, s.Y-cy; w = np.maximum(w, sm(1.25, .8, np.hypot((X*np.cos(t)+Y*np.sin(t))/a, (Y*np.cos(t)-X*np.sin(t))/b)))
    s.misch(w*.85, hexs('33200f')); s.T *= 1-w*.9; s.H -= w*.006
def segel():
    """Sonnensegel: x laengs der Front, unten = Vorderkante; ein Zackenband laeuft ohne Luecke durch, darunter ein duennes"""
    s = I('segel'); m, h = s.m; tuchgrund(s, 101); streifen(s, zacken(-.35, m+.35, h*.47, 1.05, 15), .25); streifen(s, zacken(-.35, m+.35, h*.655, 1.05, 15), .10)
    for o in (.05,): s.H += np.exp(-((s.Y-o)/.02)**2)*.01+np.exp(-((s.Y-h+o)/.02)**2)*.01
    for x in np.arange(1.2, m, 1.2): n = np.exp(-((s.X-x)/.012)**2); s.H += n*.006; s.C *= (1-.16*n)[..., None]
    loecher(s, 102, 22); return s.fertig(.4, .4, .05)
def banner():
    """langes Fahnentuch: ein breites Zickzack von oben bis unten"""
    s = I('banner'); m, h = s.m; tuchgrund(s, 111); y = np.linspace(-.1, h+.1, 13); P = np.stack([m/2+np.where(np.arange(13) % 2 == 0, -1, 1)*m*.27, y], 1); streifen(s, P, .125)
    for q in (.035, m-.035): s.H += np.exp(-((s.X-q)/.012)**2)*.006
    loecher(s, 112, 9, (.02, .045)); return s.fertig(.6, .5, .03)
def flagge():
    """gekreuzte Stosszaehne, sonst nichts: links = Mast"""
    s = I('flagge'); m, h = s.m; tuchgrund(s, 121); cx, cy = 1.02, h*.5
    for q in (-1, 1):
        t = np.linspace(0, 1, 40); x = q*(-.66+1.24*t); y = .46-.98*t+.42*np.sin(t*np.pi)*(.55+.45*t); L = [(np.stack([cx+x, cy+y], 1), .21, .030)]; H = leisten(s.S, L, s.mpp, .9); a = sm(.002, .012, H); hof = cv2.GaussianBlur(a, (0, 0), .018/s.mpp); s.misch(hof*.55, hexs('5f3a12')); s.C += (hexs('4b2b18')*(.72+7.*H)[..., None]-s.C)*a[..., None]; s.T *= 1-a; s.H += H*.35
    loecher(s, 122, 12, (.02, .06)); return s.fertig(.5, .5, .04)
def tuch():
    s = I('tuch'); tuchgrund(s, 131, 1.6); loecher(s, 132, 8); return s.fertig(.6, .5, .05)
def rest():
    """helle, unbemalte Bruchflaeche"""
    s = I('rest'); ma = malerei('fels', s.S, s.mpp, 2.0, 141); f = rausch(s.S, (16, 16), 5, 142); s.C[:] = hexs('c49a6c'); s.C *= 1+.5*(ma-1); s.H = f*.012; s.R[:] = .95; return s.fertig(.7, .5)
AUFTRAG = [(n, ()) for n in 'mauer zahn segel stein boden sand banner flagge tuch bronze leder holz seil bogen dunkel rest'.split()]
KACHEL = ('mauer', 'zahn', 'bronze', 'leder'); SAUM = 8        # rundum laufende Inseln: 8 Atlaspunkte Ueberlauf links und rechts, damit an der Naht nichts durchblutet
def baue(a):
    cv2.setNumThreads(1); s = globals()[a[0]](*a[1]); del s.X, s.Y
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
