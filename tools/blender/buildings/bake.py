"""Asset -> GLB: Hochmodell in Blender Cycles aufs Spielmodell backen, malen (paint.py), GLB schreiben."""
import bpy, addon_utils, numpy as np, time, os, io, json, struct
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from core import *
import paint
T0 = time.time()
def say(*a): print('%6.1fs' % (time.time() - T0), *a, flush=True)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); s.world = bpy.data.worlds.new('w'); return s
def mesh(name, V, F, N=None, UV=None, smooth=True, attrs={}):
    m = bpy.data.meshes.new(name); n = len(F); m.vertices.add(len(V)); m.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); m.loops.add(n * 3); m.loops.foreach_set('vertex_index', np.asarray(F, np.int32).ravel())
    m.polygons.add(n); m.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32)); m.update(calc_edges=True)
    if UV is not None: l = m.uv_layers.new(name='uv'); l.data.foreach_set('uv', np.asarray(UV, np.float32)[np.asarray(F).ravel()].ravel())
    for k, v in attrs.items(): a = m.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(v, np.float32).ravel())
    m.polygons.foreach_set('use_smooth', np.full(n, smooth)); 
    if N is not None: m.normals_split_custom_set_from_vertices(np.asarray(N, np.float32))
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def only(o):
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o

def curvature(s):
    """Kantenwert für Skulpturen aus der Oberflächenkrümmung."""
    N = vnormals(s.V, s.F); E = np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); n = len(s.V); c = np.bincount(E[:, 0], minlength=n).clip(1); P = s.V.copy()
    for _ in range(3): P = np.stack([np.bincount(E[:, 0], P[E[:, 1], k], n) / c for k in range(3)], 1)
    k = ((s.V - P) * N).sum(1); q = np.quantile(np.abs(k), .93) + 1e-9; s.edge[:] = np.maximum(s.edge, np.clip(k / q, 0, 1)); 

