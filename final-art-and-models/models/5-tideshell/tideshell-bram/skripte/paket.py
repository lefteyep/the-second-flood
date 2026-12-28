"""Spieldatei aus einer Figur: Stufen in Gitterweiten, gemessener Abstand zur vollen Fassung (fehlerMm), Farben für das Spiellicht."""
import json, struct, io, os, time, numpy as np, cv2
from PIL import Image; from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
CLOTH, MASK, SILVER_K, PALE_K = [float(os.environ.get(k, d)) for k, d in (('CLOTH', .17), ('MASK', .90), ('SILVER_K', .80), ('PALE_K', .55))]; HAIR_K = float(os.environ.get('HAIR_K', .45))
C_ = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]])      # +X vorn, +Y links, Z oben -> glTF: +Z vorn, +X links, Y oben
def streu(P, F, n, r): T = P[F]; a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1); k = r.choice(len(F), n, p=a/a.sum()); q = r.random((n, 2)); s = np.sqrt(q[:, :1]); return T[k, 0]*(1-s)+T[k, 1]*s*(1-q[:, 1:])+T[k, 2]*s*q[:, 1:]
def lin(c): return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def srgb(x): return np.clip(np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055), 0, 1)
def HAAR(G, l, SZ):      # Haar für die Spielsonne dunkler
    q = SZ/G.N
    for (nm, h, w), t in zip(G.L, G.T):
        if t.art == 'haar': x, y = G.pos[nm]; l[int((y-2)*q):int((y+h+2)*q), int((x-2)*q):int((x+w+2)*q)] *= getattr(G, 'haark', HAIR_K)
def farbe(G, SZ, voll=False):
    z = lambda a: cv2.resize(a, (SZ, SZ), interpolation=cv2.INTER_AREA) if a.shape[0] != SZ else a; C, O, N = [z(q) for q in G.tex]; N = N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    l = lin(np.clip(C[..., :3], 0, 1)); roh = l.copy(); m = C[..., 3]; me = O[..., 2]; Y = l@np.array([.2126, .7152, .0722], 'f4'); k = np.clip((m-.35)/.5, 0, 1); k = k*k*(3-2*k); med = np.median(Y[k > .9]); grau = CLOTH*np.clip(Y/med, .05, 6)**getattr(G, 'tuchk', .62); hell = np.clip((l.min(-1)-.18)/.25, 0, 1)[..., None]; l = l*np.where(me[..., None] > .25, SILVER_K, 1-(1-PALE_K)*hell); HAAR(G, l, SZ); SPIEL(G, l, me, SZ); M = SCHALE(G, l, Y, me, k, roh); O = O if M is None or len(G.schale) < 3 else np.dstack([O[..., 0]*(1-M)+M*O[..., 0]**G.schale[2], O[..., 1:3]]); l = l*(1-k[..., None])+grau[..., None]*k[..., None]
    return srgb(l), k*MASK, O[..., :3], np.stack([N[..., 0], -N[..., 1], N[..., 2]], -1)*.5+.5
