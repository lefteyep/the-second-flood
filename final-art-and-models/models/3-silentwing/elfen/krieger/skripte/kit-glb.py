"""kit.glb: writes the GLB of the contract directly (full control over size, alpha mask, clips)."""
import numpy as np, json, struct, io, os
from PIL import Image
from .core import *
g3 = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)

def webp(a, q=84, alpha=None):
    a = np.flipud((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); b = io.BytesIO(); im = Image.fromarray(a, 'RGBA' if a.shape[2] == 4 else 'RGB'); im.save(b, 'WEBP', quality=q, method=6, exact=True, alpha_quality=alpha or 80); return b.getvalue()
def verts(m, CN, J, W):
    "unique (position, normal, uv) vertices of a mesh with corner data"
    f = m.F.ravel(); n = CN.reshape(-1, 3); uv = m.UV.reshape(-1, 2); k = np.c_[np.round(m.V[f] / 2e-5), np.round(n * 60), np.round(uv * 8192)].astype(np.int64); _, ix, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); F = inv.reshape(-1, 3); ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F = F[ok]
    # vertex cache friendly order: by first use
    o = np.full(len(ix), -1); u, first = np.unique(F.ravel(), return_index=True); r = u[np.argsort(first)]; o[r] = np.arange(len(r)); F = o[F]; ix = ix[r]; return dict(P=m.V[f][ix], N=unit(n[ix]), UV=uv[ix], J=J[f][ix], W=W[f][ix], F=F)
