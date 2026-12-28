"""Holt fertige Figuren (GLB aus fig2glb.py, siehe modelle/<volk>/web/LIESMICH.md) in den Vertrag des Spiels (docs/CONTRACT.md).

  PY=/root/fw/.venv/bin/python
  $PY tools/blender/import_figs.py elf                      # alles: Figuren -> game/assets/units, Kasernen -> game/assets/buildings
  $PY tools/blender/import_figs.py undead GraveGuard        # einzelne, Name ohne Vorsilbe
  $PY tools/blender/import_figs.py elf --info               # nur messen (Höhe, Fußtempo, Treffer, Leuchtstellen), schreibt nichts
  Schalter: --src ORDNER (Standard aus VOLK), --out ORDNER, --small (Bilder aus der GLB statt T_*.png), --tex 1024|2048

Was umgerechnet wird: Netz -> LOD0 + LOD1 (34 %), JPEG -> WebP, Teammaske -> Alpha der Farbe, Teamstoff -> neutrales Hellgrau,
Bewegungen -> Vertragsnamen und -längen, Kaserne -> starres Netz mit Knoten fire_/flag_/muzzle_, Endbild von death -> Ruine.
Die Quelle liegt auf einem langsamen Netzlaufwerk und wird zuerst nach /tmp/figs kopiert. Neues Volk: Eintrag in VOLK, Feinheiten in OPT."""
import sys, os, json, struct, io, re, csv, shutil, subprocess
import numpy as np
from types import SimpleNamespace as NS
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../..')); sys.path[:0] = [HERE, os.path.join(HERE, 'buildings')]
MODELLE = '/mnt/project-files/footmen/modelle'
VOLK = {'human': dict(race='Human', dir=f'{MODELLE}/probe-figur/entwurf-2-stahlfedern/genau-nach-blatt/web'), 'elf': dict(race='Elf', dir=f'{MODELLE}/elfen/web'), 'undead': dict(race='Undead', dir=f'{MODELLE}/untote/web')}
# Länge der Bewegungen in Sekunden (Quelle: 1,03 und 0,77 s, für unsere Kamera zu hastig). walk bleibt, daran hängt das Lauftempo.
SEC = dict(idle=2.1, attack=1.0, cast=1.15, ult=1.35, death=1.15)
HIT = .45                                   # Treffer bei 45 % in attack, attack2 und cast (LIESMICH der Quelle)
MAXRATE = 2.3                               # die Quelle hat nur ein Gehen (1,0 s, 1,3-2 m/s), das Spiel läuft 4-5 m/s: Schritte höchstens so viel schneller, darüber gleiten die Füße etwas
# Feinheiten je Figur (Name der Quelldatei): cast, ult = Quellbewegung, height = Höhe für Lebensbalken, muzzle = Schusspunkt (sonst Leuchtstelle im Treffer), sec = eigene Längen,
# scale = Größe der Kaserne, nodes = ihre Knoten (Name, Ort, Drehung in Grad, Größe). Unter dem Volksnamen: ruin = Stufe, deren Einsturz die Ruine liefert (Standard 1: ohne Türme, die auf die Wege fallen)
ELF = dict(farbe=True, lods=(18000, 6000), tex=2048, attack2=True, ready=True, run=True, q=dict(base=86, normal=80, orm=72)); HELD = dict(lods=(26000, 9000), gross=.82)
OPT = {
    # neue Figuren nach Modellblatt: drei Stufen (nah, Spiel, fern und Schatten), kampfbereite Haltung als Ruhe
    'Footman': dict(idle='ready', attack2=True, lods=(30000, 8000), tex=2048, q=dict(base=90, normal=86, orm=80), sec=dict(attack=.95), speed=1.27, maxRate=2.6, metal=2.1, ruhe=.5, glanz=.42),     # gemalte Figur: Quelle hat Metall .45, unser Material dämpft selbst; ruhe = Tuchkontrast, glanz = ab hier werden helle Stellen im Stahl gedämpft
    # Elfen aus der feinsten Stufe der Quelle (fig2glb.py <Name> 0) mit Laufbewegung (lauf.py). gross: die Quelle hat die Heldengröße schon eingerechnet, das Spiel vergrößert Helden noch einmal
    **{n: dict(ELF, **o) for n, o in dict(BarkGuard=dict(height=2.02, lods=(46000, 20000, 8000, 3000), farbe=False, speed=.9, run=3.65), AntlerBow=dict(height=1.90, muzzle=[-.02, 1.58, .85], lods=(46000, 20000, 8000, 3000), farbe=False, speed=.87, run=3.65), BladeRunner=dict(height=1.90, lods=(46000, 20000, 8000, 3000), farbe=False, speed=1.0, run=3.54), ThornWeaver=dict(height=1.89, muzzle=[-.05, 1.59, 1.12], lods=(46000, 20000, 8000, 3000), farbe=False, speed=.80, run=3.54), StagRider=dict(height=3.14, lods=(46000, 20000, 8000, 3000), farbe=False, speed=1.45, run=6.2), RootRam=dict(haut=.6, kupfer=.62, height=2.99, lods=(26000, 9000), run=None),
        Huntress=dict(HELD, height=2.62, muzzle=[-.10, 2.15, 1.10]), Warden=dict(HELD, height=2.83, cast='attack2', ult='cast'), MothSeer=dict(HELD, run=3.32, cast='attack2', ult='cast', height=2.6)).items()},
    'BarracksElf1': dict(scale=.86), 'BarracksElf3': dict(scale=1.08),      # Quelle: 8,4 / 8,8 / 8,5 m, der Ausbau soll aber wachsen
}

