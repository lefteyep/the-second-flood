"""python ipaket.py DIR out.glb [levels=1,2,3] [size=2048] : one game file as crowd.js wants it. Every level = ONE mesh with head and hair, one material, one texture set.
C = colour, team mask in alpha; O = occlusion, roughness, metal; N = normals, green up (glTF). Colours are turned into the terms of materials.js (game_light)."""
import sys, os, json, struct, io, numpy as np
from PIL import Image
D, out = sys.argv[1:3]; LV = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '1,2,3').split(',')]; SZ = int(sys.argv[4]) if len(sys.argv) > 4 else 2048; NAME = 'TS_Harpooner'
os.environ['FIG_OUT'] = D; import ifig2glb as fg, iva, irig
Y = np.array([.2126, .7152, .0722]); TEAM_NEW, MASK = np.array([.0369, .1010, .3014])*1.32, .90      # materials.js: cloth = grey * mix(1, team cloth * 1.32, mask)
CLOTH, METAL, SHELL = 1.45, -.7, .245
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)
def load(k, mode): im = Image.open(f'{D}/T_Iva_{k}.png').convert(mode); return np.dstack([np.asarray(c.resize((SZ, SZ), Image.LANCZOS) if im.width != SZ else c) for c in im.split()]).astype(np.float32)/255
def textures():
    C, O, N = load('C', 'RGBA'), load('O', 'RGB'), load('N', 'RGB'); c = lin(C[..., :3]); m = np.clip(C[..., 3], 0, 1); me = O[..., 2]; k = m*MASK
    g = (c@Y)*CLOTH/((1-k)+k*(TEAM_NEW@Y)); c = c*(1-m[..., None])+np.repeat(g[..., None], 3, 2)*m[..., None]                                # teal paint becomes grey, the game adds the team colour
    from scipy.ndimage import gaussian_filter; L = c@Y; pale = gaussian_filter(((m < .1)&(me < .3)&(L > .16)&(c[..., 0] < 2.1*c[..., 2])).astype(np.float32), 1.5)[..., None]; oc = O[..., :1]; c = c*(1-pale)+pale*c*SHELL*np.clip(L/.40, .3, .98)[..., None]**.8*(.45+.55*np.clip((oc-.2)/.7, 0, 1))      # shell far darker than paper, or the game's sun burns the plates to one white patch
    c = c/(1-.34*METAL*me)[..., None]; N[..., 1] = 1-N[..., 1]; u = lambda a: np.rint(np.clip(a, 0, 1)*255).astype('u1'); O[..., 1] = np.maximum(O[..., 1], .28)
    return Image.fromarray(np.dstack([u(srgb(np.clip(c, 0, 1))), u(k)]), 'RGBA'), Image.fromarray(u(O)), Image.fromarray(u(N))
g = dict(asset=dict(version='2.0', generator='ipaket.py'), scene=0, buffers=[{}], bufferViews=[], accessors=[], meshes=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)], extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp']); b = bytearray()
def view(data, target=None):
    while len(b) % 4: b.append(0)
    g['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(data), **({'target': target} if target else {}))); b.extend(data); return len(g['bufferViews'])-1
def put(x, ct, ty, target=None, mm=False, norm=False): n = dict(bufferView=view(x.tobytes(), target), componentType=ct, count=len(x), type=ty); n.update(dict(normalized=True) if norm else {}); n.update(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if mm else {}); g['accessors'].append(n); return len(g['accessors'])-1
def pic(im): f = io.BytesIO(); im.save(f, 'WEBP', quality=93, exact=True, alpha_quality=100, method=4); g['images'].append(dict(bufferView=view(f.getvalue()), mimeType='image/webp')); g['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(g['images'])-1)))); return len(g['textures'])-1
C, O, N = textures(); C.save(f'{D}/T_Iva_C_spiel{SZ}.png', compress_level=1); O.save(f'{D}/T_Iva_O_spiel{SZ}.png', compress_level=1); N.save(f'{D}/T_Iva_N_spiel{SZ}.png', compress_level=1)
g['materials'] = [dict(name=NAME, doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=pic(C)), metallicRoughnessTexture=dict(index=pic(O))), occlusionTexture=dict(index=1), normalTexture=dict(index=pic(N)), extras=dict(baseColorAlpha='teamMask'))]
H = np.array([irig.R0.head[x] for x in irig.R0.names])[:, [1, 2, 0]]; nb = len(H); g['nodes'] = [dict(name=f'b{i}', translation=H[i].tolist(), rotation=[0, 0, 0, 1]) for i in range(nb)]+[dict(name='Iva_Skeleton', children=list(range(nb)))]; I = np.tile(np.eye(4), (nb, 1, 1)); I[:, :3, 3] = -H; g['skins'] = [dict(name='Iva', joints=list(range(nb)), inverseBindMatrices=put(I.transpose(0, 2, 1).reshape(nb, 16).astype('<f4'), 5126, 'MAT4'), skeleton=nb)]; nd = []; tri = []
for i, l in enumerate(LV):
    L, _ = fg.read(f'{D}/Iva.fig', l); P = L['P']@fg.C.T/100; NN = L['N']@fg.C.T; NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9); F = L['F']; q = P[F.reshape(-1, 3)]; fn = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); ok = np.linalg.norm(fn, axis=1) > 1e-12; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); sg = np.sign((fn*NN.reshape(-1, 3, 3).sum(1)).sum(1)[ok].sum()) or 1; fn = np.repeat(fn*sg, 3, 0); bad = (fn*NN).sum(1) < .15; NN = np.where(bad[:, None]&(np.abs(fn).sum(1, keepdims=True) > 0), fn, NN)
    key = np.c_[F, np.round(L['U']*8192), np.round(NN*60)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); T = inv.reshape(-1, 3); T = T[:, ::-1] if sg < 0 else T; vi = F[first]; w = L['W'][vi]; w = w/w.sum(1, keepdims=True); j = np.where(w > 0, L['J'][vi].astype(int), 0); W = np.rint(w*255).astype(int); W[np.arange(len(W)), W.argmax(1)] += 255-W.sum(1)
    at = dict(POSITION=put(P[vi].astype('<f4'), 5126, 'VEC3', 34962, True), NORMAL=put(NN[first].astype('<f4'), 5126, 'VEC3', 34962), TEXCOORD_0=put(np.clip(L['U'][first], 0, 1).astype('<f4'), 5126, 'VEC2', 34962), JOINTS_0=put(np.c_[j, 0*j[:, :1]].astype('u1'), 5121, 'VEC4', 34962), WEIGHTS_0=put(np.c_[W, 0*W[:, :1]].astype('u1'), 5121, 'VEC4', 34962, norm=True))
    g['meshes'].append(dict(name=f'LOD{i}', primitives=[dict(attributes=at, indices=put(T.astype('<u4').ravel(), 5125, 'SCALAR', 34963), material=0)])); g['nodes'].append(dict(name=f'LOD{i}', mesh=i, skin=0)); nd.append(len(g['nodes'])-1); tri.append(len(T))
g['scenes'] = [dict(nodes=[nb]+nd)]
while len(b) % 4: b.append(0)
g['buffers'][0] = dict(byteLength=len(b)); s = json.dumps(g, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4); open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(s)+len(b))+struct.pack('<II', len(s), 0x4E4F534A)+s+struct.pack('<II', len(b), 0x004E4942)+bytes(b)); json.dump(dict(height=1.93, muzzle=[0, 1.4, .6]), open(out[:-4]+'.json', 'w')); print(out, 'triangles', tri, round((28+len(s)+len(b))/1e6, 1), 'MB')
