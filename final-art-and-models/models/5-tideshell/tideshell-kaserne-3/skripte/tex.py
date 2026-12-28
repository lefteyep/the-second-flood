"""Bilder der Tideshell-Kaserne, dritte Fassung: ein gemeinsamer Atlas (2048) fuer alle Stufen und die Ruine. Alles als Hoehe in Metern gezeichnet, Farbe darauf.
python3 tex.py  -> out/atlas.npz (doppelte Groesse) und out/atlas_*.png"""
import numpy as np, cv2, os, sys
from multiprocessing import Pool
from scipy.interpolate import PchipInterpolator
MAT = '/mnt/project-files/footmen/bilder/v3/material/'
N = 2048; SS = 2
# Insel: x, y, Breite, Hoehe in Atlaspunkten (2048) und die Breite in Metern
INSEL = dict(mauer=(0, 0, 1024, 1024, 5.0), auster=(1024, 0, 512, 512, 2.2), panzer=(1536, 0, 512, 512, 2.4), segel=(1024, 512, 640, 448, 5.6), flagge=(1024, 960, 448, 320, 2.1), banner=(1664, 512, 192, 768, .90),
             holz=(1856, 512, 192, 256, .5), seil=(1856, 768, 192, 256, .25), pocke=(1856, 1024, 192, 256, .3), bronze=(1472, 960, 192, 320, 1.2), stein=(0, 1024, 768, 512, 3.6), boden=(0, 1536, 512, 512, 4.6), fels=(512, 1536, 512, 512, 3.0),
             dunkel=(768, 1024, 256, 512, 1.2), glut=(1024, 1280, 384, 256, 2.4), tang=(1408, 1280, 256, 256, 1.0), tuch=(1664, 1280, 384, 768, 2.4), rest=(1024, 1536, 640, 512, 3.0))
INSEL['sand'] = INSEL['fels']; INSEL['leder'] = INSEL['fels']; INSEL['zahn'] = INSEL['panzer']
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

STEIN = hexs('ab9883'); HELL = hexs('b5a58f'); BRAUN = hexs('3a3026'); GOLD = hexs('6e5230'); ALGE = hexs('3d4029')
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
ROWS = [.42, .37, .45, .34, .43, .38, .46, .36, .40, .37, .395]
from scipy.spatial import cKDTree
def zellen(s, gr, seed, wirr=.045, flach=1., versatz=.8):
    """unregelmaessige Vielecke, links und rechts nahtlos: Kennzahl je Stein und Abstand zur Fuge in Metern"""
    r = np.random.default_rng(seed); m, h = s.m; nx = max(3, int(round(m/gr))); ny = max(3, int(round(h/(gr*flach)))); P = np.array([((j+.5*(i % 2)+r.uniform(.5-versatz/2, .5+versatz/2))*m/nx % m, (i+r.uniform(.5-versatz/2, .5+versatz/2))*h/ny) for i in range(-1, ny+1) for j in range(nx)])
    Q = np.concatenate([P+[d*m, 0] for d in (-1, 0, 1)]); wx = s.X+wirr*per(s.S, (14, 14), 4, seed+1); wy = s.Y+wirr*per(s.S, (14, 14), 4, seed+2); a, b = wx[::2, ::2], wy[::2, ::2]; d, i = cKDTree(Q*[1, 1/flach]).query(np.stack([a.ravel(), b.ravel()/flach], 1), 2, workers=1); q0, q1 = Q[i[:, 0]]*[1, 1/flach], Q[i[:, 1]]*[1, 1/flach]
    e = ((d[:, 1]**2-d[:, 0]**2)/(2*np.linalg.norm(q0-q1, axis=1))).reshape(a.shape).astype(np.float32); z = (i[:, 0] % len(P)).reshape(a.shape).astype(np.float32); return cv2.resize(e, (s.S[1], s.S[0]), interpolation=cv2.INTER_LINEAR), cv2.resize(z, (s.S[1], s.S[0]), interpolation=cv2.INTER_NEAREST).astype(int), len(P)
