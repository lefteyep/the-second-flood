"""Abwicklung mit wenigen grossen Stuecken statt Tausender Kruemel (nach modelle/yrsa/skripte/yunfold.py). UV in Metern je Dreieck, danach packen.
Grosse Stuecke: schaerfere Texturen, und die leichten Stufen des Spiels (import_figs.reduce) greifen nicht mehr in fremde Stuecke."""
import heapq, math, numpy as np, bpy, bmesh
def ueberdeckt(T3, isl):
    """Dreiecke, deren Mitte auf dem Blatt von einem anderen Dreieck desselben Stuecks bedeckt ist"""
    from PIL import Image, ImageDraw
    ids, inv = np.unique(isl, return_inverse=True); lo = np.full((len(ids), 2), 1e9); hi = -lo
    for e in range(3): np.minimum.at(lo, inv, T3[:, e]); np.maximum.at(hi, inv, T3[:, e])
    w = hi - lo; S = 8192; px = S / math.sqrt((w[:, 0] * w[:, 1]).sum() * 1.9); od = np.argsort(-w[:, 1]); at = np.zeros((len(ids), 2)); x = y = h = 0
    for i in od:                        # einfache Reihen, nur fuer die Pruefung
        a, b = w[i] * px + 3
        if x + a > S: x = 0; y += h; h = 0
        at[i] = x, y; x += a; h = max(h, b)
    H = int(y + h + 4); im = Image.new('I', (S, H), -1); d = ImageDraw.Draw(im); Q = (T3 - lo[inv][:, None]) * px + at[inv][:, None] + 1; m = Q.mean(1, keepdims=True); K = m + (Q - m) * .8
    for i, t in enumerate(K): d.polygon([tuple(z) for z in t], fill=i)
    g = np.array(im); c = Q.mean(1).astype(int); g = g[c[:, 1].clip(0, H - 1), c[:, 0].clip(0, S - 1)]; return (g >= 0) & (g != np.arange(len(T3)))
