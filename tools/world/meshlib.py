# Kleines Geometrie-Werkzeug (numpy). Ein Netz = dict mit pos,nor,uv,col(rgb Faktor, 1 = neutral, a = AO),mat(layer, glow, metall, wind),idx
import numpy as np, json, struct, gzip
CHEAP = False      # True: Steine ohne inneren Ring (halbe Dreieckszahl)
DRESSED, MASONRY, WOOD, METAL, CLOTH, BARK, DISC, ARM = range(8)
TILE = [2.5, 4.0, 1.6, 1.0, 1.2, 1.6, 1, 1]
R = np.random.default_rng(7)
def lin(h): h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
# mittlere Helligkeit der Bauteil-Texturen (linear), damit tint = Zielfarbe gilt
MEAN = [lin(x) for x in ('#8f8a80', '#7d786e', '#735c45', '#a6a39c', '#a8a399', '#5e5245', '#666460', '#6b6661')]
def tint(hexs, layer): return lin(hexs) / MEAN[layer]
def mesh(pos, nor, uv, col, idx, layer=0, glow=0, metal=0, wind=0):
    n = len(pos); col = np.broadcast_to(np.asarray(col, float), (n, len(np.atleast_1d(col)) if np.ndim(col) < 2 else np.shape(col)[1])).copy()
    if col.shape[1] == 3: col = np.c_[col, np.ones(n)]
    m = np.zeros((n, 4)); m[:, 0] = layer; m[:, 1] = glow; m[:, 2] = metal; m[:, 3] = wind
    return dict(pos=np.asarray(pos, float), nor=np.asarray(nor, float), uv=np.asarray(uv, float), col=col, mat=m, idx=np.asarray(idx, int).reshape(-1, 3))
def join(ms):
    ms = [m for m in ms if m is not None and len(m['idx'])]; o = 0; ix = []
    for m in ms: ix.append(m['idx'] + o); o += len(m['pos'])
    r = {k: np.concatenate([m[k] for m in ms]) for k in ('pos', 'nor', 'uv', 'col', 'mat')}; r['idx'] = np.concatenate(ix); return r
def rotm(rx=0, ry=0, rz=0):
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def xf(m, t=(0, 0, 0), ry=0, rx=0, rz=0, s=1):
    A = rotm(rx, ry, rz); s = np.broadcast_to(s, 3); r = dict(m); r['pos'] = (m['pos'] * s) @ A.T + np.asarray(t, float); n = (m['nor'] / s) @ A.T; r['nor'] = n / np.linalg.norm(n, axis=1, keepdims=True); return r
def fnormals(pos, idx):
    a, b, c = pos[idx[:, 0]], pos[idx[:, 1]], pos[idx[:, 2]]; f = np.cross(b - a, c - a); n = np.zeros_like(pos)
    for k in range(3): np.add.at(n, idx[:, k], f)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def block(sx, sy, sz, bev=.04, jit=.0, col=(1, 1, 1), layer=DRESSED, base=False, taper=0., edge=1.28, metal=0, glow=0, grain=None):
    """Abgefaster Stein. Ursprung = Mitte unten. Kanten heller (abgerieben). base=False laesst die Unterseite weg."""
    hx, hz = sx / 2, sz / 2; bev = min(bev, sx * .3, sy * .3, sz * .3); inn = min(max(bev * 1.6, .03), min(sx, sy, sz) * .2)
    J = R.normal(size=(8, 3)) * jit; tw = 1 + R.normal() * .06; col = np.asarray(col, float) * tw; off = R.random(2) * 4; P, N, U, C, I = [], [], [], [], []
    corner = {}
    for i in range(8): corner[i] = np.array([hx if i & 1 else -hx, sy if i & 2 else 0, hz if i & 4 else -hz])
    faces = [(0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)]; ring = {}; T = TILE[layer]
    for ax, sg in faces:
        if ax == 1 and sg < 0 and not base: continue
        u, v = [(2, 1), (0, 2), (0, 1)][ax]; n = np.zeros(3); n[ax] = sg; o = len(P)
        for lvl in ((0,) if CHEAP else (0, 1)):
            for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = np.zeros(3); k[ax] = sg; k[u] = a; k[v] = b; ci = (1 if k[0] > 0 else 0) | (2 if k[1] > 0 else 0) | (4 if k[2] > 0 else 0); p = corner[ci] + J[ci]; tp = 1 - taper * (1 if k[1] > 0 else 0); p = p * np.array([tp, 1, tp])
                q = p.copy(); ins = bev + (inn if lvl else 0); q[u] -= a * ins; q[v] -= b * ins; P.append(q); N.append(n if lvl else n + .0 * k)
                uu, vv = (q[u], q[v] + (abs(q[ax]) if taper > .2 and ax != 1 else 0)); uu, vv = (vv, uu) if grain == 'v' else (uu, vv); U.append((uu / T + off[0], vv / T + off[1])); C.append(col * (1 if lvl else 1.06 if CHEAP else edge)); 
                if not lvl: ring[(ax, sg, ci)] = len(P) - 1
        q = [(4, 5, 6), (4, 6, 7)] + [t for e in range(4) for t in ((e, (e + 1) % 4, 4 + (e + 1) % 4), (e, 4 + (e + 1) % 4, 4 + e))]
        g_ = np.cross(P[o + 1] - P[o], P[o + 2] - P[o]); s0 = g_ @ n > 0; g_ = g_ / (np.linalg.norm(g_) + 1e-12) * (1 if s0 else -1)
        for a_ in range(o, len(P)): N[a_] = g_
        if CHEAP: q = [(0, 1, 2), (0, 2, 3)]
        for t in q: I.append([o + x for x in (t if s0 else t[::-1])])
    def tri(a, b, c):
        pa, pb, pc = P[a], P[b], P[c]; g = np.cross(pb - pa, pc - pa); I.append([a, b, c] if g @ (N[a] + N[b] + N[c]) > 0 else [a, c, b])
    for ax in range(3):       # Kanten parallel zu ax
        o1, o2 = [k for k in range(3) if k != ax]
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                def cid(e): k = {ax: e, o1: s1, o2: s2}; return (1 if k[0] > 0 else 0) | (2 if k[1] > 0 else 0) | (4 if k[2] > 0 else 0)
                try: a, b, c, d = ring[(o1, s1, cid(-1))], ring[(o1, s1, cid(1))], ring[(o2, s2, cid(1))], ring[(o2, s2, cid(-1))]
                except KeyError: continue
                tri(a, b, c); tri(a, c, d)
    for ci in range(8):
        try: tri(*[ring[(ax, 1 if ci >> ax & 1 else -1, ci)] for ax in range(3)])
        except KeyError: pass
    return mesh(P, N, U, C, I, layer, glow, metal)
