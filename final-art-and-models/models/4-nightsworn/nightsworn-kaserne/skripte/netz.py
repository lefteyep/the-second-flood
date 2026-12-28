"""Flaechen als Gitter: dieselbe Formel ergibt das feine Modell (mit echtem Relief) und das Spielnetz mit zwei groben Fassungen.
Achsen wie im Spiel: x rechts, y oben, z vorn (Tor)."""
import numpy as np
from scipy.ndimage import map_coordinates
from tex import INSEL, N, SS, RAND, KACHEL, SAUM
nrm = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
A = lambda *a: np.array(a, float)
class Netz:
    def __init__(s): s.p = []; s.gruppe = ''; s.M = None; s.D = None
    def fl(s, f, nu, nv, insel, uv, innen=None, aussen=None, ton=1., klein=False, minu=2, minv=2, glatt=True, umkehr=None, relief=1., teil='', st=(0, 1, 2), maske=None):
        """f(u,v) -> Punkte; uv(u,v) -> Lage in der Insel 0..1 (y nach unten). innen/aussen legt die Vorderseite fest"""
        M = s.M
        if M is not None: g = f; f = lambda u, v: g(u, v)@M[0].T+M[1]; i0 = innen; innen = None if i0 is None else (lambda u, v: i0(u, v)@M[0].T+M[1]) if callable(i0) else (np.asarray(i0, float)@M[0].T+M[1]); aussen = None if aussen is None else np.asarray(aussen, float)@M[0].T
        if s.D is not None:                 # Verformung des ganzen Baus (Laengung nach hinten)
            D, g1, i1 = s.D, f, innen; f = lambda u, v: D(g1(u, v))
            if i1 is not None: innen = (lambda u, v: D(i1(u, v))) if callable(i1) else D(np.asarray(i1, float))
        s.p.append(dict(f=f, nu=nu, nv=nv, insel=insel, uv=uv, innen=innen, aussen=aussen, ton=ton, klein=klein, minu=minu, minv=minv, relief=relief, teil=teil or s.gruppe, st=st, maske=maske, satz=getattr(s, 'satz', 0)))
    # ---------- Formen ----------
    def rohr(s, K, R, seiten, ringe, insel='rinde', kachel=3.9, drall=0., off=0., ton=1., klein=False, zu=False, breit=1., **k):
        """Schlauch um die Kurve K(t) mit Halbmesser R(t). Rinde laeuft laengs hin und her, damit keine Naht entsteht"""
        T = np.linspace(0, 1, 97); P = K(T); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; D = nrm(np.gradient(P, axis=0)); e = nrm(np.cross(D[0], A(.31, .2, .93))); E = []
        for d in D: e = nrm(e-d*(e@d)); E.append(e)
        E = np.array(E); B = np.cross(D, E); ip = lambda Q, t: np.stack([np.interp(t, T, Q[:, i]) for i in range(3)], -1)
        def f(u, v):
            a = 2*np.pi*u; r = R(v)
            return ip(P, v)+(ip(E, v)*np.cos(a)[..., None]+ip(B, v)*np.sin(a)[..., None])*np.asarray(r)[..., None]
        if insel in ('zahn', 'bronze', 'leder'): uv = lambda u, v: (u, (1-v)*.998+.001)
        elif insel == 'kappe': uv = lambda u, v: (.03+.94*np.abs((np.interp(v, T, L)/2.+off) % 2-1), u)
        else:
            h = INSEL[insel][4]*INSEL[insel][3]/INSEL[insel][2]
            uv = lambda u, v: ((u*breit+drall*v*0) if breit == 1. else .04+u*breit, .01+.98*np.abs((np.interp(v, T, L)/h+off) % 2-1))
        s.fl(f, seiten+1, ringe+1, insel, uv, innen=lambda u, v: ip(P, v), ton=ton, klein=klein, minu=4, **k)
    def dreher(s, ort, prof, seiten, insel, ton=1., eckig=False, drehung=0., klein=False, teil=''):
        """Drehkoerper aus Profilpunkten (r, y); eckig = jede Seite eigene ebene Flaeche"""
        prof = np.array(prof, float); ort = np.array(ort, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]; q = l/l[-1]; m = len(prof)
        pr = lambda v: (np.interp(v, np.linspace(0, 1, m), prof[:, 0]), np.interp(v, np.linspace(0, 1, m), prof[:, 1]), np.interp(v, np.linspace(0, 1, m), q))
        hh = INSEL[insel][4]*INSEL[insel][3]/INSEL[insel][2]; k = min(1., l[-1]/hh)
        if eckig:
            for i in range(seiten):
                a0 = drehung+2*np.pi*i/seiten; a1 = a0+2*np.pi/seiten
                def f(u, v, a0=a0, a1=a1): r, y, _ = pr(v); c = (1-u)*np.cos(a0)+u*np.cos(a1); d = (1-u)*np.sin(a0)+u*np.sin(a1); return ort+np.stack([r*c, y, r*d], -1)
                bu = .92 if insel != 'stein' else min(.9, 2*prof[:, 0].max()*np.sin(np.pi/seiten)/INSEL[insel][4]); ou = .04 if insel != 'stein' else .01+(i*.37 % 1)*(.97-bu)
                s.fl(f, 2, m, insel, lambda u, v, bu=bu, ou=ou: (ou+bu*u, 1-(.01+.98*k*pr(v)[2])), innen=lambda u, v: ort+np.stack([0*u, pr(v)[1]-.0, 0*u], -1), ton=ton, klein=klein, teil=teil, minv=2)
        else:
            f = lambda u, v: ort+np.stack([pr(v)[0]*np.cos(drehung+2*np.pi*u), pr(v)[1], pr(v)[0]*np.sin(drehung+2*np.pi*u)], -1)
            s.fl(f, seiten+1, m, insel, lambda u, v: (.03+.94*u, 1-(.01+.98*k*pr(v)[2])), innen=lambda u, v: ort+np.stack([0*u, pr(v)[1], 0*u], -1), ton=ton, klein=klein, minu=4, teil=teil)
    def quader(s, mitte, achsen, halb, insel='stein', fase=.03, rng=None, ton=1., boden=False, klein=False):
        """Stein mit gebrochenen Kanten; achsen = drei Einheitsvektoren (Zeilen), halb = halbe Masse"""
        c = np.array(mitte, float); X = np.array(achsen, float); h = np.array(halb, float); r = rng or np.random.default_rng(int(abs(c.sum())*1000)); iw, ih = INSEL[insel][4], INSEL[insel][4]*INSEL[insel][3]/INSEL[insel][2]
        w = r.normal(0, .006, (8, 3)); eck = lambda sx, sy, sz: w[(sx > 0)*4+(sy > 0)*2+(sz > 0)]
        def seite(a, sg):
            b, d = [(1, 2), (2, 0), (0, 1)][a]; hb, hd = h[b]-fase, h[d]-fase; ox, oy = r.uniform(.01, max(.011, .99-2*hb/iw)), r.uniform(.01, max(.011, .99-2*hd/ih)); kx, ky = min(.98, 2*hb/iw), min(.98, 2*hd/ih)
            f = lambda u, v: c+(X[a]*sg*h[a])+((u*2-1)*hb)[..., None]*X[b]+((v*2-1)*hd)[..., None]*X[d]
            s.fl(f, 2, 2, insel, lambda u, v: (ox+u*kx, oy+v*ky), aussen=X[a]*sg, ton=ton, klein=klein)
        for a in range(3):
            for sg in (-1, 1):
                if a == 1 and sg < 0 and not boden: continue
                seite(a, sg)
        for a, b in ((0, 1), (1, 2), (0, 2)):
            d = 3-a-b
            for sa in (-1, 1):
                for sb in (-1, 1):
                    if (a == 1 and sa < 0) or (b == 1 and sb < 0): continue
                    ox, oy = r.uniform(.01, .5), r.uniform(.01, .9); n = X[a]*sa+X[b]*sb
                    f = lambda u, v, a=a, b=b, sa=sa, sb=sb, d=d: c+(X[a]*sa*(h[a]-0))*1.+X[b]*sb*(h[b]-fase)+v[..., None]*(X[b]*sb*fase-X[a]*sa*fase)+((u*2-1)*(h[d]-fase))[..., None]*X[d]
                    s.fl(f, 2, 2, insel, lambda u, v, ox=ox, oy=oy: (ox+u*min(.45, 2*h[d]/iw), oy+v*.015), aussen=n, ton=ton*1.10, klein=True)
    # ---------- Ausgabe ----------
    @staticmethod
    def _punkte(q, U, V, f=None):
        f = f or q['f']; P = f(U, V); return P
    def _normal(s, q, U, V):
        f = q['f']; e = 2e-3; u0, u1, v0, v1 = [np.clip(a, 0, 1) for a in (U-e, U+e, V-e, V+e)]; du = f(u1, V)-f(u0, V); dv = f(U, v1)-f(U, v0); n = np.cross(du, dv); l = np.linalg.norm(n, axis=-1, keepdims=True)
        sch = l[..., 0] < 1e-3*max(1e-12, np.percentile(l, 90))
        if sch.any():      # Pole: etwas daneben messen
            U2 = np.clip(U+(.5-U)*.06, 0, 1); V2 = np.clip(V+(.5-V)*.06, 0, 1); n2 = np.cross(f(np.clip(U2+e, 0, 1), V2)-f(np.clip(U2-e, 0, 1), V2), f(U2, np.clip(V2+e, 0, 1))-f(U2, np.clip(V2-e, 0, 1))); n = np.where(sch[..., None], n2, n)
        n = nrm(n); P = f(U, V)
        if q['aussen'] is not None: d = (n*q['aussen']).sum(-1)
        else: i = q['innen']; i = i(U, V) if callable(i) else i; d = (n*nrm(P-i)).sum(-1)
        sg = -1. if d.mean() < 0 else 1.; return P, n*sg, sg
    @staticmethod
    def _atlas(q, U, V):
        x, y, w, h, _ = INSEL[q['insel']]; a, b = q['uv'](U, V); a = np.broadcast_to(a, U.shape); b = np.broadcast_to(b, U.shape); g = 3.; gx = SAUM if q['insel'] in KACHEL else g
        return np.stack([x+np.clip(a, 0, 1)*(w-2*gx)+gx, y+np.clip(b, 0, 1)*(h-2*g)+g], -1)
    def fein(s, H, ziel=.022, dehn=1.):
        """feines Modell: Gitter im Abstand ziel, Punkte um das Relief verschoben"""
        AP = []; AN = []; AU = []; AF = []; AT = []; AG = []; o = 0; namen = {}
        for q in s.p:
            if 0 not in q['st']: continue
            u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9), indexing='ij'); P = q['f'](u, v); lu = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).max(); lv = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).max()
            nu = max(q['nu'], int(lu/ziel)+2); nv = max(q['nv'], int(lv/ziel)+2)
            if q['nu'] == 2 and q['nv'] == 2 and q['insel'] == 'stein': nu = max(2, int(lu/(ziel*2.4))+2); nv = max(2, int(lv/(ziel*2.4))+2)
            U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P, n, sg = s._normal(q, U, V); a = s._atlas(q, U, V)
            h = map_coordinates(H, [a[..., 1]*SS-.5, a[..., 0]*SS-.5], order=1, mode='nearest'); rand = np.minimum(np.minimum(U, 1-U)*lu, np.minimum(V, 1-V)*lv)
            if q['insel'] == 'stein': k = P*5.1; h = h+.011*(np.sin(k[..., 0]+2.1*np.sin(k[..., 1]*1.3+k[..., 2]))+.7*np.sin(k[..., 2]*1.9+1.7*np.sin(k[..., 0]*2.3))+.5*np.sin(k[..., 1]*4.1+k[..., 0]*3.3))      # gebrochener Stein, keine glatten Grundkoerper
            closed = np.linalg.norm(P[0]-P[-1], axis=-1).max() < 1e-6; w = 1. if closed else np.clip(rand/.03, 0, 1); P = P+n*(h*w*q['relief'])[..., None]
            i = np.arange(nu-1)[:, None]*nv+np.arange(nv-1); f = np.stack([i, i+nv, i+nv+1, i+1], -1).reshape(-1, 4)
            if q['maske'] is not None: f = f[q['maske'](((U.ravel()[f[:, 0]]+U.ravel()[f[:, 2]])/2), ((V.ravel()[f[:, 0]]+V.ravel()[f[:, 2]])/2))]
            if sg < 0: f = f[:, ::-1]
            AP.append(P.reshape(-1, 3)); AU.append(a.reshape(-1, 2)); AF.append(f+o); AT.append(np.full(nu*nv, q['ton'])); AG.append(np.full(nu*nv, namen.setdefault(q['teil'], len(namen)))); o += nu*nv
        return dict(P=np.concatenate(AP), U=np.concatenate(AU), F=np.concatenate(AF), T=np.concatenate(AT), G=np.concatenate(AG), namen=namen)
    def spiel(s):
        """Spielnetz: Punkte einmal, drei Dreieckslisten (nah, mittel, fern)"""
        AP = []; AN = []; AU = []; AT = []; AQ = []; I = [[], [], []]; o = 0
        for iq, q in enumerate(s.p):
            nu, nv = q['nu'], q['nv']; U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P, n, sg = s._normal(q, U, V); a = s._atlas(q, U, V)
            for st in range(3):
                if st not in q['st'] or (st == 2 and q['klein']): continue
                k = 2**st; iu = np.unique(np.round(np.linspace(0, nu-1, min(nu, max(q['minu'], int(np.ceil((nu-1)/k))+1)))).astype(int)); iv = np.unique(np.round(np.linspace(0, nv-1, min(nv, max(q['minv'], int(np.ceil((nv-1)/k))+1)))).astype(int))
                a0, b0 = np.meshgrid(iu[:-1], iv[:-1], indexing='ij'); a1, b1 = np.meshgrid(iu[1:], iv[1:], indexing='ij'); W = [a0*nv+b0, a1*nv+b0, a1*nv+b1, a0*nv+b1]; W = [w.ravel() for w in W]
                t = np.concatenate([np.stack([W[0], W[1], W[2]], -1), np.stack([W[0], W[2], W[3]], -1)]); t = t if q['maske'] is None else t[np.tile(q['maske']((U[a0, b0]+U[a1, b1]).ravel()/2, (V[a0, b0]+V[a1, b1]).ravel()/2), 2)]; t = t if sg > 0 else t[:, ::-1]; X = P.reshape(-1, 3)[t]; fl = np.linalg.norm(np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]), axis=1); I[st].append(t[fl > 1e-7]+o)
            AP.append(P.reshape(-1, 3)); AN.append(n.reshape(-1, 3)); AU.append(a.reshape(-1, 2)); AT.append(np.full(nu*nv, q['ton'])); AQ.append(np.full(nu*nv, iq)); o += nu*nv
        P_, N_, I0 = np.concatenate(AP), np.concatenate(AN), np.concatenate(I[0]); leer = ~(np.linalg.norm(N_, axis=1) > .5)      # Lote ohne Richtung aus den Dreiecken nehmen (sonst schwarze Flecken)
        if leer.any():
            t = I0[leer[I0].any(1)]; fn = np.cross(P_[t[:, 1]]-P_[t[:, 0]], P_[t[:, 2]]-P_[t[:, 0]]); S_ = np.zeros_like(P_)
            for i in range(3): np.add.at(S_, t[:, i], fn)
            l = np.linalg.norm(S_, axis=1, keepdims=True); N_[leer] = np.where(l > 1e-12, S_/np.maximum(l, 1e-12), np.array([0., 1, 0]))[leer]
        return dict(Q=np.concatenate(AQ), P=P_, N=N_, U=np.concatenate(AU), T=np.concatenate(AT), I=[np.concatenate(i) for i in I])
def spl(pts, natur=True):
    from scipy.interpolate import CubicSpline
    P = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-5)**.6)]; c = CubicSpline(d/d[-1], P, bc_type='natural'); return lambda t: c(np.asarray(t))
def lin(xs, ys):
    from scipy.interpolate import PchipInterpolator
    c = PchipInterpolator(xs, ys); return lambda t: c(np.clip(t, xs[0], xs[-1]))
