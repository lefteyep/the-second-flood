"""Bilder der Abendhof-Halle: ein gemeinsamer Atlas (2048) fuer alle Stufen und die Ruine. Alles als Hoehe in Metern gezeichnet, Farbe darauf.
python3 tex.py  -> out/atlas.npz (doppelte Groesse) und out/atlas_*.png"""
import numpy as np, cv2, os, sys
from multiprocessing import Pool
from scipy.interpolate import PchipInterpolator
MAT = '/mnt/project-files/footmen/bilder/v3/material/'
N = 2048; SS = 2
# Insel: x, y, Breite, Hoehe in Atlaspunkten (2048) und die Breite in Metern
INSEL = dict(blattA=(0, 0, 704, 640, 2.9), blattB=(704, 0, 704, 640, 4.4), blattC=(1408, 0, 640, 640, 5.0),
             rinde=(0, 640, 256, 1408, .72), wand=(256, 640, 320, 1408, 1.12), banner=(576, 640, 224, 1088, .62), tor=(800, 640, 384, 1088, 1.34),
             dach=(1184, 640, 512, 608, 2.1), turm=(1696, 640, 192, 768, .24), silber=(1888, 640, 160, 768, .5), stein=(1184, 1408, 864, 640, 4.0), feld=(576, 1728, 448, 320, 2.5), spitz=(1024, 1728, 160, 320, .4), kappe=(1184, 1248, 512, 160, 2.0))
INSEL['licht'] = (396, 1300, 40, 84, .3)      # ein Stueck helles Fensterglas, fuer Lampen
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
# ---------- Zweige als runde Leisten ----------
def ast(r, p, a, L, w, tief, aus, bieg=0., n=14, seiten=(1, -1), dichte=.17, wmin=.12, oeff=.62):
    """waechst von p in Richtung a (0 = nach oben, + = nach rechts), sammelt Linien (Punkte, Breite Anfang, Breite Ende)"""
    P = [np.array(p, float)]; W = [a]; d = L/n
    for i in range(n): a += bieg/n+r.normal(0, .035); P.append(P[-1]+d*np.array([np.sin(a), -np.cos(a)])); W.append(a)
    P = np.array(P); aus.append((P, w, w*wmin))
    if tief <= 0: return
    m = max(2, int(round(L/dichte))) ; s = r.choice(seiten)
    for k in range(m):
        t = .22+.70*(k+r.uniform(.2, .8))/m; i = int(t*n); s = -s
        ast(r, P[i], W[i]+s*r.uniform(oeff*.8, oeff*1.25), L*r.uniform(.30, .46)*(1.15-t*.5), w*(1-(1-wmin)*t)*.62, tief-1, aus, -s*r.uniform(.2, .8), 8, dichte=dichte*.62)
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
def blattlaub(P, w, r, aus, k=9, gr=.10, winkel=.55):
    """schmale Weidenblaetter paarweise am Zweig, als kurze Leisten"""
    d = np.gradient(P, axis=0); 
    for i in np.linspace(1, len(P)-1, k).astype(int):
        a = np.arctan2(d[i][0], -d[i][1])
        for s in (-1, 1): 
            if r.random() < .9: b = a+s*winkel*r.uniform(.8, 1.2); L = gr*r.uniform(.8, 1.15); q = P[i]+np.outer(np.linspace(0, L, 5), [np.sin(b), -np.cos(b)]); q = P[i]+np.outer(np.linspace(0, L, 13), [np.sin(b), -np.cos(b)])+np.outer(np.sin(np.linspace(0, 3.1, 13))*L*.05*s, [np.cos(b), np.sin(b)]); e = np.sin(np.linspace(0, 1, 13)**.8*np.pi)**.8*w*1.75+w*.22; aus += [(q[j:j+2], e[j], e[j+1]) for j in range(12)]
