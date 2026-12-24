"""Kampfmusik je Volk. Jedes Volk: 5 Abschnitte in 3 Schichten (Lage, Kampf, Krise), dazu Anflug (intro) und Siegerritt (sieg).
Die Abschnitte liegen mit Ausklang hintereinander in einer Datei je Schicht; das Spiel reiht sie in wechselnder Folge aneinander.
Menschen: Morgen, Marsch, D dorisch/D-Dur · Orcs: Mittag, Kriegstrommeln, D phrygisch, Triolen · Elfen: Abend, 3/4, Harfe und Blockflöte, a-Moll · Untote: Mitternacht, Passacaglia, Orgel und Glocken, d-Moll"""
import sys, glob, os, json, pickle
from concurrent.futures import ProcessPoolExecutor
import sampler, dsp
from orch import *
from music import fl, prog, pad, low, timp, troll, drone, osti
VC = os.environ.get('VCSL', os.path.expanduser('~/sgossner/VCSL')) + '/'; TMP = sampler.C + 'volk/'; os.makedirs(TMP, exist_ok=True)
CH.update({'Am': (9, [9, 0, 4]), 'Em': (4, [4, 7, 11]), 'Bm': (11, [11, 2, 6]), 'D/F': (6, [2, 6, 9]), 'E': (4, [4, 8, 11]), 'Esus': (4, [4, 9, 11]), 'Fj': (5, [5, 9, 4]), 'Gm/Bb': (10, [7, 10, 2]), 'Dm/C': (0, [2, 5, 9]), 'Edim': (4, [4, 7, 10]), 'C#dim': (1, [1, 4, 7]), 'F#m': (6, [6, 9, 1]), 'Cm/D': (2, [0, 3, 7])})
SEAT.update({'recorder': (-.12, .4, .42, .62), 'recorderLow': (-.2, .4, .42, .8), 'organ': (0, 1, .45, .5), 'organPed': (0, .5, .35, .6), 'organSoft': (.1, 1, .45, .55), 'folkharp': (-.45, .6, .34, .55), 'psaltery': (.4, .6, .4, .35), 'psalteryPl': (.35, .6, .4, .3), 'bell': (.25, .7, .5, .5), 'gong': (-.2, .8, .4, .5), 'didge': (0, .6, .25, .6), 'frame': (.15, .6, .3, .7), 'chant': (0, 1, .3, .6), 'wood': (-.3, .6, .3, .4)})
def f0_of(x):
    y = x.mean(1)[n_(.4):n_(1.4)]; Y = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 17)); fr = np.arange(len(Y)) * SR / (1 << 17); h = np.log(Y + 1e-3 * Y.max()); best = (-1e9, 0)
    for m in np.arange(28, 97, 1.): 
        f = 440 * 2 ** ((m - 69) / 12); s = sum(h[max(0, int(k * f * .985 / fr[1])):int(k * f * 1.015 / fr[1]) + 2].max() / k ** .5 for k in range(1, 7)); best = max(best, (s, m))
    return best[1]
OCT = {'recorder': 0, 'recorderLow': 0, 'organ': 0, 'organPed': 0, 'organSoft': 0, 'folkharp': 0, 'psaltery': 0, 'psalteryPl': 0, 'bell': 0}
def extra(show=False):
    p = sampler.C + 'extra.pkl'
    if os.path.exists(p) and not show: sampler.I = sampler.I or load_all(); sampler.I.update(pickle.load(open(p, 'rb'))); return
    A, E = 'Aerophones/Edge-blown Aerophones/', 'Chordophones/'; X = {}
    for n, d, sus, dy in (('recorder', A + 'Baroque Alto Recorder/SusVib/*', True, {}), ('recorderLow', A + 'Baroque Tenor Recorder/SusVib/*', True, {}), ('organ', A + 'Pipe Organ/Loud/*', True, {}), ('organPed', A + 'Pipe Organ/Loud Pedal/*', True, {}), ('organSoft', A + 'Pipe Organ/Quiet/*', True, {}),
                          ('folkharp', E + 'Composite Chordophones/Folk Harp/*', False, {'v2': .4, 'v3': .85}), ('psaltery', E + 'Zithers/Psaltery, Bowed and Plucked/LongBow/*', True, {}), ('psalteryPl', E + 'Zithers/Psaltery, Bowed and Plucked/Pluck/*', False, {}), ('bell', 'Idiophones/Struck Idiophones/Tubular Bells 1/*', False, {'ff': .85, 'f': .85, 'fff': .85, 'pp': .3, 'p': .3})):
        X[n] = Inst(sus); off = []; L = []
        for f in sorted(glob.glob(VC + d.replace(']', ''))):
            if not f.endswith('.wav'): continue
            b = os.path.basename(f)[:-4]; m = re.search(r'_([A-G]#?\d)', b); x = hp(read(f), 25)[:n_(9)]; x = x[onset(x):]; k = nm(m[1]); L.append((k, next((dy[t] for t in b.split('_') if t in dy), .7), x)); 
            if n != 'bell': off.append(f0_of(x) - k)
        o = 12 * round(np.median(off) / 12) if off else 12; print(n, len(L), 'Oktavversatz', o, [int(v) for v in off][:12])
        for k, d_, x in L:
            if sus and len(x) < n_(8.5):  # verlängern
                a, b = int(len(x) * .3), int(len(x) * .8); xf = n_(.15); y = x[:b].copy()
                while len(y) < n_(9): seg = x[a - xf:b].copy(); w = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]; y[-xf:] = y[-xf:] * w[::-1] + seg[:xf] * w; y = np.concatenate([y, seg[xf:]])
                x = y[:n_(9)]
            X[n].add(k + o, d_, x, steady if sus else (lambda q: np.abs(q).max()))
    P = {}
    for n, f in [('gong_f', 'Idiophones/Struck Idiophones/Gong 1/gong_f.wav'), ('gong_mf', 'Idiophones/Struck Idiophones/Gong 1/gong_mf.wav'), ('gong_p', 'Idiophones/Struck Idiophones/Gong 1/gong_p.wav')] + [(f'didge{i}', f'Aerophones/Lip Aerophones/Didgeridoo/Didgeridoo1_{q}_Main.wav') for i, q in enumerate(('Sus2', 'Sus3', 'Sus8', 'Phrase1', 'Phrase3', 'Phrase5'))] + [(f'fr{a}{v}{r}', f'Membranophones/Struck Membranophones/Frame Drum/HDrum{a}_Hit{"Muted" if v == "m" else ""}_v3_rr{r}_Sum.wav') for a in 'LS' for v in 'mo' for r in (1, 2)]:
        x = read(VC + f); P[n] = norm(x[onset(x):][:n_(9)]).astype(np.float32)
    X['vperc'] = P; pickle.dump(X, open(p, 'wb')); sampler.I = sampler.I or load_all(); sampler.I.update(X)
