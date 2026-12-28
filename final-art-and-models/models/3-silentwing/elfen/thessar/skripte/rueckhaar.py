"""Rückenhaar für Thessar: Mittellinien der dichten Locken (Kopf-Faden) -> gebündelte, wellige Strähnen mit Spitzen und dunklen Lücken.
rueck(stufe) -> P, F, UV, N im Kopfraum (x links, y hoch, z vorn), gleiche Form wie haar_*.npz. Textur: V 0..75 % hell, 76..100 % dunkel (Unterhaar)."""
import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
Q = '/root/w/kopf/thessar-haar/haar_%s.npz'
STUFE = dict(voll=(560, 44, 8), **{'0': (130, 27, 4), '1': (120, 20, 4), '2': (64, 13, 3), '3': (34, 9, 3), '4': (15, 6, 3)}); BREIT = dict(voll=.0062, **{'0': .0092, '1': .0100, '2': .0135, '3': .0185, '4': .028})
def teile(P, F): n = len(P); return cc(coo_matrix((np.ones(len(F)*2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(n, n)), directed=False)[1]
def linien():
    Z = np.load(Q % 'voll'); P = Z['rueckhaar_P'].astype(float); l = teile(P, Z['rueckhaar_F']); s = np.bincount(l); L = [P[l == i].reshape(-1, 6, 3)[:, :5].mean(1) for i in np.flatnonzero(s == 168)]; return np.stack([neu(q, 60) for q in L])
def neu(q, n): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, q[:, k]) for k in range(3)], -1)
def glatt(q, n=2):
    for _ in range(n): q = np.concatenate([q[:, :1], (q[:, :-2]+2*q[:, 1:-1]+q[:, 2:])/4, q[:, -1:]], 1)
    return q
_L = None
def rueck(st, buendel=19):
    global _L
    if _L is None: _L = glatt(linien(), 14)
    n, ringe, ecken = STUFE[st]; L = _L; r = np.random.default_rng(4); lang = np.linalg.norm(np.diff(L, axis=1), axis=2).sum(1); L = L[lang > .28]; m = len(L)
    # Bündel: nach Lage auf halber Höhe, von links nach rechts und in zwei Schichten
    mx = L[:, 34, 0]; o = np.argsort(mx); B = np.empty(m, int); B[o] = np.arange(m)*buendel//m; bx = np.array([L[B == b].mean(0) for b in range(buendel)]); ph = np.cumsum(r.uniform(-.9, 1.1, buendel)); amp = r.uniform(.7, 1.3, buendel); la = .098+.010*np.sin(np.arange(buendel)*.7); kurz = r.uniform(.80, 1.0, buendel); kurz[np.abs(np.arange(buendel)-buendel/2+.5) < 3] = [1.05, .93, 1.08, .97, 1.04, .9][:int((np.abs(np.arange(buendel)-buendel/2+.5) < 3).sum())]
    w = np.linspace(0, m-1, n).astype(int); sel = o[w]; r2 = np.random.default_rng(9); t = np.linspace(0, 1, 60); P_, F_, U_, N_ = [], [], [], []; off = 0
    grob = st in ('3', '4'); wm = {'2': .75, '3': .5, '4': .25}.get(st, 1.)
    for i in sel:
        b = B[i]; q = L[i].copy(); zu = r2.uniform(.25, .75)*np.clip((t-.30)/.6, 0, 1)**1.3; q = q*(1-zu[:, None])+bx[b]*zu[:, None]; s = t*np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); q = neu(q, 60); a = np.clip((t-.12)/.35, 0, 1); f = ph[b]+r2.normal(0, .5)
        q[:, 0] += wm*amp[b]*.0105*a*np.sin(6.283*s/la[b]+f); q[:, 2] += -.004*a*wm*(1+np.cos(6.283*s/la[b]*.9+f*1.3))-r2.uniform(0, .005)*a; q[:, 0] *= 1-.07*np.clip((t-.2)/.5, 0, 1)
        e = kurz[b]*r2.uniform(.80, 1.0); q = neu(q[:max(12, int(60*min(e, 1)))], ringe); tt = np.linspace(0, 1, ringe); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); aus = q*[1, 0, 1]+[0, 0, .03]; aus /= np.linalg.norm(aus, axis=1, keepdims=True); aus = aus*[.75, 1, 1]; S = np.cross(aus, T); S /= np.linalg.norm(S, axis=1, keepdims=True); A = np.cross(T, S)
        br = BREIT[st]*r2.uniform(.75, 1.3)*np.interp(tt, [0, .06, .35, .7, .9, 1], [.45, .9, 1.1, .9, .58, .26]); di = br*(.55 if not grob else .45); w_ = np.linspace(0, 2*np.pi, ecken+1); c, si = np.cos(w_), np.sin(w_); V = q[:, None]+S[:, None]*(br[:, None]*c)[..., None]+A[:, None]*(di[:, None]*si)[..., None]; N = S[:, None]*(c*.6)[None, :, None]+A[:, None]*(si+.0)[None, :, None]; N = N+aus[:, None]*.45; N /= np.linalg.norm(N, axis=-1, keepdims=True)
        v0 = r2.uniform(.01, .60); uu = np.broadcast_to((.03+.94*tt)[:, None], V.shape[:2]); vv = v0+.13*np.broadcast_to(w_/(2*np.pi), V.shape[:2]); a_ = (np.arange(ringe-1)[:, None]*(ecken+1)+np.arange(ecken)).ravel()+off; d = ecken+1; F = np.r_[np.c_[a_, a_+1, a_+d+1], np.c_[a_, a_+d+1, a_+d]]
        P_.append(V.reshape(-1, 3)); N_.append(N.reshape(-1, 3)); U_.append(np.stack([uu, vv], -1).reshape(-1, 2)); F_.append(F); off += V.shape[0]*V.shape[1]
    # Drehsinn prüfen
    P, F, U, N = map(np.concatenate, (P_, F_, U_, N_)); X = P[F]; g = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); 
    if (g*N[F[:, 0]]).sum() < 0: F = F[:, ::-1]
    # Unterhaar: geschlossene Fläche, schmaler, kürzer, nach innen, dunkel
    Z = np.load(Q % st); p = Z['rueckhaar_P'].astype(float); l = teile(p, Z['rueckhaar_F']); k = l == np.argmax(np.bincount(l)); ix = np.cumsum(k)-1; f = Z['rueckhaar_F']; f = ix[f[k[f].all(1)]]; p = p[k]; y0 = p[:, 1].max(); h = np.clip((y0-p[:, 1])/(y0-p[:, 1].min()), 0, 1); p[:, 0] *= 1-.06-.10*h; p[:, 2] += .006*np.clip(h*5, 0, 1); p[:, 1] = y0-(y0-p[:, 1])*(1-.10*h)
    u = Z['rueckhaar_UV'][k].copy(); u[:, 1] = .775+.20*np.clip(u[:, 1], 0, 1); return np.concatenate([P, p]), np.concatenate([F, f+len(P)]), np.concatenate([U, u]), np.concatenate([N, Z['rueckhaar_N'][k]])
if __name__ == '__main__':
    for s in STUFE: P, F, U, N = rueck(s); print(s, len(F), P.min(0).round(3), P.max(0).round(3), np.isfinite(P).all() and np.isfinite(N).all())
