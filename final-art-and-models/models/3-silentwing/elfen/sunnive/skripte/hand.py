"""Anatomische Hand (WebXR generic-hand, MIT-Lizenz, Amazon 2019) mit 24 Fingergelenken: in eine Haltung gebeugt, verfeinert, mit Schattierung für Falten, Knöchel und Nägel.
Griffrahmen (linke Hand): Schaft senkrecht durch den Ursprung, Daumen und Zeigefinger oben (+Z), Finger greifen außen (+Y) und vorn (+X) herum, Handgelenk hinten (-X)."""
import json, struct, math, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__))+'/daten/hand-links.glb'; FI = ('index', 'middle', 'ring', 'pinky')
def laden():
    b = open(D, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; return np.frombuffer(B, '<'+t, a['count']*k, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, k)
    A = j['meshes'][0]['primitives'][0]; q = A['attributes']; P, J, W, F = acc(q['POSITION']).astype(float), acc(q['JOINTS_0']).astype(int), acc(q['WEIGHTS_0']).astype(float), acc(A['indices']).reshape(-1, 3).astype(int); M = np.array([[0, 0, -1.], [-1, 0, 0], [0, 1, 0]])
    _, a, inv = np.unique((P*1e5).round().astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; P, J, W = P[a]@M.T, J[a], W[a]
    G = {j['nodes'][i]['name']: M@np.array(j['nodes'][i]['translation']) for i in range(25)}; namen = [j['nodes'][i]['name'] for i in range(25)]; V = np.zeros((len(P), 25)); [np.add.at(V, (np.arange(len(P)), J[:, k]), W[:, k]) for k in range(4)]; return P, F, V/V.sum(1, keepdims=True), G, namen
def dreh(ax, g): a = np.asarray(ax, float); a = a/np.linalg.norm(a); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); g = math.radians(g); return np.eye(3)+math.sin(g)*K+(1-math.cos(g))*K@K
def loop(P, F, S):      # Loop-Verfeinerung; S = mitgeführte Werte je Punkt
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, i, c = np.unique(E, axis=0, return_inverse=True, return_counts=True); i = i.ravel(); m = len(F); geg = np.concatenate([F[:, 2], F[:, 0], F[:, 1]]); n = len(P); ge = np.zeros((len(U), P.shape[1])); np.add.at(ge, i, P[geg]); rand = c == 1
    Q = np.where(rand[:, None], P[U].mean(1), .375*P[U].sum(1)+.125*ge); val = np.zeros(n); np.add.at(val, U.ravel(), 1); su = np.zeros_like(P); np.add.at(su, U[:, 0], P[U[:, 1]]); np.add.at(su, U[:, 1], P[U[:, 0]]); be = np.where(val == 3, 3/16, 3/(8*np.maximum(val, 1))); R = P*(1-val*be)[:, None]+su*be[:, None]; rp = np.unique(U[rand]); R[rp] = P[rp]
    a, b, d = i[:m]+n, i[m:2*m]+n, i[2*m:]+n; F2 = np.concatenate([np.c_[F[:, 0], a, d], np.c_[F[:, 1], b, a], np.c_[F[:, 2], d, b], np.c_[a, b, d]]); return np.concatenate([R, Q]), F2, np.concatenate([S, S[U].mean(1)])
def stellung(G, N, beuge, daumen, spreiz=(0, 0, 0, 0)):
    T = {k: np.eye(4) for k in N}; quer = G['index-finger-phalanx-proximal']-G['pinky-finger-phalanx-proximal']; quer /= np.linalg.norm(quer)
    def um(o, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = o-R@o; return M
    for f, (g1, g2, g3), sp in zip(FI, beuge, spreiz):
        A = np.eye(4)
        for t, g in (('phalanx-proximal', g1), ('phalanx-intermediate', g2), ('phalanx-distal', g3)):
            R = dreh(quer, -g)
            if t == 'phalanx-proximal' and sp: R = R@dreh((0, 1, 0), sp)
            A = A@um(G[f'{f}-finger-{t}'], R); T[f'{f}-finger-{t}'] = A
        T[f'{f}-finger-tip'] = A
    la = G['thumb-phalanx-distal']-G['thumb-phalanx-proximal']; la = la/np.linalg.norm(la); ax = np.cross(la, (0, -1., 0)); ax /= np.linalg.norm(ax); q = np.cross(ax, la); ax = math.cos(math.radians(40))*ax+math.sin(math.radians(40))*q      # Daumen beugt schräg zur Handfläche
    A = um(G['thumb-metacarpal'], dreh((0, 0, 1), -daumen[0])@dreh(ax, daumen[1])); T['thumb-metacarpal'] = A
    for t, g in (('phalanx-proximal', daumen[2]), ('phalanx-distal', daumen[3])): A = A@um(G['thumb-'+t], dreh(ax, g)); T['thumb-'+t] = A
    T['thumb-tip'] = A; return T, ax
def hand(beuge=((62, 78, 48),)*4, daumen=(38, 14, 30, 28), spreiz=(0, 0, 0, 0), stufen=1, gross=1.):
    """beuge je Finger Grund-, Mittel-, Endgelenk in Grad; daumen = (Gegenstellung, Beugung Mittelhand, Grund-, Endgelenk). Liefert Punkte, Flächen, Farbstufe 0..1 (Falte..Knöchel), Nagel 0/1 im Rahmen der gestreckten Hand (Finger -Z, Handfläche -Y, Daumen +X) und Gelenke"""
    P, F, V, G, N = laden(); T, ax = stellung(G, N, beuge, daumen, spreiz); MT = np.stack([T[k] for k in N]); X = np.einsum('nk,kij->nij', V, MT)
    na = np.zeros(len(P))      # Nägel: Rückseite des letzten Gliedes
    for k in ('index-finger', 'middle-finger', 'ring-finger', 'pinky-finger', 'thumb'):
        d, e = G[k+'-phalanx-distal'], G[k+'-tip']; r = P-d; a = (e-d)/np.linalg.norm(e-d); s = r@a; hin = np.array([0, 1., 0]) if k != 'thumb' else np.cross(a, ax)*1.; hin = hin-a*(hin@a); hin /= np.linalg.norm(hin); nahe = V[:, [N.index(k+'-phalanx-distal'), N.index(k+'-tip')]].sum(1) > .6; na = np.maximum(na, nahe*(s > .35*np.linalg.norm(e-d))*(r@hin > .0035))
    kn = np.zeros(len(P)); 
    for f in FI: 
        for t, q in (('phalanx-proximal', .013), ('phalanx-intermediate', .010), ('phalanx-distal', .007)): kn = np.maximum(kn, np.exp(-(np.linalg.norm(P-G[f'{f}-finger-{t}']-[0, .008, 0], axis=1)/q)**2))
    P = np.einsum('nij,nj->ni', X[:, :3, :3], P)+X[:, :3, 3]; S = np.c_[kn, na]
    for _ in range(stufen): P, F, S = loop(P, F, S)
    n = np.zeros_like(P); g = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); [np.add.at(n, F[:, i], g) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); mi = P*0; z = np.zeros(len(P)); [(np.add.at(mi, E[:, i], P[E[:, 1-i]]), np.add.at(z, E[:, i], 1)) for i in (0, 1)]; hohl = ((mi/z[:, None]-P)*n).sum(1)/np.sqrt(np.maximum(((P[E[:, 0]]-P[E[:, 1]])**2).sum(1).mean(), 1e-9))
    for _ in range(3+stufen*2): q = hohl*z; [np.add.at(q, E[:, i], hohl[E[:, 1-i]]) for i in (0, 1)]; hohl = q/(2*z)
    ton = np.clip(.5-hohl*3.2+.35*S[:, 0], 0, 1); return P*gross, F, ton, S[:, 1], {k: (T[k]@np.r_[G[k], 1])[:3]*gross for k in N}, n
_merk = {}
def griff(neig=30, r=.0145, stufen=1, gross=1.):
    """Hand um einen Schaft vom Radius r: Gelenkwinkel so gesucht, dass alle Glieder am Schaft anliegen; neig = Schräge des Schaftes in der Hand (0 = quer). Liefert (P, F, ton, nagel, n, handgelenk) im Griffrahmen"""
    from scipy.optimize import minimize; P, F, V, G, N = laden(); q_ = G['index-finger-phalanx-proximal']-G['pinky-finger-phalanx-proximal']; q_ /= np.linalg.norm(q_); g = r/gross; kn = np.mean([G[f+'-finger-phalanx-proximal'] for f in FI], 0); c = kn+[0, -(g+.0125), -.004]; vo = np.array([0, 0, -1.]); vo -= q_*(vo@q_); vo /= np.linalg.norm(vo); q_ = math.cos(math.radians(neig))*q_+math.sin(math.radians(neig))*vo; ab = lambda p: np.linalg.norm(np.cross(p-c, q_))      # Schaft liegt schräg in der Hand
    if (g, neig) not in _merk:
        X = lambda T, k: (T[k]@np.r_[G[k], 1])[:3]; be = []
        for i, f in enumerate(FI):
            def zf(w, f=f, i=i): T = stellung(G, N, [tuple(w)]*4, (0, 0, 0, 0))[0]; return sum((ab(X(T, f'{f}-finger-{k}'))-g-d)**2 for k, d in (('phalanx-intermediate', .0095), ('phalanx-distal', .0082), ('tip', .0072)))*1e6+.0004*((w[0]-65)**2+(w[1]-80)**2+(w[2]-45)**2)
            be.append(tuple(minimize(zf, (65, 80, 45), method='Nelder-Mead', bounds=[(20, 95), (20, 110), (5, 85)]).x))
        T = stellung(G, N, be, (0, 0, 0, 0))[0]; vor = vo-q_*(vo@q_); vor /= np.linalg.norm(vor); innen = np.array([0, -1., 0]); ziel = c+innen*(g+.010+.012)+vor*.012+q_*.022; ziel2 = c+innen*(g+.011)*.96-vor*.012+q_*.034
        zd = lambda w: (np.sum((X(T := stellung(G, N, be, w)[0], 'thumb-tip')-ziel)**2)+.6*np.sum((X(T, 'thumb-phalanx-distal')-ziel2)**2))*1e6+.01*((w[0]-45)**2*.3+(w[1]-15)**2+(w[2]-25)**2+(w[3]-30)**2); _merk[g, neig] = be, min((minimize(zd, s0, method='Nelder-Mead', bounds=[(-20, 100), (-40, 50), (-10, 60), (-5, 75)], options=dict(maxiter=900)) for s0 in ((45, 15, 25, 30), (70, 0, 30, 40), (20, 30, 20, 30))), key=lambda e: e.fun).x; print('Griff', [tuple(int(v) for v in b) for b in be], 'Daumen', _merk[g, neig][1].round())
    be, da = _merk[g, neig]; P, F, t, na, G, n = hand(be, da, stufen=stufen, gross=gross); vor = vo-q_*(vo@q_); vor /= np.linalg.norm(vor); S = np.stack([vor, np.cross(q_, vor), q_]); return (P-c*gross)@S.T, F, t, na, n@S.T, (G['wrist']-c*gross)@S.T