# ---------- Blattform, gemeinsam mit der Geometrie ----------
_w = PchipInterpolator([0, .10, .28, .48, .66, .80, .90, .955, .985, 1], [.30, .55, .84, .985, 1., .87, .58, .29, .10, 0.])
from scipy.interpolate import PchipInterpolator
_halb = PchipInterpolator([0, .1, .25, .42, .58, .71, .80, .87, .92, .96, 1.], [.40, .62, .84, .97, 1., .955, .84, .64, .36, .14, 0.]); halb = lambda v: np.interp(np.clip(v, 0, 1), _HX, _HY).astype(np.float32); _HX = np.linspace(0, 1, 801); _HY = _halb(_HX)      # Blattform mit geschwungener Spitze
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
SILB = hexs('a9a6a8'); SILBD = hexs('8a878a'); HOLZ = hexs('b8a592'); HOLZH = hexs('d2c3b0'); STEIN = hexs('a89c91')
def blatt(name, L, W, seed, paare):
    s = I(name); r = np.random.default_rng(seed); m, h = s.m; cx = m/2; y0 = .06; Lm = h-.12; Wm = m/2-.07      # Blatt fuellt die Insel, Spitze unten
    v = (s.Y-y0)/Lm; u = np.abs(s.X-cx)/Wm; w = halb(v); rand = (w-u)*Wm; innen = sm(0, .05, rand)
    L_ = []; top = np.array([cx, y0+Lm]); k = Lm/2.6
    P = np.stack([cx+np.sin(np.linspace(0, 1, 26)*2.4+seed)*.035*k*np.linspace(0, 1, 26), y0+Lm*(1-np.linspace(0, .97, 26))], 1); L_.append((P, .056*k, .018*k))
    for i in range(paare):                  # Adern wie ein Baum, der aus der Spitze nach oben waechst
        for q in (-1, 1):
            T = .02+.66*max(0, (i+(.38 if q > 0 else 0)+r.uniform(-.1, .1))/paare)**.95; T = max(.02, T); a0 = q*r.uniform(.86, 1.05); bi = -q*r.uniform(.75, 1.15); b = Wm*float(halb(1-min(.95, T+.30))); ln = min(b*1.32, Lm*(1-T)*.98)*r.uniform(.94, 1.12); ast(r, P[min(25, int(T*25))], a0, ln, .046*k*(1-.45*T), 2, L_, bi, 22, dichte=.40*k, oeff=.62, wmin=.22)
    ad = leisten(s.S, L_, s.mpp, .95); ad *= sm(.03, .13, rand)
    woelb = (rausch(s.S, (5, 6), 4, seed+1)*.0045+rausch(s.S, (30, 34), 3, seed+2)*.0011)          # getriebenes Blech
    leiste = np.exp(-((rand-.05)/.022)**2)*.016; s.H = ad+woelb+leiste
    ma = malerei('stahl', s.S, s.mpp, 2.6, seed); mb = malerei('fels', s.S, s.mpp, 3.4, seed+1)
    s.C[:] = hexs('90887c'); s.C *= (1+.55*(ma-1))*(1+.38*(mb-1)); s.C *= (1+.10*rausch(s.S, (3, 3), 3, seed+7))[..., None]
    s.C *= (.86+.20*sm(.0, 1., v))[..., None]                                                         # oben dunkler: dort liegt das naechste Blatt darauf
    a = sm(.0008, .006, ad); s.misch(a*.34, hexs('958d84')); s.misch(np.exp(-((rand-.05)/.03)**2)*.5, hexs('a3988b')); 
    pat = sm(.75, 1.7, rausch(s.S, (7, 9), 5, seed+9))*(1-a); s.misch(pat*.42, hexs('66625c')); s.misch(sm(.9, 1.9, rausch(s.S, (9, 7), 5, seed+12))*(1-a)*.35, hexs('6e6d66'))
    s.M = .34*(1-.55*a)*(1-.5*pat); s.R = np.clip(.64+.10*rausch(s.S, (12, 12), 3, seed+3)*.5+.18*pat+.1*a, .4, .9); return s.fertig(.75, .5)
