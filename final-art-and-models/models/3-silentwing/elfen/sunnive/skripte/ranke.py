"""Silberranken als Zeichnung: Höhe und Farbe für Borte, Stirnschild, Kragen. Alles in Metern auf der Fläche."""
import numpy as np, cv2
class Ranke:
    def __init__(s, h, w, mt): s.k = 2 if h*w < 3e6 else 1; s.h, s.w, s.mt = h, w, mt/s.k; s.H = np.zeros((h*s.k, w*s.k), 'f4')
    def _hoch(s, M, r, stark, grat):      # Abstand zum Rand -> Profil (rund oder mit Mittelgrat)
        x, y, b, h = cv2.boundingRect(M)
        if b == 0: return
        D = cv2.distanceTransform(cv2.copyMakeBorder(M[y:y+h, x:x+b], 2, 2, 2, 2, cv2.BORDER_CONSTANT if not s.rand else cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[2:-2, 2:-2]*s.mt; q = np.clip(D/r, 0, 1); q = q**.8 if grat else np.sqrt(1-(1-q)**2); sl = np.s_[y:y+h, x:x+b]; s.H[sl] = np.maximum(s.H[sl], q*stark)
    rand = False; dl, db = 1., 1.      # Stärke der Linien, Größe der Blätter
    def linie(s, P, r, stark=1., spitz=False, rand=False):      # P: (n,2) Texel des Bauteils (x, y); r in Metern (auch Feld)
        P = np.asarray(P, 'f4')*s.k; r = np.asarray(r)*s.dl; M = np.zeros(s.H.shape, 'u1'); r_ = np.broadcast_to(np.asarray(r, 'f4'), len(P))/s.mt
        for i in range(len(P)-1): cv2.line(M, tuple(int(q*16) for q in P[i]), tuple(int(q*16) for q in P[i+1]), 255, max(1, int(round(r_[i]*2))), cv2.LINE_8, 4)
        s.rand = rand; s._hoch(M, float(np.max(r)), stark, False); s.rand = False
    def blatt(s, x, y, w, lang, breit, stark=1.):      # Blatt mit Mittelgrat ab (x, y) in Richtung w (Grad, 0 = rechts, 90 = nach unten)
        lang, breit = lang*s.db, breit*s.db*1.12; t = np.linspace(0, 1, 24); b = breit/2*np.sin(np.pi*t**.75)**.9*(1-.25*t); bieg = .10*lang*np.sin(np.pi*t); L = np.concatenate([np.stack([t*lang, b+bieg], -1), np.stack([t*lang, -b+bieg], -1)[::-1]])/s.mt; a = np.radians(w); L = L@np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])+[x*s.k, y*s.k]; M = np.zeros(s.H.shape, 'u1'); cv2.fillPoly(M, [np.round(L*16).astype('i4')], 255, cv2.LINE_8, 4); s._hoch(M, breit*.42, stark, True)
    def fertig(s): return cv2.resize(cv2.GaussianBlur(s.H, (0, 0), .6*s.k), (s.w, s.h), interpolation=cv2.INTER_AREA)
def weich(P, n=80):
    from scipy.interpolate import PchipInterpolator, CubicSpline; P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(t, P)(np.linspace(0, t[-1], n))
def farbe(H, mt, grund=(.205, .215, .195), silber=(.86, .81, .74), seed=1):
    rg = np.random.default_rng(seed); h, w = H.shape; rausch = lambda l: cv2.resize(rg.normal(size=(max(2, int(h*mt/l)+2), max(2, int(w*mt/l)+2))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC)
    q = np.clip(H/.35, 0, 1); q = q*q*(3-2*q); dunkel = np.clip(cv2.GaussianBlur(H, (0, 0), max(.6, .0022/mt))-H, 0, 1); hell = .62+.42*np.clip(H, 0, 1)+.03*rausch(.006)+.015*rausch(.0015)
    strich = cv2.resize(rg.normal(size=(max(2, int(h*mt/.0011)), max(2, int(w*mt/.02)))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); g = np.asarray(grund(h, w) if callable(grund) else grund, 'f4')*(1+.06*strich)[..., None]*(1+.07*rausch(.007)+.04*rausch(.0015))[..., None]*(1-.75*np.clip(dunkel*2.4, 0, 1))[..., None]; sil = np.array(silber, 'f4')*hell[..., None]; return np.clip(g*(1-q[..., None])+sil*q[..., None], .015, 1), q
def gewebe(h, w, mt, seed=5, farbe=(.100, .118, .098), xy=None):
    """Wolltuch wie gemalt: kurze erhabene Fäden, zu Fischgrät geordnet. Farbe (sRGB) und Höhe 0..1, Maße in Metern auf dem echten Tuch"""
    from scipy.ndimage import map_coordinates
    rg = np.random.default_rng(seed); x, y = np.meshgrid(np.arange(w, dtype='f4')*mt, np.arange(h, dtype='f4')*mt); x, y = (x, y) if xy is None else xy
    def rausch(l, o=1):
        g = rg.normal(size=(int(y.max()/l)+4, int(x.max()/l)+4)).astype('f4'); return map_coordinates(g, [y/l+1, x/l+1], order=o, mode='nearest')
    sp, dick, lang = .0135, .0029, .0080; xw = x+.0040*rausch(.016)+.0013*rausch(.005); yw = y+.0024*rausch(.014)+.0009*rausch(.0045); sp_i = np.floor(xw/sp); ri = np.where(sp_i % 2 == 0, 1., -1.).astype('f4')
    qu, la = (yw*.80-ri*xw*.60)/dick, (yw*ri*.60+xw*.80)/lang; fi = np.floor(qu); zuf = lambda a, b: np.modf(np.abs(np.sin(a*12.9898+b*78.233+seed)*43758.5453))[0]; la = la+zuf(fi, sp_i); li = np.floor(la); a = zuf(fi+li*17, sp_i+3)
    q = np.abs(qu-fi-.5)*2; e = np.abs(la-li-.5)*2; faden = np.clip(1-q**2.2, 0, 1)*np.clip((1-e)/.22, 0, 1)**.7*np.clip(np.abs(((xw/sp) % 1)-1*(((xw/sp) % 1) > .5))/.06, 0, 1); hoch = faden*(.45+.55*a); fl = rausch(.0012)
    c = np.array(farbe, 'f4')*(.74+.10*fl+.10*rausch(.03))[..., None]+hoch[..., None]*np.array([.255, .275, .228], 'f4'); return np.clip(c, .02, 1), np.clip(hoch+.08*fl, 0, 1.2)
