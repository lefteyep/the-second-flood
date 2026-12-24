"""Schreibt game/assets/audio/manifest.json neu: vorhandene Schleifen bleiben, Dateien werden nach Namen gesammelt."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1] if len(sys.argv) > 1 else H + '/../../game/assets/audio/'; m = json.load(open(A + 'manifest.json')); old = m['sfx']; S = {}
num = lambda f: [int(q) if q.isdigit() else q for q in re.split(r'(\d+)', f)]
for d in ('sfx', 'voice'):
    for f in sorted(os.listdir(A + d), key=num):
        k = re.sub(r'(_\d+)?\.mp3$', '', f) if d == 'voice' or not any(d + '/' + f == q for v in old.values() for q in v['f']) else next(n for n, v in old.items() if d + '/' + f in v['f'])
        S.setdefault(k, {'f': []})['f'].append(d + '/' + f)
        if k in old and 'loop' in old[k]: S[k]['loop'] = old[k]['loop']
NEU = {'loop_ochse': [.2, 20.2], 'loop_hoehe': [.2, 16.2], 'loop_schwinge': [.2, 10.2], 'loop_dune': [.2, 16.2], 'loop_sand': [.2, 8.2], 'loop_magma': [.2, 12.2], 'loop_wach': [.2, 14.2], 'loop_nacht': [.2, 16.2], 'loop_mond': [.2, 12.2], 'loop_strom': [.2, 8.2], 'loop_sterneisen': [.2, 8.2], 'loop_ecke_dunefang': [.2, 18.2], 'loop_ecke_bronzehorn': [.2, 18.2], 'loop_ecke_tideshell': [.2, 18.2]}
for k, l in NEU.items():
    if k in S: S[k]['loop'] = l
M = {k: v for k, v in m['music'].items() if os.path.exists(A + v['f'])}; Q = json.load(open(H + '/quellen/musik.json'))
for v, q in Q.items():
    for i in (1, 2, 3): M[f'{v}_{i}'] = {'f': f'music/{v}_{i}.mp3'}
    for k in ('intro', 'sieg'): M[f'{v}_{k}'] = {'f': f'music/{v}_{k}.mp3'}
out = {'sfx': {k: S[k] for k in sorted(S)}, 'music': M, 'volk': Q}; json.dump(out, open(A + 'manifest.json', 'w'), separators=(',', ':')); print(len(S), 'Klänge', sum(len(v['f']) for v in S.values()), 'Dateien; weg:', sorted(set(old) - set(S)))
