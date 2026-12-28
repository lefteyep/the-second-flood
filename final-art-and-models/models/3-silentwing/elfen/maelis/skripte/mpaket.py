"""python mpaket.py DIR out.glb [size=2048] : one game file of Maelis from DIR/Maelis.fig + T_Maelis_*.png. Levels LODn = one mesh each on 51 joints, one texture set.
extras.fehlerMm = 95 % quantile of the distance to the full mesh (measured here); the last level is only for shadows (100)."""
import sys, json, struct, io, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None
import rigm
D, out = sys.argv[1:3]; SZ = int(sys.argv[3]) if len(sys.argv) > 3 else 2048
CLOTH, MASK, SILVER_K, PALE_K = [float(os.environ.get(k, d)) for k, d in (('CLOTH', .06), ('MASK', .90), ('SILVER_K', .62), ('PALE_K', .25))]
C = np.array([[0, -1, 0], [0, 0, 1], [1, 0, 0.]])                     # .fig: cm, x forward, y mirrored -> glTF
def levels(path):
    b = open(path, 'rb').read(); m, nl, nb, nf = struct.unpack_from('<4sIII', b); o = 16; L = []
    for l in range(nl):
        n, k = struct.unpack_from('<II', b, o); o += 8; d = {}
        for key, c, t, w in (('P', n*3, '<f4', 3), ('J', n*3, '<f4', 3), ('W', n*3, '<f4', 3), ('F', k*3, '<i4', 1), ('U', k*6, '<f4', 2), ('N', k*9, '<f4', 3)): d[key] = np.frombuffer(b, t, c, o).reshape(-1, w); o += c*4
        L.append(d)
    return L, nb
L, nb = levels(f'{D}/Maelis.fig'); H_ = rigm.full(); ORD = rigm.ORDER+[k for k in H_ if k not in rigm.ORDER]; H = np.array([H_[k][1] for k in ORD])[:, [1, 2, 0]]; assert len(ORD) == nb
g = dict(asset=dict(version='2.0', generator='maelis mpaket.py'), scene=0, bufferViews=[], accessors=[], meshes=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)]); b = bytearray()
def view(x, target=None):
    while len(b) % 4: b.append(0)
    g['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(x), **({'target': target} if target else {}))); b.extend(x); return len(g['bufferViews'])-1
def acc(x, typ, comp, target=None, mm=False, norm=False):
    a = dict(bufferView=view(x.tobytes(), target), componentType=comp, count=len(x), type=typ)
    if mm: a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    if norm: a['normalized'] = True
    g['accessors'].append(a); return len(g['accessors'])-1
rg = np.random.default_rng(1); ref = None; info = []
for l, d in enumerate(L):
    if l == 0:                                                         # the full mesh is only the measure; it goes into the "voll" file
        ref = d
        if not os.environ.get('VOLL'): continue
    elif os.environ.get('VOLL'): break
    P = d['P']@C.T/100; F = d['F'].reshape(-1); N = d['N']@C.T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    q = P[F.reshape(-1, 3)]; fn = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); fl = np.linalg.norm(fn, axis=1); fn /= np.maximum(fl, 1e-12)[:, None]; T3 = N.reshape(-1, 3, 3); s = (fn*T3.sum(1)).sum(1); flip = (s < 0).mean() > .5; fn = -fn if flip else fn
    f3 = np.repeat(fn, 3, 0); bad = (N*f3).sum(1) < .05; N = np.where(bad[:, None], f3, N); ok = fl > 1e-12
    key = np.c_[F, np.round(d['U']*8192), np.round(N*40)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); tri = inv.reshape(-1, 3)[ok]; tri = tri[:, ::-1] if flip else tri; tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]; vi = F[first]
    w = d['W'][vi].astype(float); w /= w.sum(1, keepdims=True); W = np.rint(w*255).astype(int); W[np.arange(len(W)), W.argmax(1)] += 255-W.sum(1); J = np.where(W > 0, d['J'][vi], 0).astype('u1'); W = np.c_[W, 0*W[:, :1]].astype('u1'); J = np.c_[J, 0*J[:, :1]].astype('u1')
    # distance: points spread over the level's faces against points of the full mesh, and the other way round
    if l:
        fr = ref['P'][ref['F'].reshape(-1, 3)]; pick = lambda T, n: (lambda ar, k, r: T[k, 0]*(1-np.sqrt(r[:, :1]))+T[k, 1]*np.sqrt(r[:, :1])*(1-r[:, 1:])+T[k, 2]*np.sqrt(r[:, :1])*r[:, 1:])(0, rg.choice(len(T), n, p=(lambda a: a/a.sum())(np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1))), rg.random((n, 2)))
        A = pick(fr, 60000); B_ = pick(d['P'][d['F'].reshape(-1, 3)], 1500000); e = np.quantile(cKDTree(B_).query(A)[0]*10, .95); e = max(0, e-.9)
    else: e = 0
    last = l == len(L)-1; mm = 100 if last else round(max(e, info[-1][1]+.3 if info else .5), 1); info.append((len(tri), mm))
    at = dict(POSITION=acc(P[vi].astype('<f4'), 'VEC3', 5126, 34962, True), NORMAL=acc(N[first].astype('<f4'), 'VEC3', 5126, 34962), TEXCOORD_0=acc(np.clip(d['U'][first], 0, 1).astype('<f4'), 'VEC2', 5126, 34962), JOINTS_0=acc(J, 'VEC4', 5121, 34962), WEIGHTS_0=acc(W, 'VEC4', 5121, 34962, norm=True))
    g['meshes'].append(dict(name=f'LOD{len(info)-1}', extras=dict(fehlerMm=mm, dreiecke=len(tri)), primitives=[dict(attributes=at, indices=acc(tri.astype('<u4').ravel(), 'SCALAR', 5125, 34963), material=0)])); print('LOD', len(info)-1, len(tri), len(vi), mm, 'mm, normals repaired', round(bad.mean(), 4), flush=True)