def perlstein(s, z, n, seed, ma, fw=14):
    """heller Meeresstein mit einem Hauch Perlmutt: je Stein ein Ton, darin rosa, blaue und warme Wolken"""
    r = np.random.default_rng(seed); t = r.normal(0, 1, n+1); s.C *= 1+.55*(ma-1); s.C *= (1+.075*t[z])[..., None]; s.C *= 1+(.030*r.normal(0, 1, n+1))[z][..., None]*np.array([1, 0, -1.2], np.float32); p = per(s.S, (fw, fw), 5, seed+1); q = per(s.S, (fw+2, fw+1), 5, seed+2)
    s.misch(sm(.3, 1.6, p)*.38, hexs('ab8d80')); s.misch(sm(.4, 1.7, -p)*.22, hexs('9299a2')); s.misch(sm(.5, 1.8, q)*.42, hexs('c8b594')); s.misch(sm(.6, 1.9, -q)*.42, hexs('6e665c'))
def adern(s, e, seed, w=(.010, .026)):
    """Goldadern in den Fugen, mal dick, mal duenn, stellenweise ausgebrochen"""
    b = w[0]+(w[1]-w[0])*sm(-1.2, 1.4, per(s.S, (12, 12), 3, seed)); weg = sm(.95, 1.35, per(s.S, (10, 11), 4, seed+1)); g = sm(b*1.05, b*.75, e)*(1-weg); s.misch(sm(b*2.0, b*.7, e)*.62, BRAUN); f = per(s.S, (70, 70), 3, seed+2); s.C += (GOLD*(1+.16*f)[..., None]-s.C)*g[..., None]; s.M = np.maximum(s.M, g*.55); s.R = s.R*(1-g)+.55*g; return g
def fuss(s, y0, y1):
    """unten nass, dunkel, veralgt, mit Seepockenflecken; y = Hoehe ueber dem unteren Rand"""
    y = s.m[1]-s.Y+.22*per(s.S, (7, 9), 4, 301); a = sm(y1, y0, y); s.misch(a*.74, hexs('4a453a')); s.misch(a*sm(-.2, 1.2, per(s.S, (12, 14), 5, 302))*.66, ALGE); s.M *= 1-a*.6
    r = np.random.default_rng(303); h = s.m[1]
    for i in range(420):
        x, yy, g = r.uniform(.05, s.m[0]-.05), h-abs(r.normal(0, y1*.62)), r.uniform(.016, .042); k = int(g/s.mpp*1.5)+2; cx, cy = int(x/s.mpp), int(yy/s.mpp)
        if cy-k < 0 or cy+k >= s.S[0] or cx-k < 0 or cx+k >= s.S[1]: continue
        w = (slice(cy-k, cy+k), slice(cx-k, cx+k)); d = np.hypot(s.X[w]-x, s.Y[w]-yy)/g; m = sm(1.1, .85, d); s.C[w] += (hexs('9d9486')*r.uniform(.75, 1.1)-s.C[w])*(m*.9)[..., None]; s.C[w] *= (1-.75*sm(.46, .30, d))[..., None]; s.H[w] = np.maximum(s.H[w], s.H[w]*(1-m)+m*(.012+.014*np.clip(1-d, 0, 1)-.026*sm(.45, .25, d))); s.M[w] *= 1-m
def mauer():
    s = I('mauer'); e, z, n = zellen(s, .62, 11, .05, .92); s.C[:] = STEIN; s.R[:] = .66; perlstein(s, z, n, 12, nahtlos(s, 'fels')); r = np.random.default_rng(13); fl = per(s.S, (16, 16), 5, 14); fe = per(s.S, (90, 90), 3, 15); ri = risse(s, 16, 30, (.2, .6), .005); ab = sm(1.2, 1.5, per(s.S, (18, 18), 4, 17)); g = sm(0, .030, e)
    s.H = .024*g+(.012*r.normal(0, 1, n+1))[z]+fl*.0045+fe*.0009-ab*.009-ri*1.8; s.misch(ab*.3, hexs('c9bdab')); s.misch(sm(.002, .006, ri)*.6, BRAUN); s.misch(sm(.5, 1.7, per(s.S, (30, 5), 4, 18))*.30, hexs('5d564b')); adern(s, e, 19, (.018, .034)); fuss(s, .15, 1.15); return s.fertig(.55, .5)
