"""Rahmen: aus einer Liste gemalter Gitter (blatt.Teil) wird eine Figur: Farb-, Rauheits- und Normalenblatt, Netz in jeder Feinheit, Gewichte.
Zusätzlich fremde Netze (Kopf, Hände) mit eigenen Texturen. Ergebnis: <aus>/<Name>.npz + T_<Name>_C/N/O.png"""
import os, sys, json, math, time, numpy as np, cv2
from scipy.ndimage import gaussian_filter as gauss, gaussian_filter1d as g1
from scipy.interpolate import PchipInterpolator, CubicSpline
import blatt, hand
from blatt import Blatt, Teil, normal, gross, farben, relief, rauh, K
def sm(x, a, b): q = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return q*q*(3-2*q)
def ip(y, t): return np.interp(y, [a for a, *_ in t], [b for _, b in t])
def kurve(t, pts, n=None):      # weiche Kurve durch Punkte (Parameter in Spalte 0)
    p = np.array(pts, float); return PchipInterpolator(p[:, 0], p[:, 1:])(t)
def gitter(m, n): i = np.arange(m-1)[:, None]*n+np.arange(n-1); return np.concatenate([np.stack([i, i+1, i+n+1], -1).reshape(-1, 3), np.stack([i, i+n+1, i+n], -1).reshape(-1, 3)])
def fest(b): return lambda P: {b: np.ones(P.shape[:-1])}
def rohr(pfad, r, n=16, flach=None, quer=None):
    """Schlauch entlang eines Pfades (m, 3); flach = Faktor in der zweiten Richtung; quer = bevorzugte erste Richtung"""
    p = np.asarray(pfad, float); t = np.gradient(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); q = np.zeros_like(p); v = np.array(quer if quer is not None else (0, 1., 0)); 
    for i in range(len(p)): v = v-t[i]*(v@t[i]); v = v/max(np.linalg.norm(v), 1e-9); q[i] = v; v = v if quer is None else np.array(quer, float)
    w = np.cross(t, q); a = np.linspace(-np.pi, np.pi, n); r = np.broadcast_to(r, len(p))[:, None, None]; f = 1 if flach is None else np.broadcast_to(flach, len(p))[:, None, None]
    return p[:, None]+r*(q[:, None]*np.cos(a)[None, :, None]+f*w[:, None]*np.sin(a)[None, :, None])
def packen(L, breit):
    x = y = hoch = 0; pos = {}
    for n, h, w in sorted(L, key=lambda q: -q[1]):
        if x+w+6 > breit: x = 0; y += hoch; hoch = 0
        pos[n] = (x+3, y+3); x += w+6; hoch = max(hoch, h+6)
    return pos, y+hoch
