"""Bilder der Nightsworn-Kaserne: ein gemeinsamer Atlas (2048) fuer alle Stufen und die Ruine. Alles als Hoehe in Metern gezeichnet, Farbe darauf.
python3 tex.py [Teile]  -> out/atlas.npz (doppelte Groesse) und out/atlas_*.png"""
import numpy as np, cv2, os, sys
from multiprocessing import Pool
from scipy.interpolate import PchipInterpolator
MAT = '/mnt/project-files/footmen/bilder/v3/material/'
N = 2048; SS = 2
# Insel: x, y, Breite, Hoehe in Atlaspunkten (2048) und die Breite in Metern
INSEL = dict(mauer=(0, 0, 1024, 768, 4.2), stein=(1024, 0, 640, 640, 2.8), werk=(0, 768, 640, 512, 2.8), segel=(1664, 0, 384, 1024, 1.95), banner=(640, 768, 384, 896, 1.6), schiefer=(1024, 640, 640, 440, 3.2), blei=(1024, 1080, 640, 440, 3.2),
             tuer=(1664, 1024, 256, 800, 1.18), eisen=(1920, 1024, 128, 512, .35), leiste=(1920, 1536, 128, 512, .30), fenster=(0, 1280, 256, 600, .66), wachs=(256, 1280, 256, 256, 1.2), flamme=(512, 1280, 128, 256, .2), dunkel=(256, 1536, 256, 128, 2.),
             grab=(256, 1664, 384, 384, 1.75), erde=(640, 1664, 384, 384, 4.), wappen=(1024, 1520, 512, 528, 1.3), grat=(1536, 1520, 128, 304, .5), rost=(1536, 1824, 384, 224, 2.))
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


EISEN = hexs('35373c'); RUSS = hexs('121317'); ROST = hexs('59351f'); FUGE = hexs('0c0d10'); STEIN = hexs('43464f'); WERK = hexs('625f59'); KALK = hexs('7d7f7e'); MOOS = hexs('3d463c')
ROWS = [.44, .40, .47, .38, .43, .41, .45]
def nass(s, seed, stark=.6, kalk=.30):
    """Laeufe von oben: schwarze Naesse und bleicher Kalk"""
    m, h = s.m; a = per(s.S, (2.2*h/2, 26*m/2.8), 4, seed); b = per(s.S, (2.*h/2, 34*m/2.8), 4, seed+1); s.misch(sm(.35, 1.5, a)*stark, RUSS); s.misch(sm(.95, 1.9, b)*kalk, KALK)
def gestein(s, seed, grund, kachel=2.4):
    ma = nahtlos(s, 'fels'); g = ma.mean(-1, keepdims=True); s.C[:] = grund; s.C *= 1+.62*(g-1); s.C *= (1+.10*per(s.S, (5, 6), 4, seed+1))[..., None]
def mauer():
    """behauene schwarze Quader, bestossen und gerissen, tiefe Fugen"""
    s = I('mauer'); r = np.random.default_rng(1303); m, h = s.m; R = np.array(ROWS)*h/sum(ROWS); s.X += .016*per(s.S, (7, 8), 3, 71); s.Y += .016*per(s.S, (7, 8), 3, 72); D, K, Hs = steine(s, R, (.42, .95), r, rund=.05, hub=.018)
    gestein(s, 305, STEIN); t = np.random.default_rng(8).normal(0, 1, K.max()+2); s.C *= (1+.17*t[K])[..., None]; fl = per(s.S, (11, 14), 5, 321); fe = per(s.S, (80, 100), 3, 322); stufe = cv2.GaussianBlur(np.floor(per(s.S, (8, 11), 3, 323)*1.8)/1.8, (0, 0), 3.); f = sm(.004, .018, D); ri = risse(s, 324, 40, (.25, .9), .008)
    s.H = .034*np.sqrt(np.clip(D/.04, 0, 1))+Hs*f+fl*.004+stufe*.007*f+fe*.0011-ri*1.8; s.misch(sm(.7, 1.7, stufe+.4*fl)*.26, KALK); s.misch(sm(.002, .006, ri)*.7, FUGE); s.misch(np.exp(-((D-.026)/.012)**2)*.30, hexs('8b8c8c')); s.misch((1-sm(.002, .022, D))*.92, FUGE); nass(s, 330); s.misch(sm(.9, 1.9, per(s.S, (9, 11), 5, 334))*.35, MOOS); s.R[:] = .86; return s.fertig(.65, .55)