VP = lambda k: sampler.I['vperc'][k].astype(float)
def fr(s, b, pat, dyn=.6, big=True, g=1.):
    for i, (q, a) in enumerate(pat): x = VP(f'fr{"L" if big else "S"}{"o" if a > .7 else "m"}{(i + int(b)) % 2 + 1}'); s.put('frame', x * db(-22 * (1 - np.clip(dyn * a + s.r.normal(0, .03), .1, 1))), s.t(b + q) + s.r.normal(0, .005), g)
def gong(s, b, k='gong_mf', g=1., r=.7): s.put('gong', fade(rs(VP(k), r), .001, 2.), s.t(b), g)
def didge(s, b, dur, i=0, g=1.):
    x = VP(f'didge{i}'); y = x.mean(1); F = np.abs(np.fft.rfft(y[:SR * 3] * np.hanning(min(len(y), SR * 3)), 1 << 18)); f = np.arange(len(F)) * SR / (1 << 18); w = (f > 45) & (f < 110); f0 = f[w][F[w].argmax()]; x = rs(x, 73.42 / f0 * 2 ** (s.tr / 12)); n = n_(dur * s.T)
    while len(x) < n: k = n_(.1); w = np.linspace(0, 1, k)[:, None]; x = np.concatenate([x[:-k], x[-k:] * (1 - w) + x[:k] * w, x[k:]])
    s.put('didge', fade(x[:n], .02, .2), s.t(b), g)
_ch = {}
def chant(s, b, kind=0, g=1.):
    """Rotte ruft: mehrere Kämpferrufe übereinander, eigene Aufnahmen aus stimmen.py"""
    if kind not in _ch:
        r = np.random.default_rng(kind + 5); o = np.zeros((n_(1.4), 2)); V = ['hurt_orc_1', 'hurt_orc_2', 'hurt_orc_5', 'attack_orc_4'] if kind == 0 else ['attack_orc_5', 'attack_orc_7', 'attack_orc_2', 'attack_orc_6']
        for i in range(10):
            x = read(dsp.__file__.replace('tools/audio/dsp.py', 'game/assets/audio/voice/') + V[i % 4] + '.mp3').mean(1); x = rs(x, r.uniform(.82, 1.05))[:n_(.55 if kind == 0 else 1.1)]; x = fade(norm(x), .004, .2); a = n_(r.uniform(0, .035)); y = pan(x, r.uniform(-.9, .9)); o[a:a + len(y)] += y[:len(o) - a]
        _ch[kind] = norm(shelf(hp(o, 120), 4000, -4))
    s.put('chant', _ch[kind], s.t(b), g)
def arp(s, P, inst, pat, step, lo, dyn=.5, acc=(1, .6, .7), g=1., rel=.4, art=.9, seat=None, **k):
    """pat: Zahlen = Akkordtöne aufwärts ab lo, None = Pause"""
    for c, b, d in P:
        pcs = CH[c][1]; T = sorted(m for m in range(lo, lo + 40) if m % 12 in pcs); r0 = bass(c, lo)
        T = [m for m in T if m >= r0]
        for i in range(int(round(d / step))):
            q = pat[i % len(pat)]
            if q is None: continue
            s.play(inst, T[min(q, len(T) - 1)], b + i * step, step * art, np.clip(dyn * acc[i % len(acc)], .08, 1), rel=rel, hum=.007, g=g, seat=seat, **k)
def p3(H, L): return [(c, i * L, L) for i, c in enumerate(H)]
def bars(H, L=4): 
    o = []
    for i, c in enumerate(H): o += [(c[0], i * L, L / 2), (c[1], i * L + L / 2, L / 2)] if isinstance(c, tuple) else [(c, i * L, L)]
    return o
# ================================================= MENSCHEN 100/min
HU = [(['Dm', 'C', 'G', 'Dm', 'G', 'F', 'C', 'Dm'], [(62, 1.5), (64, .5), (65, 1), (69, 1), (67, 1.5), (65, .5), (64, 1), (60, 1), (62, 1), (67, 1), (71, 1.5), (69, .5), (69, 4), (74, 1.5), (72, .5), (71, 1), (67, 1), (69, 1), (65, 1), (62, 1), (65, 1), (64, 1.5), (62, .5), (60, 1), (64, 1), (62, 4)]),
      (['D', 'A', 'Bm', 'G', 'D/F', 'G', 'A', 'D'], [(66, 1), (69, 1), (74, 2), (73, 1.5), (71, .5), (69, 2), (71, 1), (74, 1), (78, 1.5), (76, .5), (74, 1), (71, 1), (67, 2), (69, 1), (74, 1), (78, 2), (79, 1), (78, .5), (76, .5), (74, 1), (71, 1), (73, 1), (76, 1), (81, 1), (79, 1), (78, 4)]),
      (['Dm', 'F', 'C', 'G', 'Dm', 'F', 'C', 'Dm'], [(69, 1), (69, .5), (67, .5), (69, 1), (74, 1), (72, 1.5), (69, .5), (65, 2), (67, 1), (67, .5), (65, .5), (67, 1), (72, 1), (71, 2), (67, 2), (74, 1), (74, .5), (72, .5), (74, 1), (77, 1), (76, 1), (72, 1), (69, 2), (67, 1), (69, 1), (72, 1), (76, 1), (74, 4)]),
      (['G', 'D/F', 'Em', 'Bm', 'G', 'D/F', ('Asus', 'A'), 'D'], [(71, 2), (74, 2), (69, 3), (66, 1), (67, 2), (71, 2), (66, 3), (62, 1), (71, 2), (74, 1), (76, 1), (78, 3), (74, 1), (74, 2), (73, 1), (76, 1), (74, 4)]),
      (['Bb', 'C', 'Dm', 'Dm', 'Bb', 'C', ('Asus', 'A'), 'Dm'], [(62, 1), (65, 1), (70, 1.5), (69, .5), (67, 1), (72, 1), (76, 2), (74, 1), (69, 1), (77, 1.5), (76, .5), (74, 4), (70, 1), (74, 1), (79, 1.5), (77, .5), (76, 1), (72, 1), (67, 2), (69, 1), (74, 1), (73, 1), (76, 1), (74, 4)])]
