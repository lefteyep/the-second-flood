"""kit.char: Character = body + rig + parts + materials -> low poly, UV atlas, bake, GLB."""
import numpy as np, time, os, json
import bpy, bmesh
from scipy import ndimage
from scipy.spatial import cKDTree
from .core import *
from . import mats as M, rig as R_, glb, view
from .part import Part

LOGT = [time.time()]
def log(*a): t = time.time(); print(f'[{t - LOGT[0]:6.1f}s]', *a, flush=True)

# ------------------------------------------------------------------ bpy helpers
def _obj(m, name='t', uv=False): return view.to_bpy(m, name)
def decimate(m, tris, keep=None):
    "collapse decimation; keep = per vertex importance (1 normal, 3 = keep three times the density)"
    if len(m.F) <= tris: return m.copy()
    q = Mesh(m.V, m.F); o = _obj(q)
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / len(m.F); d.use_collapse_triangulate = True
    if keep is not None: g = o.vertex_groups.new(name='k'); w = 1 / np.maximum(keep, 1e-3); w = w / w.max(); qn = np.round(w * 20).astype(int); [g.add(np.flatnonzero(qn == v).tolist(), v / 20, 'REPLACE') for v in np.unique(qn)]; d.vertex_group = 'k'; d.vertex_group_factor = 1.
    r = _read(o); _del(o); return r
def _read(o, uv=False):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', F); r = Mesh(V.reshape(-1, 3), F.reshape(-1, 3))
    if uv: L = np.empty(len(F), np.int32); me.loop_triangles.foreach_get('loops', L); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', u); r.UV = u.reshape(-1, 2)[L].reshape(-1, 3, 2).astype(float); r.chart = np.zeros(len(r.F), int)
    e.to_mesh_clear(); return r