def rinde():
    """Strang aus heller Weide: Laengsfasern, die sich leicht drehen; links und rechts nahtlos"""
    s = I('rinde'); S = s.S; U = s.X/s.m[0]; V = s.Y; f = np.zeros(S, np.float32)
    for k, (n, a) in enumerate(((2, .7), (5, 1.), (12, .40), (25, .22))):
        ph = np.cumsum(cv2.resize(np.random.default_rng(k).normal(0, 1, (40, 1)).astype(np.float32), (1, S[0]), interpolation=cv2.INTER_CUBIC), 0)*s.mpp*2.2; w = np.sin(2*np.pi*(n*U+ph*.35)+.7*np.sin(2*np.pi*U+V*(.7+k*.3)+k)+.25*np.sin(V*2.1+k*2)); f += a*(1-np.abs(w))**1.6
    f /= 1.9; fr = np.concatenate([rausch(S, (60, 8), 3, 3)]*1, 1); fr = fr*sm(0, .1, U)*sm(1, .9, U); s.H = f*.006+fr*.0010
    ma = malerei('holz', S, s.mpp, 1.8, 4); ma = ma*sm(0, .12, U)[..., None]*sm(1, .88, U)[..., None]+1-(sm(0, .12, U)*sm(1, .88, U))[..., None]
    s.C[:] = HOLZ*1.12; s.C *= (1+.32*(ma-1)); t = np.clip((f-.45)*1.5, -1, 1); s.C *= (1+.06*t)[..., None]; s.misch(sm(.72, 1.25, f)*.26, HOLZH); s.misch(sm(.33, .08, f)*.24, hexs('7d7063')); s.R[:] = .78; return s.fertig(.26, .25)
def bogen(x, g, sp, ap):
    """Hoehe eines Spitzbogens ueber x: halbe Breite g, Kaempfer sp, Scheitel ap"""
    q = np.clip(np.abs(x)/g, 0, 1); return sp+(ap-sp)*np.sqrt(np.clip(1-q**1.75, 0, 1))*(1-.12*q)
