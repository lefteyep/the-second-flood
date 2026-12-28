"""Bilder der Steelcrown-Kaserne: ein gemeinsamer Atlas (2048) fuer alle Stufen und die Ruine. Alles als Hoehe in Metern gezeichnet, Farbe darauf.
python3 tex.py  -> out/atlas.npz (doppelte Groesse) und out/atlas_*.png"""
import numpy as np, cv2, os, sys
from multiprocessing import Pool
from scipy.interpolate import PchipInterpolator
MAT = '/mnt/project-files/footmen/bilder/v3/material/'
N = 2048; SS = 2
# Insel: x, y, Breite, Hoehe in Atlaspunkten (2048) und die Breite in Metern
INSEL = dict(mauer=(0, 0, 1024, 896, 4.6), feder=(1024, 0, 256, 1024, .80), feder2=(1472, 0, 256, 1024, .80), deck=(1280, 0, 192, 512, .62), deck2=(1280, 512, 192, 512, .62), banner=(1728, 0, 320, 1024, 1.0),
             stein=(0, 896, 640, 512, 3.0), holz=(640, 896, 256, 512, .60), leiste=(896, 896, 128, 512, .30), boden=(0, 1408, 448, 448, 4.2), erde=(448, 1408, 448, 448, 5.0), wimpel=(0, 1856, 896, 192, 3.7),
             schindel=(1024, 1024, 512, 512, 3.2), putz=(1536, 1024, 256, 384, 2.4), bretter=(1792, 1024, 256, 384, 1.6), segel=(1024, 1536, 512, 512, 4.2), fenster=(1536, 1408, 192, 256, .80), eisen=(1728, 1408, 192, 256, 1.0), bronze=(1920, 1408, 128, 256, .80),
             glut=(1536, 1664, 192, 192, 1.0), dunkel=(1728, 1664, 192, 192, 2.0), seil=(1920, 1664, 128, 192, .20), rest=(1536, 1856, 512, 192, 3.0))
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
        for k in range(12): a += r.normal(0, .45); P.append(P[-1]+l/12*np.array([np.cos(a), np.sin(a)]))
        L.append((np.array(P), w*r.uniform(.7, 1.5), w*.4))
    return leisten(s.S, L, s.mpp, 1.)

STEIN = hexs('7c7262'); HELL = hexs('8b816f'); FUGE = hexs('3b342a'); MOOS = hexs('59603a'); BRAUN = hexs('2e261d'); STAHL = hexs('4d5862')
ROWS = [.36, .30, .40, .28, .37, .31, .42, .29, .35, .33, .38, .24]          # Summe 4.03 = Hoehe der Insel
def feldstein(s, seed, grund, kachel=2.4):
    ma = nahtlos(s, 'fels'); s.C[:] = grund; g = ma.mean(-1, keepdims=True); s.C *= 1+.50*(.8*g+.2*ma-1); s.C *= (1+.07*per(s.S, (5, 6), 4, seed+1))[..., None]
def mauer():
    """Feldsteinmauer: ungleiche, rund geschlagene Steine in wackligen Reihen, breite dunkle Fugen, Moos unten"""
    s = I('mauer'); r = np.random.default_rng(3); m, h = s.m; s.X += .030*per(s.S, (7, 8), 3, 171); s.Y += .026*per(s.S, (7, 8), 3, 172); R = np.array(ROWS)*h/sum(ROWS); D, K, Hs = steine(s, R, (.26, .74), r, rund=.10, hub=.016)
    feldstein(s, 5, STEIN); t = np.random.default_rng(8).normal(0, 1, K.max()+2); t2 = np.random.default_rng(9).normal(0, 1, K.max()+2); s.C *= (1+.13*t[K])[..., None]; s.C *= 1+.028*t2[K][..., None]*np.array([1, .1, -1.2], np.float32)
    fl = per(s.S, (14, 16), 5, 21); fe = per(s.S, (90, 100), 3, 22); ab = sm(1.1, 1.5, per(s.S, (17, 19), 4, 23)); g = np.sqrt(np.clip(D/.075, 0, 1)); f = sm(.004, .018, D); ri = risse(s, 24, 26)
    s.H = .034*g+Hs*f+fl*.0045+fe*.0010-ab*.010-ri*1.6
    s.misch(sm(.5, 1.6, per(s.S, (5, 6), 5, 25))*.55, hexs('564d40')); s.misch(sm(.7, 1.8, per(s.S, (7, 7), 5, 26))*.30, hexs('a3967f')); s.misch(ab*.35, hexs('a59a86')); s.misch(sm(.002, .006, ri)*.5, BRAUN); s.misch((1-sm(.002, .020, D))*.80, FUGE)
    s.misch(np.exp(-((D-.030)/.012)**2)*.20, hexs('aca08b')); s.misch(sm(.3, 1.4, per(s.S, (8, 10), 5, 27)+1.5*sm(.55, 1., s.Y/h)-.75)*(1-.6*g)*.7, MOOS); s.R[:] = .93; return s.fertig(.60, .50)
