"""python paket.py DIR out.glb levels(voll|nah,mittel,fern) heads(0|0,1,2) [size=2048] [webp|png]
One game file as crowd.js wants it: every level LOD0/1/2 = ONE mesh (body and head together) on the 32 joints, all levels share ONE texture set, size x 1.25 size:
body square on top, below it the head square cut into two halves that lie side by side (split_head), so it keeps its full 1024 pixels at size 2048. C = colour with the team mask in alpha, O = occlusion/roughness/metal, N = normals, green up."""
import sys; sys.path.append('/mnt/project-files/footmen/modelle/methode'); import json, struct, io, numpy as np
from PIL import Image
D, out, LV, HD = sys.argv[1:5]; SZ = int(sys.argv[5]) if len(sys.argv) > 5 else 2048; FMT = sys.argv[6] if len(sys.argv) > 6 else 'webp'; K = __import__('os').environ.get('KOPF', '/home/claude/y/k5/out/'); HT = min(2048, SZ//2); TOT = SZ*5//4
def rd(f): d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; return json.loads(d[20:20+n]), d[28+n:]
g = dict(asset=dict(version='2.0', generator='yrsa paket.py'), scene=0, buffers=[{}], bufferViews=[], accessors=[], meshes=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)]); b = bytearray()
def view(data, target=None):
    while len(b) % 4: b.append(0)
    g['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(data), **({'target': target} if target else {}))); b.extend(data); return len(g['bufferViews'])-1
CT = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def arr(j, d, i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; assert v.get('byteStride', 0) in (0, np.dtype(CT[a['componentType']]).itemsize*NC[a['type']]); return np.frombuffer(d, CT[a['componentType']], a['count']*NC[a['type']], v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(a['count'], -1), a
def put(x, a, target=None, mm=False):
    n = dict(bufferView=view(x.tobytes(), target), componentType=a['componentType'], count=len(x), type=a['type']); n.update({'normalized': True} if a.get('normalized') else {}); n.update(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if mm else {}); g['accessors'].append(n); return len(g['accessors'])-1
def part(j, d, uv, off=None):
    p = j['meshes'][0]['primitives'][0]; o = {}
    for k, i in p['attributes'].items():
        x, a = arr(j, d, i)
        if k == 'POSITION' and off is not None: x = (x+np.array(off, 'f4')).astype('<f4')
        if k == 'TEXCOORD_0': assert x.min() > -1e-4 and x.max() < 1.0001, (x.min(), x.max()); x = np.clip(x, 0, 1); x = np.c_[x[:, 0]*uv[0], uv[2]+x[:, 1]*uv[1]].astype('<f4')
        if k == 'JOINTS_0': x = x.astype('u1')
        if k == 'WEIGHTS_0':
            w = x.astype(float); w /= w.sum(1, keepdims=True); q = np.rint(w*255).astype(int); q[np.arange(len(q)), q.argmax(1)] += 255-q.sum(1); x = q.astype('u1')
        o[k] = x
    # the jaw joint (5) keeps a tenth, the rest hangs on the head (4): otherwise it drags nose and upper lip along when she tilts her head
    J_, W_ = o['JOINTS_0'].copy(), o['WEIGHTS_0'].astype(int); r, c = np.nonzero((J_ == 5) & (W_ > 0)); mv = W_[r, c]-np.rint(W_[r, c]*.1).astype(int); h = (J_[r] == 4) & (W_[r] > 0); f = np.where(h.any(1), h.argmax(1), W_[r].argmin(1)); full = ~h.any(1) & (W_[r].min(1) > 0); f = np.where(full, c, f); mv = np.where(full, 0, mv)
    W_[r, c] -= mv; J_[r, f] = 4; W_[r, f] += mv; assert (W_.sum(1) == 255).all(); o['JOINTS_0'], o['WEIGHTS_0'] = J_.astype('u1'), W_.astype('u1')
    return o, arr(j, d, p['indices'])[0].astype('<u4')
PADF = 8/1024                                     # the two halves of the head overlap by a few rows, so that filtering finds the right neighbours
def split_head(o, ix):
    """cuts triangles at the middle of the head texture and moves the lower half beside the upper one"""
    o = {k: list(v) for k, v in o.items()}; uv = o['TEXCOORD_0']; new = {}; T = [[], []]
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new:
            a, b = k; t = (.5-uv[a][1])/(uv[b][1]-uv[a][1]); near = a if t < .5 else b
            for n, v in o.items(): v.append(v[near] if n in ('JOINTS_0', 'WEIGHTS_0') else (lambda x: x/np.linalg.norm(x) if n == 'NORMAL' else x)(v[a]*(1-t)+v[b]*t))
            new[k] = len(uv)-1
        return new[k]
    for t in ix.reshape(-1, 3):
        lo = [int(uv[i][1] >= .5) for i in t]; n = sum(lo)
        if n in (0, 3): T[int(n > 0)].append(tuple(t)); continue
        k = lo.index(int(n == 1)); a, b, c = t[k], t[(k+1) % 3], t[(k+2) % 3]; p, q = mid(a, b), mid(a, c); T[lo[k]].append((a, p, q)); T[1-lo[k]] += [(p, b, c), (p, c, q)]
    o = {k: np.array(v) for k, v in o.items()}; R = {k: [] for k in o}; I = []; n = 0; hv = SZ//4
    for h, L in enumerate(T):
        f = np.array(L); u, inv = np.unique(f, return_inverse=True); I.append(inv.reshape(-1)+n); n += len(u)
        for k, v in o.items():
            x = v[u].copy()
            if k == 'TEXCOORD_0': y = (x[:, 1]-(.5-PADF if h else 0))/(.5+PADF); x = np.c_[(x[:, 0]+h)*.5, (SZ+y*hv)/TOT].astype('<f4')
            R[k].append(x)
    return {k: np.concatenate(v).astype('u1' if k in ('JOINTS_0', 'WEIGHTS_0') else '<f4') for k, v in R.items()}, np.concatenate(I).astype('<u4').reshape(-1, 1)
AC = dict(POSITION=(5126, 'VEC3'), NORMAL=(5126, 'VEC3'), TEXCOORD_0=(5126, 'VEC2'), JOINTS_0=(5121, 'VEC4'), WEIGHTS_0=(5121, 'VEC4'))
def mesh(name, *Q):
    n = 0; I = []
    for o, ix in Q: I.append(ix+n); n += len(o['POSITION'])
    at = {k: put(np.concatenate([o[k] for o, _ in Q]), dict(componentType=c, type=t, normalized=k == 'WEIGHTS_0'), 34962, k == 'POSITION') for k, (c, t) in AC.items()}
    g['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=put(np.concatenate(I).astype('<u4'), dict(componentType=5125, type='SCALAR'), 34963), material=0)]))
def pic(im):
    f = io.BytesIO(); im.save(f, 'PNG', compress_level=6) if FMT == 'png' else im.save(f, 'WEBP', quality=93, exact=True, alpha_quality=100, method=4)
    g['images'].append(dict(bufferView=view(f.getvalue()), mimeType='image/'+FMT)); t = dict(sampler=0); t.update(dict(source=len(g['images'])-1) if FMT == 'png' else dict(extensions=dict(EXT_texture_webp=dict(source=len(g['images'])-1)))); g['textures'].append(t); return len(g['textures'])-1
def rz(im, w, h): return im if im.size == (w, h) else Image.merge(im.mode, [c.resize((w, h), Image.LANCZOS) for c in im.split()])
TEAM_NEW, MASK = np.array([.0369, .1010, .3014]), .94     # game version 0.7, materials.js: cloth = grey * mix(1, team cloth * 1.32, mask); team blue #3F7BE0
def game_light(C, O):
    """colours are made for my test light; here they are turned into what the game's own formulas need: cloth grey and mask for its darker team colour, STEEL_LIFT 1 would undo what the game takes off metal (x .66 at full metal), which looked chalky; below 0 it darkens further"""
    from ygemalt import TEAM, MUTE; Y = np.array([.2126, .7152, .0722]); a = np.asarray(C); c = a[..., :3]/255.; c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); me = np.asarray(O)[..., 2]/255.; b0 = np.clip(a[..., 3]/255./MUTE, 0, 1); b = np.clip((b0-.12)/.40, 0, 1); b = b*b*(3-2*b); from scipy.ndimage import grey_closing, gaussian_filter; n = max(3, SZ*11//2048); b = np.maximum(b, np.where(me < .05, grey_closing(b, (n, n)), 0)); b = np.where(me < .05, gaussian_filter(b, SZ/2048*1.2), b); m = b > .02
    old = 1-b0[m, None]*MUTE+b0[m, None]*MUTE*TEAM; k = b[m]*MASK; new = 1-k[:, None]+k[:, None]*TEAM_NEW; z = c[m]*((old@Y)/(new@Y)*(1+(CLOTH-1)*b[m]))[:, None]; g = z@Y; gm = np.median(g[b[m] > .9]); c[m] = z*np.where(b[m] > 0, (gm/np.maximum(g, 1e-3))**(.45*b[m]), 1)[:, None]; c /= (1-.34*STEEL_LIFT*me)[..., None]
    c = np.clip(c, 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055); return Image.fromarray(np.dstack([np.rint(c*255), np.rint(b*MASK*255)]).astype('u1'), 'RGBA')
CLOTH, STEEL_LIFT = 1.45, -.5
import os; SP = os.path.exists(f'{D}/T_Yrsa_C_spiel{SZ}.png')      # finish.py has painted the sheets in the game's own terms
def tex(c, mode, fill): X = Image.new(mode, (SZ, TOT), fill); B = rz(Image.open(f'{D}/T_Yrsa_{c}{f"_spiel{SZ}" if SP else ""}.png').convert(mode), SZ, SZ); B = B if SP or c != 'N' else Image.merge('RGB', [B.split()[0], B.split()[1].point(lambda v: 255-v), B.split()[2]]); B = B if SP else game_light(B, rz(Image.open(f'{D}/T_Yrsa_O.png').convert('RGB'), SZ, SZ)) if c == 'C' else B; X.paste(B, (0, 0)); H = Image.open(f'{K}T_YrsaKopf_{c}_{HT}.png').convert(mode); r = round(HT*(.5+PADF)); [X.paste(rz(H.crop((0, y, HT, y+r)), SZ//2, SZ//4), (x, SZ)) for x, y in ((0, 0), (SZ//2, HT-r))]; return X
if FMT == 'webp': g['extensionsUsed'] = g['extensionsRequired'] = ['EXT_texture_webp']
g['materials'] = [dict(name='HE_Captain', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=pic(tex('C', 'RGBA', (70, 60, 52, 0)))), metallicRoughnessTexture=dict(index=pic(tex('O', 'RGB', (255, 200, 0))))), occlusionTexture=dict(index=1), normalTexture=dict(index=pic(tex('N', 'RGB', (128, 128, 255)))), extras=dict(baseColorAlpha='teamMask'))]
j0 = None; nd = []; tri = []
for i, (l, h) in enumerate(zip(LV.split(','), HD.split(','))):
    j, d = rd(f'{D}/glb/Yrsa_{l}.glb')
    if j0 is None:
        j0 = j; s = j['skins'][0]; jn = [j['nodes'][k] for k in s['joints']]; g['nodes'] = [{k: v for k, v in n.items()} for n in jn]; assert all('children' not in n for n in jn) and [n['name'] for n in jn] == [f'b{k}' for k in range(32)]; x, a = arr(j, d, s['inverseBindMatrices']); g['nodes'].append(dict(name='Yrsa_Skeleton', children=list(range(32)))); g['skins'] = [dict(name='Yrsa', joints=list(range(32)), inverseBindMatrices=put(x, a), skeleton=32)]
    q = part(j, d, (1, SZ/TOT, 0)); hj, hd = rd(f'{K}YR_Kopf_lod{h}.glb'); hq = split_head(*part(hj, hd, (1, 1, 0), (0, 1.698, .0075))); mesh(f'LOD{i}', q, hq); tri.append((len(q[1])//3, len(hq[1])//3, (len(q[1])+len(hq[1]))//3))
    g['nodes'].append(dict(name=f'LOD{i}', mesh=i, skin=0)); nd.append(len(g['nodes'])-1)
g['scenes'] = [dict(nodes=[32]+nd)]
while len(b) % 4: b.append(0)
g['buffers'][0] = dict(byteLength=len(b)); s = json.dumps(g, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4)
open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(s)+len(b))+struct.pack('<II', len(s), 0x4E4F534A)+s+struct.pack('<II', len(b), 0x004E4942)+bytes(b)); print(out, 'body/head/total', tri, round((28+len(s)+len(b))/1e6, 1), 'MB')
