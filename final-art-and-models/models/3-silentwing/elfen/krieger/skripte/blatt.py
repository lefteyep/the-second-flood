"""Figur aus einem Vierseitenblatt: Teile als Gitter nach den gemessenen Umrissen, Farbe aus Vorder-, Seiten- und Rückansicht, Relief aus der gemalten Zeichnung.
Bildpunkte -> Meter: vorn +X, links +Y, oben +Z. Links gebaut, rechts gespiegelt (gleiche Texturfläche)."""
import numpy as np, cv2; from scipy.ndimage import distance_transform_edt, gaussian_filter as gauss
K = 4      # Vergrößerung des Blatts
class Blatt:
    def __init__(s, pfad, cf, cs, cb, boden, m):
        s.cf, s.cs, s.cb, s.y0, s.m = cf, cs, cb, boden, m; b = cv2.imread(pfad)[..., :3][..., ::-1].astype('f4')/255; bg = np.median(b[:12].reshape(-1, 3), 0); s.leer = np.abs(b-bg).max(-1) < .045
        s.roh = b; g = cv2.resize(b, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4); s.bild = np.clip(g+.7*(g-cv2.GaussianBlur(g, (0, 0), K*.8)), 0, 1); s.cache = {}
    def gefuellt(s, poly, spiegel=False, ero=1.7):
        """Blatt, außerhalb der Fläche mit der nächsten gültigen Farbe gefüllt"""
        k = str(poly)
        if k not in s.cache:
            m = np.zeros(s.bild.shape[:2], 'u1'); P = np.array(poly, 'f4')*K; cv2.fillPoly(m, [P.round().astype('i4')], 1); x0, y0 = np.maximum(P.min(0).astype(int)-60, 0); x1, y1 = P.max(0).astype(int)+60; l = cv2.resize(s.leer.astype('u1')*255, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR) > 110
            l = cv2.morphologyEx(l.astype('u1'), cv2.MORPH_OPEN, np.ones((9, 9))); m &= 1-l; m = cv2.erode(m, np.ones((int(ero*2*K)|1,)*2)); sub = m[y0:y1, x0:x1]; d, i = distance_transform_edt(sub == 0, return_indices=True); f = s.bild[y0:y1, x0:x1][i[0], i[1]]; s.cache[k] = (f, x0, y0, d/K)
        return s.cache[k]
    def lies(s, poly, px, py, ero=1.7):
        f, x0, y0, d = s.gefuellt(poly, ero=ero); mx, my = (px*K-x0).astype('f4'), (py*K-y0).astype('f4'); return cv2.remap(f, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), cv2.remap(d.astype('f4'), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def welt(s, lat, fwd, y): return np.stack(np.broadcast_arrays(np.asarray(fwd, float)*s.m, np.asarray(lat, float)*s.m, (s.y0-np.asarray(y, float))*s.m), -1)
    def pix(s, P): return P[..., 1]/s.m, P[..., 0]/s.m, s.y0-P[..., 2]/s.m
def normal(P):
    du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(dv, du); return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
def gross(A, h, w): return cv2.remap(A.astype('f4'), *[q.astype('f4') for q in np.meshgrid(np.linspace(0, A.shape[1]-1, w), np.linspace(0, A.shape[0]-1, h))], cv2.INTER_LINEAR)
class Teil:
    """P (Zeilen, Spalten, 3), außen = normal(P)*seite; masken = {'f','s','b'}: Vieleck je Ansicht; art = Stoffart; gew = Funktion(P)->{Knochen: Gewicht}"""
    def __init__(s, name, P, masken, art, gew, seite=1, spiegel=True, kachel=None, farbe=None, schaerfe=5, dicht=1., tief=1., innen=False, zu=None, kopf=None, versatz=None, rel=1., gain={}, ero=1.7, kbis=None, kfest=False, beid=False, breit=1., borte=None, rueck=1, grenze=None): s.__dict__.update(locals()); del s.__dict__['s']
def farben(B, t, h, w):
    P = gross(t.P, h, w); n = normal(P)*t.seite; lat, fwd, y = B.pix(P)
    if t.farbe is not None: return np.ones((h, w, 3), 'f4')*np.array(t.farbe, 'f4')
    ns = np.abs(n[..., 1]) if t.beid else n[..., 1]; S = np.zeros((h, w, 3), 'f4'); W = np.full((h, w, 1), 1e-6, 'f4')
    for a, (px, r) in dict(f=(B.cf+lat*t.breit, n[..., 0]), s=(B.cs-fwd, ns), b=(B.cb+t.rueck*lat, -n[..., 0]), s2=(B.cs-fwd, n[..., 1]), f2=(B.cf+lat, n[..., 0])).items():
        if a not in t.masken: continue
        yy = y
        if t.versatz and a in t.versatz: yy = y+t.versatz[a](px, B.pix(P[-1:])[2])*np.clip((y-B.pix(P[-1:])[2]+170)/110, 0, 1)
        if t.kopf and a in t.kopf: BK, fx, fy, mk = t.kopf[a]; c, d = BK.lies(mk, fx(lat, fwd), fy(y)); d = d/4
        else: c, d = B.lies(t.masken[a], px, yy, t.ero);
        q = (np.clip(r, 0, 1)**t.schaerfe*t.gain.get(a, 1)/(1+(d/5)**2)+1e-5/(1+d))[..., None]; S += c*q; W += q
    C = S/W
    q = None
    if t.kachel is not None:      # wo keine Ansicht gut hinsieht: Stoffprobe
        x0, y0, x1, y1 = [int(v*K) for v in t.kachel]; q = B.bild[y0:y1, x0:x1]; q = np.concatenate([q, q[:, ::-1]], 1); q = np.concatenate([q, q[::-1]], 0); s = int(K*0+1); gx, gy = np.meshgrid(np.arange(w), np.arange(h)); m = np.linalg.norm(np.diff(t.P, axis=0), axis=-1).sum(0).max()/h/B.m*K; mq = np.linalg.norm(np.diff(t.P, axis=1), axis=-1).sum(1).max()/w/B.m*K; q = q[(gy*m).astype(int) % q.shape[0], (gx*mq).astype(int) % q.shape[1]]; g = np.clip((W-.10)/.18, 0, 1); vv = np.linspace(0, 1, h)[:, None, None]; g = g if t.kbis is None else np.maximum(0*g if t.kfest else g, np.clip((vv-t.kbis)/.03, 0, 1)); C = C*g+q*(1-g)
    for o in (t.borte if isinstance(t.borte, list) else [t.borte] if t.borte else []): C = borte(B, t, C, q if t.kachel is not None else C, h, w, o)
    return np.clip(C, 0, 1)
def streifen(B, a, c, off0, off1, hoehe, lang):
    """Borte aus dem Blatt gerade gezogen: a, c = Endpunkte auf der Unterkante, off = Abstand der Kante dort"""
    a, c = np.array(a, float), np.array(c, float); d = c-a; L = np.linalg.norm(d); d /= L; n = np.array([d[1], -d[0]]); n = n if n[1] < 0 else -n; H, W = int(hoehe*K*2), int(lang[1]*K*2-lang[0]*K*2); x = lang[0]+np.arange(W)/(K*2); y = hoehe-np.arange(H)/(K*2); gx, gy = np.meshgrid(x, y); gy = gy+np.interp(gx, lang, (off0, off1)); q = a+d*gx[..., None]+n*gy[..., None]
    f = cv2.remap(B.bild, (q[..., 0]*K).astype('f4'), (q[..., 1]*K).astype('f4'), cv2.INTER_CUBIC); return np.concatenate([f, f[:, ::-1]], 1)
def streifen_kurve(B, pts, breite, seite=1):
    """wie streifen, aber entlang einer gebogenen Unterkante (Punkte im Blatt)"""
    from scipy.interpolate import CubicSpline; p = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; f = CubicSpline(s, p); x = np.arange(int(s[-1]*K*2))/(K*2); q = f(x); d = f(x, 1); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); n = (n if n[:, 1].mean() < 0 else -n)*seite; y = breite-np.arange(int(breite*K*2))/(K*2); q = q[None]+n[None]*y[:, None, None]
    g = cv2.remap(B.bild, (q[..., 0]*K).astype('f4'), (q[..., 1]*K).astype('f4'), cv2.INTER_CUBIC); return np.concatenate([g, g[:, ::-1]], 1)