def stein():
    """behauener heller Stein, ruhig: weiche Wolken, wenige Kerben (die Quader zeigen nur kleine Ausschnitte, feines Rauschen wuerde dort zu Punkten)"""
    s = I('stein'); s.C[:] = HELL; ma = cv2.GaussianBlur(malerei('fels', s.S, s.mpp, 2.6, 41), (0, 0), .008/s.mpp); s.C *= 1+.40*(ma-1); p = per(s.S, (6, 6), 2, 43); q = per(s.S, (7, 7), 2, 44); s.misch(sm(.3, 1.5, p)*.32, hexs('ab8d80')); s.misch(sm(.4, 1.6, -p)*.25, hexs('9299a2')); s.misch(sm(.4, 1.6, q)*.35, hexs('c8b594')); s.misch(sm(.6, 1.8, -q)*.35, hexs('80766a')); ri = risse(s, 44, 16, (.15, .5), .006); s.H = p*.003-ri*1.2; s.misch(sm(.002, .006, ri)*.5, BRAUN); s.R[:] = .7; return s.fertig(.15, .3)
def boden():
    s = I('boden'); e, z, n = zellen(s, .74, 51, .05, 1.); s.C[:] = hexs('6d655b'); s.R[:] = .72; perlstein(s, z, n, 52, malerei('fels', s.S, s.mpp, 2.4, 53)); s.C *= .74; r = np.random.default_rng(54); s.H = .022*sm(0, .03, e)+(.009*r.normal(0, 1, n+1))[z]+per(s.S, (14, 14), 5, 55)*.004; s.misch(sm(.2, 1.4, per(s.S, (6, 6), 5, 56))*.55, ALGE); adern(s, e, 57, (.004, .014)); return s.fertig(.55, .4)
def fels():
    """nasser dunkler Uferfels mit Algen und Seepocken"""
    s = I('fels'); ma = malerei('fels', s.S, s.mpp, 1.8, 61); s.C[:] = hexs('57524a'); s.C *= 1+.7*(ma-1); f = rausch(s.S, (9, 9), 6, 62); s.C *= (1+.09*f)[..., None]; s.misch(sm(0, 1.4, rausch(s.S, (7, 7), 5, 63))*.6, ALGE); s.misch(sm(.8, 1.8, rausch(s.S, (12, 12), 5, 64))*.4, hexs('8d8678')); s.H = f*.012; s.R[:] = .55; fuss(s, -9, 1.9); return s.fertig(.7, .5)
def auster():
    """Austernschale: oben (y=0) das Schloss, unten der Rand. Breite Flaeche mit feinen Strahlen vom Schloss, zwei bis drei Wachstumslagen, dicker heller Rand"""
    s = I('auster'); m, h = s.m; y = s.Y/h; x = (s.X/m-.5)*2; w = y+.030*per(s.S, (3, 5), 3, 71)+.012*np.sin(s.X/m*2*np.pi*5+1.); k = np.clip(w, 0, .999)**1.25*3.2; f = k-np.floor(k); ma = malerei('fels', s.S, s.mpp, 2.2, 74); ma = 1+.5*(ma-1)
    st = np.interp(x*(.55+.45/np.maximum(.25, y)*.45), np.linspace(-3, 3, 700), cv2.GaussianBlur(np.random.default_rng(78).normal(0, 1, (1, 700)).astype(np.float32), (0, 0), 1.6)[0]*2.2).astype(np.float32); st += .5*np.interp(x, np.linspace(-1, 1, 260), cv2.GaussianBlur(np.random.default_rng(79).normal(0, 1, (1, 260)).astype(np.float32), (0, 0), 1.)[0]*1.8).astype(np.float32); st *= .6+.5*per(s.S, (3, 8), 3, 80)
    s.C[:] = hexs('84705c'); s.C *= ma; s.misch(sm(.1, 1.5, st)*.55, hexs('b5a084')); s.misch(sm(.1, 1.5, -st)*.55, hexs('4f3f31')); p = per(s.S, (6, 7), 4, 76); s.misch(sm(.3, 1.5, p)*.45, hexs('9c8a8c')); s.misch(sm(.3, 1.5, -p)*.34, hexs('6f757c')); s.misch(sm(.86, 1., f)*.65*sm(.15, .4, y), hexs('cdb68f')); s.misch(sm(.14, .0, f)*.70*sm(.1, .3, y), hexs('3a2e24')); s.misch(sm(.30, .0, y)*.45, hexs('4f4032'))
    r = y+.018*per(s.S, (14, 5), 4, 81); s.misch(np.exp(-((r-.875)/.022)**2)*.65, hexs('3a2c1f')); s.misch(sm(.895, .93, r)*.92, hexs('cbb083')*1.); s.C *= (1+.10*sm(.9, .95, r)*per(s.S, (20, 9), 3, 82))[..., None]
    s.H = .016*f**2*sm(.1, .3, y)+st*.0035+p*.003+.022*sm(.89, .94, r); s.R[:] = .52; return s.fertig(.75, .5)