def wand():
    """ein Joch, 1.12 m breit, 4.93 m hoch: Sockelfeld, hohes Fenster mit Masswerk, darueber Rankenfeld"""
    s = I('wand'); S = s.S; r = np.random.default_rng(5); m, h = s.m; x = s.X-m/2; y = h-s.Y     # y vom Boden
    ma = malerei('fels', S, s.mpp, 2.6, 5); s.C[:] = STEIN*.93; s.C *= 1+.55*(ma-1); s.C *= (1+.07*rausch(S, (9, 3), 3, 6))[..., None]; s.H += rausch(S, (40, 10), 4, 6)*.0012
    fug = np.zeros(S, np.float32)
    for k, yy in enumerate(np.arange(.98, h, .47)): fug = np.maximum(fug, np.exp(-((y-yy)/.006)**2))
    s.H -= fug*.006
    gb, sp, ap, yb = .365, 2.52, 3.42, 1.00; ob = bogen(x, gb, sp, ap); d = np.minimum(np.minimum(gb-np.abs(x), y-yb), (ob-y)*.62)      # innen > 0
    rahm = np.exp(-((d+.045)/.026)**2)*.050+np.exp(-((d+.100)/.016)**2)*.026; s.H += rahm; loch = sm(-.010, .010, d); s.H = s.H*(1-loch)-.060*loch
    glas = []; blei = []; X = lambda a, b: (m/2+a, h-b)                                                     # Masswerk aus Stein, darin Bleiruten
    def bg(c, g, a, b, w0, w1, von=-1., bis=1.): q = np.linspace(von, bis, 30); xx = np.sin(q*np.pi/2)*g; glas.append((np.stack([m/2+c+xx, h-bogen(xx, g, a, b)], 1), w0, w1))
    def b2(p, q, c, n=14): t = np.linspace(0, 1, n)[:, None]; p, q, c = map(np.array, (p, q, c)); return (1-t)**2*p+2*t*(1-t)*c+t*t*q
    glas.append((np.array([X(0, yb), X(0, 2.46)]), .056, .050)); g2 = gb/2; bg(0, gb-.012, sp, ap-.02, .040, .040)
    for q in (-1, 1):
        c = q*g2; bg(c, g2-.004, 2.40, 2.80, .044, .044)                                                      # Lanzette
        for k in (-1, 1): glas.append((b2(X(c+k*(g2-.01), 2.44), X(c, 2.60), X(c+k*.035, 2.40)), .026, .016))                    # Nasen: der Bogen wird dreiteilig
        glas += [(b2(X(0, 2.46), X(q*.235, 3.02), X(q*.02, 2.86)), .036, .028), (b2(X(q*.182, 2.78), X(0, 3.34), X(q*.17, 3.10)), .032, .026), (b2(X(q*.182, 2.80), X(q*.30, 2.86), X(q*.25, 2.92)), .024, .018), (b2(X(0, 3.02), X(q*.085, 3.20), X(q*.075, 3.06)), .022, .016), (b2(X(0, 2.72), X(q*.10, 2.86), X(q*.09, 2.74)), .020, .014)]
        for yy in np.arange(1.24, 2.40, .235): blei.append((np.array([X(c-g2, yy), X(c+g2, yy)]), .013, .013))
        for k in (-.5, .5): blei.append((np.array([X(c+k*g2, yb), X(c+k*g2, 2.55)]), .010, .010))
        blei += [(b2(X(c-g2, 1.0), X(c+g2, 1.235), X(c, 1.12)), .010, .010), (b2(X(c+g2, 1.0), X(c-g2, 1.235), X(c, 1.12)), .010, .010)]
    mw = leisten(S, glas, s.mpp, 1.3)*loch; bl = leisten(S, blei, s.mpp, .8)*loch; s.H += np.maximum(mw*1.2, bl); g = sm(.001, .006, mw); gb_ = sm(.0006, .003, bl)*(1-g); schein = loch*(1-g)*(1-.72*gb_)
    mitte = np.clip(1-(np.abs(np.abs(x)-g2)/(g2+.02))**2, 0, 1); mitte = np.where(y > 2.75, np.maximum(mitte, .62), mitte); hoehe = np.exp(-((y-2.30)/.95)**2); flack = 1+.16*rausch(S, (13, 5), 4, 8)       # Kerzenlicht: hell in der Mitte jeder Lanzette, dunkel am Stein
    rnd = sm(0, .05, d); licht = np.clip((.14+.86*mitte**1.2*(.30+.70*hoehe))*flack*(.45+.55*rnd), .05, 1.05); s.misch(loch, HOLZH*.92); s.misch(gb_, hexs('5a4a38')); warm = hexs('9a5216')*(1-licht[..., None])+hexs('f3cf8c')*licht[..., None]
    s.C = s.C*(1-schein[..., None])+warm*np.clip(.38+.52*licht, .3, 1)[..., None]*schein[..., None]; s.G = schein*np.clip(licht**1.15*.85, 0, 1)
    # Sockelfeld mit Raute und Ranke, oben Ranken im Zwickel
    L = []; q = .30
    for a, b in (((-q, .50), (0, .78)), ((0, .78), (q, .50)), ((q, .50), (0, .22)), ((0, .22), (-q, .50))): L.append((np.array([X(*a), X(*b)]), .035, .035))
    for a in np.arange(6)*np.pi/3+.5: L.append((np.array([X(0, .5), X(np.cos(a)*.10, .5+np.sin(a)*.12)]), .02, .05)) if 0 else None
    P = np.stack([m/2+np.sin(np.linspace(0, 5, 14))*.02, h-np.linspace(.30, .72, 14)], 1); L.append((P, .018, .012)); blattlaub(P, .02, r, L, 4, .09)
    L.append((np.array([X(-.47, .14), X(.47, .14)]), .05, .05)); L.append((np.array([X(-.47, .90), X(.47, .90)]), .06, .06))
    for qq in (-1, 1): L += [(b2(X(qq*.53, 2.55), X(-qq*.12, 4.25), X(qq*.50, 3.55), 20), .060, .040), (b2(X(-qq*.12, 4.25), X(-qq*.50, 4.80), X(-qq*.36, 4.52)), .040, .034), (b2(X(qq*.47, 3.10), X(qq*.38, 4.80), X(qq*.40, 3.9)), .040, .030), (b2(X(qq*.41, 3.60), X(qq*.10, 4.80), X(qq*.36, 4.25)), .036, .028), (b2(X(qq*.22, 3.72), X(qq*.40, 4.02), X(qq*.34, 3.80)), .026, .020)]
    s.C *= (1-.42*sm(-.13, -.16, d)*sm(2.7, 3.2, y))[..., None]
    z = leisten(S, L, s.mpp, .75)*(1-sm(-.02, .0, d)); s.H += z; s.misch(sm(.002, .012, z)*.55, HOLZH*.95); s.misch(sm(.5, .0, y)*.30*sm(-.4, 1.2, rausch(S, (18, 8), 4, 9)), hexs('6f6c5f'))
    s.M = np.where(g*loch > .4, .5, 0).astype(np.float32); s.R[:] = .84; s.R -= schein*(.34+.12*rausch(S, (16, 10), 3, 77)); return s.fertig(.85, .5)