# ------------------------------------------------------------------ GLB lesen
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def rotm(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
class Src:
    """eine Quell-GLB: V N UV F J W (glTF-Achsen), H Drehpunkte, clips {name: (fps, S)} mit S = Hautmatrizen (Bilder, Knochen, 3, 4)"""
    def __init__(s, path):
        b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; s.js = js = json.loads(b[20:20 + n]); s.bin = b[28 + n:]; s.name = os.path.basename(path)[:-4]
        p = js['meshes'][0]['primitives'][0]; a = p['attributes']; g = lambda k: s.acc(a[k]); s.V, s.N, s.UV = g('POSITION').astype(float), g('NORMAL').astype(float), g('TEXCOORD_0').astype(float); s.F = s.acc(p['indices']).reshape(-1, 3).astype(int); s.J = g('JOINTS_0').astype(int); s.W = g('WEIGHTS_0').astype(float); s.W /= s.W.sum(1, keepdims=True)
        sk = js['skins'][0]; s.joints = sk['joints']; s.IB = s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); s.H = np.linalg.inv(s.IB)[:, :3, 3]; s.par = {c: i for i, nd in enumerate(js['nodes']) for c in nd.get('children', [])}; s.clips = {x['name']: s.clip(x) for x in js.get('animations', [])}
        s.mat = js['materials'][p.get('material', 0)]
        # Quelle hat leere Flächen und Punkte mit Normale 0: letzteres gibt in der Grafikkarte ungültige Werte (schwarze Punkte mit weißem Hof)
        a = s.V[s.F]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ar = np.linalg.norm(fn, axis=1); s.F = s.F[ar > 1e-9]; fn = fn[ar > 1e-9]; bad = np.linalg.norm(s.N, axis=1) < .5; s.fixed = (int((ar <= 1e-9).sum()), int(bad.sum()))
        if bad.any(): q = np.zeros_like(s.N); [np.add.at(q, s.F[:, k], fn) for k in range(3)]; l = np.linalg.norm(q, axis=1, keepdims=True); one = np.zeros_like(q); one[s.F.ravel()] = np.repeat(fn, 3, 0); q = np.where(l > 1e-12, q, one); s.N[bad] = q[bad]
        s.N /= np.maximum(np.linalg.norm(s.N, axis=1, keepdims=True), 1e-12)
    def acc(s, i):
        d = s.js['accessors'][i]; v = s.js['bufferViews'][d['bufferView']]; assert 'byteStride' not in v or v['byteStride'] == NC[d['type']] * np.dtype(CT[d['componentType']]).itemsize; k = NC[d['type']]
        r = np.frombuffer(s.bin, CT[d['componentType']], d['count'] * k, v.get('byteOffset', 0) + d.get('byteOffset', 0)); r = r.reshape(-1, k) if k > 1 else r; return r / np.iinfo(r.dtype).max if d.get('normalized') else r
    def clip(s, an):
        t = max((s.acc(q['input']) for q in an['samplers']), key=len); n = len(t); ch = {}
        for c in an['channels']: q = an['samplers'][c['sampler']]; o = s.acc(q['output']).astype(float); ti = s.acc(q['input']); ch[c['target']['node'], c['target']['path']] = o if len(o) == n else np.stack([np.interp(t, ti, o[:, k]) for k in range(o.shape[1])], 1)
        W = {}
        def world(i):
            if i in W: return W[i]
            nd = s.js['nodes'][i]; M = np.tile(np.eye(4), (n, 1, 1)); q = ch.get((i, 'rotation'), np.tile(nd.get('rotation', [0, 0, 0, 1.]), (n, 1))); M[:, :3, :3] = rotm(q / np.linalg.norm(q, axis=1, keepdims=True)) * np.asarray(nd.get('scale', [1, 1, 1.])); M[:, :3, 3] = ch.get((i, 'translation'), np.tile(nd.get('translation', [0, 0, 0.]), (n, 1)))
            W[i] = world(s.par[i]) @ M if i in s.par else M; return W[i]
        S = np.stack([world(j) @ s.IB[k] for k, j in enumerate(s.joints)], 1); return float((n - 1) / t[-1]), S[:, :, :3]
    def posed(s, S, normals=False): M = np.einsum('vk,vkij->vij', s.W, S[s.J]); P = np.einsum('vij,vj->vi', M[..., :3], s.V) + M[..., 3]; return (P, np.einsum('vij,vj->vi', M[..., :3], s.N)) if normals else P
    def image(s, tex): im = s.js['images'][s.js['textures'][tex]['source']]; v = s.js['bufferViews'][im['bufferView']]; return Image.open(io.BytesIO(s.bin[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB')
    def maps(s, size, pngs=None):
        """base (sRGB 0..1), mask, normal (glTF), orm, emis. Bevorzugt die großen T_*.png neben der Figur, sonst die JPEG der GLB."""
        rs = lambda im: np.dstack([np.asarray(c.resize((size, size), Image.BOX if c.size[0] >= size else Image.BICUBIC), np.float32) / 255 for c in im.split()])     # Kanäle einzeln: PIL verrechnet sonst das Alpha
        f = [f'{pngs}/T_{s.name}_{k}.png' for k in 'CON'] if pngs else []
        if f and all(map(os.path.exists, f)):
            C, O, N = (rs(Image.open(x).convert('RGBA')) for x in f); N = N[..., :3].copy(); N[..., 1] = 1 - N[..., 1]; base, mask, orm, em = C[..., :3], C[..., 3], O[..., :3], C[..., :3] * O[..., 3:]; s.texsrc = 'PNG'
            q = [np.asarray(Image.fromarray((x * 255).astype(np.uint8)).resize((128, 128), Image.BOX), float) for x in (base, rs(s.image(s.mat['pbrMetallicRoughness']['baseColorTexture']['index'])))]; dif = np.abs(q[0] - q[1]).mean()
            if dif > 6: print(f'  WARNUNG {s.name}: T_*.png passen nicht zur GLB (Abstand {dif:.1f}), nehme die kleinen Bilder der GLB'); return s.maps(size)
        else:
            m = s.mat; pb = m['pbrMetallicRoughness']; T = lambda i: rs(s.image(i)); base, orm, N = T(pb['baseColorTexture']['index']), T(pb['metallicRoughnessTexture']['index']), T(m['normalTexture']['index']); em = T(m['emissiveTexture']['index']) if 'emissiveTexture' in m else 0 * base; k = m.get('extras', {}).get('teamMask'); mask = T(k)[..., 0] if k is not None else 0 * base[..., 0]; s.texsrc = 'JPEG'
        n = N * 2 - 1; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); return NS(base=base, mask=np.clip((mask - .02) / .96, 0, 1), normal=n, orm=orm, em=em)

# ------------------------------------------------------------------ Bilder
LIN = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); SRGB = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def neutral(base, mask, mean=.70, ruhe=1):
    """Teamflächen: entfärbt und auf mittlere Helligkeit 0,7 gehoben, Falten und Muster bleiben. Die Quelle rechnet Grau * Team * 2,6, unser Material Grau * Team * 1,3 bis 1,6."""
    if mask.max() < .5: return base, 1.
    l = LIN(base); g = l @ np.array([.2126, .7152, .0722]); w = mask > .6; lo, hi = .3, 8.
    if ruhe < 1: q = np.median(g[w]); g = q * (np.maximum(g, 1e-4) / q) ** ruhe
    f = lambda k: k * g / (1 + np.maximum(k * g - .55, 0) * .9)                            # helle Muster laufen weich gegen Weiß
    for _ in range(24): k = (lo * hi) ** .5; lo, hi = (k, hi) if SRGB(np.clip(f(k[None] if np.ndim(k) else k), 0, 1))[w].mean() < mean else (lo, k)
    t = np.clip(f(k), 0, 1)[..., None]; m = np.clip(mask, 0, 1)[..., None]; c = .35; return SRGB((l * (1 - m) + t * m * c) / (1 - m + m * c)), float(k)     # c = mittlere Teamfarbe: halb abgeblätterte Farbe bleibt so dunkel wie in der Quelle

# ------------------------------------------------------------------ Netz
def tint(s, T, o):
    """Farben der Elfen für die Spielansicht: helles Kupfer und Laub ruhiger (sonst von der gelben Teamfarbe nicht zu trennen), Gesichter heller, grüner Stoff als Teamstoff (o['stoff'] = Stärke)."""
    b = T.base; hi = b.max(-1); lo = b.min(-1); d = np.maximum(hi - lo, 1e-6); sat = d / np.maximum(hi, 1e-6); r, g, bl = np.moveaxis(b, -1, 0)
    warm = np.clip((r - g) / d, 0, 1) * (r >= g) * (g >= bl); hue = 60 * (1 - warm); st = lambda x, a, c: np.clip((x - a) / (c - a), 0, 1); free = 1 - np.clip(T.mask, 0, 1); glut = 1 - st(T.em.max(-1), .05, .2)
    k = st(hi, .5, .75) * st(sat, .3, .45) * ((r >= g) & (g >= bl) & (hue < 45)) * free * glut
    head = [max((i for i in range(len(s.H)) if abs(s.H[i][0]) < .06), key=lambda i: s.H[i][1])]; w = (s.W * np.isin(s.J, head)).sum(1)[s.F].min(1) > .5; n = b.shape[0]; im = Image.new('L', (n, n)); dr = ImageDraw.Draw(im)
    for t in s.UV[s.F[w]] * n: dr.polygon([tuple(x) for x in t], fill=255)
    skin = np.asarray(im.filter(ImageFilter.MaxFilter(3)), float) / 255 * st(hi, .3, .42) * (1 - st(hi, .8, .9)) * st(sat, .16, .24) * (1 - st(sat, .5, .6)) * ((r >= g) & (g >= bl) & (hue < 38)) * free * (T.orm[..., 2] < .3)
    k = (k * (1 - skin))[..., None]; m = b.mean(-1, keepdims=True); b = b * (1 - k) + (m + (b - m) * .82) * o.get('kupfer', .74) * k; b = b * (1 + (o.get('haut', 1.32) - 1) * skin[..., None])
    if o.get('stoff'):
        gr = ((g > r * o.get('oliv', .97)) & (g >= bl)) * st(sat, .1, .2) * free * (T.orm[..., 2] < .3); gr = np.asarray(Image.fromarray((gr * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)), float) / 255; T.mask = np.maximum(T.mask, gr * o['stoff'])
    T.base = np.clip(b, 0, 1); print(f'  {s.name}: Kupfer {k.mean():.3f}, Haut {skin.mean():.4f}, Teamstoff {T.mask.mean():.3f}, Kopf b{head[0]} auf {s.H[head[0]][1]:.2f} m')
def split(V, F, UV, N): return NS(V=V, F=F, UV=UV[F] if len(UV) != len(F) else UV), N[F] if N.ndim == 2 else N
FEHLER = []
def reduce(V, F, UV, N, tris):
    """Reduktion mit meshoptimizer. Behält Quellpunkte (Normalen, UV, Gewichte bleiben exakt, j = Nummer in der Quelle). 'Permissive' darf Bildnähte öffnen; 'Prune' löschte dem Dornenwirker den Kopf.
    Der Decimate von Blender nahm stattdessen Umhang, Hals und Speerblatt weg und behielt die Fetzen."""
    uv = UV if len(UV) == len(V) else None; assert uv is not None, 'UV je Punkt erwartet'
    js = """import { MeshoptSimplifier as S } from 'meshoptimizer'; import fs from 'node:fs'; await S.ready; const [n, m, t] = process.argv.slice(1).map(Number), b = fs.readFileSync(0), c = b.buffer.slice(b.byteOffset, b.byteOffset + b.length);
const P = new Float32Array(c, 0, n * 3), A = new Float32Array(c, n * 12, n * 5), I = new Uint32Array(c, n * 32, m * 3), run = f => S.simplifyWithAttributes(I, P, 3, A, 5, [.25, .25, .25, .5, .5], null, t * 3, 1, f);
const [r, fe] = run(['Permissive']); process.stderr.write(String(fe * S.getScale(P, 3) * 1000)); fs.writeSync(1, Buffer.from(r.buffer, r.byteOffset, r.byteLength));"""
    raw = np.asarray(V, '<f4').tobytes() + np.c_[N, uv].astype('<f4').tobytes() + np.asarray(F, '<u4').tobytes()
    R = np.frombuffer(subprocess.run(['node', '--input-type=module', '-e', js, str(len(V)), str(len(F)), str(int(tris))], input=raw, stdout=subprocess.PIPE, stderr=(tf := __import__('tempfile').TemporaryFile()), check=True, cwd=ROOT).stdout, '<u4').reshape(-1, 3).astype(int)
    tf.seek(0); FEHLER.append(round(float(tf.read()), 3)); j, G = np.unique(R, return_inverse=True); G = G.reshape(-1, 3); return NS(V=V[j], F=G, UV=uv[R]), N[R], j
def webgl_json(path, fn):
    "Kopf einer fertigen GLB ändern"
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; js = json.loads(b[20:20 + n]); fn(js); j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + len(r)) + struct.pack('<II', len(j), 0x4E4F534A) + j + r)