def panzer():
    """Krabbenpanzer, Mitte der Insel = Scheitel: dunkler Ruecken mit Furchen, heller hoeckriger Rand"""
    s = I('panzer'); m, h = s.m; ma = malerei('leder', s.S, s.mpp, 1.4, 81); x = (s.X/m-.5)*2; y = (.5-s.Y/h)*2; q = np.hypot(x, y); f = rausch(s.S, (9, 9), 5, 82); s.C[:] = hexs('6a4a36'); s.C *= 1+.6*(ma-1); s.C *= (1+.10*f)[..., None]; s.misch(sm(.45, .95, q+.07*f)*.80, hexs('b8a283')); s.misch(sm(.25, 1.5, f)*.35, hexs('4a3428')); s.H = f*.004; ax = np.abs(x)+.03*f
    fu = np.maximum.reduce([np.exp(-((ax-(.20+.22*(y-.05)**2))/.022)**2)*sm(.75, .5, np.abs(y)), np.exp(-((y+.12-.55*(ax-.2)**2)/.022)**2)*sm(.8, .55, ax), np.exp(-((y-.36+.35*ax)/.018)**2)*sm(.62, .40, ax)]); s.H -= fu*.022; s.misch(fu*.6, hexs('2b1e16')); r = np.random.default_rng(83)
    for i in range(420):
        a, d0 = r.uniform(0, 6.283), r.uniform(0, 1)**.45*.97; xx, yy = m*(.5+.5*d0*np.cos(a)), h*(.5+.5*d0*np.sin(a)); g = r.uniform(.010, .016)+.030*d0**3*r.random(); k = int(g/s.mpp*1.4)+2; cx, cy = int(xx/s.mpp), int(yy/s.mpp); w = (slice(max(0, cy-k), cy+k), slice(max(0, cx-k), cx+k)); d = np.hypot(s.X[w]-xx, s.Y[w]-yy)/g; p = np.clip(1-d*d, 0, 1); s.H[w] += p**.7*g*.42; s.C[w] += (s.C[w]*1.45-s.C[w])*(sm(.2, .9, p)*.7)[..., None]
    s.R[:] = .5; return s.fertig(.75, .5)
def pocke():
    """Seepocke: unten Fuss, oben die dunkle Oeffnung"""
    s = I('pocke'); m, h = s.m; y = s.Y/h; l = np.abs(np.sin(s.X/m*np.pi*7+.4*per(s.S, (5, 5), 3, 91))); s.C[:] = hexs('a79d8f'); s.C *= (.72+.36*l+.05*per(s.S, (12, 12), 4, 92))[..., None]; s.misch(sm(.16, .06, y)*.95, hexs('1b1713')); s.misch(sm(.75, 1., y)*.5, hexs('4c4838')); s.H = l*.004; s.R[:] = .8; return s.fertig(.5, .4)
def bronze():
    """altes Gold: gehaemmert, oben und unten ein Wulst, Nieten in der Mitte, gruen angelaufen"""
    s = I('bronze'); m, h = s.m; y = s.Y/h; f = per(s.S, (22, 16), 4, 101); ma = malerei('stahl', s.S, s.mpp, .9, 102); s.C[:] = GOLD; s.C *= 1+.35*(ma-1); s.C *= (1+.06*f)[..., None]; e = np.minimum(y, 1-y); wu = sm(.20, .15, e); s.H = f*.0018+wu*.012; s.misch(np.exp(-((e-.20)/.022)**2)*.75, hexs('2f2415')); s.misch(sm(.7, 1.8, per(s.S, (5, 5), 4, 103))*.55, hexs('45523f')); s.misch(sm(.7, 1.8, per(s.S, (4, 4), 4, 104))*.6, hexs('3b2c1a'))
    for i in range(6): d = np.hypot((s.X-(i+.5)*m/6), s.Y-h/2)/.052; q = np.clip(1-d*d, 0, 1); s.H += np.sqrt(q)*.026; s.misch(sm(.2, .8, q)*.45, hexs('96733f')); s.misch(np.exp(-((d-1.12)/.14)**2)*.6, hexs('2f2415'))
    s.M[:] = .62; s.R[:] = .56; return s.fertig(.6, .7)
