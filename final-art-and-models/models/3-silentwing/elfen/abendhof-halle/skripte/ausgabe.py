"""Spieldateien: python3 -W ignore ausgabe.py  ->  spiel/bau_elfen_kasernen.json, spiel/lod_kasernen.json, spiel/elfa_c|n|x.webp"""
import json, base64, sys, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import halle, ruine, ao
from tex import N
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
def teil(st):
    m, _ = ruine.bau() if st == 'R' else halle.bau(st); d = m.spiel(); P = d['P'].astype(np.float32); a = ao.schatten(d['P'], d['N'], d); U = d['U']/N; U[:, 1] = 1-U[:, 1]; n = len(P); assert n < 65536, n
    f = float(np.abs(P).max()); c = np.clip(d['T']*a, 0, 1.25)/1.25          # Farbe je Punkt: Eckenschatten mal Ton, 1.25 = 255
    q = dict(g='elfa', fest=f, p=b64(np.round(P/f*32767).astype(np.int16)), n=b64(np.round(d['N']*127).astype(np.int8)), uv=b64(np.round(np.clip(U, 0, 1)*65535).astype(np.uint16)), c=b64(np.round(c*255).astype(np.uint8)), i=b64(d['I'][0].astype(np.uint16)))
    mass = dict(dreiecke=[len(i) for i in d['I']], punkte=n, groesse=[round(float(x), 2) for x in np.ptp(P, 0)], unten=round(float(P[:, 1].min()), 2), oben=round(float(P[:, 1].max()), 2)); return q, [b64(i.astype(np.uint32)) for i in d['I'][1:]], mass
if __name__ == '__main__':
    K = [1, 2, 3, 'R']; T, L = {}, {}
    with ProcessPoolExecutor(4) as p:
        for k, (q, l, mass) in zip(K, p.map(teil, K)): T[f'Kaserne{k}'] = q; L[f'Kaserne{k}'] = l; print(k, mass)
    json.dump(T, open('spiel/bau_elfen_kasernen.json', 'w'), separators=(',', ':')); json.dump(L, open('spiel/lod_kasernen.json', 'w'), separators=(',', ':'))
    for k, g in (('c', 88), ('n', 88), ('x', 88)): Image.open(f'out/atlas_{k}.png').convert('RGB').save(f'spiel/elfa_{k}.webp', quality=g, method=4)
