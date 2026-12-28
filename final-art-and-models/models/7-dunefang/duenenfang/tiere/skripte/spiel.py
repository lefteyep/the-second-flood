"""python spiel.py wolf|hyaene|mastodon spiel|voll : finished pieces (<name>.pkl) -> one mesh, one material, baked textures, 35 flat joints -> aus/<ID>[_voll].glb
Painted coat (baked from the real fur) on a slightly swollen body plus slender solid locks (fell/LIESMICH.md). The jaw is closed here."""
import sys, os, io, json, struct, time, pickle, importlib, numpy as np, bpy
from bau import *; import kopf
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
from scipy.spatial import cKDTree
from scipy.cluster.vq import kmeans2
from PIL import Image
ID = dict(wolf='DU_GoldWolf', hyaene='DU_Hyena', mastodon='DU_Mastodon'); T0 = time.time(); log = lambda *a: print(f'{time.time()-T0:5.0f}s', *a, flush=True)
ST = 1/16; NB = 128                                           # foot of the texture: colours of the locks
# triangles per group of pieces; locks per level: number, width in cm (min, max), rows
CFG = dict(spiel=dict(size=2048, parts=dict(body=5200, head=4400, tooth=760, flesh=170, tongue=110, eye=180, claw=560, strap=1000, plate=260, scarf=2200, tail=3300, cloth=3600, muzzle=1500, muzzlejaw=260, tusk=700, band=720, horn=700, cord=1000), lods=(1, .29, .085), locks=((2300, 1.5, 3.2, (0, 1, 3, 4)), (560, 2.8, 5.5, (0, 2, 4)), (150, 5.0, 9., (0, 2, 4)))),
           voll=dict(size=4096, parts=dict(body=30000, head=52000, tooth=6000, flesh=1500, tongue=1000, eye=3000, claw=5000, strap=9000, plate=8000, scarf=14000, tail=42000, cloth=46000, muzzle=26000, muzzlejaw=4000, muzzlestud=6000, muzzlejawstud=1600, tusk=14000, band=14000, horn=12000, cord=16000, platestud=5000), lods=(1,), locks=((26000, .9, 2.2, (0, 1, 2, 3, 4)),)))
