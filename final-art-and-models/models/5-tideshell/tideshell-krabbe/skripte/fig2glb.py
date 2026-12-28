"""Light browser version of a finished figure: python fig2glb.py <Name|all> [level=2] [texture=1024]. Reads out/<Name>.fig + textures, writes out/web/<Name>.glb.
glTF: metres, Y up, faces +Z, origin on the ground. One node per bone (flat, pivot = centre of what it moves), one animation per clip, 30 pictures/s.
Team colour: extras.teamMask on the material is the index of a grey texture; colour = base * mix(1, min(3, team_linear*2.6), mask)."""
import sys, os, struct, json, io, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
CLIPS = {'idle': (0, 32), 'walk': (32, 32), 'attack': (64, 24), 'attack2': (88, 24), 'cast': (112, 24), 'death': (136, 24), 'ready': (160, 32), 'ready2': (192, 32), 'ready3': (224, 32)}; LOOP = ('idle', 'walk', 'ready', 'ready2', 'ready3'); FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('FIG_OUT', os.path.join(HERE, 'out'))
WEB = os.environ.get('WEB', 'web')
def read(path, level):
    b = open(path, 'rb').read(); m, nl, nb, nf = struct.unpack_from('<4sIII', b); assert m == b'FIG1'; o = 16; L = None
    def take(n, t): nonlocal o; a = np.frombuffer(b, t, n, o); o += n*4; return a
    for l in range(nl):
        n, k = struct.unpack_from('<II', b, o); o += 8
        d = dict(P=take(n*3, '<f4').reshape(-1, 3), J=take(n*3, '<f4').reshape(-1, 3), W=take(n*3, '<f4').reshape(-1, 3), F=take(k*3, '<i4'), U=take(k*6, '<f4').reshape(-1, 2), N=take(k*9, '<f4').reshape(-1, 3))
        if l == level: L = d
    A = take(nf*nb*12, '<f4').reshape(nf, nb, 3, 4); assert o == len(b); return L, A
# Unreal (cm, y mirrored) -> glTF: x' = -y, y' = z, z' = x
C = np.array([[0, -1, 0], [0, 0, 1], [1, 0, 0.]])
def quat(R):
    m = R; t = np.stack([1+m[..., 0, 0]-m[..., 1, 1]-m[..., 2, 2], 1-m[..., 0, 0]+m[..., 1, 1]-m[..., 2, 2], 1-m[..., 0, 0]-m[..., 1, 1]+m[..., 2, 2], 1+m[..., 0, 0]+m[..., 1, 1]+m[..., 2, 2]], -1); k = t.argmax(-1)
    a, b, c, d, e, f = m[..., 2, 1]-m[..., 1, 2], m[..., 0, 2]-m[..., 2, 0], m[..., 1, 0]-m[..., 0, 1], m[..., 0, 1]+m[..., 1, 0], m[..., 0, 2]+m[..., 2, 0], m[..., 1, 2]+m[..., 2, 1]
    q = np.stack([np.stack([t[..., 0], d, e, a], -1), np.stack([d, t[..., 1], f, b], -1), np.stack([e, f, t[..., 2], c], -1), np.stack([a, b, c, t[..., 3]], -1)], -2); q = np.take_along_axis(q, k[..., None, None].repeat(4, -1), -2)[..., 0, :]; return q/np.linalg.norm(q, axis=-1, keepdims=True)