def grid_faces(nu, nv, wrap=False, flip=False):
    i = np.arange(nu - (0 if wrap else 1)); j = np.arange(nv - 1); A, B = np.meshgrid(i, j, indexing='ij'); a = A * nv + B; b = ((A + 1) % nu) * nv + B
    q = np.stack([a, b, b + 1, a, b + 1, a + 1], -1).reshape(-1, 3); return q[:, ::-1] if flip else q
def lathe(prof, seg=24, col=(1, 1, 1), layer=DRESSED, hard=30, uvs=None, wob=0, metal=0, glow=0, a0=0, a1=2 * np.pi):
    """prof: [(r,y),...] von unten nach oben; harte Kanten werden getrennt"""
    ms = []; T = TILE[layer]; prof = np.asarray(prof, float); d = np.diff(prof, axis=0); L = np.linalg.norm(d, axis=1); an = np.degrees(np.arctan2(d[:, 1], d[:, 0])); st = [0]
    for k in range(1, len(d)):
        if abs((an[k] - an[k - 1] + 180) % 360 - 180) > hard: st.append(k)
    st.append(len(d)); full = abs(a1 - a0 - 2 * np.pi) < 1e-6; off = R.random(2); Rm = prof[:, 0].max()
    for a, b in zip(st[:-1], st[1:]):
        pr = prof[a:b + 1]; t = np.linspace(a0, a1, seg + 1); nn = np.c_[d[a:b, 1], -d[a:b, 0]] / np.maximum(L[a:b, None], 1e-9); pn = np.zeros_like(pr); pn[:-1] += nn; pn[1:] += nn; pn /= np.maximum(np.linalg.norm(pn, axis=1, keepdims=True), 1e-9)
        w = 1 + (R.normal(size=seg + 1) * wob); w[-1] = w[0] if full else w[-1]; ct, sn = np.cos(t), np.sin(t)
        P = np.stack([np.outer(ct * w, pr[:, 0]), np.tile(pr[:, 1], (seg + 1, 1)), np.outer(sn * w, pr[:, 0])], -1).reshape(-1, 3); Nn = np.stack([np.outer(ct, pn[:, 0]), np.tile(pn[:, 1], (seg + 1, 1)), np.outer(sn, pn[:, 0])], -1).reshape(-1, 3)
        ln = np.r_[0, np.cumsum(L)][a:b + 1]; rep = max(1, round(2 * np.pi * Rm / T)); U = np.stack([np.repeat(t[:, None] / (2 * np.pi) * rep, len(pr), 1), np.tile(ln / T, (seg + 1, 1))], -1).reshape(-1, 2) + off
        ms.append(mesh(P, Nn, U, col, grid_faces(seg + 1, len(pr), flip=True), layer, glow, metal))
    return join(ms)
