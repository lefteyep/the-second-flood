"""python spiel.py wolf|hyaene|mastodon spiel|voll : finished pieces (<name>.pkl) -> one mesh, one material, baked textures, 35 flat joints -> aus/<ID>[_voll].glb
Painted coat (baked from the real fur) on a slightly swollen body plus slender solid locks (fell/LIESMICH.md). The jaw is closed here."""
import sys, os, io, json, struct, time, pickle, importlib, numpy as np, bpy
from bau import *; import kopf
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
from scipy.spatial import cKDTree
from scipy.cluster.vq import kmeans2
from PIL import Image
ID = dict(eber='OR_BoarRider', bestie='OR_WarBeast'); SCALE = dict(eber=.80, bestie=1.); T0 = time.time(); log = lambda *a: print(f'{time.time()-T0:5.0f}s', *a, flush=True)
ST = 1/16; NB = 128                                           # foot of the texture: colours of the locks
# triangles per group of pieces; locks per level: number, width in cm (min, max), rows
CFG = dict(spiel=dict(size=2048, parts=dict(body=10500, haut=9000, rkopf=4200, shawl=6400, cape=1300, cloth=7000, plate=3600, schlacke=1500, horn=1900, tusk=900, band=500, klinge=1500, schaft=300, claw=1000, eye=160, kette=20000), lods=(1, .46, .19, .075), locks=((2300, 1.7, 3.4, (0, 1, 3, 4)), (900, 2.6, 5., (0, 2, 4)), (330, 4., 7., (0, 2, 4)), (110, 7., 11., (0, 2, 4))), haar=((640, 1.1, 2.4, (0, 1, 3, 4)), (300, 1.8, 3.4, (0, 2, 4)), (120, 3., 5., (0, 2, 4)), (40, 5., 8., (0, 2, 4)))),
           voll=dict(size=4096, parts=dict(body=120000, haut=130000, rkopf=60000, shawl=70000, cape=6000, cloth=90000, plate=50000, schlacke=16000, horn=16000, tusk=10000, band=6000, niete=2300, klinge=16000, schaft=4000, claw=9000, eye=2000, kette=100000), lods=(1,), locks=((26000, .9, 2.2, (0, 1, 2, 3, 4)),), haar=((9000, .4, 1.2, (0, 1, 2, 3, 4)),)))
B_S = dict(body=24000, cloth=11000, ruecken=6500, tuer=8500, horn=3400, hammer=3000, band=1100, schelle=1700, tusk=700, claw=1700, eye=160, niete=700, kette=20000); B_V = dict(body=230000, cloth=150000, ruecken=110000, tuer=90000, horn=70000, hammer=40000, band=30000, schelle=20000, tusk=10000, claw=14000, eye=3000, niete=6000, kette=21600)
CFG_ALT = dict(spiel=dict(size=2048, parts=dict(body=5200, head=4400, tooth=760, flesh=170, tongue=110, eye=180, claw=560, strap=1000, plate=260, scarf=2200, tail=3300, cloth=3600, muzzle=1500, muzzlejaw=260, tusk=700, band=720, horn=700, cord=1000), lods=(1, .29, .085), locks=((2300, 1.5, 3.2, (0, 1, 3, 4)), (560, 2.8, 5.5, (0, 2, 4)), (150, 5.0, 9., (0, 2, 4)))),
           voll=dict(size=4096, parts=dict(body=30000, head=52000, tooth=6000, flesh=1500, tongue=1000, eye=3000, claw=5000, strap=9000, plate=8000, scarf=14000, tail=42000, cloth=46000, muzzle=26000, muzzlejaw=4000, muzzlestud=6000, muzzlejawstud=1600, tusk=14000, band=14000, horn=12000, cord=16000, platestud=5000), lods=(1,), locks=((26000, .9, 2.2, (0, 1, 2, 3, 4)),)))
