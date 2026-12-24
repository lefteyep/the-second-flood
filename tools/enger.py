"""Fertigen Build enger packen, damit er auf die Spielseite passt (höchstens 512 Dateien und 268 MB je Fassung).
Aufruf: python3 -I tools/enger.py BUILD NEUER_LEERER_ORDNER
Lässt weg, was auf der Seite niemand erreicht (Töne und Zeichen der abgeschalteten Völker, Heimatkarten hinter ?karte), und speichert die gemalten Flächen als WebP dichter.
Größe, Punktzahl und Alpha der Bilder bleiben, auf der Grafikkarte ändert sich nichts. Ein Bild wird nur ersetzt, wenn das mindestens 8 % spart."""
import sys, os, re, io, gzip, json, struct
from multiprocessing import Pool
from PIL import Image
Q, Z = map(os.path.abspath, sys.argv[1:3])
NEU = r'HE_(AnchorBearer|AxeChief|HammerWolf|Harpooner|Outrider|SkullHyena|Anchor|Hekka|Iva|Nara|Rauk|Tarek|Haldor|Batur|Varga)|(?i:bronzehorn|dunefang|tideshell)'
ALLE = bool(os.environ.get('FW_ALLE'))      # Bau mit allen sieben Völkern (danach teilt tools/lager.mjs ihn auf): nur die Heimatkarten bleiben weg
WEG = re.compile(r'^assets/(arena/form/|amboss/|ui/karte-(hafen|hirsch|ochse)\.|units/OR_Warrior_alt\.)' if ALLE else r'^assets/(audio/.*(' + NEU + r')|ui/(icons|art)/.*(' + NEU + r')|arena/(duenefang|tideshell)_|arena/form/|amboss/|ui/karte-(hafen|hirsch|ochse)\.|units/OR_Warrior_alt\.)')
def guete(pfad, art):                      # Helden zuletzt: ihre Farbe (Gesicht, Hände) bleibt am dichtesten am Vorbild
    held = '/HE_' in pfad
    if 'units/' in pfad: return {'farbe': 89 if held else 81, 'normal': 83 if held else 76, 'orm': 78 if held else 72}[art]
    return {'farbe': 81, 'normal': 76, 'orm': 74}[art]
def bild(d, q):
    im = Image.open(io.BytesIO(d))
    if im.format not in ('WEBP', 'JPEG', 'PNG') or getattr(im, 'n_frames', 1) > 1: return d, im.format
    im.load(); t = io.BytesIO(); im.save(t, 'WEBP', quality=q, method=6, exact=True, alpha_quality=95)
    return (t.getvalue(), 'WEBP') if t.tell() < len(d) * .92 else (d, im.format)
def figur(p, r):
    b = gzip.decompress(r) if r[:2] == b'\x1f\x8b' else r; n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n
    if not j.get('images'): return r
    art = {}; T = j['textures']; quelle = lambda t: T[t['index']].get('extensions', {}).get('EXT_texture_webp', {}).get('source', T[t['index']].get('source'))
    for m in j['materials']:
        pb = m.get('pbrMetallicRoughness', {})
        for t, a in ((m.get('occlusionTexture'), 'orm'), (pb.get('metallicRoughnessTexture'), 'orm'), (m.get('normalTexture'), 'normal'), (m.get('emissiveTexture'), 'farbe'), (pb.get('baseColorTexture'), 'farbe')):
            if t: art[quelle(t)] = a
    neu = {}
    for i, im in enumerate(j['images']):
        v = j['bufferViews'][im['bufferView']]; d = b[o + v.get('byteOffset', 0):][:v['byteLength']]; e, f = bild(d, guete(p, art.get(i, 'farbe'))); neu[im['bufferView']] = e; im['mimeType'] = 'image/' + f.lower()
    aus = bytearray()
    for i, v in enumerate(j['bufferViews']):  # gepackte Netze führen ihren Ort in EXT_meshopt_compression, nicht in der Ansicht selbst
        w = v.get('extensions', {}).get('EXT_meshopt_compression') or v; assert w['buffer'] == 0; d = neu.get(i) or b[o + w.get('byteOffset', 0):][:w['byteLength']]
        w['byteOffset'] = len(aus); w['byteLength'] = len(d); aus += d; aus += b'\0' * (-len(aus) % 4)
    j['buffers'][0]['byteLength'] = len(aus); js = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * (-len(js) % 4)
    g = struct.pack('<IIIII', 0x46546c67, 2, 28 + len(js) + len(aus), len(js), 0x4e4f534a) + js + struct.pack('<II', len(aus), 0x4e4942) + bytes(aus)
    return gzip.compress(g, 9, mtime=0)
def eine(a):
    r = open(Q + '/' + a, 'rb').read(); e = r
    if re.match(r'assets/units/.*\.glb$', a): e = figur(a, r)
    elif re.match(r'assets/arena/(erde_d|fels_d|kante_n|schiefer_n|land_\w+_n|\w+_k)\.webp$', a): e = r   # Bodenkörnung und Relief: drei eigene Werte je Punkt statt einer Farbe, dichter gepackt verschiebt sich der Ton des Bodens
    elif a in ('assets/arena/disc_c.webp', 'assets/arena/disc_n.webp'): e = r   # der Platz in der Mitte liegt ganz nah an der Kamera: verkleinert wirkte er am PC verschmiert
    elif re.match(r'assets/(arena|fx)/.*\.webp$', a): e = bild(r, guete(a, 'normal' if re.search(r'_n\.', a) else 'farbe' if re.search(r'_c\.|laub|kupfer|schnitt|/fx/', a) else 'orm'))[0]
    os.makedirs(os.path.dirname(Z + '/' + a), exist_ok=True); open(Z + '/' + a, 'wb').write(e); return a, len(r), len(e)
if __name__ == '__main__':
    if os.path.exists(Z) and os.listdir(Z): sys.exit('Zielordner ist nicht leer')
    alle = [os.path.relpath(os.path.join(r, f), Q) for r, _, fs in os.walk(Q) for f in fs]; bleibt = sorted(a for a in alle if not WEG.match(a))
    # Einzeltöne der abgeschalteten Völker aus dem gemeinsamen Paket nehmen
    with Pool(4) as P: L = P.map(eine, bleibt, chunksize=1)
    M = Z + '/assets/audio/manifest.json'; m = json.load(open(M)); S = open(Z + '/assets/audio/sfx.bin', 'rb').read(); aus = bytearray()
    for k, v in list(m['pack'].items()):
        if len(v) > 2:
            if WEG.match('assets/audio/' + v[2]): del m['pack'][k]
        elif re.search(NEU, k) and not ALLE: del m['pack'][k]
        else: m['pack'][k] = [len(aus), v[1]]; aus += S[v[0]:v[0] + v[1]]
    open(Z + '/assets/audio/sfx.bin', 'wb').write(aus); json.dump(m, open(M, 'w'), separators=(',', ':'))
    n = sum(os.path.getsize(Z + '/' + a) for a in bleibt); print(len(bleibt), 'Dateien', n, 'Bytes;', len(alle) - len(bleibt), 'weggelassen')
    for k in ('assets/units/voll', 'assets/units/', 'assets/arena/', 'assets/fx/', 'assets/audio/'): print(k, *(round(sum(x[i] for x in L if x[0].startswith(k)) / 1e6, 1) for i in (1, 2)))
    if len(bleibt) > 512 or n > 268435456: print('PASST NICHT')