def mass(P): return np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).max(), np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).max()
def spiegelname(b): return b[:-1]+{'L': 'R', 'R': 'L'}[b[-1]] if b[-1] in 'LR' else b
def paar(S): return S if isinstance(S, tuple) else (S, S)      # Kantenlängen im Blatt (hoch, breit)
class Figur:
    def __init__(s, B, name, namen, N=4096, D=2600.): s.B, s.name, s.namen, s.N, s.D = B, name, namen, N, D; s.T = []; s.fremd = []
    def add(s, *a, **k): t = Teil(*a, **{q: v for q, v in k.items() if q in Teil.__init__.__code__.co_varnames}); [setattr(t, q, v) for q, v in k.items()]; s.T.append(t); return t
    def fremdes(s, name, tex, netze, seite):
        """tex = (C sRGB 0..1, N, O) quadratisch; netze = Funktion(stufe) -> Liste (P, F, UV je Ecke, N, W-Dict, spiegel); seite = Kantenlänge im Blatt"""
        s.fremd.append((name, tex, netze, seite))
    def lage(s):
        D = s.D
        while True:
            L = [(t.name, *[max(10, int(q*D*t.dicht)) for q in mass(t.P)]) for t in s.T]+[(f[0], *paar(f[3])) for f in s.fremd]; pos, h = packen(L, s.N)
            if h <= s.N and all(w <= s.N-6 for _, _, w in L): break
            D *= .985
        s.L, s.pos = L, pos; print('Dichte %.0f Texel je Meter, Blatt %.0f %% hoch' % (D, 100*h/s.N))
    def netz(s, fein, hoehen=True):
        """Netz in Gitterweite fein (m); Punkte mit UV, Normale, Gewichten"""
        N = s.N; PP, FF, UU, WW, NN, TT = [], [], [], [], [], []; n0 = 0; s.teilpunkte = {}
        def dazu(P, F, uv, W, Nv, sp, nach=None, nm=''):
            nonlocal n0
            for sg in ((1, -1) if sp else (1,)):
                w = np.zeros((len(P), len(s.namen)), 'f4')
                for b, q in W.items(): w[:, s.namen.index(b if sg > 0 else spiegelname(b))] += np.broadcast_to(q, len(P)).astype('f4')
                Q = P*[1, sg, 1]; Q = nach(Q, sg) if nach else Q; PP.append(Q); NN.append(Nv*[1, sg, 1]); FF.append((F if sg > 0 else F[:, ::-1])+n0); UU.append(uv); WW.append(w); s.teilpunkte.setdefault(nm, []).append((n0, n0+len(P))); n0 += len(P)
        for (nm, h, w), t in zip(s.L, s.T):
            if fein > getattr(t, 'weg', 9): continue      # kleine Strähnen nur in den nahen Stufen
            x, y = s.pos[nm]; f = fein*(getattr(t, 'grobf', 1.)*(2.2 if t.art == 'futter' else 1)); lv, lu = mass(t.P); a, b = max(getattr(t, 'minv', 4), int(lv/f)), max(getattr(t, 'minu', 4), int(lu/f)); P = gross(t.P, a, b).astype(float); n = normal(P)*t.seite
            if getattr(t, 'zuu', False): n[:, 0] = n[:, -1] = n[:, 0]+n[:, -1]; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
            if hoehen and nm in s.H: P = P+n*cv2.resize(s.H[nm], (b, a), interpolation=cv2.INTER_AREA)[..., None]
            F = gitter(a, b); q = P.reshape(-1, 3)[F]; F = F if (np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])*n.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]; q = P.reshape(-1, 3)[F]; F = F[np.linalg.norm(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]), axis=1) > 1e-12]
            for u0, v0, ra, rb in getattr(t, 'risse', ()): F = F[(((F%b)/(b-1)-u0)/ra).mean(1)**2+(((F//b)/(a-1)-v0)/rb).mean(1)**2 > 1]      # Löcher im Tuch
            gu, gv = np.meshgrid(np.linspace(0, 1, b), np.linspace(0, 1, a)); uv = np.stack([(x+.5+gu*(w-1))/N, (y+.5+gv*(h-1))/N], -1).reshape(-1, 2); g = t.gew(P); dazu(P.reshape(-1, 3), F, uv, {k: np.broadcast_to(v, P.shape[:2]).ravel() for k, v in g.items()}, n.reshape(-1, 3), t.spiegel, getattr(t, 'nach', None), nm)
        for nm, tex, fn, S in s.fremd:
            x, y = s.pos[nm]
            for P, F, UV, Nv, W, sp in fn(fein):
                key = np.c_[F.ravel(), np.round(UV.reshape(-1, 2)*16384)].astype(np.int64); _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = F.ravel()[i]; uv = (UV.reshape(-1, 2)[i]*paar(S)[::-1]+[x, y])/N; dazu(P[v], inv.reshape(-1, 3), uv, {k: np.broadcast_to(q, len(P))[v] for k, q in W.items()}, Nv[v], sp, None, nm)
        P, F, U, W, Nn = (np.concatenate(q) for q in (PP, FF, UU, WW, NN)); W = W/np.maximum(W.sum(1, keepdims=True), 1e-9); return P, F, U, W, Nn
    def malen(s, ao=True):
        t0 = time.time(); N = s.N; B = s.B; rng = np.random.default_rng(1); C = np.zeros((N, N, 4), 'f4'); O = np.zeros((N, N, 4), 'f4'); O[..., 0] = 1; O[..., 1] = .7; Nm = np.zeros((N, N, 3), 'f4'); Nm[..., 2] = 1; s.H = {}
        AO = s.dunkel() if ao else {}
        def teil(z):
            ((nm, h, w), t) = z; rng = np.random.default_rng(abs(hash(nm)) % 9999 if False else sum(map(ord, nm)))
            mt = mass(t.P)[0]/h; x, y = s.pos[nm]; art = t.art
            if hasattr(t, 'male'): c = t.male(h, w, mt)
            elif hasattr(t, 'eigen'): pol, fn = t.eigen; px, py = (gross(np.broadcast_to(q, t.P.shape[:2]).astype('f4'), h, w) for q in fn(t.P)); c = (getattr(t, 'quelle', None) or B).lies(pol, px, py)[0]
            else: c = farben(getattr(t, 'quelle', None) or B, t, h, w)
            c = np.asarray(c, 'f4'); rel = t.rel; L_ = c.mean(-1); wa = c[..., 0]-c[..., 2]
            m_s = t.metall(h, w, c) if hasattr(t, 'metall') else None      # Anteil Metall einer gemischten Fläche
            if art == 'mix': q = m_s if m_s is not None else gauss((gauss(L_, .004/mt) > .33).astype('f4'), .002/mt); ho = relief(c, 'silber', mt)*q+relief(c, 'stoff', mt)*(1-q)*.3; a, b = rauh(c, 'silber', rng), rauh(c, 'stoff', rng); ro, me, te = [i*q+j*(1-q) for i, j in zip(a, b)]; te = te*0
            else: ho = relief(c, {'holz': 'silber', 'hs': 'silber', 'tuch': 'leder', 'fell': 'haut'}.get(art, art), mt); ro, me, te = rauh(c, {'tuch': 'leder', 'hs': 'silber', 'fell': 'haut'}.get(art, art), rng); me = me*0+.05 if art == 'holz' else me; ro = ro*0+getattr(t, 'rauhheit', .90) if art == 'tuch' else ro
            if hasattr(t, 'glanz'): q = np.clip((c[..., 0]-c[..., 2]-.07)/.12, 0, 1); hl = np.clip((c.mean(-1)-.07)/.13, 0, 1); ro = t.glanz[0]+(.78-t.glanz[0])*np.maximum(q, 1-hl); me = t.glanz[1]*hl*(1-q)      # blankes Metall glänzt, Rost und Ritzen bleiben stumpf
            if art == 'hs': q = np.clip((gauss(wa, .0045/mt)-.125)/.05, 0, 1); q = gauss(q, .002/mt); me = me*(1-q); ro = ro*(1-q)+.74*q; ho = ho*(1-.6*q)+q*getattr(t, 'wurzel', .0)*np.clip((gauss(L_, .004/mt)-gauss(L_, .024/mt))*6+.55, 0, 1.2)      # Silber mit Wurzelholz
            if hasattr(t, 'team'): te = te*0+t.team if np.isscalar(t.team) else t.team(h, w, c, te)
            ho = ho*rel; ho = ho+(t.mehr(h, w, c)*B.m if hasattr(t, 'mehr') else 0); fein = gauss(rng.normal(size=(h, w)).astype('f4'), .8); hf = ho+fein*(.00010 if art in ('stoff', 'mix', 'tuch') else .00004); gy, gx = np.gradient(hf, mt); nn = np.stack([-gx, -gy, np.ones_like(gx)], -1)
            nn /= np.linalg.norm(nn, axis=-1, keepdims=True); kup = np.clip((wa-.17)/.10, 0, 1) if art in ('silber', 'mix') else 0
            if art == 'stoff' or art == 'mix' and m_s is None: q_ = np.clip((L_-.20)/.08, 0, 1)[..., None]; mi = np.median(c[q_[..., 0] < .2], 0) if (q_[..., 0] < .2).any() else 0; c = c*q_+(mi+(c-mi)*.7)*(1-q_)
            occ = np.clip(1+(ho-gauss(ho, .010/mt))*(150 if art not in ('hs', 'holz') else 45), .45 if art not in ('hs', 'holz') else .6, 1); 
            if nm in AO: u_ = s.ao_min(nm) if hasattr(s, 'ao_min') else 0; occ = occ*(u_+(1-u_)*cv2.resize(AO[nm], (w, h), interpolation=cv2.INTER_LINEAR))
            if hasattr(t, 'ton'): c = np.clip(t.ton(c) if callable(t.ton) else c*t.ton, 0, 1)
            c = c*(1+(.05 if art != 'haut' else .01)*fein[..., None]); pad = ((3, 3), (3, 3), (0, 0)); sl = np.s_[y-3:y+h+3, x-3:x+w+3]; C[sl] = np.pad(np.dstack([c, te]), pad, 'edge'); O[sl][..., :3] = np.pad(np.dstack([occ, ro, me]), pad, 'edge'); Nm[sl] = np.pad(nn, pad, 'edge'); s.H[nm] = ho.astype('f4')
        from concurrent.futures import ThreadPoolExecutor as TP; print('Schatten %.0f s' % (time.time()-t0))
        with TP(4) as ex: list(ex.map(teil, sorted(zip(s.L, s.T), key=lambda z: -z[0][1]*z[0][2])))
        for nm, (tc, tn, to), fn, S in s.fremd:
            x, y = s.pos[nm]; z = lambda a: cv2.resize(np.asarray(a, 'f4'), paar(S)[::-1], interpolation=cv2.INTER_AREA); h_, w_ = paar(S); C[y:y+h_, x:x+w_, :3] = z(tc); C[y:y+h_, x:x+w_, 3] = 0; Nm[y:y+h_, x:x+w_] = z(tn); O[y:y+h_, x:x+w_, :3] = z(to)
        s.tex = (C, O, Nm); print('gemalt in %.0f s' % (time.time()-t0)); return s
    def dunkel(s, strahlen=48, weite=.22):
        """Umgebungsschatten je Gitterpunkt des ganzen Körpers (Strahlen gegen das grobe Netz)"""
        import trimesh, trimesh.ray.ray_pyembree; s.H = {}; P, F, U, W, Nn = s.netz(.009, False); weg = getattr(s, 'ohne_ao', ()); aus = np.zeros(len(P), bool)
        for k in weg:
            for a, b in s.teilpunkte.get(k, []): aus[a:b] = True
        M = trimesh.Trimesh(P, F[~aus[F].any(1)], process=False); R = trimesh.ray.ray_pyembree.RayMeshIntersector(M); rng = np.random.default_rng(3); d = rng.normal(size=(strahlen, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); A = {}
        import hashlib, os, pickle; merk = '/tmp/ao_merk.pkl'; neu = {}; alt = pickle.load(open(merk, 'rb')) if os.path.exists(merk) else {}      # AO_ALT=1: Schatten unveränderter Teile wiederverwenden
        fn_ = np.array(M.face_normals); ec_ = np.array(M.vertices)[np.array(M.faces)[:, 0]]      # einmal herausholen: trimesh prüft sonst bei jedem Zugriff das ganze Netz
        def licht(z):
            ((nm, h, w), t) = z
            if nm in weg: return
            sch = hashlib.md5(np.ascontiguousarray(t.P).tobytes()).hexdigest()
            if os.environ.get('AO_ALT') and sch in alt: A[nm] = alt[sch]; return
            lv, lu = mass(t.P); a, b = max(4, int(lv/.006)), max(4, int(lu/.006)); Q = gross(t.P, a, b).astype(float); n = (normal(Q)*t.seite).reshape(-1, 3); q = Q.reshape(-1, 3); vis = np.zeros(len(q)); ges = 0
            for k in range(strahlen):
                e = n+d[k]*.98; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); o = q+n*.004; i = R.intersects_first(o, e); tr = i >= 0; j = np.maximum(i, 0); fn = fn_[j]; ab = np.abs(((ec_[j]-o)*fn).sum(1)/np.where(np.abs((e*fn).sum(1)) < 1e-6, 1e-6, (e*fn).sum(1))); vis += 1-np.where(tr, np.exp(-np.clip(ab, 0, 5)/weite), 0)
            A[nm] = gauss((.28+.72*(vis/strahlen)**.75).reshape(a, b).astype('f4'),   .8); neu[sch] = A[nm]
        from concurrent.futures import ThreadPoolExecutor as TP
        with TP(4) as ex: list(ex.map(licht, zip(s.L, s.T)))
        pickle.dump({**alt, **neu}, open(merk, 'wb'))
        return A
    def schreiben(s, aus, feins, voll=None):
        os.makedirs(aus, exist_ok=True); C, O, Nm = s.tex; wb = lambda f, a: cv2.imwrite(f, (np.clip(a, 0, 1)*255+.5).astype('u1'), [cv2.IMWRITE_PNG_COMPRESSION, 2]); wb(f'{aus}/T_{s.name}_C.png', C[..., [2, 1, 0, 3]]); wb(f'{aus}/T_{s.name}_O.png', O[..., [2, 1, 0]]); wb(f'{aus}/T_{s.name}_N.png', (Nm*.5+.5)[..., ::-1])
        for k, f in feins.items(): P, F, U, W, Nn = s.netz(f); np.savez(f'{aus}/{s.name}_{k}.npz', P=P.astype('f4'), F=F.astype('i4'), U=U.astype('f4'), N=Nn.astype('f4'), W=W.astype('f4'), teile=json.dumps(s.teilpunkte)); print(k, len(F), 'Dreiecke', len(P), 'Punkte', 'Höhe %.3f' % P[:, 2].max())
def zopf(mitte, R, T_, nr, s_, a_=.56, b_=.36, r_=.56, n=20):
    """eine von drei Strähnen eines Zopfes: mitte (m,3) in Metern, R (m,) Halbmesser, T_ = Wegperiode"""
    t = np.gradient(mitte, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); vor = np.array([1., 0, 0])-t*t[:, :1]; vor /= np.linalg.norm(vor, axis=1, keepdims=True); q = np.cross(t, vor); ph = 2*np.pi*(s_/T_+nr/3); return rohr(mitte+q*(R*a_*np.sin(ph))[:, None]+vor*(R*b_*np.sin(2*ph))[:, None], R*r_, n, .80, quer=(0, 1, 0))