def holz():
    s = I('holz'); ma = malerei('holz', s.S, s.mpp, 1.2, 111); s.C[:] = hexs('594636'); s.C *= 1+.7*(ma-1); f = per(s.S, (4, 22), 4, 112); s.H = f*.0025; s.C *= (1+.12*f)[..., None]; s.R[:] = .8; return s.fertig(.7, .4)
def seil():
    s = I('seil'); m, h = s.m; w = np.sin((s.X/m*3+s.Y/h*9)*2*np.pi); s.C[:] = hexs('7a6a4c'); s.C *= (1+.22*w)[..., None]; s.H = w*.006; s.R[:] = .95; return s.fertig(.6, .4)
def dunkel():
    s = I('dunkel'); s.C[:] = hexs('15130f'); s.misch(sm(.6, 1., s.Y/s.m[1])*.6, hexs('38352b')); s.R[:] = 1.; return s
def glut():
    """Laternenglas: warmes Licht hinter kleinen Scheiben, zur Mitte jeder Scheibe heller"""
    s = I('glut'); m, h = s.m; a = np.abs((s.X/m*8) % 1-.5)*2; b = np.abs((s.Y/h*3) % 1-.5)*2; f = per(s.S, (18, 22), 4, 121); k = np.clip(1.08-.42*a*a-.42*b*b+.12*f, .25, 1.1); s.C[:] = hexs('f0a040'); s.C *= k[..., None]; s.misch(sm(.6, 1.1, k)*.6, hexs('ffdf95')); s.G = np.clip(k*.85, .2, 1); s.R[:] = .3; return s
def tang():
    s = I('tang'); m, h = s.m; f = rausch(s.S, (5, 40), 4, 131); s.C[:] = hexs('4a5129'); s.C *= (1+.16*f)[..., None]; s.misch(sm(.2, 1.4, rausch(s.S, (7, 8), 5, 132))*.5, hexs('6b6231')); s.misch(sm(.2, 1.4, rausch(s.S, (6, 8), 5, 133))*.5, hexs('2c3320')); s.H = f*.003; s.R[:] = .5; return s.fertig(.6, .4)
def tuchgrund(s, seed, falten=1.):
    """schweres Segeltuch: ruhiger Grund, Faeden laengs und quer, weiche Falten nach unten, unten vom Salz gebleicht; keine Wolken (die wirkten wie Tarnstoff)"""
    m, h = s.m; r = np.random.default_rng(seed); X_ = s.X+.05*rausch(s.S, (2, 2), 2, seed+5); xs = np.linspace(-.5, m+.5, 400); k = cv2.GaussianBlur(r.normal(0, 1, (1, 400)).astype(np.float32), (0, 0), 400*.055/(m+1))[0]; k /= k.std(); fa = np.interp(X_, xs, k).astype(np.float32)*(.65+.35*s.Y/h)
    kette = np.interp(s.X, np.linspace(0, m, int(m/.022)), r.normal(0, 1, int(m/.022))).astype(np.float32); schuss = np.interp(s.Y, np.linspace(0, h, int(h/.022)), r.normal(0, 1, int(h/.022))).astype(np.float32); bahn = np.exp(-((((s.X/m*max(2, round(m/.7))) % 1)-.5)*m/max(2, round(m/.7))/.008)**2)
    s.C[:] = .60; s.C *= (1+.055*fa+.022*kette+.012*schuss-.16*bahn)[..., None]; s.C *= (1+.10*sm(.72, 1., s.Y/h+.05*rausch(s.S, (2, 9), 3, seed+7)))[..., None]; s.C *= (1-.12*sm(.18, .0, s.Y/h))[..., None]; s.H = fa*.007*falten+(kette+.5*schuss)*.0004+bahn*.004; s.T[:] = 1; s.R[:] = .92