def stein():
    """behauene Quader: Zinnen, Eckquader, Abdeckplatten"""
    s = I('stein'); ma = malerei('fels', s.S, s.mpp, 2.2, 18); g = ma.mean(-1, keepdims=True); fl = rausch(s.S, (9, 10), 4, 40); fe = rausch(s.S, (110, 130), 3, 41); ab = sm(1.1, 1.4, rausch(s.S, (20, 22), 4, 43)); ri = risse(s, 44, 26, (.15, .5), .006)
    s.C[:] = HELL; s.C *= 1+.50*(.8*g+.2*ma-1); s.C *= (1+.06*fl+.008*fe)[..., None]; s.misch(sm(.5, 1.8, rausch(s.S, (8, 9), 5, 19))*.42, hexs('60564a')); s.misch(sm(.6, 1.8, rausch(s.S, (10, 9), 5, 20))*.30, hexs('b0a48f')); s.misch(ab*.30, hexs('b7ac98')); s.misch(sm(.9, 1.9, rausch(s.S, (12, 12), 5, 22))*.45, MOOS); s.misch(sm(.002, .006, ri)*.55, BRAUN)
    s.H = cv2.GaussianBlur(fl*.0045-ab*.0055, (0, 0), 3.)-ri*1.4+fe*.0006; s.R[:] = .92; return s.fertig(.28, .24)
def boden():
    s = I('boden'); r = np.random.default_rng(33); h = s.m[1]; s.X += .03*per(s.S, (8, 8), 3, 31); R = np.array([.42, .36, .46, .38, .44, .35, .40, .37, .45, .38]); R = R*h/R.sum(); D, K, Hs = steine(s, R, (.30, .66), r, rund=.10, hub=.012); feldstein(s, 34, hexs('6b6458')); t = np.random.default_rng(35).normal(0, 1, K.max()+2); s.C *= (1+.12*t[K])[..., None]; g = np.sqrt(np.clip(D/.07, 0, 1)); s.H = .026*g+Hs*sm(.004, .02, D)+per(s.S, (13, 13), 5, 36)*.003; s.misch((1-sm(.003, .020, D))*.7, FUGE); s.misch(sm(.3, 1.5, per(s.S, (4, 5), 5, 38))*.35, hexs('5f553f')); s.R[:] = .95; return s.fertig(.55, .4)
def erde():
    """festgetretene Erde mit Kies am Mauerfuss: oben an der Mauer, unten draussen"""
    s = I('erde'); f = per(s.S, (7, 9), 5, 51); st = sm(1.2, 1.7, per(s.S, (46, 52), 3, 53)); mb = malerei('ocker-erde', s.S, s.mpp, 3., 54); s.C[:] = hexs('685846'); s.C *= (1+.11*f)[..., None]; s.C *= 1+.45*(mb.mean(-1, keepdims=True)-1); s.misch(st*.7, hexs('8b8272')); s.misch(sm(.3, 1.3, per(s.S, (9, 10), 5, 55))*.45, hexs('55573a')); s.misch(sm(.2, 0, s.Y/s.m[1])*.45, hexs('362d22')); s.H = f*.012+st*.016; s.R[:] = .97; return s.fertig(.35, .35)