# ------------------------------------------------------------------ messen
def tempo(s, clip):
    "Tempo des Laufs: am Boden gleitet der tiefste Fuß gleichmäßig nach hinten"
    fps, S = s.clips[clip]; P = np.stack([s.posed(x) for x in S]); v = -np.gradient(P[..., 2], axis=0) * fps; y = P[..., 1]; r = []
    for f in range(1, len(P) - 1):
        k = (y[f] < y[f].min() + .03) & (y[f] < np.median(y.min(1)) + .04)          # Bild für Bild: ein einzelner Zipfel tiefer als die Füße darf nicht stören
        if k.sum() > 5: r.append(np.median(v[f][k]))
    return float(np.median(r)) if r else 0.
def groundspeed(s):
    "Tempo der Füße am Boden in walk (m/s): Mittel über die jeweils tiefsten Punkte, die nach hinten gleiten"
    fps, S = s.clips['walk']; P = np.stack([s.posed(x) for x in S]); v = np.gradient(P[..., 2], axis=0) * fps; y = P[..., 1]; r = []
    for f in range(1, len(P) - 1): k = y[f] < y[f].min() + .03; r.append(-np.median(v[f][k]))
    return float(np.median(r)), y.min(1)
def measure(s):
    P = s.posed(s.clips['idle'][1][0]); r = dict(idle_box=[P.min(0).round(2).tolist(), P.max(0).round(2).tolist()], hoehe_kopf=None)
    if 'walk' in s.clips and not s.name.startswith('Barracks'): r['fuss_mps'], y = groundspeed(s); r['walk_boden'] = [round(float(y.min()), 3), round(float(y.max()), 3)]
    if 'attack' in s.clips:
        for c in ('attack', 'attack2', 'cast'):
            fps, S = s.clips[c]; Q = np.stack([s.posed(x) for x in S]); v = np.linalg.norm(np.diff(Q, axis=0), axis=2).max(1); r[c] = f'schnellstes Bild {np.argmax(v) + .5:.1f}/{len(S) - 1} = {(np.argmax(v) + .5) / (len(S) - 1):.2f}'
            k = int(round(HIT * (len(S) - 1))); i = np.argmax(Q[k][:, 2]); r[c + '_vorn'] = Q[k][i].round(2).tolist()
    return r