def quaderflaeche(name, seed, grund, kalk, hell):
    """Oberflaeche einzelner Steine: Meisselspuren, Ausbrueche, Risse, Naesse"""
    s = I(name); gestein(s, seed, grund); m, h = s.m; fl = rausch(s.S, (9*h/2.2, 9*m/2.8), 4, seed+2); stufe = cv2.GaussianBlur(np.floor(rausch(s.S, (9*h/2.2, 10*m/2.8), 4, seed+3)*2.)/2., (0, 0), 2.5); fe = rausch(s.S, (120, 140), 3, seed+4); ri = risse(s, seed+5, 46, (.2, .7), .008); mei = np.sin((s.X*.8+s.Y+.05*fl)*58)*sm(.2, 1.2, rausch(s.S, (6, 7), 3, seed+6)); loch = sm(1.35, 1.9, rausch(s.S, (34, 40), 3, seed+7))
    s.H = fl*.005+stufe*.010+mei*.0016-ri*1.8+fe*.0009-loch*.006; s.misch(sm(.6, 1.6, stufe+.4*fl)*.38, hell); s.misch(loch*.32, FUGE); s.misch(sm(.002, .006, ri)*.75, FUGE); s.misch(sm(.2, 1.6, rausch(s.S, (6, 7), 5, seed+8))*.55, hexs('22242a')); nass(s, seed+9, .45, kalk); s.misch(sm(.9, 1.9, rausch(s.S, (9, 9), 5, seed+12))*.32, MOOS); s.R[:] = .85; return s.fertig(.55, .55)
def stein(): return quaderflaeche('stein', 340, STEIN, .20, hexs('6f7278'))
def werk(): return quaderflaeche('werk', 380, WERK, .30, hexs('89867d'))
def eisengrund(s, seed, rost=.55, farbe=EISEN):
    """Eisen aus dem Schmelzofen: blasig, gehaemmert, Schlackeadern, Rost in den Senken, blanke Kanten"""
    D = rausch(s.S, (7*s.m[1]/1.8+2, 7*s.m[0]/1.8+2), 5, seed); q = 1/.05; B = rausch(s.S, (s.m[1]*q, s.m[0]*q), 3, seed+1); fe = rausch(s.S, (s.m[1]*70, s.m[0]*70), 2, seed+2); ma = malerei('schlacke-eisen', s.S, s.mpp, 1.5, seed+3); s.C[:] = farbe; s.C *= 1+.42*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.10*D+.03*B)[..., None]
    na = sm(1.0, 1.7, B+.5*D); s.H = D*.0045+B*.0012+fe*.0004-na*.003; s.misch(na*.40, RUSS); ro = sm(.35, 1.6, rausch(s.S, (6*s.m[1]/1.8+2, 6*s.m[0]/1.8+2), 5, seed+4)); s.misch(ro*rost, ROST); s.misch(sm(1.1, 1.9, rausch(s.S, (12*s.m[1]/1.8+2, 12*s.m[0]/1.8+2), 4, seed+5))*rost*.8, hexs('8c5630')); s.misch(sm(.8, 1.7, D)*.30, hexs('817f7e')); s.M[:] = .50-.35*ro; s.R[:] = .60+.25*ro+.03*B; return D
def nieten(s, P, R=.036, aus=.024):
    for x, y in P:
        d = np.hypot(s.X-x, s.Y-y); n = np.sqrt(np.clip(1-(d/R)**2, 0, 1)); s.H += n*aus; s.misch((n > .55)*.35, hexs('8f8c89')); s.misch(np.exp(-((d-R*1.12)/(R*.25))**2)*.75, RUSS)
        s.misch(np.exp(-((s.X-x)/(R*.7))**2)*sm(0, .02, s.Y-y)*sm(.30, .03, s.Y-y)*.40, hexs('5b331d'))          # Rostfahne