def convert(name, level=2, size=1024):
    L, A = read(f'{OUT}/{name}.fig', level); nf, nb = A.shape[:2]; P = L['P']@C.T/100; N = L['N']@C.T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    # loop normals that point away from their own small face give black/white dots in the browser: take the face normal there
    q_ = P[L['F'].reshape(-1, 3)]; fn = np.cross(q_[:, 1]-q_[:, 0], q_[:, 2]-q_[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); s_ = np.sign((fn*N.reshape(-1, 3, 3).sum(1)).sum(1)); g_ = np.sign(s_.sum()) or 1; fn = np.repeat(fn*g_, 3, 0); bad_ = (fn*N).sum(1) < .15; N = np.where(bad_[:, None] & (np.abs(fn).sum(1, keepdims=True) > 0), fn, N); print('normals repaired', int(bad_.sum()), 'of', len(N))
    R = C@A[..., :3]@C.T; T = A[..., 3]@C.T/100; key = np.c_[L['F'], np.round(L['U']*8192), np.round(N*60)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); vi = L['F'][first]
    tri = inv.reshape(-1, 3); p = P[tri_v(L)]; g = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); fl = ((g*N.reshape(-1, 3, 3).sum(1)).sum(1) < 0).mean(); tri = tri[:, ::-1] if fl > .5 else tri
    w = L['W'][vi]; j = L['J'][vi].astype(int); j = np.where(w > 0, j, 0); W4 = np.c_[w, 0*w[:, :1]].astype('<f4'); J4 = np.c_[j, 0*j[:, :1]].astype(np.uint8); H = np.zeros((nb, 3))
    for b in range(nb): s = ((L['J'] == b)*L['W']).sum(1); H[b] = (P*s[:, None]).sum(0)/s.sum() if s.sum() > 1e-6 else 0
    TT = np.einsum('fbij,bj->fbi', R, H)+T; Qn = quat(R)
    for f in range(1, nf): s = (Qn[f]*Qn[f-1]).sum(-1) < 0; Qn[f][s] *= -1
    bin_ = bytearray(); views = []; acc = []
    def view(raw, target=None):
        while len(bin_) % 4: bin_.append(0)
        views.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(raw), **({'target': target} if target else {})}); bin_.extend(raw); return len(views)-1
    def accessor(a, typ, comp, target=None, mm=False): v = view(a.tobytes(), target); acc.append({'bufferView': v, 'componentType': comp, 'count': len(a), 'type': typ, **({'min': np.atleast_1d(a.min(0)).tolist(), 'max': np.atleast_1d(a.max(0)).tolist()} if mm else {})}); return len(acc)-1
    at = {'POSITION': accessor(P[vi].astype('<f4'), 'VEC3', 5126, 34962, True), 'NORMAL': accessor(N[first].astype('<f4'), 'VEC3', 5126, 34962), 'TEXCOORD_0': accessor(L['U'][first].astype('<f4'), 'VEC2', 5126, 34962), 'JOINTS_0': accessor(J4, 'VEC4', 5121, 34962), 'WEIGHTS_0': accessor(W4, 'VEC4', 5126, 34962)}
    ix = accessor(tri.astype('<u2').ravel() if len(vi) < 65536 else tri.astype('<u4').ravel(), 'SCALAR', 5123 if len(vi) < 65536 else 5125, 34963); I = np.tile(np.eye(4), (nb, 1, 1)); I[:, :3, 3] = -H; ibm = accessor(I.transpose(0, 2, 1).reshape(nb, 16).astype('<f4'), 'MAT4', 5126)
    c, o, n = [np.dstack([np.asarray(x.resize((size, size), Image.BOX)) for x in Image.open(f'{OUT}/T_{name}_{k}.png').convert('RGBA').split()]) for k in 'CON']; n = n.copy(); n[..., 1] = 255-n[..., 1]; c = tint(c, os.environ['TINT']) if os.environ.get('TINT') else c; em = (c[..., :3]*(o[..., 3:]/255.)).astype(np.uint8); images = []
    def img(a, q, s=None):
        i = Image.fromarray(a); i = i.resize((s, s), Image.BOX) if s else i; b = io.BytesIO(); i.save(b, 'JPEG', quality=q, subsampling=0); images.append({'bufferView': view(b.getvalue()), 'mimeType': 'image/jpeg'}); return len(images)-1
    tc, to, tn, te, tm = img(c[..., :3], 88), img(o[..., :3], 85), img(n[..., :3], 90), img(em, 85, size//2), img(c[..., 3], 85, size//2)
    mat = {'name': name, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': tc}, 'metallicRoughnessTexture': {'index': to}}, 'occlusionTexture': {'index': to}, 'normalTexture': {'index': tn}, 'emissiveTexture': {'index': te}, 'emissiveFactor': [1, 1, 1], 'extras': {'teamMask': tm}}
    nodes = [{'name': f'b{b}', 'translation': TT[0, b].tolist(), 'rotation': Qn[0, b].tolist()} for b in range(nb)]+[{'name': name, 'mesh': 0, 'skin': 0}, {'name': name+'_Skeleton', 'children': list(range(nb))}]; anims = []
    for clip, (s, m) in CLIPS.items():
        if s+m > nf: continue
        fr = list(range(s, s+m))+([s] if clip in LOOP and abs(TT[s]-TT[s+m-1]).max() > 1e-4 else []); t = accessor((np.arange(len(fr))/FPS).astype('<f4'), 'SCALAR', 5126, mm=True); ch = []; sm = []
        for b in range(nb):
            for path, a, ty in (('translation', TT[fr, b], 'VEC3'), ('rotation', Qn[fr, b], 'VEC4')): sm.append({'input': t, 'output': accessor(a.astype('<f4'), ty, 5126), 'interpolation': 'LINEAR'}); ch.append({'sampler': len(sm)-1, 'target': {'node': b, 'path': path}})
        anims.append({'name': clip, 'samplers': sm, 'channels': ch})
    bv = len(bin_); js = {'asset': {'version': '2.0', 'generator': 'fig2glb'}, 'scene': 0, 'scenes': [{'nodes': [nb+1, nb]}], 'nodes': nodes, 'meshes': [{'name': name, 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}], 'skins': [{'joints': list(range(nb)), 'inverseBindMatrices': ibm, 'skeleton': nb+1}], 'materials': [mat], 'textures': [{'source': i, 'sampler': 0} for i in range(len(images))], 'samplers': [{'magFilter': 9729, 'minFilter': 9987}], 'images': images, 'animations': anims, 'accessors': acc, 'bufferViews': views}
    while len(bin_) % 4: bin_.append(0)
    js['buffers'] = [{'byteLength': len(bin_)}]; J = json.dumps(js, separators=(',', ':')).encode(); J += b' '*(-len(J) % 4); os.makedirs(f'{OUT}/{WEB}', exist_ok=True)
    with open(f'{OUT}/{WEB}/{name}.glb', 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28+len(J)+len(bin_))); f.write(struct.pack('<II', len(J), 0x4E4F534A)); f.write(J); f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)
    # own check: rebuilt skin equals the source
    k = 74; v0 = np.einsum('vk,vkij,vj->vi', w, R[k][j], P[vi])+np.einsum('vk,vki->vi', w, T[k][j]); print(f'{name}: {len(tri)} triangles, {len(vi)} points, {nb} bones, {(28+len(J)+len(bin_))/1e6:.1f} MB, height {np.ptp(P[:,1]):.2f}, faces flipped {fl:.2f}, orth {abs(np.einsum("fbij,fbkj->fbik",R,R)-np.eye(3)).max():.4f}'); return v0
def tint(c, hexa):
    """Fixed team colour for pictures (TINT=#2f5fa8)."""
    t = np.array([int(hexa.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)])**2.2; m = c[..., 3:]/255.; l = (c[..., :3]/255.)**2.2*(1-m+m*np.minimum(3, t*2.6)); return np.dstack([(np.clip(l, 0, 1)**(1/2.2)*255).astype(np.uint8), c[..., 3]])
def tri_v(L): return L['F'].reshape(-1, 3)
if __name__ == '__main__':
    lv = int(sys.argv[2]) if len(sys.argv) > 2 else 2; sz = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
    for n in (sorted(x[:-4] for x in os.listdir(OUT) if x.endswith('.fig')) if sys.argv[1] == 'all' else sys.argv[1].split(',')): convert(n, lv, sz)
