"Fußsoldat (Stand 0.6): der Fächer aus fünf Federn las sich als Hand. Schild bekommt den geschlossenen Flügel, der Rock bleibt schlicht. python fusssoldat-wappen.py <glb> <wappen.png>"
import sys, json, struct, io, numpy as np
from PIL import Image, ImageDraw, ImageFilter
P, W = sys.argv[1:3]; d = open(P, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]
i = next(k for k, x in enumerate(j['images']) if x['name'] == 'base'); v = j['images'][i]['bufferView']; bv = j['bufferViews']
ort = lambda k: bv[k].get('extensions', {}).get('EXT_meshopt_compression') or bv[k].get('extensions', {}).get('KHR_meshopt_compression') or bv[k]   # gepackte Netze führen ihre Stelle in der Erweiterung
teil = lambda k: b[ort(k).get('byteOffset', 0):ort(k).get('byteOffset', 0) + ort(k)['byteLength']]
im = np.asarray(Image.open(io.BytesIO(teil(v)))).astype(np.float32).copy(); s = im.shape[0] / 2048
felder = [(105, 1790, 365, 1950), (640, 995, 805, 1085), (245, 1125, 315, 1265), (925, 1835, 985, 1980)]
gold = None; innen = Image.new('L', im.shape[1::-1])   # Schildfläche innerhalb der Kante, damit der goldene Rand bleibt
ImageDraw.Draw(innen).polygon([(int(x / 1.857 * s), int((1740 + y / 1.857) * s)) for x, y in [(140, 162), (480, 103), (640, 98), (790, 108), (850, 118), (760, 220), (640, 285), (520, 318), (340, 360), (190, 400), (97, 298)]], fill=255); innen = np.asarray(innen) > 0
for nr, (x0, y0, x1, y1) in enumerate(felder):
    x0, y0, x1, y1 = [int(q * s) for q in (x0, y0, x1, y1)]; a = im[y0:y1, x0:x1]; m = (a[..., 0] - a[..., 2]) > 14
    if nr == 0: m &= innen[y0:y1, x0:x1]
    if gold is None: gold = np.median(a[m], 0); print('gold', gold)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    if nr == 0: m &= innen[y0:y1, x0:x1]
    f = a.copy(); f[m] = np.median(a[~m & (innen[y0:y1, x0:x1] if nr == 0 else True)], 0)
    for _ in range(600): g = (np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 4; f[m] = g[m]
    f[m] += np.random.default_rng(3).normal(0, 1.6, (int(m.sum()), 1)); im[y0:y1, x0:x1] = f
# Flügel auf den Schild: seine Spitze zeigt im Bogen nach rechts, oben ist links
w = Image.open(W).convert('RGBA').getchannel('A'); w = w.crop(w.getbbox()); h = int(185 * s); w = w.resize((max(1, int(w.width * h / w.height)), h), Image.LANCZOS)
w = w.rotate(98, expand=True, resample=Image.BICUBIC); k = np.asarray(w).astype(np.float32)[..., None] / 255 * .95; cx, cy = int(228 * s), int(1868 * s); y, x = cy - k.shape[0] // 2, cx - k.shape[1] // 2
q = im[y:y + k.shape[0], x:x + k.shape[1]]; l = q[..., :3].mean(2, keepdims=True); q[:] = q * (1 - k) + gold * (1 + (l - l.mean()) / 90) * k
o = io.BytesIO(); Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(o, 'WEBP', quality=84, method=6, exact=True)
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGB').save('/tmp/ft/neu.png')
aus = bytearray()
for k_, x in enumerate(bv): t = o.getvalue() if k_ == v else teil(k_); y_ = ort(k_); assert y_.get('buffer', 0) == 0; y_['byteOffset'] = len(aus); y_['byteLength'] = len(t); aus += t + b'\0' * (-len(t) % 4)
j['buffers'][0]['byteLength'] = len(aus); J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4)
open(P, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(aus)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(aus), 0x004E4942) + bytes(aus))