def holz():
    """alter Balken: Fasern laengs, Schwundrisse, dunkle Astloecher"""
    s = I('holz'); m, h = s.m; ma = malerei('holz', s.S, s.mpp, 1.3, 91, True); w = .02*rausch(s.S, (5, 3), 3, 90); f = rausch(s.S, (3, 34), 4, 92); f2 = rausch(s.S, (6, 80), 3, 93); s.C[:] = hexs('604530'); s.C *= 1+.45*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.13*f+.06*f2)[..., None]; ri = sm(1.25, 1.7, rausch(s.S, (3, 26), 3, 94)); s.H = f*.0022+f2*.0008-ri*.007; s.misch(ri*.7, hexs('24170d')); s.misch(sm(.5, 1.7, rausch(s.S, (6, 5), 4, 95))*.35, hexs('8d7050')); s.misch(sm(.7, 1.8, rausch(s.S, (4, 5), 4, 96))*.45, hexs('3f2917'))
    for x, y in ((.17, .3), (.42, .82)): d = np.hypot((s.X-x)/.018, (s.Y-y)/.03); s.misch(np.exp(-d**2)*.8, hexs('2a1a0e')); s.H += np.sin(d*2.4)*np.exp(-d/2)*.002
    s.R[:] = .88; return s.fertig(.65, .45)
def bretter():
    """Torblatt: senkrechte Bretter mit Spalten"""
    s = I('bretter'); m, h = s.m; r = np.random.default_rng(97); x = np.r_[0, np.cumsum(r.uniform(.8, 1.2, 7))]; x = x/x[-1]*m; f = rausch(s.S, (3, 60), 4, 98); ma = malerei('holz', s.S, s.mpp, 1.5, 99, True); s.C[:] = hexs('54392a'); s.C *= 1+.45*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.13*f)[..., None]; s.H = f*.002; sp = np.zeros(s.S, np.float32)
    for i in range(7): q = (s.X >= x[i]) & (s.X < x[i+1]); s.C[q] *= r.uniform(.82, 1.16); s.H[q] += r.uniform(-.006, .006); sp = np.maximum(sp, np.exp(-((s.X-x[i])/.009)**2))
    s.H -= sp*.016; s.misch(sp*.85, hexs('150d07')); s.misch(sm(.6, 1., s.Y/h)*.4, hexs('33251a')); s.R[:] = .9; return s.fertig(.6, .4)
def putz():
    """Lehmputz zwischen Balken: fleckig, Risse, Raender schmutzig"""
    s = I('putz'); m, h = s.m; f = rausch(s.S, (6, 5), 5, 151); g = rausch(s.S, (60, 50), 3, 152); ri = risse(s, 153, 26, (.2, .7), .006); ab = sm(1.35, 1.6, rausch(s.S, (9, 8), 5, 154)); s.C[:] = hexs('a99c86'); s.C *= (1+.07*f+.025*g)[..., None]; s.misch(sm(.3, 1.5, f)*.35, hexs('82755f')); s.misch(sm(.3, 1.6, rausch(s.S, (3, 14), 4, 155))*.40, hexs('75684f')); s.misch(sm(.002, .006, ri)*.6, hexs('4a3f30')); s.misch(ab*.8, hexs('7b6347')); s.H = f*.004+g*.001-ri*1.2-ab*.012; s.R[:] = .95; return s.fertig(.55, .35)
