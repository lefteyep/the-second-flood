"""python3 tools/farbe-nach.py <figur.glb> metall|tuch|tuchgrau|metallrau <faktor> [--pruefen]
Dunkelt im Farbbild einer fertigen Figur nur das Metall oder nur das Tuch in Teamfarbe ab. tuchgrau nimmt dem Tuch dazu den Beigeton und füllt die Maske, sonst wird aus Grün ein blasses Gelbgrün. metallrau <Rauheit 0 bis 1> macht das Metall mindestens so rau, gegen weiß glänzende Flächen. Das neue Bild muss in den alten Platz passen, damit kein Netz verrutscht."""
import io, json, struct, sys
import numpy as np
from PIL import Image
f, was, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
b = bytearray(open(f, 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); o = 28 + n
def bild(name):
    v = j['bufferViews'][next(i for i in j['images'] if i['name'] == name)['bufferView']]; a = o + v.get('byteOffset', 0); return a, v['byteLength'], Image.open(io.BytesIO(bytes(b[a:a + v['byteLength']])))
a, l, base = bild('base'); A = np.array(base.convert('RGBA')).astype(np.float32)
if was == 'metall': m = np.array(bild('orm')[2].convert('RGB').resize(base.size))[..., 2] / 255.
else: m = A[..., 3] / 255.
hell = A[..., :3].mean(-1); print(f, base.mode, base.size, 'Anteil', round(float((m > .5).mean()), 3), 'Helligkeit', [round(float(x)) for x in np.percentile(hell[m > .5], [5, 50, 95])] if (m > .5).any() else '-')
if '--pruefen' in sys.argv: sys.exit()
if was == 'tuchgrau':
    m = np.clip(m / .85, 0, 1); t = np.clip((m - .3) / .4, 0, 1)[..., None]; A[..., :3] = A[..., :3] * (1 - t) + hell[..., None] * t; A[..., 3] = m * 255
if was != 'metallrau': A[..., :3] *= (1 - m * (1 - k))[..., None]
if was == 'metallrau':
    a, l, base = bild('orm'); A = np.array(base.convert('RGBA')).astype(np.float32); m = A[..., 2] / 255.; A[..., 1] = np.maximum(A[..., 1], A[..., 1] * (1 - m) + (k * 255 + (A[..., 1] - 150) * .3) * m)
for q in range(96, 60, -2):
    s = io.BytesIO(); Image.fromarray(A.round().clip(0, 255).astype(np.uint8), 'RGBA').convert(base.mode).save(s, 'WEBP', quality=q, method=5, exact=True, alpha_quality=100); s = s.getvalue()
    if len(s) <= l: break
else: sys.exit('passt nicht in den alten Platz')
# RIFF-Länge bleibt die des neuen Bilds, der Rest wird mit Nullen gefüllt
b[a:a + l] = s + b'\0' * (l - len(s)); open(f, 'wb').write(b); print('geschrieben, Güte', q, len(s), 'von', l)