def tuchgrund(s, seed):
    ma = malerei('wolltuch-grau', s.S, s.mpp, 1.5, seed); f = rausch(s.S, (2, 7), 3, seed); s.C[:] = .60; s.C *= 1+.7*(ma-1); s.C *= (1+.085*f)[..., None]; s.H = f*.006+rausch(s.S, (60, 30), 2, seed+1)*.0005; s.T[:] = 1; s.R[:] = .93
def sticken(s, z, m=None):
    a = sm(.0008, .0035, z); s.H += z; s.misch(a, hexs('cbbfae')); s.T *= 1-a; s.M = np.maximum(s.M, a*.35); s.R -= .3*a
def banner():
    s = I('banner'); r = np.random.default_rng(11); tuchgrund(s, 11); m, h = s.m; L = []; e = .035; sp = h-.42      # unten Spitze
    form = lambda o: np.array([[o, o*.8], [m-o, o*.8], [m-o, sp-o*.2], [m/2, h-.03-o*1.35], [o, sp-o*.2], [o, o*.8]])
    for o, w in ((.028, .022), (.085, .014)): L.append((form(o), w, w))
    q = form(.056); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    for t in np.arange(.02, d[-1], .042): i = min(len(q)-2, np.searchsorted(d, t)-1 if t > 0 else 0); c = q[i]+(q[i+1]-q[i])*((t-d[i])/(d[i+1]-d[i])); u = (q[i+1]-q[i])/(d[i+1]-d[i]); n = np.array([-u[1], u[0]]); L.append((np.array([c-u*.013-n*.010, c+u*.013+n*.010]), .009, .009))
    t = np.linspace(0, 1, 30); P = np.stack([m/2+np.sin(t*7)*.022, .30+t*(sp-.42)], 1)[::-1]; L.append((P, .026, .013)); blattlaub(P, .018, r, L, 15, .165, .60)
    sticken(s, leisten(s.S, L, s.mpp, .4)); return s.fertig(.6, .5, .02)
def dach():
    """halbe Stoffbahn ueber dem Tor: links = Mitte, oben = an der Wand"""
    s = I('dach'); r = np.random.default_rng(12); tuchgrund(s, 21); m, h = s.m; L = [(np.array([[.012, 0], [.012, h]]), .05, .05)]
    for o, w in ((.035, .034), (.15, .02)): L.append((np.array([[0, h-o], [m-o, h-o], [m-o, 0]]), w, w))
    for t in np.arange(.03, m, .06): L.append((np.array([[t, h-.118], [t+.032, h-.068]]), .014, .014))
    for t in np.arange(.03, h, .06): L.append((np.array([[m-.118, t], [m-.068, t+.032]]), .014, .014))
    t = np.linspace(0, 1, 26)
    for P, k in ((np.stack([.10+t*(m-.42), h-.32-.10*np.sin(t*9)*.5-.05*t], 1), 12), (np.stack([m-.33-.04*np.sin(t*8), h-.36-t*(h-.62)], 1), 11), (np.stack([.05+.34*t**1.5, h-.40-t*(h-.66)], 1), 11)): L.append((P, .046, .020)); blattlaub(P, .032, r, L, max(6, int(k*.62)), .285, .62)
    ast(r, (.06, h-.36), .75, 1.05, .032, 1, L, -.2, 14, dichte=.2)
    sticken(s, leisten(s.S, L, s.mpp, .4)); return s.fertig(.6, .5, .03)