def tube(path, rad, seg=7, col=(1, 1, 1), layer=BARK, metal=0, cap=False, glow=0, vs=1.0):
    path = np.asarray(path, float); rad = np.broadcast_to(rad, len(path)); t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; up = np.array([0, 1, 0.]) if abs(t[0, 1]) < .9 else np.array([1., 0, 0]); P, N, U = [], [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; T = TILE[layer]; u = np.cross(up, t[0]); off = R.random()
    for k in range(len(path)):
        u = u - (u @ t[k]) * t[k]; u /= np.linalg.norm(u) + 1e-9; v = np.cross(t[k], u)
        for a in range(seg + 1):
            an = a / seg * 2 * np.pi; n = np.cos(an) * u + np.sin(an) * v; P.append(path[k] + n * rad[k]); N.append(n); U.append((a / seg * max(1, round(2 * np.pi * rad.max() / T)) + off, L[k] / T * vs + off))
    I = []
    for k in range(len(path) - 1):
        for a in range(seg): p = k * (seg + 1) + a; q = p + seg + 1; I += [[p, p + 1, q + 1], [p, q + 1, q]]
    U = np.array(U); U = U[:, ::-1] if layer == WOOD else U
    m = mesh(P, N, U, col, I, layer, glow, metal)
    if cap:
        o = len(path) - 1; ring = np.array(P[-(seg + 1):]); c = path[-1]; cp = np.vstack([ring, c]); m = join([m, mesh(cp, np.tile(t[-1], (len(cp), 1)), cp[:, [0, 2]] / T, np.asarray(col) * 1.15, [[a, a + 1, seg + 1] for a in range(seg)], layer, glow, metal)])
    return m
def sheet(P, nu, nv, col, layer=CLOTH, wind=0, uv=None):
    P = np.asarray(P, float).reshape(-1, 3); I = grid_faces(nu, nv); n = fnormals(P, I); a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); u = np.stack([a, b], -1).reshape(-1, 2) if uv is None else uv
    return mesh(P, n, u, col, I, layer, wind=wind)
def with_ao(m, bv, dist=2.0, rays=28, lo=.18, power=1.15, eps=.03):
    from mathutils import Vector
    g = np.random.default_rng(3); d = g.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); key = np.round(np.c_[m['pos'] * 40, m['nor'] * 3]).astype(int); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); ao = np.zeros(len(first))
    for k, v in enumerate(first):
        n = m['nor'][v]; o = Vector(m['pos'][v] + n * eps); h = 0; w = 0
        dd = d * np.sign(d @ n)[:, None]; dd = dd + n * .45
        for q in dd:
            r = bv.ray_cast(o, Vector(q), dist); w += 1
            if r[0] is not None: h += 1 - r[3] / dist * .8
        ao[k] = 1 - h / w
    m = dict(m); c = m['col'].copy(); c[:, 3] *= lo + (1 - lo) * np.clip(ao[inv], 0, 1) ** power; m['col'] = c; return m
def bvh(ms):
    from mathutils.bvhtree import BVHTree
    j = join(ms); return BVHTree.FromPolygons([tuple(p) for p in j['pos']], [tuple(map(int, t)) for t in j['idx']])
def save(path, meshes, extra):
    """Kopf (JSON) + Daten: pos u16*3 (bbox), nor i8*3+pad, uv u16*2 (Skala), col u8*4 (128 = 1.0), mat u8*4, idx u16/u32"""
    head = {'meshes': {}, **extra}; blob = b''
    def put(a):
        nonlocal blob; a = a.T if a.ndim > 1 else a
        if a.ndim == 2 and a.dtype.itemsize == 2: d = np.diff(a.astype(int), axis=1, prepend=0) & 65535; a = d.astype('<u2'); a = np.stack([a & 255, a >> 8]).astype('u1')
        elif a.ndim == 1: d = np.diff(a.astype(np.int64), prepend=0); d = np.where(d < 0, -2 * d - 1, 2 * d).astype('<u4'); a = np.stack([(d >> 8 * k) & 255 for k in range(3)]).astype('u1')
        else: a = np.diff(a.astype(int), axis=1, prepend=0).astype('u1')
        blob += b'\0' * (-len(blob) % 4); o = len(blob); blob += a.tobytes(); return o
    tot = 0
    for name, m in meshes.items():
        lo, hi = m['pos'].min(0), m['pos'].max(0); sz = np.maximum(hi - lo, 1e-6); uv = m['uv']; base = np.floor(uv.min(0)); uv = uv - base; us = max(uv.max() / 65535, 1e-9); nv = len(m['pos']); tot += len(m['idx'])
        head['meshes'][name] = dict(nv=nv, ni=m['idx'].size, lo=lo.round(5).tolist(), sz=sz.round(5).tolist(), us=us, big=nv > 65535,
            p=put(np.round((m['pos'] - lo) / sz * 65535).astype('<u2')), n=put(np.c_[np.round(np.clip(m['nor'], -1, 1) * 127), np.zeros(nv)].astype('i1')), u=put(np.round(uv / us).astype('<u2')),
            c=put(np.clip(np.round(m['col'] * [128, 128, 128, 255]), 0, 255).astype('u1')), m=put(np.clip(np.round(m['mat']), 0, 255).astype('u1')), i=put(m['idx'].ravel().astype('<u4' if nv > 65535 else '<u2')))
        print(f"{name:14s} {nv:7d} v {len(m['idx']):7d} t")
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); z = gzip.compress(struct.pack('<I', len(h)) + h + blob, 9, mtime=0); open(path, 'wb').write(z); print('summe', tot, 'bytes', len(z))