def unfold(L, tuch=None, cone=68, cone_tuch=88, reach=.42, glatt=2):
    me = L.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); F = bm.faces; n = len(F); N = np.array([f.normal[:] for f in F]); A = np.array([f.calc_area() for f in F]) + 1e-10; tuch = np.zeros(n, bool) if tuch is None else tuch
    nb = [[(o.index, e.calc_length()) for e in f.edges for o in e.link_faces if o is not f] for f in F]; Z = np.array([f.calc_center_median()[:] for f in F])
    M = N.copy()
    for _ in range(glatt * 3):          # Tuch nach der groben Richtung zuschneiden, kleine Falten zaehlen nicht
        Q = M * A[:, None]; R = Q.copy()
        for i in np.nonzero(tuch)[0]:
            for o, _l in nb[i]:
                if M[o] @ M[i] > -.2: R[i] += Q[o]
        R /= np.linalg.norm(R, axis=1, keepdims=True) + 1e-12; M = np.where(tuch[:, None], R, N)
    grenze = np.where(tuch, float(cone_tuch), float(cone)); weit = np.where(tuch, reach, 9.); isl = np.full(n, -1); k = 0; gruppe = np.zeros(n, int)
    for runde in range(5):              # was sich auf dem Blatt selbst ueberdeckt, wird feiner zerschnitten
        lim = np.cos(np.radians(grenze))
        for s in np.argsort(-A * np.where(tuch, 4, 1)):
            if isl[s] >= 0: continue
            S = M[s] * A[s]; heap = [(1 - M[o] @ M[s], o) for o, _ in nb[s]]; heapq.heapify(heap); isl[s] = k
            while heap:
                _, i = heapq.heappop(heap)
                if isl[i] >= 0: continue
                m = S / (np.linalg.norm(S) + 1e-12)
                if M[i] @ m < lim[i] or gruppe[i] != gruppe[s] or np.abs(Z[i] - Z[s]).max() > weit[i]: continue
                isl[i] = k; S = S + M[i] * A[i]
                for o, _ in nb[i]:
                    if isl[o] < 0: heapq.heappush(heap, (1 - M[o] @ m, o))
            k += 1
        cnt = np.bincount(isl, minlength=k)
        for _ in range(4):                  # Kruemel an den Nachbarn mit der laengsten gemeinsamen Kante
            for i in np.nonzero(cnt[isl] <= 6)[0]:
                w = {}
                for o, l in nb[i]:
                    if isl[o] != isl[i] and gruppe[o] == gruppe[i] and N[o] @ N[i] > -.3: w[isl[o]] = w.get(isl[o], 0) + l
                if w: b = max(w, key=w.get); cnt[isl[i]] -= 1; isl[i] = b; cnt[b] += 1
        for e in bm.edges: e.seam = bool(len(e.link_faces) != 2 or isl[e.link_faces[0].index] != isl[e.link_faces[1].index])
        bm.to_mesh(me)
        if not me.uv_layers: me.uv_layers.new(name='UVMap')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0); bpy.ops.object.mode_set(mode='OBJECT')
        u = np.empty(n * 6, np.float32); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2).astype(float); lf = np.repeat(np.arange(n), 3); lv = np.empty(n * 3, np.int32); me.loops.foreach_get('vertex_index', lv); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)[lv].astype(float)
        T = u.reshape(-1, 3, 2); ua = abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 1] - T[:, 0, 1])) / 2; il = isl[lf]; od = np.argsort(il, kind='stable'); flach = 0
        for ix in np.split(od, np.nonzero(np.diff(il[od]))[0] + 1):
            fs = np.unique(lf[ix]); a3 = A[fs].sum(); a2 = ua[fs].sum(); q = u[ix]; r = ua[fs] / A[fs]; schlecht = not np.isfinite(q).all() or a2 < 1e-12 or a2 < .06 * np.prod(np.ptp(q, 0)) or np.percentile(r, 8) < .12 * np.median(r)
            if schlecht:                    # verzerrt: flach auf die mittlere Ebene legen
                nn = (N[fs] * A[fs][:, None]).sum(0); nn /= np.linalg.norm(nn) + 1e-12; a = np.cross(nn, (0, 0, 1.) if abs(nn[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); q = np.stack([P[ix] @ a, P[ix] @ np.cross(nn, a)], 1); g = 1.; flach += 1
            else: g = math.sqrt(a3 / a2)
            u[ix] = (q - q.mean(0)) * g
        schlimm = ueberdeckt(u.reshape(-1, 3, 2), isl); zahl = len(np.unique(isl)); print('# Runde', runde, 'Stuecke', zahl, 'flach', flach, 'ueberdeckt', round(float(A[schlimm].sum() / A.sum()), 4))
        if runde == 3 or schlimm.mean() < .0008: break
        neu = np.isin(isl, np.unique(isl[schlimm])); gruppe = np.where(neu, isl + 1, 0) if runde == 0 else np.where(neu, isl + 1, gruppe); grenze[neu] *= .66; r = np.zeros(k); np.maximum.at(r, isl, np.linalg.norm(Z - Z[np.unique(isl, return_index=True)[1][np.searchsorted(np.unique(isl), isl)]], axis=1)); weit[neu] = np.minimum(weit[neu], .6 * r[isl[neu]] + 1e-4); isl[neu] = -1
    bm.free()
    for f in np.nonzero(schlimm)[0]:    # letzte Ueberdeckungen: das Dreieck liegt fuer sich
        ix = np.arange(3) + 3 * f; nn = N[f]; a = np.cross(nn, (0, 0, 1.) if abs(nn[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a) + 1e-12; u[ix] = np.stack([P[ix] @ a, P[ix] @ np.cross(nn, a)], 1) + 50 + f * .001
    me.uv_layers.active.data.foreach_set('uv', u.astype(np.float32).ravel()); me.update(); return zahl, flach