lin = lambda c: np.where(c <= .04045, c/12.92, ((np.clip(c, 0, 1)+.055)/1.055)**2.4); srgb = lambda x: np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-8)**(1/2.4)-.055)
group = lambda m: m.name or m.kind
ROUND = dict(body=0, head=0, coat=0, headcoat=0, scarf=1, tail=1, cloth=1)
def me(name, v, f, attrs=None, n=None):
    m = bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co', v.astype('f').ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.astype('i').ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(len(f), dtype='i')*3); m.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); m.update(calc_edges=True)
    for k, a in (attrs or {}).items(): x = m.attributes.new(k, 'FLOAT_COLOR', 'POINT'); x.data.foreach_set('color', a.astype('f').ravel())
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def act(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[0]
def read(o):
    m = o.data; v = np.empty(len(m.vertices)*3, 'f'); m.vertices.foreach_get('co', v); m.calc_loop_triangles(); f = np.empty(len(m.loop_triangles)*3, 'i'); m.loop_triangles.foreach_get('vertices', f); l = np.empty(len(f), 'i'); m.loop_triangles.foreach_get('loops', l); uv = None
    if m.uv_layers: u = np.empty(len(m.loops)*2, 'f'); m.uv_layers.active.data.foreach_get('uv', u); uv = u.reshape(-1, 2)[l]
    return v.reshape(-1, 3).astype(float), f.reshape(-1, 3), uv
def reduce(o, n):
    k = len(o.data.polygons)
    if k > n: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n/k; d.use_collapse_triangulate = True; act(o); bpy.ops.object.modifier_apply(modifier='d')
    o.data.validate(); return o
def occlusion(ms, cell=.012):
    P = np.concatenate([m.v for m in ms if m.kind != 'fur']); lo = P.min(0)-.3; n = np.ceil((P.max(0)+.3-lo)/cell).astype(int)+1; g = np.zeros(n, np.float32); i = ((P-lo)/cell+.5).astype(int); g[i[:, 0], i[:, 1], i[:, 2]] = 1; lev = [(gaussian_filter(g, s), d, k) for s, d, k in ((1.6, .03, 2.6), (5., .09, 3.2))]; out = []
    for m in ms:
        N = m.n if m.n is not None else vnorm(m.v, m.f); o = 0
        for G, d, k in lev: q = lambda p: map_coordinates(G, ((p-lo)/cell).T, order=1, mode='constant'); o = o+k*np.clip(q(m.v+N*d)-.42*q(m.v-N*d), 0, 1)
        out.append(np.clip(1-o, .15, 1))
    return out
def swell(b, coat):
    """how far the coat stands above the skin (60 % of the locks' height), smooth"""
    N = vnorm(b.v, b.f); i = np.arange(len(coat.v)) % 15 == 7; q = coat.v[i]; r = coat.v[np.arange(len(coat.v)) % 15 == 1]; _, j = cKDTree(b.v[::5]).query(r); j = j*5; h = np.clip(((q-b.v[j])*N[j]).sum(1), 0, .09); s = np.zeros(len(b.v)); c = s.copy(); np.add.at(s, j, h); np.add.at(c, j, 1); T = cKDTree(b.v[j]); d, k = T.query(b.v, k=24); w = np.exp(-(d/.03)**2)+1e-9; return (h[k]*w).sum(1)/w.sum(1)*.62*np.clip(1.6-d[:, 0]/.03, 0, 1), N
def gaussian_nb(v, u): t = cKDTree(v[::9]); _, j = t.query(v, k=12); return u[::9][j].mean(1)
def lows(D, C, A):
    g = {}
    for m in D['m']:
        if m.kind != 'fur' and C['parts'].get(group(m), 0): g.setdefault(group(m), []).append(m)
    out = []; coat = {('body' if m.name == 'coat' else 'head'): m for m in D['m'] if m.kind == 'fur'}
    for k, ms in g.items():
        if k == 'band' and C['size'] < 4096: ms = [x for x in ms if np.ptp(x.v[:, 2]) > .2]      # rivets are baked onto the bands
        m = join(ms) if len(ms) > 1 else ms[0]; v, f = m.v, m.f
        if k == 'band': v = v+vnorm(v, f)*.012
        if k in coat: s, N = swell(m, coat[k]); e_ = np.isin(m.J, [D['names'].index(x) for x in ('earL', 'earR') if x in D['names']]); s = s*(1-.85*np.clip(1.4*(e_*m.W).sum(1), 0, 1)); v = v+N*s[:, None]
        if k == 'body':
            cv = np.concatenate([q.v[:len(q.v)//2][::3] for q in D['m'] if q.name in ('tail', 'cloth')]); T = cKDTree(cv); d, j = T.query(v); e = cv[j]-v; h = (e*N).sum(1); lat = np.linalg.norm(e-N*h[:, None], axis=1); u = np.clip(1-(lat-.012)/.02, 0, 1)*(h > -.02)*(h < .16); u = gaussian_nb(v, u); v = v-N*(u*(.035 if D['k'] < 2 else .06))[:, None]; D['under'] = u
        if k in ('tail', 'cloth', 'scarf'):      # one layer is enough, the material shows both sides
            h = len(v)//2; o = (f < h).all(1)
            if .3 < o.mean() < .7: f = f[o]; u, i = np.unique(f, return_inverse=True); v = v[u]; f = i.reshape(-1, 3)
        if len(f) < 100000: _, i0, i1 = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); f = i1.ravel()[f]; v = v[i0]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]      # doubled points at the poles stop the reducing
        o = reduce(me(k, v, f), C['parts'][k]); V, F, _ = read(o); bpy.data.objects.remove(o); _, j = cKDTree(m.v).query(V, k=4); W = np.zeros((len(V), len(D['names'])))
        for q in range(4):
            for z in range(3): np.add.at(W, (np.arange(len(V)), m.J[j[:, q], z]), m.W[j[:, q], z])
        if k in ('tail', 'cloth'):
            b = [q for q in D['m'] if q.name == 'body'][0]; _, j = cKDTree(b.v[::7]).query(V, k=6); w2 = np.zeros_like(W)
            for q in range(6):
                for z in range(3): np.add.at(w2, (np.arange(len(V)), b.J[j[:, q]*7, z]), b.W[j[:, q]*7, z]/6)
            hx = np.interp(V[:, 0], np.percentile(V[:, 0], [2, 45]), [.80, .30])[:, None]; W = W/W.sum(1, keepdims=True)*(1-hx)+w2*hx   # the back end lies on the moving rump
        J, W = top3(W); out.append((k, V, F, J, W)); log(k, len(f), '->', len(F))
    return out
def bake(hi, ao, low, uvs, size, rounds):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; y = s.cycles; y.device = 'CPU'; y.use_denoising = False; y.max_bounces = 0; b = s.render.bake; b.use_selected_to_active = True; b.margin = 0; b.use_clear = False; mt = bpy.data.materials.new('hi'); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); em = t.nodes.new('ShaderNodeEmission'); bs = t.nodes.new('ShaderNodeBsdfDiffuse'); ou = t.nodes.new('ShaderNodeOutputMaterial'); at = t.nodes.new('ShaderNodeAttribute'); t.links.new(at.outputs['Color'], em.inputs[0]); lm = bpy.data.materials.new('lo'); lm.use_nodes = True; tx = lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active = tx; im = {}
    for ch in 'CMN': im[ch] = bpy.data.images.new(ch, size, size, alpha=False, float_buffer=True); im[ch].colorspace_settings.name = 'Non-Color'; im[ch].pixels.foreach_set(np.full(size*size*4, -9, np.float32))
    for r in range(3):
        ids = [i for i, m in enumerate(hi) if ROUND.get(group(m), 2) == r]; q = [n for n, a in enumerate(low) if ROUND.get(a[0], 2) == r]
        if not q: continue
        v = np.concatenate([hi[i].v for i in ids]); o_ = np.cumsum([0]+[len(hi[i].v) for i in ids]); f = np.concatenate([hi[i].f+o for i, o in zip(ids, o_)]); c = np.concatenate([np.c_[lin(hi[i].c)*(1-.45*(1-ao[i]))[:, None], 0*ao[i]+1] for i in ids]); mm = np.concatenate([np.c_[ao[i], hi[i].r, hi[i].m, 0*ao[i]+1] for i in ids]); tt = np.concatenate([hi[i].t for i in ids]); mm[:, 2] = np.where(tt > .02, 0, mm[:, 2]); H = me('h', v, f, dict(C=c, M=mm)); H.data.materials.append(mt)
        lv = np.concatenate([low[n][1] for n in q]); lo_ = np.cumsum([0]+[len(low[n][1]) for n in q]); L = me('l', lv, np.concatenate([low[n][2]+o for n, o in zip(q, lo_)])); L.data.uv_layers.new(name='UV').data.foreach_set('uv', np.concatenate([uvs[n] for n in q]).reshape(-1, 2).astype('f').ravel()); L.data.materials.append(lm); b.cage_extrusion, b.max_ray_distance = ((.045, .13), (.03, .07), (.012, .03))[r]
        for ch in 'CMN':
            tx.image = im[ch]; at.attribute_name = ch if ch != 'N' else 'C'; [t.links.remove(x) for x in list(ou.inputs[0].links)]; t.links.new((bs if ch == 'N' else em).outputs[0], ou.inputs[0]); y.samples = dict(C=10, M=4, N=10)[ch]; act(L, H); H.select_set(True); bpy.context.view_layer.objects.active = L; bpy.ops.object.bake(type='NORMAL' if ch == 'N' else 'EMIT')
        bpy.data.objects.remove(H); bpy.data.objects.remove(L); log('baked round', r)
    out = {}
    for ch, i in im.items():
        a = np.empty(size*size*4, np.float32); i.pixels.foreach_get(a); a = a.reshape(size, size, 4)[..., :3]; bad = a.min(-1) < -5
        if ch == 'C': jj = distance_transform_edt(bad, return_distances=False, return_indices=True); cover = ~bad
        out[ch] = a[jj[0], jj[1]]
    return out, cover
def locks(D, n, lo, hi_, rows, pick, K):
    """slender locks taken from the full coat, only broader; whole lock on its root's joints"""
    c = pick['c']; i = pick['order'][:n]; X = c.v.reshape(-1, 5, 3, 3)[i][:, list(rows)]; N = c.n.reshape(-1, 5, 3, 3)[i][:, list(rows)]; m = X[:, :, 1:2]; w = np.linalg.norm(X[:, :, 2]-X[:, :, 0], axis=-1).max(1); L = np.linalg.norm(X[:, -1, 1]-X[:, 0, 1], axis=1); want = np.clip(L*.13, lo/100, hi_/100); X = m+(X-m)*(want/np.maximum(w, 1e-5))[:, None, None, None]; Nr = nrm(N[:, 0, 1]); sd = nrm(X[:, :, 2]-X[:, :, 0]+1e-9); N = np.stack([nrm(Nr[:, None]-sd*.2), np.repeat(Nr[:, None], len(rows), 1), nrm(Nr[:, None]+sd*.2)], 2)
    R = len(rows)-1; V = np.concatenate([X[:, :R].reshape(len(i), -1, 3), X[:, R, 1:2]], 1); Nn = np.concatenate([N[:, :R].reshape(len(i), -1, 3), N[:, R, 1:2]], 1); k = V.shape[1]; F = []
    for r in range(R-1):
        for q in (0, 1): a = r*3+q; F += [(a, a+1, a+4), (a, a+4, a+3)]
    a = (R-1)*3; F += [(a, a+1, k-1), (a+1, a+2, k-1)]; F = np.array(F); t = np.array(rows)/4; U = np.r_[np.stack([np.tile([.2, .5, .8], R), np.repeat(t[:R], 3)], -1), [[.5, 1.]]]; b = pick['b'][i]; UV = np.stack([(b[:, None]+U[None, :, 0])/NB, np.broadcast_to((.05+.9*U[:, 1])*ST, (len(i), k))], -1)
    fn = np.cross(V[:, F[:, 1]]-V[:, F[:, 0]], V[:, F[:, 2]]-V[:, F[:, 0]]).sum(1); flip = (fn*Nr).sum(1) < 0; Fa = np.repeat(F[None], len(i), 0); Fa[flip] = Fa[flip][:, :, ::-1]; Fa = (Fa+np.arange(len(i))[:, None, None]*k).reshape(-1, 3); J = np.repeat(c.J.reshape(-1, 15, 3)[i][:, :1], k, 1).reshape(-1, 3); W = np.repeat(c.W.reshape(-1, 15, 3)[i][:, :1], k, 1).reshape(-1, 3); return V.reshape(-1, 3), Nn.reshape(-1, 3), UV.reshape(-1, 2), Fa, J, W
def choose(D, A):
    c = [m for m in D['m'] if m.name == 'coat'][0]; X = c.v.reshape(-1, 5, 3, 3); L = np.linalg.norm(X[:, -1, 1]-X[:, 0, 1], axis=1); rng = np.random.default_rng(3); p = np.clip((L-.05)/.12, 0, 1)**1.5*(X[:, 0, 1, 2] > .25*np.percentile(X[..., 2], 99)*.9); ld = getattr(c, 'lead', np.ones(len(L))); p = p*(ld+(.5 if D.get('voll') else .02)); o = np.argsort(-(rng.random(len(L))**(1/np.maximum(p, 1e-6))))
    C = c.c.reshape(-1, 5, 3, 3)[:, :, 1]; E = C[:, :2].mean(1)*C.mean((0, 1))/C[:, :2].mean((0, 1)) if D['k'] == 1 else C.mean(1); q = np.arange(len(C)); s = rng.choice(q, min(9000, len(q)), False); cen, _ = kmeans2(E[s], NB, seed=1, minit='++'); _, b = cKDTree(cen).query(E); pal = np.stack([C[b == i].mean(0) if (b == i).any() else np.repeat(cen[i][None], 5, 0) for i in range(NB)]); pal = pal/pal.mean(1, keepdims=True)*1; pal = (cen*(1-D['mix'])+cen.mean(0)*D['mix'])[:, None]*np.array([.74, .90, 1.0, 1.06, 1.12])[None, :, None]; return dict(c=c, order=o, b=b, pal=np.clip(pal, 0, 1))
def write(path, name, levels, H, names, tex, size):
    G = lambda a: a[:, [1, 2, 0]].astype('<f4'); B = bytearray(); views = []; acc = []; nb = len(names)
    def view(raw, t=None):
        while len(B) % 4: B.append(0)
        views.append(dict(buffer=0, byteOffset=len(B), byteLength=len(raw), **({'target': t} if t else {}))); B.extend(raw); return len(views)-1
    def ac(a, ty, co, t=None, mm=False): acc.append(dict(bufferView=view(a.tobytes(), t), componentType=co, count=len(a), type=ty, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(acc)-1
    ms = []; info = []
    for n, (V, N, U, F, J, W) in enumerate(levels):
        U = np.stack([U[:, 0], 1-U[:, 1]], 1); at = dict(POSITION=ac(G(V), 'VEC3', 5126, 34962, True), NORMAL=ac(G(nrm(N)), 'VEC3', 5126, 34962), TEXCOORD_0=ac(U.astype('<f4'), 'VEC2', 5126, 34962), JOINTS_0=ac(np.c_[np.where(W > 0, J, 0), 0*J[:, :1]].astype('u1'), 'VEC4', 5121, 34962), WEIGHTS_0=ac(np.c_[W, 0*W[:, :1]].astype('<f4'), 'VEC4', 5126, 34962)); ms.append(dict(name=f'LOD{n}', primitives=[dict(attributes=at, indices=ac(F.astype('<u4').ravel(), 'SCALAR', 5125, 34963), material=0)])); info.append((len(F), len(V)))
    im = []
    def img(a, nm, q): b = io.BytesIO(); Image.fromarray(a[::-1]).save(b, 'WEBP', quality=q, method=4, exact=True); im.append(dict(name=nm, mimeType='image/webp', bufferView=view(b.getvalue())))
    img(tex['C'], 'base', 90); img(tex['N'], 'normal', 90); img(tex['O'], 'orm', 86); img(tex['C'][..., 3], 'team', 80); I = np.tile(np.eye(4), (nb, 1, 1)); I[:, 3, :3] = -G(H); ib = ac(I.reshape(nb, 16).astype('<f4'), 'MAT4', 5126)
    js = dict(asset=dict(version='2.0', generator='spiel.py'), scene=0, scenes=[dict(nodes=list(range(nb+len(ms))))], nodes=[dict(name=f'b{i}', extras=dict(joint=names[i]), translation=G(H)[i].tolist()) for i in range(nb)]+[dict(name=f'LOD{i}', mesh=i, skin=0) for i in range(len(ms))], meshes=ms, skins=[dict(joints=list(range(nb)), inverseBindMatrices=ib)], materials=[dict(name=name, extras=dict(baseColorAlpha='teamMask', teamMask=3), doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=2)), normalTexture=dict(index=1), occlusionTexture=dict(index=2))], textures=[dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=i))) for i in range(4)], samplers=[dict(magFilter=9729, minFilter=9987)], images=im, accessors=acc, bufferViews=views, extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'])
    while len(B) % 4: B.append(0)
    js['buffers'] = [dict(byteLength=len(B))]; s = json.dumps(js, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4); os.makedirs('aus', exist_ok=True); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(s)+len(B))+struct.pack('<II', len(s), 0x4E4F534A)+s+struct.pack('<II', len(B), 0x4E4942)+bytes(B)); log(path, 'levels (triangles, points)', info, f'{len(B)/1e6:.1f} MB'); return info