def feder(name='feder', seed=0, dicht=26, w0=.8):
    """geschmiedete Stahlfeder: Kiel als Grat, schraege Aeste, Hammerschlaege, blanke Raender, Rost an der Wurzel. oben = Spitze"""
    s = I(name); m, h = s.m; r = np.random.default_rng(200+seed); x = (s.X-m/2)/(m/2); y = 1-s.Y/h; k = 1-.75*y; a = np.abs(x); D = rausch(s.S, (h/m*7, 7), 4, 201+seed); ph = (s.Y-a*m*.62+.012*D)*dicht/m*2*np.pi; ast = np.sin(ph); fein = np.sin(ph*3.1+2*D)
    ma = malerei('stahl', s.S, s.mpp, 1.3, 202+seed); s.C[:] = STAHL; s.C *= 1+.55*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.10*D+.035*ast)[..., None]
    schl = np.zeros(s.S, np.float32)                              # tiefere Spalten zwischen einzelnen Aesten
    for i in range(9): y0 = r.uniform(.10, .92)*h; sg = r.choice([-1, 1]); q = (s.Y-a*m*.62-y0); schl = np.maximum(schl, np.exp(-(q/.0055)**2)*(x*sg > .18)*sm(.18, .5, a))
    kiel = np.exp(-(x/(.085*k+.02))**2); s.H = .016*kiel+(1-a)*.018+ast*.0011*(1-kiel)+fein*.0004+D*.0025-schl*.009; s.misch(kiel*.42, hexs('84909b')); s.misch(np.exp(-((a-(.085*k+.05))/.035)**2)*.45, hexs('2f363e')); s.misch(schl*.8, hexs('1f242a')); s.misch(sm(.84, .99, a)*.40, hexs('929da7')); s.misch(sm(.72, 1., y)*.22, hexs('8c97a2'))
    s.misch(sm(.62, .10, y)*.62, hexs('262d35')); ro = sm(.9, 1.8, rausch(s.S, (h/m*4, 5), 5, 203+seed)); s.misch(ro*.55, hexs('6b4a33')); s.M[:] = .55-.4*ro; s.R[:] = .50+.03*D+.3*ro; return s.fertig(.45, .55, .02)
def feder2(): return feder('feder2', 5, 22)
def deck(): return feder('deck', 9, 18)
def deck2(): return feder('deck2', 13, 20)
def schindel():
    """Schiefer: nur die Flaeche, die Reihen sind echte Stufen; senkrechte Fugen, kippelige Hoehen"""
    s = I('schindel'); m, h = s.m; r = np.random.default_rng(161); n = 8; s.C[:] = hexs('4a525b'); ma = nahtlos(s, 'fels').mean(-1, keepdims=True); s.C *= 1+.45*(ma-1); f = per(s.S, (30, 9), 4, 162); fu = np.zeros(s.S, np.float32)
    for i in range(n):
        q = (s.Y >= i*h/n) & (s.Y < (i+1)*h/n); b = r.uniform(.75, 1.3, 9); b = b/b.sum()*m; x = np.cumsum(b)-b/2+r.uniform(0, .3)
        for j in range(9): dx = (s.X-x[j]+m/2) % m-m/2; w = q & (np.abs(dx) <= b[j]/2); s.C[w] *= r.uniform(.78, 1.22)*np.array([r.normal(1, .03), 1, r.normal(1, .03)]); s.H[w] = r.uniform(-.006, .006)+r.normal(0, .02)*dx[w]; e = b[j]/2-np.abs(dx); fu[w] = np.maximum(fu[w], np.exp(-(e[w]/.010)**2))
    s.H += f*.0022-fu*.014; s.misch(fu*.8, hexs('16191d')); s.misch(sm(.9, 1.8, per(s.S, (9, 10), 5, 163))*.45, hexs('5a5f45')); s.C *= (1+.06*f)[..., None]; s.R[:] = .78; return s.fertig(.5, .45)
def leiste():
    """Firststahl: schmaler Grat mit Nieten"""
    s = I('leiste'); m, h = s.m; D = rausch(s.S, (20, 5), 4, 171); s.C[:] = STAHL*.95; ma = malerei('stahl', s.S, s.mpp, 1.2, 172); s.C *= 1+.55*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.10*D)[..., None]; e = np.minimum(s.X, m-s.X); s.H = D*.0025+sm(.05, .03, e)*.006
    for y in np.arange(.08, h, .16):
        for x in (.045, m-.045): d = np.hypot(s.X-x, s.Y-y); n = np.sqrt(np.clip(1-(d/.018)**2, 0, 1)); s.H += n*.010; s.misch((n > 0)*.4, hexs('98a2ab')); s.misch(np.exp(-((d-.021)/.005)**2)*.6, hexs('23282d'))
    ro = sm(.8, 1.7, rausch(s.S, (16, 5), 5, 173)); s.misch(ro*.6, hexs('674631')); s.M[:] = .6-.45*ro; s.R[:] = .5+.3*ro; return s.fertig(.5, .5, .02)
