"""gives the wide hanging sleeves of the Mourner two joints of their own (25 sleeveL, 26 sleeveR, both at the elbows), so that they hang down instead of turning with the forearm.
python sleeves.py IN.fig OUT.fig        (all detail levels; adds the two joints behind the 25 there are)"""
import sys, struct, json, numpy as np
AL, BL, AR, BR = (-.060, .290), (.040, .420), (-.085, -.240), (.030, -.350); ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
SIDE = {11: (25, AL, BL, [0, .35, .7, 1.], [1.60, 1.60, 1.70, 1.765]), 18: (26, AR, BR, [0, .4, 1.], [1.62, 1.60, 1.525])}      # as in fig_Mourner.py (vorhang)
BONE = {11: ((-.010, .340, 1.625), (.065, .462, 1.905)), 18: ((-.010, -.322, 1.585), (.095, -.462, 1.310))}
def share(P, b):
    n, A, B, l_, z_ = SIDE[b]; A, B = np.array(A), np.array(B); d = B - A; l = np.clip((P[:, :2] - A) @ d / (d @ d), 0, 1); zt = np.interp(l, l_, z_); a, e = map(np.array, BONE[b]); t = np.clip((P - a) @ (e - a) / ((e - a) @ (e - a)), 0, 1.1); r = np.linalg.norm(P - a - t[:, None] * (e - a), axis=1)
    return ss((zt - .01 - P[:, 2]) / .17) * ss((r - .035) / .035)
def split(P, J, W):
    """P in metres (x forward, y left, z up), J and W n x 3"""
    J = J.astype(int).copy(); W = W.astype(float).copy(); W5 = np.zeros((len(P), 27)); [np.add.at(W5, (np.arange(len(P)), J[:, k]), W[:, k]) for k in range(3)]
    for b in SIDE: s = share(P, b); W5[:, SIDE[b][0]] = W5[:, b] * s; W5[:, b] *= 1 - s
    o = np.argsort(-W5, 1)[:, :3]; w = np.take_along_axis(W5, o, 1); w[w < .004] = 0; w /= w.sum(1, keepdims=True); return np.where(w > 0, o, o[:, :1]), w
if __name__ == '__main__':
    b = open(sys.argv[1], 'rb').read(); m, nl, nb, nf = struct.unpack_from('<4sIII', b); assert m == b'FIG1' and nb == 25, nb; o = 16; out = [struct.pack('<4sIII', m, nl, 27, nf)]
    for _ in range(nl):
        n, k = struct.unpack_from('<II', b, o); out.append(b[o:o + 8]); o += 8; P, J, W = (np.frombuffer(b, '<f4', n * 3, o + i * n * 12).reshape(-1, 3) for i in range(3)); Q = P * (.01, -.01, .01); J2, W2 = split(Q, J, W); out += [P.tobytes(), J2.astype('<f4').tobytes(), W2.astype('<f4').tobytes()]; o += n * 36; r = k * (12 + 24 + 36); out.append(b[o:o + r]); o += r; print(n, 'points,', int((np.isin(J2, (25, 26)) & (W2 > .5)).any(1).sum()), 'in the sleeves')
    A = np.frombuffer(b, '<f4', nf * nb * 12, o).reshape(nf, nb, 12); assert o + nf * nb * 48 == len(b); out.append(np.concatenate([A, A[:, [11, 18]]], 1).tobytes()); open(sys.argv[2], 'wb').write(b''.join(out))