lin = lambda c: np.where(c <= .04045, c/12.92, ((np.clip(c, 0, 1)+.055)/1.055)**2.4); srgb = lambda x: np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-8)**(1/2.4)-.055)
group = lambda m: m.name or m.kind
ROUND = dict(body=0, coat=0, scarf=1, cloth=1, shawl=1, cape=1, haut=3, rkopf=4, rhaar=9, rmane=9, kette=5)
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

        m = join(ms) if len(ms) > 1 else ms[0]; v, f = m.v, m.f
        if k == 'band': v = v+vnorm(v, f)*.012
        if k in coat: s, N = swell(m, coat[k]); e_ = np.isin(m.J, [D['names'].index(x) for x in ('earL', 'earR') if x in D['names']]); s = s*(1-.85*np.clip(1.4*(e_*m.W).sum(1), 0, 1)); v = v+N*s[:, None]
        if k == 'body':
            cv = np.concatenate([q.v[:len(q.v)//2][::3] for q in D['m'] if q.name in ('tail', 'cloth', 'plate')]); T = cKDTree(cv); d, j = T.query(v); e = cv[j]-v; h = (e*N).sum(1); lat = np.linalg.norm(e-N*h[:, None], axis=1); u = np.clip(1-(lat-.012)/.02, 0, 1)*(h > -.02)*(h < .16); u = gaussian_nb(v, u); v = v-N*(u*.03)[:, None]; D['under'] = u
        if k in ('tail', 'cloth', 'scarf'):      # one layer is enough, the material shows both sides
            h = len(v)//2; o = (f < h).all(1)
            if .3 < o.mean() < .7: f = f[o]; u, i = np.unique(f, return_inverse=True); v = v[u]; f = i.reshape(-1, 3)
        if len(f) < 100000 or k in ('tuer', 'hammer', 'schelle', 'band', 'plate'): _, i0, i1 = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); f = i1.ravel()[f]; v = v[i0]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]      # doubled points at the poles stop the reducing
        o = reduce(me(k, v, f), C['parts'][k]); V, F, _ = read(o); bpy.data.objects.remove(o); _, j = cKDTree(m.v).query(V, k=4); W = np.zeros((len(V), len(D['names'])))
        for q in range(4):
            for z in range(3): np.add.at(W, (np.arange(len(V)), m.J[j[:, q], z]), m.W[j[:, q], z])
        if k in ('tail', 'cloth'):
            b = [q for q in D['m'] if q.name == 'body'][0]; _, j = cKDTree(b.v[::7]).query(V, k=6); w2 = np.zeros_like(W)
            for q in range(6):
                for z in range(3): np.add.at(w2, (np.arange(len(V)), b.J[j[:, q]*7, z]), b.W[j[:, q]*7, z]/6)
            hx = np.interp(V[:, 0], np.percentile(V[:, 0], [2, 45]), [.80, .30])[:, None]; W = W/W.sum(1, keepdims=True)*(1-hx)+w2*hx   # the back end lies on the moving rump
        J, W = top3(W)
        if k == 'body':      # skin well under the cloth is never seen, but pushed through it when the legs move
            hem = []
            for q in D['m']:
                if q.name != 'cloth': continue
                h_ = len(q.v)//2; fo_ = q.f[(q.f < h_).all(1)]; e = np.sort(np.concatenate([fo_[:, [0, 1]], fo_[:, [1, 2]], fo_[:, [2, 0]]]), 1); u_, c_ = np.unique(e[:, 0].astype(np.int64)*h_+e[:, 1], return_counts=True); b_ = u_[c_ == 1]; hem.append(q.v[np.unique(np.r_[b_//h_, b_ % h_])])
            cl_ = np.concatenate([q.v[:len(q.v)//2] for q in D['m'] if q.name == 'cloth']); nl = vnorm(V, F); d_, j_ = cKDTree(cl_).query(V); e = cl_[j_]-V; h_ = (e*nl).sum(1); lat = np.linalg.norm(e-nl*h_[:, None], axis=1); weg = (h_ > -.02) & (h_ < .20) & (lat < .05) & (cKDTree(np.concatenate(hem)).query(cl_[j_])[0] > .075); n0 = len(F); F = F[~weg[F].all(1)]; u_, i_ = np.unique(F, return_inverse=True); V, J, W, F = V[u_], J[u_], W[u_], i_.reshape(-1, 3); log('skin under cloth removed', n0, '->', len(F))
        out.append((k, V, F, J, W)); log(k, len(f), '->', len(F))
        if k == 'kette' and C['size'] < 4096: out.pop(); out.append(kettenlow(ms))
    return out
def kettenlow(ms):
    a, b = [0, 4, 8, 11, 15, 19, 23, 26], [0, 3, 6, 9]; V, F, J, W = [], [], [], []; at = 0
    for m in ms:
        k = len(m.v)//360; ix = np.array([i*12+j for i in a for j in b]); c = m.v.reshape(k, 30, 12, 3); mid = c.mean(2, keepdims=True); c = mid+(c-mid)*1.18; V.append(c.reshape(k, 360, 3)[:, ix].reshape(-1, 3)); J.append(m.J.reshape(k, 360, 3)[:, ix].reshape(-1, 3)); W.append(m.W.reshape(k, 360, 3)[:, ix].reshape(-1, 3)); i, j = np.meshgrid(np.arange(8), np.arange(4), indexing='ij'); i, j = i.ravel(), j.ravel(); i2, j2 = (i+1) % 8, (j+1) % 4; f = np.concatenate([np.stack([i*4+j, i2*4+j, i2*4+j2], 1), np.stack([i*4+j, i2*4+j2, i*4+j2], 1)]); v0 = V[-1][:32]; vol = (v0[f[:, 0]]*np.cross(v0[f[:, 1]], v0[f[:, 2]])).sum(); q = v0-v0.mean(0); vol = (q[f[:, 0]]*np.cross(q[f[:, 1]], q[f[:, 2]])).sum(); f = f if vol > 0 else f[:, ::-1]; F.append((f[None]+np.arange(k)[:, None, None]*32).reshape(-1, 3)+at); at += k*32
    return ('kette', np.concatenate(V), np.concatenate(F), np.concatenate(J), np.concatenate(W))
def bake(hi, ao, low, uvs, size, rounds):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; y = s.cycles; y.device = 'CPU'; y.use_denoising = False; y.max_bounces = 0; b = s.render.bake; b.use_selected_to_active = True; b.margin = 0; b.use_clear = False; mt = bpy.data.materials.new('hi'); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); em = t.nodes.new('ShaderNodeEmission'); bs = t.nodes.new('ShaderNodeBsdfDiffuse'); ou = t.nodes.new('ShaderNodeOutputMaterial'); at = t.nodes.new('ShaderNodeAttribute'); t.links.new(at.outputs['Color'], em.inputs[0]); lm = bpy.data.materials.new('lo'); lm.use_nodes = True; tx = lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active = tx; im = {}
    for ch in 'CMN': im[ch] = bpy.data.images.new(ch, size, size, alpha=False, float_buffer=True); im[ch].colorspace_settings.name = 'Non-Color'; im[ch].pixels.foreach_set(np.full(size*size*4, -9, np.float32))
    for r in range(6):
        ids = [i for i, m in enumerate(hi) if ROUND.get(group(m), 2) == r]; q = [n for n, a in enumerate(low) if ROUND.get(a[0], 2) == r]
        if not q: continue
        v = np.concatenate([hi[i].v for i in ids]); o_ = np.cumsum([0]+[len(hi[i].v) for i in ids]); f = np.concatenate([hi[i].f+o for i, o in zip(ids, o_)]); c = np.concatenate([np.c_[lin(hi[i].c)*(1-.45*(1-ao[i]))[:, None], 0*ao[i]+1] for i in ids]); mm = np.concatenate([np.c_[ao[i], hi[i].r, hi[i].m, 0*ao[i]+1] for i in ids]); tt = np.concatenate([hi[i].t for i in ids]); mm[:, 2] = np.where(tt > .02, 0, mm[:, 2]); H = me('h', v, f, dict(C=c, M=mm)); H.data.materials.append(mt)
        lv = np.concatenate([low[n][1] for n in q]); lo_ = np.cumsum([0]+[len(low[n][1]) for n in q]); L = me('l', lv, np.concatenate([low[n][2]+o for n, o in zip(q, lo_)])); L.data.uv_layers.new(name='UV').data.foreach_set('uv', np.concatenate([uvs[n] for n in q]).reshape(-1, 2).astype('f').ravel()); L.data.materials.append(lm); b.cage_extrusion, b.max_ray_distance = ((.045, .13), (.03, .07), (.012, .03), (.006, .02), (.02, .05), (.01, .03))[r]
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
    g, a = dict(eber=(1.10, .85), bestie=(1.15, .55))[name]; c = np.maximum(c, 0)**g*a
    if name == 'wolf': l = c@np.array([.3, .59, .11]); c = (c*.76+l[:, None]*.24)*[.80, .845, .76]      # the sun of the arena is orange: a paler coat stays gold there
    return c*[1.08, .98, .80] if name == 'mastodon' else c
def thin(L, r):
    """loose pieces that could not be seen any more go before the rest is reduced"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; import bmesh
    v, f, _ = read(L); k, l = connected_components(coo_matrix((np.ones(2*len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v), len(v))), False); lo = np.full((k, 3), 9e9); hi = -lo; np.minimum.at(lo, l, v); np.maximum.at(hi, l, v); d = np.linalg.norm(hi-lo, axis=1); lim = (.035 if r > .15 else .10)*float(np.ptp(v[:, 2]))/1.3; bad = d[l] < lim; bm = bmesh.new(); bm.from_mesh(L.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(bad)], context='VERTS'); bm.to_mesh(L.data); bm.free(); return L
def auslegen(G, low, winkel):
    """texture layout: team cloth in a band of its own with wide gaps, so its team mask does not mix with other pieces from afar"""
    tuch = [a[0] in ('cloth', 'cape', 'shawl') for a in low]; ar = lambda v, f: np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1).sum(); A = [sum(ar(g, a[2]) for g, a, t in zip(G, low, tuch) if t == w) for w in (True, False)]; hc = float(np.clip(A[0]*1.12/(A[0]*1.12+A[1]*1.25), .1, .6)); H = 1-ST-.004; out = [None]*len(low)
    for w, lo, h in ((True, 0., hc), (False, hc+.004, 1-hc-.004)):
        ix = [i for i, t in enumerate(tuch) if t == w]
        if not ix: continue
        o = np.cumsum([0]+[len(G[i]) for i in ix]); fo = np.cumsum([0]+[len(low[i][2]) for i in ix]); L = me('uv', np.concatenate([G[i] for i in ix]), np.concatenate([low[i][2]+k for i, k in zip(ix, o)])); act(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(winkel), island_margin=.0016, area_weight=.2, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        q = L.data.uv_layers.active.data; u = np.empty(len(q)*2, 'f'); q.foreach_get('uv', u); u = u.reshape(-1, 2); u[:, 0] *= h*H; q.foreach_set('uv', u.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method='FRACTION', margin=.010 if w else .0016); bpy.ops.object.mode_set(mode='OBJECT'); _, f, t = read(L); bpy.data.objects.remove(L); t = t.reshape(-1, 3, 2); mx = t.reshape(-1, 2).max(0); mi = t.reshape(-1, 2).min(0); log('layout', 'cloth' if w else 'rest', 'band', round(h, 3), 'used', (mx-mi).round(3)); t = (t-mi)/np.maximum(mx-mi, .3)*[1, h]+[0, lo]
        for i, x, y in zip(ix, fo[:-1], fo[1:]): out[i] = t[x:y]
    return np.concatenate(out)
def naht(V, F, uv, low, r):
    """lighter cloth whose texture seams stay where they are, else pale cracks show from afar. returns points of V, faces, uv per corner"""
    import subprocess; at = 0; G, U = [], []
    for a in low:
        k = len(a[2]); f = F[at:at+k]; t = uv[at:at+k].reshape(-1, 2); at += k
        if a[0] not in ('cloth', 'cape', 'shawl'): continue
        key = np.c_[f.ravel(), np.round(t*16384)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = f.ravel()[first]; ti = t[first]; N = vnorm(V, f)[vi]; json.dump(dict(p=V[vi].ravel().tolist(), n=N.ravel().tolist(), i=inv.ravel().tolist(), target=int(k*r)), open('/tmp/naht_i.json', 'w')); subprocess.run(['node', 'naht.mjs', '/tmp/naht_i.json', '/tmp/naht_o.json'], check=True); o = json.load(open('/tmp/naht_o.json')); g = np.array(o['i'], int).reshape(-1, 3); log('cloth', a[0], k, '->', len(g), 'wanted', int(k*r), 'error', round(o['e'], 4)); G.append(vi[g]); U.append(ti[g].reshape(-1, 2))
    q, i = np.unique(np.concatenate(G), return_inverse=True); return q, i.reshape(-1, 3), np.concatenate(U)
def glatt(v, f, n):
    """same triangles, creases ironed out: only for laying out the texture, so a cloth stays in few large pieces instead of hundreds with pale seams"""
    from scipy.sparse import coo_matrix, diags
    if not n: return v
    i = np.r_[f[:, 0], f[:, 1], f[:, 2]]; j = np.r_[f[:, 1], f[:, 2], f[:, 0]]; A = coo_matrix((np.ones(2*len(i)), (np.r_[i, j], np.r_[j, i])), (len(v),)*2).tocsr(); A = diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A; w = v.copy()
    for _ in range(n): w = w*.4+(A@w)*.6
    a = lambda x: np.linalg.norm(np.cross(x[f[:, 1]]-x[f[:, 0]], x[f[:, 2]]-x[f[:, 0]]), axis=1).sum(); return w*np.sqrt(a(v)/max(a(w), 1e-9))
def joints(name, names):
    import importlib.util as iu; sys.path.insert(0, '/root/w/anim'); sp = iu.spec_from_file_location('gang', f'/root/w/anim/{name}.py'); g = iu.module_from_spec(sp); sp.loader.exec_module(g); return g.H48(g.make())
HAAR = np.array([.115, .10, .092])                              # sRGB: the game shows dark hair much brighter
def haare(D):
    """rider's hair as strands of 5 x 3 points: mane tufts as they are, the hair of the head from its loose strands"""
    rng = np.random.default_rng(8); V, N, J, W = [], [], [], []
    for m in D['m']:
        if m.name in ('rmane', 'mane2'): V.append(m.v.reshape(-1, 15, 3)); N.append(m.n.reshape(-1, 15, 3)); J.append(m.J.reshape(-1, 15, 3)); W.append(m.W.reshape(-1, 15, 3))
    for m in D['m']:
        if m.name != 'rhaar': continue
        l = m.lab; k = l.max()+1; n = np.bincount(l, minlength=k); ctr = m.mitte; r = np.linalg.norm(m.v-ctr, axis=1); o = np.lexsort((r, l)); st = np.r_[0, np.cumsum(n)[:-1]]; P = np.stack([m.v[o[(st+np.minimum((n-1)*t, n-1)).astype(int)]] for t in (.02, .25, .5, .75, .99)], 1); P[:, 1:4] = (P[:, 1:4]*.5+(P[:, [0]]*(1-np.array([.25, .5, .75])[None, :, None])+P[:, [4]]*np.array([.25, .5, .75])[None, :, None])*.5); L = np.linalg.norm(P[:, 4]-P[:, 0], axis=1); ok = L > .02; P = P[ok]; root = o[st][ok]; T = nrm(P[:, 4]-P[:, 0]); out_ = nrm(P[:, 0]-ctr); sd = nrm(np.cross(T, out_)+1e-6); w = np.array([1, 1, .8, .5, .1])[None, :, None]*.004; X = np.stack([P-sd[:, None]*w, P, P+sd[:, None]*w], 2); nn = nrm(np.cross(sd, T)); nn = nn*np.sign((nn*out_).sum(1, keepdims=True)+1e-9); V.append(X.reshape(-1, 15, 3)); N.append(np.repeat(nn[:, None], 15, 1)); J.append(np.repeat(m.J[root][:, None], 15, 1)); W.append(np.repeat(m.W[root][:, None], 15, 1))
    if not V: return None
    V, N, J, W = [np.concatenate(x) for x in (V, N, J, W)]; c = M(V.reshape(-1, 3), np.zeros((1, 3), int), HAAR, J=J.reshape(-1, 3), W=W.reshape(-1, 3), n=N.reshape(-1, 3)); L = np.linalg.norm(V[:, 13]-V[:, 1], axis=1); p = np.clip(L/.12, .15, 2); o = np.argsort(-(rng.random(len(L))**(1/p))); return dict(c=c, order=o, b=rng.integers(120, 128, len(L)))
METALL = dict(plate=.060, kette=.065, schlacke=.050, band=.070, klinge=.060, niete=.12, ofen=.05, hammer=.040, schelle=.045, ruecken=.021, tuer=.042)
def aufbereiten(D, name):
    """colours for the light of the game (recipes of the orc warrior); hair of the head apart from its skin"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; neu = []
    for m in D['m']:
        g = group(m); L = lin(np.clip(m.c, 0, 1))
        haut_ = lambda L: np.minimum((L*.82+L.mean(1, keepdims=True)*.18)*[1.36, 1.58, 1.10], .5)
        if g == 'haut': m.c = srgb(haut_(L)); m.r = np.full(len(m.v), .62)
        elif g in METALL: l = L.mean(1); L = L*.55+l[:, None]*.45 if name == 'bestie' else L; m.c = srgb(np.clip(L*METALL[g]/np.percentile(l, 72), .008, .34)); m.r = np.clip(m.r+.12, .74 if name == 'bestie' else .60, .90); L = lin(m.c); m.c = srgb(np.minimum(L*(.62 if name == 'bestie' else 1.), .10 if name == 'bestie' else .34)); m.m = np.clip(m.m, 0, .6)
        elif g in ('horn', 'tusk'): m.c = srgb(L*(.55 if name == 'bestie' else .72))
        elif g == 'rkopf':
            m.c = srgb(haut_(L)); k, l = connected_components(coo_matrix((np.ones(2*len(m.f)), (np.r_[m.f[:, 0], m.f[:, 1]], np.r_[m.f[:, 1], m.f[:, 2]])), (len(m.v),)*2), False); n = np.bincount(l); big = n[l] > 300; f = m.f[~big[m.f[:, 0]]]; u, i = np.unique(f, return_inverse=True); h = M(m.v[u], i.reshape(-1, 3), m.c[u], .8, J=m.J[u], W=m.W[u], n=m.n[u], kind='kopf', name='rhaar'); _, h.lab = np.unique(l[u], return_inverse=True); h.mitte = m.v[big].mean(0); f = m.f[big[m.f[:, 0]]]; u, i = np.unique(f, return_inverse=True); neu.append(h); m.v, m.f, m.c, m.r, m.m, m.t, m.J, m.W, m.n, m.uv = m.v[u], i.reshape(-1, 3), m.c[u], m.r[u], m.m[u], m.t[u], m.J[u], m.W[u], m.n[u], m.uv[u]
    for m in D['m']:
        g = group(m)
        if name == 'bestie' and g in ('ruecken', 'hammer', 'band', 'tuer', 'schelle'):      # old rusty iron: brown patches, dull, dark enough for the game's sun
            x = .6*fbm(m.v, .16, 4, 91)+.5*fbm(m.v, .035, 3, 92); k = np.clip((x+.10)*2.6, 0, 1)*dict(ruecken=.42, hammer=.40).get(g, .3); k = k[:, None]; L = lin(m.c)*(.50 if g in ('ruecken', 'hammer') else .8); s = np.clip(L.mean(1, keepdims=True)/max(np.median(L), 1e-4), .45, 1.7); m.c = srgb(L*(1-k)+np.array([.044, .026, .017])*s*k); m.r = np.clip(m.r+.10*k[:, 0], 0, .95); m.m = m.m*(1-.75*k[:, 0])*.5
    D['m'] += neu
def main(name, mode):
    C = CFG[mode]
    if name == 'bestie': C['parts'] = B_S if mode == 'spiel' else B_V
    A = importlib.import_module(name); D = pickle.load(open(name+'.pkl', 'rb')); D['k'] = list(ID).index(name); D['voll'] = mode == 'voll'; D['mix'] = .15; aufbereiten(D, name)
    for m in D['m']:
        if m.name == 'horn' and m.kind == 'prop': m.name = 'cord'
        if m.kind == 'eye': m.c = np.clip(m.c*1.25, 0, 1)
        if name == 'bestie' and m.name == 'body': L_ = lin(np.clip(m.c, 0, 1)); m.c = srgb(np.minimum(L_*[.98, 1.03, .88], .5))
        elif m.kind == 'fur' or m.name in ('body', 'head'): m.c = srgb(tone(lin(np.clip(m.c, 0, 1)), name))
        if name == 'wolf' and m.name in ('head', 'headcoat'):      # seen small from above: dark ear tips and brows carry the wolf
            h_ = kopf.HeadFrame(A.S, **A.HEAD).inv(m.v); y_, z_ = np.abs(h_[:, 1]), h_[:, 2]; f_ = .62*np.clip((z_-62)/30, 0, 1)*np.clip((h_[:, 0]+45)/10, 0, 1)*np.clip((y_-18)/8, 0, 1); f_ = np.maximum(f_, .5*np.exp(-((y_/7)**2))*np.clip((z_-5)/6, 0, 1)*np.clip((h_[:, 0]-5)/15, 0, 1)*np.clip((85-h_[:, 0])/15, 0, 1)); m.c = m.c*(1-f_[:, None])
    names = D['names']; bpy.ops.wm.read_factory_settings(use_empty=True); hi = D['m']; ao = occlusion(hi); log('occlusion'); low = lows(D, C, A); ao = [a*0+1 if m.kind == 'eye' else np.maximum(a, .6) if m.kind == 'fur' or m.name == 'body' else np.minimum(a, .62) if m.name in ('ruecken', 'hammer') else a for a, m in zip(ao, hi)]
    # unwrap: heads, eyes and metal get finer texels
    den = dict(cape=1.5, hammer=1.3, horn=1.2, tuer=1., ruecken=1., band=1.2, rkopf=1.9, haut=1.15, kette=.55, cloth=.9, shawl=.95, klinge=.9, head=1.7, eye=2.2, tooth=1.2, muzzle=1.5, plate=1.4, flesh=.7, claw=1.2, tail=.95); P = []; at = 0; F = []; off = np.cumsum([0]+[len(a[1]) for a in low]); G_ = [glatt(a[1], a[2], dict(cloth=40, shawl=30, cape=3, body=6, haut=3, ruecken=4).get(a[0], 0)*(4 if mode == 'voll' else 1))*den.get(a[0], 1.)+[0, 0, 5*i] for i, a in enumerate(low)]; f = np.concatenate([a[2]+o for a, o in zip(low, off)]); uv = auslegen(G_, low, 66 if mode == 'spiel' else 72)
    s = uv.reshape(-1, 2); mx = s.max(0); uv = uv*np.array([.998, (1-ST-.004)])+[.001, ST+.003]; fo = np.cumsum([0]+[len(a[2]) for a in low]); uvs = [uv[a:b] for a, b in zip(fo[:-1], fo[1:])]; assert all((f[a:b]-o == l[2]).all() for a, b, o, l in zip(fo[:-1], fo[1:], off, low)); log('unwrapped'); size = C['size']; T, cov = bake(hi, ao, low, uvs, size, 3)
    # team mask from the cloth: nearest point per texel is not needed, a second colour look-up by group does it
    pick = choose(D, A); h = int(size*ST); u = (np.arange(size)+.5)/size*NB; bk = u.astype(int); t = np.clip(((np.arange(h)+.5)/h-.05)/.9, 0, 1)*4; i = np.minimum(t.astype(int), 3); w = (t-i)[:, None, None]; pick['b'] = np.where(pick['b'] >= 120, pick['b']-8, pick['b']); pick['pal'][120:128] = HAAR[None]*np.linspace(.8, 1.25, 8)[:, None, None]*np.array([.55, .8, 1., 1.15, 1.3])[None, :, None]; pick2 = haare(D); strip = pick['pal'][bk][:, i].swapaxes(0, 1)*(1-w)+pick['pal'][bk][:, i+1].swapaxes(0, 1)*w; col = srgb(np.clip(T['C'], 0, 1)); col[:h] = strip; O = np.clip(T['M'], 0, 1); O[:h] = [.92, .82, 0]; O[:h, :, 0] = np.interp(t, [0, 1.2, 4], [.34, .42, .48] if name == 'bestie' else [.48, .62, .70])[:, None]; N = np.clip(T['N'], 0, 1); N[:h] = [.5, .5, 1]; team = teammask(low, uvs, hi, size); jm = distance_transform_edt(~cov, return_distances=False, return_indices=True); team = team[jm[0], jm[1]]; team[:h] = 0
    if mode == 'spiel': c_ = lin(col); y_ = lin(np.array([.98, .635, .085])); lm = np.array([.3, .59, .11]); g_ = (c_@lm)/(y_@lm); g_ = .62*np.maximum(g_, 1e-4)**.7; t_ = np.clip(team, 0, 1)[..., None]; l_ = c_@lm; md = np.median(l_[t_[..., 0] > .6]) if (t_ > .6).any() else .2; ne = np.repeat(np.clip(.30*(l_/md)**.8, .13, .47)[..., None], 3, -1)*[1.02, 1., .96]; col = srgb(c_*(1-t_)+ne*t_)      # the game multiplies cloth by the team colour: pale, slightly warm here, else yellow on yellow turns orange
    b8 = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8); tex = dict(C=b8(np.dstack([col, team])), O=b8(O), N=b8(N)); np.savez_compressed(f'aus/{name}_{mode}_tex.npz', **tex) if os.path.isdir('aus') else None
    lf_ = (1, 1); HJ = joints(name, names); Hf = kopf.HeadFrame(A.S, **A.HEAD) if A.HEAD else None; jw = names.index('jaw') if 'jaw' in names else -1; levels = []; V = np.concatenate([a[1] for a in low]); Fq = np.concatenate([a[2]+o for a, o in zip(low, off)]); J = np.concatenate([a[3] for a in low]); W = np.concatenate([a[4] for a in low])
    for r, lk, hk in zip(C['lods'], C['locks'], C['haar']):
        if r < 1: tu = np.concatenate([np.full(len(a[2]), a[0] in ('cloth', 'cape', 'shawl')) for a in low]); ok = ~tu; L = me('lod', V, Fq[ok]); L.data.uv_layers.new(name='UV').data.foreach_set('uv', uv[ok].reshape(-1, 2).astype('f').ravel()); reduce(thin(L, r), int(ok.sum()*r)); v, f, u = read(L); bpy.data.objects.remove(L); _, j = cKDTree(V).query(v); j2, f2, u2 = naht(V, Fq, uv, low, r); f = np.r_[f, f2+len(v)]; u = np.r_[np.asarray(u).reshape(-1, 2), u2]; v = np.r_[v, V[j2]]; j = np.r_[j, j2]; jj, ww = J[j], W[j]
        else: v, f, u, jj, ww = V.copy(), Fq, uv.reshape(-1, 2), J, W
        if Hf is not None: a = ((jj == jw)*ww).sum(1)[:, None]; v = v*(1-a)+Hf.close(v)*a
        n = vnorm(v, f); key = np.c_[f.ravel(), np.round(u*16384)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = f.ravel()[first]; lv, ln, lu, lf, lj, lw = locks(D, int(lk[0]*lf_[0]), lk[1]*lf_[1], lk[2]*lf_[1], lk[3], pick, A.S.k); k = len(vi); h_ = locks(D, hk[0], hk[1], hk[2], hk[3], pick2, A.S.k) if pick2 else None; o_ = len(lv); lv, ln, lu, lf, lj, lw = (np.r_[lv, h_[0]], np.r_[ln, h_[1]], np.r_[lu, h_[2]], np.r_[lf, h_[3]+o_], np.r_[lj, h_[4]], np.r_[lw, h_[5]]) if h_ else (lv, ln, lu, lf, lj, lw); levels.append((np.r_[v[vi], lv], np.r_[n[vi], ln], np.r_[u[first], lu], np.r_[inv.reshape(-1, 3), lf+k], np.r_[jj[vi], lj], np.r_[ww[vi], lw]))
    p = f'aus/{ID[name]}{"_voll" if mode == "voll" else ""}'; levels = [(a[0]*SCALE[name], *a[1:]) for a in levels]; HJ = HJ*SCALE[name]; info = write(p+'.glb', ID[name], levels, HJ, names, tex, size); vv = levels[0][0]; sc = SCALE[name]; mu = HJ[names.index('mouth')]; json.dump(dict(height=round(float(np.percentile(vv[:, 2], 99.9)), 3), length=round(float(np.ptp(vv[:, 0])), 3), width=round(float(np.ptp(vv[:, 1])), 3), muzzle=[0, round(float(mu[2]), 3), round(float(mu[0]), 3)], verts=[b for a, b in info], tris=[a for a, b in info]), open(p+'.json', 'w'), indent=1)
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
            if ok.any(): P = f3[0]+b1[ok, None]*(f3[1]-f3[0])+b2[ok, None]*(f3[2]-f3[0]); _, j = T.query(P); o[Y.ravel()[ok], X.ravel()[ok]] = tt[j]
            else: o[lo[1]:h_[1]+1, lo[0]:h_[0]+1] = np.maximum(o[lo[1]:h_[1]+1, lo[0]:h_[0]+1], tt[T.query(f3.mean(0))[1]])      # smaller than a texel
    vs = [uv[..., 1] for a, uv in zip(low, uvs) if a[0] in ('cloth', 'cape', 'shawl')]
    if vs:      # the gaps between the cloth pieces carry the team colour too, else pale lines show from afar
        y0 = max(int(min(x.min() for x in vs)*size)-3, 0); y1 = int(max(x.max() for x in vs)*size)+4; b = o[y0:y1]; j = distance_transform_edt(b < .02, return_distances=False, return_indices=True); o[y0:y1] = b[j[0], j[1]]
    return o
if __name__ == '__main__': os.makedirs('aus', exist_ok=True); main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'spiel')