def human(sec, lay):
    s = Score(100, 8, loop=False, tail=3, sd=100 + sec * 3 + lay); H, M = HU[sec]; P = bars(H); q = sec == 3
    if lay == 0:
        ld = ['horn', 'clarinet', 'bassoon', 'violas', 'horn'][sec]; s.line(ld, 0, fl([M], {'bassoon': -12, 'horn': -12}.get(ld, -12 if ld == 'violas' else 0)), .45, layers=2 if ld in ('horn', 'violas') else 1, g=1.05)
        if sec in (1, 3): s.line('oboe' if sec == 1 else 'flute', 16, [n for n in M if True][len(M) - sum(1 for _ in M) + next(i for i in range(len(M)) if sum(n[1] for n in M[:i]) >= 16):], .4, g=.6)
        pad(s, P, ['violas', 'celli', 'violas'], 57, .32, g=.75); low(s, P, .36, (('basses', 36, 2),)); arp(s, P, 'celliPizz', [0, None, 2, None, 3, None, 2, None], .5, 38, .45, (1, 1, .7, 1), g=.8)
        if not q: arp(s, P, 'spic', [0, None, 0, 0, 2, None, 0, 0], .5, 38, .36, (1, 1, .6, .5), rel=.12, art=.8, g=.8)
        else: arp(s, P, 'harp', [0, 2, 3, 4, 5, 4, 3, 2], .5, 43, .4, (1, .7, .8, .7), g=.8, rel=.8)
        for b in range(0, 32, 4): snares(s, b, [(0, .8), (6, .4), (8, .7), (12, .6), (14, .4), (15, .5)] if b % 8 else [(0, .8), (8, .6), (12, .5)], .3 if q else .4, .55); drums(s, b, [(0, .8), (8, .5)], -2, .45, .8)
        s.play('timpani', 38, 0, 2, .4)
    if lay == 1:
        arp(s, P, 'spic', [0, 0, 2, 0, 3, 0, 2, 0], .5, 38, .6, (1, .55, .8, .55), rel=.12, art=.8); arp(s, P, 'spic', [3, 3, 4, 3, 5, 3, 4, 3] * 1, .25, 50, .42, (1, .5, .7, .5), rel=.1, art=.8, g=.7, seat='spicV')
        s.line('horn', 0, fl([M], -12), .82, layers=3, g=1.15); s.line('trombone', 0, fl([M], -12), .6, g=.55); low(s, P, .65, (('basses', 36, 2), ('tuba', 34, 1)), g=.85); pad(s, P, ['trombone', 'violas', 'violas'], 57, .5, g=.6)
        for b in range(0, 32, 4):
            f = b % 16 == 12; drums(s, b, [(0, 1), (6, .6), (8, .85), (14, .6)] + ([(12, .8), (13, .6), (15, .9)] if f else []), 0, .8); snares(s, b, [(0, .9), (3, .5), (4, 1), (7, .5), (8, .8), (10, .6), (12, 1), (14, .6), (15, .6)] + ([(13, .6)] if f else []), .6, .75)
            timp(s, [(bass(P[min(b // 4, len(P) - 1)][0], 38) if len(P) == 8 else 38, b, .7), (45, b + 3, .45)])
        cym(s, 'cymbal_crash1', 0, .55); troll(s, 45, 30, 2, -14, -2)
    if lay == 2:
        s.line('trumpet', 0, M if max(n[0] for n in M) <= 81 else fl([M], -12), .85, layers=3, det=4, g=1.); s.line('violins', 0, fl([M], 12 if max(n[0] for n in M) < 79 else 0), .85, layers=2, g=.9); pad(s, P, ['choir'] * 4, 62, .7, 4, 'a', g=.8)
        arp(s, P, 'spic', [6, 5, 4, 3, 4, 5, 6, 7], .25, 50, .6, (1, .55, .7, .55), rel=.1, art=.8, seat='spicV')
        for b in range(0, 32, 4): drums(s, b, [(k, 1 if k % 4 == 0 else .5) for k in range(0, 16, 2)], 9, .6, .6); drums(s, b, [(0, 1), (8, .9)], -5, .95, .9); s.put('anvil', anvil(.6, b % 3), s.t(b + 2), .4)
        for b in (0, 16): cym(s, 'cymbal_crash2', b, .6)
        snareroll(s, 28, 4, .03, .5)
        for i in range(0, 32, 8): s.line('trumpet', i + 6, [(69, .25), (69, .25), (69, .5), (74 if sec != 4 else 70, 1)], .7, legato=False, art=.8, g=.5, layers=2)
    return s
# ================================================= ORCS 112/min, Triolen
t = 1 / 3
OR = [(['D5', 'Eb/D', 'D5', 'C/D', 'D5', 'Eb/D', 'Gm/D', 'D5'], [(50, 1), (50, 2 * t), (51, t), (50, 1), (45, 1), (51, 1), (51, 2 * t), (53, t), (51, 2), (50, 1), (50, 2 * t), (53, t), (57, 1), (55, 1), (55, 1), (53, 2 * t), (52, t), (48, 2), (50, 1), (50, 2 * t), (51, t), (50, 1), (45, 1), (51, 1), (55, 1), (58, 2), (58, 1), (57, 2 * t), (55, t), (53, 1), (51, 1), (50, 4)]),
      (['D5', 'D5', 'Eb/D', 'Eb/D', 'D5', 'D5', 'Cm/D', 'D5'], [(50, 3), (57, 1), (58, 4 * t), (57, 2 * t), (53, 2), (51, 3), (58, 1), (55, 4), (50, 3), (57, 1), (62, 4 * t), (60, 2 * t), (57, 2), (60, 1), (58, 1), (55, 1), (51, 1), (50, 4)]),
      (['D5'] * 8, [(None, 8), (50, 2 * t), (50, t), (50, 1), (None, 6), (None, 8), (51, 2 * t), (51, t), (50, 1), (None, 6)]),
      (['D5', 'Cm/D', 'D5', 'Eb/D', 'D5', 'Cm/D', 'Eb/D', 'D5'], [(62, 2), (63, 1), (65, 1), (63, 1), (60, 1), (62, 2), (57, 2), (60, 1), (62, 1), (63, 3), (65, 1), (67, 2), (65, 1), (63, 1), (67, 1), (63, 1), (60, 2), (63, 2), (58, 1), (60, 1), (62, 4)]),
      (['D5', 'D5', 'Eb', 'Eb', 'F', 'F', 'Gm', 'A'], [(50, 1), (45, 1), (50, 1), (53, 1), (50, 2 * t), (50, t), (50, 1), (45, 2), (51, 1), (46, 1), (51, 1), (55, 1), (51, 2 * t), (51, t), (51, 1), (46, 2), (53, 1), (48, 1), (53, 1), (57, 1), (53, 2 * t), (53, t), (53, 1), (48, 2), (55, 1), (58, 1), (62, 1), (58, 1), (57, 1), (57, 2 * t), (57, t), (57, 2)])]
def orc(sec, lay):
    s = Score(112, 8, loop=False, tail=3, sd=200 + sec * 3 + lay); H, M = OR[sec]; P = bars(H); T3 = lambda L: [(4 * t * q, a) for q, a in L]; quiet = sec == 3; mel = [(None if m is None else m, d) for m, d in M]
    if lay == 0:
        didge(s, 0, 16, sec % 3, .9); didge(s, 16, 16, 3 + sec % 3, .9); drone(s, 0, 32, 38, .7)
        for b in range(0, 32, 4): drums(s, b, T3([(0, 1), (3, .55), (5, .4), (6, .8), (9, .5), (11, .5)] if b % 8 == 0 else [(0, .9), (2, .4), (3, .6), (6, .8), (8, .5), (9, .7), (10, .4), (11, .6)]), -4, .5 if quiet else .6, .95); fr(s, b, [(k * t, .9 if k % 3 == 0 else .45) for k in ((0, 2, 3, 5, 6, 8, 9, 11) if not quiet else (0, 3, 5, 6, 9, 11))], .5)
        if quiet: s.line('recorderLow', 0, fl([mel], 0), .6, g=1.1)
        elif sec != 2: s.line('bassoon', 0, fl([mel], 0 if min(n[0] or 99 for n in mel) >= 45 else 0), .5, g=1.); s.line('celli', 0, mel, .4, g=.6)
        else: [chant(s, b, 0, .22) for b in (15, 31)]; s.line('recorderLow', 16, [(62, 3), (63, 1), (60, 2), (62, 2), (57, 4)], .5)
    if lay == 1:
        arp(s, P, 'spic', [0, 0, 0, 1 if sec != 3 else 0, 0, 0, 0, 0, 0, 2, 0, 0], t, 38, .7, (1, .5, .65), rel=.1, art=.75, g=1.1)
        if quiet: s.line('horn', 0, fl([mel], -12), .8, layers=3, g=1.1); s.line('celli', 0, mel, .75, layers=2, g=.8)
        elif sec != 2: s.line('trombone', 0, mel, .85, layers=2, g=1., legato=False, art=.85); s.line('tuba', 0, fl([mel], -12), .8, g=.8, legato=False, art=.85); s.line('horn', 0, mel, .85, layers=3, g=.9, legato=False, art=.9)
        else:
            for b in range(0, 32, 8): s.line('tuba', b, [(38, 2 * t), (38, t), (38, 1), (39, 2)], .8, legato=False, art=.8); s.line('trombone', b, [(50, 2 * t), (50, t), (50, 1), (51, 2)], .85, layers=2, legato=False, art=.8)
        for b in range(0, 32, 4):
            f = b % 16 == 12; drums(s, b, T3([(0, 1), (2, .6), (3, .8), (5, .6), (6, 1), (8, .6), (9, .85), (11, .7)] if not f else [(k, 1 if k % 3 == 0 else .75) for k in range(12)]), 0, .88); drums(s, b, T3([(k, 1 if k in (0, 3, 6, 9) else .5) for k in range(12)]), 8, .55, .6, v0=1)
            chant(s, b + 3, 0, .3)
            if sec == 2: chant(s, b + 1, 0, .3)
            timp(s, [(38, b, .8), (39 if b % 8 else 45, b + 2, .6)])
        gong(s, 0, 'gong_mf', .5)
    if lay == 2:
        for (c, b, d) in P:
            v = {'D5': (62, 69, 74), 'Eb/D': (63, 67, 70), 'C/D': (60, 64, 67), 'Gm/D': (62, 67, 70), 'Cm/D': (60, 63, 67), 'Eb': (63, 67, 70), 'F': (65, 69, 72), 'Gm': (62, 67, 70), 'A': (61, 64, 69)}[c]
            for h in (0, 2 * t, 1, 2, 2 + 2 * t, 3): [s.play('trumpet', m, b + h, .28, .85, rel=.12, g=.55) for m in v]; [s.play('trombone', m - 12, b + h, .3, .9, rel=.12, g=.6) for m in v]
        arp(s, P, 'spic', [4, 3, 2, 4, 3, 2, 5, 3, 2, 4, 3, 2], t, 50, .65, (1, .5, .7), rel=.1, art=.75, seat='spicV'); s.line('violins', 0, fl([mel], 24 if not quiet else 12), .8, layers=2, g=.8)
        for b in range(0, 32, 4): drums(s, b, T3([(0, 1), (6, 1)]), -6, 1, 1.); drums(s, b, T3([(k, 1 if k % 3 == 0 else .6) for k in range(12)]), 13, .7, .6); s.put('anvil', anvil(.8, b % 3), s.t(b + 1), .6); s.put('anvil', anvil(.7, (b + 1) % 3), s.t(b + 3), .6)
        chant(s, 0, 1, .4); chant(s, 16, 1, .4); gong(s, 16, 'gong_f', .5); cym(s, 'cymbal_crash2', 0, .5); troll(s, 38, 28, 4, -14, 0)
    return s
# ================================================= ELFEN 138/min, 3/4, 16 Takte
EL = [(['Am', 'Am', 'F', 'F', 'C', 'G', 'Am', 'Am', 'F', 'F', 'C', 'C', 'Dm', 'Em', 'Am', 'Am'], [(76, 2), (74, 1), (72, 2), (71, 1), (69, 3), (65, 2), (67, 1), (67, 1), (72, 1), (76, 1), (79, 2), (74, 1), (76, 3), (72, 2), (74, 1), (77, 2), (76, 1), (72, 3), (76, 2), (74, 1), (67, 3), (69, 1), (74, 1), (77, 1), (76, 2), (71, 1), (69, 6)]),
      (['F', 'G', 'Am', 'Am', 'F', 'G', 'C', 'C', 'Dm', 'Em', 'F', 'F', 'Dm', 'Dm', 'Esus', 'E'], [(69, 1.5), (71, .5), (72, 1), (74, 2), (71, 1), (76, 3), (72, 3), (77, 1.5), (76, .5), (74, 1), (71, 2), (74, 1), (76, 3), (67, 3), (74, 1.5), (76, .5), (77, 1), (79, 2), (76, 1), (81, 3), (77, 3), (77, 1), (76, 1), (74, 1), (69, 3), (76, 3), (68, 3)]),
      (['Am', 'Em', 'F', 'C', 'Dm', 'Am', 'E', 'E', 'Am', 'Em', 'F', 'C', 'Dm', 'E', 'Am', 'Am'], [(69, 1), (72, .5), (71, .5), (69, 1), (71, 2), (67, 1), (69, 1), (72, .5), (74, .5), (77, 1), (76, 3), (77, 1), (76, .5), (74, .5), (72, 1), (76, 2), (72, 1), (71, 3), (68, 3), (81, 1), (79, .5), (76, .5), (72, 1), (79, 2), (76, 1), (77, 1), (76, .5), (74, .5), (72, 1), (67, 3), (74, 1), (72, .5), (74, .5), (77, 1), (76, 1), (74, 1), (71, 1), (69, 6)]),
      (['Fj', 'Fj', 'C', 'C', 'G', 'G', 'Am', 'Am', 'Fj', 'Fj', 'C', 'C', 'Dm', 'Dm', 'G', 'G'], [(76, 3), (72, 3), (79, 3), (76, 2), (74, 1), (74, 3), (71, 3), (72, 6), (76, 3), (81, 3), (79, 3), (76, 3), (77, 2), (76, 1), (74, 3), (74, 3), (71, 3)]),
      (['Am', 'Am', 'G', 'G', 'F', 'F', 'E', 'E', 'Am', 'C', 'G', 'Dm', 'F', 'E', 'Am', 'Am'], [(69, 1), (76, 2), (76, 1), (74, 1), (72, 1), (71, 1), (74, 2), (74, 1), (72, 1), (71, 1), (69, 1), (72, 2), (77, 1), (76, 1), (72, 1), (71, 3), (68, 3), (69, 1), (76, 2), (79, 2), (76, 1), (74, 1), (79, 2), (77, 2), (74, 1), (72, 1), (77, 1), (81, 1), (80, 2), (76, 1), (81, 6)])]
def elf(sec, lay):
    s = Score(138, 16, loop=False, tail=3, sd=300 + sec * 3 + lay, bpb=3, rubato=.03); H, M = EL[sec]; P = p3(H, 3); low_ = [(m if m <= 79 else m - 12, d) for m, d in M]; q = sec == 3
    if lay == 0:
        ld = ['recorder', 'violas', 'recorderLow', 'flute', 'psaltery'][sec]; s.line(ld, 0, fl([M], {'violas': -12, 'recorderLow': -12}.get(ld, 0)), .55, g=1., layers=2 if ld == 'violas' else 1)
        arp(s, P, 'folkharp', [0, 2, 3, 4, 3, 2], .5, 45, .6, (1, .6, .7), g=1.1, rel=.8); pad(s, P, ['violas', 'violins', 'violas'], 64, .28, g=.6); low(s, P, .3, (('celli', 36, 2),))
        for b in range(0, 48, 6): fr(s, b, [(0, .9), (1.5, .4), (2, .5), (3, .65), (4, .35), (5, .5)] if not q else [(0, .8), (3, .5)], .5, True, .9)
        if sec in (1, 4): arp(s, P, 'violinsPizz', [None, 1, 2], 1, 57, .45, g=.8)
    if lay == 1:
        arp(s, P, 'spic', [0, 2, 3, 2, 3, 2], .5, 45, .62, (1, .55, .65), rel=.12, art=.8); arp(s, P, 'spic', [3, 4, 5, 4, 5, 4, 3, 4, 5, 6, 5, 4], .25, 57, .42, (1, .5, .65, .5), rel=.1, art=.8, seat='spicV', g=.8); arp(s, P, 'folkharp', [0, None, 2, 3, None, 4], .5, 45, .7, g=.8)
        s.line('celli', 0, fl([low_], -12), .75, layers=3, g=1.05); s.line('horn', 0, fl([low_], -12), .55, layers=2, g=.7); low(s, P, .5, (('basses', 36, 2),)); pad(s, P, ['violas'] * 3, 60, .42, g=.6)
        for b in range(0, 48, 6): fr(s, b, [(0, 1), (.5, .5), (1.5, .8), (2, .5), (2.5, .55), (3, .95), (3.5, .5), (4, .5), (4.5, .85), (5, .6), (5.5, .6)], .75, True, 1.); fr(s, b, [(k / 2, .8 if k % 3 == 0 else .45) for k in range(12)], .5, False, .6); drums(s, b, [(0, 1), (6, .5), (12, .8), (18, .5)], -1, .65, .8)
    if lay == 2:
        s.line('violins', 0, M if max(n[0] for n in M) > 79 else fl([M], 12) if max(n[0] for n in M) < 78 else M, .85, layers=3, g=1.1); s.line('flute', 0, M, .8, g=.6); s.line('trumpet', 0, fl([low_], -12 if min(n[0] for n in low_) > 66 else 0), .55, g=.4, layers=2)
        arp(s, P, 'spic', [7, 6, 5, 4, 5, 6] * 2, .25, 57, .62, (1, .55, .7), rel=.1, art=.8, seat='spicV'); pad(s, P, ['choir'] * 3, 69, .55, 3, 'o', g=.6); arp(s, P, 'psalteryPl', [5, None, 4, None, 3, None], .5, 57, .8, g=.9)
        for b in range(0, 48, 6): drums(s, b, [(0, 1), (3, .5), (6, .8), (9, .5), (12, 1), (15, .6), (18, .8), (20, .6), (22, .7)], 5, .7, .8); fr(s, b, [(k / 4, 1 if k % 6 == 0 else .5) for k in range(24)], .6, False, .7)
        cym(s, 'cymbal_crash1', 0, .4); cym(s, 'cymbal_crash1', 24, .35); troll(s, 45, 42, 6, -16, -2)
    return s
# ================================================= UNTOTE 76/min, 3/4, Passacaglia über acht Takte
GR = ['Dm', 'Dm/C', 'Gm/Bb', 'A', 'Dm', 'Bb', 'Eb', 'A']
UN = [(GR, [(62, 2), (64, .5), (65, .5), (69, 2), (65, 1), (67, 2), (62, 1), (61, 3), (65, 2), (69, 1), (70, 2), (65, 1), (67, 1), (70, 1), (67, 1), (69, 3)]),
      (GR, [(74, 1.5), (73, .5), (74, 1), (69, 3), (70, 1.5), (69, .5), (67, 1), (69, 2), (64, 1), (74, 1.5), (76, .5), (77, 1), (74, 2), (70, 1), (75, 2), (74, 1), (73, 3)]),
      (['Dm', 'C#dim', 'Dm/C', 'Gm/Bb', 'Gm', 'Edim', 'A', 'Dm'], [(65, 3), (64, 3), (65, 2), (69, 1), (67, 3), (70, 2), (67, 1), (64, 2), (67, 1), (69, 1), (67, 1), (64, 1), (62, 3)]),
      (['Bb', 'F', 'Gm', 'Dm', 'Eb', 'Bb', 'Asus', 'A'], [(70, 2), (74, 1), (72, 3), (70, 2), (67, 1), (69, 3), (67, 2), (70, 1), (74, 3), (74, 2), (76, 1), (73, 3)]),
      (GR, [(69, 1), (62, 1), (69, 1), (69, 1), (65, 1), (69, 1), (70, 1), (67, 1), (62, 1), (64, 1.5), (65, .5), (64, 1), (77, 1), (74, 1), (69, 1), (70, 1), (74, 1), (77, 1), (79, 1.5), (77, .5), (75, 1), (76, 1), (73, 1), (69, 1)])]
def undead(sec, lay):
    s = Score(76, 8, loop=False, tail=4.5, sd=400 + sec * 3 + lay, bpb=3, rubato=.02); H, M = UN[sec]; P = p3(H, 3); hi = max(n[0] for n in M); q = sec == 3
    def ped(inst, dyn, g=1., lo=36): [s.play(inst, bass(c, lo), b, d, dyn, legato=True, rel=.5, g=g) for c, b, d in P]
    if lay == 0:
        ld = ['celli', 'recorderLow', 'bassoon', 'organSoft', 'clarinet'][sec]; s.line(ld, 0, fl([M], {'celli': -12, 'bassoon': -12, 'recorderLow': -12, 'clarinet': -12}.get(ld, 0)), .5, layers=2 if ld == 'celli' else 1, g=1.05)
        for b, m in ((0, 62), (12, 57)): s.play('bell', m, b, 5, .45, rel=2.5, g=.9)
        pad(s, P, ['organSoft'] * 3, 57, .5, g=.55); ped('basses', .4, 1.); pad(s, P, ['choir'] * 3, 53, .35, 3, 'u', g=.7)
        for b in range(0, 24, 3): drums(s, b, [(0, .9), (1, .35)] + ([(8, .5)] if b % 6 else []), -5, .5, .85)
        if sec in (1, 4): arp(s, P, 'harp', [0, 2, 3, 4, 3, 2], .5, 45, .4, g=.8, rel=1.)
    if lay == 1:
        arp(s, P, 'spic', [0, 0, 3, 0, 2, 0, 3, 0, 2, 0, 3, 2], .25, 38, .64, (1, .5, .75, .5), rel=.12, art=.8, g=1.1); ped('organPed', .7, .85, 36); ped('tuba', .6, .7, 34)
        s.line('horn', 0, fl([M], -12), .78, layers=3, g=1.05); s.line('trombone', 0, fl([M], -12), .6, g=.6); pad(s, P, ['celli', 'violas', 'violas'], 55, .5, g=.6)
        for b in range(0, 24, 3): drums(s, b, [(0, 1), (2, .5), (3, .6), (4, .85), (8, .9), (10, .6), (11, .6)], -3, .82); snares(s, b, [(0, .9), (4, .6), (6, .5), (7, .5), (8, .9), (11, .5)], .45, .55); timp(s, [(38 if b % 6 == 0 else 45, b, .7), (38, b + 2, .4)])
        s.play('bell', 50, 0, 6, .8, rel=3, g=.9); gong(s, 0, 'gong_p', .5, .6)
    if lay == 2:
        pad(s, P, ['organ'] * 4, 62, .8, 4, g=.62); ped('organPed', .85, .8, 36); V = voicelead([c for c, *_ in P], 62, 4)
        for (c, b, d), v in zip(P, V): [choir_put(s, v, b + h, L, .85, 'o', stab=L < .6, att=.03, g=.9) for h, L in ((0, 1.4), (1.5, .4), (2, .4), (2.5, .4))]
        s.line('violins', 0, fl([M], 12 if hi <= 74 else 0), .85, layers=3, g=1.); s.line('trumpet', 0, M if hi <= 79 else fl([M], -12), .7, layers=2, g=.6); arp(s, P, 'spic', [7, 6, 5, 4, 5, 6, 7, 6, 5, 4, 5, 6], .25, 50, .6, (1, .55, .7, .55), rel=.1, art=.8, seat='spicV')
        for b in range(0, 24, 3): drums(s, b, [(k, 1 if k % 4 == 0 else .55) for k in range(12)], 9, .62, .65); drums(s, b, [(0, 1), (8, .9)], -7, 1, 1.); s.play('bell', 62 if b % 6 == 0 else 57, b, 3, .8, rel=2, g=.6)
        cym(s, 'cymbal_crash2', 0, .5); cym(s, 'cymbal_crash1', 12, .4); troll(s, 45, 21, 3, -14, 0)
    return s
# ================================================= Anflug (7,2 s; Held bei 4,3 s) und Siegerritt
def intro(v):
    if v == 'human': s = Score(100, 3, loop=False, tail=4, sd=11); b0 = 7.17; P = [('Bb', 0, 4), ('C', 4, 3.17), ('D', b0, 4.5)]; s.line('horn', 0, [(50, 1.5), (57, .5), (62, 1), (65, 1), (64, 1.5), (67, .5), (72, 1.17)], .6, layers=3, g=1.2); m = [(69, 1), (74, 3.5)]; s.line('trumpet', b0, m, .9, layers=3); s.line('horn', b0, fl([m], -12), .95, layers=3)
    if v == 'orc': s = Score(112, 3, loop=False, tail=4, sd=12); b0 = 8.03; P = [('D5', 0, 4), ('Eb/D', 4, 4), ('D5', b0, 5)]; didge(s, 0, 12, 1, 1.); s.line('trombone', 0, [(50, 3), (51, 1), (50, 2), (46, 2)], .7, layers=2, g=.9); m = [(50, 1), (57, 1), (58, .67), (57, 2.3)]; s.line('trombone', b0, m, 1., layers=2); s.line('horn', b0, m, 1., layers=3); [chant(s, b0 + k, 1 if k == 0 else 0, .5) for k in (0, 2, 3, 4)]
    if v == 'elf': s = Score(138, 5, loop=False, tail=4, sd=13, bpb=3); b0 = 9.89; P = [('Fj', 0, 3), ('G', 3, 3), ('Em', 6, 3.89), ('Am', b0, 6.5)]; arp(s, [(c, b, 3) for c, b, d in P], 'folkharp', [0, 2, 3, 4, 5, 6], .5, 45, .7, rel=1.2); s.line('recorder', 0, [(69, 2), (72, 1), (74, 2), (79, 1), (76, 3.89), (81, 5)], .65, g=1.1); s.line('violins', b0, [(76, 1.5), (81, 5)], .75, layers=3)
    if v == 'undead': s = Score(76, 3, loop=False, tail=5, sd=14, bpb=3); b0 = 5.45; P = [('Bb', 0, 2.7), ('A', 2.7, 2.75), ('Dm', b0, 4)]; [s.play('bell', 50 if k < 5 else 62, b, 4, d, rel=3) for k, (b, d) in ((1, (0, .6)), (3, (2.7, .7)), (5, (b0, .9)))]; m = [(62, 1), (69, 3)]; s.line('celli', 0, [(53, 1.5), (58, 1.2), (57, 1.4), (49, 1.35)], .55, layers=2); s.line('horn', b0, fl([m], -12), .9, layers=3); [s.play('organ', q, b0, 4, .8, g=.6, rel=.8) for q in (50, 57, 62, 65, 69)]; s.play('organPed', 38, b0, 4, .85, rel=.8)
    pad(s, P[:-1], ['violas', 'celli', 'violas'], 60, .4, g=.8); pad(s, P, ['choir'] * 3, 62, .5, 3, 'u' if v in ('elf', 'undead') else 'o', g=.6); low(s, P, .6, (('basses', 36, 2), ('tuba', 34, 1)) if v != 'elf' else (('celli', 36, 2),))
    troll(s, 38, b0 - 2.5, 2.5, -18, -1); cym(s, 'cymbal_swell1', b0, .55, True); drums(s, b0, [(0, 1), (6, .6), (8, .8)], -3, .95 if v != 'elf' else .6); cym(s, 'cymbal_crash1', b0, .5); drums(s, 0, [(0, .7), (1, .4)], -4, .6); return s
def sieg(v):
    """breite Fassung des Volksthemas für den Ritt um die Sieger"""
    H, M, bpm, L = {'human': (HU[1][0], HU[1][1], 92, 4), 'orc': (['D5', 'Eb/D', 'F', 'C', 'D5', 'Eb/D', 'C/D', 'D'], [(50, 1), (57, 2), (58, 1), (58, 1), (55, 1), (51, 2), (53, 1), (57, 1), (60, 2), (60, 1), (55, 1), (52, 2), (50, 1), (57, 2), (62, 1), (63, 1), (62, 1), (58, 2), (60, 1), (64, 1), (60, 2), (62, 4)], 104, 4), 'elf': (['F', 'G', 'Am', 'C', 'F', 'G', 'A', 'A'], [(69, 1.5), (71, .5), (72, 1), (74, 2), (71, 1), (76, 3), (79, 3), (77, 1.5), (76, .5), (74, 1), (71, 1), (74, 1), (79, 1), (76, 2), (73, 1), (81, 3)], 112, 3), 'undead': (['Dm', 'C', 'Bb', 'F', 'Gm', 'Dm/A', ('Asus', 'A'), 'D'], [(62, 2), (69, 1), (67, 2), (64, 1), (65, 2), (70, 1), (69, 3), (70, 2), (74, 1), (74, 2), (69, 1), (69, 1.5), (73, 1.5), (74, 3)], 72, 3)}[v]
    s = Score(bpm, 8, loop=False, tail=6, sd=50 + ord(v[0]), bpb=L); P = bars(H, L); top = 0 if v != 'orc' else 12; hi = max(n[0] for n in M)
    s.line('horn', 0, fl([M], -12 if v != 'orc' else 0), .92, layers=3, g=1.2); s.line('trumpet', 0, fl([M], top if hi + top <= 81 else 0), .85, layers=3, det=4); s.line('trombone', 0, fl([M], -12 if v != 'orc' else 0), .8, layers=2, g=.7); s.line('violins', 0, fl([M], 12 if hi < 78 and v != 'orc' else 0 if v != 'orc' else 24), .85, layers=3)
    pad(s, P, ['choir'] * 4, 63, .8, 4, 'a' if v != 'undead' else 'o', g=1.); pad(s, P, ['trombone', 'violas', 'violas'], 57, .6, g=.6); low(s, P, .8, (('basses', 36, 2), ('tuba', 34, 1), ('celli', 36, 1)))
    arp(s, P, 'spic', [0, 2, 3, 2] if L == 4 else [0, 2, 3, 4, 3, 2], .5, 38, .6, (1, .6, .8, .6), rel=.12, art=.8)
    if v == 'elf': arp(s, P, 'folkharp', [0, 2, 3, 4, 5, 6], .5, 45, .8, rel=.8); s.line('recorder', 0, M, .8, g=.8)
    if v == 'undead': pad(s, P, ['organ'] * 4, 62, .8, 4, g=.6); [s.play('organPed', bass(c, 36), b, d, .85, legato=True, rel=.5) for c, b, d in P]; [s.play('bell', 62 if k % 2 == 0 else 57, 3 * k, 3, .8, rel=3, g=.7) for k in range(8)]
    for k in range(8):
        b = k * L; drums(s, b, [(0, 1), (6, .5), (8, .8), (12, .6), (14, .7)] if L == 4 else [(0, 1), (4, .5), (8, .7)], -2, .9); timp(s, [(bass(P[min(k, len(P) - 1)][0], 38), b, .7)])
        if v == 'orc': chant(s, b, 0, .4); chant(s, b + 3, 0, .4)
        if v == 'human': snares(s, b, [(0, .9), (4, .7), (7, .5), (8, .9), (12, .7), (14, .5), (15, .5)], .5, .6)
    for b in (0, 4 * L, 7 * L): cym(s, 'cymbal_crash1', b, .7)
    if v == 'orc': chant(s, 28, 1, .6)
    troll(s, 38, 7 * L, L + 1, -10, 0); return s
# ------------------------------------------------- Abmischen
W = {'human': human, 'orc': orc, 'elf': elf, 'undead': undead}; META = {'human': (100, 32), 'orc': (112, 32), 'elf': (138, 48), 'undead': (76, 24)}; TAIL = 2.6; PRE = .25; BPB = {'human': 4, 'orc': 4, 'elf': 3, 'undead': 3}
def job(a):
    v, k, l = a; extra(); s = W[v](k, l) if k >= 0 else intro(v) if k == -1 else sieg(v); x = s.render(gains={'choirL': .8, 'choirH': .8}); np.save(TMP + f'{v}_{k}_{l}.npy', x.astype(np.float32)); json.dump([list(map(float, n)) for n in s.log], open(TMP + f'{v}_{k}_{l}.json', 'w')); return a
def master(x, lu, ceil, low_, pres):
    x = hp(x, 30); x = shelf(x, 105, low_, False); x = peak(x, 260, -1.8, .8); x = peak(x, 2600, pres, .7); x = shelf(x, 6500, 2.5); x = x / np.sqrt((x ** 2).mean()) * db(-19); x = comp(x, -20, 2., .03, .25); x = x * db(lu - lufs(x)); return limit(sat(x * .8, .5) / .8, ceil)
def mix(v):
    bpm, beats = META[v]; L = beats * 60 / bpm; X = []; n = n_(L + TAIL)
    for l in range(3):
        o = []
        for k in range(5): x = np.load(TMP + f'{v}_{k}_{l}.npy').astype(float); x = np.concatenate([x, np.zeros((max(0, n - len(x)), 2))])[:n]; o.append(fade(x, .0005, .9)); 
        X.append(master(np.concatenate([np.zeros((n_(PRE), 2))] + o), (-22, -18.5, -19.5)[l], (-5, -3, -4)[l], (-3, -4, -5)[l], (1, 2, 2.)[l]))
    S = X[0] * .8 + X[1] + X[2]; m = np.abs(S).max(); out = []
    for l, x in enumerate(X): write_mp3(OUT + f'{v}_{l + 1}.mp3', x, q=(8, 7, 8)[l])
    for k, nme, lu in ((-1, 'intro', -17), (-2, 'sieg', -15)):
        x = np.load(TMP + f'{v}_{k}_0.npy').astype(float); e = follower(x, .01, .3); x = x[:np.nonzero(e > db(-52) * e.max())[0][-1]]; write_mp3(OUT + f'{v}_{nme}.mp3', fade(master(x, lu, -1.2, -2, 1.5), .001, 1.2), q=5)
    return v, {'bpm': bpm, 'bpb': BPB[v], 'sec': round(L, 5), 'tail': TAIL, 'n': 5, 'pre': PRE, 'step': n / SR}, round(20 * np.log10(m), 1), round(lufs(S), 1)
OUT = os.path.join(sampler.H, '../../game/assets/audio/music/')
def lauf():
    if 'proben' in sys.argv: extra(True); return
    vs = [v for v in W if not set(W) & set(sys.argv) or v in sys.argv]; J = [(v, k, l) for v in vs for k in range(5) for l in range(3)] + [(v, k, 0) for v in vs for k in (-1, -2)]
    if 'rest' in sys.argv: J = [j for j in J if not os.path.exists(TMP + f'{j[0]}_{j[1]}_{j[2]}.npy')]
    if 'mix' not in sys.argv:
        with ProcessPoolExecutor(int(os.environ.get('KERNE', 4))) as e:
            for a in e.map(job, J): pass
    with ProcessPoolExecutor(4) as e: R = list(e.map(mix, vs))
    p = sampler.H + '/quellen/musik.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    for v, m, pk, lu in R: d[v] = m; print(v, m, 'Summe Spitze', pk, 'LUFS', lu)
    json.dump(d, open(p, 'w'), indent=0)

if __name__ == '__main__': lauf()