def glb(G, RIG, name, netze, SZ, q=93):
    H = np.array([RIG[k][1] for k in G.namen])@C_.T; nb = len(H); g = dict(asset=dict(version='2.0', generator='paket.py'), scene=0, bufferViews=[], accessors=[], meshes=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)]); b = bytearray()
    def view(x, target=None):
        while len(b) % 4: b.append(0)
        g['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(x), **({'target': target} if target else {}))); b.extend(x); return len(g['bufferViews'])-1
    def acc(x, typ, comp, target=None, mm=False, norm=False): a = dict(bufferView=view(x.tobytes(), target), componentType=comp, count=len(x), type=typ); a.update(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if mm else {}); a.update(dict(normalized=True) if norm else {}); g['accessors'].append(a); return len(g['accessors'])-1
    for (P, F, U, W, N), mm in netze:
        J = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, J, 1).astype(float); w /= w.sum(1, keepdims=True); w8 = np.rint(w*255).astype(int); w8[:, 0] += 255-w8.sum(1); J = np.where(w8 > 0, J, 0); z = np.zeros((len(P), 1), 'u1'); N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        at = dict(POSITION=acc((P@C_.T).astype('<f4'), 'VEC3', 5126, 34962, True), NORMAL=acc((N@C_.T).astype('<f4'), 'VEC3', 5126, 34962), TEXCOORD_0=acc(np.clip(U, 0, 1).astype('<f4'), 'VEC2', 5126, 34962), JOINTS_0=acc(np.c_[J.astype('u1'), z], 'VEC4', 5121, 34962), WEIGHTS_0=acc(np.c_[w8.astype('u1'), z], 'VEC4', 5121, 34962, norm=True))
        g['meshes'].append(dict(name=f"LOD{len(g['meshes'])}", extras=dict(fehlerMm=mm, dreiecke=len(F)), primitives=[dict(attributes=at, indices=acc(F.astype('<u4').ravel(), 'SCALAR', 5125, 34963), material=0)]))
    c, k, o, n = farbe(G, SZ); u8 = lambda x: np.rint(np.clip(x, 0, 1)*255).astype('u1')
    def web(a): f = io.BytesIO(); Image.fromarray(a).save(f, 'WEBP', quality=q, exact=True, alpha_quality=100, method=4); return f.getvalue()
    with ThreadPoolExecutor(3) as ex: B = list(ex.map(web, (u8(np.dstack([c, k])), u8(o), u8(n))))
    for x in B: g['images'].append(dict(bufferView=view(x), mimeType='image/webp')); g['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(g['images'])-1))))
    g['materials'] = [dict(name=G.name, doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1)), occlusionTexture=dict(index=1), normalTexture=dict(index=2, scale=getattr(G, 'normal', 1.)))]
    I = np.tile(np.eye(4), (nb, 1, 1)); I[:, :3, 3] = -H; ib = acc(I.transpose(0, 2, 1).reshape(nb, 16).astype('<f4'), 'MAT4', 5126); nm = len(g['meshes'])
    g['nodes'] = [dict(name=f'b{i}', translation=H[i].tolist()) for i in range(nb)]+[dict(name=f'LOD{i}', mesh=i, skin=0) for i in range(nm)]+[dict(name=G.name, children=list(range(nb+nm)))]; g['skins'] = [dict(joints=list(range(nb)), inverseBindMatrices=ib)]; g['scenes'] = [dict(nodes=[nb+nm])]; g['extensionsUsed'] = g['extensionsRequired'] = ['EXT_texture_webp']
    while len(b) % 4: b.append(0)
    g['buffers'] = [dict(byteLength=len(b))]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); open(name, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(b))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(b), 0x4E4942)+b); print(name, len(b)//1000, 'kB')
def SCHALE(G, l, Y, me, tuch, roh):      # helle Muschelplatten fuer die Spielsonne: G.schale = (Helligkeit, Kontrast), sonst brennen sie weiss aus und verlieren ihre Schrammen
    if not hasattr(G, 'schale'): return
    k, g = G.schale[:2]; bunt = 1-roh.min(-1)/np.maximum(roh.max(-1), 1e-4); M = np.clip((Y-.05)/.05, 0, 1)*np.clip((.62-bunt)/.12, 0, 1)*(me < .25)*(tuch < .1); y = np.median(Y[M > .6]); print('Schale', round(float((M > .6).mean()), 3), 'Mitte', round(float(y), 3)); l *= (1-M*(1-k*np.clip((Y/y)**g, .30, 1.3)))[..., None]; return M
def SPIEL(G, l, me, SZ):      # eigene Helligkeit je Teil fuer das Spiellicht: G.spiel(Teil) -> (nicht Metall, Metall)
    fn = getattr(G, 'spiel', None)
    if fn is None: return
    q = SZ/G.N; art = {t.name: t for t in G.T}
    for nm, h, w in G.L:
        k = fn(art[nm]) if nm in art else getattr(G, 'spiel_fremd', {}).get(nm)
        if k is None: continue
        x, y = G.pos[nm]; r = np.s_[int((y-1)*q):int((y+h+1)*q), int((x-1)*q):int((x+w+1)*q)]; l[r] *= np.where(me[r][..., None] > .25, k[1], k[0])
def bauen(G, aus, RIG, name, ziele, voll=.0042):
    t0 = time.time(); V = G.netz(voll); r = np.random.default_rng(1); A = streu(V[0], V[1], 50000, r); L = []; f = .008
    for z in ziele:
        for _ in range(7):
            q = G.netz(f); n = len(q[1])
            if abs(n/z-1) < .04: break
            f *= (n/z)**.62
        L.append(q); print('  Stufe', len(L)-1, n, 'Gitterweite %.4f' % f)
    def fehler(q): p = streu(q[0], q[1], 900000, np.random.default_rng(2)); return max(.4, np.quantile(cKDTree(p).query(A)[0]*1000, .95)-.7)
    with ThreadPoolExecutor(2) as ex: E = list(ex.map(fehler, L))
    mm = []
    for e in E: mm.append(round(max(e, mm[-1]+.3 if mm else 0), 1))
    print('fehlerMm', mm, '%.0f s' % (time.time()-t0)); S = L[-1]; glb(G, RIG, f'{aus}/{name}-roh.glb', list(zip(L+[S], mm+[100])), 2048)
    json.dump(dict(stufen=[[len(q[1]), e] for q, e in zip(L, mm)]), open(f"{aus}/{name}-stufen.json", "w"))
    if os.environ.get('VOLL'): glb(G, RIG, f'{aus}/{name}-voll.glb', [(V, 0)], G.N)