def _del(o): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
def _active(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def unwrap(m, smin=.02, zone=None, zdens=None):
    """automatic charts: faces grouped by direction, small groups melted into their neighbours, every chart relaxed; result in metres.
    Gives few, large islands (smart project makes hundreds of slivers on sculpted bodies)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F = m.F; n = len(F); a = m.V[F]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ar = np.linalg.norm(fn, axis=1) / 2 + 1e-12; fu = fn / ar[:, None] / 2
    _, inv = np.unique(np.round(m.V / 1e-5).astype(np.int64), axis=0, return_inverse=True); G = inv.ravel()[F]; e = np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), 1); fi = np.tile(np.arange(n), 3); L = np.linalg.norm(np.concatenate([a[:, 1] - a[:, 0], a[:, 2] - a[:, 1], a[:, 0] - a[:, 2]]), axis=1); key = e[:, 0].astype(np.int64) * (G.max() + 1) + e[:, 1]; o = np.argsort(key, kind='stable'); same = key[o][1:] == key[o][:-1]; i0, i1 = fi[o][:-1][same], fi[o][1:][same]; el = L[o][:-1][same]
    A_ = coo_matrix((np.r_[el, el], (np.r_[i0, i1], np.r_[i1, i0])), (n, n)).tocsr(); N = fn.copy()
    for _ in range(4): N = N * .5 + (A_ @ unit(N)) * np.median(ar) / max(np.median(el), 1e-9) * .4
    N = unit(N); D = np.concatenate([np.eye(3), -np.eye(3)]); lab = (N @ D.T * [1, 1, .92, 1, 1, .92]).argmax(1); zone = np.zeros(n, int) if zone is None else zone; lab = lab + 6 * zone; same_z = zone[i0] == zone[i1]; i0, i1, el = i0[same_z], i1[same_z], el[same_z]
    def comps(l): k = l[i0] == l[i1]; return connected_components(coo_matrix((np.ones(k.sum()), (i0[k], i1[k])), (n, n)), False)
    nc, c = comps(lab); tot = ar.sum(); whole = connected_components(coo_matrix((np.ones(len(i0)), (i0, i1)), (n, n)), False)[1]
    for _ in range(3000):
        area = np.bincount(c, ar, nc); cnt = np.bincount(c, minlength=nc); k = c[i0] != c[i1]
        if not k.any(): break
        B = coo_matrix((np.r_[el[k], el[k]], (np.r_[c[i0[k]], c[i1[k]]], np.r_[c[i1[k]], c[i0[k]]])), (nc, nc)).tocsr(); B.sum_duplicates(); mn = np.stack([np.bincount(c, fn[:, q], nc) for q in range(3)], 1); un = unit(mn); small = np.flatnonzero((area < smin * tot) | (cnt < 6)); done = False
        for q in small[np.argsort(area[small])]:
            nb = B.indices[B.indptr[q]:B.indptr[q + 1]]; w = B.data[B.indptr[q]:B.indptr[q + 1]]
            if len(nb) == 0: continue
            t = nb[np.argmax(w * (1.2 + un[nb] @ un[q]))]; c[c == q] = t; done = True; break
        if not done: break
        _, c = np.unique(c, return_inverse=True); nc = c.max() + 1
    for it in range(5):
        q = Mesh(m.V, F); o = _obj(q); _active(o); me = o.data; me.uv_layers.new(name='UVMap'); bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        for ed in bm.edges:
            f = ed.link_faces; ed.seam = bool(len(f) != 2 or c[f[0].index] != c[f[1].index])
        bm.to_mesh(me); bm.free(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); r = _read(o, True); _del(o)
        # charts that collapsed (long tubes, horns, tusks) are cut again: across their length or in two half shells
        a = r.UV; fa = .5 * np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])); nc = c.max() + 1; k = fa / ar; cut = 0; ctr = m.V[F].mean(1); med = np.median(k)
        for q in range(nc):
            f = np.flatnonzero(c == q)
            if len(f) < 12 or it == 4: continue
            w = ar[f]; lo = w[k[f] < .16 * max(med, np.average(k[f], weights=w))].sum() / w.sum()
            if lo < .06: continue
            x = ctr[f] - np.average(ctr[f], 0, w); ev, U = np.linalg.eigh((x * w[:, None]).T @ x); mn = np.abs((fu[f] * w[:, None]).sum(0) / w.sum()); shell = np.linalg.norm(mn) < .45
            if shell and it % 2 == 0: d = fu[f] @ U[:, 0]; g = d > 0
            else: g = x @ U[:, 2] > 0
            if 3 < g.sum() < len(f) - 3: c[f[g]] = c.max() + 1; cut += 1
        if not cut: break
        k_ = c[i0] == c[i1]; c = connected_components(coo_matrix((np.ones(k_.sum()), (i0[k_], i1[k_])), (n, n)), False)[1]
    a = r.UV; ua = .5 * np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])).sum(); r.UV *= np.sqrt(r.area().sum() / max(ua, 1e-12))
    if zdens is not None: r.UV *= np.asarray(zdens, float)[zone][:, None, None]
    return r

def corner_normals(V, F, deg=52., merge=float(os.environ.get('KIT_MERGE', 20))):
    "smooth normals split at hard edges; returns (m,3,3)"
    _, inv = np.unique(np.round(V / 1e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; a = V[F]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ar = np.linalg.norm(fn, axis=1); fu = unit(fn); e = [unit(a[:, (i + 1) % 3] - a[:, i]) for i in range(3)]; ang = np.stack([np.arccos(np.clip(-(e[i] * e[(i + 2) % 3]).sum(1), -1, 1)) for i in range(3)], 1) * np.minimum(ar / (np.median(ar) + 1e-12), 1.)[:, None] ** .5 + 1e-6
    ci = G.ravel(); f = np.repeat(np.arange(len(F)), 3); o = np.argsort(ci, kind='stable'); s = ci[o]; st = np.searchsorted(s, np.arange(inv.max() + 1)); cnt = np.bincount(s, minlength=inv.max() + 1); k = cnt[ci]; src = np.repeat(np.arange(len(ci)), k); off = np.arange(len(src)) - np.repeat(np.cumsum(k) - k, k); dst = o[st[ci[src]] + off]; w = (fu[f[src]] * fu[f[dst]]).sum(1) > np.cos(np.radians(deg)); N = np.zeros((len(ci), 3)); wt = ang.ravel()[dst] * w
    for c in range(3): N[:, c] = np.bincount(src, fu[f[dst], c] * wt, len(ci))
    return _merge_normals(ci, unit(N), merge).reshape(-1, 3, 3)
def _merge_normals(g, N, deg):
    "corners of one point whose normals differ by less than deg share one normal: far fewer vertices in the file.  Runs before the bake, so the normal map stays exact"
    lab = np.full(len(g), -1); cs = np.cos(np.radians(deg)); nx = 0
    for _ in range(8):
        r = np.flatnonzero(lab < 0)
        if not len(r): break
        u, i, inv = np.unique(g[r], return_index=True, return_inverse=True); rep = N[r[i]][inv]; k = (N[r] * rep).sum(1) > cs; lab[r[k]] = nx + inv[k]; nx += len(u)
    r = np.flatnonzero(lab < 0); lab[r] = nx + np.arange(len(r)); M_ = np.stack([np.bincount(lab, N[:, c], lab.max() + 1) for c in range(3)], 1); return unit(M_)[lab]

def raster(UV, W):
    "UV (m,3,2) in 0..1 -> face index image and barycentrics; faces listed first win.  Row 0 = v 0"
    I = np.full((W, W), -1, np.int32); B = np.zeros((W, W, 2), np.float32); U = UV * W - .5
    for f in range(len(U) - 1, -1, -1):
        a, b, c = U[f]; x0 = max(int(np.ceil(min(a[0], b[0], c[0]) - 1e-4)), 0); x1 = min(int(np.floor(max(a[0], b[0], c[0]) + 1e-4)), W - 1); y0 = max(int(np.ceil(min(a[1], b[1], c[1]) - 1e-4)), 0); y1 = min(int(np.floor(max(a[1], b[1], c[1]) + 1e-4)), W - 1)
        if x1 < x0 or y1 < y0: continue
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        x = np.arange(x0, x1 + 1) - a[0]; y = (np.arange(y0, y1 + 1) - a[1])[:, None]; w1 = (x * (c[1] - a[1]) - y * (c[0] - a[0])) / d; w2 = (y * (b[0] - a[0]) - x * (b[1] - a[1])) / d; m = (w1 >= -1e-4) & (w2 >= -1e-4) & (w1 + w2 <= 1.0001)
        I[y0:y1 + 1, x0:x1 + 1][m] = f; q = B[y0:y1 + 1, x0:x1 + 1]; q[..., 0][m] = w1[m]; q[..., 1][m] = w2[m]
    return I, B

class Ctx: pass
class Character:
    def __init__(s, name, body=None, rig=None, height=None, draft=False, tex=1024, team='#3F7BE0', gradient=(.90, 1.06), shades=1.):
        s.name = name; s.body = body; s.rig = rig or (R_.humanoid(body) if body is not None else R_.Rig()); s.parts = []; s.mats = {}; s.draft = draft; s.tex = tex; s.team = team; s.gradient = gradient; s.H = height or (body.H if body is not None else 1.8); s.alias = {}; s.meta = {}; s.lift = np.zeros(3); s.Hz = None; s.quad = None; s.sz = 1.; s.prefixes = []; s.subs = []; view.reset(); LOGT[0] = time.time()
    def mat(s, fn, **k):
        "registers a material, returns its id.  fn = name in kit.mats or your own function(c, **k)"
        i = len(s.mats) + 1; s.mats[i] = (M.FN[fn] if isinstance(fn, str) else fn, k); return i
    def add(s, *ps):
        for p in ps:
            if isinstance(p, (list, tuple)): s.add(*p)
            elif p is not None: s.parts.append(p)
        return ps[0] if len(ps) == 1 else ps
    def tuck(s, inner, outer, gap=.010, reach=.035):
        """pushes the surface of the inner parts below the outer ones, so that nothing pokes through (high poly now, low poly again after decimation).
        inner/outer = part names, 'name*' prefixes, or lists of them"""
        if not hasattr(s, '_tucks'): s._tucks = []
        s._tucks.append((inner, outer, gap, reach)); s._tuck(inner, outer, gap, reach, False); return s
    def pick(s, q): return [p for p in s.parts if any(p.name == n or n.endswith('*') and p.name.startswith(n[:-1]) for n in ([q] if isinstance(q, str) else q))]
    def _tuck(s, inner, outer, gap, reach, low):
        V = []; N = []
        for p in s.pick(outer):
            if not low: h = p.hi; k = np.ones(len(h.V), bool) if 'under' not in h.at else h.at['under'] < .5; V.append(h.V[k]); N.append(h.N[k])
            else:
                h = p.lo; a = h.V[h.F]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; k = np.arange(len(h.F)) if 'under' not in h.at else np.flatnonzero(h.at['under'][h.F].max(1) < .5); m = np.maximum((ar[k] / .009 ** 2).astype(int), 2); i = np.repeat(k, m); g = np.random.default_rng(0).random((len(i), 2)); f = g.sum(1) > 1; g[f] = 1 - g[f]; V.append(a[i, 0] + (a[i, 1] - a[i, 0]) * g[:, :1] + (a[i, 2] - a[i, 0]) * g[:, 1:]); N.append(unit(n)[i])
        if not V: return
        V = np.concatenate(V); N = np.concatenate(N); T = cKDTree(V)
        for p in s.pick(inner):
            m = p.lo if low else p.hi
            if m is None: continue
            if not low and not hasattr(p, '_c0'): k_ = s.H / 1.8; p._c0 = curvatures(p.hi, .0045 * k_, .022 * k_)
            A_ = None
            for it in range(3):
                d, j = T.query(m.V, k=4, distance_upper_bound=reach); ok = np.isfinite(d[:, 0])
                if not ok.any(): break
                fin = np.isfinite(d[ok]); jj = np.where(fin, j[ok], j[ok][:, :1]); w = 1 / (np.where(fin, d[ok], 9) + .002) ** 2; w /= w.sum(1, keepdims=True); n = unit((N[jj] * w[..., None]).sum(1)); q = (V[jj] * w[..., None]).sum(1); sd = ((m.V[ok] - q) * n).sum(1); lat = np.linalg.norm(m.V[ok] - q - n * sd[:, None], axis=1); push = np.minimum(0, -gap - sd) * (lat < .020) * (sd > -.05); bd = getattr(p, 'body', None) or s.body
                if bd is not None and isinstance(p.bind, str) and p.bind == 'skin' and not getattr(bd, 'twin', None): push = push * (m.V[ok][:, 2] < bd.h(0, 0, -.03)[2])      # collars never dent the chin
                D = np.zeros_like(m.V); D[ok] = n * push[:, None]
                if it == 0:     # soft borders: the dent fades out over some centimetres instead of stepping at the rim of the plate
                    A_ = adj(m.F, len(m.V)) if A_ is None else A_; e = np.median(np.linalg.norm(m.V[m.F[:, 0]] - m.V[m.F[:, 1]], axis=1)); B = D.copy()
                    for _ in range(int(np.clip((.016 / e) ** 2, 1, 40))): B = .5 * B + .5 * (A_ @ B)
                    B = np.where((np.linalg.norm(B, axis=1) > np.linalg.norm(D, axis=1))[:, None], B, D); D = B
                m.V = m.V + D
            m._N = None
    # ------------------------------------------------------------ low poly
    def lowpoly(s):
        for p in s.parts:
            if p.lo is None:
                src = getattr(p, 'src', None) or p.hi; src = src if len(src.F) < 90000 else decimate(src, 90000)
                bd = getattr(p, 'body', None) or s.body
                if isinstance(p.bind, str) and p.bind == 'skin' and bd is not None: src = _calm(src, bd)
                p.lo = decimate(src, int(p.tris * (1.3 if p.keep == 'cull' else 1)), p.weight(src.V) if hasattr(p, 'weight') else None); p._auto = True
        for t in getattr(s, '_tucks', []): s._tuck(*t, True)
        cull = [p for p in s.parts if p.keep != 'all' and not p.held]
        if cull:
            from mathutils.bvhtree import BVHTree; from mathutils import Vector
            J = join([Mesh(p.lo.V, p.lo.F) for p in s.parts]); gr = sorted({p.group for p in s.parts}); Tg = {g_: (lambda Q: BVHTree.FromPolygons(Q.V.tolist(), Q.F.tolist()))(join([Mesh(p.lo.V, p.lo.F) for p in s.parts if p.group == g_])) for g_ in gr}; g = np.random.default_rng(2); D = unit(g.normal(size=(34, 3)))
            def occ(p):     # the skin never hides itself: an arm only covers the ribs in the bind pose
                if not (isinstance(p.bind, str) and p.bind.startswith('skin')): return Tg[p.group]
                q = join([Mesh(o.lo.V, o.lo.F) for o in s.parts if o is not p and not o.held and o.group == p.group] or [Mesh(np.zeros((3, 3)), np.array([[0, 1, 2]]))]); return BVHTree.FromPolygons(q.V.tolist(), q.F.tolist()) if q is not None else None
            for p in cull:
                T = occ(p)
                if T is None: continue
                m = p.lo; fn = unit(np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])); hid = np.ones(len(m.F), bool)
                for i, f in enumerate(m.F):
                    a = m.V[f]; n = fn[i]
                    for w in ((1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
                        q = Vector(w @ a + n * .0015)
                        for d in D:
                            if d @ n < .15: d = d + n * (.3 - 2 * (d @ n)) if d @ n < 0 else d
                            if T.ray_cast(q, Vector(d), .14)[0] is None: hid[i] = False; break
                        if not hid[i]: break
                if isinstance(p.bind, str) and p.bind.startswith('skin'):
                    for _ in range(1): vis = np.zeros(len(m.V), bool); vis[m.F[~hid]] = True; hid &= ~vis[m.F].any(1)      # joints bend: keep a hidden margin
                m.F = m.F[~hid]; m._N = None
                if m.UV is not None: m.UV = m.UV[~hid]; m.chart = m.chart[~hid]
                if p.keep == 'cull': u = np.unique(m.F); ix = np.full(len(m.V), 0); ix[u] = np.arange(len(u)); q = Mesh(m.V[u], ix[m.F]); p.lo = decimate(q, p.tris, p.weight(q.V) if hasattr(p, 'weight') else None) if len(q.F) > p.tris else q
        for p in s.parts:
            if p.lo.UV is None:
                z = getattr(p, 'zones', None)
                if z: q = p.lo.V[p.lo.F].mean(1); zi = np.zeros(len(q), int); [zi.__setitem__(fn(q), i + 1) for i, (fn, _) in enumerate(z)]; p.lo = unwrap(p.lo, zone=zi, zdens=[1.] + [d for _, d in z])
                else: p.lo = unwrap(p.lo)
            p.lo.V = np.asarray(p.lo.V, float)
        log('low poly', sum(len(p.lo.F) for p in s.parts), 'tris:', ' '.join(f'{p.name}={len(p.lo.F)}' for p in s.parts))
    def layout(s):
        "one mesh, density weighted, packed by Blender"
        UV = []; zt = s.H
        for p in s.parts:
            z = p.lo.V[:, 2].mean() if not p.held else .5 * zt; z = z + s.lift[2] if not p.held else z; zt = s.Hz or s.H; k = p.dens * (1 + .30 * sstep(.62, .86, z / zt) - .18 * sstep(.35, .1, z / zt)); UV.append(p.lo.UV * k)
        m = join([Mesh(p.lo.V, p.lo.F) for p in s.parts]); m.UV = np.concatenate(UV); s.part_f = np.concatenate([np.full(len(p.lo.F), i) for i, p in enumerate(s.parts)]); s.part_v = np.concatenate([np.full(len(p.lo.V), i) for i, p in enumerate(s.parts)])
        # faces that share texels (backs) must stay stacked: pack fronts only, then copy the island transform
        dup = np.concatenate([np.zeros(len(p.lo.F), bool) if getattr(p, '_auto', False) else _dups(p.lo) for p in s.parts]); fr = np.flatnonzero(~dup); q = Mesh(m.V, m.F[fr]); q.UV = m.UV[fr]; q.V = q.V[q.F].reshape(-1, 3); q.F = np.arange(len(fr) * 3).reshape(-1, 3)
        o = _obj(q); _active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        # islands need shared uv corners, geometry is split -> weld in uv space by merging equal (pos, uv) corners
        bpy.ops.object.mode_set(mode='OBJECT'); _del(o); key = np.c_[np.round(m.V[m.F[fr]].reshape(-1, 3) / 1e-5), np.round(q.UV.reshape(-1, 2) / 1e-5), np.repeat(s.part_f[fr], 3)].astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); w = Mesh(q.V[ix], inv.reshape(-1, 3)); w.UV = q.UV; good = (w.F[:, 0] != w.F[:, 1]) & (w.F[:, 1] != w.F[:, 2]) & (w.F[:, 0] != w.F[:, 2])
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        n = len(w.V); m_ = len(w.F); ok_ = good & (np.abs((w.UV[:, 1, 0] - w.UV[:, 0, 0]) * (w.UV[:, 2, 1] - w.UV[:, 0, 1]) - (w.UV[:, 1, 1] - w.UV[:, 0, 1]) * (w.UV[:, 2, 0] - w.UV[:, 0, 0])) > 1e-9); good = ok_; e = np.sort(np.concatenate([w.F[:, [0, 1]], w.F[:, [1, 2]], w.F[:, [2, 0]]]), 1); fi = np.tile(np.arange(m_), 3); k_ = good[fi]; key = e[:, 0].astype(np.int64) * n + e[:, 1]; q_ = np.flatnonzero(k_); q_ = q_[np.argsort(key[q_], kind='stable')]; same = key[q_][1:] == key[q_][:-1]; i0, i1 = fi[q_][:-1][same], fi[q_][1:][same]      # islands = faces joined by edges, like the packer sees them
        lab = connected_components(coo_matrix((np.ones(len(i0)), (i0, i1)), (m_, m_)), False)[1]; vl = np.full(n, -1); vl[w.F[good].ravel()] = np.repeat(lab[good], 3); lab[~good] = vl[w.F[~good]].max(1)
        # one proxy quad per island is enough for the packer?  no: real shapes pack tighter
        w2 = Mesh(np.c_[w.UV.reshape(-1, 2)[ix_first(inv, n)], np.zeros(n)], w.F[good]); w2.UV = w.UV[good]
        def pack(shape):
            o = _obj(w2); _active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=(3.4 / s.tex), shape_method=shape, merge_overlap=False); bpy.ops.object.mode_set(mode='OBJECT'); r = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers.active.data.foreach_get('uv', r); _del(o); r = r.reshape(-1, 3, 2).astype(float)
            new = np.zeros((len(fr), 3, 2)); new[good] = r; X_ = {}
            for l in np.unique(lab[good]):        # similarity transform per island (robust for degenerate faces and duplicates)
                f = np.flatnonzero((lab == l) & good); f_all = np.flatnonzero(lab == l)
                if len(f) == 0: continue
                a = q.UV[f].reshape(-1, 2); b = new[f].reshape(-1, 2); a0, b0 = a.mean(0), b.mean(0); u, sv, vt = np.linalg.svd((a - a0).T @ (b - b0)); Rr = (u @ vt); k = sv.sum() / max(((a - a0) ** 2).sum(), 1e-12); new[f_all] = (q.UV[f_all] - a0) @ Rr * k + b0; X_[l] = (a0, Rr, k, b0)
            i1, _ = raster(new, 768); i2, _ = raster(new[::-1], 768); hit = (i1 >= 0) & (i2 >= 0); L1, L2 = lab[i1[hit]], lab[len(new) - 1 - i2[hit]]; k = L1 != L2; return new, X_, k.mean(), sorted({tuple(sorted((s.parts[s.part_f[fr[i1[hit][j]]]].name, s.parts[s.part_f[fr[len(new) - 1 - i2[hit][j]]]].name))) for j in np.flatnonzero(k)[::7]})[:6]
        for shape in (('CONCAVE', 'CONVEX', 'AABB') if not s.draft else ('AABB',)):
            new, X_, bad, who = pack(shape)
            if bad < .002: break
            log(f'packer {shape}: {bad*100:.1f}% overlap, trying again', who)
        out = np.zeros_like(m.UV)
        out[fr] = new
        # duplicates follow the front island of their part whose source uv box contains them
        df = np.flatnonzero(dup)
        for i in np.unique(s.part_f[df]):
            f = df[s.part_f[df] == i]; ls = np.unique(lab[s.part_f[fr] == i]); bx = {l: q.UV[(lab == l)].reshape(-1, 2) for l in ls if l in X_}; c = m.UV[f].mean(1); best = np.full(len(f), -1); bd = np.full(len(f), 1e9)
            for l, pts in bx.items(): d = np.maximum(np.maximum(pts.min(0) - c, c - pts.max(0)), 0).sum(1) + 1e-6 * np.linalg.norm(c - pts.mean(0), axis=1); k = d < bd; bd[k] = d[k]; best[k] = l
            for l in np.unique(best): a0, Rr, k, b0 = X_[l]; g = f[best == l]; out[g] = (m.UV[g] - a0) @ Rr * k + b0
        m.UV = out; s.dup = dup; s.lo = m; s.CN = corner_normals_parts(m, s.part_f, [105. if getattr(p, '_auto', False) else 52. for p in s.parts]); a = out[fr]; use = .5 * np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])).sum(); log(f'uv atlas: {use*100:.0f}% used, {len(X_)} islands, {np.sqrt(use/ m.area()[fr].sum())*s.tex:.0f} px/m')
    # ------------------------------------------------------------ bake
    def bake_ao(s, W, spp):
        m = s.lo; off = np.array([[(9. * (i + 1) if p.held else 0) - 9. * p.group, 0, 0] for i, p in enumerate(s.parts)]); q = Mesh(m.V + off[s.part_v], m.F); q.UV = m.UV + s.dup[:, None, None] * 3.; o = _obj(q, 'ao'); _active(o); sc = bpy.context.scene; img = bpy.data.images.new('ao', W, W, float_buffer=True); mt = bpy.data.materials.new('ao'); mt.use_nodes = True; t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; mt.node_tree.nodes.active = t; o.data.materials.append(mt)
        w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = .32 * s.H / 1.8; sc.cycles.samples = spp; sc.cycles.use_denoising = False; sc.render.bake.margin = 0; sc.render.bake.use_clear = True; bpy.ops.object.bake(type='AO'); a = np.empty(W * W * 4, np.float32); img.pixels.foreach_get(a); _del(o); return a.reshape(W, W, 4)[..., 0]
    def bake(s, ss=2, spp=40):
        T = s.tex; W = T * ss; m = s.lo; I, B = raster(m.UV, W); log('raster', W); ao = s.bake_ao(T, spp); log('AO'); mask = I >= 0; f = I[mask]; b = B[mask].astype(np.float64); w = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); n = len(f)
        # AO: blur inside the charts, sample at the finer grid
        I1 = I[ss // 2::ss, ss // 2::ss] >= 0 if ss > 1 else mask; k = I1.astype(float); a_ = ndimage.gaussian_filter(ao * k, 1.2) / np.maximum(ndimage.gaussian_filter(k, 1.2), 1e-3); a_[~I1 & (ndimage.maximum_filter(k, 3) < 1)] = 1; aoT = np.clip(ndimage.zoom(a_, ss, order=1, grid_mode=True, mode='nearest') if ss > 1 else a_, 0, 1)[mask]
        P0 = np.einsum('ij,ijk->ik', w, m.V[m.F][f]).astype(np.float32); N0 = unit(np.einsum('ij,ijk->ik', w, s.CN[f])).astype(np.float32); part = s.part_f[f]
        c = Ctx(); c.P = np.empty((n, 3), np.float32); c.N = np.empty((n, 3), np.float32); c.uv = np.zeros((n, 2), np.float32); c.edge = np.ones(n, np.float32); c.along = np.zeros(n, np.float32); c.t = np.zeros(n, np.float32); c.curv = np.zeros(n, np.float32); c.big = np.zeros(n, np.float32); mat = np.zeros(n, np.int32); c.under = np.zeros(n, np.float32); H = np.zeros(n, np.float32); tint = np.ones((n, 3), np.float32); o = np.argsort(part, kind='stable'); st = np.searchsorted(part[o], np.arange(len(s.parts) + 1))
        for i, p in enumerate(s.parts):
            ix = o[st[i]:st[i + 1]]
            for a_ in range(0, len(ix), 250000): j_ = ix[a_:a_ + 250000]; _transfer(p, P0[j_], N0[j_], c, mat, j_, s.H / 1.8)
            for k_ in ('_kd', '_g', '_gn', '_cf', '_cb'): p.__dict__.pop(k_, None)
        log('transfer', n); c.ao = np.clip(aoT * (1 - .35 * np.clip(-c.big, 0, 1)), 0, 1)
        for i, p in enumerate(s.parts):
            ix = o[st[i]:st[i + 1]]
            if len(ix) and p.stamps: _stamps(p, ix, c, mat, H, tint)
        log('stamps'); col = np.zeros((n, 3), np.float32); ro = np.full(n, .7, np.float32); me = np.zeros(n, np.float32); em = np.zeros((n, 3), np.float32); tm = np.zeros(n, np.float32); teamo = getattr(c, 'teamo', None)
        for i in np.unique(mat):
            ix = np.flatnonzero(mat == i); i = int(i); i = s.alias.get(i, i)
            if i not in s.mats: raise KeyError(f'material id {i} not registered (alias {s.alias})')
            fn, k = s.mats[i]; q = Ctx(); q.H = s.H; q.body = s.body; q.sz = k.get('sz', s.sz); k = {a: b for a, b in k.items() if a != 'sz'}
            for a in ('P', 'N', 'uv', 'edge', 'along', 't', 'curv', 'big', 'ao', 'under'): setattr(q, a, getattr(c, a)[ix])
            q.z = q.P[:, 2] + s.lift[2]; r = fn(q, **k); col[ix] = r['col']; ro[ix] = r['rough']; me[ix] = r['metal']; H[ix] += r['h']
            if 'emis' in r: em[ix] = r['emis']
            if 'team' in r: tm[ix] = r['team']
        # painted light: bright top, dark bottom, soft light from above on upward faces
        Hz = s.Hz or s.H; zz = c.P[:, 2] + s.lift[2]; z = np.clip(zz / Hz, 0, 1.1); held = np.array([p.held for p in s.parts])[part]; z = np.where(held, .72 + .28 * z, z); g = s.gradient[0] + (s.gradient[1] - s.gradient[0]) * sstep(0, .92, z); col *= (g * (1 + .07 * np.clip(c.N[:, 2], -1, 1)))[:, None]; col *= tint
        warm = sstep(.55, .0, z)[:, None] * .10; col = col * (1 - warm + warm * A(1.05, .97, .86)); mud = sstep(.13, .0, zz / Hz + .02 * fbm(c.P, .05, 2)) * .35 * ~held; col = mix_(col, A(.34, .28, .22), mud); ro = ro + mud * .25; me = me * (1 - mud * .7); log('materials')
        # normal map: high poly normal + painted height
        hi = np.zeros((W, W), np.float32); hi[mask] = H; e1 = m.V[m.F[:, 1]] - m.V[m.F[:, 0]]; e2 = m.V[m.F[:, 2]] - m.V[m.F[:, 0]]; s1 = m.UV[:, 1] - m.UV[:, 0]; s2 = m.UV[:, 2] - m.UV[:, 0]
        dx, dy = _grad(hi, I, s.part_f); dx = np.clip(dx[mask], -.004, .004); dy = np.clip(dy[mask], -.004, .004); E1, E2 = e1[f], e2[f]; fn = np.cross(e1, e2); q0 = np.cross(E2, N0); q1 = np.cross(N0, E1); T_ = q0 * s1[f][:, :1] + q1 * s2[f][:, :1]; B_ = q0 * s1[f][:, 1:] + q1 * s2[f][:, 1:]
        A2 = np.linalg.norm(fn, axis=1)[f]; det = np.maximum((s1[:, 0] * s2[:, 1] - s1[:, 1] * s2[:, 0]), -1e9)[f]; gu = T_ / np.maximum(A2, 1e-14)[:, None]; gv = B_ / np.maximum(A2, 1e-14)[:, None]     # surface gradients of u and v (exact for flat shading)
        Nh = unit(c.N - (gu * dx[:, None] + gv * dy[:, None]) * W); bad = (Nh * N0).sum(1) < .12; Nh[bad] = unit(Nh[bad] + N0[bad] * .6)
        sc = 1 / np.sqrt(np.maximum(np.maximum((T_ * T_).sum(1), (B_ * B_).sum(1)), 1e-30)); T_ = T_ * sc[:, None]; B_ = B_ * sc[:, None]; bn = np.cross(B_, N0); nt = np.cross(N0, T_); tb = np.cross(T_, B_); D = (T_ * bn).sum(1); D = np.where(np.abs(D) < 1e-6, 1e-6, D); tn = np.stack([(bn * Nh).sum(1), (nt * Nh).sum(1), (tb * Nh).sum(1)], 1) / D[:, None]; tn[:, 2] = np.maximum(tn[:, 2], .08); tn = unit(tn)
        s.img = {}
        def im(v, d=None):
            v = np.asarray(v, np.float32); v = v[:, None] if v.ndim == 1 else v; a = np.zeros((W, W, v.shape[1]), np.float32); a[mask] = v; kk = mask.astype(np.float32)
            if ss > 1: a = a.reshape(T, ss, T, ss, -1).sum((1, 3)); kk = kk.reshape(T, ss, T, ss).sum((1, 3))
            a = a / np.maximum(kk, 1e-6)[..., None]; j = ndimage.distance_transform_edt(kk < .5, return_distances=False, return_indices=True); return a[j[0], j[1]]
        ao_p = c.ao; s.img['base'] = np.clip(im(np.c_[col, tm]), 0, 1); s.img['orm'] = np.clip(im(np.c_[.25 + .75 * ao_p, np.clip(ro, .12, 1), np.clip(me, 0, 1)]), 0, 1); s.img['normal'] = unit(im(tn)); s.img['emis'] = np.clip(im(em), 0, 1) if em.max() > .02 else None; log('maps'); s.cover = I1; s.map_part = np.where(I1, s.part_f[np.maximum(I[ss // 2::ss, ss // 2::ss], 0)], -1)
    # ------------------------------------------------------------ weights
    def weights(s):
        names = s.rig.names; ix = {b: i for i, b in enumerate(names)}; W = np.zeros((len(s.lo.V), len(names)), np.float32); o = 0
        for p in s.parts:
            V = p.lo.V; b = p.bind; n = len(V)
            if isinstance(b, str) and b.startswith('skin'): 
                src = getattr(p, 'src', None); src = p.hi if src is None else src; tag = b.split(':')[1] if ':' in b else ''; mnt = tag.startswith('m_'); bl = .045 * s.H / 1.8 if not tag else .035 * s.quad.W if mnt else float(tag); use = [n_ for n_ in names if s.rig.rad[n_] > 0 and n_.startswith('m_') == mnt and not any(n_ in q_['bones'] for q_ in s.rig.chains.values()) and (getattr(p, 'prefix', None) is None or n_.startswith(p.prefix)) and (getattr(p, 'prefix', None) or not any(n_.startswith(x) for x in s.prefixes))]
                if mnt and s.quad.kind == 'mammoth': use += s.rig.chains['mtrunk']['bones']
                if len(src.F) > 1500: q = decimate(src, 24000); w_ = s.rig.skin(q, bl, use); dd, jj = cKDTree(q.V).query(V, k=4); ww = 1 / (dd + 1e-3) ** 2; ww /= ww.sum(1, keepdims=True); d = {k: (v[jj] * ww).sum(1) for k, v in w_.items()}      # solved on the dense mesh: no holes, even blur
                else: d = s.rig.skin(p.lo, bl, use)
            elif isinstance(b, str): d = {b: np.ones(n)}
            elif callable(b): d = b(V)
            else: d = {k: np.full(n, v) for k, v in b.items()}
            for k, v in d.items():
                if k not in ix: raise KeyError(f'part {p.name}: bone {k} does not exist ({names})')
                W[o:o + n, ix[k]] += v
            o += n
        t = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, t, 1); w[w < .02] = 0; w /= np.maximum(w.sum(1, keepdims=True), 1e-9); s.WJ, s.WW = t, w
    # ------------------------------------------------------------ LOD1
    def lod(s, ratio=.30):
        out = []; J = []; WW = []; big = s.lo.area(); o = 0; tot = big.sum(); fo = 0
        for i, p in enumerate(s.parts):
            nf, nv = len(p.lo.F), len(p.lo.V); q = Mesh(p.lo.V, p.lo.F); q.UV = s.lo.UV[fo:fo + nf]; ar = big[fo:fo + nf].sum(); wj, ww = s.WJ[o:o + nv], s.WW[o:o + nv]; o += nv; fo += nf; ext = np.linalg.norm(np.ptp(q.V, axis=0))
            if ext < .05 * s.H / 1.8 and not p.held: continue
            t = max(int(nf * ratio), 8)
            if nf > t:
                g = Mesh(q.V, q.F); g.UV = q.UV; ob = _obj(g); _active(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = t / nf; d.use_collapse_triangulate = True; r = _read(ob, True); _del(ob)
                if len(r.F) < 4: r = q
            else: r = q
            k = cKDTree(q.V).query(r.V)[1]; out.append(r); J.append(wj[k]); WW.append(ww[k])
        m = join([Mesh(r.V, r.F) for r in out]); m.UV = np.concatenate([r.UV for r in out]); pf = np.concatenate([np.full(len(r.F), i) for i, r in enumerate(out)]); return m, corner_normals_parts(m, pf), np.concatenate(J), np.concatenate(WW)
    # ------------------------------------------------------------ everything
    def build(s, out=None, clips=None, meta=None, ss=None, spp=None):
        """low poly -> atlas -> bake -> weights -> LOD1 -> clips -> <out>/<name>.glb + .json.  clips = dict name -> kit.anim.Clip"""
        if s.draft: s.tex = min(s.tex, 512)
        log('parts', len(s.parts), 'high poly', sum(len(p.hi.F) for p in s.parts)); s.lowpoly(); s.layout(); s.bake(ss or (1 if s.draft or s.tex > 1024 else 2), spp or (10 if s.draft else 20)); s.weights(); s.clips = clips or {}
        s.meta.update(meta or {})
        if out: s.export(out)
        return s
    def export(s, out):
        s.lod1 = s.lod(); size = glb.write(s, os.path.join(out, s.name + '.glb')); log(f'GLB {size/1024:.0f} KB {s.sizes}, LOD0 {len(s.lo.F)} LOD1 {len(s.lod1[0].F)} tris, {len(s.rig.names)} bones'); return size

def _calm(m, b, it=26):
    "shallow muscle grooves for the low poly (Taubin smoothing without shrinking; head and hands untouched): the grooves live in the normal map"
    J = b.J; zh = b.h(0, 0, -.12)[2]; V = m.V.copy(); k = (V[:, 2] < zh).astype(float) * np.ones(len(V))
    for S in 'LR': k *= np.linalg.norm(V - J['hand.' + S], axis=1) > .085 * b.H * b.p['hand']
    L = adj(m.F, len(V)); 
    for _ in range(4): k = L @ k
    k = k[:, None]
    for _ in range(it):
        for l in (.6, -.62): V = V + (L @ V - V) * l * k
    q = Mesh(V, m.F); return q
def mix_(a, b, t): return a + (b - a) * np.asarray(t)[:, None]
def ix_first(inv, n): r = np.zeros(n, int); r[inv[::-1]] = np.arange(len(inv))[::-1]; return r
def corner_normals_parts(m, pf, deg=None):
    N = np.empty((len(m.F), 3, 3))
    for i in np.unique(pf): f = pf == i; N[f] = corner_normals(m.V, m.F[f], deg[i] if deg else 60.)
    return N
def _dups(m, W=160):
    "faces whose texels are already covered by earlier faces"
    if m.UV is None: return np.zeros(len(m.F), bool)
    U = m.UV - m.UV.reshape(-1, 2).min(0); L = U.max() + 1e-9; W = int(np.clip(np.sqrt(len(m.F)) * 22, 160, 900)); own = np.zeros((W, W), np.int32) - 1; r = np.zeros(len(U), bool); U = U / L * (W - 2) + .5
    for f in range(len(U)):
        a, b, c = U[f]; x0, x1 = int(min(a[0], b[0], c[0])), int(max(a[0], b[0], c[0])) + 1; y0, y1 = int(min(a[1], b[1], c[1])), int(max(a[1], b[1], c[1])) + 1; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        x = np.arange(x0, x1 + 1) + .0 - a[0]; y = (np.arange(y0, y1 + 1) - a[1])[:, None]; w1 = (x * (c[1] - a[1]) - y * (c[0] - a[0])) / d; w2 = (y * (b[0] - a[0]) - x * (b[1] - a[1])) / d; t = 1.5 / max(np.sqrt(abs(d)), 2); k = (w1 > t * .5) & (w2 > t * .5) & (w1 + w2 < 1 - t * .5); g = own[y0:y1 + 1, x0:x1 + 1]; k = k[:g.shape[0], :g.shape[1]]
        if k.sum() == 0: 
            cx, cy = U[f].mean(0).astype(int); r[f] = own[cy, cx] >= 0 and False; continue
        if (g[k] >= 0).mean() > .55: r[f] = True
        else: g[k] = f
    return r
def _vgrad(m, x, lim=6.):
    "per vertex surface gradient of a scalar attribute"
    a = m.V[m.F]; v = x[m.F]; e1, e2 = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; n = np.cross(e1, e2); A2 = (n * n).sum(1); ok = A2 > 1e-20; g = (np.cross(e2, n) * (v[:, 1] - v[:, 0])[:, None] + np.cross(n, e1) * (v[:, 2] - v[:, 0])[:, None]) / np.maximum(A2, 1e-20)[:, None]; gl = np.linalg.norm(g, axis=1); ok &= gl < lim; w = np.sqrt(A2) * ok; W = np.zeros(len(m.V)); G = np.zeros((len(m.V), 3))
    for i in range(3):
        W += np.bincount(m.F[:, i], w, len(m.V))
        for k in range(3): G[:, k] += np.bincount(m.F[:, i], g[:, k] * w, len(m.V))
    return G / np.maximum(W, 1e-20)[:, None]
def curvatures(m, fine, broad):
    "normal divergence, 1/m, positive on edges; two blur widths"
    e = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]); d = m.V[e[:, 1]] - m.V[e[:, 0]]; l2 = np.maximum((d * d).sum(1), 1e-10); N = m.N; k = ((N[e[:, 1]] - N[e[:, 0]]) * d).sum(1) / l2; w = np.sqrt(l2); n = len(m.V); c = (np.bincount(e[:, 0], k * w, n) + np.bincount(e[:, 1], k * w, n)) / np.maximum(np.bincount(e[:, 0], w, n) + np.bincount(e[:, 1], w, n), 1e-9); c = np.clip(c, -1 / .0015, 1 / .0015); L = adj(m.F, n); el = np.median(np.sqrt(l2)); f = c
    for _ in range(int(np.clip((fine / el) ** 2, 1, 30))): f = .5 * f + .5 * (L @ f)
    b = f; it = int(np.clip((broad / el) ** 2, 1, 120))
    for _ in range(it): b = .5 * b + .5 * (L @ b)
    return f, b
def _transfer(p, P, N, c, mat, ix, sc):
    h = p.hi
    if not hasattr(p, '_kd'):
        f, b = p._c0 if hasattr(p, '_c0') else curvatures(h, .0045 * sc, .022 * sc); p._cf = np.clip(f * .011 * sc, -1, 1); p._cb = np.clip(b * .034 * sc, -1, 1); p._w = .02; p._kd = cKDTree(np.c_[h.V, h.N * p._w]); p._g = {}; p._gn = np.stack([_vgrad(h, h.N[:, j], 1e4) for j in range(3)], 1) if len(h.V) else None
        for k in ('uv', 'edge', 'along', 't'):
            if k in h.at: x = h.at[k].astype(float).reshape(len(h.V), -1); p._g[k] = (x, np.stack([_vgrad(h, x[:, j]) for j in range(x.shape[1])], 1))
    d, j = p._kd.query(np.c_[P, N * p._w], k=3, workers=-1); w = 1 / (d + 3e-4) ** 2; w /= w.sum(1, keepdims=True); off = P[:, None] - h.V[j]; nh = h.N[j]; off = off - nh * (off * nh).sum(-1, keepdims=True); dn = np.einsum('ijkl,ijl->ijk', p._gn[j], off); dl = np.linalg.norm(dn, axis=-1, keepdims=True); n = unit(np.einsum('ij,ijk->ik', w, h.N[j] + dn * np.minimum(1, .5 / np.maximum(dl, 1e-9)))); c.P[ix] = np.einsum('ij,ijk->ik', w, h.V[j] + off); c.N[ix] = n; c.curv[ix] = (w * p._cf[j]).sum(1); c.big[ix] = (w * p._cb[j]).sum(1); mat[ix] = h.at['mat'][j[:, 0]]
    if 'under' in h.at: c.under[ix] = h.at['under'][j[:, 0]]
    for k, (x, g) in p._g.items():
        v = x[j] + np.einsum('ijkl,ijl->ijk', g[j], off); near = np.abs(v - v[:, :1]).max(-1) < .03; ww = w * near; r = np.einsum('ij,ijk->ik', ww / np.maximum(ww.sum(1, keepdims=True), 1e-9), v); t = getattr(c, k)
        if t.ndim == 2: t[ix] = r[:, :2]
        else: t[ix] = r[:, 0]
def _stamps(p, ix, c, mat, H, tint):
    P = c.P[ix].astype(float); N = c.N[ix]; e = c.edge[ix]
    for q in p.stamps:
        k = q['k']; m = None; h = 0
        if k == 'dots':
            d, j = cKDTree(q['P']).query(P, distance_upper_bound=q['r'] * 1.6); x = d / q['r']; m = x < 1; h = np.where(m, q['h'] * np.sqrt(np.clip(1 - x ** 2, 0, 1)) , 0); g = (x >= 1) & (x < 1.45); tint[ix[g]] *= .62; ed = m & (x < .6); tint[ix[ed]] *= 1.12
        elif k == 'line':
            L = q['P']; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = max(int(s_[-1] / max(q['w'] * .3, .0008)), 2); t = np.linspace(0, s_[-1], n); C = np.stack([np.interp(t, s_, L[:, i]) for i in range(3)], 1); d, j = cKDTree(C).query(P, distance_upper_bound=q['w'] * 2); wd = q['w'] * .5 * (np.sin(np.clip(j, 0, n - 1) / (n - 1) * np.pi) ** .6 + .02 if q['taper'] else 1); x = d / wd; f = 1 - sstep(1 - q['soft'], 1 + q['soft'] * .5, x); h = q['h'] * f; m = f > .5
            if q['tint'] is not None: tint[ix] *= 1 + (np.asarray(q['tint']) - 1) * f[:, None]
            elif q['h'] < 0: tint[ix] *= 1 - .45 * f[:, None]
        elif k == 'trim':
            a, w = q['at'], q['w']; f = sstep(a - .0008, a + .0008, e) * sstep(a + w + .0011, a + w - .0011, e); f = np.where(e <= a + w * .5, 1., f) if a <= 0 else f; f = f * (e < .9); h = q['h'] * f; m = f > .5; g = np.exp(-((e - a - w - .0015) / .0017) ** 2); 
            if q['line']: tint[ix] *= (1 - .45 * g)[:, None]
            if q['h'] < 0: tint[ix] *= (1 - .3 * f)[:, None]
        elif k == 'studs':
            a = c.along[ix]; pt = q['pitch']; x = np.hypot((a / pt - np.round(a / pt)) * pt, e - q['at']) / q['r']; m = x < 1; h = np.where(m, q['h'] * np.sqrt(np.clip(1 - x * x, 0, 1)), 0); g = (x >= 1) & (x < 1.5); tint[ix[g]] *= .62
        elif k == 'emblem':
            d = P - q['c']; u, v, w = (d @ q['x']) / q['size'], (d @ q['y']) / q['size'], d @ q['n']; 
            if q['warp']: u, v = q['warp'](u, v)
            sd = q['E'](u, v); sd = np.where((np.abs(w) < q['depth']) & (N @ q['n'] > .1), sd, -1.); wr = fbm(P, .03, 3, .6, off=21); f = sstep(-.004, .008, sd); worn = 1 - q['wear'] * sstep(1.2, 1.8, wr); h = q['h'] * sstep(-.004, .020, sd); m = (f > .5) & (worn > .75); tint[ix] *= (1 - .40 * np.exp(-((sd + .012) / .014) ** 2))[:, None]
            if q['outline']: 
                o = (sd > -q['outline'][0]) & ~m & (sd < .0); mat[ix[o]] = q['outline'][1]
        elif k == 'region':
            f = np.asarray(q['fn'](P), float); m = f > .5; h = q['h'] * f
            if q['tint'] is not None: tint[ix] *= 1 + (np.asarray(q['tint']) - 1) * f[:, None]
        H[ix] += h
        if q.get('mat') is not None and m is not None: mat[ix[m]] = q['mat']
def _grad(h, I, pf):
    "central differences that do not cross chart borders"
    own = np.where(I >= 0, pf[np.maximum(I, 0)], -1); out = []
    for ax in (1, 0):
        a = np.roll(h, -1, ax); b = np.roll(h, 1, ax); va = np.roll(own, -1, ax) == own; vb = np.roll(own, 1, ax) == own; out.append(np.where(va & vb, (a - b) / 2, np.where(va, a - h, np.where(vb, h - b, 0))))
    return out
