"""python voll-roh.py <Name_voll.npz | Name.fig> aus.roh : Bauformate der Figuren (Sunnive, Thessar: npz; Orvell, Tamrin: fig) für voll-bau.mjs lesbar machen.
aus.roh = Zeile JSON {punkte, dreiecke}, dann P N U (float32), J (uint8 x4), W (float32 x4), F (uint32). Meter, y nach oben, Blick nach +z."""
import sys, json, struct, numpy as np
ein, aus = sys.argv[1:3]
if ein.endswith('.npz'):
    z = np.load(ein); C = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], 'f4'); P, N, U, F = z['P'] @ C.T, z['N'] @ C.T, z['U'], z['F']; V = z['W']; J = np.argsort(-V, 1)[:, :4]; W = np.take_along_axis(V, J, 1)
else:
    b = open(ein, 'rb').read(); C = np.array([[0, -1, 0], [0, 0, 1], [1, 0, 0]], 'f4'); m, _, _, _ = struct.unpack_from('<4sIII', b); assert m == b'FIG1'; n, k = struct.unpack_from('<II', b, 16); o = 24; d = {}
    for key, c, t, w in (('P', n*3, '<f4', 3), ('J', n*3, '<f4', 3), ('W', n*3, '<f4', 3), ('F', k*3, '<i4', 1), ('U', k*6, '<f4', 2), ('N', k*9, '<f4', 3)): d[key] = np.frombuffer(b, t, c, o).reshape(-1, w); o += c*4
    ecke = d['F'].ravel(); key = np.c_[ecke, np.round(d['U']*16384), np.round(d['N']*127)].astype(np.int64); _, erst, F = np.unique(key, axis=0, return_index=True, return_inverse=True); F = F.reshape(-1, 3); v = ecke[erst]
    P, N, U = d['P'][v] @ C.T/100, d['N'][erst] @ C.T, d['U'][erst]; J = np.c_[d['J'][v], 0*v]; W = np.c_[d['W'][v], 0*v]
W = W/np.maximum(W.sum(1, keepdims=True), 1e-9); J = np.where(W > 0, J, 0); N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
g = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); um = ((g*N[F].sum(1)).sum(1) < 0).mean()
if um > .5: F = F[:, ::-1]
with open(aus, 'wb') as f:
    h = json.dumps(dict(punkte=len(P), dreiecke=len(F))).encode(); h += b' '*(127-len(h)) + b'\n'; f.write(h)
    for a, t in ((P, '<f4'), (N, '<f4'), (U, '<f4'), (J, 'u1'), (W, '<f4'), (F, '<u4')): f.write(np.ascontiguousarray(a).astype(t).tobytes())
print(ein, len(F), 'Dreiecke', len(P), 'Punkte, umgedreht %.2f' % um, P.min(0).round(2), P.max(0).round(2))