def glow(s, em, P, gap=.5):
    "Leuchtstellen: Flächen mit Glut zu Haufen gefasst -> [(Mitte, Fläche)]"
    from scipy.cluster.hierarchy import fclusterdata; n = em.shape[0]; uv = s.UV[s.F].mean(1); px = np.clip((uv * n).astype(int), 0, n - 1); e = em[px[:, 1], px[:, 0]].max(1) > .35; k = np.flatnonzero(e)
    if len(k) < 2: return []
    a = P[s.F[k]]; c = a.mean(1); ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) / 2; q = fclusterdata(c, gap, 'distance'); return sorted([(np.average(c[q == i], 0, ar[q == i] + 1e-9).round(2).tolist(), round(float(ar[q == i].sum()), 3)) for i in np.unique(q)], key=lambda x: -x[1])

# ------------------------------------------------------------------ Figur
Z = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)            # glTF -> Achsen des Baukastens (z oben)
def unit(s, name, hero, speed, out, tex, pngs, rng=0):
    from kit import glb; from kit.anim import Clip
    o = OPT.get(s.name, {}); g = o.get('gross', 1)
    if g != 1: s.V = s.V * g; s.H = s.H * g; s.clips = {k: (f, np.concatenate([S[..., :3], S[..., 3:] * g], -1)) for k, (f, S) in s.clips.items()}; speed *= g; o = {**o, **{k: (np.array(o[k]) * g).tolist() for k in ('muzzle', 'height') if k in o}}
    big = len(s.F); nb = len(s.H); T = s.maps(tex, pngs); 'farbe' in o and tint(s, T, o); base, k = neutral(T.base, T.mask, ruhe=o.get('ruhe', 1)); up = np.flipud; T.orm[..., 2] = np.clip(T.orm[..., 2] * o.get('metal', 1), 0, 1)
    if 'glanz' in o: e = o['glanz']; w = T.orm[..., 2:3] * (T.mask[..., None] < .3); base = base + (np.where(base > e, e + (base - e) * .4, base) - base) * w
    rig = NS(names=[f'b{i}' for i in range(nb)], parent={f'b{i}': None for i in range(nb)}, pos={f'b{i}': Z(h) for i, h in enumerate(s.H)}); clips = {}
    want = dict(idle=o.get('idle', 'idle'), walk='walk', attack='attack', death='death', **{k: k for k in ('attack2', 'ready', 'run') if o.get(k)}, **(dict(cast=o.get('cast', 'cast'), ult=o.get('ult', 'attack2')) if hero else {}))
    for c, q in want.items():
        if q not in s.clips: print('  fehlt:', q); continue
        fps, S = s.clips[q]; sec = {**SEC, **o.get('sec', {})}.get('attack' if c == 'attack2' else c); fps = (len(S) - 1) / sec if sec else fps; R = S[..., :3]; assert abs(np.einsum('fbij,fbkj->fbik', R, R) - np.eye(3)).max() < .02, 'Knochen mit Größenänderung'
        from scipy.spatial.transform import Rotation; Q = Rotation.from_matrix(R.reshape(-1, 3, 3)).as_quat().reshape(*R.shape[:2], 4); Q = np.stack([Q[..., 0], -Q[..., 2], Q[..., 1], Q[..., 3]], -1); P = np.einsum('fbij,bj->fbi', R, s.H) + S[..., 3]; D = Z(P - s.H)
        clips[c] = Clip(Q, {f'b{i}': D[:, i] for i in range(nb) if np.abs(D[:, i]).max() > 1e-4}, fps, speed if c == 'walk' else 0.)
    FEHLER.clear(); V = Z(s.V); uv = np.c_[s.UV[:, 0], 1 - s.UV[:, 1]]; lo, CN = split(V, s.F, uv, Z(s.N)); m1, CN1, j = reduce(V, s.F, uv, Z(s.N), o.get('lods', (int(big * .34),))[0]); m2 = reduce(V, s.F, uv, Z(s.N), o['lods'][1]) if 'lods' in o else None; mehr = [(a, b, s.J[k], s.W[k]) for a, b, k in (reduce(V, s.F, uv, Z(s.N), t) for t in o.get('lods', ())[2:])]; fehler = [0.]+FEHLER if mehr else None
    if fehler: fehler[-1] = max(100., fehler[-1]); print('  Abweichung mm', fehler)      # letzte Stufe nur für Schatten
    idle = s.posed(s.clips['idle'][1][0]); h = o.get('height') or float(np.percentile(idle[:, 1], 99.7)); hp = np.array([[0, 0, h]] * 3)
    mz = o.get('muzzle')
    if mz is None: q = s.clips['attack'][1]; g = [p for p, _ in glow(s, T.em, s.posed(q[int(round(HIT * (len(q) - 1)))]), .25) if p[2] > .3] if rng > 4 else []; mz = g[0] if g else [0, h * .72, .5]
    c = NS(name=name, rig=rig, lift=np.zeros(3), lo=lo, CN=CN, WJ=s.J, WW=s.W, lod1=(m1, CN1, s.J[j], s.W[j]), lod2=(m2[0], m2[1], s.J[m2[2]], s.W[m2[2]]) if m2 else None, mehr=mehr, fehler=fehler, tex=tex, img=dict(base=up(np.dstack([base, T.mask])), normal=up(T.normal), orm=up(T.orm), emis=up(np.asarray(Image.fromarray((T.em * 255).astype(np.uint8)).resize((tex // 2,) * 2, Image.BOX), np.float32) / 255) if T.em.max() > .1 else None), clips=clips, parts=[NS(held=False, lo=NS(V=hp))], meta=dict(hitFrac=HIT, muzzle=Z(np.array(mz, float)), maxRate=o.get('maxRate', MAXRATE)), webp_q=o.get('q', dict(base=70, normal=54, orm=50) if tex <= 1024 else {}))
    p = f'{out}/{name}.glb'; n = glb.write(c, p); double(p, s)
    if 'run' in clips: j = p[:-3] + 'json'; q = json.load(open(j)); q['speed'] = dict(walk=round(speed, 3), run=o['run'] if type(o['run']) is float else round(tempo(s, 'run'), 3)); json.dump(q, open(j, 'w'), indent=1)
    print(f'{name}: {n // 1024} KB, Dreiecke {c.meta["tris"]}, Punkte {c.meta["verts"]}, Höhe {h:.2f}, Grau x{k:.2f}, repariert {s.fixed}, Schuss {np.round(mz, 2).tolist()}, Bilder {s.texsrc} {tex} {({a: b // 1024 for a, b in c.sizes.items()})} KB', flush=True)
def double(p, s):
    if s.mat.get('doubleSided'): webgl_json(p, lambda js: js['materials'][0].update(doubleSided=True))

# ------------------------------------------------------------------ Kaserne
def building(s, name, out, tex, pngs, ruin=False):
    import bake; o = OPT.get(s.name, {}); T = s.maps(tex, pngs); base, k = neutral(T.base, T.mask, .74); up = np.flipud; P, N = s.posed(s.clips['death'][1][-1] if ruin else s.clips['idle'][1][0], True); P = P * (1 if ruin else o.get('scale', 1)); F, UV = s.F, s.UV; nodes = list(o.get('ruin_nodes' if ruin else 'nodes', []))
    if ruin:                                                            # Endbild des Einsturzes: zusammengesackt, verrußt, unter der Erde weggeschnitten, vereinfacht
        P = P * [1.06, .72, 1.06]; x = np.linspace(0, 23, tex); soot = .5 + .16 * np.sin(x + 2 * np.sin(x * .7))[:, None] * np.cos(1.3 * x + np.sin(x * .9))[None]; base = base * soot[..., None]; T.mask = T.mask * .75; T.em = T.em * .3
        F = F[(P[F][:, :, 1] > -.05).any(1)]; m, CN, _ = reduce(P, F, np.c_[UV[:, 0], 1 - UV[:, 1]], N, o.get('ruin_tris', 7000)); q = NS(V=m.V[m.F].reshape(-1, 3), N=CN.reshape(-1, 3), UV=m.UV.reshape(-1, 2), F=np.arange(len(m.F) * 3).reshape(-1, 3)); key = np.c_[np.round(q.V / 1e-4), np.round(q.N * 60), np.round(q.UV * 8192)].astype(np.int64); _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); ch = NS(V=q.V[i], N=q.N[i], UV=q.UV[i], F=inv.reshape(-1, 3))
    else: ch = NS(V=P, N=N, UV=np.c_[UV[:, 0], 1 - UV[:, 1]], F=F)
    if not nodes:                                                       # ohne Tabelle: Wimpel auf den höchsten Spitzen, kleine Flammen an den größten Leuchtstellen, Schuss von der höchsten
        g = glow(s, T.em, P); t1 = P[P[:, 1].argmax()]; Q = P[(np.hypot(*(P - t1)[:, [0, 2]].T) > 3) & (P[:, 1] > t1[1] * .8)]; tips = [t1] + ([Q[Q[:, 1].argmax()]] if len(Q) else []); nodes = [(f'flag_pennant_{i}', [float(p[0]), float(p[1]) + .25, float(p[2])], 0, .8) for i, p in enumerate(tips) if not ruin] + [(f'fire_{i}', p, 0, .35) for i, (p, a) in enumerate(g[:4])] + ([] if ruin else [('muzzle_0', max((p for p, _ in g), key=lambda p: p[1], default=[0, float(P[:, 1].max()) * .8, 0]), 0, 1)])
    p = f'{out}/{name}.glb'; bake.write_glb(p, name, [(0, ch)], nodes, dict(base=up(np.dstack([base, T.mask])), nrm=up(T.normal * .5 + .5), orm=up(T.orm), em=up(T.em)), tex); subprocess.run(['node', f'{HERE}/kit/pack.mjs', p], check=True); double(p, s); print(f'{name}: Kasten {ch.V.min(0).round(1)} bis {ch.V.max(0).round(1)}, Grau x{k:.2f}, repariert {s.fixed}, Knoten {[n[0] for n in nodes]}', flush=True)

# ------------------------------------------------------------------ Ablauf
def fetch(volk, src, names):
    if not os.path.isdir(src): sys.exit(f'Quelle fehlt noch: {src}')
    d = f'/tmp/figs/{volk}'; os.makedirs(d + '/tex', exist_ok=True); have = sorted(f[:-4] for f in os.listdir(src) if f.endswith('.glb')); pick = [n for n in have if not names or n in names]
    for n in pick:
        for a, b in [(f'{src}/{n}.glb', f'{d}/{n}.glb'), (f'{src}/../{n}/{n}.txt', f'{d}/{n}.txt')] + [(f'{src}/../{n}/T_{n}_{k}.png', f'{d}/tex/T_{n}_{k}.png') for k in 'CON']:
            if os.path.exists(a) and not (os.path.exists(b) and os.path.getsize(a) == os.path.getsize(b) and os.path.getmtime(a) <= os.path.getmtime(b)): shutil.copyfile(a, b)
    return d, pick
def main():
    a = sys.argv[1:]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d; volk = a[0]; val = {opt(k) for k in ('--src', '--out', '--tex')}; names = [x for x in a[1:] if not x.startswith('--') and x not in val]; race = VOLK[volk]['race']; d, pick = fetch(volk, opt('--src', VOLK[volk]['dir']), names); miss = set(names) - set(pick)
    if miss: print('nicht in der Quelle:', miss)
    table = {}
    for f, hero in (('units', False), ('heroes', True)):
        for r in csv.DictReader(open(f'{ROOT}/game/data/{f}.csv', encoding='utf-8')):
            if r['Race'] == race: table[r['Name'].split('_', 1)[1]] = (r['Name'], hero, float(r['Range']))
    pngs = None if '--small' in a else d + '/tex'; done = 0
    for n in pick:
        s = Src(f'{d}/{n}.glb'); b = re.fullmatch(r'Barracks[A-Za-z]*(\d)', n)
        if '--info' in a:
            print(n, json.dumps(measure(s), ensure_ascii=False))
            if b: T = s.maps(1024); [print('   Glut', *g) for g in glow(s, T.em, s.posed(s.clips['idle'][1][0]))[:14]]; [print(f'   Knochen b{i}', h.round(2)) for i, h in enumerate(s.H)]
            continue
        if b:
            out = opt('--out', f'{ROOT}/game/assets/buildings'); building(s, f'{race}_{b[1]}', out, int(opt('--tex', 2048)), pngs); done += 1
            if b[1] == OPT.get(race, {}).get('ruin', '1'): building(s, f'{race}_ruin', out, 1024, pngs, True)
        elif n in table: name, hero, rng = table[n]; t = f'{d}/{n}.txt'; speed = OPT.get(n, {}).get('speed') or float(open(t).read().split(',')[1]); unit(s, name, hero, speed, opt('--out', f'{ROOT}/game/assets/units'), int(opt('--tex', OPT.get(n, {}).get('tex', 2048 if hero else 1024))), pngs, rng)
        else: print(n, 'steht nicht in units.csv oder heroes.csv, übersprungen')
    if done and not opt('--out'): import flags; flags.build(race, **flags.RACES[race]) if race in flags.RACES else print(f'Kein Wappen für {race} in flags.py: die Fahnen eines anderen Volks springen ein'); flags.index()
if __name__ == '__main__': main()