def write(c, path):
    bufs = []; views = []; acc = []; off = 0
    def view(b, target=None):
        nonlocal off
        b += b'\0' * (-len(b) % 4); v = dict(buffer=0, byteOffset=off, byteLength=len(b)); off += len(b); bufs.append(b); views.append(v)
        if target: v['target'] = target
        return len(views) - 1
    def access(a, ct, ty, target=None, norm=False, mm=False, stride=None):
        a = np.ascontiguousarray(a); d = dict(componentType=ct, count=len(a), type=ty, bufferView=view(a.tobytes(), target))
        if stride: views[d['bufferView']]['byteStride'] = stride
        if norm: d['normalized'] = True
        if mm: d['min'] = np.atleast_1d(a.min(0)).astype(float).tolist(); d['max'] = np.atleast_1d(a.max(0)).astype(float).tolist()
        acc.append(d); return len(acc) - 1
    r = c.rig; Lf = np.asarray(c.lift, float); names = r.names; idx = {n: i for i, n in enumerate(names)}; meshes = []; nodes = []
    for lod, (m, CN, J, W) in enumerate(LODS := [(c.lo, c.CN, c.WJ, c.WW), c.lod1, *([c.lod2] if getattr(c, 'lod2', None) else []), *(getattr(c, 'mehr', None) or [])]):
        v = verts(m, CN, J, W); w = np.round(v['W'] * 255).astype(int); w[:, 0] += 255 - w.sum(1); jj = np.where(w > 0, v['J'], 0); n8 = np.zeros((len(v['N']), 4), np.int8); n8[:, :3] = np.round(g3(v['N']) * 127)
        at = dict(POSITION=access((np.round(g3(v['P'] + Lf) * 8192) / 8192).astype(np.float32), 5126, 'VEC3', 34962, mm=True), NORMAL=access(n8, 5120, 'VEC3', 34962, True, stride=4), TEXCOORD_0=access(np.round(np.clip(np.c_[v['UV'][:, 0], 1 - v['UV'][:, 1]], 0, 1) * 65535).astype(np.uint16), 5123, 'VEC2', 34962, True), JOINTS_0=access(jj.astype(np.uint8), 5121, 'VEC4', 34962), WEIGHTS_0=access(w.astype(np.uint8), 5121, 'VEC4', 34962, True))
        F = v['F'].astype(np.uint16 if len(v['P']) < 65536 else np.uint32); meshes.append(dict(name=f'LOD{lod}', primitives=[dict(attributes=at, indices=access(F.ravel(), 5123 if F.dtype == np.uint16 else 5125, 'SCALAR', 34963), material=0)], **(dict(extras=dict(fehlerMm=c.fehler[lod], dreiecke=len(F))) if getattr(c, 'fehler', None) else {}))); c.meta.setdefault('verts', []).append(len(v['P'])); c.meta.setdefault('tris', []).append(len(F))
    nb = len(names)
    for i, n in enumerate(names):
        p = r.parent[n]; nd = dict(name=n, translation=[round(float(x), 6) for x in g3(r.pos[n] - (r.pos[p] if p else -Lf))]); ch = [idx[q] for q in names if r.parent[q] == n]
        if ch: nd['children'] = ch
        nodes.append(nd)
    ibm = np.tile(np.eye(4, dtype=np.float32), (nb, 1, 1)); ibm[:, 3, :3] = -g3(np.array([r.pos[n] + Lf for n in names])); skin = dict(joints=list(range(nb)), skeleton=0, inverseBindMatrices=access(ibm.reshape(-1, 16), 5126, 'MAT4')); roots = [i for i, n in enumerate(names) if r.parent[n] is None]
    for l in range(len(LODS)): nodes.append(dict(name=f'LOD{l}', mesh=l, skin=0))
    big = c.tex > 1024; q = getattr(c, 'webp_q', {}); T = c.img; im = [('base', webp(np.dstack([T['base']]), q.get('base', 66 if big else 74))), ('normal', webp(T['normal'] * .5 + .5, q.get('normal', 50 if big else 64))), ('orm', webp(T['orm'], q.get('orm', 50 if big else 58)))]
    if T.get('emis') is not None: im.append(('emis', webp(T['emis'], 80)))
    images = []; texs = []
    for n, b in im: images.append(dict(name=n, mimeType='image/webp', bufferView=view(b))); texs.append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(images) - 1))))
    mat = dict(name=c.name, alphaMode='OPAQUE', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=2), metallicFactor=1, roughnessFactor=1), normalTexture=dict(index=1), occlusionTexture=dict(index=2), extras=dict(baseColorAlpha='teamMask'))
    if len(im) > 3: mat['emissiveTexture'] = dict(index=3); mat['emissiveFactor'] = [1, 1, 1]
    anims = []; clips = {}
    for cn, cl in c.clips.items():
        n = len(cl.Q); t = access((np.arange(n) / cl.fps).astype(np.float32), 5126, 'SCALAR', mm=True); sm = []; ch = []; clips[cn] = round((n - 1) / cl.fps, 4)
        for i, b in enumerate(names):
            Q = cl.Q[:, i]; Q = np.stack([Q[:, 0], Q[:, 2], -Q[:, 1], Q[:, 3]], 1)
            if np.abs(np.abs(Q[:, 3]) - 1).max() < 2e-6: continue
            for k in range(1, n):
                if Q[k] @ Q[k - 1] < 0: Q[k] *= -1
            const = np.abs(Q - Q[0]).max() < 1e-4; o = access(np.round((Q[:1] if const else Q) * 32767).astype(np.int16), 5122, 'VEC4', norm=True); ti = access(np.zeros(1, np.float32), 5126, 'SCALAR', mm=True) if const else t; sm.append(dict(input=ti, output=o, interpolation='LINEAR')); ch.append(dict(sampler=len(sm) - 1, target=dict(node=i, path='rotation')))
        for b, X_ in cl.T.items(): i = idx[b]; base = r.pos[b] - (r.pos[r.parent[b]] if r.parent[b] else -Lf); sm.append(dict(input=t, output=access(g3(base + X_).astype(np.float32), 5126, 'VEC3'), interpolation='LINEAR')); ch.append(dict(sampler=len(sm) - 1, target=dict(node=i, path='translation')))
        a = dict(name=cn, samplers=sm, channels=ch)
        if cl.speed: a['extras'] = dict(speed=round(cl.speed, 4))
        anims.append(a)
    js = dict(asset=dict(version='2.0', generator='footmen kit'), extensionsUsed=['EXT_texture_webp', 'KHR_mesh_quantization'], extensionsRequired=['EXT_texture_webp', 'KHR_mesh_quantization'], scene=0, scenes=[dict(name=c.name, nodes=roots + [nb + l for l in range(len(LODS))], extras=dict(speed=clips and getattr(c.clips.get('walk'), 'speed', 0) or 0))], nodes=nodes, meshes=meshes, skins=[skin], materials=[mat], textures=texs, images=images, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=off)])
    if anims: js['animations'] = anims
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = b''.join(bufs); tot = 12 + 8 + len(j) + 8 + len(b); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, tot) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)
    try:      # lossless meshopt compression (the loader of the game decodes it); without node the plain file stays valid
        import subprocess; p_ = subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack.mjs'), path], capture_output=True, text=True, timeout=120); tot = os.path.getsize(path)
        if p_.returncode: print('WARNING pack.mjs failed, file left uncompressed:', p_.stderr[-400:])
    except Exception as e: print('WARNING pack.mjs did not run, file left uncompressed:', e)
    mt = c.meta; info = dict(walkSpeed=round(getattr(c.clips.get('walk'), 'speed', 0) or 0, 3), height=round(max(float(p.lo.V[:, 2].max()) + Lf[2] for p in c.parts if not p.held), 3), hitFrac=.4, muzzle=[round(float(x), 3) for x in g3(np.asarray(mt.get('muzzle', [0, -.5, 1.3]), float))], clips=clips)
    info.update({k: v for k, v in mt.items() if k not in ('muzzle',)}); json.dump(info, open(path[:-4] + '.json', 'w'), indent=1); c.sizes = {n: len(b) for n, b in im}; return tot