from PIL import ImageFilter
rd = lambda k: [np.asarray(c.resize((SZ, SZ), Image.BOX), np.float32)/255 for c in Image.open(f'{D}/T_Maelis_{k}.png').convert('RGBA').split()]
c = rd('C'); o = rd('O'); n = rd('N'); col = np.stack(c[:3], -1); m = c[3]; me = o[2]; lin = np.where(col <= .04045, col/12.92, ((col+.055)/1.055)**2.4); Y = lin@np.array([.2126, .7152, .0722])
k = np.clip((m-.35)/.5, 0, 1); k = k*k*(3-2*k); w = k > .9; fut = (Y < .05) & (lin[..., 1] > 1.10*lin[..., 0]) & (me < .15) & (o[3] < .05); fut = np.asarray(Image.fromarray((fut*255).astype('u1')).filter(ImageFilter.MedianFilter(5))) > 127; from scipy.ndimage import binary_propagation, binary_dilation, binary_closing; gate = (Y < .10) & (me < .15) & (o[3] < .05) & (lin[..., 0] < 1.02*lin[..., 1]); core = np.asarray(Image.fromarray((fut*255).astype('u1')).filter(ImageFilter.MinFilter(15))) > 127; fut = fut | (binary_dilation(core, iterations=SZ//25) & binary_propagation(core, mask=gate|fut)); print('dark lining counted as cloth', round((fut & (k < .5)).mean(), 4)); k = np.maximum(k, fut); med = np.median(Y[w]); grey = CLOTH*np.clip(Y/med, .05, 6)**.62; em = lin*o[3][..., None]
from PIL import ImageDraw                                              # the face by its place on the model: pale skin and hair have the same colour
d = L[1]; q = d['P'][d['F'].reshape(-1, 3)]/100; q = q if np.ptp(q[..., 2]) > 1.5 else q; ab = np.abs(q[..., 1]); on = ((q[..., 2] > 1.68) & (q[..., 2] < 1.90) & (ab < .069-.007*(q[..., 0] < .02)) & (q[..., 0] > -.005)).all(1); fm = Image.new('L', (SZ, SZ)); dr = ImageDraw.Draw(fm); uv = d['U'].reshape(-1, 3, 2)[on]
for t in uv*SZ: dr.polygon([tuple(p) for p in t], fill=255, outline=255)
face = np.asarray(fm.filter(ImageFilter.MaxFilter(5)))[..., None] > 0; print('face triangles', on.sum(), 'share', round(face.mean(), 4), 'colour', (lin[face[..., 0]].mean(0)).round(3))
bright = np.clip((lin.min(-1)-.18)/.25, 0, 1)[..., None]; lin = lin*np.where(me[..., None] > .25, SILVER_K, 1-(1-np.where((lin[..., :1] > 1.55*lin[..., 2:3]) | face, .62, PALE_K))*bright); lin = lin*(1-k[..., None])+grey[..., None]*k[..., None]
COOL = float(os.environ.get('COOL', .60)); skin = (face[..., 0] | (lin[..., 0] > 1.45*lin[..., 2])) & (me < .2) & (o[3] < .03) & (k < .1) & (lin@np.array([.2126, .7152, .0722]) > .05); y_ = (lin@np.array([.2126, .7152, .0722]))[..., None]; lip = np.clip((lin[..., 0]/np.maximum(lin[..., 1], 1e-3)-1.75)/.5, 0, 1); a_ = gaussian_filter((skin*COOL*(1-.7*lip)).astype(np.float32), 1.2)[..., None]; lin = lin*(1-a_)+y_*np.array([1.09, .985, .92])*a_          # skin: cool and very pale as painted, lips keep their colour
srgb = lambda x: np.clip(np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055), 0, 1); u8 = lambda x: np.rint(x*255).astype('u1')
def pic(a, q=93): f = io.BytesIO(); Image.fromarray(a).save(f, 'WEBP', quality=q, exact=True, alpha_quality=100, method=4); g['images'].append(dict(bufferView=view(f.getvalue()), mimeType='image/webp')); g['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(g['images'])-1)))); return len(g['textures'])-1
tc = pic(u8(np.dstack([srgb(lin), k*MASK]))); to = pic(u8(np.dstack([o[0], o[1], o[2]]))); tn = pic(u8(np.dstack([n[0], 1-n[1], n[2]]))); te = pic(u8(srgb(em*1.5*np.array([1., .66, .34]))), 88)
if os.environ.get('PNGS'): Image.fromarray(u8(srgb(lin))).save(f'{D}/spiel_C.png')
g['materials'] = [dict(name='Maelis', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=tc), metallicRoughnessTexture=dict(index=to)), occlusionTexture=dict(index=to), normalTexture=dict(index=tn), emissiveTexture=dict(index=te), emissiveFactor=[1, 1, 1])]
I = np.tile(np.eye(4), (nb, 1, 1)); I[:, :3, 3] = -H; ib = acc(I.transpose(0, 2, 1).reshape(nb, 16).astype('<f4'), 'MAT4', 5126)
nm = len(g['meshes']); g['nodes'] = [dict(name=f'b{i}', translation=H[i].tolist()) for i in range(nb)]+[dict(name=f'LOD{i}', mesh=i, skin=0) for i in range(nm)]+[dict(name='Maelis', children=list(range(nb+nm)))]
g['skins'] = [dict(joints=list(range(nb)), inverseBindMatrices=ib)]; g['scenes'] = [dict(nodes=[nb+nm])]; g['extensionsUsed'] = g['extensionsRequired'] = ['EXT_texture_webp']
while len(b) % 4: b.append(0)
g['buffers'] = [dict(byteLength=len(b))]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(b))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(b), 0x4E4942)+b); print(out, len(b)//1000, 'kB', info, 'height', round(float(ref['P'][:, 2].max()/100), 2))
