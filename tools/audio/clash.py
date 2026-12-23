"""Notenprüfung: gehaltene kleine Sekunden/None, die nicht im Akkord begründet sind."""
import json, sys, os
C = os.path.dirname(os.path.abspath(__file__)) + '/.cache/'; NN = 'C C# D Eb E F F# G Ab A Bb B'.split()
sets = {'menu': ['menu'], 'schlacht': ['battle1', 'battle2', 'battle3'], 'final': ['final'], 'victory': ['victory'], 'defeat': ['defeat']}
for k, fs in sets.items():
    n = []; T = json.load(open(C + f'log_{fs[0]}.json'))['T']
    for i, f in enumerate(fs): n += [(*q, i + 1) for q in json.load(open(C + f'log_{f}.json'))['notes']]
    out = {}
    for i, a in enumerate(n):
        for b in n[i + 1:]:
            ov = min(a[1], b[1]) - max(a[0], b[0])
            if ov >= .9 * T and (round(a[2] - b[2]) % 12) in (1, 11): t = max(a[0], b[0]) / T; key = (int(t // 4), tuple(sorted((NN[round(a[2]) % 12], NN[round(b[2]) % 12])))); out[key] = max(out.get(key, 0), round(ov / T, 1))
    print(k, {f'Takt {a + 1} {"/".join(p)}': v for (a, p), v in sorted(out.items())})