SPALTEN, ZEILEN = 8, 3
def zellen(s): b, h = s.m[0]/SPALTEN, s.m[1]/ZEILEN; i, j = np.floor(s.X/b).astype(int), np.floor(s.Y/h).astype(int); return s.X-(i+.5)*b, s.Y-(j+.5)*h, np.clip(j, 0, ZEILEN-1)*SPALTEN+np.clip(i, 0, SPALTEN-1), b, h
def schiefer():
    """24 Schieferplatten mit abgesplitterten Kanten"""
    s = I('schiefer'); x, y, k, b, h = zellen(s); gestein(s, 420, hexs('33373f')); r = np.random.default_rng(421); s.C *= (1+.20*r.normal(0, 1, 24)[k])[..., None]; f = rausch(s.S, (10, 14), 4, 422); lage = np.floor((y*r.normal(0, 3, 24)[k]+x*r.normal(0, 5, 24)[k]+.55*f+r.uniform(0, 1, 24)[k])*2.6)/2.6; lage = cv2.GaussianBlur(lage.astype(np.float32), (0, 0), 1.6); a = .5*b-.012; o = np.interp(y, [h*.24, h*.5], [a, a*.55]); e = np.minimum(np.minimum(o-np.abs(x), h/2-.012-y), .2)+.010*f; fe = rausch(s.S, (90, 130), 3, 424)
    s.H = lage*.008+f*.002+fe*.0008+.010*sm(0, .03, e); s.misch(sm(.045, .004, e)*.42, hexs('7b8088')); s.misch(sm(.02, -.01, e)*.6, FUGE); s.misch(sm(-.05, -.30, y)*.60, RUSS); nass(s, 425, .4, .25); s.misch(sm(.7, 1.8, rausch(s.S, (7, 9), 5, 427))*.40, MOOS); s.R[:] = .66; return s.fertig(.55, .6, .02)