def lowpoly(A):
    """Charts fertigstellen: vereinfachen, verdeckte Flächen löschen, UV packen."""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    ch = [(pi, c) for pi, p in enumerate(A.pieces) for c in p.lp]
    for _, c in ch:
        if getattr(c, 'auto', None):
            o = mesh('d', c.V, c.F); only(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = c.auto / len(c.F); bpy.ops.object.modifier_apply(modifier='d'); me = o.data; me.calc_loop_triangles()
            c.V = np.array([v.co[:] for v in me.vertices]); c.F = np.array([t.vertices[:] for t in me.loop_triangles]); c.UV = np.zeros((len(c.V), 2)); bpy.data.objects.remove(o)
    # Sichtbarkeit
    V = np.concatenate([c.V for _, c in ch]); off = np.cumsum([0] + [len(c.V) for _, c in ch]); F = np.concatenate([c.F + o for (_, c), o in zip(ch, off)]); tri = V[F]; nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ar = np.linalg.norm(nn, axis=1) / 2; nn = nn / np.maximum(ar[:, None] * 2, 1e-12)
    B = BVHTree.FromPolygons([tuple(v) for v in V.tolist()], F.tolist()); k = np.arange(40) + .5; ph = k * 2.39996; zz = 1 - k / 40 * 1.12; dirs = np.stack([np.sqrt(np.maximum(0, 1 - zz ** 2)) * np.cos(ph), zz, np.sqrt(np.maximum(0, 1 - zz ** 2)) * np.sin(ph)], 1); vis = np.zeros(len(F)); bary = np.array([[1/3, 1/3, 1/3], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7]]); DV = [Vector(d) for d in dirs]
    for i in range(len(F)):
        if ar[i] < 1e-7: continue
        up = dirs @ nn[i]; ok = np.where(up > .04)[0]
        for b in (bary if ar[i] > .01 else bary[:1]):
            p = b @ tri[i] + nn[i] * .012
            if p[1] < -.02: continue
            P = Vector(p); vis[i] += sum(up[j] for j in ok if B.ray_cast(P, DV[j], 60.)[0] is None) / (4 if ar[i] > .01 else 1)
    vis /= 40; o = 0
    for (_, c), s0 in zip(ch, off):
        n = len(c.F); vv = vis[o:o + n]; aa = ar[o:o + n]; o += n; keep = vv > .0012; c.F = c.F[keep]; c.vis = (vv * aa)[keep].sum() / max(aa[keep].sum(), 1e-9) if keep.any() else 0
    ch = [(i, c) for i, c in ch if len(c.F)]; say('Dreiecke', len(F), '-> sichtbar', sum(len(c.F) for _, c in ch))
    # Smart-UV für freie Formen
    au = [c for _, c in ch if hasattr(c, 'auto')]
    if au:
        off = np.cumsum([0] + [len(c.V) for c in au]); o = mesh('s', np.concatenate([c.V for c in au]), np.concatenate([c.F + k for c, k in zip(au, off)])); o.data.uv_layers.new(name='uv'); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=0.001, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT')
        uv = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); bpy.data.objects.remove(o); q = 0
        for c in au:
            u = uv[q:q + len(c.F)]; q += len(c.F); N = vnormals(c.V, c.F); t = c.V[c.F]; a3 = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum(); e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; a2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum()
            key = np.c_[c.F.ravel(), np.round(u.reshape(-1, 2) * 1e5)].astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = c.F.ravel()[idx]; c.V = c.V[vi]; c.N = N[vi]; c.UV = u.reshape(-1, 2)[idx] * np.sqrt(a3 / max(a2, 1e-12)); c.F = inv.reshape(-1, 3)
    for _, c in ch:                                                             # Naht am Zylinder: gemeinsame Normale
        if c.N is None:
            if getattr(c, 'wrap', False): k = np.round(c.V, 4); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); c.N = vnormals(c.V[idx], inv[c.F])[inv]
            else: c.N = vnormals(c.V, c.F)
    # Packen
    own = [(i, c) for i, c in ch if getattr(c, 'share', None) is None]
    for i, c in own: c.k = c.d * (.5 + .5 * min(1., c.vis * 2.6)); c.UV0 = c.UV * c.k
    off = np.cumsum([0] + [len(c.V) for _, c in own]); V = np.concatenate([c.V for _, c in own]); UV = np.concatenate([c.UV0 for _, c in own]); F = np.concatenate([c.F + k for (_, c), k in zip(own, off)])
    o = mesh('p', V, F, UV=UV / 100); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0022, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.zeros(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', uv); U = np.zeros((len(V), 2)); U[F.ravel()] = uv.reshape(-1, 2); bpy.data.objects.remove(o)
    e = V[F[:, 1]] - V[F[:, 0]]; eu = U[F[:, 1]] - U[F[:, 0]]; ppm = np.median(np.linalg.norm(eu, axis=1) / np.maximum(np.linalg.norm(e, axis=1), 1e-6)); cov = 0.5 * np.abs(np.cross(np.c_[U[F[:, 1]] - U[F[:, 0]], 0 * F[:, 0]], np.c_[U[F[:, 2]] - U[F[:, 0]], 0 * F[:, 0]])[:, 2]).sum()
    q = 0; lu = uv.reshape(-1, 2)
    for (_, c), k in zip(own, off):                                             # Ecken an echten UV-Grenzen trennen (nur an einer Spitze verbundene Dreiecke packt Blender getrennt)
        c.Uvert = U[k:k + len(c.V)]; n = c.F.size; l = lu[q:q + n]; q += n; key = np.c_[c.F.ravel(), np.rint(l * 1e6)].astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        v = c.F.ravel()[idx]; c.V, c.N, c.UV, c.F = c.V[v], c.N[v], l[idx], inv.ravel().reshape(-1, 3)
    for _, c in ch:
        s = getattr(c, 'share', None)
        if s is not None and hasattr(s, 'Uvert'): c.UV = s.Uvert
    ch = [(i, c) for i, c in ch if hasattr(c, 'UV0') or hasattr(getattr(c, 'share', None), 'Uvert')]
    say('gepackt: Deckung %.0f%%, %d px/m bei 2048, %d Inseln' % (cov * 100, ppm * 2048, len(own))); return ch, own, ppm

def bake(A, res=2048, ss=1, ao_samples=24):
    s = reset(); 
    for p in A.pieces:
        if getattr(p.hp, 'curv', False) or p.lp and hasattr(p.lp[0], 'auto') and p.lp[0].auto: curvature(p.hp)
    ch, own, ppm = lowpoly(A); G = lambda i: np.array([i % 12, (i // 12) % 12, i // 144]) * 24.
    H = Soup.join([p.hp for p in A.pieces]); pid = np.concatenate([np.full(len(p.hp.V), i) for i, p in enumerate(A.pieces)]); ex = np.stack([pid % 12, pid // 12 % 12, pid // 144], 1) * 24.; NH = vnormals(H.V, H.F); say('Hochmodell', len(H.F), 'Dreiecke')
    hp = mesh('hp', H.V + ex, H.F, attrs=dict(p1=H.lc + 5, p2=np.stack([H.mat, H.rnd, H.edge], 1), p3=np.stack([H.mask, H.aux + 2, np.ones(len(H.V))], 1), p4=H.V + 50, p5=NH + 2))
    off = np.cumsum([0] + [len(c.V) for _, c in own]); V = np.concatenate([c.V for _, c in own]); N = np.concatenate([c.N for _, c in own]); U = np.concatenate([c.UV for _, c in own]); F = np.concatenate([c.F + k for (_, c), k in zip(own, off)]); lx = np.concatenate([np.repeat(G(i)[None], len(c.V), 0) for i, c in own]); ext = np.concatenate([np.full(len(c.V), A.pieces[i].ext) for i, c in own])
    lpid = np.concatenate([np.full(len(c.V), i) for i, c in own]); _, inv = np.unique(np.c_[np.round(V, 3), lpid], axis=0, return_inverse=True); inv = inv.ravel(); D = np.stack([np.bincount(inv, N[:, k])[inv] for k in range(3)], 1); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); g = np.maximum((D * N).sum(1, keepdims=True), .45); cage = V + D / g * ext[:, None]
    lo = mesh('lp', V + lx, F, N, U); cg = mesh('cg', cage + lx, F, N, U); cg.hide_render = True; asm = mesh('asm', V, F, N, U); gr = mesh('gr', [[-40, 0, -40], [40, 0, -40], [40, 0, 40], [-40, 0, 40]], np.array([[0, 2, 1], [0, 3, 2]]))
    M = bpy.data.materials.new('m'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); at = nt.nodes.new('ShaderNodeAttribute'); nt.links.new(at.outputs['Vector'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface']); hp.data.materials.append(M)
    ML = bpy.data.materials.new('l'); ML.use_nodes = True; ti = ML.node_tree.nodes.new('ShaderNodeTexImage'); ML.node_tree.nodes.active = ti; lo.data.materials.append(ML); asm.data.materials.append(ML)
    b = s.render.bake; b.use_selected_to_active = True; b.use_cage = True; b.cage_object = cg; b.margin = 0; b.use_clear = True; b.max_ray_distance = .9; R_ = {}
    def run(key, typ, samples, r=res * ss, attr=None, target=lo, sel=True, **kw):
        img = bpy.data.images.new(key, r, r, alpha=False, float_buffer=True, is_data=True); ti.image = img; s.cycles.samples = samples; b.use_selected_to_active = sel
        if attr: at.attribute_name = attr
        for x in s.objects: x.select_set(False)
        hp.select_set(sel); target.select_set(True); bpy.context.view_layer.objects.active = target; hp.hide_render = not sel; asm.hide_render = sel; gr.hide_render = sel; lo.hide_render = not sel; cg.hide_render = True
        bpy.ops.object.bake(type=typ, use_clear=True, margin=0, use_selected_to_active=sel, **kw); a = np.zeros(r * r * 4, np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img); say('  gebacken', key); return a.reshape(r, r, 4)[..., :3]
    b.normal_g = 'POS_Y'
    for k in ('p1', 'p2', 'p3', 'p4', 'p5'): R_[k] = run(k, 'EMIT', 1, attr=k).astype(np.float16 if k in ('p2', 'p3', 'p5') else np.float32)
    R_['nrm'] = run('nrm', 'NORMAL', 1, normal_space='TANGENT').astype(np.float16)
    s.world.light_settings.distance = .3; R_['ao1'] = run('ao1', 'AO', max(8, ao_samples // 2), r=res)[..., 0]
    s.world.light_settings.distance = 3.; R_['ao2'] = run('ao2', 'AO', ao_samples * 2, r=res // 2, target=asm, sel=False)[..., 0]
    for k in ('ao1', 'ao2'): 
        a = R_[k]; f = res * ss // a.shape[0]; a = gaussian_filter(a, .7) if k == 'ao1' else a; R_[k] = np.kron(a, np.ones((f, f), np.float32)) if f > 1 else a
    say('Karten fertig'); return ch, R_, ppm

def compose(R_, ppm, ymax, res=2048, ss=1):
    r = res * ss; ok = R_['p3'][..., 2] > .5; ao2 = R_['ao2']; f = np.where(ok.ravel())[0]; g = lambda k: R_[k].reshape(r * r, -1)[f]
    parts = []
    for i in range(0, len(f), 2500000):                                         # in Happen malen, spart Arbeitsspeicher
        j = f[i:i + 2500000]; h_ = lambda k: R_[k].reshape(r * r, -1)[j].astype(np.float32); p2, p3 = h_('p2'), h_('p3')
        parts.append(paint.paint_all(dict(lc=h_('p1') - 5, mat=p2[:, 0], rnd=p2[:, 1], edge=p2[:, 2], mask=p3[:, 0], aux=p3[:, 1] - 2, w=h_('p4') - 50, n=h_('p5') - 2, ao1=h_('ao1')[:, 0], ao2=h_('ao2')[:, 0], ymax=np.full(len(j), ymax, np.float32))))
    base, mask, h, ro, me, em, ao = [np.concatenate(q) for q in zip(*parts)]; del parts
    idx = distance_transform_edt(~ok, return_distances=False, return_indices=True); fl = idx[0] * r + idx[1]
    def full(a): x = np.zeros((r * r,) + a.shape[1:], np.float32); x[f] = a; return x[fl].reshape((r, r) + a.shape[1:])
    HT = full(h); nx = full(g('nrm')) * 2 - 1; s = ppm * r; dy, dx = np.gradient(HT); K = 1.25; n2 = nx.copy(); n2[..., 0] -= dx * s * K; n2[..., 1] -= dy * s * K
    bad = np.linalg.norm(nx, axis=-1) < .3; n2[bad] = (0, 0, 1); n2 /= np.linalg.norm(n2, axis=-1, keepdims=True)
    def dn(a):
        if ss == 1: return a
        return a.reshape((res, ss, res, ss) + a.shape[2:]).mean((1, 3))
    B, Mk, N2, RO, ME, EM, AO = dn(full(base)), dn(full(mask)), dn(n2), dn(full(ro)), dn(full(me)), dn(full(em)), dn(full(ao)); N2 /= np.linalg.norm(N2, axis=-1, keepdims=True); say('gemalt'); return dict(base=np.dstack([B, Mk]), nrm=N2 * .5 + .5, orm=np.dstack([.5 + .5 * AO, RO, ME]), em=EM)
def webp(a, q, mode, exact=False, size=None):
    im = Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8), mode)
    if size and size != im.size[0]: im = im.resize((size, size), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, exact=exact, alpha_quality=85); return b.getvalue()

def write_glb(path, name, ch, nodes, maps, tex=2048, q=(78, 68, 68)):
    off = np.cumsum([0] + [len(c.V) for _, c in ch]); V = np.concatenate([c.V for _, c in ch]).astype(np.float32); N = np.concatenate([c.N for _, c in ch]); U = np.concatenate([c.UV for _, c in ch]); F = np.concatenate([c.F + k for (_, c), k in zip(ch, off)])
    u, inv = np.unique(F.ravel(), return_inverse=True); V, N, U = V[u], N[u], U[u]; F = inv.reshape(-1, 3); N = np.c_[np.rint(np.clip(N, -1, 1) * 127), 0 * N[:, 0]].astype(np.int8); U = np.rint(np.clip(np.c_[U[:, 0], 1 - U[:, 1]], 0, 1) * 65535).astype(np.uint16)
    has_em = maps['em'].max() > .05; img = [webp(maps['base'], q[0], 'RGBA', True, tex), webp(maps['nrm'], q[1], 'RGB', False, tex), webp(maps['orm'], q[2], 'RGB', False, tex // 2)] + ([webp(maps['em'], 80, 'RGB', False, tex // 4)] if has_em else [])
    big = len(V) > 65535; I = F.astype(np.uint32 if big else np.uint16).ravel(); buf = b''; bv = []
    def add(b, target=None, stride=None):
        nonlocal buf; buf += b'\0' * (-len(buf) % 4); d = dict(buffer=0, byteOffset=len(buf), byteLength=len(b)); buf += b
        if target: d['target'] = target
        if stride: d['byteStride'] = stride
        bv.append(d); return len(bv) - 1
    acc = [dict(bufferView=add(V.tobytes(), 34962), componentType=5126, count=len(V), type='VEC3', min=V.min(0).tolist(), max=V.max(0).tolist()), dict(bufferView=add(N.tobytes(), 34962, 4), componentType=5120, normalized=True, count=len(V), type='VEC3'), dict(bufferView=add(U.tobytes(), 34962), componentType=5123, normalized=True, count=len(V), type='VEC2'), dict(bufferView=add(I.tobytes(), 34963), componentType=5125 if big else 5123, count=len(I), type='SCALAR')]
    ims = [dict(bufferView=add(b), mimeType='image/webp') for b in img]; tx = [dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=i))) for i in range(len(ims))]
    mat = dict(name=name, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=2)), normalTexture=dict(index=1), occlusionTexture=dict(index=2))
    if has_em: mat.update(emissiveTexture=dict(index=3), emissiveFactor=[1, 1, 1])
    ns = [dict(name=name, mesh=0)] + [dict(name=n, translation=[round(v, 4) for v in p], rotation=[0, float(np.sin(np.radians(y) / 2)), 0, float(np.cos(np.radians(y) / 2))], scale=[k] * 3) for n, p, y, k in nodes]
    js = dict(asset=dict(version='2.0', generator='Footmen Baukasten'), extensionsUsed=['EXT_texture_webp', 'KHR_mesh_quantization'], extensionsRequired=['EXT_texture_webp', 'KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(ns))))], nodes=ns, meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3, material=0)])], materials=[mat], samplers=[dict(magFilter=9729, minFilter=9987)], textures=tx, images=ims, accessors=acc, bufferViews=bv, buffers=[dict(byteLength=len(buf) + (-len(buf) % 4))])
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); buf += b'\0' * (-len(buf) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 20 + 8 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)
    say(path, '%d KB' % (os.path.getsize(path) // 1024), len(F), 'Dreiecke,', len(V), 'Ecken; Bilder KB', [len(b) // 1024 for b in img])

# ---------------------------------------------------------------- schnelle Vorschau des Hochmodells
PAL = {STONE: (176, 167, 150), ROCK: (92, 90, 90), TILE: (50, 95, 175), WOOD: (92, 64, 42), IRON: (70, 72, 78), GOLD: (190, 146, 70), BONE: (215, 200, 165), HIDE: (134, 100, 64), CLOTH: (150, 30, 34), ROPE: (150, 122, 80), GLOW: (255, 130, 40), STATUE: (205, 200, 188), VOID: (20, 18, 16), EARTH: (90, 70, 48), PAINT: (150, 30, 34), CRYSTAL: (130, 190, 220), LIVEWOOD: (120, 98, 76), LEAF: (90, 110, 52), ASH: (62, 56, 54), SILVER: (186, 192, 202)}
def preview(As, path, res=(1500, 800), samples=24, low=False, views=None, gap=15., team=(50, 95, 175)):
    """As nebeneinander; views = Liste (yaw, pitch) je Reihe."""
    s = reset(); s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = samples; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; views = views or [(25, 38)]
    M = bpy.data.materials.new('m'); M.use_nodes = True; nt = M.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'; nt.links.new(at.outputs['Vector'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .75
    for j, (yw, pit) in enumerate(views):
        for i, A in enumerate(As):
            H = Soup.join([p.hp for p in A.pieces]) if not low else None
            if low: V = np.concatenate([c.V for p in A.pieces for c in p.lp]); o_ = np.cumsum([0] + [len(c.V) for p in A.pieces for c in p.lp]); F = np.concatenate([c.F + k for c, k in zip([c for p in A.pieces for c in p.lp], o_)]); col = np.full((len(V), 3), .4)
            else:
                V, F = H.V, H.F; pal = np.array([PAL.get(k, (128,) * 3) for k in range(20)]) / 255.; c = pal[H.mat.astype(int)]; tm = np.array(team) / 255; c = c * (1 - .85 * H.mask[:, None]) + tm * .85 * H.mask[:, None]; c = c * (1 + .3 * (H.rnd[:, None] - .5)) * np.where(H.aux < -.4, .5, 1)[:, None]; c = np.clip(c + H.edge[:, None] * .06, 0, 1); col = c ** 2.2
            P = ap(R('y', yw), V); X = P[:, [0]] + (i - (len(As) - 1) / 2) * gap; Q = np.c_[X, -P[:, 2], P[:, 1]]; o = mesh('a%d%d' % (i, j), Q, F, attrs=dict(col=col), smooth=not low); o.data.materials.append(M); o.location.y = j * 200.
        g = mesh('g', [[-60, -60, 0], [60, -60, 0], [60, 60, 0], [-60, 60, 0]], np.array([[0, 1, 2], [0, 2, 3]]), attrs=dict(col=np.full((4, 3), .13))); g.data.materials.append(M); g.location.y = j * 200.
    L = bpy.data.lights.new('s', 'SUN'); L.energy = 3.6; L.angle = .02; L.color = (1, .93, .82); lo = bpy.data.objects.new('s', L); s.collection.objects.link(lo); from mathutils import Vector; lo.rotation_euler = Vector((-.45, -.35, .8)).to_track_quat('Z', 'Y').to_euler()
    s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .45, .62, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .75
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; ims = []
    for j, (yw, pit) in enumerate(views):
        D = 60; cam.data.lens_unit = 'FOV'; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = 2 * np.arctan(max(gap * len(As) / (2 * D * res[0] / res[1]), 8.5 / D)); a = np.radians(pit); cam.location = (0, j * 200 - np.cos(a) * D, 4 + np.sin(a) * D); cam.rotation_euler = (np.pi / 2 - a, 0, 0); cam.data.sensor_fit = 'VERTICAL'
        s.render.filepath = path + '.%d.png' % j; bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).convert('RGB'))
    W = Image.new('RGB', (res[0], res[1] * len(ims))); [W.paste(im, (0, k * res[1])) for k, im in enumerate(ims)]; W.save(path); [os.remove(path + '.%d.png' % k) for k in range(len(ims))]; say(path)