def tone(c, name):
    """game light washes pale fur out: deeper and warmer"""
    g, a = dict(wolf=(1.28, .80), hyaene=(1.12, .85), mastodon=(1.18, .62))[name]; c = np.maximum(c, 0)**g*a
    if name == 'wolf': l = c@np.array([.3, .59, .11]); c = (c*.76+l[:, None]*.24)*[.80, .845, .76]      # the sun of the arena is orange: a paler coat stays gold there
    return c*[1.08, .98, .80] if name == 'mastodon' else c
def thin(L, r):
    """loose pieces that could not be seen any more go before the rest is reduced"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; import bmesh
    v, f, _ = read(L); k, l = connected_components(coo_matrix((np.ones(2*len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v), len(v))), False); lo = np.full((k, 3), 9e9); hi = -lo; np.minimum.at(lo, l, v); np.maximum.at(hi, l, v); d = np.linalg.norm(hi-lo, axis=1); lim = (.035 if r > .15 else .10)*float(np.ptp(v[:, 2]))/1.3; bad = d[l] < lim; bm = bmesh.new(); bm.from_mesh(L.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(bad)], context='VERTS'); bm.to_mesh(L.data); bm.free(); return L
def joints(name, names):
    if name == 'mastodon': import masto_gang as g; return g.H
    sys.path.insert(0, '/root/w/anim'); from tmotion import Beast; return Beast(dict(wolf='wolf', hyaene='hyena')[name]).H
def main(name, mode):
    C = CFG[mode]; A = importlib.import_module(name); D = pickle.load(open(name+'.pkl', 'rb')); D['k'] = list(ID).index(name); D['voll'] = mode == 'voll'; D['mix'] = (.45, .12, .3)[D['k']]
    for m in D['m']:
        if m.name == 'horn' and m.kind == 'prop': m.name = 'cord'
        if m.kind == 'eye': m.c = np.clip(m.c*1.25, 0, 1)
        if m.kind == 'fur' or m.name in ('body', 'head'): m.c = srgb(tone(lin(np.clip(m.c, 0, 1)), name))
        if name == 'wolf' and m.name in ('head', 'headcoat'):      # seen small from above: dark ear tips and brows carry the wolf
            h_ = kopf.HeadFrame(A.S, **A.HEAD).inv(m.v); y_, z_ = np.abs(h_[:, 1]), h_[:, 2]; f_ = .62*np.clip((z_-62)/30, 0, 1)*np.clip((h_[:, 0]+45)/10, 0, 1)*np.clip((y_-18)/8, 0, 1); f_ = np.maximum(f_, .5*np.exp(-((y_/7)**2))*np.clip((z_-5)/6, 0, 1)*np.clip((h_[:, 0]-5)/15, 0, 1)*np.clip((85-h_[:, 0])/15, 0, 1)); m.c = m.c*(1-f_[:, None])
    names = D['names']; bpy.ops.wm.read_factory_settings(use_empty=True); hi = D['m']; ao = occlusion(hi); log('occlusion'); low = lows(D, C, A); ao = [a*0+1 if m.kind == 'eye' else np.maximum(a, .6) if m.kind == 'fur' or m.name == 'body' else a for a, m in zip(ao, hi)]
    # unwrap: heads, eyes and metal get finer texels
    den = dict(head=1.7, eye=2.2, tooth=1.2, muzzle=1.5, plate=1.4, flesh=.7, claw=1.2, tail=.95); P = []; at = 0; F = []; off = np.cumsum([0]+[len(a[1]) for a in low]); L = me('uv', np.concatenate([a[1]*den.get(a[0], 1.)+[0, 0, 5*i] for i, a in enumerate(low)]), np.concatenate([a[2]+o for a, o in zip(low, off)])); act(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(66 if mode == 'spiel' else 72), island_margin=.0016, area_weight=.2, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); _, f, uv = read(L); bpy.data.objects.remove(L); uv = uv.reshape(-1, 3, 2)
    s = uv.reshape(-1, 2); mx = s.max(0); uv = uv/np.array([max(mx[0], .5), max(mx[1], .5)])*np.array([.998, (1-ST-.004)])+[.001, ST+.003]; fo = np.cumsum([0]+[len(a[2]) for a in low]); uvs = [uv[a:b] for a, b in zip(fo[:-1], fo[1:])]; assert all((f[a:b]-o == l[2]).all() for a, b, o, l in zip(fo[:-1], fo[1:], off, low)); log('unwrapped'); size = C['size']; T, cov = bake(hi, ao, low, uvs, size, 3)
    # team mask from the cloth: nearest point per texel is not needed, a second colour look-up by group does it
    pick = choose(D, A); h = int(size*ST); u = (np.arange(size)+.5)/size*NB; bk = u.astype(int); t = np.clip(((np.arange(h)+.5)/h-.05)/.9, 0, 1)*4; i = np.minimum(t.astype(int), 3); w = (t-i)[:, None, None]; strip = pick['pal'][bk][:, i].swapaxes(0, 1)*(1-w)+pick['pal'][bk][:, i+1].swapaxes(0, 1)*w; col = srgb(np.clip(T['C'], 0, 1)); col[:h] = strip; O = np.clip(T['M'], 0, 1); O[:h] = [.92, .82, 0]; O[:h, :, 0] = np.interp(t, [0, 1.2, 4], [.6, .9, 1.])[:, None]; N = np.clip(T['N'], 0, 1); N[:h] = [.5, .5, 1]; team = teammask(low, uvs, hi, size); team[:h] = 0
    if mode == 'spiel': c_ = lin(col); y_ = lin(np.array([.98, .635, .085])); lm = np.array([.3, .59, .11]); g_ = (c_@lm)/(y_@lm); g_ = .62*np.maximum(g_, 1e-4)**.7; t_ = np.clip(team, 0, 1)[..., None]; ne = np.clip(g_[..., None]*np.array([1., .85, .46])*(1+.18*(c_/np.maximum((c_@lm)[..., None], 1e-4)/(y_/(y_@lm))-1).clip(-1, 1)), 0, 1); col = srgb(c_*(1-t_)+ne*t_)      # the game multiplies cloth by the team colour: pale, slightly warm here, else yellow on yellow turns orange
    b8 = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8); tex = dict(C=b8(np.dstack([col, team])), O=b8(O), N=b8(N)); np.savez_compressed(f'aus/{name}_{mode}_tex.npz', **tex) if os.path.isdir('aus') else None
    lf_ = (1.35, 2.3) if name == 'mastodon' else (1, 1); HJ = joints(name, names); Hf = kopf.HeadFrame(A.S, **A.HEAD) if A.HEAD else None; jw = names.index('jaw') if 'jaw' in names else -1; levels = []; V = np.concatenate([a[1] for a in low]); Fq = np.concatenate([a[2]+o for a, o in zip(low, off)]); J = np.concatenate([a[3] for a in low]); W = np.concatenate([a[4] for a in low])
    for r, lk in zip(C['lods'], C['locks']):
        if r < 1: ok = np.concatenate([np.full(len(a[2]), a[0] != 'cord' or r > .15) for a in low]); L = me('lod', V, Fq[ok]); L.data.uv_layers.new(name='UV').data.foreach_set('uv', uv[ok].reshape(-1, 2).astype('f').ravel()); reduce(thin(L, r), int(len(Fq)*r)); v, f, u = read(L); bpy.data.objects.remove(L); _, j = cKDTree(V).query(v); jj, ww = J[j], W[j]
        else: v, f, u, jj, ww = V.copy(), Fq, uv.reshape(-1, 2), J, W
        if Hf is not None: a = ((jj == jw)*ww).sum(1)[:, None]; v = v*(1-a)+Hf.close(v)*a
        n = vnorm(v, f); key = np.c_[f.ravel(), np.round(u*16384)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = f.ravel()[first]; lv, ln, lu, lf, lj, lw = locks(D, int(lk[0]*lf_[0]), lk[1]*lf_[1], lk[2]*lf_[1], lk[3], pick, A.S.k); k = len(vi); levels.append((np.r_[v[vi], lv], np.r_[n[vi], ln], np.r_[u[first], lu], np.r_[inv.reshape(-1, 3), lf+k], np.r_[jj[vi], lj], np.r_[ww[vi], lw]))
    p = f'aus/{ID[name]}{"_voll" if mode == "voll" else ""}'; info = write(p+'.glb', ID[name], levels, HJ, names, tex, size); vv = levels[0][0]; mu = HJ[names.index('mouth')] if A.HEAD else HJ[names.index('trunk2')]; json.dump(dict(height=round(float(np.percentile(vv[:, 2], 99.9)), 3), length=round(float(np.ptp(vv[:, 0])), 3), width=round(float(np.ptp(vv[:, 1])), 3), muzzle=[0, round(float(mu[2]), 3), round(float(mu[0]), 3)], verts=[b for a, b in info], tris=[a for a, b in info]), open(p+'.json', 'w'), indent=1)
def teammask(low, uvs, hi, size):
    """cloth weight per texel by drawing the low triangles with their points' team value"""
    import cv2; o = np.zeros((size, size), np.float32)
    for a, uv in zip(low, uvs):
        if ROUND.get(a[0]) != 1: continue
        ms = [m for m in hi if m.name == a[0]]; vv = np.concatenate([m.v for m in ms]); tt = np.concatenate([m.t for m in ms]); T = cKDTree(vv); s = 3; B = np.array([(i/s, j/s, 1-i/s-j/s) for i in range(s+1) for j in range(s+1-i)]); tri = a[1][a[2]]; px = uv*size
        for f3, p3 in zip(tri, px):
            lo = np.floor(p3.min(0)-1).astype(int).clip(0, size-1); h_ = np.ceil(p3.max(0)+1).astype(int).clip(0, size-1); X, Y = np.meshgrid(np.arange(lo[0], h_[0]+1), np.arange(lo[1], h_[1]+1)); q = np.stack([X.ravel()+.5, Y.ravel()+.5], 1); d = p3[1:]-p3[0]; de = d[0, 0]*d[1, 1]-d[0, 1]*d[1, 0]
            if abs(de) < 1e-9: continue
            r = q-p3[0]; b1 = (r[:, 0]*d[1, 1]-r[:, 1]*d[1, 0])/de; b2 = (d[0, 0]*r[:, 1]-d[0, 1]*r[:, 0])/de; ok = (b1 > -.08) & (b2 > -.08) & (b1+b2 < 1.08)
            if ok.any(): P = f3[0]+b1[ok, None]*(f3[1]-f3[0])+b2[ok, None]*(f3[2]-f3[0]); _, j = T.query(P); o[Y.ravel()[ok], X.ravel()[ok]] = tt[j]*.86
    return o
if __name__ == '__main__': os.makedirs('aus', exist_ok=True); main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'spiel')
