"""Turns elfkit parts into the shared game format (kit.py of the Unreal thread): reduce, unwrap, bake, clips, .fig + textures."""
import sys, os, importlib, time, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'ref')]
import bpy, kit, ek, red
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
def is_detail(p):
    if p.name in ('rivets', 'lace', 'rib'): return True
    return p.name == '' and hasattr(p, 't') and p.bone in ('chest', 'spine', 'shinL', 'shinR', 'foreL', 'foreR') and getattr(p, 'rmax', 1) < .0072
def weights(p, rig, special):
    n = len(p.v); W = np.zeros((n, len(rig.names))); ix = rig.names.index
    b = special(p)
    if isinstance(b, str): W[:, ix(b)] = 1
    elif callable(b):
        for k, w in b(p.v).items(): W[:, ix(k)] = w
    else:
        for k in b:
            a, c = rig.head[k], rig.tail(k); d = c-a; t = np.clip((p.v-a)@d/max(d@d, 1e-9), 0, 1); w = 1/(np.linalg.norm(p.v-a-t[:, None]*d, axis=1)+.012)**5
            if k[-1] in 'LR': w = w*np.clip(.5+p.v[:, 1]*(1 if k[-1] == 'L' else -1)/.04, 0, 1)
            W[:, ix(k)] = w
    return W/W.sum(1, keepdims=True)