def eisen():
    s = I('eisen'); D = rausch(s.S, (12, 9), 4, 181); ma = malerei('schlacke-eisen', s.S, s.mpp, 1.3, 182); s.C[:] = hexs('3c3d3e'); s.C *= 1+.6*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.14*D)[..., None]; ro = sm(.6, 1.7, rausch(s.S, (9, 7), 5, 183)); s.misch(ro*.6, hexs('5e3e29')); s.H = D*.003; s.M[:] = .5-.35*ro; s.R[:] = .62+.2*ro; return s.fertig(.6, .7, .02)
def bronze():
    s = I('bronze'); D = rausch(s.S, (12, 6), 4, 185); ma = malerei('stahl', s.S, s.mpp, 1.2, 186); s.C[:] = hexs('735a35'); s.C *= 1+.5*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.12*D)[..., None]; s.misch(sm(.6, 1.8, rausch(s.S, (9, 5), 5, 187))*.55, hexs('3f463c')); s.H = D*.002; s.M[:] = .6; s.R[:] = .5; return s.fertig(.5, .6, .02)
def fenster():
    """Bleiglas in Rauten, dahinter schwaches warmes Licht"""
    s = I('fenster'); m, h = s.m; q = .16; a = (s.X+s.Y) % q; b = (s.X-s.Y+8*q) % q; d = np.minimum(np.minimum(a, q-a), np.minimum(b, q-b)); z = (np.floor((s.X+s.Y)/q)*7+np.floor((s.X-s.Y+8*q)/q)*13).astype(int) % 11; t = np.random.default_rng(191).uniform(.45, 1.1, 11)[z]; g = sm(.010, .016, d); s.C[:] = hexs('8a5a26'); s.C *= (t*(1-.35*s.Y/h))[..., None]; s.C += (hexs('1b1815')-s.C)*(1-g)[..., None]; s.G = g*.34*t; s.H = (1-g)*.012; s.R[:] = .5; return s.fertig(.2, .3)
def glut():
    s = I('glut'); f = rausch(s.S, (12, 12), 4, 195); h_ = sm(-.3, 1.3, f); s.C[:] = hexs('26150d'); s.misch(h_, hexs('d9641a')); s.misch(sm(.9, 1.8, f), hexs('ffc060')); s.G = .10+.75*h_; s.H = f*.02; s.R[:] = 1; return s.fertig(.1, .1)
def tuchgrund(s, seed, falten=1.):
    ma = malerei('wolltuch-grau', s.S, s.mpp, 1.4, seed); f = rausch(s.S, (5, 6), 5, seed); g = rausch(s.S, (14, 16), 4, seed+1); s.C[:] = .60; s.C *= 1+.32*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.06*f+.03*g)[..., None]; s.H = f*.005*falten+g*.0012; s.T[:] = 1; s.R[:] = .95; q = sm(.9, 2., rausch(s.S, (9, 11), 5, seed+2)); s.C *= (1-.20*q)[..., None]
GOLD = hexs('b39a62')
def aufnaht(s, a, farbe=GOLD, hoch=.004):
    a = np.clip(a*1.1-.35*sm(1.1, 2., rausch(s.S, (30, 30), 4, 13)), 0, 1); s.C += (farbe*(.9+.12*rausch(s.S, (60, 60), 3, 14))[..., None]-s.C)*a[..., None]; s.T *= 1-a; s.H += a*hoch
def zeichen(s, cx, cy, hoch, dreh=0):
    """gueltiges Zeichen der Menschen: ein geschlossener, gefalteter Fluegel"""
    q = cv2.imread('/mnt/project-files/footmen/stil/wappen/menschen-fluegel-geschlossen.png', -1).astype(np.float32)/255; w = q[..., 3]; ys, xs = np.where(w > .5); s_ = np.s_[ys.min():ys.max()+1, xs.min():xs.max()+1]; li = cv2.GaussianBlur(sm(.55, .40, q[..., 1])*w, (0, 0), 7)[s_]*1.6; w = w[s_]
    H_ = int(hoch/s.mpp); W_ = int(w.shape[1]*H_/w.shape[0]); w = cv2.resize(w, (W_, H_), interpolation=cv2.INTER_AREA); li = cv2.resize(li, (W_, H_), interpolation=cv2.INTER_AREA); y0 = int(cy/s.mpp-H_/2); x0 = int(cx/s.mpp-W_/2); M = np.zeros(s.S, np.float32); M[y0:y0+H_, x0:x0+W_] = w; s.Z = np.maximum(getattr(s, 'Z', 0), cv2.dilate(M, np.ones((9, 9)))); aufnaht(s, M); D = np.zeros(s.S, np.float32); D[y0:y0+H_, x0:x0+W_] = li; s.misch(np.clip(D, 0, 1)*.8, hexs('3a3226')); s.H -= D*.003
