"""kit.unfold with one change: cloth (parts listed in CLOTH) is cut into patches of limited size"""
import kit
from kit import *
import numpy as np, bpy, bmesh, math
CLOTH = []
def unfold(L, cone=68, margin=.0012, scale=None, reach=.24):
    """Own unfolding: few large pieces instead of thousands of crumbs, and a thin gap between them. The texture is then really used."""
    import heapq
    me = L.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); F = bm.faces; n = len(F); N = np.array([f.normal[:] for f in F]); A = np.array([f.calc_area() for f in F]) + 1e-10; isl = np.full(n, -1); lim = math.cos(math.radians(cone)); k = 0; nb = [[(o.index, e.index, e.calc_length()) for e in f.edges for o in e.link_faces if o is not f] for f in F]
    Z = np.array([f.calc_center_median()[:] for f in F]); pt = np.empty(n, 'i'); me.attributes['part'].data.foreach_get('value', pt); far = np.isin(pt, CLOTH)
    for s in np.argsort(-A):
        if isl[s] >= 0: continue
        S = N[s] * A[s]; heap = [(0, s)]; isl[s] = k; 
        for o, _, l in nb[s]: heapq.heappush(heap, (1 - N[o] @ N[s], o))
        while heap:
            _, i = heapq.heappop(heap)
            if isl[i] >= 0: continue
            m = S / (np.linalg.norm(S) + 1e-12)
            if N[i] @ m < lim: continue
            if far[i] and np.abs(Z[i]-Z[s]).max() > reach: continue        # cloth in patches: one large folded piece with a hole was squeezed to nothing
            isl[i] = k; S = S + N[i] * A[i]
            for o, _, l in nb[i]:
                if isl[o] < 0: heapq.heappush(heap, (1 - N[o] @ m, o))
        k += 1
    ar = np.bincount(isl, A, k); cnt = np.bincount(isl, minlength=k)   # crumbs join the neighbour they share the longest border with
    for _ in range(3):
        for i in np.nonzero((cnt[isl] <= 3))[0]:
            w = {}
            for o, _, l in nb[i]:
                if isl[o] != isl[i] and N[o] @ N[i] > -.2: w[isl[o]] = w.get(isl[o], 0) + l
            if w: b = max(w, key=w.get); cnt[isl[i]] -= 1; isl[i] = b; cnt[b] += 1
    for e in bm.edges: e.seam = bool(len(e.link_faces) != 2 or isl[e.link_faces[0].index] != isl[e.link_faces[1].index])
    bm.to_mesh(me); bm.free(); print('# pieces', len(np.unique(isl)))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0); bpy.ops.object.mode_set(mode='OBJECT')
    m = len(me.loops); u = np.empty(m * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2).astype(float); ct = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', ct); lf = np.repeat(np.arange(n), ct); lv = np.empty(m, np.int32); me.loops.foreach_get('vertex_index', lv)
    P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)[lv].astype(float); st = np.r_[0, np.cumsum(ct)[:-1]]; nx = np.arange(m) + 1; nx[st + ct - 1] = st; ua = abs(np.bincount(lf, u[:, 0] * u[nx, 1] - u[nx, 0] * u[:, 1])) / 2; il = isl[lf]; order = np.argsort(il, kind='stable'); cuts = np.nonzero(np.diff(il[order]))[0] + 1
    for ix in np.split(order, cuts):   # every piece in its true size; one that could not be unfolded is simply laid flat
        fs = np.unique(lf[ix]); a3 = A[fs].sum(); a2 = ua[fs].sum(); q = u[ix]; box = np.prod(np.ptp(q, 0))
        if not np.isfinite(q).all() or a2 < 1e-12 or a2 < .06 * box:
            nn = (N[fs] * A[fs][:, None]).sum(0); nn /= np.linalg.norm(nn) + 1e-12; a = np.cross(nn, (0, 0, 1.) if abs(nn[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); q = np.stack([P[ix] @ a, P[ix] @ np.cross(nn, a)], 1); g = 1.
        else: g = math.sqrt(a3 / a2)
        u[ix] = (q - q.mean(0)) * g * (1 if scale is None else scale[fs[0]])
    me.uv_layers.active.data.foreach_set('uv', u.astype(np.float32).ravel()); me.update()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin_method='FRACTION', margin=margin, rotate=True, rotate_method='ANY', shape_method='CONCAVE', scale=True); bpy.ops.object.mode_set(mode='OBJECT')