def material():
    m = bpy.data.materials.new('attr'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    def N(k, **kw):
        n = nt.nodes.new('ShaderNode'+k); [setattr(n, a, b) for a, b in kw.items()]; return n
    def M(op, a, b=None, clamp=False):
        n = N('Math', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def mix(f, a, b, mode='MIX'):
        n = N('MixRGB', blend_type=mode)
        for i, x in enumerate((f, a, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif isinstance(x, (list, tuple)): n.inputs[i].default_value = (*x[:3], 1)
            else: L(x, n.inputs[i])
        return n.outputs[0]
    c = N('Attribute', attribute_name='C'); k = N('Attribute', attribute_name='M'); s = N('SeparateColor'); L(k.outputs['Color'], s.inputs[0])
    occ = c.outputs['Alpha']
    col = mix(M('MULTIPLY', M('SUBTRACT', 1, occ), .7, True), c.outputs['Color'], mix(1, c.outputs['Color'], [.22, .18, .20], 'MULTIPLY'))
    sz = N('SeparateXYZ'); L(N('NewGeometry').outputs['Normal'], sz.inputs[0]); col = mix(1, col, mix(M('ADD', M('MULTIPLY', sz.outputs[2], .5), .5, True), [.66, .69, .80], [1.16, 1.13, 1.05]), 'MULTIPLY')
    orm = N('CombineColor'); L(occ, orm.inputs[0]); L(s.outputs[0], orm.inputs[1]); L(s.outputs[1], orm.inputs[2]); ex = N('CombineColor'); L(k.outputs['Alpha'], ex.inputs[0]); L(s.outputs[2], ex.inputs[1])
    bs = N('BsdfPrincipled'); em = N('Emission'); out = N('OutputMaterial')
    for key, so in (('color', col), ('orm', orm.outputs[0]), ('extra', ex.outputs[0])): r = N('MixRGB'); r.name = 'ch_'+key; r.inputs[0].default_value = 0; L(so, r.inputs[1])
    bs.name, em.name, out.name = 'bsdf', 'emit', 'out'; m.cycles.emission_sampling = 'NONE'; return m
def occlusion(V, N, cell=.008):
    """Soft shadow per vertex from a blurred grid of all surfaces. V, N: lists of arrays (posed)."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    P = np.concatenate(V); cell *= kit.SCALE; lo = P.min(0)-.15*kit.SCALE; n = np.ceil((P.max(0)+.15*kit.SCALE-lo)/cell).astype(int)+1; g = np.zeros(n, np.float32); i = ((P-lo)/cell+.5).astype(int); g[i[:, 0], i[:, 1], i[:, 2]] = 1
    lev = [(s_, gaussian_filter(g, s_), d, k) for s_, d, k in ((1.6, .020, 3.2), (4.5, .055, 3.6))]; out = []
    for v, nn in zip(V, N):
        o = 0
        for s_, G_, d, k in lev:
            f = lambda q: map_coordinates(G_, ((q-lo)/cell).T, order=1, mode='constant'); o = o+k*np.clip(f(v+nn*d*kit.SCALE)-.42*f(v-nn*d*kit.SCALE), 0, 1)
        out.append(np.clip(1-o, .12, 1))
    return out
def mesh(name, v, f, attrs=None):
    if f.shape[1] == 4:
        dg = f[:, 2] == f[:, 3]; f3, f4 = f[dg][:, :3], f[~dg]
        a, b, c, d = f4.T; t1, t2, t3 = a == b, b == c, d == a; f3 = np.concatenate([f3, f4[t1][:, [0, 2, 3]], f4[t2 & ~t1][:, [0, 1, 3]], f4[t3 & ~t1 & ~t2][:, [0, 1, 2]]]); f4 = f4[~(t1 | t2 | t3)]
    else: f3, f4 = f, np.zeros((0, 4), int)
    f3 = f3[(f3[:, 0] != f3[:, 1]) & (f3[:, 1] != f3[:, 2]) & (f3[:, 0] != f3[:, 2])]      # a point used twice makes the simplifier hang
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f').ravel()); li = np.r_[f3.ravel(), f4.ravel()].astype('i'); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li)
    st = np.r_[np.arange(len(f3))*3, len(f3)*3+np.arange(len(f4))*4].astype('i'); me.polygons.add(len(st)); me.polygons.foreach_set('loop_start', st); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(st), bool))
    if attrs:
        for k, a in attrs.items(): x = me.attributes.new(k, 'FLOAT_COLOR', 'POINT'); x.data.foreach_set('color', a.astype('f').ravel())
    return me
def obj(name, me): o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
HARD = ('cuirass', 'plate', 'vambrace', 'greave', 'cuff', 'boot', 'coat', 'lamella', 'lame', 'sleeve', 'puff')
def tuck(lo, hi, rig, special, moves):
    """The undersuit gives way wherever it would come through what is worn over it, also while the figure moves (idea: _tuck_moving in kit.py)."""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    soft = [i for i, p in enumerate(lo) if p.name == 'suit']; hard = [p for p in lo if p.name in HARD]
    if not soft or not hard: return
    n = np.cumsum([0]+[len(p.v) for p in hard]); RP = np.concatenate([p.v for p in hard]); WH = np.concatenate([weights(p, rig, special) for p in hard]); F_ = [[int(x) for x in dict.fromkeys(f+a)] for a, p in zip(n, hard) for f in p.f]; F_ = [f for f in F_ if len(f) > 2]; mid = np.array([RP[f].mean(0) for f in F_])
    bent = lambda P, W, A: (lambda T: np.einsum('nij,nj->ni', T[..., :3], P)+T[..., 3])(np.einsum('nb,bij->nij', W, A)); S = kit.SCALE; most = 0; base = [(lo[i].v.copy(), lo[i].normals(), weights(lo[i], rig, special)) for i in soft]; deep = [np.zeros(len(b[0])) for b in base]
    for clip, t in (('idle', 0), ('walk', .12), ('walk', .37), ('walk', .62), ('walk', .87), ('attack', .28), ('attack', .5), ('attack2', .3), ('cast', .45), ('ready', 0)):
        A = moves.frame(clip, t).skin(); A = A[:, :3] if A.shape[1] == 4 else A; bvh = BVHTree.FromPolygons([Vector(p) for p in bent(RP, WH, A)], F_)
        for (P, N, W), d in zip(base, deep):
            T = np.einsum('nb,bij->nij', W, A); Q = bent(P, W, A); D = ek.nrm(np.einsum('nij,nj->ni', T[..., :3], N))
            for i in range(len(P)):
                at, _, f, far = bvh.ray_cast(Vector(Q[i]), Vector(-D[i]), .045*S)
                if at is not None and far > d[i] and np.abs(mid[f]-P[i]).max() < .07*S: d[i] = far
    for i, (P, N, _), d in zip(soft, base, deep):
        if not d.any(): continue
        d = np.where(d > 0, np.minimum(d+.006*S, .036*S), 0); t = cKDTree(P); dd, j = t.query(P, k=12); m = d[j].max(1); s_ = m
        for _ in range(3): s_ = .4*s_+.6*s_[j].mean(1)
        most = max(most, s_.max()); lo[i].v = P-N*s_[:, None]; h = hi[i]; dh, k = t.query(h.v, k=6); w = 1/(dh+1e-4); h.v = h.v-h.normals()*((s_[k]*w).sum(1)/w.sum(1))[:, None]
    kit.log('undersuit tucked, deepest', round(float(most), 3), 'points', sum(int((d > 0).sum()) for d in deep))
HAIRY = ('mane', 'beard', 'fur')
SMALL = {'barn', 'buckle', 'rivet', 'stud', 'tooth', 'fur', 'band', 'strap'}; SMALL_IDS = []
def lighter(L, r, hairy, c_=0):
    """Lighter level: solid parts are reduced, hair keeps fewer but thicker strands (reducing thin strands would shred them)."""
    from scipy.sparse.csgraph import connected_components
    def grab():
        c = L.copy(); c.data = L.data.copy(); bpy.context.collection.objects.link(c); return c
    pt = np.empty(len(L.data.polygons), 'i'); L.data.attributes['part'].data.foreach_get('value', pt); h = np.isin(pt, hairy); nh = int(h.sum()); share = min(.9, r**.85) if nh else 0; want = kit._tris(L)*r; left = min(nh*share, .30*want); share = left/nh if nh else 0; s = grab(); kit._drop(s.data, np.nonzero(h | (np.isin(pt, SMALL_IDS) if r < .06 else False))[0]); md = s.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, max(.01, (want-left)/max(kit._tris(s), 1))); md.use_collapse_triangulate = True; kit._active(s); bpy.ops.object.modifier_apply(modifier='d')
    if r < .04:      # weld open edges so that the far levels can go down
        import bmesh; bm = bmesh.new(); bm.from_mesh(s.data); z = max(v.co.z for v in bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0022*z); bm.to_mesh(s.data); bm.free()
        me = s.data; n = len(me.vertices); ed = np.empty(len(me.edges)*2, 'i'); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); _, lab = connected_components(coo_matrix((np.ones(len(ed)), (ed[:, 0], ed[:, 1])), (n, n)), False); P = np.empty(n*3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); k = lab.max()+1; lo = np.full((k, 3), 1e9); hi = -lo; np.minimum.at(lo, lab, P); np.maximum.at(hi, lab, P); fv = np.array([p.vertices[0] for p in me.polygons]); kit._drop(me, np.nonzero((hi-lo).max(1)[lab[fv]] < .035*z)[0]); me.update()      # crumbs nobody sees from far
    for _ in range(8):      # open edges hold back the first pass
        t_ = kit._tris(s)
        if t_ <= (want-left)*1.04: break
        md = s.modifiers.new('d', 'DECIMATE'); md.ratio = max(.05, (want-left)/t_*.97); md.use_collapse_triangulate = True; kit._active(s); bpy.ops.object.modifier_apply(modifier='d')
    if nh:
        g = grab(); kit._drop(g.data, np.nonzero(~h)[0]); me = g.data; n = len(me.vertices); ed = np.empty(len(me.edges)*2, 'i'); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); _, lab = connected_components(coo_matrix((np.ones(len(ed)), (ed[:, 0], ed[:, 1])), (n, n)), False); P = np.empty(n*3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); k = lab.max()+1; rg = np.random.default_rng(3); on = rg.random(k) < share
        # thicken across the strand axis
        cnt = np.maximum(np.bincount(lab, minlength=k), 1); C = np.stack([np.bincount(lab, P[:, i], k)/cnt for i in range(3)], 1); D = P-C[lab]; far = np.zeros(k); np.maximum.at(far, lab, (D**2).sum(1)); ax = np.zeros((k, 3)); m = (D**2).sum(1) >= far[lab]*.999; ax[lab[m]] = D[m]; ax /= np.maximum(np.linalg.norm(ax, axis=1, keepdims=True), 1e-9); al = (D*ax[lab]).sum(1)[:, None]*ax[lab]; P = C[lab]+al+(D-al)*min(4., share**-.5)
        me.vertices.foreach_set('co', P.astype('f').ravel()); fv = np.array([p.vertices[0] for p in me.polygons]); kit._drop(me, np.nonzero(~on[lab[fv]])[0]); me.update(); kit._active(s, g); bpy.ops.object.join(); s = bpy.context.object
    s.hide_render = True; kit.log('level', c_, kit._tris(s)); return s
DENSITY = {'head': 2., 'eye': 2., 'hand': 1.3, 'helm': 1.2, 'suit': .85, 'boot': .9, 'soffit': .4, 'inside': .4, 'rafter': .6, 'plinth': .8, 'roots': .8, 'girth': .7}
def export(name, make, rig, moves, special, keep=lambda p: 1., tris=40000, size=2048, qh=.6, ql=.3, fast=False, rounds_max=8, detail=is_detail, lods=(.45, .20, .07), out=None, scale=1., gain=1.22):
    if out: kit.OUT = out
    os.makedirs(kit.OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles'); kit.T0 = time.time()
    if fast: qh = min(qh, .4)
    hi = list(make(qh)); lo = hi; assert len(lo) == len(hi), (len(lo), len(hi)); mat = material(); kit.log('parts', len(hi), 'high verts', sum(len(p.v) for p in hi))
    tuck(lo, hi, rig, special, moves); A = kit.spread(moves).skin(); det = [detail(p) for p in hi]; pose = lambda v, W: np.einsum('nij,nj->ni', (T := np.einsum('nb,bij->nij', W, A))[..., :3], v)+T[..., 3]
    # ---- high meshes, posed; bake rounds by greedy colouring of touching parts
    H = []; pts = []; VS = []; NS = []
    for p in hi: VS.append(pose(p.v, weights(p, rig, special))); NS.append(p.copy(VS[-1]).normals())
    AO = occlusion(VS, NS)
    for p, v, o in zip(hi, VS, AO):
        H.append(mesh('h', v, p.f, {'C': np.c_[np.clip(p.col*(1 if p.name in ('head', 'hand', 'palm', 'skin', 'face') else gain), 0, 1), o], 'M': np.stack([p.rough, p.metal, p.glow, p.team], 1)})); H[-1].materials.append(mat); pts.append(p.v[::max(1, len(p.v)//400)])
    del VS, NS, AO; import gc; gc.collect()
    main = [i for i, d in enumerate(det) if not d]; trees = {i: cKDTree(hi[i].v[::max(1, len(hi[i].v)//6000)]) for i in main}; near = {i: {} for i in main}
    for i in main:
        for j in main:
            if j > i:
                d, _ = trees[j].query(pts[i], distance_upper_bound=.035); c = np.isfinite(d).sum()
                if c: near[i][j] = near[j][i] = c
    col = {}
    for i in sorted(main, key=lambda i: -sum(near[i].values())): use = [sum(w for j, w in near[i].items() if col.get(j) == c) for c in range(rounds_max)]; col[i] = int(np.argmin(use))
    host = {i: min(main, key=lambda j: np.median(trees[j].query(pts[i])[0])) for i, d in enumerate(det) if d}; kit.log('rounds', len(set(col.values())), 'details', len(host))
    # ---- low meshes
    slim = getattr(sys.modules.get('__main__'), 'SLIM', False)
    area = {}
    for i in main: f = lo[i].f; v = lo[i].v; area[i] = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1).sum()*(.5 if f.shape[1] == 3 else 1)*keep(hi[i])
    tot = sum(area.values()); low = []; want_ = []
    for n, i in enumerate(main):
        want = max(16, tris*1.55*area[i]/tot); lv, lf = red.reduce(*(red.cloth(lo[i]) if lo[i].name in ('cape', 'loinF', 'loinB') else (lo[i].v, lo[i].f)), want) if len(lo[i].f) > 3000 else (lo[i].v, lo[i].f); l = obj(f'l{i}', mesh('l', lv, lf)); have = kit._tris(l)
        if have > want*1.05: md = l.modifiers.new('d', 'DECIMATE'); md.ratio = want/have; md.use_collapse_triangulate = True; kit._active(l); bpy.ops.object.modifier_apply(modifier='d')
        P = np.empty(len(l.data.vertices)*3, 'f'); l.data.vertices.foreach_get('co', P); q = hi[i].copy(P.reshape(-1, 3)); W = weights(q, rig, special)
        for k, b in enumerate(rig.names):
            for v in np.nonzero(W[:, k] > .02)[0]:
                g = l.vertex_groups.get(b) or l.vertex_groups.new(name=b); g.add([int(v)], float(W[v, k]), 'REPLACE')
        a = l.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', np.full(len(l.data.polygons), i, 'i')); low.append(l); want_.append(want)
    kit.log('low', sum(kit._tris(l) for l in low), sorted([(kit._tris(l), hi[main[k]].name, round(want_[k])) for k, l in enumerate(low)])[-6:]); kit._active(low[0], *low); bpy.ops.object.join(); L = bpy.context.object; L.name = name; L.data.validate(); ('nocull' in sys.argv) or cull(L)
    have = kit._tris(L)
    if have > tris*1.03: md = L.modifiers.new('d', 'DECIMATE'); md.ratio = tris/have; md.use_collapse_triangulate = True; kit._active(L); bpy.ops.object.modifier_apply(modifier='d')
    L.data.materials.clear(); L.data.polygons.foreach_set('use_smooth', np.ones(len(L.data.polygons), bool)); kit._active(L); P_ = np.empty(len(L.data.vertices)*3, 'f'); L.data.vertices.foreach_get('co', P_); kit.log('small', kit._tris(L), 'bad points', int((~np.isfinite(P_)).sum()), 'repaired', L.data.validate(), 'groups', len(L.vertex_groups)); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); kit.log('edit'); bpy.ops.mesh.quads_convert_to_tris(quad_method='FIXED', ngon_method='CLIP'); bpy.ops.object.mode_set(mode='OBJECT'); pt = np.empty(len(L.data.polygons), 'i'); L.data.attributes['part'].data.foreach_get('value', pt); kit.log('uv'); import yunfold; yunfold.CLOTH[:] = [i for i, p in enumerate(hi) if p.name in ('cape', 'loinF', 'loinB', 'scarf')]; yunfold.unfold(L, scale=np.array([DENSITY.get(p.name, 1.) for p in hi])[pt]); kit.log('game triangles', kit._tris(L))
    WL = np.zeros((len(L.data.vertices), len(rig.names))); ix = [rig.names.index(g.name) for g in L.vertex_groups]
    for v in L.data.vertices:
        for g in v.groups: WL[v.index, ix[g.group]] = g.weight
    WL /= np.maximum(WL.sum(1, keepdims=True), 1e-6); rest = kit._pose(L.data, WL, A); part = np.empty(len(L.data.polygons), 'i'); L.data.attributes['part'].data.foreach_get('value', part); pc = np.array([col.get(i, 0) for i in range(len(hi))])[part]; R = []
    if slim:      # the big arrays are in the meshes now
        for p in hi: p.f = p.f[:4]; p.col = p.rough = p.metal = p.team = p.glow = None
        lo = None; gc.collect()
    def joined(ids):
        os_ = [obj('h', H[i]) for i in ids]; kit._active(os_[0], *os_); bpy.ops.object.join() if len(os_) > 1 else None; [bpy.data.meshes.remove(H[i]) for i in ids[1:] if H[i].users == 0]; return bpy.context.object
    for c in sorted(set(pc.tolist())):
        hs = [i for i in main if col[i] == c]; ds = [i for i, h in host.items() if col[h] == c]; g = [joined(hs)]+([joined(ds)] if ds else []); l = L.copy(); l.data = L.data.copy(); bpy.context.collection.objects.link(l); kit._drop(l.data, np.nonzero(pc != c)[0]); l.hide_render = True; R.append((g, l))
    img = bake(name, L, R, size//2 if fast else size, fast); L.data.vertices.foreach_set('co', rest.ravel()); L.data.update(); M = kit.bake_clips(moves); levels = [L]; stride = getattr(moves, 'stride', 0)*scale
    if scale != 1:   # heroes are modelled at human size
        P_ = np.empty(len(L.data.vertices)*3, 'f'); L.data.vertices.foreach_get('co', P_); L.data.vertices.foreach_set('co', P_*scale); L.data.update(); M[..., 3] *= scale; rig.head = {b: h*scale for b, h in rig.head.items()}
    SMALL_IDS[:] = [i for i, p in enumerate(hi) if p.name in SMALL]
    for r in lods: levels.append(lighter(L, r, [i for i, p in enumerate(hi) if p.name in HAIRY], c_=len(levels)))
    kit._write(name, rig, levels, M); open(os.path.join(kit.OUT, name+'.txt'), 'w').write(f'{name},{stride*2/.55:.3f},{max(v.co.z for v in L.data.vertices):.2f}'); kit.log('written')
    for h, l in R: [bpy.data.objects.remove(x) for x in (*h, l)]
    bpy.context.scene.cycles.device = 'CPU'; bpy.context.scene.cycles.max_bounces = 3; os.environ.get('LOOK') and kit.look(L, img, M, rig, name); return L
_CU = None
def _cull_part(k):
    ps, co, bvh = _CU; out = []
    for vs, n, c, i in ps[k::4]:
        if not any(kit._seen(bvh, p+n*.003*kit.SCALE, n) for p in (c, *[c.lerp(co[j], .85) for j in vs])): out.append(i)
    return out
def cull(L):
    """kit._cull on four processes."""
    import multiprocessing as mp; global _CU
    W = np.zeros((len(L.data.vertices), len(L.vertex_groups))); names = [g.name for g in L.vertex_groups]
    for v in L.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    own = kit._groups(names, W); groups = {}
    for p in L.data.polygons:
        s = {int(own[i]) for i in p.vertices}
        if len(s) == 1: groups.setdefault(s.pop(), []).append((tuple(p.vertices), p.normal.copy(), p.center.copy(), p.index))
    co = [v.co.copy() for v in L.data.vertices]; dead = []
    for ps in groups.values():
        _CU = (ps, co, kit.BVHTree.FromPolygons(co, [p[0] for p in ps]))
        with mp.get_context('fork').Pool(4) as pool: dead += sum(pool.map(_cull_part, range(4)), [])
    if dead:      # a rim of 4 cm next to everything visible of the same part stays: knees in the boots, arms in the sleeves show it when they bend
        from scipy.spatial import cKDTree
        n=len(L.data.polygons); C=np.empty(n*3,'f'); L.data.polygons.foreach_get('center',C); C=C.reshape(-1,3); pa=np.empty(n,'i'); L.data.attributes['part'].data.foreach_get('value',pa); h=np.zeros(n,bool); h[dead]=1; ok=h.copy()
        for i in np.unique(pa[h]):
            a=np.flatnonzero((pa==i)&h); b=np.flatnonzero((pa==i)&~h)
            if len(b) and len(pa[pa==i])>300: ok[a]=cKDTree(C[b]).query(C[a])[0]>.04*kit.SCALE
        dead=np.flatnonzero(ok).tolist(); kit._drop(L.data, dead)
    kit.log('hidden faces removed', len(dead))
def bake(name, L, rounds, size, fast):
    """Same output as kit._bake, but on the processor and with only the parts of one round in the scene (occlusion comes from the vertices)."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.max_bounces = 0; b = sc.render.bake; b.use_selected_to_active = True; b.cage_extrusion = .028*kit.SCALE; b.max_ray_distance = .07*kit.SCALE; b.margin = 0; b.use_clear = False; b.normal_g = 'NEG_Y'
    m = bpy.data.materials.new('game'); m.use_nodes = True; L.data.materials.append(m); L.hide_render = True; nt = m.node_tree; tex = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = tex; res = {}; al = [o for h, _ in rounds for o in h]
    for _, l in rounds: l.data.materials.clear(); l.data.materials.append(m)
    for ch, spp in (('color', 8), ('orm', 6), ('extra', 4), ('normal', 6)):
        i = bpy.data.images.new(f'{name}_{ch}', size, size, alpha=False, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; tex.image = i; kit.channel(ch); cy.samples = 1 if fast else spp; i.pixels.foreach_set(np.full(size*size*4, -9, np.float32)); i.update()
        for h, l in rounds:
            for o in al: o.hide_render = not any(o is x for x in h)
            l.hide_render = False; kit._active(l, *h); t = time.time(); bpy.ops.object.bake(type='NORMAL' if ch == 'normal' else 'EMIT'); l.hide_render = True; print('  bake', ch, round(time.time()-t, 1), flush=True)
        a = np.empty(size*size*4, np.float32); i.pixels.foreach_get(a); a = a.reshape(size, size, 4); res[ch] = kit._fill(a, a[..., 0] > -5); bpy.data.images.remove(i)
    kit.log('baked'); srgb = lambda x: np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-8)**(1/2.4)-.055); N = res['normal'][..., :3]; out = {}
    for k, a in (('C', np.dstack([srgb(np.clip(res['color'][..., :3], 0, 1)), res['extra'][..., 0]])), ('O', np.dstack([res['orm'][..., :3], res['extra'][..., 1]])), ('N', np.dstack([N, np.ones(N.shape[:2])]))):
        i = bpy.data.images.new(f'T_{name}_{k}', size, size, alpha=True); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel()); i.filepath_raw = os.path.join(kit.OUT, f'T_{name}_{k}.png'); i.file_format = 'PNG'; i.save(); out[k] = i
    return out