def loecher(s, seed, n, g=(.03, .08)):
    r = np.random.default_rng(seed); m, h = s.m; w = np.zeros(s.S, np.float32)
    for i in range(n): cx, cy, a, b, t = r.uniform(.05, .95)*m, r.uniform(.05, .95)*h, r.uniform(*g), r.uniform(*g)*.45, r.normal(0, .3); X, Y = s.X-cx, s.Y-cy; w = np.maximum(w, sm(1.25, .8, np.hypot((X*np.cos(t)+Y*np.sin(t))/a, (Y*np.cos(t)-X*np.sin(t))/b)))
    w = w*(1-getattr(s, 'Z', 0)); s.misch(w*.85, hexs('14110e')); s.T *= 1-w*.9; s.H -= w*.006
def banner():
    s = I('banner'); m, h = s.m; tuchgrund(s, 111); e = np.minimum(s.X, m-s.X); aufnaht(s, sm(.075, .068, e)*sm(.035, .042, e)); zeichen(s, m/2, h*.40, 1.35); loecher(s, 112, 6, (.02, .045)); return s.fertig(.5, .5, .03)
def segel():
    """Vordach: Goldborte an der Vorderkante (unten), ein grosser Fluegel in der Mitte"""
    s = I('segel'); m, h = s.m; tuchgrund(s, 101); y = h-s.Y; aufnaht(s, sm(.42, .40, y)*sm(.28, .30, y)); aufnaht(s, sm(.215, .20, y)*sm(.15, .165, y)); zeichen(s, m*.25, h*.70, 1.15); zeichen(s, m*.75, h*.70, 1.15)
    for x in np.arange(1.05, m, 1.05): n = np.exp(-((s.X-x)/.010)**2); s.H += n*.005; s.C *= (1-.18*n)[..., None]
    loecher(s, 102, 12, (.02, .06)); return s.fertig(.4, .4, .05)
def wimpel():
    s = I('wimpel'); m, h = s.m; tuchgrund(s, 121); e = np.minimum(s.Y, h-s.Y); aufnaht(s, sm(.065, .058, e)*sm(.025, .032, e)); zeichen(s, .55, h/2, .62); loecher(s, 122, 6, (.02, .04)); return s.fertig(.5, .5, .04)
def dunkel(): s = I('dunkel'); s.C[:] = hexs('14110e'); s.C *= (1+.15*rausch(s.S, (6, 6), 4, 97))[..., None]; s.R[:] = 1.; return s.fertig(.2, .2)
def seil(): s = I('seil'); m, h = s.m; w = np.sin((s.X/m*3+s.Y/h*6)*2*np.pi); s.C[:] = hexs('75603f'); s.C *= (1+.22*w)[..., None]; s.H = w*.006; s.R[:] = .95; return s.fertig(.6, .4)
def rest(): s = I('rest'); ma = malerei('fels', s.S, s.mpp, 2.0, 141).mean(-1, keepdims=True); f = rausch(s.S, (6, 16), 5, 142); s.C[:] = hexs('8f8573'); s.C *= 1+.5*(ma-1); s.H = f*.012; s.R[:] = .95; return s.fertig(.7, .5)
AUFTRAG = [(n, ()) for n in 'mauer feder feder2 deck deck2 banner stein boden erde schindel segel wimpel putz bretter holz leiste eisen bronze fenster glut dunkel seil rest'.split()]
KACHEL = ('mauer', 'schindel'); SAUM = 8        # rundum laufende Inseln: 8 Atlaspunkte Ueberlauf links und rechts, damit an der Naht nichts durchblutet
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