def tor():
    """ein Torfluegel: links = Mitte des Tores. Helles Holz, silberner Baum in Relief"""
    s = I('tor'); r = np.random.default_rng(13); m, h = s.m; x = s.X; ma = malerei('holz', s.S, s.mpp, 2.0, 13); br = .215; n = np.floor(x/br); s.C[:] = hexs('b09f8f'); s.C *= 1+.75*(ma-1); s.C *= (1+.09*np.take(np.random.default_rng(3).normal(0, 1, 12), np.clip(n, 0, 11).astype(int)))[..., None]; fu = np.abs(x/br-np.round(x/br))*br; s.H = -np.exp(-(fu/.006)**2)*.012+rausch(s.S, (6, 90), 3, 14)*.0012
    L = []; P = np.stack([.05+.16*np.linspace(0, 1, 20)**1.6, h-.95-np.linspace(0, 1, 20)*1.0], 1); L.append((P, .15, .095))
    for a, b, ln, w, i in ((.20, .20, 1.55, .075, 19), (.55, .15, 1.30, .070, 17), (.85, -.1, 1.00, .060, 13), (1.15, -.35, .80, .050, 9), (.02, .10, 1.75, .062, 19), (.95, .1, 1.1, .055, 15), (.70, .35, 1.2, .06, 18)): ast(r, P[i], a, ln, w, 2, L, b, 16, dichte=.30, oeff=.62)
    for k, q in enumerate((.5, .9, 1.4)): ast(r, P[2], np.pi-q*.75, .42, .05, 1, L, .4, 8)
    z = leisten(s.S, L, s.mpp, 1.0); a = sm(.002, .010, z); s.H += z; s.misch(a*.85, hexs('cdbfb0')); s.M = a*.15; s.R[:] = .74; s.R -= .2*a
    ei = np.maximum(np.maximum(sm(.055, .045, x), sm(h-.07, h-.055, s.Y)), 0); s.H += ei*.02; s.misch(ei, SILB*.95); s.M = np.maximum(s.M, ei*.65)
    y = h-s.Y; s.misch(sm(.7, .0, y)*.35*sm(-.6, 1., rausch(s.S, (8, 10), 4, 15)), hexs('6b6257')); return s.fertig(.8, .5)
def turm():
    s = I('turm'); r = np.random.default_rng(14); m, h = s.m; ma = malerei('fels', s.S, s.mpp, 2.4, 9); s.C[:] = STEIN*.98; s.C *= 1+.5*(ma-1); L = []
    e = np.minimum(np.minimum(s.X, m-s.X), np.minimum(s.Y, h-s.Y)); s.H = sm(.030, .022, e)*.016
    k = h; t = np.linspace(0, 1, 26); P = np.stack([m/2+np.sin(t*9)*.018, h-.06-t*(h-.12)], 1); L.append((P, .018, .014)); blattlaub(P, .016, r, L, 11, .085, .6); z = leisten(s.S, L, s.mpp, .8); s.H += z; s.misch(sm(.001, .007, z)*.65, hexs('c6bfb6')); s.R[:] = .8; return s.fertig(.9, .5, .02)
def silber():
    """glattes, altes Silber mit feinen Laengsstrichen, fuer Turmspitzen, Knospen und Blattsaum"""
    s = I('silber'); ma = malerei('stahl', s.S, s.mpp, 1.2, 15); s.C[:] = hexs('b3aa9f'); s.C *= 1+.6*(ma-1); s.H = rausch(s.S, (6, 40), 3, 16)*.0008; s.C *= (1+.06*rausch(s.S, (5, 34), 3, 17))[..., None]; s.M[:] = .30; s.R[:] = .46
    q = sm(.985, 1., s.Y/s.m[1]); return s.fertig(.5, .4)