def blei():
    """24 angelaufene Bleiplatten: Falz, Beulen, Naegel, Schlieren"""
    s = I('blei'); x, y, k, b, h = zellen(s); r = np.random.default_rng(441); eisengrund(s, 440, .16, hexs('454a53')); s.C *= (1+.15*r.normal(0, 1, 24)[k])[..., None]; f = rausch(s.S, (12, 16), 4, 442); a = .5*b-.010; o = np.interp(y, [h*.24, h*.5], [a, a*.55]); e = np.minimum(o-np.abs(x), h/2-.012-y)+.006*f; s.H += f*.006+.016*sm(.052, .036, e)*sm(-.004, .012, e)+.018*np.clip(1-np.abs(x)/.17, 0, 1); s.misch(sm(.05, .03, e)*.35, hexs('868b93')); s.misch(np.exp(-((e-.062)/.012)**2)*.6, RUSS); s.misch(sm(.0, -.012, e)*.7, FUGE)
    for j in range(24): cx, cy = (j % SPALTEN+.5)*b, (j//SPALTEN+.5)*h; nieten(s, [(cx+q*.105, cy+.30) for q in (-1, 1)]+[(cx+q*.150, cy+.08) for q in (-1, 1)], .018, .012)
    s.misch(sm(-.05, -.30, y)*.55, RUSS); nass(s, 445, .55, .26); s.M[:] *= .8; return s.fertig(.55, .6, .02)
def grat(): s = I('grat'); eisengrund(s, 460, .25, hexs('4a4e56')); e = np.minimum(s.X, s.m[0]-s.X); s.H += sm(.06, .04, e)*.006; s.misch(np.exp(-((e-.07)/.01)**2)*.6, RUSS); return s.fertig(.55, .6, .02)
def rost(): s = I('rost'); eisengrund(s, 470, .8, hexs('3b3a3b')); return s.fertig(.55, .6, .02)
def tuer():
    """halber Sargdeckel: schwarze Eiche mit breiten rostigen Baendern"""
    s = I('tuer'); m, h = s.m; r = np.random.default_rng(597); x = np.r_[0, np.cumsum(r.uniform(.7, 1.3, 4))]; x = x/x[-1]*m; f = rausch(s.S, (5, 50), 4, 598); ma = malerei('holz', s.S, s.mpp, 1.5, 599, True); s.C[:] = hexs('2c2927'); s.C *= 1+.7*(ma.mean(-1, keepdims=True)-1); s.C *= (1+.18*f)[..., None]; s.H = f*.004; sp = np.zeros(s.S, np.float32)
    for i in range(4): q = (s.X >= x[i]) & (s.X < x[i+1]); s.C[q] *= r.uniform(.75, 1.2); s.H[q] += r.uniform(-.01, .01); sp = np.maximum(sp, np.exp(-((s.X-x[i])/.012)**2))
    s.H -= sp*.02; s.misch(sp*.9, hexs('060606')); E = I('tuer'); eisengrund(E, 600, .8); w = np.zeros(s.S, np.float32); Y = (.35, 1.05, 1.95, 2.95, 3.45)
    for y in Y: w = np.maximum(w, sm(.095, .085, np.abs(s.Y-y+.012*np.sin(s.X*6+y))))
    w = np.maximum(w, sm(.075, .065, np.minimum(s.X, m-s.X)))
    for k in 'CHMR': a, b = getattr(s, k), getattr(E, k); setattr(s, k, a*(1-(w[..., None] if a.ndim == 3 else w))+(b+(.028 if k == 'H' else 0))*(w[..., None] if a.ndim == 3 else w))
    nieten(s, [(a, y) for y in Y for a in np.linspace(.12, m-.12, 4)]+[(a, y) for a in (.04, m-.04) for y in np.arange(.15, h, .30)], .034, .024); nass(s, 605, .4, .1); return s.fertig(.6, .5)
def leiste():
    s = I('leiste'); m, h = s.m; eisengrund(s, 560, .7); e = np.minimum(s.X, m-s.X); s.H += sm(.05, .03, e)*.005; nieten(s, [(m/2+.004*(-1)**i, y) for i, y in enumerate(np.arange(.14, h, .27))], .038, .022); return s.fertig(.55, .6, .02)
def eisen(): s = I('eisen'); eisengrund(s, 580, .65); return s.fertig(.6, .7, .02)
def sargweite(y, w, h, top=.62, bot=.55, sh=.30): return np.interp(y, [-h/2, h/2-h*sh, h/2], [w/2*bot, w/2, w/2*top])
def fenster():
    """Bleiglas mit Kerzenlicht dahinter: in der Mitte hell, zum Rand dunkel, Scheiben ungleich truebe, einige zerbrochen"""
    s = I('fenster'); m, h = s.m; x, y = s.X-m/2, h/2-s.Y; o = sargweite(y, .66, 1.55)-np.abs(x); u, v = (x*1.15+y*.62)/.150, (x*1.15-y*.62)/.150; du, dv = np.abs(u-np.round(u)), np.abs(v-np.round(v)); iu, iv = np.floor(u+.5).astype(int)+30, np.floor(v+.5).astype(int)+30; gl = np.minimum(.5-du, .5-dv)*.150*.8; K = (iu*71+iv*137) % 997; r = np.random.default_rng(611); t = r.uniform(.35, 1.15, 997)[K]; kap = r.random(997)[K] < .13
    st = np.maximum.reduce([sm(.030, .022, np.abs(x)), sm(.026, .018, np.abs(y-.28)), sm(.026, .018, np.abs(y+.30)), sm(.052, .044, o)]); bl = np.maximum(sm(.013, .008, gl), st); li = np.exp(-(x/.20)**2-((y+.05)/.52)**2); sch = .5+.5*rausch(s.S, (12, 6), 4, 612); g = np.clip(li*t*(.75+.35*sch), 0, 1)*(1-kap)*(1-bl); s.C[:] = hexs('241a10'); s.misch(g, hexs('d08a3a')); s.misch(kap*(1-bl), hexs('050506')); s.misch(bl, hexs('2b2c30')); s.H = bl*.010+st*.022; s.G = np.where(bl > .5, 0, .10+.62*g); s.G[kap & (bl < .5)] = 0; s.R[:] = .5; return s.fertig(.35, .4, .02)
def wachs():
    s = I('wachs'); f = rausch(s.S, (1, 5), 3, 621); g = rausch(s.S, (9, 9), 4, 622); s.C[:] = hexs('a39a80'); s.C *= (1+.05*f+.03*g)[..., None]; s.misch(sm(.2, 2.2, rausch(s.S, (2, 4), 5, 623))*.6, hexs('655c48')); s.misch(sm(1.4, 2.6, f)*.25, hexs('2a2622')); s.H = f*.006+g*.001; s.R[:] = .55; return s.fertig(.5, .35)
def flamme(): s = I('flamme'); t = 1-s.Y/s.m[1]; s.C[:] = hexs('ffb050'); s.G = .55+.45*np.sin(np.clip(t, 0, 1)*np.pi)**.7; s.R[:] = 1; return s
def krone2(x, y, s):
    """Zeichen: Reif mit drei hohen Lanzetten, eine abgebrochen"""
    x = x/s; y = y/s; d = np.maximum(np.abs(x)-.95, np.abs(y+.55)-.17)
    for c, h, w in ((-.66, .55, .20), (0., 1.0, .24), (.66, .12, .20)): t = np.interp(y, [-.40, h*.35-.1, h], [w*.55, w, 0.]); d = np.minimum(d, np.maximum(np.abs(x-c)-t, np.maximum(-.42-y, y-h)))
    return np.maximum(d, .03-np.abs(y+.55))*s
def grab():
    """Grabplatte: Sargform mit Rand und Krone"""
    s = quaderflaeche('grab', 640, hexs('3f424a'), .2, hexs('74777c')); x, y = s.X-s.m[0]/2, s.m[1]/2-s.Y; o = sargweite(y, .72*1.18, 1.5*1.18, .62, .72, .24)-np.abs(x); r_ = np.exp(-((o-.09)/.014)**2); s.C *= (1-.65*r_)[..., None]; s.H -= r_*.014; k = sm(.012, -.004, krone2(x, y-.35, .20)); s.H += k*.02; s.C *= (1+.35*k-.5*sm(.03, .008, np.abs(krone2(x, y-.35, .20)))*(1-k))[..., None]; return s
def wappen():
    s = I('wappen'); m, h = s.m; eisengrund(s, 660, .55, hexs('2f3137')); x, y = s.X-m/2, h/2-s.Y; o = sargweite(y, 1.20, 1.30, .62, .52, .32)-np.abs(x); o = np.minimum(o, h/2-np.abs(y)); s.H += sm(.10, .085, o)*.022; s.misch(np.exp(-((o-.115)/.014)**2)*.7, RUSS); d = krone2(x, y-.05, .36); k = sm(.008, -.004, d); s.H += k*.035; s.misch(k*.55, hexs('8d8a80')); s.misch(np.exp(-((d-.014)/.012)**2)*.8, RUSS); nieten(s, [(m/2+q*a, h/2-b) for q in (-1, 1) for a, b in ((.29, .56), (.50, .26), (.42, -.2), (.31, -.56))], .030, .02); return s.fertig(.55, .6, .025)
def erde(): s = I('erde'); f = per(s.S, (7, 9), 5, 351); st = sm(1.0, 1.6, per(s.S, (40, 46), 3, 353)); mb = malerei('ocker-erde', s.S, s.mpp, 3., 354); s.C[:] = hexs('37342f'); s.C *= (1+.14*f)[..., None]; s.C *= 1+.5*(mb.mean(-1, keepdims=True)-1); s.misch(st*.7, hexs('5b5c5e')); s.misch(sm(.3, 1.3, per(s.S, (9, 10), 5, 355))*.6, hexs('1b1a19')); s.H = f*.014+st*.022; s.R[:] = .97; return s.fertig(.45, .4)
def dunkel(): s = I('dunkel'); s.C[:] = hexs('0b0c0f'); s.C *= (1+.25*rausch(s.S, (6, 12), 4, 97))[..., None]; s.R[:] = 1.; return s.fertig(.2, .2)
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
    d = d+.016*wob; w = sm(.006, -.006, d); rand = sm(.075, 0, d)*(1-w); s.misch(rand*.80, hexs('0e0d10')); s.T *= 1-.75*rand; s.H += np.exp(-((d-.012)/.010)**2)*.008; ei = hexs('101116')*(1+.25*rausch(s.S, (16, 16), 4, seed+2))[..., None]; s.C += (ei-s.C)*w[..., None]; s.T *= 1-w; s.H -= w*.03
    fad = w*sm(.86, .97, np.sin(s.X*150+2*wob))*sm(-.05, -.0, d); s.misch(fad*.8, hexs('26242a'))
def flicken(s, seed, n, g):
    r = np.random.default_rng(seed); m, h = s.m
    for i in range(n):
        cx, cy, a, b, t = r.uniform(.12, .88)*m, r.uniform(.1, .6)*h, r.uniform(*g), r.uniform(*g), r.normal(0, .25); X, Y = s.X-cx, s.Y-cy; X, Y = X*np.cos(t)+Y*np.sin(t), Y*np.cos(t)-X*np.sin(t); e = np.minimum(a-np.abs(X), b-np.abs(Y))+.010*np.sin(X*31+i)+.010*np.sin(Y*27); w = sm(-.004, .004, e); s.C *= (1-w*r.uniform(.25, .45))[..., None]; s.H += w*.008; q = np.where(a-np.abs(X) < b-np.abs(Y), Y, X); st = np.exp(-(e/.022)**2)*sm(.35, .75, np.sin(q*70)); s.misch(st*.8, hexs('6d5c48')); s.T *= 1-.8*st; s.H += st*.006
FADEN = hexs('8e8c86'); DUNKELTUCH = hexs('0f0f13')
def saum(s, a, breit=.035):
    e = np.minimum(s.X, s.m[0]-s.X); w = sm(breit, breit*.7, np.abs(e-a))*sm(-1.2, .3, rausch(s.S, (30, 8), 3, 88)); s.misch(w*.62, FADEN); s.T *= 1-.7*w; s.H += w*.004
def zeichen(s, cx, cy, g, seed):
    d = krone2(s.X-cx, cy-s.Y, g)+.004*rausch(s.S, (40, 40), 3, seed); w = sm(.006, -.004, d)*(.55+.45*sm(-1., .4, rausch(s.S, (24, 20), 4, seed+1))); s.misch(w*.75, FADEN); s.T *= 1-.85*w; s.H += w*.006; s.misch(np.exp(-((d-.012)/.010)**2)*.5, DUNKELTUCH)
def schwer(s, seed, unten):
    """nass und schwer: zum Saum hin dunkel und schmutzig, bleiche Kalkraender"""
    m, h = s.m; q = s.Y/h+.07*rausch(s.S, (5, 9), 5, seed); s.C *= (1-.42*sm(unten-.45, unten, q))[..., None]; w = sm(unten-.12, unten+.12, q); s.misch(w*.85, hexs('17151a')); s.T *= 1-.75*w; s.misch(np.exp(-((q-unten+.14)/.012)**2)*.25, FADEN)
def segel(): s = I('segel'); m, h = s.m; tuchgrund(s, 701, 1.2); saum(s, .13); zeichen(s, m/2, h*.47, .36, 705); schwer(s, 703, .80); fetzen(s, 702, 7, (.07, .22)); s.C *= .74; return s.fertig(.55, .45, .05)
def banner(): s = I('banner'); m, h = s.m; tuchgrund(s, 711, 1.2); saum(s, .12); zeichen(s, m/2, h*.36, .34, 715); schwer(s, 713, .86); fetzen(s, 712, 5, (.05, .16)); s.C *= .74; return s.fertig(.55, .45, .04)
AUFTRAG = [(n, ()) for n in INSEL]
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
