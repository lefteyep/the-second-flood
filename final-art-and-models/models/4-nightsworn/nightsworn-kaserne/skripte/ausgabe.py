"""Spieldateien: python3 -W ignore ausgabe.py  ->  spiel/bau_nightsworn.json, spiel/lod_nightsworn.json, spiel/nightsworn_c|n|x.webp, stufen.json"""
import json, base64, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import nacht, ruine, ao
from tex import N
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
# bis zu vier Teile je Bau, damit jedes Netz unter 65536 Punkten bleibt
def TEIL(g):
    if g in ('wachs', 'wachslauf', 'flammen', 'stundenkerze', 'stundenringe', 'stundenflamme', 'stundendocht', 'stundenplatte', 'tuch', 'standarten', 'ketten', 'eisen', 'haufen', 'tuerL', 'tuerR', 'fensterlicht', 'wappenplatte', 'giebelkrone', 'glocke', 'glockenjoch', 'portalsilber', 'tuerangeln', 'fenstergitter', 'silberdach', 'silbergrate', 'silbergrund', 'silberdeckel', 'oberwand', 'oberkern', 'obergesims'): return 'Tuch'
    return 'Gang' if g in ('kolonnade', 'saeulen', 'kolonnadengesims', 'standsaerge', 'strebepfeiler', 'pfeilerkappen') or g.startswith('strebebogen') else 'Turm' if g.startswith('turm') or g == 'schutt' else 'Haus'
def teil(st):
    m, _ = ruine.bau() if st == 'R' else nacht.bau(st); d = m.spiel(); a = ao.schatten(d['P'], d['N'], d); g = np.array([TEIL(q['teil']) for q in m.p])[d['Q']]; out = []
    for t in ('Haus', 'Turm', 'Gang', 'Tuch'):
        w = g == t
        if not w.any(): continue
        nr = np.cumsum(w)-1; P = d['P'][w].astype(np.float32); n = len(P); assert 0 < n < 65536, (st, t, n); U = d['U'][w]/N; U[:, 1] = 1-U[:, 1]; I = [nr[i[w[i[:, 0]]]] for i in d['I']]; f = float(np.abs(P).max()); c = np.clip(d['T'][w]*a[w], 0, 1.25)/1.25
        q = dict(g='team-nightsworn', fest=f, p=b64(np.round(P/f*32767).astype(np.int16)), n=b64(np.round(d['N'][w]*127).astype(np.int8)), uv=b64(np.round(np.clip(U, 0, 1)*65535).astype(np.uint16)), ao=b64(np.round(c*255).astype(np.uint8)), i=b64(I[0].astype(np.uint16)))
        out.append((f'NS_{st}_{t}', q, [b64(i.astype(np.uint32)) for i in I[1:]], n))
    P = d['P']; return out, dict(dreiecke=[len(i) for i in d['I']], punkte={t: n for t, _, _, n in out}, groesse=[round(float(x), 2) for x in np.ptp(P, 0)], unten=round(float(P[:, 1].min()), 2), oben=round(float(P[:, 1].max()), 2))
if __name__ == '__main__':
    K = [1, 2, 3, 'R']; T, L, B, S = {}, {}, {}, {}; eins = b64(np.array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], np.float32))
    with ProcessPoolExecutor(3) as p:
        for k, (o, mass) in zip(K, p.map(teil, K)):
            name = 'ruine' if k == 'R' else f'halle{k}'; B[name] = {t: eins for t, _, _, _ in o}; S[name] = mass; print(name, mass)
            for t, q, l, _ in o: T[t] = q; L[t] = l
    json.dump(dict(teile=T, bauten=B), open('spiel/bau_nightsworn.json', 'w'), separators=(',', ':')); json.dump(L, open('spiel/lod_nightsworn.json', 'w'), separators=(',', ':')); json.dump(S, open('stufen.json', 'w'), indent=1)
    for k in 'cnx': Image.open(f'out/atlas_{k}.png').convert('RGB').save(f'spiel/nightsworn_{k}.webp', quality=88, method=4)