def stein():
    """glatt getretener Werkstein: Flecken, feine Poren, ein paar Abplatzer. Die Fugen sind echte Luecken zwischen den Bloecken"""
    s = I('stein'); ma = malerei('fels', s.S, s.mpp, 3.0, 18); mb = malerei('fels', s.S, s.mpp, 1.3, 29); fl = rausch(s.S, (10, 13), 5, 40); fe = rausch(s.S, (120, 160), 3, 41); po = sm(1.9, 2.8, rausch(s.S, (70, 95), 3, 42)); ab = sm(1.2, 1.5, rausch(s.S, (18, 24), 4, 43))
    s.C[:] = STEIN*.90; s.C *= (1+.24*(ma-1))*(1+.10*(mb-1)); s.C *= (1+.045*fl+.004*fe)[..., None]; s.misch(sm(.3, 1.8, rausch(s.S, (9, 12), 5, 19))*.30, hexs('a08a70')); s.misch(sm(.5, 1.9, rausch(s.S, (12, 9), 5, 20))*.30, hexs('8c8a88')); s.misch(po*.18, hexs('6f675e')); s.misch(ab*.25, hexs('c0b4a6'))
    s.H = cv2.GaussianBlur(fl*.0026-po*.0010-ab*.0022, (0, 0), 3.); s.R[:] = .88; return s.fertig(.10, .12)
def spitz():
    """glatter Wandstein fuer die Turmspitzen: feine Laengsrillen, duenne Querfugen, derselbe Ton wie die Waende"""
    s = I('spitz'); m, h = s.m; ma = malerei('fels', s.S, s.mpp, 2.6, 23); s.C[:] = hexs('a99f93'); s.C *= (1+.45*(ma-1))*(1+.05*rausch(s.S, (4, 6), 3, 24))[..., None]
    ril = np.cos(s.X/m*2*np.pi*3)*.5+.5; f = np.zeros(s.S, np.float32)
    for y in h*np.array([.13, .25, .36, .46, .55, .64, .74]): f = np.maximum(f, np.exp(-((s.Y-y)/.0035)**2))
    s.H = ril*.0035-f*.004; s.C *= (.93+.07*ril)[..., None]*(1-.22*f)[..., None]; s.R[:] = .8; return s.fertig(.5, .3)
def feld():
    """graues Silberblech unter den Blaettern und im Giebel, mit feinen Zweigen"""
    s = I('feld'); r = np.random.default_rng(16); m, h = s.m; ma = malerei('stahl', s.S, s.mpp, 2.2, 19); mb = malerei('fels', s.S, s.mpp, 2.8, 20); s.C[:] = hexs('716c67'); s.C *= (1+.5*(ma-1))*(1+.4*(mb-1)); L = []
    for k in range(5): ast(r, (m*(k+.5)/5+r.normal(0, .05), h+.03), r.normal(0, .12), h*r.uniform(.9, 1.05), .05, 2, L, r.normal(0, .3), 14, dichte=.30)
    z = leisten(s.S, L, s.mpp, .7); s.H = z+rausch(s.S, (6, 10), 4, 21)*.003; s.misch(sm(.002, .010, z)*.6, HOLZ); s.M[:] = .35; s.R[:] = .66; return s.fertig(.8, .5)
def kappe():
    """Saumleiste: rundes Holz mit silbernem Glanz, laengs in x, nahtlos in y"""
    s = I('kappe'); ma = malerei('holz', s.S, s.mpp, 1.4, 22, True); s.C[:] = hexs('ab9e90'); s.C *= 1+.5*(ma-1); f = rausch(s.S, (7, 3), 3, 23); s.H = f*.0016; s.C *= (1+.08*f)[..., None]; s.M[:] = .2; s.R[:] = .62; return s.fertig(.35, .3)
AUFTRAG = [('blatt', ('blattA', 2.6, 1.4, 31, 4)), ('blatt', ('blattB', 2.9, 2.1, 32, 5)), ('blatt', ('blattC', 3.1, 2.4, 37, 5))]+[(n, ()) for n in 'wand tor dach banner rinde turm feld silber stein kappe spitz'.split()]
def baue(a): cv2.setNumThreads(1); s = globals()[a[0]](*a[1]); del s.X, s.Y; return s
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