def auftrag(s, H, farbe='c9b894', hof=.5):
    """aufgesticktes helles Zeichen mit dunklem Rand"""
    a = sm(.0015, .008, H); h_ = cv2.GaussianBlur(a, (0, 0), .012/s.mpp); s.misch(h_*hof, hexs('2b2418')); s.C += (hexs(farbe)*(.86+.09*rausch(s.S, (30, 30), 3, 14))[..., None]-s.C)*a[..., None]; s.T *= 1-a; s.H += a*.004
def welle(s, cx, cy, g, spiegel=1, hoch=1.):
    """Welle, die sich ueberschlaegt: voller Wellenberg mit Hohlkehle, davor eine kleinere, darunter zwei Linien"""
    from scipy.interpolate import CubicSpline
    M = np.zeros(s.S, np.uint8)
    def feld(K):
        P = np.concatenate([CubicSpline(np.linspace(0, 1, len(k)), np.array(k))(np.linspace(0, 1, 60)) for k in K]); q = np.stack([cx+spiegel*P[:, 0]*g, cy-P[:, 1]*g*hoch], 1)/s.mpp*16; cv2.fillPoly(M, [q.astype(np.int32).reshape(-1, 1, 2)], 255, cv2.LINE_AA, 4)
    pt = lambda *L: [((x-1540)/241, (297-y)/241) for x, y in L]          # Umriss vom Vordach des Gemaeldes abgenommen
    feld([pt((1262, 298), (1340, 294), (1400, 268), (1460, 232), (1530, 203), (1610, 195), (1668, 215), (1694, 250), (1686, 278), (1664, 293)), pt((1664, 293), (1640, 288), (1646, 266), (1630, 246), (1590, 240), (1540, 252), (1495, 280), (1470, 309)), pt((1470, 309), (1450, 306), (1400, 311), (1330, 315), (1262, 298))])
    feld([pt((1622, 280), (1590, 285), (1573, 310), (1580, 335), (1610, 355), (1660, 352), (1710, 343), (1755, 365), (1812, 402)), pt((1812, 402), (1790, 350), (1755, 318), (1710, 306), (1670, 322), (1632, 325), (1611, 310), (1622, 280))])
    return cv2.GaussianBlur(M.astype(np.float32)/255, (0, 0), 1.)*.02
def saumband(s, w, seiten=''):
    m, h = s.m; d = np.minimum(np.minimum(s.X, m-s.X), np.minimum(s.Y, h-s.Y)); a = sm(w*1.05, w*.9, d); s.C += (GOLD*(.9+.12*rausch(s.S, (40, 40), 3, 15))[..., None]-s.C)*(a*.92)[..., None]; s.T *= 1-a; s.M = np.maximum(s.M, a*.35); s.H += a*.006
def segel():
    s = I('segel'); m, h = s.m; tuchgrund(s, 141); auftrag(s, welle(s, m*.5, h*.52, 1.25)); saumband(s, .10); return s.fertig(.4, .4, .05)
def flagge():
    s = I('flagge'); m, h = s.m; tuchgrund(s, 151); auftrag(s, welle(s, m*.5, h*.50, .72, 1, 1.55)); saumband(s, .055); return s.fertig(.45, .4, .03)
def banner():
    s = I('banner'); m, h = s.m; tuchgrund(s, 161); auftrag(s, welle(s, m*.5, m*.80, .36, 1, 1.7)); saumband(s, .045); r = np.random.default_rng(162)
    return s.fertig(.45, .4, .03)
def tuch():
    s = I('tuch'); tuchgrund(s, 171, 1.6); return s.fertig(.6, .5, .05)
def rest():
    s = I('rest'); ma = malerei('fels', s.S, s.mpp, 2.0, 181); f = rausch(s.S, (16, 16), 5, 182); s.C[:] = hexs('8f8578'); s.C *= 1+.6*(ma-1); s.H = f*.012; s.R[:] = .9; return s.fertig(.7, .5)
AUFTRAG = [(n, ()) for n in 'mauer stein boden fels auster panzer segel flagge banner holz seil pocke bronze dunkel glut tang tuch rest'.split()]
KACHEL = ('mauer',); SAUM = 8        # rundum laufende Inseln: 8 Atlaspunkte Ueberlauf links und rechts, damit an der Naht nichts durchblutet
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