def borte(B, t, C, stoff, h, w, o):
    """Zierborte in gleicher Breite entlang der Kanten der Bahn, an Ecken auf Gehrung"""
    from scipy.spatial import cKDTree; f = o['bild']; hb = o['breite']*B.m; a, b = max(8, h//5), max(8, w//5); P = gross(t.P, a, b); D, S = [], []
    for k in o['kanten']:
        l = {'unten': t.P[-1][:int(o.get('bis', 1)*t.P.shape[1])], 'links': t.P[:, 0], 'rechts': t.P[:, -1]}[k]; l = l[np.abs(l[:, 1]) > 1.2*B.m] if k == 'rechts' else l; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; sf = np.linspace(0, s[-1], int(s[-1]/.0005)); l = np.stack([np.interp(sf, s, l[:, i]) for i in range(3)], -1); d, i = cKDTree(l).query(P.reshape(-1, 3)); d = np.where((k == 'unten') & ('bis' in o) & (i >= len(l)-2), 9., d).reshape(a, b)+(np.clip((P[..., 2]-l[0, 2])/.003, 0, 1)*.3 if k == 'rechts' else 0); D.append(gross(d, h, w)); S.append(gross(sf[i].reshape(a, b), h, w))
    D, S = np.stack(D), np.stack(S); i = D.argmin(0)[None]; d = np.take_along_axis(D, i, 0)[0]; s = np.take_along_axis(S, i, 0)[0]; hf, wf = f.shape[:2]; px = hf/hb; F = cv2.remap(f, ((s*px) % (wf-1)).astype('f4'), np.clip((1-d/hb)*hf, 0, hf-1).astype('f4'), cv2.INTER_LINEAR); z = np.clip((D[0]-hb*o.get('frei', 1.6))/.004, 0, 1)[..., None]; C = C*z+stoff*(1-z); g = np.clip((hb-d)/.0008+.5, 0, 1)[..., None]; schatten = 1-.35*np.exp(-np.maximum(d-hb, 0)/.004)[..., None]; return C*schatten*(1-g)+F*g
# ------------------------------------------------------------------ Stoffarten: Relief (mm), Rauheit, Metall
def relief(C, art, mm):
    """Höhe in Metern aus der Zeichnung; mm = Meter je Texel"""
    L = C.mean(-1); b = lambda q: gauss(L, q/1000/mm); wa = C[..., 0]-C[..., 2]
    if art == 'silber': return np.clip((b(2.2)-b(14))*7, -1, 1.1)*.0013+np.clip((gauss(wa, .004/mm)-gauss(wa, .02/mm))*14, 0, 1)*.0016
    if art == 'schuppen': return np.clip((b(2.0)-b(12))*4.5, -1, 1)*.0052
    if art == 'stoff': s = np.clip((b(1.8)-.24)/.22, 0, 1); return s*.0036+(1-s)*np.clip((b(2)-b(20))*10, -1, 1)*.0010
    if art == 'haar': return np.clip((b(1.5)-b(12))*5, -1, 1)*.0036
    if art == 'fell': return np.clip((b(1.6)-b(12))*4, -1, 1)*.0018
    if art == 'horn': return np.clip((b(2.0)-b(12))*5, -1, 1)*.0010
    if art == 'rinde': return np.clip((b(2.2)-b(14))*6, -1, 1)*.0030
    if art == 'platte': return np.clip((b(2.4)-b(14))*7, -1, 1.1)*.0022
    if art == 'haut': return np.clip((b(1.5)-b(6))*3, -1, 1)*.0004
    if art == 'leder': return np.clip((b(2)-b(12))*6, -1, 1)*.0012
    return L*0
def rauh(C, art, rng):
    L = C.mean(-1); h, w = L.shape; r = np.zeros((h, w), 'f4'); m = r.copy(); team = r.copy(); silb = np.clip((L-.30)/.16, 0, 1)
    if art == 'silber': r[:] = .46-.10*(L-.6); m[:] = .45
    elif art == 'schuppen': r[:] = .46; m[:] = .5
    elif art == 'stoff': g = np.clip((L-.22)/.12, 0, 1); r[:] = .92-.34*g; m[:] = .12*g; team[:] = 1-g
    elif art == 'haar': r[:] = .62
    elif art == 'haut': r[:] = .55
    elif art == 'leder': r[:] = .6
    elif art == 'fell': r[:] = .82
    elif art == 'horn': r[:] = .58
    elif art == 'auge': r[:] = .12
    elif art == 'platte': r[:] = .52; m[:] = .10+.25*np.clip((L-.66)/.12, 0, 1)
    elif art == 'rinde': r[:] = .74
    elif art == 'futter': r[:] = .95; team[:] = .8
    else: r[:] = .6
    return r, m, team
